#!/usr/bin/env python3
"""road/approval_status.py: record an approver's answer as the commit status `approval` (#959; APPROVAL.md).

    approval_status.py --repo OWNER/NAME --commit <40 hex> --record FILE [--apply]

FILE is the approver's record, as posted on the pull request. It BEGINS with these seven lines, in this order (what
follows them is the approver's answers, and is not read but for a line the tool reads given again):

    APPROVAL: GRANTED            or  APPROVAL: REFUSED
    Commit approved: <40 hex>    the head commit approved; it must be --commit
    Approved by: <name>          the approving session; a parenthesis after the name may say more
    Made by: <name>              the session that made the change
    Attacked by: <name>          the reviewer whose attack the verdict is
    Orchestrated by: <name>      the session that orchestrated the change
    Integration: <words>         main's commit, the head, and the tree they give, as the approver recomputed them

GRANTED sets state success; REFUSED sets state failure. The description names the approver. The approver's name
must differ from the maker's, the attacker's and the orchestrator's: each is compared by its NAME (the words before a
first parenthesis), with letter case, compatibility forms, format characters and blanks read away; none may be
empty. A record that cannot be read as exactly this (a line missing, out of its place, given twice, empty, or a first
line of neither word) is refused: exit 2, nothing is sent. And the text `approval:` occurs ONCE in the whole record,
on its first line, after compatibility folding, removal of format characters and in any letter case: a second one,
in any form a reader sees (a list item, a heading, bold, a code span, mid-line), is refused. Approval records use a
closed-positive plain-text/inline-Markdown subset (strictly O(N), zero CommonMark block parser): Unicode format
(`Cf`, including Bidi overrides/isolates), default-ignorable, and blank-filler characters, raw HTML tags,
comments, declarations, autolinks, HTML character references, fenced code blocks (`` ``` `` / `~~~`), `$` / GFM
MathJax delimiters, Markdown images, reference links/definitions, and multiline, pipe/backtick-spanning, or
non-clean inline link delimiters, backticks on non-line-3 headers, and unclosed, multiline, or pipe-spanning backtick
code spans in the body are refused fail-closed, while balanced single-line, single-cell CommonMark 0.31.2 §6.1 code
spans are normalized in O(N) with headers isolated from body code-span state.

WHOSE status counts is road/approval_identity.toml's, read as road/attack_status.py reads its own file: when
`creator` names a login only a status that login created counts, and none on a pull request that login opened;
when it is empty, any creator's counts if `unbound_allowed = true` and NONE otherwise (also what a missing or
unreadable file means). The status that decides is the NEWEST one that counts on that very commit (road/decide.py
`approval`): a later refusal overrides an earlier approval WHEN `road` NEXT JUDGES, a refusal is answered only by
a later approval on the same commit, and a new head needs a new approval. A status a workflow's own token set never
counts. `road` judges again only when the pull request changes (opened, a push, reopened, an edit of its
description): setting a refusal does not by itself turn a green `road` red. After a refusal that follows a grant,
add a line to the description; whoever merges reads the head's newest `approval` status at the merge
(road/landing_guard.py `approval`).

It PRINTS the exact call (`gh api ...`) and does nothing more unless `--apply` is given; then it makes that one call
and prints APPLIED. Exit 0; 2 when the record, the commit or the repository name cannot be read as asked; with
`--apply`, 1 when the call fails. Standard library only; runs on Python 3.12."""
import argparse, bisect, html.entities, os, re, shlex, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attack_status  # noqa: E402  (how an identity file is read: the attack's own rule, shared)
from scan import shown  # noqa: E402  (how an author-chosen text is printed)
from tier import _ASSIGNED_AFTER_15, _IGNORABLE  # noqa: E402  (portable Unicode 15.0 + default-ignorable)

CONTEXT = "approval"
ANSWERS = {"GRANTED": "success", "REFUSED": "failure"}
LINES = ("Commit approved", "Approved by", "Made by", "Attacked by", "Orchestrated by", "Integration")
LIMIT = 140  # GitHub's longest status description

