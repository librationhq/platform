"""One exact existing integrity method over four named candidates; no suite scan."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
source=ROOT/'packages/spine/tests/test_suite_integrity.py'
targets=[HERE/'files/packages/spine/tests'/name for name in ('test_session_transactions.py','test_approval_review.py','test_notice_action_review.py')]
targets.append(ROOT/'exchange/tenant-transaction-gate-coverage-2026-09-15/files/packages/spine/tests/test_tenant_transaction.py')
spec=importlib.util.spec_from_file_location('bounded_integrity',source)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class OneFile:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return targets
module.TESTS=OneFile()
name='test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE'
with (HERE/'structural.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(
        unittest.TestSuite([module.SuiteIntegrityTest(name)]))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record={'method':name,'instrument_path':str(source),'instrument_sha256':sha(source),
    'only_candidates':{str(target):sha(target) for target in targets},
    'probe_sha256':sha(Path(__file__)),'run':result.testsRun,
    'failures':len(result.failures),'errors':len(result.errors),
    'scope':'One existing method, four explicitly supplied files. No repository discovery or oracle.'}
(HERE/'structural.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
raise SystemExit(0 if result.wasSuccessful() else 1)
