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
_REGEX_KEYWORDS = frozenset({
    "return", "case", "throw", "in", "of", "typeof", "void", "delete",
    "new", "yield", "await", "else", "do",
})
_REGEX_LEAD_CHARS = set("([{,;:!=?&|^~+-%*")


def _prev_token_before(chars, i):
    """Return `(idx, ch, word)` for the last non-whitespace char/identifier
    before index `i` in `chars`."""
    j = i - 1
    while j >= 0 and chars[j] in " \t\r\n":
        j -= 1
    if j < 0:
        return -1, "", ""
    ch = chars[j]
    if ch.isalnum() or ch in "_$":
        k = j
        while k > 0 and (chars[k - 1].isalnum() or chars[k - 1] in "_$"):
            k -= 1
        return j, ch, "".join(chars[k:j + 1])
    return j, ch, ""


def _can_start_regex(code, text, i):
    """Whether `/` at `i` (not `//` or `/*`) can begin a JS regex literal."""
    n = len(text)
    if i + 1 < n and text[i + 1] == ">":
        return False
    j, ch, word = _prev_token_before(code, i)
    if j < 0:
        return True
    if ch == "<":
        if i + 1 < n and (text[i + 1].isalpha() or text[i + 1] == ">"):
            return False
        return True
    if ch == ">":
        return j > 0 and code[j - 1] == "="  # `=>`
    if ch in _REGEX_LEAD_CHARS:
        return True
    return word in _REGEX_KEYWORDS


def _can_start_jsx(code, text, i):
    """Whether `<` at `i` in JS mode begins a JSX opening tag or fragment."""
    n = len(text)
    if i + 1 >= n:
        return False
    j, ch, word = _prev_token_before(code, i)
    expr_pos = (
        j < 0
        or ch in "(,=?&|[:!;"
        or (ch == ">" and j > 0 and code[j - 1] == "=")
        or word in ("return", "case", "else", "yield", "await", "default")
    )
    if not expr_pos:
        return False
    if text[i:i + 2] == "<>":
        return True
    m = re.match(r"<([A-Za-z_][\w.]*)(?=[\s/<>])", text[i:])
    if not m:
        return False
    rest = text[i + m.end():]
    # Reject TS generic parameter lists: `<T,>`, `<T extends ...>`, `<T>(`
    if re.match(r"\s*,\s*>", rest) or re.match(r"\s+extends\b", rest) or \
            re.match(r">\s*\(", rest):
        return False
    return True


