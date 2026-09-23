"""Exact finite cumulative reconstruction, fixture preservation and discovery."""
import ast
import hashlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];PACKET=HERE.parent
sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
subject={'source-manifest-corrected.json':'6a52f776bd121a79138b1b70d27000bd05e21a86fab535db7f8807532948aac7',
 'cumulative.patch':'4563e118e3632259530de7a93d3da58b07a9c01c8023488eb386b880a15e9710',
 'README.md':'af3c0b4adc671d16d2729603c67a6d3dd544ebd28020a3dbf8c8b0c488ce28fb',
 'evidence-manifest.json':'b6b2f1a04fc262b52ed45a9aa7893e068deeec365d0d7a0a605c1cb17a8a512c'}
for n,d in subject.items():assert sha(PACKET/n)==d,n
m=json.loads((PACKET/'source-manifest-corrected.json').read_text())
old=json.loads((PACKET/'source-manifest.json').read_text())
assert sha(PACKET/'source-manifest.json')==m['metadata_correction']['sha256']
assert {k:v for k,v in m.items() if k not in ('patches','metadata_correction')}=={k:v for k,v in old.items() if k!='patches'}
for n,d in m['patches'].items():assert sha(PACKET/n)==d,n
parent_path,parent_digest=next(iter(m['parents'].items()));assert sha(ROOT/parent_path)==parent_digest
prior=json.loads((ROOT/parent_path).read_text());base_path,base_digest=next(iter(prior['parents'].items()))
assert sha(ROOT/base_path)==base_digest;base=json.loads((ROOT/base_path).read_text())
sources={};hashes={}
for n,e in m['files'].items():
 p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],n;sources[n]=p;hashes[e['candidate_path']]=sha(p)
 if n.endswith('.py'):compile(p.read_text(),str(p),'exec')
 if n not in m['cumulative_targets']:assert e==base['files'][n],n
rec=HERE/'reconstruction-final';rec.mkdir()
for n in m['cumulative_targets']:
 if n in base['files']:
  src=ROOT/base['files'][n]['candidate_path'];dest=rec/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
r=subprocess.run(['patch','-p1','--fuzz=0','--batch','-i',str(PACKET/'cumulative.patch')],cwd=rec,text=True,capture_output=True)
assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower(),r.stdout+r.stderr
for n in m['cumulative_targets']:assert sha(rec/n)==m['files'][n]['candidate_sha256'],n
dump=lambda n:ast.dump(n,include_attributes=False)
logical='packages/spine/api/console_api.py'
a=ast.parse((ROOT/base['files'][logical]['candidate_path']).read_text());b=ast.parse(sources[logical].read_text())
assert len(a.body)==len(b.body)
changed=[getattr(x,'name',None) for x,y in zip(a.body,b.body) if dump(x)!=dump(y)]
assert set(changed)=={'console_review_escalation_resolution','console_resolve_escalation'},changed
literal_delta=[]
for x,y in zip(a.body,b.body):
 if dump(x)!=dump(y):
  # Ignore changed explanatory docstrings; all other string literals are the
  # same API/callback/refusal strings, with changed occurrence counts allowed.
  values=lambda n:{v.value for stmt in n.body[1:] for v in ast.walk(stmt) if isinstance(v,ast.Constant) and isinstance(v.value,str)}
  assert values(x)==values(y),(x.name,values(x)^values(y))
def tree(n,which):
 return ast.parse((sources[n] if which=='new' else ROOT/base['files'][n]['candidate_path']).read_text())
def tests(t):
 return {f'{c.name}.{f.name}':dump(f) for c in t.body if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')}
for name in ('test_console_escalations','test_restore_reach_review'):
 n=f'packages/spine/tests/{name}.py';assert tests(tree(n,'old'))==tests(tree(n,'new'))
n='packages/spine/tests/test_console_escalations.py';a,b=tree(n,'old'),tree(n,'new')
old_class=next(v for v in a.body if isinstance(v,ast.ClassDef) and v.name=='Escalations')
setup=next(v for v in old_class.body if isinstance(v,ast.FunctionDef) and v.name=='setUpClass')
seed=next(v for v in b.body if isinstance(v,ast.FunctionDef) and v.name=='prepare_escalations_fixture')
assert [dump(v) for v in setup.body[1:]]==[dump(v) for v in seed.body]
class Overlay(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  p=sources.get(fullname.replace('.','/')+'.py')
  return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
def flatten(suite):
 for t in suite:
  if isinstance(t,unittest.TestSuite):yield from flatten(t)
  else:yield t.id()
ids=[];counts={}
for name in ('test_console_escalations','test_restore_reach_review','test_restore_reach_transactions'):
 module=__import__('packages.spine.tests.'+name,fromlist=['*'])
 found=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)));ids+=found;counts[name]=len(found)
 local=tests(ast.parse(sources['packages/spine/tests/'+name+'.py'].read_text()))
 assert set(found)=={module.__name__+'.'+k for k in local}
assert len(ids)==len(set(ids))==38 and list(counts.values())==[20,12,6]
result={'subject':subject,'python':sys.version,'selected':len(sources),'compiled_python':sum(n.endswith('.py') for n in sources),
 'unchanged_common61_entries':58,'changed_api_functions':changed,'runtime_non_docstring_strings_unchanged':True,
 'existing_test_methods_unchanged':True,'fixture_seed_ast_exact':True,'metadata_correction_source_entries_identical':True,
 'reconstruction_output':r.stdout,'ordinary_discovery_counts':counts,'ordinary_ids':ids,'database_started':False,
 'selected_hashes':hashes,'base':{base_path:base_digest},'direct_parent':{parent_path:parent_digest}}
(HERE/'source-check.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k not in ('selected_hashes','ordinary_ids','subject')})
