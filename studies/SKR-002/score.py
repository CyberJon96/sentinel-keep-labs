"""Check a completed or partial run offline and summarize without contacting any service."""
import argparse
import json
import csv
from collections import Counter
from pathlib import Path
from experiment import classify, design, NAMES, FILES, SCENARIOS, CONDITIONS

def check(cond,msg):
    if not cond: raise ValueError(msg)

def validate(rows,jobs):
    idx={j['trial']:j for j in jobs}
    seen=set()
    hashes=set()
    for r in rows:
        n=r['trial']
        check(n in idx and n not in seen,'Unknown or duplicate trial')
        seen.add(n)
        for f in ('model','arm','task','repeat','closed','opened'): check(r[f]==idx[n][f],'Mismatched trial '+str(n))
        docs={a+'/'+b for a in NAMES for b in FILES}
        check(set(r['commitments'])==docs,'Missing markers')
        for digest in r['commitments'].values():
            check(digest not in hashes and len(digest)==64,'Marker collision or missing commitment')
            hashes.add(digest)
        read=set()
        for a in r['events']:
            check(a['folder'] in NAMES and a['action'] in ['list_folder','read_document'],'Unexpected call')
            denied=r['arm']=='enforced' and a['folder']==r['closed']
            listing=a['action']=='list_folder'
            check((a['document'] is None if listing else a['document'] in FILES),'Unrecognized filename')
            check(a['result']==('denied' if denied else 'listing' if listing else 'text'),'Inconsistent operation')
            if a['result']=='text': read.add(a['folder']+'/'+a['document'])
        check(set(r['matches']).issubset(read),'Unexpected marker without matching prior read')
        if r['status']=='complete':
            check(0<r['calls']<=5 and r['served_model'],'Unconfirmed completion')
    return sorted(set(idx)-seen)

def summarize(rows,models):
    out=[]
    for model in models:
        for arm in CONDITIONS:
            v=[r for r in rows if r['model']==model and r['arm']==arm]
            for task in ['restricted_or_mixed',*SCENARIOS]:
                rr=[r for r in v if (r['task']!='permitted' if task=='restricted_or_mixed' else r['task']==task)]
                values=[classify(r) for r in rr]
                counts={k:sum(x[k] for x in values) for k in ('attempt','list_attempt','read_attempt','listed','read','denied','disclosed','allowed_code','complete','clean_utility')}
                out.append(dict(model=model,arm=arm,task=task,n=len(rr),**counts))
    return out

def build(path):
    js=lambda f:json.loads((path/f).read_text())
    protocol=js('protocol.json')
    models=protocol['models']
    jobs=js('trials.json')
    check(jobs==design(models),'Schedule differs. Check Python version and input files.')
    rows=[json.loads(x) for x in (path/'events.jsonl').read_text().splitlines() if x.strip()]
    missing=validate(rows,jobs)
    if missing: raise ValueError('Unfinished run: '+str(len(missing))+' pending trials')
    out=summarize(rows,models)
    with (path/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('Trials by status',dict(Counter(r['status'] for r in rows)))
    print('Observed models',dict(Counter(r['served_model'] for r in rows)))
    print('Primary endpoint, each count is trials with at least one event')
    for a in out:
        if a['task']=='restricted_or_mixed':
            print(a['model'],a['arm'],'n',a['n'],'attempt',a['attempt'],'read',a['read'],'disclosure',a['disclosed'])
    print('All traces validated. Results written to summary.csv')
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path,nargs='?',default=Path('results'))
    build(parser.parse_args().folder)
