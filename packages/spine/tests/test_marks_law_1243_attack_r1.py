"""Attack on pull request 1243 (round one, head ea3bde38): does the law carry the founder's marks rule of 2 December?

On 2 December 2026 the founder answered the marks page "M0 A; M1 B; M2 A; M3 B; M4 B" (Buildout's record on
issue 1277, 09:08 UTC), and "Keep the issue rule" under M1. The page's options, in their own labels:
- M1 B: "What you selected plus the probe, for both sessions, without the bar" (M1 C, "1243 as written: the bar
  and the probe for both sessions, with the issue rule and the exception", was not chosen);
- M3 B: a change may land with a mark for its own open finding, "life-safety findings excepted";
- M4 B: a change that does nothing but cure a mark is not held by the third-touch clause "when its independent
  reviewer ran each other marked test on the exact head, each still fails for its own reason, and a probe found no
  new road to each"; "in doubt it does not".

Pull request 1243 writes the marks rule into the law for both sessions (`3_Engineering.md`, section 4's bullet
"A defect that does not block"; `REVIEW.md`, the OPEN paragraph and the marks row). Each test below reads those
files from the repository's root, joins a paragraph into one line (a phrase split by a line break still counts),
and asserts one of his answers. No database, no clock, no network.

Ways it can fail, one test each:
- the bar he did not choose stands: a change may not land past a life-safety mark until its cure lands, and the
  reviewer is told to class a MARK life-safety (M1 B);
- a change that does nothing but cure a mark still waits at a third touch (M4 B), in section 4 or in the row;
- a change's own open finding has no rule, or its life-safety one can pass as OPEN under a PASS (M3 B), or the
  marks row (which "blocks or goes to the founder") claims the reviewer's own new mark;
- a cure counts as "in flight" on any open pull request, an empty draft included, so the third touch's hold
  releases while nothing cures the defect.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
LAW_FILES = ("3_Engineering.md", "REVIEW.md", "OPERATIONS.md", "APPROVAL.md", "DELEGATED_DECISIONS.md")


def _lines(name):
    return (ROOT / name).read_text(encoding="utf-8").splitlines()


def _join(lines):
    return " ".join(line.strip() for line in lines if line.strip())


def _paragraph(name, start, stop):
    lines = _lines(name)
    first = next(i for i, line in enumerate(lines) if line.startswith(start))
    last = next(i for i in range(first + 1, len(lines)) if lines[i].startswith(stop))
    return _join(lines[first:last])


def _section_4_marks():
    return _paragraph("3_Engineering.md", "- **A defect that does not block", "- **The verdict is the reviewer's**")


def _open_paragraph():
    return _paragraph("REVIEW.md", "- Say of each defect which kind it is.", "- A limit the change declares")


def _marks_row():
    rows = [line for line in _lines("REVIEW.md") if line.startswith("| a path named in an expected-failure mark")]
    assert len(rows) == 1, rows
    return rows[0]


def _sentences(text):
    return re.split(r"(?<=\.)\s+(?=[A-Z(])", text)


class TheBarIsOutOfTheLaw(unittest.TestCase):
    """M1 B: his rule plus the probe, without the bar."""

    def test_no_law_file_holds_a_change_until_a_life_safety_cure_lands(self):
        for name in LAW_FILES:
            text = re.sub(r"\s+", " ", (ROOT / name).read_text(encoding="utf-8"))
            for phrase in ("past a life-safety", "life-safety mark", "is the change itself or lands first"):
                self.assertNotIn(phrase, text, f"{name} still carries the bar: {phrase!r}")

    def test_no_marks_sentence_holds_a_change_on_a_life_safety_class(self):
        texts = (_section_4_marks(), _open_paragraph(), _marks_row().split(" | ")[1])
        for sentence in (s for t in texts for s in _sentences(t)):
            if "life-safety" in sentence:
                self.assertIsNone(re.search(r"\b(waits?|landed|lands first|until)\b", sentence), sentence)

    def test_the_reviewer_is_not_told_to_class_a_mark_life_safety(self):
        for name in LAW_FILES:
            text = re.sub(r"\s+", " ", (ROOT / name).read_text(encoding="utf-8"))
            self.assertIsNone(re.search(r"whether (the|each) mark is life-safety", text), name)


class ACureOnlyChangeIsFreedAtAThirdTouch(unittest.TestCase):
    """M4 B: the third-touch hold does not hold a change that does nothing but cure, once reviewed, run, probed."""

    def test_section_4s_third_touch_sentence_carries_the_cure_only_release(self):
        held = [s for s in _sentences(_section_4_marks()) if "third" in s and "in flight" in s]
        self.assertEqual(len(held), 1, held)
        sentence = held[0]
        self.assertIn("does nothing but cure a mark", sentence)
        self.assertIn("each other mark it touches", sentence)
        self.assertIn("probed", sentence)
        self.assertIn("in doubt, it does not", sentence)

    def test_the_rows_third_touch_act_offers_the_cure_only_release(self):
        row = _marks_row()
        at = row.find("at a third or later touch")
        self.assertNotEqual(at, -1, "the row names no third-touch act")
        after = row[at:]
        self.assertIn("does nothing but cure a mark", after)
        self.assertIn("(in doubt, it does not)", after)


class AChangesOwnOpenFinding(unittest.TestCase):
    """M3 B: yes, life-safety findings excepted."""

    def test_section_4_lets_its_own_open_finding_land_marked_except_life_safety(self):
        own = [s for s in _sentences(_section_4_marks()) if "its own open finding" in s]
        self.assertEqual(len(own), 1, "section 4 says nothing of a change's own open finding")
        self.assertIn("life-safety", own[0])
        self.assertIn("founder", own[0])

    def test_a_life_safety_finding_of_this_change_is_blocking_in_the_open_paragraph(self):
        hits = [s for s in _sentences(_open_paragraph()) if "life-safety" in s]
        self.assertEqual(len(hits), 1, "the OPEN paragraph lets a life-safety finding of this change pass as OPEN")
        self.assertIn("BLOCKING", hits[0])
        self.assertIn("(in doubt, it is)", hits[0])

    def test_the_marks_row_does_not_claim_the_reviewers_own_new_mark(self):
        self.assertIn("judged by the OPEN paragraph", _marks_row())


class InFlightNeedsACure(unittest.TestCase):
    """His "a third change touching it waits until that cure is in flight": an empty pull request is no cure."""

    def test_the_cures_pull_request_must_change_the_marked_test_or_a_named_path(self):
        row = _marks_row()
        start = row.find("name the cure's open pull request")
        stop = row.find("not in flight")
        self.assertTrue(0 <= start < stop, "the row does not say what puts a cure in flight")
        self.assertRegex(row[start:stop], r"\bchanges\b.{0,40}\b(marked test|path)")


if __name__ == "__main__":
    unittest.main()
