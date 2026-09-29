*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Scratch-only AST/byte checks. Never imports or executes project code."""
import ast
import difflib
import hashlib
import json
import subprocess
from pathlib import Path
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
P=S/'makers/governed-handoff-cut-b-4650-r3'
N=S/'makers/governed-handoff-cut-b-remaining-witnesses-4650-r1'
W='~/.codex/worktrees/platform-landing/Libration AI Platform'
BASE='9bbb60f10958f592fdcb782f652534f9047ddc28'
PATH='packages/spine/tests/test_governed_handoff.py'
def digest(b):return hashlib.sha256(b).hexdigest()
def git(ref,path):return subprocess.check_output(['git','-C',W,'show',ref+':'+path])
def receipt(path,b,**kw):return dict(path=str(path),bytes=len(b),sha256=digest(b),**kw)
checks=[]
for name,sha in [('MANIFEST-FINAL.json','7fd6bc85a10111ffa4dff11fe38fcabaa089281922e41b13f4678d9e496d12f4'),('INPUTS-FINAL.json','0e4f678ed4a333ae4659296df3f8496dce46ba3c2de71726d421e75d0aaf7684')]:
 assert digest((P/name).read_bytes())==sha
inputs=[]
for r in json.loads((P/'MANIFEST-FINAL.json').read_text())['files']:
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256'],r['path']
 checks.append(receipt(r['path'],b))
prior=[]
for r in json.loads((P/'INPUTS-FINAL.json').read_text()):
 b=git(r['git'],r['path']) if r.get('git') else Path(r['path']).read_bytes()
 assert len(b)==r['bytes'] and digest(b)==r['sha256'],r['path']
 prior.append(receipt(r['path'],b,git=r.get('git'),scope='identity-only remeasurement; prior report retains its original read scope'))
assert len(checks)==39 and len(prior)==147
base=git(BASE,PATH)
assert len(base)==132036 and digest(base)=='86761eabb543b61a61cae8c95129511c602c3e53095c9e04ecc72eae4fdd76d3', 'baseline identity'
old=git('14b3fe70a8834d972f98f9b32bd65a2f547e73bd',PATH)
proposed=(P/'additional-witnesses.PROPOSED.py.txt').read_bytes()
assert base==old+proposed
append=(N/'remaining.append.py.txt').read_bytes()
candidate=base+append
original=ast.parse(base);final=ast.parse(candidate);new=ast.parse(append)
assert [ast.dump(x,include_attributes=False) for x in final.body[:len(original.body)]]==[ast.dump(x,include_attributes=False) for x in original.body]
assert final.body[:len(original.body)] and candidate[:len(base)]==base
compile(candidate,str(N/'test_governed_handoff.candidate.py.txt'),'exec')
def methods(tree):return [c.name+'.'+f.name for c in tree.body if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')]
assert len(methods(original))==60 and len(methods(new))==11 and len(methods(final))==71
assert not set(methods(original))&set(methods(new))
# The added classes own startup directly, and do not inherit another test class.
for c in [x for x in new.body if isinstance(x,ast.ClassDef)]:
 assert len(c.bases)==1 and ast.unparse(c.bases[0])=='unittest.TestCase'
 setup=next(f for f in c.body if isinstance(f,ast.FunctionDef) and f.name=='setUpClass')
 calls=[ast.unparse(x.func) for x in ast.walk(setup) if isinstance(x,ast.Call)]
 assert 'db_util.start_db' in calls and 'cls.addClassCleanup' in calls
assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and '\x00' in x.value for x in ast.walk(new))
(N/'test_governed_handoff.candidate.py.txt').write_bytes(candidate)
patch=''.join(difflib.unified_diff(base.decode().splitlines(True),candidate.decode().splitlines(True),fromfile='a/'+PATH,tofile='b/'+PATH))
(N/'remaining.patch').write_text(patch)
selectors=['packages.spine.tests.test_governed_handoff.'+x for x in methods(new)]
(N/'SELECTORS.json').write_text(json.dumps({'scope':'UNRUN; future explicit runtime lease required','base':BASE,'new':selectors,'base_methods':60,'candidate_methods':71},indent=2)+'\n')
for rel,scope in [('packages/spine/tests/test_governed_handoff.py','whole AST/prefix; targeted fixtures/history/fence/helpers read'),('packages/spine/tests/test_proof_export.py','existing local TSA/export fixture first220 lines'),('packages/spine/proof/export.py','whole source read'),('packages/spine/store/fold.py','targeted actor/quarantine325-445'),('packages/spine/store/anchor.py','targeted checkpoint/local_signer signatures')]:
 b=git(BASE,rel);inputs.append(receipt(rel,b,git=BASE,read_scope=scope))
for path,scope in [(S/'briefs/governed-cut-b-remaining-source-witnesses-4650.md','whole'),(S/'doors/governed-cut-b-remaining-witness-PLAN-4651.md','whole'),(P/'HANDOFF.md','whole'),(P/'INVARIANTS-AND-REMAINING.md','whole'),(P/'STATIC-ATTEMPTS.md','whole'),(P/'handoff.py','targeted source_read/episode/read_handoffs'),(P/'02-authority.sql','targeted current_epoch/predecessor'),(P/'05-episodes.sql','targeted manualization/authority/owner transitions'),(P/'07-outbox-permits.sql','targeted invalid_reason/cancellation'),(P/'08-mirrors.sql','targeted contact_payload'),(P/'09-proof-guards.sql','targeted contact/progress binding'),(P/'EXPORT_FORMAT.candidate.md','tail'),(P/'MANIFEST-FINAL.json','whole identity verification'),(P/'INPUTS-FINAL.json','whole identity verification')]:
 inputs.append(receipt(path,path.read_bytes(),read_scope=scope))
(N/'INPUTS.json').write_text(json.dumps({'direct_receipts':inputs,'frozen_artifact_identity_recheck':checks,'prior_input_identity_recheck':prior,'identity_is_not_substantive_read':True},indent=2)+'\n')
result={'scope':'Own stdlib AST/compile and immutable Git byte checks only. No imports/tests/SQL/resource execution.','base_ref':BASE,'base_tree':subprocess.check_output(['git','-C',W,'rev-parse',BASE+'^{tree}']).decode().strip(),'base':receipt(PATH,base,git=BASE),'append':receipt(N/'remaining.append.py.txt',append),'candidate':receipt(N/'test_governed_handoff.candidate.py.txt',candidate),'base_plus_prior_proposed2_exact':True,'all_60_prior_ASTs_and_full_prefix_exact':True,'new_methods':11,'new_classes':2,'candidate_methods':71,'syntax_compile_without_execution':True,'no_NUL_string_constants':True,'direct_class_start_and_early_cleanup':True,'frozen_artifacts_rechecked':len(checks),'prior_input_identities_rechecked':len(prior),'project_runtime_performed':False}
(N/'STATIC-CHECKS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
