"""3_Engineering.md section 7: PRODUCT_RULINGS.md citation integrity check.

Every product ruling of the founder in `PRODUCT_RULINGS.md` must declare an
explicit status under the ruling:

- `kept by:` / `kept by (...):` naming at least one real, existing test file
  (and, where cited, real AST-verified non-skipped Python classes/methods/
  functions or lexed active Vitest test blocks/titles);
- `OWED:` with a substantive non-placeholder reason (any partial or
  parenthetical test file or symbol mentioned on that status line is still
  verified on disk/AST); or
- `replaced:` with a substantive reason (for a superseded ruling shown only
  for historical continuity).

Fail-closed by design, zero database dependency, standard library only.

Pre-existing stale citations in `PRODUCT_RULINGS.md` (strictly read-only to
this test; founder-ruled WALL-WORDS document):

- Line 445 (`ruling 2 of 2026-09-02`, inside an `OWED:` partial-reading note):
  `test_session_tool.py (module text)` — that test module was removed in
  commit `5d2dad40` (PR #433, "the lean tree and the engineering law, version
  2.0"). It is pinned as an exact, non-expanding ceiling on `OWED` lines only;
  no `kept by:` citation is allowlisted, no new broken citation can land, and
  if `PRODUCT_RULINGS.md` later removes that reference, this test fails until
  the ceiling entry is deleted too.
"""
from __future__ import annotations

import ast
import dataclasses
import pathlib
import re
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
PRODUCT_RULINGS_PATH = REPO_ROOT / "PRODUCT_RULINGS.md"

#: Specific test roots searched when a status line cites a bare test filename
#: (e.g. `test_appeals.py` or `Holds.test.tsx`). Explicit repo-relative paths
#: are resolved directly against `repo_root`.
PYTHON_TEST_ROOTS = ("packages/spine/tests", "road", "evals")
WEB_TEST_ROOTS = ("web/src",)

#: Exact, non-expanding ceiling for pre-existing stale citations in
#: `PRODUCT_RULINGS.md` (keyed by `(ruling_id, cited_file)` and restricted to
#: `OWED` lines only). Every entry MUST remain observed on disk; if a future
#: founder-approved update to `PRODUCT_RULINGS.md` removes it, this test fails
#: until the entry is deleted here too.
PREEXISTING_STALE_CITATIONS: frozenset[tuple[str, str]] = frozenset(
    {
        ("ruling 2 of 2026-09-02", "test_session_tool.py"),
    }
)

_BEGIN_ONLY_RE = re.compile(r"^[ ]{0,3}<!--\s*BEGIN\b(?:(?!-->).)*-->[ \t]*$")
_END_ONLY_RE = re.compile(r"^[ ]{0,3}<!--\s*END\b(?:(?!-->).)*-->[ \t]*$")
_SINGLE_LINE_VERBATIM_RE = re.compile(
    r"^[ ]{0,3}<!--\s*BEGIN\b(?:(?!-->).)*-->.*<!--\s*END\b(?:(?!-->).)*-->[ \t]*$"
)
_ANY_VERBATIM_MARKER_RE = re.compile(r"<!--\s*(?:BEGIN|END)\b")
_FENCE_OPEN_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$")
_FENCE_CLOSE_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$")

#: Ruling headers: `**...**` (including nested `*italic*`), optional list marker
#: `- **...**` / `* **...**` / `1. **...**`, or `## ` / `### ` subheadings
#: outside verbatim and fenced code blocks.
_BOLD_HEADER_RE = re.compile(
    r"^[ ]{0,3}(?:(?:[-*+]|\d+\.)\s+)?\*\*((?:[^*]|\*(?!\*))+?)\*\*(.*)$"
)
_SUBHEADING_RE = re.compile(r"^[ ]{0,3}#{2,3}\s+(.+?)\s*$")
_STATUS_KEPT_RE = re.compile(r"^[ ]{0,3}kept by(?:\s*\([^)]*\))?:\s*(.*)$")
_STATUS_OWED_RE = re.compile(r"^[ ]{0,3}OWED:\s*(.*)$")
_STATUS_REPLACED_RE = re.compile(r"^[ ]{0,3}replaced:\s*(.*)$")
_NON_CONTINUATION_RE = re.compile(r"^[ ]{0,3}changed by:\s*")

_PLACEHOLDER_REASONS = frozenset({"", "tbd", "n/a", "na", "todo", "none"})

_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_PY_FILE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:(?:\.\./|/)+[\w./-]*|[\w./-]+/)?[\w-]+\.py)"
    r"(?P<close_bt>`)?"
    r"(?:(?P<colons>::(?P<colon_sym>[^\s,;|`)\]]*))|"
    r"\s+(?P<sym_open_bt>`)?(?P<space_sym>[A-Za-z_][\w]*(?:(?:::|\.)[A-Za-z0-9_.:]*)*)(?P<sym_close_bt>`)?)?"
)
_WEB_FILE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:(?:\.\./|/)+[\w./-]*|[\w./-]+/)?(?:[\w-]+\.)+(?:test|spec)\.[tj]sx?)"
    r"(?![\w-])"
)
_BACKTICK_SYM_RE = re.compile(
    r"`(?P<sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:\.|::)[A-Za-z0-9_.:]*)*)`"
)
_CHAINED_SYM_RE = re.compile(
    r"(?:,|\band\b)\s*(?:"
    r"`(?P<bt_sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:\.|::)[A-Za-z0-9_.:]*)*)`"
    r"|(?P<plain_sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:\.|::)[A-Za-z0-9_.:]*)+)"
    r"|(?P<bare_sym>test_[A-Za-z0-9_]+|[A-Z][a-z0-9_]+[A-Z][A-Za-z0-9_]*)"
    r")"
)

_REGEX_PREV_KEYWORDS = frozenset(
    {
        "return",
        "throw",
        "case",
        "in",
        "of",
        "typeof",
        "void",
        "delete",
        "new",
        "yield",
        "await",
        "else",
        "do",
        "export",
        "default",
    }
)
_STMT_COND_KEYWORDS = frozenset({"if", "while", "for", "with"})
_REGEX_PREV_NO_START = frozenset({")", "]", "++", "--"})
_VITEST_DISALLOWED_PREV_KEYWORDS = frozenset(
    {"function", "class", "const", "let", "var", "import", "export"}
)
_VITEST_ACTIVE_MODIFIERS = frozenset({"only", "each", "for", "concurrent", "sequential"})
_VITEST_SKIP_SUITE_MODIFIERS = frozenset({"skip", "skipIf", "todo", "fails", "runIf"})


@dataclasses.dataclass(frozen=True)
class Citation:
    line: int
    status_kind: str  # "kept_by" | "owed" | "replaced"
    kind: str  # "python" | "web"
    raw_file: str
    symbol: str | None = None
    web_title: str | None = None


@dataclasses.dataclass(frozen=True)
class RulingEntry:
    ruling_id: str
    header_line: int
    status_lines: tuple[tuple[int, str, str], ...]  # (lineno, kind, body)
    citations: tuple[Citation, ...]


@dataclasses.dataclass(frozen=True)
class Violation:
    line: int
    ruling_id: str
    code: str
    detail: str

    def format(self) -> str:
        return f"L{self.line} [{self.ruling_id}] {self.code}: {self.detail}"


@dataclasses.dataclass(frozen=True)
class ValidationReport:
    rulings: tuple[RulingEntry, ...]
    violations: tuple[Violation, ...]
    matched_preexisting: frozenset[tuple[str, str]]
    unused_preexisting: frozenset[tuple[str, str]]


@dataclasses.dataclass(frozen=True)
class _JsToken:
    kind: str  # "IDENT" | "STRING" | "TEMPLATE" | "NUMBER" | "REGEX" | "PUNCT"
    value: str


def _is_symbol_token(token: str) -> bool:
    """Return True if a token looks like a Python class, method, or function symbol."""
    if not token:
        return False
    if "::" in token or "." in token:
        return True
    if token[0].isupper() or token.startswith("_") or "_" in token:
        return True
    return False


def _is_python_test_path(raw_path: str, status_kind: str) -> bool:
    """On `kept by` lines every `.py` citation is checked; on `OWED` lines check test files or explicit paths."""
    if status_kind == "kept_by":
        return True
    name = raw_path.rsplit("/", 1)[-1]
    return "/" in raw_path or name.startswith("test")


_IDENT_PART_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _parse_python_symbol(raw_sym: str) -> tuple[str | None, str | None]:
    """Validate and normalize a Python symbol (`Class`, `func`, `Class::method`, or `Class.method`).

    Returns `(normalized_symbol, error_detail)`. Rejects empty segments, extra
    separators (e.g. `A::B::C` or `A.B.C`), or mixed `::`/`.` chains.
    """
    sym = raw_sym.strip().strip("`").rstrip(",;)")
    if sym.endswith(".") and "::" not in sym and sym.count(".") == 1:
        sym = sym[:-1]
    if not sym:
        return None, f"malformed symbol syntax in {raw_sym!r}"
    if "::" in sym:
        parts = sym.split("::")
        if len(parts) > 2 or any(not _IDENT_PART_RE.match(p) for p in parts):
            return None, f"malformed symbol syntax in {raw_sym!r}"
        return sym, None
    if "." in sym:
        if sym.endswith("."):
            sym = sym[:-1]
        parts = sym.split(".")
        if len(parts) > 2 or any(not _IDENT_PART_RE.match(p) for p in parts):
            return None, f"malformed symbol syntax in {raw_sym!r}"
        return "::".join(parts), None
    if not _IDENT_PART_RE.match(sym):
        return None, f"malformed symbol syntax in {raw_sym!r}"
    return sym, None


def _normalize_symbol(raw_sym: str) -> str:
    sym, _err = _parse_python_symbol(raw_sym)
    if sym is not None:
        return sym
    return raw_sym.strip().strip("`").rstrip(".,;)")


def _is_substantive_reason(body: str) -> bool:
    """Reject empty, punctuation-only, or bare placeholder (`TBD`/`N/A`) status reasons."""
    stripped = body.strip()
    if not stripped:
        return False
    if not re.search(r"[A-Za-z0-9]", stripped):
        return False
    normalized = stripped.strip(" .,:;!?-_()[]{}\"'`").lower()
    if normalized in _PLACEHOLDER_REASONS:
        return False
    return True


