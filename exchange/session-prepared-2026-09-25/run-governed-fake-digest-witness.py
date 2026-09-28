*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,os,time,signal,hashlib,difflib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');head='de98eb615064cf4889e316d202c273685d45f16a'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert g('rev-parse','HEAD')==head and not g('status','--porcelain')
d=s/'governed-fake-digest-r1';d.mkdir(exist_ok=False);fixtures=d/'fixtures';fixtures.mkdir()
source=(w/'packages/spine/triage/handoff_fake.py').read_text();expr='hashlib.sha256(_canonical(bare)).hexdigest() != digest';assert source.count(expr)==1
mutated=source.replace(expr,'False');(d/'mutant.py').write_text(mutated);(d/'mutant.diff').write_text(''.join(difflib.unified_diff(source.splitlines(True),mutated.splitlines(True),fromfile='original',tofile='private-mutant')))
probe=d/'probe.py'
probe.write_text("import sys,importlib.util,unittest\nfrom pathlib import Path\nsys.path.insert(0,"+repr(str(w))+")\nname='packages.spine.triage.handoff_fake'\nspec=importlib.util.spec_from_file_location(name,Path(__file__).with_name('mutant.py'))\nmodule=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)\nsuite=unittest.defaultTestLoader.loadTestsFromName('packages.spine.tests.test_governed_handoff_races.GovernedFakeReceiptTest.test_corrupt_original_entry_digest_refuses_lookup_and_accept')\nr=unittest.TextTestRunner(verbosity=2).run(suite)\nassert r.testsRun==1 and len(r.failures)==2 and not r.errors and not r.skipped,(r.testsRun,r.failures,r.errors)\nraise SystemExit(1)\n")
commands=[('normal',['python3','-B','-m','unittest','-v','packages.spine.tests.test_governed_handoff_races.GovernedFakeReceiptTest'],0),('mutant',['python3','-B',str(probe)],1),('source-guards',['python3','-B','-m','unittest','-v','packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE','packages.spine.tests.test_archmap','packages.spine.tests.test_fictional_register'],0),('all-five',['python3','-B','evals/check_landing.py','--base','76ba356a48290a665aaa9a988f574b219e00e9ba','--head',head],0)]
rows=[]
for label,argv,expected in commands:
 start=datetime.now(timezone.utc).isoformat();tick=time.monotonic();p=subprocess.Popen(argv,cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(fixtures)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);timed=False
 try:out,err=p.communicate(timeout=60)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
 try:os.killpg(p.pid,0);gone=False
 except ProcessLookupError:gone=True
 (d/(label+'.stdout.txt')).write_text(out);(d/(label+'.stderr.txt')).write_text(err)
 row={'label':label,'argv':argv,'pid':p.pid,'started':start,'finished':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-tick,'exit':p.returncode,'expected_exit':expected,'timeout':timed,'reaped':p.poll() is not None,'group_gone':gone,'fixture_root_empty':not any(fixtures.iterdir())};rows.append(row)
 (d/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
 assert p.returncode==expected and not timed and gone and row['fixture_root_empty'],row
 assert not g('status','--porcelain') and g('rev-parse','HEAD')==head
r={'source':head,'tree':g('rev-parse','HEAD^{tree}'),'product_sha256':hashlib.sha256(source.encode()).hexdigest(),'source_unchanged':True,'commands':rows,'scope':'One additive stock witness; original product unchanged, one-expression scratch mutant, no PostgreSQL/worker/authority/fulloracle.'}
(d/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
