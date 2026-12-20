"""Issue #515 parity & guard witness (zero-DB):
1. Every cause emitted by `packages/spine/notify/withheld.py` (`WHY` + `UNCLASSIFIED`)
   has a distinct, non-STOP, non-empty entry in `web/src/console/WithheldWhy.tsx`.
2. `web/src/console/CaseRoom.tsx` gates the founder's STOP sentence strictly on
   `saysStop(d)` (SMS + `endpoint_suppressed` + `opted_out`), groups/keys
   `endpoint_suppressed` fates by cause (`withheldCauseKey`), and delegates
   non-STOP withheld rows to `<WithheldWhyLabel ... />` without mutating
   `web/src/console/lexicon.ts`.
3. `packages/spine/tests/test_dispatch_expiry_attack_r6.py::test_G_*` no longer
   carries `@unittest.expectedFailure` or `EXPECTED_FAILURE:` marks and reads
   raw `deliveries` (including `why`) rather than collapsing via `self._rungs()`.
"""
from __future__ import annotations

import ast
import pathlib
import re
import unittest

from packages.spine.notify.withheld import UNCLASSIFIED, WHY
from road.expected_failures import read_marks

REPO = pathlib.Path(__file__).resolve().parents[3]
WITHHELD_WHY_TSX = REPO / "web" / "src" / "console" / "WithheldWhy.tsx"
CASEROOM_TSX = REPO / "web" / "src" / "console" / "CaseRoom.tsx"
ATTACK_R6_PY = REPO / "packages" / "spine" / "tests" / "test_dispatch_expiry_attack_r6.py"

_LABEL_ENTRY = re.compile(r"^\s*([a-z_]+)\s*:\s*'([^']+)'\s*,?\s*$", re.M)


def _parse_withheld_why_labels(src: str) -> dict[str, str]:
    match = re.search(
        r"export const WITHHELD_WHY_LABELS\b[^{]*\{(?P<body>.*?)\n\}",
        src,
        re.S,
    )
    if match is None:
        raise AssertionError("WITHHELD_WHY_LABELS declaration not found in WithheldWhy.tsx")
    return {m.group(1): m.group(2) for m in _LABEL_ENTRY.finditer(match.group("body"))}


class WithheldWhy515ParityTest(unittest.TestCase):
    def test_every_withheld_py_cause_has_a_distinct_non_STOP_label_in_WithheldWhy_tsx(self):
        src = WITHHELD_WHY_TSX.read_text(encoding="utf-8")
        labels = _parse_withheld_why_labels(src)
        expected_keys = set(WHY) | {UNCLASSIFIED}

        self.assertEqual(
            set(labels.keys()),
            expected_keys,
            "WithheldWhy.tsx WITHHELD_WHY_LABELS must match withheld.py WHY + UNCLASSIFIED exactly",
        )
        self.assertEqual(
            len(set(labels.values())),
            len(labels),
            "every withheld cause in WithheldWhy.tsx must have a distinct label",
        )
        self.assertIn(
            "export const DRAFT_MARK = 'DRAFT, not locked'",
            src,
            "WithheldWhy.tsx must export the F5 DRAFT_MARK constant",
        )
        for key, label in labels.items():
            self.assertTrue(label.strip(), f"empty label for {key}")
            self.assertNotRegex(
                label,
                r"(?i)\bstop\b",
                f"non-STOP withheld label for {key!r} must never mention STOP: {label!r}",
            )
            self.assertNotRegex(
                label,
                r"(?i)\btexted\b",
                f"non-STOP withheld label for {key!r} must never claim the person texted: {label!r}",
            )
        # No inline styles, no nullish coalescing (lexicon fallback guard), no raw detail reads
        self.assertNotRegex(src, r"\bstyle\s*=")
        self.assertNotIn("??", src)

    def test_CaseRoom_tsx_separates_non_STOP_withheld_causes_and_delegates_to_WithheldWhyLabel(self):
        src = CASEROOM_TSX.read_text(encoding="utf-8")
        self.assertTrue("WithheldWhyLabel" in src, "CaseRoom.tsx must import and use WithheldWhyLabel")
        self.assertTrue("withheldCauseKey" in src, "CaseRoom.tsx must group/key fates via withheldCauseKey")
        self.assertTrue("<WithheldWhyLabel" in src, "CaseRoom.tsx must render <WithheldWhyLabel>")
        self.assertTrue(
            re.search(
                r"function saysStop\(d: DeliveryRung\): boolean \{\s*"
                r"return d\.state === 'endpoint_suppressed' && d\.why === 'opted_out'\s*"
                r"&& chan\(d\.channel\) === chan\('sms'\)\s*\}",
                src,
            ),
            "CaseRoom.tsx saysStop() must restrict STOP wording strictly to SMS opted_out",
        )

    def test_attack_r6_test_G_lifted_expectedFailure_and_checks_raw_deliveries_why(self):
        src = ATTACK_R6_PY.read_text(encoding="utf-8")
        marks = read_marks(src, "packages/spine/tests/test_dispatch_expiry_attack_r6.py")
        test_g_marks = [k for k in marks if "test_G_" in k]
        self.assertEqual(
            test_g_marks,
            [],
            f"test_G_* must no longer carry EXPECTED_FAILURE marks: {test_g_marks}",
        )

        tree = ast.parse(src, filename=str(ATTACK_R6_PY))
        found = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_G_"):
                found = node
                break
        self.assertIsNotNone(found, "test_G_* method not found in test_dispatch_expiry_attack_r6.py")
        decorators = [ast.unparse(d) for d in found.decorator_list]
        self.assertFalse(
            any("expectedFailure" in d for d in decorators),
            f"test_G_* must not carry @unittest.expectedFailure: {decorators}",
        )
        body_src = ast.get_source_segment(src, found) or ""
        self.assertNotIn("self._rungs(", body_src, "test_G_* must read raw deliveries with why, not self._rungs()")
        self.assertIn("notice_dispatch_expired", body_src)
        self.assertIn("opted_out", body_src)


if __name__ == "__main__":
    unittest.main()