def _extract_web_title(segment_after_file: str, *, another_file_follows: bool) -> str | None:
    """Extract an optional Vitest test title following a web test filename on a `kept by` segment."""
    rest = segment_after_file.strip()
    if not rest:
        return None
    if another_file_follows:
        rest = re.sub(r"(?:,\s*|\s+and\s*|\s+or\s*)$", "", rest, flags=re.IGNORECASE).strip()
        if not rest:
            return None
    # Strip trailing `(+N more)` or `[...]` annotations.
    rest = re.sub(r"\s*\(\+\d+\s+more\)\s*$", "", rest)
    rest = re.sub(r"\s*\[[^\]]*\]\s*$", "", rest).strip()
    if not rest:
        return None
    # Unwrap backticked title like `` `W-1 renders panel` ``.
    if len(rest) >= 2 and rest[0] == "`" and rest[-1] == "`":
        inner = rest[1:-1].strip()
        return inner or None
    # Parenthetical metadata like `(module text)` or leading punctuation is not a test title.
    if rest[0] in ("(", "[", ",", ";", "|", "."):
        return None
    if another_file_follows and rest.lower() in ("and", "or"):
        return None
    return rest


def _normalize_markdown_links(
    segment: str,
) -> tuple[str, list[tuple[str, str]]]:
    """Normalize `[label](target)` links in-place, preserving file positions for chained symbols."""
    errors: list[tuple[str, str]] = []

    def _replace(match: re.Match[str]) -> str:
        label = match.group(1).strip().strip("`")
        target = match.group(2).strip().strip("`")
        if re.match(r"^https?://", target):
            return " "
        file_part = target
        sym_part: str | None = None
        if "::" in target:
            file_part, sym_part = target.split("::", 1)
            parts = sym_part.split("::")
            if not sym_part or any(not p for p in parts) or len(parts) > 2:
                errors.append(("malformed_symbol", f"malformed symbol in link target {target!r}"))
                return f" {file_part} "
        if file_part.endswith(".py"):
            if sym_part is not None:
                return f" {file_part}::{sym_part} "
            if _is_symbol_token(label) and not label.endswith(".py"):
                norm_label = _normalize_symbol(label)
                return f" {file_part}::{norm_label} "
            return f" {file_part} "
        if re.search(r"\.(?:test|spec)\.[tj]sx?$", file_part):
            return f" {file_part} "
        return match.group(0)

    return _MD_LINK_RE.sub(_replace, segment), errors


def _extract_citations_from_status(
    lineno: int, status_kind: str, body: str
) -> tuple[list[Citation], list[tuple[str, str]]]:
    """Extract all Python and Web test citations and syntax errors from one status paragraph."""
    citations: list[Citation] = []
    errors: list[tuple[str, str]] = []

    segments = re.split(r"[;|]", body)
    for raw_seg in segments:
        seg, link_errs = _normalize_markdown_links(raw_seg)
        errors.extend(link_errs)

        # Step 1: Scan Python file mentions in this segment in order.
        py_matches: list[tuple[int, int, str]] = []
        seen_py_pairs: set[tuple[str, str | None]] = set()
        for match in _PY_FILE_RE.finditer(seg):
            raw_path = match.group("path")
            if not _is_python_test_path(raw_path, status_kind):
                continue
            py_matches.append((match.start(), match.end(), raw_path))
            colons = match.group("colons")
            colon_sym = match.group("colon_sym")
            space_sym = match.group("space_sym")
            sym_backticked = bool(match.group("sym_open_bt") and match.group("sym_close_bt"))
            if colons is not None:
                sym, err = _parse_python_symbol(colon_sym or "")
                if err is not None:
                    errors.append(("malformed_symbol", f"malformed symbol syntax in {match.group(0)!r}"))
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                    seen_py_pairs.add((raw_path, None))
                    continue
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                seen_py_pairs.add((raw_path, sym))
            elif space_sym and (sym_backticked or _is_symbol_token(space_sym)):
                sym, err = _parse_python_symbol(space_sym)
                if err is not None:
                    errors.append(("malformed_symbol", err))
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                    seen_py_pairs.add((raw_path, None))
                    continue
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                seen_py_pairs.add((raw_path, sym))
            else:
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                seen_py_pairs.add((raw_path, None))

        # Step 2: Scan chained symbols after each Python file in this segment
        # (e.g., `, RealTest::test_two`, `and RealTest::test_two`,
        # `, test_missing, MissingClass`, ``, `RealTest.test_two` ``,
        # `` `test_foo.py` `MissingClass` ``).
        web_positions = [m.start() for m in _WEB_FILE_RE.finditer(seg)]
        for idx, (_start, end_pos, raw_path) in enumerate(py_matches):
            next_bounds = [len(seg)]
            if idx + 1 < len(py_matches):
                next_bounds.append(py_matches[idx + 1][0])
            for wp in web_positions:
                if wp > end_pos:
                    next_bounds.append(wp)
                    break
            span_end = min(next_bounds)
            tail = seg[end_pos:span_end]
            seen_error_syms: set[str] = set()

            def _record_tail_sym(raw_sym: str) -> None:
                if raw_sym.endswith((".py", ".ts", ".tsx", ".js", ".jsx")):
                    return
                sym, err = _parse_python_symbol(raw_sym)
                if err is not None:
                    if raw_sym not in seen_error_syms:
                        errors.append(("malformed_symbol", err))
                        seen_error_syms.add(raw_sym)
                    return
                if (raw_path, sym) not in seen_py_pairs:
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                    seen_py_pairs.add((raw_path, sym))

            # Chained symbols after `,` or `and`.
            for cm in _CHAINED_SYM_RE.finditer(tail):
                raw_sym = cm.group("bt_sym") or cm.group("plain_sym") or cm.group("bare_sym") or ""
                if cm.group("bt_sym") and not _is_symbol_token(raw_sym):
                    continue
                _record_tail_sym(raw_sym)

            # Any remaining backticked symbol tokens in the tail attached to this file.
            for bm in _BACKTICK_SYM_RE.finditer(tail):
                raw_sym = bm.group("sym")
                if not _is_symbol_token(raw_sym):
                    continue
                _record_tail_sym(raw_sym)

        # Step 3: Scan Web Vitest/Jest test files in this segment.
        web_matches = list(_WEB_FILE_RE.finditer(seg))
        py_starts = [s for s, _e, _p in py_matches]
        for idx, match in enumerate(web_matches):
            raw_path = match.group("path")
            web_title: str | None = None
            if status_kind == "kept_by":
                next_bounds = [len(seg)]
                another_follows = False
                if idx + 1 < len(web_matches):
                    next_bounds.append(web_matches[idx + 1].start())
                    another_follows = True
                for ps in py_starts:
                    if ps > match.end():
                        next_bounds.append(ps)
                        another_follows = True
                        break
                after = seg[match.end():min(next_bounds)]
                if after.startswith("`"):
                    after = after[1:]
                web_title = _extract_web_title(after, another_file_follows=another_follows)
            citations.append(Citation(lineno, status_kind, "web", raw_path, web_title=web_title))

    return citations, errors


def _match_status_line(raw: str) -> tuple[str, str] | None:
    if m := _STATUS_KEPT_RE.match(raw):
        return "kept_by", m.group(1).strip()
    if m := _STATUS_OWED_RE.match(raw):
        return "owed", m.group(1).strip()
    if m := _STATUS_REPLACED_RE.match(raw):
        return "replaced", m.group(1).strip()
    return None


def parse_product_rulings(markdown_text: str) -> tuple[list[RulingEntry], list[Violation]]:
    """Parse every ruling entry and structural error from `PRODUCT_RULINGS.md`."""
    lines = markdown_text.splitlines()
    rulings: list[RulingEntry] = []
    violations: list[Violation] = []

    in_verbatim = False
    verbatim_start = 0
    fence_char: str | None = None
    fence_len = 0
    fence_start = 0

    current_id: str | None = None
    current_line = 0
    current_statuses: list[tuple[int, str, str]] = []
    current_citations: list[Citation] = []

    # Active multi-line status paragraph buffer (lineno, kind, [parts]).
    pending_status: tuple[int, str, list[str]] | None = None

    def _flush_status() -> None:
        nonlocal pending_status
        if pending_status is None or current_id is None:
            pending_status = None
            return
        st_line, st_kind, parts = pending_status
        st_body = " ".join(p for p in parts if p).strip()
        current_statuses.append((st_line, st_kind, st_body))
        found_cites, parse_errs = _extract_citations_from_status(st_line, st_kind, st_body)
        current_citations.extend(found_cites)
        for code, detail in parse_errs:
            violations.append(Violation(st_line, current_id, code, detail))
        pending_status = None

    def _flush_ruling() -> None:
        nonlocal current_id, current_line, current_statuses, current_citations
        _flush_status()
        if current_id is None:
            return
        rulings.append(
            RulingEntry(
                ruling_id=current_id,
                header_line=current_line,
                status_lines=tuple(current_statuses),
                citations=tuple(current_citations),
            )
        )
        current_id = None
        current_line = 0
        current_statuses = []
        current_citations = []

    for lineno, raw in enumerate(lines, 1):
        stripped = raw.strip()

        # Inside a fenced code block: only a matching closing fence exits it.
        if fence_char is not None:
            close_match = _FENCE_CLOSE_RE.match(raw)
            if close_match:
                marker = close_match.group(1)
                if marker[0] == fence_char and len(marker) >= fence_len:
                    fence_char = None
                    fence_len = 0
                    fence_start = 0
            continue

        # Verbatim `<!-- BEGIN ... -->` / `<!-- END ... -->` blocks.
        if in_verbatim:
            if _END_ONLY_RE.match(raw):
                in_verbatim = False
                verbatim_start = 0
            elif _BEGIN_ONLY_RE.match(raw):
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "nested_begin_marker",
                        f"nested <!-- BEGIN --> while block from L{verbatim_start} is still open",
                    )
                )
            elif _ANY_VERBATIM_MARKER_RE.search(raw):
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "malformed_verbatim_marker",
                        "malformed <!-- BEGIN/END --> marker with unexpected extra text on the same line",
                    )
                )
            continue

        if _SINGLE_LINE_VERBATIM_RE.match(raw):
            _flush_status()
            if current_id is None:
                violations.append(
                    Violation(
                        lineno,
                        "<document>",
                        "orphan_begin_marker",
                        "<!-- BEGIN --> appeared outside any ruling entry",
                    )
                )
            continue

        if _BEGIN_ONLY_RE.match(raw):
            _flush_status()
            if current_id is None:
                violations.append(
                    Violation(
                        lineno,
                        "<document>",
                        "orphan_begin_marker",
                        "<!-- BEGIN --> appeared outside any ruling entry",
                    )
                )
            in_verbatim = True
            verbatim_start = lineno
            continue

        if _END_ONLY_RE.match(raw):
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "unmatched_end_marker",
                    "<!-- END --> appeared without an open <!-- BEGIN -->",
                )
            )
            continue

        if _ANY_VERBATIM_MARKER_RE.search(raw):
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "malformed_verbatim_marker",
                    "malformed <!-- BEGIN/END --> marker with unexpected extra text on the same line",
                )
            )
            continue

        # CommonMark fenced code block opening (0-3 leading spaces; backtick
        # info string cannot contain backticks, so ```` ```inline``` ```` never opens).
        open_match = _FENCE_OPEN_RE.match(raw)
        if open_match:
            marker, info = open_match.group(1), open_match.group(2)
            if not (marker[0] == "`" and "`" in info):
                _flush_status()
                fence_char = marker[0]
                fence_len = len(marker)
                fence_start = lineno
                continue

        # Blank line ends any active status continuation paragraph.
        if not stripped:
            _flush_status()
            continue

        # Top-level category heading (`# ...`) ends any preceding ruling.
        if re.match(r"^[ ]{0,3}#\s+", raw):
            _flush_ruling()
            continue

        # Ruling header: bold title line (`**...**` or `- **...**`) or `##`/`###`.
        bold_match = _BOLD_HEADER_RE.match(raw)
        sub_match = _SUBHEADING_RE.match(raw)
        if bold_match or sub_match:
            _flush_ruling()
            current_id = (bold_match.group(1) if bold_match else sub_match.group(1)).strip()
            current_line = lineno
            continue

        if current_id is None:
            continue

        # Metadata lines such as `changed by:` end a preceding status paragraph.
        if _NON_CONTINUATION_RE.match(raw):
            _flush_status()
            continue

        # Status line start.
        matched = _match_status_line(raw)
        if matched is not None:
            _flush_status()
            pending_status = (lineno, matched[0], [matched[1]])
            continue

        # Wrapped/indented continuation line belonging to the open status paragraph.
        if pending_status is not None:
            pending_status[2].append(stripped)

    _flush_ruling()

    if in_verbatim:
        violations.append(
            Violation(
                verbatim_start,
                current_id or "<document>",
                "unclosed_begin_marker",
                f"<!-- BEGIN --> at L{verbatim_start} was never closed with <!-- END -->",
            )
        )
    if fence_char is not None:
        violations.append(
            Violation(
                fence_start,
                current_id or "<document>",
                "unclosed_code_fence",
                f"fenced code block opened at L{fence_start} was never closed",
            )
        )

    return rulings, violations


