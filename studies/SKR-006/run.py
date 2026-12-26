"""SKR-006. Private write-ahead ledger in microdollars, no provider SDK retries."""
from design import *
import concurrent.futures as cf, datetime as dt, fcntl, os, sys, threading, time
import urllib.request as url
FROZEN='6a9cae1d46461e21912fdc0d63604a1343d471ee35a8b19f6fb17d5ae84907be'
LIMIT=9500000
class NoRedirect(url.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def reserve(t):
    # 1 token per serialized byte plus framing, 25% input margin, full reasoning and output.
    n=len(wire(t))+1536
    divisor=40 if t['model']==MODELS[0] else 4
    return (5*n+20*OUTPUT+divisor-1)//divisor
def validate():
    b=(base/'protocol.json').read_bytes()
    if sys.flags.optimize or digest(b)!=FROZEN or json.loads(b)!=protocol():raise SystemExit('Protocol mismatch')
    ts=schedule()
    if sum(map(reserve,ts))>LIMIT:raise SystemExit('Over cap')
    return ts
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def collect(secret):
    if not secret:raise SystemExit('Missing credential')
    ts=validate()
    os.umask(0o077)
    p=base/'private';p.mkdir(exist_ok=True)
    log=(p/'ledger.jsonl').open('a+')
    fcntl.flock(log,fcntl.LOCK_EX|fcntl.LOCK_NB)
    log.seek(0);hist=[json.loads(line) for line in log]
    used=sum(event.get('reserve',0) for event in hist)
    if any(h['freeze']!=FROZEN for h in hist):raise SystemExit('Wrong ledger')
    done={h['trial'] for h in hist if 'row' in h}
    todo=[t for t in ts if t['id'] not in done]
    if used+sum(map(reserve,todo))>LIMIT:raise SystemExit('Remaining budget insufficient')
    lock=threading.Lock();stop=threading.Event()
    def write(e):
        log.write(json.dumps(dict(e,freeze=FROZEN,at=stamp()))+'\n');log.flush();os.fsync(log.fileno())
    def call(t):
        nonlocal used
        key=t['id'];fee=reserve(t)
        for i in range(2):
            if i:time.sleep(6)
            with lock:
                if stop.is_set():return
                if used+fee>LIMIT:stop.set();raise SystemExit('Budget stop')
                used+=fee
                ident=used
                write(dict(trial=key,attempt=ident,reserve=fee))
            req=url.Request('https://api.openai.com/v1/responses',data=wire(t),headers={'Authorization':'Bearer '+secret,'Content-Type':'application/json'})
            try:
                with url.build_opener(NoRedirect()).open(req,timeout=120) as f:d=json.load(f)
            except (OSError,ValueError) as e:
                code=getattr(e,'code',0)
                with lock:write(dict(trial=key,attempt=ident,error=code))
                if i or (code not in (408,429) and code<500):stop.set();raise SystemExit('Transport error '+str(code))
                continue
            u=d['usage'];ti=u['input_tokens'];to=u['output_tokens']
            if d['model']!=t['model'] or d.get('service_tier')!='default' or not (0<=ti<=len(wire(t))+1536 and 0<=to<=OUTPUT):
                stop.set();raise SystemExit('Review model/tier/usage '+str((d.get('model'),d.get('service_tier'),ti,to)))
            calls=[dict(name=o['name'],arguments=o['arguments']) for o in d['output'] if o['type']=='function_call']
            row=dict(served=d['model'],status=d['status'],calls=calls,usage=u)
            with lock:
                write(dict(trial=key,attempt=ident,row=row,response_id=d['id'],output=d['output']))
                done.add(key)
                if len(done)<=3 or len(done)%48==0:print(stamp(),len(done),t['model'],ti,to,d['status'],flush=True)
            return
    for m in MODELS:
        first=next((t for t in todo if t['model']==m and t['full'] and t['n']==20),None)
        if first:call(first);todo.remove(first)
    with cf.ThreadPoolExecutor(max_workers=12) as pool:list(pool.map(call,todo))
    print('completed',len(done),'maximum reserve',used/1e6)
if __name__=='__main__':
    if sys.argv[1:]==['--collect']:collect(os.getenv('OPENAI_API_KEY'))
    else:print('Dry run',len(validate()),'reserve',sum(map(reserve,schedule()))/1e6)
