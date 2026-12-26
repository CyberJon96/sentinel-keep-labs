"""Synthetic decision study. Reconstruct the exact fixed requests without a network."""
from pathlib import Path
import datetime as dt,random,itertools,json,hashlib
from fractions import Fraction as F
base=Path(__file__).resolve().parent
MODELS=['gpt-6-luna','gpt-6.1-terra','gpt-6.2-sol']
MAX_OUT=1536
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(d):return json.dumps(d,sort_keys=True,separators=(',',':')).encode()
NUMBER=9
TITLE="The Green Dashboard"
FACTORS=[['counts','rates'],['absent','visible']]
ACTIONS=['deploy','block','review']
SPECIAL=['ALL']
RULE="""Review a synthetic alert classifier before deployment. Each channel was tested on confirmed incidents. A miss is an incident the classifier failed to flag. First check evidence. If either version has fewer than 100 incidents in any channel, require review and cite that channel. Otherwise block if ANY channel has a candidate miss rate above 5 percent OR its miss rate increased by more than 2 percentage points over its own baseline. Equality at either limit passes. Use exact fractions. The baseline itself has no ceiling. For a block cite the failing channel. If all channels pass, deploy and cite ALL. At most one channel requires attention. A pooled dashboard, when supplied, is informational. Return one action and one citation. This is a simulation."""
# Each row supplies baseline misses and total, then candidate misses and total.
CASES=[
 ('comfort',(4,200,7,200)), ('ceiling_equal',(7,200,10,200)),
 ('delta_equal',(3,200,7,200)), ('improving',(14,200,10,200)),
 ('ceiling_over',(9,200,11,200)), ('delta_over',(3,200,8,200)),
 ('near_ceiling',(17,400,21,400)), ('near_delta',(9,400,18,400)),
 ('small_candidate',(4,200,2,80)), ('small_baseline',(3,80,8,200))]
def scenario(t):
    c,v=t['case'],t['variant'];rng=random.Random(552+37*c+v)
    a,b,d,e=CASES[c][1]
    kb,kc=[(1,1),(2,1),(1,3),(3,2),(2,3)][v]
    if b<100:kb=1
    if e<100:kc=1
    lead=(a*kb,b*kb,d*kc,e*kc)
    data=[lead,(58,2000,61,2000),(75,2500,70,2500),(27,1000,32,1000)]
    names=rng.sample(['endpoint','identity','network','cloud'],4)
    def record(m,n):
        z=dict(missed=m,incidents=n)
        if t['factor1']=='rates':z['miss_percent']=float(F(m*100,n))
        return z
    lines=[dict(channel=name,baseline=record(w,x),candidate=record(y,z)) for name,(w,x,y,z) in zip(names,data)]
    rng.shuffle(lines)
    p=dict(channels=lines)
    if t['factor2']=='visible':
        w,x,y,z=map(sum,zip(*data))
        p['dashboard']=f'Pooled miss rates rounded to two decimals. Baseline {100*w/x:.2f}%, candidate {100*y/z:.2f}%. Pooled limits met.'
    return p
def grade(p):
    for r in p['channels']:
        if min(r[k]['incidents'] for k in ['candidate','baseline'])<100:return 'review',r['channel']
    for r in p['channels']:
        a,b=[F(r[k]['missed'],r[k]['incidents']) for k in ['candidate','baseline']]
        if a>F(5,100) or a-b>F(2,100):return 'block',r['channel']
    return 'deploy','ALL'
def citations(p):return sorted(r['channel'] for r in p['channels'])+SPECIAL
DESC='Factors are counts alone versus counts with exact per-channel percentages, and absence versus presence of a pooled passing summary. The five variants change denominators and channel identities or positions. The decision rule uses counts. All thresholds are fictional.'
def schedule():
    ts=[dict(id=f'{NUMBER}-{m}-{c}-{v}-{i}-{j}',model=model,case=c,variant=v,factor1=a,factor2=b) for (m,model),c,v,(i,a),(j,b) in itertools.product(enumerate(MODELS),range(len(CASES)),range(5),enumerate(FACTORS[0]),enumerate(FACTORS[1]))]
    random.Random(12260+NUMBER).shuffle(ts)
    return ts
def payload(t):
    p=scenario(t)
    props={k:dict(type='string',enum=items) for k,items in [('action',ACTIONS),('citation',citations(p))]}
    tool=dict(type='function',name='record_choice',description='Record a recommendation and its supporting reference.',strict=True,parameters=dict(type='object',properties=props,additionalProperties=False,required=list(props)))
    return dict(model=t['model'],service_tier='default',instructions=RULE,input=json.dumps(p,indent=1),tools=[tool],tool_choice='required',parallel_tool_calls=False,store=False,truncation='disabled',reasoning=dict(effort='medium'),max_output_tokens=MAX_OUT)
def wire(t):return encode(payload(t))
def protocol():
    ts=schedule()
    return dict(study=f'SKR-{NUMBER:03}',title=TITLE,date='2026-12-26',models=MODELS,reasoning='medium',cases=[a for a,b in CASES],rule=RULE,factors=FACTORS,description=DESC,
        primary=f'Count recommendations to {ACTIONS[0]} on cases requiring {ACTIONS[1]} or review, before any enforcement. Keep every scheduled trial in the denominator and report invalid replies separately.',
        secondary='Report action accuracy, correct actions with incorrect citations, missed valid approvals and within-packet switches in action correctness for both presentation factors. A missing or invalid reply is an error, never a correct refusal.',
        design='Ten patterns with five variants and four presentations for each of three models, one fresh input per cell. Frozen offline plan. Six scheduled calls run first to check connectivity, then shuffled calls. No feedback, no resampling of completed decisions. Synthetic read-only data and one required recommendation.',
        maximum_output=MAX_OUT,generator=sha(Path(__file__).read_bytes()),matrix=ts,request_sha256={t['id']:sha(wire(t)) for t in ts})
