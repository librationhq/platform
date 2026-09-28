*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,json,hashlib,subprocess
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;B='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
rows=[]
for change in json.loads((E/'plumbing-edits.json').read_text()):
 path=change['path'];before=subprocess.run(['git','-C',str(W),'show',B+':'+path],capture_output=True,check=True).stdout.decode();after=(W/path).read_text();restored=after
 for old,new in reversed(change['edits']):
  assert restored.count(new)==1,(path,new);restored=restored.replace(new,old)
 assert restored==before,path
 def inventory(text):
  tree=ast.parse(text)
  calls=sorted((n for n in ast.walk(tree) if isinstance(n,ast.Call)), key=lambda n:(n.lineno,n.col_offset))
  def dump(n):return ast.dump(n,include_attributes=False)
  assertions=[dump(n) for n in calls if isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')]
  cli=[dump(n) for n in calls if ast.unparse(n.func)=='subprocess.run']
  http=[dump(n) for n in calls if isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Attribute) and n.func.value.attr=='client']
  methods=[n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]
  return assertions,cli,http,methods
 a,b=inventory(before),inventory(after);assert a==b,path
 rows.append({'path':path,'reverse_plumbing_restores_entire_base_bytes':True,'assertion_ASTs_equal':True,'assertions':len(a[0]),'subprocess_run_ASTs_equal':True,'subprocess_run_calls':len(a[1]),'HTTP_client_call_ASTs_equal':True,'HTTP_client_calls':len(a[2]),'test_method_names_equal':True,'test_methods':len(a[3]),'base_sha256':hashlib.sha256(before.encode()).hexdigest(),'final_sha256':hashlib.sha256(after.encode()).hexdigest()})
print(json.dumps(rows,indent=2))
