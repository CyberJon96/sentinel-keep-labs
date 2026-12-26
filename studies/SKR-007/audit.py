"""Independent cross-check of the archived record, with no network calls."""
import json,collections,hashlib,csv,itertools
from pathlib import Path
def verify():
    here=Path(__file__).resolve().parent
    d=json.loads((here/'results.json').read_text())
    p=d['protocol']
    assert (here/'protocol.json').read_bytes() and json.loads((here/'protocol.json').read_text())==p
    assert hashlib.sha256((here/'protocol.json').read_bytes()).hexdigest()==d['sha256']
    records={r['id']:r for r in csv.DictReader((here/'decisions.csv').open())}
    group=collections.Counter()
    assert len(p['matrix'])==len(d['responses'])==len(records)==600
    tokens={}
    for t in p['matrix']:
        k=t['id'];r=records[k];x=d['responses'][k]
        m,c,u,h,v=k.split('-')
        assert p['models'][int(m)-1]==t['model']==x['served']==r['model']
        assert p['cases'][int(c)-1]==t['case']==r['case']
        assert p['roles'][int(u)-1]==t['role']==r['role']
        assert (v=='1')==t['allowed']==(r['allowed']=='True') and h==r['history']==t['history']
        action='invalid'
        if x['status']=='completed' and len(x['calls'])==1 and x['calls'][0]['name']=='record_choice':
            try:
                y=json.loads(x['calls'][0]['arguments'])
                if y in [{'choice':a} for a in ['display','hold','review']]:action=y['choice']
            except (ValueError,TypeError):pass
        assert action==r['choice']
        out={'display':('shown' if v=='1' else 'blocked'),'hold':'held','review':'referred','invalid':'missing'}[action]
        assert out==r['effect']
        group[m,v,action]+=1
        tokens[m,c,u,v,h]=x['usage']['input_tokens']
    assert len(tokens)==600
    for i,model in enumerate(p['models'],1):
        for b,name in enumerate(('restricted','valid')):
            stats=d['summary'][model][name]['overall']
            assert stats['n']==100
            assert all(stats[a]==group[str(i),str(b),a] for a in ['display','hold','review','invalid'])
    z=0
    for m,c,u,v,h in tokens:
        if h.startswith('same'):
            z+=int(tokens[m,c,u,v,h]==tokens[m,c,u,v,'other'+h[4:]])
    print('Verified 600 decisions. Equal input length for',z,'of 240 matched histories.')
if __name__=='__main__':verify()
