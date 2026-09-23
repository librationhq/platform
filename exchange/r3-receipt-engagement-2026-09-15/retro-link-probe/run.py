"""Finite candidate witnesses; owns only capped fictional worker 4318."""
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest

HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
for name in tuple(os.environ):
    if name.startswith('SPINE_'): del os.environ[name]
os.environ['SPINE_TEST_WORKER']='4318'
baseline='--baseline' in sys.argv
focused=next((x.split('=',1)[1].split(',') for x in sys.argv if x.startswith('--only=')),None)
assert not (baseline and focused)
label_arg=next((x.split('=',1)[1] for x in sys.argv if x.startswith('--record=')),None)
assert label_arg and label_arg.replace('-','').isalnum()
record=Path(__file__).resolve().parent/label_arg
assert not record.exists(), 'Preserve the preceding run'
record.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base_path=ROOT/'exchange/console-server-composition-2026-09-15/source-manifest.json'
assert sha(base_path)=='9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae'
base=json.loads(base_path.read_text())
hashes={str(base_path.relative_to(ROOT)):sha(base_path),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))}
sources={}
for target,entry in base['files'].items():
    p=ROOT/entry['candidate_path'];assert sha(p)==entry['candidate_sha256'],target
    sources[target]=p;hashes[str(p.relative_to(ROOT))]=sha(p)
parent_path=ROOT/'exchange/correction-audience-anchor-2026-09-15/source-manifest.json'
assert sha(parent_path)==base['parents'][str(parent_path.relative_to(ROOT))]
parent=json.loads(parent_path.read_text());hashes[str(parent_path.relative_to(ROOT))]=sha(parent_path)
for entries in (parent['dependencies'],parent['migration_bootstrap']):
    for name,digest in entries.items():
        p=ROOT/name
        assert p.is_relative_to(ROOT) and '..' not in Path(name).parts
        assert sha(p)==digest,name
        hashes[name]=digest
own=['db/migrations/0128_fold_outcomes_keep_their_actual_source.sql',
     'packages/spine/store/fold.py','packages/spine/store/fold_receipts.py',
     'packages/spine/tests/test_fold_receipts.py']
for target in own:
    p=HERE/'files'/target;hashes[str(p.relative_to(ROOT))]=sha(p)
    if not (baseline and target=='packages/spine/store/fold.py'): sources[target]=p
if baseline:
    sources['packages/spine/store/fold.py']=ROOT/'packages/spine/store/fold.py'
    hashes['packages/spine/store/fold.py']=sha(sources['packages/spine/store/fold.py'])

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME='spine-intake-test-pg-4318'
PORT=9819
LABEL='r3-fold-receipts-2026-09-15-4318'
assert db_util.CONTAINER==NAME and db_util.PORT==PORT
db_util.IMAGE=IMAGE
migrations={Path(n).name:ROOT/n for n in parent['migration_bootstrap']}
for target,p in sources.items():
    if target.endswith('.sql'):migrations[p.name]=p
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS)==128
events=[];owned=False

def docker(*args):
    return subprocess.run(['docker',*args],capture_output=True,text=True,check=True)

def present():
    return NAME in docker('ps','-a','--format','{{.Names}}').stdout.splitlines()

assert not present(),'Assigned worker occupied'
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
assert docker('image','inspect',IMAGE,'--format','{{.Id}}').stdout.strip()==IMAGE
events.append('absence, loopback port and immutable local image verified')

def remove():
    global owned
    if not owned:return
    assert docker('inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME).stdout.strip()==LABEL
    docker('rm','-f','-v',NAME);owned=False
    events.append('label-checked container and volume removal')

raw_run=db_util._run
def bounded(*args,**kwargs):
    global owned
    if args[:4]==('docker','rm','-f','-v'):
        assert args[4:]==(NAME,);remove()
        return subprocess.CompletedProcess(args,0,b'',b'')
    if args[:3]==('docker','run','-d'):
        assert not present()
        args=list(args)
        args[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256',
                   '--label','libration.candidate='+LABEL]
        args[args.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
        result=raw_run(*args,**kwargs)
        if result.returncode==0:owned=True;events.append('created '+NAME)
        return result
    return raw_run(*args,**kwargs)
db_util._run=bounded
from packages.spine.tests.test_fold_receipts import FoldReceipts
spec=importlib.util.spec_from_file_location('retro_link_probe',Path(__file__).with_name('probe.py'))
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
hashes[str(Path(__file__).with_name('probe.py').relative_to(ROOT))]=sha(Path(__file__).with_name('probe.py'))
selected=[probe.RetroLink('test_event_origin_must_exist_at_event_insertion_not_be_retrofitted')]
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        p=Path(filename).resolve()
        if p.is_relative_to(ROOT) and p.suffix=='.py':hashes[str(p.relative_to(ROOT))]=sha(p)
(record/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
start=time.monotonic();result=None
try:
    with (record/'pg.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    remove();absent=not present()
    unchanged=all(sha(ROOT/name)==digest for name,digest in hashes.items())
    summary={'baseline':baseline,'selected':[x.id() for x in selected],
        'run':result.testsRun if result else None,
        'failures':len(result.failures) if result else None,'errors':len(result.errors) if result else None,
        'seconds':time.monotonic()-start,'container':NAME,'label':LABEL,'events':events,
        'container_absent':absent,'all_inputs_unchanged':unchanged,
        'runtime_python':sys.version,'limits':'Fictional actual PG; no HTTP/access grant/provider/exported-proof qualification.'}
    (record/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    assert absent and unchanged
sys.exit(0 if result and result.wasSuccessful() else 1)
