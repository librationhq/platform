"""Adversarial attack witnesses for PR #1680 (head a07ef504, Verdict 2 of 3).

Four blocking defects verified on head a07ef504 against Sitting 3 Batch 1 (#1277, 3 Dec 2026)
and main's REVIEW.md:
1. S3-B1-1 Ratchet (a) (non-increasing Python and web mark counts without explicit founder waiver)
   contradicts M3 B in 3_Engineering.md section 4 and is bypassed in REVIEW.md (the sole live
   enforcer while road/check-fast enforcement is OWED).
2. Weakened guard in packages/spine/tests/test_marks_law_1243_attack_r1.py (REVIEW.md line 99):
   removing "life-safety mark" without rejecting "merge before landing" / "merge before ... merges"
   lets deleting "never" from 3_Engineering.md's ratchet sentence — or adding a merge-first
   life-safety bar in OPERATIONS.md — pass 9/9 OK where base 93c6aeac failed red.
3. Unauthorized deletion of four Wall-9 restraints from 3_Engineering.md section 3 Workflow
   publication during compression (no Sitting 3 ruling authorizes changing section 3).
4. FLOOR-TEST (Wall 8 floor probes in road/path_map.toml, higher tier than FLOOR) is omitted from
   the top-tier review class list (`WALL-*`, `FLOOR`, and capstones) in 3_Engineering.md section 4
   and OPERATIONS.md.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
LAW_FILES = ("3_Engineering.md", "REVIEW.md", "OPERATIONS.md", "APPROVAL.md", "DELEGATED_DECISIONS.md")
MARKS_TEST_REL = "packages/spine/tests/test_marks_law_1243_attack_r1.py"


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
    rows = [line for line in _lines("REVIEW.md") if line.startswith("|") and "expected-failure mark" in line.split("|")[1]]
    assert len(rows) == 1, rows
    return rows[0]


def _workflow_publication():
    return _paragraph("3_Engineering.md", "- **Workflow publication.**", "- **The full suite runs")


def _sentences(text):
    return re.split(r"(?<=\.)\s+(?=[A-Z(])", text)


class TestRatchetANonIncreasingCeiling(unittest.TestCase):
    """Finding 1: Ratchet (a) must bind reviewer-added OPEN marks and any change adding a mark."""

    def test_open_paragraph_enforces_non_increasing_mark_ceiling_or_waiver(self):
        row = _marks_row()
        self.assertIn("judged by the OPEN paragraph", row)
        open_para = _open_paragraph()
        self.assertRegex(
            open_para,
            r"(non-increasing|mark ceiling|mark count|founder waiver)",
            "REVIEW.md line 101 routes reviewer-added OPEN marks to the OPEN paragraph "
            "('not by this row'), but the OPEN paragraph never mentions the non-increasing "
            "mark ceiling or founder waiver — allowing net +1 OPEN marks to land under PASS",
        )

    def test_section4_own_open_finding_reconciles_with_non_increasing_ceiling(self):
        own = [s for s in _sentences(_section_4_marks()) if "its own open finding" in s]
        self.assertEqual(len(own), 1, own)
        self.assertRegex(
            own[0],
            r"(non-increasing|ceiling|waiver|ratchet|net)",
            "3_Engineering.md section 4 lets a change land with a mark for its own open finding "
            "without reconciling it with the immediately following non-increasing mark ceiling",
        )

    def test_marks_row_trigger_fires_when_a_change_adds_an_expected_failure_mark(self):
        trigger_col = _marks_row().split("|")[1].strip()
        self.assertRegex(
            trigger_col,
            r"\b(adds?|added|new|alters?|edits?)\b[^|]{0,50}\bmark",
            "REVIEW.md's marks-row trigger fires only on paths named by a mark or claims of its "
            "condition; a PR that adds a new expected-failure mark naming an untouched path "
            "never triggers Ratchet (a) while road/check-fast enforcement is OWED",
        )


class TestWeakenedWaitToLandGuard(unittest.TestCase):
    """Finding 2: test_marks_law_1243_attack_r1.py must still reject merge-before-landing bars."""

    def _run_1243_with_mutation(self, mutator):
        with tempfile.TemporaryDirectory(prefix="attack-1680-v2-") as td:
            root = pathlib.Path(td)
            for name in LAW_FILES:
                shutil.copy2(ROOT / name, root / name)
            dst = root / MARKS_TEST_REL
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / MARKS_TEST_REL, dst)
            mutator(root)
            return subprocess.run(
                [
                    sys.executable, "-B", "-m", "unittest", "discover",
                    "-s", str(root / "packages/spine/tests"),
                    "-p", "test_marks_law_1243_attack_r1.py",
                ],
                cwd=str(root),
                capture_output=True,
                text=True,
            )

    def test_deleting_never_from_section4_merge_before_landing_clause_is_caught(self):
        def invert_clause(root):
            eng = root / "3_Engineering.md"
            text = eng.read_text(encoding="utf-8")
            target = "never requiring an earlier cure to merge before landing"
            self.assertIn(target, text)
            eng.write_text(text.replace(target, "requiring an earlier cure to merge before landing", 1), encoding="utf-8")

        done = self._run_1243_with_mutation(invert_clause)
        self.assertNotEqual(
            done.returncode, 0,
            "Deleting 'never' from 3_Engineering.md's ratchet sentence reinstated a wait-to-land "
            "life-safety bar, yet test_marks_law_1243_attack_r1.py passed green",
        )

    def test_merge_before_cure_merges_bar_in_operations_is_caught(self):
        def add_bar(root):
            ops = root / "OPERATIONS.md"
            ops.write_text(
                ops.read_text(encoding="utf-8")
                + "\n- Any change touching a life-safety mark must not merge before its cure merges.\n",
                encoding="utf-8",
            )

        done = self._run_1243_with_mutation(add_bar)
        self.assertNotEqual(
            done.returncode, 0,
            "Adding a merge-before-cure-merges life-safety bar to OPERATIONS.md (which base "
            "93c6aeac's test caught) escaped test_marks_law_1243_attack_r1.py green",
        )


class TestWorkflowPublicationRestraintsPreserved(unittest.TestCase):
    """Finding 3: Unauthorized deletion of Wall-9 restraints in 3_Engineering.md section 3."""

    def test_workflow_publication_keeps_all_wall9_restraints(self):
        wp = _workflow_publication()
        self.assertRegex(
            wp,
            r"adds one commit\b[^.]{0,60}\bapproved tree\b",
            "3_Engineering.md section 3 Workflow publication dropped binding the added commit to the approved tree",
        )
        self.assertIn(
            "every changed path is registered",
            wp,
            "3_Engineering.md section 3 Workflow publication replaced 'every changed path is registered' with 'all paths are registered'",
        )
        self.assertRegex(
            wp,
            r"founder controls\b[^.]{0,60}\binstallation\b",
            "3_Engineering.md section 3 Workflow publication dropped founder control of publisher installation",
        )
        self.assertIn(
            "independent of the maker and publisher",
            wp,
            "3_Engineering.md section 3 Workflow publication dropped transfer-reviewer independence of the maker and publisher",
        )
        self.assertIn(
            "reviewed mechanism",
            wp,
            "3_Engineering.md section 3 Workflow publication dropped pre-qualification review of the mechanism",
        )


class TestVerificationTiersIncludeFloorTest(unittest.TestCase):
    """Finding 4: FLOOR-TEST (Wall 8 floor probes) must be included in top-tier review classes."""

    def test_floor_test_class_is_covered_by_top_tier_review_rule(self):
        sys.path.insert(0, str(ROOT / "road"))
        import tier  # noqa: E402

        cls, _rule, needs = tier.measure("packages/spine/tests/test_policy_floors.py", tier.load_map())
        self.assertEqual(cls, "FLOOR-TEST")
        self.assertIn("approval", needs)
        self.assertFalse(cls.startswith("WALL-"))
        self.assertNotEqual(cls, "FLOOR")

        eng_tiers = _paragraph("3_Engineering.md", "- **Tiers.**", "## 5. Trust")
        ops_handing = _paragraph("OPERATIONS.md", "## Handing work to an agent", "## How many at once")
        for label, text in (("3_Engineering.md §4 Tiers", eng_tiers), ("OPERATIONS.md Handing work", ops_handing)):
            self.assertRegex(
                text,
                r"`FLOOR(?:-TEST|-\*|\*)`",
                f"{label} lists `WALL-*`, `FLOOR` for top-tier review but omits `FLOOR-TEST` "
                "(Wall 8's floor probes, a stricter class than `FLOOR` in road/path_map.toml)",
            )


if __name__ == "__main__":
    unittest.main()