def _index_test_files(
    repo_root: pathlib.Path,
) -> tuple[dict[str, list[pathlib.Path]], dict[str, list[pathlib.Path]], set[str]]:
    """Index Python and Web test files inside explicit test roots, rejecting escaping symlinks."""
    resolved_root = repo_root.resolve()
    py_index: dict[str, list[pathlib.Path]] = {}
    web_index: dict[str, list[pathlib.Path]] = {}
    escaped_names: set[str] = set()

    def _within_repo(path: pathlib.Path) -> bool:
        try:
            path.resolve().relative_to(resolved_root)
            return True
        except ValueError:
            return False

    for rel_dir in PYTHON_TEST_ROOTS:
        folder = repo_root / rel_dir
        if folder.is_dir():
            for path in sorted(folder.rglob("*.py")):
                if path.is_file() or path.is_symlink():
                    if not _within_repo(path):
                        escaped_names.add(path.name)
                        continue
                    if path.is_file():
                        py_index.setdefault(path.name, []).append(path)

    for rel_dir in WEB_TEST_ROOTS:
        folder = repo_root / rel_dir
        if folder.is_dir():
            for path in sorted(folder.rglob("*")):
                if re.search(r"\.(?:test|spec)\.[tj]sx?$", path.name) and (
                    path.is_file() or path.is_symlink()
                ):
                    if not _within_repo(path):
                        escaped_names.add(path.name)
                        continue
                    if path.is_file():
                        web_index.setdefault(path.name, []).append(path)

    return py_index, web_index, escaped_names


def _exact_case_resolve(repo_root: pathlib.Path, rel_posix: str) -> tuple[pathlib.Path | None, bool]:
    """Resolve `rel_posix` under `repo_root`, rejecting traversal, symlinks outside repo, and case drift.

    Returns `(resolved_path_or_none, escaped_repo)`.
    """
    if not rel_posix or rel_posix.startswith("/"):
        return None, True
    parts = pathlib.PurePosixPath(rel_posix).parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        return None, True

    cur = repo_root
    for seg in parts:
        if not cur.is_dir():
            return None, False
        entries = {entry.name: entry for entry in cur.iterdir()}
        if seg not in entries:
            return None, False
        cur = entries[seg]

    try:
        cur.resolve().relative_to(repo_root.resolve())
    except ValueError:
        return None, True

    if not cur.is_file():
        return None, False
    return cur, False


def _dotted_name(expr: ast.AST) -> str | None:
    if isinstance(expr, ast.Name):
        return expr.id
    if isinstance(expr, ast.Attribute):
        parent = _dotted_name(expr.value)
        return f"{parent}.{expr.attr}" if parent else None
    return None


def _eval_static_bool(expr: ast.AST | None) -> bool | None:
    if isinstance(expr, ast.Constant):
        return bool(expr.value)
    if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, ast.Not):
        inner = _eval_static_bool(expr.operand)
        return None if inner is None else (not inner)
    return None


def _has_unconditional_skip(decorators: list[ast.expr]) -> bool:
    """Return True if a function/method/class is unconditionally skipped or marked expected-failure."""
    for dec in decorators:
        if isinstance(dec, ast.Call):
            name = _dotted_name(dec.func)
            args = dec.args
            keywords = {kw.arg: kw.value for kw in dec.keywords if kw.arg}
        else:
            name = _dotted_name(dec)
            args = []
            keywords = {}
        if not name:
            continue
        leaf = name.rsplit(".", 1)[-1]
        if leaf in ("skip", "expectedFailure"):
            return True
        if leaf == "xfail":
            cond = args[0] if args else keywords.get("condition")
            if cond is None or _eval_static_bool(cond) is True:
                return True
        if leaf in ("skipIf", "skipif"):
            cond = args[0] if args else keywords.get("condition")
            if _eval_static_bool(cond) is True:
                return True
        if leaf == "skipUnless":
            cond = args[0] if args else keywords.get("condition")
            if _eval_static_bool(cond) is False:
                return True
    return False


@dataclasses.dataclass(frozen=True)
class _PythonModuleInfo:
    top_funcs: frozenset[str]
    skipped_top_funcs: frozenset[str]
    classes: dict[str, frozenset[str]]
    skipped_classes: frozenset[str]
    skipped_methods: dict[str, frozenset[str]]
    bases: dict[str, tuple[str, ...]]
    classes_with_bases: frozenset[str]
    has_test_def: bool


def _inspect_python_file(path: pathlib.Path) -> _PythonModuleInfo:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    top_funcs: set[str] = set()
    skipped_top_funcs: set[str] = set()
    classes: dict[str, frozenset[str]] = {}
    skipped_classes: set[str] = set()
    skipped_methods: dict[str, frozenset[str]] = {}
    bases: dict[str, tuple[str, ...]] = {}
    classes_with_bases: set[str] = set()
    has_test_def = False

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top_funcs.add(node.name)
            is_skipped = _has_unconditional_skip(node.decorator_list)
            if is_skipped:
                skipped_top_funcs.add(node.name)
            elif node.name.startswith("test_"):
                has_test_def = True
        elif isinstance(node, ast.ClassDef):
            if _has_unconditional_skip(node.decorator_list):
                skipped_classes.add(node.name)
            members: set[str] = set()
            cls_skipped_methods: set[str] = set()
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    members.add(item.name)
                    if _has_unconditional_skip(item.decorator_list):
                        cls_skipped_methods.add(item.name)
            classes[node.name] = frozenset(members)
            skipped_methods[node.name] = frozenset(cls_skipped_methods)
            if node.bases:
                classes_with_bases.add(node.name)
            base_names = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    base_names.append(base.id)
            bases[node.name] = tuple(base_names)

    # A class satisfies `has_test_def` only if it inherits from at least one base
    # (rejecting bare `class FakeNonTestCase:` with `bases == ()`), is not
    # unconditionally skipped, and exposes (directly or via an un-overridden
    # same-file base method) at least one non-skipped `test_*` method.
    if not has_test_def:
        for cls_name in classes_with_bases:
            if cls_name in skipped_classes:
                continue
            seen: set[str] = set()
            overridden: set[str] = set()
            queue = [cls_name]
            while queue and not has_test_def:
                cur = queue.pop(0)
                if cur in seen or cur not in classes:
                    continue
                seen.add(cur)
                if cur in skipped_classes:
                    continue
                visible = classes[cur] - overridden
                active = visible - skipped_methods.get(cur, frozenset())
                if any(name.startswith("test_") for name in active):
                    has_test_def = True
                    break
                overridden.update(classes[cur])
                queue.extend(bases.get(cur, ()))

    return _PythonModuleInfo(
        top_funcs=frozenset(top_funcs),
        skipped_top_funcs=frozenset(skipped_top_funcs),
        classes=classes,
        skipped_classes=frozenset(skipped_classes),
        skipped_methods=skipped_methods,
        bases=bases,
        classes_with_bases=frozenset(classes_with_bases),
        has_test_def=has_test_def,
    )


def _lookup_class_member(
    info: _PythonModuleInfo, cls_name: str, member: str
) -> tuple[bool, bool]:
    """Look up `member` on `cls_name` (including same-file bases).

    Returns `(found, is_unconditionally_skipped)`.
    """
    if cls_name in info.skipped_classes:
        class_skipped = True
    else:
        class_skipped = False

    seen: set[str] = set()
    queue = [cls_name]
    while queue:
        cur = queue.pop(0)
        if cur in seen or cur not in info.classes:
            continue
        seen.add(cur)
        if member in info.classes[cur]:
            member_skipped = (
                class_skipped
                or cur in info.skipped_classes
                or member in info.skipped_methods.get(cur, frozenset())
            )
            return True, member_skipped
        queue.extend(info.bases.get(cur, ()))
    return False, False


def _unescape_js_literal(raw: str) -> str:
    out: list[str] = []
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\" and i + 1 < n:
            nxt = raw[i + 1]
            if nxt == "n":
                out.append("\n")
            elif nxt == "t":
                out.append("\t")
            elif nxt == "r":
                out.append("\r")
            elif nxt == "\n":
                pass
            else:
                out.append(nxt)
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _can_start_js_regex(prev: _JsToken | None) -> bool:
    if prev is None:
        return True
    if prev.kind == "IDENT":
        return prev.value in _REGEX_PREV_KEYWORDS
    if prev.kind == "PUNCT":
        return prev.value not in _REGEX_PREV_NO_START
    return False


