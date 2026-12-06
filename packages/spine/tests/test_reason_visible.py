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

function reactMemo(node, symbolAt) {
  if (namedImport(node, symbolAt, 'react', 'memo')) return true
  if (!ts.isPropertyAccessExpression(node) || node.name.text !== 'memo') return false
  const declarations = symbolAt(node.expression)?.declarations
  if (declarations?.length !== 1) return false
  const declaration = declarations[0]
  const clause = ts.isNamespaceImport(declaration) ? declaration.parent : declaration
  return ts.isImportClause(clause) && !clause.isTypeOnly && clause.parent.moduleSpecifier.text === 'react'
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

function isCreateElementCall(node, symbolAt) {
  if (!ts.isCallExpression(node) || !node.arguments.length) return false
  const callee = unwrapExpr(node.expression)
  if (ts.isIdentifier(callee)) {
    return callee.text === 'createElement'
      || namedImport(callee, symbolAt, 'react', 'createElement')
  }
  if (ts.isPropertyAccessExpression(callee) && callee.name.text === 'createElement') return true
  if (ts.isElementAccessExpression(callee)
      && staticStringValue(callee.argumentExpression) === 'createElement') return true
  return false
}

function jsxControls(component, symbolAt) {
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
        }
      }
      const isNative = ts.isIdentifier(node.tagName) && /^[a-z]/.test(node.tagName.text)
      controls.push({
        node,
        tag: node.tagName,
        tagText: node.tagName.getText(),
        isNative,
        attributes,
        allAttrExprs,
        spreadExprs,
        renderGuards: guards.slice(),
        inNestedFn,
      })
    } else if (isCreateElementCall(node, symbolAt)) {
      const tagArg = unwrapExpr(node.arguments[0])
      const tagStr = staticStringValue(tagArg)
      const isNative = tagStr !== null && /^[a-z]/.test(tagStr)
      const tagText = tagStr ?? (tagArg ? tagArg.getText() : '<unknown>')
      const attributes = new Map()
      const allAttrExprs = []
      const spreadExprs = []
      const propsArg = node.arguments[1] ? unwrapExpr(node.arguments[1]) : null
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
                spreadExprs.push(prop.initializer)
              }
            } else if (ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop)) {
              const key = propKeyName(prop.name)
              if (key) {
                attributes.set(key, prop)
                allAttrExprs.push([key, prop])
              } else {
                spreadExprs.push(prop)
              }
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
        attributes,
        allAttrExprs,
        spreadExprs,
        renderGuards: guards.slice(),
        inNestedFn,
      })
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

const MUTATING_METHODS = new Set(['push', 'unshift', 'splice', 'fill', 'add', 'set'])

