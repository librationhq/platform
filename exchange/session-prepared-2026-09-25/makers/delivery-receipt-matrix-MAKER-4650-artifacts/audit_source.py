*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast,hashlib,json,pathlib,subprocess
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
A=pathlib.Path(__file__).parent; B='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def tree(ref):
 return {p.decode():m.decode() for i in git('ls-tree','-rz',ref).split(b'\0') if i for m,p in [i.split(b'\t',1)]}
H=git('rev-parse','HEAD').decode().strip(); old=tree(B);new=tree(H)
allowed={'packages/spine/notify/send.py','packages/spine/tests/test_delivery_receipt_matrix.py','packages/spine/tests/delivery_receipt_model.py','ARCHITECTURE_MAP.md'}
added={'packages/spine/tests/test_delivery_receipt_matrix.py','packages/spine/tests/delivery_receipt_model.py'}
assert set(new)-set(old)==added and not set(old)-set(new)
conserved=[p for p in old if p not in allowed];assert all(new[p]==old[p] for p in conserved)
p='packages/spine/notify/send.py'; ob=git('show',B+':'+p); nb=git('show',H+':'+p)
def methods(b):
 s=b.decode();return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
assert methods(ob)==methods(nb)
def moves(b):
 for n in ast.parse(b).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_DLR_MOVE' for t in n.targets):return ast.literal_eval(n.value)
a,b=moves(ob),moves(nb);extra={('sms','delivered','carrier_delivered'):'carrier_delivered',('sms','failed','failed'):'failed'}
assert b=={**a,**extra}
witness='b07fb448ebde754a1b52ecf04bf65afe1f27f6a9'
assert all(git('show',witness+':'+p)==git('show',H+':'+p) for p in added)
assert git('show',witness+':packages/spine/notify/send.py')==ob
contract=json.loads(git('show',H+':tools/stranger_sources.json'));assert len(contract['files'])==14
assert git('show',H+':tools/stranger_sources.json')==git('show',B+':tools/stranger_sources.json')
assert all(hashlib.sha256(git('show',H+':'+p)).hexdigest()==v for p,v in contract['files'].items())
assert git('rev-parse','codex/stranger-stage2-cure-4650').decode().strip()=='b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d'
assert (W/'web/node_modules').is_dir() and not (W/'web/node_modules').is_symlink()
assert not git('status','--porcelain').strip()
result={'base':B,'head':H,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'all_old_paths':len(old),'outside_allowlist_conserved_count':len(conserved),'outside_allowlist_conserved':conserved,'added_paths':sorted(added),'all_old_test_paths_conserved':len([p for p in old if p.startswith('packages/spine/tests/')]),'all_old_migrations_conserved':len([p for p in old if p.startswith('db/migrations/') and p.endswith('.sql')]),'production_functions_exact':list(methods(ob)),'only_executable_delta_two_sms_identities':True,'red_witness_bytes_unchanged_in_candidate':True,'production_at_red_equals_R9':True,'actual_stage1_bindings_conserved':14,'b9a4_branch_preserved':True,'real_node_modules_retained':True,'clean':True}
(A/'source-conservation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('outside_allowlist_conserved','production_functions_exact')},indent=2))
