*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,copy,hashlib,json,re,subprocess,sys,time
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');A=Path(__file__).parent;S=A.parent.parent
B='dedb9b2348e1ca6d21e257206b641fc69df990c0';H='0ae8471493caf1601b450aa4cb9a6fc67549a374';I='65ca7236b5f95469ed33d7004e7de91b423fed3f'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def txt(*a):return git(*a).decode().strip()
def blob(c,p):return git('show',c+':'+p)
def sha(b):return hashlib.sha256(b).hexdigest()
start=time.monotonic();out={'base':B,'head':H}
assert txt('rev-parse','HEAD')==H and not txt('status','--porcelain=v1')
assert txt('rev-parse',H+'^')==txt('rev-parse',I+'^')==B
assert txt('rev-parse',H+'^{tree}')==txt('rev-parse',I+'^{tree}')=='b69a60f853643b51669d07fb19fae5a0ef3c77a9'
assert git('show','-s','--format=%B',H)==git('show','-s','--format=%B',I)
assert txt('show','-s','--format=%an <%ae>|%cn <%ce>',H)=='Codex <[an address-shaped token the person-data guard refuses, redacted]>|Codex <[an address-shaped token the person-data guard refuses, redacted]>'
out['attribution']={'same_tree':txt('rev-parse',H+'^{tree}'),'same_message':True,'final_identity':txt('show','-s','--format=%an <%ae>|%cn <%ce>',H),'initial_ref_preserved':bool(txt('branch','--contains',I))}
paths=txt('diff','--name-only',B,H).splitlines();assert paths==['db/apply_harness.py','db/migrations/0126_stored_terminal_holds.sql','packages/spine/tests/test_damper.py','packages/spine/tests/test_migrations.py','packages/spine/tests/test_store_terminal_holds.py']
out['paths']=[dict(path=p,before_sha256=sha(blob(B,p)),after_sha256=sha(blob(H,p))) for p in paths]
(A/'source.diff').write_bytes(git('diff',B,H));(A/'numstat.txt').write_bytes(git('diff','--numstat',B,H))
oldm=txt('ls-tree','-r','--name-only',B,'--','db/migrations').splitlines();oldm=[p for p in oldm if not p.endswith('0126_stored_terminal_holds.sql')];assert len(oldm)==125
assert all(blob(B,p)==blob(H,p) for p in oldm);out['old_migrations']=[{'path':p,'sha256':sha(blob(H,p))} for p in oldm]

def functions(data):
 tree=ast.parse(data);return {n.name:ast.get_source_segment(data.decode(),n) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
p='packages/spine/tests/test_damper.py';old=blob(B,p);new=blob(H,p);of=functions(old);nf=functions(new)
assert of.keys()==nf.keys();changed=[k for k in of if of[k]!=nf[k]];assert changed==['setUp']
assert old.decode().replace(of['setUp'],nf['setUp'],1)==new.decode()
out['damper']={'tests':len([n for n in of if n.startswith('test_')]),'unchanged_functions':len(of)-1,'changed':['setUp'],'whole_module_other_bytes_exact':True};assert out['damper']['tests']==57 and out['damper']['unchanged_functions']==70
cls=next(n for n in ast.parse(new).body if isinstance(n,ast.ClassDef) and n.name=='DamperTest'); out['damper']['direct_preserved_methods']=len([n for n in cls.body if isinstance(n,ast.FunctionDef)])-1; assert out['damper']['direct_preserved_methods']==67
p='packages/spine/tests/test_store_terminal_holds.py';old=blob(B,p);new=blob(H,p)
def direct_methods(data):
 cls=next(n for n in ast.parse(data).body if isinstance(n,ast.ClassDef));return {n.name:ast.get_source_segment(data.decode(),n) for n in cls.body if isinstance(n,ast.FunctionDef)}
of=direct_methods(old);nf=direct_methods(new)
assert all(nf[k]==v for k,v in of.items());added=sorted(set(nf)-set(of));assert added==['_compatibility_attempt','test_missing_parent_uses_real_fk_in_owner_replica_and_app_origin','test_new_parent_after_old_snapshot_refuses_without_a_durable_hold']
cls=next(n for n in ast.parse(new).body if isinstance(n,ast.ClassDef));first=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='_compatibility_attempt');nextold=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='test_each_terminal_refuses_each_independent_hold_on_card_update');lines=new.splitlines(keepends=True);restored=b''.join(lines[:first.lineno-1]+lines[nextold.lineno-1:]);assert restored==old
oldtree=ast.parse(old); oldcls=next(n for n in oldtree.body if isinstance(n,ast.ClassDef)); direct=len([n for n in oldcls.body if isinstance(n,ast.FunctionDef)]); assert direct==33
out['store_methods']={'old_direct_methods_exact':direct,'all_old_FunctionDefs':len([n for n in ast.walk(oldtree) if isinstance(n,ast.FunctionDef)]),'unique_old_function_names':len(of),'added':added,'whole_module_restoration_exact':True}

