import hashlib,importlib.abc,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT));os.environ['PYTHONDONTWRITEBYTECODE']='1';os.environ['SPINE_TEST_WORKER']='4315'
def install():
 m=json.loads((HERE.parent/'source-manifest.json').read_text())
 assert hashlib.sha256((HERE.parent/'source-manifest.json').read_bytes()).hexdigest()=='e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1'
 sources={n:HERE/'runtime'/n for n in m['files']}
 for n,p in sources.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==m['files'][n]['candidate_sha256'],n
 class Exact(importlib.abc.MetaPathFinder):
  def find_spec(self,fullname,path=None,target=None):
   p=sources.get(fullname.replace('.','/')+'.py');return importlib.util.spec_from_file_location(fullname,p) if p else None
 sys.meta_path.insert(0,Exact())
 from packages.spine.tests import db_util
 migrations={Path(n).name:ROOT/n for n in m['migration_bootstrap']}
 migrations.update({Path(n).name:p for n,p in sources.items() if n.endswith('.sql')})
 db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
 assert (db_util.CONTAINER,db_util.PORT)==('spine-intake-test-pg-4315',9816)
 return sources
