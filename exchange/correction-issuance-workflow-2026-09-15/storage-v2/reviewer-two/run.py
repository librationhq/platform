"""Historical component runner: owned PG4317, exact candidate-over-original precedence."""
import hashlib
from contextlib import redirect_stdout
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

HERE=Path(__file__).resolve().parent
SUBJECT=HERE.parent
ROOT=SUBJECT.parents[2]
CHECKPOINT=SUBJECT.parent/'storage-checkpoint-20'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
for name in tuple(os.environ):
    if name.startswith('SPINE_'): del os.environ[name]
os.environ['SPINE_TEST_WORKER']='4317'
baseline='--baseline' in sys.argv
focused=next((x.split('=',1)[1].split(',') for x in sys.argv if x.startswith('--only=')),None)
assert focused is None or all(x.isidentifier() for x in focused)
label_arg=next((x.split('=',1)[1] for x in sys.argv if x.startswith('--record=')),None)
assert label_arg and label_arg.replace('-','').isalnum()
record=HERE/label_arg
assert not record.exists(), 'Preserve the preceding run'
record.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base_path=ROOT/'exchange/correction-staging-receipt-2026-09-15/source-manifest.json'
assert sha(base_path)=='6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd'
base=json.loads(base_path.read_text())
hashes={str(base_path.relative_to(ROOT)):sha(base_path),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))}
sources={}
alias_path=ROOT/'exchange/migration-numbering-successor-2026-09-15/historical-inputs.json'
assert sha(alias_path)=='3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f'
aliases=json.loads(alias_path.read_text())['inputs']
hashes[str(alias_path.relative_to(ROOT))]=sha(alias_path)
resolved={}
def historical(name):
    if name in aliases:
        entry=aliases[name];p=ROOT/entry['path']
        assert sha(p)==entry['sha256']
        resolved[name]=entry
        return p
    return ROOT/name
for name,expected in json.loads((CHECKPOINT/'source-hashes.json').read_text()).items():
    assert sha(CHECKPOINT/name)==expected
    hashes[str((CHECKPOINT/name).relative_to(ROOT))]=expected
hashes[str((CHECKPOINT/'source-hashes.json').relative_to(ROOT))]=sha(CHECKPOINT/'source-hashes.json')

for target,entry in base['files'].items():
    p=ROOT/entry['candidate_path'];assert sha(p)==entry['candidate_sha256'],target
    sources[target]=p;hashes[str(p.relative_to(ROOT))]=sha(p)
parent_path=ROOT/'exchange/correction-audience-anchor-2026-09-15/source-manifest.json'
assert sha(parent_path)=='e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1'
parent=json.loads(parent_path.read_text());hashes[str(parent_path.relative_to(ROOT))]=sha(parent_path)
for entries in (parent['dependencies'],parent['migration_bootstrap']):
    for name,digest in entries.items():
        p=historical(name)
        assert p.is_relative_to(ROOT) and '..' not in Path(name).parts
        assert sha(p)==digest,name
        hashes[str(p.relative_to(ROOT))]=digest
for target in ['packages/spine/notify/correction_operations.py','packages/spine/tests/test_correction_operations.py']:
    p=SUBJECT/'files'/target
    sources[target]=p;hashes[str(p.relative_to(ROOT))]=sha(p)
final_sql=SUBJECT/'files/db/migrations/0130_correction_operations_keep_their_input.sql'
hashes[str(final_sql.relative_to(ROOT))]=sha(final_sql)
if baseline:
    selected_sql=CHECKPOINT/'files/db/migrations/0129_correction_operations_keep_their_input.sql'
else:
    selected_sql=record/'0129_correction_operations_keep_their_input.sql'
    sql=final_sql.read_text()
    assert sql.count("VALUES ('0130',")==1 and sql.count('-- 0129 atomically')==1
    selected_sql.write_text(sql.replace("VALUES ('0130',","VALUES ('0129',").replace('-- 0129 atomically','-- 0128 atomically'))
hashes[str(selected_sql.relative_to(ROOT))]=sha(selected_sql)
sources['db/migrations/0129_correction_operations_keep_their_input.sql']=selected_sql
assert sha(ROOT/'packages/spine/notify/correction.py')=='3bcd1a08176d8e2940292e649b7145ce9edac952982d4daca2eef963bb307dfb'

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
for logical in aliases:
    p=historical(logical);hashes[str(p.relative_to(ROOT))]=sha(p)
    if logical.endswith('.py'):sources.setdefault(logical,p) # Exact selected candidate beats historical-original fallback
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME='spine-intake-test-pg-4317'
PORT=9818
LABEL='correction-storage-review-two-20260915-4317'
assert db_util.CONTAINER==NAME and db_util.PORT==PORT
db_util.IMAGE=IMAGE
migrations={Path(n).name:historical(n) for n in parent['migration_bootstrap']}
for target,p in sources.items():
    if target.endswith('.sql'):migrations[p.name]=p
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS)==129
assert sha(sources['packages/spine/tests/test_approval_review.py'])=='01aacba4799f4b04c85dfcf3830e8724b93fd16d235947d7b2b559ebba3c871d'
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

spec=importlib.util.spec_from_file_location('independent_storage',HERE/'probes.py')
tests=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=tests
spec.loader.exec_module(tests)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(tests.IndependentStorage)
selected=[]
def collect(items):
    for item in items:
        if isinstance(item,unittest.TestSuite):collect(item)
        elif focused is None or item._testMethodName in focused:selected.append(item)
collect(suite)
if focused:assert {x._testMethodName for x in selected}==set(focused)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        p=Path(filename).resolve()
        if p.is_relative_to(ROOT) and p.suffix=='.py':hashes[str(p.relative_to(ROOT))]=sha(p)
(record/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(record/'historical-aliases.json').write_text(json.dumps(resolved,indent=2)+'\n')
(record/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for n,p in sources.items()},indent=2)+'\n')
start=time.monotonic();result=None
try:
    with (record/'pg.txt').open('w') as stream, redirect_stdout(stream):
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    remove();absent=not present()
    unchanged=all(sha(ROOT/name)==digest for name,digest in hashes.items())
    summary={'baseline':baseline,'selected':[x.id() for x in selected],
        'run':result.testsRun if result else None,
        'failures':len(result.failures) if result else None,'errors':len(result.errors) if result else None,
        'seconds':time.monotonic()-start,'container':NAME,'label':LABEL,'events':events,
        'container_absent':absent,'all_inputs_unchanged':unchanged,
        'runtime_python':sys.version,'historical_migration_count':len(db_util.MIGRATIONS),
        'limits':'Historical component PG only; no current numbering, P0, HTTP, protected access, oracle or enactment qualification.'}
    (record/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    assert absent and unchanged
sys.exit(0 if result and result.wasSuccessful() else 1)
