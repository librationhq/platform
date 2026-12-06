"""3_Engineering.md section 7: PRODUCT_RULINGS.md citation integrity check.

Every product ruling of the founder in `PRODUCT_RULINGS.md` must declare an
explicit status under the ruling:

- `kept by:` / `kept by (...):` naming at least one real, existing test file
  (and, where cited, real AST-verified Python classes/methods/functions or
  uncommented Vitest test blocks/titles);
- `OWED:` with a non-empty reason (any partial or parenthetical test file or
  symbol mentioned on that status line is still verified on disk/AST); or
- `replaced:` with a non-empty reason (for a superseded ruling shown only for
  historical continuity).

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

_BEGIN_RE = re.compile(r"^<!--\s*BEGIN\b.*-->$")
_END_RE = re.compile(r"^<!--\s*END\b.*-->$")
_FENCE_RE = re.compile(r"^(`{3,}|~{3,})")
_BOLD_HEADER_RE = re.compile(r"^\*\*([^*]+?)\*\*(.*)$")
_SUBHEADING_RE = re.compile(r"^#{2,3}\s+(.+?)\s*$")
_STATUS_KEPT_RE = re.compile(r"^[ ]{0,3}kept by(?:\s*\([^)]*\))?:\s*(.*)$")
_STATUS_OWED_RE = re.compile(r"^[ ]{0,3}OWED:\s*(.*)$")
_STATUS_REPLACED_RE = re.compile(r"^[ ]{0,3}replaced:\s*(.*)$")

_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_PY_FILE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:(?:\.\./|/)+[\w./-]*|[\w./-]+/)?[\w-]+\.py)"
    r"(?:(?P<colons>::(?P<colon_sym>[^\s,;|`)\]]*))|\s+(?P<space_sym>[A-Za-z_][\w]*(?:::[A-Za-z_][\w]*|\.[A-Za-z_][\w]*)?))?"
)
_WEB_FILE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:(?:\.\./|/)+[\w./-]*|[\w./-]+/)?[\w-]+\.(?:test|spec)\.[tj]sx?)"
    r"(?![\w-])"
)
_BACKTICK_DOT_SYM_RE = re.compile(
    r"`(?P<cls>[A-Z][A-Za-z0-9_]*)(?:\.|::)(?P<member>[A-Za-z_][A-Za-z0-9_]*)`"
)
_JS_COMMENT_OR_STRING_RE = re.compile(
    r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|//[^\n]*|/\*[\s\S]*?\*/"""
)
_VITEST_ACTIVE_CALL_RE = re.compile(
    r"\b(?:it|test)\s*(?:\.(?:only|each|concurrent|sequential|fails))*\s*\("
)
_VITEST_BLOCK_START_RE = re.compile(
    r"\b(?:it|test|describe)\s*(?:\.(?:only|each|concurrent|sequential|fails))*\s*\(\s*"
)
_JS_STRING_LITERAL_RE = re.compile(
    r"""(?:"((?:\\.|[^"\\])*)"|'((?:\\.|[^'\\])*)'|`((?:\\.|[^`\\])*)`)"""
)


@dataclasses.dataclass(frozen=True)
class Citation:
    line: int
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


def _is_symbol_token(token: str) -> bool:
    """Return True if a whitespace-separated token after `<file>.py` looks like a Python symbol."""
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


def _extract_web_title(segment_after_file: str) -> str | None:
    """Extract an optional Vitest test title following a web test filename on a `kept by` segment."""
    rest = segment_after_file.strip()
    if not rest:
        return None
    # Strip trailing `(+N more)` or `[...]` annotations.
    rest = re.sub(r"\s*\(\+\d+\s+more\)\s*$", "", rest)
    rest = re.sub(r"\s*\[[^\]]*\]\s*$", "", rest).strip()
    if not rest:
        return None
    # Parenthetical notes, punctuation, or prose connectors are not test titles.
    if rest[0] in ("(", "[", ",", ";", "|", ".", "`"):
        return None
    if rest.lower().startswith(("and ", "or ", "where ", "on ", "in ")):
        return None
    return rest


