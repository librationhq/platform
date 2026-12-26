"""Issue #515 parity witness (zero-DB): every cause emitted by `packages/spine/notify/withheld.py` (`WHY` + `UNCLASSIFIED`)
and every concrete `Unsendable` kind has a distinct, non-STOP, non-empty entry
in `web/src/console/WithheldWhy.tsx`.
"""
from __future__ import annotations

import pathlib
import re
import unittest

from packages.spine.notify import send as notify_send
from packages.spine.notify.withheld import UNCLASSIFIED, WHY

REPO = pathlib.Path(__file__).resolve().parents[3]
WITHHELD_WHY_TSX = REPO / "web" / "src" / "console" / "WithheldWhy.tsx"
_LABEL_ENTRY = re.compile(r"^\s*([a-z_]+)\s*:\s*'([^']+)'\s*,?\s*$", re.M)


def _parse_label_map(src: str, const_name: str) -> dict[str, str]:
    match = re.search(
        rf"export const {const_name}\b[^{{]*\{{(?P<body>.*?)\n\}}",
        src,
        re.S,
    )
    if match is None:
        raise AssertionError(f"{const_name} declaration not found in WithheldWhy.tsx")
    return {m.group(1): m.group(2) for m in _LABEL_ENTRY.finditer(match.group("body"))}


def _parse_withheld_why_labels(src: str) -> dict[str, str]:
    return _parse_label_map(src, "WITHHELD_WHY_LABELS")


def _concrete_unsendable_kinds() -> set[str]:
    kinds: set[str] = set()
    stack = list(notify_send.Unsendable.__subclasses__())
    while stack:
        cls = stack.pop()
        subs = cls.__subclasses__()
        if subs:
            stack.extend(subs)
        else:
            kinds.add(cls.kind)
    return kinds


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

    def test_every_Unsendable_kind_has_a_distinct_non_STOP_non_read_label_in_WithheldWhy_tsx(self):
        src = WITHHELD_WHY_TSX.read_text(encoding="utf-8")
        labels = _parse_label_map(src, "WIRE_REFUSED_LABELS")
        expected_keys = _concrete_unsendable_kinds() | {"unclassified"}
        self.assertEqual(
            set(labels.keys()),
            expected_keys,
            "WithheldWhy.tsx WIRE_REFUSED_LABELS must match every concrete send.py Unsendable.kind + unclassified",
        )
        self.assertEqual(
            len(set(labels.values())),
            len(labels),
            "every wire-refusal kind in WithheldWhy.tsx must have a distinct label",
        )
        for key, label in labels.items():
            self.assertTrue(label.strip(), f"empty wire-refusal label for {key}")
            self.assertNotRegex(label, r"(?i)\bstop\b", f"wire-refusal label must never mention STOP: {label!r}")
            self.assertNotRegex(label, r"(?i)\btexted\b", f"wire-refusal label must never mention texted: {label!r}")
            self.assertNotRegex(
                label,
                r"(?i)\b(confirmed|read|reading|seen|viewed|opened|acknowledged|delivered)\b",
                f"wire-refusal label must never claim delivery/read: {label!r}",
            )


if __name__ == "__main__":
    unittest.main()
