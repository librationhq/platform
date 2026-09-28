*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent
p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text().replace('        self.calls = {}\n','        self.calls = {}\n        self.started_calls = {}\n')
fn='''    def start_call(self, test, label, argv):
        story = self.check_story(test)
        if label not in CONTROLS[story] or (story, label) in self.started_calls:
            raise Refused('unexpected or repeated CLI start')
        argv = list(argv)
        if len(argv) < 5 or argv[0] != sys.executable or Path(argv[1]).resolve() != self.verifier:
            raise Refused('wrong CLI source at start')
        record = {'story': story, 'label': label, 'argv': argv,
                  'body': self.store.blob(Path(argv[2]).read_bytes()),
                  'ca': self.store.blob(Path(_option(argv, '--ca')).read_bytes()),
                  'source_id': self.source_id, 'verifier_sha256': self.verifier_sha}
        self.started_calls[story, label] = record
        self.store.emit('cli-start', record)

'''
s=s.replace('    def retain_call(self, test, label, result):',fn+'    def retain_call(self, test, label, result):')
needle="        self.calls[story, label] = record\n";new="""        started = self.started_calls.get((story, label))
        if started is None or any(started[k] != record[k] for k in
                                  ('argv', 'body', 'ca', 'source_id', 'verifier_sha256')):
            raise Refused('CLI completion differs from retained start')
"""+needle;assert needle in s;s=s.replace(needle,new)
s=s.replace('    responses, calls, extras, verified = {}, {}, {}, {}','    responses, calls, extras, verified, starts = {}, {}, {}, {}, {}')
s=s.replace("('original-response', 'original-cli', 'additional-cli', 'original-verified'):","('original-response', 'cli-start', 'original-cli', 'additional-cli', 'original-verified'):")
s=s.replace("'additional-cli': extras, 'original-verified': verified}[kind]", "'additional-cli': extras, 'original-verified': verified, 'cli-start': starts}[kind]")
s=s.replace("        elif kind == 'original-cli':", """        elif kind == 'cli-start':
            if key[0] not in CONTROLS or key[1] not in CONTROLS[key[0]]:
                raise Refused('unexpected CLI start')
            read_blob(data['body']); read_blob(data['ca'])
        elif kind == 'original-cli':""")
s=s.replace("            label, expected, pinned, mode = CONTROLS[key[0]][key[1]]", """            started = starts.get(key)
            if started is None or any(started[k] != data[k] for k in
                                      ('argv', 'body', 'ca', 'source_id', 'verifier_sha256')):
                raise Refused('CLI completion lacks matching start')
            label, expected, pinned, mode = CONTROLS[key[0]][key[1]]""")
s=s.replace("if (set(responses) != expected_responses or set(calls) != expected_calls or", "if (set(responses) != expected_responses or set(calls) != expected_calls or\n            set(starts) != expected_calls or")
s += '''\n\ndef before_invocation(test, label, argv):
    if _active is not None:
        _active.start_call(test, label, argv)
''';p.write_text(s)
changes=json.loads((E/'plumbing-edits.json').read_text())
for index,change in enumerate(changes):
 p=W/change['path'];s=p.read_text();tree=ast.parse(s)
 function='_skeptic' if index==0 else '_stranger' if index==5 else None
 functions=[n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and ((function and n.name==function) or (not function and n.name.startswith('test_')))]
 nodes=[n for f in functions for n in ast.walk(f) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='subprocess.run']
 assert len(nodes)==1;node=nodes[0];lines=s.splitlines(keepends=True);old=''.join(lines[node.lineno-1:node.end_lineno]);label='"primary"' if index==0 else 'name' if index==5 else '"rewrite"'
 new=f'        capture.before_invocation(self, {label}, {ast.unparse(node.value.args[0])})\n'+old
 assert s.count(old)==1;s=s.replace(old,new);change['edits'].append([old,new]);p.write_text(s)
(E/'plumbing-edits.json').write_text(json.dumps(changes,indent=2)+'\n')
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();s=s.replace('        capture.invocation(x, x, x)\n','        capture.before_invocation(x, x, x)\n        capture.invocation(x, x, x)\n')
s=s.replace('                    capture.invocation(test, label, result)','                    capture.before_invocation(test, label, argv)\n                    capture.invocation(test, label, result)')
fn='''
    def test_timeout_leaves_started_cli_bytes_but_cannot_complete_coverage(self):
        cap = self.populated_capture()
        cap.calls.pop((capture.STORIES[0], 'rewrite'))
        start = cap.started_calls[capture.STORIES[0], 'rewrite']
        self.assertTrue(cap.store.read_blob(start['body']))
        with self.assertRaises(capture.Refused):
            cap.complete_exports(lambda *a, **kw: self.fail('must not run'))
        self.assertFalse(cap.closed)

''';s=s.replace("\n\nif __name__ == '__main__':",'\n'+fn+"\n\nif __name__ == '__main__':");p.write_text(s)
p=W/'tools/stranger_sources.json';c=json.loads(p.read_text());c['files']={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in c['files']};p.write_text(json.dumps(c,indent=2)+'\n')
