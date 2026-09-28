*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast,copy,hashlib,json,pathlib,subprocess
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');A=pathlib.Path(__file__).parent
B='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1';P='e676fb82bc8238feb1aa0bac975b8d278de42829';RED='fab50cd56a2703dc4ed8c9f3385b619ea7f86d73'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def blob(ref,p):return git('show',ref+':'+p)
def tree(ref):return {p.decode():m.decode() for i in git('ls-tree','-rz',ref).split(b'\0') if i for m,p in [i.split(b'\t',1)]}
H=git('rev-parse','HEAD').decode().strip();old=tree(B);new=tree(H)
added={'packages/spine/tests/test_delivery_receipt_matrix.py','packages/spine/tests/delivery_receipt_model.py'}
allowed=added|{'packages/spine/notify/send.py','ARCHITECTURE_MAP.md'}
assert set(new)-set(old)==added and not set(old)-set(new)
conserved=[p for p in old if p not in allowed];assert all(new[p]==old[p] for p in conserved)
path='packages/spine/notify/send.py';assert blob(RED,path)==blob(P,path)
witness=git('rev-parse','91b29587').decode().strip();assert blob(witness,path)==blob(B,path)
assert all(blob(witness,p)==blob(H,p)==blob(RED,p) for p in added)
def funcs(b):
 s=b.decode();return {n.name:(n,ast.get_source_segment(s,n)) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
f0,f1=funcs(blob(P,path)),funcs(blob(H,path));assert set(f0)==set(f1)
assert all(f0[n][1]==f1[n][1] for n in f0 if n!='record_dlr')
expected=copy.deepcopy(f0['record_dlr'][0]);matches=[n for n in ast.walk(expected) if isinstance(n,ast.If) and ast.dump(n.test)==ast.dump(ast.parse('to == state',mode='eval').body)]
assert len(matches)==1 and isinstance(matches[0].body[-1],ast.Return)
matches[0].body.insert(-1,ast.parse('if to == "carrier_delivered":\n    break').body[0])
assert ast.dump(expected)==ast.dump(f1['record_dlr'][0])
s0=blob(P,path).decode();s1=blob(H,path).decode();anchor='\n    if to == "carrier_delivered":';stop='\n\ndef mark_ambiguous'
assert s0[s0.index(anchor):s0.index(stop)]==s1[s1.index(anchor):s1.index(stop)]
def table(b):
 return next(ast.literal_eval(n.value) for n in ast.parse(b).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DLR_MOVE' for t in n.targets))
assert table(blob(H,path))==table(blob(P,path))
assert table(blob(H,path))=={**table(blob(B,path)),('sms','delivered','carrier_delivered'):'carrier_delivered',('sms','failed','failed'):'failed'}
p='packages/spine/tests/test_delivery_receipt_matrix.py'
def tests(b):
 s=b.decode();return {n.name:ast.get_source_segment(s,n) for n in ast.walk(ast.parse(s)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
a,b=tests(blob(P,p)),tests(blob(H,p));rejected='test_interrupted_cancellation_is_explicitly_not_repaired_by_identity';assert set(a)-set(b)=={rejected};assert all(b[k]==v for k,v in a.items() if k!=rejected)
p='packages/spine/tests/delivery_receipt_model.py';a0,a1=ast.parse(blob(P,p)),ast.parse(blob(H,p));a0.body=a0.body[1:];a1.body=a1.body[1:];assert ast.dump(a0)==ast.dump(a1)
contract=json.loads(blob(H,'tools/stranger_sources.json'));assert len(contract['files'])==14;assert blob(B,'tools/stranger_sources.json')==blob(H,'tools/stranger_sources.json');assert all(hashlib.sha256(blob(H,p)).hexdigest()==v for p,v in contract['files'].items())
assert git('rev-parse','codex/delivery-receipt-matrix-4650').decode().strip()==P
assert git('rev-parse','codex/stranger-stage2-cure-4650').decode().strip()=='b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d'
assert (W/'web/node_modules').is_dir() and not (W/'web/node_modules').is_symlink();assert not git('status','--porcelain').strip()
assert (A/'run_owned.py').read_bytes()==(A.parent/'delivery-receipt-matrix-MAKER-4650-artifacts/run_owned.py').read_bytes()
result={'base':B,'preserved_refused':P,'witness_first':witness,'isolated_red':RED,'head':H,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'old_paths':len(old),'outside_allowlist_conserved_count':len(conserved),'outside_allowlist_conserved':conserved,'old_test_directory_paths_conserved':len([p for p in old if p.startswith('packages/spine/tests/')]),'old_SQL_migrations_conserved':len([p for p in old if p.startswith('db/migrations/') and p.endswith('.sql')]),'new_method_count':len(b),'PR58_positive_test_bodies_exact':sorted(set(a)-{rejected}),'PR58_rejected_requirement_preserved_only_in_history':rejected,'reference_model_executable_AST_unchanged':True,'isolated_red_production_exact_PR58':True,'witness_first_production_exact_R9':True,'witness_bytes_exact_red_to_candidate':True,'production_only_additional_AST_if_carrier_delivered_break':True,'original_cancellation_block_byte_exact':True,'all_other_production_functions_byte_exact':True,'only_table_additions_two_SMS_identities':True,'bindings_exact':14,'prior_branches_preserved':True,'observer_exact_PR58':True,'real_dependencies_retained':True,'clean':True}
(A/'source-conservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('outside_allowlist_conserved','PR58_positive_test_bodies_exact')},indent=2))
