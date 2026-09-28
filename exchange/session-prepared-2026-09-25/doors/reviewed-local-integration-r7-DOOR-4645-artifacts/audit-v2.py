*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,re,ast,time
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=Path(__file__).parent
B='ac26388c7d8173a6d0942dbbfb351a58ace913b3';R6='643c7e7812c0cff6bead1323b431435b8241fe20';H='dedb9b2348e1ca6d21e257206b641fc69df990c0';M='543f302c7a07b93ed4c2079790d105482acde332';T='95f6558528d88e343dffd000bc9443a0e58533f5';CC='cc50e961636cac641338655e141c9eab8302ec02'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def text(*args):return git(*args).decode().strip()
def blob(c,p):return git('show',c+':'+p)
def oid(c,p):return text('rev-parse',c+':'+p)
def paths(a,b):return text('diff','--name-only',a,b).splitlines()
def hunk(c,p):return b''.join(x for x in git('diff','--no-ext-diff','--no-textconv','--unified=0',c+'^',c,'--',p).splitlines(keepends=True) if x[:1] in [b'+',b'-'] and not x.startswith((b'+++',b'---')))
def sha(b):return hashlib.sha256(b).hexdigest()
start=time.monotonic();out={}
assert text('rev-parse','HEAD')==H and not text('status','--porcelain=v1')
inv=json.loads((S/'local-integration-inventory-r7.json').read_bytes());old=json.loads((S/'local-integration-inventory-r6.json').read_bytes())
assert inv['base']==B and inv['units'][:17]==old['units']
picks=[p for u in inv['units'] for p in u['picks']]
assert len(inv['units'])==19 and len(picks)==len(set(picks))==51
chain=text('rev-list','--reverse',B+'..'+H).splitlines();assert len(chain)==52
assert text('merge-base',B,H)==B
rows=[];last={};mapdif=[]
for source,actual in zip(picks,chain[:-1]):
 assert len(text('rev-list','--parents','-n','1',source).split())==2
 assert len(text('rev-list','--parents','-n','1',actual).split())==2
 refs=re.findall(r'^\(cherry picked from commit ([0-9a-f]{40})\)$',git('show','-s','--format=%B',actual).decode(),re.M)
 assert refs==[source],(actual,refs)
 pp=paths(source+'^',source); ap=paths(actual+'^',actual)
 assert [p for p in pp if p!='ARCHITECTURE_MAP.md']==[p for p in ap if p!='ARCHITECTURE_MAP.md'],(source,actual,pp,ap)
 if pp!=ap:
  out.setdefault('map_path_exceptions',[]).append(dict(source=source,picked=actual,source_paths=pp,picked_paths=ap))
 rr=[]
 for p in pp:
  x,y=hunk(source,p),hunk(actual,p);same=x==y
  if p!='ARCHITECTURE_MAP.md':assert same,(source,actual,p)
  elif not same:mapdif.append([source,actual])
  rr.append(dict(path=p,equal=same,source_sha256=sha(x),picked_sha256=sha(y),lines=len(x.splitlines())))
  last[p]=source
 rows.append(dict(source=source,picked=actual,paths=rr))
assert chain[-1]==H and paths(H+'^',H)==['session/HANDOFF_LOG.md']
assert set(paths(B,H))==set(last)|{'session/HANDOFF_LOG.md'}
out['units']=inv['units'];out['commits']=rows;out['map_diff_exceptions']=mapdif
out['component_blobs']=[dict(path=p,last_source=s,source_blob=oid(s,p),final_blob=oid(H,p),equal=oid(s,p)==oid(H,p)) for p,s in sorted(last.items()) if p!='ARCHITECTURE_MAP.md']
assert len(out['component_blobs'])==57
unequal=[x['path'] for x in out['component_blobs'] if not x['equal']]
assert unequal==['packages/spine/api/app.py','packages/spine/api/console_api.py','packages/spine/tests/test_journey_3_recipient_guided.py','packages/spine/tests/test_living_loop.py']
newpaths=set(paths(R6,M))|set(paths('4189f0503a713be01b0b48aacf3edc07e03606cc',T))|{'session/HANDOFF_LOG.md'}
assert set(paths(R6,H))==newpaths
out['r6_r7_paths']=paths(R6,H)
(A/'r6-r7.diff').write_bytes(git('diff',R6,H))
(A/'combined-console-api.diff').write_bytes(git('diff',T,H,'--','packages/spine/api/console_api.py'))
assert blob(H,'packages/spine/api/app.py')==blob(R6,'packages/spine/api/app.py')
for p in paths(R6,M):
 if p!='ARCHITECTURE_MAP.md':assert blob(H,p)==blob(M,p),p
for p in paths('4189f0503a713be01b0b48aacf3edc07e03606cc',T):
 if p not in ['ARCHITECTURE_MAP.md','packages/spine/api/console_api.py']:assert blob(H,p)==blob(T,p),p
