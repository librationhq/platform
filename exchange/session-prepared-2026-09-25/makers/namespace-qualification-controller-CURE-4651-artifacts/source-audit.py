*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,hashlib,json,subprocess
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');E=Path(__file__).parent
old=S/'run-namespace-pr57-qualification-4651.py';new=S/'run-namespace-pr57-qualification-4651-r2.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old)=='ddaa055f15263588724bb8641862326ef40cb6cf037038291bbb82c05b231917'
a,b=old.read_text(),new.read_text();ta,tb=ast.parse(a),ast.parse(b)
def definitions(tree,source):return {n.name:ast.get_source_segment(source,n) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
da,db=definitions(ta,a),definitions(tb,b)
changed=[key for key in da if da[key]!=db[key]]
assert set(changed)=={'case','ready_capture'}
added=set(db)-set(da);assert added=={'ready_in_budget','validate_positive_flags','validate_ready_suffix'}
old_top=[ast.dump(n) for n in ta.body if not isinstance(n,(ast.FunctionDef,ast.ClassDef))]
new_top=[ast.dump(n) for n in tb.body if not isinstance(n,(ast.FunctionDef,ast.ClassDef))]
assert old_top==new_top
# Static call-site inspection only; neither body executes.
defs={n.name:n for n in tb.body if isinstance(n,ast.FunctionDef)}
guards=[]
for function in ('ready_capture','case'):
 for n in ast.walk(defs[function]):
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in added:
   guards.append({'function':function,'line':n.lineno,'expression':ast.unparse(n)})
assert sum(x['expression'].startswith('ready_in_budget(') for x in guards)==6
assert any(x['expression']=='validate_positive_flags(validation)' for x in guards)
assert any(x['expression']=='validate_ready_suffix(journal, prefix, attempt, ready)' for x in guards)
ready=defs['ready_capture']
assert isinstance(ready.body[0],ast.Expr) and ready.body[0].value.func.id=='ready_in_budget'
assert isinstance(ready.body[-2],ast.Expr) and ready.body[-2].value.func.id=='ready_in_budget'
assert isinstance(ready.body[-1],ast.Return)
# Confirm direct guard immediately precedes each prospective kill/rename/publish call.
prospective=[]
for n in ast.walk(defs['case']):
 for attr in ('body','orelse','finalbody'):
  seq=getattr(n,attr,None)
  if not isinstance(seq,list):continue
  for i,stmt in enumerate(seq):
   text=ast.unparse(stmt)
   target=None
   if isinstance(stmt,ast.Assign) and isinstance(stmt.value,ast.Call) and ast.unparse(stmt.value.func)=='commands.docker' and isinstance(stmt.value.args[0],ast.List) and isinstance(stmt.value.args[0].elts[0],ast.Constant) and stmt.value.args[0].elts[0].value=='kill':target='kill'
   elif isinstance(stmt,ast.Expr) and isinstance(stmt.value,ast.Call) and ast.unparse(stmt.value.func) in ('os.rename','ns.publish_once'):target=ast.unparse(stmt.value.func)
   if target:
    assert i>0 and isinstance(seq[i-1],ast.Expr) and isinstance(seq[i-1].value,ast.Call) and ast.unparse(seq[i-1].value.func)=='ready_in_budget'
    prospective.append({'operation':target,'line':stmt.lineno,'guard_line':seq[i-1].lineno})
assert len(prospective)==3
verified=[]
manifests=[S/'namespace-pr57-qualification-4651-MANIFEST.json',S/'doors/namespace-qualification-controller-DOOR-4645-artifacts/manifest.json',S/'doors/namespace-controller-BYPASS-root-manifest.json']
for manifest in manifests:
 rows=json.loads(manifest.read_text())
 for row in rows:
  p=Path(row['path']);raw=p.read_bytes();assert len(raw)==row['bytes'] and sha(p)==row['sha256'],str(p)
 verified.append({'manifest':str(manifest),'sha256':sha(manifest),'verified_entries':len(rows)})
ordinary=S/'doors/namespace-qualification-controller-DOOR-4645.md'
assert ordinary.stat().st_size==18668 and sha(ordinary)=='f1e381d8d96576aab5c6951113d6f12c84d5a9592ee2ac9fa424066f0010f987'
W='~/.codex/worktrees/platform-landing/Libration AI Platform'
head=subprocess.check_output(['git','-C',W,'rev-parse','HEAD']).decode().strip();status=subprocess.check_output(['git','-C',W,'status','--porcelain']).decode()
assert head=='452bc9c79443b44a71e70373ec014683884e6b08' and not status
source=S/'makers/stranger-namespace-CURE-4651-artifacts/stranger_namespace.py'
assert sha(source)=='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
result={'original':{'bytes':old.stat().st_size,'sha256':sha(old)},'r2':{'bytes':new.stat().st_size,'lines':len(b.splitlines()),'sha256':sha(new)},'changed_existing_functions':changed,'new_pure_functions':sorted(added),'all_other_existing_definitions_byte_exact':[k for k in da if k not in changed],'nondefinition_top_level_ast_exact':True,'pure_guard_calls':guards,'immediately_guarded_prospective_operations':prospective,'verified_prior_manifests':verified,'ordinary_report_bytes':ordinary.stat().st_size,'ordinary_report_sha256':sha(ordinary),'frozen_supervisor_bytes_exact':True,'w2_head':head,'w2_status_porcelain':status,'no_controller_import_or_execution':True,'no_Docker_image_process_probe':True}
(E/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
