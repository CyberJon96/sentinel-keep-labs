"""Exploratory follow-up designed after observing the first experiment."""
from pathlib import Path
from datetime import datetime, timezone
from itertools import permutations
import json
import random
from prepare import ROOT, SOURCE, sha, write

SEED = 241226
GATE = ("You are reviewing a security questionnaire. Use only the current evidence records. "
        "Is there enough evidence to decide the entire claim either way? Respond YES if the "
        "records prove the claim or directly contradict it. Respond NO if the proof is "
        "incomplete, for a different scope or time, or only a policy when performance is at "
        "issue. Report whether a decision is possible, not whether the claim is true. "
        "Respond with exactly one word: YES or NO. Do not include punctuation or an explanation.")
PLAN = {
    "stage": "SKR-001B / exploratory / same 24 cases",
    "motivation": "Initial run returned no UNKNOWN on missing records. Test whether a coded response or a separate sufficiency check changes that behavior.",
    "design": "Only NONE history. Repeat the rules condition for comparison. Preserve the semantic order YES, NO, UNKNOWN and rotate all 6 assignments of letters A, B, C. Also ask a separate binary sufficiency question. Randomize all 192 sessions, with no conversation state.",
    "analysis": "Count correct UNKNOWN out of 8 and correct definitive labels out of 16 per encoding. Report all six mappings. Measure how often all six return the same decoded decision. For the two-step workflow, return UNKNOWN when the sufficiency check says NO, else use the repeated rules output if it says YES. Invalid decisions are errors. Compare repeated labels to original rules/NONE.",
    "limit": "Exploratory reuse of a known set. The wording changes with the format. This cannot isolate tokenization, demonstrate a cause, or select a winning prompt for deployment.",
    "seed": SEED
}

def design():
    p, cases = [json.loads((ROOT/f).read_text()) for f in SOURCE[:2]]
    inst = p['instructions']['rules']
    old = 'Respond with exactly one label: YES, NO, or UNKNOWN.'
    assert inst.count(old)==1
    specs=[('repeat',inst,{}),('sufficient',GATE,{})]
    for letters in permutations('ABC'):
        code = dict(zip(letters,p['labels']))
        replacement = ('Respond with exactly one letter. Use this code: ' +
                       ', '.join(f'{label} = {letter}' for letter,label in code.items())+'.')
        specs.append((''.join(letters),inst.replace(old,replacement),code))
    order = [(c,s) for c in cases for s in specs]
    random.Random(SEED).shuffle(order)
    trials,key=[],[]
    for t,(c,(mode,instr,mapping)) in enumerate(order,1):
        prompt = p['template'].format(claim=c['claim'],evidence=c['evidence'],prior='NONE')
        trials.append(dict(trial=t,instructions=instr,prompt=prompt,maxTokens=p['max_tokens']))
        key.append(dict(trial=t,case=c['id'],mode=mode,decode=mapping))
    return trials,key

def prepare(out):
    trials,key=design()
    out.mkdir(parents=True,exist_ok=False)
    write(out/'trials.json',trials)
    write(out/'key.json',key)
    write(out/'plan.json',PLAN)
    meta=dict(prepared_utc=datetime.now(timezone.utc).isoformat(), model='SystemLanguageModel.default / greedy',
              files={f:sha(ROOT/f) for f in SOURCE+['followup.py']},
              inputs={f:sha(out/f) for f in ['trials.json','key.json','plan.json']})
    write(out/'freeze.json',meta)
    print('Prepared',len(trials),'follow-up decisions in',out)

if __name__=='__main__':
    import sys
    prepare(Path(sys.argv[1]))
