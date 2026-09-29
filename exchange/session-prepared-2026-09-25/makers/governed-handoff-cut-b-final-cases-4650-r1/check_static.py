*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Own stdlib source-only assembly checks. No project import or execution."""
import ast,difflib,hashlib,json,subprocess
from pathlib import Path
N=Path(__file__).parent;S=N.parent.parent;P=N.parent/'governed-handoff-cut-b-4650-r4'
W='~/.codex/worktrees/platform-landing/Libration AI Platform'
BASE='21413ccc3ee451003f68c8e3d85f0841fed46300';PATH='packages/spine/tests/test_governed_handoff.py'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(['git','-C',W,'show',BASE+':'+p])
def ident(p,b,**kw):return dict(path=str(p),bytes=len(b),sha256=sha(b),**kw)
base=git(PATH);assert len(base)==179826 and sha(base)=='641fbc7f29862efb98213ab1454b3cfcbb49a1aec69dc513777f33ad450a999b'
append=(N/'final-cases.append.py.txt').read_bytes();candidate=base+append
old=ast.parse(base);new=ast.parse(append);all_ast=ast.parse(candidate)
assert [ast.dump(x,include_attributes=False) for x in all_ast.body[:len(old.body)]]==[ast.dump(x,include_attributes=False) for x in old.body]
compile(candidate,PATH,'exec')
def methods(t):return [c.name+'.'+m.name for c in t.body if isinstance(c,ast.ClassDef) for m in c.body if isinstance(m,ast.FunctionDef) and m.name.startswith('test_')]
assert len(methods(old))==71 and len(methods(new))==3 and len(methods(all_ast))==74
cls=new.body[0];assert isinstance(cls,ast.ClassDef) and ast.unparse(cls.bases[0])=='unittest.TestCase'
setup=next(x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name=='setUpClass')
assert 'cls.addClassCleanup(db_util.stop_db)' in ast.unparse(setup)
assert 'db_util.start_db()' in ast.unparse(setup)
assert ast.unparse(setup).index('addClassCleanup')<ast.unparse(setup).index('db_util.start_db()')
assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and '\x00' in x.value for x in ast.walk(new))
assert not any(isinstance(x,ast.Call) and ast.unparse(x.func).endswith(('skip','skipIf','skipUnless','skipTest')) for x in ast.walk(new))
for x in ast.walk(new):
 if isinstance(x,ast.Call) and ast.unparse(x.func)=='sweep_pages':assert not any(k.arg=='now' for k in x.keywords)
base_classes={c.name:c for c in old.body if isinstance(c,ast.ClassDef)}
for x in cls.body:
 if isinstance(x,ast.Assign) and isinstance(x.value,ast.Attribute) and isinstance(x.value.value,ast.Name):
  source=base_classes[x.value.value.id]
  assert any(isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)) and m.name==x.value.attr for m in source.body),ast.unparse(x)
patch=''.join(difflib.unified_diff(base.decode().splitlines(True),candidate.decode().splitlines(True),fromfile='a/'+PATH,tofile='b/'+PATH))
(N/'final-cases.patch').write_text(patch)
selectors=['packages.spine.tests.test_governed_handoff.'+x for x in methods(new)]
long_selector='packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once'
original=(N/'pre-PR97/final-cases.append.py.txt').read_bytes()
assert append==original.replace(b'test_real_thirty_minute_page_deadline_seals_stale_exactly_once',b'acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once')
(N/'SELECTORS.json').write_text(json.dumps({'scope':'UNRUN source commitments; all future execution needs explicit lease','selectors':selectors,'long_real_clock_selector':long_selector,'long_case_in_ordinary_discovery':False,'selection_contract':'three default test_ methods; one explicit acceptance_ method, unrun and mandatory separately'},indent=2)+'\n')
inputs=[ident(PATH,base,git=BASE,read_scope='whole AST/prefix identity; called fixtures/model helpers/role/source snapshot and RW-1 current prefix')]
for path,scope in [('evals/run_evals.py','timeout1800 exact line267'),('evals/statespec_shards.py','cap/child cleanup explanation68-83'),('.github/workflows/ai-code-gates.yml','cap increase refused18-27'),('packages/spine/paging.py','whole'),('packages/spine/store/fold.py','quarantine marker and exact fold writer459-491'),('db/migrations/0002_sealed_store.sql','staging_quarantine definition/RLS171-184'),('db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql','whole'),('db/migrations/0116_the_role_that_rls_binds.sql','whole'),('packages/spine/tests/test_migrations.py','census anchor rationale1641-1686')]:inputs.append(ident(path,git(path),git=BASE,read_scope=scope))
for path,scope in [(S/'briefs/governed-cut-b-final-source-cases-4650.md','whole'),(S/'makers/governed-handoff-CONTRACT-4650.md','retained prior whole context; reread sections3/4 source,owner,history,page clauses'),(S/'makers/governed-handoff-cut-b-witnesses-4650-r2/SOURCE-INTERFACES.md','whole'),(P/'HANDOFF.md','own frozen r4 whole context'),(P/'handoff.py','owner claim and current authority/source reader targeted'),(P/'0127_governed_emergency_handoff.sql','r4 affected predicates from own prior source preparation'),(N.parent/'governed-handoff-cut-b-4650-r3/06-attempts.sql','receipt, uncertainty and known guard ordering'),(N.parent/'governed-handoff-cut-b-4650-r3/08-mirrors.sql','whole page guard/fact/mirror sections'),(N.parent/'governed-handoff-cut-b-4650-r3/11-existing-source-checks.sql','page completeness26-44'),(N.parent/'governed-handoff-cut-b-4650-r3/console_api.additions.txt','exact claim route109-119')]:inputs.append(ident(path,path.read_bytes(),read_scope=scope))
# Record only the exact authorizing section, not an unstable whole live ledger.
ruling=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md')
text=ruling.read_text();section=text[text.index('## PR-96 —'):].split('\n## ',1)[0]
inputs.append(ident(ruling,section.encode(),read_scope='PR96 section',section_text=section))
section97=text[text.index('## PR-97 —'):].split('\n## ',1)[0]
inputs.append(ident(ruling,section97.encode(),read_scope='PR97 section whole',section_text=section97))
(N/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n')
result={'scope':'stdlib AST/compile-only; never loaded project source','base':BASE,'base_identity':ident(PATH,base),'append':ident(N/'final-cases.append.py.txt',append),'recoverable_candidate_identity':ident(PATH,candidate),'prior_methods':71,'new_automatic_methods':3,'candidate_automatic_methods':74,'explicit_acceptance_methods':1,'PR97_only_method_name_changed':True,'prefix_and_all_prior_ASTs_exact':True,'direct_start_and_early_cleanup':True,'aliased_methods_exist_in_exact_baseline':True,'no_NUL_literals':True,'no_skip_or_clock_override':True,'project_runtime_performed':False,'resources_acquired':False,'inherited_full_candidate_written':False}
(N/'STATIC-CHECKS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