def _lex_js_tokens(source: str) -> list[_JsToken]:
    """Lightweight stateful JS/TS lexer handling strings, template literals, comments, and regex literals."""
    tokens: list[_JsToken] = []
    n = len(source)
    i = 0
    # Stack of brace depths for active `${...}` interpolations inside template literals.
    template_brace_depths: list[int] = []
    brace_depth = 0
    paren_stmt_cond_stack: list[bool] = []
    last_paren_was_stmt_cond = False

    def _consume_template(start_idx: int, *, continuation: bool) -> int:
        nonlocal brace_depth, last_paren_was_stmt_cond
        last_paren_was_stmt_cond = False
        j = start_idx
        buf: list[str] = []
        has_expr = continuation
        while j < n:
            ch = source[j]
            if ch == "\\" and j + 1 < n:
                buf.append(source[j:j + 2])
                j += 2
                continue
            if ch == "$" and j + 1 < n and source[j + 1] == "{":
                has_expr = True
                tokens.append(_JsToken("TEMPLATE", _unescape_js_literal("".join(buf))))
                tokens.append(_JsToken("PUNCT", "${"))
                brace_depth += 1
                template_brace_depths.append(brace_depth)
                return j + 2
            if ch == "`":
                val = _unescape_js_literal("".join(buf))
                tokens.append(_JsToken("TEMPLATE" if has_expr else "STRING", val))
                return j + 1
            buf.append(ch)
            j += 1
        tokens.append(_JsToken("TEMPLATE", _unescape_js_literal("".join(buf))))
        return n

    while i < n:
        ch = source[i]

        # Whitespace
        if ch.isspace():
            i += 1
            continue

        # Line comment `// ...`
        if ch == "/" and i + 1 < n and source[i + 1] == "/":
            nl = source.find("\n", i + 2)
            i = n if nl == -1 else nl + 1
            continue

        # Block comment `/* ... */`
        if ch == "/" and i + 1 < n and source[i + 1] == "*":
            end = source.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue

        # Regex literal `/.../flags` (when previous token permits regex start,
        # including right after `if (...)` / `while (...)` / `for (...)` / `with (...)`;
        # never start a regex on JSX closing tags `</tag>` or `</>`).
        if (
            ch == "/"
            and not (i > 0 and source[i - 1] == "<")
            and (last_paren_was_stmt_cond or _can_start_js_regex(tokens[-1] if tokens else None))
        ):
            j = i + 1
            in_class = False
            while j < n:
                rc = source[j]
                if rc == "\\" and j + 1 < n:
                    j += 2
                    continue
                if rc == "[":
                    in_class = True
                elif rc == "]":
                    in_class = False
                elif rc == "/" and not in_class:
                    j += 1
                    while j < n and source[j].isalpha():
                        j += 1
                    break
                elif rc in ("\n", "\r"):
                    # Unterminated on line; treat `/` as punctuator to avoid eating file.
                    j = i + 1
                    break
                j += 1
            if j > i + 1:
                tokens.append(_JsToken("REGEX", source[i:j]))
                last_paren_was_stmt_cond = False
                i = j
                continue

        # Single- or double-quoted string literal (terminates on unescaped newline so
        # JSX apostrophes like `<p>Don't</p>` cannot swallow subsequent comments).
        if ch in ("'", '"'):
            quote = ch
            j = i + 1
            while j < n:
                sc = source[j]
                if sc == "\\" and j + 1 < n:
                    j += 2
                    continue
                if sc in ("\n", "\r"):
                    tokens.append(_JsToken("PUNCT", quote))
                    j = i + 1
                    break
                if sc == quote:
                    tokens.append(_JsToken("STRING", _unescape_js_literal(source[i + 1:j])))
                    j += 1
                    break
                j += 1
            else:
                tokens.append(_JsToken("PUNCT", quote))
                j = i + 1
            last_paren_was_stmt_cond = False
            i = j
            continue

        # Template literal `` `...` ``
        if ch == "`":
            i = _consume_template(i + 1, continuation=False)
            continue

        # Closing brace `}` might resume an enclosing template literal interpolation.
        if ch == "}":
            last_paren_was_stmt_cond = False
            if template_brace_depths and template_brace_depths[-1] == brace_depth:
                template_brace_depths.pop()
                brace_depth -= 1
                tokens.append(_JsToken("PUNCT", "}"))
                i = _consume_template(i + 1, continuation=True)
                continue
            brace_depth = max(0, brace_depth - 1)
            tokens.append(_JsToken("PUNCT", "}"))
            i += 1
            continue

        if ch == "{":
            brace_depth += 1
            tokens.append(_JsToken("PUNCT", "{"))
            last_paren_was_stmt_cond = False
            i += 1
            continue

        if ch == "(":
            prev = tokens[-1] if tokens else None
            paren_stmt_cond_stack.append(
                bool(prev and prev.kind == "IDENT" and prev.value in _STMT_COND_KEYWORDS)
            )
            tokens.append(_JsToken("PUNCT", "("))
            last_paren_was_stmt_cond = False
            i += 1
            continue

        if ch == ")":
            last_paren_was_stmt_cond = paren_stmt_cond_stack.pop() if paren_stmt_cond_stack else False
            tokens.append(_JsToken("PUNCT", ")"))
            i += 1
            continue

        # Identifier
        if ch.isalpha() or ch in ("_", "$"):
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in ("_", "$")):
                j += 1
            tokens.append(_JsToken("IDENT", source[i:j]))
            last_paren_was_stmt_cond = False
            i = j
            continue

        # Number
        if ch.isdigit():
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] in (".", "_")):
                j += 1
            tokens.append(_JsToken("NUMBER", source[i:j]))
            last_paren_was_stmt_cond = False
            i = j
            continue

        # Multi-char punctuators
        two = source[i:i + 2]
        if two in ("=>", "?.", "++", "--"):
            tokens.append(_JsToken("PUNCT", two))
            last_paren_was_stmt_cond = False
            i += 2
            continue

        tokens.append(_JsToken("PUNCT", ch))
        last_paren_was_stmt_cond = False
        i += 1

    return tokens


def _inspect_vitest_file(source: str) -> tuple[bool, list[str]]:
    """Inspect a Vitest/Jest file via stateful lexing and skipped-suite scope tracking.

    Returns `(has_active_test, active_test_titles)`.
    """
    tokens = _lex_js_tokens(source)
    n = len(tokens)

    # Precompute matching `(` -> `)` and `{` / `${` -> `}` indices.
    matching_paren: dict[int, int] = {}
    matching_brace: dict[int, int] = {}
    paren_stack: list[int] = []
    brace_stack: list[int] = []
    for idx, tok in enumerate(tokens):
        if tok.kind == "PUNCT" and tok.value == "(":
            paren_stack.append(idx)
        elif tok.kind == "PUNCT" and tok.value == ")" and paren_stack:
            matching_paren[paren_stack.pop()] = idx
        elif tok.kind == "PUNCT" and tok.value in ("{", "${"):
            brace_stack.append(idx)
        elif tok.kind == "PUNCT" and tok.value == "}" and brace_stack:
            matching_brace[brace_stack.pop()] = idx

    def _is_standalone_call_ident(idx: int) -> bool:
        if idx == 0:
            return True
        prev = tokens[idx - 1]
        if prev.kind == "PUNCT" and prev.value in (".", "?."):
            return False
        if prev.kind == "IDENT" and prev.value in _VITEST_DISALLOWED_PREV_KEYWORDS:
            return False
        if (
            prev.kind == "IDENT"
            and prev.value == "async"
            and idx >= 2
            and tokens[idx - 2].kind == "IDENT"
            and tokens[idx - 2].value == "function"
        ):
            return False
        return True

    def _skip_ts_generics(pos: int) -> int:
        """Advance past balanced TypeScript generic arguments `<...>` if present."""
        if pos >= n or not (tokens[pos].kind == "PUNCT" and tokens[pos].value == "<"):
            return pos
        depth = 0
        j = pos
        while j < n:
            t = tokens[j]
            if t.kind == "PUNCT":
                if t.value == "<":
                    depth += 1
                elif t.value == ">":
                    depth -= 1
                    if depth == 0:
                        return j + 1
                elif t.value == "(":
                    close = matching_paren.get(j)
                    if close is None:
                        return pos
                    j = close
                elif t.value in ("{", "${"):
                    close = matching_brace.get(j)
                    if close is None:
                        return pos
                    j = close
                elif t.value == ";":
                    return pos
            j += 1
        return pos

    def _consume_template_span(pos: int) -> tuple[list[str], bool, int]:
        """Consume a template literal including balanced `${...}` expressions."""
        parts: list[str] = []
        saw_expr = False
        j = pos
        while j < n:
            if tokens[j].kind == "TEMPLATE":
                parts.append(tokens[j].value)
                j += 1
                if j < n and tokens[j].kind == "PUNCT" and tokens[j].value == "${":
                    saw_expr = True
                    close = matching_brace.get(j)
                    if close is None:
                        break
                    j = close + 1
                    continue
                break
            break
        return parts, saw_expr, j

    def _advance_curried_call(pos: int) -> int | None:
        pos = _skip_ts_generics(pos)
        if pos >= n:
            return None
        if tokens[pos].kind == "PUNCT" and tokens[pos].value == "(":
            close = matching_paren.get(pos)
            return None if close is None else close + 1
        if tokens[pos].kind == "STRING":
            return pos + 1
        if tokens[pos].kind == "TEMPLATE":
            _parts, _saw, next_pos = _consume_template_span(pos)
            return next_pos
        return None

    def _read_call_chain(idx: int) -> tuple[list[str], int | None]:
        """Read chained `.mod` modifiers and curried args (e.g. `.skipIf(c).each<T>([...])`) up to final `(`."""
        mods: list[str] = []
        pos = idx + 1
        while pos < n:
            if pos + 1 < n and tokens[pos].kind == "PUNCT" and tokens[pos].value == "." and tokens[pos + 1].kind == "IDENT":
                mod = tokens[pos + 1].value
                mods.append(mod)
                pos += 2
                if mod in ("skipIf", "runIf", "each", "for"):
                    nxt = _advance_curried_call(pos)
                    if nxt is None:
                        return mods, None
                    pos = nxt
                continue
            break
        pos = _skip_ts_generics(pos)
        if pos < n and tokens[pos].kind == "PUNCT" and tokens[pos].value == "(":
            return mods, pos
        return mods, None

    has_active = False
    active_titles: list[str] = []
    skipped_until: list[int] = []

    i = 0
    while i < n:
        while skipped_until and skipped_until[-1] < i:
            skipped_until.pop()

        tok = tokens[i]
        if tok.kind == "IDENT" and tok.value in ("describe", "suite") and _is_standalone_call_ident(i):
            mods, call_open = _read_call_chain(i)
            if call_open is not None and any(m in _VITEST_SKIP_SUITE_MODIFIERS for m in mods):
                close = matching_paren.get(call_open)
                if close is not None:
                    skipped_until.append(close)
            i += 1
            continue

        if (
            not skipped_until
            and tok.kind == "IDENT"
            and tok.value in ("it", "test")
            and _is_standalone_call_ident(i)
        ):
            mods, call_open = _read_call_chain(i)
            if call_open is not None and all(m in _VITEST_ACTIVE_MODIFIERS for m in mods):
                close = matching_paren.get(call_open)
                limit = close if close is not None else n
                # Extract first argument string/template title and require a comma
                # (a real test body argument, rejecting 1-arg stubs/helpers).
                arg = call_open + 1
                title_parts: list[str] = []
                saw_template_expr = False
                while arg < limit:
                    t = tokens[arg]
                    if t.kind == "STRING":
                        title_parts.append(t.value)
                        arg += 1
                    elif t.kind == "TEMPLATE":
                        t_parts, t_expr, arg = _consume_template_span(arg)
                        title_parts.extend(t_parts)
                        saw_template_expr = saw_template_expr or t_expr
                    else:
                        break
                    if arg < limit and tokens[arg].kind == "PUNCT" and tokens[arg].value == "+":
                        arg += 1
                        continue
                    break
                if (
                    (title_parts or saw_template_expr)
                    and arg < limit
                    and tokens[arg].kind == "PUNCT"
                    and tokens[arg].value == ","
                ):
                    title = "".join(title_parts)
                    if title.strip() or saw_template_expr:
                        has_active = True
                        if title.strip():
                            active_titles.append(title)
        i += 1

    return has_active, active_titles