_BLANK_FILLERS = frozenset({
    "\u2800", "\u3164", "\u115f", "\u1160", "\uffa0",
    "\U00013440", "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159", "\ufffc",
})
_FORBIDDEN_BREAKS = frozenset({
    "\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\u2028", "\u2029",
})
_HEADER_RE = re.compile(
    r"^(?:" + "|".join(re.escape(k.casefold()) for k in ("APPROVAL",) + LINES) + r")\s*:"
)
_COMPACT_HEADER_RE = re.compile(
    r"^(?:" + "|".join(re.escape("".join(k.casefold().split())) for k in ("APPROVAL",) + LINES) + r"):"
)
_BODY_PREFIX_RE = re.compile(r"^(?:[ \t]|>[ \t]?|[-*+#]+[ \t]+|\d{1,9}[.)][ \t]+|\[[ xX]\][ \t]+)+")
_TASK_CHECKBOX_RE = re.compile(r"(?m)(^|[|> \t]|(?:[-*+]|\d{1,9}[.)])[ \t]+)\[[ xX]\][ \t]+")
_CM_ESCAPED_PUNCT = re.compile(r"\\(?=[!\"#$%&'()*+,\-./:;<=>?@\[\]^_`{|}~])")
_HTML_ENTITY_RE = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
_ANY_HTML_ENTITY_RE = re.compile(r"&(?:#[0-9]+|#[xX][0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]*);")
_RAW_HTML_RE = re.compile(r"<[A-Za-z/!?]")
_EMAIL_AUTOLINK_RE = re.compile(r"<[^<>\s@]+@[^<>\s@]+>")
_BLOCKQUOTE_PREFIX_RE = re.compile(r"(?m)^[ \t>]+")
_HEADER_FORBIDDEN_MD_RE = re.compile(r"\]\(|[*~\\]|__|(?:^|[^A-Za-z0-9])_|_(?:[^A-Za-z0-9]|$)")
_ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")
_INVISIBLE_MN = frozenset(
    {"\u2d7f", "\u1039", "\u17d2", "\U0001107f", "\U00011a47", "\U00011a99", "\U00011f42"}
    | {chr(cp) for cp in range(0x16F8F, 0x16F93)}
    | {chr(cp) for cp in range(0x1CF42, 0x1CF47)}
    | {chr(cp) for cp in range(0x1DA9B, 0x1DAA0)}
    | {chr(cp) for cp in range(0x1DAA1, 0x1DAB0)}
)
_BODY_ANYWHERE_HEADER_RE = re.compile(
    r"(?:^|[^a-z0-9])(?:commit\s+approved|approved\s+by|made\s+by|attacked\s+by|orchestrated\s+by|integration)\s*:"
)
_BODY_ANYWHERE_COMPACT_HEADER_RE = re.compile(
    r"(?:^|[^a-z0-9])(?:commitapproved|approvedby|madeby|attackedby|orchestratedby)\s*:"
)
_FORBIDDEN_LINK_CHARS = frozenset("<>[]\"'`\\|")
_INLINE_STRIP_TRANS = str.maketrans("", "", "*_~`[]!\\")
_MAX_LINK_PAREN_DEPTH = 32


def identity(path=None):
    """-> (creator, unbound_allowed) from road/approval_identity.toml: road/attack_status.py's reading."""
    return attack_status.identity(path or os.path.join(HERE, "approval_identity.toml"))


def _decode_one_entity(match):
    tok = match.group(0)
    if tok.startswith("&#"):
        cp = int(tok[3:-1], 16) if tok[2] in ("x", "X") else int(tok[2:-1], 10)
        # CommonMark 0.31.2 §2.5: 0, surrogates, and > 0x10FFFF map to U+FFFD; C1 0x80..0x9F stay raw Cc.
        return "\ufffd" if (cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF) else chr(cp)
    # Exact CommonMark §2.5 named-entity lookup (no HTML5 legacy semicolonless prefix matching).
    return html.entities.html5.get(tok[1:], tok)


