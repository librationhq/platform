"""Finite exact-copy overlay for this review and its isolated UUID workers."""
import sys
sys.dont_write_bytecode=True
import os,hashlib,importlib.abc,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['SPINE_TEST_WORKER']='4314'
sys.path.insert(0,str(ROOT))
def install():
 manifest=json.loads((HERE.parent/'source-manifest.json').read_text())
 assert hashlib.sha256((HERE.parent/'source-manifest.json').read_bytes()).hexdigest()=='e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1'
 sources={}
 for name,item in manifest['files'].items():
  path=HERE/'runtime'/name
  assert hashlib.sha256(path.read_bytes()).hexdigest()==item['candidate_sha256'],name
  sources[name]=path
 class Overlay(importlib.abc.MetaPathFinder):
  def find_spec(self,fullname,path=None,target=None):
   source=sources.get(fullname.replace('.','/')+'.py')
   return importlib.util.spec_from_file_location(fullname,source) if source else None
 sys.meta_path.insert(0,Overlay())
 from packages.spine.tests import db_util
 migrations={}
 for name,digest in manifest['migration_bootstrap'].items():
  path=ROOT/name
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
  migrations[path.name]=path
 for name,path in sources.items():
  if name.endswith('.sql'):migrations[path.name]=path
 db_util.MIGRATIONS=[migrations[name] for name in sorted(migrations)]
 return sources
