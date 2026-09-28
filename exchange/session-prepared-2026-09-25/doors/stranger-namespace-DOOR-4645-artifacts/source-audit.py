*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform'); A=Path(__file__).parent
S=A.parents[1]; M=S/'makers/stranger-namespace-MAKER-4651-artifacts'
base='77475881def7f3594806c7e94623d0ab50b100c8'; head='24438a0fbbb0a73fbee6b84e607e085f858b1b65'
def git(*args): return subprocess.check_output(['git','-C',str(W),*args])
def tree(ref):
 out={}
 for line in git('ls-tree','-r',ref).decode().splitlines():
  meta,path=line.split('\t',1); out[path]=meta
 return out
old,new=tree(base),tree(head)
changed=[p for p in old if old[p]!=new.get(p)]; added=sorted(set(new)-set(old)); assert changed==['ARCHITECTURE_MAP.md'] and len(added)==3
contract=json.loads(git('show',head+':tools/stranger_sources.json'))
assert git('show',head+':tools/stranger_sources.json')==git('show',base+':tools/stranger_sources.json')
bindings=[]
for path,want in contract['files'].items():
 content=git('show',head+':'+path); actual=hashlib.sha256(content).hexdigest()
 assert want==actual and old[path]==new[path]
 bindings.append({'path':path,'sha256':actual,'unchanged':True})
manifest=json.loads((M/'manifest.json').read_text()); assert len(manifest)==25
for row in manifest:
 content=Path(row['path']).read_bytes(); assert len(content)==row['bytes'] and hashlib.sha256(content).hexdigest()==row['sha256']
red=(M/'red-full.log').read_text(); red_summary=[l for l in red.splitlines() if l.startswith(('FAIL:','Ran ','FAILED '))]
assert 'Ran 6 tests in 0.008s' in red and 'FAILED (failures=42)' in red
metadata=git('show','-s','--format=fuller',head).decode(); (A/'commit-metadata.txt').write_text(metadata)
(A/'source.diff').write_bytes(git('diff',base,head)); (A/'numstat.txt').write_bytes(git('diff','--numstat',base,head))
paths=['ARCHITECTURE_MAP.md',*added]
inventory=[]
for p in paths:
 b=git('show',head+':'+p); inventory.append({'path':p,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
result={'base':base,'head':head,'tree':git('rev-parse',head+'^{tree}').decode().strip(),'parents':git('show','-s','--format=%P',head).decode().strip().split(),'all_old_paths':len(old),'old_paths_unchanged':len(old)-len(changed),'only_old_changed':changed,'added':added,'existing_recursive_test_files':sum(p.startswith('packages/spine/tests/') and Path(p).name.startswith('test') and p.endswith('.py') for p in old),'source_inventory':inventory,'bindings':bindings,'maker_manifest_verified':manifest,'historical_red_summary':red_summary}
assert result['parents']==[base]
(A/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['bindings','maker_manifest_verified','historical_red_summary']},indent=2))
print('Verified25makerartifacts,14bindings; historical red42 failures/6tests0.008s (not independently rerun).')
