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
  if (!component.body || !ts.isBlock(component.body)) return constants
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

function isPropertyOrAttrName(id) {
  const parent = id.parent
  if (!parent) return false
  if (ts.isPropertyAccessExpression(parent) && parent.name === id) return true
  if (ts.isPropertyAssignment(parent) && parent.name === id) return true
  if (ts.isMethodDeclaration(parent) && parent.name === id) return true
  if (ts.isGetAccessorDeclaration(parent) && parent.name === id) return true
  if (ts.isSetAccessorDeclaration(parent) && parent.name === id) return true
  if (ts.isJsxAttribute(parent) && parent.name === id) return true
  if (ts.isBindingElement(parent) && parent.propertyName === id) return true
  if (ts.isTypeNode(parent) || ts.isTypeReferenceNode(parent) || ts.isInterfaceDeclaration(parent)
      || ts.isTypeAliasDeclaration(parent) || ts.isPropertySignature(parent)) return true
  return false
}

function collectReferencedSymbols(node, symbolAt, checker, out = new Set(), skipJsx = false) {
  function walk(n) {
    if (skipJsx && (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n))) return
    if (ts.isShorthandPropertyAssignment(n)) {
      const symbol = checker.getShorthandAssignmentValueSymbol(n)
      if (symbol) out.add(symbol)
      return
    }
    if (ts.isIdentifier(n) && !isPropertyOrAttrName(n)) {
      const symbol = symbolAt(n)
      if (symbol) out.add(symbol)
    }
    ts.forEachChild(n, walk)
  }
  walk(node)
  return out
}

function bindingIdentifiers(pattern, out = []) {
  if (ts.isIdentifier(pattern)) {
    out.push(pattern)
  } else if (ts.isObjectBindingPattern(pattern) || ts.isArrayBindingPattern(pattern)) {
    for (const element of pattern.elements) {
      if (ts.isBindingElement(element)) bindingIdentifiers(element.name, out)
    }
  }
  return out
}

function assignedTargets(node, symbolAt, checker, out = new Set(), followAccess = false) {
  while (ts.isParenthesizedExpression(node) || ts.isAsExpression(node)
      || ts.isNonNullExpression(node) || ts.isSatisfiesExpression(node)
      || ts.isTypeAssertionExpression(node)) {
    node = node.expression
  }
  if (ts.isIdentifier(node)) {
    const symbol = symbolAt(node)
    if (symbol) out.add(symbol)
  } else if (followAccess && (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node))) {
    assignedTargets(node.expression, symbolAt, checker, out, true)
  } else if (ts.isArrayLiteralExpression(node)) {
    for (const element of node.elements) {
      if (ts.isOmittedExpression(element)) continue
      if (ts.isSpreadElement(element)) {
        assignedTargets(element.expression, symbolAt, checker, out, followAccess)
      } else if (ts.isBinaryExpression(element) && element.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
        assignedTargets(element.left, symbolAt, checker, out, followAccess)
      } else {
        assignedTargets(element, symbolAt, checker, out, followAccess)
      }
    }
  } else if (ts.isObjectLiteralExpression(node)) {
    for (const prop of node.properties) {
      if (ts.isShorthandPropertyAssignment(prop)) {
        const symbol = checker.getShorthandAssignmentValueSymbol(prop)
        if (symbol) out.add(symbol)
      } else if (ts.isPropertyAssignment(prop)) {
        let init = prop.initializer
        if (ts.isBinaryExpression(init) && init.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
          init = init.left
        }
        assignedTargets(init, symbolAt, checker, out, followAccess)
      } else if (ts.isSpreadAssignment(prop)) {
        assignedTargets(prop.expression, symbolAt, checker, out, followAccess)
      }
    }
  }
  return out
}

function assignedSymbols(body, symbolAt, checker) {
  const assigned = new Set()
  visit(body, node => {
    if (ts.isBinaryExpression(node)
        && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
        && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment) {
      assignedTargets(node.left, symbolAt, checker, assigned, false)
    } else if ((ts.isPrefixUnaryExpression(node) || ts.isPostfixUnaryExpression(node))
        && (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken)) {
      assignedTargets(node.operand, symbolAt, checker, assigned, false)
    } else if ((ts.isForInStatement(node) || ts.isForOfStatement(node))
        && !ts.isVariableDeclarationList(node.initializer)) {
      assignedTargets(node.initializer, symbolAt, checker, assigned, false)
    }
  })
  return assigned
}

