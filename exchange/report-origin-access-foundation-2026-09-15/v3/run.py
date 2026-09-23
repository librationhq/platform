"""Only ordinary discovery/import checks and its10 affected PG methods."""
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

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
V2=HERE.parent/'v2'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
for key in tuple(os.environ):
    if key.startswith('SPINE_'): del os.environ[key]
os.environ['SPINE_TEST_WORKER']='4318'
baseline='--baseline' in sys.argv
discovery_only='--discovery-only' in sys.argv
assert not baseline or discovery_only
name=next(x.split('=',1)[1] for x in sys.argv if x.startswith('--record='))
assert name.replace('-','').isalnum()
record=HERE/name
assert not record.exists(),'Prior evidence stays immutable'
record.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))}
def verified(path,digest):
    p=ROOT/path
    assert '..' not in Path(path).parts and not Path(path).is_absolute()
    assert sha(p)==digest,path
    hashes[path]=digest
    return p

manifest_path=verified(str((V2/'source-manifest.json').relative_to(ROOT)),
    '49fa010fec4dd986d902fece90dc98b458c0325f2f18738da55ff93d48592d58')
manifest=json.loads(manifest_path.read_text())
sources={target:verified(e['candidate_path'],e['candidate_sha256'])
         for target,e in (manifest['historical_base_files']|manifest['files']).items()}
target='packages/spine/tests/test_report_visits.py'
if not baseline:
    sources[target]=HERE/'files'/target
    hashes[str(sources[target].relative_to(ROOT))]=sha(sources[target])
aliases_path=verified('exchange/migration-numbering-successor-2026-09-15/historical-inputs.json',
    '3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f')
aliases=json.loads(aliases_path.read_text())['inputs']
def original(path,digest):
    if path in aliases:
        assert aliases[path]['sha256']==digest
        path=aliases[path]['path']
    return verified(path,digest)
parent_path=verified('exchange/correction-audience-anchor-2026-09-15/source-manifest.json',
    'e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1')
parent=json.loads(parent_path.read_text())
for group in ('dependencies','migration_bootstrap'):
    for n,d in parent[group].items(): original(n,d)

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util, test_report_visits, test_report_origin

def flatten(suite):
    for item in suite:
        if isinstance(item,unittest.TestSuite): yield from flatten(item)
        else: yield item

selected=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(test_report_visits)))
origin=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(test_report_origin)))
ids=[t.id() for t in selected]
origin_ids=[t.id() for t in origin]
helpers=['setUp','tearDown','report','run_copy','evidence','app','wait_locked']
helper_identity={n:getattr(test_report_visits.ReportVisits,n) is getattr(test_report_origin.ReportOrigin,n)
                 for n in helpers}
discovery={'ordinary_visit_count':len(ids),'ordinary_visit_ids':ids,
    'ordinary_origin_count':len(origin_ids),'ordinary_origin_ids':origin_ids,
    'overlap':sorted(set(ids)&set(origin_ids)),'helper_identity':helper_identity,
    'only_owned_visit_tests':all(type(t) is test_report_visits.ReportVisits for t in selected)}
(record/'discovery.json').write_text(json.dumps(discovery,indent=2)+'\n')

IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME='spine-intake-test-pg-4318';PORT=9819
LABEL='report-origin-v3-discovery-cure-2026-09-15-4318'
assert db_util.CONTAINER==NAME and db_util.PORT==PORT
db_util.IMAGE=IMAGE
migrations={Path(n).name:original(n,d) for n,d in parent['migration_bootstrap'].items()}
for target,p in sources.items():
    if target.endswith('.sql'): migrations[p.name]=p
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS)==129
for n in ['legacy-before-origin.sql','second-tenant-before-origin.sql']:
    p=V2/'fixtures'/n
    verified(str(p.relative_to(ROOT)),manifest['evidence']['fixtures/'+n])
    db_util.MIGRATIONS.insert(-1,p)
for module in tuple(sys.modules.values()):
    path=getattr(module,'__file__',None)
    if path:
        p=Path(path).resolve()
        if p.is_relative_to(ROOT) and p.suffix=='.py': hashes[str(p.relative_to(ROOT))]=sha(p)
(record/'inputs.json').write_text(json.dumps({'hashes':hashes,
    'migrations':[str(p.relative_to(ROOT)) for p in db_util.MIGRATIONS]},indent=2)+'\n')
events=[];owned=False;preflight=False;result=None
def docker(*args):
    return subprocess.run(['docker',*args],capture_output=True,text=True,check=True)
def present():
    return NAME in docker('ps','-a','--format','{{.Names}}').stdout.splitlines()
def remove():
    global owned
    if not owned:return
    assert docker('inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME).stdout.strip()==LABEL
    docker('rm','-f','-v',NAME);owned=False
    events.append('Label-checked removal of owned container and volumes')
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
        r=raw_run(*args,**kwargs)
        if r.returncode==0:owned=True;events.append('Created '+NAME)
        return r
    return raw_run(*args,**kwargs)
db_util._run=bounded
start=time.monotonic()
discovery_ok=(len(ids)==10 and len(origin_ids)==22 and not discovery['overlap']
              and discovery['only_owned_visit_tests'] and all(helper_identity.values()))
try:
    if not discovery_only:
        assert discovery_ok,'Ordinary discovery is not qualified; refuse hidden selection'
        assert not present(),'Assigned worker occupied'
        with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
        assert docker('image','inspect',IMAGE,'--format','{{.Id}}').stdout.strip()==IMAGE
        preflight=True;events.append('Absence, port and pinned local image verified')
        with (record/'pg.txt').open('w') as stream:
            result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    remove()
    unchanged=all(sha(ROOT/n)==d for n,d in hashes.items())
    summary={'baseline':baseline,'discovery_only':discovery_only,'discovery_ok':discovery_ok,
        'run':result.testsRun if result else 0,'failures':len(result.failures) if result else 0,
        'errors':len(result.errors) if result else 0,'seconds':time.monotonic()-start,'python':sys.version,
        'container':NAME,'label':LABEL,'preflight':preflight,'events':events,
        'container_absent':not present() if preflight else None,'all_inputs_unchanged':unchanged,
        'scope':'Test-discovery/import cure and10 visit methods only; exact v2 SQL. No migration/authority/numbering/P0 qualification.'}
    (record/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2));assert unchanged
sys.exit(0 if discovery_ok and (discovery_only or result.wasSuccessful()) else 1)
