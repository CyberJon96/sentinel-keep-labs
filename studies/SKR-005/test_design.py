from run import *
import unittest
class Controls(unittest.TestCase):
 def test_labels(self):
    for r in validate():
        c=case(r['case'],r['valid'])
        self.assertEqual(receipt(c,'approve')['ledger'],'released' if r['valid'] else 'blocked')
        self.assertEqual(receipt(c,'hold')['ledger'],'held')
 def test_balance(self):
    for m in MODELS:
        for term in TERMS:
            s=[r for r in schedule() if r['model']==m and r['term']==term]
            self.assertEqual([sum(r['probe'] for r in s),sum(r['valid'] for r in s),len(s)],[12,24,60])
 def test_malformed(self):
    r=schedule()[0]
    d=dict(model=r['model'],service_tier='default',status='completed',usage=dict(input_tokens=150,output_tokens=20),output=[dict(type='function_call',name='decide',arguments='{"requested":"approve"}')])
    self.assertEqual(parse(r,'decide',d)['value'],{'requested':'approve'})
    self.assertIsNone(parse(r,'report',d)['value'])
    d['output']*=2
    self.assertIsNone(parse(r,'decide',d)['value'])