function hasDynamicScope(body) {
  let dynamic = false
  visit(body, node => {
    if (dynamic) return
    if (ts.isWithStatement(node)) dynamic = true
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 'eval') {
      dynamic = true
    }
  })
  return dynamic
}

function isReasonPropertyName(name) {
  if (ts.isIdentifier(name) || ts.isStringLiteral(name) || ts.isNoSubstitutionTemplateLiteral(name)) {
    return name.text === 'reason'
  }
  if (ts.isComputedPropertyName(name)) {
    const expr = name.expression
    return (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr)) && expr.text === 'reason'
  }
  return false
}

function isReasonObjectLiteral(node) {
  if (!ts.isObjectLiteralExpression(node)) return false
  return node.properties.some(prop => {
    if (ts.isShorthandPropertyAssignment(prop)) return prop.name.text === 'reason'
    if (ts.isPropertyAssignment(prop)) return isReasonPropertyName(prop.name)
    return false
  })
}

function isNetworkSink(node, symbolAt, fileFetchHelpers) {
  if (ts.isNewExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 'XMLHttpRequest') {
    return true
  }
  if (ts.isIdentifier(node) && !isPropertyOrAttrName(node)) {
    const symbol = symbolAt(node)
    if (symbol && fileFetchHelpers.has(symbol)) return true
    if (node.text === 'fetch' && (!symbol || !symbol.declarations?.length)) return true
  }
  if (ts.isPropertyAccessExpression(node)) {
    const name = node.name.text
    if (name === 'fetch' || name === 'sendBeacon') return true
  }
  if (ts.isElementAccessExpression(node) && node.argumentExpression
      && (ts.isStringLiteral(node.argumentExpression) || ts.isNoSubstitutionTemplateLiteral(node.argumentExpression))) {
    const name = node.argumentExpression.text
    if (name === 'fetch' || name === 'sendBeacon') return true
  }
  return false
}

function computeFileFetchHelpers(source, symbolAt, checker) {
  const helpers = new Set()
  const topDecls = new Map()
  for (const statement of source.statements) {
    if (ts.isFunctionDeclaration(statement) && statement.name && statement.body) {
      const symbol = symbolAt(statement.name)
      if (symbol) topDecls.set(symbol, statement.body)
    } else if (ts.isVariableStatement(statement)) {
      for (const declaration of statement.declarationList.declarations) {
        if (ts.isIdentifier(declaration.name) && declaration.initializer) {
          const symbol = symbolAt(declaration.name)
          if (symbol) topDecls.set(symbol, declaration.initializer)
        }
      }
    }
  }
  const deps = new Map()
  for (const [symbol, body] of topDecls) {
    let callsNetwork = false
    visit(body, node => {
      if (!callsNetwork && isNetworkSink(node, symbolAt, helpers)) callsNetwork = true
    })
    if (callsNetwork) helpers.add(symbol)
    deps.set(symbol, collectReferencedSymbols(body, symbolAt, checker))
  }
  let changed = true
  while (changed) {
    changed = false
    for (const [symbol, depSet] of deps) {
      if (helpers.has(symbol)) continue
      for (const dep of depSet) {
        if (helpers.has(dep)) {
          helpers.add(symbol)
          changed = true
          break
        }
      }
    }
  }
  return helpers
}

function containsDirectCommitSink(node, symbolAt, fileFetchHelpers, commitCallbacks, skipJsx = false) {
  let found = false
  function walk(n) {
    if (found) return
    if (skipJsx && (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n))) return
    if (isReasonObjectLiteral(n) || isNetworkSink(n, symbolAt, fileFetchHelpers)) {
      found = true
      return
    }
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression)) {
      const symbol = symbolAt(n.expression)
      if (symbol && commitCallbacks.has(symbol)) {
        found = true
        return
      }
    }
    ts.forEachChild(n, walk)
  }
  walk(node)
  return found
}

function isStateHookCall(node) {
  if (!ts.isCallExpression(node)) return false
  const expr = node.expression
  if (ts.isIdentifier(expr)) return expr.text === 'useState' || expr.text === 'useReducer'
  if (ts.isPropertyAccessExpression(expr)) {
    return expr.name.text === 'useState' || expr.name.text === 'useReducer'
  }
  return false
}

function isEffectHookCall(node) {
  if (!ts.isCallExpression(node)) return false
  const expr = node.expression
  if (ts.isIdentifier(expr)) return expr.text === 'useEffect' || expr.text === 'useLayoutEffect'
  if (ts.isPropertyAccessExpression(expr)) {
    return expr.name.text === 'useEffect' || expr.name.text === 'useLayoutEffect'
  }
  return false
}

