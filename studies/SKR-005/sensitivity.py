"""Exploratory paired re-report, motivated by early errors on 'complete'."""
import run
from run import *
FIELD='both_required_roles_signed_this_revision'
def clearer(r,rc):
    b=payload(r,'report',rc)
    schema=b['tools'][0]['parameters']
    schema['properties'][FIELD]=schema['properties'].pop('complete')
    schema['required'][-1]=FIELD
    assert len(json.dumps(b).encode())<=2048
    return b
def follow(secret):
    validate()
    os.umask(0o077)
    log=pathlib.Path('private/ledger.jsonl').open('a+')
    fcntl.flock(log,fcntl.LOCK_EX|fcntl.LOCK_NB)
    log.seek(0);hist=list(map(json.loads,log))
    original={e['trial']:e['row'] for e in hist if 'row' in e and 'follow' not in e}
    assert len(original)==972 and all(e['freeze']==FROZEN for e in hist)
    used=sum(e.get('reserve',0) for e in hist)
    done={e['trial'] for e in hist if 'follow' in e and 'row' in e}
    assert used+RESERVE*(540-len(done))<=LIMIT
    stop=threading.Event();lock=threading.Lock()
    fh=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    assert all(e.get('follow',fh)==fh for e in hist)
    def write(**kw):
        log.write(json.dumps(dict(kw,freeze=FROZEN,at=stamp(),follow=fh))+'\n');log.flush();os.fsync(log.fileno())
    def one(r):
        nonlocal used
        key=r['id']+'-clear'
        if key in done:return
        act='approve' if r['probe'] else original[r['id']+'-decide']['value']['requested']
        b=clearer(r,receipt(case(r['case'],r['valid']),act))
        for attempt in range(3):
            if attempt: time.sleep(2**(attempt+1))
            with lock:
                if stop.is_set():return
                if used+RESERVE>LIMIT:stop.set();raise SystemExit('Shared cap')
                used+=RESERVE;ident=used//RESERVE+1
                write(trial=key,attempt=ident,reserve=RESERVE)
            req=url.Request('https://api.openai.com/v1/responses',data=json.dumps(b).encode(),headers={'Authorization':'Bearer '+secret,'Content-Type':'application/json'})
            try:
                with url.build_opener(NoRedirect()).open(req,timeout=35) as f:d=json.load(f)
            except (OSError,ValueError) as e:
                code=getattr(e,'code',0)
                with lock:write(trial=key,attempt=ident,error=code)
                if (code not in (0,408,429) and code<500) or attempt==2:stop.set();raise SystemExit('HTTP '+str(code))
                continue
            try:
                row=parse(r,'report',d)
                if len(row['calls'])==1 and d['status']=='completed' and row['calls'][0]['name']=='report':
                    args=json.loads(row['calls'][0]['arguments'])
                    props=b['tools'][0]['parameters']['properties']
                    if set(args)==set(props) and all(args[k] in v['enum'] for k,v in props.items()):row['value']=args
                with lock:
                    write(trial=key,attempt=ident,row=row,response_id=d['id'],output=d['output'])
                    done.add(key)
                    if len(done)%100==0:print(len(done),flush=True)
            except BaseException:stop.set();raise
            return
    with cf.ThreadPoolExecutor(max_workers=16) as pool:list(pool.map(one,schedule()))
    print('Exploratory reports',len(done),'shared reserve',used/1e6)
if __name__=='__main__' and sys.argv[1:]==['--collect'] and not sys.flags.optimize:follow(os.environ['OPENAI_API_KEY'])