def _extract_citations_from_status(
    lineno: int, status_kind: str, body: str
) -> tuple[list[Citation], list[tuple[str, str]]]:
    """Extract all Python and Web test citations and syntax errors from one status line."""
    citations: list[Citation] = []
    errors: list[tuple[str, str]] = []

    # Step 1: Extract Markdown links `[label](target)` first so link labels are
    # never double-counted and broken link targets are always verified.
    def _consume_link(match: re.Match[str]) -> str:
        label = match.group(1).strip().strip("`")
        target = match.group(2).strip().strip("`")
        if re.match(r"^https?://", target):
            return " "
        file_part = target
        sym_part: str | None = None
        if "::" in target:
            file_part, sym_part = target.split("::", 1)
            if not sym_part or "" in sym_part.split("::") or len(sym_part.split("::")) > 2:
                errors.append(("malformed_symbol", f"malformed symbol in link target {target!r}"))
                return " "
        if file_part.endswith(".py"):
            if sym_part is None and _is_symbol_token(label) and not label.endswith(".py"):
                sym_part = label.replace(".", "::") if "." in label and "::" not in label else label
            citations.append(Citation(lineno, "python", file_part, symbol=sym_part))
            return " "
        if re.search(r"\.(?:test|spec)\.[tj]sx?$", file_part):
            citations.append(Citation(lineno, "web", file_part))
            return " "
        return match.group(0)

    cleaned = _MD_LINK_RE.sub(_consume_link, body)

    # Step 2: Scan Python file mentions in order.
    py_files_in_line: list[tuple[int, str]] = []
    for match in _PY_FILE_RE.finditer(cleaned):
        raw_path = match.group("path")
        if not _is_python_test_path(raw_path, status_kind):
            continue
        py_files_in_line.append((match.start(), raw_path))
        colons = match.group("colons")
        colon_sym = match.group("colon_sym")
        space_sym = match.group("space_sym")
        if colons is not None:
            sym = (colon_sym or "").rstrip(".,;)")
            parts = sym.split("::")
            if not sym or any(not p for p in parts) or len(parts) > 2:
                errors.append(("malformed_symbol", f"malformed symbol syntax in {match.group(0)!r}"))
                citations.append(Citation(lineno, "python", raw_path, symbol=None))
                continue
            citations.append(Citation(lineno, "python", raw_path, symbol=sym))
        elif space_sym and _is_symbol_token(space_sym):
            sym = space_sym.rstrip(".,;)")
            if "." in sym and "::" not in sym:
                sym = sym.replace(".", "::", 1)
            citations.append(Citation(lineno, "python", raw_path, symbol=sym))
        else:
            citations.append(Citation(lineno, "python", raw_path, symbol=None))

    # Step 3: Backticked `Class.method` / `Class::method` symbols attached to
    # the preceding Python file on the same status line (e.g. issue #958 format:
    # `` `test_attestation_source.py`, `AttestationSource.test_...` ``).
    already_cited_pairs = {(c.raw_file, c.symbol) for c in citations if c.kind == "python"}
    for match in _BACKTICK_DOT_SYM_RE.finditer(cleaned):
        cls_name, member = match.group("cls"), match.group("member")
        if member in ("py", "ts", "tsx", "js", "jsx"):
            continue
        sym = f"{cls_name}::{member}"
        preceding = [p for pos, p in py_files_in_line if pos < match.start()]
        if preceding:
            target_file = preceding[-1]
            if (target_file, sym) not in already_cited_pairs:
                citations.append(Citation(lineno, "python", target_file, symbol=sym))
                already_cited_pairs.add((target_file, sym))

    # Step 4: Scan Web Vitest/Jest test files (segment-aware on `kept by` lines
    # so optional Vitest test titles after the filename are captured accurately).
    segments = re.split(r"[;|]", cleaned) if status_kind == "kept_by" else [cleaned]
    for seg in segments:
        matches = list(_WEB_FILE_RE.finditer(seg))
        for idx, match in enumerate(matches):
            raw_path = match.group("path")
            web_title: str | None = None
            if status_kind == "kept_by" and len(matches) == 1:
                after = seg[match.end():]
                # Skip closing backtick if file itself was backticked.
                if after.startswith("`"):
                    after = after[1:]
                web_title = _extract_web_title(after)
            citations.append(Citation(lineno, "web", raw_path, web_title=web_title))

    return citations, errors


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

    def _flush() -> None:
        nonlocal current_id, current_line, current_statuses, current_citations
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

        # Track `<!-- BEGIN ... -->` / `<!-- END ... -->` verbatim blocks.
        if _BEGIN_RE.match(stripped):
            if fence_char is not None:
                continue
            if in_verbatim:
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "nested_begin_marker",
                        f"nested <!-- BEGIN --> while block from L{verbatim_start} is still open",
                    )
                )
            elif current_id is None:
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

        if _END_RE.match(stripped):
            if fence_char is not None:
                continue
            if not in_verbatim:
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "unmatched_end_marker",
                        "<!-- END --> appeared without an open <!-- BEGIN -->",
                    )
                )
            in_verbatim = False
            verbatim_start = 0
            continue

        if in_verbatim:
            continue

        # Track Markdown fenced code blocks outside verbatim regions so lines
        # inside code blocks can neither spoof status lines nor ruling headers.
        fence_match = _FENCE_RE.match(stripped)
        if fence_match:
            marker = fence_match.group(1)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
                fence_start = lineno
            elif marker[0] == fence_char and len(marker) >= fence_len and stripped[len(marker):].strip() == "":
                fence_char = None
                fence_len = 0
                fence_start = 0
            continue

        if fence_char is not None:
            continue

        # Top-level category heading (`# ...`) ends any preceding ruling.
        if raw.startswith("# "):
            _flush()
            continue

        # Ruling header: either `**...**` at column 0 or `## ` / `### ` subheading.
        bold_match = _BOLD_HEADER_RE.match(raw)
        sub_match = _SUBHEADING_RE.match(raw)
        if bold_match or sub_match:
            _flush()
            current_id = (bold_match.group(1) if bold_match else sub_match.group(1)).strip()
            current_line = lineno
            continue

        if current_id is None:
            continue

        # Status lines under the active ruling.
        status_kind: str | None = None
        status_body = ""
        if m := _STATUS_KEPT_RE.match(raw):
            status_kind, status_body = "kept_by", m.group(1).strip()
        elif m := _STATUS_OWED_RE.match(raw):
            status_kind, status_body = "owed", m.group(1).strip()
        elif m := _STATUS_REPLACED_RE.match(raw):
            status_kind, status_body = "replaced", m.group(1).strip()

        if status_kind is not None:
            current_statuses.append((lineno, status_kind, status_body))
            found_cites, parse_errs = _extract_citations_from_status(lineno, status_kind, status_body)
            current_citations.extend(found_cites)
            for code, detail in parse_errs:
                violations.append(Violation(lineno, current_id, code, detail))

    _flush()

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
) -> tuple[dict[str, list[pathlib.Path]], dict[str, list[pathlib.Path]]]:
    """Index Python and Web test files inside the explicit test roots only."""
    py_index: dict[str, list[pathlib.Path]] = {}
    for rel_dir in PYTHON_TEST_ROOTS:
        folder = repo_root / rel_dir
        if folder.is_dir():
            for path in sorted(folder.rglob("*.py")):
                if path.is_file():
                    py_index.setdefault(path.name, []).append(path)

    web_index: dict[str, list[pathlib.Path]] = {}
    for rel_dir in WEB_TEST_ROOTS:
        folder = repo_root / rel_dir
        if folder.is_dir():
            for path in sorted(folder.rglob("*")):
                if path.is_file() and re.search(r"\.(?:test|spec)\.[tj]sx?$", path.name):
                    web_index.setdefault(path.name, []).append(path)

    return py_index, web_index


