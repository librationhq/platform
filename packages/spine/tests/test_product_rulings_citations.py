"""3_Engineering.md section 7: PRODUCT_RULINGS.md citation integrity check.

Every product ruling of the founder in `PRODUCT_RULINGS.md` must declare an
explicit status under the ruling:

- `kept by:` / `kept by (...):` naming at least one real, collected, active
  test file (and, where cited, real AST-verified non-skipped Python TestCase
  classes/methods or TypeScript-AST-verified active Vitest tests/titles);
- `OWED:` with a substantive non-placeholder reason (any partial or
  parenthetical test file or symbol mentioned on that status line is still
  verified on disk/AST); or
- `replaced:` with a substantive reason (for a superseded ruling shown only
  for historical continuity).

Fail-closed by design, zero database dependency, Python standard library plus
the repository's TypeScript compiler (`web/node_modules/typescript`) run via a
single persistent `atexit`-cleaned Node worker for exact TSX AST parsing.

Pre-existing stale citations in `PRODUCT_RULINGS.md` (strictly read-only to
this test; founder-ruled WALL-WORDS document):

- Line 445 (`ruling 2 of 2026-09-02`, inside an `OWED:` partial-reading note):
  `test_session_tool.py (module text)` — that test module was removed in
  commit `5d2dad40` (PR #433, "the lean tree and the engineering law, version
  2.0"). It is pinned as an exact, non-expanding ceiling on `OWED` lines only;
  no `kept by:` citation is allowlisted, no new broken citation can land, and
  if `PRODUCT_RULINGS.md` later removes that reference, this test fails until
  the ceiling entry is deleted too.
"""
from __future__ import annotations

import ast
import atexit
import dataclasses
import json
import pathlib
import re
import subprocess
import tempfile
import unicodedata
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
PRODUCT_RULINGS_PATH = REPO_ROOT / "PRODUCT_RULINGS.md"
TYPESCRIPT_MODULE_PATH = REPO_ROOT / "web" / "node_modules" / "typescript"

#: Exact collected test roots aligned with `road/suite.py` (flat top-level
#: `packages/spine/tests/test*.py`), `road/test_*.py`, and
#: `web/vitest.config.ts` (`include: ['src/**/*.test.tsx']`).
WEB_TEST_ROOT = "web/src"

#: Exact, non-expanding ceiling for pre-existing stale citations in
#: `PRODUCT_RULINGS.md` (keyed by `(ruling_id, cited_file)` and restricted to
#: `OWED` lines only). Every entry MUST remain observed on disk; if a future
#: founder-approved update to `PRODUCT_RULINGS.md` removes it, this test fails
#: until the entry is deleted here too.
PREEXISTING_STALE_CITATIONS: frozenset[tuple[str, str]] = frozenset(
    {
        ("ruling 2 of 2026-09-02", "test_session_tool.py"),
    }
)

_BEGIN_MARKER_RE = re.compile(r"<!--\s*BEGIN\b")
_END_MARKER_RE = re.compile(r"<!--\s*END\b")
_BEGIN_ONLY_RE = re.compile(r"^[ ]{0,3}<!--\s*BEGIN\b(?:(?!-->).)*-->[ \t]*$")
_END_ONLY_RE = re.compile(r"^[ ]{0,3}<!--\s*END\b(?:(?!-->).)*-->[ \t]*$")
_SINGLE_LINE_VERBATIM_RE = re.compile(
    r"^[ ]{0,3}<!--\s*BEGIN\b(?:(?!-->).)*-->(?:(?!<!--\s*(?:BEGIN|END)\b).)*<!--\s*END\b(?:(?!-->).)*-->[ \t]*$"
)
_ANY_VERBATIM_MARKER_RE = re.compile(r"<!--\s*(?:BEGIN|END)\b")
_HTML_COMMENT_INLINE_RE = re.compile(r"<!--(?:(?!-->).)*-->")
_FENCE_OPEN_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$")
_FENCE_CLOSE_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$")

#: Ruling headers: `**...**` or `__...__` (including nested `*italic*`),
#: optional blockquote prefix `> `, optional list marker `- ` / `* ` / `1. `,
#: or `## `..`###### ` subheadings outside verbatim, HTML comment, and fenced
#: code blocks.
_BOLD_HEADER_RE = re.compile(
    r"^[ ]{0,3}(?:>\s*)*(?:(?:[-*+]|\d+\.)\s+)?(?:\*\*((?:[^*]|\*(?!\*))+?)\*\*|__((?:[^_]|_(?!_))+)__)(.*)$"
)
_SUBHEADING_RE = re.compile(r"^[ ]{0,3}(?:>\s*)*#{2,6}\s+(.+?)\s*$")

#: Non-`Cf` Unicode `Default_Ignorable_Code_Point` ranges (combined with
#: `unicodedata.category(ch) in ("Cf", "Cc", "Cs")` and non-ASCII `Zs` spaces
#: to reject every invisible, control, tab, or non-ASCII space character on
#: non-verbatim lines).
_DEFAULT_IGNORABLE_NON_CF_RANGES: tuple[tuple[int, int], ...] = (
    (0x034F, 0x034F),
    (0x115F, 0x1160),
    (0x17B4, 0x17B5),
    (0x180B, 0x180D),
    (0x180F, 0x180F),
    (0x3164, 0x3164),
    (0xFE00, 0xFE0F),
    (0xFFA0, 0xFFA0),
    (0xE0100, 0xE01EF),
)


#: CommonMark line endings ONLY (CR, LF, CRLF). Never split Markdown on
#: Unicode line/paragraph separators (`U+2028`, `U+2029`) or C0/C1 controls
#: (`U+0085`, `U+000B`, `U+000C`, `U+001C..U+001E`), which Python's
#: `str.splitlines()` splits on before per-line validation can see them.
_COMMONMARK_LINE_SPLIT_RE = re.compile(r"\r\n|\n|\r")


def _has_invisible_prefix(raw: str) -> bool:
    """True if a non-verbatim Markdown line contains Unicode Cf/Cc/Cs/Zl/Zp, Default_Ignorable, or non-ASCII Zs."""
    for ch in raw:
        if ch in ("\n", "\r"):
            continue
        cat = unicodedata.category(ch)
        if cat in ("Cf", "Cc", "Cs", "Zl", "Zp"):
            return True
        if cat == "Zs" and ch != " ":
            return True
        cp = ord(ch)
        if any(lo <= cp <= hi for lo, hi in _DEFAULT_IGNORABLE_NON_CF_RANGES):
            return True
    return False
_SETEXT_UNDERLINE_RE = re.compile(r"^[ ]{0,3}(=+|-+)[ \t]*$")
_STATUS_KEPT_RE = re.compile(r"^[ ]{0,3}kept by(?P<reading>\s*\([^)]*\))?:\s*(?P<body>.*)$")
_STATUS_OWED_RE = re.compile(r"^[ ]{0,3}OWED:\s*(.*)$")
_STATUS_REPLACED_RE = re.compile(r"^[ ]{0,3}replaced:\s*(.*)$")
_NON_CONTINUATION_RE = re.compile(r"^[ ]{0,3}changed by:\s*")

_PLACEHOLDER_REASONS = frozenset({"", "tbd", "n/a", "na", "todo", "none"})
_IDENT_PART_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_PY_FILE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:(?:\.\./|/)+[\w./-]*|[\w./-]+/)?[\w-]+\.py)"
    r"(?P<close_bt>`)?"
    r"(?:(?P<colons>::(?P<colon_sym>[^\s,;|`)\]]*))"
    r"|(?P<bad_attach>(?::(?!:)|\.(?=[A-Za-z_]))[^\s,;|`)\]]*)"
    r"|\s+(?P<sym_open_bt>`)?(?P<space_sym>[A-Za-z_][\w]*(?:(?:::|\.)[A-Za-z0-9_.:]*)*)(?P<sym_close_bt>`)?)?"
)
_WEB_FILE_RE = re.compile(
    r"(?<![\w./-])"
    r"(?P<path>(?:(?:\.\./|/)+[\w./-]*|[\w./-]+/)?(?:[\w-]+\.)+(?:test|spec)\.[tj]sx?)"
    r"(?![\w-])"
)
_BACKTICK_SYM_RE = re.compile(
    r"`(?P<sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:\.|::)[A-Za-z0-9_.:]*)*)`"
)
_CHAINED_SYM_RE = re.compile(
    r"(?:,|\band\b)\s*(?:"
    r"`(?P<bt_sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:\.|::)[A-Za-z0-9_.:]*)*)`"
    r"|(?P<plain_sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:\.|::)[A-Za-z0-9_.:]*)+)"
    r"|(?P<bare_sym>test_[A-Za-z0-9_]+|[A-Z][a-z0-9_]+[A-Z][A-Za-z0-9_]*)"
    r")"
)
_ANY_QUALIFIED_SYM_RE = re.compile(
    r"(?<![\w./-])(?P<sym>[A-Za-z_][A-Za-z0-9_]*(?:(?:::|\.)[A-Za-z0-9_.:]*)+)(?![\w-])"
)

#: Exact documented non-citation annotations allowed on `kept by:` lines.
_KEPT_BY_ALLOWED_ANNOTATIONS_RE = re.compile(
    r"\(\+\d+\s+more\)"
    r"|\(module text\)"
    r"|\[cited in module text only\]"
    r"|\[some give the number without its date;[^\]]*\]"
)
_KEPT_BY_READING_NOTE_RE = re.compile(r"\(the whole behaviour, by its name:[^)]*\)")

_MIN_WEB_TITLE_PREFIX_LEN = 6

#: Persistent Node script using `web/node_modules/typescript` (TSX AST compiler API)
#: to inspect Vitest files with exact JSX, template, comment, option-object,
#: `.only`, empty `.each([])`, and runtime `ctx.skip()` semantics.
_TS_VITEST_WORKER_JS = r"""
const readline = require('readline');
const ts = require(process.argv[1]);

const ROOTS = new Set(['it', 'test', 'describe', 'suite']);
const HOOK_ROOTS = new Set(['beforeEach', 'beforeAll']);
const ALL_API_ROOTS = new Set(['it', 'test', 'describe', 'suite', 'beforeEach', 'beforeAll']);
const TEST_ROOTS = new Set(['it', 'test']);
const SUITE_ROOTS = new Set(['describe', 'suite']);
const ACTIVE_TEST_MODS = new Set(['each', 'for', 'concurrent', 'sequential']);
const SKIP_SUITE_MODS = new Set(['skip', 'todo', 'fails', 'skipIf', 'runIf']);
const INACTIVE_OPTION_KEYS = new Set(['skip', 'todo', 'fails']);
const VITEST_MODULES = new Set(['vitest', 'vitest/suite', '@vitest/runner']);
const GLOBAL_ROOTS = new Set(['globalThis', 'window', 'self']);

function unwrapParens(node) {
  let cur = node;
  while (cur && (ts.isParenthesizedExpression(cur) || ts.isAsExpression(cur)
         || ts.isSatisfiesExpression(cur) || ts.isNonNullExpression(cur)
         || ts.isTypeAssertionExpression(cur))) {
    cur = cur.expression;
  }
  return cur;
}

function evalStaticJsBool(node) {
  const cur = unwrapParens(node);
  if (!cur) return null;
  if (cur.kind === ts.SyntaxKind.TrueKeyword) return true;
  if (cur.kind === ts.SyntaxKind.FalseKeyword) return false;
  if (ts.isNumericLiteral(cur)) return Number(cur.text) !== 0;
  if (ts.isStringLiteral(cur) || ts.isNoSubstitutionTemplateLiteral(cur)) return cur.text.length > 0;
  if (ts.isPrefixUnaryExpression(cur) && cur.operator === ts.SyntaxKind.ExclamationToken) {
    const inner = evalStaticJsBool(cur.operand);
    return inner === null ? null : !inner;
  }
  return null;
}

function collectLocalDecls(statements, vitestAliases, vitestNamespaces) {
  const locals = new Set();
  for (const stmt of statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name) {
      locals.add(stmt.name.text);
    } else if (ts.isClassDeclaration(stmt) && stmt.name) {
      locals.add(stmt.name.text);
    } else if (ts.isVariableStatement(stmt)) {
      const isDeclare = stmt.modifiers && stmt.modifiers.some(m => m.kind === ts.SyntaxKind.DeclareKeyword);
      if (!isDeclare) {
        for (const decl of stmt.declarationList.declarations) {
          collectBindingNames(decl.name, locals);
        }
      }
    } else if (ts.isImportDeclaration(stmt) && stmt.importClause) {
      const spec = stmt.moduleSpecifier && ts.isStringLiteral(stmt.moduleSpecifier) ? stmt.moduleSpecifier.text : '';
      if (!VITEST_MODULES.has(spec)) {
        if (stmt.importClause.name) locals.add(stmt.importClause.name.text);
        const nb = stmt.importClause.namedBindings;
        if (nb && ts.isNamespaceImport(nb)) locals.add(nb.name.text);
        if (nb && ts.isNamedImports(nb)) {
          for (const el of nb.elements) locals.add(el.name.text);
        }
      }
    }
  }
  return locals;
}

function collectBindingNames(nameNode, out) {
  if (!nameNode) return;
  if (ts.isIdentifier(nameNode)) {
    out.add(nameNode.text);
  } else if (ts.isObjectBindingPattern(nameNode) || ts.isArrayBindingPattern(nameNode)) {
    for (const el of nameNode.elements) {
      if (ts.isBindingElement(el)) collectBindingNames(el.name, out);
    }
  }
}

function parseVitestChain(expr, shadowed, vitestAliases, vitestNamespaces, allowGlobalRoot = false) {
  const mods = [];
  const curriedCalls = [];
  let usedElementAccess = false;
  let cur = unwrapParens(expr);
  while (cur) {
    if (ts.isIdentifier(cur)) {
      if (shadowed.has(cur.text)) return null;
      const mapped = vitestAliases.has(cur.text) ? vitestAliases.get(cur.text) : cur.text;
      if (ALL_API_ROOTS.has(mapped)) {
        mods.reverse();
        curriedCalls.reverse();
        return { rootName: mapped, mods, curriedCalls, usedElementAccess };
      }
      return null;
    }
    if (ts.isPropertyAccessExpression(cur)) {
      const left = unwrapParens(cur.expression);
      const isNs = ts.isIdentifier(left) && vitestNamespaces.has(left.text) && !shadowed.has(left.text);
      const isGlob = allowGlobalRoot && ts.isIdentifier(left) && GLOBAL_ROOTS.has(left.text) && !shadowed.has(left.text);
      if (isNs || isGlob) {
        const propName = cur.name.text;
        if (ALL_API_ROOTS.has(propName)) {
          mods.reverse();
          curriedCalls.reverse();
          return { rootName: propName, mods, curriedCalls, usedElementAccess };
        }
        return null;
      }
      mods.push(cur.name.text);
      cur = left;
      continue;
    }
    if (ts.isElementAccessExpression(cur)) {
      usedElementAccess = true;
      const left = unwrapParens(cur.expression);
      const arg = unwrapParens(cur.argumentExpression);
      const key = (arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)))
        ? arg.text
        : '[dynamic]';
      const isNs = ts.isIdentifier(left) && vitestNamespaces.has(left.text) && !shadowed.has(left.text);
      const isGlob = allowGlobalRoot && ts.isIdentifier(left) && GLOBAL_ROOTS.has(left.text) && !shadowed.has(left.text);
      if (isNs || isGlob) {
        if (ALL_API_ROOTS.has(key)) {
          mods.reverse();
          curriedCalls.reverse();
          return { rootName: key, mods, curriedCalls, usedElementAccess };
        }
        return null;
      }
      mods.push(key);
      cur = left;
      continue;
    }
    if (ts.isCallExpression(cur)) {
      curriedCalls.push({ kind: 'call', args: Array.from(cur.arguments) });
      cur = unwrapParens(cur.expression);
      continue;
    }
    if (ts.isTaggedTemplateExpression(cur)) {
      curriedCalls.push({ kind: 'template', template: cur.template });
      cur = unwrapParens(cur.tag);
      continue;
    }
    return null;
  }
  return null;
}

function isContinuationOfVitestCall(callNode) {
  let p = callNode.parent;
  while (p && (ts.isParenthesizedExpression(p) || ts.isNonNullExpression(p))) {
    p = p.parent;
  }
  if (!p) return false;
  if (ts.isCallExpression(p) && unwrapParens(p.expression) === callNode) return true;
  if (ts.isTaggedTemplateExpression(p) && unwrapParens(p.tag) === callNode) return true;
  if (ts.isPropertyAccessExpression(p) && unwrapParens(p.expression) === callNode) return true;
  if (ts.isElementAccessExpression(p) && unwrapParens(p.expression) === callNode) return true;
  return false;
}

function isProvablyNonEmptyTableArg(curried) {
  // Strict positive allowlist for `.each(...)`/`.for(...)`: require a provably
  // non-empty inline ArrayLiteralExpression (at least one non-spread element)
  // or non-empty template table.
  if (curried.kind === 'call') {
    if (curried.args.length === 1) {
      const arg = unwrapParens(curried.args[0]);
      if (ts.isArrayLiteralExpression(arg) && arg.elements.some(e => !ts.isSpreadElement(e))) {
        return true;
      }
    }
    return false;
  }
  if (curried.kind === 'template') {
    const tpl = curried.template;
    if (ts.isNoSubstitutionTemplateLiteral(tpl)) {
      const nonEmptyLines = tpl.text.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
      return nonEmptyLines.length > 1;
    }
    return false;
  }
  return false;
}

function skipWrappersUp(node) {
  let cur = node;
  while (cur && cur.parent && (
    ts.isParenthesizedExpression(cur.parent)
    || ts.isAsExpression(cur.parent)
    || ts.isNonNullExpression(cur.parent)
    || ts.isSatisfiesExpression(cur.parent)
    || ts.isTypeAssertionExpression(cur.parent)
  )) {
    cur = cur.parent;
  }
  return cur;
}

function isNonValueIdentPosition(node) {
  const p = node.parent;
  if (!p) return true;
  if (ts.isPropertyAccessExpression(p) && p.name === node) return true;
  if (ts.isPropertyAssignment(p) && p.name === node) return true;
  if (ts.isBindingElement(p) && (p.propertyName === node || p.name === node)) return true;
  if (ts.isParameter(p) && p.name === node) return true;
  if ((ts.isFunctionDeclaration(p) || ts.isFunctionExpression(p) || ts.isClassDeclaration(p)
       || ts.isClassExpression(p) || ts.isMethodDeclaration(p) || ts.isPropertyDeclaration(p)
       || ts.isGetAccessorDeclaration(p) || ts.isSetAccessorDeclaration(p)
       || ts.isInterfaceDeclaration(p) || ts.isTypeAliasDeclaration(p)
       || ts.isEnumDeclaration(p) || ts.isEnumMember(p) || ts.isTypeParameterDeclaration(p))
      && p.name === node) return true;
  if (ts.isImportClause(p) || ts.isNamespaceImport(p) || ts.isImportSpecifier(p)
      || ts.isExportSpecifier(p) || ts.isLabeledStatement(p) || ts.isBreakOrContinueStatement(p)) return true;
  if (ts.isJsxAttribute(p) && p.name === node) return true;
  if ((ts.isJsxOpeningElement(p) || ts.isJsxClosingElement(p) || ts.isJsxSelfClosingElement(p))
      && p.tagName === node) return true;
  return false;
}

function collectMutatedIdents(sf) {
  // Closed positive allowlist: mark an identifier untrusted (`mutated`) unless
  // EVERY reference to it in the file is one of:
  //   1. its own `VariableDeclaration.name`
  //   2. `ForOfStatement.expression`
  //   3. arg 0 of `Object.entries` / `Object.keys` / `Object.values`
  const mutated = new Set();
  function isSafeObjectReadCall(callNode) {
    const callee = unwrapParens(callNode.expression);
    if (!ts.isPropertyAccessExpression(callee)) return false;
    const obj = unwrapParens(callee.expression);
    const prop = callee.name.text;
    return ts.isIdentifier(obj) && obj.text === 'Object'
      && (prop === 'entries' || prop === 'keys' || prop === 'values');
  }
  function walk(node) {
    if (!node || ts.isTypeNode(node)) return;
    if (ts.isIdentifier(node)) {
      if (ts.isVariableDeclaration(node.parent) && node.parent.name === node) {
        return;
      }
      if (isNonValueIdentPosition(node)) {
        return;
      }
      const wrapped = skipWrappersUp(node);
      const p = wrapped.parent;
      const isAllowed = Boolean(
        p && (
          (ts.isForOfStatement(p) && p.expression === wrapped)
          || (ts.isCallExpression(p) && p.arguments.length >= 1 && p.arguments[0] === wrapped && isSafeObjectReadCall(p))
        )
      );
      if (!isAllowed) {
        mutated.add(node.text);
      }
      return;
    }
    ts.forEachChild(node, walk);
  }
  walk(sf);
  return mutated;
}

function collectNonEmptyConstDecls(statements, prevArrays, prevObjects, mutatedIdents) {
  const nonEmptyArrays = new Set(prevArrays);
  const nonEmptyObjects = new Set(prevObjects);
  for (const stmt of statements) {
    if (!ts.isVariableStatement(stmt)) continue;
    const isConst = (stmt.declarationList.flags & ts.NodeFlags.Const) !== 0;
    for (const decl of stmt.declarationList.declarations) {
      if (!ts.isIdentifier(decl.name)) continue;
      const name = decl.name.text;
      nonEmptyArrays.delete(name);
      nonEmptyObjects.delete(name);
      if (!isConst || !decl.initializer || mutatedIdents.has(name)) continue;
      const init = unwrapParens(decl.initializer);
      if (ts.isArrayLiteralExpression(init) && init.elements.some(e => !ts.isSpreadElement(e))) {
        nonEmptyArrays.add(name);
      } else if (ts.isObjectLiteralExpression(init) && init.properties.some(p => !ts.isSpreadAssignment(p))) {
        nonEmptyObjects.add(name);
      }
    }
  }
  return { nonEmptyArrays, nonEmptyObjects };
}

function isProvablyNonEmptyIterable(expr, nonEmptyArrays, nonEmptyObjects) {
  const cur = unwrapParens(expr);
  if (!cur) return false;
  if (ts.isArrayLiteralExpression(cur)) {
    return cur.elements.some(e => !ts.isSpreadElement(e));
  }
  if (ts.isIdentifier(cur)) {
    return nonEmptyArrays.has(cur.text);
  }
  if (ts.isCallExpression(cur) && cur.arguments.length >= 1) {
    const callee = unwrapParens(cur.expression);
    if (ts.isPropertyAccessExpression(callee)) {
      const obj = unwrapParens(callee.expression);
      const prop = callee.name.text;
      if (ts.isIdentifier(obj) && obj.text === 'Object'
          && (prop === 'entries' || prop === 'keys' || prop === 'values')) {
        const arg = unwrapParens(cur.arguments[0]);
        if (ts.isObjectLiteralExpression(arg)) {
          return arg.properties.some(p => !ts.isSpreadAssignment(p));
        }
        if (ts.isIdentifier(arg)) {
          return nonEmptyObjects.has(arg.text);
        }
      }
    }
  }
  return false;
}

function extractTitle(node) {
  const cur = unwrapParens(node);
  if (!cur) return { text: '', hasExpr: false, valid: false };
  if (ts.isStringLiteral(cur) || ts.isNoSubstitutionTemplateLiteral(cur)) {
    return { text: cur.text, hasExpr: false, valid: true };
  }
  if (ts.isTemplateExpression(cur)) {
    let text = cur.head.text;
    for (const span of cur.templateSpans) {
      text += span.literal.text;
    }
    return { text, hasExpr: true, valid: true };
  }
  if (ts.isBinaryExpression(cur) && cur.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const left = extractTitle(cur.left);
    const right = extractTitle(cur.right);
    if (left.valid && right.valid) {
      return { text: left.text + right.text, hasExpr: left.hasExpr || right.hasExpr, valid: true };
    }
  }
  return { text: '', hasExpr: false, valid: false };
}

function isCallableArg(node) {
  // Strict positive allowlist: callback MUST be an inline arrow function or function expression.
  const cur = unwrapParens(node);
  return Boolean(cur && (ts.isArrowFunction(cur) || ts.isFunctionExpression(cur)));
}

function hasUnconditionalCtxSkip(fnNode, strictCtxParamIndex = 0) {
  // Strict positive allowlist: fail closed on ANY `.skip`, `['skip']`, dynamic
  // bracket access, computed/rest destructuring, or alias of a callback parameter
  // (plus call-argument forwarding for true TestContext parameters).
  const cur = unwrapParens(fnNode);
  if (!cur || (!ts.isArrowFunction(cur) && !ts.isFunctionExpression(cur))) return false;
  const isFnExpr = ts.isFunctionExpression(cur);
  if (!isFnExpr && (!cur.parameters || cur.parameters.length === 0)) return false;
  const ctxIdents = new Set();
  const strictCtxIdents = new Set();
  const destructuredSkips = new Set();
  if (isFnExpr) {
    ctxIdents.add('arguments');
    if (strictCtxParamIndex !== null) strictCtxIdents.add('arguments');
  }
  for (let idx = 0; idx < cur.parameters.length; idx++) {
    const param = cur.parameters[idx];
    const isStrictCtx = strictCtxParamIndex !== null && idx >= strictCtxParamIndex;
    if (ts.isIdentifier(param.name)) {
      ctxIdents.add(param.name.text);
      if (isStrictCtx) strictCtxIdents.add(param.name.text);
    } else if (ts.isObjectBindingPattern(param.name)) {
      for (const elem of param.name.elements) {
        if (elem.dotDotDotToken) {
          if (ts.isIdentifier(elem.name)) {
            ctxIdents.add(elem.name.text);
            if (isStrictCtx) strictCtxIdents.add(elem.name.text);
          } else {
            return true;
          }
          continue;
        }
        const propName = elem.propertyName
          ? getPropertyKeyName(elem.propertyName)
          : (ts.isIdentifier(elem.name) ? elem.name.text : null);
        if (propName === null) {
          return true;
        }
        if (propName === 'skip') {
          if (ts.isIdentifier(elem.name)) {
            destructuredSkips.add(elem.name.text);
          } else {
            return true;
          }
        }
      }
    }
  }
  if (ctxIdents.size === 0 && destructuredSkips.size === 0) return false;

  // Propagate local aliases (`const c = ctx`, `let c; c = ctx`, `{ ...r } = ctx`) to a fixed point.
  let aliasChanged = true;
  while (aliasChanged) {
    aliasChanged = false;
    function collectAliases(node) {
      if (!node || ts.isTypeNode(node)) return;
      if (ts.isVariableDeclaration(node) && node.initializer) {
        const init = unwrapParens(node.initializer);
        if (ts.isIdentifier(init) && ctxIdents.has(init.text)) {
          const isStrict = strictCtxIdents.has(init.text);
          if (ts.isIdentifier(node.name)) {
            if (!ctxIdents.has(node.name.text)) {
              ctxIdents.add(node.name.text);
              aliasChanged = true;
            }
            if (isStrict && !strictCtxIdents.has(node.name.text)) {
              strictCtxIdents.add(node.name.text);
              aliasChanged = true;
            }
          } else if (ts.isObjectBindingPattern(node.name)) {
            for (const elem of node.name.elements) {
              if (elem.dotDotDotToken && ts.isIdentifier(elem.name)) {
                if (!ctxIdents.has(elem.name.text)) {
                  ctxIdents.add(elem.name.text);
                  aliasChanged = true;
                }
                if (isStrict && !strictCtxIdents.has(elem.name.text)) {
                  strictCtxIdents.add(elem.name.text);
                  aliasChanged = true;
                }
              }
            }
          }
        }
      } else if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
        const rhs = unwrapParens(node.right);
        const lhs = unwrapParens(node.left);
        if (ts.isIdentifier(rhs) && ctxIdents.has(rhs.text) && ts.isIdentifier(lhs)) {
          if (!ctxIdents.has(lhs.text)) {
            ctxIdents.add(lhs.text);
            aliasChanged = true;
          }
          if (strictCtxIdents.has(rhs.text) && !strictCtxIdents.has(lhs.text)) {
            strictCtxIdents.add(lhs.text);
            aliasChanged = true;
          }
        }
      }
      ts.forEachChild(node, collectAliases);
    }
    for (const param of cur.parameters) {
      collectAliases(param);
    }
    collectAliases(cur.body);
  }

  let foundSkip = false;
  function isSafeStrictCtxUse(idNode) {
    // Closed positive allowlist for `strictCtxIdents` references: allow ONLY
    //   1. `ctx.<non-skip>` direct property read
    //   2. `ctx['<non-skip>']` direct string-literal element read
    //   3. `const { a, b } = ctx` destructuring with no rest, no computed property, and no `skip`
    const wrapped = skipWrappersUp(idNode);
    const p = wrapped.parent;
    if (!p) return false;
    if (ts.isPropertyAccessExpression(p) && p.expression === wrapped) {
      return p.name.text !== 'skip';
    }
    if (ts.isElementAccessExpression(p) && p.expression === wrapped) {
      const arg = unwrapParens(p.argumentExpression);
      return Boolean(arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)) && arg.text !== 'skip');
    }
    if (ts.isVariableDeclaration(p) && p.initializer === wrapped && ts.isObjectBindingPattern(p.name)) {
      for (const elem of p.name.elements) {
        if (elem.dotDotDotToken) return false;
        if (elem.propertyName && ts.isComputedPropertyName(elem.propertyName)) return false;
        const propName = elem.propertyName
          ? getPropertyKeyName(elem.propertyName)
          : (ts.isIdentifier(elem.name) ? elem.name.text : null);
        if (propName === null || propName === 'skip') return false;
      }
      return true;
    }
    return false;
  }

  function walk(node) {
    if (foundSkip || !node || ts.isTypeNode(node)) return;
    if (ts.isIdentifier(node)) {
      if (!isNonValueIdentPosition(node)) {
        if (destructuredSkips.has(node.text) || (isFnExpr && node.text === 'arguments')) {
          foundSkip = true;
          return;
        }
        if (strictCtxIdents.has(node.text)) {
          if (!isSafeStrictCtxUse(node)) {
            foundSkip = true;
            return;
          }
        }
      }
    } else if (ts.isPropertyAccessExpression(node)) {
      const left = unwrapParens(node.expression);
      if (ts.isIdentifier(left) && ctxIdents.has(left.text) && node.name.text === 'skip') {
        foundSkip = true;
        return;
      }
    } else if (ts.isElementAccessExpression(node)) {
      const left = unwrapParens(node.expression);
      if (ts.isIdentifier(left) && ctxIdents.has(left.text)) {
        const arg = unwrapParens(node.argumentExpression);
        if (!arg || (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg) ? arg.text === 'skip' : true)) {
          foundSkip = true;
          return;
        }
      }
    } else if (ts.isVariableDeclaration(node) && ts.isObjectBindingPattern(node.name) && node.initializer) {
      const init = unwrapParens(node.initializer);
      if (ts.isIdentifier(init) && ctxIdents.has(init.text)) {
        for (const elem of node.name.elements) {
          if (elem.dotDotDotToken) continue;
          const propName = elem.propertyName
            ? getPropertyKeyName(elem.propertyName)
            : (ts.isIdentifier(elem.name) ? elem.name.text : null);
          if (propName === null || propName === 'skip') {
            foundSkip = true;
            return;
          }
        }
      }
    }
    ts.forEachChild(node, walk);
  }
  for (const param of cur.parameters) {
    walk(param);
  }
  walk(cur.body);
  return foundSkip;
}

function getPropertyKeyName(nameNode) {
  if (!nameNode) return null;
  if (ts.isIdentifier(nameNode) || ts.isStringLiteral(nameNode) || ts.isNoSubstitutionTemplateLiteral(nameNode)) {
    return nameNode.text;
  }
  if (ts.isComputedPropertyName(nameNode)) {
    const expr = unwrapParens(nameNode.expression);
    if (expr && (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr))) {
      return expr.text;
    }
  }
  return null;
}

function inspectOptions(optNode) {
  let hasOnly = false;
  let inactive = false;
  for (const prop of optNode.properties) {
    if (!ts.isPropertyAssignment(prop) && !ts.isShorthandPropertyAssignment(prop)) {
      hasOnly = true;
      inactive = true;
      continue;
    }
    const key = getPropertyKeyName(prop.name);
    if (key === null) {
      hasOnly = true;
      inactive = true;
      continue;
    }
    const init = ts.isPropertyAssignment(prop) ? unwrapParens(prop.initializer) : null;
    const isFalse = init !== null && init.kind === ts.SyntaxKind.FalseKeyword;
    if (key === 'only' && !isFalse) {
      hasOnly = true;
    } else if (INACTIVE_OPTION_KEYS.has(key) && !isFalse) {
      inactive = true;
    } else if (key === 'tags') {
      inactive = true;
    }
  }
  return { hasOnly, inactive };
}

function extractCallOptionsAndFn(args) {
  // Strict positive options allowlist:
  // - (title, fn)
  // - (title, fn, numericTimeout)
  // - (title, { inlineObjectLiteral }, fn)
  // - (title, fn, { inlineObjectLiteral })
  // Any non-literal options argument (e.g., variable `opts`) sets `unreadableOptions = true`.
  const optionNodes = [];
  let fnNode = null;
  let unreadableOptions = false;
  if (args.length < 2) {
    return { optionNodes, fnNode: null, unreadableOptions: false };
  }
  const arg1 = unwrapParens(args[1]);
  const arg2 = args.length >= 3 ? unwrapParens(args[2]) : null;
  if (ts.isObjectLiteralExpression(arg1)) {
    optionNodes.push(arg1);
    fnNode = arg2;
  } else if (ts.isArrowFunction(arg1) || ts.isFunctionExpression(arg1)) {
    fnNode = arg1;
    if (arg2) {
      if (ts.isObjectLiteralExpression(arg2)) {
        optionNodes.push(arg2);
      } else if (!ts.isNumericLiteral(arg2)) {
        unreadableOptions = true;
      }
    }
  } else if (arg2 && (ts.isArrowFunction(arg2) || ts.isFunctionExpression(arg2))) {
    // Pattern `it('title', optsVar, () => {})` -> unreadable non-literal options!
    unreadableOptions = true;
    fnNode = arg2;
  } else {
    fnNode = arg1;
    if (arg2) {
      if (ts.isObjectLiteralExpression(arg2)) {
        optionNodes.push(arg2);
      } else if (!ts.isNumericLiteral(arg2)) {
        unreadableOptions = true;
      }
    }
  }
  return { optionNodes, fnNode, unreadableOptions };
}

function inspectSource(source, filename) {
  const sf = ts.createSourceFile(filename || 'test.tsx', source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  if (sf.parseDiagnostics && sf.parseDiagnostics.length > 0) {
    const d = sf.parseDiagnostics[0];
    const msg = ts.flattenDiagnosticMessageText(d.messageText, ' ');
    return { parse_error: msg, has_active: false, has_only: false, only_forms: [], active_titles: [] };
  }

  let hasActive = false;
  let hasOnly = false;
  const onlyForms = [];
  const activeTitles = [];

  const vitestAliases = new Map();
  const vitestNamespaces = new Set();
  for (const stmt of sf.statements) {
    if (ts.isImportDeclaration(stmt) && stmt.importClause) {
      const spec = stmt.moduleSpecifier && ts.isStringLiteral(stmt.moduleSpecifier) ? stmt.moduleSpecifier.text : '';
      if (VITEST_MODULES.has(spec)) {
        const nb = stmt.importClause.namedBindings;
        if (nb && ts.isNamespaceImport(nb)) {
          vitestNamespaces.add(nb.name.text);
        } else if (nb && ts.isNamedImports(nb)) {
          for (const el of nb.elements) {
            const orig = el.propertyName ? el.propertyName.text : el.name.text;
            if (ALL_API_ROOTS.has(orig)) {
              vitestAliases.set(el.name.text, orig);
            }
          }
        }
      }
    }
  }

  const topShadowed = collectLocalDecls(sf.statements, vitestAliases, vitestNamespaces);

  function blockHasSkippingHook(statements, shadowed) {
    for (const stmt of statements) {
      if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)) {
        break;
      }
      if (ts.isExpressionStatement(stmt)) {
        const expr = unwrapParens(stmt.expression);
        if (expr && ts.isCallExpression(expr)) {
          const chain = parseVitestChain(expr.expression, shadowed, vitestAliases, vitestNamespaces);
          if (chain && HOOK_ROOTS.has(chain.rootName) && expr.arguments.length >= 1) {
            if (hasUnconditionalCtxSkip(expr.arguments[0], 0)) {
              return true;
            }
          }
        }
      } else if (ts.isBlock(stmt)) {
        const innerLocals = collectLocalDecls(stmt.statements, vitestAliases, vitestNamespaces);
        const innerShadowed = innerLocals.size > 0 ? new Set([...shadowed, ...innerLocals]) : shadowed;
        if (blockHasSkippingHook(stmt.statements, innerShadowed)) {
          return true;
        }
      } else if (ts.isTryStatement(stmt)) {
        const tryLocals = collectLocalDecls(stmt.tryBlock.statements, vitestAliases, vitestNamespaces);
        const tryShadowed = tryLocals.size > 0 ? new Set([...shadowed, ...tryLocals]) : shadowed;
        if (blockHasSkippingHook(stmt.tryBlock.statements, tryShadowed)) {
          return true;
        }
        if (stmt.finallyBlock) {
          const finLocals = collectLocalDecls(stmt.finallyBlock.statements, vitestAliases, vitestNamespaces);
          const finShadowed = finLocals.size > 0 ? new Set([...shadowed, ...finLocals]) : shadowed;
          if (blockHasSkippingHook(stmt.finallyBlock.statements, finShadowed)) {
            return true;
          }
        }
      } else if (ts.isIfStatement(stmt)) {
        const cond = evalStaticJsBool(stmt.expression);
        const branch = cond === true ? stmt.thenStatement : (cond === false ? stmt.elseStatement : null);
        if (branch) {
          const branchStmts = ts.isBlock(branch) ? branch.statements : [branch];
          if (blockHasSkippingHook(branchStmts, shadowed)) {
            return true;
          }
        }
      }
    }
    return false;
  }

  function isBareVitestRoot(expr, shadowed) {
    const cur = unwrapParens(expr);
    if (!cur || ts.isCallExpression(cur) || ts.isTaggedTemplateExpression(cur)) return false;
    const chain = parseVitestChain(cur, shadowed, vitestAliases, vitestNamespaces, true);
    return Boolean(chain && ROOTS.has(chain.rootName) && chain.curriedCalls.length === 0);
  }

  function scanOnlyOnly(node, shadowed) {
    if (ts.isTypeNode(node)) return;
    let nextShadowed = shadowed;
    if (ts.isBlock(node)) {
      const locals = collectLocalDecls(node.statements, vitestAliases, vitestNamespaces);
      if (locals.size > 0) nextShadowed = new Set([...shadowed, ...locals]);
    } else if (ts.isArrowFunction(node) || ts.isFunctionExpression(node) || ts.isFunctionDeclaration(node)) {
      const pNames = new Set();
      for (const p of node.parameters) collectBindingNames(p.name, pNames);
      if (pNames.size > 0) nextShadowed = new Set([...shadowed, ...pNames]);
    }
    if (ts.isPropertyAccessExpression(node) && node.name.text === 'only') {
      const chain = parseVitestChain(node, nextShadowed, vitestAliases, vitestNamespaces, true);
      if (chain && ROOTS.has(chain.rootName)) {
        hasOnly = true;
        onlyForms.push(`${chain.rootName}.${chain.mods.join('.')}`);
      }
    } else if (ts.isElementAccessExpression(node)) {
      const chain = parseVitestChain(node, nextShadowed, vitestAliases, vitestNamespaces, true);
      if (chain && ROOTS.has(chain.rootName)) {
        if (chain.mods.includes('only') || chain.mods.includes('[dynamic]')) {
          hasOnly = true;
          onlyForms.push(`${chain.rootName}.${chain.mods.join('.')}`);
        }
      }
    } else if (ts.isVariableDeclaration(node) && node.initializer) {
      if (ts.isObjectBindingPattern(node.name)) {
        const chain = parseVitestChain(node.initializer, nextShadowed, vitestAliases, vitestNamespaces, true);
        if (chain && ROOTS.has(chain.rootName)) {
          for (const elem of node.name.elements) {
            if (elem.dotDotDotToken) {
              hasOnly = true;
              onlyForms.push(`${chain.rootName}({ ...rest })`);
              continue;
            }
            const key = elem.propertyName
              ? getPropertyKeyName(elem.propertyName)
              : (ts.isIdentifier(elem.name) ? elem.name.text : null);
            if (key === null || key === 'only') {
              hasOnly = true;
              onlyForms.push(`${chain.rootName}({ ${key ?? '[dynamic]'} })`);
            }
          }
        }
      } else if (isBareVitestRoot(node.initializer, nextShadowed)) {
        hasOnly = true;
        onlyForms.push('<aliased vitest root>');
      }
    } else if (ts.isBinaryExpression(node)
        && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
        && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment
        && isBareVitestRoot(node.right, nextShadowed)) {
      hasOnly = true;
      onlyForms.push('<assigned vitest root>');
    } else if (ts.isPropertyAssignment(node) && isBareVitestRoot(node.initializer, nextShadowed)) {
      hasOnly = true;
      onlyForms.push('<stored vitest root>');
    } else if (ts.isShorthandPropertyAssignment(node) && isBareVitestRoot(node.name, nextShadowed)) {
      hasOnly = true;
      onlyForms.push('<stored vitest root>');
    } else if (ts.isArrayLiteralExpression(node)) {
      for (const el of node.elements) {
        if (isBareVitestRoot(ts.isSpreadElement(el) ? el.expression : el, nextShadowed)) {
          hasOnly = true;
          onlyForms.push('<array-stored vitest root>');
        }
      }
    } else if (ts.isReturnStatement(node) && node.expression && isBareVitestRoot(node.expression, nextShadowed)) {
      hasOnly = true;
      onlyForms.push('<returned vitest root>');
    } else if (ts.isCallExpression(node)) {
      for (const arg of node.arguments) {
        if (isBareVitestRoot(ts.isSpreadElement(arg) ? arg.expression : arg, nextShadowed)) {
          hasOnly = true;
          onlyForms.push('<escaped vitest root arg>');
        }
      }
      if (!isContinuationOfVitestCall(node)) {
        const chain = parseVitestChain(node.expression, nextShadowed, vitestAliases, vitestNamespaces, true);
        if (chain && ROOTS.has(chain.rootName)) {
          if (chain.mods.includes('only') || chain.mods.includes('[dynamic]')) {
            hasOnly = true;
            onlyForms.push(`${chain.rootName}.${chain.mods.join('.')}`);
          }
          const { optionNodes, unreadableOptions } = extractCallOptionsAndFn(Array.from(node.arguments));
          if (unreadableOptions) {
            hasOnly = true;
            onlyForms.push(`${chain.rootName}(<non-literal options>)`);
          }
          for (const optNode of optionNodes) {
            const optRes = inspectOptions(optNode);
            if (optRes.hasOnly) {
              hasOnly = true;
              onlyForms.push(`${chain.rootName}({ only: true })`);
            }
          }
        }
      }
    }
    ts.forEachChild(node, child => scanOnlyOnly(child, nextShadowed));
  }

  function visitCall(callNode, skippedDepth, shadowed, nonEmptyArrays, nonEmptyObjects) {
    const chain = parseVitestChain(callNode.expression, shadowed, vitestAliases, vitestNamespaces);
    if (!chain || !ROOTS.has(chain.rootName)) return;
    const { rootName, mods, curriedCalls, usedElementAccess } = chain;
    if (mods.includes('only') || mods.includes('[dynamic]')) {
      hasOnly = true;
      onlyForms.push(`${rootName}.${mods.join('.')}`);
    }
    const args = Array.from(callNode.arguments);
    const { optionNodes, fnNode, unreadableOptions } = extractCallOptionsAndFn(args);
    if (unreadableOptions) {
      hasOnly = true;
      onlyForms.push(`${rootName}(<non-literal options>)`);
    }
    let optionInactive = unreadableOptions;
    for (const optNode of optionNodes) {
      const optRes = inspectOptions(optNode);
      if (optRes.hasOnly) {
        hasOnly = true;
        onlyForms.push(`${rootName}({ only: true })`);
      }
      if (optRes.inactive) optionInactive = true;
    }
    const hasEach = mods.includes('each');
    const hasFor = mods.includes('for');
    const hasEachOrFor = hasEach || hasFor;
    const tableValid = !hasEachOrFor || (curriedCalls.length > 0 && curriedCalls.every(isProvablyNonEmptyTableArg));
    const callable = isCallableArg(fnNode);

    if (SUITE_ROOTS.has(rootName)) {
      const suiteSkipped = skippedDepth > 0 || usedElementAccess || !tableValid || optionInactive || !callable
        || mods.some(m => SKIP_SUITE_MODS.has(m));
      const childDepth = suiteSkipped ? skippedDepth + 1 : skippedDepth;
      const fnUnwrapped = unwrapParens(fnNode);
      if (fnUnwrapped && (ts.isArrowFunction(fnUnwrapped) || ts.isFunctionExpression(fnUnwrapped))) {
        const pNames = new Set();
        for (const p of fnUnwrapped.parameters) collectBindingNames(p.name, pNames);
        const fnShadowed = pNames.size > 0 ? new Set([...shadowed, ...pNames]) : shadowed;
        if (ts.isBlock(fnUnwrapped.body)) {
          visitSuiteStatements(fnUnwrapped.body.statements, childDepth, fnShadowed, nonEmptyArrays, nonEmptyObjects);
        } else {
          const expr = unwrapParens(fnUnwrapped.body);
          if (expr && ts.isCallExpression(expr) && !isContinuationOfVitestCall(expr)) {
            visitCall(expr, childDepth, fnShadowed, nonEmptyArrays, nonEmptyObjects);
          }
        }
      }
      return;
    }

    if (TEST_ROOTS.has(rootName)) {
      const strictCtxIdx = hasEach ? null : (hasFor ? 1 : 0);
      const ctxSkipped = callable && hasUnconditionalCtxSkip(fnNode, strictCtxIdx);
      const modsAllowed = !usedElementAccess && mods.every(m => ACTIVE_TEST_MODS.has(m));
      if (skippedDepth === 0 && tableValid && !optionInactive && callable && !ctxSkipped && modsAllowed) {
        const titleInfo = args.length >= 1 ? extractTitle(args[0]) : { text: '', hasExpr: false, valid: false };
        if (titleInfo.valid && (titleInfo.text.trim().length > 0 || titleInfo.hasExpr)) {
          hasActive = true;
          if (titleInfo.text.trim().length > 0) {
            activeTitles.push(titleInfo.text);
          }
        }
      }
    }
  }

  function visitStatement(stmt, skippedDepth, shadowed, nonEmptyArrays, nonEmptyObjects) {
    if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)) {
      return true;
    }
    if (ts.isExpressionStatement(stmt)) {
      const expr = unwrapParens(stmt.expression);
      if (expr && ts.isCallExpression(expr) && !isContinuationOfVitestCall(expr)) {
        visitCall(expr, skippedDepth, shadowed, nonEmptyArrays, nonEmptyObjects);
      }
      return false;
    }
    if (ts.isBlock(stmt)) {
      return visitSuiteStatements(stmt.statements, skippedDepth, shadowed, nonEmptyArrays, nonEmptyObjects);
    }
    if (ts.isForOfStatement(stmt)) {
      if (!isProvablyNonEmptyIterable(stmt.expression, nonEmptyArrays, nonEmptyObjects)) {
        return false;
      }
      const loopLocals = new Set();
      if (ts.isVariableDeclarationList(stmt.initializer)) {
        for (const d of stmt.initializer.declarations) collectBindingNames(d.name, loopLocals);
      }
      const nextShadowed = loopLocals.size > 0 ? new Set([...shadowed, ...loopLocals]) : shadowed;
      visitStatement(stmt.statement, skippedDepth, nextShadowed, nonEmptyArrays, nonEmptyObjects);
      return false;
    }
    return false;
  }

  const mutatedIdents = collectMutatedIdents(sf);

  function visitSuiteStatements(statements, skippedDepth, shadowed, nonEmptyArrays, nonEmptyObjects) {
    const locals = collectLocalDecls(statements, vitestAliases, vitestNamespaces);
    const nextShadowed = locals.size > 0 ? new Set([...shadowed, ...locals]) : shadowed;
    const { nonEmptyArrays: nextArrays, nonEmptyObjects: nextObjects } =
      collectNonEmptyConstDecls(statements, nonEmptyArrays, nonEmptyObjects, mutatedIdents);
    const nextDepth = blockHasSkippingHook(statements, nextShadowed) ? skippedDepth + 1 : skippedDepth;
    for (const stmt of statements) {
      if (visitStatement(stmt, nextDepth, nextShadowed, nextArrays, nextObjects)) {
        return true;
      }
    }
    return false;
  }

  // Always scan entire AST for `.only` (including inside dead/nested functions/blocks),
  // while registering active tests strictly via the positive structural walker.
  scanOnlyOnly(sf, topShadowed);
  visitSuiteStatements(sf.statements, 0, topShadowed, new Set(), new Set());
  return {
    parse_error: null,
    has_active: hasActive,
    has_only: hasOnly,
    only_forms: onlyForms,
    active_titles: activeTitles,
  };
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  if (!line.trim()) return;
  try {
    const req = JSON.parse(line);
    const res = inspectSource(req.source, req.filename);
    process.stdout.write(JSON.stringify(res) + '\n');
  } catch (err) {
    process.stdout.write(JSON.stringify({
      parse_error: String(err && err.message ? err.message : err),
      has_active: false,
      has_only: false,
      only_forms: [],
      active_titles: [],
    }) + '\n');
  }
});
"""

