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
import html as html_lib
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
#: What the refused page may show (`api/receipt_door.py` TITLE, REFUSED,
#: `ride_back.py` SAFETY and DRAFT_MARK), held by the walk itself so a
#: refusal that carries her report's status or any other words is never
#: compared only with the product's own refused page (#812).
REFUSED_TITLE = "Report status"
REFUSED_BODY = ("This link does not open a report here. Check that the whole "
                "link was copied. To tell the campus about a problem, make a "
                "new report.")
REFUSED_WORDS = [SAFETY_LINE, REFUSED_TITLE, REFUSED_BODY, RIDE_BACK_MARK]
REFUSED_BODY_STYLE = (
    "font:16px/1.5 system-ui;margin:2rem auto;max-width:34rem;"
    "overflow-wrap:anywhere")

#: Canonical structural event stream of the minimal refusal HTML shell
#: (`api/receipt_door.py::refused_page` / `ride_back.py::_html`): balanced,
#: non-duplicate tags, exact attributes, and exact text runs (#812).
_EXPECTED_REFUSED_EVENTS = [
    ("decl", "doctype html"),
    ("start", "html", frozenset({("lang", "en")})),
    ("start", "meta", frozenset({("charset", "utf-8")})),
    ("start", "meta", frozenset({
        ("name", "viewport"),
        ("content", "width=device-width,initial-scale=1"),
    })),
    ("start", "title", frozenset()),
    ("data", REFUSED_TITLE),
    ("end", "title"),
    ("start", "body", frozenset({("style", REFUSED_BODY_STYLE)})),
    ("start", "p", frozenset()),
    ("data", SAFETY_LINE),
    ("end", "p"),
    ("start", "h1", frozenset()),
    ("data", REFUSED_TITLE),
    ("end", "h1"),
    ("start", "p", frozenset()),
    ("data", REFUSED_BODY),
    ("end", "p"),
    ("start", "p", frozenset()),
    ("start", "small", frozenset()),
    ("data", RIDE_BACK_MARK),
    ("end", "small"),
    ("end", "p"),
    ("end", "body"),
    ("end", "html"),
]
_REFUSED_NO_ATTR_TAGS = frozenset({"title", "p", "h1", "small"})


def check_refused_page(html_text, *, secrets=()):
    """Strict structural & content validator for the refused page (#812).

    Returns a list of violation descriptions (empty when `html_text` matches
    the minimal refusal shell with no extra markup, end-tag payload, unclosed
    EOF fragment, comment, duplicate/stray tag, or leaked secret)."""
    from html.parser import HTMLParser

    violations = []
    if "<!--" in html_text:
        violations.append("HTML comment marker present")
    if "<?" in html_text:
        violations.append("processing instruction marker present")
    for m in re.finditer(r"</[^>]*>?", html_text):
        raw_end = m.group(0)
        if not re.fullmatch(r"</[a-z0-9]+>", raw_end):
            violations.append(f"malformed closing tag: {raw_end!r}")

    class _Parser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.events = []

        def handle_decl(self, decl):
            self.events.append(("decl", " ".join(decl.lower().split())))

        def handle_comment(self, data):
            violations.append(f"HTML comment present: {data!r}")

        def handle_pi(self, data):
            violations.append(f"processing instruction present: {data!r}")

        def unknown_decl(self, data):
            violations.append(f"unknown declaration: {data!r}")

        def handle_starttag(self, tag, attrs):
            tag_l = tag.lower()
            norm = frozenset((k.lower(), v) for k, v in attrs)
            if len(norm) != len(attrs):
                violations.append(f"duplicate attributes on <{tag_l}>: {attrs!r}")
            raw_start = self.get_starttag_text() or ""
            if tag_l in _REFUSED_NO_ATTR_TAGS and not re.fullmatch(
                    rf"<{tag_l}>", raw_start, flags=re.IGNORECASE):
                violations.append(
                    f"unexpected raw start tag for <{tag_l}>: {raw_start!r}")
            self.events.append(("start", tag_l, norm))

        def handle_startendtag(self, tag, attrs):
            violations.append(
                f"unexpected self-closing tag <{tag.lower()}/>: {attrs!r}")
            self.events.append(("startend", tag.lower(),
                                frozenset((k.lower(), v) for k, v in attrs)))

        def handle_endtag(self, tag):
            self.events.append(("end", tag.lower()))

        def handle_data(self, data):
            text = " ".join(data.split())
            if text:
                if self.events and self.events[-1][0] == "data":
                    self.events[-1] = ("data", self.events[-1][1] + " " + text)
                else:
                    self.events.append(("data", text))

    parser = _Parser()
    parser.feed(html_text)
    if parser.rawdata:
        violations.append(
            f"unclosed trailing HTML at EOF: {parser.rawdata!r}")
    parser.close()
    if parser.rawdata:
        violations.append(
            f"unparsed trailing HTML after close: {parser.rawdata!r}")
    if parser.events != _EXPECTED_REFUSED_EVENTS:
        violations.append(
            f"structural mismatch: got {parser.events!r}")
    unescaped = html_lib.unescape(html_text)
    for secret in secrets:
        if secret and (secret in html_text or secret in unescaped):
            violations.append(f"refused page carries secret: {secret!r}")
    return violations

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


