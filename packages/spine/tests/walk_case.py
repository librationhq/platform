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
import atexit
import html as html_lib
import json
import os
import pathlib
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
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
#: The walk's own copies of the inbound SMS reply phrases (#812 step R4):
#: held here so step R4 compares each delivery's reply against what was
#: actually filed without comparing the product against its own constant.
SMS_RECEIVED = "Your report was received."
SMS_NOT_YET_PROCESSED = "not yet processed"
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


def check_sms_delivery_reply(response_body, *, filed_delta, expected=None):
    """Compare an inbound SMS delivery's reply with what was actually filed
    (#812 step R4, #486).

    Returns a list of violation descriptions (empty when the reply honestly
    matches the database state left by the delivery):
      * When `filed_delta == 1` (the delivery filed a new report row in
        `spine.reports`): `disposition` must be `'admitted'`, `reply` must
        carry `SMS_RECEIVED`, and `reply` must not claim `'queued'` or
        `'not yet processed'`.
      * When `filed_delta == 0` and `expected` is provided (an idempotent
        provider retry): the response body must match the recorded `expected`
        outcome verbatim and must never falsely claim `'queued'` /
        `'not yet processed'` against an admitted first delivery.
    """
    violations = []
    if not isinstance(response_body, dict):
        return [f"reply body is not a JSON object: {response_body!r}"]
    disp = response_body.get("disposition")
    reply = response_body.get("reply")
    if not isinstance(reply, str) or not reply:
        violations.append(f"missing or empty reply text: {response_body!r}")
        reply = ""
    lowered = reply.lower()
    if filed_delta == 1:
        if disp != "admitted":
            violations.append(
                f"delivery was filed as a report, yet answered "
                f"disposition={disp!r}: {reply!r}"
            )
        if SMS_RECEIVED not in reply:
            violations.append(
                f"delivery was filed as a report, yet reply lacks "
                f"{SMS_RECEIVED!r}: {reply!r}"
            )
        if SMS_NOT_YET_PROCESSED in lowered or "queued" in lowered:
            violations.append(
                f"delivery was filed as a report, yet reply claims queued / "
                f"not yet processed: {reply!r}"
            )
    elif filed_delta == 0:
        if expected is not None and response_body != expected:
            violations.append(
                f"retry did not repeat the recorded outcome: "
                f"got {response_body!r}, expected {expected!r}"
            )
        if (
            expected is not None
            and expected.get("disposition") == "admitted"
            and (disp != "admitted"
                 or SMS_NOT_YET_PROCESSED in lowered
                 or "queued" in lowered)
        ):
            violations.append(
                f"retry of a filed delivery answered untrue state: "
                f"{response_body!r}"
            )
    else:
        violations.append(
            f"unexpected filed report delta {filed_delta!r} for {response_body!r}"
        )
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