_TS_WORKER: subprocess.Popen[str] | None = None


def _shutdown_ts_worker() -> None:
    global _TS_WORKER
    proc = _TS_WORKER
    _TS_WORKER = None
    if proc is None:
        return
    try:
        if proc.stdin is not None:
            proc.stdin.close()
    except OSError:
        pass
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)
    finally:
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass


atexit.register(_shutdown_ts_worker)


def _get_ts_worker() -> subprocess.Popen[str]:
    global _TS_WORKER
    if _TS_WORKER is not None and _TS_WORKER.poll() is None:
        return _TS_WORKER
    _shutdown_ts_worker()
    if not TYPESCRIPT_MODULE_PATH.exists():
        raise RuntimeError(
            f"TypeScript compiler not installed at {TYPESCRIPT_MODULE_PATH}; "
            "run `npm ci` in `web/` before running citation checks"
        )
    _TS_WORKER = subprocess.Popen(
        ["node", "-e", _TS_VITEST_WORKER_JS, str(TYPESCRIPT_MODULE_PATH)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    return _TS_WORKER


@dataclasses.dataclass(frozen=True)
class _VitestFileInfo:
    parse_error: str | None
    has_active: bool
    has_only: bool
    only_forms: tuple[str, ...]
    active_titles: tuple[str, ...]


def _inspect_vitest_file(source: str, filename: str = "test.tsx") -> _VitestFileInfo:
    """Inspect a Vitest `.test.tsx` file using TypeScript's real TSX compiler AST."""
    proc = _get_ts_worker()
    assert proc.stdin is not None and proc.stdout is not None
    payload = json.dumps({"source": source, "filename": filename}) + "\n"
    try:
        proc.stdin.write(payload)
        proc.stdin.flush()
        reply = proc.stdout.readline()
    except OSError as exc:
        _shutdown_ts_worker()
        raise RuntimeError(f"TypeScript AST worker failed: {exc}") from exc
    if not reply:
        err_msg = ""
        if proc.stderr is not None:
            err_msg = proc.stderr.read().strip()
        _shutdown_ts_worker()
        raise RuntimeError(f"TypeScript AST worker exited unexpectedly: {err_msg}")
    data = json.loads(reply)
    return _VitestFileInfo(
        parse_error=data.get("parse_error"),
        has_active=bool(data.get("has_active")),
        has_only=bool(data.get("has_only")),
        only_forms=tuple(data.get("only_forms") or ()),
        active_titles=tuple(data.get("active_titles") or ()),
    )


@dataclasses.dataclass(frozen=True)
class Citation:
    line: int
    status_kind: str  # "kept_by" | "owed" | "replaced"
    kind: str  # "python" | "web"
    raw_file: str
    symbol: str | None = None
    web_title: str | None = None


@dataclasses.dataclass(frozen=True)
class RulingEntry:
    ruling_id: str
    header_line: int
    status_lines: tuple[tuple[int, str, str], ...]  # (lineno, kind, body)
    citations: tuple[Citation, ...]


@dataclasses.dataclass(frozen=True)
class Violation:
    line: int
    ruling_id: str
    code: str
    detail: str

    def format(self) -> str:
        return f"L{self.line} [{self.ruling_id}] {self.code}: {self.detail}"


@dataclasses.dataclass(frozen=True)
class ValidationReport:
    rulings: tuple[RulingEntry, ...]
    violations: tuple[Violation, ...]
    matched_preexisting: frozenset[tuple[str, str]]
    unused_preexisting: frozenset[tuple[str, str]]


def _is_symbol_token(token: str) -> bool:
    """Return True if a token looks like a Python class, method, or function symbol."""
    if not token:
        return False
    if "::" in token or "." in token:
        return True
    if token[0].isupper() or token.startswith("_") or "_" in token:
        return True
    return False


def _is_python_test_path(raw_path: str, status_kind: str) -> bool:
    """On `kept by` lines every `.py` citation is checked; on `OWED` lines check test files or explicit paths."""
    if status_kind == "kept_by":
        return True
    name = raw_path.rsplit("/", 1)[-1]
    return "/" in raw_path or name.startswith("test")


def _parse_python_symbol(raw_sym: str) -> tuple[str | None, str | None]:
    """Validate and normalize a Python symbol (`Class`, `func`, `Class::method`, or `Class.method`)."""
    sym = raw_sym.strip().strip("`").rstrip(",;)")
    if sym.endswith(".") and "::" not in sym and sym.count(".") == 1:
        sym = sym[:-1]
    if not sym:
        return None, f"malformed symbol syntax in {raw_sym!r}"
    if "::" in sym:
        parts = sym.split("::")
        if len(parts) > 2 or any(not _IDENT_PART_RE.match(p) for p in parts):
            return None, f"malformed symbol syntax in {raw_sym!r}"
        return sym, None
    if "." in sym:
        if sym.endswith("."):
            sym = sym[:-1]
        parts = sym.split(".")
        if len(parts) > 2 or any(not _IDENT_PART_RE.match(p) for p in parts):
            return None, f"malformed symbol syntax in {raw_sym!r}"
        return "::".join(parts), None
    if not _IDENT_PART_RE.match(sym):
        return None, f"malformed symbol syntax in {raw_sym!r}"
    return sym, None


def _is_substantive_reason(body: str) -> bool:
    """Reject empty, punctuation-only, or bare placeholder (`TBD`/`N/A`) status reasons."""
    stripped = body.strip()
    if not stripped:
        return False
    if not re.search(r"[A-Za-z0-9]", stripped):
        return False
    normalized = stripped.strip(" .,:;!?-_()[]{}\"'`").lower()
    if normalized in _PLACEHOLDER_REASONS:
        return False
    return True


def _extract_web_title(segment_after_file: str, *, another_file_follows: bool) -> str | None:
    """Extract an optional Vitest test title following a web test filename on a `kept by` segment.

    Fails closed: parenthesized titles like `(NONEXISTENT-TITLE)` are NOT discarded
    (only exact `(module text)` / `(+N more)` / `[cited in module text only]` notes
    are stripped).
    """
    rest = segment_after_file.strip()
    if not rest:
        return None
    if another_file_follows:
        rest = re.sub(r"(?:,\s*|\s+and\s*|\s+or\s*)$", "", rest, flags=re.IGNORECASE).strip()
        if not rest:
            return None
    rest = _KEPT_BY_ALLOWED_ANNOTATIONS_RE.sub("", rest).strip()
    if not rest:
        return None
    if len(rest) >= 2 and rest[0] == "`" and rest[-1] == "`":
        inner = rest[1:-1].strip()
        return inner or None
    if rest in (",", ";", "|", "."):
        return None
    if another_file_follows and rest.lower() in ("and", "or"):
        return None
    return rest


def _normalize_markdown_links(
    segment: str, status_kind: str
) -> tuple[str, list[tuple[str, str]]]:
    """Normalize `[label](target)` links in-place, preserving file positions and validating link labels."""
    errors: list[tuple[str, str]] = []

    def _replace(match: re.Match[str]) -> str:
        label = match.group(1).strip().strip("`")
        target = match.group(2).strip().strip("`")
        if re.match(r"^https?://", target):
            if status_kind == "kept_by":
                errors.append(
                    ("malformed_citation", f"HTTP link {target!r} is not a valid test citation on a `kept by` line")
                )
            return " "
        file_part = target
        sym_part: str | None = None
        if "::" in target:
            file_part, sym_part = target.split("::", 1)
            sym_norm, sym_err = _parse_python_symbol(sym_part)
            if sym_err is not None:
                errors.append(("malformed_symbol", f"malformed symbol in link target {target!r}"))
                return f" {file_part} "
            sym_part = sym_norm
        if file_part.endswith(".py"):
            if sym_part is not None:
                return f" {file_part}::{sym_part} "
            base_name = file_part.rsplit("/", 1)[-1]
            if not label or label in (file_part, base_name) or label.endswith(".py"):
                return f" {file_part} "
            label_parts = label.split()
            if len(label_parts) == 1:
                if _is_symbol_token(label) and not label.endswith(".py"):
                    sym_norm, sym_err = _parse_python_symbol(label)
                    if sym_err is not None:
                        errors.append(("malformed_symbol", sym_err))
                        return f" {file_part} "
                    return f" {file_part}::{sym_norm} "
                if status_kind == "kept_by":
                    errors.append(("malformed_citation", f"unrecognized link label {label!r} for {file_part!r}"))
                return f" {file_part} "
            if len(label_parts) == 2 and all(_IDENT_PART_RE.match(p) for p in label_parts):
                return f" {file_part}::{label_parts[0]}::{label_parts[1]} "
            if status_kind == "kept_by":
                errors.append(("malformed_citation", f"unrecognized link label {label!r} for {file_part!r}"))
            return f" {file_part} "
        if re.search(r"\.(?:test|spec)\.[tj]sx?$", file_part):
            base_name = file_part.rsplit("/", 1)[-1]
            if status_kind == "kept_by" and label and label not in (file_part, base_name):
                return f" {file_part} `{label}` "
            return f" {file_part} "
        return match.group(0)

    return _MD_LINK_RE.sub(_replace, segment), errors


def _extract_citations_from_status(
    lineno: int, status_kind: str, body: str, *, is_reading: bool = False
) -> tuple[list[Citation], list[tuple[str, str]]]:
    """Extract all Python and Web test citations and fail closed on unrecognized `kept by:` syntax."""
    citations: list[Citation] = []
    errors: list[tuple[str, str]] = []

    work_body = body
    if status_kind == "kept_by":
        # Strip documented bracketed/parenthesized notes BEFORE splitting on `;`/`|`
        # so notes containing `;` (e.g. `[some give the number without its date; ...]`)
        # are never split in half.
        work_body = _KEPT_BY_ALLOWED_ANNOTATIONS_RE.sub(" ", work_body)
        if is_reading:
            work_body = _KEPT_BY_READING_NOTE_RE.sub(" ", work_body)

    segments = re.split(r"[;|]", work_body)
    for raw_seg in segments:
        seg, link_errs = _normalize_markdown_links(raw_seg, status_kind)
        errors.extend(link_errs)

        # Step 1: Scan Python file mentions in this segment in order.
        py_matches: list[tuple[int, int, str]] = []
        seen_py_pairs: set[tuple[str, str | None]] = set()
        for match in _PY_FILE_RE.finditer(seg):
            raw_path = match.group("path")
            if not _is_python_test_path(raw_path, status_kind):
                continue
            py_matches.append((match.start(), match.end(), raw_path))
            colons = match.group("colons")
            colon_sym = match.group("colon_sym")
            bad_attach = match.group("bad_attach")
            space_sym = match.group("space_sym")
            sym_backticked = bool(match.group("sym_open_bt") and match.group("sym_close_bt"))
            if bad_attach is not None:
                errors.append(
                    ("malformed_symbol", f"malformed separator after Python path in {match.group(0)!r}")
                )
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                seen_py_pairs.add((raw_path, None))
                continue
            if colons is not None:
                sym, err = _parse_python_symbol(colon_sym or "")
                if err is not None:
                    errors.append(("malformed_symbol", f"malformed symbol syntax in {match.group(0)!r}"))
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                    seen_py_pairs.add((raw_path, None))
                    continue
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                seen_py_pairs.add((raw_path, sym))
            elif space_sym and (sym_backticked or _is_symbol_token(space_sym)):
                sym, err = _parse_python_symbol(space_sym)
                if err is not None:
                    errors.append(("malformed_symbol", err))
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                    seen_py_pairs.add((raw_path, None))
                    continue
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                seen_py_pairs.add((raw_path, sym))
            else:
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                seen_py_pairs.add((raw_path, None))

        # Step 2: Scan chained/trailing symbols after each Python file in this segment.
        web_positions = [m.start() for m in _WEB_FILE_RE.finditer(seg)]
        for idx, (_start, end_pos, raw_path) in enumerate(py_matches):
            next_bounds = [len(seg)]
            if idx + 1 < len(py_matches):
                next_bounds.append(py_matches[idx + 1][0])
            for wp in web_positions:
                if wp > end_pos:
                    next_bounds.append(wp)
                    break
            span_end = min(next_bounds)
            tail = seg[end_pos:span_end]
            seen_error_syms: set[str] = set()

            def _record_tail_sym(raw_sym: str) -> None:
                if raw_sym.endswith((".py", ".ts", ".tsx", ".js", ".jsx")):
                    return
                sym, err = _parse_python_symbol(raw_sym)
                if err is not None:
                    if raw_sym not in seen_error_syms:
                        errors.append(("malformed_symbol", err))
                        seen_error_syms.add(raw_sym)
                    return
                if (raw_path, sym) not in seen_py_pairs:
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                    seen_py_pairs.add((raw_path, sym))

            # Strip documented annotations from residual copy (used for fail-closed check on `kept_by`).
            residual = _KEPT_BY_ALLOWED_ANNOTATIONS_RE.sub(" ", tail)
            if is_reading:
                residual = _KEPT_BY_READING_NOTE_RE.sub(" ", residual)

            # Chained symbols after `,` or `and`.
            for cm in _CHAINED_SYM_RE.finditer(residual):
                raw_sym = cm.group("bt_sym") or cm.group("plain_sym") or cm.group("bare_sym") or ""
                if cm.group("bt_sym") and status_kind != "kept_by" and not _is_symbol_token(raw_sym):
                    continue
                _record_tail_sym(raw_sym)

            # Any remaining backticked symbol tokens in the tail attached to this file.
            for bm in _BACKTICK_SYM_RE.finditer(residual):
                raw_sym = bm.group("sym")
                if status_kind != "kept_by" and not _is_symbol_token(raw_sym):
                    continue
                _record_tail_sym(raw_sym)

            # On `kept_by` segments, also capture qualified symbols after arbitrary
            # separators (e.g. `via Class::method`, `/ Class::method`, `- Class::method`,
            # wrapped next-line without comma, `(Class::method)`) AND fail closed if
            # unrecognized non-separator text remains.
            if status_kind == "kept_by":
                for qm in _ANY_QUALIFIED_SYM_RE.finditer(residual):
                    _record_tail_sym(qm.group("sym"))

                leftover = _CHAINED_SYM_RE.sub(" ", residual)
                leftover = _BACKTICK_SYM_RE.sub(" ", leftover)
                leftover = _ANY_QUALIFIED_SYM_RE.sub(" ", leftover)
                leftover = re.sub(r"\band\b", " ", leftover)
                leftover = re.sub(r"[\s,.\"`]+", "", leftover)
                if leftover:
                    errors.append(
                        (
                            "malformed_citation",
                            f"unrecognized trailing citation text after {raw_path!r}: {tail.strip()!r}",
                        )
                    )

        # Step 3: Scan Web Vitest/Jest test files in this segment.
        web_matches = list(_WEB_FILE_RE.finditer(seg))
        py_starts = [s for s, _e, _p in py_matches]
        for idx, match in enumerate(web_matches):
            raw_path = match.group("path")
            web_title: str | None = None
            if status_kind == "kept_by":
                next_bounds = [len(seg)]
                another_follows = False
                if idx + 1 < len(web_matches):
                    next_bounds.append(web_matches[idx + 1].start())
                    another_follows = True
                for ps in py_starts:
                    if ps > match.end():
                        next_bounds.append(ps)
                        another_follows = True
                        break
                after = seg[match.end():min(next_bounds)]
                if after.startswith("`"):
                    after = after[1:]
                web_title = _extract_web_title(after, another_file_follows=another_follows)
            citations.append(Citation(lineno, status_kind, "web", raw_path, web_title=web_title))

        # Step 4: On `kept_by` segments, reject unexpected text before the first
        # file match and reject non-empty segments that yield zero citations.
        if status_kind == "kept_by":
            all_starts = [s for s, _e, _p in py_matches] + [m.start() for m in web_matches]
            if all_starts:
                leading = seg[:min(all_starts)]
                leading_clean = re.sub(r"[\s`]+", "", leading)
                if leading_clean:
                    errors.append(
                        (
                            "malformed_citation",
                            f"unexpected text before test file in `kept by` segment: {leading.strip()!r}",
                        )
                    )
            elif len(segments) > 1 and raw_seg.strip() and not link_errs:
                errors.append(
                    (
                        "malformed_citation",
                        f"`kept by` segment cites no test file: {raw_seg.strip()!r}",
                    )
                )

    return citations, errors


def _match_status_line(raw: str) -> tuple[str, str, bool] | None:
    if m := _STATUS_KEPT_RE.match(raw):
        return "kept_by", m.group("body").strip(), bool(m.group("reading"))
    if m := _STATUS_OWED_RE.match(raw):
        return "owed", m.group(1).strip(), False
    if m := _STATUS_REPLACED_RE.match(raw):
        return "replaced", m.group(1).strip(), False
    return None


def parse_product_rulings(markdown_text: str) -> tuple[list[RulingEntry], list[Violation]]:
    """Parse every ruling entry and structural error from `PRODUCT_RULINGS.md`."""
    lines = _COMMONMARK_LINE_SPLIT_RE.split(markdown_text)
    rulings: list[RulingEntry] = []
    violations: list[Violation] = []

    in_verbatim = False
    verbatim_start = 0
    in_html_comment = False
    html_comment_start = 0
    fence_char: str | None = None
    fence_len = 0
    fence_start = 0

    current_id: str | None = None
    current_line = 0
    current_statuses: list[tuple[int, str, str]] = []
    current_citations: list[Citation] = []

    # Active multi-line status paragraph buffer (lineno, kind, is_reading, [parts]).
    pending_status: tuple[int, str, bool, list[str]] | None = None
    # Immediately preceding plain paragraph line, for CommonMark Setext headings (`===` / `---`).
    prev_plain_line: tuple[int, str] | None = None

    def _flush_status() -> None:
        nonlocal pending_status
        if pending_status is None or current_id is None:
            pending_status = None
            return
        st_line, st_kind, is_reading, parts = pending_status
        st_body = " ".join(p for p in parts if p).strip()
        current_statuses.append((st_line, st_kind, st_body))
        found_cites, parse_errs = _extract_citations_from_status(
            st_line, st_kind, st_body, is_reading=is_reading
        )
        current_citations.extend(found_cites)
        for code, detail in parse_errs:
            violations.append(Violation(st_line, current_id, code, detail))
        pending_status = None

    def _flush_ruling() -> None:
        nonlocal current_id, current_line, current_statuses, current_citations
        _flush_status()
        if current_id is None:
            return
        rulings.append(
            RulingEntry(
                ruling_id=current_id,
                header_line=current_line,
                status_lines=tuple(current_statuses),
                citations=tuple(current_citations),
            )
        )
        current_id = None
        current_line = 0
        current_statuses = []
        current_citations = []

    for lineno, raw in enumerate(lines, 1):
        stripped = raw.strip()

        # Inside a fenced code block: only a matching closing fence exits it.
        if fence_char is not None:
            close_match = _FENCE_CLOSE_RE.match(raw)
            if close_match:
                marker = close_match.group(1)
                if marker[0] == fence_char and len(marker) >= fence_len:
                    fence_char = None
                    fence_len = 0
                    fence_start = 0
            continue

        # Inside a multi-line non-verbatim HTML comment `<!-- ... -->`.
        if in_html_comment:
            end_idx = raw.find("-->")
            if end_idx != -1:
                in_html_comment = False
                html_comment_start = 0
                raw = raw[end_idx + 3:]
                stripped = raw.strip()
                if not stripped:
                    continue
            else:
                continue

        # Verbatim `<!-- BEGIN ... -->` / `<!-- END ... -->` blocks.
        if in_verbatim:
            if _END_ONLY_RE.match(raw):
                in_verbatim = False
                verbatim_start = 0
            elif _BEGIN_ONLY_RE.match(raw):
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "nested_begin_marker",
                        f"nested <!-- BEGIN --> while block from L{verbatim_start} is still open",
                    )
                )
            elif _ANY_VERBATIM_MARKER_RE.search(raw):
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "malformed_verbatim_marker",
                        "malformed <!-- BEGIN/END --> marker with unexpected extra text on the same line",
                    )
                )
            continue

        if _ANY_VERBATIM_MARKER_RE.search(raw):
            _flush_status()
            begins = len(_BEGIN_MARKER_RE.findall(raw))
            ends = len(_END_MARKER_RE.findall(raw))
            if begins == 1 and ends == 1 and _SINGLE_LINE_VERBATIM_RE.match(raw):
                if current_id is None:
                    violations.append(
                        Violation(
                            lineno,
                            "<document>",
                            "orphan_begin_marker",
                            "<!-- BEGIN --> appeared outside any ruling entry",
                        )
                    )
                continue
            if begins == 1 and ends == 0 and _BEGIN_ONLY_RE.match(raw):
                if current_id is None:
                    violations.append(
                        Violation(
                            lineno,
                            "<document>",
                            "orphan_begin_marker",
                            "<!-- BEGIN --> appeared outside any ruling entry",
                        )
                    )
                in_verbatim = True
                verbatim_start = lineno
                continue
            if begins == 0 and ends == 1 and _END_ONLY_RE.match(raw):
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "unmatched_end_marker",
                        "<!-- END --> appeared without an open <!-- BEGIN -->",
                    )
                )
                continue
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "malformed_verbatim_marker",
                    "malformed or multi-marker <!-- BEGIN/END --> line",
                )
            )
            continue

        # CommonMark fenced code block opening (0-3 leading spaces; backtick
        # info string cannot contain backticks, so ```` ```inline``` ```` never opens).
        open_match = _FENCE_OPEN_RE.match(raw)
        if open_match:
            marker, info = open_match.group(1), open_match.group(2)
            if not (marker[0] == "`" and "`" in info):
                _flush_status()
                fence_char = marker[0]
                fence_len = len(marker)
                fence_start = lineno
                continue

        # Strip non-verbatim HTML comments (`<!-- ... -->`) so commented-out
        # `kept by:` / `OWED:` lines can never satisfy a ruling's status.
        if "<!--" in raw:
            raw_no_inline = _HTML_COMMENT_INLINE_RE.sub("", raw)
            if "<!--" in raw_no_inline:
                _flush_status()
                before_comment = raw_no_inline[:raw_no_inline.index("<!--")]
                in_html_comment = True
                html_comment_start = lineno
                raw = before_comment
                stripped = raw.strip()
                if not stripped:
                    continue
            else:
                raw = raw_no_inline
                stripped = raw.strip()
                if not stripped:
                    _flush_status()
                    continue

        # Blank line ends any active status continuation paragraph.
        if not stripped:
            prev_plain_line = None
            if _has_invisible_prefix(raw):
                _flush_status()
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "invisible_line_prefix",
                        "line contains an invisible, control, or non-CommonMark line-break character",
                    )
                )
                continue
            _flush_status()
            continue

        # Reject invisible format / default-ignorable Unicode chars prefixing a line.
        if _has_invisible_prefix(raw):
            prev_plain_line = None
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "invisible_line_prefix",
                    "line begins with an invisible or default-ignorable Unicode character",
                )
            )
            continue

        # CommonMark Setext heading underline (`===` H1 or `---` H2) following a plain text line.
        setext_match = _SETEXT_UNDERLINE_RE.match(raw)
        if setext_match and prev_plain_line is not None:
            prev_ln, prev_txt = prev_plain_line
            prev_plain_line = None
            _flush_ruling()
            if setext_match.group(1)[0] == "-":
                current_id = prev_txt.strip()
                current_line = prev_ln
            continue

        # Top-level category heading (`# ...`) ends any preceding ruling.
        if re.match(r"^[ ]{0,3}#\s+", raw):
            prev_plain_line = None
            _flush_ruling()
            continue

        # Ruling header: bold title line (`**...**`, `__...__`, list-prefixed) or `##`..`######`.
        bold_match = _BOLD_HEADER_RE.match(raw)
        sub_match = _SUBHEADING_RE.match(raw)
        if bold_match or sub_match:
            prev_plain_line = None
            _flush_ruling()
            if bold_match:
                current_id = (bold_match.group(1) or bold_match.group(2) or "").strip()
            else:
                current_id = sub_match.group(1).strip()
            current_line = lineno
            continue

        # Status line appearing outside any recognized ruling header fails closed.
        matched = _match_status_line(raw)
        if current_id is None:
            if matched is not None:
                prev_plain_line = None
                violations.append(
                    Violation(
                        lineno,
                        "<document>",
                        "orphan_status_line",
                        f"status line `{matched[0]}` appeared outside any recognized ruling header",
                    )
                )
            else:
                prev_plain_line = (lineno, stripped)
            continue

        # Metadata lines such as `changed by:` end a preceding status paragraph.
        if _NON_CONTINUATION_RE.match(raw):
            prev_plain_line = None
            _flush_status()
            continue

        # Status line start.
        if matched is not None:
            prev_plain_line = None
            _flush_status()
            pending_status = (lineno, matched[0], matched[2], [matched[1]])
            continue

        # Wrapped/indented continuation line belonging to the open status paragraph.
        if pending_status is not None:
            prev_plain_line = None
            pending_status[3].append(stripped)
        else:
            prev_plain_line = (lineno, stripped)

    _flush_ruling()

    if in_verbatim:
        violations.append(
            Violation(
                verbatim_start,
                current_id or "<document>",
                "unclosed_begin_marker",
                f"<!-- BEGIN --> at L{verbatim_start} was never closed with <!-- END -->",
            )
        )
    if in_html_comment:
        violations.append(
            Violation(
                html_comment_start,
                current_id or "<document>",
                "unclosed_html_comment",
                f"HTML comment opened at L{html_comment_start} was never closed with -->",
            )
        )
    if fence_char is not None:
        violations.append(
            Violation(
                fence_start,
                current_id or "<document>",
                "unclosed_code_fence",
                f"fenced code block opened at L{fence_start} was never closed",
            )
        )

    return rulings, violations


