*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Stdlib-only source assembly/AST/hash census. Never imports project code."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

P=Path(__file__).parent
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
BASE='14b3fe70a8834d972f98f9b32bd65a2f547e73bd'
OLD='d60e87e88f2f414c485edeb9d541c4aba7f7c896'
def git(path,base=BASE):
    return subprocess.check_output(['git','-C',str(W),'show',base+':'+path])
def sha(data):return hashlib.sha256(data).hexdigest()
def receipt(path,data,**extra):return {'path':str(path),'bytes':len(data),'sha256':sha(data),**extra}
parts=['01-foundation.sql','02-authority.sql','03-artifacts.sql','04-proof-capture.sql','05-episodes.sql',
       '06-attempts.sql','07-outbox-permits.sql','08-mirrors.sql','09-proof-guards.sql',
       '11-existing-source-checks.sql','10-registration.sql']
full='\n'.join((P/name).read_text() for name in parts)
(P/'0127_governed_emergency_handoff.sql').write_text(full)
paths={
 'db/migrations/0127_governed_emergency_handoff.sql':'0127_governed_emergency_handoff.sql',
 'packages/spine/triage/handoff.py':'handoff.py',
 'packages/spine/api/console_api.py':'console_api.candidate.py.txt',
 'packages/spine/statespec/model.py':'statespec-model.candidate.py.txt',
 'packages/spine/store/fold.py':'fold.candidate.py.txt',
 'verifier/EXPORT_FORMAT.md':'EXPORT_FORMAT.candidate.md'}
