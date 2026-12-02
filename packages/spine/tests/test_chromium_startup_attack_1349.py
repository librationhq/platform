"""Attack on issue 1349's change at 8dd25d7e (round one): the cure for a start-up test that a loaded runner turned red
adds a test that a loaded runner turns red sooner.

The fault: packages/spine/tests/test_chromium_startup.py, `test_an_accepted_bound_is_reported_as_passed`, line 384
on that head. It runs the entry with `--deadline-ms=1` and then requires the fictional browser's trace to begin
`["--version", "launch", "Target.createTarget"]`. At 1 ms the entry's timer fires before any process can answer, so the
entry goes straight to shutdown (web/src/chromium.target.mjs, closeChromium: `Browser.close`, a 1 s wait, SIGTERM). The
trace assertion therefore holds only if the fictional browser has started and read its pipe within about one second.
Every fixture test on main allows about eight (the 8000 ms first-reply timer comes before any shutdown), and the
change's description names its real-time races (rows 1 and 2, the every-request test) without this one.

The wait is injected, not left to the machine's speed: each fictional browser this module's tests write is held for
2 s before its first statement, the way a cold or loaded runner starts a process late. Under the same 2 s, every other
fixture test of that module passes (the reviewer's control run, recorded with the findings).
"""
from pathlib import Path
import unittest
from unittest import mock

from packages.spine.tests import test_chromium_startup as startup_tests

# Put first in a fictional browser: it blocks for 2000 ms before its first statement (its trace included).
LATE_START = "Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 2000);\n"


def starting_late(write_text):
    def write(self, text, *args, **kwargs):
        if isinstance(text, str) and text.startswith("#!/usr/bin/env node\n"):
            shebang, rest = text.split("\n", 1)
            text = shebang + "\n" + LATE_START + rest
        return write_text(self, text, *args, **kwargs)
    return write


class StartupTestsAllowALateStart(unittest.TestCase):
    def run_with_late_start(self, name):
        case = startup_tests.ChromiumStartup(name)
        result = unittest.TestResult()
        with mock.patch.object(Path, "write_text", starting_late(Path.write_text)):
            case.run(result)
        return result

    def test_the_accepted_bound_test_allows_a_fictional_browser_that_starts_two_seconds_late(self):
        result = self.run_with_late_start("test_an_accepted_bound_is_reported_as_passed")
        self.assertEqual((result.testsRun, result.skipped), (1, []))
        self.assertTrue(result.wasSuccessful(), "\n".join(text for _, text in result.failures + result.errors))


if __name__ == "__main__":
    unittest.main()
