*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text()
s=s.replace("        self.outcome = False\n        self.next_test", "        self.outcome = False\n        self.test_failed = False\n        self.next_test")
s=s.replace("if (self.errors or self.phase != 'running' or self.active != story or", "if (self.phase != 'running' or self.active != story or")
s=s.replace("                raise Refused('test start outside exact ordered lifecycle')\n            self.active = data['test_id']\n            self.outcome = False", "                self.errors.append('test start outside exact ordered lifecycle')\n            self.active = data['test_id']\n            if self.active in self.required:\n                self.next_test = self.required.index(self.active)\n            self.outcome = False\n            self.test_failed = False")
s=s.replace("                    raise Refused('failed subtest')\n            else:\n                self.successes", "                    self.errors.append('failed subtest')\n                    self.test_failed = True\n            else:\n                if self.test_failed:\n                    raise Refused('success after failed subtest')\n                self.successes")
s=s.replace("                    not self.outcome):\n                raise Refused('test stop without matching start and success')", "                    not (self.outcome or self.test_failed)):\n                self.errors.append('test stop without matching start and outcome')")
s=s.replace("        elif kind in self.NEGATIVE:\n            raise Refused('negative or fixture callback: ' + kind)", "        elif kind in self.NEGATIVE:\n            self.errors.append('negative or fixture callback: ' + kind)\n            if self.active is not None and data.get('test_id') == self.active:\n                self.outcome = True\n                self.test_failed = True")
p.write_text(s)
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();fn='''
    def test_prior_failure_does_not_change_later_active_test_execution(self):
        cap = self.populated_capture()
        fresh = capture.Capture(capture.Store(self.root / 'ordinary-failure', 'failure-run'),
                                cap.source, cap.verifier, cap.openssl)
        def body(case):
            if case.id() == capture.STORIES[0]:
                case.fail('fictional first test failure')
            self.assertEqual(fresh.check_story(case), capture.STORIES[1])
        with capture.activated(fresh):
            report = self.run_named_body(fresh.store, body, list(capture.STORIES[:2]))
        self.assertFalse(report['tests_complete'])
        self.assertEqual(report['ordinary_tests_run'], 2)
        kinds = [e['kind'] for e in fresh.store.events]
        self.assertEqual(kinds.count('addFailure'), 1)
        self.assertEqual(kinds.count('addError'), 0)
        self.assertEqual(kinds.count('addSuccess'), 1)

''';s=s.replace("\n\nif __name__ == '__main__':",'\n'+fn+"\n\nif __name__ == '__main__':");p.write_text(s)
p=W/'tools/stranger_sources.json';c=json.loads(p.read_text());c['files']={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in c['files']};p.write_text(json.dumps(c,indent=2)+'\n')
