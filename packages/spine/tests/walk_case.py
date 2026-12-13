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


# ── what a screen calls, parsed via TypeScript AST (sound, fail-closed) ─────
_SCREEN_CALLS_JS = r"""
const ts = require('./node_modules/typescript')
const SK = ts.SyntaxKind

const UNVERIFIABLE = 'UNVERIFIABLE'
const UNVERIFIABLE_PREFIX = '/__0s_unverifiable__/'
const REACT_WRAPPERS = new Set(['memo', 'forwardRef'])
const REACT_DEPS_HOOKS = new Set(['useEffect', 'useLayoutEffect', 'useCallback', 'useMemo'])

const ALLOWED_BIN_OPS = new Set([
  SK.EqualsToken, SK.PlusEqualsToken, SK.MinusEqualsToken,
  SK.AmpersandAmpersandToken, SK.BarBarToken, SK.QuestionQuestionToken,
  SK.EqualsEqualsEqualsToken, SK.ExclamationEqualsEqualsToken,
  SK.EqualsEqualsToken, SK.ExclamationEqualsToken,
  SK.LessThanToken, SK.LessThanEqualsToken, SK.GreaterThanToken, SK.GreaterThanEqualsToken,
  SK.PlusToken, SK.MinusToken, SK.AsteriskToken, SK.SlashToken, SK.PercentToken,
  SK.AmpersandToken, SK.BarToken, SK.CaretToken,
  SK.LessThanLessThanToken, SK.GreaterThanGreaterThanToken, SK.GreaterThanGreaterThanGreaterThanToken,
  SK.InKeyword, SK.InstanceOfKeyword, SK.CommaToken,
])

const ALLOWED_UNARY_OPS = new Set([
  SK.ExclamationToken, SK.MinusToken, SK.PlusToken, SK.TildeToken, SK.PlusPlusToken, SK.MinusMinusToken,
])

// Strict positive syntax allowlist over the subset of TS/JSX used by web/src screens.
// Any unmodeled statement, expression, modifier, or operator fails closed with UNVERIFIABLE.
const ALLOWED_SYNTAX_KINDS = new Set([
  SK.SourceFile, SK.EndOfFileToken, SK.Block, SK.EmptyStatement,
  SK.VariableStatement, SK.VariableDeclarationList, SK.VariableDeclaration,
  SK.ExpressionStatement, SK.IfStatement, SK.ForStatement, SK.ForOfStatement,
  SK.SwitchStatement, SK.CaseBlock, SK.CaseClause, SK.DefaultClause,
  SK.ReturnStatement, SK.ThrowStatement, SK.BreakStatement, SK.ContinueStatement,
  SK.TryStatement, SK.CatchClause,
  SK.ImportDeclaration, SK.ImportClause, SK.NamedImports, SK.ImportSpecifier,
  SK.ExportDeclaration, SK.NamedExports, SK.ExportSpecifier, SK.ExportAssignment,
  SK.FunctionDeclaration, SK.ArrowFunction,
  SK.Identifier, SK.Parameter, SK.ObjectBindingPattern, SK.ArrayBindingPattern, SK.BindingElement,
  SK.ObjectLiteralExpression, SK.PropertyAssignment, SK.ShorthandPropertyAssignment, SK.SpreadAssignment,
  SK.ArrayLiteralExpression, SK.SpreadElement,
  SK.CallExpression, SK.NewExpression, SK.PropertyAccessExpression, SK.ElementAccessExpression,
  SK.ParenthesizedExpression, SK.AsExpression, SK.TypeAssertionExpression,
  SK.NonNullExpression, SK.SatisfiesExpression,
  SK.BinaryExpression, SK.ConditionalExpression, SK.PrefixUnaryExpression, SK.PostfixUnaryExpression,
  SK.TypeOfExpression, SK.VoidExpression, SK.AwaitExpression,
  SK.TemplateExpression, SK.TemplateHead, SK.TemplateMiddle, SK.TemplateTail, SK.TemplateSpan,
  SK.NoSubstitutionTemplateLiteral, SK.StringLiteral, SK.NumericLiteral, SK.BigIntLiteral,
  SK.RegularExpressionLiteral, SK.TrueKeyword, SK.FalseKeyword, SK.NullKeyword,
  SK.JsxElement, SK.JsxSelfClosingElement, SK.JsxOpeningElement, SK.JsxClosingElement,
  SK.JsxFragment, SK.JsxOpeningFragment, SK.JsxClosingFragment,
  SK.JsxAttributes, SK.JsxAttribute, SK.JsxSpreadAttribute, SK.JsxExpression, SK.JsxText,
  SK.ExportKeyword, SK.DefaultKeyword, SK.AsyncKeyword, SK.DeclareKeyword,
  SK.DotDotDotToken, SK.QuestionDotToken, SK.QuestionToken, SK.ColonToken, SK.EqualsGreaterThanToken,
  ...ALLOWED_BIN_OPS, ...ALLOWED_UNARY_OPS,
])

// Strict positive ambient global allowlist (all other ambient globals fail closed).
const ALLOWED_SAFE_AMBIENTS = new Set([
  'AbortController', 'Array', 'Boolean', 'DOMException', 'Date', 'Element', 'Error',
  'Event', 'FocusEvent', 'FormEvent', 'HTMLButtonElement', 'HTMLElement', 'HTMLInputElement',
  'Infinity', 'JSON', 'KeyboardEvent', 'Map', 'Math', 'MouseEvent', 'MutationObserver', 'NaN',
  'Node', 'Number', 'Promise', 'Request', 'Response', 'Set', 'String', 'URL', 'URLSearchParams',
  'clearTimeout', 'console', 'encodeURIComponent', 'getComputedStyle', 'isFinite', 'isNaN',
  'parseFloat', 'parseInt', 'queueMicrotask', 'undefined',
])

const ALLOWED_WINDOW_PROPS = new Set(['addEventListener', 'removeEventListener', 'location'])
const ALLOWED_DOCUMENT_PROPS = new Set([
  'addEventListener', 'removeEventListener', 'getElementById', 'activeElement',
  'body', 'visibilityState', 'querySelectorAll',
])
const ALLOWED_OBJECT_PROPS = new Set(['hasOwn', 'keys', 'values', 'entries', 'fromEntries', 'is', 'freeze'])
const FORBIDDEN_PROPS = new Set([
  '__proto__', 'prototype', 'constructor', 'defaultView', 'opener', 'fetch',
  'innerHTML', 'outerHTML', 'insertAdjacentHTML', 'insertAdjacentElement', 'setHTMLUnsafe',
  'appendChild', 'append', 'prepend', 'replaceWith', 'replaceChildren', 'insertBefore', 'replaceChild',
  'setAttribute', 'setAttributeNS', 'setAttributeNode', 'setAttributeNodeNS',
  'getRootNode', 'createElement', 'write', 'writeln', 'setTimeout', 'setInterval', 'view',
  'call', 'apply', 'bind',
  'globalThis', 'top', 'parent', 'frames', 'self', 'eval', 'Function',
  'XMLHttpRequest', 'WebSocket', 'EventSource', 'sendBeacon',
])
const FORBIDDEN_JSX_TAGS = new Set([
  'img', 'iframe', 'script', 'object', 'embed', 'link', 'base', 'audio', 'video', 'source',
])
const FN_META_PROPS = new Set(['name', 'length', 'toString'])

const isWrap = n => !!(n && (ts.isParenthesizedExpression(n) || ts.isAsExpression(n)
  || ts.isTypeAssertionExpression(n) || ts.isNonNullExpression(n) || ts.isSatisfiesExpression(n)))
const unwrap = n => { while (isWrap(n)) n = n.expression; return n }
const unwrapUp = n => { while (isWrap(n.parent)) n = n.parent; return n }
const isExported = n => (ts.getCombinedModifierFlags(n) & ts.ModifierFlags.Export) !== 0
const isAssignOp = k => k >= SK.FirstAssignment && k <= SK.LastAssignment
const propKey = n => (n && (ts.isIdentifier(n) || ts.isStringLiteral(n) || ts.isNumericLiteral(n)) ? n.text : null)

function isAmbientModuleDecl(n) {
  return !!(ts.isModuleDeclaration(n) && ts.isStringLiteral(n.name)
    && ts.canHaveModifiers(n) && (ts.getCombinedModifierFlags(n) & ts.ModifierFlags.Ambient) !== 0)
}

function isTypeOnly(n) {
  for (let c = n; c; c = c.parent) {
    if (ts.isTypeNode(c) || ts.isInterfaceDeclaration(c) || ts.isTypeAliasDeclaration(c)
        || ts.isTypeParameterDeclaration(c)) return true
    if (isAmbientModuleDecl(c)) return true
    if (ts.isHeritageClause(c) && c.token === SK.ImplementsKeyword) return true
    if ((ts.isImportClause(c) || ts.isImportSpecifier(c) || ts.isExportSpecifier(c)
        || ts.isExportDeclaration(c)) && c.isTypeOnly) return true
    if (ts.isImportDeclaration(c) && c.importClause?.isTypeOnly) return true
  }
  return false
}

function isVoidOrTypeofIdent(id) {
  const c = unwrapUp(id)
  return !!(c.parent && ((ts.isVoidExpression(c.parent) || ts.isTypeOfExpression(c.parent))
      && c.parent.expression === c))
}

function staticPrim(expr, isAmbient) {
  const n = unwrap(expr)
  if (!n) return null
  if (n.kind === SK.TrueKeyword) return { val: true }
  if (n.kind === SK.FalseKeyword) return { val: false }
  if (n.kind === SK.NullKeyword) return { val: null }
  if (ts.isIdentifier(n) && n.text === 'undefined' && isAmbient(n)) return { val: undefined }
  if (ts.isIdentifier(n) && n.text === 'NaN' && isAmbient(n)) return { val: NaN }
  if (ts.isNumericLiteral(n)) return { val: Number(n.text) }
  if (ts.isPrefixUnaryExpression(n) && n.operator === SK.MinusToken && ts.isNumericLiteral(unwrap(n.operand))) {
    return { val: -Number(unwrap(n.operand).text) }
  }
  if (ts.isPrefixUnaryExpression(n) && n.operator === SK.PlusToken && ts.isNumericLiteral(unwrap(n.operand))) {
    return { val: +Number(unwrap(n.operand).text) }
  }
  if (ts.isVoidExpression(n) && staticPrim(n.expression, isAmbient)) return { val: undefined }
  if (ts.isBigIntLiteral(n)) return { val: BigInt(n.text.slice(0, -1)) }
  if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return { val: n.text }
  if (ts.isBinaryExpression(n) && n.operatorToken.kind === SK.QuestionQuestionToken) {
    const lp = staticPrim(n.left, isAmbient)
    if (lp) return (lp.val === null || lp.val === undefined) ? staticPrim(n.right, isAmbient) : lp
  }
  return null
}

function staticBool(expr, isAmbient) {
  const n = unwrap(expr)
  if (!n) return null
  const p = staticPrim(n, isAmbient)
  if (p) return Boolean(p.val)
  if (ts.isPrefixUnaryExpression(n) && n.operator === SK.ExclamationToken) {
    const v = staticBool(n.operand, isAmbient); return v === null ? null : !v
  }
  if (ts.isBinaryExpression(n)) {
    const op = n.operatorToken.kind
    if (op === SK.AmpersandAmpersandToken) {
      const l = staticBool(n.left, isAmbient)
      return l === false ? false : l === true ? staticBool(n.right, isAmbient) : null
    }
    if (op === SK.BarBarToken) {
      const l = staticBool(n.left, isAmbient)
      return l === true ? true : l === false ? staticBool(n.right, isAmbient) : null
    }
    if (op === SK.QuestionQuestionToken) {
      const lp = staticPrim(n.left, isAmbient)
      if (lp) return (lp.val === null || lp.val === undefined) ? staticBool(n.right, isAmbient) : Boolean(lp.val)
    }
    const lp = staticPrim(n.left, isAmbient), rp = staticPrim(n.right, isAmbient)
    if (lp && rp) {
      if (op === SK.EqualsEqualsEqualsToken) return lp.val === rp.val
      if (op === SK.ExclamationEqualsEqualsToken) return lp.val !== rp.val
      if (op === SK.EqualsEqualsToken) return lp.val == rp.val
      if (op === SK.ExclamationEqualsToken) return lp.val != rp.val
      if (op === SK.LessThanToken) return lp.val < rp.val
      if (op === SK.LessThanEqualsToken) return lp.val <= rp.val
      if (op === SK.GreaterThanToken) return lp.val > rp.val
      if (op === SK.GreaterThanEqualsToken) return lp.val >= rp.val
    }
  }
  return null
}

function isPureNonNullishLiteral(expr) {
  const n = unwrap(expr)
  if (!n) return false
  return n.kind === SK.TrueKeyword || n.kind === SK.FalseKeyword
    || ts.isNumericLiteral(n) || ts.isBigIntLiteral(n)
    || ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)
    || ts.isObjectLiteralExpression(n) || ts.isArrayLiteralExpression(n)
    || ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)
    || ts.isArrowFunction(n)
}

function isGuaranteedTruthyLiteral(expr) {
  const n = unwrap(expr)
  if (!n) return false
  return ts.isObjectLiteralExpression(n) || ts.isArrayLiteralExpression(n)
    || ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)
    || ts.isArrowFunction(n) || ts.isFunctionExpression(n)
}

function isTerminator(stmt, isAmbient) {
  if (!stmt) return false
  if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)
      || ts.isBreakStatement(stmt) || ts.isContinueStatement(stmt)) return true
  if (ts.isBlock(stmt)) return stmt.statements.some(s => isTerminator(s, isAmbient))
  if (ts.isIfStatement(stmt)) {
    const c = staticBool(stmt.expression, isAmbient)
    if (c === true) return isTerminator(stmt.thenStatement, isAmbient)
    if (c === false) return !!stmt.elseStatement && isTerminator(stmt.elseStatement, isAmbient)
    return !!stmt.elseStatement && isTerminator(stmt.thenStatement, isAmbient) && isTerminator(stmt.elseStatement, isAmbient)
  }
  if (ts.isTryStatement(stmt)) {
    return !!(stmt.finallyBlock && isTerminator(stmt.finallyBlock, isAmbient))
      || (isTerminator(stmt.tryBlock, isAmbient) && (!stmt.catchClause || isTerminator(stmt.catchClause.block, isAmbient)))
  }
  return false
}

function isInsideParamDefault(node) {
  for (let c = node; c; c = c.parent) {
    if (c.parent && (ts.isParameter(c.parent) || ts.isBindingElement(c.parent)) && c.parent.initializer === c) {
      for (let p = c.parent; p; p = p.parent) {
        if (ts.isParameter(p)) return true
        if (ts.isVariableDeclaration(p) || ts.isFunctionLike(p)) break
      }
    }
  }
  return false
}

function rootIdent(node) {
  let c = unwrap(node)
  while (c && (ts.isPropertyAccessExpression(c) || ts.isElementAccessExpression(c))) c = unwrap(c.expression)
  return c && ts.isIdentifier(c) ? c : null
}

function collectWrites(lhs, checker, reassigned, mutated) {
  const n = unwrap(lhs)
  if (!n) return
  if (ts.isIdentifier(n)) { const s = checker.getSymbolAtLocation(n); if (s) reassigned.add(s); return }
  if (ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n)) {
    const r = rootIdent(n); if (r) { const s = checker.getSymbolAtLocation(r); if (s) mutated.add(s) }; return
  }
  if (ts.isArrayLiteralExpression(n)) {
    for (const el of n.elements) {
      const t = ts.isSpreadElement(el) ? el.expression
        : (ts.isBinaryExpression(el) && el.operatorToken.kind === SK.EqualsToken ? el.left : el)
      collectWrites(t, checker, reassigned, mutated)
    }
  } else if (ts.isObjectLiteralExpression(n)) {
    for (const p of n.properties) {
      if (ts.isShorthandPropertyAssignment(p)) { const s = checker.getShorthandAssignmentValueSymbol(p); if (s) reassigned.add(s) }
      else if (ts.isPropertyAssignment(p)) {
        const v = p.initializer
        collectWrites(ts.isBinaryExpression(v) && v.operatorToken.kind === SK.EqualsToken ? v.left : v, checker, reassigned, mutated)
      } else if (ts.isSpreadAssignment(p)) collectWrites(p.expression, checker, reassigned, mutated)
    }
  }
}

function enclosingFnsOf(node) {
  const out = []
  for (let c = node.parent; c; c = c.parent) if (ts.isFunctionLike(c)) out.push(c)
  return out
}

function analyzeScreen(text, isTsx) {
  const filename = isTsx ? 'screen.tsx' : 'screen.ts'
  const source = ts.createSourceFile(filename, text, ts.ScriptTarget.Latest, true,
    isTsx ? ts.ScriptKind.TSX : ts.ScriptKind.TS)
  // TS2657 ("JSX expressions must have one parent element") still parses all sibling JSX nodes intact.
  if (source.parseDiagnostics?.some(d => d.code !== 2657)) {
    return [[UNVERIFIABLE, `${UNVERIFIABLE_PREFIX}parse-error`]]
  }
  const options = { noLib: true, noResolve: true, jsx: ts.JsxEmit.Preserve }
  const host = {
    getSourceFile: name => (name === filename ? source : undefined),
    getDefaultLibFileName: () => 'lib.d.ts', writeFile: () => {}, getCurrentDirectory: () => '',
    getCanonicalFileName: s => s, useCaseSensitiveFileNames: () => true, getNewLine: () => '\n',
    fileExists: name => name === filename, readFile: () => '',
  }
  const checker = ts.createProgram([filename], options, host).getTypeChecker()
  const symbolAt = n => checker.getSymbolAtLocation(n)
  // Synthetic TS globals (globalThis, undefined, NaN) and type-only/ambient declarations are ambient.
  const isAmbientSym = s => !(s?.declarations?.length) || s.declarations.every(d => isTypeOnly(d)
    || (ts.canHaveModifiers(d) && (ts.getCombinedModifierFlags(d) & ts.ModifierFlags.Ambient) !== 0))
  const isAmbient = id => isAmbientSym(symbolAt(id))

  const violations = [], seenViol = new Set()
  const addViolation = r => { if (!seenViol.has(r)) { seenViol.add(r); violations.push([UNVERIFIABLE, `${UNVERIFIABLE_PREFIX}${r}`]) } }

  // Helper: verified React hook/wrapper MUST be explicitly imported from 'react' (never ambient).
  const isReactImport = (s, names) => {
    if (!s || s.declarations?.length !== 1) return false
    const d = s.declarations[0]
    if (!ts.isImportSpecifier(d) || d.isTypeOnly) return false
    const clause = d.parent?.parent
    return !!(clause && !clause.isTypeOnly && clause.parent?.moduleSpecifier?.text === 'react'
      && names.has((d.propertyName ?? d.name).text))
  }
  const isReactHook = (expr, names) => {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n)) return !isAmbient(n) && isReactImport(symbolAt(n), names)
    if (ts.isPropertyAccessExpression(n) && names.has(n.name.text) && ts.isIdentifier(n.expression)) {
      const s = symbolAt(n.expression)
      if (!s || s.declarations?.length !== 1) return false
      const d = s.declarations[0]
      return ts.isImportClause(d) && !d.isTypeOnly && d.parent?.moduleSpecifier?.text === 'react'
    }
    return false
  }
  const unwrapCompFn = expr => {
    let c = unwrap(expr)
    while (c && ts.isCallExpression(c) && !c.questionDotToken) {
      if (!isReactHook(c.expression, REACT_WRAPPERS)) break
      if (c.arguments.length !== 1 || ts.isSpreadElement(c.arguments[0])) {
        addViolation('unsupported-react-wrapper-args'); return expr
      }
      c = unwrap(c.arguments[0])
    }
    return c
  }

  // 0. Strict positive syntax allowlist scan across all non-type-only/non-ambient AST nodes.
  ;(function checkAllowlist(n) {
    if (!n) return
    if (ts.canHaveModifiers(n) && (ts.getCombinedModifierFlags(n) & ts.ModifierFlags.Ambient) !== 0) {
      if (isAmbientModuleDecl(n)) return
      addViolation('unsupported-ambient-declaration'); return
    }
    if (isTypeOnly(n)) return
    if (!ALLOWED_SYNTAX_KINDS.has(n.kind)) { addViolation(`unsupported-syntax:${SK[n.kind]}`); return }
    if (ts.isVariableDeclarationList(n) && !(n.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))) {
      addViolation('unsupported-var'); return
    }
    if (ts.isBinaryExpression(n) && !ALLOWED_BIN_OPS.has(n.operatorToken.kind)) {
      addViolation(`unsupported-op:${SK[n.operatorToken.kind]}`); return
    }
    if ((ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n)) && !ALLOWED_UNARY_OPS.has(n.operator)) {
      addViolation(`unsupported-unary:${SK[n.operator]}`); return
    }
    if ((ts.isPropertyAccessExpression(n) || ts.isPropertyAssignment(n) || ts.isShorthandPropertyAssignment(n))
        && FORBIDDEN_PROPS.has(propKey(n.name))) {
      addViolation('forbidden-property-access'); return
    }
    if (ts.isBindingElement(n) && FORBIDDEN_PROPS.has(propKey(n.propertyName ?? n.name))) {
      addViolation('forbidden-property-access'); return
    }
    if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) {
      if (FORBIDDEN_JSX_TAGS.has(n.tagName.text)) { addViolation('unsupported-dom-sink'); return }
      for (const a of n.attributes.properties) {
        if (!ts.isJsxAttribute(a)) continue
        if (a.name.text === 'dangerouslySetInnerHTML' || a.name.text.toLowerCase() === 'formaction') {
          addViolation('unsupported-dom-sink'); return
        }
        if (n.tagName.text === 'form' && a.name.text === 'action') { addViolation('unsupported-dom-sink'); return }
      }
    }
    ts.forEachChild(n, checkAllowlist)
  })(source)
  if (violations.length > 0) return violations

  // 1. Index declarations and defer non-exported functions / arrows / unused containers / JSX
  const deferredFn = new Map(), deferredUseCb = new Map(), deferredContainerBySym = new Map()
  const deferredContainerNodes = new Set(), deferredJsxNodes = new Set()
  const redeclaredFns = new Map(), symInfo = new Map(), exportedSyms = new Set()
  const constEmptyCandidates = new Set(), disqualifiedEmpty = new Set()

  function register(sym, decl, kind, objLit) {
    if (!sym) return
    const redeclared = (sym.declarations?.length ?? 0) > 1
    const prev = symInfo.get(sym)
    if (prev) { prev.redeclared = true; prev.objLit = null; return }
    symInfo.set(sym, { kind, decl, redeclared, objLit })
  }
  function declBindingSyms(nameNode, out = []) {
    if (!nameNode) return out
    if (ts.isIdentifier(nameNode)) { const s = symbolAt(nameNode); if (s) out.push(s); return out }
    if (ts.isObjectBindingPattern(nameNode) || ts.isArrayBindingPattern(nameNode)) {
      for (const el of nameNode.elements) if (ts.isBindingElement(el)) declBindingSyms(el.name, out)
    }
    return out
  }
  function collectContainerDeferred(expr, fns, jsxTags) {
    const n = unwrap(expr)
    if (!n || isTypeOnly(n)) return
    if (ts.isArrowFunction(n)) { fns.push(n); return }
    if (ts.isBinaryExpression(n)) {
      const op = n.operatorToken.kind
      if (op === SK.CommaToken) { collectContainerDeferred(n.right, fns, jsxTags); return }
      if (op === SK.AmpersandAmpersandToken || op === SK.BarBarToken || op === SK.QuestionQuestionToken) {
        collectContainerDeferred(n.left, fns, jsxTags); collectContainerDeferred(n.right, fns, jsxTags); return
      }
      return
    }
    if (ts.isObjectLiteralExpression(n)) {
      for (const p of n.properties) {
        if (ts.isPropertyAssignment(p)) collectContainerDeferred(p.initializer, fns, jsxTags)
        else if (ts.isSpreadAssignment(p)) collectContainerDeferred(p.expression, fns, jsxTags)
      }
      return
    }
    if (ts.isArrayLiteralExpression(n)) {
      for (const el of n.elements) collectContainerDeferred(ts.isSpreadElement(el) ? el.expression : el, fns, jsxTags)
      return
    }
    if (ts.isConditionalExpression(n)) {
      collectContainerDeferred(n.whenTrue, fns, jsxTags); collectContainerDeferred(n.whenFalse, fns, jsxTags); return
    }
    if (ts.isCallExpression(n) && isReactHook(n.expression, new Set(['useMemo']))
        && n.arguments.length >= 1 && ts.isArrowFunction(unwrap(n.arguments[0]))) {
      // useMemo executes eagerly (so do NOT defer the arrow body itself), but any JSX returned
      // by it is only rendered if the bound variable is read.
      const body = unwrap(n.arguments[0]).body
      if (ts.isBlock(body)) {
        ;(function scanRet(b) {
          if (!b || isTypeOnly(b) || ts.isFunctionLike(b)) return
          if (ts.isReturnStatement(b) && b.expression) collectContainerDeferred(b.expression, [], jsxTags)
          else ts.forEachChild(b, scanRet)
        })(body)
      } else collectContainerDeferred(body, [], jsxTags)
      return
    }
    if (ts.isJsxElement(n) || ts.isJsxFragment(n)) {
      if (ts.isJsxElement(n)) {
        deferredJsxNodes.add(n)
        const tag = n.openingElement.tagName
        if (ts.isIdentifier(tag) && !/^[a-z]/.test(tag.text)) { const s = symbolAt(tag); if (s) jsxTags.push(s) }
        for (const a of n.openingElement.attributes.properties) {
          if (ts.isJsxAttribute(a) && a.initializer && ts.isJsxExpression(a.initializer)) {
            collectContainerDeferred(a.initializer.expression, fns, jsxTags)
          }
        }
      }
      for (const ch of n.children) collectContainerDeferred(ts.isJsxExpression(ch) ? ch.expression : ch, fns, jsxTags)
      return
    }
    if (ts.isJsxSelfClosingElement(n)) {
      deferredJsxNodes.add(n)
      if (ts.isIdentifier(n.tagName) && !/^[a-z]/.test(n.tagName.text)) { const s = symbolAt(n.tagName); if (s) jsxTags.push(s) }
      for (const a of n.attributes.properties) {
        if (ts.isJsxAttribute(a) && a.initializer && ts.isJsxExpression(a.initializer)) {
          collectContainerDeferred(a.initializer.expression, fns, jsxTags)
        }
      }
    }
  }
  ;(function index(n) {
    if (!n || isTypeOnly(n)) return
    if (ts.isFunctionDeclaration(n) && n.name && n.body) {
      const s = symbolAt(n.name); register(s, n, 'function', null)
      if (s) {
        if (isExported(n)) exportedSyms.add(s)
        if ((s.declarations?.length ?? 0) > 1) {
          const arr = redeclaredFns.get(s) ?? []; arr.push(n); redeclaredFns.set(s, arr)
          if (isExported(n)) addViolation('redeclared-function')
        } else if (!isExported(n)) deferredFn.set(s, n)
      }
    } else if (ts.isVariableDeclaration(n)) {
      const list = n.parent
      const isConst = !!(list && ts.isVariableDeclarationList(list) && (list.flags & ts.NodeFlags.Const))
      const stmt = list?.parent, exp = !!(stmt && ts.isVariableStatement(stmt) && isExported(stmt))
      const init = n.initializer ? unwrap(n.initializer) : null
      let deferredSingle = false
      if (ts.isIdentifier(n.name)) {
        const s = symbolAt(n.name)
        register(s, n, isConst ? 'const' : 'let',
          isConst && init && ts.isObjectLiteralExpression(init) ? init : null)
        if (s && exp) exportedSyms.add(s)
        if (s && isConst && !exp && (s.declarations?.length ?? 0) === 1 && init
            && ((ts.isArrayLiteralExpression(init) && init.elements.length === 0)
                || ((ts.isStringLiteral(init) || ts.isNoSubstitutionTemplateLiteral(init)) && init.text === ''))) {
          constEmptyCandidates.add(s)
        }
        if (s && init && (s.declarations?.length ?? 0) === 1 && !exp) {
          const comp = unwrapCompFn(init)
          if (ts.isArrowFunction(comp)) { deferredFn.set(s, comp); deferredSingle = true }
          else if (ts.isCallExpression(init) && isReactHook(init.expression, new Set(['useCallback']))
              && init.arguments.length >= 1 && ts.isArrowFunction(unwrap(init.arguments[0]))) {
            const cbFn = unwrap(init.arguments[0])
            deferredUseCb.set(s, cbFn); deferredContainerNodes.add(cbFn); deferredSingle = true
          }
        }
      } else {
        for (const bs of declBindingSyms(n.name)) {
          register(bs, n, isConst ? 'const' : 'let', null)
          if (exp) exportedSyms.add(bs)
        }
      }
      if (!deferredSingle && !exp) {
        const fns = [], jsxTags = []
        if (init) collectContainerDeferred(init, fns, jsxTags)
        // Also defer uninvoked arrows/JSX inside destructuring default initializers (`const { dead = () => ... } = {}`).
        ;(function scanBindDefaults(bn) {
          if (!bn || ts.isIdentifier(bn)) return
          if (ts.isObjectBindingPattern(bn) || ts.isArrayBindingPattern(bn)) {
            for (const el of bn.elements) {
              if (!ts.isBindingElement(el)) continue
              if (el.initializer) collectContainerDeferred(el.initializer, fns, jsxTags)
              scanBindDefaults(el.name)
            }
          }
        })(n.name)
        if (fns.length || jsxTags.length) {
          const entry = { decl: n, fns, jsxTags }
          for (const f of fns) deferredContainerNodes.add(f)
          for (const bs of declBindingSyms(n.name)) {
            const arr = deferredContainerBySym.get(bs) ?? []; arr.push(entry); deferredContainerBySym.set(bs, arr)
          }
        }
      }
    } else if (ts.isBinaryExpression(n) && n.operatorToken.kind === SK.EqualsToken
        && ts.isExpressionStatement(unwrapUp(n).parent)) {
      const rhs = unwrap(n.right)
      if (rhs) {
        const lhsSyms = new Set(), _m = new Set()
        collectWrites(n.left, checker, lhsSyms, _m)
        const targets = [...lhsSyms].filter(s => !exportedSyms.has(s))
        if (targets.length && _m.size === 0) {
          const fns = [], jsxTags = []
          collectContainerDeferred(rhs, fns, jsxTags)
          if (fns.length || jsxTags.length) {
            const entry = { decl: n, fns, jsxTags }
            for (const f of fns) deferredContainerNodes.add(f)
            for (const s of targets) {
              const arr = deferredContainerBySym.get(s) ?? []; arr.push(entry); deferredContainerBySym.set(s, arr)
            }
          }
        }
      }
    }
    ts.forEachChild(n, index)
  })(source)
  // Disqualify any empty-const candidate referenced anywhere outside `for (... of empty)`.
  ;(function checkEmptyUses(n) {
    if (!n || isTypeOnly(n)) return
    if (ts.isIdentifier(n)) {
      const p = n.parent
      const isDecl = p && ts.isVariableDeclaration(p) && p.name === n
      const isForOfIter = p && ts.isForOfStatement(p) && unwrap(p.expression) === n
      if (!isDecl && !isForOfIter) { const s = symbolAt(n); if (s && constEmptyCandidates.has(s)) disqualifiedEmpty.add(s) }
    }
    ts.forEachChild(n, checkEmptyUses)
  })(source)
  const cleanEmptyConsts = new Set([...constEmptyCandidates].filter(s => !disqualifiedEmpty.has(s)))

  // 2. Unified dead-code-pruned walker + worklist reachability
  const deferredNodes = new Set([...deferredFn.values(), ...deferredContainerNodes])
  const activated = new Set(), activatedContainers = new Set(), referencedSyms = new Set(), readSyms = new Set()
  const worklist = [], reachableBodies = []
  const activate = (sym, isRead = true) => {
    if (!sym) return
    referencedSyms.add(sym)
    if (isRead) readSyms.add(sym)
    if (redeclaredFns.has(sym)) { addViolation('redeclared-function'); return }
    if (!isRead) return
    if (activated.has(sym)) return
    activated.add(sym)
    if (deferredFn.has(sym)) worklist.push({ kind: 'fn', node: deferredFn.get(sym) })
    if (deferredUseCb.has(sym)) worklist.push({ kind: 'fn', node: deferredUseCb.get(sym) })
    for (const entry of deferredContainerBySym.get(sym) ?? []) {
      if (activatedContainers.has(entry.decl)) continue
      activatedContainers.add(entry.decl)
      for (const f of entry.fns) worklist.push({ kind: 'fn', node: f })
      for (const t of entry.jsxTags) activate(t)
    }
  }
  const isConsoleCall = call => {
    if (!ts.isCallExpression(call)) return false
    const c = unwrap(call.expression)
    return !!(c && ts.isPropertyAccessExpression(c) && ts.isIdentifier(unwrap(c.expression))
      && unwrap(c.expression).text === 'console' && isAmbient(unwrap(c.expression)))
  }
  const isDiscardedCallSite = callNode => {
    const up = unwrapUp(callNode), p = up.parent
    if (!p) return false
    if ((ts.isExpressionStatement(p) || ts.isVoidExpression(p) || ts.isTypeOfExpression(p)) && p.expression === up) return true
    if (isConsoleCall(p) && p.arguments.includes(up)) return true
    if (ts.isVariableDeclaration(p) && p.initializer === up) {
      const bsyms = declBindingSyms(p.name)
      return bsyms.every(s => !exportedSyms.has(s) && !readSyms.has(s))
    }
    if (ts.isBinaryExpression(p) && p.operatorToken.kind === SK.EqualsToken && p.right === up
        && ts.isExpressionStatement(unwrapUp(p).parent)) {
      const lhs = unwrap(p.left)
      if (lhs && ts.isIdentifier(lhs)) { const ls = symbolAt(lhs); return !!(ls && !exportedSyms.has(ls) && !readSyms.has(ls)) }
    }
    return false
  }
  const fnRefNodes = new Map()
  function isDiscardedHelperFn(fn) {
    const fnSym = ts.isFunctionDeclaration(fn) && fn.name ? symbolAt(fn.name)
      : (fn.parent && ts.isVariableDeclaration(fn.parent) && ts.isIdentifier(fn.parent.name) ? symbolAt(fn.parent.name) : null)
    if (!fnSym || exportedSyms.has(fnSym)) return false
    const refs = fnRefNodes.get(fnSym)
    if (!refs || refs.length === 0) return true
    return refs.every(r => {
      const ru = unwrapUp(r), rp = ru.parent
      return !!(rp && ts.isCallExpression(rp) && rp.expression === ru && isDiscardedCallSite(rp))
    })
  }
  function isImmediatelyUnrenderedJsx(n) {
    let cur = unwrapUp(ts.isJsxOpeningElement(n) ? n.parent : n)
    while (cur.parent) {
      const p = cur.parent
      if ((ts.isExpressionStatement(p) || ts.isVoidExpression(p) || ts.isTypeOfExpression(p)) && p.expression === cur) return true
      if (ts.isPrefixUnaryExpression(p) && p.operator === SK.ExclamationToken && p.operand === cur) return true
      if (isConsoleCall(p) && p.arguments.includes(cur)) return true
      if (ts.isIfStatement(p) && p.expression === cur) return true
      if (ts.isConditionalExpression(p) && p.condition === cur) return true
      if (ts.isJsxExpression(p) && p.parent && ts.isJsxAttribute(p.parent)) return true
      if (ts.isBinaryExpression(p)) {
        const op = p.operatorToken.kind
        if (op === SK.CommaToken) { if (p.left === cur) return true; cur = unwrapUp(p); continue }
        if (op === SK.AmpersandAmpersandToken && p.left === cur) return true
      }
      if (ts.isJsxFragment(p) || ts.isJsxElement(p) || ts.isJsxExpression(p) || isWrap(p)) { cur = unwrapUp(p); continue }
      break
    }
    return false
  }
  function isUnrenderedJsx(n) {
    let cur = unwrapUp(ts.isJsxOpeningElement(n) ? n.parent : n)
    while (cur.parent) {
      const p = cur.parent
      if ((ts.isExpressionStatement(p) || ts.isVoidExpression(p) || ts.isTypeOfExpression(p)) && p.expression === cur) return true
      if (ts.isPrefixUnaryExpression(p) && p.operator === SK.ExclamationToken && p.operand === cur) return true
      if (isConsoleCall(p) && p.arguments.includes(cur)) return true
      if (ts.isIfStatement(p) && p.expression === cur) return true
      if (ts.isConditionalExpression(p) && p.condition === cur) return true
      if (ts.isJsxExpression(p) && p.parent && ts.isJsxAttribute(p.parent)) return true
      if (ts.isBinaryExpression(p) && p.operatorToken.kind === SK.CommaToken) {
        if (p.left === cur) return true
        cur = unwrapUp(p); continue
      }
      if (ts.isBinaryExpression(p) && p.operatorToken.kind === SK.AmpersandAmpersandToken && p.left === cur) return true
      if (ts.isBinaryExpression(p) && p.operatorToken.kind === SK.EqualsToken && p.right === cur
          && ts.isExpressionStatement(unwrapUp(p).parent)) {
        const lhs = unwrap(p.left)
        if (lhs && ts.isIdentifier(lhs)) { const ls = symbolAt(lhs); return !!(ls && !exportedSyms.has(ls) && !readSyms.has(ls)) }
      }
      if (ts.isVariableDeclaration(p) && p.initializer === cur) {
        const bsyms = declBindingSyms(p.name)
        return bsyms.every(s => !exportedSyms.has(s) && !readSyms.has(s))
      }
      if (ts.isReturnStatement(p) && p.expression === cur) {
        const enc = enclosingFnsOf(p)[0]
        if (!enc) return false
        const up = unwrapUp(enc)
        if (up.parent && ts.isCallExpression(up.parent) && up.parent.arguments[0] === up
            && isReactHook(up.parent.expression, new Set(['useMemo']))) {
          cur = unwrapUp(up.parent); continue
        }
        return isDiscardedHelperFn(enc)
      }
      if (ts.isArrowFunction(p) && p.body === cur) {
        const up = unwrapUp(p)
        if (up.parent && ts.isCallExpression(up.parent) && up.parent.arguments[0] === up
            && isReactHook(up.parent.expression, new Set(['useMemo']))) {
          cur = unwrapUp(up.parent); continue
        }
        return isDiscardedHelperFn(p)
      }
      if (ts.isArrayLiteralExpression(p) || ts.isObjectLiteralExpression(p) || ts.isPropertyAssignment(p)
          || ts.isJsxFragment(p) || ts.isJsxElement(p) || ts.isJsxExpression(p)
          || (ts.isConditionalExpression(p) && (p.whenTrue === cur || p.whenFalse === cur))
          || (ts.isBinaryExpression(p) && (p.operatorToken.kind === SK.AmpersandAmpersandToken
              || p.operatorToken.kind === SK.BarBarToken || p.operatorToken.kind === SK.QuestionQuestionToken) && p.right === cur)
          || isWrap(p)) {
        cur = unwrapUp(p); continue
      }
      break
    }
    return false
  }
  function walkStmts(stmts, cb, skipSet) {
    for (const s of stmts) {
      if (ts.isFunctionDeclaration(s) && s.name) {
        const fs = symbolAt(s.name)
        if (deferredFn.get(fs) === s || redeclaredFns.has(fs)) continue
      }
      walkNode(s, cb, skipSet)
      if (isTerminator(s, isAmbient)) break
    }
  }
  function walkFn(fn, cb, skipSet) {
    if (skipSet?.has(fn)) { cb(fn); return }
    cb(fn)
    for (const p of fn.parameters) walkNode(p, cb, skipSet)
    if (!fn.body) return
    if (ts.isBlock(fn.body)) walkStmts(fn.body.statements, cb, skipSet)
    else walkNode(fn.body, cb, skipSet)
  }
  function walkVoidOperand(expr, cb, skipSet) {
    const e = unwrap(expr)
    if (!e) return
    if (ts.isBinaryExpression(e) && e.operatorToken.kind === SK.CommaToken) {
      walkNode(e.left, cb, skipSet); walkVoidOperand(e.right, cb, skipSet); return
    }
    if (ts.isIdentifier(e) || ts.isArrowFunction(e)) return
    walkNode(e, cb, skipSet)
  }
  function walkSwitch(sw, cb, skipSet) {
    const disc = staticPrim(sw.expression, isAmbient)
    if (!disc) {
      walkNode(sw.expression, cb, skipSet)
      for (const cl of sw.caseBlock.clauses) walkNode(cl, cb, skipSet)
      return
    }
    const clauses = sw.caseBlock.clauses
    let matchIdx = -1, defaultIdx = -1, allStaticBefore = true
    for (let i = 0; i < clauses.length; i++) {
      const cl = clauses[i]
      if (ts.isDefaultClause(cl)) { defaultIdx = i; continue }
      const cv = staticPrim(cl.expression, isAmbient)
      if (!cv) { allStaticBefore = false; break }
      if (cv.val === disc.val) { matchIdx = i; break }
    }
    if (!allStaticBefore) { for (const cl of clauses) walkNode(cl, cb, skipSet); return }
    const start = matchIdx >= 0 ? matchIdx : defaultIdx
    if (start < 0) return
    for (let i = start; i < clauses.length; i++) {
      walkStmts(clauses[i].statements, cb, skipSet)
      if (clauses[i].statements.some(s => isTerminator(s, isAmbient))) break
    }
  }
  function isDiscardedExpr(node) {
    let cur = unwrapUp(node)
    while (cur.parent) {
      const p = cur.parent
      if ((ts.isExpressionStatement(p) || ts.isVoidExpression(p) || ts.isTypeOfExpression(p)) && p.expression === cur) return true
      if (ts.isPrefixUnaryExpression(p) && p.operator === SK.ExclamationToken && p.operand === cur) return true
      if (isConsoleCall(p) && p.arguments.includes(cur)) return true
      if (ts.isCallExpression(p) && p.arguments[0] === cur && isReactHook(p.expression, new Set(['useCallback']))) {
        cur = unwrapUp(p); continue
      }
      if (ts.isArrayLiteralExpression(p)) {
        const au = unwrapUp(p)
        if (au.parent && ts.isPropertyAccessExpression(au.parent) && au.parent.expression === au && au.parent.name.text === 'length') return true
      }
      if (ts.isReturnStatement(p) && p.expression === cur) {
        const enc = enclosingFnsOf(p)[0]
        if (!enc) return false
        const up = unwrapUp(enc)
        if (up.parent && ts.isCallExpression(up.parent) && up.parent.expression === up) { cur = unwrapUp(up.parent); continue }
        return isDiscardedHelperFn(enc)
      }
      if (ts.isArrowFunction(p) && p.body === cur) {
        const up = unwrapUp(p)
        if (up.parent && ts.isCallExpression(up.parent) && up.parent.expression === up) { cur = unwrapUp(up.parent); continue }
        return isDiscardedHelperFn(p)
      }
      if (ts.isBinaryExpression(p)) {
        const op = p.operatorToken.kind
        if (op === SK.CommaToken) { if (p.left === cur) return true; cur = unwrapUp(p); continue }
        if ((op === SK.AmpersandAmpersandToken || op === SK.BarBarToken || op === SK.QuestionQuestionToken)
            && p.right === cur) { cur = unwrapUp(p); continue }
      }
      break
    }
    return false
  }
  function walkNode(n, cb, skipSet) {
    if (!n || isTypeOnly(n)) return
    if (skipSet?.has(n)) { cb(n); return }
    cb(n)
    if (ts.isBlock(n)) { walkStmts(n.statements, cb, skipSet); return }
    if (ts.isIfStatement(n)) {
      const c = staticBool(n.expression, isAmbient)
      if (c === true) { walkNode(n.thenStatement, cb, skipSet); return }
      if (c === false) { if (n.elseStatement) walkNode(n.elseStatement, cb, skipSet); return }
      if (isGuaranteedTruthyLiteral(n.expression)) {
        walkNode(n.expression, cb, skipSet); walkNode(n.thenStatement, cb, skipSet); return
      }
      walkNode(n.expression, cb, skipSet); walkNode(n.thenStatement, cb, skipSet)
      if (n.elseStatement) walkNode(n.elseStatement, cb, skipSet); return
    }
    if (ts.isForStatement(n)) {
      if (n.initializer) walkNode(n.initializer, cb, skipSet)
      if (n.condition && staticBool(n.condition, isAmbient) === false) return
      if (n.condition) walkNode(n.condition, cb, skipSet)
      if (n.incrementor) walkNode(n.incrementor, cb, skipSet)
      walkNode(n.statement, cb, skipSet); return
    }
    if (ts.isExpressionStatement(n)) {
      const e = unwrap(n.expression)
      if (e && ts.isArrowFunction(e)) return
    }
    if (ts.isForOfStatement(n)) {
      const e = unwrap(n.expression)
      if (e && ((ts.isArrayLiteralExpression(e) && e.elements.length === 0)
          || ((ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) && e.text === '')
          || (ts.isIdentifier(e) && cleanEmptyConsts.has(symbolAt(e))))) return
    }
    if (ts.isSwitchStatement(n)) { walkSwitch(n, cb, skipSet); return }
    if (ts.isConditionalExpression(n)) {
      const c = staticBool(n.condition, isAmbient)
      if (c === true) { walkNode(n.whenTrue, cb, skipSet); return }
      if (c === false) { walkNode(n.whenFalse, cb, skipSet); return }
      if (isGuaranteedTruthyLiteral(n.condition)) {
        walkNode(n.condition, cb, skipSet); walkNode(n.whenTrue, cb, skipSet); return
      }
      walkNode(n.condition, cb, skipSet); walkNode(n.whenTrue, cb, skipSet); walkNode(n.whenFalse, cb, skipSet); return
    }
    if (ts.isBinaryExpression(n)) {
      const op = n.operatorToken.kind
      if (op === SK.AmpersandAmpersandToken && staticBool(n.left, isAmbient) === false) return
      if (op === SK.BarBarToken && (staticBool(n.left, isAmbient) === true || isGuaranteedTruthyLiteral(n.left))) {
        walkNode(n.left, cb, skipSet); return
      }
      if (op === SK.QuestionQuestionToken) {
        if (isPureNonNullishLiteral(n.left)) { walkNode(n.left, cb, skipSet); return }
        const lp = staticPrim(n.left, isAmbient)
        if (lp && (lp.val === null || lp.val === undefined)) { walkNode(n.right, cb, skipSet); return }
      }
    }
    if (ts.isCaseClause(n) || ts.isDefaultClause(n)) {
      if (ts.isCaseClause(n)) walkNode(n.expression, cb, skipSet)
      walkStmts(n.statements, cb, skipSet); return
    }
    if (ts.isFunctionDeclaration(n)) {
      const fs = n.name ? symbolAt(n.name) : null
      if (!(fs && (deferredFn.get(fs) === n || redeclaredFns.has(fs)))) walkFn(n, cb, skipSet)
      return
    }
    if (ts.isVariableDeclaration(n)) {
      const s = ts.isIdentifier(n.name) ? symbolAt(n.name) : null
      if (n.initializer) {
        const init = unwrap(n.initializer), comp = unwrapCompFn(init)
        if (s && deferredFn.get(s) === comp) return
        walkNode(n.initializer, cb, skipSet)
      }
      if (!ts.isIdentifier(n.name)) walkNode(n.name, cb, skipSet); return
    }
    if (ts.isArrowFunction(n)) { if (!deferredNodes.has(n) && !isDiscardedExpr(n)) walkFn(n, cb, skipSet); return }
    if (ts.isVoidExpression(n)) { walkVoidOperand(n.expression, cb, skipSet); return }
    if (ts.isTypeOfExpression(n)) {
      const e = unwrap(n.expression)
      if (e && (ts.isIdentifier(e) || ts.isArrowFunction(e))) return
    }
    if (ts.isPrefixUnaryExpression(n) && n.operator === SK.ExclamationToken && ts.isArrowFunction(unwrap(n.operand))) return
    ts.forEachChild(n, ch => walkNode(ch, cb, skipSet))
  }
  function isValueRef(n) {
    if (!ts.isIdentifier(n) || isTypeOnly(n) || isVoidOrTypeofIdent(n)) return false
    const p = n.parent
    if (!p) return false
    if ((ts.isVariableDeclaration(p) || ts.isFunctionDeclaration(p) || ts.isParameter(p)
        || ts.isBindingElement(p) || ts.isImportClause(p) || ts.isImportSpecifier(p)) && p.name === n) return false
    if ((ts.isPropertyAccessExpression(p) || ts.isPropertyAssignment(p) || ts.isJsxAttribute(p)) && p.name === n) return false
    if (ts.isJsxClosingElement(p) && p.tagName === n) return false
    if ((ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p)) && p.tagName === n && /^[a-z]/.test(n.text)) return false
    return true
  }
  const isPureAssignLhsNode = n => {
    let cur = unwrapUp(n)
    while (cur.parent) {
      const p = cur.parent
      if (ts.isBinaryExpression(p) && p.operatorToken.kind === SK.EqualsToken && p.left === cur) return true
      if (ts.isArrayLiteralExpression(p) || ts.isObjectLiteralExpression(p) || ts.isPropertyAssignment(p)
          || ts.isShorthandPropertyAssignment(p) || ts.isSpreadElement(p) || ts.isSpreadAssignment(p)) {
        cur = unwrapUp(p); continue
      }
      if (ts.isBinaryExpression(p) && p.operatorToken.kind === SK.EqualsToken && p.left === cur) return true
      break
    }
    return false
  }
  const noteRef = n => {
    if (ts.isShorthandPropertyAssignment(n)) {
      const sv = checker.getShorthandAssignmentValueSymbol(n)
      if (isPureAssignLhsNode(n)) { activate(sv, false); return }
      if (sv) { const arr = fnRefNodes.get(sv) ?? []; arr.push(n); fnRefNodes.set(sv, arr) }
      activate(sv); return
    }
    if (!isValueRef(n)) return
    const p = n.parent, s = symbolAt(n)
    // Pure assignment LHS (`el = ...`, `({ f } = ...)`) is a write, not a read.
    if (isPureAssignLhsNode(n)) { activate(s, false); return }
    const up = unwrapUp(n)
    if (s) { const arr = fnRefNodes.get(s) ?? []; arr.push(n); fnRefNodes.set(s, arr) }
    // Do not activate JSX component tags on immediately-unrendered or container-deferred JSX.
    if ((ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p)) && p.tagName === n) {
      const el = ts.isJsxOpeningElement(p) ? p.parent : p
      if (isImmediatelyUnrenderedJsx(p) || deferredJsxNodes.has(el)) return
    }
    // Non-invoked function metadata reads (`fn.name`, `fn.length`, `fn.toString()`, `[fn].length`, `fn === fn`) do not invoke `fn`.
    if (up.parent && ts.isPropertyAccessExpression(up.parent) && up.parent.expression === up
        && FN_META_PROPS.has(up.parent.name.text) && deferredFn.has(s)) return
    if (up.parent && ts.isArrayLiteralExpression(up.parent) && deferredFn.has(s)) {
      const au = unwrapUp(up.parent)
      if (au.parent && ts.isPropertyAccessExpression(au.parent) && au.parent.expression === au && au.parent.name.text === 'length') return
    }
    if (up.parent && ts.isBinaryExpression(up.parent) && deferredFn.has(s)
        && (up.parent.operatorToken.kind === SK.EqualsEqualsEqualsToken || up.parent.operatorToken.kind === SK.ExclamationEqualsEqualsToken
            || up.parent.operatorToken.kind === SK.EqualsEqualsToken || up.parent.operatorToken.kind === SK.ExclamationEqualsToken)) return
    activate(s)
  }
  for (const stmt of source.statements) {
    if (ts.isExportDeclaration(stmt) && !stmt.moduleSpecifier && !stmt.isTypeOnly
        && stmt.exportClause && ts.isNamedExports(stmt.exportClause)) {
      for (const spec of stmt.exportClause.elements) if (!spec.isTypeOnly) {
        const es = checker.getExportSpecifierLocalTargetSymbol(spec) ?? symbolAt(spec.propertyName ?? spec.name)
        if (es) { exportedSyms.add(es); activate(es) }
      }
      continue
    }
    if (ts.isExportAssignment(stmt)) {
      const ue = unwrap(stmt.expression)
      if (ue && ts.isIdentifier(ue)) { const es = symbolAt(ue); if (es) exportedSyms.add(es) }
      reachableBodies.push({ kind: 'node', node: stmt.expression }); walkNode(stmt.expression, noteRef); continue
    }
    if (ts.isFunctionDeclaration(stmt) && stmt.name) {
      const fs = symbolAt(stmt.name)
      if (deferredFn.get(fs) === stmt || redeclaredFns.has(fs)) continue
    }
    reachableBodies.push({ kind: 'node', node: stmt }); walkNode(stmt, noteRef)
    if (isTerminator(stmt, isAmbient)) break
  }
  while (worklist.length > 0) {
    const item = worklist.pop(); reachableBodies.push(item)
    walkFn(item.node, noteRef)
  }
  const visitReachable = (cb, skipSet) => {
    for (const item of reachableBodies) {
      if (item.kind === 'node') walkNode(item.node, cb, skipSet)
      else walkFn(item.node, cb, skipSet)
    }
  }

  // 3. Mutation, reassignment, shadowing, bracket-load, document-ref, and object-escape scan
  const reassigned = new Set(), mutated = new Set(), escapedObj = new Set()
  const bracketLoaded = new Set(), returnsBracketLoaded = new Set(), bracketContainers = new Set(), docRefs = new Set()
  const isImportSym = s => !!(s?.declarations?.some(d => ts.isImportClause(d) || ts.isImportSpecifier(d)))
  const isDocExpr = expr => {
    const n = unwrap(expr)
    if (!n || isTypeOnly(n)) return false
    if (ts.isIdentifier(n)) return (n.text === 'document' && isAmbient(n)) || docRefs.has(symbolAt(n))
    if (ts.isPropertyAccessExpression(n) && n.name.text === 'ownerDocument') return true
    if (ts.isBinaryExpression(n)) {
      const op = n.operatorToken.kind
      if (op === SK.QuestionQuestionToken || op === SK.BarBarToken || op === SK.AmpersandAmpersandToken) {
        return isDocExpr(n.left) || isDocExpr(n.right)
      }
      if (op === SK.CommaToken) return isDocExpr(n.right)
    }
    if (ts.isConditionalExpression(n)) return isDocExpr(n.whenTrue) || isDocExpr(n.whenFalse)
    if (ts.isArrayLiteralExpression(n)) return n.elements.some(el => isDocExpr(ts.isSpreadElement(el) ? el.expression : el))
    if (ts.isObjectLiteralExpression(n)) return n.properties.some(p => ts.isPropertyAssignment(p) ? isDocExpr(p.initializer) : (ts.isShorthandPropertyAssignment(p) ? docRefs.has(checker.getShorthandAssignmentValueSymbol(p)) : false))
    return false
  }
  const isSafePrimObjLit = objLit => objLit.properties.every(p =>
    ts.isPropertyAssignment(p) && !!staticPrim(p.initializer, isAmbient))
  const arrayHasCallable = arr => arr.elements.some(el => {
    const u = unwrap(ts.isSpreadElement(el) ? el.expression : el)
    if (!u) return false
    if (ts.isArrowFunction(u) || isBracketCallableExpr(u)) return true
    if (ts.isArrayLiteralExpression(u)) return arrayHasCallable(u)
    if (ts.isIdentifier(u)) {
      if (isAmbient(u)) return true
      const us = symbolAt(u)
      return !!(symInfo.get(us)?.kind === 'function' || deferredFn.has(us))
    }
    return false
  })
  const isSafeDataBracket = e => {
    const base = unwrap(e.expression), idx = unwrap(e.argumentExpression)
    if (!base) return false
    if (ts.isArrowFunction(base) || isDocExpr(base) || isBracketCallableExpr(base)) return false
    if (ts.isArrayLiteralExpression(base) && arrayHasCallable(base)) return false
    if (ts.isIdentifier(base)) {
      if (isAmbient(base)) return false
      const bs = symbolAt(base), bi = symInfo.get(bs)
      if (bracketLoaded.has(bs) || bracketContainers.has(bs)) return false
      if (bi?.kind === 'function' || deferredFn.has(bs)) return false
      if (bi && ts.isVariableDeclaration(bi.decl) && ts.isIdentifier(bi.decl.name) && bi.decl.initializer) {
        const bInit = unwrap(bi.decl.initializer)
        if (bInit && ts.isArrayLiteralExpression(bInit) && arrayHasCallable(bInit)) return false
      }
      if (bi?.objLit && !bi.redeclared && !reassigned.has(bs) && !mutated.has(bs) && !exportedSyms.has(bs)
          && isSafePrimObjLit(bi.objLit)) return true
    }
    return !!(idx && ts.isNumericLiteral(idx))
  }
  const isBracketCallableExpr = expr => {
    const n = unwrap(expr)
    if (!n || isTypeOnly(n)) return false
    if (ts.isElementAccessExpression(n)) return !isSafeDataBracket(n)
    if (ts.isIdentifier(n)) return bracketLoaded.has(symbolAt(n))
    if (ts.isCallExpression(n)) {
      const c = unwrap(n.expression)
      if (ts.isIdentifier(c) && returnsBracketLoaded.has(symbolAt(c))) return true
      if (ts.isArrowFunction(c) && returnsBracketLoaded.has(c)) return true
      return isBracketCallableExpr(c)
    }
    if (ts.isPropertyAccessExpression(n)) {
      const b = unwrap(n.expression), br = rootIdent(b)
      if (br && bracketContainers.has(symbolAt(br))) return true
      if (ts.isObjectLiteralExpression(b)) return isBracketCallableExpr(b)
      return FORBIDDEN_PROPS.has(n.name.text)
    }
    if (ts.isObjectLiteralExpression(n)) {
      return n.properties.some(p => ts.isPropertyAssignment(p) ? isBracketCallableExpr(p.initializer)
        : (ts.isShorthandPropertyAssignment(p) ? bracketLoaded.has(checker.getShorthandAssignmentValueSymbol(p))
            : (ts.isSpreadAssignment(p) ? isBracketCallableExpr(p.expression) : false)))
    }
    if (ts.isBinaryExpression(n)) {
      const op = n.operatorToken.kind
      if (op === SK.CommaToken) return isBracketCallableExpr(n.right)
      if (op === SK.AmpersandAmpersandToken || op === SK.BarBarToken || op === SK.QuestionQuestionToken) {
        return isBracketCallableExpr(n.left) || isBracketCallableExpr(n.right)
      }
    }
    if (ts.isConditionalExpression(n)) return isBracketCallableExpr(n.whenTrue) || isBracketCallableExpr(n.whenFalse)
    if (ts.isArrayLiteralExpression(n)) return n.elements.some(el => isBracketCallableExpr(ts.isSpreadElement(el) ? el.expression : el))
    return false
  }
  const exprHasBracketOrLoaded = expr => isBracketCallableExpr(expr)
  const isSessionImport = (s, name) => {
    if (!s || s.declarations?.length !== 1) return false
    const d = s.declarations[0]
    if (!ts.isImportSpecifier(d) || d.isTypeOnly) return false
    const clause = d.parent?.parent, mod = clause?.parent?.moduleSpecifier?.text
    return !!(clause && !clause.isTypeOnly && (d.propertyName ?? d.name).text === name
      && typeof mod === 'string' && /^\.\.?\/(?:.*\/)?session$/.test(mod))
  }
  const stateSetterOf = new Map(), setterStateOf = new Map()
  const isConsoleReadImport = s => isSessionImport(s, 'useConsoleRead')
  const isConsoleReadDef = s => !!(s && s.declarations?.length === 1
    && ts.isFunctionDeclaration(s.declarations[0]) && isExported(s.declarations[0]) && s.declarations[0].name?.text === 'useConsoleRead')
  function isSafeObjUse(id) {
    const c = unwrapUp(id), p = c.parent
    if (!p) return false
    if (ts.isJsxSpreadAttribute(p) && p.expression === c) return true
    if ((ts.isPropertyAccessExpression(p) || ts.isElementAccessExpression(p)) && p.expression === c) {
      const pu = unwrapUp(p), gp = pu.parent
      return !gp || !((ts.isCallExpression(gp) && gp.expression === pu)
        || ((ts.isPrefixUnaryExpression(gp) || ts.isPostfixUnaryExpression(gp))
            && (gp.operator === SK.PlusPlusToken || gp.operator === SK.MinusMinusToken))
        || (ts.isBinaryExpression(gp) && isAssignOp(gp.operatorToken.kind) && gp.left === pu))
    }
    return false
  }
  for (const [s, info] of symInfo) {
    if (info.objLit?.properties.some(p => !ts.isPropertyAssignment(p) && !ts.isShorthandPropertyAssignment(p))) escapedObj.add(s)
  }
  visitReachable(n => {
    if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
      collectWrites(n.left, checker, reassigned, mutated)
    } else if ((ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n))
        && (n.operator === SK.PlusPlusToken || n.operator === SK.MinusMinusToken)) {
      collectWrites(n.operand, checker, reassigned, mutated)
    } else if (ts.isForOfStatement(n) && !ts.isVariableDeclarationList(n.initializer)) {
      collectWrites(n.initializer, checker, reassigned, mutated)
    } else if (ts.isVariableDeclaration(n) && n.initializer) {
      const init = unwrap(n.initializer)
      if (ts.isArrayBindingPattern(n.name) && n.name.elements.length >= 2
          && init && ts.isCallExpression(init) && !init.questionDotToken) {
        const ic = unwrap(init.expression)
        const isStateHook = isReactHook(ic, new Set(['useState']))
          || !!(ic && ts.isIdentifier(ic) && !isAmbient(ic) && isSessionImport(symbolAt(ic), 'useDraft'))
        if (isStateHook) {
          const e0 = n.name.elements[0], e1 = n.name.elements[1]
          if (ts.isBindingElement(e0) && ts.isIdentifier(e0.name)
              && ts.isBindingElement(e1) && ts.isIdentifier(e1.name)) {
            const stSym = symbolAt(e0.name), setSym = symbolAt(e1.name)
            if (stSym && setSym) { stateSetterOf.set(stSym, setSym); setterStateOf.set(setSym, stSym) }
          }
        }
      }
      if (init && ts.isObjectLiteralExpression(init) && isBracketCallableExpr(init)) {
        for (const bs of declBindingSyms(n.name)) bracketContainers.add(bs)
      } else if (exprHasBracketOrLoaded(n.initializer)) {
        for (const bs of declBindingSyms(n.name)) bracketLoaded.add(bs)
      }
      if (isDocExpr(n.initializer)) for (const bs of declBindingSyms(n.name)) docRefs.add(bs)
    } else if (ts.isShorthandPropertyAssignment(n)) {
      const s = checker.getShorthandAssignmentValueSymbol(n); if (s && symInfo.get(s)?.objLit) escapedObj.add(s)
    } else if (isValueRef(n)) {
      const s = symbolAt(n)
      if (n.text === 'fetch' && !isAmbient(n)) addViolation('shadowed-fetch')
      if (n.text === 'useConsoleRead' && !isAmbient(n) && !isConsoleReadImport(s) && !isConsoleReadDef(s)) addViolation('shadowed-useConsoleRead')
      if (s && (symInfo.get(s)?.objLit || s.declarations?.some(d => ts.isParameter(d))) && !isSafeObjUse(n)) escapedObj.add(s)
    }
  })
  for (const s of reassigned) if (isImportSym(s)) addViolation('mutated-import')
  for (const s of mutated) if (isImportSym(s)) addViolation('mutated-import')

  const isCleanSym = s => { const i = symInfo.get(s); return !!(i && !i.redeclared && !reassigned.has(s)) }
  const isCleanObj = s => isCleanSym(s) && !exportedSyms.has(s) && !!symInfo.get(s)?.objLit && !mutated.has(s) && !escapedObj.has(s)
  const isGlobalFetch = expr => { const n = unwrap(expr); return !!(n && ts.isIdentifier(n) && n.text === 'fetch' && isAmbient(n)) }
  const isConsoleReadCallee = expr => {
    const n = unwrap(expr)
    if (!n || !ts.isIdentifier(n)) return false
    const s = symbolAt(n)
    return !isAmbient(n) && (isConsoleReadImport(s) || isConsoleReadDef(s))
  }
  function readObjProp(objLit, key) {
    let found = null
    for (const p of objLit.properties) {
      if (ts.isSpreadAssignment(p)) {
        const sp = unwrap(p.expression)
        if (ts.isIdentifier(sp) && isCleanObj(symbolAt(sp))) {
          const inner = readObjProp(symInfo.get(symbolAt(sp)).objLit, key)
          if (inner.tainted) return { expr: null, tainted: true }
          if (inner.expr) found = inner.expr
          continue
        }
        return { expr: null, tainted: true }
      }
      if (propKey(p.name) !== key) continue
      if (ts.isPropertyAssignment(p)) found = p.initializer
      else if (ts.isShorthandPropertyAssignment(p)) found = p
      else return { expr: null, tainted: true }
    }
    return { expr: found, tainted: false }
  }
  function isSafeDefaultPathValue(expr, visiting) {
    const r = resolveStrings(expr, visiting)
    return !r.unverifiable && r.values.length > 0 && r.values.every(v => v.length > 0 && !/[/?#]/.test(v))
  }
  function isSafeStateInit(expr, visiting) {
    const n = unwrap(expr)
    if (!n) return true
    if (n.kind === SK.NullKeyword || n.kind === SK.TrueKeyword || n.kind === SK.FalseKeyword
        || ts.isNumericLiteral(n) || (ts.isIdentifier(n) && n.text === 'undefined' && isAmbient(n))) return true
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return !/[/?#]/.test(n.text)
    if (ts.isObjectLiteralExpression(n)) {
      return n.properties.every(p => ts.isPropertyAssignment(p) && isSafeStateInit(p.initializer, visiting))
    }
    if (ts.isArrayLiteralExpression(n)) return n.elements.every(el => !ts.isSpreadElement(el) && isSafeStateInit(el, visiting))
    return isCleanPathBase(n, visiting)
  }
  function isSafePathHookCall(call, visiting) {
    if (!ts.isCallExpression(call) || call.questionDotToken) return false
    if (isReactHook(call.expression, new Set(['useState']))) {
      return call.arguments.length === 0 || isSafeStateInit(call.arguments[0], visiting)
    }
    const c = unwrap(call.expression)
    if (c && ts.isIdentifier(c) && !isAmbient(c) && isSessionImport(symbolAt(c), 'useDraft')) {
      return call.arguments.length <= 1 || isSafeStateInit(call.arguments[1], visiting)
    }
    if (isReactHook(call.expression, new Set(['useMemo'])) && call.arguments.length >= 1) {
      const cb = unwrap(call.arguments[0])
      if (!cb || !ts.isArrowFunction(cb)) return false
      if (!ts.isBlock(cb.body)) return isCleanPathBase(cb.body, visiting)
      let ok = true, sawRet = false
      ;(function scanR(b) {
        if (!ok || !b || isTypeOnly(b) || ts.isFunctionLike(b)) return
        if (ts.isReturnStatement(b)) {
          sawRet = true
          if (!b.expression || !isCleanPathBase(b.expression, visiting)) ok = false
          return
        }
        ts.forEachChild(b, scanR)
      })(cb.body)
      return ok && sawRet
    }
    return false
  }
  function isCleanPropOn(expr, propName, visiting) {
    const n = unwrap(expr)
    if (!n) return false
    if (n.kind === SK.NullKeyword || (ts.isIdentifier(n) && n.text === 'undefined' && isAmbient(n))) return true
    if (ts.isObjectLiteralExpression(n)) {
      const { expr: pe, tainted } = readObjProp(n, propName)
      return !tainted && !!pe && isCleanPathBase(pe, visiting)
    }
    if (ts.isConditionalExpression(n)) {
      return isCleanPropOn(n.whenTrue, propName, visiting) && isCleanPropOn(n.whenFalse, propName, visiting)
    }
    if (ts.isIdentifier(n) && !isAmbient(n)) {
      const s = symbolAt(n)
      if (!s || visiting.has(s) || (s.declarations?.length ?? 0) !== 1
          || reassigned.has(s) || mutated.has(s) || symInfo.get(s)?.redeclared) return false
      const d = s.declarations[0]
      if (ts.isVariableDeclaration(d) && ts.isIdentifier(d.name) && d.initializer) {
        const init = unwrap(d.initializer)
        if (ts.isObjectLiteralExpression(init)) {
          if (escapedObj.has(s) || exportedSyms.has(s)) return false
          const next = new Set(visiting); next.add(s)
          return isCleanPropOn(init, propName, next)
        }
        if (ts.isConditionalExpression(init)) {
          const next = new Set(visiting); next.add(s)
          return isCleanPropOn(init, propName, next)
        }
      }
    }
    return isCleanPathBase(n, visiting)
  }
  function isCleanPathBase(expr, visiting = new Set()) {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n)) {
      if (isAmbient(n)) return false
      const s = symbolAt(n)
      if (!s || visiting.has(s) || (s.declarations?.length ?? 0) !== 1
          || reassigned.has(s) || mutated.has(s) || symInfo.get(s)?.redeclared) return false
      const d = s.declarations[0]
      const next = new Set(visiting); next.add(s)
      if (ts.isParameter(d)) return !d.initializer || isSafeDefaultPathValue(d.initializer, next)
      if (ts.isBindingElement(d)) {
        if (d.initializer && !isSafeDefaultPathValue(d.initializer, next)) return false
        for (let p = d.parent; p; p = p.parent) {
          if (ts.isParameter(p)) {
            if (p.initializer) {
              const pi = unwrap(p.initializer)
              if (!(pi && ts.isObjectLiteralExpression(pi) && pi.properties.length === 0)) return false
            }
            return true
          }
          if (ts.isVariableDeclaration(p)) {
            const init = p.initializer ? unwrap(p.initializer) : null
            if (!init) return false
            if (ts.isCallExpression(init)) return isSafePathHookCall(init, next)
            if (ts.isIdentifier(init) || ts.isPropertyAccessExpression(init)) return isCleanPathBase(init, next)
            return false
          }
          if (ts.isFunctionLike(p)) break
        }
        return false
      }
      if (ts.isVariableDeclaration(d) && ts.isIdentifier(d.name) && d.initializer) {
        const init = unwrap(d.initializer)
        if (ts.isBinaryExpression(init) || ts.isTemplateExpression(init)
            || ts.isObjectLiteralExpression(init) || ts.isArrayLiteralExpression(init)) return false
        if (ts.isConditionalExpression(init)) return isCleanPathBase(init.whenTrue, next) && isCleanPathBase(init.whenFalse, next)
        if (ts.isIdentifier(init) || ts.isPropertyAccessExpression(init)) return isCleanPathBase(init, next)
        if (ts.isCallExpression(init)) return isSafePathHookCall(init, next)
        return false
      }
      return false
    }
    if (ts.isPropertyAccessExpression(n)) return isCleanPropOn(n.expression, n.name.text, visiting)
    return false
  }
  function isSafePathParamSpan(expr, sr) {
    if (sr.unverifiable === 'reassigned-binding' || sr.unverifiable === 'cyclic-binding'
        || sr.unverifiable === 'url-explosion' || sr.unverifiable === 'unresolved-identifier') return false
    const n = unwrap(expr)
    if (!n) return false
    if (isCleanPathBase(n)) return true
    if (ts.isCallExpression(n) && !n.questionDotToken) {
      const c = unwrap(n.expression)
      if (ts.isPropertyAccessExpression(c) && c.name.text === 'trim' && n.arguments.length === 0) return isCleanPathBase(c.expression)
      if (ts.isIdentifier(c) && c.text === 'encodeURIComponent' && isAmbient(c) && n.arguments.length === 1) return isCleanPathBase(n.arguments[0])
    }
    return false
  }
  function resolveSymStrings(s, visiting) {
    if (!s || !s.declarations?.length) return { values: [], unverifiable: 'unresolved-identifier' }
    if (visiting.has(s)) return { values: [], unverifiable: 'cyclic-binding' }
    const info = symInfo.get(s)
    if (!info) return { values: [], unverifiable: 'dynamic-identifier' }
    if (info.redeclared || reassigned.has(s) || mutated.has(s)) return { values: [], unverifiable: 'reassigned-binding' }
    if (ts.isVariableDeclaration(info.decl) && ts.isIdentifier(info.decl.name) && info.decl.initializer) {
      const next = new Set(visiting); next.add(s); return resolveStrings(info.decl.initializer, next)
    }
    return { values: [], unverifiable: 'dynamic-identifier' }
  }
  function resolveStrings(expr, visiting = new Set()) {
    const n = unwrap(expr)
    if (!n) return { values: [], unverifiable: 'missing-expression' }
    if (ts.isShorthandPropertyAssignment(n)) return resolveSymStrings(checker.getShorthandAssignmentValueSymbol(n), visiting)
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return { values: [n.text], unverifiable: null }
    if (ts.isTemplateExpression(n)) {
      let acc = [n.head.text]
      for (let i = 0; i < n.templateSpans.length; i++) {
        const sp = n.templateSpans[i], sr = resolveStrings(sp.expression, visiting)
        if (i === 0 && n.head.text === '') {
          if (sr.unverifiable || !sr.values.length) return { values: [], unverifiable: 'dynamic-url-prefix' }
          acc = sr.values.map(v => v + sp.literal.text)
        } else if (!sr.unverifiable && sr.values.length > 0) {
          if (acc.length * sr.values.length > 16) return { values: [], unverifiable: 'url-explosion' }
          acc = acc.flatMap(p => sr.values.map(v => p + v + sp.literal.text))
        } else if (isSafePathParamSpan(sp.expression, sr)) {
          acc = acc.map(p => p + '{}' + sp.literal.text)
        } else {
          return { values: [], unverifiable: sr.unverifiable || 'dynamic-path-segment' }
        }
      }
      return { values: acc, unverifiable: null }
    }
    if (ts.isBinaryExpression(n) && n.operatorToken.kind === SK.PlusToken) {
      const l = resolveStrings(n.left, visiting), r = resolveStrings(n.right, visiting)
      if (l.unverifiable || r.unverifiable) return { values: [], unverifiable: l.unverifiable || r.unverifiable }
      if (l.values.length * r.values.length > 16) return { values: [], unverifiable: 'url-explosion' }
      return { values: l.values.flatMap(a => r.values.map(b => a + b)), unverifiable: null }
    }
    if (ts.isConditionalExpression(n)) {
      const c = staticBool(n.condition, isAmbient)
      if (c === true) return resolveStrings(n.whenTrue, visiting)
      if (c === false) return resolveStrings(n.whenFalse, visiting)
      const a = resolveStrings(n.whenTrue, visiting), b = resolveStrings(n.whenFalse, visiting)
      if (a.unverifiable || b.unverifiable) return { values: [], unverifiable: a.unverifiable || b.unverifiable }
      return { values: [...a.values, ...b.values], unverifiable: null }
    }
    if (ts.isIdentifier(n)) return resolveSymStrings(symbolAt(n), visiting)
    if (ts.isPropertyAccessExpression(n) && ts.isIdentifier(unwrap(n.expression))) {
      const s = symbolAt(unwrap(n.expression))
      if (!isCleanObj(s)) return { values: [], unverifiable: 'mutated-or-dynamic-object' }
      const { expr: pe, tainted } = readObjProp(symInfo.get(s).objLit, n.name.text)
      if (tainted) return { values: [], unverifiable: 'mutated-or-dynamic-object' }
      return pe ? resolveStrings(pe, visiting) : { values: [], unverifiable: 'missing-object-prop' }
    }
    return { values: [], unverifiable: 'dynamic-expression' }
  }
  function resolveMethods(opts) {
    if (!opts) return { methods: ['GET'], unverifiable: null }
    const n = unwrap(opts)
    if (!n || n.kind === SK.NullKeyword
        || (ts.isIdentifier(n) && n.text === 'undefined' && isAmbient(n))) return { methods: ['GET'], unverifiable: null }
    if (ts.isConditionalExpression(n)) {
      const c = staticBool(n.condition, isAmbient)
      if (c === true) return resolveMethods(n.whenTrue)
      if (c === false) return resolveMethods(n.whenFalse)
      const a = resolveMethods(n.whenTrue), b = resolveMethods(n.whenFalse)
      if (a.unverifiable || b.unverifiable) return { methods: [], unverifiable: a.unverifiable || b.unverifiable }
      return { methods: [...new Set([...a.methods, ...b.methods])], unverifiable: null }
    }
    const objLit = ts.isObjectLiteralExpression(n) ? n
      : (ts.isIdentifier(n) && isCleanObj(symbolAt(n)) ? symInfo.get(symbolAt(n)).objLit : null)
    if (!objLit) return { methods: [], unverifiable: 'dynamic-fetch-options' }
    const { expr: mExpr, tainted } = readObjProp(objLit, 'method')
    if (tainted) return { methods: [], unverifiable: 'dynamic-fetch-options' }
    if (!mExpr) return { methods: ['GET'], unverifiable: null }
    const um = unwrap(mExpr)
    if (ts.isIdentifier(um) && um.text === 'undefined' && isAmbient(um)) return { methods: ['GET'], unverifiable: null }
    const res = resolveStrings(mExpr)
    if (res.unverifiable || !res.values.length) return { methods: [], unverifiable: 'dynamic-method' }
    const methods = []
    for (const v of res.values) {
      const u = v.toUpperCase()
      if (!/^[A-Z]+$/.test(u)) return { methods: [], unverifiable: 'invalid-method' }
      if (!methods.includes(u)) methods.push(u)
    }
    return { methods, unverifiable: null }
  }
  function readJsxProp(attrs, propName) {
    let expr = null, tainted = false
    for (const a of attrs.properties) {
      if (ts.isJsxSpreadAttribute(a)) {
        const sp = unwrap(a.expression)
        if (ts.isIdentifier(sp) && isCleanObj(symbolAt(sp))) {
          const r = readObjProp(symInfo.get(symbolAt(sp)).objLit, propName)
          if (r.tainted) { tainted = true; expr = null }
          else if (r.expr) { expr = r.expr; tainted = false }
        } else { tainted = true; expr = null }
      } else if (ts.isJsxAttribute(a) && a.name.text === propName) {
        if (!a.initializer) { tainted = true; expr = null }
        else {
          tainted = false
          expr = ts.isStringLiteral(a.initializer) ? a.initializer
            : (ts.isJsxExpression(a.initializer) ? a.initializer.expression : null)
        }
      }
    }
    return { expr, tainted }
  }

  // 4. Fixed-point summary for aliases, tainted callables, fetchesAny, helpers, and components
  const fetchAliases = new Set(), readHooks = new Set(), taintedCallables = new Set(), fetchesAny = new Set()
  const helperInfo = new Map(), compHelperProps = new Map(), skippedTaintedFns = new Set()
  const paramBindingCache = new WeakMap()

  const symOfFn = fn => {
    if (ts.isFunctionDeclaration(fn) && fn.name) return symbolAt(fn.name)
    let c = fn
    while (c.parent && (ts.isParenthesizedExpression(c.parent) || ts.isCallExpression(c.parent))) {
      if (ts.isCallExpression(c.parent) && unwrapCompFn(c.parent) !== fn) break
      c = c.parent
    }
    return c.parent && ts.isVariableDeclaration(c.parent) && ts.isIdentifier(c.parent.name) ? symbolAt(c.parent.name) : null
  }
  const isConsoleReadCallbackFn = fn => {
    const up = unwrapUp(fn)
    if (!up.parent || !ts.isCallExpression(up.parent) || up.parent.arguments[0] !== up) return false
    if (!isReactHook(up.parent.expression, new Set(['useCallback']))) return false
    const callUp = unwrapUp(up.parent)
    if (!callUp.parent || !ts.isReturnStatement(callUp.parent) || callUp.parent.expression !== callUp) return false
    const enc = enclosingFnsOf(up.parent)
    return !!(enc.length > 0 && ts.isFunctionDeclaration(enc[0]) && isExported(enc[0]) && enc[0].name?.text === 'useConsoleRead')
  }
  const isIifeFn = fn => {
    const up = unwrapUp(fn)
    return !!(up.parent && ts.isCallExpression(up.parent) && up.parent.expression === up)
  }
  const isParameterizableFn = fn => {
    if (isConsoleReadCallbackFn(fn) || isIifeFn(fn)) return true
    const s = symOfFn(fn)
    if (!s || exportedSyms.has(s) || !isCleanSym(s)) return false
    return !(ts.isFunctionDeclaration(fn) && isExported(fn))
  }
  function paramBindingOf(fn) {
    if (paramBindingCache.has(fn)) return paramBindingCache.get(fn)
    const positional = new Map(), props = new Map()
    let propsObjSym = null
    fn.parameters.forEach((p, idx) => {
      if (p.dotDotDotToken) return
      if (ts.isIdentifier(p.name)) {
        const s = symbolAt(p.name)
        if (s && (s.declarations?.length ?? 0) === 1 && !reassigned.has(s) && !mutated.has(s)) {
          positional.set(s, { index: idx, defaultExpr: p.initializer ?? null })
          if (idx === 0 && !escapedObj.has(s)) propsObjSym = s
        }
      } else if (idx === 0 && ts.isObjectBindingPattern(p.name) && !p.initializer) {
        for (const el of p.name.elements) {
          if (el.dotDotDotToken || !ts.isIdentifier(el.name)) continue
          const pn = propKey(el.propertyName ?? el.name), s = symbolAt(el.name)
          if (pn && s && (s.declarations?.length ?? 0) === 1 && !reassigned.has(s) && !mutated.has(s)) {
            props.set(s, { propName: pn, defaultExpr: el.initializer ?? null })
          }
        }
      }
    })
    const res = { positional, props, propsObjSym }
    paramBindingCache.set(fn, res); return res
  }
  function compAcceptsHelperProp(targetFn, attrName) {
    if (!targetFn || !targetFn.parameters.length) return false
    const p0 = targetFn.parameters[0]
    if (p0.dotDotDotToken || !ts.isObjectBindingPattern(p0.name) || p0.initializer) return false
    if (p0.name.elements.some(el => el.dotDotDotToken)) return false
    for (const el of p0.name.elements) {
      if (!ts.isIdentifier(el.name) || el.initializer) continue
      if (propKey(el.propertyName ?? el.name) !== attrName) continue
      const s = symbolAt(el.name)
      return !!(s && (s.declarations?.length ?? 0) === 1 && !reassigned.has(s) && !mutated.has(s))
    }
    return false
  }
  function matchEnclosingParam(expr, node) {
    const n = unwrap(expr)
    if (!n) return null
    const idSym = ts.isShorthandPropertyAssignment(n) ? checker.getShorthandAssignmentValueSymbol(n)
      : (ts.isIdentifier(n) ? symbolAt(n) : null)
    for (const fn of enclosingFnsOf(node)) {
      if (!isParameterizableFn(fn) || skippedTaintedFns.has(fn)) continue
      const fnSym = symOfFn(fn), b = paramBindingOf(fn)
      if (idSym) {
        if (b.positional.has(idSym)) return { fn, fnSym, kind: 'param', ...b.positional.get(idSym) }
        if (b.props.has(idSym)) return { fn, fnSym, kind: 'prop', ...b.props.get(idSym) }
      } else if (ts.isPropertyAccessExpression(n) && b.propsObjSym) {
        const base = unwrap(n.expression)
        if (ts.isIdentifier(base) && symbolAt(base) === b.propsObjSym) {
          return { fn, fnSym, kind: 'prop', propName: n.name.text, defaultExpr: null }
        }
      }
    }
    return null
  }
  function isPropagatedParam(match, methods) {
    if (!match) return false
    if (isConsoleReadCallbackFn(match.fn)) {
      return match.kind === 'param' && match.index === 0 && !match.defaultExpr
        && methods.length === 1 && methods[0] === 'GET'
    }
    const hi = helperInfo.get(match.fnSym ?? match.fn)
    if (!hi) return false
    if (match.kind === 'param') {
      const e = hi.urlParams.find(x => x.index === match.index)
      return !!(e && methods.every(m => e.methods.includes(m)))
    }
    const e = hi.propFetches.find(x => x.propName === match.propName)
    return !!(e && methods.every(m => e.methods.includes(m)))
  }
  function findHelperProp(calleeExpr, node) {
    const c = unwrap(calleeExpr)
    if (!c || !ts.isIdentifier(c)) return null
    const s = symbolAt(c)
    if (!s) return null
    for (const fn of enclosingFnsOf(node)) {
      const m = compHelperProps.get(fn)
      if (!m) continue
      const bp = paramBindingOf(fn).props.get(s)
      if (bp) return m.get(bp.propName) ?? null
    }
    return null
  }
  function resolveCompFn(sym) {
    if (!sym) return null
    if (deferredFn.has(sym)) return deferredFn.get(sym)
    const info = symInfo.get(sym)
    if (!info || !isCleanSym(sym)) return null
    if (ts.isFunctionDeclaration(info.decl)) return info.decl
    if (ts.isVariableDeclaration(info.decl) && ts.isIdentifier(info.decl.name) && info.decl.initializer) {
      const c = unwrapCompFn(info.decl.initializer)
      if (ts.isArrowFunction(c)) return c
    }
    return null
  }
  function astHasFetch(root) {
    let found = false
    ;(function scan(n) {
      if (found || !n || isTypeOnly(n)) return
      if (ts.isCallExpression(n)) {
        const c = unwrap(n.expression), s = ts.isIdentifier(c) ? symbolAt(c) : null
        if (isGlobalFetch(c) || isConsoleReadCallee(c)
            || (s && (fetchAliases.has(s) || readHooks.has(s) || helperInfo.has(s) || taintedCallables.has(s) || fetchesAny.has(s)))) {
          found = true; return
        }
      }
      if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) {
        const s = symbolAt(n.tagName)
        if (n.tagName.text === 'a' || (s && (helperInfo.get(s)?.propFetches?.length || fetchesAny.has(s) || taintedCallables.has(s)))) {
          found = true; return
        }
      }
      if (ts.isShorthandPropertyAssignment(n)) {
        const sv = checker.getShorthandAssignmentValueSymbol(n)
        if (sv && (fetchAliases.has(sv) || readHooks.has(sv) || helperInfo.has(sv) || taintedCallables.has(sv) || fetchesAny.has(sv))) {
          found = true; return
        }
      }
      if (isValueRef(n)) {
        const s = symbolAt(n)
        if (s && (fetchAliases.has(s) || readHooks.has(s) || helperInfo.has(s) || taintedCallables.has(s) || fetchesAny.has(s))) {
          found = true; return
        }
      }
      ts.forEachChild(n, scan)
    })(root)
    return found
  }
  function mentionsCallable(expr) {
    const n = unwrap(expr)
    if (!n) return false
    if (isGlobalFetch(n) || isConsoleReadCallee(n) || (ts.isCallExpression(n) && isConsoleReadCallee(n.expression))) return true
    if (ts.isIdentifier(n)) {
      const s = symbolAt(n)
      return !!(s && (fetchAliases.has(s) || readHooks.has(s) || helperInfo.has(s) || taintedCallables.has(s) || fetchesAny.has(s)))
    }
    return ts.isArrowFunction(n) && astHasFetch(n)
  }
  function mergeList(list, keyFn, item) {
    const k = keyFn(item), prev = list.find(e => keyFn(e) === k)
    if (!prev) { list.push({ ...item, methods: [...item.methods] }); return true }
    let ch = false
    for (const m of item.methods) if (!prev.methods.includes(m)) { prev.methods.push(m); ch = true }
    return ch
  }

  const pathSpanParams = new Map(), pathSpanStates = new Set(), pathSpanStateProps = new Map()
  const addPathSpanParam = (fnKey, spec) => {
    let arr = pathSpanParams.get(fnKey)
    if (!arr) { arr = []; pathSpanParams.set(fnKey, arr) }
    const k = spec.kind === 'param' ? `p:${spec.index}` : `k:${spec.propName}`
    if (!arr.some(x => (x.kind === 'param' ? `p:${x.index}` : `k:${x.propName}`) === k)) { arr.push(spec); return true }
    return false
  }
  const resolveStateRoot = (expr, seen = new Set()) => {
    const n = unwrap(expr)
    if (!n || !ts.isIdentifier(n) || isAmbient(n)) return null
    const s = symbolAt(n)
    if (!s || seen.has(s)) return null
    if (stateSetterOf.has(s)) return s
    const info = symInfo.get(s)
    if (info && !info.redeclared && !reassigned.has(s) && ts.isVariableDeclaration(info.decl)
        && ts.isIdentifier(info.decl.name) && info.decl.initializer) {
      const next = new Set(seen); next.add(s)
      let init = unwrap(info.decl.initializer)
      if (ts.isCallExpression(init) && !init.questionDotToken) {
        const c = unwrap(init.expression)
        if (ts.isPropertyAccessExpression(c) && c.name.text === 'trim' && init.arguments.length === 0) init = unwrap(c.expression)
      }
      return resolveStateRoot(init, next)
    }
    return null
  }
  const collectTemplateSpanParams = (expr, hostNode, seen = new Set()) => {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n) && !isAmbient(n)) {
      const s = symbolAt(n)
      if (!s || seen.has(s)) return false
      const info = symInfo.get(s)
      if (info && !info.redeclared && !reassigned.has(s) && ts.isVariableDeclaration(info.decl)
          && ts.isIdentifier(info.decl.name) && info.decl.initializer) {
        const next = new Set(seen); next.add(s)
        return collectTemplateSpanParams(info.decl.initializer, info.decl, next)
      }
      return false
    }
    if (ts.isConditionalExpression(n)) {
      const a = collectTemplateSpanParams(n.whenTrue, hostNode, seen)
      const b = collectTemplateSpanParams(n.whenFalse, hostNode, seen)
      return a || b
    }
    if (ts.isBinaryExpression(n) && n.operatorToken.kind === SK.PlusToken) {
      const a = collectTemplateSpanParams(n.left, hostNode, seen)
      const b = collectTemplateSpanParams(n.right, hostNode, seen)
      return a || b
    }
    if (!ts.isTemplateExpression(n)) return false
    let ch = false, seenQuery = /[?#]/.test(n.head.text)
    for (let i = 0; i < n.templateSpans.length; i++) {
      const sp = n.templateSpans[i]
      if (i === 0 && n.head.text === '') { if (/[?#]/.test(sp.literal.text)) seenQuery = true; continue }
      const sr = resolveStrings(sp.expression)
      if (seenQuery || (!sr.unverifiable && sr.values.length > 0) || !isSafePathParamSpan(sp.expression, sr)) {
        if (/[?#]/.test(sp.literal.text)) seenQuery = true
        continue
      }
      let target = unwrap(sp.expression)
      if (ts.isCallExpression(target)) {
        const c = unwrap(target.expression)
        target = ts.isPropertyAccessExpression(c) ? unwrap(c.expression) : unwrap(target.arguments[0])
      }
      if (target) {
        const directSt = resolveStateRoot(target)
        if (directSt && !pathSpanStates.has(directSt)) { pathSpanStates.add(directSt); ch = true }
        if (ts.isPropertyAccessExpression(target)) {
          const propSt = resolveStateRoot(target.expression)
          if (propSt) {
            let ps = pathSpanStateProps.get(propSt)
            if (!ps) { ps = new Set(); pathSpanStateProps.set(propSt, ps) }
            if (!ps.has(target.name.text)) { ps.add(target.name.text); ch = true }
          }
        }
        let m = matchEnclosingParam(target, hostNode)
        if (!m) {
          const rId = rootIdent(target)
          if (rId) m = matchEnclosingParam(rId, hostNode)
        }
        if (m && addPathSpanParam(m.fnSym ?? m.fn, m.kind === 'param' ? { kind: 'param', index: m.index } : { kind: 'prop', propName: m.propName })) ch = true
      }
      if (/[?#]/.test(sp.literal.text)) seenQuery = true
    }
    return ch
  }

  let converged = false
  for (let iter = 0; iter < 8; iter++) {
    let changed = false
    for (const [s, info] of symInfo) {
      const dirty = reassigned.has(s) || info.redeclared
      for (const d of s.declarations ?? []) {
        let fnNode = null, hits = false
        if (ts.isFunctionDeclaration(d)) { fnNode = d; hits = astHasFetch(d) }
        else if (ts.isVariableDeclaration(d) && ts.isIdentifier(d.name) && d.initializer) {
          const init = unwrap(d.initializer), c = unwrapCompFn(init)
          if (ts.isArrowFunction(c)) { fnNode = c; hits = astHasFetch(c) }
          else hits = mentionsCallable(init) || astHasFetch(init)
        }
        if (hits) {
          if (!fetchesAny.has(s)) { fetchesAny.add(s); changed = true }
          if (dirty) {
            if (!taintedCallables.has(s)) { taintedCallables.add(s); changed = true }
            if (fnNode && !skippedTaintedFns.has(fnNode)) { skippedTaintedFns.add(fnNode); changed = true }
          }
        }
      }
    }
    const recordFlow = (match, methods) => {
      if (!match || !methods.length) return
      const key = match.fnSym ?? match.fn, entry = helperInfo.get(key) ?? { urlParams: [], propFetches: [] }
      const ch = match.kind === 'param'
        ? mergeList(entry.urlParams, e => e.index, { index: match.index, methods, defaultExpr: match.defaultExpr })
        : mergeList(entry.propFetches, e => e.propName, { propName: match.propName, methods, defaultExpr: match.defaultExpr })
      if (ch) { helperInfo.set(key, entry); changed = true }
    }
    const recordCallHelperFlow = (hi, callNode) => {
      if (callNode.arguments.some(ts.isSpreadElement)) return
      for (const up of hi.urlParams) {
        const arg = callNode.arguments[up.index] ?? up.defaultExpr
        if (arg) recordFlow(matchEnclosingParam(arg, callNode), up.methods)
      }
      if (hi.propFetches.length && callNode.arguments[0]) {
        const u = unwrap(callNode.arguments[0])
        const objLit = u && ts.isObjectLiteralExpression(u) ? u
          : (u && ts.isIdentifier(u) && isCleanObj(symbolAt(u)) ? symInfo.get(symbolAt(u)).objLit : null)
        if (objLit) {
          for (const pf of hi.propFetches) {
            const { expr, tainted } = readObjProp(objLit, pf.propName)
            if (!tainted && expr) recordFlow(matchEnclosingParam(expr, callNode), pf.methods)
          }
        }
      }
    }
    visitReachable(n => {
      if (ts.isVariableDeclaration(n) && n.initializer) {
        const uinit = unwrap(n.initializer)
        if (uinit && ts.isObjectLiteralExpression(uinit) && isBracketCallableExpr(uinit)) {
          for (const bs of declBindingSyms(n.name)) if (!bracketContainers.has(bs)) { bracketContainers.add(bs); changed = true }
        } else if (exprHasBracketOrLoaded(n.initializer)) {
          for (const bs of declBindingSyms(n.name)) if (!bracketLoaded.has(bs)) { bracketLoaded.add(bs); changed = true }
        }
        if (isDocExpr(n.initializer)) {
          for (const bs of declBindingSyms(n.name)) if (!docRefs.has(bs)) { docRefs.add(bs); changed = true }
        }
      }
      if (ts.isReturnStatement(n) && n.expression) {
        const ur = unwrap(n.expression)
        if (exprHasBracketOrLoaded(n.expression) || (ur && ts.isArrowFunction(ur) && returnsBracketLoaded.has(symOfFn(ur) ?? ur))) {
          const enc = enclosingFnsOf(n)[0], ek = enc ? (symOfFn(enc) ?? enc) : null
          if (ek && !returnsBracketLoaded.has(ek)) { returnsBracketLoaded.add(ek); changed = true }
        }
      }
      if (ts.isArrowFunction(n) && !ts.isBlock(n.body)) {
        const ub = unwrap(n.body)
        if (exprHasBracketOrLoaded(n.body) || (ub && ts.isArrowFunction(ub) && returnsBracketLoaded.has(symOfFn(ub) ?? ub))) {
          const ek = symOfFn(n) ?? n
          if (!returnsBracketLoaded.has(ek)) { returnsBracketLoaded.add(ek); changed = true }
        }
      }
      if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
        const s = symbolAt(n.name), init = unwrap(n.initializer)
        if (!s || !symInfo.has(s)) return
        const clean = isCleanSym(s), mark = set => { if (!set.has(s)) { set.add(s); changed = true } }
        if (isGlobalFetch(init) || (ts.isIdentifier(init) && fetchAliases.has(symbolAt(init)))) mark(clean ? fetchAliases : taintedCallables)
        else if ((ts.isCallExpression(init) && isConsoleReadCallee(init.expression))
            || (ts.isIdentifier(init) && readHooks.has(symbolAt(init)))) {
          mark(clean && symInfo.get(s).kind === 'const' ? readHooks : taintedCallables)
        } else if (ts.isIdentifier(init) && helperInfo.has(symbolAt(init))) {
          if (clean) { if (!helperInfo.has(s)) { helperInfo.set(s, helperInfo.get(symbolAt(init))); changed = true } }
          else mark(taintedCallables)
        } else if (!clean && mentionsCallable(init)) {
          mark(taintedCallables)
          if (ts.isArrowFunction(init)) skippedTaintedFns.add(init)
        }
      } else if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
        const lhs = unwrap(n.left), rhs = unwrap(n.right), s = ts.isIdentifier(lhs) ? symbolAt(lhs) : null
        if (rhs && exprHasBracketOrLoaded(rhs)) {
          const before = bracketLoaded.size
          collectWrites(n.left, checker, bracketLoaded, bracketLoaded)
          if (bracketLoaded.size !== before) changed = true
        }
        if (rhs && isDocExpr(rhs)) {
          const before = docRefs.size
          collectWrites(n.left, checker, docRefs, docRefs)
          if (docRefs.size !== before) changed = true
        }
        if (s && (mentionsCallable(n.right) || fetchAliases.has(s) || readHooks.has(s) || helperInfo.has(s))) {
          if (!taintedCallables.has(s)) { taintedCallables.add(s); changed = true }
          if (rhs && ts.isArrowFunction(rhs)) skippedTaintedFns.add(rhs)
        }
      } else if (ts.isCallExpression(n)) {
        if (n.arguments.some(ts.isSpreadElement)) return
        const c = unwrap(n.expression), cs = ts.isIdentifier(c) ? symbolAt(c) : null
        // Propagate bracketLoaded into IIFE / local function parameters.
        const calleeFn = ts.isArrowFunction(c) ? c : (cs ? resolveCompFn(cs) : null)
        if (calleeFn) {
          calleeFn.parameters.forEach((p, idx) => {
            if (n.arguments[idx] && exprHasBracketOrLoaded(n.arguments[idx])) {
              for (const bs of declBindingSyms(p.name)) if (!bracketLoaded.has(bs)) { bracketLoaded.add(bs); changed = true }
            }
          })
        }
        const psp = (cs ? pathSpanParams.get(cs) : null) ?? (ts.isArrowFunction(c) ? pathSpanParams.get(c) : null)
        if (psp) {
          for (const sp of psp) {
            let argExpr = sp.kind === 'param' ? n.arguments[sp.index] : null
            if (sp.kind === 'prop' && n.arguments[0]) {
              const u = unwrap(n.arguments[0])
              const objLit = u && ts.isObjectLiteralExpression(u) ? u
                : (u && ts.isIdentifier(u) && isCleanObj(symbolAt(u)) ? symInfo.get(symbolAt(u)).objLit : null)
              if (objLit) {
                const r = readObjProp(objLit, sp.propName); if (!r.tainted) argExpr = r.expr
              } else {
                const pm = matchEnclosingParam(n.arguments[0], n)
                if (pm && pm.kind === 'param' && pm.index === 0
                    && addPathSpanParam(pm.fnSym ?? pm.fn, { kind: 'prop', propName: sp.propName })) changed = true
                continue
              }
            }
            if (argExpr) {
              let m = matchEnclosingParam(argExpr, n)
              if (!m) { const rId = rootIdent(argExpr); if (rId) m = matchEnclosingParam(rId, n) }
              if (m && addPathSpanParam(m.fnSym ?? m.fn, m.kind === 'param' ? { kind: 'param', index: m.index } : { kind: 'prop', propName: m.propName })) changed = true
            }
          }
        }
        if (isGlobalFetch(c) || (cs && fetchAliases.has(cs))) {
          const meth = resolveMethods(n.arguments[1])
          if (!meth.unverifiable) {
            recordFlow(matchEnclosingParam(n.arguments[0], n), meth.methods)
            if (collectTemplateSpanParams(n.arguments[0], n)) changed = true
          }
        } else if ((cs && readHooks.has(cs)) || (ts.isCallExpression(c) && isConsoleReadCallee(c.expression))) {
          recordFlow(matchEnclosingParam(n.arguments[0], n), ['GET'])
          if (collectTemplateSpanParams(n.arguments[0], n)) changed = true
        } else if (cs && helperInfo.has(cs)) {
          recordCallHelperFlow(helperInfo.get(cs), n)
        } else if (ts.isArrowFunction(c) && helperInfo.has(c)) {
          recordCallHelperFlow(helperInfo.get(c), n)
        } else {
          const ph = findHelperProp(c, n)
          if (ph && ph !== 'tainted') {
            recordFlow(matchEnclosingParam(n.arguments[ph.index], n), ph.methods)
            if (collectTemplateSpanParams(n.arguments[ph.index], n)) changed = true
          }
        }
      } else if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) {
        if (isUnrenderedJsx(n)) return
        if (n.tagName.text === 'a') {
          const { expr, tainted } = readJsxProp(n.attributes, 'href')
          if (!tainted && expr) { recordFlow(matchEnclosingParam(expr, n), ['GET']); if (collectTemplateSpanParams(expr, n)) changed = true }
        } else {
          const cs = symbolAt(n.tagName), targetFn = resolveCompFn(cs), hi = cs ? helperInfo.get(cs) : null
          if (hi?.propFetches?.length) {
            for (const pf of hi.propFetches) {
              const { expr, tainted } = readJsxProp(n.attributes, pf.propName)
              if (!tainted && expr) { recordFlow(matchEnclosingParam(expr, n), pf.methods); if (collectTemplateSpanParams(expr, n)) changed = true }
            }
          }
          for (const sp of pathSpanParams.get(cs) ?? []) {
            if (sp.kind !== 'prop') continue
            const { expr, tainted } = readJsxProp(n.attributes, sp.propName)
            if (!tainted && expr) {
              let m = matchEnclosingParam(expr, n)
              if (!m) { const rId = rootIdent(expr); if (rId) m = matchEnclosingParam(rId, n) }
              if (m && addPathSpanParam(m.fnSym ?? m.fn, m.kind === 'param' ? { kind: 'param', index: m.index } : { kind: 'prop', propName: m.propName })) changed = true
            }
          }
          const hasSpread = n.attributes.properties.some(a => ts.isJsxSpreadAttribute(a))
          if (hasSpread && targetFn && compHelperProps.has(targetFn)) {
            const m = compHelperProps.get(targetFn)
            for (const [k, v] of m) if (v !== 'tainted') { m.set(k, 'tainted'); changed = true }
          }
          for (const a of n.attributes.properties) {
            if (!ts.isJsxAttribute(a) || !a.initializer || !ts.isJsxExpression(a.initializer)) continue
            if (targetFn && !/^[a-z]/.test(n.tagName.text) && compAcceptsHelperProp(targetFn, a.name.text)) {
              const ue = unwrap(a.initializer.expression), es = ue && ts.isIdentifier(ue) ? symbolAt(ue) : null
              const ehi = es ? helperInfo.get(es) : null
              let sum = es && taintedCallables.has(es) ? 'tainted'
                : es && readHooks.has(es) ? { methods: ['GET'], index: 0 }
                : ehi && ehi.urlParams.length === 1 && ehi.propFetches.length === 0
                  ? { methods: ehi.urlParams[0].methods, index: ehi.urlParams[0].index }
                : findHelperProp(ue, n)
              if (!sum) {
                const m = compHelperProps.get(targetFn)
                if (m?.has(a.name.text) && m.get(a.name.text) !== 'tainted') { m.set(a.name.text, 'tainted'); changed = true }
              } else {
                let m = compHelperProps.get(targetFn); if (!m) { m = new Map(); compHelperProps.set(targetFn, m) }
                const prev = m.get(a.name.text)
                if (!prev) { m.set(a.name.text, sum); changed = true }
                else if (prev !== 'tainted' && (sum === 'tainted' || prev.index !== sum.index
                    || prev.methods.join(',') !== sum.methods.join(','))) { m.set(a.name.text, 'tainted'); changed = true }
              }
            }
          }
        }
      }
    }, skippedTaintedFns)
    if (!changed) { converged = true; break }
  }
  if (!converged) addViolation('helper-chain-depth')

  // 5. Extract calls and fail-closed violations across all reachable code
  const calls = []
  function emitUrls(methods, res, node, slashOnly = false) {
    if (isInsideParamDefault(node)) { addViolation('fetch-in-param-default'); return }
    if (res.unverifiable) { addViolation(res.unverifiable); return }
    for (const raw of res.values) {
      if (/^[\s\x00-\x1f]*(javascript|data|vbscript):/i.test(raw)) { addViolation('javascript-url'); return }
      const clean = raw.split(/[?#]/)[0]
      if (slashOnly) { if (raw.startsWith('/')) for (const m of methods) calls.push([m, clean]); continue }
      for (const m of methods) calls.push([m, clean])
    }
  }
  function checkPathSpanArg(arg) {
    if (!arg) return
    const r = resolveStrings(arg)
    if (!r.unverifiable && r.values.length > 0) {
      if (r.values.some(v => v.length === 0 || /[/?#]/.test(v))) addViolation('invalid-path-param-arg')
      return
    }
    if (!isSafePathParamSpan(arg, r)) addViolation('dynamic-path-param-arg')
  }
  function checkStateSetterArg(arg, propNames) {
    const u = unwrap(arg)
    if (!u) return
    if (ts.isArrowFunction(u)) {
      if (!ts.isBlock(u.body)) { checkStateSetterArg(u.body, propNames); return }
      let sawRet = false
      ;(function scanR(b) {
        if (!b || isTypeOnly(b) || ts.isFunctionLike(b)) return
        if (ts.isReturnStatement(b)) { sawRet = true; if (b.expression) checkStateSetterArg(b.expression, propNames); return }
        ts.forEachChild(b, scanR)
      })(u.body)
      if (!sawRet) addViolation('dynamic-path-param-arg')
      return
    }
    if (propNames) {
      if (u.kind === SK.NullKeyword || (ts.isIdentifier(u) && u.text === 'undefined' && isAmbient(u))) return
      const objLit = ts.isObjectLiteralExpression(u) ? u
        : (ts.isIdentifier(u) && isCleanObj(symbolAt(u)) ? symInfo.get(symbolAt(u)).objLit : null)
      if (!objLit) { addViolation('dynamic-path-param-arg'); return }
      for (const pn of propNames) {
        const { expr, tainted } = readObjProp(objLit, pn)
        if (tainted) addViolation('tainted-helper-props')
        else if (expr) checkPathSpanArg(expr)
      }
      return
    }
    checkPathSpanArg(u)
  }
  const isTrackedStateSetter = s => {
    const st = s ? setterStateOf.get(s) : null
    return !!(st && (pathSpanStates.has(st) || pathSpanStateProps.has(st)))
  }
  const isAllowedStateSetterUse = node => {
    const c = unwrapUp(node), p = c.parent
    if (!p) return false
    if (ts.isCallExpression(p) && p.expression === c) return true
    if (ts.isArrayLiteralExpression(p) && p.parent && ts.isCallExpression(p.parent) && p.parent.arguments[1] === p) {
      if (isReactHook(p.parent.expression, REACT_DEPS_HOOKS)) return true
    }
    if (ts.isCallExpression(p) && p.arguments.includes(c)) {
      const pc = unwrap(p.expression)
      if (pc && ts.isIdentifier(pc) && !isAmbient(pc) && isSessionImport(symbolAt(pc), 'useAct')) return true
    }
    return false
  }
  function isAllowedCallableUse(node, isRawFetch, isHelperProp = false, canPassJsxProp = false, hasUrlParams = false) {
    const c = unwrapUp(node), p = c.parent
    if (!p) return false
    if (ts.isCallExpression(p) && p.expression === c) return true
    if (!hasUrlParams && (ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p)) && p.tagName === c) return true
    if (!isHelperProp && ts.isVariableDeclaration(p) && p.initializer === c && ts.isIdentifier(p.name)) {
      const targetSym = symbolAt(p.name)
      if (targetSym && !exportedSyms.has(targetSym)) return true
    }
    if (ts.isBinaryExpression(p) && isAssignOp(p.operatorToken.kind) && p.left === c && ts.isIdentifier(c)) return true
    if (ts.isArrayLiteralExpression(p) && p.parent && ts.isCallExpression(p.parent) && p.parent.arguments[1] === p) {
      if (isReactHook(p.parent.expression, REACT_DEPS_HOOKS)) return true
    }
    if (!isRawFetch && canPassJsxProp && ts.isJsxExpression(p) && p.parent && ts.isJsxAttribute(p.parent)) {
      const jsx = p.parent.parent?.parent
      if (jsx && (ts.isJsxOpeningElement(jsx) || ts.isJsxSelfClosingElement(jsx)) && ts.isIdentifier(jsx.tagName)) {
        if (compAcceptsHelperProp(resolveCompFn(symbolAt(jsx.tagName)), p.parent.name.text)) return true
      }
    }
    return false
  }
  function emitPropFetchesFromArg0(propFetches, arg0, callNode) {
    if (isInsideParamDefault(callNode)) { addViolation('fetch-in-param-default'); return }
    for (const pf of propFetches) {
      if (!arg0) {
        if (pf.defaultExpr) emitUrls(pf.methods, resolveStrings(pf.defaultExpr), callNode)
        else addViolation('missing-helper-url')
        continue
      }
      const u = unwrap(arg0)
      const objLit = u && ts.isObjectLiteralExpression(u) ? u
        : (u && ts.isIdentifier(u) && isCleanObj(symbolAt(u)) ? symInfo.get(symbolAt(u)).objLit : null)
      if (!objLit) { addViolation('dynamic-helper-props'); continue }
      const { expr, tainted } = readObjProp(objLit, pf.propName)
      if (tainted) addViolation('tainted-helper-props')
      else if (expr) { if (!isPropagatedParam(matchEnclosingParam(expr, callNode), pf.methods)) emitUrls(pf.methods, resolveStrings(expr), callNode) }
      else if (pf.defaultExpr) emitUrls(pf.methods, resolveStrings(pf.defaultExpr), callNode)
      else addViolation('missing-helper-url')
    }
  }
  const isInsideWriteLhs = node => {
    let cur = unwrapUp(node)
    while (cur.parent) {
      const p = cur.parent
      if (ts.isBinaryExpression(p) && isAssignOp(p.operatorToken.kind) && p.left === cur) return true
      if (ts.isForOfStatement(p) && p.initializer === cur) return true
      if ((ts.isPrefixUnaryExpression(p) || ts.isPostfixUnaryExpression(p))
          && (p.operator === SK.PlusPlusToken || p.operator === SK.MinusMinusToken) && p.operand === cur) return true
      if (ts.isArrayLiteralExpression(p) || ts.isObjectLiteralExpression(p) || ts.isPropertyAssignment(p)
          || ts.isSpreadElement(p) || ts.isSpreadAssignment(p)) {
        cur = unwrapUp(p); continue
      }
      break
    }
    return false
  }
  function checkAmbientIdent(id) {
    const nm = id.text
    if (nm === 'fetch' || ALLOWED_SAFE_AMBIENTS.has(nm)) return
    const p0 = id.parent
    // Unresolved JSX component tag (e.g. <CopyText url=... /> display prop) is not a JS runtime value.
    if (p0 && (ts.isJsxOpeningElement(p0) || ts.isJsxSelfClosingElement(p0)) && p0.tagName === id) return
    const up = unwrapUp(id), p = up.parent
    if (nm === 'window') {
      if (p && ts.isPropertyAccessExpression(p) && p.expression === up && ALLOWED_WINDOW_PROPS.has(p.name.text)) {
        if (p.name.text !== 'location') return
        const lu = unwrapUp(p), lp = lu.parent
        if (lp && ts.isPropertyAccessExpression(lp) && lp.expression === lu
            && (lp.name.text === 'search' || lp.name.text === 'pathname' || lp.name.text === 'hash' || lp.name.text === 'origin')) {
          if (!isInsideWriteLhs(lp)) return
        }
      }
      addViolation('unsupported-window-use'); return
    }
    if (nm === 'document') {
      if (p && ts.isPropertyAccessExpression(p) && p.expression === up && ALLOWED_DOCUMENT_PROPS.has(p.name.text)) return
      if (p && ts.isBinaryExpression(p) && p.operatorToken.kind === SK.QuestionQuestionToken && p.right === up) {
        const l = unwrap(p.left)
        if (l && ts.isPropertyAccessExpression(l) && l.name.text === 'ownerDocument') return
      }
      addViolation('unsupported-document-use'); return
    }
    if (nm === 'Object') {
      if (p && ts.isPropertyAccessExpression(p) && p.expression === up && ALLOWED_OBJECT_PROPS.has(p.name.text)) return
      addViolation('unsupported-object-op'); return
    }
    if (nm === 'setTimeout') {
      if (p && ts.isCallExpression(p) && p.expression === up && p.arguments.length >= 1) {
        const cb = unwrap(p.arguments[0])
        if (cb && ts.isArrowFunction(cb)) return
        if (cb && ts.isIdentifier(cb) && !isAmbient(cb)) {
          const ci = symInfo.get(symbolAt(cb))
          if (ci && !ci.redeclared && !reassigned.has(symbolAt(cb))
              && (ci.kind === 'function' || (ts.isVariableDeclaration(ci.decl) && ts.isIdentifier(ci.decl.name) && ci.decl.initializer && ts.isArrowFunction(unwrap(ci.decl.initializer))))) {
            return
          }
        }
      }
      addViolation('dynamic-timer-eval'); return
    }
    addViolation(`unsupported-ambient:${nm}`)
  }

  const isDirectDocNode = expr => {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n)) return (n.text === 'document' && isAmbient(n)) || docRefs.has(symbolAt(n))
    if (ts.isPropertyAccessExpression(n) && n.name.text === 'ownerDocument') return true
    return false
  }
  visitReachable(n => {
    if (skippedTaintedFns.has(n)) { addViolation('reassigned-callable'); return }
    if (ts.isPropertyAccessExpression(n)) {
      if (isDirectDocNode(n.expression) && !ALLOWED_DOCUMENT_PROPS.has(n.name.text)) {
        addViolation('unsupported-document-use')
      }
      if (n.name.text === 'location') {
        const base = unwrap(n.expression)
        const isWin = !!(base && ts.isIdentifier(base) && base.text === 'window' && isAmbient(base))
        if (!isWin) {
          const lu = unwrapUp(n), lp = lu.parent
          const safeRead = !!(lp && ts.isPropertyAccessExpression(lp) && lp.expression === lu
            && lp.name.text === 'pathname' && !isInsideWriteLhs(lp))
          if (!safeRead) addViolation('unsupported-location-use')
        }
      }
      if (n.name.text === 'ownerDocument') {
        const up = unwrapUp(n), p = up.parent
        const okProp = !!(p && ts.isPropertyAccessExpression(p) && p.expression === up && ALLOWED_DOCUMENT_PROPS.has(p.name.text))
        const okCoal = !!(p && ts.isBinaryExpression(p) && p.operatorToken.kind === SK.QuestionQuestionToken && p.left === up
          && ts.isIdentifier(unwrap(p.right)) && unwrap(p.right).text === 'document' && isAmbient(unwrap(p.right)))
        if (!okProp && !okCoal) addViolation('unsupported-document-use')
      }
    }
    if (ts.isElementAccessExpression(n)) {
      const up = unwrapUp(n), p = up.parent
      if (p && (ts.isCallExpression(p) || ts.isNewExpression(p)) && p.expression === up) addViolation('dynamic-bracket-call')
      const base = unwrap(n.expression)
      if (base && (ts.isArrowFunction(base) || isDirectDocNode(base)
          || (ts.isIdentifier(base) && (isAmbient(base) || symInfo.get(symbolAt(base))?.kind === 'function' || deferredFn.has(symbolAt(base)))))) {
        addViolation('dynamic-bracket-access')
      }
      const keyVals = resolveStrings(n.argumentExpression).values
      if (keyVals.some(v => FORBIDDEN_PROPS.has(v))) addViolation('forbidden-bracket-key')
    }
    if (ts.isNewExpression(n)) {
      if (isBracketCallableExpr(n.expression)
          || n.arguments?.some(a => isBracketCallableExpr(ts.isSpreadElement(a) ? a.expression : a))) {
        addViolation('dynamic-bracket-call')
      }
    }
    if (ts.isJsxExpression(n) && n.expression && isBracketCallableExpr(n.expression)) {
      addViolation('dynamic-bracket-call')
    }
    if (ts.isCallExpression(n)) {
      const c = unwrap(n.expression), cs = ts.isIdentifier(c) ? symbolAt(c) : null
      if (isBracketCallableExpr(c)) { addViolation('dynamic-bracket-call'); return }
      // Forbid passing bracket-loaded callables as arguments to ANY call (HOFs, .replace, queueMicrotask, addEventListener, etc.).
      if (n.arguments.some(a => isBracketCallableExpr(ts.isSpreadElement(a) ? a.expression : a))) {
        addViolation('dynamic-bracket-call'); return
      }
      // Validate state setters for useState/useDraft variables used in template path spans.
      if (cs && isTrackedStateSetter(cs)) {
        if (n.arguments.some(ts.isSpreadElement)) { addViolation('spread-call-args'); return }
        const st = setterStateOf.get(cs)
        if (n.arguments.length >= 1) {
          if (pathSpanStates.has(st)) checkStateSetterArg(n.arguments[0], null)
          if (pathSpanStateProps.has(st)) checkStateSetterArg(n.arguments[0], pathSpanStateProps.get(st))
        }
      }
      // Check pathSpanParams on local helper / IIFE calls
      const psp = (cs ? pathSpanParams.get(cs) : null) ?? (ts.isArrowFunction(c) ? pathSpanParams.get(c) : null)
      if (psp) {
        if (n.arguments.some(ts.isSpreadElement)) { addViolation('spread-call-args'); return }
        for (const sp of psp) {
          if (sp.kind === 'param') checkPathSpanArg(n.arguments[sp.index])
          else if (n.arguments[0]) {
            const u = unwrap(n.arguments[0])
            const objLit = u && ts.isObjectLiteralExpression(u) ? u
              : (u && ts.isIdentifier(u) && isCleanObj(symbolAt(u)) ? symInfo.get(symbolAt(u)).objLit : null)
            if (objLit) {
              const { expr, tainted } = readObjProp(objLit, sp.propName)
              if (tainted) addViolation('tainted-helper-props')
              else if (expr) checkPathSpanArg(expr)
            } else {
              const pm = matchEnclosingParam(n.arguments[0], n)
              const propForwarded = !!(pm && pm.kind === 'param' && pm.index === 0
                && !isExported(pm.fn) && !(pm.fnSym && exportedSyms.has(pm.fnSym))
                && pathSpanParams.get(pm.fnSym ?? pm.fn)?.some(x => x.kind === 'prop' && x.propName === sp.propName))
              if (!propForwarded) addViolation('dynamic-helper-props')
            }
          }
        }
      }
      // Forbid passing document / ownerDocument / docRefs into Object.* introspection (e.g. Object.values(doc)).
      if (ts.isPropertyAccessExpression(c) && ts.isIdentifier(unwrap(c.expression))
          && unwrap(c.expression).text === 'Object' && isAmbient(unwrap(c.expression))
          && n.arguments.some(a => isDirectDocNode(a))) {
        addViolation('unsupported-document-use'); return
      }
      const hasSpreadArg = n.arguments.some(ts.isSpreadElement)
      if (isConsoleReadCallee(c)) {
        const up = unwrapUp(n), p = up.parent
        const directCall = !!(p && ts.isCallExpression(p) && p.expression === up)
        const cleanBind = !!(p && ts.isVariableDeclaration(p) && p.initializer === up && ts.isIdentifier(p.name)
          && isCleanSym(symbolAt(p.name)) && symInfo.get(symbolAt(p.name))?.kind === 'const')
        if (!directCall && !cleanBind) addViolation('escaped-useConsoleRead')
      }
      if (cs && taintedCallables.has(cs)) { addViolation('reassigned-callable'); return }
      if (isGlobalFetch(c) || (cs && fetchAliases.has(cs))) {
        if (hasSpreadArg) { addViolation('spread-call-args'); return }
        const meth = resolveMethods(n.arguments[1])
        if (meth.unverifiable) addViolation(meth.unverifiable)
        else if (!n.arguments[0]) addViolation('missing-fetch-url')
        else if (!isPropagatedParam(matchEnclosingParam(n.arguments[0], n), meth.methods)) emitUrls(meth.methods, resolveStrings(n.arguments[0]), n)
      } else if ((cs && readHooks.has(cs)) || (ts.isCallExpression(c) && isConsoleReadCallee(c.expression))) {
        if (hasSpreadArg) { addViolation('spread-call-args'); return }
        if (!n.arguments[0]) addViolation('missing-read-url')
        else if (!isPropagatedParam(matchEnclosingParam(n.arguments[0], n), ['GET'])) emitUrls(['GET'], resolveStrings(n.arguments[0]), n)
      } else if (cs && helperInfo.has(cs)) {
        if (hasSpreadArg) { addViolation('spread-call-args'); return }
        const hi = helperInfo.get(cs)
        for (const up of hi.urlParams) {
          const arg = n.arguments[up.index] ?? up.defaultExpr
          if (!arg) addViolation('missing-helper-url')
          else if (!isPropagatedParam(matchEnclosingParam(arg, n), up.methods)) emitUrls(up.methods, resolveStrings(arg), n)
        }
        if (hi.propFetches.length) emitPropFetchesFromArg0(hi.propFetches, n.arguments[0], n)
      } else if (ts.isArrowFunction(c) && helperInfo.has(c)) {
        if (hasSpreadArg) { addViolation('spread-call-args'); return }
        const hi = helperInfo.get(c)
        for (const up of hi.urlParams) {
          const arg = n.arguments[up.index] ?? up.defaultExpr
          if (!arg) addViolation('missing-helper-url')
          else if (!isPropagatedParam(matchEnclosingParam(arg, n), up.methods)) emitUrls(up.methods, resolveStrings(arg), n)
        }
        if (hi.propFetches.length) emitPropFetchesFromArg0(hi.propFetches, n.arguments[0], n)
      } else {
        const ph = findHelperProp(c, n)
        if (ph === 'tainted') addViolation('tainted-helper-prop')
        else if (ph) {
          if (hasSpreadArg) { addViolation('spread-call-args'); return }
          const arg = n.arguments[ph.index]
          if (!arg) addViolation('missing-helper-url')
          else if (!isPropagatedParam(matchEnclosingParam(arg, n), ph.methods)) emitUrls(ph.methods, resolveStrings(arg), n)
        }
      }
    } else if (ts.isShorthandPropertyAssignment(n)) {
      const sv = checker.getShorthandAssignmentValueSymbol(n), nm = n.name.text
      const amb = isAmbientSym(sv)
      if (amb && nm !== 'fetch' && !ALLOWED_SAFE_AMBIENTS.has(nm)) addViolation(`unsupported-ambient:${nm}`)
      const hi = sv ? helperInfo.get(sv) : null
      const propTracked = sv && enclosingFnsOf(n).some(fn => {
        const m = compHelperProps.get(fn), bp = paramBindingOf(fn).props.get(sv)
        return !!(m && bp && m.has(bp.propName))
      })
      if ((nm === 'fetch' && amb) || isConsoleReadImport(sv) || isConsoleReadDef(sv) || propTracked
          || (sv && (fetchAliases.has(sv) || readHooks.has(sv) || taintedCallables.has(sv)
              || (hi && (hi.urlParams.length > 0 || hi.propFetches.length > 0))))) {
        addViolation('escaped-callable')
      }
      if (sv && isTrackedStateSetter(sv)) addViolation('escaped-state-setter')
    } else if (isValueRef(n)) {
      const s = symbolAt(n)
      if (isAmbient(n)) checkAmbientIdent(n)
      if (s && isTrackedStateSetter(s) && (reassigned.has(s) || !isAllowedStateSetterUse(n))) addViolation('escaped-state-setter')
      if (isConsoleReadCallee(n)) {
        const up = unwrapUp(n)
        if (!(up.parent && ts.isCallExpression(up.parent) && up.parent.expression === up)) addViolation('escaped-callable')
      }
      const isRawFetch = (n.text === 'fetch' && isAmbient(n)) || (s && fetchAliases.has(s))
      const hi = s ? helperInfo.get(s) : null
      const ph = findHelperProp(n, n)
      const tracked = isRawFetch || !!ph
        || (s && (readHooks.has(s) || (hi && (hi.urlParams.length > 0 || hi.propFetches.length > 0))))
      const canPassJsxProp = !!ph || !!(s && (readHooks.has(s) || (hi && hi.urlParams.length === 1 && hi.propFetches.length === 0)))
      if (tracked && !isAllowedCallableUse(n, isRawFetch, !!ph, canPassJsxProp, !!(hi && hi.urlParams.length > 0))) addViolation('escaped-callable')
    } else if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) {
      if (isUnrenderedJsx(n)) return
      if (n.tagName.text === 'a') {
        const { expr, tainted } = readJsxProp(n.attributes, 'href')
        if (tainted) addViolation('tainted-spread-anchor')
        else if (expr && !isPropagatedParam(matchEnclosingParam(expr, n), ['GET'])) emitUrls(['GET'], resolveStrings(expr), n, true)
      } else {
        const tagSym = symbolAt(n.tagName)
        if (tagSym && taintedCallables.has(tagSym)) addViolation('reassigned-component')
        if (tagSym && helperInfo.get(tagSym)?.urlParams?.length > 0) addViolation('jsx-tag-with-positional-url-param')
        for (const pf of helperInfo.get(tagSym)?.propFetches ?? []) {
          const { expr, tainted } = readJsxProp(n.attributes, pf.propName)
          if (tainted) addViolation('tainted-spread-props')
          else if (expr) { if (!isPropagatedParam(matchEnclosingParam(expr, n), pf.methods)) emitUrls(pf.methods, resolveStrings(expr), n) }
          else if (pf.defaultExpr) emitUrls(pf.methods, resolveStrings(pf.defaultExpr), n)
          else addViolation('missing-url-prop')
        }
        for (const sp of pathSpanParams.get(tagSym) ?? []) {
          if (sp.kind !== 'prop') continue
          const { expr, tainted } = readJsxProp(n.attributes, sp.propName)
          if (tainted) addViolation('tainted-spread-props')
          else if (expr) checkPathSpanArg(expr)
        }
      }
    }
  }, skippedTaintedFns)

  return violations.length > 0 ? violations : calls
}

let buf = ''
process.stdin.setEncoding('utf8')
process.stdin.on('data', chunk => {
  buf += chunk
  for (let nl; (nl = buf.indexOf('\n')) !== -1;) {
    const line = buf.slice(0, nl); buf = buf.slice(nl + 1)
    if (!line.trim()) continue
    try {
      const req = JSON.parse(line)
      process.stdout.write(JSON.stringify({ calls: analyzeScreen(req.text, req.is_tsx !== false) }) + '\n')
    } catch (err) {
      process.stdout.write(JSON.stringify({ error: String(err?.stack || err) }) + '\n')
    }
  }
})
"""