class StripDoc(ast.NodeTransformer):
 def generic_visit(self,node):
  node=super().generic_visit(node)
  if isinstance(node,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body=node.body[1:]
  return node

def norm(tree):return ast.dump(StripDoc().visit(tree),include_attributes=False)
p='packages/spine/tests/test_migrations.py';old=ast.parse(blob(B,p));new=ast.parse(blob(H,p));target=next(n for n in ast.walk(old) if isinstance(n,ast.FunctionDef) and n.name=='test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING')
call=next(n for n in ast.walk(target) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='assertEqual' and len(n.args)>1 and isinstance(n.args[1],ast.Constant) and n.args[1].value==62);call.args[1]=ast.Constant(value=67)
assert norm(old)==norm(new);out['migration_guard']='Entire executable AST identical after sole expected62-to67 replacement; docstrings excluded, comments nonexecutable'
p='db/apply_harness.py';old=ast.parse(blob(B,p));new=ast.parse(blob(H,p));node=next(n for n in ast.walk(old) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='t2card' for t in n.targets));assert isinstance(node.value,ast.Call) and not node.value.keywords;node.value.keywords.append(ast.keyword(arg='tenant',value=ast.Name(id='T2',ctx=ast.Load())));assert ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False);out['harness']='Entire AST identical after one tenant=T2 keyword on t2card seed; all negative calls exact'
p='db/migrations/0126_stored_terminal_holds.sql';old=blob(B,p).decode();new=blob(H,p).decode()
def sqlfuncs(s):return {m.group(1):m.group(0) for m in re.finditer(r'CREATE FUNCTION spine\.(\w+)\b.*?END \$\$;',s,re.S)}
of=sqlfuncs(old);nf=sqlfuncs(new);assert of.keys()==nf.keys();changed=[k for k in of if of[k]!=nf[k]];assert changed==['validate_card_holds','child_card_holds'];restored=new
for k in changed:restored=restored.replace(nf[k],of[k],1)
assert restored==old
remove="""                IF NOT FOUND THEN
                    RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = 'card_hold_context',
                        MESSAGE = 'stored hold mutation requires a readable parent';
                END IF;"""
add="""                -- A missing or snapshot-invisible parent is the existing
                -- immediate composite FK's decision; retain its real refusal."""
assert of['child_card_holds'].replace(remove,add,1)==nf['child_card_holds']
out['sql']={'changed_functions':changed,'other_bytes_exact':True,'serializer_change_exactly_missing_parent_exception_removal':True}
contract=json.loads(blob(H,'tools/stranger_sources.json'));assert blob(B,'tools/stranger_sources.json')==blob(H,'tools/stranger_sources.json');out['bindings']=[dict(path=p,expected=h,actual=sha(blob(H,p))) for p,h in contract['files'].items()];assert len(out['bindings'])==14 and all(x['expected']==x['actual'] for x in out['bindings'])
for p in ['packages/spine/api/console_api.py','packages/spine/tests/test_store_hold_api.py','packages/spine/tests/test_store_hold_upgrade.py','packages/spine/tests/test_tenant_coherence.py','packages/spine/tests/test_suite_integrity.py','ARCHITECTURE_MAP.md','exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:assert blob(B,p)==blob(H,p)
out['unchanged_extra']=True
sys.path.insert(0,str(W));from packages.spine.tests.sqltext import strip_comments
sql=[blob(H,p).decode() for p in oldm+['db/migrations/0126_stored_terminal_holds.sql']];clean=[strip_comments(s) for s in sql]
pat=r'ENABLE\s+ALWAYS\s+TRIGGER';literal=re.findall(r'ALTER\s+TABLE\s+([\w.]+)\s+ENABLE\s+ALWAYS\s+TRIGGER\s+(\w+)', '\n'.join(clean),re.I)
out['source_census']={'files':len(sql),'raw_always':sum(len(re.findall(pat,s,re.I)) for s in sql),'stripped_always':sum(len(re.findall(pat,s,re.I)) for s in clean),'literal':len(literal),'distinct_pairs':len(set(literal)),'pairs':sorted(set(literal)),'raw_rls':sum(len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',s,re.I)) for s in sql),'stripped_rls':sum(len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',s,re.I)) for s in clean)}
assert [out['source_census'][x] for x in ['files','raw_always','stripped_always','literal','distinct_pairs','raw_rls','stripped_rls']]==[126,74,67,63,62,56,56]
maker=S/'makers/store-r7-integration-CURE-4650.md';manifest=S/'makers/store-r7-integration-CURE-4650-artifacts/manifest-final.json';entries=json.loads(manifest.read_bytes())
assert sha(maker.read_bytes())=='8aef7739db41eaf86c240c95c6682c8e4e73491ef9fffd263a65a43694a89a45' and sha(manifest.read_bytes())=='40ae0a554d43fbb9836c3896601009d0a9b9075f3fcece5e495f80507df74ec2'
for e in entries:
 p=Path(e['path']);assert len(p.read_bytes())==e['bytes'] and sha(p.read_bytes())==e['sha256']
out['maker_inputs']={'report_bytes':len(maker.read_bytes()),'report_sha256':sha(maker.read_bytes()),'manifest_entries':len(entries),'manifest_sha256':sha(manifest.read_bytes()),'all_companions_verified':True}
out['seconds']=time.monotonic()-start
(A/'source-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['old_migrations','bindings','source_census']},indent=2));print('source census',json.dumps({k:v for k,v in out['source_census'].items() if k!='pairs'}))
