"""Execute the unchanged database-lifecycle checker over explicit finite files."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=PACKET.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checker=ROOT/'packages/spine/tests/test_suite_integrity.py'
assert sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec=importlib.util.spec_from_file_location('finite_suite_integrity',checker)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class FiniteFiles:
    def __init__(self,paths):self.paths=paths
    def glob(self,pattern):
        assert pattern=='test*.py'
        return iter(self.paths)

old=PACKET.parent/'files/packages/spine/tests/test_session_transactions.py'
new=[PACKET/'files/packages/spine/tests'/name for name in
     ('test_approval_review.py','test_session_transactions.py','test_notice_action_review.py','test_tenant_transaction.py')]
if not new[-1].exists():
    new[-1]=ROOT/'exchange/tenant-transaction-gate-coverage-2026-09-15/files/packages/spine/tests/test_tenant_transaction.py'
records=[]
for name,paths in (('old-single-file',[old]),('candidate-four-files',new)):
    module.TESTS=FiniteFiles(paths)
    test=module.SuiteIntegrityTest('test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE')
    output=io.StringIO()
    result=unittest.TextTestRunner(stream=output,verbosity=2).run(test)
    records.append({'name':name,'run':result.testsRun,'failures':len(result.failures),
                    'errors':len(result.errors),'skips':len(result.skipped),
                    'output':output.getvalue(),
                    'files':{str(p.relative_to(ROOT)):sha(p) for p in paths}})
assert records[0]['run']==1 and records[0]['failures']==1 and records[0]['errors']==0
assert 'test_session_transactions.py::SessionTransactions' in records[0]['output']
assert records[1]['run']==1 and records[1]['failures']==records[1]['errors']==0
assert sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
result={'unchanged_checker':str(checker.relative_to(ROOT)),'checker_sha256':sha(checker),
        'scope':'exact existing lifecycle method, one old and four candidate files; no full suite/oracle scan',
        'results':records}
(HERE/'structural-final.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({r['name']:{k:r[k] for k in ('run','failures','errors')} for r in records},indent=2))
