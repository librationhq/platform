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

from packages.spine.notify import send as notify_send
from packages.spine.notify.withheld import UNCLASSIFIED, WHY
from road.expected_failures import read_marks

REPO = pathlib.Path(__file__).resolve().parents[3]
WITHHELD_WHY_TSX = REPO / "web" / "src" / "console" / "WithheldWhy.tsx"
CASEROOM_TSX = REPO / "web" / "src" / "console" / "CaseRoom.tsx"
ATTACK_R6_PY = REPO / "packages" / "spine" / "tests" / "test_dispatch_expiry_attack_r6.py"

_LABEL_ENTRY = re.compile(r"^\s*([a-z_]+)\s*:\s*'([^']+)'\s*,?\s*$", re.M)

_SAYS_STOP_RE = re.compile(
    r"function saysStop\(d: DeliveryRung\): boolean \{\s*"
    r"return !hasWireRefusal\(d\.refused\)\s*"
    r"&& d\.state === 'endpoint_suppressed' && d\.why === 'opted_out'\s*"
    r"&& chan\(d\.channel\) === chan\('sms'\)\s*\}"
)
_FOLD_FATES_RE = re.compile(
    r"function foldFates\(fates: DeliveryRung\[\]\): DeliveryRung\[\] \{\s*"
    r"const rows: DeliveryRung\[\] = \[\]\s*"
    r"for \(const d of fates\) \{\s*"
    r"const cause = withheldCauseKey\(d\.state, d\.why, saysStop\(d\)\)\s*"
    r"const refusal = wireRefusalKey\(d\.refused\)\s*"
    r"const same = rows\.find\(\(r\) => chan\(r\.channel\) === chan\(d\.channel\)\s*"
    r"&& r\.state === d\.state\s*"
    r"&& withheldCauseKey\(r\.state, r\.why, saysStop\(r\)\) === cause\s*"
    r"&& wireRefusalKey\(r\.refused\) === refusal\)\s*"
    r"if \(same\) same\.count \+= d\.count\s*"
    r"else rows\.push\(\{ \.\.\.d \}\)\s*"
    r"\}\s*return rows\s*\}"
)
_DELIVERY_FATE_MAP_RE = re.compile(
    r"\{fates\.map\(\(d\) => \{\s*"
    r"const wireRefused = hasWireRefusal\(d\.refused\)\s*"
    r"const held = d\.state === 'endpoint_suppressed' && !wireRefused\s*"
    r"const stop = saysStop\(d\)\s*"
    r"const cause = withheldCauseKey\(d\.state, d\.why, stop\)\s*"
    r"const refusal = wireRefusalKey\(d\.refused\)\s*"
    r"const said = wireRefused \|\| \(held && !stop\)\s*\?\s*null\s*:\s*sentence\(`delivery:\$\{d\.state\}`\)\s*"
    r"return \(\s*"
    r"<div className=\{`fate \$\{held \? 'held' : 'gone'\}`\}\s*"
    r"key=\{`\$\{chan\(d\.channel\)\}-\$\{d\.state\}-\$\{cause\}-\$\{refusal\}`\}>\s*"
    r"<b>\{held \? '◦' : '✕'\}</b>\{' '\}\s*"
    r"\{`\$\{d\.count\} \$\{chan\(d\.channel\)\} · `\}\s*"
    r"\{wireRefused && \(\s*"
    r"<WireRefusedLabel refused=\{d\.refused\} state=\{d\.state\} why=\{d\.why\} channel=\{chan\(d\.channel\)\} />\s*"
    r"\)\}\s*"
    r"\{!wireRefused && \(held && !stop\s*"
    r"\?\s*<WithheldWhyLabel why=\{d\.why\} channel=\{chan\(d\.channel\)\} />\s*"
    r":\s*\(said \?\? d\.state\)\)\}\s*"
    r"</div>\s*\)\s*\}\)\}"
)


def _strip_ts_comments(src: str) -> str:
    return re.sub(r"\{\s*/\*.*?\*/\s*\}|/\*.*?\*/|//[^\n]*", "", src, flags=re.S)


def _caseroom_wiring_ok(src: str) -> tuple[bool, str]:
    code = _strip_ts_comments(src)
    if not _SAYS_STOP_RE.search(code):
        return False, "CaseRoom.tsx saysStop() must restrict STOP wording strictly to SMS opted_out"
    if not _FOLD_FATES_RE.search(code):
        return False, "CaseRoom.tsx foldFates() must group fates by withheldCauseKey(state, why, saysStop)"
    if not _DELIVERY_FATE_MAP_RE.search(code):
        return False, (
            "CaseRoom.tsx Delivery fate map must gate delivery:endpoint_suppressed behind "
            "stop and render non-STOP causes via <WithheldWhyLabel>"
        )
    return True, ""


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

    def test_CaseRoom_tsx_separates_non_STOP_withheld_causes_and_delegates_to_WithheldWhyLabel(self):
        src = CASEROOM_TSX.read_text(encoding="utf-8")
        ok, why = _caseroom_wiring_ok(src)
        self.assertTrue(ok, why)

        # Negative sabotage checks in memory so the wiring guard cannot pass vacuously
        # if foldFates or Delivery's fate render ternary is reverted.
        reverted_fold = src.replace(
            "&& withheldCauseKey(r.state, r.why, saysStop(r)) === cause",
            "&& saysStop(r) === saysStop(d)",
            1,
        )
        self.assertNotEqual(reverted_fold, src)
        self.assertFalse(_caseroom_wiring_ok(reverted_fold)[0], "guard must catch reverted foldFates")

        reverted_render = src.replace(
            "            {!wireRefused && (held && !stop\n"
            "              ? <WithheldWhyLabel why={d.why} channel={chan(d.channel)} />\n"
            "              : (said ?? d.state))}",
            "            {!wireRefused && (said ?? d.state)}",
            1,
        )
        self.assertNotEqual(reverted_render, src)
        self.assertFalse(_caseroom_wiring_ok(reverted_render)[0], "guard must catch reverted fate ternary")

        ungated_said = src.replace(
            "const said = wireRefused || (held && !stop)\n          ? null\n          : sentence(`delivery:${d.state}`)",
            "const said = sentence(`delivery:${d.state}`)",
            1,
        )
        self.assertNotEqual(ungated_said, src)
        self.assertFalse(_caseroom_wiring_ok(ungated_said)[0], "guard must catch ungated delivery:endpoint_suppressed")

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