def _is_collected_python_rel(rel_posix: str) -> bool:
    """True iff `rel_posix` is a collected Python test path (`road/suite.py` or `road/test_*.py`)."""
    parts = pathlib.PurePosixPath(rel_posix).parts
    if len(parts) == 4 and parts[:3] == ("packages", "spine", "tests"):
        name = parts[3]
        return name.startswith("test") and name.endswith(".py")
    if len(parts) == 2 and parts[0] == "road":
        name = parts[1]
        return name.startswith("test_") and name.endswith(".py")
    return False


def _is_collected_web_rel(rel_posix: str) -> bool:
    """True iff `rel_posix` matches `web/vitest.config.ts` (`include: ['src/**/*.test.tsx']`)."""
    parts = pathlib.PurePosixPath(rel_posix).parts
    return len(parts) >= 3 and parts[:2] == ("web", "src") and parts[-1].endswith(".test.tsx")


def _index_test_files(
    repo_root: pathlib.Path,
) -> tuple[dict[str, list[pathlib.Path]], dict[str, list[pathlib.Path]], set[str]]:
    """Index ONLY collected Python and Web test files, rejecting escaping symlinks."""
    resolved_root = repo_root.resolve()
    py_index: dict[str, list[pathlib.Path]] = {}
    web_index: dict[str, list[pathlib.Path]] = {}
    escaped_names: set[str] = set()

    def _within_repo(path: pathlib.Path) -> bool:
        try:
            path.resolve().relative_to(resolved_root)
            return True
        except ValueError:
            return False

    # Flat top-level `packages/spine/tests/test*.py` (exact `road/suite.py` glob).
    spine_tests = repo_root / "packages" / "spine" / "tests"
    if spine_tests.is_dir():
        for path in sorted(spine_tests.iterdir()):
            if path.name.startswith("test") and path.name.endswith(".py") and (
                path.is_file() or path.is_symlink()
            ):
                if not _within_repo(path):
                    escaped_names.add(path.name)
                    continue
                if path.is_file():
                    py_index.setdefault(path.name, []).append(path)

    # Top-level `road/test_*.py` (never `evals/test_*.py`, which is uncollected).
    road_dir = repo_root / "road"
    if road_dir.is_dir():
        for path in sorted(road_dir.iterdir()):
            if path.name.startswith("test_") and path.name.endswith(".py") and (
                path.is_file() or path.is_symlink()
            ):
                if not _within_repo(path):
                    escaped_names.add(path.name)
                    continue
                if path.is_file():
                    py_index.setdefault(path.name, []).append(path)

    # Recursive `web/src/**/*.test.tsx` (exact `web/vitest.config.ts` include glob).
    web_src = repo_root / WEB_TEST_ROOT
    if web_src.is_dir():
        for path in sorted(web_src.rglob("*.test.tsx")):
            if path.is_file() or path.is_symlink():
                if not _within_repo(path):
                    escaped_names.add(path.name)
                    continue
                if path.is_file():
                    web_index.setdefault(path.name, []).append(path)

    return py_index, web_index, escaped_names


def _exact_case_resolve(repo_root: pathlib.Path, rel_posix: str) -> tuple[pathlib.Path | None, bool]:
    """Resolve `rel_posix` under `repo_root`, rejecting traversal, symlinks outside repo, and case drift."""
    if not rel_posix or rel_posix.startswith("/"):
        return None, True
    parts = pathlib.PurePosixPath(rel_posix).parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        return None, True

    cur = repo_root
    for seg in parts:
        if not cur.is_dir():
            return None, False
        entries = {entry.name: entry for entry in cur.iterdir()}
        if seg not in entries:
            return None, False
        cur = entries[seg]

    try:
        cur.resolve().relative_to(repo_root.resolve())
    except ValueError:
        return None, True

    if not cur.is_file():
        return None, False
    return cur, False


def _dotted_name(expr: ast.AST) -> str | None:
    if isinstance(expr, ast.Name):
        return expr.id
    if isinstance(expr, ast.Attribute):
        parent = _dotted_name(expr.value)
        return f"{parent}.{expr.attr}" if parent else None
    return None


def _eval_static_bool(expr: ast.AST | None) -> bool | None:
    """Evaluate constant boolean, `bool(<const>)`, unary `not`, short-circuit `and`/`or`, and constant comparisons."""
    if expr is None:
        return None
    if isinstance(expr, ast.Constant):
        return bool(expr.value)
    if (
        isinstance(expr, ast.Call)
        and isinstance(expr.func, ast.Name)
        and expr.func.id == "bool"
        and len(expr.args) == 1
        and not expr.keywords
    ):
        return _eval_static_bool(expr.args[0])
    if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, ast.Not):
        inner = _eval_static_bool(expr.operand)
        return None if inner is None else (not inner)
    if isinstance(expr, ast.BoolOp):
        if isinstance(expr.op, ast.And):
            all_true = True
            for val in expr.values:
                ev = _eval_static_bool(val)
                if ev is False:
                    return False
                if ev is not True:
                    all_true = False
            return True if all_true else None
        if isinstance(expr.op, ast.Or):
            all_false = True
            for val in expr.values:
                ev = _eval_static_bool(val)
                if ev is True:
                    return True
                if ev is not False:
                    all_false = False
            return False if all_false else None
    if isinstance(expr, ast.Compare):
        if not isinstance(expr.left, ast.Constant):
            return None
        if not all(isinstance(c, ast.Constant) for c in expr.comparators):
            return None
        left_val = expr.left.value
        for op, comp in zip(expr.ops, expr.comparators):
            right_val = comp.value
            try:
                if isinstance(op, ast.Eq):
                    ok = left_val == right_val
                elif isinstance(op, ast.NotEq):
                    ok = left_val != right_val
                elif isinstance(op, ast.Lt):
                    ok = left_val < right_val
                elif isinstance(op, ast.LtE):
                    ok = left_val <= right_val
                elif isinstance(op, ast.Gt):
                    ok = left_val > right_val
                elif isinstance(op, ast.GtE):
                    ok = left_val >= right_val
                elif isinstance(op, ast.In):
                    ok = left_val in right_val
                elif isinstance(op, ast.NotIn):
                    ok = left_val not in right_val
                elif isinstance(op, ast.Is):
                    ok = left_val is right_val
                elif isinstance(op, ast.IsNot):
                    ok = left_val is not right_val
                else:
                    return None
            except TypeError:
                return None
            if not ok:
                return False
            left_val = right_val
        return True
    return None


@dataclasses.dataclass(frozen=True)
class _SkipAliases:
    skip: frozenset[str] = frozenset({"skip"})
    expected_failure: frozenset[str] = frozenset({"expectedFailure"})
    xfail: frozenset[str] = frozenset({"xfail"})
    skip_if: frozenset[str] = frozenset({"skipIf", "skipif"})
    skip_unless: frozenset[str] = frozenset({"skipUnless"})
    skiptest: frozenset[str] = frozenset({"SkipTest"})
    pytest_mods: frozenset[str] = frozenset({"pytest"})
    unittest_mods: frozenset[str] = frozenset({"unittest"})


_UNITTEST_SKIP_DUNDERS = frozenset({
    "__unittest_skip__",
    "__unittest_skip_why__",
    "__unittest_expecting_failure__",
})
_CLASS_LIFECYCLE_HOOKS = (
    "setUp",
    "asyncSetUp",
    "setUpClass",
    "tearDown",
    "asyncTearDown",
    "tearDownClass",
)
_DISALLOWED_TESTCASE_OVERRIDES = frozenset(
    (set(dir(unittest.TestCase)) | set(dir(unittest.IsolatedAsyncioTestCase)))
    - {
        "setUp",
        "tearDown",
        "setUpClass",
        "tearDownClass",
        "asyncSetUp",
        "asyncTearDown",
        "maxDiff",
        "__doc__",
        "__module__",
        "__qualname__",
        "__dict__",
        "__weakref__",
    }
)
_BANNED_DYNAMIC_NAMES = frozenset({
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "exec",
    "eval",
    "__import__",
})
_BANNED_ATTR_CALLS = frozenset({
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "exec",
    "eval",
    "__import__",
})
_BANNED_DUNDER_ATTRS = frozenset({"__setattr__", "__delattr__", "__getattribute__"})
_BANNED_OPERATOR_CALLERS = frozenset({"methodcaller", "attrgetter"})
_BROAD_SUPPRESSED_EXCEPTIONS = frozenset({"AssertionError", "Exception", "BaseException"})
_FORBIDDEN_STRING_LITERALS = frozenset({
    "skipTest",
    "SkipTest",
    "_outcome",
    "_callTestMethod",
    "_callSetUp",
    "_callTearDown",
    "_callCleanup",
})
_FORBIDDEN_GETATTR_LITERALS = (
    frozenset({"skipTest", "SkipTest", "skip", "skipIf", "skipif", "skipUnless", "expectedFailure", "xfail", "_outcome"})
    | _DISALLOWED_TESTCASE_OVERRIDES
)
# Verified across all 34 real cited Python test files in `PRODUCT_RULINGS.md`:
# the exact pre-existing benign dynamic `getattr` calls (all other dynamic
# `getattr` calls fail closed unconditionally).
_PREEXISTING_DYNAMIC_GETATTR_ALLOWLIST: frozenset[tuple[str, str, str]] = frozenset({
    (
        "test_notice_page.py",
        "EmailStopLink.test_a_FORGED_or_USED_link_is_REFUSED_flat_and_WRITES_NOTHING",
        "getattr(self.client, verb)",
    ),
    (
        "test_overlay_release.py",
        "TextedEmergencyEndsByANamedHumansOwnAttempt.test_W_L1_the_act_HOLDS_its_card_lock_so_a_CONFIRMATION_waits_for_the_ATTEMPT",
        "getattr(self._cur, name)",
    ),
    (
        "test_overlay_release.py",
        "TextedEmergencyEndsByANamedHumansOwnAttempt.test_W_L1_the_act_HOLDS_its_card_lock_so_a_CONFIRMATION_waits_for_the_ATTEMPT",
        "getattr(self._conn, name)",
    ),
    (
        "test_overlay_release.py",
        "_run_together",
        "getattr(case, name)",
    ),
    (
        "test_overlay_release.py",
        "_appeal_bodies",
        "getattr(tripwire, name, ())",
    ),
})
# Verified across all 493 collected Python test files (`packages/spine/tests/test*.py`
# and `road/test_*.py`): pinned strictly by `(file_name, decorator_name)` so no other
# file can spoof `_judged_inside_the_hang_guard`.
_SAFE_TEST_METHOD_DECORATORS: frozenset[tuple[str, str]] = frozenset({
    ("test_living_audience.py", "_judged_inside_the_hang_guard"),
})
_SAFE_LIFECYCLE_DECORATORS = frozenset({"classmethod", "staticmethod"})


def _has_disallowed_skip_decorator(
    decorators: list[ast.expr], aliases: _SkipAliases = _SkipAliases()
) -> bool:
    """Strict positive allowlist: fail closed on dynamic decorators or skip/xfail decorators."""
    disallowed = (
        aliases.skip
        | aliases.expected_failure
        | aliases.xfail
        | aliases.skip_if
        | aliases.skip_unless
    )
    for dec in decorators:
        callee = dec.func if isinstance(dec, ast.Call) else dec
        name = _dotted_name(callee)
        if not name:
            return True
        leaf = name.rsplit(".", 1)[-1]
        if leaf in disallowed or name in disallowed:
            return True
    return False


def _has_disallowed_test_method_decorator(decorators: list[ast.expr], file_name: str) -> bool:
    """Strict positive allowlist for `test_*` methods pinned by `(file_name, decorator_name)`."""
    for dec in decorators:
        callee = dec.func if isinstance(dec, ast.Call) else dec
        name = _dotted_name(callee)
        if not name or (file_name, name) not in _SAFE_TEST_METHOD_DECORATORS:
            return True
    return False


def _has_disallowed_lifecycle_decorator(decorators: list[ast.expr]) -> bool:
    """Strict positive allowlist for lifecycle hooks: allow only `@classmethod` / `@staticmethod`."""
    for dec in decorators:
        callee = dec.func if isinstance(dec, ast.Call) else dec
        name = _dotted_name(callee)
        if not name or name not in _SAFE_LIFECYCLE_DECORATORS:
            return True
    return False


def _iter_shallow_nodes(stmts: list[ast.stmt]):
    """Yield direct AST nodes inside `stmts` (used ONLY for direct-yield detection)."""
    stack: list[ast.AST] = list(stmts)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        yield node
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            stack.append(child)


def _has_direct_yield(stmts: list[ast.stmt]) -> bool:
    """True if a function body directly contains `yield` / `yield from` (making it a vacuous generator test)."""
    return any(isinstance(node, (ast.Yield, ast.YieldFrom)) for node in _iter_shallow_nodes(stmts))


def _collect_whole_ast_calls(
    stmts: list[ast.stmt],
) -> tuple[frozenset[tuple[str | None, str]], frozenset[str]]:
    """Walk the ENTIRE AST of `stmts` (including nested `def`/`lambda`) to collect all calls.

    Returns:
      - `attr_calls`: `(owner_or_none, attr_name)` where `owner_or_none` is `None` for
        `self.<m>` / `cls.<m>` / `super().<m>` and `owner.id` for `<ClassName>.<m>(...)`.
      - `bare_calls`: bare function names invoked via `<fn>(...)`.
    """
    attr_calls: set[tuple[str | None, str]] = set()
    bare_calls: set[str] = set()
    for stmt in stmts:
        for node in ast.walk(stmt):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Name):
                bare_calls.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                owner = node.func.value
                if isinstance(owner, ast.Name):
                    if owner.id in ("self", "cls"):
                        attr_calls.add((None, node.func.attr))
                    else:
                        attr_calls.add((owner.id, node.func.attr))
                elif (
                    isinstance(owner, ast.Call)
                    and isinstance(owner.func, ast.Name)
                    and owner.func.id == "super"
                ):
                    attr_calls.add((None, node.func.attr))
    return frozenset(attr_calls), frozenset(bare_calls)


def _is_allowed_getattr_call(
    node: ast.Call,
    file_name: str,
    qualname: str,
    aliases: _SkipAliases,
) -> bool:
    """Closed positive allowlist for `getattr(...)` calls."""
    if len(node.args) < 2:
        return False
    attr_arg = node.args[1]
    if isinstance(attr_arg, ast.Constant) and isinstance(attr_arg.value, str):
        val = attr_arg.value
        if val.startswith("__unittest"):
            return False
        if (
            val in _FORBIDDEN_GETATTR_LITERALS
            or val in aliases.skiptest
            or val in aliases.skip
            or val in aliases.expected_failure
            or val in aliases.xfail
            or val in aliases.skip_if
            or val in aliases.skip_unless
        ):
            return False
        return True
    return (file_name, qualname, ast.unparse(node)) in _PREEXISTING_DYNAMIC_GETATTR_ALLOWLIST