(P/'console_api.candidate.py.txt').write_bytes(git('packages/spine/api/console_api.py')+b'\n\n'+(P/'console_api.additions.txt').read_bytes())
patchnames=['migration.patch','handoff.patch','console_api.patch','statespec.patch','fold.patch','export.patch']
patches=[];checks=[];inputs=[]
for (target,candidate),patchname in zip(paths.items(),patchnames):
    new=(P/candidate).read_text()
    added=target in ('db/migrations/0127_governed_emergency_handoff.sql','packages/spine/triage/handoff.py')
    old='' if added else git(target).decode()
    if not added:
        inputs.append(receipt(target,old.encode(),git=BASE,read_scope='whole candidate basis and conservation'))
        assert git(target,OLD)==old.encode(), target
    patch=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='/dev/null' if added else 'a/'+target,tofile='b/'+target))
    (P/patchname).write_text(patch);patches.append(patch)
    if target.endswith('.py'):
        tree=ast.parse(new,filename=target);compile(tree,target,'exec')
        if old:
            prior=ast.parse(old)
            oldmethods={n.name:ast.dump(n,include_attributes=False) for n in prior.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
            newmethods={n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
            assert all(newmethods[name]==code for name,code in oldmethods.items()),target
        checks.append({'candidate':candidate,'ast_and_compile_only':'PASS','old_top_level_functions_classes_unchanged':not added})
(P/'product.patch').write_text(''.join(patches))
testpath='packages/spine/tests/test_governed_handoff.py'
raw=git(testpath);assert len(raw)==125683 and sha(raw)=='a741c368b8b8c681e79309162ca12e2d6c401a9daa78303735e262535a65822e'
assert raw.startswith(git(testpath,OLD))
newtest=raw.decode()+(P/'additional-witnesses.PROPOSED.py.txt').read_text()
tree=ast.parse(newtest,filename=testpath);compile(tree,testpath,'exec')
methods=lambda source:[n.name+'.'+m.name for n in ast.parse(source).body if isinstance(n,ast.ClassDef) for m in n.body if isinstance(m,ast.FunctionDef) and m.name.startswith('test_')]
assert len(methods(raw.decode()))==58
assert len(methods(newtest))==60
(P/'additional-witnesses.PROPOSED.patch').write_text(''.join(difflib.unified_diff(raw.decode().splitlines(True),newtest.splitlines(True),fromfile='a/'+testpath,tofile='b/'+testpath)))
inputs.append(receipt(testpath,raw,git=BASE,read_scope='whole AST identity; latest195 lines and targeted predecessor fixture bodies read; no import/test'))
# New dedicated helper source fixture is only proposed. No merged test candidate is written.
checks.append({'candidate':'additional-witnesses.PROPOSED.py.txt','ast_and_compile_only':'PASS','base_test_methods':58,'proposed_methods':methods(newtest)[58:],'base_prefix_exact':True})
protected=['packages/spine/worker.py','packages/spine/triage/release.py','packages/spine/paging.py',
 'packages/spine/triage/handoff_fake.py','packages/spine/tests/test_governed_handoff_races.py',
 'db/apply_harness.py','packages/spine/tests/test_migrations.py','packages/spine/tests/test_tenant_coherence.py',
 'packages/spine/tests/sqltext.py','packages/spine/tests/db_util.py']
for path in protected:
    data=git(path);assert data==git(path,OLD),path
    inputs.append(receipt(path,data,git=BASE,read_scope='identity/conservation; targeted reads only unless documented in HANDOFF'))
# Independent text census with strings/dollar bodies preserved, matching the incumbent strip convention.
def uncomment(s):
    out=[];i=0
    while i<len(s):
        if s[i] in "'\"":
            end=i+1;q=s[i]
            while end<len(s):
                if s[end]==q:
                    if end+1<len(s) and s[end+1]==q:end+=2;continue
                    end+=1;break
                end+=1
            out.append(s[i:end]);i=end
        elif s[i]=='$' and (m:=re.match(r'\$[A-Za-z_0-9]*\$',s[i:])):
            tag=m[0];end=s.find(tag,i+len(tag));end=len(s) if end<0 else end+len(tag)
            out.append(s[i:end]);i=end
        elif s.startswith('--',i):
            end=s.find('\n',i);i=len(s) if end<0 else end
        elif s.startswith('/*',i):
            level=1;i+=2
            while i<len(s) and level:
                if s.startswith('/*',i):level+=1;i+=2
                elif s.startswith('*/',i):level-=1;i+=2
                else:i+=1
        else:out.append(s[i]);i+=1
    return ''.join(out)
files=subprocess.check_output(['git','-C',str(W),'ls-tree','-r','--name-only',BASE,'db/migrations']).decode().splitlines()
files=[f for f in files if f.endswith('.sql')];assert len(files)==126
oldsql=[]
for path in files:
    data=git(path);assert data==git(path,OLD),path
    oldsql.append(data.decode());inputs.append(receipt(path,data,git=BASE,read_scope='immutable hash receipt and lexical census only'))
def count(sqls):
    joined='\n'.join(sqls);stripped='\n'.join(map(uncomment,sqls))
    pairs=re.findall(r'ALTER\s+TABLE\s+(spine\.\w+)\s+ENABLE\s+ALWAYS\s+TRIGGER\s+(\w+)',stripped,re.I)
    return {'migration_files':len(sqls),'always_raw':len(re.findall(r'ENABLE\s+ALWAYS\s+TRIGGER',joined,re.I)),
      'always_comment_stripped':len(re.findall(r'ENABLE\s+ALWAYS\s+TRIGGER',stripped,re.I)),
      'always_literal_statements':len(pairs),'always_distinct_literal_pairs':len(set(pairs)),
      'rls_enable_comment_stripped':len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',stripped,re.I)),
      'rls_force_comment_stripped':len(re.findall(r'FORCE\s+ROW\s+LEVEL\s+SECURITY',stripped,re.I))}
before=count(oldsql);after=count(oldsql+[full]);assert before['always_comment_stripped']==67 and before['rls_enable_comment_stripped']==56
census={'meaning':'source text only, independently reimplemented lexical scan; no incumbent test/helper execution, SQL parse or live catalogue',
 'before':before,'candidate':after,'new_migration':count([full]),
 'new_tables':re.findall(r'CREATE TABLE\s+(spine\.\w+)',uncomment(full),re.I),
 'new_functions':re.findall(r'CREATE FUNCTION\s+(spine\.\w+)',uncomment(full),re.I),
 'new_triggers':len(re.findall(r'CREATE(?:\s+CONSTRAINT)?\s+TRIGGER',uncomment(full),re.I)),
 'live_catalogue':'UNMEASURED; no tenant-coherence/census test edits supplied'}
assert len(census['new_tables'])==8
assert not re.search(r'\bSELECT\b[^;]*\bINTO\s+[a-z_"]',uncomment(full),re.I),'SELECT INTO scan'
(P/'STATIC-CENSUS.json').write_text(json.dumps(census,indent=2)+'\n')
(P/'STATIC-CHECKS.json').write_text(json.dumps({'base':BASE,'checks':checks,'old_migrations_unchanged':126,
 'product_patch_targets':list(paths),'protected_paths':protected,'no_project_execution':True,
 'sql_parser_or_runtime':'NOT RUN'},indent=2)+'\n')
# Preserve original INPUTS.json as historical7568 receipt; add exact current source identities separately.
for path in ['db/migrations/0047_the_hardening_stops_naming_its_schema.sql','db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql','db/migrations/0120_the_page_lane.sql']:
    for r in inputs:
        if r['path']==path:r['read_scope']='whole or targeted substantive source read plus immutable census'
S=P.parents[1]
for path in [S/'briefs/governed-cut-b-corrected-source-4650.md',
 S/'makers/governed-handoff-CONTRACT-4650.md',S/'makers/governed-handoff-cut-b-witnesses-4650-r2/SOURCE-INTERFACES.md',
 S/'makers/governed-handoff-cut-b-4650-r2/GUARD-DESIGN.md',S/'makers/governed-handoff-cut-b-4650-r2/TRANSITION-CORRECTION.md',
 S/'doors/governed-cut-b-later-witness-ORDINARY-4651.md']:
    inputs.append(receipt(path,path.read_bytes(),read_scope='authority/read; no mutation'))
(P/'INPUTS-FINAL.json').write_text(json.dumps(inputs,indent=2)+'\n')
print(json.dumps({'static':checks,'census_before':before,'census_candidate':after,'new_functions':len(census['new_functions']),
                 'new_triggers':census['new_triggers'],'input_receipts':len(inputs),'product_patch_sha256':sha((P/'product.patch').read_bytes())},indent=2))