def _scan(text):
    """Iterative JS/TS/JSX lexer returning `(code, masked, lits)`:
    - `code`: source with comments, regex interiors, and JSX prose text
      blanked to spaces (preserving newlines).
    - `masked`: `code` with string interiors and static template segments
      blanked to spaces (preserving `${...}` expressions as live code).
    - `lits`: `[(start, end, value)]` for every string and template literal
      in JS/JSX attribute/expression positions (templates have `${...}`
      replaced by `{}`)."""
    n = len(text)
    code = list(text)
    masked = list(text)
    lits = []

    def blank_both(a, b):
        for k in range(a, b):
            if code[k] not in "\r\n":
                code[k] = " "
                masked[k] = " "

    def blank_masked(a, b):
        for k in range(a, b):
            if masked[k] not in "\r\n":
                masked[k] = " "

    # Explicit mode stack (zero recursion):
    #   ["js", brace_depth]
    #   ["tmpl", start, out_parts, seg_start]
    #   ["jsx_tag", tag_name]
    #   ["jsx_children", tag_name]
    modes = [["js", 0]]
    i = 0
    while i < n:
        top = modes[-1]
        kind = top[0]
        c = text[i]

        if kind == "tmpl":
            if c == "\\":
                if i + 1 < n:
                    top[2].append(text[i:i + 2])
                    i += 2
                else:
                    i += 1
            elif c == "`":
                blank_masked(top[3], i)
                lits.append((top[1], i + 1, "".join(top[2])))
                modes.pop()
                i += 1
            elif c == "$" and i + 1 < n and text[i + 1] == "{":
                blank_masked(top[3], i)
                top[2].append("{}")
                modes.append(["js", 0])
                i += 2
            else:
                top[2].append(c)
                i += 1
            continue

        if kind == "jsx_children":
            if c == "{":
                modes.append(["js", 0])
                i += 1
            elif c == "<" and i + 1 < n and text[i + 1] == "/":
                j = text.find(">", i + 2)
                if j < 0:
                    i = n
                else:
                    modes.pop()
                    i = j + 1
            elif c == "<":
                if text[i:i + 2] == "<>":
                    modes.append(["jsx_children", ""])
                    i += 2
                else:
                    m = re.match(r"<([A-Za-z_][\w.]*)(?=[\s/<>])", text[i:])
                    if m:
                        modes.append(["jsx_tag", m.group(1)])
                        i += m.end()
                    else:
                        blank_both(i, i + 1)
                        i += 1
            else:
                blank_both(i, i + 1)
                i += 1
            continue

        if kind == "jsx_tag":
            if c == "/" and i + 1 < n and text[i + 1] == "/":
                j = text.find("\n", i)
                j = n if j < 0 else j
                blank_both(i, j)
                i = j
            elif c == "/" and i + 1 < n and text[i + 1] == "*":
                j = text.find("*/", i + 2)
                j = n if j < 0 else j + 2
                blank_both(i, j)
                i = j
            elif c in "'\"":
                j = i + 1
                while j < n and text[j] != c and text[j] != "\n":
                    j += 2 if text[j] == "\\" else 1
                end = min(n, j + 1)
                lits.append((i, end, text[i + 1:j]))
                blank_masked(i + 1, j)
                i = end
            elif c == "{":
                modes.append(["js", 0])
                i += 1
            elif c == "<":
                # Generic type arguments on JSX component `<Comp<T> ...>`
                depth, j = 1, i + 1
                while j < n and depth > 0:
                    if text[j] == "<":
                        depth += 1
                    elif text[j] == ">":
                        if not (j > 0 and text[j - 1] == "="):
                            depth -= 1
                    j += 1
                i = j
            elif c == "/" and i + 1 < n and text[i + 1] == ">":
                modes.pop()
                i += 2
            elif c == ">":
                top[0] = "jsx_children"
                i += 1
            else:
                i += 1
            continue

        # kind == "js"
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank_both(i, j)
            i = j
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank_both(i, j)
            i = j
        elif c == "/" and _can_start_regex(code, text, i):
            j, in_class, closed = i + 1, False, False
            while j < n and text[j] != "\n":
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "[":
                    in_class = True
                elif text[j] == "]":
                    in_class = False
                elif text[j] == "/" and not in_class:
                    closed = True
                    break
                j += 1
            if closed:
                blank_both(i + 1, j)
                j += 1
                while j < n and text[j].isalpha():
                    j += 1
                i = j
            else:
                i += 1
        elif c in "'\"":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            end = min(n, j + 1)
            lits.append((i, end, text[i + 1:j]))
            blank_masked(i + 1, j)
            i = end
        elif c == "`":
            modes.append(["tmpl", i, [], i + 1])
            i += 1
        elif c == "{":
            top[1] += 1
            i += 1
        elif c == "}":
            if top[1] > 0:
                top[1] -= 1
                i += 1
            elif len(modes) > 1:
                modes.pop()
                if modes[-1][0] == "tmpl":
                    modes[-1][3] = i + 1
                i += 1
            else:
                i += 1
        elif c == "<" and _can_start_jsx(code, text, i):
            if text[i:i + 2] == "<>":
                modes.append(["jsx_children", ""])
                i += 2
            else:
                m = re.match(r"<([A-Za-z_][\w.]*)(?=[\s/<>])", text[i:])
                modes.append(["jsx_tag", m.group(1)])
                i += m.end()
        else:
            i += 1

    return "".join(code), "".join(masked), lits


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


def _matching_back(masked, at, open_ch, close_ch):
    """Index of `open_ch` matching `masked[at] == close_ch` backwards, or -1."""
    depth = 0
    for j in range(at, -1, -1):
        if masked[j] == close_ch:
            depth += 1
        elif masked[j] == open_ch:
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


def _find_jsx_element_end(masked, start):
    """Span end (exclusive) of a JSX element starting at `<` (`masked[start]`),
    tracking nested JSX elements and `{...}` expressions iteratively."""
    n = len(masked)
    i = start
    jsx_depth = 0
    in_tag = False
    is_closing_tag = False
    paren = brace = bracket = 0
    while i < n:
        ch = masked[i]
        if ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif brace == 0 and paren == 0 and bracket == 0:
            if not in_tag:
                if ch == "<":
                    if masked[i:i + 2] == "</":
                        in_tag = True
                        is_closing_tag = True
                        i += 2
                        continue
                    if masked[i:i + 2] == "<>":
                        jsx_depth += 1
                        i += 2
                        continue
                    in_tag = True
                    is_closing_tag = False
            else:
                if ch == "<" and not is_closing_tag:
                    gclose = _matching_angle(masked, i)
                    if gclose >= 0:
                        i = gclose + 1
                        continue
                if ch == "/" and i + 1 < n and masked[i + 1] == ">" and \
                        not is_closing_tag:
                    in_tag = False
                    i += 2
                    if jsx_depth == 0:
                        return i
                    continue
                if ch == ">":
                    in_tag = False
                    if is_closing_tag:
                        jsx_depth -= 1
                        if jsx_depth <= 0:
                            return i + 1
                    else:
                        jsx_depth += 1
        i += 1
    return n


def _find_expr_body(masked, bstart):
    """Span `(bstart, bend)` of a concise expression-body arrow function."""
    n = len(masked)
    if masked[bstart] == "(":
        end = _matching(masked, bstart, "(", ")")
        return (bstart, end + 1) if end >= 0 else (-1, -1)
    if masked[bstart] == "<":
        return bstart, _find_jsx_element_end(masked, bstart)
    i = bstart
    paren = brace = bracket = 0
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
            if ch == ";" or ch == ",":
                return bstart, i
            if ch == "\n":
                rest = masked[i + 1:].lstrip(" \t")
                if not rest or not rest.startswith(
                        ("?", ":", ".", "&&", "||", "??", "+", "=>")):
                    return bstart, i
        i += 1
    return bstart, n


