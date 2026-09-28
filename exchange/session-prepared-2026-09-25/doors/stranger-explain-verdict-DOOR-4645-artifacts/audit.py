*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,hashlib,json,re,subprocess,sys
sys.dont_write_bytecode=True
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent;M=S/'makers/stranger-explain-verdict-artifacts';W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');B='0ae8471493caf1601b450aa4cb9a6fc67549a374';H='77475881def7f3594806c7e94623d0ab50b100c8'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def blob(h,p):return git('show',h+':'+p)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
manifest=json.loads((M/'artifact-manifest.json').read_bytes());mrows=[]
for n,r in manifest['files'].items():
 b=(M/n).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256'];mrows.append({'path':n,**r})
old=json.loads(blob(B,'tools/stranger_sources.json'));new=json.loads(blob(H,'tools/stranger_sources.json'));changed=[p for p in old['files'] if old['files'][p]!=new['files'][p]];assert changed==['packages/spine/tests/stranger_capture.py']
restored=json.loads(json.dumps(new));restored['files'][changed[0]]=old['files'][changed[0]];assert restored==old
bindings=[]
for p,h in new['files'].items():
 b=blob(H,p);assert sha(b)==h
 if p not in changed:assert b==blob(B,p)
 bindings.append({'path':p,'sha256':h,'unchanged':p not in changed})
p='packages/spine/tests/test_stranger.py';before=blob(B,p).decode();after=blob(H,p).decode();start=after.index('    @staticmethod\n    def explained_stdout');end=after.index("if __name__ == '__main__':",start);assert after[:start]+after[end:]==before
bc=next(n for n in ast.parse(before).body if isinstance(n,ast.ClassDef));ac=next(n for n in ast.parse(after).body if isinstance(n,ast.ClassDef));oldmethods={n.name:n for n in bc.body if isinstance(n,ast.FunctionDef)};newmethods={n.name:n for n in ac.body if isinstance(n,ast.FunctionDef)}
for n,v in oldmethods.items():assert ast.dump(v,include_attributes=False)==ast.dump(newmethods[n],include_attributes=False)
paths=git('diff','--name-only',B,H).decode().splitlines();assert set(paths)=={'packages/spine/tests/test_stranger.py','packages/spine/tests/stranger_capture.py','tools/stranger_sources.json'}
assert git('rev-parse',H+'^').decode().strip()==B
(A/'source.diff').write_bytes(git('diff',B,H));(A/'numstat.txt').write_bytes(git('diff','--numstat',B,H))
# All unchanged capture definitions outside the three intentionally altered functions.
ob=ast.parse(blob(B,changed[0]));nb=ast.parse(blob(H,changed[0]));
def functions(tree):
 return {n.name:n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
o=functions(ob);n=functions(nb);modified=[]
for name,v in o.items():
 if ast.dump(v,include_attributes=False)!=ast.dump(n[name],include_attributes=False):modified.append(name)
assert set(modified)=={'complete_exports','audit_exports'}
verifier=blob(H,'verifier/verify_libration_export.py').decode();layers=sorted(set(re.findall(r'RED \[([a-z]+)\]:',verifier)));assert layers==['canonical','chain','coverage','merkle','timestamp','truncation']
dump(A/'source-audit.json',{'source':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'parent':B,'metadata':git('show','-s','--format=fuller',H).decode(),'maker_manifest_entries':mrows,'bindings':bindings,'only_contract_change':changed,'whole_old_test_file_restored':True,'old_direct_methods':len(oldmethods),'old_tests':len([x for x in oldmethods if x.startswith('test_')]),'new_methods':sorted(set(newmethods)-set(oldmethods)),'capture_changed_existing_functions':modified,'published_red_layers':layers,'paths':paths})
# Read original evidence only; do not update, revalidate as completed, or copy its blobs.
R=S/'reviewed-r8-stage1-replay';inventory=json.loads((M/'original-failed-replay-file-identities.json').read_bytes());current={p.relative_to(R).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in R.rglob('*') if p.is_file()};assert current==inventory
result=json.loads((R/'result.json').read_bytes());partial=result['partial_files'];assert all(sha((R/'capture'/p).read_bytes())==h for p,h in partial.items())
events=[json.loads(p.read_bytes()) for p in sorted((R/'capture').glob('event-*.json'))];calls=[e['data'] for e in events if e['kind']=='original-cli'];assert len(calls)==14
sys.path.insert(0,str(W));from packages.spine.tests import stranger_capture as capture
rows=[]
for call in calls:
 verdict=capture.verifier_verdict(call['stdout'],call['returncode'],call['expected_returncode'])
 oldaccept=call['returncode']==call['expected_returncode'] and call['stdout'].startswith('GREEN:' if call['expected_returncode']==0 else 'RED [')
 rows.append({'story':call['story'],'label':call['label'],'returncode':call['returncode'],'expected_returncode':call['expected_returncode'],'old_prefix_accepts':oldaccept,'candidate_conclusion':verdict,'stdout':call['stdout'],'stderr':call['stderr'],'mode':call['mode']})
layerresults=[]
for layer in layers:
 stdout='  diagnostic: fictional\nRED ['+layer+']: fictional refusal\nunverified: fictional\n'
 verdict=capture.verifier_verdict(stdout,1,1);layerresults.append({'layer':layer,'verdict':verdict})
assert current=={p.relative_to(R).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in R.rglob('*') if p.is_file()}
dump(A/'retained-output-audit.json',{'source':H,'original_result_identity':current['result.json'],'original_supervisor_identity':current['supervisor.json'],'original_run_id':result['run_id'],'original_error':result['error'],'original_tests_complete':result['tests_complete'],'original_evidence_complete':result['evidence_complete'],'original_ceremony_complete':result['ceremony_complete'],'original_resource_cleanup':result['resource_cleanup'],'original_text_output':result['text_output'],'original_files_unchanged':len(current),'partial_artifacts_digest_matched':len(partial),'events':len(events),'blobs':len(list((R/'capture/blobs').iterdir())),'original_controls':rows,'six_published_layer_framing_cases':layerresults,'limits':'Read-only parsing of retained outputs and six synthetic strings; no published-verifier process, original replay rerun, successful validate_child or source/result mutation.'})
print(json.dumps({'maker_manifest_verified':len(mrows),'bindings':len(bindings),'old_methods':len(oldmethods),'old_tests':len([x for x in oldmethods if x.startswith('test_')]),'new_methods':sorted(set(newmethods)-set(oldmethods)),'old_prefix_accepts':sum(r['old_prefix_accepts'] for r in rows),'candidate_recognizes':len(rows),'published_red_layers':layers,'original_files_unchanged':len(current),'partial_artifacts_digest_matched':len(partial)},indent=2))
