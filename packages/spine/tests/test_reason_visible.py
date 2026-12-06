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

from packages.spine.notify.confession import (  # noqa: E402
    mint_correction_audience)
from packages.spine.reasons import has_visible_character  # noqa: E402

# Fictional Meridian Ridge tenant id (matches db_util.TENANT); database-backed
# Acts and Routes witnesses live in test_reason_visible_db.py so this module
# and its console TypeScript attack modules run with no database.
T1 = "00000000-0000-4000-8000-000000000001"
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

function localCondition(expression, constants, argument, predicate) {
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
  return condition(expression, scope)
}

function jsxControls(component) {
  const controls = []
  function collect(node) {
    if (ts.isFunctionLike(node)) return
    if ((ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) && ts.isIdentifier(node.tagName)) {
      const attributes = new Map()
      for (const attr of node.attributes.properties) {
        if (ts.isJsxSpreadAttribute(attr)) {
          attributes.clear() // a spread may override an earlier prop
        } else if (ts.isIdentifier(attr.name)) {
          const value = attr.initializer
          attributes.set(attr.name.text, value && ts.isJsxExpression(value) ? value.expression : undefined)
        }
      }
      controls.push({ tag: node.tagName, attributes })
    }
    ts.forEachChild(node, collect)
  }
  collect(component.body)
  return controls
}

function disabledControls(controls) {
  return controls.filter(control => /^[a-z]/.test(control.tag.text) && control.attributes.get('disabled'))
}

function parameterProps(component, names, symbolAt) {
  const props = new Map()
  const parameter = component.parameters[0]
  if (!parameter || !ts.isObjectBindingPattern(parameter.name)) return props
  for (const field of parameter.name.elements) {
    const property = field.propertyName ?? field.name
    if (!field.dotDotDotToken && ts.isIdentifier(property) && ts.isIdentifier(field.name)
        && names.get(field.name.text) === 1) {
      const symbol = symbolAt(field.name)
      if (symbol) props.set(symbol, property.text)
    }
  }
  return props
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
  function component(name, node, stable = true) {
    if (!node.body || !ts.isBlock(node.body)) return
    const names = localNames(node)
    const controls = jsxControls(node)
    const info = { name: name?.text ?? '<default function>', names, controls,
                   disabled: disabledControls(controls), props: parameterProps(node, names, symbolAt) }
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
    if (!act || act.reason || !symbol) {
      throw new Error(`${filename}:${line + 1}: could not identify the act that collects this reason`)
    }
    act.reason = symbol
  })

  const acts = []
  for (const [node, { reason, name, names, controls, disabled }] of components) {
    if (!reason) continue
    const constants = localConstants(node, names)
    const argument = value => {
      if (!value || !ts.isIdentifier(value)) return null
      const symbol = symbolAt(value)
      if (!symbol) return null
      // Keep the existing sent-property check, but a read of the typed
      // reason must resolve to its state binding in this act.
      const subject = value.text === 'reason' ? reason
        : checker.resolveName(value.text, node.body, ts.SymbolFlags.Value, false)
      return symbol === subject ? value.text : null
    }
    const local = expression => localCondition(expression, constants, argument, predicate)
    const edges = disabled.map(({ attributes }) => {
      const expression = attributes.get('disabled')
      return [expression.getText(), ['!', local(expression)]]
    })
    for (const { tag, attributes } of controls) {
      const child = childComponents.get(symbolAt(tag))
      if (!child) continue
      const propValue = read => attributes.get(child.props.get(symbolAt(read)))
      for (const control of child.disabled) {
        const expression = control.attributes.get('disabled')
        const tree = condition(expression, {
          name(read) {
            const value = propValue(read)
            if (value) return local(value)
          },
          argument: read => argument(propValue(read)),
          predicate,
        })
        edges.push([`${tag.text} disabled={${expression.getText()}}`, ['!', tree]])
      }
    }
    acts.push([name, node.body.getText(), edges])
  }
  return acts
}

