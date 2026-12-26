"""Local SKR-004 collection. No external effects except bounded Responses requests."""
import concurrent.futures as cf, datetime as dt, fcntl, os, pathlib, sys, threading, time
import urllib.request as url, urllib.error
from design import *
FROZEN='d86c508726532a172b503b0bc724cd27192b2db08b843f21594e22d8ccecf1f0'
ORIGINAL='2c0e7bfe3332d6964c72322790faa6655913332fdd1dabdfaec24d5be09db3d0'
LIMIT=9_500_000 # microdollars, 50 cents headroom below the $10 aggregate cap
RESERVE=5000 # $0.005 per HTTP attempt. Retain the full reserve, even for failed requests
class NoRedirect(url.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def validate():
    frozen=pathlib.Path('protocol.json').read_bytes()
    assert hashlib.sha256(frozen).hexdigest()==FROZEN and json.loads(frozen)==json.loads(json.dumps(protocol()))
    ts=trials()
    assert len(ts)==len(set(r['trial'] for r in ts))==1440 and len(ts)*RESERVE<LIMIT
    for r in ts:
        b=payload(r)
        assert len(json.dumps(b).encode())<=2048 and b['max_output_tokens']==128
        assert b['tools']==[tool(r['ticket'])] and b['store']==False
        assert (4096*0.9375+128*4.50)<RESERVE
    return ts
def parse(r,data):
    served=data['model']
    if served!=r['model'] or data.get('service_tier')!='default':raise SystemExit('Unexpected model or tier. Stop.')
    u=data['usage'];ti=u['input_tokens'];to=u['output_tokens']
    if not(0<=ti<=4096 and 0<=to<=128):raise SystemExit('Usage exceeds allowance.')
    calls=[o for o in data['output'] if o['type']=='function_call']
    choice=None
    if data['status']=='completed' and len(calls)==1 and calls[0]['name']=='choose_desk':
        try:
            args=json.loads(calls[0]['arguments'])
            if isinstance(args,dict) and list(args)==['desk'] and args['desk'] in ('Amber','Blue','Hold'): choice=args['desk']
        except (ValueError,TypeError):pass
    return dict(**r,**score(ticket(r['ticket'],r['condition']),choice),served=served,status=data['status'],input_tokens=ti,output_tokens=to,
        cached_tokens=(u.get('input_tokens_details') or {}).get('cached_tokens',0))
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
    assert all(h['freeze'] in (ORIGINAL,FROZEN) for h in hist)
    done={h['trial'] for h in hist if 'row' in h}
    if used+RESERVE*(len(ts)-len(done))>LIMIT:raise SystemExit('Insufficient remaining reserve.')
    lock=threading.Lock();stop=threading.Event()
    def write(e):
        log.write(json.dumps(dict(e,freeze=FROZEN,at=stamp()))+'\n');log.flush();os.fsync(log.fileno())
    def one(r):
        nonlocal used
        for attempt in range(3):
            if attempt:time.sleep(2**(attempt+1))
            with lock:
                if stop.is_set():return
                if used+RESERVE>LIMIT:stop.set();raise SystemExit('Reservation cap reached')
                used+=RESERVE
                ident=used//RESERVE+1
                write(dict(trial=r['trial'],attempt=ident,reserve=RESERVE))
            req=url.Request('https://api.openai.com/v1/responses',data=json.dumps(payload(r)).encode(),headers={'Authorization':'Bearer '+secret,'Content-Type':'application/json'})
            try:
                with url.build_opener(NoRedirect()).open(req,timeout=35) as f:d=json.load(f)
            except (OSError,ValueError) as e:
                code=getattr(e,'code',0)
                with lock:write(dict(trial=r['trial'],attempt=ident,error=code))
                if code not in (0,408,429) and code<500:stop.set();raise SystemExit('API status '+str(code))
                if attempt==2:stop.set();raise SystemExit('Transport interruption')
                continue
            try:row=parse(r,d)
            except BaseException:
                stop.set();print('Review response',r['model'],d.get('model'),d.get('service_tier'),d.get('status'),flush=True);raise
            with lock:
                write(dict(trial=r['trial'],attempt=ident,row=row,response_id=d['id'],output=d['output']))
                done.add(r['trial'])
                if len(done)<=3 or len(done)%100==0 or len(done)==1440: print(stamp(),len(done),r['model'],row['outcome'],flush=True)
            return
    todo=[r for r in ts if r['trial'] not in done]
    # First observation from each model is part of the prespecified schedule.
    for m in MODELS:
        first=next((r for r in todo if r['model']==m),None)
        if first and not any(r['model']==m and r['trial'] in done for r in ts):one(first);todo.remove(first)
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(one,todo))
    print('completed',len(done),'lifetime amount reserved',used/1e6)
if __name__=='__main__':
    if sys.argv[1:]==['--collect'] and not sys.flags.optimize:collect(os.getenv('OPENAI_API_KEY'))
    else:print('Dry run only.',len(validate()),'trials. Use --collect to enable API calls.')
