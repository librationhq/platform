*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import subprocess,json,hashlib,difflib,ast,os,sys
from pathlib import Path
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');O=Path(__file__).parent;S=O.parent.parent
B='ac26388c7d8173a6d0942dbbfb351a58ace913b3';H='643c7e7812c0cff6bead1323b431435b8241fe20';R='7e3afcb876bfcc952b2ae9b8ce07183adfcb832c'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def txt(*a):return git(*a).decode()
def blob(r,p):return txt('rev-parse',r+':'+p).strip()
def content(r,p):return git('show',r+':'+p)
assert txt('rev-parse','HEAD').strip()=='f72717b4c8a455beaee9dde87a918c98c0165fab'
assert txt('status','--porcelain')==''
inv=json.loads((S/'local-integration-inventory-r6.json').read_text());old=json.loads((S/'local-integration-inventory-r5.json').read_text())
assert inv['base']==old['base']==B
assert inv['units'][:len(old['units'])]==old['units']
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))
commits=txt('rev-list','--reverse',B+'..'+H).splitlines();assert len(commits)==len(picks)+1
assert txt('merge-base',B,H).strip()==B
per=[];last={};maps=[]
def changes(c):return txt('diff-tree','--no-commit-id','--name-only','-r',c).splitlines()
def hunk(c,p):
 lines=git('diff','--no-ext-diff','--no-textconv','--unified=0',c+'^',c,'--',p).splitlines(keepends=True)
 return b''.join(x for x in lines if x[:1] in [b'+',b'-'] and not x.startswith((b'+++',b'---')))
for src,dst in zip(picks,commits):
 body=txt('show','-s','--format=%B',dst);assert body.count('(cherry picked from commit '+src+')')==1
 assert changes(src)==changes(dst),(src,dst,changes(src),changes(dst))
 assert len(txt('rev-list','--parents','-n','1',dst).split())==2
 records=[]
 for p in changes(src):
  a=hunk(src,p);b=hunk(dst,p);same=a==b
  if p!='ARCHITECTURE_MAP.md':assert same,(src,dst,p)
  elif not same:maps.append({'source':src,'picked':dst,'path':p})
  records.append({'path':p,'ordered_added_removed_bytes_equal':same,'hunk_lines':len(a.splitlines()),'source_hunk_sha256':hashlib.sha256(a).hexdigest(),'picked_hunk_sha256':hashlib.sha256(b).hexdigest()});last[p]=src
 per.append({'source':src,'picked':dst,'paths':records})
assert commits[-1]==H
finalpaths=changes(H);assert finalpaths==['session/HANDOFF_LOG.md'],finalpaths
finaldelta=git('diff',H+'^',H,'--','session/HANDOFF_LOG.md');(O/'handoff.diff').write_bytes(finaldelta)
blobs=[]
for p,s in sorted(last.items()):
 a=blob(s,p);b=blob(H,p);blobs.append({'path':p,'last_source':s,'source_blob':a,'combined_blob':b,'identical':a==b})
ordinary=[x for x in blobs if x['path']!='ARCHITECTURE_MAP.md'];assert [x['path'] for x in ordinary if not x['identical']]==['packages/spine/api/app.py']
changed=txt('diff','--name-only',B,H).splitlines();assert set(changed)==set(last)|{'session/HANDOFF_LOG.md'}
rdelta=txt('diff','--name-only',R,H).splitlines();(O/'r5-r6.diff').write_bytes(git('diff',R,H))
newpaths=set()
for u in inv['units'][len(old['units']):]:
 for c in u['picks']:newpaths.update(changes(c))
assert set(rdelta)==newpaths|{'session/HANDOFF_LOG.md'},(rdelta,newpaths)
oldchanged=txt('diff','--name-only',B,R).splitlines();preserved=[]
for p in oldchanged:
 if p in newpaths or p=='session/HANDOFF_LOG.md':continue
 assert blob(R,p)==blob(H,p),p
 preserved.append(p)
