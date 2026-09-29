*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast, hashlib, json, re, subprocess
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
P=S/'makers/governed-handoff-cut-b-4650-r3'
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
BASE='14b3fe70a8834d972f98f9b32bd65a2f547e73bd'
O=S/'doors/governed-cut-b-frozen-sql-ORDINARY-4645.audit.json'
def git(*args): return subprocess.check_output(['git','--no-optional-locks','-C',str(W),*args])
def receipt(path,data,scope): return {'path':str(path),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'scope':scope}
checks={}; receipts=[]
for filename,kind in [('MANIFEST-FINAL.json','files'),('INPUTS-FINAL.json',None)]:
    raw=(P/filename).read_bytes(); receipts.append(receipt(P/filename,raw,'identity manifest read'))
    doc=json.loads(raw); entries=doc[kind] if kind else doc; outcomes=[]
    for entry in entries:
        data=git('show',entry['git']+':'+entry['path']) if 'git' in entry else Path(entry['path']).read_bytes()
        actual=receipt(entry['path'],data,'hash verification only; not a substantive read claim')
        actual['identity_matches']=len(data)==entry['bytes'] and actual['sha256']==entry['sha256']
        if 'git' in entry: actual['git']=entry['git']
        outcomes.append(actual)
    checks[filename]={'count':len(outcomes),'all_match':all(x['identity_matches'] for x in outcomes),'entries':outcomes}
parts=['01-foundation.sql','02-authority.sql','03-artifacts.sql','04-proof-capture.sql','05-episodes.sql','06-attempts.sql','07-outbox-permits.sql','08-mirrors.sql','09-proof-guards.sql','11-existing-source-checks.sql','10-registration.sql']
assembled=(P/'0127_governed_emergency_handoff.sql').read_bytes()
checks['assembly']={'order':parts,'equal':b'\n'.join((P/p).read_bytes() for p in parts)==assembled,'lines':len(assembled.splitlines())}
patch=(P/'product.patch').read_text(); checks['patch_paths']=re.findall(r'^\+\+\+ b/(.+)$',patch,re.M)
checks['old_migrations_not_in_patch']=not any(p.startswith('db/migrations/') and not p.startswith('db/migrations/0127_') for p in checks['patch_paths'])
checks['new_objects']={label:len(re.findall(pattern,assembled.decode(),re.M|re.I)) for label,pattern in {'tables':r'^CREATE TABLE ','functions':r'^CREATE FUNCTION ','explicit_triggers':r'^CREATE (?:CONSTRAINT )?TRIGGER '}.items()}
pii=git('show',BASE+':packages/spine/pii.py'); receipts.append(receipt('packages/spine/pii.py',pii,'whole AST for literal pattern extraction; substantive predicate lines45-105 and115-175'))
tree=ast.parse(pii); patterns={}
for node in tree.body:
    if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ('PHONE','ALLOWED_PHONE'):
        patterns[node.targets[0].id]=re.compile(ast.literal_eval(node.value.args[0]))
hits=[]
for hit in patterns['PHONE'].finditer(assembled):
    if not patterns['ALLOWED_PHONE'].search(hit.group()): hits.append({'line':assembled[:hit.start()].count(b'\n')+1,'start_byte':hit.start(),'bytes':len(hit.group()),'classification':'numeric code constant; matched forbidden phone shape, value omitted'})
checks['extracted_phone_pattern']={'project_imported_or_executed':False,'source_gate_run':False,'hits':hits}
extra=[S/'briefs/governed-cut-b-frozen-sql-review-4645.md',P/'HANDOFF.md',P/'INVARIANTS-AND-REMAINING.md',P/'STATIC-ATTEMPTS.md',P/'0127_governed_emergency_handoff.sql',P/'product.patch',P/'handoff.py',S/'makers/governed-handoff-CONTRACT-4650.md',S/'makers/governed-handoff-cut-b-4650-r2/GUARD-DESIGN.md',S/'makers/governed-handoff-cut-b-4650-r2/TRANSITION-CORRECTION.md',S/'makers/governed-handoff-cut-b-witnesses-4650-r2/SOURCE-INTERFACES.md']
for p in extra: receipts.append(receipt(p,p.read_bytes(),'whole SQL/fragments and stated prose read; Python/patch boundary only as report specifies'))
for path in ['db/migrations/0002_the_claims_become_testable.sql','db/migrations/0035_the_ri_hardening_becomes_a_law.sql','db/migrations/0047_the_hardening_stops_naming_its_schema.sql','db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql','db/migrations/0092_the_seat_gets_a_witnessed_name.sql','db/migrations/0116_the_role_that_rls_binds.sql','db/migrations/0120_the_page_lane.sql','packages/spine/paging.py','packages/spine/store/fold.py']:
    try: data=git('show',BASE+':'+path)
    except subprocess.CalledProcessError: continue
    r=receipt(path,data,'incumbent source binding; substantive ranges specified in report');r['git']=BASE;receipts.append(r)
result={'base':BASE,'checks':checks,'additional_receipts':receipts,'limitations':'Read/hash/AST only. No SQL parse/apply/runtime, project import or tests; no source mutation. Pattern extraction is not a source gate pass/fail run.'}
O.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'audit_path':str(O),'audit_sha256':hashlib.sha256(O.read_bytes()).hexdigest(),'manifest_count':checks['MANIFEST-FINAL.json']['count'],'manifest_match':checks['MANIFEST-FINAL.json']['all_match'],'input_count':checks['INPUTS-FINAL.json']['count'],'input_match':checks['INPUTS-FINAL.json']['all_match'],'assembly':checks['assembly'],'paths':checks['patch_paths'],'objects':checks['new_objects'],'phone_hits':hits},indent=2))