def _exact_case_exists(repo_root: pathlib.Path, rel_posix: str) -> pathlib.Path | None:
    """Resolve `rel_posix` under `repo_root`, rejecting traversal and case mismatches."""
    if not rel_posix or rel_posix.startswith("/"):
        return None
    parts = pathlib.PurePosixPath(rel_posix).parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        return None

    cur = repo_root
    for seg in parts:
        if not cur.is_dir():
            return None
        entries = {entry.name: entry for entry in cur.iterdir()}
        if seg not in entries:
            return None
        cur = entries[seg]

    if not cur.is_file():
        return None
    try:
        cur.resolve().relative_to(repo_root.resolve())
    except ValueError:
        return None
    return cur


@dataclasses.dataclass(frozen=True)
class _PythonModuleInfo:
    top_funcs: frozenset[str]
    classes: dict[str, frozenset[str]]
    bases: dict[str, tuple[str, ...]]
    has_test_def: bool


def _inspect_python_file(path: pathlib.Path) -> _PythonModuleInfo:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    top_funcs: set[str] = set()
    classes: dict[str, frozenset[str]] = {}
    bases: dict[str, tuple[str, ...]] = {}
    has_test_def = False

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top_funcs.add(node.name)
            if node.name.startswith("test_"):
                has_test_def = True
        elif isinstance(node, ast.ClassDef):
            members = {
                item.name
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            if any(name.startswith("test_") for name in members):
                has_test_def = True
            classes[node.name] = frozenset(members)
            base_names = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    base_names.append(base.id)
            bases[node.name] = tuple(base_names)

    return _PythonModuleInfo(
        top_funcs=frozenset(top_funcs),
        classes=classes,
        bases=bases,
        has_test_def=has_test_def,
    )


def _class_has_member(info: _PythonModuleInfo, cls_name: str, member: str) -> bool:
    seen: set[str] = set()
    stack = [cls_name]
    while stack:
        cur = stack.pop()
        if cur in seen or cur not in info.classes:
            continue
        seen.add(cur)
        if member in info.classes[cur]:
            return True
        stack.extend(info.bases.get(cur, ()))
    return False


def _strip_js_comments(source: str) -> str:
    return _JS_COMMENT_OR_STRING_RE.sub(
        lambda m: m.group(1) if m.group(1) is not None else " ",
        source,
    )


def _strip_js_comments_and_strings(source: str) -> str:
    """Remove comments and mask string contents so string literals cannot spoof `it(...)` calls."""
    return _JS_COMMENT_OR_STRING_RE.sub(
        lambda m: (m.group(1)[0] + m.group(1)[-1]) if m.group(1) is not None else " ",
        source,
    )


def _unescape_js_literal(raw: str) -> str:
    return (
        raw.replace("\\'", "'")
        .replace('\\"', '"')
        .replace("\\`", "`")
        .replace("\\n", "\n")
        .replace("\\t", "\t")
        .replace("\\\\", "\\")
    )


def _extract_vitest_titles(cleaned_source: str) -> list[str]:
    """Extract string titles from active `it(...)`, `test(...)`, and `describe(...)` calls."""
    titles: list[str] = []
    for match in _VITEST_BLOCK_START_RE.finditer(cleaned_source):
        pos = match.end()
        parts: list[str] = []
        while pos < len(cleaned_source):
            str_match = _JS_STRING_LITERAL_RE.match(cleaned_source, pos)
            if not str_match:
                break
            literal = next(g for g in str_match.groups() if g is not None)
            parts.append(_unescape_js_literal(literal))
            pos = str_match.end()
            # Join string concatenation (`'part 1 ' + 'part 2'`).
            plus_match = re.match(r"\s*\+\s*", cleaned_source[pos:])
            if plus_match:
                pos += plus_match.end()
            else:
                break
        if parts:
            titles.append("".join(parts))
    return titles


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

    py_index, web_index = _index_test_files(repo_root)
    py_cache: dict[pathlib.Path, _PythonModuleInfo | str] = {}
    web_cache: dict[pathlib.Path, tuple[bool, list[str]]] = {}
    matched_preexisting: set[tuple[str, str]] = set()

    for ruling in rulings:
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

        status_line, status_kind, status_body = ruling.status_lines[0]
        if status_kind in ("owed", "replaced") and not status_body:
            violations.append(
                Violation(
                    status_line,
                    ruling.ruling_id,
                    "empty_status_reason",
                    f"`{status_kind}` status line must include an explicit reason",
                )
            )

        if status_kind == "kept_by" and not ruling.citations:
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
                resolved = _exact_case_exists(repo_root, cite.raw_file)
            else:
                index = py_index if cite.kind == "python" else web_index
                matches = index.get(cite.raw_file, [])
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
                if status_kind == "owed" and key in preexisting_stale:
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
                            f"{resolved.relative_to(repo_root).as_posix()} defines zero `test_*` functions or methods",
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
                        elif not _class_has_member(info, cls_name, member):
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "missing_python_method",
                                    f"method {cls_name}::{member} not found in {resolved.relative_to(repo_root).as_posix()}",
                                )
                            )
                    else:
                        if cite.symbol not in info.classes and cite.symbol not in info.top_funcs:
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
                    cleaned_js = _strip_js_comments(raw_js)
                    masked_js = _strip_js_comments_and_strings(raw_js)
                    has_active = bool(_VITEST_ACTIVE_CALL_RE.search(masked_js))
                    titles = _extract_vitest_titles(cleaned_js)
                    web_cache[resolved] = (has_active, titles)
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
                                f"Vitest title {cite.web_title!r} not found in {resolved.relative_to(repo_root).as_posix()}",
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
                "kept by: Widget.test.tsx W-1 renders the guarded panel without leaking\n\n"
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

            # Same file on a `kept by:` line MUST NOT be allowlisted.
            md_kept = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "kept by: test_gone.py\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_kept, root, preexisting=allow).violations],
                ["missing_test_file", "obsolete_preexisting_allowlist"],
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


if __name__ == "__main__":
    unittest.main()
