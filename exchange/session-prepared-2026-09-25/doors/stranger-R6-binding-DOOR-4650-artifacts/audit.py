*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent combination proof derived from Git hunks, not maker edit recipes."""
import ast
from collections import Counter
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
A=Path(__file__).parent
R='643c7e7812c0cff6bead1323b431435b8241fe20'
F='543f302c7a07b93ed4c2079790d105482acde332'
P='bc9bbaae5b425e5d9da1b551bf7f08c24bb88b8b'
M='cc50e961636cac641338655e141c9eab8302ec02'
B='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def sha(x):return hashlib.sha256(x).hexdigest()
def blob(ref,path):return git('show',ref+':'+path)
assert git('rev-parse','HEAD').decode().strip()==F
assert not git('status','--porcelain')
assert git('rev-parse','codex/store-terminal-fence').decode().strip()=='95f6558528d88e343dffd000bc9443a0e58533f5'
report=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/stranger-R6-binding-MAKER-4651.md').read_bytes()
assert len(report)==8696 and sha(report)=='43d3ba060e1eb4271914a7cd100206d2f96549d1b8b3066d70191e6293f0fa01'
pairs=[('3b7b6c8e2210473439d5beb84f2127016005b101','51b61484b396b673a05ace34c2292c56a8573166'),('3a1c4021734d4eb02f7c47e78657bf5be7237631','eb9977fd56ee7aee54fd6e842a80261fe13eb7d0'),('0f714acfc320f50d2660b77162d66d196e4d62cf','c2169207f2b1ad50078da1cdd4d8e614f90401e9'),(M,P)]
patches=[]
for old,new in pairs:
 def delta(rev):
  lines=git('diff','--unified=0',rev+'^',rev,'--','.',':(exclude)ARCHITECTURE_MAP.md').splitlines(keepends=True)
  return b''.join(x for x in lines if x.startswith((b'diff --git ',b'+',b'-')))
 a,b=delta(old),delta(new);assert a==b,(old,new)
 assert old in git('show','-s','--format=%B',new).decode()
 patches.append({'original':old,'picked':new,'exact_non_map_edits_equal':True,'sha256':sha(a)})
fixtures=['packages/spine/tests/test_living_loop.py',*[f'packages/spine/tests/test_journey_{name}.py' for name in ['1_member_reports','2_operator_accepts','3_recipient_guided','4_maintainer_recovers','5_verifier_establishes']]]
restorations=[]
for path in fixtures:
 # Parse ORIGINAL ac->cc50 zero-context patch. Every insertion/replacement
 # is removed by its exact complete bytes, without a maker-provided recipe.
 lines=git('diff','--unified=0',B,M,'--',path).splitlines(keepends=True)
 hunks=[];old=[];new=[];inside=False
 for line in lines:
  if line.startswith(b'@@ '):
   if inside:hunks.append((b''.join(old),b''.join(new)))
   old=[];new=[];inside=True
  elif inside:
   assert line[:1] in (b'+',b'-'),line
   (new if line[:1]==b'+' else old).append(line[1:])
 if inside:hunks.append((b''.join(old),b''.join(new)))
 final=blob(F,path);restored=final
 for old,new in reversed(hunks):
  assert new and restored.count(new)==1,(path,new)
  restored=restored.replace(new,old,1)
 original=blob(R,path);assert restored==original,path
 def calls(data):
  return Counter(ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(data)) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and (x.func.attr.startswith('assert') or x.func.attr in ('run','get','post','put','delete','patch')))
 assert calls(final)==calls(original),path
 restorations.append({'path':path,'hunks_reversed':len(hunks),'whole_R6_restored':True,'R6_sha256':sha(original),'combined_sha256':sha(final),'assert_request_subprocess_AST_equal':True})
expected=set(git('diff','--name-only',B,M).decode().splitlines())
changed=set(git('diff','--name-only',R,F).decode().splitlines())
assert changed==expected and len(changed)==12
nonfixtures=[]
for path in sorted(changed-set(fixtures)-{'ARCHITECTURE_MAP.md','tools/stranger_sources.json'}):
 assert blob(F,path)==blob(M,path),path
 nonfixtures.append({'path':path,'byte_equal_cc50':True,'sha256':sha(blob(F,path))})
contract_path='tools/stranger_sources.json'
before=json.loads(blob(P,contract_path));after=json.loads(blob(F,contract_path))
delta={p:(before['files'][p],after['files'][p]) for p in before['files'] if before['files'][p]!=after['files'][p]}
assert set(delta)=={fixtures[0],fixtures[3]}
restored=json.loads(json.dumps(after));restored['files'].update({p:v[0] for p,v in delta.items()});assert restored==before
inventory=[]
for path,digest in after['files'].items():
 data=blob(F,path);assert data==(W/path).read_bytes() and sha(data)==digest
 assert blob(P,path)==data,path
 inventory.append({'path':path,'actual_sha256':sha(data),'old_matches':sha(data)==before['files'][path],'final_matches':True})
assert len(inventory)==14 and sum(not r['old_matches'] for r in inventory)==2
assert b'<<<<<<<' in blob('eb9977fd56ee7aee54fd6e842a80261fe13eb7d0','ARCHITECTURE_MAP.md')
assert b'<<<<<<<' not in blob(F,'ARCHITECTURE_MAP.md') and b'>>>>>>>' not in blob(F,'ARCHITECTURE_MAP.md')
summary={'base':R,'head':F,'pairs':patches,'fixtures':restorations,'nonfixtures':nonfixtures,'exact_changed_paths':sorted(changed),'all_other_R6_paths_unchanged':True,'contract_value_delta':delta,'remaining_12_hashes_and_all_other_values_equal':True,'inventory':inventory,'reviewed_base_is_preserved_historical_label':after['reviewed_base'],'intermediate_map_markers_preserved_final_absent':True,'store_branch_preserved':True}
(A/'source-audit.json').write_text(json.dumps(summary,indent=2)+'\n')
(A/'combined.diff').write_bytes(git('diff',R,F))
(A/'binding.diff').write_bytes(git('diff',P,F))
(A/'numstat.txt').write_bytes(git('diff','--numstat',R,F))
sys.path.insert(0,str(W));from tools import stranger
assert stranger.check_source()==after
outcomes=[]
with tempfile.TemporaryDirectory(prefix='stranger-binding-4650-') as tmp:
 root=Path(tmp)
 for path in after['files']:
  target=root/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(blob(F,path))
 cp=root/contract_path;cp.parent.mkdir(parents=True,exist_ok=True)
 def case(name,contract,expected):
  cp.write_text(json.dumps(contract))
  try:
   result=stranger.check_source(root);observed='ACCEPTED'
  except stranger.capture.Refused as e:observed=str(e)
  outcomes.append({'case':name,'observed':observed,'expected':expected})
  assert observed==expected,(name,observed,expected)
 journey=fixtures[3];living=fixtures[0]
 case('actual_prebinding_contract',before,'source differs from reviewed contract: '+journey)
 case('final_contract',after,'ACCEPTED')
 for path in (journey,living):
  stale=json.loads(json.dumps(after));stale['files'][path]=before['files'][path]
  case('old_hash_only:'+path,stale,'source differs from reviewed contract: '+path)
  (root/path).write_bytes(blob(F,path)+b'\n# fictional review mutation\n')
  case('changed_bytes_only:'+path,after,'source differs from reviewed contract: '+path)
  (root/path).write_bytes(blob(F,path))
 missing=json.loads(json.dumps(after));missing['files'].pop('packages/spine/tests/db_util.py')
 case('drop_unmodified_bound_file',missing,'source contract coverage changed')
 order=json.loads(json.dumps(after));order['required_ids'].reverse()
 case('reorder_unchanged_selectors',order,'source contract has another selection')
(A/'binding-probes.json').write_text(json.dumps(outcomes,indent=2)+'\n')
assert not git('status','--porcelain')
print(json.dumps({'fixture_restorations':len(restorations),'identical_picked_edits':len(patches),'changed_contract_values':list(delta),'all14_match':True,'source_clean':True,'probe_cases':outcomes},indent=2))
