"""Read-only comparison of a frozen PR48 candidate to its actual R7 base."""
from pathlib import Path
import ast,hashlib,json,subprocess,sys
BASE='dedb9b2348e1ca6d21e257206b641fc69df990c0'
repo=Path(sys.argv[1]);head=sys.argv[2];out=Path(sys.argv[3])
def git(*a):return subprocess.check_output(['git','-C',str(repo),*a],text=True)
def src(ref,path):return git('show',ref+':'+path)
def dump(node):return ast.dump(node,include_attributes=False)
assert git('rev-parse',head).strip()==head
assert git('merge-base',BASE,head).strip()==BASE
changed=git('diff','--name-only',BASE,head).splitlines()
allowed={'db/migrations/0126_stored_terminal_holds.sql','db/apply_harness.py','packages/spine/tests/test_damper.py','packages/spine/tests/test_migrations.py','packages/spine/tests/test_store_terminal_holds.py','ARCHITECTURE_MAP.md','session/HANDOFF_LOG.md'}
assert set(changed)<=allowed,changed
oldm=[p for p in git('ls-tree','-r','--name-only',BASE,'db/migrations').splitlines() if p.endswith('.sql') and '/0126_' not in p]
assert len(oldm)==125
for p in oldm:assert src(BASE,p)==src(head,p),p
p='packages/spine/tests/test_damper.py';a=ast.parse(src(BASE,p));b=ast.parse(src(head,p))
ca=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='DamperTest');cb=next(x for x in b.body if isinstance(x,ast.ClassDef) and x.name=='DamperTest')
old_funcs={x.name:dump(x) for x in ca.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))};new_funcs={x.name:dump(x) for x in cb.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
for name,body in old_funcs.items():
 if name!='setUp':assert new_funcs[name]==body,name
assert set(old_funcs)==set(new_funcs)
# The complete module outside setUp must have identical executable AST.
ca.body=[x for x in ca.body if not isinstance(x,ast.FunctionDef) or x.name!='setUp'];cb.body=[x for x in cb.body if not isinstance(x,ast.FunctionDef) or x.name!='setUp'];assert dump(a)==dump(b)
p='db/apply_harness.py';a=ast.parse(src(BASE,p));b=ast.parse(src(head,p))
seeds=[n for n in ast.walk(b) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='t2card' for t in n.targets)]
assert len(seeds)==1
call=seeds[0].value;assert isinstance(call,ast.Call)
added=[k for k in call.keywords if k.arg=='tenant'];assert len(added)==1 and isinstance(added[0].value,ast.Name) and added[0].value.id=='T2'
call.keywords.remove(added[0]);assert dump(a)==dump(b),'harness changed beyond lawful T2 seed context'
p='packages/spine/tests/test_migrations.py';a=ast.parse(src(BASE,p));b=ast.parse(src(head,p))
def normalized_module(tree,correct_anchor):
 for node in ast.walk(tree):
  if isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body.pop(0)
 if correct_anchor:
  method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING')
  calls=[n for n in ast.walk(method) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='assertEqual' and len(n.args)>1 and isinstance(n.args[1],ast.Constant) and n.args[1].value==67]
  assert len(calls)==1;calls[0].args[1].value=62
 return dump(tree)
assert normalized_module(a,False)==normalized_module(b,True),'migration guard changed beyond count and prose'
p='packages/spine/tests/test_store_terminal_holds.py';a=ast.parse(src(BASE,p));b=ast.parse(src(head,p))
def functions(tree):
 return {x.name:{f.name:dump(f) for f in x.body if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))} for x in tree.body if isinstance(x,ast.ClassDef)}
fa,fb=functions(a),functions(b)
for cname,methods in fa.items():
 for name,body in methods.items():assert fb[cname][name]==body,(cname,name)
contract=json.loads(src(BASE,'tools/stranger_sources.json'));assert src(BASE,'tools/stranger_sources.json')==src(head,'tools/stranger_sources.json')
for p,digest in contract['files'].items():assert hashlib.sha256(src(head,p).encode()).hexdigest()==digest,p
migration='db/migrations/0126_stored_terminal_holds.sql'
result={'base':BASE,'candidate':head,'changed_paths':changed,'old_migrations_byte_identical':len(oldm),'damper_unchanged_old_test_bodies':sum(n.startswith('test_') for n in old_funcs),'damper_unchanged_helpers':sorted(n for n in old_funcs if not n.startswith('test_') and n!='setUp'),'dbapply_only_executable_change':'tenant=T2 on existing positive seed; original FK probes/assertions identical','migration_guard_only_executable_change':'measured expected count62 to67; all scanner patterns, allowlist and other executable AST identical','old_store_methods_exact':sum(len(m) for m in fa.values()),'source_bindings_exact':len(contract['files']),'migration_before_sha256':hashlib.sha256(src(BASE,migration).encode()).hexdigest(),'migration_after_sha256':hashlib.sha256(src(head,migration).encode()).hexdigest(),'limits':'Source conservation only; migration semantic and live behavioral judgments remain separate.'}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
