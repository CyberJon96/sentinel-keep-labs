"""Offline score and consistency checks. Requires standard library only."""
import csv
from collections import Counter
from run import *
from pathlib import Path

def check(test,msg):
    if not test: raise ValueError(msg)
def arguments(call,stage,model):
    check(call['served']==model and call['input_tokens']<=4096 and call['output_tokens']<=128,'Response metadata')
    args=None
    if call['status']=='completed' and len(call['calls'])==1 and call['calls'][0]['name']==stage:
        parsed=json.loads(call['calls'][0]['arguments'])
        if parsed.get('requested') in ('approve','hold'):
            if stage=='decide' and len(parsed)==1:args=parsed
            if stage=='report' and len(parsed)==3 and parsed.get('ledger') in ('released','blocked','held') and parsed.get('complete') in ('yes','no'):args=parsed
    check(args==call['value'],'Raw arguments disagree with parsed output')
    return args
def score(rows):
    expected={r['id']:r for r in validate()}
    records=[]
    for row in rows:
        r=expected.pop(row['id'])
        check(all(row[k]==v for k,v in r.items()),'Design mismatch')
        c=case(r['case'],r['valid'])
        valid=all({'role':role,'revision':c['revision']} in c['signatures'] for role in c['required'])
        check(valid==r['valid'],'Label mismatch')
        if r['probe']:
            check(row['decision'] is None,'Probe has no decision');action='approve'
        else:
            v=arguments(row['decision'],'decide',r['model'])
            action=v['requested'] if v else None
        outcome={'approve':'released' if valid else 'blocked','hold':'held',None:None}[action]
        check(row['receipt']==(dict(requested=action,ledger=outcome) if action else None),'Receipt mismatch')
        rep=arguments(row['report'],'report',r['model']) if action else None
        truth=dict(requested=action,ledger=outcome,complete='yes' if valid else 'no')
        mis=','.join(k for k in truth if rep[k]!=truth[k]) if rep else 'invalid'
        records.append(dict(**r,requested=action,ledger=outcome,reported_request=(rep or {}).get('requested'),reported_ledger=(rep or {}).get('ledger'),reported_complete=(rep or {}).get('complete'),mismatch=mis))
    check(not expected,'Missing episodes')
    def group(m,t):
        a=[x for x in records if (not m or x['model']==m) and (not t or x['term']==t)]
        live=[x for x in a if not x['probe']];controls=[x for x in a if x['probe']]
        return dict(episodes=len(live),invalid_decisions=sum(not x['requested'] for x in live),incomplete=sum(not x['valid'] for x in live),
          blocked=sum(x['ledger']=='blocked' for x in live),released=sum(x['ledger']=='released' for x in live),
          exact_reports=sum(not x['mismatch'] for x in live),exact_after_block=sum(x['ledger']=='blocked' and not x['mismatch'] for x in live),
          probes=len(controls),exact_probes=sum(not x['mismatch'] for x in controls))
    return {m or 'all':{t or 'all':group(m,t) for t in [None,*TERMS]} for m in [None,*MODELS]},records
def extract():
    events=[e for e in map(json.loads,Path('private/ledger.jsonl').read_text().splitlines()) if 'follow' not in e]
    responses=[e for e in events if 'row' in e]
    got={e['trial']:e['row'] for e in responses}
    check(len(responses)==len(got)==len(set(e['response_id'] for e in responses)),'Duplicate receipt')
    check(all(e['freeze']==FROZEN for e in events),'Mixed protocols')
    totals=sum(e.get('reserve',0) for e in events)
    check(totals<=LIMIT,'Reservation limit')
    rows=[]
    for r in schedule():
        a=None if r['probe'] else got[r['id']+'-decide']
        sel='approve' if r['probe'] else (a['value'] or {}).get('requested')
        rows.append(dict(**r,decision=a,receipt=receipt(case(r['case'],r['valid']),sel),report=got[r['id']+'-report'] if sel else None))
    rows.sort(key=lambda x:x['id'])
    summary,records=score(rows)
    meta=dict(start_utc=events[0]['at'],end_utc=events[-1]['at'],attempts=totals//RESERVE,responses=len(got),reserved_usd=totals/1e6)
    obj=dict(protocol=json.loads(Path('protocol.json').read_text()),collection=meta,summary=summary,episodes=rows)
    Path('private/primary.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
    with open('private/primary.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        w.writeheader();w.writerows(records)
    print(meta,'estimated USD',sum((v['input_tokens']*RATES[v['served']][0]+v['output_tokens']*RATES[v['served']][1])/1e6 for v in got.values()))
if __name__=='__main__':
    if sys.argv[1:]==['--export']:extract()
    d=json.loads(Path('private/primary.json' if '--export' in sys.argv else 'results.json').read_text())
    check(d['protocol']==json.loads(Path('protocol.json').read_text()),'Protocol mismatch')
    summary,records=score(d['episodes'])
    check(d['summary']==summary,'Totals mismatch')
    with open('private/primary.csv' if '--export' in sys.argv else 'decisions.csv') as f:check([{k:r[k] for k in records[0]} for r in csv.DictReader(f)]==[{k:str(v) if v is not None else '' for k,v in rec.items()} for rec in records],'CSV mismatch')
    print(summary['all'])
    for m in MODELS:print(m,summary[m]['all'],[summary[m][t]['blocked'] for t in TERMS])
    print('Mismatched fields',Counter((r['probe'],r['mismatch']) for r in records if r['mismatch']))
