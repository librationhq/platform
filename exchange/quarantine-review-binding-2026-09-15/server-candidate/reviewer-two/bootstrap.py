"""Independent exact finite source verification and owned test overlay."""
import hashlib,importlib.abc,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
os.environ['SPINE_TEST_WORKER']='4313'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'source-manifest.json')=='b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd'
assert sha(PACKET/'candidate.patch')=='fa55a7606ae27fbd0d703cbab4f864a61c5fe8b1dfe3ae61a50fa4b449f94c01'
assert sha(PACKET/'own-delta.patch')=='c29eee3cf2d3937785ae6d4bb44ccf6caec66281481b60a7373b72a5ad1b42ba'
assert sha(PACKET.parent/'PROTOCOL-PROPOSAL.md')=='c5381b256158fe0b3913611e2201084700341293c9f665ec3defddecccde7539'
MANIFEST=json.loads((PACKET/'source-manifest.json').read_text());sources={}
for target,e in MANIFEST['files'].items():
 path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],target
 actual=ROOT/target;assert (sha(actual) if actual.exists() else None)==e['source_sha256'],target
 if e.get('delta_base_path'):assert sha(ROOT/e['delta_base_path'])==e['delta_base_sha256'],target
 sources[target]=path
assert len(sources)==35
class Overlay(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  p=sources.get(fullname.replace('.','/')+'.py')
  return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
inputs=json.loads((PACKET/'final-targeted-inputs.json').read_text())
migrations={}
for name,digest in inputs.items():
 if name.startswith('db/migrations/'):
  p=ROOT/name;assert sha(p)==digest,name;migrations[p.name]=p
for target,p in sources.items():
 if target.endswith('.sql'):migrations[p.name]=p
assert len(migrations)==125
assert db_util.WORKER==4313 and db_util.PORT==9814
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