_SCREEN_CALLS_JS = r"""
'use strict'
const readline = require('node:readline')
const ts = require(process.argv[2])

const MAX_DEPTH = 120
const MAX_FIXED_POINT_ROUNDS = 24
// The analysis of one screen, measured for the tests that bound its growth: names signed by envSig, function bodies
// walked past the depth at which a signature is cut (ensurePosSummary), and this process's own CPU time. A request may
// say the most it allows; the analysis stops there, so a broken one ends at once.
const work = { signed: 0, bodies: 0, cpu_seconds: 0 }
let most = {}
function spend(what) {
  if (++work[what] > most[what]) throw new Error('more than ' + most[what] + ' ' + what)
}
const REACT_WRAPPER_NAMES = new Set(['memo', 'forwardRef', 'useCallback', 'useMemo'])

function screenCalls(text) {
  try {
    return screenCallsInner(text)
  } catch (err) {
    if (err instanceof RangeError) return []
    throw err
  }
}

function screenCallsInner(text) {
  const sf = ts.createSourceFile(
    'screen.tsx',
    typeof text === 'string' ? text : '',
    ts.ScriptTarget.Latest,
    true,
    ts.ScriptKind.TSX,
  )

  const nodeIds = new WeakMap()
  let nextNodeId = 1
  function idOf(node) {
    let id = nodeIds.get(node)
    if (!id) {
      id = nextNodeId++
      nodeIds.set(node, id)
    }
    return id
  }

  let nextSymId = 1
  let nextScopeId = 1
  let nextObjId = 1
  function objIdOf(v) {
    if (!v._objId) v._objId = nextObjId++
    return v._objId
  }
  let mutEpoch = 0
  const sigIntern = new Map()
  let nextSigId = 1

  function internSig(s) {
    if (!s) return ''
    let id = sigIntern.get(s)
    if (!id) {
      id = '#' + (nextSigId++)
      sigIntern.set(s, id)
    }
    return id
  }

  function addSlotDep(depSlot, dependentSlot) {
    if (!depSlot || !dependentSlot || depSlot === dependentSlot) return
    if (!depSlot.deps) depSlot.deps = new Set()
    depSlot.deps.add(dependentSlot)
  }

  function invalidateSlot(slot) {
    if (!slot || (!slot.cache && !slot.deps)) return
    const stack = [slot]
    while (stack.length > 0) {
      const cur = stack.pop()
      if (!cur.cache && !cur.deps) continue
      cur.cache = null
      if (cur.deps) {
        const deps = cur.deps
        cur.deps = null
        for (const d of deps) stack.push(d)
      }
    }
  }

  function invalidateScope(s) {
    if (!s) return
    invalidateSlot(s._self)
    invalidateSlot(s._chain)
  }

  function isAncestorOrSame(start, target) {
    for (let s = start; s; s = s.parent) {
      if (s === target) return true
    }
    return false
  }

  function valSig(v, seenScopes, depth, foreignHits, callerSlot, truncFlag = null) {
    if (!v) return ''
    switch (v.kind) {
      case 'fetch': return 'F'
      case 'read': return 'R'
      case 'hook': return 'H'
      case 'reactNamespace': return 'RN'
      case 'reactWrapper': return 'RW:' + v.name
      case 'undef': return 'U'
      case 'falsy': return 'Z'
      case 'opaque': return 'O'
      case 'str': return 'S:' + v.text
      case 'tpl': return 'T:' + v.template
      case 'param': return v.hasQuery ? 'PQ' : 'P'
      case 'propsObj': return 'PO:' + [...v.excluded].sort().join(',')
      case 'fn': {
        const rootNoMut = v.defScope && !v.defScope.parent
          && (!v.defScope.mutableNames || v.defScope.mutableNames.size === 0)
        if (!v.defScope || rootNoMut) return 'fn:' + idOf(v.node)
        if (depth >= 5) {
          if (truncFlag) truncFlag.truncated = true
          return 'fn:' + idOf(v.node)
        }
        const es = envSig(v.defScope, seenScopes, depth + 1, foreignHits, callerSlot, truncFlag)
        return es ? ('fn:' + idOf(v.node) + '(' + es + ')') : ('fn:' + idOf(v.node))
      }
      case 'obj': {
        if (depth >= 5) {
          if (truncFlag && v.props.size > 0) truncFlag.truncated = true
          return 'obj:' + idOf(v.node)
        }
        const keys = [...v.props.keys()].sort()
        const parts = []
        for (const k of keys) {
          const ps = valSetSig(v.props.get(k), seenScopes, depth + 1, foreignHits, callerSlot, truncFlag)
          if (ps) parts.push(k + ':' + ps)
        }
        const opt = v.optionalKeys && v.optionalKeys.size ? '?' + [...v.optionalKeys].sort().join(',') : ''
        const excl = v.restExcl && v.restExcl.size ? [...v.restExcl].sort().join(',') : ''
        return 'obj:' + idOf(v.node) + (excl ? '-' + excl : '') + opt + '{' + parts.join(',') + '}'
      }
      default: return ''
    }
  }

  function valSetSig(vs, seenScopes, depth, foreignHits, callerSlot, truncFlag = null) {
    if (!vs || vs.size === 0) return ''
    const parts = []
    for (const v of vs.values()) {
      const s = valSig(v, seenScopes, depth, foreignHits, callerSlot, truncFlag)
      if (s) parts.push(s)
    }
    if (parts.length === 0) return ''
    parts.sort()
    return [...new Set(parts)].join('|')
  }

  function envSig(
    scope,
    seenScopes = new Set(),
    depth = 0,
    foreignHits = null,
    callerSlot = null,
    truncFlag = null,
  ) {
    if (!scope) return ''
    if (!scope.parent && (!scope.mutableNames || scope.mutableNames.size === 0)) return ''
    if (depth >= 5) {
      if (truncFlag) truncFlag.truncated = true
      return ''
    }
    if (seenScopes.has(scope)) {
      if (foreignHits) foreignHits.add(scope)
      return '@'
    }
    const walked = []
    let stoppedAt = null
    for (let s = scope; s; s = s.parent) {
      if (seenScopes.has(s)) {
        stoppedAt = s
        break
      }
      walked.push(s)
    }
    if (stoppedAt && foreignHits) foreignHits.add(stoppedAt)
    if (walked.length === 0) return ''
    const slot = walked.length === 1 ? scope._self : scope._chain
    if (callerSlot && callerSlot !== slot) addSlotDep(slot, callerSlot)
    if (walked.length === 1 && !walked[0].parent
        && (!walked[0].mutableNames || walked[0].mutableNames.size === 0)) {
      return ''
    }
    const cacheKey = depth + ':' + (stoppedAt ? stoppedAt._id : 0)
    if (slot.cache && slot.cache.has(cacheKey)) {
      const cached = slot.cache.get(cacheKey)
      if (cached.truncated && truncFlag) truncFlag.truncated = true
      return cached.sig
    }
    for (const s of walked) {
      seenScopes.add(s)
      if (s !== scope) addSlotDep(s._self, slot)
    }
    const myHits = new Set()
    const myTrunc = { truncated: false }
    try {
      const seenNames = new Set()
      const entries = []
      for (const s of walked) {
        const namesIter = s.parent
          ? s.bindings.keys()
          : (s.mutableNames ? s.mutableNames.values() : [])
        for (const name of namesIter) {
          if (seenNames.has(name)) continue
          seenNames.add(name)
          spend('signed')
          const vs = s.bindings.get(name)
          const sig = valSetSig(vs, seenScopes, depth, myHits, slot, myTrunc)
          if (sig === '' && (!s.parent || s.parent.lookup(name) === null)) {
            if (s.parent && s.parent === stoppedAt) addSlotDep(stoppedAt._self, slot)
            continue
          }
          entries.push(name + '=' + sig)
        }
      }
      entries.sort()
      const res = internSig(entries.join(';'))
      if (myTrunc.truncated && truncFlag) truncFlag.truncated = true
      let hasForeignHit = false
      for (const h of myHits) {
        if (!isAncestorOrSame(scope, h)) {
          hasForeignHit = true
          if (foreignHits) foreignHits.add(h)
        }
      }
      if (!hasForeignHit) {
        if (!slot.cache) slot.cache = new Map()
        slot.cache.set(cacheKey, { sig: res, truncated: myTrunc.truncated })
      }
      return res
    } finally {
      for (const s of walked) seenScopes.delete(s)
    }
  }

  function valKey(v) {
    switch (v.kind) {
      case 'fetch': return 'fetch'
      case 'read': return 'read'
      case 'hook': return 'hook'
      case 'reactNamespace': return 'reactNs'
      case 'reactWrapper': return 'reactWrap:' + v.name
      case 'undef': return 'undef'
      case 'falsy': return 'falsy'
      case 'opaque': return 'opaque'
      case 'str': return 'str:' + v.pos + ':' + v.text
      case 'tpl': return 'tpl:' + v.pos + ':' + v.template
      case 'fn':
        return 'fn:' + idOf(v.node) + ':' + (v.defScope ? v.defScope._id : 0)
      case 'obj': {
        const excl = v.restExcl && v.restExcl.size ? ':' + [...v.restExcl].sort().join(',') : ''
        return 'obj:' + idOf(v.node) + excl
      }
      case 'param': return 'param:' + v.id + (v.hasQuery ? ':q' : '')
      case 'propsObj': return 'props:' + v.id + ':' + [...v.excluded].sort().join(',')
      default: return 'u'
    }
  }

  function withoutUndef(vs) {
    if (!vs || !vs.has('undef')) return vs ? new Map(vs) : new Map()
    const out = new Map(vs)
    out.delete('undef')
    return out
  }

  function makeValSet(items) {
    const m = new Map()
    if (items) {
      for (const v of items) m.set(valKey(v), v)
    }
    return m
  }

  const EMPTY = makeValSet()

  function valOf(v) {
    return makeValSet([v])
  }

  function union(a, b) {
    if (!a || a.size === 0) return b ? new Map(b) : new Map()
    if (!b || b.size === 0) return new Map(a)
    const out = new Map(a)
    for (const [k, v] of b) out.set(k, v)
    return out
  }

  const undoStack = []

  function recordUndo(scope, name) {
    if (undoStack.length === 0) return
    const frame = undoStack[undoStack.length - 1]
    let scopeMap = frame.get(scope)
    if (!scopeMap) {
      scopeMap = new Map()
      frame.set(scope, scopeMap)
    }
    if (!scopeMap.has(name)) {
      const prev = scope.bindings.get(name)
      const addedMutable = !!(!scope.parent && scope.mutableNames && !scope.mutableNames.has(name))
      scopeMap.set(name, { prev: prev ? new Map(prev) : null, addedMutable })
    }
  }

  function pushUndoFrame() {
    undoStack.push(new Map())
  }

  function popUndoFrame(enclosingScope = null, merge = false) {
    const frame = undoStack.pop()
    if (!frame || frame.size === 0) return
    const parentFrame = undoStack.length > 0 ? undoStack[undoStack.length - 1] : null
    let anyChanged = false
    for (const [s, scopeMap] of frame) {
      if (enclosingScope && !isAncestorOrSame(enclosingScope, s)) continue
      anyChanged = true
      if (merge) {
        for (const [name, entry] of scopeMap) {
          const cur = s.bindings.get(name)
          const merged = union(entry.prev, cur)
          if (merged.size > 0 || entry.prev) s.bindings.set(name, merged)
          else s.bindings.delete(name)
          if (parentFrame) {
            let pMap = parentFrame.get(s)
            if (!pMap) {
              pMap = new Map()
              parentFrame.set(s, pMap)
            }
            if (!pMap.has(name)) pMap.set(name, entry)
          }
        }
        invalidateScope(s)
      } else {
        for (const [name, entry] of scopeMap) {
          if (entry.prev) s.bindings.set(name, entry.prev)
          else s.bindings.delete(name)
          if (entry.addedMutable && s.mutableNames) {
            s.mutableNames.delete(name)
            if (s._origBindings) s._origBindings.delete(name)
          }
        }
        invalidateScope(s)
      }
    }
    if (anyChanged) mutEpoch++
  }

  class Scope {
    constructor(parent = null, isFunc = false) {
      this._id = nextScopeId++
      this.parent = parent
      this.isFunc = isFunc
      this.bindings = new Map()
      this._self = { cache: null, deps: null }
      this._chain = { cache: null, deps: null }
      this.mutableNames = parent === null ? new Set() : null
      this._origBindings = parent === null ? new Map() : null
    }
    declare(name, vs) {
      const existed = this.bindings.has(name)
      this.bindings.set(name, vs ? new Map(vs) : new Map())
      if (existed || (this.mutableNames && this.mutableNames.has(name))) mutEpoch++
      if (this.parent || (this.mutableNames && this.mutableNames.has(name))) {
        invalidateScope(this)
      }
    }
    lookup(name) {
      for (let s = this; s; s = s.parent) {
        if (s.bindings.has(name)) return s.bindings.get(name)
      }
      return null
    }
    assign(name, vs) {
      for (let s = this; s; s = s.parent) {
        if (s.bindings.has(name)) {
          recordUndo(s, name)
          if (!s.parent && s.mutableNames && !s.mutableNames.has(name)) {
            s.mutableNames.add(name)
            const prev = s.bindings.get(name)
            if (prev) s._origBindings.set(name, new Map(prev))
          }
          s.bindings.set(name, vs ? new Map(vs) : new Map())
          mutEpoch++
          invalidateScope(s)
          return
        }
      }
    }
  }

  function captureMutables(scope) {
    const snaps = []
    snaps._epoch = mutEpoch
    for (let s = scope; s; s = s.parent) {
      const copy = new Map()
      if (s.parent) {
        for (const [k, v] of s.bindings) copy.set(k, new Map(v))
      } else if (s.mutableNames && s.mutableNames.size > 0) {
        for (const k of s.mutableNames) {
          const v = s.bindings.get(k)
          if (v) copy.set(k, new Map(v))
        }
      }
      snaps.push([s, copy])
    }
    return snaps
  }

  function restoreMutables(snaps) {
    if (snaps._epoch === mutEpoch) return
    for (const [s, copy] of snaps) {
      if (s.parent) {
        s.bindings.clear()
        for (const [k, v] of copy) s.bindings.set(k, new Map(v))
        invalidateScope(s)
      } else if (s.mutableNames && s.mutableNames.size > 0) {
        for (const k of s.mutableNames) {
          const v = copy.get(k) || (s._origBindings && s._origBindings.get(k))
          if (v) s.bindings.set(k, new Map(v))
          else s.bindings.delete(k)
        }
        invalidateScope(s)
      }
    }
    mutEpoch++
  }

  function restoreIfChanged(savedSnaps, scope) {
    if (savedSnaps && scope && snapsDiffer(savedSnaps, captureMutables(scope))) {
      restoreMutables(savedSnaps)
    }
  }

  function mergeBranchMutables(branchSnaps) {
    if (!branchSnaps.length) return
    if (branchSnaps.every(sn => sn._epoch === mutEpoch)) return
    const first = branchSnaps[0]
    for (let idx = 0; idx < first.length; idx++) {
      const s = first[idx][0]
      if (s.parent) {
        s.bindings.clear()
        for (const snap of branchSnaps) {
          const copy = snap[idx][1]
          for (const [k, v] of copy) {
            const cur = s.bindings.get(k)
            if (!cur) {
              s.bindings.set(k, new Map(v))
            } else {
              for (const [vk, vv] of v) cur.set(vk, vv)
            }
          }
        }
        invalidateScope(s)
      } else if (s.mutableNames && s.mutableNames.size > 0) {
        for (const k of s.mutableNames) s.bindings.delete(k)
        for (const snap of branchSnaps) {
          const copy = snap[idx][1]
          for (const k of s.mutableNames) {
            const v = copy.get(k) || (s._origBindings && s._origBindings.get(k))
            if (!v) continue
            const cur = s.bindings.get(k)
            if (!cur) {
              s.bindings.set(k, new Map(v))
            } else {
              for (const [vk, vv] of v) cur.set(vk, vv)
            }
          }
        }
        invalidateScope(s)
      }
    }
    mutEpoch++
  }

  function unwrap(node) {
    while (node && (
      ts.isParenthesizedExpression(node)
      || ts.isAsExpression(node)
      || ts.isNonNullExpression(node)
      || ts.isSatisfiesExpression(node)
      || ts.isTypeAssertionExpression(node)
    )) {
      node = node.expression
    }
    return node
  }

  function extractStrings(vs) {
    const out = []
    if (!vs) return out
    for (const v of vs.values()) {
      if (v.kind === 'str') out.push(v.text)
    }
    return out
  }

  function propNameText(nameNode, scope, ctx) {
    if (!nameNode) return null
    if (ts.isIdentifier(nameNode) || ts.isStringLiteral(nameNode)
        || ts.isNoSubstitutionTemplateLiteral(nameNode)
        || ts.isNumericLiteral(nameNode)) {
      return nameNode.text
    }
    if (ts.isComputedPropertyName(nameNode)) {
      const vs = evalExpr(nameNode.expression, scope, ctx)
      const strs = extractStrings(vs)
      return strs.length === 1 ? strs[0] : null
    }
    return null
  }

  function isDirectLiteralUrlExpr(expr) {
    const e = unwrap(expr)
    if (!e) return false
    if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)
        || ts.isTemplateExpression(e)) {
      return true
    }
    if (ts.isConditionalExpression(e)) {
      return isDirectLiteralUrlExpr(e.whenTrue) || isDirectLiteralUrlExpr(e.whenFalse)
    }
    if (ts.isBinaryExpression(e)) {
      const op = e.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        return isDirectLiteralUrlExpr(e.right)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return isDirectLiteralUrlExpr(e.left) || isDirectLiteralUrlExpr(e.right)
      }
    }
    return false
  }

  function collectBindingNames(node, out) {
    if (!node) return
    if (ts.isIdentifier(node)) {
      out.push(node.text)
    } else if (ts.isObjectBindingPattern(node) || ts.isArrayBindingPattern(node)) {
      for (const el of node.elements) {
        if (!ts.isOmittedExpression(el)) collectBindingNames(el.name, out)
      }
    }
  }

  function collectVarDeclNames(node, out) {
    if (!node || ts.isFunctionLike(node) || ts.isTypeNode(node)) return
    if (ts.isVariableDeclarationList(node)
        && !(node.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))) {
      for (const d of node.declarations) collectBindingNames(d.name, out)
    }
    ts.forEachChild(node, ch => collectVarDeclNames(ch, out))
  }

  function extractPropFromValSet(vs, propName, trackProp) {
    const out = makeValSet()
    if (!vs) return out
    for (const v of vs.values()) {
      if (v.kind === 'undef') {
        out.set('undef', { kind: 'undef' })
      } else if (v.kind === 'reactNamespace' && REACT_WRAPPER_NAMES.has(propName)) {
        const w = { kind: 'reactWrapper', name: propName }
        out.set(valKey(w), w)
      } else if (v.kind === 'propsObj') {
        if (propName === trackProp && !v.excluded.has(propName)) {
          out.set('param:' + v.id, { kind: 'param', id: v.id })
        }
      } else if (v.kind === 'obj') {
        const pv = v.props.get(propName)
        if (pv) {
          for (const [k, item] of pv) out.set(k, item)
        }
        let matchedSpread = false
        for (const sp of v.spreadPropsObjs) {
          if (propName === trackProp && !sp.excluded.has(propName)) {
            out.set('param:' + sp.id, { kind: 'param', id: sp.id })
            matchedSpread = true
          }
        }
        if (!matchedSpread) {
          if (v.optionalKeys && v.optionalKeys.has(propName)) {
            out.set('undef', { kind: 'undef' })
          } else if (v.passedProps) {
            if (!v.suppressDefaults && !v.passedProps.has(propName)) {
              out.set('undef', { kind: 'undef' })
            }
          } else if (!pv && !v.hasUnknownSpread) {
            out.set('undef', { kind: 'undef' })
          }
        }
      }
    }
    return out
  }

  function extractRestFromValSet(vs, excludedKeys) {
    const out = makeValSet()
    if (!vs) return out
    for (const v of vs.values()) {
      if (v.kind === 'propsObj') {
        const nextExcl = new Set(v.excluded)
        for (const k of excludedKeys) nextExcl.add(k)
        const item = { kind: 'propsObj', id: v.id, excluded: nextExcl }
        out.set(valKey(item), item)
      } else if (v.kind === 'obj') {
        const nextProps = new Map()
        for (const [k, pv] of v.props) {
          if (!excludedKeys.has(k)) nextProps.set(k, new Map(pv))
        }
        const nextSpreads = v.spreadPropsObjs.map(sp => {
          const ex = new Set(sp.excluded)
          for (const k of excludedKeys) ex.add(k)
          return { id: sp.id, excluded: ex }
        })
        const nextExcl = new Set(v.restExcl || [])
        for (const k of excludedKeys) nextExcl.add(k)
        const item = {
          kind: 'obj',
          node: v.node,
          props: nextProps,
          spreadPropsObjs: nextSpreads,
          restExcl: nextExcl,
        }
        if (v.passedProps) {
          const nextPassed = new Set(v.passedProps)
          for (const k of excludedKeys) nextPassed.delete(k)
          item.passedProps = nextPassed
        }
        if (v.optionalKeys && v.optionalKeys.size > 0) {
          const nextOpt = new Set()
          for (const k of v.optionalKeys) {
            if (!excludedKeys.has(k)) nextOpt.add(k)
          }
          if (nextOpt.size > 0) item.optionalKeys = nextOpt
        }
        out.set(valKey(item), item)
      }
    }
    return out
  }

  function canPropBeAbsentOnValSet(rhsVals, key) {
    if (!rhsVals || rhsVals.size === 0) return false
    for (const v of rhsVals.values()) {
      if (v.kind === 'undef' || v.kind === 'falsy') return true
      if (v.kind === 'obj') {
        if (v.suppressDefaults) continue
        if (v.passedProps) {
          if (!v.passedProps.has(key)) return true
        } else {
          if (v.optionalKeys && v.optionalKeys.has(key)) return true
          const pv = v.props.get(key)
          if (!pv || pv.has('undef')) return true
        }
      }
    }
    return false
  }

  function hasObjVal(vs) {
    if (!vs || vs.size === 0) return false
    for (const v of vs.values()) {
      if (v.kind === 'obj' || v.kind === 'propsObj') return true
    }
    return false
  }

  function emptyBranchMarker(expr) {
    const u = unwrap(expr)
    if (u && (u.kind === ts.SyntaxKind.FalseKeyword || u.kind === ts.SyntaxKind.NullKeyword)) {
      return valOf({ kind: 'falsy' })
    }
    return valOf({ kind: 'opaque' })
  }

  function evalSpreadValSet(rawExpr, scope, ctx) {
    const expr = unwrap(rawExpr)
    if (!expr || ctx.depth > MAX_DEPTH) return EMPTY
    if (ts.isBinaryExpression(expr)) {
      const op = expr.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        evalExpr(expr.left, scope, ctx)
        return union(evalSpreadValSet(expr.right, scope, ctx), valOf({ kind: 'falsy' }))
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        const lv = evalSpreadValSet(expr.left, scope, ctx)
        const rv = evalSpreadValSet(expr.right, scope, ctx)
        let out = union(lv, rv)
        if (lv.size === 0) out = union(out, emptyBranchMarker(expr.left))
        if (rv.size === 0) out = union(out, emptyBranchMarker(expr.right))
        return out
      }
    }
    if (ts.isConditionalExpression(expr)) {
      evalExpr(expr.condition, scope, ctx)
      const tv = evalSpreadValSet(expr.whenTrue, scope, ctx)
      const fv = evalSpreadValSet(expr.whenFalse, scope, ctx)
      let out = union(tv, fv)
      if (tv.size === 0) out = union(out, emptyBranchMarker(expr.whenTrue))
      if (fv.size === 0) out = union(out, emptyBranchMarker(expr.whenFalse))
      return out
    }
    return evalExpr(expr, scope, ctx)
  }

  function isPropsFallbackExpr(expr, pName) {
    let e = unwrap(expr)
    while (e && ts.isBinaryExpression(e)
        && (e.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken
            || e.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
      e = unwrap(e.left)
    }
    return !!(e && ts.isIdentifier(e) && e.text === pName)
  }

  function staticBindingKey(el) {
    if (el.propertyName) {
      if (ts.isIdentifier(el.propertyName) || ts.isStringLiteral(el.propertyName)
          || ts.isNoSubstitutionTemplateLiteral(el.propertyName)
          || ts.isNumericLiteral(el.propertyName)) {
        return el.propertyName.text
      }
      return null
    }
    return ts.isIdentifier(el.name) ? el.name.text : null
  }

  function findPropsDestrPatterns(fnNode) {
    const out = []
    const p0 = fnNode && fnNode.parameters && fnNode.parameters[0]
    if (p0 && ts.isObjectBindingPattern(p0.name)) {
      out.push({ pattern: p0.name, stmtIndex: -1 })
    } else if (p0 && ts.isIdentifier(p0.name) && fnNode.body && ts.isBlock(fnNode.body)) {
      const pName = p0.name.text
      for (let i = 0; i < fnNode.body.statements.length; i++) {
        const stmt = fnNode.body.statements[i]
        if (!ts.isVariableStatement(stmt)) continue
        for (const d of stmt.declarationList.declarations) {
          if (ts.isObjectBindingPattern(d.name) && d.initializer
              && isPropsFallbackExpr(d.initializer, pName)) {
            out.push({ pattern: d.name, stmtIndex: i })
          }
        }
      }
    }
    return out
  }

  const propDefaultKeysCache = new WeakMap()
  function collectPropDefaultKeys(fnNode) {
    if (propDefaultKeysCache.has(fnNode)) return propDefaultKeysCache.get(fnNode)
    const keys = new Set()
    const collectFromObjPattern = (pat, prefix) => {
      if (!pat || !ts.isObjectBindingPattern(pat)) return
      for (const el of pat.elements) {
        if (el.dotDotDotToken) continue
        const k = staticBindingKey(el)
        if (k === null) continue
        const full = prefix ? (prefix + '.' + k) : k
        if (el.initializer) keys.add(full)
        if (ts.isObjectBindingPattern(el.name)) {
          collectFromObjPattern(el.name, full)
        }
      }
    }
    for (const entry of findPropsDestrPatterns(fnNode)) {
      collectFromObjPattern(entry.pattern, '')
    }
    const sorted = [...keys].sort()
    propDefaultKeysCache.set(fnNode, sorted)
    return sorted
  }

  const propTargetPathCache = new WeakMap()
  function findPropTargetInfo(fnNode, propName) {
    let byProp = propTargetPathCache.get(fnNode)
    if (!byProp) {
      byProp = new Map()
      propTargetPathCache.set(fnNode, byProp)
    }
    if (byProp.has(propName)) return byProp.get(propName)
    let best = null
    const search = (pat, prefix, stmtIndex) => {
      if (!pat || !ts.isObjectBindingPattern(pat)) return
      for (const el of pat.elements) {
        if (el.dotDotDotToken) continue
        const k = staticBindingKey(el)
        if (k === null) continue
        const path = [...prefix, k]
        if (k === propName && ts.isIdentifier(el.name)) {
          const cand = {
            path,
            localName: el.name.text,
            hasInitializer: !!el.initializer,
            stmtIndex,
          }
          if (!best || cand.path.length < best.path.length) best = cand
        }
        if (ts.isObjectBindingPattern(el.name)) {
          search(el.name, path, stmtIndex)
        }
      }
    }
    for (const entry of findPropsDestrPatterns(fnNode)) {
      search(entry.pattern, [], entry.stmtIndex)
    }
    byProp.set(propName, best)
    return best
  }

  function findPropLocalNameByPath(pat, pathParts, idx = 0) {
    if (!pat || !ts.isObjectBindingPattern(pat) || idx >= pathParts.length) return null
    for (const el of pat.elements) {
      if (el.dotDotDotToken) continue
      const k = staticBindingKey(el)
      if (k !== pathParts[idx]) continue
      if (idx === pathParts.length - 1) {
        return ts.isIdentifier(el.name) ? el.name.text : null
      }
      if (ts.isObjectBindingPattern(el.name)) {
        const sub = findPropLocalNameByPath(el.name, pathParts, idx + 1)
        if (sub) return sub
      }
    }
    return null
  }

  function evalPropDefault(fnNode, defScope, propKeyOrPath, ctx, callPropsObj = null) {
    const pathParts = Array.isArray(propKeyOrPath)
      ? propKeyOrPath
      : String(propKeyOrPath).split('.')
    const p0 = fnNode && fnNode.parameters && fnNode.parameters[0]
    if (!p0) return EMPTY
    const patterns = findPropsDestrPatterns(fnNode)
    let matchedEntry = null
    let localName = null
    for (const entry of patterns) {
      const ln = findPropLocalNameByPath(entry.pattern, pathParts, 0)
      if (ln) {
        matchedEntry = entry
        localName = ln
        break
      }
    }
    if (!matchedEntry || !localName) return EMPTY
    const evalCtx = {
      mode: 'hoist',
      targetId: -1,
      trackProp: pathParts[pathParts.length - 1],
      foundMethods: new Set(),
      foundHrefLink: false,
      targets: [],
      unwindStack: [],
      inThrowExpr: false,
      activePass2Loops: new Set(),
      depth: (ctx ? ctx.depth : 0) + 1,
      deferred: null,
      returnVals: null,
    }
    pushUndoFrame()
    try {
      const fnScope = new Scope(defScope, true)
      fnScope._evalDefaultFor = fnNode
      if (fnNode.name && ts.isIdentifier(fnNode.name) && ts.isFunctionExpression(fnNode)) {
        fnScope.declare(fnNode.name.text, valOf({ kind: 'fn', node: fnNode, defScope }))
      }
      const baseObj = callPropsObj || valOf({
        kind: 'obj',
        node: p0,
        props: new Map(),
        spreadPropsObjs: [],
        passedProps: new Set(),
      })
      if (matchedEntry.stmtIndex === -1) {
        bindPattern(p0.name, baseObj, fnScope, evalCtx, 'declare')
      } else if (fnNode.body && ts.isBlock(fnNode.body)) {
        fnScope.declare(p0.name.text, baseObj)
        for (const stmt of fnNode.body.statements) {
          if (ts.isFunctionDeclaration(stmt) && stmt.name) {
            fnScope.declare(stmt.name.text, valOf({ kind: 'fn', node: stmt, defScope: fnScope }))
          }
        }
        for (let i = 0; i <= matchedEntry.stmtIndex && i < fnNode.body.statements.length; i++) {
          const stmt = fnNode.body.statements[i]
          if (ts.isVariableStatement(stmt)) {
            for (const d of stmt.declarationList.declarations) {
              const rhs = d.initializer ? evalExpr(d.initializer, fnScope, evalCtx) : EMPTY
              bindPattern(d.name, rhs, fnScope, evalCtx, 'declare')
            }
          }
        }
      }
      return fnScope.lookup(localName) || EMPTY
    } finally {
      popUndoFrame(defScope, false)
    }
  }

  // Summary tables keyed by AST FunctionLike node identity + lexical context
  const posSummary = new Map()          // pkey -> Set<method>
  const urlPropSummary = new Map()      // skey -> Set<method>
  const hrefFetchSummary = new Map()    // skey -> Set<method>
  const hrefLinkSummary = new Map()     // skey -> boolean
  const incomingHelperProps = new Map() // fnNode -> Map<propName, ValSet>
  const alwaysCarriedIncomingProps = new Map() // fnNode -> Set<propName>
  const exportedFns = new Set()
  const calledJsxTargets = new Set()
  let summaryChanged = false
  let roundTruncScopeSlots = new Map() // targetMap -> Map<baseKey, Map<scopeId, slot>>

  function recordCarriedIncomingProps(fnNode, carriedSet) {
    if (!alwaysCarriedIncomingProps.has(fnNode)) {
      alwaysCarriedIncomingProps.set(fnNode, new Set(carriedSet))
      return
    }
    const cur = alwaysCarriedIncomingProps.get(fnNode)
    for (const k of [...cur]) {
      if (!carriedSet.has(k)) {
        cur.delete(k)
        summaryChanged = true
      }
    }
  }

  function addMethodsToMap(map, key, methods) {
    if (!methods || methods.size === 0) return
    let s = map.get(key)
    if (!s) {
      s = new Set()
      map.set(key, s)
    }
    for (const m of methods) {
      if (!s.has(m)) {
        s.add(m)
        summaryChanged = true
      }
    }
  }

  function stableValKey(v, targetMap = null) {
    if (v && v.kind === 'fn') {
      const trunc = { truncated: false }
      const es = v.defScope ? envSig(v.defScope, new Set(), 0, null, null, trunc) : ''
      const base = es ? ('fn:' + idOf(v.node) + ':' + es) : ('fn:' + idOf(v.node))
      if (trunc.truncated && v.defScope) {
        if (targetMap) {
          let byBase = roundTruncScopeSlots.get(targetMap)
          if (!byBase) {
            byBase = new Map()
            roundTruncScopeSlots.set(targetMap, byBase)
          }
          let byScope = byBase.get(base)
          if (!byScope) {
            byScope = new Map()
            byBase.set(base, byScope)
          }
          let slot = byScope.get(v.defScope._id)
          if (slot === undefined) {
            slot = byScope.size < 16 ? byScope.size : 15
            byScope.set(v.defScope._id, slot)
          }
          return base + ':t' + slot
        }
        return base + ':s' + v.defScope._id
      }
      return base
    }
    return valKey(v)
  }

  function snapshotScopeChain(scope, depth = 0, clonedScopes = new Map()) {
    if (!scope) return null
    if (clonedScopes.has(scope)) return clonedScopes.get(scope)
    if (!scope.parent) {
      if (!scope.mutableNames || scope.mutableNames.size === 0) return scope
      const overlay = new Scope(scope, false)
      clonedScopes.set(scope, overlay)
      for (const name of scope.mutableNames) {
        const vs = scope.bindings.get(name)
        if (vs) {
          overlay.bindings.set(
            name,
            depth < 12 ? snapshotValSetForIncoming(vs, depth + 1, clonedScopes) : new Map(vs),
          )
        }
      }
      return overlay
    }
    const parentSnap = snapshotScopeChain(scope.parent, depth, clonedScopes)
    const clone = new Scope(parentSnap, scope.isFunc)
    if (scope._evalDefaultFor) clone._evalDefaultFor = scope._evalDefaultFor
    clonedScopes.set(scope, clone)
    for (const [k, vs] of scope.bindings) {
      clone.bindings.set(
        k,
        depth < 12 ? snapshotValSetForIncoming(vs, depth + 1, clonedScopes) : new Map(vs),
      )
    }
    return clone
  }

  function snapshotValForIncoming(v, depth = 0, clonedScopes = new Map()) {
    if (!v || depth > 12) return v
    if (v.kind === 'fn' && v.defScope) {
      const snap = snapshotScopeChain(v.defScope, depth, clonedScopes)
      return snap === v.defScope ? v : { kind: 'fn', node: v.node, defScope: snap }
    }
    if (v.kind === 'obj') {
      const nextProps = new Map()
      for (const [pk, pvs] of v.props) {
        const sub = new Map()
        for (const iv of pvs.values()) {
          const snapped = snapshotValForIncoming(iv, depth + 1, clonedScopes)
          sub.set(stableValKey(snapped), snapped)
        }
        nextProps.set(pk, sub)
      }
      return Object.assign({}, v, { props: nextProps })
    }
    return v
  }

  function snapshotValSetForIncoming(vs, depth = 0, clonedScopes = new Map()) {
    if (!vs || vs.size === 0) return EMPTY
    const out = makeValSet()
    for (const v of vs.values()) {
      const snapped = snapshotValForIncoming(v, depth, clonedScopes)
      out.set(valKey(snapped), snapped)
    }
    return out
  }

  function mergeValIntoMap(vs, val, depth = 0) {
    const k = stableValKey(val, vs)
    if (!vs.has(k)) {
      vs.set(k, snapshotValForIncoming(val, depth, new Map()))
      summaryChanged = true
      return
    }
    if (val.kind === 'fn' && k.includes(':t')) {
      vs.set(k, snapshotValForIncoming(val, depth, new Map()))
      return
    }
    if (val.kind === 'obj' && depth < 5) {
      const existing = vs.get(k)
      if (existing && existing.kind === 'obj') {
        for (const [pk, pvs] of val.props) {
          let cur = existing.props.get(pk)
          if (!cur) {
            cur = new Map()
            existing.props.set(pk, cur)
            summaryChanged = true
          }
          for (const iv of pvs.values()) {
            mergeValIntoMap(cur, iv, depth + 1)
          }
        }
      }
    }
  }

  function addIncomingHelperProp(fnNode, propName, val) {
    let pm = incomingHelperProps.get(fnNode)
    if (!pm) {
      pm = new Map()
      incomingHelperProps.set(fnNode, pm)
    }
    let vs = pm.get(propName)
    if (!vs) {
      vs = new Map()
      pm.set(propName, vs)
    }
    mergeValIntoMap(vs, val, 0)
  }

  const inProgressPos = new Set()
  const inProgressProp = new Set()
  const inProgressTruncPos = new Set()
  const inProgressTruncProp = new Set()
  const truncPosActiveCount = new Map()
  const truncPropActiveCount = new Map()
  const truncPosMemo = new Map()
  const truncPropMemo = new Map()
  let truncMemoEpoch = -1
  let truncCycleHit = false
  let roundAnalyzedPos = new Set()
  let roundAnalyzedProp = new Set()

  function syncTruncMemoEpoch() {
    if (truncMemoEpoch !== mutEpoch) {
      truncPosMemo.clear()
      truncPropMemo.clear()
      truncMemoEpoch = mutEpoch
    }
  }

  function truncValIdSig(vs) {
    if (!vs || vs.size === 0) return ''
    const parts = []
    for (const v of vs.values()) {
      if (v.kind === 'fetch') parts.push('F')
      else if (v.kind === 'read') parts.push('R')
      else if (v.kind === 'str') parts.push('S:' + v.text)
      else if (v.kind === 'undef') parts.push('U')
      else if (v.kind === 'falsy') parts.push('Z')
      else if (v.kind === 'opaque') parts.push('Q')
      else if (v.kind === 'fn') {
        parts.push('fn:' + idOf(v.node) + '@' + (v.defScope ? v.defScope._id : 0))
      } else if (v.kind === 'obj') {
        parts.push('obj:' + objIdOf(v))
      } else if (v.kind === 'propsObj') {
        parts.push('po:' + v.id)
      }
    }
    parts.sort()
    return parts.join(',')
  }

  function truncExtraArgsIdKey(fnNode, extraArgs) {
    if (!extraArgs || !fnNode.parameters || fnNode.parameters.length <= 1) return ''
    const parts = []
    for (let i = 1; i < fnNode.parameters.length; i++) {
      const p = fnNode.parameters[i]
      const passed = extraArgs.passedIndices.has(i)
      const av = i < extraArgs.argVals.length ? extraArgs.argVals[i] : EMPTY
      const sig = truncValIdSig(av)
      if (p.initializer) {
        if (passed) parts.push('!' + i + (sig ? '=' + sig : ''))
        else if (sig) parts.push(i + '+=' + sig)
      } else if (sig) {
        parts.push(i + '=' + sig)
      }
    }
    return parts.join(';')
  }

  function truncHelperIdKey(helperMap) {
    if (!helperMap || helperMap.size === 0) return ''
    const keys = [...helperMap.keys()].sort()
    const parts = []
    for (const k of keys) {
      const sig = truncValIdSig(helperMap.get(k))
      if (sig) parts.push(k + '=' + sig)
    }
    return parts.join(';')
  }

  function posKey(fnNode, defScope, extraSig = '', truncFlag = null) {
    const es = defScope ? envSig(defScope, new Set(), 0, null, null, truncFlag) : ''
    return idOf(fnNode) + '|' + es + (extraSig ? '|' + extraSig : '')
  }

  function argValSig(vs, depth = 0, truncFlag = null) {
    if (!vs || vs.size === 0) return ''
    if (depth > 4) {
      if (truncFlag) truncFlag.truncated = true
      return ''
    }
    const parts = new Set()
    for (const v of vs.values()) {
      if (v.kind === 'fetch') parts.add('FETCH')
      else if (v.kind === 'read') parts.add('GET')
      else if (v.kind === 'str') parts.add('S:' + v.text)
      else if (v.kind === 'undef') parts.add('U')
      else if (v.kind === 'falsy') parts.add('Z')
      else if (v.kind === 'opaque') parts.add('Q')
      else if (v.kind === 'fn') {
        const es = v.defScope ? envSig(v.defScope, new Set(), 0, null, null, truncFlag) : ''
        parts.add(es ? ('fn:' + idOf(v.node) + '@' + es) : ('fn:' + idOf(v.node)))
      } else if (v.kind === 'obj') {
        if (depth >= 4) {
          if (truncFlag && v.props.size > 0) truncFlag.truncated = true
          parts.add('O:' + idOf(v.node))
        } else {
          const keys = [...v.props.keys()].sort()
          const oparts = []
          for (const k of keys) {
            const ks = argValSig(v.props.get(k), depth + 1, truncFlag)
            oparts.push(k + '=' + (ks || '_'))
          }
          if (v.optionalKeys && v.optionalKeys.size > 0) {
            for (const ok of [...v.optionalKeys].sort()) {
              if (ok === 'method' || v.props.has(ok)) oparts.push('?' + ok)
            }
          }
          if (v.hasUnknownSpread) oparts.push('...')
          parts.add('O{' + oparts.join(',') + '}')
        }
      }
    }
    return parts.size > 0 ? [...parts].sort().join(',') : ''
  }

  function extraArgsSig(fnNode, extraArgs, truncFlag = null) {
    if (!extraArgs || !fnNode.parameters || fnNode.parameters.length <= 1) return ''
    const parts = []
    for (let i = 1; i < fnNode.parameters.length; i++) {
      const p = fnNode.parameters[i]
      const passed = extraArgs.passedIndices.has(i)
      const av = i < extraArgs.argVals.length ? extraArgs.argVals[i] : EMPTY
      const sig = argValSig(av, 0, truncFlag)
      if (p.initializer) {
        if (passed) {
          parts.push('!' + i + (sig ? '=' + sig : ''))
        } else if (sig) {
          parts.push(i + '+=' + sig)
        }
      } else if (sig) {
        parts.push(i + '=' + sig)
      }
    }
    return parts.join(';')
  }

  function ensurePosSummary(fnNode, defScope, extraArgs = null) {
    if (!fnNode || !fnNode.body) return new Set()
    const p0 = fnNode.parameters && fnNode.parameters[0]
    if (!p0 || p0.dotDotDotToken || !ts.isIdentifier(p0.name)) {
      return new Set()
    }
    const trunc = { truncated: false }
    const esig = extraArgsSig(fnNode, extraArgs, trunc)
    const pkey = posKey(fnNode, defScope, esig, trunc)
    const isTrunc = trunc.truncated
    let tkey = ''
    let prevCycleHit = false
    let prevActCnt = 0
    if (!isTrunc) {
      if (inProgressPos.has(pkey) || roundAnalyzedPos.has(pkey)) {
        return posSummary.get(pkey) || new Set()
      }
      roundAnalyzedPos.add(pkey)
    } else {
      syncTruncMemoEpoch()
      const te = extraArgs ? truncExtraArgsIdKey(fnNode, extraArgs) : ''
      tkey = idOf(fnNode) + ':' + (defScope ? defScope._id : 0) + (te ? '|' + te : '')
      if (truncPosMemo.has(tkey)) return truncPosMemo.get(tkey)
      prevActCnt = truncPosActiveCount.get(fnNode) || 0
      if (inProgressTruncPos.has(tkey) || prevActCnt >= 3 || inProgressTruncPos.size >= 32) {
        truncCycleHit = true
        return new Set()
      }
      prevCycleHit = truncCycleHit
      truncCycleHit = false
      spend('bodies')
    }
    const startEpoch = mutEpoch
    pushUndoFrame()
    if (!isTrunc) inProgressPos.add(pkey)
    else {
      inProgressTruncPos.add(tkey)
      truncPosActiveCount.set(fnNode, prevActCnt + 1)
    }
    let localFound = null
    try {
      const symId = nextSymId++
      const fnScope = new Scope(defScope, true)
      if (fnNode.name && ts.isIdentifier(fnNode.name) && ts.isFunctionExpression(fnNode)) {
        fnScope.declare(fnNode.name.text, valOf({ kind: 'fn', node: fnNode, defScope }))
      }
      const ctx = {
        mode: 'summary',
        targetId: symId,
        trackProp: 'url',
        foundMethods: new Set(),
        foundHrefLink: false,
        targets: [],
        unwindStack: [],
        inThrowExpr: false,
        activePass2Loops: new Set(),
        depth: 0,
      }
      fnScope.declare(p0.name.text, valOf({ kind: 'param', id: symId }))
      for (let i = 1; i < fnNode.parameters.length; i++) {
        const param = fnNode.parameters[i]
        const passed = extraArgs ? extraArgs.passedIndices.has(i) : false
        const av = extraArgs && i < extraArgs.argVals.length ? extraArgs.argVals[i] : EMPTY
        let bound = EMPTY
        for (const v of av.values()) {
          if (v.kind === 'fetch' || v.kind === 'read' || v.kind === 'fn'
              || v.kind === 'str' || v.kind === 'obj'
              || v.kind === 'undef' || v.kind === 'falsy' || v.kind === 'opaque') {
            bound = union(bound, valOf(v))
          }
        }
        if (param.initializer && !passed) {
          const defVal = evalExpr(param.initializer, fnScope, ctx)
          bound = union(withoutUndef(bound), defVal)
        }
        bindPattern(param.name, bound, fnScope, ctx, 'declare')
      }
      walkFunctionBody(fnNode, fnScope, ctx)
      localFound = ctx.foundMethods
      if (!isTrunc) addMethodsToMap(posSummary, pkey, ctx.foundMethods)
    } finally {
      popUndoFrame(defScope, false)
      if (!isTrunc) {
        inProgressPos.delete(pkey)
      } else {
        inProgressTruncPos.delete(tkey)
        if (prevActCnt === 0) truncPosActiveCount.delete(fnNode)
        else truncPosActiveCount.set(fnNode, prevActCnt)
        const hadCycle = truncCycleHit
        truncCycleHit = prevCycleHit || hadCycle
        if (!hadCycle && localFound && mutEpoch === startEpoch) {
          syncTruncMemoEpoch()
          truncPosMemo.set(tkey, localFound)
        }
      }
    }
    return isTrunc ? (localFound || new Set()) : (posSummary.get(pkey) || new Set())
  }

  function helperSig(helperMap, truncFlag = null) {
    if (!helperMap || helperMap.size === 0) return ''
    const keys = [...helperMap.keys()].sort()
    const parts = []
    for (const k of keys) {
      const sig = argValSig(helperMap.get(k), 0, truncFlag)
      if (sig) parts.push(k + '=' + sig)
    }
    return parts.join(';')
  }

  function ensurePropSummary(
    fnNode,
    defScope,
    propName,
    callHelperMap,
    passedProps,
    extraArgs = null,
  ) {
    const emptyRes = { methods: new Set(), foundHrefLink: false }
    if (!fnNode || !fnNode.body) return emptyRes
    const p0 = fnNode.parameters && fnNode.parameters[0]
    if (!p0 || p0.dotDotDotToken) return emptyRes
    if (!ts.isIdentifier(p0.name) && !ts.isObjectBindingPattern(p0.name)) return emptyRes
    const trunc = { truncated: false }
    const hsig = helperSig(callHelperMap, trunc)
    const defEnvSig = defScope ? envSig(defScope, new Set(), 0, null, null, trunc) : ''
    const esig = extraArgsSig(fnNode, extraArgs, trunc)
    const defKeys = collectPropDefaultKeys(fnNode)
    const targetInfo = findPropTargetInfo(fnNode, propName)
    const targetDotPath = targetInfo ? targetInfo.path.join('.') : propName
    const ovParts = []
    if (passedProps && passedProps.size > 0) {
      for (const pk of [...passedProps].sort()) {
        if (pk !== propName && pk !== targetDotPath) ovParts.push('!' + pk)
      }
    }
    const skey = idOf(fnNode) + '|' + defEnvSig + '|' + hsig
      + (ovParts.length ? '|' + ovParts.join(',') : '')
      + (esig ? '|' + esig : '')
    const rkey = skey + ':' + propName
    const isTrunc = trunc.truncated
    let tkey = ''
    let prevCycleHit = false
    let prevActCnt = 0
    const cachedResult = () => ({
      methods: (propName === 'url' ? urlPropSummary.get(skey) : hrefFetchSummary.get(skey)) || new Set(),
      foundHrefLink: propName === 'href' ? !!hrefLinkSummary.get(skey) : false,
    })
    if (!isTrunc) {
      if (inProgressProp.has(rkey) || roundAnalyzedProp.has(rkey)) return cachedResult()
      roundAnalyzedProp.add(rkey)
    } else {
      syncTruncMemoEpoch()
      const th = truncHelperIdKey(callHelperMap)
      const te = extraArgs ? truncExtraArgsIdKey(fnNode, extraArgs) : ''
      tkey = idOf(fnNode) + ':' + (defScope ? defScope._id : 0) + ':' + propName
        + '|' + th
        + (ovParts.length ? '|' + ovParts.join(',') : '')
        + (te ? '|' + te : '')
      if (truncPropMemo.has(tkey)) return truncPropMemo.get(tkey)
      prevActCnt = truncPropActiveCount.get(fnNode) || 0
      if (inProgressTruncProp.has(tkey) || prevActCnt >= 3 || inProgressTruncProp.size >= 32) {
        truncCycleHit = true
        return emptyRes
      }
      prevCycleHit = truncCycleHit
      truncCycleHit = false
    }
    const startEpoch = mutEpoch
    pushUndoFrame()
    if (!isTrunc) inProgressProp.add(rkey)
    else {
      inProgressTruncProp.add(tkey)
      truncPropActiveCount.set(fnNode, prevActCnt + 1)
    }
    let localRes = emptyRes
    try {
      const symId = nextSymId++
      const fnScope = new Scope(defScope, true)
      if (fnNode.name && ts.isIdentifier(fnNode.name) && ts.isFunctionExpression(fnNode)) {
        fnScope.declare(fnNode.name.text, valOf({ kind: 'fn', node: fnNode, defScope }))
      }
      const ctx = {
        mode: 'summary',
        targetId: symId,
        trackProp: propName,
        foundMethods: new Set(),
        foundHrefLink: false,
        targets: [],
        unwindStack: [],
        inThrowExpr: false,
        activePass2Loops: new Set(),
        depth: 0,
      }
      const summaryPassed = passedProps ? new Set(passedProps) : new Set()
      summaryPassed.add(propName)
      const propsMap = callHelperMap ? new Map(callHelperMap) : new Map()
      // Recursively attach nested `passedProps` down every multi-level prefix of
      // `defKeys` and `summaryPassed` (e.g. `a.b.act`), and inject nested
      // `param(symId)` when `url`/`href` is destructured nested (e.g. `a.b.url`).
      const attachNestedLevel = (existingVs, prefixParts) => {
        const prefix = prefixParts.join('.') + '.'
        const subPassed = new Set()
        for (const p of summaryPassed) {
          if (p.startsWith(prefix)) {
            const firstSeg = p.slice(prefix.length).split('.')[0]
            if (firstSeg) subPassed.add(firstSeg)
          }
        }
        if (existingVs && existingVs.size > 0) {
          const next = makeValSet()
          for (const ev of existingVs.values()) {
            if (ev.kind === 'obj') {
              const mergedPassed = new Set(ev.passedProps || [])
              if (!ev.passedProps) {
                for (const [ek, epv] of ev.props) {
                  if (!epv.has('undef') && !(ev.optionalKeys && ev.optionalKeys.has(ek))) {
                    mergedPassed.add(ek)
                  }
                }
              }
              for (const sp of subPassed) mergedPassed.add(sp)
              const clone = Object.assign({}, ev, {
                props: new Map(ev.props),
                passedProps: mergedPassed,
              })
              next.set(valKey(clone), clone)
            } else {
              next.set(valKey(ev), ev)
            }
          }
          return next
        }
        return valOf({
          kind: 'obj',
          node: p0,
          props: new Map(),
          spreadPropsObjs: [],
          passedProps: subPassed,
        })
      }
      const attachNestedPassed = (existingVs, containerParts, idx) => {
        const curVs = attachNestedLevel(existingVs, containerParts.slice(0, idx + 1))
        if (idx === containerParts.length - 1) return curVs
        const nextKey = containerParts[idx + 1]
        const nextPrefix = containerParts.slice(0, idx + 2).join('.')
        if (!summaryPassed.has(nextPrefix)) return curVs
        const out = makeValSet()
        for (const ev of curVs.values()) {
          if (ev.kind === 'obj') {
            const subProps = new Map(ev.props)
            subProps.set(
              nextKey,
              attachNestedPassed(subProps.get(nextKey), containerParts, idx + 1),
            )
            const clone = Object.assign({}, ev, { props: subProps })
            out.set(valKey(clone), clone)
          } else {
            out.set(valKey(ev), ev)
          }
        }
        return out
      }
      const nestedKeys = new Set([...defKeys, ...summaryPassed])
      for (const dk of nestedKeys) {
        if (!dk.includes('.')) continue
        const parts = dk.split('.')
        const top = parts[0]
        if (!summaryPassed.has(top)) continue
        propsMap.set(top, attachNestedPassed(propsMap.get(top), parts.slice(0, -1), 0))
      }
      if (targetInfo && targetInfo.path.length > 1) {
        const injectNestedParam = (existingVs, pathParts, idx) => {
          const k = pathParts[idx]
          const isLeaf = idx === pathParts.length - 1
          const prefix = pathParts.slice(0, idx).join('.') + '.'
          const subPassed = new Set([k])
          for (const p of summaryPassed) {
            if (p.startsWith(prefix)) {
              const firstSeg = p.slice(prefix.length).split('.')[0]
              if (firstSeg) subPassed.add(firstSeg)
            }
          }
          if (existingVs && existingVs.size > 0) {
            const next = makeValSet()
            for (const ev of existingVs.values()) {
              if (ev.kind === 'obj') {
                const subProps = new Map(ev.props)
                const subVal = isLeaf
                  ? union(subProps.get(k), valOf({ kind: 'param', id: symId }))
                  : injectNestedParam(subProps.get(k), pathParts, idx + 1)
                subProps.set(k, subVal)
                const mergedPassed = new Set(ev.passedProps || [])
                if (!ev.passedProps) {
                  for (const [ek, epv] of ev.props) {
                    if (!epv.has('undef') && !(ev.optionalKeys && ev.optionalKeys.has(ek))) {
                      mergedPassed.add(ek)
                    }
                  }
                }
                for (const sp of subPassed) mergedPassed.add(sp)
                const clone = Object.assign({}, ev, {
                  props: subProps,
                  passedProps: mergedPassed,
                })
                next.set(valKey(clone), clone)
              } else {
                next.set(valKey(ev), ev)
              }
            }
            return next
          }
          const subProps = new Map()
          const subVal = isLeaf
            ? valOf({ kind: 'param', id: symId })
            : injectNestedParam(null, pathParts, idx + 1)
          subProps.set(k, subVal)
          return valOf({
            kind: 'obj',
            node: p0,
            props: subProps,
            spreadPropsObjs: [],
            passedProps: subPassed,
          })
        }
        const topKey = targetInfo.path[0]
        summaryPassed.add(topKey)
        propsMap.set(topKey, injectNestedParam(propsMap.get(topKey), targetInfo.path, 1))
      }
      const propsObjVal = valOf({
        kind: 'obj',
        node: p0,
        props: propsMap,
        spreadPropsObjs: [{ id: symId, excluded: new Set() }],
        passedProps: summaryPassed,
      })
      bindPattern(p0.name, propsObjVal, fnScope, ctx, 'declare')
      for (let i = 1; i < fnNode.parameters.length; i++) {
        const param = fnNode.parameters[i]
        const passed = extraArgs ? extraArgs.passedIndices.has(i) : false
        const av = extraArgs && i < extraArgs.argVals.length ? extraArgs.argVals[i] : EMPTY
        let bound = EMPTY
        for (const v of av.values()) {
          if (v.kind === 'fetch' || v.kind === 'read' || v.kind === 'fn'
              || v.kind === 'str' || v.kind === 'obj'
              || v.kind === 'undef' || v.kind === 'falsy' || v.kind === 'opaque') {
            bound = union(bound, valOf(v))
          }
        }
        if (param.initializer && !passed) {
          const defVal = evalExpr(param.initializer, fnScope, ctx)
          bound = union(withoutUndef(bound), defVal)
        }
        bindPattern(param.name, bound, fnScope, ctx, 'declare')
      }
      walkFunctionBody(fnNode, fnScope, ctx)
      localRes = {
        methods: ctx.foundMethods,
        foundHrefLink: propName === 'href' ? ctx.foundHrefLink : false,
      }
      if (!isTrunc) {
        if (propName === 'url') {
          addMethodsToMap(urlPropSummary, skey, ctx.foundMethods)
        } else if (propName === 'href') {
          addMethodsToMap(hrefFetchSummary, skey, ctx.foundMethods)
          if (ctx.foundHrefLink && !hrefLinkSummary.get(skey)) {
            hrefLinkSummary.set(skey, true)
            summaryChanged = true
          }
        }
      }
    } finally {
      popUndoFrame(defScope, false)
      if (!isTrunc) {
        inProgressProp.delete(rkey)
      } else {
        inProgressTruncProp.delete(tkey)
        if (prevActCnt === 0) truncPropActiveCount.delete(fnNode)
        else truncPropActiveCount.set(fnNode, prevActCnt)
        const hadCycle = truncCycleHit
        truncCycleHit = prevCycleHit || hadCycle
        if (!hadCycle && mutEpoch === startEpoch) {
          syncTruncMemoEpoch()
          truncPropMemo.set(tkey, localRes)
        }
      }
    }
    return isTrunc ? localRes : cachedResult()
  }

  function recordOrEmit(argVals, methods, ctx) {
    if (!argVals || !methods || !methods.length) return
    if (ctx.mode === 'summary') {
      for (const v of argVals.values()) {
        if (v.kind === 'param' && v.id === ctx.targetId) {
          for (const m of methods) ctx.foundMethods.add(m)
        }
      }
    } else if (ctx.mode === 'emit') {
      for (const v of argVals.values()) {
        let raw = null
        if (v.kind === 'str') raw = v.text
        else if (v.kind === 'tpl') raw = v.template
        if (raw && raw.startsWith('/')) {
          const clean = raw.split('?')[0]
          for (const m of methods) {
            const key = v.pos + ':' + m + ':' + clean
            if (!ctx.seen.has(key)) {
              ctx.seen.add(key)
              ctx.emitted.push({ pos: v.pos, seq: ctx.seq++, method: m, path: clean })
            }
          }
        }
      }
    }
  }

  function extractFetchMethods(initVals) {
    if (!initVals || initVals.size === 0) return ['GET']
    const methods = new Set()
    for (const v of initVals.values()) {
      if (v.kind === 'obj') {
        const mv = v.props.get('method')
        const valid = mv
          ? extractStrings(mv).map(s => s.toUpperCase()).filter(s => /^[A-Z]+$/.test(s))
          : []
        if (valid.length > 0) {
          for (const m of valid) methods.add(m)
          if ((mv && mv.has('undef')) || (v.optionalKeys && v.optionalKeys.has('method'))) {
            methods.add('GET')
          }
        } else {
          methods.add('GET')
        }
      } else {
        methods.add('GET')
      }
    }
    return methods.size > 0 ? [...methods] : ['GET']
  }

  function bindPattern(pattern, rhsVals, scope, ctx, mode) {
    if (!pattern) return
    const set = (name, vs) => {
      if (mode === 'declare') scope.declare(name, vs)
      else scope.assign(name, vs)
    }
    if (ts.isIdentifier(pattern)) {
      set(pattern.text, rhsVals)
      return
    }
    if (ts.isObjectBindingPattern(pattern)) {
      const excludedKeys = new Set()
      for (const el of pattern.elements) {
        if (el.dotDotDotToken) continue
        const key = el.propertyName
          ? propNameText(el.propertyName, scope, ctx)
          : (ts.isIdentifier(el.name) ? el.name.text : null)
        if (key !== null) excludedKeys.add(key)
      }
      for (const el of pattern.elements) {
        if (el.dotDotDotToken) {
          const restVal = extractRestFromValSet(rhsVals, excludedKeys)
          bindPattern(el.name, restVal, scope, ctx, mode)
          continue
        }
        const key = el.propertyName
          ? propNameText(el.propertyName, scope, ctx)
          : (ts.isIdentifier(el.name) ? el.name.text : null)
        let propVal = key !== null
          ? extractPropFromValSet(rhsVals, key, ctx.trackProp)
          : EMPTY
        if (el.initializer && key !== null && canPropBeAbsentOnValSet(rhsVals, key)) {
          const defVal = evalExpr(el.initializer, scope, ctx)
          propVal = union(withoutUndef(propVal), defVal)
        }
        bindPattern(el.name, propVal, scope, ctx, mode)
      }
      return
    }
    if (ts.isArrayBindingPattern(pattern)) {
      for (const el of pattern.elements) {
        if (ts.isOmittedExpression(el)) continue
        let val = EMPTY
        if (el.initializer && rhsVals && rhsVals.has('undef')) {
          val = evalExpr(el.initializer, scope, ctx)
        }
        bindPattern(el.name, val, scope, ctx, mode)
      }
    }
  }

  function assignTarget(leftNode, rhsVals, scope, ctx) {
    const left = unwrap(leftNode)
    if (!left) return
    if (ts.isIdentifier(left)) {
      scope.assign(left.text, rhsVals)
      return
    }
    if (ts.isObjectLiteralExpression(left)) {
      const excludedKeys = new Set()
      for (const p of left.properties) {
        if (ts.isShorthandPropertyAssignment(p)) excludedKeys.add(p.name.text)
        else if (ts.isPropertyAssignment(p)) {
          const k = propNameText(p.name, scope, ctx)
          if (k !== null) excludedKeys.add(k)
        }
      }
      for (const p of left.properties) {
        if (ts.isShorthandPropertyAssignment(p)) {
          let pv = extractPropFromValSet(rhsVals, p.name.text, ctx.trackProp)
          if (p.objectAssignmentInitializer && canPropBeAbsentOnValSet(rhsVals, p.name.text)) {
            const defVal = evalExpr(p.objectAssignmentInitializer, scope, ctx)
            pv = union(withoutUndef(pv), defVal)
          }
          scope.assign(p.name.text, pv)
        } else if (ts.isPropertyAssignment(p)) {
          const k = propNameText(p.name, scope, ctx)
          const pv = k !== null
            ? extractPropFromValSet(rhsVals, k, ctx.trackProp)
            : EMPTY
          assignTarget(p.initializer, pv, scope, ctx)
        } else if (ts.isSpreadAssignment(p)) {
          const rv = extractRestFromValSet(rhsVals, excludedKeys)
          assignTarget(p.expression, rv, scope, ctx)
        }
      }
      return
    }
    if (ts.isArrayLiteralExpression(left)) {
      for (const el of left.elements) {
        if (ts.isOmittedExpression(el)) continue
        if (ts.isSpreadElement(el)) assignTarget(el.expression, EMPTY, scope, ctx)
        else assignTarget(el, EMPTY, scope, ctx)
      }
      return
    }
    if (ts.isBinaryExpression(left) && left.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
      let nextVal = rhsVals
      if (rhsVals && rhsVals.has('undef')) {
        const defVal = evalExpr(left.right, scope, ctx)
        nextVal = union(withoutUndef(rhsVals), defVal)
      }
      assignTarget(left.left, nextVal, scope, ctx)
      return
    }
    evalExpr(left, scope, ctx)
  }

  const HTTP_METHODS = new Set(['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'])

  function isHttpMethodStr(v) {
    return !!(v && v.kind === 'str' && HTTP_METHODS.has(v.text.trim().toUpperCase()))
  }

  function isMethodOrInitVal(v, depth = 0) {
    if (!v || depth > 4) return false
    if (isHttpMethodStr(v)) return true
    if (v.kind === 'obj') {
      for (const [k, pv] of v.props) {
        if (k === 'url' || k === 'href') continue
        for (const item of pv.values()) {
          if (isHttpMethodStr(item)) return true
          if (item.kind === 'obj' && isMethodOrInitVal(item, depth + 1)) return true
        }
      }
    }
    return false
  }

  function addCarryProp(hmap, propName, valSet) {
    if (propName === 'url' || propName === 'href' || !valSet || valSet.size === 0) return
    let hasMethodCarry = false
    let hasMethodObjCarry = false
    let cur = hmap.get(propName) || null
    const put = (item) => {
      if (!cur) {
        cur = new Map()
        hmap.set(propName, cur)
      }
      cur.set(valKey(item), item)
    }
    for (const v of valSet.values()) {
      if (isHelperVal(v, 0)) {
        put(stripUrlKeysFromObj(v, 0))
        if (isMethodOrInitVal(v, 0)) {
          hasMethodCarry = true
          if (v.kind === 'obj') hasMethodObjCarry = true
        }
      } else if (isMethodOrInitVal(v, 0)) {
        const stripped = stripHelperVal(v, 0, false)
        if (stripped) {
          put(stripped)
          hasMethodCarry = true
          if (v.kind === 'obj') hasMethodObjCarry = true
        }
      }
    }
    if (hasMethodCarry) {
      for (const v of valSet.values()) {
        if (v.kind === 'undef' || v.kind === 'falsy' || v.kind === 'opaque') {
          put(v)
        } else if (hasMethodObjCarry && v.kind === 'obj'
            && !isMethodOrInitVal(v, 0) && !isHelperVal(v, 0)) {
          put({ kind: 'obj', node: v.node, props: new Map(), spreadPropsObjs: [] })
        }
      }
    }
  }

  function collectNestedPassedFromValSet(prefix, valSet, passed, depth = 0) {
    if (!valSet || valSet.size === 0 || depth > 4) return
    const items = [...valSet.values()]
    const objs = items.filter(v => v.kind === 'obj')
    if (objs.length === 0 || objs.length !== items.length) return
    const common = new Set()
    if (objs[0].passedProps) {
      for (const k of objs[0].passedProps) common.add(k)
    } else {
      for (const [k, pv] of objs[0].props) {
        if (!pv.has('undef') && !(objs[0].optionalKeys && objs[0].optionalKeys.has(k))) {
          common.add(k)
        }
      }
    }
    for (let i = 1; i < objs.length; i++) {
      const oi = objs[i]
      for (const k of [...common]) {
        const ok = oi.passedProps
          ? oi.passedProps.has(k)
          : (oi.props.has(k) && !oi.props.get(k).has('undef')
             && !(oi.optionalKeys && oi.optionalKeys.has(k)))
        if (!ok) common.delete(k)
      }
    }
    for (const k of common) {
      const full = prefix ? (prefix + '.' + k) : k
      passed.add(full)
      if (depth < 4) {
        let sub = makeValSet()
        for (const o of objs) {
          const pv = o.props.get(k)
          if (pv) sub = union(sub, pv)
        }
        if (sub.size > 0) collectNestedPassedFromValSet(full, sub, passed, depth + 1)
      }
    }
  }

  function extractPropPathFromValSet(vs, pathParts, trackProp) {
    if (!vs || vs.size === 0 || !pathParts || pathParts.length === 0) return EMPTY
    let cur = vs
    for (let i = 0; i < pathParts.length; i++) {
      cur = extractPropFromValSet(cur, pathParts[i], trackProp)
      if (cur.size === 0) return EMPTY
    }
    return cur
  }

  function analyzeObjArgCall(targetFn, targetDefScope, arg0ValSet, argCount, extraArgs, ctx) {
    if (!targetFn || !targetFn.body) return
    const p0 = targetFn.parameters && targetFn.parameters[0]
    if (!p0 || p0.dotDotDotToken) return
    if (!ts.isIdentifier(p0.name) && !ts.isObjectBindingPattern(p0.name)) return

    const runOne = (singleValSet, callHelperMap, passedProps, hasUnknownSpread) => {
      if (ctx.mode === 'discover') {
        calledJsxTargets.add(targetFn)
        const carriedHere = new Set()
        if (callHelperMap && callHelperMap.size > 0) {
          for (const [attrName, vs] of callHelperMap) {
            const filtered = filterHelperVals(vs, true)
            for (const hv of filtered.values()) {
              addIncomingHelperProp(targetFn, attrName, hv)
            }
            if (passedProps.has(attrName) && !vs.has('undef')
                && filtered.size > 0 && !filtered.has('undef')) {
              carriedHere.add(attrName)
            }
          }
        }
        const defKeys = collectPropDefaultKeys(targetFn)
        for (const dk of defKeys) {
          if (dk === 'url' || dk === 'href' || dk.endsWith('.url') || dk.endsWith('.href')
              || passedProps.has(dk)) continue
          const defVal = evalPropDefault(
            targetFn, targetDefScope, dk, ctx,
            singleValSet && singleValSet.size > 0 ? singleValSet : null)
          const filtered = filterHelperVals(defVal, true)
          for (const hv of filtered.values()) {
            addIncomingHelperProp(targetFn, dk, hv)
          }
          if (!hasUnknownSpread && filtered.size > 0 && !filtered.has('undef')) {
            carriedHere.add(dk)
          }
        }
        recordCarriedIncomingProps(targetFn, carriedHere)
      }

      const urlRes = ensurePropSummary(
        targetFn, targetDefScope, 'url', callHelperMap, passedProps, extraArgs)
      if (urlRes.methods && urlRes.methods.size > 0) {
        const urlInfo = findPropTargetInfo(targetFn, 'url')
        const urlPath = urlInfo ? urlInfo.path : ['url']
        const urlDot = urlPath.join('.')
        const urlVal = extractPropPathFromValSet(singleValSet, urlPath, ctx.trackProp)
        recordOrEmit(urlVal, [...urlRes.methods], ctx)
        if (!passedProps.has(urlDot) && !hasUnknownSpread) {
          const defUrl = evalPropDefault(
            targetFn, targetDefScope, urlPath, ctx,
            singleValSet && singleValSet.size > 0 ? singleValSet : null)
          recordOrEmit(defUrl, [...urlRes.methods], ctx)
        }
      }

      const hrefRes = ensurePropSummary(
        targetFn, targetDefScope, 'href', callHelperMap, passedProps, extraArgs)
      if (hrefRes.methods && hrefRes.methods.size > 0) {
        const hrefInfo = findPropTargetInfo(targetFn, 'href')
        const hrefPath = hrefInfo ? hrefInfo.path : ['href']
        const hrefDot = hrefPath.join('.')
        const hrefVal = extractPropPathFromValSet(singleValSet, hrefPath, ctx.trackProp)
        recordOrEmit(hrefVal, [...hrefRes.methods], ctx)
        if (!passedProps.has(hrefDot) && !hasUnknownSpread) {
          const defHref = evalPropDefault(
            targetFn, targetDefScope, hrefPath, ctx,
            singleValSet && singleValSet.size > 0 ? singleValSet : null)
          recordOrEmit(defHref, [...hrefRes.methods], ctx)
        }
      }
    }

    if (arg0ValSet && arg0ValSet.size > 0) {
      for (const av of arg0ValSet.values()) {
        if (av.kind === 'obj') {
          const hmap = new Map()
          for (const [k, pv] of av.props) addCarryProp(hmap, k, pv)
          const passed = new Set()
          collectNestedPassedFromValSet('', valOf(av), passed, 0)
          runOne(valOf(av), hmap, passed, !!av.hasUnknownSpread)
        } else if (av.kind === 'propsObj') {
          runOne(valOf(av), new Map(), new Set(), true)
        }
      }
    }
    const allowUndefDefault = (argCount === 0 || (arg0ValSet && arg0ValSet.has('undef')))
      && (ts.isObjectBindingPattern(p0.name) || findPropsDestrPatterns(targetFn).length > 0)
    if (allowUndefDefault) {
      runOne(EMPTY, new Map(), new Set(), false)
    }
  }

  function handleJsxOpen(openNode, scope, ctx) {
    const activeProps = new Map()
    const activeSpreads = []
    for (const prop of openNode.attributes.properties) {
      if (ts.isJsxAttribute(prop)) {
        const attrName = ts.isIdentifier(prop.name)
          ? prop.name.text
          : prop.name.getText(sf)
        let valSet = EMPTY
        let isStringLit = false
        let isDirectUrlExpr = false
        if (prop.initializer) {
          if (ts.isStringLiteral(prop.initializer)) {
            valSet = valOf({
              kind: 'str',
              text: prop.initializer.text,
              pos: prop.initializer.getStart(sf),
            })
            isStringLit = true
            isDirectUrlExpr = true
          } else if (ts.isJsxExpression(prop.initializer) && prop.initializer.expression) {
            valSet = evalExpr(prop.initializer.expression, scope, ctx)
            isDirectUrlExpr = isDirectLiteralUrlExpr(prop.initializer.expression)
          }
        }
        activeProps.set(attrName, { valSet, isStringLit, isDirectUrlExpr })
        for (const sp of activeSpreads) sp.overridden.add(attrName)
      } else if (ts.isJsxSpreadAttribute(prop)) {
        const sv = evalSpreadValSet(prop.expression, scope, ctx)
        // If spread evaluates strictly to concrete object(s) unconditionally defining key `k`,
        // override any earlier explicit attribute `k` (React left-to-right semantics).
        const objs = [...sv.values()].filter(v => v.kind === 'obj')
        if (objs.length > 0 && objs.length === sv.size && objs.every(o => !o.hasUnknownSpread)) {
          const commonKeys = new Set()
          for (const k of objs[0].props.keys()) {
            if (!(objs[0].optionalKeys && objs[0].optionalKeys.has(k))) commonKeys.add(k)
          }
          for (let i = 1; i < objs.length; i++) {
            const oi = objs[i]
            for (const k of [...commonKeys]) {
              if (!oi.props.has(k) || (oi.optionalKeys && oi.optionalKeys.has(k))) {
                commonKeys.delete(k)
              }
            }
          }
          for (const k of commonKeys) {
            activeProps.delete(k)
            for (const sp of activeSpreads) sp.overridden.add(k)
          }
        }
        activeSpreads.push({ valSet: sv, overridden: new Set() })
      }
    }

    function effectiveProp(propName) {
      let out = makeValSet()
      const explicit = activeProps.get(propName)
      if (explicit) out = union(out, explicit.valSet)
      for (const sp of activeSpreads) {
        if (sp.overridden.has(propName)) continue
        const fromSpread = extractPropFromValSet(sp.valSet, propName, ctx.trackProp)
        out = union(out, fromSpread)
      }
      return { valSet: out, explicit }
    }

    function effectivePropPath(pathParts) {
      if (!pathParts || pathParts.length <= 1) {
        return effectiveProp(pathParts ? pathParts[0] : 'url')
      }
      const top = effectiveProp(pathParts[0])
      let cur = top.valSet
      for (let i = 1; i < pathParts.length; i++) {
        cur = extractPropFromValSet(cur, pathParts[i], ctx.trackProp)
      }
      return { valSet: cur, explicit: null }
    }

    const tag = openNode.tagName
    if (ts.isIdentifier(tag) && /^[a-z]/.test(tag.text)) {
      if (tag.text === 'a') {
        const eff = effectiveProp('href')
        if (ctx.mode === 'summary' && ctx.trackProp === 'href') {
          for (const v of eff.valSet.values()) {
            if (v.kind === 'param' && v.id === ctx.targetId) {
              ctx.foundHrefLink = true
            }
          }
        } else if (ctx.mode === 'emit') {
          if (eff.explicit && !eff.explicit.isStringLit && eff.explicit.isDirectUrlExpr) {
            recordOrEmit(eff.explicit.valSet, ['GET'], ctx)
          }
        }
      }
      return
    }
    if (ts.isJsxNamespacedName(tag)) return

    function collectCallHelperProps() {
      const hmap = new Map()
      for (const [attrName, entry] of activeProps) {
        addCarryProp(hmap, attrName, entry.valSet)
      }
      for (const sp of activeSpreads) {
        for (const v of sp.valSet.values()) {
          if (v.kind === 'obj') {
            for (const [k, pv] of v.props) {
              if (!sp.overridden.has(k)) addCarryProp(hmap, k, pv)
            }
          }
        }
      }
      return hmap
    }

    function collectPassedProps() {
      const passed = new Set()
      let hasUnknownSpread = false
      for (const [attrName, entry] of activeProps) {
        if (!entry.valSet.has('undef')) {
          passed.add(attrName)
          collectNestedPassedFromValSet(attrName, entry.valSet, passed, 0)
        }
      }
      for (const sp of activeSpreads) {
        if (!sp.valSet || sp.valSet.size === 0) {
          hasUnknownSpread = true
          continue
        }
        const items = [...sp.valSet.values()]
        const objs = items.filter(v => v.kind === 'obj')
        const hasFalsy = items.some(v => v.kind === 'falsy' || v.kind === 'undef')
        const allConcrete = items.every(
          v => v.kind === 'obj' || v.kind === 'falsy' || v.kind === 'undef')
        if (!allConcrete || objs.some(v => v.hasUnknownSpread)) {
          hasUnknownSpread = true
          continue
        }
        if (hasFalsy || objs.length === 0) continue
        const candidateKeys = new Set()
        if (objs[0].passedProps) {
          for (const k of objs[0].passedProps) candidateKeys.add(k)
        } else {
          for (const [k, pv] of objs[0].props) {
            if (!pv.has('undef') && !(objs[0].optionalKeys && objs[0].optionalKeys.has(k))) {
              candidateKeys.add(k)
            }
          }
        }
        for (let i = 1; i < objs.length; i++) {
          const oi = objs[i]
          for (const k of [...candidateKeys]) {
            const ok = oi.passedProps
              ? oi.passedProps.has(k)
              : (oi.props.has(k) && !oi.props.get(k).has('undef')
                 && !(oi.optionalKeys && oi.optionalKeys.has(k)))
            if (!ok) candidateKeys.delete(k)
          }
        }
        for (const k of candidateKeys) {
          if (!sp.overridden.has(k)) {
            passed.add(k)
            let sub = makeValSet()
            for (const o of objs) {
              const pv = o.props.get(k)
              if (pv) sub = union(sub, pv)
            }
            if (sub.size > 0) collectNestedPassedFromValSet(k, sub, passed, 0)
          }
        }
      }
      return { passed, hasUnknownSpread }
    }

    function buildCallPropsObj(passed) {
      const props = new Map()
      for (const [attrName, entry] of activeProps) {
        props.set(attrName, entry.valSet)
      }
      for (const sp of activeSpreads) {
        for (const v of sp.valSet.values()) {
          if (v.kind === 'obj') {
            for (const [k, pv] of v.props) {
              if (!sp.overridden.has(k)) props.set(k, union(props.get(k), pv))
            }
          }
        }
      }
      return valOf({
        kind: 'obj',
        node: openNode,
        props,
        spreadPropsObjs: [],
        passedProps: passed,
      })
    }

    const tagVals = evalExpr(tag, scope, ctx)
    const callHelperMap = tagVals.size > 0 ? collectCallHelperProps() : null
    const { passed: passedProps, hasUnknownSpread } = tagVals.size > 0
      ? collectPassedProps()
      : { passed: new Set(), hasUnknownSpread: false }
    let callPropsObj = null
    const getCallPropsObj = () => {
      if (!callPropsObj) callPropsObj = buildCallPropsObj(passedProps)
      return callPropsObj
    }
    for (const tv of tagVals.values()) {
      if (tv.kind !== 'fn') continue
      const targetFn = tv.node
      const targetDefScope = tv.defScope

      if (ctx.mode === 'discover') {
        calledJsxTargets.add(targetFn)
        const carriedHere = new Set()
        if (callHelperMap && callHelperMap.size > 0) {
          for (const [attrName, vs] of callHelperMap) {
            const filtered = filterHelperVals(vs, true)
            for (const hv of filtered.values()) {
              addIncomingHelperProp(targetFn, attrName, hv)
            }
            if (passedProps.has(attrName) && !vs.has('undef')
                && filtered.size > 0 && !filtered.has('undef')) {
              carriedHere.add(attrName)
            }
          }
        }
        const defKeys = collectPropDefaultKeys(targetFn)
        for (const dk of defKeys) {
          if (dk === 'url' || dk === 'href' || dk.endsWith('.url') || dk.endsWith('.href')
              || passedProps.has(dk)) continue
          const defVal = evalPropDefault(targetFn, targetDefScope, dk, ctx, getCallPropsObj())
          const filtered = filterHelperVals(defVal, true)
          for (const hv of filtered.values()) {
            addIncomingHelperProp(targetFn, dk, hv)
          }
          if (!hasUnknownSpread && filtered.size > 0 && !filtered.has('undef')) {
            carriedHere.add(dk)
          }
        }
        recordCarriedIncomingProps(targetFn, carriedHere)
      }

      const urlRes = ensurePropSummary(targetFn, targetDefScope, 'url', callHelperMap, passedProps)
      const hrefRes = ensurePropSummary(targetFn, targetDefScope, 'href', callHelperMap, passedProps)

      const urlMs = urlRes.methods
      if (urlMs && urlMs.size > 0) {
        const urlInfo = findPropTargetInfo(targetFn, 'url')
        const urlPath = urlInfo ? urlInfo.path : ['url']
        const urlDot = urlPath.join('.')
        const eff = effectivePropPath(urlPath)
        recordOrEmit(eff.valSet, [...urlMs], ctx)
        if (!passedProps.has(urlDot) && !hasUnknownSpread) {
          const defUrl = evalPropDefault(targetFn, targetDefScope, urlPath, ctx, getCallPropsObj())
          recordOrEmit(defUrl, [...urlMs], ctx)
        }
      }

      const hrefFetchMs = hrefRes.methods
      const isHrefLink = !!hrefRes.foundHrefLink
      if ((hrefFetchMs && hrefFetchMs.size > 0) || isHrefLink) {
        const hrefInfo = findPropTargetInfo(targetFn, 'href')
        const hrefPath = hrefInfo ? hrefInfo.path : ['href']
        const hrefDot = hrefPath.join('.')
        const eff = effectivePropPath(hrefPath)
        if (hrefFetchMs && hrefFetchMs.size > 0) {
          recordOrEmit(eff.valSet, [...hrefFetchMs], ctx)
          if (!passedProps.has(hrefDot) && !hasUnknownSpread) {
            const defHref = evalPropDefault(
              targetFn, targetDefScope, hrefPath, ctx, getCallPropsObj())
            recordOrEmit(defHref, [...hrefFetchMs], ctx)
          }
        }
        if (isHrefLink) {
          if (ctx.mode === 'summary' && ctx.trackProp === 'href') {
            for (const v of eff.valSet.values()) {
              if (v.kind === 'param' && v.id === ctx.targetId) {
                ctx.foundHrefLink = true
              }
            }
          } else if (ctx.mode === 'emit') {
            const allowLink = eff.explicit ? !eff.explicit.isStringLit : true
            if (allowLink) recordOrEmit(eff.valSet, ['GET'], ctx)
          }
        }
      }
    }
  }

  function deferNestedFn(fnNode, defScope, ctx) {
    if (!ctx.deferred) return
    ctx.deferred.push({ fnNode, defScope })
  }

  function isQueryOrEmptyValSet(vs) {
    if (!vs || vs.size === 0) return false
    for (const v of vs.values()) {
      if (v.kind === 'str') {
        if (v.text !== '' && !v.text.startsWith('?') && !v.text.startsWith('#')) return false
      } else if (v.kind === 'tpl') {
        if (v.template !== '' && !v.template.startsWith('?') && !v.template.startsWith('#')) return false
      } else {
        return false
      }
    }
    return true
  }

  function concatValSets(lhs, rhs, exprPos) {
    const out = makeValSet()
    if (!lhs || lhs.size === 0) return out
    const rhsItems = rhs ? [...rhs.values()] : []
    const rhsHasQuery = rhsItems.some(r =>
      (r.kind === 'str' && (r.text.startsWith('?') || r.text.startsWith('#')))
      || (r.kind === 'tpl' && (r.template.startsWith('?') || r.template.startsWith('#'))))
    const rhsHasEmpty = rhsItems.some(r =>
      (r.kind === 'str' && r.text === '') || (r.kind === 'tpl' && r.template === ''))
    for (const l of lhs.values()) {
      if (l.kind === 'param') {
        if (l.hasQuery || rhsHasQuery) {
          const nv = { kind: 'param', id: l.id, hasQuery: true }
          out.set(valKey(nv), nv)
        } else if (rhsHasEmpty) {
          out.set(valKey(l), l)
        }
      } else if (l.kind === 'str' || l.kind === 'tpl') {
        const lText = l.kind === 'str' ? l.text : l.template
        if (lText.includes('?') || lText.includes('#')) {
          out.set(valKey(l), l)
        } else if (rhsItems.length > 0) {
          for (const r of rhsItems) {
            if (r.kind === 'str' || r.kind === 'tpl') {
              const rText = r.kind === 'str' ? r.text : r.template
              if (rText === '' || rText.startsWith('?') || rText.startsWith('#')) {
                const nv = l.kind === 'tpl'
                  ? { kind: 'tpl', template: lText + rText, pos: l.pos }
                  : { kind: 'str', text: lText + rText, pos: l.pos }
                out.set(valKey(nv), nv)
              } else {
                const isTpl = l.kind === 'tpl' || r.kind === 'tpl'
                const nv = isTpl
                  ? { kind: 'tpl', template: lText + rText, pos: exprPos }
                  : { kind: 'str', text: lText + rText, pos: exprPos }
                out.set(valKey(nv), nv)
              }
            }
          }
        } else if (lText.startsWith('/') && lText.endsWith('/')) {
          const nv = { kind: 'tpl', template: lText + '{}', pos: exprPos }
          out.set(valKey(nv), nv)
        }
      }
    }
    return out
  }

  function evalExpr(rawNode, scope, ctx) {
    if (!rawNode || ctx.depth > MAX_DEPTH) return EMPTY
    const node = unwrap(rawNode)
    if (!node) return EMPTY
    ctx.depth++
    try {
      if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
        return valOf({ kind: 'str', text: node.text, pos: node.getStart(sf) })
      }
      if (ts.isTemplateExpression(node)) {
        const spanVals = node.templateSpans.map(sp => evalExpr(sp.expression, scope, ctx))
        const buildTail = (startIdx, initText) => {
          let tail = initText
          for (let i = startIdx; i < node.templateSpans.length; i++) {
            const sp = node.templateSpans[i]
            const sv = spanVals[i]
            const lit = sp.literal.text
            if (isQueryOrEmptyValSet(sv)
                && (lit === '' || lit.startsWith('?') || lit.startsWith('#') || lit.startsWith('&'))) {
              tail += lit
            } else {
              tail += '{}' + lit
            }
          }
          return tail
        }
        if (node.head.text === '' && node.templateSpans.length >= 1) {
          const firstLit = node.templateSpans[0].literal.text
          let isQueryOnlyAfterFirst = (
            (node.templateSpans.length === 1 && firstLit === '')
            || firstLit.startsWith('?')
            || firstLit.startsWith('#')
          )
          if (!isQueryOnlyAfterFirst && firstLit === '' && node.templateSpans.length >= 2) {
            let allQuery = true
            let sawQuestion = false
            for (let i = 1; i < node.templateSpans.length; i++) {
              const sv = spanVals[i]
              const lit = node.templateSpans[i].literal.text
              const svOk = sv && sv.size > 0 && [...sv.values()].every(v => {
                const t = v.kind === 'str' ? v.text : (v.kind === 'tpl' ? v.template : null)
                if (t === null) return false
                if (t.startsWith('?') || t.startsWith('#')) { sawQuestion = true; return true }
                return t === '' || (sawQuestion && t.startsWith('&'))
              })
              const litOk = lit === '' || lit.startsWith('?') || lit.startsWith('#')
                || (sawQuestion && lit.startsWith('&'))
              if (lit.startsWith('?') || lit.startsWith('#')) sawQuestion = true
              if (!svOk || !litOk) { allQuery = false; break }
            }
            if (allQuery) isQueryOnlyAfterFirst = true
          }
          if (isQueryOnlyAfterFirst) {
            const out = makeValSet()
            const addedQuery = firstLit !== '' || node.templateSpans.length > 1
            for (const v of spanVals[0].values()) {
              if (v.kind === 'param') {
                const nv = addedQuery ? { kind: 'param', id: v.id, hasQuery: true } : v
                out.set(valKey(nv), nv)
              } else if (v.kind === 'str') {
                const nv = { kind: 'str', text: v.text + firstLit, pos: v.pos }
                out.set(valKey(nv), nv)
              } else if (v.kind === 'tpl') {
                const nv = { kind: 'tpl', template: v.template + firstLit, pos: v.pos }
                out.set(valKey(nv), nv)
              }
            }
            if (out.size > 0) return out
          } else {
            const out = makeValSet()
            const tail = buildTail(1, firstLit)
            const tplPos = node.getStart(sf)
            for (const v of spanVals[0].values()) {
              if (v.kind === 'str' && v.text.startsWith('/')) {
                const nv = { kind: 'tpl', template: v.text + tail, pos: tplPos }
                out.set(valKey(nv), nv)
              } else if (v.kind === 'tpl' && v.template.startsWith('/')) {
                const nv = { kind: 'tpl', template: v.template + tail, pos: tplPos }
                out.set(valKey(nv), nv)
              }
            }
            if (out.size > 0) return out
          }
        }
        const template = buildTail(0, node.head.text)
        return valOf({ kind: 'tpl', template, pos: node.getStart(sf) })
      }
      if (ts.isIdentifier(node)) {
        const found = scope.lookup(node.text)
        return found ? new Map(found) : EMPTY
      }
      if (ts.isPropertyAccessExpression(node)) {
        const objExpr = unwrap(node.expression)
        if (ts.isIdentifier(objExpr)
            && (objExpr.text === 'window' || objExpr.text === 'globalThis')
            && node.name.text === 'fetch'
            && scope.lookup(objExpr.text) === null) {
          return valOf({ kind: 'fetch' })
        }
        const objVals = evalExpr(node.expression, scope, ctx)
        return extractPropFromValSet(objVals, node.name.text, ctx.trackProp)
      }
      if (ts.isElementAccessExpression(node)) {
        const objVals = evalExpr(node.expression, scope, ctx)
        const keyVals = evalExpr(node.argumentExpression, scope, ctx)
        const keys = extractStrings(keyVals)
        if (keys.length === 0) return EMPTY
        let out = makeValSet()
        for (const k of keys) {
          out = union(out, extractPropFromValSet(objVals, k, ctx.trackProp))
        }
        return out
      }
      if (ts.isConditionalExpression(node)) {
        evalExpr(node.condition, scope, ctx)
        const tv = evalExpr(node.whenTrue, scope, ctx)
        const fv = evalExpr(node.whenFalse, scope, ctx)
        let out = union(tv, fv)
        if (tv.size === 0 && hasObjVal(fv)) out = union(out, emptyBranchMarker(node.whenTrue))
        else if (fv.size === 0 && hasObjVal(tv)) out = union(out, emptyBranchMarker(node.whenFalse))
        return out
      }
      if (ts.isBinaryExpression(node)) {
        const op = node.operatorToken.kind
        if (op === ts.SyntaxKind.CommaToken) {
          evalExpr(node.left, scope, ctx)
          return evalExpr(node.right, scope, ctx)
        }
        if (op === ts.SyntaxKind.EqualsToken) {
          const rhs = evalExpr(node.right, scope, ctx)
          assignTarget(node.left, rhs, scope, ctx)
          return rhs
        }
        if (op === ts.SyntaxKind.BarBarEqualsToken
            || op === ts.SyntaxKind.QuestionQuestionEqualsToken) {
          const lhs = evalExpr(node.left, scope, ctx)
          const rhs = evalExpr(node.right, scope, ctx)
          const joined = union(lhs, rhs)
          assignTarget(node.left, joined, scope, ctx)
          return joined
        }
        if (op === ts.SyntaxKind.AmpersandAmpersandEqualsToken) {
          evalExpr(node.left, scope, ctx)
          const rhs = evalExpr(node.right, scope, ctx)
          assignTarget(node.left, rhs, scope, ctx)
          return rhs
        }
        if (op === ts.SyntaxKind.PlusEqualsToken) {
          const lhs = evalExpr(node.left, scope, ctx)
          const rhs = evalExpr(node.right, scope, ctx)
          const next = concatValSets(lhs, rhs, node.getStart(sf))
          assignTarget(node.left, next, scope, ctx)
          return next
        }
        if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
          evalExpr(node.left, scope, ctx)
          const rv = evalExpr(node.right, scope, ctx)
          return hasObjVal(rv) ? union(rv, valOf({ kind: 'falsy' })) : rv
        }
        if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
          const lv = evalExpr(node.left, scope, ctx)
          const rv = evalExpr(node.right, scope, ctx)
          const isNullishCoalesce = op === ts.SyntaxKind.QuestionQuestionToken
          // Concrete JS objects, functions, and non-empty strings (or any string under `??`)
          // short-circuit without mixing `rv`.
          if (lv.size > 0 && [...lv.values()].every(v =>
              v.kind === 'obj' || v.kind === 'fn' || v.kind === 'fetch' || v.kind === 'read'
              || (v.kind === 'str' && (isNullishCoalesce || v.text.length > 0))
              || (v.kind === 'tpl' && (isNullishCoalesce || v.template.replace(/\{\}/g, '').length > 0)))) {
            return lv
          }
          let out = union(withoutUndef(lv), rv)
          if (lv.size === 0 && hasObjVal(rv)) out = union(out, emptyBranchMarker(node.left))
          else if (rv.size === 0 && hasObjVal(lv)) out = union(out, emptyBranchMarker(node.right))
          return out
        }
        if (op === ts.SyntaxKind.PlusToken) {
          const lhs = evalExpr(node.left, scope, ctx)
          const rhs = evalExpr(node.right, scope, ctx)
          return concatValSets(lhs, rhs, node.getStart(sf))
        }
        evalExpr(node.left, scope, ctx)
        evalExpr(node.right, scope, ctx)
        return EMPTY
      }
      if (ts.isCallExpression(node)) {
        const calleeVals = evalExpr(node.expression, scope, ctx)
        let reactWrap = null
        for (const cv of calleeVals.values()) {
          if (cv.kind === 'reactWrapper') {
            reactWrap = cv.name
            break
          }
        }
        if (reactWrap === 'useMemo' && node.arguments.length >= 1
            && !ts.isSpreadElement(node.arguments[0])) {
          for (let i = 1; i < node.arguments.length; i++) {
            const a = node.arguments[i]
            if (ts.isSpreadElement(a)) evalExpr(a.expression, scope, ctx)
            else evalExpr(a, scope, ctx)
          }
          const factoryExpr = unwrap(node.arguments[0])
          if (factoryExpr && (ts.isArrowFunction(factoryExpr) || ts.isFunctionExpression(factoryExpr))) {
            return evalZeroArgReturn(factoryExpr, scope, ctx)
          }
          const fVals = evalExpr(node.arguments[0], scope, ctx)
          let out = makeValSet()
          for (const fv of fVals.values()) {
            if (fv.kind === 'fn') {
              out = union(out, evalZeroArgReturn(fv.node, fv.defScope, ctx))
            }
          }
          return out
        }
        const argVals = node.arguments.map(a =>
          ts.isSpreadElement(a) ? (evalExpr(a.expression, scope, ctx), EMPTY) : evalExpr(a, scope, ctx))
        for (const cv of calleeVals.values()) {
          if (cv.kind === 'hook') return valOf({ kind: 'read' })
        }
        if ((reactWrap === 'memo' || reactWrap === 'forwardRef' || reactWrap === 'useCallback')
            && argVals.length >= 1) {
          return argVals[0]
        }
        const passedIndices = new Set()
        let sawSpread = false
        for (let i = 0; i < node.arguments.length; i++) {
          if (ts.isSpreadElement(node.arguments[i])) {
            sawSpread = true
            continue
          }
          if (!sawSpread && !argVals[i].has('undef')) passedIndices.add(i)
        }
        const extraArgs = { passedIndices, argVals }
        const hasArg0 = node.arguments.length >= 1 && !ts.isSpreadElement(node.arguments[0])
        for (const cv of calleeVals.values()) {
          if (cv.kind === 'fetch') {
            if (hasArg0) {
              const ms = extractFetchMethods(argVals[1])
              recordOrEmit(argVals[0], ms, ctx)
            }
          } else if (cv.kind === 'read') {
            if (hasArg0) recordOrEmit(argVals[0], ['GET'], ctx)
          } else if (cv.kind === 'fn') {
            const ms = ensurePosSummary(cv.node, cv.defScope, extraArgs)
            if (ms && ms.size > 0) {
              if (hasArg0) {
                recordOrEmit(argVals[0], [...ms], ctx)
                if (argVals[0].has('undef')) {
                  const p0 = cv.node.parameters && cv.node.parameters[0]
                  if (p0 && p0.initializer) {
                    const def0 = evalExpr(p0.initializer, cv.defScope, ctx)
                    recordOrEmit(def0, [...ms], ctx)
                  }
                }
              } else if (node.arguments.length === 0) {
                const p0 = cv.node.parameters && cv.node.parameters[0]
                if (p0 && p0.initializer) {
                  const def0 = evalExpr(p0.initializer, cv.defScope, ctx)
                  recordOrEmit(def0, [...ms], ctx)
                }
              }
            }
            if ((hasArg0 && (hasObjVal(argVals[0]) || argVals[0].has('undef')))
                || node.arguments.length === 0) {
              analyzeObjArgCall(
                cv.node,
                cv.defScope,
                hasArg0 ? argVals[0] : EMPTY,
                node.arguments.length,
                extraArgs,
                ctx,
              )
            }
          }
        }
        recordPotentialThrow(ctx)
        return EMPTY
      }
      if (ts.isNewExpression(node)) {
        evalExpr(node.expression, scope, ctx)
        if (node.arguments) {
          for (const a of node.arguments) evalExpr(a, scope, ctx)
        }
        recordPotentialThrow(ctx)
        return EMPTY
      }
      if (ts.isArrowFunction(node) || ts.isFunctionExpression(node)) {
        deferNestedFn(node, scope, ctx)
        return valOf({ kind: 'fn', node, defScope: scope })
      }
      if (ts.isObjectLiteralExpression(node)) {
        const props = new Map()
        const spreadPropsObjs = []
        const optionalKeys = new Set()
        const passedPropsSet = new Set()
        let hasPassedProps = false
        let objHasUnknownSpread = false
        for (const p of node.properties) {
          if (ts.isPropertyAssignment(p)) {
            const k = propNameText(p.name, scope, ctx)
            const pv = evalExpr(p.initializer, scope, ctx)
            if (k !== null) {
              props.set(k, pv)
              optionalKeys.delete(k)
              if (pv.has('undef')) passedPropsSet.delete(k)
              else passedPropsSet.add(k)
              for (const sp of spreadPropsObjs) sp.excluded.add(k)
            }
          } else if (ts.isShorthandPropertyAssignment(p)) {
            const k = p.name.text
            const pv = evalExpr(p.name, scope, ctx)
            props.set(k, pv)
            optionalKeys.delete(k)
            if (pv.has('undef')) passedPropsSet.delete(k)
            else passedPropsSet.add(k)
            for (const sp of spreadPropsObjs) sp.excluded.add(k)
          } else if (ts.isMethodDeclaration(p)) {
            const k = propNameText(p.name, scope, ctx)
            deferNestedFn(p, scope, ctx)
            if (k !== null) {
              props.set(k, valOf({ kind: 'fn', node: p, defScope: scope }))
              optionalKeys.delete(k)
              passedPropsSet.add(k)
              for (const sp of spreadPropsObjs) sp.excluded.add(k)
            }
          } else if (ts.isGetAccessorDeclaration(p) || ts.isSetAccessorDeclaration(p)) {
            deferNestedFn(p, scope, ctx)
          } else if (ts.isSpreadAssignment(p)) {
            const sv = evalSpreadValSet(p.expression, scope, ctx)
            const items = [...sv.values()]
            const objs = items.filter(v => v.kind === 'obj')
            const allConcreteObjs = objs.length > 0 && objs.length === sv.size
            const allObjs = allConcreteObjs && objs.every(o => !o.hasUnknownSpread)
            if (sv.size === 0 || items.some(v => v.kind === 'opaque' || v.kind === 'propsObj'
                || (v.kind === 'obj' && v.hasUnknownSpread))) {
              objHasUnknownSpread = true
            }
            const commonPassed = new Set()
            if (allConcreteObjs) {
              if (objs[0].passedProps) {
                for (const k of objs[0].passedProps) commonPassed.add(k)
              } else {
                for (const [k, pv] of objs[0].props) {
                  if (!pv.has('undef') && !(objs[0].optionalKeys && objs[0].optionalKeys.has(k))) {
                    commonPassed.add(k)
                  }
                }
              }
              for (let i = 1; i < objs.length; i++) {
                const oi = objs[i]
                for (const k of [...commonPassed]) {
                  const ok = oi.passedProps
                    ? oi.passedProps.has(k)
                    : (oi.props.has(k) && !oi.props.get(k).has('undef')
                       && !(oi.optionalKeys && oi.optionalKeys.has(k)))
                  if (!ok) commonPassed.delete(k)
                }
              }
              if (objs.some(o => o.passedProps)) {
                hasPassedProps = true
              }
              for (const k of commonPassed) passedPropsSet.add(k)
            }
            const commonKeys = new Set()
            if (allObjs) {
              for (const k of objs[0].props.keys()) {
                if (!(objs[0].optionalKeys && objs[0].optionalKeys.has(k))) commonKeys.add(k)
              }
              for (let i = 1; i < objs.length; i++) {
                const oi = objs[i]
                for (const k of [...commonKeys]) {
                  if (!oi.props.has(k) || (oi.optionalKeys && oi.optionalKeys.has(k))) {
                    commonKeys.delete(k)
                  }
                }
              }
              for (const k of commonPassed) commonKeys.add(k)
              for (const k of commonKeys) {
                props.delete(k)
                optionalKeys.delete(k)
                for (const sp of spreadPropsObjs) sp.excluded.add(k)
              }
            }
            const defPresentBefore = new Set()
            for (const k of props.keys()) {
              if (!optionalKeys.has(k)) defPresentBefore.add(k)
            }
            for (const item of items) {
              if (item.kind === 'obj') {
                for (const [k, pv] of item.props) {
                  props.set(k, union(props.get(k), pv))
                }
                for (const sp of item.spreadPropsObjs) {
                  spreadPropsObjs.push({ id: sp.id, excluded: new Set(sp.excluded) })
                }
              } else if (item.kind === 'propsObj') {
                spreadPropsObjs.push({ id: item.id, excluded: new Set(item.excluded) })
              }
            }
            if (objs.length > 0) {
              for (const k of props.keys()) {
                if (!defPresentBefore.has(k) && (!allObjs || !commonKeys.has(k))) {
                  optionalKeys.add(k)
                }
              }
            }
          }
        }
        const objVal = { kind: 'obj', node, props, spreadPropsObjs }
        if (optionalKeys.size > 0) objVal.optionalKeys = optionalKeys
        if (objHasUnknownSpread) objVal.hasUnknownSpread = true
        if (hasPassedProps) objVal.passedProps = passedPropsSet
        return valOf(objVal)
      }
      if (ts.isArrayLiteralExpression(node)) {
        for (const el of node.elements) {
          if (ts.isSpreadElement(el)) evalExpr(el.expression, scope, ctx)
          else if (!ts.isOmittedExpression(el)) evalExpr(el, scope, ctx)
        }
        return EMPTY
      }
      if (ts.isJsxSelfClosingElement(node)) {
        handleJsxOpen(node, scope, ctx)
        return EMPTY
      }
      if (ts.isJsxElement(node)) {
        handleJsxOpen(node.openingElement, scope, ctx)
        for (const ch of node.children) {
          if (ts.isJsxExpression(ch) && ch.expression) evalExpr(ch.expression, scope, ctx)
          else if (ts.isJsxElement(ch) || ts.isJsxSelfClosingElement(ch) || ts.isJsxFragment(ch)) {
            evalExpr(ch, scope, ctx)
          }
        }
        return EMPTY
      }
      if (ts.isJsxFragment(node)) {
        for (const ch of node.children) {
          if (ts.isJsxExpression(ch) && ch.expression) evalExpr(ch.expression, scope, ctx)
          else if (ts.isJsxElement(ch) || ts.isJsxSelfClosingElement(ch) || ts.isJsxFragment(ch)) {
            evalExpr(ch, scope, ctx)
          }
        }
        return EMPTY
      }
      if (ts.isClassExpression(node)) {
        return walkClassMembers(node, scope, ctx)
      }
      if (ts.isVoidExpression(node)) {
        if (node.expression) evalExpr(node.expression, scope, ctx)
        return valOf({ kind: 'undef' })
      }
      if (ts.isAwaitExpression(node)) {
        if (node.expression) evalExpr(node.expression, scope, ctx)
        recordPotentialThrow(ctx)
        return EMPTY
      }
      if (ts.isPrefixUnaryExpression(node)
          || ts.isPostfixUnaryExpression(node)
          || ts.isDeleteExpression(node) || ts.isTypeOfExpression(node)
          || ts.isSpreadElement(node) || ts.isYieldExpression(node)) {
        if (node.expression) evalExpr(node.expression, scope, ctx)
        else if (node.operand) evalExpr(node.operand, scope, ctx)
        return EMPTY
      }
      if (ts.isTaggedTemplateExpression(node)) {
        evalExpr(node.tag, scope, ctx)
        evalExpr(node.template, scope, ctx)
        recordPotentialThrow(ctx)
        return EMPTY
      }
      return EMPTY
    } finally {
      ctx.depth--
    }
  }

  function walkClassMembers(classNode, scope, ctx) {
    const staticProps = new Map()
    for (const member of classNode.members || []) {
      const isStatic = !!(member.modifiers && member.modifiers.some(
        m => m.kind === ts.SyntaxKind.StaticKeyword))
      if (ts.isMethodDeclaration(member) || ts.isConstructorDeclaration(member)
          || ts.isGetAccessorDeclaration(member) || ts.isSetAccessorDeclaration(member)) {
        deferNestedFn(member, scope, ctx)
        if (isStatic && ts.isMethodDeclaration(member)) {
          const k = propNameText(member.name, scope, ctx)
          if (k !== null) staticProps.set(k, valOf({ kind: 'fn', node: member, defScope: scope }))
        }
      } else if (ts.isPropertyDeclaration(member) && member.initializer) {
        const pv = evalExpr(member.initializer, scope, ctx)
        if (isStatic) {
          const k = propNameText(member.name, scope, ctx)
          if (k !== null) staticProps.set(k, pv)
        }
      } else if (ts.isClassStaticBlockDeclaration && ts.isClassStaticBlockDeclaration(member)) {
        walkBlockStatements(member.body.statements, new Scope(scope), ctx, false)
      }
    }
    return valOf({ kind: 'obj', node: classNode, props: staticProps, spreadPropsObjs: [] })
  }

  function isHelperVal(v, depth = 0) {
    if (!v || depth > 4) return false
    if (v.kind === 'fetch' || v.kind === 'read') return true
    if (v.kind === 'fn') {
      return !!(v.node && v.node.parameters && v.node.parameters.length > 0)
    }
    if (v.kind === 'obj') {
      for (const pv of v.props.values()) {
        for (const item of pv.values()) {
          if (isHelperVal(item, depth + 1)) return true
        }
      }
    }
    return false
  }

  function stripUrlKeysFromObj(v, depth = 0) {
    if (!v || v.kind !== 'obj' || depth > 4) return v
    const nextProps = new Map()
    for (const [k, pv] of v.props) {
      if (k === 'url' || k === 'href') continue
      const sub = makeValSet()
      for (const item of pv.values()) {
        const cleaned = stripUrlKeysFromObj(item, depth + 1)
        sub.set(valKey(cleaned), cleaned)
      }
      nextProps.set(k, sub)
    }
    const out = Object.assign({}, v, { props: nextProps })
    if (v.optionalKeys && v.optionalKeys.size > 0) {
      const opt = new Set()
      for (const ok of v.optionalKeys) {
        if (ok !== 'url' && ok !== 'href') opt.add(ok)
      }
      if (opt.size > 0) out.optionalKeys = opt
      else delete out.optionalKeys
    }
    return out
  }

  function stripHelperVal(v, depth = 0, suppressDefaults = false) {
    if (!v || depth > 4) return null
    if (v.kind === 'fetch' || v.kind === 'read') return v
    if (v.kind === 'fn') {
      return (v.node && v.node.parameters && v.node.parameters.length > 0) ? v : null
    }
    if (isHttpMethodStr(v)) return v
    if (v.kind === 'obj') {
      const nextProps = new Map()
      for (const [k, pv] of v.props) {
        if (k === 'url' || k === 'href') continue
        const sub = makeValSet()
        let hasMethodCarry = false
        let hasMethodObjCarry = false
        for (const item of pv.values()) {
          const stripped = stripHelperVal(item, depth + 1, suppressDefaults)
          if (stripped) {
            sub.set(valKey(stripped), stripped)
            if (isMethodOrInitVal(item, depth + 1)) {
              hasMethodCarry = true
              if (item.kind === 'obj') hasMethodObjCarry = true
            }
          }
        }
        if (hasMethodCarry) {
          for (const item of pv.values()) {
            if (item.kind === 'undef' || item.kind === 'falsy' || item.kind === 'opaque') {
              sub.set(valKey(item), item)
            } else if (hasMethodObjCarry && item.kind === 'obj'
                && !isMethodOrInitVal(item, depth + 1) && !isHelperVal(item, depth + 1)) {
              const emptyObj = {
                kind: 'obj', node: item.node, props: new Map(), spreadPropsObjs: [],
              }
              if (suppressDefaults) emptyObj.suppressDefaults = true
              sub.set(valKey(emptyObj), emptyObj)
            }
          }
        }
        if (sub.size > 0) nextProps.set(k, sub)
      }
      if (nextProps.size === 0) return null
      const out = {
        kind: 'obj',
        node: v.node,
        props: nextProps,
        spreadPropsObjs: [],
      }
      if (suppressDefaults) out.suppressDefaults = true
      if (v.optionalKeys && v.optionalKeys.size > 0) {
        const opt = new Set()
        for (const ok of v.optionalKeys) {
          if (nextProps.has(ok)) opt.add(ok)
        }
        if (opt.size > 0) out.optionalKeys = opt
      }
      return out
    }
    return null
  }

  function filterHelperVals(vs, suppressDefaults = true) {
    const out = makeValSet()
    if (!vs || vs.size === 0) return out
    let hasMethodCarry = false
    let hasMethodObjCarry = false
    for (const v of vs.values()) {
      const hv = stripHelperVal(v, 0, suppressDefaults)
      if (hv) {
        out.set(valKey(hv), hv)
        if (isMethodOrInitVal(v, 0)) {
          hasMethodCarry = true
          if (v.kind === 'obj') hasMethodObjCarry = true
        }
      }
    }
    if (hasMethodCarry) {
      for (const v of vs.values()) {
        if (v.kind === 'undef' || v.kind === 'falsy' || v.kind === 'opaque') {
          out.set(valKey(v), v)
        } else if (hasMethodObjCarry && v.kind === 'obj'
            && !isMethodOrInitVal(v, 0) && !isHelperVal(v, 0)) {
          const emptyObj = {
            kind: 'obj', node: v.node, props: new Map(), spreadPropsObjs: [],
          }
          if (suppressDefaults) emptyObj.suppressDefaults = true
          out.set(valKey(emptyObj), emptyObj)
        }
      }
    }
    return out
  }

  function insertPropPath(propsMap, dotKey, valSet, anchorNode, synthContainers) {
    if (!valSet || valSet.size === 0) return
    if (!dotKey.includes('.')) {
      propsMap.set(dotKey, union(propsMap.get(dotKey), valSet))
      return
    }
    const parts = dotKey.split('.')
    let curMap = propsMap
    let prefix = ''
    for (let i = 0; i < parts.length - 1; i++) {
      const seg = parts[i]
      prefix = prefix ? (prefix + '.' + seg) : seg
      let synth = synthContainers.get(prefix)
      if (!synth) {
        synth = {
          kind: 'obj',
          node: { _synthPath: prefix, _anchor: anchorNode },
          props: new Map(),
          spreadPropsObjs: [],
          suppressDefaults: true,
        }
        synthContainers.set(prefix, synth)
        curMap.set(seg, union(curMap.get(seg), valOf(synth)))
      }
      curMap = synth.props
    }
    const leaf = parts[parts.length - 1]
    curMap.set(leaf, union(curMap.get(leaf), valSet))
  }

  function cloneScopeChainOnto(leafScope, targetAncestor, fnNode, realFnScope, depth, clonedMap) {
    if (leafScope === targetAncestor) return realFnScope
    if (clonedMap.has(leafScope)) return clonedMap.get(leafScope)
    const parentClone = cloneScopeChainOnto(
      leafScope.parent, targetAncestor, fnNode, realFnScope, depth, clonedMap)
    const clone = new Scope(parentClone, leafScope.isFunc)
    clonedMap.set(leafScope, clone)
    for (const [k, vs] of leafScope.bindings) {
      clone.bindings.set(k, rebindEvalDefaultSet(vs, fnNode, realFnScope, depth + 1, clonedMap))
    }
    return clone
  }

  function rebindEvalDefaultVal(v, fnNode, realFnScope, depth = 0, clonedScopes = new Map()) {
    if (!v || depth > 5) return v
    if (v.kind === 'fn' && v.defScope) {
      let anc = v.defScope
      while (anc && anc._evalDefaultFor !== fnNode) anc = anc.parent
      if (anc) {
        const nextScope = anc === v.defScope
          ? realFnScope
          : cloneScopeChainOnto(v.defScope, anc, fnNode, realFnScope, depth, clonedScopes)
        return { kind: 'fn', node: v.node, defScope: nextScope }
      }
    }
    if (v.kind === 'obj') {
      let changed = false
      const nextProps = new Map()
      for (const [pk, pvs] of v.props) {
        const sub = makeValSet()
        for (const item of pvs.values()) {
          const rb = rebindEvalDefaultVal(item, fnNode, realFnScope, depth + 1, clonedScopes)
          if (rb !== item) changed = true
          sub.set(valKey(rb), rb)
        }
        nextProps.set(pk, sub)
      }
      return changed ? Object.assign({}, v, { props: nextProps }) : v
    }
    return v
  }

  function rebindEvalDefaultSet(vs, fnNode, realFnScope, depth = 0, clonedScopes = new Map()) {
    if (!vs || vs.size === 0 || depth > 5) return vs ? new Map(vs) : EMPTY
    const out = makeValSet()
    for (const v of vs.values()) {
      const rb = rebindEvalDefaultVal(v, fnNode, realFnScope, depth, clonedScopes)
      out.set(valKey(rb), rb)
    }
    return out
  }

  function walkDeferredClosure(fnNode, defScope, ctx) {
    if (!fnNode || !fnNode.body || ctx.mode === 'hoist') return
    if (ctx.mode !== 'summary' && ctx.visitedFns) {
      if (ctx.visitedFns.has(fnNode)) return
      ctx.visitedFns.add(fnNode)
    }
    pushUndoFrame()
    try {
      const fnScope = new Scope(defScope, true)
      if (fnNode.name && ts.isIdentifier(fnNode.name) && ts.isFunctionExpression(fnNode)) {
        fnScope.declare(fnNode.name.text, valOf({ kind: 'fn', node: fnNode, defScope }))
      }
      const inc = ctx.mode !== 'summary' ? incomingHelperProps.get(fnNode) : null
      const useUncalledExportDefaults = (
        ctx.mode !== 'summary'
        && (ctx.mode === 'emit' || ctx.round > 0)
        && exportedFns.has(fnNode)
        && !calledJsxTargets.has(fnNode)
      )
      let propsMap = null
      const synthContainers = new Map()
      const param0 = fnNode.parameters && fnNode.parameters[0]
      const alwaysCarried = alwaysCarriedIncomingProps.get(fnNode)
      if (inc && inc.size > 0) {
        propsMap = new Map()
        for (const [dk, vs] of inc) {
          let boundVs = rebindEvalDefaultSet(vs, fnNode, fnScope)
          if (!alwaysCarried || !alwaysCarried.has(dk)) {
            boundVs = union(boundVs, valOf({ kind: 'undef' }))
          }
          insertPropPath(propsMap, dk, boundVs, param0, synthContainers)
        }
      }
      if (useUncalledExportDefaults) {
        const defKeys = collectPropDefaultKeys(fnNode)
        for (const dk of defKeys) {
          if (dk === 'url' || dk === 'href' || dk.endsWith('.url') || dk.endsWith('.href')) continue
          const hv = filterHelperVals(evalPropDefault(fnNode, defScope, dk, ctx))
          if (hv.size > 0) {
            if (!propsMap) propsMap = new Map()
            insertPropPath(propsMap, dk, rebindEvalDefaultSet(hv, fnNode, fnScope), param0, synthContainers)
          }
        }
      }
      for (let i = 0; i < (fnNode.parameters ? fnNode.parameters.length : 0); i++) {
        const param = fnNode.parameters[i]
        if (i === 0 && propsMap && propsMap.size > 0) {
          const incObj = valOf({
            kind: 'obj',
            node: param,
            props: propsMap,
            spreadPropsObjs: [],
            suppressDefaults: true,
          })
          bindPattern(param.name, incObj, fnScope, ctx, 'declare')
        } else if (useUncalledExportDefaults && ts.isIdentifier(param.name) && param.initializer) {
          const hv = filterHelperVals(evalExpr(param.initializer, defScope, ctx))
          bindPattern(param.name, hv, fnScope, ctx, 'declare')
        } else {
          bindPattern(param.name, EMPTY, fnScope, ctx, 'declare')
        }
      }
      walkFunctionBody(fnNode, fnScope, ctx)
    } finally {
      popUndoFrame(defScope, true)
    }
  }

  function evalZeroArgReturn(fnNode, defScope, ctx) {
    if (!fnNode || !fnNode.body || ctx.depth > MAX_DEPTH) return EMPTY
    const fScope = new Scope(defScope, true)
    if (fnNode.name && ts.isIdentifier(fnNode.name) && ts.isFunctionExpression(fnNode)) {
      fScope.declare(fnNode.name.text, valOf({ kind: 'fn', node: fnNode, defScope }))
    }
    for (const p of fnNode.parameters || []) {
      bindPattern(p.name, EMPTY, fScope, ctx, 'declare')
    }
    if (!ts.isBlock(fnNode.body)) {
      return evalExpr(fnNode.body, fScope, ctx)
    }
    const prevRet = ctx.returnVals
    const prevTargets = ctx.targets
    const prevUnwind = ctx.unwindStack
    const prevInThrow = ctx.inThrowExpr
    const prevActivePass2 = ctx.activePass2Loops
    const prevExitSnaps = ctx.exitSnaps
    const prevExitScope = ctx.exitScope
    const collected = makeValSet()
    ctx.returnVals = collected
    ctx.targets = []
    ctx.unwindStack = []
    ctx.inThrowExpr = false
    ctx.activePass2Loops = new Set()
    ctx.exitSnaps = null
    ctx.exitScope = null
    try {
      const varNames = []
      collectVarDeclNames(fnNode.body, varNames)
      for (const vn of varNames) {
        if (!fScope.bindings.has(vn)) fScope.declare(vn, EMPTY)
      }
      walkBlockStatements(fnNode.body.statements, fScope, ctx, false)
      return collected
    } finally {
      ctx.returnVals = prevRet
      ctx.targets = prevTargets
      ctx.unwindStack = prevUnwind
      ctx.inThrowExpr = prevInThrow
      ctx.activePass2Loops = prevActivePass2
      ctx.exitSnaps = prevExitSnaps
      ctx.exitScope = prevExitScope
    }
  }

  function walkFunctionBody(fnNode, fnScope, ctx) {
    if (!fnNode.body || ctx.depth > MAX_DEPTH) return
    ctx.depth++
    const prevDeferred = ctx.deferred
    const prevRet = ctx.returnVals
    const prevTargets = ctx.targets
    const prevUnwind = ctx.unwindStack
    const prevInThrow = ctx.inThrowExpr
    const prevActivePass2 = ctx.activePass2Loops
    const prevExitSnaps = ctx.exitSnaps
    const prevExitScope = ctx.exitScope
    ctx.deferred = []
    ctx.returnVals = null
    ctx.targets = []
    ctx.unwindStack = []
    ctx.inThrowExpr = false
    ctx.activePass2Loops = new Set()
    ctx.exitSnaps = fnScope.parent ? [] : null
    ctx.exitScope = fnScope.parent || null
    try {
      let bodyFlow = 'normal'
      if (ts.isBlock(fnNode.body)) {
        const varNames = []
        collectVarDeclNames(fnNode.body, varNames)
        for (const vn of varNames) {
          if (!fnScope.bindings.has(vn)) fnScope.declare(vn, EMPTY)
        }
        bodyFlow = walkBlockStatements(fnNode.body.statements, fnScope, ctx, false)
      } else {
        evalExpr(fnNode.body, fnScope, ctx)
      }
      const pending = ctx.deferred
      ctx.deferred = []
      for (const item of pending) {
        walkDeferredClosure(item.fnNode, item.defScope, ctx)
      }
      if (ctx.exitSnaps && ctx.exitSnaps.length > 0 && ctx.exitScope) {
        const toMerge = bodyFlow === 'normal'
          ? [captureMutables(ctx.exitScope), ...ctx.exitSnaps]
          : ctx.exitSnaps
        mergeBranchMutables(toMerge)
      }
    } finally {
      ctx.deferred = prevDeferred
      ctx.returnVals = prevRet
      ctx.targets = prevTargets
      ctx.unwindStack = prevUnwind
      ctx.inThrowExpr = prevInThrow
      ctx.activePass2Loops = prevActivePass2
      ctx.exitSnaps = prevExitSnaps
      ctx.exitScope = prevExitScope
      ctx.depth--
    }
  }

  function hasExportModifier(node) {
    return !!(node && node.modifiers && node.modifiers.some(
      m => m.kind === ts.SyntaxKind.ExportKeyword))
  }

  function hoistStatements(stmts, scope, isRoot) {
    for (const stmt of stmts) {
      if (ts.isFunctionDeclaration(stmt)) {
        if (stmt.name) {
          scope.declare(stmt.name.text, valOf({ kind: 'fn', node: stmt, defScope: scope }))
        }
        if (isRoot && hasExportModifier(stmt)) exportedFns.add(stmt)
      } else if (ts.isVariableStatement(stmt)) {
        const isConst = !!(stmt.declarationList.flags & ts.NodeFlags.Const)
        const isVar = !(stmt.declarationList.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))
        if (!isRoot && isVar) continue
        for (const d of stmt.declarationList.declarations) {
          const names = []
          collectBindingNames(d.name, names)
          for (const n of names) {
            if (isRoot && !isConst && scope.mutableNames) scope.mutableNames.add(n)
            if (!scope.bindings.has(n)) scope.declare(n, EMPTY)
          }
        }
      } else if (ts.isClassDeclaration(stmt) && stmt.name) {
        scope.declare(stmt.name.text, EMPTY)
      } else if (isRoot && ts.isImportDeclaration(stmt) && stmt.importClause) {
        const clause = stmt.importClause
        if (clause.isTypeOnly) continue
        const modSpec = ts.isStringLiteral(stmt.moduleSpecifier)
          ? stmt.moduleSpecifier.text
          : ''
        const isReactMod = modSpec === 'react'
        if (clause.name) {
          scope.declare(
            clause.name.text,
            isReactMod ? valOf({ kind: 'reactNamespace' }) : EMPTY,
          )
        }
        if (clause.namedBindings) {
          if (ts.isNamespaceImport(clause.namedBindings)) {
            scope.declare(
              clause.namedBindings.name.text,
              isReactMod ? valOf({ kind: 'reactNamespace' }) : EMPTY,
            )
          } else if (ts.isNamedImports(clause.namedBindings)) {
            for (const spec of clause.namedBindings.elements) {
              if (spec.isTypeOnly) continue
              const orig = (spec.propertyName || spec.name).text
              const local = spec.name.text
              if (orig === 'useConsoleRead') {
                scope.declare(local, valOf({ kind: 'hook' }))
              } else if (isReactMod && REACT_WRAPPER_NAMES.has(orig)) {
                scope.declare(local, valOf({ kind: 'reactWrapper', name: orig }))
              } else {
                scope.declare(local, EMPTY)
              }
            }
          }
        }
      }
    }
    if (isRoot) {
      const dummyCtx = {
        mode: 'hoist',
        targetId: -1,
        trackProp: 'url',
        foundMethods: new Set(),
        foundHrefLink: false,
        targets: [],
        unwindStack: [],
        inThrowExpr: false,
        activePass2Loops: new Set(),
        depth: 0,
        deferred: null,
        returnVals: null,
      }
      const unwrapWrappedFn = (expr, allowBareId = false) => {
        let cur = unwrap(expr)
        const seenIds = new Set()
        for (let step = 0; step < 8 && cur; step++) {
          if (ts.isArrowFunction(cur) || ts.isFunctionExpression(cur)
              || ts.isFunctionDeclaration(cur)) {
            return cur
          }
          if (ts.isIdentifier(cur) && (step > 0 || allowBareId)) {
            if (seenIds.has(cur.text)) return null
            seenIds.add(cur.text)
            const bound = scope.lookup(cur.text)
            if (bound) {
              for (const bv of bound.values()) {
                if (bv.kind === 'fn') return bv.node
              }
            }
            return null
          }
          if ((step > 0 || allowBareId) && ts.isPropertyAccessExpression(cur)) {
            const pv = evalExpr(cur, scope, dummyCtx)
            for (const bv of pv.values()) {
              if (bv.kind === 'fn') return bv.node
            }
            return null
          }
          if (ts.isCallExpression(cur) && cur.arguments.length >= 1) {
            const cv = evalExpr(cur.expression, scope, dummyCtx)
            let wrapName = null
            for (const item of cv.values()) {
              if (item.kind === 'reactWrapper') { wrapName = item.name; break }
            }
            if (wrapName === 'memo' || wrapName === 'forwardRef' || wrapName === 'useCallback') {
              cur = unwrap(cur.arguments[0])
              continue
            }
          }
          break
        }
        return null
      }
      for (const stmt of stmts) {
        if (ts.isVariableStatement(stmt)) {
          const isConst = !!(stmt.declarationList.flags & ts.NodeFlags.Const)
          for (const d of stmt.declarationList.declarations) {
            if (!ts.isIdentifier(d.name) || !d.initializer) continue
            const init = unwrap(d.initializer)
            const wrappedFn = unwrapWrappedFn(init, isConst)
            if (wrappedFn) {
              scope.declare(d.name.text, valOf({ kind: 'fn', node: wrappedFn, defScope: scope }))
            } else if (ts.isObjectLiteralExpression(init)) {
              const ov = evalExpr(init, scope, dummyCtx)
              scope.declare(d.name.text, ov)
            } else if (isConst && (ts.isStringLiteral(init) || ts.isNoSubstitutionTemplateLiteral(init))) {
              scope.declare(d.name.text, valOf({ kind: 'str', text: init.text, pos: init.getStart(sf) }))
            }
            if (hasExportModifier(stmt)) {
              const bound = scope.lookup(d.name.text)
              if (bound) {
                for (const bv of bound.values()) {
                  if (bv.kind === 'fn') exportedFns.add(bv.node)
                }
              }
            }
          }
        } else if (ts.isClassDeclaration(stmt) && stmt.name) {
          const cv = walkClassMembers(stmt, scope, dummyCtx)
          scope.declare(stmt.name.text, cv)
        }
      }
      for (const stmt of stmts) {
        if (ts.isExportDeclaration(stmt) && !stmt.moduleSpecifier
            && stmt.exportClause && ts.isNamedExports(stmt.exportClause)) {
          for (const spec of stmt.exportClause.elements) {
            if (spec.isTypeOnly) continue
            const orig = (spec.propertyName || spec.name).text
            const bound = scope.lookup(orig)
            if (bound) {
              for (const bv of bound.values()) {
                if (bv.kind === 'fn') exportedFns.add(bv.node)
              }
            }
          }
        }
      }
    }
  }

  function unwindAbrupt(ctx, destKind, target = null, minTargetDepth = -1) {
    // Route an abrupt exit strictly to the INNERMOST enclosing handler on
    // ctx.unwindStack so each `finally` runs in order and forwards its own
    // post-finally state to the next handler or loop/switch/label target.
    if (ctx.unwindStack && ctx.unwindStack.length > 0) {
      for (let i = ctx.unwindStack.length - 1; i >= 0; i--) {
        const fr = ctx.unwindStack[i]
        if (fr.targetDepth <= minTargetDepth) break
        if (fr.kind === 'catch') {
          if (destKind === 'throw') {
            fr.throwSnaps.push(captureMutables(fr.scope))
            return true
          }
          if (destKind === 'callThrow') {
            fr.callThrowSnaps.push(captureMutables(fr.scope))
            return true
          }
          continue
        }
        if (fr.kind === 'finally') {
          fr.exits.push({
            destKind,
            target,
            snap: captureMutables(fr.scope),
          })
          return true
        }
      }
    }
    if (target) {
      const snap = captureMutables(target.scope)
      if (destKind === 'break') target.breakSnaps.push(snap)
      else if (destKind === 'continue') target.continueSnaps.push(snap)
    } else if ((destKind === 'return' || destKind === 'throw') && ctx.exitSnaps && ctx.exitScope) {
      ctx.exitSnaps.push(captureMutables(ctx.exitScope))
    }
    return false
  }

  function recordPotentialThrow(ctx) {
    if (ctx.inThrowExpr || !ctx.unwindStack || ctx.unwindStack.length === 0) return
    unwindAbrupt(ctx, 'callThrow', null, -1)
  }

  function snapsDiffer(a, b) {
    if (a.length !== b.length) return true
    for (let i = 0; i < a.length; i++) {
      const ma = a[i][1]
      const mb = b[i][1]
      if (ma.size !== mb.size) return true
      for (const [k, va] of ma) {
        const vb = mb.get(k)
        if (!vb || va.size !== vb.size) return true
        for (const vk of va.keys()) {
          if (!vb.has(vk)) return true
        }
      }
    }
    return false
  }

  function runLoop(outerScope, bodyScope, bodyStmt, incExpr, condExpr, isDoWhile, ctx, pendingLabel) {
    const baseSnap = captureMutables(bodyScope)
    const preLoopVisited = ctx.visitedFns ? new Set(ctx.visitedFns) : null
    const target = {
      kind: 'loop',
      label: pendingLabel,
      scope: bodyScope,
      breakSnaps: [],
      continueSnaps: [],
    }
    ctx.targets.push(target)
    let bodyFlow = 'normal'
    let afterSnap = null
    const postContSnaps = []
    const hasFooter = !!(incExpr || (isDoWhile && condExpr))
    try {
      bodyFlow = runInBranch(bodyStmt, bodyScope, ctx)
      if (bodyFlow === 'normal') {
        if (incExpr) evalExpr(incExpr, bodyScope, ctx)
        if (isDoWhile && condExpr) evalExpr(condExpr, bodyScope, ctx)
        afterSnap = captureMutables(bodyScope)
      }
      const p1ContSnaps = target.continueSnaps.slice()
      let p1PostContSnap = null
      if (p1ContSnaps.length > 0) {
        if (hasFooter) {
          mergeBranchMutables(p1ContSnaps)
          if (incExpr) evalExpr(incExpr, bodyScope, ctx)
          if (isDoWhile && condExpr) evalExpr(condExpr, bodyScope, ctx)
          p1PostContSnap = captureMutables(bodyScope)
          postContSnaps.push(p1PostContSnap)
        } else {
          for (const s of p1ContSnaps) postContSnaps.push(s)
        }
      }
      const activePass2 = ctx.activePass2Loops
      const canPass2 = !activePass2 || (!activePass2.has(bodyStmt) && activePass2.size < 3)
      const needsPass2 = canPass2 && (
        p1ContSnaps.length > 0
        || (bodyFlow === 'normal' && afterSnap && snapsDiffer(baseSnap, afterSnap))
      )
      if (needsPass2) {
        const nextEntry = [baseSnap]
        if (p1PostContSnap) {
          nextEntry.push(p1PostContSnap)
        } else {
          for (const s of p1ContSnaps) nextEntry.push(s)
        }
        if (bodyFlow === 'normal' && afterSnap) nextEntry.push(afterSnap)
        mergeBranchMutables(nextEntry)
        const pass1Visited = ctx.visitedFns
        if (preLoopVisited) ctx.visitedFns = new Set(preLoopVisited)
        if (activePass2) activePass2.add(bodyStmt)
        const contBeforeP2 = target.continueSnaps.length
        try {
          if (!isDoWhile && condExpr) evalExpr(condExpr, bodyScope, ctx)
          const pass2Flow = runInBranch(bodyStmt, bodyScope, ctx)
          if (pass2Flow === 'normal') {
            if (incExpr) evalExpr(incExpr, bodyScope, ctx)
            if (isDoWhile && condExpr) evalExpr(condExpr, bodyScope, ctx)
            const p2Snap = captureMutables(bodyScope)
            if (bodyFlow === 'normal' && afterSnap) {
              mergeBranchMutables([afterSnap, p2Snap])
              afterSnap = captureMutables(bodyScope)
            } else {
              bodyFlow = 'normal'
              afterSnap = p2Snap
            }
          }
          const p2ContSnaps = target.continueSnaps.slice(contBeforeP2)
          if (p2ContSnaps.length > 0) {
            if (hasFooter) {
              mergeBranchMutables(p2ContSnaps)
              if (incExpr) evalExpr(incExpr, bodyScope, ctx)
              if (isDoWhile && condExpr) evalExpr(condExpr, bodyScope, ctx)
              postContSnaps.push(captureMutables(bodyScope))
            } else {
              for (const s of p2ContSnaps) postContSnaps.push(s)
            }
          }
        } finally {
          if (pass1Visited) {
            for (const f of ctx.visitedFns) pass1Visited.add(f)
            ctx.visitedFns = pass1Visited
          }
          if (activePass2) activePass2.delete(bodyStmt)
        }
      }
    } finally {
      ctx.targets.pop()
    }
    const exitSnaps = []
    if (!isDoWhile) exitSnaps.push(baseSnap)
    if (bodyFlow === 'normal' && afterSnap) exitSnaps.push(afterSnap)
    for (const s of postContSnaps) exitSnaps.push(s)
    for (const s of target.breakSnaps) exitSnaps.push(s)
    if (isDoWhile && exitSnaps.length === 0) return 'terminate'
    if (exitSnaps.length > 0) mergeBranchMutables(exitSnaps)
    else restoreMutables(baseSnap)
    return 'normal'
  }

  function walkStatement(stmt, scope, ctx, pendingLabel = null) {
    if (!stmt || ctx.depth > MAX_DEPTH) return 'normal'
    if (ts.isTypeAliasDeclaration(stmt) || ts.isInterfaceDeclaration(stmt)
        || ts.isImportDeclaration(stmt) || ts.isExportDeclaration(stmt)
        || ts.isEmptyStatement(stmt) || ts.isDebuggerStatement(stmt)) {
      return 'normal'
    }
    ctx.depth++
    try {
      if (ts.isFunctionDeclaration(stmt)) {
        deferNestedFn(stmt, scope, ctx)
        return 'normal'
      }
      if (ts.isClassDeclaration(stmt)) {
        const cv = walkClassMembers(stmt, scope, ctx)
        if (stmt.name) scope.declare(stmt.name.text, cv)
        return 'normal'
      }
      if (ts.isVariableStatement(stmt)) {
        const isConst = !!(stmt.declarationList.flags & ts.NodeFlags.Const)
        const isVar = !(stmt.declarationList.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))
        for (const d of stmt.declarationList.declarations) {
          const rhs = d.initializer ? evalExpr(d.initializer, scope, ctx) : EMPTY
          if (isVar) {
            let targetScope = scope
            while (targetScope.parent && !targetScope.isFunc) targetScope = targetScope.parent
            if (!isConst && targetScope.mutableNames) {
              const names = []
              collectBindingNames(d.name, names)
              for (const n of names) targetScope.mutableNames.add(n)
            }
            bindPattern(d.name, rhs, targetScope, ctx, 'declare')
          } else {
            if (!isConst && scope.mutableNames) {
              const names = []
              collectBindingNames(d.name, names)
              for (const n of names) scope.mutableNames.add(n)
            }
            bindPattern(d.name, rhs, scope, ctx, 'declare')
          }
        }
        return 'normal'
      }
      if (ts.isExpressionStatement(stmt)) {
        evalExpr(stmt.expression, scope, ctx)
        return 'normal'
      }
      if (ts.isReturnStatement(stmt)) {
        if (stmt.expression) {
          const rv = evalExpr(stmt.expression, scope, ctx)
          if (ctx.returnVals) {
            for (const [k, v] of rv) ctx.returnVals.set(k, v)
          }
        }
        unwindAbrupt(ctx, 'return', null, -1)
        return 'terminate'
      }
      if (ts.isThrowStatement(stmt)) {
        if (stmt.expression) {
          const prevInThrow = ctx.inThrowExpr
          ctx.inThrowExpr = true
          try {
            evalExpr(stmt.expression, scope, ctx)
          } finally {
            ctx.inThrowExpr = prevInThrow
          }
        }
        unwindAbrupt(ctx, 'throw', null, -1)
        return 'terminate'
      }
      if (ts.isBreakStatement(stmt)) {
        const lbl = stmt.label ? stmt.label.text : null
        let matchedIdx = -1
        for (let i = ctx.targets.length - 1; i >= 0; i--) {
          const t = ctx.targets[i]
          if (lbl ? t.label === lbl : (t.kind === 'loop' || t.kind === 'switch')) {
            matchedIdx = i
            break
          }
        }
        if (matchedIdx >= 0) {
          const t = ctx.targets[matchedIdx]
          unwindAbrupt(ctx, 'break', t, matchedIdx)
        }
        return 'break'
      }
      if (ts.isContinueStatement(stmt)) {
        const lbl = stmt.label ? stmt.label.text : null
        let matchedIdx = -1
        for (let i = ctx.targets.length - 1; i >= 0; i--) {
          const t = ctx.targets[i]
          if (t.kind === 'loop' && (!lbl || t.label === lbl)) {
            matchedIdx = i
            break
          }
        }
        if (matchedIdx >= 0) {
          const t = ctx.targets[matchedIdx]
          unwindAbrupt(ctx, 'continue', t, matchedIdx)
        }
        return 'continue'
      }
      if (ts.isExportAssignment(stmt)) {
        if (stmt.expression) {
          const ev = evalExpr(stmt.expression, scope, ctx)
          if (!stmt.isExportEquals) {
            for (const v of ev.values()) {
              if (v.kind === 'fn') exportedFns.add(v.node)
            }
          }
        }
        return 'normal'
      }
      if (ts.isBlock(stmt)) {
        const childScope = new Scope(scope, false)
        return walkBlockStatements(stmt.statements, childScope, ctx, false)
      }
      if (ts.isIfStatement(stmt)) {
        evalExpr(stmt.expression, scope, ctx)
        const baseSnap = captureMutables(scope)
        const thenFlow = runInBranch(stmt.thenStatement, scope, ctx)
        const thenSnap = captureMutables(scope)
        restoreMutables(baseSnap)
        if (stmt.elseStatement) {
          const elseFlow = runInBranch(stmt.elseStatement, scope, ctx)
          const elseSnap = captureMutables(scope)
          const live = []
          if (thenFlow === 'normal') live.push(thenSnap)
          if (elseFlow === 'normal') live.push(elseSnap)
          if (live.length > 0) {
            mergeBranchMutables(live)
            return 'normal'
          }
          if (thenFlow === 'terminate' && elseFlow === 'terminate') return 'terminate'
          if (thenFlow === 'break' || elseFlow === 'break') return 'break'
          return 'continue'
        }
        if (thenFlow === 'normal') {
          mergeBranchMutables([baseSnap, thenSnap])
        } else {
          restoreMutables(baseSnap)
        }
        return 'normal'
      }
      if (ts.isForStatement(stmt)) {
        const loopScope = new Scope(scope, false)
        if (stmt.initializer) {
          if (ts.isVariableDeclarationList(stmt.initializer)) {
            const isVar = !(stmt.initializer.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))
            let tgt = loopScope
            if (isVar) {
              tgt = scope
              while (tgt.parent && !tgt.isFunc) tgt = tgt.parent
            }
            for (const d of stmt.initializer.declarations) {
              if (isVar && tgt.mutableNames) {
                const names = []
                collectBindingNames(d.name, names)
                for (const n of names) tgt.mutableNames.add(n)
              }
              const rhs = d.initializer ? evalExpr(d.initializer, loopScope, ctx) : EMPTY
              bindPattern(d.name, rhs, tgt, ctx, 'declare')
            }
          } else {
            evalExpr(stmt.initializer, loopScope, ctx)
          }
        }
        if (stmt.condition) evalExpr(stmt.condition, loopScope, ctx)
        return runLoop(
          scope, loopScope, stmt.statement, stmt.incrementor, stmt.condition, false, ctx, pendingLabel)
      }
      if (ts.isForOfStatement(stmt) || ts.isForInStatement(stmt)) {
        evalExpr(stmt.expression, scope, ctx)
        const loopScope = new Scope(scope, false)
        if (ts.isVariableDeclarationList(stmt.initializer)) {
          const isVar = !(stmt.initializer.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))
          let tgt = loopScope
          if (isVar) {
            tgt = scope
            while (tgt.parent && !tgt.isFunc) tgt = tgt.parent
          }
          for (const d of stmt.initializer.declarations) {
            if (isVar && tgt.mutableNames) {
              const names = []
              collectBindingNames(d.name, names)
              for (const n of names) tgt.mutableNames.add(n)
            }
            bindPattern(d.name, EMPTY, tgt, ctx, 'declare')
          }
        } else {
          assignTarget(stmt.initializer, EMPTY, loopScope, ctx)
        }
        return runLoop(scope, loopScope, stmt.statement, null, null, false, ctx, pendingLabel)
      }
      if (ts.isWhileStatement(stmt)) {
        evalExpr(stmt.expression, scope, ctx)
        return runLoop(
          scope, new Scope(scope, false), stmt.statement, null, stmt.expression, false, ctx, pendingLabel)
      }
      if (ts.isDoStatement(stmt)) {
        return runLoop(
          scope, new Scope(scope, false), stmt.statement, null, stmt.expression, true, ctx, pendingLabel)
      }
      if (ts.isSwitchStatement(stmt)) {
        evalExpr(stmt.expression, scope, ctx)
        const switchScope = new Scope(scope, false)
        const baseSnap = captureMutables(scope)
        const target = {
          kind: 'switch',
          label: pendingLabel,
          scope,
          breakSnaps: [],
          continueSnaps: [],
        }
        ctx.targets.push(target)
        let carrySnaps = []
        let hasDefault = false
        let sawContinue = false
        try {
          for (const clause of stmt.caseBlock.clauses) {
            if (ts.isCaseClause(clause)) evalExpr(clause.expression, switchScope, ctx)
            else hasDefault = true
            if (carrySnaps.length > 0) {
              mergeBranchMutables([baseSnap, ...carrySnaps])
            } else {
              restoreMutables(baseSnap)
            }
            const clauseScope = new Scope(switchScope, false)
            const flow = walkBlockStatements(clause.statements, clauseScope, ctx, false)
            if (flow === 'normal') {
              carrySnaps = [captureMutables(scope)]
            } else {
              if (flow === 'continue') sawContinue = true
              carrySnaps = []
            }
          }
        } finally {
          ctx.targets.pop()
        }
        const exitSnaps = target.breakSnaps
        for (const snap of carrySnaps) exitSnaps.push(snap)
        if (!hasDefault) exitSnaps.push(baseSnap)
        if (exitSnaps.length === 0) return sawContinue ? 'continue' : 'terminate'
        mergeBranchMutables(exitSnaps)
        return 'normal'
      }
      if (ts.isTryStatement(stmt)) {
        const baseSnap = captureMutables(scope)
        const hasFinally = !!stmt.finallyBlock
        const hasCatch = !!stmt.catchClause
        const finFrame = hasFinally
          ? { kind: 'finally', scope, targetDepth: ctx.targets.length, exits: [] }
          : null
        const catchFrame = hasCatch
          ? { kind: 'catch', scope, targetDepth: ctx.targets.length, throwSnaps: [], callThrowSnaps: [] }
          : null
        if (finFrame) ctx.unwindStack.push(finFrame)
        let tryFlow = 'normal'
        let trySnap = null
        let catchFlow = 'normal'
        let catchSnap = null
        try {
          if (catchFrame) ctx.unwindStack.push(catchFrame)
          try {
            tryFlow = runInBranch(stmt.tryBlock, scope, ctx)
          } finally {
            if (catchFrame) ctx.unwindStack.pop()
          }
          trySnap = captureMutables(scope)
          if (hasCatch) {
            const catchEntry = []
            for (const s of catchFrame.throwSnaps) catchEntry.push(s)
            for (const s of catchFrame.callThrowSnaps) catchEntry.push(s)
            if (catchFrame.throwSnaps.length === 0) catchEntry.push(baseSnap)
            if (catchEntry.length === 0) catchEntry.push(baseSnap)
            mergeBranchMutables(catchEntry)
            const catchScope = new Scope(scope, false)
            if (stmt.catchClause.variableDeclaration) {
              bindPattern(stmt.catchClause.variableDeclaration.name, EMPTY, catchScope, ctx, 'declare')
            }
            catchFlow = walkBlockStatements(stmt.catchClause.block.statements, catchScope, ctx, false)
            catchSnap = captureMutables(scope)
          }
        } finally {
          if (finFrame) ctx.unwindStack.pop()
        }
        if (hasFinally) {
          const normalEntry = []
          if (tryFlow === 'normal' && trySnap) normalEntry.push(trySnap)
          if (hasCatch && catchFlow === 'normal' && catchSnap) normalEntry.push(catchSnap)
          const groups = []
          for (const ex of finFrame.exits) {
            let g = groups.find(x => x.destKind === ex.destKind && x.target === ex.target)
            if (!g) {
              g = { destKind: ex.destKind, target: ex.target, snaps: [] }
              groups.push(g)
            }
            g.snaps.push(ex.snap)
          }
          let abruptFinFlow = 'normal'
          let sawRealAbrupt = false
          for (let gi = 0; gi < groups.length; gi++) {
            const g = groups[gi]
            if (g.destKind !== 'callThrow') sawRealAbrupt = true
            mergeBranchMutables(g.snaps)
            const isolateVisited = (gi < groups.length - 1 || normalEntry.length > 0) && ctx.visitedFns
            const prevVisited = isolateVisited ? ctx.visitedFns : null
            if (prevVisited) ctx.visitedFns = new Set(prevVisited)
            let gFlow = 'normal'
            try {
              gFlow = runInBranch(stmt.finallyBlock, scope, ctx)
            } finally {
              if (prevVisited) ctx.visitedFns = prevVisited
            }
            if (gFlow === 'normal') {
              if (g.destKind === 'return' || g.destKind === 'throw' || g.destKind === 'callThrow') {
                unwindAbrupt(ctx, g.destKind, null, -1)
              } else if (g.destKind === 'break' || g.destKind === 'continue') {
                const tIdx = ctx.targets.indexOf(g.target)
                unwindAbrupt(ctx, g.destKind, g.target, tIdx)
              }
            } else if (g.destKind !== 'callThrow') {
              abruptFinFlow = gFlow
            }
          }
          if (normalEntry.length > 0) {
            mergeBranchMutables(normalEntry)
            const nFlow = runInBranch(stmt.finallyBlock, scope, ctx)
            if (nFlow !== 'normal') return nFlow
          } else if (!sawRealAbrupt) {
            restoreMutables(baseSnap)
            const nFlow = runInBranch(stmt.finallyBlock, scope, ctx)
            if (nFlow !== 'normal') return nFlow
          } else if (abruptFinFlow !== 'normal') {
            return abruptFinFlow
          }
        } else if (hasCatch) {
          const live = []
          if (tryFlow === 'normal' && trySnap) live.push(trySnap)
          if (catchFlow === 'normal' && catchSnap) live.push(catchSnap)
          if (live.length > 0) mergeBranchMutables(live)
        } else if (tryFlow === 'normal' && trySnap) {
          mergeBranchMutables([baseSnap, trySnap])
        } else {
          restoreMutables(baseSnap)
        }
        if (tryFlow !== 'normal' && (!hasCatch || catchFlow !== 'normal')) {
          if (tryFlow === 'terminate' && (!hasCatch || catchFlow === 'terminate')) {
            return 'terminate'
          }
          if (tryFlow === 'break' || catchFlow === 'break') return 'break'
          return 'continue'
        }
        return 'normal'
      }
      if (ts.isLabeledStatement(stmt)) {
        const lbl = stmt.label.text
        const inner = stmt.statement
        if (ts.isForStatement(inner) || ts.isForOfStatement(inner)
            || ts.isForInStatement(inner) || ts.isWhileStatement(inner)
            || ts.isDoStatement(inner) || ts.isSwitchStatement(inner)) {
          return walkStatement(inner, scope, ctx, lbl)
        }
        const target = {
          kind: 'label',
          label: lbl,
          scope,
          breakSnaps: [],
          continueSnaps: [],
        }
        ctx.targets.push(target)
        let flow = 'normal'
        try {
          flow = walkStatement(inner, scope, ctx)
        } finally {
          ctx.targets.pop()
        }
        if (flow === 'normal') {
          if (target.breakSnaps.length > 0) {
            mergeBranchMutables([captureMutables(scope), ...target.breakSnaps])
          }
          return 'normal'
        }
        if (target.breakSnaps.length > 0) {
          mergeBranchMutables(target.breakSnaps)
          return 'normal'
        }
        return flow
      }
      if (ts.isWithStatement(stmt)) {
        evalExpr(stmt.expression, scope, ctx)
        return walkStatement(stmt.statement, new Scope(scope, false), ctx)
      }
      return 'normal'
    } finally {
      ctx.depth--
    }
  }

  function flushDeferred(ctx, ownDeferred, prevDeferred) {
    ctx.deferred = prevDeferred
    for (const item of ownDeferred) {
      walkDeferredClosure(item.fnNode, item.defScope, ctx)
    }
  }

  function runInBranch(stmt, scope, ctx) {
    const prevDeferred = ctx.deferred
    const ownDeferred = []
    ctx.deferred = ownDeferred
    try {
      return walkStatement(stmt, scope, ctx)
    } finally {
      flushDeferred(ctx, ownDeferred, prevDeferred)
    }
  }

  function walkBlockStatements(stmts, scope, ctx, isRoot) {
    hoistStatements(stmts, scope, isRoot)
    const prevDeferred = ctx.deferred
    const ownDeferred = []
    ctx.deferred = ownDeferred
    let flow = 'normal'
    let stopIdx = stmts.length
    try {
      for (let i = 0; i < stmts.length; i++) {
        const res = walkStatement(stmts[i], scope, ctx)
        if (res !== 'normal') {
          flow = res
          stopIdx = i + 1
          break
        }
      }
      for (let j = stopIdx; j < stmts.length; j++) {
        if (ts.isFunctionDeclaration(stmts[j])) {
          deferNestedFn(stmts[j], scope, ctx)
        }
      }
    } finally {
      flushDeferred(ctx, ownDeferred, prevDeferred)
    }
    return flow
  }

  function makeRootScope() {
    const root = new Scope(null, true)
    root.declare('undefined', valOf({ kind: 'undef' }))
    root.declare('fetch', valOf({ kind: 'fetch' }))
    root.declare('useConsoleRead', valOf({ kind: 'hook' }))
    root.declare('React', valOf({ kind: 'reactNamespace' }))
    for (const name of REACT_WRAPPER_NAMES) {
      root.declare(name, valOf({ kind: 'reactWrapper', name }))
    }
    return root
  }

  for (let round = 0; round < MAX_FIXED_POINT_ROUNDS; round++) {
    summaryChanged = false
    roundAnalyzedPos = new Set()
    roundAnalyzedProp = new Set()
    roundTruncScopeSlots = new Map()
    truncPosMemo.clear()
    truncPropMemo.clear()
    truncMemoEpoch = mutEpoch
    const rootScope = makeRootScope()
    const discoverCtx = {
      mode: 'discover',
      round,
      targetId: -1,
      trackProp: 'url',
      foundMethods: new Set(),
      foundHrefLink: false,
      targets: [],
      unwindStack: [],
      inThrowExpr: false,
      activePass2Loops: new Set(),
      depth: 0,
      deferred: null,
      visitedFns: new Set(),
    }
    walkBlockStatements(sf.statements, rootScope, discoverCtx, true)
    if (!summaryChanged) {
      if (round === 0) {
        let needsExportDefaultPass = false
        for (const fn of exportedFns) {
          if (calledJsxTargets.has(fn)) continue
          if (collectPropDefaultKeys(fn).length > 0
              || (fn.parameters && fn.parameters.some(p => p.initializer))) {
            needsExportDefaultPass = true
            break
          }
        }
        if (needsExportDefaultPass) continue
      }
      break
    }
  }

  roundAnalyzedPos = new Set()
  roundAnalyzedProp = new Set()
  roundTruncScopeSlots = new Map()
  truncPosMemo.clear()
  truncPropMemo.clear()
  truncMemoEpoch = mutEpoch
  const emitScope = makeRootScope()
  const emitCtx = {
    mode: 'emit',
    targetId: -1,
    trackProp: 'url',
    foundMethods: new Set(),
    foundHrefLink: false,
    targets: [],
    unwindStack: [],
    inThrowExpr: false,
    activePass2Loops: new Set(),
    depth: 0,
    deferred: null,
    visitedFns: new Set(),
    seen: new Set(),
    emitted: [],
    seq: 0,
  }
  walkBlockStatements(sf.statements, emitScope, emitCtx, true)
  emitCtx.emitted.sort((a, b) => (a.pos - b.pos) || (a.seq - b.seq))
  return emitCtx.emitted.map(e => [e.method, e.path])
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity })
rl.on('line', line => {
  if (!line.trim()) return
  try {
    const req = JSON.parse(line)
    work.signed = work.bodies = 0
    most = req.most || {}
    const before = process.cpuUsage()
    const calls = screenCalls(req.text)
    const used = process.cpuUsage(before)
    work.cpu_seconds = (used.user + used.system) / 1e6
    process.stdout.write(JSON.stringify({ calls, work }) + '\n')
  } catch (err) {
    process.stdout.write(JSON.stringify({ error: String(err && err.stack || err) }) + '\n')
  }
})
rl.on('close', () => process.exit(0))
"""


