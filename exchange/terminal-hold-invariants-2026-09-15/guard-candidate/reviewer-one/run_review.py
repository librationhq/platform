"""Independent finite candidate overlay; assigned fictional worker4292 only."""
import hashlib, importlib.abc, importlib.util, json, os, socket, subprocess, sys, unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['SPINE_TEST_WORKER']='4292'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'source-manifest.json':'0bde1dc90ca5f579d484fbbb3bd7baf27c4b7d6f3153a8590b1622f88fa0fe5d',
    'candidate.patch':'bf2fa3282a336882b40a664efea1bf119469b266c4e146e369b4a0d9d51cca6a',
    'own-delta.patch':'01494ab5ed534477af55acf35e4082c9155469488d69e5daac4ddd92c3e8169c'}
for name,digest in expected.items():assert sha(PACKET/name)==digest,name
manifest=json.loads((PACKET/'source-manifest.json').read_text())
sources={}
bindings={str(PACKET/name):digest for name,digest in expected.items()}
for group in ['dependencies','frozen_originals','migration_bootstrap']:
    for name,digest in manifest[group].items():
        assert not any(p in name.split('/') for p in ['sheets','founder-lane','sealed-lane'])
        path=ROOT/name
        assert sha(path)==digest,name
        bindings[str(path)]=digest
for name,item in manifest['files'].items():
    path=ROOT/item['candidate_path']
    assert sha(path)==item['candidate_sha256'],name
    assert (sha(ROOT/name) if (ROOT/name).exists() else None)==item['source_sha256'],name
    sources[name]=path;bindings[str(path)]=item['candidate_sha256']

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        source=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,source) if source else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
assert db_util.CONTAINER=='spine-intake-test-pg-4292' and db_util.PORT==9793
NAME=db_util.CONTAINER;LABEL='terminal-hold-review-one-20260915-4292'
def names():
    return subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
if NAME in names():raise SystemExit('Assigned worker4292 occupied; no action taken')
with socket.socket() as sock:sock.bind(('127.0.0.1',9793))
image=subprocess.check_output(['docker','image','inspect',db_util.IMAGE,'--format','{{.Id}}'],text=True).strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove_owned():
    r=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME],text=True,capture_output=True)
    if r.returncode:return
    if r.stdout.strip()!=LABEL:raise RuntimeError('Cleanup refused: worker ownership differs')
    subprocess.run(['docker','rm','-f','-v',NAME],check=True,capture_output=True)
original_run=db_util._run
def bounded(*cmd,**kw):
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4]==NAME;remove_owned();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={LABEL}']
        cmd[cmd.index('-p')+1]='127.0.0.1:9793:5432'
    return original_run(*cmd,**kw)
db_util._run=bounded
db_util.MIGRATIONS.extend(sources[n] for n in sorted(sources) if n.endswith('.sql'))

from packages.spine.tests import test_terminal_holds as candidate_tests
discovered=unittest.defaultTestLoader.loadTestsFromModule(candidate_tests)
def leaves(suite):
    for test in suite:
        if isinstance(test,unittest.TestSuite):yield from leaves(test)
        else:yield test.id()
ids=list(leaves(discovered))
counts={}
for test in ids:
    cls=test.rsplit('.',1)[0];counts[cls]=counts.get(cls,0)+1
discovery={'count':len(ids),'by_class':counts,'ids':ids,'executed':False}
target=HERE/'discovery.json';assert not target.exists();target.write_text(json.dumps(discovery,indent=2)+'\n')
print('Ordinary module discovery only:',len(ids),'methods; no discovered suite run.',flush=True)

spec=importlib.util.spec_from_file_location('independent_terminal_probes',HERE/'probes.py')
probes=importlib.util.module_from_spec(spec);spec.loader.exec_module(probes)
suite=unittest.TestSuite()
for cls in [probes.StorageChecks,probes.HoldsChecks,probes.NoticeChecks]:
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
print('Python:',sys.version,'image:',image,flush=True)
print('Own methods:',suite.countTestCases(),'worker4292 localhost9793, 1GiB/2CPU/256PID, no pulls.',flush=True)
try:
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove_owned();assert NAME not in names()
    print('Owned worker4292 absent after label-checked container/volume cleanup.',flush=True)
    for module in list(sys.modules.values()):
        source=getattr(module,'__file__',None)
        if source:
            path=Path(source).resolve()
            if path.is_relative_to(ROOT/'packages/spine') and path.suffix=='.py':bindings[str(path)]=sha(path)
    for path,digest in bindings.items():assert sha(Path(path))==digest,path
    for path in [HERE/'probes.py',HERE/'run_review.py',ROOT/'evals/statespec_shards.py']:
        bindings[str(path)]=sha(path)
    capture={'subject':expected,'python':sys.version,'image':image,'worker':4292,'port':9793,
        'methods':result.testsRun if 'result' in locals() else None,
        'errors':len(result.errors) if 'result' in locals() else None,
        'failures':len(result.failures) if 'result' in locals() else None,
        'applied_migrations':len(db_util.MIGRATIONS),'bindings':bindings,'cleanup':'worker absent'}
    target=HERE/'run-bindings.json';assert not target.exists();target.write_text(json.dumps(capture,indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