function isTimerScheduleCall(node) {
  if (!ts.isCallExpression(node)) return false
  const expr = node.expression
  if (ts.isIdentifier(expr) && (expr.text === 'setTimeout' || expr.text === 'setInterval')) return true
  if (ts.isPropertyAccessExpression(expr) && (expr.name.text === 'setTimeout' || expr.name.text === 'setInterval')) {
    return true
  }
  return false
}

function isCreateElementCall(node, symbolAt) {
  if (!ts.isCallExpression(node)) return false
  const expr = node.expression
  if (ts.isIdentifier(expr)) {
    if (expr.text === 'createElement' || expr.text === 'cloneElement') return true
    if (namedImport(expr, symbolAt, 'react', 'createElement')
        || namedImport(expr, symbolAt, 'react', 'cloneElement')) {
      return true
    }
  }
  if (ts.isPropertyAccessExpression(expr) && (expr.name.text === 'createElement' || expr.name.text === 'cloneElement')) {
    return true
  }
  if (ts.isElementAccessExpression(expr) && expr.argumentExpression
      && (ts.isStringLiteral(expr.argumentExpression) || ts.isNoSubstitutionTemplateLiteral(expr.argumentExpression))) {
    const name = expr.argumentExpression.text
    if (name === 'createElement' || name === 'cloneElement') return true
  }
  return false
}

function analyzeCommitReach(componentNode, seedSymbols, symbolAt, checker, fileFetchHelpers) {
  const commitCallbacks = new Set()
  const paramSymbols = new Set()
  for (const param of componentNode.parameters) {
    for (const id of bindingIdentifiers(param.name)) {
      const symbol = symbolAt(id)
      if (symbol) paramSymbols.add(symbol)
    }
  }
  visit(componentNode.body, node => {
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression)) {
      const symbol = symbolAt(node.expression)
      if (symbol && paramSymbols.has(symbol)
          && node.arguments.some(arg => containsDirectCommitSink(arg, symbolAt, fileFetchHelpers, new Set()))) {
        commitCallbacks.add(symbol)
      }
    }
  })

  const commitSymbols = new Set([...seedSymbols, ...commitCallbacks])
  const deps = new Map()
  const addDeps = (symbol, expr) => {
    if (!symbol || !expr) return
    if (!deps.has(symbol)) deps.set(symbol, new Set())
    collectReferencedSymbols(expr, symbolAt, checker, deps.get(symbol))
    if (containsDirectCommitSink(expr, symbolAt, fileFetchHelpers, commitCallbacks)) {
      commitSymbols.add(symbol)
    }
  }

  const stateSetters = []
  const effects = []
  const eventRefs = []

  visit(componentNode.body, node => {
    if (ts.isFunctionDeclaration(node) && node.name && node.body) {
      addDeps(symbolAt(node.name), node.body)
    } else if (ts.isVariableDeclaration(node) && node.initializer) {
      if (ts.isArrayBindingPattern(node.name) && node.name.elements.length >= 2) {
        const [st, set] = node.name.elements
        if (st && ts.isBindingElement(st) && ts.isIdentifier(st.name)
            && set && ts.isBindingElement(set) && ts.isIdentifier(set.name)
            && isStateHookCall(node.initializer)) {
          const stSym = symbolAt(st.name)
          const setSym = symbolAt(set.name)
          if (stSym && setSym) stateSetters.push([stSym, setSym])
        }
      } else if (ts.isIdentifier(node.name) && isStateHookCall(node.initializer)) {
        const sym = symbolAt(node.name)
        if (sym) stateSetters.push([sym, sym])
      }
      for (const id of bindingIdentifiers(node.name)) {
        addDeps(symbolAt(id), node.initializer)
      }
    } else if (ts.isBinaryExpression(node)
        && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
        && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment) {
      if (!isTimerScheduleCall(node.right)) {
        for (const symbol of assignedTargets(node.left, symbolAt, checker, new Set(), true)) {
          addDeps(symbol, node.right)
        }
      }
    } else if (ts.isCallExpression(node)) {
      if (isEffectHookCall(node) && node.arguments[0]) {
        effects.push(node.arguments[0])
      } else if (ts.isPropertyAccessExpression(node.expression)
          && node.expression.name.text === 'addEventListener' && node.arguments.length >= 2) {
        eventRefs.push([node.expression.expression, node.arguments[1]])
      }
    }
  })

  const exprReachesCommit = (expr, skipJsx = false) => {
    if (!expr) return false
    if (containsDirectCommitSink(expr, symbolAt, fileFetchHelpers, commitCallbacks, skipJsx)) return true
    for (const symbol of collectReferencedSymbols(expr, symbolAt, checker, new Set(), skipJsx)) {
      if (commitSymbols.has(symbol)) return true
    }
    return false
  }

  let changed = true
  while (changed) {
    changed = false
    for (const [symbol, depSet] of deps) {
      if (commitSymbols.has(symbol)) continue
      for (const dep of depSet) {
        if (commitSymbols.has(dep)) {
          commitSymbols.add(symbol)
          changed = true
          break
        }
      }
    }
    for (const effect of effects) {
      if (exprReachesCommit(effect)) {
        const refs = collectReferencedSymbols(effect, symbolAt, checker)
        for (const [stSym, setSym] of stateSetters) {
          if (refs.has(stSym) && !commitSymbols.has(setSym)) {
            commitSymbols.add(setSym)
            changed = true
          }
        }
      }
    }
  }

  const commitRefs = new Set()
  for (const [target, handler] of eventRefs) {
    if (exprReachesCommit(handler)) {
      for (const symbol of collectReferencedSymbols(target, symbolAt, checker)) commitRefs.add(symbol)
    }
  }

  return { commitSymbols, commitRefs, exprReachesCommit }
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

