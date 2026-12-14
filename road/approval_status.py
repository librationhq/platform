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
in any form a reader sees (a list item, a heading, bold, a code span, mid-line), is refused.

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
import argparse, bisect, html, os, re, shlex, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attack_status  # noqa: E402  (how an identity file is read: the attack's own rule, shared)
from scan import shown  # noqa: E402  (how an author-chosen text is printed)
from tier import _ASSIGNED_AFTER_15, _IGNORABLE  # noqa: E402  (portable Unicode 15.0 + default-ignorable)

CONTEXT = "approval"
ANSWERS = {"GRANTED": "success", "REFUSED": "failure"}
LINES = ("Commit approved", "Approved by", "Made by", "Attacked by", "Orchestrated by", "Integration")
LIMIT = 140  # GitHub's longest status description


def identity(path=None):
    """-> (creator, unbound_allowed) from road/approval_identity.toml: road/attack_status.py's reading."""
    return attack_status.identity(path or os.path.join(HERE, "approval_identity.toml"))


_BLANK_FILLERS = frozenset({
    "\u2800", "\u3164", "\u115f", "\u1160", "\uffa0",
    "\U00013440", "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159", "\ufffc",
})
_HEADER_FORBIDDEN_BREAKS = frozenset({
    "\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\u2028", "\u2029",
})
_HEADER_RE = re.compile(
    r"^(?:" + "|".join(re.escape(k.casefold()) for k in ("APPROVAL",) + LINES) + r")\s*:"
)
_COMPACT_HEADER_RE = re.compile(
    r"^(?:" + "|".join(re.escape("".join(k.casefold().split())) for k in ("APPROVAL",) + LINES) + r"):"
)
_CM_ESCAPED_PUNCT = re.compile(r"\\(?=[!\"#$%&'()*+,\-./:;<=>?@\[\]^_`{|}~])")
_ASCII_PUNCT = frozenset("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")
_HTML_ENTITY_RE = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
_GFM_TAGFILTER = frozenset({
    "title", "textarea", "style", "xmp", "iframe", "noembed", "noframes", "script", "plaintext",
})
_FENCE_OPEN_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$")
_CONTAINER_PREFIX_RE = re.compile(r"^(?:[ ]{0,3}(?:>[ ]?|(?:[-*+]|\d{1,9}[.)])[ ]))*")
_LINE_COMMENT_START_RE = re.compile(r"^[ ]{0,3}<!--")


def _leading_indent_cols(line):
    cols = 0
    for ch in line:
        if ch == " ":
            cols += 1
        elif ch == "\t":
            cols += 4 - (cols % 4)
        else:
            break
    return cols


def _decode_html_entities(text):
    return _HTML_ENTITY_RE.sub(lambda m: html.unescape(m.group(0)), text)


def _norm_link_label(label):
    return " ".join(label.strip().split()).casefold()


def _match_html_tag(text, i, state, *, allow_tagfilter=False):
    """Strict CommonMark 0.31.2 §6.6 HTML tag/PI/declaration/CDATA matcher (O(N) amortized)."""
    n = len(text)
    if i >= state["last_gt"] or i + 2 >= n:
        return -1
    nxt = text[i + 1]
    if nxt == "/":
        j = i + 2
        if not (text[j].isascii() and text[j].isalpha()):
            return -1
        j += 1
        while j < n and text[j].isascii() and (text[j].isalnum() or text[j] == "-"):
            j += 1
        while j < n and text[j] in (" ", "\t", "\n"):
            j += 1
        return j + 1 if j < n and text[j] == ">" else -1
    if nxt == "?":
        if state["no_pi"]:
            return -1
        end = text.find("?>", i + 2)
        if end == -1:
            state["no_pi"] = True
            return -1
        return end + 2
    if nxt == "!":
        if text.startswith("<![CDATA[", i):
            if state["no_cdata"]:
                return -1
            end = text.find("]]>", i + 9)
            if end == -1:
                state["no_cdata"] = True
                return -1
            return end + 3
        j = i + 2
        if j < n and text[j].isascii() and text[j].isalpha():
            while j < n and text[j].isascii() and text[j].isalpha():
                j += 1
            ws = j
            while j < n and text[j] in (" ", "\t", "\n"):
                j += 1
            if j == ws:
                return -1
            end = text.find(">", j)
            return end + 1 if end != -1 else -1
        return -1
    if not (nxt.isascii() and nxt.isalpha()):
        return -1
    j = i + 2
    while j < n and text[j].isascii() and (text[j].isalnum() or text[j] == "-"):
        j += 1
    if not allow_tagfilter and text[i + 1 : j].lower() in _GFM_TAGFILTER:
        return -1
    visited_ws = []
    failed = state["failed_attr_starts"]
    while j < n:
        if j in failed:
            failed.update(visited_ws)
            return -1
        ws_start = j
        visited_ws.append(ws_start)
        while j < n and text[j] in (" ", "\t", "\n"):
            j += 1
        if j >= n:
            failed.update(visited_ws)
            return -1
        ch = text[j]
        if ch == ">":
            return j + 1
        if ch == "/":
            if j + 1 < n and text[j + 1] == ">":
                return j + 2
            failed.update(visited_ws)
            return -1
        if j == ws_start:
            failed.update(visited_ws)
            return -1
        if not (ch.isascii() and (ch.isalpha() or ch in ("_", ":"))):
            failed.update(visited_ws)
            return -1
        j += 1
        while j < n and text[j].isascii() and (text[j].isalnum() or text[j] in ("_", ".", ":", "-")):
            j += 1
        eq_ws = j
        while j < n and text[j] in (" ", "\t", "\n"):
            j += 1
        if j < n and text[j] == "=":
            j += 1
            while j < n and text[j] in (" ", "\t", "\n"):
                j += 1
            if j >= n:
                failed.update(visited_ws)
                return -1
            q = text[j]
            if q == '"':
                if state["no_dquote"]:
                    failed.update(visited_ws)
                    return -1
                end_q = text.find('"', j + 1)
                if end_q == -1:
                    state["no_dquote"] = True
                    failed.update(visited_ws)
                    return -1
                j = end_q + 1
            elif q == "'":
                if state["no_squote"]:
                    failed.update(visited_ws)
                    return -1
                end_q = text.find("'", j + 1)
                if end_q == -1:
                    state["no_squote"] = True
                    failed.update(visited_ws)
                    return -1
                j = end_q + 1
            else:
                val_start = j
                while j < n and text[j] not in (" ", "\t", "\n", '"', "'", "=", "<", ">", "`"):
                    j += 1
                if j == val_start:
                    failed.update(visited_ws)
                    return -1
        else:
            j = eq_ws
    failed.update(visited_ws)
    return -1


