"""The completion walk's case, its stand-ins and its report (#640).

Not a test module: `test_completion_walk.py` holds the steps. This file holds
what the steps share and what no step decides: the fictional case (every
name, number and address is fictional: `example.edu`, `555-01xx`, the seeded
synthetic campus of 0032), the words a person must read (held here, never
read from the product), the stand-in carrier that is every phone and the
pager (and writes down every question its message list is asked), the
stand-in mail wire, the observer that asks the database who each new
connection is and keeps the walk's own connections apart by key, what the
application's login can become, the database's own count of every login,
the restart of the walk's own database container (and, for the attack
module only, its crash), and the tables the module prints. The test results are
the source of truth for the tables; this file only renders them.
"""
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import threading
import time

from packages.spine.notify.sms import SendRefused

REPO = pathlib.Path(__file__).resolve().parents[3]

#: The case's one campus is the seeded fictional campus (0001, 0032); the
#: seat of another campus is a second fictional campus the fixture adds.
OTHER_TENANT = "00000000-0000-4000-8000-0000000000b2"

#: The access problem: the seeded opener and the desk it routes to (0032).
OPENER = "asset-opener-aspen-w"
DOORS = "seat-doors-access"
PLACE = "Aspen west door opener"
DESK = "Doors and access duty desk"
#: Who her page says has it when routing runs after hours (0032's
#: `backup_to` edge from the doors desk). The walk's beats run on a fixed
#: clock (`test_living_loop.NOW`, 07:00 on the campus), which is after hours:
#: that clock, a stand-in, is why her page names this role and not the desk.
AFTER_HOURS_ROLE = "Campus access coordinator"

#: The people. The member reports by web and holds only her receipt; the
#: person in harm's way uses the entrance and holds only her phone.
MEMBER = "walk-member@example.edu"
WITNESS = "walk-witness@example.edu"          # danger words, by web
HARMED = "walk-harmed"                          # in harm's way: reached
REFUSED = "walk-refused"                        # the carrier refuses
STOPPED = "walk-stopped"                        # texted STOP beforehand
#: Reached like HARMED, except in step 8b, where the stand-in carrier loses
#: her text in flight (never takes it) while the worker sending it dies:
#: the send the carrier's list does NOT hold, beside HARMED's that it does.
LOST = "walk-lost"
PHONE = {HARMED: "+12015550171", REFUSED: "+12015550172", STOPPED: "+12015550173",
         LOST: "+12015550176"}
MAIL = {ref: f"{ref}@example.edu" for ref in PHONE}
TEXTER = "+12015550174"                            # danger words, by text
PAGER = "+12015550175"                             # the on-call's phone

#: The seats, each signing in with her own seat on her own campus (0092 seeds
#: the first three with this password; the fixture seats the fourth, the
#: fifth and the other campus's one the same way).
PASSWORD = "meridian-sandbox"
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
ASSIGNEE = "r-okafor"
ONCALL = "walk-oncall"
#: The fifth seat (#640, #651): an active seat of the campus that does
#: nothing in the case before card B's contest, so the record leaves her no
#: act of its to contest. It holds no role and is no on-call contact, so no
#: routing order reaches it (`appeal._route`: the on-call contact, the
#: roster's backup, the registry's campus-wide seats): her contest of B, which
#: every seat in that order has acted on, opens held by nobody (step 4b.1),
#: and this seat is the first she does not contest to take it over (4b) and
#: answer it (4b.2).
UNINVOLVED = "walk-second-look"
ELSEWHERE = "walk-elsewhere"                    # a seat of another campus

#: The logins. Test-only passwords for test-only logins in the class's own
#: database, as `db/apply_harness.py:972` makes them.
APP_ROLE, APP_PASSWORD = "spine_app", "walk-app-login"
READ_ROLE, READ_PASSWORD = "spine_walk_reader", "walk-read-login"

# ── the words a person must read, held by the walk itself ───────────────────
# A step that reads a person's words compares them with words the walk holds,
# never with the product's own constant (a product whose constant changed
# would otherwise be compared with itself). Seated words are quoted from the
# founder's register, `exchange/SEATED_SENTENCES_2026-09-24.md` (WALL-WORDS:
# read, never edited, here); a DRAFT is the walk's copy of today's draft,
# and a change of that draft fails its step until the copy is changed with
# it.
#: The standing safety line, the register's line 12 (the carrying SMS's
#: first sentence, "after the safety line").
SAFETY_LINE = "If this is an emergency, call 911 or campus safety now."
#: The register's §3 table, lines 51 and 53, slots unfilled.
SEATED_ROUTED = "Your report about {place} has been given to {owner role}."
SEATED_CLOSED_VERIFIED = "Your report about {place} is closed. The fix held."
#: Today's drafts on her receipt page (`api/receipt_door.py` DRAFTS and
#: NOT_SEATED, `appeal.py` HELD and UNHELD): the walk's copies.
DRAFT_MARK = "DRAFT — not seated"
DRAFT_RECEIVED = ("We have your report. It is with the campus. This page "
                  "will say what happens next.")
DRAFT_HELD = "You said this was wrong. A named human holds that."
#: Her contest while nobody holds it (`appeal.py` UNHELD): it names nobody.
DRAFT_UNHELD = "You said this was wrong."
#: The first word of an answer on her page (`appeal.py` ANSWERED, "Answered:
#: {outcome}."), the walk's copy.
DRAFT_ANSWERED_LEAD = "Answered:"
#: The answer "covered" as her page shows it (`appeal.py` ANSWERED with
#: OUTCOME_WORDS["covered"]), the walk's copy; its "why not" is the first of
#: `DRAFT_ABOUT_A_NOTICE`.
DRAFT_ANSWERED_COVERED = "Answered: you were covered."
#: The three answers that speak of a notice (`appeal.py` WHY_NOT's
#: "covered", "should_have_been", "correctly_not_covered"), the walk's copies
#: of today's drafts: step 4c's promise is that her answer holds none.
DRAFT_ABOUT_A_NOTICE = (
    "The person who checked found that our notice did reach you.",
    "The person who checked found that you should have been told, and that "
    "we did not tell you.",
    "The person who checked found the problem was not where you were, so no "
    "notice went to you.")
#: The ride-back page's whole-page mark (`ride_back.py` DRAFT_MARK), the
#: walk's copy, read off served pages for the result's DRAFT list.
RIDE_BACK_MARK = "DRAFT, not locked"
#: What the one refused page (`api/receipt_door.py` TITLE, REFUSED, with
#: `ride_back.SAFETY` and `DRAFT_MARK`) may show: the walk's own copy, never
#: read from the product, so a refusal carrying her report's status (or any
#: other extra sentence) fails step R1.
REFUSED_PAGE_WORDS = [
    SAFETY_LINE,
    "Report status",
    "This link does not open a report here. Check that the whole link "
    "was copied. To tell the campus about a problem, make a new report.",
    RIDE_BACK_MARK,
]
#: The inbound SMS webhook's own reply sentences (`api/app.py::sms_inbound`),
#: held by the walk itself so step R4 compares each delivery's reply with
#: what was filed or queued.
SMS_ADMITTED = "Your report was received."
SMS_QUEUED = "Your report was received and is queued — not yet processed."

# ── names the walk holds for what it tests (never the product's constants) ──
#: The console's reduced reader (`db/migrations/0015_console_read_path.sql`
#: line 78, `CREATE ROLE spine_console_reader`), the role the queue's read
#: must be made AS (0015 line 82, `SET LOCAL ROLE spine_console_reader`).
READER_ROLE = "spine_console_reader"
#: The queue's view (0015 line 102, `CREATE VIEW console.queue`).
QUEUE_VIEW = "console.queue"


# ── what a screen calls, parsed (never a substring of its text) ─────────────
_LEADS_AN_EXPRESSION = set("(,=:?[{!&|+;")


