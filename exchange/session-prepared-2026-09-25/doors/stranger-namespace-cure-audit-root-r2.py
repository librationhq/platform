*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,ast
s=Path(__file__).parent.parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
old='24438a0fbbb0a73fbee6b84e607e085f858b1b65';head='452bc9c79443b44a71e70373ec014683884e6b08'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a])
assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain').strip()
changed=git('diff','--name-only',old,head).decode().splitlines();assert set(changed)=={'tools/stranger_namespace.py','tools/STRANGER_NAMESPACE.md','packages/spine/tests/test_stranger_namespace.py'}
def raw(ref,path):return git('show',ref+':'+path)
checks={}
path='tools/STRANGER_NAMESPACE.md'
checks[path+' old exact prefix']=raw(head,path).startswith(raw(old,path));assert checks[path+' old exact prefix']
path='packages/spine/tests/test_stranger_namespace.py'
before,sep,after=raw(old,path).partition(b'if __name__ == \"__main__\":')
assert sep
checks['all original test bytes preserved before added block and main tail']=raw(head,path).startswith(before) and raw(head,path).endswith(sep+after)
assert checks['all original test bytes preserved before added block and main tail']
oldtree=ast.parse(raw(old,path));newtree=ast.parse(raw(head,path))
for node in oldtree.body:
 if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
  newer=next(n for n in newtree.body if isinstance(n,type(node)) and n.name==node.name)
  assert ast.get_source_segment(raw(old,path).decode(),node)==ast.get_source_segment(raw(head,path).decode(),newer)
def scenarios(b):
 m=ast.parse(b)
 return [ast.dump(n,include_attributes=False) for n in m.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SCENARIOS' for t in n.targets)]
checks['original scenario assignment exact']=scenarios(raw(old,'tools/stranger_namespace.py'))==scenarios(raw(head,'tools/stranger_namespace.py'));assert checks['original scenario assignment exact']
contract=raw(head,'tools/stranger_sources.json');assert contract==raw(old,'tools/stranger_sources.json')
bindings=json.loads(contract)['files'];assert len(bindings)==14
for path,sha in bindings.items():assert hashlib.sha256(raw(head,path)).hexdigest()==sha
checks['all fourteen bindings exact']=True
result={'base':old,'head':head,'checks':checks,'changed':changed,'numstat':git('diff','--numstat',old,head).decode(),'commits':git('log','--format=%H %P%nAuthor:%an <%ae>%nCommitter:%cn <%ce>%n%B',old+'..'+head).decode(),'tracked_paths':len(git('ls-tree','-r','--name-only',head).splitlines()),'tool_sha256':hashlib.sha256(raw(head,'tools/stranger_namespace.py')).hexdigest()}
(s/'doors/stranger-namespace-cure-audit-root.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
