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
     structurally from the confirmation status block after stripping JS/JSX
     comments (`{/* ... */}`, `/* ... */`, `// ...`) and using brace-balanced
     JSX scanning (never line numbers): exact byte-for-byte match against
     parsed rows 23, 24, and 25, with no `DRAFT` mark, nested markup, or
     sibling unseated elements/text inside the `confirmed` or
     `failed`/`retrying` branches. (The enclosing status container still
     renders a separate sibling `<small>DRAFT — not seated</small>` element
     outside those two branches.)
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
     any drifted seated constant, wrong type, empty mapping, key typo, or
     extra unseated mapping key fails immediately.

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
_STATUS_ROLE_RE = re.compile(r"\brole\s*=\s*['\"]status['\"]")
_CONFIRMED_PREFIX_RE = re.compile(
    r"\{\s*confirmationState\s*===\s*['\"]confirmed['\"]\s*&&\s*",
    re.S,
)
_FAILED_PREFIX_RE = re.compile(
    r"\{\s*\(?\s*confirmationState\s*===\s*['\"]failed['\"]\s*\|\|\s*"
    r"confirmationState\s*===\s*['\"]retrying['\"]\s*\)?\s*&&\s*",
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


def _is_word_apostrophe(source: str, idx: int) -> bool:
    return (
        source[idx] == "'"
        and idx > 0
        and idx + 1 < len(source)
        and source[idx - 1].isalnum()
        and source[idx + 1].isalnum()
    )


def strip_js_jsx_comments(source: str) -> str:
    """Strip JSX `{/* ... */}`, JS `/* ... */`, and JS `// ...` comments.

    Honors single-quoted, double-quoted, and backtick template literals (with
    backslash escapes) so comment delimiters inside string literals are never
    stripped.
    """
    out: list[str] = []
    n = len(source)
    i = 0
    quote: str | None = None
    while i < n:
        ch = source[i]
        if quote is not None:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(source[i + 1])
                i += 2
                continue
            if ch == quote or (quote in ("'", '"') and ch == "\n"):
                quote = None
            i += 1
            continue

        if ch in ("'", '"', "`") and not _is_word_apostrophe(source, i):
            quote = ch
            out.append(ch)
            i += 1
            continue

        # JSX comment: `{/* ... */}` (with optional whitespace inside braces).
        if ch == "{":
            j = i + 1
            while j < n and source[j] in " \t\r\n":
                j += 1
            if source[j:j + 2] == "/*":
                end = source.find("*/", j + 2)
                if end != -1:
                    k = end + 2
                    while k < n and source[k] in " \t\r\n":
                        k += 1
                    if k < n and source[k] == "}":
                        newlines = source[i:k + 1].count("\n")
                        out.append("\n" * newlines if newlines else " ")
                        i = k + 1
                        continue

        # JS block comment: `/* ... */`.
        if source[i:i + 2] == "/*":
            end = source.find("*/", i + 2)
            if end == -1:
                newlines = source[i:].count("\n")
                out.append("\n" * newlines if newlines else " ")
                break
            newlines = source[i:end + 2].count("\n")
            out.append("\n" * newlines if newlines else " ")
            i = end + 2
            continue

        # JS line comment: `// ...` through end of line.
        if source[i:i + 2] == "//":
            nl = source.find("\n", i + 2)
            if nl == -1:
                break
            out.append("\n")
            i = nl + 1
            continue

        out.append(ch)
        i += 1
    return "".join(out)


def _scan_open_tag_end(source: str, start: int) -> tuple[int, bool]:
    """Scan from just after `<tag` to the matching `>` or `/>`, honoring JSX `{...}`."""
    i = start
    n = len(source)
    brace_depth = 0
    quote: str | None = None
    while i < n:
        ch = source[i]
        if quote is not None:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == quote or (quote in ("'", '"') and ch == "\n"):
                quote = None
        else:
            if ch in ("'", '"', "`") and not _is_word_apostrophe(source, i):
                quote = ch
            elif ch == "{":
                brace_depth += 1
            elif ch == "}":
                brace_depth = max(0, brace_depth - 1)
            elif brace_depth == 0:
                if source[i:i + 2] == "/>":
                    return i + 2, True
                if ch == ">":
                    return i + 1, False
        i += 1
    raise AssertionError("Unclosed JSX opening tag")


def _extract_jsx_elements_with_spans(
    fragment: str,
    tag: str,
) -> list[tuple[str, int, int, str]]:
    """Return `(inner_text, start_idx, end_idx, open_tag_attrs)` for every `<tag ...>...</tag>`.

    Supports nested `<tag>` elements and arbitrary JSX `{...}` attribute
    expressions (including arrow functions and numeric/object braces).
    """
    results: list[tuple[str, int, int, str]] = []
    open_re = re.compile(rf"<{re.escape(tag)}(?=[\s>/])")
    close_re = re.compile(rf"</{re.escape(tag)}\s*>")
    pos = 0
    while True:
        match = open_re.search(fragment, pos)
        if match is None:
            break
        open_end, self_closing = _scan_open_tag_end(fragment, match.end())
        if self_closing:
            pos = open_end
            continue
        attrs = fragment[match.end():open_end - 1]
        depth = 1
        scan = open_end
        close_match = None
        while depth > 0:
            next_open = open_re.search(fragment, scan)
            next_close = close_re.search(fragment, scan)
            if next_close is None:
                raise AssertionError(f"Missing </{tag}> closing tag in JSX fragment")
            if next_open is not None and next_open.start() < next_close.start():
                nested_end, nested_self = _scan_open_tag_end(fragment, next_open.end())
                if not nested_self:
                    depth += 1
                scan = nested_end
            else:
                depth -= 1
                if depth == 0:
                    close_match = next_close
                scan = next_close.end()
        assert close_match is not None
        inner = fragment[open_end:close_match.start()]
        results.append((inner, match.start(), close_match.end(), attrs))
        pos = close_match.end()
    return results


def _extract_brace_expressions(
    source: str,
    prefix_re: re.Pattern[str],
) -> list[str]:
    """Extract balanced `{ <prefix> <expr> }` bodies honoring quotes and nested braces."""
    results: list[str] = []
    n = len(source)
    pos = 0
    while True:
        match = prefix_re.search(source, pos)
        if match is None:
            break
        i = match.end()
        depth = 1
        quote: str | None = None
        close_idx = None
        while i < n:
            ch = source[i]
            if quote is not None:
                if ch == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ch == quote or (quote in ("'", '"') and ch == "\n"):
                    quote = None
            else:
                if ch in ("'", '"', "`") and not _is_word_apostrophe(source, i):
                    quote = ch
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        close_idx = i
                        break
            i += 1
        if close_idx is None:
            raise AssertionError("Unclosed JSX brace expression")
        results.append(source[match.end():close_idx])
        pos = close_idx + 1
    return results


def _unwrap_jsx_container(expr: str) -> str:
    """Unwrap balanced outer `(...)` and/or `<>...</>` wrappers around a branch body."""
    text = expr.strip()
    while True:
        changed = False
        if text.startswith("(") and text.endswith(")"):
            depth = 0
            quote: str | None = None
            wraps_whole = True
            idx = 0
            while idx < len(text):
                ch = text[idx]
                if quote is not None:
                    if ch == "\\" and idx + 1 < len(text):
                        idx += 2
                        continue
                    if ch == quote or (quote in ("'", '"') and ch == "\n"):
                        quote = None
                else:
                    if ch in ("'", '"', "`") and not _is_word_apostrophe(text, idx):
                        quote = ch
                    elif ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                        if depth == 0 and idx != len(text) - 1:
                            wraps_whole = False
                            break
                idx += 1
            if wraps_whole and depth == 0:
                text = text[1:-1].strip()
                changed = True
        if text.startswith("<>") and text.endswith("</>"):
            depth = 0
            quote = None
            pos = 0
            wraps_whole = True
            while pos < len(text):
                ch = text[pos]
                if quote is not None:
                    if ch == "\\" and pos + 1 < len(text):
                        pos += 2
                        continue
                    if ch == quote or (quote in ("'", '"') and ch == "\n"):
                        quote = None
                    pos += 1
                    continue
                if ch in ("'", '"', "`") and not _is_word_apostrophe(text, pos):
                    quote = ch
                    pos += 1
                elif text.startswith("<>", pos):
                    depth += 1
                    pos += 2
                elif text.startswith("</>", pos):
                    depth -= 1
                    pos += 3
                    if depth == 0 and pos != len(text):
                        wraps_whole = False
                        break
                else:
                    pos += 1
            if wraps_whole and depth == 0:
                text = text[2:-3].strip()
                changed = True
        if not changed:
            return text


def _assert_no_sibling_content(branch_body: str, spans: list[tuple[int, int]], label: str) -> None:
    """Assert removing matched element spans leaves zero remaining markup or text."""
    ordered = sorted(spans)
    pieces: list[str] = []
    cursor = 0
    for start, end in ordered:
        if start < cursor:
            raise AssertionError(f"Overlapping matched spans in {label}")
        pieces.append(branch_body[cursor:start])
        cursor = end
    pieces.append(branch_body[cursor:])
    leftover = "".join(pieces).strip()
    if leftover:
        raise AssertionError(
            f"Unexpected sibling markup/text inside {label} branch: {leftover!r}"
        )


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


def extract_report_page_confirmation_words(source: str) -> dict[int, str]:
    """Extract Rows 23, 24, and 25 from ReportPage.tsx by JSX structure (never line numbers).

    Strips JS/JSX comments first, locates the confirmation `<div role="status">`
    block, extracts the `confirmed` and `failed`/`retrying` branches with
    brace-balanced scanning, and rejects any sibling unseated elements or text
    inside either branch.
    """
    cleaned = strip_js_jsx_comments(source)
    status_divs = [
        inner
        for inner, _s, _e, attrs in _extract_jsx_elements_with_spans(cleaned, "div")
        if _STATUS_ROLE_RE.search(attrs)
        and "confirmationState" in inner
        and not re.search(r"<div(?=[\s>/])", inner)
    ]
    if len(status_divs) != 1:
        raise AssertionError(
            f"Expected exactly 1 confirmation status <div> in {REPORT_PAGE_REL}, "
            f"found {len(status_divs)}"
        )
    status_block = status_divs[0]

    confirmed_branches = _extract_brace_expressions(status_block, _CONFIRMED_PREFIX_RE)
    if len(confirmed_branches) != 1:
        raise AssertionError(
            f"Expected exactly 1 confirmed branch in confirmation status block, "
            f"found {len(confirmed_branches)}"
        )
    confirmed_body = _unwrap_jsx_container(confirmed_branches[0])
    confirmed_p = _extract_jsx_elements_with_spans(confirmed_body, "p")
    if len(confirmed_p) != 1:
        raise AssertionError(
            f"Expected exactly 1 confirmed <p> in confirmation status block, "
            f"found {len(confirmed_p)}"
        )
    _assert_no_sibling_content(
        confirmed_body,
        [(confirmed_p[0][1], confirmed_p[0][2])],
        "confirmed",
    )

    failed_branches = _extract_brace_expressions(status_block, _FAILED_PREFIX_RE)
    if len(failed_branches) != 1:
        raise AssertionError(
            f"Expected exactly 1 failed/retrying branch in confirmation "
            f"status block, found {len(failed_branches)}"
        )
    failed_body = _unwrap_jsx_container(failed_branches[0])

    failed_p = _extract_jsx_elements_with_spans(failed_body, "p")
    if len(failed_p) != 1:
        raise AssertionError(
            f"Expected exactly 1 <p> inside failed/retrying branch, "
            f"found {len(failed_p)}"
        )

    retry_buttons = _extract_jsx_elements_with_spans(failed_body, "button")
    if len(retry_buttons) != 1:
        raise AssertionError(
            f"Expected exactly 1 <button> inside failed/retrying branch, "
            f"found {len(retry_buttons)}"
        )
    _assert_no_sibling_content(
        failed_body,
        [
            (failed_p[0][1], failed_p[0][2]),
            (retry_buttons[0][1], retry_buttons[0][2]),
        ],
        "failed/retrying",
    )

    return {
        23: _normalize_jsx_text(confirmed_p[0][0]),
        24: _normalize_jsx_text(failed_p[0][0]),
        25: _normalize_jsx_text(retry_buttons[0][0]),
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
    unbuilt slices stay forward-compatible. Every defined seated constant must
    match Ruling 325 byte-for-byte, and every defined seated mapping symbol
    (e.g., `KIND_LABELS`) must be a non-empty `Mapping` with zero unexpected or
    misspelled keys and exact byte-for-byte values for every present key.
    """
    if namespace is None:
        return []

    mismatches: list[str] = []
    mapping_rows: dict[str, dict[str, SeatedRow]] = {}
    for row in rows:
        if not row.where.startswith(f"{module_rel_path} "):
            continue
        _path, symbol, key = parse_python_target(row.where)
        if key is not None:
            mapping_rows.setdefault(symbol, {})[key] = row
            continue
        if symbol not in namespace:
            continue
        expected = expected_row_sentence(row, reordered_rows=reordered_rows)
        value = namespace[symbol]
        if not isinstance(value, str):
            mismatches.append(
                f"Row {row.number} ({symbol}): expected str, got {type(value).__name__}"
            )
        elif value != expected:
            mismatches.append(
                f"Row {row.number} ({symbol}): drifted from Ruling 325 "
                f"(expected {expected!r}, got {value!r})"
            )

    for symbol, key_to_row in mapping_rows.items():
        if symbol not in namespace:
            continue
        value = namespace[symbol]
        if not isinstance(value, Mapping):
            for key, row in key_to_row.items():
                mismatches.append(
                    f"Row {row.number} ({symbol}[{key}]): expected Mapping, "
                    f"got {type(value).__name__}"
                )
            continue
        if len(value) == 0:
            mismatches.append(
                f"{symbol}: seated mapping is empty "
                f"(expected keys from {sorted(key_to_row)})"
            )
            continue
        unexpected = sorted(
            (k for k in value.keys() if k not in key_to_row),
            key=repr,
        )
        if unexpected:
            mismatches.append(
                f"{symbol}: unexpected/unseated key(s) {unexpected!r} "
                f"(allowed: {sorted(key_to_row)})"
            )
        for key, row in key_to_row.items():
            if key not in value:
                continue
            expected = expected_row_sentence(row, reordered_rows=reordered_rows)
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

    _JSX_FIXTURE = (
        '<div role="status" aria-live="polite">\n'
        "  {confirmationState === 'confirmed' && <p>This guidance was recorded.</p>}\n"
        "  {(confirmationState === 'failed' || confirmationState === 'retrying') && (\n"
        "    <>\n"
        "      <p>We could not confirm that this guidance was recorded. Do not\n"
        "        wait for confirmation \u2014 call the numbers above.</p>\n"
        "      <button type=\"button\" onClick={() => { void confirmRender(true) }}\n"
        "              disabled={confirmationState === 'retrying'}>\n"
        "        Try recording this guidance again\n"
        "      </button>\n"
        "    </>\n"
        "  )}\n"
        "  {confirmationState !== 'pending' && <small>DRAFT \u2014 not seated</small>}\n"
        "</div>\n"
    )

    def test_commented_out_status_block_or_seated_elements_are_rejected(self):
        src = self._JSX_FIXTURE
        self.assertEqual(extract_report_page_confirmation_words(src), EXPECTED_REPORT_PAGE_WORDS)

        status_chunk = src.strip()
        row23_branch = "{confirmationState === 'confirmed' && <p>This guidance was recorded.</p>}"
        row23_el = "<p>This guidance was recorded.</p>"
        row24_el = (
            "<p>We could not confirm that this guidance was recorded. Do not\n"
            "        wait for confirmation \u2014 call the numbers above.</p>"
        )
        row25_el = (
            "<button type=\"button\" onClick={() => { void confirmRender(true) }}\n"
            "              disabled={confirmationState === 'retrying'}>\n"
            "        Try recording this guidance again\n"
            "      </button>"
        )

        comment_mutations = [
            # A17: entire confirmation status <div> commented out
            ("A17_jsx", f"{{/* {status_chunk} */}}"),
            ("A17_block", f"/* {status_chunk} */"),
            ("A17_line", "\n".join(f"// {line}" for line in status_chunk.splitlines())),
            # A8: confirmed branch commented out
            ("A8_jsx", src.replace(row23_branch, f"{{/* {row23_branch} */}}", 1)),
            ("A8_line", src.replace(row23_branch, f"// {row23_branch}", 1)),
            # A9: Row 23 <p> commented out
            ("A9_jsx", src.replace(row23_el, f"{{/* {row23_el} */}}", 1)),
            ("A9_block", src.replace(row23_el, f"/* {row23_el} */", 1)),
            ("A9_line", src.replace(row23_el, f"// {row23_el}", 1)),
            # A10: Row 24 <p> commented out
            ("A10_jsx", src.replace(row24_el, f"{{/* {row24_el} */}}", 1)),
            ("A10_block", src.replace(row24_el, f"/* {row24_el} */", 1)),
            (
                "A10_line",
                src.replace(
                    row24_el,
                    "\n".join(f"// {line}" for line in row24_el.splitlines()),
                    1,
                ),
            ),
            # A11: Row 25 <button> commented out
            ("A11_jsx", src.replace(row25_el, f"{{/* {row25_el} */}}", 1)),
            ("A11_block", src.replace(row25_el, f"/* {row25_el} */", 1)),
            (
                "A11_line",
                src.replace(
                    row25_el,
                    "\n".join(f"// {line}" for line in row25_el.splitlines()),
                    1,
                ),
            ),
        ]
        for label, mutated in comment_mutations:
            with self.subTest(case=label):
                self.assertNotEqual(mutated, src, f"Mutation {label} was a no-op")
                with self.assertRaises(AssertionError):
                    extract_report_page_confirmation_words(mutated)

        # Positive sanity: strings containing comment-like sequences survive stripping.
        sample = (
            "const u = 'https://example.edu'; const b = `/* keep */`; "
            "{/* drop */} /* drop */ // drop\nconst ok = 1;"
        )
        stripped = strip_js_jsx_comments(sample)
        self.assertIn("'https://example.edu'", stripped)
        self.assertIn("`/* keep */`", stripped)
        self.assertNotIn("drop", stripped)

    def test_confirmed_branch_accepts_jsx_brace_attributes(self):
        # A14: lawful JSX `{...}` expression attribute on Row 23 <p> must pass.
        src = self._JSX_FIXTURE
        with_attr = src.replace(
            "<p>This guidance was recorded.</p>",
            "<p tabIndex={-1}>This guidance was recorded.</p>",
            1,
        )
        self.assertNotEqual(with_attr, src)
        extracted = extract_report_page_confirmation_words(with_attr)
        self.assertEqual(extracted, EXPECTED_REPORT_PAGE_WORDS)

        # Lawful JSX comment inside a branch also passes cleanly.
        with_comment = src.replace(
            "<p>This guidance was recorded.</p>",
            "(<>{/* Ruling 325 row 23 */}<p tabIndex={-1}>This guidance was recorded.</p></>)",
            1,
        )
        self.assertEqual(
            extract_report_page_confirmation_words(with_comment),
            EXPECTED_REPORT_PAGE_WORDS,
        )

    def test_sibling_unseated_markup_in_confirmed_or_failed_branches_is_rejected(self):
        src = self._JSX_FIXTURE
        # A12: sibling unseated element inside failed/retrying branch.
        mutated_failed = src.replace(
            "      </button>",
            "      </button>\n      <span>DRAFT \u2014 extra unseated text</span>",
            1,
        )
        self.assertNotEqual(mutated_failed, src)
        with self.assertRaises(AssertionError):
            extract_report_page_confirmation_words(mutated_failed)

        # A13: sibling unseated element inside confirmed branch.
        mutated_confirmed = src.replace(
            "{confirmationState === 'confirmed' && <p>This guidance was recorded.</p>}",
            "{confirmationState === 'confirmed' && (<><p>This guidance was recorded.</p><span>EXTRA UNSEATED</span></>)}",
            1,
        )
        self.assertNotEqual(mutated_confirmed, src)
        with self.assertRaises(AssertionError):
            extract_report_page_confirmation_words(mutated_confirmed)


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

    def test_forward_parity_rejects_empty_mapping_typos_and_unexpected_keys(self):
        _block, rows, by_num = _load_seated_rows()

        empty_errors = check_python_module_parity(
            rows, MEMBER_RECORD_REL, {"KIND_LABELS": {}}
        )
        self.assertEqual(len(empty_errors), 1)
        self.assertIn("KIND_LABELS", empty_errors[0])
        self.assertIn("empty", empty_errors[0])

        typo_errors = check_python_module_parity(
            rows,
            MEMBER_RECORD_REL,
            {"KIND_LABELS": {"deliveries": by_num[19].sentence}},
        )
        self.assertEqual(len(typo_errors), 1)
        self.assertIn("KIND_LABELS", typo_errors[0])
        self.assertIn("deliveries", typo_errors[0])

        extra_key_errors = check_python_module_parity(
            rows,
            MEMBER_RECORD_REL,
            {
                "KIND_LABELS": {
                    "delivery": by_num[19].sentence,
                    "declared_dependency": by_num[20].sentence,
                    "extra_kind": "Unseated label",
                }
            },
        )
        self.assertEqual(len(extra_key_errors), 1)
        self.assertIn("KIND_LABELS", extra_key_errors[0])
        self.assertIn("extra_kind", extra_key_errors[0])


if __name__ == "__main__":
    unittest.main()