def _match_delim(masked, open_pos, open_ch, close_ch):
    """Index of the `close_ch` matching `masked[open_pos] == open_ch`,
    or `len(masked)` if unclosed."""
    depth, j, n = 0, open_pos, len(masked)
    while j < n:
        ch = masked[j]
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return n


def _mask_literals(code, lits):
    """Copy of `code` (same offsets) with every string/template literal's
    interior replaced by spaces, so delimiter scans cannot be fooled by
    braces, parens or angle brackets inside literals."""
    chars = list(code)
    for start, end, _value in lits:
        for k in range(start + 1, max(start + 1, end - 1)):
            if chars[k] not in "\r\n":
                chars[k] = " "
    return "".join(chars)


def _enclosing_jsx_tag(code, masked, attr_start):
    """Tag name of the JSX opening tag carrying the attribute at `attr_start`,
    or None if `attr_start` is not inside a JSX opening tag."""
    bdepth = pdepth = 0
    j = attr_start - 1
    while j >= 0:
        ch = masked[j]
        if ch == "}":
            bdepth += 1
        elif ch == "{":
            bdepth -= 1
            if bdepth < 0:
                return None
        elif ch == ")":
            pdepth += 1
        elif ch == "(":
            pdepth -= 1
            if pdepth < 0:
                return None
        elif bdepth == 0 and pdepth == 0:
            if ch in ">;":
                return None
            if ch == "<":
                m = re.match(r"<\s*([A-Za-z_]\w*)\b", code[j:])
                return m.group(1) if m else None
        j -= 1
    return None


def _split_top_level(text):
    """Split `text` on commas outside nested `{...}`, `(...)`, `[...]`."""
    parts, start, depth = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "{([":
            depth += 1
        elif ch in "})]":
            depth = max(0, depth - 1)
        elif ch == "," and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    parts.append(text[start:])
    return parts


def _find_top_level(text, target):
    """First index of `target` in `text` outside nested `{...}`, `(...)`,
    `[...]`, or -1 if absent."""
    depth = 0
    for i, ch in enumerate(text):
        if ch in "{([":
            depth += 1
        elif ch in "})]":
            depth = max(0, depth - 1)
        elif ch == target and depth == 0:
            return i
    return -1


def _strip_top_level(text, target):
    """Prefix of `text` before the first top-level `target`."""
    idx = _find_top_level(text, target)
    return text[:idx] if idx >= 0 else text


