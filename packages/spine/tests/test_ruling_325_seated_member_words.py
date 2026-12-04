"""RULING 325 CONTRACT & CROSS-REPO LIVE PARITY WITNESS (zero-DB).

Holds the founder's 25 seated member sentences in `PRODUCT_RULINGS.md` (ruling
325, 2026-10-29) and their currently landed live surfaces in lockstep without a
database:

  1. Authoritative table integrity (`PRODUCT_RULINGS.md`, parsed dynamically
     between `<!-- BEGIN ruling 325 ... -->` and `<!-- END ruling 325 -->`,
     with zero hardcoded line numbers): contiguous rows 1..25, exact curly
     quotation wrapping, valid seating-mode values, exact 18 / 6 / 1 tally
     agreement between prose summary and table rows, and intact non-activation
     and scope guard clauses.
  2. Two-way live parity on `web/src/ReportPage.tsx` (rows 23–25), extracted
     structurally from the confirmation status block (never by line numbers):
     exact byte-for-byte match against parsed rows 23, 24, and 25, with no
     `DRAFT` mark or nested markup injected into those three seated literals.
     (The enclosing status container still renders a separate sibling
     `<small>DRAFT — not seated</small>` element outside the three seated
     elements.)
  3. Live parity on `packages/spine/api/member_code.py::CODE_MESSAGE` (row 10):
     exact 4-sentence permutation `(3, 4, 1, 2)` of parsed row 10 reflecting
     the founder's 26 Nov 2026 warning-first reorder with zero word edits,
     exact `{code}` and `{minutes}` placeholders, and clean fictional
     formatting.
  4. Live parity on `packages/spine/api/ask_door.py::ROW_14` (row 14): exact
     byte-for-byte match to the last two seated sentences of parsed row 14.
  5. Non-brittle forward-parity guard for rows 1–9 and 11–16 of
     `packages/spine/api/member_code.py` and rows 17–22 of
     `packages/spine/api/member_record.py`: unbuilt symbols/modules pass
     cleanly, lawful future additions matching ruling 325 pass cleanly, and
     any drifted seated constant or mapping entry fails immediately.

Declared limits (NOT whole-ruling closure for Ruling 325):
  1. Rows 1–9 and 11–16 of `packages/spine/api/member_code.py` and rows 17–22
     of `packages/spine/api/member_record.py` are unbuilt on `93c6aeac`; this
     witness verifies forward-parity if added and does NOT claim those
     screens/routes exist.
  2. Row 10 (`member_code.py::CODE_MESSAGE`) reflects the founder's 26 Nov 2026
     warning-first reorder (still marked `DRAFT` until seated on the review
     page), verified as an exact sentence-set permutation of Ruling 325 Row 10
     with zero word changes.
  3. Rows 23–25 are verified at static source-contract level against
     `web/src/ReportPage.tsx` (DOM rendering and retry behavior are covered by
     `web/src/ReportPage.test.tsx`).
  4. Real-campus activation and Ruling 323's private review page are outside
     this test-only witness.

Fictional data only.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
import importlib
import pathlib
import re
import string
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api import ask_door, member_code  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
RULINGS_PATH = REPO / "PRODUCT_RULINGS.md"
REPORT_PAGE_PATH = REPO / "web" / "src" / "ReportPage.tsx"
MEMBER_CODE_REL = "packages/spine/api/member_code.py"
MEMBER_RECORD_REL = "packages/spine/api/member_record.py"
REPORT_PAGE_REL = "web/src/ReportPage.tsx"

OPEN_QUOTE = "\u201c"
CLOSE_QUOTE = "\u201d"
ALLOWED_MODES = (
    "as drafted",
    "the orchestrator's revision",
    "his own words",
)
EXPECTED_TALLY = {
    "as drafted": 18,
    "the orchestrator's revision": 6,
    "his own words": 1,
}
#: Founder's 26 Nov 2026 warning-first reorder of Row 10: sentences 3, 4, 1, 2.
ROW_10_REORDER = (2, 3, 0, 1)

EXPECTED_REPORT_PAGE_WORDS = {
    23: "This guidance was recorded.",
    24: (
        "We could not confirm that this guidance was recorded. "
        "Do not wait for confirmation \u2014 call the numbers above."
    ),
    25: "Try recording this guidance again",
}
EXPECTED_ROW_14_SUFFIX = (
    "If you need help now, contact your campus safety office. "
    "In an emergency, call 911."
)

NON_ACTIVATION_GUARDS = (
    "Seating authorizes these 25 sentences as the wording for the places the "
    "table names, and nothing more.",
    "It authorizes no real use: no real campus, no real member reading them "
    "and no real people's data.",
    "Any sentence for members that the table does not hold, and any change to "
    "one of these 25, is not seated by ruling 325 and needs him to seat it.",
)

_RULING_325_RE = re.compile(
    r"<!-- BEGIN ruling 325\b.*?-->(.*?)<!-- END ruling 325 -->",
    re.S,
)
_SUMMARY_TALLY_RE = re.compile(
    r"He seated (\d+) of them as drafted, (\d+) with the orchestrator's "
    r"revision and (\d+) in his own words, and he held none\."
)
_PYTHON_TARGET_RE = re.compile(
    r"\A(?P<path>packages/spine/api/member_(?:code|record)\.py)\s+"
    r"(?P<symbol>[A-Z][A-Z0-9_]*)(?:\[(?P<key>[a-z][a-z0-9_]*)\])?\Z"
)
_STATUS_DIV_RE = re.compile(
    r"<div\b[^>]*role=['\"]status['\"][^>]*>(?:(?!</div\s*>).)*?</div>",
    re.S,
)
_CONFIRMED_BRANCH_RE = re.compile(
    r"\{confirmationState\s*===\s*['\"]confirmed['\"]\s*&&\s*(.*?)\s*\}",
    re.S,
)
_FAILED_FRAGMENT_RE = re.compile(
    r"\{\(confirmationState\s*===\s*['\"]failed['\"]\s*\|\|\s*"
    r"confirmationState\s*===\s*['\"]retrying['\"]\)\s*&&\s*\(\s*<>"
    r"(.*?)</>\s*\)\s*\}",
    re.S,
)


@dataclass(frozen=True)
class SeatedRow:
    number: int
    where: str
    sentence: str
    mode: str


def _read_rulings_text() -> str:
    return RULINGS_PATH.read_text(encoding="utf-8")


def _read_report_page_text() -> str:
    return REPORT_PAGE_PATH.read_text(encoding="utf-8")


def _member_code_namespace() -> dict[str, object]:
    return dict(vars(member_code))


def _member_record_namespace() -> dict[str, object] | None:
    if not (REPO / MEMBER_RECORD_REL).is_file():
        return None
    mod = importlib.import_module("packages.spine.api.member_record")
    return dict(vars(mod))


def _normalize_jsx_text(raw: str) -> str:
    return " ".join(raw.split())


def extract_ruling_325_block(rulings_text: str) -> str:
    matches = _RULING_325_RE.findall(rulings_text)
    if len(matches) != 1:
        raise AssertionError(
            f"Expected exactly 1 Ruling 325 block in PRODUCT_RULINGS.md, "
            f"found {len(matches)}"
        )
    return matches[0]


def parse_ruling_325_table(block: str) -> list[SeatedRow]:
    lines = block.splitlines()
    header_idx = None
    expected_header = (
        "| Row | Where it is to appear | The sentence as seated "
        "| How he seated it |"
    )
    for idx, line in enumerate(lines):
        if line.strip() == expected_header:
            header_idx = idx
            break
    if header_idx is None:
        raise AssertionError("Ruling 325 seating table header not found")
    if header_idx + 1 >= len(lines) or not lines[header_idx + 1].strip().startswith("|---"):
        raise AssertionError("Ruling 325 seating table separator row missing")

    rows: list[SeatedRow] = []
    for line in lines[header_idx + 2:]:
        stripped = line.strip()
        if not stripped.startswith("|"):
            break
        if not stripped.endswith("|"):
            raise AssertionError(f"Malformed table row (no trailing pipe): {line!r}")
        cells = [cell.strip() for cell in stripped[1:-1].split("|")]
        if len(cells) != 4:
            raise AssertionError(
                f"Expected 4 columns in Ruling 325 table row, got {len(cells)}: {line!r}"
            )
        raw_num, where, raw_sentence, mode = cells
        if not raw_num.isdigit():
            raise AssertionError(f"Non-integer row number {raw_num!r}")
        if not where:
            raise AssertionError(f"Row {raw_num}: empty target surface column")
        if not (raw_sentence.startswith(OPEN_QUOTE) and raw_sentence.endswith(CLOSE_QUOTE)):
            raise AssertionError(
                f"Row {raw_num}: sentence cell must be wrapped strictly in "
                f"curly quotes {OPEN_QUOTE}...{CLOSE_QUOTE}, got {raw_sentence!r}"
            )
        sentence = raw_sentence[1:-1]
        if not sentence:
            raise AssertionError(f"Row {raw_num}: empty seated sentence")
        if mode not in ALLOWED_MODES:
            raise AssertionError(
                f"Row {raw_num}: unexpected seating mode {mode!r} "
                f"(allowed: {ALLOWED_MODES})"
            )
        rows.append(SeatedRow(int(raw_num), where, sentence, mode))
    return rows


def parse_ruling_325_summary_tally(block: str) -> dict[str, int]:
    matches = _SUMMARY_TALLY_RE.findall(block)
    if len(matches) != 1:
        raise AssertionError(
            f"Expected exactly 1 seating-mode summary sentence in Ruling 325, "
            f"found {len(matches)}"
        )
    drafted, revised, own = (int(v) for v in matches[0])
    return {
        "as drafted": drafted,
        "the orchestrator's revision": revised,
        "his own words": own,
    }


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=\.) ", text)
    if not parts or any(not p for p in parts):
        raise AssertionError(f"Could not split seated text cleanly: {text!r}")
    return parts


def parse_python_target(where: str) -> tuple[str, str, str | None]:
    match = _PYTHON_TARGET_RE.match(where)
    if match is None:
        raise AssertionError(f"Unexpected Python target spec in Ruling 325: {where!r}")
    return match.group("path"), match.group("symbol"), match.group("key")


def _extract_jsx_elements(fragment: str, tag: str) -> list[str]:
    """Extract inner text of every `<tag ...>...</tag>` honoring JSX `{...}` attributes."""
    results: list[str] = []
    open_re = re.compile(rf"<{re.escape(tag)}(?=[\s>/])")
    close_token = f"</{tag}>"
    pos = 0
    while True:
        match = open_re.search(fragment, pos)
        if match is None:
            break
        i = match.end()
        brace_depth = 0
        quote: str | None = None
        open_end = None
        self_closing = False
        while i < len(fragment):
            ch = fragment[i]
            if quote is not None:
                if ch == "\\" and i + 1 < len(fragment):
                    i += 2
                    continue
                if ch == quote:
                    quote = None
            else:
                if ch in ("'", '"', "`"):
                    quote = ch
                elif ch == "{":
                    brace_depth += 1
                elif ch == "}":
                    brace_depth = max(0, brace_depth - 1)
                elif brace_depth == 0:
                    if fragment[i:i + 2] == "/>":
                        self_closing = True
                        open_end = i + 2
                        break
                    if ch == ">":
                        open_end = i + 1
                        break
            i += 1
        if open_end is None:
            raise AssertionError(f"Unclosed <{tag}> opening tag in JSX fragment")
        if self_closing:
            pos = open_end
            continue
        close_idx = fragment.find(close_token, open_end)
        if close_idx == -1:
            raise AssertionError(f"Missing {close_token} closing tag in JSX fragment")
        results.append(fragment[open_end:close_idx])
        pos = close_idx + len(close_token)
    return results


def extract_report_page_confirmation_words(source: str) -> dict[int, str]:
    """Extract Rows 23, 24, and 25 from ReportPage.tsx by JSX structure (never line numbers)."""
    candidates = [
        m.group(0)
        for m in _STATUS_DIV_RE.finditer(source)
        if "confirmationState" in m.group(0) and "<div" not in m.group(0)[4:]
    ]
    if len(candidates) != 1:
        raise AssertionError(
            f"Expected exactly 1 confirmation status <div> in {REPORT_PAGE_REL}, "
            f"found {len(candidates)}"
        )
    status_block = candidates[0]

    confirmed_branches = _CONFIRMED_BRANCH_RE.findall(status_block)
    if len(confirmed_branches) != 1:
        raise AssertionError(
            f"Expected exactly 1 confirmed branch in confirmation status block, "
            f"found {len(confirmed_branches)}"
        )
    confirmed_p = _extract_jsx_elements(confirmed_branches[0], "p")
    if len(confirmed_p) != 1:
        raise AssertionError(
            f"Expected exactly 1 confirmed <p> in confirmation status block, "
            f"found {len(confirmed_p)}"
        )

    failed_fragments = _FAILED_FRAGMENT_RE.findall(status_block)
    if len(failed_fragments) != 1:
        raise AssertionError(
            f"Expected exactly 1 failed/retrying fragment in confirmation "
            f"status block, found {len(failed_fragments)}"
        )
    failed_block = failed_fragments[0]

    failed_p = _extract_jsx_elements(failed_block, "p")
    if len(failed_p) != 1:
        raise AssertionError(
            f"Expected exactly 1 <p> inside failed/retrying branch, "
            f"found {len(failed_p)}"
        )

    retry_buttons = _extract_jsx_elements(failed_block, "button")
    if len(retry_buttons) != 1:
        raise AssertionError(
            f"Expected exactly 1 <button> inside failed/retrying branch, "
            f"found {len(retry_buttons)}"
        )

    return {
        23: _normalize_jsx_text(confirmed_p[0]),
        24: _normalize_jsx_text(failed_p[0]),
        25: _normalize_jsx_text(retry_buttons[0]),
    }


def expected_row_sentence(
    row: SeatedRow,
    reordered_rows: Mapping[int, tuple[int, ...]] | None = None,
) -> str:
    if reordered_rows and row.number in reordered_rows:
        order = reordered_rows[row.number]
        sentences = split_sentences(row.sentence)
        if len(sentences) != len(order) or sorted(order) != list(range(len(sentences))):
            raise AssertionError(
                f"Row {row.number}: reorder {order!r} does not match "
                f"{len(sentences)} sentences"
            )
        return " ".join(sentences[i] for i in order)
    return row.sentence


def check_python_module_parity(
    rows: list[SeatedRow],
    module_rel_path: str,
    namespace: Mapping[str, object] | None,
    *,
    reordered_rows: Mapping[int, tuple[int, ...]] | None = None,
) -> list[str]:
    """Check every seated symbol present in `namespace` for `module_rel_path`.

    Absent modules (`namespace is None`) and unbuilt symbols are skipped so
    unbuilt slices stay forward-compatible, while every defined seated symbol
    or mapping entry must match Ruling 325 byte-for-byte.
    """
    if namespace is None:
        return []

    mismatches: list[str] = []
    for row in rows:
        if not row.where.startswith(f"{module_rel_path} "):
            continue
        _path, symbol, key = parse_python_target(row.where)
        if symbol not in namespace:
            continue
        expected = expected_row_sentence(row, reordered_rows=reordered_rows)
        value = namespace[symbol]
        if key is None:
            if not isinstance(value, str):
                mismatches.append(
                    f"Row {row.number} ({symbol}): expected str, got {type(value).__name__}"
                )
            elif value != expected:
                mismatches.append(
                    f"Row {row.number} ({symbol}): drifted from Ruling 325 "
                    f"(expected {expected!r}, got {value!r})"
                )
        else:
            if not isinstance(value, Mapping):
                mismatches.append(
                    f"Row {row.number} ({symbol}[{key}]): expected Mapping, "
                    f"got {type(value).__name__}"
                )
            elif key in value:
                entry = value[key]
                if not isinstance(entry, str):
                    mismatches.append(
                        f"Row {row.number} ({symbol}[{key}]): expected str, "
                        f"got {type(entry).__name__}"
                    )
                elif entry != expected:
                    mismatches.append(
                        f"Row {row.number} ({symbol}[{key}]): drifted from "
                        f"Ruling 325 (expected {expected!r}, got {entry!r})"
                    )
    return mismatches


def _load_seated_rows() -> tuple[str, list[SeatedRow], dict[int, SeatedRow]]:
    block = extract_ruling_325_block(_read_rulings_text())
    rows = parse_ruling_325_table(block)
    by_num = {row.number: row for row in rows}
    return block, rows, by_num


class Ruling325TableIntegrityTest(unittest.TestCase):
    """Authoritative 25-row seating table integrity in `PRODUCT_RULINGS.md`."""

    def test_table_has_exact_contiguous_rows_1_to_25(self):
        _block, rows, _by_num = _load_seated_rows()
        numbers = [row.number for row in rows]
        self.assertEqual(
            numbers,
            list(range(1, 26)),
            "Ruling 325 must hold exact contiguous rows 1..25 with zero "
            "gaps and zero duplicates",
        )
        for row in rows:
            with self.subTest(row=row.number):
                self.assertTrue(row.where.strip())
                self.assertTrue(row.sentence.strip())
                self.assertIn(row.mode, ALLOWED_MODES)

    def test_seating_mode_tally_matches_prose_summary(self):
        block, rows, _by_num = _load_seated_rows()
        summary_tally = parse_ruling_325_summary_tally(block)
        table_tally = dict(Counter(row.mode for row in rows))
        self.assertEqual(summary_tally, EXPECTED_TALLY)
        self.assertEqual(table_tally, EXPECTED_TALLY)
        self.assertEqual(sum(table_tally.values()), 25)

    def test_non_activation_and_scope_guards_intact(self):
        block, _rows, _by_num = _load_seated_rows()
        for guard in NON_ACTIVATION_GUARDS:
            with self.subTest(guard=guard[:48]):
                self.assertIn(guard, block)

    def test_target_surfaces_partition_across_three_named_files(self):
        _block, rows, _by_num = _load_seated_rows()
        seen_targets: set[tuple[str, str, str | None]] = set()
        for row in rows:
            if 1 <= row.number <= 16:
                path, symbol, key = parse_python_target(row.where)
                self.assertEqual(path, MEMBER_CODE_REL)
                self.assertIsNone(key)
                self.assertNotIn((path, symbol, key), seen_targets)
                seen_targets.add((path, symbol, key))
            elif 17 <= row.number <= 22:
                path, symbol, key = parse_python_target(row.where)
                self.assertEqual(path, MEMBER_RECORD_REL)
                self.assertNotIn((path, symbol, key), seen_targets)
                seen_targets.add((path, symbol, key))
            else:
                self.assertIn(row.number, (23, 24, 25))
                self.assertTrue(
                    row.where.startswith(f"{REPORT_PAGE_REL} "),
                    f"Row {row.number} must target {REPORT_PAGE_REL}, got {row.where!r}",
                )


class ReportPageSeatedParityTest(unittest.TestCase):
    """Two-way static source parity for Rows 23–25 in `web/src/ReportPage.tsx`."""

    def test_rows_23_to_25_match_report_page_byte_for_byte(self):
        _block, _rows, by_num = _load_seated_rows()
        live = extract_report_page_confirmation_words(_read_report_page_text())
        self.assertEqual(sorted(live), [23, 24, 25])
        for row_num in (23, 24, 25):
            with self.subTest(row=row_num):
                seated = by_num[row_num].sentence
                self.assertEqual(seated, EXPECTED_REPORT_PAGE_WORDS[row_num])
                self.assertEqual(
                    live[row_num],
                    seated,
                    f"ReportPage.tsx Row {row_num} drifted from Ruling 325",
                )

    def test_no_draft_mark_or_markup_injected_into_seated_literals(self):
        live = extract_report_page_confirmation_words(_read_report_page_text())
        for row_num, text in live.items():
            with self.subTest(row=row_num):
                lower = text.lower()
                self.assertNotIn("draft", lower)
                self.assertNotIn("not seated", lower)
                self.assertNotIn("<", text)
                self.assertNotIn(">", text)


class MemberCodeRow10ParityTest(unittest.TestCase):
    """Exact live parity for Row 10 in `packages/spine/api/member_code.py`."""

    def test_code_message_is_exact_warning_first_permutation_of_row_10(self):
        _block, _rows, by_num = _load_seated_rows()
        row10_sentences = split_sentences(by_num[10].sentence)
        self.assertEqual(len(row10_sentences), 4)
        self.assertEqual(" ".join(row10_sentences), by_num[10].sentence)

        expected_reordered = " ".join(row10_sentences[i] for i in ROW_10_REORDER)
        live = member_code.CODE_MESSAGE
        self.assertEqual(live, expected_reordered)

        live_sentences = split_sentences(live)
        self.assertEqual(len(live_sentences), 4)
        self.assertEqual(Counter(live_sentences), Counter(row10_sentences))
        self.assertEqual(
            live_sentences,
            [row10_sentences[i] for i in ROW_10_REORDER],
        )
        self.assertNotIn("draft", live.lower())
        self.assertNotIn("not seated", live.lower())

    def test_code_message_placeholders_and_fictional_formatting(self):
        _block, _rows, by_num = _load_seated_rows()
        row10_fields = [
            (name, spec, conv)
            for _lit, name, spec, conv in string.Formatter().parse(by_num[10].sentence)
            if name is not None
        ]
        live_fields = [
            (name, spec, conv)
            for _lit, name, spec, conv in string.Formatter().parse(member_code.CODE_MESSAGE)
            if name is not None
        ]
        expected_fields = [("code", "", None), ("minutes", "", None)]
        self.assertEqual(row10_fields, expected_fields)
        self.assertEqual(live_fields, expected_fields)

        rendered = member_code.CODE_MESSAGE.format(code="123456", minutes=10)
        self.assertEqual(
            rendered,
            "Do not share it with anyone. If you did not ask for it, ignore "
            "this message. Your sign-in code is 123456. It expires in 10 minutes.",
        )
        self.assertNotIn("{", rendered)
        self.assertNotIn("}", rendered)
        self.assertIsNone(re.search(r"\d{10}", rendered))


class AskDoorRow14ParityTest(unittest.TestCase):
    """Exact live parity for Row 14 suffix in `packages/spine/api/ask_door.py`."""

    def test_ask_door_row_14_matches_exact_seated_suffix(self):
        _block, _rows, by_num = _load_seated_rows()
        row14_text = by_num[14].sentence
        row14_sentences = split_sentences(row14_text)
        self.assertEqual(len(row14_sentences), 4)
        self.assertEqual(" ".join(row14_sentences), row14_text)

        expected_suffix = " ".join(row14_sentences[-2:])
        self.assertEqual(expected_suffix, EXPECTED_ROW_14_SUFFIX)
        self.assertTrue(row14_text.endswith(ask_door.ROW_14))
        self.assertEqual(ask_door.ROW_14, expected_suffix)
        self.assertNotIn("draft", ask_door.ROW_14.lower())
        self.assertNotIn("not seated", ask_door.ROW_14.lower())


class ForwardParityGuardTest(unittest.TestCase):
    """Forward-parity guard for Rows 1–9, 11–16 (`member_code`) and 17–22 (`member_record`)."""

    def test_live_member_code_and_optional_member_record_have_zero_drift(self):
        _block, rows, _by_num = _load_seated_rows()
        code_ns = _member_code_namespace()
        self.assertIn("CODE_MESSAGE", code_ns)
        self.assertEqual(
            check_python_module_parity(
                rows,
                MEMBER_CODE_REL,
                code_ns,
                reordered_rows={10: ROW_10_REORDER},
            ),
            [],
        )
        record_ns = _member_record_namespace()
        self.assertEqual(
            check_python_module_parity(rows, MEMBER_RECORD_REL, record_ns),
            [],
        )

    def test_forward_parity_accepts_exact_future_rows_for_both_modules(self):
        _block, rows, _by_num = _load_seated_rows()
        reordered = {10: ROW_10_REORDER}
        future_code_ns: dict[str, object] = {
            "TTL_MINUTES": 10,
            "HELPER_FLAG": True,
        }
        future_record_ns: dict[str, object] = {
            "PAGE_SIZE": 25,
        }
        kind_labels: dict[str, str] = {}
        for row in rows:
            if row.where.startswith(f"{MEMBER_CODE_REL} "):
                _path, sym, _key = parse_python_target(row.where)
                future_code_ns[sym] = expected_row_sentence(row, reordered_rows=reordered)
            elif row.where.startswith(f"{MEMBER_RECORD_REL} "):
                _path, sym, key = parse_python_target(row.where)
                if key is None:
                    future_record_ns[sym] = row.sentence
                else:
                    kind_labels[key] = row.sentence
                    future_record_ns[sym] = kind_labels

        self.assertEqual(
            check_python_module_parity(
                rows, MEMBER_CODE_REL, future_code_ns, reordered_rows=reordered
            ),
            [],
        )
        self.assertEqual(
            check_python_module_parity(rows, MEMBER_RECORD_REL, future_record_ns),
            [],
        )

    def test_forward_parity_rejects_drifted_future_rows_and_wrong_types(self):
        _block, rows, by_num = _load_seated_rows()
        reordered = {10: ROW_10_REORDER}

        drifted_code = {
            "FORM_TITLE": by_num[1].sentence + ".",
            "FORM_MESSAGE": by_num[2].sentence.replace("campus", "school"),
            "STALE_MESSAGE": 42,
        }
        code_errors = check_python_module_parity(
            rows, MEMBER_CODE_REL, drifted_code, reordered_rows=reordered
        )
        self.assertEqual(len(code_errors), 3)
        self.assertTrue(any("Row 1 (FORM_TITLE)" in e for e in code_errors))
        self.assertTrue(any("Row 2 (FORM_MESSAGE)" in e for e in code_errors))
        self.assertTrue(any("Row 14 (STALE_MESSAGE)" in e for e in code_errors))

        drifted_record = {
            "RECORD_TITLE": by_num[17].sentence.lower(),
            "KIND_LABELS": {
                "delivery": by_num[19].sentence + "!",
                "declared_dependency": by_num[20].sentence,
            },
            "SIGNED_OUT_MESSAGE": by_num[22].sentence.replace("window", "tab"),
        }
        record_errors = check_python_module_parity(
            rows, MEMBER_RECORD_REL, drifted_record
        )
        self.assertEqual(len(record_errors), 3)
        self.assertTrue(any("Row 17 (RECORD_TITLE)" in e for e in record_errors))
        self.assertTrue(any("Row 19 (KIND_LABELS[delivery])" in e for e in record_errors))
        self.assertTrue(any("Row 22 (SIGNED_OUT_MESSAGE)" in e for e in record_errors))

        bad_mapping = {"KIND_LABELS": ["not", "a", "mapping"]}
        mapping_errors = check_python_module_parity(
            rows, MEMBER_RECORD_REL, bad_mapping
        )
        self.assertEqual(len(mapping_errors), 2)
        self.assertTrue(any("Row 19 (KIND_LABELS[delivery])" in e for e in mapping_errors))
        self.assertTrue(
            any("Row 20 (KIND_LABELS[declared_dependency])" in e for e in mapping_errors)
        )


if __name__ == "__main__":
    unittest.main()
