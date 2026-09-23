"""Finite exact overlay, owned loopback PostgreSQL; no oracle scanner."""
import argparse, hashlib, importlib.abc, importlib.util, json, os
from pathlib import Path
import socket, subprocess, sys, unittest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/'exchange/r6-holds-review-binding-2026-09-14'
p=argparse.ArgumentParser();p.add_argument('--baseline',action='store_true')
p.add_argument('--method',action='append');p.add_argument('--compatibility',action='store_true')
a=p.parse_args()
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
os.environ['SPINE_TEST_WORKER']='4289';os.environ['PYTHONDONTWRITEBYTECODE']='1'
manifest=json.loads((BASE/'source-manifest.json').read_text())
assert hashlib.sha256((BASE/'candidate.patch').read_bytes()).hexdigest()=='88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8'
if (HERE/'source-manifest.json').exists():
    frozen=json.loads((HERE/'source-manifest.json').read_text())
    for group in ('dependencies','migration_bootstrap','frozen_originals'):
        for path,digest in frozen[group].items():
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    for path,item in frozen['files'].items():
        assert hashlib.sha256((ROOT/item['candidate_path']).read_bytes()).hexdigest()==item['candidate_sha256'],path
        assert (hashlib.sha256((ROOT/path).read_bytes()).hexdigest() if (ROOT/path).exists() else None)==item['source_sha256'],path
    for patch,key in (('candidate.patch','candidate_patch_sha256'),('own-delta.patch','own_delta_patch_sha256')):
        assert hashlib.sha256((HERE/patch).read_bytes()).hexdigest()==frozen[key]
    print('All frozen finite candidate/dependency bindings verified.',flush=True)
sources={}
for name,record in manifest['files'].items():
    src=ROOT/record['candidate_path']
    assert hashlib.sha256(src.read_bytes()).hexdigest()==record['candidate_sha256'],name
    sources[name]=src
for path in (HERE/'files').rglob('*.py'):
    name=str(path.relative_to(HERE/'files'))
    if not a.baseline or '/tests/' in name:sources[name]=path
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        src=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,src) if src else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
name=db_util.CONTAINER;label='terminal-hold-invariants-20260915-4289'
def names():return subprocess.run(['docker','ps','-a','--format','{{.Names}}'],check=True,capture_output=True,text=True).stdout.splitlines()
if name in names():raise RuntimeError('Assigned worker occupied; no action taken')
with socket.socket() as sock:sock.bind(('127.0.0.1',db_util.PORT))
def remove():
    result=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',name],capture_output=True,text=True)
    if result.returncode:return
    if result.stdout.strip()!=label:raise RuntimeError('Cleanup refused: ownership label mismatch')
    subprocess.run(['docker','rm','-f','-v',name],check=True,capture_output=True)
original=db_util._run
def bounded(*cmd,**kw):
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4]==name;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={label}']
        cmd[cmd.index('-p')+1]=f'127.0.0.1:{db_util.PORT}:5432'
    return original(*cmd,**kw)
db_util._run=bounded
db_util.MIGRATIONS.extend(src for key,src in sources.items() if key.endswith('.sql') and src not in db_util.MIGRATIONS)
if not a.baseline:db_util.MIGRATIONS.extend(sorted((HERE/'files/db/migrations').glob('*.sql')))
from packages.spine.tests import test_terminal_holds as tests
suite=unittest.TestSuite()
for cls in (tests.Storage,tests.ReviewLocks,tests.NoticeLocks,tests.CorrectionDependency):
    for method in sorted(n for n in cls.__dict__ if n.startswith('test_')):
        if a.method is None or method in a.method:suite.addTest(cls(method))
if a.compatibility:
    from packages.spine.tests.test_holds_review import HoldsReview
    from packages.spine.tests.test_notice_action_review import NoticeActionReview
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(HoldsReview))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(NoticeActionReview))
try:
    print(f'Python {sys.version}; worker=4289; baseline={a.baseline}',flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove();assert name not in names();print('Owned worker absent after label-checked cleanup.',flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