def _scan(text):
    """The source with every comment blanked, and every string and template
    literal: (start, end, value), a template's `${...}` parts replaced by
    `{}`. A quote opens a literal only where an expression may start (after
    one of `(,=:?[{!&|+;`, or `return`), so an apostrophe in JSX text is
    text."""
    code, lits = list(text), []
    i, n = 0, len(text)

    def lead(at):
        j = at - 1
        while j >= 0 and text[j] in " \t\r\n":
            j -= 1
        return j < 0 or text[j] in _LEADS_AN_EXPRESSION or \
            text[max(0, j - 5):j + 1] == "return"

    def blank(a, b):
        for k in range(a, b):
            if code[k] not in "\r\n":
                code[k] = " "

    while i < n:
        c = text[i]
        if c == "/" and text[i:i + 2] == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
            i = j
        elif c == "/" and text[i:i + 2] == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(i, j)
            i = j
        elif c in "'\"" and lead(i):
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            lits.append((i, j + 1, text[i + 1:j]))
            i = j + 1
        elif c == "`" and lead(i):
            j, out, depth = i + 1, [], 0
            while j < n:
                if text[j] == "\\":
                    out.append(text[j:j + 2])
                    j += 2
                elif text[j] == "`" and depth == 0:
                    break
                elif text[j:j + 2] == "${" and depth == 0:
                    depth, j = 1, j + 2
                    out.append("{}")
                elif depth:
                    depth += {"{": 1, "}": -1}.get(text[j], 0)
                    j += 1
                else:
                    out.append(text[j])
                    j += 1
            lits.append((i, j + 1, "".join(out)))
            i = j + 1
        else:
            i += 1
    return "".join(code), lits


def _mask_lits(code, lits):
    """`code` with the interior of every string and template literal blanked
    to spaces (preserving newlines and outer quotes), so delimiters inside
    strings never confuse brace/tag matching."""
    out = list(code)
    for start, end, _val in lits:
        for k in range(start + 1, end - 1):
            if out[k] not in "\r\n":
                out[k] = " "
    return "".join(out)


def _matching(masked, at, open_ch, close_ch):
    """Index of the `close_ch` matching `masked[at] == open_ch`, or -1."""
    depth = 0
    for j in range(at, len(masked)):
        if masked[j] == open_ch:
            depth += 1
        elif masked[j] == close_ch:
            depth -= 1
            if depth == 0:
                return j
    return -1


def _matching_angle(masked, at):
    """Index of the `>` matching `<` at `masked[at]` (skipping `=>`), or -1."""
    depth = 0
    for j in range(at, len(masked)):
        ch = masked[j]
        if ch == "<":
            depth += 1
        elif ch == ">":
            if j > 0 and masked[j - 1] == "=":
                continue
            depth -= 1
            if depth == 0:
                return j
    return -1


def _matching_angle_back(masked, at):
    """Index of the `<` matching `>` at `masked[at]` walking backwards
    (skipping `=>`), or -1."""
    depth = 0
    j = at
    while j >= 0:
        ch = masked[j]
        if ch == ">":
            if j > 0 and masked[j - 1] == "=":
                j -= 2
                continue
            depth += 1
        elif ch == "<":
            depth -= 1
            if depth == 0:
                return j
        j -= 1
    return -1


def _split_top_level(text, sep=","):
    """Split `text` on `sep` only at depth 0 of `()`, `{}`, `[]`, `<>`."""
    parts, start = [], 0
    paren = brace = bracket = angle = 0
    for i, ch in enumerate(text):
        if ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif ch == "<":
            angle += 1
        elif ch == ">":
            if not (i > 0 and text[i - 1] == "="):
                angle = max(0, angle - 1)
        elif ch == sep and paren == 0 and brace == 0 and bracket == 0 and angle == 0:
            parts.append(text[start:i])
            start = i + 1
    parts.append(text[start:])
    return parts


def _skip_type(masked, at, stop_chars):
    """Skip a TypeScript type annotation starting at `at` (right after `:`)
    until one of `stop_chars` at depth 0 (never stopping on `=>` when `=` is
    in `stop_chars`). Returns index of the stopping char, or -1."""
    i, n = at, len(masked)
    paren = brace = bracket = angle = 0
    while i < n:
        ch = masked[i]
        if ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif ch == "<":
            angle += 1
        elif ch == ">":
            if not (i > 0 and masked[i - 1] == "="):
                angle = max(0, angle - 1)
        elif paren == 0 and brace == 0 and bracket == 0 and angle == 0:
            if ch in stop_chars:
                if ch == "=" and i + 1 < n and masked[i + 1] in "=>":
                    i += 2
                    continue
                return i
            if ch == ";":
                return -1
        i += 1
    return -1


def _find_body(masked, after_paren):
    """Find `(open_brace, close_brace)` of a function body starting right
    after its parameter list's `)`, skipping any TypeScript return type."""
    i, n = after_paren, len(masked)
    while i < n and masked[i] in " \t\r\n":
        i += 1
    if i < n and masked[i] == ":":
        i += 1
        paren = bracket = angle = 0
        while i < n:
            ch = masked[i]
            if ch == "(":
                paren += 1
            elif ch == ")":
                paren = max(0, paren - 1)
            elif ch == "[":
                bracket += 1
            elif ch == "]":
                bracket = max(0, bracket - 1)
            elif ch == "<":
                angle += 1
            elif ch == ">":
                if not (i > 0 and masked[i - 1] == "="):
                    angle = max(0, angle - 1)
            elif ch == "{" and paren == 0 and bracket == 0 and angle == 0:
                prev = masked[:i].rstrip()
                if prev.endswith((":", "|", "&", "=>")):
                    end_obj = _matching(masked, i, "{", "}")
                    if end_obj < 0:
                        return -1, -1
                    i = end_obj + 1
                    continue
                body_end = _matching(masked, i, "{", "}")
                return (i, body_end) if body_end >= 0 else (-1, -1)
            elif ch == ";" and paren == 0 and bracket == 0 and angle == 0:
                return -1, -1
            i += 1
        return -1, -1
    if i < n and masked[i] == "{":
        body_end = _matching(masked, i, "{", "}")
        return (i, body_end) if body_end >= 0 else (-1, -1)
    return -1, -1


def _find_arrow(masked, after_paren):
    """Starting right after an arrow function's `)`, skip any optional
    return type annotation and return the index right after `=>`, or -1."""
    i, n = after_paren, len(masked)
    while i < n and masked[i] in " \t\r\n":
        i += 1
    if i < n and masked[i] == ":":
        i += 1
        paren = brace = bracket = angle = 0
        while i < n:
            ch = masked[i]
            if ch == "(":
                paren += 1
            elif ch == ")":
                paren = max(0, paren - 1)
            elif ch == "{":
                brace += 1
            elif ch == "}":
                brace = max(0, brace - 1)
            elif ch == "[":
                bracket += 1
            elif ch == "]":
                bracket = max(0, bracket - 1)
            elif ch == "<":
                angle += 1
            elif ch == ">":
                if not (i > 0 and masked[i - 1] == "="):
                    angle = max(0, angle - 1)
            elif ch == "=" and i + 1 < n and masked[i + 1] == ">" and \
                    paren == 0 and brace == 0 and bracket == 0 and angle == 0:
                return i + 2
            elif ch == ";" and paren == 0 and brace == 0 and bracket == 0 \
                    and angle == 0:
                return -1
            i += 1
        return -1
    if masked[i:i + 2] == "=>":
        return i + 2
    return -1


def _find_expr_body(masked, bstart):
    """Span `(bstart, bend)` of a concise expression-body arrow function."""
    n = len(masked)
    if masked[bstart] == "(":
        end = _matching(masked, bstart, "(", ")")
        return (bstart, end + 1) if end >= 0 else (-1, -1)
    i = bstart
    paren = brace = bracket = 0
    in_jsx_tag = False
    while i < n:
        ch = masked[i]
        if ch == "(":
            paren += 1
        elif ch == ")":
            if paren == 0:
                return bstart, i
            paren -= 1
        elif ch == "{":
            brace += 1
        elif ch == "}":
            if brace == 0:
                return bstart, i
            brace -= 1
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            if bracket == 0:
                return bstart, i
            bracket -= 1
        elif paren == 0 and brace == 0 and bracket == 0:
            if ch == "<" and i + 1 < n and masked[i + 1].isalpha():
                in_jsx_tag = True
            elif ch == ">" and in_jsx_tag:
                in_jsx_tag = False
            elif ch == ";" or ch == ",":
                return bstart, i
            elif ch == "\n" and not in_jsx_tag:
                rest = masked[i + 1:].lstrip(" \t")
                if not rest or not rest.startswith(
                        ("?", ":", ".", "&&", "||", "??", "+", "=>")):
                    return bstart, i
        i += 1
    return bstart, n


