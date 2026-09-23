"""Finite PG4310 candidate runs; no provider, install, product or Git writes."""
import argparse
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
os.environ['SPINE_TEST_WORKER']='4310'
parser=argparse.ArgumentParser()
parser.add_argument('--baseline',action='store_true')
parser.add_argument('--compatibility',action='store_true')
parser.add_argument('--name',default='candidate')
parser.add_argument('--test',action='append',default=[])
args=parser.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(BASE)=='e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'
m=json.loads(BASE.read_text());sources={};hashes={}
for target,e in m['files'].items():
    path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],target
    sources[target]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
bound=json.loads((HERE.parent/'source-verification.json').read_text())['named_inputs']
for target,e in bound.items():
    path=Path(target) if Path(target).is_absolute() else ROOT/target
    assert sha(path)==e['sha256'],target
    hashes[target]=sha(path)
own=['packages/spine/api/console_api.py','packages/spine/intake/damper.py',
     'packages/spine/console/quarantine_review.py','packages/spine/tests/test_console_quarantine.py',
     'packages/spine/tests/test_quarantine_review.py']
for target in own:
    path=HERE/'files'/target;hashes[str(path.relative_to(ROOT))]=sha(path)
    if not args.baseline or target.endswith('test_quarantine_review.py'):sources[target]=path


class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None


sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
db_util.IMAGE=IMAGE
NAME=db_util.CONTAINER;assert NAME=='spine-intake-test-pg-4310' and db_util.PORT==9811
LABEL='quarantine-review-server-2026-09-15-4310'
migrations={p.name:p for p in db_util.MIGRATIONS}
for target,p in sources.items():
    if target.endswith('.sql'):migrations[p.name]=p
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
for p in db_util.MIGRATIONS:hashes[str(p.relative_to(ROOT))]=sha(p)
(HERE/(args.name+'-inputs.json')).write_text(json.dumps(hashes,indent=2)+'\n')


def docker(*cmd):return subprocess.run(['docker',*cmd],check=True,capture_output=True,text=True)
def names():return docker('ps','-a','--format','{{.Names}}').stdout.splitlines()
assert NAME not in names(),'Assigned worker occupied; refusing to touch it'
with socket.socket() as sock:sock.bind(('127.0.0.1',db_util.PORT))
assert docker('image','inspect',IMAGE,'--format','{{.Id}}').stdout.strip()==IMAGE
owned=False;events=[]


def remove():
    global owned
    if not owned:return
    assert docker('inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME).stdout.strip()==LABEL
    docker('rm','-f','-v',NAME);owned=False;events.append('label-checked removal with volumes')


raw_run=db_util._run
def bounded(*cmd,**kw):
    global owned
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4:]==(NAME,);remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        assert NAME not in names()
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+LABEL]
        cmd[cmd.index('-p')+1]='127.0.0.1:9811:5432'
        result=raw_run(*cmd,**kw)
        if result.returncode==0:owned=True;events.append('created '+NAME)
        return result
    return raw_run(*cmd,**kw)
db_util._run=bounded
from packages.spine.tests import test_quarantine_review
loader=unittest.TestLoader()
if args.baseline:
    suite=unittest.TestSuite(test_quarantine_review.QuarantineReview(name) for name in (
        'test_prepare_is_side_effect_free_and_exact_private_binding',
        'test_reason_only_final_has_no_http_bypass'))
elif args.test:
    suite=unittest.TestSuite(test_quarantine_review.QuarantineReview(name) for name in args.test)
else:
    suite=loader.loadTestsFromTestCase(test_quarantine_review.QuarantineReview)
if args.compatibility:
    from packages.spine.tests import test_console_quarantine
    suite.addTests(loader.loadTestsFromTestCase(test_console_quarantine.Quarantine))
result=None
try:
    print(f'Python {sys.version}; image={IMAGE}; worker4310; baseline={args.baseline}; selected={suite.countTestCases()}',flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove();absent=NAME not in names();assert absent
    print('Owned worker4310 absent after label-checked cleanup with volumes.',flush=True)
    report={'baseline':args.baseline,'python':sys.version,'image':IMAGE,'events':events,'absent_after':absent,
        'tests':result.testsRun if result else 0,'ok':result.wasSuccessful() if result else False,
        'errors':[(str(t),s) for t,s in result.errors] if result else [],
        'failures':[(str(t),s) for t,s in result.failures] if result else []}
    (HERE/(args.name+'-result.json')).write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