def _functions_and_scopes(masked):
    """Find all named functions/components AND anonymous functions/arrows
    in `masked`, returning `(named_funcs, all_func_scopes)`:
    - `named_funcs`: `[(name, params_text, bstart, bend, decl_pos)]`
    - `all_func_scopes`: `[(bstart, bend, params_text)]` (deduplicated by
      `(bstart, bend)`)."""
    named = []
    seen_spans = {}

    def record(name, params, bstart, bend, decl_pos=None):
        if bstart < 0 or bend < bstart:
            return
        span = (bstart, bend)
        if span not in seen_spans:
            seen_spans[span] = params
        if name is not None:
            named.append((name, params, bstart, bend, decl_pos))

    # 1. `function [Name][<T>](params)[: Ret] { ... }` (named and anonymous)
    for m in re.finditer(r"\bfunction\b(?:\s+([A-Za-z_]\w*))?\s*([<(])",
                         masked):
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
            record(m.group(1), masked[idx + 1:pclose], bstart, bend, m.start())

    # 2. Named arrow functions:
    #    `const|let|var Name [: Type] = [async] [<T>] (params) [: Ret] => body`
    #    and single-param `const|let|var Name [: Type] = [async] ident => body`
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
        if i < n and masked[i] == "(":
            pclose = _matching(masked, i, "(", ")")
            if pclose < 0:
                continue
            after_arrow = _find_arrow(masked, pclose + 1)
            if after_arrow < 0:
                continue
            params = masked[i + 1:pclose]
        else:
            sm = re.match(r"([A-Za-z_]\w*)\s*=>", masked[i:])
            if not sm:
                continue
            params = sm.group(1)
            after_arrow = i + sm.end()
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
            record(m.group(1), params, bstart, bend, m.start())

    # 3. Anonymous arrow functions: `(...) [: Ret] => body` and `ident => body`
    n = len(masked)
    for m in re.finditer(r"=>", masked):
        arrow_pos = m.start()
        j = arrow_pos - 1
        while j >= 0 and masked[j] in " \t\r\n":
            j -= 1
        if j < 0:
            continue
        params = None
        if masked[j] == ")":
            popen = _matching_back(masked, j, "(", ")")
            if popen >= 0:
                params = masked[popen + 1:j]
        elif masked[j].isalnum() or masked[j] in "_$":
            # Could be `ident =>` or `(...) : RetType =>`
            k = j
            while k > 0 and (masked[k - 1].isalnum() or masked[k - 1] in "_$"):
                k -= 1
            # Check if preceded by `:` (return type of a parenthesized arrow)
            prev_i = k - 1
            while prev_i >= 0 and masked[prev_i] in " \t\r\n":
                prev_i -= 1
            if prev_i >= 0 and masked[prev_i] == ":":
                p_end = prev_i - 1
                while p_end >= 0 and masked[p_end] in " \t\r\n":
                    p_end -= 1
                if p_end >= 0 and masked[p_end] == ")":
                    popen = _matching_back(masked, p_end, "(", ")")
                    if popen >= 0:
                        params = masked[popen + 1:p_end]
            else:
                ident = masked[k:j + 1]
                if ident not in ("return", "async", "type", "interface"):
                    params = ident
        if params is None:
            continue
        bstart = m.end()
        while bstart < n and masked[bstart] in " \t\r\n":
            bstart += 1
        if bstart >= n:
            continue
        if masked[bstart] == "{":
            bend = _matching(masked, bstart, "{", "}")
        else:
            bstart, bend = _find_expr_body(masked, bstart)
        if bstart >= 0 and bend >= bstart:
            record(None, params, bstart, bend)

    return named, [(b, e, p) for (b, e), p in seen_spans.items()]


def _binding_names(pattern):
    """Strictly iterative extraction of bound identifier names in a JS/TS
    destructuring or identifier pattern (safe at arbitrary nesting depth)."""
    names = set()
    work = [pattern]
    while work:
        s = work.pop().strip()
        if not s:
            continue
        if s.startswith("..."):
            s = s[3:].strip()
        if s.startswith("{"):
            end = _matching(s, 0, "{", "}")
            if end < 0:
                continue
            for entry in _split_top_level(s[1:end], ","):
                e = entry.strip()
                if not e:
                    continue
                if e.startswith("..."):
                    work.append(e[3:])
                    continue
                e = _split_top_level(e, "=")[0].strip()
                colon_parts = _split_top_level(e, ":")
                if len(colon_parts) >= 2:
                    work.append(":".join(colon_parts[1:]))
                else:
                    m = re.match(r"([A-Za-z_]\w*)$", e)
                    if m:
                        names.add(m.group(1))
        elif s.startswith("["):
            end = _matching(s, 0, "[", "]")
            if end < 0:
                continue
            for entry in _split_top_level(s[1:end], ","):
                e = _split_top_level(entry.strip(), "=")[0].strip()
                if e:
                    work.append(e)
        else:
            m = re.match(r"([A-Za-z_]\w*)\b", s)
            if m:
                names.add(m.group(1))
    return names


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


