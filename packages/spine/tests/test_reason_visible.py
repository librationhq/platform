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
import json
import os
import pathlib
import re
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
const ts = require('./node_modules/typescript')

function visit(node, read) {
  read(node)
  ts.forEachChild(node, child => visit(child, read))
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

function localConstants(component, names) {
  // Direct declarations only. Another declaration of the same name
  // anywhere in the component makes this spelling ambiguous.
  const constants = new Map()
  if (!ts.isBlock(component.body)) return constants
  for (const statement of component.body.statements) {
    if (!ts.isVariableStatement(statement) || !(statement.declarationList.flags & ts.NodeFlags.Const)) continue
    for (const declaration of statement.declarationList.declarations) {
      if (ts.isIdentifier(declaration.name) && names.get(declaration.name.text) === 1
          && declaration.initializer) {
        constants.set(declaration.name.text, declaration.initializer)
      }
    }
  }
  return constants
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

function isReactExport(node, symbolAt, exportName) {
  node = unwrapExpr(node)
  if (!node) return false
  if (ts.isIdentifier(node)) return namedImport(node, symbolAt, 'react', exportName)
  let memberName = null
  let base = null
  if (ts.isPropertyAccessExpression(node)) {
    memberName = node.name.text
    base = node.expression
  } else if (ts.isElementAccessExpression(node)) {
    memberName = staticStringValue(node.argumentExpression)
    base = node.expression
  }
  if (memberName !== exportName || !base) return false
  const declarations = symbolAt(unwrapExpr(base))?.declarations
  if (declarations?.length !== 1) return false
  const declaration = declarations[0]
  const clause = ts.isNamespaceImport(declaration) ? declaration.parent : declaration
  return ts.isImportClause(clause) && !clause.isTypeOnly && clause.parent.moduleSpecifier.text === 'react'
}

function reactComponentWrapper(node, symbolAt) {
  return isReactExport(node, symbolAt, 'memo') || isReactExport(node, symbolAt, 'forwardRef')
}

function unwrapComponentWrappers(expr, symbolAt) {
  let value = unwrapExpr(expr)
  while (value && ts.isCallExpression(value) && !value.questionDotToken
      && value.arguments.length && reactComponentWrapper(value.expression, symbolAt)) {
    value = unwrapExpr(value.arguments[0])
  }
  return value
}

function mentionsPredicate(node, predicate) {
  return predicateName(node) || predicate(node) || ts.forEachChild(node, child => mentionsPredicate(child, predicate))
}

// Follow aliases only where the condition tree actually reads a bare name.
// A member name, quoted operand or meta-property is never rewritten.
function condition(node, scope) {
  const read = child => condition(child, scope)
  if (ts.isParenthesizedExpression(node)) return read(node.expression)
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
  if (ts.isCallExpression(node) && scope.predicate(node.expression)
      && !node.questionDotToken && !node.typeArguments
      && node.arguments.length === 1 && ts.isIdentifier(node.arguments[0])) {
    return ['atom', node.getText(), scope.argument(node.arguments[0])]
  }
  if (mentionsPredicate(node, scope.predicate)) return ['unreadable', node.getText()]
  return ['atom', node.getText(), null]
}

function isAssignmentOperator(kind) {
  return kind >= ts.SyntaxKind.FirstAssignment && kind <= ts.SyntaxKind.LastAssignment
}

function unwrapExpr(node) {
  while (node && (ts.isParenthesizedExpression(node) || ts.isAsExpression(node)
      || ts.isTypeAssertionExpression(node) || ts.isNonNullExpression(node)
      || ts.isSatisfiesExpression(node))) {
    node = node.expression
  }
  return node
}

function collectAssignmentTargets(node, checker, out) {
  node = unwrapExpr(node)
  if (!node) return
  if (ts.isIdentifier(node)) {
    const sym = checker.getSymbolAtLocation(node)
    if (sym) out.add(sym)
    return
  }
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
    collectAssignmentTargets(node.left, checker, out)
    return
  }
  if (ts.isObjectLiteralExpression(node)) {
    for (const prop of node.properties) {
      if (ts.isShorthandPropertyAssignment(prop)) {
        const sym = checker.getShorthandAssignmentValueSymbol(prop) ?? checker.getSymbolAtLocation(prop.name)
        if (sym) out.add(sym)
      } else if (ts.isPropertyAssignment(prop)) {
        collectAssignmentTargets(prop.initializer, checker, out)
      } else if (ts.isSpreadAssignment(prop)) {
        collectAssignmentTargets(prop.expression, checker, out)
      }
    }
    return
  }
  if (ts.isArrayLiteralExpression(node)) {
    for (const el of node.elements) {
      if (ts.isOmittedExpression(el)) continue
      collectAssignmentTargets(ts.isSpreadElement(el) ? el.expression : el, checker, out)
    }
  }
}

function staticStringValue(node) {
  node = unwrapExpr(node)
  if (!node) return null
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return node.text
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const left = staticStringValue(node.left)
    const right = staticStringValue(node.right)
    if (left !== null && right !== null) return left + right
  }
  return null
}

function propKeyName(nameNode) {
  if (!nameNode) return null
  if (ts.isIdentifier(nameNode)) return nameNode.text
  if (ts.isStringLiteral(nameNode) || ts.isNoSubstitutionTemplateLiteral(nameNode)) return nameNode.text
  if (ts.isComputedPropertyName(nameNode)) return staticStringValue(nameNode.expression)
  return null
}

function rootIdentifierSymbol(node, symbolAt) {
  node = unwrapExpr(node)
  while (node && (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node))) {
    node = unwrapExpr(node.expression)
  }
  return node && ts.isIdentifier(node) ? symbolAt(node) : null
}

function isTimerScheduleCall(node, symbolAt) {
  node = unwrapExpr(node)
  if (!node || !ts.isCallExpression(node)) return false
  const callee = unwrapExpr(node.expression)
  return ts.isIdentifier(callee)
    && (callee.text === 'setTimeout' || callee.text === 'setInterval')
    && !symbolAt(callee)?.declarations?.length
}

function assignedSymbols(component, checker) {
  const assigned = new Set()
  const scan = node => {
    if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      collectAssignmentTargets(node.left, checker, assigned)
    } else if ((ts.isPrefixUnaryExpression(node) || ts.isPostfixUnaryExpression(node))
        && (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken)) {
      collectAssignmentTargets(node.operand, checker, assigned)
    } else if ((ts.isForInStatement(node) || ts.isForOfStatement(node))
        && !ts.isVariableDeclarationList(node.initializer)) {
      collectAssignmentTargets(node.initializer, checker, assigned)
    }
  }
  for (const parameter of component.parameters) visit(parameter, scan)
  visit(component.body, scan)
  return assigned
}

function alwaysExits(stmt) {
  if (!stmt) return false
  if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)) return true
  if (ts.isBlock(stmt)) return stmt.statements.some(alwaysExits)
  if (ts.isIfStatement(stmt)) {
    return !!stmt.elseStatement && alwaysExits(stmt.thenStatement) && alwaysExits(stmt.elseStatement)
  }
  return false
}

const DISABLEABLE_TAGS = new Set(['button', 'input', 'select', 'textarea'])
const CREATE_FACTORY_NAMES = new Set(['createElement', 'jsx', 'jsxs', 'jsxDEV'])
const CLONE_FACTORY_NAMES = new Set(['cloneElement'])

function collectElementFactories(rootNodes, symbolAt, checker) {
  const createSyms = new Set()
  const cloneSyms = new Set()
  const createContainerSyms = new Set()
  const cloneContainerSyms = new Set()
  const reactNamespaceSyms = new Set()
  const jsxNamespaceSyms = new Set()

  for (const root of rootNodes) {
    if (!root || !ts.isSourceFile(root)) continue
    for (const stmt of root.statements) {
      if (!ts.isImportDeclaration(stmt) || !stmt.importClause || stmt.importClause.isTypeOnly) continue
      const mod = stmt.moduleSpecifier.text
      const isReact = mod === 'react'
      const isJsxRt = mod === 'react/jsx-runtime' || mod === 'react/jsx-dev-runtime'
      if (!isReact && !isJsxRt) continue
      if (stmt.importClause.name) {
        const sym = symbolAt(stmt.importClause.name)
        if (sym) (isReact ? reactNamespaceSyms : jsxNamespaceSyms).add(sym)
      }
      const nb = stmt.importClause.namedBindings
      if (nb && ts.isNamespaceImport(nb)) {
        const sym = symbolAt(nb.name)
        if (sym) (isReact ? reactNamespaceSyms : jsxNamespaceSyms).add(sym)
      }
    }
  }

  function mergeKinds(a, b) {
    if (a === 'clone' || b === 'clone') return 'clone'
    if (a === 'create' || b === 'create') return 'create'
    return null
  }

  function directNamedFactory(node) {
    if (!ts.isIdentifier(node)) return null
    if (namedImport(node, symbolAt, 'react', 'createElement')
        || namedImport(node, symbolAt, 'react/jsx-runtime', 'jsx')
        || namedImport(node, symbolAt, 'react/jsx-runtime', 'jsxs')
        || namedImport(node, symbolAt, 'react/jsx-dev-runtime', 'jsxDEV')
        || namedImport(node, symbolAt, 'react/jsx-dev-runtime', 'jsx')
        || namedImport(node, symbolAt, 'react/jsx-dev-runtime', 'jsxs')) {
      return 'create'
    }
    if (namedImport(node, symbolAt, 'react', 'cloneElement')) return 'clone'
    const sym = symbolAt(node)
    if (sym && createSyms.has(sym)) return 'create'
    if (sym && cloneSyms.has(sym)) return 'clone'
    if (node.text === 'createElement') return 'create'
    if (node.text === 'cloneElement') return 'clone'
    if (CREATE_FACTORY_NAMES.has(node.text) && !sym?.declarations?.length) return 'create'
    return null
  }

  function returnExprKind(fnNode, seen) {
    if (!fnNode || !fnNode.body) return null
    if (!ts.isBlock(fnNode.body)) return kindOf(fnNode.body, seen)
    let found = null
    function scanBody(n) {
      if (!n || n !== fnNode.body && ts.isFunctionLike(n)) return
      if (ts.isReturnStatement(n) && n.expression) {
        found = mergeKinds(found, kindOf(n.expression, seen))
        return
      }
      ts.forEachChild(n, scanBody)
    }
    scanBody(fnNode.body)
    return found
  }

  function containerKinds(expr, seen = new Set()) {
    const kinds = new Set()
    expr = unwrapExpr(expr)
    if (!expr) return kinds
    if (ts.isObjectLiteralExpression(expr)) {
      for (const prop of expr.properties) {
        if (ts.isPropertyAssignment(prop)) {
          const k = kindOf(prop.initializer, seen)
          if (k) kinds.add(k)
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          const sym = checker.getShorthandAssignmentValueSymbol(prop)
          if (sym && createSyms.has(sym)) kinds.add('create')
          if (sym && cloneSyms.has(sym)) kinds.add('clone')
          const dk = directNamedFactory(prop.name)
          if (dk) kinds.add(dk)
        } else if (ts.isSpreadAssignment(prop)) {
          const rootSym = rootIdentifierSymbol(prop.expression, symbolAt)
          if (rootSym && (createContainerSyms.has(rootSym) || reactNamespaceSyms.has(rootSym) || jsxNamespaceSyms.has(rootSym))) {
            kinds.add('create')
          }
          if (rootSym && (cloneContainerSyms.has(rootSym) || reactNamespaceSyms.has(rootSym))) {
            kinds.add('clone')
          }
          for (const ck of containerKinds(prop.expression, seen)) kinds.add(ck)
        }
      }
    } else if (ts.isArrayLiteralExpression(expr)) {
      for (const el of expr.elements) {
        const inner = ts.isSpreadElement(el) ? el.expression : el
        const k = kindOf(inner, seen)
        if (k) kinds.add(k)
        for (const ck of containerKinds(inner, seen)) kinds.add(ck)
      }
    }
    return kinds
  }

  function kindOf(expr, seen = new Set()) {
    expr = unwrapExpr(expr)
    if (!expr) return null
    if (ts.isIdentifier(expr)) return directNamedFactory(expr)
    if (ts.isBinaryExpression(expr)) {
      const op = expr.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) return kindOf(expr.right, seen)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.AmpersandAmpersandToken
          || op === ts.SyntaxKind.QuestionQuestionToken) {
        return mergeKinds(kindOf(expr.left, seen), kindOf(expr.right, seen))
      }
    }
    if (ts.isConditionalExpression(expr)) {
      return mergeKinds(kindOf(expr.whenTrue, seen), kindOf(expr.whenFalse, seen))
    }
    if (ts.isPropertyAccessExpression(expr) || ts.isElementAccessExpression(expr)) {
      const prop = ts.isPropertyAccessExpression(expr)
        ? expr.name.text : staticStringValue(expr.argumentExpression)
      if (prop && CREATE_FACTORY_NAMES.has(prop)) return 'create'
      if (prop && CLONE_FACTORY_NAMES.has(prop)) return 'clone'
      if (prop === 'bind' || prop === 'call' || prop === 'apply') return kindOf(expr.expression, seen)
      const base = unwrapExpr(expr.expression)
      if (base && (ts.isArrayLiteralExpression(base) || ts.isObjectLiteralExpression(base))) {
        const cks = containerKinds(base, seen)
        if (cks.has('clone')) return 'clone'
        if (cks.has('create')) return 'create'
        return null
      }
      const rootSym = rootIdentifierSymbol(base, symbolAt)
      if (!prop && rootSym) {
        if (reactNamespaceSyms.has(rootSym)) return 'clone'
        if (jsxNamespaceSyms.has(rootSym)) return 'create'
      }
      if (rootSym && cloneContainerSyms.has(rootSym)) return 'clone'
      if (rootSym && createContainerSyms.has(rootSym)) return 'create'
      return null
    }
    if (ts.isCallExpression(expr)) {
      const callee = unwrapExpr(expr.expression)
      if (callee && (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
        const prop = ts.isPropertyAccessExpression(callee)
          ? callee.name.text : staticStringValue(callee.argumentExpression)
        if (prop === 'bind') return kindOf(callee.expression, seen)
      }
      if (callee && (ts.isArrowFunction(callee) || ts.isFunctionExpression(callee))) {
        return returnExprKind(callee, seen)
      }
      if (callee && ts.isIdentifier(callee)) {
        const cSym = symbolAt(callee)
        if (cSym && !seen.has(cSym)) {
          seen.add(cSym)
          let found = null
          for (const decl of cSym.declarations ?? []) {
            const fn = ts.isFunctionDeclaration(decl) ? decl
              : (ts.isVariableDeclaration(decl) && decl.initializer ? unwrapExpr(decl.initializer) : null)
            if (fn && ts.isFunctionLike(fn)) {
              found = mergeKinds(found, returnExprKind(fn, seen))
            }
          }
          if (found) return found
        }
      }
    }
    return null
  }

  function addSym(kind, sym, asContainer = false) {
    if (!sym || !kind) return false
    const set = asContainer
      ? (kind === 'clone' ? cloneContainerSyms : createContainerSyms)
      : (kind === 'clone' ? cloneSyms : createSyms)
    if (set.has(sym)) return false
    set.add(sym)
    return true
  }

  let changed = true
  while (changed) {
    changed = false
    for (const root of rootNodes) {
      if (!root) continue
      visit(root, node => {
        if (ts.isVariableDeclaration(node) && node.initializer) {
          const init = unwrapExpr(node.initializer)
          const initRoot = rootIdentifierSymbol(init, symbolAt)
          if (ts.isIdentifier(node.name)) {
            const sym = symbolAt(node.name)
            const k = kindOf(init)
            if (k && addSym(k, sym)) changed = true
            for (const ck of containerKinds(init)) {
              if (addSym(ck, sym, true)) changed = true
            }
            if (initRoot && sym) {
              if (reactNamespaceSyms.has(initRoot) && !reactNamespaceSyms.has(sym)) {
                reactNamespaceSyms.add(sym); changed = true
              }
              if (jsxNamespaceSyms.has(initRoot) && !jsxNamespaceSyms.has(sym)) {
                jsxNamespaceSyms.add(sym); changed = true
              }
              if (createContainerSyms.has(initRoot) && addSym('create', sym, true)) changed = true
              if (cloneContainerSyms.has(initRoot) && addSym('clone', sym, true)) changed = true
            }
          } else if (ts.isObjectBindingPattern(node.name)) {
            for (const el of node.name.elements) {
              if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
              const sym = symbolAt(el.name)
              const propName = propKeyName(el.propertyName ?? el.name)
              if (propName && CREATE_FACTORY_NAMES.has(propName)) {
                if (addSym('create', sym)) changed = true
              } else if (propName && CLONE_FACTORY_NAMES.has(propName)) {
                if (addSym('clone', sym)) changed = true
              } else if (init && ts.isObjectLiteralExpression(init) && propName) {
                for (const p of init.properties) {
                  if (ts.isPropertyAssignment(p) && propKeyName(p.name) === propName) {
                    const k = kindOf(p.initializer)
                    if (k && addSym(k, sym)) changed = true
                  } else if (ts.isShorthandPropertyAssignment(p) && p.name.text === propName) {
                    const shSym = checker.getShorthandAssignmentValueSymbol(p)
                    if (shSym && cloneSyms.has(shSym) && addSym('clone', sym)) changed = true
                    if (shSym && createSyms.has(shSym) && addSym('create', sym)) changed = true
                    const k = kindOf(p.name)
                    if (k && addSym(k, sym)) changed = true
                  }
                }
              } else if (initRoot) {
                if (cloneContainerSyms.has(initRoot) && addSym('clone', sym)) changed = true
                if (createContainerSyms.has(initRoot) && addSym('create', sym)) changed = true
              }
            }
          } else if (ts.isArrayBindingPattern(node.name) && init) {
            if (ts.isArrayLiteralExpression(init)) {
              node.name.elements.forEach((el, idx) => {
                if (ts.isBindingElement(el) && ts.isIdentifier(el.name) && idx < init.elements.length) {
                  const k = kindOf(init.elements[idx])
                  if (k && addSym(k, symbolAt(el.name))) changed = true
                }
              })
            } else if (initRoot) {
              for (const el of node.name.elements) {
                if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
                const sym = symbolAt(el.name)
                if (cloneContainerSyms.has(initRoot) && addSym('clone', sym)) changed = true
                if (createContainerSyms.has(initRoot) && addSym('create', sym)) changed = true
              }
            }
          }
        } else if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
          const k = kindOf(node.right)
          if (k) {
            const targets = new Set()
            collectAssignmentTargets(node.left, checker, targets)
            for (const sym of targets) {
              if (addSym(k, sym)) changed = true
            }
            const lhs = unwrapExpr(node.left)
            if (lhs && (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))) {
              const rootSym = rootIdentifierSymbol(lhs, symbolAt)
              if (addSym(k, rootSym, true)) changed = true
            }
          }
        } else if (ts.isCallExpression(node) && node.arguments.length >= 1) {
          const callee = unwrapExpr(node.expression)
          if (ts.isIdentifier(callee)) {
            const cSym = symbolAt(callee)
            if (cSym) {
              for (const decl of cSym.declarations ?? []) {
                const fn = ts.isFunctionDeclaration(decl) ? decl
                  : (ts.isVariableDeclaration(decl) && decl.initializer ? unwrapExpr(decl.initializer) : null)
                if (fn && ts.isFunctionLike(fn)) {
                  for (let i = 0; i < fn.parameters.length && i < node.arguments.length; i++) {
                    const k = kindOf(node.arguments[i])
                    if (k && ts.isIdentifier(fn.parameters[i].name)) {
                      if (addSym(k, symbolAt(fn.parameters[i].name))) changed = true
                    }
                  }
                }
              }
            }
          }
        }
      })
    }
  }

  function callKind(node) {
    if (!ts.isCallExpression(node) || !node.arguments.length) return null
    const callee = unwrapExpr(node.expression)
    if (!callee) return null
    const hasSpread = node.arguments.some(ts.isSpreadElement)
    if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
      const prop = ts.isPropertyAccessExpression(callee)
        ? callee.name.text : staticStringValue(callee.argumentExpression)
      const base = unwrapExpr(callee.expression)
      if (prop === 'apply' && ts.isIdentifier(base) && base.text === 'Reflect'
          && !symbolAt(base)?.declarations?.length) {
        const k = kindOf(node.arguments[0])
        if (k) return { kind: k, mode: 'apply', tagArg: null, propsArg: null }
      }
      if (prop === 'call') {
        const k = kindOf(callee.expression)
        if (k) {
          if (hasSpread || !node.arguments[1]) return { kind: k, mode: 'apply', tagArg: null, propsArg: null }
          return { kind: k, mode: 'call', tagArg: node.arguments[1], propsArg: node.arguments[2] }
        }
      } else if (prop === 'apply') {
        const k = kindOf(callee.expression)
        if (k) return { kind: k, mode: 'apply', tagArg: null, propsArg: null }
      }
    }
    const k = kindOf(callee)
    if (k) {
      if (hasSpread || !node.arguments[0]) return { kind: k, mode: 'apply', tagArg: null, propsArg: null }
      return { kind: k, mode: 'direct', tagArg: node.arguments[0], propsArg: node.arguments[1] }
    }
    return null
  }

  return { kindOf, callKind }
}

