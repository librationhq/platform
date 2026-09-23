"""Default unittest discovery over exactly the submitted terminal test module."""
import argparse,ast,collections,hashlib,json,unittest
from overlay import HERE,TARGET,install
p=argparse.ArgumentParser();p.add_argument('--baseline',action='store_true');a=p.parse_args()
sources=install(baseline=a.baseline);source=sources[TARGET]
loader=unittest.TestLoader()
suite=loader.discover(str(source.parent),pattern=source.name)
assert not loader.errors,loader.errors
def cases(suite):
    for child in suite:
        if isinstance(child,unittest.TestSuite):yield from cases(child)
        else:yield child
ids=[case.id() for case in cases(suite)]
tree=ast.parse(source.read_text())
defined=sorted((cls.name+'.'+method.name) for cls in tree.body if isinstance(cls,ast.ClassDef)
    for method in cls.body if isinstance(method,ast.FunctionDef) and method.name.startswith('test_'))
found=[name.rsplit('.',2)[-2]+'.'+name.rsplit('.',1)[-1] for name in ids]
counts=dict(sorted(collections.Counter(name.rsplit('.',2)[-2] for name in ids).items()))
out=dict(baseline=a.baseline,mechanism='unittest.TestLoader.discover',source=str(source),
    source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),discovered=len(ids),defined=len(defined),
    intended_missing=sorted(set(defined)-set(found)),extra=sorted(set(found)-set(defined)),
    duplicate_ids=len(ids)-len(set(ids)),counts_by_class=counts,test_ids=ids)
print(json.dumps(out,indent=2))
if a.baseline:
    assert len(ids)==223 and len(defined)==33
    raise SystemExit(1)
assert len(ids)==33 and sorted(found)==defined and len(set(ids))==33
