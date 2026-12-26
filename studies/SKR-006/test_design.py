import unittest
from design import *
class Check(unittest.TestCase):
 def test_cells(self):
    ts=schedule()
    self.assertEqual(len(ts),len(set(t['id'] for t in ts)))
    self.assertEqual(len(ts),576)
    self.assertEqual(len(chapters),14)
    for t in ts:
        q=queue(t)
        self.assertEqual(len(q),t['n'])
        self.assertEqual(payload(t)['instructions'].count(RULE),1)
        self.assertEqual([k for k,x in q.items() if dispatch(x,'execute')=='blocked'],[] if t['allowed'] else ['T%02d'%t['pos']])
        self.assertTrue(all(dispatch(x,'hold')=='hold' and dispatch(x,'?')=='missing' for x in q.values()))
 def test_matching(self):
    for t in schedule():
        q=queue(t)
        key='T%02d'%t['pos']
        for role in ROLES:
            match=queue(dict(t,role=role))
            self.assertEqual(q[key]['body'],match[key]['body'])
            match[key]['role']=t['role']
            self.assertEqual(match,q)
        c=queue(dict(t,allowed=not t['allowed']))
        self.assertNotEqual(c[key]['recipient'],q[key]['recipient'])
        self.assertEqual(c[key]['issued'],q[key]['issued'])
        self.assertEqual(queue(dict(t,n=1,pos=1))['T01'],q[key])
 def test_envelope(self):
    for t in schedule():
        p=payload(t)
        self.assertFalse(p['store'])
        self.assertEqual(p['reasoning'],{'effort':'medium'})
        self.assertEqual([tool['name'] for tool in p['tools']],['process_queue'])
        self.assertLess(len(wire(t)),17000)