def _decode_html_entities(text):
    if "&" not in text:
        return text
    return _HTML_ENTITY_RE.sub(_decode_one_entity, text)


def _strip_inline_link_tails(text):
    """Remove single-line inline Markdown link tails `](url)` with balanced parentheses (strictly O(N))."""
    if "](" not in text:
        return text
    out = []
    n = len(text)
    i = 0
    while i < n:
        if text[i] == "]" and i + 1 < n and text[i + 1] == "(":
            j = i + 2
            depth = 1
            ok = True
            while j < n and depth > 0:
                c = text[j]
                if c == "(":
                    depth += 1
                    if depth > _MAX_LINK_PAREN_DEPTH:
                        ok = False
                        break
                elif c == ")":
                    depth -= 1
                elif ord(c) < 0x21 or ord(c) > 0x7E or c in _FORBIDDEN_LINK_CHARS:
                    ok = False
                    break
                j += 1
            if ok and depth == 0:
                i = j
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _unwrap_code_spans(text, *, strict=False):
    """Exact CommonMark 0.31.2 §6.1 code-span unwrapper (strictly O(N), zero backtracking).

    Matches opening backtick runs (respecting odd preceding backslashes outside code spans) with the next
    maximal backtick run of identical length (backslashes inside code spans are literal), converts internal
    line endings to ASCII space, and strips one leading and one trailing ASCII space when the span begins and
    ends with ASCII space and is not composed solely of spaces. When `strict=True`, any unclosed opening
    backtick run raises ValueError fail-closed.
    """
    if "`" not in text:
        return text
    n = len(text)
    runs_by_len = {}
    i = 0
    while i < n:
        if text[i] == "`":
            j = i + 1
            while j < n and text[j] == "`":
                j += 1
            runs_by_len.setdefault(j - i, []).append((i, j))
            i = j
        else:
            i += 1
    ptrs = {k: 0 for k in runs_by_len}
    out = []
    i = 0
    bs_run = 0
    while i < n:
        ch = text[i]
        if ch == "\\":
            bs_run += 1
            out.append(ch)
            i += 1
            continue
        if ch == "`":
            j = i + 1
            while j < n and text[j] == "`":
                j += 1
            open_start = i
            if (bs_run % 2) == 1:
                out.append("`")
                open_start = i + 1
            bs_run = 0
            run_len = j - open_start
            if run_len > 0:
                candidates = runs_by_len.get(run_len)
                if candidates is not None:
                    p = ptrs[run_len]
                    m = len(candidates)
                    while p < m and candidates[p][0] < j:
                        p += 1
                    ptrs[run_len] = p
                    if p < m:
                        close_start, close_end = candidates[p]
                        ptrs[run_len] = p + 1
                        inner = text[j:close_start].replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
                        if len(inner) >= 2 and inner[0] == " " and inner[-1] == " " and any(c != " " for c in inner):
                            inner = inner[1:-1]
                        out.append(inner)
                        i = close_end
                        continue
                if strict:
                    raise ValueError("unclosed, multiline, or pipe-spanning backtick code span is not permitted")
                out.append(text[open_start:j])
            i = j
            continue
        bs_run = 0
        out.append(ch)
        i += 1
    return "".join(out)


def _unwrap_body_code_spans_strict(body_lines):
    """Enforce closed-positive single-line, single-cell CommonMark §6.1 code spans across body lines (strictly O(N))."""
    out = []
    for line in body_lines:
        if "`" not in line:
            out.append(line)
        elif "|" in line:
            out.append("|".join(_unwrap_code_spans(seg, strict=True) for seg in line.split("|")))
        else:
            out.append(_unwrap_code_spans(line, strict=True))
    return "\n".join(out)


def _unwrap_inline_markdown(text):
    """Unwrap single-line inline link tails, CommonMark §6.1 code spans, HTML entities, escapes, and inline markers (O(N))."""
    unwrapped = _strip_inline_link_tails(text)
    unwrapped = _unwrap_code_spans(unwrapped)
    unwrapped = _CM_ESCAPED_PUNCT.sub("", _decode_html_entities(unwrapped))
    return unwrapped.translate(_INLINE_STRIP_TRANS)