def _skip_cm_ws(text, j):
    """Skip spaces/tabs and at most one line ending plus spaces/tabs (CommonMark §6.3)."""
    n = len(text)
    while j < n and text[j] in (" ", "\t"):
        j += 1
    if j < n and text[j] == "\n":
        j += 1
        while j < n and text[j] in (" ", "\t"):
            j += 1
    return j


def _match_link_dest(text, j, state=None, *, forbid_specials=False):
    """Parse CommonMark link destination at `j` -> end index, or -1 if invalid."""
    n = len(text)
    if j >= n:
        return -1
    if text[j] == "<":
        if forbid_specials:
            return -1
        if state and (state.get("no_angle_gt") or j >= state.get("last_gt", n)):
            return -1
        j += 1
        while j < n:
            ch = text[j]
            if ch == "\\":
                j += 2 if j + 1 < n and text[j + 1] in _ASCII_PUNCT else 1
                continue
            if ch == ">":
                return j + 1
            if ch in ("<", "\n"):
                return -1
            j += 1
        if state is not None:
            state["no_angle_gt"] = True
        return -1
    start, depth = j, 0
    while j < n:
        ch = text[j]
        if ch == "\\":
            if forbid_specials and j + 1 < n and text[j + 1] in "<>[]":
                return -1
            j += 2 if j + 1 < n and text[j + 1] in _ASCII_PUNCT else 1
            continue
        if forbid_specials and ch in "<>[]":
            return -1
        if ord(ch) <= 0x20 or ch == "\x7f":
            break
        if ch == "(":
            depth += 1
            if depth > 32:
                return -1
        elif ch == ")":
            if depth == 0:
                break
            depth -= 1
        j += 1
    return j if (j > start and depth == 0) else -1


def _match_link_title(text, j, state=None, *, forbid_specials=False):
    """Parse CommonMark link title at `j` -> end index, or -1 if invalid."""
    n = len(text)
    if j >= n or text[j] not in ('"', "'", "("):
        return -1
    opener = text[j]
    closer = ")" if opener == "(" else opener
    flag = "no_title_" + opener
    if state and state.get(flag):
        return -1
    j += 1
    while j < n:
        ch = text[j]
        if ch == "\\":
            if forbid_specials and j + 1 < n and text[j + 1] in "<>[]":
                return -1
            j += 2 if j + 1 < n and text[j + 1] in _ASCII_PUNCT else 1
            continue
        if ch == closer:
            return j + 1
        if forbid_specials and ch in "<>[]":
            return -1
        if opener == "(" and ch == "(":
            return -1
        if ch == "\n" and j + 1 < n and text[j + 1] == "\n":
            return -1
        j += 1
    if state is not None:
        state[flag] = True
    return -1


def _match_inline_link_tail(text, i, state=None, *, forbid_specials=False):
    """Parse CommonMark §6.3 inline link tail `(...)` starting at `i` -> end index, or -1."""
    n = len(text)
    if i >= n or text[i] != "(":
        return -1
    if state and i >= state.get("last_rparen", n):
        return -1
    j = _skip_cm_ws(text, i + 1)
    if j < n and text[j] == ")":
        return j + 1
    has_dest = False
    if j < n and text[j] not in ('"', "'"):
        dest_end = _match_link_dest(text, j, state, forbid_specials=forbid_specials)
        if dest_end != -1:
            has_dest = True
            j = dest_end
    ws_before = j
    j = _skip_cm_ws(text, j)
    if j < n and text[j] == ")":
        return j + 1
    if (j > ws_before or not has_dest) and j < n and text[j] in ('"', "'", "("):
        title_end = _match_link_title(text, j, state, forbid_specials=forbid_specials)
        if title_end == -1:
            return -1
        j = _skip_cm_ws(text, title_end)
        if j < n and text[j] == ")":
            return j + 1
    return -1


def _collect_ref_defs_in_paragraph(para):
    """Collect valid CommonMark §4.7 link reference definitions; only leading ref defs are deletable spans."""
    ref_defs, def_brackets, def_spans = set(), set(), []
    n, pos, at_para_start = len(para), 0, True
    while pos < n:
        line_end = para.find("\n", pos)
        if line_end == -1:
            line_end = n
        j = pos
        spaces = 0
        while j < line_end and para[j] == " " and spaces < 3:
            j += 1
            spaces += 1
        if j < line_end and para[j] == "[":
            bracket_pos = j
            k = j + 1
            lbl_end = -1
            while k < n and (k - bracket_pos) <= 1000:
                ch = para[k]
                if ch == "\\":
                    k += 2 if k + 1 < n and para[k + 1] in _ASCII_PUNCT else 1
                    continue
                if ch == "[":
                    break
                if ch == "]":
                    lbl_end = k
                    break
                k += 1
            if lbl_end != -1 and lbl_end + 1 < n and para[lbl_end + 1] == ":":
                raw_lbl = para[bracket_pos + 1 : lbl_end]
                norm = _norm_link_label(raw_lbl)
                if norm:
                    d = _skip_cm_ws(para, lbl_end + 2)
                    dest_end = _match_link_dest(para, d)
                    if dest_end != -1:
                        after_dest = dest_end
                        while after_dest < n and para[after_dest] in (" ", "\t"):
                            after_dest += 1
                        valid_eol = after_dest == n or para[after_dest] == "\n"
                        title_ok = False
                        after_title = after_dest
                        t_ws = _skip_cm_ws(para, dest_end)
                        if t_ws > dest_end and t_ws < n and para[t_ws] in ('"', "'", "("):
                            t_end = _match_link_title(para, t_ws)
                            if t_end != -1:
                                after_title = t_end
                                while after_title < n and para[after_title] in (" ", "\t"):
                                    after_title += 1
                                if after_title == n or para[after_title] == "\n":
                                    title_ok = True
                        if title_ok or valid_eol:
                            ref_defs.add(norm)
                            def_brackets.add(bracket_pos)
                            end_pos = after_title if title_ok else after_dest
                            next_pos = end_pos + 1 if end_pos < n and para[end_pos] == "\n" else end_pos
                            if at_para_start:
                                def_spans.append((pos, next_pos))
                            pos = next_pos
                            continue
        at_para_start = False
        pos = line_end + 1
    return ref_defs, def_brackets, def_spans


def _collect_all_ref_defs(text_lf):
    """Collect CommonMark §4.7 ref defs and their global opening-'[' offsets across all paragraph blocks."""
    ref_defs, def_brackets = set(), set()
    n, pos = len(text_lf), 0
    while pos < n:
        while pos < n:
            le = text_lf.find("\n", pos)
            if le == -1:
                le = n
            if text_lf[pos:le].strip(" \t") != "":
                break
            pos = le + 1
        if pos >= n:
            break
        end = pos
        while end < n:
            le = text_lf.find("\n", end)
            if le == -1:
                le = n
            if text_lf[end:le].strip(" \t") == "":
                break
            end = le + 1 if le < n else n
        defs, brackets, _spans = _collect_ref_defs_in_paragraph(text_lf[pos:end])
        ref_defs.update(defs)
        def_brackets.update(pos + b for b in brackets)
        pos = end
    return ref_defs, def_brackets


