*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,json,hashlib,subprocess,sys
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;R='643c7e7812c0cff6bead1323b431435b8241fe20';M='cc50e961636cac641338655e141c9eab8302ec02';A='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def sha(b):return hashlib.sha256(b).hexdigest()
pairs=list(zip(['3b7b6c8e2210473439d5beb84f2127016005b101','3a1c4021734d4eb02f7c47e78657bf5be7237631','0f714acfc320f50d2660b77162d66d196e4d62cf',M],['51b61484b396b673a05ace34c2292c56a8573166','eb9977fd56ee7aee54fd6e842a80261fe13eb7d0','c2169207f2b1ad50078da1cdd4d8e614f90401e9','bc9bbaae5b425e5d9da1b551bf7f08c24bb88b8b']))
patches=[]
for original,picked in pairs:
 def edits(commit):
  diff=git('diff','--unified=0',commit+'^',commit,'--','.',':(exclude)ARCHITECTURE_MAP.md').decode()
  return '\n'.join(line for line in diff.splitlines() if line.startswith(('diff --git ','--- ','+++ ','+','-')))+'\n'
 a,b=edits(original),edits(picked);assert a==b,(original,picked)
 assert '(cherry picked from commit '+original+')' in git('show','-s','--format=%B',picked).decode()
 patches.append({'original':original,'picked':picked,'non_map_added_deleted_lines_identical':True,'canonical_hunk_sha256':sha(a.encode()),'numstat_original':git('diff','--numstat',original+'^',original).decode(),'numstat_picked':git('diff','--numstat',picked+'^',picked).decode()})
 (E/('pick-'+original[:8]+'.diff')).write_bytes(git('diff',picked+'^',picked))
fixture_rows=[]
changes=json.loads((E.parent/'stranger-stage1-artifacts/plumbing-edits.json').read_text())
for c in changes:
 n=c['path'];r=git('show',R+':'+n);combined=(W/n).read_bytes();restored=combined.decode()
 for old,new in reversed(c['edits']):assert restored.count(new)==1,(n,new);restored=restored.replace(new,old)
 assert restored.encode()==r,n
 def inventory(src):
  nodes=ast.walk(ast.parse(src));return sorted(ast.dump(n,include_attributes=False) for n in nodes if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Attribute) and (n.func.attr.startswith('assert') or n.func.attr in ('run','get','post','put','delete','patch'))) ))
 assert inventory(r)==inventory(combined),n
 fixture_rows.append({'path':n,'R6_sha256':sha(r),'combined_sha256':sha(combined),'removing_original_plumbing_restores_full_R6_bytes':True,'selected_call_ASTs_identical':True})
expected=set(git('diff','--name-only',A,M).decode().splitlines());changed=set(git('diff','--name-only',R,'--').decode().splitlines());assert changed==expected,(changed,expected)
nonfixture=[]
for n in sorted(expected-{'ARCHITECTURE_MAP.md','tools/stranger_sources.json'}-{c['path'] for c in changes}):
 b=(W/n).read_bytes();assert b==git('show',M+':'+n),n;nonfixture.append({'path':n,'sha256':sha(b),'byte_identical_to_cc50':True})
before=json.loads((E/'prebinding-stranger_sources.json').read_bytes());after=json.loads((W/'tools/stranger_sources.json').read_bytes());delta=[n for n in before['files'] if before['files'][n]!=after['files'][n]];assert delta==['packages/spine/tests/test_journey_3_recipient_guided.py','packages/spine/tests/test_living_loop.py'];test=after.copy();test['files']=dict(after['files']);test['files'].update({n:before['files'][n] for n in delta});assert test==before
sys.path.insert(0,str(W));from tools import stranger
assert stranger.check_source()==after
refs=dict(line.split() for line in git('for-each-ref','--format=%(refname) %(objectname)','refs/heads').decode().splitlines());oldrefs=dict(line.split() for line in (E/'original-refs.txt').read_text().splitlines())
for n,h in oldrefs.items():assert refs[n]==h,(n,h,refs[n])
rows={'R6':R,'M5':M,'pairs':patches,'fixtures':fixture_rows,'non_fixture_M5_files':nonfixture,'all_combined_changes_are_original_M5_paths':True,'all_other_R6_files_identical':True,'contract_changed_keys':delta,'all_14_hashes_match':True,'original_refs_preserved':True,'paths':sorted(changed)}
(E/'source-audit.json').write_text(json.dumps(rows,indent=2)+'\n')
(E/'combined.diff').write_bytes(git('diff',R,'--'));(E/'combined-numstat.txt').write_bytes(git('diff','--numstat',R,'--'));(E/'binding.diff').write_bytes(git('diff','--'))
print(json.dumps(rows,indent=2))
