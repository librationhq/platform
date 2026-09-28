*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;p=W/'packages/spine/tests/test_stranger.py';s=p.read_text()
start=s.index('        for number, story in enumerate(capture.STORIES):');end=s.index('        return cap',start)
old=s[start:end];body=old[old.index("                for label in ('primary', 'secondary'):"):];body='\n'.join(line[4:] for line in body.splitlines())+'\n'
new='''        def populate_story(test):
            story = test.id()
            if story == capture.LEDGER:
                return
            number = capture.STORIES.index(story)
            test.conn = conn
'''+body+'''        with capture.activated(cap):
            cap.test_report = self.run_named_body(store, populate_story, list(capture.REQUIRED))
        self.assertTrue(cap.test_report['tests_complete'], cap.test_report)
'''
s=s[:start]+new+s[end:]
fn='''    def run_named_body(self, store, body, labels):
        source = ('import unittest\\nclass Example(unittest.TestCase):\\n'
                  '    def id(self): return self.label\\n'
                  '    def test_example(self): BODY(self)\\n')
        suite = self.load_fixture(source)
        cls = type(next(iter(next(iter(suite)))))
        sys.modules[cls.__module__].BODY = body
        cases = []
        for label in labels:
            case = cls('test_example'); case.label = label; cases.append(case)
        return stranger.run_suite(unittest.TestSuite(cases), labels, store)

'''
s=s.replace("    def populated_capture(self, suffix='artifacts'",fn+"    def populated_capture(self, suffix='artifacts'")
start=s.index("        source = ('import unittest",s.index('    def test_completed_synthetic_child_manifest'));end=s.index("        report['exports']",start)
s=s[:start]+'        report = dict(cap.test_report)\n'+s[end:]
s=s.replace("\n\nif __name__ == '__main__':",'\n'+(E/'regressions.txt').read_text()+"\n\nif __name__ == '__main__':")
p.write_text(s)
