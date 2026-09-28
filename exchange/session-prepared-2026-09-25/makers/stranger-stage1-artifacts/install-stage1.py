*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,json,shutil
E=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/stranger-stage1-artifacts')
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
for src,dst in [('stranger.py','tools/stranger.py'),('stranger_capture.py','packages/spine/tests/stranger_capture.py')]:
 assert not (W/dst).exists();shutil.copyfile(E/src,W/dst)
changes=[]
paths=['test_living_loop.py','test_journey_1_member_reports.py','test_journey_2_operator_accepts.py','test_journey_3_recipient_guided.py','test_journey_4_maintainer_recovers.py','test_journey_5_verifier_establishes.py']
for index,name in enumerate(paths):
 p=W/'packages/spine/tests'/name;original=p.read_text();s=original;edits=[]
 def replace(old,new):
  global s
  assert s.count(old)==1,(name,old,s.count(old));s=s.replace(old,new);edits.append([old,new])
 replace('import unittest\n','import unittest\n\nfrom packages.spine.tests import stranger_capture as capture\n')
 if index==0:
  old='        served = self.client.get(f"/api/console/cards/{card}/export")\n'
  replace(old,'        capture_before = capture.before_response(self, T1)\n'+old)
  old='        self.assertEqual(served.status_code, 200, served.text)\n'
  replace(old,old+'        capture.response(self, "primary", served, ca_path, capture_before)\n')
 else:
  card='first' if index==1 else 'card';tenant='loop.T1' if index>=4 else 'T1';ca='self.ca_path' if index==5 else 'ca_path'
  old=f'        bundle = self.client.get(f"/api/console/cards/{{{card}}}/export").json()\n'
  new=f'        capture_before = capture.before_response(self, {tenant})\n        captured_response = self.client.get(f"/api/console/cards/{{{card}}}/export")\n        capture.response(self, "secondary", captured_response, {ca}, capture_before)\n        bundle = captured_response.json()\n'
  replace(old,new)
 tree=ast.parse(s)
 fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==('_skeptic' if index==0 else '_stranger' if index==5 else next(f.name for c in tree.body if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_'))))
 assigns=[n for n in ast.walk(fn) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and ast.unparse(n.value.func)=='subprocess.run']
 assert len(assigns)==1,(name,len(assigns));node=assigns[0]
 lines=s.splitlines(keepends=True);old=''.join(lines[node.lineno-1:node.end_lineno]);var=node.targets[0].id
 label='"primary"' if index==0 else 'name' if index==5 else '"rewrite"'
 replace(old,old+f'        capture.invocation(self, {label}, {var})\n')
 p.write_text(s);changes.append({'path':str(p.relative_to(W)),'edits':edits})
(E/'plumbing-edits.json').write_text(json.dumps(changes,indent=2)+'\n')
# Synthetic fixtures live in a separate temporary module, loaded by unittest.
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();old='''        def test_example(self):
            if body:
                body(self)
        cls = type('Example', (unittest.TestCase,),
                   {'test_example': test_example, **fixtures})
        case = cls('test_example')
''';new='''        module = types.ModuleType('stranger_fixture')
        fixture = self.root / 'fixture.py'
        fixture.write_text("import unittest\\nclass Example(unittest.TestCase):\\n"
                           "    def test_example(self):\\n"
                           "        if BODY: BODY(self)\\n")
        module.__file__ = str(fixture)
        module.BODY = body
        sys.modules[module.__name__] = module
        self.addCleanup(sys.modules.pop, module.__name__, None)
        exec(compile(fixture.read_text(), str(fixture), 'exec'), module.__dict__)
        for name, value in fixtures.items():
            setattr(module.Example, name, value)
        suite = unittest.defaultTestLoader.loadTestsFromName('stranger_fixture.Example.test_example')
        case = next(iter(suite))
''';assert old in s;s=s.replace(old,new);p.write_text(s)
print('installed helper, driver, six explicit plumbing edits and temporary fixture construction')