def _pattern_locals(pattern_masked):
    """Recursively collect every local identifier bound by a JS/TS binding
    pattern (simple identifier, nested `{ ... }` object destructuring, nested
    `[ ... ]` array destructuring, rest, defaults, and TS `: Type`)."""
    s = pattern_masked.strip()
    if not s:
        return set()
    if s.startswith("..."):
        s = s[3:].strip()
    s = _strip_top_level(s, "=").strip()
    if s.startswith("{"):
        close_b = _match_delim(s, 0, "{", "}")
        names = set()
        for part in _split_top_level(s[1:close_b]):
            part = _strip_top_level(part.strip(), "=").strip()
            if not part:
                continue
            if part.startswith("..."):
                names |= _pattern_locals(part[3:])
                continue
            colon = _find_top_level(part, ":")
            if colon >= 0:
                names |= _pattern_locals(part[colon + 1:])
            elif part.isidentifier():
                names.add(part)
        return names
    if s.startswith("["):
        close_b = _match_delim(s, 0, "[", "]")
        names = set()
        for part in _split_top_level(s[1:close_b]):
            names |= _pattern_locals(part)
        return names
    lhs = _strip_top_level(s, ":").strip().rstrip("?").strip()
    return {lhs} if lhs.isidentifier() else set()


def _prop_bindings(params_masked):
    """Props a component's first parameter destructures: [(prop_name, local)]."""
    stripped = params_masked.lstrip()
    if not stripped.startswith("{"):
        return []
    open_b = params_masked.index("{")
    close_b = _match_delim(params_masked, open_b, "{", "}")
    bindings = []
    for part in _split_top_level(params_masked[open_b + 1:close_b]):
        part = _strip_top_level(part.strip(), "=").strip()
        if not part or part.startswith("..."):
            continue
        colon = _find_top_level(part, ":")
        if colon >= 0:
            prop = part[:colon].strip()
            alias = _strip_top_level(part[colon + 1:].strip(), "=").strip()
            if prop.isidentifier() and alias.isidentifier():
                bindings.append((prop, alias))
        elif part.isidentifier():
            bindings.append((part, part))
    return bindings


def _param_locals(params_masked):
    """Local identifier names bound by a function's parameter list."""
    names = set()
    for part in _split_top_level(params_masked):
        names |= _pattern_locals(part)
    return names


def _match_angle(masked, open_pos):
    """Index of the `>` matching `<` at `open_pos` in a TS type parameter
    list (ignoring `=>` inside function types), or `len(masked)`."""
    depth, j, n = 0, open_pos, len(masked)
    while j < n:
        ch = masked[j]
        if ch == "<":
            depth += 1
        elif ch == ">" and (j == 0 or masked[j - 1] != "="):
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return n


def _stmt_end(masked, start, *, stop_on_comma=False):
    """End index of a single expression/statement starting at `start`."""
    n = len(masked)
    depth, j = 0, start
    stop_chars = ";," if stop_on_comma else ";"
    while j < n:
        ch = masked[j]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            if depth == 0:
                return j
            depth -= 1
        elif depth == 0:
            if ch in stop_chars:
                return j + (1 if not stop_on_comma and ch == ";" else 0)
            if ch == "\n":
                p = j - 1
                while p >= start and masked[p] in " \t\r":
                    p -= 1
                q = j + 1
                while q < n and masked[q] in " \t\r":
                    q += 1
                prev_ch = masked[p] if p >= start else ""
                next_ch = masked[q] if q < n else ""
                continues = (
                    (bool(prev_ch) and prev_ch in "+-*/%&|^?:=.<")
                    or (p >= start + 1 and masked[p - 1:p + 1] == "=>")
                    or (bool(next_ch) and next_ch in ".?:&|+-*/")
                )
                if not continues:
                    return j
        j += 1
    return n


def _arrow_expr_end(masked, start):
    """End index of an expression-bodied arrow (`=> expr`) starting at
    `start`."""
    return _stmt_end(masked, start, stop_on_comma=True)