_TS_WORKER = None
_TS_WORKER_LOCK = threading.Lock()


def _close_ts_worker():
    """Shut down the persistent TypeScript AST worker and close all three
    standard streams so `-W error::ResourceWarning` emits zero warnings."""
    global _TS_WORKER
    with _TS_WORKER_LOCK:
        proc = _TS_WORKER
        _TS_WORKER = None
    if proc is None:
        return
    try:
        if proc.stdin is not None and not proc.stdin.closed:
            try:
                proc.stdin.close()
            except OSError:
                pass
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)
    finally:
        for stream in (proc.stdin, proc.stdout, proc.stderr):
            if stream is not None and not stream.closed:
                try:
                    stream.close()
                except OSError:
                    pass


atexit.register(_close_ts_worker)


def _start_ts_worker():
    return subprocess.Popen(
        ["node", "-e", _SCREEN_CALLS_JS],
        cwd=str(REPO / "web"),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )


def screen_calls(text, is_tsx=True):
    """What a screen's source CALLS: [(method, url template)], parsed via the
    TypeScript compiler AST under a sound, fail-closed contract (#812).

    Credits a `(method, url)` ONLY for cleanly wired, single-assignment,
    unshadowed, unmutated, unescaped direct `fetch(...)`, `useConsoleRead()`
    bindings, same-file fetch helpers, `<a href=...>`, and resolved same-file
    fetching components (`<Comp url={...} />` / `<Comp {...props} />`).
    On syntax errors or any reassigned/redeclared/mutated/escaped/dynamic
    callable, URL, method, or spread-props object in reachable code, refuses
    to credit that site AND emits `("UNVERIFIABLE", "/__0s_unverifiable__/...")`
    so step 0s fails closed in both directions."""
    global _TS_WORKER
    payload = json.dumps({"text": text, "is_tsx": bool(is_tsx)}) + "\n"
    for attempt in range(2):
        with _TS_WORKER_LOCK:
            if _TS_WORKER is None or _TS_WORKER.poll() is not None:
                old = _TS_WORKER
                _TS_WORKER = None
                if old is not None:
                    for stream in (old.stdin, old.stdout, old.stderr):
                        if stream is not None and not stream.closed:
                            try:
                                stream.close()
                            except OSError:
                                pass
                _TS_WORKER = _start_ts_worker()
            proc = _TS_WORKER
            try:
                proc.stdin.write(payload)
                proc.stdin.flush()
                line = proc.stdout.readline()
            except OSError:
                line = ""
        if line:
            reply = json.loads(line)
            if "error" in reply:
                raise RuntimeError(f"screen_calls AST worker error: {reply['error']}")
            return [(m, u) for m, u in reply["calls"]]
        # Worker exited unexpectedly; capture stderr on final attempt.
        err_text = ""
        if proc.stderr is not None and not proc.stderr.closed:
            try:
                err_text = proc.stderr.read()
            except OSError:
                pass
        _close_ts_worker()
        if attempt == 1:
            raise RuntimeError(f"screen_calls AST worker failed: {err_text}")
    raise RuntimeError("screen_calls AST worker unreachable")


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
