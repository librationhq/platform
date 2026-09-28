*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast,hashlib,json,subprocess,difflib
from pathlib import Path
A=Path(__file__).parent;S=A.parent.parent
old=S/'run-namespace-pr57-qualification-4651.py';new=S/'run-namespace-pr57-qualification-4651-r2.py'
b=old.read_bytes();c=new.read_bytes();assert hashlib.sha256(b).hexdigest()=='ddaa055f15263588724bb8641862326ef40cb6cf037038291bbb82c05b231917';assert hashlib.sha256(c).hexdigest()=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
bt=ast.parse(b);ct=ast.parse(c)
bd={n.name:n for n in bt.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};cd={n.name:n for n in ct.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def block(raw,n):return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
changed=[name for name,n in bd.items() if block(b,n)!=block(c,cd[name])];assert changed==['ready_capture','case'],changed
added=sorted(set(cd)-set(bd));assert added==['ready_in_budget','validate_positive_flags','validate_ready_suffix']
def constants(t):return ast.dump(ast.Module(body=[n for n in t.body if not isinstance(n,(ast.FunctionDef,ast.ClassDef))],type_ignores=[]),include_attributes=False)
assert constants(bt)==constants(ct)
ready=cd['ready_capture'];case=cd['case'];sites=[n for n in ast.walk(ct) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='ready_in_budget'];assert len(sites)==6
assert ast.unparse(ready.body[0]).startswith('ready_in_budget(');assert isinstance(ready.body[-1],ast.Return) and ast.unparse(ready.body[-2]).startswith('ready_in_budget(')
# All action blocks must place a guard directly before the action statement.
actions=[]
for parent in ast.walk(case):
 for field,value in ast.iter_fields(parent):
  if isinstance(value,list):
   for i,node in enumerate(value):
    if not isinstance(node,ast.stmt):continue
    txt=ast.unparse(node)
    is_action=(isinstance(node,ast.Expr) and txt.startswith(('os.rename(', 'ns.publish_once('))) or (isinstance(node,ast.Assign) and "commands.docker(['kill'" in txt)
    if is_action:
     assert i and ast.unparse(value[i-1]).startswith('ready_in_budget('),(node.lineno,txt)
     actions.append({'line':node.lineno,'action':txt,'guard_line':value[i-1].lineno})
assert len(actions)==3
start_call=next(n for n in ast.walk(case) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='docker' and n.args and isinstance(n.args[0],ast.List) and n.args[0].elts and isinstance(n.args[0].elts[0],ast.Constant) and n.args[0].elts[0].value=='start')
anchor=next(n for n in ast.walk(case) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='ready_until' for x in n.targets));assert anchor.lineno<start_call.lineno
flag_calls=[n for n in ast.walk(case) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='validate_positive_flags'];assert len(flag_calls)==1
verified=[]
for manifest in [S/'namespace-pr57-qualification-4651-r2-MANIFEST.json',S/'namespace-pr57-qualification-4651-MANIFEST.json',S/'doors/namespace-qualification-controller-DOOR-4645-artifacts/manifest.json']:
 entries=json.loads(manifest.read_text());entries=entries['entries'] if isinstance(entries,dict) else entries
 for e in entries:
  p=Path(e['path']);raw=p.read_bytes();assert len(raw)==e['bytes'] and hashlib.sha256(raw).hexdigest()==e['sha256'],p
 verified.append({'manifest':str(manifest),'sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'entries':len(entries)})
inputs=[]
for p in [old,new,S/'namespace-pr57-qualification-4651-r2-PLAN.md',S/'makers/namespace-qualification-controller-CURE-4651.md',S/'doors/namespace-qualification-controller-DOOR-4645.md',S/'makers/stranger-namespace-CURE-4651-artifacts/stranger_namespace.py']:
 raw=p.read_bytes();inputs.append({'path':str(p),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
W='~/.codex/worktrees/records-part14/Libration AI Platform';head=subprocess.check_output(['git','-C',W,'rev-parse','HEAD'],text=True).strip();status=subprocess.check_output(['git','-C',W,'status','--porcelain'],text=True);assert head=='2e140b58cd1e5432bf1260c780740799262f2356' and not status
r={'changed_definitions':changed,'added_helpers':added,'all_other_definition_bytes_unchanged':True,'top_level_AST_unchanged':True,'guard_sites':[{'line':n.lineno,'call':ast.unparse(n)} for n in sites],'action_guards':actions,'start_anchor_line':anchor.lineno,'start_call_line':start_call.lineno,'positive_flags_call_line':flag_calls[0].lineno,'manifests_verified':verified,'inputs':inputs,'W3_head':head,'W3_status':status,'actual_runtime_or_resource_probe':False}
(A/'source-audit.json').write_text(json.dumps(r,indent=2)+'\n');(A/'source.diff').write_text(''.join(difflib.unified_diff(b.decode().splitlines(True),c.decode().splitlines(True),fromfile=old.name,tofile=new.name)))
print(json.dumps(r,indent=2))
