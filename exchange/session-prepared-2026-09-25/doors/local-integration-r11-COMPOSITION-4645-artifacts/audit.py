*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,ast,collections,datetime
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent;W=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
B='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';H='b7f67b8a6a5f91b23826306ae8e1ca43da71e095';O='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],timeout=60)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def tree(r):return {x.split(b'\t',1)[1].decode():x.split()[2].decode() for x in git('ls-tree','-rz',r).split(b'\0') if x}
def blob(r,p):return git('show',r+':'+p)
def names(r):return git('diff-tree','--no-commit-id','--name-only','-r',r).decode().splitlines()
assert git('rev-parse','HEAD').decode().strip()==H;assert not git('status','--porcelain=v1');git('merge-base','--is-ancestor',B,H);git('merge-base','--is-ancestor',O,B)
i=json.loads((S/'local-integration-inventory-r11.json').read_text());old=json.loads((S/'local-integration-inventory-r10.json').read_text());assert i['units'][:len(old['units'])]==old['units'];picks=[p for u in i['units'] for p in u['picks']];assert len(set(picks))==len(picks)
res={'head':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'base':B,'recorded_origin':O,'units':len(i['units']),'prior_units_preserved':len(old['units']),'source_picks':len(picks),'prior_source_picks':sum(len(u['picks']) for u in old['units']),'ancestor_commits_over_origin':int(git('rev-list','--count',O+'..'+H)),'commits_over_R10':int(git('rev-list','--count',B+'..'+H))}
for p in picks:git('cat-file','-e',p+'^{commit}')
proof=json.loads((S/'local-integration-r11-ancestry-proof.json').read_text());res['nonmap_proofs']=[];selected=[]
for e in proof['nonmap_whole_diff_and_end_blob_proofs']:
 s,c,p=e['source'],e['picked'],e['path'];sn=[x for x in names(s) if x!='ARCHITECTURE_MAP.md'];cn=[x for x in names(c) if x!='ARCHITECTURE_MAP.md'];assert sn==cn==[p]
 d=git('diff',s+'^',s,'--',p);assert d==git('diff',c+'^',c,'--',p);assert sha(d)==e['patch_sha256'];assert blob(s,p)==blob(c,p);assert git('rev-parse',c+':'+p).decode().strip()==e['end_blob'];git('merge-base','--is-ancestor',c,H)
 res['nonmap_proofs'].append({**e,'entire_patch_and_blob_equal':True});selected.append(c)
assert len(selected)==9 and [e['source'] for e in proof['nonmap_whole_diff_and_end_blob_proofs']]==[p for u in i['units'][-3:] for p in u['picks']]
chain=git('rev-list','--reverse',B+'..'+H).decode().splitlines();extras=[c for c in chain if c not in selected];assert len(extras)==2 and all(names(c)==['ARCHITECTURE_MAP.md'] for c in extras);res['map_only_commits']=extras
for unit in i['units'][-3:]:
 for p in {p for c in unit['picks'] for p in names(c) if p!='ARCHITECTURE_MAP.md'}:
  if p=='packages/spine/notify/reassess.py' and unit['source_tip']!=i['units'][-1]['source_tip']:continue
  assert blob(H,p)==blob(unit['source_tip'],p)
base,final=tree(B),tree(H);changed=[p for p in base if final.get(p)!=base[p]];added=sorted(set(final)-set(base));assert changed==['ARCHITECTURE_MAP.md','packages/spine/notify/reassess.py'];assert added==['packages/spine/notify/audience_delta.py','packages/spine/tests/test_audience_delta.py','packages/spine/tests/test_reassess_identity.py','packages/spine/tests/test_reassess_rides_order.py']
res['conservation']={'base_paths':len(base),'final_paths':len(final),'unchanged_old_paths':sum(final.get(p)==v for p,v in base.items()),'changed':changed,'added':added,'deleted':sorted(set(base)-set(final))}
for label,prefix in [('old_tests','packages/spine/tests/'),('migrations','db/migrations/')]:
 ps=[p for p in base if p.startswith(prefix)];assert all(base[p]==final[p] for p in ps);res['conservation'][label]=len(ps)
