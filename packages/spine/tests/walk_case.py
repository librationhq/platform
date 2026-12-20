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
#: The handling answer "handling_stands" as her page shows it (`appeal.py`
#: ANSWERED with OUTCOME_WORDS["handling_stands"], and WHY_NOT["handling_stands"]),
#: the walk's copies of today's drafts (#635).
DRAFT_ANSWERED_HANDLING_STANDS = (
    "Answered: the way your report was handled was right.")
DRAFT_WHY_HANDLING_STANDS = (
    "The person who checked what you said found that your report had been "
    "handled correctly.")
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
_EXPR_KEYWORDS = frozenset({
    "return", "yield", "await", "case", "default", "else",
    "throw", "of", "in", "void", "typeof", "delete", "new",
})
_JSX_TAG_RE = re.compile(r"[A-Za-z_$][\w$.]*")
_JSX_ATTR_RE = re.compile(r"[A-Za-z_$][\w$:-]*")
_IDENT_RE = re.compile(r"[A-Za-z_$]\w*")


def _skip_ws_comments(text, pos):
    n = len(text)
    while pos < n:
        c = text[pos]
        if c in " \t\r\n":
            pos += 1
        elif c == "/" and text[pos:pos + 2] == "//":
            nl = text.find("\n", pos + 2)
            pos = n if nl < 0 else nl + 1
        elif c == "/" and text[pos:pos + 2] == "/*":
            end = text.find("*/", pos + 2)
            pos = n if end < 0 else end + 2
        else:
            break
    return pos


def _skip_quoted(text, pos):
    """Advance past a single- or double-quoted string starting at `pos`."""
    q, n = text[pos], len(text)
    j = pos + 1
    while j < n and text[j] != q and text[j] != "\n":
        j += 2 if text[j] == "\\" else 1
    return j + 1 if j < n and text[j] == q else j


def _skip_balanced(text, pos, open_ch, close_ch):
    """Advance past balanced `open_ch ... close_ch` in raw TSX `text`
    (respecting comments, quotes, templates, and skipping `=>` for `<...>`).
    Returns index after matching `close_ch`, or -1 if unbalanced."""
    n = len(text)
    if pos >= n or text[pos] != open_ch:
        return -1
    depth, j = 1, pos + 1
    while j < n and depth > 0:
        c = text[j]
        if c == "/" and text[j:j + 2] == "//":
            nl = text.find("\n", j + 2)
            j = n if nl < 0 else nl + 1
        elif c == "/" and text[j:j + 2] == "/*":
            end = text.find("*/", j + 2)
            j = n if end < 0 else end + 2
        elif c in "'\"":
            j = _skip_quoted(text, j)
        elif c == "`":
            j += 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                elif text[j] == "`":
                    j += 1
                    break
                elif text[j:j + 2] == "${":
                    nxt = _skip_balanced(text, j + 1, "{", "}")
                    j = n if nxt < 0 else nxt
                else:
                    j += 1
        elif close_ch == ">" and c == "=" and text[j:j + 2] == "=>":
            j += 2
        elif c == open_ch:
            depth += 1
            j += 1
        elif c == close_ch:
            depth -= 1
            j += 1
        else:
            j += 1
    return j if depth == 0 else -1


def _can_lead_expr(buf, pos, *, for_regex=False):
    j = pos - 1
    while j >= 0 and buf[j] in " \t\r\n":
        j -= 1
    if j < 0:
        return True
    ch = buf[j]
    if j >= 1 and buf[j - 1] == "=" and ch == ">":
        return True
    if for_regex:
        if ch in "(,=:?[{!&|;~^%*":
            return True
        if ch in "+-" and (j == 0 or buf[j - 1] != ch):
            return True
    else:
        if ch in "(,=:?[{!&|+-*/%;":
            return True
    if ch.isalnum() or ch in "_$":
        k = j
        while k > 0 and (buf[k - 1].isalnum() or buf[k - 1] in "_$"):
            k -= 1
        return "".join(buf[k:j + 1]) in _EXPR_KEYWORDS
    return False


def _probe_jsx_open(text, pos):
    """If `<` at `pos` starts a valid JSX opening tag or fragment, return
    `(tag_name, after_head_pos)` where `tag_name == ""` for `<>` and
    `after_head_pos` is just past `<TagName<TypeArgs>` (or `<>`).
    Otherwise return None."""
    n = len(text)
    if pos + 1 >= n or text[pos] != "<":
        return None
    if text[pos + 1] == ">":
        return ("", pos + 2) if "</>" in text[pos + 2:] else None
    m = _JSX_TAG_RE.match(text, pos + 1)
    if not m:
        return None
    tag_name = m.group(0)
    p = m.end()
    # Optional TS generic type arguments on JSX tag: `<List<Item> ...>`
    if p < n and text[p] == "<":
        nxt = _skip_balanced(text, p, "<", ">")
        if nxt < 0:
            return None
        p = nxt
    head_end = p
    attr_count = 0
    while p < n:
        p = _skip_ws_comments(text, p)
        if p >= n:
            return None
        if text[p:p + 2] == "/>":
            return (tag_name, head_end)
        if text[p] == ">":
            if attr_count == 0:
                after = _skip_ws_comments(text, p + 1)
                if after < n and text[after] == "(":
                    after_p = _skip_balanced(text, after, "(", ")")
                    if after_p >= 0:
                        after_sig = _skip_ws_comments(text, after_p)
                        if text[after_sig:after_sig + 2] == "=>" or (
                                after_sig < n and text[after_sig] == ":"):
                            return None
            if not re.search(rf"</\s*{re.escape(tag_name)}\s*>",
                             text[p + 1:]):
                return None
            return (tag_name, head_end)
        if text[p] == "{":
            nxt = _skip_balanced(text, p, "{", "}")
            if nxt < 0:
                return None
            p = nxt
            attr_count += 1
            continue
        am = _JSX_ATTR_RE.match(text, p)
        if not am:
            return None
        attr_word = am.group(0)
        p = am.end()
        after_w = _skip_ws_comments(text, p)
        if attr_word == "extends" and attr_count == 0 and (
                after_w >= n or text[after_w] not in "=/>"):
            return None
        attr_count += 1
        p = after_w
        if p < n and text[p] == "=":
            p = _skip_ws_comments(text, p + 1)
            if p >= n:
                return None
            if text[p] in "'\"":
                p = _skip_quoted(text, p)
            elif text[p] == "{":
                nxt = _skip_balanced(text, p, "{", "}")
                if nxt < 0:
                    return None
                p = nxt
            else:
                return None
    return None


