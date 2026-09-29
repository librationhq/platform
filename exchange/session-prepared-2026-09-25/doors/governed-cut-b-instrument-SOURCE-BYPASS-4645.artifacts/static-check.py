*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,ast,json,hashlib,copy,re
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');P=S/'makers/governed-handoff-cut-b-witnesses-4650-r2';A=Path(__file__).resolve().parent
W='~/.codex/worktrees/platform-landing/Libration AI Platform';B='bbca550c1878246894873f4f7d4b409ec36fad63';H='7568bc4f9d3380fd916adac6c18bdc92ff5892c3'
def git(*x):return subprocess.check_output(['git','-C',W,*x])
def digest(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':digest(b)}
def dump(n):return ast.dump(n,include_attributes=False)
def varname(n):
 t=n.target if isinstance(n,ast.AnnAssign) else n.targets[0] if isinstance(n,ast.Assign) else None
 return t.id if isinstance(t,ast.Name) else None
def assignments(t):return {varname(n):n.value for n in t.body if varname(n)}
paths=['packages/spine/tests/test_governed_handoff.py','packages/spine/tests/test_migrations.py','db/apply_harness.py'];sources={};trees={};receipt={}
for p in paths:
 old=git('show',B+':'+p);new=git('show',H+':'+p);sources[p]=(old,new);trees[p]=(ast.parse(old),ast.parse(new));receipt[p]={'base_bytes':len(old),'candidate_bytes':len(new),'base_sha256':digest(old),'candidate_sha256':digest(new)}
receipt.update(head=H,base=B,tree=git('rev-parse',H+'^{tree}').decode().strip(),numstat=git('diff','--numstat',B,H).decode())
p=paths[0];old,new=sources[p];a,b=trees[p];receipt['test_prefix_exact']=new.startswith(old);receipt['test_candidate_matches_package']=new==(P/'test_governed_handoff.final-candidate.py.txt').read_bytes();receipt['old_classes_and_functions_ast_exact']=all(any(type(n)==type(m) and getattr(n,'name',None)==getattr(m,'name',None) and dump(n)==dump(m) for m in b.body) for n in a.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)))
receipt['method_counts']={label:sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(t)) for label,t in [('base',a),('candidate',b)]};receipt['new_class_counts']={n.name:sum(isinstance(f,ast.FunctionDef) and f.name.startswith('test_') for f in n.body) for n in b.body if isinstance(n,ast.ClassDef) and n.name not in {o.name for o in a.body if isinstance(o,ast.ClassDef)}};receipt['nul_string_constants']=sum(isinstance(n,ast.Constant) and isinstance(n.value,str) and '\0' in n.value for n in ast.walk(b))
p=paths[1];a,b=trees[p];aa,bb=assignments(a),assignments(b);changedvars={'GLOBAL_TABLES','ALLOWED_WEAKENINGS','KNOWN_WIDENINGS'}
receipt['migration_all_other_ast_exact']=dump(ast.Module(body=[n for n in a.body if varname(n) not in changedvars],type_ignores=[]))==dump(ast.Module(body=[n for n in b.body if varname(n) not in changedvars],type_ignores=[]))
receipt['GLOBAL_TABLES_added']=sorted(ast.literal_eval(bb['GLOBAL_TABLES'])-ast.literal_eval(aa['GLOBAL_TABLES']));receipt['GLOBAL_TABLES_removed']=sorted(ast.literal_eval(aa['GLOBAL_TABLES'])-ast.literal_eval(bb['GLOBAL_TABLES']))
# Compare incumbent allowance expressions as AST, including concatenated lists;
# never evaluate project expressions. New0127 value alone is a literal.
def dictnodes(n):return {ast.literal_eval(k):v for k,v in zip(n.keys,n.values)}
ow,nw=dictnodes(aa['ALLOWED_WEAKENINGS']),dictnodes(bb['ALLOWED_WEAKENINGS']);receipt['old_allowances_ast_exact']=all(k in nw and dump(nw[k])==dump(v) for k,v in ow.items());receipt['new_allowances']={k:ast.literal_eval(v) for k,v in nw.items() if k not in ow}
receipt['new_widenings']=sorted(ast.literal_eval(bb['KNOWN_WIDENINGS'])-ast.literal_eval(aa['KNOWN_WIDENINGS']));receipt['old_widenings_retained']=ast.literal_eval(aa['KNOWN_WIDENINGS'])<=ast.literal_eval(bb['KNOWN_WIDENINGS'])
p=paths[2];a,b=trees[p];fa={n.name:n for n in a.body if isinstance(n,ast.FunctionDef)};fb={n.name:n for n in b.body if isinstance(n,ast.FunctionDef)};receipt['old_harness_helpers_ast_exact']={k:dump(n)==dump(fb[k]) for k,n in fa.items() if k!='main'};receipt['GLOBALS_added']=sorted(ast.literal_eval(assignments(b)['GLOBALS'])-ast.literal_eval(assignments(a)['GLOBALS']));receipt['GLOBALS_removed']=sorted(ast.literal_eval(assignments(a)['GLOBALS'])-ast.literal_eval(assignments(b)['GLOBALS']));receipt['new_harness_functions']=sorted(set(fb)-set(fa))
sa={n.value for n in ast.walk(fa['main']) if isinstance(n,ast.Constant) and isinstance(n.value,str)};sb={n.value for n in ast.walk(fb['main']) if isinstance(n,ast.Constant) and isinstance(n.value,str)};removed=sa-sb;added=sb-sa;receipt['main_string_replacement']={'old':sorted(removed),'new':sorted(added)}
class Normalize(ast.NodeTransformer):
 def visit_Expr(self,n):
  if isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='probe_0127_governed_handoff':return None
  return self.generic_visit(n)
 def visit_Constant(self,n):
  if len(added)==len(removed)==1 and isinstance(n.value,str) and n.value in added:n.value=next(iter(removed))
  return n
receipt['main_ast_exact_except_new_call_and_disclosed_log']=dump(fa['main'])==dump(Normalize().visit(copy.deepcopy(fb['main'])))
rels=git('ls-tree','--name-only',H+':db/migrations').decode().splitlines();receipt['migration_file_count']=len(rels);receipt['0127_absent']=not any(x.startswith('0127') for x in rels);receipt['migration_directory_tree_equal']=git('rev-parse',B+':db/migrations')==git('rev-parse',H+':db/migrations')
manifest=json.loads((P/'FINAL-FILES-MANIFEST.json').read_text());checked=[]
for e in manifest['entries']:
 got=ident(Path(e['path']));assert got['bytes']==e['bytes'] and got['sha256']==e['sha256'];checked.append(got)
receipt['package_manifest_entries_verified']=len(checked)
(A/'package-identities.json').write_text(json.dumps(checked,indent=2)+'\n');(A/'static-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
inputs=[ident(P/n) for n in ['HANDOFF.md','COVERAGE-AND-SCHEDULES.md','SOURCE-INTERFACES.md','FINAL-FILES-MANIFEST.json']]+[ident(S/'doors/governed-cut-b-later-witness-ORDINARY-4651.md'),ident(S/'doors/governed-fake-BYPASS-CURE-4645.md')]
C=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md');m=re.search(r'^## PR-89\b.*?(?=^## PR-|\Z)',C.read_text(),re.M|re.S);assert m;(A/'PR89.read.txt').write_text(m.group());inputs.append(dict(ident(C),read_scope='Whole PR89 only'))
(A/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n');print(json.dumps(receipt,indent=2))