def _all_functions(masked):
    """Every function or arrow (named or anonymous, generic or plain, block-
    or expression-bodied) in `masked`:
    [(name_or_None, params_masked, decl_pos, body_start, body_end)]."""
    n = len(masked)

    def skip_ws(j):
        while j < n and masked[j] in " \t\r\n":
            j += 1
        return j

    def skip_return_type(j, stop_at):
        j = skip_ws(j)
        if j >= n or masked[j] != ":":
            return j
        j += 1
        pdepth = adepth = 0
        while j < n:
            ch = masked[j]
            if ch == "(":
                pdepth += 1
            elif ch == ")":
                pdepth = max(0, pdepth - 1)
            elif ch == "<":
                adepth += 1
            elif ch == ">" and (j == 0 or masked[j - 1] != "="):
                adepth = max(0, adepth - 1)
            elif pdepth == 0 and adepth == 0:
                if stop_at == "=>" and masked[j:j + 2] == "=>":
                    return j
                if stop_at == "{" and ch == "{":
                    end = _match_delim(masked, j, "{", "}")
                    after = skip_ws(end + 1)
                    if after < n and masked[after] == "{":
                        return after
                    return j
            j += 1
        return j

    def arrow_binding(before_start, pos):
        """If `masked[before_start:pos]` ends with `const/let/var name =
        [async] [<T>]`, return `(name, decl_pos)`, else `(None, pos)`."""
        seg = masked[before_start:pos].rstrip()
        if seg.endswith(">"):
            # Walk back past optional generic `<T, ...>` on arrow functions
            depth, k = 0, len(seg) - 1
            while k >= 0:
                if seg[k] == ">" and (k == 0 or seg[k - 1] != "="):
                    depth += 1
                elif seg[k] == "<":
                    depth -= 1
                    if depth == 0:
                        seg = seg[:k].rstrip()
                        break
                k -= 1
        nm = re.search(r"\b(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?$",
                       seg)
        if nm:
            return nm.group(1), before_start + nm.start()
        return None, pos

    found = []
    fn_parens = set()
    # 1. `function [name][<T>](...) { ... }` (named or anonymous, generic ok)
    for m in re.finditer(r"\bfunction\b(?:\s+(\w+))?", masked):
        j = skip_ws(m.end())
        if j < n and masked[j] == "<":
            j = skip_ws(_match_angle(masked, j) + 1)
        if j >= n or masked[j] != "(":
            continue
        open_p = j
        fn_parens.add(open_p)
        close_p = _match_delim(masked, open_p, "(", ")")
        body_open = skip_return_type(close_p + 1, "{")
        if body_open < n and masked[body_open] == "{":
            body_close = _match_delim(masked, body_open, "{", "}")
            found.append((m.group(1), masked[open_p + 1:close_p],
                          m.start(), body_open, min(n, body_close + 1)))

    # 2. Parenthesized arrows: `[<T>](...) [: ret] => { ... }` or `=> expr`
    for open_p, ch in enumerate(masked):
        if ch != "(" or open_p in fn_parens:
            continue
        close_p = _match_delim(masked, open_p, "(", ")")
        if close_p >= n:
            continue
        arrow = skip_return_type(close_p + 1, "=>")
        if masked[arrow:arrow + 2] != "=>":
            continue
        body_open = skip_ws(arrow + 2)
        if body_open >= n:
            continue
        if masked[body_open] == "{":
            body_close = min(n, _match_delim(masked, body_open, "{", "}") + 1)
        else:
            body_close = _arrow_expr_end(masked, body_open)
        name, decl_pos = arrow_binding(max(0, open_p - 160), open_p)
        found.append((name, masked[open_p + 1:close_p],
                      decl_pos, body_open, body_close))

    # 3. Single-identifier unparenthesized arrows: `x => { ... }` or `x => expr`
    for m in re.finditer(r"(?<![.\w])([A-Za-z_]\w*)\s*=>", masked):
        k = m.start(1) - 1
        while k >= 0 and masked[k] in " \t\r\n":
            k -= 1
        if k >= 0 and masked[k] == ":":
            continue
        body_open = skip_ws(m.end())
        if body_open >= n:
            continue
        if masked[body_open] == "{":
            body_close = min(n, _match_delim(masked, body_open, "{", "}") + 1)
        else:
            body_close = _arrow_expr_end(masked, body_open)
        name, decl_pos = arrow_binding(max(0, m.start(1) - 120), m.start(1))
        found.append((name, m.group(1), decl_pos, body_open, body_close))

    return found