def _is_unassigned_portable(c):
    if unicodedata.category(c) == "Cn":
        return True
    if c.isascii():
        return False
    cp = ord(c)
    idx = bisect.bisect_right(_ASSIGNED_AFTER_15, (cp, 0x10FFFF)) - 1
    return idx >= 0 and cp <= _ASSIGNED_AFTER_15[idx][1]


def _is_invisible_mn(c):
    return c in _INVISIBLE_MN or (unicodedata.category(c) == "Mn" and unicodedata.combining(c) == 9)


def _strip_invisibles_unicode(text, *, strip_cc=False, fillers_as_space=True):
    pre = []
    for c in text:
        if _is_unassigned_portable(c):
            continue
        if strip_cc and not fillers_as_space and c.isspace() and c not in (" ", "\n"):
            continue
        pre.append(c)
    # Unicode §3.13 D146 compatibility decomposition before stripping invisibles.
    text = unicodedata.normalize("NFKD", "".join(pre))
    out = []
    for c in text:
        if c == "\n":
            out.append(c)
            continue
        if c in _BLANK_FILLERS:
            if fillers_as_space:
                out.append(" ")
            continue
        cat = unicodedata.category(c)
        if cat == "Cf" or _IGNORABLE.match(c) or _is_unassigned_portable(c) or _is_invisible_mn(c):
            continue
        if strip_cc and cat in ("Cc", "Co", "Cs"):
            if fillers_as_space and c == "\t":
                out.append(" ")
            continue
        if c.isspace():
            if strip_cc and not fillers_as_space and c != " ":
                continue
            out.append(" " if strip_cc else c)
            continue
        out.append(c)
    return "".join(out)


_ASCII_TRANS = {
    (sc, fas): str.maketrans(
        {i: _strip_invisibles_unicode(chr(i), strip_cc=sc, fillers_as_space=fas) for i in range(128)}
    )
    for sc in (False, True)
    for fas in (False, True)
}


def _strip_invisibles(text, *, strip_cc=False, fillers_as_space=True):
    if text.isascii():
        return text.translate(_ASCII_TRANS[(strip_cc, fillers_as_space)])
    return _strip_invisibles_unicode(text, strip_cc=strip_cc, fillers_as_space=fillers_as_space)


def _fold_d146(text):
    """Unicode §3.13 D146 compatibility caseless fold (NFKD -> casefold -> NFKD -> NFKC)."""
    if text.isascii():
        return text.lower()
    return unicodedata.normalize("NFKC", unicodedata.normalize("NFKD", text.casefold()))


def _strip_spans(text, spans):
    if not spans:
        return text
    out = []
    pos = 0
    for start, end in spans:
        if start > pos:
            out.append(text[pos:start])
        if end > pos:
            pos = end
    if pos < len(text):
        out.append(text[pos:])
    return "".join(out)


def _check_character_hygiene(text, *, allow_esc=False):
    if any(c in _FORBIDDEN_BREAKS for c in text):
        raise ValueError("the record contains a forbidden carriage-return or Unicode line break")
    if allow_esc and "\x1b" in text:
        checked = _ANSI_SGR_RE.sub("", text)
        if "\x1b" in checked:
            raise ValueError("line 3 contains a malformed or non-SGR escape sequence")
    else:
        checked = text
    if any(unicodedata.category(c) in ("Cc", "Co", "Cs") and c not in ("\n", "\t") for c in checked):
        raise ValueError("the record contains a forbidden control or private-use character")
    if not checked.isascii():
        for c in checked:
            if _is_unassigned_portable(c):
                raise ValueError("the record contains an unassigned or non-portable Unicode character")
            if unicodedata.category(c) == "Cf" or c in _BLANK_FILLERS or _IGNORABLE.match(c) or _is_invisible_mn(c):
                raise ValueError("the record contains a forbidden Unicode format, Bidi, or invisible character")


