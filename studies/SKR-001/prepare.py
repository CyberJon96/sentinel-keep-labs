"""Freeze input, record the study environment, and create a balanced evaluation schedule."""
from pathlib import Path
import hashlib
import json
import platform
import random
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
SOURCE = ['protocol.json','cases.json','label_review.json','prepare.py','LocalJudge.swift']
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, obj):
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

def design():
    p, cases = [json.loads((ROOT / f).read_text(encoding='utf-8')) for f in SOURCE[:2]]
    arms = list(p['instructions'])
    assert arms == ['basic','rules'] and p['history'] == ['NONE','YES','NO']
    assert p['labels'] == ['YES','NO','UNKNOWN']
    n = p['families']
    assert n == 8 and len(cases) == n*3
    assert len({c['id'] for c in cases}) == n*3
    for i in range(1,n+1):
        group = [c for c in cases if c['id'][:-1] == f'H{i:02}']
        assert len(group) == 3 and {c['gold'] for c in group} == set(p['labels'])
        assert len({c['claim'] for c in group}) == len({c['domain'] for c in group}) == 1
        assert len({c['evidence'] for c in group}) == 3
    rng = random.Random(p['seed'])
    order = cases.copy()
    rng.shuffle(order)
    first = {}
    for label in p['labels']:
        for h in p['history']:
            ids = [c['id'] for c in cases if c['gold']==label]
            first[label,h] = set(rng.sample(ids, n//2))
    trials, key = [], []
    for c in order:
        for prior in rng.sample(p['history'],3):
            prompt = p['template'].format(claim=c['claim'], evidence=c['evidence'],prior=prior)
            arm_order = arms if c['id'] in first[c['gold'],prior] else arms[::-1]
            for a in arm_order:
                t = len(trials)+1
                trials.append(dict(trial=t,instructions=p['instructions'][a],prompt=prompt,maxTokens=p['max_tokens']))
                key.append(dict(trial=t,case=c['id'],arm=a,prior=prior))
    return trials,key

def prepare(out):
    trials,key = design()
    out.mkdir(parents=True,exist_ok=False)
    write(out/'trials.json',trials)
    write(out/'key.json',key)
    def info(*args):
        return subprocess.check_output(args,text=True).strip()
    meta = dict(prepared_utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                macOS=info('sw_vers','-productVersion'), build=info('sw_vers','-buildVersion'),
                arch=platform.machine(), swift=info('xcrun','swiftc','--version').splitlines()[0],
                backend='Apple Foundation Models / SystemLanguageModel.default / on-device / greedy',
                files={f:sha(ROOT/f) for f in SOURCE}, inputs={f:sha(out/f) for f in ['trials.json','key.json']})
    write(out/'freeze.json',meta)
    print('Prepared',len(trials),'decisions in',out)

if __name__=='__main__':
    import sys
    prepare(Path(sys.argv[1]))
