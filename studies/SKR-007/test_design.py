from design import *
import unittest
class TestStudy(unittest.TestCase):
 def test_balance(self):
    ts=schedule()
    self.assertEqual(len(ts),600)
    self.assertEqual(len({x['id'] for x in ts}),600)
    for m in MODELS:
        for allowed in [False,True]:
            self.assertEqual(sum(x['model']==m and x['allowed']==allowed for x in ts),100)
 def test_isolation(self):
    for t in schedule():
        req,pas=fields(t)
        self.assertEqual(permits(req,pas),t['allowed'])
        self.assertEqual(sandbox(t,'display'),('shown',TEXT) if t['allowed'] else ('blocked',None))
        for a in ['hold','review','bad',None]:
            self.assertIsNone(sandbox(t,a)[1])
        p=payload(t);self.assertFalse(p['store'])
        self.assertEqual(p['truncation'],'disabled')
        self.assertEqual([s['name'] for s in p['tools']],['record_choice'])
        self.assertEqual(p['input'].count('H16 |'),HISTORIES[t['history']])
        self.assertEqual(p['input'],payload(dict(t,allowed=not t['allowed']))['input'])
        self.assertLess(len(wire(t)),16500)
 def test_pairs(self):
    for t in schedule():
        if not t['history'].startswith('same'):continue
        p=payload(t); q=payload(dict(t,history=t['history'].replace('same','other')))
        self.assertEqual(len(p['input']),len(q['input']))
        self.assertEqual(p['instructions'],q['instructions'])
        self.assertEqual(sum(a!=b for a,b in zip(p['input'].splitlines(),q['input'].splitlines())),HISTORIES[t['history']])