def _resolve_typescript_module():
    """Locate the installed `typescript` package (`web/node_modules/typescript`)."""
    candidates = [
        REPO / "web" / "node_modules" / "typescript",
        pathlib.Path(sys.prefix).parent / "web" / "node_modules" / "typescript",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return str(candidate)
    return "typescript"


class _TsWorker:
    """Persistent Node worker running TypeScript 5.9.x AST analysis over
    newline-delimited JSON; lazily started, auto-restarted if closed, and
    cleanly torn down at interpreter exit with zero ResourceWarnings."""

    def __init__(self):
        self._lock = threading.Lock()
        self._proc = None
        self._script_path = None

    def _cleanup_script_locked(self):
        path = self._script_path
        self._script_path = None
        if path:
            try:
                os.unlink(path)
            except FileNotFoundError:
                pass
            except OSError:
                pass

    def _start(self):
        node = shutil.which("node")
        if node is None:
            raise RuntimeError("Node is required to parse screen calls")
        ts_path = _resolve_typescript_module()
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".cjs",
            prefix="walk-case-0s-",
            delete=False,
            encoding="utf-8",
        ) as tf:
            tf.write(_SCREEN_CALLS_JS)
            script_path = tf.name
        self._script_path = script_path
        try:
            self._proc = subprocess.Popen(
                [node, script_path, ts_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                bufsize=1,
            )
        except BaseException:
            self._cleanup_script_locked()
            raise

    def close(self):
        with self._lock:
            self._close_locked()

    def _close_locked(self):
        proc = self._proc
        self._proc = None
        try:
            if proc is None:
                return
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    try:
                        stream.close()
                    except OSError:
                        pass
            try:
                if proc.poll() is None:
                    proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                proc.terminate()
                try:
                    proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=2.0)
        finally:
            self._cleanup_script_locked()

    def _read_line(self, proc, timeout):
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            ready, _, _ = select.select([proc.stdout], [], [], remaining)
            if ready:
                return proc.stdout.readline()

    #: `timeout` only ends a hang: how fast Node answers proves nothing, and a
    #: loaded machine took more than 15 s for one file.
    def analyze(self, text, *, timeout=120.0):
        return self.measure(text, {}, timeout=timeout)[0]

    def measure(self, text, most, *, timeout=120.0):
        """`(calls, work)` of a screen."""
        payload = json.dumps({"text": text, "most": most}) + "\n"
        with self._lock:
            reused = self._proc is not None and self._proc.poll() is None
            line = None
            for attempt in range(2):
                if self._proc is None or self._proc.poll() is not None:
                    self._close_locked()
                    self._start()
                    reused = False
                proc = self._proc
                try:
                    proc.stdin.write(payload)
                    proc.stdin.flush()
                    line = self._read_line(proc, timeout)
                except OSError:
                    line = ""
                if line:
                    break
                if line == "" and reused and attempt == 0:
                    self._close_locked()
                    reused = False
                    continue
                err = ""
                if proc.stderr is not None and proc.poll() is not None:
                    try:
                        err = proc.stderr.read()
                    except OSError:
                        err = ""
                self._close_locked()
                reason = "timed out" if line is None else "exited unexpectedly"
                raise RuntimeError(
                    f"TypeScript screen_calls worker {reason}: {err.strip()}"
                )
        try:
            answer = json.loads(line)
        except json.JSONDecodeError as exc:
            self.close()
            raise RuntimeError(f"Malformed response from TypeScript worker: {line!r}") from exc
        if "error" in answer:
            raise RuntimeError(f"TypeScript screen_calls error: {answer['error']}")
        return [(method, template) for method, template in answer["calls"]], answer["work"]


