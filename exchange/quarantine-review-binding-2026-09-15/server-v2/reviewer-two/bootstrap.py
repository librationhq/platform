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
assert sha(PACKET/'source-manifest.json')=='8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c'
assert sha(PACKET/'candidate.patch')=='b507b161ab657c91f815250528acba314bd7cd5633b5f8d1b8ff5406daff804c'
assert sha(PACKET/'own-delta.patch')=='f6f33888219517ebb6998833ded47ca4e4d6696a24e502eb5a9ba70455665d00'
assert sha(PACKET.parent/'PROTOCOL-PROPOSAL.md')=='c5381b256158fe0b3913611e2201084700341293c9f665ec3defddecccde7539'
MANIFEST=json.loads((PACKET/'source-manifest.json').read_text());sources={}
for target,e in MANIFEST['files'].items():
 path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],target
 actual=ROOT/target;assert (sha(actual) if actual.exists() else None)==e['source_sha256'],target
 if e.get('delta_base_path'):assert sha(ROOT/e['delta_base_path'])==e['delta_base_sha256'],target
 sources[target]=path
assert len(sources)==36
class Overlay(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  p=sources.get(fullname.replace('.','/')+'.py')
  return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
inputs=json.loads((PACKET/'qualified-inputs.json').read_text())
migrations={}
for name,digest in inputs.items():
 if name.startswith('db/migrations/'):
  p=ROOT/name;assert sha(p)==digest,name;migrations[p.name]=p
for target,p in sources.items():
 if target.endswith('.sql'):migrations[p.name]=p
assert len(migrations)==125
assert db_util.WORKER==4313 and db_util.PORT==9814
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]

for name,digest in MANIFEST['prior_refusal'].items():assert sha(ROOT/name)==digest,name
prior=json.loads((PACKET.parent/'server-candidate/source-manifest.json').read_text())
assert sum(e['candidate_sha256']==prior['files'][name]['candidate_sha256'] for name,e in MANIFEST['files'].items() if name in prior['files'])==34