def _subtree_has_forbidden_skip_or_reflection(
    roots: list[ast.AST],
    *,
    aliases: _SkipAliases,
    sys_mod_aliases: frozenset[str],
    sys_modules_aliases: frozenset[str],
    builtins_mod_aliases: frozenset[str],
    mock_patch_aliases: frozenset[str],
    mock_mod_aliases: frozenset[str],
    operator_caller_aliases: frozenset[str],
    suppress_aliases: frozenset[str],
    contextlib_mod_aliases: frozenset[str],
    file_name: str,
    qualname: str,
    class_names: set[str],
    include_skip_markers: bool = True,
) -> bool:
    """Closed positive whole-AST scanner (descends into nested `def`, `lambda`, `class`, comprehensions).

    Fails closed on ANY:
    - `__unittest*` or `_outcome` attribute, name, or string literal (at any hop depth)
    - `skipTest`, `SkipTest`, `unittest.skip*`, `pytest.skip`, `expectedFailure`, `xfail`
    - banned reflection/mutation/code-exec names & attribute calls (`setattr`, `delattr`,
      `globals`, `locals`, `vars`, `exec`, `eval`, `__import__`, `compile` via bare call or
      `builtins.*` alias, `__setattr__`, `__delattr__`, `__getattribute__`, `sys.modules` + aliases,
      `operator.methodcaller`/`attrgetter` + aliases)
    - non-allowlisted `getattr(...)` calls (any dynamic `getattr` or forbidden literal `getattr`)
    - `unittest.mock.patch` / `patch.object` (incl. aliases) targeting `unittest`, `TestCase`, `self`, `cls`, or file classes
    - `contextlib.suppress` swallowing `AssertionError`/`Exception`/`BaseException` (or dynamic exceptions)
    """
    all_skip_names = (
        aliases.skiptest
        | aliases.skip
        | aliases.expected_failure
        | aliases.xfail
        | aliases.skip_if
        | aliases.skip_unless
    )
    for root in roots:
        for node in ast.walk(root):
            if isinstance(node, ast.Attribute):
                attr = node.attr
                if attr.startswith("__unittest") or attr == "_outcome":
                    return True
                if include_skip_markers and (attr == "skipTest" or attr in aliases.skiptest):
                    return True
                if attr in _BANNED_DUNDER_ATTRS or attr in _BANNED_OPERATOR_CALLERS:
                    return True
                if attr == "modules" and isinstance(node.value, ast.Name) and node.value.id in sys_mod_aliases:
                    return True
                if include_skip_markers and attr in ("skip", "skipIf", "skipif", "skipUnless", "expectedFailure", "xfail"):
                    full = _dotted_name(node)
                    if full:
                        top = full.split(".", 1)[0]
                        if top in aliases.unittest_mods or top in aliases.pytest_mods or ".mark." in full:
                            return True
                if isinstance(node.value, ast.Name) and node.value.id in builtins_mod_aliases:
                    if attr in _BANNED_DYNAMIC_NAMES or attr in ("compile", "getattr"):
                        return True
                if isinstance(node.ctx, (ast.Store, ast.Del)):
                    root_nm = _root_name_of_expr(node)
                    if root_nm in aliases.unittest_mods or root_nm in aliases.pytest_mods:
                        return True
                    if (
                        attr in _DISALLOWED_TESTCASE_OVERRIDES
                        or attr.startswith("test_")
                        or attr in _CLASS_LIFECYCLE_HOOKS
                    ):
                        return True
            elif isinstance(node, ast.Subscript):
                if (
                    isinstance(node.ctx, (ast.Store, ast.Del))
                    and isinstance(node.value, ast.Attribute)
                    and node.value.attr == "__dict__"
                ):
                    return True
            elif isinstance(node, ast.Name):
                ident = node.id
                if ident.startswith("__unittest"):
                    return True
                if include_skip_markers and ident in all_skip_names:
                    return True
                if ident in _BANNED_DYNAMIC_NAMES or ident in sys_modules_aliases or ident in operator_caller_aliases:
                    return True
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                val = node.value
                if "__unittest" in val or val in _FORBIDDEN_STRING_LITERALS:
                    return True
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if (
                        isinstance(node.func.value, ast.Attribute)
                        and node.func.value.attr == "__dict__"
                        and node.func.attr in ("update", "pop", "popitem", "clear", "__setitem__", "__delitem__")
                    ):
                        return True
                if isinstance(node.func, ast.Name):
                    fn = node.func.id
                    if fn in _BANNED_DYNAMIC_NAMES or fn == "compile":
                        return True
                    if fn == "getattr":
                        if not _is_allowed_getattr_call(node, file_name, qualname, aliases):
                            return True
                elif isinstance(node.func, ast.Attribute):
                    if node.func.attr in _BANNED_DUNDER_ATTRS or node.func.attr in _BANNED_ATTR_CALLS:
                        return True
                    if node.func.attr == "compile":
                        if isinstance(node.func.value, ast.Name) and node.func.value.id in builtins_mod_aliases:
                            return True
                    if node.func.attr == "getattr":
                        if not _is_allowed_getattr_call(node, file_name, qualname, aliases):
                            return True
                callee_dotted = _dotted_name(node.func)
                if callee_dotted:
                    # Check contextlib.suppress swallowing AssertionError / Exception / BaseException
                    is_suppress = (
                        (isinstance(node.func, ast.Name) and node.func.id in suppress_aliases)
                        or (
                            isinstance(node.func, ast.Attribute)
                            and node.func.attr == "suppress"
                            and isinstance(node.func.value, ast.Name)
                            and node.func.value.id in contextlib_mod_aliases
                        )
                    )
                    if is_suppress:
                        for arg in node.args:
                            aname = _dotted_name(arg)
                            if aname is None or aname.rsplit(".", 1)[-1] in _BROAD_SUPPRESSED_EXCEPTIONS:
                                return True

                    parts = callee_dotted.split(".")
                    is_patch_object = (
                        (len(parts) >= 2 and parts[-1] == "object" and (parts[-2] in mock_patch_aliases or parts[-2] == "patch"))
                        or (len(parts) >= 3 and parts[-1] == "object" and parts[-2] == "patch" and parts[0] in (mock_mod_aliases | aliases.unittest_mods))
                    )
                    is_patch_call = (
                        (len(parts) == 1 and parts[0] in mock_patch_aliases)
                        or (len(parts) >= 2 and parts[-1] == "patch" and parts[0] in (mock_mod_aliases | aliases.unittest_mods))
                    )
                    if is_patch_object:
                        if node.args:
                            t0 = node.args[0]
                            t0_name = _dotted_name(t0)
                            if (
                                (isinstance(t0, ast.Name) and t0.id in ({"self", "cls", "TestCase"} | class_names | aliases.unittest_mods))
                                or (t0_name and t0_name.split(".", 1)[0] in aliases.unittest_mods)
                            ):
                                return True
                    elif is_patch_call:
                        if node.args:
                            t0 = node.args[0]
                            if isinstance(t0, ast.Constant) and isinstance(t0.value, str):
                                s = t0.value
                                if s.startswith(("unittest", "__main__")) or any(
                                    f".{c}." in f".{s}." for c in class_names
                                ):
                                    return True
                            else:
                                return True
    return False


def _root_name_of_expr(expr: ast.AST) -> str | None:
    """Return the root `ast.Name.id` of an attribute/subscript chain (e.g., `T.test_one.__unittest_skip__` -> `'T'`)."""
    cur = expr
    while isinstance(cur, (ast.Attribute, ast.Subscript)):
        cur = cur.value
    return cur.id if isinstance(cur, ast.Name) else None


def _extract_target_names_and_attrs(
    target: ast.AST,
) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """Extract direct `Name`s, 1-hop `(root, attr)`s, and multi-hop root `Name`s from an assignment/delete target."""
    names: list[str] = []
    attrs: list[tuple[str, str]] = []
    deep_roots: list[str] = []
    stack = [target]
    while stack:
        cur = stack.pop()
        if isinstance(cur, ast.Name):
            names.append(cur.id)
        elif isinstance(cur, ast.Attribute):
            if isinstance(cur.value, ast.Name):
                attrs.append((cur.value.id, cur.attr))
            else:
                root_nm = _root_name_of_expr(cur)
                if root_nm is not None:
                    deep_roots.append(root_nm)
        elif isinstance(cur, ast.Subscript):
            root_nm = _root_name_of_expr(cur)
            if root_nm is not None:
                deep_roots.append(root_nm)
        elif isinstance(cur, (ast.Tuple, ast.List)):
            stack.extend(cur.elts)
        elif isinstance(cur, ast.Starred):
            stack.append(cur.value)
    return names, attrs, deep_roots


def _iter_control_flow_children(stmt: ast.stmt) -> list[list[ast.stmt]]:
    blocks: list[list[ast.stmt]] = []
    if isinstance(stmt, (ast.If, ast.For, ast.AsyncFor, ast.While)):
        blocks.append(stmt.body)
        blocks.append(stmt.orelse)
    elif isinstance(stmt, (ast.With, ast.AsyncWith)):
        blocks.append(stmt.body)
    elif isinstance(stmt, (ast.Try, ast.TryStar)):
        blocks.append(stmt.body)
        for handler in stmt.handlers:
            blocks.append(handler.body)
        blocks.append(stmt.orelse)
        blocks.append(stmt.finalbody)
    elif isinstance(stmt, ast.Match):
        for case in stmt.cases:
            blocks.append(case.body)
    return blocks


@dataclasses.dataclass(frozen=True)
class _PythonModuleInfo:
    top_funcs: frozenset[str]
    skipped_top_funcs: frozenset[str]
    class_members: dict[str, dict[str, str]]
    deleted_members: dict[str, frozenset[str]]
    bases: dict[str, tuple[str, ...]]
    is_testcase: dict[str, bool]
    is_async_testcase: dict[str, bool]
    effectively_skipped_class: dict[str, bool]
    effective_skipped_methods: dict[str, frozenset[str]]
    active_tests_by_class: dict[str, frozenset[str]]
    has_load_tests: bool
    has_test_def: bool


def _inspect_python_file(path: pathlib.Path) -> _PythonModuleInfo:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    file_name = path.name

    # Track imported names/aliases across the entire AST (including local imports inside methods).
    unittest_mod_aliases: set[str] = {"unittest"}
    pytest_mod_aliases: set[str] = {"pytest"}
    sys_mod_aliases: set[str] = {"sys"}
    sys_modules_aliases: set[str] = set()
    builtins_mod_aliases: set[str] = {"builtins", "__builtins__"}
    mock_patch_aliases: set[str] = {"patch"}
    mock_mod_aliases: set[str] = {"mock"}
    operator_caller_aliases: set[str] = {"methodcaller", "attrgetter"}
    suppress_aliases: set[str] = {"suppress"}
    contextlib_mod_aliases: set[str] = {"contextlib"}
    direct_testcase_names: set[str] = {"TestCase"}
    direct_async_testcase_names: set[str] = {"IsolatedAsyncioTestCase"}
    skip_names: set[str] = {"skip"}
    expected_failure_names: set[str] = {"expectedFailure"}
    xfail_names: set[str] = {"xfail"}
    skip_if_names: set[str] = {"skipIf", "skipif"}
    skip_unless_names: set[str] = {"skipUnless"}
    skiptest_names: set[str] = {"SkipTest"}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                local = alias.asname or alias.name
                if alias.name in ("unittest", "unittest.case"):
                    unittest_mod_aliases.add(local)
                elif alias.name == "pytest":
                    pytest_mod_aliases.add(local)
                elif alias.name == "sys":
                    sys_mod_aliases.add(local)
                elif alias.name == "builtins":
                    builtins_mod_aliases.add(local)
                elif alias.name == "unittest.mock":
                    mock_mod_aliases.add(local)
                elif alias.name == "contextlib":
                    contextlib_mod_aliases.add(local)
        elif isinstance(node, ast.ImportFrom):
            mod_name = node.module or ""
            if mod_name in ("unittest", "unittest.case", "pytest"):
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name == "TestCase":
                        direct_testcase_names.add(local)
                    elif alias.name == "IsolatedAsyncioTestCase":
                        direct_async_testcase_names.add(local)
                    elif alias.name == "skip":
                        skip_names.add(local)
                    elif alias.name == "expectedFailure":
                        expected_failure_names.add(local)
                    elif alias.name == "xfail":
                        xfail_names.add(local)
                    elif alias.name in ("skipIf", "skipif"):
                        skip_if_names.add(local)
                    elif alias.name == "skipUnless":
                        skip_unless_names.add(local)
                    elif alias.name == "SkipTest":
                        skiptest_names.add(local)
                    elif alias.name == "mock":
                        mock_mod_aliases.add(local)
            elif mod_name == "sys":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name == "modules":
                        sys_modules_aliases.add(local)
            elif mod_name == "unittest.mock":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name == "patch":
                        mock_patch_aliases.add(local)
            elif mod_name == "operator":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name in _BANNED_OPERATOR_CALLERS:
                        operator_caller_aliases.add(local)
            elif mod_name == "contextlib":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name == "suppress":
                        suppress_aliases.add(local)

    aliases = _SkipAliases(
        skip=frozenset(skip_names),
        expected_failure=frozenset(expected_failure_names),
        xfail=frozenset(xfail_names),
        skip_if=frozenset(skip_if_names),
        skip_unless=frozenset(skip_unless_names),
        skiptest=frozenset(skiptest_names),
        pytest_mods=frozenset(pytest_mod_aliases),
        unittest_mods=frozenset(unittest_mod_aliases),
    )
    frozen_sys_aliases = frozenset(sys_mod_aliases)
    frozen_sys_modules_aliases = frozenset(sys_modules_aliases)
    frozen_builtins_aliases = frozenset(builtins_mod_aliases)
    frozen_mock_patch_aliases = frozenset(mock_patch_aliases)
    frozen_mock_mod_aliases = frozenset(mock_mod_aliases)
    frozen_op_caller_aliases = frozenset(operator_caller_aliases)
    frozen_suppress_aliases = frozenset(suppress_aliases)
    frozen_contextlib_aliases = frozenset(contextlib_mod_aliases)
    all_defined_class_names: set[str] = {
        n.name for n in tree.body if isinstance(n, ast.ClassDef)
    }

    def _has_forbidden(
        roots: list[ast.AST], qualname: str, *, include_skip_markers: bool = True
    ) -> bool:
        return _subtree_has_forbidden_skip_or_reflection(
            roots,
            aliases=aliases,
            sys_mod_aliases=frozen_sys_aliases,
            sys_modules_aliases=frozen_sys_modules_aliases,
            builtins_mod_aliases=frozen_builtins_aliases,
            mock_patch_aliases=frozen_mock_patch_aliases,
            mock_mod_aliases=frozen_mock_mod_aliases,
            operator_caller_aliases=frozen_op_caller_aliases,
            suppress_aliases=frozen_suppress_aliases,
            contextlib_mod_aliases=frozen_contextlib_aliases,
            file_name=file_name,
            qualname=qualname,
            class_names=all_defined_class_names,
            include_skip_markers=include_skip_markers,
        )

    def _is_main_guard(node: ast.If) -> bool:
        if node.orelse:
            return False
        t = node.test
        if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq) and len(t.comparators) == 1):
            return False
        lhs, rhs = t.left, t.comparators[0]
        return (
            (isinstance(lhs, ast.Name) and lhs.id == "__name__" and isinstance(rhs, ast.Constant) and rhs.value == "__main__")
            or (isinstance(rhs, ast.Name) and rhs.id == "__name__" and isinstance(lhs, ast.Constant) and lhs.value == "__main__")
        )

    def _is_raise_only_guard(node: ast.If) -> bool:
        return (not node.orelse) and bool(node.body) and all(isinstance(s, ast.Raise) for s in node.body)

    def _is_allowed_sys_path_expr(node: ast.Expr) -> bool:
        if not isinstance(node.value, ast.Call):
            return False
        fn = _dotted_name(node.value.func)
        if not fn:
            return False
        return any(fn in (f"{s}.path.insert", f"{s}.path.append") for s in frozen_sys_aliases)

    top_funcs: set[str] = set()
    top_func_bare_calls: dict[str, frozenset[str]] = {}
    top_func_attr_calls: dict[str, frozenset[tuple[str | None, str]]] = {}
    skipped_top_funcs: set[str] = set()
    class_members: dict[str, dict[str, str]] = {}
    class_attr_calls: dict[str, dict[str, frozenset[tuple[str | None, str]]]] = {}
    class_bare_calls: dict[str, dict[str, frozenset[str]]] = {}
    deleted_members: dict[str, set[str]] = {}
    raw_skipped_classes: set[str] = set()
    decorated_classes: set[str] = set()
    keyword_classes: set[str] = set()
    non_positive_class_bodies: set[str] = set()
    bases: dict[str, tuple[str, ...]] = {}
    direct_tc: set[str] = set()
    direct_async_tc: set[str] = set()
    exec_exprs: list[ast.AST] = []
    module_tainted = False

    def _drop_module_binding(name: str) -> None:
        top_funcs.discard(name)
        top_func_bare_calls.pop(name, None)
        top_func_attr_calls.pop(name, None)
        skipped_top_funcs.discard(name)
        class_members.pop(name, None)
        class_attr_calls.pop(name, None)
        class_bare_calls.pop(name, None)
        deleted_members.pop(name, None)
        raw_skipped_classes.discard(name)
        decorated_classes.discard(name)
        keyword_classes.discard(name)
        non_positive_class_bodies.discard(name)
        bases.pop(name, None)
        direct_tc.discard(name)
        direct_async_tc.discard(name)

    def _inspect_class_body(
        cls_name: str,
        stmts: list[ast.stmt],
        members: dict[str, str],
        attr_calls: dict[str, frozenset[tuple[str | None, str]]],
        bare_calls: dict[str, frozenset[str]],
        deleted: set[str],
    ) -> None:
        """Closed positive class-body statement allowlist.

        Only docstrings, `pass`, `def`/`async def`, and plain `Name = value`
        constant/attribute assignments (without forbidden skip/reflection nodes)
        are permitted directly inside a `TestCase` class body.
        """
        nonlocal module_tainted
        for item in stmts:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if item.name in ("__set_name__", "__init_subclass__", "__new__", "__prepare__"):
                    module_tainted = True
                deleted.discard(item.name)
                ac, bc = _collect_whole_ast_calls(item.body)
                attr_calls[item.name] = ac
                bare_calls[item.name] = bc
                if item.name.startswith("test_"):
                    bad_dec = _has_disallowed_test_method_decorator(item.decorator_list, file_name)
                elif item.name in _CLASS_LIFECYCLE_HOOKS:
                    bad_dec = _has_disallowed_lifecycle_decorator(item.decorator_list)
                else:
                    bad_dec = _has_disallowed_skip_decorator(item.decorator_list, aliases)
                # Check default arguments & decorators executed at class-def time
                # for reflection/mutation side effects (without tainting the whole
                # module on an ordinary `@unittest.skip` decorator of one method).
                default_nodes: list[ast.AST] = list(item.args.defaults) + [
                    d for d in item.args.kw_defaults if d is not None
                ]
                ann_nodes: list[ast.AST] = [
                    a.annotation
                    for a in (
                        list(item.args.posonlyargs)
                        + list(item.args.args)
                        + list(item.args.kwonlyargs)
                        + ([item.args.vararg] if item.args.vararg else [])
                        + ([item.args.kwarg] if item.args.kwarg else [])
                    )
                    if a.annotation is not None
                ] + ([item.returns] if item.returns is not None else [])
                exec_exprs.extend(default_nodes)
                exec_exprs.extend(item.decorator_list)
                exec_exprs.extend(ann_nodes)
                if (
                    default_nodes
                    and _has_forbidden(default_nodes, f"{cls_name}.{item.name}", include_skip_markers=False)
                ) or (
                    item.decorator_list
                    and _has_forbidden(list(item.decorator_list), f"{cls_name}.{item.name}", include_skip_markers=False)
                ):
                    module_tainted = True
                bad_body = _has_forbidden(list(item.body), f"{cls_name}.{item.name}")
                is_bad = (
                    bad_dec
                    or bad_body
                    or (item.name.startswith("test_") and _has_direct_yield(item.body))
                )
                if is_bad:
                    members[item.name] = "skipped"
                elif isinstance(item, ast.AsyncFunctionDef):
                    members[item.name] = "async"
                else:
                    members[item.name] = "sync"
                continue

            if isinstance(item, ast.Pass):
                continue

            if isinstance(item, ast.Expr):
                if isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
                    continue
                non_positive_class_bodies.add(cls_name)
                has_only_local_ns = any(
                    isinstance(n, ast.Name) and n.id in ("locals", "vars")
                    for n in ast.walk(item)
                )
                if not has_only_local_ns and _has_forbidden([item], cls_name):
                    module_tainted = True
                continue

            if isinstance(item, ast.Assign):
                if _has_forbidden([item], cls_name):
                    non_positive_class_bodies.add(cls_name)
                    module_tainted = True
                    continue
                if not all(isinstance(t, ast.Name) for t in item.targets):
                    non_positive_class_bodies.add(cls_name)
                    for t in item.targets:
                        root_nm = _root_name_of_expr(t)
                        if root_nm in all_defined_class_names and root_nm != cls_name:
                            module_tainted = True
                    continue
                for target in item.targets:
                    assert isinstance(target, ast.Name)
                    deleted.discard(target.id)
                    members[target.id] = "rebound_non_callable"
                exec_exprs.append(item.value)
                continue

            if isinstance(item, ast.AnnAssign):
                if _has_forbidden([item], cls_name):
                    non_positive_class_bodies.add(cls_name)
                    module_tainted = True
                    continue
                if not isinstance(item.target, ast.Name):
                    non_positive_class_bodies.add(cls_name)
                    root_nm = _root_name_of_expr(item.target)
                    if root_nm in all_defined_class_names and root_nm != cls_name:
                        module_tainted = True
                    continue
                if item.annotation is not None:
                    exec_exprs.append(item.annotation)
                if item.value is not None:
                    deleted.discard(item.target.id)
                    members[item.target.id] = "rebound_non_callable"
                    exec_exprs.append(item.value)
                continue

            # Any other class-body statement (`Delete`, `If`, `For`, `With`, `Try`,
            # `AugAssign`, nested `ClassDef`, etc.) fails the closed positive allowlist.
            non_positive_class_bodies.add(cls_name)
            if _has_forbidden([item], cls_name):
                module_tainted = True

    def _inspect_top_level_module(stmts: list[ast.stmt]) -> None:
        """Closed positive top-level Python module statement allowlist.

        Allows ONLY docstrings, `Import`, `ImportFrom`, `Pass`, `FunctionDef`,
        `AsyncFunctionDef`, `ClassDef`, `Assign`, `AnnAssign`, `sys.path.insert`/
        `sys.path.append`, `if __name__ == "__main__":`, and `if <cond>: raise ...`.
        Any other top-level executable statement (helper calls, `del`, `if`/`for`/
        `with`/`try`, etc.) taints the module and fails closed.
        """
        nonlocal module_tainted
        for node in stmts:
            if isinstance(node, (ast.Import, ast.ImportFrom, ast.Pass)):
                continue
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _drop_module_binding(node.name)
                top_funcs.add(node.name)
                ac, bc = _collect_whole_ast_calls(node.body)
                top_func_attr_calls[node.name] = ac
                top_func_bare_calls[node.name] = bc
                sig_nodes: list[ast.AST] = (
                    list(node.args.defaults)
                    + [d for d in node.args.kw_defaults if d is not None]
                    + list(node.decorator_list)
                )
                ann_nodes: list[ast.AST] = [
                    a.annotation
                    for a in (
                        list(node.args.posonlyargs)
                        + list(node.args.args)
                        + list(node.args.kwonlyargs)
                        + ([node.args.vararg] if node.args.vararg else [])
                        + ([node.args.kwarg] if node.args.kwarg else [])
                    )
                    if a.annotation is not None
                ] + ([node.returns] if node.returns is not None else [])
                exec_exprs.extend(sig_nodes)
                exec_exprs.extend(ann_nodes)
                if sig_nodes and _has_forbidden(sig_nodes, node.name, include_skip_markers=False):
                    module_tainted = True
                if _has_disallowed_skip_decorator(node.decorator_list, aliases) or _has_forbidden(
                    list(node.body), node.name
                ):
                    skipped_top_funcs.add(node.name)
                continue
            if isinstance(node, ast.ClassDef):
                _drop_module_binding(node.name)
                if node.decorator_list:
                    decorated_classes.add(node.name)
                if node.keywords:
                    keyword_classes.add(node.name)
                if _has_disallowed_skip_decorator(node.decorator_list, aliases):
                    raw_skipped_classes.add(node.name)
                cls_hdr_nodes: list[ast.AST] = (
                    list(node.bases) + list(node.keywords) + list(node.decorator_list)
                )
                exec_exprs.extend(cls_hdr_nodes)
                if cls_hdr_nodes and _has_forbidden(cls_hdr_nodes, node.name, include_skip_markers=False):
                    module_tainted = True

                members: dict[str, str] = {}
                attr_calls: dict[str, frozenset[tuple[str | None, str]]] = {}
                bare_calls: dict[str, frozenset[str]] = {}
                deleted: set[str] = set()
                _inspect_class_body(
                    node.name, node.body, members, attr_calls, bare_calls, deleted
                )

                class_members[node.name] = members
                class_attr_calls[node.name] = attr_calls
                class_bare_calls[node.name] = bare_calls
                deleted_members[node.name] = deleted

                same_file_bases: list[str] = []
                for base in node.bases:
                    bname = _dotted_name(base)
                    if bname is None:
                        continue
                    if isinstance(base, ast.Name):
                        same_file_bases.append(base.id)
                        if base.id in direct_async_testcase_names:
                            direct_tc.add(node.name)
                            direct_async_tc.add(node.name)
                        elif base.id in direct_testcase_names:
                            direct_tc.add(node.name)
                    else:
                        prefix, _, leaf = bname.rpartition(".")
                        if prefix in unittest_mod_aliases and leaf == "IsolatedAsyncioTestCase":
                            direct_tc.add(node.name)
                            direct_async_tc.add(node.name)
                        elif prefix in unittest_mod_aliases and leaf == "TestCase":
                            direct_tc.add(node.name)
                bases[node.name] = tuple(same_file_bases)
                continue

            # Whole-AST forbidden reflection/skip/mutation check on module-level code.
            if _has_forbidden([node], "<module>"):
                module_tainted = True
                continue

            if isinstance(node, ast.Expr):
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    continue
                if _is_allowed_sys_path_expr(node):
                    assert isinstance(node.value, ast.Call)
                    exec_exprs.extend(node.value.args)
                    exec_exprs.extend(kw.value for kw in node.value.keywords)
                    continue
                module_tainted = True
                continue

            if isinstance(node, ast.If):
                if _is_main_guard(node):
                    continue
                if _is_raise_only_guard(node):
                    exec_exprs.append(node.test)
                    continue
                module_tainted = True
                continue

            if isinstance(node, ast.Assign):
                exec_exprs.append(node.value)
                for target in node.targets:
                    names, attrs, deep_roots = _extract_target_names_and_attrs(target)
                    for nm in names:
                        _drop_module_binding(nm)
                    for cls_n, attr in attrs:
                        if cls_n in class_members:
                            if attr.startswith("__unittest"):
                                raw_skipped_classes.add(cls_n)
                            else:
                                deleted_members.setdefault(cls_n, set()).discard(attr)
                                class_members[cls_n][attr] = "rebound_non_callable"
                    for root_nm in deep_roots:
                        if root_nm in class_members:
                            raw_skipped_classes.add(root_nm)
                continue

            if isinstance(node, ast.AnnAssign):
                if node.annotation is not None:
                    exec_exprs.append(node.annotation)
                if node.value is not None:
                    exec_exprs.append(node.value)
                    names, attrs, deep_roots = _extract_target_names_and_attrs(node.target)
                    for nm in names:
                        _drop_module_binding(nm)
                    for cls_n, attr in attrs:
                        if cls_n in class_members:
                            if attr.startswith("__unittest"):
                                raw_skipped_classes.add(cls_n)
                            else:
                                deleted_members.setdefault(cls_n, set()).discard(attr)
                                class_members[cls_n][attr] = "rebound_non_callable"
                    for root_nm in deep_roots:
                        if root_nm in class_members:
                            raw_skipped_classes.add(root_nm)
                continue

            # Any other top-level statement (`Delete`, `For`, `With`, `Try`, `While`,
            # `Match`, `AugAssign`, etc.) fails the closed positive module allowlist.
            module_tainted = True

    _inspect_top_level_module(tree.body)

    frozen_deleted = {k: frozenset(v) for k, v in deleted_members.items()}
    has_load_tests = "load_tests" in top_funcs

    def _ancestors(cls_name: str) -> list[str]:
        """BFS MRO order starting at `cls_name` over same-file classes."""
        order: list[str] = []
        seen: set[str] = set()
        queue = [cls_name]
        while queue:
            cur = queue.pop(0)
            if cur in seen or cur not in class_members:
                continue
            seen.add(cur)
            order.append(cur)
            queue.extend(bases.get(cur, ()))
        return order

    ancestors_by_class: dict[str, list[str]] = {}
    eff_members_by_class: dict[str, dict[str, str]] = {}
    eff_attr_calls_by_class: dict[str, dict[str, frozenset[tuple[str | None, str]]]] = {}
    eff_bare_calls_by_class: dict[str, dict[str, frozenset[str]]] = {}
    skipped_methods_mut: dict[str, set[str]] = {}

    # Pass 1: resolve effective members & whole-AST call graphs in MRO order.
    for cls_name in class_members:
        anc = _ancestors(cls_name)
        ancestors_by_class[cls_name] = anc
        eff_members: dict[str, str] = {}
        eff_ac: dict[str, frozenset[tuple[str | None, str]]] = {}
        eff_bc: dict[str, frozenset[str]] = {}
        overridden: set[str] = set()
        for cur in anc:
            overridden.update(frozen_deleted.get(cur, frozenset()))
            for mname, mstate in class_members[cur].items():
                if mname in overridden:
                    continue
                overridden.add(mname)
                eff_members[mname] = mstate
                eff_ac[mname] = class_attr_calls.get(cur, {}).get(mname, frozenset())
                eff_bc[mname] = class_bare_calls.get(cur, {}).get(mname, frozenset())
        eff_members_by_class[cls_name] = eff_members
        eff_attr_calls_by_class[cls_name] = eff_ac
        eff_bare_calls_by_class[cls_name] = eff_bc
        skipped_methods_mut[cls_name] = {
            mname for mname, mstate in eff_members.items() if mstate == "skipped"
        }

    # Unified file-wide fixed-point propagation across top-level helpers, same-class
    # `self`/`cls`/`super()` calls, AND explicit cross-class `T._mute(self)` calls.
    changed = True
    while changed:
        changed = False
        for fname in top_funcs:
            if fname in skipped_top_funcs:
                continue
            if top_func_bare_calls.get(fname, frozenset()) & skipped_top_funcs:
                skipped_top_funcs.add(fname)
                changed = True
                continue
            for owner_cls, callee_m in top_func_attr_calls.get(fname, frozenset()):
                if owner_cls is not None and callee_m in skipped_methods_mut.get(owner_cls, set()):
                    skipped_top_funcs.add(fname)
                    changed = True
                    break
        for cls_name, eff_members in eff_members_by_class.items():
            sk = skipped_methods_mut[cls_name]
            ac_map = eff_attr_calls_by_class[cls_name]
            bc_map = eff_bare_calls_by_class[cls_name]
            for mname in eff_members:
                if mname in sk:
                    continue
                if bc_map.get(mname, frozenset()) & skipped_top_funcs:
                    sk.add(mname)
                    changed = True
                    continue
                for owner_cls, callee_m in ac_map.get(mname, frozenset()):
                    target_sk = sk if owner_cls is None else skipped_methods_mut.get(owner_cls, set())
                    if callee_m in target_sk:
                        sk.add(mname)
                        changed = True
                        break

    # Any import-time call in an allowed top-level or class-body expression that
    # references a file-defined class name or invokes a skipped top-level helper
    # can mutate test classes at import time -> taint the module.
    for expr in exec_exprs:
        for sub in ast.walk(expr):
            if not isinstance(sub, ast.Call):
                continue
            if isinstance(sub.func, ast.Name) and sub.func.id in skipped_top_funcs:
                module_tainted = True
                break
            if any(
                isinstance(n, ast.Name) and n.id in all_defined_class_names
                for n in ast.walk(sub)
            ):
                module_tainted = True
                break
        if module_tainted:
            break

    effective_skipped_methods: dict[str, frozenset[str]] = {
        cls_name: frozenset(sk) for cls_name, sk in skipped_methods_mut.items()
    }
    module_skipped = (
        module_tainted
        or ("setUpModule" in skipped_top_funcs)
        or ("tearDownModule" in skipped_top_funcs)
    )

    is_testcase: dict[str, bool] = {}
    is_async_testcase: dict[str, bool] = {}
    effectively_skipped_class: dict[str, bool] = {}
    active_tests_by_class: dict[str, frozenset[str]] = {}

    # Pass 2: compute class-level active status under the closed positive allowlist.
    for cls_name in class_members:
        anc = ancestors_by_class[cls_name]
        tc = any(a in direct_tc for a in anc)
        async_tc = any(a in direct_async_tc for a in anc)
        skipped_methods_cls = effective_skipped_methods[cls_name]
        lifecycle_hooks_skip = any(
            any(
                (hook in effective_skipped_methods.get(a, frozenset()))
                or class_members[a].get(hook) == "skipped"
                for a in anc
            )
            for hook in _CLASS_LIFECYCLE_HOOKS
        )
        overrides_internal = tc and any(
            override in class_members[a]
            for a in anc
            for override in _DISALLOWED_TESTCASE_OVERRIDES
        )
        disallowed_tc_class = tc and any(
            (a in decorated_classes) or (a in keyword_classes) or (a in non_positive_class_bodies)
            for a in anc
        )
        eff_skip = (
            module_skipped
            or any(a in raw_skipped_classes for a in anc)
            or disallowed_tc_class
            or lifecycle_hooks_skip
            or overrides_internal
        )
        is_testcase[cls_name] = tc
        is_async_testcase[cls_name] = async_tc
        effectively_skipped_class[cls_name] = eff_skip

        if not tc or eff_skip:
            active_tests_by_class[cls_name] = frozenset()
            continue

        active_names: set[str] = set()
        for mname, mstate in eff_members_by_class[cls_name].items():
            if not mname.startswith("test_") or mname in skipped_methods_cls:
                continue
            if mstate == "sync" or (mstate == "async" and async_tc):
                active_names.add(mname)
        active_tests_by_class[cls_name] = frozenset(active_names)

    has_test_def = (not module_skipped) and any(bool(tests) for tests in active_tests_by_class.values())

    return _PythonModuleInfo(
        top_funcs=frozenset(top_funcs),
        skipped_top_funcs=frozenset(skipped_top_funcs),
        class_members=class_members,
        deleted_members=frozen_deleted,
        bases=bases,
        is_testcase=is_testcase,
        is_async_testcase=is_async_testcase,
        effectively_skipped_class=effectively_skipped_class,
        effective_skipped_methods=effective_skipped_methods,
        active_tests_by_class=active_tests_by_class,
        has_load_tests=has_load_tests,
        has_test_def=has_test_def,
    )