def _url_prop_name(params):
    """Return `(local_name, prop_is_obj)` for a component's top-level `url`
    prop:
    - Destructured `{ ..., url, ... }` or `{ url: alias }` -> `(alias, False)`
    - Non-destructured `props` -> `("props", True)` (referenced as `props.url`)
    - Ignores nested destructuring such as `{ cfg: { url } }` -> `(None, False)`."""
    s = params.lstrip()
    if s.startswith("{"):
        end = _matching(s, 0, "{", "}")
        if end < 0:
            return None, False
        for entry in _split_top_level(s[1:end], ","):
            e = _split_top_level(entry.strip(), "=")[0].strip()
            m = re.match(r"^url(?:\s*:\s*([A-Za-z_]\w*))?$", e)
            if m:
                return (m.group(1) or "url"), False
        return None, False
    m = re.match(r"([A-Za-z_]\w*)\b", s)
    if m:
        return m.group(1), True
    return None, False


def _is_member_access(masked, pos):
    """Whether the identifier at `pos` is a property access (`obj.name`,
    `obj . name`, `obj?.name`, `obj?. name`)."""
    j = pos - 1
    while j >= 0 and masked[j] in " \t\r\n":
        j -= 1
    return j >= 0 and masked[j] == "."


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
    expressions inside `{...}`), return `(tag, attr, is_expr)`; else None.
    Preserves hyphenated names like `data-url` verbatim."""
    before = masked[:start].rstrip()
    m = re.search(r"(?<![A-Za-z0-9_$-])([A-Za-z_][A-Za-z0-9_$-]*)\s*=$",
                  before)
    if m and not re.search(r"\b(?:const|let|var)\s+[A-Za-z_]\w*\s*=$",
                           before):
        tag = _jsx_tag_before(masked, m.start(1))
        if tag:
            return tag, m.group(1), False
    j = start - 1
    brace = paren = bracket = 0
    while j >= 0:
        ch = masked[j]
        if ch == "}":
            brace += 1
        elif ch == "{":
            if brace == 0:
                pre = masked[:j].rstrip()
                m = re.search(
                    r"(?<![A-Za-z0-9_$-])([A-Za-z_][A-Za-z0-9_$-]*)\s*=$",
                    pre)
                if m and not re.search(
                        r"\b(?:const|let|var)\s+[A-Za-z_]\w*\s*=$", pre):
                    tag = _jsx_tag_before(masked, m.start(1))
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
        elif brace == 0 and paren == 0 and bracket == 0 and ch == ";":
            return None
        j -= 1
    return None


def _is_comparison_or_condition(masked, start, end):
    """Whether the literal at `(start, end)` is an operand of a comparison
    (`===`, `!==`, `==`, `!=`, `<`, `<=`, `>`, `>=`) or sits inside the
    condition before `?` of a ternary expression."""
    before = masked[:start].rstrip()
    if before.endswith(("===", "!==", "==", "!=", "<=", ">=")):
        return True
    if before.endswith(("<", ">")) and not before.endswith("=>"):
        return True
    after = masked[end:].lstrip()
    if after.startswith(("===", "!==", "==", "!=", "<=", ">=")):
        return True
    if after.startswith(("<", ">")):
        return True
    # Walk forward at depth 0: if `?` (not `?.` or `??`) precedes `:`, `;`,
    # `}`, `)`, `,`, then this literal sits in a ternary condition.
    j, n = end, len(masked)
    paren = brace = bracket = 0
    while j < n:
        ch = masked[j]
        if ch == "(":
            paren += 1
        elif ch == ")":
            if paren == 0:
                return False
            paren -= 1
        elif ch == "{":
            brace += 1
        elif ch == "}":
            if brace == 0:
                return False
            brace -= 1
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            if bracket == 0:
                return False
            bracket -= 1
        elif paren == 0 and brace == 0 and bracket == 0:
            if ch in ":;,":
                return False
            if ch == "?" and (j + 1 >= n or masked[j + 1] not in ".?"):
                return True
        j += 1
    return False


def _is_assignment_rhs(masked, eq_end, lit_start):
    """Whether `masked[eq_end:lit_start]` stays strictly inside the RHS
    expression of a `const|let|var name [: Type] = ...` assignment (allowing
    balanced `${...}` inside an earlier template branch, rejecting `;`, JSX
    tags `<`, non-template `{`/`}`, and statement-ending line breaks)."""
    between = masked[eq_end:lit_start]
    brace = 0
    for idx, ch in enumerate(between):
        if ch == "{":
            if idx > 0 and between[idx - 1] == "$":
                brace += 1
            else:
                return False
        elif ch == "}":
            if brace == 0:
                return False
            brace -= 1
        elif brace == 0 and ch in ";<":
            return False
    if brace != 0:
        return False
    lines = between.splitlines()
    if len(lines) > 1:
        cont_end = ("=", "?", ":", "+", "(", ",", "&&", "||", "??")
        cont_start = ("?", ":", "+", "&&", "||", "??", ".")
        for idx in range(len(lines) - 1):
            prev_ln = lines[idx].rstrip()
            next_ln = lines[idx + 1].lstrip()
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


def _find_var_decls(masked, start, end):
    """Find every `const|let|var <pattern> [: Type] =` declaration directly
    starting in `masked[start:end]`: `[(names_set, decl_pos, eq_end, is_simple_name)]`."""
    decls = []
    chunk = masked[start:end]
    for m in re.finditer(r"\b(?:const|let|var)\s+", chunk):
        i = start + m.end()
        while i < end and masked[i] in " \t\r\n":
            i += 1
        if i >= end:
            continue
        simple_name = None
        if masked[i] == "{":
            close = _matching(masked, i, "{", "}")
            if close < 0 or close >= end:
                continue
            names = _binding_names(masked[i:close + 1])
            i = close + 1
        elif masked[i] == "[":
            close = _matching(masked, i, "[", "]")
            if close < 0 or close >= end:
                continue
            names = _binding_names(masked[i:close + 1])
            i = close + 1
        else:
            im = re.match(r"([A-Za-z_]\w*)\b", masked[i:end])
            if not im:
                continue
            simple_name = im.group(1)
            names = {simple_name}
            i += im.end()
        while i < end and masked[i] in " \t\r\n":
            i += 1
        if i < end and masked[i] == ":":
            eq = _skip_type(masked, i + 1, "=")
            if eq < 0 or eq >= end:
                continue
            i = eq
        if i < end and masked[i] == "=" and (
                i + 1 >= end or masked[i + 1] not in "=>"):
            decls.append((names, start + m.start(), i + 1, simple_name))
    return decls


def screen_calls(text):
    """What a screen's source CALLS: [(method, url template)], read from its
    code with comments, regex interiors, and JSX prose text removed. A literal
    is a call only where it is one: the first argument of `fetch(` or of a
    lexically resolved function/hook of the file that fetches its `url`
    parameter (its method read from the masked options object); a `url` JSX
    prop passed to a component of the file that receives and lexically
    fetches that exact `url` prop (never `data-url` or shadowed inner `url`);
    an `href={...}` link (GET); or a literal assigned to a lexically scoped
    variable (with optional TypeScript type annotation) that a fetch in that
    same lexical binding consumes. Method calls (`obj.fetch`, `obj. fetch`,
    `obj?.fetch`) and comparison/condition operands are never counted."""
    code, masked, lits = _scan(text)

    def method_after(at):
        """The HTTP method of the `fetch(url, options)` whose first argument
        ends at `at`, parsed strictly on `masked` (so strings/parens inside
        `headers` never misclassify the method)."""
        depth, j = 0, at
        n = len(masked)
        while j < n:
            ch = masked[j]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0:
                    break
                depth -= 1
            j += 1
        # Find the options object `{ ... }` at call-argument depth 0 after `,`
        opt_start = -1
        d = 0
        for k in range(at, j):
            ch = masked[k]
            if ch == "{" and d == 0:
                opt_start = k
                break
            if ch in "([{":
                d += 1
            elif ch in ")]}":
                d = max(0, d - 1)
        if opt_start < 0:
            return "GET"
        opt_end = _matching(masked, opt_start, "{", "}")
        if opt_end < 0 or opt_end > j:
            return "GET"
        # Scan top-level properties of the options object (brace depth 0
        # inside `{ ... }`) for `method: '...'` / `"method": "..."` / `` `...` ``
        inner_masked = masked[opt_start + 1:opt_end]
        for entry_pos, entry in _top_level_entries(inner_masked):
            raw_entry = code[opt_start + 1 + entry_pos:
                             opt_start + 1 + entry_pos + len(entry)]
            mm = re.match(r"""\s*(?:method|(['"])method\1)\s*:\s*(['"`])""",
                          raw_entry)
            if mm:
                q_abs = opt_start + 1 + entry_pos + mm.start(2)
                q_ch = code[q_abs]
                q_end = code.find(q_ch, q_abs + 1, opt_end)
                if q_end > q_abs:
                    raw_val = code[q_abs + 1:q_end]
                    if q_ch == "`" and "${" in raw_val:
                        continue
                    val = raw_val.strip()
                    if re.fullmatch(r"[A-Z]+", val):
                        return val
        return "GET"

    def _top_level_entries(s):
        """Yield `(offset, entry_str)` for top-level comma-separated entries
        in `s` (iterative)."""
        out, start = [], 0
        paren = brace = bracket = 0
        for idx, ch in enumerate(s):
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
            elif ch == "," and paren == 0 and brace == 0 and bracket == 0:
                out.append((start, s[start:idx]))
                start = idx + 1
        out.append((start, s[start:]))
        return out

    # ── 1. Build iterative lexical scope tree (module + functions + blocks) ──
    named_funcs, func_scopes = _functions_and_scopes(masked)
    scopes = [{"start": 0, "end": len(masked), "kind": "module",
               "params": set(), "locals": set(), "decls": []}]
    func_scope_by_span = {}
    for b, e, ptext in func_scopes:
        sid = len(scopes)
        scopes.append({"start": b, "end": e, "kind": "func",
                       "params": _param_names(ptext), "locals": set(),
                       "decls": []})
        func_scope_by_span[(b, e)] = sid

    # Add `{ ... }` statement block scopes that contain `const|let|var`
    block_scope_by_span = {}

    def ensure_block_scope(b, e, extra_locals=()):
        if (b, e) in func_scope_by_span:
            scopes[func_scope_by_span[(b, e)]]["locals"] |= set(extra_locals)
            return
        if (b, e) in block_scope_by_span:
            scopes[block_scope_by_span[(b, e)]]["locals"] |= set(extra_locals)
            return
        sid = len(scopes)
        scopes.append({"start": b, "end": e, "kind": "block",
                       "params": set(), "locals": set(extra_locals),
                       "decls": []})
        block_scope_by_span[(b, e)] = sid

    brace_stack = []
    for idx, ch in enumerate(masked):
        if ch == "{":
            brace_stack.append(idx)
        elif ch == "}" and brace_stack:
            b = brace_stack.pop()
            if (b, idx) in func_scope_by_span:
                continue
            if re.search(r"\b(?:const|let|var)\b", masked[b + 1:idx]):
                ensure_block_scope(b, idx)

    # Add `for (const|let|var ...)` loop scopes (braced or braceless body)
    n_masked = len(masked)
    for m in re.finditer(r"\bfor\s*(?:await\s+)?\(", masked):
        hclose = _matching(masked, m.end() - 1, "(", ")")
        if hclose < 0:
            continue
        header = masked[m.end():hclose]
        dm = re.match(r"\s*(?:const|let|var)\s+", header)
        if not dm:
            continue
        hpos = dm.end()
        while hpos < len(header) and header[hpos] in " \t\r\n":
            hpos += 1
        if hpos >= len(header):
            continue
        if header[hpos] == "{":
            pend = _matching(header, hpos, "{", "}")
            pat = header[hpos:pend + 1] if pend >= 0 else ""
        elif header[hpos] == "[":
            pend = _matching(header, hpos, "[", "]")
            pat = header[hpos:pend + 1] if pend >= 0 else ""
        else:
            im = re.match(r"([A-Za-z_]\w*)\b", header[hpos:])
            pat = im.group(1) if im else ""
        loop_vars = _binding_names(pat)
        if not loop_vars:
            continue
        bstart = hclose + 1
        while bstart < n_masked and masked[bstart] in " \t\r\n":
            bstart += 1
        if bstart >= n_masked:
            continue
        if masked[bstart] == "{":
            bend = _matching(masked, bstart, "{", "}")
            if bend >= 0:
                ensure_block_scope(bstart, bend, loop_vars)
        else:
            # Braceless single-statement loop body
            p = b = k = 0
            bend = bstart
            while bend < n_masked:
                ch = masked[bend]
                if ch == "(":
                    p += 1
                elif ch == ")":
                    p = max(0, p - 1)
                elif ch == "{":
                    b += 1
                elif ch == "}":
                    if b == 0:
                        break
                    b -= 1
                elif ch == "[":
                    k += 1
                elif ch == "]":
                    k = max(0, k - 1)
                elif p == 0 and b == 0 and k == 0 and ch in ";\n":
                    break
                bend += 1
            if bend > bstart:
                ensure_block_scope(bstart, bend, loop_vars)

    # Add `catch (param) { ... }` block scopes
    for m in re.finditer(r"\bcatch\s*\(", masked):
        pclose = _matching(masked, m.end() - 1, "(", ")")
        if pclose < 0:
            continue
        catch_vars = _param_names(masked[m.end():pclose])
        if not catch_vars:
            continue
        bstart = pclose + 1
        while bstart < n_masked and masked[bstart] in " \t\r\n":
            bstart += 1
        if bstart < n_masked and masked[bstart] == "{":
            bend = _matching(masked, bstart, "{", "}")
            if bend >= 0:
                ensure_block_scope(bstart, bend, catch_vars)

    # Compute parent / children links iteratively (smallest enclosing span)
    n_scopes = len(scopes)
    parent = {0: None}
    children = {i: [] for i in range(n_scopes)}
    for i in range(1, n_scopes):
        bi, ei = scopes[i]["start"], scopes[i]["end"]
        best, best_len = 0, len(masked) + 1
        for j in range(n_scopes):
            if i == j:
                continue
            bj, ej = scopes[j]["start"], scopes[j]["end"]
            if bj <= bi and ei <= ej and (ej - bj) < best_len:
                if bj == bi and ej == ei and j > i:
                    continue
                best, best_len = j, ej - bj
        parent[i] = best
        children[best].append(i)

    def enclosing_scope(pos):
        best, best_len = 0, len(masked) + 1
        for i, sc in enumerate(scopes):
            if sc["start"] <= pos < sc["end"] and \
                    (sc["end"] - sc["start"]) < best_len:
                best, best_len = i, sc["end"] - sc["start"]
        return best

    # Populate each scope's own local declarations (masking child scopes)
    def scope_own_masked(sid):
        b, e = scopes[sid]["start"], scopes[sid]["end"]
        buf = list(masked[b:e])
        for c in children[sid]:
            cb, ce = scopes[c]["start"], scopes[c]["end"]
            for k in range(max(0, cb - b), min(len(buf), ce - b)):
                if buf[k] not in "\r\n":
                    buf[k] = " "
        return "".join(buf)

    read_bindings = set()  # (scope_id, var_name) bound to useConsoleRead()
    for sid in range(n_scopes):
        b = scopes[sid]["start"]
        own = scope_own_masked(sid)
        decls = _find_var_decls(own, 0, len(own))
        for names, dpos, eq_end, simple in decls:
            scopes[sid]["locals"] |= names
            abs_dpos = b + dpos
            abs_eq_end = b + eq_end
            scopes[sid]["decls"].append((names, abs_dpos, abs_eq_end, simple))
            if simple and re.match(r"\s*useConsoleRead\(\s*\)",
                                   own[eq_end:]):
                read_bindings.add((sid, simple))

    # Also register named function declarations in their enclosing scope
    func_bindings = {}  # (enclosing_scope_id, name) -> func_scope_id
    named_func_info = []  # (name, params, bstart, bend, func_sid, decl_sid)
    for name, params, bstart, bend, decl_pos in named_funcs:
        fsid = func_scope_by_span[(bstart, bend)]
        dsid = enclosing_scope(decl_pos if decl_pos is not None else bstart)
        scopes[dsid]["locals"].add(name)
        func_bindings[(dsid, name)] = fsid
        named_func_info.append((name, params, bstart, bend, fsid, dsid))

    def resolve(name, pos):
        """Resolve identifier `name` at `pos` to `(decl_scope_id, kind)`
        where `kind` is `'param'` or `'local'`, or `None` if free/global."""
        s = enclosing_scope(pos)
        while s is not None:
            if name in scopes[s]["params"]:
                return s, "param"
            if name in scopes[s]["locals"]:
                return s, "local"
            s = parent[s]
        return None

    def is_global_fetch(pos):
        return (not _is_member_access(masked, pos)
                and resolve("fetch", pos) is None)

    def is_read_hook(name, pos):
        if _is_member_access(masked, pos):
            return False
        res = resolve(name, pos)
        return res is not None and res[1] == "local" and \
            (res[0], name) in read_bindings

    # ── 2. Identify fetching helpers (lexically scoped) ─────────────────────
    helpers = {}  # (decl_sid, name) -> method
    for name, params, bstart, bend, fsid, dsid in named_func_info:
        if not re.match(r"\s*url\b", params) or "url" not in scopes[fsid]["params"]:
            continue
        body = masked[bstart:bend]
        found_method = None
        for fm in re.finditer(r"\bfetch\(\s*url\s*([,)])", body):
            fpos = bstart + fm.start()
            upos = bstart + fm.start() + fm.group(0).index("url")
            if is_global_fetch(fpos) and resolve("url", upos) == (fsid, "param"):
                found_method = (method_after(bstart + fm.end() - 1)
                                if fm.group(1) == "," else "GET")
                break
        if found_method is None:
            for rm in re.finditer(r"\b([A-Za-z_]\w*)\(\s*url\s*[,)]", body):
                rpos = bstart + rm.start(1)
                upos = bstart + rm.end(1) + rm.group(0)[len(rm.group(1)):].index("url")
                if is_read_hook(rm.group(1), rpos) and \
                        resolve("url", upos) == (fsid, "param"):
                    found_method = "GET"
                    break
        if found_method:
            helpers[(dsid, name)] = found_method

    def helper_method(name, pos):
        if _is_member_access(masked, pos):
            return None
        res = resolve(name, pos)
        if res is not None and res[1] == "local":
            return helpers.get((res[0], name))
        return None

    # ── 3. Identify components that lexically fetch their own `url` prop ────
    url_components = {}  # (decl_sid, comp_name) -> method
    comp_candidates = []
    for name, params, bstart, bend, fsid, dsid in named_func_info:
        if not name[0].isupper():
            continue
        local_name, is_props_obj = _url_prop_name(params)
        if not local_name or local_name not in scopes[fsid]["params"]:
            continue
        comp_candidates.append(
            (name, local_name, is_props_obj, bstart, bend, fsid, dsid))
        arg_pat = (rf"\b{re.escape(local_name)}\s*\.\s*url\b"
                   if is_props_obj else rf"\b{re.escape(local_name)}\b")
        body = masked[bstart:bend]
        found_method = None
        for fm in re.finditer(rf"\bfetch\(\s*({arg_pat})\s*([,)])", body):
            fpos = bstart + fm.start()
            ref_pos = bstart + fm.start(1)
            if is_global_fetch(fpos) and \
                    resolve(local_name, ref_pos) == (fsid, "param"):
                found_method = (method_after(bstart + fm.end() - 1)
                                if fm.group(2) == "," else "GET")
                break
        if found_method is None:
            for cm in re.finditer(
                    rf"\b([A-Za-z_]\w*)\(\s*({arg_pat})\s*[,)]", body):
                cpos = bstart + cm.start(1)
                ref_pos = bstart + cm.start(2)
                if resolve(local_name, ref_pos) != (fsid, "param"):
                    continue
                if is_read_hook(cm.group(1), cpos):
                    found_method = "GET"
                    break
                hm = helper_method(cm.group(1), cpos)
                if hm:
                    found_method = hm
                    break
        if found_method:
            url_components[(dsid, name)] = found_method

    def component_method(tag, pos):
        if not tag or not tag[0].isupper():
            return None
        res = resolve(tag, pos)
        if res is not None and res[1] == "local":
            return url_components.get((res[0], tag))
        return None

    # Propagate components that forward their own `url` prop via `url={...}`
    # (never `data-url={...}`) to a fetching child component
    changed = True
    while changed:
        changed = False
        for name, local_name, is_props_obj, bstart, bend, fsid, dsid in \
                comp_candidates:
            if (dsid, name) in url_components:
                continue
            arg_pat = (rf"\b{re.escape(local_name)}\s*\.\s*url\b"
                       if is_props_obj else rf"\b{re.escape(local_name)}\b")
            body = masked[bstart:bend]
            for pm in re.finditer(
                    rf"(?<![A-Za-z0-9_$-])url\s*=\s*\{{\s*({arg_pat})\s*\}}",
                    body):
                prop_abs = bstart + pm.start()
                ref_abs = bstart + pm.start(1)
                if resolve(local_name, ref_abs) != (fsid, "param"):
                    continue
                tag = _jsx_tag_before(masked, prop_abs)
                cm = component_method(tag, prop_abs)
                if cm:
                    url_components[(dsid, name)] = cm
                    changed = True
                    break

    # ── 4. Collect fetched local bindings `(decl_scope_id, var_name) -> method`
    fetched_bindings = {}

    def note_var_fetch(var_name, ref_pos, method):
        res = resolve(var_name, ref_pos)
        if res is not None and res[1] == "local":
            fetched_bindings[(res[0], var_name)] = method

    # Direct `fetch(var, ...)`, `read(var)`, `helper(var)` across masked
    for m in re.finditer(r"\b([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*([,)])",
                         masked):
        callee, arg, sep = m.group(1), m.group(2), m.group(3)
        cpos, apos = m.start(1), m.start(2)
        if callee == "fetch" and is_global_fetch(cpos):
            meth = method_after(m.end() - 1) if sep == "," else "GET"
            note_var_fetch(arg, apos, meth)
        elif is_read_hook(callee, cpos):
            note_var_fetch(arg, apos, "GET")
        else:
            hm = helper_method(callee, cpos)
            if hm:
                note_var_fetch(arg, apos, hm)

    # `<FetchingComp ... url={var} ...>` (strictly `url`, never `data-url`)
    for m in re.finditer(
            r"(?<![A-Za-z0-9_$-])url\s*=\s*\{\s*([A-Za-z_]\w*)\s*\}", masked):
        tag = _jsx_tag_before(masked, m.start())
        cm = component_method(tag, m.start())
        if cm:
            note_var_fetch(m.group(1), m.start(1), cm)

    # ── 5. Classify every URL-shaped literal ────────────────────────────────
    calls = []
    for start, end, value in lits:
        if not value.startswith("/"):
            continue
        if _is_comparison_or_condition(masked, start, end):
            continue
        before = masked[:start].rstrip()
        method = None
        if m := re.search(r"\bfetch\($", before):
            if is_global_fetch(m.start()):
                method = method_after(end)
        elif m := re.search(r"\b([A-Za-z_]\w*)\($", before):
            cname, cpos = m.group(1), m.start(1)
            if is_read_hook(cname, cpos):
                method = "GET"
            else:
                method = helper_method(cname, cpos)
        elif jsx_attr := _jsx_attr_before(masked, start):
            tag, attr, is_expr = jsx_attr
            if attr == "url":
                method = component_method(tag, start)
            elif attr == "href" and is_expr:
                method = "GET"
        else:
            # Nearest local `const|let|var name [: Type] =` in the same scope
            sid = enclosing_scope(start)
            matching_decls = [
                (dpos, eq_end, simple)
                for _names, dpos, eq_end, simple in scopes[sid]["decls"]
                if simple and eq_end <= start
            ]
            if matching_decls:
                _dpos, eq_end, var_name = matching_decls[-1]
                if (start - eq_end < 300
                        and _is_assignment_rhs(masked, eq_end, start)):
                    method = fetched_bindings.get((sid, var_name))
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