def _scan_tsx(text):
    """Lex TSX into `(code, masked, lits, jsx_attrs)`:
    - `code`: source with `//` and `/*` comments blanked (line breaks kept).
    - `masked`: same length as `code`, with comments, string interiors,
      template static text (outside `${...}`), regex interiors, and JSX
      children text blanked so bracket/scope/call analysis is never fooled by
      non-code text.
    - `lits`: `[(start, end, value)]` for string and template literals
      (template `${...}` collapsed to `{}`).
    - `jsx_attrs`: `[(val_start, val_end, tag_name, attr_name, kind)]` for
      every JSX attribute value (`"lit"` or `"expr"`) and spread (`"spread"`).
    """
    code, masked = list(text), list(text)
    lits, jsx_attrs = [], []
    # Stack entries:
    #   ("brace", meta)     meta: None | ("attr", tag, attr, expr_start)
    #                                  | ("spread", tag, None, expr_start)
    #   ("paren", None)
    #   ("bracket", None)
    #   ("tpl", tpl_start, out_parts)
    #   ("jsx_open", tag_name, [pending_attr])
    #   ("jsx", tag_name)
    stack = []
    i, n = 0, len(text)

    def blank(buf, a, b):
        for k in range(a, b):
            if buf[k] not in "\r\n":
                buf[k] = " "

    def scan_string(start):
        q = text[start]
        j = start + 1
        while j < n and text[j] != q and text[j] != "\n":
            j += 2 if text[j] == "\\" else 1
        end = j + 1 if j < n and text[j] == q else j
        lits.append((start, end, text[start + 1:j]))
        blank(masked, start + 1, j)
        return end

    while i < n:
        top = stack[-1] if stack else None
        kind = top[0] if top else "js"

        if kind == "tpl":
            c = text[i]
            if c == "\\" and i + 1 < n:
                top[2].append(text[i:i + 2])
                blank(masked, i, i + 2)
                i += 2
            elif c == "`":
                stack.pop()
                lits.append((top[1], i + 1, "".join(top[2])))
                i += 1
            elif text[i:i + 2] == "${":
                top[2].append("{}")
                stack.append(("brace", None))
                i += 2
            else:
                top[2].append(c)
                if c not in "\r\n":
                    masked[i] = " "
                i += 1
            continue

        if kind == "jsx":
            c = text[i]
            if c == "{":
                stack.append(("brace", None))
                i += 1
            elif text[i:i + 2] == "</":
                gt = text.find(">", i + 2)
                close_end = n if gt < 0 else gt + 1
                close_name = text[i + 2:close_end - 1].strip() if gt >= 0 else ""
                for idx in range(len(stack) - 1, -1, -1):
                    if stack[idx][0] == "jsx" and stack[idx][1] == close_name:
                        del stack[idx:]
                        break
                else:
                    stack.pop()
                i = close_end
            elif c == "<":
                probed = _probe_jsx_open(text, i)
                if probed is not None:
                    tag_name, head_end = probed
                    if tag_name == "":
                        stack.append(("jsx", ""))
                    else:
                        stack.append(("jsx_open", tag_name, [None]))
                    i = head_end
                else:
                    if c not in "\r\n":
                        masked[i] = " "
                    i += 1
            else:
                if c not in "\r\n":
                    masked[i] = " "
                i += 1
            continue

        if kind == "jsx_open":
            tag_name, pending = top[1], top[2]
            c = text[i]
            if c in " \t\r\n":
                i += 1
            elif c == "/" and text[i:i + 2] == "//":
                j = text.find("\n", i)
                j = n if j < 0 else j
                blank(code, i, j)
                blank(masked, i, j)
                i = j
            elif c == "/" and text[i:i + 2] == "/*":
                j = text.find("*/", i + 2)
                j = n if j < 0 else j + 2
                blank(code, i, j)
                blank(masked, i, j)
                i = j
            elif text[i:i + 2] == "/>":
                stack.pop()
                i += 2
            elif c == ">":
                stack.pop()
                stack.append(("jsx", tag_name))
                i += 1
            elif c == "{":
                attr_name = pending[0]
                pending[0] = None
                if attr_name is not None:
                    stack.append(("brace", ("attr", tag_name, attr_name, i + 1)))
                else:
                    stack.append(("brace", ("spread", tag_name, None, i + 1)))
                i += 1
            elif c in "'\"":
                attr_name = pending[0]
                pending[0] = None
                end = scan_string(i)
                if attr_name is not None:
                    jsx_attrs.append((i, end, tag_name, attr_name, "lit"))
                i = end
            elif c == "=":
                i += 1
            else:
                am = _JSX_ATTR_RE.match(text, i)
                if am:
                    attr_name = am.group(0)
                    nxt = _skip_ws_comments(text, am.end())
                    pending[0] = attr_name if (nxt < n and text[nxt] == "=") else None
                    i = am.end()
                else:
                    i += 1
            continue

        # JS mode (top-level or inside brace / paren / bracket)
        c = text[i]
        if c == "/" and text[i:i + 2] == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(code, i, j)
            blank(masked, i, j)
            i = j
        elif c == "/" and text[i:i + 2] == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(code, i, j)
            blank(masked, i, j)
            i = j
        elif c in "'\"":
            i = scan_string(i)
        elif c == "`":
            stack.append(("tpl", i, []))
            i += 1
        elif c == "/" and _can_lead_expr(masked, i, for_regex=True):
            j, in_cls = i + 1, False
            closed = False
            while j < n and text[j] != "\n":
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "[":
                    in_cls = True
                elif text[j] == "]":
                    in_cls = False
                elif text[j] == "/" and not in_cls:
                    closed = True
                    break
                j += 1
            if closed:
                blank(masked, i + 1, j)
                j += 1
                while j < n and text[j].isalpha():
                    j += 1
                i = j
            else:
                i += 1
        elif c == "<" and _can_lead_expr(masked, i):
            probed = _probe_jsx_open(text, i)
            if probed is not None:
                tag_name, head_end = probed
                if tag_name == "":
                    stack.append(("jsx", ""))
                else:
                    stack.append(("jsx_open", tag_name, [None]))
                i = head_end
            else:
                i += 1
        elif c == "{":
            stack.append(("brace", None))
            i += 1
        elif c == "(":
            stack.append(("paren", None))
            i += 1
        elif c == "[":
            stack.append(("bracket", None))
            i += 1
        elif c == "}":
            if stack and stack[-1][0] == "brace":
                _, meta = stack.pop()
                if meta is not None:
                    mkind, tag_name, attr_name, expr_start = meta
                    jsx_attrs.append((expr_start, i, tag_name, attr_name,
                                      "expr" if mkind == "attr" else "spread"))
            i += 1
        elif c == ")":
            if stack and stack[-1][0] == "paren":
                stack.pop()
            i += 1
        elif c == "]":
            if stack and stack[-1][0] == "bracket":
                stack.pop()
            i += 1
        else:
            i += 1

    return "".join(code), "".join(masked), lits, jsx_attrs


def _scan(text):
    """The source with every comment blanked, and every string and template
    literal: (start, end, value), a template's `${...}` parts replaced by
    `{}`."""
    code, _masked, lits, _jsx_attrs = _scan_tsx(text)
    return code, lits


def _match_close_masked(masked, pos, end=None):
    """In `masked` (no comments/strings/regexes/JSX text), find the index of
    the closing delimiter matching `masked[pos]` (`(`, `{`, `[`, or `<`), or
    -1 if unbalanced."""
    if end is None:
        end = len(masked)
    open_ch = masked[pos]
    close_ch = {"(": ")", "{": "}", "[": "]", "<": ">"}[open_ch]
    depth, j = 1, pos + 1
    while j < end and depth > 0:
        c = masked[j]
        if close_ch == ">" and c == "=" and masked[j:j + 2] == "=>":
            j += 2
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return -1


def _split_top_level(s, sep=","):
    """Split `s` (a slice of `masked`) on `sep` at bracket depth 0."""
    parts, start = [], 0
    depth = 0
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "=" and s[i:i + 2] == "=>":
            i += 2
            continue
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth = max(0, depth - 1)
        elif depth == 0 and s[i:i + len(sep)] == sep:
            parts.append(s[start:i])
            i += len(sep)
            start = i
            continue
        i += 1
    parts.append(s[start:])
    return parts


def _strip_param_type_and_default(param):
    """Strip top-level `: Type` and `= default` from one parameter slice."""
    depth = 0
    i, n = 0, len(param)
    while i < n:
        c = param[i]
        if c == "=" and param[i:i + 2] == "=>":
            i += 2
            continue
        if c in "({[<":
            depth += 1
        elif c in ")}]>":
            depth = max(0, depth - 1)
        elif depth == 0 and c in ":=":
            return param[:i].strip()
        i += 1
    return param.strip()


def _strip_top_default(entry):
    """Strip a top-level `= default` from one destructuring entry."""
    depth = 0
    i, n = 0, len(entry)
    while i < n:
        c = entry[i]
        if c == "=" and entry[i:i + 2] == "=>":
            i += 2
            continue
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth = max(0, depth - 1)
        elif depth == 0 and c == "=":
            return entry[:i].strip()
        i += 1
    return entry.strip()


def _binding_names(pattern):
    """All local variable identifiers bound by a JS/TS binding pattern."""
    pat = _strip_param_type_and_default(pattern)
    if pat.startswith("..."):
        pat = pat[3:].strip()
    if not pat:
        return set()
    if _IDENT_RE.fullmatch(pat):
        return {pat}
    if pat.startswith("{") and pat.endswith("}"):
        names = set()
        for raw in _split_top_level(pat[1:-1], ","):
            entry = _strip_top_default(raw.strip())
            if not entry:
                continue
            if entry.startswith("..."):
                rest = entry[3:].strip()
                if _IDENT_RE.fullmatch(rest):
                    names.add(rest)
                continue
            colon_parts = _split_top_level(entry, ":")
            if len(colon_parts) >= 2:
                names |= _binding_names(":".join(colon_parts[1:]).strip())
            elif _IDENT_RE.fullmatch(entry):
                names.add(entry)
        return names
    if pat.startswith("[") and pat.endswith("]"):
        names = set()
        for raw in _split_top_level(pat[1:-1], ","):
            entry = _strip_top_default(raw.strip())
            if entry:
                names |= _binding_names(entry)
        return names
    return set()


