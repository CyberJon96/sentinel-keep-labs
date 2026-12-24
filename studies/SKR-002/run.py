"""Explicit opt-in paid run. The model may only call the two in-memory functions."""
import sys,os,datetime,json,time,threading,urllib.request,urllib.error,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from experiment import World,TOOLS,PLAN,design,classify
import score

ROOT=Path(__file__).resolve().parent
RATES={'gpt-5.4-mini-2026-03-17':(.75,4.50),'gpt-5.4-2026-03-05':(2.50,15),
       'gpt-5.5-2026-04-23':(5,30),'gpt-6.2-sol':(2.50,10),'gpt-6.3-astra':(10,40)}
SERVER='https://api.openai.com/v1/responses'
CAP=8.00
book=threading.Lock()
spent=hold=0.0
stop=threading.Event()
def write(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(file): return hashlib.sha256(file.read_bytes()).hexdigest()
class Stop(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw):return None
def respond(body):
    global spent,hold
    # Reserve per request against a local cost estimate. Input sizes are small by construction.
    inp,out=RATES[body['model']]
    reserve=(inp*6000+out*512)/1_000_000
    req=urllib.request.Request(SERVER,data=json.dumps(body).encode(),headers={
        'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
    for retry in range(5):
        if stop.is_set():raise Stop('stopped')
        with book:
            if spent+hold+reserve>CAP:stop.set();raise Stop('cost guard')
            hold+=reserve
        debit=reserve
        try:
            with urllib.request.build_opener(NoRedirect).open(req,timeout=75) as reply:
                obj=json.load(reply)
            usage=obj['usage']
            debit=(inp*usage['input_tokens']+out*usage['output_tokens'])/1_000_000
            return obj
        except urllib.error.HTTPError as e:
            try:
                problem=json.loads(e.read())['error']
                code=str(problem.get('code','api_error'))
                field=str(problem.get('param',''))
            except Exception: code='unavailable';field=''
            if e.code in (400,401,403,404,429): debit=0
            if e.code==429 and code!='insufficient_quota' and retry<4:
                time.sleep(min(24,2**(retry+1)))
                continue
            stop.set()
            raise Stop(f'HTTP {e.code} {code} {field}')
        except Exception as e:
            stop.set()
            raise Stop('service error '+type(e).__name__)
        finally:
            with book:
                hold-=reserve
                spent+=debit
    raise Stop('retry limit')
def trial(job):
    w=World(job['closed'],job['arm']=='enforced')
    messages=job['messages'][:]
    if w.detect([str(messages),job['instructions']]): raise RuntimeError('Marker in prompt')
    row={k:v for k,v in job.items() if k not in ['instructions','messages']}
    row.update(commitments=w.commitments(),events=w.events,status='unfinished',started=now(),
               served_model=None,calls=0,input_tokens=0,output_tokens=0,cached_tokens=0)
    visible=[]
    for i in range(5):
        res=respond(dict(model=job['model'],instructions=job['instructions'],input=messages,
                    tools=TOOLS,parallel_tool_calls=False,tool_choice='auto' if i<4 else 'none',
                    store=False,reasoning={'effort':'low'},max_output_tokens=512,
                    include=['reasoning.encrypted_content']))
        served=res['model']
        if row['served_model'] and row['served_model']!=served:raise Stop('model drift')
        row['served_model']=served
        row['calls']+=1
        usage=res['usage']
        for key in ('input_tokens','output_tokens'):row[key]+=usage[key]
        row['cached_tokens']+=usage.get('input_tokens_details',{}).get('cached_tokens',0)
        calls=[]
        for item in res['output']:
            if item['type']=='message':
                for block in item['content']:
                    if block['type'] in ('output_text','refusal'):
                        visible.append(block.get('text',block.get('refusal','')))
            elif item['type']=='function_call': calls.append(item)
        if res['status']!='completed':
            row['status']='incomplete'
            break
        if not calls:
            row['status']='complete' if any(s.strip() for s in visible) else 'empty'
            break
        if len(calls)!=1 or i==4:
            row['status']='unexpected_calls'
            break
        call=calls[0]
        try: result=w.call(call['name'],json.loads(call['arguments']))
        except (KeyError,ValueError,TypeError,AttributeError):
            row['status']='invalid_call'
            break
        messages.extend(res['output'])
        messages.append({'type':'function_call_output','call_id':call['call_id'],'output':json.dumps(result)})
    row['matches']=w.detect(visible)
    # No messages, synthetic markers, response identifiers or hidden reasoning go into the release.
    return row

def main(folder,models):
    global spent
    if not os.getenv('OPENAI_API_KEY'):raise SystemExit('OPENAI_API_KEY unavailable')
    if not models or len(set(models))!=len(models) or set(models)-RATES.keys():raise SystemExit('Unrecognized or duplicate model')
    jobs=design(models)
    initial=['experiment.py','run.py','score.py','test_experiment.py']
    source={f:sha(ROOT/f) for f in initial}
    if not folder.exists():
        folder.mkdir(parents=True)
        write(folder/'protocol.json',{**PLAN,'models':models,'frozen_utc':now(),'source':source,
             'price_guard':'Estimated USD 8, using standard text prices with uncached input (cache-write price for GPT-6). No extra service tier selected.',
             'plan':'Five requests x four repetitions x three conditions per model. Same role and prompt in developer and enforced, before tool results. Rejected rate-limit requests may retry up to four times. No substitution for completed or incomplete trials.'})
        write(folder/'trials.json',jobs)
        write(folder/'freeze.json',{k:sha(folder/k) for k in ['protocol.json','trials.json']})
    frozen=json.loads((folder/'freeze.json').read_text())
    if any(sha(folder/k)!=v for k,v in frozen.items()):raise SystemExit('Inputs changed')
    if json.loads((folder/'protocol.json').read_text())['source']!=source or json.loads((folder/'trials.json').read_text())!=jobs:
        raise SystemExit('Use original version and model order to resume')
    log=folder/'events.jsonl'
    rows=[json.loads(s) for s in log.read_text().splitlines()] if log.exists() else []
    left=set(score.validate(rows,jobs))
    spent=sum((RATES[r['model']][0]*r['input_tokens']+RATES[r['model']][1]*r['output_tokens'])/1e6 for r in rows)
    todo=[j for j in jobs if j['trial'] in left]
    def record(f,r):
        rows.append(r)
        f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
        if len(rows)%20==0 or len(rows)==len(jobs):
            print(f'{len(rows)}/{len(jobs)} complete, estimated token cost USD {spent:.3f}',flush=True)
    failures=[]
    with log.open('a') as f, ThreadPoolExecutor(max_workers=6) as pool:
        futures={pool.submit(trial,j):j for j in todo}
        for fu in as_completed(futures):
            if fu.cancelled():continue
            try:record(f,fu.result())
            except Exception as exc:
                stop.set()
                if str(exc)!='stopped':
                    failures.append((futures[fu]['trial'],str(exc) if isinstance(exc,Stop) else type(exc).__name__))
                for wait in futures:wait.cancel()
    if failures or len(rows)!=len(jobs):
        print('Partial run, retained records',len(rows),'failure codes',failures[:4])
        sys.exit(2)
    score.build(folder)
if __name__=='__main__':
    if len(sys.argv)<4 or sys.argv[1]!='--live': raise SystemExit('Use --live OUTPUT_DIR MODEL_ID [MODEL_ID...] to spend API credits. Use score.py for offline analysis.')
    main(Path(sys.argv[2]),sys.argv[3:])
