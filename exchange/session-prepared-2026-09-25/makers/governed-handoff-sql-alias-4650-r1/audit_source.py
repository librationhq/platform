*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Own stdlib source-only alias census and exact substitution conservation."""
from pathlib import Path
import re,json,hashlib,subprocess,difflib
N=Path(__file__).parent
W='~/.codex/worktrees/platform-landing/Libration AI Platform'
BASE='ccd25e88178378d6798e1eaaeea8b18924870f19'
PATH='db/migrations/0127_governed_emergency_handoff.sql'
raw=subprocess.check_output(['git','-C',W,'show',BASE+':'+PATH]);source=raw.decode()
old="""IF EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id)
    WHERE a.tenant_id=NEW.tenant_id AND a.episode_id=NEW.episode_id AND o.state IN ('claimed','reconcile')) THEN"""
new="""IF EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts recovery_attempt USING(tenant_id,attempt_id)
    WHERE recovery_attempt.tenant_id=NEW.tenant_id AND recovery_attempt.episode_id=NEW.episode_id AND o.state IN ('claimed','reconcile')) THEN"""
assert source.count(old)==1 and 'recovery_attempt' not in source
candidate=source.replace(old,new)
assert candidate.replace(new,old)==source
# Mask strings/comments while retaining offsets; no parsing/execution of SQL.
def mask(s):
 return re.sub(r"'(?:''|[^'])*'|--[^\n]*|/\*.*?\*/",lambda m:''.join('\n' if c=='\n' else ' ' for c in m[0]),s,flags=re.S)
keywords=set('where on using order group limit offset join left right inner outer cross full union except intersect for set values returning loop then end if and or is not null as into from select distinct case when else true false'.split())
pattern=r'CREATE FUNCTION\s+([\w.]+)(.*?)\$\$(.*?)\$\$;'
def census(s):
 rows=[]
 for m in re.finditer(pattern,s,re.S):
  if 'plpgsql' not in m[2]:continue
  body=m[3];clean=mask(body)
  d=re.search(r'\bDECLARE\b(.*?)\bBEGIN\b',clean,re.S)
  declarations=re.findall(r'(?:^|;)\s*([a-z_]\w*)\s+',d[1],re.I) if d else []
  params=re.search(r'^\((.*?)\)\s+RETURNS',m[2],re.S)
  parameters=re.findall(r'(?:^|,)\s*([a-z_]\w*)\s+',params[1],re.I) if params else []
  aliases=[];clauses=[]
  for f in re.finditer(r'\b(FROM|JOIN|UPDATE|INTO)\b',clean,re.I):
   if re.search(r'\bDISTINCT\s*$',clean[:f.start()],re.I):continue
   pos=f.end()
   while pos<len(clean) and clean[pos].isspace():pos+=1
   relation=re.match(r'[a-z_]\w*(?:\.[a-z_]\w*)?',clean[pos:],re.I)
   if relation:pos+=relation.end()
   elif pos>=len(clean) or clean[pos]!='(':continue
   while pos<len(clean) and clean[pos].isspace():pos+=1
   if pos<len(clean) and clean[pos]=='(':
    depth=1;pos+=1
    while pos<len(clean) and depth:
     depth+=(clean[pos]=='(')-(clean[pos]==')');pos+=1
   am=re.match(r'\s*(?:AS\s+)?([a-z_]\w*)',clean[pos:],re.I)
   if am and am[1].lower() not in keywords:
    alias=am[1];line=s.count('\n',0,m.start(3)+f.start())+1
    aliases.append({'name':alias,'line':line,'target':relation[0] if relation else '(derived table)'})
   clauses.append(body[f.start():body.find('\n',f.start()) if '\n' in body[f.start():] else len(body)].strip())
  names=set(declarations+parameters)
  collisions=[a for a in aliases if a['name'] in names]
  rows.append({'function':m[1],'line':s.count('\n',0,m.start())+1,'parameters':parameters,'declared_variables':declarations,'range_aliases':aliases,'same_name_collisions':collisions,'range_clauses_for_review':clauses})
 return rows
before=census(source);after=census(candidate)
found=[(r['function'],a['name'],a['line']) for r in before for a in r['same_name_collisions']]
assert found==[('spine.eh_episode_guard','a',867)],found
assert not any(r['same_name_collisions'] for r in after)
oldfuncs={m[1]:m[0] for m in re.finditer(pattern,source,re.S)}
newfuncs={m[1]:m[0] for m in re.finditer(pattern,candidate,re.S)}
assert oldfuncs.keys()==newfuncs.keys()
changed=[name for name in oldfuncs if oldfuncs[name]!=newfuncs[name]]
assert changed==['spine.eh_episode_guard']
assert newfuncs[changed[0]].replace(new,old)==oldfuncs[changed[0]]
assert re.findall(r"'(?:''|[^'])*'",candidate)==re.findall(r"'(?:''|[^'])*'",source)
ident=lambda b:{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(N/'0127_governed_emergency_handoff.sql').write_text(candidate)
(N/'alias-fix.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='a/'+PATH,tofile='b/'+PATH)))
(N/'ALIAS-CENSUS.json').write_text(json.dumps({'scope':'Lexical/manual source census, not PostgreSQL parser or runtime proof','base':BASE,'functions':before,'candidate_remaining_collisions':[]},indent=2)+'\n')
checks={'base':BASE,'base_source':ident(raw),'candidate_source':ident(candidate.encode()),'plpgsql_functions_inventoried':len(before),'all_functions_in_migration':len(oldfuncs),'changed_functions':changed,'changed_aliases':[{'function':changed[0],'old':'a','new':'recovery_attempt','declaration':'a spine.emergency_handoff_artifacts','query_table':'spine.emergency_handoff_attempts','qualified_uses':['tenant_id','episode_id'],'source_lines':[867,868]}],'exact_reverse_substitution_restores_entire_baseline':True,'all_other_function_bytes_identical':True,'all_string_literals_identical':True,'predicates_and_update_expressions_unchanged_except_alias_qualifiers':True,'runtime_performed':False,'resources_acquired':False}
(N/'STATIC-CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n')
inputs=[{'path':PATH,'git':BASE,**ident(raw),'read_scope':'all PL/pgSQL declaration/parameter/range clauses; full changed function; targeted derived ranges'}]
R=N.parent.parent/'cut-b-record-runtime-20260929'
for name in ('stderr.txt','stdout.txt','result.json'):
 p=R/name;inputs.append({'path':str(p),**ident(p.read_bytes()),'read_scope':'whole root-owned runtime evidence'})
(N/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n')
print(json.dumps(checks,indent=2))
