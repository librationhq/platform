"""Exact finite source overlay; no product writes or recursive source copying."""
import hashlib,importlib.abc,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=HERE.parent/'guard-candidate/v2'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['SPINE_TEST_WORKER']='4300'
OWN=['packages/spine/route/apply.py','packages/spine/triage/ratify.py',
     'packages/spine/tests/test_route.py','packages/spine/tests/test_actual_card_state.py']

def install(baseline=False):
    raw=(BASE/'source-manifest.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87'
    manifest=json.loads(raw);sources={}
    for name,item in manifest['files'].items():
        path=ROOT/item['candidate_path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['candidate_sha256'],name
        sources[name]=path
    for name in OWN:
        path=HERE/'files'/name
        if path.exists() and (not baseline or name.endswith('test_actual_card_state.py')):sources[name]=path
    class Overlay(importlib.abc.MetaPathFinder):
        def find_spec(self,fullname,path=None,target=None):
            source=sources.get(fullname.replace('.','/')+'.py')
            return importlib.util.spec_from_file_location(fullname,source) if source else None
    sys.meta_path.insert(0,Overlay())
    from packages.spine.tests import db_util
    migrations={}
    for name,digest in manifest['migration_bootstrap'].items():
        path=ROOT/name;assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
        migrations[path.name]=path
    for name,path in sources.items():
        if name.endswith('.sql'):migrations[path.name]=path
    db_util.MIGRATIONS=[migrations[name] for name in sorted(migrations)]
    return sources
