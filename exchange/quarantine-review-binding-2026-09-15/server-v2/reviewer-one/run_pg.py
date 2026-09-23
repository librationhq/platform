"""Finite PG4312 candidate runs; no provider, install, product or Git writes."""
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
ROOT=HERE.parents[3]
PACKET=HERE.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
os.environ['SPINE_TEST_WORKER']='4312'
parser=argparse.ArgumentParser()
parser.add_argument('--baseline',action='store_true')
parser.add_argument('--name',default='candidate')
args=parser.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'source-manifest.json')=='8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c'
m=json.loads((PACKET/'source-manifest.json').read_text());sources={};hashes={}
for target,e in m['files'].items():
    path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],target
    sources[target]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
if args.baseline:
    target='packages/spine/console/quarantine_review.py'
    path=PACKET/'originals'/target
    assert sha(path)=='4f75757708fa4b3328101f095e67d53ea0b0da17109fb18524bbe814525e6d93'
    sources[target]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
replay=ROOT/'exchange/quarantine-review-binding-2026-09-15/server-candidate/reviewer-two/probes.py'
assert sha(replay)=='90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98'
(HERE/'replay.py').write_bytes(replay.read_bytes())
hashes['independent_replay']=sha(replay)
hashes['own_probes']=sha(HERE/'probes.py')


class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None


sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
db_util.IMAGE=IMAGE
NAME=db_util.CONTAINER;assert NAME=='spine-intake-test-pg-4312' and db_util.PORT==9813
LABEL='quarantine-server-v2-independent-one-20260915-4312'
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
        cmd[cmd.index('-p')+1]='127.0.0.1:9813:5432'
        result=raw_run(*cmd,**kw)
        if result.returncode==0:owned=True;events.append('created '+NAME)
        return result
    return raw_run(*cmd,**kw)
db_util._run=bounded
from packages.spine.tests import test_quarantine_review
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
probe=module('successor_review_one_probe',HERE/'probes.py')
replay=module('preserved_prior_refusal_probe',HERE/'replay.py')
# Reuse the exact failing method without inheriting its other five tests.
probe.PrivacySuccessor.test_exact_prior_non_string_replay = replay.IndependentQuarantine.test_non_string_private_claims_do_not_escape_validation_details
methods=['test_exact_prior_non_string_replay'] if args.baseline else unittest.defaultTestLoader.getTestCaseNames(probe.PrivacySuccessor)
suite=unittest.TestSuite(probe.PrivacySuccessor(n) for n in methods)
result=None
try:
    print(f'Python {sys.version}; image={IMAGE}; worker4312; baseline={args.baseline}; selected={suite.countTestCases()}',flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove();absent=NAME not in names();assert absent
    print('Owned worker4312 absent after label-checked cleanup with volumes.',flush=True)
    report={'baseline':args.baseline,'python':sys.version,'image':IMAGE,'events':events,'absent_after':absent,
        'tests':result.testsRun if result else 0,'ok':result.wasSuccessful() if result else False,
        'errors':[(str(t),s) for t,s in result.errors] if result else [],
        'failures':[(str(t),s) for t,s in result.failures] if result else []}
    (HERE/(args.name+'-result.json')).write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
