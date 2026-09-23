"""Exactly one named frozen module's ordinary loader/AST inventory; no DB."""
import ast
import hashlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
PACKET=HERE.parent.parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=PACKET/'source-manifest.json'
assert sha(manifest)=='ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d'
m=json.loads(manifest.read_text());sources={};hashes={str(manifest.relative_to(ROOT)):sha(manifest)}
for target,e in m['files'].items():
    p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],target
    sources[target]=p;hashes[e['candidate_path']]=sha(p)
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import test_notice_action_review as subject
def flatten(suite):
    for value in suite:
        if isinstance(value,unittest.TestSuite):yield from flatten(value)
        else:yield value
path=sources['packages/spine/tests/test_notice_action_review.py']
tree=ast.parse(path.read_text())
defined=[n.name for n in tree.body if isinstance(n,ast.ClassDef)]
expected=sum(len([f for f in node.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')])
             for node in tree.body if isinstance(node,ast.ClassDef))
loaded=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(subject)))
foreign=[t.id() for t in loaded if type(t).__module__!=subject.__name__]
record={'source_path':str(path),'source_sha256':sha(path),'defined_classes':defined,
    'defined_test_methods':expected,'ordinary_discovered_methods':len(loaded),
    'foreign_discovered_methods':foreign,'all_discovered_ids':[t.id() for t in loaded],
    'all_source_hashes_unchanged':all(sha(ROOT/n)==d for n,d in hashes.items()),
    'scope':'Only test_notice_action_review module inventory. No tests/DB/oracle/full scan executed.'}
(HERE/'discovery-baseline.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ('defined_classes','defined_test_methods','ordinary_discovered_methods','foreign_discovered_methods')},indent=2))
raise SystemExit(0 if not foreign and len(loaded)==expected else 1)