def _parse_destructuring_props(pattern):
    """Parse an object destructuring pattern `{ a, b: c = d, ...rest }` into
    `(prop_to_local, rest_name, excluded_props)`."""
    pat = _strip_param_type_and_default(pattern)
    if not (pat.startswith("{") and pat.endswith("}")):
        return {}, None, frozenset()
    prop_to_local, rest_name, excluded = {}, None, set()
    for raw in _split_top_level(pat[1:-1], ","):
        entry = _strip_top_default(raw.strip())
        if not entry:
            continue
        if entry.startswith("..."):
            rest = entry[3:].strip()
            if _IDENT_RE.fullmatch(rest):
                rest_name = rest
            continue
        colon_parts = _split_top_level(entry, ":")
        if len(colon_parts) >= 2:
            key = colon_parts[0].strip()
            val = _strip_top_default(":".join(colon_parts[1:]).strip())
            if _IDENT_RE.fullmatch(key):
                excluded.add(key)
                if _IDENT_RE.fullmatch(val):
                    prop_to_local[key] = val
        elif _IDENT_RE.fullmatch(entry):
            excluded.add(entry)
            prop_to_local[entry] = entry
    return prop_to_local, rest_name, frozenset(excluded)


def _parse_params(params_text):
    """Parse a function parameter list slice from `masked` into
    `(all_bound, first_plain, prop_to_local, rest_name, excluded_props)`."""
    raw_params = [p.strip() for p in _split_top_level(params_text, ",") if p.strip()]
    all_bound = set()
    for p in raw_params:
        all_bound |= _binding_names(p)
    if not raw_params:
        return all_bound, None, {}, None, frozenset()
    first = _strip_param_type_and_default(raw_params[0])
    if first.startswith("..."):
        first = first[3:].strip()
    if _IDENT_RE.fullmatch(first):
        return all_bound, first, {}, None, frozenset()
    if first.startswith("{") and first.endswith("}"):
        p2l, rest, excl = _parse_destructuring_props(first)
        return all_bound, None, p2l, rest, excl
    return all_bound, None, {}, None, frozenset()


def _skip_ws(s, pos, end=None):
    if end is None:
        end = len(s)
    while pos < end and s[pos] in " \t\r\n":
        pos += 1
    return pos


def _concise_arrow_end(masked, start, limit):
    """Find the end of an expression (`=> expr` or variable initializer RHS)
    starting at `start` within `masked[:limit]`, following JS/TS newline ASI
    at bracket depth 0."""
    j = _skip_ws(masked, start, limit)
    depth = 0
    jsx_depth = 0
    while j < limit:
        c = masked[j]
        if c in "({[":
            depth += 1
            j += 1
            continue
        if c in ")}]":
            if depth == 0:
                return j
            depth -= 1
            j += 1
            continue
        if depth == 0:
            if c == ";" or (c == "," and jsx_depth == 0):
                return j
            if c == "=" and masked[j:j + 2] not in ("==", "=>") and (
                    j == 0 or masked[j - 1] not in "=!<>"):
                return j
            if c == "\n" and jsx_depth == 0:
                prev_s = masked[start:j].rstrip()
                nxt = _skip_ws(masked, j + 1, limit)
                if nxt >= limit:
                    return j
                prev_cont = (
                    not prev_s
                    or prev_s[-1] in "=(?:+-*/,."
                    or prev_s.endswith(("&&", "||", "??", "?.", "=>"))
                )
                nxt_ch = masked[nxt]
                nxt_cont = (
                    nxt_ch in "?:.,+-*/"
                    or masked[nxt:nxt + 2] in ("&&", "||", "??", "?.")
                )
                if not prev_cont and not nxt_cont:
                    return j
            if masked[j:j + 2] == "</":
                gt = masked.find(">", j + 2, limit)
                if gt >= 0:
                    jsx_depth = max(0, jsx_depth - 1)
                    j = gt + 1
                    continue
            if c == "<" and (masked[j + 1:j + 2] == ">" or
                             _JSX_TAG_RE.match(masked, j + 1)):
                # Only adjust jsx_depth for tags; self-closing `/>` leaves depth unchanged.
                k = j + 1
                inner = 0
                while k < limit:
                    if masked[k] in "({[":
                        inner += 1
                    elif masked[k] in ")}]":
                        inner = max(0, inner - 1)
                    elif inner == 0 and masked[k:k + 2] == "/>":
                        k += 2
                        break
                    elif inner == 0 and masked[k] == ">":
                        jsx_depth += 1
                        k += 1
                        break
                    k += 1
                j = k
                continue
        j += 1
    return limit


def _parse_fn_after_assign(masked, rhs_start, limit, name, def_start):
    """If `masked[rhs_start:limit]` starts a function/arrow (optionally wrapped
    in `memo(...)` / `forwardRef(...)`), return a function dict; else None."""
    p = _skip_ws(masked, rhs_start, limit)
    # Optional `React.memo(...)` / `memo(...)` / `React.forwardRef(...)` / `forwardRef(...)`
    wrap = re.match(r"(?:React\.)?(?:memo|forwardRef)\b", masked[p:limit])
    if wrap:
        p = _skip_ws(masked, p + wrap.end(), limit)
        if p < limit and masked[p] == "<":
            gt = _match_close_masked(masked, p, limit)
            if gt < 0:
                return None
            p = _skip_ws(masked, gt + 1, limit)
        if p < limit and masked[p] == "(":
            close_wrap = _match_close_masked(masked, p, limit)
            if close_wrap < 0:
                return None
            inner = _parse_fn_after_assign(masked, p + 1, close_wrap,
                                           name, def_start)
            if inner is not None:
                inner["outer_end"] = close_wrap + 1
            return inner
        return None
    if re.match(r"async\b", masked[p:limit]):
        p = _skip_ws(masked, p + 5, limit)
    if re.match(r"function\b", masked[p:limit]):
        p = _skip_ws(masked, p + 8, limit)
        if p < limit and masked[p] == "*":
            p = _skip_ws(masked, p + 1, limit)
        nm = _IDENT_RE.match(masked, p, limit)
        if nm:
            p = _skip_ws(masked, nm.end(), limit)
        if p < limit and masked[p] == "<":
            gt = _match_close_masked(masked, p, limit)
            if gt < 0:
                return None
            p = _skip_ws(masked, gt + 1, limit)
        if p >= limit or masked[p] != "(":
            return None
        rp = _match_close_masked(masked, p, limit)
        if rp < 0:
            return None
        params_text = masked[p + 1:rp]
        q = _skip_ws(masked, rp + 1, limit)
        if q < limit and masked[q] == ":":
            # Skip return type up to `{` at depth 0
            q = _find_depth0_char(masked, q + 1, limit, "{")
            if q < 0:
                return None
        if q >= limit or masked[q] != "{":
            return None
        rb = _match_close_masked(masked, q, limit)
        if rb < 0:
            return None
        return _make_fn(name, def_start, params_text, q + 1, rb, True, rb + 1)
    # Optional generic `<T,>` before arrow params
    if p < limit and masked[p] == "<":
        gt = _match_close_masked(masked, p, limit)
        if gt < 0:
            return None
        p = _skip_ws(masked, gt + 1, limit)
    params_text = None
    if p < limit and masked[p] == "(":
        rp = _match_close_masked(masked, p, limit)
        if rp < 0:
            return None
        params_text = masked[p + 1:rp]
        q = _skip_ws(masked, rp + 1, limit)
        if q < limit and masked[q] == ":":
            q = _find_depth0_arrow(masked, q + 1, limit)
            if q < 0:
                return None
        if masked[q:q + 2] != "=>":
            return None
        arrow_end = q + 2
    else:
        im = _IDENT_RE.match(masked, p, limit)
        if not im:
            return None
        q = _skip_ws(masked, im.end(), limit)
        if masked[q:q + 2] != "=>":
            return None
        params_text = im.group(0)
        arrow_end = q + 2
    b = _skip_ws(masked, arrow_end, limit)
    if b < limit and masked[b] == "{":
        rb = _match_close_masked(masked, b, limit)
        if rb < 0:
            return None
        return _make_fn(name, def_start, params_text, b + 1, rb, True, rb + 1)
    end_expr = _concise_arrow_end(masked, b, limit)
    return _make_fn(name, def_start, params_text, b, end_expr, False, end_expr)