def validate_product_rulings(
    markdown_text: str,
    repo_root: pathlib.Path,
    preexisting_stale: frozenset[tuple[str, str]] = PREEXISTING_STALE_CITATIONS,
) -> ValidationReport:
    """Validate every ruling entry and every cited test file/symbol in `markdown_text`."""
    rulings, violations = parse_product_rulings(markdown_text)

    if not rulings:
        violations.append(
            Violation(1, "<document>", "no_rulings_found", "no ruling entries were parsed")
        )

    py_index, web_index, escaped_names = _index_test_files(repo_root)
    py_cache: dict[pathlib.Path, _PythonModuleInfo | str] = {}
    web_cache: dict[pathlib.Path, tuple[bool, list[str]]] = {}
    matched_preexisting: set[tuple[str, str]] = set()
    seen_ruling_ids: dict[str, int] = {}

    for ruling in rulings:
        if ruling.ruling_id in seen_ruling_ids:
            violations.append(
                Violation(
                    ruling.header_line,
                    ruling.ruling_id,
                    "duplicate_ruling_id",
                    f"duplicate ruling id {ruling.ruling_id!r} (first seen at L{seen_ruling_ids[ruling.ruling_id]})",
                )
            )
        else:
            seen_ruling_ids[ruling.ruling_id] = ruling.header_line

        if len(ruling.status_lines) == 0:
            violations.append(
                Violation(
                    ruling.header_line,
                    ruling.ruling_id,
                    "missing_status",
                    "ruling has neither a `kept by:` test citation nor an explicit `OWED:` / `replaced:` status",
                )
            )
            continue

        if len(ruling.status_lines) > 1:
            lines_str = ", ".join(f"L{ln} ({kind})" for ln, kind, _ in ruling.status_lines)
            violations.append(
                Violation(
                    ruling.status_lines[1][0],
                    ruling.ruling_id,
                    "multiple_status_lines",
                    f"ruling declares multiple status lines: {lines_str}",
                )
            )

        for status_line, status_kind, status_body in ruling.status_lines:
            if status_kind in ("owed", "replaced") and not _is_substantive_reason(status_body):
                violations.append(
                    Violation(
                        status_line,
                        ruling.ruling_id,
                        "empty_status_reason",
                        f"`{status_kind}` status line must include a substantive reason (got {status_body!r})",
                    )
                )

            if status_kind == "kept_by":
                kept_cites = [c for c in ruling.citations if c.line == status_line and c.status_kind == "kept_by"]
                if not kept_cites:
                    violations.append(
                        Violation(
                            status_line,
                            ruling.ruling_id,
                            "kept_by_without_citations",
                            "`kept by` status cites no concrete test file",
                        )
                    )

        for cite in ruling.citations:
            # Guard against absolute paths or parent traversal.
            if cite.raw_file.startswith("/") or ".." in pathlib.PurePosixPath(cite.raw_file).parts:
                violations.append(
                    Violation(
                        cite.line,
                        ruling.ruling_id,
                        "path_outside_repo",
                        f"cited path escapes repository root: {cite.raw_file!r}",
                    )
                )
                continue

            # Resolve cited file on disk.
            resolved: pathlib.Path | None = None
            if "/" in cite.raw_file:
                resolved, escaped = _exact_case_resolve(repo_root, cite.raw_file)
                if escaped:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "path_outside_repo",
                            f"cited path resolves outside repository root: {cite.raw_file!r}",
                        )
                    )
                    continue
            else:
                index = py_index if cite.kind == "python" else web_index
                matches = index.get(cite.raw_file, [])
                if not matches and cite.raw_file in escaped_names:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "path_outside_repo",
                            f"bare test filename {cite.raw_file!r} resolves via symlink outside repository root",
                        )
                    )
                    continue
                if len(matches) == 1:
                    resolved = matches[0]
                elif len(matches) > 1:
                    rels = [m.relative_to(repo_root).as_posix() for m in matches]
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "ambiguous_test_file",
                            f"bare test filename {cite.raw_file!r} matches multiple files: {rels}",
                        )
                    )
                    continue

            if resolved is None:
                key = (ruling.ruling_id, cite.raw_file)
                if cite.status_kind == "owed" and key in preexisting_stale:
                    matched_preexisting.add(key)
                    continue
                violations.append(
                    Violation(
                        cite.line,
                        ruling.ruling_id,
                        "missing_test_file",
                        f"cited {cite.kind} test file does not exist: {cite.raw_file!r}",
                    )
                )
                continue

            if cite.kind == "python":
                if resolved not in py_cache:
                    try:
                        py_cache[resolved] = _inspect_python_file(resolved)
                    except SyntaxError as exc:
                        py_cache[resolved] = f"SyntaxError: {exc.msg} (line {exc.lineno})"
                info = py_cache[resolved]
                if isinstance(info, str):
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "unparseable_python_test",
                            f"{resolved.relative_to(repo_root).as_posix()}: {info}",
                        )
                    )
                    continue
                if not info.has_test_def:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "empty_python_test_file",
                            f"{resolved.relative_to(repo_root).as_posix()} defines zero active `test_*` functions or TestCase methods",
                        )
                    )
                if cite.symbol:
                    if "::" in cite.symbol:
                        cls_name, member = cite.symbol.split("::", 1)
                        if cls_name not in info.classes:
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "missing_python_class",
                                    f"class {cls_name!r} not found in {resolved.relative_to(repo_root).as_posix()}",
                                )
                            )
                        else:
                            found, is_skipped = _lookup_class_member(info, cls_name, member)
                            if not found:
                                violations.append(
                                    Violation(
                                        cite.line,
                                        ruling.ruling_id,
                                        "missing_python_method",
                                        f"method {cls_name}::{member} not found in {resolved.relative_to(repo_root).as_posix()}",
                                    )
                                )
                            elif is_skipped:
                                violations.append(
                                    Violation(
                                        cite.line,
                                        ruling.ruling_id,
                                        "skipped_python_test",
                                        f"{cls_name}::{member} in {resolved.relative_to(repo_root).as_posix()} is unconditionally skipped",
                                    )
                                )
                    else:
                        if cite.symbol in info.classes:
                            if cite.symbol in info.skipped_classes:
                                violations.append(
                                    Violation(
                                        cite.line,
                                        ruling.ruling_id,
                                        "skipped_python_test",
                                        f"class {cite.symbol!r} in {resolved.relative_to(repo_root).as_posix()} is unconditionally skipped",
                                    )
                                )
                        elif cite.symbol in info.top_funcs:
                            if cite.symbol in info.skipped_top_funcs:
                                violations.append(
                                    Violation(
                                        cite.line,
                                        ruling.ruling_id,
                                        "skipped_python_test",
                                        f"function {cite.symbol!r} in {resolved.relative_to(repo_root).as_posix()} is unconditionally skipped",
                                    )
                                )
                        else:
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "missing_python_symbol",
                                    f"symbol {cite.symbol!r} not found in {resolved.relative_to(repo_root).as_posix()}",
                                )
                            )
            else:
                if resolved not in web_cache:
                    raw_js = resolved.read_text(encoding="utf-8")
                    web_cache[resolved] = _inspect_vitest_file(raw_js)
                has_active, titles = web_cache[resolved]
                if not has_active:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "empty_web_test_file",
                            f"{resolved.relative_to(repo_root).as_posix()} has zero active `it(...)`/`test(...)` blocks",
                        )
                    )
                elif cite.web_title:
                    if not any(cite.web_title in title for title in titles):
                        violations.append(
                            Violation(
                                cite.line,
                                ruling.ruling_id,
                                "missing_web_test_title",
                                f"active Vitest test title {cite.web_title!r} not found in {resolved.relative_to(repo_root).as_posix()}",
                            )
                        )

    unused = preexisting_stale - matched_preexisting
    for ruling_id, raw_file in sorted(unused):
        violations.append(
            Violation(
                0,
                ruling_id,
                "obsolete_preexisting_allowlist",
                f"allowlisted stale citation ({ruling_id!r}, {raw_file!r}) is no longer stale — remove it from PREEXISTING_STALE_CITATIONS",
            )
        )

    violations.sort(key=lambda v: (v.line == 0, v.line, v.ruling_id, v.code, v.detail))

    return ValidationReport(
        rulings=tuple(rulings),
        violations=tuple(violations),
        matched_preexisting=frozenset(matched_preexisting),
        unused_preexisting=frozenset(unused),
    )


