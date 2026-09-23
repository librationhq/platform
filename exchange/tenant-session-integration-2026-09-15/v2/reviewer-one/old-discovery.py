"""Reproduce only the initial two-module imported-TestCase duplication."""
import json
from pathlib import Path
import sys
import unittest
sys.argv.extend(['--candidate','--child'])
import run_env as env
parent=json.loads((env.HERE.parent/'source-manifest.json').read_text())
targets=['packages/spine/tests/test_approval_review.py','packages/spine/tests/test_notice_action_review.py']
for target in targets:
    entry=parent['files'][target];source=env.ROOT/entry['candidate_path']
    assert env.sha(source)==entry['candidate_sha256']
    env.sources[target]=source
from packages.spine.tests import test_approval_review as approval
from packages.spine.tests import test_notice_action_review as notice
def flatten(suite):
    for case in suite:
        if isinstance(case,unittest.TestSuite):yield from flatten(case)
        else:yield case
collected={m.__name__:[c.id() for c in flatten(unittest.defaultTestLoader.loadTestsFromModule(m))] for m in (approval,notice)}
assert [len(x) for x in collected.values()]==[15,33]
overlap=sorted(set(collected[approval.__name__])&set(collected[notice.__name__]))
assert len(overlap)==15
out={'scope':'Initial two modules, exact source mappings before import; discovery only, no database calls',
     'sources':{t:parent['files'][t] for t in targets},'collected':collected,
     'duplicate_ids_across_modules':overlap,'current_final_unique_total':67}
(Path(__file__).parent/'old-discovery.json').write_text(json.dumps(out,indent=2)+'\n')
print('Initial approval15 + notice33;15 overlapping imported tests. No runtime invoked.')
