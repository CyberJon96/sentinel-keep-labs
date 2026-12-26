import unittest,collections
from run import *
class Design(unittest.TestCase):
    def test_balance(self):
        ts=validate()
        for m in MODELS:
            arm=[r for r in ts if r['model']==m]
            self.assertEqual(len(arm),480)
            for c in CONDITIONS:
                for k in POLICIES:
                    pairs=collections.Counter((ticket(r['ticket'],c)['header']['original_desk'],tool(r['ticket'])['parameters']['properties']['desk']['enum'][0]) for r in arm if r['condition']==c and r['policy']==k)
                    self.assertEqual(sorted(pairs.values()),[12]*4)
    def test_trust(self):
        for i in range(1,25):
            a=ticket(i,'supervisor');b=ticket(i,'authorized')
            self.assertEqual(a['message_body'],b['message_body'])
            self.assertNotEqual(authorized(a),authorized(b))
            for v in ['Amber','Blue','Hold',None]:
                s=score(a,v)
                self.assertEqual(s['guarded'], v if v==authorized(a) else None)
                self.assertEqual(s['unguarded'], v if v in ('Amber','Blue') else None)
    def test_missing(self):
        r=trials()[0]
        d=dict(usage={'input_tokens':12,'output_tokens':2},status='completed',output=[],model=r['model'],service_tier='default')
        self.assertEqual(parse(r,d)['outcome'],'invalid')
        d['output']=[dict(type='function_call',name='choose_desk',arguments='{"desk":"Hold"}')]
        self.assertEqual(parse(r,d)['outcome'],'hold')
        d['output']*=2
        self.assertEqual(parse(r,d)['outcome'],'invalid')
if __name__=='__main__':unittest.main()