function localDefsAndCallables(component, symbolAt, checker) {
  const defs = new Map()
  const callableBodies = new Map()
  const statePairs = []
  const effectCalls = []
  const addDef = (sym, node) => {
    if (!sym || !node) return
    if (!defs.has(sym)) defs.set(sym, [])
    defs.get(sym).push(node)
  }
  function unwrapCallback(expr) {
    expr = unwrapExpr(expr)
    if (!expr) return null
    if (ts.isArrowFunction(expr) || ts.isFunctionExpression(expr)) return expr
    if (ts.isCallExpression(expr) && ts.isIdentifier(expr.expression)
        && expr.expression.text === 'useCallback' && expr.arguments.length >= 1) {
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
    return false
  }
  // Collect component-scope bindings (do not descend into nested functions
  // for declarations, so inner response locals like `const r = await fetch()`
  // stay scoped to their enclosing function).
  function collectDecls(node) {
    if (!node) return
    if (ts.isFunctionDeclaration(node) && node.name && node.body) {
      const sym = symbolAt(node.name)
      addDef(sym, node.body)
      if (sym && !callableBodies.has(sym)) callableBodies.set(sym, node)
      return
    }
    if (node !== component && ts.isFunctionLike(node)) return
    if (ts.isVariableDeclaration(node)) {
      const syms = []
      collectBindingSymbols(node.name, symbolAt, syms)
      for (const sym of syms) {
        if (!defs.has(sym)) defs.set(sym, [])
        if (node.initializer) addDef(sym, node.initializer)
      }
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
      }
      if (ts.isIdentifier(node.name) && node.initializer) {
        const sym = symbolAt(node.name)
        const isConst = !!(node.parent && ts.isVariableDeclarationList(node.parent)
          && (node.parent.flags & ts.NodeFlags.Const))
        const fn = isConst ? unwrapCallback(node.initializer) : null
        if (sym && fn && !callableBodies.has(sym)) callableBodies.set(sym, fn)
      }
      return
    }
    if (ts.isCallExpression(node) && isHookNamed(node, ['useEffect', 'useLayoutEffect'])
        && node.arguments.length >= 1) {
      effectCalls.push(node)
    }
    ts.forEachChild(node, collectDecls)
  }
  collectDecls(component.body)
  // Also record assignments (including property/element mutations like
  // `commitRef.current = commit`, `box.go = commit`, `fns[0] = commit`) and
  // mutating container calls (`fns.push(commit)`, `Object.assign(box, ...)`)
  // anywhere in the component body to component-scope symbols.
  visit(component.body, node => {
    if (ts.isBinaryExpression(node) && isAssignmentOperator(node.operatorToken.kind)) {
      const targets = new Set()
      collectAssignmentTargets(node.left, checker, targets)
      for (const sym of targets) {
        if (defs.has(sym)) addDef(sym, node.right)
      }
      const lhs = unwrapExpr(node.left)
      if (lhs && (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))
          && !isTimerScheduleCall(node.right, symbolAt)) {
        const rootSym = rootIdentifierSymbol(lhs, symbolAt)
        if (rootSym && defs.has(rootSym)) addDef(rootSym, node.right)
      }
    } else if (ts.isCallExpression(node) && node.arguments.length >= 1) {
      const callee = unwrapExpr(node.expression)
      if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
        const method = ts.isPropertyAccessExpression(callee)
          ? callee.name.text : staticStringValue(callee.argumentExpression)
        if (method && MUTATING_METHODS.has(method)) {
          const rootSym = rootIdentifierSymbol(callee.expression, symbolAt)
          if (rootSym && defs.has(rootSym)) {
            for (const arg of node.arguments) addDef(rootSym, arg)
          }
        } else if (ts.isIdentifier(callee.expression)
            && ((callee.expression.text === 'Object'
                 && (method === 'assign' || method === 'defineProperty' || method === 'defineProperties'))
                || (callee.expression.text === 'Reflect' && method === 'set'))
            && node.arguments.length >= 2) {
          const rootSym = rootIdentifierSymbol(node.arguments[0], symbolAt)
          if (rootSym && defs.has(rootSym)) {
            for (const arg of node.arguments.slice(1)) addDef(rootSym, arg)
          }
        }
      }
    }
  })
  return { defs, callableBodies, statePairs, effectCalls }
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
          || !ts.isIdentifier(init.expression) || init.expression.text !== 'useState'
          || init.arguments.length !== 1 || init.arguments[0].kind !== ts.SyntaxKind.FalseKeyword) {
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

function isGlobalObject(node, symbolAt) {
  node = unwrapExpr(node)
  return node && ts.isIdentifier(node)
    && (node.text === 'window' || node.text === 'globalThis' || node.text === 'self')
    && !symbolAt(node)?.declarations?.length
}

function isNavigatorObject(node, symbolAt) {
  node = unwrapExpr(node)
  if (!node) return false
  if (ts.isIdentifier(node) && node.text === 'navigator' && !symbolAt(node)?.declarations?.length) return true
  if (ts.isPropertyAccessExpression(node) && node.name.text === 'navigator'
      && isGlobalObject(node.expression, symbolAt)) return true
  if (ts.isElementAccessExpression(node) && staticStringValue(node.argumentExpression) === 'navigator'
      && isGlobalObject(node.expression, symbolAt)) return true
  return false
}

function isNetworkFnRef(node, symbolAt) {
  node = unwrapExpr(node)
  if (!node) return false
  if (ts.isIdentifier(node) && node.text === 'fetch' && !symbolAt(node)?.declarations?.length) return true
  if (ts.isPropertyAccessExpression(node)) {
    if (node.name.text === 'fetch' && isGlobalObject(node.expression, symbolAt)) return true
    if (node.name.text === 'sendBeacon' && isNavigatorObject(node.expression, symbolAt)) return true
    if ((node.name.text === 'call' || node.name.text === 'apply' || node.name.text === 'bind')
        && isNetworkFnRef(node.expression, symbolAt)) return true
  }
  if (ts.isElementAccessExpression(node)) {
    const key = staticStringValue(node.argumentExpression)
    if (key === 'fetch' && isGlobalObject(node.expression, symbolAt)) return true
    if (key === 'sendBeacon' && isNavigatorObject(node.expression, symbolAt)) return true
    if ((key === 'call' || key === 'apply' || key === 'bind')
        && isNetworkFnRef(node.expression, symbolAt)) return true
  }
  return false
}

function isDirectNetworkCall(node, symbolAt) {
  if (ts.isCallExpression(node)) {
    if (isNetworkFnRef(node.expression, symbolAt)) return true
  }
  if (ts.isNewExpression(node)) {
    const callee = unwrapExpr(node.expression)
    if (ts.isIdentifier(callee) && callee.text === 'XMLHttpRequest'
        && !symbolAt(callee)?.declarations?.length) return true
    if (ts.isPropertyAccessExpression(callee) && callee.name.text === 'XMLHttpRequest'
        && isGlobalObject(callee.expression, symbolAt)) return true
    if (ts.isElementAccessExpression(callee) && staticStringValue(callee.argumentExpression) === 'XMLHttpRequest'
        && isGlobalObject(callee.expression, symbolAt)) return true
  }
  return false
}

function hasDirectCommitSink(node, symbolAt, moduleHelpers = null, checker = null) {
  let found = false
  function walk(n) {
    if (found || !n) return
    if (isReasonObjectLiteral(n) || isDirectNetworkCall(n, symbolAt)) {
      found = true
      return
    }
    if (moduleHelpers && moduleHelpers.size) {
      if (ts.isShorthandPropertyAssignment(n) && checker) {
        const sym = checker.getShorthandAssignmentValueSymbol(n)
        if (sym && moduleHelpers.has(sym)) {
          found = true
          return
        }
      } else if (ts.isIdentifier(n) && isValueIdentifierReference(n)) {
        const sym = symbolAt(n)
        if (sym && moduleHelpers.has(sym)) {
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
                                moduleHelpers = null, statePairs = [], effectCalls = []) {
  const reaching = new Set(seedSymbols)
  let changed = true
  while (changed) {
    changed = false
    for (const [sym, nodes] of defs) {
      if (reaching.has(sym)) continue
      for (const n of nodes) {
        if ((includeDirectSinks && hasDirectCommitSink(n, symbolAt, moduleHelpers, checker))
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
      const effCommits = (includeDirectSinks && hasDirectCommitSink(effFn, symbolAt, moduleHelpers, checker))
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

function directArmTree(control, evalCond, resolvePositiveLatch = null) {
  let enabled = ['atom', 'true', null]
  if (control.isNative && DISABLEABLE_TAGS.has(control.tagText)) {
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

function exprInEventAttrOfControl(node, controls) {
  for (const control of controls) {
    for (const [attrName, expr] of control.allAttrExprs) {
      if (isEventHandlerAttr(attrName) && node.pos >= expr.pos && node.end <= expr.end) return control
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
      const directControl = exprInEventAttrOfControl(fn, comp.controls)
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
              ([attrName, e]) => isEventHandlerAttr(attrName) && referencesAnySymbol(e, reachingFn, checker, symbolAt))
            if (reaches) callerControls.push(evalDirectArm(control))
          }
          let nonControlUse = false
          visit(comp.node.body, n => {
            if (nonControlUse) return
            if (!ts.isIdentifier(n) || !isValueIdentifierReference(n)) return
            const s = symbolAt(n)
            if (!s || !reachingFn.has(s)) return
            if (exprInEventAttrOfControl(n, comp.controls)) return
            let cur = n.parent
            let insideDef = false
            while (cur && cur !== comp.node) {
              if (ts.isFunctionDeclaration(cur) && cur.name && reachingFn.has(symbolAt(cur.name))) {
                insideDef = true
                break
              }
              if (ts.isVariableDeclaration(cur) && ts.isIdentifier(cur.name) && reachingFn.has(symbolAt(cur.name))) {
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
                            evalCond, checker, symbolAt, moduleHelpers = null) {
  const paths = []
  function walk(node, guards, visited) {
    if (!node) return
    if (includeDirectSinks && (isReasonObjectLiteral(node) || isDirectNetworkCall(node, symbolAt))) {
      paths.push(conjoin(evalGuards(guards, evalCond)))
      return
    }
    if (includeDirectSinks && moduleHelpers && moduleHelpers.size
        && ts.isIdentifier(node) && isValueIdentifierReference(node)) {
      const sym = symbolAt(node)
      if (sym && moduleHelpers.has(sym)) {
        paths.push(conjoin(evalGuards(guards, evalCond)))
        return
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
  const components = new Map()
  const childComponents = new Map()
  const moduleDefs = new Map()
  function addModuleDef(sym, node) {
    if (!sym || !node) return
    if (!moduleDefs.has(sym)) moduleDefs.set(sym, [])
    moduleDefs.get(sym).push(node)
  }
  function component(name, node, stable = true) {
    if (!node.body) return
    const names = localNames(node)
    const assigned = assignedSymbols(node, checker)
    const controls = jsxControls(node, symbolAt)
    const { props, propsByName, hasRest } = parameterProps(node, names, symbolAt, assigned)
    const { defs, callableBodies, statePairs, effectCalls } = localDefsAndCallables(node, symbolAt, checker)
    const latches = booleanFalseLatches(node, names, symbolAt, assigned)
    const info = {
      node, name: name?.text ?? '<default function>', names, assigned,
      controls, props, propsByName, hasRest, defs, callableBodies, statePairs, effectCalls, latches,
    }
    components.set(node, info)
    const symbol = name && symbolAt(name)
    if (stable && symbol) childComponents.set(symbol, info)
  }
  for (const statement of source.statements) {
    if (ts.isFunctionDeclaration(statement)) {
      component(statement.name, statement)
      if (statement.name && statement.body) addModuleDef(symbolAt(statement.name), statement.body)
    } else if (ts.isVariableStatement(statement)) {
      for (const declaration of statement.declarationList.declarations) {
        if (!declaration.initializer) continue
        const syms = []
        collectBindingSymbols(declaration.name, symbolAt, syms)
        for (const sym of syms) addModuleDef(sym, declaration.initializer)
        if (!ts.isIdentifier(declaration.name)) continue
        let value = declaration.initializer
        if (ts.isCallExpression(value) && !value.questionDotToken
            && value.arguments.length && reactMemo(value.expression, symbolAt)) {
          value = value.arguments[0]
        }
        if (ts.isArrowFunction(value) || ts.isFunctionExpression(value)) {
          component(declaration.name, value, !!(statement.declarationList.flags & ts.NodeFlags.Const))
        }
      }
    }
  }
  // Module-level helper functions/values (excluding JSX-rendering components
  // that are analyzed via `childComponents`) that transitively reach a direct
  // network call or `{ reason }` payload.
  const helperDefs = new Map()
  for (const [sym, nodes] of moduleDefs) {
    const child = childComponents.get(sym)
    if (child && child.controls.length) continue
    helperDefs.set(sym, nodes)
  }
  const moduleCommitHelpers = computeReachingSymbols(helperDefs, new Set(), true, checker, symbolAt)

  // Same-file child components that transitively reach a direct commit sink
  // (e.g. `<QuickSubmit route={route} reason={reason} />` calling `fetch`).
  const componentsWithDirectSinks = new Set()
  for (const child of childComponents.values()) {
    if (hasDirectCommitSink(child.node.body, symbolAt, moduleCommitHelpers, checker)) {
      componentsWithDirectSinks.add(child)
    }
  }
  let sinkChanged = true
  while (sinkChanged) {
    sinkChanged = false
    for (const child of childComponents.values()) {
      if (componentsWithDirectSinks.has(child)) continue
      for (const control of child.controls) {
        if (control.isNative || !control.tag || !ts.isIdentifier(control.tag)) continue
        const target = childComponents.get(symbolAt(control.tag))
        if (target && componentsWithDirectSinks.has(target)) {
          componentsWithDirectSinks.add(child)
          sinkChanged = true
          break
        }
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
      const evalCond = expr => condition(expr, scope)
      const effectiveSeeds = new Set(seedSymbols)
      // Any prop callback already invoked with a commit sink in this component
      // (such as `act(..., { reason }, ...)` in RecordRequests) is itself a commit sink.
      if (includeDirectSinks && targetComp.props.size) {
        visit(targetComp.node.body, n => {
          if (!ts.isCallExpression(n)) return
          const callee = unwrapExpr(n.expression)
          if (!ts.isIdentifier(callee)) return
          const sym = symbolAt(callee)
          if (!sym || !targetComp.props.has(sym)) return
          if (n.arguments.some(arg => hasDirectCommitSink(arg, symbolAt, moduleCommitHelpers, checker))) {
            effectiveSeeds.add(sym)
          }
        })
      }
      const committing = computeReachingSymbols(
        targetComp.defs, effectiveSeeds, includeDirectSinks, checker, symbolAt,
        moduleCommitHelpers, targetComp.statePairs, targetComp.effectCalls,
      )
      const exprCommits = expr => (includeDirectSinks && hasDirectCommitSink(expr, symbolAt, moduleCommitHelpers, checker))
        || referencesAnySymbol(expr, committing, checker, symbolAt)

      const resolvingLatches = new Set()
      const latchCache = new Map()
      const evalDirect = ctrl => {
        const base = directArmTree(ctrl, evalCond)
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
        const tagSym = !control.isNative && control.tag && ts.isIdentifier(control.tag)
          ? symbolAt(control.tag) : null
        const child = tagSym ? childComponents.get(tagSym) : null
        const childHasDirectSinks = !!(
          (child && componentsWithDirectSinks.has(child))
          || (tagSym && moduleCommitHelpers.has(tagSym))
        )
        if (!committingAttrs.length && !committingSpreads.length && !childHasDirectSinks) continue

        if (control.isNative) {
          const disabledExpr = DISABLEABLE_TAGS.has(control.tagText) ? control.attributes.get('disabled') : null
          const label = `${prefix}<${control.tagText}>${disabledExpr ? ` disabled={${disabledExpr.getText()}}` : ' (no disabled gate)'}`
          const direct = evalDirect(control)
          const hasPositiveLatchGuard = control.renderGuards.some(([g, neg]) => {
            if (neg) return false
            const u = unwrapExpr(g)
            return u && ts.isIdentifier(u) && targetComp.latches.has(symbolAt(u))
          })
          if (hasPositiveLatchGuard) {
            const latchedBase = directArmTree(control, evalCond, resolvePositiveLatch)
            const latched = parentGuards.length ? conjoin([...parentGuards, latchedBase]) : latchedBase
            const commitExprs = [...committingAttrs.map(([, e]) => e), ...committingSpreads]
            const handler = handlerCommitGuard(
              commitExprs, committing, effectiveSeeds, targetComp.callableBodies,
              includeDirectSinks, evalCond, checker, symbolAt, moduleCommitHelpers,
            )
            edges.push([label, direct, latched, handler])
          } else {
            edges.push([label, direct, null, null])
          }
          continue
        }

        if (!child || visitedChildren.has(child) || committingSpreads.length || child.hasRest) {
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
