*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import copy
import importlib.util
import json
from pathlib import Path
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
ROOT=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
spec=importlib.util.spec_from_file_location('reviewed_audience_delta',ROOT/'packages/spine/notify/audience_delta.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
literal=json.loads((S/'doors/audience-diagnostic-source-DOOR-4645-artifacts/literal-probes.stdout').read_text())['cases'][0]['request']
def plain(x):
    if isinstance(x,mod.Diagnostic):return {k:plain(x[k]) for k in x}
    if isinstance(x,mod._OpaqueSequence):return [plain(v) for v in x]
    return x
results=[]
for case in ('partial-nonempty','partial-empty','unknown-H','unknown-history'):
    q=copy.deepcopy(literal)
    if case.startswith('partial'):
        q['sets']['H']['completeness']='partial'
        if case=='partial-empty':q['sets']['H']['members']=[]
        expected='incomplete-accounting-history'
    elif case=='unknown-H':
        q['sets']['H']={'context':copy.deepcopy(q['context']),'completeness':'unknown','reason':'unavailable'}
        expected='unknown-accounting-generation'
    else:
        q['history']={'kind':'unknown','reason':'unsupported_history'}
        expected='unknown-history'
    original=copy.deepcopy(q);out=mod.evaluate(q)
    expected_h={k:v for k,v in q['sets']['H'].items() if k!='members'}
    checks=dict(input_unchanged=q==original,raw_H_binding_preserved=plain(out['binding']['sets']['H'])==expected_h,raw_history_preserved=plain(out['binding']['history'])==q['history'],exact_history_reason=plain(out['history_binding'])==dict(status='not_evaluated',reasons=[expected]),b5_not_evaluated=out['b5_diagnostic']['status']=='not_evaluated',delta_known=out['delta']['status']=='known')
    results.append(dict(case=case,checks=checks,passed=all(checks.values()),history_binding=plain(out['history_binding']),H_binding=plain(out['binding']['sets']['H']),raw_history=plain(out['binding']['history'])))
print(json.dumps(results,indent=2))
assert all(r['passed'] for r in results)