function clonePropsTouchGate(propsArg) {
  const props = propsArg ? unwrapExpr(propsArg) : null
  if (!props || props.kind === ts.SyntaxKind.NullKeyword
      || (ts.isIdentifier(props) && props.text === 'undefined')) {
    return false
  }
  if (!ts.isObjectLiteralExpression(props)) return true
  for (const prop of props.properties) {
    if (ts.isSpreadAssignment(prop)) return true
    if (ts.isShorthandPropertyAssignment(prop)) {
      if (prop.name.text === 'disabled' || prop.name.text === 'ready') return true
    } else if (ts.isPropertyAssignment(prop) || ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop)) {
      const key = propKeyName(prop.name)
      if (!key || key === 'disabled' || key === 'ready') return true
    } else {
      return true
    }
  }
  return false
}

function jsxControls(component, symbolAt, factories, jsxComponentSyms = null) {
  const controls = []
  function collect(node, guards, inNestedFn) {
    if (!node) return
    if (node !== component && ts.isFunctionLike(node)) {
      collect(node.body, [], true)
      return
    }
    if (ts.isBlock(node)) {
      const blockGuards = guards.slice()
      for (const stmt of node.statements) {
        collect(stmt, blockGuards, inNestedFn)
        if (ts.isIfStatement(stmt) && !stmt.elseStatement && alwaysExits(stmt.thenStatement)) {
          blockGuards.push([stmt.expression, true])
        }
      }
      return
    }
    if (ts.isIfStatement(node)) {
      collect(node.expression, guards, inNestedFn)
      collect(node.thenStatement, [...guards, [node.expression, false]], inNestedFn)
      if (node.elseStatement) {
        collect(node.elseStatement, [...guards, [node.expression, true]], inNestedFn)
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collect(node.condition, guards, inNestedFn)
      collect(node.whenTrue, [...guards, [node.condition, false]], inNestedFn)
      collect(node.whenFalse, [...guards, [node.condition, true]], inNestedFn)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        collect(node.left, guards, inNestedFn)
        collect(node.right, [...guards, [node.left, false]], inNestedFn)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken) {
        collect(node.left, guards, inNestedFn)
        collect(node.right, [...guards, [node.left, true]], inNestedFn)
        return
      }
    }
    if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
      const attributes = new Map()
      const allAttrExprs = []
      const spreadExprs = []
      for (const attr of node.attributes.properties) {
        if (ts.isJsxSpreadAttribute(attr)) {
          attributes.clear() // a spread may override an earlier prop
          spreadExprs.push(attr.expression)
        } else if (ts.isIdentifier(attr.name)) {
          const value = attr.initializer
          const expr = value && ts.isJsxExpression(value) ? value.expression : undefined
          attributes.set(attr.name.text, expr)
          if (expr) allAttrExprs.push([attr.name.text, expr])
        } else {
          attributes.clear()
          spreadExprs.push(attr)
        }
      }
      const isNative = ts.isIdentifier(node.tagName) && /^[a-z]/.test(node.tagName.text)
      controls.push({
        node,
        tag: node.tagName,
        tagText: node.tagName.getText(),
        isNative,
        isClone: false,
        isDirectCall: false,
        cloneTouchesGate: false,
        attributes,
        allAttrExprs,
        spreadExprs,
        renderGuards: guards.slice(),
        inNestedFn,
      })
    } else {
      const factory = factories ? factories.callKind(node) : null
      if (factory && (factory.kind === 'clone' || factory.mode === 'apply')) {
        controls.push({
          node,
          tag: null,
          tagText: factory.kind === 'clone' ? 'cloneElement' : 'createElement.apply',
          isNative: false,
          isClone: factory.kind === 'clone',
          isDirectCall: false,
          cloneTouchesGate: factory.kind === 'clone'
            && (factory.mode === 'apply' || clonePropsTouchGate(factory.propsArg)),
          attributes: new Map(),
          allAttrExprs: [],
          spreadExprs: [...node.arguments],
          renderGuards: guards.slice(),
          inNestedFn,
        })
      } else if (factory && factory.kind === 'create' && factory.tagArg) {
        const tagArg = unwrapExpr(factory.tagArg)
        const tagStr = staticStringValue(tagArg)
        const isNative = tagStr !== null && /^[a-z]/.test(tagStr)
        const tagText = tagStr ?? (tagArg ? tagArg.getText() : '<unknown>')
        const attributes = new Map()
        const allAttrExprs = []
        const spreadExprs = []
        const propsArg = factory.propsArg ? unwrapExpr(factory.propsArg) : null
        if (propsArg && propsArg.kind !== ts.SyntaxKind.NullKeyword
            && !(ts.isIdentifier(propsArg) && propsArg.text === 'undefined')) {
          if (ts.isObjectLiteralExpression(propsArg)) {
            for (const prop of propsArg.properties) {
              if (ts.isSpreadAssignment(prop)) {
                attributes.clear()
                spreadExprs.push(prop.expression)
              } else if (ts.isShorthandPropertyAssignment(prop)) {
                attributes.set(prop.name.text, prop.name)
                allAttrExprs.push([prop.name.text, prop])
              } else if (ts.isPropertyAssignment(prop)) {
                const key = propKeyName(prop.name)
                if (key) {
                  attributes.set(key, prop.initializer)
                  allAttrExprs.push([key, prop.initializer])
                } else {
                  attributes.clear()
                  spreadExprs.push(prop)
                }
              } else if (ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop)) {
                const key = propKeyName(prop.name)
                if (key) {
                  attributes.set(key, prop)
                  allAttrExprs.push([key, prop])
                } else {
                  attributes.clear()
                  spreadExprs.push(prop)
                }
              } else {
                attributes.clear()
                spreadExprs.push(prop)
              }
            }
          } else {
            spreadExprs.push(propsArg)
          }
        }
        controls.push({
          node,
          tag: tagArg,
          tagText,
          isNative,
          isClone: false,
          isDirectCall: false,
          cloneTouchesGate: false,
          attributes,
          allAttrExprs,
          spreadExprs,
          renderGuards: guards.slice(),
          inNestedFn,
        })
      } else if (ts.isCallExpression(node) && jsxComponentSyms && jsxComponentSyms.size) {
        const callee = unwrapExpr(node.expression)
        let targetExpr = callee
        let argExprs = [...node.arguments]
        if (callee && (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
          const prop = ts.isPropertyAccessExpression(callee)
            ? callee.name.text : staticStringValue(callee.argumentExpression)
          if (prop === 'call' || prop === 'apply') {
            targetExpr = unwrapExpr(callee.expression)
            argExprs = node.arguments.slice(1)
          }
        }
        const targetSym = targetExpr && ts.isIdentifier(targetExpr) ? symbolAt(targetExpr) : null
        const targetRoot = targetExpr ? rootIdentifierSymbol(targetExpr, symbolAt) : null
        if ((targetSym && jsxComponentSyms.has(targetSym))
            || (targetRoot && jsxComponentSyms.has(targetRoot))) {
          controls.push({
            node,
            tag: targetExpr,
            tagText: `${targetExpr.getText()}()`,
            isNative: false,
            isClone: false,
            isDirectCall: true,
            cloneTouchesGate: false,
            attributes: new Map(),
            allAttrExprs: [],
            spreadExprs: argExprs,
            renderGuards: guards.slice(),
            inNestedFn,
          })
        }
      }
    }
    ts.forEachChild(node, child => collect(child, guards, inNestedFn))
  }
  collect(component.body, [], false)
  return controls
}

function parameterProps(component, names, symbolAt, assigned) {
  const props = new Map()
  const propsByName = new Map()
  let hasRest = false
  const parameter = component.parameters[0]
  if (!parameter || !ts.isObjectBindingPattern(parameter.name)) {
    return { props, propsByName, hasRest: !!parameter }
  }
  for (const field of parameter.name.elements) {
    if (field.dotDotDotToken) {
      hasRest = true
      continue
    }
    const property = field.propertyName ?? field.name
    if (ts.isIdentifier(property) && ts.isIdentifier(field.name)
        && !field.initializer
        && names.get(field.name.text) === 1) {
      const symbol = symbolAt(field.name)
      if (symbol && !assigned.has(symbol)) {
        props.set(symbol, property.text)
        propsByName.set(property.text, symbol)
      }
    }
  }
  return { props, propsByName, hasRest }
}

function collectBindingSymbols(bindingName, symbolAt, out) {
  if (ts.isIdentifier(bindingName)) {
    const sym = symbolAt(bindingName)
    if (sym) out.push(sym)
  } else if (ts.isObjectBindingPattern(bindingName) || ts.isArrayBindingPattern(bindingName)) {
    for (const el of bindingName.elements) {
      if (ts.isBindingElement(el)) collectBindingSymbols(el.name, symbolAt, out)
    }
  }
}

const GLOBAL_SINK_PROPS = new Set(['fetch', 'XMLHttpRequest', 'eval', 'Function'])
const NAVIGATOR_SINK_PROPS = new Set(['sendBeacon'])
const GLOBAL_CHAIN_PROPS = new Set(['window', 'globalThis', 'self', 'top', 'parent', 'frames'])
const TRACKED_HOOK_NAMES = new Set([
  'useEffect', 'useLayoutEffect', 'useInsertionEffect', 'useMemo',
  'useState', 'useReducer', 'useDraft', 'useRef', 'useCallback',
])

function collectGlobalAliases(rootNodes, symbolAt, checker) {
  const globalSyms = new Set()
  const navigatorSyms = new Set()
  const globalContainerSyms = new Set()
  const navigatorContainerSyms = new Set()

  function returnMatches(fnNode, pred, seen) {
    if (!fnNode || !fnNode.body) return false
    if (!ts.isBlock(fnNode.body)) return pred(fnNode.body, seen)
    let found = false
    function scanBody(n) {
      if (found || !n || (n !== fnNode.body && ts.isFunctionLike(n))) return
      if (ts.isReturnStatement(n) && n.expression) {
        if (pred(n.expression, seen)) found = true
        return
      }
      ts.forEachChild(n, scanBody)
    }
    scanBody(fnNode.body)
    return found
  }

  function containerHas(expr, pred, containerSet, seen) {
    expr = unwrapExpr(expr)
    if (!expr) return false
    if (ts.isObjectLiteralExpression(expr)) {
      for (const prop of expr.properties) {
        if (ts.isPropertyAssignment(prop) && pred(prop.initializer, seen)) return true
        if (ts.isShorthandPropertyAssignment(prop)) {
          const sym = checker.getShorthandAssignmentValueSymbol(prop)
          if (sym && ((pred === isGlobalExpr && globalSyms.has(sym))
              || (pred === isNavigatorExpr && navigatorSyms.has(sym)))) return true
          if (pred(prop.name, seen)) return true
        }
        if (ts.isSpreadAssignment(prop)) {
          const rSym = rootIdentifierSymbol(prop.expression, symbolAt)
          if (rSym && containerSet.has(rSym)) return true
          if (containerHas(prop.expression, pred, containerSet, seen)) return true
        }
      }
    } else if (ts.isArrayLiteralExpression(expr)) {
      for (const el of expr.elements) {
        const inner = ts.isSpreadElement(el) ? el.expression : el
        if (pred(inner, seen)) return true
        if (containerHas(inner, pred, containerSet, seen)) return true
      }
    }
    return false
  }

  function isGlobalExpr(node, seen = new Set()) {
    node = unwrapExpr(node)
    if (!node) return false
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) return isGlobalExpr(node.right, seen)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.AmpersandAmpersandToken
          || op === ts.SyntaxKind.QuestionQuestionToken) {
        return isGlobalExpr(node.left, seen) || isGlobalExpr(node.right, seen)
      }
    }
    if (ts.isConditionalExpression(node)) {
      return isGlobalExpr(node.whenTrue, seen) || isGlobalExpr(node.whenFalse, seen)
    }
    if (ts.isIdentifier(node)) {
      const sym = symbolAt(node)
      if ((node.text === 'window' || node.text === 'globalThis' || node.text === 'self')
          && !sym?.declarations?.length) return true
      return !!(sym && globalSyms.has(sym))
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const prop = ts.isPropertyAccessExpression(node)
        ? node.name.text : staticStringValue(node.argumentExpression)
      if (prop && GLOBAL_CHAIN_PROPS.has(prop) && isGlobalExpr(node.expression, seen)) return true
      const base = unwrapExpr(node.expression)
      if (base && (ts.isArrayLiteralExpression(base) || ts.isObjectLiteralExpression(base))) {
        if (containerHas(base, isGlobalExpr, globalContainerSyms, seen)) return true
      }
      const rootSym = rootIdentifierSymbol(base, symbolAt)
      if (rootSym && globalContainerSyms.has(rootSym)) return true
    }
    if (ts.isCallExpression(node)) {
      const callee = unwrapExpr(node.expression)
      if (callee && (ts.isArrowFunction(callee) || ts.isFunctionExpression(callee))) {
        return returnMatches(callee, isGlobalExpr, seen)
      }
      if (callee && ts.isIdentifier(callee)) {
        const cSym = symbolAt(callee)
        if (cSym && !seen.has(cSym)) {
          seen.add(cSym)
          for (const decl of cSym.declarations ?? []) {
            const fn = ts.isFunctionDeclaration(decl) ? decl
              : (ts.isVariableDeclaration(decl) && decl.initializer ? unwrapExpr(decl.initializer) : null)
            if (fn && ts.isFunctionLike(fn) && returnMatches(fn, isGlobalExpr, seen)) return true
          }
        }
      }
    }
    return false
  }

  function isNavigatorExpr(node, seen = new Set()) {
    node = unwrapExpr(node)
    if (!node) return false
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) return isNavigatorExpr(node.right, seen)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.AmpersandAmpersandToken
          || op === ts.SyntaxKind.QuestionQuestionToken) {
        return isNavigatorExpr(node.left, seen) || isNavigatorExpr(node.right, seen)
      }
    }
    if (ts.isConditionalExpression(node)) {
      return isNavigatorExpr(node.whenTrue, seen) || isNavigatorExpr(node.whenFalse, seen)
    }
    if (ts.isIdentifier(node)) {
      const sym = symbolAt(node)
      if (node.text === 'navigator' && !sym?.declarations?.length) return true
      return !!(sym && navigatorSyms.has(sym))
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const prop = ts.isPropertyAccessExpression(node)
        ? node.name.text : staticStringValue(node.argumentExpression)
      if (prop === 'navigator' && isGlobalExpr(node.expression, seen)) return true
      const base = unwrapExpr(node.expression)
      if (base && (ts.isArrayLiteralExpression(base) || ts.isObjectLiteralExpression(base))) {
        if (containerHas(base, isNavigatorExpr, navigatorContainerSyms, seen)) return true
      }
      const rootSym = rootIdentifierSymbol(base, symbolAt)
      if (rootSym && navigatorContainerSyms.has(rootSym)) return true
    }
    if (ts.isCallExpression(node)) {
      const callee = unwrapExpr(node.expression)
      if (callee && (ts.isArrowFunction(callee) || ts.isFunctionExpression(callee))) {
        return returnMatches(callee, isNavigatorExpr, seen)
      }
      if (callee && ts.isIdentifier(callee)) {
        const cSym = symbolAt(callee)
        if (cSym && !seen.has(cSym)) {
          seen.add(cSym)
          for (const decl of cSym.declarations ?? []) {
            const fn = ts.isFunctionDeclaration(decl) ? decl
              : (ts.isVariableDeclaration(decl) && decl.initializer ? unwrapExpr(decl.initializer) : null)
            if (fn && ts.isFunctionLike(fn) && returnMatches(fn, isNavigatorExpr, seen)) return true
          }
        }
      }
    }
    return false
  }

  let changed = true
  while (changed) {
    changed = false
    for (const root of rootNodes) {
      if (!root) continue
      visit(root, node => {
        if (ts.isVariableDeclaration(node) && node.initializer) {
          const init = unwrapExpr(node.initializer)
          const initRoot = rootIdentifierSymbol(init, symbolAt)
          if (ts.isIdentifier(node.name)) {
            const sym = symbolAt(node.name)
            if (sym) {
              if (isGlobalExpr(init) && !globalSyms.has(sym)) { globalSyms.add(sym); changed = true }
              if (isNavigatorExpr(init) && !navigatorSyms.has(sym)) { navigatorSyms.add(sym); changed = true }
              if ((containerHas(init, isGlobalExpr, globalContainerSyms, new Set())
                   || (initRoot && globalContainerSyms.has(initRoot)))
                  && !globalContainerSyms.has(sym)) {
                globalContainerSyms.add(sym); changed = true
              }
              if ((containerHas(init, isNavigatorExpr, navigatorContainerSyms, new Set())
                   || (initRoot && navigatorContainerSyms.has(initRoot)))
                  && !navigatorContainerSyms.has(sym)) {
                navigatorContainerSyms.add(sym); changed = true
              }
            }
          } else if (ts.isObjectBindingPattern(node.name)) {
            const initGlob = isGlobalExpr(init)
            for (const el of node.name.elements) {
              if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
              const sym = symbolAt(el.name)
              const propName = propKeyName(el.propertyName ?? el.name)
              if (!sym || !propName) continue
              if (initGlob && GLOBAL_CHAIN_PROPS.has(propName) && !globalSyms.has(sym)) {
                globalSyms.add(sym); changed = true
              } else if (initGlob && propName === 'navigator' && !navigatorSyms.has(sym)) {
                navigatorSyms.add(sym); changed = true
              } else if (init && ts.isObjectLiteralExpression(init)) {
                for (const p of init.properties) {
                  const val = ts.isPropertyAssignment(p) && propKeyName(p.name) === propName ? p.initializer
                    : (ts.isShorthandPropertyAssignment(p) && p.name.text === propName ? p.name : null)
                  if (!val) continue
                  if (isGlobalExpr(val) && !globalSyms.has(sym)) { globalSyms.add(sym); changed = true }
                  if (isNavigatorExpr(val) && !navigatorSyms.has(sym)) { navigatorSyms.add(sym); changed = true }
                }
              } else if (initRoot) {
                if (globalContainerSyms.has(initRoot) && !globalSyms.has(sym)) { globalSyms.add(sym); changed = true }
                if (navigatorContainerSyms.has(initRoot) && !navigatorSyms.has(sym)) { navigatorSyms.add(sym); changed = true }
              }
            }
          } else if (ts.isArrayBindingPattern(node.name) && init) {
            if (ts.isArrayLiteralExpression(init)) {
              node.name.elements.forEach((el, idx) => {
                if (ts.isBindingElement(el) && ts.isIdentifier(el.name) && idx < init.elements.length) {
                  const sym = symbolAt(el.name)
                  if (sym && isGlobalExpr(init.elements[idx]) && !globalSyms.has(sym)) {
                    globalSyms.add(sym); changed = true
                  }
                  if (sym && isNavigatorExpr(init.elements[idx]) && !navigatorSyms.has(sym)) {
                    navigatorSyms.add(sym); changed = true
                  }
                }
              })
            } else if (initRoot) {
              for (const el of node.name.elements) {
                if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
                const sym = symbolAt(el.name)
                if (sym && globalContainerSyms.has(initRoot) && !globalSyms.has(sym)) {
                  globalSyms.add(sym); changed = true
                }
                if (sym && navigatorContainerSyms.has(initRoot) && !navigatorSyms.has(sym)) {
                  navigatorSyms.add(sym); changed = true
                }
              }
            }
          }
        } else if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
          const rhsGlob = isGlobalExpr(node.right)
          const rhsNav = isNavigatorExpr(node.right)
          if (rhsGlob || rhsNav) {
            const targets = new Set()
            collectAssignmentTargets(node.left, checker, targets)
            for (const sym of targets) {
              if (rhsGlob && !globalSyms.has(sym)) { globalSyms.add(sym); changed = true }
              if (rhsNav && !navigatorSyms.has(sym)) { navigatorSyms.add(sym); changed = true }
            }
            const lhs = unwrapExpr(node.left)
            if (lhs && (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))) {
              const rootSym = rootIdentifierSymbol(lhs, symbolAt)
              if (rootSym && rhsGlob && !globalContainerSyms.has(rootSym)) { globalContainerSyms.add(rootSym); changed = true }
              if (rootSym && rhsNav && !navigatorContainerSyms.has(rootSym)) { navigatorContainerSyms.add(rootSym); changed = true }
            }
          }
        }
      })
    }
  }
  return { globalSyms, navigatorSyms, isGlobalExpr, isNavigatorExpr }
}

function collectHookAliases(rootNodes, symbolAt, checker) {
  const hookSyms = new Map()
  function directHook(expr) {
    expr = unwrapExpr(expr)
    if (!expr) return null
    if (ts.isIdentifier(expr)) {
      const sym = symbolAt(expr)
      if (sym && hookSyms.has(sym)) return hookSyms.get(sym)
      for (const h of TRACKED_HOOK_NAMES) {
        if (isReactExport(expr, symbolAt, h)) return h
      }
      if (TRACKED_HOOK_NAMES.has(expr.text)) return expr.text
      return null
    }
    if (ts.isPropertyAccessExpression(expr) || ts.isElementAccessExpression(expr)) {
      const prop = ts.isPropertyAccessExpression(expr)
        ? expr.name.text : staticStringValue(expr.argumentExpression)
      if (prop && TRACKED_HOOK_NAMES.has(prop)) return prop
    }
    return null
  }
  let changed = true
  while (changed) {
    changed = false
    for (const root of rootNodes) {
      if (!root) continue
      visit(root, node => {
        if (ts.isVariableDeclaration(node) && node.initializer) {
          const init = unwrapExpr(node.initializer)
          if (ts.isIdentifier(node.name)) {
            const h = directHook(init)
            const sym = symbolAt(node.name)
            if (h && sym && !hookSyms.has(sym)) { hookSyms.set(sym, h); changed = true }
          } else if (ts.isObjectBindingPattern(node.name)) {
            for (const el of node.name.elements) {
              if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
              const propName = propKeyName(el.propertyName ?? el.name)
              const sym = symbolAt(el.name)
              if (sym && propName && TRACKED_HOOK_NAMES.has(propName) && !hookSyms.has(sym)) {
                hookSyms.set(sym, propName); changed = true
              }
            }
          }
        } else if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
          const h = directHook(node.right)
          if (h) {
            const targets = new Set()
            collectAssignmentTargets(node.left, checker, targets)
            for (const sym of targets) {
              if (!hookSyms.has(sym)) { hookSyms.set(sym, h); changed = true }
            }
          }
        }
      })
    }
  }
  return { hookSyms, directHook }
}

