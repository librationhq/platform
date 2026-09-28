*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast, subprocess, hashlib,json
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform'); base='dc2c34fe22d807a50fc1367cbfa1d1ba46203f83'
def old(p):return subprocess.check_output(['git','-C',str(w),'show',base+':'+p]).decode()
def cls(s,name):return next(n for n in ast.parse(s).body if isinstance(n,ast.ClassDef) and n.name==name)
p='packages/spine/tests/test_lifecycle.py';before=old(p);after=(w/p).read_text();bc=cls(before,'Lifecycle');ac=cls(after,'Lifecycle')
bm={n.name:n for n in bc.body if isinstance(n,ast.FunctionDef)};am={n.name:n for n in ac.body if isinstance(n,ast.FunctionDef)};assert bm.keys()==am.keys()
unchanged=[]
for name,node in bm.items():
 if name=='setUpClass':continue
 assert ast.get_source_segment(before,node)==ast.get_source_segment(after,am[name]),name
 assert ast.dump(node,include_attributes=False)==ast.dump(am[name],include_attributes=False),name
 unchanged.append(name)
helper=next(n for n in ast.parse(after).body if isinstance(n,ast.FunctionDef) and n.name=='initialize_lifecycle')
assert [ast.dump(n,include_attributes=False) for n in bm['setUpClass'].body[1:]]==[ast.dump(n,include_attributes=False) for n in helper.body]
bl=before.splitlines(keepends=True);al=after.splitlines(keepends=True)
oldbody=''.join(bl[bm['setUpClass'].body[1].lineno-1:bm['setUpClass'].end_lineno]);newbody=''.join(al[helper.body[0].lineno-1:helper.end_lineno])
expected=''.join(line[4:] if line.strip() else line for line in oldbody.splitlines(keepends=True));assert expected==newbody
assert len(am['setUpClass'].body)==2
assert ast.unparse(am['setUpClass'].body[0])=='db_util.start_db()'
assert ast.unparse(am['setUpClass'].body[1])=='initialize_lifecycle(cls)'
p='packages/spine/tests/test_writer_order.py';oldwriter=old(p);newwriter=(w/p).read_text()
assert newwriter==oldwriter.replace('        lifecycle_fixture.Lifecycle.setUpClass.__func__(cls)','        db_util.start_db()\n        lifecycle_fixture.initialize_lifecycle(cls)',1)
setup=next(n for n in cls(newwriter,'WriterOrder').body if isinstance(n,ast.FunctionDef) and n.name=='setUpClass')
assert ast.unparse(setup.body[0])=='cls.addClassCleanup(db_util.stop_db)'
assert ast.unparse(setup.body[1])=='db_util.start_db()'
assert ast.unparse(setup.body[2])=='lifecycle_fixture.initialize_lifecycle(cls)'
production=['compose.py','draft.py','lifecycle.py','locking.py','reassess.py']
for filename in production:
 p='packages/spine/notify/'+filename;assert (w/p).read_text()==old(p)
for p in ['ARCHITECTURE_MAP.md','packages/spine/tests/test_suite_integrity.py']:
 assert (w/p).read_text()==old(p)
result={'base':base,'lifecycle_tests_unchanged':sum(n.startswith('test_') for n in unchanged),'lifecycle_other_methods_unchanged':[n for n in unchanged if not n.startswith('test_')],'initialization_byte_equal_after_removing_four_leading_spaces':True,'initialization_ast_equal':True,'each_setup_has_one_real_direct_start':True,'writer_cleanup_registered_before_start':True,'five_production_modules_unchanged':production,'guard_and_map_unchanged':True}
print(json.dumps(result,indent=2))