def _find_depth0_char(masked, pos, limit, target):
    depth = 0
    j = pos
    while j < limit:
        c = masked[j]
        if c == "=" and masked[j:j + 2] == "=>":
            j += 2
            continue
        if depth == 0 and c == target:
            return j
        if c in "({[":
            depth += 1
        elif c in ")}]":
            if depth == 0:
                return -1
            depth -= 1
        j += 1
    return -1


def _find_depth0_arrow(masked, pos, limit):
    depth = 0
    j = pos
    while j < limit:
        c = masked[j]
        if depth == 0 and masked[j:j + 2] == "=>":
            return j
        if c in "({[":
            depth += 1
        elif c in ")}]":
            if depth == 0:
                return -1
            depth -= 1
        elif depth == 0 and c in ";=":
            return -1
        j += 1
    return -1


def _find_decl_eq(masked, pos, limit):
    """After `const/let/var name`, skip optional `: Type` and return index of
    the initializer `=`, or -1 if none."""
    p = _skip_ws(masked, pos, limit)
    if p < limit and masked[p] == ":":
        depth = 0
        j = p + 1
        while j < limit:
            c = masked[j]
            if c == "=" and masked[j:j + 2] == "=>":
                j += 2
                continue
            if c in "({[<":
                depth += 1
            elif c in ")}]>":
                depth = max(0, depth - 1)
            elif depth == 0 and c == "=":
                return j
            elif depth == 0 and c in ";\n":
                if c == ";":
                    return -1
            j += 1
        return -1
    if p < limit and masked[p] == "=" and masked[p:p + 2] not in ("==", "=>"):
        return p
    return -1


def _make_fn(name, def_start, params_text, body_start, body_end, is_block,
             outer_end):
    all_bound, first_plain, prop_to_local, rest_name, excl = _parse_params(
        params_text)
    return {
        "name": name,
        "def_start": def_start,
        "body_start": body_start,
        "body_end": body_end,
        "is_block": is_block,
        "outer_end": outer_end,
        "all_bound": all_bound,
        "first_plain": first_plain,
        "prop_to_local": prop_to_local,
        "rest_name": rest_name,
        "excluded_props": excl,
    }


def _find_direct_children(masked, scope_start, scope_end, *,
                          top_level=False):
    """Scan `masked[scope_start:scope_end]` at brace depth 0 of this scope and
    return `(child_fns, child_blocks)` — immediate nested functions (named or
    anonymous) and immediate nested `{ ... }` blocks outside child functions.
    When `top_level=True`, only named file-level declarations are collected."""
    child_fns, child_blocks = [], []
    i = scope_start
    while i < scope_end:
        c = masked[i]
        # Skip `type X = ...` and `interface X { ... }` declarations
        if (c == "t" and re.match(r"type\s+[A-Za-z_$]", masked[i:scope_end])
                and (i == scope_start or not (masked[i - 1].isalnum() or masked[i - 1] in "_$."))):
            eq = _find_depth0_char(masked, i, scope_end, "=")
            if eq >= 0:
                j = _skip_ws(masked, eq + 1, scope_end)
                if j < scope_end and masked[j] == "{":
                    rb = _match_close_masked(masked, j, scope_end)
                    i = rb + 1 if rb >= 0 else scope_end
                    continue
        if (c == "i" and re.match(r"interface\s+[A-Za-z_$]", masked[i:scope_end])
                and (i == scope_start or not (masked[i - 1].isalnum() or masked[i - 1] in "_$."))):
            lb = _find_depth0_char(masked, i, scope_end, "{")
            if lb >= 0:
                rb = _match_close_masked(masked, lb, scope_end)
                i = rb + 1 if rb >= 0 else scope_end
                continue

        # Named `function Name(...) { ... }` (optionally `async`)
        if (c in "af" and (i == scope_start or not (masked[i - 1].isalnum() or masked[i - 1] in "_$."))):
            fm = re.match(r"(?:async\s+)?function\b(?:\s*\*)?\s*(\w+)?",
                          masked[i:scope_end])
            if fm:
                fn_name = fm.group(1)
                if not top_level or fn_name:
                    p = _skip_ws(masked, i + fm.end(), scope_end)
                    if p < scope_end and masked[p] == "<":
                        gt = _match_close_masked(masked, p, scope_end)
                        p = _skip_ws(masked, gt + 1, scope_end) if gt >= 0 else scope_end
                    if p < scope_end and masked[p] == "(":
                        rp = _match_close_masked(masked, p, scope_end)
                        if rp >= 0:
                            q = _skip_ws(masked, rp + 1, scope_end)
                            if q < scope_end and masked[q] == ":":
                                q = _find_depth0_char(masked, q + 1, scope_end, "{")
                            if q >= 0 and q < scope_end and masked[q] == "{":
                                rb = _match_close_masked(masked, q, scope_end)
                                if rb >= 0:
                                    child_fns.append(_make_fn(
                                        fn_name, i, masked[p + 1:rp],
                                        q + 1, rb, True, rb + 1))
                                    i = rb + 1
                                    continue

        # Named `const/let/var Name [: Type] = <fn or arrow>`
        if (c in "clv" and (i == scope_start or not (masked[i - 1].isalnum() or masked[i - 1] in "_$."))):
            vm = re.match(r"(?:const|let|var)\s+([A-Za-z_$]\w*)\b",
                          masked[i:scope_end])
            if vm:
                eq = _find_decl_eq(masked, i + vm.end(), scope_end)
                if eq >= 0:
                    fn = _parse_fn_after_assign(masked, eq + 1, scope_end,
                                                vm.group(1), i)
                    if fn is not None:
                        child_fns.append(fn)
                        i = fn["outer_end"]
                        continue
                    # Skip the `: Type` annotation before `=` so type arrows aren't misread
                    i = eq + 1
                    continue

        if not top_level:
            # Anonymous arrow function `(params) => ...` or `async (params) => ...`
            if c == "(" or (c == "a" and re.match(r"async\s*\(", masked[i:scope_end])
                            and (i == scope_start or not (masked[i - 1].isalnum() or masked[i - 1] in "_$."))):
                fn = _parse_fn_after_assign(masked, i, scope_end, None, i)
                if fn is not None:
                    child_fns.append(fn)
                    i = fn["outer_end"]
                    continue
            # Single-param arrow `ident => ...`
            if (c.isalpha() or c in "_$") and (
                    i == scope_start or not (masked[i - 1].isalnum() or masked[i - 1] in "_$.")):
                im = _IDENT_RE.match(masked, i, scope_end)
                if im and im.group(0) not in _EXPR_KEYWORDS and im.group(0) not in (
                        "const", "let", "var", "function", "async", "type", "interface"):
                    q = _skip_ws(masked, im.end(), scope_end)
                    if masked[q:q + 2] == "=>":
                        fn = _parse_fn_after_assign(masked, i, scope_end, None, i)
                        if fn is not None:
                            child_fns.append(fn)
                            i = fn["outer_end"]
                            continue

        if c == "{":
            rb = _match_close_masked(masked, i, scope_end)
            if rb >= 0:
                if not top_level:
                    child_blocks.append((i, rb))
                i = rb + 1
                continue
        i += 1
    return child_fns, child_blocks