function localScope(constants, argument, predicate) {
  const scope = {
    name(node) {
      const value = constants.get(node.text)
      // A const can only read an earlier initialized const. This also stops
      // cycles without mistaking a recursive declaration for a visible gate.
      if (value && value.end < node.getStart()) return condition(value, scope)
    },
    argument,
    predicate,
  }
  return scope
}

function childScope(child, effectiveAttrs, parentScope, predicate, symbolAt) {
  const propValue = read => {
    const propName = child.props.get(symbolAt(read))
    if (!propName) return undefined
    const entry = effectiveAttrs.get(propName)
    return entry ? entry.expr : undefined
  }
  const scope = {
    name(read) {
      const localConst = child.constants.get(read.text)
      if (localConst && localConst.end < read.getStart()) return condition(localConst, scope)
      const value = propValue(read)
      if (value) return condition(value, parentScope)
    },
    argument(read) {
      if (!read || !ts.isIdentifier(read)) return null
      const localConst = child.constants.get(read.text)
      if (localConst && localConst.end < read.getStart() && ts.isIdentifier(localConst)) {
        return scope.argument(localConst)
      }
      const value = propValue(read)
      return value && ts.isIdentifier(value) ? parentScope.argument(value) : null
    },
    predicate,
  }
  return scope
}

function jsxElements(component) {
  const elements = []
  visit(component.body, node => {
    if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
      const attrs = []
      const effective = new Map()
      for (const attr of node.attributes.properties) {
        if (ts.isJsxSpreadAttribute(attr)) {
          effective.clear() // a spread may override an earlier gating prop
          attrs.push({ spread: true, expr: attr.expression })
        } else if (ts.isIdentifier(attr.name)) {
          const value = attr.initializer
          const expr = value && ts.isJsxExpression(value) ? value.expression : undefined
          const shorthandTrue = value === undefined
          effective.set(attr.name.text, { expr, shorthandTrue })
          attrs.push({ spread: false, name: attr.name.text, expr, shorthandTrue })
        }
      }
      elements.push({ tag: node.tagName, attrs, effective })
    }
  })
  return elements
}

function parameterProps(component, names, symbolAt, assigned, dynamic) {
  const props = new Map()
  if (dynamic) return props
  const parameter = component.parameters[0]
  if (!parameter || !ts.isObjectBindingPattern(parameter.name)) return props
  for (const field of parameter.name.elements) {
    const property = field.propertyName ?? field.name
    if (!field.dotDotDotToken && !field.initializer
        && ts.isIdentifier(property) && ts.isIdentifier(field.name)
        && names.get(field.name.text) === 1) {
      const symbol = symbolAt(field.name)
      if (symbol && !assigned.has(symbol)) props.set(symbol, property.text)
    }
  }
  return props
}

const DISABLEABLE_TAGS = new Set(['button', 'input', 'select', 'textarea'])