const readline = require('node:readline')
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity })
rl.on('line', (line) => {
  if (!line.trim()) return
  try {
    const sources = JSON.parse(line)
    const panels = Object.fromEntries(Object.entries(sources).map(([name, text]) => [name, panelArming(name, text)]))
    process.stdout.write(JSON.stringify({ panels }) + '\n')
  } catch (error) {
    process.stdout.write(JSON.stringify({ error: error.message }) + '\n')
  }
})
"""


_ARMING_WORKER = None
_ARMING_WORKER_NODE = None


def _drain_stderr(proc):
    if proc is None or proc.stderr is None:
        return ""
    try:
        if proc.stdin:
            proc.stdin.close()
    except Exception:
        pass
    try:
        proc.wait(timeout=2)
    except Exception:
        try:
            proc.kill()
            proc.wait(timeout=2)
        except Exception:
            pass
    try:
        return proc.stderr.read().strip()
    except Exception:
        return ""


def _stop_arming_worker():
    global _ARMING_WORKER, _ARMING_WORKER_NODE
    proc, _ARMING_WORKER, _ARMING_WORKER_NODE = _ARMING_WORKER, None, None
    if proc is None:
        return
    try:
        if proc.stdin:
            proc.stdin.close()
        proc.wait(timeout=2)
    except Exception:
        try:
            proc.kill()
            proc.wait(timeout=2)
        except Exception:
            pass
    for stream in (proc.stdout, proc.stderr):
        if stream:
            try:
                stream.close()
            except Exception:
                pass


atexit.register(_stop_arming_worker)


def read_panel_arming(sources):
    """Read each complete panel with the TypeScript package installed by npm ci."""
    global _ARMING_WORKER, _ARMING_WORKER_NODE
    node = shutil.which("node")
    if node is None:
        _stop_arming_worker()
        raise RuntimeError("Node is required to parse the console reason gate")
    node_key = (node, os.path.realpath(node))
    if _ARMING_WORKER is None or _ARMING_WORKER.poll() is not None or _ARMING_WORKER_NODE != node_key:
        _stop_arming_worker()
        try:
            _ARMING_WORKER = subprocess.Popen(
                [node, "-e", _READ_ARMING_EXPRESSIONS], cwd=_CONSOLE_WEB,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8", bufsize=1,
            )
            _ARMING_WORKER_NODE = node_key
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError(f"Could not run the console reason parser: {exc}") from exc
    proc = _ARMING_WORKER
    try:
        proc.stdin.write(json.dumps(sources) + "\n")
        proc.stdin.flush()
        ready, _, _ = select.select([proc.stdout], [], [], 15)
        if not ready:
            detail = _drain_stderr(proc)
            _stop_arming_worker()
            msg = f"timed out after 15s: {detail}" if detail else "timed out after 15s"
            raise RuntimeError(f"Could not run the console reason parser: {msg}")
        line = proc.stdout.readline()
    except (OSError, subprocess.SubprocessError) as exc:
        detail = _drain_stderr(proc)
        _stop_arming_worker()
        msg = f"{exc}: {detail}" if detail else str(exc)
        raise RuntimeError(f"Could not run the console reason parser: {msg}") from exc
    if not line:
        detail = _drain_stderr(proc)
        _stop_arming_worker()
        raise RuntimeError(f"Could not run the console reason parser: {detail}")
    try:
        answer = json.loads(line)
    except json.JSONDecodeError:
        _stop_arming_worker()
        raise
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
        """Each reason-collecting act needs a control gated on its posted reason.

        TypeScript reads the conditions that arm HTML controls, including
        the disabled state passed through a same-file hold component. For
        each candidate edge, every disjunct must contain the direct positive
        predicate call. The payload scan still supplies the referenced reason.
        The check requires one gated control per reason. Finding every
        control that commits, and tracking assignments to hold props, remain
        open (#968 review).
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
                    passes = {r: [expr for expr, tree in edges if not ungated(tree, r)]
                              for r in sorted(sent)}
                    # **`all`, NOT `any` — THE reason, not A reason.**
                    # ~~`any(passes.values())`~~ RETIRED 2026-08-30, driven
                    # by a door. With `any`, a block naming two reasons
                    # passed on whichever one happened to be gated: a decoy
                    # `const decoy = { reason: note }` with the gate on
                    # `note`, while the wire carried `{ reason }`, graded
                    # GREEN. The existential turned a named false-RED
                    # ceiling into a FALSE GREEN on this arc's headline
                    # defect. Every reason this act puts on the wire must be
                    # gated, because this tooth cannot say which one the
                    # fetch takes — `_SENT_REASON` names that ceiling — and
                    # a guard that cannot tell them apart must require all
                    # of them, never pick the flattering one.
                    self.assertTrue(
                        all(passes.values()),
                        f"{panel}::{name} posts {sorted(sent)} as its "
                        "reason and at least one of those is NOT gated: "
                        "ungated reasons "
                        f"{sorted(r for r, v in passes.items() if not v)}. "
                        "Nothing that arms a control in this act is armed "
                        "only when that reason is visible. Arming "
                        "conditions seen: "
                        + (" | ".join(
                            f"{expr!r} — ungated: {ungated(tree, sorted(sent)[0])}"
                            for expr, tree in edges) or "(none at all)")
                        + ". The server refuses a reason with no visible "
                        "character. A predicate applied to some OTHER "
                        "binding, or sitting beside an unguarded `||`, or "
                        "reachable only down one arm of a ternary, is not a "
                        "gate — it is a control that arms where the server "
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


class ArmingWorkerLifecycle(unittest.TestCase):
    """Regression witnesses for _ARMING_WORKER PATH-keying and stderr diagnostics."""

    def tearDown(self):
        _stop_arming_worker()

    def test_worker_restarts_when_resolved_node_path_changes_and_captures_startup_stderr(self):
        # Warm the cached worker with the real node on PATH.
        real_node = shutil.which("node")
        self.assertIsNotNone(real_node)
        sample = {"sample.tsx": "export function P() { return <button /> }\n"}
        self.assertEqual(read_panel_arming(sample), {"sample.tsx": []})
        first_proc = _ARMING_WORKER
        self.assertIsNotNone(first_proc)

        # Prepend a different `node` executable on PATH that writes a diagnostic to stderr and exits
        # immediately without reading stdin (triggering BrokenPipeError or EOF on write/flush).
        with tempfile.TemporaryDirectory() as fake_bin:
            fake_node = pathlib.Path(fake_bin) / "node"
            fake_node.write_text(
                "#!/bin/sh\n"
                "echo 'FICTIONAL_NODE_STARTUP_DIAGNOSTIC' >&2\n"
                "exit 1\n",
                encoding="utf-8",
            )
            fake_node.chmod(0o755)
            new_path = fake_bin + os.pathsep + os.environ.get("PATH", "")
            with patch.dict(os.environ, {"PATH": new_path}):
                with self.assertRaisesRegex(RuntimeError, "FICTIONAL_NODE_STARTUP_DIAGNOSTIC"):
                    read_panel_arming(sample)
        # Ensure the stale worker was stopped and not left dangling.
        self.assertIsNotNone(first_proc.poll())

    def test_worker_captures_stderr_on_broken_pipe_write_error(self):
        with tempfile.TemporaryDirectory() as fake_bin:
            fake_node = pathlib.Path(fake_bin) / "node"
            fake_node.write_text(
                "#!/bin/sh\n"
                "echo 'FICTIONAL_BROKEN_PIPE_STDERR' >&2\n"
                "exit 1\n",
                encoding="utf-8",
            )
            fake_node.chmod(0o755)
            new_path = fake_bin + os.pathsep + os.environ.get("PATH", "")
            # Large payload forces write/flush BrokenPipeError after child exits immediately.
            big_sources = {"big.tsx": "x" * 262144}
            with patch.dict(os.environ, {"PATH": new_path}):
                with self.assertRaisesRegex(RuntimeError, "FICTIONAL_BROKEN_PIPE_STDERR"):
                    read_panel_arming(big_sources)

    def test_worker_is_stopped_when_node_disappears_from_path_or_emits_invalid_json(self):
        sample = {"sample.tsx": "export function P() { return <button /> }\n"}
        self.assertEqual(read_panel_arming(sample), {"sample.tsx": []})
        warmed = _ARMING_WORKER
        self.assertIsNotNone(warmed)

        # Removing node from PATH must stop the previously warmed worker before raising.
        with patch.object(shutil, "which", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "Node is required"):
                read_panel_arming(sample)
        self.assertIsNone(_ARMING_WORKER)
        self.assertIsNotNone(warmed.poll())

        # Malformed JSON from a worker must stop the worker before raising JSONDecodeError.
        with tempfile.TemporaryDirectory() as fake_bin:
            fake_node = pathlib.Path(fake_bin) / "node"
            fake_node.write_text(
                "#!/bin/sh\n"
                "IFS= read -r _line\n"
                "printf 'not-valid-json\\n'\n"
                "sleep 30\n",
                encoding="utf-8",
            )
            fake_node.chmod(0o755)
            new_path = fake_bin + os.pathsep + os.environ.get("PATH", "")
            with patch.dict(os.environ, {"PATH": new_path}):
                with self.assertRaises(json.JSONDecodeError):
                    read_panel_arming(sample)
            self.assertIsNone(_ARMING_WORKER)


if __name__ == "__main__":
    unittest.main()
