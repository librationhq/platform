*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,sys,json,hashlib,ast,os,signal,time
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent;W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');H='7acd5fd66d79cf45c97e04146c090835837ce603';O='5812028b06d3aaf058dcfaba2546aff80d535894';R2='2c5163e269c922037fe1eebc11d010470bf80303';B='76ba356a48290a665aaa9a988f574b219e00e9ba'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def sha(b):return hashlib.sha256(b).hexdigest()
assert git('rev-parse','HEAD').decode().strip()==H and not git('status','--porcelain').strip()
p='packages/spine/tests/test_governed_handoff_races.py';old=git('show',O+':'+p);new=git('show',H+':'+p);assert old.count(b'sqlite3.connect(self.path)')==2;assert new==old.replace(b'sqlite3.connect(self.path)',b'sqlite3.Connection(self.path)')
def assertions(b):return [ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(b)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')]
assert assertions(old)==assertions(new);assert git('diff','--name-only',O,H).decode().splitlines()==[p]
assert git('rev-parse',H+'^{tree}')==git('rev-parse',R2+'^{tree}')
f='packages/spine/triage/handoff_fake.py';assert git('show',H+':'+f)==git('show',O+':'+f)
g='packages/spine/tests/test_suite_integrity.py';assert git('show',H+':'+g)==git('show',O+':'+g)
rows=[]
for filename,key,left,right in [('governed-fake-recut-and-constructor-result.json','recut_commits','original','recut'),('governed-fake-recut-r3-result.json','commits','previous','recut')]:
 m=json.loads((S/filename).read_text())
 for e in m[key]:
  a=git('rev-parse',e[left]+'^{tree}').decode().strip();b=git('rev-parse',e[right]+'^{tree}').decode().strip();assert a==b==e['tree'];rows.append({'before':e[left],'after':e[right],'tree':a,'equal':True})
refs={}
for branch,head in [('codex/governed-handoff-root',O),('codex/governed-handoff-root-r2',R2),('codex/governed-handoff-root-r3',H)]:
 actual=git('rev-parse','refs/heads/'+branch).decode().strip();assert actual==head;refs[branch]=actual
(A/'correction.diff').write_bytes(git('diff',O,H))
source={'original':O,'r2':R2,'final':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'test_sha256':sha(new),'fake_sha256':sha(git('show',H+':'+f)),'only_change_from_original':'two explicit SQLite observer constructors','assertions_identical':len(assertions(new)),'same_r2_final_tree':True,'recut_tree_checks':rows,'retained_refs':refs}
(A/'source-verification.json').write_text(json.dumps(source,indent=2)+'\n')
commands=[('ownership',[sys.executable,'-B','-m','unittest','-v','packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']),('all-five',[sys.executable,'-B','evals/check_landing.py','--base',B,'--head',H])]
results=[]
for label,argv in commands:
 started=time.monotonic();timedout=False
 with (A/(label+'.stdout.txt')).open('wb') as out,(A/(label+'.stderr.txt')).open('wb') as err:
  child=subprocess.Popen(argv,cwd=W,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=out,stderr=err,start_new_session=True)
  try:child.wait(timeout=180)
  except subprocess.TimeoutExpired:timedout=True;os.killpg(child.pid,signal.SIGKILL);child.wait(timeout=10)
 try:os.killpg(child.pid,0);gone=False
 except ProcessLookupError:gone=True
 if not gone:os.killpg(child.pid,signal.SIGKILL)
 result={'label':label,'argv':argv,'pid':child.pid,'exit':child.returncode,'elapsed_seconds':time.monotonic()-started,'reaped':child.poll() is not None,'group_gone':gone,'timeout':timedout};results.append(result)
assert git('rev-parse','HEAD').decode().strip()==H and not git('status','--porcelain').strip()
(A/'results.json').write_text(json.dumps({'source':source,'commands':results,'source_clean_unchanged':True,'scope':'Only DB-free ownership AST test and landing checker; no SQLite/PG/Docker/network/web/fulloracle.'},indent=2)+'\n');print(json.dumps(results,indent=2));assert all(r['exit']==0 and r['group_gone'] and not r['timeout'] for r in results)