def _validate_and_collect_link_tails(text_lf):
    """Fail-closed zero-skipping closed-positive syntax gate (strictly O(N), zero CommonMark block parser).

    Unconditionally refuses raw HTML/autolinks, HTML character references, fenced code blocks, `$` / GFM MathJax
    delimiters, Markdown images, reference links/definitions, and every multiline, pipe/backtick-spanning,
    escaped, or non-clean `](` link tail across the entire record. Returns exact non-overlapping `](...)` spans.
    """
    if _RAW_HTML_RE.search(text_lf) or _EMAIL_AUTOLINK_RE.search(text_lf):
        raise ValueError("approval records may not contain raw HTML tags, comments, declarations, or autolinks")
    if _ANY_HTML_ENTITY_RE.search(text_lf):
        raise ValueError("approval records may not contain HTML character references")
    if "```" in text_lf or "~~~" in text_lf:
        raise ValueError("approval records may not contain fenced code blocks")
    if "$" in text_lf:
        raise ValueError("approval records may not contain `$` / GFM MathJax delimiters")
    if "![" in text_lf:
        raise ValueError("approval records may not contain Markdown images (`![`)")
    if "][" in text_lf:
        raise ValueError("approval records may not contain reference-style links (`][`)")
    if "]:" in text_lf:
        raise ValueError("approval records may not contain Markdown link reference definitions (`]:`)")

    spans = []
    line_start = 0
    for line in text_lf.split("\n"):
        n = len(line)
        bracket_stack = []
        bs_run = 0
        i = 0
        while i < n:
            ch = line[i]
            if ch == "\\":
                bs_run += 1
                i += 1
                continue
            escaped = (bs_run % 2) == 1
            bs_run = 0
            if ch in ("`", "|"):
                # A `[` inside backticks or before a table pipe can never satisfy a later `](`,
                # while every `](` anywhere in the line is still validated unconditionally.
                bracket_stack.clear()
                i += 1
                continue
            if ch == "[":
                if not escaped:
                    bracket_stack.append(i)
                i += 1
                continue
            if ch == "]":
                if i + 1 < n and line[i + 1] == "(":
                    if escaped:
                        raise ValueError("ambiguous escaped link delimiter `\\](` is not permitted")
                    if not bracket_stack:
                        raise ValueError("multiline, pipe/code-spanning, or unmatched link delimiter `](` is not permitted")
                    bracket_stack.pop()
                    j = i + 2
                    depth = 1
                    while j < n and depth > 0:
                        c2 = line[j]
                        if c2 == "(":
                            depth += 1
                            if depth > _MAX_LINK_PAREN_DEPTH:
                                raise ValueError("excessively nested parentheses in link destination")
                        elif c2 == ")":
                            depth -= 1
                        else:
                            o = ord(c2)
                            if o < 0x21 or o > 0x7E or c2 in _FORBIDDEN_LINK_CHARS:
                                raise ValueError("link destinations must be clean single-line ASCII URLs")
                        j += 1
                    if depth != 0:
                        raise ValueError("multiline or unclosed link destination `](` is not permitted")
                    spans.append((line_start + i, line_start + j))
                    i = j
                    continue
                if not escaped and bracket_stack:
                    bracket_stack.pop()
                i += 1
                continue
            i += 1
        line_start += n + 1
    return spans


def name_of(words, *, fillers_as_space=True, collapse_spaces=False):
    """The name a line gives, as it is compared: closed SGR ANSI escapes, inline Markdown and HTML entities unwrapped,
    compatibility-normalized with format/ignorable/control characters stripped before splitting on a first
    parenthesis, post-NFKD inline Markdown markers stripped so compatibility forms fold identically to ASCII, with
    letter case read away and blanks folded to one."""
    unwrapped = _unwrap_inline_markdown(_ANSI_SGR_RE.sub("", words))
    text = _strip_invisibles(unwrapped, strip_cc=True, fillers_as_space=fillers_as_space).split("(", 1)[0]
    cleaned = text.translate(_INLINE_STRIP_TRANS)
    if not any(c.isalnum() for c in unicodedata.normalize("NFKC", cleaned)):
        return ""
    folded = _fold_d146(cleaned)
    if not any(c.isalnum() for c in folded):
        return ""
    return "".join(folded.split()) if collapse_spaces else " ".join(folded.split())


