*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,difflib,hashlib,json,re,subprocess
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');R3=S/'makers/governed-handoff-cut-b-4650-r3';R4=S/'makers/governed-handoff-cut-b-4650-r4';W='~/.codex/worktrees/platform-landing/Libration AI Platform';B='538fbb461b0613d078259581279b45e07cf4a7e6';OLD='14b3fe70a8834d972f98f9b32bd65a2f547e73bd'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p,ref=B):return subprocess.check_output(['git','--no-optional-locks','-C',W,'show',ref+':'+p])
def receipt(p,b,**extra):return {'path':str(p),'bytes':len(b),'sha256':sha(b),**extra}
checks={};receipts=[]
for name in ['MANIFEST-FINAL.json','INPUTS.json']:
 raw=(R4/name).read_bytes();receipts.append(receipt(R4/name,raw));doc=json.loads(raw);rows=doc['files'] if isinstance(doc,dict) else doc;results=[]
 for row in rows:
  if 'section_text' in row:
   full=Path(row['path']).read_text();current=full[full.index('## PR-94 —'):].split('\n## ',1)[0].encode();b=row['section_text'].encode();assert current==b+b'\n';checks['PR94_boundary']={'recorded_bytes':len(b),'current_section_bytes':len(current),'recorded_prefix_exact':True,'only_extra_byte':'LF','current_section_sha256':sha(current)}
  elif 'git' in row:b=git(row['path'],row['git'])
  else:b=Path(row['path']).read_bytes()
  item=receipt(row['path'],b,match=len(b)==row['bytes'] and sha(b)==row['sha256'],scope='identity only; substantive scope is in report')
  if 'git' in row:item['git']=row['git']
  if 'section_text' in row:item['scope']='PR94 section only'
  results.append(item)
 checks[name]={'count':len(rows),'all_match':all(x['match'] for x in results),'entries':results}
old=(R3/'0127_governed_emergency_handoff.sql').read_text();new=(R4/'0127_governed_emergency_handoff.sql').read_text()
pattern=re.compile(r'CREATE FUNCTION spine\.(\w+)\b[\s\S]*?\$\$;');before={m[1]:m[0] for m in pattern.finditer(old)};after={m[1]:m[0] for m in pattern.finditer(new)}
checks['sql_functions']={'before':len(before),'after':len(after),'removed':sorted(set(before)-set(after)),'added':sorted(set(after)-set(before)),'changed':[k for k in before if before[k]!=after.get(k)],'unchanged_count':sum(before[k]==after.get(k) for k in before)}
checks['ddl_conservation']={label:re.findall(p,old)==re.findall(p,new) for label,p in [('tables',r'CREATE TABLE[\s\S]*?;'),('triggers',r'CREATE (?:CONSTRAINT )?TRIGGER[\s\S]*?;'),('alter_table',r'ALTER TABLE[\s\S]*?;'),('policies',r'CREATE POLICY[\s\S]*?;'),('indexes',r'CREATE UNIQUE INDEX[\s\S]*?;')]}
delta=''.join(''.join(difflib.unified_diff((R3/f).read_text().splitlines(True),(R4/f).read_text().splitlines(True),fromfile='r3/'+f,tofile='r4/'+f)) for f in ['0127_governed_emergency_handoff.sql','handoff.py']);checks['whole_delta_equal']=delta==(R4/'r3-to-r4.patch').read_text()
paths=[('db/migrations/0127_governed_emergency_handoff.sql',R4/'0127_governed_emergency_handoff.sql',True),('packages/spine/triage/handoff.py',R4/'handoff.py',True),('packages/spine/api/console_api.py',R3/'console_api.candidate.py.txt',False),('packages/spine/statespec/model.py',R3/'statespec-model.candidate.py.txt',False),('packages/spine/store/fold.py',R3/'fold.candidate.py.txt',False),('verifier/EXPORT_FORMAT.md',R3/'EXPORT_FORMAT.candidate.md',False)]
pieces=[];base_same={}
for target,path,added in paths:
 prior='' if added else git(target).decode()
 if not added:base_same[target]=prior.encode()==git(target,OLD)
 pieces.append(''.join(difflib.unified_diff(prior.splitlines(True),path.read_text().splitlines(True),fromfile='/dev/null' if added else 'a/'+target,tofile='b/'+target)))
checks['product_patch']={'targets':[x[0] for x in paths],'whole_equal':''.join(pieces)==(R4/'product.patch').read_text(),'incumbent_bases_equal':base_same}
pii=git('packages/spine/pii.py');patterns={}
for x in ast.parse(pii).body:
 if isinstance(x,ast.Assign) and isinstance(x.value,ast.Call):
  for t in x.targets:
   if isinstance(t,ast.Name) and t.id in ('PHONE','ALLOWED_PHONE'):patterns[t.id]=re.compile(ast.literal_eval(x.value.args[0]))
def hits(b):return [{'offset':m.start(),'line':b[:m.start()].count(b'\n')+1,'length':len(m.group())} for m in patterns['PHONE'].finditer(b) if not patterns['ALLOWED_PHONE'].search(m.group())]
checks['scanner']={'source_equal_r3_basis':pii==git('packages/spine/pii.py',OLD),'r3_SQL':hits(old.encode()),'r4_SQL':hits(new.encode()),'r4_handoff':hits((R4/'handoff.py').read_bytes()),'source':receipt('packages/spine/pii.py',pii,git=B),'scope':'AST literal extraction only; no project execution or full gate'}
prior_limit=int(re.search(r'::numeric<=(\d+)',old)[1]);checks['numeric_bound']={'replacement_present':'::numeric<=(2::numeric^31-1)' in new,'integer_math_equal':2**31-1==prior_limit,'postgres_evaluated':False}
checks['historical_functions_equal']={n:before[n]==after[n] for n in ['eh_receipt','eh_attempt_guard','eh_outbox_guard','eh_validate_capture','eh_stage_capture','eh_attempt_mirrors'] if n in before}
report=S/'doors/governed-cut-b-frozen-sql-ORDINARY-4645.md';receipts.append(receipt(report,report.read_bytes(),scope='original CONDITIONAL preserved'))
assert checks['MANIFEST-FINAL.json']['all_match'] and checks['INPUTS.json']['all_match'] and checks['whole_delta_equal'] and checks['product_patch']['whole_equal'] and all(checks['ddl_conservation'].values())
assert checks['sql_functions']['changed']==['eh_predecessor','eh_current_epoch','eh_episode_guard','eh_invalid_reason'] and checks['sql_functions']['added']==['eh_authority_actors','eh_predecessor_stage']
assert checks['numeric_bound']['integer_math_equal'] and not checks['scanner']['r4_SQL'] and not checks['scanner']['r4_handoff']
out=S/'doors/governed-cut-b-r4-sql-cure-ORDINARY-4645.audit.json';out.write_text(json.dumps({'base':B,'checks':checks,'receipts':receipts,'limits':'read/hash/AST/diff only; no source import or product runtime; identity checks are not substantive whole reads'},indent=2)+'\n')
print(json.dumps({'manifest':checks['MANIFEST-FINAL.json']['count'],'inputs':checks['INPUTS.json']['count'],'all_match':True,'functions':checks['sql_functions'],'ddl':checks['ddl_conservation'],'delta_equal':checks['whole_delta_equal'],'product_equal':checks['product_patch']['whole_equal'],'phone_hits':{k:checks['scanner'][k] for k in ['r3_SQL','r4_SQL','r4_handoff']},'bound':checks['numeric_bound'],'audit_sha256':sha(out.read_bytes())},indent=2))
