*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,hashlib,json,subprocess
A=Path(__file__).parent;S=A.parents[1];W='~/.codex/worktrees/records-part14/Libration AI Platform';B='77475881def7f3594806c7e94623d0ab50b100c8';H='b0208d8bd7ca400d7a0b82512598effb931a0d4f'
def git(*a):return subprocess.check_output(['git','-C',W,*a])
def blob(h,p):return git('show',h+':'+p)
def sha(b):return hashlib.sha256(b).hexdigest()
M=S/'makers/stranger-stage2-synthetic-MAKER-4650-artifacts';manifest=json.loads((M/'manifest.json').read_bytes());receipts=[]
for r in manifest:
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256'];receipts.append(r)
commits=git('rev-list','--reverse',B+'..'+H).decode().splitlines();assert len(commits)==2 and commits[0].startswith('73717c11');I=commits[0];assert git('rev-parse',I+'^').decode().strip()==B and git('rev-parse',H+'^').decode().strip()==I
for c in commits:assert git('show','-s','--format=%an%n%ae%n%cn%n%ce',c).decode().strip()=='Codex\[an address-shaped token the person-data guard refuses, redacted]\nCodex\[an address-shaped token the person-data guard refuses, redacted]'
p='packages/spine/tests/test_stranger_ceremony.py';assert blob(I,p)==blob(H,p)+b'\n';assert ast.dump(ast.parse(blob(I,p)),include_attributes=False)==ast.dump(ast.parse(blob(H,p)),include_attributes=False)
assert git('diff','--name-only',I,H).decode().splitlines()==[p]
paths=git('diff','--name-only',B,H).decode().splitlines();assert set(paths)=={'ARCHITECTURE_MAP.md',p,'tools/STRANGER_STAGE2.md','tools/stranger_ceremony.py'}
tracked=git('ls-tree','-r','--name-only',B).decode().splitlines();changes=[]
for f in tracked:
 if blob(B,f)!=blob(H,f):changes.append(f)
assert changes==['ARCHITECTURE_MAP.md']
contract=json.loads(blob(H,'tools/stranger_sources.json'));assert blob(H,'tools/stranger_sources.json')==blob(B,'tools/stranger_sources.json');bindings=[]
for f,h in contract['files'].items():
 b=blob(H,f);assert sha(b)==h;bindings.append({'path':f,'sha256':h,'unchanged_from_base':b==blob(B,f)})
old=json.loads(blob('0ae8471493caf1601b450aa4cb9a6fc67549a374','tools/stranger_sources.json'));assert [p for p in contract['files'] if contract['files'][p]!=old['files'][p]]==['packages/spine/tests/stranger_capture.py']
(A/'source.diff').write_bytes(git('diff',B,H));(A/'numstat.txt').write_bytes(git('diff','--numstat',B,H));(A/'commit-metadata.txt').write_bytes(git('log','--format=fuller',B+'..'+H))
result={'source':H,'base':B,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'commits':commits,'all_old_tracked_paths':len(tracked),'only_old_path_changed':changes,'other_three_paths_new':True,'bindings':bindings,'intermediate_test_equals_final_plus_newline':True,'intermediate_test_AST_equal':True,'manifest_entries_verified':receipts,'paths':paths}
(A/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('bindings','manifest_entries_verified')},indent=2))
