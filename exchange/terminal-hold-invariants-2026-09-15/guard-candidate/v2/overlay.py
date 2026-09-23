"""Finite source selection shared by discovery and the owned PG runner."""
import hashlib,importlib.abc,importlib.util,json,os,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent;BASE=HERE.parent;ROOT=HERE.parents[3]
TARGET='packages/spine/tests/test_terminal_holds.py'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['SPINE_TEST_WORKER']='4294'

def install(*,baseline=False):
    manifest=json.loads((BASE/'source-manifest.json').read_text())
    assert hashlib.sha256((BASE/'source-manifest.json').read_bytes()).hexdigest()=='0bde1dc90ca5f579d484fbbb3bd7baf27c4b7d6f3153a8590b1622f88fa0fe5d'
    assert hashlib.sha256((BASE/'candidate.patch').read_bytes()).hexdigest()=='bf2fa3282a336882b40a664efea1bf119469b266c4e146e369b4a0d9d51cca6a'
    sources={}
    for name,item in manifest['files'].items():
        path=ROOT/item['candidate_path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['candidate_sha256'],name
        sources[name]=path
    if not baseline:sources[TARGET]=HERE/'files'/TARGET
    class Overlay(importlib.abc.MetaPathFinder):
        def find_spec(self,fullname,path=None,target=None):
            source=sources.get(fullname.replace('.','/')+'.py')
            return importlib.util.spec_from_file_location(fullname,source) if source else None
    sys.meta_path.insert(0,Overlay())
    return sources