def _functions(masked):
    """Every function and arrow-function component in `masked`:
    `[(name, params_text, body_start, body_end)]`."""
    out = []
    # `function Name<T>(params): Ret { ... }`
    for m in re.finditer(r"\bfunction\s+([A-Za-z_]\w*)\s*([<(])", masked):
        idx = m.end() - 1
        if m.group(2) == "<":
            gclose = _matching_angle(masked, idx)
            if gclose < 0:
                continue
            idx = gclose + 1
            while idx < len(masked) and masked[idx] in " \t\r\n":
                idx += 1
            if idx >= len(masked) or masked[idx] != "(":
                continue
        pclose = _matching(masked, idx, "(", ")")
        if pclose < 0:
            continue
        bstart, bend = _find_body(masked, pclose + 1)
        if bstart >= 0:
            out.append((m.group(1), masked[idx + 1:pclose], bstart, bend))
    # `const|let|var Name [: Type] = [async] [<T>] (params) [: Ret] => body`
    for m in re.finditer(r"\b(?:const|let|var)\s+([A-Za-z_]\w*)\b", masked):
        i, n = m.end(), len(masked)
        while i < n and masked[i] in " \t\r\n":
            i += 1
        if i < n and masked[i] == ":":
            i = _skip_type(masked, i + 1, "=")
            if i < 0:
                continue
        if i >= n or masked[i] != "=" or (i + 1 < n and masked[i + 1] in "=>"):
            continue
        i += 1
        while i < n and masked[i] in " \t\r\n":
            i += 1
        if masked[i:i + 5] == "async" and (i + 5 >= n or not (
                masked[i + 5].isalnum() or masked[i + 5] == "_")):
            i += 5
            while i < n and masked[i] in " \t\r\n":
                i += 1
        if i < n and masked[i] == "<":
            gclose = _matching_angle(masked, i)
            if gclose < 0:
                continue
            i = gclose + 1
            while i < n and masked[i] in " \t\r\n":
                i += 1
        if i >= n or masked[i] != "(":
            continue
        pclose = _matching(masked, i, "(", ")")
        if pclose < 0:
            continue
        after_arrow = _find_arrow(masked, pclose + 1)
        if after_arrow < 0:
            continue
        bstart = after_arrow
        while bstart < n and masked[bstart] in " \t\r\n":
            bstart += 1
        if bstart >= n:
            continue
        if masked[bstart] == "{":
            bend = _matching(masked, bstart, "{", "}")
        else:
            bstart, bend = _find_expr_body(masked, bstart)
        if bstart >= 0 and bend >= bstart:
            out.append((m.group(1), masked[i + 1:pclose], bstart, bend))
    return out


def _binding_names(pattern):
    """Bound identifier names in a JS/TS destructuring or identifier pattern."""
    s = pattern.strip()
    if not s:
        return set()
    if s.startswith("..."):
        s = s[3:].strip()
    if s.startswith("{"):
        end = _matching(s, 0, "{", "}")
        if end < 0:
            return set()
        names = set()
        for entry in _split_top_level(s[1:end], ","):
            e = entry.strip()
            if not e:
                continue
            if e.startswith("..."):
                names |= _binding_names(e[3:])
                continue
            # strip default value at depth 0 (`= ...`)
            e = _split_top_level(e, "=")[0].strip()
            # handle `prop: alias` or `prop: { nested }`
            colon_parts = _split_top_level(e, ":")
            if len(colon_parts) >= 2:
                names |= _binding_names(":".join(colon_parts[1:]))
            else:
                m = re.match(r"([A-Za-z_]\w*)$", e)
                if m:
                    names.add(m.group(1))
        return names
    if s.startswith("["):
        end = _matching(s, 0, "[", "]")
        if end < 0:
            return set()
        names = set()
        for entry in _split_top_level(s[1:end], ","):
            e = _split_top_level(entry.strip(), "=")[0].strip()
            names |= _binding_names(e)
        return names
    m = re.match(r"([A-Za-z_]\w*)\b", s)
    return {m.group(1)} if m else set()


def _param_names(params):
    """Every parameter identifier bound by a function's parameter list."""
    names = set()
    for param in _split_top_level(params, ","):
        p = param.strip()
        if not p:
            continue
        if p.startswith("{"):
            end = _matching(p, 0, "{", "}")
            if end >= 0:
                names |= _binding_names(p[:end + 1])
        elif p.startswith("["):
            end = _matching(p, 0, "[", "]")
            if end >= 0:
                names |= _binding_names(p[:end + 1])
        else:
            p = _split_top_level(p, "=")[0].strip()
            p = _split_top_level(p, ":")[0].strip()
            names |= _binding_names(p)
    return names


def _url_prop_expr(params):
    """Regex matching the expression by which a component's body refers to
    its top-level `url` prop (destructured `{ ..., url, ... }`, `{ url: alias }`,
    or `props.url`), ignoring nested destructuring such as `{ cfg: { url } }`."""
    s = params.lstrip()
    if s.startswith("{"):
        end = _matching(s, 0, "{", "}")
        if end < 0:
            return None
        for entry in _split_top_level(s[1:end], ","):
            e = _split_top_level(entry.strip(), "=")[0].strip()
            m = re.match(r"^url(?:\s*:\s*([A-Za-z_]\w*))?$", e)
            if m:
                local = m.group(1) or "url"
                return rf"\b{re.escape(local)}\b"
        return None
    m = re.match(r"([A-Za-z_]\w*)\b", s)
    if m:
        return rf"\b{re.escape(m.group(1))}\s*\.\s*url\b"
    return None


def _jsx_tag_before(masked, prop_start):
    """The JSX tag name `<Name ... prop=...` (including optional generic
    `<Name<T> ... prop=...`) enclosing `prop_start`, or None if `prop_start`
    is not a JSX attribute."""
    j = prop_start - 1
    brace = paren = bracket = 0
    while j >= 0:
        ch = masked[j]
        if ch == "}":
            brace += 1
        elif ch == "{":
            if brace == 0:
                return None
            brace -= 1
        elif ch == ")":
            paren += 1
        elif ch == "(":
            if paren == 0:
                return None
            paren -= 1
        elif ch == "]":
            bracket += 1
        elif ch == "[":
            if bracket == 0:
                return None
            bracket -= 1
        elif brace == 0 and paren == 0 and bracket == 0:
            if ch == ";":
                return None
            if ch == ">":
                # Allow `<Component<GenericArg> prop=...`: `>` closes a
                # generic type argument immediately following `<Component`.
                open_a = _matching_angle_back(masked, j)
                if open_a > 0:
                    m = re.search(r"<([A-Z][A-Za-z0-9_]*)\s*$",
                                  masked[:open_a])
                    if m:
                        return m.group(1)
                return None
            if ch == "<":
                m = re.match(r"<([A-Za-z][A-Za-z0-9_]*)(?:[\s/<>]|$)",
                             masked[j:])
                return m.group(1) if m else None
        j -= 1
    return None


def _jsx_attr_before(masked, start):
    """If the literal at `start` is the value of a JSX attribute
    `<Tag attr="...">` or `<Tag attr={...}>` (including ternary/logical
    expressions inside `{...}`), return `(tag, attr, is_expr)`; else None."""
    before = masked[:start].rstrip()
    m = re.search(r"\b([A-Za-z_][\w-]*)\s*=$", before)
    if m and not re.search(r"\b(?:const|let|var)\s+[A-Za-z_]\w*\s*=$",
                           before):
        tag = _jsx_tag_before(masked, m.start())
        if tag:
            return tag, m.group(1), False
    # Walk backwards to an enclosing `{` at depth 0 and check `attr={` inside a
    # JSX opening tag.
    j = start - 1
    brace = paren = bracket = 0
    while j >= 0:
        ch = masked[j]
        if ch == "}":
            brace += 1
        elif ch == "{":
            if brace == 0:
                pre = masked[:j].rstrip()
                m = re.search(r"\b([A-Za-z_][\w-]*)\s*=$", pre)
                if m and not re.search(
                        r"\b(?:const|let|var)\s+[A-Za-z_]\w*\s*=$", pre):
                    tag = _jsx_tag_before(masked, m.start())
                    if tag:
                        return tag, m.group(1), True
                return None
            brace -= 1
        elif ch == ")":
            paren += 1
        elif ch == "(":
            if paren == 0:
                return None
            paren -= 1
        elif ch == "]":
            bracket += 1
        elif ch == "[":
            if bracket == 0:
                return None
            bracket -= 1
        elif brace == 0 and paren == 0 and bracket == 0 and ch in ";":
            return None
        j -= 1
    return None