bind=json.loads(blob(H,'tools/stranger_sources.json'))['files'];assert all(base[p]==final[p] and sha(blob(H,p))==h for p,h in bind.items());res['conservation']['stranger_bindings']=len(bind)
res['final_files']=[{'path':p,'blob':final[p],'bytes':len(blob(H,p)),'sha256':sha(blob(H,p))} for p in changed+added]
mapdiff=git('diff',B,H,'--','ARCHITECTURE_MAP.md').decode();removed=[l[1:] for l in mapdiff.splitlines() if l.startswith('-') and not l.startswith('---')];assert len(removed)==2 and all(x.startswith('**') for x in removed);res['map_old_entries_conserved']=True
res['stale_maps']=[]
for label,c in [('identity','425c4dd3aaee1ba058d192986161f09663d2da60'),('rides','ec8c20963cc0f67e279aaeccda6ae145878d4c9c')]:
 data=(S/('local-integration-r11-'+label)/'map-before-regeneration.md').read_bytes();assert data==blob(c,'ARCHITECTURE_MAP.md')
 files=[p for p in tree(c) if p.startswith('packages/spine/tests/') and p.count('/')==3 and p.endswith('.py')];line=next(l for l in data.decode().splitlines() if l.startswith('**') and 'files**' in l);actual=(len(files),sum(Path(p).name.startswith('test') for p in files));assert str(actual[0]) not in line.split('files')[0]
 res['stale_maps'].append({'unit':label,'commit':c,'recorded_line':line,'actual_direct_python_files':actual[0],'actual_test_glob_files':actual[1],'saved_bytes_equal_git':True})
# Source seam: normalize only the exact moved statements, not arbitrary AST differences.
prior=ast.parse(blob('425afb52904cb20c3d80e78440d21ded4b5e44f3','packages/spine/notify/reassess.py'));current=ast.parse(blob(H,'packages/spine/notify/reassess.py'))
fn=lambda t:next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='reassess_notice')
f0,f1=fn(prior),fn(current);outer=f1.body[-2];inner=outer.body[0];moved=inner.body[:2];branch=inner.body[2];assert isinstance(moved[0],ast.Try) and isinstance(moved[1],ast.If) and isinstance(branch,ast.If);inner.body=inner.body[2:];branch.body=moved+branch.body
assert ast.dump(f0,include_attributes=False)==ast.dump(f1,include_attributes=False)
for name in ['_approved_people','_candidate_people']:
 get=lambda t:next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name==name)
 assert ast.dump(get(prior),include_attributes=False)==ast.dump(get(current),include_attributes=False)
res['PR66_function_AST_equal_after_reversing_exact_lock_move']=True
res['input_receipts']=[]
expected={'audience-diagnostic-cure-RECHECK-4645.md':'461c609120da192ced824b7ba1d4afd459ddb9a5c7d60989bea8d72f4dd9d4bf','approved-reassess-identity-source-DOOR-4645.md':'ebaf52a9f233d5d34827d08640248e4a45d8d96f3632fe8f2365ea0a5488f795','reassess-rides-order-source-DOOR-4651.md':'3cf345421c5f0538c22eb1bb08a3fdd56afb263a433baf8fc69281dc37252192'}
for n,h in expected.items():e=ident(S/'doors'/n);assert e['sha256']==h;res['input_receipts'].append(e)
manifest=S/'doors/reassess-rides-order-source-DOOR-4651.manifest.json';ms=json.loads(manifest.read_text());assert all(ident(Path(e['path']))==e for e in ms['artifacts']);res['PR67_manifest_verified']={**ident(manifest),'entries':len(ms['artifacts'])}
for p in [S/'local-integration-inventory-r10.json',S/'local-integration-inventory-r11.json',S/'local-integration-r11-ancestry-proof.json',S/'doors/local-integration-r10-COMPOSITION-4645.md']+[p for lab in ['diagnostic','identity','rides'] for p in sorted((S/('local-integration-r11-'+lab)).iterdir()) if p.is_file()]:res['input_receipts'].append(ident(p))
res['numstat']=git('diff','--numstat',B,H).decode();res['final_status']=git('status','--porcelain=v1').decode();res['at']=datetime.datetime.now(datetime.timezone.utc).isoformat();(A/'source-audit.json').write_text(json.dumps(res,indent=2)+'\n');(A/'combined.diff').write_bytes(git('diff',B,H));print(json.dumps({k:v for k,v in res.items() if k not in ['input_receipts','nonmap_proofs']},indent=2))