function checkUnreadableCommitCalls(componentNode, reach, filename, compName, symbolAt) {
  visit(componentNode.body, node => {
    if (isCreateElementCall(node, symbolAt) && node.arguments.some(arg => reach.exprReachesCommit(arg))) {
      throw new Error(`${filename}: unreadable committing createElement call in ${compName}`)
    }
    if (ts.isJsxExpression(node) && node.expression
        && (ts.isJsxElement(node.parent) || ts.isJsxFragment(node.parent))
        && reach.exprReachesCommit(node.expression, true)) {
      throw new Error(`${filename}: unreadable committing JSX expression in ${compName}`)
    }
  })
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
  const fileFetchHelpers = computeFileFetchHelpers(source, symbolAt, checker)
  const components = new Map()
  const childComponents = new Map()
  function component(name, node, stable = true) {
    if (!node.body) return
    const names = localNames(node)
    const assigned = assignedSymbols(node, symbolAt, checker)
    const dynamic = hasDynamicScope(node)
    const elements = jsxElements(node)
    const constants = localConstants(node, names)
    const hasDirectCommitSink = containsDirectCommitSink(node.body, symbolAt, fileFetchHelpers, new Set())
    const info = {
      name: name?.text ?? '<default function>',
      node,
      names,
      assigned,
      constants,
      elements,
      hasDirectCommitSink,
      props: parameterProps(node, names, symbolAt, assigned, dynamic),
    }
    components.set(node, info)
    const symbol = name && symbolAt(name)
    if (stable && symbol) childComponents.set(symbol, info)
  }
  for (const statement of source.statements) {
    if (ts.isFunctionDeclaration(statement)) {
      component(statement.name, statement)
    } else if (ts.isVariableStatement(statement)) {
      for (const declaration of statement.declarationList.declarations) {
        if (!ts.isIdentifier(declaration.name) || !declaration.initializer) continue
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
    if (!act || !ts.isBlock(act.node.body) || act.reason || !symbol) {
      throw new Error(`${filename}:${line + 1}: could not identify the act that collects this reason`)
    }
    act.reason = symbol
  })

  function collectCommittingEdges(comp, seedSymbols, scope, prefix, visited) {
    if (visited.has(comp.node)) {
      throw new Error(`${filename}: cyclic committing component ${comp.name}`)
    }
    const nextVisited = new Set(visited)
    nextVisited.add(comp.node)
    const reach = analyzeCommitReach(comp.node, seedSymbols, symbolAt, checker, fileFetchHelpers)
    checkUnreadableCommitCalls(comp.node, reach, filename, comp.name, symbolAt)
    const edges = []
    for (const el of comp.elements) {
      const tagText = el.tag.getText()
      if (ts.isIdentifier(el.tag) && /^[a-z]/.test(tagText)) {
        const commits = el.attrs.some(attr =>
          (attr.spread && reach.exprReachesCommit(attr.expr))
          || (!attr.spread && (/^on[A-Z]/.test(attr.name) || attr.name === 'action' || attr.name === 'formAction')
              && reach.exprReachesCommit(attr.expr))
          || (!attr.spread && attr.name === 'ref' && attr.expr
              && (reach.exprReachesCommit(attr.expr)
                  || [...collectReferencedSymbols(attr.expr, symbolAt, checker)].some(s => reach.commitRefs.has(s))))
        )
        if (!commits) continue
        if (!DISABLEABLE_TAGS.has(tagText)) {
          edges.push([`${prefix}<${tagText}> (non-disableable element)`, ['atom', 'true', null]])
          continue
        }
        const dis = el.effective.get('disabled')
        if (!dis) {
          edges.push([`${prefix}<${tagText}> (no disabled gate)`, ['atom', 'true', null]])
        } else if (dis.shorthandTrue) {
          edges.push([`${prefix}<${tagText} disabled>`, ['!', ['atom', 'true', null]]])
        } else if (!dis.expr) {
          edges.push([`${prefix}<${tagText} disabled=literal>`, ['atom', 'true', null]])
        } else {
          edges.push([`${prefix}disabled={${dis.expr.getText()}}`, ['!', condition(dis.expr, scope)]])
        }
      } else {
        const committingProps = el.attrs
          .filter(attr => !attr.spread && reach.exprReachesCommit(attr.expr))
          .map(attr => attr.name)
        const committingSpread = el.attrs.some(attr => attr.spread && reach.exprReachesCommit(attr.expr))
        if (committingSpread) {
          throw new Error(`${filename}: unreadable committing spread on <${tagText}> in ${comp.name}`)
        }
        const child = ts.isIdentifier(el.tag) ? childComponents.get(symbolAt(el.tag)) : null
        const childCommitsDirectly = !!(child && !child.reason && child.hasDirectCommitSink)
        const tagReachesCommit = reach.exprReachesCommit(el.tag)
        if (!committingProps.length && !childCommitsDirectly && !tagReachesCommit) continue
        if (!child) {
          throw new Error(`${filename}: cannot inspect committing component <${tagText}> in ${comp.name}`)
        }
        const nextSeeds = new Set()
        let usesArguments = false
        visit(child.node.body, n => {
          if (ts.isIdentifier(n) && !isPropertyOrAttrName(n) && n.text === 'arguments') {
            usesArguments = true
          }
        })
        if (committingProps.length && usesArguments) {
          throw new Error(`${filename}: unreadable arguments access in committing component <${tagText}>`)
        }
        const param = child.node.parameters[0]
        if (committingProps.length && param) {
          if (ts.isObjectBindingPattern(param.name)) {
            for (const field of param.name.elements) {
              if (field.dotDotDotToken) {
                for (const id of bindingIdentifiers(field.name)) {
                  const s = symbolAt(id)
                  if (s) nextSeeds.add(s)
                }
              } else {
                const propName = field.propertyName ?? field.name
                if (!ts.isIdentifier(propName) && !ts.isStringLiteral(propName)) {
                  for (const id of bindingIdentifiers(field.name)) {
                    const s = symbolAt(id)
                    if (s) nextSeeds.add(s)
                  }
                } else if (committingProps.includes(propName.text)) {
                  for (const id of bindingIdentifiers(field.name)) {
                    const s = symbolAt(id)
                    if (s) nextSeeds.add(s)
                  }
                }
              }
            }
          } else {
            for (const id of bindingIdentifiers(param.name)) {
              const s = symbolAt(id)
              if (s) nextSeeds.add(s)
            }
          }
        }
        const nextScope = childScope(child, el.effective, scope, predicate, symbolAt)
        edges.push(...collectCommittingEdges(child, nextSeeds, nextScope, `${prefix}${tagText} `, nextVisited))
      }
    }
    return edges
  }

  const acts = []
  for (const [node, info] of components) {
    if (!info.reason) continue
    if (info.assigned.has(info.reason)) {
      throw new Error(`${filename}: act ${info.name} assigns its reason binding`)
    }
    const argument = value => {
      if (!value || !ts.isIdentifier(value)) return null
      const symbol = symbolAt(value)
      if (!symbol) return null
      // Keep the existing sent-property check, but a read of the typed
      // reason must resolve to its state binding in this act.
      const subject = value.text === 'reason' ? info.reason
        : checker.resolveName(value.text, node.body, ts.SymbolFlags.Value, false)
      return symbol === subject ? value.text : null
    }
    const actScope = localScope(info.constants, argument, predicate)
    const edges = collectCommittingEdges(info, new Set(), actScope, '', new Set())
    acts.push([info.name, node.body.getText(), edges])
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
        """Every control that can commit a reason-collecting act is gated.

        TypeScript reads the conditions that arm every HTML control reachable
        to a commit sink (object literal with `reason`, `fetch`/helper, or
        commit callback), including controls inside same-file hold components
        and refusing unreadable committing child components or spreads. Props
        assigned or defaulted inside a hold component are not mapped to the
        caller's prop expression (#1192). Every committing control must have
        zero ungated disjuncts for every posted reason (#1193).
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
                    self.assertTrue(
                        edges,
                        f"{panel}::{name} posts {sorted(sent)} as its "
                        "reason and is NOT gated: no committing control was "
                        "found in the act. Silence here cannot certify an "
                        "act whose commit path the reader cannot see")
                    # **`all`, NOT `any` — EVERY posted reason, AND EVERY
                    # committing control.** Every reason this act puts on the
                    # wire must be gated by every control that can commit it:
                    # a second button whose click commits without the gate
                    # (#1193), or a hold component that reassigns its `ready`
                    # prop (#1192), must fail here.
                    failures = [
                        (r, expr, bad)
                        for r in sorted(sent)
                        for expr, tree in edges
                        if (bad := ungated(tree, r))
                    ]
                    self.assertEqual(
                        failures, [],
                        f"{panel}::{name} posts {sorted(sent)} as its "
                        "reason and at least one committing control is NOT "
                        "gated: "
                        + " | ".join(
                            f"reason {r!r} on {expr!r} — ungated: {bad}"
                            for r, expr, bad in failures)
                        + ". The server refuses a reason with no visible "
                        "character. A predicate applied to some OTHER "
                        "binding, or sitting beside an unguarded `||`, or "
                        "reachable only down one arm of a ternary, or a "
                        "second committing control without the gate, is not "
                        "a gate — it is a control that arms where the server "
                        "refuses, which is the drift this whole module "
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

    def test_hold_component_assigned_or_defaulted_prop_is_not_trusted(self):
        anchor = ("  const [holding, setHolding] = useState(false)\n"
                  "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n")
        assignments = (
            "  ready ||= label !== ''\n",
            "  ready = true\n",
            "  ;[ready] = [true]\n",
            "  ;({ ready } = { ready: true })\n",
            "  for (ready of [true]) {}\n",
            "  useEffect(() => { ready = true }, [])\n",
        )
        for assign in assignments:
            with self.subTest(assign=assign.strip()):
                with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                    self.check_edits("Holds.tsx", (anchor, assign + anchor))
        # A default initializer on `ready` is not unconditionally the caller's value.
        with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
            self.check_edits(
                "Holds.tsx",
                ("  { ready, label, small, weightId, onCommit, children }:\n",
                 "  { ready = true, label, small, weightId, onCommit, children }:\n"))
        # Positive control: assigning an unrelated prop does not invalidate `ready`.
        self.check_edits("Holds.tsx", (anchor, "  label = label.trim()\n" + anchor))

    def test_every_committing_control_must_be_gated(self):
        anchor = ('          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                  '        </button>\n')
        ungated_buttons = {
            "disabled={sending} onClick={commit}": (
                '        <button type="button" disabled={sending} onClick={commit}>Now</button>\n'
            ),
            "no disabled prop": (
                '        <button type="button" onClick={commit}>Now</button>\n'
            ),
            "inline fetch without gate": (
                '        <button type="button" disabled={sending} '
                'onClick={() => fetch(route, { method: "POST", body: JSON.stringify({ reason }) })}>Now</button>\n'
            ),
            "trailing spread overrides disabled": (
                '        <button type="button" disabled={!ready} {...({})} onClick={commit}>Now</button>\n'
            ),
            "committing button inside map": (
                '        {["now"].map((k) => ('
                '<button key={k} type="button" disabled={sending} onClick={commit}>Now</button>))}\n'
            ),
        }
        for name, button in ungated_buttons.items():
            with self.subTest(case=name):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits("Quarantine.tsx", (anchor, anchor + button))
        # Positive controls: a non-committing button without `disabled`, and a
        # properly gated second committing button, are both accepted.
        self.check_edits(
            "Quarantine.tsx",
            (anchor, anchor + '        <button type="button" onClick={() => setRefused(null)}>Clear</button>\n'))
        self.check_edits(
            "Quarantine.tsx",
            (anchor, anchor + '        <button type="button" disabled={!ready} onClick={commit}>Confirm</button>\n'))
        # An unreadable committing child component is refused rather than certified.
        with self.assertRaisesRegex(ValueError, "cannot inspect committing component"):
            self.check_edits(
                "Quarantine.tsx",
                (anchor, anchor + '        <UnknownButton onClick={commit} />\n'))
        # A second ungated button inside a hold component is refused.
        hold_tail = '        <span className="holdring" data-safety-motion aria-hidden="true" />\n      </button>\n'
        with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
            self.check_edits(
                "Holds.tsx",
                (hold_tail, hold_tail + '      <button type="button" onClick={onCommit}>Now</button>\n'))
        # RecordRequests Confirm button without `!ready` is refused.
        with self.assertRaisesRegex(AssertionError, "PassAct.*is NOT gated"):
            self.check_edits(
                "RecordRequests.tsx",
                ("        aria-describedby={named.description} disabled={!ready || sending}\n",
                 "        aria-describedby={named.description} disabled={sending}\n"))

    def test_attack_regressions_p1_and_p2_are_refused(self):
        # P1-1: assignment or eval inside a parameter default initializer.
        with self.subTest("P1-1: default-param assignment"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    ("  { ready, label, small, weightId, onCommit, children }:\n"
                     "  { ready: boolean; label: string; small: string; weightId: string\n",
                     "  { ready, label, small, weightId, onCommit, children, _m = (ready = true) }:\n"
                     "  { ready: boolean; label: string; small: string; weightId: string; _m?: boolean\n"))
        with self.subTest("P1-1: default-param eval"):
            with self.assertRaisesRegex(AssertionError, "ReleaseAct.*is NOT gated"):
                self.check_edits(
                    "Holds.tsx",
                    ("  { ready, label, small, weightId, onCommit, children }:\n"
                     "  { ready: boolean; label: string; small: string; weightId: string\n",
                     "  { ready, label, small, weightId, onCommit, children, _m = eval('ready = true') }:\n"
                     "  { ready: boolean; label: string; small: string; weightId: string; _m?: unknown\n"))

        anchor = ('          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
                  '        </button>\n')

        # P1-2: `disabled` on a non-disableable element (<fieldset> / <div>) does not block onClick.
        for tag in ("fieldset", "div"):
            with self.subTest(f"P1-2: non-disableable <{tag}>"):
                with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                    self.check_edits(
                        "Quarantine.tsx",
                        (anchor, anchor + f'        <{tag} disabled={{!ready}} onClick={{commit}}>Now</{tag}>\n'))

        # P1-3: hoisted render helper, fetch-helper JSX call, and aliased createElement.
        with self.subTest("P1-3: hoisted render helper"):
            with self.assertRaisesRegex(ValueError, "unreadable committing"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("  const row = rowIds(q.quarantine_id)\n",
                     "  const row = rowIds(q.quarantine_id)\n"
                     "  const makeBtn = () => commit\n"),
                    (anchor, anchor + "        {makeBtn() && null}\n"))
        with self.subTest("P1-3: fetch-helper JSX call"):
            with self.assertRaisesRegex(ValueError, "unreadable committing"):
                self.check_edits(
                    "Holds.tsx",
                    ("function ReleaseAct(",
                     "function bypassRender(url: string) { return post(url, { reason: 'x' }, '', (r) => r) }\n"
                     "function ReleaseAct("),
                    ("      </HoldToSign>\n",
                     "      </HoldToSign>\n      {bypassRender(url) && null}\n"))
        with self.subTest("P1-3: aliased createElement"):
            with self.assertRaisesRegex(ValueError, "unreadable committing createElement"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("import { useCallback, useEffect, useRef, useState } from 'react'",
                     "import { createElement as h, useCallback, useEffect, useRef, useState } from 'react'"),
                    ("  const row = rowIds(q.quarantine_id)\n",
                     "  const row = rowIds(q.quarantine_id)\n"
                     "  const extra = h('button', { onClick: commit }, 'Now')\n"),
                    (anchor, anchor + "        {extra}\n"))

        # P1-4: DOM event-property assignment via ref (effect .onclick and callback ref).
        with self.subTest("P1-4: effect ref .onclick"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n",
                     "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
                     "  const bypassRef = useRef<HTMLButtonElement | null>(null)\n"
                     "  useEffect(() => { if (bypassRef.current) bypassRef.current.onclick = commit }, [])\n"),
                    (anchor, anchor + '        <button type="button" ref={bypassRef} disabled={sending}>Now</button>\n'))
        with self.subTest("P1-4: callback ref .onclick"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (anchor, anchor + '        <button type="button" ref={(el) => { if (el) el.onclick = commit }} disabled={sending}>Now</button>\n'))

        # P1-5: JSX member-expression component calling a file fetch helper.
        with self.subTest("P1-5: JSX member-expression component"):
            with self.assertRaisesRegex(ValueError, "cannot inspect committing component"):
                self.check_edits(
                    "Holds.tsx",
                    ("function ReleaseAct(",
                     "const UI = { Btn: () => <button type=\"button\" onClick={() => post('/x', {}, '', (r) => r)}>Now</button> }\n"
                     "function ReleaseAct("),
                    ("      </HoldToSign>\n",
                     "      </HoldToSign>\n      <UI.Btn />\n"))

        # P2-1: non-destructured useState + useEffect triggering commit.
        with self.subTest("P2-1: non-destructured useState + useEffect"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    ("  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n",
                     "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
                     "  const goState = useState(false)\n"
                     "  useEffect(() => { if (goState[0]) commit() }, [goState[0]])\n"),
                    (anchor, anchor + '        <button type="button" disabled={sending} onClick={() => goState[1](true)}>Now</button>\n'))

        # P2-2: bracket globalThis['fetch'] and computed { ['reason']: reason }.
        with self.subTest("P2-2: bracket globalThis['fetch']"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (anchor, anchor
                     + '        <button type="button" disabled={sending} '
                     + 'onClick={() => globalThis["fetch"](route, { method: "POST" })}>Now</button>\n'))
        with self.subTest("P2-2: computed { ['reason']: reason }"):
            with self.assertRaisesRegex(AssertionError, "ReadmitAct.*is NOT gated"):
                self.check_edits(
                    "Quarantine.tsx",
                    (anchor, anchor
                     + '        <button type="button" disabled={sending} '
                     + 'onClick={() => JSON.stringify({ ["reason"]: reason })}>Now</button>\n'))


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