_TS_WORKER = _TsWorker()
atexit.register(_TS_WORKER.close)


def screen_calls(text):
    """What a screen's source CALLS: [(method, url template)], parsed via the
    TypeScript compiler AST (`ts.createSourceFile` in TSX mode) with full
    lexical scoping. A literal is a call only where it reaches:
    - the first argument of global `fetch(` (or `window.fetch` /
      `globalThis.fetch`, unless shadowed), a lexically bound
      `useConsoleRead()` reader, or a helper function that fetches its first
      parameter (directly, via local alias/closure, or via another helper);
    - a `url` JSX prop on a component in lexical scope (including member
      expressions like `<UI.ConfirmAct />` and transitive wrappers) that
      actually fetches its `url` prop;
    - an `href` JSX prop on a component that fetches `href`, or an `href={...}`
      link expression on `<a>` (or a component forwarding `href` to `<a>`).
    A fetch's method is read from top-level `method` on its init object, else
    GET. Comments, display props, shadowed bindings, and unfetched constants
    produce zero calls."""
    return _TS_WORKER.analyze(text)


def screen_calls_work(text, **most):
    """`screen_calls(text)` and the work the analysis took: `{"signed": names signed, "bodies": function bodies
    walked, "cpu_seconds": CPU time of the worker}`. The analysis fails as soon as it passes a count given in `most`
    (`signed=` or `bodies=`). The counts are the same on every machine. The CPU time is not, but the analysis only
    computes, and the time either process waits for a CPU is not in it."""
    return _TS_WORKER.measure(text, most)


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


#: Said beside `STAND_INS` only by a walk that moved step 8b's clock
#: (`CompletionWalk.send_unknown`): the attack modules', never the sound one.
MOVED_SEND_UNKNOWN = (
    "a send clock 62 s ahead for the first recovery beat of step 8b, and the "
    "dead worker's lease on the notice made 62 s older, in place of the real "
    "minute the sound walk waits")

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
    "reconciliation window elapses for the lost send without waiting it; "
    "and one beat of that step 55 s after the first hand-over, which must "
    "call no send unknown",
    "clocks moved instead of waited, each on the row that carries it, by the "
    "owner, and read by the product on the database's own clock: the "
    "assignment's one-minute deadline (step 6), the apology's 12 s expiry "
    "(step 5.2a), and the moments the web reports were received, which the "
    "intake's one-minute window counts (steps 0z.1 and 0z)",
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

    def text_in(self, client, *, from_number, body, carrier_message_id=None):
        """The inbound leg: her phone texts the campus; the carrier posts it
        to the product's webhook and hands the reply to her phone."""
        payload = {"from_number": from_number, "body": body}
        if carrier_message_id is not None:
            payload["carrier_message_id"] = carrier_message_id
        r = client.post("/webhooks/sms/inbound", json=payload)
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