def _local_var_decls(masked):
    """Every `const`/`let`/`var` binding in `masked`:
    [(decl_pos, kind, {names})], supporting nested `{ ... }` and `[ ... ]`
    destructuring."""
    decls = []
    n = len(masked)
    for m in re.finditer(r"\b(const|let|var)\s+", masked):
        kind, j = m.group(1), m.end()
        if j >= n:
            continue
        if masked[j] == "{":
            close_b = _match_delim(masked, j, "{", "}")
            names = _pattern_locals(masked[j:min(n, close_b + 1)])
            if names:
                decls.append((m.start(), kind, names))
        elif masked[j] == "[":
            close_b = _match_delim(masked, j, "[", "]")
            names = _pattern_locals(masked[j:min(n, close_b + 1)])
            if names:
                decls.append((m.start(), kind, names))
        else:
            im = re.match(r"([A-Za-z_]\w*)\b", masked[j:])
            if im:
                decls.append((m.start(), kind, {im.group(1)}))
    return decls


def _is_member_access(text, ident_start, *, allow_global=False):
    """True iff the identifier at `ident_start` in `text` is accessed as a
    member via `.` or `?.` (including across whitespace/newlines). When
    `allow_global` is True, bare `window.fetch` / `globalThis.fetch` (with
    optional whitespace around `.`) is allowed and returns False."""
    prefix = text[:ident_start]
    if not re.search(r"(?:\?\.|\.)\s*$", prefix):
        return False
    if allow_global and re.search(
            r"(?:^|[^.\w])(?:window|globalThis)\s*\.\s*$", prefix):
        return False
    return True


def _rhs_value_position(masked, eq_pos, start, end):
    """True iff the literal at `[start, end)` sits in a value-producing
    position of the RHS starting right after `=` at `eq_pos`: at grouping
    level (never inside `[...]`, `{...}`, or a call `fn(...)`), preceded by
    `=`, `?`, `:` (matching a `?`), `||`, `&&`, `??`, or `,` inside grouping
    parens, and not consumed (either directly or after any enclosing grouping
    `)`) as the left operand of a comparison, `&&`, member/index/call,
    ternary `?`, or comma."""
    gap = masked[eq_pos + 1:start]
    stack = []
    ternary = [0]
    i, m = 0, len(gap)
    while i < m:
        ch = gap[i]
        if ch == "(":
            k = i - 1
            while k >= 0 and gap[k] in " \t\r\n":
                k -= 1
            prev = gap[k] if k >= 0 else ""
            kind = "call" if (prev and (prev.isalnum() or prev in "_)]")) else "group"
            stack.append(kind)
            if kind == "group":
                ternary.append(0)
        elif ch == ")":
            if not stack or stack[-1] not in ("group", "call"):
                return False
            if stack.pop() == "group":
                ternary.pop()
        elif ch in "[{":
            stack.append(ch)
        elif ch in "]}":
            want = "[" if ch == "]" else "{"
            if not stack or stack[-1] != want:
                return False
            stack.pop()
        elif all(s == "group" for s in stack):
            if ch == "?":
                nxt = gap[i + 1] if i + 1 < m else ""
                if nxt == "?":
                    i += 2
                    continue
                if nxt != ".":
                    ternary[-1] += 1
            elif ch == ":":
                if ternary[-1] <= 0:
                    return False
                ternary[-1] -= 1
        i += 1
    if any(s != "group" for s in stack):
        return False
    k = m - 1
    while k >= 0 and gap[k] in " \t\r\n(":
        k -= 1
    if k >= 0:
        tail = gap[:k + 1]
        if tail.endswith(("||", "&&", "??")):
            pass
        elif tail.endswith("?") and not tail.endswith("?."):
            pass
        elif tail.endswith(":"):
            pass
        elif tail.endswith(",") and stack:
            # Final item of a grouping comma expression `(a, '/api/real')`;
            # earlier items are rejected by `_consumed_after` seeing `,`.
            pass
        else:
            return False

    def consumed_after(rest):
        if not rest:
            return False
        if rest.startswith(("===", "!==", "==", "!=", "<=", ">=", "<", ">",
                            "&&", ".", "?.", "[", "(", ",")):
            return True
        if rest.startswith("?") and not rest.startswith("??"):
            return True
        return bool(re.match(r"(?:in|instanceof)\b", rest))

    if consumed_after(masked[end:].lstrip()):
        return False
    pos, n = end, len(masked)
    for _ in range(len(stack)):
        depth = 0
        while pos < n:
            ch = masked[pos]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0:
                    break
                depth -= 1
            pos += 1
        if pos >= n or masked[pos] != ")":
            return False
        pos += 1
        if consumed_after(masked[pos:].lstrip()):
            return False
    return True


