"""Independent finite bindings, exact patch reconstruction, ordinary discovery."""
from pathlib import Path
import ast, collections, hashlib, importlib.abc, importlib.util, json, os, re, sys, unittest
OUT=Path(__file__).resolve().parent; PACK=OUT.parent; ROOT=PACK.parents[3]
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
os.environ.update(PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='4298')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACK/'source-manifest.json')=='d18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87'
m=json.loads((PACK/'source-manifest.json').read_text());base=json.loads((PACK.parent/'source-manifest.json').read_text())
assert sha(PACK/'candidate.patch')==m['candidate_patch_sha256']=='a376e07e8c4c6a19d0fe872e1260b7016f53c8e697f93aeafe61354b1a09c306'
assert sha(PACK/'own-delta.patch')==m['own_delta_patch_sha256']=='6e81fd2cf3c3d0922c1b80712a4730f148b266d09aa74f48ed0f981f2d0b682d'
sources={name:ROOT/item['candidate_path'] for name,item in m['files'].items()}
for name,p in sources.items():
 assert sha(p)==m['files'][name]['candidate_sha256'],name
 actual=ROOT/name
 assert (sha(actual) if actual.exists() else None)==m['files'][name]['source_sha256'],name
for group in ['dependencies','migration_bootstrap','frozen_originals']:
 for name,digest in m[group].items():assert sha(ROOT/name)==digest,name
for name in m['unchanged_source_targets']:
 assert sha(sources[name])==base['files'][name]['candidate_sha256'],name

def reconstruct(file,prior):
 chunks=file.read_text().splitlines(keepends=True); i=0;seen=[]
 while i<len(chunks):
  assert chunks[i].startswith('--- ');i+=1
  assert chunks[i].startswith('+++ b/');name=chunks[i][6:].rstrip('\n');i+=1
  src=(ROOT/base['files'][name]['candidate_path']) if prior else ROOT/name
  lines=src.read_text().splitlines(keepends=True) if src.exists() else []
  result=[]; cursor=0
  while i<len(chunks) and not chunks[i].startswith('--- '):
   h=re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n',chunks[i]);assert h,chunks[i]
   start=max(0,int(h[1])-1);assert start>=cursor
   result+=lines[cursor:start];cursor=start;i+=1;deleted=added=0
   while i<len(chunks) and not chunks[i].startswith(('--- ','@@ ')):
    sign,body=chunks[i][0],chunks[i][1:];assert sign in ' +-'
    if sign in ' -':assert lines[cursor]==body,(name,cursor);cursor+=1;deleted+=1
    if sign in ' +':result.append(body);added+=1
    i+=1
   assert deleted==int(h[2] or 1) and added==int(h[4] or 1)
  result+=lines[cursor:]
  assert ''.join(result).encode()==sources[name].read_bytes(),name
  seen.append(name)
 assert len(seen)==len(set(seen))
 assert set(seen)==set(m['own_targets'] if prior else sources)
 return seen

class Overlay(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  p=sources.get(fullname.replace('.','/')+'.py')
  return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())

def discovery():
 path=sources['packages/spine/tests/test_terminal_holds.py']
 loader=unittest.TestLoader();suite=loader.discover(str(path.parent),pattern=path.name)
 assert not loader.errors,loader.errors
 def flatten(s):
  for x in s:
   if isinstance(x,unittest.TestSuite):yield from flatten(x)
   else:yield x.id()
 ids=list(flatten(suite));defined=[]
 for cls in ast.parse(path.read_text()).body:
  if isinstance(cls,ast.ClassDef):
   defined += [cls.name+'.'+f.name for f in cls.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')]
 found=['.'.join(x.split('.')[-2:]) for x in ids]
 assert len(ids)==len(set(ids))==33 and sorted(found)==sorted(defined)
 return dict(count=33,unique=33,counts=dict(collections.Counter(x.split('.')[-2] for x in ids)),ids=ids)
if __name__=='__main__':
 result=dict(cumulative=reconstruct(PACK/'candidate.patch',False),delta=reconstruct(PACK/'own-delta.patch',True),unchanged=len(m['unchanged_source_targets']),verified=dict(sources=34,dependencies=len(m['dependencies']),migrations=len(m['migration_bootstrap']),originals=len(m['frozen_originals'])),discovery=discovery())
 (OUT/'source-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