class ProductRulingsCitationsTest(unittest.TestCase):
    """Validates the real `PRODUCT_RULINGS.md` on disk against the repository."""

    def test_every_ruling_and_cited_test_in_PRODUCT_RULINGS_is_valid(self):
        self.assertTrue(
            PRODUCT_RULINGS_PATH.is_file(),
            "PRODUCT_RULINGS.md must exist at repository root",
        )
        text = PRODUCT_RULINGS_PATH.read_text(encoding="utf-8")
        report = validate_product_rulings(text, REPO_ROOT)
        self.assertGreaterEqual(
            len(report.rulings),
            107,
            f"expected at least 107 parsed rulings in PRODUCT_RULINGS.md, found {len(report.rulings)}",
        )
        self.assertEqual(
            [v.format() for v in report.violations],
            [],
            "PRODUCT_RULINGS.md has invalid ruling status or broken test citations:\n"
            + "\n".join(v.format() for v in report.violations),
        )

    def test_every_real_web_test_file_matches_pattern_and_has_active_tests(self):
        """Every real `web/src/**/*.test.*` file must match `_WEB_FILE_RE` and lex as active."""
        web_src = REPO_ROOT / "web/src"
        web_files = sorted(
            p for p in web_src.rglob("*")
            if p.is_file() and re.search(r"\.(?:test|spec)\.[tj]sx?$", p.name)
        )
        self.assertGreater(len(web_files), 0, "expected real web test files under web/src/")
        unmatched = []
        inactive = []
        for path in web_files:
            rel = path.relative_to(REPO_ROOT).as_posix()
            if not _WEB_FILE_RE.fullmatch(rel):
                unmatched.append(rel)
            has_active, _titles = _inspect_vitest_file(path.read_text(encoding="utf-8"))
            if not has_active:
                inactive.append(rel)
        self.assertEqual(unmatched, [], f"real web test files not matched by _WEB_FILE_RE: {unmatched}")
        self.assertEqual(inactive, [], f"real web test files not recognized as active by lexer: {inactive}")


