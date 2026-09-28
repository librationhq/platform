*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent
p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text();s=s.replace('\ndef digest(data):',(E/'lifecycle.txt').read_text()+'\ndef digest(data):');s=s.replace('        self.files = {}\n','        self.files = {}\n        self.lifecycle = None\n')
s=s.replace('        self.events.append(event)\n','        self.events.append(event)\n        if self.lifecycle is not None:\n            self.lifecycle.observe(event)\n')
s=s.replace("        return story\n\n    def retain_response", "        if self.store.lifecycle is None:\n            raise Refused('capture has no active test lifecycle')\n        self.store.lifecycle.require_active(story)\n        return story\n\n    def retain_response")
s=s.replace('    def complete_exports(self, run):\n', '    def complete_exports(self, run):\n        validate_lifecycle(self.store.events, REQUIRED)\n')
p.write_text(s)
p=W/'tools/stranger.py';s=p.read_text();s=s.replace('    start = len(store.events)\n',"    if store.lifecycle is not None:\n        raise capture.Refused('store already has a replay lifecycle')\n    store.lifecycle = capture.ReplayLifecycle(actual)\n    for event in store.events:\n        store.lifecycle.observe(event)\n")
start=s.index('    events = store.events[start:]');end=s.index('\n\ndef check_source',start)
s=s[:start]+'''    report = {'stage': capture.STAGE, 'run_id': store.run_id,
              'tests_complete': False, 'required_ids': actual,
              'named_success_callbacks': [e['data']['test_id'] for e in store.events
                                          if e['kind'] == 'addSuccess'],
              'ordinary_tests_run': result.testsRun,
              'ordinary_was_successful': result.wasSuccessful(),
              'text_output': stream.getvalue(),
              'ceremony_complete': False, 'resource_cleanup': 'unmeasured'}
    try:
        capture.validate_lifecycle(store.events, actual, report)
        report['tests_complete'] = True
    except capture.Refused as exc:
        report['lifecycle_error'] = str(exc)
    store.audit()
    return report
'''+s[end:]
start=s.index("    kinds = [e['kind'] for e in events]");end=s.index('    def read_blob(ref):',start)
s=s[:start]+'''    capture.validate_lifecycle(events, list(capture.REQUIRED), report)
'''+s[end:];p.write_text(s)
# Adapt two existing head-refusal fixtures to a real active synthetic test so
# lifecycle refusal cannot mask the original head-control assertion.
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();old='''        with capture.activated(fresh), self.assertRaises(capture.Refused):
            capture.response(test, 'primary', types.SimpleNamespace(status_code=200), None,
                             {'story': test.id(), 'tenant': 'fictional', 'head': '1:'+'00'*32})
''';new='''        def body(case):
            case.conn = test.conn
            with self.assertRaisesRegex(capture.Refused, 'head changed'):
                capture.response(case, 'primary', types.SimpleNamespace(status_code=200), None,
                                 {'story': case.id(), 'tenant': 'fictional', 'head': '1:'+'00'*32})
        with capture.activated(fresh):
            report = self.run_named_body(fresh.store, body, [capture.STORIES[0]])
        self.assertTrue(report['tests_complete'])
''';assert old in s;s=s.replace(old,new)
old='''        with capture.activated(fresh):
            before = capture.before_response(test, 'fictional')
            with self.assertRaises(capture.Refused):
                capture.response(test, 'primary', types.SimpleNamespace(content=raw, status_code=200), None, before)
''';new='''        def body(case):
            case.conn = test.conn
            before = capture.before_response(case, 'fictional')
            with self.assertRaisesRegex(capture.Refused, 'does not reach'):
                capture.response(case, 'primary', types.SimpleNamespace(content=raw, status_code=200), None, before)
        with capture.activated(fresh):
            report = self.run_named_body(fresh.store, body, [capture.STORIES[0]])
        self.assertTrue(report['tests_complete'])
''';assert old in s;s=s.replace(old,new);p.write_text(s)
p=W/'tools/STRANGER_STAGE1.md';s=p.read_text();s+='''\nThe retained stream is also checked as one chronological lifecycle: setup\nprovenance, one run start, each ordered test's start/subtests/success/stop, and\none run stop. Original response and CLI records must occur inside their matching\nactive story before its outcome; additional verification records belong after\nthe successful suite. The structured ordinary summary must agree with that\nstream. The same validator governs live capture and retained revalidation;\nnormal negative and fixture callbacks are recorded without changing unittest\nsemantics and make the evidence incomplete. Human text output is not authority.\n''';p.write_text(s)
p=W/'tools/stranger_sources.json';c=json.loads(p.read_text());changed=[]
for f in c['files']:
 sha=hashlib.sha256((W/f).read_bytes()).hexdigest()
 if sha!=c['files'][f]:changed.append(f);c['files'][f]=sha
assert set(changed)=={'tools/stranger.py','packages/spine/tests/stranger_capture.py'},changed
p.write_text(json.dumps(c,indent=2)+'\n');print('contract refresh limited to',changed)
