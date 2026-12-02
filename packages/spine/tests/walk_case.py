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
import bisect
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
#: The refused page's title and its one sentence (#812): the walk's copies
#: of `api/receipt_door.py` TITLE and REFUSED, which that file
#: (`receipt_door.py:32-33`) calls "the hand's words under ruling 100".
#: They are neither seated nor drafts; a change of either fails step R1
#: until the copy is changed with it. (`REFUSED` above is a person the
#: carrier refuses, not this sentence.)
REFUSAL_TITLE = "Report status"
REFUSAL = ("This link does not open a report here. Check that the whole link "
           "was copied. To tell the campus about a problem, make a new "
           "report.")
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
    one of `(,=:?[{!&|+;`, an arrow's `=>` (#812), or `return`), so an
    apostrophe in JSX text is text."""
    code, lits = list(text), []
    i, n = 0, len(text)

    def lead(at):
        j = at - 1
        while j >= 0 and text[j] in " \t\r\n":
            j -= 1
        return j < 0 or text[j] in _LEADS_AN_EXPRESSION or \
            text[max(0, j - 1):j + 1] == "=>" or \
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


_NAME = r"[A-Za-z_$][\w$]*"
#: Words that are followed by `(` without being a call.
_NOT_CALLS = {"if", "for", "while", "switch", "catch", "function", "return",
              "typeof", "await", "new", "void", "in", "of", "do", "else",
              "with", "yield", "delete", "case", "throw", "import", "export"}
#: A line that ends on one of these goes on to the next (no statement ends).
_GOES_ON = set("+-*/%&|^!?:=<>,.(")
#: A line that starts with one of these goes on from the line before.
_GOES_ON_FROM = set(".?:+-*/%&|^=<>,")
#: After one of these characters, or one of these words, an expression may
#: start: a `<` there opens a JSX element, a `/` a regular expression.
_EXPRESSION_AFTER = set("(,=:?[{}!&|;+-*%~^")
_EXPRESSION_AFTER_WORDS = {"return", "typeof", "case", "do", "else", "in",
                           "of", "new", "delete", "void", "throw", "yield",
                           "await", "instanceof", "default"}
#: An assignment to the name just read: `=`, an operator and `=`, `++`/`--`
#: (a TypeScript `!` before it, with a space, as in `url! = ...`).
_ASSIGNS = (r"\s*(?:!\s+)?(?:=(?![=>])|(?:\*\*|<<|>>>|>>|&&|\|\||\?\?"
            r"|[-+*/%&|^])=(?!=)|\+\+|--)")


class _Source:
    """One screen's source read as code (#812): its comments blanked
    (`_scan`), its literals, the same text with each literal's contents
    blanked too (a bracket inside a literal is no bracket), and each
    regular expression's too; the match of every bracket; every JSX
    element with its attributes in order, and the runs of JSX text (text
    is never code); every function, arrow, method and catch clause with
    its parameters; every name the source binds, with the region where
    that binding holds; and every binding the source writes after it is
    made. `sound` is False when its brackets do not pair, when a JSX
    element does not close, or when the source names `eval` (which can
    write any name): such a source is not read at all."""

    def __init__(self, text):
        self.code, lits = _scan(text)
        self.lits = {a: (b, v) for a, b, v in lits}
        self.ends = {b: a for a, b, _v in lits}
        bare = list(self.code)
        for a, b, _v in lits:
            for k in range(a + 1, b - 1):
                if bare[k] not in "\r\n":
                    bare[k] = " "
        self.bare = "".join(bare)
        self.n = len(self.bare)
        self._regexes()
        self.match, self.blocks, stack, self.sound = {}, [], [], True
        for i, ch in enumerate(self.bare):
            if ch in "([{":
                stack.append(i)
            elif ch in ")]}":
                if not stack or self.bare[stack[-1]] + ch not in ("()", "[]",
                                                                  "{}"):
                    self.sound = False
                    return
                j = stack.pop()
                self.match[i], self.match[j] = j, i
                if ch == "}":
                    self.blocks.append((j, i))
        if stack:
            self.sound = False
            return
        self.functions, self.bindings, self.tags, self.texts = [], [], [], []
        self.attr_at, self.binding_pos, self.params_open = set(), set(), set()
        self.decl_patterns, self.type_spans, self.element_end = set(), [], {}
        if not self._code(0, self.n) or re.search(
                r"(?<![\w$.])eval(?![\w$])", self.bare):
            self.sound = False
            return
        self.texts.sort()
        self._functions()
        self._catches()
        self._declarations()
        self._imports()
        for b in self.bindings:
            init = b.get("init")
            hook = self.resolve("useConsoleRead", init[0]) if init else None
            b["hook"] = bool(init and b["kind"] == "const" and re.fullmatch(
                r"useConsoleRead\(\s*\)", self.code[init[0]:init[1]].strip())
                and hook is not None and hook["kind"] == "import")
        self._writes()

    # ── reading the code ────────────────────────────────────────────────
    def ws(self, i):
        while i < self.n and self.bare[i] in " \t\r\n":
            i += 1
        return i

    def ws_back(self, i):
        while i >= 0 and self.bare[i] in " \t\r\n":
            i -= 1
        return i

    def strip(self, a, b):
        a = self.ws(a)
        while b > a and self.bare[b - 1] in " \t\r\n":
            b -= 1
        return a, b

    def split(self, a, b):
        """The comma-separated parts of `bare[a:b]` at its own depth,
        stripped; a trailing empty part dropped."""
        parts, k, start = [], a, a
        while k < b:
            ch = self.bare[k]
            if ch in "([{":
                k = self.match[k]
            elif ch == ",":
                parts.append(self.strip(start, k))
                start = k + 1
            k += 1
        last = self.strip(start, b)
        if last[0] < last[1] or parts:
            parts.append(last)
        if parts and parts[-1][0] == parts[-1][1]:
            parts.pop()
        return parts

    def literal(self, a, b):
        """The value of the literal that is the whole of `[a, b)`, or None."""
        a, b = self.strip(a, b)
        got = self.lits.get(a)
        return got[1] if got and got[0] == b else None

    def name(self, a, b):
        a, b = self.strip(a, b)
        return self.bare[a:b] if re.fullmatch(_NAME, self.bare[a:b]) else None

    def block_of(self, p):
        """The innermost `{...}` holding `p`, or the whole source."""
        best = (0, self.n)
        for a, b in self.blocks:
            if a < p < b and b - a < best[1] - best[0]:
                best = (a, b)
        return best

    def expression_end(self, j):
        """Where the expression starting at `j` ends: a closing bracket, a
        comma or semicolon at its own depth, or a line end after which no
        operator carries it on."""
        k = j
        while k < self.n:
            ch = self.bare[k]
            if k in self.element_end:
                k = self.element_end[k]
                continue
            if ch in "([{":
                k = self.match[k] + 1
                continue
            if ch in ")]},;":
                return k
            if ch == "\n":
                before, after = self.ws_back(k - 1), self.ws(k)
                if (after >= self.n or before < j or (
                        self.bare[before] not in _GOES_ON
                        and self.bare[after] not in _GOES_ON_FROM)):
                    return k
            k += 1
        return self.n

    def expression_may_start(self, i):
        """Whether an expression may start at `i` (#812, round two): after
        one of `_EXPRESSION_AFTER`, an arrow, one of its words, the close of
        an `if`/`for`/`while`/`with` head, or at the source's start."""
        j = self.ws_back(i - 1)
        if j < 0:
            return True
        ch = self.bare[j]
        if ch in _EXPRESSION_AFTER or self.bare[max(0, j - 1):j + 1] == "=>":
            return True
        word = re.search(r"[\w$]+$", self.bare[max(0, j - 20):j + 1])
        if word and word.group(0) in _EXPRESSION_AFTER_WORDS:
            return True
        if ch == ")" and j in getattr(self, "match", {}):
            head = re.search(r"\b(if|for|while|with)\s*$",
                             self.bare[max(0, self.match[j] - 20):
                                       self.match[j]])
            return bool(head)
        return False

    def _regexes(self):
        """Blank each regular expression's contents (#812, round two): a
        call or a route written inside one is no code, and a literal that
        starts inside one is no literal."""
        bare, i = list(self.bare), 0
        while i < self.n:
            if (self.bare[i] == "/" and self.bare[i + 1:i + 2] not in
                    ("/", "*", ">") and self.expression_may_start(i)):
                j, in_class = i + 1, False
                while j < self.n and self.bare[j] != "\n":
                    ch = self.bare[j]
                    if ch == "\\":
                        j += 2
                        continue
                    if ch == "[":
                        in_class = True
                    elif ch == "]":
                        in_class = False
                    elif ch == "/" and not in_class:
                        break
                    j += 1
                if j < self.n and self.bare[j] == "/":
                    for k in range(i + 1, j):
                        bare[k] = " "
                    for a in [a for a in self.lits if i < a < j]:
                        del self.ends[self.lits.pop(a)[0]]
                    i = j + 1
                    continue
            i += 1
        self.bare = "".join(bare)

    # ── JSX: elements, their attributes, their text ─────────────────────
    def _code(self, a, b):
        """Read `[a, b)` as code: every JSX element that starts in it.
        False when one does not close."""
        i = a
        while i < b:
            if i in self.lits:
                i = self.lits[i][0]
                continue
            if (self.bare[i] == "<" and re.match(r"[A-Za-z_$>]",
                                                 self.bare[i + 1:i + 2])
                    and self.expression_may_start(i)):
                end = self._element(i)
                if end is None:
                    return False
                i = end
                continue
            i += 1
        return True

    def _element(self, i):
        """The JSX element opening at `i`: its tag and attributes, in order,
        and its children; the end of the element, or None."""
        end = self._element_at(i)
        if end is not None:
            self.element_end[i] = end
        return end

    def _element_at(self, i):
        b, n = self.bare, self.n
        if b[i + 1] == ">":
            name, k = "", i + 2
        else:
            m = re.compile(r"[A-Za-z_$][\w$.:-]*").match(b, i + 1)
            name = m.group(0)
            tag = dict(name=name, at=i, attrs=[])
            k = self.ws(m.end())
            while True:
                if k >= n:
                    return None
                if b.startswith("/>", k):
                    self.tags.append(tag)
                    return k + 2
                if b[k] == ">":
                    k += 1
                    break
                if b[k] == "{":
                    if not b.startswith("...", self.ws(k + 1)) or \
                            not self._code(k + 1, self.match[k]):
                        return None
                    tag["attrs"].append(dict(name=None, at=k, value=None))
                    k = self.ws(self.match[k] + 1)
                    continue
                a = re.compile(r"[A-Za-z_$][\w$:-]*").match(b, k)
                if not a:
                    return None
                attr = dict(name=a.group(0), at=k, value=None)
                self.attr_at.add(k)
                k = self.ws(a.end())
                if b[k:k + 1] == "=":
                    k = self.ws(k + 1)
                    if b[k:k + 1] == "{":
                        attr["value"] = (k + 1, self.match[k])
                        if not self._code(k + 1, self.match[k]):
                            return None
                        k = self.match[k] + 1
                    elif k in self.lits:
                        k = self.lits[k][0]
                    else:
                        return None
                tag["attrs"].append(attr)
                k = self.ws(k)
            self.tags.append(tag)
        run = None
        while k < n:
            ch = b[k]
            if ch in "{<" and run is not None:
                self.texts.append((run, k))
                run = None
            if ch == "{":
                if not self._code(k + 1, self.match[k]):
                    return None
                k = self.match[k] + 1
            elif ch == "<":
                if b[k + 1:k + 2] == "/":
                    m = re.compile(r"</\s*([A-Za-z_$][\w$.:-]*)?\s*>").match(
                        b, k)
                    if not m or (m.group(1) or "") != name:
                        return None
                    return m.end()
                end = self._element(k)
                if end is None:
                    return None
                k = end
            else:
                if run is None:
                    run = k
                k += 1
        return None

    def in_text(self, p):
        """Whether `p` is in a run of JSX text."""
        i = bisect.bisect_right(self.texts, (p, self.n + 1)) - 1
        return i >= 0 and self.texts[i][0] <= p < self.texts[i][1]

    # ── what the source binds, and where ────────────────────────────────
    def pattern(self, a, b):
        """The names a binding pattern or parameter `[a, b)` binds, each
        with where it stands (its type annotation and default value bind
        nothing): [(name, position)]."""
        a, b = self.strip(a, b)
        if a >= b:
            return []
        if self.bare.startswith("...", a):
            a = self.ws(a + 3)
        if self.bare[a] in "{[":
            close = self.match[a]
            names = []
            for x, y in self.split(a + 1, close):
                if self.bare[a] == "{":
                    k = x
                    while k < y and self.bare[k] not in ":=":
                        if self.bare[k] in "([{":
                            k = self.match[k]
                        k += 1
                    if k < y and self.bare[k] == ":":
                        names += self.pattern(k + 1, y)
                        continue
                names += self.pattern(x, y)
            return names
        m = re.match(_NAME, self.bare[a:b])
        return [(m.group(0), a)] if m and m.group(0) != "this" else []

    def bind(self, name, kind, region, at, pos=None, **more):
        self.bindings.append(dict(name=name, kind=kind, region=region, at=at,
                                  **more))
        if pos is not None:
            self.binding_pos.add(pos)

    def _angle_end(self, j):
        """The end of the type parameters `<...>` opening at `j`, or None."""
        depth, k = 0, j
        while k < self.n:
            ch = self.bare[k]
            if ch in "([{":
                k = self.match[k] + 1
                continue
            if ch == "<":
                depth += 1
            elif ch == ">" and self.bare[k - 1] != "=":
                depth -= 1
                if depth == 0:
                    return k + 1
            elif ch in ";)]}":
                return None
            k += 1
        return None

    def _after_params(self, c):
        """What follows the parameter list closing at `c`: ("arrow", where
        its body starts), ("method", its body's `{`), or (None, None); a
        return type (`: Type`) is passed over."""
        j = self.ws(c + 1)
        if self.bare.startswith("=>", j):
            return "arrow", self.ws(j + 2)
        if self.bare[j:j + 1] == "{":
            return "method", j
        if self.bare[j:j + 1] != ":":
            return None, None
        k, depth = j + 1, 0
        while k < self.n:
            ch = self.bare[k]
            if ch in "([":
                k = self.match[k] + 1
                continue
            if ch == "{":
                after = self.ws(self.match[k] + 1)
                if depth or self.bare.startswith("=>", after) or (
                        after < self.n and self.bare[after] in "|&["):
                    k = self.match[k] + 1
                    continue
                return "method", k
            if self.bare.startswith("=>", k):
                if depth == 0:
                    return "arrow", self.ws(k + 2)
                k += 2
                continue
            if ch == "<":
                depth += 1
            elif ch == ">":
                depth -= 1
            elif ch in ";,)]}=" and depth <= 0:
                return None, None
            k += 1
        return None, None

    def _is_declaration(self, p):
        """Whether the `function` at `p` is a declaration (it binds its name
        in its block), not an expression (it binds it only inside)."""
        j = self.ws_back(p - 1)
        if self.bare[max(0, j - 4):j + 1] == "async" and (
                j < 5 or not re.match(r"[\w$]", self.bare[j - 5])):
            j = self.ws_back(j - 5)
        if j < 0 or self.bare[j] in ";{}":
            return True
        word = re.search(r"[\w$]+$", self.bare[max(0, j - 20):j + 1])
        if word and word.group(0) in ("export", "default"):
            return True
        return not self.expression_may_start(p)

    def _function(self, name, at, opened, body, decl=True, name_at=None):
        f = dict(name=name, at=at, params=(opened, self.match[opened]),
                 body=body, region=(opened, body[1]), decl=decl)
        self.functions.append(f)
        self.params_open.add(opened)
        if name:
            region = self.block_of(at) if decl else f["region"]
            self.bind(name, "function" if decl else "expression", region, at,
                      name_at, function=f)
        return f

    def _functions(self):
        """Every function (#812, round two: every form that binds a
        parameter): `function name<T>(...)`, declared or an expression;
        every parameter list followed by `=>` or by a body (`{`), a return
        type between, which is an arrow or a method of an object or a
        class; and every `name =>`."""
        for m in re.finditer(rf"\bfunction\b\s*\*?\s*({_NAME})?\s*",
                             self.bare):
            j = m.end()
            if self.bare[j:j + 1] == "<":
                j = self._angle_end(j)
                if j is None:
                    continue
                j = self.ws(j)
            if self.bare[j:j + 1] != "(":
                continue
            opened = j
            closed = self.match[opened]
            j = self.ws(closed + 1)
            if self.bare[j:j + 1] == ":":
                j = self.ws(j + 1)
                if self.bare[j:j + 1] == "{":
                    j = self.ws(self.match[j] + 1)
                else:
                    while j < self.n and self.bare[j] != "{":
                        if self.bare[j] in "([":
                            j = self.match[j]
                        j += 1
            if self.bare[j:j + 1] != "{":
                continue
            self._function(m.group(1), m.start(), opened,
                           (j, self.match[j]),
                           decl=self._is_declaration(m.start()),
                           name_at=m.start(1) if m.group(1) else None)
        for opened in sorted(k for k, c in self.match.items()
                             if self.bare[k] == "(" and c > k):
            if opened in self.params_open:
                continue
            kind, j = self._after_params(self.match[opened])
            if kind == "method":
                head = re.search(r"([\w$]+)\s*(?:<[^()]*>\s*)?$",
                                 self.bare[max(0, opened - 60):opened])
                if head and head.group(1) in _NOT_CALLS:
                    continue
            elif kind != "arrow":
                continue
            end = (self.match[j] if self.bare[j:j + 1] == "{"
                   else self.expression_end(j))
            self._function(None, opened, opened, (j, end))
        for m in re.finditer(r"=>", self.bare):
            k = self.ws_back(m.start() - 1)
            if k < 0 or not re.match(r"[\w$]", self.bare[k]):
                continue
            s = k
            while s > 0 and re.match(r"[\w$]", self.bare[s - 1]):
                s -= 1
            j = self.ws(m.end())
            end = (self.match[j] if self.bare[j:j + 1] == "{"
                   else self.expression_end(j))
            f = dict(name=None, at=s, params=(s - 1, k + 1), body=(j, end),
                     region=(s, end), decl=False)
            self.functions.append(f)
        for f in self.functions:
            a, b = f["params"]
            f["first"] = None
            for i, (x, y) in enumerate(self.split(a + 1, b)):
                for name, pos in self.pattern(x, y):
                    self.bind(name, "param", f["region"], x, pos, function=f)
                if i == 0:
                    f["first"] = self.bare[x:y]

    def _catches(self):
        """`catch (name)`: the name holds in its clause; `class name`: in
        its block."""
        for m in re.finditer(rf"\bclass\s+({_NAME})", self.bare):
            self.bind(m.group(1), "class", self.block_of(m.start()),
                      m.start(), m.start(1))
        for m in re.finditer(r"\bcatch\s*\(", self.bare):
            opened = m.end() - 1
            j = self.ws(self.match[opened] + 1)
            if self.bare[j:j + 1] != "{":
                continue
            self.params_open.add(opened)
            for name, pos in self.pattern(opened + 1, self.match[opened]):
                self.bind(name, "param", (opened, self.match[j]), opened, pos)

    def _declarations(self):
        """`const`, `let` and `var`, each of their declarators: what each
        binds, where (#812, round two: a `var` in its whole function; a
        declaration in a `for` head in that loop; else its block); a
        `const` bound to a literal, or to a ternary of two literals, keeps
        them."""
        for m in re.finditer(r"\b(const|let|var)\s+", self.bare):
            kind = m.group(1)
            head = self.ws_back(m.start() - 1)
            if kind == "var":
                f = self.function_at(m.start())
                region = f["region"] if f else (0, self.n)
            elif head >= 0 and self.bare[head] == "(" and re.search(
                    r"\bfor\s*(?:await\s*)?$", self.bare[max(0, head - 20):
                                                         head]):
                j = self.ws(self.match[head] + 1)
                region = (head, self.match[j] if self.bare[j:j + 1] == "{"
                          else self.expression_end(j))
            else:
                region = self.block_of(m.start())
            j = m.end()
            while j < self.n:
                if self.bare[j] in "{[":
                    self.decl_patterns.add(j)
                    for name, pos in self.pattern(j, self.match[j] + 1):
                        self.bind(name, "pattern", region, m.start(), pos)
                    name, k = None, self.ws(self.match[j] + 1)
                else:
                    got = re.match(_NAME, self.bare[j:])
                    if not got:
                        break
                    name, k = got.group(0), self.ws(j + got.end())
                if self.bare[k:k + 1] == ":":           # a type annotation
                    t, depth = k, 0
                    while k < self.n and (depth > 0 or
                                          self.bare[k] not in "=;,\n"
                                          or self.bare.startswith("=>", k)):
                        if self.bare[k] in "([{":
                            k = self.match[k]
                        elif self.bare.startswith("=>", k):
                            k += 1
                        elif self.bare[k] == "<":
                            depth += 1
                        elif self.bare[k] == ">":
                            depth -= 1
                        k += 1
                    self.type_spans.append((t, k))
                more = dict(init=None)
                end = k
                if self.bare[k:k + 1] == "=" and self.bare[k + 1:k + 2] not in (
                        "=", ">"):
                    start = self.ws(k + 1)
                    end = self.expression_end(start)
                    more = dict(init=(start, end),
                                values=self._literals(start, end)
                                if kind == "const" else None)
                if name:
                    self.bind(name, kind, region, m.start(), j, **more)
                if self.bare[end:end + 1] != ",":
                    break
                j = self.ws(end + 1)

    def _literals(self, a, b):
        """[value] of a literal that is the whole of `[a, b)`, or the two
        values of `cond ? literal : literal`; else None."""
        one = self.literal(a, b)
        if one is not None:
            return [one]
        a, b = self.strip(a, b)
        second = self.ends.get(b)
        if second is None:
            return None
        colon = self.ws_back(second - 1)
        if self.bare[colon] != ":":
            return None
        first_end = self.ws_back(colon - 1) + 1
        first = self.ends.get(first_end)
        if first is None:
            return None
        ask = self.ws_back(first - 1)
        if self.bare[ask] != "?" or ask <= a:
            return None
        k = a
        while k < ask:                  # the condition holds no `?` or `:`
            if self.bare[k] in "([{":
                k = self.match[k]
            elif self.bare[k] in "?:":
                return None
            k += 1
        return [self.lits[first][1], self.lits[second][1]]

    def _imports(self):
        for m in re.finditer(r"(?m)^import\b(?!\s*\()([^;]*?)\bfrom\b",
                             self.bare):
            words = re.findall(_NAME, m.group(1))
            for i, w in enumerate(words):
                if w in ("type", "as") or (i + 1 < len(words)
                                           and words[i + 1] == "as"):
                    continue
                self.bind(w, "import", (0, self.n), m.start())

    def _writes(self):
        """Every binding the source writes after it is made (#812, round
        two), by `=`, an operator and `=`, `++` or `--`, as the target of a
        destructuring assignment or of a `for...of`/`for...in` head; and
        whether the global `fetch` is written, as a name or a member."""
        hits = [(m.group(1), m.start(1)) for m in re.finditer(
            rf"(?<![\w$.])({_NAME}){_ASSIGNS}", self.bare)]
        hits += [(m.group(1), m.start(1)) for m in re.finditer(
            rf"(?:\+\+|--)\s*({_NAME})(?![\w$])", self.bare)]
        hits += [(m.group(1), m.start(1)) for m in re.finditer(
            rf"\bfor\s*(?:await\s*)?\(\s*({_NAME})\s+(?:of|in)\b",
            self.bare)]
        params = [f["params"] for f in self.functions]
        for o, c in self.match.items():
            if c < o or self.bare[o] not in "([{" or o in self.decl_patterns \
                    or not self.expression_may_start(o) or self.in_text(o) \
                    or any(a <= o < b for a, b in self.type_spans + params):
                continue
            after = self.ws(c + 1)
            target = (self.bare[after:after + 1] == "=" and
                      self.bare[after + 1:after + 2] not in ("=", ">"))
            if not target and re.match(r"(?:of|in)\b", self.bare[after:]):
                head = self.ws_back(o - 1)
                target = head >= 0 and self.bare[head] == "(" and bool(
                    re.search(r"\bfor\s*(?:await\s*)?$",
                              self.bare[max(0, head - 20):head]))
            if target:
                hits += [(w.group(0), o + 1 + w.start()) for w in re.finditer(
                    rf"(?<![\w$.]){_NAME}", self.bare[o + 1:c])]
        self.written = set()
        for name, p in hits:
            if p in self.binding_pos or p in self.attr_at or \
                    self.in_text(p) or name in ("const", "let", "var"):
                continue
            b = self.resolve(name, p)
            self.written.add(id(b) if b is not None else name)
        self.fetch_written = "fetch" in self.written or bool(
            re.search(r"\.\s*fetch\s*=(?![=>])", self.bare) or re.search(
                r"\[\s*(['\"`])fetch\1\s*\]\s*=(?![=>])", self.code))

    def is_written(self, binding):
        return binding is not None and id(binding) in self.written

    # ── what a name is, where it is read ────────────────────────────────
    def resolve(self, name, p):
        """The binding `name` reads at `p`: the one whose region is the
        innermost holding `p`; None when nothing in the file binds it."""
        best = None
        for b in self.bindings:
            a, z = b["region"]
            if b["name"] == name and a <= p <= z and (
                    best is None or z - a < best["region"][1]
                    - best["region"][0]):
                best = b
        return best

    def function_at(self, p):
        best = None
        for f in self.functions:
            a, z = f["region"]
            if a <= p <= z and (best is None or z - a < best["region"][1]
                                - best["region"][0]):
                best = f
        return best

    def calls(self, a=0, b=None):
        """Every call `name(...)` in `[a, b)` that is code: not a method of
        another value, not a function's, method's or catch's own parameter
        list, not in JSX text: (name, where, its arguments)."""
        if not hasattr(self, "_calls"):
            self._calls = []
            for m in re.finditer(rf"(?<![\w$.])({_NAME})\s*\(", self.bare):
                opened = m.end() - 1
                if m.group(1) in _NOT_CALLS or opened in self.params_open \
                        or self.in_text(m.start()):
                    continue
                self._calls.append((m.group(1), m.start(), self.split(
                    opened + 1, self.match[opened])))
        b = self.n if b is None else b
        return [c for c in self._calls if a <= c[1] < b]

    def method(self, args):
        """A fetch's method: from a literal options object passed directly
        as its second argument, its own top-level `method:`; none passed,
        GET; anything else, None (unknown). Each member of the object must
        be read: a plain key (a name, a number, or a string with no escape)
        with its value, a shorthand name other than `method`, or a spread
        before the method; any other member (a computed key, a method, an
        accessor, a spread after the method, a `__proto__` the method could
        be read through) makes it unknown."""
        if len(args) == 1:
            return "GET"
        if len(args) != 2:
            return None
        a, b = args[1]
        if self.bare[a] != "{" or self.match[a] != b - 1:
            return None
        found, spread = None, False
        for x, y in self.split(a + 1, b - 1):
            if self.bare.startswith("...", x):
                if found is not None:
                    return None
                spread = True
                continue
            if x in self.lits:
                end, key = self.lits[x]
                colon = self.ws(end)
                if "\\" in key or self.bare[colon:colon + 1] != ":":
                    return None
                start = colon + 1
            else:
                got = re.match(r"([A-Za-z_$][\w$]*|\d+)\s*(:)?",
                               self.bare[x:y])
                if not got:
                    return None
                key = got.group(1)
                if not got.group(2):
                    if got.end() != y - x or key == "method":
                        return None
                    continue
                start = x + got.end()
            if key == "__proto__":          # a method read through it
                return None
            if key != "method":
                continue
            value = self.literal(start, y)
            if found is not None or value is None or not re.fullmatch(
                    r"[A-Z]+", value):
                return None
            found = value
        if found:
            return found
        return None if spread else "GET"

    def fetches(self, name, binding, a, b):
        """The methods of every `fetch(name, ...)` in `[a, b)` whose
        `name` reads `binding`, with the function it sits in."""
        out = []
        for callee, at, args in self.calls(a, b):
            if (callee == "fetch" and args and self.is_fetch(at)
                    and self.name(*args[0]) == name
                    and self.resolve(name, args[0][0]) is binding):
                out.append((self.method(args), self.function_at(at)))
        return out

    def is_fetch(self, at):
        """Whether `fetch` at `at` is the global fetch, unwritten."""
        return self.resolve("fetch", at) is None and not self.fetch_written


def screen_calls(text):
    """What a screen's source CALLS: [(method, url template)], read narrow
    from its code with comments removed (#812). A literal is a call only in
    one of these forms; anything else, and anything that cannot be read
    with certainty, is no call:
    - the whole first argument of `fetch(` (that exact name, a function
      the file neither binds nor writes);
    - the whole first argument of a read hook (`const NAME =
      useConsoleRead()`, the hook imported: `web/src/console/session.ts`,
      ruling 213, #534: GET) or of a helper, where that name is that
      binding at the call;
    - a helper is a `function` declaration of the file whose first
      parameter is `url` and whose own body (brace-matched, not a nested
      function's) passes that `url` to exactly one fetch: its method is
      that fetch's;
    - a literal bound by `const NAME =` before its use (or the two literals
      of a ternary bound so), where that same binding (its scope, nested
      functions included, unless a binding of the name in between shadows
      it: a parameter of a function, arrow or method, a `catch` clause's, a
      `for` head's, any declarator's, a `var` anywhere in its function) is
      the whole first argument of a fetch, a read hook or a helper;
    - `url={literal}` on an element whose name is a `function` component
      declared in the file, whose first parameter destructures `url` by
      that name, and whose body, nested functions included, passes that
      `url` to a fetch or a helper: that fetch's or helper's method;
    - `href={literal}` on an `<a>` element: GET.
    A fetch's method is read only from a literal options object passed
    directly as its second argument, from that object's own top-level
    `method:` (`_Source.method`); no options is GET; anything else is
    unknown, and the literal is no call. (#812, round two) Nothing a value
    passes through may be written after it is bound: a helper's or a
    component's `url`, a helper's, a component's or a hook's name, the
    const, the global `fetch`. A url or href prop is no call when a spread
    or the same prop follows it on its element. A call in JSX text or in a
    regular expression is text, not code. Whether the code that holds the
    call runs is not read."""
    src = _Source(text)
    if not src.sound:
        return []

    def values(arg):
        """The literal values an argument passes: itself, or the literals
        of the unwritten `const` its name reads there, bound before it."""
        one = src.literal(*arg)
        if one is not None:
            return [one]
        name = src.name(*arg)
        bound = src.resolve(name, arg[0]) if name else None
        if bound and bound["kind"] == "const" and bound["at"] < arg[0] and \
                not src.is_written(bound):
            return bound.get("values")
        return None

    helpers = {}
    for f in src.functions:
        if not f["name"] or not f["decl"] or f["first"] is None or \
                not re.fullmatch(r"url\s*(?::.*)?", f["first"], re.S):
            continue
        own = src.resolve(f["name"], f["at"])
        param = src.resolve("url", f["params"][0] + 1)
        if own is None or own.get("function") is not f or \
                src.is_written(own) or param is None or \
                param.get("function") is not f or src.is_written(param):
            continue
        got = src.fetches("url", param, *f["body"])
        if len(got) == 1 and got[0][1] is f and got[0][0]:
            helpers[id(f)] = got[0][0]

    def sends(callee, at):
        """The method a call of `callee` at `at` sends its first argument
        with: a fetch's (None until its options are read), GET for a read
        hook, a helper's; False when it is no fetching call."""
        bound = src.resolve(callee, at)
        if callee == "fetch" and bound is None:
            return None if src.is_fetch(at) else False
        if bound is None or src.is_written(bound):
            return False
        if bound["kind"] == "const" and bound.get("hook"):
            return "GET"
        if bound["kind"] == "function" and id(bound["function"]) in helpers:
            return helpers[id(bound["function"])]
        return False

    calls = []
    for callee, at, args in src.calls():
        if not args:
            continue
        method = sends(callee, at)
        if method is None:
            method = src.method(args)
        if not method:
            continue
        for value in values(args[0]) or ():
            calls.append((method, value))

    components = {}
    for f in src.functions:
        if not f["name"] or not f["decl"]:
            continue
        own = src.resolve(f["name"], f["at"])
        parts = src.split(f["params"][0] + 1, f["params"][1])
        if own is None or own.get("function") is not f or \
                src.is_written(own) or not parts or \
                src.bare[parts[0][0]] != "{":
            continue
        first = parts[0][0]
        if not any(re.fullmatch(r"url\s*(?:=[\s\S]*)?", src.bare[x:y])
                   for x, y in src.split(first + 1, src.match[first])):
            continue
        prop = src.resolve("url", first + 1)
        if prop is None or prop.get("function") is not f or \
                prop["kind"] != "param" or src.is_written(prop):
            continue
        methods = []
        for callee, at, args in src.calls(*f["body"]):
            if args and src.name(*args[0]) == "url" and \
                    src.resolve("url", args[0][0]) is prop:
                method = sends(callee, at)
                if method is None:
                    method = src.method(args)
                if method:
                    methods.append(method)
        components[id(f)] = methods

    for tag in src.tags:
        if not re.fullmatch(_NAME, tag["name"]):
            continue
        for i, attr in enumerate(tag["attrs"]):
            if attr["name"] not in ("url", "href") or attr["value"] is None:
                continue
            value = src.literal(*attr["value"])
            if value is None or any(
                    later["name"] in (None, attr["name"])
                    for later in tag["attrs"][i + 1:]):
                continue
            if attr["name"] == "href":
                if tag["name"] == "a":
                    calls.append(("GET", value))
                continue
            bound = src.resolve(tag["name"], tag["at"])
            if bound and bound["kind"] == "function":
                calls += [(method, value) for method in
                          components.get(id(bound["function"]), ())]
    return [(method, value.split("?")[0]) for method, value in calls
            if value.startswith("/")]


def route_literals(text):
    """Every literal of a source, read WIDE (#812): comments removed, a
    template's `${...}` as `{}`, and literals joined by `+` joined, any
    operand that is not a literal standing as `{}`; each value with its
    query cut off. The two checks that would err quietly if the narrow
    read missed a route read this: what a screen names, called or not."""
    src = _Source(text)
    bare, lits = src.bare, src.lits

    def operand_start(q):
        k = q
        while k >= 0:
            ch = bare[k]
            if ch in ")]" and k in src.match:
                k = src.match[k] - 1
            elif re.match(r"[\w$.?]", ch):
                k -= 1
            else:
                break
        return k + 1 if k < q else None

    def operand_end(q):
        k = q
        while k < src.n:
            ch = bare[k]
            if ch in "([" and k in src.match:
                k = src.match[k] + 1
            elif re.match(r"[\w$.?]", ch):
                k += 1
            else:
                break
        return k if k > q else None

    out, joined = [], set()
    for a in sorted(lits):
        if a in joined:
            continue
        pieces, k = [lits[a][1]], a
        while True:                                 # leftwards
            p = src.ws_back(k - 1)
            if p < 1 or bare[p] != "+" or bare[p - 1] == "+":
                break
            q = src.ws_back(p - 1)
            if q < 0:
                break
            if q + 1 in src.ends:
                k = src.ends[q + 1]
                joined.add(k)
                pieces.insert(0, lits[k][1])
                continue
            start = operand_start(q)
            if start is None:
                break
            pieces.insert(0, "{}")
            k = start
        k = lits[a][0]
        while True:                                 # rightwards
            p = src.ws(k)
            if p >= src.n or bare[p] != "+" or bare[p + 1:p + 2] in ("+",
                                                                   "="):
                break
            q = src.ws(p + 1)
            if q in lits:
                joined.add(q)
                pieces.append(lits[q][1])
                k = lits[q][0]
                continue
            end = operand_end(q)
            if end is None:
                break
            pieces.append("{}")
            k = end
        out.append("".join(pieces).split("?")[0])
    return out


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
    floors_open = len(flo)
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
