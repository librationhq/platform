*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,copy,hashlib,io,json,os,subprocess,sys,types,unittest
from unittest.mock import patch
R=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
O=Path(__file__).parent
BASE='ae19132e9342c684167a677b56b9b5387204d11e';HEAD='4345687966cc149979484ee284f62b080d3c0cf8'
P='packages/spine/tests/test_console_panel_sentences.py'
def git(*args):return subprocess.check_output(['git','-C',str(R),*args])
before=git('show',BASE+':'+P);after=git('show',HEAD+':'+P)
assert git('status','--short')==b''
assert git('diff','--name-only',BASE,HEAD).decode().splitlines()==[P]
oldast=ast.parse(before);newast=ast.parse(after)
oldfuncs={n.name:ast.dump(n,include_attributes=False) for n in ast.walk(oldast) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
newfuncs={n.name:ast.dump(n,include_attributes=False) for n in ast.walk(newast) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
assert all(newfuncs[k]==v for k,v in oldfuncs.items())
newtest='test_pending_LateDisposition_words_match_the_exact_docket'
assert set(newfuncs)-set(oldfuncs)=={newtest}
normalized=copy.deepcopy(newast)
normalized.body=[n for n in normalized.body if not (isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id=='LATE_DISPOSITION_PENDING')]
for n in normalized.body:
 if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id=='UNRULED_SURFACES':
  hits=[i for i,k in enumerate(n.value.keys) if ast.literal_eval(k)=='LateDisposition.tsx'];assert len(hits)==1;i=hits[0];n.value.keys.pop(i);n.value.values.pop(i)
 if isinstance(n,ast.ClassDef):n.body=[m for m in n.body if not(isinstance(m,ast.FunctionDef) and m.name==newtest)]
assert ast.dump(normalized,include_attributes=False)==ast.dump(oldast,include_attributes=False)
packet=(O.parents[1]/'makers/preflight-pending-words-source.txt').read_bytes();source=git('show',HEAD+':web/src/console/LateDisposition.tsx')
assert packet.split(b'\n\n',1)[1]==source
assert git('rev-parse','e9f0c061^{tree}')==git('rev-parse',HEAD+'^{tree}')
assert git('rev-parse',BASE+':web')==git('rev-parse',HEAD+':web')
assert git('rev-parse',BASE+':packages/spine/api')==git('rev-parse',HEAD+':packages/spine/api')
def module(name,body):
 m=types.ModuleType(name);m.__file__=str(R/P);sys.modules[name]=m;exec(compile(body,'git:'+name+':'+P,'exec'),m.__dict__);return m
# Existing unchanged guard reads its ordinary reference inputs. No direct sheet read by checker.
old=module('original_ae19132_guard',before)
stream=io.StringIO();res=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(old));(O/'red.txt').write_text(stream.getvalue())
assert res.testsRun==15 and len(res.failures)==2 and not res.errors
rednames=[str(t) for t,_ in res.failures];assert any('EVERY_console_surface' in n for n in rednames) and any('NO_UNRATIFIED_SENTENCE' in n for n in rednames)
# Final whole module via ordinary public unittest invocation, separate fresh interpreter.
p=subprocess.run([sys.executable,'-m','unittest','packages.spine.tests.test_console_panel_sentences','-v'],cwd=R,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(O/'final.txt').write_text(p.stdout);assert p.returncode==0
m=module('final_43456879_guard',after);text=source.decode();expected=m.LATE_DISPOSITION_PENDING
assert len(expected)==93 and tuple(m.human_strings(text))==expected
case=m.TheRuledSurfacesHaveNoOTHERSentences;native=m.source
controls=[]
def run_method(name,method,replacements=None,extra=None,want_pass=False):
 def src(n):return replacements[n] if replacements and n in replacements else native(n)
 with patch.object(m,'source',side_effect=src):
  ctx=patch.object(m,*extra) if extra else None
  if ctx:ctx.start()
  try:
   try:getattr(case(method),method)()
   except (AssertionError,FileNotFoundError) as e:passed=False;reason=str(e)
   else:passed=True;reason='passed'
  finally:
   if ctx:ctx.stop()
 assert passed==want_pass,(name,passed,reason)
 controls.append(dict(name=name,expected='pass' if want_pass else 'refusal',actual='pass' if passed else 'refusal',diagnostic=reason[:600]))
run_method('exact_current_source',newtest,want_pass=True)
anchor='<h3>Audience history</h3>'
changes={
 'add_scanned_unit':text.replace(anchor,anchor+'<p>Fictional pending wording added.</p>',1),
 'remove_scanned_unit':text.replace(anchor,'',1),
 'reword_scanned_unit':text.replace(anchor,'<h3>Fictional revised history</h3>',1),
 'duplicate_scanned_unit':text.replace(anchor,anchor+anchor,1),
 'reorder_scanned_units':text.replace('<h3>Audience history</h3>','<h3>SWAP_SENTINEL</h3>',1).replace('<h3>Work-order history</h3>','<h3>Audience history</h3>',1).replace('<h3>SWAP_SENTINEL</h3>','<h3>Work-order history</h3>',1),
}
for name,body in changes.items():
 assert body!=text and tuple(m.human_strings(body))!=expected
 run_method(name,newtest,{'LateDisposition.tsx':body})
run_method('stale_literal_docket',newtest,extra=('LATE_DISPOSITION_PENDING',expected+('Fictional obsolete unit.',)))
run_method('missing_surface_existing_census','test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW',extra=('console_surfaces',lambda:[n for n in m.console_surfaces_original() if n!='LateDisposition.tsx'])) if False else None
names=m.console_surfaces()
run_method('stale_surface_entry_existing_census','test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW',extra=('console_surfaces',lambda:[n for n in names if n!='LateDisposition.tsx']))
run_method('new_undocketed_surface_existing_census','test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW',extra=('console_surfaces',lambda:names+['FictionalFuture.tsx']))
run_method('pending_entry_removed_existing_census','test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW',extra=('UNRULED_SURFACES',{k:v for k,v in m.UNRULED_SURFACES.items() if k!='LateDisposition.tsx'}))
run_method('old_ruled_surface_prose_still_refused','test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE',{'Quarantine.tsx':native('Quarantine.tsx')+'\nconst Fictional = () => <p>Fictional new wording.</p>\n'})
run_method('old_shell_docket_stale_still_refused','test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE',extra=('SHELL_DOCKET',m.SHELL_DOCKET|{'Fictional obsolete shell wording.'}))
# Known residuals: demonstrate unchanged scan scope without changing product bytes.
residual=[]
for name,body in [('unscanned_branch_error',text.replace('Read unavailable. Obligations are unknown.','Fictional branch wording changed.',1)),('unsupported_title_attribute',text.replace('className="holds"','className="holds" title="Fictional extra tooltip."',1)),('whitespace_normalization',text.replace('Audience history','Audience   history',1))]:
 assert body!=text
 same=tuple(m.human_strings(body))==expected
 residual.append(dict(name=name,unchanged_scan=same));assert same
 run_method('residual_'+name,newtest,{'LateDisposition.tsx':body},want_pass=True)
meta=dict(base=BASE,head=HEAD,delta=git('diff','--numstat',BASE,HEAD).decode(),old_function_count=len(oldfuncs),old_test_names=sorted(n for n in oldfuncs if n.startswith('test_')),new_function_names=sorted(set(newfuncs)-set(oldfuncs)),normalized_ast_equal=True,all_old_functions_ast_equal=True,old_ruled_surfaces=old.ruled_surfaces(),new_ruled_surfaces=m.ruled_surfaces(),ruled_scan_count=sum(len(m.human_strings(native(n))) for n in m.ruled_surfaces()),shell_docket_size=len(m.SHELL_DOCKET),pending_units=len(expected),unique_pending_units=len(set(expected)),packet_lines=len(packet.splitlines()),source_lines=len(source.splitlines()),packet_source_byte_equal=True,product_web_tree=git('rev-parse',HEAD+':web').decode().strip(),replay_tree=git('rev-parse',HEAD+'^{tree}').decode().strip(),red_test_count=res.testsRun,red_failures=rednames,red_synthetic_result_exit=0 if res.wasSuccessful() else 1,final_exit=p.returncode,controls=controls,residuals=residual,status=git('status','--short').decode())
(O/'audit.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))