# Entire API is the R6 file with only exact final _conn from independently reviewed T.
p='packages/spine/api/console_api.py'
def span(data,name):
 lines=data.splitlines(keepends=True);node=next(n for n in ast.parse(data).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
 start=min([node.lineno]+[d.lineno for d in node.decorator_list])-1
 return b''.join(lines[:start]),b''.join(lines[start:node.end_lineno]),b''.join(lines[node.end_lineno:])
a,b,c=span(blob(R6,p),'_conn');ta,tb,tc=span(blob(T,p),'_conn');assert a+tb+c==blob(H,p)
out['api_composition']='Full R6 API with only exact final T _conn including decorator';out['app_equal_r6']=True
# Reverse complete zero-context original capture hunks from each full R7 fixture.
fixtures=[p for p in paths(B,CC) if p.startswith('packages/spine/tests/test_journey_') or p=='packages/spine/tests/test_living_loop.py']
assert len(fixtures)==6
reversals=[]
for p in fixtures:
 data=blob(H,p);patch=git('diff','--unified=0',B,CC,'--',p);blocks=[];oldlines=[];newlines=[];active=False
 for line in patch.splitlines(keepends=True):
  if line.startswith(b'@@'):
   if active:blocks.append((b''.join(oldlines),b''.join(newlines)))
   active=True;oldlines=[];newlines=[]
  elif active and line.startswith(b'-'):oldlines.append(line[1:])
  elif active and line.startswith(b'+'):newlines.append(line[1:])
 if active:blocks.append((b''.join(oldlines),b''.join(newlines)))
 for before,after in reversed(blocks):
  assert after and data.count(after)==1,(p,after[:70],data.count(after))
  data=data.replace(after,before,1)
 assert data==blob(R6,p),p
 reversals.append(dict(path=p,hunks=len(blocks),restored_sha256=sha(data),r6_sha256=sha(blob(R6,p))))
out['full_fixture_reversals']=reversals
contract=json.loads(blob(H,'tools/stranger_sources.json'));previous=json.loads(blob(CC,'tools/stranger_sources.json'))
assert len(contract['files'])==14
out['source_bindings']=[dict(path=p,expected=d,actual=sha(blob(H,p))) for p,d in contract['files'].items()]
assert all(x['expected']==x['actual'] for x in out['source_bindings'])
changed=[p for p in contract['files'] if contract['files'][p]!=previous['files'][p]]
assert changed==['packages/spine/tests/test_journey_3_recipient_guided.py','packages/spine/tests/test_living_loop.py']
for p in changed:previous['files'][p]=contract['files'][p]
assert previous==contract
out['required_ids']=contract['required_ids'];out['changed_binding_values']=changed
migrations=text('ls-tree','-r','--name-only',R6,'--','db/migrations').splitlines();assert len(migrations)==125
out['old_migrations']=[dict(path=p,blob=oid(H,p),equal=blob(H,p)==blob(R6,p)) for p in migrations];assert all(x['equal'] for x in out['old_migrations'])
for p in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']:
 assert blob(B,p)==blob(H,p)
out['metadata_blobs']={p:oid(H,p) for p in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']}
basehandoff=blob(B,'session/HANDOFF_LOG.md');finalhandoff=blob(H,'session/HANDOFF_LOG.md');assert finalhandoff.startswith(basehandoff)
out['handoff_append']=finalhandoff[len(basehandoff):].decode();assert len(finalhandoff[len(basehandoff):].splitlines())==2
# Every previously present source guard path is byte-identical to R6. Names only enumerate limited intended directories.
guards=text('ls-tree','-r','--name-only',R6,'--','evals','scripts','.github/workflows','verifier').splitlines()
guards += ['tools/archmap.py','packages/spine/tests/test_suite_integrity.py','packages/spine/tests/test_tenancy_guard.py','packages/spine/tests/test_tenant_coherence.py','packages/spine/tests/test_readability_floor.py','packages/spine/tests/test_door_files.py','packages/spine/tests/test_capability_ledger.py']
out['guard_conservation']=[dict(path=p,blob=oid(H,p),equal=blob(R6,p)==blob(H,p)) for p in guards];assert all(x['equal'] for x in out['guard_conservation'])
out['matrix_composition_only']=oid(H,'design/ACCESSIBILITY_MATRIX.md')==oid('7eb613638f5528fc7c4924041c3501348a40de1d','design/ACCESSIBILITY_MATRIX.md');assert out['matrix_composition_only']
assert (S/'cut-local-integration-r7.sh').read_bytes()==(S/'cut-local-integration-r6.sh').read_bytes()
out['cutter_equal_r6']=True
out['pin_line']=[l for l in blob(H,'3_Engineering.md').decode().splitlines() if 'CARD_SHA256 =' in l];out['vision_sha256']=sha(blob(H,'1_Vision.md'));assert out['vision_sha256']=='512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21'
inputs=['local-integration-inventory-r7.json','local-integration-inventory-r6.json','prepare-reviewed-integration-r7.py','cut-local-integration-r7.sh','reviewed-local-integration-r7-cut.log','blobs-reviewed-local-integration-r7.txt','check-landing-reviewed-local-integration-r7.txt','doors/reviewed-integration-r6-BOUNDARY-4645.md','doors/stranger-R6-binding-DOOR-4650.md','doors/stranger-R6-binding-BYPASS-HAND.md','makers/stranger-R6-binding-MAKER-4651.md','doors/store-terminal-fence-DOOR-4645.md','doors/store-terminal-BYPASS-HAND.md','makers/store-terminal-fence-MAKER-4650.md']
(A/'input-hashes.json').write_text(json.dumps([dict(path=str(S/p),bytes=len((S/p).read_bytes()),sha256=sha((S/p).read_bytes())) for p in inputs],indent=2)+'\n')
out['seconds']=time.monotonic()-start
(A/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(commits=len(chain),picks=len(picks),units=len(inv['units']),paths=len(paths(B,H)),nonmap_hunk_pairs=sum(len([p for p in r['paths'] if p['path']!='ARCHITECTURE_MAP.md']) for r in rows),ordinary_blobs=len(out['component_blobs']),identical_blobs=57-len(unequal),combined=unequal,map_diff_exceptions=len(mapdif),r6_r7_paths=len(newpaths),fixture_reversals=len(reversals),source_bindings=len(contract['files']),old_migrations=len(migrations),guards=len(guards),seconds=out['seconds'],pin_line=out['pin_line'],vision_sha256=out['vision_sha256']),indent=2))