class ProductRulingsCitationsSelfTest(unittest.TestCase):
    """Kill-table / mutation self-tests proving the parser and validator fail closed."""

    def _make_repo(self) -> tempfile.TemporaryDirectory[str]:
        tmp = tempfile.TemporaryDirectory()
        root = pathlib.Path(tmp.name)
        (root / "packages/spine/tests").mkdir(parents=True)
        (root / "road").mkdir(parents=True)
        (root / "evals").mkdir(parents=True)
        (root / "web/src/console").mkdir(parents=True)

        (root / "packages/spine/tests/test_alpha.py").write_text(
            "import unittest\n\n"
            "def _helper():\n"
            "    return True\n\n"
            "class AlphaBase(unittest.TestCase):\n"
            "    def test_inherited(self):\n"
            "        self.assertTrue(True)\n\n"
            "class AlphaTest(AlphaBase):\n"
            "    def test_one(self):\n"
            "        self.assertTrue(True)\n\n"
            "    def test_two(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        (root / "packages/spine/tests/test_beta.py").write_text(
            "import unittest\n\n"
            "class BetaTest(unittest.TestCase):\n"
            "    def test_beta_only(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        (root / "packages/spine/tests/test_empty_py.py").write_text(
            "# No test_* functions or methods defined here.\n"
            "CONSTANT = 1\n",
            encoding="utf-8",
        )
        (root / "web/src/console/Widget.test.tsx").write_text(
            "import { describe, it, expect } from 'vitest'\n"
            "describe('Widget suite', () => {\n"
            "  it('W-1 renders the guarded panel ' + 'without leaking', () => {\n"
            "    expect(true).toBe(true)\n"
            "  })\n"
            "  it.each([1, 2])('E-1 parameterized row %i', (n) => {\n"
            "    expect(n).toBeGreaterThan(0)\n"
            "  })\n"
            "  it.concurrent('C-1 concurrent check', () => {\n"
            "    expect(true).toBe(true)\n"
            "  })\n"
            "})\n",
            encoding="utf-8",
        )
        (root / "web/src/console/Empty.test.tsx").write_text(
            "import { describe } from 'vitest'\n"
            "// it('commented out fake test', () => {})\n"
            "describe('no runnable tests here', () => {\n"
            "  // it.skip('also skipped', () => {})\n"
            "})\n",
            encoding="utf-8",
        )
        (root / "web/src/console/SkippedOnly.test.tsx").write_text(
            "import { describe, it } from 'vitest'\n"
            "describe('only skipped', () => {\n"
            "  it.skip('never runs', () => {})\n"
            "  it.todo('not written yet')\n"
            "})\n",
            encoding="utf-8",
        )
        return tmp

    def _validate(
        self,
        md: str,
        root: pathlib.Path,
        preexisting: frozenset[tuple[str, str]] = frozenset(),
    ) -> ValidationReport:
        return validate_product_rulings(md, root, preexisting_stale=preexisting)

    def test_positive_controls_pass_cleanly(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Product rulings\n\n"
                "# Section A\n\n"
                "**ruling 1 (2026-12-01)** · source `example.md:1-1`\n\n"
                "<!-- BEGIN ruling 1 -->\n"
                "Historical text mentioning `does_not_exist_historical.py::Gone::method`.\n"
                "<!-- END ruling 1 -->\n\n"
                "kept by: packages/spine/tests/test_alpha.py::AlphaTest::test_one; "
                "test_alpha.py AlphaTest::test_inherited; test_alpha.py _helper\n\n"
                "**ruling 2 (2026-12-01)** · source `example.md:2-2`\n\n"
                "kept by: Widget.test.tsx W-1 renders the guarded panel without leaking; "
                "Widget.test.tsx E-1 parameterized row %i; "
                "Widget.test.tsx C-1 concurrent check\n\n"
                "**ruling 3 (2026-12-01)** · source `example.md:3-3`\n\n"
                "OWED: no test yet.\n\n"
                "**ruling 4 (2026-12-01)** · source `example.md:4-4`\n\n"
                "replaced: superseded by ruling 1\n"
            )
            report = self._validate(md, root)
            self.assertEqual(len(report.rulings), 4)
            self.assertEqual([v.format() for v in report.violations], [])

    def test_fails_on_nonexistent_python_test_file(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 10 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/test_does_not_exist.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual([v.code for v in report.violations], ["missing_test_file"])

    def test_fails_on_missing_python_class_and_method(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 11 (2026-12-01)**\n\n"
                "kept by: test_alpha.py::MissingClass::test_bar; "
                "test_alpha.py::AlphaTest::test_missing; "
                "test_alpha.py MissingSymbol\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [v.code for v in report.violations],
                ["missing_python_class", "missing_python_method", "missing_python_symbol"],
            )

    def test_fails_on_python_file_with_zero_tests(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 12 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/test_empty_py.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual([v.code for v in report.violations], ["empty_python_test_file"])

    def test_fails_on_nonexistent_or_empty_or_skipped_web_test_file(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 13 (2026-12-01)**\n\n"
                "kept by: web/src/console/Missing.test.tsx\n\n"
                "**ruling 14 (2026-12-01)**\n\n"
                "kept by: web/src/console/Empty.test.tsx\n\n"
                "**ruling 15 (2026-12-01)**\n\n"
                "kept by: SkippedOnly.test.tsx\n\n"
                "**ruling 16 (2026-12-01)**\n\n"
                "kept by: Widget.test.tsx W-99 renamed test title that does not exist\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [v.code for v in report.violations],
                [
                    "missing_test_file",
                    "empty_web_test_file",
                    "empty_web_test_file",
                    "missing_web_test_title",
                ],
            )

    def test_vitest_lexer_blocks_regex_desync_method_calls_decls_fails_and_skipped_describes(self):
        """Regression suite for P0 Vitest lexer and scope-tracking bypasses."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1. Regex literal with apostrophe must not desync subsequent block comment.
            (root / "web/src/console/RegexDesync.test.tsx").write_text(
                "const apostropheRe = /'/;\n"
                "/* it('commented out fake test', () => {}) */\n"
                "export const ok = apostropheRe.source\n",
                encoding="utf-8",
            )
            # 2. Method `.test(...)` and `function test(...)` are NOT Vitest tests.
            (root / "web/src/console/MethodAndDecl.test.tsx").write_text(
                "export const digits = /^\\d+$/.test('123');\n"
                "export function test(name: string, fn: () => void) { return [name, fn] }\n",
                encoding="utf-8",
            )
            # 3. `it.fails` / `test.fails` must not count as active passing proof.
            (root / "web/src/console/FailsOnly.test.tsx").write_text(
                "import { it, test } from 'vitest'\n"
                "it.fails('known broken', () => { throw new Error('boom') })\n"
                "test.fails('also broken', () => { throw new Error('boom') })\n",
                encoding="utf-8",
            )
            # 4. `describe.skip` / `describe.skipIf` / `describe.todo` hide nested tests.
            (root / "web/src/console/SkippedDescribe.test.tsx").write_text(
                "import { describe, it, test } from 'vitest'\n"
                "describe.skip('skipped suite', () => {\n"
                "  it('S-1 nested inside describe.skip', () => {})\n"
                "})\n"
                "describe.skipIf(true)('conditional skip', () => {\n"
                "  test('S-2 nested inside describe.skipIf', () => {})\n"
                "})\n"
                "describe.todo('todo suite', () => {\n"
                "  it('S-3 nested inside describe.todo', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            # 5. Active test beside: skipped describe, empty describe, string/template fakes.
            (root / "web/src/console/MixedTitles.test.tsx").write_text(
                "import { describe, it, expect } from 'vitest'\n"
                "const fakeStr = \"it('FAKE-STR', () => {})\";\n"
                "const fakeTpl = `it('FAKE-TPL', () => {})`;\n"
                "describe('PROMISED-EMPTY-DESCRIBE', () => {})\n"
                "describe.skip('skipped', () => {\n"
                "  it('SKIPPED-TITLE', () => {})\n"
                "})\n"
                "it('REAL-ACTIVE', () => { expect(fakeStr + fakeTpl).toBeTruthy() })\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 101 (2026-12-01)**\n\n"
                "kept by: web/src/console/RegexDesync.test.tsx\n\n"
                "**ruling 102 (2026-12-01)**\n\n"
                "kept by: web/src/console/MethodAndDecl.test.tsx\n\n"
                "**ruling 103 (2026-12-01)**\n\n"
                "kept by: web/src/console/FailsOnly.test.tsx\n\n"
                "**ruling 104 (2026-12-01)**\n\n"
                "kept by: web/src/console/SkippedDescribe.test.tsx\n\n"
                "**ruling 105 (2026-12-01)**\n\n"
                "kept by: MixedTitles.test.tsx FAKE-STR; "
                "MixedTitles.test.tsx FAKE-TPL; "
                "MixedTitles.test.tsx PROMISED-EMPTY-DESCRIBE; "
                "MixedTitles.test.tsx SKIPPED-TITLE; "
                "MixedTitles.test.tsx REAL-ACTIVE\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 101 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 102 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 103 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 104 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                ],
            )

    def test_citation_extraction_catches_multiline_chained_backticked_linked_and_web_titles(self):
        """Regression suite for P0 citation extraction drop bypasses."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                # 1. Multi-line wrapped status continuation.
                "**ruling 201 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one;\n"
                "  test_alpha.py AlphaTest::test_DOES_NOT_EXIST\n\n"
                # 2. Markdown-linked Python file preserves position for chained symbol.
                "**ruling 202 (2026-12-01)**\n\n"
                "kept by: [test_alpha.py](packages/spine/tests/test_alpha.py), `AlphaTest.test_DOES_NOT_EXIST`\n\n"
                # 3. Markdown-linked second file in new segment binds symbol to second file (test_beta.py).
                "**ruling 203 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one; "
                "[test_beta.py](packages/spine/tests/test_beta.py), `AlphaTest.test_one`\n\n"
                # 4. Closing backtick between `.py` and following symbol (plain & backticked).
                "**ruling 204 (2026-12-01)**\n\n"
                "kept by: `test_alpha.py` AlphaTest::test_DOES_NOT_EXIST; "
                "`test_alpha.py` `test_DOES_NOT_EXIST`; "
                "`test_alpha.py` `MissingClass`\n\n"
                # 5. Comma/`and`-chained Python symbols.
                "**ruling 205 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, AlphaTest::test_DOES_NOT_EXIST; "
                "test_alpha.py::AlphaTest::test_one and AlphaTest::test_ALSO_MISSING; "
                "test_alpha.py, AlphaTest.test_DOT_MISSING\n\n"
                # 6. Backticked, comma-separated, Markdown-linked, and `on`-starting Web titles.
                "**ruling 206 (2026-12-01)**\n\n"
                "kept by: Widget.test.tsx `NONEXISTENT BACKTICK`; "
                "Widget.test.tsx W-1 renders the guarded panel, Widget.test.tsx NONEXISTENT SECOND; "
                "[Widget.test.tsx](web/src/console/Widget.test.tsx) NONEXISTENT LINKED; "
                "Widget.test.tsx on error does something fake\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 201 (2026-12-01)", "missing_python_method"),
                    ("ruling 202 (2026-12-01)", "missing_python_method"),
                    ("ruling 203 (2026-12-01)", "missing_python_class"),
                    ("ruling 204 (2026-12-01)", "missing_python_method"),
                    ("ruling 204 (2026-12-01)", "missing_python_symbol"),
                    ("ruling 204 (2026-12-01)", "missing_python_symbol"),
                    ("ruling 205 (2026-12-01)", "missing_python_method"),
                    ("ruling 205 (2026-12-01)", "missing_python_method"),
                    ("ruling 205 (2026-12-01)", "missing_python_method"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                ],
            )

    def test_python_ast_rejects_unconditionally_skipped_and_bare_non_testcase_classes(self):
        """Regression suite for P1 skipped-Python bypass and P2 bare-class bypass."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_all_skipped.py").write_text(
                "import unittest\n\n"
                "@unittest.skip('deferred forever')\n"
                "class SkippedClass(unittest.TestCase):\n"
                "    def test_inside_skipped_class(self):\n"
                "        pass\n\n"
                "class PartiallySkipped(unittest.TestCase):\n"
                "    @unittest.skipIf(True, 'always skipped')\n"
                "    def test_skipped_method(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_mixed_skip.py").write_text(
                "import unittest\n\n"
                "class MixedTest(unittest.TestCase):\n"
                "    def test_active(self):\n"
                "        self.assertTrue(True)\n\n"
                "    @unittest.skip('muted')\n"
                "    def test_muted(self):\n"
                "        pass\n\n"
                "@unittest.skip('whole class muted')\n"
                "class MutedClass(unittest.TestCase):\n"
                "    def test_hidden(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_bare_class.py").write_text(
                "class FakeNonTestCase:\n"
                "    def test_never_collected_by_unittest(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 301 (2026-12-01)**\n\n"
                "kept by: test_all_skipped.py\n\n"
                "**ruling 302 (2026-12-01)**\n\n"
                "kept by: test_mixed_skip.py MixedTest::test_muted; "
                "test_mixed_skip.py MutedClass; "
                "test_mixed_skip.py MutedClass::test_hidden\n\n"
                "**ruling 303 (2026-12-01)**\n\n"
                "kept by: test_bare_class.py FakeNonTestCase::test_never_collected_by_unittest\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 301 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 302 (2026-12-01)", "skipped_python_test"),
                    ("ruling 302 (2026-12-01)", "skipped_python_test"),
                    ("ruling 302 (2026-12-01)", "skipped_python_test"),
                    ("ruling 303 (2026-12-01)", "empty_python_test_file"),
                ],
            )

    def test_markdown_fence_and_verbatim_marker_desync_hardening(self):
        """Regression suite for P1 code-fence and single-line/trailing verbatim desync."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                # 1. 4-space indented ``` must NOT open a fence and hide ruling 402.
                "**ruling 401 (2026-12-01)**\n\n"
                "    ```not a fence\n"
                "OWED: real owed ruling\n\n"
                "**ruling 402 (2026-12-01)**\n\n"
                "kept by: test_never_hidden_by_indent.py\n\n"
                # 2. Inline triple-backtick code span must NOT open a fence and hide ruling 404.
                "**ruling 403 (2026-12-01)**\n\n"
                "```inline code span```\n"
                "OWED: real owed ruling\n\n"
                "**ruling 404 (2026-12-01)**\n\n"
                "kept by: test_never_hidden_by_inline_backticks.py\n\n"
                # 3. Single-line BEGIN..END must NOT swallow ruling 406.
                "**ruling 405 (2026-12-01)**\n\n"
                "<!-- BEGIN ruling 405 --> verbatim text <!-- END ruling 405 -->\n"
                "OWED: real owed ruling\n\n"
                "**ruling 406 (2026-12-01)**\n\n"
                "kept by: test_never_swallowed_by_single_line_verbatim.py\n\n"
                # 4. Malformed BEGIN with trailing text fails closed.
                "**ruling 407 (2026-12-01)**\n\n"
                "<!-- BEGIN ruling 407 --> trailing text\n"
                "OWED: real owed ruling\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 402 (2026-12-01)", "missing_test_file"),
                    ("ruling 404 (2026-12-01)", "missing_test_file"),
                    ("ruling 406 (2026-12-01)", "missing_test_file"),
                    ("ruling 407 (2026-12-01)", "malformed_verbatim_marker"),
                ],
            )

    def test_symlink_repo_escape_blocked_for_bare_and_relative_citations(self):
        """Regression suite for P1 symlink repo-escape bypass."""
        with self._make_repo() as td, tempfile.TemporaryDirectory() as outside_td:
            root = pathlib.Path(td)
            outside = pathlib.Path(outside_td)
            ext_py = outside / "test_escaped.py"
            ext_py.write_text(
                "import unittest\nclass E(unittest.TestCase):\n    def test_x(self): pass\n",
                encoding="utf-8",
            )
            ext_web = outside / "Escaped.test.tsx"
            ext_web.write_text("it('escaped', () => {})\n", encoding="utf-8")

            (root / "packages/spine/tests/test_escaped.py").symlink_to(ext_py)
            (root / "web/src/console/Escaped.test.tsx").symlink_to(ext_web)

            md = (
                "# Section\n\n"
                "**ruling 501 (2026-12-01)**\n\n"
                "kept by: test_escaped.py; packages/spine/tests/test_escaped.py; "
                "Escaped.test.tsx; web/src/console/Escaped.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [v.code for v in report.violations],
                [
                    "path_outside_repo",
                    "path_outside_repo",
                    "path_outside_repo",
                    "path_outside_repo",
                ],
            )

    def test_p2_placeholder_reasons_list_and_italic_headers_and_duplicate_ids(self):
        """Regression suite for P2 status reasons, list/italic headers, and duplicate IDs."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 601 (2026-12-01)**\n\n"
                "OWED: -\n\n"
                "**ruling 602 (2026-12-01)**\n\n"
                "OWED: TBD\n\n"
                "**ruling 603 (2026-12-01)**\n\n"
                "replaced: ...\n\n"
                "- **ruling 604 (2026-12-01)**\n\n"
                "List-prefixed ruling missing its status line.\n\n"
                "**ruling 605 — *urgent* safety case**\n\n"
                "Italic-containing bold ruling missing its status line.\n\n"
                "**ruling 601 (2026-12-01)**\n\n"
                "OWED: duplicate ruling id must be flagged\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 601 (2026-12-01)", "empty_status_reason"),
                    ("ruling 602 (2026-12-01)", "empty_status_reason"),
                    ("ruling 603 (2026-12-01)", "empty_status_reason"),
                    ("ruling 604 (2026-12-01)", "missing_status"),
                    ("ruling 605 — *urgent* safety case", "missing_status"),
                    ("ruling 601 (2026-12-01)", "duplicate_ruling_id"),
                ],
            )

    def test_fails_on_ruling_with_neither_citation_nor_owed_marker(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 20 (2026-12-01)**\n\n"
                "Asked: some question with no status line beneath it.\n\n"
                "## Ruling 21 — Markdown subheading ruling\n\n"
                "Also missing a status line.\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 20 (2026-12-01)", "missing_status"),
                    ("Ruling 21 — Markdown subheading ruling", "missing_status"),
                ],
            )

    def test_fails_on_kept_by_without_files_or_multiple_status_lines(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 22 (2026-12-01)**\n\n"
                "kept by: verified manually by eye\n\n"
                "**ruling 23 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one\n"
                "OWED: contradictory second status\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 22 (2026-12-01)", "kept_by_without_citations"),
                    ("ruling 23 (2026-12-01)", "multiple_status_lines"),
                ],
            )

    def test_markdown_edges_backticks_links_multi_citations_and_code_blocks(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md_ok = (
                "# Section\n\n"
                "**ruling 30 (2026-12-01)**\n\n"
                "```markdown\n"
                "**fake ruling inside code block**\n"
                "kept by: test_never_parsed.py\n"
                "```\n\n"
                "kept by: `test_alpha.py`, `AlphaTest.test_one` and `AlphaTest.test_two`; "
                "[AlphaTest::test_inherited](packages/spine/tests/test_alpha.py); "
                "[Widget.test.tsx](web/src/console/Widget.test.tsx)\n"
            )
            ok_report = self._validate(md_ok, root)
            self.assertEqual(len(ok_report.rulings), 1)
            self.assertEqual([v.format() for v in ok_report.violations], [])

            # Spoofed `OWED:` inside a fenced code block must NOT satisfy status,
            # and a broken Markdown link target must fail closed.
            md_bad = (
                "# Section\n\n"
                "**ruling 31 (2026-12-01)**\n\n"
                "```\n"
                "OWED: spoofed inside code fence\n"
                "```\n\n"
                "**ruling 32 (2026-12-01)**\n\n"
                "kept by: [test_alpha.py](packages/spine/tests/test_missing_target.py)\n\n"
                "**ruling 33 (2026-12-01)**\n\n"
                "kept by: `test_alpha.py`, `AlphaTest.test_does_not_exist`\n"
            )
            bad_report = self._validate(md_bad, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in bad_report.violations],
                [
                    ("ruling 31 (2026-12-01)", "missing_status"),
                    ("ruling 32 (2026-12-01)", "missing_test_file"),
                    ("ruling 33 (2026-12-01)", "missing_python_method"),
                ],
            )

    def test_fails_on_unclosed_verbatim_or_code_fence_and_path_traversal(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md_unclosed = (
                "# Section\n\n"
                "**ruling 40 (2026-12-01)**\n\n"
                "<!-- BEGIN ruling 40 -->\n"
                "Never closed, which would otherwise swallow ruling 41.\n\n"
                "**ruling 41 (2026-12-01)**\n\n"
                "kept by: test_missing.py\n"
            )
            r1 = self._validate(md_unclosed, root)
            self.assertIn("unclosed_begin_marker", [v.code for v in r1.violations])

            md_unclosed_fence = (
                "# Section\n\n"
                "**ruling 41b (2026-12-01)**\n\n"
                "```markdown\n"
                "Never closed code fence.\n"
            )
            r_fence = self._validate(md_unclosed_fence, root)
            self.assertIn("unclosed_code_fence", [v.code for v in r_fence.violations])

            md_traversal = (
                "# Section\n\n"
                "**ruling 42 (2026-12-01)**\n\n"
                "kept by: ../outside_test.py\n"
            )
            r2 = self._validate(md_traversal, root)
            self.assertEqual([v.code for v in r2.violations], ["path_outside_repo"])

    def test_fails_on_ambiguous_bare_filename_across_test_roots(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "road/test_alpha.py").write_text(
                "def test_road_side():\n    pass\n", encoding="utf-8"
            )
            md = (
                "# Section\n\n"
                "**ruling 50 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one\n"
            )
            report = self._validate(md, root)
            self.assertEqual([v.code for v in report.violations], ["ambiguous_test_file"])

    def test_preexisting_allowlist_is_exact_owed_only_and_non_rotting(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            allow = frozenset({("ruling 60 (2026-12-01)", "test_gone.py")})

            # Exact `(ruling_id, file)` on an `OWED:` line passes.
            md_owed = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "OWED: partial note referencing test_gone.py\n"
            )
            self.assertEqual(self._validate(md_owed, root, preexisting=allow).violations, ())

            # Same file on a `kept by:` line MUST NOT be allowlisted (even if an
            # earlier `OWED:` line also appears on the ruling — per-citation status_kind).
            md_kept = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "OWED: first line\n"
                "kept by: test_gone.py\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_kept, root, preexisting=allow).violations],
                ["missing_test_file", "multiple_status_lines", "obsolete_preexisting_allowlist"],
            )

            # Once fixed in markdown, an obsolete allowlist entry MUST fail.
            md_fixed = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "OWED: stale note was cleaned up\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_fixed, root, preexisting=allow).violations],
                ["obsolete_preexisting_allowlist"],
            )

    def test_hardening_edges_owed_bad_symbol_malformed_colons_string_spoof_and_case(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/StringSpoof.test.tsx").write_text(
                "export const fake = \"it('not a real test', () => {})\";\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 70 (2026-12-01)**\n\n"
                "OWED: partial: test_alpha.py AlphaTest::test_removed\n\n"
                "**ruling 71 (2026-12-01)**\n\n"
                "kept by: test_alpha.py:: ; test_alpha.py::A::B::C\n\n"
                "**ruling 72 (2026-12-01)**\n\n"
                "kept by: web/src/console/StringSpoof.test.tsx\n\n"
                "**ruling 73 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/Test_Alpha.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 70 (2026-12-01)", "missing_python_method"),
                    ("ruling 71 (2026-12-01)", "malformed_symbol"),
                    ("ruling 71 (2026-12-01)", "malformed_symbol"),
                    ("ruling 72 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 73 (2026-12-01)", "missing_test_file"),
                ],
            )

    def test_r2_p0_dotted_web_filenames_matched_and_validated(self):
        """Regression suite for R2 P0 dotted web test filenames."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/ReportPage.appeal-notice.test.tsx").write_text(
                "import { it, expect } from 'vitest'\n"
                "it('renders appeal notice', () => { expect(true).toBe(true) })\n",
                encoding="utf-8",
            )
            md_ok = (
                "# Section\n\n"
                "**ruling 701 (2026-12-01)**\n\n"
                "kept by: web/src/ReportPage.appeal-notice.test.tsx\n"
            )
            self.assertEqual(self._validate(md_ok, root).violations, ())

            md_bad = (
                "# Section\n\n"
                "**ruling 702 (2026-12-01)**\n\n"
                "kept by: test_alpha.py; web/src/ReportPage.NONEXISTENT.test.tsx\n"
            )
            self.assertEqual(
                [(v.ruling_id, v.code) for v in self._validate(md_bad, root).violations],
                [("ruling 702 (2026-12-01)", "missing_test_file")],
            )

    def test_r2_p0_vitest_jsx_apostrophe_post_paren_regex_fails_runif_generics_and_templates(self):
        """Regression suite for R2 P0 JS/TS lexer and Vitest scope-tracker defects."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/JsxApostrophe.test.tsx").write_text(
                "export const el = <p>Don't run this</p>\n"
                "/* it('commented out after JSX apostrophe', () => {}) */\n",
                encoding="utf-8",
            )
            (root / "web/src/console/PostParenRegex.test.tsx").write_text(
                "if (true) /'/.test('a'); /* it('same-line commented fake', () => {}) */\n"
                "if (true) /'/.test('b');\n"
                "/* it('next-line commented fake', () => {}) */\n",
                encoding="utf-8",
            )
            (root / "web/src/console/FailsRunIfSuite.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "describe.fails('failing suite', () => {\n"
                "  it('F-1 nested inside describe.fails', () => {})\n"
                "})\n"
                "describe.runIf(false)('conditional suite', () => {\n"
                "  it('R-1 nested inside describe.runIf', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/GenericAndTaggedSkip.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "const v = 1\n"
                "describe.skip.each<number>([1, 2])('generic skip', () => {\n"
                "  it('G-1 nested inside generic skip', () => {})\n"
                "})\n"
                "describe.skip.each`col\\n${v}`('tagged tpl skip', () => {\n"
                "  it('T-1 nested inside tagged template skip', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/InterpolatedTitle.test.tsx").write_text(
                "import { it, expect } from 'vitest'\n"
                "const state = 'open'\n"
                "it(`(R3-D1) ${state}`, async () => { expect(state).toBe('open') })\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 710 (2026-12-01)**\n\n"
                "kept by: web/src/console/JsxApostrophe.test.tsx\n\n"
                "**ruling 711 (2026-12-01)**\n\n"
                "kept by: web/src/console/PostParenRegex.test.tsx\n\n"
                "**ruling 712 (2026-12-01)**\n\n"
                "kept by: web/src/console/FailsRunIfSuite.test.tsx\n\n"
                "**ruling 713 (2026-12-01)**\n\n"
                "kept by: web/src/console/GenericAndTaggedSkip.test.tsx\n\n"
                "**ruling 714 (2026-12-01)**\n\n"
                "kept by: web/src/console/InterpolatedTitle.test.tsx `(R3-D1)`\n\n"
                "**ruling 715 (2026-12-01)**\n\n"
                "kept by: web/src/console/InterpolatedTitle.test.tsx `(R3-MISSING)`\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 710 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 711 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 712 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 713 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 715 (2026-12-01)", "missing_web_test_title"),
                ],
            )

    def test_r2_p1_triple_colon_malformed_symbols_and_comma_chained_bare_symbols(self):
        """Regression suite for R2 P1 malformed multi-colon symbols and bare comma-chained symbols."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 720 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one::EXTRA_GARBAGE\n\n"
                "**ruling 721 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, AlphaTest::test_one::EXTRA_GARBAGE\n\n"
                "**ruling 722 (2026-12-01)**\n\n"
                "kept by: test_alpha.py, `AlphaTest::test_one::EXTRA_GARBAGE`\n\n"
                "**ruling 723 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, test_DOES_NOT_EXIST, MissingClass\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 720 (2026-12-01)", "malformed_symbol"),
                    ("ruling 721 (2026-12-01)", "malformed_symbol"),
                    ("ruling 722 (2026-12-01)", "malformed_symbol"),
                    ("ruling 723 (2026-12-01)", "missing_python_symbol"),
                    ("ruling 723 (2026-12-01)", "missing_python_symbol"),
                ],
            )

    def test_r2_p1_p2_expected_failure_not_bool_override_shadowing_and_numbered_headers(self):
        """Regression suite for R2 P1 expectedFailure/xfail and R2 P2 override, UnaryOp Not, and numbered headers."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_xfail_only.py").write_text(
                "import unittest\n\n"
                "class XfailOnly(unittest.TestCase):\n"
                "    @unittest.expectedFailure\n"
                "    def test_known_broken(self):\n"
                "        self.fail('broken')\n\n"
                "    @unittest.skipIf(not False, 'negated constant')\n"
                "    def test_negated_skip_if(self):\n"
                "        pass\n\n"
                "    @unittest.skipUnless(not True, 'negated unless')\n"
                "    def test_negated_skip_unless(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_xfail_mixed.py").write_text(
                "import unittest\n\n"
                "class MixedXfail(unittest.TestCase):\n"
                "    def test_active(self):\n"
                "        self.assertTrue(True)\n\n"
                "    @unittest.expectedFailure\n"
                "    def test_xf(self):\n"
                "        self.fail('broken')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_ovr.py").write_text(
                "import unittest\n\n"
                "class Mixin:\n"
                "    def test_x(self):\n"
                "        self.assertTrue(True)\n\n"
                "class Sub(Mixin, unittest.TestCase):\n"
                "    @unittest.skip('muted override')\n"
                "    def test_x(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 730 (2026-12-01)**\n\n"
                "kept by: test_xfail_only.py\n\n"
                "**ruling 731 (2026-12-01)**\n\n"
                "kept by: test_xfail_mixed.py MixedXfail::test_xf\n\n"
                "**ruling 732 (2026-12-01)**\n\n"
                "kept by: test_ovr.py\n\n"
                "1. **ruling 733 (2026-12-01)**\n\n"
                "Numbered-list ruling missing its status line.\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 730 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 731 (2026-12-01)", "skipped_python_test"),
                    ("ruling 732 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 733 (2026-12-01)", "missing_status"),
                ],
            )


if __name__ == "__main__":
    unittest.main()
