*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,ast,datetime
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent;W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');B='ee39139f7518002d002ef31a820c6a086024d850';H='88f9603a54e100d2bef1a866c34fa8f033d4a50b';P='packages/spine/tests/test_reassess_identity_visible.py'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],timeout=60)
def tree(r):return {x.split(b'\t',1)[1].decode():x.split()[2].decode() for x in git('ls-tree','-rz',r).split(b'\0') if x}
def blob(r,p):return git('show',r+':'+p)
def ident(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
b,f=tree(B),tree(H);assert set(b)==set(f);assert [p for p in b if b[p]!=f[p]]==[P];before,after=blob(B,P),blob(H,P);assert after.count(b'TENANT_UUID')==2 and after.replace(b'TENANT_UUID',b'TENANT')==before
old,new=ast.parse(before),ast.parse(after)
class Rename(ast.NodeTransformer):
 def visit_Name(self,n):
  if n.id=='TENANT_UUID':n.id='TENANT'
  return n
 def visit_Attribute(self,n):
  self.generic_visit(n)
  if n.attr=='TENANT_UUID':n.attr='TENANT'
  return n
assert ast.dump(old,include_attributes=False)==ast.dump(Rename().visit(new),include_attributes=False)
assert git('rev-parse',H+'^').decode().strip()==B
res={'base':B,'head':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'numstat':git('diff','--numstat',B,H).decode(),'exact_inverse_rename':True,'AST_identical_modulo_local_name':True,'base_paths':len(b),'final_paths':len(f),'all_other_paths_unchanged':len(f)-1,'no_added_or_deleted_paths':True,'four_test_methods':[n.name for n in ast.walk(ast.parse(after)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')],'commit':git('show','-s','--format=fuller',H).decode()}
assert len(res['four_test_methods'])==4
res['old_attribute_markers']=[{'name':n.attr,'line':n.lineno} for n in ast.walk(old) if isinstance(n,ast.Attribute) and n.attr in ('DSN','TENANT')];res['new_attribute_markers']=[{'name':n.attr,'line':n.lineno} for n in ast.walk(ast.parse(after)) if isinstance(n,ast.Attribute) and n.attr in ('DSN','TENANT')];assert res['old_attribute_markers']==[{'name':'TENANT','line':34}] and res['new_attribute_markers']==[]
res['changed_file']={'path':P,'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(after).hexdigest(),'bytes':len(after)}
res['unchanged_guard']={'path':'packages/spine/tests/test_suite_integrity.py','blob':f['packages/spine/tests/test_suite_integrity.py'],'sha256':hashlib.sha256(blob(H,'packages/spine/tests/test_suite_integrity.py')).hexdigest()}
res['original_inputs']=[ident(p) for p in sorted((S/'reassess-visible-fixture-root').iterdir()) if p.is_file()]+[ident(S/'correct-visible-fixture-name.py'),ident(S/'briefs/reassess-visible-fixture-DOOR-4645.md')]+[ident(p) for p in sorted(S.glob('reviewed-local-integration-r12-*')) if p.is_file()]
res['final_state']={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':git('rev-parse','HEAD').decode().strip(),'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'branch':git('branch','--show-current').decode().strip(),'status':git('status','--porcelain=v1').decode()};assert res['final_state']['head']==H and not res['final_state']['status'];(A/'source-audit.json').write_text(json.dumps(res,indent=2)+'\n');(A/'combined.diff').write_bytes(git('diff',B,H));print(json.dumps({k:v for k,v in res.items() if k not in ['original_inputs','commit']},indent=2))
