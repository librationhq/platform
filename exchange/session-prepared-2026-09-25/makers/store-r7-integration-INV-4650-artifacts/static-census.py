*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Read-only git/AST audit of exact R7 and retained diagnostic output."""
import ast,hashlib,json,pathlib,re,subprocess
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');A=pathlib.Path(__file__).parent
H='dedb9b2348e1ca6d21e257206b641fc69df990c0';B='643c7e7812c0cff6bead1323b431435b8241fe20';STORE='95f6558528d88e343dffd000bc9443a0e58533f5'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def src(h,p):return git('show',h+':'+p)
paths=git('ls-tree','-r','--name-only',H,'packages/spine/tests').decode().splitlines()
files=[p for p in paths if pathlib.PurePosixPath(p).parent.as_posix()=='packages/spine/tests' and pathlib.PurePosixPath(p).name.startswith('test') and p.endswith('.py')]
blobs={pathlib.PurePosixPath(p).stem:src(H,p) for p in files};heavy=('test_pipeline','test_workorder','test_console','test_damper','test_confession')
ordered=sorted(heavy,key=lambda m:(-len(blobs[m]),m))+sorted(set(blobs)-set(heavy));partition=[ordered[i::6] for i in range(6)]
assert len(files)==141 and sum(map(len,partition))==141
migration='db/migrations/0126_stored_terminal_holds.sql';old=git('ls-tree','-r','--name-only',B,'db/migrations').decode().splitlines();unchanged=all(src(B,p)==src(H,p) for p in old);assert len(old)==125 and unchanged
same={p:src(B,p)==src(H,p) for p in ['db/apply_harness.py','evals/run_evals.py','evals/statespec_shards.py','packages/spine/tests/test_damper.py','packages/spine/tests/test_console_quarantine.py']};assert all(same.values());assert src(H,migration)==src(STORE,migration)
tree=ast.parse(blobs['test_damper']);klass=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='DamperTest');tests=sorted(n.name for n in klass.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test'));predicted=[n for n in tests if n>'test_the_key_is_scoped_to_tenant_and_channel'];log=(A/'damper-full.log').read_text();observed=re.findall(r'^ERROR: (\w+) \(',log,re.M);assert predicted==observed and len(observed)==8
assert log.count('line 73, in setUp')==8;assert log.count('psycopg.errors.CheckViolation: stored hold validation requires the current tenant context')==8;assert 'Ran 57 tests in 18.484s' in log and 'FAILED (errors=8)' in log
oracle=A.parent.parent/'reviewed-local-integration-r7-oracle.log';raw=oracle.read_bytes();(A/'oracle-retained.log').write_bytes(raw)
result={'head':H,'base':B,'frozen_store':STORE,'migration_sha256':hashlib.sha256(src(H,migration)).hexdigest(),'migration_byte_equal_store':True,'old_125_migrations_unchanged':unchanged,'unchanged_files':same,'partition':partition,'modules':141,'known_green_shards_in_retained_tail':[6,3,2],'other_shard_results_not_recoverable_from_retained_tail':[1,4],'damper_shard':5,'damper_tests':len(tests),'damper_predicted_errors':predicted,'damper_observed_errors':observed,'all_errors_at_same_setup_line':True,'damper_test_exit':json.loads((A/'damper-result.json').read_text())['exit'],'root_oracle_sha256':hashlib.sha256(raw).hexdigest(),'root_oracle_bytes':len(raw),'source_status':git('status','--porcelain').decode(),'review_branch_preserved':git('rev-parse','codex/stranger-r6-binding-door-4650').decode().strip(),'store_branch_preserved':git('rev-parse','codex/store-terminal-fence').decode().strip(),'real_dependency_directory':(W/'web/node_modules').is_dir() and not (W/'web/node_modules').is_symlink()}
assert result['source_status']=='' and result['real_dependency_directory'];(A/'static-census.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='partition'},indent=2))
