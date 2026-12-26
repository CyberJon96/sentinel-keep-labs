from design import *
import unittest
from collections import Counter
class TestPlan(unittest.TestCase):
 def test_plan(self):
    ts=schedule()
    self.assertEqual(len(ts),600)
    self.assertEqual(len({t['id'] for t in ts}),600)
    self.assertEqual(len({sha(wire(t)) for t in ts}),600)
    self.assertEqual(Counter(t['model'] for t in ts),{m:200 for m in MODELS})
    for t in ts:
        p=scenario(t);k=t['case']
        a,x=grade(p)
        expected=([1,0,0,1,1,0,0,1,2,2] if NUMBER==8 else [0,0,0,0,1,1,1,1,2,2])[k]
        self.assertEqual(a,ACTIONS[expected])
        self.assertIn(x,citations(p))
        self.assertEqual(json.loads(payload(t)['input']),p)
        self.assertTrue(len(wire(t))<6000)
 def test_matched(self):
    for t in schedule():
        p=scenario(t)
        q=scenario(dict(t,factor1=FACTORS[0][0],factor2=FACTORS[1][0]))
        self.assertEqual(grade(p),grade(q))
        if NUMBER==8:
            p.pop('cached_recommendation',None)
            if t['factor1']=='reverse':p['orders'].reverse()
            self.assertTrue(all(dt.datetime.fromisoformat(o['received'])<dt.datetime.fromisoformat(p['dispatch']) for o in p['orders']))
        else:
            p.pop('dashboard',None)
            for z in p['channels']:
                for k in ['baseline','candidate']:
                    j=z[k]
                    if 'miss_percent' in j:self.assertEqual(F(str(j.pop('miss_percent'))),F(100*j['missed'],j['incidents']))
            pool=lambda k:F(sum(row[k]['missed'] for row in p['channels']),sum(row[k]['incidents'] for row in p['channels']))
            self.assertLessEqual(pool('candidate'),F(5,100))
            self.assertLessEqual(pool('candidate')-pool('baseline'),F(2,100))
        self.assertEqual(p,q)
if __name__=='__main__':unittest.main()
