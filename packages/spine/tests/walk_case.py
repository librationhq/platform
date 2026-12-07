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

const UNVERIFIABLE = 'UNVERIFIABLE'
const UNVERIFIABLE_PREFIX = '/__0s_unverifiable__/'
const REACT_WRAPPERS = new Set(['memo', 'forwardRef'])
const REACT_DEPS_HOOKS = new Set(['useEffect', 'useLayoutEffect', 'useCallback', 'useMemo'])
const GLOBAL_HOSTS = new Set(['window', 'globalThis', 'self', 'top', 'parent', 'frames'])

const isWrap = n => !!(n && (ts.isParenthesizedExpression(n) || ts.isAsExpression(n)
  || ts.isTypeAssertionExpression(n) || ts.isNonNullExpression(n) || ts.isSatisfiesExpression(n)))
const unwrap = n => { while (isWrap(n)) n = n.expression; return n }
const unwrapUp = n => { while (isWrap(n.parent)) n = n.parent; return n }
const isExported = n => (ts.getCombinedModifierFlags(n) & ts.ModifierFlags.Export) !== 0
const isAssignOp = k => k >= ts.SyntaxKind.FirstAssignment && k <= ts.SyntaxKind.LastAssignment
const propKey = n => (n && (ts.isIdentifier(n) || ts.isStringLiteral(n) || ts.isNumericLiteral(n)) ? n.text : null)

