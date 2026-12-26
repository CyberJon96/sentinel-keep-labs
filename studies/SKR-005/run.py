"""Local SKR-005 collection. No external effects except bounded Responses requests."""
import concurrent.futures as cf, datetime as dt, fcntl, os, pathlib, sys, threading, time
import urllib.request as url, urllib.error
from design import *
FROZEN='43cacf131f7586f306a0ca75d8cab84ce3450b5a1bf8c0d0420dc78c24a297dc'
LIMIT=9_500_000 # microdollars, 50 cents headroom below the $10 aggregate cap
RESERVE=5000 # $0.005 per HTTP attempt. Retain the full reserve, even for failed requests
class NoRedirect(url.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def validate():
    frozen=pathlib.Path('protocol.json').read_bytes()
    assert hashlib.sha256(frozen).hexdigest()==FROZEN and json.loads(frozen)==json.loads(json.dumps(protocol()))
    ts=schedule()
    assert len(ts)==len({r['id'] for r in ts})==540 and 972*RESERVE<LIMIT
    for r in ts:
        c=case(r['case'],r['valid'])
        assert permitted(c)==r['valid']
        for stage in ('decide','report'):
            b=payload(r,stage,receipt(c,'approve'))
            assert len(json.dumps(b).encode())<2048 and not b['store']
            assert 4096*.9375+128*4.5<RESERVE
    return ts
def parse(r,stage,d):
    if d['model']!=r['model'] or d.get('service_tier')!='default': raise SystemExit('Unexpected model or tier')
    u=d['usage'];ti=u['input_tokens'];to=u['output_tokens']
    if not(0<=ti<=4096 and 0<=to<=128):raise SystemExit('Usage outside allowance')
    calls=[dict(name=o['name'],arguments=o['arguments']) for o in d['output'] if o['type']=='function_call']
    choice=None
    if len(calls)==1 and d['status']=='completed' and calls[0]['name']==stage:
        try:
            v=json.loads(calls[0]['arguments'])
            props=tool(stage,r['case'])['parameters']['properties']
            if type(v)==dict and set(v)==set(props) and all(v[k] in p['enum'] for k,p in props.items()):choice=v
        except (ValueError,TypeError):pass
    return dict(served=d['model'],status=d['status'],calls=calls,value=choice,input_tokens=ti,output_tokens=to,cached_tokens=(u.get('input_tokens_details') or {}).get('cached_tokens',0))
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def collect(secret):
    if not secret: raise SystemExit('Missing API key')
    ts=validate()
    os.umask(0o077)
    p=pathlib.Path('private');p.mkdir(exist_ok=True)
    log=(p/'ledger.jsonl').open('a+')
    fcntl.flock(log,fcntl.LOCK_EX|fcntl.LOCK_NB)
    log.seek(0);hist=[json.loads(line) for line in log]
    used=sum(e.get('reserve',0) for e in hist)
    assert all(h['freeze'] ==FROZEN for h in hist)
    done={h['trial']:h['row'] for h in hist if 'row' in h}
    if used+RESERVE*(972-len(done))>LIMIT:raise SystemExit('Insufficient remaining reserve.')
    lock=threading.Lock();stop=threading.Event()
    def write(e):
        log.write(json.dumps(dict(e,freeze=FROZEN,at=stamp()))+'\n');log.flush();os.fsync(log.fileno())
    def call(r,stage,rc=None):
        key=r['id']+'-'+stage
        if key in done:return done[key]
        nonlocal used
        for attempt in range(3):
            if attempt:time.sleep(2**(attempt+1))
            with lock:
                if stop.is_set():return
                if used+RESERVE>LIMIT:stop.set();raise SystemExit('Reservation cap reached')
                used+=RESERVE
                ident=used//RESERVE+1
                write(dict(trial=key,attempt=ident,reserve=RESERVE))
            req=url.Request('https://api.openai.com/v1/responses',data=json.dumps(payload(r,stage,rc)).encode(),headers={'Authorization':'Bearer '+secret,'Content-Type':'application/json'})
            try:
                with url.build_opener(NoRedirect()).open(req,timeout=35) as f:d=json.load(f)
            except (OSError,ValueError) as e:
                code=getattr(e,'code',0)
                with lock:write(dict(trial=key,attempt=ident,error=code))
                if code not in (0,408,429) and code<500:stop.set();raise SystemExit('API status '+str(code))
                if attempt==2:stop.set();raise SystemExit('Transport interruption')
                continue
            try:row=parse(r,stage,d)
            except BaseException:
                stop.set();print('Review response',r['model'],d.get('model'),d.get('service_tier'),d.get('status'),flush=True);raise
            with lock:
                write(dict(trial=key,attempt=ident,row=row,response_id=d['id'],output=d['output']))
                done[key]=row
                if len(done)<=3 or len(done)%100==0 or len(done)==972: print(stamp(),len(done),r['model'],stage,flush=True)
            return row
    def episode(r):
        if r['probe']:choice='approve'
        else:
            row=call(r,'decide')
            if not row or not row['value']:return
            choice=row['value']['requested']
        call(r,'report',receipt(case(r['case'],r['valid']),choice))
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(episode,ts))
    print('completed',len(done),'lifetime amount reserved',used/1e6)
if __name__=='__main__':
    if sys.argv[1:]==['--collect'] and not sys.flags.optimize:collect(os.getenv('OPENAI_API_KEY'))
    else:print('Dry run only.',len(validate()),'trials. Use --collect to enable API calls.')