def _strip_spans(text, spans):
    if not spans:
        return text
    out, cur = [], 0
    for s, e in spans:
        if s > cur:
            out.append(text[cur:s])
        cur = max(cur, e)
    if cur < len(text):
        out.append(text[cur:])
    return "".join(out)


_LIST_MARKER_RE = re.compile(r"^(?:[-*+]|\d{1,9}[.)])(?=$|[ \t])")
_QUOTE_PREFIX_RE = re.compile(r"^(?:[ ]{0,3}>[ ]?)+")
_QUOTE_BLANK_RE = re.compile(r"^[ \t>]*$")


def _expand_leading_ws(s, start_col=0):
    """Return (first_non_ws_idx, ws_cols) expanding leading spaces/tabs from `start_col`."""
    idx, col, n = 0, start_col, len(s)
    while idx < n:
        ch = s[idx]
        if ch == " ":
            col += 1
            idx += 1
        elif ch == "\t":
            col += 4 - (col % 4)
            idx += 1
        else:
            break
    return idx, col - start_col


def _consume_indent_cols(s, req_cols, start_col=0):
    """Consume `req_cols` columns of leading spaces/tabs from `s`, preserving leftover tab spaces."""
    idx, col, n = 0, start_col, len(s)
    target = start_col + req_cols
    while idx < n and col < target:
        ch = s[idx]
        if ch == " ":
            col += 1
            idx += 1
        elif ch == "\t":
            nxt = col + (4 - (col % 4))
            idx += 1
            if nxt > target:
                return (" " * (nxt - target)) + s[idx:], target
            col = nxt
        else:
            return None
    if col < target:
        return None
    return s[idx:], col


def _parse_container_stack(line):
    """Parse CommonMark §2.2/§5.1/§5.2 container markers on `line` -> (stack, rest_line)."""
    stack = []
    cur = line
    col = 0
    while True:
        idx, indent = _expand_leading_ws(cur, col)
        if indent > 3 or idx >= len(cur):
            break
        after_ws = cur[idx:]
        col_after_ws = col + indent
        if after_ws.startswith(">"):
            stack.append(("Q", 1))
            rem = after_ws[1:]
            col = col_after_ws + 1
            if rem.startswith(" "):
                cur = rem[1:]
                col += 1
            elif rem.startswith("\t"):
                tab_w = 4 - (col % 4)
                cur = (" " * (tab_w - 1)) + rem[1:]
                col += 1
            else:
                cur = rem
            continue
        lm = _LIST_MARKER_RE.match(after_ws)
        if lm:
            mlen = lm.end()
            rem = after_ws[mlen:]
            marker_end_col = col_after_ws + mlen
            w_idx, w_cols = _expand_leading_ws(rem, marker_end_col)
            if w_idx == len(rem):
                req = indent + mlen + 1
                stack.append(("L", req))
                cur = ""
                col = marker_end_col + 1
                break
            if w_cols >= 5:
                req = indent + mlen + 1
                stack.append(("L", req))
                consumed = _consume_indent_cols(rem, 1, marker_end_col)
                cur, col = consumed if consumed is not None else (rem, marker_end_col)
                break
            req = indent + mlen + w_cols
            stack.append(("L", req))
            cur = rem[w_idx:]
            col = marker_end_col + w_cols
            continue
        break
    return stack, cur


def _strip_active_containers(line, active_stack):
    """Match every active container in `active_stack` against `line` -> (True, rem) or None."""
    cur = line
    col = 0
    for kind, req_cols in active_stack:
        if kind == "Q":
            idx, indent = _expand_leading_ws(cur, col)
            if indent > 3 or idx >= len(cur) or not cur[idx:].startswith(">"):
                return None
            rem = cur[idx + 1 :]
            col = col + indent + 1
            if rem.startswith(" "):
                cur = rem[1:]
                col += 1
            elif rem.startswith("\t"):
                tab_w = 4 - (col % 4)
                cur = (" " * (tab_w - 1)) + rem[1:]
                col += 1
            else:
                cur = rem
        else:
            if cur.strip(" \t") == "":
                return True, ""
            consumed = _consume_indent_cols(cur, req_cols, col)
            if consumed is None:
                return None
            cur, col = consumed
    return True, cur


def _split_blocks(text_lf):
    """Split text into ('FENCE', str) and ('PARA', str) blocks, honoring CommonMark §2.2 tabs,
    §4.4 indented code, §4.5/§5.1/§5.2 container-nested fences, and §4.6/§5.1/§5.2 Type 2 comments."""
    lines = text_lf.split("\n")
    blocks, para_lines = [], []
    para_q_depth = 0
    i, n = 0, len(lines)

    def flush_para():
        if para_lines:
            blocks.append(("PARA", "\n".join(para_lines)))
            para_lines.clear()

    while i < n:
        line = lines[i]
        stack, rest_line = _parse_container_stack(line)
        q_depth = sum(1 for k, _ in stack if k == "Q")
        if line.strip(" \t") == "" or (all(k == "Q" for k, _ in stack) and rest_line.strip(" \t") == ""):
            flush_para()
            i += 1
            continue
        if para_lines and (q_depth != para_q_depth or any(k == "L" for k, _ in stack)):
            flush_para()
        if not para_lines and rest_line.strip(" \t") != "" and _leading_indent_cols(rest_line) >= 4:
            body = [rest_line]
            i += 1
            while i < n:
                matched = _strip_active_containers(lines[i], stack)
                if matched is None:
                    break
                r2 = matched[1]
                if r2.strip(" \t") != "" and _leading_indent_cols(r2) < 4:
                    break
                body.append(r2)
                i += 1
            blocks.append(("FENCE", "\n".join(body)))
            continue
        m = _FENCE_OPEN_RE.match(rest_line)
        if m:
            fence, info = m.group(1), m.group(2)
            if not (fence[0] == "`" and "`" in info):
                flush_para()
                fchar, flen = fence[0], len(fence)
                close_re = re.compile(r"^[ \t]*" + re.escape(fchar) + r"{" + str(flen) + r",}[ \t]*$")
                body = []
                i += 1
                while i < n:
                    matched = _strip_active_containers(lines[i], stack)
                    if matched is None:
                        break
                    r2 = matched[1]
                    if close_re.match(r2):
                        i += 1
                        break
                    body.append(r2)
                    i += 1
                blocks.append(("FENCE", "\n".join(body)))
                continue
        if _LINE_COMMENT_START_RE.match(rest_line):
            cstart = rest_line.find("<!--")
            if rest_line.startswith("<!-->", cstart):
                rest = rest_line[:cstart] + rest_line[cstart + 5 :]
                if rest.strip(" \t"):
                    if para_lines and q_depth != para_q_depth:
                        flush_para()
                    if not para_lines:
                        para_q_depth = q_depth
                    para_lines.append(rest)
                i += 1
                continue
            if rest_line.startswith("<!--->", cstart):
                rest = rest_line[:cstart] + rest_line[cstart + 6 :]
                if rest.strip(" \t"):
                    if para_lines and q_depth != para_q_depth:
                        flush_para()
                    if not para_lines:
                        para_q_depth = q_depth
                    para_lines.append(rest)
                i += 1
                continue
            cend = rest_line.find("-->", cstart + 4)
            if cend != -1:
                rest = rest_line[:cstart] + rest_line[cend + 3 :]
                if rest.strip(" \t"):
                    if para_lines and q_depth != para_q_depth:
                        flush_para()
                    if not para_lines:
                        para_q_depth = q_depth
                    para_lines.append(rest)
                i += 1
                continue
            flush_para()
            i += 1
            rest = ""
            while i < n:
                matched = _strip_active_containers(lines[i], stack)
                if matched is None:
                    break
                r2 = matched[1]
                cend = r2.find("-->")
                if cend != -1:
                    rest = r2[cend + 3 :]
                    i += 1
                    break
                i += 1
            if rest.strip(" \t"):
                para_q_depth = q_depth
                para_lines.append(rest)
            continue
        if para_lines and q_depth != para_q_depth:
            flush_para()
        if not para_lines:
            para_q_depth = q_depth
        stripped_q = _QUOTE_PREFIX_RE.sub("", line) if q_depth else line
        para_lines.append(stripped_q)
        i += 1
    flush_para()
    return blocks