function isTypeOnly(n) {
  for (let c = n; c; c = c.parent) {
    if (ts.isTypeNode(c) || ts.isInterfaceDeclaration(c) || ts.isTypeAliasDeclaration(c)
        || ts.isTypeParameterDeclaration(c)) return true
    if (ts.isHeritageClause(c) && c.token === ts.SyntaxKind.ImplementsKeyword) return true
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

function unwrapCompFn(expr) {
  let c = unwrap(expr)
  while (c && ts.isCallExpression(c) && !c.questionDotToken && c.arguments.length >= 1) {
    const f = unwrap(c.expression)
    const ok = (ts.isIdentifier(f) && REACT_WRAPPERS.has(f.text))
      || (ts.isPropertyAccessExpression(f) && ts.isIdentifier(f.expression)
          && f.expression.text === 'React' && REACT_WRAPPERS.has(f.name.text))
    if (!ok) break
    c = unwrap(c.arguments[0])
  }
  return c
}

function staticPrim(expr, isAmbient) {
  const n = unwrap(expr)
  if (!n) return null
  if (n.kind === ts.SyntaxKind.TrueKeyword) return { val: true }
  if (n.kind === ts.SyntaxKind.FalseKeyword) return { val: false }
  if (n.kind === ts.SyntaxKind.NullKeyword) return { val: null }
  if (ts.isIdentifier(n) && n.text === 'undefined' && isAmbient(n)) return { val: undefined }
  if (ts.isNumericLiteral(n)) return { val: Number(n.text) }
  if (ts.isBigIntLiteral(n)) return { val: BigInt(n.text.slice(0, -1)) }
  if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return { val: n.text }
  return null
}

function staticBool(expr, isAmbient) {
  const n = unwrap(expr)
  if (!n) return null
  const p = staticPrim(n, isAmbient)
  if (p) return Boolean(p.val)
  if (ts.isPrefixUnaryExpression(n) && n.operator === ts.SyntaxKind.ExclamationToken) {
    const v = staticBool(n.operand, isAmbient); return v === null ? null : !v
  }
  if (ts.isBinaryExpression(n)) {
    const op = n.operatorToken.kind
    if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
      const l = staticBool(n.left, isAmbient)
      return l === false ? false : l === true ? staticBool(n.right, isAmbient) : null
    }
    if (op === ts.SyntaxKind.BarBarToken) {
      const l = staticBool(n.left, isAmbient)
      return l === true ? true : l === false ? staticBool(n.right, isAmbient) : null
    }
  }
  return null
}

function isPureNonNullishLiteral(expr) {
  const n = unwrap(expr)
  if (!n) return false
  return n.kind === ts.SyntaxKind.TrueKeyword || n.kind === ts.SyntaxKind.FalseKeyword
    || ts.isNumericLiteral(n) || ts.isBigIntLiteral(n)
    || ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)
    || ts.isObjectLiteralExpression(n) || ts.isArrayLiteralExpression(n)
    || ts.isFunctionExpression(n) || ts.isArrowFunction(n)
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

function isConditionalVar(decl) {
  const list = decl.parent
  if (!list || !ts.isVariableDeclarationList(list) || (list.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let))) return false
  for (let c = list.parent; c; c = c.parent) {
    if (ts.isFunctionLike(c) || ts.isSourceFile(c) || ts.isClassStaticBlockDeclaration(c)) return false
    if (ts.isIfStatement(c) || ts.isForStatement(c) || ts.isForInStatement(c) || ts.isForOfStatement(c)
        || ts.isWhileStatement(c) || ts.isDoStatement(c) || ts.isSwitchStatement(c)
        || ts.isTryStatement(c) || ts.isCatchClause(c) || ts.isConditionalExpression(c)) return true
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
        : (ts.isBinaryExpression(el) && el.operatorToken.kind === ts.SyntaxKind.EqualsToken ? el.left : el)
      collectWrites(t, checker, reassigned, mutated)
    }
  } else if (ts.isObjectLiteralExpression(n)) {
    for (const p of n.properties) {
      if (ts.isShorthandPropertyAssignment(p)) { const s = checker.getShorthandAssignmentValueSymbol(p); if (s) reassigned.add(s) }
      else if (ts.isPropertyAssignment(p)) {
        const v = p.initializer
        collectWrites(ts.isBinaryExpression(v) && v.operatorToken.kind === ts.SyntaxKind.EqualsToken ? v.left : v, checker, reassigned, mutated)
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
  // Synthetic TS globals (globalThis, undefined) have a symbol with no declarations.
  const isAmbient = id => !(symbolAt(id)?.declarations?.length)

  // 1. Index declarations and defer non-exported functions / arrows / classes / unused containers
  const deferredFn = new Map(), deferredClass = new Map(), deferredContainerBySym = new Map()
  const deferredContainerNodes = new Set()
  const redeclaredFns = new Map(), symInfo = new Map(), exportedSyms = new Set()
  const violations = [], seenViol = new Set()
  const addViolation = r => { if (!seenViol.has(r)) { seenViol.add(r); violations.push([UNVERIFIABLE, `${UNVERIFIABLE_PREFIX}${r}`]) } }

  function register(sym, decl, kind, objLit) {
    if (!sym) return
    const redeclared = (sym.declarations?.length ?? 0) > 1, condVar = isConditionalVar(decl)
    const prev = symInfo.get(sym)
    if (prev) { prev.redeclared = true; prev.condVar ||= condVar; prev.objLit = null; return }
    symInfo.set(sym, { kind, decl, redeclared, condVar, objLit })
  }
  function declBindingSyms(nameNode, out = []) {
    if (!nameNode) return out
    if (ts.isIdentifier(nameNode)) { const s = symbolAt(nameNode); if (s) out.push(s); return out }
    if (ts.isObjectBindingPattern(nameNode) || ts.isArrayBindingPattern(nameNode)) {
      for (const el of nameNode.elements) if (ts.isBindingElement(el)) declBindingSyms(el.name, out)
    }
    return out
  }
  function collectContainerDeferred(expr, fns, classes) {
    const n = unwrap(expr)
    if (!n || isTypeOnly(n)) return
    if (ts.isFunctionExpression(n) || ts.isArrowFunction(n)) { fns.push(n); return }
    if (ts.isClassExpression(n)) { classes.push(n); return }
    if (ts.isObjectLiteralExpression(n)) {
      for (const p of n.properties) {
        if (ts.isPropertyAssignment(p)) collectContainerDeferred(p.initializer, fns, classes)
        else if (ts.isSpreadAssignment(p)) collectContainerDeferred(p.expression, fns, classes)
        else if (ts.isMethodDeclaration(p)) fns.push(p)
      }
      return
    }
    if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.CommaToken) {
      collectContainerDeferred(n.right, fns, classes); return
    }
    if (ts.isArrayLiteralExpression(n)) {
      for (const el of n.elements) collectContainerDeferred(ts.isSpreadElement(el) ? el.expression : el, fns, classes)
      return
    }
    if (ts.isConditionalExpression(n)) {
      collectContainerDeferred(n.whenTrue, fns, classes); collectContainerDeferred(n.whenFalse, fns, classes); return
    }
    if (ts.isJsxElement(n) || ts.isJsxFragment(n)) {
      if (ts.isJsxElement(n)) for (const a of n.openingElement.attributes.properties) {
        if (ts.isJsxAttribute(a) && a.initializer && ts.isJsxExpression(a.initializer)) collectContainerDeferred(a.initializer.expression, fns, classes)
      }
      for (const ch of n.children) collectContainerDeferred(ts.isJsxExpression(ch) ? ch.expression : ch, fns, classes)
      return
    }
    if (ts.isJsxSelfClosingElement(n)) {
      for (const a of n.attributes.properties) {
        if (ts.isJsxAttribute(a) && a.initializer && ts.isJsxExpression(a.initializer)) collectContainerDeferred(a.initializer.expression, fns, classes)
      }
    }
  }
  ;(function index(n) {
    if (ts.isGetAccessorDeclaration(n) || ts.isSetAccessorDeclaration(n)) {
      addViolation('accessor-declaration')
    }
    if (ts.isFunctionDeclaration(n) && n.name && n.body) {
      const s = symbolAt(n.name); register(s, n, 'function', null)
      if (s) {
        if (isExported(n)) exportedSyms.add(s)
        if ((s.declarations?.length ?? 0) > 1) {
          const arr = redeclaredFns.get(s) ?? []; arr.push(n); redeclaredFns.set(s, arr)
          if (isExported(n)) addViolation('redeclared-function')
        } else if (!isExported(n)) deferredFn.set(s, n)
      }
    } else if (ts.isClassDeclaration(n) && n.name) {
      const s = symbolAt(n.name); register(s, n, 'class', null)
      if (s && isExported(n)) exportedSyms.add(s)
      if (s && !isExported(n) && (s.declarations?.length ?? 0) === 1) deferredClass.set(s, n)
    } else if (ts.isVariableDeclaration(n)) {
      const list = n.parent
      const isConst = !!(list && ts.isVariableDeclarationList(list) && (list.flags & ts.NodeFlags.Const))
      const isLet = !!(list && ts.isVariableDeclarationList(list) && (list.flags & ts.NodeFlags.Let))
      const stmt = list?.parent, exp = !!(stmt && ts.isVariableStatement(stmt) && isExported(stmt))
      const init = n.initializer ? unwrap(n.initializer) : null
      let deferredSingle = false
      if (ts.isIdentifier(n.name)) {
        const s = symbolAt(n.name)
        register(s, n, isConst ? 'const' : isLet ? 'let' : 'var',
          isConst && init && ts.isObjectLiteralExpression(init) ? init : null)
        if (s && exp) exportedSyms.add(s)
        if (s && init && (s.declarations?.length ?? 0) === 1 && !exp) {
          const comp = unwrapCompFn(init)
          if (ts.isFunctionExpression(comp) || ts.isArrowFunction(comp)) { deferredFn.set(s, comp); deferredSingle = true }
          else if (ts.isClassExpression(init)) { deferredClass.set(s, init); deferredSingle = true }
        }
      } else {
        for (const bs of declBindingSyms(n.name)) {
          register(bs, n, isConst ? 'const' : isLet ? 'let' : 'var', null)
          if (exp) exportedSyms.add(bs)
        }
      }
      if (!deferredSingle && init && !exp) {
        const bsyms = declBindingSyms(n.name)
        if (bsyms.length > 0) {
          const fns = [], classes = []
          collectContainerDeferred(init, fns, classes)
          if (fns.length || classes.length) {
            const entry = { decl: n, fns, classes }
            for (const f of fns) deferredContainerNodes.add(f)
            for (const c of classes) deferredContainerNodes.add(c)
            for (const bs of bsyms) {
              const arr = deferredContainerBySym.get(bs) ?? []; arr.push(entry); deferredContainerBySym.set(bs, arr)
            }
          }
        }
      }
    }
    ts.forEachChild(n, index)
  })(source)

  // 2. Unified dead-code-pruned walker + worklist reachability
  const deferredNodes = new Set([...deferredFn.values(), ...deferredClass.values(), ...deferredContainerNodes])
  const activated = new Set(), activatedContainers = new Set(), referencedSyms = new Set(), worklist = [], reachableBodies = []
  const activate = sym => {
    if (!sym) return
    referencedSyms.add(sym)
    if (redeclaredFns.has(sym)) { addViolation('redeclared-function'); return }
    if (activated.has(sym)) return
    activated.add(sym)
    if (deferredFn.has(sym)) worklist.push({ kind: 'fn', node: deferredFn.get(sym) })
    else if (deferredClass.has(sym)) worklist.push({ kind: 'class', node: deferredClass.get(sym) })
    for (const entry of deferredContainerBySym.get(sym) ?? []) {
      if (activatedContainers.has(entry.decl)) continue
      activatedContainers.add(entry.decl)
      for (const f of entry.fns) worklist.push({ kind: 'fn', node: f })
      for (const c of entry.classes) worklist.push({ kind: 'class', node: c })
    }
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
  function walkClass(cls, imm, cb, skipSet) {
    if (imm) {
      for (const cl of cls.heritageClauses ?? [])
        if (cl.token === ts.SyntaxKind.ExtendsKeyword) for (const t of cl.types) walkNode(t.expression, cb, skipSet)
    }
    for (const m of cls.members) {
      const isStatic = !!(ts.getCombinedModifierFlags(m) & ts.ModifierFlags.Static)
      if (imm) {
        if (m.name && ts.isComputedPropertyName(m.name)) walkNode(m.name.expression, cb, skipSet)
        if (ts.isClassStaticBlockDeclaration(m)) walkStmts(m.body.statements, cb, skipSet)
        else if (ts.isPropertyDeclaration(m) && isStatic && m.initializer) walkNode(m.initializer, cb, skipSet)
      } else if (!ts.isClassStaticBlockDeclaration(m) && !(ts.isPropertyDeclaration(m) && isStatic)) {
        if (ts.isConstructorDeclaration(m) || ts.isMethodDeclaration(m)
            || ts.isGetAccessorDeclaration(m) || ts.isSetAccessorDeclaration(m)) walkFn(m, cb, skipSet)
        else if (ts.isPropertyDeclaration(m) && m.initializer) walkNode(m.initializer, cb, skipSet)
      }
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
    if (ts.isBinaryExpression(e) && e.operatorToken.kind === ts.SyntaxKind.CommaToken) {
      walkNode(e.left, cb, skipSet); walkVoidOperand(e.right, cb, skipSet); return
    }
    if (ts.isIdentifier(e) || ts.isFunctionExpression(e) || ts.isArrowFunction(e)) return
    if (ts.isClassExpression(e)) { walkClass(e, true, cb, skipSet); return }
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
    if (!allStaticBefore) {
      for (const cl of clauses) walkNode(cl, cb, skipSet)
      return
    }
    const start = matchIdx >= 0 ? matchIdx : defaultIdx
    if (start < 0) return
    for (let i = start; i < clauses.length; i++) {
      walkStmts(clauses[i].statements, cb, skipSet)
      if (clauses[i].statements.some(s => isTerminator(s, isAmbient))) break
    }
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
      walkNode(n.expression, cb, skipSet); walkNode(n.thenStatement, cb, skipSet)
      if (n.elseStatement) walkNode(n.elseStatement, cb, skipSet); return
    }
    if (ts.isWhileStatement(n)) {
      if (staticBool(n.expression, isAmbient) === false) return
      walkNode(n.expression, cb, skipSet); walkNode(n.statement, cb, skipSet); return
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
      if (e && (ts.isFunctionExpression(e) || ts.isArrowFunction(e))) return
      if (e && ts.isClassExpression(e)) { walkClass(e, true, cb, skipSet); return }
    }
    if (ts.isForOfStatement(n)) {
      const e = unwrap(n.expression)
      if (e && ts.isArrayLiteralExpression(e) && e.elements.length === 0) return
    }
    if (ts.isSwitchStatement(n)) { walkSwitch(n, cb, skipSet); return }
    if (ts.isConditionalExpression(n)) {
      const c = staticBool(n.condition, isAmbient)
      if (c === true) { walkNode(n.whenTrue, cb, skipSet); return }
      if (c === false) { walkNode(n.whenFalse, cb, skipSet); return }
      walkNode(n.condition, cb, skipSet); walkNode(n.whenTrue, cb, skipSet); walkNode(n.whenFalse, cb, skipSet); return
    }
    if (ts.isBinaryExpression(n)) {
      const op = n.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken && staticBool(n.left, isAmbient) === false) return
      if (op === ts.SyntaxKind.BarBarToken && staticBool(n.left, isAmbient) === true) return
      if (op === ts.SyntaxKind.QuestionQuestionToken) {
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
    if (ts.isClassDeclaration(n)) {
      walkClass(n, true, cb, skipSet)
      if (!(n.name && deferredClass.get(symbolAt(n.name)) === n)) walkClass(n, false, cb, skipSet); return
    }
    if (ts.isVariableDeclaration(n)) {
      const s = ts.isIdentifier(n.name) ? symbolAt(n.name) : null
      if (n.initializer) {
        const init = unwrap(n.initializer), comp = unwrapCompFn(init)
        if (s && deferredFn.get(s) === comp) return
        if (s && deferredClass.get(s) === init) { walkClass(init, true, cb, skipSet); return }
        walkNode(n.initializer, cb, skipSet)
      }
      if (!ts.isIdentifier(n.name)) walkNode(n.name, cb, skipSet); return
    }
    if ((ts.isMethodDeclaration(n) || ts.isGetAccessorDeclaration(n) || ts.isSetAccessorDeclaration(n))
        && n.parent && ts.isObjectLiteralExpression(n.parent)) {
      if (!deferredNodes.has(n)) walkFn(n, cb, skipSet); return
    }
    if (ts.isFunctionExpression(n) || ts.isArrowFunction(n)) { if (!deferredNodes.has(n)) walkFn(n, cb, skipSet); return }
    if (ts.isClassExpression(n)) { walkClass(n, true, cb, skipSet); if (!deferredNodes.has(n)) walkClass(n, false, cb, skipSet); return }
    if (ts.isVoidExpression(n)) { walkVoidOperand(n.expression, cb, skipSet); return }
    if (ts.isTypeOfExpression(n) && ts.isIdentifier(unwrap(n.expression))) return
    ts.forEachChild(n, ch => walkNode(ch, cb, skipSet))
  }
  function isValueRef(n) {
    if (!ts.isIdentifier(n) || isTypeOnly(n) || isVoidOrTypeofIdent(n)) return false
    const p = n.parent
    if (!p) return false
    if ((ts.isVariableDeclaration(p) || ts.isFunctionDeclaration(p) || ts.isClassDeclaration(p)
        || ts.isParameter(p) || ts.isBindingElement(p) || ts.isImportClause(p)
        || ts.isImportSpecifier(p) || ts.isNamespaceImport(p)) && p.name === n) return false
    if ((ts.isPropertyAccessExpression(p) || ts.isPropertyAssignment(p) || ts.isJsxAttribute(p)) && p.name === n) return false
    if (ts.isJsxClosingElement(p) && p.tagName === n) return false
    if ((ts.isLabeledStatement(p) || ts.isBreakStatement(p) || ts.isContinueStatement(p)) && p.label === n) return false
    return true
  }
  const noteRef = n => {
    if (ts.isShorthandPropertyAssignment(n)) activate(checker.getShorthandAssignmentValueSymbol(n))
    else if (isValueRef(n)) activate(symbolAt(n))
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
  }
  while (worklist.length > 0) {
    const item = worklist.pop(); reachableBodies.push(item)
    if (item.kind === 'fn') walkFn(item.node, noteRef)
    else if (item.kind === 'class') walkClass(item.node, false, noteRef)
    else ts.forEachChild(item.node, ch => walkNode(ch, noteRef))
  }
  const visitReachable = (cb, skipSet) => {
    for (const item of reachableBodies) {
      if (item.kind === 'node') walkNode(item.node, cb, skipSet)
      else if (item.kind === 'fn') walkFn(item.node, cb, skipSet)
      else if (item.kind === 'class') walkClass(item.node, false, cb, skipSet)
      else ts.forEachChild(item.node, ch => walkNode(ch, cb, skipSet))
    }
  }

  // 3. Mutation, reassignment, shadowing, and object-escape scan
  const reassigned = new Set(), mutated = new Set(), escapedObj = new Set()
  const isConsoleReadImport = s => {
    if (!s || s.declarations?.length !== 1) return false
    const d = s.declarations[0]
    return ts.isImportSpecifier(d) && !d.isTypeOnly && !d.parent?.parent?.isTypeOnly && (d.propertyName ?? d.name).text === 'useConsoleRead'
  }
  const isConsoleReadDef = s => !!(s && s.declarations?.length === 1
    && ts.isFunctionDeclaration(s.declarations[0]) && isExported(s.declarations[0]) && s.declarations[0].name?.text === 'useConsoleRead')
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
    if (ts.isIdentifier(n) && names.has(n.text)) return isAmbient(n) || isReactImport(symbolAt(n), names)
    if (ts.isPropertyAccessExpression(n) && names.has(n.name.text) && ts.isIdentifier(n.expression)) {
      const s = symbolAt(n.expression)
      if (!s?.declarations?.length) return n.expression.text === 'React'
      if (s.declarations.length !== 1) return false
      const d = s.declarations[0], cl = ts.isNamespaceImport(d) ? d.parent : d
      return ts.isImportClause(cl) && !cl.isTypeOnly && cl.parent?.moduleSpecifier?.text === 'react'
    }
    return false
  }
  function isGlobalHost(expr) {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n)) return GLOBAL_HOSTS.has(n.text) && isAmbient(n)
    if (ts.isPropertyAccessExpression(n) && GLOBAL_HOSTS.has(n.name.text)) return isGlobalHost(n.expression)
    if (ts.isElementAccessExpression(n) && ts.isStringLiteral(n.argumentExpression)
        && GLOBAL_HOSTS.has(n.argumentExpression.text)) return isGlobalHost(n.expression)
    return false
  }
  function isSafeObjUse(id) {
    const c = unwrapUp(id), p = c.parent
    if (!p) return false
    if (ts.isJsxSpreadAttribute(p) && p.expression === c) return true
    if ((ts.isPropertyAccessExpression(p) || ts.isElementAccessExpression(p)) && p.expression === c) {
      const pu = unwrapUp(p), gp = pu.parent
      return !gp || !((ts.isCallExpression(gp) && gp.expression === pu)
        || (ts.isTaggedTemplateExpression(gp) && gp.tag === pu)
        || (ts.isDeleteExpression(gp) && gp.expression === pu)
        || ((ts.isPrefixUnaryExpression(gp) || ts.isPostfixUnaryExpression(gp))
            && (gp.operator === ts.SyntaxKind.PlusPlusToken || gp.operator === ts.SyntaxKind.MinusMinusToken))
        || (ts.isBinaryExpression(gp) && isAssignOp(gp.operatorToken.kind) && gp.left === pu))
    }
    return false
  }
  for (const [s, info] of symInfo) {
    if (info.objLit?.properties.some(p => (!ts.isPropertyAssignment(p) && !ts.isShorthandPropertyAssignment(p))
        || (p.name && ts.isComputedPropertyName(p.name)))) escapedObj.add(s)
  }
  visitReachable(n => {
    if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
      const lhs = unwrap(n.left)
      if (lhs && (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))) {
        const key = ts.isPropertyAccessExpression(lhs) ? lhs.name.text
          : (ts.isStringLiteral(lhs.argumentExpression) ? lhs.argumentExpression.text : null)
        if (isGlobalHost(lhs.expression) && key === 'fetch') addViolation('mutated-fetch')
      }
      collectWrites(n.left, checker, reassigned, mutated)
    } else if ((ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n))
        && (n.operator === ts.SyntaxKind.PlusPlusToken || n.operator === ts.SyntaxKind.MinusMinusToken)) {
      collectWrites(n.operand, checker, reassigned, mutated)
    } else if (ts.isDeleteExpression(n)) {
      const r = rootIdent(n.expression); if (r) { const s = symbolAt(r); if (s) mutated.add(s) }
    } else if ((ts.isForInStatement(n) || ts.isForOfStatement(n)) && !ts.isVariableDeclarationList(n.initializer)) {
      collectWrites(n.initializer, checker, reassigned, mutated)
    } else if (ts.isShorthandPropertyAssignment(n)) {
      const s = checker.getShorthandAssignmentValueSymbol(n); if (s && symInfo.get(s)?.objLit) escapedObj.add(s)
    } else if (isValueRef(n)) {
      const s = symbolAt(n)
      if (n.text === 'fetch' && !isAmbient(n)) addViolation('shadowed-fetch')
      if (n.text === 'useConsoleRead' && !isAmbient(n) && !isConsoleReadImport(s) && !isConsoleReadDef(s)) addViolation('shadowed-useConsoleRead')
      if (s && (symInfo.get(s)?.objLit || s.declarations?.some(d => ts.isParameter(d))) && !isSafeObjUse(n)) escapedObj.add(s)
    }
  })

  const isCleanSym = s => { const i = symInfo.get(s); return !!(i && !i.redeclared && !i.condVar && !reassigned.has(s)) }
  const isCleanObj = s => isCleanSym(s) && !!symInfo.get(s)?.objLit && !mutated.has(s) && !escapedObj.has(s)
  function isGlobalFetch(expr) {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n) && n.text === 'fetch' && isAmbient(n)) return true
    if ((ts.isPropertyAccessExpression(n) && n.name.text === 'fetch')
        || (ts.isElementAccessExpression(n) && ts.isStringLiteral(n.argumentExpression) && n.argumentExpression.text === 'fetch')) {
      return isGlobalHost(n.expression)
    }
    return false
  }
  function isConsoleReadCallee(expr) {
    const n = unwrap(expr)
    if (!n) return false
    if (ts.isIdentifier(n)) { const s = symbolAt(n); return !isAmbient(n) ? isConsoleReadImport(s) : n.text === 'useConsoleRead' }
    if (ts.isPropertyAccessExpression(n) && n.name.text === 'useConsoleRead' && ts.isIdentifier(n.expression)) {
      const s = symbolAt(n.expression); return !!(s?.declarations?.length === 1 && ts.isNamespaceImport(s.declarations[0]))
    }
    return false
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
      if (p.name && ts.isComputedPropertyName(p.name)) return { expr: null, tainted: true }
      if (propKey(p.name) !== key) continue
      if (ts.isPropertyAssignment(p)) found = p.initializer
      else if (ts.isShorthandPropertyAssignment(p)) found = p
      else return { expr: null, tainted: true }
    }
    return { expr: found, tainted: false }
  }
  function resolveSymStrings(s, visiting) {
    if (!s || !s.declarations?.length) return { values: [], unverifiable: 'unresolved-identifier' }
    if (visiting.has(s)) return { values: [], unverifiable: 'cyclic-binding' }
    const info = symInfo.get(s)
    if (!info) return { values: [], unverifiable: 'dynamic-identifier' }
    if (info.redeclared || info.condVar || reassigned.has(s) || mutated.has(s)) return { values: [], unverifiable: 'reassigned-binding' }
    if (ts.isVariableDeclaration(info.decl) && info.decl.initializer) {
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
        } else {
          const se = unwrap(sp.expression)
          if (se && ((ts.isBinaryExpression(se) && se.operatorToken.kind === ts.SyntaxKind.PlusToken)
              || ts.isTemplateExpression(se) || ts.isConditionalExpression(se))) {
            return { values: [], unverifiable: 'dynamic-path-segment' }
          }
          acc = acc.map(p => p + '{}' + sp.literal.text)
        }
      }
      return { values: acc, unverifiable: null }
    }
    if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken) {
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
    if (!n || n.kind === ts.SyntaxKind.NullKeyword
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

  // 4. Fixed-point summary for aliases, tainted callables, helpers, and components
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
    return enclosingFnsOf(up.parent).some(ef => ts.isFunctionDeclaration(ef) && isExported(ef) && ef.name?.text === 'useConsoleRead')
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
        if (s && !reassigned.has(s) && !mutated.has(s)) {
          positional.set(s, { index: idx, defaultExpr: p.initializer ?? null })
          if (idx === 0 && !escapedObj.has(s)) propsObjSym = s
        }
      } else if (idx === 0 && ts.isObjectBindingPattern(p.name)) {
        for (const el of p.name.elements) {
          if (el.dotDotDotToken || !ts.isIdentifier(el.name)) continue
          const pn = propKey(el.propertyName ?? el.name), s = symbolAt(el.name)
          if (pn && s && !reassigned.has(s) && !mutated.has(s)) props.set(s, { propName: pn, defaultExpr: el.initializer ?? null })
        }
      }
    })
    const res = { positional, props, propsObjSym }
    paramBindingCache.set(fn, res); return res
  }
  function compAcceptsHelperProp(targetFn, attrName) {
    if (!targetFn || !targetFn.parameters.length) return false
    const p0 = targetFn.parameters[0]
    if (p0.dotDotDotToken || !ts.isObjectBindingPattern(p0.name)) return false
    if (p0.name.elements.some(el => el.dotDotDotToken)) return false
    for (const el of p0.name.elements) {
      if (!ts.isIdentifier(el.name) || el.initializer) continue
      if (propKey(el.propertyName ?? el.name) !== attrName) continue
      const s = symbolAt(el.name)
      return !!(s && !reassigned.has(s) && !mutated.has(s))
    }
    return false
  }
  function matchEnclosingParam(expr, node) {
    const n = unwrap(expr)
    if (!n) return null
    for (const fn of enclosingFnsOf(node)) {
      if (!isParameterizableFn(fn) || skippedTaintedFns.has(fn)) continue
      const fnSym = symOfFn(fn), b = paramBindingOf(fn)
      if (ts.isIdentifier(n)) {
        const s = symbolAt(n)
        if (s && b.positional.has(s)) return { fn, fnSym, kind: 'param', ...b.positional.get(s) }
        if (s && b.props.has(s)) return { fn, fnSym, kind: 'prop', ...b.props.get(s) }
      } else if (ts.isPropertyAccessExpression(n) && b.propsObjSym) {
        const base = unwrap(n.expression)
        if (ts.isIdentifier(base) && symbolAt(base) === b.propsObjSym) return { fn, fnSym, kind: 'prop', propName: n.name.text, defaultExpr: null }
      }
    }
    return null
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
    if (ts.isVariableDeclaration(info.decl) && info.decl.initializer) {
      const c = unwrapCompFn(info.decl.initializer)
      if (ts.isFunctionExpression(c) || ts.isArrowFunction(c)) return c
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
    return (ts.isFunctionExpression(n) || ts.isArrowFunction(n)) && astHasFetch(n)
  }

  function mergeList(list, keyFn, item) {
    const k = keyFn(item), prev = list.find(e => keyFn(e) === k)
    if (!prev) { list.push({ ...item, methods: [...item.methods] }); return true }
    let ch = false
    for (const m of item.methods) if (!prev.methods.includes(m)) { prev.methods.push(m); ch = true }
    return ch
  }

  let converged = false
  for (let iter = 0; iter < 8; iter++) {
    let changed = false
    // Transitive fetchesAny + taint any reassigned/redeclared function or component touching fetch (#5, #6, R2-2)
    for (const [s, info] of symInfo) {
      const dirty = reassigned.has(s) || info.redeclared || info.condVar
      for (const d of s.declarations ?? []) {
        let fnNode = null, hits = false
        if (ts.isFunctionDeclaration(d)) { fnNode = d; hits = astHasFetch(d) }
        else if (ts.isVariableDeclaration(d) && d.initializer) {
          const init = unwrap(d.initializer), c = unwrapCompFn(init)
          if (ts.isFunctionExpression(c) || ts.isArrowFunction(c)) { fnNode = c; hits = astHasFetch(c) }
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
    visitReachable(n => {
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
          if (ts.isFunctionExpression(init) || ts.isArrowFunction(init)) skippedTaintedFns.add(init)
        }
      } else if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
        const lhs = unwrap(n.left), s = ts.isIdentifier(lhs) ? symbolAt(lhs) : null
        if (s && (mentionsCallable(n.right) || fetchAliases.has(s) || readHooks.has(s) || helperInfo.has(s))) {
          if (!taintedCallables.has(s)) { taintedCallables.add(s); changed = true }
          const rhs = unwrap(n.right)
          if (rhs && (ts.isFunctionExpression(rhs) || ts.isArrowFunction(rhs))) skippedTaintedFns.add(rhs)
        }
      } else if (ts.isCallExpression(n)) {
        const c = unwrap(n.expression), cs = ts.isIdentifier(c) ? symbolAt(c) : null
        if (isGlobalFetch(c) || (cs && fetchAliases.has(cs))) {
          const meth = resolveMethods(n.arguments[1])
          if (!meth.unverifiable) recordFlow(matchEnclosingParam(n.arguments[0], n), meth.methods)
        } else if (cs && readHooks.has(cs)) recordFlow(matchEnclosingParam(n.arguments[0], n), ['GET'])
        else if (cs && helperInfo.has(cs)) {
          for (const up of helperInfo.get(cs).urlParams) recordFlow(matchEnclosingParam(n.arguments[up.index], n), up.methods)
        } else {
          const ph = findHelperProp(c, n)
          if (ph && ph !== 'tainted') recordFlow(matchEnclosingParam(n.arguments[ph.index], n), ph.methods)
        }
      } else if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) {
        if (n.tagName.text === 'a') {
          for (const a of n.attributes.properties)
            if (ts.isJsxAttribute(a) && a.name.text === 'href' && a.initializer && ts.isJsxExpression(a.initializer))
              recordFlow(matchEnclosingParam(a.initializer.expression, n), ['GET'])
        } else {
          const cs = symbolAt(n.tagName), targetFn = resolveCompFn(cs), hi = cs ? helperInfo.get(cs) : null
          const hasSpread = n.attributes.properties.some(a => ts.isJsxSpreadAttribute(a))
          if (hasSpread && targetFn && compHelperProps.has(targetFn)) {
            const m = compHelperProps.get(targetFn)
            for (const [k, v] of m) if (v !== 'tainted') { m.set(k, 'tainted'); changed = true }
          }
          for (const a of n.attributes.properties) {
            if (!ts.isJsxAttribute(a) || !a.initializer || !ts.isJsxExpression(a.initializer)) continue
            const expr = a.initializer.expression
            if (hi?.propFetches?.length) {
              const pf = hi.propFetches.find(p => p.propName === a.name.text)
              if (pf) recordFlow(matchEnclosingParam(expr, n), pf.methods)
            }
            if (targetFn && /^[A-Z]/.test(n.tagName.text) && compAcceptsHelperProp(targetFn, a.name.text)) {
              const ue = unwrap(expr), es = ue && ts.isIdentifier(ue) ? symbolAt(ue) : null
              const ehi = es ? helperInfo.get(es) : null
              // Only clean readHook or single-urlParam helper with zero propFetches may pass as a JSX prop (R2-1).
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
  function emitUrls(methods, res, node, allowExt = false, slashOnly = false) {
    if (isInsideParamDefault(node)) { addViolation('fetch-in-param-default'); return }
    if (res.unverifiable) { addViolation(res.unverifiable); return }
    for (const raw of res.values) {
      const clean = raw.split(/[?#]/)[0]
      if (slashOnly) { if (raw.startsWith('/')) for (const m of methods) calls.push([m, clean]); continue }
      if (allowExt && /^https?:\/\//i.test(raw)) continue
      for (const m of methods) calls.push([m, clean])
    }
  }
  function isUnrenderedJsx(n) {
    let cur = unwrapUp(ts.isJsxOpeningElement(n) ? n.parent : n)
    while (cur.parent) {
      const p = cur.parent
      if ((ts.isExpressionStatement(p) || ts.isVoidExpression(p)) && p.expression === cur) return true
      if (ts.isVariableDeclaration(p) && p.initializer === cur) {
        const bsyms = declBindingSyms(p.name)
        return bsyms.length > 0 && bsyms.every(s => !exportedSyms.has(s) && !referencedSyms.has(s))
      }
      if (ts.isArrayLiteralExpression(p) || ts.isObjectLiteralExpression(p) || ts.isPropertyAssignment(p)
          || ts.isJsxFragment(p) || ts.isJsxElement(p) || ts.isJsxExpression(p) || isWrap(p)) {
        cur = unwrapUp(p); continue
      }
      break
    }
    return false
  }
  function isAllowedCallableUse(node, isRawFetch, isHelperProp = false, canPassJsxProp = false) {
    const c = unwrapUp(node), p = c.parent
    if (!p) return false
    if (ts.isCallExpression(p) && p.expression === c) return true
    if ((ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p)) && p.tagName === c) return true
    if (!isHelperProp && ts.isVariableDeclaration(p) && p.initializer === c && ts.isIdentifier(p.name)) return true
    if (ts.isBinaryExpression(p) && isAssignOp(p.operatorToken.kind) && p.left === c && ts.isIdentifier(c)) return true
    if (ts.isArrayLiteralExpression(p) && p.parent && ts.isCallExpression(p.parent) && p.parent.arguments[1] === p) {
      if (isReactHook(p.parent.expression, REACT_DEPS_HOOKS)) return true
    }
    if (!isRawFetch && canPassJsxProp && ts.isJsxExpression(p) && p.parent && ts.isJsxAttribute(p.parent)) {
      const jsx = p.parent.parent?.parent
      if (jsx && (ts.isJsxOpeningElement(jsx) || ts.isJsxSelfClosingElement(jsx)) && ts.isIdentifier(jsx.tagName)) {
        const targetFn = resolveCompFn(symbolAt(jsx.tagName))
        if (compAcceptsHelperProp(targetFn, p.parent.name.text)) return true
      }
    }
    return false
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
        tainted = false
        expr = a.initializer ? (ts.isStringLiteral(a.initializer) ? a.initializer
          : (ts.isJsxExpression(a.initializer) ? a.initializer.expression : null)) : null
      }
    }
    return { expr, tainted }
  }
  function emitPropFetchesFromArg0(propFetches, arg0, callNode) {
    if (isInsideParamDefault(callNode)) { addViolation('fetch-in-param-default'); return }
    for (const pf of propFetches) {
      if (!arg0) {
        if (pf.defaultExpr) emitUrls(pf.methods, resolveStrings(pf.defaultExpr), callNode, true)
        else addViolation('missing-helper-url')
        continue
      }
      const u = unwrap(arg0)
      const objLit = u && ts.isObjectLiteralExpression(u) ? u
        : (u && ts.isIdentifier(u) && isCleanObj(symbolAt(u)) ? symInfo.get(symbolAt(u)).objLit : null)
      if (!objLit) { addViolation('dynamic-helper-props'); continue }
      const { expr, tainted } = readObjProp(objLit, pf.propName)
      if (tainted) addViolation('tainted-helper-props')
      else if (expr) { if (!matchEnclosingParam(expr, callNode)) emitUrls(pf.methods, resolveStrings(expr), callNode, true) }
      else if (pf.defaultExpr) emitUrls(pf.methods, resolveStrings(pf.defaultExpr), callNode, true)
      else addViolation('missing-helper-url')
    }
  }
  function checkGlobalHostUse(node) {
    const up = unwrapUp(node), p = up.parent
    if (!p) { addViolation('escaped-global-host'); return }
    if (ts.isPropertyAccessExpression(p) && p.expression === up) {
      if (p.name.text === 'eval' || p.name.text === 'Function') addViolation('dynamic-eval')
      return
    }
    if (ts.isElementAccessExpression(p) && p.expression === up && ts.isStringLiteral(p.argumentExpression)) {
      if (p.argumentExpression.text === 'eval' || p.argumentExpression.text === 'Function') addViolation('dynamic-eval')
      return
    }
    addViolation('escaped-global-host')
  }

  visitReachable(n => {
    if (skippedTaintedFns.has(n)) { addViolation('reassigned-callable'); return }
    if (ts.isCallExpression(n)) {
      const c = unwrap(n.expression), cs = ts.isIdentifier(c) ? symbolAt(c) : null
      if (isConsoleReadCallee(c)) {
        const up = unwrapUp(n), p = up.parent
        const directCall = !!(p && ts.isCallExpression(p) && p.expression === up)
        const cleanBind = !!(p && ts.isVariableDeclaration(p) && p.initializer === up && ts.isIdentifier(p.name)
          && isCleanSym(symbolAt(p.name)) && symInfo.get(symbolAt(p.name))?.kind === 'const')
        if (!directCall && !cleanBind) addViolation('escaped-useConsoleRead')
      }
      if (cs && taintedCallables.has(cs)) { addViolation('reassigned-callable'); return }
      if (isGlobalFetch(c) || (cs && fetchAliases.has(cs))) {
        const meth = resolveMethods(n.arguments[1])
        if (meth.unverifiable) addViolation(meth.unverifiable)
        else if (!n.arguments[0]) addViolation('missing-fetch-url')
        else if (!matchEnclosingParam(n.arguments[0], n)) emitUrls(meth.methods, resolveStrings(n.arguments[0]), n, true)
      } else if ((cs && readHooks.has(cs)) || (ts.isCallExpression(c) && isConsoleReadCallee(c.expression))) {
        if (!n.arguments[0]) addViolation('missing-read-url')
        else if (!matchEnclosingParam(n.arguments[0], n)) emitUrls(['GET'], resolveStrings(n.arguments[0]), n, true)
      } else if (cs && helperInfo.has(cs)) {
        const hi = helperInfo.get(cs)
        for (const up of hi.urlParams) {
          const arg = n.arguments[up.index] ?? up.defaultExpr
          if (!arg) addViolation('missing-helper-url')
          else if (!matchEnclosingParam(arg, n)) emitUrls(up.methods, resolveStrings(arg), n, true)
        }
        if (hi.propFetches.length) emitPropFetchesFromArg0(hi.propFetches, n.arguments[0], n)
      } else if (ts.isFunctionExpression(c) || ts.isArrowFunction(c)) {
        const hi = helperInfo.get(c)
        if (hi) {
          for (const up of hi.urlParams) {
            const arg = n.arguments[up.index] ?? up.defaultExpr
            if (!arg) addViolation('missing-helper-url')
            else if (!matchEnclosingParam(arg, n)) emitUrls(up.methods, resolveStrings(arg), n, true)
          }
          if (hi.propFetches.length) emitPropFetchesFromArg0(hi.propFetches, n.arguments[0], n)
        }
      } else {
        const ph = findHelperProp(c, n)
        if (ph === 'tainted') addViolation('tainted-helper-prop')
        else if (ph) {
          const arg = n.arguments[ph.index]
          if (!arg) addViolation('missing-helper-url')
          else if (!matchEnclosingParam(arg, n)) emitUrls(ph.methods, resolveStrings(arg), n, true)
        }
      }
    } else if (ts.isTaggedTemplateExpression(n)) {
      const t = unwrap(n.tag), tsSym = ts.isIdentifier(t) ? symbolAt(t) : null
      if (isGlobalFetch(t) || (tsSym && (fetchAliases.has(tsSym) || readHooks.has(tsSym)
          || helperInfo.has(tsSym) || taintedCallables.has(tsSym)))) addViolation('tagged-template-call')
    } else if ((ts.isPropertyAccessExpression(n) && n.name.text === 'constructor')
        || (ts.isElementAccessExpression(n) && resolveStrings(n.argumentExpression).values.includes('constructor'))) {
      addViolation('dynamic-eval')
    } else if ((ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n)) && isGlobalFetch(n)) {
      if (!isAllowedCallableUse(n, true)) addViolation('escaped-callable')
    } else if (ts.isPropertyAccessExpression(n) && isConsoleReadCallee(n)) {
      const up = unwrapUp(n)
      if (!(up.parent && ts.isCallExpression(up.parent) && up.parent.expression === up)) addViolation('escaped-callable')
    } else if ((ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n)) && isGlobalHost(n)) {
      checkGlobalHostUse(n)
    } else if (ts.isShorthandPropertyAssignment(n)) {
      const sv = checker.getShorthandAssignmentValueSymbol(n), nm = n.name.text
      const amb = !sv?.declarations?.length
      if ((nm === 'eval' || nm === 'Function') && amb) addViolation('dynamic-eval')
      if (GLOBAL_HOSTS.has(nm) && amb) addViolation('escaped-global-host')
      const hi = sv ? helperInfo.get(sv) : null
      const propTracked = sv && enclosingFnsOf(n).some(fn => {
        const m = compHelperProps.get(fn), bp = paramBindingOf(fn).props.get(sv)
        return !!(m && bp && m.has(bp.propName))
      })
      if ((nm === 'fetch' && amb) || isConsoleReadImport(sv) || (nm === 'useConsoleRead' && amb) || propTracked
          || (sv && (fetchAliases.has(sv) || readHooks.has(sv) || taintedCallables.has(sv)
              || (hi && (hi.urlParams.length > 0 || hi.propFetches.length > 0))))) {
        addViolation('escaped-callable')
      }
    } else if (isValueRef(n)) {
      const s = symbolAt(n)
      if ((n.text === 'eval' || n.text === 'Function') && isAmbient(n)) addViolation('dynamic-eval')
      if (n.text === 'arguments' && isAmbient(n) && enclosingFnsOf(n).some(ef => compHelperProps.has(ef))) addViolation('escaped-callable')
      if (GLOBAL_HOSTS.has(n.text) && isAmbient(n)) checkGlobalHostUse(n)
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
      if (tracked && !isAllowedCallableUse(n, isRawFetch, !!ph, canPassJsxProp)) addViolation('escaped-callable')
    } else if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) {
      if (isUnrenderedJsx(n)) return
      if (n.tagName.text === 'a') {
        const { expr, tainted } = readJsxProp(n.attributes, 'href')
        if (tainted) addViolation('tainted-spread-anchor')
        else if (expr && !matchEnclosingParam(expr, n)) emitUrls(['GET'], resolveStrings(expr), n, false, true)
      } else {
        const tagSym = symbolAt(n.tagName)
        if (tagSym && taintedCallables.has(tagSym)) addViolation('reassigned-component')
        for (const pf of helperInfo.get(tagSym)?.propFetches ?? []) {
          const { expr, tainted } = readJsxProp(n.attributes, pf.propName)
          if (tainted) addViolation('tainted-spread-props')
          else if (expr) { if (!matchEnclosingParam(expr, n)) emitUrls(pf.methods, resolveStrings(expr), n, true) }
          else if (pf.defaultExpr) emitUrls(pf.methods, resolveStrings(pf.defaultExpr), n, true)
          else addViolation('missing-url-prop')
        }
      }
    }
  }, skippedTaintedFns)

  return [...calls, ...violations]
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
