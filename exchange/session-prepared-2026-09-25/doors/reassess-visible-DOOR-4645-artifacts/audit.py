*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,datetime,ast
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent;W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');B='b7f67b8a6a5f91b23826306ae8e1ca43da71e095';T='d6538121f89d593065c8cbc95b343cb1233d706f';H='ee39139f7518002d002ef31a820c6a086024d850'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],timeout=60)
def tree(r):return {x.split(b'\t',1)[1].decode():x.split()[2].decode() for x in git('ls-tree','-rz',r).split(b'\0') if x}
def blob(r,p):return git('show',r+':'+p)
def ident(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
b,t,f=tree(B),tree(T),tree(H);changed=[p for p in b if b[p]!=f.get(p)];assert changed==['ARCHITECTURE_MAP.md','packages/spine/notify/reassess.py'];test='packages/spine/tests/test_reassess_identity_visible.py';assert set(f)-set(b)=={test};assert not set(b)-set(f);assert all(t[p]==b[p] for p in b) and set(t)-set(b)=={test};assert t[test]==f[test]
assert git('rev-parse',H+'^').decode().strip()==T and git('rev-parse',T+'^').decode().strip()==B
prod='packages/spine/notify/reassess.py';old=blob(B,prod);new=blob(H,prod);undo=new.replace(b'from packages.spine.reasons import has_visible_character\n',b'').replace(b'not has_visible_character(member)',b'not member.strip()');assert undo==old
res={'head':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'base':B,'witness_commit':T,'witness_tree':git('rev-parse',T+'^{tree}').decode().strip(),'numstat':git('diff','--numstat',B,H).decode(),'commits':[git('show','-s','--format=fuller',c).decode() for c in [T,H]],'only_product_change_one_import_two_predicates':True,'witness_unchanged_through_cure':True,'base_paths':len(b),'final_paths':len(f),'unchanged_incumbents':sum(f.get(p)==v for p,v in b.items()),'changed':changed,'added':[test]}
for label,prefix in [('old_tests','packages/spine/tests/'),('migrations','db/migrations/')]:
 paths=[p for p in b if p.startswith(prefix)];assert all(b[p]==f[p] for p in paths);res[label]=len(paths)
binds=json.loads(blob(H,'tools/stranger_sources.json'))['files'];assert all(b[p]==f[p] and hashlib.sha256(blob(H,p)).hexdigest()==v for p,v in binds.items());res['unchanged_actual_bindings']=len(binds)
res['source_identities']=[{'path':p,'blob':f[p],'sha256':hashlib.sha256(blob(H,p)).hexdigest(),'bytes':len(blob(H,p))} for p in changed+[test,'packages/spine/reasons.py','packages/spine/tests/test_reason_visible.py']]
res['inputs']=[ident(p) for p in sorted((S/'reassess-visible-root').iterdir()) if p.is_file()]+[ident(S/'makers/reassess-visible-MAKER-root.md'),ident(S/'briefs/reassess-visible-DOOR-4645.md')]+[ident(p) for p in sorted(S.glob('reviewed-local-integration-r11-*')) if p.is_file()]
res['original_R11_log_boundary']='Oracle saved full run_evals output includes diagnostic shard tail, not full per-test transcript. Original closure files hashed for custody; no new closure probe or universal closure audit.'
# Check new class and selected incumbent class structure before broad module discovery.
for p,classes in [(test,['ReassessIdentityVisible']),('packages/spine/tests/test_reassess_identity.py',['IdentityEvidenceBoundary']),('packages/spine/tests/test_reason_visible.py',['Predicate','NoGateMayGoBackToStrip'])]:
 module=ast.parse(blob(H,p));found=[n for n in module.body if isinstance(n,ast.ClassDef) and n.name in classes];assert len(found)==len(classes)
 for c in found:assert not any(isinstance(n,ast.FunctionDef) and n.name in ['setUpClass','setUp'] for n in c.body)
res['final_state']={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':git('rev-parse','HEAD').decode().strip(),'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'branch':git('branch','--show-current').decode().strip(),'status':git('status','--porcelain=v1').decode()};assert res['final_state']['head']==H and not res['final_state']['status'];(A/'source-audit.json').write_text(json.dumps(res,indent=2)+'\n');(A/'combined.diff').write_bytes(git('diff',B,H));print(json.dumps({k:v for k,v in res.items() if k not in ['inputs','commits']},indent=2))