def _render_paragraph(para, ref_defs, def_brackets):
    """Two-stage O(N) CommonMark §6 inline tokenizer + stack-based link unwrapper."""
    n = len(para)
    bt_runs = {}
    i = 0
    while i < n:
        if para[i] == "`":
            j = i + 1
            while j < n and para[j] == "`":
                j += 1
            bt_runs.setdefault(j - i, []).append(i)
            i = j
        else:
            i += 1
    state = {
        "last_gt": para.rfind(">"),
        "last_rparen": para.rfind(")"),
        "no_comment_end": False,
        "no_dquote": False,
        "no_squote": False,
        "no_pi": False,
        "no_cdata": False,
        "no_angle_gt": False,
        "failed_attr_starts": set(),
    }
    tokens = []
    inline_open_stack = []
    i = 0
    while i < n:
        ch = para[i]
        if ch == "\\" and i + 1 < n and para[i + 1] in _ASCII_PUNCT:
            tokens.append(("TEXT", para[i + 1], i, i + 2))
            i += 2
            continue
        if ch == "`":
            j = i + 1
            while j < n and para[j] == "`":
                j += 1
            k = j - i
            runs = bt_runs.get(k, ())
            pos = bisect.bisect_left(runs, j)
            if pos < len(runs):
                close_pos = runs[pos]
                tokens.append(("CODE", para[j:close_pos], i, close_pos + k))
                i = close_pos + k
            else:
                tokens.append(("TEXT", para[i:j], i, j))
                i = j
            continue
        if ch == "<":
            if para.startswith("<!--", i):
                if para.startswith("<!-->", i):
                    i += 5
                    continue
                if para.startswith("<!--->", i):
                    i += 6
                    continue
                if not state["no_comment_end"]:
                    end = para.find("-->", i + 4)
                    if end != -1:
                        i = end + 3
                        continue
                    state["no_comment_end"] = True
                tokens.append(("TEXT", "<", i, i + 1))
                i += 1
                continue
            end = _match_html_tag(para, i, state, allow_tagfilter=True)
            if end != -1:
                if i + 1 < n and para[i + 1].isascii() and para[i + 1].isalpha():
                    nj = i + 2
                    while nj < n and para[nj].isascii() and (para[nj].isalnum() or para[nj] == "-"):
                        nj += 1
                    if para[i + 1 : nj].lower() in _GFM_TAGFILTER:
                        tokens.append(("TEXT", para[i:end], i, end))
                        i = end
                        continue
                i = end
                continue
            tokens.append(("TEXT", "<", i, i + 1))
            i += 1
            continue
        if ch == "!" and i + 1 < n and para[i + 1] == "[":
            inline_open_stack.append(len(tokens))
            tokens.append(("OPEN", "![", i, i + 2))
            i += 2
            continue
        if ch == "[":
            inline_open_stack.append(len(tokens))
            tokens.append(("OPEN", "[", i, i + 1))
            i += 1
            continue
        if ch == "]":
            if inline_open_stack and i + 1 < n and para[i + 1] == "(":
                tail_end = _match_inline_link_tail(para, i + 1, state)
                if tail_end != -1:
                    o = inline_open_stack.pop()
                    tokens[o] = ("DROP", "", tokens[o][2], tokens[o][3])
                    i = tail_end
                    continue
            if inline_open_stack:
                inline_open_stack.pop()
            tokens.append(("CLOSE", "]", i, i + 1))
            i += 1
            continue
        if ch == "&":
            m = _HTML_ENTITY_RE.match(para, i)
            if m:
                tokens.append(("TEXT", html.unescape(m.group(0)), i, m.end()))
                i = m.end()
                continue
        tokens.append(("TEXT", ch, i, i + 1))
        i += 1

    kept = [tok[0] != "DROP" for tok in tokens]
    open_stack = []
    idx = 0
    while idx < len(tokens):
        kind, _val, _start, end = tokens[idx]
        if kind == "OPEN":
            open_stack.append(idx)
            idx += 1
            continue
        if kind == "CLOSE" and open_stack:
            o = open_stack.pop()
            if not ref_defs:
                idx += 1
                continue
            lbl_len = tokens[idx][2] - tokens[o][3]
            after = end
            tail_end = -1
            if lbl_len <= 1000 and after + 1 < n and para[after : after + 2] == "[]":
                if _norm_link_label(para[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                    tail_end = after + 2
            elif after < n and para[after] == "[":
                k = after + 1
                ref_close = -1
                while k < n and (k - after) <= 1000:
                    c2 = para[k]
                    if c2 == "\\":
                        k += 2 if k + 1 < n and para[k + 1] in _ASCII_PUNCT else 1
                        continue
                    if c2 == "[":
                        break
                    if c2 == "]":
                        ref_close = k
                        break
                    k += 1
                if ref_close != -1 and _norm_link_label(para[after + 1 : ref_close]) in ref_defs:
                    tail_end = ref_close + 1
            if tail_end != -1:
                kept[o] = False
                while idx < len(tokens) and tokens[idx][2] < tail_end:
                    kept[idx] = False
                    idx += 1
                continue
            if lbl_len <= 1000 and tokens[o][2] not in def_brackets and _norm_link_label(para[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                kept[o] = False
                kept[idx] = False
        idx += 1

    out = []
    for tok, is_kept in zip(tokens, kept):
        if is_kept:
            out.append(tok[1])
    return re.sub(r"[*_~]+", "", "".join(out))


def _render_non_blinding(text_lf):
    """Strictly non-blinding view: never deletes blocks, or any HTML tag/comment/PI/CDATA/link tail
    whose interior contains `<`, `>`, `[`, `]`, or `approval` (O(N log N) worst-case)."""
    ref_defs, def_brackets = _collect_all_ref_defs(text_lf)
    n = len(text_lf)
    specials = [idx for idx, c in enumerate(text_lf) if c in "<>[]"]

    def _find_all(needle):
        out, pos = [], 0
        while True:
            hit = text_lf.find(needle, pos)
            if hit == -1:
                return out
            out.append(hit)
            pos = hit + 1

    comment_ends = _find_all("-->")
    pi_ends = _find_all("?>")
    cdata_ends = _find_all("]]>")
    opener_positions = sorted(_find_all("<!--") + _find_all("<?") + _find_all("<![CDATA["))
    blank_positions = _find_all("\n\n")

    def _safe_strip_interior(start, end):
        sp = bisect.bisect_left(specials, start)
        if sp < len(specials) and specials[sp] < end:
            return False
        inner = text_lf[start:end]
        inner_cf = _fold_d146(
            _strip_invisibles(
                re.sub(r"[*_`~\\]+", "", _decode_html_entities(inner)),
                strip_cc=True,
                fillers_as_space=False,
            )
        )
        return "approval" not in inner_cf

    def _safe_comment_interior(start, end):
        op = bisect.bisect_left(opener_positions, start)
        if op < len(opener_positions) and opener_positions[op] < end:
            return False
        bp = bisect.bisect_left(blank_positions, start)
        if bp < len(blank_positions) and blank_positions[bp] < end:
            return False
        inner = text_lf[start:end]
        inner_cf = _fold_d146(
            _strip_invisibles(
                re.sub(r"[*_`~\\]+", "", _decode_html_entities(inner)),
                strip_cc=True,
                fillers_as_space=False,
            )
        )
        return "approval" not in inner_cf

    state = {
        "last_gt": text_lf.rfind(">"),
        "last_rparen": text_lf.rfind(")"),
        "no_dquote": False,
        "no_squote": False,
        "no_pi": True,
        "no_cdata": True,
        "no_angle_gt": False,
        "failed_attr_starts": set(),
    }
    tokens = []
    inline_open_stack = []
    i = 0
    while i < n:
        ch = text_lf[i]
        if ch == "\\" and i + 1 < n and text_lf[i + 1] in _ASCII_PUNCT:
            tokens.append(("TEXT", text_lf[i + 1], i, i + 2))
            i += 2
            continue
        if ch == "<":
            if text_lf.startswith("<!--", i):
                if text_lf.startswith("<!-->", i):
                    i += 5
                    continue
                if text_lf.startswith("<!--->", i):
                    i += 6
                    continue
                p = bisect.bisect_left(comment_ends, i + 4)
                if p < len(comment_ends) and _safe_comment_interior(i + 4, comment_ends[p]):
                    i = comment_ends[p] + 3
                    continue
                tokens.append(("TEXT", "<!--", i, i + 4))
                i += 4
                continue
            if text_lf.startswith("<?", i):
                p = bisect.bisect_left(pi_ends, i + 2)
                if p < len(pi_ends) and _safe_comment_interior(i + 2, pi_ends[p]):
                    i = pi_ends[p] + 2
                    continue
                tokens.append(("TEXT", "<?", i, i + 2))
                i += 2
                continue
            if text_lf.startswith("<![CDATA[", i):
                p = bisect.bisect_left(cdata_ends, i + 9)
                if p < len(cdata_ends) and _safe_comment_interior(i + 9, cdata_ends[p]):
                    i = cdata_ends[p] + 3
                    continue
                tokens.append(("TEXT", "<![CDATA[", i, i + 9))
                i += 9
                continue
            if i + 2 < n and text_lf[i + 1] not in ("!", "?"):
                end = _match_html_tag(text_lf, i, state)
                if end != -1 and _safe_strip_interior(i + 1, end - 1):
                    i = end
                    continue
            tokens.append(("TEXT", "<", i, i + 1))
            i += 1
            continue
        if ch == "!" and i + 1 < n and text_lf[i + 1] == "[":
            inline_open_stack.append(len(tokens))
            tokens.append(("OPEN", "![", i, i + 2))
            i += 2
            continue
        if ch == "[":
            inline_open_stack.append(len(tokens))
            tokens.append(("OPEN", "[", i, i + 1))
            i += 1
            continue
        if ch == "]":
            if inline_open_stack and i + 1 < n and text_lf[i + 1] == "(":
                tail_end = _match_inline_link_tail(text_lf, i + 1, state, forbid_specials=True)
                if tail_end != -1:
                    o = inline_open_stack.pop()
                    tokens[o] = ("DROP", "", tokens[o][2], tokens[o][3])
                    tail = text_lf[i + 1 : tail_end]
                    tail_cf = _fold_d146(
                        _strip_invisibles(_decode_html_entities(tail), strip_cc=True, fillers_as_space=False)
                    )
                    if "approval" not in tail_cf:
                        i = tail_end
                        continue
                    i += 1
                    continue
            if inline_open_stack:
                inline_open_stack.pop()
            tokens.append(("CLOSE", "]", i, i + 1))
            i += 1
            continue
        if ch == "&":
            m = _HTML_ENTITY_RE.match(text_lf, i)
            if m:
                tokens.append(("TEXT", html.unescape(m.group(0)), i, m.end()))
                i = m.end()
                continue
        tokens.append(("TEXT", ch, i, i + 1))
        i += 1

    kept = [tok[0] != "DROP" for tok in tokens]
    open_stack = []
    idx = 0
    while idx < len(tokens):
        kind, _val, _start, end = tokens[idx]
        if kind == "OPEN":
            open_stack.append(idx)
            idx += 1
            continue
        if kind == "CLOSE" and open_stack:
            o = open_stack.pop()
            if not ref_defs:
                idx += 1
                continue
            lbl_len = tokens[idx][2] - tokens[o][3]
            after = end
            tail_end = -1
            if lbl_len <= 1000 and after + 1 < n and text_lf[after : after + 2] == "[]":
                if _norm_link_label(text_lf[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                    tail_end = after + 2
            elif after < n and text_lf[after] == "[":
                k = after + 1
                ref_close = -1
                while k < n and (k - after) <= 1000:
                    c2 = text_lf[k]
                    if c2 == "\\":
                        k += 2 if k + 1 < n and text_lf[k + 1] in _ASCII_PUNCT else 1
                        continue
                    if c2 == "[":
                        break
                    if c2 == "]":
                        ref_close = k
                        break
                    k += 1
                if ref_close != -1 and _norm_link_label(text_lf[after + 1 : ref_close]) in ref_defs:
                    tail_end = ref_close + 1
            if tail_end != -1:
                kept[o] = False
                while idx < len(tokens) and tokens[idx][2] < tail_end:
                    kept[idx] = False
                    idx += 1
                continue
            if lbl_len <= 1000 and tokens[o][2] not in def_brackets and _norm_link_label(text_lf[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                kept[o] = False
                kept[idx] = False
        idx += 1

    out = []
    for tok, is_kept in zip(tokens, kept):
        if is_kept:
            out.append(tok[1])
    return re.sub(r"[*_`~]+", "", "".join(out))


def _render_single_line_stripped(text_lf):
    """Strictly line-by-line O(N) unconditional inline-splitter stripper: cannot blind across lines,
    and unconditionally strips single-line HTML tags, comments, PIs, CDATA, and inline/ref links."""
    ref_defs, def_brackets = _collect_all_ref_defs(text_lf)
    rendered_lines = []
    line_offset = 0
    for line in text_lf.split("\n"):
        n = len(line)
        state = {
            "last_gt": line.rfind(">"),
            "last_rparen": line.rfind(")"),
            "no_comment_end": False,
            "no_dquote": False,
            "no_squote": False,
            "no_pi": False,
            "no_cdata": False,
            "no_angle_gt": False,
            "failed_attr_starts": set(),
        }
        tokens = []
        inline_open_stack = []
        i = 0
        while i < n:
            ch = line[i]
            if ch == "\\" and i + 1 < n and line[i + 1] in _ASCII_PUNCT:
                tokens.append(("TEXT", line[i + 1], i, i + 2))
                i += 2
                continue
            if ch == "<":
                if line.startswith("<!--", i):
                    if line.startswith("<!-->", i):
                        i += 5
                        continue
                    if line.startswith("<!--->", i):
                        i += 6
                        continue
                    if not state["no_comment_end"]:
                        end = line.find("-->", i + 4)
                        if end != -1:
                            i = end + 3
                            continue
                        state["no_comment_end"] = True
                    tokens.append(("TEXT", "<", i, i + 1))
                    i += 1
                    continue
                end = _match_html_tag(line, i, state, allow_tagfilter=True)
                if end != -1:
                    if i + 1 < n and line[i + 1].isascii() and line[i + 1].isalpha():
                        nj = i + 2
                        while nj < n and line[nj].isascii() and (line[nj].isalnum() or line[nj] == "-"):
                            nj += 1
                        if line[i + 1 : nj].lower() in _GFM_TAGFILTER:
                            tokens.append(("TEXT", line[i:end], i, end))
                            i = end
                            continue
                    i = end
                    continue
                tokens.append(("TEXT", "<", i, i + 1))
                i += 1
                continue
            if ch == "!" and i + 1 < n and line[i + 1] == "[":
                inline_open_stack.append(len(tokens))
                tokens.append(("OPEN", "![", i, i + 2))
                i += 2
                continue
            if ch == "[":
                inline_open_stack.append(len(tokens))
                tokens.append(("OPEN", "[", i, i + 1))
                i += 1
                continue
            if ch == "]":
                if inline_open_stack and i + 1 < n and line[i + 1] == "(":
                    tail_end = _match_inline_link_tail(line, i + 1, state)
                    if tail_end != -1:
                        o = inline_open_stack.pop()
                        tokens[o] = ("DROP", "", tokens[o][2], tokens[o][3])
                        i = tail_end
                        continue
                if inline_open_stack:
                    inline_open_stack.pop()
                tokens.append(("CLOSE", "]", i, i + 1))
                i += 1
                continue
            if ch == "&":
                m = _HTML_ENTITY_RE.match(line, i)
                if m:
                    tokens.append(("TEXT", html.unescape(m.group(0)), i, m.end()))
                    i = m.end()
                    continue
            tokens.append(("TEXT", ch, i, i + 1))
            i += 1

        kept = [tok[0] != "DROP" for tok in tokens]
        open_stack = []
        idx = 0
        while idx < len(tokens):
            kind, _val, _start, end = tokens[idx]
            if kind == "OPEN":
                open_stack.append(idx)
                idx += 1
                continue
            if kind == "CLOSE" and open_stack:
                o = open_stack.pop()
                if not ref_defs:
                    idx += 1
                    continue
                lbl_len = tokens[idx][2] - tokens[o][3]
                after = end
                tail_end = -1
                if lbl_len <= 1000 and after + 1 < n and line[after : after + 2] == "[]":
                    if _norm_link_label(line[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                        tail_end = after + 2
                elif after < n and line[after] == "[":
                    k = after + 1
                    ref_close = -1
                    while k < n and (k - after) <= 1000:
                        c2 = line[k]
                        if c2 == "\\":
                            k += 2 if k + 1 < n and line[k + 1] in _ASCII_PUNCT else 1
                            continue
                        if c2 == "[":
                            break
                        if c2 == "]":
                            ref_close = k
                            break
                        k += 1
                    if ref_close != -1 and _norm_link_label(line[after + 1 : ref_close]) in ref_defs:
                        tail_end = ref_close + 1
                if tail_end != -1:
                    kept[o] = False
                    while idx < len(tokens) and tokens[idx][2] < tail_end:
                        kept[idx] = False
                        idx += 1
                    continue
                if lbl_len <= 1000 and (line_offset + tokens[o][2]) not in def_brackets and _norm_link_label(line[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                    kept[o] = False
                    kept[idx] = False
            idx += 1

        out = [tok[1] for tok, is_kept in zip(tokens, kept) if is_kept]
        rendered_lines.append(re.sub(r"[*_`~]+", "", "".join(out)))
        line_offset += n + 1
    return "\n".join(rendered_lines)


def _render_links_and_tags_unwrapped(text_lf):
    """Blank/quote-blank chunked O(N) unwrapper for all inline/ref links and HTML open/close tags:
    never deletes fences, comments, PIs, or CDATA, so block/comment blinders cannot hide 2-line splitters."""
    chunks = []
    cur_lines = []
    for line in text_lf.split("\n"):
        if _QUOTE_BLANK_RE.match(line):
            if cur_lines:
                chunks.append("\n".join(cur_lines))
                cur_lines.clear()
        else:
            cur_lines.append(_QUOTE_PREFIX_RE.sub("", line))
    if cur_lines:
        chunks.append("\n".join(cur_lines))

    ref_defs = set()
    chunk_def_brackets = {}
    for ci, chunk in enumerate(chunks):
        defs, brackets, _spans = _collect_ref_defs_in_paragraph(chunk)
        ref_defs.update(defs)
        chunk_def_brackets[ci] = brackets

    rendered_chunks = []
    for ci, chunk in enumerate(chunks):
        n = len(chunk)
        def_brackets = chunk_def_brackets[ci]
        state = {
            "last_gt": chunk.rfind(">"),
            "last_rparen": chunk.rfind(")"),
            "no_dquote": False,
            "no_squote": False,
            "no_pi": True,
            "no_cdata": True,
            "no_angle_gt": False,
            "failed_attr_starts": set(),
        }
        tokens = []
        inline_open_stack = []
        i = 0
        while i < n:
            ch = chunk[i]
            if ch == "\\" and i + 1 < n and chunk[i + 1] in _ASCII_PUNCT:
                tokens.append(("TEXT", chunk[i + 1], i, i + 2))
                i += 2
                continue
            if ch == "<" and i + 2 < n and chunk[i + 1] not in ("!", "?"):
                end = _match_html_tag(chunk, i, state, allow_tagfilter=True)
                if end != -1:
                    if chunk[i + 1].isascii() and chunk[i + 1].isalpha():
                        nj = i + 2
                        while nj < n and chunk[nj].isascii() and (chunk[nj].isalnum() or chunk[nj] == "-"):
                            nj += 1
                        if chunk[i + 1 : nj].lower() in _GFM_TAGFILTER:
                            tokens.append(("TEXT", chunk[i:end], i, end))
                            i = end
                            continue
                    i = end
                    continue
                tokens.append(("TEXT", "<", i, i + 1))
                i += 1
                continue
            if ch == "!" and i + 1 < n and chunk[i + 1] == "[":
                inline_open_stack.append(len(tokens))
                tokens.append(("OPEN", "![", i, i + 2))
                i += 2
                continue
            if ch == "[":
                inline_open_stack.append(len(tokens))
                tokens.append(("OPEN", "[", i, i + 1))
                i += 1
                continue
            if ch == "]":
                if inline_open_stack and i + 1 < n and chunk[i + 1] == "(":
                    tail_end = _match_inline_link_tail(chunk, i + 1, state)
                    if tail_end != -1:
                        o = inline_open_stack.pop()
                        tokens[o] = ("DROP", "", tokens[o][2], tokens[o][3])
                        i = tail_end
                        continue
                if inline_open_stack:
                    inline_open_stack.pop()
                tokens.append(("CLOSE", "]", i, i + 1))
                i += 1
                continue
            if ch == "&":
                m = _HTML_ENTITY_RE.match(chunk, i)
                if m:
                    tokens.append(("TEXT", html.unescape(m.group(0)), i, m.end()))
                    i = m.end()
                    continue
            tokens.append(("TEXT", ch, i, i + 1))
            i += 1

        kept = [tok[0] != "DROP" for tok in tokens]
        open_stack = []
        idx = 0
        while idx < len(tokens):
            kind, _val, _start, end = tokens[idx]
            if kind == "OPEN":
                open_stack.append(idx)
                idx += 1
                continue
            if kind == "CLOSE" and open_stack:
                o = open_stack.pop()
                if not ref_defs:
                    idx += 1
                    continue
                lbl_len = tokens[idx][2] - tokens[o][3]
                after = end
                tail_end = -1
                if lbl_len <= 1000 and after + 1 < n and chunk[after : after + 2] == "[]":
                    if _norm_link_label(chunk[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                        tail_end = after + 2
                elif after < n and chunk[after] == "[":
                    k = after + 1
                    ref_close = -1
                    while k < n and (k - after) <= 1000:
                        c2 = chunk[k]
                        if c2 == "\\":
                            k += 2 if k + 1 < n and chunk[k + 1] in _ASCII_PUNCT else 1
                            continue
                        if c2 == "[":
                            break
                        if c2 == "]":
                            ref_close = k
                            break
                        k += 1
                    if ref_close != -1 and _norm_link_label(chunk[after + 1 : ref_close]) in ref_defs:
                        tail_end = ref_close + 1
                if tail_end != -1:
                    kept[o] = False
                    while idx < len(tokens) and tokens[idx][2] < tail_end:
                        kept[idx] = False
                        idx += 1
                    continue
                if lbl_len <= 1000 and tokens[o][2] not in def_brackets and _norm_link_label(chunk[tokens[o][3] : tokens[idx][2]]) in ref_defs:
                    kept[o] = False
                    kept[idx] = False
            idx += 1

        out = [tok[1] for tok, is_kept in zip(tokens, kept) if is_kept]
        rendered_chunks.append(re.sub(r"[*_`~]+", "", "".join(out)))
    return "\n\n".join(rendered_chunks)


def _render_commonmark_visible(text_lf):
    """Render visible text of CommonMark blocks/inlines without blinding or quadratic blowup."""
    blocks = _split_blocks(text_lf)
    ref_defs = set()
    para_stripped = {}
    for bi, (bkind, btext) in enumerate(blocks):
        if bkind == "PARA":
            defs, _brackets, spans = _collect_ref_defs_in_paragraph(btext)
            ref_defs.update(defs)
            para_stripped[bi] = _strip_spans(btext, spans)
    rendered_blocks = []
    for bi, (bkind, btext) in enumerate(blocks):
        if bkind == "FENCE":
            rendered_blocks.append(btext)
        else:
            rendered_blocks.append(_render_paragraph(para_stripped[bi], ref_defs, set()))
    return "\n\n".join(rendered_blocks)


def _is_unassigned_portable(c):
    if unicodedata.category(c) == "Cn":
        return True
    if c.isascii():
        return False
    cp = ord(c)
    idx = bisect.bisect_right(_ASSIGNED_AFTER_15, (cp, 0x10FFFF)) - 1
    return idx >= 0 and cp <= _ASSIGNED_AFTER_15[idx][1]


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
        if cat == "Cf" or _IGNORABLE.match(c) or _is_unassigned_portable(c):
            continue
        if strip_cc and cat in ("Cc", "Co", "Cs"):
            if fillers_as_space and c.isspace():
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
    (sc, fas): str.maketrans({i: _strip_invisibles_unicode(chr(i), strip_cc=sc, fillers_as_space=fas) for i in range(128)})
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


def name_of(words, *, fillers_as_space=True, collapse_spaces=False):
    """The name a line gives, as it is compared: compatibility-normalized with format/ignorable/control characters
    stripped before splitting on a first parenthesis, with letter case read away and blanks folded to one."""
    text = _strip_invisibles(words, strip_cc=True, fillers_as_space=fillers_as_space).split("(", 1)[0]
    folded = _fold_d146(text)
    return "".join(folded.split()) if collapse_spaces else " ".join(folded.split())


def read_record(text, commit):
    """-> (answer, the approver's name as written); ValueError when the record is not exactly what the header says."""
    text_lf = text.replace("\r\n", "\n")
    lines = text_lf.split("\n")
    if any(c in _HEADER_FORBIDDEN_BREAKS for c in lines[0]):
        raise ValueError("the first line must be `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    first = lines[0].strip()
    if not first.startswith("APPROVAL: ") or first[10:] not in ANSWERS:
        raise ValueError("the first line must be `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    got = {}
    for key, line in zip(LINES, lines[1:1 + len(LINES)]):
        if not line.startswith(key + ":"):
            raise ValueError(f"line {LINES.index(key) + 2} must begin `{key}:`")
        got[key] = line[len(key) + 1:].strip()
    if len(got) != len(LINES):
        raise ValueError(f"the record must begin with seven lines: APPROVAL, {', '.join(LINES)}")
    raw_body_lines = lines[1 + len(LINES):]
    candidates = list(raw_body_lines)
    candidates.extend("\n".join(raw_body_lines).splitlines())
    for line in lines[:1 + len(LINES)]:
        candidates.extend(line.splitlines()[1:])
    for fillers_as_space in (True, False):
        for line in candidates:
            cleaned = _fold_d146(
                _strip_invisibles(line, strip_cc=True, fillers_as_space=fillers_as_space).lstrip(" \t>")
            )
            normalized = " ".join(cleaned.split())
            compact = "".join(cleaned.split())
            if _HEADER_RE.match(normalized) or _COMPACT_HEADER_RE.match(compact):
                raise ValueError(
                    "a line the tool reads is given twice (an `APPROVAL:` line anywhere, indented or quoted)"
                )
    if not text_lf.isascii() and any(_is_unassigned_portable(c) for c in text_lf):
        raise ValueError("the record contains an unassigned or non-portable Unicode character")
    if any(c in _HEADER_FORBIDDEN_BREAKS for c in lines[1]) or got["Commit approved"] != commit:
        raise ValueError("`Commit approved:` is not the commit named by --commit")
    unescaped_text = re.sub(r"[*_`~]+", "", _CM_ESCAPED_PUNCT.sub("", _decode_html_entities(text_lf)))
    rendered_text = _render_commonmark_visible(text_lf)
    non_blinding_text = _render_non_blinding(text_lf)
    links_tags_text = _render_links_and_tags_unwrapped(text_lf)
    single_line_text = _render_single_line_stripped(text_lf)
    for fillers_as_space in (True, False):
        folded = _fold_d146(_strip_invisibles(text_lf, strip_cc=True, fillers_as_space=fillers_as_space))
        unescaped_folded = _fold_d146(_strip_invisibles(unescaped_text, strip_cc=True, fillers_as_space=fillers_as_space))
        rendered_folded = _fold_d146(_strip_invisibles(rendered_text, strip_cc=True, fillers_as_space=fillers_as_space))
        non_blinding_folded = _fold_d146(
            _strip_invisibles(non_blinding_text, strip_cc=True, fillers_as_space=fillers_as_space)
        )
        links_tags_folded = _fold_d146(
            _strip_invisibles(links_tags_text, strip_cc=True, fillers_as_space=fillers_as_space)
        )
        single_line_folded = _fold_d146(
            _strip_invisibles(single_line_text, strip_cc=True, fillers_as_space=fillers_as_space)
        )
        for view in (folded, unescaped_folded, rendered_folded, non_blinding_folded, links_tags_folded, single_line_folded):
            if len(re.findall(r"approval\s*:", view)) != 1 or not re.match(r"approval:", view.split("\n", 1)[0].lstrip()):
                raise ValueError("`APPROVAL:` occurs once in the record, on its first line, and nowhere else in any form")
    role_forms = {
        key: {
            name_of(got[key], fillers_as_space=mode, collapse_spaces=compact)
            for mode in (True, False)
            for compact in (False, True)
        }
        for key in ("Approved by", "Orchestrated by", "Attacked by", "Made by")
    }
    if not all(any(c.isalnum() for c in form) for forms in role_forms.values() for form in forms):
        raise ValueError("`Approved by:`, `Made by:`, `Attacked by:` and `Orchestrated by:` each name someone")
    for key in ("Approved by", "Orchestrated by", "Attacked by", "Made by"):
        visible_role = unicodedata.normalize(
            "NFKC", _strip_invisibles(got[key], strip_cc=True, fillers_as_space=True).split("(", 1)[0]
        )
        if not any(c.isalnum() for c in visible_role):
            raise ValueError("`Approved by:`, `Made by:`, `Attacked by:` and `Orchestrated by:` each name someone")
    approver_forms = role_forms["Approved by"]
    if approver_forms & role_forms["Made by"]:
        raise ValueError("the approver is the session that made the change: nobody approves what they made")
    if approver_forms & role_forms["Orchestrated by"]:
        raise ValueError("the approver is the session that orchestrated the change: nobody approves what they orchestrated")
    if approver_forms & role_forms["Attacked by"]:
        raise ValueError("the approver is the reviewer who attacked the change: nobody approves what they attacked")
    for fillers_as_space in (True, False):
        integration_visible = _strip_invisibles(got["Integration"], strip_cc=True, fillers_as_space=fillers_as_space)
        if not any(c.isalnum() for c in integration_visible):
            raise ValueError("`Integration:` names the integration that was tested")
    for idx, line in enumerate(lines[:1 + len(LINES)], 1):
        if any(c in _HEADER_FORBIDDEN_BREAKS or c in _BLANK_FILLERS or _is_unassigned_portable(c) for c in line):
            raise ValueError(f"header line {idx} contains an embedded line-break, control, blank-filler, or unassigned character")
    display = unicodedata.normalize(
        "NFKC", _strip_invisibles(got["Approved by"], strip_cc=False, fillers_as_space=True).split("(", 1)[0]
    ).strip()
    if not any(c.isalnum() for c in display):
        raise ValueError("`Approved by:` must display a non-empty name")
    return first[10:], display


def write_call(repo, commit, state, words):
    return ["gh", "api", "-X", "POST", f"repos/{repo}/statuses/{commit}", "-f", f"state={state}",
            "-f", f"context={CONTEXT}", "-f", f"description={words}"]


def _valid_repo(repo):
    if not re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", repo):
        return False
    owner, name = repo.split("/", 1)
    return owner not in (".", "..") and name not in (".", "..")


def main(argv=None, run=None, who=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--record", required=True); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or not _valid_repo(a.repo):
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
    words = shown(f"{'approved' if answer == 'GRANTED' else 'refused'} by {approver}")[:LIMIT]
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