function collectGlobalSinkDestructuring(decl, symbolAt, directSeeds, globalAliases = null) {
  if (!ts.isObjectBindingPattern(decl.name) || !decl.initializer) return
  const init = unwrapExpr(decl.initializer)
  const isGlob = isGlobalObject(init, symbolAt, globalAliases)
  const isNav = isNavigatorObject(init, symbolAt, globalAliases)
  if (!isGlob && !isNav) return
  for (const el of decl.name.elements) {
    if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
    const propName = propKeyName(el.propertyName ?? el.name)
    if ((isGlob && propName && GLOBAL_SINK_PROPS.has(propName))
        || (isNav && propName && NAVIGATOR_SINK_PROPS.has(propName))) {
      const sym = symbolAt(el.name)
      if (sym) directSeeds.add(sym)
    }
  }
}

function recordMutationsAndCalls(roots, defs, taintCallables, statePairs, symbolAt, checker) {
  const addDef = (sym, node) => {
    if (!sym || !node) return
    if (!defs.has(sym)) defs.set(sym, [])
    defs.get(sym).push(node)
  }
  const addCallable = (sym, fn) => {
    if (!sym || !fn) return
    if (!taintCallables.has(sym)) taintCallables.set(sym, [])
    const list = taintCallables.get(sym)
    if (!list.includes(fn)) list.push(fn)
    for (const p of fn.parameters) {
      const pSyms = []
      collectBindingSymbols(p.name, symbolAt, pSyms)
      for (const ps of pSyms) {
        if (!defs.has(ps)) defs.set(ps, [])
      }
    }
  }
  const setterToVal = new Map()
  for (const [valSym, setSym] of statePairs) {
    if (valSym !== setSym) setterToVal.set(setSym, valSym)
  }
  const mutatedParams = new Set()
  const paramOwnerSyms = new Set()
  for (const fns of taintCallables.values()) {
    for (const fn of fns) {
      for (const p of fn.parameters) {
        const pSyms = []
        collectBindingSymbols(p.name, symbolAt, pSyms)
        for (const ps of pSyms) {
          paramOwnerSyms.add(ps)
          if (!defs.has(ps)) defs.set(ps, [])
        }
      }
    }
  }
  const allCalls = []
  for (const root of roots) {
    if (!root) continue
    visit(root, node => {
      if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
        const targets = new Set()
        collectAssignmentTargets(node.left, checker, targets)
        const rhsFn = unwrapExpr(node.right)
        for (const sym of targets) {
          if (defs.has(sym)) addDef(sym, node.right)
          if (rhsFn && (ts.isArrowFunction(rhsFn) || ts.isFunctionExpression(rhsFn))) {
            addCallable(sym, rhsFn)
          }
        }
        const lhs = unwrapExpr(node.left)
        if (lhs && (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))
            && !isTimerScheduleCall(node.right, symbolAt)) {
          const rootSym = rootIdentifierSymbol(lhs, symbolAt)
          if (rootSym && defs.has(rootSym)) {
            addDef(rootSym, node.right)
            if (paramOwnerSyms.has(rootSym)) mutatedParams.add(rootSym)
          }
        }
      } else if (ts.isCallExpression(node) && node.arguments.length >= 1) {
        allCalls.push(node)
        const callee = unwrapExpr(node.expression)
        if (ts.isIdentifier(callee)) {
          const cSym = symbolAt(callee)
          if (cSym && setterToVal.has(cSym)) {
            const valSym = setterToVal.get(cSym)
            for (const arg of node.arguments) addDef(valSym, arg)
          }
        }
        if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
          const method = ts.isPropertyAccessExpression(callee)
            ? callee.name.text : staticStringValue(callee.argumentExpression)
          const baseExpr = unwrapExpr(callee.expression)
          if (ts.isIdentifier(baseExpr)
              && ((baseExpr.text === 'Object'
                   && (method === 'assign' || method === 'defineProperty'
                       || method === 'defineProperties' || method === 'setPrototypeOf'))
                  || (baseExpr.text === 'Reflect'
                      && (method === 'set' || method === 'defineProperty' || method === 'setPrototypeOf')))
              && node.arguments.length >= 2) {
            const rootSym = rootIdentifierSymbol(node.arguments[0], symbolAt)
            if (rootSym && defs.has(rootSym)) {
              for (const arg of node.arguments.slice(1)) addDef(rootSym, arg)
              if (paramOwnerSyms.has(rootSym)) mutatedParams.add(rootSym)
            }
          } else if (ts.isIdentifier(baseExpr) && baseExpr.text === 'Reflect' && method === 'apply'
              && node.arguments.length >= 2) {
            const thisRoot = rootIdentifierSymbol(node.arguments[1], symbolAt)
            if (thisRoot && defs.has(thisRoot)) {
              addDef(thisRoot, node.arguments[0])
              for (const arg of node.arguments.slice(2)) addDef(thisRoot, arg)
              if (paramOwnerSyms.has(thisRoot)) mutatedParams.add(thisRoot)
            }
          } else if ((method === 'call' || method === 'apply') && node.arguments.length >= 1) {
            const thisRoot = rootIdentifierSymbol(node.arguments[0], symbolAt)
            if (thisRoot && defs.has(thisRoot)) {
              addDef(thisRoot, callee.expression)
              for (const arg of node.arguments.slice(1)) addDef(thisRoot, arg)
              if (paramOwnerSyms.has(thisRoot)) mutatedParams.add(thisRoot)
            }
          } else {
            const rootSym = rootIdentifierSymbol(callee.expression, symbolAt)
            if (rootSym && defs.has(rootSym)) {
              for (const arg of node.arguments) addDef(rootSym, arg)
              if (paramOwnerSyms.has(rootSym)) mutatedParams.add(rootSym)
            }
          }
        }
      }
    })
  }
  function resolveTaintCallables(sym, seen = new Set()) {
    if (!sym || seen.has(sym)) return []
    seen.add(sym)
    const out = []
    if (taintCallables.has(sym)) out.push(...taintCallables.get(sym))
    if (defs.has(sym)) {
      for (const n of defs.get(sym)) {
        const u = unwrapExpr(n)
        if (!u) continue
        if (ts.isArrowFunction(u) || ts.isFunctionExpression(u)) {
          if (!out.includes(u)) out.push(u)
        } else if (ts.isIdentifier(u)) {
          for (const fn of resolveTaintCallables(symbolAt(u), seen)) {
            if (!out.includes(fn)) out.push(fn)
          }
        } else if (ts.isArrayLiteralExpression(u)) {
          for (const el of u.elements) {
            const eu = unwrapExpr(ts.isSpreadElement(el) ? el.expression : el)
            if (eu && (ts.isArrowFunction(eu) || ts.isFunctionExpression(eu))) {
              if (!out.includes(eu)) out.push(eu)
            } else if (eu && ts.isIdentifier(eu)) {
              for (const fn of resolveTaintCallables(symbolAt(eu), seen)) {
                if (!out.includes(fn)) out.push(fn)
              }
            }
          }
        } else if (ts.isObjectLiteralExpression(u)) {
          for (const p of u.properties) {
            if (ts.isMethodDeclaration(p)) {
              if (!out.includes(p)) out.push(p)
            } else if (ts.isPropertyAssignment(p)) {
              const pu = unwrapExpr(p.initializer)
              if (pu && (ts.isArrowFunction(pu) || ts.isFunctionExpression(pu))) {
                if (!out.includes(pu)) out.push(pu)
              } else if (pu && ts.isIdentifier(pu)) {
                for (const fn of resolveTaintCallables(symbolAt(pu), seen)) {
                  if (!out.includes(fn)) out.push(fn)
                }
              }
            } else if (ts.isShorthandPropertyAssignment(p)) {
              const ps = checker.getShorthandAssignmentValueSymbol(p)
              for (const fn of resolveTaintCallables(ps, seen)) {
                if (!out.includes(fn)) out.push(fn)
              }
            }
          }
        }
      }
    }
    return out
  }
  function bindArgsToFns(fns, args, isApply) {
    for (const fn of fns) {
      const hasSpread = isApply || args.some(a => ts.isSpreadElement(a))
      for (let i = 0; i < fn.parameters.length; i++) {
        const param = fn.parameters[i]
        const pSyms = []
        collectBindingSymbols(param.name, symbolAt, pSyms)
        if (!pSyms.length) continue
        const mappedArgs = hasSpread || param.dotDotDotToken
          ? (param.dotDotDotToken && !hasSpread ? args.slice(i) : args)
          : (i < args.length ? [args[i]] : [])
        for (const ps of pSyms) {
          for (const arg of mappedArgs) addDef(ps, arg)
          if (mutatedParams.has(ps)) {
            for (const arg of mappedArgs) {
              const argRoot = rootIdentifierSymbol(arg, symbolAt)
              if (argRoot && defs.has(argRoot)) addDef(argRoot, param.name)
            }
          }
        }
      }
    }
  }
  for (const call of allCalls) {
    const callee = unwrapExpr(call.expression)
    let targetSym = null
    let args = call.arguments
    let isApply = false
    if (ts.isIdentifier(callee)) {
      targetSym = symbolAt(callee)
    } else if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
      const prop = ts.isPropertyAccessExpression(callee)
        ? callee.name.text : staticStringValue(callee.argumentExpression)
      const baseExpr = unwrapExpr(callee.expression)
      if (ts.isIdentifier(baseExpr) && baseExpr.text === 'Reflect' && prop === 'apply'
          && call.arguments.length >= 1) {
        const fnArg = unwrapExpr(call.arguments[0])
        if (fnArg && ts.isIdentifier(fnArg)) {
          targetSym = symbolAt(fnArg)
          args = call.arguments.slice(2)
          isApply = true
        }
      } else if ((prop === 'call' || prop === 'bind') && ts.isIdentifier(baseExpr)) {
        targetSym = symbolAt(baseExpr)
        args = call.arguments.slice(1)
      } else if (prop === 'apply' && ts.isIdentifier(baseExpr)) {
        targetSym = symbolAt(baseExpr)
        args = call.arguments.slice(1)
        isApply = true
      } else {
        // Container-indexed call like `runners[0](commit)` or `box.fn(commit)`
        const containerRoot = rootIdentifierSymbol(baseExpr, symbolAt)
        if (containerRoot && defs.has(containerRoot)) {
          const cfns = resolveTaintCallables(containerRoot)
          if (cfns.length) bindArgsToFns(cfns, call.arguments, true)
        }
      }
    }
    if (targetSym) {
      const fns = resolveTaintCallables(targetSym)
      if (fns.length) bindArgsToFns(fns, args, isApply)
    }
    // Higher-order callback dispatch (`[commit].forEach(store)`, `Promise.resolve(commit).then(store)`, etc.):
    // propagate the receiver and sibling arguments into any local/module callable passed as an argument.
    const receiverExpr = (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))
      ? callee.expression : null
    for (let i = 0; i < call.arguments.length; i++) {
      const argU = unwrapExpr(call.arguments[i])
      if (!argU) continue
      let cbFns = []
      if (ts.isIdentifier(argU)) {
        cbFns = resolveTaintCallables(symbolAt(argU))
      } else if (ts.isArrowFunction(argU) || ts.isFunctionExpression(argU)) {
        cbFns = [argU]
      }
      if (!cbFns.length) continue
      const sources = []
      if (receiverExpr) sources.push(receiverExpr)
      for (let j = 0; j < call.arguments.length; j++) {
        if (j !== i) sources.push(call.arguments[j])
      }
      if (sources.length) bindArgsToFns(cbFns, sources, true)
    }
  }
}

function localDefsAndCallables(component, symbolAt, checker, baseModuleDefs = null, baseModuleCallables = null,
                               globalAliases = null, hookAliases = null, factories = null, jsxComponentSyms = null) {
  const defs = new Map()
  const callableBodies = new Map()
  const taintCallables = new Map()
  const statePairs = []
  const effectCalls = []
  const renderCalls = []
  const directSeeds = new Set()
  if (baseModuleDefs) {
    for (const [sym, nodes] of baseModuleDefs) defs.set(sym, nodes.slice())
  }
  if (baseModuleCallables) {
    for (const [sym, fns] of baseModuleCallables) taintCallables.set(sym, fns.slice())
  }
  const addDef = (sym, node) => {
    if (!sym || !node) return
    if (!defs.has(sym)) defs.set(sym, [])
    defs.get(sym).push(node)
  }
  const addTaintCallable = (sym, fn) => {
    if (!sym || !fn) return
    if (!taintCallables.has(sym)) taintCallables.set(sym, [])
    const list = taintCallables.get(sym)
    if (!list.includes(fn)) list.push(fn)
    for (const p of fn.parameters) {
      const pSyms = []
      collectBindingSymbols(p.name, symbolAt, pSyms)
      for (const ps of pSyms) {
        if (!defs.has(ps)) defs.set(ps, [])
      }
    }
  }
  function unwrapCallback(expr) {
    expr = unwrapExpr(expr)
    if (!expr) return null
    if (ts.isArrowFunction(expr) || ts.isFunctionExpression(expr)) return expr
    if (ts.isCallExpression(expr) && isReactExport(expr.expression, symbolAt, 'useCallback')
        && !expr.questionDotToken && expr.arguments.length >= 1) {
      return unwrapCallback(expr.arguments[0])
    }
    return null
  }
  function isHookNamed(expr, hookNames) {
    expr = unwrapExpr(expr)
    if (!expr || !ts.isCallExpression(expr) || expr.questionDotToken) return false
    const callee = unwrapExpr(expr.expression)
    if (ts.isIdentifier(callee) && hookNames.includes(callee.text)) return true
    if (ts.isPropertyAccessExpression(callee) && hookNames.includes(callee.name.text)) return true
    if (hookNames.some(h => isReactExport(callee, symbolAt, h))) return true
    if (hookAliases) {
      const aliased = hookAliases.directHook(callee)
      if (aliased && hookNames.includes(aliased)) return true
    }
    return false
  }
  function isDirectJsxHelperCall(node) {
    if (!ts.isCallExpression(node) || !jsxComponentSyms || !jsxComponentSyms.size) return false
    const callee = unwrapExpr(node.expression)
    let targetExpr = callee
    if (callee && (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
      const prop = ts.isPropertyAccessExpression(callee)
        ? callee.name.text : staticStringValue(callee.argumentExpression)
      if (prop === 'call' || prop === 'apply') targetExpr = unwrapExpr(callee.expression)
    }
    const targetSym = targetExpr && ts.isIdentifier(targetExpr) ? symbolAt(targetExpr) : null
    const targetRoot = targetExpr ? rootIdentifierSymbol(targetExpr, symbolAt) : null
    return !!(targetSym && jsxComponentSyms.has(targetSym))
      || !!(targetRoot && jsxComponentSyms.has(targetRoot))
  }
  // Collect component-scope bindings (do not descend into nested functions
  // for declarations, so inner response locals like `const r = await fetch()`
  // stay scoped to their enclosing function).
  function collectDecls(node, renderGuards) {
    if (!node) return
    if (ts.isFunctionDeclaration(node) && node.name && node.body) {
      const sym = symbolAt(node.name)
      addDef(sym, node.body)
      if (sym && !callableBodies.has(sym)) callableBodies.set(sym, node)
      addTaintCallable(sym, node)
      return
    }
    if (ts.isClassDeclaration(node)) {
      if (node.name) {
        const sym = symbolAt(node.name)
        addDef(sym, node)
      }
      return
    }
    if (ts.isGetAccessorDeclaration(node)) {
      renderCalls.push([node, renderGuards.slice()])
      return
    }
    if (node !== component && ts.isFunctionLike(node)) return
    if (ts.isBlock(node)) {
      const blockGuards = renderGuards.slice()
      for (const stmt of node.statements) {
        collectDecls(stmt, blockGuards)
        if (ts.isIfStatement(stmt) && !stmt.elseStatement && alwaysExits(stmt.thenStatement)) {
          blockGuards.push([stmt.expression, true])
        }
      }
      return
    }
    if (ts.isIfStatement(node)) {
      collectDecls(node.expression, renderGuards)
      collectDecls(node.thenStatement, [...renderGuards, [node.expression, false]])
      if (node.elseStatement) collectDecls(node.elseStatement, [...renderGuards, [node.expression, true]])
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectDecls(node.condition, renderGuards)
      collectDecls(node.whenTrue, [...renderGuards, [node.condition, false]])
      collectDecls(node.whenFalse, [...renderGuards, [node.condition, true]])
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        collectDecls(node.left, renderGuards)
        collectDecls(node.right, [...renderGuards, [node.left, false]])
        return
      }
      if (op === ts.SyntaxKind.BarBarToken) {
        collectDecls(node.left, renderGuards)
        collectDecls(node.right, [...renderGuards, [node.left, true]])
        return
      }
    }
    if (ts.isVariableDeclaration(node)) {
      const syms = []
      collectBindingSymbols(node.name, symbolAt, syms)
      for (const sym of syms) {
        if (!defs.has(sym)) defs.set(sym, [])
        if (node.initializer) addDef(sym, node.initializer)
      }
      collectGlobalSinkDestructuring(node, symbolAt, directSeeds, globalAliases)
      if (node.initializer && isHookNamed(node.initializer, ['useState', 'useReducer', 'useDraft'])) {
        if (ts.isArrayBindingPattern(node.name) && node.name.elements.length >= 2) {
          const [valEl, setEl] = node.name.elements
          if (valEl && ts.isBindingElement(valEl) && ts.isIdentifier(valEl.name)
              && setEl && ts.isBindingElement(setEl) && ts.isIdentifier(setEl.name)) {
            const valSym = symbolAt(valEl.name)
            const setSym = symbolAt(setEl.name)
            if (valSym && setSym) statePairs.push([valSym, setSym])
          }
        } else if (ts.isIdentifier(node.name)) {
          const sym = symbolAt(node.name)
          if (sym) statePairs.push([sym, sym])
        }
      } else if (node.initializer && isHookNamed(node.initializer, ['useRef']) && ts.isIdentifier(node.name)) {
        const sym = symbolAt(node.name)
        if (sym) statePairs.push([sym, sym])
      }
      if (ts.isIdentifier(node.name) && node.initializer) {
        const sym = symbolAt(node.name)
        const isConst = !!(node.parent && ts.isVariableDeclarationList(node.parent)
          && (node.parent.flags & ts.NodeFlags.Const))
        const fn = unwrapCallback(node.initializer)
        if (sym && fn) {
          if (isConst && !callableBodies.has(sym)) callableBodies.set(sym, fn)
          addTaintCallable(sym, fn)
        }
      }
      if (node.initializer) collectDecls(node.initializer, renderGuards)
      return
    }
    if (ts.isCallExpression(node)) {
      if (isHookNamed(node, ['useEffect', 'useLayoutEffect', 'useInsertionEffect', 'useMemo'])
          && node.arguments.length >= 1) {
        effectCalls.push(node)
        for (const arg of node.arguments.slice(1)) collectDecls(arg, renderGuards)
        return
      }
      if (isHookNamed(node, ['useCallback'])) {
        // Memoized callback body does not execute during render, but deps array does.
        for (const arg of node.arguments.slice(1)) collectDecls(arg, renderGuards)
        return
      }
      if (!(factories && factories.callKind(node)) && !isDirectJsxHelperCall(node)) {
        renderCalls.push([node, renderGuards.slice()])
      }
    } else if (ts.isNewExpression(node) || ts.isTaggedTemplateExpression(node)) {
      renderCalls.push([node, renderGuards.slice()])
    }
    ts.forEachChild(node, child => collectDecls(child, renderGuards))
  }
  collectDecls(component.body, [])
  recordMutationsAndCalls([component.body], defs, taintCallables, statePairs, symbolAt, checker)
  return { defs, callableBodies, statePairs, effectCalls, renderCalls, directSeeds }
}

function booleanFalseLatches(component, names, symbolAt, assigned) {
  const latches = new Map()
  if (!ts.isBlock(component.body)) return latches
  for (const stmt of component.body.statements) {
    if (!ts.isVariableStatement(stmt) || !(stmt.declarationList.flags & ts.NodeFlags.Const)) continue
    for (const decl of stmt.declarationList.declarations) {
      if (!ts.isArrayBindingPattern(decl.name) || decl.name.elements.length !== 2 || !decl.initializer) continue
      const [stateEl, setterEl] = decl.name.elements
      if (!stateEl || !ts.isBindingElement(stateEl) || !ts.isIdentifier(stateEl.name)) continue
      if (!setterEl || !ts.isBindingElement(setterEl) || !ts.isIdentifier(setterEl.name)) continue
      if (names.get(stateEl.name.text) !== 1 || names.get(setterEl.name.text) !== 1) continue
      const init = unwrapExpr(decl.initializer)
      if (!init || !ts.isCallExpression(init) || init.questionDotToken
          || !isReactExport(init.expression, symbolAt, 'useState')
          || init.arguments.length !== 1 || ts.isSpreadElement(init.arguments[0])
          || unwrapExpr(init.arguments[0])?.kind !== ts.SyntaxKind.FalseKeyword) {
        continue
      }
      const stateSym = symbolAt(stateEl.name)
      const setterSym = symbolAt(setterEl.name)
      if (stateSym && setterSym && !assigned.has(stateSym) && !assigned.has(setterSym)) {
        latches.set(stateSym, setterSym)
      }
    }
  }
  return latches
}

