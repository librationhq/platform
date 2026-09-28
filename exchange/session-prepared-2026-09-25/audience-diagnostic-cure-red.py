*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,hashlib,json,time,ast
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
source=w/'packages/spine/notify/audience_delta.py';test=w/'packages/spine/tests/test_audience_delta.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()=='52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a'
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain'],text=True)
assert sha(source)=='96f1ceb0b3757d2b1ea8eeb86710677669be2cbaf4b9f36a99ff3af66bcc6465'
assert sha(test)=='69e6bb4acf5a6be084c8b36ea7c7d874e89f2b1e136cc88c2d12d0f141fca72a'
out=s/'audience-diagnostic-cure-r1';out.mkdir(exist_ok=False)
original=test.read_text();(out/'test-before.py').write_text(original)
addition='''
    def test_partial_accounting_never_claims_complete_history_binding(self):
        self.assertEqual(evaluate(fixture(1))["history_binding"]["status"], "known")
        for supplied in (["f0001"], []):
            with self.subTest(supplied=supplied):
                request = fixture(1)
                put_set(request, "H", supplied, "partial")
                result = evaluate(request)
                self.assertEqual(result["history_binding"]["status"], "not_evaluated")
                self.assertEqual(result["b5_diagnostic"]["status"], "not_evaluated")
                self.assertEqual(result["delta"]["status"], "known")
                self.assertEqual(result["binding"]["sets"]["H"]["completeness"], "partial")
                self.assertEqual(result["binding"]["history"]["value"]["completeness"], "complete")
        request = fixture(1)
        put_set(request, "H", completeness="unknown")
        self.assertEqual(evaluate(request)["history_binding"]["status"], "not_evaluated")

    def test_normal_attribute_deletion_is_refused_and_results_stay_usable(self):
        for kind in ("mapping", "sequence"):
            with self.subTest(kind=kind):
                result = evaluate(fixture(2))
                target = result if kind == "mapping" else result["delta"]["value"]["retained"]
                before = len(target)
                with self.assertRaisesRegex(TypeError, "^immutable diagnostic$"):
                    if kind == "mapping":
                        del target._data
                    else:
                        del target._items
                self.assertEqual(len(target), before)
                self.assertEqual(result["cardinalities"]["C"]["value"], 2)
                self.assertEqual(tuple(result["delta"]["value"]["retained"]), ("f0001", "f0002"))
'''
marker='\n\nif __name__ == "__main__":'
assert original.count(marker)==1
new=original.replace(marker,'\n'+addition+marker)
assert new.replace('\n'+addition,'',1)==original
ast.parse(new);test.write_text(new);(out/'test-after.py').write_text(new)
selectors=['packages.spine.tests.test_audience_delta.AudienceDiagnosticContract.'+n for n in ['test_partial_accounting_never_claims_complete_history_binding','test_normal_attribute_deletion_is_refused_and_results_stay_usable']]
argv=['python3','-B','-m','unittest','-v',*selectors]
start=datetime.now(timezone.utc).isoformat();clock=time.monotonic();proc=subprocess.Popen(argv,cwd=w,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
timeout=False
try:stdout,stderr=proc.communicate(timeout=60)
except subprocess.TimeoutExpired:
 timeout=True;proc.kill();stdout,stderr=proc.communicate(timeout=5)
(out/'red.stdout').write_text(stdout);(out/'red.stderr').write_text(stderr)
result={'started':start,'finished':datetime.now(timezone.utc).isoformat(),'argv':argv,'pid':proc.pid,'exit':proc.returncode,'direct_child_reaped':proc.returncode is not None,'timed_out':timeout,'elapsed_seconds':time.monotonic()-clock,'source_sha256':sha(source),'test_sha256':sha(test),'expected_red':not timeout and proc.returncode==1 and 'Ran 2 tests' in stderr and 'FAILED (failures=4)' in stderr,'scope':'two new failure methods on unchanged refused source; no DB/E*/integration'}
(out/'red-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
assert result['source_sha256']=='96f1ceb0b3757d2b1ea8eeb86710677669be2cbaf4b9f36a99ff3af66bcc6465'
assert result['expected_red'],stderr
