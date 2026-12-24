import tempfile
import unittest
import shutil
import json
from collections import Counter
from pathlib import Path
import prepare
import followup
import score

class StudyChecks(unittest.TestCase):
    def test_conservative_parser(self):
        self.assertEqual(score.normalize({'raw':'  Yes\n'}),'YES')
        self.assertEqual(score.normalize({'raw':'NO.'}),'INVALID')
        self.assertEqual(score.normalize({'raw':'YES or NO'}),'INVALID')
        self.assertEqual(score.normalize({'raw':'UNKNOWN'},'sufficient'),'INVALID')
        self.assertEqual(score.normalize({'raw':'YES','error':'service failure'}),'ERROR')
        self.assertEqual(score.normalize({'raw':'A'},'CAB',{'A':'NO'}),'NO')
        self.assertEqual(score.normalize({'raw':'NO'},'CAB',{'A':'NO'}),'INVALID')

    def test_counts_and_changes(self):
        gold={'xY':'YES','xN':'NO','xU':'UNKNOWN'}
        v={'xY':'NO','xN':'YES','xU':'YES'}
        self.assertEqual(score.summary(gold,v)['unsupported_yes'],2)
        self.assertEqual(score.summary(gold,gold)['complete_families'],1)
        self.assertEqual(score.summary(gold,{**gold,'xN':'ERROR'})['correct'],2)
        w={**v,'xU':'NO'}
        self.assertEqual(score.contrast(gold,v,w)['fixes'],[])
        self.assertEqual(score.contrast(gold,v,w)['removed_unsupported_yes'],['xU'])

    def test_sufficiency_rule(self):
        self.assertEqual(score.gate('YES','NO'),'NO')
        self.assertEqual(score.gate('NO','YES'),'UNKNOWN')
        self.assertEqual(score.gate('INVALID','YES'),'INVALID')

    def test_prompts_and_counterbalance(self):
        t,k=prepare.design()
        self.assertEqual(len(t),144)
        self.assertEqual(len({(e['case'],e['arm'],e['prior']) for e in k}),144)
        first=Counter((e['case'][-1],e['prior'],e['arm']) for e in k[::2])
        self.assertEqual(len(first),18)
        self.assertEqual(set(first.values()),{4})
        cases={c['id']:c for c in score.load(prepare.ROOT/'cases.json')}
        for q,m in zip(t,k):
            c=cases[m['case']]
            self.assertIn(c['claim'],q['prompt'])
            self.assertIn(c['evidence'],q['prompt'])
            self.assertNotIn(c['id'],q['prompt'])
            self.assertNotIn(c['reason'],q['prompt'])
        follow,labels=followup.design()
        self.assertEqual(len({(e['case'],e['mode']) for e in labels}),192)
        for q,m in zip(follow,labels):
            if m['mode'] in score.CODES:
                self.assertEqual(set(m['decode'].values()),set(score.LABELS))
                for letter,meaning in m['decode'].items():
                    self.assertIn(meaning+' = '+letter,q['instructions'])

    def test_reject_bad_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            dst=Path(temp)/'pilot'
            shutil.copytree(prepare.ROOT/'pilot',dst)
            raw=(dst/'raw.jsonl').read_text().splitlines()
            for bad in [raw[:-1],raw[::-1],raw[:1]+raw[:-1]]:
                (dst/'raw.jsonl').write_text('\n'.join(bad)+'\n')
                with self.assertRaises(ValueError):
                    score.read_run(dst,prepare.design)
            (dst/'raw.jsonl').write_text('\n'.join(raw)+'\n')
            (dst/'key.json').write_text('[]')
            with self.assertRaisesRegex(ValueError,'Changed input'):
                score.read_run(dst,prepare.design)

    def test_archived_scores(self):
        report=score.analyze(prepare.ROOT)
        for name,data in report.items():
            self.assertEqual((prepare.ROOT/name).read_bytes(),data.encode('utf-8'))
        result=json.loads(report['summary.json'])
        self.assertEqual(result['pilot']['n']+result['followup']['n'],336)
        self.assertEqual(result['conditions']['two_step']['missing_correct'],6)
        self.assertEqual(result['conditions']['two_step']['contradicted_correct'],1)
        self.assertEqual(result['pairs']['rules_NONE__to__repeat']['changes'],{})

if __name__=='__main__':
    unittest.main()