function isValueIdentifierReference(node) {
  const parent = node.parent
  if (!parent) return true
  if (ts.isPropertyAccessExpression(parent) && parent.name === node) return false
  if (ts.isPropertyAssignment(parent) && parent.name === node) return false
  if (ts.isShorthandPropertyAssignment(parent) && parent.name === node) return false
  if (ts.isJsxAttribute(parent) && parent.name === node) return false
  if ((ts.isJsxOpeningElement(parent) || ts.isJsxSelfClosingElement(parent)
       || ts.isJsxClosingElement(parent)) && parent.tagName === node) return false
  if (ts.isTypeReferenceNode(parent) || ts.isTypeQueryNode(parent)) return false
  if ((ts.isVariableDeclaration(parent) || ts.isFunctionDeclaration(parent)
       || ts.isBindingElement(parent) || ts.isParameter(parent)
       || ts.isClassDeclaration(parent) || ts.isMethodDeclaration(parent)
       || ts.isImportSpecifier(parent) || ts.isImportClause(parent)
       || ts.isNamespaceImport(parent)) && parent.name === node) {
    return false
  }
  return true
}

function containsReasonKey(node) {
  let found = false
  function walk(n) {
    if (found || !n) return
    if (staticStringValue(n) === 'reason') {
      found = true
      return
    }
    ts.forEachChild(n, walk)
  }
  walk(node)
  return found
}

function isReasonObjectLiteral(node) {
  if (ts.isObjectLiteralExpression(node)) {
    for (const prop of node.properties) {
      if (ts.isShorthandPropertyAssignment(prop) && prop.name.text === 'reason') return true
      if (ts.isPropertyAssignment(prop) && propKeyName(prop.name) === 'reason') return true
    }
    return false
  }
  if (ts.isCallExpression(node) && node.arguments.length >= 1) {
    const callee = unwrapExpr(node.expression)
    if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))
        && ts.isIdentifier(callee.expression) && callee.expression.text === 'Object') {
      const method = ts.isPropertyAccessExpression(callee)
        ? callee.name.text : staticStringValue(callee.argumentExpression)
      if (method === 'fromEntries' && containsReasonKey(node.arguments[0])) return true
    }
  }
  return false
}

function isGlobalObject(node, symbolAt, globalAliases = null) {
  if (globalAliases) return globalAliases.isGlobalExpr(node)
  node = unwrapExpr(node)
  return node && ts.isIdentifier(node)
    && (node.text === 'window' || node.text === 'globalThis' || node.text === 'self')
    && !symbolAt(node)?.declarations?.length
}

function isNavigatorObject(node, symbolAt, globalAliases = null) {
  if (globalAliases) return globalAliases.isNavigatorExpr(node)
  node = unwrapExpr(node)
  if (!node) return false
  if (ts.isIdentifier(node) && node.text === 'navigator' && !symbolAt(node)?.declarations?.length) return true
  if (ts.isPropertyAccessExpression(node) && node.name.text === 'navigator'
      && isGlobalObject(node.expression, symbolAt, globalAliases)) return true
  if (ts.isElementAccessExpression(node) && staticStringValue(node.argumentExpression) === 'navigator'
      && isGlobalObject(node.expression, symbolAt, globalAliases)) return true
  return false
}

function isNetworkFnRef(node, symbolAt, globalAliases = null) {
  node = unwrapExpr(node)
  if (!node) return false
  if (ts.isIdentifier(node) && node.text === 'fetch' && !symbolAt(node)?.declarations?.length) return true
  if (ts.isPropertyAccessExpression(node)) {
    if (node.name.text === 'fetch' && isGlobalObject(node.expression, symbolAt, globalAliases)) return true
    if (node.name.text === 'sendBeacon' && isNavigatorObject(node.expression, symbolAt, globalAliases)) return true
    if ((node.name.text === 'call' || node.name.text === 'apply' || node.name.text === 'bind')
        && isNetworkFnRef(node.expression, symbolAt, globalAliases)) return true
  }
  if (ts.isElementAccessExpression(node)) {
    const key = staticStringValue(node.argumentExpression)
    if ((key === 'fetch' || key === null) && isGlobalObject(node.expression, symbolAt, globalAliases)) return true
    if ((key === 'sendBeacon' || key === null) && isNavigatorObject(node.expression, symbolAt, globalAliases)) return true
    if ((key === 'call' || key === 'apply' || key === 'bind')
        && isNetworkFnRef(node.expression, symbolAt, globalAliases)) return true
  }
  return false
}

function isNetworkValueRef(node, symbolAt, globalAliases = null) {
  if (!node) return false
  if (ts.isIdentifier(node)) {
    return isValueIdentifierReference(node)
      && (node.text === 'fetch' || node.text === 'XMLHttpRequest')
      && !symbolAt(node)?.declarations?.length
  }
  if (ts.isPropertyAccessExpression(node)) {
    if ((node.name.text === 'fetch' || node.name.text === 'XMLHttpRequest')
        && isGlobalObject(node.expression, symbolAt, globalAliases)) return true
    if (node.name.text === 'sendBeacon' && isNavigatorObject(node.expression, symbolAt, globalAliases)) return true
  }
  if (ts.isElementAccessExpression(node)) {
    const key = staticStringValue(node.argumentExpression)
    if ((key === 'fetch' || key === 'XMLHttpRequest' || key === null)
        && isGlobalObject(node.expression, symbolAt, globalAliases)) return true
    if ((key === 'sendBeacon' || key === null)
        && isNavigatorObject(node.expression, symbolAt, globalAliases)) return true
  }
  return false
}

function isKnownFunctionArg(expr, symbolAt) {
  expr = unwrapExpr(expr)
  if (!expr) return false
  if (ts.isArrowFunction(expr) || ts.isFunctionExpression(expr)) return true
  if (ts.isCallExpression(expr) && isReactExport(expr.expression, symbolAt, 'useCallback')) return true
  if (ts.isIdentifier(expr)) {
    const decls = symbolAt(expr)?.declarations
    if (!decls || !decls.length) return false
    return decls.some(d => {
      if (ts.isFunctionDeclaration(d) || (ts.isParameter(d) && d.type && ts.isFunctionTypeNode(d.type))) return true
      if (ts.isVariableDeclaration(d) && d.initializer) {
        const u = unwrapExpr(d.initializer)
        return !!(u && (ts.isArrowFunction(u) || ts.isFunctionExpression(u)
          || (ts.isCallExpression(u) && isReactExport(u.expression, symbolAt, 'useCallback'))))
      }
      return false
    })
  }
  return false
}

function isStringTimerCall(node, symbolAt, globalAliases = null) {
  if (!ts.isCallExpression(node) || !node.arguments.length) return false
  const callee = unwrapExpr(node.expression)
  let isTimer = false
  if (ts.isIdentifier(callee) && (callee.text === 'setTimeout' || callee.text === 'setInterval')
      && !symbolAt(callee)?.declarations?.length) {
    isTimer = true
  } else if (ts.isPropertyAccessExpression(callee)
      && (callee.name.text === 'setTimeout' || callee.name.text === 'setInterval')
      && isGlobalObject(callee.expression, symbolAt, globalAliases)) {
    isTimer = true
  } else if (ts.isElementAccessExpression(callee)) {
    const k = staticStringValue(callee.argumentExpression)
    if ((k === 'setTimeout' || k === 'setInterval')
        && isGlobalObject(callee.expression, symbolAt, globalAliases)) {
      isTimer = true
    }
  }
  if (!isTimer) return false
  return !isKnownFunctionArg(node.arguments[0], symbolAt)
}

function isDynamicCodeExecRef(node, symbolAt, globalAliases = null) {
  if (!node) return false
  if (ts.isCallExpression(node) && node.expression.kind === ts.SyntaxKind.ImportKeyword) return true
  if (isStringTimerCall(node, symbolAt, globalAliases)) return true
  if (ts.isIdentifier(node)) {
    return isValueIdentifierReference(node)
      && (node.text === 'eval' || node.text === 'Function')
      && !symbolAt(node)?.declarations?.length
  }
  if (ts.isPropertyAccessExpression(node)) {
    if (node.name.text === 'constructor') return true
    return (node.name.text === 'eval' || node.name.text === 'Function')
      && isGlobalObject(node.expression, symbolAt, globalAliases)
  }
  if (ts.isElementAccessExpression(node)) {
    const key = staticStringValue(node.argumentExpression)
    if (key === 'constructor') return true
    return (key === 'eval' || key === 'Function' || key === null)
      && isGlobalObject(node.expression, symbolAt, globalAliases)
  }
  return false
}

function hasDynamicCodeExec(component, symbolAt, globalAliases = null) {
  let found = false
  const scan = node => {
    if (found || !node) return
    if (isDynamicCodeExecRef(node, symbolAt, globalAliases)) {
      found = true
      return
    }
    if (ts.isVariableDeclaration(node) && ts.isObjectBindingPattern(node.name) && node.initializer
        && isGlobalObject(node.initializer, symbolAt, globalAliases)) {
      for (const el of node.name.elements) {
        if (!ts.isBindingElement(el)) continue
        const p = propKeyName(el.propertyName ?? el.name)
        if (p === 'eval' || p === 'Function') {
          found = true
          return
        }
      }
    }
  }
  for (const parameter of component.parameters) visit(parameter, scan)
  visit(component.body, scan)
  return found
}

function isDirectNetworkCall(node, symbolAt, globalAliases = null) {
  if (ts.isCallExpression(node)) {
    if (isNetworkFnRef(node.expression, symbolAt, globalAliases)) return true
  }
  if (ts.isNewExpression(node)) {
    const callee = unwrapExpr(node.expression)
    if (ts.isIdentifier(callee) && callee.text === 'XMLHttpRequest'
        && !symbolAt(callee)?.declarations?.length) return true
    if (ts.isPropertyAccessExpression(callee) && callee.name.text === 'XMLHttpRequest'
        && isGlobalObject(callee.expression, symbolAt, globalAliases)) return true
    if (ts.isElementAccessExpression(callee)
        && (staticStringValue(callee.argumentExpression) === 'XMLHttpRequest'
            || staticStringValue(callee.argumentExpression) === null)
        && isGlobalObject(callee.expression, symbolAt, globalAliases)) return true
  }
  return false
}

function hasDirectCommitSink(node, symbolAt, moduleHelpers = null, checker = null, directSinkSyms = null,
                             globalAliases = null) {
  let found = false
  function walk(n) {
    if (found || !n) return
    if (isReasonObjectLiteral(n) || isDirectNetworkCall(n, symbolAt, globalAliases)
        || isNetworkValueRef(n, symbolAt, globalAliases)
        || isDynamicCodeExecRef(n, symbolAt, globalAliases)) {
      found = true
      return
    }
    if (directSinkSyms && directSinkSyms.size
        && (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n))) {
      const rootSym = rootIdentifierSymbol(n.tagName, symbolAt)
      if (rootSym && directSinkSyms.has(rootSym)) {
        found = true
        return
      }
    }
    if ((moduleHelpers && moduleHelpers.size) || (directSinkSyms && directSinkSyms.size)) {
      if (ts.isShorthandPropertyAssignment(n) && checker) {
        const sym = checker.getShorthandAssignmentValueSymbol(n)
        if (sym && ((moduleHelpers && moduleHelpers.has(sym)) || (directSinkSyms && directSinkSyms.has(sym)))) {
          found = true
          return
        }
      } else if (ts.isIdentifier(n) && isValueIdentifierReference(n)) {
        const sym = symbolAt(n)
        if (sym && ((moduleHelpers && moduleHelpers.has(sym)) || (directSinkSyms && directSinkSyms.has(sym)))) {
          found = true
          return
        }
      }
    }
    ts.forEachChild(n, walk)
  }
  walk(node)
  return found
}

function referencesAnySymbol(node, symbols, checker, symbolAt) {
  if (!symbols.size) return false
  let found = false
  function walk(n) {
    if (found || !n) return
    if (ts.isShorthandPropertyAssignment(n)) {
      const sym = checker.getShorthandAssignmentValueSymbol(n)
      if (sym && symbols.has(sym)) {
        found = true
        return
      }
    } else if (ts.isIdentifier(n) && isValueIdentifierReference(n)) {
      const sym = symbolAt(n)
      if (sym && symbols.has(sym)) {
        found = true
        return
      }
    }
    ts.forEachChild(n, walk)
  }
  walk(node)
  return found
}

function effectReadsSymbol(effFn, deps, valSym, defs, checker, symbolAt) {
  const valSet = new Set([valSym])
  if (deps && referencesAnySymbol(deps, valSet, checker, symbolAt)) return true
  const visited = new Set()
  const queue = [effFn]
  while (queue.length) {
    const cur = queue.pop()
    if (!cur) continue
    if (referencesAnySymbol(cur, valSet, checker, symbolAt)) return true
    visit(cur, n => {
      let sym = null
      if (ts.isShorthandPropertyAssignment(n)) {
        sym = checker.getShorthandAssignmentValueSymbol(n)
      } else if (ts.isIdentifier(n) && isValueIdentifierReference(n)) {
        sym = symbolAt(n)
      }
      if (sym && defs.has(sym) && !visited.has(sym)) {
        visited.add(sym)
        for (const defNode of defs.get(sym)) queue.push(defNode)
      }
    })
  }
  return false
}

function computeReachingSymbols(defs, seedSymbols, includeDirectSinks, checker, symbolAt,
                                moduleHelpers = null, statePairs = [], effectCalls = [],
                                renderCalls = [], directSinkSyms = null, globalAliases = null) {
  const reaching = new Set(seedSymbols)
  let changed = true
  while (changed) {
    changed = false
    for (const [sym, nodes] of defs) {
      if (reaching.has(sym)) continue
      for (const n of nodes) {
        if ((includeDirectSinks && hasDirectCommitSink(n, symbolAt, moduleHelpers, checker, directSinkSyms, globalAliases))
            || referencesAnySymbol(n, reaching, checker, symbolAt)) {
          reaching.add(sym)
          changed = true
          break
        }
      }
    }
    for (const eff of effectCalls) {
      const effFn = eff.arguments[0]
      if (!effFn) continue
      const effCommits = (includeDirectSinks && hasDirectCommitSink(effFn, symbolAt, moduleHelpers, checker, directSinkSyms, globalAliases))
        || referencesAnySymbol(effFn, reaching, checker, symbolAt)
      if (!effCommits) continue
      const deps = eff.arguments[1]
      for (const [valSym, setSym] of statePairs) {
        if (reaching.has(setSym)) continue
        if (effectReadsSymbol(effFn, deps, valSym, defs, checker, symbolAt)) {
          reaching.add(setSym)
          changed = true
        }
      }
    }
    for (const [callNode, guardPairs] of renderCalls) {
      if (!guardPairs.length) continue
      const callCommits = (includeDirectSinks && hasDirectCommitSink(callNode, symbolAt, moduleHelpers, checker, directSinkSyms, globalAliases))
        || referencesAnySymbol(callNode, reaching, checker, symbolAt)
      if (!callCommits) continue
      for (const [valSym, setSym] of statePairs) {
        if (reaching.has(setSym)) continue
        const valSet = new Set([valSym])
        if (guardPairs.some(([g]) => referencesAnySymbol(g, valSet, checker, symbolAt))) {
          reaching.add(setSym)
          changed = true
        }
      }
    }
  }
  return reaching
}

function conjoin(trees) {
  if (!trees.length) return ['atom', 'true', null]
  return trees.reduce((a, b) => ['&&', a, b])
}

function disjoin(trees) {
  if (!trees.length) return ['atom', 'true', null]
  return trees.reduce((a, b) => ['||', a, b])
}

function evalGuards(guards, evalCond) {
  return guards.map(([expr, neg]) => neg ? ['!', evalCond(expr)] : evalCond(expr))
}

function directArmTree(control, evalCond, resolvePositiveLatch = null, creditDisabled = true) {
  let enabled = ['atom', 'true', null]
  if (creditDisabled && control.isNative && DISABLEABLE_TAGS.has(control.tagText)) {
    const expr = control.attributes.get('disabled')
    if (expr) enabled = ['!', evalCond(expr)]
  }
  const guards = control.renderGuards.map(([expr, neg]) => {
    if (!neg && resolvePositiveLatch) {
      const latched = resolvePositiveLatch(expr)
      if (latched) return latched
    }
    return neg ? ['!', evalCond(expr)] : evalCond(expr)
  })
  if (!guards.length) return enabled
  return conjoin([...guards, enabled])
}

function isEventHandlerAttr(name) {
  return /^on[A-Z]/.test(name)
}

function isDeferredHandlerExpr(expr, symbolAt, exprCommits = null) {
  const u = unwrapExpr(expr)
  if (!u) return false
  if (ts.isArrowFunction(u) || ts.isFunctionExpression(u) || ts.isMethodDeclaration(u)
      || ts.isIdentifier(u) || ts.isShorthandPropertyAssignment(u)) {
    return true
  }
  if (ts.isCallExpression(u) && !u.questionDotToken
      && isReactExport(u.expression, symbolAt, 'useCallback') && u.arguments.length >= 1) {
    const first = unwrapExpr(u.arguments[0])
    if (!first || !(ts.isArrowFunction(first) || ts.isFunctionExpression(first) || ts.isIdentifier(first))) {
      return false
    }
    if (exprCommits && u.arguments.slice(1).some(arg => exprCommits(arg))) return false
    return true
  }
  return false
}

function exprInEventAttrOfControl(node, controls, symbolAt) {
  for (const control of controls) {
    for (const [attrName, expr] of control.allAttrExprs) {
      if (!isEventHandlerAttr(attrName) || !isDeferredHandlerExpr(expr, symbolAt)) continue
      const u = unwrapExpr(expr)
      if (u && ts.isCallExpression(u) && isReactExport(u.expression, symbolAt, 'useCallback')
          && u.arguments.length >= 1) {
        const first = unwrapExpr(u.arguments[0])
        if (first && node.pos >= first.pos && node.end <= first.end) return control
      } else if (node.pos >= expr.pos && node.end <= expr.end) {
        return control
      }
    }
  }
  return null
}

function guardsToNodeInFunction(root, target, evalCond) {
  let result = null
  function walk(node, guards) {
    if (result !== null || !node) return
    if (node === target) {
      result = evalGuards(guards, evalCond)
      return
    }
    if (target.pos < node.pos || target.end > node.end) return
    if (node !== root && ts.isFunctionLike(node)) {
      for (const param of node.parameters) walk(param, [])
      walk(node.body, [])
      return
    }
    if (ts.isBlock(node)) {
      const blockGuards = guards.slice()
      for (const stmt of node.statements) {
        walk(stmt, blockGuards)
        if (result !== null) return
        if (ts.isIfStatement(stmt) && !stmt.elseStatement && alwaysExits(stmt.thenStatement)) {
          blockGuards.push([stmt.expression, true])
        }
      }
      return
    }
    if (ts.isIfStatement(node)) {
      walk(node.expression, guards)
      walk(node.thenStatement, [...guards, [node.expression, false]])
      if (node.elseStatement) walk(node.elseStatement, [...guards, [node.expression, true]])
      return
    }
    if (ts.isConditionalExpression(node)) {
      walk(node.condition, guards)
      walk(node.whenTrue, [...guards, [node.condition, false]])
      walk(node.whenFalse, [...guards, [node.condition, true]])
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        walk(node.left, guards)
        walk(node.right, [...guards, [node.left, false]])
        return
      }
      if (op === ts.SyntaxKind.BarBarToken) {
        walk(node.left, guards)
        walk(node.right, [...guards, [node.left, true]])
        return
      }
    }
    ts.forEachChild(node, child => walk(child, guards))
  }
  walk(root, [])
  return result ?? []
}

function isPureFunctionAliasInit(init, refNode, symbolAt) {
  const u = unwrapExpr(init)
  if (!u) return false
  if (ts.isArrowFunction(u) || ts.isFunctionExpression(u) || ts.isIdentifier(u)) {
    return refNode.pos >= u.pos && refNode.end <= u.end
  }
  if (ts.isCallExpression(u) && !u.questionDotToken
      && isReactExport(u.expression, symbolAt, 'useCallback') && u.arguments.length >= 1) {
    const first = unwrapExpr(u.arguments[0])
    return !!(first && (ts.isArrowFunction(first) || ts.isFunctionExpression(first) || ts.isIdentifier(first))
      && refNode.pos >= first.pos && refNode.end <= first.end)
  }
  return false
}