def _is_assignment_rhs(masked, eq_end, lit_start):
    """Whether `masked[eq_end:lit_start]` stays strictly inside the RHS
    expression of a `const|let|var name = ...` assignment (allowing
    continuation newlines such as ternaries, rejecting `;`, JSX tags `<`,
    block braces, and statement-ending line breaks)."""
    between = masked[eq_end:lit_start]
    if any(ch in between for ch in ";<{}"):
        return False
    lines = between.splitlines()
    if len(lines) > 1:
        cont_end = ("=", "?", ":", "+", "(", ",", "&&", "||", "??")
        cont_start = ("?", ":", "+", "&&", "||", "??", ".")
        for idx in range(len(lines) - 1):
            prev_ln = lines[idx].rstrip()
            next_ln = lines[idx + 1].lstrip()
            # idx == 0 immediately follows `=`, so an empty first line is fine
            if idx == 0 and not prev_ln:
                continue
            if prev_ln.endswith(cont_end) or next_ln.startswith(cont_start):
                continue
            return False
    tail = between.rstrip()
    if tail and not tail.endswith(("=", "?", ":", "(", "&&", "||", "??",
                                   "+", ",")):
        return False
    return True


def screen_calls(text):
    """What a screen's source CALLS: [(method, url template)], read from its
    code with comments removed. A literal is a call only where it is one:
    the first argument of `fetch(`, `fetch(\\n` or of a function of the file
    that itself fetches its `url` parameter (its method read from that
    fetch); a `url={...}` prop passed to a component of the file that
    receives and fetches that `url` prop (its method read from that fetch);
    an `href={...}` link (GET); or a literal assigned to a local variable
    that the same lexical scope (or a non-shadowing closure within it)
    fetches. Method calls (`obj.fetch`, `obj.post`) are never counted. A
    fetch's method is its options' `method: '...'`, else GET. Anything else
    (a literal in a comment, a constant never fetched, a `url` prop on a
    component that does not fetch it) is no call."""
    code, lits = _scan(text)
    masked = _mask_lits(code, lits)

    def method_after(at):
        """The method of the fetch whose first argument ends at `at`."""
        depth, j = 0, at
        while j < len(code):
            ch = code[j]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0:
                    break
                depth -= 1
            j += 1
        m = re.search(r"method\s*:\s*['\"]([A-Z]+)['\"]", code[at:j])
        return m.group(1) if m else "GET"

    # A name the file binds to the console's read hook
    # (`web/src/console/session.ts::useConsoleRead`, ruling 213, #534) is a
    # fetch of its one argument, GET: since every console read needs the
    # seat, each screen's reads go through it so a 401 ends the session.
    reads = {m.group(1) for m in re.finditer(
        r"\bconst\s+(\w+)\s*=\s*useConsoleRead\(\s*\)", masked)}
    funcs = _functions(masked)
    # functions of the file that fetch their own `url` parameter
    helpers = {}
    for name, params, bstart, bend in funcs:
        if not re.match(r"\s*url\b", params):
            continue
        body = masked[bstart:bend]
        f = re.search(r"(?<!\.)\bfetch\(\s*url\s*,", body)
        if f:
            helpers[name] = method_after(bstart + f.end())
        elif re.search(r"(?<!\.)\bfetch\(\s*url\s*\)", body):
            helpers[name] = "GET"
        elif any(re.search(rf"(?<!\.)\b{re.escape(r)}\(\s*url\b", body)
                 for r in reads):
            helpers[name] = "GET"
    # components of the file that receive a top-level `url` prop and fetch it
    url_components = {}
    comp_exprs = []
    for name, params, bstart, bend in funcs:
        if not name[0].isupper():
            continue
        expr = _url_prop_expr(params)
        if not expr:
            continue
        comp_exprs.append((name, expr, bstart, bend))
        body = masked[bstart:bend]
        f = re.search(rf"(?<!\.)\bfetch\(\s*{expr}\s*,", body)
        if f:
            url_components[name] = method_after(bstart + f.end())
            continue
        if re.search(rf"(?<!\.)\bfetch\(\s*{expr}\s*\)", body) or any(
                re.search(rf"(?<!\.)\b{re.escape(r)}\(\s*{expr}\b", body)
                for r in reads):
            url_components[name] = "GET"
            continue
        for hname, hmethod in helpers.items():
            if re.search(rf"(?<!\.)\b{re.escape(hname)}\(\s*{expr}\b", body):
                url_components[name] = hmethod
                break
    # propagate components that forward their `url` prop to a fetching child
    changed = True
    while changed:
        changed = False
        for name, expr, bstart, bend in comp_exprs:
            if name in url_components:
                continue
            body = masked[bstart:bend]
            for m in re.finditer(rf"\burl\s*=\s*\{{\s*{expr}\s*\}}", body):
                tag = _jsx_tag_before(masked, bstart + m.start())
                if tag in url_components:
                    url_components[name] = url_components[tag]
                    changed = True
                    break

    # Build per-scope fetched variable bindings: module scope (index 0) plus
    # every function scope, excluding each scope's own parameter names and
    # child function bodies (propagating only free-variable fetches upward).
    scopes = [(0, len(masked), set())]
    for _name, params, bstart, bend in funcs:
        scopes.append((bstart, bend, _param_names(params)))
    # parent of each scope: smallest strictly enclosing scope
    parent = {}
    children = {i: [] for i in range(len(scopes))}
    for i in range(1, len(scopes)):
        bi, ei, _ = scopes[i]
        best = 0
        best_len = len(masked) + 1
        for j in range(len(scopes)):
            if i == j:
                continue
            bj, ej, _ = scopes[j]
            if bj <= bi and ei <= ej and (ej - bj) < best_len:
                if bj == bi and ej == ei and j > i:
                    continue
                best = j
                best_len = ej - bj
        parent[i] = best
        children[best].append(i)

    def _scope_own_text(idx):
        b, e, _ = scopes[idx]
        buf = list(masked[b:e])
        for c in children[idx]:
            cb, ce, _ = scopes[c]
            for k in range(max(0, cb - b), min(len(buf), ce - b)):
                if buf[k] not in "\r\n":
                    buf[k] = " "
        return "".join(buf)

    own_locals = {}
    raw_fetched = {}
    read_pat = "|".join(re.escape(r) for r in sorted(reads))
    helper_pat = "|".join(re.escape(h) for h in sorted(helpers))
    for i in range(len(scopes)):
        b, _e, _p = scopes[i]
        own = _scope_own_text(i)
        own_locals[i] = {
            m.group(1) for m in re.finditer(
                r"\b(?:const|let|var)\s+([A-Za-z_]\w*)\s*=", own)
        }
        got = {}
        for m in re.finditer(
                r"(?<!\.)\bfetch\(\s*([A-Za-z_]\w*)\s*([,)])", own):
            got[m.group(1)] = (method_after(b + m.end() - 1)
                               if m.group(2) == "," else "GET")
        if read_pat:
            for m in re.finditer(
                    rf"(?<!\.)\b(?:{read_pat})\(\s*([A-Za-z_]\w*)\s*[,)]",
                    own):
                got[m.group(1)] = "GET"
        if helper_pat:
            for m in re.finditer(
                    rf"(?<!\.)\b({helper_pat})\(\s*([A-Za-z_]\w*)\s*[,)]",
                    own):
                got[m.group(2)] = helpers[m.group(1)]
        for m in re.finditer(r"\burl\s*=\s*\{\s*([A-Za-z_]\w*)\s*\}", own):
            tag = _jsx_tag_before(masked, b + m.start())
            if tag in url_components:
                got[m.group(1)] = url_components[tag]
        raw_fetched[i] = got

    # Bottom-up propagation of free-variable fetches to enclosing scopes
    order = sorted(range(len(scopes)),
                   key=lambda idx: scopes[idx][1] - scopes[idx][0])
    scope_fetched = {i: dict(raw_fetched[i]) for i in range(len(scopes))}
    for i in order:
        if i == 0:
            continue
        p = parent[i]
        bound_here = scopes[i][2] | own_locals[i]
        for var_name, meth in scope_fetched[i].items():
            if var_name not in bound_here and var_name not in scope_fetched[p]:
                scope_fetched[p][var_name] = meth
    # Exclude each scope's own parameter names from local-variable lookups
    fetched_by_scope = {
        i: {k: v for k, v in scope_fetched[i].items() if k not in scopes[i][2]}
        for i in range(len(scopes))
    }

    def _enclosing_scope(pos):
        best = 0
        best_len = len(masked) + 1
        for i, (b, e, _) in enumerate(scopes):
            if b <= pos < e and (e - b) < best_len:
                best = i
                best_len = e - b
        return best

    calls = []
    for start, end, value in lits:
        if not value.startswith("/"):
            continue
        before = code[:start].rstrip()
        method = None
        if re.search(r"(?<!\.)\bfetch\($", before):
            method = method_after(end)
        elif m := re.search(r"(?<!\.)\b(\w+)\($", before):
            method = "GET" if m.group(1) in reads else helpers.get(m.group(1))
        elif jsx_attr := _jsx_attr_before(masked, start):
            tag, attr, is_expr = jsx_attr
            if attr == "url":
                method = url_components.get(tag)
            elif attr == "href" and is_expr:
                method = "GET"
        else:
            # the nearest assignment before it, within the same scope and RHS
            scope_idx = _enclosing_scope(start)
            scope_start = scopes[scope_idx][0]
            found = list(re.finditer(r"\b(?:const|let|var)\s+(\w+)\s*=",
                                     masked[scope_start:start]))
            if found:
                last = found[-1]
                eq_end = scope_start + last.end()
                var_name = last.group(1)
                if (start - eq_end < 300
                        and _is_assignment_rhs(masked, eq_end, start)):
                    method = fetched_by_scope[scope_idx].get(var_name)
        if method:
            calls.append((method, value.split("?")[0]))
    return calls