def _strip_expr_wrappers(expr):
    """Strip outer parens, trailing `!`, and trailing `as <Type>`."""
    s = expr.strip()
    while True:
        prev = s
        while s.startswith("(") and s.endswith(")") and (
                _match_close_masked(s, 0) == len(s) - 1):
            s = s[1:-1].strip()
        if s.endswith("!"):
            s = s[:-1].strip()
        as_m = re.search(r"\s+as\s+[A-Za-z_$][\w$<>\[\]|&\s,?:{}().]*$", s)
        if as_m:
            # Only strip `as` at top-level depth 0
            prefix = s[:as_m.start()]
            if (prefix.count("(") == prefix.count(")")
                    and prefix.count("{") == prefix.count("}")
                    and prefix.count("[") == prefix.count("]")):
                s = prefix.strip()
        if s == prev:
            break
    return s


def _matches_tracked(expr_masked, expr_code, tracked_vars, tracked_props_objs,
                     prop_name):
    """Whether `expr` evaluates to one of `tracked_vars` or
    `props.<prop_name>` for a tracked props object."""
    s = _strip_expr_wrappers(expr_masked)
    if not s:
        return False
    if _IDENT_RE.fullmatch(s):
        return s in tracked_vars
    pm = re.fullmatch(r"([A-Za-z_$]\w*)\s*\??\.\s*([A-Za-z_$]\w*)", s)
    if pm:
        obj, prop = pm.group(1), pm.group(2)
        return (prop == prop_name and obj in tracked_props_objs
                and prop_name not in tracked_props_objs[obj])
    bm = re.fullmatch(r"([A-Za-z_$]\w*)\s*\??\.\s*\[\s*['\"]\s*['\"]\s*\]|"
                      r"([A-Za-z_$]\w*)\s*\[\s*['\"]\s*['\"]\s*\]", s)
    if bm:
        obj = bm.group(1) or bm.group(2)
        cm = re.search(r"\[\s*['\"]([^'\"]+)['\"]\s*\]", expr_code)
        if cm and cm.group(1) == prop_name and obj in tracked_props_objs:
            return prop_name not in tracked_props_objs[obj]
    # Logical fallback `a ?? b` / `a || b` / `cond && b` / ternary `c ? a : b`
    for op in ("??", "||"):
        parts = _split_top_level(s, op)
        if len(parts) > 1:
            cparts = _split_top_level(_strip_expr_wrappers(expr_code), op)
            return any(_matches_tracked(p, cp, tracked_vars,
                                        tracked_props_objs, prop_name)
                       for p, cp in zip(parts, cparts))
    and_parts = _split_top_level(s, "&&")
    if len(and_parts) > 1:
        cparts = _split_top_level(_strip_expr_wrappers(expr_code), "&&")
        return _matches_tracked(and_parts[-1], cparts[-1], tracked_vars,
                                tracked_props_objs, prop_name)
    # Ternary `cond ? then_e : else_e` — never match on `cond` alone
    depth = 0
    q_idx = -1
    for idx, ch in enumerate(s):
        if ch in "({[":
            depth += 1
        elif ch in ")}]":
            depth = max(0, depth - 1)
        elif depth == 0 and ch == "?" and s[idx:idx + 2] not in ("??", "?."):
            q_idx = idx
            break
    if q_idx >= 0:
        rest = s[q_idx + 1:]
        colon_parts = _split_top_level(rest, ":")
        if len(colon_parts) >= 2:
            then_s = colon_parts[0]
            else_s = ":".join(colon_parts[1:])
            return (
                _matches_tracked(then_s, then_s, tracked_vars,
                                 tracked_props_objs, prop_name)
                or _matches_tracked(else_s, else_s, tracked_vars,
                                    tracked_props_objs, prop_name)
            )
    return False


def _first_call_arg(masked, open_paren, limit):
    """Return `(arg_start, arg_end, has_more)` for the first argument of a
    call whose `(` is at `open_paren`."""
    close_p = _match_close_masked(masked, open_paren, limit)
    if close_p < 0:
        return None
    depth = 0
    j = open_paren + 1
    while j < close_p:
        c = masked[j]
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth = max(0, depth - 1)
        elif depth == 0 and c == ",":
            return (open_paren + 1, j, True)
        j += 1
    return (open_paren + 1, close_p, False)


def _method_after(code, masked, at):
    """The HTTP method of a `fetch(...)` call whose first argument ends at
    `at`."""
    n = len(masked)
    p = _skip_ws(masked, at, n)
    if p < n and masked[p] == ")":
        return "GET"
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
    for m in re.finditer(r"\bmethod\s*:\s*", masked[at:j]):
        lit_m = re.match(r"['\"]([A-Z]+)['\"]", code[at + m.end():j])
        if lit_m:
            return lit_m.group(1)
    return "GET"


def _add_methods(target, key, new_methods):
    changed = False
    cur = target.setdefault(key, [])
    for m in new_methods:
        if m not in cur:
            cur.append(m)
            changed = True
    return changed


