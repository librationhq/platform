*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,ast,collections
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');O=Path(__file__).parent;S=O.parent.parent
BASE='4189f0503a713be01b0b48aacf3edc07e03606cc';MID='460d809779469c7c66215981dcb2f3e550d1185c';HEAD='95f6558528d88e343dffd000bc9443a0e58533f5'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def sha(b):return hashlib.sha256(b).hexdigest()
def read(ref,p):return git('show',ref+':'+p)
def functions(data):
 text=data.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
 return {n.name:(''.join(lines[n.lineno-1:n.end_lineno]),n) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
assert git('rev-parse','HEAD').decode().strip()==HEAD
oldmig=git('ls-tree','-r','--name-only',BASE,'db/migrations').decode().splitlines();oldmig=[x for x in oldmig if x.endswith('.sql')];assert len(oldmig)==125
assert all(read(BASE,p)==read(HEAD,p) for p in oldmig)
api='packages/spine/api/console_api.py';a=functions(read(BASE,api));b=functions(read(HEAD,api));assert set(a)==set(b);changed=[x for x in a if a[x][0]!=b[x][0]];assert changed==['_conn'];assert a['_a_refusal'][0]==b['_a_refusal'][0]
mid=functions(read(MID,api));assert [x for x in mid if mid[x][0]!=b[x][0]]==['_conn'];migration='db/migrations/0126_stored_terminal_holds.sql';assert read(MID,migration)==read(HEAD,migration)
fixture=[]
for p in ('packages/spine/tests/test_lifecycle.py','packages/spine/tests/test_terminal_organ.py'):
 def methods(data):
  lines=data.decode().splitlines(keepends=True);tree=ast.parse(data)
  return {n.name:(''.join(lines[n.lineno-1:n.end_lineno]),n) for cls in tree.body if isinstance(cls,ast.ClassDef) for n in cls.body if isinstance(n,ast.FunctionDef)}
 before=methods(read(BASE,p));after=methods(read(HEAD,p));assert before.keys()==after.keys();changedmethods=[n for n in before if before[n][0]!=after[n][0]];assert len(changedmethods)==1
 name=changedmethods[0]
 def assertions(n):return collections.Counter(ast.dump(x,include_attributes=False) for x in ast.walk(n) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr.startswith('assert'))
 oldassert=assertions(before[name][1]);newassert=assertions(after[name][1]);assert not(oldassert-newassert)
 assert read(MID,p)==read(HEAD,p)
 fixture.append(dict(path=p,changed_method=name,old_assertions_preserved=sum(oldassert.values()),unchanged_methods=len(before)-1,test_methods=sum(n.startswith('test_') for n in before)))
protected=['packages/spine/tests/test_suite_integrity.py','packages/spine/tests/test_console_holds.py','packages/spine/tests/test_confession.py','packages/spine/tests/test_console_lexicon.py','packages/spine/tests/test_console_design.py','packages/spine/tests/test_console_panel_sentences.py','packages/spine/tests/test_readability_floor.py','packages/spine/tests/db_util.py']
assert all(read(BASE,p)==read(HEAD,p) for p in protected)
newtests={}
for p in ('packages/spine/tests/test_store_terminal_holds.py','packages/spine/tests/test_store_hold_api.py','packages/spine/tests/test_store_hold_upgrade.py'):
 tree=ast.parse(read(HEAD,p));cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and any(isinstance(x,ast.FunctionDef) and x.name=='setUpClass' for x in n.body));setup=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='setUpClass');calls=sorted((x for x in ast.walk(setup) if isinstance(x,ast.Call)),key=lambda n:(n.lineno,n.col_offset));start=next(x.lineno for x in calls if isinstance(x.func,ast.Attribute) and x.func.attr=='start_db');cleanup=next(x.lineno for x in calls if isinstance(x.func,ast.Attribute) and x.func.attr=='addClassCleanup');assert cleanup<start;newtests[p]=dict(methods=sum(isinstance(x,ast.FunctionDef) and x.name.startswith('test_') for x in cls.body),direct_start=True,cleanup_before_start=True)
input_audit=[];maker=S/'makers/store-terminal-fence-MAKER-4650.md';body=maker.read_bytes();assert len(body)==28223 and sha(body)=='ad05825f9f76963fc8062d2895f6cd7bc535facd6533588300b0b8b5eddde20a';assert sha(body[:22481])=='bcdb4b016863bbbd795ed64c76ae8ac851dc3a49f898727a84e5ebe6690bf83b'
for manifest in (S/'makers/store-terminal-fence-MAKER-4650-artifacts/artifact-manifest.json',S/'makers/store-terminal-fence-MAKER-4650-artifacts/api-cure/artifact-manifest.json'):
 entries=json.loads(manifest.read_bytes())
 for e in entries:
  body=Path(e['path']).read_bytes();assert len(body)==e['bytes'] and sha(body)==e['sha256'],e['path']
 input_audit.append(dict(manifest=str(manifest),sha256=sha(manifest.read_bytes()),verified_payload_count=len(entries)))
report=dict(source=HEAD,base=BASE,intermediate=MID,old_migrations_identical=len(oldmig),only_changed_top_level_api_function=changed,unchanged_top_level_api_functions=len(a)-1,fixtures=fixture,new_test_ownership=newtests,protected_sources_unchanged=protected,migration_sha256=sha(read(HEAD,migration)),input_integrity=input_audit,numstat=git('diff','--numstat',BASE,HEAD).decode())
(O/'source-audit.json').write_text(json.dumps(report,indent=2)+'\n');(O/'source.diff').write_bytes(git('diff',BASE,HEAD));print(json.dumps(report,indent=2))
