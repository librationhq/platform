*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,hashlib,json,subprocess
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');base='0ae8471493caf1601b450aa4cb9a6fc67549a374';head='77475881def7f3594806c7e94623d0ab50b100c8'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a])
def blob(ref,path):return git('show',ref+':'+path)
paths=git('diff','--name-only',base,head).decode().splitlines();assert set(paths)=={'packages/spine/tests/stranger_capture.py','packages/spine/tests/test_stranger.py','tools/stranger_sources.json'}
b=json.loads(blob(base,'tools/stranger_sources.json'));h=json.loads(blob(head,'tools/stranger_sources.json'));changed=[k for k in b['files'] if b['files'][k]!=h['files'][k]];assert changed==['packages/spine/tests/stranger_capture.py'];assert b.keys()==h.keys() and all(b[k]==h[k] for k in b if k!='files') and b['files'].keys()==h['files'].keys()
for name,sha in h['files'].items():
 data=blob(head,name);assert hashlib.sha256(data).hexdigest()==sha
 if name not in changed:assert data==blob(base,name)
class Prune(ast.NodeTransformer):
 def __init__(self,names):self.names=names
 def visit_FunctionDef(self,node):return None if node.name in self.names else self.generic_visit(node)
for path,names in [('packages/spine/tests/stranger_capture.py',{'verifier_verdict','complete_exports','audit_exports'})]:
 before=Prune(names).visit(ast.parse(blob(base,path)));after=Prune(names).visit(ast.parse(blob(head,path)));assert ast.dump(before)==ast.dump(after)
p='packages/spine/tests/test_stranger.py';bt=ast.parse(blob(base,p));ht=ast.parse(blob(head,p));old={n.name for cl in bt.body if isinstance(cl,ast.ClassDef) for n in cl.body if isinstance(n,ast.FunctionDef)};new={n.name for cl in ht.body if isinstance(cl,ast.ClassDef) for n in cl.body if isinstance(n,ast.FunctionDef)}-old;assert len(new)==6 and sum(n.startswith('test_') for n in new)==4 and {n for n in new if not n.startswith('test_')}=={'explained_stdout','synthetic_call_output'},new
assert ast.dump(bt)==ast.dump(Prune(new).visit(ht))
raw_old=blob(base,p);raw_new=blob(head,p);begin=raw_new.index(b'    @staticmethod\n    def explained_stdout');end=raw_new.index(b"if __name__ == '__main__':",begin);assert raw_new[:begin]+raw_new[end:]==raw_old
assert git('diff','--numstat',base,head).decode().splitlines()[1].split('\t')[:2][1]=='0'
raw=s/'reviewed-r8-stage1-replay';archive=Path('~/.codex/visualizations/2026/09/27/01a0e4cf-a8dd-7192-a269-3dc3f201f094/private-evidence/reviewed-r8-stage1-replay');rs={p.relative_to(raw).as_posix() for p in raw.rglob('*') if p.is_file()};ar={p.relative_to(archive).as_posix() for p in archive.rglob('*') if p.is_file()};assert rs==ar and len(rs)==83
for name in rs:assert (raw/name).read_bytes()==(archive/name).read_bytes()
result={'base':base,'source':head,'paths':paths,'numstat':git('diff','--numstat',base,head).decode(),'changed_bindings':changed,'verified_bindings':len(h['files']),'unchanged_bound_sources':13,'capture_AST_outside_narrow_changed_functions_equal':True,'old_test_module_AST_equal_after_removing_additive_methods':True,'additive_methods':sorted(new),'additive_test_methods':sum(n.startswith('test_') for n in new),'additive_test_helpers':sum(not n.startswith('test_') for n in new),'whole_old_test_file_restored_by_removing_added_block':True,'raw_original_files_equal_private_archive':len(rs),'source_clean':not git('status','--porcelain').strip(),'limits':'Source conservation and raw identity only; no replay/fulloracle/runtime result inferred.'};assert result['source_clean'];(s/'pr51-root-source-conservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