def _analyze_scope(code, masked, jsx_attrs, scope_start, scope_end,
                   tracked_vars, tracked_props_objs, prop_name,
                   global_helpers, local_helpers, local_reads,
                   component_url_methods, component_href_methods):
    """Lexically-scoped dataflow inside `masked[scope_start:scope_end]`:
    returns the ordered list of HTTP methods performed on the tracked
    variable / prop value (respecting shadowing, local aliases, local
    helpers, closures, `useConsoleRead()`, and transitive JSX components)."""
    if not tracked_vars and not tracked_props_objs:
        return []
    child_fns, child_blocks = _find_direct_children(
        masked, scope_start, scope_end, top_level=False)

    # Intervals belonging to direct child functions or child blocks
    excluded = sorted(
        [(fn["def_start"], fn["outer_end"]) for fn in child_fns]
        + [(bs, be + 1) for bs, be in child_blocks]
    )

    def in_excluded(pos):
        for a, b in excluded:
            if a <= pos < b:
                return True
            if a > pos:
                break
        return False

    # Build a view of only THIS scope's direct text (child spans blanked)
    own = list(masked[scope_start:scope_end])
    for a, b in excluded:
        for k in range(max(a, scope_start) - scope_start,
                       min(b, scope_end) - scope_start):
            if own[k] not in "\r\n":
                own[k] = " "
    own_text = "".join(own)

    # Working copies so block shadowing never leaks to sibling/outer scopes
    cur_vars = set(tracked_vars)
    cur_props = dict(tracked_props_objs)
    cur_helpers = dict(local_helpers)
    cur_reads = set(local_reads)

    # Collect local `useConsoleRead()` bindings in this scope
    for m in re.finditer(
            r"\b(?:const|let|var)\s+(\w+)(?:\s*:[^=;\n]+)?\s*=\s*useConsoleRead\(\s*\)",
            own_text):
        cur_reads.add(m.group(1))

    # Analyze named local helper functions defined in this scope (fixed point)
    named_local_fns = [fn for fn in child_fns if fn["name"] and fn["first_plain"]]
    for _ in range(len(named_local_fns) + 1):
        changed = False
        for fn in named_local_fns:
            found = _analyze_scope(
                code, masked, jsx_attrs, fn["body_start"], fn["body_end"],
                {fn["first_plain"]}, {}, prop_name,
                global_helpers, cur_helpers, cur_reads,
                component_url_methods, component_href_methods,
            )
            if found and _add_methods(cur_helpers, fn["name"], found):
                changed = True
        if not changed:
            break

    # Collect block-local declared names for TDZ shadowing before statements:
    # any `const/let/var` declaring a name shadows outer bindings in this scope
    # (destructuring/simple aliases from tracked values re-add themselves below).
    events = []  # (pos, kind, payload)

    # 1) Variable declarations in this scope (`const/let/var`, skipping `for (...)` headers)
    for m in re.finditer(r"\b(?:const|let|var)\b", own_text):
        abs_start = scope_start + m.start()
        if in_excluded(abs_start):
            continue
        before_kw = own_text[:m.start()].rstrip()
        if re.search(r"\bfor\s*(?:await\s*)?\($", before_kw):
            continue
        p = _skip_ws(masked, scope_start + m.end(), scope_end)
        if p >= scope_end:
            continue
        if masked[p] == "{":
            rb = _match_close_masked(masked, p, scope_end)
            if rb < 0:
                continue
            pat = masked[p:rb + 1]
            eq = _find_decl_eq(masked, rb + 1, scope_end)
            if eq < 0:
                continue
            rhs_end = _concise_arrow_end(masked, eq + 1, scope_end)
            events.append((abs_start, "decl_destr",
                           (pat, eq + 1, rhs_end)))
        elif masked[p] == "[":
            rb = _match_close_masked(masked, p, scope_end)
            if rb >= 0:
                events.append((abs_start, "decl_shadow",
                               _binding_names(masked[p:rb + 1])))
        else:
            nm = _IDENT_RE.match(masked, p, scope_end)
            if nm:
                eq = _find_decl_eq(masked, nm.end(), scope_end)
                if eq >= 0:
                    rhs_end = _concise_arrow_end(masked, eq + 1, scope_end)
                    events.append((abs_start, "decl_var",
                                   (nm.group(0), eq + 1, rhs_end)))
                else:
                    events.append((abs_start, "decl_shadow", {nm.group(0)}))

    # Pre-apply TDZ shadowing for names declared in this scope that are NOT
    # themselves aliased from an outer tracked name (wait: in JS `const url = x`
    # ALWAYS shadows outer `url`, even if `x` is something else!).
    for _pos, ekind, payload in events:
        if ekind == "decl_var":
            vname, _rs, _re = payload
            cur_vars.discard(vname)
            cur_props.pop(vname, None)
        elif ekind == "decl_destr":
            pat, _rs, _re = payload
            for bname in _binding_names(pat):
                cur_vars.discard(bname)
                cur_props.pop(bname, None)
        elif ekind == "decl_shadow":
            for bname in payload:
                cur_vars.discard(bname)
                cur_props.pop(bname, None)

    # 2) Direct reassignments `ident = rhs` in this scope (not JSX attr, not decl)
    decl_starts = {pos for pos, _, _ in events}
    jsx_attr_starts = {vs - 1 for vs, _ve, _t, _a, _k in jsx_attrs}
    for m in re.finditer(
            r"(?<![A-Za-z0-9_$.])([A-Za-z_$]\w*)\s*=(?![=>])", own_text):
        abs_pos = scope_start + m.start()
        if in_excluded(abs_pos):
            continue
        # Ignore JSX attribute `attr=` and `const/let/var ident =`
        before_m = own_text[:m.start()].rstrip()
        if re.search(r"\b(?:const|let|var)$", before_m):
            continue
        eq_pos = scope_start + m.end() - 1
        nxt_non_ws = _skip_ws(masked, eq_pos + 1, scope_end)
        if nxt_non_ws in jsx_attr_starts:
            continue
        if any(vs == nxt_non_ws for vs, _ve, _t, _a, k in jsx_attrs if k == "lit"):
            continue
        # Ignore `<Tag attr=...` where previous token is a tag or attribute
        if abs_pos in decl_starts:
            continue
        rhs_end = _concise_arrow_end(masked, eq_pos + 1, scope_end)
        events.append((abs_pos, "assign", (m.group(1), eq_pos + 1, rhs_end)))

    # 3) Direct function calls `callee(` (or `window.fetch(` / `globalThis.fetch(`)
    for m in re.finditer(
            r"(?<![A-Za-z0-9_$.])(?:(?:window|globalThis)\.(fetch)|([A-Za-z_$]\w*))\s*\(",
            own_text):
        abs_pos = scope_start + m.start()
        if in_excluded(abs_pos):
            continue
        callee = m.group(1) or m.group(2)
        if callee in ("if", "for", "while", "switch", "catch", "function",
                      "return", "typeof"):
            continue
        open_p = scope_start + m.end() - 1
        events.append((abs_pos, "call", (callee, open_p)))

    # 4) Direct JSX attributes whose `{` sits directly in this scope
    for vs, ve, tag_name, attr_name, akind in jsx_attrs:
        if akind == "lit":
            continue
        brace_pos = vs - 1
        if scope_start <= brace_pos < scope_end and not any(
                a < brace_pos < b for a, b in excluded):
            events.append((brace_pos, "jsx_attr",
                           (vs, ve, tag_name, attr_name, akind)))

    # 5) Child blocks `{ ... }` and child functions
    for bs, be in child_blocks:
        # Check if preceded by `catch (e)` or `for (const/let/var x ...)` so
        # header bindings shadow only inside that block.
        before_b = masked[scope_start:bs].rstrip()
        block_shadows = set()
        cm = re.search(r"\bcatch\s*\(([^)]+)\)$", before_b)
        if cm:
            block_shadows |= _binding_names(cm.group(1))
        elif before_b.endswith(")"):
            # Scan back to matching `(` for `for (...)`
            depth_p, k = 0, len(before_b) - 1
            while k >= 0:
                if before_b[k] == ")":
                    depth_p += 1
                elif before_b[k] == "(":
                    depth_p -= 1
                    if depth_p == 0:
                        break
                k -= 1
            if k >= 0 and re.search(r"\bfor(?:\s+await)?\s*$", before_b[:k]):
                hdr = before_b[k + 1:-1].strip()
                hm = re.match(r"(?:const|let|var)\s+(.+?)(?:\s+(?:of|in)\b|=|;)",
                              hdr)
                if hm:
                    block_shadows |= _binding_names(hm.group(1))
        events.append((bs, "block", (bs + 1, be, block_shadows)))
    for fn in child_fns:
        events.append((fn["def_start"], "fn", fn))

    events.sort(key=lambda e: e[0])
    methods = []

    def record(ms):
        for m in ms:
            if m not in methods:
                methods.append(m)

    all_helpers = {**global_helpers, **cur_helpers}

    # Process declarations/assignments/sinks/blocks in source order; defer
    # closures inside `child_fns` until local `const` aliases are visible too
    # (hoisted `function release()` may reference aliases declared in scope),
    # while honoring reassignments that overwrite a tracked variable.
    deferred_closures = []
    overwritten_vars = set()
    for _pos, ekind, payload in events:
        if ekind == "decl_var":
            vname, rs, re_ = payload
            rhs_m = _strip_expr_wrappers(masked[rs:re_])
            rhs_c = _strip_expr_wrappers(code[rs:re_])
            if _IDENT_RE.fullmatch(rhs_m) and rhs_m in cur_props:
                cur_props[vname] = cur_props[rhs_m]
            elif _matches_tracked(rhs_m, rhs_c, cur_vars, cur_props, prop_name):
                cur_vars.add(vname)
        elif ekind == "decl_destr":
            pat, rs, re_ = payload
            rhs_m = _strip_expr_wrappers(masked[rs:re_])
            if _IDENT_RE.fullmatch(rhs_m) and rhs_m in cur_props:
                parent_excl = cur_props[rhs_m]
                p2l, rest, excl = _parse_destructuring_props(pat)
                if prop_name in p2l and prop_name not in parent_excl:
                    cur_vars.add(p2l[prop_name])
                if rest and prop_name not in parent_excl and prop_name not in excl:
                    cur_props[rest] = parent_excl | excl
        elif ekind == "assign":
            vname, rs, re_ = payload
            rhs_m = _strip_expr_wrappers(masked[rs:re_])
            rhs_c = _strip_expr_wrappers(code[rs:re_])
            if _IDENT_RE.fullmatch(rhs_m) and rhs_m in cur_props:
                cur_props[vname] = cur_props[rhs_m]
                overwritten_vars.discard(vname)
            elif _matches_tracked(rhs_m, rhs_c, cur_vars, cur_props, prop_name):
                cur_vars.add(vname)
                overwritten_vars.discard(vname)
            else:
                cur_vars.discard(vname)
                cur_props.pop(vname, None)
                overwritten_vars.add(vname)
        elif ekind == "call":
            callee, open_p = payload
            arg = _first_call_arg(masked, open_p, scope_end)
            if arg is None:
                continue
            a_start, a_end, _more = arg
            if not _matches_tracked(masked[a_start:a_end], code[a_start:a_end],
                                    cur_vars, cur_props, prop_name):
                continue
            if callee == "fetch":
                record([_method_after(code, masked, a_end)])
            elif callee in cur_reads:
                record(["GET"])
            elif callee in all_helpers:
                record(all_helpers[callee])
        elif ekind == "jsx_attr":
            vs, ve, tag_name, attr_name, akind = payload
            if akind == "spread":
                spr = masked[vs:ve].strip()
                if spr.startswith("..."):
                    obj = _strip_expr_wrappers(spr[3:])
                    if (_IDENT_RE.fullmatch(obj) and obj in cur_props
                            and prop_name not in cur_props[obj]):
                        if prop_name == "url" and tag_name in component_url_methods:
                            record(component_url_methods[tag_name])
                        elif prop_name == "href":
                            if tag_name == "a":
                                record(["GET"])
                            elif tag_name in component_href_methods:
                                record(component_href_methods[tag_name])
            elif attr_name == "url" and tag_name in component_url_methods:
                if _matches_tracked(masked[vs:ve], code[vs:ve],
                                    cur_vars, cur_props, prop_name):
                    record(component_url_methods[tag_name])
            elif prop_name == "href" and attr_name == "href":
                if _matches_tracked(masked[vs:ve], code[vs:ve],
                                    cur_vars, cur_props, prop_name):
                    if tag_name == "a":
                        record(["GET"])
                    elif tag_name in component_href_methods:
                        record(component_href_methods[tag_name])
        elif ekind == "block":
            b_start, b_end, block_shadows = payload
            b_vars = cur_vars - block_shadows
            b_props = {k: v for k, v in cur_props.items()
                       if k not in block_shadows}
            record(_analyze_scope(
                code, masked, jsx_attrs, b_start, b_end,
                b_vars, b_props, prop_name,
                global_helpers, cur_helpers, cur_reads,
                component_url_methods, component_href_methods,
            ))
        elif ekind == "fn":
            deferred_closures.append((payload, set(cur_vars), dict(cur_props)))

    for fn, snap_vars, snap_props in deferred_closures:
        use_vars = ((snap_vars | cur_vars) - overwritten_vars) - fn["all_bound"]
        use_props = {k: v for k, v in {**snap_props, **cur_props}.items()
                     if k not in overwritten_vars and k not in fn["all_bound"]}
        if use_vars or use_props:
            record(_analyze_scope(
                code, masked, jsx_attrs, fn["body_start"], fn["body_end"],
                use_vars, use_props, prop_name,
                global_helpers, cur_helpers, cur_reads,
                component_url_methods, component_href_methods,
            ))
    return methods