def _lookup_class_member(
    info: _PythonModuleInfo, cls_name: str, member: str
) -> str | None:
    """Look up `member` state on `cls_name` in same-file MRO order.

    Returns state (`"sync"`, `"async"`, `"skipped"`, `"rebound_non_callable"`) or `None` if absent/deleted.
    """
    if member in info.effective_skipped_methods.get(cls_name, frozenset()):
        return "skipped"
    seen: set[str] = set()
    queue = [cls_name]
    while queue:
        cur = queue.pop(0)
        if cur in seen or cur not in info.class_members:
            continue
        seen.add(cur)
        if member in info.deleted_members.get(cur, frozenset()):
            return None
        if member in info.class_members[cur]:
            return info.class_members[cur][member]
        queue.extend(info.bases.get(cur, ()))
    return None


def _web_title_matches(cited_title: str, active_titles: tuple[str, ...]) -> bool:
    """Require exact match or an anchored prefix match with minimum specificity."""
    cited = cited_title.strip()
    if not cited:
        return False
    for actual in active_titles:
        norm = actual.strip()
        if norm == cited:
            return True
        if len(cited) >= _MIN_WEB_TITLE_PREFIX_LEN and norm.startswith(cited):
            return True
    return False


def validate_product_rulings(
    markdown_text: str,
    repo_root: pathlib.Path,
    preexisting_stale: frozenset[tuple[str, str]] = PREEXISTING_STALE_CITATIONS,
) -> ValidationReport:
    """Validate every ruling entry and every cited test file/symbol in `markdown_text`."""
    rulings, violations = parse_product_rulings(markdown_text)

    if not rulings:
        violations.append(
            Violation(1, "<document>", "no_rulings_found", "no ruling entries were parsed")
        )

    py_index, web_index, escaped_names = _index_test_files(repo_root)
    py_cache: dict[pathlib.Path, _PythonModuleInfo | str] = {}
    web_cache: dict[pathlib.Path, _VitestFileInfo] = {}
    matched_preexisting: set[tuple[str, str]] = set()
    seen_ruling_ids: dict[str, int] = {}

    for ruling in rulings:
        if ruling.ruling_id in seen_ruling_ids:
            violations.append(
                Violation(
                    ruling.header_line,
                    ruling.ruling_id,
                    "duplicate_ruling_id",
                    f"duplicate ruling id {ruling.ruling_id!r} (first seen at L{seen_ruling_ids[ruling.ruling_id]})",
                )
            )
        else:
            seen_ruling_ids[ruling.ruling_id] = ruling.header_line

        if len(ruling.status_lines) == 0:
            violations.append(
                Violation(
                    ruling.header_line,
                    ruling.ruling_id,
                    "missing_status",
                    "ruling has neither a `kept by:` test citation nor an explicit `OWED:` / `replaced:` status",
                )
            )
            continue

        if len(ruling.status_lines) > 1:
            lines_str = ", ".join(f"L{ln} ({kind})" for ln, kind, _ in ruling.status_lines)
            violations.append(
                Violation(
                    ruling.status_lines[1][0],
                    ruling.ruling_id,
                    "multiple_status_lines",
                    f"ruling declares multiple status lines: {lines_str}",
                )
            )

        kept_by_lines: list[int] = []
        for status_line, status_kind, status_body in ruling.status_lines:
            if status_kind in ("owed", "replaced") and not _is_substantive_reason(status_body):
                violations.append(
                    Violation(
                        status_line,
                        ruling.ruling_id,
                        "empty_status_reason",
                        f"`{status_kind}` status line must include a substantive reason (got {status_body!r})",
                    )
                )

            if status_kind == "kept_by":
                kept_by_lines.append(status_line)
                kept_cites = [c for c in ruling.citations if c.line == status_line and c.status_kind == "kept_by"]
                if not kept_cites:
                    violations.append(
                        Violation(
                            status_line,
                            ruling.ruling_id,
                            "kept_by_without_citations",
                            "`kept by` status cites no concrete test file",
                        )
                    )

        active_proof_lines: set[int] = set()
        ruling_had_cite_violation = False

        for cite in ruling.citations:
            # Guard against absolute paths or parent traversal.
            if cite.raw_file.startswith("/") or ".." in pathlib.PurePosixPath(cite.raw_file).parts:
                violations.append(
                    Violation(
                        cite.line,
                        ruling.ruling_id,
                        "path_outside_repo",
                        f"cited path escapes repository root: {cite.raw_file!r}",
                    )
                )
                ruling_had_cite_violation = True
                continue

            # Resolve cited file on disk and enforce collected-test path alignment.
            resolved: pathlib.Path | None = None
            if "/" in cite.raw_file:
                collected_ok = (
                    _is_collected_python_rel(cite.raw_file)
                    if cite.kind == "python"
                    else _is_collected_web_rel(cite.raw_file)
                )
                if not collected_ok:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "uncollected_test_file",
                            f"cited path {cite.raw_file!r} is outside the suite's collected test roots/patterns",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                resolved, escaped = _exact_case_resolve(repo_root, cite.raw_file)
                if escaped:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "path_outside_repo",
                            f"cited path resolves outside repository root: {cite.raw_file!r}",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
            else:
                if cite.kind == "web" and not cite.raw_file.endswith(".test.tsx"):
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "uncollected_test_file",
                            f"cited web test file {cite.raw_file!r} does not match vitest include `*.test.tsx`",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                if cite.kind == "python" and not cite.raw_file.startswith("test"):
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "uncollected_test_file",
                            f"cited Python file {cite.raw_file!r} does not match unittest `test*.py` discovery",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                index = py_index if cite.kind == "python" else web_index
                matches = index.get(cite.raw_file, [])
                if not matches and cite.raw_file in escaped_names:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "path_outside_repo",
                            f"bare test filename {cite.raw_file!r} resolves via symlink outside repository root",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                if len(matches) == 1:
                    resolved = matches[0]
                elif len(matches) > 1:
                    rels = [m.relative_to(repo_root).as_posix() for m in matches]
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "ambiguous_test_file",
                            f"bare test filename {cite.raw_file!r} matches multiple files: {rels}",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue

            if resolved is None:
                key = (ruling.ruling_id, cite.raw_file)
                if cite.status_kind == "owed" and key in preexisting_stale:
                    matched_preexisting.add(key)
                    continue
                violations.append(
                    Violation(
                        cite.line,
                        ruling.ruling_id,
                        "missing_test_file",
                        f"cited {cite.kind} test file does not exist: {cite.raw_file!r}",
                    )
                )
                ruling_had_cite_violation = True
                continue

            rel_disp = resolved.relative_to(repo_root).as_posix()
            if cite.kind == "python":
                if resolved not in py_cache:
                    try:
                        py_cache[resolved] = _inspect_python_file(resolved)
                    except SyntaxError as exc:
                        py_cache[resolved] = f"SyntaxError: {exc.msg} (line {exc.lineno})"
                info = py_cache[resolved]
                if isinstance(info, str):
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "unparseable_python_test",
                            f"{rel_disp}: {info}",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                if info.has_load_tests:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "unverifiable_load_tests",
                            f"{rel_disp} defines `load_tests(...)`, overriding static unittest discovery",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                if not info.has_test_def:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "empty_python_test_file",
                            f"{rel_disp} defines zero active collected `TestCase` `test_*` methods",
                        )
                    )
                    ruling_had_cite_violation = True
                if cite.symbol is None:
                    if info.has_test_def:
                        active_proof_lines.add(cite.line)
                elif "::" in cite.symbol:
                    cls_name, member = cite.symbol.split("::", 1)
                    if cls_name not in info.class_members:
                        violations.append(
                            Violation(
                                cite.line,
                                ruling.ruling_id,
                                "missing_python_class",
                                f"class {cls_name!r} not found in {rel_disp}",
                            )
                        )
                        ruling_had_cite_violation = True
                    elif member.startswith("test_") and not info.is_testcase[cls_name]:
                        violations.append(
                            Violation(
                                cite.line,
                                ruling.ruling_id,
                                "uncollected_python_test",
                                f"{cls_name}::{member} in {rel_disp} is not on a `unittest.TestCase` subclass",
                            )
                        )
                        ruling_had_cite_violation = True
                    elif info.effectively_skipped_class[cls_name]:
                        violations.append(
                            Violation(
                                cite.line,
                                ruling.ruling_id,
                                "skipped_python_test",
                                f"{cls_name}::{member} in {rel_disp} inherits an unconditional skip/expectedFailure",
                            )
                        )
                        ruling_had_cite_violation = True
                    else:
                        state = _lookup_class_member(info, cls_name, member)
                        if state is None:
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "missing_python_method",
                                    f"method {cls_name}::{member} not found in {rel_disp}",
                                )
                            )
                            ruling_had_cite_violation = True
                        elif state in ("skipped", "rebound_non_callable"):
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "skipped_python_test",
                                    f"{cls_name}::{member} in {rel_disp} is skipped or rebound to non-callable",
                                )
                            )
                            ruling_had_cite_violation = True
                        elif member.startswith("test_") and state == "async" and not info.is_async_testcase[cls_name]:
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "unawaited_async_test",
                                    f"{cls_name}::{member} in {rel_disp} is `async def` on a non-IsolatedAsyncioTestCase",
                                )
                            )
                            ruling_had_cite_violation = True
                        elif member.startswith("test_"):
                            active_proof_lines.add(cite.line)
                else:
                    if cite.symbol in info.class_members:
                        if info.effectively_skipped_class[cite.symbol]:
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "skipped_python_test",
                                    f"class {cite.symbol!r} in {rel_disp} is unconditionally skipped",
                                )
                            )
                            ruling_had_cite_violation = True
                        elif info.is_testcase[cite.symbol]:
                            if not info.active_tests_by_class[cite.symbol]:
                                violations.append(
                                    Violation(
                                        cite.line,
                                        ruling.ruling_id,
                                        "empty_python_test_class",
                                        f"TestCase class {cite.symbol!r} in {rel_disp} has zero active `test_*` methods",
                                    )
                                )
                                ruling_had_cite_violation = True
                            else:
                                active_proof_lines.add(cite.line)
                        else:
                            has_fake_tests = any(
                                m.startswith("test_") for m in info.class_members[cite.symbol]
                            )
                            if has_fake_tests:
                                violations.append(
                                    Violation(
                                        cite.line,
                                        ruling.ruling_id,
                                        "uncollected_python_test",
                                        f"class {cite.symbol!r} in {rel_disp} defines `test_*` methods but is not a `TestCase`",
                                    )
                                )
                                ruling_had_cite_violation = True
                    elif cite.symbol in info.top_funcs:
                        if cite.symbol.startswith("test_"):
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "uncollected_python_test",
                                    f"top-level function {cite.symbol!r} in {rel_disp} is not collected by unittest",
                                )
                            )
                            ruling_had_cite_violation = True
                        elif cite.symbol in info.skipped_top_funcs:
                            violations.append(
                                Violation(
                                    cite.line,
                                    ruling.ruling_id,
                                    "skipped_python_test",
                                    f"function {cite.symbol!r} in {rel_disp} is unconditionally skipped",
                                )
                            )
                            ruling_had_cite_violation = True
                    else:
                        violations.append(
                            Violation(
                                cite.line,
                                ruling.ruling_id,
                                "missing_python_symbol",
                                f"symbol {cite.symbol!r} not found in {rel_disp}",
                            )
                        )
                        ruling_had_cite_violation = True
            else:
                if resolved not in web_cache:
                    raw_js = resolved.read_text(encoding="utf-8")
                    web_cache[resolved] = _inspect_vitest_file(raw_js, filename=rel_disp)
                winfo = web_cache[resolved]
                if winfo.parse_error:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "unparseable_web_test",
                            f"{rel_disp}: {winfo.parse_error}",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                if winfo.has_only:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "web_test_uses_only",
                            f"{rel_disp} uses `.only` ({', '.join(winfo.only_forms)}), starving sibling tests",
                        )
                    )
                    ruling_had_cite_violation = True
                    continue
                if not winfo.has_active:
                    violations.append(
                        Violation(
                            cite.line,
                            ruling.ruling_id,
                            "empty_web_test_file",
                            f"{rel_disp} has zero active `it(...)`/`test(...)` blocks",
                        )
                    )
                    ruling_had_cite_violation = True
                elif cite.web_title:
                    if not _web_title_matches(cite.web_title, winfo.active_titles):
                        violations.append(
                            Violation(
                                cite.line,
                                ruling.ruling_id,
                                "missing_web_test_title",
                                f"active Vitest test title {cite.web_title!r} not found in {rel_disp}",
                            )
                        )
                        ruling_had_cite_violation = True
                    else:
                        active_proof_lines.add(cite.line)
                else:
                    active_proof_lines.add(cite.line)

        if not ruling_had_cite_violation:
            for kb_line in kept_by_lines:
                has_cites_on_line = any(
                    c.line == kb_line and c.status_kind == "kept_by" for c in ruling.citations
                )
                if has_cites_on_line and kb_line not in active_proof_lines:
                    violations.append(
                        Violation(
                            kb_line,
                            ruling.ruling_id,
                            "kept_by_without_active_test",
                            "`kept by` cites only helper symbols and no active runnable test or TestCase",
                        )
                    )

    unused = preexisting_stale - matched_preexisting
    for ruling_id, raw_file in sorted(unused):
        violations.append(
            Violation(
                0,
                ruling_id,
                "obsolete_preexisting_allowlist",
                f"allowlisted stale citation ({ruling_id!r}, {raw_file!r}) is no longer stale — remove it from PREEXISTING_STALE_CITATIONS",
            )
        )

    violations.sort(key=lambda v: (v.line == 0, v.line, v.ruling_id, v.code, v.detail))

    return ValidationReport(
        rulings=tuple(rulings),
        violations=tuple(violations),
        matched_preexisting=frozenset(matched_preexisting),
        unused_preexisting=frozenset(unused),
    )


class ProductRulingsCitationsTest(unittest.TestCase):
    """Validates the real `PRODUCT_RULINGS.md` on disk against the repository."""

    def test_every_ruling_and_cited_test_in_PRODUCT_RULINGS_is_valid(self):
        self.assertTrue(
            PRODUCT_RULINGS_PATH.is_file(),
            "PRODUCT_RULINGS.md must exist at repository root",
        )
        text = PRODUCT_RULINGS_PATH.read_text(encoding="utf-8")
        report = validate_product_rulings(text, REPO_ROOT)
        self.assertGreaterEqual(
            len(report.rulings),
            107,
            f"expected at least 107 parsed rulings in PRODUCT_RULINGS.md, found {len(report.rulings)}",
        )
        self.assertEqual(
            [v.format() for v in report.violations],
            [],
            "PRODUCT_RULINGS.md has invalid ruling status or broken test citations:\n"
            + "\n".join(v.format() for v in report.violations),
        )

    def test_every_real_web_test_file_matches_pattern_and_has_active_tests(self):
        """Every real `web/src/**/*.test.tsx` file must match `_WEB_FILE_RE` and have active tests."""
        web_src = REPO_ROOT / WEB_TEST_ROOT
        web_files = sorted(p for p in web_src.rglob("*.test.tsx") if p.is_file())
        self.assertGreater(len(web_files), 0, "expected real web test files under web/src/")
        unmatched = []
        inactive = []
        only_files = []
        parse_errors = []
        for path in web_files:
            rel = path.relative_to(REPO_ROOT).as_posix()
            if not _WEB_FILE_RE.fullmatch(rel):
                unmatched.append(rel)
            info = _inspect_vitest_file(path.read_text(encoding="utf-8"), filename=rel)
            if info.parse_error:
                parse_errors.append(f"{rel}: {info.parse_error}")
            if info.has_only:
                only_files.append(rel)
            if not info.has_active:
                inactive.append(rel)
        self.assertEqual(unmatched, [], f"real web test files not matched by _WEB_FILE_RE: {unmatched}")
        self.assertEqual(parse_errors, [], f"real web test files failed TSX parse: {parse_errors}")
        self.assertEqual(only_files, [], f"real web test files use `.only`: {only_files}")
        self.assertEqual(inactive, [], f"real web test files not recognized as active: {inactive}")