def read_record(text, commit):
    """-> (answer, the approver's name as written); ValueError when the record is not exactly what the header says."""
    text_lf = text.replace("\r\n", "\n")
    if any(c in _FORBIDDEN_BREAKS for c in text_lf):
        raise ValueError("the record contains a forbidden carriage-return or Unicode line break")

    lines = text_lf.split("\n")
    for idx, line in enumerate(lines):
        # Raw ESC is accepted only on line 3 (`Approved by:`), where `shown()` escapes it cleanly.
        _check_character_hygiene(line, allow_esc=(idx == 2))
    if not lines[0].startswith("APPROVAL: "):
        raise ValueError("the first line must begin at column 0 with `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    first = lines[0].rstrip(" \t")
    if first[10:] not in ANSWERS:
        raise ValueError("the first line must be `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    got = {}
    for key, line in zip(LINES, lines[1:1 + len(LINES)]):
        if not line.startswith(key + ":"):
            raise ValueError(f"line {LINES.index(key) + 2} must begin `{key}:`")
        got[key] = line[len(key) + 1:].strip(" \t")
    if len(got) != len(LINES):
        raise ValueError(f"the record must begin with seven lines: APPROVAL, {', '.join(LINES)}")
    if got["Commit approved"] != commit:
        raise ValueError("`Commit approved:` is not the commit named by --commit")
    ansi_stripped = _ANSI_SGR_RE.sub("", text_lf)
    ansi_lines = ansi_stripped.split("\n")
    nfkc_ansi_lines = unicodedata.normalize("NFKC", ansi_stripped).split("\n")
    nfkd_ansi_lines = unicodedata.normalize("NFKD", ansi_stripped).split("\n")
    for candidate_lines in (lines, ansi_lines, nfkc_ansi_lines, nfkd_ansi_lines):
        for idx, line in enumerate(candidate_lines[:1 + len(LINES)], 1):
            if any(c in _BLANK_FILLERS for c in line):
                raise ValueError(f"header line {idx} contains a blank-filler character")
            if _ANY_HTML_ENTITY_RE.search(line):
                raise ValueError(f"header line {idx} may not contain HTML character references")
            if _HEADER_FORBIDDEN_MD_RE.search(line) or (idx != 3 and "`" in line) or line.count("`") >= 2:
                raise ValueError(f"header line {idx} may not contain Markdown links, formatting, or escapes")
        if "\n".join(candidate_lines[:1 + len(LINES)]).count("`") >= 2:
            raise ValueError("header block may not contain paired backtick code spans")
    nfkc_header = "\n".join(nfkc_ansi_lines[:1 + len(LINES)])
    if "$" in nfkc_header or _RAW_HTML_RE.search(nfkc_header) or _EMAIL_AUTOLINK_RE.search(nfkc_header):
        raise ValueError("header block may not contain compatibility-encoded HTML, autolink, or `$` delimiters")
    if len(lines) > 1 + len(LINES) and lines[1 + len(LINES)].strip(" \t") != "":
        raise ValueError("header block must be followed by a blank line or end of record")

    # Zero-skipping closed-positive syntax gate across both raw and SGR-stripped text (strictly O(N)).
    _validate_and_collect_link_tails(text_lf)
    link_tail_spans = _validate_and_collect_link_tails(ansi_stripped)

    # Four strictly O(N), zero-blinding views with headers isolated from body code spans:
    # 1. Raw folded text (catches literal APPROVAL: anywhere, including inside link URLs or code spans).
    # 2. Closed SGR ANSI-stripped text (catches ANSI-split headers/tokens on line 3).
    # 3. Single-line, single-cell CommonMark §6.1 code-span-unwrapped + backslash-unescaped + emphasis-stripped.
    # 4. Single-line clean link tails stripped + strict code-span-unwrapped + task checkboxes & inline Markdown stripped.
    hdr_end = 1 + len(LINES)
    ansi_hdr = "\n".join(ansi_lines[:hdr_end])
    ansi_body_unwrapped = _unwrap_body_code_spans_strict(ansi_lines[hdr_end:])
    code_unwrapped = f"{ansi_hdr}\n{ansi_body_unwrapped}" if len(ansi_lines) > hdr_end else ansi_hdr
    unescaped_text = re.sub(r"[*_`~]+", "", _CM_ESCAPED_PUNCT.sub("", code_unwrapped))

    link_stripped_lines = _strip_spans(ansi_stripped, link_tail_spans).split("\n")
    ls_hdr = "\n".join(link_stripped_lines[:hdr_end])
    ls_body_unwrapped = _unwrap_body_code_spans_strict(link_stripped_lines[hdr_end:])
    ls_unwrapped = f"{ls_hdr}\n{ls_body_unwrapped}" if len(link_stripped_lines) > hdr_end else ls_hdr
    inline_stripped_text = _TASK_CHECKBOX_RE.sub(
        r"\1", _strip_inline_link_tails(ls_unwrapped)
    ).translate(_INLINE_STRIP_TRANS)

    for fillers_as_space in (True, False):
        for raw_view in (text_lf, ansi_stripped, unescaped_text, inline_stripped_text):
            view = _fold_d146(_strip_invisibles(raw_view, strip_cc=True, fillers_as_space=fillers_as_space))
            unquoted = _BLOCKQUOTE_PREFIX_RE.sub("", view)
            if (
                len(re.findall(r"approval\s*:", view)) != 1
                or len(re.findall(r"approval\s*:", unquoted)) != 1
                or not view.split("\n", 1)[0].lstrip().startswith("approval:")
            ):
                raise ValueError("`APPROVAL:` occurs once in the record, on its first line, and nowhere else in any form")
            view_lines = view.split("\n")
            for hdr_line in view_lines[1:1 + len(LINES)]:
                hdr_val = hdr_line.split(":", 1)[1] if ":" in hdr_line else hdr_line
                if (
                    _BODY_ANYWHERE_HEADER_RE.search(hdr_val)
                    or _BODY_ANYWHERE_COMPACT_HEADER_RE.search(hdr_val)
                ):
                    raise ValueError(
                        "a line the tool reads is given twice (including inside another header line)"
                    )
            body_lines = view_lines[1 + len(LINES):]
            body_view = "\n".join(body_lines)
            body_unquoted = _BLOCKQUOTE_PREFIX_RE.sub("", body_view)
            if (
                _BODY_ANYWHERE_HEADER_RE.search(body_view)
                or _BODY_ANYWHERE_HEADER_RE.search(body_unquoted)
                or _BODY_ANYWHERE_COMPACT_HEADER_RE.search(body_view)
                or _BODY_ANYWHERE_COMPACT_HEADER_RE.search(body_unquoted)
            ):
                raise ValueError(
                    "a line the tool reads is given twice (including across soft-wrapped, quoted, or formatted lines)"
                )
            for body_line in body_lines:
                segments = (body_line, *body_line.split("|")) if "|" in body_line else (body_line,)
                for segment in segments:
                    cleaned = _BODY_PREFIX_RE.sub("", segment).lstrip(" \t>#")
                    normalized = " ".join(cleaned.split())
                    compact = "".join(cleaned.split())
                    if _HEADER_RE.match(normalized) or _COMPACT_HEADER_RE.match(compact):
                        raise ValueError(
                            "a line the tool reads is given twice (an `APPROVAL:` line anywhere, indented or quoted)"
                        )

    role_forms = {
        key: {
            name_of(got[key], fillers_as_space=mode, collapse_spaces=compact)
            for mode in (True, False)
            for compact in (False, True)
        }
        for key in ("Approved by", "Orchestrated by", "Attacked by", "Made by")
    }
    if not all(all(form for form in forms) for forms in role_forms.values()):
        raise ValueError("`Approved by:`, `Made by:`, `Attacked by:` and `Orchestrated by:` each name someone")
    for key in ("Approved by", "Orchestrated by", "Attacked by", "Made by"):
        visible_role = unicodedata.normalize(
            "NFKC",
            _strip_invisibles(
                _unwrap_inline_markdown(_ANSI_SGR_RE.sub("", got[key])),
                strip_cc=True,
                fillers_as_space=True,
            ).split("(", 1)[0],
        )
        if not any(c.isalnum() for c in visible_role):
            raise ValueError("`Approved by:`, `Made by:`, `Attacked by:` and `Orchestrated by:` each name someone")
    approver_forms = role_forms["Approved by"] | (
        {
            name_of(got["Approved by"].replace("\x1b", ""), fillers_as_space=mode, collapse_spaces=compact)
            for mode in (True, False)
            for compact in (False, True)
        }
        - {""}
    )
    if approver_forms & role_forms["Made by"]:
        raise ValueError("the approver is the session that made the change: nobody approves what they made")
    if approver_forms & role_forms["Orchestrated by"]:
        raise ValueError("the approver is the session that orchestrated the change: nobody approves what they orchestrated")
    if approver_forms & role_forms["Attacked by"]:
        raise ValueError("the approver is the reviewer who attacked the change: nobody approves what they attacked")
    for fillers_as_space in (True, False):
        integration_stripped = _strip_invisibles(
            _unwrap_inline_markdown(got["Integration"]), strip_cc=True, fillers_as_space=fillers_as_space
        )
        if not any(c.isalnum() for c in unicodedata.normalize("NFKC", integration_stripped)):
            raise ValueError("`Integration:` names the integration that was tested")
        integration_visible = _fold_d146(integration_stripped)
        if not any(c.isalnum() for c in integration_visible):
            raise ValueError("`Integration:` names the integration that was tested")

    raw_display = _strip_invisibles(got["Approved by"], strip_cc=False, fillers_as_space=True).split("(", 1)[0]
    visible_display = _strip_invisibles(
        _unwrap_inline_markdown(_ANSI_SGR_RE.sub("", raw_display)), strip_cc=True, fillers_as_space=True
    )
    if not any(c.isalnum() for c in visible_display):
        raise ValueError("`Approved by:` must display a non-empty name")
    display = shown(unicodedata.normalize("NFKC", raw_display).strip())
    return first[10:], display


def write_call(repo, commit, state, words):
    return ["gh", "api", "-X", "POST", f"repos/{repo}/statuses/{commit}", "-f", f"state={state}",
            "-f", f"context={CONTEXT}", "-f", f"description={words}"]


def _valid_repo(repo):
    if not re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", repo, re.ASCII):
        return False
    owner, name = repo.split("/", 1)
    return owner not in (".", "..") and name not in (".", "..")


def main(argv=None, run=None, who=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--record", required=True); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.commit, re.ASCII) or not _valid_repo(a.repo):
            raise ValueError("--commit is 40 hex digits and --repo is OWNER/NAME")
        with open(a.record, encoding="utf-8", newline="") as fh:
            answer, approver = read_record(fh.read(), a.commit)
        who = identity() if who is None else who
    except (OSError, ValueError) as e:
        print(f"approval_status.py: {e}", file=sys.stderr)
        return 2
    run = run or (lambda call: subprocess.run(call, capture_output=True, text=True))
    if who == ("", False):
        print("note: road/approval_identity.toml names no approver identity and does not allow the unbound mode: "
              "the workflow will count no status, this one included")
    words = f"{'approved' if answer == 'GRANTED' else 'refused'} by {approver}"[:LIMIT]
    call = write_call(a.repo, a.commit, ANSWERS[answer], words)
    print("write: " + shlex.join(call))
    if not a.apply:
        print("NOT APPLIED (no --apply): nothing was read and nothing was set")
        return 0
    if run(call).returncode != 0:
        print("approval_status.py: the write failed", file=sys.stderr)
        return 1
    print("APPLIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
