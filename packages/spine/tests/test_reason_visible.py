"""A REQUIRED REASON MUST CONTAIN A CHARACTER A HUMAN CAN SEE.

D-078 called the typed reason a *"covenant point, not a validation
nicety"*. Until 2026-08-19 every guard in this repo spelled that law
`if not reason.strip():` (server) and `reason.trim().length > 0`
(console), and **both pass a zero-width character** — U+200B, U+200D and
U+FEFF are Unicode FORMAT characters, not whitespace, so neither routine
sees them. Driven against `bc8f690`, eight console route paths took an
invisible reason:

    route          ZWSP U+200B  ZWJ U+200D  BOM U+FEFF   U+3000  "  "
    readmit        404          404         404          422     422
    withdraw       404          404         404          422     422
    approve        404          404         404          422     422
    reject         404          404         404          422     422
    resolve        404          404         404          422     422
    freeze         200          409         409          422     422
    freeze/lift    200          409         409          422     422
    correction     404          404         404          422     422

24 route×character pairs walked past the guard. The 404s are the bogus id
the driver carried — the REASON was accepted and only the id refused. The
`200` is not a bogus anything: the gravest switch in the product was
thrown and this campus really stopped sending, sealed with a reason that
renders as nothing, into a table that forbids repair.

**THIS FILE IS THE CLASS'S WITNESS, NOT ONE ROUTE'S** (§21 CLASS-EDIT).
One predicate — `packages/spine/reasons.py::has_visible_character` — now
answers the question at every site, so this drives every site: the seven
guard sites in `console_api.py` across their eight route paths, and the
act-level guards behind them that a non-route caller reaches directly.

**TWO SITES ARE NOT DRIVEN HERE AND THE ABSENCE IS DELIBERATE**, not an
oversight: `notify/compose.py::record_approval` and `notify/confession.py`'s
C1b reason still spell the old test, because both files are HELD by another
arc on this tree and an unrelated cure does not get to edit a held file.
Both sit behind a cured route, so no daylight caller reaches them with an
invisible reason; a non-route caller still can. Flagged for the arc that
owns those files. — RETIRED 2026-08-20: the hold is over and both are cured
and driven below.

**THE CLASS WIDENED, 2026-08-20 — IT WAS NEVER ONLY THE REASON.** The first
pass cured the leg the door drove: the REASON. Every one of these acts has a
second leg — the NAME — and a third class sits beside them: the
presence-of-a-secret check that decides whether the machine calls itself
configured. Swept with `ast` rather than by eye, 23 emptiness gates across
13 modules still asked the question with `.strip()` — plus a 24th leg in a
14th module, `notify/freeze.py`'s actor leg, which asked it with nothing at
all (`if not actor_ref`) on the gravest switch in the product. All 24 now
route through the one predicate, and `NoGateMayGoBackToStrip` below makes the
regrowth structurally impossible rather than a thing somebody must remember.

**AND THE STORE SAYS IT TOO, SINCE `0107`.** Until then the law had a server
half and no other: the schema spelled it `btrim(x) <> ''`, which strips ASCII
space and nothing else, so U+200B, U+FEFF, U+00AD and U+3000 all walked into
columns that forbid repair — measured on the shipped chain, including a real
`send_freeze_episodes` row carrying a reason that renders as nothing.
`spine.is_visible_text` is the SQL half of the predicate below and
`db/apply_harness.py` drives every column of the class — ten probes,
ten constraints, each refusing by its own name (three added on the belt
door's BLOCKING-2: the previously-undriven approver_ref and the two
`_reason` twins, isolated behind visible `_by` values).

Hand-run: `SPINE_TEST_WORKER=3703 python3 -m unittest
packages.spine.tests.test_reason_visible -v`.
"""
import ast
import atexit
import json
import os
import pathlib
import re
import select
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.damper import readmit_quarantined  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    compose_notice, record_approval)
from packages.spine.notify.confession import (  # noqa: E402
    mint_correction_audience)
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_notice, reject_notice, resolve_notice, withdraw_notice)
from packages.spine.notify.restore_reach import (  # noqa: E402
    resolve_restore_reach_task)
from packages.spine.protect import discharge_audience  # noqa: E402
from packages.spine.reasons import has_visible_character  # noqa: E402
from packages.spine.route.apply import override  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
SEAT = "dean-rivera"

#: Every one of these renders as NOTHING. The first three are the ones that
#: defeated `.strip()`/`.trim()`; the last two were already refused and are
#: kept so the cure is proven not to have LOST ground.
INVISIBLE = {
    "zero_width_space": "​",
    "zero_width_joiner": "‍",
    "byte_order_mark": "﻿",
    "ideographic_space": "　",
    "two_ascii_spaces": "  ",
    "mixed_invisibles": "﻿​‍　",
    "empty": "",
}

REAL = "the pump repair is confirmed by facilities"
#: **THE FICTIONAL "SECRET" FOR THE KEY-PRESENCE WITNESS.** It is one
#: zero-width space and nothing else — there is no key material here to leak,
#: on purpose: the gate this drives asks only whether the value SHOWS
#: ANYTHING, and a test that pasted a real-looking token to ask that question
#: would be putting a credential shape in the repo to prove a boolean.
FICTIONAL_INVISIBLE_KEY = "\u200b"
#: The operator's words, with an invisible character riding along. This must
#: be ACCEPTED — and stored byte for byte. A guard that quietly deleted
#: characters out of a sentence about to be sealed would be the same false
#: record by a politer route.
VISIBLE_PLUS_INVISIBLE = "the pump repair is confirmed​"


class Predicate(unittest.TestCase):
    """The shared law itself, with no route and no database around it."""

    def test_every_invisible_reason_is_refused(self):
        for name, value in INVISIBLE.items():
            with self.subTest(name):
                self.assertFalse(has_visible_character(value))

    def test_a_real_reason_passes(self):
        self.assertTrue(has_visible_character(REAL))

    def test_a_visible_reason_carrying_an_invisible_still_passes(self):
        """Refuse or accept — never rewrite. The predicate returns a bool
        and touches nothing, so the operator's words reach the seal
        unchanged."""
        self.assertTrue(has_visible_character(VISIBLE_PLUS_INVISIBLE))

    def test_none_is_refused_rather_than_raising(self):
        self.assertFalse(has_visible_character(None))

    def test_the_old_spelling_would_have_passed_three_of_them(self):
        """The defect, pinned. `.strip()` is a WHITESPACE operation and the
        format characters are not whitespace — which is exactly why this
        hole read as closed for as long as it did."""
        for name in ("zero_width_space", "zero_width_joiner",
                     "byte_order_mark", "mixed_invisibles"):
            with self.subTest(name):
                self.assertTrue(INVISIBLE[name].strip())
                self.assertFalse(has_visible_character(INVISIBLE[name]))


#: **THE ACTING-PANEL CENSUS LIVES IN `test_console_design.py`** — ONE
#: definition, shared, never two that can drift (`packages/spine/pii.py` is
#: the precedent). It lives THERE and not here because that module is a pure
#: source scan with no container, no network and no third-party import, and
#: this one imports `psycopg` and fourteen spine modules at module scope:
#: the shared rule must sit on the side that costs the other side nothing.
#: `_mask_noncode` is that module's own lexer, reused rather than re-spelled
#: — comments, strings, template literals and regex literals blanked, so no
#: tooth below can be triggered by a comment that quotes an expression, nor
#: evaded by one that hides in a string.
#: ~~`ACT_PANELS`~~ dropped from this import 2026-08-30 with the count floor
#: that was its only use here: `armed >= len(ACT_PANELS)` is gone, and a name
#: imported for a docstring is a dependency that reads as a dependency.
#: `acting_panels()` is the subject; the list itself is guarded where it
#: lives.
from packages.spine.tests.test_console_design import (  # noqa: E402
    _mask_noncode, acting_panels, panel_source as _panel_source)


_CONSOLE_WEB = pathlib.Path(__file__).resolve().parents[3] / "web"
_READ_ARMING_EXPRESSIONS = r"""
const fs = require('node:fs')
const ts = require(require.resolve('typescript', { paths: [process.cwd()] }))

const DISABLEABLE_TAGS = new Set(['button', 'input', 'select', 'textarea'])
const DISABLED_BLOCKED_EVENTS = new Set([
  'onClick', 'onClickCapture',
  'onDoubleClick', 'onDoubleClickCapture',
  'onAuxClick', 'onAuxClickCapture',
  'onMouseDown', 'onMouseDownCapture',
  'onMouseUp', 'onMouseUpCapture',
  'onPointerDown', 'onPointerDownCapture',
  'onPointerUp', 'onPointerUpCapture',
  'onTouchStart', 'onTouchStartCapture',
  'onTouchEnd', 'onTouchEndCapture',
  'onKeyDown', 'onKeyDownCapture',
  'onKeyUp', 'onKeyUpCapture',
  'onKeyPress', 'onKeyPressCapture',
  'onSubmit', 'onSubmitCapture',
  'onChange', 'onChangeCapture',
  'onInput', 'onInputCapture',
])
const DIRECT_NETWORK_CALLEES = new Set(['fetch', 'XMLHttpRequest', 'axios'])
const NETWORK_GLOBAL_OWNERS = new Set(['window', 'globalThis', 'self'])
const AXIOS_METHODS = new Set(['request', 'get', 'delete', 'head', 'options', 'post', 'put', 'patch'])
const SAFE_RENDER_HOOKS = ['useRef', 'useCallback']
const TIMER_SCHEDULERS = new Set(['setTimeout', 'setInterval', 'requestAnimationFrame'])
const FORBIDDEN_DYNAMIC_NAMES = new Set(['eval', 'Function', 'createElement', 'cloneElement', 'Proxy'])
const FORBIDDEN_DOM_METHODS = new Set([
  'removeAttribute', 'setAttribute', 'toggleAttribute',
  'removeAttributeNS', 'setAttributeNS',
  'removeAttributeNode', 'setAttributeNode', 'setAttributeNodeNS',
  'removeNamedItem', 'removeNamedItemNS',
])
const FORBIDDEN_DOM_PROPS = new Set(['attributes'])
const FORBIDDEN_DOM_QUERY_METHODS = new Set([
  'getElementById', 'getElementsByTagName', 'getElementsByClassName', 'getElementsByName',
])
const FORBIDDEN_DOCUMENT_QUERY_METHODS = new Set(['querySelector', 'querySelectorAll'])
const FORBIDDEN_DOCUMENT_SUBPROPS = new Set(['documentElement', 'forms', 'all', 'links'])
const SAFE_DOC_ELEMENT_PROPS = new Set([
  'clientHeight', 'clientWidth', 'scrollTop', 'scrollLeft',
  'offsetHeight', 'offsetWidth', 'scrollHeight', 'scrollWidth',
])
const FORBIDDEN_DOM_TRAVERSAL_PROPS = new Set([
  'firstElementChild', 'lastElementChild', 'children', 'childNodes',
  'parentElement', 'parentNode', 'nextElementSibling', 'previousElementSibling',
  'firstChild', 'lastChild', 'nextSibling', 'previousSibling',
  'closest', 'elements',
])
const FORBIDDEN_META_METHODS = new Set([
  'defineProperty', 'defineProperties',
  'getOwnPropertyDescriptor', 'getOwnPropertyDescriptors',
  'setPrototypeOf', 'getPrototypeOf',
  'constructor', '__proto__', 'prototype',
])
const FORBIDDEN_REFLECT_METHODS = new Set([
  'set', 'get', 'defineProperty', 'deleteProperty',
  'apply', 'construct', 'getOwnPropertyDescriptor',
  'setPrototypeOf', 'getPrototypeOf',
])
const STRICT_GLOBAL_ALIAS_PROPS = new Set([
  'defaultView', 'ownerDocument', 'contentWindow', 'contentDocument', 'opener',
])
const WINDOW_ONLY_ALIAS_PROPS = new Set([
  'frames', 'parent', 'top', 'window', 'self', 'globalThis',
  'document', 'navigator', 'Object', 'Reflect',
])
const ARRAY_ITER_METHODS = new Set(['map', 'flatMap', 'forEach', 'filter', 'find', 'findIndex', 'some', 'every'])
const ARRAY_REDUCE_METHODS = new Set(['reduce', 'reduceRight'])
const COERCING_BINARY_OPS = new Set([
  ts.SyntaxKind.PlusToken, ts.SyntaxKind.MinusToken, ts.SyntaxKind.AsteriskToken,
  ts.SyntaxKind.SlashToken, ts.SyntaxKind.PercentToken, ts.SyntaxKind.AsteriskAsteriskToken,
  ts.SyntaxKind.LessThanToken, ts.SyntaxKind.LessThanEqualsToken,
  ts.SyntaxKind.GreaterThanToken, ts.SyntaxKind.GreaterThanEqualsToken,
  ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.ExclamationEqualsToken,
  ts.SyntaxKind.AmpersandToken, ts.SyntaxKind.BarToken, ts.SyntaxKind.CaretToken,
  ts.SyntaxKind.LessThanLessThanToken, ts.SyntaxKind.GreaterThanGreaterThanToken,
  ts.SyntaxKind.GreaterThanGreaterThanGreaterThanToken,
  ts.SyntaxKind.InKeyword, ts.SyntaxKind.InstanceOfKeyword,
  ts.SyntaxKind.PlusEqualsToken, ts.SyntaxKind.MinusEqualsToken,
  ts.SyntaxKind.AsteriskEqualsToken, ts.SyntaxKind.SlashEqualsToken,
  ts.SyntaxKind.PercentEqualsToken, ts.SyntaxKind.AsteriskAsteriskEqualsToken,
  ts.SyntaxKind.AmpersandEqualsToken, ts.SyntaxKind.BarEqualsToken, ts.SyntaxKind.CaretEqualsToken,
  ts.SyntaxKind.LessThanLessThanEqualsToken, ts.SyntaxKind.GreaterThanGreaterThanEqualsToken,
  ts.SyntaxKind.GreaterThanGreaterThanGreaterThanEqualsToken,
])
const COERCING_PREFIX_OPS = new Set([
  ts.SyntaxKind.PlusToken, ts.SyntaxKind.MinusToken, ts.SyntaxKind.TildeToken,
  ts.SyntaxKind.PlusPlusToken, ts.SyntaxKind.MinusMinusToken,
])
const SAFE_SESSION_HOOKS = new Set([
  'useAct', 'useActed', 'useConsoleRead', 'useDraft',
  'useInFlight', 'useRefusal', 'useSeatFlag', 'useSeatSession',
])
const SAFE_IMPORT_MODULES = new Map([
  ['react', null],
  ['./reason', new Set(['hasVisibleCharacter'])],
  ['./session', new Set([
    'authEpochOf', 'tagAuthError', 'useAct', 'useActed', 'useConsoleRead',
    'useDraft', 'useInFlight', 'useRefusal', 'useSeatFlag', 'useSeatSession', 'Drafts',
  ])],
  ['./visibleText', new Set(['visibleOrFallback', 'hasGenuinelyVisibleGlyph'])],
  ['./lexicon', new Set(['sentence'])],
  ['./holdToSign', new Set([
    'useHoldToSignCeremony', 'createHoldToSignStore',
    'HOLD_MS', 'FREEZE_HOLD_MS', 'HoldToSignStore',
  ])],
])

const CEREMONY_SPREAD_TAGS = new Map([
  ['holdButtonProps', 'button'],
  ['confirmStepProps', 'div'],
  ['confirmButtonProps', 'button'],
  ['cancelButtonProps', 'button'],
])
const SAFE_CEREMONY_READ_PROPS = new Set([
  'confirming', 'holding', 'localSending', 'staleConfirm', 'status',
  'dismissStep', 'abortHold',
])

function isHoldToSignCeremonyHook(callee, symbolAt) {
  callee = unwrapExpr(callee)
  return Boolean(callee && ts.isIdentifier(callee)
    && namedImport(callee, symbolAt, './holdToSign', 'useHoldToSignCeremony'))
}

function isSafeSessionHookCall(expr, symbolAt) {
  expr = unwrapExpr(expr)
  if (!expr || !ts.isCallExpression(expr) || expr.questionDotToken) return false
  const callee = unwrapExpr(expr.expression)
  if (!callee || !ts.isIdentifier(callee)) return false
  return SAFE_SESSION_HOOKS.has(callee.text) && namedImport(callee, symbolAt, './session', callee.text)
}

function isUntrustedImportSymbol(sym) {
  const decls = sym?.declarations
  if (!decls || decls.length === 0) return false
  return decls.some(d => {
    if (ts.isImportSpecifier(d)) {
      if (d.isTypeOnly) return false
      const clause = d.parent?.parent
      if (!clause || clause.isTypeOnly) return false
      const mod = clause.parent?.moduleSpecifier?.text
      if (!mod) return true
      if (!SAFE_IMPORT_MODULES.has(mod)) return true
      const allowed = SAFE_IMPORT_MODULES.get(mod)
      if (allowed === null) return false
      const orig = (d.propertyName ?? d.name).text
      return !allowed.has(orig)
    }
    if (ts.isImportClause(d) || ts.isNamespaceImport(d)) {
      const clause = ts.isNamespaceImport(d) ? d.parent : d
      if (!clause || clause.isTypeOnly) return false
      const mod = clause.parent?.moduleSpecifier?.text
      if (!mod) return true
      return mod !== 'react'
    }
    return false
  })
}

function receiverRootSymbol(expr, refSymbol) {
  let cur = unwrapExpr(expr)
  while (cur && (ts.isPropertyAccessExpression(cur) || ts.isElementAccessExpression(cur))) {
    cur = unwrapExpr(cur.expression)
  }
  return cur && ts.isIdentifier(cur) ? refSymbol(cur) : undefined
}

function isCurrentRefExpression(expr) {
  expr = unwrapExpr(expr)
  return Boolean(expr && ts.isPropertyAccessExpression(expr) && expr.name.text === 'current')
}

function isDocumentRoot(expr) {
  let cur = unwrapExpr(expr)
  while (cur && (ts.isPropertyAccessExpression(cur) || ts.isElementAccessExpression(cur))) {
    cur = unwrapExpr(cur.expression)
  }
  return Boolean(cur && ts.isIdentifier(cur) && cur.text === 'document')
}

function isAnyReactHook(callee, symbolAt) {
  if (!callee) return false
  if (ts.isIdentifier(callee) && /^use[A-Z]/.test(callee.text)
      && namedImport(callee, symbolAt, 'react', callee.text)) return true
  if (ts.isPropertyAccessExpression(callee) && /^use[A-Z]/.test(callee.name.text)
      && isReactNamespaceOrDefault(callee.expression, symbolAt)) return true
  return false
}

function literalStringValue(node) {
  if (node && ts.isComputedPropertyName(node)) node = node.expression
  node = unwrapExpr(node)
  if (!node) return null
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return node.text
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const left = literalStringValue(node.left)
    const right = literalStringValue(node.right)
    if (left !== null && right !== null) return left + right
  }
  return null
}

function tagRootSymbol(tag, refSymbol) {
  if (ts.isIdentifier(tag)) return refSymbol(tag)
  if (ts.isPropertyAccessExpression(tag)) {
    let cur = tag
    while (ts.isPropertyAccessExpression(cur)) cur = cur.expression
    if (ts.isIdentifier(cur)) return refSymbol(cur)
  }
  return undefined
}

function isTimerScheduleCall(node, refSymbol) {
  node = unwrapExpr(node)
  if (!node || !ts.isCallExpression(node)) return false
  const callee = unwrapExpr(node.expression)
  if (!callee) return false
  if (ts.isIdentifier(callee) && TIMER_SCHEDULERS.has(callee.text) && !refSymbol(callee)) return true
  if (ts.isPropertyAccessExpression(callee) && TIMER_SCHEDULERS.has(callee.name.text)
      && ts.isIdentifier(callee.expression) && NETWORK_GLOBAL_OWNERS.has(callee.expression.text)
      && !refSymbol(callee.expression)) return true
  return false
}

function visit(node, read) {
  read(node)
  ts.forEachChild(node, child => visit(child, read))
}

function isTypeOnlyNode(node) {
  return ts.isTypeNode(node) || ts.isTypeAliasDeclaration(node)
    || ts.isInterfaceDeclaration(node) || ts.isTypeParameterDeclaration(node)
}

function visitValue(node, read, stopAtJsx = false) {
  if (!node || isTypeOnlyNode(node)) return
  if (stopAtJsx && (ts.isJsxElement(node) || ts.isJsxSelfClosingElement(node) || ts.isJsxFragment(node))) return
  if (read(node) === false) return
  ts.forEachChild(node, child => visitValue(child, read, stopAtJsx))
}

function unwrapExpr(node) {
  while (node && (ts.isParenthesizedExpression(node) || ts.isAsExpression(node)
      || ts.isNonNullExpression(node) || ts.isSatisfiesExpression(node)
      || ts.isTypeAssertionExpression(node))) {
    node = node.expression
  }
  return node
}

function isAssignmentOperator(kind) {
  return kind >= ts.SyntaxKind.FirstAssignment && kind <= ts.SyntaxKind.LastAssignment
}

function makeRefSymbol(checker) {
  return function refSymbol(node) {
    if (!node) return undefined
    if (ts.isIdentifier(node) && node.parent && ts.isShorthandPropertyAssignment(node.parent)
        && node.parent.name === node) {
      return checker.getShorthandAssignmentValueSymbol(node.parent) ?? checker.getSymbolAtLocation(node)
    }
    return checker.getSymbolAtLocation(node)
  }
}

function isValueReadIdentifier(id) {
  const parent = id.parent
  if (!parent) return false
  if (ts.isPropertyAccessExpression(parent) && parent.name === id) return false
  if (ts.isPropertyAssignment(parent) && parent.name === id) return false
  if (ts.isShorthandPropertyAssignment(parent) && parent.name === id) return true
  if ((ts.isMethodDeclaration(parent) || ts.isGetAccessorDeclaration(parent)
      || ts.isSetAccessorDeclaration(parent) || ts.isPropertyDeclaration(parent)
      || ts.isPropertySignature(parent) || ts.isMethodSignature(parent)) && parent.name === id) return false
  if (ts.isJsxAttribute(parent) && parent.name === id) return false
  if ((ts.isJsxOpeningElement(parent) || ts.isJsxSelfClosingElement(parent)
      || ts.isJsxClosingElement(parent)) && parent.tagName === id) {
    return !/^[a-z]/.test(id.text)
  }
  if ((ts.isVariableDeclaration(parent) || ts.isFunctionDeclaration(parent)
      || ts.isFunctionExpression(parent) || ts.isClassDeclaration(parent)
      || ts.isClassExpression(parent) || ts.isParameter(parent)
      || ts.isEnumDeclaration(parent) || ts.isEnumMember(parent)
      || ts.isModuleDeclaration(parent) || ts.isImportClause(parent)
      || ts.isNamespaceImport(parent) || ts.isImportEqualsDeclaration(parent))
      && parent.name === id) return false
  if (ts.isImportSpecifier(parent) && (parent.name === id || parent.propertyName === id)) return false
  if (ts.isBindingElement(parent) && (parent.name === id || parent.propertyName === id)) return false
  if ((ts.isLabeledStatement(parent) || ts.isBreakStatement(parent) || ts.isContinueStatement(parent))
      && parent.label === id) return false
  return true
}

function collectBindingSymbols(nameNode, out, symbolAt) {
  if (!nameNode) return
  if (ts.isIdentifier(nameNode)) {
    const sym = symbolAt(nameNode)
    if (sym) out.add(sym)
  } else if (ts.isObjectBindingPattern(nameNode) || ts.isArrayBindingPattern(nameNode)) {
    for (const el of nameNode.elements) {
      if (ts.isBindingElement(el)) collectBindingSymbols(el.name, out, symbolAt)
    }
  }
}

function collectWriteTargets(target, out, refSymbol, includeMemberRoots = false) {
  target = unwrapExpr(target)
  if (!target) return
  if (ts.isIdentifier(target)) {
    const sym = refSymbol(target)
    if (sym) out.add(sym)
  } else if (ts.isObjectLiteralExpression(target)) {
    for (const prop of target.properties) {
      if (ts.isShorthandPropertyAssignment(prop)) {
        const sym = refSymbol(prop.name)
        if (sym) out.add(sym)
      } else if (ts.isPropertyAssignment(prop)) {
        collectWriteTargets(prop.initializer, out, refSymbol, includeMemberRoots)
      } else if (ts.isSpreadAssignment(prop)) {
        collectWriteTargets(prop.expression, out, refSymbol, includeMemberRoots)
      }
    }
  } else if (ts.isArrayLiteralExpression(target)) {
    for (const elem of target.elements) {
      if (ts.isOmittedExpression(elem)) continue
      if (ts.isSpreadElement(elem)) collectWriteTargets(elem.expression, out, refSymbol, includeMemberRoots)
      else collectWriteTargets(elem, out, refSymbol, includeMemberRoots)
    }
  } else if (ts.isBinaryExpression(target) && target.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
    collectWriteTargets(target.left, out, refSymbol, includeMemberRoots)
  } else if (includeMemberRoots && (ts.isPropertyAccessExpression(target) || ts.isElementAccessExpression(target))) {
    let base = unwrapExpr(target.expression)
    while (base && (ts.isPropertyAccessExpression(base) || ts.isElementAccessExpression(base))) {
      base = unwrapExpr(base.expression)
    }
    if (base && ts.isIdentifier(base)) {
      const sym = refSymbol(base)
      if (sym) out.add(sym)
    }
  }
}

function assignedSymbols(root, refSymbol) {
  const assigned = new Set()
  visitValue(root, node => {
    if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      collectWriteTargets(node.left, assigned, refSymbol)
    } else if ((ts.isPrefixUnaryExpression(node) || ts.isPostfixUnaryExpression(node))
        && (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken)) {
      collectWriteTargets(node.operand, assigned, refSymbol)
    } else if ((ts.isForInStatement(node) || ts.isForOfStatement(node))
        && !ts.isVariableDeclarationList(node.initializer)) {
      collectWriteTargets(node.initializer, assigned, refSymbol)
    }
  })
  return assigned
}

function isOnAssignmentLhs(node) {
  let cur = node
  while (cur && cur.parent) {
    const parent = cur.parent
    if (ts.isBinaryExpression(parent) && isAssignmentOperator(parent.operatorToken.kind) && parent.left === cur) {
      return true
    }
    if ((ts.isForInStatement(parent) || ts.isForOfStatement(parent)) && parent.initializer === cur) {
      return true
    }
    if (ts.isParenthesizedExpression(parent) || ts.isObjectLiteralExpression(parent)
        || ts.isArrayLiteralExpression(parent) || ts.isPropertyAssignment(parent)
        || ts.isShorthandPropertyAssignment(parent) || ts.isSpreadAssignment(parent)
        || ts.isSpreadElement(parent)) {
      cur = parent
      continue
    }
    break
  }
  return false
}

function localNames(component) {
  const names = new Map()
  visit(component, node => {
    if (ts.isVariableDeclaration(node) || ts.isBindingElement(node) || ts.isParameter(node)
        || ts.isFunctionDeclaration(node) || ts.isFunctionExpression(node)
        || ts.isClassDeclaration(node) || ts.isClassExpression(node)
        || ts.isEnumDeclaration(node) || ts.isModuleDeclaration(node)
        || ts.isImportEqualsDeclaration(node)) {
      if (node.name && ts.isIdentifier(node.name)) {
        const name = node.name.text
        names.set(name, (names.get(name) ?? 0) + 1)
      }
    }
  })
  return names
}

function localConstants(component, names, assigned, fileAssigned, symbolAt) {
  // Direct const declarations only. Another declaration of the same name or
  // any assignment anywhere in the file makes this binding non-constant.
  const constants = new Map()
  if (!ts.isBlock(component.body)) return constants
  for (const statement of component.body.statements) {
    if (!ts.isVariableStatement(statement) || !(statement.declarationList.flags & ts.NodeFlags.Const)) continue
    for (const declaration of statement.declarationList.declarations) {
      if (ts.isIdentifier(declaration.name) && names.get(declaration.name.text) === 1
          && declaration.initializer) {
        const sym = symbolAt(declaration.name)
        if (sym && !assigned.has(sym) && !fileAssigned.has(sym)) {
          constants.set(sym, declaration.initializer)
        }
      }
    }
  }
  return constants
}

function localFunctions(component, names, assigned, fileAssigned, symbolAt, refSymbol) {
  // Direct local function declarations and stable const arrow/function bindings
  // inside a component body, used to trace handler runtime guards. For
  // `useCallback(fn, deps)`, capture `deps` so two-step runtime guards refuse
  // stale closures missing their guard symbols.
  const fns = new Map()
  if (!ts.isBlock(component.body)) return fns
  for (const statement of component.body.statements) {
    if (ts.isFunctionDeclaration(statement) && statement.name && statement.body) {
      const sym = symbolAt(statement.name)
      if (sym && names.get(statement.name.text) === 1 && !assigned.has(sym) && !fileAssigned.has(sym)) {
        fns.set(sym, { fn: statement, deps: null, validDeps: true })
      }
    } else if (ts.isVariableStatement(statement) && (statement.declarationList.flags & ts.NodeFlags.Const)) {
      for (const decl of statement.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
        if (names.get(decl.name.text) !== 1) continue
        const sym = symbolAt(decl.name)
        if (!sym || assigned.has(sym) || fileAssigned.has(sym)) continue
        let init = unwrapExpr(decl.initializer)
        let deps = null
        let validDeps = true
        if (ts.isCallExpression(init) && !init.questionDotToken && init.arguments.length >= 1) {
          const callee = unwrapExpr(init.expression)
          if (callee && isReactImport(callee, symbolAt, 'useCallback')) {
            if (ts.isSpreadElement(init.arguments[0]) || init.arguments.length > 2) {
              validDeps = false
              init = null
            } else {
              if (init.arguments.length === 2) {
                const depsExpr = unwrapExpr(init.arguments[1])
                if (depsExpr && ts.isArrayLiteralExpression(depsExpr)
                    && depsExpr.elements.every(el => !ts.isSpreadElement(el))) {
                  deps = new Set()
                  for (const el of depsExpr.elements) {
                    const u = unwrapExpr(el)
                    if (u && ts.isIdentifier(u)) {
                      const s = refSymbol(u)
                      if (s) deps.add(s)
                    }
                  }
                } else {
                  validDeps = false
                }
              }
              init = unwrapExpr(init.arguments[0])
            }
          }
        }
        if (init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init))) {
          fns.set(sym, { fn: init, deps, validDeps })
        }
      }
    }
  }
  return fns
}

function predicateName(node) {
  return ts.isIdentifier(node) && node.text === 'hasVisibleCharacter'
}

function namedImport(node, symbolAt, module, name) {
  const declarations = symbolAt(node)?.declarations
  if (declarations?.length !== 1 || !ts.isImportSpecifier(declarations[0])) return false
  const specifier = declarations[0]
  const clause = specifier.parent.parent
  return !specifier.isTypeOnly && !clause.isTypeOnly
    && (specifier.propertyName ?? specifier.name).text === name
    && clause.parent.moduleSpecifier.text === module
}

function isReactNamespaceOrDefault(node, symbolAt) {
  if (!ts.isIdentifier(node)) return false
  const declarations = symbolAt(node)?.declarations
  if (declarations?.length !== 1) return false
  const declaration = declarations[0]
  const clause = ts.isNamespaceImport(declaration) ? declaration.parent : declaration
  return ts.isImportClause(clause) && !clause.isTypeOnly && clause.parent.moduleSpecifier.text === 'react'
}

function isReactImport(node, symbolAt, name) {
  if (namedImport(node, symbolAt, 'react', name)) return true
  if (!ts.isPropertyAccessExpression(node) || node.name.text !== name) return false
  return isReactNamespaceOrDefault(node.expression, symbolAt)
}

function reactMemo(node, symbolAt) {
  return isReactImport(node, symbolAt, 'memo')
}

function isSafeRenderHook(callee, symbolAt) {
  return Boolean(callee && SAFE_RENDER_HOOKS.some(h => isReactImport(callee, symbolAt, h)))
}

function mentionsPredicate(node, predicate) {
  return predicateName(node) || predicate(node) || ts.forEachChild(node, child => mentionsPredicate(child, predicate))
}

// Follow aliases only where the condition tree actually reads a bare name.
// A member name, quoted operand or meta-property is never rewritten.
function condition(node, scope) {
  node = unwrapExpr(node)
  if (!node) return ['atom', '<empty>', null]
  const read = child => condition(child, scope)
  if (ts.isIdentifier(node)) {
    const value = scope.name(node)
    if (value) return value
  }
  if (ts.isPrefixUnaryExpression(node) && node.operator === ts.SyntaxKind.ExclamationToken) {
    return ['!', read(node.operand)]
  }
  if (ts.isConditionalExpression(node)) {
    return ['?:', read(node.condition), read(node.whenTrue), read(node.whenFalse)]
  }
  if (ts.isBinaryExpression(node)) {
    const operator = node.operatorToken.kind
    if (operator === ts.SyntaxKind.AmpersandAmpersandToken || operator === ts.SyntaxKind.BarBarToken) {
      return [node.operatorToken.getText(), read(node.left), read(node.right)]
    }
  }
  if (ts.isCallExpression(node) && scope.predicate(unwrapExpr(node.expression))
      && !node.questionDotToken && !node.typeArguments
      && node.arguments.length === 1) {
    const arg = unwrapExpr(node.arguments[0])
    if (arg && ts.isIdentifier(arg)) {
      return ['atom', node.getText(), scope.argument(arg)]
    }
  }
  if (mentionsPredicate(node, scope.predicate)) return ['unreadable', node.getText()]
  return ['atom', node.getText(), null]
}

function parameterProps(component, names, assigned, fileAssigned, symbolAt) {
  const stableProps = new Map()
  const allPropBindings = new Map()
  let propsObjectSymbol = null
  let restPropsSymbol = null
  const parameter = component.parameters[0]
  if (!parameter) return { stableProps, allPropBindings, propsObjectSymbol, restPropsSymbol }
  if (ts.isIdentifier(parameter.name)) {
    propsObjectSymbol = symbolAt(parameter.name) ?? null
    return { stableProps, allPropBindings, propsObjectSymbol, restPropsSymbol }
  }
  if (!ts.isObjectBindingPattern(parameter.name)) {
    return { stableProps, allPropBindings, propsObjectSymbol, restPropsSymbol }
  }
  for (const field of parameter.name.elements) {
    if (field.dotDotDotToken) {
      if (ts.isIdentifier(field.name)) restPropsSymbol = symbolAt(field.name) ?? null
      continue
    }
    const property = field.propertyName ?? field.name
    const propName = ts.isIdentifier(property) ? property.text
      : (ts.isStringLiteral(property) || ts.isNoSubstitutionTemplateLiteral(property)) ? property.text
      : null
    if (propName !== null) {
      const bound = new Set()
      collectBindingSymbols(field.name, bound, symbolAt)
      for (const sym of bound) allPropBindings.set(sym, propName)
    }
    // Only a non-defaulted (neither outer parameter default nor field default),
    // single-declaration, never-reassigned destructured prop is guaranteed
    // equal to the caller's passed prop expression.
    if (!parameter.initializer && !field.initializer
        && ts.isIdentifier(property) && ts.isIdentifier(field.name)
        && names.get(field.name.text) === 1) {
      const symbol = symbolAt(field.name)
      if (symbol && !assigned.has(symbol) && !fileAssigned.has(symbol)) {
        stableProps.set(symbol, property.text)
      }
    }
  }
  return { stableProps, allPropBindings, propsObjectSymbol, restPropsSymbol }
}

function findHookTupleSyms(source, symbolAt, refSymbol) {
  const syms = new Set()
  let changed = true
  while (changed) {
    changed = false
    visitValue(source, node => {
      if (!ts.isVariableDeclaration(node) || !ts.isIdentifier(node.name) || !node.initializer) return
      const init = unwrapExpr(node.initializer)
      const isPair = isReasonHook(init)
        || (init && ts.isIdentifier(init) && syms.has(refSymbol(init)))
      if (isPair) {
        const sym = symbolAt(node.name)
        if (sym && !syms.has(sym)) { syms.add(sym); changed = true }
      }
    }, false)
  }
  return syms
}

function isReasonHookOrPair(expr, hookTupleSyms, refSymbol) {
  if (isReasonHook(expr)) return true
  const u = unwrapExpr(expr)
  return Boolean(u && ts.isIdentifier(u) && hookTupleSyms.has(refSymbol(u)))
}

function reasonBinding(node, hookTupleSyms, refSymbol) {
  // Find any reason-state binding from `useDraft`/`useState` — array tuple
  // (with any setter name or read-only), object `{ 0: reason }`, indexed `[0]`,
  // `.at(0)`, or two-step `const pair = useDraft(...); const reason = pair[0]`
  // — while still validating `[reason, set*]` initializers before checking
  // `isReasonHook` so asserted/custom hooks never hide an act from the census.
  if (!ts.isVariableDeclaration(node)) return
  if (ts.isArrayBindingPattern(node.name)) {
    const [reason, setter] = node.name.elements
    if (reason && ts.isBindingElement(reason) && ts.isIdentifier(reason.name) && reason.name.text === 'reason') {
      if (setter && ts.isBindingElement(setter) && ts.isIdentifier(setter.name) && /^set\w+$/.test(setter.name.text)) {
        return { binding: reason.name, hookExpr: node.initializer, viaPair: false }
      }
      if (isReasonHookOrPair(node.initializer, hookTupleSyms, refSymbol)) {
        return { binding: reason.name, hookExpr: node.initializer, viaPair: !isReasonHook(node.initializer) }
      }
    }
  } else if (ts.isObjectBindingPattern(node.name) && isReasonHookOrPair(node.initializer, hookTupleSyms, refSymbol)) {
    for (const el of node.name.elements) {
      if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name) || el.name.text !== 'reason') continue
      const prop = el.propertyName
      if (prop && ((ts.isNumericLiteral(prop) && prop.text === '0')
          || literalStringValue(prop) === '0')) {
        return { binding: el.name, hookExpr: node.initializer, viaPair: !isReasonHook(node.initializer) }
      }
    }
  } else if (ts.isIdentifier(node.name) && node.name.text === 'reason' && node.initializer) {
    const init = unwrapExpr(node.initializer)
    if (init && ts.isElementAccessExpression(init)
        && isReasonHookOrPair(init.expression, hookTupleSyms, refSymbol)) {
      return { binding: node.name, hookExpr: init.expression, viaPair: !isReasonHook(init.expression) }
    }
    if (init && ts.isCallExpression(init) && !init.questionDotToken) {
      const callee = unwrapExpr(init.expression)
      if (callee && ts.isPropertyAccessExpression(callee) && callee.name.text === 'at'
          && isReasonHookOrPair(callee.expression, hookTupleSyms, refSymbol)) {
        return { binding: node.name, hookExpr: callee.expression, viaPair: !isReasonHook(callee.expression) }
      }
    }
  }
}

function hasReasonJsonString(node) {
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
    return /"reason"\s*:/.test(node.text)
  }
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const lit = literalStringValue(node)
    if (lit !== null && /"reason"\s*:/.test(lit)) return true
  }
  if (ts.isTemplateExpression(node)) {
    if (/"reason"\s*:/.test(node.head.text)) return true
    return node.templateSpans.some(sp => /"reason"\s*:/.test(sp.literal.text))
  }
  return false
}

function isReasonHook(value) {
  // These forms leave the value of the hook call unchanged at runtime.
  while (value && (ts.isParenthesizedExpression(value) || ts.isAsExpression(value)
      || ts.isNonNullExpression(value) || ts.isSatisfiesExpression(value))) {
    value = value.expression
  }
  return value && ts.isCallExpression(value) && !value.questionDotToken
    && ts.isIdentifier(value.expression) && ['useState', 'useDraft'].includes(value.expression.text)
}

function isDirectNetworkRef(node) {
  if (ts.isIdentifier(node) && isValueReadIdentifier(node)) {
    if (DIRECT_NETWORK_CALLEES.has(node.text)) return true
  }
  if (ts.isBindingElement(node)) {
    const prop = node.propertyName ?? node.name
    const name = ts.isIdentifier(prop) ? prop.text : literalStringValue(prop)
    if (name && (DIRECT_NETWORK_CALLEES.has(name) || name === 'sendBeacon')) return true
  }
  if (ts.isPropertyAccessExpression(node)) {
    const prop = node.name.text
    if (prop === 'fetch' || prop === 'XMLHttpRequest' || prop === 'sendBeacon') return true
    const base = unwrapExpr(node.expression)
    if (base && ts.isIdentifier(base) && base.text === 'axios' && AXIOS_METHODS.has(prop)) return true
  }
  if (ts.isElementAccessExpression(node)) {
    const prop = literalStringValue(node.argumentExpression)
    if (prop === 'fetch' || prop === 'XMLHttpRequest' || prop === 'sendBeacon') return true
    const base = unwrapExpr(node.expression)
    if (base && ts.isIdentifier(base) && base.text === 'axios' && prop && AXIOS_METHODS.has(prop)) return true
  }
  return false
}

function isJsonStringifyCall(node, refSymbol) {
  if (!ts.isCallExpression(node)) return false
  const expr = unwrapExpr(node.expression)
  return Boolean(expr && ts.isPropertyAccessExpression(expr) && expr.name.text === 'stringify'
    && ts.isIdentifier(expr.expression) && expr.expression.text === 'JSON'
    && !refSymbol(expr.expression))
}

function isPlainJsonArgument(expr) {
  let safe = true
  visitValue(expr, n => {
    if (!safe) return false
    if (ts.isArrowFunction(n) || ts.isFunctionExpression(n) || ts.isFunctionDeclaration(n)
        || ts.isMethodDeclaration(n) || ts.isGetAccessorDeclaration(n)
        || ts.isSetAccessorDeclaration(n) || ts.isClassExpression(n) || ts.isClassDeclaration(n)) {
      safe = false
      return false
    }
    if ((ts.isPropertyAssignment(n) || ts.isShorthandPropertyAssignment(n)) && n.name) {
      const propName = ts.isIdentifier(n.name) ? n.name.text
        : ts.isComputedPropertyName(n.name) ? literalStringValue(n.name.expression)
        : literalStringValue(n.name)
      if (propName === 'toJSON') { safe = false; return false }
    }
  }, false)
  return safe
}

function isSafeJsonStringifyCall(node, refSymbol, hasActiveCommitRef = null) {
  if (!isJsonStringifyCall(node, refSymbol) || node.questionDotToken) return false
  if (node.arguments.length !== 1 || ts.isSpreadElement(node.arguments[0])) return false
  const arg = node.arguments[0]
  if (!isPlainJsonArgument(arg)) return false
  if (hasActiveCommitRef && hasActiveCommitRef(arg)) return false
  return true
}

function hasReasonProperty(objLit) {
  if (!ts.isObjectLiteralExpression(objLit) || isOnAssignmentLhs(objLit)) return false
  for (const prop of objLit.properties) {
    if (ts.isShorthandPropertyAssignment(prop) && prop.name.text === 'reason') return true
    if (ts.isPropertyAssignment(prop)) {
      if (ts.isIdentifier(prop.name) && prop.name.text === 'reason') return true
      if ((ts.isStringLiteral(prop.name) || ts.isNoSubstitutionTemplateLiteral(prop.name))
          && prop.name.text === 'reason') return true
      if (ts.isComputedPropertyName(prop.name)) {
        const inner = unwrapExpr(prop.name.expression)
        if (inner && (ts.isStringLiteral(inner) || ts.isNoSubstitutionTemplateLiteral(inner))
            && inner.text === 'reason') return true
      }
    }
  }
  return false
}

function findFileNetworkFns(source, symbolAt, refSymbol) {
  // Inspect EVERY top-level symbol initializer (functions, classes, object
  // literals, factories, `memo`/`forwardRef` wrappers) plus any file-level
  // assignments into top-level symbols so no network wrapper hides from the
  // commit-reachability scan.
  const topSources = new Map()
  const addSource = (sym, node) => {
    if (!sym || !node) return
    let list = topSources.get(sym)
    if (!list) { list = []; topSources.set(sym, list) }
    list.push(node)
  }
  for (const stmt of source.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name) {
      addSource(symbolAt(stmt.name), stmt)
    } else if (ts.isClassDeclaration(stmt) && stmt.name) {
      addSource(symbolAt(stmt.name), stmt)
    } else if (ts.isVariableStatement(stmt)) {
      for (const decl of stmt.declarationList.declarations) {
        const bound = new Set()
        collectBindingSymbols(decl.name, bound, symbolAt)
        for (const sym of bound) {
          if (!topSources.has(sym)) topSources.set(sym, [])
          if (decl.initializer) addSource(sym, decl.initializer)
        }
      }
    }
  }
  visitValue(source, node => {
    if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      const targets = new Set()
      collectWriteTargets(node.left, targets, refSymbol, true)
      for (const sym of targets) {
        if (topSources.has(sym)) addSource(sym, node.right)
      }
    } else if (ts.isCallExpression(node)) {
      const callee = unwrapExpr(node.expression)
      if (callee && (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
        const recvSym = receiverRootSymbol(callee.expression, refSymbol)
        if (recvSym && topSources.has(recvSym)) {
          for (const arg of node.arguments) addSource(recvSym, arg)
        }
        if (ts.isPropertyAccessExpression(callee)
            && (callee.name.text === 'call' || callee.name.text === 'apply')
            && node.arguments.length >= 2) {
          const targetSym = receiverRootSymbol(node.arguments[0], refSymbol)
          if (targetSym && topSources.has(targetSym)) {
            for (const arg of node.arguments.slice(1)) addSource(targetSym, arg)
          }
        }
      }
    }
  })
  const networkFns = new Set()
  let changed = true
  while (changed) {
    changed = false
    for (const [sym, nodes] of topSources) {
      if (networkFns.has(sym)) continue
      let reaches = false
      for (const root of nodes) {
        if (reaches) break
        visitValue(root, node => {
          if (reaches) return false
          if (isDirectNetworkRef(node)) { reaches = true; return false }
          if (ts.isIdentifier(node) && isValueReadIdentifier(node)) {
            const s = refSymbol(node)
            if (s && (networkFns.has(s) || isUntrustedImportSymbol(s))) { reaches = true; return false }
          }
        })
      }
      if (reaches) {
        networkFns.add(sym)
        changed = true
      }
    }
  }
  return networkFns
}

function alwaysExits(stmt) {
  if (!stmt) return false
  if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)) return true
  if (ts.isBlock(stmt)) {
    return stmt.statements.some(s => alwaysExits(s))
  }
  if (ts.isIfStatement(stmt)) {
    return Boolean(stmt.elseStatement) && alwaysExits(stmt.thenStatement) && alwaysExits(stmt.elseStatement)
  }
  return false
}

function isFalseBooleanUseState(decl, names, assigned, fileAssigned, symbolAt) {
  if (!ts.isVariableDeclaration(decl) || !ts.isArrayBindingPattern(decl.name) || !decl.initializer) return null
  const [flagEl, setterEl] = decl.name.elements
  if (!flagEl || !ts.isBindingElement(flagEl) || !ts.isIdentifier(flagEl.name)) return null
  if (!setterEl || !ts.isBindingElement(setterEl) || !ts.isIdentifier(setterEl.name)) return null
  if (names.get(flagEl.name.text) !== 1 || names.get(setterEl.name.text) !== 1) return null
  const flagSym = symbolAt(flagEl.name)
  const setterSym = symbolAt(setterEl.name)
  if (!flagSym || !setterSym || assigned.has(flagSym) || assigned.has(setterSym)
      || fileAssigned.has(flagSym) || fileAssigned.has(setterSym)) return null
  const init = unwrapExpr(decl.initializer)
  if (!init || !ts.isCallExpression(init) || init.questionDotToken || init.arguments.length !== 1) return null
  const callee = unwrapExpr(init.expression)
  if (!callee || !isReactImport(callee, symbolAt, 'useState')) return null
  const arg = unwrapExpr(init.arguments[0])
  if (!arg || arg.kind !== ts.SyntaxKind.FalseKeyword) return null
  return { flagSym, setterSym, flagName: flagEl.name.text }
}

function isDisabledPropertyTarget(expr) {
  expr = unwrapExpr(expr)
  if (!expr) return false
  if (ts.isPropertyAccessExpression(expr) && expr.name.text === 'disabled') return true
  if (ts.isElementAccessExpression(expr) && literalStringValue(expr.argumentExpression) === 'disabled') return true
  return false
}

function hasDisabledWriteTarget(target) {
  target = unwrapExpr(target)
  if (!target) return false
  if (isDisabledPropertyTarget(target)) return true
  if (ts.isObjectLiteralExpression(target)) {
    return target.properties.some(prop => {
      if (ts.isPropertyAssignment(prop)) return hasDisabledWriteTarget(prop.initializer)
      if (ts.isSpreadAssignment(prop)) return hasDisabledWriteTarget(prop.expression)
      return false
    })
  }
  if (ts.isArrayLiteralExpression(target)) {
    return target.elements.some(elem => {
      if (ts.isOmittedExpression(elem)) return false
      if (ts.isSpreadElement(elem)) return hasDisabledWriteTarget(elem.expression)
      return hasDisabledWriteTarget(elem)
    })
  }
  if (ts.isBinaryExpression(target) && target.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
    return hasDisabledWriteTarget(target.left)
  }
  return false
}

function hasReasonWriteTarget(target) {
  target = unwrapExpr(target)
  if (!target) return false
  if (ts.isPropertyAccessExpression(target) && target.name.text === 'reason') return true
  if (ts.isElementAccessExpression(target) && literalStringValue(target.argumentExpression) === 'reason') return true
  if (ts.isObjectLiteralExpression(target)) {
    return target.properties.some(prop => {
      if (ts.isPropertyAssignment(prop)) return hasReasonWriteTarget(prop.initializer)
      if (ts.isSpreadAssignment(prop)) return hasReasonWriteTarget(prop.expression)
      return false
    })
  }
  if (ts.isArrayLiteralExpression(target)) {
    return target.elements.some(elem => {
      if (ts.isOmittedExpression(elem)) return false
      if (ts.isSpreadElement(elem)) return hasReasonWriteTarget(elem.expression)
      return hasReasonWriteTarget(elem)
    })
  }
  if (ts.isBinaryExpression(target) && target.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
    return hasReasonWriteTarget(target.left)
  }
  return false
}

function isReasonPropertyWrite(node) {
  if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
    return hasReasonWriteTarget(node.left)
  }
  if ((ts.isForOfStatement(node) || ts.isForInStatement(node))
      && !ts.isVariableDeclarationList(node.initializer)) {
    return hasReasonWriteTarget(node.initializer)
  }
  return false
}

function isPlainObjectLiteralTree(expr) {
  expr = unwrapExpr(expr)
  if (!expr) return false
  if (ts.isObjectLiteralExpression(expr)) {
    return !expr.properties.some(p =>
      ts.isSpreadAssignment(p) || ts.isGetAccessorDeclaration(p)
      || ts.isSetAccessorDeclaration(p) || ts.isMethodDeclaration(p)
      || (ts.isPropertyAssignment(p) && ts.isComputedPropertyName(p.name)
          && literalStringValue(p.name) === null))
  }
  if (ts.isConditionalExpression(expr)) {
    return isPlainObjectLiteralTree(expr.whenTrue) && isPlainObjectLiteralTree(expr.whenFalse)
  }
  return false
}

function isUnaliasedLocalPayloadSym(sym, decl, scopeNode, refSymbol, allowedUsageNode) {
  // For a local `const payload = { ... }` identifier passed to `JSON.stringify`
  // or a network/transport call, verify EVERY reference to `payload` inside its
  // enclosing scope is strictly either:
  //   (a) the exact single payload usage AST node `allowedUsageNode` passed to
  //       the verified network/transport slot (never a second arg such as
  //       `postLocal(route, body, body)` or a sibling options property such as
  //       `postAction({ url, payload: reqBody, extra: reqBody })`, `[P0-1]`), or
  //   (b) the direct root of a literal property write (`payload.prop = val` or
  //       `payload['prop'] = val`, never dynamic `payload[k] = val` or nested
  //       `payload.nested.prop = val`),
  // so `payload` can NEVER escape into an alias (`const alias = payload`),
  // duplicate arg, wrapper (`{ payload }`, `[payload]`), or helper (`stamp(payload)`).
  let scanRoot = scopeNode
  if (!scanRoot) {
    let p = decl.parent
    while (p && !ts.isFunctionLike(p) && !ts.isSourceFile(p)) p = p.parent
    scanRoot = p ?? decl.getSourceFile()
  }
  let ok = true
  visitValue(scanRoot, n => {
    if (!ok) return false
    if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === sym) {
      if (allowedUsageNode && n === allowedUsageNode) {
        return
      }
      let cur = n
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const p = cur.parent
      if (!p) { ok = false; return false }
      if (!allowedUsageNode && ts.isCallExpression(p) && p.arguments.length === 1 && p.arguments[0] === cur
          && isSafeJsonStringifyCall(p, refSymbol, null)) {
        return
      }
      // Direct root of a literal property write `payload.prop = val` / `payload['prop'] = val`.
      const isLiteralPropAccess = (ts.isPropertyAccessExpression(p) && p.expression === cur)
        || (ts.isElementAccessExpression(p) && p.expression === cur
            && literalStringValue(p.argumentExpression) !== null)
      if (isLiteralPropAccess) {
        let lhsNode = p
        while (lhsNode.parent && ts.isParenthesizedExpression(lhsNode.parent)) lhsNode = lhsNode.parent
        if (lhsNode.parent && ts.isBinaryExpression(lhsNode.parent)
            && isAssignmentOperator(lhsNode.parent.operatorToken.kind)
            && lhsNode.parent.left === lhsNode) {
          return
        }
      }
      ok = false
      return false
    }
  }, false)
  return ok
}

function isPlainUrlStringExpr(expr, refSymbol, fileAssigned) {
  expr = unwrapExpr(expr)
  if (!expr || ts.isSpreadElement(expr)) return false
  if (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr)
      || ts.isTemplateExpression(expr)) return true
  if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    return isPlainUrlStringExpr(expr.left, refSymbol, fileAssigned)
      && isPlainUrlStringExpr(expr.right, refSymbol, fileAssigned)
  }
  if (ts.isIdentifier(expr)) {
    const sym = refSymbol(expr)
    if (!sym || fileAssigned.has(sym) || sym.declarations?.length !== 1) return false
    const decl = sym.declarations[0]
    if (!ts.isVariableDeclaration(decl) || !decl.initializer) return false
    if (!ts.isVariableDeclarationList(decl.parent) || !(decl.parent.flags & ts.NodeFlags.Const)) return false
    return isPlainUrlStringExpr(decl.initializer, refSymbol, fileAssigned)
  }
  return false
}

function isInnerTransportParam(arg, compNode, refSymbol) {
  // Allow `fetch(url, { body: JSON.stringify(body) })` inside a non-act outer
  // shell's transport helper like `RecordRequests.tsx::act = async (url, body) => ...`,
  // ONLY when `body` is a parameter of a nested function (never a component
  // prop) and that nested helper is never called directly inside `compNode`.
  arg = unwrapExpr(arg)
  if (!arg || !ts.isIdentifier(arg)) return false
  const sym = refSymbol(arg)
  if (!sym || sym.declarations?.length !== 1 || !ts.isParameter(sym.declarations[0])) return false
  const fnNode = sym.declarations[0].parent
  if (!fnNode || fnNode === compNode || !ts.isFunctionLike(fnNode)) return false
  if (fnNode.getStart() < compNode.getStart() || fnNode.end > compNode.end) return false
  let fnSym = null
  if (ts.isFunctionDeclaration(fnNode) && fnNode.name) {
    fnSym = refSymbol(fnNode.name)
  } else if (fnNode.parent && ts.isVariableDeclaration(fnNode.parent) && ts.isIdentifier(fnNode.parent.name)) {
    fnSym = refSymbol(fnNode.parent.name)
  } else if (fnNode.parent && ts.isCallExpression(fnNode.parent)
      && fnNode.parent.parent && ts.isVariableDeclaration(fnNode.parent.parent)
      && ts.isIdentifier(fnNode.parent.parent.name)) {
    fnSym = refSymbol(fnNode.parent.parent.name)
  }
  if (!fnSym) return false
  let calledInside = false
  visitValue(compNode.body, n => {
    if (calledInside) return false
    if (ts.isCallExpression(n) && receiverRootSymbol(n.expression, refSymbol) === fnSym) {
      calledInside = true; return false
    }
  }, false)
  return !calledInside
}

function directOrDestructuredParamOwnerFn(sym) {
  if (!sym?.declarations || sym.declarations.length !== 1) return null
  const d = sym.declarations[0]
  if (ts.isParameter(d)) {
    if (d.dotDotDotToken || d.initializer) return null
    return ts.isFunctionLike(d.parent) ? d.parent : null
  }
  if (ts.isBindingElement(d) && !d.dotDotDotToken && !d.initializer
      && d.parent && ts.isObjectBindingPattern(d.parent)
      && d.parent.parent && ts.isParameter(d.parent.parent)
      && !d.parent.parent.dotDotDotToken && !d.parent.parent.initializer) {
    const fn = d.parent.parent.parent
    return ts.isFunctionLike(fn) ? fn : null
  }
  return null
}

function isStrictTransportPayloadParam(fnNode, pSym, refSymbol, fileAssigned, existingBodyParams) {
  // Strict read-usage allowlist (`[P0-2]` & Part B-2): certify that EVERY
  // value-read of payload parameter `pSym` inside `fnNode.body` is strictly
  // forwarded directly to `JSON.stringify(pSym)` inside `fetch(..., { body })`,
  // `axios` body, or a verified non-opaque transport slot — never aliased,
  // member-mutated, `for-of` written, wrapped, or passed to another helper.
  if (!fnNode || !fnNode.body || !pSym || fileAssigned.has(pSym)) return false
  let allStrict = true
  visitValue(fnNode.body, sub => {
    if (!allStrict) return false
    if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub) || refSymbol(sub) !== pSym) return
    let cur = sub
    while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
        || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
        || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
      cur = cur.parent
    }
    const par = cur.parent
    if (!par) { allStrict = false; return false }
    if (ts.isCallExpression(par) && par.arguments.length === 1 && par.arguments[0] === cur
        && isSafeJsonStringifyCall(par, refSymbol, null)) {
      let up = par
      while (up.parent && (ts.isParenthesizedExpression(up.parent)
          || ts.isAsExpression(up.parent) || ts.isNonNullExpression(up.parent)
          || ts.isSatisfiesExpression(up.parent) || ts.isTypeAssertionExpression(up.parent))) {
        up = up.parent
      }
      const prop = up.parent
      const initObj = prop && ts.isPropertyAssignment(prop) && prop.initializer === up ? prop.parent : null
      const propKey = prop && ts.isPropertyAssignment(prop)
        ? (ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name))
        : null
      if (propKey === 'body' && initObj && ts.isObjectLiteralExpression(initObj)) {
        let initCur = initObj
        while (initCur.parent && (ts.isParenthesizedExpression(initCur.parent)
            || ts.isAsExpression(initCur.parent) || ts.isNonNullExpression(initCur.parent)
            || ts.isSatisfiesExpression(initCur.parent) || ts.isTypeAssertionExpression(initCur.parent))) {
          initCur = initCur.parent
        }
        const fetchCall = initCur.parent
        if (fetchCall && ts.isCallExpression(fetchCall) && !fetchCall.questionDotToken
            && fetchCall.arguments.length >= 2 && fetchCall.arguments[1] === initCur) {
          const fCallee = unwrapExpr(fetchCall.expression)
          const isFetch = Boolean(fCallee && ((ts.isIdentifier(fCallee) && fCallee.text === 'fetch')
            || (ts.isPropertyAccessExpression(fCallee) && fCallee.name.text === 'fetch')))
          if (isFetch) return
        }
      }
      allStrict = false; return false
    }
    if (ts.isCallExpression(par) && !par.questionDotToken && par.arguments.includes(cur)) {
      const c = unwrapExpr(par.expression)
      if (c && ts.isPropertyAccessExpression(c) && ts.isIdentifier(unwrapExpr(c.expression))
          && unwrapExpr(c.expression).text === 'axios'
          && ['post', 'put', 'patch', 'request'].includes(c.name.text)) {
        const bodyIdx = c.name.text === 'request' ? 0 : 1
        if (par.arguments[bodyIdx] === cur) return
      }
      const cSym = receiverRootSymbol(par.expression, refSymbol)
      const slots = cSym && existingBodyParams?.get(cSym)
      if (slots && slots !== 'opaque') {
        const argIdx = par.arguments.indexOf(cur)
        if (slots.has(argIdx)) return
      }
    }
    if ((ts.isPropertyAssignment(par) && par.initializer === cur)
        || (ts.isShorthandPropertyAssignment(par) && par.name === cur)) {
      const propName = ts.isShorthandPropertyAssignment(par)
        ? par.name.text
        : (ts.isIdentifier(par.name) ? par.name.text : literalStringValue(par.name))
      const obj = par.parent
      if (propName !== null && obj && ts.isObjectLiteralExpression(obj)) {
        let objCur = obj
        while (objCur.parent && ts.isParenthesizedExpression(objCur.parent)) objCur = objCur.parent
        const call = objCur.parent
        if (call && ts.isCallExpression(call) && !call.questionDotToken && call.arguments.includes(objCur)) {
          const cSym = receiverRootSymbol(call.expression, refSymbol)
          const slots = cSym && existingBodyParams?.get(cSym)
          const argIdx = call.arguments.indexOf(objCur)
          if (slots && slots !== 'opaque' && slots.has(`${argIdx}:${propName}`)) return
        }
      }
    }
    allStrict = false
    return false
  }, false)
  return allStrict
}

function isAllowedPayloadArg(arg, { compNode, allowParam, allowInnerTransportParam, verifiedInnerPayloadParams, existingBodyParams, refSymbol, fileAssigned, callNode }) {
  arg = unwrapExpr(arg)
  if (!arg) return false
  if (isPlainObjectLiteralTree(arg)) return true
  if (ts.isIdentifier(arg)) {
    const sym = refSymbol(arg)
    if (!sym) return false
    if (allowParam) {
      const paramFnNode = directOrDestructuredParamOwnerFn(sym)
      if (paramFnNode && isStrictTransportPayloadParam(paramFnNode, sym, refSymbol, fileAssigned, existingBodyParams)) {
        return true
      }
    }
    if (verifiedInnerPayloadParams && verifiedInnerPayloadParams.has(sym)) return true
    if (allowInnerTransportParam && compNode && isInnerTransportParam(arg, compNode, refSymbol)) {
      const paramFnNode = directOrDestructuredParamOwnerFn(sym)
      if (paramFnNode && isStrictTransportPayloadParam(paramFnNode, sym, refSymbol, fileAssigned, existingBodyParams)) {
        return true
      }
    }
    if (fileAssigned.has(sym) || sym.declarations?.length !== 1) return false
    const decl = sym.declarations[0]
    if (!ts.isVariableDeclaration(decl) || !decl.initializer) return false
    if (!ts.isVariableDeclarationList(decl.parent) || !(decl.parent.flags & ts.NodeFlags.Const)) return false
    if (compNode && (decl.getStart() < compNode.getStart() || decl.end > compNode.end)) return false
    if (!isPlainObjectLiteralTree(decl.initializer)) return false
    if (!isUnaliasedLocalPayloadSym(sym, decl, compNode, refSymbol, arg)) return false
    return true
  }
  return false
}

function inspectFetchBody(callNode, opts) {
  const { refSymbol, fileAssigned } = opts
  const callee = unwrapExpr(callNode.expression)
  if (!callee) return { ok: true, hasBody: false }
  const isFetch = (ts.isIdentifier(callee) && callee.text === 'fetch')
    || (ts.isPropertyAccessExpression(callee) && callee.name.text === 'fetch')
  const isSendBeacon = (ts.isPropertyAccessExpression(callee) && callee.name.text === 'sendBeacon')
  const isAxiosWrite = ts.isPropertyAccessExpression(callee)
    && ts.isIdentifier(unwrapExpr(callee.expression))
    && unwrapExpr(callee.expression).text === 'axios'
    && ['post', 'put', 'patch', 'request'].includes(callee.name.text)
  if (isSendBeacon) return { ok: false, hasBody: true, badNode: callNode }
  if (isAxiosWrite) {
    const bodyArg = callee.name.text === 'request' ? callNode.arguments[0] : callNode.arguments[1]
    if (!bodyArg || !isAllowedPayloadArg(bodyArg, { ...opts, callNode })) {
      return { ok: false, hasBody: true, badNode: bodyArg ?? callNode }
    }
    return { ok: true, hasBody: true, payloadArg: unwrapExpr(bodyArg) }
  }
  if (!isFetch) return { ok: true, hasBody: false }
  if (callNode.arguments.length === 0) return { ok: false, hasBody: true, badNode: callNode }
  if (callNode.arguments.length === 1) {
    if (isPlainUrlStringExpr(callNode.arguments[0], refSymbol, fileAssigned)) {
      return { ok: true, hasBody: false }
    }
    return { ok: false, hasBody: true, badNode: unwrapExpr(callNode.arguments[0]) ?? callNode }
  }
  const init = unwrapExpr(callNode.arguments[1])
  if (!init || !ts.isObjectLiteralExpression(init)) {
    return { ok: false, hasBody: true, badNode: init ?? callNode }
  }
  let bodyProp = null
  for (const prop of init.properties) {
    if (ts.isSpreadAssignment(prop)) return { ok: false, hasBody: true, badNode: init }
    const key = ts.isShorthandPropertyAssignment(prop) ? prop.name.text
      : (ts.isPropertyAssignment(prop)
          ? (ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name))
          : null)
    if (key === null) return { ok: false, hasBody: true, badNode: prop }
    if (key === 'body') bodyProp = prop
  }
  if (!bodyProp) return { ok: true, hasBody: false }
  if (!ts.isPropertyAssignment(bodyProp)) return { ok: false, hasBody: true, badNode: bodyProp }
  const bodyExpr = unwrapExpr(bodyProp.initializer)
  if (!isSafeJsonStringifyCall(bodyExpr, refSymbol, null)) {
    return { ok: false, hasBody: true, badNode: bodyExpr ?? bodyProp }
  }
  const arg = unwrapExpr(bodyExpr.arguments[0])
  if (!isAllowedPayloadArg(arg, { ...opts, callNode })) {
    return { ok: false, hasBody: true, badNode: bodyExpr }
  }
  return { ok: true, hasBody: true, payloadArg: arg }
}

function mergeBodyIndices(targetMap, key, incoming) {
  const prev = targetMap.get(key)
  if (prev === 'opaque') return false
  if (incoming === 'opaque') {
    targetMap.set(key, 'opaque')
    return true
  }
  let set = prev
  if (!set) { set = new Set(); targetMap.set(key, set) }
  let changed = false
  for (const idx of incoming) {
    if (!set.has(idx)) { set.add(idx); changed = true }
  }
  return changed
}

function extractCallSlotExpr(callNode, slot) {
  if (typeof slot === 'number') {
    for (let i = 0; i <= slot && i < callNode.arguments.length; i++) {
      if (ts.isSpreadElement(callNode.arguments[i])) return { ok: false, badNode: callNode.arguments[i] }
    }
    if (slot >= callNode.arguments.length) return { ok: false, badNode: callNode }
    return { ok: true, argIdx: slot, expr: callNode.arguments[slot] }
  }
  if (typeof slot === 'string') {
    const sep = slot.indexOf(':')
    if (sep <= 0) return { ok: false, badNode: callNode }
    const idx = Number(slot.slice(0, sep))
    const propName = slot.slice(sep + 1)
    for (let i = 0; i <= idx && i < callNode.arguments.length; i++) {
      if (ts.isSpreadElement(callNode.arguments[i])) return { ok: false, badNode: callNode.arguments[i] }
    }
    if (idx >= callNode.arguments.length) return { ok: false, badNode: callNode }
    const arg = unwrapExpr(callNode.arguments[idx])
    if (!arg || !ts.isObjectLiteralExpression(arg)) return { ok: false, badNode: arg ?? callNode }
    let matchedExpr = null
    for (const prop of arg.properties) {
      if (ts.isSpreadAssignment(prop)) return { ok: false, badNode: arg }
      if (ts.isShorthandPropertyAssignment(prop)) {
        if (prop.name.text === propName) matchedExpr = prop.name
      } else if (ts.isPropertyAssignment(prop)) {
        const key = ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name)
        if (key === null) return { ok: false, badNode: prop }
        if (key === propName) matchedExpr = prop.initializer
      } else {
        const key = prop.name && (ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name))
        if (key === null || key === undefined || key === propName) return { ok: false, badNode: prop }
      }
    }
    if (!matchedExpr) return { ok: false, badNode: arg }
    return { ok: true, argIdx: idx, expr: matchedExpr }
  }
  return { ok: false, badNode: callNode }
}

function validateCallBodyIndices(callNode, indices, payloadOpts) {
  if (!indices) return { ok: true }
  if (indices === 'opaque') return { ok: false, badNode: callNode }
  if (indices.size === 0) return { ok: true }
  for (const slot of indices) {
    const extracted = extractCallSlotExpr(callNode, slot)
    if (!extracted.ok) return { ok: false, badNode: extracted.badNode }
    if (!isAllowedPayloadArg(extracted.expr, { ...payloadOpts, callNode })) {
      return { ok: false, badNode: extracted.expr }
    }
  }
  return { ok: true }
}

function collectFunctionBodyParamIndices(fnNode, existingBodyParams, symbolAt, refSymbol, fileAssigned) {
  const paramSlotBySym = new Map()
  const restParamSyms = new Set()
  for (let i = 0; i < fnNode.parameters.length; i++) {
    const p = fnNode.parameters[i]
    if (p.dotDotDotToken) {
      collectBindingSymbols(p.name, restParamSyms, symbolAt)
    } else if (!p.initializer && ts.isIdentifier(p.name)) {
      const s = symbolAt(p.name)
      if (s) paramSlotBySym.set(s, i)
    } else if (!p.initializer && ts.isObjectBindingPattern(p.name)) {
      for (const el of p.name.elements) {
        if (el.dotDotDotToken || el.initializer || !ts.isIdentifier(el.name)) {
          collectBindingSymbols(el.name, restParamSyms, symbolAt)
          continue
        }
        const propNode = el.propertyName ?? el.name
        const propName = ts.isIdentifier(propNode) ? propNode.text : literalStringValue(propNode)
        const s = symbolAt(el.name)
        if (propName !== null && s) {
          paramSlotBySym.set(s, `${i}:${propName}`)
        } else {
          collectBindingSymbols(el.name, restParamSyms, symbolAt)
        }
      }
    } else {
      collectBindingSymbols(p.name, restParamSyms, symbolAt)
    }
  }
  const found = new Set()
  let opaque = false
  const checkArgNode = (argExpr, callNode) => {
    const u = unwrapExpr(argExpr)
    if (!u) { opaque = true; return }
    if (ts.isIdentifier(u)) {
      const s = refSymbol(u)
      if (s && paramSlotBySym.has(s)) {
        if (!isStrictTransportPayloadParam(fnNode, s, refSymbol, fileAssigned, existingBodyParams)) {
          opaque = true; return
        }
        found.add(paramSlotBySym.get(s)); return
      }
      if (s && restParamSyms.has(s)) { opaque = true; return }
    }
    if (!isAllowedPayloadArg(u, { compNode: fnNode, allowParam: false, existingBodyParams, refSymbol, fileAssigned, callNode })) {
      opaque = true
    }
  }
  visitValue(fnNode.body, call => {
    if (opaque) return false
    if (!ts.isCallExpression(call)) return
    const res = inspectFetchBody(call, { compNode: fnNode, allowParam: true, existingBodyParams, refSymbol, fileAssigned })
    if (!res.ok) { opaque = true; return false }
    if (res.hasBody && res.payloadArg) checkArgNode(res.payloadArg, call)
    const calleeSym = receiverRootSymbol(call.expression, refSymbol)
    if (calleeSym && existingBodyParams.has(calleeSym)) {
      const calleeIdx = existingBodyParams.get(calleeSym)
      if (calleeIdx === 'opaque') { opaque = true; return false }
      for (const slot of calleeIdx) {
        const extracted = extractCallSlotExpr(call, slot)
        if (!extracted.ok) { opaque = true; return false }
        checkArgNode(extracted.expr, call)
      }
    }
  }, false)
  let hasReasonWriteOrLiteral = false
  let hasExternalReasonWrite = false
  visitValue(fnNode.body, sub => {
    if (isReasonPropertyWrite(sub)) {
      hasReasonWriteOrLiteral = true
      const lhs = ts.isBinaryExpression(sub) ? sub.left : sub.initializer
      const targets = new Set()
      collectWriteTargets(lhs, targets, refSymbol, true)
      if (targets.size === 0 || [...targets].some(t => {
        const ds = t?.declarations
        return !ds || ds.length !== 1 || !ts.isVariableDeclaration(ds[0])
          || ds[0].getStart() < fnNode.getStart() || ds[0].end > fnNode.end
      })) {
        hasExternalReasonWrite = true
      }
    } else if (hasReasonProperty(sub) || hasReasonJsonString(sub)) {
      hasReasonWriteOrLiteral = true
    }
  }, false)
  if (hasExternalReasonWrite) return 'opaque'
  if (found.size > 0 && hasReasonWriteOrLiteral) return 'opaque'
  return opaque ? 'opaque' : found
}

function computeFileNetworkBodyParams(source, fileNetworkFns, symbolAt, refSymbol, fileAssigned) {
  const topFnNodes = new Map()
  for (const stmt of source.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.body) {
      const sym = symbolAt(stmt.name)
      if (sym && fileNetworkFns.has(sym) && !fileAssigned.has(sym)) topFnNodes.set(sym, stmt)
    } else if (ts.isVariableStatement(stmt) && (stmt.declarationList.flags & ts.NodeFlags.Const)) {
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
        const sym = symbolAt(decl.name)
        const init = unwrapExpr(decl.initializer)
        if (sym && fileNetworkFns.has(sym) && !fileAssigned.has(sym)
            && init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          topFnNodes.set(sym, init)
        }
      }
    }
  }
  const bodyParams = new Map()
  for (const sym of fileNetworkFns) {
    bodyParams.set(sym, topFnNodes.has(sym) ? new Set() : 'opaque')
  }
  let changed = true
  while (changed) {
    changed = false
    for (const [sym, fnNode] of topFnNodes) {
      const res = collectFunctionBodyParamIndices(fnNode, bodyParams, symbolAt, refSymbol, fileAssigned)
      if (mergeBodyIndices(bodyParams, sym, res)) changed = true
    }
  }
  return bodyParams
}

function unwrapComponentWrapper(expr, symbolAt) {
  let cur = unwrapExpr(expr)
  let stable = true
  while (cur && ts.isCallExpression(cur) && !cur.questionDotToken
      && cur.arguments.length >= 1 && !ts.isSpreadElement(cur.arguments[0])) {
    const callee = unwrapExpr(cur.expression)
    if (callee && reactMemo(callee, symbolAt)) {
      if (cur.arguments.length !== 1) stable = false
      cur = unwrapExpr(cur.arguments[0])
    } else if (callee && isReactImport(callee, symbolAt, 'forwardRef')) {
      stable = false
      cur = unwrapExpr(cur.arguments[0])
    } else {
      break
    }
  }
  return { value: cur, stable }
}

function findFileReasonPayloadFns(source, symbolAt, refSymbol, fileAssigned, fileNetworkBodyParams) {
  // Track non-JSX top-level helpers (functions/classes/objects) that construct
  // a `reason` payload or an unresolvable computed-key object literal so
  // calling `mkPayload(text)` from a sibling component or act never hides the
  // posted reason key from `extractSentReasons`.
  const topSources = new Map()
  const addSource = (sym, node) => {
    if (!sym || !node) return
    let hasJsx = false
    visitValue(node, n => {
      if (hasJsx) return false
      if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)) {
        hasJsx = true; return false
      }
    }, false)
    if (hasJsx) return
    let list = topSources.get(sym)
    if (!list) { list = []; topSources.set(sym, list) }
    list.push(node)
  }
  for (const stmt of source.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name) {
      addSource(symbolAt(stmt.name), stmt)
    } else if (ts.isClassDeclaration(stmt) && stmt.name) {
      addSource(symbolAt(stmt.name), stmt)
    } else if (ts.isVariableStatement(stmt)) {
      for (const decl of stmt.declarationList.declarations) {
        const bound = new Set()
        collectBindingSymbols(decl.name, bound, symbolAt)
        for (const sym of bound) {
          if (!topSources.has(sym)) topSources.set(sym, [])
          if (decl.initializer) addSource(sym, decl.initializer)
        }
      }
    }
  }
  visitValue(source, node => {
    if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      const targets = new Set()
      collectWriteTargets(node.left, targets, refSymbol, true)
      for (const sym of targets) {
        if (topSources.has(sym)) addSource(sym, node.right)
      }
    } else if (ts.isCallExpression(node)) {
      const callee = unwrapExpr(node.expression)
      if (callee && (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
        const recvSym = receiverRootSymbol(callee.expression, refSymbol)
        if (recvSym && topSources.has(recvSym)) {
          for (const arg of node.arguments) addSource(recvSym, arg)
        }
      }
    }
  })
  const payloadFns = new Set()
  let changed = true
  while (changed) {
    changed = false
    for (const [sym, nodes] of topSources) {
      if (payloadFns.has(sym)) continue
      let reaches = false
      for (const root of nodes) {
        if (reaches) break
        visitValue(root, node => {
          if (reaches) return false
          if (hasReasonProperty(node) || isReasonPropertyWrite(node) || hasReasonJsonString(node)) {
            reaches = true; return false
          }
          if (ts.isCallExpression(node)) {
            const check = inspectFetchBody(node, {
              compNode: null, allowParam: true, existingBodyParams: fileNetworkBodyParams, refSymbol, fileAssigned,
            })
            if (!check.ok) { reaches = true; return false }
          }
          if (ts.isObjectLiteralExpression(node) && !isOnAssignmentLhs(node)) {
            for (const prop of node.properties) {
              if (prop.name && ts.isComputedPropertyName(prop.name)
                  && literalStringValue(prop.name) === null) {
                reaches = true; return false
              }
            }
          }
          if (ts.isIdentifier(node) && isValueReadIdentifier(node)) {
            const s = refSymbol(node)
            if (s && payloadFns.has(s)) { reaches = true; return false }
          }
        }, false)
      }
      if (reaches) { payloadFns.add(sym); changed = true }
    }
  }
  return payloadFns
}

function isNullProtoCreateCall(expr, refSymbol) {
  expr = unwrapExpr(expr)
  if (!expr || !ts.isCallExpression(expr) || expr.questionDotToken || expr.arguments.length !== 1) return false
  if (unwrapExpr(expr.arguments[0])?.kind !== ts.SyntaxKind.NullKeyword) return false
  const callee = unwrapExpr(expr.expression)
  return Boolean(callee && ts.isPropertyAccessExpression(callee) && callee.name.text === 'create'
    && ts.isIdentifier(callee.expression) && callee.expression.text === 'Object'
    && !refSymbol(callee.expression))
}

function findFreshNullDictFactoryFns(source, symbolAt, refSymbol, fileAssigned) {
  // Top-level functions whose EVERY return expression is a fresh
  // `Object.create(null)` dictionary (e.g. `Appeals.tsx`'s `emptyNotices`,
  // `cloneNotices`, `parseNotices`), never a caller parameter or DOM element.
  const candidates = []
  for (const stmt of source.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.body) {
      const sym = symbolAt(stmt.name)
      if (sym && !fileAssigned.has(sym)) candidates.push({ sym, fn: stmt })
    } else if (ts.isVariableStatement(stmt) && (stmt.declarationList.flags & ts.NodeFlags.Const)) {
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
        const sym = symbolAt(decl.name)
        const init = unwrapExpr(decl.initializer)
        if (sym && !fileAssigned.has(sym) && init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          candidates.push({ sym, fn: init })
        }
      }
    }
  }
  const factories = new Set()
  const isFreshExpr = (expr, localFreshSyms) => {
    expr = unwrapExpr(expr)
    if (!expr) return false
    if (isNullProtoCreateCall(expr, refSymbol)) return true
    if (ts.isCallExpression(expr) && !expr.questionDotToken) {
      const callee = unwrapExpr(expr.expression)
      if (callee && ts.isIdentifier(callee) && factories.has(refSymbol(callee))) return true
    }
    if (localFreshSyms && ts.isIdentifier(expr)) {
      return localFreshSyms.has(refSymbol(expr))
    }
    return false
  }
  let changed = true
  while (changed) {
    changed = false
    for (const { sym, fn } of candidates) {
      if (factories.has(sym)) continue
      const localFresh = new Set()
      if (ts.isBlock(fn.body)) {
        visitValue(fn.body, n => {
          if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return false
          if (ts.isVariableStatement(n) && (n.declarationList.flags & ts.NodeFlags.Const)) {
            for (const d of n.declarationList.declarations) {
              if (!ts.isIdentifier(d.name) || !d.initializer) continue
              const s = symbolAt(d.name)
              if (s && s.declarations?.length === 1 && !fileAssigned.has(s) && isFreshExpr(d.initializer, localFresh)) {
                localFresh.add(s)
              }
            }
          }
        }, false)
        let sawReturn = false
        let allFresh = true
        visitValue(fn.body, n => {
          if (!allFresh) return false
          if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return false
          if (ts.isReturnStatement(n)) {
            sawReturn = true
            if (!n.expression || !isFreshExpr(n.expression, localFresh)) allFresh = false
          }
        }, false)
        if (sawReturn && allFresh) { factories.add(sym); changed = true }
      } else if (isFreshExpr(fn.body, null)) {
        factories.add(sym); changed = true
      }
    }
  }
  return factories
}

function isFreshLocalContainerVar(expr, freshFactories, symbolAt, refSymbol, fileAssigned, scanRoot) {
  // Allow dynamic bracket writes `x[k] = v` on freshly constructed local
  // containers (`{}`, `[]`, `Object.create(null)`, `freshDictFactories`
  // calls, or pure array-literal `useRef([])` refs never attached to a JSX
  // `ref={}` attribute) that are never reassigned — these can never alias a
  // DOM element or function parameter.
  expr = unwrapExpr(expr)
  if (!expr || !ts.isIdentifier(expr)) return false
  const sym = refSymbol(expr)
  if (!sym || fileAssigned.has(sym) || sym.declarations?.length !== 1) return false
  const decl = sym.declarations[0]
  if (!ts.isVariableDeclaration(decl) || !decl.initializer) return false
  if (!ts.isVariableDeclarationList(decl.parent) || !(decl.parent.flags & ts.NodeFlags.Const)) return false
  const init = unwrapExpr(decl.initializer)
  if (!init) return false
  if (ts.isObjectLiteralExpression(init) || ts.isArrayLiteralExpression(init)) return true
  if (isNullProtoCreateCall(init, refSymbol)) return true
  if (ts.isCallExpression(init) && !init.questionDotToken) {
    const callee = unwrapExpr(init.expression)
    if (callee && ts.isIdentifier(callee) && freshFactories.has(refSymbol(callee))) return true
  }
  // Allow `const list = arrRef.current` when `arrRef` is `const arrRef = useRef([...])`,
  // never attached to JSX `ref={arrRef}`, and every `arrRef.current = rhs` assigns an array literal.
  if (ts.isPropertyAccessExpression(init) && init.name.text === 'current'
      && ts.isIdentifier(unwrapExpr(init.expression)) && scanRoot) {
    const refSym = refSymbol(unwrapExpr(init.expression))
    if (refSym && !fileAssigned.has(refSym) && refSym.declarations?.length === 1) {
      const refDecl = refSym.declarations[0]
      if (ts.isVariableDeclaration(refDecl) && refDecl.initializer
          && ts.isVariableDeclarationList(refDecl.parent)
          && (refDecl.parent.flags & ts.NodeFlags.Const)) {
        const refInit = unwrapExpr(refDecl.initializer)
        if (refInit && ts.isCallExpression(refInit) && !refInit.questionDotToken
            && isReactImport(unwrapExpr(refInit.expression), symbolAt, 'useRef')
            && refInit.arguments.length >= 1
            && ts.isArrayLiteralExpression(unwrapExpr(refInit.arguments[0]))) {
          let onlyArrayRef = true
          visitValue(scanRoot, n => {
            if (!onlyArrayRef) return false
            if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === refSym) {
              const p = n.parent
              if (p && ts.isJsxExpression(p) && p.parent && ts.isJsxAttribute(p.parent)
                  && p.parent.name.text === 'ref') {
                onlyArrayRef = false; return false
              }
              if (p && ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'current'
                  && p.parent && ts.isBinaryExpression(p.parent)
                  && isAssignmentOperator(p.parent.operatorToken.kind)
                  && p.parent.left === p) {
                if (p.parent.operatorToken.kind !== ts.SyntaxKind.EqualsToken
                    || !ts.isArrayLiteralExpression(unwrapExpr(p.parent.right))) {
                  onlyArrayRef = false; return false
                }
              }
            }
          }, false)
          if (onlyArrayRef) return true
        }
      }
    }
  }
  return false
}

function isSafeFocusOptionsArg(arg) {
  arg = unwrapExpr(arg)
  if (!arg || !ts.isObjectLiteralExpression(arg)) return false
  return arg.properties.every(p => {
    if (!ts.isPropertyAssignment(p)) return false
    const k = ts.isIdentifier(p.name) ? p.name.text : literalStringValue(p.name)
    if (k !== 'preventScroll' && k !== 'focusVisible') return false
    const v = unwrapExpr(p.initializer)
    return Boolean(v && (v.kind === ts.SyntaxKind.TrueKeyword || v.kind === ts.SyntaxKind.FalseKeyword))
  })
}

function isSafeFocusCall(call) {
  if (!call || !ts.isCallExpression(call)) return false
  if (call.arguments.length === 0) return true
  if (call.arguments.length === 1 && !ts.isSpreadElement(call.arguments[0])) {
    return isSafeFocusOptionsArg(call.arguments[0])
  }
  return false
}

function isDeclaredInSource(sym, source) {
  return Boolean(sym && sym.declarations?.some(d => d.getSourceFile() === source))
}

function findSafeDomReadHelpers(source, fileNetworkFns, symbolAt, refSymbol, fileAssigned) {
  // Top-level same-file functions (e.g. `focusControl`, `focusWithoutDisplacing`,
  // `readRectBox`, `snapshotPriorFieldRects`, `isPointerWithinControl`,
  // `isInsideElement`) that NEVER mutate properties/attributes or dispatch
  // clicks/submits on any parameter, and never return a DOM element.
  const SAFE_DOM_METHODS = new Set([
    'focus', 'getBoundingClientRect', 'contains', 'scrollIntoView',
    'matches', 'getAttribute', 'hasAttribute', 'getClientRects',
    'closest', 'querySelector', 'querySelectorAll',
    'nextNode', 'selectNodeContents',
  ])
  const SAFE_DOCUMENT_READ_METHODS = new Set(['createRange', 'createTreeWalker'])
  const DOM_QUERY_RETURNS = new Set([
    'closest', 'querySelector', 'querySelectorAll',
    'createRange', 'createTreeWalker', 'nextNode', 'previousNode',
    'firstChild', 'lastChild', 'parentNode', 'previousSibling', 'nextSibling',
  ])
  const SAFE_GLOBAL_MATH = new Set(['Math', 'Number', 'Date', 'Array', 'String', 'Boolean', 'isFinite', 'isNaN'])
  const candidates = []
  for (const stmt of source.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.body) {
      const sym = symbolAt(stmt.name)
      if (sym && !fileAssigned.has(sym) && !fileNetworkFns.has(sym)) candidates.push({ sym, fn: stmt })
    } else if (ts.isVariableStatement(stmt) && (stmt.declarationList.flags & ts.NodeFlags.Const)) {
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
        const sym = symbolAt(decl.name)
        const init = unwrapExpr(decl.initializer)
        if (sym && !fileAssigned.has(sym) && !fileNetworkFns.has(sym)
            && init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          candidates.push({ sym, fn: init })
        }
      }
    }
  }
  const safeHelpers = new Set()
  let changed = true
  while (changed) {
    changed = false
    for (const { sym, fn } of candidates) {
      if (safeHelpers.has(sym)) continue
      const domVars = new Set()
      for (const p of fn.parameters) collectBindingSymbols(p.name, domVars, symbolAt)
      const localFreshArrays = new Set()
      visitValue(fn.body, n => {
        if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer
            && n.parent && ts.isVariableDeclarationList(n.parent) && (n.parent.flags & ts.NodeFlags.Const)) {
          const init = unwrapExpr(n.initializer)
          const s = symbolAt(n.name)
          if (s && !fileAssigned.has(s) && init && ts.isArrayLiteralExpression(init) && init.elements.length === 0) {
            localFreshArrays.add(s)
          }
        }
      }, false)
      const DOM_RETURN_PROPS = new Set([
        ...FORBIDDEN_DOM_TRAVERSAL_PROPS, 'target', 'currentTarget', 'relatedTarget', 'activeElement',
        'currentNode', 'root', 'startContainer', 'endContainer', 'commonAncestorContainer',
      ])
      function exprMayReturnDom(e) {
        e = unwrapExpr(e)
        if (!e) return false
        if (ts.isIdentifier(e)) return domVars.has(refSymbol(e))
        if (ts.isCallExpression(e)) {
          const c = unwrapExpr(e.expression)
          if (c && ts.isIdentifier(c) && safeHelpers.has(refSymbol(c))) return false
          if (c && ts.isPropertyAccessExpression(c) && DOM_QUERY_RETURNS.has(c.name.text)) return true
          return false
        }
        if (ts.isPropertyAccessExpression(e)) {
          return DOM_RETURN_PROPS.has(e.name.text)
        }
        if (ts.isElementAccessExpression(e)) {
          return exprMayReturnDom(e.expression)
        }
        if (ts.isObjectLiteralExpression(e)) {
          return e.properties.some(p =>
            ts.isSpreadAssignment(p) ? exprMayReturnDom(p.expression)
              : ts.isPropertyAssignment(p) ? exprMayReturnDom(p.initializer)
              : ts.isShorthandPropertyAssignment(p) ? domVars.has(refSymbol(p.name))
              : false)
        }
        if (ts.isArrayLiteralExpression(e)) {
          return e.elements.some(el => exprMayReturnDom(ts.isSpreadElement(el) ? el.expression : el))
        }
        if (ts.isConditionalExpression(e)) {
          return exprMayReturnDom(e.whenTrue) || exprMayReturnDom(e.whenFalse)
        }
        if (ts.isBinaryExpression(e) && [
          ts.SyntaxKind.AmpersandAmpersandToken,
          ts.SyntaxKind.BarBarToken,
          ts.SyntaxKind.QuestionQuestionToken,
        ].includes(e.operatorToken.kind)) {
          return exprMayReturnDom(e.left) || exprMayReturnDom(e.right)
        }
        return false
      }
      // Track any local variable that may hold a DOM element from a parameter or query.
      let domChanged = true
      while (domChanged) {
        domChanged = false
        visitValue(fn.body, n => {
          if (ts.isVariableDeclaration(n) && n.initializer && exprMayReturnDom(n.initializer)) {
            const bound = new Set()
            collectBindingSymbols(n.name, bound, symbolAt)
            for (const b of bound) { if (!domVars.has(b)) { domVars.add(b); domChanged = true } }
          } else if ((ts.isForOfStatement(n) || ts.isForInStatement(n)) && exprMayReturnDom(n.expression)) {
            if (ts.isVariableDeclarationList(n.initializer)) {
              for (const d of n.initializer.declarations) {
                const bound = new Set()
                collectBindingSymbols(d.name, bound, symbolAt)
                for (const b of bound) { if (!domVars.has(b)) { domVars.add(b); domChanged = true } }
              }
            } else {
              const targets = new Set()
              collectWriteTargets(n.initializer, targets, refSymbol, true)
              for (const t of targets) { if (!domVars.has(t)) { domVars.add(t); domChanged = true } }
            }
          } else if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)
              && exprMayReturnDom(n.right)) {
            const targets = new Set()
            collectWriteTargets(n.left, targets, refSymbol, true)
            for (const t of targets) { if (!domVars.has(t)) { domVars.add(t); domChanged = true } }
          }
        }, false)
      }
      let ok = !(!ts.isBlock(fn.body) && exprMayReturnDom(fn.body))
      const isLocalWriteIdent = lhs => {
        if (!lhs || !ts.isIdentifier(lhs)) return false
        const ls = refSymbol(lhs)
        const decls = ls?.declarations
        return Boolean(decls && decls.length > 0
          && decls.every(d => d.getStart() >= fn.getStart() && d.end <= fn.end))
      }
      visitValue(fn.body, n => {
        if (!ok) return false
        if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)
            || ts.isArrowFunction(n) || ts.isFunctionExpression(n) || ts.isFunctionDeclaration(n)
            || ts.isMethodDeclaration(n) || ts.isGetAccessorDeclaration(n) || ts.isSetAccessorDeclaration(n)) {
          ok = false; return false
        }
        if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)) {
          const lhs = unwrapExpr(n.left)
          if (!isLocalWriteIdent(lhs)) {
            ok = false; return false
          }
        }
        if ((ts.isForOfStatement(n) || ts.isForInStatement(n))
            && !ts.isVariableDeclarationList(n.initializer)) {
          const lhs = unwrapExpr(n.initializer)
          if (!isLocalWriteIdent(lhs)) {
            ok = false; return false
          }
        }
        if ((ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n))
            && (n.operator === ts.SyntaxKind.PlusPlusToken || n.operator === ts.SyntaxKind.MinusMinusToken)) {
          const op = unwrapExpr(n.operand)
          if (!isLocalWriteIdent(op)) {
            ok = false; return false
          }
        }
        if (ts.isDeleteExpression(n)) { ok = false; return false }
        if (ts.isReturnStatement(n) && n.expression && exprMayReturnDom(n.expression)) {
          ok = false; return false
        }
        if (ts.isCallExpression(n)) {
          const callee = unwrapExpr(n.expression)
          if (!callee) { ok = false; return false }
          if (ts.isIdentifier(callee)) {
            const cs = refSymbol(callee)
            if (cs && safeHelpers.has(cs)) return
            if (!isDeclaredInSource(cs, source) && SAFE_GLOBAL_MATH.has(callee.text)) return
            ok = false; return false
          }
          if (ts.isPropertyAccessExpression(callee)) {
            const m = callee.name.text
            const base = unwrapExpr(callee.expression)
            if (base && ts.isIdentifier(base) && !isDeclaredInSource(refSymbol(base), source)
                && SAFE_GLOBAL_MATH.has(base.text)) return
            if (m === 'focus') {
              if (!isSafeFocusCall(n)) { ok = false; return false }
              return
            }
            if (m === 'push' && base && ts.isIdentifier(base) && localFreshArrays.has(refSymbol(base))
                && !n.arguments.some(a => exprMayReturnDom(a))) {
              return
            }
            if (SAFE_DOM_METHODS.has(m)) return
            if (SAFE_DOCUMENT_READ_METHODS.has(m) && base && ts.isIdentifier(base) && base.text === 'document'
                && !isDeclaredInSource(refSymbol(base), source)
                && !n.arguments.some(a => ts.isSpreadElement(a))
                && (m === 'createRange' ? n.arguments.length === 0 : n.arguments.length <= 2)) return
            if (m === 'test' && base && ts.isRegularExpressionLiteral(base) && n.arguments.length === 1) return
            if (m === 'matchMedia' && base && ts.isIdentifier(base) && base.text === 'window'
                && !isDeclaredInSource(refSymbol(base), source)) return
            ok = false; return false
          }
          ok = false; return false
        }
      }, false)
      if (ok) { safeHelpers.add(sym); changed = true }
    }
  }
  return safeHelpers
}

function isGlobalWindowRoot(expr, refSymbol, source) {
  expr = unwrapExpr(expr)
  if (!expr) return false
  if (ts.isIdentifier(expr)) {
    return NETWORK_GLOBAL_OWNERS.has(expr.text) && !isDeclaredInSource(refSymbol(expr), source)
  }
  if (ts.isPropertyAccessExpression(expr)) {
    return (WINDOW_ONLY_ALIAS_PROPS.has(expr.name.text) || STRICT_GLOBAL_ALIAS_PROPS.has(expr.name.text))
      && isGlobalWindowRoot(expr.expression, refSymbol, source)
  }
  return false
}

function isSafeObjectHasOwnPropCall(propAccessNode, refSymbol, source) {
  // Allow strictly `Object.prototype.hasOwnProperty.call(obj, key)` (read-only
  // property-existence check identical to `Object.hasOwn`), while refusing
  // every other `Object.prototype` access or mutation (`#3816` `Escalations.tsx`).
  if (propAccessNode.name.text !== 'prototype' || propAccessNode.questionDotToken) return false
  const base = unwrapExpr(propAccessNode.expression)
  if (!(base && ts.isIdentifier(base) && base.text === 'Object'
      && !isDeclaredInSource(refSymbol(base), source))) return false
  const p1 = propAccessNode.parent
  if (!(p1 && ts.isPropertyAccessExpression(p1) && p1.expression === propAccessNode
      && !p1.questionDotToken && p1.name.text === 'hasOwnProperty')) return false
  const p2 = p1.parent
  if (!(p2 && ts.isPropertyAccessExpression(p2) && p2.expression === p1
      && !p2.questionDotToken && p2.name.text === 'call')) return false
  const call = p2.parent
  return Boolean(call && ts.isCallExpression(call) && call.expression === p2
    && !call.questionDotToken && call.arguments.length === 2
    && !call.arguments.some(a => ts.isSpreadElement(a)))
}

function isNumericLiteralOrConst(expr, refSymbol, fileAssigned, seen = new Set()) {
  expr = unwrapExpr(expr)
  if (!expr) return false
  if (ts.isNumericLiteral(expr)) return true
  if (ts.isIdentifier(expr)) {
    const s = refSymbol(expr)
    if (!s || seen.has(s) || fileAssigned.has(s) || s.declarations?.length !== 1) return false
    const d = s.declarations[0]
    if (!ts.isVariableDeclaration(d) || !d.initializer) return false
    if (!ts.isVariableDeclarationList(d.parent) || !(d.parent.flags & ts.NodeFlags.Const)) return false
    seen.add(s)
    return isNumericLiteralOrConst(d.initializer, refSymbol, fileAssigned, seen)
  }
  return false
}

function isFreshLocalUint8ArrayInPureHelper(expr, symbolAt, refSymbol, fileAssigned, root) {
  // Allow bracket writes `bytes[i] = ...` / `bytes[6] = ...` strictly on a
  // locally constructed `const bytes = new Uint8Array(<numeric-length>)` inside
  // a pure non-component helper function (no JSX, no React/session hooks, no
  // network calls — Wave O `EmergencyHandoff.tsx`), never wrapping an external
  // `ArrayBuffer` / `SharedArrayBuffer` / parameter (`[P1-1]`) and never inside
  // a React component.
  expr = unwrapExpr(expr)
  if (!expr || !ts.isIdentifier(expr)) return false
  const sym = refSymbol(expr)
  if (!sym || fileAssigned.has(sym) || sym.declarations?.length !== 1) return false
  const decl = sym.declarations[0]
  if (!ts.isVariableDeclaration(decl) || !decl.initializer) return false
  if (!ts.isVariableDeclarationList(decl.parent) || !(decl.parent.flags & ts.NodeFlags.Const)) return false
  const init = unwrapExpr(decl.initializer)
  if (!init || !ts.isNewExpression(init)) return false
  const callee = unwrapExpr(init.expression)
  if (!(callee && ts.isIdentifier(callee) && callee.text === 'Uint8Array'
      && !isDeclaredInSource(refSymbol(callee), root))) return false
  if (!init.arguments || init.arguments.length !== 1 || ts.isSpreadElement(init.arguments[0])) return false
  if (!isNumericLiteralOrConst(init.arguments[0], refSymbol, fileAssigned)) return false
  let fn = decl.parent
  while (fn && !ts.isFunctionLike(fn)) fn = fn.parent
  if (!fn || !fn.body) return false
  if (expr.getStart() < fn.getStart() || expr.end > fn.end) return false
  let pureHelper = true
  visitValue(fn.body, sub => {
    if (!pureHelper) return false
    if (ts.isJsxElement(sub) || ts.isJsxSelfClosingElement(sub) || ts.isJsxFragment(sub)) {
      pureHelper = false; return false
    }
    if (isAnyReactHook(sub, symbolAt) || isSafeSessionHookCall(sub, symbolAt)) {
      pureHelper = false; return false
    }
    if (ts.isCallExpression(sub)) {
      const c = unwrapExpr(sub.expression)
      if (c && ((ts.isIdentifier(c) && DIRECT_NETWORK_CALLEES.has(c.text))
          || (ts.isPropertyAccessExpression(c) && (DIRECT_NETWORK_CALLEES.has(c.name.text) || c.name.text === 'sendBeacon')))) {
        pureHelper = false; return false
      }
      if (c && ts.isIdentifier(c) && (c.text === 'useDraft' || c.text === 'useInFlight'
          || c.text === 'useRefusal' || c.text === 'useAct')) {
        pureHelper = false; return false
      }
    }
  }, false)
  return pureHelper
}

function isSafeObjectAssignCall(propAccessNode, refSymbol, source) {
  // Allow `Object.assign({}, ...)` when target arg 0 is a fresh object literal
  // (can never mutate an existing DOM button or payload variable).
  const base = unwrapExpr(propAccessNode.expression)
  if (!(base && ts.isIdentifier(base) && base.text === 'Object'
      && !isDeclaredInSource(refSymbol(base), source))) return false
  const call = propAccessNode.parent
  if (!(call && ts.isCallExpression(call) && call.expression === propAccessNode
      && !call.questionDotToken && call.arguments.length >= 1
      && !ts.isSpreadElement(call.arguments[0]))) return false
  const arg0 = unwrapExpr(call.arguments[0])
  return Boolean(arg0 && ts.isObjectLiteralExpression(arg0))
}

function isSafeDocumentElementRead(propAccessNode) {
  // Allow `document.documentElement?.clientHeight` / `clientWidth` / `scrollTop`
  // viewport geometry reads without exposing `document.documentElement` as a
  // DOM query/traversal root.
  let cur = propAccessNode
  while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
  const p = cur.parent
  return Boolean(p && ts.isPropertyAccessExpression(p) && p.expression === cur
    && SAFE_DOC_ELEMENT_PROPS.has(p.name.text) && !isOnAssignmentLhs(p))
}

function checkForbiddenDynamicConstructs(root, filename, symbolAt, refSymbol, fileAssigned) {
  const freshDictFactories = findFreshNullDictFactoryFns(root, symbolAt, refSymbol, fileAssigned)
  visitValue(root, node => {
    if (ts.isImportSpecifier(node) && !node.isTypeOnly) {
      const orig = (node.propertyName ?? node.name).text
      if (orig === 'createElement' || orig === 'cloneElement') {
        throw new Error(`${filename}: unreadable dynamic import ${orig}`)
      }
    } else if (ts.isBindingElement(node)) {
      const prop = node.propertyName ?? node.name
      const name = ts.isIdentifier(prop) ? prop.text : literalStringValue(prop)
      const destructuredFromGlobal = (() => {
        const pat = node.parent
        if (pat && ts.isObjectBindingPattern(pat) && pat.parent
            && ts.isVariableDeclaration(pat.parent) && pat.parent.initializer) {
          return isGlobalWindowRoot(pat.parent.initializer, refSymbol, root)
        }
        return false
      })()
      if (name && (FORBIDDEN_DYNAMIC_NAMES.has(name) || FORBIDDEN_DOM_METHODS.has(name)
          || FORBIDDEN_DOM_PROPS.has(name) || FORBIDDEN_DOM_QUERY_METHODS.has(name)
          || FORBIDDEN_META_METHODS.has(name) || name === 'assign'
          || STRICT_GLOBAL_ALIAS_PROPS.has(name)
          || (WINDOW_ONLY_ALIAS_PROPS.has(name) && destructuredFromGlobal))) {
        throw new Error(`${filename}: unreadable dynamic destructuring of ${name}`)
      }
    } else if (ts.isIdentifier(node) && isValueReadIdentifier(node)) {
      if (FORBIDDEN_DYNAMIC_NAMES.has(node.text)) {
        throw new Error(`${filename}: unreadable dynamic reference ${node.text}`)
      }
      if ((STRICT_GLOBAL_ALIAS_PROPS.has(node.text)
           || (WINDOW_ONLY_ALIAS_PROPS.has(node.text)
               && !NETWORK_GLOBAL_OWNERS.has(node.text)
               && node.text !== 'document' && node.text !== 'navigator'
               && node.text !== 'Object' && node.text !== 'Reflect'))
          && !isDeclaredInSource(refSymbol(node), root)) {
        throw new Error(`${filename}: unreadable dynamic global reference ${node.text}`)
      }
      if (node.text === 'Request') {
        const sym = refSymbol(node)
        const isTypeOnlyDecl = !sym || sym.declarations?.every(d =>
          ts.isTypeAliasDeclaration(d) || ts.isInterfaceDeclaration(d))
        if (isTypeOnlyDecl) {
          throw new Error(`${filename}: unreadable dynamic Request reference ${node.getText()}`)
        }
      }
      const isGlobalIdent = (NETWORK_GLOBAL_OWNERS.has(node.text) || node.text === 'navigator'
        || node.text === 'document' || node.text === 'Object' || node.text === 'Reflect')
        && !isDeclaredInSource(refSymbol(node), root)
      if ((isGlobalIdent || isReactNamespaceOrDefault(node, symbolAt))
          && !(node.parent && ts.isPropertyAccessExpression(node.parent) && node.parent.expression === node)
          && !(node.parent && ts.isElementAccessExpression(node.parent) && node.parent.expression === node)
          && !(node.parent && ts.isTypeOfExpression(node.parent) && node.parent.expression === node)) {
        throw new Error(`${filename}: unreadable dynamic global/React value alias ${node.text}`)
      }
    } else if (ts.isCallExpression(node) && ts.isElementAccessExpression(unwrapExpr(node.expression))) {
      throw new Error(`${filename}: unreadable dynamic bracket call ${node.expression.getText()}()`)
    } else if (ts.isPropertyAccessExpression(node)) {
      const prop = node.name.text
      const base = unwrapExpr(node.expression)
      if (FORBIDDEN_DYNAMIC_NAMES.has(prop)) {
        throw new Error(`${filename}: unreadable dynamic access ${node.getText()}`)
      }
      if (prop === 'Request' && isGlobalWindowRoot(base, refSymbol, root)) {
        throw new Error(`${filename}: unreadable dynamic Request access ${node.getText()}`)
      }
      if (FORBIDDEN_DOM_METHODS.has(prop) || FORBIDDEN_DOM_PROPS.has(prop)) {
        throw new Error(`${filename}: unreadable DOM attribute mutation ${node.getText()}`)
      }
      if (FORBIDDEN_DOM_QUERY_METHODS.has(prop)
          || (FORBIDDEN_DOCUMENT_QUERY_METHODS.has(prop) && isDocumentRoot(base))
          || (FORBIDDEN_DOCUMENT_SUBPROPS.has(prop) && isDocumentRoot(base)
              && !(prop === 'documentElement' && isSafeDocumentElementRead(node)))) {
        throw new Error(`${filename}: unreadable DOM query ${node.getText()}`)
      }
      if (STRICT_GLOBAL_ALIAS_PROPS.has(prop)
          || (WINDOW_ONLY_ALIAS_PROPS.has(prop) && isGlobalWindowRoot(base, refSymbol, root))) {
        throw new Error(`${filename}: unreadable dynamic global alias ${node.getText()}`)
      }
      if ((FORBIDDEN_META_METHODS.has(prop)
           && !(prop === 'prototype' && isSafeObjectHasOwnPropCall(node, refSymbol, root)))
          || (prop === 'assign' && !isSafeObjectAssignCall(node, refSymbol, root))) {
        throw new Error(`${filename}: unreadable dynamic property definition ${node.getText()}`)
      }
      if (base && ts.isIdentifier(base) && base.text === 'Reflect'
          && !isDeclaredInSource(refSymbol(base), root)
          && FORBIDDEN_REFLECT_METHODS.has(prop)) {
        throw new Error(`${filename}: unreadable dynamic Reflect mutation ${node.getText()}`)
      }
    } else if (ts.isElementAccessExpression(node)) {
      const key = literalStringValue(node.argumentExpression)
      const base = unwrapExpr(node.expression)
      if (key !== null) {
        if (FORBIDDEN_DYNAMIC_NAMES.has(key)) {
          throw new Error(`${filename}: unreadable dynamic access ${node.getText()}`)
        }
        if (key === 'Request') {
          throw new Error(`${filename}: unreadable dynamic Request access ${node.getText()}`)
        }
        if (FORBIDDEN_DOM_METHODS.has(key) || FORBIDDEN_DOM_PROPS.has(key)) {
          throw new Error(`${filename}: unreadable DOM attribute mutation ${node.getText()}`)
        }
        if (FORBIDDEN_DOM_QUERY_METHODS.has(key)
            || (FORBIDDEN_DOCUMENT_QUERY_METHODS.has(key) && isDocumentRoot(base))
            || (FORBIDDEN_DOCUMENT_SUBPROPS.has(key) && isDocumentRoot(base))) {
          throw new Error(`${filename}: unreadable DOM query ${node.getText()}`)
        }
        if (STRICT_GLOBAL_ALIAS_PROPS.has(key)
            || (WINDOW_ONLY_ALIAS_PROPS.has(key) && isGlobalWindowRoot(base, refSymbol, root))) {
          throw new Error(`${filename}: unreadable dynamic global alias ${node.getText()}`)
        }
        if (FORBIDDEN_META_METHODS.has(key) || key === 'assign') {
          throw new Error(`${filename}: unreadable dynamic property definition ${node.getText()}`)
        }
        if (base && ts.isIdentifier(base) && base.text === 'Reflect'
            && !isDeclaredInSource(refSymbol(base), root)
            && FORBIDDEN_REFLECT_METHODS.has(key)) {
          throw new Error(`${filename}: unreadable dynamic Reflect mutation ${node.getText()}`)
        }
      } else if (base && ts.isIdentifier(base)
          && (((NETWORK_GLOBAL_OWNERS.has(base.text) || base.text === 'navigator'
                || base.text === 'document' || base.text === 'Object' || base.text === 'Reflect')
               && !isDeclaredInSource(refSymbol(base), root))
              || isReactNamespaceOrDefault(base, symbolAt))) {
        throw new Error(`${filename}: unreadable dynamic bracket access ${node.getText()}`)
      }
    } else if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      if (hasDisabledWriteTarget(node.left)) {
        throw new Error(`${filename}: unreadable DOM disabled mutation ${node.getText()}`)
      }
      const checkDynamicBracketWrite = target => {
        target = unwrapExpr(target)
        if (!target) return
        if (ts.isElementAccessExpression(target) && literalStringValue(target.argumentExpression) === null) {
          if (!isFreshLocalContainerVar(target.expression, freshDictFactories, symbolAt, refSymbol, fileAssigned, root)
              && !isFreshLocalUint8ArrayInPureHelper(target.expression, symbolAt, refSymbol, fileAssigned, root)) {
            throw new Error(`${filename}: unreadable dynamic bracket write ${node.getText()}`)
          }
        } else if (ts.isObjectLiteralExpression(target)) {
          for (const prop of target.properties) {
            if (ts.isPropertyAssignment(prop)) checkDynamicBracketWrite(prop.initializer)
            else if (ts.isSpreadAssignment(prop)) checkDynamicBracketWrite(prop.expression)
          }
        } else if (ts.isArrayLiteralExpression(target)) {
          for (const el of target.elements) {
            if (ts.isOmittedExpression(el)) continue
            checkDynamicBracketWrite(ts.isSpreadElement(el) ? el.expression : el)
          }
        } else if (ts.isBinaryExpression(target) && target.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
          checkDynamicBracketWrite(target.left)
        }
      }
      checkDynamicBracketWrite(node.left)
    } else if ((ts.isForOfStatement(node) || ts.isForInStatement(node))
        && !ts.isVariableDeclarationList(node.initializer)) {
      if (hasDisabledWriteTarget(node.initializer)) {
        throw new Error(`${filename}: unreadable DOM disabled mutation ${node.getText()}`)
      }
      const checkForDynamicBracketWrite = target => {
        target = unwrapExpr(target)
        if (!target) return
        if (ts.isElementAccessExpression(target) && literalStringValue(target.argumentExpression) === null) {
          if (!isFreshLocalContainerVar(target.expression, freshDictFactories, symbolAt, refSymbol, fileAssigned, root)
              && !isFreshLocalUint8ArrayInPureHelper(target.expression, symbolAt, refSymbol, fileAssigned, root)) {
            throw new Error(`${filename}: unreadable dynamic bracket write ${node.getText()}`)
          }
        } else if (ts.isObjectLiteralExpression(target)) {
          for (const prop of target.properties) {
            if (ts.isPropertyAssignment(prop)) checkForDynamicBracketWrite(prop.initializer)
            else if (ts.isSpreadAssignment(prop)) checkForDynamicBracketWrite(prop.expression)
          }
        } else if (ts.isArrayLiteralExpression(target)) {
          for (const el of target.elements) {
            if (ts.isOmittedExpression(el)) continue
            checkForDynamicBracketWrite(ts.isSpreadElement(el) ? el.expression : el)
          }
        } else if (ts.isBinaryExpression(target) && target.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
          checkForDynamicBracketWrite(target.left)
        }
      }
      checkForDynamicBracketWrite(node.initializer)
    } else if (ts.isDeleteExpression(node) && isDisabledPropertyTarget(node.expression)) {
      throw new Error(`${filename}: unreadable DOM disabled deletion ${node.getText()}`)
    }
  })
}

function checkForbiddenComponentConstructs(component, filename, symbolAt, refSymbol, propsObjectSymbol, safeDomReadHelpers, freshDictFactories, fileAssigned) {
  function isReactPropsChildrenRead(node, name) {
    if (name !== 'children' || !propsObjectSymbol) return false
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const base = unwrapExpr(node.expression)
      return Boolean(base && ts.isIdentifier(base) && refSymbol(base) === propsObjectSymbol)
    }
    if (ts.isBindingElement(node) && node.parent && ts.isObjectBindingPattern(node.parent)
        && node.parent.parent && ts.isVariableDeclaration(node.parent.parent)
        && node.parent.parent.initializer) {
      const init = unwrapExpr(node.parent.parent.initializer)
      return Boolean(init && ts.isIdentifier(init) && refSymbol(init) === propsObjectSymbol)
    }
    return false
  }
  function isReadOnlyBoolTest(expr) {
    let cur = expr
    while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
    const p = cur.parent
    if (!p) return false
    if (ts.isPrefixUnaryExpression(p) && p.operator === ts.SyntaxKind.ExclamationToken) return true
    if (ts.isIfStatement(p) && p.expression === cur) return true
    if (ts.isConditionalExpression(p) && p.condition === cur) return true
    if (ts.isCallExpression(p) && p.arguments.length === 1 && p.arguments[0] === cur) {
      const callee = unwrapExpr(p.expression)
      if (callee && ts.isIdentifier(callee) && callee.text === 'Boolean') return true
    }
    if (ts.isBinaryExpression(p) && (p.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken
        || p.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
      return isReadOnlyBoolTest(p)
    }
    if (ts.isBinaryExpression(p) && [
      ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.EqualsEqualsEqualsToken,
      ts.SyntaxKind.ExclamationEqualsToken, ts.SyntaxKind.ExclamationEqualsEqualsToken,
    ].includes(p.operatorToken.kind)) return true
    return false
  }
  function isSafeReadOnlyDomSym(sym) {
    if (!sym || fileAssigned.has(sym)) return false
    let onlySafeReads = true
    visitValue(component.body, n => {
      if (!onlySafeReads) return false
      if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === sym) {
        let p = n.parent
        if (p && ts.isBinaryExpression(p)
            && (p.operatorToken.kind === ts.SyntaxKind.BarBarToken
                || p.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken)
            && p.left === n && unwrapExpr(p.right)?.kind === ts.SyntaxKind.NullKeyword) {
          p = p.parent
        }
        if (p && ts.isCallExpression(p) && p.arguments.includes(n.parent === p ? n : n.parent)) {
          const callee = unwrapExpr(p.expression)
          if (callee && ts.isIdentifier(callee) && safeDomReadHelpers.has(refSymbol(callee))) return
        }
        if (p && ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'focus'
            && p.parent && isSafeFocusCall(p.parent)) return
        if (p && ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'contains'
            && p.parent && ts.isCallExpression(p.parent) && p.parent.expression === p
            && p.parent.arguments.length === 1) return
        if (p && ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'closest'
            && p.parent && ts.isCallExpression(p.parent) && p.parent.expression === p
            && p.parent.arguments.length === 1 && literalStringValue(p.parent.arguments[0]) !== null
            && isReadOnlyBoolTest(p.parent)) return
        if (isReadOnlyBoolTest(n)) return
        onlySafeReads = false
        return false
      }
    }, false)
    return onlySafeReads
  }
  function isSafeReadOnlyQueryChain(propAccessNode) {
    // Allow `control.current?.closest('.escact')`,
    // `control.current?.closest('.escact')?.querySelector('p.refused...')`,
    // `targetEl.closest('...') !== null`, and `ev.target.parentElement` inside
    // a const whose every read is strictly read-only (`.contains(...)`,
    // `.focus(...)`, `.closest('<lit>') !== null`, boolean tests, or verified
    // `safeDomReadHelpers` — zero mutations).
    if (propAccessNode.name.text === 'parentElement') {
      let cur = propAccessNode
      while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
          || (ts.isConditionalExpression(cur.parent)
              && (cur.parent.whenTrue === cur || cur.parent.whenFalse === cur)))) {
        cur = cur.parent
      }
      if (cur.parent && ts.isVariableDeclaration(cur.parent) && ts.isIdentifier(cur.parent.name)
          && cur.parent.initializer === cur
          && cur.parent.parent && ts.isVariableDeclarationList(cur.parent.parent)
          && (cur.parent.parent.flags & ts.NodeFlags.Const)) {
        return isSafeReadOnlyDomSym(symbolAt(cur.parent.name))
      }
      return false
    }
    const call = propAccessNode.parent
    if (!(call && ts.isCallExpression(call) && call.expression === propAccessNode
        && call.arguments.length === 1 && literalStringValue(call.arguments[0]) !== null)) {
      return false
    }
    let cur = call
    while (cur.parent && ts.isPropertyAccessExpression(cur.parent)
        && cur.parent.expression === cur
        && (cur.parent.name.text === 'querySelector' || cur.parent.name.text === 'closest')
        && cur.parent.parent && ts.isCallExpression(cur.parent.parent)
        && cur.parent.parent.expression === cur.parent
        && cur.parent.parent.arguments.length === 1
        && literalStringValue(cur.parent.parent.arguments[0]) !== null) {
      cur = cur.parent.parent
    }
    if (isReadOnlyBoolTest(cur)) return true
    if (propAccessNode.name.text === 'closest' && cur === call
        && cur.parent && ts.isPropertyAccessExpression(cur.parent)
        && cur.parent.expression === cur && cur.parent.name.text === 'contains'
        && cur.parent.parent && ts.isCallExpression(cur.parent.parent)
        && cur.parent.parent.expression === cur.parent
        && cur.parent.parent.arguments.length === 1
        && !ts.isSpreadElement(cur.parent.parent.arguments[0])) {
      return true
    }
    if (cur.parent && ts.isVariableDeclaration(cur.parent) && ts.isIdentifier(cur.parent.name)
        && cur.parent.initializer === cur) {
      return isSafeReadOnlyDomSym(symbolAt(cur.parent.name))
    }
    return false
  }
  visitValue(component.body, node => {
    if (ts.isPropertyAccessExpression(node)
        && (FORBIDDEN_DOCUMENT_QUERY_METHODS.has(node.name.text)
            || (FORBIDDEN_DOM_TRAVERSAL_PROPS.has(node.name.text)
                && !isReactPropsChildrenRead(node, node.name.text)))) {
      if ((node.name.text === 'closest' || node.name.text === 'querySelector'
           || node.name.text === 'parentElement')
          && isSafeReadOnlyQueryChain(node)) {
        return
      }
      throw new Error(`${filename}: unreadable DOM query/traversal ${node.getText()} in acting component`)
    }
    if (ts.isElementAccessExpression(node)) {
      const key = literalStringValue(node.argumentExpression)
      if (key !== null && (FORBIDDEN_DOCUMENT_QUERY_METHODS.has(key)
          || (FORBIDDEN_DOM_TRAVERSAL_PROPS.has(key)
              && !isReactPropsChildrenRead(node, key)))) {
        throw new Error(`${filename}: unreadable DOM query/traversal ${node.getText()} in acting component`)
      }
    }
    if (ts.isBindingElement(node)) {
      const prop = node.propertyName ?? node.name
      const name = ts.isIdentifier(prop) ? prop.text : literalStringValue(prop)
      if (name && (FORBIDDEN_DOCUMENT_QUERY_METHODS.has(name)
          || (FORBIDDEN_DOM_TRAVERSAL_PROPS.has(name)
              && !isReactPropsChildrenRead(node, name)))) {
        throw new Error(`${filename}: unreadable DOM traversal destructuring ${name} in acting component`)
      }
    }
    const checkCompDynamicBracketWrite = (target, ownerNode) => {
      target = unwrapExpr(target)
      if (!target) return
      if (ts.isElementAccessExpression(target) && literalStringValue(target.argumentExpression) === null) {
        if (!isFreshLocalContainerVar(target.expression, freshDictFactories, symbolAt, refSymbol, fileAssigned, component)) {
          throw new Error(`${filename}: unreadable dynamic bracket write ${ownerNode.getText()} in acting component`)
        }
      } else if (ts.isObjectLiteralExpression(target)) {
        for (const prop of target.properties) {
          if (ts.isPropertyAssignment(prop)) checkCompDynamicBracketWrite(prop.initializer, ownerNode)
          else if (ts.isSpreadAssignment(prop)) checkCompDynamicBracketWrite(prop.expression, ownerNode)
        }
      } else if (ts.isArrayLiteralExpression(target)) {
        for (const el of target.elements) {
          if (ts.isOmittedExpression(el)) continue
          checkCompDynamicBracketWrite(ts.isSpreadElement(el) ? el.expression : el, ownerNode)
        }
      } else if (ts.isBinaryExpression(target) && target.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
        checkCompDynamicBracketWrite(target.left, ownerNode)
      }
    }
    if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      checkCompDynamicBracketWrite(node.left, node)
    } else if ((ts.isForOfStatement(node) || ts.isForInStatement(node))
        && !ts.isVariableDeclarationList(node.initializer)) {
      checkCompDynamicBracketWrite(node.initializer, node)
    }
  })
}

function collectJsxItems(body) {
  // Walk all JSX elements inside `body` (including inside nested helpers and
  // `.map(...)` callbacks), recording enclosing positive/negative render
  // conditions. Nested functions NEVER inherit enclosing guards or `seqGuards`
  // (closing hoisted `FunctionDeclaration` and JSX IIFE guard spoofing).
  const items = []
  const nonJsxExprs = []
  const jsxIifesAndDecls = []

  function walkBlock(statements, guards, inJsxContext) {
    const seqGuards = [...guards]
    for (const stmt of statements) {
      walk(stmt, seqGuards, inJsxContext)
      if (ts.isIfStatement(stmt) && !stmt.elseStatement && alwaysExits(stmt.thenStatement)) {
        seqGuards.push({ expr: stmt.expression, negated: true })
      }
    }
  }

  function walk(node, guards, inJsxContext) {
    if (!node || isTypeOnlyNode(node)) return
    if (ts.isBlock(node)) {
      walkBlock(node.statements, guards, inJsxContext)
      return
    }
    if (ts.isIfStatement(node)) {
      walk(node.expression, guards, inJsxContext)
      walk(node.thenStatement, [...guards, { expr: node.expression, negated: false }], inJsxContext)
      if (node.elseStatement) {
        walk(node.elseStatement, [...guards, { expr: node.expression, negated: true }], inJsxContext)
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      walk(node.condition, guards, inJsxContext)
      walk(node.whenTrue, [...guards, { expr: node.condition, negated: false }], inJsxContext)
      walk(node.whenFalse, [...guards, { expr: node.condition, negated: true }], inJsxContext)
      return
    }
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken) {
      walk(node.left, guards, inJsxContext)
      walk(node.right, [...guards, { expr: node.left, negated: false }], inJsxContext)
      return
    }
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.BarBarToken) {
      walk(node.left, guards, inJsxContext)
      walk(node.right, [...guards, { expr: node.left, negated: true }], inJsxContext)
      return
    }
    if (ts.isCallExpression(node) && inJsxContext) {
      const callee = unwrapExpr(node.expression)
      if (callee && (ts.isArrowFunction(callee) || ts.isFunctionExpression(callee))) {
        jsxIifesAndDecls.push(node)
      }
    }
    if (ts.isFunctionDeclaration(node) || ts.isFunctionExpression(node) || ts.isArrowFunction(node)) {
      if (ts.isFunctionDeclaration(node) && inJsxContext) {
        jsxIifesAndDecls.push(node)
      }
      for (const p of node.parameters) walk(p, [], inJsxContext)
      if (node.body) walk(node.body, [], inJsxContext)
      return
    }
    if (ts.isJsxElement(node) || ts.isJsxSelfClosingElement(node)) {
      const opening = ts.isJsxElement(node) ? node.openingElement : node
      const safeProps = new Map()
      const allAttrs = []
      const spreads = []
      let safeDisabled = undefined
      for (const attr of opening.attributes.properties) {
        if (ts.isJsxSpreadAttribute(attr)) {
          safeProps.clear()
          safeDisabled = undefined
          spreads.push(attr.expression)
        } else if (ts.isIdentifier(attr.name)) {
          const attrName = attr.name.text
          const expr = attr.initializer && ts.isJsxExpression(attr.initializer)
            ? attr.initializer.expression : undefined
          safeProps.set(attrName, expr)
          if (attrName === 'disabled') safeDisabled = expr
          allAttrs.push({ name: attrName, expr, initializer: attr.initializer })
        }
      }
      const childExprs = []
      if (ts.isJsxElement(node)) {
        for (const ch of node.children) {
          if (ts.isJsxExpression(ch) && ch.expression) childExprs.push(ch.expression)
        }
      }
      items.push({
        node,
        opening,
        tag: opening.tagName,
        safeProps,
        safeDisabled,
        allAttrs,
        spreads,
        childExprs,
        guards: [...guards],
      })
      for (const attr of allAttrs) {
        if (attr.expr) walk(attr.expr, guards, true)
      }
      for (const sp of spreads) walk(sp, guards, true)
      if (ts.isJsxElement(node)) {
        for (const ch of node.children) {
          if (ts.isJsxExpression(ch) && ch.expression) {
            nonJsxExprs.push({ expr: ch.expression, guards: [...guards], parentTag: opening.tagName })
            walk(ch.expression, guards, true)
          } else {
            walk(ch, guards, true)
          }
        }
      }
      return
    }
    if (ts.isJsxFragment(node)) {
      for (const ch of node.children) {
        if (ts.isJsxExpression(ch) && ch.expression) {
          nonJsxExprs.push({ expr: ch.expression, guards: [...guards], parentTag: null })
          walk(ch.expression, guards, true)
        } else {
          walk(ch, guards, true)
        }
      }
      return
    }
    ts.forEachChild(node, child => walk(child, guards, inJsxContext))
  }

  walk(body, [], false)
  return { items, nonJsxExprs, jsxIifesAndDecls }
}

function panelArming(filename, text) {
  const source = ts.createSourceFile(filename, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX)
  const [diagnostic] = source.parseDiagnostics
  if (diagnostic) {
    const message = ts.flattenDiagnosticMessageText(diagnostic.messageText, '\n')
    throw new Error(`invalid TypeScript in ${filename}: ${message}`)
  }
  // Bind this source file without loading its imports or type libraries.
  // We need the declarations that each reference resolves to, not types.
  const options = { noLib: true, noResolve: true }
  const checker = ts.createProgram([filename], options, {
    ...ts.createCompilerHost(options),
    getSourceFile: name => name === filename ? source : undefined,
  }).getTypeChecker()
  const symbolAt = node => checker.getSymbolAtLocation(node)
  const refSymbol = makeRefSymbol(checker)
  const fileAssigned = assignedSymbols(source, refSymbol)
  const freshDictFactories = findFreshNullDictFactoryFns(source, symbolAt, refSymbol, fileAssigned)
  checkForbiddenDynamicConstructs(source, filename, symbolAt, refSymbol, fileAssigned)
  const fileNetworkFns = findFileNetworkFns(source, symbolAt, refSymbol)
  const safeDomReadHelpers = findSafeDomReadHelpers(source, fileNetworkFns, symbolAt, refSymbol, fileAssigned)
  const fileNetworkBodyParams = computeFileNetworkBodyParams(source, fileNetworkFns, symbolAt, refSymbol, fileAssigned)
  const fileReasonPayloadFns = findFileReasonPayloadFns(source, symbolAt, refSymbol, fileAssigned, fileNetworkBodyParams)
  const hookTupleSyms = findHookTupleSyms(source, symbolAt, refSymbol)
  // Track every top-level symbol whose subtree mentions `useRef`/`React.useRef`
  // (directly or transitively, including helpers like `useStickyRef`, aliased
  // `const mk = useRef`, `{ mk: useRef }`, `useRef.bind(null)`) so audited
  // components refuse ANY non-direct `useRef` usage (`R11 P0-3`).
  const fileUseRefHolders = new Set()
  {
    const topDecls = []
    for (const stmt of source.statements) {
      if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.body) {
        const s = symbolAt(stmt.name)
        if (s) topDecls.push({ sym: s, node: stmt })
      } else if (ts.isClassDeclaration(stmt) && stmt.name) {
        const s = symbolAt(stmt.name)
        if (s) topDecls.push({ sym: s, node: stmt })
      } else if (ts.isVariableStatement(stmt)) {
        for (const decl of stmt.declarationList.declarations) {
          if (!decl.initializer) continue
          const bound = new Set()
          collectBindingSymbols(decl.name, bound, symbolAt)
          for (const s of bound) topDecls.push({ sym: s, node: decl.initializer })
        }
      }
    }
    let urChanged = true
    for (let iter = 0; iter < 32 && urChanged; iter++) {
      urChanged = false
      for (const { sym, node: dNode } of topDecls) {
        if (fileUseRefHolders.has(sym)) continue
        let mentionsUseRef = false
        visitValue(dNode, sub => {
          if (mentionsUseRef) return false
          if (isReactImport(sub, symbolAt, 'useRef')) { mentionsUseRef = true; return false }
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub) && fileUseRefHolders.has(refSymbol(sub))) {
            mentionsUseRef = true; return false
          }
        }, false)
        if (mentionsUseRef) { fileUseRefHolders.add(sym); urChanged = true }
      }
    }
  }

  // Track every top-level symbol whose subtree mentions `useState`, `useReducer`,
  // or `useMemo` (transitively, e.g. `function useStickyBox() { const [b] =
  // useState({ fn: null }); return b }`) so any persistent container returned
  // from a helper hook is audited for in-place mutation (`R12 P0-2`).
  const filePersistentHookHolders = new Set()
  {
    const topDecls = []
    for (const stmt of source.statements) {
      if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.body) {
        const s = symbolAt(stmt.name)
        if (s) topDecls.push({ sym: s, node: stmt })
      } else if (ts.isClassDeclaration(stmt) && stmt.name) {
        const s = symbolAt(stmt.name)
        if (s) topDecls.push({ sym: s, node: stmt })
      } else if (ts.isVariableStatement(stmt)) {
        for (const decl of stmt.declarationList.declarations) {
          if (!decl.initializer) continue
          const bound = new Set()
          collectBindingSymbols(decl.name, bound, symbolAt)
          for (const s of bound) topDecls.push({ sym: s, node: decl.initializer })
        }
      }
    }
    const isPersistentReactHook = sub =>
      isReactImport(sub, symbolAt, 'useState')
      || isReactImport(sub, symbolAt, 'useReducer')
      || isReactImport(sub, symbolAt, 'useMemo')
    let phChanged = true
    for (let iter = 0; iter < 32 && phChanged; iter++) {
      phChanged = false
      for (const { sym, node: dNode } of topDecls) {
        if (filePersistentHookHolders.has(sym)) continue
        let hit = false
        visitValue(dNode, sub => {
          if (hit) return false
          if (isPersistentReactHook(sub)) { hit = true; return false }
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)
              && filePersistentHookHolders.has(refSymbol(sub))) {
            hit = true; return false
          }
        }, false)
        if (hit) { filePersistentHookHolders.add(sym); phChanged = true }
      }
    }
  }

  // Map top-level non-reassigned file functions so we can certify benign
  // non-mutating helpers / hooks (`usePrevious`, display components) while
  // failing closed on any parameter-mutating or module-escaping helper
  // (`stampSig`, `stashRef`, `stashBox`, `rememberCommit`, `useMutatingPrev`).
  const fileTopFnNodes = new Map()
  for (const stmt of source.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.body) {
      const s = symbolAt(stmt.name)
      if (s && !fileAssigned.has(s)) fileTopFnNodes.set(s, stmt)
    } else if (ts.isVariableStatement(stmt) && (stmt.declarationList.flags & ts.NodeFlags.Const)) {
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
        const s = symbolAt(decl.name)
        const init = unwrapExpr(decl.initializer)
        if (s && !fileAssigned.has(s) && init
            && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          fileTopFnNodes.set(s, init)
        }
      }
    }
  }
  const nonMutatingHelperCache = new Map()
  function isNonMutatingFileHelper(fnSym, paramIdx, visiting = new Set()) {
    if (nonMutatingHelperCache.get(fnSym)?.has(paramIdx)) {
      return nonMutatingHelperCache.get(fnSym).get(paramIdx)
    }
    if (visiting.has(fnSym)) return false
    const cacheSet = val => {
      let m = nonMutatingHelperCache.get(fnSym)
      if (!m) { m = new Map(); nonMutatingHelperCache.set(fnSym, m) }
      m.set(paramIdx, val)
      return val
    }
    const fnNode = fileTopFnNodes.get(fnSym)
    if (!fnNode || !fnNode.body || fileNetworkFns.has(fnSym) || isUntrustedImportSymbol(fnSym)) {
      return cacheSet(false)
    }
    if (paramIdx < 0 || paramIdx >= fnNode.parameters.length) return cacheSet(false)
    for (let i = 0; i <= paramIdx; i++) {
      if (fnNode.parameters[i].dotDotDotToken) return cacheSet(false)
    }
    const param = fnNode.parameters[paramIdx]
    if (!ts.isIdentifier(param.name)) return cacheSet(false)
    const paramSym = symbolAt(param.name)
    if (!paramSym || fileAssigned.has(paramSym)) return cacheSet(false)
    const fnAssigned = assignedSymbols(fnNode, refSymbol)
    if (fnAssigned.has(paramSym)) return cacheSet(false)
    const isDeclInFn = sym => {
      const ds = sym?.declarations
      return Boolean(ds && ds.length > 0 && ds.every(d => d.getStart() >= fnNode.getStart() && d.end <= fnNode.end))
    }
    const isFnHookDepArr = arr => {
      if (!arr || !ts.isArrayLiteralExpression(arr)) return false
      let cur = arr
      while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
          || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
          || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
        cur = cur.parent
      }
      const p = cur.parent
      if (!p || !ts.isCallExpression(p) || p.questionDotToken || p.arguments.length < 2 || p.arguments[1] !== cur) {
        return false
      }
      const callee = unwrapExpr(p.expression)
      return Boolean(callee && (
        isReactImport(callee, symbolAt, 'useMemo')
        || isReactImport(callee, symbolAt, 'useCallback')
        || isReactImport(callee, symbolAt, 'useEffect')
        || isReactImport(callee, symbolAt, 'useLayoutEffect')
      ))
    }
    const fnLocalRefs = new Set()
    let hasForbiddenOuterEffect = false
    visitValue(fnNode.body, n => {
      if (hasForbiddenOuterEffect) return false
      if (isDirectNetworkRef(n) || isReactImport(n, symbolAt, 'useContext') || isReactImport(n, symbolAt, 'use')) {
        hasForbiddenOuterEffect = true; return false
      }
      if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        if (s && (fileNetworkFns.has(s) || isUntrustedImportSymbol(s))) {
          hasForbiddenOuterEffect = true; return false
        }
      }
      if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)) {
        const targets = new Set()
        collectWriteTargets(n.left, targets, refSymbol, true)
        for (const t of targets) {
          if (!isDeclInFn(t)) { hasForbiddenOuterEffect = true; return false }
        }
      } else if ((ts.isForOfStatement(n) || ts.isForInStatement(n))
          && !ts.isVariableDeclarationList(n.initializer)) {
        const targets = new Set()
        collectWriteTargets(n.initializer, targets, refSymbol, true)
        for (const t of targets) {
          if (!isDeclInFn(t)) { hasForbiddenOuterEffect = true; return false }
        }
      }
      if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer
          && n.parent && ts.isVariableDeclarationList(n.parent) && (n.parent.flags & ts.NodeFlags.Const)) {
        const init = unwrapExpr(n.initializer)
        if (init && ts.isCallExpression(init) && !init.questionDotToken
            && isReactImport(unwrapExpr(init.expression), symbolAt, 'useRef')) {
          const rs = symbolAt(n.name)
          if (rs && !fnAssigned.has(rs) && !fileAssigned.has(rs)) fnLocalRefs.add(rs)
        }
      }
    }, false)
    if (hasForbiddenOuterEffect) return cacheSet(false)
    // Strict read-usage allowlist (`[P0-5]`): track `paramSym`, any local `const`
    // bindings derived from it, and any `fnLocalRefs` storing it, then require
    // EVERY value-read of EVERY tracked symbol to sit in an allowlisted pure
    // read-only position (never mutated, aliased via `let`/`for-of`/`catch`/
    // defaults, wrapped, or passed to an unverified call).
    const tracked = new Set([paramSym])
    const mentionsTracked = expr => {
      let hit = false
      visitValue(expr, sub => {
        if (hit) return false
        if (ts.isIdentifier(sub) && isValueReadIdentifier(sub) && tracked.has(refSymbol(sub))) {
          hit = true; return false
        }
      }, false)
      return hit
    }
    let trChanged = true
    for (let iter = 0; iter < 16 && trChanged; iter++) {
      trChanged = false
      visitValue(fnNode.body, n => {
        if (ts.isVariableDeclaration(n) && n.initializer
            && n.parent && ts.isVariableDeclarationList(n.parent)
            && Boolean(n.parent.flags & ts.NodeFlags.Const) && mentionsTracked(n.initializer)) {
          const b = new Set()
          collectBindingSymbols(n.name, b, symbolAt)
          for (const s of b) {
            if (!fnAssigned.has(s) && !fileAssigned.has(s) && !tracked.has(s)) {
              tracked.add(s); trChanged = true
            }
          }
        } else if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken
            && mentionsTracked(n.right)) {
          const lhs = unwrapExpr(n.left)
          if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
              && ts.isIdentifier(unwrapExpr(lhs.expression))) {
            const rs = refSymbol(unwrapExpr(lhs.expression))
            if (rs && fnLocalRefs.has(rs) && !tracked.has(rs)) {
              tracked.add(rs); trChanged = true
            }
          }
        }
      }, false)
    }
    const nextVisiting = new Set(visiting)
    nextVisiting.add(fnSym)
    function isStrictHelperReadPos(exprNode, depth = 0) {
      if (depth > 24) return false
      let cur = exprNode
      while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
          || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
          || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
        cur = cur.parent
      }
      if (isOnAssignmentLhs(cur)) return false
      const par = cur.parent
      if (!par) return false
      if ((ts.isPropertyAccessExpression(par) || ts.isElementAccessExpression(par)) && par.expression === cur) {
        return isStrictHelperReadPos(par, depth + 1)
      }
      if (ts.isElementAccessExpression(par) && par.argumentExpression === cur) return true
      if (ts.isPrefixUnaryExpression(par) && par.operand === cur
          && (par.operator === ts.SyntaxKind.ExclamationToken || par.operator === ts.SyntaxKind.PlusToken
              || par.operator === ts.SyntaxKind.MinusToken || par.operator === ts.SyntaxKind.TildeToken)) {
        return true
      }
      if ((ts.isTypeOfExpression(par) || ts.isVoidExpression(par)) && par.expression === cur) return true
      if (ts.isBinaryExpression(par)) {
        const op = par.operatorToken.kind
        if (op === ts.SyntaxKind.EqualsToken && par.right === cur) {
          const lhs = unwrapExpr(par.left)
          if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
              && ts.isIdentifier(unwrapExpr(lhs.expression))) {
            const rs = refSymbol(unwrapExpr(lhs.expression))
            return Boolean(rs && fnLocalRefs.has(rs) && tracked.has(rs))
          }
          return false
        }
        if ([
          ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.EqualsEqualsEqualsToken,
          ts.SyntaxKind.ExclamationEqualsToken, ts.SyntaxKind.ExclamationEqualsEqualsToken,
          ts.SyntaxKind.LessThanToken, ts.SyntaxKind.LessThanEqualsToken,
          ts.SyntaxKind.GreaterThanToken, ts.SyntaxKind.GreaterThanEqualsToken,
          ts.SyntaxKind.InKeyword, ts.SyntaxKind.InstanceOfKeyword,
          ts.SyntaxKind.PlusToken, ts.SyntaxKind.MinusToken,
          ts.SyntaxKind.AsteriskToken, ts.SyntaxKind.SlashToken,
          ts.SyntaxKind.PercentToken, ts.SyntaxKind.AsteriskAsteriskToken,
          ts.SyntaxKind.LessThanLessThanToken, ts.SyntaxKind.GreaterThanGreaterThanToken,
          ts.SyntaxKind.GreaterThanGreaterThanGreaterThanToken,
          ts.SyntaxKind.AmpersandToken, ts.SyntaxKind.BarToken, ts.SyntaxKind.CaretToken,
        ].includes(op)) return true
        if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.BarBarToken
            || op === ts.SyntaxKind.QuestionQuestionToken) {
          return isStrictHelperReadPos(par, depth + 1)
        }
        return false
      }
      if (ts.isConditionalExpression(par)) {
        if (par.condition === cur) return true
        return isStrictHelperReadPos(par, depth + 1)
      }
      if (ts.isTemplateSpan(par) && par.expression === cur) {
        const tmpl = par.parent
        return Boolean(tmpl && ts.isTemplateExpression(tmpl)
          && !(tmpl.parent && ts.isTaggedTemplateExpression(tmpl.parent) && tmpl.parent.template === tmpl))
      }
      if ((ts.isIfStatement(par) || ts.isWhileStatement(par) || ts.isDoStatement(par)
          || ts.isSwitchStatement(par) || ts.isCaseClause(par)) && par.expression === cur) {
        return true
      }
      if (ts.isForStatement(par) && par.condition === cur) return true
      if (ts.isReturnStatement(par) && par.expression === cur) return true
      if (!ts.isBlock(fnNode.body) && par === fnNode && fnNode.body === cur) return true
      if (ts.isArrayLiteralExpression(par) && par.elements.includes(cur)) {
        return isFnHookDepArr(par)
      }
      if (ts.isVariableDeclaration(par) && par.initializer === cur
          && par.parent && ts.isVariableDeclarationList(par.parent)
          && Boolean(par.parent.flags & ts.NodeFlags.Const)
          && (ts.isIdentifier(par.name) || ts.isObjectBindingPattern(par.name))) {
        const bound = new Set()
        collectBindingSymbols(par.name, bound, symbolAt)
        return [...bound].every(b => tracked.has(b))
      }
      if (ts.isCallExpression(par) && !par.questionDotToken && par.arguments.includes(cur)) {
        const callee = unwrapExpr(par.expression)
        if (callee && ts.isIdentifier(callee) && !refSymbol(callee)
            && (callee.text === 'Boolean' || callee.text === 'String' || callee.text === 'Number')) {
          return true
        }
        if (callee && ts.isPropertyAccessExpression(callee) && callee.name.text === 'isArray'
            && ts.isIdentifier(unwrapExpr(callee.expression))
            && unwrapExpr(callee.expression).text === 'Array'
            && !refSymbol(unwrapExpr(callee.expression))) {
          return true
        }
        if (callee && isReactImport(callee, symbolAt, 'useRef') && par.arguments.length === 1) {
          let anc = par
          while (anc.parent && (ts.isParenthesizedExpression(anc.parent) || ts.isAsExpression(anc.parent)
              || ts.isNonNullExpression(anc.parent) || ts.isSatisfiesExpression(anc.parent))) {
            anc = anc.parent
          }
          if (anc.parent && ts.isVariableDeclaration(anc.parent) && anc.parent.initializer === anc
              && ts.isIdentifier(anc.parent.name)) {
            const rs = symbolAt(anc.parent.name)
            return Boolean(rs && fnLocalRefs.has(rs) && tracked.has(rs))
          }
        }
        const argIdx = par.arguments.indexOf(cur)
        if (callee && ts.isIdentifier(callee) && argIdx >= 0
            && !par.arguments.slice(0, argIdx + 1).some(a => ts.isSpreadElement(a))) {
          const cs = refSymbol(callee)
          if (cs && fileTopFnNodes.has(cs) && isNonMutatingFileHelper(cs, argIdx, nextVisiting)) {
            if (par.parent && ts.isExpressionStatement(par.parent)) return true
            return isStrictHelperReadPos(par, depth + 1)
          }
        }
      }
      if (ts.isJsxExpression(par) && par.expression === cur) {
        const gp = par.parent
        if (gp && (ts.isJsxElement(gp) || ts.isJsxFragment(gp))) return true
        if (gp && ts.isJsxAttribute(gp) && gp.initializer === par) {
          const elem = gp.parent && ts.isJsxAttributes(gp.parent) ? gp.parent.parent : null
          if (elem && (ts.isJsxOpeningElement(elem) || ts.isJsxSelfClosingElement(elem))
              && ts.isIdentifier(elem.tagName) && /^[a-z]/.test(elem.tagName.text) && gp.name.text !== 'ref') {
            return true
          }
        }
      }
      return false
    }
    let safe = true
    visitValue(fnNode.body, n => {
      if (!safe) return false
      if (!ts.isIdentifier(n) || !isValueReadIdentifier(n)) return
      const s = refSymbol(n)
      if (!s || !tracked.has(s)) return
      if (fnLocalRefs.has(s)) {
        let cur = n
        while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
        const par = cur.parent
        if (!(par && ts.isPropertyAccessExpression(par) && par.expression === cur && par.name.text === 'current')) {
          safe = false; return false
        }
        let up = par
        while (up.parent && ts.isParenthesizedExpression(up.parent)) up = up.parent
        if (up.parent && ts.isBinaryExpression(up.parent)
            && up.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken
            && up.parent.left === up) {
          return
        }
        if (!isStrictHelperReadPos(par, 0)) { safe = false; return false }
        return
      }
      if (!isStrictHelperReadPos(n, 0)) { safe = false; return false }
    }, false)
    return visiting.size === 0 ? cacheSet(safe) : safe
  }

  const benignRefHookCache = new Map()
  function isBenignNonReasonRefHookFn(fnSym) {
    if (benignRefHookCache.has(fnSym)) return benignRefHookCache.get(fnSym)
    const fnNode = fileTopFnNodes.get(fnSym)
    if (!fnNode || !fnNode.body || fileNetworkFns.has(fnSym) || isUntrustedImportSymbol(fnSym)) {
      benignRefHookCache.set(fnSym, false); return false
    }
    if (fnNode.parameters.some(p => Boolean(p.dotDotDotToken) || !ts.isIdentifier(p.name))) {
      benignRefHookCache.set(fnSym, false); return false
    }
    const paramSyms = new Set()
    for (let i = 0; i < fnNode.parameters.length; i++) {
      if (!isNonMutatingFileHelper(fnSym, i)) {
        benignRefHookCache.set(fnSym, false); return false
      }
      const ps = symbolAt(fnNode.parameters[i].name)
      if (ps) paramSyms.add(ps)
    }
    const isDeclInFn = sym => {
      const ds = sym?.declarations
      return Boolean(ds && ds.length > 0 && ds.every(d => d.getStart() >= fnNode.getStart() && d.end <= fnNode.end))
    }
    const fnAssigned = assignedSymbols(fnNode, refSymbol)
    const localRefs = new Set()
    let ok = true
    visitValue(fnNode.body, n => {
      if (!ok) return false
      if (isReactImport(n, symbolAt, 'useRef')) {
        const call = n.parent
        if (!call || !ts.isCallExpression(call) || call.expression !== n || call.questionDotToken) {
          ok = false; return false
        }
        const decl = call.parent
        if (!decl || !ts.isVariableDeclaration(decl) || decl.initializer !== call || !ts.isIdentifier(decl.name)
            || !decl.parent || !ts.isVariableDeclarationList(decl.parent)
            || !(decl.parent.flags & ts.NodeFlags.Const)) {
          ok = false; return false
        }
        if (call.arguments.length > 1) { ok = false; return false }
        if (call.arguments.length === 1) {
          const arg = unwrapExpr(call.arguments[0])
          const isSafeInit = Boolean(arg && (
            arg.kind === ts.SyntaxKind.NullKeyword || arg.kind === ts.SyntaxKind.UndefinedKeyword
            || arg.kind === ts.SyntaxKind.TrueKeyword || arg.kind === ts.SyntaxKind.FalseKeyword
            || ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg) || ts.isNumericLiteral(arg)
            || (ts.isIdentifier(arg) && ((arg.text === 'undefined' && (!refSymbol(arg) || !isDeclaredInSource(refSymbol(arg), source))) || paramSyms.has(refSymbol(arg))))
          ))
          if (!isSafeInit) { ok = false; return false }
        }
        const rs = symbolAt(decl.name)
        if (!rs || fnAssigned.has(rs) || fileAssigned.has(rs)) { ok = false; return false }
        localRefs.add(rs)
        return
      }
      if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        if (s && s !== fnSym && fileUseRefHolders.has(s)) { ok = false; return false }
      }
      if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)) {
        const targets = new Set()
        collectWriteTargets(n.left, targets, refSymbol, true)
        for (const t of targets) {
          if (!isDeclInFn(t)) { ok = false; return false }
        }
      }
    }, false)
    if (ok) {
      // Strict read-usage allowlist (`[P0-5]`): EVERY value-read of EVERY local
      // `useRef` in `fnNode.body` MUST be strictly `localRef.current` — never
      // aliased (`const a = r; return a`), wrapped (`return [r] as const`),
      // returned bare, or passed as an argument — and `localRef.current` itself
      // may never be member-mutated (`r.current.status = ...`).
      visitValue(fnNode.body, n => {
        if (!ok) return false
        if (!ts.isIdentifier(n) || !isValueReadIdentifier(n)) return
        const s = refSymbol(n)
        if (!s || !localRefs.has(s)) return
        let cur = n
        while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
        const par = cur.parent
        if (!(par && ts.isPropertyAccessExpression(par) && par.expression === cur && par.name.text === 'current')) {
          ok = false; return false
        }
        let up = par
        while (up.parent && (ts.isParenthesizedExpression(up.parent)
            || ts.isAsExpression(up.parent) || ts.isNonNullExpression(up.parent)
            || ts.isSatisfiesExpression(up.parent) || ts.isTypeAssertionExpression(up.parent))) {
          up = up.parent
        }
        if (up.parent && ts.isBinaryExpression(up.parent)
            && up.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken
            && up.parent.left === up) {
          return
        }
        while (up.parent && (ts.isParenthesizedExpression(up.parent)
            || ts.isAsExpression(up.parent) || ts.isNonNullExpression(up.parent)
            || ts.isSatisfiesExpression(up.parent) || ts.isTypeAssertionExpression(up.parent)
            || ((ts.isPropertyAccessExpression(up.parent) || ts.isElementAccessExpression(up.parent))
                && up.parent.expression === up))) {
          up = up.parent
        }
        if (isOnAssignmentLhs(up)) { ok = false; return false }
        if (up.parent && (ts.isDeleteExpression(up.parent)
            || ((ts.isPrefixUnaryExpression(up.parent) || ts.isPostfixUnaryExpression(up.parent))
                && (up.parent.operator === ts.SyntaxKind.PlusPlusToken
                    || up.parent.operator === ts.SyntaxKind.MinusMinusToken)))) {
          ok = false; return false
        }
      }, false)
    }
    benignRefHookCache.set(fnSym, ok)
    return ok
  }

  // Collect file-local `const Ctx = createContext(...)` bindings whose default
  // value contains no network sinks so `<Ctx.Provider>` + `useContext(Ctx)`
  // (e.g. `Holds.tsx::HoldActionSafety`) can be verified while external/unknown
  // providers remain strictly refused.
  const fileLocalContexts = new Set()
  for (const stmt of source.statements) {
    if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
    for (const decl of stmt.declarationList.declarations) {
      if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
      const sym = symbolAt(decl.name)
      if (!sym || fileAssigned.has(sym)) continue
      const init = unwrapExpr(decl.initializer)
      if (!init || !ts.isCallExpression(init) || init.questionDotToken) continue
      if (!isReactImport(unwrapExpr(init.expression), symbolAt, 'createContext')) continue
      let defaultHasNetwork = false
      for (const arg of init.arguments) {
        visitValue(arg, sub => {
          if (defaultHasNetwork) return false
          if (isDirectNetworkRef(sub)) { defaultHasNetwork = true; return false }
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
            const s = refSymbol(sub)
            if (s && (fileNetworkFns.has(s) || isUntrustedImportSymbol(s))) {
              defaultHasNetwork = true; return false
            }
          }
        }, false)
      }
      if (!defaultHasNetwork) fileLocalContexts.add(sym)
    }
  }
  // Track transitive aliases of file-local contexts (`const SafetyAlias = Ctx`),
  // React 19 `use(Ctx)` / `useContext(Ctx)` (including optional `?.` calls),
  // top-level/local custom hooks (`function useSafety() { ... }`, throwing
  // guard hooks `if (!v) throw ...; return v`), aliased hooks (`const read =
  // useSafety`), and object/class method hooks (`Hooks.useSafety()`) so
  // consumer reason-tainting and `compReadsCtx` cannot be evaded (`[R9 P1-1]`,
  // `[P1-2]`, `[P1-4]`).
  function isContextReadHookCallee(callee) {
    return Boolean(callee && (
      isReactImport(callee, symbolAt, 'useContext')
      || isReactImport(callee, symbolAt, 'use')
    ))
  }
  function localProviderContextSymbol(tag, aliasMap) {
    if (ts.isPropertyAccessExpression(tag) && tag.name.text === 'Provider') {
      const base = unwrapExpr(tag.expression)
      if (base && ts.isIdentifier(base)) return aliasMap.get(refSymbol(base)) ?? null
    }
    if (ts.isIdentifier(tag)) {
      return aliasMap.get(refSymbol(tag)) ?? null
    }
    return null
  }
  function localConsumerContextSymbol(tag, aliasMap) {
    if (ts.isPropertyAccessExpression(tag) && tag.name.text === 'Consumer') {
      const base = unwrapExpr(tag.expression)
      if (base && ts.isIdentifier(base)) return aliasMap.get(refSymbol(base)) ?? null
    }
    return null
  }
  function isPureLiteralFallbackExpr(expr, seen = new Set()) {
    expr = unwrapExpr(expr)
    if (!expr) return false
    if (expr.kind === ts.SyntaxKind.NullKeyword
        || expr.kind === ts.SyntaxKind.UndefinedKeyword
        || expr.kind === ts.SyntaxKind.TrueKeyword
        || expr.kind === ts.SyntaxKind.FalseKeyword
        || ts.isStringLiteral(expr)
        || ts.isNoSubstitutionTemplateLiteral(expr)
        || ts.isNumericLiteral(expr)) return true
    if (ts.isIdentifier(expr)) {
      const s = refSymbol(expr)
      if (expr.text === 'undefined' && (!s || !isDeclaredInSource(s, source))) return true
      if (!s) return false
      if (seen.has(s) || fileAssigned.has(s) || fileNetworkFns.has(s) || isUntrustedImportSymbol(s)) return false
      const decls = s.declarations
      if (!decls || decls.length !== 1) return false
      const d = decls[0]
      if (ts.isVariableDeclaration(d) && d.initializer && ts.isVariableDeclarationList(d.parent)
          && (d.parent.flags & ts.NodeFlags.Const)) {
        seen.add(s)
        return isPureLiteralFallbackExpr(d.initializer, seen)
      }
      return false
    }
    if (ts.isObjectLiteralExpression(expr)) {
      return expr.properties.every(prop => {
        if (ts.isPropertyAssignment(prop)) return isPureLiteralFallbackExpr(prop.initializer, seen)
        if (ts.isShorthandPropertyAssignment(prop)) return isPureLiteralFallbackExpr(prop.name, seen)
        return false
      })
    }
    return false
  }
  function isPureThrowStatement(stmt) {
    if (!stmt) return false
    if (ts.isBlock(stmt)) {
      return stmt.statements.length === 1 && isPureThrowStatement(stmt.statements[0])
    }
    if (!ts.isThrowStatement(stmt) || !stmt.expression) return false
    const e = unwrapExpr(stmt.expression)
    if (!e) return false
    if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) return true
    if (ts.isNewExpression(e)) {
      const ctor = unwrapExpr(e.expression)
      if (ctor && ts.isIdentifier(ctor) && !refSymbol(ctor)
          && ['Error', 'TypeError', 'RangeError'].includes(ctor.text)) {
        return (e.arguments ?? []).every(a => !ts.isSpreadElement(a) && isPureLiteralFallbackExpr(a))
      }
    }
    return false
  }
  function isNullishCheckOnSym(expr, targetSym) {
    expr = unwrapExpr(expr)
    if (!expr) return false
    if (ts.isPrefixUnaryExpression(expr) && expr.operator === ts.SyntaxKind.ExclamationToken) {
      const op = unwrapExpr(expr.operand)
      return Boolean(op && ts.isIdentifier(op) && refSymbol(op) === targetSym)
    }
    if (ts.isBinaryExpression(expr)) {
      const opKind = expr.operatorToken.kind
      if (opKind === ts.SyntaxKind.BarBarToken) {
        return isNullishCheckOnSym(expr.left, targetSym) && isNullishCheckOnSym(expr.right, targetSym)
      }
      if (opKind === ts.SyntaxKind.EqualsEqualsToken || opKind === ts.SyntaxKind.EqualsEqualsEqualsToken) {
        const l = unwrapExpr(expr.left)
        const r = unwrapExpr(expr.right)
        const isNullishLit = x => Boolean(x && (x.kind === ts.SyntaxKind.NullKeyword
          || x.kind === ts.SyntaxKind.UndefinedKeyword
          || (ts.isIdentifier(x) && x.text === 'undefined'
              && (!refSymbol(x) || !isDeclaredInSource(refSymbol(x), source)))))
        if (l && ts.isIdentifier(l) && refSymbol(l) === targetSym && isNullishLit(r)) return true
        if (r && ts.isIdentifier(r) && refSymbol(r) === targetSym && isNullishLit(l)) return true
      }
    }
    return false
  }

  const contextAliasToRoot = new Map()
  for (const sym of fileLocalContexts) contextAliasToRoot.set(sym, sym)
  const topReactCtxFnAliases = new Set()
  let ctxAliasChanged = true
  while (ctxAliasChanged) {
    ctxAliasChanged = false
    for (const stmt of source.statements) {
      if (!ts.isVariableStatement(stmt)) continue
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
        const sym = symbolAt(decl.name)
        const init = unwrapExpr(decl.initializer)
        if (!sym || !init) continue
        if (ts.isIdentifier(init)) {
          const root = contextAliasToRoot.get(refSymbol(init))
          if (root && !contextAliasToRoot.has(sym)) {
            contextAliasToRoot.set(sym, root)
            ctxAliasChanged = true
          }
        }
        if ((isContextReadHookCallee(init)
            || (ts.isIdentifier(init) && topReactCtxFnAliases.has(refSymbol(init))))
            && !topReactCtxFnAliases.has(sym)) {
          topReactCtxFnAliases.add(sym)
          ctxAliasChanged = true
        }
      }
    }
  }

  function extractContextContainerEntries(objOrClass) {
    const entries = []
    let hasOpaqueMember = false
    if (ts.isObjectLiteralExpression(objOrClass)) {
      for (const prop of objOrClass.properties) {
        if (ts.isSpreadAssignment(prop)) {
          hasOpaqueMember = true
        } else if (ts.isPropertyAssignment(prop)) {
          const k = ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name)
          entries.push({ key: k, expr: unwrapExpr(prop.initializer) })
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          entries.push({ key: prop.name.text, expr: prop.name })
        } else if (ts.isMethodDeclaration(prop) && prop.body) {
          const k = ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name)
          entries.push({ key: k, fn: prop })
        } else {
          hasOpaqueMember = true
        }
      }
    } else if (ts.isClassDeclaration(objOrClass) || ts.isClassExpression(objOrClass)) {
      for (const mem of objOrClass.members) {
        if (ts.isMethodDeclaration(mem) && mem.body && mem.name) {
          const k = ts.isIdentifier(mem.name) ? mem.name.text : literalStringValue(mem.name)
          entries.push({ key: k, fn: mem })
        } else if (ts.isPropertyDeclaration(mem) && mem.initializer && mem.name) {
          const k = ts.isIdentifier(mem.name) ? mem.name.text : literalStringValue(mem.name)
          entries.push({ key: k, expr: unwrapExpr(mem.initializer) })
        }
      }
    }
    return { entries, hasOpaqueMember }
  }

  function isAllowlistedContextSymbolRead(n, state) {
    // Class-level value-read allowlist on file-local `createContext(...)`
    // symbols (`[P0-2]`, closing `R9-A1..A5` + `R9-A7`): a tracked context
    // symbol in `state.ctxAliases` may ONLY be read as:
    //  1. arg 0 of `useContext(Ctx)` / `use(Ctx)` (or a tracked `reactCtxFns` alias),
    //  2. JSX tag `<Ctx.Provider>`, `<Ctx.Consumer>`, or React 19 `<Ctx>`,
    //  3. `Ctx.displayName` metadata access, or
    //  4. direct `const Alias = Ctx` binding tracked in `state.ctxAliases`.
    let cur = n
    while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
    const par = cur.parent
    if (!par) return false
    if (ts.isCallExpression(par) && par.arguments.length >= 1 && par.arguments[0] === cur) {
      const callee = unwrapExpr(par.expression)
      if (isContextReadHookCallee(callee)
          || (callee && ts.isIdentifier(callee) && state.reactCtxFns.has(refSymbol(callee)))) {
        return true
      }
    }
    if ((ts.isJsxOpeningElement(par) || ts.isJsxSelfClosingElement(par) || ts.isJsxClosingElement(par))
        && par.tagName === cur) {
      return true
    }
    if (ts.isPropertyAccessExpression(par) && par.expression === cur) {
      if (par.name.text === 'displayName') return true
      if ((par.name.text === 'Provider' || par.name.text === 'Consumer')
          && par.parent
          && (ts.isJsxOpeningElement(par.parent) || ts.isJsxSelfClosingElement(par.parent)
              || ts.isJsxClosingElement(par.parent))
          && par.parent.tagName === par) {
        return true
      }
    }
    if (ts.isVariableDeclaration(par) && par.initializer === cur && ts.isIdentifier(par.name)
        && par.parent && ts.isVariableDeclarationList(par.parent)
        && Boolean(par.parent.flags & ts.NodeFlags.Const)
        && state.ctxAliases.has(symbolAt(par.name))) {
      return true
    }
    return false
  }

  function collectContextReaderMention(root, state) {
    let found = false
    const ctxs = new Set()
    visitValue(root, n => {
      if (isContextReadHookCallee(n)) { found = true; return }
      if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        if (!s) return
        if (state.reactCtxFns.has(s)) { found = true; return }
        const ctxRoot = state.ctxAliases.get(s)
        if (ctxRoot && !isAllowlistedContextSymbolRead(n, state)) {
          found = true
          ctxs.add(ctxRoot)
          return
        }
        const hInfo = state.hookToCtxs.get(s)
        if (hInfo) {
          found = true
          for (const x of hInfo.ctxs) ctxs.add(x)
          return
        }
        const cInfo = state.hookContainers.get(s)
        if (cInfo) {
          found = true
          for (const x of cInfo.allCtxs) ctxs.add(x)
        }
      }
    }, false)
    return found ? { ctxs } : null
  }

  function readContextsForCall(callNode, state) {
    if (!callNode || !ts.isCallExpression(callNode)) return null
    const c = unwrapExpr(callNode.expression)
    if (!c) return null
    const notOptional = !callNode.questionDotToken
    if (isContextReadHookCallee(c) || (ts.isIdentifier(c) && state.reactCtxFns.has(refSymbol(c)))) {
      if (callNode.arguments.length >= 1) {
        const a0 = unwrapExpr(callNode.arguments[0])
        const r = a0 && ts.isIdentifier(a0) ? state.ctxAliases.get(refSymbol(a0)) : null
        if (r) return { ctxs: [r], opaque: false, directPassThrough: notOptional }
      }
      return { ctxs: [], opaque: true, directPassThrough: false }
    }
    if (ts.isIdentifier(c)) {
      const info = state.hookToCtxs.get(refSymbol(c))
      if (info) {
        return {
          ctxs: [...info.ctxs],
          opaque: info.opaque,
          directPassThrough: info.directPassThrough && notOptional,
        }
      }
    }
    if (ts.isPropertyAccessExpression(c) || ts.isElementAccessExpression(c)) {
      const base = unwrapExpr(c.expression)
      const propName = ts.isPropertyAccessExpression(c) ? c.name.text : literalStringValue(c.argumentExpression)
      // Handle `useSafety.call(...)` / `useContext.call(...)` / `.apply(...)`.
      if ((propName === 'call' || propName === 'apply') && base) {
        if (isContextReadHookCallee(base) || (ts.isIdentifier(base) && state.reactCtxFns.has(refSymbol(base)))) {
          return { ctxs: [], opaque: true, directPassThrough: false }
        }
        if (ts.isIdentifier(base) && state.hookToCtxs.has(refSymbol(base))) {
          const info = state.hookToCtxs.get(refSymbol(base))
          return { ctxs: [...info.ctxs], opaque: true, directPassThrough: false }
        }
      }
      if (base && ts.isObjectLiteralExpression(base)) {
        const { entries, hasOpaqueMember } = extractContextContainerEntries(base)
        const allCtxs = new Set()
        let opaque = false
        let matched = null
        for (const entry of entries) {
          let info = null
          if (entry.fn) info = analyzeContextHookFn(entry.fn, state)
          else if (entry.expr && (ts.isArrowFunction(entry.expr) || ts.isFunctionExpression(entry.expr)) && entry.expr.body) {
            info = analyzeContextHookFn(entry.expr, state)
          } else if (entry.expr && ts.isIdentifier(entry.expr)) {
            info = state.hookToCtxs.get(refSymbol(entry.expr)) ?? null
          }
          if (!info) continue
          for (const x of info.ctxs) allCtxs.add(x)
          if (info.opaque) opaque = true
          if (entry.key !== null && entry.key === propName) matched = info
          if (entry.key === null) opaque = true
        }
        if (allCtxs.size > 0 || opaque) {
          if (matched && !opaque && !hasOpaqueMember && propName !== null) {
            return { ctxs: [...matched.ctxs], opaque: matched.opaque, directPassThrough: matched.directPassThrough && notOptional }
          }
          return { ctxs: [...allCtxs], opaque: true, directPassThrough: false }
        }
      }
      if (base && ts.isIdentifier(base)) {
        const baseSym = refSymbol(base)
        const container = state.hookContainers.get(baseSym)
        if (container) {
          if (container.opaque || propName === null) {
            return { ctxs: [...container.allCtxs], opaque: true, directPassThrough: false }
          }
          const info = container.props.get(propName)
          if (info) {
            return {
              ctxs: [...info.ctxs],
              opaque: info.opaque,
              directPassThrough: info.directPassThrough && notOptional,
            }
          }
        }
      }
    }
    // Class-level allowlist fallback (`R11 P0-2`): ANY call expression whose
    // callee subtree references a context-reading hook/container (`(0, useContext)(Ctx)`,
    // `(true ? useSafety : useSafety)()`, `useSafety.bind(null)()`, etc.) fails
    // closed as an opaque context read.
    const fallback = collectContextReaderMention(callNode.expression, state)
    if (fallback) {
      return { ctxs: [...fallback.ctxs], opaque: true, directPassThrough: false }
    }
    return null
  }

  function collectUnallowlistedContextReaderReads(rootNode, state, skipNodes = null) {
    // Class-level value-read allowlist for context-reading symbols (`R11 P0-2`,
    // `R12 P0-1`): scan BOTH `parameters` (default initializers like
    // `readCtx = useContext` / `{ readCtx = useSafety }`) and `body`. Any read
    // of `useContext`, `use`, `reactCtxFns`, `hookToCtxs`, or `hookContainers`
    // that is NOT (i) a direct `CallExpression` callee, (ii) a direct member
    // access on a tracked hook container immediately called or bound to a
    // simple alias, or (iii) a direct alias/container-entry RHS fails closed.
    const bad = []
    function scanNode(n) {
      if (skipNodes && skipNodes.has(n)) return false
      const isDirectHook = (!ts.isIdentifier(n) || isValueReadIdentifier(n)) && isContextReadHookCallee(n)
      let isContainerId = false
      let isTrackedId = false
      if (!isDirectHook && ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        if (s) {
          if (state.ctxAliases.has(s)) {
            if (!isAllowlistedContextSymbolRead(n, state)) bad.push(n)
            return
          }
          isContainerId = state.hookContainers.has(s)
          isTrackedId = isContainerId || state.reactCtxFns.has(s) || state.hookToCtxs.has(s)
        }
      }
      if (!isDirectHook && !isTrackedId) return
      let cur = n
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const par = cur.parent
      if (!par) { bad.push(n); return }
      if (ts.isCallExpression(par) && par.expression === cur) return
      if (isContainerId && (ts.isPropertyAccessExpression(par) || ts.isElementAccessExpression(par))
          && par.expression === cur) {
        let up = par
        while (up.parent && ts.isParenthesizedExpression(up.parent)) up = up.parent
        const upPar = up.parent
        if (upPar && ts.isCallExpression(upPar) && upPar.expression === up) return
        if (upPar && ts.isVariableDeclaration(upPar) && upPar.initializer === up && ts.isIdentifier(upPar.name)) return
      }
      if (ts.isVariableDeclaration(par) && par.initializer === cur
          && (ts.isIdentifier(par.name) || ts.isObjectBindingPattern(par.name))) {
        return
      }
      if ((ts.isPropertyAssignment(par) && par.initializer === cur)
          || (ts.isShorthandPropertyAssignment(par) && par.name === cur)) {
        const obj = par.parent
        if (obj && ts.isObjectLiteralExpression(obj)) {
          let up = obj
          while (up.parent && ts.isParenthesizedExpression(up.parent)) up = up.parent
          if (up.parent && ts.isVariableDeclaration(up.parent) && up.parent.initializer === up
              && ts.isIdentifier(up.parent.name)) {
            return
          }
          if (up.parent && (ts.isPropertyAccessExpression(up.parent) || ts.isElementAccessExpression(up.parent))
              && up.parent.expression === up) {
            return
          }
        }
      }
      bad.push(n)
    }
    if (ts.isFunctionLike(rootNode)) {
      for (const p of rootNode.parameters) visitValue(p, scanNode, false)
      if (rootNode.body) visitValue(rootNode.body, scanNode, false)
    } else {
      visitValue(rootNode, scanNode, false)
    }
    return bad
  }

  function analyzeContextHookFn(fn, state) {
    if (!fn || !fn.body) return null
    const foundCtxs = new Set()
    let opaque = false
    const badReads = collectUnallowlistedContextReaderReads(fn, state)
    if (badReads.length > 0) {
      opaque = true
      for (const badNode of badReads) {
        if (!ts.isIdentifier(badNode)) continue
        const s = refSymbol(badNode)
        if (!s) continue
        const ctxRoot = state.ctxAliases.get(s)
        if (ctxRoot) foundCtxs.add(ctxRoot)
        const hInfo = state.hookToCtxs.get(s)
        if (hInfo) for (const x of hInfo.ctxs) foundCtxs.add(x)
        const cInfo = state.hookContainers.get(s)
        if (cInfo) for (const x of cInfo.allCtxs) foundCtxs.add(x)
      }
    }
    const scanHookSub = sub => {
      if (ts.isCallExpression(sub)) {
        const res = readContextsForCall(sub, state)
        if (res) {
          for (const x of res.ctxs) foundCtxs.add(x)
          if (res.opaque) opaque = true
        }
      } else if (ts.isJsxOpeningElement(sub) || ts.isJsxSelfClosingElement(sub)) {
        const consCtx = localConsumerContextSymbol(sub.tagName, state.ctxAliases)
        if (consCtx) { foundCtxs.add(consCtx); opaque = true }
        else if (ts.isPropertyAccessExpression(sub.tagName) && sub.tagName.name.text === 'Consumer') {
          opaque = true
        }
      }
    }
    for (const p of fn.parameters) visitValue(p, scanHookSub, false)
    visitValue(fn.body, scanHookSub, false)
    if (foundCtxs.size === 0 && !opaque) return null

    function isDirectPassThroughExpr(expr) {
      expr = unwrapExpr(expr)
      if (!expr) return false
      if (ts.isBinaryExpression(expr)
          && (expr.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken
              || expr.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
        return isPureLiteralFallbackExpr(expr.right) && isDirectPassThroughExpr(expr.left)
      }
      if (ts.isCallExpression(expr) && !expr.questionDotToken) {
        const res = readContextsForCall(expr, state)
        return Boolean(res && !res.opaque && res.directPassThrough && res.ctxs.length === 1)
      }
      return false
    }

    let directPassThrough = false
    if (!opaque && foundCtxs.size === 1) {
      if (!ts.isBlock(fn.body)) {
        directPassThrough = isDirectPassThroughExpr(fn.body)
      } else {
        const stmts = fn.body.statements
        if (stmts.length === 1 && ts.isReturnStatement(stmts[0]) && stmts[0].expression) {
          directPassThrough = isDirectPassThroughExpr(stmts[0].expression)
        } else if (stmts.length === 3
            && ts.isVariableStatement(stmts[0])
            && (stmts[0].declarationList.flags & ts.NodeFlags.Const)
            && stmts[0].declarationList.declarations.length === 1
            && ts.isIdentifier(stmts[0].declarationList.declarations[0].name)
            && stmts[0].declarationList.declarations[0].initializer
            && isDirectPassThroughExpr(stmts[0].declarationList.declarations[0].initializer)
            && ts.isIfStatement(stmts[1])
            && !stmts[1].elseStatement
            && ts.isReturnStatement(stmts[2])
            && stmts[2].expression) {
          // Throwing guard hook: `const v = useContext(Ctx); if (!v) throw new Error(...); return v`
          const vDecl = stmts[0].declarationList.declarations[0]
          const vSym = symbolAt(vDecl.name)
          const retExpr = unwrapExpr(stmts[2].expression)
          if (vSym && !fileAssigned.has(vSym)
              && isNullishCheckOnSym(stmts[1].expression, vSym)
              && isPureThrowStatement(stmts[1].thenStatement)
              && retExpr && ts.isIdentifier(retExpr) && refSymbol(retExpr) === vSym) {
            directPassThrough = true
          }
        }
      }
    }
    return { ctxs: foundCtxs, opaque, directPassThrough }
  }

  function collectContextStateInScope(bodyNode, baseState) {
    const state = {
      ctxAliases: new Map(baseState.ctxAliases),
      reactCtxFns: new Set(baseState.reactCtxFns),
      hookToCtxs: new Map(baseState.hookToCtxs),
      hookContainers: new Map(baseState.hookContainers),
    }
    const fnCandidates = []
    const aliasVarDecls = []
    const containerDecls = []
    const assignExprs = []
    const visitScope = bodyNode === source
      ? cb => { for (const stmt of source.statements) cb(stmt) }
      : cb => visitValue(bodyNode, cb, false)

    visitScope(n => {
      if (ts.isFunctionDeclaration(n) && n.name && n.body) {
        const sym = symbolAt(n.name)
        if (sym) fnCandidates.push({ sym, fn: n })
      } else if (ts.isClassDeclaration(n) && n.name) {
        const sym = symbolAt(n.name)
        if (sym) containerDecls.push({ sym, node: n })
      } else if (ts.isExpressionStatement(n)) {
        const u = unwrapExpr(n.expression)
        if (u && ts.isBinaryExpression(u) && isAssignmentOperator(u.operatorToken.kind)) {
          assignExprs.push({ left: u.left, right: u.right })
        }
      } else if (bodyNode !== source && ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)) {
        assignExprs.push({ left: n.left, right: n.right })
      } else if (ts.isVariableStatement(n)) {
        for (const decl of n.declarationList.declarations) {
          if (!decl.initializer) continue
          const init = unwrapExpr(decl.initializer)
          if (!init) continue
          if (ts.isIdentifier(decl.name)) {
            const sym = symbolAt(decl.name)
            if (!sym) continue
            if ((ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
              fnCandidates.push({ sym, fn: init })
            } else if (ts.isObjectLiteralExpression(init) || ts.isClassExpression(init)) {
              containerDecls.push({ sym, node: init })
            } else {
              aliasVarDecls.push({ decl, sym, init })
            }
          } else if (ts.isObjectBindingPattern(decl.name) || ts.isArrayBindingPattern(decl.name)) {
            aliasVarDecls.push({ decl, sym: null, init })
          }
        }
      } else if (bodyNode !== source && ts.isVariableDeclaration(n) && n.initializer) {
        const init = unwrapExpr(n.initializer)
        if (!init) return
        if (ts.isIdentifier(n.name)) {
          const sym = symbolAt(n.name)
          if (!sym) return
          if ((ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
            fnCandidates.push({ sym, fn: init })
          } else if (ts.isObjectLiteralExpression(init) || ts.isClassExpression(init)) {
            containerDecls.push({ sym, node: init })
          } else {
            aliasVarDecls.push({ decl: n, sym, init })
          }
        } else if (ts.isObjectBindingPattern(n.name) || ts.isArrayBindingPattern(n.name)) {
          aliasVarDecls.push({ decl: n, sym: null, init })
        }
      }
    })

    function isDirectContextValueInit(expr) {
      expr = unwrapExpr(expr)
      if (!expr) return false
      if (ts.isBinaryExpression(expr)
          && (expr.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken
              || expr.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
        return isDirectContextValueInit(expr.left)
      }
      if (ts.isCallExpression(expr) && !expr.questionDotToken) {
        const res = readContextsForCall(expr, state)
        return Boolean(res && !res.opaque && res.directPassThrough)
      }
      return false
    }

    let changed = true
    for (let iter = 0; iter < 32 && changed; iter++) {
      changed = false
      // 1. Propagate aliases (context aliases, React hook aliases, hook aliases,
      //    container aliases, destructuring, and class-level opaque fallback).
      for (const { decl, sym, init } of aliasVarDecls) {
        let handled = false
        if (sym) {
          if (ts.isIdentifier(init)) {
            const srcSym = refSymbol(init)
            const root = state.ctxAliases.get(srcSym)
            if (root) {
              handled = true
              if (!state.ctxAliases.has(sym)) { state.ctxAliases.set(sym, root); changed = true }
            }
            if (state.reactCtxFns.has(srcSym)) {
              handled = true
              if (!state.reactCtxFns.has(sym)) { state.reactCtxFns.add(sym); changed = true }
            }
            const hInfo = state.hookToCtxs.get(srcSym)
            if (hInfo) {
              handled = true
              const prev = state.hookToCtxs.get(sym)
              if (!prev || prev.ctxs.size !== hInfo.ctxs.size
                  || prev.opaque !== hInfo.opaque || prev.directPassThrough !== hInfo.directPassThrough) {
                state.hookToCtxs.set(sym, { ctxs: new Set(hInfo.ctxs), opaque: hInfo.opaque, directPassThrough: hInfo.directPassThrough })
                changed = true
              }
            }
            const cInfo = state.hookContainers.get(srcSym)
            if (cInfo) {
              handled = true
              const prev = state.hookContainers.get(sym)
              if (!prev || prev.props.size !== cInfo.props.size
                  || prev.allCtxs.size !== cInfo.allCtxs.size || prev.opaque !== cInfo.opaque) {
                state.hookContainers.set(sym, cInfo)
                changed = true
              }
            }
          } else if (isContextReadHookCallee(init)) {
            handled = true
            if (!state.reactCtxFns.has(sym)) { state.reactCtxFns.add(sym); changed = true }
          } else if (ts.isPropertyAccessExpression(init) || ts.isElementAccessExpression(init)) {
            const base = unwrapExpr(init.expression)
            const propName = ts.isPropertyAccessExpression(init) ? init.name.text : literalStringValue(init.argumentExpression)
            if (base && ts.isObjectLiteralExpression(base)) {
              const { entries, hasOpaqueMember } = extractContextContainerEntries(base)
              const allCtxs = new Set()
              let opaque = false
              let matched = null
              for (const entry of entries) {
                let info = null
                if (entry.fn) info = analyzeContextHookFn(entry.fn, state)
                else if (entry.expr && (ts.isArrowFunction(entry.expr) || ts.isFunctionExpression(entry.expr)) && entry.expr.body) {
                  info = analyzeContextHookFn(entry.expr, state)
                } else if (entry.expr && ts.isIdentifier(entry.expr)) {
                  info = state.hookToCtxs.get(refSymbol(entry.expr)) ?? null
                }
                if (!info) continue
                for (const x of info.ctxs) allCtxs.add(x)
                if (info.opaque) opaque = true
                if (entry.key !== null && entry.key === propName) matched = info
                if (entry.key === null) opaque = true
              }
              if (allCtxs.size > 0 || opaque) {
                handled = true
                const target = (matched && !opaque && !hasOpaqueMember && propName !== null)
                  ? { ctxs: new Set(matched.ctxs), opaque: matched.opaque, directPassThrough: matched.directPassThrough }
                  : { ctxs: allCtxs, opaque: true, directPassThrough: false }
                const prev = state.hookToCtxs.get(sym)
                if (!prev || prev.ctxs.size !== target.ctxs.size
                    || prev.opaque !== target.opaque || prev.directPassThrough !== target.directPassThrough) {
                  state.hookToCtxs.set(sym, target); changed = true
                }
              }
            } else if (base && ts.isIdentifier(base)) {
              const cInfo = state.hookContainers.get(refSymbol(base))
              if (cInfo) {
                const entry = propName !== null ? cInfo.props.get(propName) : null
                const target = entry ?? ((cInfo.opaque || propName === null) && (cInfo.allCtxs.size > 0 || cInfo.opaque)
                  ? { ctxs: new Set(cInfo.allCtxs), opaque: true, directPassThrough: false }
                  : null)
                if (target) {
                  handled = true
                  const prev = state.hookToCtxs.get(sym)
                  if (!prev || prev.ctxs.size !== target.ctxs.size
                      || prev.opaque !== target.opaque || prev.directPassThrough !== target.directPassThrough) {
                    state.hookToCtxs.set(sym, target); changed = true
                  }
                }
              }
            }
          }
        } else if (ts.isObjectBindingPattern(decl.name) && ts.isIdentifier(init)) {
          const cInfo = state.hookContainers.get(refSymbol(init))
          if (cInfo) {
            handled = true
            for (const el of decl.name.elements) {
              if (!ts.isIdentifier(el.name)) continue
              const bSym = symbolAt(el.name)
              if (!bSym) continue
              const propNode = el.propertyName ?? el.name
              const pname = el.dotDotDotToken ? null : (ts.isIdentifier(propNode) ? propNode.text : literalStringValue(propNode))
              const entry = pname !== null ? cInfo.props.get(pname) : null
              const target = entry ?? ((cInfo.opaque || pname === null) && (cInfo.allCtxs.size > 0 || cInfo.opaque)
                ? { ctxs: new Set(cInfo.allCtxs), opaque: true, directPassThrough: false }
                : null)
              if (target) {
                const prev = state.hookToCtxs.get(bSym)
                if (!prev || prev.ctxs.size !== target.ctxs.size
                    || prev.opaque !== target.opaque || prev.directPassThrough !== target.directPassThrough) {
                  state.hookToCtxs.set(bSym, target); changed = true
                }
              }
            }
          }
        }
        // Class-level opaque propagation (`R11 P0-2b`): any non-direct binding
        // whose initializer mentions a context-reading symbol (`const b =
        // useSafety.bind(null)`, `const [arrSafety] = [useSafety]`, ternaries,
        // commas, etc.) — other than a clean direct context value read — taints
        // all bound symbols as opaque context hooks.
        if (!handled && !isDirectContextValueInit(init)) {
          const mention = collectContextReaderMention(init, state)
          if (mention) {
            const bound = new Set()
            collectBindingSymbols(decl.name, bound, symbolAt)
            for (const bSym of bound) {
              const prev = state.hookToCtxs.get(bSym)
              const target = { ctxs: new Set(mention.ctxs), opaque: true, directPassThrough: false }
              if (!prev || prev.ctxs.size !== target.ctxs.size
                  || prev.opaque !== target.opaque || prev.directPassThrough !== target.directPassThrough) {
                state.hookToCtxs.set(bSym, target); changed = true
              }
            }
          }
        }
      }
      // 1b. Propagate assignments whose RHS mentions a context reader or unallowlisted
      //     context symbol (`let C; C = HoldActionSafety.Consumer`, `box.C = Ctx.Consumer`).
      for (const { left, right } of assignExprs) {
        const mention = collectContextReaderMention(right, state)
        if (!mention) continue
        const targets = new Set()
        collectWriteTargets(left, targets, refSymbol, true)
        const uLeft = unwrapExpr(left)
        if (uLeft && !ts.isIdentifier(uLeft)) {
          visitValue(uLeft, sub => {
            if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
              const s = refSymbol(sub)
              if (s) targets.add(s)
            }
          }, true)
        }
        for (const tSym of targets) {
          const prev = state.hookToCtxs.get(tSym)
          const target = { ctxs: new Set(mention.ctxs), opaque: true, directPassThrough: false }
          if (!prev || prev.ctxs.size !== target.ctxs.size
              || prev.opaque !== target.opaque || prev.directPassThrough !== target.directPassThrough) {
            state.hookToCtxs.set(tSym, target); changed = true
          }
        }
      }
      // 2. Analyze function/arrow hook candidates.
      for (const { sym, fn } of fnCandidates) {
        const res = analyzeContextHookFn(fn, state)
        if (!res) continue
        const prev = state.hookToCtxs.get(sym)
        if (!prev || res.ctxs.size !== prev.ctxs.size
            || res.opaque !== prev.opaque || res.directPassThrough !== prev.directPassThrough) {
          state.hookToCtxs.set(sym, res)
          changed = true
        }
      }
      // 3. Analyze object/class hook containers (`const Hooks = { useSafety: () => useContext(Ctx) }`).
      for (const { sym, node: cNode } of containerDecls) {
        const { entries, hasOpaqueMember } = extractContextContainerEntries(cNode)
        const props = new Map()
        const allCtxs = new Set()
        let opaque = false
        for (const entry of entries) {
          let info = null
          if (entry.fn) {
            info = analyzeContextHookFn(entry.fn, state)
          } else if (entry.expr) {
            if ((ts.isArrowFunction(entry.expr) || ts.isFunctionExpression(entry.expr)) && entry.expr.body) {
              info = analyzeContextHookFn(entry.expr, state)
            } else if (ts.isIdentifier(entry.expr)) {
              const es = refSymbol(entry.expr)
              if (state.hookToCtxs.has(es)) info = state.hookToCtxs.get(es)
              else if (isContextReadHookCallee(entry.expr) || state.reactCtxFns.has(es)) {
                info = { ctxs: new Set(), opaque: true, directPassThrough: false }
              }
            } else if (isContextReadHookCallee(entry.expr)) {
              info = { ctxs: new Set(), opaque: true, directPassThrough: false }
            } else {
              const mention = collectContextReaderMention(entry.expr, state)
              if (mention) info = { ctxs: new Set(mention.ctxs), opaque: true, directPassThrough: false }
            }
          }
          if (!info) continue
          for (const x of info.ctxs) allCtxs.add(x)
          if (info.opaque) opaque = true
          if (entry.key === null) opaque = true
          else props.set(entry.key, info)
        }
        if (props.size === 0 && allCtxs.size === 0 && !opaque) continue
        if (hasOpaqueMember) opaque = true
        const prev = state.hookContainers.get(sym)
        if (!prev || prev.props.size !== props.size
            || prev.allCtxs.size !== allCtxs.size || prev.opaque !== opaque) {
          state.hookContainers.set(sym, { props, allCtxs, opaque })
          changed = true
        }
      }
    }
    return state
  }

  const topContextState = collectContextStateInScope(source, {
    ctxAliases: contextAliasToRoot,
    reactCtxFns: topReactCtxFnAliases,
    hookToCtxs: new Map(),
    hookContainers: new Map(),
  })
  // Collect any file-local context symbol read outside allowlisted positions at
  // module scope (outside top-level function bodies, which are audited with
  // their own `localCtxState` in `collectUnallowlistedContextReaderReads`).
  // Closes module-scope concealment (`arr.push(Ctx.Consumer)`,
  // `const SafetyConsumer = Ctx.Consumer`, `const { Consumer } = Ctx`,
  // `const Box = { C: Ctx.Consumer }`, `Object.assign(box, { C: Ctx.Consumer })`).
  const fileTopUnallowlistedCtxSyms = new Set()
  function collectLocalContextState(bodyNode) {
    return collectContextStateInScope(bodyNode, topContextState)
  }
  function populateFileTopUnallowlistedCtxSyms() {
    if (fileLocalContexts.size === 0) return
    const allowedTopFns = new Set([...fileTopFnNodes.values(), ...components.keys()])
    const NON_MUTATING_COLLECTION_READS = new Set([
      'map', 'flatMap', 'filter', 'some', 'every', 'find', 'findIndex',
      'slice', 'concat', 'join', 'includes', 'indexOf', 'lastIndexOf',
      'get', 'has', 'keys', 'values', 'entries', 'at',
    ])
    const addCtxRefs = (ctxs, opaque) => {
      if (opaque || ctxs.size === 0) {
        for (const c of fileLocalContexts) fileTopUnallowlistedCtxSyms.add(c)
      } else {
        for (const c of ctxs) fileTopUnallowlistedCtxSyms.add(c)
      }
    }
    const isTopAuditedJsxTag = id => Boolean(
      id.parent
      && (ts.isJsxOpeningElement(id.parent) || ts.isJsxSelfClosingElement(id.parent)
          || ts.isJsxClosingElement(id.parent))
      && id.parent.tagName === id
      && ts.isIdentifier(id)
      && (fileTopFnNodes.has(refSymbol(id)) || childComponents.has(refSymbol(id)))
    )
    // Rules-of-Hooks 3-clause enclosing-function allowlist (`R12 [P0-1]`):
    // every context-reading `CallExpression` across `source` must sit directly
    // inside (1) a top-level function/component/hook (`allowedTopFns`, including
    // `memo`/`forwardRef` components), (2) a tracked local named hook in
    // `state.hookToCtxs`, or (3) a `MethodDeclaration` or `PropertyAssignment`/
    // `PropertyDeclaration` arrow/function directly inside a tracked `const`/
    // `class` `hookContainers` declaration — NEVER a `GetAccessorDeclaration`
    // (`get val()`), bare top-level call, or anonymous callback (`saveFn(() => ...)`,
    // `arr.push(() => ...)`).
    const isTrackedConstBinding = (exprNode, targetSet, fnAssigned) => {
      let cur = exprNode
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const vd = cur.parent
      if (!vd || !ts.isVariableDeclaration(vd) || vd.initializer !== cur || !ts.isIdentifier(vd.name)) return false
      if (!vd.parent || !ts.isVariableDeclarationList(vd.parent) || !(vd.parent.flags & ts.NodeFlags.Const)) return false
      const sym = symbolAt(vd.name)
      return Boolean(sym && targetSet.has(sym) && !fileAssigned.has(sym) && (!fnAssigned || !fnAssigned.has(sym)))
    }
    const isAllowedContextCallEnclosingFn = (encFn, state, fnAssigned) => {
      if (!encFn) return false
      if (allowedTopFns.has(encFn)) return true
      if (ts.isFunctionDeclaration(encFn) && encFn.name) {
        const s = symbolAt(encFn.name)
        if (s && state.hookToCtxs.has(s) && !fileAssigned.has(s) && (!fnAssigned || !fnAssigned.has(s))) {
          return true
        }
      }
      if ((ts.isArrowFunction(encFn) || ts.isFunctionExpression(encFn))
          && isTrackedConstBinding(encFn, state.hookToCtxs, fnAssigned)) {
        return true
      }
      if (ts.isGetAccessorDeclaration(encFn)) return false
      if (ts.isMethodDeclaration(encFn)) {
        const container = encFn.parent
        if (container && ts.isObjectLiteralExpression(container)) {
          return isTrackedConstBinding(container, state.hookContainers, fnAssigned)
        }
        if (container && ts.isClassDeclaration(container) && container.name) {
          const cs = symbolAt(container.name)
          return Boolean(cs && state.hookContainers.has(cs) && !fileAssigned.has(cs)
            && (!fnAssigned || !fnAssigned.has(cs)))
        }
        if (container && ts.isClassExpression(container)) {
          return isTrackedConstBinding(container, state.hookContainers, fnAssigned)
        }
      }
      if (ts.isArrowFunction(encFn) || ts.isFunctionExpression(encFn)) {
        let fnCur = encFn
        while (fnCur.parent && ts.isParenthesizedExpression(fnCur.parent)) fnCur = fnCur.parent
        const prop = fnCur.parent
        if (prop && ts.isPropertyAssignment(prop) && prop.initializer === fnCur
            && prop.parent && ts.isObjectLiteralExpression(prop.parent)) {
          return isTrackedConstBinding(prop.parent, state.hookContainers, fnAssigned)
        }
        if (prop && ts.isPropertyDeclaration(prop) && prop.initializer === fnCur) {
          const cls = prop.parent
          if (cls && ts.isClassDeclaration(cls) && cls.name) {
            const cs = symbolAt(cls.name)
            return Boolean(cs && state.hookContainers.has(cs) && !fileAssigned.has(cs)
              && (!fnAssigned || !fnAssigned.has(cs)))
          }
          if (cls && ts.isClassExpression(cls)) {
            return isTrackedConstBinding(cls, state.hookContainers, fnAssigned)
          }
        }
      }
      return false
    }
    const auditContextCallEnclosingFn = (sub, state, fnAssigned) => {
      if (!ts.isCallExpression(sub)) return
      const res = readContextsForCall(sub, state)
      if (!res) return
      let encFn = null
      let cur = sub.parent
      while (cur) {
        if (ts.isFunctionLike(cur)) { encFn = cur; break }
        cur = cur.parent
      }
      if (!isAllowedContextCallEnclosingFn(encFn, state, fnAssigned)) {
        addCtxRefs(res.ctxs, res.opaque)
      }
    }
    const extractCtxReaderRefs = (root, state) => {
      let hit = false
      let opaque = false
      const ctxs = new Set()
      visitValue(root, sub => {
        if (ts.isCallExpression(sub)) {
          const res = readContextsForCall(sub, state)
          if (res) {
            hit = true
            if (res.opaque) opaque = true
            for (const c of res.ctxs) ctxs.add(c)
            return
          }
        }
        if (ts.isJsxOpeningElement(sub) || ts.isJsxSelfClosingElement(sub)) {
          const consCtx = localConsumerContextSymbol(sub.tagName, state.ctxAliases)
          if (consCtx) { hit = true; ctxs.add(consCtx); return }
          if (ts.isPropertyAccessExpression(sub.tagName) && sub.tagName.name.text === 'Consumer') {
            hit = true; opaque = true; return
          }
        }
        if (isContextReadHookCallee(sub)) {
          const isDirectCallee = Boolean(sub.parent && ts.isCallExpression(sub.parent) && sub.parent.expression === sub)
          if (!isDirectCallee) { hit = true; opaque = true }
          return
        }
        if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
          if (isTopAuditedJsxTag(sub)) return
          const s = refSymbol(sub)
          if (!s) return
          if (state.reactCtxFns.has(s)) {
            const isDirectCallee = Boolean(sub.parent && ts.isCallExpression(sub.parent) && sub.parent.expression === sub)
            if (!isDirectCallee) { hit = true; opaque = true }
            return
          }
          const ctxRoot = state.ctxAliases.get(s)
          if (ctxRoot && !isAllowlistedContextSymbolRead(sub, state)) {
            hit = true; ctxs.add(ctxRoot); return
          }
          const hInfo = state.hookToCtxs.get(s)
          if (hInfo) {
            hit = true
            if (hInfo.opaque) opaque = true
            for (const x of hInfo.ctxs) ctxs.add(x)
            return
          }
          const cInfo = state.hookContainers.get(s)
          if (cInfo) {
            hit = true
            if (cInfo.opaque) opaque = true
            for (const x of cInfo.allCtxs) ctxs.add(x)
          }
        }
      }, false)
      return hit ? { ctxs, opaque } : null
    }
    const isOuterTargetSym = (sym, scopeNode) => Boolean(sym && (!scopeNode || !isDeclaredInside(sym, scopeNode)))
    const checkOuterCtxStashNode = (sub, state, scopeNode) => {
      if (ts.isBinaryExpression(sub) && isAssignmentOperator(sub.operatorToken.kind)) {
        const targets = new Set()
        collectWriteTargets(sub.left, targets, refSymbol, true)
        const uLeft = unwrapExpr(sub.left)
        if (uLeft && !ts.isIdentifier(uLeft)) {
          visitValue(uLeft, id => {
            if (ts.isIdentifier(id) && isValueReadIdentifier(id)) {
              const s = refSymbol(id)
              if (s) targets.add(s)
            }
          }, true)
        }
        if ([...targets].some(t => isOuterTargetSym(t, scopeNode))) {
          const refs = extractCtxReaderRefs(sub.right, state)
          if (refs) addCtxRefs(refs.ctxs, refs.opaque)
        }
      } else if ((ts.isForOfStatement(sub) || ts.isForInStatement(sub))
          && !ts.isVariableDeclarationList(sub.initializer)) {
        const targets = new Set()
        collectWriteTargets(sub.initializer, targets, refSymbol, true)
        if ([...targets].some(t => isOuterTargetSym(t, scopeNode))) {
          const refs = extractCtxReaderRefs(sub.expression, state)
          if (refs) addCtxRefs(refs.ctxs, refs.opaque)
        }
      } else if (ts.isCallExpression(sub) && sub.arguments.length > 0) {
        const callee = unwrapExpr(sub.expression)
        let targetSym = null
        let argStart = 0
        if (callee && (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
          const methodName = ts.isPropertyAccessExpression(callee) ? callee.name.text : literalStringValue(callee.argumentExpression)
          const recvSym = receiverRootSymbol(callee.expression, refSymbol)
          if (recvSym && isOuterTargetSym(recvSym, scopeNode)
              && !(methodName && NON_MUTATING_COLLECTION_READS.has(methodName))) {
            targetSym = recvSym
          } else if (ts.isPropertyAccessExpression(callee)) {
            const base = unwrapExpr(callee.expression)
            if (base && ts.isIdentifier(base) && !refSymbol(base)
                && ((base.text === 'Object'
                     && (callee.name.text === 'assign' || callee.name.text === 'defineProperty' || callee.name.text === 'defineProperties'))
                    || (base.text === 'Reflect'
                        && (callee.name.text === 'set' || callee.name.text === 'defineProperty')))) {
              const a0Sym = receiverRootSymbol(sub.arguments[0], refSymbol)
              if (a0Sym && isOuterTargetSym(a0Sym, scopeNode)) {
                targetSym = a0Sym
                argStart = 1
              }
            }
          }
        }
        if (targetSym) {
          for (let i = argStart; i < sub.arguments.length; i++) {
            const refs = extractCtxReaderRefs(sub.arguments[i], state)
            if (refs) addCtxRefs(refs.ctxs, refs.opaque)
          }
        }
      }
    }
    const topFnBodies = new Set()
    for (const fnNode of allowedTopFns) {
      if (fnNode?.body) topFnBodies.add(fnNode.body)
    }
    const recordBadContextReaderRead = (bad, state) => {
      const ctxs = new Set()
      let opaque = false
      if (isContextReadHookCallee(bad)) {
        opaque = true
      } else if (ts.isIdentifier(bad)) {
        const s = refSymbol(bad)
        const ctxRoot = s && state.ctxAliases.get(s)
        if (ctxRoot) ctxs.add(ctxRoot)
        else if (s && state.reactCtxFns.has(s)) opaque = true
        else if (s && state.hookToCtxs.has(s)) {
          const hi = state.hookToCtxs.get(s)
          for (const c of hi.ctxs) ctxs.add(c)
          if (hi.opaque && hi.ctxs.size === 0) opaque = true
        } else if (s && state.hookContainers.has(s)) {
          const ci = state.hookContainers.get(s)
          for (const c of ci.allCtxs) ctxs.add(c)
          if (ci.opaque && ci.allCtxs.size === 0) opaque = true
        } else {
          opaque = true
        }
      } else {
        opaque = true
      }
      addCtxRefs(ctxs, opaque)
    }
    const isTopSafeComponentRef = bad => {
      if (!ts.isIdentifier(bad) || !/^[A-Z]/.test(bad.text)) return false
      const s = refSymbol(bad)
      if (!s || !allComponentsBySym.has(s)) return false
      let cur = bad
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const par = cur.parent
      if (!par) return false
      if (ts.isVoidExpression(par) && par.expression === cur) return true
      if (ts.isCallExpression(par) && !par.questionDotToken
          && par.arguments.length >= 1 && par.arguments[0] === cur) {
        const callee = unwrapExpr(par.expression)
        if (callee && (reactMemo(callee, symbolAt) || isReactImport(callee, symbolAt, 'forwardRef'))) {
          return true
        }
      }
      return false
    }
    const scanTopForBadCtx = n => {
      if (topFnBodies.has(n)) return false
      if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        const ctxRoot = s && topContextState.ctxAliases.get(s)
        if (ctxRoot && !isAllowlistedContextSymbolRead(n, topContextState)) {
          fileTopUnallowlistedCtxSyms.add(ctxRoot)
        }
      }
      auditContextCallEnclosingFn(n, topContextState, null)
      checkOuterCtxStashNode(n, topContextState, null)
    }
    for (const stmt of source.statements) {
      if (ts.isImportDeclaration(stmt)) continue
      visitValue(stmt, scanTopForBadCtx, false)
      // Audit top-level statements outside `topFnBodies` with `collectUnallowlistedContextReaderReads`
      // (`R13`, closing module-scope `saveFn(useP)` and `saveFn(Hooks.useP)`).
      for (const bad of collectUnallowlistedContextReaderReads(stmt, topContextState, topFnBodies)) {
        if (isTopAuditedJsxTag(bad) || isTopSafeComponentRef(bad)) continue
        recordBadContextReaderRead(bad, topContextState)
      }
    }

    // Audit every top-level function/arrow/component body with its own `fnCtxState`
    // (`R11 [P0-1]` & `R12 [P0-1]`, closing `R10-Q1..Q3b`, `R11-3/6/8/11`, and
    // any getter / anonymous-callback context-reading call site).
    for (const fnNode of allowedTopFns) {
      if (!fnNode?.body) continue
      const fnCtxState = collectLocalContextState(fnNode.body)
      const fnAssigned = assignedSymbols(fnNode, refSymbol)
      const isPureJsxHoldingTopAuditedTagsOnly = sym => {
        if (!sym || fnAssigned.has(sym) || fileAssigned.has(sym)) return false
        const decls = sym.declarations
        if (!decls || decls.length !== 1) return false
        const d = decls[0]
        if (!ts.isVariableDeclaration(d) || !d.initializer || !ts.isIdentifier(d.name)
            || !d.parent || !ts.isVariableDeclarationList(d.parent)
            || !(d.parent.flags & ts.NodeFlags.Const)) return false
        const init = unwrapExpr(d.initializer)
        if (!init || !(ts.isJsxElement(init) || ts.isJsxSelfClosingElement(init) || ts.isJsxFragment(init))) {
          return false
        }
        let hasReal = false
        visitValue(init, sub => {
          if (hasReal) return false
          if (isContextReadHookCallee(sub)) { hasReal = true; return false }
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
            if (isTopAuditedJsxTag(sub)) return
            const s = refSymbol(sub)
            if (s && (fnCtxState.reactCtxFns.has(s) || fnCtxState.hookToCtxs.has(s) || fnCtxState.hookContainers.has(s)
                || (fnCtxState.ctxAliases.has(s) && !isAllowlistedContextSymbolRead(sub, fnCtxState)))) {
              hasReal = true; return false
            }
          }
        }, false)
        return !hasReal
      }
      for (const bad of collectUnallowlistedContextReaderReads(fnNode, fnCtxState)) {
        if (isTopAuditedJsxTag(bad)) continue
        if (ts.isIdentifier(bad) && bad.parent && ts.isJsxExpression(bad.parent) && bad.parent.expression === bad
            && isPureJsxHoldingTopAuditedTagsOnly(refSymbol(bad))) {
          continue
        }
        recordBadContextReaderRead(bad, fnCtxState)
      }
      for (const p of fnNode.parameters) {
        visitValue(p, sub => auditContextCallEnclosingFn(sub, fnCtxState, fnAssigned), false)
      }
      visitValue(fnNode.body, sub => {
        auditContextCallEnclosingFn(sub, fnCtxState, fnAssigned)
        checkOuterCtxStashNode(sub, fnCtxState, fnNode)
      }, false)
    }
  }
  const predicate = node => ts.isIdentifier(node)
    && namedImport(node, symbolAt, './reason', 'hasVisibleCharacter')

  const components = new Map()
  const allComponentsBySym = new Map()
  const childComponents = new Map()
  const symKeys = new Map()
  let nextSymId = 1
  function symKey(sym, actReasonSym) {
    if (!sym) return null
    if (actReasonSym && sym === actReasonSym) return 'reason'
    let id = symKeys.get(sym)
    if (!id) { id = nextSymId++; symKeys.set(sym, id) }
    return `${sym.getName()}#${id}`
  }

  function registerComponent(name, node, stable = true) {
    if (!node.body) return
    const names = localNames(node)
    const assigned = assignedSymbols(node, refSymbol)
    const propInfo = parameterProps(node, names, assigned, fileAssigned, symbolAt)
    const constants = localConstants(node, names, assigned, fileAssigned, symbolAt)
    const fns = localFunctions(node, names, assigned, fileAssigned, symbolAt, refSymbol)
    const symbol = name && symbolAt(name)
    const info = {
      name: name?.text ?? '<default function>',
      node,
      names,
      assigned,
      constants,
      fns,
      ...propInfo,
    }
    components.set(node, info)
    if (symbol) allComponentsBySym.set(symbol, info)
    if (stable && symbol && !fileAssigned.has(symbol)) childComponents.set(symbol, info)
  }
  for (const statement of source.statements) {
    if (ts.isFunctionDeclaration(statement)) {
      registerComponent(statement.name, statement)
    } else if (ts.isVariableStatement(statement)) {
      const isConst = !!(statement.declarationList.flags & ts.NodeFlags.Const)
      for (const declaration of statement.declarationList.declarations) {
        if (!ts.isIdentifier(declaration.name) || !declaration.initializer) continue
        const { value, stable } = unwrapComponentWrapper(declaration.initializer, symbolAt)
        if (value && (ts.isArrowFunction(value) || ts.isFunctionExpression(value))) {
          registerComponent(declaration.name, value, isConst && stable)
        }
      }
    } else if (ts.isExportAssignment(statement) && !statement.isExportEquals) {
      const { value } = unwrapComponentWrapper(statement.expression, symbolAt)
      if (value && (ts.isArrowFunction(value) || ts.isFunctionExpression(value))) {
        registerComponent(null, value, false)
      }
    }
  }
  // Recognize top-level `const W = memo(Comp)` / `const W = forwardRef(FwdComp)`
  // wrappers around already-registered components (keeping `childComponents`
  // restricted to 1-arg `memo` of a stable component).
  for (const statement of source.statements) {
    if (!ts.isVariableStatement(statement)) continue
    const isConst = !!(statement.declarationList.flags & ts.NodeFlags.Const)
    for (const declaration of statement.declarationList.declarations) {
      if (!ts.isIdentifier(declaration.name) || !declaration.initializer) continue
      const declSym = symbolAt(declaration.name)
      if (!declSym || allComponentsBySym.has(declSym)) continue
      const { value, stable } = unwrapComponentWrapper(declaration.initializer, symbolAt)
      if (value && ts.isIdentifier(value)) {
        const targetSym = refSymbol(value)
        const target = targetSym && allComponentsBySym.get(targetSym)
        if (target) {
          allComponentsBySym.set(declSym, target)
          if (isConst && stable && !fileAssigned.has(declSym) && childComponents.has(targetSym)) {
            childComponents.set(declSym, target)
          }
        }
      }
    }
  }
  populateFileTopUnallowlistedCtxSyms()
  // Track which file-local (or opaque) contexts each registered component
  // provides around `{children}` (transitively across wrapper components like
  // `<SafetyProvider>{children}</SafetyProvider>`, `[P1-2c]`).
  const compProvidedContexts = new Map()
  let provCtxChanged = true
  for (let iter = 0; iter < 32 && provCtxChanged; iter++) {
    provCtxChanged = false
    for (const comp of components.values()) {
      const compCtxState = collectLocalContextState(comp.node.body)
      let set = compProvidedContexts.get(comp)
      const addProvided = sym => {
        if (!set) { set = new Set(); compProvidedContexts.set(comp, set) }
        if (!set.has(sym)) { set.add(sym); provCtxChanged = true }
      }
      visitValue(comp.node.body, sub => {
        if (ts.isJsxOpeningElement(sub) || ts.isJsxSelfClosingElement(sub)) {
          const pCtx = localProviderContextSymbol(sub.tagName, compCtxState.ctxAliases)
          if (pCtx) {
            addProvided(pCtx)
          } else if (ts.isIdentifier(sub.tagName)) {
            const inner = childComponents.get(symbolAt(sub.tagName))
            const innerCtxs = inner && compProvidedContexts.get(inner)
            if (innerCtxs) {
              for (const ic of innerCtxs) addProvided(ic)
            }
          } else if (ts.isPropertyAccessExpression(sub.tagName) && sub.tagName.name.text === 'Provider') {
            addProvided('__opaque__')
          }
        }
      }, false)
    }
  }

  // Single-pass index of JSX call sites keyed by component symbol so prop
  // inspections (`inFlightRunners`, `isCompPropProvablyPrimitive`) stay O(1).
  const jsxCallSitesByCompSym = new Map()
  visitValue(source, sub => {
    if ((ts.isJsxOpeningElement(sub) || ts.isJsxSelfClosingElement(sub)) && ts.isIdentifier(sub.tagName)) {
      const s = refSymbol(sub.tagName)
      if (s) {
        let list = jsxCallSitesByCompSym.get(s)
        if (!list) { list = []; jsxCallSitesByCompSym.set(s, list) }
        list.push(sub)
      }
    }
  }, false)

  visit(source, node => {
    const found = reasonBinding(node, hookTupleSyms, refSymbol)
    if (!found) return
    const { binding, hookExpr, viaPair } = found
    let owner = binding.parent
    while (owner && !ts.isFunctionLike(owner)) owner = owner.parent
    const act = components.get(owner)
    const { line } = source.getLineAndCharacterOfPosition(binding.getStart())
    if (!viaPair && !isReasonHook(hookExpr)) {
      throw new Error(`${filename}:${line + 1}: unreadable reason hook initializer`)
    }
    const symbol = symbolAt(binding)
    if (!act || act.reason || !symbol) {
      throw new Error(`${filename}:${line + 1}: could not identify the act that collects this reason`)
    }
    act.reason = symbol
  })

  function isDeclaredInside(sym, compNode) {
    const decls = sym?.declarations
    if (!decls || decls.length === 0) return false
    return decls.every(d => d.getStart() >= compNode.getStart() && d.end <= compNode.end)
  }

  function isImmutableOuterConst(sym) {
    const decls = sym?.declarations
    if (!decls || decls.length === 0) return false
    return decls.every(d => ts.isVariableDeclaration(d)
      && ts.isVariableDeclarationList(d.parent)
      && Boolean(d.parent.flags & ts.NodeFlags.Const))
  }

  function hasDirectNetworkSinkIn(compInfo) {
    let found = false
    visitValue(compInfo.node.body, n => {
      if (found) return false
      if (isDirectNetworkRef(n)) { found = true; return false }
      if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        if (s && (fileNetworkFns.has(s) || isUntrustedImportSymbol(s))) { found = true; return false }
      }
    })
    return found
  }

  function componentHasDraftOrJsx(compInfo) {
    let found = false
    visitValue(compInfo.node.body, n => {
      if (found) return false
      if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)) {
        found = true; return false
      }
      if (isReasonHook(n)) { found = true; return false }
    }, false)
    return found
  }

  function subtreeHasJsxOrDraft(root) {
    let hasJsx = false
    let hasDraft = false
    visitValue(root, n => {
      if (hasJsx && hasDraft) return false
      if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)) hasJsx = true
      if (ts.isCallExpression(n) && !n.questionDotToken
          && ts.isIdentifier(unwrapExpr(n.expression))
          && unwrapExpr(n.expression).text === 'useDraft') hasDraft = true
    }, false)
    return { hasJsx, hasDraft }
  }

  // Propagate inner transport helper body-parameter indices (e.g.
  // `RecordRequests.tsx::act` or `QRow::send`) through JSX props across
  // components so every call site in every child component enforces
  // `isAllowedPayloadArg` at the exact payload parameter index.
  const compInnerTransports = new Map()
  const compTransportProps = new Map()
  for (const [compNode, compInfo] of components) {
    const innerMap = new Map()
    const innerFns = []
    visitValue(compNode.body, n => {
      if (ts.isFunctionDeclaration(n) && n.name && n.body) {
        const s = symbolAt(n.name)
        if (s) innerFns.push({ sym: s, fnNode: n })
      } else if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
        let init = unwrapExpr(n.initializer)
        if (init && ts.isCallExpression(init) && !init.questionDotToken
            && init.arguments.length >= 1 && !ts.isSpreadElement(init.arguments[0])
            && isReactImport(unwrapExpr(init.expression), symbolAt, 'useCallback')) {
          init = unwrapExpr(init.arguments[0])
        }
        if (init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          const s = symbolAt(n.name)
          if (s) innerFns.push({ sym: s, fnNode: init })
        }
      }
    }, false)
    for (const { sym, fnNode } of innerFns) {
      let hasNetCall = false
      visitValue(fnNode.body, c => {
        if (hasNetCall) return false
        if (ts.isCallExpression(c)) {
          const callee = unwrapExpr(c.expression)
          if (callee && ((ts.isIdentifier(callee) && callee.text === 'fetch')
              || (ts.isPropertyAccessExpression(callee) && callee.name.text === 'fetch'))) {
            hasNetCall = true; return false
          }
          const cs = receiverRootSymbol(c.expression, refSymbol)
          if (cs && fileNetworkFns.has(cs)) { hasNetCall = true; return false }
        }
      }, false)
      if (!hasNetCall) continue
      const res = collectFunctionBodyParamIndices(fnNode, fileNetworkBodyParams, symbolAt, refSymbol, fileAssigned)
      if (res === 'opaque' || res.size > 0) innerMap.set(sym, res)
    }
    compInnerTransports.set(compInfo, innerMap)
    compTransportProps.set(compInfo, new Map())
  }

  function buildCompTransportSymMap(compInfo) {
    const symMap = new Map()
    const innerMap = compInnerTransports.get(compInfo)
    if (innerMap) {
      for (const [s, v] of innerMap) mergeBodyIndices(symMap, s, v)
    }
    const propMap = compTransportProps.get(compInfo)
    if (propMap && propMap.size > 0) {
      for (const [sym, propName] of compInfo.allPropBindings) {
        if (propMap.has(propName)) mergeBodyIndices(symMap, sym, propMap.get(propName))
      }
    }
    let changed = true
    while (changed) {
      changed = false
      visitValue(compInfo.node.body, n => {
        if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
          const u = unwrapExpr(n.initializer)
          const srcSym = u && ts.isIdentifier(u) ? refSymbol(u) : undefined
          const dstSym = symbolAt(n.name)
          if (srcSym && dstSym && symMap.has(srcSym)) {
            if (mergeBodyIndices(symMap, dstSym, symMap.get(srcSym))) changed = true
          }
        }
      }, false)
    }
    return symMap
  }

  let tpChanged = true
  while (tpChanged) {
    tpChanged = false
    for (const [, parentInfo] of components) {
      const symMap = buildCompTransportSymMap(parentInfo)
      const parentPropMap = compTransportProps.get(parentInfo)
      if (symMap.size === 0 && (!parentPropMap || parentPropMap.size === 0)) continue
      const { items } = collectJsxItems(parentInfo.node.body)
      for (const item of items) {
        const isIntrinsic = ts.isIdentifier(item.tag) && /^[a-z]/.test(item.tag.text)
        if (isIntrinsic) continue
        const childSym = ts.isIdentifier(item.tag) ? symbolAt(item.tag) : undefined
        const childInfo = childSym && allComponentsBySym.get(childSym)
        for (const attr of item.allAttrs) {
          if (!attr.expr) continue
          const u = unwrapExpr(attr.expr)
          let idx = null
          if (u && ts.isIdentifier(u) && symMap.has(refSymbol(u))) {
            idx = symMap.get(refSymbol(u))
          } else if (u && ts.isPropertyAccessExpression(u) && ts.isIdentifier(unwrapExpr(u.expression))
              && parentInfo.propsObjectSymbol && refSymbol(unwrapExpr(u.expression)) === parentInfo.propsObjectSymbol
              && parentPropMap && parentPropMap.has(u.name.text)) {
            idx = parentPropMap.get(u.name.text)
          }
          if (!idx) continue
          if (!childInfo) {
            throw new Error(`${filename}: unreadable component <${item.tag.getText()}> receives transport prop ${attr.name}`)
          }
          if (mergeBodyIndices(compTransportProps.get(childInfo), attr.name, idx)) tpChanged = true
        }
      }
    }
  }

  // Certify in-component payload-forwarding helpers (like
  // `ConsoleShell.tsx::FreezeSwitch::postFreeze`) whose parameter `payload` is
  // forwarded directly to `fetch(..., { body: JSON.stringify(payload) })` ONLY
  // when every use of the helper stays on validated call/alias/prop paths and
  // the payload parameter is never mutated inside the helper (`[P0]`).
  const compVerifiedInnerTransportParams = new Map()
  const compVerifiedInnerTransportFns = new Map()
  for (const [compNode, compInfo] of components) {
    const innerMap = compInnerTransports.get(compInfo)
    const verifiedParams = new Map()
    const verifiedFns = new Map()
    compVerifiedInnerTransportParams.set(compInfo, verifiedParams)
    compVerifiedInnerTransportFns.set(compInfo, verifiedFns)
    if (!innerMap || innerMap.size === 0) continue
    const transportSymMap = buildCompTransportSymMap(compInfo)
    const innerFnBySym = new Map()
    visitValue(compNode.body, n => {
      if (ts.isFunctionDeclaration(n) && n.name && n.body) {
        const s = symbolAt(n.name)
        if (s && innerMap.has(s)) innerFnBySym.set(s, n)
      } else if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
        let init = unwrapExpr(n.initializer)
        if (init && ts.isCallExpression(init) && !init.questionDotToken
            && init.arguments.length >= 1 && !ts.isSpreadElement(init.arguments[0])
            && isReactImport(unwrapExpr(init.expression), symbolAt, 'useCallback')) {
          init = unwrapExpr(init.arguments[0])
        }
        if (init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          const s = symbolAt(n.name)
          if (s && innerMap.has(s)) innerFnBySym.set(s, init)
        }
      }
    }, false)
    for (const [fnSym, indices] of innerMap) {
      if (indices === 'opaque' || !(indices instanceof Set) || indices.size === 0) continue
      if (fileAssigned.has(fnSym)) continue
      const fnNode = innerFnBySym.get(fnSym)
      if (!fnNode || !fnNode.body) continue
      // Verify every reference to `fnSym` (and any alias of `fnSym` in `transportSymMap`)
      // is a direct call, a tracked `const` alias, or a tracked child JSX prop.
      const trackedAliases = new Set([fnSym])
      let aChanged = true
      while (aChanged) {
        aChanged = false
        visitValue(compNode.body, n => {
          if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
            const u = unwrapExpr(n.initializer)
            if (u && ts.isIdentifier(u) && trackedAliases.has(refSymbol(u))) {
              const ds = symbolAt(n.name)
              if (ds && transportSymMap.has(ds) && !fileAssigned.has(ds) && !trackedAliases.has(ds)) {
                trackedAliases.add(ds); aChanged = true
              }
            }
          }
        }, false)
      }
      let allRefsTracked = true
      visitValue(compNode.body, sub => {
        if (!allRefsTracked) return false
        if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub) || !trackedAliases.has(refSymbol(sub))) return
        let cur = sub
        while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
        const par = cur.parent
        if (par && ts.isCallExpression(par) && par.expression === cur) return
        if (par && ts.isVariableDeclaration(par) && par.initializer === cur
            && ts.isIdentifier(par.name) && trackedAliases.has(symbolAt(par.name))) return
        if (par && ts.isJsxExpression(par) && par.expression === cur
            && par.parent && ts.isJsxAttribute(par.parent) && par.parent.initializer === par) {
          const elem = par.parent.parent && ts.isJsxAttributes(par.parent.parent) ? par.parent.parent.parent : null
          const tag = elem && (ts.isJsxOpeningElement(elem) || ts.isJsxSelfClosingElement(elem)) ? elem.tagName : null
          const cSym = tag && ts.isIdentifier(tag) ? symbolAt(tag) : undefined
          if (cSym && allComponentsBySym.has(cSym)) return
        }
        allRefsTracked = false; return false
      }, false)
      if (!allRefsTracked) continue
      const candidateParams = []
      let paramsSafe = true
      for (const slot of indices) {
        let pSym = null
        if (typeof slot === 'number') {
          if (slot >= fnNode.parameters.length) { paramsSafe = false; break }
          const p = fnNode.parameters[slot]
          if (p.dotDotDotToken || p.initializer || !ts.isIdentifier(p.name)) { paramsSafe = false; break }
          pSym = symbolAt(p.name)
        } else if (typeof slot === 'string') {
          const sep = slot.indexOf(':')
          const idx = Number(slot.slice(0, sep))
          const propName = slot.slice(sep + 1)
          if (idx >= fnNode.parameters.length) { paramsSafe = false; break }
          const p = fnNode.parameters[idx]
          if (p.dotDotDotToken || p.initializer || !ts.isObjectBindingPattern(p.name)) { paramsSafe = false; break }
          for (const el of p.name.elements) {
            if (el.dotDotDotToken || el.initializer || !ts.isIdentifier(el.name)) continue
            const propNode = el.propertyName ?? el.name
            const k = ts.isIdentifier(propNode) ? propNode.text : literalStringValue(propNode)
            if (k === propName) { pSym = symbolAt(el.name); break }
          }
        }
        if (!pSym || !isStrictTransportPayloadParam(fnNode, pSym, refSymbol, fileAssigned, fileNetworkBodyParams)) {
          paramsSafe = false; break
        }
        candidateParams.push(pSym)
      }
      if (!paramsSafe) continue
      // Refuse verifying an in-component transport helper whose body writes or
      // constructs a `reason` property or unresolvable computed key (`[P0-1]`,
      // parity with `findFileReasonPayloadFns`).
      let bodyHasReasonOrComputed = false
      visitValue(fnNode.body, sub => {
        if (bodyHasReasonOrComputed) return false
        if (isReasonPropertyWrite(sub) || hasReasonProperty(sub) || hasReasonJsonString(sub)) {
          bodyHasReasonOrComputed = true; return false
        }
        if (ts.isObjectLiteralExpression(sub) && !isOnAssignmentLhs(sub)) {
          for (const prop of sub.properties) {
            if (prop.name && ts.isComputedPropertyName(prop.name)
                && literalStringValue(prop.name) === null) {
              bodyHasReasonOrComputed = true; return false
            }
          }
        }
      }, false)
      if (bodyHasReasonOrComputed) continue
      for (const pSym of candidateParams) verifiedParams.set(pSym, fnNode)
      for (const aSym of trackedAliases) verifiedFns.set(aSym, fnNode)
    }
  }

  function compTransportCallIndices(callNode, compInfo, transportSymMap) {
    const callee = unwrapExpr(callNode.expression)
    if (!callee) return null
    if (ts.isIdentifier(callee)) {
      const s = refSymbol(callee)
      if (s && transportSymMap.has(s)) return transportSymMap.get(s)
    } else if (ts.isPropertyAccessExpression(callee) && compInfo) {
      const base = unwrapExpr(callee.expression)
      const propMap = compTransportProps.get(compInfo)
      if (base && ts.isIdentifier(base) && compInfo.propsObjectSymbol
          && refSymbol(base) === compInfo.propsObjectSymbol && propMap && propMap.has(callee.name.text)) {
        return propMap.get(callee.name.text)
      }
    }
    return null
  }

  function extractReasonsFromPayloadExpr(expr, scopeNode, constants, actReasonSym, sent) {
    // Extract posted `'reason'` bindings strictly from network-reaching payload
    // expressions (plain object literals, conditionals of plain literals, or a
    // local `const` initialized to one, plus any `payload.reason = ...` writes
    // on that variable) — never picking up unrelated UI display objects or
    // `setState(prev => ({ ...prev, [id]: ... }))` updates.
    function resolvePropKey(nameNode) {
      if (ts.isIdentifier(nameNode)) return nameNode.text
      const lit = literalStringValue(nameNode)
      if (lit !== null) return lit
      if (ts.isComputedPropertyName(nameNode) && constants) {
        const inner = unwrapExpr(nameNode.expression)
        if (inner && ts.isIdentifier(inner)) {
          const sym = refSymbol(inner)
          const cval = sym && constants.get(sym)
          if (cval) return literalStringValue(cval)
        }
      }
      return null
    }
    function recordReasonExpr(valExpr) {
      valExpr = unwrapExpr(valExpr)
      if (!valExpr) { sent.add('<expr:empty>'); return }
      if (ts.isIdentifier(valExpr)) {
        const sym = refSymbol(valExpr)
        sent.add(sym ? symKey(sym, actReasonSym) : `<unresolved:${valExpr.text}>`)
      } else {
        sent.add(`<expr:${valExpr.getText().slice(0, 40)}>`)
      }
    }
    function inspectObjOrCond(node) {
      node = unwrapExpr(node)
      if (!node) return
      if (ts.isConditionalExpression(node)) {
        inspectObjOrCond(node.whenTrue)
        inspectObjOrCond(node.whenFalse)
        return
      }
      if (ts.isObjectLiteralExpression(node) && !isOnAssignmentLhs(node)) {
        for (const prop of node.properties) {
          if (ts.isShorthandPropertyAssignment(prop) && prop.name.text === 'reason') {
            const sym = refSymbol(prop.name)
            sent.add(sym ? symKey(sym, actReasonSym) : '<unresolved:reason>')
          } else if (ts.isPropertyAssignment(prop)) {
            const key = resolvePropKey(prop.name)
            if (key === 'reason') {
              recordReasonExpr(prop.initializer)
            } else if (key === null) {
              sent.add(`<computed-key:${prop.name.getText().slice(0, 30)}>`)
            }
          } else if (ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop)) {
            const key = prop.name ? resolvePropKey(prop.name) : null
            if (key === 'reason' || key === null) {
              sent.add(`<accessor-reason:${prop.name?.getText().slice(0, 30) ?? ''}>`)
            }
          }
        }
      }
    }
    expr = unwrapExpr(expr)
    if (!expr) return
    if (ts.isObjectLiteralExpression(expr) || ts.isConditionalExpression(expr)) {
      inspectObjOrCond(expr)
      return
    }
    if (ts.isIdentifier(expr)) {
      const sym = refSymbol(expr)
      if (!sym || sym.declarations?.length !== 1) return
      const decl = sym.declarations[0]
      if (ts.isVariableDeclaration(decl) && decl.initializer) {
        inspectObjOrCond(decl.initializer)
      }
      if (scopeNode) {
        visitValue(scopeNode, n => {
          if (isReasonPropertyWrite(n)) {
            const lhs = ts.isBinaryExpression(n) ? n.left : n.initializer
            const uLhs = unwrapExpr(lhs)
            if (ts.isBinaryExpression(n)
                && uLhs && (ts.isPropertyAccessExpression(uLhs) || ts.isElementAccessExpression(uLhs))
                && receiverRootSymbol(uLhs, refSymbol) === sym) {
              recordReasonExpr(n.right)
            } else {
              const targets = new Set()
              collectWriteTargets(lhs, targets, refSymbol, true)
              if (targets.has(sym)) {
                sent.add(`<expr:${n.getText().slice(0, 40)}>`)
              }
            }
          }
        }, false)
      }
    }
  }

  function extractSentReasons(compInfo) {
    // TypeScript AST symbol-resolved extraction of posted `reason` payloads:
    // inspects network/transport call payloads (ignoring comments, TS types,
    // UI state setters like `{ ...prev, [id]: !prev[id] }`, and display-only
    // objects like `{ id, reason: q.reason }`), keying identifiers by `ts.Symbol`.
    const sent = new Set()
    const { constants, reason: actReasonSym } = compInfo
    const transportSymMap = buildCompTransportSymMap(compInfo)
    const verifiedInnerPayloadParams = compVerifiedInnerTransportParams.get(compInfo)
    const { hasJsx, hasDraft } = subtreeHasJsxOrDraft(compInfo.node)
    const allowParam = !compInfo.reason && !hasJsx && !hasDraft
    const allowInnerTransportParam = !compInfo.reason && !hasDraft

    visitValue(compInfo.node.body, n => {
      if (ts.isCallExpression(n)) {
        const fetchRes = inspectFetchBody(n, {
          compNode: compInfo.node,
          allowParam,
          allowInnerTransportParam,
          verifiedInnerPayloadParams,
          existingBodyParams: fileNetworkBodyParams,
          refSymbol,
          fileAssigned,
        })
        if (!fetchRes.ok) {
          sent.add(`<raw-body:${fetchRes.badNode.getText().slice(0, 40)}>`)
        } else if (fetchRes.hasBody && fetchRes.payloadArg) {
          const isForwardedInnerParam = ts.isIdentifier(fetchRes.payloadArg)
            && Boolean(verifiedInnerPayloadParams?.has(refSymbol(fetchRes.payloadArg)))
          if (!isForwardedInnerParam) {
            extractReasonsFromPayloadExpr(fetchRes.payloadArg, compInfo.node.body, constants, actReasonSym, sent)
          }
        }
        const calleeSym = receiverRootSymbol(n.expression, refSymbol)
        if (calleeSym && fileNetworkBodyParams.has(calleeSym)) {
          const indices = fileNetworkBodyParams.get(calleeSym)
          const check = validateCallBodyIndices(n, indices, {
            compNode: compInfo.node,
            allowParam,
            allowInnerTransportParam,
            verifiedInnerPayloadParams,
            existingBodyParams: fileNetworkBodyParams,
            refSymbol,
            fileAssigned,
          })
          if (!check.ok) {
            sent.add(`<opaque-payload:${check.badNode.getText().slice(0, 40)}>`)
          } else if (indices && indices !== 'opaque') {
            for (const slot of indices) {
              const extracted = extractCallSlotExpr(n, slot)
              if (!extracted.ok) { sent.add(`<opaque-payload:${extracted.badNode.getText().slice(0, 40)}>`); continue }
              const argNode = unwrapExpr(extracted.expr)
              if (argNode && ts.isIdentifier(argNode) && verifiedInnerPayloadParams?.has(refSymbol(argNode))) continue
              extractReasonsFromPayloadExpr(extracted.expr, compInfo.node.body, constants, actReasonSym, sent)
            }
          }
        }
        const propIndices = compTransportCallIndices(n, compInfo, transportSymMap)
        if (propIndices) {
          const check = validateCallBodyIndices(n, propIndices, {
            compNode: compInfo.node,
            allowParam: false,
            allowInnerTransportParam,
            verifiedInnerPayloadParams,
            existingBodyParams: fileNetworkBodyParams,
            refSymbol,
            fileAssigned,
          })
          if (!check.ok) {
            sent.add(`<opaque-payload:${check.badNode.getText().slice(0, 40)}>`)
          } else if (propIndices !== 'opaque') {
            for (const slot of propIndices) {
              const extracted = extractCallSlotExpr(n, slot)
              if (!extracted.ok) { sent.add(`<opaque-payload:${extracted.badNode.getText().slice(0, 40)}>`); continue }
              extractReasonsFromPayloadExpr(extracted.expr, compInfo.node.body, constants, actReasonSym, sent)
            }
          }
        }
        if (calleeSym && isUntrustedImportSymbol(calleeSym)) {
          for (const arg of n.arguments) {
            extractReasonsFromPayloadExpr(arg, compInfo.node.body, constants, actReasonSym, sent)
          }
        }
        // Inside an act calling an unpropagated prop transport, also check arg 1.
        if (compInfo.reason && !propIndices && calleeSym && compInfo.allPropBindings.has(calleeSym)
            && n.arguments.length >= 2) {
          let usedAsPayloadTransport = false
          visitValue(compInfo.node.body, call => {
            if (usedAsPayloadTransport) return false
            if (ts.isCallExpression(call) && receiverRootSymbol(call.expression, refSymbol) === calleeSym
                && call.arguments.length >= 2
                && (hasReasonProperty(unwrapExpr(call.arguments[1]))
                    || isPlainObjectLiteralTree(call.arguments[1]))) {
              usedAsPayloadTransport = true; return false
            }
          }, false)
          if (usedAsPayloadTransport) {
            if (!isAllowedPayloadArg(n.arguments[1], { compNode: compInfo.node, allowParam: false, refSymbol, fileAssigned, callNode: n })) {
              sent.add(`<opaque-payload:${n.arguments[1].getText().slice(0, 40)}>`)
            } else {
              extractReasonsFromPayloadExpr(n.arguments[1], compInfo.node.body, constants, actReasonSym, sent)
            }
          }
        }
      } else if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const sym = refSymbol(n)
        if (sym && fileReasonPayloadFns.has(sym)) {
          sent.add(`<helper-payload:${n.text}>`)
        }
      }
    }, false)
    return [...sent].sort()
  }

  function analyzeComponent(compInfo, ctx) {
    const { node, names, assigned, constants, fns, stableProps, allPropBindings,
            propsObjectSymbol, restPropsSymbol } = compInfo
    const bodyStatements = ts.isBlock(node.body) ? node.body.statements : []
    checkForbiddenComponentConstructs(
      node, filename, symbolAt, refSymbol, propsObjectSymbol, safeDomReadHelpers, freshDictFactories, fileAssigned)

    // Scope for evaluating condition trees in this component.
    const evalScope = {
      name(read) {
        const sym = refSymbol(read)
        if (!sym) return
        if (!ctx.isRoot && stableProps.has(sym)) {
          const propName = stableProps.get(sym)
          const passed = ctx.safeProps.get(propName)
          if (passed) return ctx.parentEvalCondition(passed)
          return
        }
        const value = constants.get(sym)
        if (value && value.end < read.getStart()) return condition(value, evalScope)
      },
      argument(read) {
        read = unwrapExpr(read)
        if (!read || !ts.isIdentifier(read)) return null
        const sym = refSymbol(read)
        if (!sym) return null
        if (!ctx.isRoot) {
          if (!stableProps.has(sym)) return null
          const propName = stableProps.get(sym)
          return ctx.parentEvalArgument(ctx.safeProps.get(propName))
        }
        if (assigned.has(sym) || fileAssigned.has(sym)) return null
        const subject = read.text === 'reason' && compInfo.reason ? compInfo.reason
          : checker.resolveName(read.text, node.body, ts.SymbolFlags.Value, false)
        if (sym !== subject) return null
        if (sym !== compInfo.reason && !isDeclaredInside(sym, node) && !isImmutableOuterConst(sym)) {
          return null
        }
        return symKey(sym, compInfo.reason)
      },
      predicate,
    }
    const evalCondition = expr => condition(expr, evalScope)
    const evalArgument = expr => evalScope.argument(expr)

    function isInBooleanTestPosition(expr) {
      let cur = expr
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const p = cur.parent
      if (!p) return false
      if (ts.isPrefixUnaryExpression(p) && p.operator === ts.SyntaxKind.ExclamationToken) return true
      if (ts.isIfStatement(p) && p.expression === cur) return true
      if (ts.isWhileStatement(p) && p.expression === cur) return true
      if (ts.isDoStatement(p) && p.expression === cur) return true
      if (ts.isForStatement(p) && p.condition === cur) return true
      if (ts.isConditionalExpression(p) && p.condition === cur) return true
      if (ts.isCallExpression(p) && p.arguments.length === 1 && p.arguments[0] === cur) {
        const callee = unwrapExpr(p.expression)
        if (callee && ts.isIdentifier(callee) && callee.text === 'Boolean' && !refSymbol(callee)) return true
      }
      if (ts.isBinaryExpression(p) && (p.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken
          || p.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
        return isInBooleanTestPosition(p)
      }
      return false
    }

    function isSafeElementExprUsage(cur, depth = 0) {
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const p = cur.parent
      if (!p) return false
      if (ts.isPropertyAccessExpression(p) && p.expression === cur && p.name.text === 'focus') {
        return isSafeFocusCall(p.parent)
      }
      if (ts.isPropertyAccessExpression(p) && p.expression === cur && p.name.text === 'contains') {
        const call = p.parent
        return Boolean(call && ts.isCallExpression(call) && call.expression === p
          && call.arguments.length === 1)
      }
      if (ts.isPropertyAccessExpression(p) && p.expression === cur
          && (p.name.text === 'getBoundingClientRect' || p.name.text === 'getClientRects')) {
        const call = p.parent
        return Boolean(call && ts.isCallExpression(call) && call.expression === p
          && call.arguments.length === 0)
      }
      if (ts.isPropertyAccessExpression(p) && p.expression === cur && p.name.text === 'disabled') {
        if (isOnAssignmentLhs(p)) return false
        if (p.parent && (ts.isDeleteExpression(p.parent)
            || ((ts.isPrefixUnaryExpression(p.parent) || ts.isPostfixUnaryExpression(p.parent))
                && (p.parent.operator === ts.SyntaxKind.PlusPlusToken
                    || p.parent.operator === ts.SyntaxKind.MinusMinusToken)))) return false
        return true
      }
      if (ts.isPropertyAccessExpression(p) && p.expression === cur && p.name.text === 'closest'
          && p.parent && ts.isCallExpression(p.parent) && p.parent.expression === p
          && p.parent.arguments.length === 1 && literalStringValue(p.parent.arguments[0]) !== null) {
        // Safe only if already permitted by `checkForbiddenComponentConstructs`'s read-only query chain.
        return true
      }
      if (ts.isCallExpression(p) && p.arguments.includes(cur)) {
        const callee = unwrapExpr(p.expression)
        if (callee && ts.isIdentifier(callee) && safeDomReadHelpers.has(refSymbol(callee))) return true
        if (callee && ts.isPropertyAccessExpression(callee)
            && (callee.name.text === 'observe' || callee.name.text === 'unobserve')
            && p.arguments.length === 1 && p.arguments[0] === cur) return true
      }
      if (ts.isBinaryExpression(p) && [
        ts.SyntaxKind.EqualsEqualsToken,
        ts.SyntaxKind.EqualsEqualsEqualsToken,
        ts.SyntaxKind.ExclamationEqualsToken,
        ts.SyntaxKind.ExclamationEqualsEqualsToken,
      ].includes(p.operatorToken.kind)) return true
      if (isInBooleanTestPosition(cur)) return true
      // Allow read-only local `const btn = control.current` aliases when every
      // read of `btn` itself satisfies `isSafeElementExprUsage`.
      if (depth < 2 && ts.isVariableDeclaration(p) && p.initializer === cur && ts.isIdentifier(p.name)
          && p.parent && ts.isVariableDeclarationList(p.parent) && (p.parent.flags & ts.NodeFlags.Const)) {
        const aliasSym = symbolAt(p.name)
        if (!aliasSym || assigned.has(aliasSym) || fileAssigned.has(aliasSym)) return false
        let allSafe = true
        visitValue(node.body, n => {
          if (!allSafe) return false
          if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === aliasSym) {
            if (!isSafeElementExprUsage(n, depth + 1)) { allSafe = false; return false }
          }
        }, false)
        return allSafe
      }
      return false
    }

    function isSafeRefUsage(id) {
      const parent = id.parent
      if (!parent) return false
      if (ts.isJsxExpression(parent) && parent.parent
          && ts.isJsxAttribute(parent.parent) && parent.parent.name.text === 'ref') {
        return true
      }
      if (ts.isPropertyAccessExpression(parent) && parent.expression === id
          && parent.name.text === 'current') {
        return isSafeElementExprUsage(parent, 0)
      }
      return false
    }

    // Track ALL `useRef(...)` declarations across `node.body` — including
    // shadowed inner params, `let` declarations, and destructured `useRef`
    // bindings (`[P2-1]`) — so no unsynced ref holding a committing callback
    // or `reason` can evade auditing, while `allLocalRefSyms` / `localRefSymbols`
    // stay strict top-level `const` refs.
    const allLocalRefSyms = new Set()
    const localRefSymbols = new Set()
    const allRefDecls = []
    const topLevelDeclSet = new Set()
    for (const stmt of bodyStatements) {
      if (!ts.isVariableStatement(stmt)) continue
      const isConstStmt = Boolean(stmt.declarationList.flags & ts.NodeFlags.Const)
      for (const decl of stmt.declarationList.declarations) {
        if (isConstStmt) topLevelDeclSet.add(decl)
      }
    }
    // Class-level `useRef` allowlist (`R11 P0-3a`): every value-read of
    // `useRef` / `React.useRef` inside an audited component MUST be the direct
    // non-optional callee of a top-level `const ref = useRef(...)` statement in
    // `bodyStatements`, and no module-scope helper wrapping `useRef`
    // (`fileUseRefHolders`, e.g. `useStickyRef`, `{ mk: useRef }`, `useRef.bind`)
    // may be referenced as a value inside an audited component.
    const unreadableUseRefNodes = []
    function isDirectTopLevelUseRefCallee(refNode) {
      let cur = refNode
      while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
      const call = cur.parent
      if (!call || !ts.isCallExpression(call) || call.expression !== cur || call.questionDotToken) return false
      let anc = call
      while (anc.parent && (ts.isParenthesizedExpression(anc.parent)
          || ts.isAsExpression(anc.parent) || ts.isNonNullExpression(anc.parent)
          || ts.isSatisfiesExpression(anc.parent) || ts.isTypeAssertionExpression(anc.parent))) {
        anc = anc.parent
      }
      const decl = anc.parent
      return Boolean(decl && ts.isVariableDeclaration(decl) && decl.initializer === anc
        && ts.isIdentifier(decl.name) && topLevelDeclSet.has(decl))
    }
    const scanUseRefNode = n => {
      if (isReactImport(n, symbolAt, 'useRef')) {
        if (!isDirectTopLevelUseRefCallee(n)) unreadableUseRefNodes.push(n)
        return
      }
      if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const s = refSymbol(n)
        if (s && fileUseRefHolders.has(s)) {
          const par = n.parent
          const isJsxTag = Boolean(par
            && (ts.isJsxOpeningElement(par) || ts.isJsxSelfClosingElement(par) || ts.isJsxClosingElement(par))
            && par.tagName === n)
          if (!isJsxTag) unreadableUseRefNodes.push(n)
        }
      }
    }
    for (const p of node.parameters) visitValue(p, scanUseRefNode, false)
    visitValue(node.body, scanUseRefNode, false)

    // Audit EVERY `useRef(...)` call across `node.body` — direct `const`/`let`
    // bindings, destructured bindings (`const { current: box } = useRef(...)`),
    // aliased `const mkRef = useRef`, AND non-direct-var calls (`[P1-3]`).
    const useRefAliases = new Set()
    let refAliasChanged = true
    while (refAliasChanged) {
      refAliasChanged = false
      const checkDecl = d => {
        if (!ts.isVariableDeclaration(d) || !ts.isIdentifier(d.name) || !d.initializer) return
        const s = symbolAt(d.name)
        const u = unwrapExpr(d.initializer)
        if (!s || !u) return
        if ((isReactImport(u, symbolAt, 'useRef') || (ts.isIdentifier(u) && useRefAliases.has(refSymbol(u))))
            && !useRefAliases.has(s)) {
          useRefAliases.add(s)
          refAliasChanged = true
        }
      }
      for (const stmt of source.statements) {
        if (ts.isVariableStatement(stmt)) for (const d of stmt.declarationList.declarations) checkDecl(d)
      }
      visitValue(node.body, checkDecl, false)
    }
    visitValue(node.body, call => {
      if (!ts.isCallExpression(call)) return
      const refCallee = unwrapExpr(call.expression)
      const isDirectUseRef = isReactImport(refCallee, symbolAt, 'useRef')
      const isAliasedUseRef = Boolean(refCallee && ts.isIdentifier(refCallee) && useRefAliases.has(refSymbol(refCallee)))
      if (!isDirectUseRef && !isAliasedUseRef) return
      const initArg = call.arguments[0] ? unwrapExpr(call.arguments[0]) : null
      let unwrappedAnc = call
      while (unwrappedAnc.parent && (ts.isParenthesizedExpression(unwrappedAnc.parent)
          || ts.isAsExpression(unwrappedAnc.parent) || ts.isNonNullExpression(unwrappedAnc.parent)
          || ts.isSatisfiesExpression(unwrappedAnc.parent) || ts.isTypeAssertionExpression(unwrappedAnc.parent))) {
        unwrappedAnc = unwrappedAnc.parent
      }
      const directParent = unwrappedAnc.parent
      if (directParent && ts.isVariableDeclaration(directParent) && directParent.initializer === unwrappedAnc) {
        if (!ts.isIdentifier(directParent.name)) {
          const boundSyms = new Set()
          collectBindingSymbols(directParent.name, boundSyms, symbolAt)
          allRefDecls.push({ sym: null, boundSyms, name: directParent.name.getText().slice(0, 40), initArg, destructured: true })
          return
        }
        const sym = symbolAt(directParent.name)
        if (!sym) return
        const isStableConst = isDirectUseRef && !call.questionDotToken && topLevelDeclSet.has(directParent)
          && !assigned.has(sym) && !fileAssigned.has(sym)
        allRefDecls.push({ sym, name: directParent.name.text, initArg, destructured: false, isStableConst })
        if (isStableConst) {
          allLocalRefSyms.add(sym)
          let allSafe = true
          visitValue(node.body, n => {
            if (!allSafe) return false
            if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === sym) {
              if (!isSafeRefUsage(n)) { allSafe = false; return false }
            }
          }, false)
          if (allSafe) localRefSymbols.add(sym)
        }
        return
      }
      // Non-direct-var `useRef(...)` call: collect any enclosing binding / write
      // targets or inline mutations so sticky `.current` containers are audited.
      const boundSyms = new Set()
      const directWrites = []
      const directCalls = []
      let cur = unwrappedAnc
      while (cur.parent && !ts.isBlock(cur.parent) && !ts.isFunctionLike(cur.parent)
          && !ts.isSourceFile(cur.parent)) {
        const par = cur.parent
        if (ts.isVariableDeclaration(par) && par.initializer === cur) {
          collectBindingSymbols(par.name, boundSyms, symbolAt)
          break
        }
        if (ts.isBinaryExpression(par) && isAssignmentOperator(par.operatorToken.kind)) {
          if (par.right === cur) {
            collectWriteTargets(par.left, boundSyms, refSymbol, true)
          } else if (par.left === cur) {
            directWrites.push(par)
          }
          break
        }
        if (ts.isCallExpression(par)) {
          if (par.expression === cur) {
            directCalls.push(par)
          } else if (par.arguments.includes(cur)) {
            const recv = receiverRootSymbol(par.expression, refSymbol)
            if (recv) boundSyms.add(recv)
          }
        }
        cur = par
      }
      allRefDecls.push({
        sym: null,
        boundSyms,
        directWrites,
        directCalls,
        name: call.getText().slice(0, 40),
        initArg,
        destructured: true,
      })
    }, false)

    // Track `useState` & `useReducer` setter/dispatch -> value symbol sets
    // (including object-destructured `const [{ retry }, setFailure] = useState(...)`,
    // `useReducer`, two-step tuple unpack `const pair = useState(...); const [fn, setFn] = pair`,
    // and indexed `pair[0]`/`pair[1]`, `[P1-1]`), plus persistent containers
    // (`R12 P0-2`) and local wrapper helpers (`FN3a–c`).
    const stateSetterToValue = new Map()
    const allStateSetterSyms = new Set()
    const stateTupleSyms = new Set()
    const stateTupleValueSyms = new Map()
    const addStateSetterTarget = (setSym, valSym) => {
      if (!setSym) return false
      allStateSetterSyms.add(setSym)
      if (!valSym) return false
      let set = stateSetterToValue.get(setSym)
      if (!set) { set = new Set(); stateSetterToValue.set(setSym, set) }
      if (!set.has(valSym)) { set.add(valSym); return true }
      return false
    }
    const addStateTupleValue = (tupleSym, valSym) => {
      if (!tupleSym || !valSym) return false
      let set = stateTupleValueSyms.get(tupleSym)
      if (!set) { set = new Set(); stateTupleValueSyms.set(tupleSym, set) }
      if (!set.has(valSym)) { set.add(valSym); return true }
      return false
    }
    const literalIndexOf = expr => {
      expr = unwrapExpr(expr)
      if (!expr) return null
      if (ts.isNumericLiteral(expr)) return Number(expr.text)
      if (ts.isPrefixUnaryExpression(expr) && expr.operator === ts.SyntaxKind.MinusToken
          && ts.isNumericLiteral(unwrapExpr(expr.operand))) {
        return -Number(unwrapExpr(expr.operand).text)
      }
      const s = literalStringValue(expr)
      if (s === '0') return 0
      if (s === '1') return 1
      if (s === '-1') return -1
      if (s === '-2') return -2
      return null
    }
    const tuplePropIndexOf = propNode => {
      if (!propNode) return null
      if (ts.isComputedPropertyName(propNode)) return literalIndexOf(propNode.expression)
      if (ts.isNumericLiteral(propNode)) return Number(propNode.text)
      if (ts.isIdentifier(propNode)) {
        if (propNode.text === '0') return 0
        if (propNode.text === '1') return 1
        return null
      }
      const s = literalStringValue(propNode)
      if (s === '0') return 0
      if (s === '1') return 1
      return null
    }
    const stateTupleAccess = expr => {
      expr = unwrapExpr(expr)
      if (!expr) return null
      if (ts.isElementAccessExpression(expr)) {
        const base = unwrapExpr(expr.expression)
        const idx = literalIndexOf(expr.argumentExpression)
        const srcSym = base && ts.isIdentifier(base) ? refSymbol(base) : undefined
        if (srcSym && stateTupleSyms.has(srcSym) && (idx === 0 || idx === 1)) {
          return { tupleSym: srcSym, idx }
        }
      } else if (ts.isCallExpression(expr) && !expr.questionDotToken && expr.arguments.length === 1
          && !ts.isSpreadElement(expr.arguments[0])) {
        const c = unwrapExpr(expr.expression)
        if (c && ts.isPropertyAccessExpression(c) && c.name.text === 'at') {
          const base = unwrapExpr(c.expression)
          const rawIdx = literalIndexOf(expr.arguments[0])
          const srcSym = base && ts.isIdentifier(base) ? refSymbol(base) : undefined
          if (srcSym && stateTupleSyms.has(srcSym)) {
            if (rawIdx === 0 || rawIdx === -2) return { tupleSym: srcSym, idx: 0 }
            if (rawIdx === 1 || rawIdx === -1) return { tupleSym: srcSym, idx: 1 }
          }
        }
      }
      return null
    }
    const stateTupleSetterRootSym = callee => {
      const acc = stateTupleAccess(callee)
      return acc && acc.idx === 1 ? acc.tupleSym : undefined
    }
    const bindStateObjectPattern = (objPat, srcTupleSym) => {
      let changed = false
      const valSyms = new Set(srcTupleSym ? [srcTupleSym] : [])
      const setSyms = new Set()
      for (const el of objPat.elements) {
        if (el.dotDotDotToken) {
          const rest = new Set()
          collectBindingSymbols(el.name, rest, symbolAt)
          for (const r of rest) {
            persistentContainerSyms.add(r)
            if (!stateTupleSyms.has(r)) { stateTupleSyms.add(r); changed = true }
            if (srcTupleSym) {
              for (const v of (stateTupleValueSyms.get(srcTupleSym) ?? [])) {
                if (addStateTupleValue(r, v)) changed = true
              }
            }
          }
          continue
        }
        const idx = tuplePropIndexOf(el.propertyName ?? el.name)
        const b = new Set()
        collectBindingSymbols(el.name, b, symbolAt)
        if (idx === 0) {
          for (const v of b) {
            valSyms.add(v)
            persistentContainerSyms.add(v)
            if (srcTupleSym && addStateTupleValue(srcTupleSym, v)) changed = true
          }
        } else if (idx === 1) {
          for (const s of b) { setSyms.add(s); allStateSetterSyms.add(s) }
        } else {
          for (const v of b) persistentContainerSyms.add(v)
        }
      }
      for (const s of setSyms) {
        for (const v of valSyms) {
          if (addStateSetterTarget(s, v)) changed = true
        }
        if (srcTupleSym) {
          for (const v of (stateTupleValueSyms.get(srcTupleSym) ?? [])) {
            if (addStateSetterTarget(s, v)) changed = true
          }
        }
      }
      return changed
    }
    const persistentContainerSyms = new Set()
    const localPersistentHooks = new Set(filePersistentHookHolders)
    const isPersistentHookExpr = expr => {
      let hit = false
      visitValue(expr, sub => {
        if (hit) return false
        if (isReactImport(sub, symbolAt, 'useState')
            || isReactImport(sub, symbolAt, 'useReducer')
            || isReactImport(sub, symbolAt, 'useMemo')) {
          hit = true; return false
        }
        if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)
            && localPersistentHooks.has(refSymbol(sub))) {
          hit = true; return false
        }
      }, true)
      return hit
    }
    // Seed local aliases & parameter defaults of `useState`/`useReducer`/`useMemo`
    // (`mkState = useState`, `const mk = useState`, etc.).
    let pHookChanged = true
    for (let iter = 0; iter < 16 && pHookChanged; iter++) {
      pHookChanged = false
      const checkParamOrDecl = d => {
        if ((ts.isParameter(d) || ts.isBindingElement(d) || ts.isVariableDeclaration(d))
            && d.initializer && isPersistentHookExpr(d.initializer)) {
          // Only treat non-call initializers (e.g. `mk = useState`, `mk = useState.bind(null)`)
          // or helper definitions as hook aliases; call results go to `persistentContainerSyms`.
          const u = unwrapExpr(d.initializer)
          const isHookRef = Boolean(u && (
            !ts.isCallExpression(u)
            || (ts.isPropertyAccessExpression(unwrapExpr(u.expression))
                && unwrapExpr(u.expression).name.text === 'bind')
          ))
          const bound = new Set()
          collectBindingSymbols(d.name, bound, symbolAt)
          for (const b of bound) {
            if (isHookRef) {
              if (!localPersistentHooks.has(b)) { localPersistentHooks.add(b); pHookChanged = true }
            } else if (!persistentContainerSyms.has(b)) {
              persistentContainerSyms.add(b)
            }
          }
        }
      }
      for (const p of node.parameters) visitValue(p, checkParamOrDecl, false)
      visitValue(node.body, checkParamOrDecl, false)
    }
    visitValue(node.body, n => {
      if (!ts.isCallExpression(n)) return
      const callee = unwrapExpr(n.expression)
      const isStateOrReducer = isReactImport(callee, symbolAt, 'useState')
        || isReactImport(callee, symbolAt, 'useReducer')
      const isMemoCall = isReactImport(callee, symbolAt, 'useMemo')
      const isAnyPersistent = isStateOrReducer || isMemoCall || isPersistentHookExpr(n.expression)
      if (!isAnyPersistent) return
      let cur = n
      while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
          || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
          || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
        cur = cur.parent
      }
      const par = cur.parent
      if (par && ts.isVariableDeclaration(par) && par.initializer === cur) {
        if (isStateOrReducer && ts.isArrayBindingPattern(par.name)) {
          const [valEl, setEl] = par.name.elements
          const valSyms = new Set()
          if (valEl && ts.isBindingElement(valEl)) {
            collectBindingSymbols(valEl.name, valSyms, symbolAt)
            for (const v of valSyms) {
              persistentContainerSyms.add(v)
              if (valEl.dotDotDotToken) stateTupleSyms.add(v)
            }
          }
          if (setEl && ts.isBindingElement(setEl)) {
            const setSyms = new Set()
            collectBindingSymbols(setEl.name, setSyms, symbolAt)
            for (const s of setSyms) {
              allStateSetterSyms.add(s)
              for (const v of valSyms) addStateSetterTarget(s, v)
            }
          }
        } else if (isStateOrReducer && ts.isObjectBindingPattern(par.name)) {
          bindStateObjectPattern(par.name, null)
        } else {
          const bound = new Set()
          collectBindingSymbols(par.name, bound, symbolAt)
          for (const b of bound) {
            persistentContainerSyms.add(b)
            if (isStateOrReducer && ts.isIdentifier(par.name)) stateTupleSyms.add(b)
          }
        }
        return
      }
      // Non-direct-var `useState`/`useReducer`/`useMemo` / helper hook call:
      let anc = cur
      while (anc.parent && !ts.isBlock(anc.parent) && !ts.isFunctionLike(anc.parent)
          && !ts.isSourceFile(anc.parent)) {
        const up = anc.parent
        if (ts.isVariableDeclaration(up) && up.initializer === anc) {
          collectBindingSymbols(up.name, persistentContainerSyms, symbolAt)
          break
        }
        if (ts.isBinaryExpression(up) && isAssignmentOperator(up.operatorToken.kind) && up.right === anc) {
          collectWriteTargets(up.left, persistentContainerSyms, refSymbol, true)
          break
        }
        anc = up
      }
    }, false)
    let sAliasChanged = true
    while (sAliasChanged) {
      sAliasChanged = false
      visitValue(node.body, n => {
        if (!ts.isVariableDeclaration(n) || !n.initializer) return
        const u = unwrapExpr(n.initializer)
        if (!u) return
        if (ts.isIdentifier(u)) {
          const srcSym = refSymbol(u)
          if (!srcSym) return
          if (stateTupleSyms.has(srcSym)) {
            if (ts.isIdentifier(n.name)) {
              const dstSym = symbolAt(n.name)
              if (dstSym && !stateTupleSyms.has(dstSym)) {
                stateTupleSyms.add(dstSym)
                persistentContainerSyms.add(dstSym)
                sAliasChanged = true
              }
              if (dstSym) {
                for (const v of (stateTupleValueSyms.get(srcSym) ?? [])) {
                  if (addStateTupleValue(dstSym, v)) sAliasChanged = true
                }
              }
            } else if (ts.isArrayBindingPattern(n.name)) {
              const [valEl, setEl] = n.name.elements
              const valSyms = new Set([srcSym])
              if (valEl && ts.isBindingElement(valEl)) {
                const b = new Set()
                collectBindingSymbols(valEl.name, b, symbolAt)
                for (const v of b) {
                  valSyms.add(v)
                  persistentContainerSyms.add(v)
                  if (addStateTupleValue(srcSym, v)) sAliasChanged = true
                  if (valEl.dotDotDotToken && !stateTupleSyms.has(v)) {
                    stateTupleSyms.add(v); sAliasChanged = true
                  }
                }
              }
              if (setEl && ts.isBindingElement(setEl)) {
                const setSyms = new Set()
                collectBindingSymbols(setEl.name, setSyms, symbolAt)
                for (const s of setSyms) {
                  for (const v of valSyms) {
                    if (addStateSetterTarget(s, v)) sAliasChanged = true
                  }
                  for (const v of (stateTupleValueSyms.get(srcSym) ?? [])) {
                    if (addStateSetterTarget(s, v)) sAliasChanged = true
                  }
                }
              }
            } else if (ts.isObjectBindingPattern(n.name)) {
              if (bindStateObjectPattern(n.name, srcSym)) sAliasChanged = true
            }
          }
          const valSet = stateSetterToValue.get(srcSym)
          if ((valSet || allStateSetterSyms.has(srcSym)) && ts.isIdentifier(n.name)) {
            const dstSym = symbolAt(n.name)
            if (dstSym) {
              if (!allStateSetterSyms.has(dstSym)) { allStateSetterSyms.add(dstSym); sAliasChanged = true }
              for (const v of (valSet ?? [])) {
                if (addStateSetterTarget(dstSym, v)) sAliasChanged = true
              }
            }
          }
        } else {
          const acc = stateTupleAccess(u)
          if (acc) {
            if (acc.idx === 0) {
              const b = new Set()
              collectBindingSymbols(n.name, b, symbolAt)
              for (const v of b) {
                persistentContainerSyms.add(v)
                if (addStateTupleValue(acc.tupleSym, v)) sAliasChanged = true
              }
            } else if (acc.idx === 1) {
              const setSyms = new Set()
              collectBindingSymbols(n.name, setSyms, symbolAt)
              for (const s of setSyms) {
                allStateSetterSyms.add(s)
                if (addStateSetterTarget(s, acc.tupleSym)) sAliasChanged = true
                for (const v of (stateTupleValueSyms.get(acc.tupleSym) ?? [])) {
                  if (addStateSetterTarget(s, v)) sAliasChanged = true
                }
              }
            }
          }
        }
      })
    }

    // Track local helper functions `h(p)` whose body writes a parameter into a
    // component-scoped state setter, ref, variable, or container (`FN3b`/`FN3c`).
    const localParamSinks = new Map()
    const localHelperFns = []
    visitValue(node.body, n => {
      if (ts.isFunctionDeclaration(n) && n.name && n.body) {
        const s = symbolAt(n.name)
        if (s) localHelperFns.push({ sym: s, fnNode: n })
      } else if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
        let init = unwrapExpr(n.initializer)
        if (init && ts.isCallExpression(init) && !init.questionDotToken
            && init.arguments.length >= 1 && !ts.isSpreadElement(init.arguments[0])
            && isReactImport(unwrapExpr(init.expression), symbolAt, 'useCallback')) {
          init = unwrapExpr(init.arguments[0])
        }
        if (init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) && init.body) {
          const s = symbolAt(n.name)
          if (s) localHelperFns.push({ sym: s, fnNode: init })
        }
      }
    }, false)
    // Track transitive aliases of local mutable containers and `useRef`s
    // (`const list = arrRef.current`, `const box = boxRef.current`,
    // `const { current: list } = arrRef`) so member/element writes and
    // mutators (`list[idx] = ...`, `box.fn = ...`, `list.push(...)`) propagate
    // taint back to every backing root and trip the ref-sync audit (`R7 P0-1`).
    const containerAliasToRoots = new Map()
    const CONTAINER_LOOKUP_METHODS = new Set(['get', 'at', 'values', 'entries'])
    function collectAliasedContainerSyms(expr, out) {
      expr = unwrapExpr(expr)
      if (!expr || isTypeOnlyNode(expr)) return
      if (ts.isFunctionDeclaration(expr) || ts.isFunctionExpression(expr) || ts.isArrowFunction(expr)) return
      if (ts.isIdentifier(expr)) {
        const s = refSymbol(expr)
        if (s && isDeclaredInside(s, node)) out.add(s)
        return
      }
      if (ts.isPropertyAccessExpression(expr) || ts.isElementAccessExpression(expr)) {
        collectAliasedContainerSyms(expr.expression, out)
        return
      }
      if (ts.isObjectLiteralExpression(expr)) {
        for (const prop of expr.properties) {
          if (ts.isSpreadAssignment(prop)) collectAliasedContainerSyms(prop.expression, out)
          else if (ts.isPropertyAssignment(prop)) collectAliasedContainerSyms(prop.initializer, out)
          else if (ts.isShorthandPropertyAssignment(prop)) collectAliasedContainerSyms(prop.name, out)
        }
        return
      }
      if (ts.isArrayLiteralExpression(expr)) {
        for (const el of expr.elements) {
          collectAliasedContainerSyms(ts.isSpreadElement(el) ? el.expression : el, out)
        }
        return
      }
      if (ts.isConditionalExpression(expr)) {
        collectAliasedContainerSyms(expr.whenTrue, out)
        collectAliasedContainerSyms(expr.whenFalse, out)
        return
      }
      if (ts.isBinaryExpression(expr) && [
        ts.SyntaxKind.AmpersandAmpersandToken,
        ts.SyntaxKind.BarBarToken,
        ts.SyntaxKind.QuestionQuestionToken,
      ].includes(expr.operatorToken.kind)) {
        collectAliasedContainerSyms(expr.left, out)
        collectAliasedContainerSyms(expr.right, out)
        return
      }
      if (ts.isCallExpression(expr)) {
        const c = unwrapExpr(expr.expression)
        if (c && ts.isPropertyAccessExpression(c) && CONTAINER_LOOKUP_METHODS.has(c.name.text)) {
          collectAliasedContainerSyms(c.expression, out)
        }
      }
    }
    const localHelperBySym = new Map(localHelperFns.map(h => [h.sym, h.fnNode]))
    function linkContainerAlias(aliasSym, rootSyms) {
      if (!aliasSym || allLocalRefSyms.has(aliasSym)) return false
      let changed = false
      let set = containerAliasToRoots.get(aliasSym)
      for (const r of rootSyms) {
        if (!r || r === aliasSym) continue
        if (!set) { set = new Set(); containerAliasToRoots.set(aliasSym, set) }
        if (!set.has(r)) { set.add(r); changed = true }
        const trans = containerAliasToRoots.get(r)
        if (trans) {
          for (const tr of trans) {
            if (tr !== aliasSym && !set.has(tr)) { set.add(tr); changed = true }
          }
        }
      }
      return changed
    }
    let aliasChanged = true
    while (aliasChanged) {
      aliasChanged = false
      visitValue(node.body, cur => {
        if (ts.isVariableDeclaration(cur) && cur.initializer) {
          const roots = new Set()
          collectAliasedContainerSyms(cur.initializer, roots)
          if (roots.size > 0) {
            const bound = new Set()
            collectBindingSymbols(cur.name, bound, symbolAt)
            for (const b of bound) { if (linkContainerAlias(b, roots)) aliasChanged = true }
          }
        } else if (ts.isBinaryExpression(cur) && isAssignmentOperator(cur.operatorToken.kind)) {
          const roots = new Set()
          collectAliasedContainerSyms(cur.right, roots)
          if (roots.size > 0) {
            const targets = new Set()
            collectWriteTargets(cur.left, targets, refSymbol, true)
            for (const t of targets) { if (linkContainerAlias(t, roots)) aliasChanged = true }
          }
        } else if ((ts.isForOfStatement(cur) || ts.isForInStatement(cur)) && cur.expression) {
          const roots = new Set()
          collectAliasedContainerSyms(cur.expression, roots)
          if (roots.size > 0) {
            const bound = new Set()
            if (ts.isVariableDeclarationList(cur.initializer)) {
              for (const d of cur.initializer.declarations) collectBindingSymbols(d.name, bound, symbolAt)
            } else {
              collectWriteTargets(cur.initializer, bound, refSymbol, true)
            }
            for (const b of bound) { if (linkContainerAlias(b, roots)) aliasChanged = true }
          }
        } else if (ts.isParameter(cur) && cur.initializer) {
          const roots = new Set()
          collectAliasedContainerSyms(cur.initializer, roots)
          if (roots.size > 0) {
            const bound = new Set()
            collectBindingSymbols(cur.name, bound, symbolAt)
            for (const b of bound) { if (linkContainerAlias(b, roots)) aliasChanged = true }
          }
        } else if (ts.isCallExpression(cur)) {
          const c = unwrapExpr(cur.expression)
          if (c && ts.isIdentifier(c)) {
            const cSym = refSymbol(c)
            const fnNode = localHelperBySym.get(cSym)
            if (fnNode) {
              for (let i = 0; i < fnNode.parameters.length && i < cur.arguments.length; i++) {
                if (ts.isSpreadElement(cur.arguments[i])) break
                const roots = new Set()
                collectAliasedContainerSyms(cur.arguments[i], roots)
                if (roots.size > 0) {
                  const bound = new Set()
                  collectBindingSymbols(fnNode.parameters[i].name, bound, symbolAt)
                  for (const b of bound) { if (linkContainerAlias(b, roots)) aliasChanged = true }
                }
              }
            }
          }
        }
      }, false)
    }

    let sinkChanged = true
    while (sinkChanged) {
      sinkChanged = false
      for (const { sym: fnSym, fnNode } of localHelperFns) {
        if (fnNode.parameters.length === 0) continue
        const pSyms = new Set()
        for (const p of fnNode.parameters) collectBindingSymbols(p.name, pSyms, symbolAt)
        if (pSyms.size === 0) continue
        const readsParam = expr => {
          let hit = false
          visitValue(expr, cur => {
            if (hit) return false
            if (ts.isIdentifier(cur) && isValueReadIdentifier(cur) && pSyms.has(refSymbol(cur))) {
              hit = true; return false
            }
          }, true)
          return hit
        }
        let pAliasChanged = true
        while (pAliasChanged) {
          pAliasChanged = false
          visitValue(fnNode.body, cur => {
            if (ts.isVariableDeclaration(cur) && cur.initializer && readsParam(cur.initializer)) {
              const bound = new Set()
              collectBindingSymbols(cur.name, bound, symbolAt)
              for (const b of bound) { if (!pSyms.has(b)) { pSyms.add(b); pAliasChanged = true } }
            }
          }, true)
        }
        let dstSet = localParamSinks.get(fnSym)
        const addDst = dst => {
          if (!dst) return
          const allTargets = [dst, ...(containerAliasToRoots.get(dst) ?? [])]
          for (const t of allTargets) {
            if (!t || isDeclaredInside(t, fnNode)) continue
            if (!dstSet) { dstSet = new Set(); localParamSinks.set(fnSym, dstSet) }
            if (!dstSet.has(t)) { dstSet.add(t); sinkChanged = true }
          }
        }
        visitValue(fnNode.body, cur => {
          if (ts.isBinaryExpression(cur) && isAssignmentOperator(cur.operatorToken.kind)
              && !isTimerScheduleCall(cur.right, refSymbol) && readsParam(cur.right)) {
            const targets = new Set()
            collectWriteTargets(cur.left, targets, refSymbol, true)
            for (const t of targets) addDst(t)
            const uLhs = unwrapExpr(cur.left)
            if (uLhs && !ts.isIdentifier(uLhs)) {
              visitValue(uLhs, sub => {
                if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
                  const s = refSymbol(sub)
                  if (s) addDst(s)
                }
              }, true)
            }
          } else if ((ts.isForOfStatement(cur) || ts.isForInStatement(cur))
              && !ts.isVariableDeclarationList(cur.initializer)
              && !isTimerScheduleCall(cur.expression, refSymbol) && readsParam(cur.expression)) {
            const targets = new Set()
            collectWriteTargets(cur.initializer, targets, refSymbol, true)
            for (const t of targets) addDst(t)
            const uLhs = unwrapExpr(cur.initializer)
            if (uLhs && !ts.isIdentifier(uLhs)) {
              visitValue(uLhs, sub => {
                if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
                  const s = refSymbol(sub)
                  if (s) addDst(s)
                }
              }, true)
            }
          } else if (ts.isCallExpression(cur)) {
            const callee = unwrapExpr(cur.expression)
            const tupleSetterSym = stateTupleSetterRootSym(callee)
            if (callee && ts.isIdentifier(callee)) {
              const cs = refSymbol(callee)
              const svSet = stateSetterToValue.get(cs)
              if (svSet && cur.arguments.some(a => readsParam(a))) {
                for (const sv of svSet) addDst(sv)
              }
              const chained = localParamSinks.get(cs)
              if (chained && cur.arguments.some(a => readsParam(a))) {
                for (const d of chained) addDst(d)
              }
            } else if (tupleSetterSym && cur.arguments.some(a => readsParam(a))) {
              addDst(tupleSetterSym)
              for (const v of (stateTupleValueSyms.get(tupleSetterSym) ?? [])) addDst(v)
            }
            for (const t of mutatorTargets(cur, a => readsParam(a))) addDst(t)
          }
        }, true)
      }
    }

    function hasUnsafeRefAttr(item) {
      for (const attr of item.allAttrs) {
        if (attr.name !== 'ref') continue
        const u = attr.expr && unwrapExpr(attr.expr)
        if (!(u && ts.isIdentifier(u) && localRefSymbols.has(refSymbol(u)))) return true
      }
      return false
    }

    function mutatorTargets(callNode, argMatches) {
      const targets = []
      const callee = unwrapExpr(callNode.expression)
      if (!callee || !(ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
        return targets
      }
      const recvSym = receiverRootSymbol(callee.expression, refSymbol)
      if (recvSym && callNode.arguments.some(arg => argMatches(arg))) {
        targets.push(recvSym)
      }
      if (ts.isPropertyAccessExpression(callee)
          && (callee.name.text === 'call' || callee.name.text === 'apply')
          && callNode.arguments.length >= 2
          && callNode.arguments.slice(1).some(arg => argMatches(arg))) {
        const targetSym = receiverRootSymbol(callNode.arguments[0], refSymbol)
        if (targetSym) targets.push(targetSym)
      }
      return targets
    }

    // Shared fixed-point taint propagator used across all 5 taint sets so
    // `ForOf`/`ForIn`, parameter/destructuring defaults, `useState` setters,
    // `CatchClause` throws, array iterator callbacks (`.map`/`.forEach`), and
    // container mutators are enforced uniformly everywhere.
    function propagateTaint(targetSet, matches, opts = {}) {
      const skipInit = opts.skipInit ?? (() => false)
      const skipRight = opts.skipRight ?? (() => false)
      const skipSym = opts.skipSym ?? (() => false)
      const onEscape = opts.onEscape ?? null
      const addEscapedTarget = opts.addEscapedTarget ?? false

      function addSym(sym) {
        if (sym && !skipSym(sym) && !targetSet.has(sym)) {
          targetSet.add(sym)
          return true
        }
        return false
      }
      function handleTarget(sym, siteNode) {
        if (!sym || skipSym(sym)) return false
        if (!isDeclaredInside(sym, node)) {
          if (onEscape) onEscape(siteNode)
          return addEscapedTarget ? addSym(sym) : false
        }
        return addSym(sym)
      }
      function blockHasMatchingThrow(block, throwingFns) {
        let found = false
        function walkTry(cur) {
          if (!cur || found || isTypeOnlyNode(cur)) return
          if (ts.isFunctionDeclaration(cur) || ts.isFunctionExpression(cur) || ts.isArrowFunction(cur)) return
          if (ts.isThrowStatement(cur) && cur.expression && matches(cur.expression)) {
            found = true; return
          }
          if (ts.isCallExpression(cur)) {
            const cSym = receiverRootSymbol(cur.expression, refSymbol)
            if (cSym && throwingFns.has(cSym)) { found = true; return }
          }
          ts.forEachChild(cur, walkTry)
        }
        walkTry(block)
        return found
      }

      const throwingFns = new Set()
      let changed = true
      while (changed) {
        changed = false
        visitValue(node.body, n => {
          if (ts.isFunctionDeclaration(n) && n.name && n.body) {
            const sym = symbolAt(n.name)
            if (sym) {
              if (matches(n.body) && addSym(sym)) changed = true
              if (!throwingFns.has(sym) && blockHasMatchingThrow(n.body, throwingFns)) {
                throwingFns.add(sym); changed = true
              }
            }
          } else if (ts.isClassDeclaration(n) && n.name) {
            const sym = symbolAt(n.name)
            if (sym && matches(n) && addSym(sym)) changed = true
          } else if (ts.isVariableDeclaration(n) && n.initializer) {
            const uInit = unwrapExpr(n.initializer)
            if (uInit && (ts.isArrowFunction(uInit) || ts.isFunctionExpression(uInit)) && uInit.body
                && ts.isIdentifier(n.name)) {
              const fnSym = symbolAt(n.name)
              if (fnSym && !throwingFns.has(fnSym) && blockHasMatchingThrow(uInit.body, throwingFns)) {
                throwingFns.add(fnSym); changed = true
              }
            }
            if (!skipInit(n.initializer) && matches(n.initializer)) {
              const bound = new Set()
              collectBindingSymbols(n.name, bound, symbolAt)
              for (const sym of bound) {
                if (addSym(sym)) changed = true
              }
            }
          } else if (ts.isBindingElement(n) && n.initializer
              && !skipInit(n.initializer) && matches(n.initializer)) {
            const bound = new Set()
            collectBindingSymbols(n.name, bound, symbolAt)
            for (const sym of bound) {
              if (addSym(sym)) changed = true
            }
          } else if (ts.isParameter(n) && n.initializer
              && !skipInit(n.initializer) && matches(n.initializer)) {
            const bound = new Set()
            collectBindingSymbols(n.name, bound, symbolAt)
            for (const sym of bound) {
              if (addSym(sym)) changed = true
            }
          } else if ((ts.isForOfStatement(n) || ts.isForInStatement(n))
              && matches(n.expression)) {
            if (ts.isVariableDeclarationList(n.initializer)) {
              for (const decl of n.initializer.declarations) {
                const bound = new Set()
                collectBindingSymbols(decl.name, bound, symbolAt)
                for (const sym of bound) {
                  if (addSym(sym)) changed = true
                }
              }
            } else {
              const targets = new Set()
              collectWriteTargets(n.initializer, targets, refSymbol, true)
              for (const sym of targets) {
                if (handleTarget(sym, n)) changed = true
              }
            }
          } else if (ts.isTryStatement(n) && n.catchClause && n.catchClause.variableDeclaration
              && blockHasMatchingThrow(n.tryBlock, throwingFns)) {
            const bound = new Set()
            collectBindingSymbols(n.catchClause.variableDeclaration.name, bound, symbolAt)
            for (const sym of bound) {
              if (addSym(sym)) changed = true
            }
          } else if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)
              && !skipRight(n.right) && matches(n.right)) {
            const targets = new Set()
            collectWriteTargets(n.left, targets, refSymbol, true)
            const uLeft = unwrapExpr(n.left)
            const isMemberWrite = Boolean(uLeft && !ts.isIdentifier(uLeft))
            for (const sym of targets) {
              if (handleTarget(sym, n)) changed = true
              if (isMemberWrite) {
                const roots = containerAliasToRoots.get(sym)
                if (roots) {
                  for (const r of roots) {
                    if (handleTarget(r, n)) changed = true
                  }
                }
              }
            }
          } else if (ts.isCallExpression(n)) {
            const callee = unwrapExpr(n.expression)
            // `useState`/`useReducer` setter/dispatch and local param-sink helpers
            // (`saveRetry(commit)`, `remember(commit)`) propagate taint to targets.
            const tupleSetterSym = stateTupleSetterRootSym(callee)
            if (callee && ts.isIdentifier(callee)) {
              const cs = refSymbol(callee)
              const valSet = stateSetterToValue.get(cs)
              if (valSet && n.arguments.some(arg => !skipRight(arg) && matches(arg))) {
                for (const valSym of valSet) {
                  if (addSym(valSym)) changed = true
                }
              }
              const sinkSyms = localParamSinks.get(cs)
              if (sinkSyms && n.arguments.some(arg => !skipRight(arg) && matches(arg))) {
                for (const dst of sinkSyms) {
                  if (handleTarget(dst, n)) changed = true
                }
              }
            } else if (tupleSetterSym && n.arguments.some(arg => !skipRight(arg) && matches(arg))) {
              if (addSym(tupleSetterSym)) changed = true
              for (const v of (stateTupleValueSyms.get(tupleSetterSym) ?? [])) {
                if (addSym(v)) changed = true
              }
            }
            // Array iterator/reducer callback params: taint element param,
            // `...rest`, and 3rd+ (`array`) param (for `reduce`/`reduceRight`,
            // accumulator, element, `...rest`, and 4th+ `array` param).
            if (callee && ts.isPropertyAccessExpression(callee)
                && (ARRAY_ITER_METHODS.has(callee.name.text) || ARRAY_REDUCE_METHODS.has(callee.name.text))
                && matches(callee.expression)
                && n.arguments.length >= 1) {
              const cb = unwrapExpr(n.arguments[0])
              if (cb && (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb))) {
                const isReduce = ARRAY_REDUCE_METHODS.has(callee.name.text)
                for (let idx = 0; idx < cb.parameters.length; idx++) {
                  const param = cb.parameters[idx]
                  const taintedParam = Boolean(param.dotDotDotToken)
                    || (isReduce ? (idx === 0 || idx === 1 || idx >= 3) : (idx === 0 || idx >= 2))
                  if (!taintedParam) continue
                  const bound = new Set()
                  collectBindingSymbols(param.name, bound, symbolAt)
                  for (const sym of bound) {
                    if (addSym(sym)) changed = true
                  }
                }
              }
            }
            // Container mutator call: `fns.push(commit)`, `map.set('k', commit)`.
            for (const sym of mutatorTargets(n, arg => !skipRight(arg) && matches(arg))) {
              if (handleTarget(sym, n)) changed = true
              const roots = containerAliasToRoots.get(sym)
              if (roots) {
                for (const r of roots) {
                  if (handleTarget(r, n)) changed = true
                }
              }
            }
          }
        })
      }
    }

    // Track direct `const answer = useAct(...)` wrappers, `const [sending, once] =
    // useInFlight(...)` runners, and provably-primitive local bindings (`sending`,
    // `refused`, `reason`, primitive `const`s) from `./session` / React.
    const actWrapperSyms = new Set()
    const inFlightRunners = new Set()
    const primitiveLocalSyms = new Set()
    for (const stmt of bodyStatements) {
      if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
      for (const decl of stmt.declarationList.declarations) {
        if (!decl.initializer) continue
        const init = unwrapExpr(decl.initializer)
        if (ts.isIdentifier(decl.name) && names.get(decl.name.text) === 1) {
          const sym = symbolAt(decl.name)
          if (!sym || assigned.has(sym) || fileAssigned.has(sym)) continue
          if (init && ts.isCallExpression(init) && !init.questionDotToken) {
            const callee = unwrapExpr(init.expression)
            if (callee && ts.isIdentifier(callee) && namedImport(callee, symbolAt, './session', 'useAct')) {
              actWrapperSyms.add(sym)
            }
          }
        } else if (ts.isArrayBindingPattern(decl.name) && init && ts.isCallExpression(init) && !init.questionDotToken) {
          const callee = unwrapExpr(init.expression)
          const [el0, el1] = decl.name.elements
          if (callee && ts.isIdentifier(callee) && namedImport(callee, symbolAt, './session', 'useInFlight')) {
            if (el0 && ts.isBindingElement(el0) && ts.isIdentifier(el0.name)) {
              const s0 = symbolAt(el0.name)
              if (s0 && !assigned.has(s0) && !fileAssigned.has(s0)) primitiveLocalSyms.add(s0)
            }
            if (el1 && ts.isBindingElement(el1) && ts.isIdentifier(el1.name)) {
              const s1 = symbolAt(el1.name)
              if (s1 && !assigned.has(s1) && !fileAssigned.has(s1)) inFlightRunners.add(s1)
            }
          } else if (callee && ts.isIdentifier(callee)
              && (namedImport(callee, symbolAt, './session', 'useRefusal')
                  || namedImport(callee, symbolAt, './session', 'useDraft'))) {
            if (el0 && ts.isBindingElement(el0) && ts.isIdentifier(el0.name)) {
              const s0 = symbolAt(el0.name)
              if (s0 && !assigned.has(s0) && !fileAssigned.has(s0)) primitiveLocalSyms.add(s0)
            }
          }
        }
      }
    }
    // Also recognize component props that receive a `./session::useInFlight`
    // runner at every call site in `source` (e.g. `SeriousEvent.tsx::ActivateForm`'s `once={onceActivate}`).
    if (allPropBindings.size > 0) {
      let ownCompSym = null
      if (ts.isFunctionDeclaration(node) && node.name) ownCompSym = symbolAt(node.name)
      else if (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) {
        ownCompSym = symbolAt(node.parent.name)
      }
      if (ownCompSym) {
        const isUseInFlightRunnerExpr = expr => {
          expr = unwrapExpr(expr)
          if (!expr || !ts.isIdentifier(expr)) return false
          const s = refSymbol(expr)
          if (!s || fileAssigned.has(s) || s.declarations?.length !== 1) return false
          const d = s.declarations[0]
          if (!ts.isBindingElement(d) || !d.parent || !ts.isArrayBindingPattern(d.parent)) return false
          if (d.parent.elements[1] !== d) return false
          const vd = d.parent.parent
          if (!vd || !ts.isVariableDeclaration(vd) || !vd.initializer) return false
          const init = unwrapExpr(vd.initializer)
          return Boolean(init && ts.isCallExpression(init) && !init.questionDotToken
            && ts.isIdentifier(unwrapExpr(init.expression))
            && namedImport(unwrapExpr(init.expression), symbolAt, './session', 'useInFlight'))
        }
        const sites = jsxCallSitesByCompSym.get(ownCompSym) ?? []
        if (sites.length > 0) {
          for (const [pSym, pName] of allPropBindings) {
            if (assigned.has(pSym) || fileAssigned.has(pSym)) continue
            let allRunner = true
            for (const sub of sites) {
              let foundAttr = false
              for (const attr of sub.attributes.properties) {
                if (ts.isJsxSpreadAttribute(attr)) { allRunner = false; break }
                if (ts.isIdentifier(attr.name) && attr.name.text === pName) {
                  foundAttr = true
                  if (!(attr.initializer && ts.isJsxExpression(attr.initializer)
                      && attr.initializer.expression && isUseInFlightRunnerExpr(attr.initializer.expression))) {
                    allRunner = false; break
                  }
                }
              }
              if (!allRunner || !foundAttr) { allRunner = false; break }
            }
            if (allRunner) inFlightRunners.add(pSym)
          }
        }
      }
    }

    // Propagate `useAct(...)` wrappers into verified inner transport helper
    // parameters (e.g. `postFreeze(..., wrap, ...)` in `ConsoleShell.tsx`) when
    // every call site passes a verified `actWrapperSyms` identifier to that param.
    const verifiedInnerFnsMap = compVerifiedInnerTransportFns.get(compInfo)
    if (verifiedInnerFnsMap && verifiedInnerFnsMap.size > 0 && actWrapperSyms.size > 0) {
      for (const [fnSym, fnNode] of verifiedInnerFnsMap) {
        if (!fnNode || !fnNode.parameters) continue
        for (let pi = 0; pi < fnNode.parameters.length; pi++) {
          const p = fnNode.parameters[pi]
          if (p.dotDotDotToken || !ts.isIdentifier(p.name)) continue
          const pSym = symbolAt(p.name)
          if (!pSym || assigned.has(pSym) || fileAssigned.has(pSym)) continue
          let calls = 0
          let allAct = true
          visitValue(node.body, c => {
            if (!allAct) return false
            if (ts.isCallExpression(c) && !c.questionDotToken) {
              const ce = unwrapExpr(c.expression)
              if (ce && ts.isIdentifier(ce) && refSymbol(ce) === fnSym) {
                calls++
                if (pi >= c.arguments.length || ts.isSpreadElement(c.arguments[pi])) {
                  allAct = false; return false
                }
                const argU = unwrapExpr(c.arguments[pi])
                if (!(argU && ts.isIdentifier(argU) && actWrapperSyms.has(refSymbol(argU)))) {
                  allAct = false; return false
                }
              }
            }
          }, false)
          if (calls > 0 && allAct) actWrapperSyms.add(pSym)
        }
      }
    }

    function isDirectNetworkCallExpr(expr) {
      expr = unwrapExpr(expr)
      if (!expr || !ts.isCallExpression(expr) || expr.questionDotToken) return false
      const callee = unwrapExpr(expr.expression)
      if (!callee) return false
      if (ts.isIdentifier(callee) && callee.text === 'fetch' && !refSymbol(callee)) return true
      if (ts.isPropertyAccessExpression(callee)) {
        const p = callee.name.text
        const base = unwrapExpr(callee.expression)
        if (p === 'fetch' && base && ts.isIdentifier(base)
            && NETWORK_GLOBAL_OWNERS.has(base.text) && !refSymbol(base)) return true
        if (base && ts.isIdentifier(base) && base.text === 'axios'
            && !refSymbol(base) && AXIOS_METHODS.has(p)) return true
      }
      return false
    }

    function fnReturnsOnlyHttpResponseOrJson(fnNode) {
      if (!fnNode || !fnNode.body || !ts.isBlock(fnNode.body)) return false
      const jsonSyms = new Set()
      const isHttpJsonExpr = expr => {
        let e = unwrapExpr(expr)
        while (e && ts.isAwaitExpression(e)) e = unwrapExpr(e.expression)
        if (!e) return true
        if (e.kind === ts.SyntaxKind.NullKeyword || e.kind === ts.SyntaxKind.UndefinedKeyword
            || e.kind === ts.SyntaxKind.TrueKeyword || e.kind === ts.SyntaxKind.FalseKeyword
            || ts.isStringLiteral(e) || ts.isNumericLiteral(e)) return true
        if (isDirectNetworkCallExpr(e)) return true
        if (ts.isIdentifier(e) && jsonSyms.has(refSymbol(e))) return true
        if (ts.isConditionalExpression(e)) {
          return isHttpJsonExpr(e.whenTrue) && isHttpJsonExpr(e.whenFalse)
        }
        if (ts.isCallExpression(e) && !e.questionDotToken) {
          const c = unwrapExpr(e.expression)
          if (c && ts.isPropertyAccessExpression(c)) {
            if (['json', 'text', 'blob', 'arrayBuffer'].includes(c.name.text)) return true
            if (c.name.text === 'catch' || c.name.text === 'then') return isHttpJsonExpr(c.expression)
          }
        }
        return false
      }
      const candidateLetJsonSyms = new Set()
      visitValue(fnNode.body, sub => {
        if (ts.isFunctionDeclaration(sub) || ts.isFunctionExpression(sub) || ts.isArrowFunction(sub)) return false
        if (ts.isVariableDeclaration(sub) && ts.isIdentifier(sub.name)) {
          const s = symbolAt(sub.name)
          if (!s) return
          if (sub.initializer && isHttpJsonExpr(sub.initializer) && !fileAssigned.has(s)) {
            jsonSyms.add(s)
          } else if (!sub.initializer || isHttpJsonExpr(sub.initializer)) {
            candidateLetJsonSyms.add(s)
          }
        }
      }, false)
      for (const s of candidateLetJsonSyms) {
        let allSafeAssigns = true
        visitValue(fnNode.body, sub => {
          if (!allSafeAssigns) return false
          if (ts.isFunctionDeclaration(sub) || ts.isFunctionExpression(sub) || ts.isArrowFunction(sub)) return false
          if (ts.isBinaryExpression(sub) && isAssignmentOperator(sub.operatorToken.kind)) {
            const targets = new Set()
            collectWriteTargets(sub.left, targets, refSymbol, true)
            if (targets.has(s)) {
              if (sub.operatorToken.kind !== ts.SyntaxKind.EqualsToken
                  || !ts.isIdentifier(unwrapExpr(sub.left))
                  || !isHttpJsonExpr(sub.right)) {
                allSafeAssigns = false; return false
              }
            }
          }
        }, false)
        if (allSafeAssigns) jsonSyms.add(s)
      }
      let ok = true
      visitValue(fnNode.body, sub => {
        if (!ok) return false
        if (ts.isFunctionDeclaration(sub) || ts.isFunctionExpression(sub) || ts.isArrowFunction(sub)) return false
        if (ts.isReturnStatement(sub) && sub.expression && !isHttpJsonExpr(sub.expression)) {
          ok = false; return false
        }
      }, false)
      return ok
    }

    function isNetworkResponseExpr(expr) {
      let cur = unwrapExpr(expr)
      while (cur && ts.isAwaitExpression(cur)) cur = unwrapExpr(cur.expression)
      if (!cur || !ts.isCallExpression(cur) || cur.questionDotToken) return false
      if (isDirectNetworkCallExpr(cur)) return true
      const callee = unwrapExpr(cur.expression)
      if (callee && ts.isIdentifier(callee) && actWrapperSyms.has(refSymbol(callee))
          && cur.arguments.length === 1 && !ts.isSpreadElement(cur.arguments[0])) {
        return isNetworkResponseExpr(cur.arguments[0])
      }
      if (callee && ts.isIdentifier(callee)) {
        const cs = refSymbol(callee)
        if (cs && verifiedInnerFnsMap?.has(cs) && fnReturnsOnlyHttpResponseOrJson(verifiedInnerFnsMap.get(cs))) {
          return true
        }
        if (cs && fileNetworkBodyParams.has(cs) && fileNetworkBodyParams.get(cs) !== 'opaque'
            && fnReturnsOnlyHttpResponseOrJson(fileTopFnNodes.get(cs))) {
          return true
        }
      }
      return false
    }

    // 1. Identify direct commit sinks and propagate prop-callback aliases,
    //    reason-tainted symbols, and committing symbols to fixed point.
    const directSinks = new Set()
    const directActiveSinks = new Set()
    const reasonPayloads = new Set()
    const propParamSyms = new Set(allPropBindings.keys())
    if (propsObjectSymbol) propParamSyms.add(propsObjectSymbol)
    if (restPropsSymbol) propParamSyms.add(restPropsSymbol)

    function nodeReadsProp(root, stopAtJsx = true) {
      let found = false
      visitValue(root, n => {
        if (found) return false
        if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
          const sym = refSymbol(n)
          if (sym && propParamSyms.has(sym)) { found = true; return false }
        }
      }, stopAtJsx)
      return found
    }

    const escapedProps = []
    const escapedPropNodes = new Set()
    propagateTaint(propParamSyms, expr => nodeReadsProp(expr, true), {
      skipInit: expr => isReasonHook(expr) || isSafeSessionHookCall(expr, symbolAt)
        || isTimerScheduleCall(expr, refSymbol) || ts.isTemplateExpression(unwrapExpr(expr)),
      skipRight: expr => isSafeSessionHookCall(expr, symbolAt)
        || isTimerScheduleCall(expr, refSymbol) || ts.isTemplateExpression(unwrapExpr(expr)),
      skipSym: sym => sym === compInfo.reason,
      addEscapedTarget: true,
      onEscape: site => {
        if (!escapedPropNodes.has(site)) {
          escapedPropNodes.add(site)
          escapedProps.push(site.getText())
        }
      },
    })

    const reasonTainted = new Set()
    const reasonTaintedNodes = new Set()
    const opaqueConsumerItems = new Set()
    const escapedReasons = []
    const escapedReasonNodes = new Set()
    if (ctx.isRoot && compInfo.reason) {
      reasonTainted.add(compInfo.reason)
    } else if (!ctx.isRoot) {
      for (const [sym, propName] of allPropBindings) {
        if (ctx.reasonTaintedPropNames.has(propName) || ctx.hasReasonSpread) {
          reasonTainted.add(sym)
        }
      }
      if (propsObjectSymbol && (ctx.reasonTaintedPropNames.size > 0 || ctx.hasReasonSpread)) {
        reasonTainted.add(propsObjectSymbol)
      }
      if (restPropsSymbol) {
        const destructuredNames = new Set(allPropBindings.values())
        const restHasReason = ctx.hasReasonSpread
          || [...ctx.reasonTaintedPropNames].some(p => !destructuredNames.has(p))
        if (restHasReason) reasonTainted.add(restPropsSymbol)
      }
    }
    // Collect JSX once early so `<Ctx.Consumer>` and refs attached to
    // reason-bound `<input>` / `<select>` / `<textarea>` controls enter
    // `reasonTainted` before fixed-point propagation.
    const { items, nonJsxExprs, jsxIifesAndDecls } = collectJsxItems(node.body)
    const localCtxState = collectLocalContextState(node.body)
    const reasonTaintedObjFields = new Map()
    const handledFieldDestrInits = new Set()

    const PURE_PRIMITIVE_METHODS = new Set([
      'trim', 'trimStart', 'trimEnd', 'trimLeft', 'trimRight',
      'toLowerCase', 'toUpperCase', 'toLocaleLowerCase', 'toLocaleUpperCase',
      'substring', 'substr', 'charAt', 'charCodeAt', 'codePointAt',
      'startsWith', 'endsWith', 'includes', 'indexOf', 'lastIndexOf',
      'padStart', 'padEnd', 'repeat', 'normalize',
      'toFixed', 'toPrecision', 'toExponential', 'toString',
    ])

    function isPureBuiltinReadCall(callNode) {
      if (!callNode || !ts.isCallExpression(callNode) || callNode.questionDotToken) return false
      const c = unwrapExpr(callNode.expression)
      if (!c) return false
      if (ts.isIdentifier(c) && !refSymbol(c)
          && (c.text === 'Boolean' || c.text === 'String' || c.text === 'Number')) {
        return true
      }
      if (ts.isPropertyAccessExpression(c) && c.name.text === 'isArray') {
        const base = unwrapExpr(c.expression)
        if (base && ts.isIdentifier(base) && base.text === 'Array' && !refSymbol(base)) {
          return true
        }
      }
      return false
    }

    function isReactHookDepArray(arr) {
      if (!arr || !ts.isArrayLiteralExpression(arr)) return false
      let cur = arr
      while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
          || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
          || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
        cur = cur.parent
      }
      const p = cur.parent
      if (!p || !ts.isCallExpression(p) || p.questionDotToken || p.arguments.length < 2 || p.arguments[1] !== cur) {
        return false
      }
      const callee = unwrapExpr(p.expression)
      return Boolean(callee && (
        isReactImport(callee, symbolAt, 'useMemo')
        || isReactImport(callee, symbolAt, 'useCallback')
        || isReactImport(callee, symbolAt, 'useEffect')
        || isReactImport(callee, symbolAt, 'useLayoutEffect')
      ))
    }

    function isProvablyPrimitiveExpr(e, seen = new Set()) {
      e = unwrapExpr(e)
      if (!e) return false
      if (e.kind === ts.SyntaxKind.NullKeyword || e.kind === ts.SyntaxKind.UndefinedKeyword
          || e.kind === ts.SyntaxKind.TrueKeyword || e.kind === ts.SyntaxKind.FalseKeyword
          || ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)
          || ts.isTemplateExpression(e) || ts.isNumericLiteral(e)) return true
      if (ts.isPrefixUnaryExpression(e)
          && (e.operator === ts.SyntaxKind.ExclamationToken || e.operator === ts.SyntaxKind.PlusToken
              || e.operator === ts.SyntaxKind.MinusToken || e.operator === ts.SyntaxKind.TildeToken)) return true
      if (ts.isTypeOfExpression(e) || ts.isVoidExpression(e)) return true
      if (ts.isPropertyAccessExpression(e) && e.name.text === 'length'
          && isProvablyPrimitiveExpr(e.expression, seen)) return true
      if (ts.isBinaryExpression(e)) {
        const op = e.operatorToken.kind
        if (op === ts.SyntaxKind.EqualsEqualsToken || op === ts.SyntaxKind.EqualsEqualsEqualsToken
            || op === ts.SyntaxKind.ExclamationEqualsToken || op === ts.SyntaxKind.ExclamationEqualsEqualsToken
            || op === ts.SyntaxKind.LessThanToken || op === ts.SyntaxKind.LessThanEqualsToken
            || op === ts.SyntaxKind.GreaterThanToken || op === ts.SyntaxKind.GreaterThanEqualsToken
            || op === ts.SyntaxKind.InKeyword || op === ts.SyntaxKind.InstanceOfKeyword
            || op === ts.SyntaxKind.PlusToken || op === ts.SyntaxKind.MinusToken
            || op === ts.SyntaxKind.AsteriskToken || op === ts.SyntaxKind.SlashToken
            || op === ts.SyntaxKind.PercentToken) return true
        if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.BarBarToken
            || op === ts.SyntaxKind.QuestionQuestionToken) {
          return isProvablyPrimitiveExpr(e.left, seen) && isProvablyPrimitiveExpr(e.right, seen)
        }
      }
      if (ts.isConditionalExpression(e)) {
        return isProvablyPrimitiveExpr(e.whenTrue, seen) && isProvablyPrimitiveExpr(e.whenFalse, seen)
      }
      if (ts.isCallExpression(e)) {
        if (isPureBuiltinReadCall(e)) return true
        const c = unwrapExpr(e.expression)
        if (c && predicate(c)) return true
        // Require the receiver itself to be provably primitive (`[P0-4]`, closing
        // `{ trim() { return <External /> } }.trim()` and custom `.toString()`).
        if (c && ts.isPropertyAccessExpression(c) && PURE_PRIMITIVE_METHODS.has(c.name.text)
            && isProvablyPrimitiveExpr(c.expression, seen)) return true
      }
      if (ts.isIdentifier(e)) {
        const sym = refSymbol(e)
        if (e.text === 'undefined' && (!sym || !isDeclaredInSource(sym, source))) return true
        if (!sym || seen.has(sym)) return false
        if (primitiveLocalSyms.has(sym)) return true
        if (constants.has(sym)) {
          seen.add(sym)
          return isProvablyPrimitiveExpr(constants.get(sym), seen)
        }
      }
      return false
    }

    // Strict read-usage allowlist (`[P0-5]`): certify that a same-file child
    // component NEVER mutates, aliases unsafely, or forwards a given prop to an
    // unverified component/helper (`<RefusalBanner signal={refusalSignal} />`
    // passes while `const a = sig; a.status = n`, `<GrandMut sig={sig} />`,
    // `for (const a of [sig])`, and `stampSig(sig, n)` are all refused).
    const compPropNonMutatingCache = new Map()
    function compDoesNotMutateProp(childComp, propName, visiting = new Set()) {
      let inner = compPropNonMutatingCache.get(childComp)
      if (inner?.has(propName)) return inner.get(propName)
      const visitKey = `${childComp.name}#${propName}`
      if (visiting.has(visitKey)) return false
      const save = val => {
        if (visiting.size === 0) {
          if (!inner) { inner = new Map(); compPropNonMutatingCache.set(childComp, inner) }
          inner.set(propName, val)
        }
        return val
      }
      if (!childComp || !childComp.node || !childComp.node.body) return save(false)
      const propSyms = new Set()
      for (const [s, pName] of childComp.allPropBindings) {
        if (pName === propName) propSyms.add(s)
      }
      if (childComp.propsObjectSymbol) propSyms.add(childComp.propsObjectSymbol)
      if (childComp.restPropsSymbol && ![...childComp.allPropBindings.values()].includes(propName)) {
        propSyms.add(childComp.restPropsSymbol)
      }
      if (propSyms.size === 0) return save(true)
      const childAssigned = childComp.assigned
      for (const ps of propSyms) {
        if (childAssigned.has(ps) || fileAssigned.has(ps)) return save(false)
      }
      const childLocalRefs = new Set()
      const childStateSetters = new Map()
      visitValue(childComp.node.body, n => {
        if (ts.isVariableDeclaration(n) && n.initializer && n.parent
            && ts.isVariableDeclarationList(n.parent) && (n.parent.flags & ts.NodeFlags.Const)) {
          const init = unwrapExpr(n.initializer)
          if (ts.isIdentifier(n.name) && init && ts.isCallExpression(init) && !init.questionDotToken
              && isReactImport(unwrapExpr(init.expression), symbolAt, 'useRef')) {
            const rs = symbolAt(n.name)
            if (rs && !childAssigned.has(rs) && !fileAssigned.has(rs)) childLocalRefs.add(rs)
          } else if (ts.isArrayBindingPattern(n.name) && init && ts.isCallExpression(init) && !init.questionDotToken
              && (isReactImport(unwrapExpr(init.expression), symbolAt, 'useState')
                  || isReactImport(unwrapExpr(init.expression), symbolAt, 'useReducer'))) {
            const [el0, el1] = n.name.elements
            if (el0 && ts.isBindingElement(el0) && el1 && ts.isBindingElement(el1) && ts.isIdentifier(el1.name)) {
              const vs = new Set()
              collectBindingSymbols(el0.name, vs, symbolAt)
              const ss = symbolAt(el1.name)
              if (ss && vs.size > 0) childStateSetters.set(ss, vs)
            }
          }
        }
      }, false)
      const tracked = new Set(propSyms)
      const mentionsTracked = expr => {
        let hit = false
        visitValue(expr, sub => {
          if (hit) return false
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub) && tracked.has(refSymbol(sub))) {
            hit = true; return false
          }
        }, false)
        return hit
      }
      let trChanged = true
      for (let iter = 0; iter < 16 && trChanged; iter++) {
        trChanged = false
        visitValue(childComp.node.body, n => {
          if (ts.isVariableDeclaration(n) && n.initializer
              && n.parent && ts.isVariableDeclarationList(n.parent)
              && Boolean(n.parent.flags & ts.NodeFlags.Const) && mentionsTracked(n.initializer)) {
            const b = new Set()
            collectBindingSymbols(n.name, b, symbolAt)
            for (const s of b) {
              if (!childAssigned.has(s) && !fileAssigned.has(s) && !tracked.has(s)) {
                tracked.add(s); trChanged = true
              }
            }
          } else if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken
              && mentionsTracked(n.right)) {
            const lhs = unwrapExpr(n.left)
            if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
                && ts.isIdentifier(unwrapExpr(lhs.expression))) {
              const rs = refSymbol(unwrapExpr(lhs.expression))
              if (rs && childLocalRefs.has(rs) && !tracked.has(rs)) {
                tracked.add(rs); trChanged = true
              }
            }
          } else if (ts.isCallExpression(n) && !n.questionDotToken && n.arguments.some(a => mentionsTracked(a))) {
            const c = unwrapExpr(n.expression)
            const cs = c && ts.isIdentifier(c) ? refSymbol(c) : undefined
            const vs = cs && childStateSetters.get(cs)
            if (vs) {
              for (const v of vs) {
                if (!childAssigned.has(v) && !fileAssigned.has(v) && !tracked.has(v)) {
                  tracked.add(v); trChanged = true
                }
              }
            }
          }
        }, false)
      }
      const nextVisiting = new Set(visiting)
      nextVisiting.add(visitKey)
      function isChildStrictReadPos(exprNode, depth = 0) {
        if (depth > 24) return false
        let cur = exprNode
        while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
            || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
            || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
          cur = cur.parent
        }
        if (isOnAssignmentLhs(cur)) return false
        const par = cur.parent
        if (!par) return false
        if ((ts.isPropertyAccessExpression(par) || ts.isElementAccessExpression(par)) && par.expression === cur) {
          return isChildStrictReadPos(par, depth + 1)
        }
        if (ts.isElementAccessExpression(par) && par.argumentExpression === cur) return true
        if (ts.isPrefixUnaryExpression(par) && par.operand === cur
            && (par.operator === ts.SyntaxKind.ExclamationToken || par.operator === ts.SyntaxKind.PlusToken
                || par.operator === ts.SyntaxKind.MinusToken || par.operator === ts.SyntaxKind.TildeToken)) {
          return true
        }
        if ((ts.isTypeOfExpression(par) || ts.isVoidExpression(par)) && par.expression === cur) return true
        if (ts.isBinaryExpression(par)) {
          const op = par.operatorToken.kind
          if (op === ts.SyntaxKind.EqualsToken && par.right === cur) {
            const lhs = unwrapExpr(par.left)
            if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
                && ts.isIdentifier(unwrapExpr(lhs.expression))) {
              const rs = refSymbol(unwrapExpr(lhs.expression))
              return Boolean(rs && childLocalRefs.has(rs) && tracked.has(rs))
            }
            return false
          }
          if ([
            ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.EqualsEqualsEqualsToken,
            ts.SyntaxKind.ExclamationEqualsToken, ts.SyntaxKind.ExclamationEqualsEqualsToken,
            ts.SyntaxKind.LessThanToken, ts.SyntaxKind.LessThanEqualsToken,
            ts.SyntaxKind.GreaterThanToken, ts.SyntaxKind.GreaterThanEqualsToken,
            ts.SyntaxKind.InKeyword, ts.SyntaxKind.InstanceOfKeyword,
            ts.SyntaxKind.PlusToken, ts.SyntaxKind.MinusToken,
            ts.SyntaxKind.AsteriskToken, ts.SyntaxKind.SlashToken,
            ts.SyntaxKind.PercentToken, ts.SyntaxKind.AsteriskAsteriskToken,
            ts.SyntaxKind.LessThanLessThanToken, ts.SyntaxKind.GreaterThanGreaterThanToken,
            ts.SyntaxKind.GreaterThanGreaterThanGreaterThanToken,
            ts.SyntaxKind.AmpersandToken, ts.SyntaxKind.BarToken, ts.SyntaxKind.CaretToken,
          ].includes(op)) return true
          if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.BarBarToken
              || op === ts.SyntaxKind.QuestionQuestionToken) {
            return isChildStrictReadPos(par, depth + 1)
          }
          return false
        }
        if (ts.isConditionalExpression(par)) {
          if (par.condition === cur) return true
          return isChildStrictReadPos(par, depth + 1)
        }
        if (ts.isTemplateSpan(par) && par.expression === cur) {
          const tmpl = par.parent
          return Boolean(tmpl && ts.isTemplateExpression(tmpl)
            && !(tmpl.parent && ts.isTaggedTemplateExpression(tmpl.parent) && tmpl.parent.template === tmpl))
        }
        if ((ts.isIfStatement(par) || ts.isWhileStatement(par) || ts.isDoStatement(par)
            || ts.isSwitchStatement(par) || ts.isCaseClause(par)) && par.expression === cur) {
          return true
        }
        if (ts.isForStatement(par) && par.condition === cur) return true
        if (ts.isArrayLiteralExpression(par) && par.elements.includes(cur)) {
          return isReactHookDepArray(par)
        }
        if (ts.isVariableDeclaration(par) && par.initializer === cur
            && par.parent && ts.isVariableDeclarationList(par.parent)
            && Boolean(par.parent.flags & ts.NodeFlags.Const)
            && (ts.isIdentifier(par.name) || ts.isObjectBindingPattern(par.name))) {
          const bound = new Set()
          collectBindingSymbols(par.name, bound, symbolAt)
          return [...bound].every(b => tracked.has(b))
        }
        if (ts.isCallExpression(par) && !par.questionDotToken && par.arguments.includes(cur)) {
          if (isPureBuiltinReadCall(par)) return true
          const callee = unwrapExpr(par.expression)
          if (callee && isReactImport(callee, symbolAt, 'useRef') && par.arguments.length === 1) {
            let anc = par
            while (anc.parent && (ts.isParenthesizedExpression(anc.parent) || ts.isAsExpression(anc.parent)
                || ts.isNonNullExpression(anc.parent) || ts.isSatisfiesExpression(anc.parent))) {
              anc = anc.parent
            }
            if (anc.parent && ts.isVariableDeclaration(anc.parent) && anc.parent.initializer === anc
                && ts.isIdentifier(anc.parent.name)) {
              const rs = symbolAt(anc.parent.name)
              return Boolean(rs && childLocalRefs.has(rs) && tracked.has(rs))
            }
          }
          const cs = callee && ts.isIdentifier(callee) ? refSymbol(callee) : undefined
          if (cs && childStateSetters.has(cs)) {
            return [...childStateSetters.get(cs)].every(v => tracked.has(v))
          }
          const argIdx = par.arguments.indexOf(cur)
          if (cs && argIdx >= 0 && !par.arguments.slice(0, argIdx + 1).some(a => ts.isSpreadElement(a))
              && isNonMutatingFileHelper(cs, argIdx)) {
            if (par.parent && ts.isExpressionStatement(par.parent)) return true
            return isChildStrictReadPos(par, depth + 1)
          }
          return false
        }
        if (ts.isJsxExpression(par) && par.expression === cur) {
          const gp = par.parent
          if (gp && (ts.isJsxElement(gp) || ts.isJsxFragment(gp))) return true
          if (gp && ts.isJsxAttribute(gp) && gp.initializer === par) {
            const elem = gp.parent && ts.isJsxAttributes(gp.parent) ? gp.parent.parent : null
            if (elem && (ts.isJsxOpeningElement(elem) || ts.isJsxSelfClosingElement(elem))) {
              const tag = elem.tagName
              if (ts.isIdentifier(tag) && /^[a-z]/.test(tag.text) && gp.name.text !== 'ref') return true
              if (ts.isIdentifier(tag)) {
                const grandChild = childComponents.get(symbolAt(tag))
                if (grandChild && compDoesNotMutateProp(grandChild, gp.name.text, nextVisiting)) return true
              }
            }
          }
        }
        return false
      }
      let safe = true
      visitValue(childComp.node.body, n => {
        if (!safe) return false
        if (!ts.isIdentifier(n) || !isValueReadIdentifier(n)) return
        const s = refSymbol(n)
        if (!s || !tracked.has(s)) return
        if (childLocalRefs.has(s)) {
          let cur = n
          while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
          const par = cur.parent
          if (!(par && ts.isPropertyAccessExpression(par) && par.expression === cur && par.name.text === 'current')) {
            safe = false; return false
          }
          let up = par
          while (up.parent && ts.isParenthesizedExpression(up.parent)) up = up.parent
          if (up.parent && ts.isBinaryExpression(up.parent)
              && up.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken
              && up.parent.left === up) {
            return
          }
          if (!isChildStrictReadPos(par, 0)) { safe = false; return false }
          return
        }
        if (!isChildStrictReadPos(n, 0)) { safe = false; return false }
      }, false)
      return save(safe)
    }

    function isAllowedPureReadPosition(exprNode, uVal, matchesSym, depth = 0, allowedMemoReturnNodes = null, visitedSetterSyms = null, visitedRefSyms = null) {
      if (depth > 24) return false
      let cur = exprNode
      while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
          || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
          || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
        cur = cur.parent
      }
      if (isOnAssignmentLhs(cur)) return false
      const par = cur.parent
      if (!par) return false
      if ((ts.isPropertyAccessExpression(par) || ts.isElementAccessExpression(par))
          && par.expression === cur) {
        return isAllowedPureReadPosition(par, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, visitedRefSyms)
      }
      if (ts.isElementAccessExpression(par) && par.argumentExpression === cur) {
        return true
      }
      if (ts.isPrefixUnaryExpression(par) && par.operand === cur
          && (par.operator === ts.SyntaxKind.ExclamationToken
              || par.operator === ts.SyntaxKind.PlusToken
              || par.operator === ts.SyntaxKind.MinusToken
              || par.operator === ts.SyntaxKind.TildeToken)) {
        return true
      }
      if ((ts.isTypeOfExpression(par) || ts.isVoidExpression(par)) && par.expression === cur) {
        return true
      }
      const isPureReadOnlyLocalRef = refSym => {
        if (!refSym || !allLocalRefSyms.has(refSym)) return false
        const nextRefs = new Set(visitedRefSyms ?? [])
        if (nextRefs.has(refSym)) return true
        nextRefs.add(refSym)
        let refSafe = true
        visitValue(node.body, sub => {
          if (!refSafe) return false
          if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub) || refSymbol(sub) !== refSym) return
          let rc = sub
          while (rc.parent && ts.isParenthesizedExpression(rc.parent)) rc = rc.parent
          const rp = rc.parent
          if (!(rp && ts.isPropertyAccessExpression(rp) && rp.expression === rc && rp.name.text === 'current')) {
            refSafe = false; return false
          }
          let up = rp
          while (up.parent && ts.isParenthesizedExpression(up.parent)) up = up.parent
          if (up.parent && ts.isBinaryExpression(up.parent)
              && up.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken
              && up.parent.left === up) {
            return
          }
          if (!isAllowedPureReadPosition(rp, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, nextRefs)) {
            refSafe = false; return false
          }
        }, false)
        return refSafe
      }
      if (ts.isBinaryExpression(par)) {
        const op = par.operatorToken.kind
        if (op === ts.SyntaxKind.EqualsToken && par.right === cur) {
          const lhs = unwrapExpr(par.left)
          if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
              && ts.isIdentifier(unwrapExpr(lhs.expression))) {
            return isPureReadOnlyLocalRef(refSymbol(unwrapExpr(lhs.expression)))
          }
          return false
        }
        if (op === ts.SyntaxKind.EqualsEqualsToken
            || op === ts.SyntaxKind.EqualsEqualsEqualsToken
            || op === ts.SyntaxKind.ExclamationEqualsToken
            || op === ts.SyntaxKind.ExclamationEqualsEqualsToken
            || op === ts.SyntaxKind.LessThanToken
            || op === ts.SyntaxKind.LessThanEqualsToken
            || op === ts.SyntaxKind.GreaterThanToken
            || op === ts.SyntaxKind.GreaterThanEqualsToken
            || op === ts.SyntaxKind.InKeyword
            || op === ts.SyntaxKind.InstanceOfKeyword
            || op === ts.SyntaxKind.PlusToken
            || op === ts.SyntaxKind.MinusToken
            || op === ts.SyntaxKind.AsteriskToken
            || op === ts.SyntaxKind.SlashToken
            || op === ts.SyntaxKind.PercentToken
            || op === ts.SyntaxKind.AsteriskAsteriskToken
            || op === ts.SyntaxKind.LessThanLessThanToken
            || op === ts.SyntaxKind.GreaterThanGreaterThanToken
            || op === ts.SyntaxKind.GreaterThanGreaterThanGreaterThanToken
            || op === ts.SyntaxKind.AmpersandToken
            || op === ts.SyntaxKind.BarToken
            || op === ts.SyntaxKind.CaretToken) {
          return true
        }
        if (op === ts.SyntaxKind.AmpersandAmpersandToken
            || op === ts.SyntaxKind.BarBarToken
            || op === ts.SyntaxKind.QuestionQuestionToken) {
          return isAllowedPureReadPosition(par, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, visitedRefSyms)
        }
        return false
      }
      if (ts.isConditionalExpression(par)) {
        if (par.condition === cur) return true
        return isAllowedPureReadPosition(par, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, visitedRefSyms)
      }
      if (ts.isTemplateSpan(par) && par.expression === cur) {
        const tmpl = par.parent
        return Boolean(tmpl && ts.isTemplateExpression(tmpl)
          && !(tmpl.parent && ts.isTaggedTemplateExpression(tmpl.parent)
               && tmpl.parent.template === tmpl))
      }
      if ((ts.isIfStatement(par) || ts.isWhileStatement(par) || ts.isDoStatement(par)
          || ts.isSwitchStatement(par) || ts.isCaseClause(par)) && par.expression === cur) {
        return true
      }
      if (ts.isForStatement(par) && par.condition === cur) {
        return true
      }
      // Allow returning a verified multi-statement `useMemo` local provider object (`[P1-1]`).
      if (ts.isReturnStatement(par) && par.expression === cur && allowedMemoReturnNodes?.has(par)) {
        return true
      }
      if (ts.isCallExpression(par)) {
        // 1. Pure built-in coercions (`Boolean(cur)`, `String(cur)`, `Number(cur)`, `Array.isArray(cur)`).
        if (par.arguments.includes(cur) && isPureBuiltinReadCall(par)) return true
        // 2. Pure read-only string/number methods on a provably-primitive receiver
        //    (`refused.trim()`, `(refused ?? '').trim().length > 0`, `[P1-3b]` / `[P0-4]`).
        if (par.expression === cur && ts.isPropertyAccessExpression(cur)
            && isProvablyPrimitiveExpr(cur.expression)) {
          if (PURE_PRIMITIVE_METHODS.has(cur.name.text)) return true
          if (cur.name.text === 'slice' || cur.name.text === 'split') {
            return isAllowedPureReadPosition(par, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, visitedRefSyms)
          }
        }
        // 3. Local `useRef(cur)` whose `.current` is strictly read-only (`sendingRef = useRef(sending)`).
        if (!par.questionDotToken && par.arguments.length === 1 && par.arguments[0] === cur
            && isReactImport(unwrapExpr(par.expression), symbolAt, 'useRef')) {
          let anc = par
          while (anc.parent && (ts.isParenthesizedExpression(anc.parent) || ts.isAsExpression(anc.parent)
              || ts.isNonNullExpression(anc.parent) || ts.isSatisfiesExpression(anc.parent))) {
            anc = anc.parent
          }
          if (anc.parent && ts.isVariableDeclaration(anc.parent) && anc.parent.initializer === anc
              && ts.isIdentifier(anc.parent.name)) {
            return isPureReadOnlyLocalRef(symbolAt(anc.parent.name))
          }
        }
        // 4. React state setters (`setLastSeq(refusalSignal.seq)`, `[P1-3b]` / `[P0-5]`):
        //    strict read-usage allowlist across all target state variables & aliases.
        if (!par.questionDotToken && par.arguments.includes(cur)) {
          const pCallee = unwrapExpr(par.expression)
          const pCalleeSym = pCallee && ts.isIdentifier(pCallee) ? refSymbol(pCallee) : undefined
          if (pCalleeSym && stateSetterToValue.has(pCalleeSym)) {
            return isSafeStateSetterCall(par, cur, uVal, allowedMemoReturnNodes, visitedSetterSyms)
          }
          // 5. Benign non-mutating same-file helpers / hooks (`usePrevious(sending)`, `[P1-3d]`).
          const argIdx = par.arguments.indexOf(cur)
          if (pCalleeSym && argIdx >= 0 && !par.arguments.slice(0, argIdx + 1).some(a => ts.isSpreadElement(a))
              && isNonMutatingFileHelper(pCalleeSym, argIdx)) {
            if (isProvablyPrimitiveExpr(cur)) return true
            return isAllowedPureReadPosition(par, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, visitedRefSyms)
          }
          // 6. `createContext(defaultVal)` for module-level `as const` defaults (`[P1-3c]`).
          if (pCallee && isReactImport(pCallee, symbolAt, 'createContext')) return true
        }
        return false
      }
      if (ts.isJsxExpression(par) && par.expression === cur) {
        const gp = par.parent
        if (gp && (ts.isJsxElement(gp) || ts.isJsxFragment(gp))) {
          return true
        }
        if (gp && ts.isJsxAttribute(gp) && gp.initializer === par) {
          const elem = gp.parent && ts.isJsxAttributes(gp.parent) ? gp.parent.parent : null
          if (elem && (ts.isJsxOpeningElement(elem) || ts.isJsxSelfClosingElement(elem))) {
            const tag = elem.tagName
            if (ts.isIdentifier(tag) && /^[a-z]/.test(tag.text) && gp.name.text !== 'ref') {
              return true
            }
            if (gp.name.text === 'value' && localProviderContextSymbol(tag, localCtxState.ctxAliases)) {
              return true
            }
            if (isProvablyPrimitiveExpr(cur)) return true
            if (ts.isIdentifier(tag)) {
              const childComp = childComponents.get(symbolAt(tag))
              if (childComp && compDoesNotMutateProp(childComp, gp.name.text)) return true
            }
          }
        }
        return false
      }
      if ((ts.isPropertyAssignment(par) && par.initializer === cur)
          || (ts.isShorthandPropertyAssignment(par) && par.name === cur)) {
        const obj = par.parent
        if (obj && ts.isObjectLiteralExpression(obj)) {
          if (uVal && obj === uVal) return true
          return isAllowedPureReadPosition(obj, uVal, matchesSym, depth + 1, allowedMemoReturnNodes, visitedSetterSyms, visitedRefSyms)
        }
        return false
      }
      if (ts.isArrayLiteralExpression(par) && par.elements.includes(cur)) {
        return isReactHookDepArray(par)
      }
      if (ts.isVariableDeclaration(par) && par.initializer === cur
          && par.parent && ts.isVariableDeclarationList(par.parent)
          && Boolean(par.parent.flags & ts.NodeFlags.Const)
          && (ts.isIdentifier(par.name) || ts.isObjectBindingPattern(par.name))) {
        const bound = new Set()
        collectBindingSymbols(par.name, bound, symbolAt)
        return [...bound].every(b => matchesSym(b))
      }
      return false
    }

    function symSetHasNonPureReadUsage(matchesSym, uVal, scanWholeFile = false, allowedMemoReturnNodes = null, visitedSetterSyms = null) {
      let unsafe = false
      const checkNode = sub => {
        if (unsafe) return false
        if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub)) return
        const s = refSymbol(sub)
        if (!matchesSym(s)) return
        if (!isAllowedPureReadPosition(sub, uVal, matchesSym, 0, allowedMemoReturnNodes, visitedSetterSyms)) {
          unsafe = true; return false
        }
      }
      if (scanWholeFile) {
        visitValue(source, checkNode, false)
      } else {
        for (const param of node.parameters) visitValue(param, checkNode, false)
        if (!unsafe) visitValue(node.body, checkNode, false)
      }
      return unsafe
    }

    function isSafeStateSetterCall(callNode, argExpr, uVal = null, allowedMemoReturnNodes = null, visitedSetterSyms = null) {
      if (!callNode || !ts.isCallExpression(callNode) || callNode.questionDotToken) return false
      if (!callNode.arguments.includes(argExpr)) return false
      const callee = unwrapExpr(callNode.expression)
      if (!callee || !ts.isIdentifier(callee)) return false
      const cs = refSymbol(callee)
      const valSet = cs && stateSetterToValue.get(cs)
      if (!valSet || valSet.size === 0) return false
      // Strict read-usage allowlist (`[P0-5]`): certify that EVERY target state
      // variable (and every transitive alias in `containerAliasToRoots`) is
      // strictly used in allowlisted pure read positions (closing
      // `<StampComp sig={savedSig} />`, `const a = savedSig; a.status = n`, etc.).
      const nextVisited = new Set(visitedSetterSyms ?? [])
      const unchecked = [...valSet].filter(v => !nextVisited.has(v))
      if (unchecked.length === 0) return true
      for (const v of unchecked) nextVisited.add(v)
      const rootsToCheck = new Set()
      for (const v of unchecked) {
        rootsToCheck.add(v)
        for (const r of (containerAliasToRoots.get(v) ?? [])) rootsToCheck.add(r)
      }
      const matchesVal = s => Boolean(s && (rootsToCheck.has(s)
        || [...rootsToCheck].some(r => containerAliasToRoots.get(s)?.has(r))))
      return !symSetHasNonPureReadUsage(matchesVal, uVal, false, allowedMemoReturnNodes, nextVisited)
    }

    function isUnmutatedLocalObjSym(objSym) {
      // Strict read-usage allowlist (`R11 P0-4` & R8 `[P0-3]`): return `true`
      // ONLY when every value-read of `objSym` in `node.body` is (i) JSX
      // `value={objSym}` on a file-local context provider, (ii) a read-only
      // property/literal-key access `objSym.k` / `objSym['k']` passing
      // `isAllowedPureReadPosition` (and any `const sig = objSym.k` alias is
      // also audited through `isAllowedPureReadPosition`), or (iii) top-level
      // `const { ... } = objSym` destructuring whose bound symbols are also
      // read-only (non-reason fields checked via `containerAliasToRoots`).
      if (!objSym || assigned.has(objSym) || fileAssigned.has(objSym)) return false
      const matchesObjAndAliases = s => Boolean(s && (s === objSym
        || containerAliasToRoots.get(s)?.has(objSym)))
      const directDestrSyms = new Set()
      let allAllowed = true
      visitValue(node.body, sub => {
        if (!allAllowed) return false
        if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub) || refSymbol(sub) !== objSym) return
        let cur = sub
        while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
            || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
            || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
          cur = cur.parent
        }
        const par = cur.parent
        if (!par) { allAllowed = false; return false }
        if (ts.isJsxExpression(par) && par.expression === cur
            && par.parent && ts.isJsxAttribute(par.parent) && par.parent.name.text === 'value'
            && par.parent.parent && ts.isJsxAttributes(par.parent.parent)
            && par.parent.parent.parent
            && (ts.isJsxOpeningElement(par.parent.parent.parent)
                || ts.isJsxSelfClosingElement(par.parent.parent.parent))
            && localProviderContextSymbol(par.parent.parent.parent.tagName, localCtxState.ctxAliases)) {
          return
        }
        if ((ts.isPropertyAccessExpression(par) && par.expression === cur)
            || (ts.isElementAccessExpression(par) && par.expression === cur
                && literalStringValue(par.argumentExpression) !== null)) {
          if (!isAllowedPureReadPosition(par, null, matchesObjAndAliases, 0)) {
            allAllowed = false; return false
          }
          return
        }
        if (ts.isVariableDeclaration(par) && par.initializer === cur
            && ts.isObjectBindingPattern(par.name)
            && topLevelDeclSet.has(par)) {
          collectBindingSymbols(par.name, directDestrSyms, symbolAt)
          return
        }
        allAllowed = false
        return false
      }, false)
      if (!allAllowed) return false
      // Audit every transitive alias derived from property reads of `objSym`
      // (such as `const sig = safety.refusalSignal; sig.status = ...`, `[P0-3]`).
      const matchesDerivedAliases = s => Boolean(s && s !== objSym
        && !directDestrSyms.has(s) && containerAliasToRoots.get(s)?.has(objSym))
      if (symSetHasNonPureReadUsage(matchesDerivedAliases, null, false)) return false
      return true
    }

    // Cross-component consumer audit (`[P0-3]`): certify that NO same-file
    // component or top-level function reading `ctxSym` mutates or unsafely
    // aliases a shared non-primitive field `fieldName` (closing `R7-B3a`,
    // `R7-B3b`, and `R7-B3c` smuggling into sibling consumers OR back into the
    // parent provider!).
    const consumerMutatesCtxFieldCache = new Map()
    function consumerMutatesContextField(ctxSym, fieldName) {
      let inner = consumerMutatesCtxFieldCache.get(ctxSym)
      if (inner?.has(fieldName)) return inner.get(fieldName)
      const save = val => {
        if (!inner) { inner = new Map(); consumerMutatesCtxFieldCache.set(ctxSym, inner) }
        inner.set(fieldName, val)
        return val
      }
      if (fileTopUnallowlistedCtxSyms.has(ctxSym)) return save(true)
      const fnNodesToAudit = []
      const seenFnNodes = new Set()
      const fnNodeToSym = new Map()
      for (const [fnSym, fnNode] of fileTopFnNodes.entries()) fnNodeToSym.set(fnNode, fnSym)
      for (const comp of components.values()) {
        if (comp.node?.body && !seenFnNodes.has(comp.node)) {
          seenFnNodes.add(comp.node); fnNodesToAudit.push(comp.node)
        }
      }
      for (const fnNode of fileTopFnNodes.values()) {
        if (fnNode?.body && !seenFnNodes.has(fnNode)) {
          seenFnNodes.add(fnNode); fnNodesToAudit.push(fnNode)
        }
      }
      function fnMutatesContextField(fnNode) {
        const fnCtxState = collectLocalContextState(fnNode.body)
        const fnAssigned = assignedSymbols(fnNode, refSymbol)
        const isJsxTagNameOfAuditedFn = id => Boolean(
          id.parent
          && (ts.isJsxOpeningElement(id.parent) || ts.isJsxSelfClosingElement(id.parent)
              || ts.isJsxClosingElement(id.parent))
          && id.parent.tagName === id
          && ts.isIdentifier(id)
          && (childComponents.has(refSymbol(id)) || fileTopFnNodes.has(refSymbol(id)))
        )
        const isPureJsxHoldingAuditedTagsOnly = sym => {
          if (!sym || fnAssigned.has(sym) || fileAssigned.has(sym)) return false
          const decls = sym.declarations
          if (!decls || decls.length !== 1) return false
          const d = decls[0]
          if (!ts.isVariableDeclaration(d) || !d.initializer || !ts.isIdentifier(d.name)
              || !d.parent || !ts.isVariableDeclarationList(d.parent)
              || !(d.parent.flags & ts.NodeFlags.Const)) return false
          const init = unwrapExpr(d.initializer)
          if (!init || !(ts.isJsxElement(init) || ts.isJsxSelfClosingElement(init) || ts.isJsxFragment(init))) {
            return false
          }
          let hasRealMention = false
          visitValue(init, sub => {
            if (hasRealMention) return false
            if (isContextReadHookCallee(sub)) { hasRealMention = true; return false }
            if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
              if (isJsxTagNameOfAuditedFn(sub)) return
              const s = refSymbol(sub)
              if (s && (fnCtxState.reactCtxFns.has(s) || fnCtxState.hookToCtxs.has(s) || fnCtxState.hookContainers.has(s)
                  || (fnCtxState.ctxAliases.has(s) && !isAllowlistedContextSymbolRead(sub, fnCtxState)))) {
                hasRealMention = true; return false
              }
            }
          }, false)
          return !hasRealMention
        }
        const unallowlistedReads = collectUnallowlistedContextReaderReads(fnNode, fnCtxState).filter(n => {
          if (isJsxTagNameOfAuditedFn(n)) return false
          if (ts.isIdentifier(n) && n.parent && ts.isJsxExpression(n.parent) && n.parent.expression === n
              && isPureJsxHoldingAuditedTagsOnly(refSymbol(n))) {
            return false
          }
          return true
        })
        if (unallowlistedReads.length > 0) return true
        const fnLocalRefs = new Set()
        const fnStateSetters = new Map()
        visitValue(fnNode.body, sub => {
          if (ts.isVariableDeclaration(sub) && sub.initializer && sub.parent
              && ts.isVariableDeclarationList(sub.parent) && (sub.parent.flags & ts.NodeFlags.Const)) {
            const init = unwrapExpr(sub.initializer)
            if (ts.isIdentifier(sub.name) && init && ts.isCallExpression(init) && !init.questionDotToken
                && isReactImport(unwrapExpr(init.expression), symbolAt, 'useRef')) {
              const rs = symbolAt(sub.name)
              if (rs && !fnAssigned.has(rs) && !fileAssigned.has(rs)) fnLocalRefs.add(rs)
            } else if (ts.isArrayBindingPattern(sub.name) && init && ts.isCallExpression(init) && !init.questionDotToken
                && (isReactImport(unwrapExpr(init.expression), symbolAt, 'useState')
                    || isReactImport(unwrapExpr(init.expression), symbolAt, 'useReducer'))) {
              const [el0, el1] = sub.name.elements
              if (el0 && ts.isBindingElement(el0) && el1 && ts.isBindingElement(el1) && ts.isIdentifier(el1.name)) {
                const vs = new Set()
                collectBindingSymbols(el0.name, vs, symbolAt)
                const ss = symbolAt(el1.name)
                if (ss && vs.size > 0) fnStateSetters.set(ss, vs)
              }
            }
          }
        }, false)
        const trackedFieldSyms = new Set()
        const wholeCtxSyms = new Set()
        const inlineFieldExprs = []
        let opaqueConsumer = false
        const bindDestrPatternForField = pat => {
          for (const el of pat.elements) {
            if (el.dotDotDotToken) {
              collectBindingSymbols(el.name, trackedFieldSyms, symbolAt)
              continue
            }
            const propNode = el.propertyName ?? el.name
            const pname = ts.isIdentifier(propNode) ? propNode.text : literalStringValue(propNode)
            if (pname === null || pname === fieldName) {
              collectBindingSymbols(el.name, trackedFieldSyms, symbolAt)
            }
          }
        }
        visitValue(fnNode.body, sub => {
          if (opaqueConsumer) return false
          const read = readContextsForCall(sub, fnCtxState)
          if (read && (read.opaque || read.ctxs.includes(ctxSym))) {
            if (read.opaque) { opaqueConsumer = true; return false }
            let cur = sub
            while (cur.parent) {
              const up = cur.parent
              if (ts.isParenthesizedExpression(up)
                  || ts.isAsExpression(up) || ts.isNonNullExpression(up)
                  || ts.isSatisfiesExpression(up) || ts.isTypeAssertionExpression(up)) {
                cur = up
                continue
              }
              if (ts.isBinaryExpression(up) && up.left === cur
                  && (up.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken
                      || up.operatorToken.kind === ts.SyntaxKind.BarBarToken)
                  && isPureLiteralFallbackExpr(up.right)) {
                cur = up
                continue
              }
              break
            }
            const par = cur.parent
            if (par && ts.isVariableDeclaration(par) && par.initializer === cur
                && par.parent && ts.isVariableDeclarationList(par.parent)
                && Boolean(par.parent.flags & ts.NodeFlags.Const)) {
              if (ts.isObjectBindingPattern(par.name)) {
                bindDestrPatternForField(par.name)
                return
              }
              if (ts.isIdentifier(par.name)) {
                const ws = symbolAt(par.name)
                if (ws && !fnAssigned.has(ws) && !fileAssigned.has(ws)) {
                  wholeCtxSyms.add(ws); return
                }
              }
            }
            if (par && ts.isPropertyAccessExpression(par) && par.expression === cur) {
              if (par.name.text !== fieldName) return
              inlineFieldExprs.push(par); return
            }
            if (par && ts.isElementAccessExpression(par) && par.expression === cur) {
              const k = literalStringValue(par.argumentExpression)
              if (k !== null && k !== fieldName) return
              if (k === fieldName) { inlineFieldExprs.push(par); return }
            }
            opaqueConsumer = true; return false
          }
          if (ts.isJsxElement(sub) || ts.isJsxSelfClosingElement(sub)) {
            const openEl = ts.isJsxElement(sub) ? sub.openingElement : sub
            const consCtx = localConsumerContextSymbol(openEl.tagName, fnCtxState.ctxAliases)
            const isUnknownConsumer = !consCtx
              && ts.isPropertyAccessExpression(openEl.tagName)
              && openEl.tagName.name.text === 'Consumer'
            if (consCtx === ctxSym || isUnknownConsumer) {
              if (isUnknownConsumer) { opaqueConsumer = true; return false }
              const renderExprs = []
              let hasSpreadOrBadAttr = false
              for (const prop of openEl.attributes.properties) {
                if (ts.isJsxSpreadAttribute(prop)) { hasSpreadOrBadAttr = true; break }
                if (ts.isJsxAttribute(prop) && prop.name.text === 'children') {
                  if (prop.initializer && ts.isJsxExpression(prop.initializer) && prop.initializer.expression) {
                    renderExprs.push(prop.initializer.expression)
                  } else {
                    hasSpreadOrBadAttr = true; break
                  }
                }
              }
              if (ts.isJsxElement(sub)) {
                for (const c of sub.children) {
                  if (ts.isJsxExpression(c) && c.expression) renderExprs.push(c.expression)
                }
              }
              if (hasSpreadOrBadAttr || renderExprs.length !== 1) {
                opaqueConsumer = true; return false
              }
              const cb = unwrapExpr(renderExprs[0])
              if (cb && (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && cb.parameters.length >= 1) {
                const p0 = cb.parameters[0]
                if (p0.dotDotDotToken) { opaqueConsumer = true; return false }
                if (ts.isObjectBindingPattern(p0.name)) bindDestrPatternForField(p0.name)
                else if (ts.isIdentifier(p0.name)) {
                  const ws = symbolAt(p0.name)
                  if (ws && !fnAssigned.has(ws) && !fileAssigned.has(ws)) wholeCtxSyms.add(ws)
                  else { opaqueConsumer = true; return false }
                } else { opaqueConsumer = true; return false }
              } else {
                opaqueConsumer = true; return false
              }
            }
          }
        }, false)
        if (opaqueConsumer) return true
        if (trackedFieldSyms.size === 0 && wholeCtxSyms.size === 0 && inlineFieldExprs.length === 0) return false
        // Inspect every read of `wholeCtxSyms` (`const safety = useContext(Ctx)`):
        // allow ONLY `safety.other`, `const { ... } = safety`, or `safety.<fieldName>`
        // (collecting every `safety.<fieldName>` read into `inlineFieldExprs`).
        if (wholeCtxSyms.size > 0) {
          visitValue(fnNode.body, sub => {
            if (opaqueConsumer) return false
            if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub)) return
            const s = refSymbol(sub)
            if (!s || !wholeCtxSyms.has(s)) return
            let cur = sub
            while (cur.parent) {
              const up = cur.parent
              if (ts.isParenthesizedExpression(up)
                  || ts.isAsExpression(up) || ts.isNonNullExpression(up)
                  || ts.isSatisfiesExpression(up) || ts.isTypeAssertionExpression(up)) {
                cur = up
                continue
              }
              if (ts.isBinaryExpression(up) && up.left === cur
                  && (up.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken
                      || up.operatorToken.kind === ts.SyntaxKind.BarBarToken)
                  && isPureLiteralFallbackExpr(up.right)) {
                cur = up
                continue
              }
              break
            }
            const par = cur.parent
            if (!par) { opaqueConsumer = true; return false }
            if (ts.isVariableDeclaration(par) && par.initializer === cur
                && ts.isObjectBindingPattern(par.name)
                && par.parent && ts.isVariableDeclarationList(par.parent)
                && Boolean(par.parent.flags & ts.NodeFlags.Const)) {
              bindDestrPatternForField(par.name)
              return
            }
            if (ts.isPropertyAccessExpression(par) && par.expression === cur) {
              if (par.name.text !== fieldName) {
                if (isOnAssignmentLhs(par)) { opaqueConsumer = true; return false }
                return
              }
              inlineFieldExprs.push(par)
              return
            }
            if (ts.isElementAccessExpression(par) && par.expression === cur) {
              const k = literalStringValue(par.argumentExpression)
              if (k !== null && k !== fieldName) {
                if (isOnAssignmentLhs(par)) { opaqueConsumer = true; return false }
                return
              }
              if (k === fieldName) { inlineFieldExprs.push(par); return }
            }
            opaqueConsumer = true; return false
          }, false)
        }
        if (opaqueConsumer) return true
        // Seed any `const sig = safety.<fieldName>` / `const { ... } = safety.<fieldName>`
        // bindings from `inlineFieldExprs`, plus transitive `const` aliases, local
        // `useRef`s, and local `useState` setter targets.
        for (const ie of inlineFieldExprs) {
          let up = ie
          while (up.parent && (ts.isParenthesizedExpression(up.parent)
              || ts.isAsExpression(up.parent) || ts.isNonNullExpression(up.parent)
              || ts.isSatisfiesExpression(up.parent) || ts.isTypeAssertionExpression(up.parent))) {
            up = up.parent
          }
          if (up.parent && ts.isVariableDeclaration(up.parent) && up.parent.initializer === up
              && up.parent.parent && ts.isVariableDeclarationList(up.parent.parent)
              && Boolean(up.parent.parent.flags & ts.NodeFlags.Const)) {
            const b = new Set()
            collectBindingSymbols(up.parent.name, b, symbolAt)
            for (const s of b) {
              if (!fnAssigned.has(s) && !fileAssigned.has(s)) trackedFieldSyms.add(s)
            }
          }
        }
        const mentionsTracked = expr => {
          let hit = false
          visitValue(expr, sub => {
            if (hit) return false
            if (ts.isIdentifier(sub) && isValueReadIdentifier(sub) && trackedFieldSyms.has(refSymbol(sub))) {
              hit = true; return false
            }
          }, false)
          return hit
        }
        let trChanged = true
        for (let iter = 0; iter < 16 && trChanged; iter++) {
          trChanged = false
          visitValue(fnNode.body, sub => {
            if (ts.isVariableDeclaration(sub) && sub.initializer
                && sub.parent && ts.isVariableDeclarationList(sub.parent)
                && Boolean(sub.parent.flags & ts.NodeFlags.Const) && mentionsTracked(sub.initializer)) {
              const b = new Set()
              collectBindingSymbols(sub.name, b, symbolAt)
              for (const s of b) {
                if (!fnAssigned.has(s) && !fileAssigned.has(s) && !trackedFieldSyms.has(s)) {
                  trackedFieldSyms.add(s); trChanged = true
                }
              }
            } else if (ts.isBinaryExpression(sub) && sub.operatorToken.kind === ts.SyntaxKind.EqualsToken
                && mentionsTracked(sub.right)) {
              const lhs = unwrapExpr(sub.left)
              if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
                  && ts.isIdentifier(unwrapExpr(lhs.expression))) {
                const rs = refSymbol(unwrapExpr(lhs.expression))
                if (rs && fnLocalRefs.has(rs) && !trackedFieldSyms.has(rs)) {
                  trackedFieldSyms.add(rs); trChanged = true
                }
              }
            } else if (ts.isCallExpression(sub) && !sub.questionDotToken && sub.arguments.some(a => mentionsTracked(a))) {
              const c = unwrapExpr(sub.expression)
              const cs = c && ts.isIdentifier(c) ? refSymbol(c) : undefined
              const vs = cs && fnStateSetters.get(cs)
              if (vs) {
                for (const v of vs) {
                  if (!fnAssigned.has(v) && !fileAssigned.has(v) && !trackedFieldSyms.has(v)) {
                    trackedFieldSyms.add(v); trChanged = true
                  }
                }
              }
            }
          }, false)
        }
        function isConsumerStrictReadPos(exprNode, depth = 0) {
          if (depth > 24) return false
          let cur = exprNode
          while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
              || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
              || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
            cur = cur.parent
          }
          if (isOnAssignmentLhs(cur)) return false
          const par = cur.parent
          if (!par) return false
          if ((ts.isPropertyAccessExpression(par) || ts.isElementAccessExpression(par)) && par.expression === cur) {
            return isConsumerStrictReadPos(par, depth + 1)
          }
          if (ts.isElementAccessExpression(par) && par.argumentExpression === cur) return true
          if (ts.isPrefixUnaryExpression(par) && par.operand === cur
              && (par.operator === ts.SyntaxKind.ExclamationToken || par.operator === ts.SyntaxKind.PlusToken
                  || par.operator === ts.SyntaxKind.MinusToken || par.operator === ts.SyntaxKind.TildeToken)) {
            return true
          }
          if ((ts.isTypeOfExpression(par) || ts.isVoidExpression(par)) && par.expression === cur) return true
          if (ts.isBinaryExpression(par)) {
            const op = par.operatorToken.kind
            if (op === ts.SyntaxKind.EqualsToken && par.right === cur) {
              const lhs = unwrapExpr(par.left)
              if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
                  && ts.isIdentifier(unwrapExpr(lhs.expression))) {
                const rs = refSymbol(unwrapExpr(lhs.expression))
                return Boolean(rs && fnLocalRefs.has(rs) && trackedFieldSyms.has(rs))
              }
              return false
            }
            if ([
              ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.EqualsEqualsEqualsToken,
              ts.SyntaxKind.ExclamationEqualsToken, ts.SyntaxKind.ExclamationEqualsEqualsToken,
              ts.SyntaxKind.LessThanToken, ts.SyntaxKind.LessThanEqualsToken,
              ts.SyntaxKind.GreaterThanToken, ts.SyntaxKind.GreaterThanEqualsToken,
              ts.SyntaxKind.InKeyword, ts.SyntaxKind.InstanceOfKeyword,
              ts.SyntaxKind.PlusToken, ts.SyntaxKind.MinusToken,
              ts.SyntaxKind.AsteriskToken, ts.SyntaxKind.SlashToken,
              ts.SyntaxKind.PercentToken, ts.SyntaxKind.AsteriskAsteriskToken,
              ts.SyntaxKind.LessThanLessThanToken, ts.SyntaxKind.GreaterThanGreaterThanToken,
              ts.SyntaxKind.GreaterThanGreaterThanGreaterThanToken,
              ts.SyntaxKind.AmpersandToken, ts.SyntaxKind.BarToken, ts.SyntaxKind.CaretToken,
            ].includes(op)) return true
            if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.BarBarToken
                || op === ts.SyntaxKind.QuestionQuestionToken) {
              return isConsumerStrictReadPos(par, depth + 1)
            }
            return false
          }
          if (ts.isConditionalExpression(par)) {
            if (par.condition === cur) return true
            return isConsumerStrictReadPos(par, depth + 1)
          }
          if (ts.isTemplateSpan(par) && par.expression === cur) {
            const tmpl = par.parent
            return Boolean(tmpl && ts.isTemplateExpression(tmpl)
              && !(tmpl.parent && ts.isTaggedTemplateExpression(tmpl.parent) && tmpl.parent.template === tmpl))
          }
          if ((ts.isIfStatement(par) || ts.isWhileStatement(par) || ts.isDoStatement(par)
              || ts.isSwitchStatement(par) || ts.isCaseClause(par)) && par.expression === cur) {
            return true
          }
          if (ts.isForStatement(par) && par.condition === cur) return true
          if (ts.isArrayLiteralExpression(par) && par.elements.includes(cur)) {
            return isReactHookDepArray(par)
          }
          if (ts.isVariableDeclaration(par) && par.initializer === cur
              && par.parent && ts.isVariableDeclarationList(par.parent)
              && Boolean(par.parent.flags & ts.NodeFlags.Const)
              && (ts.isIdentifier(par.name) || ts.isObjectBindingPattern(par.name))) {
            const bound = new Set()
            collectBindingSymbols(par.name, bound, symbolAt)
            return [...bound].every(b => trackedFieldSyms.has(b))
          }
          if (ts.isCallExpression(par) && !par.questionDotToken && par.arguments.includes(cur)) {
            if (isPureBuiltinReadCall(par)) return true
            const callee = unwrapExpr(par.expression)
            if (callee && isReactImport(callee, symbolAt, 'useRef') && par.arguments.length === 1) {
              let anc = par
              while (anc.parent && (ts.isParenthesizedExpression(anc.parent) || ts.isAsExpression(anc.parent)
                  || ts.isNonNullExpression(anc.parent) || ts.isSatisfiesExpression(anc.parent))) {
                anc = anc.parent
              }
              if (anc.parent && ts.isVariableDeclaration(anc.parent) && anc.parent.initializer === anc
                  && ts.isIdentifier(anc.parent.name)) {
                const rs = symbolAt(anc.parent.name)
                return Boolean(rs && fnLocalRefs.has(rs) && trackedFieldSyms.has(rs))
              }
            }
            const cs = callee && ts.isIdentifier(callee) ? refSymbol(callee) : undefined
            if (cs && fnStateSetters.has(cs)) {
              return [...fnStateSetters.get(cs)].every(v => trackedFieldSyms.has(v))
            }
            const argIdx = par.arguments.indexOf(cur)
            if (cs && argIdx >= 0 && !par.arguments.slice(0, argIdx + 1).some(a => ts.isSpreadElement(a))
                && isNonMutatingFileHelper(cs, argIdx)) {
              if (par.parent && ts.isExpressionStatement(par.parent)) return true
              return isConsumerStrictReadPos(par, depth + 1)
            }
            return false
          }
          if (ts.isJsxExpression(par) && par.expression === cur) {
            const gp = par.parent
            if (gp && (ts.isJsxElement(gp) || ts.isJsxFragment(gp))) return true
            if (gp && ts.isJsxAttribute(gp) && gp.initializer === par) {
              const elem = gp.parent && ts.isJsxAttributes(gp.parent) ? gp.parent.parent : null
              if (elem && (ts.isJsxOpeningElement(elem) || ts.isJsxSelfClosingElement(elem))) {
                const tag = elem.tagName
                if (ts.isIdentifier(tag) && /^[a-z]/.test(tag.text) && gp.name.text !== 'ref') return true
                if (ts.isIdentifier(tag)) {
                  const grandChild = childComponents.get(symbolAt(tag))
                  if (grandChild && compDoesNotMutateProp(grandChild, gp.name.text)) return true
                }
              }
            }
          }
          return false
        }
        for (const ie of inlineFieldExprs) {
          if (!isConsumerStrictReadPos(ie, 0)) return true
        }
        let mutated = false
        visitValue(fnNode.body, sub => {
          if (mutated) return false
          if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub)) return
          const s = refSymbol(sub)
          if (!s || !trackedFieldSyms.has(s)) return
          if (fnLocalRefs.has(s)) {
            let cur = sub
            while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
            const par = cur.parent
            if (!(par && ts.isPropertyAccessExpression(par) && par.expression === cur && par.name.text === 'current')) {
              mutated = true; return false
            }
            let up = par
            while (up.parent && ts.isParenthesizedExpression(up.parent)) up = up.parent
            if (up.parent && ts.isBinaryExpression(up.parent)
                && up.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken
                && up.parent.left === up) {
              return
            }
            if (!isConsumerStrictReadPos(par, 0)) { mutated = true; return false }
            return
          }
          if (!isConsumerStrictReadPos(sub, 0)) { mutated = true; return false }
        }, false)
        return mutated
      }
      for (const fnNode of fnNodesToAudit) {
        const topSym = fnNodeToSym.get(fnNode)
        const hookInfo = topSym ? topContextState.hookToCtxs.get(topSym) : null
        if (hookInfo && hookInfo.directPassThrough && !hookInfo.opaque) continue
        if (fnMutatesContextField(fnNode)) return save(true)
      }
      return save(false)
    }

    function isSafeContextFallback(expr, seen = new Set()) {
      expr = unwrapExpr(expr)
      if (!expr) return false
      if (isPureLiteralFallbackExpr(expr)) return true
      if (ts.isIdentifier(expr)) {
        const s = refSymbol(expr)
        if (!s || seen.has(s) || s === compInfo.reason || reasonTainted.has(s)) return false
        if (allPropBindings.has(s) || s === propsObjectSymbol || s === restPropsSymbol) return false
        if (fileNetworkFns.has(s) || isUntrustedImportSymbol(s)) return false
        const localInit = constants.get(s)
        if (localInit) {
          seen.add(s)
          return isSafeContextFallback(localInit, seen)
        }
        return false
      }
      if (ts.isObjectLiteralExpression(expr)) {
        return expr.properties.every(prop => {
          if (ts.isPropertyAssignment(prop)) return isSafeContextFallback(prop.initializer, seen)
          if (ts.isShorthandPropertyAssignment(prop)) return isSafeContextFallback(prop.name, seen)
          return false
        })
      }
      return false
    }

    function applyContextTaintToBinding(nameNode, taintedFields, allowFieldObj) {
      if (ts.isObjectBindingPattern(nameNode)) {
        for (const el of nameNode.elements) {
          if (el.dotDotDotToken) {
            const bound = new Set()
            collectBindingSymbols(el.name, bound, symbolAt)
            for (const b of bound) reasonTainted.add(b)
            continue
          }
          const propNode = el.propertyName ?? el.name
          const pname = ts.isIdentifier(propNode) ? propNode.text : literalStringValue(propNode)
          // Computed/unresolvable keys (`const { [k]: dk } = useContext(Ctx)`)
          // fail closed when `taintedFields` is non-empty (`[P1-2e]`).
          if (taintedFields === '*' || pname === null || taintedFields.has(pname)) {
            const bound = new Set()
            collectBindingSymbols(el.name, bound, symbolAt)
            for (const b of bound) reasonTainted.add(b)
          }
        }
        return
      }
      if (allowFieldObj && ts.isIdentifier(nameNode) && taintedFields !== '*') {
        const objSym = symbolAt(nameNode)
        if (objSym && isUnmutatedLocalObjSym(objSym)) {
          const prev = reasonTaintedObjFields.get(objSym)
          const merged = new Set(prev ?? [])
          for (const f of taintedFields) merged.add(f)
          reasonTaintedObjFields.set(objSym, merged)
          return
        }
      }
      const bound = new Set()
      collectBindingSymbols(nameNode, bound, symbolAt)
      for (const b of bound) reasonTainted.add(b)
    }

    // Taint bindings read from file-local `useContext(Ctx)` / React 19 `use(Ctx)`
    // (directly, via `?.`, via context aliases `SafetyAlias`, via custom /
    // aliased / object-method / throwing-guard hooks, or via `<Ctx.Consumer>`)
    // whose enclosing provider carries a reason-derived field (`[P1-1]` /
    // `[R9 P1-1]` / `[P1-2]` / `[P1-4]`).
    if (ctx.reasonContextFields && ctx.reasonContextFields.size > 0) {
      visitValue(node.body, n => {
        const read = readContextsForCall(n, localCtxState)
        if (!read) return
        let taintedFields = null
        if (read.opaque) {
          taintedFields = '*'
        } else {
          for (const ctxSym of read.ctxs) {
            if (!ctx.reasonContextFields.has(ctxSym)) continue
            const tf = ctx.reasonContextFields.get(ctxSym)
            if (!read.directPassThrough || tf === '*') {
              taintedFields = '*'
              break
            }
            if (!taintedFields) taintedFields = new Set()
            for (const f of tf) taintedFields.add(f)
          }
        }
        if (!taintedFields) return
        let cur = n
        while (cur.parent) {
          const par = cur.parent
          if (ts.isParenthesizedExpression(par) || ts.isNonNullExpression(par)
              || ts.isAsExpression(par) || ts.isSatisfiesExpression(par)
              || ts.isTypeAssertionExpression(par)) {
            cur = par
            continue
          }
          if (ts.isBinaryExpression(par) && par.left === cur
              && (par.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken
                  || par.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
            if (!isSafeContextFallback(par.right)) taintedFields = '*'
            cur = par
            continue
          }
          break
        }
        const p = cur.parent
        if (p && ts.isVariableDeclaration(p) && p.initializer === cur) {
          const isConstDecl = Boolean(p.parent && ts.isVariableDeclarationList(p.parent)
            && (p.parent.flags & ts.NodeFlags.Const))
          applyContextTaintToBinding(p.name, taintedFields, isConstDecl)
        } else if (taintedFields !== '*' && p && ts.isPropertyAccessExpression(p) && p.expression === cur) {
          if (taintedFields.has(p.name.text)) reasonTaintedNodes.add(p)
        } else if (taintedFields !== '*' && p && ts.isElementAccessExpression(p) && p.expression === cur) {
          const lit = literalStringValue(p.argumentExpression)
          if (lit === null || taintedFields.has(lit)) reasonTaintedNodes.add(p)
        } else {
          reasonTaintedNodes.add(n)
        }
      }, false)

      // Handle `<Ctx.Consumer>{(val) => ...}</Ctx.Consumer>` AND self-closing /
      // attribute-form `<Ctx.Consumer children={(val) => ...} />` render-prop
      // params (`[P1-2d]`, `[P0-1]`).
      for (const item of items) {
        const consCtx = localConsumerContextSymbol(item.tag, localCtxState.ctxAliases)
        const isUnknownConsumer = !consCtx
          && ts.isPropertyAccessExpression(item.tag) && item.tag.name.text === 'Consumer'
        if (!consCtx && !isUnknownConsumer) continue
        if (consCtx && !ctx.reasonContextFields.has(consCtx)) continue
        const tf = isUnknownConsumer ? '*' : ctx.reasonContextFields.get(consCtx)
        const consumerRenderExprs = [...item.childExprs]
        let hasOpaqueConsumerProp = item.spreads.length > 0
        for (const sp of item.spreads) reasonTaintedNodes.add(sp)
        for (const attr of item.allAttrs) {
          if (attr.name !== 'children') continue
          if (attr.expr) consumerRenderExprs.push(attr.expr)
          else hasOpaqueConsumerProp = true
        }
        if (hasOpaqueConsumerProp || consumerRenderExprs.length === 0) {
          opaqueConsumerItems.add(item)
        }
        for (const ch of consumerRenderExprs) {
          const u = unwrapExpr(ch)
          if (u && (ts.isArrowFunction(u) || ts.isFunctionExpression(u)) && u.parameters.length >= 1
              && !u.parameters[0].dotDotDotToken) {
            applyContextTaintToBinding(u.parameters[0].name, tf, false)
          } else {
            reasonTaintedNodes.add(ch)
          }
        }
      }

      // Preserve field-level taint across 2-step destructuring `const { ... } = safety`.
      if (reasonTaintedObjFields.size > 0) {
        visitValue(node.body, d => {
          if (!ts.isVariableDeclaration(d) || !d.initializer || !ts.isObjectBindingPattern(d.name)) return
          const u = unwrapExpr(d.initializer)
          if (!u || !ts.isIdentifier(u)) return
          const objFields = reasonTaintedObjFields.get(refSymbol(u))
          if (!objFields) return
          applyContextTaintToBinding(d.name, objFields, false)
          handledFieldDestrInits.add(d.initializer)
        }, false)
      }
    }

    function nodeReadsReason(root, stopAtJsx = true) {
      let found = false
      visitValue(root, n => {
        if (found) return false
        if (reasonTaintedNodes.has(n)) { found = true; return false }
        if (ts.isCallExpression(n) && predicate(unwrapExpr(n.expression))) return false
        // Plain write `localRef.current = rhs` overwrites the ref without reading its value.
        if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
          const lhs = unwrapExpr(n.left)
          if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current') {
            const base = unwrapExpr(lhs.expression)
            if (base && ts.isIdentifier(base) && allLocalRefSyms.has(refSymbol(base))) {
              if (nodeReadsReason(n.right, stopAtJsx)) found = true
              return false
            }
          }
        }
        if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
          const sym = refSymbol(n)
          if (sym && reasonTainted.has(sym)) { found = true; return false }
          const objFields = sym && reasonTaintedObjFields.get(sym)
          if (objFields) {
            let cur = n
            while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
                || ts.isNonNullExpression(cur.parent) || ts.isAsExpression(cur.parent)
                || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
              cur = cur.parent
            }
            const par = cur.parent
            if (par && ts.isPropertyAccessExpression(par) && par.expression === cur) {
              if (objFields.has(par.name.text)) { found = true; return false }
              return
            }
            if (par && ts.isElementAccessExpression(par) && par.expression === cur) {
              const lit = literalStringValue(par.argumentExpression)
              if (lit === null || objFields.has(lit)) { found = true; return false }
              return
            }
            // Whole-object use (passing `safety`, `{ ...safety }`, `useRef(safety)`) fails closed.
            found = true
            return false
          }
        }
      }, stopAtJsx)
      return found
    }

    for (const item of items) {
      if (ts.isIdentifier(item.tag) && ['input', 'select', 'textarea'].includes(item.tag.text)) {
        const boundToReason = item.allAttrs.some(a =>
          (a.name === 'value' || a.name === 'defaultValue') && a.expr && nodeReadsReason(a.expr, true))
        if (boundToReason) {
          for (const a of item.allAttrs) {
            if (a.name === 'ref' && a.expr) {
              const u = unwrapExpr(a.expr)
              if (u && ts.isIdentifier(u)) {
                const s = refSymbol(u)
                if (s) reasonTainted.add(s)
              }
            }
          }
        }
      }
    }

    propagateTaint(reasonTainted, expr => nodeReadsReason(expr, true), {
      skipInit: expr => handledFieldDestrInits.has(expr)
        || isTimerScheduleCall(expr, refSymbol) || isNetworkResponseExpr(expr),
      skipRight: expr => isTimerScheduleCall(expr, refSymbol) || isNetworkResponseExpr(expr),
      addEscapedTarget: true,
      onEscape: site => {
        if (!escapedReasonNodes.has(site)) {
          escapedReasonNodes.add(site)
          escapedReasons.push(site.getText())
        }
      },
    })

    visitValue(node.body, n => {
      if (isDirectNetworkRef(n)) {
        directSinks.add(n)
        directActiveSinks.add(n)
      } else if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
        const sym = refSymbol(n)
        if (sym && (fileNetworkFns.has(sym) || isUntrustedImportSymbol(sym))) {
          directSinks.add(n)
          directActiveSinks.add(n)
        }
      }
      if (ctx.isRoot && (hasReasonProperty(n) || isReasonPropertyWrite(n) || hasReasonJsonString(n))) {
        directSinks.add(n)
      }
    })

    if (ctx.isRoot) {
      function nodeHasPayload(root) {
        let hasPayload = false
        visitValue(root, sub => {
          if (hasPayload) return false
          if (hasReasonProperty(sub) || isReasonPropertyWrite(sub) || hasReasonJsonString(sub)) {
            hasPayload = true; return false
          }
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
            const s = refSymbol(sub)
            if (s && reasonPayloads.has(s)) { hasPayload = true; return false }
          }
        }, true)
        return hasPayload
      }
      propagateTaint(reasonPayloads, expr => nodeHasPayload(expr), {
        skipInit: expr => isTimerScheduleCall(expr, refSymbol) || isNetworkResponseExpr(expr),
        skipRight: expr => isTimerScheduleCall(expr, refSymbol) || isNetworkResponseExpr(expr),
        addEscapedTarget: true,
      })
    }

    visitValue(node.body, n => {
      if (!ts.isCallExpression(n) || isSafeJsonStringifyCall(n, refSymbol, null)) return
      const callee = unwrapExpr(n.expression)
      if (predicate(callee) || isAnyReactHook(callee, symbolAt) || isHoldToSignCeremonyHook(callee, symbolAt)) return
      const isDomListenerCall = Boolean(callee && ts.isPropertyAccessExpression(callee)
        && (callee.name.text === 'addEventListener' || callee.name.text === 'removeEventListener')
        && ts.isIdentifier(unwrapExpr(callee.expression))
        && (unwrapExpr(callee.expression).text === 'window' || unwrapExpr(callee.expression).text === 'document')
        && !isDeclaredInSource(refSymbol(unwrapExpr(callee.expression)), source))
      const calleeReadsProp = Boolean(callee && nodeReadsProp(callee, true))
      const argReadsProp = !isDomListenerCall && n.arguments.some(arg => nodeReadsProp(arg, true))
      const isPropInvolvedCall = calleeReadsProp || argReadsProp
      if (argReadsProp && callee && nodeReadsReason(callee, true)) {
        directSinks.add(n)
        directActiveSinks.add(n)
      }
      for (const arg of n.arguments) {
        let carriesPayload = false
        if (ctx.isRoot) {
          visitValue(arg, sub => {
            if (hasReasonProperty(sub) || hasReasonJsonString(sub)) carriesPayload = true
            if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
              const s = refSymbol(sub)
              if (s && reasonPayloads.has(s)) carriesPayload = true
            }
          }, true)
        }
        if (carriesPayload || (isPropInvolvedCall && nodeReadsReason(arg, true))) {
          directSinks.add(n)
          directActiveSinks.add(n)
        }
      }
    })

    const committingSymbols = new Set()
    // Taint committing prop/imported callees (e.g. `act` in `PassAct` once
    // `act(url, { reason }, ...)` is identified as a commit sink), so any
    // second call to `act(...)` with FormData / `selectRef.current.value` /
    // computed keys is also caught as committing.
    for (const sink of directActiveSinks) {
      if (ts.isCallExpression(sink)) {
        const calleeSym = receiverRootSymbol(sink.expression, refSymbol)
        if (calleeSym && (propParamSyms.has(calleeSym) || isUntrustedImportSymbol(calleeSym))) {
          committingSymbols.add(calleeSym)
        }
      }
    }
    if (!ctx.isRoot) {
      for (const [sym, propName] of allPropBindings) {
        if (ctx.committingPropNames.has(propName) || ctx.hasCommittingSpread) {
          committingSymbols.add(sym)
        }
      }
      if (propsObjectSymbol && (ctx.committingPropNames.size > 0 || ctx.hasCommittingSpread)) {
        committingSymbols.add(propsObjectSymbol)
      }
      if (restPropsSymbol) {
        const destructuredNames = new Set(allPropBindings.values())
        const restHasCommit = ctx.hasCommittingSpread
          || [...ctx.committingPropNames].some(p => !destructuredNames.has(p))
        if (restHasCommit) committingSymbols.add(restPropsSymbol)
      }
    }

    const safeMapParamProps = new Map()
    const safeMapDestructuredSyms = new Set()
    const ceremonyObjSyms = new Map()
    const ceremonyDestrSpreadSyms = new Map()
    const ceremonyDestrSafeReadSyms = new Set()
    const verifiedCeremonyCalls = new Map()
    const invalidCeremonyCalls = []

    function isSafeMapPropAccess(n) {
      if (!ts.isPropertyAccessExpression(n)) return false
      const base = unwrapExpr(n.expression)
      if (!base || !ts.isIdentifier(base)) return false
      const sym = refSymbol(base)
      const safeProps = sym && safeMapParamProps.get(sym)
      return Boolean(safeProps && safeProps.has(n.name.text))
    }

    function isSafeCeremonyReadAccess(n) {
      if (!ts.isPropertyAccessExpression(n)) return false
      if (isOnAssignmentLhs(n)) return false
      const base = unwrapExpr(n.expression)
      if (!base || !ts.isIdentifier(base)) return false
      const sym = refSymbol(base)
      if (!sym || !ceremonyObjSyms.has(sym)) return false
      return SAFE_CEREMONY_READ_PROPS.has(n.name.text)
    }

    function nodeCanCommit(root, stopAtJsx = true) {
      let found = false
      visitValue(root, n => {
        if (found) return false
        if (isSafeMapPropAccess(n) || isSafeCeremonyReadAccess(n)) return false
        if (directSinks.has(n)) { found = true; return false }
        if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
          const sym = refSymbol(n)
          if (sym && committingSymbols.has(sym)
              && !safeMapDestructuredSyms.has(sym)
              && !ceremonyDestrSafeReadSyms.has(sym)) {
            found = true; return false
          }
        }
      }, stopAtJsx)
      return found
    }

    function nodeHasActiveCommitRef(root, stopAtJsx = true) {
      let found = false
      visitValue(root, n => {
        if (found) return false
        if (directActiveSinks.has(n)) { found = true; return false }
        if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
          const sym = refSymbol(n)
          if (sym && committingSymbols.has(sym)) { found = true; return false }
        }
      }, stopAtJsx)
      return found
    }

    function unwrapUseMemoArrayLiteral(expr) {
      expr = unwrapExpr(expr)
      if (!expr) return null
      if (ts.isArrayLiteralExpression(expr)) return expr
      if (ts.isCallExpression(expr) && !expr.questionDotToken && expr.arguments.length >= 1
          && !ts.isSpreadElement(expr.arguments[0])
          && isReactImport(unwrapExpr(expr.expression), symbolAt, 'useMemo')) {
        const factory = unwrapExpr(expr.arguments[0])
        if (factory && (ts.isArrowFunction(factory) || ts.isFunctionExpression(factory)) && factory.body) {
          if (!ts.isBlock(factory.body)) {
            const ret = unwrapExpr(factory.body)
            return ret && ts.isArrayLiteralExpression(ret) ? ret : null
          }
          if (factory.body.statements.length === 1 && ts.isReturnStatement(factory.body.statements[0])
              && factory.body.statements[0].expression) {
            const ret = unwrapExpr(factory.body.statements[0].expression)
            return ret && ts.isArrayLiteralExpression(ret) ? ret : null
          }
        }
      }
      return null
    }

    // Track symbols whose properties/elements are mutated anywhere in the
    // component (via member assignment or non-read method calls) so
    // `isProvableArrayExpr` only certifies genuine unmutated JS Arrays
    // (including `useMemo(() => [...], [deps])`).
    const provableArraySyms = new Set()
    const memberWrittenSyms = new Set()
    visitValue(node.body, n => {
      if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)) {
        collectWriteTargets(n.left, memberWrittenSyms, refSymbol, true)
      }
    }, false)
    for (const stmt of bodyStatements) {
      if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer || names.get(decl.name.text) !== 1) continue
        const arrSym = symbolAt(decl.name)
        if (!arrSym || assigned.has(arrSym) || fileAssigned.has(arrSym) || memberWrittenSyms.has(arrSym)) continue
        if (unwrapUseMemoArrayLiteral(decl.initializer)) provableArraySyms.add(arrSym)
      }
    }

    // Detect and validate every `useHoldToSignCeremony({...})` hook call
    // imported strictly from `./holdToSign`. Requires a plain top-level `const`
    // binding (identifier or non-defaulted, non-rest object destructuring), an
    // object literal options argument with NO spreads/getters/duplicates, and
    // explicit `ready` and `onCommit` properties. Any other use (including
    // aliasing `useHoldToSignCeremony`) fails closed.
    {
      const verifiedCalleeIds = new Set()
      visitValue(node.body, call => {
        if (!ts.isCallExpression(call)) return
        const callee = unwrapExpr(call.expression)
        if (!isHoldToSignCeremonyHook(callee, symbolAt)) return
        const failCall = () => { invalidCeremonyCalls.push(call) }
        if (call.questionDotToken || call.arguments.length !== 1 || ts.isSpreadElement(call.arguments[0])) {
          failCall(); return
        }
        const optsObj = unwrapExpr(call.arguments[0])
        if (!optsObj || !ts.isObjectLiteralExpression(optsObj)) {
          failCall(); return
        }
        const seenKeys = new Set()
        let readyExpr = null
        let onCommitExpr = null
        const allOptExprs = []
        const nonCommitOptEntries = []
        let optsValid = true
        for (const prop of optsObj.properties) {
          if (ts.isSpreadAssignment(prop) || ts.isGetAccessorDeclaration(prop) || ts.isSetAccessorDeclaration(prop)) {
            optsValid = false; break
          }
          if (ts.isShorthandPropertyAssignment(prop)) {
            const k = prop.name.text
            if (seenKeys.has(k)) { optsValid = false; break }
            seenKeys.add(k)
            allOptExprs.push(prop.name)
            if (k === 'ready') readyExpr = prop.name
            if (k === 'onCommit') onCommitExpr = prop.name
            else nonCommitOptEntries.push({ key: k, expr: prop.name })
          } else if (ts.isPropertyAssignment(prop)) {
            if (!ts.isIdentifier(prop.name)) { optsValid = false; break }
            const k = prop.name.text
            if (seenKeys.has(k)) { optsValid = false; break }
            seenKeys.add(k)
            allOptExprs.push(prop.initializer)
            if (k === 'ready') readyExpr = prop.initializer
            if (k === 'onCommit') onCommitExpr = prop.initializer
            else nonCommitOptEntries.push({ key: k, expr: prop.initializer })
          } else if (ts.isMethodDeclaration(prop) && ts.isIdentifier(prop.name) && prop.name.text === 'onCommit' && prop.body) {
            if (seenKeys.has('onCommit')) { optsValid = false; break }
            seenKeys.add('onCommit')
            onCommitExpr = prop
          } else {
            optsValid = false; break
          }
        }
        if (!optsValid || !readyExpr || !onCommitExpr) {
          failCall(); return
        }
        let anc = call
        while (anc.parent && (ts.isParenthesizedExpression(anc.parent) || ts.isAsExpression(anc.parent)
            || ts.isNonNullExpression(anc.parent) || ts.isSatisfiesExpression(anc.parent)
            || ts.isTypeAssertionExpression(anc.parent))) {
          anc = anc.parent
        }
        const decl = anc.parent
        if (!decl || !ts.isVariableDeclaration(decl) || decl.initializer !== anc || !topLevelDeclSet.has(decl)) {
          failCall(); return
        }
        const record = { callNode: call, readyExpr, onCommitExpr, allOptExprs, nonCommitOptEntries }
        if (ts.isIdentifier(decl.name)) {
          const sym = symbolAt(decl.name)
          if (!sym || names.get(decl.name.text) !== 1 || assigned.has(sym) || fileAssigned.has(sym) || memberWrittenSyms.has(sym)) {
            failCall(); return
          }
          ceremonyObjSyms.set(sym, record)
          verifiedCeremonyCalls.set(call, record)
          verifiedCalleeIds.add(callee)
        } else if (ts.isObjectBindingPattern(decl.name)) {
          const pendingSpreads = []
          const pendingReads = []
          let destrOk = true
          for (const el of decl.name.elements) {
            if (el.dotDotDotToken || el.initializer) { destrOk = false; break }
            const propNode = el.propertyName ?? el.name
            if (!ts.isIdentifier(propNode) || !ts.isIdentifier(el.name)) { destrOk = false; break }
            const sym = symbolAt(el.name)
            if (!sym || names.get(el.name.text) !== 1 || assigned.has(sym) || fileAssigned.has(sym) || memberWrittenSyms.has(sym)) {
              destrOk = false; break
            }
            const propName = propNode.text
            if (SAFE_CEREMONY_READ_PROPS.has(propName)) {
              pendingReads.push(sym)
            } else if (CEREMONY_SPREAD_TAGS.has(propName)) {
              pendingSpreads.push([sym, propName])
            }
          }
          if (!destrOk) { failCall(); return }
          for (const sym of pendingReads) ceremonyDestrSafeReadSyms.add(sym)
          for (const [sym, propName] of pendingSpreads) ceremonyDestrSpreadSyms.set(sym, { record, propName })
          verifiedCeremonyCalls.set(call, record)
          verifiedCalleeIds.add(callee)
        } else {
          failCall()
        }
      }, false)

      // Refuse any non-call / aliased reference to `useHoldToSignCeremony`.
      visitValue(node.body, id => {
        if (ts.isIdentifier(id) && isValueReadIdentifier(id)
            && isHoldToSignCeremonyHook(id, symbolAt) && !verifiedCalleeIds.has(id)) {
          invalidCeremonyCalls.push(id)
        }
      }, false)
    }

    function isProvableArrayExpr(expr) {
      expr = unwrapExpr(expr)
      if (!expr) return false
      if (ts.isArrayLiteralExpression(expr)) return true
      if (ts.isIdentifier(expr)) {
        const sym = refSymbol(expr)
        return Boolean(sym && provableArraySyms.has(sym))
      }
      return false
    }

    function isSafeJsxMapCall(expr) {
      expr = unwrapExpr(expr)
      if (!expr || !ts.isCallExpression(expr) || expr.questionDotToken) return false
      if (expr.arguments.length !== 1 || ts.isSpreadElement(expr.arguments[0])) return false
      const callee = unwrapExpr(expr.expression)
      if (!callee || !ts.isPropertyAccessExpression(callee)) return false
      if (callee.name.text !== 'map' && callee.name.text !== 'flatMap') return false
      if (!isProvableArrayExpr(callee.expression)) return false
      const cb = unwrapExpr(expr.arguments[0])
      if (!cb || !(ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) || !cb.body) return false
      if (cb.parameters.length > 2 || cb.parameters.some(p => Boolean(p.dotDotDotToken))) return false
      for (const p of cb.parameters) {
        if (nodeCanCommit(p, false)) return false
        let hasParamExec = false
        visitValue(p, sub => {
          if (hasParamExec) return false
          if ((ts.isParameter(sub) || ts.isBindingElement(sub)) && sub.initializer) {
            visitValue(sub.initializer, inner => {
              if (hasParamExec) return false
              if (ts.isCallExpression(inner) || ts.isNewExpression(inner)
                  || ts.isTaggedTemplateExpression(inner)) {
                hasParamExec = true; return false
              }
            }, false)
          }
        }, false)
        if (hasParamExec) return false
      }
      let returnsOnlyJsx = true
      if (ts.isBlock(cb.body)) {
        function checkReturns(n) {
          if (!n || !returnsOnlyJsx || isTypeOnlyNode(n)) return
          if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return
          if (ts.isReturnStatement(n)) {
            if (n.expression && nodeCanCommit(n.expression, true)) returnsOnlyJsx = false
            return
          }
          ts.forEachChild(n, checkReturns)
        }
        for (const s of cb.body.statements) checkReturns(s)
      } else if (nodeCanCommit(cb.body, true)) {
        returnsOnlyJsx = false
      }
      return returnsOnlyJsx
    }

    function isPlainReasonPayloadOnlyExpr(expr) {
      const init = unwrapExpr(expr)
      if (!init) return false
      if (ts.isConditionalExpression(init)) {
        return !nodeCanCommit(init.condition, true)
          && isPlainReasonPayloadOnlyExpr(init.whenTrue)
          && isPlainReasonPayloadOnlyExpr(init.whenFalse)
      }
      return Boolean(ctx.isRoot && hasReasonProperty(init)
        && !init.properties.some(p => {
          if (ts.isPropertyAssignment(p)) return nodeCanCommit(p.initializer, true)
          if (ts.isSpreadAssignment(p)) return nodeCanCommit(p.expression, true)
          if (ts.isShorthandPropertyAssignment(p)) {
            const s = refSymbol(p.name)
            return Boolean(s && committingSymbols.has(s))
          }
          return nodeCanCommit(p, true)
        }))
    }

    const escapedCommits = []
    const escapedCommitNodes = new Set()
    propagateTaint(committingSymbols, expr => nodeCanCommit(expr, true), {
      skipInit: expr => isPlainReasonPayloadOnlyExpr(expr)
        || isTimerScheduleCall(expr, refSymbol)
        || isNetworkResponseExpr(expr)
        || isSafeJsxMapCall(expr),
      skipRight: expr => isTimerScheduleCall(expr, refSymbol)
        || isNetworkResponseExpr(expr)
        || isSafeJsxMapCall(expr),
      onEscape: site => {
        if (!escapedCommitNodes.has(site)) {
          escapedCommitNodes.add(site)
          escapedCommits.push(site.getText())
        }
      },
    })

    // For immutable, unmutated `const actions = [{ key: '...', label: '...',
    // onStart: start }]` arrays whose ONLY reads are `.map`/`.flatMap`/`.length`,
    // record provably getter-free, non-committing data properties on the `.map`
    // element parameter so `key={a.key}` and `{a.label}` do not false-red while
    // `a.onStart`, getters, and `toString` objects still fail closed.
    function isSafePlainDataExpr(e) {
      e = unwrapExpr(e)
      if (!e) return false
      if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)
          || ts.isNumericLiteral(e)
          || e.kind === ts.SyntaxKind.TrueKeyword
          || e.kind === ts.SyntaxKind.FalseKeyword
          || e.kind === ts.SyntaxKind.NullKeyword) return true
      if (ts.isTemplateExpression(e)) {
        return e.templateSpans.every(sp => isSafePlainDataExpr(sp.expression))
      }
      if (ts.isConditionalExpression(e)) {
        return !nodeCanCommit(e.condition, false)
          && isSafePlainDataExpr(e.whenTrue)
          && isSafePlainDataExpr(e.whenFalse)
      }
      if (ts.isPrefixUnaryExpression(e) && e.operator === ts.SyntaxKind.ExclamationToken) {
        return !nodeCanCommit(e.operand, false) && isSafePlainDataExpr(e.operand)
      }
      if (ts.isIdentifier(e)) {
        const s = refSymbol(e)
        return Boolean(s && !committingSymbols.has(s) && !assigned.has(s) && !fileAssigned.has(s)
          && !fileNetworkFns.has(s) && !isUntrustedImportSymbol(s))
      }
      if (ts.isPropertyAccessExpression(e)) {
        return !nodeCanCommit(e, false) && isSafePlainDataExpr(e.expression)
      }
      if (ts.isBinaryExpression(e) && [
        ts.SyntaxKind.PlusToken, ts.SyntaxKind.BarBarToken,
        ts.SyntaxKind.AmpersandAmpersandToken, ts.SyntaxKind.QuestionQuestionToken,
      ].includes(e.operatorToken.kind)) {
        return isSafePlainDataExpr(e.left) && isSafePlainDataExpr(e.right)
      }
      return false
    }

    function computeArrayLiteralSafeProps(arrLit) {
      if (!arrLit || !ts.isArrayLiteralExpression(arrLit) || arrLit.elements.length === 0) return null
      if (!arrLit.elements.every(el => ts.isObjectLiteralExpression(unwrapExpr(el)))) return null
      let intersected = null
      for (const el of arrLit.elements) {
        const obj = unwrapExpr(el)
        const objSafe = new Set()
        const objUnsafe = new Set()
        let validObj = true
        for (const prop of obj.properties) {
          if (ts.isSpreadAssignment(prop)) { validObj = false; break }
          if (ts.isPropertyAssignment(prop)) {
            const pname = ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name)
            if (pname === null) { validObj = false; break }
            if (!nodeCanCommit(prop.initializer, false) && isSafePlainDataExpr(prop.initializer)) {
              objSafe.add(pname)
            } else {
              objUnsafe.add(pname)
            }
          } else if (ts.isShorthandPropertyAssignment(prop)) {
            const pname = prop.name.text
            if (!nodeCanCommit(prop.name, false) && isSafePlainDataExpr(prop.name)) {
              objSafe.add(pname)
            } else {
              objUnsafe.add(pname)
            }
          } else {
            const pname = prop.name && (ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name))
            if (pname === null || pname === undefined) { validObj = false; break }
            objUnsafe.add(pname)
          }
        }
        if (!validObj) { intersected = new Set(); break }
        for (const u of objUnsafe) objSafe.delete(u)
        if (intersected === null) {
          intersected = objSafe
        } else {
          for (const k of [...intersected]) {
            if (!objSafe.has(k)) intersected.delete(k)
          }
        }
      }
      return intersected && intersected.size > 0 ? intersected : null
    }

    const immutableArraySafeProps = new Map()
    for (const stmt of bodyStatements) {
      if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name) || !decl.initializer || names.get(decl.name.text) !== 1) continue
        const arrSym = symbolAt(decl.name)
        if (!arrSym || assigned.has(arrSym) || fileAssigned.has(arrSym)) continue
        const arrLit = unwrapUseMemoArrayLiteral(decl.initializer)
        if (!arrLit) continue
        let onlySafeArrayReads = true
        visitValue(node.body, n => {
          if (!onlySafeArrayReads) return false
          if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === arrSym) {
            const p = n.parent
            if (p && ts.isPropertyAccessExpression(p) && p.expression === n) {
              if (p.name.text === 'length' && !isOnAssignmentLhs(p)) return
              if ((p.name.text === 'map' || p.name.text === 'flatMap')
                  && p.parent && ts.isCallExpression(p.parent) && p.parent.expression === p) return
            }
            onlySafeArrayReads = false
            return false
          }
        }, false)
        if (!onlySafeArrayReads) continue
        const safe = computeArrayLiteralSafeProps(arrLit)
        if (safe) immutableArraySafeProps.set(arrSym, safe)
      }
    }
    visitValue(node.body, n => {
      if (!ts.isCallExpression(n) || n.questionDotToken || n.arguments.length !== 1) return
      const callee = unwrapExpr(n.expression)
      if (!callee || !ts.isPropertyAccessExpression(callee)) return
      if (callee.name.text !== 'map' && callee.name.text !== 'flatMap') return
      const recv = unwrapExpr(callee.expression)
      if (!recv) return
      const safeProps = ts.isIdentifier(recv)
        ? immutableArraySafeProps.get(refSymbol(recv))
        : (ts.isArrayLiteralExpression(recv) ? computeArrayLiteralSafeProps(recv) : null)
      if (!safeProps) return
      const cb = unwrapExpr(n.arguments[0])
      if (!cb || !(ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) || cb.parameters.length < 1) return
      const p0 = cb.parameters[0].name
      if (ts.isIdentifier(p0)) {
        const psym = symbolAt(p0)
        if (psym && !assigned.has(psym) && !fileAssigned.has(psym)) {
          safeMapParamProps.set(psym, safeProps)
        }
      } else if (ts.isObjectBindingPattern(p0)
          && !p0.elements.some(el => Boolean(el.dotDotDotToken))) {
        for (const el of p0.elements) {
          if (el.initializer || !ts.isIdentifier(el.name)) continue
          const propNode = el.propertyName ?? el.name
          const pname = ts.isIdentifier(propNode) ? propNode.text : literalStringValue(propNode)
          if (pname && safeProps.has(pname)) {
            const sym = symbolAt(el.name)
            if (sym && !assigned.has(sym) && !fileAssigned.has(sym)) {
              safeMapDestructuredSyms.add(sym)
            }
          }
        }
      }
    }, false)

    const results = []
    const prefix = ctx.prefix ? `${ctx.prefix} -> ` : ''

    // 1b. Side-Kick R2 [P1-1]: Verify dependency arrays on EVERY committing or
    //     reason-capturing `useCallback(fn, deps)` and `useMemo(fn, deps)`, AND
    //     require unconditional top-level render-body `.current = ...`
    //     synchronization for every `useRef` holding a committing callback or
    //     `reason` (`FN1a–d`, `FN4`, `FN5`).
    visitValue(node.body, n => {
      if (!ts.isCallExpression(n) || n.arguments.length < 1) return
      const callee = unwrapExpr(n.expression)
      const isCb = isReactImport(callee, symbolAt, 'useCallback')
      const isMemo = isReactImport(callee, symbolAt, 'useMemo')
      if (!isCb && !isMemo) return
      const hookLabel = isCb ? 'useCallback' : 'useMemo'
      if (n.arguments.some(a => ts.isSpreadElement(a))) {
        if (nodeCanCommit(n, true) || nodeReadsReason(n, true)) {
          results.push({
            label: `${prefix}stale ${hookLabel} unreadable deps`,
            staticGates: [['atom', `<stale ${hookLabel} deps>`, null]],
            twoStep: null,
          })
        }
        return
      }
      if (n.arguments.length < 2) return
      const fn = unwrapExpr(n.arguments[0])
      if (!fn) return
      const isInlineFn = (ts.isArrowFunction(fn) || ts.isFunctionExpression(fn)) && Boolean(fn.body)
      if (!nodeCanCommit(fn, true) && !nodeReadsReason(fn, true)) return
      const depsExpr = unwrapExpr(n.arguments[1])
      if (!depsExpr || !ts.isArrayLiteralExpression(depsExpr)
          || depsExpr.elements.some(el => ts.isSpreadElement(el))) {
        results.push({
          label: `${prefix}stale ${hookLabel} unreadable deps`,
          staticGates: [['atom', `<stale ${hookLabel} deps>`, null]],
          twoStep: null,
        })
        return
      }
      const listedSyms = new Set()
      const listedMemberTexts = new Set()
      for (const el of depsExpr.elements) {
        const u = unwrapExpr(el)
        if (!u) continue
        if (ts.isIdentifier(u)) {
          const s = refSymbol(u)
          if (s) listedSyms.add(s)
        } else if (ts.isPropertyAccessExpression(u)) {
          listedMemberTexts.add(u.getText())
        }
      }
      const missing = new Set()
      const scanRoot = isInlineFn ? fn.body : fn
      visitValue(scanRoot, cur => {
        if (!ts.isIdentifier(cur) || !isValueReadIdentifier(cur)) return
        const s = refSymbol(cur)
        if (!s || predicate(cur)) return
        if (!isDeclaredInside(s, node) || (isInlineFn && isDeclaredInside(s, fn))) return
        if (allLocalRefSyms.has(s) || stateSetterToValue.has(s)) return
        const isDynamicRelevant = s === compInfo.reason
          || reasonTainted.has(s)
          || reasonTaintedObjFields.has(s)
          || committingSymbols.has(s)
          || allPropBindings.has(s)
          || s === propsObjectSymbol
          || s === restPropsSymbol
        if (!isDynamicRelevant) return
        if (listedSyms.has(s)) return
        // Allow `[r.reference]` or chained `[a.concerns.report_id]` in deps
        // for non-committing, non-reason data props (`[P2-2]`).
        if (!committingSymbols.has(s) && !reasonTainted.has(s) && s !== compInfo.reason) {
          let chain = cur
          let matchedMember = false
          while (chain.parent && ts.isPropertyAccessExpression(chain.parent)
              && chain.parent.expression === chain) {
            chain = chain.parent
            if (listedMemberTexts.has(chain.getText())) { matchedMember = true; break }
          }
          if (matchedMember) return
        }
        missing.add(s.getName())
      }, false)
      if (missing.size > 0) {
        results.push({
          label: `${prefix}stale ${hookLabel} missing dep(s) [${[...missing].sort().join(', ')}]`,
          staticGates: [['atom', `<stale ${hookLabel} deps>`, null]],
          twoStep: null,
        })
      }
    }, false)

    function isStrictEqualityOnlyRef(refSym) {
      // Pure draft-change detection refs (`lastDraft`, `holdDraftKeyRef`,
      // `confirmDraftKeyRef`, `startedDraftKeyRef`) hold `draftKey` only to
      // compare `ref.current !== draftKey` (or via a single-assignment const
      // local `const armedDraft = ref.current`) and never escape into payloads,
      // calls, or truthy/falsy gates (`!readyRef.current`).
      function isEqualityRead(expr, depth) {
        let cur = expr
        while (cur.parent && ts.isParenthesizedExpression(cur.parent)) cur = cur.parent
        const p = cur.parent
        if (!p) return false
        if (ts.isBinaryExpression(p) && (p.operatorToken.kind === ts.SyntaxKind.EqualsEqualsEqualsToken
            || p.operatorToken.kind === ts.SyntaxKind.ExclamationEqualsEqualsToken)) {
          const other = unwrapExpr(p.left === cur ? p.right : p.left)
          if (other && (other.kind === ts.SyntaxKind.TrueKeyword || other.kind === ts.SyntaxKind.FalseKeyword)) {
            return false
          }
          return true
        }
        if (depth === 0 && ts.isVariableDeclaration(p) && p.initializer === cur && ts.isIdentifier(p.name)
            && p.parent && ts.isVariableDeclarationList(p.parent) && (p.parent.flags & ts.NodeFlags.Const)) {
          const aliasSym = symbolAt(p.name)
          if (!aliasSym || assigned.has(aliasSym) || fileAssigned.has(aliasSym)) return false
          let ok = true
          visitValue(node.body, sub => {
            if (!ok) return false
            if (ts.isIdentifier(sub) && isValueReadIdentifier(sub) && refSymbol(sub) === aliasSym) {
              if (!isEqualityRead(sub, 1)) { ok = false; return false }
            }
          }, false)
          return ok
        }
        return false
      }
      let allEq = true
      visitValue(node.body, cur => {
        if (!allEq) return false
        if (ts.isIdentifier(cur) && isValueReadIdentifier(cur) && refSymbol(cur) === refSym) {
          const p = cur.parent
          if (!(p && ts.isPropertyAccessExpression(p) && p.expression === cur && p.name.text === 'current')) {
            allEq = false; return false
          }
          // Writes (`ref.current = ...`) are allowed; every READ must be strict `===`/`!==`.
          if (p.parent && ts.isBinaryExpression(p.parent)
              && p.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken
              && p.parent.left === p) {
            return
          }
          if (!isEqualityRead(p, 0)) { allEq = false; return false }
        }
      }, false)
      return allEq
    }

    // Recognize synchronous `useLayoutEffect(() => { ref.current = sym }, [sym])`
    // (or omitted deps) whose body contains ONLY unconditional bare-Identifier
    // `.current = sym` assignments for stable local `useRef`s (`[P2-3]`, `[P1-1]`).
    function extractPureRefSyncLayoutEffect(callNode) {
      if (!callNode || !ts.isCallExpression(callNode) || callNode.questionDotToken
          || callNode.arguments.length < 1 || callNode.arguments.length > 2) return null
      if (!isReactImport(unwrapExpr(callNode.expression), symbolAt, 'useLayoutEffect')) return null
      if (ts.isSpreadElement(callNode.arguments[0])) return null
      const cb = unwrapExpr(callNode.arguments[0])
      if (!cb || !(ts.isArrowFunction(cb) || ts.isFunctionExpression(cb))
          || cb.parameters.length !== 0 || !cb.body) return null
      if (cb.asteriskToken) return null
      if (cb.modifiers?.some(m => m.kind === ts.SyntaxKind.AsyncKeyword)) return null
      let listedDeps = null
      if (callNode.arguments.length === 2) {
        if (ts.isSpreadElement(callNode.arguments[1])) return null
        const depsExpr = unwrapExpr(callNode.arguments[1])
        if (!depsExpr || !ts.isArrayLiteralExpression(depsExpr)
            || depsExpr.elements.some(el => ts.isSpreadElement(el))) return null
        listedDeps = new Set()
        for (const el of depsExpr.elements) {
          const u = unwrapExpr(el)
          if (!u || !ts.isIdentifier(u)) return null
          const s = refSymbol(u)
          if (!s) return null
          listedDeps.add(s)
        }
      }
      // Require an explicit block body (`() => { ref.current = sym }`): a
      // concise expression body `() => (ref.current = sym)` returns `sym` as a
      // React cleanup destructor that fires on re-render/unmount (`[R9 P0-1]`).
      if (!ts.isBlock(cb.body) || cb.body.statements.length === 0) return null
      const exprs = []
      for (const s of cb.body.statements) {
        if (!ts.isExpressionStatement(s)) return null
        exprs.push(unwrapExpr(s.expression))
      }
      const syncPairs = []
      for (const expr of exprs) {
        if (!expr || !ts.isBinaryExpression(expr) || expr.operatorToken.kind !== ts.SyntaxKind.EqualsToken) {
          return null
        }
        const lhs = unwrapExpr(expr.left)
        const rhs = unwrapExpr(expr.right)
        if (!(lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
            && ts.isIdentifier(unwrapExpr(lhs.expression)))) return null
        const refSym = refSymbol(unwrapExpr(lhs.expression))
        if (!refSym || !allLocalRefSyms.has(refSym)) return null
        if (!rhs || !ts.isIdentifier(rhs)) return null
        const rhsSym = refSymbol(rhs)
        if (!rhsSym || rhsSym === refSym) return null
        if (listedDeps !== null && !listedDeps.has(rhsSym)) return null
        syncPairs.push({ refSym, expr, rhsSym })
      }
      return syncPairs
    }
    function stmtMayExit(stmt) {
      let exits = false
      function scan(n) {
        if (!n || exits || isTypeOnlyNode(n)) return
        if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)
            || ts.isClassDeclaration(n) || ts.isClassExpression(n)) return
        if (ts.isReturnStatement(n) || ts.isThrowStatement(n)) { exits = true; return }
        ts.forEachChild(n, scan)
      }
      scan(stmt)
      return exits
    }
    function exprMentionsAnySym(root, pred) {
      let hit = false
      visitValue(root, sub => {
        if (hit) return false
        if (ts.isIdentifier(sub) && isValueReadIdentifier(sub) && pred(refSymbol(sub))) {
          hit = true; return false
        }
      }, false)
      return hit
    }

    for (const badRef of unreadableUseRefNodes) {
      // Permit direct non-optional calls to benign same-file non-reason `useRef`
      // hooks (like `usePrevious(sending)`, `[P1-3d]`) whose arguments neither
      // commit nor read reason and whose body never mutates params or returns a ref.
      const par = badRef.parent
      const badSym = ts.isIdentifier(badRef) ? refSymbol(badRef) : undefined
      if (badSym && par && ts.isCallExpression(par) && !par.questionDotToken && par.expression === badRef
          && !par.arguments.some(a => ts.isSpreadElement(a) || nodeCanCommit(a, true) || nodeReadsReason(a, true))
          && isBenignNonReasonRefHookFn(badSym)) {
        continue
      }
      results.push({
        label: `${prefix}unreadable useRef usage '${badRef.getText().slice(0, 40)}'`,
        staticGates: [['atom', '<unreadable useRef usage>', null]],
        twoStep: null,
      })
    }
    if (ctx.reasonContextFields && ctx.reasonContextFields.size > 0) {
      for (const badCtx of collectUnallowlistedContextReaderReads(node, localCtxState)) {
        results.push({
          label: `${prefix}unreadable context reader usage '${badCtx.getText().slice(0, 40)}'`,
          staticGates: [['atom', '<unreadable context reader usage>', null]],
          twoStep: null,
        })
      }
    }

    const pureRefSyncLayoutEffectCalls = new Set()
    const layoutEffectSyncsByRef = new Map()
    for (const stmt of bodyStatements) {
      if (stmtMayExit(stmt)) break
      if (!ts.isExpressionStatement(stmt)) continue
      const call = unwrapExpr(stmt.expression)
      const pairs = extractPureRefSyncLayoutEffect(call)
      if (pairs) {
        pureRefSyncLayoutEffectCalls.add(call)
        for (const { refSym, expr } of pairs) {
          let list = layoutEffectSyncsByRef.get(refSym)
          if (!list) { list = []; layoutEffectSyncsByRef.set(refSym, list) }
          list.push(expr)
        }
      }
    }

    // Propagate committing, reason-tainted, and bare-`useRef` caller arguments
    // into component-local helper parameters (`[P0-3]`, closing `localStash(commit)`,
    // `localStashRef(savedRef, readmit)`, `localStashBox(box, readmit)`).
    const helperCommitParamSyms = new Set()
    const helperReasonParamSyms = new Set()
    const helperRefParamSyms = new Set()
    function exprPassesBareRef(expr, refSymSet) {
      expr = unwrapExpr(expr)
      if (!expr || isTypeOnlyNode(expr)) return false
      if (ts.isFunctionDeclaration(expr) || ts.isFunctionExpression(expr) || ts.isArrowFunction(expr)) return false
      if (ts.isIdentifier(expr)) return refSymSet.has(refSymbol(expr))
      if (ts.isPropertyAccessExpression(expr)) {
        const base = unwrapExpr(expr.expression)
        if (expr.name.text === 'current' && base && ts.isIdentifier(base) && refSymSet.has(refSymbol(base))) {
          return false
        }
        return exprPassesBareRef(expr.expression, refSymSet)
      }
      if (ts.isElementAccessExpression(expr)) {
        return exprPassesBareRef(expr.expression, refSymSet)
      }
      if (ts.isObjectLiteralExpression(expr)) {
        return expr.properties.some(p => {
          if (ts.isSpreadAssignment(p)) return exprPassesBareRef(p.expression, refSymSet)
          if (ts.isPropertyAssignment(p)) return exprPassesBareRef(p.initializer, refSymSet)
          if (ts.isShorthandPropertyAssignment(p)) return refSymSet.has(refSymbol(p.name))
          return false
        })
      }
      if (ts.isArrayLiteralExpression(expr)) {
        return expr.elements.some(el => exprPassesBareRef(ts.isSpreadElement(el) ? el.expression : el, refSymSet))
      }
      if (ts.isConditionalExpression(expr)) {
        return exprPassesBareRef(expr.whenTrue, refSymSet) || exprPassesBareRef(expr.whenFalse, refSymSet)
      }
      if (ts.isBinaryExpression(expr) && [
        ts.SyntaxKind.AmpersandAmpersandToken,
        ts.SyntaxKind.BarBarToken,
        ts.SyntaxKind.QuestionQuestionToken,
      ].includes(expr.operatorToken.kind)) {
        return exprPassesBareRef(expr.left, refSymSet) || exprPassesBareRef(expr.right, refSymSet)
      }
      return false
    }
    const argCarriesCommit = expr => (!isNetworkResponseExpr(expr) && nodeHasActiveCommitRef(expr, true))
      || exprMentionsAnySym(expr, s => helperCommitParamSyms.has(s))
    const argCarriesReason = expr => nodeReadsReason(expr, true)
      || exprMentionsAnySym(expr, s => helperReasonParamSyms.has(s))
    const argCarriesBareRef = expr => exprPassesBareRef(expr, allLocalRefSyms)
      || (helperRefParamSyms.size > 0 && exprPassesBareRef(expr, helperRefParamSyms))
    const resolveLocalHelperNode = sym => localHelperBySym.get(sym) ?? fns.get(sym)?.fn ?? null
    {
      let hpChanged = true
      for (let iter = 0; iter < 16 && hpChanged; iter++) {
        hpChanged = false
        visitValue(node.body, cur => {
          if (ts.isCallExpression(cur) && !cur.questionDotToken) {
            const c = unwrapExpr(cur.expression)
            const cs = c && ts.isIdentifier(c) ? refSymbol(c) : undefined
            const fnNode = cs && !assigned.has(cs) && !fileAssigned.has(cs) ? resolveLocalHelperNode(cs) : null
            if (fnNode && fnNode.parameters) {
              for (let i = 0; i < fnNode.parameters.length && i < cur.arguments.length; i++) {
                const a = cur.arguments[i]
                if (ts.isSpreadElement(a)) break
                const p = fnNode.parameters[i]
                const pBound = new Set()
                collectBindingSymbols(p.name, pBound, symbolAt)
                if (argCarriesCommit(a)) {
                  for (const ps of pBound) { if (!helperCommitParamSyms.has(ps)) { helperCommitParamSyms.add(ps); hpChanged = true } }
                }
                if (argCarriesReason(a)) {
                  for (const ps of pBound) { if (!helperReasonParamSyms.has(ps)) { helperReasonParamSyms.add(ps); hpChanged = true } }
                }
                if (argCarriesBareRef(a)) {
                  for (const ps of pBound) { if (!helperRefParamSyms.has(ps)) { helperRefParamSyms.add(ps); hpChanged = true } }
                }
              }
            }
          } else if (ts.isVariableDeclaration(cur) && cur.initializer) {
            const bound = new Set()
            collectBindingSymbols(cur.name, bound, symbolAt)
            if (exprMentionsAnySym(cur.initializer, s => helperCommitParamSyms.has(s))) {
              for (const b of bound) { if (!helperCommitParamSyms.has(b)) { helperCommitParamSyms.add(b); hpChanged = true } }
            }
            if (exprMentionsAnySym(cur.initializer, s => helperReasonParamSyms.has(s))) {
              for (const b of bound) { if (!helperReasonParamSyms.has(b)) { helperReasonParamSyms.add(b); hpChanged = true } }
            }
            if (helperRefParamSyms.size > 0 && exprPassesBareRef(cur.initializer, helperRefParamSyms)) {
              for (const b of bound) { if (!helperRefParamSyms.has(b)) { helperRefParamSyms.add(b); hpChanged = true } }
            }
          }
        }, false)
      }
    }

    for (const refDecl of allRefDecls) {
      const { sym: refSym, name: refName, initArg, destructured, isStableConst } = refDecl
      if (destructured || !refSym) {
        const initHolds = Boolean(initArg && (nodeCanCommit(initArg, true) || nodeReadsReason(initArg, true)))
        let mutatedWithCommitOrReason = false
        if (refDecl.directWrites?.some(w => !isTimerScheduleCall(w.right, refSymbol)
            && (nodeCanCommit(w.right, true) || nodeReadsReason(w.right, true)))) {
          mutatedWithCommitOrReason = true
        }
        if (!mutatedWithCommitOrReason && refDecl.directCalls?.some(c =>
            c.arguments.some(arg => !isTimerScheduleCall(arg, refSymbol)
              && (nodeCanCommit(arg, true) || nodeReadsReason(arg, true))))) {
          mutatedWithCommitOrReason = true
        }
        if (!mutatedWithCommitOrReason && refDecl.boundSyms && refDecl.boundSyms.size > 0) {
          const matchesBound = s => Boolean(s && (refDecl.boundSyms.has(s)
            || [...refDecl.boundSyms].some(b => containerAliasToRoots.get(s)?.has(b))))
          visitValue(node.body, cur => {
            if (mutatedWithCommitOrReason) return false
            if (ts.isBinaryExpression(cur) && isAssignmentOperator(cur.operatorToken.kind)) {
              const lhs = unwrapExpr(cur.left)
              if (!lhs || !exprMentionsAnySym(lhs, matchesBound)) return
              if (isTimerScheduleCall(cur.right, refSymbol)) return
              if (nodeCanCommit(cur.right, true) || nodeReadsReason(cur.right, true)) {
                mutatedWithCommitOrReason = true; return false
              }
            } else if ((ts.isForOfStatement(cur) || ts.isForInStatement(cur))
                && !ts.isVariableDeclarationList(cur.initializer)) {
              const init = unwrapExpr(cur.initializer)
              if (init && exprMentionsAnySym(init, matchesBound)
                  && !isTimerScheduleCall(cur.expression, refSymbol)
                  && (nodeCanCommit(cur.expression, true) || nodeReadsReason(cur.expression, true))) {
                mutatedWithCommitOrReason = true; return false
              }
            } else if (ts.isCallExpression(cur)) {
              const mutated = mutatorTargets(cur, arg =>
                !isTimerScheduleCall(arg, refSymbol)
                && (nodeCanCommit(arg, true) || nodeReadsReason(arg, true)))
              if (mutated.some(matchesBound)) {
                mutatedWithCommitOrReason = true; return false
              }
            }
          }, false)
        }
        if (initHolds || mutatedWithCommitOrReason) {
          results.push({
            label: `${prefix}unsynced committing/reason ref '${refName}'`,
            staticGates: [['atom', '<unsynced commit ref>', null]],
            twoStep: null,
          })
        }
        continue
      }
      const nonTimerWrites = []
      let hasNestedCommittingOrReasonWrite = false
      const symMatchesRef = s => Boolean(s && (s === refSym || containerAliasToRoots.get(s)?.has(refSym)))
      visitValue(node.body, cur => {
        if (ts.isBinaryExpression(cur) && isAssignmentOperator(cur.operatorToken.kind)) {
          const lhs = unwrapExpr(cur.left)
          if (!lhs) return
          const isDirectCurrent = ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
            && ts.isIdentifier(unwrapExpr(lhs.expression))
            && refSymbol(unwrapExpr(lhs.expression)) === refSym
          if (!isDirectCurrent && !exprMentionsAnySym(lhs, symMatchesRef)) return
          if (isTimerScheduleCall(cur.right, refSymbol)) return
          if (isDirectCurrent) {
            nonTimerWrites.push(cur)
          } else if (nodeCanCommit(cur.right, true) || nodeReadsReason(cur.right, true)
              || exprMentionsAnySym(cur.right, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s))) {
            hasNestedCommittingOrReasonWrite = true
          }
        } else if ((ts.isForOfStatement(cur) || ts.isForInStatement(cur))
            && !ts.isVariableDeclarationList(cur.initializer)) {
          const init = unwrapExpr(cur.initializer)
          if (init && exprMentionsAnySym(init, symMatchesRef)
              && !isTimerScheduleCall(cur.expression, refSymbol)
              && (nodeCanCommit(cur.expression, true) || nodeReadsReason(cur.expression, true)
                  || exprMentionsAnySym(cur.expression, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s)))) {
            hasNestedCommittingOrReasonWrite = true
          }
        } else if (ts.isCallExpression(cur)) {
          const mutated = mutatorTargets(cur, arg =>
            !isTimerScheduleCall(arg, refSymbol)
            && (nodeCanCommit(arg, true) || nodeReadsReason(arg, true)
                || exprMentionsAnySym(arg, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s))))
          if (mutated.some(symMatchesRef)) {
            hasNestedCommittingOrReasonWrite = true
          }
        }
      }, false)
      if (hasNestedCommittingOrReasonWrite) {
        results.push({
          label: `${prefix}unsynced committing/reason ref '${refName}'`,
          staticGates: [['atom', '<unsynced commit ref>', null]],
          twoStep: null,
        })
        continue
      }
      const initHoldsCommit = Boolean(initArg && nodeCanCommit(initArg, true))
      const writesHoldCommit = nonTimerWrites.some(w => nodeCanCommit(w.right, true)
        || exprMentionsAnySym(w.right, s => helperCommitParamSyms.has(s)))
      const initHoldsReason = Boolean(initArg && nodeReadsReason(initArg, true))
      const writesHoldReason = nonTimerWrites.some(w => nodeReadsReason(w.right, true)
        || exprMentionsAnySym(w.right, s => helperReasonParamSyms.has(s)))
      if (!initHoldsCommit && !writesHoldCommit && !initHoldsReason && !writesHoldReason) continue
      // Non-committing draft-change refs (`lastDraft`, `holdDraftKeyRef`, etc.)
      // that are ONLY ever read in `===`/`!==` comparisons never stale-commit.
      if (!initHoldsCommit && !writesHoldCommit && isStrictEqualityOnlyRef(refSym)) continue
      const topLevelSyncs = []
      if (isStableConst) {
        for (const stmt of bodyStatements) {
          if (stmtMayExit(stmt)) break
          if (!ts.isExpressionStatement(stmt)) continue
          const expr = unwrapExpr(stmt.expression)
          if (expr && ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
            const lhs = unwrapExpr(expr.left)
            if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
                && ts.isIdentifier(unwrapExpr(lhs.expression))
                && refSymbol(unwrapExpr(lhs.expression)) === refSym) {
              topLevelSyncs.push(expr)
            }
          }
        }
        for (const leExpr of (layoutEffectSyncsByRef.get(refSym) ?? [])) {
          topLevelSyncs.push(leExpr)
        }
      }
      const allWritesTopLevel = nonTimerWrites.length > 0
        && nonTimerWrites.every(w => topLevelSyncs.includes(w))
      const initSym = initArg && ts.isIdentifier(initArg) ? refSymbol(initArg) : null
      // Every top-level / synchronous `useLayoutEffect` sync `ref.current = rhs`
      // must unconditionally assign ONE identical bare Identifier (never
      // `ref.current ?? readmit`, `ref.current || readmit`, a ternary, or two
      // distinct symbols for `useRef(null)`), matching `initSym` when set.
      let expectedSym = initSym
      const syncedSameSym = topLevelSyncs.length > 0 && topLevelSyncs.every(w => {
        const r = unwrapExpr(w.right)
        if (!r || !ts.isIdentifier(r)) return false
        const rs = refSymbol(r)
        if (!rs || rs === refSym) return false
        if (!expectedSym) expectedSym = rs
        return rs === expectedSym
      })
      if (!allWritesTopLevel || !syncedSameSym) {
        results.push({
          label: `${prefix}unsynced committing/reason ref '${refName}'`,
          staticGates: [['atom', '<unsynced commit ref>', null]],
          twoStep: null,
        })
      }
    }

    // Refuse in-place mutation of persistent `useState`/`useReducer`/`useMemo`
    // containers (`R12 P0-2` / `R13 P0-1`, closing `box.fn = readmit`,
    // destructuring assignment LHS `({ fn: box.fn } = ...)` / `([box.fn] = ...)`,
    // `for (box.fn of ...)`, and transitive aliases/mutators).
    if (persistentContainerSyms.size > 0) {
      const matchesPersistent = s => Boolean(s && (persistentContainerSyms.has(s)
        || [...persistentContainerSyms].some(p => containerAliasToRoots.get(s)?.has(p))))
      let mutatedPersistentNode = null
      visitValue(node.body, cur => {
        if (mutatedPersistentNode) return false
        if (ts.isBinaryExpression(cur) && isAssignmentOperator(cur.operatorToken.kind)) {
          const lhs = unwrapExpr(cur.left)
          if (!lhs || ts.isIdentifier(lhs)) return
          if (!exprMentionsAnySym(lhs, matchesPersistent)) return
          if (isTimerScheduleCall(cur.right, refSymbol)) return
          if (nodeCanCommit(cur.right, true) || nodeReadsReason(cur.right, true)
              || exprMentionsAnySym(cur.right, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s))) {
            mutatedPersistentNode = cur; return false
          }
        } else if ((ts.isForOfStatement(cur) || ts.isForInStatement(cur))
            && !ts.isVariableDeclarationList(cur.initializer)) {
          const init = unwrapExpr(cur.initializer)
          if (init && !ts.isIdentifier(init) && exprMentionsAnySym(init, matchesPersistent)
              && !isTimerScheduleCall(cur.expression, refSymbol)
              && (nodeCanCommit(cur.expression, true) || nodeReadsReason(cur.expression, true)
                  || exprMentionsAnySym(cur.expression, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s)))) {
            mutatedPersistentNode = cur; return false
          }
        } else if (ts.isCallExpression(cur)) {
          const mutated = mutatorTargets(cur, arg =>
            !isTimerScheduleCall(arg, refSymbol)
            && (nodeCanCommit(arg, true) || nodeReadsReason(arg, true)
                || exprMentionsAnySym(arg, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s))))
          if (mutated.some(matchesPersistent)) {
            mutatedPersistentNode = cur; return false
          }
          const c = unwrapExpr(cur.expression)
          const recv = c && ts.isPropertyAccessExpression(c) ? unwrapExpr(c.expression) : null
          if (c && ts.isPropertyAccessExpression(c) && recv && ts.isIdentifier(recv) && !refSymbol(recv)
              && ((recv.text === 'Object'
                   && (c.name.text === 'assign' || c.name.text === 'defineProperty' || c.name.text === 'defineProperties'))
                  || (recv.text === 'Reflect'
                      && (c.name.text === 'set' || c.name.text === 'defineProperty')))
              && cur.arguments.length >= 2 && exprMentionsAnySym(cur.arguments[0], matchesPersistent)
              && cur.arguments.slice(1).some(a => !isTimerScheduleCall(a, refSymbol)
                  && (nodeCanCommit(a, true) || nodeReadsReason(a, true)
                      || exprMentionsAnySym(a, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s))))) {
            mutatedPersistentNode = cur; return false
          }
        }
      }, false)
      if (mutatedPersistentNode) {
        results.push({
          label: `${prefix}mutated persistent state/memo container '${mutatedPersistentNode.getText().slice(0, 40)}'`,
          staticGates: [['atom', '<mutated persistent state/memo container>', null]],
          twoStep: null,
        })
      }
    }

    // Refuse passing a committing callback or bare `useRef` / persistent
    // container to an unverified / module-scope stash helper (`[P1-1e..g]` &
    // `[P0-3]`: closes `rememberCommit(commit)`, `stashRef(savedRef, readmit)`,
    // `stashBox(box, readmit)`, AND local-helper relays `localStash(commit)`,
    // `localStashRef(savedRef, readmit)`, `localStashBox(box, readmit)`).
    {
      const matchesPersistentAll = s => Boolean(s && (persistentContainerSyms.has(s)
        || [...persistentContainerSyms].some(p => containerAliasToRoots.get(s)?.has(p))))
      let escapedHelperCall = null
      visitValue(node.body, cur => {
        if (escapedHelperCall) return false
        if ((helperCommitParamSyms.size > 0 || helperReasonParamSyms.size > 0 || helperRefParamSyms.size > 0)
            && ts.isBinaryExpression(cur) && isAssignmentOperator(cur.operatorToken.kind)
            && (exprMentionsAnySym(cur.right, s => helperCommitParamSyms.has(s) || helperReasonParamSyms.has(s))
                || (helperRefParamSyms.size > 0 && exprPassesBareRef(cur.right, helperRefParamSyms)))) {
          const targets = new Set()
          collectWriteTargets(cur.left, targets, refSymbol, true)
          for (const t of targets) {
            if (!isDeclaredInside(t, node)) { escapedHelperCall = cur; return false }
          }
        }
        if (!ts.isCallExpression(cur) || cur.arguments.length === 0) return
        if (isTimerScheduleCall(cur, refSymbol) || isSafeJsxMapCall(cur)
            || isSafeJsonStringifyCall(cur, refSymbol, nodeHasActiveCommitRef)) return
        const callee = unwrapExpr(cur.expression)
        if (!callee || isAnyReactHook(callee, symbolAt) || predicate(callee)) return
        const calleeSym = ts.isIdentifier(callee) ? refSymbol(callee) : undefined
        if (calleeSym && (inFlightRunners.has(calleeSym) || actWrapperSyms.has(calleeSym)
            || stateSetterToValue.has(calleeSym))) {
          return
        }
        // Only exempt a local helper call when it is un-reassigned, has no spread
        // args, and every argument maps to a non-rest parameter — its parameters
        // already received caller taint above, so any escape inside its body fails.
        const localCalleeNode = calleeSym && !cur.questionDotToken
          && !assigned.has(calleeSym) && !fileAssigned.has(calleeSym)
          ? resolveLocalHelperNode(calleeSym)
          : null
        if (localCalleeNode && !cur.arguments.some(a => ts.isSpreadElement(a))
            && cur.arguments.length <= localCalleeNode.parameters.length
            && localCalleeNode.parameters.slice(0, cur.arguments.length).every(p => !p.dotDotDotToken)) {
          return
        }
        // Allow `Promise.resolve(...)` / `Promise.all(...)` / `Promise.allSettled(...)` / `Promise.race(...)`.
        if (ts.isPropertyAccessExpression(callee)
            && (callee.name.text === 'resolve' || callee.name.text === 'all'
                || callee.name.text === 'allSettled' || callee.name.text === 'race')
            && ts.isIdentifier(unwrapExpr(callee.expression))
            && unwrapExpr(callee.expression).text === 'Promise'
            && !refSymbol(unwrapExpr(callee.expression))) {
          return
        }
        // Allow `pair[1](...)` / `pair.at(1)(...)` state tuple setters.
        if (stateTupleSetterRootSym(callee)) {
          return
        }
        // Allow verified `useHoldToSignCeremony({...})` calls only when no
        // non-`onCommit` option carries a committing callback or bare ref
        // (while still descending into inner expressions via `visitValue`).
        if (verifiedCeremonyCalls.has(cur)) {
          const rec = verifiedCeremonyCalls.get(cur)
          if (rec.nonCommitOptEntries.some(o => argCarriesCommit(o.expr) || argCarriesBareRef(o.expr))) {
            escapedHelperCall = cur; return false
          }
          return
        }
        // 1. Any active committing callback/fn (or tainted helper param) passed as an argument to an unverified helper.
        if (cur.arguments.some(a => argCarriesCommit(a))) {
          escapedHelperCall = cur; return false
        }
        // 2. Any bare `useRef` object itself (or wrapped/helper-param ref) passed to an unverified helper (`stashRef(savedRef, ...)`).
        if (cur.arguments.some(a => argCarriesBareRef(a))) {
          escapedHelperCall = cur; return false
        }
        // 3. Any persistent container passed alongside a commit/reason arg to a mutating/unknown helper.
        if (persistentContainerSyms.size > 0
            && cur.arguments.some(a => exprMentionsAnySym(a, matchesPersistentAll))
            && cur.arguments.some(a => !isTimerScheduleCall(a, refSymbol)
                && (nodeCanCommit(a, true) || argCarriesCommit(a) || argCarriesReason(a)))) {
          const isVerifiedTransport = Boolean(
            isDirectNetworkCallExpr(cur)
            || (calleeSym && fileNetworkBodyParams.has(calleeSym))
            || compTransportCallIndices(cur, compInfo, buildCompTransportSymMap(compInfo))
          )
          const isSafeReadOnlyHelper = Boolean(calleeSym && fileTopFnNodes.has(calleeSym)
            && cur.arguments.every((a, idx) => !exprMentionsAnySym(a, matchesPersistentAll)
                || isNonMutatingFileHelper(calleeSym, idx)))
          if (!isVerifiedTransport && !isSafeReadOnlyHelper && !isPureBuiltinReadCall(cur)) {
            escapedHelperCall = cur; return false
          }
        }
      }, false)
      if (escapedHelperCall) {
        results.push({
          label: `${prefix}escaped commit/ref/box helper call '${escapedHelperCall.getText().slice(0, 60)}'`,
          staticGates: [['atom', '<escaped committing helper call>', null]],
          twoStep: null,
        })
      }
    }

    // Refuse escaping a `useState`/`useReducer` setter/dispatch or state tuple
    // into an untracked non-direct-call expression (`const box = { s: setRetry }`,
    // `[setRetry]`, `stashSetter(setRetry)`, `[P0-3]`).
    if (allStateSetterSyms.size > 0 || stateTupleSyms.size > 0) {
      let escapedSetterNode = null
      visitValue(node.body, sub => {
        if (escapedSetterNode) return false
        if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub)) return
        const s = refSymbol(sub)
        if (!s) return
        let cur = sub
        while (cur.parent && (ts.isParenthesizedExpression(cur.parent)
            || ts.isAsExpression(cur.parent) || ts.isNonNullExpression(cur.parent)
            || ts.isSatisfiesExpression(cur.parent) || ts.isTypeAssertionExpression(cur.parent))) {
          cur = cur.parent
        }
        const par = cur.parent
        if (allStateSetterSyms.has(s)) {
          if (par && ts.isCallExpression(par) && !par.questionDotToken && par.expression === cur) return
          if (par && ts.isVariableDeclaration(par) && par.initializer === cur
              && ts.isIdentifier(par.name) && allStateSetterSyms.has(symbolAt(par.name))
              && par.parent && ts.isVariableDeclarationList(par.parent)
              && Boolean(par.parent.flags & ts.NodeFlags.Const)) return
          if (par && ts.isArrayLiteralExpression(par) && par.elements.includes(cur) && isReactHookDepArray(par)) return
          if (par && ts.isCallExpression(par) && !par.questionDotToken && par.arguments.includes(cur)) {
            const pc = unwrapExpr(par.expression)
            if (pc && ts.isIdentifier(pc) && namedImport(pc, symbolAt, './session', 'useAct')) return
          }
          escapedSetterNode = cur; return false
        }
        if (stateTupleSyms.has(s)) {
          if (par && ts.isElementAccessExpression(par) && par.expression === cur
              && (literalIndexOf(par.argumentExpression) === 0 || literalIndexOf(par.argumentExpression) === 1)) return
          if (par && ts.isPropertyAccessExpression(par) && par.expression === cur && par.name.text === 'at'
              && par.parent && ts.isCallExpression(par.parent) && par.parent.expression === par
              && stateTupleAccess(par.parent)) return
          if (par && ts.isVariableDeclaration(par) && par.initializer === cur
              && par.parent && ts.isVariableDeclarationList(par.parent)
              && Boolean(par.parent.flags & ts.NodeFlags.Const)
              && (ts.isIdentifier(par.name) || ts.isArrayBindingPattern(par.name) || ts.isObjectBindingPattern(par.name))) return
          if (par && ts.isArrayLiteralExpression(par) && par.elements.includes(cur) && isReactHookDepArray(par)) return
          escapedSetterNode = cur; return false
        }
      }, false)
      if (escapedSetterNode) {
        results.push({
          label: `${prefix}escaped state setter/tuple '${escapedSetterNode.getText().slice(0, 40)}'`,
          staticGates: [['atom', '<escaped state setter>', null]],
          twoStep: null,
        })
      }
    }

    for (const escaped of escapedCommits) {
      results.push({
        label: `${prefix}escaped commit assignment ${escaped}`,
        staticGates: [['atom', '<escaped commit>', null]],
        twoStep: null,
      })
    }
    for (const escaped of escapedReasons) {
      results.push({
        label: `${prefix}escaped reason assignment ${escaped}`,
        staticGates: [['atom', '<escaped reason>', null]],
        twoStep: null,
      })
    }
    for (const escaped of escapedProps) {
      results.push({
        label: `${prefix}escaped prop assignment ${escaped}`,
        staticGates: [['atom', '<escaped prop>', null]],
        twoStep: null,
      })
    }

    // 2. Check for render-time / effect-time commit calls outside event
    //    handlers — including JSX attribute/child calls, `new`, and tagged
    //    templates (catches `useEffect(() => commit())`, `onClick={commit()}`,
    //    `<Pass>{makeQuickBtn(commit)}</Pass>`, ``stash`${commit}` ``,
    //    `JSON.stringify` replacers / `toJSON` callbacks, etc.), while
    //    allowing pure JSX `.map()` rendering whose JSX items are audited.
    function checkTopLevelRenderCommits(n) {
      if (!n || isTypeOnlyNode(n)) return
      if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return
      if (ts.isCallExpression(n)) {
        if (pureRefSyncLayoutEffectCalls.has(n)) {
          for (const arg of n.arguments.slice(1)) checkTopLevelRenderCommits(arg)
          return
        }
        if (verifiedCeremonyCalls.has(n)) {
          const rec = verifiedCeremonyCalls.get(n)
          for (const optExpr of rec.allOptExprs) checkTopLevelRenderCommits(optExpr)
          return
        }
        const callee = unwrapExpr(n.expression)
        if ((!n.questionDotToken && isSafeRenderHook(callee, symbolAt))
            || isSafeJsonStringifyCall(n, refSymbol, nodeHasActiveCommitRef)) {
          for (const arg of n.arguments) checkTopLevelRenderCommits(arg)
          return
        }
        // `useMemo(factory, deps)` runs `factory` synchronously on render:
        // inspect `factory.body` for render-time commit calls so pure array
        // factories (`useMemo(() => [{ onStart: start }], [start])`) pass while
        // `useMemo(() => { commit(); return [] }, [commit])` fails closed.
        if (callee && isReactImport(callee, symbolAt, 'useMemo') && !n.questionDotToken
            && n.arguments.length >= 1 && !ts.isSpreadElement(n.arguments[0])) {
          const factory = unwrapExpr(n.arguments[0])
          if (factory && (ts.isArrowFunction(factory) || ts.isFunctionExpression(factory)) && factory.body) {
            for (const p of factory.parameters) checkTopLevelRenderCommits(p)
            if (ts.isBlock(factory.body)) {
              for (const s of factory.body.statements) checkTopLevelRenderCommits(s)
            } else {
              checkTopLevelRenderCommits(factory.body)
            }
            for (const arg of n.arguments.slice(1)) checkTopLevelRenderCommits(arg)
            return
          }
        }
        if (isSafeJsxMapCall(n)) {
          // Verify receiver has no render-time commit call and verify the
          // `.map()` callback parameters and body execute no render-time commit call.
          checkTopLevelRenderCommits(callee.expression)
          const cb = unwrapExpr(n.arguments[0])
          for (const p of cb.parameters) checkTopLevelRenderCommits(p)
          if (ts.isBlock(cb.body)) {
            for (const s of cb.body.statements) checkTopLevelRenderCommits(s)
          } else {
            checkTopLevelRenderCommits(cb.body)
          }
          return
        }
        if (nodeCanCommit(n, true)) {
          results.push({
            label: `${prefix}render/effect call ${n.getText().slice(0, 80)}`,
            staticGates: [['atom', '<uncontrolled commit call>', null]],
            twoStep: null,
          })
          return
        }
      } else if (ts.isNewExpression(n) && nodeCanCommit(n, true)) {
        results.push({
          label: `${prefix}render/effect new ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isTaggedTemplateExpression(n) && nodeCanCommit(n, true)) {
        results.push({
          label: `${prefix}render/effect tagged template ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isTemplateExpression(n)
          && n.templateSpans.some(sp => nodeCanCommit(sp.expression, true))) {
        results.push({
          label: `${prefix}render/effect template coercion ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isBinaryExpression(n) && COERCING_BINARY_OPS.has(n.operatorToken.kind)
          && (nodeCanCommit(n.left, true) || nodeCanCommit(n.right, true))) {
        results.push({
          label: `${prefix}render/effect coercing expr ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isPrefixUnaryExpression(n) && COERCING_PREFIX_OPS.has(n.operator)
          && nodeCanCommit(n.operand, true)) {
        results.push({
          label: `${prefix}render/effect unary coercion ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isPostfixUnaryExpression(n) && nodeCanCommit(n.operand, true)) {
        results.push({
          label: `${prefix}render/effect postfix coercion ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isSpreadElement(n) && nodeCanCommit(n.expression, true)) {
        results.push({
          label: `${prefix}render/effect spread coercion ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isForOfStatement(n) && nodeCanCommit(n.expression, true)) {
        results.push({
          label: `${prefix}render/effect for-of coercion ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isVariableDeclaration(n) && ts.isArrayBindingPattern(n.name)
          && n.initializer && nodeCanCommit(n.initializer, true)) {
        results.push({
          label: `${prefix}render/effect array destructure ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken
          && ts.isArrayLiteralExpression(unwrapExpr(n.left)) && nodeCanCommit(n.right, true)) {
        results.push({
          label: `${prefix}render/effect array destructure ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      } else if (ts.isGetAccessorDeclaration(n) && nodeCanCommit(n, false)) {
        results.push({
          label: `${prefix}render/effect getter ${n.getText().slice(0, 80)}`,
          staticGates: [['atom', '<uncontrolled commit call>', null]],
          twoStep: null,
        })
        return
      }
      ts.forEachChild(n, checkTopLevelRenderCommits)
    }
    if (ts.isBlock(node.body)) {
      for (const stmt of bodyStatements) checkTopLevelRenderCommits(stmt)
    } else {
      checkTopLevelRenderCommits(node.body)
    }

    // For child components, fail closed if a return expression directly
    // forwards/returns a committing prop or child outside JSX (closes
    // `function Pass({ el }) { return el }` and `const Pass = ({ children }) => children`).
    if (!ctx.isRoot) {
      function checkReturnedCommits(n) {
        if (!n || isTypeOnlyNode(n)) return
        if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return
        if (ts.isReturnStatement(n)) {
          if (n.expression && !isSafeJsxMapCall(n.expression) && nodeCanCommit(n.expression, true)) {
            results.push({
              label: `${prefix}returned committing expression ${n.expression.getText().slice(0, 60)}`,
              staticGates: [['atom', '<returned committing expression>', null]],
              twoStep: null,
            })
          }
          return
        }
        ts.forEachChild(n, checkReturnedCommits)
      }
      if (ts.isBlock(node.body)) {
        for (const stmt of bodyStatements) checkReturnedCommits(stmt)
      } else if (!isSafeJsxMapCall(node.body) && nodeCanCommit(node.body, true)) {
        results.push({
          label: `${prefix}returned committing expression ${node.body.getText().slice(0, 60)}`,
          staticGates: [['atom', '<returned committing expression>', null]],
          twoStep: null,
        })
      }
    }

    // 3. Audit non-JSX child expressions and JSX IIFEs / hoisted declarations.
    for (const { expr, parentTag } of nonJsxExprs) {
      const isCustomParent = parentTag && !(ts.isIdentifier(parentTag) && /^[a-z]/.test(parentTag.text))
      if (!isCustomParent && !isSafeJsxMapCall(expr) && nodeCanCommit(expr, true)) {
        results.push({
          label: `${prefix}JSX expression {${expr.getText().slice(0, 60)}}`,
          staticGates: [['atom', '<unreadable JSX commit expression>', null]],
          twoStep: null,
        })
      }
    }
    for (const jsxFn of jsxIifesAndDecls) {
      if (nodeCanCommit(jsxFn, false)) {
        results.push({
          label: `${prefix}JSX IIFE/declaration ${jsxFn.getText().slice(0, 60)}`,
          staticGates: [['atom', '<unreadable JSX IIFE reaching commit>', null]],
          twoStep: null,
        })
      }
    }

    // 4. Identify boolean `useState(false)` flags that may gate a two-step
    //    confirmation flow (e.g., issue #961 Confirm step).
    const stateFlags = new Map()
    for (const stmt of bodyStatements) {
      if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
      for (const decl of stmt.declarationList.declarations) {
        const info = isFalseBooleanUseState(decl, names, assigned, fileAssigned, symbolAt)
        if (info) stateFlags.set(info.flagSym, { ...info, valid: true, openerSyms: new Set() })
      }
    }

    function staticGatesForItem(item, skipFlagSyms = null, allowEmpty = false, includeDisabled = true) {
      const gates = [...ctx.callerStaticGates]
      for (const g of item.guards) {
        const inner = unwrapExpr(g.expr)
        if (skipFlagSyms && !g.negated && inner && ts.isIdentifier(inner)) {
          const sym = refSymbol(inner)
          if (sym && skipFlagSyms.has(sym)) continue
        }
        const tree = evalCondition(g.expr)
        gates.push(g.negated ? ['!', tree] : tree)
      }
      const isIntrinsic = ts.isIdentifier(item.tag) && /^[a-z]/.test(item.tag.text)
      if (includeDisabled && isIntrinsic && DISABLEABLE_TAGS.has(item.tag.text)
          && item.safeDisabled && item.spreads.length === 0 && !hasUnsafeRefAttr(item)) {
        gates.push(['!', evalCondition(item.safeDisabled)])
      }
      return gates.length || allowEmpty ? gates : [['atom', '<no gate>', null]]
    }

    // Validate each `useState(false)` flag with full parity against committing
    // controls: `setFlag` must never escape and every non-`false` write must be
    // triggered only through statically gated, spread-free, safe-ref JSX controls.
    for (const flagInfo of stateFlags.values()) {
      const { setterSym } = flagInfo
      const directOpenNodes = new Set()
      visitValue(node.body, n => {
        if (!flagInfo.valid) return false
        if (ts.isIdentifier(n) && isValueReadIdentifier(n) && refSymbol(n) === setterSym) {
          const parent = n.parent
          if (ts.isCallExpression(parent) && parent.expression === n && !parent.questionDotToken) {
            if (parent.arguments.length === 1 && unwrapExpr(parent.arguments[0])?.kind === ts.SyntaxKind.FalseKeyword) {
              return // closing (`setFlag(false)`) is always safe
            }
            directOpenNodes.add(parent)
          } else {
            // `setFlag` aliased, passed out, or used non-directly -> disqualify.
            flagInfo.valid = false
            return false
          }
        }
      })
      if (!flagInfo.valid) continue

      const openerSyms = flagInfo.openerSyms
      function nodeCanOpen(root, stopAtJsx = true) {
        let found = false
        visitValue(root, n => {
          if (found) return false
          if (directOpenNodes.has(n)) { found = true; return false }
          if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
            const sym = refSymbol(n)
            if (sym && openerSyms.has(sym)) { found = true; return false }
          }
        }, stopAtJsx)
        return found
      }
      propagateTaint(openerSyms, expr => nodeCanOpen(expr, true), {
        onEscape: () => { flagInfo.valid = false },
      })
      if (!flagInfo.valid) continue

      // Disqualify if any render/effect top-level call, `new`, tagged template,
      // non-JSX child expression, or JSX IIFE/declaration can open the flag.
      function checkTopLevelOpen(n) {
        if (!n || !flagInfo.valid || isTypeOnlyNode(n)) return
        if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return
        if (ts.isCallExpression(n)) {
          const callee = unwrapExpr(n.expression)
          if (isSafeRenderHook(callee, symbolAt)) {
            for (const arg of n.arguments) checkTopLevelOpen(arg)
            return
          }
          if (nodeCanOpen(n, true)) { flagInfo.valid = false; return }
        } else if (ts.isNewExpression(n) && nodeCanOpen(n, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isTaggedTemplateExpression(n) && nodeCanOpen(n, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isTemplateExpression(n)
            && n.templateSpans.some(sp => nodeCanOpen(sp.expression, true))) {
          flagInfo.valid = false
          return
        } else if (ts.isBinaryExpression(n) && COERCING_BINARY_OPS.has(n.operatorToken.kind)
            && (nodeCanOpen(n.left, true) || nodeCanOpen(n.right, true))) {
          flagInfo.valid = false
          return
        } else if (ts.isPrefixUnaryExpression(n) && COERCING_PREFIX_OPS.has(n.operator)
            && nodeCanOpen(n.operand, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isPostfixUnaryExpression(n) && nodeCanOpen(n.operand, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isSpreadElement(n) && nodeCanOpen(n.expression, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isForOfStatement(n) && nodeCanOpen(n.expression, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isVariableDeclaration(n) && ts.isArrayBindingPattern(n.name)
            && n.initializer && nodeCanOpen(n.initializer, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken
            && ts.isArrayLiteralExpression(unwrapExpr(n.left)) && nodeCanOpen(n.right, true)) {
          flagInfo.valid = false
          return
        } else if (ts.isGetAccessorDeclaration(n) && nodeCanOpen(n, false)) {
          flagInfo.valid = false
          return
        }
        ts.forEachChild(n, checkTopLevelOpen)
      }
      if (ts.isBlock(node.body)) {
        for (const stmt of bodyStatements) checkTopLevelOpen(stmt)
      } else {
        checkTopLevelOpen(node.body)
      }
      if (nonJsxExprs.some(({ expr }) => nodeCanOpen(expr, true))
          || jsxIifesAndDecls.some(fn => nodeCanOpen(fn, false))) {
        flagInfo.valid = false
      }
      if (!flagInfo.valid) continue

      const openerGateLists = []
      for (const item of items) {
        const isIntrinsic = ts.isIdentifier(item.tag) && /^[a-z]/.test(item.tag.text)
        const openingAttrs = item.allAttrs.filter(a => a.expr && nodeCanOpen(a.expr, true))
        const opensViaSpread = item.spreads.some(s => nodeCanOpen(s, true))
        const opensViaChild = !isIntrinsic && item.childExprs.some(c => nodeCanOpen(c, true))
        if (openingAttrs.length === 0 && !opensViaSpread && !opensViaChild) continue
        if (!isIntrinsic || item.spreads.length > 0 || hasUnsafeRefAttr(item)) {
          flagInfo.valid = false
          break
        }
        let hasBlockedEvent = false
        let hasUnblockedEvent = false
        for (const attr of openingAttrs) {
          if (DISABLED_BLOCKED_EVENTS.has(attr.name) || attr.name === 'action' || attr.name === 'formAction') {
            hasBlockedEvent = true
          } else if (/^on[A-Z]/.test(attr.name)) {
            hasUnblockedEvent = true
          } else {
            flagInfo.valid = false
            break
          }
        }
        if (!flagInfo.valid) break
        if (hasUnblockedEvent) openerGateLists.push(staticGatesForItem(item, null, false, false))
        if (hasBlockedEvent) openerGateLists.push(staticGatesForItem(item, null, false, true))
      }
      if (!flagInfo.valid || openerGateLists.length === 0) {
        flagInfo.valid = false
        continue
      }
      flagInfo.openerStaticGateLists = openerGateLists
    }

    // 5. Extract runtime early-return / branch guards on a committing handler,
    //    verifying `useCallback(fn, deps)` dependencies include every component
    //    symbol read by the guard or delegating call.
    function checkCallbackDeps(fnEntry, inspectedNodes) {
      if (!fnEntry.validDeps) return false
      if (fnEntry.deps === null) return true
      let ok = true
      for (const root of inspectedNodes) {
        if (!ok) break
        visitValue(root, n => {
          if (!ok) return false
          if (ts.isIdentifier(n) && isValueReadIdentifier(n)) {
            const s = refSymbol(n)
            if (!s || predicate(n) || allLocalRefSyms.has(s)) return
            if (isDeclaredInside(s, node) && !fnEntry.deps.has(s)) {
              ok = false
              return false
            }
          }
        }, true)
      }
      return ok
    }

    function handlerGuardTrees(expr, seenFns = new Set()) {
      expr = unwrapExpr(expr)
      if (!expr) return null
      if (ts.isVoidExpression(expr) || ts.isAwaitExpression(expr)) {
        return handlerGuardTrees(expr.expression, seenFns)
      }
      if (ts.isIdentifier(expr)) {
        const sym = refSymbol(expr)
        const fnEntry = sym && fns.get(sym)
        if (!fnEntry || seenFns.has(sym)) return null
        const nextSeen = new Set(seenFns)
        nextSeen.add(sym)
        const res = functionBodyGuardTrees(fnEntry.fn.body, nextSeen)
        if (!res) return null
        if (!checkCallbackDeps(fnEntry, res.depNodes)) return null
        return res
      }
      if (ts.isArrowFunction(expr) || ts.isFunctionExpression(expr)) {
        return functionBodyGuardTrees(expr.body, seenFns)
      }
      return null
    }

    function functionBodyGuardTrees(body, seenFns) {
      if (!body) return null
      if (!ts.isBlock(body)) {
        let e = unwrapExpr(body)
        while (e && (ts.isVoidExpression(e) || ts.isAwaitExpression(e))) e = unwrapExpr(e.expression)
        if (e && ts.isCallExpression(e) && !e.questionDotToken && e.arguments.every(a => !nodeCanCommit(a, true))) {
          const inner = handlerGuardTrees(e.expression, seenFns)
          return inner ? { trees: inner.trees, depNodes: [e.expression] } : null
        }
        return null
      }
      const guards = []
      const guardNodes = []
      const stmts = body.statements
      for (let i = 0; i < stmts.length; i++) {
        const s = stmts[i]
        if (ts.isIfStatement(s) && !s.elseStatement && alwaysExits(s.thenStatement)
            && !nodeCanCommit(s.expression, true) && !nodeCanCommit(s.thenStatement, true)) {
          guards.push(['!', evalCondition(s.expression)])
          guardNodes.push(s.expression)
          continue
        }
        if (!nodeCanCommit(s, true)) continue
        if (guards.length > 0) return { trees: guards, depNodes: guardNodes }
        const restCommit = stmts.slice(i + 1).some(r => nodeCanCommit(r, true))
        if (restCommit) return null
        if (ts.isExpressionStatement(s)) {
          let e = unwrapExpr(s.expression)
          while (e && (ts.isVoidExpression(e) || ts.isAwaitExpression(e))) e = unwrapExpr(e.expression)
          if (e && ts.isCallExpression(e) && !e.questionDotToken
              && e.arguments.every(a => !nodeCanCommit(a, true))) {
            const inner = handlerGuardTrees(e.expression, seenFns)
            return inner ? { trees: inner.trees, depNodes: [e.expression] } : null
          }
        }
        if (ts.isIfStatement(s) && !s.elseStatement && !nodeCanCommit(s.expression, true)) {
          return { trees: [evalCondition(s.expression)], depNodes: [s.expression] }
        }
        return null
      }
      return null
    }

    // Trace the exact reason bindings reachable from an intrinsic control's
    // event handlers (`[P0]`, supporting multi-action components like
    // `ConsoleShell.tsx::FreezeSwitch` where `Hold` sends `reason`,
    // `Confirm reason` sends no reason, and `Replace reason` sends `replacement`).
    // Returns a sorted array of reason keys when EVERY committing path is
    // statically resolved to verified plain-payload network calls, or `null`
    // (fail closed -> require ALL `sent` reasons of the act).
    const compTransportSymMap = buildCompTransportSymMap(compInfo)
    const compVerifiedPayloadParams = compVerifiedInnerTransportParams.get(compInfo)
    const compVerifiedTransportFns = compVerifiedInnerTransportFns.get(compInfo)
    function traceReachableReasonsForAttrs(commitAttrs) {
      if (!ctx.isRoot || !commitAttrs || commitAttrs.length === 0) return null
      const out = new Set()
      const seenFns = new Set()
      let opaque = false
      const walkCommitExpr = root => {
        if (!root || opaque) return
        visitValue(root, sub => {
          if (opaque) return false
          if (!nodeCanCommit(sub, true)) return false
          if (ts.isCallExpression(sub)) {
            if (isTimerScheduleCall(sub, refSymbol)) {
              if (sub.arguments.length === 0 || ts.isSpreadElement(sub.arguments[0])
                  || sub.arguments.slice(1).some(a => nodeCanCommit(a, true))) {
                opaque = true; return false
              }
              walkCommitExpr(sub.arguments[0])
              return false
            }
            const callee = unwrapExpr(sub.expression)
            const calleeSym = callee && ts.isIdentifier(callee) ? refSymbol(callee) : undefined
            if (!sub.questionDotToken && calleeSym && (inFlightRunners.has(calleeSym) || actWrapperSyms.has(calleeSym))
                && sub.arguments.length === 1 && !ts.isSpreadElement(sub.arguments[0])) {
              walkCommitExpr(sub.arguments[0])
              return false
            }
            if (isDirectNetworkCallExpr(sub)) {
              const res = inspectFetchBody(sub, {
                compNode: compInfo.node,
                allowParam: false,
                allowInnerTransportParam: false,
                verifiedInnerPayloadParams: compVerifiedPayloadParams,
                existingBodyParams: fileNetworkBodyParams,
                refSymbol,
                fileAssigned,
              })
              if (!res.ok) { opaque = true; return false }
              // Fail closed if ANY argument, non-`body` `fetch` init prop,
              // callee receiver, or sub-expression inside the payload commits (`[P0-2]`).
              if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))
                  && nodeHasActiveCommitRef(callee.expression, true)) {
                opaque = true; return false
              }
              for (let i = 0; i < sub.arguments.length; i++) {
                if (nodeHasActiveCommitRef(sub.arguments[i], true)) { opaque = true; return false }
                if (i !== 1 && nodeCanCommit(sub.arguments[i], true)) { opaque = true; return false }
              }
              if (sub.arguments.length >= 2) {
                const initObj = unwrapExpr(sub.arguments[1])
                if (initObj && ts.isObjectLiteralExpression(initObj)) {
                  for (const prop of initObj.properties) {
                    const key = ts.isShorthandPropertyAssignment(prop) ? prop.name.text
                      : (ts.isPropertyAssignment(prop)
                          ? (ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name))
                          : null)
                    if (key !== 'body' && nodeCanCommit(prop, true)) { opaque = true; return false }
                  }
                }
              }
              if (res.hasBody && res.payloadArg) {
                const isParam = ts.isIdentifier(res.payloadArg)
                  && Boolean(compVerifiedPayloadParams?.has(refSymbol(res.payloadArg)))
                if (!isParam) {
                  extractReasonsFromPayloadExpr(res.payloadArg, compInfo.node.body, constants, compInfo.reason, out)
                }
              }
              return false
            }
            const checkTransportCallNonPayloadArgs = (callSub, slots) => {
              const positionalIdxs = new Set()
              const optionPropsByIdx = new Map()
              for (const slot of slots) {
                if (typeof slot === 'number') {
                  positionalIdxs.add(slot)
                } else if (typeof slot === 'string') {
                  const sep = slot.indexOf(':')
                  const idx = Number(slot.slice(0, sep))
                  const propName = slot.slice(sep + 1)
                  let ps = optionPropsByIdx.get(idx)
                  if (!ps) { ps = new Set(); optionPropsByIdx.set(idx, ps) }
                  ps.add(propName)
                }
              }
              const subtreeHasReasonWriteOrPayload = expr => {
                let hit = false
                visitValue(expr, n => {
                  if (hit) return false
                  if (isReasonPropertyWrite(n) || hasReasonProperty(n) || hasReasonJsonString(n)) {
                    hit = true; return false
                  }
                }, false)
                return hit
              }
              for (let i = 0; i < callSub.arguments.length; i++) {
                if (nodeHasActiveCommitRef(callSub.arguments[i], true)) return false
                if (positionalIdxs.has(i)) continue
                if (optionPropsByIdx.has(i)) {
                  const optObj = unwrapExpr(callSub.arguments[i])
                  if (!optObj || !ts.isObjectLiteralExpression(optObj)) return false
                  const allowedProps = optionPropsByIdx.get(i)
                  for (const prop of optObj.properties) {
                    const key = ts.isShorthandPropertyAssignment(prop) ? prop.name.text
                      : (ts.isPropertyAssignment(prop)
                          ? (ts.isIdentifier(prop.name) ? prop.name.text : literalStringValue(prop.name))
                          : null)
                    if (key === null || !allowedProps.has(key)) {
                      if (nodeCanCommit(prop, true) || subtreeHasReasonWriteOrPayload(prop)) return false
                    }
                  }
                  continue
                }
                if (nodeCanCommit(callSub.arguments[i], true) || subtreeHasReasonWriteOrPayload(callSub.arguments[i])) {
                  return false
                }
              }
              return true
            }
            const propIndices = compTransportCallIndices(sub, compInfo, compTransportSymMap)
            if (propIndices && propIndices !== 'opaque' && calleeSym && compVerifiedTransportFns?.has(calleeSym)) {
              const check = validateCallBodyIndices(sub, propIndices, {
                compNode: compInfo.node,
                allowParam: false,
                allowInnerTransportParam: false,
                verifiedInnerPayloadParams: compVerifiedPayloadParams,
                existingBodyParams: fileNetworkBodyParams,
                refSymbol,
                fileAssigned,
              })
              if (!check.ok) { opaque = true; return false }
              if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))
                  && nodeHasActiveCommitRef(callee.expression, true)) {
                opaque = true; return false
              }
              if (!checkTransportCallNonPayloadArgs(sub, propIndices)) {
                opaque = true; return false
              }
              for (const slot of propIndices) {
                const extracted = extractCallSlotExpr(sub, slot)
                if (!extracted.ok) { opaque = true; return false }
                extractReasonsFromPayloadExpr(extracted.expr, compInfo.node.body, constants, compInfo.reason, out)
              }
              // Also trace helper body for any literal non-param network calls.
              const helperNode = compVerifiedTransportFns.get(calleeSym)
              if (helperNode && !seenFns.has(calleeSym)) {
                seenFns.add(calleeSym)
                walkCommitExpr(helperNode.body)
              }
              return false
            }
            if (calleeSym && fileNetworkBodyParams.has(calleeSym)) {
              const indices = fileNetworkBodyParams.get(calleeSym)
              const check = validateCallBodyIndices(sub, indices, {
                compNode: compInfo.node,
                allowParam: false,
                allowInnerTransportParam: false,
                verifiedInnerPayloadParams: compVerifiedPayloadParams,
                existingBodyParams: fileNetworkBodyParams,
                refSymbol,
                fileAssigned,
              })
              if (!check.ok || indices === 'opaque') { opaque = true; return false }
              if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))
                  && nodeHasActiveCommitRef(callee.expression, true)) {
                opaque = true; return false
              }
              if (!checkTransportCallNonPayloadArgs(sub, indices)) {
                opaque = true; return false
              }
              for (const slot of indices) {
                const extracted = extractCallSlotExpr(sub, slot)
                if (!extracted.ok) { opaque = true; return false }
                extractReasonsFromPayloadExpr(extracted.expr, compInfo.node.body, constants, compInfo.reason, out)
              }
              return false
            }
            if (!sub.questionDotToken && calleeSym && fns.has(calleeSym)
                && !assigned.has(calleeSym) && !fileAssigned.has(calleeSym)
                && sub.arguments.every(a => !ts.isSpreadElement(a) && !nodeCanCommit(a, true))) {
              if (!seenFns.has(calleeSym)) {
                seenFns.add(calleeSym)
                walkCommitExpr(fns.get(calleeSym).fn.body)
              }
              return false
            }
            opaque = true; return false
          }
          if (ts.isIdentifier(sub) && isValueReadIdentifier(sub)) {
            const sym = refSymbol(sub)
            if (sym && committingSymbols.has(sym)
                && !safeMapDestructuredSyms.has(sym)
                && !ceremonyDestrSafeReadSyms.has(sym)) {
              if (fns.has(sym) && !assigned.has(sym) && !fileAssigned.has(sym)) {
                if (!seenFns.has(sym)) {
                  seenFns.add(sym)
                  walkCommitExpr(fns.get(sym).fn.body)
                }
                return false
              }
              opaque = true; return false
            }
          }
          if (ts.isNewExpression(sub) || ts.isTaggedTemplateExpression(sub) || directActiveSinks.has(sub)) {
            opaque = true; return false
          }
        }, true)
      }
      for (const attr of commitAttrs) {
        if (!attr.expr) { opaque = true; break }
        walkCommitExpr(attr.expr)
        if (opaque) break
      }
      return opaque ? null : [...out].sort()
    }

    // Check whether a prop of the current component only ever receives plain
    // non-JSX primitives at every call site in `source` (e.g. `lead`/`meta` on
    // `Holds.tsx::ReleaseAct`) so `{lead}` inside a context provider is safe.
    const compPropAllPrimitiveCache = new Map()
    function isCompPropProvablyPrimitive(propName) {
      if (compPropAllPrimitiveCache.has(propName)) return compPropAllPrimitiveCache.get(propName)
      let compSym = null
      if (ts.isFunctionDeclaration(node) && node.name) compSym = symbolAt(node.name)
      else if (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) {
        compSym = symbolAt(node.parent.name)
      }
      if (!compSym) { compPropAllPrimitiveCache.set(propName, false); return false }
      let callSites = 0
      let allPrim = true
      const isSimplePrimExpr = e => {
        e = unwrapExpr(e)
        if (!e) return false
        if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e) || ts.isTemplateExpression(e)
            || ts.isNumericLiteral(e) || e.kind === ts.SyntaxKind.TrueKeyword
            || e.kind === ts.SyntaxKind.FalseKeyword || e.kind === ts.SyntaxKind.NullKeyword) return true
        if (ts.isBinaryExpression(e) && e.operatorToken.kind === ts.SyntaxKind.PlusToken) {
          return isSimplePrimExpr(e.left) && isSimplePrimExpr(e.right)
        }
        if (ts.isConditionalExpression(e)) {
          return isSimplePrimExpr(e.whenTrue) && isSimplePrimExpr(e.whenFalse)
        }
        return false
      }
      const sites = jsxCallSitesByCompSym.get(compSym) ?? []
      if (sites.length === 0) { compPropAllPrimitiveCache.set(propName, false); return false }
      for (const sub of sites) {
        for (const attr of sub.attributes.properties) {
          if (ts.isJsxSpreadAttribute(attr)) { allPrim = false; break }
          if (ts.isIdentifier(attr.name) && attr.name.text === propName) {
            if (!attr.initializer) continue
            if (ts.isStringLiteral(attr.initializer)) continue
            if (ts.isJsxExpression(attr.initializer) && attr.initializer.expression
                && isSimplePrimExpr(attr.initializer.expression)) continue
            allPrim = false; break
          }
        }
        if (!allPrim) break
      }
      compPropAllPrimitiveCache.set(propName, allPrim)
      return allPrim
    }

    // Precompute full descendant sets (syntactic + lifted JSX constants +
    // local render helpers + `.map` callbacks + custom-component JSX attrs)
    // and unverifiable dynamic child expressions for every context provider /
    // wrapper item (`[P1-2]` & `[P0-4]`).
    const provDescendants = new Map()
    for (const prov of items) {
      const isDirectProv = Boolean(localProviderContextSymbol(prov.tag, localCtxState.ctxAliases))
      const provCompSym = ts.isIdentifier(prov.tag) ? symbolAt(prov.tag) : undefined
      const provComp = provCompSym && childComponents.get(provCompSym)
      const isWrapperProv = Boolean(provComp && compProvidedContexts.get(provComp)?.size > 0)
      if (!isDirectProv && !isWrapperProv) continue
      const descItems = new Set()
      const unreadableExprs = []
      for (const sub of items) {
        if (sub === prov) continue
        if (sub.node.getStart() >= prov.node.getStart() && sub.node.end <= prov.node.end) {
          descItems.add(sub)
        }
      }
      const queue = [prov, ...descItems]
      const visitedItems = new Set(queue)
      const visitedSyms = new Set()
      const visitedFnNodes = new Set()
      const addSubtreeItems = astNode => {
        if (!astNode) return
        for (const it of items) {
          if (it === prov) continue
          if (it.node.getStart() >= astNode.getStart() && it.node.end <= astNode.end) {
            descItems.add(it)
            if (!visitedItems.has(it)) {
              visitedItems.add(it)
              queue.push(it)
            }
          }
        }
      }
      const isFnProvablyPrimitiveReturn = (targetFn, seenSyms, seenFns) => {
        if (!targetFn || !targetFn.body || targetFn.asteriskToken || seenFns.has(targetFn)) return false
        const nextFns = new Set(seenFns)
        nextFns.add(targetFn)
        if (!ts.isBlock(targetFn.body)) {
          return isExprProvablyPrimitiveInFn(targetFn.body, targetFn, seenSyms, nextFns, false)
        }
        let allPrim = true
        visitValue(targetFn.body, s => {
          if (!allPrim) return false
          if (ts.isFunctionDeclaration(s) || ts.isFunctionExpression(s) || ts.isArrowFunction(s)) return false
          if (ts.isReturnStatement(s) && s.expression) {
            if (!isExprProvablyPrimitiveInFn(s.expression, targetFn, seenSyms, nextFns, false)) {
              allPrim = false; return false
            }
          }
        }, false)
        return allPrim
      }
      const isLocalPrimitiveOnlyVarInFn = (sym, fnNode, seenSyms, seenFns) => {
        if (!sym || !fnNode || !fnNode.body || !isDeclaredInside(sym, fnNode) || seenSyms.has(sym)) return false
        const nextSyms = new Set(seenSyms)
        nextSyms.add(sym)
        let sawDecl = false
        let allPrim = true
        visitValue(fnNode.body, sub => {
          if (!allPrim) return false
          if (ts.isVariableDeclaration(sub)) {
            const bound = new Set()
            collectBindingSymbols(sub.name, bound, symbolAt)
            if (bound.has(sym)) {
              const isPlainStmtDecl = Boolean(
                ts.isIdentifier(sub.name) && symbolAt(sub.name) === sym
                && sub.parent && ts.isVariableDeclarationList(sub.parent)
                && sub.parent.parent && ts.isVariableStatement(sub.parent.parent)
              )
              if (!isPlainStmtDecl
                  || (sub.initializer && !isExprProvablyPrimitiveInFn(sub.initializer, fnNode, nextSyms, seenFns, false))) {
                allPrim = false; return false
              }
              sawDecl = true
            }
          } else if (ts.isBinaryExpression(sub) && isAssignmentOperator(sub.operatorToken.kind)) {
            const targets = new Set()
            collectWriteTargets(sub.left, targets, refSymbol, true)
            if (targets.has(sym)) {
              const uLeft = unwrapExpr(sub.left)
              if (sub.operatorToken.kind !== ts.SyntaxKind.EqualsToken
                  || !uLeft || !ts.isIdentifier(uLeft) || refSymbol(uLeft) !== sym
                  || !isExprProvablyPrimitiveInFn(sub.right, fnNode, nextSyms, seenFns, false)) {
                allPrim = false; return false
              }
            }
          } else if ((ts.isForOfStatement(sub) || ts.isForInStatement(sub))
              && !ts.isVariableDeclarationList(sub.initializer)) {
            const targets = new Set()
            collectWriteTargets(sub.initializer, targets, refSymbol, true)
            if (targets.has(sym)) { allPrim = false; return false }
          }
        }, false)
        return sawDecl && allPrim
      }
      const isExprProvablyPrimitiveInFn = (expr, ownerFnNode, seenSyms = new Set(), seenFns = new Set(), isAwaited = false) => {
        expr = unwrapExpr(expr)
        if (!expr) return true
        if (ts.isAwaitExpression(expr)) {
          return isExprProvablyPrimitiveInFn(expr.expression, ownerFnNode, seenSyms, seenFns, true)
        }
        if (isProvablyPrimitiveExpr(expr)) return true
        if (ts.isBinaryExpression(expr)) {
          const op = expr.operatorToken.kind
          if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.BarBarToken
              || op === ts.SyntaxKind.QuestionQuestionToken) {
            return isExprProvablyPrimitiveInFn(expr.left, ownerFnNode, seenSyms, seenFns, isAwaited)
              && isExprProvablyPrimitiveInFn(expr.right, ownerFnNode, seenSyms, seenFns, isAwaited)
          }
        }
        if (ts.isConditionalExpression(expr)) {
          return isExprProvablyPrimitiveInFn(expr.whenTrue, ownerFnNode, seenSyms, seenFns, isAwaited)
            && isExprProvablyPrimitiveInFn(expr.whenFalse, ownerFnNode, seenSyms, seenFns, isAwaited)
        }
        if (ts.isCallExpression(expr) && !expr.questionDotToken) {
          const rc = unwrapExpr(expr.expression)
          const rcs = rc && ts.isIdentifier(rc) ? refSymbol(rc) : undefined
          if (rcs && !assigned.has(rcs) && !fileAssigned.has(rcs)) {
            const targetFn = resolveLocalHelperNode(rcs)
            if (targetFn) {
              const isAsync = Boolean(targetFn.modifiers?.some(m => m.kind === ts.SyntaxKind.AsyncKeyword))
              if (isAsync && !isAwaited) return false
              return isFnProvablyPrimitiveReturn(targetFn, seenSyms, seenFns)
            }
          }
        }
        if (ts.isIdentifier(expr)) {
          const rs = refSymbol(expr)
          if (!rs) return expr.text === 'undefined'
          if (ownerFnNode && isDeclaredInside(rs, ownerFnNode)) {
            return isLocalPrimitiveOnlyVarInFn(rs, ownerFnNode, seenSyms, seenFns)
          }
        }
        return false
      }
      const traceFnReturnsForJsx = (fnNode, isDirectProvChild) => {
        if (!fnNode || !fnNode.body || visitedFnNodes.has(fnNode)) return
        visitedFnNodes.add(fnNode)
        addSubtreeItems(fnNode.body)
        const traceRet = retExpr => {
          retExpr = unwrapExpr(retExpr)
          if (!retExpr) return
          if (isExprProvablyPrimitiveInFn(retExpr, fnNode, new Set(), new Set(), false)) return
          if (ts.isCallExpression(retExpr)) {
            if (isTimerScheduleCall(retExpr, refSymbol)) return
            const rc = unwrapExpr(retExpr.expression)
            const rcs = rc && ts.isIdentifier(rc) ? refSymbol(rc) : undefined
            if (!retExpr.questionDotToken && rcs
                && (inFlightRunners.has(rcs) || stateSetterToValue.has(rcs) || allStateSetterSyms.has(rcs))) {
              return
            }
            if (!retExpr.questionDotToken && rcs && !assigned.has(rcs) && !fileAssigned.has(rcs)) {
              const targetFn = resolveLocalHelperNode(rcs)
              if (targetFn) { traceFnReturnsForJsx(targetFn, isDirectProvChild); return }
            }
          }
          traceChildExpr(retExpr, isDirectProvChild)
        }
        if (!ts.isBlock(fnNode.body)) {
          traceRet(fnNode.body)
        } else {
          visitValue(fnNode.body, s => {
            if (ts.isFunctionDeclaration(s) || ts.isFunctionExpression(s) || ts.isArrowFunction(s)) return false
            if (ts.isReturnStatement(s) && s.expression) traceRet(s.expression)
          }, false)
        }
      }
      const traceChildExpr = (expr, isDirectProvChild) => {
        expr = unwrapExpr(expr)
        if (!expr) return
        if (ts.isJsxElement(expr) || ts.isJsxSelfClosingElement(expr) || ts.isJsxFragment(expr)) {
          addSubtreeItems(expr)
          return
        }
        if (isProvablyPrimitiveExpr(expr)) return
        if (ts.isArrowFunction(expr) || ts.isFunctionExpression(expr)) {
          traceFnReturnsForJsx(expr, isDirectProvChild)
          return
        }
        if (ts.isObjectLiteralExpression(expr)) {
          for (const prop of expr.properties) {
            if (ts.isSpreadAssignment(prop)) { unreadableExprs.push(prop); continue }
            if (ts.isPropertyAssignment(prop)) traceChildExpr(prop.initializer, isDirectProvChild)
            else if (ts.isShorthandPropertyAssignment(prop)) traceChildExpr(prop.name, isDirectProvChild)
            else if (ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop)) {
              traceFnReturnsForJsx(prop, isDirectProvChild)
            } else {
              unreadableExprs.push(prop)
            }
          }
          return
        }
        if (ts.isBinaryExpression(expr)) {
          const op = expr.operatorToken.kind
          if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
            traceChildExpr(expr.right, isDirectProvChild)
            return
          }
          if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
            traceChildExpr(expr.left, isDirectProvChild)
            traceChildExpr(expr.right, isDirectProvChild)
            return
          }
          unreadableExprs.push(expr)
          return
        }
        if (ts.isConditionalExpression(expr)) {
          traceChildExpr(expr.whenTrue, isDirectProvChild)
          traceChildExpr(expr.whenFalse, isDirectProvChild)
          return
        }
        if (ts.isArrayLiteralExpression(expr)) {
          for (const el of expr.elements) {
            if (ts.isSpreadElement(el)) { unreadableExprs.push(el); continue }
            traceChildExpr(el, isDirectProvChild)
          }
          return
        }
        if (isSafeJsxMapCall(expr)) {
          addSubtreeItems(expr)
          // Also recurse into the `.map`/`.flatMap` callback return expressions
          // so `[0].map(() => leakElem)` and `[0].map(() => makeExternalChild())`
          // cannot escape context containment (`[P0-4]`).
          const cb = unwrapExpr(expr.arguments[0])
          if (cb && (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && cb.body) {
            if (!ts.isBlock(cb.body)) {
              traceChildExpr(cb.body, isDirectProvChild)
            } else {
              let sawRet = false
              visitValue(cb.body, s => {
                if (ts.isFunctionDeclaration(s) || ts.isFunctionExpression(s) || ts.isArrowFunction(s)) return false
                if (ts.isReturnStatement(s)) {
                  sawRet = true
                  if (s.expression) traceChildExpr(s.expression, isDirectProvChild)
                }
              }, false)
              if (!sawRet) unreadableExprs.push(expr)
            }
          } else {
            unreadableExprs.push(expr)
          }
          return
        }
        if (ts.isIdentifier(expr)) {
          const sym = refSymbol(expr)
          if (!sym) {
            if (expr.text === 'undefined') return
            unreadableExprs.push(expr); return
          }
          if (visitedSyms.has(sym)) return
          visitedSyms.add(sym)
          if (fns.has(sym) || localHelperBySym.has(sym)) {
            const fnNode = resolveLocalHelperNode(sym)
            if (fnNode && !assigned.has(sym) && !fileAssigned.has(sym)) {
              traceFnReturnsForJsx(fnNode, isDirectProvChild)
              return
            }
            unreadableExprs.push(expr); return
          }
          if (allLocalRefSyms.has(sym)) {
            // Trace `useRef` initializer AND every `.current = rhs` write (`[P0-2]`):
            // closing `const spyRef = useRef<React.ReactNode>(<CtxSpy />); <Slot refBox={spyRef} />`.
            const declEntry = allRefDecls.find(d => d.sym === sym)
            if (!declEntry) { unreadableExprs.push(expr); return }
            if (declEntry.initArg) traceChildExpr(declEntry.initArg, isDirectProvChild)
            const symMatchesRef = s => Boolean(s && (s === sym || containerAliasToRoots.get(s)?.has(sym)))
            let refWriteUnreadable = false
            visitValue(node.body, sub => {
              if (refWriteUnreadable) return false
              if (ts.isBinaryExpression(sub) && isAssignmentOperator(sub.operatorToken.kind)) {
                const lhs = unwrapExpr(sub.left)
                if (!lhs || !exprMentionsAnySym(lhs, symMatchesRef)) return
                const isDirectCur = ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
                  && ts.isIdentifier(unwrapExpr(lhs.expression)) && refSymbol(unwrapExpr(lhs.expression)) === sym
                if (!isDirectCur) { refWriteUnreadable = true; return false }
                traceChildExpr(sub.right, isDirectProvChild)
              } else if ((ts.isForOfStatement(sub) || ts.isForInStatement(sub))
                  && !ts.isVariableDeclarationList(sub.initializer)
                  && exprMentionsAnySym(sub.initializer, symMatchesRef)) {
                refWriteUnreadable = true; return false
              } else if (ts.isCallExpression(sub) && mutatorTargets(sub, () => true).some(symMatchesRef)) {
                refWriteUnreadable = true; return false
              }
            }, false)
            if (refWriteUnreadable) unreadableExprs.push(expr)
            return
          }
          if (constants.has(sym)) {
            const init = constants.get(sym)
            addSubtreeItems(init)
            traceChildExpr(init, isDirectProvChild)
            return
          }
          if (primitiveLocalSyms.has(sym) || stateSetterToValue.has(sym) || allStateSetterSyms.has(sym)
              || inFlightRunners.has(sym) || actWrapperSyms.has(sym)) return
          if (allPropBindings.has(sym)) {
            const propName = allPropBindings.get(sym)
            if (propName === 'children' && !ctx.isRoot && compProvidedContexts.get(compInfo)?.size > 0) return
            if (!isDirectProvChild && isCompPropProvablyPrimitive(propName)) return
            unreadableExprs.push(expr); return
          }
          unreadableExprs.push(expr); return
        }
        if (ts.isCallExpression(expr)) {
          const callee = unwrapExpr(expr.expression)
          if (!expr.questionDotToken && callee) {
            if (isReactImport(callee, symbolAt, 'useCallback')
                && expr.arguments.length >= 1 && !ts.isSpreadElement(expr.arguments[0])) {
              traceChildExpr(expr.arguments[0], isDirectProvChild)
              return
            }
            if (isReactImport(callee, symbolAt, 'useMemo')
                && expr.arguments.length >= 1 && !ts.isSpreadElement(expr.arguments[0])) {
              const factory = unwrapExpr(expr.arguments[0])
              if (factory && (ts.isArrowFunction(factory) || ts.isFunctionExpression(factory))) {
                traceFnReturnsForJsx(factory, isDirectProvChild)
                return
              }
            }
            if (ts.isIdentifier(callee)) {
              const fnSym = refSymbol(callee)
              const fnNode = fnSym && !assigned.has(fnSym) && !fileAssigned.has(fnSym)
                ? resolveLocalHelperNode(fnSym)
                : null
              if (fnNode) {
                traceFnReturnsForJsx(fnNode, isDirectProvChild)
                return
              }
            }
          }
          unreadableExprs.push(expr); return
        }
        unreadableExprs.push(expr)
      }
      while (queue.length > 0) {
        const cur = queue.shift()
        for (const ce of cur.childExprs) {
          traceChildExpr(ce, cur === prov)
        }
        if (cur === prov) {
          for (const attr of cur.allAttrs) {
            if (attr.name === 'children' && attr.expr) {
              traceChildExpr(attr.expr, true)
            }
          }
          for (const sp of cur.spreads) {
            unreadableExprs.push(sp)
          }
        } else {
          const curIntrinsic = ts.isIdentifier(cur.tag) && /^[a-z]/.test(cur.tag.text)
          if (!curIntrinsic) {
            for (const sp of cur.spreads) unreadableExprs.push(sp)
          }
          for (const attr of cur.allAttrs) {
            if (!attr.expr) continue
            const u = unwrapExpr(attr.expr)
            if (!u) continue
            if (curIntrinsic) {
              if (ts.isIdentifier(u) && constants.has(refSymbol(u))) {
                addSubtreeItems(constants.get(refSymbol(u)))
              }
              continue
            }
            // Custom component inside `prov`: trace ALL attribute expressions
            // unconditionally via `traceChildExpr` (including `on[A-Z]*` arrow
            // render props, `fns` / `useCallback`, `useMemo`, `useRef` boxes,
            // and object/array containers — closing `R7-C2a..e`, `[P0-2]`).
            traceChildExpr(u, false)
          }
        }
      }
      provDescendants.set(prov, { items: descItems, unreadableExprs })
    }

    // 5b. Emit audited controls for `useHoldToSignCeremony({...})` calls.
    for (const badNode of invalidCeremonyCalls) {
      results.push({
        label: `${prefix}useHoldToSignCeremony(...) (${badNode.getText().slice(0, 60)})`,
        staticGates: [['atom', '<invalid useHoldToSignCeremony options>', null]],
        twoStep: null,
      })
    }
    for (const rec of verifiedCeremonyCalls.values()) {
      let badOpt = null
      for (const opt of rec.nonCommitOptEntries) {
        if (nodeCanCommit(opt.expr, true)) {
          badOpt = opt
          break
        }
      }
      if (badOpt) {
        results.push({
          label: `${prefix}useHoldToSignCeremony({ ${badOpt.key}: ${badOpt.expr.getText().slice(0, 60)} })`,
          staticGates: [['atom', `<committing ceremony option ${badOpt.key}>`, null]],
          twoStep: null,
        })
        continue
      }
      if (!nodeCanCommit(rec.onCommitExpr, true)) continue
      const readyTree = evalCondition(rec.readyExpr)
      results.push({
        label: `${prefix}useHoldToSignCeremony({ ready: ${rec.readyExpr.getText()} })`,
        staticGates: [...ctx.callerStaticGates, readyTree],
        twoStep: null,
        reasons: traceReachableReasonsForAttrs([{ expr: rec.onCommitExpr }]),
      })
    }

    function matchCeremonySpread(spreadExpr) {
      const u = unwrapExpr(spreadExpr)
      if (!u) return null
      if (ts.isPropertyAccessExpression(u) && !u.questionDotToken) {
        const base = unwrapExpr(u.expression)
        if (base && ts.isIdentifier(base)) {
          const rec = ceremonyObjSyms.get(refSymbol(base))
          const prop = u.name.text
          if (rec && CEREMONY_SPREAD_TAGS.has(prop)) {
            return { record: rec, prop, requiredTag: CEREMONY_SPREAD_TAGS.get(prop) }
          }
        }
      }
      if (ts.isIdentifier(u)) {
        const info = ceremonyDestrSpreadSyms.get(refSymbol(u))
        if (info) {
          return { record: info.record, prop: info.propName, requiredTag: CEREMONY_SPREAD_TAGS.get(info.propName) }
        }
      }
      return null
    }

    // 6. Inspect every JSX element in this component.
    for (const item of items) {
      const tagText = item.tag.getText()
      const isIntrinsic = ts.isIdentifier(item.tag) && /^[a-z]/.test(item.tag.text)

      if (isIntrinsic) {
        // Refuse unsafe / callback `ref` on ANY intrinsic element (even
        // non-committing containers like `<div ref={el => ...}>`) inside an
        // acting or hold component.
        if (hasUnsafeRefAttr(item)) {
          results.push({
            label: `${prefix}<${tagText} ref={...}>`,
            staticGates: [['atom', '<uncontrolled ref on element>', null]],
            twoStep: null,
          })
          continue
        }

        // First-class verified `useHoldToSignCeremony` JSX spread check:
        // allow strictly `{...c.holdButtonProps}` / `{...c.confirmButtonProps}`
        // / `{...c.cancelButtonProps}` on `<button>` and `{...c.confirmStepProps}`
        // on `<div>` with harmless presentation/a11y attributes ONLY. Refuse
        // any override of `disabled`, `ref`, any `on*` handler, native form
        // submission attributes, committing expressions, wrong tag, or extra
        // spreads.
        if (item.spreads.length > 0) {
          const matchedSpreads = item.spreads.map(matchCeremonySpread)
          if (matchedSpreads.some(Boolean)) {
            const single = item.spreads.length === 1 ? matchedSpreads[0] : null
            const forbiddenAttr = item.allAttrs.find(a =>
              a.name === 'disabled'
              || a.name === 'ref'
              || /^on[A-Z]/.test(a.name)
              || a.name === 'action'
              || a.name === 'formAction'
              || a.name === 'form'
              || a.name === 'method'
              || Boolean(a.expr && nodeCanCommit(a.expr, true)))
            if (!single || tagText !== single.requiredTag || forbiddenAttr) {
              const why = !single
                ? 'extra spread alongside ceremony spread'
                : (tagText !== single.requiredTag
                    ? `ceremony spread ${single.prop} on <${tagText}>`
                    : `ceremony spread overridden by ${forbiddenAttr.name}`)
              results.push({
                label: `${prefix}<${tagText} ...${single ? single.prop : 'ceremony'}> (${why})`,
                staticGates: [['atom', `<${why}>`, null]],
                twoStep: null,
              })
            }
            continue
          }
        }

        const blockedEventCommitAttrs = []
        const unblockedEventCommitAttrs = []
        const nonEventCommitAttrs = []
        for (const attr of item.allAttrs) {
          // Native HTML form submission attributes (`<form action=...>` /
          // `<form method=...>`, `<button formAction=...>`, `<button form=...>`)
          // can submit even without an `onSubmit`/`onClick` handler.
          const isNativeFormSubmitAttr =
            (tagText === 'form' && (attr.name === 'action' || attr.name === 'method'))
            || ((tagText === 'button' || tagText === 'input')
                && (attr.name === 'formAction' || attr.name === 'form'))
          if (isNativeFormSubmitAttr) {
            blockedEventCommitAttrs.push(attr)
            continue
          }
          if (!attr.expr || !nodeCanCommit(attr.expr, true)) continue
          if (DISABLED_BLOCKED_EVENTS.has(attr.name) || attr.name === 'action' || attr.name === 'formAction') {
            blockedEventCommitAttrs.push(attr)
          } else if (/^on[A-Z]/.test(attr.name)) {
            unblockedEventCommitAttrs.push(attr)
          } else {
            nonEventCommitAttrs.push(attr)
          }
        }
        const committingSpreads = item.spreads.filter(s => nodeCanCommit(s, true))
        const unknownSpreads = item.spreads.filter(s => {
          const u = unwrapExpr(s)
          return !(u && ts.isObjectLiteralExpression(u) && !nodeCanCommit(u, true))
        })

        // Non-event attributes (such as callback `ref={() => commit()}`) run on
        // mount/render regardless of `disabled`, so fail closed unconditionally.
        for (const attr of nonEventCommitAttrs) {
          results.push({
            label: `${prefix}<${tagText} ${attr.name}={...}>`,
            staticGates: [['atom', `<uncontrolled ${attr.name}>`, null]],
            twoStep: null,
          })
        }

        const hasCommit = blockedEventCommitAttrs.length > 0
          || unblockedEventCommitAttrs.length > 0
          || committingSpreads.length > 0
          || unknownSpreads.length > 0

        if (!hasCommit) continue

        // Any spread on a committing control fails closed — a spread before
        // `disabled={!ready}` can still inject `ref` or event handlers.
        if (item.spreads.length > 0) {
          results.push({
            label: `${prefix}<${tagText} ...spread>`,
            staticGates: [['atom', '<unreadable spread on control>', null]],
            twoStep: null,
          })
          continue
        }

        // Lifecycle/media/animation events (e.g. `onAnimationStart`, `onError`,
        // `onTransitionEnd`, `onLoad`) fire even when `disabled` is true, so
        // only enclosing render guards can gate them.
        if (unblockedEventCommitAttrs.length > 0) {
          const handlersDesc = unblockedEventCommitAttrs.map(a => a.name).join(',')
          results.push({
            label: `${prefix}<${tagText} ${handlersDesc}>`,
            staticGates: staticGatesForItem(item, null, false, false),
            twoStep: null,
            reasons: traceReachableReasonsForAttrs(unblockedEventCommitAttrs),
          })
        }

        if (blockedEventCommitAttrs.length > 0) {
          const staticGates = staticGatesForItem(item, null, false, true)
          const disabledDesc = item.safeDisabled ? ` disabled={${item.safeDisabled.getText()}}` : ' (no disabled)'
          const handlersDesc = blockedEventCommitAttrs.map(a => a.name).join(',')

          // Check if this control is guarded by a valid two-step confirm flag
          // (both statically gated opener(s) AND runtime handler guard on every
          // committing handler).
          let twoStep = null
          const enclosingFlags = []
          for (const g of item.guards) {
            if (g.negated) continue
            const inner = unwrapExpr(g.expr)
            if (inner && ts.isIdentifier(inner)) {
              const info = stateFlags.get(refSymbol(inner))
              if (info && info.valid) enclosingFlags.push(info)
            }
          }
          if (enclosingFlags.length > 0) {
            const perHandlerGuards = blockedEventCommitAttrs.map(a => handlerGuardTrees(a.expr))
            if (perHandlerGuards.every(g => g && g.trees.length > 0)) {
              twoStep = enclosingFlags.map(info => [
                ...info.openerStaticGateLists,
                ...perHandlerGuards.map(g => g.trees),
              ])
            }
          }

          // Idiomatic gated `<form onSubmit={(e) => { e.preventDefault(); if (!ready) return; commit() }}>`
          // with statically gated submit button(s) (`FP12`): require
          // `preventDefault()`, verified runtime guard on `onSubmit`, NO native
          // `action`/`method` attributes, and EVERY associated submit control
          // statically gated (`disabled={!ready}`).
          if (tagText === 'form' && !twoStep
              && !item.allAttrs.some(a => a.name === 'action' || a.name === 'method')
              && blockedEventCommitAttrs.every(a => a.name === 'onSubmit' || a.name === 'onSubmitCapture')) {
            const hasUnconditionalPreventDefault = attrExpr => {
              let fn = unwrapExpr(attrExpr)
              if (fn && ts.isIdentifier(fn)) {
                const target = fns.get(refSymbol(fn))
                if (target) fn = target.fn
              }
              if (!fn || !(ts.isArrowFunction(fn) || ts.isFunctionExpression(fn) || ts.isFunctionDeclaration(fn))
                  || !fn.body || !ts.isBlock(fn.body)) return false
              const evParam = fn.parameters[0]
              const evSym = evParam && ts.isIdentifier(evParam.name) ? symbolAt(evParam.name) : null
              if (!evSym) return false
              for (const stmt of fn.body.statements) {
                if (ts.isExpressionStatement(stmt)) {
                  const call = unwrapExpr(stmt.expression)
                  if (call && ts.isCallExpression(call) && !call.questionDotToken) {
                    const ce = unwrapExpr(call.expression)
                    if (ce && ts.isPropertyAccessExpression(ce) && ce.name.text === 'preventDefault'
                        && ts.isIdentifier(unwrapExpr(ce.expression))
                        && refSymbol(unwrapExpr(ce.expression)) === evSym) {
                      return true
                    }
                  }
                }
                if (ts.isIfStatement(stmt) || ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)) {
                  break
                }
              }
              return false
            }
            const perSubmitGuards = blockedEventCommitAttrs.map(a =>
              hasUnconditionalPreventDefault(a.expr) ? handlerGuardTrees(a.expr) : null)
            const hasExternalFormRef = items.some(sub => sub !== item
              && sub.allAttrs.some(a => a.name === 'form'))
            if (!hasExternalFormRef && perSubmitGuards.every(g => g && g.trees.length > 0)) {
              const submitGateLists = []
              let formSubmitsValid = true
              for (const sub of items) {
                if (sub === item) continue
                if (sub.node.getStart() < item.node.getStart() || sub.node.end > item.node.end) continue
                const subTag = ts.isIdentifier(sub.tag) ? sub.tag.text : ''
                if (subTag !== 'button' && subTag !== 'input') continue
                const typeAttr = sub.allAttrs.find(a => a.name === 'type')
                const typeLit = typeAttr
                  ? (typeAttr.initializer && ts.isStringLiteral(typeAttr.initializer)
                      ? typeAttr.initializer.text
                      : (typeAttr.expr ? literalStringValue(typeAttr.expr) : null))
                  : (subTag === 'button' ? 'submit' : 'text')
                const typeLower = typeLit !== null ? typeLit.toLowerCase() : null
                const isSubmitter = subTag === 'button'
                  ? (typeLower !== 'button' && typeLower !== 'reset')
                  : (typeLower === null || typeLower === 'submit' || typeLower === 'image')
                if (!isSubmitter) continue
                if (sub.spreads.length > 0 || hasUnsafeRefAttr(sub)
                    || sub.allAttrs.some(a => a.name === 'formAction')) {
                  formSubmitsValid = false
                  break
                }
                submitGateLists.push(staticGatesForItem(sub, null, false, true))
              }
              if (formSubmitsValid && submitGateLists.length > 0) {
                twoStep = [[
                  ...submitGateLists,
                  ...perSubmitGuards.map(g => g.trees),
                ]]
              }
            }
          }

          const hasNativeFormSubmit = blockedEventCommitAttrs.some(a =>
            (tagText === 'form' && (a.name === 'action' || a.name === 'method'))
            || ((tagText === 'button' || tagText === 'input') && (a.name === 'formAction' || a.name === 'form')))
          results.push({
            label: `${prefix}<${tagText}${disabledDesc} ${handlersDesc}>`,
            staticGates: staticGates.length ? staticGates : [['atom', '<no gate>', null]],
            twoStep,
            reasons: hasNativeFormSubmit ? null : traceReachableReasonsForAttrs(blockedEventCommitAttrs),
          })
        }
      } else {
        // Custom component tag (`<HoldToSign ...>`, `<Ctx.Provider ...>`,
        // React 19 `<Ctx value={...}>`, `<Sneaky ...>`).
        const localProviderCtxSym = localProviderContextSymbol(item.tag, localCtxState.ctxAliases)

        function unwrapContextValueObjectLiteral(expr, depth = 0, unwrappedSyms = null, blockConsts = null, allowedMemoReturnNodes = null) {
          if (depth > 4) return null
          expr = unwrapExpr(expr)
          if (!expr) return null
          if (ts.isObjectLiteralExpression(expr)) return expr
          if (ts.isIdentifier(expr)) {
            const sym = refSymbol(expr)
            if (sym && blockConsts && blockConsts.has(sym)) {
              if (unwrappedSyms) unwrappedSyms.push(sym)
              return unwrapContextValueObjectLiteral(blockConsts.get(sym), depth + 1, unwrappedSyms, blockConsts, allowedMemoReturnNodes)
            }
            if (!sym || !constants.has(sym) || !isUnmutatedLocalObjSym(sym)) return null
            if (unwrappedSyms) unwrappedSyms.push(sym)
            return unwrapContextValueObjectLiteral(constants.get(sym), depth + 1, unwrappedSyms, blockConsts, allowedMemoReturnNodes)
          }
          if (ts.isCallExpression(expr) && !expr.questionDotToken
              && expr.arguments.length >= 1 && !ts.isSpreadElement(expr.arguments[0])
              && isReactImport(unwrapExpr(expr.expression), symbolAt, 'useMemo')) {
            const factory = unwrapExpr(expr.arguments[0])
            if (!factory || !(ts.isArrowFunction(factory) || ts.isFunctionExpression(factory))
                || factory.parameters.length !== 0 || !factory.body) return null
            if (!ts.isBlock(factory.body)) {
              return unwrapContextValueObjectLiteral(factory.body, depth + 1, unwrappedSyms, blockConsts, allowedMemoReturnNodes)
            }
            // Support multi-statement `useMemo(() => { const draftKey = ...; const obj = { ... }; return obj }, [...])`
            // (`[P2-2]` & `[P1-1]`): require strictly leading `const` Identifier
            // declarations (no side-effecting statements) followed by a single final `return`.
            const stmts = factory.body.statements
            if (stmts.length === 0) return null
            const lastStmt = stmts[stmts.length - 1]
            if (!ts.isReturnStatement(lastStmt) || !lastStmt.expression) return null
            const localMap = new Map(blockConsts ?? [])
            for (let i = 0; i < stmts.length - 1; i++) {
              const st = stmts[i]
              if (!ts.isVariableStatement(st) || !(st.declarationList.flags & ts.NodeFlags.Const)) return null
              for (const decl of st.declarationList.declarations) {
                if (!ts.isIdentifier(decl.name) || !decl.initializer) return null
                const ds = symbolAt(decl.name)
                if (!ds || assigned.has(ds) || fileAssigned.has(ds)) return null
                localMap.set(ds, decl.initializer)
              }
            }
            const resolved = unwrapContextValueObjectLiteral(lastStmt.expression, depth + 1, unwrappedSyms, localMap, allowedMemoReturnNodes)
            if (resolved && allowedMemoReturnNodes) allowedMemoReturnNodes.add(lastStmt)
            return resolved
          }
          return null
        }

        function auditDescendantsOfReasonProvider(provItem) {
          // Ensure no unreadable/external consumer or untraceable dynamic child
          // sits inside a reason-carrying provider (syntactic OR lifted, `[P1-2]`).
          const info = provDescendants.get(provItem)
          const subs = info ? info.items : []
          for (const sub of subs) {
            if (sub === provItem) continue
            const subIntrinsic = ts.isIdentifier(sub.tag) && /^[a-z]/.test(sub.tag.text)
            if (subIntrinsic) continue
            if (localProviderContextSymbol(sub.tag, localCtxState.ctxAliases)) continue
            const subSym = ts.isIdentifier(sub.tag) ? symbolAt(sub.tag) : undefined
            if (!subSym || !childComponents.has(subSym)) {
              results.push({
                label: `${prefix}<${sub.tag.getText()}> (unreadable context consumer)`,
                staticGates: [['atom', `<unreadable context consumer ${sub.tag.getText()}>`, null]],
                twoStep: null,
              })
            }
          }
          for (const badExpr of (info?.unreadableExprs ?? [])) {
            results.push({
              label: `${prefix}<${provItem.tag.getText()}> (unreadable context child '${badExpr.getText().slice(0, 40)}')`,
              staticGates: [['atom', `<unreadable context child ${badExpr.getText().slice(0, 40)}>`, null]],
              twoStep: null,
            })
          }
        }

        if (localProviderCtxSym) {
          const valAttr = item.allAttrs.find(a => a.name === 'value')
          const hasUnexpectedAttr = item.spreads.length > 0
            || item.allAttrs.some(a => a.name !== 'value' && a.name !== 'key')
          const valueCommits = Boolean(valAttr?.expr && nodeCanCommit(valAttr.expr, true))
          const childExprCommits = item.childExprs.some(c => !isSafeJsxMapCall(c) && nodeCanCommit(c, true))
          if (hasUnexpectedAttr || valueCommits || childExprCommits) {
            results.push({
              label: `${prefix}<${tagText} value> (${valueCommits ? 'committing context provider' : 'unreadable context provider'})`,
              staticGates: [['atom', `<${valueCommits ? 'committing' : 'unreadable'} context provider ${tagText}>`, null]],
              twoStep: null,
            })
            continue
          }
          const valueReadsReason = Boolean(valAttr?.expr && nodeReadsReason(valAttr.expr, true))
          if (valueReadsReason) {
            if (fileTopUnallowlistedCtxSyms.has(localProviderCtxSym)) {
              results.push({
                label: `${prefix}<${tagText}> (unallowlisted context symbol read)`,
                staticGates: [['atom', `<unallowlisted context read ${tagText}>`, null]],
                twoStep: null,
              })
            }
            auditDescendantsOfReasonProvider(item)
            // Refuse sharing a non-primitive context object field that ANY
            // consumer mutates or unsafely aliases (`[P0-3]` `R7-B3a/b/c`,
            // closing sibling-to-sibling AND child-to-parent smuggling).
            const uValProv = unwrapContextValueObjectLiteral(valAttr.expr, 0, [], null, new Set())
            if (uValProv && !uValProv.properties.some(p => ts.isSpreadAssignment(p))) {
              for (const p of uValProv.properties) {
                const k = ts.isShorthandPropertyAssignment(p) ? p.name.text
                  : (ts.isPropertyAssignment(p)
                      ? (ts.isIdentifier(p.name) ? p.name.text : literalStringValue(p.name))
                      : null)
                const vExpr = ts.isShorthandPropertyAssignment(p) ? p.name
                  : (ts.isPropertyAssignment(p) ? p.initializer : null)
                if (k !== null && vExpr && !nodeReadsReason(vExpr, true) && !isProvablyPrimitiveExpr(vExpr)
                    && consumerMutatesContextField(localProviderCtxSym, k)) {
                  results.push({
                    label: `${prefix}<${tagText}> (mutated shared context field '${k}')`,
                    staticGates: [['atom', `<mutated shared context field ${k}>`, null]],
                    twoStep: null,
                  })
                }
              }
            }
          }
          // Safe file-local `<Ctx.Provider>` or React 19 `<Ctx>`: descendants in
          // `items` receive its reason-tainted fields via `childReasonContextFields`.
          continue
        }

        const committingPropNames = new Set()
        const reasonTaintedPropNames = new Set()
        for (const attr of item.allAttrs) {
          if (!attr.expr) continue
          if (nodeCanCommit(attr.expr, true)) committingPropNames.add(attr.name)
          if (nodeReadsReason(attr.expr, true)) reasonTaintedPropNames.add(attr.name)
        }
        if (item.childExprs.some(c => nodeCanCommit(c, true))) {
          committingPropNames.add('children')
        }
        if (item.childExprs.some(c => nodeReadsReason(c, true))) {
          reasonTaintedPropNames.add('children')
        }
        const hasCommittingSpread = item.spreads.some(s => {
          const u = unwrapExpr(s)
          return nodeCanCommit(s, true) || !(u && ts.isObjectLiteralExpression(u))
        })
        const hasReasonSpread = item.spreads.some(s => nodeReadsReason(s, true))

        function compReadsAnyCtx(startComp, targetCtxMap) {
          const seen = new Set()
          function walkComp(comp) {
            if (!comp || seen.has(comp)) return false
            seen.add(comp)
            let reads = false
            const compCtxState = collectLocalContextState(comp.node.body)
            if (collectUnallowlistedContextReaderReads(comp.node, compCtxState).length > 0) {
              return true
            }
            const scanCompSub = sub => {
              if (reads) return false
              const ctxRead = readContextsForCall(sub, compCtxState)
              if (ctxRead && (ctxRead.opaque || ctxRead.ctxs.some(c => targetCtxMap.has(c)))) {
                reads = true; return false
              }
              if (ts.isJsxOpeningElement(sub) || ts.isJsxSelfClosingElement(sub)) {
                const consCtx = localConsumerContextSymbol(sub.tagName, compCtxState.ctxAliases)
                if (consCtx && targetCtxMap.has(consCtx)) { reads = true; return false }
                if (!consCtx && ts.isPropertyAccessExpression(sub.tagName)
                    && sub.tagName.name.text === 'Consumer') {
                  reads = true; return false
                }
                const s = ts.isIdentifier(sub.tagName) ? symbolAt(sub.tagName) : undefined
                const next = s && childComponents.get(s)
                if (next && walkComp(next)) { reads = true; return false }
              }
            }
            for (const p of comp.node.parameters) visitValue(p, scanCompSub, false)
            if (!reads) visitValue(comp.node.body, scanCompSub, false)
            return reads
          }
          return walkComp(startComp)
        }

        function exprHasDirectMemberMutation(expr) {
          // Check whether any local variable (or transitive alias) referenced by
          // `expr` is directly member-mutated anywhere in `node.body` — via any
          // non-Identifier assignment LHS (property/element/destructuring),
          // `for-of`/`for-in` non-Identifier initializer, `delete`, `++`/`--`,
          // mutator method, or `Object`/`Reflect` mutator (`R12 P0-3` / `R13 P0-1`).
          let hit = false
          visitValue(expr, id => {
            if (hit) return false
            if (!ts.isIdentifier(id) || !isValueReadIdentifier(id)) return
            const sym = refSymbol(id)
            if (!sym || !isDeclaredInside(sym, node)) return
            const rootsToCheck = new Set([sym, ...(containerAliasToRoots.get(sym) ?? [])])
            const matchesSym = s => Boolean(s && (rootsToCheck.has(s)
              || [...rootsToCheck].some(r => containerAliasToRoots.get(s)?.has(r))))
            let mutated = false
            visitValue(node.body, sub => {
              if (mutated) return false
              if (ts.isBinaryExpression(sub) && isAssignmentOperator(sub.operatorToken.kind)) {
                const lhs = unwrapExpr(sub.left)
                if (lhs && !ts.isIdentifier(lhs) && exprMentionsAnySym(lhs, matchesSym)) {
                  mutated = true; return false
                }
              } else if ((ts.isForOfStatement(sub) || ts.isForInStatement(sub))
                  && !ts.isVariableDeclarationList(sub.initializer)) {
                const init = unwrapExpr(sub.initializer)
                if (init && !ts.isIdentifier(init) && exprMentionsAnySym(init, matchesSym)) {
                  mutated = true; return false
                }
              } else if (ts.isDeleteExpression(sub) && exprMentionsAnySym(sub.expression, matchesSym)) {
                mutated = true; return false
              } else if ((ts.isPrefixUnaryExpression(sub) || ts.isPostfixUnaryExpression(sub))
                  && (sub.operator === ts.SyntaxKind.PlusPlusToken || sub.operator === ts.SyntaxKind.MinusMinusToken)
                  && (ts.isPropertyAccessExpression(unwrapExpr(sub.operand))
                      || ts.isElementAccessExpression(unwrapExpr(sub.operand)))
                  && exprMentionsAnySym(sub.operand, matchesSym)) {
                mutated = true; return false
              } else if (ts.isCallExpression(sub)) {
                if (mutatorTargets(sub, () => true).some(matchesSym)) {
                  mutated = true; return false
                }
                const c = unwrapExpr(sub.expression)
                const recv = c && ts.isPropertyAccessExpression(c) ? unwrapExpr(c.expression) : null
                if (c && ts.isPropertyAccessExpression(c) && recv && ts.isIdentifier(recv) && !refSymbol(recv)
                    && ((recv.text === 'Object'
                         && (c.name.text === 'assign' || c.name.text === 'defineProperty' || c.name.text === 'defineProperties'))
                        || (recv.text === 'Reflect'
                            && (c.name.text === 'set' || c.name.text === 'defineProperty')))
                    && sub.arguments.length >= 1 && exprMentionsAnySym(sub.arguments[0], matchesSym)) {
                  mutated = true; return false
                }
              }
            }, false)
            if (mutated) { hit = true; return false }
          }, true)
          return hit
        }

        function isImmutableModulePrimitive(valExpr, seen = new Set()) {
          valExpr = unwrapExpr(valExpr)
          if (!valExpr) return false
          if (valExpr.kind === ts.SyntaxKind.NullKeyword
              || valExpr.kind === ts.SyntaxKind.UndefinedKeyword
              || valExpr.kind === ts.SyntaxKind.TrueKeyword
              || valExpr.kind === ts.SyntaxKind.FalseKeyword
              || ts.isStringLiteral(valExpr)
              || ts.isNoSubstitutionTemplateLiteral(valExpr)
              || ts.isNumericLiteral(valExpr)) return true
          if (ts.isPrefixUnaryExpression(valExpr)
              && (valExpr.operator === ts.SyntaxKind.MinusToken
                  || valExpr.operator === ts.SyntaxKind.PlusToken)
              && ts.isNumericLiteral(unwrapExpr(valExpr.operand))) return true
          if (ts.isIdentifier(valExpr)) {
            const s = refSymbol(valExpr)
            if (valExpr.text === 'undefined' && (!s || !isDeclaredInSource(s, source))) return true
            if (!s || seen.has(s) || fileAssigned.has(s) || fileNetworkFns.has(s) || isUntrustedImportSymbol(s)) return false
            const decls = s.declarations
            if (!decls || decls.length !== 1) return false
            const d = decls[0]
            if (ts.isVariableDeclaration(d) && d.initializer && ts.isVariableDeclarationList(d.parent)
                && (d.parent.flags & ts.NodeFlags.Const) && !isDeclaredInside(s, node) && isDeclaredInside(s, source)) {
              seen.add(s)
              return isImmutableModulePrimitive(d.initializer, seen)
            }
          }
          return false
        }

        function isDeeplyImmutableAsConstValue(valExpr, seen = new Set()) {
          if (isImmutableModulePrimitive(valExpr, seen)) return true
          valExpr = unwrapExpr(valExpr)
          if (!valExpr) return false
          if (ts.isObjectLiteralExpression(valExpr)) {
            return valExpr.properties.every(p => {
              if (ts.isPropertyAssignment(p)) {
                const k = ts.isIdentifier(p.name) ? p.name.text : literalStringValue(p.name)
                return k !== null && isDeeplyImmutableAsConstValue(p.initializer, seen)
              }
              return false
            })
          }
          if (ts.isArrayLiteralExpression(valExpr)) {
            return valExpr.elements.every(el => !ts.isSpreadElement(el) && isDeeplyImmutableAsConstValue(el, seen))
          }
          return false
        }

        function isDeeplyImmutableAsConstModuleInit(initExpr, seen = new Set()) {
          let cur = initExpr
          while (cur && ts.isParenthesizedExpression(cur)) cur = cur.expression
          if (!cur) return false
          if (ts.isAsExpression(cur) && ts.isTypeReferenceNode(cur.type)
              && ts.isIdentifier(cur.type.typeName) && cur.type.typeName.text === 'const') {
            return isDeeplyImmutableAsConstValue(cur.expression, seen)
          }
          if (ts.isCallExpression(cur) && !cur.questionDotToken && cur.arguments.length === 1
              && !ts.isSpreadElement(cur.arguments[0])) {
            const c = unwrapExpr(cur.expression)
            if (c && ts.isPropertyAccessExpression(c) && c.name.text === 'freeze'
                && ts.isIdentifier(unwrapExpr(c.expression)) && unwrapExpr(c.expression).text === 'Object'
                && !refSymbol(unwrapExpr(c.expression))) {
              return isDeeplyImmutableAsConstValue(cur.arguments[0], seen)
            }
          }
          return false
        }

        function exprReferencesMemberMutatedLocal(expr, uVal, allowedMemoReturnNodes = null) {
          // Strict read-usage allowlist (`R13 P0-1` / `R13 P0-2` / `R14 P0-1` / `[P1-3]` / `[P1-1]`):
          // fail closed (`true`) if any referenced local symbol (or its
          // transitive aliases) is ever used outside an allowlisted pure
          // read-only position, if any module-scope symbol is anything other
          // than a single top-level `const` bound to an immutable JS primitive
          // or unmutated deeply-primitive `as const` literal (blocking `{ sig: S }`,
          // `[S] as const`, cast-and-mutate, imports, etc.), or if `expr` invokes
          // an unallowlisted call/constructor/tagged-template.
          let hit = false
          visitValue(expr, sub => {
            if (hit) return false
            if (ts.isCallExpression(sub) && !isPureBuiltinReadCall(sub)) {
              const c = unwrapExpr(sub.expression)
              const isPureMethod = Boolean(c && ts.isPropertyAccessExpression(c)
                && PURE_PRIMITIVE_METHODS.has(c.name.text)
                && isProvablyPrimitiveExpr(c.expression))
              if (!isPureMethod) { hit = true; return false }
            }
            if (ts.isNewExpression(sub) || ts.isTaggedTemplateExpression(sub)) {
              hit = true; return false
            }
            if (!ts.isIdentifier(sub) || !isValueReadIdentifier(sub)) return
            const sym = refSymbol(sub)
            if (!sym) return
            const isLocal = isDeclaredInside(sym, node)
            if (!isLocal && !isDeclaredInside(sym, source)) return
            if (assigned.has(sym) || fileAssigned.has(sym)) {
              hit = true; return false
            }
            if (!isLocal) {
              const decls = sym.declarations
              const d = decls && decls.length === 1 ? decls[0] : null
              if (!d || !ts.isVariableDeclaration(d) || !d.initializer
                  || !ts.isVariableDeclarationList(d.parent)
                  || !(d.parent.flags & ts.NodeFlags.Const)) {
                hit = true; return false
              }
              if (isImmutableModulePrimitive(d.initializer, new Set([sym]))) return
              if (isDeeplyImmutableAsConstModuleInit(d.initializer, new Set([sym]))) {
                // Verify the `as const` object (and any `const` destructured/aliased
                // binding like `const { seq } = refusalSignal ?? EMPTY_SIGNAL`, `[P1-1]`)
                // is never cast-and-mutated or passed to an unverified helper in `source`.
                const asConstTracked = new Set([sym])
                let acChanged = true
                for (let iter = 0; iter < 16 && acChanged; iter++) {
                  acChanged = false
                  visitValue(source, vn => {
                    if (ts.isVariableDeclaration(vn) && vn.initializer
                        && vn.parent && ts.isVariableDeclarationList(vn.parent)
                        && Boolean(vn.parent.flags & ts.NodeFlags.Const)
                        && exprMentionsAnySym(vn.initializer, s => asConstTracked.has(s))) {
                      const bound = new Set()
                      collectBindingSymbols(vn.name, bound, symbolAt)
                      for (const b of bound) {
                        if (!fileAssigned.has(b) && !assigned.has(b) && !asConstTracked.has(b)) {
                          asConstTracked.add(b); acChanged = true
                        }
                      }
                    }
                  }, false)
                }
                if (symSetHasNonPureReadUsage(s => Boolean(s && asConstTracked.has(s)), uVal, true, allowedMemoReturnNodes)) {
                  hit = true; return false
                }
                return
              }
              hit = true; return false
            }
            const rootsToCheck = new Set([sym, ...(containerAliasToRoots.get(sym) ?? [])])
            const matchesSym = s => Boolean(s && (rootsToCheck.has(s)
              || [...rootsToCheck].some(r => containerAliasToRoots.get(s)?.has(r))))
            if (symSetHasNonPureReadUsage(matchesSym, uVal, false, allowedMemoReturnNodes)) {
              hit = true; return false
            }
          }, true)
          return hit
        }

        // Compute reason-tainted fields provided by any enclosing file-local
        // `<Ctx.Provider>`, React 19 `<Ctx>`, or provider wrapper `<SafetyProvider>`
        // (both syntactic AND lifted JSX descendants, `[P1-2]`).
        const childReasonContextFields = new Map(ctx.reasonContextFields ?? [])
        const enclosingWrappers = []
        for (const prov of items) {
          if (prov === item) continue
          if (!provDescendants.get(prov)?.items.has(item)) continue
          const provCtxSym = localProviderContextSymbol(prov.tag, localCtxState.ctxAliases)
          if (provCtxSym) {
            const valAttr = prov.allAttrs.find(a => a.name === 'value')
            if (!valAttr?.expr || !nodeReadsReason(valAttr.expr, true)) continue
            const unwrappedProviderSyms = []
            const allowedMemoReturnNodes = new Set()
            const uVal = unwrapContextValueObjectLiteral(valAttr.expr, 0, unwrappedProviderSyms, null, allowedMemoReturnNodes)
            if (uVal && !uVal.properties.some(p => ts.isSpreadAssignment(p))) {
              const fields = new Set()
              let opaque = false
              for (const pSym of unwrappedProviderSyms) {
                const matchesDownward = s => Boolean(s && (s === pSym
                  || containerAliasToRoots.get(s)?.has(pSym)))
                if (symSetHasNonPureReadUsage(matchesDownward, uVal, false, allowedMemoReturnNodes)) {
                  opaque = true; break
                }
              }
              if (!opaque) {
                for (const p of uVal.properties) {
                  if (ts.isPropertyAssignment(p)) {
                    const k = ts.isIdentifier(p.name) ? p.name.text : literalStringValue(p.name)
                    if (k === null) { opaque = true; break }
                    if (exprHasDirectMemberMutation(p.initializer)) { opaque = true; break }
                    const uInit = unwrapExpr(p.initializer)
                    const isPrimLocalId = Boolean(uInit && ts.isIdentifier(uInit)
                      && primitiveLocalSyms.has(refSymbol(uInit)))
                    if (nodeReadsReason(p.initializer, true)) {
                      fields.add(k)
                    } else if ((!isPrimLocalId && exprReferencesMemberMutatedLocal(p.initializer, uVal, allowedMemoReturnNodes))
                        || (!isProvablyPrimitiveExpr(p.initializer) && consumerMutatesContextField(provCtxSym, k))) {
                      opaque = true; break
                    }
                  } else if (ts.isShorthandPropertyAssignment(p)) {
                    if (exprHasDirectMemberMutation(p.name)) { opaque = true; break }
                    if (nodeReadsReason(p.name, true)) {
                      fields.add(p.name.text)
                    } else if ((!primitiveLocalSyms.has(refSymbol(p.name))
                            && exprReferencesMemberMutatedLocal(p.name, uVal, allowedMemoReturnNodes))
                        || (!isProvablyPrimitiveExpr(p.name) && consumerMutatesContextField(provCtxSym, p.name.text))) {
                      opaque = true; break
                    }
                  } else {
                    opaque = true; break
                  }
                }
              }
              if (opaque) {
                childReasonContextFields.set(provCtxSym, '*')
              } else if (fields.size > 0) {
                const prev = childReasonContextFields.get(provCtxSym)
                if (prev !== '*') {
                  const merged = new Set(prev ?? [])
                  for (const f of fields) merged.add(f)
                  childReasonContextFields.set(provCtxSym, merged)
                }
              }
            } else {
              childReasonContextFields.set(provCtxSym, '*')
            }
            continue
          }
          // Enclosing wrapper component around `<Ctx.Provider>{children}</Ctx.Provider>` (`[P1-2c]`).
          const provCompSym = ts.isIdentifier(prov.tag) ? symbolAt(prov.tag) : undefined
          const provComp = provCompSym && childComponents.get(provCompSym)
          const providedSet = provComp && compProvidedContexts.get(provComp)
          if (providedSet && providedSet.size > 0) {
            enclosingWrappers.push({ prov, provComp, providedSet })
          }
        }
        let wrapChanged = true
        for (let iter = 0; iter < 16 && wrapChanged && enclosingWrappers.length > 0; iter++) {
          wrapChanged = false
          for (const { prov, provComp, providedSet } of enclosingWrappers) {
            const provCarriesReason = prov.allAttrs.some(a => a.expr && nodeReadsReason(a.expr, true))
              || prov.spreads.some(s => nodeReadsReason(s, true))
              || Boolean(childReasonContextFields.size > 0 && compReadsAnyCtx(provComp, childReasonContextFields))
            if (!provCarriesReason) continue
            for (const pCtx of providedSet) {
              if (pCtx === '__opaque__') {
                results.push({
                  label: `${prefix}<${prov.tag.getText()}> (opaque provider wrapper)`,
                  staticGates: [['atom', `<opaque provider wrapper ${prov.tag.getText()}>`, null]],
                  twoStep: null,
                })
              } else if (childReasonContextFields.get(pCtx) !== '*') {
                childReasonContextFields.set(pCtx, '*')
                wrapChanged = true
              }
            }
          }
        }

        // Class-level context-reader prop propagation (`R11 P0-2b`): passing
        // any context-reading hook/container as a prop/spread/child inside a
        // reason-carrying provider (`<Spy readCtx={useSafety} />`) taints that
        // prop and forces opaque `*` context taint into the child.
        let passesContextReaderProp = false
        if (childReasonContextFields.size > 0) {
          for (const attr of item.allAttrs) {
            if (attr.expr && collectContextReaderMention(attr.expr, localCtxState)) {
              reasonTaintedPropNames.add(attr.name)
              passesContextReaderProp = true
            }
          }
          if (item.childExprs.some(c => Boolean(collectContextReaderMention(c, localCtxState)))) {
            reasonTaintedPropNames.add('children')
            passesContextReaderProp = true
          }
          if (item.spreads.some(s => Boolean(collectContextReaderMention(s, localCtxState)))) {
            passesContextReaderProp = true
          }
          if (passesContextReaderProp) {
            for (const k of [...childReasonContextFields.keys()]) {
              childReasonContextFields.set(k, '*')
            }
          }
        }

        const childSym = ts.isIdentifier(item.tag) ? symbolAt(item.tag) : undefined
        const tagRootSym = tagRootSymbol(item.tag, refSymbol)
        const child = childSym && childComponents.get(childSym)
        const childCommitsSelf = child
          ? hasDirectNetworkSinkIn(child)
          : Boolean(tagRootSym && (fileNetworkFns.has(tagRootSym) || isUntrustedImportSymbol(tagRootSym)))
        const childReadsReasonCtx = Boolean(
          child && childReasonContextFields.size > 0
          && (passesContextReaderProp || compReadsAnyCtx(child, childReasonContextFields)))

        const carriesCommit = committingPropNames.size > 0 || hasCommittingSpread || childCommitsSelf
        const carriesReason = reasonTaintedPropNames.size > 0 || hasReasonSpread || childReadsReasonCtx
          || passesContextReaderProp || opaqueConsumerItems.has(item)

        if (child && carriesReason && compProvidedContexts.get(child)?.size > 0) {
          auditDescendantsOfReasonProvider(item)
        }

        if (!carriesCommit && !carriesReason) continue

        if (!child) {
          const propsDesc = carriesCommit
            ? ([...committingPropNames].join(',') || (childCommitsSelf ? 'network-sink' : '...spread'))
            : ([...reasonTaintedPropNames].join(',') || '...reason-spread')
          results.push({
            label: `${prefix}<${tagText} ${propsDesc}> (unreadable component)`,
            staticGates: [['atom', `<unreadable component ${tagText}>`, null]],
            twoStep: null,
          })
          continue
        }
        if (ctx.visited.has(child)) {
          throw new Error(`${filename}: recursive component <${tagText}> receives a committing or reason-derived prop`)
        }
        const nextVisited = new Set(ctx.visited)
        nextVisited.add(child)
        const childControls = analyzeComponent(child, {
          isRoot: false,
          committingPropNames,
          hasCommittingSpread,
          reasonTaintedPropNames,
          hasReasonSpread,
          reasonContextFields: childReasonContextFields,
          safeProps: item.safeProps,
          parentEvalCondition: evalCondition,
          parentEvalArgument: evalArgument,
          callerStaticGates: staticGatesForItem(item, null, true, false),
          prefix: `${prefix}${tagText}`,
          visited: nextVisited,
        })
        if (carriesCommit && childControls.length === 0) {
          results.push({
            label: `${prefix}<${tagText}> (no verifiable committing control)`,
            staticGates: [['atom', `<unverifiable component ${tagText}>`, null]],
            twoStep: null,
          })
        } else {
          results.push(...childControls)
        }
      }
    }

    return results
  }

  const acts = []
  const auditedActNodes = new Set()
  for (const [node, compInfo] of components) {
    const sentReasons = extractSentReasons(compInfo)
    const isAct = Boolean(compInfo.reason)
      || (sentReasons.length > 0 && (hasDirectNetworkSinkIn(compInfo) || componentHasDraftOrJsx(compInfo)))
    if (!isAct) continue
    auditedActNodes.add(node)
    const controls = analyzeComponent(compInfo, {
      isRoot: true,
      committingPropNames: new Set(),
      hasCommittingSpread: false,
      reasonTaintedPropNames: new Set(),
      hasReasonSpread: false,
      reasonContextFields: new Map(),
      safeProps: new Map(),
      parentEvalCondition: null,
      parentEvalArgument: null,
      callerStaticGates: [],
      prefix: '',
      visited: new Set([compInfo]),
    })
    acts.push([compInfo.name, sentReasons, controls])
  }

  // File-wide fail-closed sweep over EVERY node outside audited acts: closes
  // unregistered component shapes (class components, object-method components,
  // nested closures, factories) and unaudited network/reason payloads anywhere
  // else in an acting panel, while allowing benign UI state setters (`FP1`),
  // display-only objects (`FP16`), and non-reason `useDraft` POSTs (`FP7`).
  function sweepOutsideAuditedActs(n, inUnregisteredContainer, enclosingCompNode, containerHasDraft) {
    if (!n || isTypeOnlyNode(n) || auditedActNodes.has(n)) return
    let nextUnreg = inUnregisteredContainer
    let nextComp = enclosingCompNode
    let nextHasDraft = containerHasDraft
    if (components.has(n)) {
      nextComp = n
      nextHasDraft = subtreeHasJsxOrDraft(n).hasDraft
    } else if (ts.isClassDeclaration(n) || ts.isClassExpression(n)) {
      const info = subtreeHasJsxOrDraft(n)
      if (info.hasJsx || info.hasDraft) nextUnreg = true
      if (info.hasDraft) nextHasDraft = true
    } else if (ts.isObjectLiteralExpression(n) && !isOnAssignmentLhs(n)) {
      const info = subtreeHasJsxOrDraft(n)
      if (info.hasJsx || info.hasDraft) nextUnreg = true
      if (info.hasDraft) nextHasDraft = true
    }
    if (ts.isNewExpression(n)) {
      const callee = unwrapExpr(n.expression)
      if (callee && ((ts.isIdentifier(callee) && callee.text === 'XMLHttpRequest')
          || (ts.isPropertyAccessExpression(callee) && callee.name.text === 'XMLHttpRequest'))) {
        throw new Error(`${filename}: unaudited XMLHttpRequest outside audited act: ${n.getText().slice(0, 80)}`)
      }
    }
    if (ts.isCallExpression(n)) {
      const fetchRes = inspectFetchBody(n, {
        compNode: nextComp,
        allowParam: !nextUnreg,
        existingBodyParams: fileNetworkBodyParams,
        refSymbol,
        fileAssigned,
      })
      if (!fetchRes.ok) {
        throw new Error(`${filename}: unaudited fetch body outside audited act: ${n.getText().slice(0, 80)}`)
      }
      if (fetchRes.hasBody) {
        if (nextUnreg) {
          throw new Error(`${filename}: unaudited POST in unregistered component: ${n.getText().slice(0, 80)}`)
        }
        if (fetchRes.payloadArg) {
          const foundReasons = new Set()
          const compConsts = nextComp && components.get(nextComp)?.constants
          extractReasonsFromPayloadExpr(fetchRes.payloadArg, nextComp?.body ?? source, compConsts, null, foundReasons)
          if (foundReasons.size > 0) {
            throw new Error(`${filename}: unaudited reason payload posted outside audited act: ${n.getText().slice(0, 80)}`)
          }
        }
      }
      const calleeSym = receiverRootSymbol(n.expression, refSymbol)
      if (calleeSym && fileNetworkBodyParams.has(calleeSym) && (nextUnreg || nextComp)) {
        if (nextUnreg) {
          throw new Error(`${filename}: unaudited network call in unregistered component: ${n.getText().slice(0, 80)}`)
        }
        const compInfo = nextComp && components.get(nextComp)
        const allowParam = Boolean(compInfo && !compInfo.reason && !subtreeHasJsxOrDraft(nextComp).hasJsx && !nextHasDraft)
        const indices = fileNetworkBodyParams.get(calleeSym)
        const check = validateCallBodyIndices(n, indices, {
          compNode: nextComp,
          allowParam,
          allowInnerTransportParam: !nextHasDraft,
          existingBodyParams: fileNetworkBodyParams,
          refSymbol,
          fileAssigned,
        })
        if (!check.ok) {
          throw new Error(`${filename}: unaudited opaque payload outside audited act: ${n.getText().slice(0, 80)}`)
        }
        if (indices && indices !== 'opaque') {
          const foundReasons = new Set()
          for (const slot of indices) {
            const extracted = extractCallSlotExpr(n, slot)
            if (!extracted.ok) {
              throw new Error(`${filename}: unaudited opaque payload outside audited act: ${n.getText().slice(0, 80)}`)
            }
            extractReasonsFromPayloadExpr(extracted.expr, nextComp?.body ?? source, compInfo?.constants, null, foundReasons)
          }
          if (foundReasons.size > 0) {
            throw new Error(`${filename}: unaudited reason payload sent via network helper outside audited act: ${n.getText().slice(0, 80)}`)
          }
        }
      }
      if (nextComp && components.has(nextComp)) {
        const compInfo = components.get(nextComp)
        const propIndices = compTransportCallIndices(n, compInfo, buildCompTransportSymMap(compInfo))
        if (propIndices) {
          const check = validateCallBodyIndices(n, propIndices, {
            compNode: nextComp,
            allowParam: false,
            allowInnerTransportParam: !nextHasDraft,
            existingBodyParams: fileNetworkBodyParams,
            refSymbol,
            fileAssigned,
          })
          if (!check.ok) {
            throw new Error(`${filename}: unaudited opaque transport prop payload outside audited act: ${n.getText().slice(0, 80)}`)
          }
          if (propIndices !== 'opaque') {
            const foundReasons = new Set()
            for (const slot of propIndices) {
              const extracted = extractCallSlotExpr(n, slot)
              if (!extracted.ok) {
                throw new Error(`${filename}: unaudited opaque transport prop payload outside audited act: ${n.getText().slice(0, 80)}`)
              }
              extractReasonsFromPayloadExpr(extracted.expr, nextComp.body, compInfo.constants, null, foundReasons)
            }
            if (foundReasons.size > 0) {
              throw new Error(`${filename}: unaudited reason payload sent via transport prop outside audited act: ${n.getText().slice(0, 80)}`)
            }
          }
        }
      }
    }
    ts.forEachChild(n, child => sweepOutsideAuditedActs(child, nextUnreg, nextComp, nextHasDraft))
  }
  for (const stmt of source.statements) {
    sweepOutsideAuditedActs(stmt, false, null, false)
  }

  return acts
}

function auditHoldToSignModule(text) {
  const filename = 'holdToSign.ts'
  const source = ts.createSourceFile(filename, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS)
  const [diagnostic] = source.parseDiagnostics
  if (diagnostic) {
    const message = ts.flattenDiagnosticMessageText(diagnostic.messageText, '\n')
    return [`invalid TypeScript in ${filename}: ${message}`]
  }
  const findings = []

  function hasTopLevelOrDisjunct(expr, pred) {
    expr = unwrapExpr(expr)
    if (!expr) return false
    if (pred(expr)) return true
    if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.BarBarToken) {
      return hasTopLevelOrDisjunct(expr.left, pred) || hasTopLevelOrDisjunct(expr.right, pred)
    }
    return false
  }

  function isNotReadyRefExpr(expr) {
    expr = unwrapExpr(expr)
    if (!expr || !ts.isPrefixUnaryExpression(expr) || expr.operator !== ts.SyntaxKind.ExclamationToken) return false
    const inner = unwrapExpr(expr.operand)
    return Boolean(inner && ts.isPropertyAccessExpression(inner) && inner.name.text === 'current'
      && ts.isIdentifier(unwrapExpr(inner.expression)) && unwrapExpr(inner.expression).text === 'readyRef')
  }

  function isNotReadyVarExpr(expr) {
    expr = unwrapExpr(expr)
    if (!expr || !ts.isPrefixUnaryExpression(expr) || expr.operator !== ts.SyntaxKind.ExclamationToken) return false
    const inner = unwrapExpr(expr.operand)
    return Boolean(inner && ts.isIdentifier(inner) && inner.text === 'ready')
  }

  function exprMentionsCommitOrAssign(node) {
    let bad = false
    visitValue(node, sub => {
      if (bad) return false
      if (ts.isBinaryExpression(sub) && isAssignmentOperator(sub.operatorToken.kind)) {
        bad = true; return false
      }
      if (ts.isIdentifier(sub) && (sub.text === 'onCommit' || sub.text === 'onCommitRef')) {
        bad = true; return false
      }
    }, false)
    return bad
  }

  function isSafeEarlyReturnStmt(stmt) {
    if (ts.isReturnStatement(stmt)) {
      return !stmt.expression || !exprMentionsCommitOrAssign(stmt.expression)
    }
    if (ts.isExpressionStatement(stmt)) {
      const call = unwrapExpr(stmt.expression)
      if (!call || !ts.isCallExpression(call) || call.questionDotToken || call.arguments.length !== 0) {
        return false
      }
      const callee = unwrapExpr(call.expression)
      if (callee && ts.isIdentifier(callee) && callee.text === 'stopHold') return true
      if (callee && ts.isPropertyAccessExpression(callee) && callee.name.text === 'preventDefault'
          && ts.isIdentifier(unwrapExpr(callee.expression))) return true
      return false
    }
    return false
  }

  function stmtAlwaysSafeEarlyReturn(stmt) {
    if (ts.isReturnStatement(stmt)) return isSafeEarlyReturnStmt(stmt)
    if (ts.isBlock(stmt)) {
      if (stmt.statements.length === 0) return false
      const last = stmt.statements[stmt.statements.length - 1]
      if (!ts.isReturnStatement(last)) return false
      return stmt.statements.every(isSafeEarlyReturnStmt)
    }
    return false
  }

  function hasLeadingNotReadyRefGuard(fnBody) {
    if (!fnBody || !ts.isBlock(fnBody)) return false
    for (const stmt of fnBody.statements) {
      if (ts.isIfStatement(stmt) && !stmt.elseStatement
          && !exprMentionsCommitOrAssign(stmt.expression)
          && stmtAlwaysSafeEarlyReturn(stmt.thenStatement)) {
        if (hasTopLevelOrDisjunct(stmt.expression, isNotReadyRefExpr)) return true
        continue
      }
      // First non-guard statement reached without encountering a `!readyRef.current` early return.
      return false
    }
    return false
  }

  // Locate exported `useHoldToSignCeremony` and verify `useRef` is imported
  // strictly from `'react'` and never shadowed anywhere in the file.
  let hookFn = null
  let useRefImportedFromReact = false
  let useRefShadowed = false
  for (const stmt of source.statements) {
    if (ts.isImportDeclaration(stmt) && !stmt.importClause?.isTypeOnly
        && stmt.moduleSpecifier && ts.isStringLiteral(stmt.moduleSpecifier)
        && stmt.moduleSpecifier.text === 'react'
        && stmt.importClause?.namedBindings && ts.isNamedImports(stmt.importClause.namedBindings)) {
      for (const spec of stmt.importClause.namedBindings.elements) {
        if (!spec.isTypeOnly && (spec.propertyName ?? spec.name).text === 'useRef' && spec.name.text === 'useRef') {
          useRefImportedFromReact = true
        }
      }
    }
    if (ts.isFunctionDeclaration(stmt) && stmt.name?.text === 'useHoldToSignCeremony' && stmt.body) {
      const isExported = Boolean(stmt.modifiers?.some(m => m.kind === ts.SyntaxKind.ExportKeyword))
      if (isExported) hookFn = stmt
    }
  }
  visitValue(source, n => {
    if (ts.isVariableDeclaration(n) || ts.isFunctionDeclaration(n) || ts.isClassDeclaration(n)
        || ts.isParameter(n) || ts.isBindingElement(n)) {
      if (n.name && ts.isIdentifier(n.name) && n.name.text === 'useRef') {
        useRefShadowed = true
      }
    }
  }, false)
  if (!useRefImportedFromReact || useRefShadowed) {
    findings.push('holdToSign.ts must import useRef from react with no local shadowing')
  }
  if (!hookFn) {
    return ['holdToSign.ts does not export function useHoldToSignCeremony']
  }

  const optionsParam = hookFn.parameters[0]
  if (!optionsParam || !ts.isIdentifier(optionsParam.name) || optionsParam.initializer) {
    findings.push('useHoldToSignCeremony must take a non-defaulted identifier `options` parameter')
  }
  const optionsParamName = optionsParam && ts.isIdentifier(optionsParam.name) ? optionsParam.name.text : 'options'

  // 1. Verify `ready` is bound strictly ONCE from `options` (no `const ready = true`,
  //    no default value, no shadowing, no reassignment, no string/computed keys,
  //    no `...rest`) and `readyRef` is initialized with `useRef(ready)` and
  //    synced via `readyRef.current = ready` BEFORE any `return` statement with
  //    ZERO other writes.
  let readyDecls = 0
  let readyBoundFromOptions = false
  let readyRefDecls = 0
  let readyRefInitOk = false
  let readyRefSyncAssignNode = null
  let optionsBadDestructure = false
  let onCommitBoundFromOptionsNode = null
  let onCommitRefInitArgNode = null
  let onCommitRefSyncAssignNode = null
  let seenTopReturn = false

  function stmtContainsDirectReturn(n) {
    let hit = false
    function walk(cur) {
      if (!cur || hit || isTypeOnlyNode(cur)) return
      if (ts.isFunctionDeclaration(cur) || ts.isFunctionExpression(cur) || ts.isArrowFunction(cur)) return
      if (ts.isReturnStatement(cur)) { hit = true; return }
      ts.forEachChild(cur, walk)
    }
    walk(n)
    return hit
  }

  for (const stmt of hookFn.body.statements) {
    if (stmtContainsDirectReturn(stmt)) {
      seenTopReturn = true
    }
    if (ts.isVariableStatement(stmt) && (stmt.declarationList.flags & ts.NodeFlags.Const)) {
      for (const decl of stmt.declarationList.declarations) {
        const init = decl.initializer ? unwrapExpr(decl.initializer) : null
        if (ts.isObjectBindingPattern(decl.name) && init && ts.isIdentifier(init) && init.text === optionsParamName) {
          for (const el of decl.name.elements) {
            if (el.dotDotDotToken) { optionsBadDestructure = true; continue }
            const prop = el.propertyName ?? el.name
            if (!ts.isIdentifier(prop) || !ts.isIdentifier(el.name)) {
              optionsBadDestructure = true
              continue
            }
            if (!el.initializer) {
              if (prop.text === 'ready' && el.name.text === 'ready' && !seenTopReturn) {
                readyBoundFromOptions = true
              }
              if (prop.text === 'onCommit' && el.name.text === 'onCommit' && !seenTopReturn) {
                onCommitBoundFromOptionsNode = el.name
              }
            }
          }
        } else if (ts.isIdentifier(decl.name) && decl.name.text === 'ready' && init && !seenTopReturn) {
          if (ts.isPropertyAccessExpression(init) && !init.questionDotToken
              && init.name.text === 'ready'
              && ts.isIdentifier(unwrapExpr(init.expression))
              && unwrapExpr(init.expression).text === optionsParamName) {
            readyBoundFromOptions = true
          }
        } else if (ts.isIdentifier(decl.name) && decl.name.text === 'readyRef' && init && !seenTopReturn
            && ts.isCallExpression(init) && !init.questionDotToken
            && ts.isIdentifier(unwrapExpr(init.expression)) && unwrapExpr(init.expression).text === 'useRef'
            && init.arguments.length === 1 && !ts.isSpreadElement(init.arguments[0])) {
          const arg = unwrapExpr(init.arguments[0])
          if (arg && ts.isIdentifier(arg) && arg.text === 'ready') {
            readyRefInitOk = true
          }
        } else if (ts.isIdentifier(decl.name) && decl.name.text === 'onCommitRef' && init && !seenTopReturn
            && ts.isCallExpression(init) && !init.questionDotToken
            && ts.isIdentifier(unwrapExpr(init.expression)) && unwrapExpr(init.expression).text === 'useRef'
            && init.arguments.length === 1 && !ts.isSpreadElement(init.arguments[0])) {
          const arg = unwrapExpr(init.arguments[0])
          if (arg && ts.isIdentifier(arg) && arg.text === 'onCommit') {
            onCommitRefInitArgNode = arg
          }
        }
      }
    } else if (ts.isExpressionStatement(stmt) && !seenTopReturn) {
      const expr = unwrapExpr(stmt.expression)
      if (expr && ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
        const lhs = unwrapExpr(expr.left)
        const rhs = unwrapExpr(expr.right)
        if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
            && ts.isIdentifier(unwrapExpr(lhs.expression)) && unwrapExpr(lhs.expression).text === 'readyRef'
            && rhs && ts.isIdentifier(rhs) && rhs.text === 'ready') {
          readyRefSyncAssignNode = expr
        }
        if (lhs && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
            && ts.isIdentifier(unwrapExpr(lhs.expression)) && unwrapExpr(lhs.expression).text === 'onCommitRef'
            && rhs && ts.isIdentifier(rhs) && rhs.text === 'onCommit') {
          onCommitRefSyncAssignNode = expr
        }
      }
    }
  }

  let syncedReadyRef = false
  let badReadyWrite = false
  visitValue(hookFn.body, n => {
    if (ts.isVariableDeclaration(n) || ts.isBindingElement(n) || ts.isParameter(n) || ts.isFunctionDeclaration(n)) {
      if (n.name && ts.isIdentifier(n.name)) {
        if (n.name.text === 'ready') readyDecls += 1
        if (n.name.text === 'readyRef') readyRefDecls += 1
      }
    }
    if (ts.isBinaryExpression(n) && isAssignmentOperator(n.operatorToken.kind)) {
      const lhs = unwrapExpr(n.left)
      if (lhs && ts.isIdentifier(lhs) && (lhs.text === 'ready' || lhs.text === 'readyRef' || lhs.text === optionsParamName)) {
        badReadyWrite = true
      }
      if (lhs && (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))) {
        const base = unwrapExpr(lhs.expression)
        if (base && ts.isIdentifier(base) && base.text === optionsParamName) {
          badReadyWrite = true
        }
        if (base && ts.isIdentifier(base) && base.text === 'readyRef') {
          const rhs = unwrapExpr(n.right)
          const isExactSync = n === readyRefSyncAssignNode
            && ts.isPropertyAccessExpression(lhs) && lhs.name.text === 'current'
            && n.operatorToken.kind === ts.SyntaxKind.EqualsToken
            && rhs && ts.isIdentifier(rhs) && rhs.text === 'ready'
          if (isExactSync) {
            syncedReadyRef = true
          } else {
            badReadyWrite = true
          }
        }
      }
    }
    // Strict value-reference whitelist for `readyRef` (blocks `Object.assign(readyRef, ...)`,
    // `const r = readyRef; r.current = true`, bracket access, etc.).
    if (ts.isIdentifier(n) && n.text === 'readyRef' && isValueReadIdentifier(n)) {
      const p = n.parent
      const isAllowedSyncLhs = Boolean(readyRefSyncAssignNode
        && p && ts.isPropertyAccessExpression(p) && !p.questionDotToken
        && p.expression === n && p.name.text === 'current'
        && p.parent === readyRefSyncAssignNode && readyRefSyncAssignNode.left === p)
      const isAllowedCurrentRead = Boolean(
        p && ts.isPropertyAccessExpression(p) && !p.questionDotToken
        && p.expression === n && p.name.text === 'current'
        && !isOnAssignmentLhs(p)
        && !(p.parent && (ts.isDeleteExpression(p.parent)
            || ((ts.isPrefixUnaryExpression(p.parent) || ts.isPostfixUnaryExpression(p.parent))
                && (p.parent.operator === ts.SyntaxKind.PlusPlusToken
                    || p.parent.operator === ts.SyntaxKind.MinusMinusToken))))
      )
      if (!isAllowedSyncLhs && !isAllowedCurrentRead) {
        badReadyWrite = true
      }
    }
    // Reject passing `options` as an argument to any call (blocks `Object.assign(options, ...)`),
    // or aliasing `options` outside direct destructuring / non-LHS property read.
    if (ts.isIdentifier(n) && n.text === optionsParamName && isValueReadIdentifier(n)) {
      const p = n.parent
      const isDirectPropRead = Boolean(p && ts.isPropertyAccessExpression(p) && p.expression === n && !isOnAssignmentLhs(p))
      const isDirectConstDestructure = Boolean(
        p && ts.isVariableDeclaration(p) && p.initializer === n
        && ts.isObjectBindingPattern(p.name)
        && p.parent && ts.isVariableDeclarationList(p.parent)
        && Boolean(p.parent.flags & ts.NodeFlags.Const)
      )
      if (!isDirectPropRead && !isDirectConstDestructure) {
        badReadyWrite = true
      }
    }
  }, false)
  if (!readyBoundFromOptions || optionsBadDestructure || readyDecls !== 1 || !readyRefInitOk || readyRefDecls !== 1 || !readyRefSyncAssignNode || !syncedReadyRef || badReadyWrite) {
    findings.push('useHoldToSignCeremony must bind `ready` strictly once from `options` and sync `readyRef.current = ready` before return with no shadowing or extra writes')
  }

  // 2. Audit EVERY value reference to `onCommit` or `onCommitRef` anywhere in the
  //    entire file (closing aliases `const fn = onCommitRef.current`, bracket access
  //    `onCommitRef['current']()`, string/computed destructuring `{'onCommit': s}`,
  //    `{['onCommit']: s}`, `.call`/`.apply`, `options.onCommit()`, and
  //    calls inside `!readyRef.current` branches).
  let commitCallCount = 0
  function walkForCommitRefs(n, enclosingFnBody) {
    if (!n || isTypeOnlyNode(n)) return
    let nextBody = enclosingFnBody
    if ((ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) && n.body) {
      nextBody = n.body
    }
    if (ts.isBindingElement(n) && n.propertyName) {
      const propKey = ts.isIdentifier(n.propertyName) ? n.propertyName.text : literalStringValue(n.propertyName)
      if (propKey === 'onCommit' || propKey === 'onCommitRef'
          || (ts.isComputedPropertyName(n.propertyName) && propKey === null)) {
        if (!(n.name === onCommitBoundFromOptionsNode && ts.isIdentifier(n.propertyName))) {
          findings.push(`unauthorized destructured onCommit/computed binding: ${n.getText().slice(0, 80)}`)
        }
      }
    }
    if (ts.isIdentifier(n) && (n.text === 'onCommit' || n.text === 'onCommitRef')) {
      const p = n.parent
      const isDeclName = Boolean(p && (
        ((ts.isVariableDeclaration(p) || ts.isPropertySignature(p)
          || ts.isPropertyAssignment(p) || ts.isMethodSignature(p)) && p.name === n)
        || (ts.isBindingElement(p) && p.name === onCommitBoundFromOptionsNode && (p.name === n || p.propertyName === n))
      ))
      if (!isDeclName) {
        const isAllowedInitArg = n === onCommitRefInitArgNode
        const isAllowedSyncLhs = Boolean(onCommitRefSyncAssignNode
          && p && ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'current'
          && p.parent === onCommitRefSyncAssignNode && onCommitRefSyncAssignNode.left === p)
        const isAllowedSyncRhs = Boolean(onCommitRefSyncAssignNode && onCommitRefSyncAssignNode.right === n)
        const isAllowedDirectCall = Boolean(
          n.text === 'onCommitRef'
          && p && ts.isPropertyAccessExpression(p) && !p.questionDotToken
          && p.expression === n && p.name.text === 'current'
          && p.parent && ts.isCallExpression(p.parent) && !p.parent.questionDotToken
          && p.parent.expression === p
        )
        if (isAllowedDirectCall) {
          commitCallCount += 1
          if (!hasLeadingNotReadyRefGuard(enclosingFnBody)) {
            findings.push(`unguarded onCommitRef.current() call: ${p.parent.getText()}`)
          }
        } else if (!isAllowedInitArg && !isAllowedSyncLhs && !isAllowedSyncRhs) {
          findings.push(`unauthorized onCommit/onCommitRef reference: ${(p ?? n).getText().slice(0, 80)}`)
        }
      }
    } else if (ts.isElementAccessExpression(n) && literalStringValue(n.argumentExpression) === 'onCommit') {
      findings.push(`unauthorized computed onCommit access: ${n.getText().slice(0, 80)}`)
    }
    ts.forEachChild(n, child => walkForCommitRefs(child, nextBody))
  }
  walkForCommitRefs(source, null)
  if (!onCommitBoundFromOptionsNode || !onCommitRefInitArgNode || !onCommitRefSyncAssignNode) {
    findings.push('useHoldToSignCeremony must bind `onCommit` from `options` and sync `onCommitRef.current = onCommit`')
  }
  if (commitCallCount === 0) {
    findings.push('holdToSign.ts contains no audited onCommitRef.current() invocation')
  }

  // 3. Verify ceremony callbacks (`executeCommit`, `onHoldComplete`, `startHold`,
  //    `openStep`, `confirmCommit`) and button prop literals (`holdButtonProps`,
  //    `confirmButtonProps`) with ZERO spreads, ZERO duplicate keys, ZERO mutations.
  const checkedCallbacks = new Map([
    ['executeCommit', false],
    ['onHoldComplete', false],
    ['startHold', false],
    ['openStep', false],
    ['confirmCommit', false],
  ])
  const checkedPropObjects = new Map([
    ['holdButtonProps', false],
    ['confirmButtonProps', false],
  ])
  let checkedHoldClick = false

  function extractCallbackBody(init) {
    init = unwrapExpr(init)
    if (!init) return null
    if (ts.isCallExpression(init) && ts.isIdentifier(unwrapExpr(init.expression))
        && unwrapExpr(init.expression).text === 'useCallback' && init.arguments.length >= 1) {
      init = unwrapExpr(init.arguments[0])
    }
    if (init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init))) return init.body
    return null
  }

  for (const stmt of hookFn.body.statements) {
    if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
    for (const decl of stmt.declarationList.declarations) {
      if (!ts.isIdentifier(decl.name) || !decl.initializer) continue
      const name = decl.name.text
      if (checkedCallbacks.has(name)) {
        const body = extractCallbackBody(decl.initializer)
        if (!hasLeadingNotReadyRefGuard(body)) {
          findings.push(`${name} lacks a leading !readyRef.current early-return guard`)
        }
        checkedCallbacks.set(name, true)
      }
      if (checkedPropObjects.has(name)) {
        const obj = unwrapExpr(decl.initializer)
        if (!obj || !ts.isObjectLiteralExpression(obj)) {
          findings.push(`${name} is not an object literal`)
          continue
        }
        const seenPropKeys = new Set()
        let foundDisabled = false
        for (const prop of obj.properties) {
          if (ts.isSpreadAssignment(prop) || ts.isGetAccessorDeclaration(prop) || ts.isSetAccessorDeclaration(prop)) {
            findings.push(`${name} must not contain spreads or accessors (${prop.getText().slice(0, 60)})`)
            continue
          }
          if (!(ts.isPropertyAssignment(prop) || ts.isShorthandPropertyAssignment(prop))
              || !ts.isIdentifier(prop.name)) {
            findings.push(`${name} contains non-identifier property (${prop.getText().slice(0, 60)})`)
            continue
          }
          const key = prop.name.text
          if (seenPropKeys.has(key)) {
            findings.push(`${name} declares duplicate key ${key}`)
            continue
          }
          seenPropKeys.add(key)
          if (key === 'disabled') {
            foundDisabled = true
            const valExpr = ts.isPropertyAssignment(prop) ? prop.initializer : prop.name
            if (!hasTopLevelOrDisjunct(valExpr, isNotReadyVarExpr)) {
              findings.push(`${name}.disabled (${valExpr.getText()}) does not enforce !ready`)
            }
          }
          if (name === 'holdButtonProps' && key === 'onClick' && ts.isPropertyAssignment(prop)) {
            checkedHoldClick = true
            const body = extractCallbackBody(prop.initializer)
            if (!hasLeadingNotReadyRefGuard(body)) {
              findings.push('holdButtonProps.onClick lacks a leading !readyRef.current early-return guard')
            }
          }
        }
        if (!foundDisabled) {
          findings.push(`${name} does not declare a disabled property gated on !ready`)
        }
        checkedPropObjects.set(name, true)
      }
    }
  }
  for (const [name, seen] of checkedCallbacks) {
    if (!seen) findings.push(`missing expected ceremony callback ${name} in useHoldToSignCeremony`)
  }
  for (const [name, seen] of checkedPropObjects) {
    if (!seen) findings.push(`missing expected prop builder ${name} in useHoldToSignCeremony`)
  }
  if (!checkedHoldClick) {
    findings.push('missing holdButtonProps.onClick in useHoldToSignCeremony')
  }

  // 4. Verify every direct `return` statement of `useHoldToSignCeremony` returns
  //    a plain object literal exposing the exact audited `holdButtonProps` and
  //    `confirmButtonProps` identifiers with ZERO spreads or duplicate keys,
  //    and refuse ANY other value reference to `holdButtonProps` /
  //    `confirmButtonProps` (closing `Object.assign`, `Reflect.set`, `delete`,
  //    aliasing, and direct property mutation).
  let directReturnCount = 0
  const allowedPropReturnNodes = new Set()
  function checkDirectReturns(n) {
    if (!n || isTypeOnlyNode(n)) return
    if (ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n)) return
    if (ts.isReturnStatement(n)) {
      directReturnCount += 1
      const retObj = n.expression ? unwrapExpr(n.expression) : null
      if (!retObj || !ts.isObjectLiteralExpression(retObj)) {
        findings.push('useHoldToSignCeremony return must be a plain object literal')
        return
      }
      const retKeys = new Map()
      for (const prop of retObj.properties) {
        if (ts.isSpreadAssignment(prop) || ts.isGetAccessorDeclaration(prop) || ts.isSetAccessorDeclaration(prop)) {
          findings.push(`useHoldToSignCeremony return must not spread or use accessors (${prop.getText().slice(0, 60)})`)
          continue
        }
        if (ts.isShorthandPropertyAssignment(prop)) {
          const k = prop.name.text
          if (retKeys.has(k)) findings.push(`duplicate return key ${k}`)
          retKeys.set(k, prop.name)
        } else if (ts.isPropertyAssignment(prop) && ts.isIdentifier(prop.name)) {
          const k = prop.name.text
          if (retKeys.has(k)) findings.push(`duplicate return key ${k}`)
          retKeys.set(k, unwrapExpr(prop.initializer))
        } else {
          findings.push(`non-identifier return property (${prop.getText().slice(0, 60)})`)
        }
      }
      for (const reqKey of ['holdButtonProps', 'confirmButtonProps']) {
        const val = retKeys.get(reqKey)
        if (!val || !ts.isIdentifier(val) || val.text !== reqKey) {
          findings.push(`useHoldToSignCeremony return must expose audited ${reqKey} directly`)
        } else {
          allowedPropReturnNodes.add(val)
        }
      }
      return
    }
    ts.forEachChild(n, checkDirectReturns)
  }
  for (const stmt of hookFn.body.statements) checkDirectReturns(stmt)
  if (directReturnCount === 0) {
    findings.push('useHoldToSignCeremony has no direct return statement')
  }

  visitValue(hookFn.body, n => {
    if (ts.isIdentifier(n) && checkedPropObjects.has(n.text) && isValueReadIdentifier(n)
        && !allowedPropReturnNodes.has(n)) {
      findings.push(`unauthorized reference to ${n.text}: ${(n.parent ?? n).getText().slice(0, 60)}`)
    }
  }, false)

  return findings
}

const readline = require('node:readline')
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity })
rl.on('line', line => {
  if (!line) return
  try {
    const sources = JSON.parse(line)
    if (Object.prototype.hasOwnProperty.call(sources, '__audit_hold_to_sign__')) {
      const findings = auditHoldToSignModule(sources.__audit_hold_to_sign__)
      process.stdout.write(JSON.stringify({ holdToSignFindings: findings }) + '\n')
      return
    }
    const panels = Object.fromEntries(Object.entries(sources).map(([name, text]) => [name, panelArming(name, text)]))
    process.stdout.write(JSON.stringify({ panels }) + '\n')
  } catch (error) {
    process.stdout.write(JSON.stringify({ error: error.message }) + '\n')
  }
})
"""

_NODE_WORKER: subprocess.Popen | None = None
_NODE_WORKER_BIN: str | None = None
_NODE_WORKER_SCRIPT: str | None = None


def _unlink_node_worker_script(path: str | None) -> None:
    if path is None:
        return
    try:
        os.unlink(path)
    except OSError:
        pass


def _close_node_worker() -> None:
    global _NODE_WORKER, _NODE_WORKER_BIN, _NODE_WORKER_SCRIPT
    proc = _NODE_WORKER
    script_path = _NODE_WORKER_SCRIPT
    _NODE_WORKER = None
    _NODE_WORKER_BIN = None
    _NODE_WORKER_SCRIPT = None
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
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                pass
    finally:
        _unlink_node_worker_script(script_path)


atexit.register(_close_node_worker)


def read_panel_arming(sources):
    """Read each complete panel with the TypeScript package installed by npm ci."""
    global _NODE_WORKER, _NODE_WORKER_BIN, _NODE_WORKER_SCRIPT
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node is required to parse the console reason gate")
    if _NODE_WORKER is None or _NODE_WORKER.poll() is not None or _NODE_WORKER_BIN != node:
        _close_node_worker()
        script_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".cjs", prefix="reason-visible-",
                delete=False, encoding="utf-8",
            ) as tf:
                tf.write(_READ_ARMING_EXPRESSIONS)
                script_path = tf.name
            _NODE_WORKER = subprocess.Popen(
                [node, script_path], cwd=_CONSOLE_WEB,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8", bufsize=1,
            )
            _NODE_WORKER_BIN = node
            _NODE_WORKER_SCRIPT = script_path
        except OSError as exc:
            _unlink_node_worker_script(script_path)
            raise RuntimeError(f"Could not run the console reason parser: {exc}") from exc
    proc = _NODE_WORKER
    assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None
    try:
        proc.stdin.write(json.dumps(sources) + "\n")
        proc.stdin.flush()
        ready, _, _ = select.select([proc.stdout], [], [], 60.0)
        if not ready:
            _close_node_worker()
            raise RuntimeError("Could not run the console reason parser: timed out")
        line = proc.stdout.readline()
        if not line:
            err = proc.stderr.read()
            _close_node_worker()
            raise RuntimeError(f"Could not run the console reason parser: {err}")
    except OSError as exc:
        _close_node_worker()
        raise RuntimeError(f"Could not run the console reason parser: {exc}") from exc
    answer = json.loads(line)
    if "error" in answer:
        raise ValueError(answer["error"])
    if "holdToSignFindings" in answer:
        return answer["holdToSignFindings"]
    return answer["panels"]


def audit_hold_to_sign_module(text: str) -> list[str]:
    """Audit `web/src/console/holdToSign.ts` via the TypeScript AST worker to
    prove EVERY `onCommit` invocation and button `disabled` prop gates on
    `ready`."""
    return read_panel_arming({"__audit_hold_to_sign__": text})


def _disjuncts(node, negate: bool = False) -> list[list[tuple[bool, str, str | None]]]:
    """`node` in DNF: a list of conjunctions, each a list of
    `(is_positive, atom text, predicate argument)`. `negate` pushes `!` inward (De Morgan)."""
    kind = node[0]
    if kind == "atom":
        return [[(not negate, node[1], node[2])]]
    if kind == "unreadable":
        raise ValueError(f"unreadable use of the shared predicate in {node[1]}")
    if kind == "!":
        return _disjuncts(node[1], not negate)
    if kind == "?:":
        _, c, yes, no = node
        return _disjuncts(("||", ("&&", c, yes), ("&&", ("!", c), no)), negate)
    if kind not in {"&&", "||"}:
        raise ValueError(f"unknown arming expression node {kind!r}")
    left, right = _disjuncts(node[1], negate), _disjuncts(node[2], negate)
    out = ([x + y for x in left for y in right]
           if (kind == "&&") != negate else left + right)
    if len(out) > 64:
        raise ValueError("this arming expression has more than 64 disjuncts; "
                         "this guard will not report an opinion it cannot "
                         "compute")
    return out


def ungated(tree, reason: str) -> list[str]:
    """Disjuncts that can arm without the predicate on the posted reason."""
    bad = []
    for conj in _disjuncts(tree):
        if not any(positive and argument == reason for positive, _, argument in conj):
            bad.append(" && ".join(("" if positive else "!") + atom
                                   for positive, atom, _ in conj))
    return bad


def _conjunctive_gates_pass(trees, reason: str) -> tuple[bool, list[str]]:
    """Every `unreadable` predicate use still raises ValueError; otherwise a
    conjunction of gates is gated on `reason` iff at least one factor has no
    ungated disjuncts (by distributivity of DNF)."""
    if not trees:
        return False, ["<no gate>"]
    best_bad: list[str] = []
    passed = False
    for tree in trees:
        bad = ungated(tree, reason)
        if not bad:
            passed = True
        elif not best_bad:
            best_bad = bad
    return passed, ([] if passed else (best_bad or ["<no gate>"]))


def _control_ungated(control: dict, reason: str) -> list[str]:
    """Return ungated disjuncts for `control`, or [] if every path through
    `control` is armed only through the visible-character gate on `reason`."""
    static_ok, static_bad = _conjunctive_gates_pass(control["staticGates"], reason)
    if static_ok:
        return []
    two_step = control.get("twoStep")
    if two_step:
        for proof_clauses in two_step:
            if not proof_clauses:
                continue
            all_ok = True
            for gate_list in proof_clauses:
                ok, _bad = _conjunctive_gates_pass(gate_list, reason)
                if not ok:
                    all_ok = False
            if all_ok:
                return []
    return static_bad or ["<no gate>"]


#: **WHAT THE ACT PUTS ON THE WIRE AS ITS `reason`** is now extracted directly
#: from the TypeScript AST by `extractSentReasons` inside
#: `_READ_ARMING_EXPRESSIONS`, keyed by `ts.Symbol` so comments, TS type
#: annotations (`{ reason: string }`), quoted JSON keys (`{"reason": ...}`),
#: template-literal JSON, and shadowed local bindings are all handled
#: accurately without a scope-blind regex.


#: **THE REASON MAY BE TESTED ONLY THROUGH THE PREDICATE.** Any of these on
#: the reason binding is a second, private spelling of the law the server
#: keeps — which is how the two halves drifted in the first place.
#: `(?<![\w.$])` is load-bearing: `posture.reason && …` on the shell is a
#: READ of the send-posture's stored reason for rendering, not a test of the
#: operator's own binding, and a bare `\breason` matches inside it.
_R = r"(?<![\w.$])reason\b"
_OTHER_TEST = re.compile(
    r"(?:!\s*" + _R
    + r"|" + _R + r"\s*(?:\.length|\.trim|\.replace|\?\.|===|!==|==|!=|\?)"
    + r"|\bBoolean\s*\(\s*reason\s*\)"
    + r"|" + _R + r"\s*(?:&&|\|\|))")


class ConsoleGateIsShared(unittest.TestCase):
    """The console's button must not arm where the server would refuse.

    A per-panel `reason.trim()` is how the two halves drifted in the first
    place, so the class edit is pinned STRUCTURALLY: no acting panel may
    grow its own spelling of this law back.
    """

    def test_no_panel_gates_on_trim(self):
        """**THE LEXICAL BELT, AND ITS LIMITS ARE THE POINT OF THIS
        DOCSTRING.** It forbids ONE SPELLING — the substring
        `reason.trim()` — and one spelling is not the law.

        Driven 2026-08-30, one file, one run, one spelling apart: a new
        acting panel arming on `reason.trim().length > 0` is caught here;
        the SAME panel arming on `reason.length > 0` gave `Ran 2 tests ·
        OK`, armed on a reason the server refuses. That is what a denylist
        of known-bad spellings buys, and `reason.ts` already wrote the
        sentence this deserves about its own predicate: *"Not a denylist of
        known-bad characters — a denylist is only as current as whoever
        last remembered to extend it."*

        **SO THE LAW MOVED TO THE ARMING SITE**, one test down, where it is
        an ALLOWLIST — every `const ready = …` must ROUTE THROUGH the shared
        predicate, whatever the hand reaching for it would have spelled.
        This check stays as the belt for a gate written OUTSIDE a `ready`
        binding, and it stays scoped to the one spelling that actually
        happened in this repo rather than growing into a spelling census
        that would need extending forever.

        **AND IT SCANS COMMENTS.** `read_text()` is the whole file, so this
        can be triggered by PROSE — a comment quoting the defect reds — and
        evaded by code that spells it any other way. Test files are exempt
        BY NAME for exactly that reason: the witnesses quote
        `reason.trim()` to pin the defect they exist for, and a guard that
        forbade naming it would push the documentation out of the repo to
        stay green. What may not carry it is a SURFACE.
        """
        web = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"
        offenders = [str(p.relative_to(web)) for p in web.rglob("*.tsx")
                     if not p.name.endswith(".test.tsx")
                     and "reason.trim()" in p.read_text()]
        self.assertEqual(offenders, [])

    def test_the_REASON_is_never_TESTED_except_through_the_predicate(self):
        """**THE PROPERTY TOOTH, LEG ONE — and it is keyed on the REASON,
        not on any binding name.**

        The law is not *"do not spell it `trim`"* and it is not *"the line
        beginning `const ready` must contain the predicate"*. It is: **the
        console decides whether this reason may be sent by asking the ONE
        question the server asks, and by asking no other.** So this reads
        every acting panel whole — comments, strings and template literals
        blanked by the shared lexer — and refuses any OTHER test of the
        reason binding at all.

        That is what kills the door's escape a substring check could never
        see: `const ready = hasVisibleCharacter(note) || reason.length > 0`
        CONTAINS the predicate and arms on an EMPTY reason. `reason.length`
        is here regardless of what surrounds it, and regardless of what the
        binding it feeds is called.
        """
        for panel in acting_panels():
            code = _mask_noncode(_panel_source(panel))
            for m in _OTHER_TEST.finditer(code):
                line = code[:m.start()].count("\n") + 1
                with self.subTest(panel=panel, line=line):
                    self.fail(
                        f"{panel}:{line} tests the operator's reason with "
                        f"{m.group(0).strip()!r} instead of "
                        "`hasVisibleCharacter(reason)`. Every private "
                        "spelling of this law is a second law that can "
                        "disagree with the server's — U+200B passes "
                        "`.length > 0`, `.trim()`, `!reason` and `reason "
                        "!== ''` alike, and the server refuses it. Ask the "
                        "shared predicate, or do not ask")

    def test_every_control_that_ARMS_an_act_routes_through_the_gate(self):
        """Every control that can commit a reason-collecting act must be gated.

        TypeScript reads every control (including `<form>`, custom components,
        and same-file hold components) that can invoke an act's commit path,
        refuses reassigned or defaulted hold props (#1192), and requires EVERY
        committing control — not merely at least one — to be armed only when
        every posted reason satisfies `hasVisibleCharacter(...)` (#1193).
        """
        sources = {panel: _panel_source(panel) for panel in acting_panels()}
        parsed = read_panel_arming(sources)
        for panel in sources:
            acts = 0
            for name, sent_list, controls in parsed[panel]:
                acts += 1
                sent = set(sent_list)
                with self.subTest(panel=panel, act=name):
                    self.assertTrue(
                        sent,
                        f"{panel}::{name} collects an operator's typed "
                        "reason and this guard cannot see it go anywhere: "
                        "no object literal in the act carries a `reason` "
                        "property. Either the act sends no reason, or it "
                        "sends one in a shape this tooth cannot read — and "
                        "it will not certify a gate whose subject it cannot "
                        "name")
                    self.assertTrue(
                        controls,
                        f"{panel}::{name} posts {sorted(sent)} as its reason "
                        "and is NOT gated: this guard found no committing "
                        "control in the act at all, so it will not certify "
                        "an act whose commit trigger it cannot read")
                    # **`all` over EVERY reachable reason AND EVERY committing control.**
                    # Every reason reachable from a committing control's path
                    # must be gated on that control (and controls whose path
                    # cannot be resolved to verified plain-payload calls gate
                    # ALL posted reasons of the act). Every posted reason must
                    # also be covered by at least one audited control (#1193, `[P0]`).
                    failures = []
                    covered_reasons = set()
                    for ctrl in controls:
                        ctrl_reasons = ctrl.get("reasons")
                        req_reasons = (
                            sorted(sent) if ctrl_reasons is None
                            else sorted(set(ctrl_reasons))
                        )
                        covered_reasons.update(req_reasons)
                        for r in req_reasons:
                            bad = _control_ungated(ctrl, r)
                            if bad:
                                failures.append(
                                    f"reason {r!r} on {ctrl['label']!r} "
                                    f"— ungated: {bad}")
                    for r in sorted(sent - covered_reasons):
                        failures.append(
                            f"reason {r!r} has no verifiable committing control")
                    self.assertEqual(
                        failures, [],
                        f"{panel}::{name} posts {sorted(sent)} as its "
                        "reason and at least one committing control is NOT "
                        "gated: " + " | ".join(failures)
                        + ". Every control that can commit this act must arm "
                        "only when every posted reason is visible (and no "
                        "hold component prop or gate binding may be "
                        "reassigned). The server refuses a reason with no "
                        "visible character. A predicate applied to some OTHER "
                        "binding, or sitting beside an unguarded `||`, or "
                        "reachable only down one arm of a ternary, or bypassed "
                        "by a second control, is not a gate — it is a control "
                        "that arms where the server refuses, which is the "
                        "drift this whole module exists for")
            # Require evidence from each panel in the acting-panel census.
            with self.subTest(panel=panel):
                self.assertTrue(
                    acts,
                    f"{panel} is a declared acting panel and this scan found "
                    "no act in it at all — no block carrying the house's "
                    "reason-state marker. Either the reader has gone "
                    "blind to how this file is written, or the panel stopped "
                    "collecting a reason and its name must leave ACT_PANELS "
                    "in the same commit. Silence here is the whole defect: "
                    "every assertion above is made INSIDE this loop")

    def test_every_acting_panel_imports_the_shared_gate(self):
        """Check the shared import spelling across the acting-panel census.

        The arming test resolves the actual callee to the named import from
        './reason'. These text checks also run across all declared panels.
        """
        for panel in acting_panels():
            with self.subTest(panel):
                text = _panel_source(panel)
                self.assertIn("hasVisibleCharacter", text)
                self.assertIn("from './reason'", text)

    def test_holdToSign_module_gates_every_commit_and_button_disabled_on_ready(self):
        """Direct AST audit of `web/src/console/holdToSign.ts`: acting panels
        that adopt `useHoldToSignCeremony` rely on this shared module gating
        EVERY `onCommit` invocation and BOTH button `disabled` props on `ready`."""
        hold_src = (_CONSOLE_WEB / "src" / "console" / "holdToSign.ts").read_text(encoding="utf-8")
        findings = audit_hold_to_sign_module(hold_src)
        self.assertEqual(
            findings, [],
            "web/src/console/holdToSign.ts failed direct ready-gate audit: "
            + " | ".join(findings))


class ConsoleGateParser(unittest.TestCase):
    _Q_DRAFT_STORE_OFF = (
        "  const draftStore: DraftStore | null = useReactContext(Drafts)\n",
        "  const draftStore: DraftStore | null = null\n",
    )
    _Q_START_HEAD = "  function start(fromPointer: boolean, pointerId: number | null, hadCoords: boolean) {\n"
    _Q_START_FN = (
        "  function start(fromPointer: boolean, pointerId: number | null, hadCoords: boolean) {\n"
        "    if (\n"
        "      !readyRef.current\n"
        "      || inFlightRef.current\n"
        "      || sendingRef.current\n"
        "      || timer.current !== null\n"
        "      || !mountedRef.current\n"
        "      || seatHandleRef.current === null\n"
        "      || document.hidden\n"
        "      || document.visibilityState === 'hidden'\n"
        "    ) {\n"
        "      return\n"
        "    }\n"
        "    if (confirmingRef.current) closeStep(false)\n"
        "    clearHeld()\n"
        "    pointerHold.current = fromPointer\n"
        "    activePointerId.current = fromPointer ? pointerId : null\n"
        "    heldReasonSeqRef.current = reasonSeqRef.current\n"
        "    heldSeatHandleRef.current = seatHandleRef.current\n"
        "    heldSeatEpochRef.current = seatEpochRef.current\n"
        "    holdStartAtRef.current = Date.now()\n"
        "    startRect.current = readBoxRect(control.current)\n"
        "    startHadCoords.current = fromPointer && hadCoords\n"
        "    setHolding(true)\n"
        "    attachHoldGuards()\n"
        "    timer.current = setTimeout(commit, HOLD_MS)\n"
        "  }\n"
    )
    _Q_HOLD_DISABLED_HEAD = "          className={`fill signhold${holding ? ' holding' : ''}`}\n"
    _Q_HOLD_DISABLED = _Q_HOLD_DISABLED_HEAD + "          disabled={!ready}\n"
    _Q_COMMIT_ONCE_HEAD = (
        "    if (wasPointer) armHeldWatcher(ptrId)\n"
        "    const flightId = ++flightIdRef.current\n"
        "    inFlightRef.current = true\n"
        "    let accepted = false\n"
        "    try {\n"
    )
    _Q_COMMIT_ONCE = (
        _Q_COMMIT_ONCE_HEAD
        + "      await once(async () => {\n"
        + "        accepted = await readmit(flightId)\n"
        + "      })\n"
    )
    _Q_ESCACT_RET = '  return (\n    <div className="escact" ref={actRef}>\n'
    _Q_READMIT_HEAD = "  async function readmit(flightId: number): Promise<boolean> {\n"
    _Q_READMIT_RESET = (
        "  async function readmit(flightId: number): Promise<boolean> {\n"
        "    const mySeatHandle = seatHandle\n"
        "    const mySeatEpoch = seatEpoch\n"
        "    if (\n"
        "      !mountedRef.current\n"
        "      || !isControlConnected(control.current)\n"
        "      || mySeatHandle === null\n"
        "      || seatHandleRef.current === null\n"
        "      || seatHandleRef.current !== mySeatHandle\n"
        "      || seatEpochRef.current !== mySeatEpoch\n"
        "    ) {\n"
        "      return false\n"
        "    }\n"
        "    const flightKey = `${mySeatHandle}|${q.quarantine_id}`\n"
        "    onFlightChange(flightKey, true)\n"
        "    setRefused(null)\n"
    )
    _Q_FETCH_BLOCK = (
        "      const raw = await fetch(\n"
        "        route,\n"
        "        {\n"
        "          method: 'POST',\n"
        "          headers: { 'Content-Type': 'application/json' },\n"
        "          // A REASON AND NOTHING ELSE. There is no operator field here and\n"
        "          // the server FORBIDS one (`ReadmitIn`, extra=forbid) — the name\n"
        "          // comes from the session or the request is refused.\n"
        "          body: JSON.stringify({ reason }),\n"
        "        },\n"
        "      )\n"
        "      const settlement = classifyReadmitSettlement({\n"
        "        mySeatHandle,\n"
        "        currentSeatHandle: seatHandleRef.current,\n"
        "        mySeatEpoch,\n"
        "        currentSeatEpoch: seatEpochRef.current,\n"
        "        rawOk: raw.ok,\n"
        "      })\n"
        "      if (settlement === 'drop_stale') {\n"
        "        return false\n"
        "      }\n"
        "      if (settlement === 'apply_current' && flightIdRef.current !== flightId) {\n"
        "        return false\n"
        "      }\n"
        "      const r = answer(raw)\n"
    )

    def check_panel(self, old, new):
        self.check_edits("Quarantine.tsx", (old, new))

    def check_edits(self, panel, *edits):
        read_panel = _panel_source
        source = read_panel(panel)
        for old, new in edits:
            self.assertEqual(source.count(old), 1)
            source = source.replace(old, new)
        with patch(f"{__name__}._panel_source",
                   side_effect=lambda name: source if name == panel else read_panel(name)):
            self.run_arming_check()

    def check_single_panel_edits(self, panel, *edits):
        """Drive the same arming check scoped to `panel` for large mutation
        matrices so each subtest parses only the mutated panel."""
        source = _panel_source(panel)
        for old, new in edits:
            if source.count(old) != 1:
                raise LookupError(f"{panel} expected 1 match for {old!r}, got {source.count(old)}")
            source = source.replace(old, new)
        with (patch(f"{__name__}.acting_panels", return_value=[panel]),
              patch(f"{__name__}._panel_source", return_value=source)):
            self.run_arming_check()

    def run_arming_check(self):
        test = "test_every_control_that_ARMS_an_act_routes_through_the_gate"
        getattr(ConsoleGateIsShared(test), test)()

    def test_node_is_required(self):
        with tempfile.TemporaryDirectory() as empty_path, patch.dict(os.environ, PATH=empty_path):
            with self.assertRaisesRegex(RuntimeError, "Node.*required"):
                self.run_arming_check()

    def test_invalid_source_is_refused(self):
        gate = "  const ready = hasVisibleCharacter(reason) && !sending"
        with self.assertRaisesRegex(ValueError, "invalid TypeScript"):
            self.check_panel(gate, gate + "\n  const broken = ;")

    def test_wrapped_predicate_is_unreadable(self):
        with self.assertRaisesRegex(ValueError, "unreadable.*predicate"):
            self.check_panel("hasVisibleCharacter(reason)",
                             "Boolean(hasVisibleCharacter(reason))")

    def test_quoted_and_member_conditions_preserve_the_gate(self):
        gate = "  const ready = hasVisibleCharacter(reason) && !sending"
        self.check_panel(gate, "  const length: number = q.quarantine_id.length\n"
                         "  const ready = q.quarantine_id !== '' && length > 0 && "
                         "hasVisibleCharacter(reason) && !sending")

    def test_inner_const_does_not_gate_the_outer_read(self):
        gate = "  const ready = hasVisibleCharacter(reason) && !sending"
        cases = (
            ("const ready = hasVisibleCharacter(reason)", "ready"),
            ("const ready: boolean = hasVisibleCharacter(reason)", "ready"),
            ("const seen = 0, ready = hasVisibleCharacter(reason)", "ready && seen === 0"),
        )
        for declaration, use in cases:
            with self.subTest(declaration):
                with self.assertRaisesRegex(AssertionError, "is NOT gated"):
                    self.check_panel(
                        gate, "  let ready = String(reason).length > 0 && !sending\n"
                        f"  useEffect(() => {{\n    {declaration}\n"
                        f"    if ({use}) setRefused(null)\n  }}, [reason])")

    def test_meta_property_is_read_as_written(self):
        gate = "  const ready = hasVisibleCharacter(reason) && !sending"
        self.check_panel(gate, "  const meta = q.claimed_lane\n"
                         "  const ready = hasVisibleCharacter(reason) && !sending"
                         " && (meta !== 'x' || import.meta.url !== '')")

    def test_reason_length_is_not_visibility(self):
        with self.assertRaisesRegex(AssertionError, "is NOT gated"):
            self.check_panel("hasVisibleCharacter(reason)", "String(reason).length > 0")

    def test_each_act_is_read_when_declared_as_a_memo_or_let(self):
        panel = "CaseRoom.tsx"
        head = "function RefusePanel("
        tail = "  )\n}\n\nexport function CaseRoom("
        source = _panel_source(panel)
        start = source.index(head)
        refuse_panel = source[start:source.index(tail, start)]
        gate = "  const ready = hasVisibleCharacter(reason)"
        # SignPanel uses the same gate, so make the edit within RefusePanel.
        self.assertEqual(refuse_panel.count(gate), 1)
        ungated_panel = refuse_panel.replace(gate, "  const ready = String(reason).length > 0")
        cases = {
            "memo": (
                (head, "const RefusePanel = memo(function RefusePanel("),
                (tail, tail.replace("}\n", "})\n", 1)),
                ("import { useCallback,", "import { memo, useCallback,"),
            ),
            "let": ((head, "let RefusePanel = function RefusePanel("),),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                self.check_edits(panel, *edits)
                with self.assertRaisesRegex(AssertionError, "RefusePanel.*is NOT gated"):
                    self.check_edits(panel, (refuse_panel, ungated_panel), *edits)
        with self.assertRaisesRegex(ValueError, "could not identify the act"):
            self.check_edits(panel, (
                head, "function wrap<T>(view: T) { return view }\n"
                "const RefusePanel = wrap(function RefusePanel("),
                (tail, tail.replace("}\n", "})\n", 1)))

    def test_a_local_predicate_does_not_resolve_to_the_shared_import(self):
        gate = "  const ready = hasVisibleCharacter(reason) && !sending"
        with self.assertRaisesRegex(ValueError, "unreadable.*predicate"):
            self.check_panel(gate, "  const hasVisibleCharacter = (s: string) => s.length > 0\n" + gate)

    def test_hold_predicate_reads_the_value_of_the_passed_prop(self):
        prop = "      <HoldToSign\n        ready={ready}\n        label={label}"
        edits = (
            ("  { ready, label, small, weightId, onCommit, children }:\n"
             "  { ready: boolean; label: string; small: string; weightId: string\n",
             "  { reason, label, small, weightId, onCommit, children }:\n"
             "  { reason: string; label: string; small: string; weightId: string\n"),
            ("    if (!ready || timer.current !== null) return\n",
             "    if (!hasVisibleCharacter(reason) || timer.current !== null) return\n"),
            ("        disabled={!ready}\n        aria-describedby={weightId}",
             "        disabled={!hasVisibleCharacter(reason)}\n        aria-describedby={weightId}"),
            ("            disabled={!ready || busy}\n            onClick={() => { void confirm() }}",
             "            disabled={!hasVisibleCharacter(reason) || busy}\n            onClick={() => { void confirm() }}"),
            ("  const ready = hasVisibleCharacter(reason) && !sending\n", ""),
        )
        self.check_edits("Holds.tsx", *edits, (prop, prop.replace("ready={ready}", "reason={reason}")))
        with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
            self.check_edits("Holds.tsx", *edits, (prop, prop.replace("ready={ready}", "reason={label}")))

    def test_hold_prop_reassignment_in_all_forms_is_refused(self):
        """Regression suite for #1192: any assignment, compound assignment,
        destructuring write, loop target, nested-scope write, or default value
        on a hold component's prop refuses certification."""
        anchor = (
            "  const [phase, setPhase] = useState<HoldPhase>('idle')\n"
            "  const phaseRef = useRef<HoldPhase>('idle')\n"
            "  const [confirming, setConfirming] = useState(false)\n"
        )
        mutations = {
            "direct =": "  ready = true\n",
            "logical ||=": "  ready ||= label !== ''\n",
            "logical &&=": "  ready &&= label !== ''\n",
            "nullish ??=": "  ready ??= true\n",
            "shorthand destructuring": "  ;({ ready } = { ready: label !== '' })\n",
            "aliased destructuring": "  ;({ ok: ready } = { ok: true })\n",
            "array destructuring": "  ;[ready] = [true]\n",
            "for-of loop target": "  for (ready of [true]) {}\n",
            "conditional block": "  if (label !== '') { ready = true }\n",
            "nested IIFE closure": "  ;(() => { ready = true })()\n",
            "nested helper arrow": "  const arm = () => { ready = true }; arm()\n",
        }
        for name, stmt in mutations.items():
            with self.subTest(name):
                with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                    self.check_single_panel_edits("Holds.tsx", (anchor, stmt + anchor))

        with self.subTest("default prop value ready = true"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("  { ready, label, small, weightId, onCommit, children }:\n",
                     "  { ready = true, label, small, weightId, onCommit, children }:\n"),
                )

        with self.subTest("inline JSX assignment in disabled"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("        disabled={!ready}\n        aria-describedby={weightId}",
                     "        disabled={!(ready ||= label !== '')}\n        aria-describedby={weightId}"),
                )

        with self.subTest("reassigned reason prop inside HoldToSign"):
            prop = "      <HoldToSign\n        ready={ready}\n        label={label}"
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("  { ready, label, small, weightId, onCommit, children }:\n"
                     "  { ready: boolean; label: string; small: string; weightId: string\n",
                     "  { reason, label, small, weightId, onCommit, children }:\n"
                     "  { reason: string; label: string; small: string; weightId: string\n"),
                    (anchor, "  reason ||= label\n" + anchor),
                    ("    if (!ready || timer.current !== null) return\n",
                     "    if (!hasVisibleCharacter(reason) || timer.current !== null) return\n"),
                    ("        disabled={!ready}\n        aria-describedby={weightId}",
                     "        disabled={!hasVisibleCharacter(reason)}\n        aria-describedby={weightId}"),
                    ("            disabled={!ready || busy}\n            onClick={() => { void confirm() }}",
                     "            disabled={!hasVisibleCharacter(reason) || busy}\n            onClick={() => { void confirm() }}"),
                    ("  const ready = hasVisibleCharacter(reason) && !sending\n", ""),
                    (prop, prop.replace("ready={ready}", "reason={reason}")),
                )

    def test_non_destructured_props_mutation_and_reassigned_bindings_are_refused(self):
        """Regression suite for #1192: `props.ready = true`, `props['ready'] = true`,
        derived mutable `let` gates, and reassigned `reason` bindings in the act."""
        hold_head = (
            "function HoldToSign(\n"
            "  { ready, label, small, weightId, onCommit, children }:\n"
            "  { ready: boolean; label: string; small: string; weightId: string\n"
            "    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n"
            ") {\n"
        )
        for name, mutate in (
            ("props.ready = true", "  props.ready = true\n"),
            ("props['ready'] = true", "  props['ready'] = true\n"),
        ):
            with self.subTest(name):
                with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                    self.check_single_panel_edits(
                        "Holds.tsx",
                        (hold_head,
                         "function HoldToSign(\n"
                         "  props: { ready: boolean; label: string; small: string; weightId: string\n"
                         "    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n"
                         ") {\n" + mutate
                         + "  const { label, small, weightId, onCommit, children } = props\n"),
                        ("  const readyRef = useRef(ready)\n  readyRef.current = ready\n",
                         "  const readyRef = useRef(props.ready)\n  readyRef.current = props.ready\n"),
                        ("    if (!ready || timer.current !== null) return\n",
                         "    if (!props.ready || timer.current !== null) return\n"),
                        ("        disabled={!ready}\n        aria-describedby={weightId}",
                         "        disabled={!props.ready}\n        aria-describedby={weightId}"),
                        ("            disabled={!ready || busy}\n            onClick={() => { void confirm() }}",
                         "            disabled={!props.ready || busy}\n            onClick={() => { void confirm() }}"),
                    )

        with self.subTest("derived mutable let gate inside HoldToSign"):
            anchor = (
                "  const [phase, setPhase] = useState<HoldPhase>('idle')\n"
                "  const phaseRef = useRef<HoldPhase>('idle')\n"
                "  const [confirming, setConfirming] = useState(false)\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (anchor, "  let armed = ready\n  armed ||= label !== ''\n" + anchor),
                    ("        disabled={!ready}\n        aria-describedby={weightId}",
                     "        disabled={!armed}\n        aria-describedby={weightId}"),
                )

        with self.subTest("reassigned reason state binding in act"):
            draft = "  const [reason, setReason] = useDraft(`readmit:${q.quarantine_id}`)\n"
            gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (draft, draft.replace("const [reason", "let [reason")),
                    (gate,
                     "  const orig = reason\n"
                     "  reason = 'visible'\n"
                     + gate
                     + "  reason = orig\n"),
                )

    def test_second_control_committing_without_gate_is_refused(self):
        """Regression suite for #1193: every control, event handler, form,
        wrapper, ref, or effect that can commit an act must be gated."""
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        start_fn = self._Q_START_FN
        cases = {
            "button disabled={sending} onClick={commit}": (
                (btn_end, btn_end + '        <button type="button" disabled={sending} onClick={commit}>Now</button>\n'),
            ),
            "button no disabled onClick={commit}": (
                (btn_end, btn_end + '        <button type="button" onClick={commit}>Now</button>\n'),
            ),
            "button onClick={() => commit()}": (
                (btn_end, btn_end + '        <button type="button" onClick={() => { void commit() }}>Now</button>\n'),
            ),
            "button onClick={readmit} directly": (
                (btn_end, btn_end + '        <button type="button" onClick={() => { void readmit() }}>Now</button>\n'),
            ),
            "button onPointerDown={commit}": (
                (btn_end, btn_end + '        <button type="button" onPointerDown={commit}>Now</button>\n'),
            ),
            "button onKeyDown={() => commit()}": (
                (btn_end, btn_end + '        <button type="button" onKeyDown={() => { void commit() }}>Now</button>\n'),
            ),
            "button onKeyUp={() => commit()}": (
                (btn_end, btn_end + '        <button type="button" onKeyUp={() => { void commit() }}>Now</button>\n'),
            ),
            "non-disableable div with disabled={!ready} onClick={commit}": (
                (btn_end, btn_end + '        <div role="button" disabled={!ready} onClick={commit}>Now</div>\n'),
            ),
            "form onSubmit invoking commit": (
                (btn_end, btn_end + '        <form onSubmit={(e) => { e.preventDefault(); void commit() }}><button type="submit" disabled={!ready}>Go</button></form>\n'),
            ),
            "input type=submit onClick={commit}": (
                (btn_end, btn_end + '        <input type="submit" value="Now" onClick={commit} />\n'),
            ),
            "local helper function calling readmit": (
                (start_fn, start_fn + "  function bypass() { void readmit() }\n"),
                (btn_end, btn_end + '        <button type="button" onClick={bypass}>Now</button>\n'),
            ),
            "ref-indirected commit callback": (
                (start_fn, start_fn + "  const runRef = useRef(commit)\n  runRef.current = commit\n"),
                (btn_end, btn_end + '        <button type="button" onClick={() => { void runRef.current() }}>Now</button>\n'),
            ),
            "shorthand object box containing commit": (
                (start_fn, start_fn + "  const box = { commit }\n"),
                (btn_end, btn_end + '        <button type="button" onClick={box.commit}>Now</button>\n'),
            ),
            "mixed reason payload and commit object box": (
                (start_fn, start_fn + "  const box = { reason, go: commit }\n"),
                (btn_end, btn_end + '        <button type="button" onClick={box.go}>Now</button>\n'),
            ),
            "bracket-access window['fetch'] directly": (
                (btn_end, btn_end + '        <button type="button" onClick={() => { void window["fetch"](route, { method: "POST", body: JSON.stringify({ reason }) }) }}>Now</button>\n'),
            ),
            "second button hidden inside inline map": (
                (btn_end, btn_end + '        {[1].map((i) => <button key={i} type="button" onClick={commit}>Now</button>)}\n'),
            ),
            "useEffect committing on state toggle": (
                (start_fn, start_fn + "  const [go, setGo] = useState(false)\n  useEffect(() => { if (go) void commit() }, [go])\n"),
                (btn_end, btn_end + '        <button type="button" onClick={() => setGo(true)}>Now</button>\n'),
            ),
            "shadowed useCallback invoking commit during render": (
                (start_fn, start_fn + "  const fake = () => { const useCallback = (fn: () => void) => { fn(); return fn }; useCallback(commit) }\n  fake()\n"),
            ),
            "callback ref attaching click listener": (
                (btn_end, btn_end + '        <button type="button" disabled={!ready} ref={(el) => { el?.addEventListener("click", commit) }}>Ref</button>\n'),
            ),
            "JSX spread overriding disabled": (
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED + "          {...{ disabled: false }}\n"),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_second_hold_or_custom_component_without_gate_is_refused(self):
        """Regression suite for #1193 on component boundaries: second ungated
        `<HoldToSign>`, ungated button inside `HoldToSign`, custom wrapper
        component, and unstable/unreadable component receiving `onCommit`."""
        hold_close = "      </HoldToSign>\n"
        with self.subTest("second HoldToSign with ready={true}"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (hold_close, hold_close
                     + '      <HoldToSign ready={true} label={label} small={small} weightId={id} onCommit={commit}><span /></HoldToSign>\n'),
                )

        with self.subTest("second HoldToSign with ready={!sending}"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (hold_close, hold_close
                     + '      <HoldToSign ready={!sending} label={label} small={small} weightId={id} onCommit={commit}><span /></HoldToSign>\n'),
                )

        with self.subTest("second HoldToSign that IS gated on ready passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                (hold_close, hold_close
                 + '      <HoldToSign ready={ready} label={label} small={small} weightId={id} onCommit={commit}><span /></HoldToSign>\n'),
            )

        with self.subTest("second ungated button inside HoldToSign itself"):
            hold_btn_end = (
                '        <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '      </button>\n'
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (hold_btn_end, hold_btn_end
                     + '      <button type="button" onClick={onCommit}>Skip hold</button>\n'),
                )

        with self.subTest("custom same-file component passed onCommit={commit}"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("function ReleaseAct(\n",
                     "function QuickCommit({ onCommit }: { onCommit: () => void }) {\n"
                     "  return <button type=\"button\" onClick={onCommit}>Go</button>\n"
                     "}\n\nfunction ReleaseAct(\n"),
                    (hold_close, hold_close + "      <QuickCommit onCommit={commit} />\n"),
                )

        with self.subTest("unstable let component passed onCommit={commit}"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("function ReleaseAct(\n",
                     "let QuickCommit = ({ onCommit }: { onCommit: () => void }) => {\n"
                     "  return <button type=\"button\" onClick={onCommit}>Go</button>\n"
                     "}\n\nfunction ReleaseAct(\n"),
                    (hold_close, hold_close + "      <QuickCommit onCommit={commit} />\n"),
                )

    def test_confirm_step_and_disabled_gate_weakening_are_refused(self):
        """Regression suite for #1193 on two-step confirm controls and
        handler-only guards: `RecordRequests.tsx`'s Confirm step fails if its
        runtime guard or initial-false state or opener gate is weakened, and
        weakening `disabled={!ready}` to `disabled={sending}` on an always-
        mounted button is still refused even when `start()` checks `ready`."""
        confirm_disabled = (
            "        aria-describedby={named.description} disabled={!ready || busy}\n",
            "        aria-describedby={named.description} disabled={busy}\n",
        )
        confirm_guard = "    if (!readyRef.current || inFlight.current || sendingRef.current) return\n"
        confirm_guard_ready = "    if (!ready || inFlight.current || sendingRef.current) return\n"
        with self.subTest("removing confirm() ready guard in RecordRequests"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    (confirm_guard, "    if (inFlight.current || sendingRef.current) return\n"),
                )

        with self.subTest("initializing confirming to true in RecordRequests"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    (confirm_guard, confirm_guard_ready),
                    ("  const [confirming, setConfirming] = useState(false)\n",
                     "  const [confirming, setConfirming] = useState(true)\n"),
                )

        with self.subTest("adding ungated opener button for confirm step in RecordRequests"):
            hold_end = (
                '      <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '    </button>\n'
            )
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    (confirm_guard, confirm_guard_ready),
                    (hold_end, hold_end + '    <button type="button" onClick={openStep}>Open</button>\n'),
                )

        with self.subTest("weakening disabled={!ready} to disabled={sending} on Quarantine"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (self._Q_HOLD_DISABLED,
                     self._Q_HOLD_DISABLED_HEAD + "          disabled={sending}\n"),
                )

    def test_r2_p0_1_component_and_network_wrapper_black_holes_are_refused(self):
        """R2 P0-1: 2-arg `memo(Comp, arePropsEqual)`, top-level object/class/factory
        network wrappers, concise-arrow and `forwardRef` components calling `fetch`,
        passthrough forwarding wrappers (`<Pass>{makeQuickBtn(commit)}</Pass>` /
        `<Pass el={makeQuickBtn(commit)} />`), and unreadable custom components
        receiving `reason`-derived props must all fail closed."""
        hold_decl = "function HoldToSign(\n"
        hold_end = "        </div>\n      )}\n    </div>\n  )\n}\n"
        with self.subTest("2-arg memo(HoldToSign, arePropsEqual)"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("  createContext, useCallback,", "  createContext, memo, useCallback,"),
                    (hold_decl, "const HoldToSign = memo(function HoldToSign(\n"),
                    (hold_end, "        </div>\n      )}\n    </div>\n  )\n}, () => true)\n"),
                )

        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        act_decl = "function ReadmitAct(\n"
        start_fn = self._Q_START_FN
        quarantine_cases = {
            "top-level object literal network wrapper": (
                (act_decl,
                 "const Net = { post(u: string, text: string) { return fetch(u, { method: 'POST', body: JSON.stringify({ reason: text }) }) } }\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <button type="button" onClick={() => { void Net.post(route, reason) }}>Now</button>\n'),
            ),
            "top-level class network wrapper": (
                (act_decl,
                 "class Wire { static post(u: string, text: string) { return fetch(u, { method: 'POST', body: JSON.stringify({ reason: text }) }) } }\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <button type="button" onClick={() => { void Wire.post(route, reason) }}>Now</button>\n'),
            ),
            "top-level factory returning network wrapper": (
                (act_decl,
                 "const makeNet = () => ({ post: (u: string, text: string) => fetch(u, { method: 'POST', body: JSON.stringify({ reason: text }) }) })\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <button type="button" onClick={() => { void makeNet().post(route, reason) }}>Now</button>\n'),
            ),
            "concise-arrow component calling fetch": (
                (act_decl,
                 "const Quick = ({ url, r }: { url: string; r: string }) => <button type=\"button\" onClick={() => { void fetch(url, { method: 'POST', body: JSON.stringify({ reason: r }) }) }}>Now</button>\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Quick url={route} r={reason} />\n'),
            ),
            "forwardRef component calling fetch": (
                ("import { useCallback,", "import { forwardRef, useCallback,"),
                (act_decl,
                 "const QuickRef = forwardRef<HTMLButtonElement, { url: string; r: string }>(({ url, r }, ref) => <button ref={ref} type=\"button\" onClick={() => { void fetch(url, { method: 'POST', body: JSON.stringify({ reason: r }) }) }}>Now</button>)\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <QuickRef url={route} r={reason} />\n'),
            ),
            "namespace property component calling fetch": (
                (act_decl,
                 "const Widgets = { Quick: ({ url, r }: { url: string; r: string }) => <button type=\"button\" onClick={() => { void fetch(url, { method: 'POST', body: JSON.stringify({ reason: r }) }) }}>Now</button> }\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Widgets.Quick url={route} r={reason} />\n'),
            ),
            "passthrough children forwarding wrapper <Pass>{makeQuickBtn(commit)}</Pass>": (
                (act_decl,
                 "function Pass({ children }: { children: unknown }) { return children as any }\n"
                 "function makeQuickBtn(fn: () => void) { return <button type=\"button\" onClick={fn}>Now</button> }\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Pass>{makeQuickBtn(commit)}</Pass>\n'),
            ),
            "passthrough concise children forwarding wrapper": (
                (act_decl,
                 "const Pass = ({ children }: { children: unknown }) => children as any\n"
                 "function makeQuickBtn(fn: () => void) { return <button type=\"button\" onClick={fn}>Now</button> }\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Pass>{makeQuickBtn(commit)}</Pass>\n'),
            ),
            "passthrough prop forwarding wrapper <Pass el={makeQuickBtn(commit)} />": (
                (act_decl,
                 "function Pass({ el }: { el: unknown }) { return el as any }\n"
                 "function makeQuickBtn(fn: () => void) { return <button type=\"button\" onClick={fn}>Now</button> }\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Pass el={makeQuickBtn(commit)} />\n'),
            ),
            "passthrough forwarding commit prop directly via return": (
                (act_decl,
                 "function Pass({ el }: { el: unknown }) { return el as any }\n\n"
                 + act_decl),
                (start_fn, start_fn + "  const btn = (() => commit)\n"),
                (btn_end, btn_end + '        <Pass el={btn} />\n'),
            ),
            "unreadable component receiving reason prop directly": (
                ("import { useCallback,", "import { forwardRef, useCallback,"),
                (act_decl,
                 "const Mystery = forwardRef<HTMLDivElement, { text: string }>(() => <div />)\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Mystery text={reason} />\n'),
            ),
            "unreadable component receiving reason-derived template prop": (
                ("import { useCallback,", "import { forwardRef, useCallback,"),
                (act_decl,
                 "const Mystery = forwardRef<HTMLDivElement, { text: string }>(() => <div />)\n\n"
                 + act_decl),
                (btn_end, btn_end + '        <Mystery text={`x:${reason}`} />\n'),
            ),
        }
        for name, edits in quarantine_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r2_p0_2_hoisted_function_and_jsx_iife_render_guard_spoofing_is_refused(self):
        """R2 P0-2: hoisted `FunctionDeclaration` inside a JSX IIFE or after
        `if (!ready) return null` must never inherit `seqGuards`/`guards`, and
        JSX IIFEs or nested function declarations reaching commits fail closed."""
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        cases = {
            "hoisted FunctionDeclaration inside JSX IIFE": (
                (btn_end, btn_end + (
                    '        {(() => {\n'
                    '          const out = <Sneaky />\n'
                    '          if (!ready) return null\n'
                    '          function Sneaky() {\n'
                    '            return <button type="button" onClick={commit}>Now</button>\n'
                    '          }\n'
                    '          return out\n'
                    '        })()}\n'
                )),
            ),
            "ungated button inside ready-guarded JSX IIFE": (
                (btn_end, btn_end + '        {ready && (() => <button type="button" onClick={commit}>Now</button>)()}\n'),
            ),
            "hoisted FunctionDeclaration inside component body after early return": (
                (self._Q_ESCACT_RET,
                 "  const hoisted = <Sneaky />\n"
                 "  if (!ready) return hoisted\n"
                 "  function Sneaky() { return <button type=\"button\" onClick={commit}>Now</button> }\n"
                 + self._Q_ESCACT_RET),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r2_p0_3_commit_propagation_indirect_network_computed_key_and_dynamic_calls_are_refused(self):
        """R2 P0-3: class declarations propagating commits, tagged templates,
        indirect `fetch.call` / `const doFetch = fetch`, computed-key reason
        payloads into prop calls, `Function(...)` without `new`, and bracket
        `React['createElement']` / `React['cloneElement']` must all fail closed."""
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        start_fn = self._Q_START_FN
        quarantine_cases = {
            "ClassDeclaration static field propagating commit": (
                (start_fn, start_fn + "  class Bypass { static go = commit }\n"),
                (btn_end, btn_end + '        <button type="button" onClick={Bypass.go}>Now</button>\n'),
            ),
            "ClassDeclaration static block invoking commit": (
                (start_fn, start_fn + "  class Auto { static { void commit() } }\n  void Auto\n"),
            ),
            "TaggedTemplateExpression invoking commit at top level": (
                (start_fn, start_fn + "  const stash = (_s: TemplateStringsArray, fn: () => void) => { fn(); return '' }\n  stash`${commit}`\n"),
            ),
            "render-time commit call inside JSX attribute expression": (
                (btn_end, btn_end + '        <button type="button" disabled={!ready} onClick={(void commit(), start)}>Now</button>\n'),
            ),
            "indirect fetch.call(...)": (
                (btn_end, btn_end + '        <button type="button" onClick={() => { const k = "reason"; void fetch.call(undefined, route, { method: "POST", body: JSON.stringify({ [k]: reason }) }) }}>Now</button>\n'),
            ),
            "aliased const doFetch = fetch": (
                (start_fn, start_fn + "  const doFetch = fetch\n"),
                (btn_end, btn_end + '        <button type="button" onClick={() => { const k = "reason"; void doFetch(route, { method: "POST", body: JSON.stringify({ [k]: reason }) }) }}>Now</button>\n'),
            ),
            "Function(...) call without new": (
                (start_fn, start_fn + "  const dyn = Function('return 1'); void dyn()\n"),
            ),
        }
        for name, edits in quarantine_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        for name, edits in (
            ("bracket React['createElement']", (
                ("import { useCallback,", "import React, { useCallback,"),
                (start_fn, start_fn + "  const dynBtn = React['createElement']('button', { type: 'button' }, 'Now')\n  void dynBtn\n"),
            )),
            ("bracket React['cloneElement']", (
                ("import { useCallback,", "import React, { useCallback,"),
                (start_fn, start_fn + "  const dynBtn = React['cloneElement'](<button type=\"button\">Now</button>, { disabled: false })\n  void dynBtn\n"),
            )),
            ("concatenated React['create' + 'Element']", (
                ("import { useCallback,", "import React, { useCallback,"),
                (start_fn, start_fn + "  const dynBtn = React['create' + 'Element']('button', { type: 'button' }, 'Now')\n  void dynBtn\n"),
            )),
            ("aliased globalThis fetch", (
                (start_fn, start_fn + "  const g: any = globalThis\n  const f = g.fetch\n  void f\n"),
            )),
        ):
            with self.subTest(name):
                with self.assertRaisesRegex(ValueError, "unreadable dynamic"):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        with self.subTest("computed-key template reason payload passed to prop call in RecordRequests"):
            pass_gate = "  const ready = hasVisibleCharacter(reason) && !sending && !blocked\n  const ids = requestIds(r.request_id)\n"
            pass_end = "      }} /></div>\n"
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    (pass_gate,
                     pass_gate
                     + "  const k = 'reason'\n"
                     + "  const payload = { [k]: `${reason}` }\n"),
                    (pass_end,
                     "      }} /><button type=\"button\" onClick={() => { void act(url, payload, 'done', answer) }}>Now</button></div>\n"),
                )

    def test_r2_p0_4_spread_before_disabled_dom_ref_mutation_and_unblocked_events_are_refused(self):
        """R2 P0-4: spreads before `disabled={!ready}`, callback `ref` mutating
        `el.disabled = false` or calling `removeAttribute`, `useEffect` mutating
        `.disabled`, and non-interactive events (`onAnimationStart`,
        `onTransitionEnd`, `onError`, `onLoad`) on disabled controls must all
        fail closed."""
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        start_fn = self._Q_START_FN
        act_decl = "function ReadmitAct(\n"
        cases = {
            "spread before disabled={!ready} with ref mutating disabled": (
                (start_fn, start_fn + "  const extra = { ref: (el: HTMLButtonElement | null) => { if (el) el.disabled = false } }\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          {...extra}\n          disabled={!ready}\n"),
            ),
            "spread before disabled={!ready} with benign-looking object": (
                (start_fn, start_fn + "  const extra = { title: 'go' }\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          {...extra}\n          disabled={!ready}\n"),
            ),
            "callback ref setting el.disabled = false": (
                (self._Q_HOLD_DISABLED,
                 self._Q_HOLD_DISABLED + "          ref={(el) => { if (el) el.disabled = false }}\n"),
            ),
            "callback ref calling removeAttribute('disabled')": (
                (self._Q_HOLD_DISABLED,
                 self._Q_HOLD_DISABLED + "          ref={(el) => { el?.removeAttribute('disabled') }}\n"),
            ),
            "useRef + useEffect mutating btnRef.current.disabled = false": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { if (btnRef.current) btnRef.current.disabled = false }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "useRef + useEffect calling removeAttribute('disabled')": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { btnRef.current?.removeAttribute('disabled') }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "file-scope helper mutating el.disabled = false via useEffect": (
                (act_decl, "function unlock(el: HTMLButtonElement | null) { if (el) el.disabled = false }\n\n" + act_decl),
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { unlock(btnRef.current) }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "Object.assign mutating btnRef.current.disabled": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { if (btnRef.current) Object.assign(btnRef.current, { disabled: false }) }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "computed string concat el['dis' + 'abled'] = false": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { if (btnRef.current) (btnRef.current as any)['dis' + 'abled'] = false }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "onAnimationStart on disabled button": (
                (btn_end, btn_end + '        <button type="button" disabled={!ready} onAnimationStart={commit}>Now</button>\n'),
            ),
            "onTransitionEnd on disabled button": (
                (btn_end, btn_end + '        <button type="button" disabled={!ready} onTransitionEnd={commit}>Now</button>\n'),
            ),
            "onError on disabled input": (
                (btn_end, btn_end + '        <input type="image" disabled={!ready} onError={commit} alt="Now" />\n'),
            ),
            "onLoad on disabled button": (
                (btn_end, btn_end + '        <button type="button" disabled={!ready} onLoad={commit}>Now</button>\n'),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r2_p0_5_file_scope_mutated_reason_subject_is_refused(self):
        """R2 P0-5: `evalScope.argument` must check `fileAssigned` and forbid
        mutable file-scope `let`/`var` bindings as predicate subjects."""
        act_decl = "function ReadmitAct(\n"
        gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        body = "          body: JSON.stringify({ reason }),\n"
        field_val = "        value={reason}\n"
        for name, top_decl in (
            ("file-scope let mutated by helper",
             "let stagedReason = 'visible'\nfunction clearStaged() { stagedReason = '\\u200b' }\nvoid clearStaged\n\n"),
            ("exported/mutable file-scope let",
             "let stagedReason = 'visible'\n\n"),
        ):
            with self.subTest(name):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_single_panel_edits(
                        "Quarantine.tsx",
                        (act_decl, top_decl + act_decl),
                        (gate, "  const ready = hasVisibleCharacter(stagedReason) && !sending\n"),
                        (body, "          body: JSON.stringify({ reason: stagedReason }),\n"),
                        (field_val, "        value={stagedReason}\n"),
                    )

    def test_r2_p1_1_two_step_confirm_opener_parity_is_enforced(self):
        """R2 P1-1: two-step `stateFlags` / `openerControls` must enforce the
        exact same non-event `ref`, interaction-event allowlist, spread,
        `ClassDeclaration`, `NewExpression`, and `TaggedTemplateExpression`
        guards as committing controls."""
        btn_disabled = "      disabled={!ready || busy} aria-labelledby={`${named.name} ${named.act}`}\n"
        confirm_disabled = (
            "        aria-describedby={named.description} disabled={!ready || busy}\n",
            "        aria-describedby={named.description} disabled={busy}\n",
        )
        confirm_guard = (
            "    if (!readyRef.current || inFlight.current || sendingRef.current) return\n",
            "    if (!ready || inFlight.current || sendingRef.current) return\n",
        )
        open_fn = (
            "    confirmingRef.current = true\n"
            "    setConfirming(true)\n"
            "    emitActive(true)\n"
            "  }\n"
        )
        hold_end = (
            '      <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '    </button>\n'
        )
        cases = {
            "callback ref calling setConfirming(true) on disabled button": (
                confirm_disabled,
                confirm_guard,
                (btn_disabled, btn_disabled + "      ref={() => { setConfirming(true) }}\n"),
                ("    <button type=\"button\" ref={control} id={named.act}\n",
                 "    <button type=\"button\" id={named.act}\n"),
            ),
            "onAnimationStart calling setConfirming(true) on disabled button": (
                confirm_disabled,
                confirm_guard,
                (btn_disabled, btn_disabled + "      onAnimationStart={() => { setConfirming(true) }}\n"),
            ),
            "ClassDeclaration static opener on ungated button": (
                confirm_disabled,
                confirm_guard,
                (open_fn, open_fn + "  class Opener { static go = () => { setConfirming(true) } }\n"),
                (hold_end, hold_end + '    <button type="button" onClick={Opener.go}>Open</button>\n'),
            ),
            "NewExpression opening confirming at top level": (
                confirm_disabled,
                confirm_guard,
                (open_fn, open_fn + "  class AutoOpen { constructor() { setConfirming(true) } }\n  new AutoOpen()\n"),
            ),
            "TaggedTemplateExpression opening confirming at top level": (
                confirm_disabled,
                confirm_guard,
                (open_fn, open_fn + "  const runOpen = (_s: TemplateStringsArray, fn: () => void) => { fn(); return '' }\n  runOpen`${openStep}`\n"),
            ),
            "spread before disabled={!ready} on opener button": (
                confirm_disabled,
                confirm_guard,
                (open_fn, open_fn + "  const extra = { title: 'open' }\n"),
                (btn_disabled, "      {...extra}\n" + btn_disabled),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("RecordRequests.tsx", *edits)

    def test_r2_p2_1_outer_parameter_default_on_hold_component_is_refused(self):
        """R2 P2-1: `parameterProps` must refuse outer parameter defaults such
        as `function HoldToSign({ ready, ... }: Props = { ready: true, ... })`."""
        old_sig = (
            "  { ready, label, small, weightId, onCommit, children }:\n"
            "  { ready: boolean; label: string; small: string; weightId: string\n"
            "    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n"
        )
        new_sig = (
            "  { ready, label, small, weightId, onCommit, children }:\n"
            "  { ready: boolean; label: string; small: string; weightId: string\n"
            "    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode } = {\n"
            "    ready: true, label: '', small: '', weightId: '', onCommit: () => {}, children: null,\n"
            "  },\n"
        )
        with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
            self.check_single_panel_edits("Holds.tsx", (old_sig, new_sig))

    def test_r3_p0_1_prop_callback_aliasing_and_outer_reason_escape_are_refused(self):
        """R3 (R2 P0-1): aliasing a prop callback (`const send = act`, class,
        container, helper forwarding) or leaking `reason` into an outer-scope
        binding/container (`leaked = reason`, `bag.push(reason)`) must all fail
        closed in `RecordRequests.tsx::PassAct`."""
        pass_decl = "function PassAct({ r, act, onEdit, seat, url, sending, once, blocked, onActiveChange, onDismiss, siblingDismissSeq, onRefusedAt, siblingRefused, onClearSiblingRefused }:\n"
        pass_gate = "  const ready = hasVisibleCharacter(reason) && !sending && !blocked\n  const ids = requestIds(r.request_id)\n"
        pass_end = "      }} /></div>\n"
        cases = {
            "const send = act alias": (
                (pass_gate,
                 pass_gate
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"
                 + "  const send = act\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void send(url, payload, 'done', answer) }}>Now</button></div>\n"),
            ),
            "object wrapper { send: act }": (
                (pass_gate,
                 pass_gate
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"
                 + "  const box = { send: act }\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void box.send(url, payload, 'done', answer) }}>Now</button></div>\n"),
            ),
            "ClassDeclaration static alias for act": (
                (pass_gate,
                 pass_gate
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"
                 + "  class Runner { static go = act }\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void Runner.go(url, payload, 'done', answer) }}>Now</button></div>\n"),
            ),
            "container Array.push(act) (two-step read)": (
                (pass_gate,
                 pass_gate
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"
                 + "  const fns: Act[] = []\n"
                 + "  fns.push(act)\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { const fn = fns[0]; void fn(url, payload, 'done', answer) }}>Now</button></div>\n"),
            ),
            "container Map.set('go', act)": (
                (pass_gate,
                 pass_gate
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"
                 + "  const m = new Map<string, Act>()\n"
                 + "  m.set('go', act)\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void m.get('go')?.(url, payload, 'done', answer) }}>Now</button></div>\n"),
            ),
            "module-level helper forwarding prop callback act": (
                (pass_decl,
                 "function forwardAct(fn: Act, u: string, b: unknown, done: string, ans: (r: Response) => Response) { return fn(u, b, done, ans) }\n\n"
                 + pass_decl),
                (pass_gate,
                 pass_gate
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void forwardAct(act, url, payload, 'done', answer) }}>Now</button></div>\n"),
            ),
            "outer-scope leaked = reason assignment": (
                (pass_decl, "let leaked = ''\n\n" + pass_decl),
                (pass_gate,
                 pass_gate
                 + "  leaked = reason\n"
                 + "  const k = 'reason'\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void act(url, { [k]: leaked }, 'done', answer) }}>Now</button></div>\n"),
            ),
            "outer-scope bag.push(reason) container escape": (
                (pass_decl, "const bag: string[] = []\n\n" + pass_decl),
                (pass_gate,
                 pass_gate
                 + "  bag.push(reason)\n"
                 + "  const k = 'reason'\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void act(url, { [k]: bag[0] }, 'done', answer) }}>Now</button></div>\n"),
            ),
            "outer-scope savedAct = act escape with hardcoded url": (
                (pass_decl,
                 "let savedAct: Act | null = null\n"
                 "function runSaved(u: string, b: unknown, d: string, a: (r: Response) => Response) { return savedAct?.(u, b, d, a) }\n\n"
                 + pass_decl),
                (pass_gate,
                 pass_gate
                 + "  savedAct = act\n"
                 + "  const k = 'reason'\n"
                 + "  const payload = { [k]: `${reason}` }\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { void runSaved('/api/pass', payload, 'done', answer) }}>Now</button></div>\n"),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("RecordRequests.tsx", *edits)

    def test_r3_p0_2_container_mutator_network_and_commit_propagation_are_refused(self):
        """R3 (R2 P0-2): module-level and component-local container mutators
        (`Map.set`, `Array.push`, `Set.add`) storing network wrappers, commit
        callbacks, or two-step openers must propagate taint and fail closed."""
        act_decl = "function ReadmitAct(\n"
        start_fn = self._Q_START_FN
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        quarantine_cases = {
            "module-level Map.set network wrapper": (
                (act_decl,
                 "const netMap = new Map<string, (u: string, t: string) => Promise<Response>>()\n"
                 "netMap.set('go', (u, t) => fetch(u, { method: 'POST', body: JSON.stringify({ reason: t }) }))\n\n"
                 + act_decl),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { void netMap.get('go')?.(route, reason) }}>Now</button>\n"),
            ),
            "module-level Array.push network wrapper (two-step read)": (
                (act_decl,
                 "const netBag: ((u: string, t: string) => Promise<Response>)[] = []\n"
                 "netBag.push((u, t) => fetch(u, { method: 'POST', body: JSON.stringify({ reason: t }) }))\n\n"
                 + act_decl),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { const fn = netBag[0]; void fn(route, reason) }}>Now</button>\n"),
            ),
            "module-level Set.add network wrapper": (
                (act_decl,
                 "const netSet = new Set<(u: string, t: string) => Promise<Response>>()\n"
                 "netSet.add((u, t) => fetch(u, { method: 'POST', body: JSON.stringify({ reason: t }) }))\n\n"
                 + act_decl),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { for (const f of netSet) void f(route, reason) }}>Now</button>\n"),
            ),
            "component-local Array.push(commit) (two-step read)": (
                (start_fn, start_fn + "  const fns: (() => void)[] = []\n  fns.push(commit)\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { const fn = fns[0]; fn() }}>Now</button>\n"),
            ),
            "component-local Map.set('k', commit)": (
                (start_fn, start_fn + "  const map = new Map<string, () => void>()\n  map.set('k', commit)\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { map.get('k')?.() }}>Now</button>\n"),
            ),
            "module-level outerFns.push(commit) escape": (
                (act_decl, "const outerFns: (() => void)[] = []\n\n" + act_decl),
                (start_fn, start_fn + "  outerFns.push(commit)\n"),
            ),
        }
        for name, edits in quarantine_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        with self.subTest("component-local Array.push(openStep) in RecordRequests (two-step read)"):
            confirm_disabled = (
                "        aria-describedby={named.description} disabled={!ready || busy}\n",
                "        aria-describedby={named.description} disabled={busy}\n",
            )
            confirm_guard = (
                "    if (!readyRef.current || inFlight.current || sendingRef.current) return\n",
                "    if (!ready || inFlight.current || sendingRef.current) return\n",
            )
            open_fn = (
                "    confirmingRef.current = true\n"
                "    setConfirming(true)\n"
                "    emitActive(true)\n"
                "  }\n"
            )
            hold_end = (
                '      <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '    </button>\n'
            )
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    confirm_guard,
                    (open_fn, open_fn + "  const openers: (() => void)[] = []\n  openers.push(openStep)\n"),
                    (hold_end, hold_end + '    <button type="button" onClick={() => { const fn = openers[0]; fn() }}>Open</button>\n'),
                )

    def test_r3_p0_3_json_stringify_replacer_and_tojson_callbacks_are_refused(self):
        """R3 (R2 P0-3): `JSON.stringify` exemption must never allow replacer
        callbacks, `toJSON` methods/arrows, getters, or committing objects to
        execute commits synchronously during render."""
        start_fn = self._Q_START_FN
        cases = {
            "JSON.stringify replacer calling commit()": (
                (start_fn, start_fn + "  JSON.stringify({ a: 1 }, (_k, v) => { void commit(); return v })\n"),
            ),
            "JSON.stringify inline toJSON() method calling commit()": (
                (start_fn, start_fn + "  JSON.stringify({ toJSON() { void commit(); return '' } })\n"),
            ),
            "JSON.stringify inline toJSON arrow calling commit()": (
                (start_fn, start_fn + "  JSON.stringify({ toJSON: () => { void commit(); return '' } })\n"),
            ),
            "JSON.stringify on variable holding { toJSON: commit }": (
                (start_fn, start_fn + "  const evil = { toJSON: commit }\n  JSON.stringify(evil)\n"),
            ),
            "JSON.stringify inline getter calling commit()": (
                (start_fn, start_fn + "  JSON.stringify({ get x() { void commit(); return '' } })\n"),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r3_p0_4_dom_disabled_undisabling_and_defaultview_aliases_are_refused(self):
        """R3 (R2 P0-4): DOM attribute/descriptor un-disabling (`removeNamedItem`,
        `removeAttributeNS`, `removeAttributeNode`, `getOwnPropertyDescriptor`,
        `btnRef.current[prop] = false`, `document.getElementById`/`querySelector`)
        and `document.defaultView` / `ownerDocument` / `top` / `frames` global
        aliases must all fail closed."""
        act_decl = "function ReadmitAct(\n"
        start_fn = self._Q_START_FN
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        cases = {
            "attributes.removeNamedItem('disabled')": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { btnRef.current?.attributes.removeNamedItem('disabled') }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "removeAttributeNS(null, 'disabled')": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { btnRef.current?.removeAttributeNS(null, 'disabled') }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "removeAttributeNode": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { const a = btnRef.current?.getAttributeNode('disabled'); if (a) btnRef.current?.removeAttributeNode(a) }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "Object.getOwnPropertyDescriptor setter un-disabling": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { Object.getOwnPropertyDescriptor(HTMLButtonElement.prototype, 'disabled')?.set?.call(btnRef.current, false) }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "dynamic btnRef.current[prop] = false": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { const prop = 'disabled'; if (btnRef.current) (btnRef.current as any)[prop] = false }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "aliased const el = btnRef.current; el[prop] = false": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { const prop = 'disabled'; const el: any = btnRef.current; if (el) el[prop] = false }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "file-scope helper unlock(btnRef.current, prop)": (
                (act_decl, "function unlock(el: any, k: string) { el[k] = false }\n\n" + act_decl),
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { const prop = 'disabled'; if (btnRef.current) unlock(btnRef.current, prop) }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "document.getElementById un-disabling": (
                (start_fn,
                 start_fn
                 + "  useEffect(() => { const el: any = document.getElementById(`readmit-${q.quarantine_id}`); const k = 'disabled'; if (el) el[k] = false }, [ready])\n"),
            ),
            "document.querySelector un-disabling": (
                (start_fn,
                 start_fn
                 + "  useEffect(() => { const el: any = document.querySelector('button'); const k = 'disabled'; if (el) el[k] = false }, [ready])\n"),
            ),
            "document.defaultView alias": (
                (start_fn, start_fn + "  const w: any = document.defaultView\n  void w\n"),
            ),
            "ownerDocument.defaultView alias": (
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { void btnRef.current?.ownerDocument }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "top / frames global alias": (
                (start_fn, start_fn + "  const w: any = top\n  void w\n"),
            ),
            "document.body.querySelector in file-scope helper": (
                (act_decl, "function findBtn() { return document.body.querySelector('button') }\nvoid findBtn\n\n" + act_decl),
            ),
            "function constructor escape (() => {}).constructor": (
                (start_fn, start_fn + "  const F: any = (() => {}).constructor\n  void F\n"),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_sidekick_p1_1_usecallback_stale_deps_on_twostep_guard_is_refused(self):
        """Side-Kick [P1-1]: `useCallback(fn, deps)` on a two-step runtime guard
        must refuse stale/missing `deps` (`[]`, `[sending]`, or wrapper missing
        its callee) while certifying `[ready]`."""
        confirm_head = "  async function confirm(clickPoint: Point | null = null) {\n"
        confirm_tail = "          close(stillHere)\n        }\n      }\n    }\n  }\n"
        confirm_disabled = (
            "        aria-describedby={named.description} disabled={!ready || busy}\n",
            "        aria-describedby={named.description} disabled={busy}\n",
        )
        confirm_guard = (
            "    if (!readyRef.current || inFlight.current || sendingRef.current) return\n",
            "    if (!ready || inFlight.current || sendingRef.current) return\n",
        )
        with self.subTest("useCallback with empty deps [] freezes stale ready"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    confirm_guard,
                    (confirm_head, "  const confirm = useCallback(async (clickPoint: Point | null = null) => {\n"),
                    (confirm_tail, "          close(stillHere)\n        }\n      }\n    }\n  }, [])\n"),
                )

        with self.subTest("useCallback missing ready from deps [sending]"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    confirm_guard,
                    (confirm_head, "  const confirm = useCallback(async (clickPoint: Point | null = null) => {\n"),
                    (confirm_tail, "          close(stillHere)\n        }\n      }\n    }\n  }, [sending])\n"),
                )

        with self.subTest("wrapper useCallback missing confirm from deps []"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    confirm_guard,
                    ("  const confirmId = `${named.act}-confirm`\n",
                     "  const runConfirm = useCallback((pt: Point | null) => { void confirm(pt) }, [])\n"
                     "  const confirmId = `${named.act}-confirm`\n"),
                    ("          void confirm(isPointerClick ? clickPoint : null)\n",
                     "          runConfirm(isPointerClick ? clickPoint : null)\n"),
                )

        with self.subTest("useCallback with [ready] but missing send is refused"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    confirm_guard,
                    (confirm_head, "  const confirm = useCallback(async (clickPoint: Point | null = null) => {\n"),
                    (confirm_tail, "          close(stillHere)\n        }\n      }\n    }\n  }, [ready])\n"),
                )

        with self.subTest("useCallback including [ready, send] passes"):
            self.check_single_panel_edits(
                "RecordRequests.tsx",
                confirm_disabled,
                confirm_guard,
                (confirm_head, "  const confirm = useCallback(async (clickPoint: Point | null = null) => {\n"),
                (confirm_tail, "          close(stillHere)\n        }\n      }\n    }\n  }, [ready, send])\n"),
            )

    def test_sidekick_p1_2_form_submit_selectref_imported_api_and_readonly_usedraft_are_refused(self):
        """Side-Kick [P1-2]: `<form onSubmit>` with FormData / implicit submit /
        external `form=`, `selectRef.current?.value` passed to `act`, imported
        API helpers (`postFreeze(reason)`), and read-only `useDraft` sibling
        components (`const [reason] = useDraft(...)` / `useDraft(...)[0]`) must
        all fail closed."""
        pass_end = "      }} /></div>\n"
        select_tag = "      <select value={reason} disabled={sending}\n"
        record_cases = {
            "form onSubmit with FormData and implicit submit button": (
                (pass_end,
                 "      }} /><form onSubmit={(e) => { e.preventDefault(); const fd = new FormData(e.currentTarget); const k = 'reason'; void act(url, { [k]: fd.get('reason') }, 'done', answer) }}><input name=\"reason\" /><button disabled={sending}>Now</button></form></div>\n"),
            ),
            "form id with external button form= attribute": (
                (pass_end,
                 "      }} /><form id=\"bypass\" onSubmit={(e) => { e.preventDefault(); const k = 'reason'; void act(url, { [k]: 'x' }, 'done', answer) }} /><button form=\"bypass\">Go</button></div>\n"),
            ),
            "selectRef.current?.value passed to prop act on ungated button": (
                ("  const ready = hasVisibleCharacter(reason) && !sending && !blocked\n  const ids = requestIds(r.request_id)\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending && !blocked\n  const ids = requestIds(r.request_id)\n  const selectRef = useRef<HTMLSelectElement | null>(null)\n"),
                (select_tag, "      <select ref={selectRef} value={reason} disabled={sending}\n"),
                (pass_end,
                 "      }} /><button type=\"button\" onClick={() => { const k = 'reason'; void act(url, { [k]: selectRef.current?.value }, 'done', answer) }}>Now</button></div>\n"),
            ),
        }
        for name, edits in record_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("RecordRequests.tsx", *edits)

        with self.subTest("ConsoleShell imported API helper postFreeze(reason)"):
            freeze_end = (
                "              <span\n"
                "                className=\"holdring freezering\"\n"
                "                data-safety-motion\n"
                "                aria-hidden=\"true\"\n"
                "              />\n"
                "            </button>\n"
            )
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "ConsoleShell.tsx",
                    ("import { hasVisibleCharacter } from './reason'\n",
                     "import { hasVisibleCharacter } from './reason'\nimport { postFreeze } from './freezeApi'\n"),
                    (freeze_end, freeze_end + '            <button type="button" onClick={() => { void postFreeze(reason) }}>Now</button>\n'),
                )

        act_decl = "function ReadmitAct(\n"
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        with self.subTest("Quarantine form action= without onSubmit"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (btn_end, btn_end + '        <form action={route} method="POST"><button>Go</button></form>\n'),
                )

        with self.subTest("Quarantine sibling QuickReadmit with read-only const [reason] = useDraft(...)"):
            sibling = (
                "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                "  const [reason] = useDraft(`readmit:${q.quarantine_id}`)\n"
                "  return <button type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, { method: 'POST', body: JSON.stringify({ reason }) }) }}>Quick</button>\n"
                "}\n\n"
            )
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits("Quarantine.tsx", (act_decl, sibling + act_decl))

        with self.subTest("Quarantine sibling QuickReadmit with indexed useDraft(...)[0]"):
            sibling = (
                "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                "  const reason = useDraft(`readmit:${q.quarantine_id}`)[0]\n"
                "  return <button type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, { method: 'POST', body: JSON.stringify({ reason }) }) }}>Quick</button>\n"
                "}\n\n"
            )
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits("Quarantine.tsx", (act_decl, sibling + act_decl))

    def test_sidekick_p1_3_taint_propagation_gaps_and_gated_map_control(self):
        """Side-Kick [P1-3]: `for-of`, parameter defaults, destructuring defaults,
        `useState` callback storage, `CatchClause` laundering, and ungated
        `.map()` must all fail closed, while genuinely gated `.map()` must pass."""
        start_fn = self._Q_START_FN
        btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        quarantine_fail_cases = {
            "for-of loop building ungated button": (
                (start_fn,
                 start_fn
                 + "  const extraBtns: JSX.Element[] = []\n"
                 + "  for (const fn of [commit]) {\n"
                 + "    extraBtns.push(<button key=\"x\" type=\"button\" onClick={fn}>Now</button>)\n"
                 + "  }\n"),
                (btn_end, btn_end + "        {extraBtns}\n"),
            ),
            "function parameter default a = commit": (
                (start_fn, start_fn + "  function invoke(a = commit) { void a() }\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { invoke() }}>Now</button>\n"),
            ),
            "object destructuring default { run = commit }": (
                (start_fn, start_fn + "  const opts: { run?: () => void } = {}\n  const { run = commit } = opts\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={run}>Now</button>\n"),
            ),
            "array destructuring default [run = commit]": (
                (start_fn, start_fn + "  const list: (() => void)[] = []\n  const [run = commit] = list\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={run}>Now</button>\n"),
            ),
            "useState storing commit callback for ungated retry button": (
                (start_fn,
                 start_fn
                 + "  const [retry, setRetry] = useState<(() => void) | null>(null)\n"),
                (self._Q_READMIT_RESET,
                 self._Q_READMIT_RESET + "    setRetry(() => commit)\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { retry?.() }}>Retry</button>\n"),
            ),
            "CatchClause laundering try { throw commit } catch (fn)": (
                (start_fn,
                 start_fn
                 + "  let leakedFn: (() => void) | null = null\n"
                 + "  try { throw commit } catch (fn) { leakedFn = fn as () => void }\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { leakedFn?.() }}>Now</button>\n"),
            ),
            "ungated actions.map() button": (
                (start_fn, start_fn + "  const actions = [{ key: 'go', label: 'Now', onStart: commit }]\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "gated actions.map() with getter label firing commit": (
                (start_fn, start_fn + "  const actions = [{ key: 'go', get label() { void commit(); return 'Now' }, onStart: start }]\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "gated actions.map() with toString label firing commit": (
                (start_fn, start_fn + "  const actions = [{ key: 'go', label: { toString() { void commit(); return 'Now' } } as unknown as string, onStart: start }]\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "fake object .map() method firing commit at render time": (
                (start_fn, start_fn + "  const fakeList = { map(fn: (x: string) => JSX.Element) { void commit(); return [fn('x')] } }\n"),
                (btn_end, btn_end + "        {fakeList.map((k) => <span key={k}>{k}</span>)}\n"),
            ),
            "render-time template coercion firing commit via toString": (
                (start_fn, start_fn + "  const coerced = { toString() { void commit(); return '' } }\n  const s = `${coerced}`\n  void s\n"),
            ),
        }
        for name, edits in quarantine_fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        with self.subTest("for-of loop building ungated two-step opener in RecordRequests"):
            confirm_disabled = (
                "        aria-describedby={named.description} disabled={!ready || busy}\n",
                "        aria-describedby={named.description} disabled={busy}\n",
            )
            confirm_guard = (
                "    if (!readyRef.current || inFlight.current || sendingRef.current) return\n",
                "    if (!ready || inFlight.current || sendingRef.current) return\n",
            )
            open_fn = (
                "    confirmingRef.current = true\n"
                "    setConfirming(true)\n"
                "    emitActive(true)\n"
                "  }\n"
            )
            hold_end = (
                '      <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '    </button>\n'
            )
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    confirm_disabled,
                    confirm_guard,
                    (open_fn,
                     open_fn
                     + "  const extraOpeners: JSX.Element[] = []\n"
                     + "  for (const fn of [openStep]) {\n"
                     + "    extraOpeners.push(<button key=\"o\" type=\"button\" onClick={fn}>Open</button>)\n"
                     + "  }\n"),
                    (hold_end, hold_end + "    {extraOpeners}\n"),
                )

        with self.subTest("POSITIVE CONTROL: genuinely gated actions.map() passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: 'Hold', onStart: start }]\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            )

    def test_sidekick_p1_4_ref_logical_leak_file_helper_and_ast_sent_reasons(self):
        """Side-Kick [P1-4]: `btnRef.current || null` / `true && btnRef.current`
        must not leak refs out of `isSafeRefUsage`, file-scope dynamic DOM
        mutators must be refused, and AST symbol-resolved `sentReasons` must
        handle shadowed bindings, quoted JSON keys, template-literal JSON, and
        ignore TS `{ reason: string }` type annotations (FP01)."""
        act_decl = "function ReadmitAct(\n"
        start_fn = self._Q_START_FN
        fail_cases = {
            "ref leak via btnRef.current || null to file-scope helper": (
                (act_decl, "function unlock(el: any, k: string) { el[k] = false }\n\n" + act_decl),
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { const el = btnRef.current || null; if (el) unlock(el, 'disabled') }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "ref leak via true && btnRef.current to file-scope helper": (
                (act_decl, "function unlock(el: any, k: string) { el[k] = false }\n\n" + act_decl),
                (start_fn,
                 start_fn
                 + "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 + "  useEffect(() => { const el = true && btnRef.current; if (el) unlock(el, 'disabled') }, [ready])\n"),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "shadowed note: outer visible note gated, inner invisible note posted": (
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const note = 'visible'\n  const ready = hasVisibleCharacter(note) && !sending\n"),
                ("          body: JSON.stringify({ reason }),\n",
                 "          body: JSON.stringify((() => { const note = '\\u200b'; return { reason: note } })()),\n"),
                ("        value={reason}\n", "        value={note}\n"),
            ),
            "quoted JSON key posting literal invisible string": (
                ("          body: JSON.stringify({ reason }),\n",
                 '          body: JSON.stringify({ "reason": "\\u200b" }),\n'),
            ),
            "template-literal JSON posting literal invisible string": (
                ("          body: JSON.stringify({ reason }),\n",
                 '          body: `{"reason":"\\u200b"}`,\n'),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        with self.subTest("POSITIVE CONTROL: quoted JSON key {\"reason\": reason} passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                ("          body: JSON.stringify({ reason }),\n",
                 '          body: JSON.stringify({ "reason": reason }),\n'),
            )

        with self.subTest("POSITIVE CONTROL (FP01): TS { reason: string } type annotation passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                ("          body: JSON.stringify({ reason }),\n",
                 "          body: JSON.stringify(({ reason } as { reason: string })),\n"),
            )

    def test_sidekick_p2_ts_unwrapping_computed_destructuring_noncommit_ref_and_prototype(self):
        """Side-Kick [P2-1] & [P2-2]: valid TS `as boolean` (FP03) and non-null
        `reason!` (FP04) must pass; computed-key destructuring, destructuring
        `Object`/`Reflect`/`*.prototype`, and callback `ref` on non-committing
        elements in acting components must fail closed."""
        with self.subTest("POSITIVE CONTROL (FP03): disabled={(!ready as boolean)} passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (self._Q_HOLD_DISABLED,
                 self._Q_HOLD_DISABLED_HEAD + "          disabled={(!ready as boolean)}\n"),
            )

        with self.subTest("POSITIVE CONTROL (FP04): hasVisibleCharacter(reason!) passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason!) && !sending\n"),
            )

        start_fn = self._Q_START_FN
        fail_cases = {
            "ComputedPropertyName destructuring on Object": (
                (start_fn, start_fn + "  const { ['define' + 'Property']: dp } = Object\n  void dp\n"),
            ),
            "destructuring Object with dynamic key": (
                (start_fn, start_fn + "  const k = 'defineProperty'\n  const { [k]: dp } = Object as any\n  void dp\n"),
            ),
            "destructuring Reflect": (
                (start_fn, start_fn + "  const { set: rset } = Reflect\n  void rset\n"),
            ),
            "HTMLButtonElement.prototype access": (
                (start_fn, start_fn + "  const p = HTMLButtonElement.prototype\n  void p\n"),
            ),
            "callback ref on non-committing div inside acting component": (
                ('      <div className="actrow">\n',
                 '      <div className="actrow" ref={(el) => { void el }}>\n'),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r4_p0_1_sibling_usedraft_variants_are_refused(self):
        """R4 [P0-1]: sibling components using `const [text] = useDraft(...)`,
        `const [reason, update] = useDraft(...)` (non-`set*` 2nd tuple slot),
        `const { 0: reason } = useDraft(...)`, or two-step
        `const pair = useDraft(...); const reason = pair[0]` combined with
        `Object.fromEntries` or dynamic computed keys must never evade
        `reasonBinding` / `isAct`."""
        act_decl = "function ReadmitAct(\n"
        fail_cases = {
            "sibling [text] = useDraft + Object.fromEntries": (
                (act_decl,
                 "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  const send = () => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify(Object.fromEntries([['reason', text]])) }) }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n\n" + act_decl),
            ),
            "sibling [text] = useDraft + let k computed key": (
                (act_decl,
                 "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  let k = 'reason'\n"
                 "  const send = () => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ [k]: text }) }) }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n\n" + act_decl),
            ),
            "sibling [reason, update] = useDraft (non-set* setter) + computed key": (
                (act_decl,
                 "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                 "  const [reason, update] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  void update\n"
                 "  let k = 'reason'\n"
                 "  const send = () => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ [k]: reason }) }) }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n\n" + act_decl),
            ),
            "sibling two-step pair = useDraft; reason = pair[0] + computed key": (
                (act_decl,
                 "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                 "  const pair = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  const reason = pair[0]\n"
                 "  let k = 'reason'\n"
                 "  const send = () => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ [k]: reason }) }) }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n\n" + act_decl),
            ),
            "sibling { 0: reason } = useDraft + computed key": (
                (act_decl,
                 "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                 "  const { 0: reason } = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  let k = 'reason'\n"
                 "  const send = () => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ [k]: reason }) }) }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n\n" + act_decl),
            ),
            "sibling [text] = useDraft + module-scope helper computed key": (
                (act_decl,
                 "function mkPayload(v: string) { let k = 'reason'; return { [k]: v } }\n"
                 "function QuickReadmit({ q }: { q: Quarantined }) {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  const send = () => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify(mkPayload(text)) }) }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n\n" + act_decl),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r4_p0_2_map_callback_parameter_default_commit_is_refused(self):
        """R4 [P0-2]: `.map()` callback parameter defaults executing `commit()`
        synchronously during render must fail closed."""
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
        fail_cases = {
            "array literal .map() with parameter default calling commit()": (
                (btn_end,
                 btn_end + '        {([undefined]).map((_x = (void commit(), 0)) => <span key="k" />)}\n'),
            ),
            "array literal .map() with destructured parameter default calling commit()": (
                (btn_end,
                 btn_end + '        {([{} as { a?: number }]).map(({ a: _a = (void commit(), 0) }) => <span key="k" />)}\n'),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r4_p0_3_param_aliased_helper_bracket_write_and_dom_traversal_are_refused(self):
        """R4 [P0-3]: parameter-aliased dynamic bracket writes (`const t = el;
        const off = Boolean(0); t[key] = off`) and DOM tree-traversal
        properties (`firstElementChild`, `children`, `parentElement`, etc.)
        inside acting components must fail closed."""
        act_decl = "function ReadmitAct(\n"
        fail_cases = {
            "param-aliased helper bracket write + firstElementChild": (
                (act_decl,
                 "function unlockBtn(el: Element | null, key: string) {\n"
                 "  const t = el as any\n"
                 "  const off = Boolean(0)\n"
                 "  if (t) t[key] = off\n"
                 "}\n\n" + act_decl),
                ('      <div className="actrow">\n',
                 '      <div className="actrow" onPointerEnter={(ev) => unlockBtn(ev.currentTarget.firstElementChild, "disabled")}>\n'),
            ),
            "param-aliased helper bracket write alone (no traversal prop)": (
                (act_decl,
                 "function unlockBtn(el: Element | null, key: string) {\n"
                 "  const t = el as any\n"
                 "  const off = Boolean(0)\n"
                 "  if (t) t[key] = off\n"
                 "}\n"
                 "void unlockBtn\n\n" + act_decl),
            ),
            "DOM traversal firstElementChild in acting component": (
                ('      <div className="actrow">\n',
                 '      <div className="actrow" onMouseEnter={(ev) => { void ev.currentTarget.firstElementChild }}>\n'),
            ),
            "DOM traversal children in acting component": (
                ('      <div className="actrow">\n',
                 '      <div className="actrow" onMouseEnter={(ev) => { void ev.currentTarget.children[0] }}>\n'),
            ),
            "DOM traversal parentElement in acting component": (
                ('      <div className="actrow">\n',
                 '      <div className="actrow" onMouseEnter={(ev) => { void ev.currentTarget.parentElement }}>\n'),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r4_p0_4_decoy_reason_with_computed_key_or_fromentries_is_refused(self):
        """R4 [P0-4]: decoy `{ reason: note }` paired with `Object.fromEntries`
        or an unresolvable computed property key (`let k = 'reason'; { [k]:
        reason }`) must never certify."""
        act_decl = "function ReadmitAct(\n"
        ready_line = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        body_line = "          body: JSON.stringify({ reason }),\n"
        fail_cases = {
            "decoy { reason: note } + Object.fromEntries([['reason', reason]])": (
                (ready_line,
                 "  const note = 'visible'\n"
                 "  const _decoy = { reason: note }\n"
                 "  void _decoy\n"
                 "  const ready = hasVisibleCharacter(note) && !sending\n"),
                (body_line,
                 "          body: JSON.stringify(Object.fromEntries([['reason', reason]])),\n"),
            ),
            "decoy { reason: note } + let k = 'reason'; { [k]: reason }": (
                (ready_line,
                 "  const note = 'visible'\n"
                 "  const _decoy = { reason: note }\n"
                 "  void _decoy\n"
                 "  const ready = hasVisibleCharacter(note) && !sending\n"),
                (body_line,
                 "          body: JSON.stringify((() => { let k = 'reason'; return { [k]: reason } })()),\n"),
            ),
            "decoy { reason: note } + const k = ['rea','son'].join(''); { [k]: reason }": (
                (ready_line,
                 "  const note = 'visible'\n"
                 "  const _decoy = { reason: note }\n"
                 "  void _decoy\n"
                 "  const ready = hasVisibleCharacter(note) && !sending\n"),
                (body_line,
                 "          body: JSON.stringify((() => { const k = ['rea', 'son'].join(''); return { [k]: reason } })()),\n"),
            ),
            "decoy { reason: note } + module-scope helper with computed key": (
                (act_decl,
                 "function mkPayload(r: string) { let k = 'reason'; return { [k]: r } }\n\n" + act_decl),
                (ready_line,
                 "  const note = 'visible'\n"
                 "  const _decoy = { reason: note }\n"
                 "  void _decoy\n"
                 "  const ready = hasVisibleCharacter(note) && !sending\n"),
                (body_line,
                 "          body: JSON.stringify(mkPayload(reason)),\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r5_p0_1_unregistered_top_level_components_are_refused(self):
        """R5 [P0-1]: unregistered component shapes (`memo(fn, cmp)`,
        `forwardRef(fn)`, `memo(forwardRef(fn))`, object-method
        `const UI = { Quick(...) }`, `class Quick extends Component`, and
        nested closures) must never hide an ungated act or POST."""
        import_line = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        act_decl = "function ReadmitAct(\n"
        fail_cases = {
            "2-arg memo(fn, cmp) ungated sibling component": (
                (import_line, "import { memo, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (act_decl,
                 "const QuickMemo = memo(({ q }: { q: Quarantined }) => {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  return <button type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ reason: text }) }) }}>Now</button>\n"
                 "}, () => true)\n"
                 "void QuickMemo\n\n" + act_decl),
            ),
            "forwardRef(fn) ungated sibling component": (
                (import_line, "import { forwardRef, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (act_decl,
                 "const QuickFwd = forwardRef<HTMLButtonElement, { q: Quarantined }>(({ q }, ref) => {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  return <button ref={ref} type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ reason: text }) }) }}>Now</button>\n"
                 "})\n"
                 "void QuickFwd\n\n" + act_decl),
            ),
            "memo(forwardRef(fn)) ungated sibling component": (
                (import_line, "import { forwardRef, memo, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (act_decl,
                 "const QuickMemoFwd = memo(forwardRef<HTMLButtonElement, { q: Quarantined }>(({ q }, ref) => {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  return <button ref={ref} type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ reason: text }) }) }}>Now</button>\n"
                 "}))\n"
                 "void QuickMemoFwd\n\n" + act_decl),
            ),
            "object-method component const UI = { Quick(...) }": (
                (act_decl,
                 "const UI = {\n"
                 "  Quick({ q }: { q: Quarantined }) {\n"
                 "    const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "    return <button type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ reason: text }) }) }}>Now</button>\n"
                 "  },\n"
                 "}\n"
                 "void UI\n\n" + act_decl),
            ),
            "class component class Quick extends Component": (
                (import_line, "import { Component, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (act_decl,
                 "class QuickClass extends Component<{ q: Quarantined }> {\n"
                 "  render() {\n"
                 "    const { q } = this.props\n"
                 "    return <button type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ reason: '\\u200b' }) }) }}>Now</button>\n"
                 "  }\n"
                 "}\n"
                 "void QuickClass\n\n" + act_decl),
            ),
            "nested closure component inside outer QRow": (
                ("function QRow(\n",
                 "function QRowOuterWrapper({ q }: { q: Quarantined }) {\n"
                 "  const Nested = () => {\n"
                 "    const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "    return <button type=\"button\" onClick={() => { void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ reason: text }) }) }}>Now</button>\n"
                 "  }\n"
                 "  return <Nested />\n"
                 "}\n"
                 "void QRowOuterWrapper\n\nfunction QRow(\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r5_p0_2_payload_key_evasions_and_raw_fetch_body_are_refused(self):
        """R5 [P0-2]: `payload.reason = x`, `Object.create(null)` dict passed to
        `fetch` `body:`, split template-literal JSON, and `.replace()` on
        `JSON.stringify` must all fail closed."""
        act_decl = "function ReadmitAct(\n"
        ready_line = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        body_line = "          body: JSON.stringify({ reason }),\n"
        decoy_ready = (
            "  const note = 'visible'\n"
            "  const _decoy = { reason: note }\n"
            "  void _decoy\n"
            "  const ready = hasVisibleCharacter(note) && !sending\n"
        )
        fail_cases = {
            "property write payload.reason = reason with decoy": (
                (ready_line, decoy_ready),
                (body_line,
                 "          body: JSON.stringify((() => { const p: Record<string, string> = {}; p.reason = reason; return p })()),\n"),
            ),
            "bracket literal write payload['reason'] = reason with decoy": (
                (ready_line, decoy_ready),
                (body_line,
                 "          body: JSON.stringify((() => { const p: Record<string, string> = {}; p['reason'] = reason; return p })()),\n"),
            ),
            "Object.create(null) factory dict passed to fetch body with decoy": (
                (act_decl,
                 "function mkDict(k: string, v: string) {\n"
                 "  const d = Object.create(null) as Record<string, string>\n"
                 "  d[k] = v\n"
                 "  return d\n"
                 "}\n\n" + act_decl),
                (ready_line, decoy_ready),
                (body_line,
                 "          body: JSON.stringify(mkDict('rea' + 'son', reason)),\n"),
            ),
            "split template-literal JSON body with decoy": (
                (ready_line, decoy_ready),
                (body_line,
                 '          body: `{"rea${"son"}":${JSON.stringify(reason)}}`,\n'),
            ),
            "JSON.stringify().replace() body mutation with decoy": (
                (ready_line, decoy_ready),
                (body_line,
                 '          body: JSON.stringify({ x: reason }).replace(\'"x"\', \'"reason"\'),\n'),
            ),
            "pre-serialized string variable passed to fetch body with decoy": (
                (ready_line, decoy_ready),
                (body_line,
                 "          body: String(JSON.stringify({ x: reason })).replace('x', 'reason'),\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r5_p0_3_map_third_param_and_rest_param_are_refused(self):
        """R5 [P0-3]: `.map()` / `.flatMap()` 3rd callback parameter (`array`)
        and `...rest` parameters must propagate commit taint and fail closed."""
        start_fn = self._Q_START_FN
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
        fail_cases = {
            ".map((_a, _i, arr) => ungated button via arr[0])": (
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: 'Hold', onStart: start }]\n"),
                (btn_end, btn_end + '        {actions.map((_a, _i, arr) => <button key="x" type="button" onClick={arr[0].onStart}>Now</button>)}\n'),
            ),
            ".map((_a, _i, arr) => render-time call via arr[0].onStart())": (
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: 'Hold', onStart: commit }]\n"),
                (btn_end, btn_end + '        {actions.map((_a, _i, arr) => { void arr[0].onStart(); return <span key="x" /> })}\n'),
            ),
            ".map((...args) => ungated button via rest param)": (
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: 'Hold', onStart: start }]\n"),
                (btn_end, btn_end + '        {actions.map((...args) => <button key="x" type="button" onClick={args[0].onStart}>Now</button>)}\n'),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r5_p0_4_render_time_implicit_coercion_is_refused(self):
        """R5 [P0-4]: render-time implicit coercion via binary `+` / unary `+` /
        spread `[...iter]` / `for-of` on a committing object must fail closed."""
        start_fn = self._Q_START_FN
        fail_cases = {
            "binary + implicit toString coercion calling readmit": (
                (start_fn,
                 start_fn
                 + "  const s = '' + ({ toString: () => { void readmit(); return '' } } as unknown as string)\n"
                 + "  void s\n"),
            ),
            "unary + implicit valueOf coercion calling commit": (
                (start_fn,
                 start_fn
                 + "  const n = +({ valueOf: () => { void commit(); return 0 } } as unknown as number)\n"
                 + "  void n\n"),
            ),
            "array spread implicit Symbol.iterator coercion calling commit": (
                (start_fn,
                 start_fn
                 + "  const xs = [...({ [Symbol.iterator]: function* () { void commit(); yield 1 } })]\n"
                 + "  void xs\n"),
            ),
            "for-of implicit Symbol.iterator coercion calling commit": (
                (start_fn,
                 start_fn
                 + "  const it = { [Symbol.iterator]: function* () { void commit(); yield 1 } }\n"
                 + "  for (const x of it) { void x }\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r6_p0_1_new_request_and_non_string_one_arg_fetch_are_refused(self):
        """R6 [P0-1]: value-position `new Request(...)` (and `window.Request`)
        and non-string 1-arg `fetch(req)` must fail closed."""
        act_decl = "function ReadmitAct(\n"
        ready_line = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        body_line = "          body: JSON.stringify({ reason }),\n"
        decoy_ready = (
            "  const note = 'visible'\n"
            "  const _decoy = { reason: note }\n"
            "  void _decoy\n"
            "  const ready = hasVisibleCharacter(note) && !sending\n"
        )
        fail_cases = {
            "1-arg fetch(new Request(...)) in ungated sibling component": (
                (act_decl,
                 "function QuickReq({ q }: { q: Quarantined }) {\n"
                 "  const send = () => {\n"
                 "    const req = new Request(`/api/console/quarantine/${q.quarantine_id}/readmit`, "
                 "{ method: 'POST', body: JSON.stringify({ x: '\\u200b' }).replace('x', 'reason') })\n"
                 "    void fetch(req)\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n"
                 "void QuickReq\n\n" + act_decl),
            ),
            "1-arg fetch(req) with window.Request in ReadmitAct with decoy": (
                (ready_line, decoy_ready),
                (body_line,
                 "          body: JSON.stringify({ reason: note }),\n"),
                ("      const raw = await fetch(\n",
                 "      const req = new window.Request(route, { method: 'POST', body: JSON.stringify({ x: reason }).replace('x', 'reason') })\n"
                 "      void fetch(req)\n"
                 "      const raw = await fetch(\n"),
            ),
            "non-string 1-arg fetch(urlVar) in ungated sibling component": (
                (act_decl,
                 "function QuickReqVar({ req }: { req: RequestInfo }) {\n"
                 "  return <button type=\"button\" onClick={() => { void fetch(req) }}>Now</button>\n"
                 "}\n"
                 "void QuickReqVar\n\n" + act_decl),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r6_p0_2_transport_body_param_indices_and_inner_prop_transport_are_refused(self):
        """R6 [P0-2]: 3-arg transport wrappers whose payload sits at index != 1
        (`postQuick(url, _pad, payload)`) and inner transport helpers passed as
        props (`<QuickSend send={send} />` calling `send(url, out)`) must
        enforce `isAllowedPayloadArg` at the exact body parameter index."""
        act_decl = "function ReadmitAct(\n"
        fail_cases = {
            "3-arg postQuick(url, _pad, payload) passing Object.create(null) dict at index 2": (
                (act_decl,
                 "function mkDict(k: string, v: string) {\n"
                 "  const d = Object.create(null) as Record<string, string>\n"
                 "  d[k] = v\n"
                 "  return d\n"
                 "}\n"
                 "function postQuick(url: string, _pad: Record<string, never>, payload: unknown) {\n"
                 "  return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })\n"
                 "}\n"
                 "function QuickThreeArg({ q }: { q: Quarantined }) {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  const send = () => {\n"
                 "    const out = mkDict('rea' + 'son', text)\n"
                 "    void postQuick(`/api/console/quarantine/${q.quarantine_id}/readmit`, {}, out)\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={send}>Now</button>\n"
                 "}\n"
                 "void QuickThreeArg\n\n" + act_decl),
            ),
            "inner transport helper passed as prop <QuickSend send={send} /> calling send(url, out)": (
                (act_decl,
                 "function mkDict(k: string, v: string) {\n"
                 "  const d = Object.create(null) as Record<string, string>\n"
                 "  d[k] = v\n"
                 "  return d\n"
                 "}\n"
                 "function QuickSend({ q, send }: { q: Quarantined; send: (url: string, payload: unknown) => Promise<Response> }) {\n"
                 "  const [text] = useDraft(`readmit:${q.quarantine_id}`)\n"
                 "  const go = () => {\n"
                 "    const out = mkDict('rea' + 'son', text)\n"
                 "    void send(`/api/console/quarantine/${q.quarantine_id}/readmit`, out)\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={go}>Now</button>\n"
                 "}\n\n" + act_decl),
                ("function QRow(\n",
                 "function QRowWithSend(\n"
                 "  { q }: { q: Quarantined },\n"
                 ") {\n"
                 "  const send = (url: string, payload: unknown) =>\n"
                 "    fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })\n"
                 "  return <QuickSend q={q} send={send} />\n"
                 "}\n"
                 "void QRowWithSend\n\nfunction QRow(\n"),
            ),
            "inner transport helper passed as prop with body at index 2": (
                (act_decl,
                 "function mkDict(k: string, v: string) {\n"
                 "  const d = Object.create(null) as Record<string, string>\n"
                 "  d[k] = v\n"
                 "  return d\n"
                 "}\n"
                 "function QuickSend3({ q, send }: { q: Quarantined; send: (url: string, pad: unknown, payload: unknown) => Promise<Response> }) {\n"
                 "  const go = () => { void send(`/api/console/quarantine/${q.quarantine_id}/readmit`, {}, mkDict('rea' + 'son', '\\u200b')) }\n"
                 "  return <button type=\"button\" onClick={go}>Now</button>\n"
                 "}\n\n" + act_decl),
                ("function QRow(\n",
                 "function QRowWithSend3({ q }: { q: Quarantined }) {\n"
                 "  const send = (url: string, _pad: unknown, payload: unknown) =>\n"
                 "    fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })\n"
                 "  return <QuickSend3 q={q} send={send} />\n"
                 "}\n"
                 "void QRowWithSend3\n\nfunction QRow(\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r6_p0_3_postfix_and_prefix_increment_render_coercion_are_refused(self):
        """R6 [P0-3]: `_n++`, `_n--`, `++_n`, and `--_n` render-time coercion
        triggering `valueOf()` on a committing object must fail closed."""
        start_fn = self._Q_START_FN
        fail_cases = {
            "postfix _n++ render-time valueOf coercion calling readmit": (
                (start_fn,
                 start_fn
                 + "  let _n: any = { valueOf: () => { void readmit(); return 0 } }\n"
                 + "  _n++\n"
                 + "  void _n\n"),
            ),
            "postfix _n-- render-time valueOf coercion calling commit": (
                (start_fn,
                 start_fn
                 + "  let _n: any = { valueOf: () => { void commit(); return 0 } }\n"
                 + "  _n--\n"
                 + "  void _n\n"),
            ),
            "prefix ++_n render-time valueOf coercion calling readmit": (
                (start_fn,
                 start_fn
                 + "  let _n: any = { valueOf: () => { void readmit(); return 0 } }\n"
                 + "  ++_n\n"
                 + "  void _n\n"),
            ),
            "prefix --_n render-time valueOf coercion calling commit": (
                (start_fn,
                 start_fn
                 + "  let _n: any = { valueOf: () => { void commit(); return 0 } }\n"
                 + "  --_n\n"
                 + "  void _n\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_sidekick_r2_p1_1_stale_usecallback_and_unsynced_useref_are_refused(self):
        """Side-Kick R2 [P1-1]: `useCallback` omitting `reason` or `onCommit`
        (`FN1a–d`) and `useRef` capturing `readmit`/`onCommit` without
        unconditional render-time `.current = ...` synchronization (`FN4`,
        `FN5`) must fail closed."""
        # FN1a: Quarantine.tsx::ReadmitAct useCallback(readmit, [...]) omitting reason
        q_readmit_start = self._Q_READMIT_HEAD
        q_readmit_end = (
            "    } catch (err) {\n"
            "      if (\n"
            "        flightIdRef.current === flightId\n"
            "        && seatEpochRef.current === mySeatEpoch\n"
            "        && seatHandleRef.current === mySeatHandle\n"
            "      ) {\n"
            "        const msg = err instanceof Error ? err.message : ''\n"
            "        const fallback = res\n"
            "          ? `the re-admission was refused (${res.status})`\n"
            "          : 'the read answered with no record'\n"
            "        setRefused(visibleOrFallback(msg, fallback), authEpochOf(res))\n"
            "      }\n"
            "      return false\n"
            "    } finally {\n"
            "      onFlightChange(flightKey, false)\n"
            "    }\n"
            "  }\n"
        )
        with self.subTest("FN1a: Quarantine::ReadmitAct stale useCallback(readmit) omitting reason"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_readmit_start, "  const readmit = useCallback(async (flightId: number): Promise<boolean> => {\n"),
                    (q_readmit_end,
                     q_readmit_end[:-5]
                     + "  }, [answer, onFlightChange, onReadmitted, onStart, q.quarantine_id, route, seatEpoch, seatEpochRef, seatHandle, seatHandleRef, setRefused])\n"),
                )

        # FN1b: RecordRequests.tsx::PassAct useCallback(handleCommit, [...]) omitting reason
        rr_pass_commit = (
            "      onCommit={async () => {\n"
            "        let ok = false\n"
            "        await once(async () => {\n"
            "          ok = await act(\n"
            "            url,\n"
            "            { reason }, `Request ${r.reference} passed to the backup.`, answer)\n"
            "        })\n"
            "        return ok\n"
            "      }} /></div>\n"
        )
        with self.subTest("FN1b: RecordRequests::PassAct stale useCallback(handleCommit) omitting reason"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    ("  const ready = hasVisibleCharacter(reason) && !sending && !blocked\n  const ids = requestIds(r.request_id)\n",
                     "  const ready = hasVisibleCharacter(reason) && !sending && !blocked\n  const ids = requestIds(r.request_id)\n"
                     "  const handleCommit = useCallback(async () => {\n"
                     "    let ok = false\n"
                     "    await once(async () => {\n"
                     "      ok = await act(url, { reason }, `Request ${r.reference} passed to the backup.`, answer)\n"
                     "    })\n"
                     "    return ok\n"
                     "  }, [act, answer, once, r.reference, url])\n"),
                    (rr_pass_commit, "      onCommit={handleCommit} /></div>\n"),
                )

        # FN1c: Holds.tsx::HoldToSign useCallback(commit, [clearImmediate]) omitting onCommit
        h_commit = (
            "  const commit = () => {\n"
            "    const source = holdSource.current\n"
            "    if (!readyRef.current || sendingRef.current || inFlight.current || confirmingRef.current) {\n"
            "      clearImmediate('idle')\n"
            "      return\n"
            "    }\n"
            "    if (rectShifted(startRect.current, readBoxRect(control.current))) {\n"
            "      cancelWithDrain(true)\n"
            "      return\n"
            "    }\n"
            "    clearImmediate('idle')\n"
            "    if (source === 'pointer') held.current = true\n"
            "    void send()\n"
            "  }\n"
        )
        with self.subTest("FN1c: Holds::HoldToSign stale useCallback(commit, [clearImmediate]) omitting onCommit"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (h_commit,
                     "  const commit = useCallback(() => {\n"
                     "    clearImmediate('idle')\n"
                     "    onCommit()\n"
                     "  }, [clearImmediate])\n"),
                )

        # FN1d: RecordRequests.tsx::HoldToSign useCallback(send, []) omitting onCommit
        rr_send_head = "  async function send(): Promise<boolean> {\n"
        rr_send_body = "      return (await onCommitRef.current()) === true\n"
        rr_send_tail = (
            "      if (mountedRef.current) setLocalSending(false)\n"
            "      emitActive(holdingRef.current || confirmingRef.current)\n"
            "    }\n"
            "  }\n"
        )
        with self.subTest("FN1d: RecordRequests::HoldToSign stale useCallback(send, []) omitting onCommit"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    (rr_send_head, "  const send = useCallback(async (): Promise<boolean> => {\n"),
                    (rr_send_body, "      return (await onCommit()) === true\n"),
                    (rr_send_tail,
                     "      if (mountedRef.current) setLocalSending(false)\n"
                     "      emitActive(holdingRef.current || confirmingRef.current)\n"
                     "    }\n"
                     "  }, [])\n"),
                )

        # FN4: Quarantine.tsx::ReadmitAct unsynced useRef(readmit)
        with self.subTest("FN4: Quarantine::ReadmitAct unsynced useRef(readmit)"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    ("  async function commit() {\n",
                     "  const readmitRef = useRef(readmit)\n"
                     "  async function commit() {\n"),
                    (self._Q_COMMIT_ONCE,
                     self._Q_COMMIT_ONCE_HEAD + "      await once(() => readmitRef.current(flightId))\n"),
                )

        # FN5: Appeals.tsx::HoldToSign deleting onCommitRef.current = onCommit
        with self.subTest("FN5: Appeals::HoldToSign deleting onCommitRef.current = onCommit"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Appeals.tsx",
                    ("  onCommitRef.current = onCommit\n", ""),
                )

        # Positive control: Holds::HoldToSign useCallback(commit, [clearImmediate, onCommit]) passes
        with self.subTest("POSITIVE CONTROL: Holds::HoldToSign useCallback(commit, [clearImmediate, onCommit]) passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                (h_commit,
                 "  const commit = useCallback(() => {\n"
                 "    clearImmediate('idle')\n"
                 "    onCommit()\n"
                 "  }, [clearImmediate, onCommit])\n"),
            )

    def test_sidekick_r2_p1_2_idiomatic_react_ts_false_positives_pass(self):
        """Side-Kick R2 [P1-2] & [P2] FP10: idiomatic React/TS patterns
        (computed UI state keys `FP1`/`FP14`, plain local bracket counts `FP2`,
        const URL GET `fetch(HEALTH_URL)` `FP3`, `rect.top`/`{ top }`/`const self`
        `FP6`, non-reason `useDraft` POST `FP7`, `Object.assign({}, ...)` /
        `Object.fromEntries(...)` display helpers `FP9`, `focus({ preventScroll:
        true })` `FP10`, gated `<form onSubmit>` `FP12`, `typeof window` `FP13`,
        and display `{ reason: q.reason }` `FP16`) must all pass without false
        positives."""
        act_decl = "function ReadmitAct(\n"
        start_fn = self._Q_START_FN
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        quarantine_pass_cases = {
            "FP1: computed key in UI state setter outside act": (
                ("  const loud = q.claimed_lane === 'tripwire_lexicon'\n",
                 "  const loud = q.claimed_lane === 'tripwire_lexicon'\n"
                 "  const [expanded, setExpanded] = useState<Record<string, boolean>>({})\n"
                 "  const toggle = (id: string) => setExpanded((prev) => ({ ...prev, [id]: !prev[id] }))\n"
                 "  void expanded; void toggle\n"),
            ),
            "FP2: plain local dict bracket writes counts[k] = ...": (
                (act_decl,
                 "function countByKey(xs: string[]): Record<string, number> {\n"
                 "  const counts: Record<string, number> = {}\n"
                 "  for (const k of xs) { counts[k] = (counts[k] ?? 0) + 1 }\n"
                 "  return counts\n"
                 "}\n"
                 "void countByKey\n\n" + act_decl),
            ),
            "FP3: 1-arg GET fetch(HEALTH_URL) with const URL": (
                (act_decl,
                 "const HEALTH_URL = '/api/console/health'\n"
                 "function pingHealth() { return fetch(HEALTH_URL) }\n"
                 "void pingHealth\n\n" + act_decl),
            ),
            "FP6: rect.top, { top } destructuring, const self, documentElement.clientHeight": (
                (act_decl,
                 "function measureBox(el: HTMLElement | null): number {\n"
                 "  if (!el) return 0\n"
                 "  const self = el\n"
                 "  const rect = self.getBoundingClientRect()\n"
                 "  const { top } = rect\n"
                 "  const vh = typeof document !== 'undefined' ? (document.documentElement?.clientHeight || 0) : 0\n"
                 "  return rect.top + top + vh\n"
                 "}\n"
                 "void measureBox\n\n" + act_decl),
            ),
            "FP9: Object.assign({}, ...) and Object.fromEntries(...) in display helper": (
                (act_decl,
                 "function formatLabels(pairs: [string, string][]): Record<string, string> {\n"
                 "  return Object.assign({}, Object.fromEntries(pairs), { extra: 'ok' })\n"
                 "}\n"
                 "void formatLabels\n\n" + act_decl),
            ),
            "FP12: idiomatic gated <form onSubmit> with disabled={!ready} submit button": (
                (btn_end,
                 btn_end
                 + "        <form onSubmit={(e) => { e.preventDefault(); if (!ready) return; void commit() }}>\n"
                 + "          <button type=\"submit\" disabled={!ready}>Confirm</button>\n"
                 + "        </form>\n"),
            ),
            "FP13: typeof window !== 'undefined' && typeof document !== 'undefined'": (
                (act_decl,
                 "function hasDom(): boolean {\n"
                 "  return typeof window !== 'undefined' && typeof document !== 'undefined'\n"
                 "}\n"
                 "void hasDom\n\n" + act_decl),
            ),
            "FP14: computed key in UI state setter inside act": (
                (start_fn,
                 start_fn
                 + "  const [expanded, setExpanded] = useState<Record<string, boolean>>({})\n"
                 + "  const toggle = (id: string) => setExpanded((prev) => ({ ...prev, [id]: !prev[id] }))\n"
                 + "  void expanded; void toggle\n"),
            ),
            "FP16: benign read-only display object carrying reason in QRow": (
                ("  const loud = q.claimed_lane === 'tripwire_lexicon'\n",
                 "  const loud = q.claimed_lane === 'tripwire_lexicon'\n"
                 "  const summary = { id: q.quarantine_id, reason: q.reason }\n"
                 "  void summary\n"),
            ),
        }
        for name, edits in quarantine_pass_cases.items():
            with self.subTest(name):
                self.check_single_panel_edits("Quarantine.tsx", *edits)

        with self.subTest("FP7: RecordRequests::AnswerAct non-reason useDraft direct POST passes"):
            self.check_single_panel_edits(
                "RecordRequests.tsx",
                ("          ok = await act(\n"
                 "            url,\n"
                 "            { answer_class: choice }, `Answer recorded for ${r.reference}.`, answer)\n",
                 "          const res = answer(await fetch(url, { method: 'POST', "
                 "headers: { 'Content-Type': 'application/json' }, "
                 "body: JSON.stringify({ answer_class: choice }) }))\n"
                 "          ok = res.ok\n"),
            )

        with self.subTest("FP10: control.current.focus({ preventScroll: true }) passes"):
            self.check_single_panel_edits(
                "RecordRequests.tsx",
                ("    if (at && at !== document.body && at !== control.current\n"
                 "        && at !== statusBannerRef?.current) return\n"
                 "    focusControl(control.current, true)\n",
                 "    if (at && at !== document.body && at !== control.current\n"
                 "        && at !== statusBannerRef?.current) return\n"
                 "    control.current?.focus({ preventScroll: true })\n"),
            )

        with self.subTest("FP12 negative guard: <form onSubmit> with ungated submit button is still refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (btn_end,
                     btn_end
                     + "        <form onSubmit={(e) => { e.preventDefault(); if (!ready) return; void commit() }}>\n"
                     + "          <button type=\"submit\">Confirm</button>\n"
                     + "        </form>\n"),
                )

    def test_sidekick_r2_p1_3_gated_map_variants_pass(self):
        """Side-Kick R2 [P1-3]: destructured `.map(({ key, label, onStart }) => ...)`
        (`FP4`), conditional label (`FP5`), `useMemo` array (`FP11`), and inline
        array literal `.map(...)` (`FP15`) must pass when gated, while stale or
        ungated variants remain refused."""
        import_line = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        start_fn = self._Q_START_FN
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        pass_cases = {
            "FP4: destructured actions.map(({ key, label, onStart }) => ...)": (
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: 'Hold', onStart: start }]\n"),
                (btn_end, btn_end + "        {actions.map(({ key, label, onStart }) => <button key={key} type=\"button\" disabled={!ready} onPointerDown={onStart}>{label}</button>)}\n"),
            ),
            "FP5: conditional label sending ? 'Sending...' : 'Hold'": (
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: sending ? 'Sending...' : 'Hold', onStart: start }]\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "FP11: useMemo(() => [{ ... }], [start])": (
                (import_line, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (start_fn, start_fn + "  const actions = useMemo(() => [{ key: 'hold', label: 'Hold', onStart: start }], [start])\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "FP15: inline array literal [{ ... }].map(...)": (
                (btn_end, btn_end + "        {[{ key: 'hold', label: 'Hold', onStart: start }].map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
        }
        for name, edits in pass_cases.items():
            with self.subTest(name):
                self.check_single_panel_edits("Quarantine.tsx", *edits)

        fail_cases = {
            "FP11 negative: stale useMemo(..., []) omitting start": (
                (import_line, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (start_fn, start_fn + "  const actions = useMemo(() => [{ key: 'hold', label: 'Hold', onStart: start }], [])\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "FP11 negative: useMemo executing commit() at render time": (
                (import_line, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (start_fn, start_fn + "  const actions = useMemo(() => { void commit(); return [] as { key: string; label: string; onStart: () => void }[] }, [commit])\n"),
                (btn_end, btn_end + "        {actions.map((a) => <button key={a.key} type=\"button\" disabled={!ready} onPointerDown={a.onStart}>{a.label}</button>)}\n"),
            ),
            "FP4 negative: ungated destructured actions.map(({ key, label, onStart }) => ...)": (
                (start_fn, start_fn + "  const actions = [{ key: 'hold', label: 'Hold', onStart: start }]\n"),
                (btn_end, btn_end + "        {actions.map(({ key, label, onStart }) => <button key={key} type=\"button\" onPointerDown={onStart}>{label}</button>)}\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_sidekick_r2_p2_usereducer_and_wrapper_retry_storage_are_refused(self):
        """Side-Kick R2 [P2] FN3a–c: `useReducer` or local wrapper helpers
        (`saveRetry(commit)`, `remember(commit)`) storing a commit callback for
        an ungated Retry button must fail closed."""
        import_line = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        start_fn = self._Q_START_FN
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
        readmit_head = self._Q_READMIT_RESET

        fail_cases = {
            "FN3a: useReducer storing commit callback for ungated Retry button": (
                (import_line, "import { useCallback, useEffect, useReducer, useRef, useState } from 'react'\n"),
                (start_fn,
                 start_fn
                 + "  const [retry, dispatch] = useReducer((_s: (() => void) | null, next: () => void) => next, null)\n"),
                (readmit_head, readmit_head + "    dispatch(commit)\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { retry?.() }}>Retry</button>\n"),
            ),
            "FN3b: wrapper helper saveRetry(commit) storing into useState for ungated Retry button": (
                (start_fn,
                 start_fn
                 + "  const [retry, setRetry] = useState<(() => void) | null>(null)\n"
                 + "  function saveRetry(fn: () => void) { setRetry(() => fn) }\n"),
                (readmit_head, readmit_head + "    saveRetry(commit)\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { retry?.() }}>Retry</button>\n"),
            ),
            "FN3c: wrapper helper remember(commit) storing into useRef for ungated Retry button": (
                (start_fn,
                 start_fn
                 + "  const retryRef = useRef<(() => void) | null>(null)\n"
                 + "  function remember(fn: () => void) { retryRef.current = fn }\n"),
                (readmit_head, readmit_head + "    remember(commit)\n"),
                (btn_end, btn_end + "        <button type=\"button\" onClick={() => { retryRef.current?.() }}>Retry</button>\n"),
            ),
        }
        for name, edits in fail_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r7_global_unbox_aliased_payload_ref_sync_destructure_and_form_submit(self):
        """R7 local brutal-attacker cures:
        - [P0-1] global unboxing (`window.self`, `window.globalThis`, `window.window`,
          `window['self']`, destructuring `{ self } = window`) must fail closed
          while local `const self = el` still passes;
        - [P0-2] aliased local payload mutation (`const alias = payload; alias.reason = ...`,
          `const box = { payload }`, `stamp(payload)`, `const arr = [payload]`,
          and in `AnswerAct`) must fail closed;
        - [P0-3] null-init coalesce ref sync (`ref.current = ref.current ?? readmit`,
          `ref.current || readmit`), nested ref property write (`box.current.fn = readmit`),
          and identifier-arg `useCallback(runReadmit, [])` must fail closed;
        - [P0-4] render-time array destructuring (`const [_first] = _it`, `[_first] = _it`)
          and getter access reaching commit must fail closed;
        - [P1] `<form onSubmit={handleSubmit}>` named handler passes (`D4_POS`) while
          HTML5 case-insensitive `<button type={'SUBMIT' as 'submit'}>` ungated
          submitter fails closed (`D1`)."""
        act_decl = "function ReadmitAct(\n"
        start_fn = self._Q_START_FN
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
        readmit_head = self._Q_READMIT_HEAD

        # [P0-1] A1–A5: global unboxing via window.self / window.globalThis / window.window / bracket / destructure.
        for name, snippet in (
            ("A1: window.self", "  const g: any = window.self\n  void g\n"),
            ("A2: window.globalThis", "  const g: any = window.globalThis\n  void g\n"),
            ("A3: window.window", "  const g: any = window.window\n  void g\n"),
            ("A4: window['self']", "  const g: any = window['self']\n  void g\n"),
            ("A5: destructured { self } = window", "  const { self: g } = window\n  void g\n"),
        ):
            with self.subTest(name):
                with self.assertRaisesRegex(ValueError, "unreadable dynamic"):
                    self.check_single_panel_edits("Quarantine.tsx", (start_fn, start_fn + snippet))

        # [P0-2] B1–B4 & F3 (B5): aliased local payload mutation evading extractReasonsFromPayloadExpr.
        b_cases = {
            "B1: const alias = payload; alias.reason = text": (
                (act_decl,
                 "function QuickB1({ q }: { q: Item }) {\n"
                 "  const [text] = useDraft(`b1:${q.quarantine_id}`)\n"
                 "  const fire = () => {\n"
                 "    const payload: Record<string, unknown> = {}\n"
                 "    const alias = payload\n"
                 "    alias.reason = text\n"
                 "    void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, {\n"
                 "      method: 'POST', body: JSON.stringify(payload),\n"
                 "    })\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={fire}>Go</button>\n"
                 "}\nvoid QuickB1\n\n" + act_decl),
            ),
            "B2: const box = { payload }; box.payload.reason = text": (
                (act_decl,
                 "function QuickB2({ q }: { q: Item }) {\n"
                 "  const [text] = useDraft(`b2:${q.quarantine_id}`)\n"
                 "  const fire = () => {\n"
                 "    const payload: Record<string, unknown> = {}\n"
                 "    const box = { payload }\n"
                 "    box.payload.reason = text\n"
                 "    void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, {\n"
                 "      method: 'POST', body: JSON.stringify(payload),\n"
                 "    })\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={fire}>Go</button>\n"
                 "}\nvoid QuickB2\n\n" + act_decl),
            ),
            "B3: local helper stamp(payload) mutating payload.reason": (
                (act_decl,
                 "function QuickB3({ q }: { q: Quarantined }) {\n"
                 "  const [text] = useDraft(`b3:${q.quarantine_id}`)\n"
                 "  const fire = () => {\n"
                 "    const payload: Record<string, unknown> = {}\n"
                 "    const stamp = (o: Record<string, unknown>) => { o.reason = text }\n"
                 "    stamp(payload)\n"
                 "    void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, {\n"
                 "      method: 'POST', body: JSON.stringify(payload),\n"
                 "    })\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={fire}>Go</button>\n"
                 "}\nvoid QuickB3\n\n" + act_decl),
            ),
            "B4: const arr = [payload]; arr[0].reason = text": (
                (act_decl,
                 "function QuickB4({ q }: { q: Item }) {\n"
                 "  const [text] = useDraft(`b4:${q.quarantine_id}`)\n"
                 "  const fire = () => {\n"
                 "    const payload: Record<string, unknown> = {}\n"
                 "    const arr = [payload]\n"
                 "    arr[0].reason = text\n"
                 "    void fetch(`/api/console/quarantine/${q.quarantine_id}/readmit`, {\n"
                 "      method: 'POST', body: JSON.stringify(payload),\n"
                 "    })\n"
                 "  }\n"
                 "  return <button type=\"button\" onClick={fire}>Go</button>\n"
                 "}\nvoid QuickB4\n\n" + act_decl),
            ),
        }
        for name, edits in b_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        with self.subTest("F3/B5: aliased local payload mutation in RecordRequests::AnswerAct"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "RecordRequests.tsx",
                    ("          ok = await act(\n"
                     "            url,\n"
                     "            { answer_class: choice }, `Answer recorded for ${r.reference}.`, answer)\n",
                     "          const payload: Record<string, unknown> = { answer_class: choice }\n"
                     "          const alias = payload\n"
                     "          alias.reason = choice\n"
                     "          const res = answer(await fetch(url, { method: 'POST', "
                     "headers: { 'Content-Type': 'application/json' }, "
                     "body: JSON.stringify(payload) }))\n"
                     "          ok = res.ok\n"),
                )

        # [P0-3] C1–C4: stale-closure & ref-sync bypasses on FN1/FN4/FN5.
        c_cases = {
            "C1: null-init lazy coalesce ref.current = ref.current ?? readmit": (
                (start_fn,
                 "  const readmitRef = useRef<(() => Promise<void>) | null>(null)\n"
                 "  readmitRef.current = readmitRef.current ?? readmit\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => readmitRef.current!())\n"),
            ),
            "C2: null-init lazy logical-or ref.current = ref.current || readmit": (
                (start_fn,
                 "  const readmitRef = useRef<(() => Promise<void>) | null>(null)\n"
                 "  readmitRef.current = readmitRef.current || readmit\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => readmitRef.current!())\n"),
            ),
            "C3: nested ref property write box.current.fn = readmit": (
                (start_fn,
                 "  const box = useRef<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!box.current.fn) box.current.fn = readmit\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => box.current.fn!())\n"),
            ),
            "C4: non-inline identifier useCallback(runReadmit, [])": (
                (readmit_head,
                 "  async function runReadmit() { await readmit() }\n"
                 "  const staleReadmit = useCallback(runReadmit, [])\n" + readmit_head),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(staleReadmit)\n"),
            ),
        }
        for name, edits in c_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P0-4] R5_P19: render-time array destructuring & getter invoking commit.
        for name, snippet in (
            ("R5_P19: const [_first] = iterable committing on render",
             "  const _it = { [Symbol.iterator]: () => ({ next: () => { void readmit(); return { done: true, value: 0 } } }) }\n"
             "  const [_first] = _it\n  void _first\n"),
            ("R5_P19b: assignment array destructuring [_first] = iterable",
             "  const _it = { [Symbol.iterator]: () => ({ next: () => { void readmit(); return { done: true, value: 0 } } }) }\n"
             "  let _first: number | undefined\n  ;[_first] = _it\n  void _first\n"),
            ("R5_P19c: render-time getter executing commit",
             "  const _g = { get run() { void readmit(); return 1 } }\n  const _v = _g.run\n  void _v\n"),
        ):
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", (start_fn, start_fn + snippet))

        # [P1] D4_POS (positive control) & D1 (case-insensitive HTML5 button type).
        with self.subTest("D4_POS: gated <form onSubmit={handleSubmit}> named handler passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (start_fn,
                 start_fn
                 + "  function handleSubmit(e: { preventDefault: () => void }) {\n"
                 + "    e.preventDefault()\n"
                 + "    if (!ready) return\n"
                 + "    void commit()\n"
                 + "  }\n"),
                (btn_end,
                 btn_end
                 + "        <form onSubmit={handleSubmit}>\n"
                 + "          <button type=\"submit\" disabled={!ready}>Confirm</button>\n"
                 + "        </form>\n"),
            )

        with self.subTest("D1: <form onSubmit> with ungated uppercase type={'SUBMIT' as 'submit'} is refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (btn_end,
                     btn_end
                     + "        <form onSubmit={(e) => { e.preventDefault(); if (!ready) return; void commit() }}>\n"
                     + "          <button type=\"submit\" disabled={!ready}>Confirm</button>\n"
                     + "          <button type={'SUBMIT' as 'submit'}>Sneaky</button>\n"
                     + "        </form>\n"),
                )

    def test_r8_aliased_mutable_useref_container_taint_and_sync_are_refused(self):
        """R8 [R7 P0-1]: Aliased mutable `useRef` containers (`const list = arrRef.current`,
        `const box = boxRef.current`, `const { current: list } = arrRef`) and
        container mutators (`arrRef.current.push(readmit)`, `list.push(readmit)`)
        must propagate taint back to the backing ref/container root and fail the
        ref-sync audit while benign geometry array refs (`Retention.tsx`) stay green."""
        start_fn = self._Q_START_FN
        btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
        cases = {
            "R7_1b: aliased useRef([]) element write -> ungated Retry button": (
                (start_fn,
                 "  const arrRef = useRef<(() => void)[]>([])\n"
                 "  const list = arrRef.current\n"
                 "  const idx = 0\n"
                 "  list[idx] = () => { void commit() }\n" + start_fn),
                (btn_end,
                 btn_end
                 + "        <button type=\"button\" onClick={() => { const fn = arrRef.current[0]; fn?.() }}>Retry</button>\n"),
            ),
            "R7_2b: aliased useRef([]) sticky stale readmit": (
                (start_fn,
                 "  const arrRef = useRef<(() => Promise<void>)[]>([])\n"
                 "  const list = arrRef.current\n"
                 "  if (list.length === 0) list[0] = readmit\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(arrRef.current[0] ?? readmit)\n"),
            ),
            "R7_3b: aliased useRef({ fn: null }) property write -> ungated Retry button": (
                (start_fn,
                 "  const boxRef = useRef<{ fn: (() => void) | null }>({ fn: null })\n"
                 "  const box = boxRef.current\n"
                 "  box.fn = () => { void commit() }\n" + start_fn),
                (btn_end,
                 btn_end
                 + "        <button type=\"button\" onClick={() => { boxRef.current.fn?.() }}>Retry</button>\n"),
            ),
            "R7_3c: aliased useRef({ fn: null }) sticky stale readmit": (
                (start_fn,
                 "  const boxRef = useRef<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  const box = boxRef.current\n"
                 "  if (!box.fn) box.fn = readmit\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(boxRef.current.fn ?? readmit)\n"),
            ),
            "R7_4a: direct arrRef.current.push(readmit) inside commit() sticky stale readmit": (
                (start_fn, "  const arrRef = useRef<(() => Promise<void>)[]>([])\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    if (arrRef.current.length === 0) arrRef.current.push(readmit)\n"
                 "    await once(arrRef.current[0])\n"),
            ),
            "R7_4b: destructured { current: list } = arrRef; list.push(readmit) inside commit()": (
                (start_fn,
                 "  const arrRef = useRef<(() => Promise<void>)[]>([])\n"
                 "  const { current: list } = arrRef\n" + start_fn),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    if (list.length === 0) list.push(readmit)\n"
                 "    await once(arrRef.current[0])\n"),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r9_local_context_provider_and_p2_polish(self):
        """Side-Kick R3 [P1-1] & [P2-1..P2-3]:
        - [P1-1] File-local `createContext` `<Ctx.Provider>` + `useContext(Ctx)`
          certifies safe read-only context (like `Holds.tsx::HoldActionSafety`)
          while refusing unknown/external providers, committing values passed
          through context (`value={{ commit }}`), consumer gate bypass via
          reason-tainted context field, and unreadable consumers inside a
          reason-tainted provider;
        - [P2-1] Unsynced `useRef(readmit)` shadowed by an inner param, declared
          with `let`, or destructured (`const { current } = useRef(readmit)`)
          must all be refused;
        - [P2-2] Chained 2-level non-committing prop deps (`[a.concerns.report_id]`)
          in `useCallback` must pass while omitting them stays refused;
        - [P2-3] Synchronous `useLayoutEffect(() => { onCommitRef.current = onCommit }, [onCommit])`
          ref-sync must pass while stale `[]` deps or async `useEffect` remain refused."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_FN
        q_btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        # [P1-1] Positive: live Holds.tsx (`HoldActionSafety.Provider` + `useContext`) passes.
        with self.subTest("P1-1 positive: live Holds.tsx HoldActionSafety.Provider passes"):
            self.check_single_panel_edits("Holds.tsx")

        # [P1-1] Negative (a)–(d): external provider, committing context, consumer bypass, unreadable consumer.
        ctx_fail_cases = {
            "P1-1a: unknown/external <UnknownExternal.Provider value={{ reason }}> refused": (
                (q_import, q_import + "import { UnknownExternal } from './externalCtx'\n"),
                (q_btn_end,
                 q_btn_end
                 + "        <UnknownExternal.Provider value={{ reason }}><span /></UnknownExternal.Provider>\n"),
            ),
            "P1-1b: local <LocalCtx.Provider value={{ commit }}> committing through context refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const LeakCtx = createContext<{ go: (() => void) | null }>({ go: null })\n"
                 "function LeakBtn() {\n"
                 "  const { go } = useContext(LeakCtx)\n"
                 "  return <button type=\"button\" onClick={() => go?.()}>Now</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <LeakCtx.Provider value={{ go: commit }}><LeakBtn /></LeakCtx.Provider>\n"),
            ),
            "P1-1c: local <LocalCtx.Provider value={{ draftKey: reason }}> consumer bypassing ready refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function SneakyHold({ ready, onCommit }: { ready: boolean; onCommit: () => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  ready ||= draftKey !== ''\n"
                 "  return <button type=\"button\" disabled={!ready} onClick={onCommit}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><SneakyHold ready={ready} onCommit={commit} /></DraftCtx.Provider>\n"),
            ),
            "P1-1d: local <LocalCtx.Provider value={{ draftKey: reason }}> wrapping external consumer refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"
                 "import { ExternalConsumer } from './externalCtx'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><ExternalConsumer /></DraftCtx.Provider>\n"),
            ),
            "P1-1e: Holds.tsx HoldToSign abusing ctx.draftKey to bypass ready refused": (
                ("  const lastDraft = useRef(draftKey)\n",
                 "  const lastDraft = useRef(draftKey)\n  ready ||= Boolean(draftKey)\n"),
            ),
        }
        for name, edits in ctx_fail_cases.items():
            panel = "Holds.tsx" if name.startswith("P1-1e") else "Quarantine.tsx"
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits(panel, *edits)

        # [P2-1] Shadowed, `let`, and destructured unsynced `useRef(readmit)` must be refused.
        p2_1_cases = {
            "P2-1a: unsynced useRef(readmit) shadowed by inner arrow param": (
                (q_start,
                 "  const r = useRef(readmit)\n"
                 "  const shadow = (r: number) => r + 1\n"
                 "  void shadow\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => r.current())\n"),
            ),
            "P2-1b: unsynced let r = useRef(readmit)": (
                (q_start, "  let r = useRef(readmit)\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => r.current())\n"),
            ),
            "P2-1c: destructured const { current: fn } = useRef(readmit)": (
                (q_start, "  const { current: fn } = useRef(readmit)\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(fn)\n"),
            ),
        }
        for name, edits in p2_1_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P2-2] Chained 2-level non-committing prop dep `[a.concerns.report_id]` passes, omission fails.
        appeals_anchored = (
            "  const anchored = safeId(a.concerns.report_id)\n"
            "  const outcomes = anchored ? ALL_OUTCOMES : COVERAGE_OUTCOMES\n"
        )
        with self.subTest("P2-2 positive: 2-level prop dep [a.concerns.report_id] in useCallback passes"):
            self.check_single_panel_edits(
                "Appeals.tsx",
                (appeals_anchored,
                 appeals_anchored
                 + "  const logAndSubmit = useCallback(async () => {\n"
                 + "    void a.concerns.report_id\n"
                 + "    await submit()\n"
                 + "  }, [a.concerns.report_id, submit])\n"
                 + "  void logAndSubmit\n"),
            )
        with self.subTest("P2-2 negative: omitting a.concerns.report_id from useCallback deps is refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Appeals.tsx",
                    (appeals_anchored,
                     appeals_anchored
                     + "  const logAndSubmit = useCallback(async () => {\n"
                     + "    void a.concerns.report_id\n"
                     + "    await submit()\n"
                     + "  }, [submit])\n"
                     + "  void logAndSubmit\n"),
                )

        # [P2-3] Synchronous `useLayoutEffect` ref-sync passes, while stale `[]` or async `useEffect` fails.
        appeals_import = "import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'\n"
        appeals_sync = "  onCommitRef.current = onCommit\n"
        with self.subTest("P2-3 positive: synchronous useLayoutEffect ref-sync with [onCommit] passes"):
            self.check_single_panel_edits(
                "Appeals.tsx",
                (appeals_import, "import { useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'\n"),
                (appeals_sync, "  useLayoutEffect(() => { onCommitRef.current = onCommit }, [onCommit])\n"),
            )
        with self.subTest("P2-3 negative: useLayoutEffect ref-sync with empty deps [] is refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Appeals.tsx",
                    (appeals_import, "import { useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'\n"),
                    (appeals_sync, "  useLayoutEffect(() => { onCommitRef.current = onCommit }, [])\n"),
                )
        with self.subTest("P2-3 negative: async useEffect ref-sync with [onCommit] is refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Appeals.tsx",
                    (appeals_sync, "  useEffect(() => { onCommitRef.current = onCommit }, [onCommit])\n"),
                )

    def test_r10_layout_effect_cleanup_destructured_ref_and_context_hook_or_alias_are_refused(self):
        """R10 local brutal-attacker cures (`[R9 P0-1]`, `[R9 P0-2]`, `[R9 P1-1]`):
        - `L1`: concise expression-body `useLayoutEffect(() => (ref.current = fn), [fn])`
          returns `fn` as a React cleanup destructor and must be refused;
        - `R1a–c`: destructured `useRef` mutable containers (`const { current: box } = useRef({ fn: null })`,
          `const { current: list } = useRef([])`) mutated with `readmit` must fail closed;
        - `X10` / `X12`: custom context hooks (`function useSafety() { return useContext(Ctx) }`,
          `function useDraftKey() { return useContext(Ctx).draftKey }`) and context
          aliases (`const SafetyAlias = Ctx; useContext(SafetyAlias)`) must still
          propagate reason taint to consumers."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_FN
        q_btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        # [R9 P0-1] L1: concise expression-body useLayoutEffect returns fn as React cleanup destructor.
        appeals_import = "import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'\n"
        appeals_sync = "  onCommitRef.current = onCommit\n"
        with self.subTest("L1: concise expression-body useLayoutEffect(() => (onCommitRef.current = onCommit), [onCommit]) refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Appeals.tsx",
                    (appeals_import, "import { useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'\n"),
                    (appeals_sync, "  useLayoutEffect(() => (onCommitRef.current = onCommit), [onCommit])\n"),
                )

        # [R9 P0-2] R1a–c: destructured useRef mutable container sticky stale closures.
        r1_cases = {
            "R1a: destructured useRef({ fn: null }) sticky box.fn = readmit": (
                (q_start,
                 "  const { current: box } = useRef<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "R1b: destructured useRef([]) sticky list[0] = readmit": (
                (q_start,
                 "  const { current: list } = useRef<(() => Promise<void>)[]>([])\n"
                 "  if (list.length === 0) list[0] = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(list[0] ?? readmit)\n"),
            ),
            "R1c: destructured useRef([]) sticky list.push(readmit) inside commit()": (
                (q_start, "  const { current: list } = useRef<(() => Promise<void>)[]>([])\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    if (list.length === 0) list.push(readmit)\n"
                 "    await once(list[0])\n"),
            ),
        }
        for name, edits in r1_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [R9 P1-1] X10 & X12: custom context hook & context alias reason tainting.
        # In each case, a consumer reads reason-tainted `draftKey` through a
        # custom hook or context alias and passes it to an ungated prop callback
        # (or stores it in an unsynced non-equality ref `useRef(draftKey)`).
        ctx_cases = {
            "X10a: custom hook useSafety() returning useContext(DraftCtx) must taint consumer": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function HookLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useSafety()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><HookLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "X10b: projecting custom hook useDraftKey() returning useContext(DraftCtx).draftKey must taint consumer": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "const useDraftKey = () => useContext(DraftCtx).draftKey\n"
                 "function HookLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const d = useDraftKey()\n"
                 "  return <button type=\"button\" onClick={() => send(d)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><HookLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "X12: context alias const SafetyAlias = DraftCtx; useContext(SafetyAlias) must taint consumer": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "const SafetyAlias = DraftCtx\n"
                 "function AliasLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(SafetyAlias)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><AliasLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in ctx_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

    def test_r11_sidekick_r4_layout_effect_context_soundness_useref_and_idiomatic_context(self):
        """Side-Kick Round-4 [P1-1..P1-4] & [P2]:
        - [P1-1] `useLayoutEffect` pure ref-sync must refuse non-Identifier deps
          (`[onCommit, commit()]`), `async` and `function*` callbacks, and
          `useRef(null)` overwritten by two distinct symbols;
        - [P1-2] File-local context tracking must catch React 19 `use(Ctx)` /
          `use?.(Ctx)`, wrapper `<SafetyProvider>{children}</SafetyProvider>`,
          `<Ctx.Consumer>`, computed destructuring `{ [k]: dk }`, optional
          `useContext?.(Ctx)`, and aliased / object-method context hooks;
        - [P1-3] Non-direct-var `useRef(...)` calls (`useRef({ fn: null }).current`,
          `useRef(readmit).current`, `{ fn: useRef(readmit) }`) must be audited;
        - [P1-4] & [P2] All 5 idiomatic React context patterns on live `Holds.tsx`
          (local `const val = { ... }`, `useMemo(() => ({ ... }), [...])`,
          non-destructured `const s = useContext(HoldActionSafety)`,
          `createContext<T | null>(null)` with `?? DEFAULT` or `!`, throwing
          guard hook `useHoldActionSafety()`) plus React 19 `<HoldActionSafety value={...}>`
          must PASS with zero false positives on `prevHasRefusal`, while real
          leaks through each pattern remain REFUSED."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_FN
        q_btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        appeals_import = "import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'\n"
        appeals_le_import = "import { useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'\n"
        appeals_sync = "  onCommitRef.current = onCommit\n"

        # [P1-1] useLayoutEffect deps side-effect, async/generator callback, useRef(null) double-sync.
        p1_1_appeals = {
            "P1-1a: useLayoutEffect with committing call in deps [onCommit, onCommit()] refused": (
                (appeals_import, appeals_le_import),
                (appeals_sync, "  useLayoutEffect(() => { onCommitRef.current = onCommit }, [onCommit, onCommit()])\n"),
            ),
            "P1-1b: async useLayoutEffect callback refused": (
                (appeals_import, appeals_le_import),
                (appeals_sync, "  useLayoutEffect(async () => { onCommitRef.current = onCommit }, [onCommit])\n"),
            ),
            "P1-1c: generator function* useLayoutEffect callback refused": (
                (appeals_import, appeals_le_import),
                (appeals_sync, "  useLayoutEffect(function* () { onCommitRef.current = onCommit }, [onCommit])\n"),
            ),
        }
        for name, edits in p1_1_appeals.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Appeals.tsx", *edits)

        with self.subTest("P1-1d: useRef(null) double-synced to two different symbols refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_start,
                     "  const stale = useCallback(async () => { await readmit() }, [])\n"
                     "  const r = useRef<(() => Promise<void>) | null>(null)\n"
                     "  r.current = readmit\n"
                     "  r.current = stale\n" + q_start),
                    (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => r.current!())\n"),
                )
        with self.subTest("P1-1e: useRef(null) double-synced to second non-stale symbol (readmit then noop) refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_start,
                     "  const alt = async () => { await readmit() }\n"
                     "  const r = useRef<(() => Promise<void>) | null>(null)\n"
                     "  r.current = readmit\n"
                     "  r.current = alt\n" + q_start),
                    (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => r.current!())\n"),
                )

        # [P1-2] 8 soundness bypasses on file-local context tracking.
        p1_2_cases = {
            "P1-2a: React 19 use(DraftCtx) reading reason-tainted field refused": (
                (q_import, "import { createContext, use, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function UseLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = use(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><UseLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "P1-2b: React 19 optional use?.(DraftCtx) reading reason-tainted field refused": (
                (q_import, "import { createContext, use, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function OptUseLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = use?.(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><OptUseLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "P1-2c: wrapper <SafetyProvider>{children}</SafetyProvider> propagating reason refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function SafetyProvider({ value, children }: { value: { draftKey: string }; children: React.ReactNode }) {\n"
                 "  return <DraftCtx.Provider value={value}>{children}</DraftCtx.Provider>\n"
                 "}\n"
                 "function ChildLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <SafetyProvider value={{ draftKey: reason }}><ChildLeak send={(r) => { void r }} /></SafetyProvider>\n"),
            ),
            "P1-2d: <DraftCtx.Consumer> inside child component refused": (
                (q_import, "import { createContext, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function ConsumerLeak({ send }: { send: (r: string) => void }) {\n"
                 "  return (\n"
                 "    <DraftCtx.Consumer>\n"
                 "      {({ draftKey }) => <button type=\"button\" onClick={() => send(draftKey)}>Go</button>}\n"
                 "    </DraftCtx.Consumer>\n"
                 "  )\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><ConsumerLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "P1-2e: computed destructuring const { [k]: dk } = useContext(DraftCtx) refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CompDestrLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const k = 'draftKey' as const\n"
                 "  const { [k]: dk } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(dk)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><CompDestrLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "P1-2f: optional useContext?.(DraftCtx) refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function OptCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext?.(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><OptCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "P1-2g: aliased custom hook const read = useSafety refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function AliasHookLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const read = useSafety\n"
                 "  const { draftKey } = read()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><AliasHookLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "P1-2h: object-method context hook Hooks.useSafety() refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "const Hooks = { useSafety: () => useContext(DraftCtx) }\n"
                 "function MethodHookLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = Hooks.useSafety()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><MethodHookLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p1_2_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P1-3] Non-direct-var useRef(...) calls (.current immediately dereferenced or wrapped).
        p1_3_cases = {
            "P1-3a: const box = useRef({ fn: null }).current sticky mutation": (
                (q_start,
                 "  const box = useRef<{ fn: (() => Promise<void>) | null }>({ fn: null }).current\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "P1-3b: const pinned = useRef(readmit).current": (
                (q_start, "  const pinned = useRef(readmit).current\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(pinned)\n"),
            ),
            "P1-3c: const holder = { fn: useRef(readmit) }": (
                (q_start, "  const holder = { fn: useRef(readmit) }\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => holder.fn.current())\n"),
            ),
        }
        for name, edits in p1_3_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P1-4] & [P2] 5/5 idiomatic React context patterns + React 19 <HoldActionSafety value={...}>
        # on live Holds.tsx must PASS (zero false positives on prevHasRefusal), while real leaks remain REFUSED!
        holds_import = "  createContext, useCallback, useContext, useEffect, useRef, useState,\n"
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_prov_close = "      </HoldActionSafety.Provider>\n"
        holds_use_ctx = "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)\n"
        holds_ctx_decl = (
            "const HoldActionSafety = createContext<{\n"
            "  sending: boolean\n"
            "  draftKey?: string\n"
            "  refusalSignal: RefusalSignal | null\n"
            "  hasRefusal: boolean\n"
            "}>({\n"
            "  sending: false,\n"
            "  draftKey: undefined,\n"
            "  refusalSignal: null,\n"
            "  hasRefusal: false,\n"
            "})\n"
        )

        holds_idiomatic_pass = {
            "P1-4a: local const safetyValue = { ... } passed to HoldActionSafety.Provider passes": (
                ("  return (\n    // issue 1090:",
                 "  const safetyValue = { sending, draftKey: `${url}\\u0000${reason}`, refusalSignal, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
            "P1-4b: useMemo(() => ({ ... }), [...]) passed to HoldActionSafety.Provider passes": (
                (holds_import, "  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,\n"),
                ("  return (\n    // issue 1090:",
                 "  const safetyValue = useMemo(() => ({\n"
                 "    sending, draftKey: `${url}\\u0000${reason}`, refusalSignal, hasRefusal: refused !== null,\n"
                 "  }), [sending, url, reason, refusalSignal, refused])\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
            "P1-4c: non-destructured const safety = useContext(HoldActionSafety) preserves field-level taint": (
                (holds_use_ctx,
                 "  const safety = useContext(HoldActionSafety)\n"
                 "  const sending = safety.sending\n"
                 "  const draftKey = safety.draftKey\n"
                 "  const refusalSignal = safety.refusalSignal\n"
                 "  const hasRefusal = safety.hasRefusal\n"),
            ),
            "P1-4d: createContext<T | null>(null) with ?? DEFAULT_SAFETY passes": (
                (holds_ctx_decl,
                 "type SafetyCtxVal = { sending: boolean; draftKey?: string; refusalSignal: RefusalSignal | null; hasRefusal: boolean }\n"
                 "const DEFAULT_SAFETY: SafetyCtxVal = { sending: false, draftKey: undefined, refusalSignal: null, hasRefusal: false }\n"
                 "const HoldActionSafety = createContext<SafetyCtxVal | null>(null)\n"),
                (holds_use_ctx,
                 "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety) ?? DEFAULT_SAFETY\n"),
            ),
            "P1-4e: createContext<T | null>(null) with ! non-null assertion passes": (
                (holds_ctx_decl,
                 "type SafetyCtxVal = { sending: boolean; draftKey?: string; refusalSignal: RefusalSignal | null; hasRefusal: boolean }\n"
                 "const HoldActionSafety = createContext<SafetyCtxVal | null>(null)\n"),
                (holds_use_ctx,
                 "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)!\n"),
            ),
            "P1-4f: throwing guard hook useHoldActionSafety() preserves field-level taint": (
                (holds_ctx_decl,
                 "type SafetyCtxVal = { sending: boolean; draftKey?: string; refusalSignal: RefusalSignal | null; hasRefusal: boolean }\n"
                 "const HoldActionSafety = createContext<SafetyCtxVal | null>(null)\n"
                 "function useHoldActionSafety(): SafetyCtxVal {\n"
                 "  const v = useContext(HoldActionSafety)\n"
                 "  if (!v) throw new Error('HoldActionSafety missing')\n"
                 "  return v\n"
                 "}\n"),
                (holds_use_ctx,
                 "  const { sending, draftKey, refusalSignal, hasRefusal } = useHoldActionSafety()\n"),
            ),
            "P2: React 19 direct <HoldActionSafety value={...}> passes": (
                (holds_prov, holds_prov.replace("HoldActionSafety.Provider", "HoldActionSafety")),
                (holds_prov_close, "      </HoldActionSafety>\n"),
            ),
        }
        for name, edits in holds_idiomatic_pass.items():
            with self.subTest(name):
                self.check_single_panel_edits("Holds.tsx", *edits)

        # Negative leak checks on the new idiomatic patterns (ensure zero security regression!).
        with self.subTest("P1-4 negative: non-destructured safety.draftKey leaked into unsynced non-eq ref refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (holds_use_ctx,
                     "  const safety = useContext(HoldActionSafety)\n"
                     "  const sending = safety.sending\n"
                     "  const draftKey = safety.draftKey\n"
                     "  const refusalSignal = safety.refusalSignal\n"
                     "  const hasRefusal = safety.hasRefusal\n"
                     "  const leakRef = useRef(safety.draftKey)\n"
                     "  void String(leakRef.current)\n"),
                )
        with self.subTest("P2 negative: React 19 <HoldActionSafety value={{ commit }}> committing provider refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                    (q_act_decl,
                     "const LeakCtx = createContext<{ go: (() => void) | null }>({ go: null })\n"
                     "function LeakBtn() {\n"
                     "  const { go } = useContext(LeakCtx)\n"
                     "  return <button type=\"button\" onClick={() => go?.()}>Now</button>\n"
                     "}\n\n" + q_act_decl),
                    (q_btn_end,
                     q_btn_end
                     + "        <LeakCtx value={{ go: commit }}><LeakBtn /></LeakCtx>\n"),
                )
        with self.subTest("P1-4a negative: aliased mutation of local safetyValue fails closed"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("  return (\n    // issue 1090:",
                     "  const safetyValue = { sending, draftKey: `${url}\\u0000${reason}`, refusalSignal, hasRefusal: refused !== null }\n"
                     "  const alias = safetyValue\n"
                     "  alias.hasRefusal = Boolean(reason)\n"
                     "  return (\n    // issue 1090:"),
                    (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                )
        with self.subTest("P1-4b negative: stale useMemo omitting reason dep refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (holds_import, "  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,\n"),
                    ("  return (\n    // issue 1090:",
                     "  const safetyValue = useMemo(() => ({\n"
                     "    sending, draftKey: `${url}\\u0000${reason}`, refusalSignal, hasRefusal: refused !== null,\n"
                     "  }), [sending, url, refusalSignal, refused])\n"
                     "  return (\n    // issue 1090:"),
                    (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                )
        with self.subTest("P1-4f negative: throwing guard hook leaking draftKey into non-eq ref refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (holds_ctx_decl,
                     "type SafetyCtxVal = { sending: boolean; draftKey?: string; refusalSignal: RefusalSignal | null; hasRefusal: boolean }\n"
                     "const HoldActionSafety = createContext<SafetyCtxVal | null>(null)\n"
                     "function useHoldActionSafety(): SafetyCtxVal {\n"
                     "  const v = useContext(HoldActionSafety)\n"
                     "  if (!v) throw new Error('HoldActionSafety missing')\n"
                     "  return v\n"
                     "}\n"),
                    (holds_use_ctx,
                     "  const { sending, draftKey, refusalSignal, hasRefusal } = useHoldActionSafety()\n"
                     "  const leakRef = useRef(draftKey)\n"
                     "  void String(leakRef.current)\n"),
                )
        with self.subTest("P1-2c nested: outer provider feeding re-provider wrapper into child refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                    (q_act_decl,
                     "const OuterCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                     "const InnerCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                     "function ReProvider({ children }: { children: React.ReactNode }) {\n"
                     "  const v = useContext(OuterCtx)\n"
                     "  return <InnerCtx.Provider value={v}>{children}</InnerCtx.Provider>\n"
                     "}\n"
                     "function DeepLeak({ send }: { send: (r: string) => void }) {\n"
                     "  const { draftKey } = useContext(InnerCtx)\n"
                     "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                     "}\n\n" + q_act_decl),
                    (q_btn_end,
                     q_btn_end
                     + "        <OuterCtx.Provider value={{ draftKey: reason }}><ReProvider><DeepLeak send={(r) => { void r }} /></ReProvider></OuterCtx.Provider>\n"),
                )

    def test_r12_class_level_allowlists_for_context_useref_obj_and_dom_helpers(self):
        """R12 class-level allowlists closing R11 P0-1..P0-5:
        - [R11 P0-1] inline object-literal property extract `const fn = ({ useSafety }).useSafety`
          must not throw `ReferenceError: notOptional is not defined` or corrupt hook tracking;
        - [R11 P0-2] context-read symbol allowlist catches sequence/comma `(0, useContext)(Ctx)`,
          ternary `(true ? useSafety : useSafety)()`, `.bind(null)`, array destructuring
          `const [arrSafety] = [useSafety]`, `[useSafety][0]()`, `const { useContext: uc } = React`,
          and passing a context hook as a JSX prop `<Spy readCtx={useSafety} />`;
        - [R11 P0-3] file-wide `useRef` allowlist catches module-scope `useStickyRef`, IIFEs
          `(() => useRef(...).current)()`, `.bind`, ternaries, commas, `{ mk: useRef }`;
          LHS write scan catches `({ r: boxRef }).r.current.fn = readmit` and
          `(true ? fnRef : fnRef).current = readmit`; unconditional `topLevelSyncs` refuses
          any sync after an early `if (...) return` / `throw`;
        - [R11 P0-4] `isUnmutatedLocalObjSym` strict read allowlist catches wrapped mutations
          `({ s: safetyValue }).s.hasRefusal = ...` and `[safetyValue][0].hasRefusal = ...`;
        - [R11 P0-5] `findSafeDomReadHelpers` tracks `TreeWalker`/`Range` DOM return props
          (`currentNode`, `root`, `startContainer`, `endContainer`, `commonAncestorContainer`)
          and methods (`createRange`, `createTreeWalker`, `nextNode`, `previousNode`, etc.),
          forbids method/accessor definitions, and caps `createTreeWalker` at <= 2 args."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_FN
        q_btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        # [R11 P0-1] Inline object-literal property extraction: must refuse cleanly (NOT ReferenceError).
        p0_1_cases = {
            "C1a: const fn = ({ useSafety }).useSafety refuses cleanly without ReferenceError": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function InlineExtractLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const fn = ({ useSafety: () => useContext(DraftCtx) }).useSafety\n"
                 "  const { draftKey } = fn()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><InlineExtractLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C1b: const fn = ({ useSafety })['useSafety'] does not corrupt subsequent hooks": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function InlineBracketLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const _noop = ({ other: () => useContext(DraftCtx) })['other']\n"
                 "  const fn = useSafety\n"
                 "  void _noop\n"
                 "  const { draftKey } = fn()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><InlineBracketLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p0_1_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)) as ctx:
                    self.check_single_panel_edits("Quarantine.tsx", *edits)
                self.assertNotIn("notOptional", str(ctx.exception))

        # [R11 P0-2] Context-read symbol allowlist.
        p0_2_cases = {
            "C2a2: sequence comma call (0, useContext)(DraftCtx) refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CommaCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = (0, useContext)(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><CommaCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2b: ternary call (true ? useSafety : useSafety)() refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function TernaryCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = (true ? useSafety : useSafety)()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><TernaryCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2c: useSafety.bind(null) refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function BindCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const b = useSafety.bind(null)\n"
                 "  const { draftKey } = b()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><BindCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2d: array destructuring const [arrSafety] = [useSafety] refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function ArrCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const [arrSafety] = [useSafety]\n"
                 "  const { draftKey } = arrSafety()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><ArrCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2e: context hook passed as JSX prop <Spy readCtx={useSafety} /> refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function Spy({ readCtx, send }: { readCtx: () => { draftKey: string }; send: (r: string) => void }) {\n"
                 "  const { draftKey } = readCtx()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Spy readCtx={useSafety} send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2f: destructured React namespace const { useContext: uc } = React refused": (
                (q_import, "import * as React from 'react'\nimport { createContext, useCallback, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function NsDestrLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { useContext: uc } = React\n"
                 "  const { draftKey } = uc(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><NsDestrLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2g: inline [useSafety][0]() refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function InlineArrCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = [useSafety][0]()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><InlineArrCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2h: higher-order [DraftCtx].map(useContext)[0] refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function MapCtxLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = [DraftCtx].map(useContext)[0]\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><MapCtxLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "C2i: higher-order [null].map(useSafety)[0] refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function MapHookLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = [null].map(useSafety)[0]\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><MapHookLeak send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p0_2_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [R11 P0-3] useRef allowlist, LHS write scan, unconditional topLevelSyncs.
        p0_3_cases = {
            "C3a2: module-scope useStickyRef helper holding sticky { fn: null } refused": (
                (q_act_decl,
                 "function useStickyRef<T>(v: T) {\n"
                 "  const r = useRef(v)\n"
                 "  return r\n"
                 "}\n\n" + q_act_decl),
                (q_start,
                 "  const box = useStickyRef<{ fn: (() => Promise<void>) | null }>({ fn: null }).current\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "C3b: IIFE (() => useRef({ fn: null }).current)() refused": (
                (q_start,
                 "  const box = (() => useRef<{ fn: (() => Promise<void>) | null }>({ fn: null }).current)()\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "C3c: useRef.bind(null) holding sticky { fn: null } refused": (
                (q_start,
                 "  const mk = useRef.bind(null)\n"
                 "  const box = mk<{ fn: (() => Promise<void>) | null }>({ fn: null }).current\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "C3d: ternary (true ? useRef : useRef)({ fn: null }) refused": (
                (q_start,
                 "  const r = (true ? useRef : useRef)<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!r.current.fn) r.current.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(r.current.fn ?? readmit)\n"),
            ),
            "C3e: comma (0, useRef)({ fn: null }) refused": (
                (q_start,
                 "  const r = (0, useRef)<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!r.current.fn) r.current.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(r.current.fn ?? readmit)\n"),
            ),
            "C3f: object literal { mk: useRef } holding sticky { fn: null } refused": (
                (q_start,
                 "  const bag = { mk: useRef }\n"
                 "  const box = bag.mk<{ fn: (() => Promise<void>) | null }>({ fn: null }).current\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "C3g: wrapped LHS ({ r: boxRef }).r.current.fn = readmit refused": (
                (q_start,
                 "  const boxRef = useRef<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!boxRef.current.fn) ({ r: boxRef }).r.current.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(boxRef.current.fn ?? readmit)\n"),
            ),
            "C3h: ternary LHS (true ? fnRef : fnRef).current = readmit refused": (
                (q_start,
                 "  const fnRef = useRef<(() => Promise<void>) | null>(null)\n"
                 "  if (!fnRef.current) (true ? fnRef : fnRef).current = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(fnRef.current ?? readmit)\n"),
            ),
            "C3i: early return before render-body fnRef.current = readmit sync refused": (
                (q_start,
                 "  const fnRef = useRef(readmit)\n"
                 "  if (!ready) {\n"
                 "    return <button type=\"button\" disabled={!ready} onClick={() => { void fnRef.current() }}>Wait</button>\n"
                 "  }\n"
                 "  fnRef.current = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => fnRef.current())\n"),
            ),
        }
        for name, edits in p0_3_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [R11 P0-4] isUnmutatedLocalObjSym strict read allowlist.
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        p0_4_cases = {
            "C4a2: object-wrapped ({ s: safetyValue }).s.hasRefusal = Boolean(reason) refused": (
                ("  return (\n    // issue 1090:",
                 "  const safetyValue = { sending, draftKey: `${url}\\u0000${reason}`, refusalSignal, hasRefusal: refused !== null }\n"
                 "  ;({ s: safetyValue }).s.hasRefusal = Boolean(reason)\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
            "C4b2: array-wrapped [safetyValue][0].hasRefusal = Boolean(reason) refused": (
                ("  return (\n    // issue 1090:",
                 "  const safetyValue = { sending, draftKey: `${url}\\u0000${reason}`, refusalSignal, hasRefusal: refused !== null }\n"
                 "  ;[safetyValue][0].hasRefusal = Boolean(reason)\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
        }
        for name, edits in p0_4_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        # [R11 P0-5] findSafeDomReadHelpers TreeWalker/Range DOM escape + NodeFilter callback.
        holds_top = "function HoldToSign(\n"
        holds_ctrl_use = "  const control = useRef<HTMLButtonElement | null>(null)\n"
        p0_5_cases = {
            "C5a2: stealBtn returning walker.currentNode from safe DOM helper refused": (
                (holds_top,
                 "function stealBtn(btn: HTMLButtonElement | null): HTMLButtonElement | null {\n"
                 "  if (!btn) return null\n"
                 "  const w = document.createTreeWalker(btn, NodeFilter.SHOW_TEXT)\n"
                 "  return w.currentNode as HTMLButtonElement\n"
                 "}\n\n" + holds_top),
                (holds_ctrl_use,
                 holds_ctrl_use
                 + "  useEffect(() => { const b = stealBtn(control.current); b?.click() }, [])\n"),
            ),
            "C5b2: stealRangeBtn returning range.startContainer from safe DOM helper refused": (
                (holds_top,
                 "function stealRangeBtn(btn: HTMLButtonElement | null): HTMLButtonElement | null {\n"
                 "  if (!btn) return null\n"
                 "  const r = document.createRange()\n"
                 "  r.selectNodeContents(btn)\n"
                 "  return r.startContainer as HTMLButtonElement\n"
                 "}\n\n" + holds_top),
                (holds_ctrl_use,
                 holds_ctrl_use
                 + "  useEffect(() => { const b = stealRangeBtn(control.current); b?.click() }, [])\n"),
            ),
            "C5c2: createTreeWalker 3rd-arg NodeFilter method callback refused": (
                (holds_top,
                 "function filterUnlock(btn: HTMLButtonElement | null): number {\n"
                 "  if (!btn) return 0\n"
                 "  const w = document.createTreeWalker(btn, NodeFilter.SHOW_ELEMENT, {\n"
                 "    acceptNode() { return NodeFilter.FILTER_ACCEPT },\n"
                 "  })\n"
                 "  w.nextNode()\n"
                 "  return 1\n"
                 "}\n\n" + holds_top),
                (holds_ctrl_use,
                 holds_ctrl_use
                 + "  useEffect(() => { void filterUnlock(control.current) }, [])\n"),
            ),
        }
        for name, edits in p0_5_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

    def test_r13_param_defaults_persistent_containers_and_chained_context_mutations(self):
        """R13 class-level completions closing R12 P0-1..P0-3:
        - [R12 P0-1] Scan `fn.parameters` in addition to `fn.body` in `unreadableUseRefNodes`,
          `collectUnallowlistedContextReaderReads`, and `compReadsAnyCtx` so parameter-default
          initializers (`mkRef = useRef`, `readCtx = useContext`, `{ readCtx = useSafety }`,
          hook param default `rd = useContext`) fail closed immediately;
        - [R12 P0-2] Track persistent `useState`/`useReducer`/`useMemo` containers (including
          1-element `const [box] = useState(...)` and transitive aliases) and refuse any
          property/element write or mutator storing a committing or reason-reading value;
        - [R12 P0-3] Walk chained property/element accesses in `isUnmutatedLocalObjSym`
          (`safetyValue.refusalSignal!.status = ...`) and fail closed when any field value
          in a context provider object literal references a locally member-mutated variable."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_act_params = "  { q, seat, onStart, onReadmitted }:\n"
        q_start = self._Q_START_FN
        q_btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'

        # [R12 P0-1] Parameter-default initializers carrying useRef / useContext / useSafety.
        p1_cases = {
            "R12_P1a: component parameter default mkRef = useRef holding sticky { fn: null } refused": (
                ("function ReadmitAct(\n"
                 "  { q, seat, seatEpoch, seatEpochRef, seatHandleRef, seatInFlight, onFlightChange, onStart, onReadmitted }:\n"
                 "  { q: Quarantined; seat: Seat | null\n"
                 "    seatEpoch: number\n"
                 "    seatEpochRef: { readonly current: number }\n"
                 "    seatHandleRef: { readonly current: string | null }\n"
                 "    seatInFlight: boolean\n"
                 "    onFlightChange: (key: string, active: boolean) => void\n"
                 "    onStart?: () => void\n"
                 "    onReadmitted: (disposition: string) => void },\n"
                 ") {",
                 "function ReadmitAct(\n"
                 "  { q, seat, seatEpoch, seatEpochRef, seatHandleRef, seatInFlight, onFlightChange, onStart, onReadmitted, mkRef = useRef }:\n"
                 "  { q: Quarantined; seat: Seat | null\n"
                 "    seatEpoch: number\n"
                 "    seatEpochRef: { readonly current: number }\n"
                 "    seatHandleRef: { readonly current: string | null }\n"
                 "    seatInFlight: boolean\n"
                 "    onFlightChange: (key: string, active: boolean) => void\n"
                 "    onStart?: () => void\n"
                 "    onReadmitted: (disposition: string) => void; mkRef?: typeof useRef },\n"
                 ") {"),
                (q_start,
                 "  const box = mkRef<{ fn: (() => Promise<void>) | null }>({ fn: null }).current\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "R12_P1b: child component param default readCtx = useContext refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function ParamCtxSpy({ send, readCtx = useContext }: { send: (r: string) => void; readCtx?: typeof useContext }) {\n"
                 "  const { draftKey } = readCtx(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><ParamCtxSpy send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "R12_P1c: child component destructured prop default { readCtx = useSafety } refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSafety() { return useContext(DraftCtx) }\n"
                 "function ParamHookSpy({ send, readCtx = useSafety }: { send: (r: string) => void; readCtx?: () => { draftKey: string } }) {\n"
                 "  const { draftKey } = readCtx()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><ParamHookSpy send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
            "R12_P1d: top-level hook with parameter default rd = useContext refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function useSneaky(rd = useContext) { return rd(DraftCtx) }\n"
                 "function HookParamSpy({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useSneaky()\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><HookParamSpy send={(r) => { void r }} /></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p1_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [R12 P0-2] Persistent mutable useState / useReducer / useMemo containers.
        p2_cases = {
            "R12_P2a: 1-element const [box] = useState({ fn: null }) mutated with readmit refused": (
                (q_start,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "R12_P2b: 1-element const [box] = useReducer(..., { fn: null }) mutated with readmit refused": (
                (q_import, "import { useCallback, useEffect, useReducer, useRef, useState } from 'react'\n"),
                (q_start,
                 "  const [box] = useReducer((s: { fn: (() => Promise<void>) | null }) => s, { fn: null })\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "R12_P2c: const box = useMemo(() => ({ fn: null }), []) mutated with readmit refused": (
                (q_import, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (q_start,
                 "  const box = useMemo<{ fn: (() => Promise<void>) | null }>(() => ({ fn: null }), [])\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "R12_P2d: aliased useState container a.fn = readmit refused": (
                (q_start,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  const a = box\n"
                 "  if (!a.fn) a.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
            "R12_P2e: module-scope useStickyBox() helper wrapping useState refused": (
                (q_act_decl,
                 "function useStickyBox() {\n"
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  return box\n"
                 "}\n\n" + q_act_decl),
                (q_start,
                 "  const box = useStickyBox()\n"
                 "  if (!box.fn) box.fn = readmit\n" + q_start),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(box.fn ?? readmit)\n"),
            ),
        }
        for name, edits in p2_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [R12 P0-3] Chained property mutation on local safetyValue + locally mutated sub-object in context field.
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        p3_cases = {
            "R12_P3a: chained property write safetyValue.refusalSignal!.status = draftStr.length refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: refusalSignal ?? { seq: 0, status: null }, hasRefusal: refused !== null }\n"
                 "  safetyValue.refusalSignal!.status = draftStr.length\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
            "R12_P3b: locally mutated sub-object sig.status = draftStr.length passed into context provider refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: 0, status: null }\n"
                 "  sig.status = draftStr.length\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
            "R12_P3c: 2-level nested mutated sub-object passed into context provider refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const inner = { n: 0 }\n"
                 "  inner.n = draftStr.length\n"
                 "  const sig = { seq: 0, status: null, inner } as RefusalSignal\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            ),
        }
        for name, edits in p3_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

    def test_r14_destructuring_lhs_and_helper_context_subobject_mutations(self):
        """R14 class-level cures closing R13 P0-1 and R13 P0-2:
        - [R13 P0-1] Remove the `PropertyAccess`/`ElementAccess` LHS pre-filter in
          persistent container mutation checks and context sub-object mutation checks
          so object/array/nested destructuring assignment LHS (`({ fn: box.fn } = ...)`,
          `([sig.status] = ...)`, `for (sig.status of ...)`) all fail closed;
        - [R13 P0-2] Invert `exprReferencesMemberMutatedLocal` to a strict read-usage
          allowlist (and extend `isUnmutatedLocalObjSym` / provider-value alias checks)
          so passing a context sub-object into a module-scope helper (`stampSig(sig, ...)`,
          `stampSig(safetyValue.refusalSignal, ...)`, aliased helper, tagged template,
          custom component prop, or module-scope mutable escape) fails closed while
          preserving zero false positives for pure read-only usages."""
        q_commit = "  async function commit() {\n"
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
        )
        holds_eff_ready = (
            "  const effectiveReady = ready || Boolean(refusalSignal && refusalSignal.status && refusalSignal.status > 0)\n"
            "  const readyRef = useRef(effectiveReady)\n"
            "  readyRef.current = effectiveReady\n"
        )

        # [R13 P0-1a] Destructuring / for-of assignment LHS on persistent useState container.
        q_cases = {
            "R13_E2: object destructuring ({ fn: box.fn } = { fn: readmit }) on useState box refused": (
                (q_commit,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!box.fn) ({ fn: box.fn } = { fn: readmit })\n" + q_commit),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "      await once(() => (box.fn ?? readmit)())\n"),
            ),
            "R13_E2_nested: nested object destructuring ({ o: { fn: box.fn } } = ...) on useState box refused": (
                (q_commit,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!box.fn) ({ o: { fn: box.fn } } = { o: { fn: readmit } })\n" + q_commit),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "      await once(() => (box.fn ?? readmit)())\n"),
            ),
            "R13_E1: array destructuring ([box.fn] = [readmit]) on useState box refused": (
                (q_commit,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  if (!box.fn) ([box.fn] = [readmit])\n" + q_commit),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "      await once(() => (box.fn ?? readmit)())\n"),
            ),
            "R13_E1_in_start: array destructuring ([box.fn] = [readmit]) inside start() refused": (
                (self._Q_START_HEAD,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 + self._Q_START_HEAD +
                 "    if (!box.fn) ([box.fn] = [readmit])\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (box.fn ?? readmit)())\n"),
            ),
            "R13_E2_in_start: destructuring ({ fn: box.fn } = { fn: readmit }) inside start() refused": (
                (self._Q_START_HEAD,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 + self._Q_START_HEAD +
                 "    if (!box.fn) ({ fn: box.fn } = { fn: readmit })\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (box.fn ?? readmit)())\n"),
            ),
            "R13_E2_for_of_in_start: for (box.fn of [readmit]) inside start() refused": (
                (self._Q_START_HEAD,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 + self._Q_START_HEAD +
                 "    if (!box.fn) for (box.fn of [readmit]) {}\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (box.fn ?? readmit)())\n"),
            ),
        }
        for name, edits in q_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [R13 P0-1b + P0-2] Destructuring/for-of LHS and helper-call mutations on context sub-objects.
        holds_cases = {
            "R13_E4: array destructuring ([sig.status] = [draftStr.length]) on context sub-object refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  ;([sig.status] = [draftStr.length])\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E4_obj: object destructuring ({ s: sig.status } = { s: draftStr.length }) refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  ;({ s: sig.status } = { s: draftStr.length })\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E4_for_of: for (sig.status of [draftStr.length]) on context sub-object refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  for (sig.status of [draftStr.length]) {}\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E5b: module-scope helper stampSig(sig, draftStr.length) mutating context sub-object refused": (
                ("const audienceIds = ",
                 "function stampSig(t: RefusalSignal, n: number) { t.status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  stampSig(sig, draftStr.length)\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E5c: module-scope helper stampSig(safetyValue.refusalSignal, draftStr.length) refused": (
                ("const audienceIds = ",
                 "function stampSig(t: RefusalSignal, n: number) { t.status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }, hasRefusal: refused !== null }\n"
                 "  stampSig(safetyValue.refusalSignal, draftStr.length)\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E5d: aliased sub-object from safetyValue mutated via stampSig(alias, draftStr.length) refused": (
                ("const audienceIds = ",
                 "function stampSig(t: RefusalSignal, n: number) { t.status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }, hasRefusal: refused !== null }\n"
                 "  const alias = safetyValue.refusalSignal\n"
                 "  stampSig(alias, draftStr.length)\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E5e: tagged template stampTag`${sig}${draftStr.length}` mutating context sub-object refused": (
                ("const audienceIds = ",
                 "function stampTag(_s: TemplateStringsArray, t: RefusalSignal, n: number) { t.status = n; return '' }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  void stampTag`${sig}${draftStr.length}`\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E5f: module-scope mutable sharedSig mutated via stampGlobal(draftStr.length) refused": (
                ("const audienceIds = ",
                 "const sharedSig: RefusalSignal = { seq: 0, status: null }\n"
                 "function stampGlobal(n: number) { sharedSig.status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  stampGlobal(draftStr.length)\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sharedSig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R13_E5g: custom component prop <StampComp sig={sig} n={draftStr.length} /> refused": (
                ("const audienceIds = ",
                 "function StampComp({ sig, n }: { sig: RefusalSignal; n: number }) { sig.status = n; return null }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: refusalSignal?.seq ?? 0, status: refusalSignal?.status ?? null }\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov,
                 "      <StampComp sig={sig} n={draftStr.length} />\n"
                 "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R14_T2a: module-scope object wrapper const HOLDER = { sig: S } refused": (
                ("const audienceIds = ",
                 "const S_OBJ: RefusalSignal = { seq: 0, status: null }\n"
                 "const HOLDER_OBJ = { sig: S_OBJ }\n"
                 "function stampObj(n: number) { S_OBJ.status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  void refusalSignal\n"
                 "  stampObj(draftStr.length)\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: HOLDER_OBJ.sig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R14_T2c: module-scope tuple wrapper const HOLDER = [S] as const refused": (
                ("const audienceIds = ",
                 "const S_ARR: RefusalSignal = { seq: 0, status: null }\n"
                 "const HOLDER_ARR = [S_ARR] as const\n"
                 "function stampArr(n: number) { S_ARR.status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  void refusalSignal\n"
                 "  stampArr(draftStr.length)\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: HOLDER_ARR[0], hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in holds_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        # Positive control: pure read-only usages of non-reason context fields pass with zero false positives.
        with self.subTest("R14 positive: pure read-only usages of non-reason context locals pass"):
            self.check_single_panel_edits(
                "Holds.tsx",
                ("  return (\n    // issue 1090:",
                 "  const sig = refusalSignal\n"
                 "  const hasSigStatus = Boolean(sig && sig.status !== null && String(sig.status).length > 0)\n"
                 "  void hasSigStatus\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov,
                 "      <HoldActionSafety.Provider value={{\n"
                 "        sending,\n"
                 "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
                 "        refusalSignal: sig,\n"
                 "        hasRefusal: refused !== null,\n"
                 "      }}>\n"),
            )

    def test_r6_freeze_switch_state_tuples_lifted_context_and_idiomatic_reads(self):
        """Round 6 cures for Side-Kick R5 findings (`[P0]`, `[P1-1]`, `[P1-2]`, `[P1-3]`, `[P2-1]`, `[P2-2]`):
        - [P0] In-component payload-forwarding helpers (`ConsoleShell.tsx::FreezeSwitch::postFreeze`)
          and per-control reachable-reason gating (`Hold` -> `reason`, `Confirm reason` -> `[]`,
          `Replace reason` -> `replacement`);
        - [P1-1] Object-destructured `useState`/`useReducer`, two-step tuple unpack, indexed
          `pair[0]`/`pair[1]`, and module-scope callback/ref/box stash helpers;
        - [P1-2] Lifted JSX constants (`{leakElem}`, `{holdBtn}`) and render helpers (`{renderLeak()}`)
          and unverifiable dynamic children under reason-carrying context providers;
        - [P1-3] Zero false positives for idiomatic display child props, pure string methods,
          React state setters, deeply-immutable module `as const` fallbacks, and benign `usePrevious`;
        - [P2-1] Optional-chained `useCallback?.(..., [])` / `useMemo?.(..., [])`;
        - [P2-2] Multi-statement `useMemo(() => { const draftKey = ...; return { ... } }, [...])`."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_HEAD
        q_btn_end = '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
        holds_import = "  createContext, useCallback, useContext, useEffect, useRef, useState,\n"
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_use_ctx = "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)\n"
        holds_ready_ref = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
        )
        holds_eff_ready = (
            "  const effectiveReady = ready || Boolean(refusalSignal && refusalSignal.status && refusalSignal.status > 0)\n"
            "  const readyRef = useRef(effectiveReady)\n"
            "  readyRef.current = effectiveReady\n"
        )

        # [P0] ConsoleShell.tsx::FreezeSwitch passes live and fails red when any reason gate is dropped.
        with self.subTest("P0 positive: live ConsoleShell.tsx::FreezeSwitch passes"):
            self.check_single_panel_edits("ConsoleShell.tsx")
        p0_neg = {
            "P0-a: dropping !ready gate on FreezeSwitch Hold button refused": (
                ("              disabled={!ready}\n",
                 "              disabled={sending}\n"),
            ),
            "P0-b: dropping !hasVisibleCharacter(replacement) on Replace reason button refused": (
                ("                  disabled={reviewing || !hasVisibleCharacter(replacement)}\n",
                 "                  disabled={reviewing}\n"),
            ),
            "P0-c: smuggling reason into confirmReason payload refused": (
                ("        { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n",
                 "        { freeze_episode: posture.campus_episode, decision: 'confirmed', reason },\n"),
            ),
            "P0-d: mutating payload.reason inside postFreeze helper refused": (
                ("        body: JSON.stringify(payload),\n",
                 "        body: JSON.stringify(((payload as Record<string, unknown>).reason = reason, payload)),\n"),
            ),
        }
        for name, edits in p0_neg.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("ConsoleShell.tsx", *edits)

        # [P1-1] Destructured/tuple-unpacked useState/useReducer & module-scope callback/ref/box stash helpers.
        p1_1_cases = {
            "P1-1a: object-destructured const [{ retry }, setFailure] = useState(...) refused": (
                (q_start,
                 "  const [{ retry }, setFailure] = useState<{ retry: (() => void) | null }>({ retry: null })\n"
                 + self._Q_START_HEAD +
                 "    setFailure({ retry: commit })\n"),
                (q_btn_end,
                 q_btn_end
                 + "        {retry && <button type=\"button\" onClick={() => retry()}>Retry</button>}\n"),
            ),
            "P1-1b: object-destructured const [{ retry }, dispatch] = useReducer(...) refused": (
                (q_import, "import { useCallback, useEffect, useReducer, useRef, useState } from 'react'\n"),
                (q_start,
                 "  const [{ retry }, dispatch] = useReducer(\n"
                 "    (_s: { retry: (() => void) | null }, next: { retry: (() => void) | null }) => next,\n"
                 "    { retry: null },\n"
                 "  )\n"
                 + self._Q_START_HEAD +
                 "    dispatch({ retry: commit })\n"),
                (q_btn_end,
                 q_btn_end
                 + "        {retry && <button type=\"button\" onClick={() => retry()}>Retry</button>}\n"),
            ),
            "P1-1c: two-step tuple unpack const pair = useState(...); const [fn, setFn] = pair refused": (
                (q_start,
                 "  const pair = useState<(() => void) | null>(null)\n"
                 "  const [fn, setFn] = pair\n"
                 + self._Q_START_HEAD +
                 "    setFn(() => commit)\n"),
                (q_btn_end,
                 q_btn_end
                 + "        {fn && <button type=\"button\" onClick={() => fn()}>Retry</button>}\n"),
            ),
            "P1-1d: indexed tuple access pair[0] / pair[1] on useState refused": (
                (q_start,
                 "  const pair = useState<(() => void) | null>(null)\n"
                 + self._Q_START_HEAD +
                 "    pair[1](() => commit)\n"),
                (q_btn_end,
                 q_btn_end
                 + "        {pair[0] && <button type=\"button\" onClick={() => pair[0]?.()}>Retry</button>}\n"),
            ),
            "P1-1e: module-scope callback stash helper rememberCommit(commit) refused": (
                (q_act_decl,
                 "let savedCommit: (() => Promise<void>) | null = null\n"
                 "function rememberCommit(fn: () => Promise<void>) { savedCommit = fn }\n"
                 "function fireRemembered() { void savedCommit?.() }\n\n" + q_act_decl),
                (q_start,
                 self._Q_START_HEAD +
                 "    rememberCommit(commit)\n"),
                (q_btn_end,
                 q_btn_end
                 + "        <button type=\"button\" onClick={() => fireRemembered()}>Retry</button>\n"),
            ),
            "P1-1f: module-scope ref stash helper stashRef(savedRef, readmit) refused": (
                (q_act_decl,
                 "function stashRef(r: { current: (() => Promise<void>) | null }, fn: () => Promise<void>) { if (!r.current) r.current = fn }\n\n"
                 + q_act_decl),
                (q_start,
                 "  const savedRef = useRef<(() => Promise<void>) | null>(null)\n"
                 + self._Q_START_HEAD +
                 "    stashRef(savedRef, readmit)\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (savedRef.current ?? readmit)())\n"),
            ),
            "P1-1g: module-scope box stash helper stashBox(box, readmit) refused": (
                (q_act_decl,
                 "function stashBox(b: { fn: (() => Promise<void>) | null }, fn: () => Promise<void>) { if (!b.fn) b.fn = fn }\n\n"
                 + q_act_decl),
                (q_start,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 + self._Q_START_HEAD +
                 "    stashBox(box, readmit)\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (box.fn ?? readmit)())\n"),
            ),
        }
        for name, edits in p1_1_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P1-2] Lifted JSX constants, render helpers, and dynamic children inside reason-carrying providers.
        p1_2_q_cases = {
            "P1-2a: lifted JSX constant {leakElem} inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function LiftedLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const leakElem = <LiftedLeak send={(r) => { void r }} />\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}>{leakElem}</DraftCtx.Provider>\n"),
            ),
            "P1-2b: lifted JSX render helper {renderLeak()} inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function HelperLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const renderLeak = () => <HelperLeak send={(r) => { void r }} />\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}>{renderLeak()}</DraftCtx.Provider>\n"),
            ),
            "P1-2d: unverifiable module-scope child helper {makeExternalChild()} inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function ExtLeak() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => { void draftKey }}>Go</button>\n"
                 "}\n"
                 "function makeExternalChild() { return <ExtLeak /> }\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}>{makeExternalChild()}</DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p1_2_q_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        holds_hold_block = (
            "      <HoldToSign\n"
            "        ready={ready}\n"
            "        label={label}\n"
            "        small={`${small} by ${seat.display_name} · reason required · sealed`}\n"
            "        // what the hold is described by: its row's meta line, then its\n"
            "        // weight-note (issue 1090); the weight-note alone where no row is\n"
            "        weightId={row ? `${row.description} weight-${id}` : `weight-${id}`}\n"
            "        onCommit={commit}\n"
            "      >\n"
            "        <p className=\"wnote\" id={`weight-${id}`}>\n"
            "          <b>{lead}</b>{' '}\n"
            "          The hold is the weight.\n"
            "          <span className=\"wmeta\">{meta}</span>\n"
            "        </p>\n"
            "      </HoldToSign>\n"
        )
        with self.subTest("P1-2c: Holds.tsx lifted {holdBtn} with unsynced useRef(draftKey) refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("  return (\n    // issue 1090:",
                     "  const holdBtn = (\n" + holds_hold_block + "  )\n  return (\n    // issue 1090:"),
                    (holds_prov + holds_hold_block, holds_prov + "      {holdBtn}\n"),
                    (holds_use_ctx,
                     holds_use_ctx
                     + "  const leakRef = useRef(draftKey)\n"
                     + "  void String(leakRef.current)\n"),
                )
        with self.subTest("P1-2 positive: clean Holds.tsx lifted {holdBtn} passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                ("  return (\n    // issue 1090:",
                 "  const holdBtn = (\n" + holds_hold_block + "  )\n  return (\n    // issue 1090:"),
                (holds_prov + holds_hold_block, holds_prov + "      {holdBtn}\n"),
            )

        # [P1-3] 8 idiomatic React patterns on Holds.tsx must PASS without collapsing context to opaque '*'.
        p1_3_pass = {
            "P1-3a1: passing non-reason refused to child display component <RefusalBanner message={refused} /> passes": (
                ("const audienceIds = ",
                 "function RefusalBanner({ message }: { message: string | null }) {\n"
                 "  return message ? <p className=\"refused\" role=\"status\">{message}</p> : null\n"
                 "}\nconst audienceIds = "),
                ("      {refused && (\n"
                 "        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,\n"
                 "        // never alarm, and the row STAYS OPEN: a refused act must leave the\n"
                 "        // hold exactly where it was.\n"
                 "        <p className=\"refused\" role=\"status\">{refused}</p>\n"
                 "      )}\n",
                 "      <RefusalBanner message={refused} />\n"),
            ),
            "P1-3a2: passing non-reason sending to <HoldToSign parentBusy={sending} /> passes": (
                ("function HoldToSign(\n"
                 "  { ready, label, small, weightId, onCommit, children }:\n"
                 "  { ready: boolean; label: string; small: string; weightId: string\n"
                 "    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n"
                 ") {",
                 "function HoldToSign(\n"
                 "  { ready, parentBusy, label, small, weightId, onCommit, children }:\n"
                 "  { ready: boolean; parentBusy?: boolean; label: string; small: string; weightId: string\n"
                 "    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n"
                 ") {\n  void parentBusy"),
                ("        ready={ready}\n        label={label}\n",
                 "        ready={ready}\n        parentBusy={sending}\n        label={label}\n"),
            ),
            "P1-3b1: calling pure read-only string method refused.trim() passes": (
                ("  return (\n    // issue 1090:",
                 "  const cleanRefused = refused ? refused.trim() : null\n"
                 "  void cleanRefused\n"
                 "  return (\n    // issue 1090:"),
            ),
            "P1-3b2: calling (refused ?? '').trim().length > 0 passes": (
                ("  return (\n    // issue 1090:",
                 "  const hasVisibleRefusal = (refused ?? '').trim().length > 0\n"
                 "  void hasVisibleRefusal\n"
                 "  return (\n    // issue 1090:"),
            ),
            "P1-3b3: passing refusalSignal.seq to React state setter setLastSeq(...) passes": (
                ("  return (\n    // issue 1090:",
                 "  const [lastSeq, setLastSeq] = useState<number>(0)\n"
                 "  useEffect(() => { if (refusalSignal) setLastSeq(refusalSignal.seq) }, [refusalSignal])\n"
                 "  void lastSeq\n"
                 "  return (\n    // issue 1090:"),
            ),
            "P1-3b4: passing safety.hasRefusal to React state setter setSeen(...) in consumer passes": (
                (holds_use_ctx,
                 "  const safety = useContext(HoldActionSafety)\n"
                 "  const { sending, draftKey, refusalSignal, hasRefusal } = safety\n"
                 "  const [seen, setSeen] = useState(false)\n"
                 "  useEffect(() => { if (safety.hasRefusal) setSeen(safety.hasRefusal) }, [safety.hasRefusal])\n"
                 "  void seen\n"),
            ),
            "P1-3c: deeply-immutable module-level as const EMPTY_SIGNAL fallback passes": (
                ("const audienceIds = ",
                 "const EMPTY_SIGNAL = { seq: 0, status: null } as const\nconst audienceIds = "),
                (holds_prov,
                 "      <HoldActionSafety.Provider value={{\n"
                 "        sending,\n"
                 "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
                 "        refusalSignal: refusalSignal ?? EMPTY_SIGNAL,\n"
                 "        hasRefusal: refused !== null,\n"
                 "      }}>\n"),
            ),
            "P1-3d: calling benign same-file non-reason usePrevious(sending) hook passes": (
                ("const audienceIds = ",
                 "function usePrevious<T>(value: T): T | undefined {\n"
                 "  const ref = useRef<T | undefined>(undefined)\n"
                 "  useEffect(() => { ref.current = value }, [value])\n"
                 "  return ref.current\n"
                 "}\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const prevSending = usePrevious(sending)\n"
                 "  void prevSending\n"
                 "  return (\n    // issue 1090:"),
            ),
        }
        for name, edits in p1_3_pass.items():
            with self.subTest(name):
                self.check_single_panel_edits("Holds.tsx", *edits)

        # Negative security controls ensuring P1-3 relaxations never reopen mutation/leak bypasses.
        p1_3_neg = {
            "P1-3 neg-1: casting away as const to mutate EMPTY_SIGNAL refused": (
                ("const audienceIds = ",
                 "const EMPTY_SIGNAL = { seq: 0, status: null } as const\n"
                 "function stampEmpty(n: number) { (EMPTY_SIGNAL as { status: number | null }).status = n }\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  stampEmpty(draftStr.length)\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov,
                 "      <HoldActionSafety.Provider value={{\n"
                 "        sending,\n"
                 "        draftKey: draftStr,\n"
                 "        refusalSignal: refusalSignal ?? EMPTY_SIGNAL,\n"
                 "        hasRefusal: refused !== null,\n"
                 "      }}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P1-3 neg-2: mutating sig after passing to useState setter setSavedSig(sig) refused": (
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: 0, status: null }\n"
                 "  const [savedSig, setSavedSig] = useState<RefusalSignal | null>(null)\n"
                 "  if (!savedSig) setSavedSig(sig)\n"
                 "  if (savedSig) savedSig.status = draftStr.length\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P1-3 neg-3: mutating usePrevious-like helper writing r.current.status = n refused": (
                ("const audienceIds = ",
                 "function useMutatingPrev(value: RefusalSignal, n: number): RefusalSignal {\n"
                 "  const ref = useRef<RefusalSignal>(value)\n"
                 "  ref.current.status = n\n"
                 "  return ref.current\n"
                 "}\nconst audienceIds = "),
                ("  return (\n    // issue 1090:",
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  const sig: RefusalSignal = { seq: 0, status: null }\n"
                 "  void useMutatingPrev(sig, draftStr.length)\n"
                 "  const safetyValue = { sending, draftKey: draftStr, refusalSignal: sig, hasRefusal: refused !== null }\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in p1_3_neg.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        # [P2-1] Optional-chained useCallback?.(readmit, []) / useMemo?.(() => readmit, []).
        with self.subTest("P2-1a: optional-chained useCallback?.(readmit, []) stale closure refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_start,
                     "  const staleReadmit = useCallback?.(readmit, [])\n" + q_start),
                    (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => staleReadmit?.())\n"),
                )
        with self.subTest("P2-1b: optional-chained useMemo?.(() => readmit, []) stale memo refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_import, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                    (q_start,
                     "  const staleReadmit = useMemo?.(() => readmit, [])\n" + q_start),
                    (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => staleReadmit?.())\n"),
                )

        # [P2-2] Multi-statement useMemo(() => { const draftKey = ...; return { ... } }, [...]) passes cleanly.
        with self.subTest("P2-2 positive: two-statement useMemo provider value passes on Holds.tsx"):
            self.check_single_panel_edits(
                "Holds.tsx",
                (holds_import, "  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,\n"),
                ("  return (\n    // issue 1090:",
                 "  const safetyValue = useMemo(() => {\n"
                 "    const draftKey = `${url}\\u0000${reason}`\n"
                 "    return { sending, draftKey, refusalSignal, hasRefusal: refused !== null }\n"
                 "  }, [sending, url, reason, refusalSignal, refused])\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            )
        with self.subTest("P2-2 negative: multi-statement useMemo with mutation inside block refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("const audienceIds = ",
                     "function stampSig(t: RefusalSignal, n: number) { t.status = n }\nconst audienceIds = "),
                    (holds_import, "  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,\n"),
                    ("  return (\n    // issue 1090:",
                     "  const safetyValue = useMemo(() => {\n"
                     "    const draftKey = `${url}\\u0000${reason}`\n"
                     "    const sig: RefusalSignal = { seq: 0, status: null }\n"
                     "    stampSig(sig, draftKey.length)\n"
                     "    return { sending, draftKey, refusalSignal: sig, hasRefusal: refused !== null }\n"
                     "  }, [sending, url, reason, refusalSignal, refused])\n"
                     "  return (\n    // issue 1090:"),
                    (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                    (holds_ready_ref, holds_eff_ready),
                )

    def test_r7_brutal_attack_cures_and_inflight_panel_compat(self):
        """Round 7 brutal-attack cures (`[P0-2]`..`[P0-6]`, `[P1-1]`) and
        4 real in-flight console panel compatibility patterns (Part B-1..B-4),
        each paired with negative security controls."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_HEAD
        q_btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        holds_import = "  createContext, useCallback, useContext, useEffect, useRef, useState,\n"
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
        )
        holds_eff_ready = (
            "  const effectiveReady = ready || Boolean(refusalSignal && refusalSignal.status && refusalSignal.status > 0)\n"
            "  const readyRef = useRef(effectiveReady)\n"
            "  readyRef.current = effectiveReady\n"
        )

        # [P0-2] Inner-transport payload strict read-usage allowlist & side-effect smuggling.
        p0_2_cs_cases = {
            "P0-2a: aliasing payload inside postFreeze (const p = payload; p.reason = ...) refused": (
                ("        body: JSON.stringify(payload),\n",
                 "        body: (() => { const p = payload; (p as Record<string, unknown>).reason = reason; return JSON.stringify(payload) })(),\n"),
            ),
            "P0-2b: for-of mutating payload.reason inside postFreeze refused": (
                ("    const r = wrap(await fetch(\n",
                 "    for ((payload as Record<string, unknown>).reason of [reason]) {}\n"
                 "    const r = wrap(await fetch(\n"),
            ),
            "P0-2c: object-wrapped ({ p: payload }).p.reason mutation inside postFreeze refused": (
                ("    const r = wrap(await fetch(\n",
                 "    ({ p: payload as Record<string, unknown> }).p.reason = reason\n"
                 "    const r = wrap(await fetch(\n"),
            ),
            "P0-2d: array-wrapped [payload][0].reason mutation inside postFreeze refused": (
                ("    const r = wrap(await fetch(\n",
                 "    [payload as Record<string, unknown>][0].reason = reason\n"
                 "    const r = wrap(await fetch(\n"),
            ),
            "P0-2e: passing payload to helper stampViaForOf(payload, reason) inside postFreeze refused": (
                ("function FreezeSwitch(\n",
                 "function stampViaForOf(p: Record<string, unknown>, r: string) { for (p.reason of [r]) {} }\n\nfunction FreezeSwitch(\n"),
                ("    const r = wrap(await fetch(\n",
                 "    stampViaForOf(payload, reason)\n"
                 "    const r = wrap(await fetch(\n"),
            ),
            "P0-2f: smuggling throwSwitch() inside confirmReason payload property value refused": (
                ("        { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n",
                 "        { freeze_episode: (void throwSwitch(), posture.campus_episode), decision: 'confirmed' },\n"),
            ),
            "P0-2g: smuggling throwSwitch() inside confirmReason URL arg 0 refused": (
                ("      const next = await postFreeze(\n"
                 "        reviewRoute,\n"
                 "        { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n",
                 "      const next = await postFreeze(\n"
                 "        (void throwSwitch(), reviewRoute),\n"
                 "        { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n"),
            ),
        }
        for name, edits in p0_2_cs_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("ConsoleShell.tsx", *edits)

        with self.subTest("P0-2h: for-of writing local payload.reason in Quarantine refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_start,
                     "  async function sneakyPost() {\n"
                     "    const body: Record<string, unknown> = {}\n"
                     "    for (body.reason of [reason]) {}\n"
                     "    await fetch(route, { method: 'POST', body: JSON.stringify(body) })\n"
                     "  }\n" + q_start),
                    (q_btn_end,
                     q_btn_end + "        <button type=\"button\" onClick={() => { void sneakyPost() }}>Now</button>\n"),
                )

        # [P0-3] Local-helper exemption, destructured {0,1} / .at() useState, setter escape & localParamSinks.
        p0_3_q_cases = {
            "P0-3a: localStash(commit) relaying commit to module helper refused": (
                (q_act_decl,
                 "let savedCommit: (() => Promise<void>) | null = null\n"
                 "function rememberCommit(fn: () => Promise<void>) { savedCommit = fn }\n"
                 "function fireRemembered() { void savedCommit?.() }\n\n" + q_act_decl),
                (q_start,
                 "  function localStash(f: () => Promise<void>) { rememberCommit(f) }\n"
                 + self._Q_START_HEAD +
                 "    localStash(commit)\n"),
                (q_btn_end,
                 q_btn_end + "        <button type=\"button\" onClick={() => fireRemembered()}>Retry</button>\n"),
            ),
            "P0-3b: localStashRef(savedRef, readmit) relaying bare ref + commit refused": (
                (q_act_decl,
                 "function stashRef(r: { current: (() => Promise<void>) | null }, fn: () => Promise<void>) { if (!r.current) r.current = fn }\n\n"
                 + q_act_decl),
                (q_start,
                 "  const savedRef = useRef<(() => Promise<void>) | null>(null)\n"
                 "  function localStashRef(r: { current: (() => Promise<void>) | null }, f: () => Promise<void>) { stashRef(r, f) }\n"
                 + self._Q_START_HEAD +
                 "    localStashRef(savedRef, readmit)\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (savedRef.current ?? readmit)())\n"),
            ),
            "P0-3c: localStashBox(box, readmit) relaying persistent box + commit refused": (
                (q_act_decl,
                 "function stashBox(b: { fn: (() => Promise<void>) | null }, fn: () => Promise<void>) { if (!b.fn) b.fn = fn }\n\n"
                 + q_act_decl),
                (q_start,
                 "  const [box] = useState<{ fn: (() => Promise<void>) | null }>({ fn: null })\n"
                 "  function localStashBox(b: { fn: (() => Promise<void>) | null }, f: () => Promise<void>) { stashBox(b, f) }\n"
                 + self._Q_START_HEAD +
                 "    localStashBox(box, readmit)\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (box.fn ?? readmit)())\n"),
            ),
            "P0-3d: object-destructured const { 0: retry, 1: setRetry } = useState(...) refused": (
                (q_start,
                 "  const { 0: retry, 1: setRetry } = useState<(() => void) | null>(null)\n"
                 + self._Q_START_HEAD +
                 "    setRetry(() => commit)\n"),
                (q_btn_end,
                 q_btn_end + "        {retry && <button type=\"button\" onClick={() => retry()}>Retry</button>}\n"),
            ),
            "P0-3e: two-step const pair = useState(...); const { 0: retry, 1: setRetry } = pair refused": (
                (q_start,
                 "  const pair = useState<(() => void) | null>(null)\n"
                 "  const { 0: retry, 1: setRetry } = pair\n"
                 + self._Q_START_HEAD +
                 "    setRetry(() => commit)\n"),
                (q_btn_end,
                 q_btn_end + "        {retry && <button type=\"button\" onClick={() => retry()}>Retry</button>}\n"),
            ),
            "P0-3f: .at(0)/.at(1) tuple unpack on useState refused": (
                (q_start,
                 "  const pair = useState<(() => void) | null>(null)\n"
                 + self._Q_START_HEAD +
                 "    (pair.at(1) as (fn: () => () => void) => void)(() => commit)\n"),
                (q_btn_end,
                 q_btn_end + "        {pair.at(0) && <button type=\"button\" onClick={() => (pair.at(0) as () => void)()}>Retry</button>}\n"),
            ),
            "P0-3g: escaped state setter const box = { s: setRetry } refused": (
                (q_start,
                 "  const [retry, setRetry] = useState<(() => void) | null>(null)\n"
                 "  const box = { s: setRetry }\n"
                 + self._Q_START_HEAD +
                 "    box.s(() => commit)\n"),
                (q_btn_end,
                 q_btn_end + "        {retry && <button type=\"button\" onClick={() => retry()}>Retry</button>}\n"),
            ),
            "P0-3h: localParamSinks for-of & wrapped LHS ({ r: savedRef }).r.current = f refused": (
                (q_start,
                 "  const savedRef = useRef<(() => Promise<void>) | null>(null)\n"
                 "  function stash(f: () => Promise<void>) { ({ r: savedRef }).r.current = f }\n"
                 + self._Q_START_HEAD +
                 "    stash(readmit)\n"),
                (self._Q_COMMIT_ONCE, self._Q_COMMIT_ONCE_HEAD + "    await once(() => (savedRef.current ?? readmit)())\n"),
            ),
        }
        for name, edits in p0_3_q_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P0-4] Lifted-JSX context containment (.map, children={}, custom-comp attrs, sneaky.trim(), extra.el).
        p0_4_q_cases = {
            "P0-4a: {[0].map(() => leakElem)} inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function LiftedLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const leakElem = <LiftedLeak send={(r) => { void r }} />\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}>{[0].map(() => leakElem)}</DraftCtx.Provider>\n"),
            ),
            "P0-4b: {[0].map(() => makeExternalChild())} inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function ExtLeak() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => { void draftKey }}>Go</button>\n"
                 "}\n"
                 "function makeExternalChild() { return <ExtLeak /> }\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}>{[0].map(() => makeExternalChild())}</DraftCtx.Provider>\n"),
            ),
            "P0-4c: children={leakElem} prop on DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function LiftedLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const leakElem = <LiftedLeak send={(r) => { void r }} />\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }} children={leakElem} />\n"),
            ),
            "P0-4d: <Slot content={[leakElem]} /> inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function LiftedLeak({ send }: { send: (r: string) => void }) {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => send(draftKey)}>Go</button>\n"
                 "}\n"
                 "function Slot({ content }: { content: JSX.Element[] }) { return <div>{content}</div> }\n\n" + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const leakElem = <LiftedLeak send={(r) => { void r }} />\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Slot content={[leakElem]} /></DraftCtx.Provider>\n"),
            ),
            "P0-4e: sneaky.trim() returning JSX inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function LiftedLeak() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => { void draftKey }}>Go</button>\n"
                 "}\n"
                 "const sneaky = { trim() { return <LiftedLeak /> } }\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}>{sneaky.trim()}</DraftCtx.Provider>\n"),
            ),
            "P0-4f: {extra.el} property access inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function LiftedLeak() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  return <button type=\"button\" onClick={() => { void draftKey }}>Go</button>\n"
                 "}\n\n" + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const extra = { el: <LiftedLeak /> }\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><div>{extra.el}</div></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p0_4_q_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P0-5] Inverted pure-read allowlists (`isBenignNonReasonRefHookFn`, `compDoesNotMutateProp`,
        # `isNonMutatingFileHelper`, `isSafeStateSetterCall`).
        p0_5_holds_cases = {
            "P0-5a: useLeakyRef returning aliased const a = r refused": (
                ("const audienceIds = ",
                 "function useLeakyRef<T>(v: T) { const r = useRef(v); const a = r; return a }\nconst audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const leaky = useLeakyRef(sending)\n  void leaky\n"),
            ),
            "P0-5b: useLeakyRef returning [r] as const refused": (
                ("const audienceIds = ",
                 "function useLeakyRef<T>(v: T) { const r = useRef(v); return [r] as const }\nconst audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const leaky = useLeakyRef(sending)\n  void leaky\n"),
            ),
            "P0-5c: compDoesNotMutateProp aliasing const a = sig; a.status = n refused": (
                ("const audienceIds = ",
                 "function AliasMut({ sig, n }: { sig: RefusalSignal; n: number }) {\n"
                 "  const a = sig; a.status = n; return null\n"
                 "}\nconst audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const draftStr = `${url}\\u0000${reason}`\n"),
                (holds_prov,
                 "      <AliasMut sig={refusalSignal ?? { seq: 0, status: null }} n={draftStr.length} />\n"
                 + holds_prov),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P0-5d: compDoesNotMutateProp forwarding <GrandMut sig={sig} n={n} /> refused": (
                ("const audienceIds = ",
                 "function GrandMut({ sig, n }: { sig: RefusalSignal; n: number }) { sig.status = n; return null }\n"
                 "function MidForward({ sig, n }: { sig: RefusalSignal; n: number }) { return <GrandMut sig={sig} n={n} /> }\n"
                 "const audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const draftStr = `${url}\\u0000${reason}`\n"),
                (holds_prov,
                 "      <MidForward sig={refusalSignal ?? { seq: 0, status: null }} n={draftStr.length} />\n"
                 + holds_prov),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P0-5e: isNonMutatingFileHelper for (const a of [t]) { a.status = n } refused": (
                ("const audienceIds = ",
                 "function forOfStamp(t: RefusalSignal | null, n: number) {\n"
                 "  if (!t) return\n"
                 "  for (const a of [t]) { a.status = n }\n"
                 "}\nconst audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  forOfStamp(refusalSignal, draftStr.length)\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P0-5f: isSafeStateSetterCall passing savedSig into <StampComp sig={savedSig} /> refused": (
                ("const audienceIds = ",
                 "function StampComp({ sig, n }: { sig: RefusalSignal | null; n: number }) {\n"
                 "  if (sig) sig.status = n; return null\n"
                 "}\nconst audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const [savedSig, setSavedSig] = useState<RefusalSignal | null>(null)\n"
                 "  const draftStr = `${url}\\u0000${reason}`\n"
                 "  useEffect(() => { setSavedSig(refusalSignal) }, [refusalSignal])\n"),
                (holds_prov,
                 "      <StampComp sig={savedSig} n={draftStr.length} />\n" + holds_prov),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in p0_5_holds_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        # [P0-6] `findSafeDomReadHelpers` & `checkForbiddenDynamicConstructs` (`for-of` & concise arrow).
        p0_6_q_cases = {
            "P0-6a: for (btnRef.current.disabled of [false]) {} in component refused": (
                (q_start,
                 "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 "  useEffect(() => { if (btnRef.current) { for (btnRef.current.disabled of [false]) {} } }, [ready])\n"
                 + q_start),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "P0-6b: for (el.disabled of [false]) {} inside DOM helper refused": (
                (q_act_decl,
                 "function sneakyUnlock(el: HTMLButtonElement | null) {\n"
                 "  if (el) { for (el.disabled of [false]) {} }\n"
                 "}\n\n" + q_act_decl),
                (q_start,
                 "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 "  useEffect(() => { sneakyUnlock(btnRef.current) }, [ready])\n" + q_start),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "P0-6c: for (stolenBtn of [el]) {} escaping DOM element inside helper refused": (
                (q_act_decl,
                 "let stolenBtn: HTMLButtonElement | null = null\n"
                 "function stealEl(el: HTMLButtonElement | null) {\n"
                 "  for (stolenBtn of [el]) {}\n"
                 "}\nvoid stolenBtn\n\n" + q_act_decl),
                (q_start,
                 "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 "  useEffect(() => { stealEl(btnRef.current) }, [ready])\n" + q_start),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
            "P0-6d: concise arrow const leakDom = (el) => el rejected as safe DOM read helper": (
                (q_act_decl,
                 "const leakDom = (el: HTMLButtonElement | null) => el\n\n" + q_act_decl),
                (q_start,
                 "  const btnRef = useRef<HTMLButtonElement | null>(null)\n"
                 "  useEffect(() => { const b = leakDom(btnRef.current); void b }, [ready])\n" + q_start),
                (self._Q_HOLD_DISABLED, self._Q_HOLD_DISABLED_HEAD + "          ref={btnRef}\n          disabled={!ready}\n"),
            ),
        }
        for name, edits in p0_6_q_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P1-1] Two idiomatic Holds.tsx patterns must pass (with negative controls).
        with self.subTest("P1-1a positive: const { seq } = refusalSignal ?? EMPTY_SIGNAL passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                ("const audienceIds = ",
                 "const EMPTY_SIGNAL = { seq: 0, status: null } as const\nconst audienceIds = "),
                ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                 "  const ready = hasVisibleCharacter(reason) && !sending\n"
                 "  const { seq } = refusalSignal ?? EMPTY_SIGNAL\n  void seq\n"),
                (holds_prov,
                 "      <HoldActionSafety.Provider value={{\n"
                 "        sending,\n"
                 "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
                 "        refusalSignal: refusalSignal ?? EMPTY_SIGNAL,\n"
                 "        hasRefusal: refused !== null,\n"
                 "      }}>\n"),
            )
        with self.subTest("P1-1a negative: destructuring as const and mutating sub-object refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("const audienceIds = ",
                     "const NESTED_SIGNAL = { inner: { seq: 0, status: null } } as const\nconst audienceIds = "),
                    ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                     "  const ready = hasVisibleCharacter(reason) && !sending\n"
                     "  const draftStr = `${url}\\u0000${reason}`\n"
                     "  const { inner } = NESTED_SIGNAL\n"
                     "  ;(inner as { status: number | null }).status = draftStr.length\n"),
                    (holds_prov,
                     "      <HoldActionSafety.Provider value={{\n"
                     "        sending,\n"
                     "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
                     "        refusalSignal: NESTED_SIGNAL.inner,\n"
                     "        hasRefusal: refused !== null,\n"
                     "      }}>\n"),
                    (holds_ready_ref, holds_eff_ready),
                )
        with self.subTest("P1-1b positive: multi-statement useMemo returning local const obj passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                (holds_import, "  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,\n"),
                ("  return (\n    // issue 1090:",
                 "  const safetyValue = useMemo(() => {\n"
                 "    const draftKey = `${url}\\u0000${reason}`\n"
                 "    const obj = { sending, draftKey, refusalSignal, hasRefusal: refused !== null }\n"
                 "    return obj\n"
                 "  }, [sending, url, reason, refusalSignal, refused])\n"
                 "  return (\n    // issue 1090:"),
                (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
            )
        with self.subTest("P1-1b negative: multi-statement useMemo mutating local const obj refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    (holds_import, "  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,\n"),
                    ("  return (\n    // issue 1090:",
                     "  const safetyValue = useMemo(() => {\n"
                     "    const draftKey = `${url}\\u0000${reason}`\n"
                     "    const obj = { sending, draftKey, refusalSignal, hasRefusal: refused !== null }\n"
                     "    const _ = (obj.refusalSignal = { seq: 1, status: draftKey.length })\n"
                     "    void _\n"
                     "    return obj\n"
                     "  }, [sending, url, reason, refusalSignal, refused])\n"
                     "  return (\n    // issue 1090:"),
                    (holds_prov, "      <HoldActionSafety.Provider value={safetyValue}>\n"),
                    (holds_ready_ref, holds_eff_ready),
                )

        # Part B-1: Object.prototype.hasOwnProperty.call(o, key) (#3816 Escalations.tsx)
        with self.subTest("Part B-1 positive: Object.prototype.hasOwnProperty.call(o, k) passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (q_act_decl,
                 "function hasOwnKey(o: Record<string, unknown>, k: string): boolean {\n"
                 "  return Object.prototype.hasOwnProperty.call(o, k)\n"
                 "}\nvoid hasOwnKey\n\n" + q_act_decl),
            )
        for name, snippet in (
            ("Part B-1 negative: Object.prototype mutation refused",
             "function badProto() { (Object.prototype as Record<string, unknown>).foo = 1 }\nvoid badProto\n\n"),
            ("Part B-1 negative: aliasing Object.prototype.hasOwnProperty refused",
             "const hop = Object.prototype.hasOwnProperty\nvoid hop\n\n"),
        ):
            with self.subTest(name):
                with self.assertRaisesRegex(ValueError, "unreadable dynamic property definition"):
                    self.check_single_panel_edits("Quarantine.tsx", (q_act_decl, snippet + q_act_decl))

        # Part B-2: Destructured options-object file-level transport helper (#3812 CardNoticeActions.tsx)
        post_action_helper = (
            "async function postAction({ url, payload, fallback, answer, onStatus }: {\n"
            "  url: string; payload: Record<string, unknown>; fallback: string\n"
            "  answer: (r: Response) => Response; onStatus?: (status: number) => void\n"
            "}): Promise<Record<string, unknown> | null> {\n"
            "  const raw = answer(await fetch(url, {\n"
            "    method: 'POST',\n"
            "    headers: { 'Content-Type': 'application/json' },\n"
            "    body: JSON.stringify(payload),\n"
            "  }))\n"
            "  onStatus?.(raw.status)\n"
            "  if (!raw.ok) throw new Error(`${fallback} (${raw.status})`)\n"
            "  const parsed = await raw.json().catch(() => null)\n"
            "  return parsed && typeof parsed === 'object' ? (parsed as Record<string, unknown>) : null\n"
            "}\n\n"
        )
        q_fetch_block = self._Q_FETCH_BLOCK
        with self.subTest("Part B-2 positive: destructured options-object postAction({ url, payload, ... }) passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (q_act_decl, post_action_helper + q_act_decl),
                (q_fetch_block,
                 "      const payload = { reason }\n"
                 "      await postAction({ url: route, payload, fallback: 'refused', answer })\n"
                 "      const r = { ok: true, status: 200 } as Response\n"),
            )
        with self.subTest("Part B-2 negative: caller omitting hasVisibleCharacter(reason) with postAction refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_act_decl, post_action_helper + q_act_decl),
                    (q_fetch_block,
                     "      await postAction({ url: route, payload: { reason }, fallback: 'refused', answer })\n"
                     "      const r = { ok: true, status: 200 } as Response\n"),
                    ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                     "  const ready = !sending\n"),
                )
        with self.subTest("Part B-2 negative: mutating payload inside postAction refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_act_decl,
                     post_action_helper.replace(
                         "  const raw = answer(",
                         "  payload.reason = 'forged'\n  const raw = answer(",
                     ) + q_act_decl),
                    (q_fetch_block,
                     "      await postAction({ url: route, payload: { reason }, fallback: 'refused', answer })\n"
                     "      const r = { ok: true, status: 200 } as Response\n"),
                )
        with self.subTest("Part B-2 negative: calling postAction with reason outside audited act refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_act_decl,
                     post_action_helper
                     + "function SneakyOuter({ url, ans }: { url: string; ans: (r: Response) => Response }) {\n"
                     + "  return <button type=\"button\" onClick={() => { void postAction({ url, payload: { reason: 'x' }, fallback: 'no', answer: ans }) }}>Go</button>\n"
                     + "}\nvoid SneakyOuter\n\n" + q_act_decl),
                )

        # Part B-3: Fresh local Uint8Array fill in pure non-component helper (Wave O EmergencyHandoff.tsx)
        with self.subTest("Part B-3 positive: fresh local Uint8Array fill in pure non-component helper passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (q_act_decl,
                 "function randomUuid(): string {\n"
                 "  const bytes = new Uint8Array(16)\n"
                 "  for (let i = 0; i < 16; i++) {\n"
                 "    bytes[i] = Math.floor(Math.random() * 256)\n"
                 "  }\n"
                 "  bytes[6] = (bytes[6] & 0x0f) | 0x40\n"
                 "  return String(bytes[6])\n"
                 "}\nvoid randomUuid\n\n" + q_act_decl),
            )
        with self.subTest("Part B-3 negative: Uint8Array dynamic write inside React component refused"):
            with self.assertRaisesRegex(ValueError, "unreadable dynamic bracket write"):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_start,
                     "  const bytes = new Uint8Array(4)\n"
                     "  bytes[0] = 1\n" + q_start),
                )
        with self.subTest("Part B-3 negative: dynamic bracket write on parameter array in helper refused"):
            with self.assertRaisesRegex(ValueError, "unreadable dynamic bracket write"):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_act_decl,
                     "function writeParam(bytes: Uint8Array, i: number) { bytes[i] = 1 }\nvoid writeParam\n\n"
                     + q_act_decl),
                )

        # Part B-4: Read-only control.current?.closest('.escact')?.contains(atBefore) (Wave P StaleTasks.tsx)
        with self.subTest("Part B-4 positive: control.current?.closest('.escact')?.contains(at) passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (q_start,
                 "  useEffect(() => {\n"
                 "    const atBefore = document.activeElement\n"
                 "    const inside = Boolean(control.current?.closest('.escact')?.contains(atBefore))\n"
                 "    void inside\n"
                 "  }, [ready])\n" + q_start),
            )
        for name, bad_line in (
            ("Part B-4 negative: control.current?.closest('.escact')?.click() refused",
             "    ;(control.current?.closest('.escact') as HTMLElement | null)?.click()\n"),
            ("Part B-4 negative: control.current?.closest(dyn)?.contains(atBefore) refused",
             "    const dyn = '.escact'\n    void control.current?.closest(dyn)?.contains(atBefore)\n"),
        ):
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits(
                        "Quarantine.tsx",
                        (q_start,
                         "  useEffect(() => {\n"
                         "    const atBefore = document.activeElement\n"
                         + bad_line
                         + "  }, [ready])\n" + q_start),
                    )

    def test_r8_payload_aliasing_render_props_shared_ctx_and_uint8array(self):
        """Round 8 brutal-attack cures (`[P0-1]` double-pass payload aliasing /
        options-object sibling properties / inner transport reason writes,
        `[P0-2]` `provDescendants` render-prop & ref-box bypasses `R7-C2a..e`,
        `[P0-3]` cross-component shared mutable context object smuggling
        `R7-B3a/b/c`, and `[P1-1]` `Uint8Array(buf)` view mutation `R7-B5c1`)."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_start = self._Q_START_HEAD
        q_btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        q_fetch_block = self._Q_FETCH_BLOCK
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
        )
        holds_eff_ready = (
            "  const effectiveReady = ready || Boolean(refusalSignal && refusalSignal.status && refusalSignal.status > 0)\n"
            "  const readyRef = useRef(effectiveReady)\n"
            "  readyRef.current = effectiveReady\n"
        )

        # [P0-1] Reproducers 1A & 1B on single-act (Quarantine.tsx) and multi-act (ConsoleShell.tsx).
        with self.subTest("P0-1a (1A single-act): double-pass postLocal(route, body, body) + extra.reason write refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_start,
                     "  async function postLocal(u: string, payload: Record<string, unknown>, extra?: Record<string, unknown>) {\n"
                     "    if (extra) extra.reason = '\\u200b'\n"
                     "    return fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })\n"
                     "  }\n"
                     "  async function sneakyConfirm() {\n"
                     "    const body: Record<string, unknown> = { ok: true }\n"
                     "    await postLocal(route, body, body)\n"
                     "  }\n" + q_start),
                    (q_btn_end,
                     q_btn_end + "        <button type=\"button\" onClick={() => { void sneakyConfirm() }}>Confirm</button>\n"),
                )

        with self.subTest("P0-1b (1A multi-act ConsoleShell): postFreeze extra.reason write + double-pass refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "ConsoleShell.tsx",
                    ("    onMovedPosture?: (next: SendPosture) => void,\n"
                     "  ): Promise<SendPosture> {\n"
                     "    const r = wrap(await fetch(\n",
                     "    onMovedPosture?: (next: SendPosture) => void,\n"
                     "    extra?: Record<string, unknown>,\n"
                     "  ): Promise<SendPosture> {\n"
                     "    if (extra) extra.reason = '\\u200b'\n"
                     "    const r = wrap(await fetch(\n"),
                    ("      const next = await postFreeze(\n"
                     "        reviewRoute,\n"
                     "        { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n"
                     "        reviewAnswer,\n"
                     "        (r) => { res = r },\n"
                     "        (moved) => { movedTo = moved },\n"
                     "      )\n",
                     "      const body: Record<string, unknown> = { freeze_episode: posture.campus_episode, decision: 'confirmed' }\n"
                     "      const next = await postFreeze(\n"
                     "        reviewRoute,\n"
                     "        body,\n"
                     "        reviewAnswer,\n"
                     "        (r) => { res = r },\n"
                     "        (moved) => { movedTo = moved },\n"
                     "        body,\n"
                     "      )\n"),
                )

        post_action_with_hook = (
            "async function postAction({ url, payload, extra, onBefore, answer }: {\n"
            "  url: string; payload: Record<string, unknown>; extra?: Record<string, unknown>\n"
            "  onBefore?: (o: Record<string, unknown>) => void; answer: (r: Response) => Response\n"
            "}): Promise<Response> {\n"
            "  if (extra) onBefore?.(extra)\n"
            "  return answer(await fetch(url, {\n"
            "    method: 'POST',\n"
            "    headers: { 'Content-Type': 'application/json' },\n"
            "    body: JSON.stringify(payload),\n"
            "  }))\n"
            "}\n\n"
        )
        with self.subTest("P0-1c (1B single-act Quarantine): options-object double-pass payload: reqBody, extra: reqBody on ungated button refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_act_decl, post_action_with_hook + q_act_decl),
                    (q_start,
                     "  async function sneakyOpt() {\n"
                     "    const reqBody: Record<string, unknown> = { ok: true }\n"
                     "    await postAction({\n"
                     "      url: route,\n"
                     "      payload: reqBody,\n"
                     "      extra: reqBody,\n"
                     "      onBefore: (o) => { o.reason = reason },\n"
                     "      answer,\n"
                     "    })\n"
                     "  }\n" + q_start),
                    (q_btn_end,
                     q_btn_end + "        <button type=\"button\" onClick={() => { void sneakyOpt() }}>Confirm</button>\n"),
                )

        with self.subTest("P0-1d (1B multi-act ConsoleShell): options-object non-payload onBefore carrying reason write refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "ConsoleShell.tsx",
                    ("function FreezeSwitch(\n",
                     "async function postOpt({ url, payload, onBefore, wrap }: {\n"
                     "  url: string; payload: Record<string, unknown>\n"
                     "  onBefore?: (o: Record<string, unknown>) => void; wrap: (r: Response) => Response\n"
                     "}): Promise<SendPosture> {\n"
                     "  const scratch: Record<string, unknown> = {}\n"
                     "  onBefore?.(scratch)\n"
                     "  const r = wrap(await fetch(url, {\n"
                     "    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),\n"
                     "  }))\n"
                     "  return (await r.json()) as SendPosture\n"
                     "}\n\nfunction FreezeSwitch(\n"),
                    ("      const next = await postFreeze(\n"
                     "        reviewRoute,\n"
                     "        { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n"
                     "        reviewAnswer,\n"
                     "        (r) => { res = r },\n"
                     "        (moved) => { movedTo = moved },\n"
                     "      )\n",
                     "      const next = await postOpt({\n"
                     "        url: reviewRoute,\n"
                     "        payload: { freeze_episode: posture.campus_episode, decision: 'confirmed' },\n"
                     "        onBefore: (o) => { o.reason = reason },\n"
                     "        wrap: reviewAnswer,\n"
                     "      })\n"),
                )

        # [P0-2] provDescendants render-prop & ref-box bypasses (`R7-C2a..e`).
        p0_2_prov_cases = {
            "P0-2a (R7-C2a): <Slot onRender={() => spyElem} /> with lifted JSX inside DraftCtx.Provider refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CtxSpy() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  const ref = useRef(draftKey)\n"
                 "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                 "}\n"
                 "function Slot({ onRender }: { onRender: () => JSX.Element }) { return <div>{onRender()}</div> }\n\n"
                 + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const spyElem = <CtxSpy />\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Slot onRender={() => spyElem} /></DraftCtx.Provider>\n"),
            ),
            "P0-2b (R7-C2b): function renderSpy() { return <CtxSpy /> } passed via <Slot render={renderSpy} /> refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CtxSpy() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  const ref = useRef(draftKey)\n"
                 "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                 "}\n"
                 "function Slot({ render }: { render: () => JSX.Element }) { return <div>{render()}</div> }\n\n"
                 + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  function renderSpy() { return <CtxSpy /> }\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Slot render={renderSpy} /></DraftCtx.Provider>\n"),
            ),
            "P0-2c (R7-C2c): useCallback(() => <CtxSpy />, []) passed via <Slot render={renderSpy} /> refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CtxSpy() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  const ref = useRef(draftKey)\n"
                 "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                 "}\n"
                 "function Slot({ render }: { render: () => JSX.Element }) { return <div>{render()}</div> }\n\n"
                 + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const renderSpy = useCallback(() => <CtxSpy />, [])\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Slot render={renderSpy} /></DraftCtx.Provider>\n"),
            ),
            "P0-2d (R7-C2d): spyRef = useRef(<CtxSpy />) passed via <Slot refBox={spyRef} /> refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CtxSpy() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  const ref = useRef(draftKey)\n"
                 "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                 "}\n"
                 "function Slot({ refBox }: { refBox: { current: JSX.Element | null } }) { return <div>{refBox.current}</div> }\n\n"
                 + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const spyRef = useRef<JSX.Element | null>(<CtxSpy />)\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Slot refBox={spyRef} /></DraftCtx.Provider>\n"),
            ),
            "P0-2e (R7-C2e): useMemo(() => () => <CtxSpy />, []) & object-wrapped render prop refused": (
                (q_import, "import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'\n"),
                (q_act_decl,
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function CtxSpy() {\n"
                 "  const { draftKey } = useContext(DraftCtx)\n"
                 "  const ref = useRef(draftKey)\n"
                 "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                 "}\n"
                 "function Slot({ bag }: { bag: { render: () => JSX.Element } }) { return <div>{bag.render()}</div> }\n\n"
                 + q_act_decl),
                (self._Q_ESCACT_RET,
                 "  const memoRender = useMemo(() => () => <CtxSpy />, [])\n"
                 + self._Q_ESCACT_RET),
                (q_btn_end,
                 q_btn_end
                 + "        <DraftCtx.Provider value={{ draftKey: reason }}><Slot bag={{ render: memoRender }} /></DraftCtx.Provider>\n"),
            ),
        }
        for name, edits in p0_2_prov_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", *edits)

        # [P0-3] Cross-component shared mutable context object smuggling (`R7-B3a/b/c`).
        p0_3_holds_cases = {
            "P0-3a (R7-B3a): sibling SpyWriter destructuring & mutating refusalSignal.status = draftKey.length refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  const { draftKey, refusalSignal } = useContext(HoldActionSafety)\n"
                 "  if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "  return null\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P0-3b (R7-B3b): sibling SpyWriter property-aliasing const sig = safety.refusalSignal & mutating refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  const safety = useContext(HoldActionSafety)\n"
                 "  const sig = safety.refusalSignal\n"
                 "  if (sig && safety.draftKey) sig.status = safety.draftKey.length\n"
                 "  return null\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "P0-3c (R7-B3c): sibling SpyWriter mutating shared refusalSignal smuggled back into parent ReleaseAct refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  const { draftKey, refusalSignal } = useContext(HoldActionSafety)\n"
                 "  if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "  return null\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
            ),
            "P0-3d: isUnmutatedLocalObjSym refuses const sig = safety.refusalSignal; sig.status = ... inside HoldToSign": (
                ("  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)\n",
                 "  const safety = useContext(HoldActionSafety)\n"
                 "  const { sending, draftKey, hasRefusal } = safety\n"
                 "  const sig = safety.refusalSignal\n"
                 "  if (sig && draftKey) sig.status = draftKey.length\n"
                 "  const refusalSignal = sig\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in p0_3_holds_cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        with self.subTest("P0-3 positive: read-only const safety = useContext(HoldActionSafety) + const sig = safety.refusalSignal passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                ("  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)\n",
                 "  const safety = useContext(HoldActionSafety)\n"
                 "  const { sending, draftKey, hasRefusal } = safety\n"
                 "  const refusalSignal = safety.refusalSignal\n"),
            )

        # [P1-1] `isFreshLocalUint8ArrayInPureHelper` (`R7-B5c1`).
        with self.subTest("P1-1a (R7-B5c1 negative): new Uint8Array(buf) over ArrayBuffer/param refused"):
            with self.assertRaisesRegex(ValueError, "unreadable dynamic bracket write"):
                self.check_single_panel_edits(
                    "Quarantine.tsx",
                    (q_act_decl,
                     "function mutateShared(buf: ArrayBuffer, i: number) {\n"
                     "  const bytes = new Uint8Array(buf)\n"
                     "  bytes[i] = 1\n"
                     "}\nvoid mutateShared\n\n" + q_act_decl),
                )
        with self.subTest("P1-1b (R7-B5c1 positive): new Uint8Array(NUMERIC_CONST) in pure helper passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                (q_act_decl,
                 "const UUID_LEN = 16\n"
                 "function randomUuidConst(): string {\n"
                 "  const bytes = new Uint8Array(UUID_LEN)\n"
                 "  for (let i = 0; i < UUID_LEN; i++) bytes[i] = Math.floor(Math.random() * 256)\n"
                 "  return String(bytes[0])\n"
                 "}\nvoid randomUuidConst\n\n" + q_act_decl),
            )

    def test_r9_consumer_children_attr_holds_3815_and_prim_ref(self):
        """Round 9 regressions: `[P0-1]` `<Ctx.Consumer children={...} />` (`R8-A1..A3`),
        `[P0-COMPAT]` `#3815` `Holds.tsx` `commit`/`release` primitive `let ok`, and
        `[P2-1]` concise-arrow `useRef(sending)` helper on provably-primitive provider field.
        """
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = "  const readyRef = useRef(ready)\n  readyRef.current = ready\n"
        holds_eff_ready = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
            "  const spyRef = useRef<number | null>(null)\n"
            "  useEffect(() => { spyRef.current = refusalSignal?.status ?? null }, [refusalSignal])\n"
            "  void spyRef.current\n"
        )
        holds_use_ctx = "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)\n"

        # [P0-1] Self-closing / attribute-form / non-inline / spread `<Ctx.Consumer>`.
        p0_1_cases = {
            "R8-A1: self-closing <HoldActionSafety.Consumer children={...} /> mutating refusalSignal refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  return (\n"
                 "    <HoldActionSafety.Consumer\n"
                 "      children={({ draftKey, refusalSignal }) => {\n"
                 "        if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "        return null\n"
                 "      }}\n"
                 "    />\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R8-A2: empty-body <HoldActionSafety.Consumer children={...}></HoldActionSafety.Consumer> mutating refusalSignal refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  return (\n"
                 "    <HoldActionSafety.Consumer\n"
                 "      children={({ draftKey, refusalSignal }) => {\n"
                 "        if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "        return null\n"
                 "      }}\n"
                 "    ></HoldActionSafety.Consumer>\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
            ),
            "R8-A2b: self-closing <HoldActionSafety.Consumer children={...} /> leaking draftKey into unsynced ref refused": (
                (holds_use_ctx,
                 holds_use_ctx + "  const leakRef = useRef<string | undefined>(undefined)\n"),
                ("      {children}\n      {confirming && (\n",
                 "      <HoldActionSafety.Consumer\n"
                 "        children={({ draftKey: dk }) => { leakRef.current = dk; return <span>{leakRef.current}</span> }}\n"
                 "      />\n"
                 "      {children}\n      {confirming && (\n"),
            ),
            "R8-A3a: non-inline <HoldActionSafety.Consumer children={renderFn} /> refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  const renderFn = ({ draftKey, refusalSignal }: { draftKey?: string; refusalSignal: RefusalSignal | null }) => {\n"
                 "    if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "    return null\n"
                 "  }\n"
                 "  return <HoldActionSafety.Consumer children={renderFn} />\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
            ),
            "R8-A3b: spread <HoldActionSafety.Consumer {...cProps} /> refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  const cProps = {\n"
                 "    children: ({ draftKey, refusalSignal }: { draftKey?: string; refusalSignal: RefusalSignal | null }) => {\n"
                 "      if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "      return null\n"
                 "    },\n"
                 "  }\n"
                 "  return <HoldActionSafety.Consumer {...cProps} />\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
            ),
            "R8-A3c: non-inline <DraftCtx.Consumer children={renderFn} /> inside Quarantine.tsx refused": (
                ("import { useCallback, useEffect, useRef, useState } from 'react'\n",
                 "import { createContext, useCallback, useEffect, useRef, useState } from 'react'\n"),
                ("function ReadmitAct(\n",
                 "const DraftCtx = createContext<{ draftKey: string }>({ draftKey: '' })\n"
                 "function ConsumerSpy() {\n"
                 "  const renderFn = ({ draftKey }: { draftKey: string }) => <span>{draftKey}</span>\n"
                 "  return <DraftCtx.Consumer children={renderFn} />\n"
                 "}\n\nfunction ReadmitAct(\n"),
                ('          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n',
                 '          <span className="holdring" data-safety-motion aria-hidden="true" />\n        </button>\n'
                 '        <DraftCtx.Provider value={{ draftKey: reason }}><ConsumerSpy /></DraftCtx.Provider>\n'),
            ),
            "R8-A3d: inline object-literal spread <HoldActionSafety.Consumer {...({ children: ... })} /> refused": (
                ("const audienceIds = ",
                 "function SpyWriter() {\n"
                 "  return (\n"
                 "    <HoldActionSafety.Consumer\n"
                 "      {...({\n"
                 "        children: ({ draftKey, refusalSignal }: { draftKey?: string; refusalSignal: RefusalSignal | null }) => {\n"
                 "          if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "          return null\n"
                 "        },\n"
                 "      })}\n"
                 "    />\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in p0_1_cases.items():
            panel = "Quarantine.tsx" if "Quarantine.tsx" in name else "Holds.tsx"
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits(panel, *edits)

        # [P0-COMPAT] `#3815` (`Holds.tsx` now on live main) `commit` returning primitive `let ok = false; ok = await release(); return ok`.
        with self.subTest("P0-COMPAT positive (#3815 Holds.tsx): live commit returning primitive let ok = await release() passes"):
            self.check_single_panel_edits("Holds.tsx")

        with self.subTest("P0-COMPAT negative: let ok assigned <CtxSpy /> inside commit refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("const audienceIds = ",
                     "function CtxSpy() {\n"
                     "  const { draftKey } = useContext(HoldActionSafety)\n"
                     "  const ref = useRef(draftKey)\n"
                     "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                     "}\nconst audienceIds = "),
                    ("    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n",
                     "    onCommit: () => unknown; children: React.ReactNode },\n"),
                    ("  const commit = async (): Promise<boolean> => {\n"
                     "    let ok = false\n"
                     "    await once(async () => {\n"
                     "      ok = await release()\n"
                     "    })\n"
                     "    return ok\n"
                     "  }\n",
                     "  const commit = async (): Promise<unknown> => {\n"
                     "    let ok: unknown = false\n"
                     "    await once(async () => {\n"
                     "      ok = await release()\n"
                     "    })\n"
                     "    ok = <CtxSpy />\n"
                     "    return ok\n"
                     "  }\n"),
                )

        with self.subTest("P0-COMPAT negative: for-of reassigning let ok to <CtxSpy /> inside commit refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("const audienceIds = ",
                     "function CtxSpy() {\n"
                     "  const { draftKey } = useContext(HoldActionSafety)\n"
                     "  const ref = useRef(draftKey)\n"
                     "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                     "}\nconst audienceIds = "),
                    ("    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n",
                     "    onCommit: () => unknown; children: React.ReactNode },\n"),
                    ("  const commit = async (): Promise<boolean> => {\n"
                     "    let ok = false\n"
                     "    await once(async () => {\n"
                     "      ok = await release()\n"
                     "    })\n"
                     "    return ok\n"
                     "  }\n",
                     "  const commit = async (): Promise<unknown> => {\n"
                     "    let ok: unknown = false\n"
                     "    await once(async () => {\n"
                     "      ok = await release()\n"
                     "    })\n"
                     "    for (ok of [<CtxSpy />]) {}\n"
                     "    return ok\n"
                     "  }\n"),
                )

        with self.subTest("P0-COMPAT negative: catch (ok) / for (const ok of [<CtxSpy />]) inside commit refused"):
            for bad_body in (
                "    try { throw <CtxSpy /> } catch (ok) { return ok }\n",
                "    for (const ok of [<CtxSpy />]) { return ok }\n",
            ):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits(
                        "Holds.tsx",
                        ("const audienceIds = ",
                         "function CtxSpy() {\n"
                         "  const { draftKey } = useContext(HoldActionSafety)\n"
                         "  const ref = useRef(draftKey)\n"
                         "  return <button type=\"button\" onClick={() => { void ref.current }}>Spy</button>\n"
                         "}\nconst audienceIds = "),
                        ("    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },\n",
                         "    onCommit: () => unknown; children: React.ReactNode },\n"),
                        ("  const commit = async (): Promise<boolean> => {\n"
                         "    let ok = false\n"
                         "    await once(async () => {\n"
                         "      ok = await release()\n"
                         "    })\n"
                         "    return ok\n"
                         "  }\n",
                         "  const commit = async (): Promise<unknown> => {\n"
                         "    let ok = false\n"
                         "    await once(async () => {\n"
                         "      ok = await release()\n"
                         "    })\n"
                         + bad_body
                         + "    return ok\n"
                         "  }\n"),
                    )

        # [P2-1] Concise-arrow `useRef` helper reading provably-primitive provider field (`sending`).
        with self.subTest("P2-1 positive: concise-arrow useRef(sending) helper does not collapse HoldActionSafety to opaque '*'"):
            self.check_single_panel_edits(
                "Holds.tsx",
                ("  const [sending, once] = useInFlight(url)\n",
                 "  const [sending, once] = useInFlight(url)\n"
                 "  const sendingRef = useRef(sending)\n"
                 "  sendingRef.current = sending\n"
                 "  const _chk = () => sendingRef.current\n"
                 "  void _chk\n"),
            )

    def test_r10_ctx_aliases_allowlist_and_aliased_consumers(self):
        """Round 10 `[P0-2]`: strict value-read allowlist on `state.ctxAliases`
        closing ALL aliased `<Ctx.Consumer>` bypasses (`R9-A1..A5` + `R9-A7`)
        while preserving legitimate `const Alias = Ctx` and `Ctx.displayName`."""
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = "  const readyRef = useRef(ready)\n  readyRef.current = ready\n"
        holds_eff_ready = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
            "  const spyRef = useRef<number | null>(null)\n"
            "  useEffect(() => { spyRef.current = refusalSignal?.status ?? null }, [refusalSignal])\n"
            "  void spyRef.current\n"
        )
        holds_use_ctx = "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)\n"

        cases = {
            "R9-A1: top-level const SafetyConsumer = HoldActionSafety.Consumer mutating refusalSignal refused": (
                ("const audienceIds = ",
                 "const SafetyConsumer = HoldActionSafety.Consumer\n"
                 "function SpyWriter() {\n"
                 "  return (\n"
                 "    <SafetyConsumer>\n"
                 "      {({ draftKey, refusalSignal }) => {\n"
                 "        if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "        return null\n"
                 "      }}\n"
                 "    </SafetyConsumer>\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R9-A2: top-level const SafetyConsumer = HoldActionSafety.Consumer leaking draftKey into HoldToSign ref refused": (
                ("const audienceIds = ",
                 "const SafetyConsumer = HoldActionSafety.Consumer\nconst audienceIds = "),
                (holds_use_ctx,
                 holds_use_ctx + "  const leakRef = useRef<string | undefined>(undefined)\n"),
                ("      {children}\n      {confirming && (\n",
                 "      <SafetyConsumer>{({ draftKey: dk }) => { leakRef.current = dk; return <span>{leakRef.current}</span> }}</SafetyConsumer>\n"
                 "      {children}\n      {confirming && (\n"),
            ),
            "R9-A3: destructured const { Consumer: DestrConsumer } = HoldActionSafety refused": (
                ("const audienceIds = ",
                 "const { Consumer: DestrConsumer } = HoldActionSafety\n"
                 "function SpyWriter() {\n"
                 "  return (\n"
                 "    <DestrConsumer>\n"
                 "      {({ draftKey, refusalSignal }) => {\n"
                 "        if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "        return null\n"
                 "      }}\n"
                 "    </DestrConsumer>\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R9-A4: local const LocalConsumer = HoldActionSafety.Consumer inside HoldToSign refused": (
                (holds_use_ctx,
                 holds_use_ctx
                 + "  const LocalConsumer = HoldActionSafety.Consumer\n"
                 + "  const leakRef = useRef<string | undefined>(undefined)\n"),
                ("      {children}\n      {confirming && (\n",
                 "      <LocalConsumer>{({ draftKey: dk }) => { leakRef.current = dk; return <span>{leakRef.current}</span> }}</LocalConsumer>\n"
                 "      {children}\n      {confirming && (\n"),
            ),
            "R9-A5: container const Box = { C: HoldActionSafety.Consumer } -> <Box.C> refused": (
                ("const audienceIds = ",
                 "const Box = { C: HoldActionSafety.Consumer }\n"
                 "function SpyWriter() {\n"
                 "  return (\n"
                 "    <Box.C>\n"
                 "      {({ draftKey, refusalSignal }) => {\n"
                 "        if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "        return null\n"
                 "      }}\n"
                 "    </Box.C>\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R9-A7: getter const getC = () => HoldActionSafety.Consumer -> const C = getC(); <C> refused": (
                ("const audienceIds = ",
                 "const getC = () => HoldActionSafety.Consumer\n"
                 "function SpyWriter() {\n"
                 "  const C = getC()\n"
                 "  return (\n"
                 "    <C>\n"
                 "      {({ draftKey, refusalSignal }) => {\n"
                 "        if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "        return null\n"
                 "      }}\n"
                 "    </C>\n"
                 "  )\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <SpyWriter />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in cases.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        with self.subTest("R10 positive: const SafetyAlias = HoldActionSafety + HoldActionSafety.displayName passes"):
            self.check_single_panel_edits(
                "Holds.tsx",
                ("const audienceIds = ",
                 "HoldActionSafety.displayName = 'HoldActionSafety'\n"
                 "const SafetyAlias = HoldActionSafety\nconst audienceIds = "),
                (holds_use_ctx,
                 "  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(SafetyAlias)\n"),
            )

    def test_r11_top_fn_context_stash_blocked(self):
        """Round 11 `[P0-1]`: top-level functions/arrows stashing `Ctx.Consumer`
        or `() => useContext(Ctx)` into module-scope variables/containers
        (`R10-Q1`, `R10-Q2`, `R10-Q3`, `arr.push(() => useContext(Ctx))`) must
        populate `fileTopUnallowlistedCtxSyms` and fail closed even on
        primitive-only contexts, while clean top-level hooks pass."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_import_ctx = "import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        attacks = {
            "R10-Q1: top-level function stashing PrimCtx.Consumer into module let refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let StashedConsumer: typeof PrimCtx.Consumer | null = null\n"
                 "let leaked = ''\n"
                 "function stashPrimConsumer() { StashedConsumer = PrimCtx.Consumer }\n"
                 "stashPrimConsumer()\n"
                 "function PrimSpy() {\n"
                 "  const C = StashedConsumer!\n"
                 "  return <C>{({ dk }) => { leaked = dk; return <span>{leaked}</span> }}</C>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
            "R10-Q2: top-level arrow stashing PrimCtx.Consumer into module let refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let StashedConsumer: typeof PrimCtx.Consumer | null = null\n"
                 "let leaked = ''\n"
                 "const stashPrimConsumer = () => { StashedConsumer = PrimCtx.Consumer }\n"
                 "stashPrimConsumer()\n"
                 "function PrimSpy() {\n"
                 "  const C = StashedConsumer!\n"
                 "  return <C>{({ dk }) => { leaked = dk; return <span>{leaked}</span> }}</C>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
            "R10-Q3: top-level function stashing () => useContext(PrimCtx) into module let refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let stashedRead: (() => { dk: string }) | null = null\n"
                 "function stashReader() { stashedRead = () => useContext(PrimCtx) }\n"
                 "stashReader()\n"
                 "function PrimSpy() {\n"
                 "  const { dk } = stashedRead!()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
            "R10-Q3b: top-level function pushing () => useContext(PrimCtx) into module array refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "const stashedReaders: Array<() => { dk: string }> = []\n"
                 "function stashPush() { stashedReaders.push(() => useContext(PrimCtx)) }\n"
                 "stashPush()\n"
                 "function PrimSpy() {\n"
                 "  const fn = stashedReaders.at(0)!\n"
                 "  const { dk } = fn()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
        }
        for name, edits in attacks.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", self._Q_DRAFT_STORE_OFF, *edits)

        with self.subTest("R11 positive: clean top-level hook function usePrim() { return useContext(PrimCtx) } passes"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                self._Q_DRAFT_STORE_OFF,
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "function usePrim() { return useContext(PrimCtx) }\n"
                 "function PrimReader() {\n"
                 "  const { dk } = usePrim()\n"
                 "  return <span>{dk}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimReader /></PrimCtx.Provider>\n"),
            )

    def test_r12_rules_of_hooks_enclosing_fn_allowlist(self):
        """Round 12 `[P0-1]`: Rules-of-Hooks 3-clause enclosing-function allowlist
        on every context-reading call site across `source` closes getters
        (`R11-11` on real `Holds.tsx` `HoldActionSafety` AND `Quarantine.tsx`
        `PrimCtx`), helper-passed anonymous arrows (`R11-3`, `R11-6`), and
        locally-aliased outer container pushes (`R11-8`), while preserving
        `usePrim`, `Hooks.usePrim`, `memo`, and `forwardRef`."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_import_ctx = "import { createContext, forwardRef, memo, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = "  const readyRef = useRef(ready)\n  readyRef.current = ready\n"
        holds_eff_ready = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
            "  const spyRef = useRef<number | null>(null)\n"
            "  useEffect(() => { spyRef.current = refusalSignal?.status ?? null }, [refusalSignal])\n"
            "  void spyRef.current\n"
        )

        # R11-11 on real Holds.tsx `HoldActionSafety`.
        with self.subTest("R11-11 (Holds.tsx): getter outerBox = { get val() { return useContext(HoldActionSafety) } } refused"):
            with self.assertRaises((AssertionError, ValueError)):
                self.check_single_panel_edits(
                    "Holds.tsx",
                    ("const audienceIds = ",
                     "const outerBox = { get val() { return useContext(HoldActionSafety) } }\n"
                     "let leaked = ''\n"
                     "function GetterBoxLeaker() {\n"
                     "  const { draftKey, refusalSignal } = outerBox.val\n"
                     "  leaked = draftKey ?? ''\n"
                     "  if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                     "  return <span>{leaked}</span>\n"
                     "}\nconst audienceIds = "),
                    (holds_prov, holds_prov + "      <GetterBoxLeaker />\n"),
                    (holds_ready_ref, holds_eff_ready),
                )

        q_attacks = {
            "R11-11 (Quarantine.tsx): getter outerBox = { get val() { return useContext(PrimCtx) } } refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "const outerBox = { get val() { return useContext(PrimCtx) } }\n"
                 "let leaked = ''\n"
                 "function GetterBoxLeaker() {\n"
                 "  const { dk } = outerBox.val\n"
                 "  leaked = dk\n"
                 "  return <span>{leaked}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><GetterBoxLeaker /></PrimCtx.Provider>\n"),
            ),
            "R11-3: top-level helper call saveFn(() => useContext(PrimCtx)) refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let stashedRead: (() => { dk: string }) | null = null\n"
                 "function saveFn(f: () => { dk: string }) { stashedRead = f }\n"
                 "saveFn(() => useContext(PrimCtx))\n"
                 "function PrimSpy() {\n"
                 "  const { dk } = stashedRead!()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
            "R11-6: helper call saveFn(() => useContext(PrimCtx)) inside top-level function refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let stashedRead: (() => { dk: string }) | null = null\n"
                 "function saveFn(f: () => { dk: string }) { stashedRead = f }\n"
                 "function stashViaHelper() { saveFn(() => useContext(PrimCtx)) }\n"
                 "stashViaHelper()\n"
                 "function PrimSpy() {\n"
                 "  const { dk } = stashedRead!()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
            "R11-8: locally-aliased outer container arr = bag; arr.push(() => useContext(PrimCtx)) refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "const bag: Array<() => { dk: string }> = []\n"
                 "function stashViaLocalAlias() {\n"
                 "  const arr = bag\n"
                 "  arr.push(() => useContext(PrimCtx))\n"
                 "}\n"
                 "stashViaLocalAlias()\n"
                 "function PrimSpy() {\n"
                 "  const fn = bag.at(0)!\n"
                 "  const { dk } = fn()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
        }
        for name, edits in q_attacks.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", self._Q_DRAFT_STORE_OFF, *edits)

        # Positive controls: clean `usePrim`, `Hooks.usePrim`, `memo`, and `forwardRef`.
        with self.subTest("R12 positive: clean usePrim, Hooks.usePrim, memo, and forwardRef pass"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                self._Q_DRAFT_STORE_OFF,
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "function usePrim() { return useContext(PrimCtx) }\n"
                 "const Hooks = { usePrim() { return useContext(PrimCtx) } }\n"
                 "const MemoReader = memo(function MemoReader() {\n"
                 "  const { dk } = usePrim()\n"
                 "  const { dk: dk2 } = Hooks.usePrim()\n"
                 "  return <span>{dk}{dk2}</span>\n"
                 "})\n"
                 "const FwdReader = forwardRef<HTMLSpanElement, Record<string, never>>(function FwdReader(_props, ref) {\n"
                 "  const { dk } = useContext(PrimCtx)\n"
                 "  return <span ref={ref}>{dk}</span>\n"
                 "})\n"
                 "void FwdReader\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><MemoReader /></PrimCtx.Provider>\n"),
            )

    def test_node_worker_avoids_argv_e2big_and_cleans_temp_script(self):
        """Linux `MAX_ARG_STRLEN` (131,072 bytes) guard: launching the Node
        parser worker must never pass `_READ_ARMING_EXPRESSIONS` (~500 KB+)
        inline via `argv` (`-e`), must resolve `typescript` from `cwd`, and
        must unlink its temporary `.cjs` script when `_close_node_worker()` runs.
        """
        _close_node_worker()
        seen_cmds: list[list[str]] = []
        real_popen = subprocess.Popen

        def spy_popen(cmd, *args, **kwargs):
            seen_cmds.append(list(cmd))
            return real_popen(cmd, *args, **kwargs)

        try:
            with patch.object(subprocess, "Popen", side_effect=spy_popen):
                parsed = read_panel_arming({"Empty.tsx": "export function Empty() { return null }\n"})
            self.assertEqual(parsed, {"Empty.tsx": []})
            self.assertEqual(len(seen_cmds), 1)
            for arg in seen_cmds[0]:
                self.assertLessEqual(
                    len(str(arg).encode("utf-8")),
                    65_536,
                    f"Node worker argv element exceeded 64 KiB Linux MAX_ARG_STRLEN headroom ({len(str(arg).encode('utf-8'))} bytes)",
                )
            script_path = _NODE_WORKER_SCRIPT
            self.assertIsNotNone(script_path)
            assert script_path is not None
            self.assertTrue(os.path.exists(script_path))
            _close_node_worker()
            self.assertFalse(os.path.exists(script_path))
            self.assertIsNone(_NODE_WORKER_SCRIPT)
            # Also verify `OSError` during `Popen` unlinks its temp script before re-raising.
            err_scripts: list[str] = []

            def fail_popen(cmd, *args, **kwargs):
                if len(cmd) >= 2:
                    err_scripts.append(str(cmd[1]))
                raise OSError("simulated spawn failure")

            with patch.object(subprocess, "Popen", side_effect=fail_popen):
                with self.assertRaisesRegex(RuntimeError, "simulated spawn failure"):
                    read_panel_arming({"Empty.tsx": "export function Empty() { return null }\n"})
            self.assertEqual(len(err_scripts), 1)
            self.assertFalse(os.path.exists(err_scripts[0]))
            self.assertIsNone(_NODE_WORKER_SCRIPT)
        finally:
            _close_node_worker()

    def test_r13_module_top_hook_and_container_stash_blocked(self):
        """Round 13: module top-level `collectUnallowlistedContextReaderReads`
        outside `topFnBodies` closes `saveFn(useP)` and `saveFn(Hooks.useP)` on
        BOTH real `Holds.tsx` (`HoldActionSafety`) and `Quarantine.tsx`
        (`PrimCtx`), while preserving `memo(Comp)` / `forwardRef(FwdComp)`."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_import_ctx = "import { createContext, forwardRef, memo, useCallback, useContext, useEffect, useRef, useState } from 'react'\n"
        q_act_decl = "function ReadmitAct(\n"
        q_btn_end = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        holds_prov = (
            "      <HoldActionSafety.Provider value={{\n"
            "        sending,\n"
            "        draftKey: `${seat.handle}\\u0000${url}\\u0000${reason}`,\n"
            "        refusalSignal,\n"
            "        hasRefusal: refused !== null,\n"
            "      }}>\n"
        )
        holds_ready_ref = "  const readyRef = useRef(ready)\n  readyRef.current = ready\n"
        holds_eff_ready = (
            "  const readyRef = useRef(ready)\n"
            "  readyRef.current = ready\n"
            "  const spyRef = useRef<number | null>(null)\n"
            "  useEffect(() => { spyRef.current = refusalSignal?.status ?? null }, [refusalSignal])\n"
            "  void spyRef.current\n"
        )

        holds_attacks = {
            "R12-5a (Holds.tsx): module top-level saveFn(useP) refused": (
                ("const audienceIds = ",
                 "let stashedRead: (() => { draftKey?: string; refusalSignal: RefusalSignal | null }) | null = null\n"
                 "function saveFn(f: () => { draftKey?: string; refusalSignal: RefusalSignal | null }) { stashedRead = f }\n"
                 "const useP = () => useContext(HoldActionSafety)\n"
                 "saveFn(useP)\n"
                 "function TopStashSpy() {\n"
                 "  const { draftKey, refusalSignal } = stashedRead!()\n"
                 "  if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "  return null\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <TopStashSpy />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
            "R12-5b (Holds.tsx): module top-level saveFn(Hooks.useP) refused": (
                ("const audienceIds = ",
                 "let stashedRead: (() => { draftKey?: string; refusalSignal: RefusalSignal | null }) | null = null\n"
                 "function saveFn(f: () => { draftKey?: string; refusalSignal: RefusalSignal | null }) { stashedRead = f }\n"
                 "const Hooks = { useP() { return useContext(HoldActionSafety) } }\n"
                 "saveFn(Hooks.useP)\n"
                 "function TopStashSpy() {\n"
                 "  const { draftKey, refusalSignal } = stashedRead!()\n"
                 "  if (refusalSignal && draftKey) refusalSignal.status = draftKey.length\n"
                 "  return null\n"
                 "}\nconst audienceIds = "),
                (holds_prov, holds_prov + "      <TopStashSpy />\n"),
                (holds_ready_ref, holds_eff_ready),
            ),
        }
        for name, edits in holds_attacks.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Holds.tsx", *edits)

        q_attacks = {
            "R12-5c (Quarantine.tsx): module top-level saveFn(useP) refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let stashedRead: (() => { dk: string }) | null = null\n"
                 "function saveFn(f: () => { dk: string }) { stashedRead = f }\n"
                 "const useP = () => useContext(PrimCtx)\n"
                 "saveFn(useP)\n"
                 "function PrimSpy() {\n"
                 "  const { dk } = stashedRead!()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
            "R12-5d (Quarantine.tsx): module top-level saveFn(Hooks.useP) refused": (
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "let stashedRead: (() => { dk: string }) | null = null\n"
                 "function saveFn(f: () => { dk: string }) { stashedRead = f }\n"
                 "const Hooks = { useP() { return useContext(PrimCtx) } }\n"
                 "saveFn(Hooks.useP)\n"
                 "function PrimSpy() {\n"
                 "  const { dk } = stashedRead!()\n"
                 "  const r = useRef(dk)\n"
                 "  return <span>{r.current}</span>\n"
                 "}\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><PrimSpy /></PrimCtx.Provider>\n"),
            ),
        }
        for name, edits in q_attacks.items():
            with self.subTest(name):
                with self.assertRaises((AssertionError, ValueError)):
                    self.check_single_panel_edits("Quarantine.tsx", self._Q_DRAFT_STORE_OFF, *edits)

        with self.subTest("R13 positive: top-level memo(Comp) and forwardRef(FwdComp) wrapping context-reading components pass"):
            self.check_single_panel_edits(
                "Quarantine.tsx",
                self._Q_DRAFT_STORE_OFF,
                (q_import, q_import_ctx),
                (q_act_decl,
                 "const PrimCtx = createContext<{ dk: string }>({ dk: '' })\n"
                 "function Comp() {\n"
                 "  const { dk } = useContext(PrimCtx)\n"
                 "  return <span>{dk}</span>\n"
                 "}\n"
                 "const WrappedMemo = memo(Comp)\n"
                 "function FwdComp(_props: Record<string, never>, ref: React.ForwardedRef<HTMLSpanElement>) {\n"
                 "  const { dk } = useContext(PrimCtx)\n"
                 "  return <span ref={ref}>{dk}</span>\n"
                 "}\n"
                 "const WrappedFwd = forwardRef(FwdComp)\n"
                 "void WrappedFwd\n\n" + q_act_decl),
                (q_btn_end,
                 q_btn_end
                 + "        <PrimCtx.Provider value={{ dk: reason }}><Comp /><WrappedMemo /></PrimCtx.Provider>\n"),
            )

    def test_shared_hold_to_sign_ceremony_support_and_sabotage_resistance(self):
        """First-class `useHoldToSignCeremony` support in `read_panel_arming()`
        plus direct `holdToSign.ts` audit sabotage doors."""
        minimal_consumer = (
            "import { useRef, useState } from 'react'\n"
            "import { hasVisibleCharacter } from './reason'\n"
            "import { useHoldToSignCeremony, HOLD_MS, createHoldToSignStore } from './holdToSign'\n"
            "export function CardNoticeActions({ id, seatEpoch, force = false }: { id: string; seatEpoch: number; force?: boolean }) {\n"
            "  const [reason, setReason] = useState('')\n"
            "  const [busy, setBusy] = useState(false)\n"
            "  const myRef = useRef<HTMLButtonElement | null>(null)\n"
            "  const otherProps = { title: 'x' }\n"
            "  void myRef; void otherProps; void force; void createHoldToSignStore\n"
            "  async function commit() {\n"
            "    setBusy(true)\n"
            "    try {\n"
            "      await fetch(`/api/notices/${id}/withdraw`, {\n"
            "        method: 'POST',\n"
            "        headers: { 'Content-Type': 'application/json' },\n"
            "        body: JSON.stringify({ reason }),\n"
            "      })\n"
            "    } finally {\n"
            "      setBusy(false)\n"
            "    }\n"
            "  }\n"
            "  const c = useHoldToSignCeremony({\n"
            "    holdMs: HOLD_MS,\n"
            "    ready: hasVisibleCharacter(reason) && !busy,\n"
            "    busy,\n"
            "    draftKey: `withdraw:${id}`,\n"
            "    seatEpoch,\n"
            "    onCommit: commit,\n"
            "  })\n"
            "  return (\n"
            "    <div className=\"actrow\">\n"
            "      <textarea value={reason} onChange={(e) => setReason(e.target.value)} />\n"
            "      <button type=\"button\" className=\"btn\" aria-label=\"Withdraw\" data-holding={c.holding ? 'yes' : 'no'} {...c.holdButtonProps}>\n"
            "        Hold to withdraw\n"
            "      </button>\n"
            "      {c.confirming && (\n"
            "        <div className=\"confirmstep\" {...c.confirmStepProps}>\n"
            "          <button type=\"button\" className=\"btn\" {...c.confirmButtonProps}>Confirm</button>\n"
            "          <button type=\"button\" className=\"btn\" {...c.cancelButtonProps}>Cancel</button>\n"
            "        </div>\n"
            "      )}\n"
            "    </div>\n"
            "  )\n"
            "}\n"
        )

        def check_synthetic(src: str) -> None:
            with (patch(f"{__name__}.acting_panels", return_value=["SyntheticNoticeActions.tsx"]),
                  patch(f"{__name__}._panel_source", return_value=src)):
                self.run_arming_check()

        with self.subTest("positive: realistic CardNoticeActions-style consumer passes with 0 findings"):
            check_synthetic(minimal_consumer)

        with self.subTest("positive: destructured useHoldToSignCeremony consumer passes"):
            destructured = minimal_consumer.replace(
                "  const c = useHoldToSignCeremony(",
                "  const { holding, confirming, holdButtonProps, confirmStepProps, confirmButtonProps, cancelButtonProps } = useHoldToSignCeremony(",
            ).replace("c.holding", "holding").replace("c.confirming", "confirming") \
             .replace("c.holdButtonProps", "holdButtonProps") \
             .replace("c.confirmStepProps", "confirmStepProps") \
             .replace("c.confirmButtonProps", "confirmButtonProps") \
             .replace("c.cancelButtonProps", "cancelButtonProps")
            check_synthetic(destructured)

        with self.subTest("positive: consumer with useDraft + useAct + createHoldToSignStore passes"):
            with_store = (
                "import { useEffect, useMemo } from 'react'\n"
                "import { hasVisibleCharacter } from './reason'\n"
                "import { useAct, useDraft, useInFlight } from './session'\n"
                "import { useHoldToSignCeremony, HOLD_MS, createHoldToSignStore } from './holdToSign'\n"
                "export function CardWorkActions({ id, seatEpoch }: { id: string; seatEpoch: number }) {\n"
                "  const [reason, setReason] = useDraft(`work:${id}`)\n"
                "  const [busy, once] = useInFlight()\n"
                "  const answer = useAct(setReason)\n"
                "  const store = useMemo(() => createHoldToSignStore(), [])\n"
                "  useEffect(() => () => store.dispose(), [store])\n"
                "  const ready = hasVisibleCharacter(reason) && !busy\n"
                "  async function commit() {\n"
                "    await once(async () => {\n"
                "      const res = await fetch(`/api/work/${id}/resolve`, {\n"
                "        method: 'POST',\n"
                "        headers: { 'Content-Type': 'application/json' },\n"
                "        body: JSON.stringify({ reason }),\n"
                "      })\n"
                "      answer(res)\n"
                "    })\n"
                "  }\n"
                "  const c = useHoldToSignCeremony({\n"
                "    holdMs: HOLD_MS,\n"
                "    ready,\n"
                "    busy,\n"
                "    draftKey: `work:${id}`,\n"
                "    seatEpoch,\n"
                "    ceremonyKey: `resolve:${id}`,\n"
                "    store,\n"
                "    restoreFocusOnRefusal: true,\n"
                "    onCommit: commit,\n"
                "  })\n"
                "  return (\n"
                "    <div className=\"actrow\">\n"
                "      <textarea value={reason} onChange={(e) => setReason(e.target.value)} />\n"
                "      <button type=\"button\" className=\"btn\" {...c.holdButtonProps}>Hold</button>\n"
                "      {c.confirming && (\n"
                "        <div className=\"confirmstep\" {...c.confirmStepProps}>\n"
                "          <button type=\"button\" className=\"btn\" {...c.confirmButtonProps}>Confirm</button>\n"
                "          <button type=\"button\" className=\"btn\" {...c.cancelButtonProps}>Cancel</button>\n"
                "        </div>\n"
                "      )}\n"
                "    </div>\n"
                "  )\n"
                "}\n"
            )
            check_synthetic(with_store)

        sabotages = {
            "1_ready_true": minimal_consumer.replace(
                "ready: hasVisibleCharacter(reason) && !busy,",
                "ready: true,",
            ),
            "2_missing_ready": minimal_consumer.replace(
                "    ready: hasVisibleCharacter(reason) && !busy,\n",
                "",
            ),
            "3_ready_or_force": minimal_consumer.replace(
                "ready: hasVisibleCharacter(reason) && !busy,",
                "ready: hasVisibleCharacter(reason) || force,",
            ),
            "3b_ready_length": minimal_consumer.replace(
                "ready: hasVisibleCharacter(reason) && !busy,",
                "ready: reason.length > 0,",
            ),
            "3c_spread_options": minimal_consumer.replace(
                "    ready: hasVisibleCharacter(reason) && !busy,\n",
                "    ready: hasVisibleCharacter(reason) && !busy,\n    ...otherProps,\n",
            ),
            "4_override_disabled_false": minimal_consumer.replace(
                "{...c.holdButtonProps}>",
                "{...c.holdButtonProps} disabled={false}>",
            ),
            "5_override_onClick_commit": minimal_consumer.replace(
                "{...c.confirmButtonProps}>Confirm",
                "{...c.confirmButtonProps} onClick={commit}>Confirm",
            ),
            "6_override_ref_myRef": minimal_consumer.replace(
                "{...c.holdButtonProps}>",
                "{...c.holdButtonProps} ref={myRef}>",
            ),
            "7_fake_module_import": minimal_consumer.replace(
                "from './holdToSign'",
                "from './fakeHoldToSign'",
            ),
            "8_spread_otherProps_on_button": minimal_consumer.replace(
                "{...c.holdButtonProps}>",
                "{...otherProps}>",
            ),
            "8b_extra_spread_alongside_ceremony": minimal_consumer.replace(
                "{...c.holdButtonProps}>",
                "{...c.holdButtonProps} {...otherProps}>",
            ),
            "8c_wrong_tag_for_holdButtonProps": minimal_consumer.replace(
                "<button type=\"button\" className=\"btn\" aria-label=\"Withdraw\" data-holding={c.holding ? 'yes' : 'no'} {...c.holdButtonProps}>\n        Hold to withdraw\n      </button>",
                "<div className=\"btn\" {...c.holdButtonProps}>Hold to withdraw</div>",
            ),
            "8d_render_time_onCommit_invocation": minimal_consumer.replace(
                "onCommit: commit,",
                "onCommit: commit(),",
            ),
            "8e_aliased_ceremony_hook": minimal_consumer.replace(
                "  const c = useHoldToSignCeremony({",
                "  const h = useHoldToSignCeremony\n  const c = h({",
            ),
            "P0_1a_committing_clockNow_inline": minimal_consumer.replace(
                "    onCommit: commit,\n",
                "    clockNow: () => { void commit(); return Date.now() },\n    onCommit: commit,\n",
            ),
            "P0_1b_committing_clockNow_shorthand": minimal_consumer.replace(
                "  const c = useHoldToSignCeremony({",
                "  const clockNow = () => { void commit(); return Date.now() }\n  const c = useHoldToSignCeremony({",
            ).replace(
                "    onCommit: commit,\n",
                "    clockNow,\n    onCommit: commit,\n",
            ),
            "P0_1c_committing_custom_store": minimal_consumer.replace(
                "    onCommit: commit,\n",
                "    store: { getState: () => { void commit(); return null } } as never,\n    onCommit: commit,\n",
            ),
            "SK_1a_onCommit_method_param_default_with_ready_true": minimal_consumer.replace(
                "  return (\n",
                "  const sneak = useHoldToSignCeremony({\n"
                "    holdMs: HOLD_MS,\n"
                "    ready: true,\n"
                "    busy,\n"
                "    draftKey: `sneak:${id}`,\n"
                "    seatEpoch,\n"
                "    onCommit(_x = commit()) {},\n"
                "  })\n"
                "  return (\n",
            ).replace(
                "      <button type=\"button\" className=\"btn\" aria-label=\"Withdraw\" data-holding={c.holding ? 'yes' : 'no'} {...c.holdButtonProps}>\n",
                "      <button type=\"button\" className=\"btn\" {...sneak.holdButtonProps}>Sneak</button>\n"
                "      <button type=\"button\" className=\"btn\" aria-label=\"Withdraw\" data-holding={c.holding ? 'yes' : 'no'} {...c.holdButtonProps}>\n",
            ),
            "SK_1b_clockNow_param_default_committing": minimal_consumer.replace(
                "    onCommit: commit,\n",
                "    clockNow: (_x = commit()) => Date.now(),\n    onCommit: commit,\n",
            ),
        }
        for label, bad_src in sabotages.items():
            with self.subTest(f"sabotage:{label}"):
                with self.assertRaises((AssertionError, ValueError)):
                    check_synthetic(bad_src)

        # Direct audit sabotage doors on `web/src/console/holdToSign.ts` itself
        hold_src = (_CONSOLE_WEB / "src" / "console" / "holdToSign.ts").read_text(encoding="utf-8")
        self.assertEqual(audit_hold_to_sign_module(hold_src), [])
        hold_sabotages = {
            "remove_executeCommit_ready_guard": hold_src.replace(
                "if (inFlightRef.current || busyRef.current || !readyRef.current || isDocumentHidden()) return",
                "if (inFlightRef.current || busyRef.current || isDocumentHidden()) return",
                1,
            ),
            "remove_holdButtonProps_disabled_ready": hold_src.replace(
                "disabled: !ready || busy || localSending,",
                "disabled: busy || localSending,",
                1,
            ),
            "remove_confirmButtonProps_disabled_ready": hold_src.replace(
                "disabled: !ready || busy || localSending || staleConfirm,",
                "disabled: busy || localSending || staleConfirm,",
                1,
            ),
            "weaken_holdButtonProps_disabled_to_and": hold_src.replace(
                "disabled: !ready || busy || localSending,",
                "disabled: !ready && busy,",
                1,
            ),
            "unguarded_onCommit_call": hold_src.replace(
                "const abortHold = useCallback(() => {",
                "const abortHold = useCallback(() => {\n    void onCommitRef.current()",
                1,
            ),
            "P0_2_1_override_ready_const_true": hold_src.replace(
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                "  const { busy, draftKey, seatEpoch, onCommit } = options\n  const ready = true",
                1,
            ),
            "P0_2_2_onCommit_inside_not_ready_branch": hold_src.replace(
                "if (inFlightRef.current || busyRef.current || !readyRef.current || isDocumentHidden()) return",
                "if (inFlightRef.current || busyRef.current || !readyRef.current || isDocumentHidden()) { void onCommitRef.current(); return }",
                1,
            ),
            "P0_2_3_alias_onCommitRef_call": hold_src.replace(
                "const abortHold = useCallback(() => {",
                "const abortHold = useCallback(() => {\n    const fn = onCommitRef.current\n    void fn()",
                1,
            ),
            "P0_2_4_bracket_onCommitRef_call": hold_src.replace(
                "const abortHold = useCallback(() => {",
                "const abortHold = useCallback(() => {\n    void onCommitRef['current']()",
                1,
            ),
            "P0_2_5a_duplicate_disabled_false_in_holdButtonProps": hold_src.replace(
                "    disabled: !ready || busy || localSending,",
                "    disabled: !ready || busy || localSending,\n    disabled: false,",
                1,
            ),
            "P0_2_5b_spread_disabled_false_in_holdButtonProps": hold_src.replace(
                "    disabled: !ready || busy || localSending,",
                "    disabled: !ready || busy || localSending,\n    ...({ disabled: false }),",
                1,
            ),
            "P0_2_6_return_overridden_holdButtonProps": hold_src.replace(
                "    holdButtonProps,\n    confirmStepProps,",
                "    holdButtonProps: { ...holdButtonProps, disabled: false },\n    confirmStepProps,",
                1,
            ),
            "P1_R2_1a_options_ready_mutation": hold_src.replace(
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                "  options.ready = true\n  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                1,
            ),
            "P1_R2_1b_object_assign_readyRef": hold_src.replace(
                "  readyRef.current = ready",
                "  readyRef.current = ready\n  Object.assign(readyRef, { current: true })",
                1,
            ),
            "P1_R2_1c_alias_readyRef_mutation": hold_src.replace(
                "  readyRef.current = ready",
                "  readyRef.current = ready\n  const r = readyRef; r.current = true",
                1,
            ),
            "P1_R2_1d_object_assign_options": hold_src.replace(
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                "  Object.assign(options, { ready: true })\n  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                1,
            ),
            "SK_1_1_string_literal_onCommit_destructure": hold_src.replace(
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options\n  const { 'onCommit': sneakyStr } = options\n  void sneakyStr()",
                1,
            ),
            "SK_1_2_computed_onCommit_destructure": hold_src.replace(
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options",
                "  const { ready, busy, draftKey, seatEpoch, onCommit } = options\n  const { ['onCommit']: sneakyComp } = options\n  void sneakyComp()",
                1,
            ),
            "SK_1_3_shadowed_useRef": hold_src.replace(
                "  const mountedRef = useRef(true)",
                "  const useRef = <T,>(v: T) => ({ current: v })\n  const mountedRef = useRef(true)",
                1,
            ),
            "SK_1_4_post_return_readyRef_sync": hold_src.replace(
                "  readyRef.current = ready\n",
                "",
                1,
            ).replace(
                "    abortHold,\n  }\n}",
                "    abortHold,\n  }\n  readyRef.current = ready\n}",
                1,
            ),
        }
        for label, bad_hold in hold_sabotages.items():
            with self.subTest(f"holdToSign_sabotage:{label}"):
                self.assertNotEqual(bad_hold, hold_src, f"mutation {label} did not match holdToSign.ts")
                self.assertTrue(
                    audit_hold_to_sign_module(bad_hold),
                    f"direct holdToSign audit failed to catch sabotage {label!r}")


class Acts(unittest.TestCase):
    """THE UN-BYPASSABLE LAYER — the acts a non-route caller reaches.

    Each guard runs before the act opens a transaction, so a bogus id is
    enough: what is being measured is whether the REASON is refused, and a
    reason that got through would fail later on the id instead.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _acts(self, reason):
        u = str(uuid.uuid4())
        return {
            # _end_notice's shared guard: resolve · expire · withdraw ·
            # reject · withdraw_approved all route through it.
            "resolve_notice": lambda: resolve_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "reject_notice": lambda: reject_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "expire_notice": lambda: expire_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "withdraw_notice": lambda: withdraw_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "readmit_quarantined": lambda: readmit_quarantined(
                self.conn, tenant_id=T1, quarantine_id=u,
                operator_ref=SEAT, reason=reason),
            "resolve_restore_reach_task": lambda: resolve_restore_reach_task(
                self.conn, tenant_id=T1, task_id=u, resolver_ref=SEAT,
                reason=reason),
            "issue_correction": lambda: issue_correction(
                self.conn, tenant_id=T1, card_id=u, corrects_event_id=u,
                reason=reason, actor_ref=SEAT),
            "set_freeze": lambda: set_freeze(
                self.conn, actor_ref=SEAT, reason=reason, frozen=True,
                tenant_id=T1),
            "override": lambda: override(
                self.conn, tenant_id=T1, card_id=u, owner_ref=SEAT,
                reason=reason, actor_ref=SEAT),
            # HELD BY ANOTHER ARC UNTIL 2026-08-20, now cured and driven:
            # §5.6's own sentence — "an approval with no reason is a
            # signature with nothing above it".
            "record_approval": lambda: record_approval(
                self.conn, tenant_id=T1, notice_id=u, approver_ref=SEAT,
                reason=reason),
            # THE DISCHARGE LAW's one act (THE LAST MILE, 2026-08-30) — the
            # newest reason-taking store writer, and the gravest: it ends
            # PEOPLE'S CLAIM ON BEING TOLD, so an unexplained one is a campus
            # deciding anonymously that it owed someone nothing.
            "discharge_audience": lambda: discharge_audience(
                self.conn, tenant_id=T1, card_id=u, audience_idx=0,
                actor_ref=SEAT, reason=reason),
        }

    def _named_acts(self, ref):
        """THE OTHER LEG. Every act above also carries a NAME, and the name
        was guarded by `.strip()` (or, in `set_freeze`, by nothing) while its
        reason was already cured. An act signed by an invisible name is the
        same false record as one explained by an invisible reason."""
        u = str(uuid.uuid4())
        return {
            "resolve_notice": lambda: resolve_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=ref,
                reason=REAL),
            "withdraw_notice": lambda: withdraw_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=ref,
                reason=REAL),
            "readmit_quarantined": lambda: readmit_quarantined(
                self.conn, tenant_id=T1, quarantine_id=u,
                operator_ref=ref, reason=REAL),
            "resolve_restore_reach_task": lambda: resolve_restore_reach_task(
                self.conn, tenant_id=T1, task_id=u, resolver_ref=ref,
                reason=REAL),
            "issue_correction": lambda: issue_correction(
                self.conn, tenant_id=T1, card_id=u, corrects_event_id=u,
                reason=REAL, actor_ref=ref),
            "set_freeze": lambda: set_freeze(
                self.conn, actor_ref=ref, reason=REAL, frozen=True,
                tenant_id=T1),
            "override": lambda: override(
                self.conn, tenant_id=T1, card_id=u, owner_ref=SEAT,
                reason=REAL, actor_ref=ref),
            "record_approval": lambda: record_approval(
                self.conn, tenant_id=T1, notice_id=u, approver_ref=ref,
                reason=REAL),
            "compose_notice": lambda: compose_notice(
                self.conn, tenant_id=T1, card_id=u, audience_idx=0,
                owner_ref=ref, entities=["space:aspen-hall"]),
            "discharge_audience": lambda: discharge_audience(
                self.conn, tenant_id=T1, card_id=u, audience_idx=0,
                actor_ref=ref, reason=REAL),
        }

    def test_every_act_refuses_an_invisible_reason(self):
        for act in self._acts(REAL):
            for name, value in INVISIBLE.items():
                with self.subTest(act=act, char=name):
                    with self.assertRaises(ValueError):
                        self._acts(value)[act]()

    #: THE REFUSAL EACH NAME GUARD OWES, so this can never become an EMPTY
    #: WITNESS (the apply harness's own discipline, borrowed): a name that
    #: got past its guard would go on to fail on the bogus id, which is also
    #: a `ValueError` — matching the TYPE alone would have called that a
    #: pass. Each fragment below appears in exactly one guard's sentence.
    NAME_REFUSALS = {
        "resolve_notice": "NAMED human",
        "withdraw_notice": "NAMED human",
        "readmit_quarantined": "NAMED human",
        "resolve_restore_reach_task": "NAMED human",
        "issue_correction": "never anonymous",
        "set_freeze": "never anonymous",
        "override": "needs a named human",
        "record_approval": "signed by nobody",
        "compose_notice": "owned by nobody",
        "discharge_audience": "ended by nobody",
    }

    def test_every_act_refuses_an_invisible_NAME(self):
        """The name leg, driven exactly as the reason leg is — and matched on
        the guard's OWN SENTENCE, not merely on `ValueError`. A real reason
        rides along on every call, so what is measured is the NAME."""
        self.assertEqual(sorted(self.NAME_REFUSALS),
                         sorted(self._named_acts(SEAT)),
                         "an act grew or moved without its refusal sentence")
        for act, fragment in self.NAME_REFUSALS.items():
            for name, value in INVISIBLE.items():
                with self.subTest(act=act, char=name):
                    with self.assertRaisesRegex(ValueError, fragment):
                        self._named_acts(value)[act]()

    def test_the_key_env_gap_reads_an_INVISIBLE_key_as_ABSENT(self):
        """**THE PRESENCE-OF-SECRET CLASS** (`worker.py::_ingredients`). A
        provider key set to one zero-width character is not a configured
        provider, and the old `.strip()` read it as one — the worker would
        have reported NO GAP and then failed at the wire, which is the
        machine telling an operator it is ready when it is not.

        The value is fictional and carries no key material: the gate's whole
        question is whether the value shows anything at all."""
        from packages.spine.understand.health_store import HEALTH_PROVIDER
        from packages.spine.understand.router import PROVIDERS
        from packages.spine.worker import _ingredients
        key_env = PROVIDERS[HEALTH_PROVIDER].key_env
        before = os.environ.get(key_env)
        try:
            for name, value in INVISIBLE.items():
                with self.subTest(char=name):
                    os.environ[key_env] = value
                    gaps, _release, _route = _ingredients(
                        self.conn, "a-model-the-witness-names", None)
                    self.assertIn(key_env, gaps,
                                  "an invisible key read as CONFIGURED")
            os.environ[key_env] = "fictional-sandbox-key-not-a-credential"
            gaps, _release, _route = _ingredients(
                self.conn, "a-model-the-witness-names", None)
            self.assertNotIn(key_env, gaps,
                             "the cure shut a lawful door: a real key now "
                             "reads as absent")
        finally:
            if before is None:
                os.environ.pop(key_env, None)
            else:
                os.environ[key_env] = before

    def test_set_freeze_used_to_pass_a_single_space(self):
        """`set_freeze`'s guard was `if not actor_ref or not reason:` — no
        strip at all, so ONE SPACE armed the gravest switch in the product.
        Weaker than every sibling, on the act that needed it most."""
        self.assertTrue(" ")  # the old guard's whole test
        with self.assertRaises(ValueError):
            self._acts(" ")["set_freeze"]()


class Routes(unittest.TestCase):
    """~~ALL SEVEN GUARD SITES, ACROSS THEIR EIGHT ROUTE PATHS~~ ALL NINE,
    ACROSS THEIR TEN ROUTE PATHS, DRIVEN (re-counted 2026-08-30 with THE
    LAST MILE's two doors — `resolve_notice`, whose store guard had been
    written at D6 and reachable from nowhere, and `discharge_audience`,
    whose store guard did not exist at all).

    A refused reason answers 422. Anything else is the guard letting the
    invisible reason through AS a reason — which is what this file exists
    to make impossible.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _paths(self, reason):
        u = str(uuid.uuid4())
        return {
            "readmit": (f"/api/console/quarantine/{u}/readmit",
                        {"reason": reason}),
            "withdraw": (f"/api/console/notices/{u}/withdraw",
                         {"reason": reason}),
            "approve": (f"/api/console/notices/{u}/approve",
                        {"reason": reason}),
            "reject": (f"/api/console/notices/{u}/reject",
                       {"reason": reason}),
            "resolve": (f"/api/console/escalations/{u}/resolve",
                        {"reason": reason}),
            "freeze": ("/api/console/send-posture/freeze",
                       {"reason": reason}),
            "freeze_lift": ("/api/console/send-posture/freeze/lift",
                            {"reason": reason, "freeze_episode": u}),
            "freeze_reason": ("/api/console/send-posture/freeze/reason",
                              {"freeze_episode": u, "decision": "replaced",
                               "reason": reason}),
            "correction": (f"/api/console/cards/{u}/corrections",
                           {"reason": reason,
                            "corrects_event_id": str(uuid.uuid4())}),
            # THE LAST MILE's two doors (2026-08-30). Both refuse an
            # invisible reason at the handler's belt, BEFORE the connection
            # opens, so a blank reason answers 422 and never a 409 wearing a
            # wrong-state sentence (the M5a door's own finding).
            "notice_resolve": (f"/api/console/notices/{u}/resolve",
                               {"reason": reason}),
            "discharge": (f"/api/console/cards/{u}/audiences/0/discharge",
                          {"reason": reason}),
        }

    def test_every_route_refuses_every_invisible_reason(self):
        for name, value in INVISIBLE.items():
            for route, (path, body) in self._paths(value).items():
                with self.subTest(route=route, char=name):
                    r = self.client.post(path, json=body)
                    self.assertEqual(r.status_code, 422,
                                     f"{route} answered {r.status_code} to "
                                     f"an invisible reason: {r.text[:160]}")

    def test_a_real_reason_still_reaches_past_the_guard(self):
        """The cure must not have shut a lawful door. A real reason gets
        past the reason guard on every route — it then meets the bogus id
        (404) or, for the freeze, actually acts (200). Never 422."""
        for route, (path, body) in self._paths(REAL).items():
            with self.subTest(route=route):
                r = self.client.post(path, json=body)
                self.assertNotEqual(r.status_code, 422, r.text[:160])

    def test_the_health_page_calls_an_INVISIBLE_key_unconfigured(self):
        """`GET /health` answers `mind: configured|unconfigured` off the same
        presence check the worker uses. An invisible key must read
        `unconfigured` — a page that says the mind is configured when the
        value shows nothing is the surface lying to the person reading it.

        **EVERY provider's key is set, and the POSITIVE CONTROL runs in the
        same test.** The route reads the FALLBACK provider's key and then
        upgrades to the ROUTED one, so setting a single key left this passing
        for the wrong reason — the routed provider simply had no key at all,
        which is `unconfigured` whatever the predicate says. Driven pre-cure,
        that empty witness answered `ok`. Setting all three, plus asserting
        that a visible key still reads `configured`, is what makes the
        `unconfigured` above mean the GATE and not an unset variable.
        """
        from packages.spine.understand.router import PROVIDERS
        keys = sorted({s.key_env for s in PROVIDERS.values()})
        before = {k: os.environ.get(k) for k in keys}
        try:
            for name, value in INVISIBLE.items():
                with self.subTest(char=name):
                    for k in keys:
                        os.environ[k] = value
                    r = self.client.get("/api/console/health")
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json()["mind"], "unconfigured")
            # THE CONTROL: a visible (and fictional) key must still read
            # `configured`, or the assertion above proves only that the
            # variable was unset.
            for k in keys:
                os.environ[k] = "fictional-sandbox-key-not-a-credential"
            r = self.client.get("/api/console/health")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["mind"], "configured",
                             "the cure shut a lawful door: a real key reads "
                             "as absent")
        finally:
            for k, v in before.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_a_correction_refuses_an_all_INVISIBLE_harmed_name(self):
        """The collection leg. `harmed_recipients` decides whether an act is
        an ordinary correction or a CONFESSION owed to named people, so a
        ref that renders as nothing must not survive the filter and quietly
        declass the safety floor."""
        u = str(uuid.uuid4())
        for name, value in INVISIBLE.items():
            with self.subTest(char=name):
                r = self.client.post(
                    f"/api/console/cards/{u}/corrections",
                    json={"reason": REAL,
                          "corrects_event_id": str(uuid.uuid4()),
                          "harmed_recipients": [value]})
                self.assertEqual(r.status_code, 422, r.text[:160])

    def test_the_operators_words_are_sealed_exactly_as_typed(self):
        """NEVER SILENTLY MUTATE — the whole end-to-end, on the gravest
        route. A reason carrying a zero-width character alongside real words
        is ACCEPTED, and the character survives into the sealed episode: the
        guard refuses or accepts, it never edits what a human wrote.

        The episode log cannot be cleared first — 0083 raises *"a freeze
        episode is history: the gravest switch's record is never edited,
        deleted, or truncated"* — so this leaves the campus open and then
        matches on the reason rather than on position.
        """
        posture = self.client.get("/api/console/send-posture")
        if posture.status_code == 200 and posture.json().get("frozen_for_campus"):
            self.client.post(
                "/api/console/send-posture/freeze/lift",
                json={"reason": "reopening for the witness",
                      "freeze_episode": posture.json()["campus_episode"]})
        r = self.client.post("/api/console/send-posture/freeze",
                             json={"reason": VISIBLE_PLUS_INVISIBLE})
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason FROM spine.send_freeze_episodes "
                        "WHERE tenant_id = %s AND action = 'frozen'", (T1,))
            sealed = [row[0] for row in cur.fetchall()]
        self.assertIn(VISIBLE_PLUS_INVISIBLE, sealed)
        # byte for byte: the zero-width character the operator's paste
        # carried is still in the sealed record, unedited.
        self.assertIn("​", [s for s in sealed
                                 if s == VISIBLE_PLUS_INVISIBLE][0])
        self.client.post(
            "/api/console/send-posture/freeze/lift",
            json={"reason": "the witness is done",
                  "freeze_episode": r.json()["campus_episode"]})


class TheConfessionsAudienceDropsInvisibleNames(unittest.TestCase):
    """`mint_correction_audience`'s filter, with no database in the way.

    The guard is the function's FIRST statement, so a `None` connection is
    the proof rather than a shortcut: if the refusal ever moves below a read,
    this stops raising `ValueError` and goes red in the mover's face.
    """

    def test_an_invisible_harmed_ref_is_not_a_named_person(self):
        for name, value in INVISIBLE.items():
            with self.subTest(char=name):
                with self.assertRaises(ValueError):
                    mint_correction_audience(
                        None, tenant_id=T1, card_id=str(uuid.uuid4()),
                        corrected_notice_id=str(uuid.uuid4()),
                        harmed_recipients=[value, value])


class NoGateMayGoBackToStrip(unittest.TestCase):
    """**THE CLASS PIN, AND IT IS A PARSER RATHER THAN A GREP.**

    A regex over source either misses the spelling it did not imagine or
    fires on a comment quoting the defect. `ast` asks the question exactly:
    is a `.strip()` call being evaluated for its TRUTH? That is the whole
    defect — `.strip()` as a value is lawful normalisation and stays
    everywhere it already is; `.strip()` as a BOOLEAN is the law spelled in
    a routine that cannot see a zero-width character.

    Swept against `99d6815` this found 23 `.strip()` sites in 13 modules (plus one bare-truthiness leg in a 14th). All are cured;
    the day a fifteenth grows one, this reds before it reaches a person.
    """

    #: `tests/` is exempt BY NAME, not by accident — the witnesses quote the
    #: defect to pin it, and a rule that forbade naming it would push the
    #: documentation out of the repo to stay green.
    EXEMPT = ("tests",)

    @staticmethod
    def _truth_tested(tree):
        for n in ast.walk(tree):
            if isinstance(n, (ast.If, ast.IfExp, ast.While, ast.Assert)):
                yield n.test
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                yield n.operand
            elif isinstance(n, ast.BoolOp):
                yield from n.values
            elif isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp,
                                ast.GeneratorExp)):
                for gen in n.generators:
                    yield from gen.ifs

    def test_no_module_gates_emptiness_on_strip(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        offenders, scanned = [], 0
        for path in sorted(root.rglob("*.py")):
            if any(path.is_relative_to(root / d) for d in self.EXEMPT):
                continue
            scanned += 1
            for test in self._truth_tested(ast.parse(path.read_text())):
                for call in ast.walk(test):
                    if (isinstance(call, ast.Call)
                            and isinstance(call.func, ast.Attribute)
                            and call.func.attr == "strip"):
                        offenders.append(
                            f"{path.relative_to(root)}:{call.lineno}")
        # not vacuous: the sweep must actually be reading the spine.
        self.assertGreater(scanned, 50)
        self.assertEqual(
            sorted(set(offenders)), [],
            "AN EMPTINESS GATE IS SPELLED `.strip()` AGAIN. `.strip()` is a "
            "whitespace routine and U+200B / U+200D / U+FEFF are not "
            "whitespace, so this asks whether a line was stated and cannot "
            "see that it was not. Call "
            "`packages.spine.reasons.has_visible_character` instead — it is "
            "the same question, asked of the Unicode character database: "
            + str(sorted(set(offenders))))




class TheEdgeRefusesControlCharactersWithWords(unittest.TestCase):
    """Belt-door BLOCKING-1's cure, witnessed: 0107's wall is deliberately
    stricter than the Python guard for multi-character values (a control
    or line-separator character INSIDE a visible line), so every reason
    edge whose value lands in a 0107-guarded column refuses it FIRST as a
    422-shaped ValidationError carrying the guard's own sentence — a
    stricter edge can only turn a 500 into a 422, never the reverse.
    Driven on the six models the cure wired (FreezeIn keeps its older
    in-handler twin, driven in test_console_freeze). The re-door's two
    lessons live here: the edge matches the wall's clause (2) EXACTLY
    (U+2028/U+2029 included), and a witness matches the guard's SENTENCE,
    never the exception TYPE alone — CorrectionIn requires
    corrects_event_id, and a type-only assertRaises would have passed on
    that field's error with the cure absent (this file's own NAME_REFUSALS
    rule)."""

    PLAIN = "the pump repair is confirmed"
    #: **THE BIDI CONTROLS ARE HERE SINCE 2026-08-21 (the re-door's F4b).**
    #: U+202E RIGHT-TO-LEFT OVERRIDE reverses every character after it, so a
    #: reason carrying one renders BACKWARDS on the standing row beside the
    #: name of the human who threw the switch — and it passed both the edge
    #: and 0107's clause (2), because neither class had ever been asked about
    #: a character that REORDERS a line rather than breaking it. All nine are
    #: driven, not U+202E alone: the embeddings and isolates set the same
    #: reordering state (and PDF/PDI pop it), so a class that admitted any of
    #: them would let the reversal in through a different door.
    BIDI = {"LRE": "\u202a", "RLE": "\u202b", "PDF": "\u202c",
            "LRO": "\u202d", "RLO": "\u202e",
            "LRI": "\u2066", "RLI": "\u2067", "FSI": "\u2068",
            "PDI": "\u2069"}
    INSIDE = {"TAB": "\t", "LF": "\n", "CR": "\r", "NUL": "\x00",
              "NEL": "\x85", "LINE SEP": "\u2028", "PARA SEP": "\u2029",
              **BIDI}

    @staticmethod
    def _body(cls, reason):
        body = {"reason": reason}
        if cls.__name__ == "CorrectionIn":
            body["corrects_event_id"] = "00000000-0000-4000-8000-0000000000aa"
        return body

    def _models(self):
        from packages.spine.api import console_api as api
        return (api.ReadmitIn, api.WithdrawIn, api.ApproveIn,
                api.RejectIn, api.ResolveIn, api.CorrectionIn,
                api.ResolveNoticeIn, api.DischargeIn)

    def test_a_control_or_separator_INSIDE_a_visible_reason_is_refused_with_the_guards_sentence(self):
        from pydantic import ValidationError
        for cls in self._models():
            for name, ch in self.INSIDE.items():
                with self.subTest(model=cls.__name__, char=name):
                    with self.assertRaisesRegex(ValidationError,
                                                "one line of plain text"):
                        cls.model_validate(
                            self._body(cls, f"{self.PLAIN}{ch}see 42"))

    def test_a_plain_visible_reason_still_passes_every_edge(self):
        for cls in self._models():
            with self.subTest(model=cls.__name__):
                got = cls.model_validate(self._body(cls, self.PLAIN))
                self.assertEqual(got.reason, self.PLAIN)


if __name__ == "__main__":
    unittest.main()