class ProductRulingsCitationsSelfTest(unittest.TestCase):
    """Kill-table / mutation self-tests proving the parser and validator fail closed."""

    def _make_repo(self) -> tempfile.TemporaryDirectory[str]:
        tmp = tempfile.TemporaryDirectory()
        root = pathlib.Path(tmp.name)
        (root / "packages/spine/tests").mkdir(parents=True)
        (root / "road").mkdir(parents=True)
        (root / "evals").mkdir(parents=True)
        (root / "web/src/console").mkdir(parents=True)

        (root / "packages/spine/tests/test_alpha.py").write_text(
            "import unittest\n\n"
            "def _helper():\n"
            "    return True\n\n"
            "class AlphaBase(unittest.TestCase):\n"
            "    def test_inherited(self):\n"
            "        self.assertTrue(True)\n\n"
            "class AlphaTest(AlphaBase):\n"
            "    def test_one(self):\n"
            "        self.assertTrue(True)\n\n"
            "    def test_two(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        (root / "packages/spine/tests/test_beta.py").write_text(
            "import unittest\n\n"
            "class BetaTest(unittest.TestCase):\n"
            "    def test_beta_only(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        (root / "packages/spine/tests/test_empty_py.py").write_text(
            "# No test_* functions or methods defined here.\n"
            "CONSTANT = 1\n",
            encoding="utf-8",
        )
        (root / "web/src/console/Widget.test.tsx").write_text(
            "import { describe, it, expect } from 'vitest'\n"
            "describe('Widget suite', () => {\n"
            "  it('W-1 renders the guarded panel ' + 'without leaking', () => {\n"
            "    expect(true).toBe(true)\n"
            "  })\n"
            "  it.each([1, 2])('E-1 parameterized row %i', (n) => {\n"
            "    expect(n).toBeGreaterThan(0)\n"
            "  })\n"
            "  it.concurrent('C-1 concurrent check', () => {\n"
            "    expect(true).toBe(true)\n"
            "  })\n"
            "})\n",
            encoding="utf-8",
        )
        (root / "web/src/console/Empty.test.tsx").write_text(
            "import { describe } from 'vitest'\n"
            "// it('commented out fake test', () => {})\n"
            "describe('no runnable tests here', () => {\n"
            "  // it.skip('also skipped', () => {})\n"
            "})\n",
            encoding="utf-8",
        )
        (root / "web/src/console/SkippedOnly.test.tsx").write_text(
            "import { describe, it } from 'vitest'\n"
            "describe('only skipped', () => {\n"
            "  it.skip('never runs', () => {})\n"
            "  it.todo('not written yet')\n"
            "})\n",
            encoding="utf-8",
        )
        return tmp

    def _validate(
        self,
        md: str,
        root: pathlib.Path,
        preexisting: frozenset[tuple[str, str]] = frozenset(),
    ) -> ValidationReport:
        return validate_product_rulings(md, root, preexisting_stale=preexisting)

    def test_positive_controls_pass_cleanly(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Product rulings\n\n"
                "# Section A\n\n"
                "**ruling 1 (2026-12-01)** · source `example.md:1-1`\n\n"
                "<!-- BEGIN ruling 1 -->\n"
                "Historical text mentioning `does_not_exist_historical.py::Gone::method`.\n"
                "<!-- END ruling 1 -->\n\n"
                "kept by: packages/spine/tests/test_alpha.py::AlphaTest::test_one; "
                "test_alpha.py AlphaTest::test_inherited; test_alpha.py _helper\n\n"
                "**ruling 2 (2026-12-01)** · source `example.md:2-2`\n\n"
                "kept by: Widget.test.tsx W-1 renders the guarded panel without leaking; "
                "Widget.test.tsx E-1 parameterized row %i; "
                "Widget.test.tsx C-1 concurrent check\n\n"
                "**ruling 3 (2026-12-01)** · source `example.md:3-3`\n\n"
                "OWED: no test yet.\n\n"
                "**ruling 4 (2026-12-01)** · source `example.md:4-4`\n\n"
                "replaced: superseded by ruling 1\n"
            )
            report = self._validate(md, root)
            self.assertEqual(len(report.rulings), 4)
            self.assertEqual([v.format() for v in report.violations], [])

    def test_fails_on_nonexistent_python_test_file(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 10 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/test_does_not_exist.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual([v.code for v in report.violations], ["missing_test_file"])

    def test_fails_on_missing_python_class_and_method(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 11 (2026-12-01)**\n\n"
                "kept by: test_alpha.py::MissingClass::test_bar; "
                "test_alpha.py::AlphaTest::test_missing; "
                "test_alpha.py MissingSymbol\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [v.code for v in report.violations],
                ["missing_python_class", "missing_python_method", "missing_python_symbol"],
            )

    def test_fails_on_python_file_with_zero_tests(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 12 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/test_empty_py.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual([v.code for v in report.violations], ["empty_python_test_file"])

    def test_fails_on_nonexistent_or_empty_or_skipped_web_test_file(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 13 (2026-12-01)**\n\n"
                "kept by: web/src/console/Missing.test.tsx\n\n"
                "**ruling 14 (2026-12-01)**\n\n"
                "kept by: web/src/console/Empty.test.tsx\n\n"
                "**ruling 15 (2026-12-01)**\n\n"
                "kept by: SkippedOnly.test.tsx\n\n"
                "**ruling 16 (2026-12-01)**\n\n"
                "kept by: Widget.test.tsx W-99 renamed test title that does not exist\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [v.code for v in report.violations],
                [
                    "missing_test_file",
                    "empty_web_test_file",
                    "empty_web_test_file",
                    "missing_web_test_title",
                ],
            )

    def test_vitest_ast_blocks_regex_desync_method_calls_decls_fails_and_skipped_describes(self):
        """Regression suite for R1 P0 Vitest AST and scope-tracking bypasses."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/RegexDesync.test.tsx").write_text(
                "const apostropheRe = /'/;\n"
                "/* it('commented out fake test', () => {}) */\n"
                "export const ok = apostropheRe.source\n",
                encoding="utf-8",
            )
            (root / "web/src/console/MethodAndDecl.test.tsx").write_text(
                "export const digits = /^\\d+$/.test('123');\n"
                "export function test(name: string, fn: () => void) { return [name, fn] }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/FailsOnly.test.tsx").write_text(
                "import { it, test } from 'vitest'\n"
                "it.fails('known broken', () => { throw new Error('boom') })\n"
                "test.fails('also broken', () => { throw new Error('boom') })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/SkippedDescribe.test.tsx").write_text(
                "import { describe, it, test } from 'vitest'\n"
                "describe.skip('skipped suite', () => {\n"
                "  it('S-1 nested inside describe.skip', () => {})\n"
                "})\n"
                "describe.skipIf(true)('conditional skip', () => {\n"
                "  test('S-2 nested inside describe.skipIf', () => {})\n"
                "})\n"
                "describe.todo('todo suite', () => {\n"
                "  it('S-3 nested inside describe.todo', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/MixedTitles.test.tsx").write_text(
                "import { describe, it, expect } from 'vitest'\n"
                "const fakeStr = \"it('FAKE-STR', () => {})\";\n"
                "const fakeTpl = `it('FAKE-TPL', () => {})`;\n"
                "describe('PROMISED-EMPTY-DESCRIBE', () => {})\n"
                "describe.skip('skipped', () => {\n"
                "  it('SKIPPED-TITLE', () => {})\n"
                "})\n"
                "it('REAL-ACTIVE', () => { expect(fakeStr + fakeTpl).toBeTruthy() })\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 101 (2026-12-01)**\n\n"
                "kept by: web/src/console/RegexDesync.test.tsx\n\n"
                "**ruling 102 (2026-12-01)**\n\n"
                "kept by: web/src/console/MethodAndDecl.test.tsx\n\n"
                "**ruling 103 (2026-12-01)**\n\n"
                "kept by: web/src/console/FailsOnly.test.tsx\n\n"
                "**ruling 104 (2026-12-01)**\n\n"
                "kept by: web/src/console/SkippedDescribe.test.tsx\n\n"
                "**ruling 105 (2026-12-01)**\n\n"
                "kept by: MixedTitles.test.tsx FAKE-STR; "
                "MixedTitles.test.tsx FAKE-TPL; "
                "MixedTitles.test.tsx PROMISED-EMPTY-DESCRIBE; "
                "MixedTitles.test.tsx SKIPPED-TITLE; "
                "MixedTitles.test.tsx REAL-ACTIVE\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 101 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 102 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 103 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 104 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 105 (2026-12-01)", "missing_web_test_title"),
                ],
            )

    def test_citation_extraction_catches_multiline_chained_backticked_linked_and_web_titles(self):
        """Regression suite for R1 P0 citation extraction drop bypasses."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 201 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one;\n"
                "  test_alpha.py AlphaTest::test_DOES_NOT_EXIST\n\n"
                "**ruling 202 (2026-12-01)**\n\n"
                "kept by: [test_alpha.py](packages/spine/tests/test_alpha.py), `AlphaTest.test_DOES_NOT_EXIST`\n\n"
                "**ruling 203 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one; "
                "[test_beta.py](packages/spine/tests/test_beta.py), `AlphaTest.test_one`\n\n"
                "**ruling 204 (2026-12-01)**\n\n"
                "kept by: `test_alpha.py` AlphaTest::test_DOES_NOT_EXIST; "
                "`test_alpha.py` `test_DOES_NOT_EXIST`; "
                "`test_alpha.py` `MissingClass`\n\n"
                "**ruling 205 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, AlphaTest::test_DOES_NOT_EXIST; "
                "test_alpha.py::AlphaTest::test_one and AlphaTest::test_ALSO_MISSING; "
                "test_alpha.py, AlphaTest.test_DOT_MISSING\n\n"
                "**ruling 206 (2026-12-01)**\n\n"
                "kept by: Widget.test.tsx `NONEXISTENT BACKTICK`; "
                "Widget.test.tsx W-1 renders the guarded panel, Widget.test.tsx NONEXISTENT SECOND; "
                "[Widget.test.tsx](web/src/console/Widget.test.tsx) NONEXISTENT LINKED; "
                "Widget.test.tsx on error does something fake\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 201 (2026-12-01)", "missing_python_method"),
                    ("ruling 202 (2026-12-01)", "missing_python_method"),
                    ("ruling 203 (2026-12-01)", "missing_python_class"),
                    ("ruling 204 (2026-12-01)", "missing_python_method"),
                    ("ruling 204 (2026-12-01)", "missing_python_symbol"),
                    ("ruling 204 (2026-12-01)", "missing_python_symbol"),
                    ("ruling 205 (2026-12-01)", "missing_python_method"),
                    ("ruling 205 (2026-12-01)", "missing_python_method"),
                    ("ruling 205 (2026-12-01)", "missing_python_method"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                    ("ruling 206 (2026-12-01)", "missing_web_test_title"),
                ],
            )

    def test_python_ast_rejects_unconditionally_skipped_and_bare_non_testcase_classes(self):
        """Regression suite for R1 P1 skipped-Python bypass and P2 bare-class bypass."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_all_skipped.py").write_text(
                "import unittest\n\n"
                "@unittest.skip('deferred forever')\n"
                "class SkippedClass(unittest.TestCase):\n"
                "    def test_inside_skipped_class(self):\n"
                "        pass\n\n"
                "class PartiallySkipped(unittest.TestCase):\n"
                "    @unittest.skipIf(True, 'always skipped')\n"
                "    def test_skipped_method(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_mixed_skip.py").write_text(
                "import unittest\n\n"
                "class MixedTest(unittest.TestCase):\n"
                "    def test_active(self):\n"
                "        self.assertTrue(True)\n\n"
                "    @unittest.skip('muted')\n"
                "    def test_muted(self):\n"
                "        pass\n\n"
                "@unittest.skip('whole class muted')\n"
                "class MutedClass(unittest.TestCase):\n"
                "    def test_hidden(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_bare_class.py").write_text(
                "class FakeNonTestCase:\n"
                "    def test_never_collected_by_unittest(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 301 (2026-12-01)**\n\n"
                "kept by: test_all_skipped.py\n\n"
                "**ruling 302 (2026-12-01)**\n\n"
                "kept by: test_mixed_skip.py MixedTest::test_muted; "
                "test_mixed_skip.py MutedClass; "
                "test_mixed_skip.py MutedClass::test_hidden\n\n"
                "**ruling 303 (2026-12-01)**\n\n"
                "kept by: test_bare_class.py FakeNonTestCase::test_never_collected_by_unittest\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 301 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 302 (2026-12-01)", "skipped_python_test"),
                    ("ruling 302 (2026-12-01)", "skipped_python_test"),
                    ("ruling 302 (2026-12-01)", "skipped_python_test"),
                    ("ruling 303 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 303 (2026-12-01)", "uncollected_python_test"),
                ],
            )

    def test_markdown_fence_and_verbatim_marker_desync_hardening(self):
        """Regression suite for R1 P1 code-fence and single-line/trailing verbatim desync."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 401 (2026-12-01)**\n\n"
                "    ```not a fence\n"
                "OWED: real owed ruling\n\n"
                "**ruling 402 (2026-12-01)**\n\n"
                "kept by: test_never_hidden_by_indent.py\n\n"
                "**ruling 403 (2026-12-01)**\n\n"
                "```inline code span```\n"
                "OWED: real owed ruling\n\n"
                "**ruling 404 (2026-12-01)**\n\n"
                "kept by: test_never_hidden_by_inline_backticks.py\n\n"
                "**ruling 405 (2026-12-01)**\n\n"
                "<!-- BEGIN ruling 405 --> verbatim text <!-- END ruling 405 -->\n"
                "OWED: real owed ruling\n\n"
                "**ruling 406 (2026-12-01)**\n\n"
                "kept by: test_never_swallowed_by_single_line_verbatim.py\n\n"
                "**ruling 407 (2026-12-01)**\n\n"
                "<!-- BEGIN ruling 407 --> trailing text\n"
                "OWED: real owed ruling\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 402 (2026-12-01)", "missing_test_file"),
                    ("ruling 404 (2026-12-01)", "missing_test_file"),
                    ("ruling 406 (2026-12-01)", "missing_test_file"),
                    ("ruling 407 (2026-12-01)", "malformed_verbatim_marker"),
                ],
            )

    def test_symlink_repo_escape_blocked_for_bare_and_relative_citations(self):
        """Regression suite for R1 P1 symlink repo-escape bypass."""
        with self._make_repo() as td, tempfile.TemporaryDirectory() as outside_td:
            root = pathlib.Path(td)
            outside = pathlib.Path(outside_td)
            ext_py = outside / "test_escaped.py"
            ext_py.write_text(
                "import unittest\nclass E(unittest.TestCase):\n    def test_x(self): pass\n",
                encoding="utf-8",
            )
            ext_web = outside / "Escaped.test.tsx"
            ext_web.write_text("it('escaped', () => {})\n", encoding="utf-8")

            (root / "packages/spine/tests/test_escaped.py").symlink_to(ext_py)
            (root / "web/src/console/Escaped.test.tsx").symlink_to(ext_web)

            md = (
                "# Section\n\n"
                "**ruling 501 (2026-12-01)**\n\n"
                "kept by: test_escaped.py; packages/spine/tests/test_escaped.py; "
                "Escaped.test.tsx; web/src/console/Escaped.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [v.code for v in report.violations],
                [
                    "path_outside_repo",
                    "path_outside_repo",
                    "path_outside_repo",
                    "path_outside_repo",
                ],
            )

    def test_p2_placeholder_reasons_list_and_italic_headers_and_duplicate_ids(self):
        """Regression suite for R1 P2 status reasons, list/italic headers, and duplicate IDs."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 601 (2026-12-01)**\n\n"
                "OWED: -\n\n"
                "**ruling 602 (2026-12-01)**\n\n"
                "OWED: TBD\n\n"
                "**ruling 603 (2026-12-01)**\n\n"
                "replaced: ...\n\n"
                "- **ruling 604 (2026-12-01)**\n\n"
                "List-prefixed ruling missing its status line.\n\n"
                "**ruling 605 — *urgent* safety case**\n\n"
                "Italic-containing bold ruling missing its status line.\n\n"
                "**ruling 601 (2026-12-01)**\n\n"
                "OWED: duplicate ruling id must be flagged\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 601 (2026-12-01)", "empty_status_reason"),
                    ("ruling 602 (2026-12-01)", "empty_status_reason"),
                    ("ruling 603 (2026-12-01)", "empty_status_reason"),
                    ("ruling 604 (2026-12-01)", "missing_status"),
                    ("ruling 605 — *urgent* safety case", "missing_status"),
                    ("ruling 601 (2026-12-01)", "duplicate_ruling_id"),
                ],
            )

    def test_fails_on_ruling_with_neither_citation_nor_owed_marker(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 20 (2026-12-01)**\n\n"
                "Asked: some question with no status line beneath it.\n\n"
                "## Ruling 21 — Markdown subheading ruling\n\n"
                "Also missing a status line.\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 20 (2026-12-01)", "missing_status"),
                    ("Ruling 21 — Markdown subheading ruling", "missing_status"),
                ],
            )

    def test_fails_on_kept_by_without_files_or_multiple_status_lines(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 22 (2026-12-01)**\n\n"
                "kept by: verified manually by eye\n\n"
                "**ruling 23 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one\n"
                "OWED: contradictory second status\n\n"
                "**ruling 24 (2026-12-01)**\n\n"
                "kept by: test_alpha.py _helper\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 22 (2026-12-01)", "kept_by_without_citations"),
                    ("ruling 23 (2026-12-01)", "multiple_status_lines"),
                    ("ruling 24 (2026-12-01)", "kept_by_without_active_test"),
                ],
            )

    def test_markdown_edges_backticks_links_multi_citations_and_code_blocks(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md_ok = (
                "# Section\n\n"
                "**ruling 30 (2026-12-01)**\n\n"
                "```markdown\n"
                "**fake ruling inside code block**\n"
                "kept by: test_never_parsed.py\n"
                "```\n\n"
                "kept by: `test_alpha.py`, `AlphaTest.test_one` and `AlphaTest.test_two`; "
                "[AlphaTest::test_inherited](packages/spine/tests/test_alpha.py); "
                "[Widget.test.tsx](web/src/console/Widget.test.tsx)\n"
            )
            ok_report = self._validate(md_ok, root)
            self.assertEqual(len(ok_report.rulings), 1)
            self.assertEqual([v.format() for v in ok_report.violations], [])

            md_bad = (
                "# Section\n\n"
                "**ruling 31 (2026-12-01)**\n\n"
                "```\n"
                "OWED: spoofed inside code fence\n"
                "```\n\n"
                "**ruling 32 (2026-12-01)**\n\n"
                "kept by: [test_alpha.py](packages/spine/tests/test_missing_target.py)\n\n"
                "**ruling 33 (2026-12-01)**\n\n"
                "kept by: `test_alpha.py`, `AlphaTest.test_does_not_exist`\n"
            )
            bad_report = self._validate(md_bad, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in bad_report.violations],
                [
                    ("ruling 31 (2026-12-01)", "missing_status"),
                    ("ruling 32 (2026-12-01)", "missing_test_file"),
                    ("ruling 33 (2026-12-01)", "missing_python_method"),
                ],
            )

    def test_fails_on_unclosed_verbatim_or_code_fence_and_path_traversal(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md_unclosed = (
                "# Section\n\n"
                "**ruling 40 (2026-12-01)**\n\n"
                "<!-- BEGIN ruling 40 -->\n"
                "Never closed, which would otherwise swallow ruling 41.\n\n"
                "**ruling 41 (2026-12-01)**\n\n"
                "kept by: test_missing.py\n"
            )
            r1 = self._validate(md_unclosed, root)
            self.assertIn("unclosed_begin_marker", [v.code for v in r1.violations])

            md_unclosed_fence = (
                "# Section\n\n"
                "**ruling 41b (2026-12-01)**\n\n"
                "```markdown\n"
                "Never closed code fence.\n"
            )
            r_fence = self._validate(md_unclosed_fence, root)
            self.assertIn("unclosed_code_fence", [v.code for v in r_fence.violations])

            md_traversal = (
                "# Section\n\n"
                "**ruling 42 (2026-12-01)**\n\n"
                "kept by: ../outside_test.py\n"
            )
            r2 = self._validate(md_traversal, root)
            self.assertEqual([v.code for v in r2.violations], ["path_outside_repo"])

    def test_fails_on_ambiguous_bare_filename_across_test_roots(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "road/test_alpha.py").write_text(
                "import unittest\nclass RoadAlpha(unittest.TestCase):\n    def test_road_side(self): pass\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 50 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one\n"
            )
            report = self._validate(md, root)
            self.assertEqual([v.code for v in report.violations], ["ambiguous_test_file"])

    def test_preexisting_allowlist_is_exact_owed_only_and_non_rotting(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            allow = frozenset({("ruling 60 (2026-12-01)", "test_gone.py")})

            md_owed = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "OWED: partial note referencing test_gone.py\n"
            )
            self.assertEqual(self._validate(md_owed, root, preexisting=allow).violations, ())

            md_kept = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "OWED: first line\n"
                "kept by: test_gone.py\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_kept, root, preexisting=allow).violations],
                ["missing_test_file", "multiple_status_lines", "obsolete_preexisting_allowlist"],
            )

            md_fixed = (
                "# Section\n\n"
                "**ruling 60 (2026-12-01)**\n\n"
                "OWED: stale note was cleaned up\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_fixed, root, preexisting=allow).violations],
                ["obsolete_preexisting_allowlist"],
            )

    def test_hardening_edges_owed_bad_symbol_malformed_colons_string_spoof_and_case(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/StringSpoof.test.tsx").write_text(
                "export const fake = \"it('not a real test', () => {})\";\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 70 (2026-12-01)**\n\n"
                "OWED: partial: test_alpha.py AlphaTest::test_removed\n\n"
                "**ruling 71 (2026-12-01)**\n\n"
                "kept by: test_alpha.py:: ; test_alpha.py::A::B::C\n\n"
                "**ruling 72 (2026-12-01)**\n\n"
                "kept by: web/src/console/StringSpoof.test.tsx\n\n"
                "**ruling 73 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/Test_Alpha.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 70 (2026-12-01)", "missing_python_method"),
                    ("ruling 71 (2026-12-01)", "malformed_symbol"),
                    ("ruling 71 (2026-12-01)", "malformed_symbol"),
                    ("ruling 72 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 73 (2026-12-01)", "uncollected_test_file"),
                ],
            )

    def test_r2_p0_dotted_web_filenames_matched_and_validated(self):
        """Regression suite for R2 P0 dotted web test filenames."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/ReportPage.appeal-notice.test.tsx").write_text(
                "import { it, expect } from 'vitest'\n"
                "it('renders appeal notice', () => { expect(true).toBe(true) })\n",
                encoding="utf-8",
            )
            md_ok = (
                "# Section\n\n"
                "**ruling 701 (2026-12-01)**\n\n"
                "kept by: web/src/ReportPage.appeal-notice.test.tsx\n"
            )
            self.assertEqual(self._validate(md_ok, root).violations, ())

            md_bad = (
                "# Section\n\n"
                "**ruling 702 (2026-12-01)**\n\n"
                "kept by: test_alpha.py; web/src/ReportPage.NONEXISTENT.test.tsx\n"
            )
            self.assertEqual(
                [(v.ruling_id, v.code) for v in self._validate(md_bad, root).violations],
                [("ruling 702 (2026-12-01)", "missing_test_file")],
            )

    def test_r2_p0_vitest_jsx_apostrophe_post_paren_regex_fails_runif_generics_and_templates(self):
        """Regression suite for R2 P0 TSX AST and Vitest scope-tracker defects."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/JsxApostrophe.test.tsx").write_text(
                "export const el = <p>Don't run this</p>\n"
                "/* it('commented out after JSX apostrophe', () => {}) */\n",
                encoding="utf-8",
            )
            (root / "web/src/console/PostParenRegex.test.tsx").write_text(
                "if (true) /'/.test('a'); /* it('same-line commented fake', () => {}) */\n"
                "if (true) /'/.test('b');\n"
                "/* it('next-line commented fake', () => {}) */\n",
                encoding="utf-8",
            )
            (root / "web/src/console/FailsRunIfSuite.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "describe.fails('failing suite', () => {\n"
                "  it('F-1 nested inside describe.fails', () => {})\n"
                "})\n"
                "describe.runIf(false)('conditional suite', () => {\n"
                "  it('R-1 nested inside describe.runIf', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/GenericAndTaggedSkip.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "const v = 1\n"
                "describe.skip.each<number>([1, 2])('generic skip', () => {\n"
                "  it('G-1 nested inside generic skip', () => {})\n"
                "})\n"
                "describe.skip.each`col\\n${v}`('tagged tpl skip', () => {\n"
                "  it('T-1 nested inside tagged template skip', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/InterpolatedTitle.test.tsx").write_text(
                "import { it, expect } from 'vitest'\n"
                "const state = 'open'\n"
                "it(`(R3-D1) ${state}`, async () => { expect(state).toBe('open') })\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 710 (2026-12-01)**\n\n"
                "kept by: web/src/console/JsxApostrophe.test.tsx\n\n"
                "**ruling 711 (2026-12-01)**\n\n"
                "kept by: web/src/console/PostParenRegex.test.tsx\n\n"
                "**ruling 712 (2026-12-01)**\n\n"
                "kept by: web/src/console/FailsRunIfSuite.test.tsx\n\n"
                "**ruling 713 (2026-12-01)**\n\n"
                "kept by: web/src/console/GenericAndTaggedSkip.test.tsx\n\n"
                "**ruling 714 (2026-12-01)**\n\n"
                "kept by: web/src/console/InterpolatedTitle.test.tsx `(R3-D1)`\n\n"
                "**ruling 715 (2026-12-01)**\n\n"
                "kept by: web/src/console/InterpolatedTitle.test.tsx `(R3-MISSING)`\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 710 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 711 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 712 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 713 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 715 (2026-12-01)", "missing_web_test_title"),
                ],
            )

    def test_r2_p1_triple_colon_malformed_symbols_and_comma_chained_bare_symbols(self):
        """Regression suite for R2 P1 malformed multi-colon symbols and bare comma-chained symbols."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 720 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one::EXTRA_GARBAGE\n\n"
                "**ruling 721 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, AlphaTest::test_one::EXTRA_GARBAGE\n\n"
                "**ruling 722 (2026-12-01)**\n\n"
                "kept by: test_alpha.py, `AlphaTest::test_one::EXTRA_GARBAGE`\n\n"
                "**ruling 723 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, test_DOES_NOT_EXIST, MissingClass\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 720 (2026-12-01)", "malformed_symbol"),
                    ("ruling 721 (2026-12-01)", "malformed_symbol"),
                    ("ruling 722 (2026-12-01)", "malformed_symbol"),
                    ("ruling 723 (2026-12-01)", "missing_python_symbol"),
                    ("ruling 723 (2026-12-01)", "missing_python_symbol"),
                ],
            )

    def test_r2_p1_p2_expected_failure_not_bool_override_shadowing_and_numbered_headers(self):
        """Regression suite for R2 P1 expectedFailure/xfail and R2 P2 override, UnaryOp Not, and numbered headers."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_xfail_only.py").write_text(
                "import unittest\n\n"
                "class XfailOnly(unittest.TestCase):\n"
                "    @unittest.expectedFailure\n"
                "    def test_known_broken(self):\n"
                "        self.fail('broken')\n\n"
                "    @unittest.skipIf(not False, 'negated constant')\n"
                "    def test_negated_skip_if(self):\n"
                "        pass\n\n"
                "    @unittest.skipUnless(not True, 'negated unless')\n"
                "    def test_negated_skip_unless(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_xfail_mixed.py").write_text(
                "import unittest\n\n"
                "class MixedXfail(unittest.TestCase):\n"
                "    def test_active(self):\n"
                "        self.assertTrue(True)\n\n"
                "    @unittest.expectedFailure\n"
                "    def test_xf(self):\n"
                "        self.fail('broken')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_ovr.py").write_text(
                "import unittest\n\n"
                "class Mixin:\n"
                "    def test_x(self):\n"
                "        self.assertTrue(True)\n\n"
                "class Sub(Mixin, unittest.TestCase):\n"
                "    @unittest.skip('muted override')\n"
                "    def test_x(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 730 (2026-12-01)**\n\n"
                "kept by: test_xfail_only.py\n\n"
                "**ruling 731 (2026-12-01)**\n\n"
                "kept by: test_xfail_mixed.py MixedXfail::test_xf\n\n"
                "**ruling 732 (2026-12-01)**\n\n"
                "kept by: test_ovr.py\n\n"
                "1. **ruling 733 (2026-12-01)**\n\n"
                "Numbered-list ruling missing its status line.\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 730 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 731 (2026-12-01)", "skipped_python_test"),
                    ("ruling 732 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 733 (2026-12-01)", "missing_status"),
                ],
            )

    def test_sk_p0_1_jsx_self_closing_and_jsx_backtick_do_not_admit_commented_vitest(self):
        """Side-Kick [P0-1]: JSX `/>` and JSX-text backticks must not desync comment skipping."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/JsxSelfCloseLine.test.tsx").write_text(
                "export const el = <Box a={1} /> // it('SPOOFED', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/JsxSelfCloseBlock.test.tsx").write_text(
                "export const el = <Box {...props} /> /*\nit('SPOOFED_BLK', () => {})\n*/\n",
                encoding="utf-8",
            )
            (root / "web/src/console/JsxTextBacktick.test.tsx").write_text(
                "export const el = <p>Use ` key</p>\n"
                "/*\nconst x = ``;\nit('SPOOFED_TPL', () => {})\n*/\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 801 (2026-12-01)**\n\n"
                "kept by: web/src/console/JsxSelfCloseLine.test.tsx\n\n"
                "**ruling 802 (2026-12-01)**\n\n"
                "kept by: web/src/console/JsxSelfCloseBlock.test.tsx\n\n"
                "**ruling 803 (2026-12-01)**\n\n"
                "kept by: web/src/console/JsxTextBacktick.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 801 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 802 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 803 (2026-12-01)", "empty_web_test_file"),
                ],
            )

    def test_sk_p0_2_vitest_options_skips_no_fn_todos_only_empty_each_and_ctx_skip(self):
        """Side-Kick [P0-2] + [P1-2]: Vitest options skips/todos/fails, no-fn stubs, .only, empty .each, ctx.skip."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/OptsSkip.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "it('OPT_SKIP', { skip: true }, () => {})\n"
                "it('OPT_TODO', { todo: true }, () => {})\n"
                "it('OPT_FAILS', { fails: true }, () => { throw new Error('x') })\n"
                "describe('s1', { skip: true }, () => { it('NESTED_SKIP', () => {}) })\n"
                "describe('s2', { fails: true }, () => { it('NESTED_FAILS', () => {}) })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/NoFnTodo.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('NO_FN_UNDEF', undefined)\n"
                "it('NO_FN_COMMA',)\n"
                "it('NO_FN_OPTS', { timeout: 5000 })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/UsesOnly.test.tsx").write_text(
                "import { it, expect } from 'vitest'\n"
                "it.only('FOCUSED_ONLY', () => { expect(true).toBe(true) })\n"
                "it('SIBLING_STARVED', () => { expect(true).toBe(true) })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/EmptyEachAndCtxSkip.test.tsx").write_text(
                "import { describe, it, test } from 'vitest'\n"
                "it.each([])('EMPTY_IT_EACH %s', () => {})\n"
                "test.each([])('EMPTY_TEST_EACH %s', () => {})\n"
                "describe.each([])('EMPTY_DESC_EACH %s', () => { it('NEVER_RUNS', () => {}) })\n"
                "it('RUNTIME_CTX_SKIP', (ctx) => { ctx.skip(); })\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 810 (2026-12-01)**\n\n"
                "kept by: web/src/console/OptsSkip.test.tsx\n\n"
                "**ruling 811 (2026-12-01)**\n\n"
                "kept by: web/src/console/NoFnTodo.test.tsx\n\n"
                "**ruling 812 (2026-12-01)**\n\n"
                "kept by: web/src/console/UsesOnly.test.tsx\n\n"
                "**ruling 813 (2026-12-01)**\n\n"
                "kept by: web/src/console/EmptyEachAndCtxSkip.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 810 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 811 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 812 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 813 (2026-12-01)", "empty_web_test_file"),
                ],
            )

    def test_sk_p0_3_and_p1_2_python_uncollected_inherited_skip_async_runtime_skip_and_rebind(self):
        """Side-Kick [P0-3] + [P1-2]: non-TestCase, inherited skip, top-level, async, empty class, runtime skip, rebind."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_sk_py_traps.py").write_text(
                "import unittest\n\n"
                "def test_top_level_uncollected():\n"
                "    assert True\n\n"
                "class RealAnchor(unittest.TestCase):\n"
                "    def test_anchor(self):\n"
                "        self.assertTrue(True)\n\n"
                "class NotATest(object):\n"
                "    def test_never_collected(self):\n"
                "        pass\n\n"
                "class EmptyCase(unittest.TestCase):\n"
                "    pass\n\n"
                "@unittest.skip('base skipped')\n"
                "class SkippedBase(unittest.TestCase):\n"
                "    def test_from_base(self):\n"
                "        pass\n\n"
                "class InheritedSkipSub(SkippedBase):\n"
                "    def test_own_method(self):\n"
                "        pass\n\n"
                "class AsyncTrap(unittest.TestCase):\n"
                "    async def test_unawaited(self):\n"
                "        self.fail('never awaited')\n\n"
                "class RuntimeAndRebind(unittest.TestCase):\n"
                "    def test_calls_skiptest(self):\n"
                "        self.skipTest('unconditional')\n\n"
                "    def test_raises_skiptest(self):\n"
                "        raise unittest.SkipTest('unconditional')\n\n"
                "    @unittest.skipIf(1 == 1, 'const compare')\n"
                "    def test_const_compare(self):\n"
                "        pass\n\n"
                "    @unittest.skipIf(True or unknown_flag, 'boolop or')\n"
                "    def test_boolop_or(self):\n"
                "        pass\n\n"
                "    def test_rebound_none(self):\n"
                "        pass\n"
                "    test_rebound_none = None\n\n"
                "    def test_deleted_in_body(self):\n"
                "        pass\n"
                "    del test_deleted_in_body\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_sk_top_level_only.py").write_text(
                "def test_only_top_level():\n    assert True\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_sk_async_only.py").write_text(
                "import unittest\n\n"
                "class AsyncOnly(unittest.TestCase):\n"
                "    async def test_unawaited(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 820 (2026-12-01)**\n\n"
                "kept by: test_sk_py_traps.py test_top_level_uncollected\n\n"
                "**ruling 821 (2026-12-01)**\n\n"
                "kept by: test_sk_py_traps.py NotATest::test_never_collected\n\n"
                "**ruling 822 (2026-12-01)**\n\n"
                "kept by: test_sk_py_traps.py EmptyCase\n\n"
                "**ruling 823 (2026-12-01)**\n\n"
                "kept by: test_sk_py_traps.py InheritedSkipSub::test_own_method\n\n"
                "**ruling 824 (2026-12-01)**\n\n"
                "kept by: test_sk_py_traps.py AsyncTrap::test_unawaited\n\n"
                "**ruling 825 (2026-12-01)**\n\n"
                "kept by: test_sk_py_traps.py RuntimeAndRebind::test_calls_skiptest; "
                "test_sk_py_traps.py RuntimeAndRebind::test_raises_skiptest; "
                "test_sk_py_traps.py RuntimeAndRebind::test_const_compare; "
                "test_sk_py_traps.py RuntimeAndRebind::test_boolop_or; "
                "test_sk_py_traps.py RuntimeAndRebind::test_rebound_none; "
                "test_sk_py_traps.py RuntimeAndRebind::test_deleted_in_body\n\n"
                "**ruling 826 (2026-12-01)**\n\n"
                "kept by: test_sk_top_level_only.py\n\n"
                "**ruling 827 (2026-12-01)**\n\n"
                "kept by: test_sk_async_only.py\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            self.assertIn("uncollected_python_test", by_ruling.get("ruling 820 (2026-12-01)", []))
            self.assertIn("uncollected_python_test", by_ruling.get("ruling 821 (2026-12-01)", []))
            self.assertIn("empty_python_test_class", by_ruling.get("ruling 822 (2026-12-01)", []))
            self.assertIn("skipped_python_test", by_ruling.get("ruling 823 (2026-12-01)", []))
            self.assertIn("unawaited_async_test", by_ruling.get("ruling 824 (2026-12-01)", []))
            self.assertGreaterEqual(len(by_ruling.get("ruling 825 (2026-12-01)", [])), 6)
            self.assertIn("empty_python_test_file", by_ruling.get("ruling 826 (2026-12-01)", []))
            self.assertIn("empty_python_test_file", by_ruling.get("ruling 827 (2026-12-01)", []))

    def test_sk_p0_4_citation_extractor_and_real_product_rulings_mutations(self):
        """Side-Kick [P0-4]: malformed separators, parens, multi-word links, 1-char web title, live mutations."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 830 (2026-12-01)**\n\n"
                "kept by: test_alpha.py:MissingClass::test_DOES_NOT_EXIST\n\n"
                "**ruling 831 (2026-12-01)**\n\n"
                "kept by: test_alpha.py.MissingClass\n\n"
                "**ruling 832 (2026-12-01)**\n\n"
                "kept by: test_alpha.py (MissingClass::test_NOPE)\n\n"
                "**ruling 833 (2026-12-01)**\n\n"
                "kept by: test_alpha.py via MissingClass::test_NOPE\n\n"
                "**ruling 834 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one / AlphaTest::test_NOPE\n\n"
                "**ruling 835 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one\n"
                "  AlphaTest::test_NOPE\n\n"
                "**ruling 836 (2026-12-01)**\n\n"
                "kept by: test_alpha.py\n"
                "- AlphaTest::test_NOPE\n\n"
                "**ruling 837 (2026-12-01)**\n\n"
                "kept by: [AlphaTest test_NOPE](packages/spine/tests/test_alpha.py)\n\n"
                "**ruling 838 (2026-12-01)**\n\n"
                "kept by: [COMPLETELY FAKE TITLE](web/src/console/Widget.test.tsx)\n\n"
                "**ruling 839 (2026-12-01)**\n\n"
                "kept by: Widget.test.tsx (NONEXISTENT-TITLE)\n\n"
                "**ruling 840 (2026-12-01)**\n\n"
                "kept by: Widget.test.tsx a\n"
            )
            report = self._validate(md, root)
            violated_rulings = {v.ruling_id for v in report.violations}
            for num in range(830, 841):
                self.assertIn(
                    f"ruling {num} (2026-12-01)",
                    violated_rulings,
                    f"ruling {num} bypassed citation validation!",
                )

        real_text = PRODUCT_RULINGS_PATH.read_text(encoding="utf-8")
        mut_py = real_text.replace(
            "test_damper.py DamperTest::test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE",
            "test_damper.py:MissingClass::test_DOES_NOT_EXIST",
            1,
        )
        self.assertNotEqual(mut_py, real_text)
        self.assertTrue(
            validate_product_rulings(mut_py, REPO_ROOT).violations,
            "mutating real PRODUCT_RULINGS.md with single-colon missing Python symbol must fail",
        )

        mut_web = real_text.replace(
            "Holds.test.tsx H-1 at ENGAGED: the attempt is the one act, and it posts the reason",
            "Holds.test.tsx (NONEXISTENT-TITLE)",
            1,
        )
        self.assertNotEqual(mut_web, real_text)
        self.assertTrue(
            validate_product_rulings(mut_web, REPO_ROOT).violations,
            "mutating real PRODUCT_RULINGS.md with parenthesized fake web title must fail",
        )

    def test_sk_p1_1_uncollected_file_paths_rejected(self):
        """Side-Kick [P1-1]: uncollected helper, nested test, tools .py, .spec.ts, and web/other rejected."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/helper_uncollected.py").write_text(
                "import unittest\nclass H(unittest.TestCase):\n    def test_x(self): pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/sub").mkdir(parents=True)
            (root / "packages/spine/tests/sub/test_nested.py").write_text(
                "import unittest\nclass N(unittest.TestCase):\n    def test_x(self): pass\n",
                encoding="utf-8",
            )
            (root / "tools").mkdir(parents=True)
            (root / "tools/never_run.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_x(self): pass\n",
                encoding="utf-8",
            )
            (root / "web/src/console/Uncollected.spec.ts").write_text(
                "import { it } from 'vitest'\nit('never run by vitest config', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/other").mkdir(parents=True)
            (root / "web/other/Outside.test.tsx").write_text(
                "import { it } from 'vitest'\nit('outside web/src', () => {})\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 850 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/helper_uncollected.py\n\n"
                "**ruling 851 (2026-12-01)**\n\n"
                "kept by: packages/spine/tests/sub/test_nested.py\n\n"
                "**ruling 852 (2026-12-01)**\n\n"
                "kept by: tools/never_run.py\n\n"
                "**ruling 853 (2026-12-01)**\n\n"
                "kept by: web/src/console/Uncollected.spec.ts\n\n"
                "**ruling 854 (2026-12-01)**\n\n"
                "kept by: web/other/Outside.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 850 (2026-12-01)", "uncollected_test_file"),
                    ("ruling 851 (2026-12-01)", "uncollected_test_file"),
                    ("ruling 852 (2026-12-01)", "uncollected_test_file"),
                    ("ruling 853 (2026-12-01)", "uncollected_test_file"),
                    ("ruling 854 (2026-12-01)", "uncollected_test_file"),
                ],
            )

    def test_sk_p1_3_and_p2_1_html_comments_orphan_status_and_strict_single_line_verbatim(self):
        """Side-Kick [P1-3] + [P2-1]: HTML comments hide status, orphan status fails, greedy verbatim fails."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "kept by: test_alpha.py AlphaTest::test_one\n\n"
                "**ruling 860 (2026-12-01)**\n\n"
                "<!--\n"
                "kept by: test_alpha.py AlphaTest::test_one\n"
                "-->\n\n"
                "**ruling 861 (2026-12-01)**\n\n"
                "<!--\n"
                "OWED: commented out\n"
                "-->\n\n"
                "**ruling 862 (2026-12-01)**\n\n"
                "<!-- BEGIN r862 --> text <!-- END r862 --> kept by: test_missing.py\n"
                "OWED: real owed\n\n"
                "**ruling 863 (2026-12-01)**\n\n"
                "<!-- BEGIN r863 --> <!-- BEGIN nested --> <!-- END r863 -->\n"
                "OWED: real owed\n"
            )
            report = self._validate(md, root)
            codes_by_ruling = [(v.ruling_id, v.code) for v in report.violations]
            self.assertIn(("<document>", "orphan_status_line"), codes_by_ruling)
            self.assertIn(("ruling 860 (2026-12-01)", "missing_status"), codes_by_ruling)
            self.assertIn(("ruling 861 (2026-12-01)", "missing_status"), codes_by_ruling)
            self.assertIn(("ruling 862 (2026-12-01)", "malformed_verbatim_marker"), codes_by_ruling)
            self.assertIn(("ruling 863 (2026-12-01)", "malformed_verbatim_marker"), codes_by_ruling)

    def test_r2_local_p0_1_vitest_3rd_arg_opts_void0_it_for_ctx_if_true_and_before_each(self):
        """Local R2 [P0-1]: 3rd-arg options, void 0, it.for 2nd-param ctx.skip, if(true) ctx.skip, beforeEach skip."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/ThirdArgOpts.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "it('THIRD_SKIP', () => {}, { skip: true })\n"
                "it('THIRD_TODO', () => {}, { todo: true })\n"
                "it('THIRD_FAILS', () => {}, { fails: true })\n"
                "describe('d_third', () => { it('NESTED_THIRD', () => {}) }, { skip: true })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/ThirdArgOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('THIRD_ONLY', () => {}, { only: true })\n"
                "it('OTHER', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/VoidZeroAndForSkip.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('VOID_STUB', void 0)\n"
                "it.for([1, 2])('FOR_2ND_PARAM %i', (_row, ctx) => { ctx.skip() })\n"
                "it('IF_TRUE_SKIP', (ctx) => { if (true) { ctx.skip() } })\n"
                "it('TRY_FINALLY_SKIP', (ctx) => { try { work() } finally { ctx.skip() } })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/BeforeEachSkip.test.tsx").write_text(
                "import { beforeEach, describe, it } from 'vitest'\n"
                "describe('suite skipped by hook', () => {\n"
                "  beforeEach((ctx) => { ctx.skip() })\n"
                "  it('HOOK_SKIPPED_1', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 901 (2026-12-01)**\n\n"
                "kept by: web/src/console/ThirdArgOpts.test.tsx\n\n"
                "**ruling 902 (2026-12-01)**\n\n"
                "kept by: web/src/console/ThirdArgOnly.test.tsx\n\n"
                "**ruling 903 (2026-12-01)**\n\n"
                "kept by: web/src/console/VoidZeroAndForSkip.test.tsx\n\n"
                "**ruling 904 (2026-12-01)**\n\n"
                "kept by: web/src/console/BeforeEachSkip.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 901 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 902 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 903 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 904 (2026-12-01)", "empty_web_test_file"),
                ],
            )

    def test_r2_local_p0_2_and_p2_python_setup_hooks_aliases_try_with_module_rebind_and_load_tests(self):
        """Local R2 [P0-2] + [P2-1] + [P2-2]: setUp/setUpClass/setUpModule, aliased skips, try/with, module del/rebind, load_tests, bool(1)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_r2_setup_skip.py").write_text(
                "import unittest\n\n"
                "class SetupSkipped(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        self.skipTest('always')\n"
                "    def test_a(self):\n"
                "        pass\n\n"
                "class SetupClassSkipped(unittest.TestCase):\n"
                "    @classmethod\n"
                "    def setUpClass(cls):\n"
                "        raise unittest.SkipTest('class skip')\n"
                "    def test_b(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r2_setup_module_skip.py").write_text(
                "import unittest\n\n"
                "def setUpModule():\n"
                "    raise unittest.SkipTest('module skip')\n\n"
                "class ModSkipped(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r2_aliased_try_with_and_bool1.py").write_text(
                "import unittest\n"
                "from unittest import skip as s, expectedFailure as ef, SkipTest as ST\n\n"
                "class AliasedAndFlow(unittest.TestCase):\n"
                "    @s('aliased skip')\n"
                "    def test_alias_skip(self):\n"
                "        pass\n\n"
                "    @ef\n"
                "    def test_alias_ef(self):\n"
                "        pass\n\n"
                "    def test_alias_st_with(self):\n"
                "        with open('x'):\n"
                "            raise ST('in with')\n\n"
                "    def test_try_finally_skip(self):\n"
                "        try:\n"
                "            pass\n"
                "        finally:\n"
                "            self.skipTest('in finally')\n\n"
                "    @unittest.skipIf(bool(1), 'bool(1)')\n"
                "    def test_bool_one(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r2_mod_mutate.py").write_text(
                "import unittest\n\n"
                "class DeletedLater(unittest.TestCase):\n"
                "    def test_gone(self):\n"
                "        pass\n"
                "del DeletedLater\n\n"
                "class ReboundMethod(unittest.TestCase):\n"
                "    def test_overwritten(self):\n"
                "        pass\n"
                "ReboundMethod.test_overwritten = None\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r2_load_tests.py").write_text(
                "import unittest\n\n"
                "def load_tests(loader, tests, pattern):\n"
                "    return unittest.TestSuite()\n\n"
                "class HiddenByLoadTests(unittest.TestCase):\n"
                "    def test_never_run(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 910 (2026-12-01)**\n\n"
                "kept by: test_r2_setup_skip.py\n\n"
                "**ruling 911 (2026-12-01)**\n\n"
                "kept by: test_r2_setup_module_skip.py\n\n"
                "**ruling 912 (2026-12-01)**\n\n"
                "kept by: test_r2_aliased_try_with_and_bool1.py\n\n"
                "**ruling 913 (2026-12-01)**\n\n"
                "kept by: test_r2_mod_mutate.py\n\n"
                "**ruling 914 (2026-12-01)**\n\n"
                "kept by: test_r2_load_tests.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 910 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 911 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 912 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 913 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 914 (2026-12-01)", "unverifiable_load_tests"),
                ],
            )

    def test_r2_local_p0_3_p1_2_p1_3_backtick_lower_leading_text_ws_zwsp_and_http_link(self):
        """Local R2 [P0-3] + [P1-2] + [P1-3]: lowercase backtick sym, leading text, space+ZWSP, http link slot."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 920 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one, `missing`\n\n"
                "**ruling 921 (2026-12-01)**\n\n"
                "kept by: MissingClass::test_gone in test_alpha.py\n\n"
                "**ruling 922 (2026-12-01)**\n\n"
                "kept by: test_alpha.py AlphaTest::test_one; [issue](https://example.edu/issues/1)\n\n"
                " \u200b**ruling 923 hidden**\n\n"
                "OWED: real owed after hidden header\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            self.assertIn("missing_python_symbol", by_ruling.get("ruling 920 (2026-12-01)", []))
            self.assertIn("malformed_citation", by_ruling.get("ruling 921 (2026-12-01)", []))
            self.assertIn("malformed_citation", by_ruling.get("ruling 922 (2026-12-01)", []))
            self.assertIn("invisible_line_prefix", [v.code for v in report.violations])

    def test_r2_local_p1_1_vitest_import_aliases_computed_only_and_iife_shadow(self):
        """Local R2 [P1-1]: namespace/named vitest aliases, computed `{ ['only']: true }`, and local IIFE shadow."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "web/src/console/AliasSkip.test.tsx").write_text(
                "import * as v from 'vitest'\n"
                "import { describe as d } from 'vitest'\n"
                "d.skip('aliased skipped suite', () => {\n"
                "  v.it('INSIDE_ALIASED_SKIP', () => {})\n"
                "  it('GLOBAL_INSIDE_ALIASED_SKIP', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/NamespaceOnly.test.tsx").write_text(
                "import * as v from 'vitest'\n"
                "v.it.only('NS_ONLY', () => {})\n"
                "v.it('NS_OTHER', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/ComputedOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('COMP_ONLY', { ['only']: true }, () => {})\n"
                "it('OTHER', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/IifeShadow.test.tsx").write_text(
                "(() => {\n"
                "  const it = (_name: string, _fn: () => void) => {}\n"
                "  it('LOCAL_IIFE_FAKE', () => {})\n"
                "})()\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 930 (2026-12-01)**\n\n"
                "kept by: web/src/console/AliasSkip.test.tsx\n\n"
                "**ruling 931 (2026-12-01)**\n\n"
                "kept by: web/src/console/ComputedOnly.test.tsx\n\n"
                "**ruling 932 (2026-12-01)**\n\n"
                "kept by: web/src/console/IifeShadow.test.tsx\n\n"
                "**ruling 933 (2026-12-01)**\n\n"
                "kept by: web/src/console/NamespaceOnly.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 930 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 931 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 932 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 933 (2026-12-01)", "web_test_uses_only"),
                ],
            )

    def test_sk_r2_p0_1_evals_test_files_rejected_as_uncollected(self):
        """Side-Kick R2 [P0-1]: `evals/test_*.py` is not collected by suite/check-fast/CI."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "evals/test_uncollected_eval.py").write_text(
                "import unittest\nclass E(unittest.TestCase):\n    def test_x(self): pass\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 940 (2026-12-01)**\n\n"
                "kept by: evals/test_uncollected_eval.py\n\n"
                "**ruling 941 (2026-12-01)**\n\n"
                "kept by: test_uncollected_eval.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 940 (2026-12-01)", "uncollected_test_file"),
                    ("ruling 941 (2026-12-01)", "missing_test_file"),
                ],
            )

    def test_sk_r2_p0_2_python_strict_positive_allowlist_closes_all_11_bypasses(self):
        """Side-Kick R2 [P0-2]: strict positive Python AST allowlist closes all 11 live unittest bypasses."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1+2+5+10+11: return skipTest, _ = skipTest, yield/yield from, for-loop skipTest, skipIf(1+1==2)
            (root / "packages/spine/tests/test_sk_r2_methods.py").write_text(
                "import unittest\n\n"
                "class MethodTraps(unittest.TestCase):\n"
                "    def test_return_skip(self):\n"
                "        return self.skipTest('ret')\n\n"
                "    def test_assign_skip(self):\n"
                "        _ = self.skipTest('asgn')\n\n"
                "    def test_gen_yield(self):\n"
                "        yield 1\n\n"
                "    def test_gen_yield_from(self):\n"
                "        yield from [1]\n\n"
                "    def test_for_loop_skip(self):\n"
                "        for _ in range(1):\n"
                "            self.skipTest('loop')\n\n"
                "    @unittest.skipIf(1 + 1 == 2, 'arith')\n"
                "    def test_arith_skipif(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            # 3+4: __unittest_skip__ / __unittest_expecting_failure__
            (root / "packages/spine/tests/test_sk_r2_dunders.py").write_text(
                "import unittest\n\n"
                "class DunderSkip(unittest.TestCase):\n"
                "    __unittest_skip__ = True\n"
                "    def test_a(self):\n"
                "        pass\n\n"
                "class DunderXfail(unittest.TestCase):\n"
                "    __unittest_expecting_failure__ = True\n"
                "    def test_b(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            # 6+7: control-flow del/rebind inside class and module bodies
            (root / "packages/spine/tests/test_sk_r2_cf_mutate.py").write_text(
                "import unittest\n\n"
                "class CfClassMutate(unittest.TestCase):\n"
                "    def test_del_cf(self):\n"
                "        pass\n"
                "    if True:\n"
                "        del test_del_cf\n\n"
                "    def test_rebind_cf(self):\n"
                "        pass\n"
                "    if True:\n"
                "        test_rebind_cf = None\n\n"
                "class CfModDeleted(unittest.TestCase):\n"
                "    def test_ok(self):\n"
                "        pass\n"
                "if True:\n"
                "    del CfModDeleted\n\n"
                "class CfModRebound(unittest.TestCase):\n"
                "    def test_ok(self):\n"
                "        pass\n"
                "if True:\n"
                "    CfModRebound = None\n",
                encoding="utf-8",
            )
            # 8: tearDown / tearDownClass skipTest
            (root / "packages/spine/tests/test_sk_r2_teardown.py").write_text(
                "import unittest\n\n"
                "class TdSkip(unittest.TestCase):\n"
                "    def tearDown(self):\n"
                "        self.skipTest('td')\n"
                "    def test_a(self):\n"
                "        pass\n\n"
                "class TdcSkip(unittest.TestCase):\n"
                "    @classmethod\n"
                "    def tearDownClass(cls):\n"
                "        raise unittest.SkipTest('tdc')\n"
                "    def test_b(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            # 9: tearDownModule SkipTest
            (root / "packages/spine/tests/test_sk_r2_tdmod.py").write_text(
                "import unittest\n\n"
                "def tearDownModule():\n"
                "    raise unittest.SkipTest('tdmod')\n\n"
                "class TdModCase(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            # Positive control: nested inner generator / contextmanager inside a real test stays allowed.
            (root / "packages/spine/tests/test_sk_r2_nested_yield_ok.py").write_text(
                "import contextlib, unittest\n\n"
                "class NestedYieldOk(unittest.TestCase):\n"
                "    def test_with_inner_cm(self):\n"
                "        @contextlib.contextmanager\n"
                "        def cm():\n"
                "            yield 1\n"
                "        with cm() as v:\n"
                "            self.assertEqual(v, 1)\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 950 (2026-12-01)**\n\n"
                "kept by: test_sk_r2_methods.py\n\n"
                "**ruling 951 (2026-12-01)**\n\n"
                "kept by: test_sk_r2_dunders.py\n\n"
                "**ruling 952 (2026-12-01)**\n\n"
                "kept by: test_sk_r2_cf_mutate.py\n\n"
                "**ruling 953 (2026-12-01)**\n\n"
                "kept by: test_sk_r2_teardown.py\n\n"
                "**ruling 954 (2026-12-01)**\n\n"
                "kept by: test_sk_r2_tdmod.py\n\n"
                "**ruling 955 (2026-12-01)**\n\n"
                "kept by: test_sk_r2_nested_yield_ok.py NestedYieldOk::test_with_inner_cm\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 950 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 951 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 952 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 953 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 954 (2026-12-01)", "empty_python_test_file"),
                ],
            )

    def test_sk_r2_p0_3_vitest_strict_positive_allowlist_closes_all_5_bypasses(self):
        """Side-Kick R2 [P0-3]: strict positive Vitest AST allowlist closes all 5 TSX bypasses."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1a: describe['skip'] bracket access
            (root / "web/src/console/BracketSkip.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "describe['skip']('bracket skipped', () => {\n"
                "  it('INSIDE_BRACKET_SKIP', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            # 1b: it['only'] bracket access
            (root / "web/src/console/BracketOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it['only']('BRACKET_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # 2: non-literal options variable
            (root / "web/src/console/VarOpts.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const opts = { skip: true }\n"
                "it('VAR_OPT_2ND', opts, () => {})\n"
                "it('VAR_OPT_3RD', () => {}, opts)\n",
                encoding="utf-8",
            )
            # 3: dead branch / uncalled function nesting
            (root / "web/src/console/DeadNesting.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "if (false) { it('DEAD_IF', () => {}) }\n"
                "function uncalledHelper() { it('DEAD_FN', () => {}) }\n"
                "export const ref = uncalledHelper\n",
                encoding="utf-8",
            )
            # 4: await ctx.skip(), ctx['skip'](), body destructuring const { skip } = ctx
            (root / "web/src/console/CtxSkipForms.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('AWAIT_SKIP', async (ctx) => { await ctx.skip() })\n"
                "it('BRACKET_CTX_SKIP', (ctx) => { ctx['skip']() })\n"
                "it('DESTRUCT_BODY_SKIP', (ctx) => { const { skip } = ctx; skip() })\n",
                encoding="utf-8",
            )
            # 5: non-literal .each(rows)
            (root / "web/src/console/NonLitEach.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const rows: number[] = []\n"
                "it.each(rows)('EMPTY_VAR_EACH %i', () => {})\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 960 (2026-12-01)**\n\n"
                "kept by: web/src/console/BracketSkip.test.tsx\n\n"
                "**ruling 961 (2026-12-01)**\n\n"
                "kept by: web/src/console/BracketOnly.test.tsx\n\n"
                "**ruling 962 (2026-12-01)**\n\n"
                "kept by: web/src/console/VarOpts.test.tsx\n\n"
                "**ruling 963 (2026-12-01)**\n\n"
                "kept by: web/src/console/DeadNesting.test.tsx\n\n"
                "**ruling 964 (2026-12-01)**\n\n"
                "kept by: web/src/console/CtxSkipForms.test.tsx\n\n"
                "**ruling 965 (2026-12-01)**\n\n"
                "kept by: web/src/console/NonLitEach.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 960 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 961 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 962 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 963 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 964 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 965 (2026-12-01)", "empty_web_test_file"),
                ],
            )

    def test_sk_r2_p0_4_unicode_default_ignorable_prefixes_and_underscore_bold_headers(self):
        """Side-Kick R2 [P0-4]: U+00AD/U+034F/U+200E/U+200F invisible prefixes and `__ruling__` headers."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "\u00ad**ruling 970 soft hyphen**\n\n"
                "OWED: real owed\n\n"
                "\u034f**ruling 971 cgj**\n\n"
                "OWED: real owed\n\n"
                " \u200e**ruling 972 lrm**\n\n"
                "OWED: real owed\n\n"
                "__ruling 973 (2026-12-01)__\n\n"
                "Double-underscore bold ruling with no status line.\n"
            )
            report = self._validate(md, root)
            codes = [v.code for v in report.violations]
            self.assertGreaterEqual(codes.count("invisible_line_prefix"), 3)
            self.assertIn(("ruling 973 (2026-12-01)", "missing_status"), [(v.ruling_id, v.code) for v in report.violations])

    def test_pre_r3_p0_1_vitest_positive_allowlist_11_repros(self):
        """Pre-R3 [P0-1]: all 11 Vitest/TS positive-allowlist repros fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # V7: non-callable binary/nullish callback
            (root / "web/src/console/V7NullishCb.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('W-1', null ?? undefined)\n",
                encoding="utf-8",
            )
            # V1: empty for..of variable
            (root / "web/src/console/V1EmptyForOf.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const empty: string[] = []\n"
                "for (const x of empty) {\n"
                "  it(`EMPTY_FOR_OF ${x}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )
            # V2: spread empty in it.each([...empty])
            (root / "web/src/console/V2SpreadEach.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const empty: string[] = []\n"
                "it.each([...empty])('SPREAD_EMPTY %s', () => {})\n",
                encoding="utf-8",
            )
            # V3: early return and early throw inside describe
            (root / "web/src/console/V3EarlyExit.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "describe('early ret', () => {\n"
                "  return\n"
                "  it('UNREACHABLE_RET', () => {})\n"
                "})\n"
                "describe('early throw', () => {\n"
                "  throw new Error('stop')\n"
                "  it('UNREACHABLE_THROW', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            # V10: beforeEach((ctx) => ctx.skip()) inside nested block
            (root / "web/src/console/V10NestedHook.test.tsx").write_text(
                "import { beforeEach, describe, it } from 'vitest'\n"
                "describe('nested hook', () => {\n"
                "  {\n"
                "    beforeEach((ctx) => ctx.skip())\n"
                "  }\n"
                "  it('SKIPPED_BY_NESTED_HOOK', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            # V4: ctx aliasing
            (root / "web/src/console/V4CtxAlias.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('ALIAS_CTX', (ctx) => {\n"
                "  const c = ctx\n"
                "  c.skip()\n"
                "})\n",
                encoding="utf-8",
            )
            # V5a + V5b: computed destructuring in param and body
            (root / "web/src/console/V5ComputedDestruct.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('COMP_PARAM', ({ ['skip']: s }: any) => { s() })\n"
                "it('COMP_BODY', (ctx: any) => { const { ['skip']: s } = ctx; s() })\n",
                encoding="utf-8",
            )
            # V6a: const o = it.only; o(...)
            (root / "web/src/console/V6aAliasOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const o = it.only\n"
                "o('ALIAS_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # V6b: it['on' + 'ly'](...)
            (root / "web/src/console/V6bConcatOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it['on' + 'ly']('CONCAT_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # V6c: it('x', { ['on' + 'ly']: true }, () => {})
            (root / "web/src/console/V6cComputedOptOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('COMP_OPT_ONLY', { ['on' + 'ly']: true } as any, () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # V6d: (globalThis as any).it.only(...)
            (root / "web/src/console/V6dGlobalOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "(globalThis as any).it.only('GLOBAL_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # Positive control: provably non-empty const array + Object.entries(const obj)
            (root / "web/src/console/ValidForOfOk.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const CASES = ['a', 'b'] as const\n"
                "for (const c of CASES) {\n"
                "  it(`VALID_ARR ${c}`, () => {})\n"
                "}\n"
                "const MAP = { k: 1 } as const\n"
                "for (const [k] of Object.entries(MAP)) {\n"
                "  it(`VALID_OBJ ${k}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 980 (2026-12-01)**\n\nkept by: web/src/console/V7NullishCb.test.tsx\n\n"
                "**ruling 981 (2026-12-01)**\n\nkept by: web/src/console/V1EmptyForOf.test.tsx\n\n"
                "**ruling 982 (2026-12-01)**\n\nkept by: web/src/console/V2SpreadEach.test.tsx\n\n"
                "**ruling 983 (2026-12-01)**\n\nkept by: web/src/console/V3EarlyExit.test.tsx\n\n"
                "**ruling 984 (2026-12-01)**\n\nkept by: web/src/console/V10NestedHook.test.tsx\n\n"
                "**ruling 985 (2026-12-01)**\n\nkept by: web/src/console/V4CtxAlias.test.tsx\n\n"
                "**ruling 986 (2026-12-01)**\n\nkept by: web/src/console/V5ComputedDestruct.test.tsx\n\n"
                "**ruling 987 (2026-12-01)**\n\nkept by: web/src/console/V6aAliasOnly.test.tsx\n\n"
                "**ruling 988 (2026-12-01)**\n\nkept by: web/src/console/V6bConcatOnly.test.tsx\n\n"
                "**ruling 989 (2026-12-01)**\n\nkept by: web/src/console/V6cComputedOptOnly.test.tsx\n\n"
                "**ruling 990 (2026-12-01)**\n\nkept by: web/src/console/V6dGlobalOnly.test.tsx\n\n"
                "**ruling 991 (2026-12-01)**\n\nkept by: web/src/console/ValidForOfOk.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 980 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 981 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 982 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 983 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 984 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 985 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 986 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 987 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 988 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 989 (2026-12-01)", "web_test_uses_only"),
                    ("ruling 990 (2026-12-01)", "web_test_uses_only"),
                ],
            )

    def test_pre_r3_p0_2_python_positive_allowlist_8_repros(self):
        """Pre-R3 [P0-2]: all 8 Python AST positive-allowlist repros fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # P1: local alias decorator on class & method
            (root / "packages/spine/tests/test_p1_alias_dec.py").write_text(
                "import unittest\n"
                "s = unittest.skip\n"
                "@s('muted class')\n"
                "class AliasClass(unittest.TestCase):\n"
                "    def test_a(self): pass\n\n"
                "class AliasMethod(unittest.TestCase):\n"
                "    @s('muted method')\n"
                "    def test_b(self): pass\n",
                encoding="utf-8",
            )
            # P7: @getattr(unittest, 'skip')('muted') on class & method
            (root / "packages/spine/tests/test_p7_getattr_dec.py").write_text(
                "import unittest\n"
                "@getattr(unittest, 'skip')('muted class')\n"
                "class GetattrClass(unittest.TestCase):\n"
                "    def test_a(self): pass\n\n"
                "class GetattrMethod(unittest.TestCase):\n"
                "    @getattr(unittest, 'skip')('muted method')\n"
                "    def test_b(self): pass\n",
                encoding="utf-8",
            )
            # P2: getattr(self, 'skipTest')('x') inside test body
            (root / "packages/spine/tests/test_p2_getattr_skip.py").write_text(
                "import unittest\n"
                "class GetattrSkip(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        getattr(self, 'skipTest')('x')\n"
                "    def test_b(self):\n"
                "        m = 'skip' + 'Test'\n"
                "        getattr(self, m)('y')\n",
                encoding="utf-8",
            )
            # P3a + P3b: setattr / delattr mutations on TestCase class
            (root / "packages/spine/tests/test_p3_setattr_delattr.py").write_text(
                "import unittest\n"
                "class SetattrSkip(unittest.TestCase):\n"
                "    def test_a(self): pass\n"
                "setattr(SetattrSkip, '__unittest_skip__', True)\n\n"
                "class DelattrSkip(unittest.TestCase):\n"
                "    def test_x(self): pass\n"
                "delattr(DelattrSkip, 'test_x')\n",
                encoding="utf-8",
            )
            # P4: overriding run / __call__ on TestCase
            (root / "packages/spine/tests/test_p4_run_call.py").write_text(
                "import unittest\n"
                "class OverrideRun(unittest.TestCase):\n"
                "    def run(self, *a, **k): pass\n"
                "    def test_a(self): pass\n\n"
                "class OverrideCall(unittest.TestCase):\n"
                "    def __call__(self, *a, **k): pass\n"
                "    def test_b(self): pass\n",
                encoding="utf-8",
            )
            # P5: inherited setUp skip via super().setUp()
            (root / "packages/spine/tests/test_p5_super_setup.py").write_text(
                "import unittest\n"
                "class BaseSkip(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        self.skipTest('base')\n\n"
                "class SubSkip(BaseSkip):\n"
                "    def setUp(self):\n"
                "        super().setUp()\n"
                "    def test_a(self): pass\n",
                encoding="utf-8",
            )
            # P8: same-class helper calling self.skipTest
            (root / "packages/spine/tests/test_p8_helper_skip.py").write_text(
                "import unittest\n"
                "class HelperSkip(unittest.TestCase):\n"
                "    def _do_skip(self):\n"
                "        self.skipTest('helper')\n"
                "    def _via_helper(self):\n"
                "        self._do_skip()\n"
                "    def test_a(self):\n"
                "        self._via_helper()\n",
                encoding="utf-8",
            )
            # Positive control: pinned allowlisted safe test method decorator in test_living_audience.py
            (root / "packages/spine/tests/test_living_audience.py").write_text(
                "import unittest\n"
                "def _judged_inside_the_hang_guard(fn): return fn\n"
                "class SafeDec(unittest.TestCase):\n"
                "    @_judged_inside_the_hang_guard\n"
                "    def test_ok(self): pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1001 (2026-12-01)**\n\nkept by: test_p1_alias_dec.py\n\n"
                "**ruling 1002 (2026-12-01)**\n\nkept by: test_p7_getattr_dec.py\n\n"
                "**ruling 1003 (2026-12-01)**\n\nkept by: test_p2_getattr_skip.py\n\n"
                "**ruling 1004 (2026-12-01)**\n\nkept by: test_p3_setattr_delattr.py\n\n"
                "**ruling 1005 (2026-12-01)**\n\nkept by: test_p4_run_call.py\n\n"
                "**ruling 1006 (2026-12-01)**\n\nkept by: test_p5_super_setup.py\n\n"
                "**ruling 1007 (2026-12-01)**\n\nkept by: test_p8_helper_skip.py\n\n"
                "**ruling 1008 (2026-12-01)**\n\nkept by: test_living_audience.py SafeDec::test_ok\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1001 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 1002 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 1003 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 1004 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 1005 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 1006 (2026-12-01)", "empty_python_test_file"),
                    ("ruling 1007 (2026-12-01)", "empty_python_test_file"),
                ],
            )

    def test_pre_r3_p0_3_markdown_invisible_spaces_tabs_and_blockquotes_5_repros(self):
        """Pre-R3 [P0-3]: non-ASCII Zs spaces, tabs, post-list-marker ZWSP, and blockquotes fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "\u00a0**ruling 1010 nbsp**\n\n"
                "OWED: real owed\n\n"
                "\u2003**ruling 1011 emspace**\n\n"
                "OWED: real owed\n\n"
                "\t**ruling 1012 tab bold**\n\n"
                "OWED: real owed\n\n"
                "- \u200b**ruling 1013 list zwsp**\n\n"
                "OWED: real owed\n\n"
                "1. \u200b**ruling 1014 ordered zwsp**\n\n"
                "OWED: real owed\n\n"
                "> **ruling 1015 blockquoted bold**\n\n"
                "Blockquoted bold ruling with no status line.\n\n"
                "> ## ruling 1016 blockquoted sub\n\n"
                "Blockquoted subheading with no status line.\n"
            )
            report = self._validate(md, root)
            codes = [v.code for v in report.violations]
            self.assertGreaterEqual(codes.count("invisible_line_prefix"), 5)
            pairs = [(v.ruling_id, v.code) for v in report.violations]
            self.assertIn(("ruling 1015 blockquoted bold", "missing_status"), pairs)
            self.assertIn(("ruling 1016 blockquoted sub", "missing_status"), pairs)

    def test_pre_r3_final_polish_arguments_module_skip_helper_and_const_mutation(self):
        """Pre-R3 final polish: F3 (`arguments[0].skip()`), F11 (module skip helper), F1 (`a.length = 0`)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # F3: FunctionExpression with 0 params accessing arguments[0].skip()
            (root / "web/src/console/F3ArgumentsSkip.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('ARGS_SKIP', function() { (arguments[0] as any).skip() })\n"
                "it('ARGS_DESTRUCT', function() { const [c] = arguments as any; c.skip() })\n",
                encoding="utf-8",
            )
            # F1: mutated const array before for..of
            (root / "web/src/console/F1MutatedConst.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "a.length = 0\n"
                "for (const x of a) {\n"
                "  it(`MUTATED_LEN ${x}`, () => {})\n"
                "}\n"
                "const b = [1]\n"
                "b.pop()\n"
                "for (const y of b) {\n"
                "  it(`MUTATED_POP ${y}`, () => {})\n"
                "}\n"
                "const obj: Record<string, number> = { k: 1 }\n"
                "delete obj.k\n"
                "for (const [k] of Object.entries(obj)) {\n"
                "  it(`MUTATED_DEL ${k}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )
            # F11: module-level skip helper called transitively from test method and lifecycle hook
            (root / "packages/spine/tests/test_f11_mod_helper.py").write_text(
                "import unittest\n\n"
                "def _skip_now():\n"
                "    raise unittest.SkipTest('mod helper')\n\n"
                "def _skip_indirect():\n"
                "    _skip_now()\n\n"
                "class ModHelperTest(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        _skip_indirect()\n\n"
                "class ModHelperSetup(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        _skip_now()\n"
                "    def test_b(self):\n"
                "        pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1020 (2026-12-01)**\n\nkept by: web/src/console/F3ArgumentsSkip.test.tsx\n\n"
                "**ruling 1021 (2026-12-01)**\n\nkept by: web/src/console/F1MutatedConst.test.tsx\n\n"
                "**ruling 1022 (2026-12-01)**\n\nkept by: test_f11_mod_helper.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1020 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 1021 (2026-12-01)", "empty_web_test_file"),
                    ("ruling 1022 (2026-12-01)", "empty_python_test_file"),
                ],
            )

    def test_v2_p1_1_method_attr_dunder_and_setattr_6_bypasses(self):
        """V2 [P1-1]: all 6 method-attr __unittest_* / setattr bypasses (incl. PY_B4) + object.__setattr__ fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1: class-body test_one.__unittest_expecting_failure__ = True (PY_B4)
            (root / "packages/spine/tests/test_v2_p1_1a.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "    test_one.__unittest_expecting_failure__ = True\n",
                encoding="utf-8",
            )
            # 2: class-body test_one.__unittest_skip__ = True
            (root / "packages/spine/tests/test_v2_p1_1b.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "    test_one.__unittest_skip__ = True\n",
                encoding="utf-8",
            )
            # 3: module-level T.test_one.__unittest_skip__ = True
            (root / "packages/spine/tests/test_v2_p1_1c.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "T.test_one.__unittest_skip__ = True\n",
                encoding="utf-8",
            )
            # 4: module-level T.test_one.__unittest_expecting_failure__ = True
            (root / "packages/spine/tests/test_v2_p1_1d.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "T.test_one.__unittest_expecting_failure__ = True\n",
                encoding="utf-8",
            )
            # 5: class-body setattr(test_one, '__unittest_skip__', True)
            (root / "packages/spine/tests/test_v2_p1_1e.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "    setattr(test_one, '__unittest_skip__', True)\n",
                encoding="utf-8",
            )
            # 6: module-level setattr(T.test_one, '__unittest_skip__', True)
            (root / "packages/spine/tests/test_v2_p1_1f.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "setattr(T.test_one, '__unittest_skip__', True)\n",
                encoding="utf-8",
            )
            # 7: object.__setattr__ / type.__setattr__
            (root / "packages/spine/tests/test_v2_p1_1g.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('muted')\n"
                "type.__setattr__(T, '__unittest_skip__', True)\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1030 (2026-12-06)**\n\nkept by: test_v2_p1_1a.py\n\n"
                "**ruling 1031 (2026-12-06)**\n\nkept by: test_v2_p1_1b.py\n\n"
                "**ruling 1032 (2026-12-06)**\n\nkept by: test_v2_p1_1c.py\n\n"
                "**ruling 1033 (2026-12-06)**\n\nkept by: test_v2_p1_1d.py\n\n"
                "**ruling 1034 (2026-12-06)**\n\nkept by: test_v2_p1_1e.py\n\n"
                "**ruling 1035 (2026-12-06)**\n\nkept by: test_v2_p1_1f.py\n\n"
                "**ruling 1036 (2026-12-06)**\n\nkept by: test_v2_p1_1g.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1030 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1031 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1032 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1033 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1034 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1035 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1036 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_p1_2_nested_def_lambda_class_dispatch_and_getattr_4_bypasses(self):
        """V2 [P1-2]: nested def, inline lambda, explicit T._mute(self), getattr(unittest.TestCase, ...), exec fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1: nested def skip
            (root / "packages/spine/tests/test_v2_p1_2a.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        def _go():\n"
                "            self.skipTest('nested def skip')\n"
                "        _go()\n"
                "        self.fail('muted')\n",
                encoding="utf-8",
            )
            # 2: inline lambda skip
            (root / "packages/spine/tests/test_v2_p1_2b.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        (lambda: self.skipTest('lambda skip'))()\n"
                "        self.fail('muted')\n",
                encoding="utf-8",
            )
            # 3: explicit class dispatch T._mute(self)
            (root / "packages/spine/tests/test_v2_p1_2c.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def _mute(self):\n"
                "        self.skipTest('explicit class dispatch')\n"
                "    def test_one(self):\n"
                "        T._mute(self)\n"
                "        self.fail('muted')\n",
                encoding="utf-8",
            )
            # 4: getattr(unittest.TestCase, 'skip' + 'Test')(self, 'muted')
            (root / "packages/spine/tests/test_v2_p1_2d.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        getattr(unittest.TestCase, 'skip' + 'Test')(self, 'muted')\n"
                "        self.fail('muted')\n",
                encoding="utf-8",
            )
            # 5: aliased receiver getattr + exec
            (root / "packages/spine/tests/test_v2_p1_2e.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        x = self\n"
                "        getattr(x, 'skip' + 'Test')('aliased')\n"
                "    def test_two(self):\n"
                "        exec('pass')\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1040 (2026-12-06)**\n\nkept by: test_v2_p1_2a.py\n\n"
                "**ruling 1041 (2026-12-06)**\n\nkept by: test_v2_p1_2b.py\n\n"
                "**ruling 1042 (2026-12-06)**\n\nkept by: test_v2_p1_2c.py\n\n"
                "**ruling 1043 (2026-12-06)**\n\nkept by: test_v2_p1_2d.py\n\n"
                "**ruling 1044 (2026-12-06)**\n\nkept by: test_v2_p1_2e.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1040 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1041 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1042 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1043 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1044 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_p1_3_testcase_internals_metaclass_globals_and_sys_modules_bypasses(self):
        """V2 [P1-3]: _callTestMethod/_callSetUp/doCleanups/debug, globals().pop, metaclass, __init_subclass__, sys.modules."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1: _callTestMethod no-op override
            (root / "packages/spine/tests/test_v2_p1_3a.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def _callTestMethod(self, method): return None\n"
                "    def test_one(self): self.fail('NEVER EXECUTED')\n",
                encoding="utf-8",
            )
            # 2: module-level globals().pop('T')
            (root / "packages/spine/tests/test_v2_p1_3b.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('erased')\n"
                "globals().pop('T')\n",
                encoding="utf-8",
            )
            # 3: metaclass + __init_subclass__ bypasses
            (root / "packages/spine/tests/test_v2_p1_3c.py").write_text(
                "import unittest\n"
                "class Meta(type):\n"
                "    def __new__(m, name, bases, ns): return super().__new__(m, name, bases, {})\n"
                "class T(unittest.TestCase, metaclass=Meta):\n"
                "    def test_one(self): self.fail('meta')\n\n"
                "class Base(unittest.TestCase):\n"
                "    def __init_subclass__(cls): pass\n"
                "class Sub(Base):\n"
                "    def test_two(self): self.fail('sub')\n",
                encoding="utf-8",
            )
            # 4: sys.modules mutation & _callSetUp / doCleanups / debug overrides
            (root / "packages/spine/tests/test_v2_p1_3d.py").write_text(
                "import sys, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): pass\n"
                "del sys.modules[__name__].T\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_v2_p1_3e.py").write_text(
                "import unittest\n"
                "class T1(unittest.TestCase):\n"
                "    def _callSetUp(self): pass\n"
                "    def test_a(self): pass\n"
                "class T2(unittest.TestCase):\n"
                "    def doCleanups(self): return True\n"
                "    def test_b(self): pass\n"
                "class T3(unittest.TestCase):\n"
                "    def debug(self): pass\n"
                "    def test_c(self): pass\n",
                encoding="utf-8",
            )

            # 5: import-time sabotage via helper class body, default arg, class base, __dict__ split-key, and unittest.TestCase monkeypatch
            (root / "packages/spine/tests/test_v2_p1_3f.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('sabotaged')\n"
                "class Sabotage:\n"
                "    T.test_one.__unittest_skip__ = True\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_v2_p1_3g.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def _defarg(self, _=globals().pop('T', None)): pass\n"
                "    def test_one(self): self.fail('defarg')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_v2_p1_3h.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('dict')\n"
                "    test_one.__dict__['__uni' + 'ttest_skip__'] = True\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_v2_p1_3i.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('monkeypatch')\n"
                "unittest.TestCase._callTestMethod = lambda self, m: None\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1050 (2026-12-06)**\n\nkept by: test_v2_p1_3a.py\n\n"
                "**ruling 1051 (2026-12-06)**\n\nkept by: test_v2_p1_3b.py\n\n"
                "**ruling 1052 (2026-12-06)**\n\nkept by: test_v2_p1_3c.py\n\n"
                "**ruling 1053 (2026-12-06)**\n\nkept by: test_v2_p1_3d.py\n\n"
                "**ruling 1054 (2026-12-06)**\n\nkept by: test_v2_p1_3e.py\n\n"
                "**ruling 1055 (2026-12-06)**\n\nkept by: test_v2_p1_3f.py\n\n"
                "**ruling 1056 (2026-12-06)**\n\nkept by: test_v2_p1_3g.py\n\n"
                "**ruling 1057 (2026-12-06)**\n\nkept by: test_v2_p1_3h.py\n\n"
                "**ruling 1058 (2026-12-06)**\n\nkept by: test_v2_p1_3i.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1050 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1051 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1052 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1053 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1054 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1055 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1056 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1057 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1058 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_p1_4_commonmark_line_splitting_rejects_unicode_line_breaks(self):
        """V2 [P1-4]: U+2028 (Zl), U+2029 (Zp), U+0085 (NEL), U+000B/000C/001C cannot split ruling headers."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 1060\u2028(2026-12-06)**\n\n"
                "Body with no status line.\n\n"
                "**ruling 1061\u2029(2026-12-06)**\n\n"
                "Body with no status line.\n\n"
                "**ruling 1062\u0085(2026-12-06)**\n\n"
                "Body with no status line.\n\n"
                "**ruling 1063\x0b(2026-12-06)**\n\n"
                "Body with no status line.\n\n"
                "**ruling 1064\x0c(2026-12-06)**\n\n"
                "Body with no status line.\n\n"
                "**ruling 1065\x1c(2026-12-06)**\n\n"
                "Body with no status line.\n"
            )
            report = self._validate(md, root)
            inv_lines = [v for v in report.violations if v.code == "invisible_line_prefix"]
            self.assertEqual(len(inv_lines), 6)

    def test_v2_p0_1_closed_positive_module_stmts_and_aliases(self):
        """V2 [P0-1]: closed positive top-level module allowlist + builtins/sys.modules/patch aliases (X1a..X11)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # X1a: non-allowlisted top-level Expr helper call `_wipe(T)`
            (root / "packages/spine/tests/test_x1a_wipe.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('wiped')\n"
                "def _wipe(c): pass\n"
                "_wipe(T)\n",
                encoding="utf-8",
            )
            # X1b: aliased `from unittest.mock import patch as p` + top-level `.start()`
            (root / "packages/spine/tests/test_x1b_patch_alias.py").write_text(
                "import unittest\n"
                "from unittest.mock import patch as p\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('patched')\n"
                "p.object(T, 'test_a', lambda self: None).start()\n",
                encoding="utf-8",
            )
            # X11: top-level `del`
            (root / "packages/spine/tests/test_x11_del.py").write_text(
                "import unittest\n"
                "class Keep(unittest.TestCase):\n"
                "    def test_ok(self): pass\n"
                "class Other(unittest.TestCase):\n"
                "    def test_x(self): pass\n"
                "del Other\n",
                encoding="utf-8",
            )
            # X4a + X4b + X10: aliased `import builtins as b` calling exec / globals / compile
            (root / "packages/spine/tests/test_x4a_builtins_exec.py").write_text(
                "import builtins as b, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        b.exec('pass')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_x4b_builtins_globals.py").write_text(
                "import builtins as b, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        b.globals()\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_x10_builtins_compile.py").write_text(
                "import builtins as b, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        b.compile('pass', '<x>', 'exec')\n",
                encoding="utf-8",
            )
            # X6a: `from sys import modules as m`
            (root / "packages/spine/tests/test_x6a_sys_modules_alias.py").write_text(
                "import unittest\n"
                "from sys import modules as m\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        _ = m[__name__]\n",
                encoding="utf-8",
            )
            # X6b: aliased `from unittest.mock import patch as p` inside test method targeting T
            (root / "packages/spine/tests/test_x6b_patch_alias_in_method.py").write_text(
                "import unittest\n"
                "from unittest.mock import patch as p\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        with p.object(T, 'test_a'):\n"
                "            pass\n",
                encoding="utf-8",
            )
            # X7: non-allowlisted top-level `if` (not `__main__`, not `raise`)
            (root / "packages/spine/tests/test_x7_toplevel_if.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): pass\n"
                "if True:\n"
                "    x = 1\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1070 (2026-12-06)**\n\nkept by: test_x1a_wipe.py\n\n"
                "**ruling 1071 (2026-12-06)**\n\nkept by: test_x1b_patch_alias.py\n\n"
                "**ruling 1072 (2026-12-06)**\n\nkept by: test_x11_del.py\n\n"
                "**ruling 1073 (2026-12-06)**\n\nkept by: test_x4a_builtins_exec.py\n\n"
                "**ruling 1074 (2026-12-06)**\n\nkept by: test_x4b_builtins_globals.py\n\n"
                "**ruling 1075 (2026-12-06)**\n\nkept by: test_x10_builtins_compile.py\n\n"
                "**ruling 1076 (2026-12-06)**\n\nkept by: test_x6a_sys_modules_alias.py\n\n"
                "**ruling 1077 (2026-12-06)**\n\nkept by: test_x6b_patch_alias_in_method.py\n\n"
                "**ruling 1078 (2026-12-06)**\n\nkept by: test_x7_toplevel_if.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1070 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1071 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1072 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1073 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1074 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1075 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1076 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1077 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1078 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_p0_2_pinned_decorator_dir_testcase_outcome_operator_and_suppress(self):
        """V2 [P0-2] + P2: pinned decorator file, dir(TestCase) overrides, _outcome, operator, contextlib.suppress."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # X2: spoofed `_judged_inside_the_hang_guard` in another filename fails closed
            (root / "packages/spine/tests/test_x2_spoof_dec.py").write_text(
                "import unittest\n"
                "def _judged_inside_the_hang_guard(fn): return lambda self: None\n"
                "class T(unittest.TestCase):\n"
                "    @_judged_inside_the_hang_guard\n"
                "    def test_a(self): self.fail('spoofed')\n",
                encoding="utf-8",
            )
            # X3b + X3c: overriding TestCase.fail / assertTrue / assertEqual
            (root / "packages/spine/tests/test_x3b_fail_override.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def fail(self, msg=None): pass\n"
                "    def test_a(self): self.fail('muted')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_x3c_assert_override.py").write_text(
                "import unittest\n"
                "class T1(unittest.TestCase):\n"
                "    def assertTrue(self, *a, **k): pass\n"
                "    def test_a(self): self.assertTrue(False)\n"
                "class T2(unittest.TestCase):\n"
                "    def assertEqual(self, *a, **k): pass\n"
                "    def test_b(self): self.assertEqual(1, 2)\n",
                encoding="utf-8",
            )
            # X12: _outcome manipulation
            (root / "packages/spine/tests/test_x12_outcome.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        self._outcome.errors.clear()\n",
                encoding="utf-8",
            )
            # X5a + X5b: operator.methodcaller & operator.attrgetter (and aliased imports)
            (root / "packages/spine/tests/test_x5a_methodcaller.py").write_text(
                "import operator, unittest\n"
                "from operator import methodcaller as mc\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        operator.methodcaller('skip' + 'Test', 'x')(self)\n"
                "    def test_b(self):\n"
                "        mc('skip' + 'Test', 'y')(self)\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_x5b_attrgetter.py").write_text(
                "import operator, unittest\n"
                "from operator import attrgetter as ag\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        operator.attrgetter('skip' + 'Test')(self)('x')\n"
                "    def test_b(self):\n"
                "        ag('skip' + 'Test')(self)('y')\n",
                encoding="utf-8",
            )
            # P2 bonus: contextlib.suppress(AssertionError / Exception / BaseException)
            (root / "packages/spine/tests/test_p2_suppress.py").write_text(
                "import contextlib, unittest\n"
                "from contextlib import suppress as sup\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        with contextlib.suppress(AssertionError):\n"
                "            self.fail('swallowed')\n"
                "    def test_b(self):\n"
                "        with sup(Exception):\n"
                "            self.fail('swallowed')\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1080 (2026-12-06)**\n\nkept by: test_x2_spoof_dec.py\n\n"
                "**ruling 1081 (2026-12-06)**\n\nkept by: test_x3b_fail_override.py\n\n"
                "**ruling 1082 (2026-12-06)**\n\nkept by: test_x3c_assert_override.py\n\n"
                "**ruling 1083 (2026-12-06)**\n\nkept by: test_x12_outcome.py\n\n"
                "**ruling 1084 (2026-12-06)**\n\nkept by: test_x5a_methodcaller.py\n\n"
                "**ruling 1085 (2026-12-06)**\n\nkept by: test_x5b_attrgetter.py\n\n"
                "**ruling 1086 (2026-12-06)**\n\nkept by: test_p2_suppress.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1080 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1081 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1082 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1083 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1084 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1085 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1086 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_p0_3_vitest_container_ctx_root_escapes_and_setext(self):
        """V2 [P0-3] + P2: const alias/call escapes (W1/W2), ctx container escapes (W3a/W3b), root escapes (W4/W5), Setext."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # W1: const array aliased (`const b = a; b.length = 0`)
            (root / "web/src/console/W1ConstAlias.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "const b = a\n"
                "b.length = 0\n"
                "for (const x of a) {\n"
                "  it(`W1 ${x}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )
            # W2: const array passed to helper call (`clearArr(a)`)
            (root / "web/src/console/W2ConstCallArg.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "function clearArr(xs: number[]) { xs.length = 0 }\n"
                "clearArr(a)\n"
                "for (const x of a) {\n"
                "  it(`W2 ${x}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )
            # W3a: strict ctx stored in ArrayLiteralExpression
            (root / "web/src/console/W3aCtxArray.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('W3a', (ctx) => { const arr = [ctx]; arr[0].skip() })\n",
                encoding="utf-8",
            )
            # W3b: strict ctx stored in ObjectLiteralExpression (property & shorthand)
            (root / "web/src/console/W3bCtxObject.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('W3b1', (ctx) => { const box = { c: ctx }; box.c.skip() })\n"
                "it('W3b2', (ctx) => { const box = { ctx }; box.ctx.skip() })\n",
                encoding="utf-8",
            )
            # W4: bare Vitest root passed to Reflect.get / call
            (root / "web/src/console/W4RootCallArg.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "(Reflect.get(it, 'on' + 'ly') as any)('W4', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # W5: bare Vitest root stored in variable / object / array
            (root / "web/src/console/W5RootStore.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const fn = it\n"
                "fn.only('W5', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1090 (2026-12-06)**\n\nkept by: web/src/console/W1ConstAlias.test.tsx\n\n"
                "**ruling 1091 (2026-12-06)**\n\nkept by: web/src/console/W2ConstCallArg.test.tsx\n\n"
                "**ruling 1092 (2026-12-06)**\n\nkept by: web/src/console/W3aCtxArray.test.tsx\n\n"
                "**ruling 1093 (2026-12-06)**\n\nkept by: web/src/console/W3bCtxObject.test.tsx\n\n"
                "**ruling 1094 (2026-12-06)**\n\nkept by: web/src/console/W4RootCallArg.test.tsx\n\n"
                "**ruling 1095 (2026-12-06)**\n\nkept by: web/src/console/W5RootStore.test.tsx\n\n"
                "ruling 1096 setext h2\n"
                "---\n\n"
                "Setext ruling with no status line.\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1090 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1091 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1092 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1093 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1094 (2026-12-06)", "web_test_uses_only"),
                    ("ruling 1095 (2026-12-06)", "web_test_uses_only"),
                    ("ruling 1096 setext h2", "missing_status"),
                ],
            )

    def test_v2_delta_p0_1_python_attr_mutations_hooks_and_exec_calls(self):
        """V2 Delta [P0-1]: attr assign/del on test_*/lifecycle hooks, __set_name__/__prepare__, top/class calls."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # N1: mutating/deleting `test_*` or lifecycle hook on a class/object inside a function
            (root / "packages/spine/tests/test_n1_attr_test_mutate.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        self.test_a = lambda: None\n"
                "    def test_a(self):\n"
                "        self.fail('muted')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_n3_attr_lifecycle_del.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self):\n"
                "        del type(self).test_a\n"
                "        self.setUp = lambda: None\n",
                encoding="utf-8",
            )
            # N4/N6/N7: descriptor `__set_name__`, metaclass `__prepare__`, `__new__`, `__init_subclass__` on helper class
            (root / "packages/spine/tests/test_n4_set_name.py").write_text(
                "import unittest\n"
                "class Wiper:\n"
                "    def __set_name__(self, owner, name):\n"
                "        pass\n"
                "class T(unittest.TestCase):\n"
                "    hook = Wiper()\n"
                "    def test_a(self): self.fail('wiped')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_n6_prepare.py").write_text(
                "import unittest\n"
                "class Helper:\n"
                "    @classmethod\n"
                "    def __prepare__(mcls, name, bases):\n"
                "        return {}\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_n7_helper_new.py").write_text(
                "import unittest\n"
                "class Helper:\n"
                "    def __new__(cls): return super().__new__(cls)\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): pass\n",
                encoding="utf-8",
            )
            # N11: top-level Assign RHS calling helper with file-defined class name
            (root / "packages/spine/tests/test_n11_top_assign_call_cls.py").write_text(
                "import unittest\n"
                "def _touch(c): return None\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('touched')\n"
                "_ = _touch(T)\n",
                encoding="utf-8",
            )
            # N12: top-level Assign RHS / class-body Assign RHS calling a skipped_top_func
            (root / "packages/spine/tests/test_n12_top_call_skipped_helper.py").write_text(
                "import unittest\n"
                "def _bad():\n"
                "    raise unittest.SkipTest('bad')\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): pass\n"
                "_ = _bad()\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_n12b_cls_assign_call_cls.py").write_text(
                "import unittest\n"
                "def _touch(c): return 1\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('touched')\n"
                "class Other:\n"
                "    X = _touch(T)\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1100 (2026-12-06)**\n\nkept by: test_n1_attr_test_mutate.py\n\n"
                "**ruling 1101 (2026-12-06)**\n\nkept by: test_n3_attr_lifecycle_del.py\n\n"
                "**ruling 1102 (2026-12-06)**\n\nkept by: test_n4_set_name.py\n\n"
                "**ruling 1103 (2026-12-06)**\n\nkept by: test_n6_prepare.py\n\n"
                "**ruling 1104 (2026-12-06)**\n\nkept by: test_n7_helper_new.py\n\n"
                "**ruling 1105 (2026-12-06)**\n\nkept by: test_n11_top_assign_call_cls.py\n\n"
                "**ruling 1106 (2026-12-06)**\n\nkept by: test_n12_top_call_skipped_helper.py\n\n"
                "**ruling 1107 (2026-12-06)**\n\nkept by: test_n12b_cls_assign_call_cls.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1100 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1101 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1102 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1103 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1104 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1105 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1106 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1107 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_delta_p0_2_vitest_closed_positive_mutated_and_ctx_allowlists(self):
        """V2 Delta [P0-2]: closed positive collectMutatedIdents & strictCtxIdents allowlists (N8/N18/N20/N9/N17/N19)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # N8/N18/N20: const array escaped via container/conditional/comma expr before mutation
            (root / "web/src/console/N8ConstContainerEscape.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "const box = [a]\n"
                "box[0].length = 0\n"
                "for (const x of a) { it(`N8 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/N18ConstObjEscape.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "const box = { a }\n"
                "box.a.length = 0\n"
                "for (const x of a) { it(`N18 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/N20ConstTernaryEscape.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "(true ? a : []).length = 0\n"
                "for (const x of a) { it(`N20 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            # N9/N17/N19: strictCtxIdents escaped via ternary / logical / comma / computed destructuring
            (root / "web/src/console/N9CtxTernary.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('N9', (ctx) => { (true ? ctx : null)?.skip() })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/N17CtxComma.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('N17', (ctx) => { (0, ctx).skip() })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/N19CtxLogical.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('N19', (ctx) => { (ctx && ctx).skip() })\n",
                encoding="utf-8",
            )
            # Positive control: safe const `for..of` + `Object.entries`
            (root / "web/src/console/DeltaPositiveOk.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const ITEMS = ['a', 'b'] as const\n"
                "for (const x of ITEMS) {\n"
                "  it(`OK ${x}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1110 (2026-12-06)**\n\nkept by: web/src/console/N8ConstContainerEscape.test.tsx\n\n"
                "**ruling 1111 (2026-12-06)**\n\nkept by: web/src/console/N18ConstObjEscape.test.tsx\n\n"
                "**ruling 1112 (2026-12-06)**\n\nkept by: web/src/console/N20ConstTernaryEscape.test.tsx\n\n"
                "**ruling 1113 (2026-12-06)**\n\nkept by: web/src/console/N9CtxTernary.test.tsx\n\n"
                "**ruling 1114 (2026-12-06)**\n\nkept by: web/src/console/N17CtxComma.test.tsx\n\n"
                "**ruling 1115 (2026-12-06)**\n\nkept by: web/src/console/N19CtxLogical.test.tsx\n\n"
                "**ruling 1116 (2026-12-06)**\n\nkept by: web/src/console/DeltaPositiveOk.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1110 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1111 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1112 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1113 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1114 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1115 (2026-12-06)", "empty_web_test_file"),
                ],
            )

    def test_v2_grammar_p0_1_python_store_del_and_header_exec_exprs(self):
        """V2 Grammar [P0-1]: ast.Store/ast.Del tuple/for/with targets + header exec_exprs (P1..P8)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # P1: tuple unpack assigning to `self.test_a`
            (root / "packages/spine/tests/test_gp1_tuple_unpack.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        _, self.test_a = 1, (lambda: None)\n"
                "    def test_a(self): self.fail('muted')\n",
                encoding="utf-8",
            )
            # P3: `for self.test_a in [...]:` target
            (root / "packages/spine/tests/test_gp3_for_target.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        for self.test_a in [lambda: None]: pass\n"
                "    def test_a(self): self.fail('muted')\n",
                encoding="utf-8",
            )
            # P4: `with ... as self.test_a:` target
            (root / "packages/spine/tests/test_gp4_with_target.py").write_text(
                "import contextlib, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        with contextlib.nullcontext(lambda: None) as self.test_a: pass\n"
                "    def test_a(self): self.fail('muted')\n",
                encoding="utf-8",
            )
            # P5 + P6: top-level `def` default arg & decorator calling helper with class name
            (root / "packages/spine/tests/test_gp5_top_def_default.py").write_text(
                "import unittest\n"
                "def _touch(c): return None\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('muted')\n"
                "def _side(_=_touch(T)): pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_gp6_top_def_dec.py").write_text(
                "import unittest\n"
                "def _touch(c): return lambda fn: fn\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('muted')\n"
                "@_touch(T)\n"
                "def _side(): pass\n",
                encoding="utf-8",
            )
            # P7 + P8: helper method default arg & annotation calling helper with class name
            (root / "packages/spine/tests/test_gp7_method_default.py").write_text(
                "import unittest\n"
                "def _touch(c): return None\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('muted')\n"
                "class H:\n"
                "    def _m(self, _=_touch(T)): pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_gp8_ann_call.py").write_text(
                "import unittest\n"
                "def _touch(c): return int\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): self.fail('muted')\n"
                "def _f() -> _touch(T): pass\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1120 (2026-12-06)**\n\nkept by: test_gp1_tuple_unpack.py\n\n"
                "**ruling 1121 (2026-12-06)**\n\nkept by: test_gp3_for_target.py\n\n"
                "**ruling 1122 (2026-12-06)**\n\nkept by: test_gp4_with_target.py\n\n"
                "**ruling 1123 (2026-12-06)**\n\nkept by: test_gp5_top_def_default.py\n\n"
                "**ruling 1124 (2026-12-06)**\n\nkept by: test_gp6_top_def_dec.py\n\n"
                "**ruling 1125 (2026-12-06)**\n\nkept by: test_gp7_method_default.py\n\n"
                "**ruling 1126 (2026-12-06)**\n\nkept by: test_gp8_ann_call.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1120 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1121 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1122 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1123 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1124 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1125 (2026-12-06)", "empty_python_test_file"),
                    ("ruling 1126 (2026-12-06)", "empty_python_test_file"),
                ],
            )

    def test_v2_grammar_p0_2_vitest_length_removed_and_param_defaults(self):
        """V2 Grammar [P0-2]: `.length` destructuring/for..of/for..in + param-default ctx/skip/arguments (T1..T7)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # T1/T2/T3: `.length` used as destructuring / for..of / for..in target
            (root / "web/src/console/T1LengthDestruct.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                ";[a.length] = [0]\n"
                "for (const x of a) { it(`T1 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/T2LengthForOf.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "for (a.length of [0]) {}\n"
                "for (const x of a) { it(`T2 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/T3LengthForIn.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const a = [1]\n"
                "for (a.length in [0] as any) {}\n"
                "for (const x of a) { it(`T3 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            # T4/T5/T6/T7: parameter default initializers calling ctx.skip(), skip(), arguments[0].skip()
            (root / "web/src/console/T4ParamDefaultCtx.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('T4', (ctx, _ = ctx.skip()) => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/T5ParamDefaultDestructSkip.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('T5', ({ skip, x = skip() }: any) => { void x })\n",
                encoding="utf-8",
            )
            (root / "web/src/console/T6ParamDefaultArgsSkip.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('T6', function(_a: any, _b = (arguments[0] as any).skip()) {})\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1130 (2026-12-06)**\n\nkept by: web/src/console/T1LengthDestruct.test.tsx\n\n"
                "**ruling 1131 (2026-12-06)**\n\nkept by: web/src/console/T2LengthForOf.test.tsx\n\n"
                "**ruling 1132 (2026-12-06)**\n\nkept by: web/src/console/T3LengthForIn.test.tsx\n\n"
                "**ruling 1133 (2026-12-06)**\n\nkept by: web/src/console/T4ParamDefaultCtx.test.tsx\n\n"
                "**ruling 1134 (2026-12-06)**\n\nkept by: web/src/console/T5ParamDefaultDestructSkip.test.tsx\n\n"
                "**ruling 1135 (2026-12-06)**\n\nkept by: web/src/console/T6ParamDefaultArgsSkip.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1130 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1131 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1132 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1133 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1134 (2026-12-06)", "empty_web_test_file"),
                    ("ruling 1135 (2026-12-06)", "empty_web_test_file"),
                ],
            )


if __name__ == "__main__":
    unittest.main()