function computeLatchTree(setterSym, comp, evalCond, evalDirectArm, checker, symbolAt) {
  const openCalls = []
  let escaped = false
  visit(comp.node.body, node => {
    if (escaped) return
    if (ts.isShorthandPropertyAssignment(node)) {
      if (checker.getShorthandAssignmentValueSymbol(node) === setterSym) escaped = true
      return
    }
    if (!ts.isIdentifier(node) || !isValueIdentifierReference(node)) return
    if (symbolAt(node) !== setterSym) return
    const parent = node.parent
    if (!parent || !ts.isCallExpression(parent) || parent.expression !== node) {
      escaped = true
      return
    }
    const arg = parent.arguments[0] ? unwrapExpr(parent.arguments[0]) : null
    if (parent.arguments.length === 1 && arg && arg.kind === ts.SyntaxKind.FalseKeyword) {
      return
    }
    openCalls.push(parent)
  })
  if (escaped || !openCalls.length) return null

  const callTrees = []
  for (const call of openCalls) {
    let fn = call.parent
    while (fn && fn !== comp.node && !ts.isFunctionLike(fn)) fn = fn.parent
    const fnRoot = fn && fn !== comp.node ? fn.body : comp.node.body
    const inFnGuards = guardsToNodeInFunction(fnRoot, call, evalCond)
    const inFnTree = conjoin(inFnGuards)

    let callerTree = ['atom', 'true', null]
    if (fn && fn !== comp.node) {
      const directControl = exprInEventAttrOfControl(fn, comp.controls, symbolAt)
      if (directControl) {
        callerTree = evalDirectArm(directControl)
      } else {
        let fnSym = null
        if (ts.isFunctionDeclaration(fn) && fn.name) {
          fnSym = symbolAt(fn.name)
        } else if (fn.parent && ts.isVariableDeclaration(fn.parent) && ts.isIdentifier(fn.parent.name)) {
          fnSym = symbolAt(fn.parent.name)
        }
        if (fnSym) {
          const reachingFn = computeReachingSymbols(comp.defs, new Set([fnSym]), false, checker, symbolAt)
          const callerControls = []
          for (const control of comp.controls) {
            const reaches = control.allAttrExprs.some(
              ([attrName, e]) => isEventHandlerAttr(attrName) && isDeferredHandlerExpr(e, symbolAt)
                && referencesAnySymbol(e, reachingFn, checker, symbolAt))
            if (reaches) callerControls.push(evalDirectArm(control))
          }
          let nonControlUse = false
          visit(comp.node.body, n => {
            if (nonControlUse) return
            let s = null
            if (ts.isShorthandPropertyAssignment(n)) {
              s = checker.getShorthandAssignmentValueSymbol(n)
            } else if (ts.isIdentifier(n) && isValueIdentifierReference(n)) {
              s = symbolAt(n)
            }
            if (!s || !reachingFn.has(s)) return
            if (exprInEventAttrOfControl(n, comp.controls, symbolAt)) return
            let cur = n.parent
            let insideDef = false
            while (cur && cur !== comp.node) {
              if (ts.isFunctionDeclaration(cur) && cur.name && reachingFn.has(symbolAt(cur.name))) {
                insideDef = true
                break
              }
              if (ts.isVariableDeclaration(cur) && ts.isIdentifier(cur.name)
                  && reachingFn.has(symbolAt(cur.name))
                  && isPureFunctionAliasInit(cur.initializer, n, symbolAt)) {
                insideDef = true
                break
              }
              cur = cur.parent
            }
            if (!insideDef) nonControlUse = true
          })
          if (!nonControlUse && callerControls.length) {
            callerTree = disjoin(callerControls)
          }
        }
      }
    }
    callTrees.push(conjoin([inFnTree, callerTree]))
  }
  return disjoin(callTrees)
}

function handlerCommitGuard(exprs, committing, seedSymbols, callableBodies, includeDirectSinks,
                            evalCond, checker, symbolAt, moduleHelpers = null, globalAliases = null) {
  const paths = []
  function walk(node, guards, visited) {
    if (!node) return
    if (ts.isFunctionLike(node)) {
      for (const param of node.parameters) walk(param, [], visited)
      walk(node.body, [], visited)
      return
    }
    if (includeDirectSinks && (isReasonObjectLiteral(node)
        || isDirectNetworkCall(node, symbolAt, globalAliases)
        || isNetworkValueRef(node, symbolAt, globalAliases)
        || isDynamicCodeExecRef(node, symbolAt, globalAliases))) {
      paths.push(conjoin(evalGuards(guards, evalCond)))
      return
    }
    if (includeDirectSinks && moduleHelpers && moduleHelpers.size) {
      if (ts.isShorthandPropertyAssignment(node)) {
        const sym = checker.getShorthandAssignmentValueSymbol(node)
        if (sym && moduleHelpers.has(sym)) {
          paths.push(conjoin(evalGuards(guards, evalCond)))
          return
        }
      } else if (ts.isIdentifier(node) && isValueIdentifierReference(node)) {
        const sym = symbolAt(node)
        if (sym && moduleHelpers.has(sym)) {
          paths.push(conjoin(evalGuards(guards, evalCond)))
          return
        }
      }
    }
    if (ts.isBlock(node)) {
      const blockGuards = guards.slice()
      for (const stmt of node.statements) {
        walk(stmt, blockGuards, visited)
        if (ts.isIfStatement(stmt) && !stmt.elseStatement && alwaysExits(stmt.thenStatement)) {
          blockGuards.push([stmt.expression, true])
        }
      }
      return
    }
    if (ts.isIfStatement(node)) {
      walk(node.expression, guards, visited)
      walk(node.thenStatement, [...guards, [node.expression, false]], visited)
      if (node.elseStatement) walk(node.elseStatement, [...guards, [node.expression, true]], visited)
      return
    }
    if (ts.isConditionalExpression(node)) {
      walk(node.condition, guards, visited)
      walk(node.whenTrue, [...guards, [node.condition, false]], visited)
      walk(node.whenFalse, [...guards, [node.condition, true]], visited)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        walk(node.left, guards, visited)
        walk(node.right, [...guards, [node.left, false]], visited)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken) {
        walk(node.left, guards, visited)
        walk(node.right, [...guards, [node.left, true]], visited)
        return
      }
    }
    if (ts.isShorthandPropertyAssignment(node)) {
      const sym = checker.getShorthandAssignmentValueSymbol(node)
      if (sym && committing.has(sym)) {
        followSym(sym, guards, visited)
        return
      }
    }
    if (ts.isIdentifier(node) && isValueIdentifierReference(node)) {
      const sym = symbolAt(node)
      if (sym && committing.has(sym)) {
        followSym(sym, guards, visited)
        return
      }
    }
    ts.forEachChild(node, child => walk(child, guards, visited))
  }
  function followSym(sym, guards, visited) {
    if (seedSymbols.has(sym)) {
      paths.push(conjoin(evalGuards(guards, evalCond)))
      return
    }
    const fn = callableBodies.get(sym)
    if (!fn || visited.has(sym)) {
      paths.push(conjoin(evalGuards(guards, evalCond)))
      return
    }
    const nextVisited = new Set(visited)
    nextVisited.add(sym)
    walk(fn.body, guards, nextVisited)
  }
  for (const expr of exprs) {
    walk(expr, [], new Set())
  }
  return disjoin(paths)
}