def route_of(method, template, app):
    """Whether the running app itself routes `method template`: the call is
    put to the app's own route table (`Route.matches`, the matching the app
    does for a real request; a `{}` in the template stands for one path
    segment, given as a uuid). "routed" when a route takes that path and
    method; "wrong method" when a route takes the path and not the method;
    None when no route takes the path."""
    from starlette.routing import Match
    path = template.replace("{}", "00000000-0000-4000-8000-0000000000aa")
    scope = {"type": "http", "path": path, "method": method,
             "root_path": "", "headers": [], "query_string": b""}
    seen = None
    for r in app.routes:
        got, _child = r.matches(scope)
        if got == Match.FULL:
            return "routed"
        if got == Match.PARTIAL:
            seen = "wrong method"
    return seen


#: What stood in for the real thing, each said where it changes what a row
#: may claim.
STAND_INS = (
    "the scripted model (worker.Understanding with a fixed answer per step; "
    "no provider)",
    "the stand-in SMS wire (walk_case.Carrier: every phone of the case and "
    "the pager; its message list is a file every process of the walk "
    "shares)",
    "the stand-in carrier's message list, asked by `lookup(client_ref)`: "
    "the product's reconcile reads it (notify/send.py reconcile_ambiguous), "
    "and the carrier writes down every question and its answer, which step "
    "8b reads; no product adapter has a lookup today, so step 8b's "
    "'nothing sent twice' holds for a carrier that keeps one",
    "a send the stand-in carrier loses in flight (step 8b: walk-lost's "
    "text, never taken, while the worker sending it dies)",
    "an advanced send clock for one beat of step 8b (the wall clock plus "
    "16 minutes, through worker.beat's own send_clock), so the 15-minute "
    "reconciliation window elapses for the lost send without waiting it",
    "the stand-in carrier's inbound leg: the walk posts the texter's words "
    "as JSON to the unauthenticated fake-Twilio webhook "
    "(/webhooks/sms/inbound) and hands the reply in the response to her "
    "phone",
    "the stand-in email wire (walk_case.Mail): step 1.5 reads one email, "
    "at the address of the resident whose text she stopped (her email is "
    "her first channel and goes at the send), and nothing at the others "
    "(their email waits queued behind the text the beat tried, for the "
    "campus's "
    "cascade window, and the notice ends first); step 5.3 reads the "
    "apology at the harmed person's address",
    "the stand-in pager (the on-call roster's phone at the stand-in carrier; "
    "page_delivery over the SMS seam); every page body is the same "
    "sentence, so a page's kind is read in the on-call's own session",
    "the local timestamp authority (openssl, test_proof_export's local TSA)",
    "the producer's head the stranger checks against (head_seq, head_hash), "
    "read by the walk from spine.chain_state on its reader login: no "
    "public route publishes it",
    "the stand-in work-order system (the product's own store; closed by the "
    "console route; no CMMS)",
    "an in-process transport (fastapi TestClient over the app object, also "
    "in the second API process)",
    "a fixed clock for the worker's beats (test_living_loop.NOW: 07:00 on "
    "the campus, after hours, so routing hands the doors desk's work to its "
    "backup and the page lane pages); the routes, the send clock and the "
    "database run on the real clock",
    "no browser: no screen is driven; served pages are read as bytes, and "
    "every screen a step names is listed as keyboard reach NOT PROVED",
    "a restart, stood in by a second API process: a new interpreter started "
    "while the first still serves",
    "who connects as what is asked at connect through psycopg's "
    "Connection.connect (psycopg.connect, and every subclass that does not "
    "define its own connect) and AsyncConnection.connect, and counted from "
    "the database's side by a login trigger in the class's own database "
    "(walk_audit.logins); no pool is used in the tree. The walk's own "
    "connections are exactly those it opened through its one helper "
    "(`CompletionWalk.own`, keyed by server process at creation); every "
    "other connection, on any thread and from any stack, is the "
    "product's, and the database's count must equal the two lists "
    "exactly. Unseen by both: a connection to another database of the "
    "cluster, and a superuser's connection that turns event triggers off "
    "at its own start; unseen at connect but counted by the database: a "
    "connection opened below psycopg's Connection (libpq directly), listed "
    "under 'the database saw'",
)


def child_break():
    """In a process the walk starts: when the attack module has asked for a
    break of the product in that process (`WALK_BREAK`, which only the
    attack module sets, through `CompletionWalk.child_env`), apply it. The
    walk itself never sets it."""
    name = os.environ.get("WALK_BREAK")
    if name:
        from packages.spine.tests import walk_attack_case as attack
        attack.in_child(name)


