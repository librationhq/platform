"""Closed-positive CommonMark and citation-integrity verifier for PRODUCT_RULINGS.md.

Scope (PR-A of the #2215 split):
  1. Closed-positive CommonMark block + inline grammar:
     - Allows only exact single-line ``<!-- BEGIN ruling ... -->`` and
       ``<!-- END ruling ... -->`` markers.
     - Outside matched CommonMark inline backtick code spans (including valid
       multi-line inline code spans within a paragraph), rejects any raw ``<``
       (closing HTML block types 1-6, autolinks, inline HTML, and arbitrary
       comments), stray ``-->``, fenced code blocks (```` ``` ```` / ``~~~``),
       blockquotes (``>``), indented code blocks (4+ spaces / tabs outside tight
       list continuations), backslash escapes before ``<`` or `` ` ``, and
       Unicode control/format characters (NUL, zero-width, bidi overrides).
  2. Heading and ruling-ID integrity:
     - Parses bold headers, CommonMark §4.2 ATX headings (stripping optional
       closing ``#`` sequences), and CommonMark §4.3 Setext H1/H2 headings with
       no multi-line swallowing state.
     - Enforces unique normalized ruling IDs, balanced BEGIN/END markers and
       part sequences, non-empty bodies, and explicit accounting of every
       ``kept by:``, ``OWED:``, and ``replaced:`` status line.
  3. Strict citation extraction and tracked-file existence:
     - Preserves BOTH label and target of Markdown links, never strips chained
       ``.py/.ts/.tsx/.js/.jsx`` tokens (any case), restricts ``[...]`` and
       ``(...)`` notes on ``kept by:`` lines to the exact literal notes in
       PRODUCT_RULINGS.md plus ``(+N more)``, rejects unsafe / escaping /
       wrong-case / untracked paths, and verifies every cited file on disk.

Zero-DB, standard library only. Runner-backed active-test verification belongs
in PR-B.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
import os
import pathlib
import re
import subprocess
import tempfile
import unicodedata
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
RULINGS_PATH = REPO_ROOT / "PRODUCT_RULINGS.md"

_BEGIN_MARKER_RE = re.compile(
    r"^<!-- BEGIN ruling (?P<id>\d+(?: of \d{4}-\d{2}-\d{2})?) \| "
    r"(?P<source>[^<>|]+?)(?: \| part (?P<part>\d+) of (?P<total>\d+))? -->$"
)
_END_MARKER_RE = re.compile(r"^<!-- END ruling (?P<id>\d+(?: of \d{4}-\d{2}-\d{2})?) -->$")

# CommonMark §4.5: backtick fences forbid backticks in the info string.
_BACKTICK_FENCE_RE = re.compile(r"^ {0,3}(`{3,})[^`]*$")
_TILDE_FENCE_RE = re.compile(r"^ {0,3}(~{3,})")
_BLOCKQUOTE_RE = re.compile(r"^ {0,3}>")
_HTML_LINE_START_RE = re.compile(r"^ {0,3}<")
_LIST_ITEM_RE = re.compile(r"^( {0,3}(?:[-+*]|\d{1,9}[.)])(?:[ \t]+|$))")
_ATX_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
_SETEXT_UNDERLINE_RE = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")

_BOLD_NUMBERED_RULING_RE = re.compile(
    r"^\*\*ruling\s+(?P<num>\d+)(?:\s+of\s+\d{4}-\d{2}-\d{2}|\s*\(\d{4}-\d{2}-\d{2}\))?\*\*"
    r"(?:\s+·\s+source\s+`[^`]+`)?\s*$",
    re.IGNORECASE,
)
_BOLD_TITLED_RULING_RE = re.compile(
    r"^\*\*(?P<title>[^*]+?)\s+·\s+\d{4}-\d{2}-\d{2}\s+UTC\s+·\s+issue\s+#?\d+\*\*\s*$"
)
_HEADING_NUMBERED_RULING_RE = re.compile(
    r"^\*{0,2}(?:founder\s+)?ruling\s+(?P<num>\d+)(?:\b.*)?$",
    re.IGNORECASE,
)
_UNCLOSED_BOLD_RULING_RE = re.compile(r"^\*\*ruling\b", re.IGNORECASE)

_KEPT_BY_PREFIX_RE = re.compile(
    r"^kept by(?: \(reading; the test does not cite it\))?:[ \t]*(?P<body>.*)$"
)
_OWED_PREFIX_RE = re.compile(r"^OWED:[ \t]*(?P<body>.*)$")
_REPLACED_PREFIX_RE = re.compile(r"^replaced:[ \t]*(?P<body>.*)$")
_NONCANONICAL_STATUS_RE = re.compile(r"^[ \t]*(?:kept[ \t]+by\b|owed:|replaced:)", re.IGNORECASE)

_ALLOWED_BRACKET_NOTES = frozenset({
    "[cited in module text only]",
    "[some give the number without its date; the date is read from context]",
})
_ALLOWED_PAREN_NOTES = frozenset({
    "(module text)",
    "(the whole behaviour, by its name: the name says a text that is only HELP is held, laned, sealed and paged)",
    "(the whole behaviour, by its name: the test that cites ruling 115, which 217 keeps unchanged)",
})
_PLUS_MORE_RE = re.compile(r"^\(\+[1-9]\d* more\)$")
_FILE_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_./~\\-])([A-Za-z0-9_./~\\-]+\.(?:py|tsx|ts|jsx|js))"
    r"(?![A-Za-z0-9_]|(?:\.[A-Za-z0-9_]))",
    re.IGNORECASE,
)
_WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")
_HTTP_URL_RE = re.compile(r"^https?://", re.IGNORECASE)


@dataclass(frozen=True)
class Violation:
    code: str
    line: int
    detail: str


@dataclass(frozen=True)
class Citation:
    token: str
    resolved_relpath: str | None
    line: int


@dataclass
class RulingRecord:
    ruling_id: str
    raw_header: str
    header_line: int
    status: str | None = None
    status_line: int | None = None
    body_lines: list[str] = field(default_factory=list)
    citations: list[Citation] = field(default_factory=list)


@dataclass(frozen=True)
class VerificationResult:
    rulings: list[RulingRecord]
    violations: list[Violation]

    @property
    def kept_count(self) -> int:
        return sum(1 for r in self.rulings if r.status == "kept")

    @property
    def owed_count(self) -> int:
        return sum(1 for r in self.rulings if r.status == "owed")

    @property
    def replaced_count(self) -> int:
        return sum(1 for r in self.rulings if r.status == "replaced")


def _parse_atx_heading(line: str) -> tuple[int, str] | None:
    """Parse a CommonMark §4.2 ATX heading, stripping optional closing '#'s."""
    m = _ATX_HEADING_RE.match(line)
    if m is None:
        return None
    raw = m.group(2) if m.group(2) is not None else ""
    return len(m.group(1)), re.sub(r"(?:^|[ \t]+)#+$", "", raw.strip(" \t")).strip(" \t")


def _mask_inline_code_spans(text: str, start_line: int) -> tuple[str, list[Violation]]:
    """Mask matched CommonMark §6.1 inline code spans across a paragraph."""
    violations: list[Violation] = []
    out: list[str] = []
    line_no, i, n = start_line, 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "\n":
            out.append("\n")
            line_no += 1
            i += 1
        elif ch == "\\" and i + 1 < n:
            nxt = text[i + 1]
            if nxt == "\\":
                out.append("  ")
                i += 2
            elif nxt in ("<", "`"):
                violations.append(Violation("forbidden_backslash_escape", line_no, f"\\{nxt}"))
                out.append("  ")
                i += 2
            else:
                out.append(ch)
                i += 1
        elif ch == "`":
            j = i
            while j < n and text[j] == "`":
                j += 1
            tick_len = j - i
            k, closed = j, -1
            while k < n:
                if text[k] == "`":
                    m = k
                    while m < n and text[m] == "`":
                        m += 1
                    if m - k == tick_len:
                        closed = m
                        break
                    k = m
                else:
                    k += 1
            if closed != -1:
                for c in text[i:closed]:
                    if c == "\n":
                        out.append("\n")
                        line_no += 1
                    else:
                        out.append(" ")
                i = closed
            else:
                violations.append(Violation("unmatched_backtick", line_no, f"len={tick_len}"))
                out.append(" " * tick_len)
                i = j
        else:
            out.append(ch)
            i += 1
    return "".join(out), violations


def _scan_commonmark_grammar(lines: list[str]) -> list[Violation]:
    """Enforce closed-positive CommonMark block and inline grammar."""
    violations: list[Violation] = []
    para_lines: list[str] = []
    para_start, list_indent = 1, None

    def flush() -> None:
        nonlocal para_lines
        if not para_lines:
            return
        masked, inline_viols = _mask_inline_code_spans("\n".join(para_lines), para_start)
        violations.extend(inline_viols)
        for offset, mline in enumerate(masked.split("\n")):
            ln = para_start + offset
            if "<" in mline:
                violations.append(Violation("forbidden_raw_html", ln, "raw '<' outside code span"))
            if "-->" in mline:
                violations.append(Violation("forbidden_html_comment_close", ln, "stray '-->'"))
        para_lines = []

    for idx, line in enumerate(lines):
        ln = idx + 1
        if any(c != "\t" and unicodedata.category(c) in ("Cf", "Cc") for c in line):
            violations.append(Violation("forbidden_control_or_format_char", ln, "Cf/Cc char"))
            flush()
            list_indent = None
            continue
        stripped = line.strip(" \t")
        if stripped == "" or _BEGIN_MARKER_RE.match(line) or _END_MARKER_RE.match(line):
            flush()
            list_indent = None
            continue
        if _BACKTICK_FENCE_RE.match(line) or _TILDE_FENCE_RE.match(line):
            flush()
            list_indent = None
            violations.append(Violation("forbidden_code_fence", ln, "fenced code block"))
            continue
        if _BLOCKQUOTE_RE.match(line):
            flush()
            list_indent = None
            violations.append(Violation("forbidden_blockquote", ln, "blockquote '>'"))
            continue
        lead_ws = line[: len(line) - len(line.lstrip(" \t"))]
        if "\t" in lead_ws:
            flush()
            list_indent = None
            violations.append(Violation("forbidden_indented_code", ln, "tab indent"))
            continue
        leading_spaces = len(lead_ws)
        if leading_spaces >= 4:
            in_list_cont = list_indent is not None and 4 <= list_indent <= leading_spaces < list_indent + 4
            if not in_list_cont:
                flush()
                list_indent = None
                violations.append(Violation("forbidden_indented_code", ln, f"{leading_spaces} spaces"))
                continue
        if _HTML_LINE_START_RE.match(line):
            flush()
            list_indent = None
            violations.append(Violation("forbidden_raw_html", ln, "raw HTML at line start"))
            continue
        list_m = _LIST_ITEM_RE.match(line)
        if list_m is not None:
            flush()
            list_indent = len(list_m.group(1))
            para_start, para_lines = ln, [line]
            continue
        if list_indent is not None and leading_spaces < list_indent:
            list_indent = None
        if _parse_atx_heading(line) is not None:
            flush()
            list_indent = None
            para_start, para_lines = ln, [line]
            flush()
            continue
        if _SETEXT_UNDERLINE_RE.match(line) is not None:
            flush()
            list_indent = None
            continue
        if not para_lines:
            para_start = ln
        para_lines.append(line)

    flush()
    return violations


def _expand_markdown_links(body: str, line_no: int) -> tuple[str, list[str], list[Violation]]:
    """Expand ``[label](target)`` links without dropping label or target tokens."""
    out, targets, violations = [], [], []
    i, n = 0, len(body)
    while i < n:
        if body[i] != "[":
            out.append(body[i])
            i += 1
            continue
        close_br = body.find("]", i + 1)
        if close_br == -1:
            violations.append(Violation("unbalanced_brackets", line_no, "unclosed '['"))
            out.append(body[i:])
            break
        if close_br + 1 < n and body[close_br + 1] == "(":
            depth, j = 1, close_br + 2
            while j < n and depth > 0:
                depth += 1 if body[j] == "(" else (-1 if body[j] == ")" else 0)
                j += 1
            if depth != 0:
                violations.append(Violation("unbalanced_parens", line_no, "unclosed '(' in link"))
                out.append(body[i:])
                break
            label = body[i + 1 : close_br]
            raw_dest = body[close_br + 2 : j - 1].strip()
            dest_token = raw_dest.split()[0] if raw_dest else ""
            dest_clean = re.split(r"[#?]", dest_token, maxsplit=1)[0]
            if dest_clean == "":
                violations.append(Violation("empty_link_target", line_no, "empty link target"))
            elif _HTTP_URL_RE.match(dest_clean) is None:
                targets.append(dest_clean)
            out.append(f" {label} ; {dest_clean} ")
            i = j
            continue
        out.append(body[i : close_br + 1])
        i = close_br + 1
    return "".join(out), targets, violations


def _check_reading_notes(expanded: str, line_no: int) -> list[Violation]:
    """Validate every non-link ``[...]`` and ``(...)`` note on a kept-by line."""
    violations: list[Violation] = []
    rules = (
        ("[", "]", "unbalanced_brackets", "disallowed_bracket_note", lambda s: s in _ALLOWED_BRACKET_NOTES),
        ("(", ")", "unbalanced_parens", "disallowed_paren_note", lambda s: s in _ALLOWED_PAREN_NOTES or _PLUS_MORE_RE.match(s) is not None),
    )
    for open_ch, close_ch, err_unbal, err_note, allow_fn in rules:
        depth, start = 0, -1
        for i, ch in enumerate(expanded):
            if ch == open_ch:
                if depth == 0:
                    start = i
                depth += 1
            elif ch == close_ch:
                if depth == 0:
                    violations.append(Violation(err_unbal, line_no, f"stray {close_ch!r}"))
                else:
                    depth -= 1
                    if depth == 0 and not allow_fn(expanded[start : i + 1]):
                        violations.append(Violation(err_note, line_no, expanded[start : i + 1]))
        if depth != 0:
            violations.append(Violation(err_unbal, line_no, f"unclosed {open_ch!r}"))
    return violations


class _RepoFileIndex:
    """Case-sensitive tracked-file and symlink-safety index for a repository root."""

    def __init__(self, repo_root: pathlib.Path) -> None:
        self.repo_root = repo_root
        self.resolved_root = repo_root.resolve()
        self.git_backed = (repo_root / ".git").exists()
        self.tracked_paths: set[str] = set()
        self.by_basename: dict[str, list[str]] = {}
        if self.git_backed:
            raw = subprocess.check_output(["git", "-C", str(repo_root), "ls-files", "-z"])
            entries = [p.decode("utf-8") for p in raw.split(b"\x00") if p]
        else:
            entries = []
            for dirpath, dirnames, filenames in os.walk(repo_root, followlinks=False):
                dirnames[:] = sorted(d for d in dirnames if d != ".git")
                rel_dir = pathlib.Path(dirpath).relative_to(repo_root)
                for fname in sorted(filenames):
                    entries.append((rel_dir / fname).as_posix() if str(rel_dir) != "." else fname)
        for rel in entries:
            self.tracked_paths.add(rel)
            self.by_basename.setdefault(rel.rsplit("/", 1)[-1], []).append(rel)

    def _has_exact_case_on_disk(self, rel_posix: str) -> bool:
        cur = self.repo_root
        for part in rel_posix.split("/"):
            try:
                if part not in os.listdir(cur):
                    return False
            except OSError:
                return False
            cur = cur / part
        return True

    def _symlink_escapes_root(self, rel_posix: str) -> bool:
        cur = self.repo_root
        for part in rel_posix.split("/"):
            cur = cur / part
            if cur.is_symlink():
                try:
                    if not cur.resolve(strict=True).is_relative_to(self.resolved_root):
                        return True
                except OSError:
                    return True
        try:
            return not cur.resolve(strict=True).is_relative_to(self.resolved_root)
        except OSError:
            return True

    def resolve_citation(self, token: str, line_no: int) -> tuple[Citation, list[Violation]]:
        """Validate safety, tracked status, exact case, and on-disk existence."""
        if (
            token == ""
            or token.startswith(("/", "~"))
            or "\\" in token
            or "//" in token
            or _WINDOWS_DRIVE_RE.match(token) is not None
            or any(p in ("", ".", "..") for p in token.split("/"))
        ):
            return Citation(token, None, line_no), [Violation("unsafe_citation_path", line_no, token)]

        if "/" in token:
            if token not in self.tracked_paths:
                disk_path = self.repo_root / token
                if self.git_backed and (disk_path.exists() or disk_path.is_symlink()):
                    code = "symlink_escapes_repo" if self._symlink_escapes_root(token) else "untracked_cited_file"
                    return Citation(token, None, line_no), [Violation(code, line_no, token)]
                return Citation(token, None, line_no), [Violation("missing_cited_file", line_no, token)]
            rel = token
        else:
            matches = self.by_basename.get(token, [])
            if not matches:
                return Citation(token, None, line_no), [Violation("missing_cited_file", line_no, token)]
            if len(matches) > 1:
                return Citation(token, None, line_no), [Violation("ambiguous_cited_file", line_no, f"{token}: {matches}")]
            rel = matches[0]

        if self._symlink_escapes_root(rel):
            return Citation(token, None, line_no), [Violation("symlink_escapes_repo", line_no, rel)]
        if not self._has_exact_case_on_disk(rel) or not (self.repo_root / rel).is_file():
            return Citation(token, None, line_no), [Violation("missing_cited_file", line_no, rel)]
        return Citation(token, rel, line_no), []


def _extract_kept_by_citations(
    body: str, line_no: int, index: _RepoFileIndex
) -> tuple[list[Citation], list[Violation]]:
    """Extract and verify every file citation on a kept-by line."""
    expanded, link_targets, violations = _expand_markdown_links(body, line_no)
    violations.extend(_check_reading_notes(expanded, line_no))

    raw_tokens: list[str] = []
    seen_tokens: set[str] = set()
    for tok in [*link_targets, *(m.group(1) for m in _FILE_TOKEN_RE.finditer(expanded.replace("`", " ")))]:
        if tok not in seen_tokens:
            seen_tokens.add(tok)
            raw_tokens.append(tok)

    if not raw_tokens:
        violations.append(Violation("empty_kept_by_citations", line_no, "zero cited files"))
        return [], violations

    citations: list[Citation] = []
    for tok in raw_tokens:
        citation, c_viols = index.resolve_citation(tok, line_no)
        citations.append(citation)
        violations.extend(c_viols)
    return citations, violations


def _detect_heading_ruling_id(text: str) -> str | None:
    m = _HEADING_NUMBERED_RULING_RE.match(text)
    return f"ruling:{int(m.group('num'))}" if m is not None else None


def verify_product_rulings_text(
    text: str, repo_root: pathlib.Path = REPO_ROOT
) -> VerificationResult:
    """Verify Markdown grammar, ruling structure, and citation integrity."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    violations = _scan_commonmark_grammar(lines)
    index = _RepoFileIndex(repo_root)

    rulings: list[RulingRecord] = []
    seen_ids: dict[str, int] = {}
    current: RulingRecord | None = None
    in_begin, begin_raw_id, begin_line, begin_body_nonempty = False, "", 0, False
    part_state: dict[str, tuple[int, int]] = {}
    just_recorded_status_line: int | None = None

    def start_ruling(ruling_id: str, raw_header: str, header_line: int) -> None:
        nonlocal current, in_begin, just_recorded_status_line
        just_recorded_status_line = None
        if in_begin:
            violations.append(Violation("unclosed_begin_marker", begin_line, begin_raw_id))
            in_begin = False
        if ruling_id in seen_ids:
            violations.append(Violation("duplicate_ruling_id", header_line, f"{ruling_id} (first L{seen_ids[ruling_id]})"))
        else:
            seen_ids[ruling_id] = header_line
        current = RulingRecord(ruling_id=ruling_id, raw_header=raw_header, header_line=header_line)
        rulings.append(current)

    def record_status(kind: str, body: str, ln: int) -> None:
        nonlocal just_recorded_status_line
        just_recorded_status_line = ln
        if current is None:
            violations.append(Violation("orphan_status_line", ln, kind))
        elif current.status is not None:
            violations.append(Violation("duplicate_ruling_status", ln, f"already at L{current.status_line}"))
        else:
            current.status, current.status_line = kind, ln
        if kind == "kept":
            cits, c_viols = _extract_kept_by_citations(body, ln, index)
            violations.extend(c_viols)
            if current is not None:
                current.citations.extend(cits)
        else:
            detail_stripped = body.strip(" \t")
            if detail_stripped == "":
                violations.append(Violation("empty_status_detail", ln, kind))

    i, n = 0, len(lines)
    while i < n:
        line, ln = lines[i], i + 1

        begin_m = _BEGIN_MARKER_RE.match(line)
        if begin_m is not None:
            just_recorded_status_line = None
            if in_begin:
                violations.append(Violation("nested_begin_marker", ln, begin_raw_id))
            raw_id = begin_m.group("id")
            norm_id = f"ruling:{int(raw_id.split()[0])}"
            if current is None or current.ruling_id != norm_id:
                violations.append(Violation("marker_ruling_mismatch", ln, raw_id))
            part_s, total_s = begin_m.group("part"), begin_m.group("total")
            if part_s is not None and total_s is not None:
                part_i, total_i = int(part_s), int(total_s)
                prev_part, prev_total = part_state.get(norm_id, (0, total_i))
                if part_i != prev_part + 1 or total_i != prev_total or part_i > total_i:
                    violations.append(Violation("invalid_part_sequence", ln, f"{part_i}/{total_i}"))
                part_state[norm_id] = (part_i, total_i)
            in_begin, begin_raw_id, begin_line, begin_body_nonempty = True, raw_id, ln, False
            i += 1
            continue

        end_m = _END_MARKER_RE.match(line)
        if end_m is not None:
            just_recorded_status_line = None
            raw_id = end_m.group("id")
            if not in_begin:
                violations.append(Violation("unmatched_end_marker", ln, raw_id))
            else:
                if raw_id != begin_raw_id:
                    violations.append(Violation("mismatched_end_marker", ln, f"{raw_id} != {begin_raw_id}"))
                if not begin_body_nonempty:
                    violations.append(Violation("empty_ruling_body", ln, begin_raw_id))
                in_begin = False
            i += 1
            continue

        if in_begin:
            body_stripped = line.strip(" \t")
            if body_stripped != "":
                begin_body_nonempty = True
                if current is not None:
                    current.body_lines.append(line)
            i += 1
            continue

        stripped = line.strip(" \t")
        if stripped == "":
            just_recorded_status_line = None
            i += 1
            continue

        if just_recorded_status_line is not None and not line.startswith("changed by:"):
            violations.append(Violation("trailing_status_continuation", ln, f"after L{just_recorded_status_line}"))
            _, c_viols = _extract_kept_by_citations(line, ln, index)
            violations.extend(c_viols)
            just_recorded_status_line = None
            i += 1
            continue
        just_recorded_status_line = None

        if (
            i + 1 < n
            and _SETEXT_UNDERLINE_RE.match(lines[i + 1]) is not None
            and _parse_atx_heading(line) is None
        ):
            if _UNCLOSED_BOLD_RULING_RE.match(stripped) and "**" not in stripped[2:]:
                violations.append(Violation("unclosed_ruling_header", ln, stripped))
            rid = _detect_heading_ruling_id(stripped)
            if rid is not None:
                start_ruling(rid, stripped, ln)
            else:
                violations.append(Violation("unexpected_outer_heading", ln, stripped))
            i += 2
            continue

        atx = _parse_atx_heading(line)
        if atx is not None:
            level, heading_text = atx
            rid = _detect_heading_ruling_id(heading_text)
            if rid is not None:
                start_ruling(rid, heading_text, ln)
            elif level >= 2:
                violations.append(Violation("unexpected_outer_heading", ln, heading_text))
            i += 1
            continue

        if (bm := _BOLD_NUMBERED_RULING_RE.match(stripped)) is not None:
            start_ruling(f"ruling:{int(bm.group('num'))}", stripped, ln)
        elif (tm := _BOLD_TITLED_RULING_RE.match(stripped)) is not None:
            start_ruling("title:" + " ".join(tm.group("title").lower().split()), stripped, ln)
        elif _UNCLOSED_BOLD_RULING_RE.match(stripped) and "**" not in stripped[2:]:
            violations.append(Violation("unclosed_ruling_header", ln, stripped))
        elif (km := _KEPT_BY_PREFIX_RE.match(line)) is not None:
            record_status("kept", km.group("body"), ln)
        elif (om := _OWED_PREFIX_RE.match(line)) is not None:
            record_status("owed", om.group("body"), ln)
        elif (rm := _REPLACED_PREFIX_RE.match(line)) is not None:
            record_status("replaced", rm.group("body"), ln)
        elif _NONCANONICAL_STATUS_RE.match(line):
            violations.append(Violation("noncanonical_status_line", ln, line))
            if re.match(r"^[ \t]*kept[ \t]+by\b", line, re.IGNORECASE):
                colon = line.find(":")
                _, c_viols = _extract_kept_by_citations(line[colon + 1 :] if colon != -1 else line, ln, index)
                violations.extend(c_viols)
        elif current is not None and not line.startswith(("index class:", "REPLACED by ", "changed by:")):
            current.body_lines.append(line)
        i += 1

    if in_begin:
        violations.append(Violation("unclosed_begin_marker", begin_line, begin_raw_id))
    for norm_id, (last_part, total) in sorted(part_state.items()):
        if last_part != total:
            violations.append(Violation("incomplete_part_sequence", seen_ids.get(norm_id, 1), f"{last_part}/{total}"))
    for rec in rulings:
        if not rec.body_lines:
            violations.append(Violation("empty_ruling_body", rec.header_line, rec.ruling_id))
        if rec.status is None:
            violations.append(Violation("missing_ruling_status", rec.header_line, rec.ruling_id))
    return VerificationResult(rulings=rulings, violations=violations)


