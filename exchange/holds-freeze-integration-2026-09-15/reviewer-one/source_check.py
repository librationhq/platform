"""Independent exact two-function composition and seven-target reconstruction."""
import ast
import hashlib
import importlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];PACKET=HERE.parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={}
def bind(p,d):
 assert sha(p)==d,str(p);hashes[str(p.relative_to(ROOT))]=d
bind(PACKET/'source-manifest.json','a67da42b052d708127f7b3b6846604b81248b11411f7042677561179e5a17ef8')
bind(PACKET/'candidate.patch','b3d88b264522b0c6f679f81767be9c4106723233d977697762678f216139bf9c')
hashes[str((PACKET/'compose.py').relative_to(ROOT))]=sha(PACKET/'compose.py')
m=json.loads((PACKET/'source-manifest.json').read_text());parents={}
for n,d in m['parents'].items():bind(ROOT/n,d);parents[n]=json.loads((ROOT/n).read_text())
base=parents['exchange/dispatch-session-integration-2026-09-15/source-manifest.json']
holds=parents['exchange/holds-tenant-unit-2026-09-15/v2/source-manifest.json']
freeze=parents['exchange/freeze-tenant-unit-2026-09-15/source-manifest.json']
sources={};compiled=[]
for t,e in m['files'].items():
 p=ROOT/e['candidate_path'];bind(p,e['candidate_sha256']);sources[t]=p
 if t not in m['own_targets']:assert e['candidate_sha256']==base['files'][t]['candidate_sha256'],t
 if t.endswith('.py'):compile(p.read_bytes(),str(p),'exec');compiled.append(t)
api='packages/spine/api/console_api.py';oldpath=ROOT/base['files'][api]['candidate_path'];bind(oldpath,base['files'][api]['candidate_sha256'])
old=oldpath.read_text();replacements=[];targets=set()
def exact_function(text,name):
 nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name]
 assert len(nodes)==1 and not nodes[0].decorator_list;n=nodes[0]
 return ''.join(text.splitlines(True)[n.lineno-1:n.end_lineno])
for component,name,key in [(holds,'_holds_review_or_act','cumulative_targets'),(freeze,'_move_switch','own_targets')]:
 p=ROOT/component['files'][api]['candidate_path'];bind(p,component['files'][api]['candidate_sha256'])
 text=p.read_text();a=exact_function(old,name);b=exact_function(text,name)
 assert old.count(a)==1 and old.replace(a,b,1)==text
 replacements.append((a,b))
 for t in component[key]:
  if t!=api:
   assert t not in targets;assert m['files'][t]==component['files'][t],t
  targets.add(t)
assert targets==set(m['own_targets']) and len(targets)==7
for order in (replacements,list(reversed(replacements))):
 joined=old
 for a,b in order:assert joined.count(a)==1;joined=joined.replace(a,b,1)
 assert joined.encode()==sources[api].read_bytes()
work=Path(tempfile.mkdtemp(prefix='holds-freeze-review-one-reconstruct-',dir='/private/tmp'))
for t in sorted(targets):
 (work/t).parent.mkdir(parents=True,exist_ok=True)
 if t in base['files']:
  e=base['files'][t];p=ROOT/e['candidate_path'];bind(p,e['candidate_sha256']);shutil.copyfile(p,work/t)
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(PACKET/'candidate.patch')],cwd=work,capture_output=True,text=True)
(HERE/'reconstruction.txt').write_text(r.stdout+r.stderr)
assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower()
assert {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()}==targets
for t in targets:assert sha(work/t)==m['files'][t]['candidate_sha256'],t
class Overlay(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  p=sources.get(fullname.replace('.','/')+'.py')
  return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
def flatten(s):
 for t in s:
  if isinstance(t,unittest.TestSuite):yield from flatten(t)
  else:yield t
inventory=[]
for t in sorted(targets-{api}):
 name=t[:-3].replace('/','.');module=importlib.import_module(name)
 ids=[x.id() for x in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
 defined={name+'.'+c.name+'.'+f.name for c in ast.parse(sources[t].read_text()).body if isinstance(c,ast.ClassDef)
          for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')}
 assert set(ids)==defined and len(ids)==len(defined)
 inventory.append({'module':name,'defined':len(defined),'loaded':len(ids),'ids':ids})
assert sum(i['loaded'] for i in inventory)==86
record={'selected_count':len(sources),'compiled_count':len(compiled),'exact_seven_target_reconstruction':True,
'only_two_function_substitutions':True,'same_bytes_in_both_substitution_orders':True,
'six_tests_exact_component_entries':True,'other56_sources_exact_common61':True,
'ordinary_unique_cases':86,'inventory':inventory,'input_changes':[n for n,d in hashes.items() if sha(ROOT/n)!=d],'inputs':hashes}
(HERE/'source-check.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ['selected_count','compiled_count','ordinary_unique_cases','input_changes']},indent=2))
assert not record['input_changes']
