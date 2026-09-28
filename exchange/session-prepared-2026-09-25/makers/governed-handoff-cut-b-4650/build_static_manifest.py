*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Scratch-only static packaging. No project imports or candidate execution."""
from pathlib import Path
import ast,difflib,hashlib,json,re,subprocess
ROOT=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
OUT=Path(__file__).parent
BASE='76ba356a48290a665aaa9a988f574b219e00e9ba'
inputs=[]
def git(path,ref=BASE):
 b=subprocess.check_output(['git','show',ref+':'+path],cwd=ROOT)
 inputs.append({'ref':ref,'path':path,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
 return b.decode()
def patch(path,old,new,name):
 (OUT/name).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+path,tofile='b/'+path)))
 return new
def stripped(s):
 # Independent lexical scan with the source instrument's quoted-body semantics.
 tokens=[];i=0
 while i<len(s):
  start=i
  if s[i] in "'\"":
   q=s[i];i+=1
   while i<len(s):
    if s[i]==q:
     i+=1
     if i<len(s) and s[i]==q:i+=1;continue
     break
    i+=1
   tokens.append(s[start:i])
  elif s[i]=='$' and (m:=re.match(r'\$[A-Za-z_0-9]*\$',s[i:])):
   tag=m.group();end=s.find(tag,i+len(tag));i=len(s) if end<0 else end+len(tag);tokens.append(s[start:i])
  elif s.startswith('--',i):
   end=s.find('\n',i);i=len(s) if end<0 else end
  elif s.startswith('/*',i):
   depth=1;i+=2
   while i<len(s) and depth:
    if s.startswith('/*',i):depth+=1;i+=2
    elif s.startswith('*/',i):depth-=1;i+=2
    else:i+=1
  else:tokens.append(s[i]);i+=1
 return ''.join(tokens)
paths=subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'db/migrations'],cwd=ROOT,text=True).splitlines()
oldsql=[git(x) for x in paths if x.endswith('.sql')]
newsql=(OUT/'0127_governed_emergency_handoff.sql').read_text()
def census(corpus):
 clean=[stripped(s) for s in corpus]
 pairs=re.findall(r'ALTER\s+TABLE\s+([a-z_.]+)\s+ENABLE\s+ALWAYS\s+TRIGGER\s+([a-z_]+)', '\n'.join(clean),re.I)
 return {'migrations':len(corpus),'always_raw':sum(len(re.findall(r'ENABLE\s+ALWAYS\s+TRIGGER',s,re.I)) for s in corpus),'always_stripped':sum(len(re.findall(r'ENABLE\s+ALWAYS\s+TRIGGER',s,re.I)) for s in clean),'rls_raw':sum(len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',s,re.I)) for s in corpus),'rls_stripped':sum(len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',s,re.I)) for s in clean),'literal_statements':len(pairs),'distinct_pairs':len(set(pairs))}
c0,c1=census(oldsql),census(oldsql+[newsql])
(OUT/'static-census.json').write_text(json.dumps({'method':'independent lexical scan; no project import/test; no live catalogue','base':c0,'draft':c1,'catalogue':'UNMEASURED'},indent=2)+'\n')
old=git('packages/spine/api/console_api.py');new=old+'\n\n'+(OUT/'console_api.additions.txt').read_text();patch('packages/spine/api/console_api.py',old,new,'console_api.patch');ast.parse(new)
old=git('packages/spine/statespec/model.py');new=old.replace('CLOSED_LITERALS = frozenset({','CLOSED_LITERALS = frozenset({\n    # PR81/82: fictional governed-handoff/v1 schema additions only.\n    "emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked",\n    "redirect.handoff_progress",',1);patch('packages/spine/statespec/model.py',old,new,'statespec.patch');ast.parse(new)
old=git('packages/spine/store/fold.py');new=old.replace('HUMAN_ACT_LITERALS = frozenset({','HUMAN_ACT_LITERALS = frozenset({\n    # PR81/82: SQL producer attributes these standing-authority acts.\n    "emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked",',1);patch('packages/spine/store/fold.py',old,new,'fold.patch');ast.parse(new)
old=git('verifier/EXPORT_FORMAT.md');new=old+'''\n\n### Fictional emergency-handoff payload version (0127 candidate)\n\n`emergency-handoff/v1` is a payload schema, not a new export envelope.\nThe three existing arrays, canonical event bytes and shipped verifier contract\nremain unchanged. Artifact ratification/revocation are card-free tenant-scoped\nfacts; handoff progress and the `governed_staff_fake` contact variant carry a\ncard. An incumbent member-web contact has no governed schema or variant.\n\nThe export-bound predecessor identity is tenant + sequence + row hash.\nEvent and staging UUIDs are transport correlations, not separately signed\nidentity. A committed artifact plus staged fact is not sealed approval; usable\nauthority additionally requires one exact matching sealed human ratification\nfact. GET `proof_status` reports pending, sealed or refused independently of\nstored validity. Sealed here means local chain binding, not external anchoring.\n\nThe generic verifier checks its existing integrity contract. It does not certify\noperator authority, v1 semantic correctness, fake receipt authenticity, human\nacknowledgment or physical delivery. Those require the separately enumerated\nsemantic and process witnesses. No new real-provider or institutional promise.\n''';patch('verifier/EXPORT_FORMAT.md',old,new,'export.patch')
old=git('packages/spine/tests/test_migrations.py');new=old.replace('GLOBAL_TABLES = {','GLOBAL_TABLES = {\n    # PR83: immutable global provisional version data, no tenant/person rows.\n    "spine.emergency_handoff_settings",',1)
new=new.replace('ALLOWED_WEAKENINGS: dict[str, list[str]] = {','ALLOWED_WEAKENINGS: dict[str, list[str]] = {\n    # PR83: emergency_handoff page subject and two exact artifact card-free acts.\n    # Paired db/apply_harness.py probes: named="card_scope",\n    # named="eh_artifact_event_shape", named="pages_subject_kind_check".\n    # Ordered DROP acts: events.card_scope, then pages.pages_subject_kind_check.\n    "0127": ["DROP CONSTRAINT", "DROP CONSTRAINT"],',1)
new=new.replace('KNOWN_WIDENINGS = {','KNOWN_WIDENINGS = {\n    ("0127", "spine.pages.subject_kind", "0121", ("emergency_handoff",)),',1)
new=new.replace('for s in stripped), 67,',f'for s in stripped), {c1["always_stripped"]},').replace('re.IGNORECASE)) for s in stripped), 56,',f're.IGNORECASE)) for s in stripped), {c1["rls_stripped"]},')
new=new.replace('TRIGGER` is the STRENGTHENING this corpus uses 67 times',f'TRIGGER` is the STRENGTHENING this corpus uses {c1["always_stripped"]} times').replace('SECURITY` is what L2 REQUIRES on every non-global table, 56',f'SECURITY` is what L2 REQUIRES on every non-global table, {c1["rls_stripped"]}')
new=new.replace('    # Both are anchored in',f'    # PR83 draft static remeasure: {c1["always_stripped"]} ALWAYS / {c1["rls_stripped"]} RLS; no live catalogue claim.\n    # Both are anchored in',1)
new=new.replace('        this paragraph and the assertions below describe the current corpus.',f'''        this paragraph described that dated corpus.
        PR83 draft static remeasure: {c1['always_stripped']} stripped / {c1['always_raw']} raw ALWAYS,
        {c1['literal_statements']} literal statements / {c1['distinct_pairs']} distinct pairs; {c1['rls_stripped']} stripped /
        {c1['rls_raw']} raw ENABLE RLS. Independent lexical scan, no project execution.
        Live catalogue totals and test_tenant_coherence expectations remain
        UNMEASURED; these source anchors must not be cited as catalogue results.''')
patch('packages/spine/tests/test_migrations.py',old,new,'migrations-instrument.patch');ast.parse(new)
old=git('db/apply_harness.py');new=old.replace('GLOBALS = {','GLOBALS = {\n    # PR83: immutable global provisional configuration, no tenant/person rows.\n    "spine.emergency_handoff_settings",',1)
new=new.replace('"classes admitted (the high-need arm under his \'Both, "','"classes were the historical0121 set (the high-need arm under his \'Both, "')
needle='        print("db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL")'
assert new.count(needle)==1
new=new.replace(needle,(OUT/'apply_harness.additions.py.txt').read_text()+needle)
patch('db/apply_harness.py',old,new,'apply_harness.patch');ast.parse(new)
old=git('packages/spine/tests/test_governed_handoff.py','c13bb387');new=old+(OUT/'test_governed_handoff.append.py.txt').read_text();ast.parse(new);patch('packages/spine/tests/test_governed_handoff.py',old,new,'witnesses.patch')
(OUT/'test_governed_handoff.candidate.py.txt').write_text(new)
ast.parse((OUT/'handoff.py').read_text())
(OUT/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
(OUT/'static-checks.json').write_text(json.dumps({'python_AST':'parsed final handoff, appended test, console, statespec, fold, migration test, harness text without imports','cut_a_prefix_byte_equal':new.encode().startswith(old.encode()),'cut_a_prefix_bytes':len(old.encode()),'runtime':'NOT RUN','sql_server_parse':'NOT RUN','new_table_count':len(re.findall(r'CREATE TABLE\s+spine\.',newsql)),'select_into_pattern_hits':re.findall(r'\bSELECT\b[^;]*\bINTO\s+[a-z_\"]',stripped(newsql),re.I)},indent=2)+'\n')
print(json.dumps({'baseline':c0,'draft':c1,'input_receipts':len(inputs)},indent=2))
