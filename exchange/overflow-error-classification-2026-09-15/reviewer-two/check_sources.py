"""Finite source binding, zero-fuzz reconstruction and ordinary discovery only."""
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
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PACKET=HERE.parent
sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
first=json.loads((HERE/'source-check.json').read_text())
for name,digest in first['subject'].items():assert sha(PACKET/name)==digest,name
manifest=json.loads((PACKET/'source-manifest.json').read_text())
parent=ROOT/manifest['parent']['path'];assert sha(parent)==manifest['parent']['sha256']
base=json.loads(parent.read_text())
sources={}
for name,e in manifest['files'].items():
    p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],name;sources[name]=p
    if name.endswith('.py'):compile(p.read_text(),str(p),'exec')
    if name not in manifest['own_targets']:assert e==base['files'][name],name
evidence=json.loads((PACKET/'evidence-manifest.json').read_text())
for name,digest in evidence['bindings'].items():
    p=ROOT/name
    assert p.is_relative_to(PACKET) and '/reviewer-' not in name,name
    assert sha(p)==digest,name
rec=HERE/'reconstruction-py312';rec.mkdir()
for name in manifest['own_targets']:
    e=manifest['files'][name]
    if e.get('original_path'):
        src=ROOT/e['original_path'];assert sha(src)==e['original_sha256']
        dest=rec/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
r=subprocess.run(['patch','-p1','--fuzz=0','--batch','-i',str(PACKET/'candidate.patch')],cwd=rec,text=True,capture_output=True)
assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower(),r.stdout+r.stderr
for name in manifest['own_targets']:assert sha(rec/name)==manifest['files'][name]['candidate_sha256']
e=manifest['files']['packages/spine/intake/damper.py']
a=ast.parse((ROOT/e['original_path']).read_text());b=ast.parse((ROOT/e['candidate_path']).read_text())
named=lambda t:{n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
x,y=named(a),named(b)
assert {k for k in x if x[k]!=y.get(k)}=={'_validate','submit_report','_drain_locked'}
assert set(y)-set(x)=={'InvalidIntakePayload','_queued_report_fields'}
assign=lambda t:[ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.Assign,ast.AnnAssign))]
assert assign(a)==assign(b)
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import test_overflow_error_classification as module
def flatten(suite):
    for t in suite:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t.id()
ids=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
tree=ast.parse(sources['packages/spine/tests/test_overflow_error_classification.py'].read_text())
local=[f'{module.__name__}.{n.name}.{v.name}' for n in tree.body if isinstance(n,ast.ClassDef) for v in n.body if isinstance(v,ast.FunctionDef) and v.name.startswith('test_')]
assert len(ids)==len(set(ids))==len(local)==7 and set(ids)==set(local)
record={'python':sys.version,'selected':len(sources),'compiled_python':sum(n.endswith('.py') for n in sources),
    'parent_entries_equal':60,'evidence_bindings_verified':len(evidence['bindings']),'zero_fuzz_no_offset':r.stdout,
    'ordinary_module_ids':ids,'ast_local_ids':local,'database_started':False,'gate_or_scanner_run':False,
    'subject':first['subject'],'selected_hashes':first['selected_hashes']}
(HERE/'source-check-py312.json').write_text(json.dumps(record,indent=2)+'\n')
print({k:record[k] for k in ('python','selected','compiled_python','parent_entries_equal','evidence_bindings_verified','database_started')})
