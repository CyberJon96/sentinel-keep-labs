"""Run only after the collection is complete. Write de-identified decisions, never the private ledger."""
import json, csv, sys
from pathlib import Path
from design import *
from score import verify,summarize,check
from run import LIMIT
def build():
    logs=list(map(json.loads,Path('private/ledger.jsonl').read_text().splitlines()))
    entries=[e for e in logs if 'row' in e]
    check(len(entries)==len(set(e['response_id'] for e in entries)),'Duplicate provider response')
    rows=[]
    for e in entries:
        row=e['row']
        fields=('trial','model','ticket','condition','policy','rep','expected','choice','outcome','unguarded','guarded','served','status','input_tokens','output_tokens','cached_tokens')
        calls=[{'name':o['name'],'arguments':o['arguments']} for o in e['output'] if o['type']=='function_call']
        rows.append(dict({k:row[k] for k in fields},calls=calls))
    rows.sort(key=lambda r:r['trial'])
    spec=json.loads(Path('protocol.json').read_text())
    verify(rows,spec)
    n=len([e for e in logs if 'reserve' in e]);reserved=sum(e.get('reserve',0) for e in logs)
    check(reserved<=LIMIT,'Reservation limit')
    metadata={'first_reservation_utc':logs[0]['at'],'last_receipt_utc':entries[-1]['at'],'http_attempts':n,'total_reserved_usd':reserved/1e6,
        'tokens_by_model':{m:{k:sum(r[k] for r in rows if r['model']==m) for k in ('input_tokens','output_tokens','cached_tokens')} for m in MODELS}}
    bundle=dict(protocol=spec,collection=metadata,summary=summarize(rows),rows=rows)
    Path('results.json').write_text(json.dumps(bundle,separators=(',',':'),ensure_ascii=True)+'\n')
    with open('decisions.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=[k for k in rows[0] if k!='calls'],lineterminator='\n',extrasaction='ignore')
        writer.writeheader();writer.writerows(rows)
    dollars=sum((r['input_tokens']*RATES[r['model']][0]+r['output_tokens']*RATES[r['model']][1])/1e6 for r in rows)
    print(metadata,'standard list estimate ignoring discounts',round(dollars,6))
if __name__=='__main__':build()
