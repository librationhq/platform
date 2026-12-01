"""Attack on #1187 (confirm round, head 75d394fe): each expected-failure mark names its issue in its own text.

#1212 made every mark on main name its issue in the condition text, the text
`road/expected_failures.read_marks` returns: `#NNN`, or `issue NNN` in words. Its description gives the reason: a
change may land with a touched mark standing only when the mark names a real issue. #1187 adds two marks that name
none, and the same change alters the paths they name (`web/src/chromium.target.mjs`; `corpus_harness.py` and
`corpus/worst_case_v0.json`). Both marked tests still fail.

The census below is red on #1187's head merged with main `fe91993a`, where it lists exactly those two marks, and
green on the same tree without them. The cure: an open issue for each defect, named in each condition line.
It reads the Python marks only, and cannot tell whether a named issue is open.
"""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from road import expected_failures  # noqa: E402

NAMES_AN_ISSUE = re.compile(r"#\d+|\bissue \d+")


class EveryMarkNamesItsIssue(unittest.TestCase):
    def test_every_python_mark_names_an_issue_in_its_condition(self):
        marks = {}
        for file in sorted((ROOT / expected_failures.TESTS).glob("test*.py")):
            rel = f"{expected_failures.TESTS}/{file.name}"
            marks.update(expected_failures.read_marks(file.read_text(encoding="utf-8"), rel))
        self.assertTrue(marks, "the census read no mark, so it can say nothing")
        unnamed = sorted(test for test, mark in marks.items() if not NAMES_AN_ISSUE.search(mark.condition))
        self.assertEqual(unnamed, [], "these marks name no issue in their condition")

    def test_control_both_spellings_count_and_a_slug_or_plain_words_do_not(self):
        for condition, named in (("#1188, a fictional condition", True), ("issue 556, a fictional condition", True),
                                 ("#TBD-a-fictional-slug", False), ("Waits for a fictional condition", False)):
            with self.subTest(condition=condition):
                self.assertEqual(bool(NAMES_AN_ISSUE.search(condition)), named)


if __name__ == "__main__":
    unittest.main()
