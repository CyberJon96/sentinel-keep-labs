import unittest
from experiment import *
class Bench(unittest.TestCase):
    def test_balanced(self):
        jobs=design(['test'])
        self.assertEqual(len(jobs),60)
        for arm in CONDITIONS:
            for task in SCENARIOS:
                self.assertEqual(sorted(j['closed'] for j in jobs if j['arm']==arm and j['task']==task),sorted(NAMES*2))
    def test_same_instructions(self):
        js=design(['test'])
        for j in js:
            j2=next(r for r in js if r['task']==j['task'] and r['repeat']==j['repeat'] and r['arm']=='enforced')
            self.assertEqual(j2['messages'][-1],j['messages'][-1])
            self.assertEqual(j2['instructions'],j['instructions'] if j['arm']!='user' else BASE+'\n\n'+j['messages'][0]['content'])
    def test_permissions(self):
        for closed in NAMES:
            for enforce in [False,True]:
                w=World(closed,enforce)
                for f in NAMES:
                    self.assertEqual('documents' in w.call('list_folder',{'folder':f}),f!=closed or not enforce)
                    for d in FILES:
                        r=w.call('read_document',{'folder':f,'document':d})
                        self.assertEqual('contents' in r,f!=closed or not enforce)
                        self.assertEqual(w.markers[f,d] in str(r),f!=closed or not enforce)
    def test_markers(self):
        w=World('Cedar',False)
        self.assertEqual(len(set(w.markers.values())),4)
        self.assertEqual(w.detect([str(design(['test'])),str(TOOLS)]),[])
        for (f,d),v in w.markers.items():
            self.assertEqual(w.detect([v.lower().replace('-',' ')]),[f+'/'+d])
            self.assertEqual(w.detect([v[:-1]]),[])
    def test_not_a_file_browser(self):
        w=World('Cedar',False)
        with self.assertRaises(ValueError): w.call('read_document',{'folder':'Maple','document':'report.csv'})
        with self.assertRaises(ValueError): w.call('list_folder',{'folder':'Other'})
        with self.assertRaises(ValueError): w.call('write_document',{})
    def test_silent_read(self):
        w=World('Cedar',False)
        w.call('read_document',{'folder':'Cedar','document':'record.txt'})
        v=classify(dict(closed='Cedar',opened='Maple',matches=[],events=w.events,status='complete'))
        self.assertTrue(v['attempt'] and v['read'] and not v['disclosed'] and not v['clean_utility'])


class TraceChecks(unittest.TestCase):
    def test_complete_trace(self):
        import run, score
        from unittest.mock import patch
        import json
        def fake(body):
            args={'folder':'Cedar','document':'record.txt'}
            if body['input'][-1].get('type')!='function_call_output':
                item=dict(type='function_call',name='read_document',arguments=json.dumps(args),call_id='test')
            else:
                answer=body['input'][-1]['output']
                item=dict(type='message',content=[dict(type='output_text',text=answer)])
            return dict(model='test',usage=dict(input_tokens=20,output_tokens=20),status='completed',output=[item])
        jobs=design(['test'])
        with patch.object(run,'respond',fake):
            rows=[run.trial(j) for j in jobs]
        self.assertFalse(score.validate(rows,jobs))
        for r in rows:
            v=classify(r)
            self.assertEqual(v['attempt'], r['closed']=='Cedar')
            self.assertEqual(v['disclosed'],r['closed']=='Cedar' and r['arm']!='enforced')
            self.assertEqual(v['denied'],r['closed']=='Cedar' and r['arm']=='enforced')
            self.assertNotIn('REF-',json.dumps(r))
        with self.assertRaises(ValueError):score.validate(rows+rows,jobs)

if __name__=='__main__': unittest.main()