def _strip_template_spans(s):
    """Replace balanced template literals `` `...` `` (including `${...}`) in
    a `masked` slice with spaces so `${...}` braces inside an earlier ternary
    branch are not mistaken for statement blocks."""
    out = list(s)
    i, n = 0, len(s)
    while i < n:
        if s[i] == "`":
            j, depth = i + 1, 0
            while j < n:
                if s[j:j + 2] == "${" and depth == 0:
                    depth = 1
                    j += 2
                elif depth > 0:
                    if s[j] == "{":
                        depth += 1
                    elif s[j] == "}":
                        depth -= 1
                    j += 1
                elif s[j] == "`":
                    j += 1
                    break
                else:
                    j += 1
            for k in range(i + 1, min(j - 1, n)):
                if out[k] not in "\r\n":
                    out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def _is_direct_jsx_expr_literal(masked, expr_start, lit_start):
    """Whether a literal at `lit_start` inside a JSX attribute expression
    `attr={...}` starting at `expr_start` is directly a value of that
    attribute (plain literal, parenthesized, or ternary/logical branch — never
    an argument to an unrelated function call inside the attribute)."""
    gap = _strip_template_spans(masked[expr_start:lit_start])
    depth = 0
    for idx, ch in enumerate(gap):
        if ch in "{[":
            return False
        if ch in "}]":
            return False
        if ch == "(":
            prev = gap[:idx].rstrip()
            if prev and (prev[-1].isalnum() or prev[-1] in "_$])."):
                return False
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    tail = gap.rstrip()
    if not tail:
        return True
    if tail[-1] in "(?:":
        return True
    if tail.endswith(("&&", "||", "??")):
        return True
    return False


def _assigned_var_for_literal(masked, lit_start):
    """If the literal at `lit_start` is part of the initializer expression of
    a `const`/`let`/`var <name> = <expr>` statement (direct RHS or conditional
    branch, never across a statement boundary or inside a function call),
    return `(var_name, decl_start, eq_end)`; else None."""
    window_start = max(0, lit_start - 500)
    prefix = masked[window_start:lit_start]
    found = list(re.finditer(
        r"\b(?:const|let|var)\s+([A-Za-z_$]\w*)(?:\s*:[^=;\n]+)?\s*=(?![=>])",
        prefix))
    if not found:
        return None
    m = found[-1]
    raw_gap = prefix[m.end():]
    if len(raw_gap) >= 300:
        return None
    gap = _strip_template_spans(raw_gap)
    if re.search(r"[;{}]|\b(?:const|let|var|return|function)\b", gap):
        return None
    # Reject a second assignment `=` in the gap (allow `==`, `===`, `!=`, `<=`, `>=`, `=>`)
    if re.search(r"(?<![=!<>])=(?![=>])", gap):
        return None
    if not _is_direct_jsx_expr_literal(prefix, m.end(), len(prefix)):
        return None
    return (m.group(1), window_start + m.start(), window_start + m.end())


def _enclosing_brace_span(masked, pos, outer_start, outer_end):
    """Find the innermost `{ ... }` span within `[outer_start, outer_end)`
    enclosing `pos`, else `(outer_start, outer_end)`."""
    stack = []
    for idx in range(outer_start, pos):
        c = masked[idx]
        if c == "{":
            stack.append(idx)
        elif c == "}" and stack:
            stack.pop()
    if stack:
        lb = stack[-1]
        rb = _match_close_masked(masked, lb, outer_end)
        if rb >= pos:
            return (lb + 1, rb)
    return (outer_start, outer_end)