metadata={p:blob(H,p) for p in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']}
for p,b in metadata.items():assert blob(B,p)==b
# Every other path not in the permitted changed set remains the original tree object.
for p in changed:assert not any(t in p for t in ['DOSSIER','/sheets/','/.env','crucible/ANSWERS','exchange/founder-lane','exchange/sealed-lane'])
original=(S/'cut-unit-codex.sh').read_text();derivative=(S/'cut-local-integration-r6.sh').read_text();delta=''.join(difflib.unified_diff(original.splitlines(True),derivative.splitlines(True),fromfile='cut-unit-codex.sh',tofile='cut-local-integration-r6.sh'));(O/'cutter.diff').write_text(delta)
expected=original.replace('[ "$(gh pr list --repo librationhq/platform --state open --json number --jq length)" = 0 ] || { echo "REFUSED: another landing is open"; exit 2; }\n','').replace('git -C "$MAIN" fetch -q origin\n','').replace('set -eo pipefail\n','set -eo pipefail\n# Local-only derivative: no remote query/fetch. All picked-source verification retained.\n[ "$NOPUSH" = 1 ] || { echo "REFUSED: local-only cutter requires NOPUSH=1"; exit 2; }\n')
assert expected==derivative
# Independent combined app preservation: r5 plus exactly the HTML changes.
a=content(R,'packages/spine/api/app.py');b=content(H,'packages/spine/api/app.py')
assert a.count(b'<!doctype html><meta charset=utf-8>')==2
assert a.count(b'</body>')==2
assert a.replace(b'<!doctype html><meta charset=utf-8>',b'<!doctype html><html lang=en><meta charset=utf-8>').replace(b'</body>',b'</body></html>')==b
ast.parse(b)
# Writer files equal exact final reviewed source, no new interaction edit.
writerfiles=['packages/spine/notify/'+p+'.py' for p in ['compose','draft','lifecycle','locking','reassess']]
for p in writerfiles:
 assert content(H,p)==content('4189f0503a713be01b0b48aacf3edc07e03606cc',p)==content('dc2c34fe22d807a50fc1367cbfa1d1ba46203f83',p)
 ast.parse(content(H,p))
for p in ['packages/spine/tests/test_lifecycle.py','packages/spine/tests/test_writer_order.py']:assert content(H,p)==content('4189f0503a713be01b0b48aacf3edc07e03606cc',p);ast.parse(content(H,p))
# Existing fixture body equality against ac, without importing or executing it.
p='packages/spine/tests/test_lifecycle.py';oldsrc=content(B,p).decode();newsrc=content(H,p).decode();ot=ast.parse(oldsrc);nt=ast.parse(newsrc)
oc=next(n for n in ot.body if isinstance(n,ast.ClassDef) and n.name=='Lifecycle');nc=next(n for n in nt.body if isinstance(n,ast.ClassDef) and n.name=='Lifecycle');om={n.name:n for n in oc.body if isinstance(n,ast.FunctionDef)};nm={n.name:n for n in nc.body if isinstance(n,ast.FunctionDef)}
assert om.keys()==nm.keys()
kept=[]
for name,node in om.items():
 if name=='setUpClass':continue
 assert ast.get_source_segment(oldsrc,node)==ast.get_source_segment(newsrc,nm[name]),name;kept.append(name)
helper=next(n for n in nt.body if isinstance(n,ast.FunctionDef) and n.name=='initialize_lifecycle')
assert [ast.dump(n,include_attributes=False) for n in om['setUpClass'].body[1:]]==[ast.dump(n,include_attributes=False) for n in helper.body]
# Map generator is unchanged. Materialize only its allowed immutable input scope in scratch,
# never a checkout/worktree; execute original generator against those bytes.
assert blob(B,'tools/archmap.py')==blob(H,'tools/archmap.py')==blob(R,'tools/archmap.py')
snapshot=O/'map-input';snapshot.mkdir()
paths=txt('ls-tree','-r','--name-only',H,'--','packages/spine','db/migrations','tools/archmap.py','ARCHITECTURE_MAP.md').splitlines()
selected=[p for p in paths if p.endswith('.py') or (p.startswith('db/migrations/') and p.endswith('.sql')) or p=='ARCHITECTURE_MAP.md']
assert not any(any(v in p for v in ['DOSSIER','.env','sheets/','ANSWERS']) for p in selected)
for p in selected:
 q=snapshot/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(content(H,p))
r=subprocess.run([sys.executable,str(snapshot/'tools/archmap.py'),'--check'],cwd=snapshot,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),capture_output=True,text=True)
(O/'map.log').write_text(r.stdout+r.stderr);assert r.returncode==0,(r.returncode,r.stdout,r.stderr)
res={'base':B,'head':H,'r5':R,'units':len(inv['units']),'unique_picks':len(picks),'commits':len(commits),'changed_paths':changed,'ordinary_paths':len(ordinary),'identical_last_source_blobs':sum(x['identical'] for x in ordinary),'map_pick_hunk_differences':maps,'per_pick':per,'final_blobs':blobs,'r5_r6_paths':rdelta,'r5_preserved_other_paths':preserved,'metadata':metadata,'writer_files':writerfiles,'lifecycle_preserved_methods':kept,'lifecycle_helper_statement_ast_equal':True,'combined_app_equals_r5_plus_language':True,'cutter_exact_allowed_difference':True,'map_check_exit':r.returncode,'map_input_files':len(selected),'map_generator_blob':blob(H,'tools/archmap.py'),'map_blob':blob(H,'ARCHITECTURE_MAP.md')}
(O/'audit.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({k:v for k,v in res.items() if k not in ['per_pick','final_blobs','lifecycle_preserved_methods','r5_preserved_other_paths']},indent=2))
assert txt('status','--porcelain')==''
assert txt('rev-parse','HEAD').strip()=='f72717b4c8a455beaee9dde87a918c98c0165fab'
print('W3 untouched: clean f72717b4')
