*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,re
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');A=Path(__file__).parent
B='ac26388c7d8173a6d0942dbbfb351a58ace913b3';H='dedb9b2348e1ca6d21e257206b641fc69df990c0';R6='643c7e7812c0cff6bead1323b431435b8241fe20';M='543f302c7a07b93ed4c2079790d105482acde332'
def g(*a):return subprocess.check_output(['git','-C',str(W),*a],text=True).strip()
x=json.loads((A/'audit.json').read_text());chain=g('rev-list','--reverse',B+'..'+H).splitlines()
assert g('rev-parse',chain[43]+'^{tree}')==g('rev-parse',R6+'^^{tree}')
assert g('diff','--name-only',M,chain[48])=='session/HANDOFF_LOG.md'
modes=[]
for r in x['component_blobs']:
 p=r['path'];s=r['last_source'];a=g('ls-tree',s,'--',p).split()[0:2];b=g('ls-tree',H,'--',p).split()[0:2];assert a==b;modes.append(dict(path=p,source=a,final=b))
ledger=g('show',H+':exchange/CAPABILITY_LEDGER.md');counts={}
for line in ledger.splitlines():
 cells=[v.strip() for v in line.strip().split('|')[1:-1]]
 if len(cells)==8 and re.match(r'^(G-|R-|M-|N-|A-|S-|P-|I-|E-|H-|F-|T-|C-|W-)',cells[0]):
  # Keep exact rows rather than assuming every defined prefix from memory.
  pass
rows=[]
for line in ledger.splitlines():
 cells=[v.strip() for v in line.strip().split('|')[1:-1]]
 if len(cells)==8 and cells[0] and cells[1] in ['GREEN','AMBER','RED','WAITS-FOUNDER','SUPERSEDED→G-J1-b2','SCOPE-PHASE-2','SCOPE-PHASE-4','SCOPE-PHASE-5']:
  rows.append(cells);counts[cells[1]]=counts.get(cells[1],0)+1
# Do not rely on this exploratory count to claim promotions; blob equality is authoritative.
refs={name:g('rev-parse',name) for name in ['codex/store-terminal-fence-door-4645','codex/stranger-cure-door-4645','codex/server-language-door-4645','codex/accessibility-matrix']}
assert refs['codex/store-terminal-fence-door-4645']=='95f6558528d88e343dffd000bc9443a0e58533f5'
assert refs['codex/accessibility-matrix']=='7eb613638f5528fc7c4924041c3501348a40de1d'
assert g('rev-parse','HEAD')==H and g('status','--porcelain=v1')==''
assert not (W/'web/node_modules').exists() and not (W/'web/node_modules').is_symlink()
result=dict(prefix44_tree=g('rev-parse',chain[43]+'^{tree}'),r6_pre_metadata_tree=g('rev-parse',R6+'^^{tree}'),m5_combination_before_store=chain[48],m5_tree_difference_only_handoff=True,modes=modes,head=H,branch=g('branch','--show-current'),status='',web_dependencies_absent=True,preserved_refs=refs,metadata_state_rows_exploratory=counts)
(A/'supplement.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='modes'},indent=2))