def screen_calls(text):
    """What a screen's source CALLS: [(method, url template)], read from its
    code with comments removed. A literal is a call only where it is one:
    the first argument of `fetch(`, `fetch(\\n` or of a function of the file
    that itself fetches its `url` parameter (its method read from that
    fetch); a prop passed to a component of the file whose own body fetches
    that prop (never a display prop on another component); an `<a href={...}>`
    link (GET); or a literal in a value-producing position of a local
    variable fetched in its own enclosing scope. A fetch's method is its
    options' `method: '...'`, else GET. Anything else (a literal in a comment,
    a constant never fetched, a display prop, a non-fetching call) is no
    call."""
    code, lits = _scan(text)
    masked = _mask_literals(code, lits)
    n = len(masked)

    def method_after(at):
        """The method of the fetch whose first argument ends at `at`."""
        depth, j = 0, at
        while j < n:
            ch = masked[j]
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                if depth == 0:
                    break
                depth -= 1
            j += 1
        m = re.search(r"method\s*:\s*['\"]([A-Z]+)['\"]", code[at:j])
        return m.group(1) if m else "GET"

    blocks = [(i, min(n, _match_delim(masked, i, "{", "}") + 1))
              for i, ch in enumerate(masked) if ch == "{"]

    def enclosing_block(pos, *, outer_start=0, outer_end=n):
        best = (outer_start, outer_end)
        for bs, be in blocks:
            if bs >= outer_start and be <= outer_end and bs < pos < be:
                if (be - bs) < (best[1] - best[0]):
                    best = (bs, be)
        return best

    for_loops = []
    for fm in re.finditer(r"\bfor\s*(?:await\s*)?\(", masked):
        p_open = fm.end() - 1
        p_close = _match_delim(masked, p_open, "(", ")")
        j = p_close + 1
        while j < n and masked[j] in " \t\r\n":
            j += 1
        if j < n and masked[j] == "{":
            loop_end = min(n, _match_delim(masked, j, "{", "}") + 1)
        else:
            loop_end = _stmt_end(masked, j)
        for_loops.append((fm.start(), p_open, p_close, loop_end))

    all_fns = _all_functions(masked)
    decls = _local_var_decls(masked)

    # Named functions with their enclosing scope so duplicate names in
    # different scopes never collide.
    named_fns = []
    for idx, (name, params_m, decl_pos, b_start, b_end) in enumerate(all_fns):
        if name is not None:
            scope = enclosing_block(decl_pos)
            named_fns.append((idx, name, params_m, decl_pos, b_start, b_end,
                              scope))

    def resolve_fn(name, pos):
        best, best_span = None, n + 1
        for idx, fn_name, _p, _d, _bs, _be, (es, ee) in named_fns:
            if fn_name == name and es <= pos < ee and (ee - es) < best_span:
                best, best_span = idx, ee - es
        return best

    # A name bound to the console's read hook
    # (`web/src/console/session.ts::useConsoleRead`, ruling 213, #534) is a
    # fetch of its one argument, GET, within its enclosing scope.
    read_bindings = [
        (m.group(1), enclosing_block(m.start()))
        for m in re.finditer(
            r"\bconst\s+(\w+)\s*=\s*useConsoleRead\(\s*\)", masked)
    ]

    def reads_at(pos):
        return {rname for rname, (es, ee) in read_bindings if es <= pos < ee}

    def body_without_shadow(scope_start, scope_end, var, *,
                            ignore_decl_at=None):
        """Slice of `masked[scope_start:scope_end]` with every inner function
        or arrow that rebinds `var` as a parameter, every `for` loop header
        declaring `const`/`let` `var`, every inner block (or same-scope tail)
        redeclaring `var`, and every `catch` clause binding `var`, blanked to
        spaces."""
        chars = list(masked[scope_start:scope_end])

        def blank(a, b):
            lo = max(0, a - scope_start)
            hi = min(len(chars), b - scope_start)
            for k in range(lo, hi):
                if chars[k] not in "\r\n":
                    chars[k] = " "

        for _n, p_m, _dpos, inner_s, inner_e in all_fns:
            if inner_s > scope_start and inner_e <= scope_end and (
                    var in _param_locals(p_m)):
                blank(inner_s, inner_e)
        for decl_pos, kind, names in decls:
            if not (scope_start < decl_pos < scope_end) or var not in names:
                continue
            if ignore_decl_at is not None and decl_pos == ignore_decl_at:
                continue
            # A `const`/`let` in a `for (...)` header scopes only to that
            # `for` loop's header + body, never to the rest of `scope_end`.
            loop_span = None
            if kind in ("const", "let"):
                for f_s, p_o, p_c, l_e in for_loops:
                    if p_o < decl_pos < p_c and f_s >= scope_start:
                        if loop_span is None or (l_e - f_s) < (
                                loop_span[1] - loop_span[0]):
                            loop_span = (f_s, min(scope_end, l_e))
            if loop_span is not None:
                blank(*loop_span)
                continue
            bs, be = enclosing_block(decl_pos, outer_start=scope_start,
                                     outer_end=scope_end)
            if bs > scope_start:
                blank(bs, be)
            else:
                blank(decl_pos, scope_end)
        for cm in re.finditer(r"\bcatch\s*\(", masked[scope_start:scope_end]):
            p_open = scope_start + cm.end() - 1
            p_close = _match_delim(masked, p_open, "(", ")")
            if var not in _pattern_locals(masked[p_open + 1:p_close]):
                continue
            j = p_close + 1
            while j < scope_end and masked[j] in " \t\r\n":
                j += 1
            if j < scope_end and masked[j] == "{":
                c_close = min(scope_end, _match_delim(masked, j, "{", "}") + 1)
                blank(j, c_close)
        return "".join(chars)

    def fetch_method_for(scope_start, scope_end, expr, var_for_shadow,
                         helpers, prop_components, *, ignore_decl_at=None):
        body = body_without_shadow(scope_start, scope_end, var_for_shadow,
                                   ignore_decl_at=ignore_decl_at)
        pat = re.escape(expr)
        for f in re.finditer(rf"\bfetch\(\s*{pat}\s*,", body):
            if not _is_member_access(body, f.start(), allow_global=True):
                return method_after(scope_start + f.end())
        for f in re.finditer(rf"\bfetch\(\s*{pat}\s*\)", body):
            if not _is_member_access(body, f.start(), allow_global=True):
                return "GET"
        for m in re.finditer(rf"\b([A-Za-z_]\w*)\(\s*{pat}\s*[,)]", body):
            if _is_member_access(body, m.start(1), allow_global=False):
                continue
            call_pos = scope_start + m.start(1)
            callee = m.group(1)
            if callee in reads_at(call_pos):
                return "GET"
            fn_id = resolve_fn(callee, call_pos)
            if fn_id is not None and fn_id in helpers:
                return helpers[fn_id]
        for m in re.finditer(rf"\b(\w+)\s*=\s*\{{\s*{pat}\s*\}}", body):
            attr_pos = scope_start + m.start(1)
            tag = _enclosing_jsx_tag(code, masked, attr_pos)
            if tag is not None:
                fn_id = resolve_fn(tag, attr_pos)
                if fn_id is not None and (fn_id, m.group(1)) in prop_components:
                    return prop_components[(fn_id, m.group(1))]
        return None

    # Fixed-point pass: direct positional-`url` helpers, and components whose
    # own body fetches a received prop (keyed by function identity so
    # duplicate names in different scopes never collide; #812).
    helpers = {}
    prop_components = {}
    changed = True
    while changed:
        changed = False
        for idx, _name, params_m, _dpos, b_start, b_end, _scope in named_fns:
            if idx not in helpers and re.match(r"\s*url\b", params_m):
                m = fetch_method_for(b_start, b_end, "url", "url", helpers,
                                     prop_components)
                if m:
                    helpers[idx] = m
                    changed = True
            for prop, local in _prop_bindings(params_m):
                if (idx, prop) not in prop_components:
                    m = fetch_method_for(b_start, b_end, local, local,
                                         helpers, prop_components)
                    if m:
                        prop_components[(idx, prop)] = m
                        changed = True
            if (idx, "url") not in prop_components:
                first_id = re.match(r"\s*([A-Za-z_]\w*)\b", params_m)
                if first_id and first_id.group(1) != "url":
                    p = first_id.group(1)
                    m = fetch_method_for(b_start, b_end, f"{p}.url", p,
                                         helpers, prop_components)
                    if m:
                        prop_components[(idx, "url")] = m
                        changed = True

    calls = []
    for start, end, value in lits:
        if not value.startswith("/"):
            continue
        before = masked[:start].rstrip()
        method = None
        if m := re.search(r"\b([A-Za-z_]\w*)\($", before):
            # Direct argument of a function or method call: check member
            # access across whitespace/newlines first so `logger. post(...)`,
            # `logger.\n  post(...)`, `logger?. post(...)`, and
            # `cache. fetch(...)` never hijack bare helpers/fetch and never
            # fall through to JSX or `const`/`let`/`var`.
            callee, call_pos = m.group(1), m.start(1)
            if callee == "fetch" and not _is_member_access(
                    before, call_pos, allow_global=True):
                method = method_after(end)
            elif not _is_member_access(before, call_pos, allow_global=False):
                if callee in reads_at(call_pos):
                    method = "GET"
                else:
                    fn_id = resolve_fn(callee, call_pos)
                    if fn_id is not None:
                        method = helpers.get(fn_id)
        else:
            jm = re.search(r"\b(\w+)\s*=\s*\{?$", before)
            tag = (_enclosing_jsx_tag(code, masked, jm.start(1))
                   if jm else None)
            if tag is not None:
                # JSX attribute: count only for `<a href={...}>` or a
                # component in scope whose own body fetches this prop (never
                # fall through).
                prop = jm.group(1)
                if prop == "href" and tag == "a" and before.endswith("{"):
                    method = "GET"
                else:
                    fn_id = resolve_fn(tag, jm.start(1))
                    if fn_id is not None:
                        method = prop_components.get((fn_id, prop))
            else:
                # Local variable assignment in the same statement (scanned on
                # `masked` so string contents never match, stopped at `;`,
                # ASI statement breaks, or new keywords, and only when the
                # literal is in a value-producing RHS position), counted only
                # when that variable is fetched in its own enclosing scope.
                found = list(re.finditer(r"\b(?:const|let|var)\s+(\w+)\s*=",
                                         before))
                if found:
                    last = found[-1]
                    eq_pos = last.end() - 1
                    gap = before[last.end():]
                    same_stmt = (
                        len(gap) < 300
                        and ";" not in gap
                        and not re.search(
                            r"\b(?:return|const|let|var|function|if|for|"
                            r"while|switch)\b", gap)
                        and not re.search(r"(?<![=!<>])=(?![=>])", gap)
                    )
                    if same_stmt and "\n" in gap:
                        lines = gap.split("\n")
                        for i in range(len(lines) - 1):
                            prev_s = lines[i].rstrip()
                            next_s = lines[i + 1].lstrip()
                            if i == 0 and not prev_s:
                                continue
                            if not (
                                (prev_s and prev_s[-1] in "?:+-*/%&|=(,")
                                or (next_s and next_s[0] in "?:+-*/%&|")
                            ):
                                same_stmt = False
                                break
                    if same_stmt and _rhs_value_position(
                            masked, eq_pos, start, end):
                        var = last.group(1)
                        scope_s, scope_e = enclosing_block(last.start())
                        method = fetch_method_for(
                            scope_s, scope_e, var, var, helpers,
                            prop_components, ignore_decl_at=last.start())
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
           "scope: a check bounded by its catalogue.", "",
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