class Store:
    """A message list kept in one file, so a worker process the walk starts
    and the walk itself see the same carrier."""

    def __init__(self, path):
        self.path = str(path)
        self._lock = threading.Lock()

    def add(self, row):
        with self._lock, open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def rows(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                return [json.loads(line) for line in f if line.strip()]
        except FileNotFoundError:
            return []


class Carrier:
    """The stand-in carrier: `notify/sms.py`'s protocol, the message list a
    reconcile may ask (`lookup`), and the inbound leg. It is every phone of
    the case and the on-call's pager, so a test reads a person's messages at
    her own number, the receiving side. No provider, no credential and no
    network behind it.

    `hold`: {endpoint: callable} called inside a send to that number before
    the carrier answers, once: a send kept in flight on purpose.
    `die_on`: numbers whose send kills this process with SIGKILL after the
    carrier has taken the message and before it answers: a worker that dies
    with a send in flight. `lose_on`: numbers whose send kills this process
    the same way BEFORE the carrier takes the message: the send is lost in
    flight and the carrier's list never holds it.
    Every `lookup` is written to the list as a question and its answer
    (`wire` "lookup"), so a step reads whether the list was asked."""

    wire = "fake"

    def __init__(self, store, refuse=(), hold=None, die_on=(), lose_on=()):
        self.store = store if isinstance(store, Store) else Store(store)
        self.refuse = set(refuse)
        self.hold = dict(hold or {})
        self.die_on = {die_on} if isinstance(die_on, str) else set(die_on)
        self.lose_on = {lose_on} if isinstance(lose_on, str) else set(lose_on)

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        if endpoint in self.lose_on:
            os.kill(os.getpid(), signal.SIGKILL)
        self.store.add({"wire": "sms", "endpoint": endpoint, "body": body,
                        "client_ref": client_ref})
        if endpoint in self.die_on:
            os.kill(os.getpid(), signal.SIGKILL)
        held = self.hold.pop(endpoint, None)
        if held is not None:
            held()
        return f"SM-{client_ref[:8]}"

    def lookup(self, *, client_ref):
        """The carrier's message list: the provider's ref for a send that
        carried this client ref, or None. The question and the answer are
        written down."""
        answer = None
        for row in self.store.rows():
            if row.get("wire") == "sms" and row["client_ref"] == client_ref:
                answer = f"SM-{client_ref[:8]}"
                break
        self.store.add({"wire": "lookup", "client_ref": client_ref,
                        "answer": answer})
        return answer

    @property
    def lookups(self):
        """Every question the carrier's list was asked: [(client_ref,
        answer)]."""
        return [(r["client_ref"], r["answer"]) for r in self.store.rows()
                if r.get("wire") == "lookup"]

    def sends(self):
        """The rows the carrier took (its replies to texts included)."""
        return [r for r in self.store.rows()
                if r.get("wire") in ("sms", "reply")]

    @property
    def sent(self):
        return [(r["endpoint"], r["body"], r["client_ref"])
                for r in self.store.rows() if r.get("wire") in ("sms", "reply")]

    def phone(self, endpoint):
        """What one phone holds, in order: every message the carrier took
        for that number, the campus's replies to her texts included."""
        return [r["body"] for r in self.store.rows()
                if r.get("wire") in ("sms", "reply")
                and r["endpoint"] == endpoint]

    def text_in(self, client, *, from_number, body):
        """The inbound leg: her phone texts the campus; the carrier posts it
        to the product's webhook and hands the reply to her phone."""
        r = client.post("/webhooks/sms/inbound",
                        json={"from_number": from_number, "body": body})
        if r.status_code == 200 and r.json().get("reply"):
            self.store.add({"wire": "reply", "endpoint": from_number,
                            "body": r.json()["reply"], "client_ref": "reply"})
        return r


class Mail:
    """The stand-in email wire (`notify/email.py`'s protocol), on the same
    kind of shared list."""

    wire = "fake"

    def __init__(self, store):
        self.store = store if isinstance(store, Store) else Store(store)

    def send(self, *, endpoint, subject, body, client_ref):
        self.store.add({"wire": "email", "endpoint": endpoint,
                        "subject": subject, "body": body,
                        "client_ref": client_ref})
        return f"EM-{client_ref[:8]}"

    def inbox(self, address):
        return [r["body"] for r in self.store.rows()
                if r.get("wire") == "email" and r["endpoint"] == address]


# ── who each connection is, asked at connect ─────────────────────────────────
#: One read, on the new connection, before its opener uses it: the login, the
#: role it acts as, whether that role is a superuser or bypasses row
#: security, whether row security is on, and how many campuses it sees with
#: no campus set (row security binding sees none).
#: The last two columns are the connection's own key (its server process and
#: that process's start, in microseconds), the key the database's own count
#: of logins carries too.
WHO = ("SELECT session_user::text, current_user::text, r.rolsuper, "
       "r.rolbypassrls, current_setting('row_security'), "
       "(SELECT count(*) FROM spine.tenants)::int, pg_backend_pid(), "
       "(SELECT (extract(epoch FROM a.backend_start) * 1000000)::bigint "
       "FROM pg_stat_activity a WHERE a.pid = pg_backend_pid()) "
       "FROM pg_roles r WHERE r.rolname = current_user")

#: What every connection the product opens must answer.
APP_IDENTITY = [APP_ROLE, APP_ROLE, False, False, "on", 0]

#: What the application's login can BECOME, not only what it is: its
#: attributes; every role it is a member of, directly or through another
#: (so every role it may SET ROLE to, `pg_has_role(..., 'MEMBER')`), and of
#: those the ones that are superusers or bypass row security; its direct
#: memberships; every schema it may CREATE in; whether it may CREATE in the
#: database; how many objects it owns, in any database of the cluster
#: (`pg_shdepend`'s owner rows, what DROP OWNED reads).
BECOME = (
    "SELECT r.rolsuper, r.rolinherit, r.rolcreaterole, r.rolcreatedb, "
    "r.rolcanlogin, r.rolreplication, r.rolbypassrls, "
    "ARRAY(SELECT b.rolname::text FROM pg_roles b WHERE b.oid <> r.oid AND "
    "pg_has_role(r.oid, b.oid, 'MEMBER') ORDER BY 1), "
    "ARRAY(SELECT b.rolname::text FROM pg_roles b WHERE b.oid <> r.oid AND "
    "(b.rolsuper OR b.rolbypassrls) AND pg_has_role(r.oid, b.oid, 'MEMBER') "
    "ORDER BY 1), "
    "ARRAY(SELECT b.rolname::text FROM pg_auth_members m JOIN pg_roles b ON "
    "b.oid = m.roleid WHERE m.member = r.oid ORDER BY 1), "
    "ARRAY(SELECT n.nspname::text FROM pg_namespace n WHERE "
    "has_schema_privilege(r.oid, n.oid, 'CREATE') ORDER BY 1), "
    "has_database_privilege(r.oid, current_database(), 'CREATE'), "
    "(SELECT count(*) FROM pg_shdepend d WHERE d.refclassid = "
    "'pg_authid'::regclass AND d.refobjid = r.oid AND d.deptype = 'o')::int "
    "FROM pg_roles r WHERE r.rolname = %s")
#: Exactly what 0116 (`db/migrations/0116_the_role_that_rls_binds.sql`)
#: gives it, and the one thing the walk's fixture adds (LOGIN, as
#: `db/apply_harness.py:972` does): NOSUPERUSER, INHERIT (CREATE ROLE's
#: default), NOCREATEROLE, NOCREATEDB, LOGIN (the fixture's), NOREPLICATION,
#: NOBYPASSRLS; a member of NO role (0116's `GRANT spine_app TO
#: CURRENT_USER` makes the owner a member of spine_app, never the reverse),
#: so it can SET ROLE to none, superuser or not; USAGE and never CREATE on
#: its schemas, so CREATE in no schema; no CREATE on the database; owner of
#: nothing.
BECOME_EXPECTED = [False, True, False, False, True, False, False,
                   [], [], [], [], False, 0]
BECOME_NAMES = ("superuser", "inherits", "creates roles", "creates databases",
                "logs in", "replicates", "bypasses row security",
                "roles it can become", "superuser or bypassing roles it can "
                "become", "direct memberships", "schemas it can create in",
                "creates in the database", "objects it owns")


def _opener():
    """A LABEL only, never who owns the connection: the product module on
    the stack, innermost first, or `walk:<module>` when no product frame is
    on it (a connection opened off the event loop on a pool thread has
    none). Whose a connection is is decided by `Logins.own`, never by
    this."""
    frame, own = sys._getframe(2), None
    while frame is not None:
        name = frame.f_globals.get("__name__", "")
        if name.startswith("packages.spine.") and not name.startswith(
                "packages.spine.tests"):
            return name
        if own is None and not name.startswith(("psycopg", __name__)):
            own = name
        frame = frame.f_back
    return f"walk:{own}"


def kind_of(opener):
    """The report's word for the code that opened a product connection."""
    if opener.startswith("walk:"):
        return f"product, opened off any product frame ({opener[5:]})"
    if opener.startswith("packages.spine.api."):
        return "API"
    if opener == "packages.spine.intake.worker":
        return "intake worker"
    return "worker"


#: Every entry by which code in this process can open a psycopg connection,
#: as the tree stands (a search of packages/, db/, road/ and verifier/: every
#: product module dials `psycopg.connect`; operations/beat_watch.py dials a
#: subclass's `Connection.connect`; nothing uses AsyncConnection, and no
#: module imports psycopg_pool, which would dial `connection_class.connect`).
ENTRIES = ("psycopg.connect", "psycopg.Connection.connect and every subclass "
           "that does not define its own", "psycopg.AsyncConnection.connect "
           "and its subclasses")


class Logins:
    """Asks the database who each new connection is, at connect, and keeps
    the answer with the step it happened in. It wraps every entry `ENTRIES`
    names: `Connection.connect` and `AsyncConnection.connect` at the class
    (so a subclass, and a pool that dials its connection class, go through
    it) and `psycopg.connect`, which psycopg binds once at import. It runs
    `WHO` on the new connection and hands it back unchanged. What it cannot
    see (a connection opened below psycopg's Connection) the database's own
    count of logins (`AUDIT`) sees."""

    def __init__(self, echo=False):
        self.seen = []          # [step, opener, identity, key]
        self.step = "fixture"
        self.echo = echo
        self._lock = threading.Lock()
        self._undo = None
        #: THE WALK'S OWN CONNECTIONS ARE EXACTLY THESE: the keys (server
        #: process, its start) of the connections the walk opened through
        #: its one named helper (`mine`), with why. Every other connection
        #: seen, in this process or a process the walk started, on any
        #: thread, from any stack, is the product's.
        self.own = {}

    def install(self):
        import psycopg
        from psycopg.rows import tuple_row
        sync_cls, async_cls = psycopg.Connection, psycopg.AsyncConnection
        sync_orig = sync_cls.__dict__["connect"]
        async_orig = async_cls.__dict__["connect"]
        plain = psycopg.connect
        walk = self

        def connect(cls, *args, **kwargs):
            conn = sync_orig.__func__(cls, *args, **kwargs)
            opener = _opener()
            try:
                with conn.cursor(row_factory=tuple_row) as cur:
                    cur.execute(WHO)
                    row = list(cur.fetchone())
                if not conn.autocommit:
                    conn.rollback()
            except Exception as exc:  # noqa: BLE001 — said in the report
                row = [f"unasked ({type(exc).__name__})"]
                if not conn.autocommit:
                    conn.rollback()
            walk.note(walk.step, opener, row[:6], row[6:8])
            return conn

        async def aconnect(cls, *args, **kwargs):
            conn = await async_orig.__func__(cls, *args, **kwargs)
            opener = _opener()
            try:
                async with conn.cursor(row_factory=tuple_row) as cur:
                    await cur.execute(WHO)
                    row = list(await cur.fetchone())
                if not conn.autocommit:
                    await conn.rollback()
            except Exception as exc:  # noqa: BLE001 — said in the report
                row = [f"unasked ({type(exc).__name__})"]
                if not conn.autocommit:
                    await conn.rollback()
            walk.note(walk.step, opener, row[:6], row[6:8])
            return conn

        sync_cls.connect = classmethod(connect)
        async_cls.connect = classmethod(aconnect)
        psycopg.connect = sync_cls.connect

        def undo():
            sync_cls.connect = sync_orig
            async_cls.connect = async_orig
            psycopg.connect = plain

        self._undo = undo
        return self

    def uninstall(self):
        if self._undo:
            self._undo()
            self._undo = None

    def note(self, step, opener, who, key=()):
        with self._lock:
            self.seen.append([step, opener, who, list(key)])
        if self.echo:
            print("WALK-LOGIN " + json.dumps({"opener": opener, "who": who,
                                              "key": list(key)}),
                  flush=True)

    def take(self, step, label, text):
        """The lines a process the walk started printed, kept for `step`."""
        for line in text.splitlines():
            if line.startswith("WALK-LOGIN "):
                got = json.loads(line[len("WALK-LOGIN "):])
                self.note(step, f"{label}:{got['opener']}", got["who"],
                          got.get("key", ()))

    def mine(self, conn, why):
        """Record `conn`, just opened by the walk's own helper, as the
        walk's own: the key the observer noted for its server process."""
        pid = conn.info.backend_pid
        with self._lock:
            keys = [tuple(k) for _s, _o, _w, k in self.seen
                    if len(k) == 2 and k[0] == pid]
        if not keys:
            raise AssertionError(f"the walk's own connection ({why}) was "
                                 "not seen at connect")
        self.own[keys[-1]] = why
        return conn

    def is_own(self, key):
        return len(key) == 2 and tuple(key) in self.own

    def of(self, step):
        return [(o, w) for s, o, w, _k in self.seen if s == step]

    def product_seen(self):
        """[(step, opener, identity, key)] of every product connection."""
        return [(s, o, w, k) for s, o, w, k in self.seen
                if not self.is_own(k)]

    def reconcile(self, logins, since):
        """The database's own count of logins (`AUDIT`'s rows: pid, process
        start, login, superuser, bypasses row security, application name)
        against the two lists, exactly: (the logins the database counted
        that neither list explains; the connections the lists hold, opened
        after the count began (`since`, the key of the connection that made
        it), that the database never counted)."""
        counted = {(row[0], row[1]) for row in logins}
        listed = []
        after = False
        for _s, _o, _w, k in self.seen:
            if len(k) == 2 and tuple(k) == tuple(since):
                after = True
                continue
            if after and len(k) == 2:
                listed.append(tuple(k))
        keys = set(listed) | set(self.own)
        unexplained = [row for row in logins
                       if (row[0], row[1]) not in keys]
        uncounted = [k for k in listed if k not in counted]
        return unexplained, uncounted

    @staticmethod
    def split(opener):
        """(the process the walk started, or None; the module) of an
        opener; a process's openers read `<process>:<module>`."""
        if ":" in opener and not opener.startswith("walk:"):
            process, module = opener.split(":", 1)
            return process, module
        return None, opener

    def wrong(self):
        """Every connection the product opened that is not the application's
        own login, with its step."""
        return [(s, o, w) for s, o, w, _k in self.product_seen()
                if w != APP_IDENTITY]

    def column(self, step):
        """The login column of one step's row: who connected, as asked."""
        counts = {}
        for s, opener, who, k in self.seen:
            if s != step:
                continue
            process, module = self.split(opener)
            if self.is_own(k):
                label = "the walk's own"
            else:
                label = kind_of(module)
            if process:
                label = f"{process} ({label})"
            ok = "" if (self.is_own(k) or who == APP_IDENTITY) \
                else " NOT THE APPLICATION'S LOGIN"
            key = f"{label}: {who[0]}{ok}"
            counts[key] = counts.get(key, 0) + 1
        return "; ".join(f"{k} x{n}" for k, n in sorted(counts.items())) \
            or "no connection opened"


# ── who logged in, counted from the database's own side ─────────────────────
#: A login trigger in the class's own database (PostgreSQL 17 and later): every
#: connection that logs in to it, whoever opens it and through whatever entry,
#: writes one row before it is handed to its opener. The owner makes it while
#: it seeds; the walk's reader reads it. It lives in the class's `postgres`,
#: which the next class's clone replaces, so no cluster-wide state changes.
AUDIT = (
    "CREATE SCHEMA walk_audit",
    "CREATE TABLE walk_audit.logins (n bigserial PRIMARY KEY, pid int NOT "
    "NULL, backend_start bigint, login text NOT NULL, superuser boolean, "
    "bypassrls boolean, application_name text, at timestamptz NOT NULL "
    "DEFAULT clock_timestamp())",
    "CREATE FUNCTION walk_audit.note_login() RETURNS event_trigger "
    "LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, "
    "pg_temp AS $$ BEGIN INSERT INTO walk_audit.logins (pid, backend_start, "
    "login, superuser, bypassrls, application_name) SELECT pg_backend_pid(), "
    "(SELECT (extract(epoch FROM a.backend_start) * 1000000)::bigint FROM "
    "pg_stat_activity a WHERE a.pid = pg_backend_pid()), session_user, "
    "r.rolsuper, r.rolbypassrls, current_setting('application_name') FROM "
    "pg_roles r WHERE r.rolname = session_user; END $$",
    "CREATE EVENT TRIGGER walk_logins ON login EXECUTE FUNCTION "
    "walk_audit.note_login()",
)
LOGINS_READ = ("SELECT pid, backend_start, login, superuser, bypassrls, "
               "application_name FROM walk_audit.logins ORDER BY n")


def count_logins(owner, reader):
    """Make the login trigger on the owner's connection; let `reader` read
    what it counts."""
    for statement in AUDIT:
        owner.execute(statement)
    owner.execute(f"GRANT USAGE ON SCHEMA walk_audit TO {reader}")
    owner.execute(f"GRANT SELECT ON walk_audit.logins TO {reader}")


# ── a real restart of the walk's own database ────────────────────────────────
def restart_database(db_util, ready_dsn, wait=120, connect=None):
    """Restart the one container the test helper started for this worker,
    and no other: by the name `db_util.CONTAINER` the helper computes,
    through the helper's own `docker` call (`db_util._run`), only when that
    name is the running container this process started (`db_util._reuse`'s
    own test). PostgreSQL stops (the image's stop signal is a fast
    shutdown: every connection is cut) and starts again on its data. Returns
    a new connection on `ready_dsn`, opened once the server accepts it, and
    what the container said of its start before and after."""
    import psycopg

    def state():
        seen = db_util._run("docker", "inspect", "--format",
                            "{{.Id}} {{.State.Running}} {{.State.StartedAt}}",
                            db_util.CONTAINER)
        return seen.stdout.decode().split()

    if db_util._started_pid != os.getpid() or not db_util._started_id:
        raise AssertionError("the test helper started no container in this "
                             "process: there is no database of the walk's "
                             "own to restart")
    before = state()
    if before[:2] != [db_util._started_id, "true"]:
        raise AssertionError(f"{db_util.CONTAINER} is not the running "
                             f"container this process started: {before}")
    done = db_util._run("docker", "restart", db_util.CONTAINER, timeout=wait)
    if done.returncode != 0:
        raise AssertionError("the restart failed: "
                             + done.stderr.decode(errors="replace"))
    after = state()
    if after[:2] != [db_util._started_id, "true"] or after[2] == before[2]:
        raise AssertionError(f"the container did not restart: {before} -> "
                             f"{after}")
    connect = connect or psycopg.connect
    deadline = time.monotonic() + wait
    while True:
        try:
            return connect(ready_dsn, autocommit=True,
                           connect_timeout=3), before[2], after[2]
        except psycopg.OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.5)


