*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,ast
A=Path(__file__).parent; S=A.parents[1]; W=Path('~/.codex/worktrees/records-part14/Libration AI Platform'); M=S/'makers/stranger-stage2-CURE-4650-artifacts'
base='b0208d8bd7ca400d7a0b82512598effb931a0d4f'; head='b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def show(r,p):return git('show',r+':'+p)
def tree(r):return dict((l.split('\t',1)[1],l.split('\t',1)[0]) for l in git('ls-tree','-r',r).decode().splitlines())
old,new=tree(base),tree(head); changed=sorted(p for p in old if old[p]!=new.get(p)); assert set(old)==set(new)
expected=['packages/spine/tests/test_stranger_ceremony.py','tools/STRANGER_STAGE2.md','tools/stranger_ceremony.py']; assert changed==expected
preserved=[]
for p in expected[:2]:
 b=show(base,p); n=show(head,p); assert n.startswith(b); preserved.append({'path':p,'old_bytes':len(b),'new_bytes':len(n),'exact_old_prefix':True})
p=expected[0]; b=show(base,p).decode(); n=show(head,p).decode()
olddefs=[node for node in ast.walk(ast.parse(b)) if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))]; nd={node.name:node for node in ast.walk(ast.parse(n)) if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
for node in olddefs: assert ast.get_source_segment(b,node)==ast.get_source_segment(n,nd[node.name])
contract=json.loads(show(head,'tools/stranger_sources.json')); assert show(head,'tools/stranger_sources.json')==show(base,'tools/stranger_sources.json')
bindings=[]
for p,want in contract['files'].items():
 actual=hashlib.sha256(show(head,p)).hexdigest();assert actual==want and old[p]==new[p];bindings.append({'path':p,'sha256':actual,'unchanged':True})
manifest=json.loads((M/'manifest.json').read_text()); assert len(manifest)==30
for item in manifest:
 data=Path(item['path']).read_bytes(); assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
assert (M/'red-tool.py').read_bytes()==show(base,'tools/stranger_ceremony.py')
assert (M/'green-tool.py').read_bytes()==show(head,'tools/stranger_ceremony.py')
assert (M/'red-tests.py').read_bytes()==(M/'green-tests.py').read_bytes()==show(head,expected[0])
red=(M/'red.stderr.txt').read_text(); assert 'Ran 5 tests in 19.923s' in red and 'FAILED (failures=15)' in red
redsummary=[l for l in red.splitlines() if l.startswith(('FAIL:','Ran ','FAILED '))]
result={'base':base,'head':head,'tree':git('rev-parse',head+'^{tree}').decode().strip(),'parents':git('show','-s','--format=%P',head).decode().split(),'old_tracked_paths':len(old),'unchanged_paths':len(old)-len(changed),'changed':changed,'no_added_or_deleted_paths':True,'map_unchanged':old['ARCHITECTURE_MAP.md']==new['ARCHITECTURE_MAP.md'],'prefixes':preserved,'old_functions_byte_identical':len(olddefs),'bindings':bindings,'maker_manifest_verified':manifest,'red_and_green_test_bytes_identical':True,'red_source_matches_b020':True,'green_source_matches_candidate':True,'historical_red_summary':redsummary,'inventory':[{'path':p,'bytes':len(show(head,p)),'sha256':hashlib.sha256(show(head,p)).hexdigest()} for p in expected]}
assert result['parents']==[base]
(A/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n'); (A/'source.diff').write_bytes(git('diff',base,head));(A/'numstat.txt').write_bytes(git('diff','--numstat',base,head));(A/'commit-metadata.txt').write_bytes(git('show','-s','--format=fuller',head))
print(json.dumps({k:v for k,v in result.items() if k not in ('bindings','maker_manifest_verified','historical_red_summary')},indent=2))