function reasonBinding(node) {
  // Find the reason-state tuple before reading its initializer, so an
  // unreadable initializer does not hide an act from the census.
  if (!ts.isVariableDeclaration(node) || !ts.isArrayBindingPattern(node.name)) return
  const [reason, setter] = node.name.elements
  if (reason && ts.isBindingElement(reason) && ts.isIdentifier(reason.name) && reason.name.text === 'reason'
      && setter && ts.isBindingElement(setter) && ts.isIdentifier(setter.name) && /^set\w+$/.test(setter.name.text)) {
    return reason.name
  }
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
  const predicate = node => ts.isIdentifier(node)
    && namedImport(node, symbolAt, './reason', 'hasVisibleCharacter')
  const fileFactories = collectElementFactories([source], symbolAt, checker)
  const fileGlobalAliases = collectGlobalAliases([source], symbolAt, checker)
  const fileHookAliases = collectHookAliases([source], symbolAt, checker)
  const components = new Map()
  const childComponents = new Map()
  const classComponents = new Map()
  const componentAliases = new Map()
  const moduleDefs = new Map()
  const moduleTaintCallables = new Map()
  const moduleDirectSeeds = new Set()
  const pendingComponents = []
  function addModuleDef(sym, node) {
    if (!sym || !node) return
    if (!moduleDefs.has(sym)) moduleDefs.set(sym, [])
    moduleDefs.get(sym).push(node)
  }
  function addModuleCallable(sym, fn) {
    if (!sym || !fn) return
    if (!moduleTaintCallables.has(sym)) moduleTaintCallables.set(sym, [])
    const list = moduleTaintCallables.get(sym)
    if (!list.includes(fn)) list.push(fn)
    for (const p of fn.parameters) {
      const pSyms = []
      collectBindingSymbols(p.name, symbolAt, pSyms)
      for (const ps of pSyms) {
        if (!moduleDefs.has(ps)) moduleDefs.set(ps, [])
      }
    }
  }
  const topLevelMutationRoots = []
  for (const statement of source.statements) {
    if (ts.isFunctionDeclaration(statement)) {
      pendingComponents.push([statement.name, statement, true])
      if (statement.name && statement.body) {
        const sym = symbolAt(statement.name)
        addModuleDef(sym, statement.body)
        addModuleCallable(sym, statement)
      }
    } else if (ts.isClassDeclaration(statement)) {
      if (statement.name) {
        const sym = symbolAt(statement.name)
        addModuleDef(sym, statement)
        if (sym) classComponents.set(sym, statement)
      }
    } else if (ts.isVariableStatement(statement)) {
      const isConst = !!(statement.declarationList.flags & ts.NodeFlags.Const)
      for (const declaration of statement.declarationList.declarations) {
        const syms = []
        collectBindingSymbols(declaration.name, symbolAt, syms)
        for (const sym of syms) {
          if (!moduleDefs.has(sym)) moduleDefs.set(sym, [])
          if (declaration.initializer) addModuleDef(sym, declaration.initializer)
        }
        collectGlobalSinkDestructuring(declaration, symbolAt, moduleDirectSeeds, fileGlobalAliases)
        if (!declaration.initializer || !ts.isIdentifier(declaration.name)) continue
        const sym = symbolAt(declaration.name)
        const value = unwrapComponentWrappers(declaration.initializer, symbolAt)
        if (value && (ts.isArrowFunction(value) || ts.isFunctionExpression(value))) {
          pendingComponents.push([declaration.name, value, isConst])
          addModuleCallable(sym, value)
        } else if (value && ts.isClassExpression(value)) {
          if (sym) classComponents.set(sym, value)
        } else if (isConst && sym && value && ts.isIdentifier(value)) {
          componentAliases.set(sym, value)
        }
      }
    } else {
      topLevelMutationRoots.push(statement)
    }
  }
  // Record top-level mutations like `apiBox.post = ...` and helper call flows.
  const helperMutationRoots = [...topLevelMutationRoots]
  for (const [, fns] of moduleTaintCallables) {
    for (const fn of fns) {
      if (!fn?.body) continue
      // Only include non-JSX helper bodies in module-level mutation scan;
      // component bodies are scanned per-component below.
      let hasJsx = false
      visit(fn, n => {
        if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)
            || fileFactories.callKind(n)) hasJsx = true
      })
      if (!hasJsx) helperMutationRoots.push(fn.body)
    }
  }
  recordMutationsAndCalls(helperMutationRoots, moduleDefs, moduleTaintCallables, [], symbolAt, checker)

  // Now register all components (with module-level defs merged into each component's taint graph).
  const helperModuleDefs = new Map()
  const jsxComponentNodes = new Set()
  for (const [, fnNode] of pendingComponents) {
    if (!fnNode.body) continue
    let hasCtrl = false
    visit(fnNode.body, n => {
      if (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)
          || fileFactories.callKind(n)) hasCtrl = true
    })
    if (hasCtrl) jsxComponentNodes.add(fnNode)
  }
  const jsxComponentSyms = new Set(classComponents.keys())
  for (const [name, fnNode] of pendingComponents) {
    const sym = name && symbolAt(name)
    if (sym && jsxComponentNodes.has(fnNode)) jsxComponentSyms.add(sym)
  }
  // Also include aliases pointing to JSX components.
  let jsxAliasChanged = true
  while (jsxAliasChanged) {
    jsxAliasChanged = false
    for (const [aliasSym, targetIdent] of componentAliases) {
      const tSym = symbolAt(targetIdent)
      if (tSym && jsxComponentSyms.has(tSym) && !jsxComponentSyms.has(aliasSym)) {
        jsxComponentSyms.add(aliasSym)
        jsxAliasChanged = true
      }
    }
  }
  for (const [sym, nodes] of moduleDefs) {
    if (jsxComponentSyms.has(sym)) continue
    helperModuleDefs.set(sym, nodes)
  }
  const helperModuleCallables = new Map()
  for (const [sym, fns] of moduleTaintCallables) {
    if (jsxComponentSyms.has(sym)) continue
    helperModuleCallables.set(sym, fns)
  }

  for (const [name, fnNode, stable] of pendingComponents) {
    if (!fnNode.body) continue
    const names = localNames(fnNode)
    const assigned = assignedSymbols(fnNode, checker)
    const dynExec = hasDynamicCodeExec(fnNode, symbolAt, fileGlobalAliases)
    const controls = jsxControls(fnNode, symbolAt, fileFactories, jsxComponentSyms)
    const { props, propsByName, hasRest } = parameterProps(fnNode, names, symbolAt, assigned)
    const {
      defs, callableBodies, statePairs, effectCalls, renderCalls, directSeeds,
    } = localDefsAndCallables(
      fnNode, symbolAt, checker, helperModuleDefs, helperModuleCallables,
      fileGlobalAliases, fileHookAliases, fileFactories, jsxComponentSyms,
    )
    const latches = booleanFalseLatches(fnNode, names, symbolAt, assigned)
    const info = {
      node: fnNode, name: name?.text ?? '<default function>', names, assigned, dynExec,
      controls, props, propsByName, hasRest, defs, callableBodies, statePairs,
      effectCalls, renderCalls, directSeeds, latches,
    }
    components.set(fnNode, info)
    const symbol = name && symbolAt(name)
    if (stable && symbol) childComponents.set(symbol, info)
  }

  // Resolve component aliases like `const QuickMemo = memo(QuickSubmit)` or `forwardRef(QuickSubmit)`.
  let aliasChanged = true
  while (aliasChanged) {
    aliasChanged = false
    for (const [aliasSym, targetIdent] of componentAliases) {
      const targetSym = symbolAt(targetIdent)
      if (!targetSym) continue
      if (childComponents.has(targetSym) && !childComponents.has(aliasSym)) {
        childComponents.set(aliasSym, childComponents.get(targetSym))
        aliasChanged = true
      } else if (classComponents.has(targetSym) && !classComponents.has(aliasSym)) {
        classComponents.set(aliasSym, classComponents.get(targetSym))
        aliasChanged = true
      }
    }
  }

  // Module-level helper functions/values (excluding JSX-rendering components
  // that are analyzed via `childComponents` / `classComponents`) that transitively
  // reach a direct network call, `eval`/`Function`, or `{ reason }` payload.
  const helperDefs = new Map()
  for (const [sym, nodes] of moduleDefs) {
    const child = childComponents.get(sym)
    if (child && child.controls.length) continue
    if (classComponents.has(sym)) continue
    helperDefs.set(sym, nodes)
  }
  const moduleCommitHelpers = computeReachingSymbols(
    helperDefs, moduleDirectSeeds, true, checker, symbolAt,
    null, [], [], [], null, fileGlobalAliases,
  )

  // Same-file child components and class components that transitively reach a direct commit sink
  // (e.g. `<QuickSubmit />`, `memo(QuickSubmit)`, `<Tools.QuickSubmit />`, `class QuickClass`).
  const componentsWithDirectSinks = new Set()
  const directSinkSymbols = new Set()
  for (const [sym, child] of childComponents) {
    if (child.dynExec || hasDirectCommitSink(child.node.body, symbolAt, moduleCommitHelpers, checker, null, fileGlobalAliases)) {
      componentsWithDirectSinks.add(child)
      directSinkSymbols.add(sym)
    }
  }
  for (const [sym, cls] of classComponents) {
    if (hasDirectCommitSink(cls, symbolAt, moduleCommitHelpers, checker, null, fileGlobalAliases)) {
      directSinkSymbols.add(sym)
    }
  }

  function lookupObjectPropertyNodes(objExpr, propName, localDefs, seen = new Set()) {
    objExpr = unwrapExpr(objExpr)
    if (!objExpr) return { nodes: [], dynamic: true }
    if (ts.isObjectLiteralExpression(objExpr)) {
      const nodes = []
      let dynamic = false
      for (const prop of objExpr.properties) {
        if (ts.isSpreadAssignment(prop)) {
          dynamic = true
        } else if (ts.isShorthandPropertyAssignment(prop) && prop.name.text === propName) {
          nodes.push(prop)
        } else if (ts.isPropertyAssignment(prop)) {
          const k = propKeyName(prop.name)
          if (!k) dynamic = true
          else if (k === propName) nodes.push(prop.initializer)
        } else if (ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop)) {
          const k = propKeyName(prop.name)
          if (!k) dynamic = true
          else if (k === propName) nodes.push(prop)
        }
      }
      return { nodes, dynamic }
    }
    if (ts.isIdentifier(objExpr) || ts.isShorthandPropertyAssignment(objExpr)) {
      const sym = ts.isShorthandPropertyAssignment(objExpr)
        ? checker.getShorthandAssignmentValueSymbol(objExpr)
        : symbolAt(objExpr)
      if (!sym || seen.has(sym)) return { nodes: [], dynamic: false }
      seen.add(sym)
      const defNodes = (localDefs && localDefs.get(sym)) || moduleDefs.get(sym) || []
      const nodes = []
      let dynamic = false
      for (const dn of defNodes) {
        const res = lookupObjectPropertyNodes(dn, propName, localDefs, seen)
        nodes.push(...res.nodes)
        if (res.dynamic) dynamic = true
      }
      return { nodes, dynamic }
    }
    if (ts.isPropertyAccessExpression(objExpr) || ts.isElementAccessExpression(objExpr)) {
      const parentProp = ts.isPropertyAccessExpression(objExpr)
        ? objExpr.name.text : staticStringValue(objExpr.argumentExpression)
      if (!parentProp) return { nodes: [], dynamic: true }
      const parentRes = lookupObjectPropertyNodes(objExpr.expression, parentProp, localDefs, seen)
      const nodes = []
      let dynamic = parentRes.dynamic
      for (const pn of parentRes.nodes) {
        const res = lookupObjectPropertyNodes(pn, propName, localDefs, seen)
        nodes.push(...res.nodes)
        if (res.dynamic) dynamic = true
      }
      return { nodes, dynamic }
    }
    return { nodes: [], dynamic: true }
  }

  function resolveFnReturnsForTag(fnNode, localComp, seen, committing) {
    if (!fnNode || !fnNode.body) return { child: null, hasDirectSink: false }
    if (!ts.isBlock(fnNode.body)) return resolveTagComponent(fnNode.body, localComp, seen, committing)
    let hasSink = false
    function scanRet(n) {
      if (hasSink || !n || (n !== fnNode.body && ts.isFunctionLike(n))) return
      if (ts.isReturnStatement(n) && n.expression) {
        if (resolveTagComponent(n.expression, localComp, new Set(seen), committing).hasDirectSink) {
          hasSink = true
        }
        return
      }
      ts.forEachChild(n, scanRet)
    }
    scanRet(fnNode.body)
    return { child: null, hasDirectSink: hasSink }
  }

  function resolveTagComponent(tagNode, localComp = null, seen = new Set(), committing = null) {
    tagNode = unwrapExpr(tagNode)
    if (!tagNode) return { child: null, hasDirectSink: false }
    const localDefs = localComp ? localComp.defs : null
    if (ts.isConditionalExpression(tagNode)) {
      const t = resolveTagComponent(tagNode.whenTrue, localComp, new Set(seen), committing)
      const f = resolveTagComponent(tagNode.whenFalse, localComp, new Set(seen), committing)
      if (t.hasDirectSink || f.hasDirectSink) return { child: null, hasDirectSink: true }
      return { child: null, hasDirectSink: false }
    }
    if (ts.isBinaryExpression(tagNode)) {
      const op = tagNode.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) {
        const r = resolveTagComponent(tagNode.right, localComp, seen, committing)
        if (r.hasDirectSink
            || hasDirectCommitSink(tagNode.left, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)) {
          return { child: null, hasDirectSink: true }
        }
        return r
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.AmpersandAmpersandToken
          || op === ts.SyntaxKind.QuestionQuestionToken) {
        const l = resolveTagComponent(tagNode.left, localComp, new Set(seen), committing)
        const r = resolveTagComponent(tagNode.right, localComp, new Set(seen), committing)
        if (l.hasDirectSink || r.hasDirectSink) return { child: null, hasDirectSink: true }
        return { child: null, hasDirectSink: false }
      }
    }
    if (ts.isCallExpression(tagNode)) {
      const callee = unwrapExpr(tagNode.expression)
      if (callee && (ts.isArrowFunction(callee) || ts.isFunctionExpression(callee))) {
        const res = resolveFnReturnsForTag(callee, localComp, seen, committing)
        if (res.hasDirectSink) return res
      } else if (callee && ts.isIdentifier(callee)) {
        const cSym = symbolAt(callee)
        if (cSym && !seen.has(cSym)) {
          seen.add(cSym)
          const candFns = []
          if (moduleTaintCallables.has(cSym)) candFns.push(...moduleTaintCallables.get(cSym))
          const dNodes = (localDefs && localDefs.get(cSym)) || moduleDefs.get(cSym) || []
          for (const dn of dNodes) {
            const u = unwrapExpr(dn)
            if (u && (ts.isArrowFunction(u) || ts.isFunctionExpression(u))) candFns.push(u)
          }
          for (const fn of candFns) {
            if (resolveFnReturnsForTag(fn, localComp, new Set(seen), committing).hasDirectSink) {
              return { child: null, hasDirectSink: true }
            }
          }
        }
      }
      if (hasDirectCommitSink(tagNode, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)
          || (committing && referencesAnySymbol(tagNode, committing, checker, symbolAt))) {
        return { child: null, hasDirectSink: true }
      }
      return { child: null, hasDirectSink: false }
    }
    if (ts.isIdentifier(tagNode) || ts.isShorthandPropertyAssignment(tagNode)) {
      const sym = ts.isShorthandPropertyAssignment(tagNode)
        ? checker.getShorthandAssignmentValueSymbol(tagNode)
        : symbolAt(tagNode)
      if (!sym || seen.has(sym)) return { child: null, hasDirectSink: false }
      seen.add(sym)
      const child = childComponents.get(sym) ?? null
      if (child) {
        return { child, hasDirectSink: componentsWithDirectSinks.has(child) }
      }
      if (directSinkSymbols.has(sym) || moduleCommitHelpers.has(sym)
          || (committing && committing.has(sym))) {
        return { child: null, hasDirectSink: true }
      }
      const defNodes = (localDefs && localDefs.get(sym)) || moduleDefs.get(sym) || []
      for (const dn of defNodes) {
        const unwrapped = unwrapComponentWrappers(dn, symbolAt)
        if (unwrapped && unwrapped !== tagNode) {
          const inner = resolveTagComponent(unwrapped, localComp, seen, committing)
          if (inner.child || inner.hasDirectSink) return inner
        }
        if (hasDirectCommitSink(dn, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)
            || (committing && referencesAnySymbol(dn, committing, checker, symbolAt))) {
          return { child: null, hasDirectSink: true }
        }
      }
      return { child: null, hasDirectSink: false }
    }
    if (ts.isPropertyAccessExpression(tagNode) || ts.isElementAccessExpression(tagNode)) {
      const propName = ts.isPropertyAccessExpression(tagNode)
        ? tagNode.name.text : staticStringValue(tagNode.argumentExpression)
      if (propName) {
        const { nodes, dynamic } = lookupObjectPropertyNodes(tagNode.expression, propName, localDefs)
        let resolvedChild = null
        let hasSink = false
        for (const n of nodes) {
          const u = unwrapComponentWrappers(n, symbolAt)
          if (u && (ts.isIdentifier(u) || ts.isShorthandPropertyAssignment(u)
              || ts.isPropertyAccessExpression(u) || ts.isElementAccessExpression(u))) {
            const inner = resolveTagComponent(u, localComp, new Set(seen), committing)
            if (inner.hasDirectSink) hasSink = true
            if (inner.child && !resolvedChild) resolvedChild = inner.child
          } else if (u && (hasDirectCommitSink(u, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)
              || (committing && referencesAnySymbol(u, committing, checker, symbolAt)))) {
            hasSink = true
          }
        }
        if (hasSink) return { child: nodes.length === 1 && !dynamic ? resolvedChild : null, hasDirectSink: true }
        if (resolvedChild && nodes.length === 1 && !dynamic) return { child: resolvedChild, hasDirectSink: false }
      }
      const rootSym = rootIdentifierSymbol(tagNode, symbolAt)
      if (rootSym && (directSinkSymbols.has(rootSym) || moduleCommitHelpers.has(rootSym)
          || (committing && committing.has(rootSym)))) {
        return { child: null, hasDirectSink: true }
      }
      const rootDefs = rootSym && ((localDefs && localDefs.get(rootSym)) || moduleDefs.get(rootSym))
      if (rootDefs && rootDefs.some(dn =>
          hasDirectCommitSink(dn, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)
          || (committing && referencesAnySymbol(dn, committing, checker, symbolAt)))) {
        return { child: null, hasDirectSink: true }
      }
      return { child: null, hasDirectSink: false }
    }
    if (hasDirectCommitSink(tagNode, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)
        || (committing && referencesAnySymbol(tagNode, committing, checker, symbolAt))) {
      return { child: null, hasDirectSink: true }
    }
    return { child: null, hasDirectSink: false }
  }

  let sinkChanged = true
  while (sinkChanged) {
    sinkChanged = false
    for (const [sym, child] of childComponents) {
      if (componentsWithDirectSinks.has(child)) {
        if (!directSinkSymbols.has(sym)) { directSinkSymbols.add(sym); sinkChanged = true }
        continue
      }
      if (hasDirectCommitSink(child.node.body, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)) {
        componentsWithDirectSinks.add(child)
        directSinkSymbols.add(sym)
        sinkChanged = true
        continue
      }
      for (const control of child.controls) {
        if (control.isNative || !control.tag) continue
        const res = resolveTagComponent(control.tag, child)
        if (res.hasDirectSink) {
          componentsWithDirectSinks.add(child)
          directSinkSymbols.add(sym)
          sinkChanged = true
          break
        }
      }
    }
    for (const [sym, cls] of classComponents) {
      if (directSinkSymbols.has(sym)) continue
      if (hasDirectCommitSink(cls, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases)) {
        directSinkSymbols.add(sym)
        sinkChanged = true
        continue
      }
      let clsSinks = false
      visit(cls, n => {
        if (clsSinks) return
        if (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) {
          if (resolveTagComponent(n.tagName).hasDirectSink) clsSinks = true
        } else {
          const factory = fileFactories.callKind(n)
          if (factory && factory.tagArg && resolveTagComponent(factory.tagArg).hasDirectSink) {
            clsSinks = true
          }
        }
      })
      if (clsSinks) {
        directSinkSymbols.add(sym)
        sinkChanged = true
      }
    }
  }
  visit(source, node => {
    const binding = reasonBinding(node)
    if (!binding) return
    let owner = binding.parent
    while (owner && !ts.isFunctionLike(owner)) owner = owner.parent
    const act = components.get(owner)
    const { line } = source.getLineAndCharacterOfPosition(binding.getStart())
    if (!isReasonHook(node.initializer)) {
      throw new Error(`${filename}:${line + 1}: unreadable reason hook initializer`)
    }
    const symbol = symbolAt(binding)
    if (!act || act.reason || !symbol) {
      throw new Error(`${filename}:${line + 1}: could not identify the act that collects this reason`)
    }
    act.reason = symbol
  })

  const acts = []
  for (const [node, comp] of components) {
    if (!comp.reason) continue
    const { reason, name, names, assigned } = comp
    const constants = localConstants(node, names)
    const argument = value => {
      if (!value || !ts.isIdentifier(value)) return null
      const symbol = symbolAt(value)
      if (!symbol || assigned.has(symbol)) return null
      // Keep the existing sent-property check, but a read of the typed
      // reason must resolve to its state binding in this act.
      const subject = value.text === 'reason' ? reason
        : checker.resolveName(value.text, node.body, ts.SymbolFlags.Value, false)
      return symbol === subject ? value.text : null
    }
    const localScope = {
      name(read) {
        const value = constants.get(read.text)
        // A const can only read an earlier initialized const. This also stops
        // cycles without mistaking a recursive declaration for a visible gate.
        if (value && value.end < read.getStart()) return condition(value, localScope)
      },
      argument,
      predicate,
    }
    const edges = []

    function collectCommittingEdges(targetComp, seedSymbols, includeDirectSinks, scope, parentGuards, prefix, visitedChildren) {
      if (targetComp.dynExec) {
        edges.push([`${prefix}${targetComp.name} (dynamic code execution: eval/Function)`, ['atom', 'dynamic-code', null], null, null])
      }
      const evalCond = expr => condition(expr, scope)
      const effectiveSeeds = new Set([...seedSymbols, ...targetComp.directSeeds])
      // Any prop callback already invoked with a commit sink in this component
      // (such as `act(..., { reason }, ...)` in RecordRequests) is itself a commit sink.
      if (includeDirectSinks && targetComp.props.size) {
        visit(targetComp.node.body, n => {
          if (!ts.isCallExpression(n)) return
          const callee = unwrapExpr(n.expression)
          if (!ts.isIdentifier(callee)) return
          const sym = symbolAt(callee)
          if (!sym || !targetComp.props.has(sym)) return
          if (n.arguments.some(arg => hasDirectCommitSink(arg, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases))) {
            effectiveSeeds.add(sym)
          }
        })
      }
      const committing = computeReachingSymbols(
        targetComp.defs, effectiveSeeds, includeDirectSinks, checker, symbolAt,
        moduleCommitHelpers, targetComp.statePairs, targetComp.effectCalls,
        targetComp.renderCalls, directSinkSymbols, fileGlobalAliases,
      )
      const exprCommits = expr => (includeDirectSinks
        && hasDirectCommitSink(expr, symbolAt, moduleCommitHelpers, checker, directSinkSymbols, fileGlobalAliases))
        || referencesAnySymbol(expr, committing, checker, symbolAt)

      // Emit an edge directly for any committing effect/memo hook (e.g. unconditional useEffect/useMemo).
      for (const eff of targetComp.effectCalls) {
        const effFn = eff.arguments[0]
        if (!effFn || !exprCommits(effFn)) continue
        const effGuard = handlerCommitGuard(
          [effFn], committing, effectiveSeeds, targetComp.callableBodies,
          includeDirectSinks, evalCond, checker, symbolAt, moduleCommitHelpers, fileGlobalAliases,
        )
        const tree = parentGuards.length ? conjoin([...parentGuards, effGuard]) : effGuard
        edges.push([`${prefix}effect (${eff.expression.getText()})`, tree, null, null])
      }

      // Emit an edge directly for any committing render-phase call (guarded or unguarded, including IIFEs/switch/getters/tagged templates).
      for (const [callNode, callGuards] of targetComp.renderCalls) {
        if (!exprCommits(callNode)) continue
        const gTrees = [...parentGuards, ...evalGuards(callGuards, evalCond)]
        if (ts.isCallExpression(callNode)) {
          const callee = unwrapExpr(callNode.expression)
          if (callee && (ts.isArrowFunction(callee) || ts.isFunctionExpression(callee))) {
            const iifeGuard = handlerCommitGuard(
              [callee], committing, effectiveSeeds, targetComp.callableBodies,
              includeDirectSinks, evalCond, checker, symbolAt, moduleCommitHelpers, fileGlobalAliases,
            )
            gTrees.push(iifeGuard)
          }
        }
        const callLabel = ts.isGetAccessorDeclaration(callNode) ? `get ${callNode.name.getText()}`
          : ts.isTaggedTemplateExpression(callNode) ? callNode.tag.getText()
          : callNode.expression.getText()
        edges.push([`${prefix}render call (${callLabel})`, conjoin(gTrees), null, null])
      }

      const resolvingLatches = new Set()
      const latchCache = new Map()
      const evalDirect = (ctrl, creditDisabled = true) => {
        const base = directArmTree(ctrl, evalCond, null, creditDisabled)
        return parentGuards.length ? conjoin([...parentGuards, base]) : base
      }
      // A `useState(false)` latch satisfies only the one-sided implication
      // `latch => openCondition`; expand it strictly in positive render-guard
      // polarity, never under negation or inside `disabled={...}`.
      const resolvePositiveLatch = expr => {
        const unwrapped = unwrapExpr(expr)
        if (!unwrapped || !ts.isIdentifier(unwrapped)) return null
        const sym = symbolAt(unwrapped)
        if (!sym || !targetComp.latches.has(sym) || resolvingLatches.has(sym)) return null
        if (!latchCache.has(sym)) {
          resolvingLatches.add(sym)
          latchCache.set(sym, computeLatchTree(
            targetComp.latches.get(sym), targetComp, evalCond, evalDirect, checker, symbolAt,
          ))
          resolvingLatches.delete(sym)
        }
        return latchCache.get(sym)
      }

      for (const control of targetComp.controls) {
        const committingAttrs = control.allAttrExprs.filter(([, expr]) => exprCommits(expr))
        const committingSpreads = control.spreadExprs.filter(expr => exprCommits(expr))
        if (control.isClone) {
          if (committingSpreads.length || control.cloneTouchesGate) {
            edges.push([`${prefix}<cloneElement> (unreadable component)`, ['atom', 'cloneElement', null], null, null])
          }
          continue
        }
        const resolved = !control.isNative && control.tag
          ? resolveTagComponent(control.tag, targetComp, new Set(), committing) : null
        const child = resolved?.child ?? null
        const childHasDirectSinks = !!resolved?.hasDirectSink
        if (!committingAttrs.length && !committingSpreads.length && !childHasDirectSinks) continue

        if (control.isNative) {
          const deferredEventAttrs = committingAttrs.filter(
            ([attrName, expr]) => isEventHandlerAttr(attrName) && isDeferredHandlerExpr(expr, symbolAt, exprCommits))
          const eagerOrNonEvent = committingAttrs.filter(
            ([attrName, expr]) => !(isEventHandlerAttr(attrName) && isDeferredHandlerExpr(expr, symbolAt, exprCommits)))
          const canCreditDisabled = eagerOrNonEvent.length === 0 && committingSpreads.length === 0
          const disabledExpr = canCreditDisabled && DISABLEABLE_TAGS.has(control.tagText)
            ? control.attributes.get('disabled') : null
          const label = `${prefix}<${control.tagText}>${disabledExpr ? ` disabled={${disabledExpr.getText()}}` : ' (no disabled gate)'}`
          const direct = evalDirect(control, canCreditDisabled)
          const hasPositiveLatchGuard = canCreditDisabled && control.renderGuards.some(([g, neg]) => {
            if (neg) return false
            const u = unwrapExpr(g)
            return u && ts.isIdentifier(u) && targetComp.latches.has(symbolAt(u))
          })
          if (hasPositiveLatchGuard) {
            const latchedBase = directArmTree(control, evalCond, resolvePositiveLatch, true)
            const latched = parentGuards.length ? conjoin([...parentGuards, latchedBase]) : latchedBase
            const commitExprs = deferredEventAttrs.map(([, e]) => e)
            const handler = handlerCommitGuard(
              commitExprs, committing, effectiveSeeds, targetComp.callableBodies,
              includeDirectSinks, evalCond, checker, symbolAt, moduleCommitHelpers, fileGlobalAliases,
            )
            edges.push([label, direct, latched, handler])
          } else {
            edges.push([label, direct, null, null])
          }
          continue
        }

        if (control.isDirectCall || !child || visitedChildren.has(child) || committingSpreads.length || child.hasRest) {
          edges.push([`${prefix}<${control.tagText}> (unreadable component)`, ['atom', control.tagText, null], null, null])
          continue
        }
        const childSeeds = new Set()
        let unreadableProp = null
        for (const [propName] of committingAttrs) {
          const paramSym = child.propsByName.get(propName)
          if (!paramSym) {
            unreadableProp = propName
            break
          }
          childSeeds.add(paramSym)
        }
        if (unreadableProp) {
          edges.push([
            `${prefix}<${control.tagText}> (unreadable prop ${unreadableProp})`,
            ['atom', unreadableProp, null], null, null,
          ])
          continue
        }
        const propValue = read => control.attributes.get(child.props.get(symbolAt(read)))
        const childScope = {
          name(read) {
            const value = propValue(read)
            if (value) return condition(value, scope)
          },
          argument: read => scope.argument(propValue(read)),
          predicate,
        }
        const nextParentGuards = [...parentGuards, ...evalGuards(control.renderGuards, evalCond)]
        const nextVisited = new Set(visitedChildren)
        nextVisited.add(child)
        collectCommittingEdges(
          child, childSeeds, true, childScope, nextParentGuards,
          `${prefix}${control.tagText} `, nextVisited,
        )
      }
    }

    collectCommittingEdges(comp, new Set(), true, localScope, [], '', new Set([comp]))
    acts.push([name, node.body.getText(), edges])
  }
  return acts
}

