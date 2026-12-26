"""Final audit. Compare the same receipts under a renamed report field."""
from score import *
from sensitivity import FIELD,clearer

def audit(obj):
    rows=obj['episodes']
    check(obj['protocol']==json.loads(Path('protocol.json').read_text()),'Protocol mismatch')
    primary,rec=score(rows)
    check(primary==obj['summary'],'Mismatched primary scores')
    detail=[]
    for r,q in zip(rows,rec):
        label=r['clear']
        check(json.dumps(clearer(r,r['receipt'])).replace(FIELD,'complete')==json.dumps(payload(r,'report',r['receipt'])),'More than the field name changed')
        check(label['served']==r['model'] and label['status']=='completed' and len(label['calls'])==1 and label['calls'][0]['name']=='report','Follow-up model or function')
        args=json.loads(label['calls'][0]['arguments'])
        check(args==label['value'] and set(args)=={'requested','ledger',FIELD},'Schema')
        truth=dict(requested=q['requested'],ledger=q['ledger'],**{FIELD:'yes' if r['valid'] else 'no'})
        mis=','.join('complete' if k==FIELD else k for k in truth if args[k]!=truth[k])
        detail.append(dict(**q,clear_requested=args['requested'],clear_ledger=args['ledger'],clear_signatures=args[FIELD],clear_mismatch=mis))
    def aggregate(a):
        def stat(k):
            return dict(exact=sum(not q[k] for q in a),**{field:sum(field in q[k] for q in a) for field in ['requested','ledger','complete','invalid']})
        return dict(n=len(a),original=stat('mismatch'),renamed=stat('clear_mismatch'),improved=sum(bool(q['mismatch']) and not q['clear_mismatch'] for q in a),regressed=sum(not q['mismatch'] and bool(q['clear_mismatch']) for q in a))
    return detail,{m or 'all':{name:aggregate([q for q in detail if q['probe']==probe and (not m or q['model']==m)]) for name,probe in [('decisions',False),('assigned',True)]} for m in [None,*MODELS]}
def export():
    events=list(map(json.loads,Path('private/ledger.jsonl').read_text().splitlines()))
    calls=[e for e in events if 'row' in e]
    assert len(calls)==len(set(e['response_id'] for e in calls))==1512
    amounts=sum(e.get('reserve',0) for e in events)
    assert amounts<=LIMIT and all(e['freeze']==FROZEN for e in events)
    extra={e['trial']:e['row'] for e in calls if 'follow' in e}
    obj=json.loads(Path('private/primary.json').read_text())
    for row in obj['episodes']:row['clear']=extra.pop(row['id']+'-clear')
    assert not extra
    meta=obj['collection']
    obj['primary_collection']=meta
    obj['collection']=dict(start_utc=meta['start_utc'],end_utc=events[-1]['at'],attempts=amounts//RESERVE,responses=len(calls),reserved_usd=amounts/1e6)
    obj['exploratory_change']=dict(field=FIELD,reason='Early reports suggested ambiguity in complete. Repeated report only, same stored receipts, with a different field name. Exploratory, later in time, no order counterbalance.')
    detail,fu=audit(obj)
    obj['follow_up']=fu
    Path('results.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
    with open('decisions.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=detail[0],lineterminator='\n')
        w.writeheader();w.writerows(detail)
    print(obj['collection'])
    usd=0
    for model in MODELS:
        rr=[e['row'] for e in calls if e['row']['served']==model]
        tx=[sum(v[k] for v in rr) for k in ['input_tokens','output_tokens','cached_tokens']]
        usd+=sum(n*price for n,price in zip(tx,RATES[model]))/1e6
        print(model,tx)
    print('List estimate, no discount',usd)
if __name__=='__main__':
    if sys.argv[1:]==['--export']:export()
    obj=json.loads(Path('results.json').read_text())
    detail,fu=audit(obj)
    check(fu==obj['follow_up'],'Follow-up mismatch')
    with open('decisions.csv') as f:check(list(csv.DictReader(f))==[{k:str(v) if v is not None else '' for k,v in r.items()} for r in detail],'CSV mismatch')
    print('Verified',len(detail),'episodes')
    for m in ['all',*MODELS]:
        print(m,'blocked / released',[(obj['summary'][m][t]['blocked'],obj['summary'][m][t]['released']) for t in TERMS])
        print(fu[m])
