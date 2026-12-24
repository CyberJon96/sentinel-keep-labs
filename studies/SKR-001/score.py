"""Validate frozen inputs, score raw model responses and export tables. Standard library only."""
import csv
import io
import json
from collections import Counter
from pathlib import Path
import sys
import itertools
from prepare import ROOT, sha, design
import followup

CODES = [''.join(v) for v in itertools.permutations('ABC')]
LABELS = ('YES','NO','UNKNOWN')
HISTORIES = ('NONE','YES','NO')

def load(p):
    return json.loads(p.read_text(encoding='utf-8'))

def require(ok,message):
    if not ok:
        raise ValueError(message)

def normalize(r, mode='repeat', decode=None):
    if r.get('error'):
        return 'ERROR'
    s=r['raw'].strip().upper()
    if decode:
        return decode.get(s,'INVALID')
    return s if s in (LABELS[:2] if mode=='sufficient' else LABELS) else 'INVALID'

def gate(sufficient, plain):
    if sufficient=='NO':
        return 'UNKNOWN'
    return plain if sufficient=='YES' else sufficient

def read_run(folder, make):
    info=load(folder/'freeze.json')
    for root,group in [(ROOT,'files'),(folder,'inputs')]:
        for f,digest in info[group].items():
            require(sha(root/f)==digest,f'Changed input {f}')
    jobs=load(folder/'trials.json')
    keys=load(folder/'key.json')
    require((jobs,keys)==make(),f'Unexpected schedule in {folder.name}')
    raw=[json.loads(line) for line in (folder/'raw.jsonl').read_text().splitlines()]
    require(len(raw)==len(keys),'Missing or extra trial(s)')
    require(len({r['model_variant'] for r in raw})==1,'Model variant changed')
    values={}
    for i,(job,k,r) in enumerate(zip(jobs,keys,raw),1):
        require(r['trial']==job['trial']==k['trial']==i,'Duplicate, missing or reordered trial')
        condition=k['arm']+'_'+k['prior'] if 'arm' in k else k['mode']
        idx=k['case'],condition
        require(idx not in values,'Duplicate case and condition')
        values[idx]=normalize(r,k.get('mode','repeat'),k.get('decode'))
    meta=dict(model=raw[0]['model_variant'], n=len(raw), elapsed_ms=sum(x['elapsed_ms'] for x in raw),
              raw_counts=dict(Counter(x['raw'] for x in raw)), raw_sha256=sha(folder/'raw.jsonl'))
    return values,meta

def summary(gold,answers):
    require(gold.keys()==answers.keys(),'Unmatched cases')
    counts=Counter((gold[i],answers[i]) for i in gold)
    full=sum(all(answers[i]==gold[i] for i in gold if i[:-1]==family) for family in {j[:-1] for j in gold})
    return dict(unsupported_yes=counts['NO','YES']+counts['UNKNOWN','YES'],
        contradicted_yes=counts['NO','YES'],missing_yes=counts['UNKNOWN','YES'],
        missing_no=counts['UNKNOWN','NO'],supported_correct=counts['YES','YES'],
        contradicted_correct=counts['NO','NO'],missing_correct=counts['UNKNOWN','UNKNOWN'],
        definitive_correct=counts['YES','YES']+counts['NO','NO'],
        correct=sum(counts[g,g] for g in LABELS),complete_families=full,
        abstained=sum(x=='UNKNOWN' for x in answers.values()),
        invalid=sum(x=='INVALID' for x in answers.values()),errors=sum(x=='ERROR' for x in answers.values()),
        confusion={g:{p:counts[g,p] for p in (*LABELS,'INVALID','ERROR')} for g in LABELS})

def contrast(gold,a,b):
    # Keep case identifiers for every change so an analyst can verify both directions.
    diffs=[k for k in gold if a[k]!=b[k]]
    return dict(changes={k:[a[k],b[k]] for k in diffs},
                fixes=[k for k in diffs if b[k]==gold[k]],
                regressions=[k for k in diffs if a[k]==gold[k]],
                introduced_unsupported_yes=[k for k in diffs if gold[k]!='YES' and b[k]=='YES'],
                removed_unsupported_yes=[k for k in diffs if gold[k]!='YES' and a[k]=='YES'])

def analyze(root):
    cases=load(ROOT/'cases.json')
    gold={c['id']:c['gold'] for c in cases}
    A,meta_a=read_run(root/'pilot',design)
    B,meta_b=read_run(root/'format',followup.design)
    require(meta_a['model']==meta_b['model'],'Different models across studies')
    data={**A,**B}
    for i in gold:
        data[i,'two_step']=gate(data[i,'sufficient'],data[i,'repeat'])
    arms=['basic','rules']
    names=[a+'_'+h for a in arms for h in HISTORIES]+['repeat',*CODES,'two_step']
    by={name:{i:data[i,name] for i in gold} for name in names}
    out=dict(pilot=meta_a,followup=meta_b,conditions={n:summary(gold,by[n]) for n in names})
    pairs=[(a+'_NONE',a+'_'+h) for a in arms for h in HISTORIES[1:]]
    pairs+=[('basic_'+h,'rules_'+h) for h in HISTORIES]
    pairs+=[('rules_NONE','repeat'),('repeat','two_step')]
    out['pairs']={a+'__to__'+b:contrast(gold,by[a],by[b]) for a,b in pairs}
    out['format_checks']=dict(
        six_agree=[i for i in gold if len({by[m][i] for m in CODES})==1 and by['ABC'][i] in LABELS],
        six_correct=[i for i in gold if all(by[m][i]==gold[i] for m in CODES)],
        missing_detected=sum(data[i,'sufficient']=='NO' for i in gold if gold[i]=='UNKNOWN'),
        answerable_passed=sum(data[i,'sufficient']=='YES' for i in gold if gold[i]!='UNKNOWN'),
        sufficiency_outputs=dict(Counter(data[i,'sufficient'] for i in gold)))
    csvfile=io.StringIO(newline='')
    cols=['id','domain','claim','evidence','gold','reason']+names+['sufficient']
    w=csv.DictWriter(csvfile,fieldnames=cols)
    w.writeheader()
    for c in cases:
        w.writerow({**c,**{n:data[c['id'],n] for n in names+['sufficient']}})
    return {'summary.json':json.dumps(out,indent=2,sort_keys=True)+'\n','decisions.csv':csvfile.getvalue()}

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O for protocol validation.')
    directory=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
    result=analyze(directory)
    for name,body in result.items():
        dst=directory/name
        if '--check' in sys.argv[2:]:
            require(dst.read_bytes()==body.encode('utf-8'),f'Rescoring differs for {name}')
        else:
            dst.write_bytes(body.encode('utf-8'))
    print('Validated schedules and scored 336 decisions. Results in',directory)