def crash_database(owner, ready_dsn, wait=120, connect=None):
    """A CRASH of the walk's own database, in place of the clean restart
    (the attack module's variant of step 8c): on `owner()`, a superuser
    connection the walk opened, the server process serving that very
    connection kills itself with SIGKILL (`COPY ... TO PROGRAM`, whose
    shell's parent is that process). PostgreSQL then cuts every connection
    and recovers from its log, without a shutdown. No docker command, and
    no process but the walk's own server process is signalled by the walk.
    Returns a new connection on `ready_dsn` once the server accepts it."""
    import psycopg
    killer = owner()
    try:
        killer.execute("COPY (SELECT 1) TO PROGRAM 'kill -KILL $PPID'")
    except psycopg.Error:
        pass   # the connection dies with its server process
    finally:
        killer.close()
    connect = connect or psycopg.connect
    deadline = time.monotonic() + wait
    time.sleep(1)
    while True:
        try:
            return connect(ready_dsn, autocommit=True, connect_timeout=3)
        except psycopg.OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.5)


def commit():
    """The commit the walk ran on, read from the repository itself."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                           capture_output=True, text=True, timeout=30)
        head = r.stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=REPO, capture_output=True, text=True, timeout=30).stdout
        return (head or "unknown (no git answer)") + (
            " (with uncommitted changes)" if dirty.strip() else "")
    except Exception as exc:  # noqa: BLE001 — the report says so
        return f"unknown ({type(exc).__name__})"


def issue_of(doc):
    """The owning issue an expected-failure mark names (`#NNN`), or None."""
    for line in (doc or "").splitlines():
        line = line.strip()
        if line.startswith("EXPECTED_FAILURE:"):
            for w in line.split():
                if w.startswith("#") and w[1:].rstrip(".,;:").isdigit():
                    return w.rstrip(".,;:")
    return None


#: The floors' own file, and the rows of its table (`| **AC-n** |`).
FLOORS = "exchange/MERGED_FLOORS_PROPOSAL.md"


def floors():
    """The acceptance floors, read from their own file: [(gate, line)]."""
    out = []
    try:
        with open(REPO / FLOORS, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                m = re.match(r"\|\s*\*\*(AC-\d+)", line)
                if m:
                    out.append((m.group(1), n))
    except FileNotFoundError:
        pass
    return out


def render(rows, screens, drafts, arrangement, logins_wrong, stand_ins,
           floor_state, unseen=None, uncounted=None):
    """The result: the commit, each step's row, each screen a person meets,
    the DRAFT sentences shown, the floors, the stand-ins, the counts, and
    one last line that says whether the walk is complete."""
    head = commit()
    out = ["# Completion walk (#640)", "", f"commit: {head}", "",
           f"arrangement: {arrangement}", "",
           "| step | what was driven, and where it was read | state | the "
           "new connections, asked at connect | the run's last word on it |",
           "|---|---|---|---|---|"]
    for step, what, state, logins, why in rows:
        out.append("| " + " | ".join(
            x.replace("|", "/").replace("\n", " ")
            for x in (step, what, state, logins, why)) + " |")
    out += ["", "## Where a person meets a screen (#640: 'reached by "
            "keyboard under the floor #454 sets, or listed as an act no "
            "screen offers')", "",
            "| step | screen or act | state |", "|---|---|---|"]
    out += [f"| {s} | {w} | {st} |" for s, w, st in screens]
    out += ["", "## Sentences shown to a person under the DRAFT mark "
            "(read off the served page)", ""]
    out += [f"- step {s}: {d}" for s, d in drafts] or ["- none"]
    flo = floors()
    out += ["", f"## The acceptance floors ({len(flo)} rows, read from "
            f"{FLOORS} at this commit)", "",
            "| floor | state |", "|---|---|"]
    out += [f"| {gate} ({FLOORS}:{line}) | {floor_state} |"
            for gate, line in flo]
    out += ["", "## Connections the product opened that were not the "
            "application's own login", ""]
    out += [f"- step {s}: {o} as {w}" for s, o, w in logins_wrong] or [
        "- none"]
    out += ["", "## Connections the database saw that neither the walk's "
            "own list nor the product's explains (its own count of logins, "
            "read at step 0 (end))", ""]
    if unseen is None:
        out += ["- not counted: step 0 (end) did not read the count"]
    else:
        out += [f"- server process {p} as {login} (superuser {sup}, "
                f"bypasses row security {byp}, application name {app!r})"
                for p, _start, login, sup, byp, app in unseen] or ["- none"]
    out += ["", "## Connections the two lists hold that the database never "
            "counted", ""]
    if uncounted is None:
        out += ["- not counted: step 0 (end) did not read the count"]
    else:
        out += [f"- server process {p} (started {s})"
                for p, s in uncounted] or ["- none"]
    out += ["", "## Stand-ins in use", ""]
    out += [f"- {s}" for s in stand_ins]
    counts = {}
    for _s, _w, state, _l, _y in rows:
        key = ("NOT BUILT" if state.startswith("NOT BUILT") else
               "CANNOT FAIL" if state.startswith("CANNOT FAIL") else
               "FAILED" if state.startswith("FAILED") else state)
        counts[key] = counts.get(key, 0) + 1
    unproved = sum(1 for *_x, st in screens if "NOT PROVED" in st)
    floors_open = 0 if floor_state == "WALKED" else len(flo)
    out += ["", "counts: " + ", ".join(
        f"{k} {v}" for k, v in sorted(counts.items()))
        + f"; screens NOT PROVED (keyboard reach) {unproved}; floor rows NOT "
        f"BUILT {floors_open}"]
    gaps = sum(v for k, v in counts.items()
               if k not in ("WALKED", "REFUSED AS EXPECTED"))
    unseen_n = "uncounted" if unseen is None else len(unseen)
    uncounted_n = "uncounted" if uncounted is None else len(uncounted)
    if (gaps or unproved or floors_open or logins_wrong or unseen is None
            or unseen or uncounted is None or uncounted):
        out.append(f"complete: NO ({gaps} steps not walked, {unproved} "
                   "screens whose keyboard reach is not proved (no step "
                   f"proves it yet: #590, floor #454), {floors_open} floor "
                   f"rows not printed by their program, {len(logins_wrong)} "
                   "connections not on the application's login, "
                   f"{unseen_n} logins the database counted that neither "
                   f"list explains, {uncounted_n} listed connections the "
                   "database never counted)")
    else:
        out.append("complete: yes")
    return "\n".join(out) + "\n", head


def write(text, head):
    """Print the result; also keep it as a file when `WALK_REPORT` names
    one (a path ending in .md) or a folder (the file is then
    `completion-walk-<commit>.md` in it)."""
    print("\n" + text, flush=True)
    where = os.environ.get("WALK_REPORT")
    if not where:
        return None
    if not where.endswith(".md"):
        os.makedirs(where, exist_ok=True)
        where = os.path.join(where, f"completion-walk-{head.split()[0]}.md")
    with open(where, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"completion walk: the result is kept at {where}", flush=True)
    return where
