"""Attack on pull request 1243 (round one, head ea3bde38) + Sitting 3 S3-B1-1 (#1277, 3 December 2026).

On 2 December 2026 the founder answered the marks page "M0 A; M1 B; M2 A; M3 B; M4 B" (Buildout's record on
issue 1277, 09:08 UTC), and "Keep the issue rule" under M1. On 3 December 2026 (Sitting 3, S3-B1-1 on issue 1277),
he kept M1 B probes, lifted the 3rd-touch freeze for reviewed life-safety cures, Journey A/B cures, and
critical-journey recovery cures (#1283/#1378), and enacted three mechanical ratchets (non-increasing Python and
web mark counts relative to main's merge base without explicit founder waiver, same-surface active life-safety
open-PR ratchet, and 48h aging escalation in #829) plus 0 Journey A/B marks and 0 repo-wide before real use.

Ways it can fail, one test each:
- the rejected wait-to-land bar stands: a change may not land past a life-safety mark until its cure lands, and the
  reviewer is told to class a MARK life-safety (M1 B), or S3-B1-1's same-surface open-PR ratchet is dropped;
- a change that does nothing but cure a mark still waits at a third touch (M4 B), or S3-B1-1's lift drops;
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
    """M1 B + Sitting 3 S3-B1-1: probes and same-surface open-PR ratchet, without the wait-to-land bar."""

    def test_no_law_file_holds_a_change_until_a_life_safety_cure_lands(self):
        for name in LAW_FILES:
            text = re.sub(r"\s+", " ", (ROOT / name).read_text(encoding="utf-8"))
            for phrase in ("past a life-safety", "past a life-safety mark", "until its cure lands",
                           "until that cure lands", "until a life-safety cure lands",
                           "is the change itself or lands first"):
                self.assertNotIn(phrase, text, f"{name} still carries the bar: {phrase!r}")
            self.assertIsNone(
                re.search(r"life-safety[^.]{0,80}\b(until[^.]{0,40}lands|lands first)\b", text),
                f"{name} still carries a wait-to-land life-safety bar",
            )
        for source in (_section_4_marks(), _marks_row().split(" | ")[1]):
            ratchet = [s for s in _sentences(source) if "same defect surface" in s]
            self.assertEqual(len(ratchet), 1, source)
            self.assertIn("active life-safety mark", ratchet[0])
            self.assertIn("open cure pull request", ratchet[0])
            self.assertIn("S3-B1-1", ratchet[0])
            self.assertIn("#1277", ratchet[0])
            self.assertNotIn("#1243", ratchet[0])
            self.assertIsNone(re.search(r"\b(waits?|landed|lands first|until)\b", ratchet[0]), ratchet[0])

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
    """M4 B + Sitting 3 S3-B1-1: third-touch hold releases for cure-only and reviewed journey/life-safety cures."""

    def test_section_4s_third_touch_sentence_carries_the_cure_only_release(self):
        sec4 = _section_4_marks()
        held = [s for s in _sentences(sec4) if "third" in s and "in flight" in s]
        self.assertEqual(len(held), 1, held)
        sentence = held[0]
        self.assertIn("does nothing but cure a mark", sentence)
        self.assertIn("each other mark it touches", sentence)
        self.assertIn("probed", sentence)
        self.assertIn("in doubt, it does not", sentence)
        lifted = [s for s in _sentences(sec4) if "third-touch freeze is also lifted" in s]
        self.assertEqual(len(lifted), 1, lifted)
        for token in ("reviewed life-safety cures", "Journey A/B cures", "critical-journey recovery cures",
                      "in doubt, it does not"):
            self.assertIn(token, lifted[0])
        self.assertIn("48-hour aging escalation", sec4)
        self.assertIn("`0` marks on Journeys A and B", sec4)
        self.assertIn("`0` repo-wide", sec4)

    def test_the_rows_third_touch_act_offers_the_cure_only_release(self):
        row = _marks_row()
        at = row.find("at a third or later touch")
        self.assertNotEqual(at, -1, "the row names no third-touch act")
        after = row[at:]
        self.assertIn("does nothing but cure a mark", after)
        self.assertIn("(in doubt, it does not)", after)
        for token in ("third-touch freeze is also lifted", "reviewed life-safety cures", "Journey A/B cures",
                      "critical-journey recovery cures", "48-hour aging escalation", "`0` marks on Journeys A and B",
                      "`0` repo-wide"):
            self.assertIn(token, after)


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