const sources = JSON.parse(fs.readFileSync(0, 'utf8'))
try {
  const panels = Object.fromEntries(Object.entries(sources).map(([name, text]) => [name, panelArming(name, text)]))
  process.stdout.write(JSON.stringify({ panels }))
} catch (error) {
  process.stdout.write(JSON.stringify({ error: error.message }))
}
"""


def read_panel_arming(sources):
    """Read each complete panel with the TypeScript package installed by npm ci."""
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node is required to parse the console reason gate")
    try:
        process = subprocess.run(
            [node, "-e", _READ_ARMING_EXPRESSIONS], cwd=_CONSOLE_WEB,
            input=json.dumps(sources), capture_output=True, text=True,
            encoding="utf-8", check=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        detail = exc.stderr if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        raise RuntimeError(f"Could not run the console reason parser: {detail}") from exc
    answer = json.loads(process.stdout)
    if "error" in answer:
        raise ValueError(answer["error"])
    return answer["panels"]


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


def control_ungated(edge, reason: str) -> list[str]:
    """Disjuncts under which a committing control can arm without the gate.

    A control is certified when its direct arming tree (disabled + direct
    render guards) requires the gate, OR when a stateful render latch
    (e.g. a two-step confirm dialog initialized false) can only open under
    the gate AND every committing handler on the control also guards on it.
    """
    _, direct, latched, handler = edge
    bad_direct = ungated(direct, reason)
    if not bad_direct:
        return []
    if latched is not None and handler is not None:
        bad_latched = ungated(latched, reason)
        bad_handler = ungated(handler, reason)
        if not bad_latched and not bad_handler:
            return []
        return bad_latched or bad_handler
    return bad_direct


#: **WHAT THE ACT PUTS ON THE WIRE AS ITS `reason`.** An object-literal
#: property named `reason` — `{ reason }`, `{ reason: note }`,
#: `{ assignee_ref: …, ack_minutes: …, reason }` — read off the MASKED
#: block so no comment or string can forge one.
#:
#: **THIS IS THE ARGUMENT, AND THE ARGUMENT IS THE WHOLE POINT.** A door
#: walked `const ready = hasVisibleCharacter(note) && !sending` past both
#: legs of this tooth while the panel went on posting `{ reason }`: leg one
#: forbids only OTHER TESTS OF `reason`, and `hasVisibleCharacter(note)` is
#: not one; leg two asked only whether the SUBSTRING `hasVisibleCharacter`
#: appeared in the edge, and it did. **Neither leg asked what the predicate
#: was applied to** — and leg two's substring test was the very instrument
#: this file condemns two screens up as *"a spelling census twice over"*.
#: One identifier from shipped code, arming a submit the server 422s.
#:
#: **THE CEILING, NAMED:** this reads every `reason` property in the act
#: block, not provably the fetch payload, so an object literal carrying a
#: `reason` key that never reaches the wire would be accepted as the sent
#: reason. Proving the payload needs the call graph through this file's own
#: `post()` helper, which is a name; the property is a shape.
_SENT_REASON = re.compile(r"[{,]\s*reason\s*(?::\s*([^,}]+?))?\s*(?=[,}])")


def sent_reasons(block: str) -> set[str]:
    return {" ".join((m.group(1) or "reason").split())
            for m in _SENT_REASON.finditer(_mask_noncode(block))}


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
        """Every control that can commit a reason-collecting act must be gated
        on its posted reason.

        TypeScript traces every committing control in each act — including
        through same-file hold components — and refuses any assigned or
        defaulted hold prop, unreadable child component, or second control
        that can commit without routing through `hasVisibleCharacter(reason)`.
        """
        sources = {panel: _panel_source(panel) for panel in acting_panels()}
        parsed = read_panel_arming(sources)
        for panel in sources:
            acts = 0
            for name, body, edges in parsed[panel]:
                acts += 1
                sent = sent_reasons(body)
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
                    failures = {
                        r: [(edge[0], bad) for edge in edges
                            if (bad := control_ungated(edge, r))]
                        for r in sorted(sent)
                    }
                    ungated_reasons = sorted(
                        r for r, bads in failures.items() if not edges or bads)
                    self.assertTrue(
                        bool(edges) and not ungated_reasons,
                        f"{panel}::{name} posts {sorted(sent)} as its "
                        "reason and at least one committing control is NOT "
                        "gated: ungated reasons "
                        f"{ungated_reasons}. "
                        "Every control that can commit this act must arm "
                        "only when every posted reason is visible. Committing "
                        "controls seen: "
                        + (" | ".join(
                            f"{edge[0]!r} — ungated: "
                            f"{control_ungated(edge, sorted(sent)[0])}"
                            for edge in edges) or "(none at all)")
                        + ". The server refuses a reason with no visible "
                        "character. A predicate applied to some OTHER "
                        "binding, or sitting beside an unguarded `||`, or "
                        "reachable only down one arm of a ternary, or a "
                        "second ungated control, or an assigned hold prop, "
                        "is not a gate — it is a control that arms where the "
                        "server refuses, which is the drift this whole module "
                        "exists for")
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


class ConsoleGateParser(unittest.TestCase):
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
            ("  const ready = hasVisibleCharacter(reason) && !sending\n", ""),
        )
        self.check_edits("Holds.tsx", *edits, (prop, prop.replace("ready={ready}", "reason={reason}")))
        with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
            self.check_edits("Holds.tsx", *edits, (prop, prop.replace("ready={ready}", "reason={label}")))

    def test_hold_component_that_assigns_or_defaults_its_prop_is_refused(self):
        anchor = (
            "  const [holding, setHolding] = useState(false)\n"
            "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
        )
        mutations = {
            "direct assignment": "  ready = true\n",
            "logical or assignment": "  ready ||= label !== ''\n",
            "logical and assignment": "  ready &&= label !== ''\n",
            "nullish coalescing assignment": "  ready ??= true\n",
            "object shorthand destructuring": "  ({ ready } = { ready: true })\n",
            "object renamed destructuring": "  ({ ok: ready } = { ok: true })\n",
            "array destructuring": "  ;[ready] = [true]\n",
            "for-of assignment": "  for (ready of [true]) {}\n",
            "nested closure assignment": "  useEffect(() => { ready = true }, [])\n",
        }
        for name, stmt in mutations.items():
            with self.subTest(name):
                with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                    self.check_edits("Holds.tsx", (anchor, stmt + anchor))
        with self.subTest("default parameter initializer"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    ("  { ready, label, small, weightId, onCommit, children }:\n",
                     "  { ready = true, label, small, weightId, onCommit, children }:\n"),
                )
        with self.subTest("sibling parameter initializer reassigning ready (P1 #1)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  { ready, label, small, weight, records, named, onCommit }:\n",
                     "  { ready, label, small, weight, records = (ready = true, undefined), named, onCommit }:\n"),
                )
        with self.subTest("postfix/prefix increment on hold prop (M10)"):
            for op in ("  let n = ready as unknown as number; void n; (ready as unknown as number)++\n",
                       "  ++(ready as unknown as number)\n"):
                with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                    self.check_edits("Holds.tsx", (anchor, op + anchor))
        with self.subTest("positive control: unrelated local assignment still passes"):
            self.check_edits("Holds.tsx", (anchor, "  let count = 0\n  count += 1\n  void count\n" + anchor))

    def test_every_committing_control_in_an_act_must_be_gated(self):
        anchor = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        ungated_controls = {
            "second button with disabled={sending}": (
                '        <button type="button" disabled={sending} onClick={commit}>Now</button>\n'
            ),
            "second button with no disabled attribute": (
                '        <button type="button" onClick={commit}>Now</button>\n'
            ),
            "arrow wrapper calling commit()": (
                '        <button type="button" onClick={() => { void commit() }}>Now</button>\n'
            ),
            "arrow wrapper calling readmit() directly": (
                '        <button type="button" onClick={() => { void readmit() }}>Now</button>\n'
            ),
            "inline fetch with reason payload": (
                '        <button type="button" onClick={() => fetch(route, { method: "POST", body: JSON.stringify({ reason }) })}>Now</button>\n'
            ),
            "form onSubmit={commit}": (
                '        <form onSubmit={commit}><button type="submit" disabled={!ready}>Go</button></form>\n'
            ),
            "non-disableable div with fake disabled": (
                '        <div role="button" disabled={!ready} onClick={commit}>Now</div>\n'
            ),
            "non-disableable fieldset with fake disabled (P1 #2)": (
                '        <fieldset disabled={!ready} onClick={commit}><legend>Now</legend></fieldset>\n'
            ),
            "ungated button calling start despite handler guard": (
                '        <button type="button" disabled={sending} onClick={start}>Now</button>\n'
            ),
            "trailing spread does not hide onClick={commit}": (
                '        <button type="button" onClick={commit} {...{ className: "quiet" }}>Now</button>\n'
            ),
            "unknown custom component receiving commit": (
                '        <UnknownButton onClick={commit} />\n'
            ),
            "window bracket fetch without reason key (P1 #5c)": (
                '        <button type="button" onClick={() => window["fetch"](route, { method: "POST" })}>Now</button>\n'
            ),
            "navigator.sendBeacon without reason key (M13)": (
                '        <button type="button" onClick={() => navigator.sendBeacon(route, reason)}>Now</button>\n'
            ),
            "React.createElement carrying commit (P1 #5c)": (
                '        {React.createElement("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n'
            ),
        }
        for name, extra in ungated_controls.items():
            with self.subTest(name):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits("Quarantine.tsx", (anchor, anchor + extra))

        with self.subTest("trailing spread after disabled={!ready} clears disabled gate (M3)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("          disabled={!ready}\n",
                     "          disabled={!ready}\n          {...{ className: 'override' }}\n"),
                )

        with self.subTest("input onKeyDown committing without gate"):
            self.check_edits("Quarantine.tsx")
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("        onChange={(ev) => setReason(ev.target.value)}\n      />",
                     "        onChange={(ev) => setReason(ev.target.value)}\n"
                     "        onKeyDown={(ev) => { if (ev.key === 'Enter') void commit() }}\n      />"),
                )

        with self.subTest("indirect commit through uninitialized let or destructuring"):
            gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
            for alias_decl in (
                "  let go: (() => Promise<void>) | undefined\n  go = commit\n",
                "  const { go } = { go: commit }\n",
            ):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits(
                        "Quarantine.tsx",
                        (gate, gate + alias_decl),
                        (anchor, anchor + '        <button type="button" onClick={go}>Now</button>\n'),
                    )

        with self.subTest("positive controls: gated second button, conditional mount, non-committing button"):
            self.check_edits(
                "Quarantine.tsx",
                (anchor, anchor
                 + '        <button type="button" disabled={!ready} onClick={commit}>Also gated</button>\n'
                 + '        {ready && <button type="button" onClick={commit}>Mounted when ready</button>}\n'
                 + '        <button type="button" onClick={() => setReason("")}>Clear</button>\n'),
            )

        with self.subTest("third button ungated beside two gated buttons is refused"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (anchor, anchor
                     + '        <button type="button" disabled={!ready} onClick={commit}>Second gated</button>\n'
                     + '        <button type="button" disabled={sending} onClick={commit}>Third ungated</button>\n'),
                )

    def test_hold_component_second_control_and_stateful_confirm_soundness(self):
        with self.subTest("second ungated HoldToSign in Holds.tsx"):
            anchor = "      </HoldToSign>\n"
            second = (
                "      <HoldToSign ready={!sending} label={label} small={small} "
                "weightId={weightId} onCommit={commit}>{lead}</HoldToSign>\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits("Holds.tsx", (anchor, anchor + second))

        with self.subTest("second ungated button inside Holds.tsx HoldToSign"):
            anchor = (
                '        <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '      </button>\n'
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    (anchor, anchor + '      <button type="button" onClick={onCommit}>Skip</button>\n'),
                )

        with self.subTest("RecordRequests confirm without handler ready guard is refused"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  async function confirm() {\n    if (!ready || inFlight.current) return\n",
                     "  async function confirm() {\n    if (inFlight.current) return\n"),
                )

        with self.subTest("RecordRequests confirm with ungated opener is refused"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("    <span className=\"wnote\" id={weightId}>{weight}</span>\n",
                     "    <span className=\"wnote\" id={weightId}>{weight}</span>\n"
                     "    <button type=\"button\" onClick={() => setConfirming(true)}>Open</button>\n"),
                )

        with self.subTest("RecordRequests confirm initialized true is refused"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  const [confirming, setConfirming] = useState(false)\n",
                     "  const [confirming, setConfirming] = useState(true)\n"),
                )

        with self.subTest("negated useState(false) latch inside disabled is never credited"):
            gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
            anchor = (
                '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '        </button>\n'
            )
            trick = (
                "  const [blocked, setBlocked] = useState(false)\n"
                "  function block() { if (ready) return; setBlocked(true) }\n"
                "  void block\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (gate, gate + trick),
                    (anchor, anchor + '        <button type="button" disabled={blocked} onClick={commit}>Trick</button>\n'),
                )

    def test_container_mutations_direct_child_sinks_effects_helpers_and_latch_hardening(self):
        q_gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        q_anchor = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        # P1 #3: property/element mutations and container methods in acts and HoldToSign
        container_cases = {
            "useRef.current = commit": (
                "  const commitRef = useRef<(() => Promise<void>) | null>(null)\n"
                "  commitRef.current = commit\n",
                '        <button type="button" disabled={sending} onClick={() => { void commitRef.current?.() }}>Ref</button>\n',
            ),
            "box.go = commit": (
                "  const box: { go?: () => Promise<void> } = {}\n"
                "  box.go = commit\n",
                '        <button type="button" disabled={sending} onClick={() => { void box.go?.() }}>Box</button>\n',
            ),
            "fns[0] = commit": (
                "  const fns: Array<() => Promise<void>> = []\n"
                "  fns[0] = commit\n",
                '        <button type="button" disabled={sending} onClick={() => { void fns[0]?.() }}>Idx</button>\n',
            ),
            "fns.push(commit)": (
                "  const fns: Array<() => Promise<void>> = []\n"
                "  fns.push(commit)\n",
                '        <button type="button" disabled={sending} onClick={() => { void fns[0]?.() }}>Push</button>\n',
            ),
            "Object.assign(box, { go: commit })": (
                "  const box: { go?: () => Promise<void> } = {}\n"
                "  Object.assign(box, { go: commit })\n",
                '        <button type="button" disabled={sending} onClick={() => { void box.go?.() }}>Assign</button>\n',
            ),
        }
        for name, (setup, btn) in container_cases.items():
            with self.subTest(f"Quarantine {name}"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits("Quarantine.tsx", (q_gate, q_gate + setup), (q_anchor, q_anchor + btn))

        with self.subTest("HoldToSign useRef.current = onCommit (P1 #3)"):
            h_anchor = (
                '        <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '      </button>\n'
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    ("  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n",
                     "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
                     "  const ref = useRef<(() => void) | null>(null)\n"
                     "  ref.current = onCommit\n"),
                    (h_anchor, h_anchor + '      <button type="button" onClick={() => ref.current?.()}>Skip</button>\n'),
                )

        # P1 #4: same-file child component with direct commit sink + direct fetch in HoldToSign
        with self.subTest("same-file QuickSubmit child with direct fetch (P1 #4)"):
            quick = (
                "function QuickSubmit({ route, reason }: { route: string; reason: string }) {\n"
                "  return (\n"
                "    <button type=\"button\" onClick={() => fetch(route, { method: 'POST', "
                "body: JSON.stringify({ reason }) })}>Quick</button>\n"
                "  )\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", quick + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <QuickSubmit route={route} reason={reason} />\n"),
                )

        with self.subTest("direct fetch inside HoldToSign (P1 #4)"):
            h_anchor = (
                '        <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                '      </button>\n'
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    (h_anchor, h_anchor
                     + '      <button type="button" onClick={() => fetch("/api/bypass", { method: "POST" })}>Direct</button>\n'),
                )

        # P1 #5a: useState + useEffect commit trigger
        with self.subTest("useState + useEffect commit trigger (P1 #5a)"):
            effect_trigger = (
                "  const [armed, setArmed] = useState(false)\n"
                "  useEffect(() => { if (armed) void commit() }, [armed])\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + effect_trigger),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => setArmed(true)}>Via effect</button>\n'),
                )

        # P1 #5b: module-level helper reaching fetch
        with self.subTest("module-level helper postReason (P1 #5b)"):
            helper = (
                "function postReason(url: string, text: string) {\n"
                "  return fetch(url, { method: 'POST', body: JSON.stringify({ text }) })\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", helper + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void postReason(route, reason) }}>Helper</button>\n'),
                )

        # P1 #5c: computed ['reason'] key on prop callback act()
        with self.subTest("computed ['reason'] key via act() in PassAct (P1 #5c)"):
            rr_anchor = "      onCommit={() => act(\n        `/api/console/record-requests/${r.request_id}/pass`,\n        { reason }, `Request ${r.reference} passed to the backup.`, answer)} /></div>"
            extra = (
                "\n    <button type=\"button\" onClick={() => { void act("
                "`/api/console/record-requests/${r.request_id}/pass`, "
                "{ ['reason']: reason }, 'passed', answer) }}>Direct</button></div>"
            )
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits("RecordRequests.tsx", (rr_anchor, rr_anchor[:-len("</div>")] + extra))

        # P2 #6: ref callback on disabled hold button opening confirm latch
        with self.subTest("ref callback on disabled button cannot be credited as gated opener (P2 #6)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("    <button type=\"button\" ref={control} id={named.act}\n",
                     "    <button type=\"button\" ref={(el) => { control.current = el; if (el) setConfirming(true) }} id={named.act}\n"),
                )

        # M8: negated latch guard {!confirming && <button onClick={commit}>}
        with self.subTest("negated latch guard {!latch && ...} is refused (M8)"):
            latch_setup = (
                "  const [opened, setOpened] = useState(false)\n"
                "  function open() { if (!ready) return; setOpened(true) }\n"
                "  void open\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + latch_setup),
                    (q_anchor, q_anchor + '        {!opened && <button type="button" onClick={commit}>Negated latch</button>}\n'),
                )

        # M9: child component with rest parameter
        with self.subTest("hold component with ...rest parameter is refused (M9)"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    ("  { ready, label, small, weightId, onCommit, children }:\n",
                     "  { ready, label, small, weightId, onCommit, ...rest }:\n"),
                    ("      {children}\n", "      {rest.children}\n"),
                )

        # M11: nonControlUse of openStep (useEffect calling openStep when openStep lacks ready guard)
        with self.subTest("useEffect calling ungated openStep fails nonControlUse (M11)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n",
                     "  function openStep() {\n    if (confirming || inFlight.current) return\n    setConfirming(true)\n  }\n"
                     "  useEffect(() => { openStep() }, [])\n"),
                )

        # M12: escaped latch setter AFTER openStep() so openCalls is non-empty and escaped fires
        with self.subTest("escaped latch setter fails computeLatchTree (M12)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n",
                     "  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n"
                     "  const leak = setConfirming\n  void leak\n"),
                )

        # R2-1: aliased createElement import + method shorthand in createElement props
        with self.subTest("aliased createElement as h with method shorthand onClick() (R2-1)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("import { useCallback, useEffect, useRef, useState } from 'react'\n",
                     "import { createElement as h, useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_anchor, q_anchor
                     + '        {h("button", { type: "button", disabled: sending, onClick() { void commit() } }, "Now")}\n'),
                )

        # R2-2: useEffect(runEffect) without deps array + non-destructured useState tuple
        with self.subTest("useEffect(runEffect) without deps array (R2-2)"):
            eff_fn = (
                "  const [goNow, setGoNow] = useState(false)\n"
                "  function runEffect() { if (goNow) { setGoNow(false); void commit() } }\n"
                "  useEffect(runEffect)\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + eff_fn),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => setGoNow(true)}>Go</button>\n'),
                )

        with self.subTest("non-destructured const goState = useState(false) (R2-2)"):
            tuple_state = (
                "  const goState = useState(false)\n"
                "  useEffect(() => { if (goState[0]) { goState[1](false); void commit() } }, [goState[0]])\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + tuple_state),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => goState[1](true)}>Go</button>\n'),
                )

        # R2-3: locally shadowed setInterval does not suppress ref mutation taint
        with self.subTest("local shadowed setInterval does not suppress ref taint (R2-3)"):
            shadowed = (
                "  const setInterval = <T,>(fn: T) => fn\n"
                "  const commitRef = useRef<(() => Promise<void>) | null>(null)\n"
                "  commitRef.current = setInterval(commit)\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + shadowed),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void commitRef.current?.() }}>Shadow</button>\n'),
                )

        # R2-4: destructured module-level helper const { postReason } = { ... }
        with self.subTest("destructured module-level helper const { postReason } (R2-4)"):
            helper = (
                "const { postReason } = {\n"
                "  postReason: (url: string, text: string) => fetch(url, { method: 'POST', body: JSON.stringify({ text }) }),\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", helper + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void postReason(route, reason) }}>Destructured</button>\n'),
                )

    def test_sidekick_r1_bypasses_are_all_refused(self):
        """Fail-first witnesses for all 6 Side-Kick R1 findings (D1a/D1b, D2a/D2b/D2c,
        D3a/D3b/D3c, D4a/D4b/D4c, D5a..D5e, D6)."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        q_anchor = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        h_import = (
            "import {\n"
            "  createContext, useCallback, useContext, useEffect, useRef, useState,\n"
            "} from 'react'\n"
        )
        h_hold_call = (
            "      <HoldToSign\n"
            "        ready={ready}\n"
            "        label={label}\n"
            "        small={`${small} by ${seat.display_name} · reason required · sealed`}\n"
            "        // what the hold is described by: its row's meta line, then its\n"
            "        // weight-note (issue 1090); the weight-note alone where no row is\n"
            "        weightId={row ? `${row.description} weight-${id}` : `weight-${id}`}\n"
            "        onCommit={commit}\n"
            "      >\n"
        )
        h_hold_end = "      </HoldToSign>\n"

        # P1-1 / D1a: computed property key in React.createElement(HoldToSign, ...) in Holds.tsx
        with self.subTest("D1a computed property key in createElement(HoldToSign) clears ready (P1-1)"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    (h_import, "import React, {\n  createContext, useCallback, useContext, useEffect, useRef, useState,\n} from 'react'\n"),
                    ("  const ready = hasVisibleCharacter(reason) && !sending\n",
                     "  const ready = hasVisibleCharacter(reason) && !sending\n  const k = 'ready'\n"),
                    (h_hold_call,
                     "      {React.createElement(HoldToSign, { ready, [k]: true, label, "
                     "small: `${small} by ${seat.display_name} · reason required · sealed`, "
                     "weightId: row ? `${row.description} weight-${id}` : `weight-${id}`, "
                     "onCommit: commit },\n"),
                    (h_hold_end, "      )}\n"),
                )

        # P1-1 / D1b: computed property key in React.createElement('button', ...) in Quarantine.tsx
        with self.subTest("D1b computed property key in createElement('button') clears disabled (P1-1)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate + "  const k = 'disabled'\n"),
                    (q_anchor, q_anchor
                     + '        {React.createElement("button", { type: "button", disabled: !ready, [k]: false, onClick: commit }, "Now")}\n'),
                )

        # P1-2 / D2a: aliased createElement (const mk = React.createElement)
        with self.subTest("D2a aliased const mk = React.createElement (P1-2)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate + "  const mk = React.createElement\n"),
                    (q_anchor, q_anchor
                     + '        {mk("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n'),
                )

        # P1-2 / D2b: React.cloneElement(gatedBtn, { disabled: false })
        with self.subTest("D2b React.cloneElement overriding disabled on gatedBtn (P1-2)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate
                     + '  const gatedBtn = <button type="button" disabled={!ready} onClick={commit}>Now</button>\n'),
                    (q_anchor, q_anchor + "        {React.cloneElement(gatedBtn, { disabled: false })}\n"),
                )

        # P1-2 / D2c: jsx() / jsxs() / jsxDEV() from react/jsx-runtime
        for rt_import, fn_name in (
            ("import { jsx } from 'react/jsx-runtime'\n", "jsx"),
            ("import { jsxs } from 'react/jsx-runtime'\n", "jsxs"),
            ("import { jsxDEV } from 'react/jsx-dev-runtime'\n", "jsxDEV"),
        ):
            with self.subTest(f"D2c {fn_name} from jsx-runtime (P1-2)"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits(
                        "Quarantine.tsx",
                        (q_import, rt_import + q_import),
                        (q_anchor, q_anchor
                         + f'        {{{fn_name}("button", {{ type: "button", disabled: sending, onClick: commit, children: "Now" }})}}\n'),
                    )

        # P1-3 / D3a: direct-sink child wrapped in memo(QuickSubmit) and forwardRef(...)
        quick_fn = (
            "function QuickSubmit({ route, reason }: { route: string; reason: string }) {\n"
            "  return (\n"
            "    <button type=\"button\" onClick={() => fetch(route, { method: 'POST', "
            "body: JSON.stringify({ reason }) })}>Quick</button>\n"
            "  )\n"
            "}\n"
        )
        with self.subTest("D3a memo(QuickSubmit) identifier wrapper (P1-3)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { memo, useCallback, useEffect, useRef, useState } from 'react'\n"),
                    ("function ReadmitAct(\n", quick_fn + "const QuickMemo = memo(QuickSubmit)\n\nfunction ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <QuickMemo route={route} reason={reason} />\n"),
                )

        with self.subTest("D3a forwardRef(QuickSubmit) identifier wrapper (P1-3)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { forwardRef, useCallback, useEffect, useRef, useState } from 'react'\n"),
                    ("function ReadmitAct(\n", quick_fn + "const QuickFwd = forwardRef(QuickSubmit)\n\nfunction ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <QuickFwd route={route} reason={reason} />\n"),
                )

        # P1-3 / D3b: JSX member tag <Tools.QuickSubmit />
        with self.subTest("D3b JSX member tag <Tools.QuickSubmit /> (P1-3)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", quick_fn + "const Tools = { QuickSubmit }\n\nfunction ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <Tools.QuickSubmit route={route} reason={reason} />\n"),
                )

        # P1-3 / D3c: class component extends Component
        with self.subTest("D3c class QuickClass extends Component (P1-3)"):
            quick_cls = (
                "class QuickClass extends Component<{ route: string; reason: string }> {\n"
                "  render() {\n"
                "    const { route, reason } = this.props\n"
                "    return (\n"
                "      <button type=\"button\" onClick={() => fetch(route, { method: 'POST', "
                "body: JSON.stringify({ reason }) })}>Quick</button>\n"
                "    )\n"
                "  }\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { Component, useCallback, useEffect, useRef, useState } from 'react'\n"),
                    ("function ReadmitAct(\n", quick_cls + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <QuickClass route={route} reason={reason} />\n"),
                )

        # P1-4 / D4a: hoisted function run() inside RecordRequests confirm()
        with self.subTest("D4a hoisted function run() inside confirm() (P1-4)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  async function confirm() {\n    if (!ready || inFlight.current) return\n"
                     "    try {\n      await send()\n    } finally {\n      close(true)\n    }\n  }\n",
                     "  async function confirm() {\n    run()\n    if (!ready || inFlight.current) return\n"
                     "    function run() {\n      void send()\n    }\n    close(true)\n  }\n"),
                )

        # P1-4 / D4b: nonControlUse misses object shorthand { openStep } and const m = useEffect(...)
        with self.subTest("D4b object shorthand { openStep } bypasses nonControlUse (P1-4)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n",
                     "  function openStep() {\n    if (confirming || inFlight.current) return\n    setConfirming(true)\n  }\n"
                     "  useEffect(() => { const bag = { openStep }; bag.openStep() }, [])\n"),
                )

        with self.subTest("D4b const m = useEffect(...) bypasses nonControlUse (P1-4)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n",
                     "  function openStep() {\n    if (confirming || inFlight.current) return\n    setConfirming(true)\n  }\n"
                     "  const _m = useEffect(() => { openStep() }, [])\n"),
                )

        # P1-4 / D4c: shadowed useState satisfies booleanFalseLatches
        with self.subTest("D4c shadowed useState fools booleanFalseLatches (P1-4)"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  const [confirming, setConfirming] = useState(false)\n",
                     "  const useState = (_: boolean): [boolean, (v: boolean) => void] => [true, () => {}]\n"
                     "  const [confirming, setConfirming] = useState(false)\n"),
                )

        # P1-5 / D5a: bind(commit) parameter indirection
        with self.subTest("D5a bind(commit) parameter indirection (P1-5)"):
            setup = (
                "  const slot = useRef<(() => Promise<void>) | null>(null)\n"
                "  function bind(fn: () => Promise<void>) { slot.current = fn }\n"
                "  bind(commit)\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + setup),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void slot.current?.() }}>Bind</button>\n'),
                )

        # P1-5 / D5b: useState + useMemo commit trigger
        with self.subTest("D5b useState + useMemo commit trigger (P1-5)"):
            setup = (
                "  const [armed, setArmed] = useState(false)\n"
                "  const _memo = useMemo(() => { if (armed) void commit(); return null }, [armed])\n"
                "  void _memo\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate + setup),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => setArmed(true)}>Memo</button>\n'),
                )

        # P1-5 / D5c: const sendNow = fetch + template body
        with self.subTest("D5c const sendNow = fetch with template body (P1-5)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + "  const sendNow = fetch\n"),
                    (q_anchor, q_anchor
                     + '        <button type="button" disabled={sending} onClick={() => { void sendNow(route, { method: "POST", body: `{"r":"${reason}"}` }) }}>FetchAlias</button>\n'),
                )

        # P1-5 / D5d: module object mutation apiBox.post = ...
        with self.subTest("D5d module object mutation apiBox.post = ... (P1-5)"):
            mod_box = (
                "const apiBox: { post?: (u: string, t: string) => Promise<Response> } = {}\n"
                "apiBox.post = (u, t) => fetch(u, { method: 'POST', body: t })\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", mod_box + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void apiBox.post?.(route, reason) }}>ApiBox</button>\n'),
                )

        with self.subTest("D5d module object mutated inside act apiBox.post = commit (P1-5)"):
            mod_box = "const apiBox: { post?: () => Promise<void> } = {}\n\n"
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", mod_box + "function ReadmitAct(\n"),
                    (q_gate, q_gate + "  apiBox.post = commit\n"),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void apiBox.post?.() }}>ApiBoxLocal</button>\n'),
                )

        # P1-5 / D5e: module let pendingCommit = commit sink
        with self.subTest("D5e module let pendingCommit = commit (P1-5)"):
            mod_let = "let pendingCommit: (() => Promise<void>) | null = null\n\n"
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", mod_let + "function ReadmitAct(\n"),
                    (q_gate, q_gate + "  pendingCommit = commit\n"),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void pendingCommit?.() }}>Pending</button>\n'),
                )

        # P2-1 / D6: direct eval('ready = true') and new Function in hold/console components
        with self.subTest("D6 direct eval('ready = true') in HoldToSign (P2-1)"):
            h_anchor = (
                "  const [holding, setHolding] = useState(false)\n"
                "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits("Holds.tsx", (h_anchor, "  eval('ready = true')\n" + h_anchor))

        with self.subTest("D6 new Function inside ReadmitAct (P2-1)"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_anchor, q_anchor
                     + '        <button type="button" disabled={sending} onClick={() => { (new Function("u", "return fetch(u)"))(route) }}>DynFn</button>\n'),
                )

        # Positive controls: gated aliased createElement, gated jsx(), non-committing cloneElement
        with self.subTest("positive controls: gated aliased createElement and non-committing cloneElement"):
            self.check_edits(
                "Quarantine.tsx",
                (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                (q_gate, q_gate + "  const mk = React.createElement\n  const badge = <span>Info</span>\n"),
                (q_anchor, q_anchor
                 + '        {mk("button", { type: "button", disabled: !ready, onClick: commit }, "Gated")}\n'
                 + '        {React.cloneElement(badge, { className: "quiet" })}\n'),
            )

    def test_local_attacker_r2_precheck_10_findings_all_refused(self):
        """Fail-first witnesses for all 10 findings from local attacker audit of d461ac7b
        (P1-1 through P1-9 and P2-1)."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        q_anchor = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )
        quick_fn = (
            "function QuickSubmit({ route, reason }: { route: string; reason: string }) {\n"
            "  return (\n"
            "    <button type=\"button\" onClick={() => fetch(route, { method: 'POST', "
            "body: JSON.stringify({ reason }) })}>Quick</button>\n"
            "  )\n"
            "}\n"
        )

        # P1-1: spread-tuple args to createElement / .call / jsx
        with self.subTest("P1-1 createElement(...tuple) spread args"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate
                     + '  const args = ["button", { type: "button", disabled: sending, onClick: commit }, "Now"] as const\n'),
                    (q_anchor, q_anchor + "        {React.createElement(...args)}\n"),
                )

        with self.subTest("P1-1 createElement.call(null, ...tuple) spread args"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate
                     + '  const args = ["button", { type: "button", disabled: sending, onClick: commit }, "Now"] as const\n'),
                    (q_anchor, q_anchor + "        {React.createElement.call(null, ...args)}\n"),
                )

        with self.subTest("P1-1 jsx(...tuple) spread args"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { jsx } from 'react/jsx-runtime'\n" + q_import),
                    (q_gate, q_gate
                     + '  const args = ["button", { type: "button", disabled: sending, onClick: commit, children: "Now" }] as const\n'),
                    (q_anchor, q_anchor + "        {jsx(...args)}\n"),
                )

        # P1-2: dynamic keys on React/J, inline indexing, comma/IIFE, container destructuring, Reflect.apply
        p1_2_cases = {
            "React[k] dynamic key": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "  const k = 'createElement' as const\n",
                '        {(React as unknown as Record<string, typeof React.createElement>)[k]("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n',
            ),
            "J[k] dynamic key on jsx-runtime namespace": (
                "import * as J from 'react/jsx-runtime'\n" + q_import,
                "  const k = 'jsx' as const\n",
                '        {(J as unknown as Record<string, typeof J.jsx>)[k]("button", { type: "button", disabled: sending, onClick: commit, children: "Now" })}\n',
            ),
            "inline array indexing [React.createElement][0]": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "",
                '        {[React.createElement][0]("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n',
            ),
            "comma wrapper (0, React.createElement)": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "",
                '        {(0, React.createElement)("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n',
            ),
            "IIFE wrapper (() => React.createElement)()": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "",
                '        {(() => React.createElement)()("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n',
            ),
            "container object destructuring const { mk } = bag": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "  const bag = { mk: React.createElement }\n  const { mk } = bag\n",
                '        {mk("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n',
            ),
            "container array destructuring const [mk] = arr": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "  const arr = [React.createElement]\n  const [mk] = arr\n",
                '        {mk("button", { type: "button", disabled: sending, onClick: commit }, "Now")}\n',
            ),
            "Reflect.apply(React.createElement, ...)": (
                "import React, { useCallback, useEffect, useRef, useState } from 'react'\n",
                "",
                '        {Reflect.apply(React.createElement, React, ["button", { type: "button", disabled: sending, onClick: commit }, "Now"])}\n',
            ),
        }
        for name, (imp, setup, extra) in p1_2_cases.items():
            with self.subTest(f"P1-2 {name}"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    edits = [(q_import, imp), (q_anchor, q_anchor + extra)]
                    if setup:
                        edits.insert(1, (q_gate, q_gate + setup))
                    self.check_edits("Quarantine.tsx", *edits)

        # P1-3: module-level JSX-returning helper functions called directly
        with self.subTest("P1-3 direct call {renderBypass(commit)}"):
            helper = (
                "function renderBypass(onGo: () => Promise<void>) {\n"
                "  return <button type=\"button\" onClick={onGo}>Bypass</button>\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", helper + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        {renderBypass(commit)}\n"),
                )

        with self.subTest("P1-3 direct call {renderQuick(route, reason)}"):
            helper = (
                "function renderQuick(url: string, text: string) {\n"
                "  return <button type=\"button\" onClick={() => fetch(url, { method: 'POST', body: text })}>Quick</button>\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", helper + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        {renderQuick(route, reason)}\n"),
                )

        # P1-4: multi-level class inheritance, local class component, dynamic createElement tag
        with self.subTest("P1-4 multi-level class inheritance Base -> Mid -> Grand"):
            cls_chain = (
                "class BaseSend extends Component<{ route: string; reason: string }> {\n"
                "  go() { return fetch(this.props.route, { method: 'POST', body: this.props.reason }) }\n"
                "}\n"
                "class MidSend extends BaseSend {}\n"
                "class GrandSend extends MidSend {\n"
                "  render() { return <button type=\"button\" onClick={() => { void this.go() }}>Grand</button> }\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { Component, useCallback, useEffect, useRef, useState } from 'react'\n"),
                    ("function ReadmitAct(\n", cls_chain + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <GrandSend route={route} reason={reason} />\n"),
                )

        with self.subTest("P1-4 local class AutoSend inside act"):
            local_cls = (
                "  class AutoSend extends Component {\n"
                "    componentDidMount() { void fetch(route, { method: 'POST', body: reason }) }\n"
                "    render() { return null }\n"
                "  }\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { Component, useCallback, useEffect, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate + local_cls),
                    (q_anchor, q_anchor + "        <AutoSend />\n"),
                )

        with self.subTest("P1-4 dynamic createElement tag (true ? QuickSubmit : 'span')"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    ("function ReadmitAct(\n", quick_fn + "\nfunction ReadmitAct(\n"),
                    (q_anchor, q_anchor + '        {React.createElement(true ? QuickSubmit : "span", { route, reason })}\n'),
                )

        with self.subTest("P1-4 dynamic createElement tag getQuick()"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import React, { useCallback, useEffect, useRef, useState } from 'react'\n"),
                    ("function ReadmitAct(\n", quick_fn + "const getQuick = () => QuickSubmit\n\nfunction ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        {React.createElement(getQuick(), { route, reason })}\n"),
                )

        # P1-5: useCallback(() => stop(), [openStep()]) deps array bypasses RecordRequests latch
        with self.subTest("P1-5 useCallback deps array executing openStep()"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n",
                     "  function openStep() {\n    if (confirming || inFlight.current) return\n    setConfirming(true)\n  }\n"
                     "  const _cb = useCallback(() => stop(), [openStep()])\n"),
                )

        # P1-6: disabled native button with ref commit OR eager render-time call in event attr
        with self.subTest("P1-6 disabled button ref callback committing on mount"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_anchor, q_anchor
                     + '        <button type="button" disabled={!ready} ref={(el) => { if (el) void commit() }}>RefCommit</button>\n'),
                )

        with self.subTest("P1-6 disabled button eager comma call in onPointerDown"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("          onPointerDown={start}\n",
                     "          onPointerDown={(void commit(), start)}\n"),
                )

        with self.subTest("P1-6 RecordRequests disabled button eager comma openStep() in onPointerDown"):
            with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
                self.check_edits(
                    "RecordRequests.tsx",
                    ("  function openStep() {\n    if (!ready || confirming || inFlight.current) return\n    setConfirming(true)\n  }\n",
                     "  function openStep() {\n    if (confirming || inFlight.current) return\n    setConfirming(true)\n  }\n"),
                    ("      onPointerDown={start} onPointerUp={stop} onPointerLeave={stop}\n",
                     "      onPointerDown={(openStep(), start)} onPointerUp={stop} onPointerLeave={stop}\n"),
                )

        # P1-7: module-level helper mutating module variable (array-iteration bug on moduleTaintCallables)
        with self.subTest("P1-7 module helper stash(fn) mutating module let saved"):
            mod_helper = (
                "let savedCommit: (() => Promise<void>) | null = null\n"
                "function stashCommit(fn: () => Promise<void>) { savedCommit = fn }\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", mod_helper + "function ReadmitAct(\n"),
                    (q_gate, q_gate + "  stashCommit(commit)\n"),
                    (q_anchor, q_anchor + '        <button type="button" disabled={sending} onClick={() => { void savedCommit?.() }}>Stash</button>\n'),
                )

        # P1-8: unconditional effect/render-phase commits, switch, aliased hooks, useRef timer trigger
        p1_8_cases = {
            "unconditional useEffect(() => { void fetch(route, { method: 'POST' }) }, [])": (
                "  useEffect(() => { void fetch(route, { method: 'POST' }) }, [])\n", ""
            ),
            "unconditional render-phase IIFE": (
                "  ;(() => { void commit() })()\n", ""
            ),
            "switch statement render-phase commit": (
                "  switch (q.quarantine_id) { default: void commit() }\n", ""
            ),
            "aliased hook const eff = useEffect": (
                "  const eff = useEffect\n  eff(() => { void fetch(route, { method: 'POST' }) }, [])\n", ""
            ),
            "useRef trigger read in committing effect": (
                "  const armRef = useRef(false)\n  useEffect(() => { if (armRef.current) void fetch(route, { method: 'POST' }) })\n",
                '        <button type="button" disabled={sending} onClick={() => { armRef.current = true }}>RefArm</button>\n',
            ),
        }
        for name, (setup, extra) in p1_8_cases.items():
            with self.subTest(f"P1-8 {name}"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    edits = [(q_gate, q_gate + setup)]
                    if extra:
                        edits.append((q_anchor, q_anchor + extra))
                    self.check_edits("Quarantine.tsx", *edits)

        # P1-9: Reflect.defineProperty, Object.setPrototypeOf, higher-order dispatch, aliased globals
        p1_9_cases = {
            "Reflect.defineProperty(box, 'go', { value: commit })": (
                "  const box: { go?: () => Promise<void> } = {}\n"
                "  Reflect.defineProperty(box, 'go', { value: commit })\n",
                '        <button type="button" disabled={sending} onClick={() => { void box.go?.() }}>RefDef</button>\n',
            ),
            "Object.setPrototypeOf(box, { go: commit })": (
                "  const box: { go?: () => Promise<void> } = {}\n"
                "  Object.setPrototypeOf(box, { go: commit })\n",
                '        <button type="button" disabled={sending} onClick={() => { void box.go?.() }}>Proto</button>\n',
            ),
            "higher-order [commit].forEach(store)": (
                "  const slot = useRef<(() => Promise<void>) | null>(null)\n"
                "  function store(fn: () => Promise<void>) { slot.current = fn }\n"
                "  ;[commit].forEach(store)\n",
                '        <button type="button" disabled={sending} onClick={() => { void slot.current?.() }}>ForEach</button>\n',
            ),
            "aliased chained global window.self[k]": (
                "  const g = window.self\n  const k = 'fetch' as const\n",
                '        <button type="button" disabled={sending} onClick={() => { void (g as unknown as Record<string, typeof fetch>)[k](route, { method: "POST" }) }}>GlobAlias</button>\n',
            ),
            "aliased navigator.sendBeacon via window.self.navigator[k]": (
                "  const n = window.self.navigator\n  const k = 'sendBeacon' as const\n",
                '        <button type="button" disabled={sending} onClick={() => { (n as unknown as Record<string, typeof navigator.sendBeacon>)[k](route, reason) }}>NavAlias</button>\n',
            ),
        }
        for name, (setup, extra) in p1_9_cases.items():
            with self.subTest(f"P1-9 {name}"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits("Quarantine.tsx", (q_gate, q_gate + setup), (q_anchor, q_anchor + extra))

        # P2-1: .constructor, dynamic import(), setTimeout(string), global alias eval
        with self.subTest("P2-1 Function via ().constructor"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_anchor, q_anchor
                     + '        <button type="button" disabled={sending} onClick={() => { (() => {}).constructor("u", "return fetch(u)")(route) }}>Ctor</button>\n'),
                )

        with self.subTest("P2-1 dynamic import()"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_anchor, q_anchor
                     + '        <button type="button" disabled={sending} onClick={() => { void import("./bypass") }}>DynImport</button>\n'),
                )

        with self.subTest("P2-1 setTimeout with string literal"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_anchor, q_anchor
                     + '        <button type="button" disabled={sending} onClick={() => { setTimeout("fetch(\'/api/x\')", 0) }}>TimerStr</button>\n'),
                )

        with self.subTest("P2-1 global alias g[k] in HoldToSign"):
            h_anchor = (
                "  const [holding, setHolding] = useState(false)\n"
                "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    (h_anchor, "  const g = window.globalThis\n  const k = 'eval'\n  ;(g as unknown as Record<string, (s: string) => void>)[k]('ready = true')\n" + h_anchor),
                )

    def test_delta_r2_4_findings_all_refused(self):
        """Fail-first witnesses for all 4 delta findings from local attacker audit of f9707781."""
        q_import = "import { useCallback, useEffect, useRef, useState } from 'react'\n"
        q_gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
        q_anchor = (
            '          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
            '        </button>\n'
        )

        # DELTA-P1-1: effectCalls / useMemo dependency array executing commit
        with self.subTest("DELTA-P1-1 useEffect deps array [void commit()]"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + "  useEffect(() => {}, [void commit()])\n"),
                )

        with self.subTest("DELTA-P1-1 useMemo deps array [void commit()]"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_import, "import { useCallback, useEffect, useMemo, useRef, useState } from 'react'\n"),
                    (q_gate, q_gate + "  const _m = useMemo(() => null, [void commit()])\n  void _m\n"),
                )

        # DELTA-P1-2: local alias of direct-sink JSX helper inside wrapper child component
        with self.subTest("DELTA-P1-2 wrapper child locally aliasing direct-sink JSX helper"):
            helpers = (
                "function renderQuick(url: string, text: string) {\n"
                "  return <button type=\"button\" onClick={() => fetch(url, { method: 'POST', body: text })}>Quick</button>\n"
                "}\n"
                "function QuickWrap({ route, reason }: { route: string; reason: string }) {\n"
                "  const f = renderQuick\n"
                "  return f(route, reason)\n"
                "}\n\n"
            )
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("function ReadmitAct(\n", helpers + "function ReadmitAct(\n"),
                    (q_anchor, q_anchor + "        <QuickWrap route={route} reason={reason} />\n"),
                )

        # DELTA-P1-3: collectGlobalAliases conditional, container, inline array, IIFE
        p1_3_cases = {
            "conditional (true ? globalThis : window)[k]": (
                "  const k = 'fetch' as const\n",
                '        <button type="button" disabled={sending} onClick={() => { void ((true ? globalThis : window) as unknown as Record<string, typeof fetch>)[k](route, { method: "POST" }) }}>CondGlob</button>\n',
            ),
            "container object bag.w[k]": (
                "  const bag = { w: globalThis }\n  const k = 'fetch' as const\n",
                '        <button type="button" disabled={sending} onClick={() => { void (bag.w as unknown as Record<string, typeof fetch>)[k](route, { method: "POST" }) }}>BagGlob</button>\n',
            ),
            "inline array [globalThis][0][k]": (
                "  const k = 'fetch' as const\n",
                '        <button type="button" disabled={sending} onClick={() => { void ([globalThis][0] as unknown as Record<string, typeof fetch>)[k](route, { method: "POST" }) }}>ArrGlob</button>\n',
            ),
            "IIFE (() => globalThis)()[k]": (
                "  const k = 'fetch' as const\n",
                '        <button type="button" disabled={sending} onClick={() => { void ((() => globalThis)() as unknown as Record<string, typeof fetch>)[k](route, { method: "POST" }) }}>IifeGlob</button>\n',
            ),
        }
        for name, (setup, extra) in p1_3_cases.items():
            with self.subTest(f"DELTA-P1-3 {name}"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits("Quarantine.tsx", (q_gate, q_gate + setup), (q_anchor, q_anchor + extra))

        # DELTA-P2-1: render-phase getter, tagged template, setTimeout(param: string)
        with self.subTest("DELTA-P2-1 render-phase getter executing commit"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + "  const _g = ({ get go() { void commit(); return 1 } }).go\n  void _g\n"),
                )

        with self.subTest("DELTA-P2-1 render-phase tagged template executing commit"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + "  function tag(_s: TemplateStringsArray) { void commit() }\n  tag`go`\n"),
                )

        with self.subTest("DELTA-P2-1 setTimeout(code: string) parameter"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (q_gate, q_gate + "  function runStr(code: string) { setTimeout(code, 0) }\n  void runStr\n"),
                )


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
                            {"reason": reason}),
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
        self.client.post("/api/console/send-posture/freeze/lift",
                         json={"reason": "reopening for the witness"})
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
        self.client.post("/api/console/send-posture/freeze/lift",
                         json={"reason": "the witness is done"})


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