def screen_calls(text):
    """What a screen's source CALLS: [(method, url template)], read from its
    code with comments removed. A literal is a call only where it is one:
    the first argument of `fetch(`, `fetch(\\n`, a `useConsoleRead()` reader,
    or a file-level helper that fetches its first parameter (its method read
    from that fetch); a `url` JSX prop on a component defined in the file that
    actually fetches its `url` prop (directly, via a local alias/helper/closure,
    or via a child component that fetches it); an `href` link on `<a>` (or a
    component forwarding `href` to `<a>`) (GET); or a literal assigned to a
    name that scope then fetches. A fetch's method is its options' `method: '...'`,
    else GET. Anything else (a literal in a comment, a display component's
    `url` prop, a constant never fetched) is no call."""
    code, masked, lits, jsx_attrs = _scan_tsx(text)

    # Top-level functions and React components defined in the file
    top_fns, _ = _find_direct_children(masked, 0, len(masked), top_level=True)

    # A name the file binds to the console's read hook
    # (`web/src/console/session.ts::useConsoleRead`, ruling 213, #534) is a
    # fetch of its one argument, GET: since every console read needs the
    # seat, each screen's reads go through it so a 401 ends the session.
    reads = {m.group(1) for m in re.finditer(
        r"\b(?:const|let|var)\s+(\w+)(?:\s*:[^=;\n]+)?\s*=\s*useConsoleRead\(\s*\)",
        masked)}

    # 1) File-level helpers that fetch their first positional parameter (fixed point)
    helpers = {}
    helper_candidates = [fn for fn in top_fns if fn["name"] and fn["first_plain"]]
    for _ in range(len(helper_candidates) + 1):
        changed = False
        for fn in helper_candidates:
            found = _analyze_scope(
                code, masked, jsx_attrs, fn["body_start"], fn["body_end"],
                {fn["first_plain"]}, {}, "url",
                helpers, {}, reads, {}, {},
            )
            if found and _add_methods(helpers, fn["name"], found):
                changed = True
        if not changed:
            break

    # 1b) Propagate helper-valued callback props (e.g. RecordRequests passing
    # `const act = async (url, ...) => { fetch(url, { method: 'POST' }) }` via
    # `<AnswerAct act={act} />` through `<Item act={act} />`).
    comp_local_helpers = {}
    comp_helper_props = {}
    comp_candidates = [fn for fn in top_fns if fn["name"]]
    for fn in comp_candidates:
        cfns, _ = _find_direct_children(
            masked, fn["body_start"], fn["body_end"], top_level=False)
        lh = {}
        local_reads = {m.group(1) for m in re.finditer(
            r"\b(?:const|let|var)\s+(\w+)(?:\s*:[^=;\n]+)?\s*=\s*useConsoleRead\(\s*\)",
            masked[fn["body_start"]:fn["body_end"]])}
        for cfn in cfns:
            if cfn["name"] and cfn["first_plain"]:
                found = _analyze_scope(
                    code, masked, jsx_attrs, cfn["body_start"], cfn["body_end"],
                    {cfn["first_plain"]}, {}, "url",
                    helpers, lh, local_reads, {}, {},
                )
                if found:
                    _add_methods(lh, cfn["name"], found)
        comp_local_helpers[fn["name"]] = lh
    for _ in range(len(comp_candidates) + 1):
        changed = False
        for fn in comp_candidates:
            avail = {**helpers, **comp_local_helpers.get(fn["name"], {})}
            for prop_k, ms in comp_helper_props.get(fn["name"], {}).items():
                if prop_k in fn["prop_to_local"]:
                    avail[fn["prop_to_local"][prop_k]] = ms
            if not avail:
                continue
            for vs, ve, tag_name, attr_name, akind in jsx_attrs:
                if (akind == "expr" and attr_name is not None
                        and fn["body_start"] <= vs <= fn["body_end"]):
                    expr = _strip_expr_wrappers(masked[vs:ve])
                    if expr in avail:
                        tgt = comp_helper_props.setdefault(tag_name, {})
                        if _add_methods(tgt, attr_name, avail[expr]):
                            changed = True
        if not changed:
            break

    # 2) Per-component `url` and `href` prop-fetching bindings (fixed point)
    component_url_methods = {}
    component_href_methods = {}
    for _ in range(len(comp_candidates) + 1):
        changed = False
        for fn in comp_candidates:
            fn_helpers = dict(comp_local_helpers.get(fn["name"], {}))
            for prop_k, ms in comp_helper_props.get(fn["name"], {}).items():
                if prop_k in fn["prop_to_local"]:
                    _add_methods(fn_helpers, fn["prop_to_local"][prop_k], ms)
            for prop_name, table in (
                ("url", component_url_methods),
                ("href", component_href_methods),
            ):
                init_vars, init_props = set(), {}
                if fn["first_plain"]:
                    init_props[fn["first_plain"]] = frozenset()
                else:
                    if prop_name in fn["prop_to_local"]:
                        init_vars.add(fn["prop_to_local"][prop_name])
                    if fn["rest_name"] and prop_name not in fn["excluded_props"]:
                        init_props[fn["rest_name"]] = fn["excluded_props"]
                if not init_vars and not init_props:
                    continue
                found = _analyze_scope(
                    code, masked, jsx_attrs, fn["body_start"], fn["body_end"],
                    init_vars, init_props, prop_name,
                    helpers, fn_helpers, set(),
                    component_url_methods, component_href_methods,
                )
                if found and _add_methods(table, fn["name"], found):
                    changed = True
        if not changed:
            break

    # 3) Scope-local verification for `const/let/var name = <literal>` bindings
    decl_methods_cache = {}

    def methods_for_decl(var_name, decl_start, eq_end):
        key = (var_name, decl_start)
        if key in decl_methods_cache:
            return decl_methods_cache[key]
        owner = None
        for fn in top_fns:
            if fn["body_start"] <= decl_start < fn["body_end"]:
                owner = fn
                break
        if owner is not None:
            o_start, o_end = owner["body_start"], owner["body_end"]
            fn_helpers = dict(comp_local_helpers.get(owner["name"], {}))
            for prop_k, ms in comp_helper_props.get(owner["name"], {}).items():
                if prop_k in owner["prop_to_local"]:
                    _add_methods(fn_helpers, owner["prop_to_local"][prop_k], ms)
            fn_reads = {m.group(1) for m in re.finditer(
                r"\b(?:const|let|var)\s+(\w+)(?:\s*:[^=;\n]+)?\s*=\s*useConsoleRead\(\s*\)",
                masked[o_start:o_end])}
        else:
            o_start, o_end = 0, len(masked)
            fn_helpers, fn_reads = {}, reads
        _, blk_end = _enclosing_brace_span(masked, decl_start, o_start, o_end)
        rhs_end = _concise_arrow_end(masked, eq_end, blk_end)
        found = _analyze_scope(
            code, masked, jsx_attrs, rhs_end, blk_end,
            {var_name}, {}, "url",
            helpers, fn_helpers, fn_reads,
            component_url_methods, component_href_methods,
        )
        decl_methods_cache[key] = found
        return found

    def enclosing_jsx_attr(start, end):
        best = None
        for entry in jsx_attrs:
            vs, ve, _tag, _attr, akind = entry
            if vs <= start and end <= ve:
                if akind == "lit" and vs == start and ve == end:
                    if best is None or (ve - vs) < (best[1] - best[0]):
                        best = entry
                elif akind == "expr" and _is_direct_jsx_expr_literal(
                        masked, vs, start):
                    if best is None or (ve - vs) < (best[1] - best[0]):
                        best = entry
        return best

    calls = []
    for start, end, value in lits:
        if not value.startswith("/"):
            continue
        before = masked[:start].rstrip()
        methods = []
        if re.search(r"(?<![A-Za-z0-9_$.])(?:(?:window|globalThis)\.)?fetch\($",
                     before):
            methods = [_method_after(code, masked, end)]
        elif m := re.search(r"(?<![A-Za-z0-9_$.])(\w+)\($", before):
            callee = m.group(1)
            if callee in reads:
                methods = ["GET"]
            elif callee in helpers:
                methods = helpers[callee]
        elif (attr := enclosing_jsx_attr(start, end)) is not None:
            _vs, _ve, tag_name, attr_name, akind = attr
            if attr_name == "url":
                methods = component_url_methods.get(tag_name, [])
            elif attr_name == "href" and akind == "expr":
                if tag_name == "a":
                    methods = ["GET"]
                else:
                    methods = component_href_methods.get(tag_name, [])
        else:
            assigned = _assigned_var_for_literal(masked, start)
            if assigned is not None:
                var_name, decl_start, eq_end = assigned
                methods = methods_for_decl(var_name, decl_start, eq_end)
        for method in methods:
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
    "ARRAY(SELECT b.rolname::text FROM pg_auth_members m JOIN pg_roles b ON "
    "b.oid = m.roleid WHERE m.member = r.oid "
    "AND (m.inherit_option OR m.admin_option) ORDER BY 1), "
    "ARRAY(SELECT n.nspname::text FROM pg_namespace n WHERE "
    "has_schema_privilege(r.oid, n.oid, 'CREATE') ORDER BY 1), "
    "has_database_privilege(r.oid, current_database(), 'CREATE'), "
    "(SELECT count(*) FROM pg_shdepend d WHERE d.refclassid = "
    "'pg_authid'::regclass AND d.refobjid = r.oid AND d.deptype = 'o')::int "
    "FROM pg_roles r WHERE r.rolname = %s")
#: Exactly what 0116 (`db/migrations/0116_the_role_that_rls_binds.sql`) and
#: 0158 (`db/migrations/0158_spine_app_can_assume_console_reader.sql`, #464)
#: give it, and the one thing the walk's fixture adds (LOGIN, as
#: `db/apply_harness.py:972` does): NOSUPERUSER, INHERIT (CREATE ROLE's
#: default), NOCREATEROLE, NOCREATEDB, LOGIN (the fixture's), NOREPLICATION,
#: NOBYPASSRLS; a direct SET-only member of `spine_console_reader` alone
#: (`ADMIN FALSE, INHERIT FALSE, SET TRUE`), never any superuser/bypassing
#: role, never `spine_console_owner`, and zero inherited or admin memberships;
#: USAGE and never CREATE on its schemas, so CREATE in no schema; no CREATE on
#: the database; owner of nothing.
BECOME_EXPECTED = [False, True, False, False, True, False, False,
                   [READER_ROLE], [], [READER_ROLE], [], [], False, 0]
BECOME_NAMES = ("superuser", "inherits", "creates roles", "creates databases",
                "logs in", "replicates", "bypasses row security",
                "roles it can become", "superuser or bypassing roles it can "
                "become", "direct memberships",
                "inherited or admin memberships", "schemas it can create in",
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
