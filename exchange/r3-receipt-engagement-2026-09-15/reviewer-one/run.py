"""Independent finite receipt checks on owned fictional worker4317 only."""
import argparse,hashlib,importlib.abc,importlib.util,json,os,socket,subprocess,sys,time,unittest
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2]
sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
a=argparse.ArgumentParser();a.add_argument('--subject',choices=['v1','v2'],required=True);a.add_argument('--manifest-sha',required=True);a.add_argument('--record',required=True);a.add_argument('--identity-only',action='store_true');args=a.parse_args()
assert args.record.replace('-','').isalnum()
record=P/args.record;assert not record.exists();record.mkdir()
for name in tuple(os.environ):
    if name.startswith('SPINE_'):del os.environ[name]
os.environ['SPINE_TEST_WORKER']='4317'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
subject=P.parent/('v2/source-manifest.json' if args.subject=='v2' else 'source-manifest.json')
assert sha(subject)==args.manifest_sha
m=json.loads(subject.read_text());hashes={str(subject.relative_to(R)):sha(subject),str(Path(__file__).relative_to(R)):sha(Path(__file__))};sources={}
for n,e in m['files'].items():
    path=R/e['candidate_path'];assert sha(path)==e['candidate_sha256'],n
    hashes[str(path.relative_to(R))]=sha(path);sources[n]=path
correction_path=R/'exchange/correction-audience-anchor-2026-09-15/source-manifest.json'
assert sha(correction_path)=='e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1'
c=json.loads(correction_path.read_text());hashes[str(correction_path.relative_to(R))]=sha(correction_path)
for entries in [c['dependencies'],c['migration_bootstrap'],m.get('finite_caller_schema_reads',{})]:
    for n,h in entries.items():
        path=R/n;assert path.is_relative_to(R) and '..'not in Path(n).parts
        assert sha(path)==h,n;hashes[n]=h
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        source=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,source) if source else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a';NAME='spine-intake-test-pg-4317';PORT=9818;LABEL='r3-receipt-review-one-'+args.subject+'-'+args.record+'-4317'
assert db_util.CONTAINER==NAME and db_util.PORT==PORT;db_util.IMAGE=IMAGE
migrations={Path(n).name:R/n for n in c['migration_bootstrap']}
for n,path in sources.items():
    if n.endswith('.sql'):migrations[path.name]=path
assert len(migrations)==128;db_util.MIGRATIONS=[migrations[n]for n in sorted(migrations)]
def docker(*v):return subprocess.run(['docker',*v],capture_output=True,text=True,check=True)
def present():return NAME in docker('ps','-a','--format','{{.Names}}').stdout.splitlines()
assert not present(),'Assigned worker occupied'
with socket.socket()as sock:sock.bind(('127.0.0.1',PORT))
assert docker('image','inspect',IMAGE,'--format','{{.Id}}').stdout.strip()==IMAGE
owned=False;events=['exclusive absence, free loopback port and pinned image verified']
def remove():
    global owned
    if not owned:return
    assert docker('inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME).stdout.strip()==LABEL
    docker('rm','-f','-v',NAME);owned=False;events.append('label-checked removal including volumes')
raw=db_util._run
def bounded(*v,**kw):
    global owned
    if v[:4]==('docker','rm','-f','-v'):
        assert v[4:]==(NAME,);remove();return subprocess.CompletedProcess(v,0,b'',b'')
    if v[:3]==('docker','run','-d'):
        assert not present();v=list(v);v[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+LABEL];v[v.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
        out=raw(*v,**kw)
        if out.returncode==0:owned=True;events.append('created '+NAME)
        return out
    return raw(*v,**kw)
db_util._run=bounded
from probes import ReceiptReview
names=(['test_pending_update_cannot_reuse_completed_staging_identity','test_legacy_update_cannot_reuse_deleted_quarantine_identity'] if args.identity_only else sorted(n for n in ReceiptReview.__dict__ if n.startswith('test_')))
selected=[ReceiptReview(n)for n in names]
for module in tuple(sys.modules.values()):
    file=getattr(module,'__file__',None)
    if file:
        path=Path(file).resolve()
        if path.is_relative_to(R) and path.suffix=='.py':hashes[str(path.relative_to(R))]=sha(path)
(record/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
start=time.monotonic();result=None
try:
    with(record/'pg.txt').open('w')as stream:result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    remove();absent=not present();changed=[n for n,h in hashes.items()if sha(R/n)!=h]
    summary={'subject_manifest':sha(subject),'subject':args.subject,'python':sys.version,'image':IMAGE,'migrations':128,'selected':[x.id()for x in selected],'run':result.testsRun if result else 0,'failures':len(result.failures)if result else None,'errors':len(result.errors)if result else None,'seconds':time.monotonic()-start,'inputs_count':len(hashes),'inputs_sha256':sha(record/'inputs.json'),'events':events,'container':NAME,'port':PORT,'container_absent':absent,'changed_inputs':changed,'all_inputs_unchanged':not changed,'limits':'Independent fictional PG receipt scope, not authorization, portable proof, full oracle or landing.'}
    (record/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));assert absent and not changed
raise SystemExit(0 if result and result.wasSuccessful()else 1)