def _truth_tested_strip_sites(path: pathlib.Path) -> list[str]:
    """Mirror NoGateMayGoBackToStrip's AST rule over a Python module."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    test_nodes: list[ast.AST] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.IfExp, ast.While, ast.Assert)):
            test_nodes.append(node.test)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            test_nodes.append(node.operand)
        elif isinstance(node, ast.BoolOp):
            test_nodes.extend(node.values)
        elif isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            for gen in node.generators:
                test_nodes.extend(gen.ifs)
    return sorted({
        f"{path.name}:{call.lineno}"
        for expr in test_nodes
        for call in ast.walk(expr)
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "strip"
    })


class ProductRulingsCitationIntegrityTest(unittest.TestCase):
    """Live verification of PRODUCT_RULINGS.md and NoGateMayGoBackToStrip."""

    def test_real_product_rulings_passes_with_zero_violations(self) -> None:
        result = verify_product_rulings_text(RULINGS_PATH.read_text(encoding="utf-8"), repo_root=REPO_ROOT)
        self.assertEqual(result.violations, [], f"violations: {result.violations}")
        self.assertEqual((len(result.rulings), result.kept_count, result.owed_count, result.replaced_count), (107, 33, 73, 1))
        unique_files = {c.resolved_relpath for r in result.rulings for c in r.citations if c.resolved_relpath}
        self.assertEqual(len(unique_files), 30)

    def test_no_gate_may_go_back_to_strip_holds_across_spine(self) -> None:
        spine_root = REPO_ROOT / "packages" / "spine"
        offenders = [
            site
            for path in sorted(spine_root.rglob("*.py"))
            if not path.is_relative_to(spine_root / "tests")
            for site in _truth_tested_strip_sites(path)
        ]
        self.assertEqual(offenders, [])
        self.assertEqual(_truth_tested_strip_sites(pathlib.Path(__file__).resolve()), [])


class ProductRulingsMarkdownWitnessTest(unittest.TestCase):
    """Red-first witnesses for every Markdown, heading, and citation bypass class."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        (self.root / "packages" / "spine" / "tests").mkdir(parents=True)
        (self.root / "web" / "src" / "console").mkdir(parents=True)
        (self.root / "packages" / "spine" / "tests" / "test_alpha.py").write_text("# witness\n", encoding="utf-8")
        (self.root / "web" / "src" / "console" / "Widget.test.tsx").write_text("// witness\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _base_doc(self, extra: str = "") -> str:
        doc = (
            "# Section\n\n"
            "**ruling 14 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:27-27`\n\n"
            "<!-- BEGIN ruling 14 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:27-27 -->\n"
            "14. Fictional ruling text for witness.\n"
            "<!-- END ruling 14 of 2026-09-02 -->\n\n"
            "kept by: test_alpha.py AlphaTest::test_one\n"
        )
        return doc + ("\n" + extra if extra else "")

    def _codes(self, text: str) -> set[str]:
        return {v.code for v in verify_product_rulings_text(text, repo_root=self.root).violations}

    def test_valid_multiline_inline_backtick_span_with_style_is_accepted(self) -> None:
        doc = (
            "# Section\n\n"
            "**ruling 14 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:27-27`\n\n"
            "<!-- BEGIN ruling 14 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:27-27 -->\n"
            "14. Inline code span `first line\n"
            "second line containing <style> safely` and triple ```<style>``` span.\n"
            "<!-- END ruling 14 of 2026-09-02 -->\n\n"
            "kept by: test_alpha.py AlphaTest::test_one\n"
        )
        result = verify_product_rulings_text(doc, repo_root=self.root)
        self.assertEqual(result.violations, [])
        self.assertEqual(len(result.rulings), 1)

    def test_rejects_html_block_types_1_through_6_and_arbitrary_comments(self) -> None:
        samples = (
            "<style>\nbody { color: red; }\n</style>\n",
            "<script>alert(1)</script>\n",
            "<div\nclass='x'>\nkept by: test_missing.py\n</div>\n",
            "<?xml version='1.0'?>\n",
            "<!DOCTYPE html>\n",
            "<![CDATA[ kept by: test_missing.py ]]>\n",
            "<!-- arbitrary comment hiding kept by: test_missing.py -->\n",
            "Inline autolink <https://example.edu> or <user@example.edu>\n",
            "Inline tag <span>hidden</span>\n",
            "Stray closer -->\n",
            "Unclosed tick `start\n<style>\nbody{}\n</style>\nend`\n",
        )
        for snippet in samples:
            with self.subTest(snippet=snippet[:30]):
                self.assertTrue(self._codes(self._base_doc(snippet)) & {"forbidden_raw_html", "forbidden_html_comment_close"})

    def test_rejects_fences_blockquotes_indented_code_escapes_and_control_chars(self) -> None:
        cases = (
            ("```python\nkept by: test_missing.py\n```\n", "forbidden_code_fence"),
            ("~~~\nkept by: test_missing.py\n~~~\n", "forbidden_code_fence"),
            ("> kept by: test_missing.py\n", "forbidden_blockquote"),
            ("    kept by: test_missing.py\n", "forbidden_indented_code"),
            ("10. list item\n\n    kept by: test_missing.py\n", "forbidden_indented_code"),
            ("\tkept by: test_missing.py\n", "forbidden_indented_code"),
            ("Escaped angle \\<style>\n", "forbidden_backslash_escape"),
            ("Escaped tick \\`code\\`\n", "forbidden_backslash_escape"),
            ("Double backslash then raw angle \\\\<style>\n", "forbidden_raw_html"),
            ("Zero-width \u200b spoof\n", "forbidden_control_or_format_char"),
        )
        for snippet, expected_code in cases:
            with self.subTest(expected_code=expected_code, snippet=snippet[:24]):
                self.assertIn(expected_code, self._codes(self._base_doc(snippet)))

    def test_rejects_atx_closing_hash_duplicate_and_unclosed_bold_before_setext(self) -> None:
        atx_dupe = "## ruling 14 of 2026-09-02 ##\n\nBody text.\n\nOWED: no test found\n"
        self.assertIn("duplicate_ruling_id", self._codes(self._base_doc(atx_dupe)))

        setext_h2 = (
            "**ruling 99 of 2026-09-02\n"
            "ruling 14 of 2026-09-02\n"
            "---\nBody text.\n\n"
            "kept by: test_COMPLETELY_MISSING.py\n"
        )
        self.assertTrue({"unclosed_ruling_header", "duplicate_ruling_id", "missing_cited_file"} <= self._codes(self._base_doc(setext_h2)))

        setext_h1 = "ruling 14 of 2026-09-02\n===\nBody text.\n\nOWED: no test found\n"
        self.assertIn("duplicate_ruling_id", self._codes(self._base_doc(setext_h1)))

    def test_rejects_markdown_link_label_target_and_chained_token_smuggling(self) -> None:
        self.assertEqual(
            self._codes("# S\n\n**ruling 20 (2026-09-30)**\n\nBody.\n\nkept by: [test_COMPLETELY_MISSING.py](packages/spine/tests/test_alpha.py)\n"),
            {"missing_cited_file"},
        )
        self.assertEqual(
            self._codes("# S\n\n**ruling 21 (2026-09-30)**\n\nBody.\n\nkept by: [test_alpha.py](packages/spine/tests/test_COMPLETELY_MISSING.py)\n"),
            {"missing_cited_file"},
        )
        self.assertEqual(
            self._codes("# S\n\n**ruling 22 (2026-09-30)**\n\nBody.\n\nkept by: [test_alpha.py](packages/spine/tests/test_alpha.py)\n"),
            set(),
        )
        for missing in ("ghost.ts", "Ghost.test.tsx", "ghost.js", "ghost.jsx", "test_ghost.py", "GHOST.PY"):
            with self.subTest(missing=missing):
                doc = f"# S\n\n**ruling 30 (2026-09-30)**\n\nBody.\n\nkept by: test_alpha.py AlphaTest::test_one {missing}\n"
                self.assertIn("missing_cited_file", self._codes(doc))

    def test_rejects_smuggled_files_in_reading_notes_wrong_case_and_untracked_paths(self) -> None:
        b_doc = "# S\n\n**ruling 31 (2026-09-30)**\n\nBody.\n\nkept by: test_alpha.py [some give the number without its date; fake_missing.py]\n"
        self.assertTrue({"disallowed_bracket_note", "missing_cited_file"} <= self._codes(b_doc))

        p_doc = "# S\n\n**ruling 32 (2026-09-30)**\n\nBody.\n\nkept by: test_alpha.py (the whole behaviour, by its name: fake_missing.py)\n"
        self.assertTrue({"disallowed_paren_note", "missing_cited_file"} <= self._codes(p_doc))

        for bad_case in ("TEST_ALPHA.PY", "packages/spine/tests/TEST_ALPHA.PY"):
            with self.subTest(bad_case=bad_case):
                self.assertIn("missing_cited_file", self._codes(f"# S\n\n**ruling 33 (2026-09-30)**\n\nBody.\n\nkept by: {bad_case}\n"))

        with tempfile.TemporaryDirectory() as git_tmp:
            groot = pathlib.Path(git_tmp)
            subprocess.check_call(["git", "init", "-q", str(groot)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            tdir = groot / "packages" / "spine" / "tests"
            tdir.mkdir(parents=True)
            (tdir / "test_tracked.py").write_text("# ok\n", encoding="utf-8")
            (tdir / "test_untracked.py").write_text("# untracked\n", encoding="utf-8")
            subprocess.check_call(["git", "-C", str(groot), "add", "packages/spine/tests/test_tracked.py"])
            doc = "# S\n\n**ruling 34 (2026-09-30)**\n\nBody.\n\nkept by: packages/spine/tests/test_untracked.py\n"
            self.assertIn("untracked_cited_file", {v.code for v in verify_product_rulings_text(doc, repo_root=groot).violations})

    def test_rejects_unsafe_paths_symlinks_marker_errors_and_status_smuggling(self) -> None:
        for bad_path in ("../outside.py", "/etc/outside.py", "~/outside.py", "packages/spine/tests/../../outside.py"):
            with self.subTest(bad_path=bad_path):
                self.assertIn("unsafe_citation_path", self._codes(f"# S\n\n**ruling 40 (2026-09-30)**\n\nBody.\n\nkept by: {bad_path}\n"))

        with tempfile.TemporaryDirectory() as outside_dir:
            outside_file = pathlib.Path(outside_dir) / "escaped.py"
            outside_file.write_text("# outside\n", encoding="utf-8")
            (self.root / "packages" / "spine" / "tests" / "test_escape.py").symlink_to(outside_file)
            self.assertIn("symlink_escapes_repo", self._codes("# S\n\n**ruling 41 (2026-09-30)**\n\nBody.\n\nkept by: test_escape.py\n"))

        self.assertIn("unclosed_begin_marker", self._codes("# S\n\n**ruling 50 (2026-09-30)**\n\n<!-- BEGIN ruling 50 | x:1-1 -->\nBody.\n"))
        self.assertIn("empty_ruling_body", self._codes("# S\n\n**ruling 51 (2026-09-30)**\n\n<!-- BEGIN ruling 51 | x:1-1 -->\n  \n<!-- END ruling 51 -->\n\nOWED: none\n"))
        self.assertIn("missing_ruling_status", self._codes("# S\n\n**ruling 52 (2026-09-30)**\n\nBody without status.\n"))
        self.assertTrue({"noncanonical_status_line", "missing_cited_file"} <= self._codes("# S\n\n**ruling 53 (2026-09-30)**\n\nBody.\n\nKept By: test_COMPLETELY_MISSING.py\n"))
        self.assertTrue({"trailing_status_continuation", "missing_cited_file"} <= self._codes("# S\n\n**ruling 54 (2026-09-30)**\n\nBody.\n\nkept by: test_alpha.py\ntest_COMPLETELY_MISSING.py\n"))


if __name__ == "__main__":
    unittest.main()
