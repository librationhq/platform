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
import sys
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

#: Exact, non-expanding ceiling for pre-existing `kept by:` citations in
#: `PRODUCT_RULINGS.md` whose cited Python class was moved verbatim into a
#: sibling shard (`*_part2.py`) on `main` (commit `3440a4c8`, PR #2455) while
#: `PRODUCT_RULINGS.md` remains read-only (founder WALL-WORDS).
#: Unlike `PREEXISTING_STALE_CITATIONS`, these are NOT waived: every redirected
#: class and method is still fully AST-verified as active and unskipped in the
#: target shard, AND the test fails with `obsolete_preexisting_allowlist` if
#: `PRODUCT_RULINGS.md` later updates the citation so the pin cannot rot.
PREEXISTING_SHARDED_SYMBOLS: dict[tuple[str, str, str], str] = {
    (
        "ruling 246 (2026-10-11)",
        "test_overlay_release.py",
        "NeverRenderedWebCardIsOwnedAndEnds",
    ): "packages/spine/tests/test_overlay_release_part2.py",
}

_BEGIN_MARKER_RE = re.compile(r"<!--\s*BEGIN\b")
_END_MARKER_RE = re.compile(r"<!--\s*END\b")
_BEGIN_ONLY_RE = re.compile(r"^[ ]{0,3}<!--\s*BEGIN\b(?:(?!-->).)*-->[ \t]*$")
_END_ONLY_RE = re.compile(r"^[ ]{0,3}<!--\s*END\b(?:(?!-->).)*-->[ \t]*$")
_SINGLE_LINE_VERBATIM_RE = re.compile(
    r"^[ ]{0,3}<!--\s*BEGIN\b(?:(?!-->).)*-->(?:(?!<!--\s*(?:BEGIN|END)\b).)*<!--\s*END\b(?:(?!-->).)*-->[ \t]*$"
)
_ANY_VERBATIM_MARKER_RE = re.compile(r"<!--\s*(?:BEGIN|END)\b")
_HTML_COMMENT_INLINE_RE = re.compile(r"<!--(?:(?!-->).)*-->")
_DISALLOWED_FENCE_RE = re.compile(r"^[ \t]*(?:(?:>|[-*+]|\d+[.)])[ \t]*)*(?P<marker>`{3,}|~{3,})(?P<info>.*)$")
_DISALLOWED_BLOCKQUOTE_RE = re.compile(r"^[ ]{0,3}>")
_DISALLOWED_LIST_INDENTED_CODE_RE = re.compile(r"^[ ]{0,3}(?:[-*+]|\d+[.)])(?:[ ]{5,}|\t)")
_DISALLOWED_MARKDOWN_ESCAPE_RE = re.compile(r"\\(?:<!--|-->|`)")
_DISALLOWED_RAW_HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s|>|/)")

#: Ruling headers: `**...**` or `__...__` (including nested `*italic*`),
#: optional blockquote prefix `> `, optional list marker `- ` / `* ` / `1. ` / `1) `,
#: or `## `..`###### ` subheadings outside verbatim, HTML comment, and fenced
#: code blocks.
_BOLD_HEADER_RE = re.compile(
    r"^[ ]{0,3}(?:(?:>\s*|(?:[-*+]|\d+[.)])\s+))*(?:\*\*((?:[^*]|\*(?!\*))+?)\*\*|__((?:[^_]|_(?!_))+)__)(.*)$"
)
_BOLD_HEADER_OPEN_RE = re.compile(
    r"^[ ]{0,3}(?:(?:>\s*|(?:[-*+]|\d+[.)])\s+))*(?P<delim>\*\*|__)(?P<rest>.+)$"
)
_SUBHEADING_RE = re.compile(r"^[ ]{0,3}(?:(?:>\s*|(?:[-*+]|\d+[.)])\s+))*#{2,6}\s+(.+?)\s*$")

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
const GLOBAL_ROOTS = new Set(['globalThis', 'window', 'self', 'global']);
const GLOBAL_SELF_PROPS = new Set(['globalThis', 'window', 'self', 'global', 'top', 'parent', 'frames', 'defaultView']);
const BANNED_DYNAMIC_GLOBALS = new Set(['Function', 'eval', 'require', 'Reflect', 'Proxy']);
const BANNED_NODE_MODULES = new Set([
  'vm', 'module', 'worker_threads', 'child_process', 'inspector', 'v8',
  'fs', 'os', 'path', 'repl', 'async_hooks', 'diagnostics_channel', 'perf_hooks', 'process',
]);
const BANNED_PROCESS_PROPS = new Set(['binding', '_linkedBinding', 'mainModule', 'dlopen', 'exit', 'reallyExit', 'abort', 'kill']);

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

function isGlobalRootExpr(expr, shadowed, globalAliasVars) {
  const cur = unwrapParens(expr);
  if (!cur) return false;
  if (ts.isIdentifier(cur)) {
    return (GLOBAL_ROOTS.has(cur.text) && !(shadowed && shadowed.has(cur.text)))
      || Boolean(globalAliasVars && globalAliasVars.has(cur.text));
  }
  if (ts.isPropertyAccessExpression(cur)) {
    if (cur.name.text === 'defaultView') {
      const left = unwrapParens(cur.expression);
      if (ts.isIdentifier(left) && left.text === 'document' && !(shadowed && shadowed.has('document'))) {
        return true;
      }
    }
    if (GLOBAL_SELF_PROPS.has(cur.name.text)) {
      return isGlobalRootExpr(cur.expression, shadowed, globalAliasVars);
    }
  }
  if (ts.isElementAccessExpression(cur)) {
    const arg = unwrapParens(cur.argumentExpression);
    if (arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg))) {
      if (arg.text === 'defaultView') {
        const left = unwrapParens(cur.expression);
        if (ts.isIdentifier(left) && left.text === 'document' && !(shadowed && shadowed.has('document'))) {
          return true;
        }
      }
      if (GLOBAL_SELF_PROPS.has(arg.text)) {
        return isGlobalRootExpr(cur.expression, shadowed, globalAliasVars);
      }
    }
  }
  return false;
}

function parseVitestChain(expr, shadowed, vitestAliases, vitestNamespaces, allowGlobalRoot = false, globalAliasVars = null) {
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
      const isGlob = allowGlobalRoot && isGlobalRootExpr(left, shadowed, globalAliasVars);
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
      const isGlob = allowGlobalRoot && isGlobalRootExpr(left, shadowed, globalAliasVars);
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
  if (ts.isVariableDeclaration(p) && p.name === node) return true;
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

function hasProvableStringKeyProp(objLit) {
  // Only own enumerable string/numeric-literal property keys (NEVER `__proto__`,
  // which mutates the prototype instead of defining an own enumerable property)
  // are enumerated by `Object.entries` / `Object.keys` / `Object.values`.
  return objLit.properties.some(p => {
    if (ts.isSpreadAssignment(p)) return false;
    if (ts.isShorthandPropertyAssignment(p)) {
      return p.name.text !== '__proto__';
    }
    if (ts.isPropertyAssignment(p) || ts.isMethodDeclaration(p) || ts.isGetAccessorDeclaration(p)) {
      const name = p.name;
      if (!name) return false;
      if (ts.isIdentifier(name) || ts.isStringLiteral(name)
          || ts.isNoSubstitutionTemplateLiteral(name) || ts.isNumericLiteral(name)) {
        return name.text !== '__proto__';
      }
      if (ts.isComputedPropertyName(name)) {
        const expr = unwrapParens(name.expression);
        return Boolean(expr && (ts.isStringLiteral(expr)
          || ts.isNoSubstitutionTemplateLiteral(expr) || ts.isNumericLiteral(expr))
          && expr.text !== '__proto__');
      }
    }
    return false;
  });
}

function collectGlobalAliasVars(sf) {
  // Propagate `const g = globalThis`, `const g = globalThis.globalThis`,
  // `let g; g = window.self`, `const g2 = g` to a fixed point.
  const aliasVars = new Set();
  function isGlobExpr(expr) {
    return isGlobalRootExpr(expr, null, aliasVars);
  }
  let changed = true;
  while (changed) {
    changed = false;
    function walk(node) {
      if (!node || ts.isTypeNode(node)) return;
      if (ts.isVariableDeclaration(node) && node.initializer && ts.isIdentifier(node.name)) {
        if (isGlobExpr(node.initializer) && !aliasVars.has(node.name.text)) {
          aliasVars.add(node.name.text);
          changed = true;
        }
      } else if (ts.isBinaryExpression(node)
          && node.operatorToken.kind === ts.SyntaxKind.EqualsToken
          && isGlobExpr(node.right)) {
        const lhs = unwrapParens(node.left);
        if (ts.isIdentifier(lhs) && !aliasVars.has(lhs.text)) {
          aliasVars.add(lhs.text);
          changed = true;
        }
      }
      ts.forEachChild(node, walk);
    }
    walk(sf);
  }
  return aliasVars;
}

const ENV_MUTATION_PROPS = new Set(['constructor', 'prototype', '__proto__', 'setPrototypeOf', 'getPrototypeOf']);
const ENV_ASSIGN_PROPS = new Set(['entries', 'keys', 'values', 'defineProperty', 'defineProperties', 'assign', 'iterator']);

function collectEnvMutations(sf, globalAliasVars) {
  let objectMutated = false;
  let arrayProtoMutated = false;
  function walk(node) {
    if ((objectMutated && arrayProtoMutated) || !node || ts.isTypeNode(node)) return;
    if (ts.isIdentifier(node) && !isNonValueIdentPosition(node)) {
      if (node.text === 'Reflect') {
        objectMutated = true;
        arrayProtoMutated = true;
        return;
      }
      if (node.text === 'Object') {
        const wrapped = skipWrappersUp(node);
        const p = wrapped.parent;
        if (!(p && ts.isPropertyAccessExpression(p) && p.expression === wrapped)) {
          // Bare/aliased `Object` (`const O = Object`, `Reflect.set(Object, ...)`, `[Object]`).
          objectMutated = true;
        }
      }
    }
    if (ts.isPropertyAccessExpression(node)) {
      const left = unwrapParens(node.expression);
      // Any `.constructor` / `.prototype` / `.__proto__` / `setPrototypeOf` / `getPrototypeOf`
      // access (e.g. `([] as any).constructor.prototype[...] = ...`, `({} as any).constructor.entries = ...`)
      // fails closed on both Object and Array prototype invariants.
      if (ENV_MUTATION_PROPS.has(node.name.text)) {
        objectMutated = true;
        arrayProtoMutated = true;
      }
      if (ts.isIdentifier(left) && left.text === 'Symbol' && node.name.text === 'iterator') {
        arrayProtoMutated = true;
      }
      if (isGlobalRootExpr(left, null, globalAliasVars)) {
        if (node.name.text === 'Object') objectMutated = true;
        if (node.name.text === 'Array') arrayProtoMutated = true;
        if (node.name.text === 'Reflect') {
          objectMutated = true;
          arrayProtoMutated = true;
        }
      }
    } else if (ts.isElementAccessExpression(node)) {
      const left = unwrapParens(node.expression);
      const arg = unwrapParens(node.argumentExpression);
      const isStaticNum = Boolean(arg && ts.isNumericLiteral(arg));
      const key = (arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)))
        ? arg.text
        : null;
      if (key !== null && ENV_MUTATION_PROPS.has(key)) {
        objectMutated = true;
        arrayProtoMutated = true;
      }
      // Fail closed on ANY dynamic computed bracket access (non-string-literal,
      // non-numeric-literal) on ANY receiver (variables, calls, literals).
      if (key === null && !isStaticNum) {
        objectMutated = true;
        arrayProtoMutated = true;
      }
      if (isGlobalRootExpr(left, null, globalAliasVars)) {
        if (key === null || key === 'Reflect') {
          objectMutated = true;
          arrayProtoMutated = true;
        } else if (key === 'Object') {
          objectMutated = true;
        } else if (key === 'Array') {
          arrayProtoMutated = true;
        }
      }
    }
    if (ts.isBinaryExpression(node)
        && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
        && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment) {
      const lhs = unwrapParens(node.left);
      if (ts.isIdentifier(lhs) && lhs.text === 'Object') {
        objectMutated = true;
      }
      if (ts.isPropertyAccessExpression(lhs)) {
        const lObj = unwrapParens(lhs.expression);
        if ((ts.isIdentifier(lObj) && lObj.text === 'Object') || ENV_ASSIGN_PROPS.has(lhs.name.text)) {
          objectMutated = true;
          arrayProtoMutated = true;
        }
      } else if (ts.isElementAccessExpression(lhs)) {
        const lObj = unwrapParens(lhs.expression);
        const lArg = unwrapParens(lhs.argumentExpression);
        const lKey = (lArg && (ts.isStringLiteral(lArg) || ts.isNoSubstitutionTemplateLiteral(lArg)))
          ? lArg.text
          : null;
        if ((ts.isIdentifier(lObj) && lObj.text === 'Object')
            || lKey === null
            || ENV_ASSIGN_PROPS.has(lKey)) {
          objectMutated = true;
          arrayProtoMutated = true;
        }
      }
    } else if (ts.isDeleteExpression(node)) {
      const target = unwrapParens(node.expression);
      if (ts.isPropertyAccessExpression(target)) {
        const tObj = unwrapParens(target.expression);
        if ((ts.isIdentifier(tObj) && tObj.text === 'Object') || ENV_ASSIGN_PROPS.has(target.name.text)) {
          objectMutated = true;
          arrayProtoMutated = true;
        }
      } else if (ts.isElementAccessExpression(target)) {
        const tObj = unwrapParens(target.expression);
        const tArg = unwrapParens(target.argumentExpression);
        const tKey = (tArg && (ts.isStringLiteral(tArg) || ts.isNoSubstitutionTemplateLiteral(tArg)))
          ? tArg.text
          : null;
        if ((ts.isIdentifier(tObj) && tObj.text === 'Object')
            || tKey === null
            || ENV_ASSIGN_PROPS.has(tKey)) {
          objectMutated = true;
          arrayProtoMutated = true;
        }
      }
    } else if (ts.isCallExpression(node) && node.arguments.length >= 1) {
      const callee = unwrapParens(node.expression);
      if (ts.isPropertyAccessExpression(callee)) {
        const mName = callee.name.text;
        // Any `defineProperty` / `defineProperties` / `setPrototypeOf` / `stubGlobal`
        // call anywhere in the file fails closed on Object/Array iteration invariants.
        if (mName === 'defineProperty' || mName === 'defineProperties'
            || mName === 'setPrototypeOf' || mName === 'stubGlobal') {
          objectMutated = true;
          arrayProtoMutated = true;
        } else if (mName === 'assign') {
          const firstArg = unwrapParens(node.arguments[0]);
          if (ts.isIdentifier(firstArg) && firstArg.text === 'Object') {
            objectMutated = true;
          }
        }
      }
    }
    ts.forEachChild(node, walk);
  }
  walk(sf);
  return { objectMutated, arrayProtoMutated };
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
      } else if (ts.isObjectLiteralExpression(init) && hasProvableStringKeyProp(init)) {
        nonEmptyObjects.add(name);
      }
    }
  }
  return { nonEmptyArrays, nonEmptyObjects };
}

function isProvablyNonEmptyIterable(expr, shadowed, nonEmptyArrays, nonEmptyObjects, objectMutated, arrayProtoMutated) {
  if (arrayProtoMutated) return false;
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
          && !shadowed.has('Object') && !objectMutated
          && (prop === 'entries' || prop === 'keys' || prop === 'values')) {
        const arg = unwrapParens(cur.arguments[0]);
        if (ts.isObjectLiteralExpression(arg)) {
          return hasProvableStringKeyProp(arg);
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
  // bracket access, computed/rest destructuring, array-destructuring ctx/rest
  // param, or alias of a callback parameter (plus call-argument forwarding for
  // true TestContext parameters).
  const cur = unwrapParens(fnNode);
  if (!cur || (!ts.isArrowFunction(cur) && !ts.isFunctionExpression(cur) && !ts.isFunctionDeclaration(cur))) {
    return false;
  }
  if (!cur.body) return true;
  const isFnExpr = ts.isFunctionExpression(cur) || ts.isFunctionDeclaration(cur);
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
    // Fail closed on ANY rest parameter (`...args`, `...[ctx]`) regardless of
    // position or pattern, since rest params capture `TestContext` in `it`/`it.for`.
    if (param.dotDotDotToken) {
      return true;
    }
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
    } else {
      // Non-Identifier / non-ObjectBindingPattern parameter (e.g., ArrayBindingPattern `(...[ctx])`):
      // fail closed on any rest parameter or TestContext position.
      if (param.dotDotDotToken || isStrictCtx) {
        return true;
      }
      collectBindingNames(param.name, ctxIdents);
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
  // Any SpreadElement (`...args`) or non-literal options argument fails closed (`unreadableOptions = true`).
  const optionNodes = [];
  let fnNode = null;
  let unreadableOptions = false;
  if (args.some(a => ts.isSpreadElement(a))) {
    return { optionNodes, fnNode: null, unreadableOptions: true };
  }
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
  let hasEscapedHook = false;
  const onlyForms = [];
  const activeTitles = [];

  const vitestAliases = new Map();
  const vitestNamespaces = new Set();
  const vitestViAliases = new Set(['vi']);
  for (const stmt of sf.statements) {
    if (ts.isImportDeclaration(stmt)) {
      const spec = stmt.moduleSpecifier && ts.isStringLiteral(stmt.moduleSpecifier) ? stmt.moduleSpecifier.text : '';
      if (spec.startsWith('node:') || BANNED_NODE_MODULES.has(spec) || spec.startsWith('node_modules/')) {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push(`<banned node import ${spec}>`);
      }
      if (stmt.importClause && VITEST_MODULES.has(spec)) {
        const nb = stmt.importClause.namedBindings;
        if (nb && ts.isNamespaceImport(nb)) {
          vitestNamespaces.add(nb.name.text);
        } else if (nb && ts.isNamedImports(nb)) {
          for (const el of nb.elements) {
            const orig = el.propertyName ? el.propertyName.text : el.name.text;
            if (ALL_API_ROOTS.has(orig)) {
              vitestAliases.set(el.name.text, orig);
            } else if (orig === 'vi') {
              vitestViAliases.add(el.name.text);
            }
          }
        }
      }
    }
  }

  const topShadowed = collectLocalDecls(sf.statements, vitestAliases, vitestNamespaces);
  const globalAliasVars = collectGlobalAliasVars(sf);
  const { objectMutated, arrayProtoMutated } = collectEnvMutations(sf, globalAliasVars);

  // Collect aliases to `process` / `globalThis.process` (e.g. `const proc = globalThis.process`)
  // so every use of `process` or its aliases is gated by the closed-positive allowlist.
  const processAliasVars = new Set();
  function isProcessExpr(expr) {
    const cur = unwrapParens(expr);
    if (!cur) return false;
    if (ts.isIdentifier(cur)) {
      return cur.text === 'process' || processAliasVars.has(cur.text);
    }
    if (ts.isPropertyAccessExpression(cur) && cur.name.text === 'process') {
      return isGlobalRootExpr(cur.expression, null, globalAliasVars);
    }
    if (ts.isElementAccessExpression(cur)) {
      const arg = unwrapParens(cur.argumentExpression);
      if (arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)) && arg.text === 'process') {
        return isGlobalRootExpr(cur.expression, null, globalAliasVars);
      }
    }
    return false;
  }
  let procChanged = true;
  while (procChanged) {
    procChanged = false;
    (function walkProc(n) {
      if (!n || ts.isTypeNode(n)) return;
      if (ts.isVariableDeclaration(n) && n.initializer && ts.isIdentifier(n.name)) {
        if (isProcessExpr(n.initializer) && !processAliasVars.has(n.name.text)) {
          processAliasVars.add(n.name.text);
          procChanged = true;
        }
      } else if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken
          && isProcessExpr(n.right)) {
        const lhs = unwrapParens(n.left);
        if (ts.isIdentifier(lhs) && !processAliasVars.has(lhs.text)) {
          processAliasVars.add(lhs.text);
          procChanged = true;
        }
      }
      ts.forEachChild(n, walkProc);
    })(sf);
  }

  // Collect top-level `const` plain non-empty object-literal lookup tables (e.g., `const SERVED = { held: ... }`)
  // and track any variable initialized with a banned property key string (`const k = 'constructor'`).
  const BANNED_DYN_KEY_STRS = new Set(['stubGlobal', 'defaultView', 'constructor', 'getBuiltinModule', 'importActual', 'importMock']);
  const constHandlerTables = new Set();
  const bannedKeyVars = new Set();
  for (const stmt of sf.statements) {
    if (ts.isVariableStatement(stmt) && (stmt.declarationList.flags & ts.NodeFlags.Const) !== 0) {
      for (const decl of stmt.declarationList.declarations) {
        if (ts.isIdentifier(decl.name) && decl.initializer) {
          const init = unwrapParens(decl.initializer);
          if (init && ts.isObjectLiteralExpression(init) && hasProvableStringKeyProp(init)) {
            constHandlerTables.add(decl.name.text);
          }
        }
      }
    }
  }
  (function findBannedKeyVars(n) {
    if (!n || ts.isTypeNode(n)) return;
    if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
      const init = unwrapParens(n.initializer);
      if (init && (ts.isStringLiteral(init) || ts.isNoSubstitutionTemplateLiteral(init))
          && BANNED_DYN_KEY_STRS.has(init.text)) {
        bannedKeyVars.add(n.name.text);
      }
    }
    ts.forEachChild(n, findBannedKeyVars);
  })(sf);

  function isSafeGetBuiltinModuleProp(propNode) {
    const wrapped = skipWrappersUp(propNode);
    const p = wrapped.parent;
    if (!p || !ts.isCallExpression(p) || p.expression !== wrapped || p.arguments.length !== 1) {
      return false;
    }
    const arg0 = unwrapParens(p.arguments[0]);
    return Boolean(arg0 && (ts.isStringLiteral(arg0) || ts.isNoSubstitutionTemplateLiteral(arg0)) && arg0.text === 'node:fs');
  }

  function isSafeProcessIdentUse(idNode) {
    const wrapped = skipWrappersUp(idNode);
    const p = wrapped.parent;
    if (!p) return false;
    // Allow `const proc = process` ONLY if `proc` is tracked in `processAliasVars` and never used unsafely,
    // wait: direct bare `const p = process` is rejected unless only safe props are accessed on `p`.
    if (ts.isPropertyAccessExpression(p) && p.expression === wrapped) {
      const prop = p.name.text;
      if (prop === 'env') {
        const wp = skipWrappersUp(p);
        return Boolean(wp.parent && ts.isPropertyAccessExpression(wp.parent) && wp.parent.expression === wp);
      }
      if (prop === 'getBuiltinModule') {
        return isSafeGetBuiltinModuleProp(p);
      }
      if (prop === 'on' || prop === 'off') {
        const wp = skipWrappersUp(p);
        const call = wp.parent;
        if (call && ts.isCallExpression(call) && call.expression === wp && call.arguments.length >= 2) {
          const ev = unwrapParens(call.arguments[0]);
          return Boolean(ev && (ts.isStringLiteral(ev) || ts.isNoSubstitutionTemplateLiteral(ev))
            && ev.text === 'unhandledRejection');
        }
      }
    }
    return false;
  }

  function isGlobalIdent(idNode, curShadowed) {
    return ts.isIdentifier(idNode) && (
      (GLOBAL_ROOTS.has(idNode.text) && !curShadowed.has(idNode.text))
      || globalAliasVars.has(idNode.text)
    );
  }

  // Closed-positive named hook allowlist: accept a top-level `const` arrow/fn or
  // `FunctionDeclaration` (e.g., `beforeAll(ensureConsoleStatus)`) ONLY if EVERY
  // identifier occurrence of that name across the entire file is either:
  //   1. its own single top-level declaration name,
  //   2. direct callee `nm(...)`, or
  //   3. direct arg 0 of `beforeEach(nm)` / `beforeAll(nm)`.
  // Any reassignment, destructuring (`[hook] = ...`, `({ a: hook } = ...)`),
  // `for (hook of ...)`, inner `var hook`, or aliasing immediately disqualifies it.
  const topDeclCounts = new Map();
  const safeNamedHookFns = new Map();
  const safeNamedHookDeclId = new Map();
  for (const stmt of sf.statements) {
    if (ts.isFunctionDeclaration(stmt) && stmt.name) {
      const nm = stmt.name.text;
      topDeclCounts.set(nm, (topDeclCounts.get(nm) || 0) + 1);
      if (stmt.body) {
        safeNamedHookFns.set(nm, stmt);
        safeNamedHookDeclId.set(nm, stmt.name);
      }
    } else if (ts.isVariableStatement(stmt)) {
      const isConst = (stmt.declarationList.flags & ts.NodeFlags.Const) !== 0;
      for (const decl of stmt.declarationList.declarations) {
        if (!ts.isIdentifier(decl.name)) continue;
        const nm = decl.name.text;
        topDeclCounts.set(nm, (topDeclCounts.get(nm) || 0) + 1);
        if (isConst && decl.initializer) {
          const init = unwrapParens(decl.initializer);
          if (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) {
            safeNamedHookFns.set(nm, init);
            safeNamedHookDeclId.set(nm, decl.name);
          }
        }
      }
    }
  }
  for (const [nm] of Array.from(safeNamedHookFns.entries())) {
    if ((topDeclCounts.get(nm) || 0) !== 1) {
      safeNamedHookFns.delete(nm);
    }
  }
  if (safeNamedHookFns.size > 0) {
    (function verifyHookRefs(node) {
      if (!node || ts.isTypeNode(node)) return;
      if (ts.isIdentifier(node) && safeNamedHookFns.has(node.text)) {
        const nm = node.text;
        const p = node.parent;
        const isOwnDecl = safeNamedHookDeclId.get(nm) === node;
        const isPropKeyOnly = Boolean(
          p && (
            (ts.isPropertyAccessExpression(p) && p.name === node)
            || (ts.isPropertyAssignment(p) && p.name === node)
            || (ts.isJsxAttribute(p) && p.name === node)
            || (ts.isLabeledStatement(p) && p.label === node)
            || (ts.isBreakOrContinueStatement(p) && p.label === node)
          )
        );
        const wrapped = skipWrappersUp(node);
        const wp = wrapped.parent;
        const isDirectCall = Boolean(wp && ts.isCallExpression(wp) && wp.expression === wrapped);
        let isDirectHookArg = false;
        if (wp && ts.isCallExpression(wp) && wp.arguments.length >= 1 && wp.arguments[0] === wrapped) {
          const ch = parseVitestChain(wp.expression, new Set(), vitestAliases, vitestNamespaces, true, globalAliasVars);
          if (ch && HOOK_ROOTS.has(ch.rootName)) {
            isDirectHookArg = true;
          }
        }
        if (!isOwnDecl && !isPropKeyOnly && !isDirectCall && !isDirectHookArg) {
          safeNamedHookFns.delete(nm);
        }
      }
      ts.forEachChild(node, verifyHookRefs);
    })(sf);
  }

  function isHookCallbackSkipping(argNode, innerShadowed) {
    const cur = unwrapParens(argNode);
    if (!cur) return true;
    if (ts.isArrowFunction(cur) || ts.isFunctionExpression(cur)) {
      return hasUnconditionalCtxSkip(cur, 0);
    }
    if (ts.isIdentifier(cur) && !innerShadowed.has(cur.text) && safeNamedHookFns.has(cur.text)) {
      return hasUnconditionalCtxSkip(safeNamedHookFns.get(cur.text), 0);
    }
    // Fail closed on any unresolved, imported, or computed hook callback.
    return true;
  }

  function blockHasSkippingHook(statements, shadowed, innerShadowed) {
    let found = false;
    function walkExpr(node, curShadowed, curInnerShadowed) {
      if (found || !node || ts.isTypeNode(node)) return;
      if (ts.isCallExpression(node)) {
        const chain = parseVitestChain(node.expression, curShadowed, vitestAliases, vitestNamespaces, true, globalAliasVars);
        if (chain && HOOK_ROOTS.has(chain.rootName)) {
          if (chain.usedElementAccess || node.arguments.length < 1
              || node.arguments.some(a => ts.isSpreadElement(a))) {
            found = true;
            return;
          }
          if (isHookCallbackSkipping(node.arguments[0], curInnerShadowed)) {
            found = true;
            return;
          }
        }
        // For child `describe`/`suite`/`it`/`test` calls, still walk `node.expression`
        // AND all non-callback arguments (e.g., `describe(\`${beforeEach(...)}\`, ...)`),
        // skipping ONLY the callback body itself (which scopes to that child suite/test).
        if (chain && ROOTS.has(chain.rootName)) {
          walkExpr(node.expression, curShadowed, curInnerShadowed);
          if (found) return;
          const { fnNode } = extractCallOptionsAndFn(Array.from(node.arguments));
          for (const arg of node.arguments) {
            if (fnNode && unwrapParens(arg) === fnNode) continue;
            walkExpr(arg, curShadowed, curInnerShadowed);
            if (found) return;
          }
          return;
        }
      }
      if (ts.isBlock(node)) {
        const locs = collectLocalDecls(node.statements, vitestAliases, vitestNamespaces);
        const nextSh = locs.size > 0 ? new Set([...curShadowed, ...locs]) : curShadowed;
        const nextIn = locs.size > 0 ? new Set([...curInnerShadowed, ...locs]) : curInnerShadowed;
        for (const s of node.statements) {
          walkExpr(s, nextSh, nextIn);
          if (found) return;
        }
        return;
      }
      if (ts.isArrowFunction(node) || ts.isFunctionExpression(node) || ts.isFunctionDeclaration(node)) {
        const pNames = new Set();
        for (const p of node.parameters) collectBindingNames(p.name, pNames);
        const nextSh = pNames.size > 0 ? new Set([...curShadowed, ...pNames]) : curShadowed;
        const nextIn = pNames.size > 0 ? new Set([...curInnerShadowed, ...pNames]) : curInnerShadowed;
        if (node.body) walkExpr(node.body, nextSh, nextIn);
        return;
      }
      ts.forEachChild(node, child => walkExpr(child, curShadowed, curInnerShadowed));
    }
    for (const stmt of statements) {
      if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)
          || ts.isBreakStatement(stmt) || ts.isContinueStatement(stmt)) {
        break;
      }
      walkExpr(stmt, shadowed, innerShadowed);
      if (found) return true;
    }
    return false;
  }

  function verifyVitestRootUse(rootNode, rootName) {
    const isHook = HOOK_ROOTS.has(rootName);
    let cur = skipWrappersUp(rootNode);
    let callCount = 0;
    let curriedModCount = 0;
    while (cur && cur.parent) {
      const p = cur.parent;
      if (ts.isPropertyAccessExpression(p) && p.expression === cur) {
        const prop = p.name.text;
        if (prop === 'only' || prop === 'bind' || prop === 'call' || prop === 'apply'
            || prop === 'extend' || prop === 'scoped') {
          if (!isHook) {
            hasOnly = true;
            onlyForms.push(`${rootName}.${prop}`);
          } else {
            hasEscapedHook = true;
          }
        }
        if (prop === 'each' || prop === 'for' || prop === 'skipIf' || prop === 'runIf') {
          curriedModCount++;
        }
        cur = skipWrappersUp(p);
        continue;
      }
      if (ts.isElementAccessExpression(p) && p.expression === cur) {
        const arg = unwrapParens(p.argumentExpression);
        const key = (arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)))
          ? arg.text
          : null;
        if (key === null || key === 'only' || key === 'bind' || key === 'call' || key === 'apply'
            || key === 'extend' || key === 'scoped') {
          if (!isHook) {
            hasOnly = true;
            onlyForms.push(`${rootName}[${key ?? 'dynamic'}]`);
          } else {
            hasEscapedHook = true;
          }
          return;
        }
        if (key === 'each' || key === 'for' || key === 'skipIf' || key === 'runIf') {
          curriedModCount++;
        }
        cur = skipWrappersUp(p);
        continue;
      }
      if (ts.isCallExpression(p) && p.expression === cur) {
        callCount++;
        cur = skipWrappersUp(p);
        continue;
      }
      if (ts.isTaggedTemplateExpression(p) && p.tag === cur) {
        callCount++;
        cur = skipWrappersUp(p);
        continue;
      }
      break;
    }
    const expectedCalls = 1 + curriedModCount;
    if (callCount < expectedCalls) {
      if (!isHook) {
        hasOnly = true;
        onlyForms.push(`<escaped ${rootName} reference>`);
      } else {
        hasEscapedHook = true;
      }
    }
  }

  function isSuiteCallbackFn(fnNode, shadowed) {
    const wrapped = skipWrappersUp(fnNode);
    const p = wrapped.parent;
    if (!p || !ts.isCallExpression(p)) return false;
    const chain = parseVitestChain(p.expression, shadowed, vitestAliases, vitestNamespaces, true, globalAliasVars);
    return Boolean(chain && SUITE_ROOTS.has(chain.rootName));
  }

  function isUnshadowedVitestVi(expr, curShadowed) {
    const cur = unwrapParens(expr);
    if (!cur) return false;
    if (ts.isIdentifier(cur)) {
      return vitestViAliases.has(cur.text) && !curShadowed.has(cur.text);
    }
    if (ts.isPropertyAccessExpression(cur) && cur.name.text === 'vi') {
      const left = unwrapParens(cur.expression);
      return ts.isIdentifier(left) && vitestNamespaces.has(left.text) && !curShadowed.has(left.text);
    }
    return false;
  }

  function isSafeSpyOnCallArg(wrappedExpr, curShadowed) {
    const p = wrappedExpr.parent;
    if (!p || !ts.isCallExpression(p) || p.arguments.length < 2 || p.arguments[0] !== wrappedExpr) {
      return false;
    }
    const callee = unwrapParens(p.expression);
    const arg1 = unwrapParens(p.arguments[1]);
    return Boolean(
      ts.isPropertyAccessExpression(callee) && callee.name.text === 'spyOn'
      && isUnshadowedVitestVi(callee.expression, curShadowed)
      && arg1 && (ts.isStringLiteral(arg1) || ts.isNoSubstitutionTemplateLiteral(arg1))
      && !ALL_API_ROOTS.has(arg1.text) && arg1.text !== 'Object' && arg1.text !== 'Array'
      && arg1.text !== 'Reflect' && !ENV_MUTATION_PROPS.has(arg1.text)
    );
  }

  function isSafeWindowMapSpy(idNode, arrLit, curShadowed) {
    // Allow ONLY `[window, ...].map((el) => ... vi.spyOn(el, '<safe_literal>') ...)` —
    // never `globalThis`/`self`/aliases, and verify EVERY use of the callback parameter
    // uses unshadowed Vitest `vi.spyOn`.
    if (!ts.isIdentifier(idNode) || idNode.text !== 'window') return false;
    const mapProp = arrLit.parent;
    if (!mapProp || !ts.isPropertyAccessExpression(mapProp)
        || mapProp.expression !== arrLit || mapProp.name.text !== 'map') {
      return false;
    }
    const mapCall = mapProp.parent;
    if (!mapCall || !ts.isCallExpression(mapCall)
        || mapCall.expression !== mapProp || mapCall.arguments.length < 1) {
      return false;
    }
    const cb = unwrapParens(mapCall.arguments[0]);
    if (!cb || !(ts.isArrowFunction(cb) || ts.isFunctionExpression(cb))) return false;
    if (cb.parameters.length !== 1 || cb.parameters[0].dotDotDotToken
        || !ts.isIdentifier(cb.parameters[0].name)) {
      return false;
    }
    const paramName = cb.parameters[0].name.text;
    const isFnExpr = ts.isFunctionExpression(cb);
    const cbBaseShadowed = new Set([...curShadowed, paramName]);
    let allSafe = true;
    function verifyBody(n, sh) {
      if (!allSafe || !n || ts.isTypeNode(n)) return;
      let nextSh = sh;
      if (ts.isBlock(n)) {
        const locs = collectLocalDecls(n.statements, vitestAliases, vitestNamespaces);
        if (locs.size > 0) nextSh = new Set([...sh, ...locs]);
      } else if (ts.isArrowFunction(n) || ts.isFunctionExpression(n) || ts.isFunctionDeclaration(n)) {
        const pn = new Set();
        for (const p of n.parameters) collectBindingNames(p.name, pn);
        if (pn.size > 0) nextSh = new Set([...sh, ...pn]);
      }
      if (ts.isIdentifier(n) && !isNonValueIdentPosition(n)) {
        if (isFnExpr && n.text === 'arguments') {
          allSafe = false;
          return;
        }
        if (n.text === paramName) {
          if (!isSafeSpyOnCallArg(skipWrappersUp(n), nextSh)) {
            allSafe = false;
            return;
          }
        }
      }
      ts.forEachChild(n, child => verifyBody(child, nextSh));
    }
    verifyBody(cb.body, cbBaseShadowed);
    return allSafe;
  }

  function isSafeGlobalIdentUse(exprNode, curShadowed) {
    const wrapped = skipWrappersUp(exprNode);
    const p = wrapped.parent;
    if (!p) return false;
    // `globalThis.prop`: if `.prop` is itself a global root or jsdom self-ref
    // (`globalThis.globalThis`, `window.self`, `window.top`, `window.parent`,
    // `window.frames`), keep verifying the outer expression recursively.
    if (ts.isPropertyAccessExpression(p) && p.expression === wrapped) {
      if (GLOBAL_SELF_PROPS.has(p.name.text)) {
        return isSafeGlobalIdentUse(p, curShadowed);
      }
      return true;
    }
    // `const g = globalThis` / `g = globalThis` (tracked in `globalAliasVars`).
    if (ts.isVariableDeclaration(p) && p.initializer === wrapped && ts.isIdentifier(p.name)) return true;
    if (ts.isBinaryExpression(p) && p.operatorToken.kind === ts.SyntaxKind.EqualsToken
        && p.right === wrapped && ts.isIdentifier(unwrapParens(p.left))) return true;
    // `vi.spyOn(globalThis, 'fetch')` — safe literal spy target with unshadowed Vitest `vi`.
    if (isSafeSpyOnCallArg(wrapped, curShadowed)) return true;
    // `[window, document].map((el) => [vi.spyOn(el, 'addEventListener'), ...])`.
    if (ts.isArrayLiteralExpression(p) && isSafeWindowMapSpy(exprNode, p, curShadowed)) {
      return true;
    }
    return false;
  }

  function scanOnlyOnly(node, shadowed, innerShadowed, inNonSuiteFn = false) {
    if (ts.isTypeNode(node)) return;
    let nextShadowed = shadowed;
    let nextInnerShadowed = innerShadowed;
    let nextInNonSuiteFn = inNonSuiteFn;
    if (ts.isBlock(node)) {
      const locals = collectLocalDecls(node.statements, vitestAliases, vitestNamespaces);
      if (locals.size > 0) {
        nextShadowed = new Set([...shadowed, ...locals]);
        nextInnerShadowed = new Set([...innerShadowed, ...locals]);
      }
    } else if (ts.isArrowFunction(node) || ts.isFunctionExpression(node) || ts.isFunctionDeclaration(node)
               || ts.isMethodDeclaration(node) || ts.isGetAccessorDeclaration(node)
               || ts.isSetAccessorDeclaration(node) || ts.isConstructorDeclaration(node)) {
      const pNames = new Set();
      for (const p of node.parameters) collectBindingNames(p.name, pNames);
      if (pNames.size > 0) {
        nextShadowed = new Set([...shadowed, ...pNames]);
        nextInnerShadowed = new Set([...innerShadowed, ...pNames]);
      }
      if (!isSuiteCallbackFn(node, shadowed)) {
        nextInNonSuiteFn = true;
      }
    } else if (ts.isClassDeclaration(node) || ts.isClassExpression(node)
               || ts.isPropertyDeclaration(node) || ts.isClassStaticBlockDeclaration(node)) {
      nextInNonSuiteFn = true;
    }

    if (ts.isIdentifier(node) && !isNonValueIdentPosition(node)) {
      if (BANNED_DYNAMIC_GLOBALS.has(node.text) && !nextShadowed.has(node.text)) {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push(`<banned dynamic ${node.text}>`);
      } else if ((node.text === 'process' && !nextShadowed.has('process')) || processAliasVars.has(node.text)) {
        if (!isSafeProcessIdentUse(node)) {
          hasOnly = true;
          hasEscapedHook = true;
          onlyForms.push('<escaped process object>');
        }
      } else if (vitestNamespaces.has(node.text) && !nextShadowed.has(node.text)) {
        const wrapped = skipWrappersUp(node);
        const p = wrapped.parent;
        if (!(p && ts.isPropertyAccessExpression(p) && p.expression === wrapped)) {
          hasOnly = true;
          onlyForms.push('<escaped vitest namespace>');
        }
      } else if (isGlobalIdent(node, nextShadowed)) {
        if (!isSafeGlobalIdentUse(node, nextShadowed)) {
          hasOnly = true;
          hasEscapedHook = true;
          onlyForms.push('<escaped global object>');
        }
      } else if (!nextShadowed.has(node.text)) {
        const mapped = vitestAliases.has(node.text) ? vitestAliases.get(node.text) : node.text;
        if (ALL_API_ROOTS.has(mapped)) {
          verifyVitestRootUse(node, mapped);
        }
      }
    } else if (ts.isPropertyAccessExpression(node)) {
      const left = unwrapParens(node.expression);
      if (node.name.text === 'stubGlobal' || node.name.text === 'defaultView' || node.name.text === 'constructor') {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push(`<banned .${node.name.text}>`);
      }
      if (node.name.text === 'getBuiltinModule' && !isSafeGetBuiltinModuleProp(node)) {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push('<banned getBuiltinModule>');
      }
      if (BANNED_PROCESS_PROPS.has(node.name.text) && isProcessExpr(left)) {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push(`<banned process.${node.name.text}>`);
      }
      if (node.name.text === 'importActual' || node.name.text === 'importMock') {
        const wrapped = skipWrappersUp(node);
        const call = wrapped.parent;
        const arg0 = (call && ts.isCallExpression(call) && call.expression === wrapped && call.arguments.length >= 1)
          ? unwrapParens(call.arguments[0])
          : null;
        const okMod = Boolean(
          arg0 && (ts.isStringLiteral(arg0) || ts.isNoSubstitutionTemplateLiteral(arg0))
          && (arg0.text.startsWith('./') || arg0.text.startsWith('../') || arg0.text === 'node:crypto')
        );
        if (!okMod) {
          hasOnly = true;
          hasEscapedHook = true;
          onlyForms.push(`<banned ${node.name.text}>`);
        }
      }
      const isNs = ts.isIdentifier(left) && vitestNamespaces.has(left.text) && !nextShadowed.has(left.text);
      const isGlob = isGlobalRootExpr(left, nextShadowed, globalAliasVars);
      if (isGlob && BANNED_DYNAMIC_GLOBALS.has(node.name.text)) {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push(`<banned global.${node.name.text}>`);
      }
      if ((isNs || isGlob) && ALL_API_ROOTS.has(node.name.text)) {
        verifyVitestRootUse(node, node.name.text);
      } else if (node.name.text === 'only') {
        const chain = parseVitestChain(node, nextShadowed, vitestAliases, vitestNamespaces, true, globalAliasVars);
        if (chain && ROOTS.has(chain.rootName)) {
          hasOnly = true;
          onlyForms.push(`${chain.rootName}.${chain.mods.join('.')}`);
        }
      }
    } else if (ts.isElementAccessExpression(node)) {
      const left = unwrapParens(node.expression);
      const arg = unwrapParens(node.argumentExpression);
      const argText = (arg && (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg))) ? arg.text : null;
      if (argText !== null && BANNED_DYN_KEY_STRS.has(argText)) {
        hasOnly = true;
        hasEscapedHook = true;
        onlyForms.push(`<banned [${argText}]>`);
      } else if (argText === null && !(arg && ts.isNumericLiteral(arg))) {
        const wrappedEl = skipWrappersUp(node);
        const isDynCallee = Boolean(wrappedEl.parent && ts.isCallExpression(wrappedEl.parent)
          && wrappedEl.parent.expression === wrappedEl);
        const isSafeNumericIdx = Boolean(arg && (ts.isPostfixUnaryExpression(arg) || ts.isPrefixUnaryExpression(arg)));
        const isSafeHandlerTableCall = Boolean(
          ts.isIdentifier(left) && constHandlerTables.has(left.text)
          && arg && ts.isIdentifier(arg) && !bannedKeyVars.has(arg.text)
        );
        const isBannedKeyVarRef = Boolean(arg && ts.isIdentifier(arg) && bannedKeyVars.has(arg.text));
        const isDynSensitiveRecv = isUnshadowedVitestVi(left, nextShadowed)
          || isProcessExpr(left)
          || (ts.isIdentifier(left) && left.text === 'document' && !nextShadowed.has('document'))
          || (ts.isIdentifier(left) && vitestNamespaces.has(left.text) && !nextShadowed.has(left.text))
          || ts.isArrowFunction(left) || ts.isFunctionExpression(left);
        const isComputedStrKey = Boolean(
          arg && (
            ts.isTemplateExpression(arg)
            || (ts.isBinaryExpression(arg) && arg.operatorToken.kind === ts.SyntaxKind.PlusToken)
          )
        );
        if (isDynSensitiveRecv || isComputedStrKey || isBannedKeyVarRef
            || (isDynCallee && !isSafeNumericIdx && !isSafeHandlerTableCall)) {
          hasOnly = true;
          hasEscapedHook = true;
          onlyForms.push('<banned dynamic element access>');
        }
      }
      const isGlob = isGlobalRootExpr(left, nextShadowed, globalAliasVars);
      if (isGlob) {
        if (argText !== null) {
          if (ROOTS.has(argText) || BANNED_DYNAMIC_GLOBALS.has(argText)) {
            hasOnly = true;
            onlyForms.push(`global[${argText}]`);
          } else if (HOOK_ROOTS.has(argText)) {
            hasEscapedHook = true;
          }
        } else {
          // Dynamic bracket access on globalThis/window/self/global/alias (`g['i'+'t']`): fail closed.
          hasOnly = true;
          onlyForms.push('global[dynamic]');
        }
      }
      const chain = parseVitestChain(node, nextShadowed, vitestAliases, vitestNamespaces, true, globalAliasVars);
      if (chain && ROOTS.has(chain.rootName)) {
        if (chain.mods.includes('only') || chain.mods.includes('[dynamic]')) {
          hasOnly = true;
          onlyForms.push(`${chain.rootName}.${chain.mods.join('.')}`);
        }
      }
    } else if (ts.isCallExpression(node)) {
      // Dynamic `import(...)`: allow ONLY relative `./` / `../` string literals;
      // reject `import('vitest')` or dynamic `import(expr)`.
      if (node.expression.kind === ts.SyntaxKind.ImportKeyword) {
        const arg0 = node.arguments.length >= 1 ? unwrapParens(node.arguments[0]) : null;
        const isSafeRel = Boolean(
          arg0 && (ts.isStringLiteral(arg0) || ts.isNoSubstitutionTemplateLiteral(arg0))
          && (arg0.text.startsWith('./') || arg0.text.startsWith('../'))
        );
        if (!isSafeRel) {
          hasOnly = true;
          hasEscapedHook = true;
          onlyForms.push('import(<vitest/dynamic>)');
        }
      }
      if (!isContinuationOfVitestCall(node)) {
        const chain = parseVitestChain(node.expression, nextShadowed, vitestAliases, vitestNamespaces, true, globalAliasVars);
        if (chain && HOOK_ROOTS.has(chain.rootName) && nextInNonSuiteFn) {
          // Skipping hook registered inside a helper/closure/method/getter that can be
          // invoked across sibling `describe` blocks -> fail closed for the whole file.
          if (chain.usedElementAccess || node.arguments.length < 1
              || node.arguments.some(a => ts.isSpreadElement(a))
              || isHookCallbackSkipping(node.arguments[0], nextInnerShadowed)) {
            hasEscapedHook = true;
          }
        }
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
    ts.forEachChild(node, child => scanOnlyOnly(child, nextShadowed, nextInnerShadowed, nextInNonSuiteFn));
  }

  function stmtContainsAbruptExit(node) {
    if (!node || ts.isTypeNode(node)) return false;
    if (ts.isFunctionLike(node) || ts.isClassLike(node)) return false;
    if (ts.isReturnStatement(node) || ts.isThrowStatement(node)
        || ts.isBreakStatement(node) || ts.isContinueStatement(node)) {
      return true;
    }
    let found = false;
    ts.forEachChild(node, child => {
      if (!found && stmtContainsAbruptExit(child)) found = true;
    });
    return found;
  }

  function stmtContainsReturnOrThrow(node) {
    if (!node || ts.isTypeNode(node)) return false;
    if (ts.isFunctionLike(node) || ts.isClassLike(node)) return false;
    if (ts.isReturnStatement(node) || ts.isThrowStatement(node)) {
      return true;
    }
    let found = false;
    ts.forEachChild(node, child => {
      if (!found && stmtContainsReturnOrThrow(child)) found = true;
    });
    return found;
  }

  function visitCall(callNode, skippedDepth, shadowed, innerShadowed, nonEmptyArrays, nonEmptyObjects) {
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
    const tableValid = !hasEachOrFor || (!arrayProtoMutated && curriedCalls.length > 0 && curriedCalls.every(isProvablyNonEmptyTableArg));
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
        const fnInnerShadowed = pNames.size > 0 ? new Set([...innerShadowed, ...pNames]) : innerShadowed;
        if (ts.isBlock(fnUnwrapped.body)) {
          visitSuiteStatements(fnUnwrapped.body.statements, childDepth, fnShadowed, fnInnerShadowed, nonEmptyArrays, nonEmptyObjects);
        } else {
          const exprHasSkippingHook = hasEscapedHook || blockHasSkippingHook([fnUnwrapped.body], fnShadowed, fnInnerShadowed);
          const exprDepth = exprHasSkippingHook ? childDepth + 1 : childDepth;
          const expr = unwrapParens(fnUnwrapped.body);
          if (expr && ts.isCallExpression(expr) && !isContinuationOfVitestCall(expr)) {
            visitCall(expr, exprDepth, fnShadowed, fnInnerShadowed, nonEmptyArrays, nonEmptyObjects);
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

  function visitStatement(stmt, skippedDepth, shadowed, innerShadowed, nonEmptyArrays, nonEmptyObjects) {
    if (ts.isReturnStatement(stmt) || ts.isThrowStatement(stmt)
        || ts.isBreakStatement(stmt) || ts.isContinueStatement(stmt)) {
      return true;
    }
    if (ts.isIfStatement(stmt) || ts.isTryStatement(stmt) || ts.isSwitchStatement(stmt)
        || ts.isWithStatement(stmt) || ts.isLabeledStatement(stmt)) {
      return stmtContainsAbruptExit(stmt);
    }
    if (ts.isWhileStatement(stmt) || ts.isDoStatement(stmt)
        || ts.isForStatement(stmt) || ts.isForInStatement(stmt)) {
      return stmtContainsReturnOrThrow(stmt);
    }
    if (ts.isExpressionStatement(stmt)) {
      const expr = unwrapParens(stmt.expression);
      if (expr && ts.isCallExpression(expr) && !isContinuationOfVitestCall(expr)) {
        visitCall(expr, skippedDepth, shadowed, innerShadowed, nonEmptyArrays, nonEmptyObjects);
      }
      return false;
    }
    if (ts.isBlock(stmt)) {
      return visitSuiteStatements(stmt.statements, skippedDepth, shadowed, innerShadowed, nonEmptyArrays, nonEmptyObjects);
    }
    if (ts.isForOfStatement(stmt)) {
      if (!isProvablyNonEmptyIterable(stmt.expression, shadowed, nonEmptyArrays, nonEmptyObjects, objectMutated, arrayProtoMutated)) {
        return stmtContainsReturnOrThrow(stmt.statement);
      }
      const loopLocals = new Set();
      if (ts.isVariableDeclarationList(stmt.initializer)) {
        for (const d of stmt.initializer.declarations) collectBindingNames(d.name, loopLocals);
      }
      const nextShadowed = loopLocals.size > 0 ? new Set([...shadowed, ...loopLocals]) : shadowed;
      const nextInnerShadowed = loopLocals.size > 0 ? new Set([...innerShadowed, ...loopLocals]) : innerShadowed;
      visitStatement(stmt.statement, skippedDepth, nextShadowed, nextInnerShadowed, nonEmptyArrays, nonEmptyObjects);
      return stmtContainsReturnOrThrow(stmt.statement);
    }
    return false;
  }

  const mutatedIdents = collectMutatedIdents(sf);

  function visitSuiteStatements(statements, skippedDepth, shadowed, innerShadowed, nonEmptyArrays, nonEmptyObjects, isTopLevel = false) {
    const locals = collectLocalDecls(statements, vitestAliases, vitestNamespaces);
    const nextShadowed = locals.size > 0 ? new Set([...shadowed, ...locals]) : shadowed;
    const nextInnerShadowed = (!isTopLevel && locals.size > 0) ? new Set([...innerShadowed, ...locals]) : innerShadowed;
    const { nonEmptyArrays: nextArrays, nonEmptyObjects: nextObjects } =
      collectNonEmptyConstDecls(statements, nonEmptyArrays, nonEmptyObjects, mutatedIdents);
    const nextDepth = (hasEscapedHook || blockHasSkippingHook(statements, nextShadowed, nextInnerShadowed))
      ? skippedDepth + 1
      : skippedDepth;
    for (const stmt of statements) {
      if (visitStatement(stmt, nextDepth, nextShadowed, nextInnerShadowed, nextArrays, nextObjects)) {
        return true;
      }
    }
    return false;
  }

  // Always scan entire AST for `.only` & escaped Vitest/hook roots (including inside
  // dead/nested functions/blocks), while registering active tests strictly via the
  // positive structural walker.
  scanOnlyOnly(sf, topShadowed, new Set(), false);
  visitSuiteStatements(sf.statements, 0, topShadowed, new Set(), new Set(), new Set(), true);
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
            path_end = match.end("close_bt") if match.group("close_bt") else match.end("path")
            colons = match.group("colons")
            colon_sym = match.group("colon_sym")
            bad_attach = match.group("bad_attach")
            space_sym = match.group("space_sym")
            has_open_bt = bool(match.group("sym_open_bt"))
            has_close_bt = bool(match.group("sym_close_bt"))
            sym_backticked = has_open_bt and has_close_bt
            if bad_attach is not None:
                py_matches.append((match.start(), match.end(), raw_path))
                errors.append(
                    ("malformed_symbol", f"malformed separator after Python path in {match.group(0)!r}")
                )
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                seen_py_pairs.add((raw_path, None))
                continue
            if colons is not None:
                py_matches.append((match.start(), match.end(), raw_path))
                sym, err = _parse_python_symbol(colon_sym or "")
                if err is not None:
                    errors.append(("malformed_symbol", f"malformed symbol syntax in {match.group(0)!r}"))
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                    seen_py_pairs.add((raw_path, None))
                    continue
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                seen_py_pairs.add((raw_path, sym))
            elif space_sym and has_open_bt != has_close_bt:
                # Unbalanced backtick around a symbol token after a Python path: fail closed
                # and leave the trailing text visible to Step 2 rather than advancing past it.
                py_matches.append((match.start(), path_end, raw_path))
                if status_kind == "kept_by":
                    errors.append(
                        ("malformed_citation", f"unbalanced backtick around symbol in {match.group(0)!r}")
                    )
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                seen_py_pairs.add((raw_path, None))
            elif space_sym and (sym_backticked or _is_symbol_token(space_sym)):
                py_matches.append((match.start(), match.end(), raw_path))
                sym, err = _parse_python_symbol(space_sym)
                if err is not None:
                    errors.append(("malformed_symbol", err))
                    citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=None))
                    seen_py_pairs.add((raw_path, None))
                    continue
                citations.append(Citation(lineno, status_kind, "python", raw_path, symbol=sym))
                seen_py_pairs.add((raw_path, sym))
            else:
                # Do NOT advance `end_pos` past an unaccepted `space_sym` token (e.g.
                # `test_damper.py nonexistent`) so Step 2's fail-closed `leftover` check
                # sees and rejects unrecognized trailing words on `kept by:` lines.
                py_matches.append((match.start(), path_end, raw_path))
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
                    if raw_sym not in seen_error_syms:
                        errors.append(
                            (
                                "malformed_citation",
                                f"unrecognized or non-test file token in citation tail: {raw_sym!r}",
                            )
                        )
                        seen_error_syms.add(raw_sym)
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


def _find_matching_backtick_run(text: str, start: int, run_len: int) -> int:
    """CommonMark §6.1: find the next exact backtick run of length `run_len` starting at `start`."""
    n = len(text)
    i = start
    while i < n:
        if text[i] == "`":
            j = i
            while j < n and text[j] == "`":
                j += 1
            if j - i == run_len:
                return i
            i = j
        else:
            i += 1
    return -1


def _has_closing_backtick_in_paragraph(lines: list[str], next_idx: int, run_len: int) -> bool:
    """CommonMark §6.1: True iff a matching backtick run of `run_len` closes before paragraph end."""
    for idx in range(next_idx, len(lines)):
        ln = lines[idx]
        if not ln.strip():
            return False
        if _FENCE_OPEN_RE.match(ln) or _BEGIN_ONLY_RE.match(ln) or _END_ONLY_RE.match(ln):
            return False
        if _find_matching_backtick_run(ln, 0, run_len) != -1:
            return True
    return False


def _mask_inline_code_spans(
    raw: str,
    *,
    open_bt: int = 0,
    lines: list[str] | None = None,
    next_line_idx: int = 0,
) -> str:
    """Replace CommonMark inline backtick code-span contents (single- or multi-line) with spaces."""
    out: list[str] = []
    n = len(raw)
    i = 0
    cur_open = open_bt
    if cur_open > 0:
        close_idx = _find_matching_backtick_run(raw, 0, cur_open)
        if close_idx != -1:
            out.append(" " * (close_idx + cur_open))
            i = close_idx + cur_open
            cur_open = 0
        else:
            return " " * n
    while i < n:
        if raw[i] == "`":
            j = i
            while j < n and raw[j] == "`":
                j += 1
            run_len = j - i
            close_idx = _find_matching_backtick_run(raw, j, run_len)
            if close_idx != -1:
                out.append(" " * (close_idx + run_len - i))
                i = close_idx + run_len
                continue
            if lines is not None and _has_closing_backtick_in_paragraph(lines, next_line_idx, run_len):
                out.append(" " * (n - i))
                return "".join(out)
            out.append(raw[i:j])
            i = j
        else:
            out.append(raw[i])
            i += 1
    return "".join(out)


def _strip_non_verbatim_html_comments(
    raw: str,
    *,
    open_bt: int = 0,
    lines: list[str] | None = None,
    next_line_idx: int = 0,
) -> tuple[str, bool, int]:
    """Strip HTML comments outside CommonMark inline code spans (single- and multi-line).

    Returns `(cleaned_line, opened_multiline_comment, next_open_bt)`. Inline backtick
    code spans such as `` `<!--` `` or multi-line `` `a\\n<!--` `` are preserved
    verbatim and never open HTML comments.
    """
    out: list[str] = []
    n = len(raw)
    i = 0
    cur_open = open_bt
    if cur_open > 0:
        close_idx = _find_matching_backtick_run(raw, 0, cur_open)
        if close_idx != -1:
            out.append(raw[:close_idx + cur_open])
            i = close_idx + cur_open
            cur_open = 0
        else:
            return raw, False, cur_open
    while i < n:
        if raw[i] == "`":
            j = i
            while j < n and raw[j] == "`":
                j += 1
            run_len = j - i
            close_idx = _find_matching_backtick_run(raw, j, run_len)
            if close_idx != -1:
                out.append(raw[i:close_idx + run_len])
                i = close_idx + run_len
                continue
            if lines is not None and _has_closing_backtick_in_paragraph(lines, next_line_idx, run_len):
                out.append(raw[i:])
                return "".join(out), False, run_len
            out.append(raw[i:j])
            i = j
            continue
        if raw.startswith("<!--", i):
            if raw.startswith("<!-->", i):
                i += 5
                continue
            if raw.startswith("<!--->", i):
                i += 6
                continue
            end_idx = raw.find("-->", i + 4)
            if end_idx != -1:
                i = end_idx + 3
                continue
            return "".join(out), True, 0
        out.append(raw[i])
        i += 1
    return "".join(out), False, 0


def parse_product_rulings(markdown_text: str) -> tuple[list[RulingEntry], list[Violation]]:
    """Parse every ruling entry and structural error from `PRODUCT_RULINGS.md`.

    Enforces a strict closed-positive Markdown subset matching real `PRODUCT_RULINGS.md`:
    - Only exact single-line `<!-- BEGIN ... -->` / `<!-- END ... -->` verbatim markers
      are permitted; any other `<!--` or `-->` fails closed with `disallowed_html_comment`
      and NEVER swallows subsequent rulings.
    - Fenced code blocks (```` ``` ```` / `~~~`, bare or inside blockquote/list containers),
      blockquotes (`>`), indented code blocks (4+ leading spaces / tab / list-item 5+ spaces),
      and backslash-escaped `\\<!--`, `\\-->`, or `` \\` `` fail closed immediately without
      entering a line-swallowing state.
    """
    lines = _COMMONMARK_LINE_SPLIT_RE.split(markdown_text)
    rulings: list[RulingEntry] = []
    violations: list[Violation] = []

    in_verbatim = False
    verbatim_start = 0

    current_id: str | None = None
    current_line = 0
    current_statuses: list[tuple[int, str, str]] = []
    current_citations: list[Citation] = []

    # Active multi-line status paragraph buffer (lineno, kind, is_reading, [parts]).
    pending_status: tuple[int, str, bool, list[str]] | None = None
    # Active multi-line CommonMark bold header buffer (start_line, delim, [parts]).
    pending_bold_header: tuple[int, str, list[str]] | None = None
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

        # Blank line ends any active status continuation paragraph or unclosed bold header.
        if not stripped:
            prev_plain_line = None
            pending_bold_header = None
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

        # Closed-positive check 1: reject backslash-escaped `\<!--`, `\-->`, or `` \` ``.
        if _DISALLOWED_MARKDOWN_ESCAPE_RE.search(raw):
            prev_plain_line = None
            pending_bold_header = None
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "disallowed_markdown_escape",
                    "backslash-escaped HTML comment or backtick is disallowed in PRODUCT_RULINGS.md",
                )
            )
            continue

        # Closed-positive check 2: exact single-line `<!-- BEGIN/END ... -->` verbatim markers
        # vs ANY other HTML comment (`<!--` or `-->`), which fails closed immediately and
        # NEVER enters a multi-line comment-swallowing state.
        if "<!--" in raw or "-->" in raw:
            if (
                not raw.startswith(("    ", "\t"))
                and not _DISALLOWED_BLOCKQUOTE_RE.match(raw)
                and not _DISALLOWED_LIST_INDENTED_CODE_RE.match(raw)
                and _ANY_VERBATIM_MARKER_RE.search(raw)
            ):
                pending_bold_header = None
                prev_plain_line = None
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
            pending_bold_header = None
            prev_plain_line = None
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "disallowed_html_comment",
                    "non-verbatim HTML comment marker (`<!--` / `-->`) is disallowed in PRODUCT_RULINGS.md",
                )
            )
            continue

        # Reject invisible format / default-ignorable Unicode chars (including leading tabs).
        if _has_invisible_prefix(raw):
            prev_plain_line = None
            pending_bold_header = None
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

        # Closed-positive check 2b: reject raw HTML tags (`<style>`, `<h2>`, etc.)
        # outside inline backtick code spans (real PRODUCT_RULINGS.md has zero).
        if "<" in raw and _DISALLOWED_RAW_HTML_TAG_RE.search(_mask_inline_code_spans(raw)):
            prev_plain_line = None
            pending_bold_header = None
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "disallowed_html_tag",
                    "raw HTML tags are disallowed in PRODUCT_RULINGS.md",
                )
            )
            continue

        # Closed-positive check 3: reject indented code blocks (4+ spaces or list-item 5+ spaces).
        if raw.startswith("    ") or _DISALLOWED_LIST_INDENTED_CODE_RE.match(raw):
            prev_plain_line = None
            pending_bold_header = None
            _flush_status()
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "disallowed_indented_code",
                    "indented code block line is disallowed in PRODUCT_RULINGS.md",
                )
            )
            continue

        # Closed-positive check 4: reject fenced code blocks (bare or inside blockquote/list),
        # while still permitting a single-line inline backtick span like ```` ```code``` ````.
        fence_match = _DISALLOWED_FENCE_RE.match(raw)
        if fence_match:
            marker, info = fence_match.group("marker"), fence_match.group("info")
            is_single_line_inline_bt = (
                marker[0] == "`"
                and not _DISALLOWED_BLOCKQUOTE_RE.match(raw)
                and marker in info
            )
            if not is_single_line_inline_bt:
                prev_plain_line = None
                pending_bold_header = None
                _flush_status()
                violations.append(
                    Violation(
                        lineno,
                        current_id or "<document>",
                        "disallowed_code_fence",
                        "fenced code blocks are disallowed in PRODUCT_RULINGS.md",
                    )
                )
                continue

        # Closed-positive check 5: reject blockquotes (`>`) while continuing to parse
        # headers/status on the line so any missing status or broken citation is also caught.
        if _DISALLOWED_BLOCKQUOTE_RE.match(raw):
            violations.append(
                Violation(
                    lineno,
                    current_id or "<document>",
                    "disallowed_blockquote",
                    "blockquote lines (`>`) are disallowed in PRODUCT_RULINGS.md",
                )
            )

        # CommonMark Setext heading underline (`===` H1 or `---` H2) following a plain text line.
        setext_match = _SETEXT_UNDERLINE_RE.match(raw)
        if setext_match and prev_plain_line is not None:
            prev_ln, prev_txt = prev_plain_line
            prev_plain_line = None
            pending_bold_header = None
            _flush_ruling()
            if setext_match.group(1)[0] == "-":
                current_id = prev_txt.strip()
                current_line = prev_ln
            continue

        # Top-level category heading (`# ...`) ends any preceding ruling.
        if re.match(r"^[ ]{0,3}#\s+", raw):
            prev_plain_line = None
            pending_bold_header = None
            _flush_ruling()
            continue

        # Continue an open multi-line CommonMark bold header (`**ruling 2\n(2026-12-06)**`).
        if pending_bold_header is not None:
            start_ln, delim, parts = pending_bold_header
            cont_text = re.sub(r"^(?:[ ]{0,3}>[ ]?)+", "", raw).strip()
            close_idx = cont_text.find(delim)
            if close_idx != -1:
                parts.append(cont_text[:close_idx].strip())
                pending_bold_header = None
                prev_plain_line = None
                _flush_ruling()
                current_id = " ".join(p for p in parts if p).strip()
                current_line = start_ln
                continue
            if _match_status_line(raw) is not None or _SUBHEADING_RE.match(raw) or _BOLD_HEADER_RE.match(raw):
                pending_bold_header = None
            else:
                parts.append(cont_text)
                continue

        # Ruling header: bold title line (`**...**`, `__...__`, list-prefixed) or `##`..`######`.
        bold_match = _BOLD_HEADER_RE.match(raw)
        sub_match = _SUBHEADING_RE.match(raw)
        if bold_match or sub_match:
            prev_plain_line = None
            pending_bold_header = None
            _flush_ruling()
            if bold_match:
                current_id = (bold_match.group(1) or bold_match.group(2) or "").strip()
            else:
                current_id = sub_match.group(1).strip()
            current_line = lineno
            continue

        # Potential start of a multi-line CommonMark bold header (`**...` closed on a later line).
        open_bold_match = _BOLD_HEADER_OPEN_RE.match(raw)
        if open_bold_match:
            delim = open_bold_match.group("delim")
            rest = open_bold_match.group("rest").strip()
            if rest and delim not in rest:
                pending_bold_header = (lineno, delim, [rest])
                prev_plain_line = None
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
    "__build_class__",
    "breakpoint",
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
    "__build_class__",
    "breakpoint",
})
_BANNED_DUNDER_ATTRS = frozenset({
    "__setattr__",
    "__delattr__",
    "__getattribute__",
    "__code__",
    "__globals__",
    "__closure__",
    "__func__",
    "__subclasses__",
    "__bases__",
    "__mro__",
    "__class_getitem__",
    "__mro_entries__",
    "__annotate__",
    "__type_params__",
    "__annotations__",
    "f_globals",
    "f_locals",
    "f_builtins",
    "f_back",
    "gi_frame",
    "cr_frame",
    "tb_frame",
})
_BANNED_SYS_ATTRS = frozenset({
    "modules",
    "_getframe",
    "_current_frames",
    "settrace",
    "setprofile",
    "monitoring",
    "meta_path",
    "path_hooks",
    "excepthook",
})
_BANNED_OPERATOR_CALLERS = frozenset({"methodcaller", "attrgetter"})
_BANNED_RUNTIME_NAMES_AND_ATTRS = frozenset({
    "_patch",
    "_patch_dict",
    "_patch_multiple",
    "_Outcome",
    "TestLoader",
    "TestResult",
    "TextTestResult",
    "TestSuite",
    "TextTestRunner",
    "ExitStack",
    "AsyncExitStack",
    "modules",
})
_ALLOWED_PYTHON_IMPORT_ROOTS = frozenset({
    "__future__",
    "abc",
    "argparse",
    "array",
    "ast",
    "asyncio",
    "base64",
    "bisect",
    "calendar",
    "codecs",
    "collections",
    "concurrent",
    "configparser",
    "contextlib",
    "copy",
    "csv",
    "dataclasses",
    "datetime",
    "db",
    "decimal",
    "difflib",
    "email",
    "enum",
    "errno",
    "fastapi",
    "fnmatch",
    "fractions",
    "functools",
    "glob",
    "gzip",
    "hashlib",
    "heapq",
    "hmac",
    "html",
    "http",
    "httpx",
    "importlib",
    "inspect",
    "io",
    "ipaddress",
    "itertools",
    "json",
    "locale",
    "logging",
    "math",
    "mmap",
    "numbers",
    "operator",
    "os",
    "packages",
    "pathlib",
    "platform",
    "pprint",
    "psycopg",
    "pydantic",
    "pytest",
    "queue",
    "random",
    "re",
    "road",
    "sched",
    "secrets",
    "select",
    "selectors",
    "shlex",
    "shutil",
    "signal",
    "socket",
    "sqlite3",
    "ssl",
    "starlette",
    "stat",
    "string",
    "struct",
    "subprocess",
    "sys",
    "tarfile",
    "tempfile",
    "textwrap",
    "threading",
    "time",
    "tomllib",
    "traceback",
    "typing",
    "unicodedata",
    "unittest",
    "urllib",
    "uuid",
    "warnings",
    "weakref",
    "xml",
    "zipfile",
    "zlib",
    "zoneinfo",
})
_SENSITIVE_REEXPORT_NAMES = frozenset({
    "sys",
    "builtins",
    "__builtins__",
    "unittest",
    "importlib",
    "inspect",
    "ctypes",
    "gc",
    "types",
    "pkgutil",
    "pydoc",
    "runpy",
    "bltns",
    "_sys",
    "_types",
})
_BANNED_SENSITIVE_ATTRS = _SENSITIVE_REEXPORT_NAMES | _BANNED_DYNAMIC_NAMES | frozenset({"getattr"})
_ALLOWED_DYNAMIC_IMPORT_ROOTS = frozenset({"packages", "db", "road"})
_PREEXISTING_RUNPY_ALLOWLIST = frozenset({
    ("test_attestation_source.py", "runpy", "run_path"),
})
_CORE_UNITTEST_BINDINGS = frozenset({
    "unittest",
    "TestCase",
    "IsolatedAsyncioTestCase",
})
_DANGEROUS_PATCH_ATTRS = frozenset({
    "_outcome",
    "fail",
    "skipTest",
    "SkipTest",
}) | frozenset(_CLASS_LIFECYCLE_HOOKS) | _DISALLOWED_TESTCASE_OVERRIDES | _BANNED_DUNDER_ATTRS
_ALLOWED_UNITTEST_FROM_NAMES = frozenset({
    "TestCase",
    "IsolatedAsyncioTestCase",
    "mock",
    "skip",
    "expectedFailure",
    "skipIf",
    "skipUnless",
    "SkipTest",
})
_ALLOWED_UNITTEST_MOCK_FROM_NAMES = frozenset({
    "patch",
    "Mock",
    "MagicMock",
    "AsyncMock",
    "NonCallableMock",
    "NonCallableMagicMock",
    "ANY",
    "call",
    "sentinel",
    "DEFAULT",
    "PropertyMock",
    "create_autospec",
    "mock_open",
})
_SAFE_SUPPRESSED_EXCEPTIONS = frozenset({
    "FileNotFoundError",
    "KeyError",
    "ValueError",
    "OSError",
    "PermissionError",
    "ProcessLookupError",
    "TimeoutError",
    "AttributeError",
    "IndexError",
    "StopIteration",
    "TypeError",
    "ZeroDivisionError",
    "LookupError",
})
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
    frozenset({
        "skipTest",
        "SkipTest",
        "skip",
        "skipIf",
        "skipif",
        "skipUnless",
        "expectedFailure",
        "xfail",
        "_outcome",
        "__dict__",
    })
    | _DISALLOWED_TESTCASE_OVERRIDES
    | _BANNED_RUNTIME_NAMES_AND_ATTRS
)
# Verified across all real cited Python test files in `PRODUCT_RULINGS.md`:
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
        "test_overlay_release_part2.py",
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


def _collect_whole_ast_refs(
    fn_node: ast.FunctionDef | ast.AsyncFunctionDef,
) -> tuple[frozenset[tuple[str | None, str]], frozenset[str]]:
    """Walk the ENTIRE AST of `fn_node.body` (including nested `def`/`lambda`) to collect all references.

    Returns:
      - `attr_refs`: `(owner_or_none, attr_name)` for EVERY attribute read/call (`self._mute`,
        `this._mute`, `me._mute`, `super()._mute`, `T._mute`, `fn = self._mute`).
      - `bare_refs`: EVERY `ast.Name` load (catches direct calls `_skip()` AND first-class
        aliases `fn = _skip; fn()`).
    """
    first_param: str | None = None
    roots: list[ast.AST]
    if isinstance(fn_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        if fn_node.args.posonlyargs:
            first_param = fn_node.args.posonlyargs[0].arg
        elif fn_node.args.args:
            first_param = fn_node.args.args[0].arg
        roots = list(fn_node.body)
    else:
        roots = [fn_node]

    attr_refs: set[tuple[str | None, str]] = set()
    bare_refs: set[str] = set()
    for stmt in roots:
        for node in ast.walk(stmt):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                bare_refs.add(node.id)
            elif isinstance(node, ast.Attribute):
                owner = node.value
                if isinstance(owner, ast.Name):
                    if owner.id in ("self", "cls") or (first_param is not None and owner.id == first_param):
                        attr_refs.add((None, node.attr))
                    else:
                        attr_refs.add((owner.id, node.attr))
                else:
                    attr_refs.add((None, node.attr))
    return frozenset(attr_refs), frozenset(bare_refs)


def _is_allowed_getattr_call(
    node: ast.Call,
    file_name: str,
    qualname: str,
    aliases: _SkipAliases,
) -> bool:
    """Closed positive allowlist for `getattr(...)` calls."""
    if len(node.args) < 2 or node.keywords:
        return False
    attr_arg = node.args[1]
    if isinstance(attr_arg, ast.Constant) and isinstance(attr_arg.value, str):
        val = attr_arg.value
        if val.startswith("__"):
            return False
        if (
            val in _FORBIDDEN_GETATTR_LITERALS
            or val in _BANNED_DUNDER_ATTRS
            or val in _BANNED_SYS_ATTRS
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


def _is_allowed_dict_attr(
    node: ast.Attribute,
    parent: ast.AST | None,
    grandparent: ast.AST | None,
    *,
    assigned_names: frozenset[str],
    imported_json_aliases: frozenset[str],
    class_names: set[str],
    sensitive_roots: frozenset[str],
) -> bool:
    """Closed positive allowlist for `.__dict__` attribute reads.

    Permits ONLY the 4 exact read-only/safe patterns present in repo tests:
    1. Read-only membership test (`"<const>" in expr.__dict__` / `not in expr.__dict__`)
       on a non-sensitive root.
    2. `json.dumps(expr.__dict__, ...)` ONLY when `json` is an imported, unshadowed
       top-level stdlib `json` module and `expr` is not a sensitive/test/self/cls root.
    3. Read-only subscript `<mod>.<Class>.__dict__["setUpClass" | "tearDownClass"]`
       on an external module attribute (never `unittest`/`builtins`/`sys`/`self`/`cls`).
    4. `self.__dict__.setdefault("<safe_const>", [])` on a non-test/non-dunder/non-`_outcome`
       constant string key with an empty literal list `[]` default.
    Every other `.__dict__` access fails closed.
    """
    root_nm = _root_name_of_expr(node)
    if (
        isinstance(parent, ast.Compare)
        and node in parent.comparators
        and all(isinstance(op, (ast.In, ast.NotIn)) for op in parent.ops)
        and root_nm not in sensitive_roots
    ):
        return True
    if (
        isinstance(parent, ast.Call)
        and isinstance(parent.func, ast.Attribute)
        and parent.func.attr == "dumps"
        and isinstance(parent.func.value, ast.Name)
        and parent.func.value.id in imported_json_aliases
        and parent.func.value.id not in assigned_names
        and node in parent.args
        and root_nm not in (sensitive_roots | class_names | {"self", "cls"})
    ):
        return True
    if (
        isinstance(parent, ast.Subscript)
        and parent.value is node
        and isinstance(parent.ctx, ast.Load)
        and isinstance(parent.slice, ast.Constant)
        and isinstance(parent.slice.value, str)
        and parent.slice.value in ("setUpClass", "tearDownClass")
        and isinstance(node.value, ast.Attribute)
        and root_nm not in (sensitive_roots | class_names | {"self", "cls"})
    ):
        return True
    if (
        isinstance(parent, ast.Attribute)
        and parent.value is node
        and parent.attr == "setdefault"
        and isinstance(grandparent, ast.Call)
        and grandparent.func is parent
        and isinstance(node.value, ast.Name)
        and node.value.id == "self"
        and len(grandparent.args) == 2
        and isinstance(grandparent.args[0], ast.Constant)
        and isinstance(grandparent.args[0].value, str)
        and isinstance(grandparent.args[1], ast.List)
        and len(grandparent.args[1].elts) == 0
    ):
        key = grandparent.args[0].value
        if (
            not key.startswith(("__unittest", "test_", "__"))
            and key not in _DANGEROUS_PATCH_ATTRS
        ):
            return True
    return False


def _is_preexisting_rideback_silence_stmt(item: ast.stmt, file_name: str) -> bool:
    """Exact AST pin for the single pre-existing `locals().update(dict.fromkeys(...))` in `test_verification.py`."""
    if file_name != "test_verification.py" or not isinstance(item, ast.Expr):
        return False
    call = item.value
    if not (
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Attribute)
        and call.func.attr == "update"
        and isinstance(call.func.value, ast.Call)
        and isinstance(call.func.value.func, ast.Name)
        and call.func.value.func.id == "locals"
        and not call.func.value.args
        and not call.func.value.keywords
        and len(call.args) == 1
        and not call.keywords
    ):
        return False
    inner = call.args[0]
    if not (
        isinstance(inner, ast.Call)
        and isinstance(inner.func, ast.Attribute)
        and inner.func.attr == "fromkeys"
        and isinstance(inner.func.value, ast.Name)
        and inner.func.value.id == "dict"
        and len(inner.args) == 1
        and not inner.keywords
        and isinstance(inner.args[0], ast.GeneratorExp)
    ):
        return False
    gen = inner.args[0]
    if len(gen.generators) != 1 or not isinstance(gen.elt, ast.Name):
        return False
    comp = gen.generators[0]
    return (
        isinstance(comp.target, ast.Name)
        and comp.target.id == gen.elt.id
        and isinstance(comp.iter, ast.Call)
        and isinstance(comp.iter.func, ast.Name)
        and comp.iter.func.id == "vars"
        and len(comp.iter.args) == 1
        and isinstance(comp.iter.args[0], ast.Name)
        and not comp.iter.keywords
        and len(comp.ifs) == 1
        and isinstance(comp.ifs[0], ast.Call)
        and isinstance(comp.ifs[0].func, ast.Attribute)
        and comp.ifs[0].func.attr == "startswith"
        and isinstance(comp.ifs[0].func.value, ast.Name)
        and comp.ifs[0].func.value.id == gen.elt.id
        and len(comp.ifs[0].args) == 1
        and isinstance(comp.ifs[0].args[0], ast.Constant)
        and comp.ifs[0].args[0].value == "test_"
        and not comp.ifs[0].keywords
    )


def _contains_named_expr_outside_funcs(node: ast.AST) -> bool:
    """True if `node` contains an `ast.NamedExpr` (`:=`) outside nested function/lambda bodies."""
    stack: list[ast.AST] = [node]
    while stack:
        cur = stack.pop()
        if isinstance(cur, ast.NamedExpr):
            return True
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        stack.extend(ast.iter_child_nodes(cur))
    return False


def _is_dangerous_patch_attr_name(val: str) -> bool:
    return val.startswith(("__unittest", "test_", "__")) or val in _DANGEROUS_PATCH_ATTRS


def _call_pos_or_kw_arg(node: ast.Call, pos: int, kw_name: str) -> ast.expr | None:
    if len(node.args) > pos:
        return node.args[pos]
    for kw in node.keywords:
        if kw.arg == kw_name:
            return kw.value
    return None


def _subtree_has_forbidden_skip_or_reflection(
    roots: list[ast.AST],
    *,
    aliases: _SkipAliases,
    sys_mod_aliases: frozenset[str],
    banned_sys_aliases: frozenset[str],
    builtins_mod_aliases: frozenset[str],
    banned_dynamic_aliases: frozenset[str],
    getattr_aliases: frozenset[str],
    mock_patch_aliases: frozenset[str],
    imported_patch_aliases: frozenset[str],
    mock_mod_aliases: frozenset[str],
    operator_caller_aliases: frozenset[str],
    suppress_aliases: frozenset[str],
    imported_suppress_aliases: frozenset[str],
    contextlib_mod_aliases: frozenset[str],
    importlib_mod_aliases: frozenset[str],
    inspect_mod_aliases: frozenset[str],
    imported_sensitive_mods: frozenset[str],
    imported_json_aliases: frozenset[str],
    imported_app_mods: frozenset[str],
    assigned_names: frozenset[str],
    file_name: str,
    qualname: str,
    class_names: set[str],
    include_skip_markers: bool = True,
    first_param_name: str | None = None,
) -> bool:
    """Closed positive whole-AST scanner (descends into nested `def`, `lambda`, `class`, comprehensions).

    Fails closed on ANY:
    - `__unittest*` or `_outcome` attribute, name, or string literal (at any hop depth)
    - `skipTest`, `SkipTest`, `unittest.skip*`, `pytest.skip`, `expectedFailure`, `xfail`
    - banned reflection/mutation/code-exec names, `from builtins import ...` aliases,
      `sys.*` frame/module introspection (`modules`, `_getframe`, etc.), dunder escapes
      (`__code__`, `__globals__`, `__subclasses__`, `__annotations__`, `__type_params__`,
      `f_globals`, etc.), `unittest` runtime classes (`TestLoader`/`TestResult`/
      `TestSuite`/`TextTestRunner`/`_patch`), `ExitStack`/`AsyncExitStack`, non-allowlisted
      `importlib.*` / `inspect.*` accesses, non-allowlisted `.__dict__` reads/aliases/
      mutations, and bare aliasing of sensitive modules
    - non-allowlisted `getattr(...)` calls (any dynamic `getattr` or dunder/forbidden literal)
    - `unittest.mock.patch` / `patch.object` / `patch.multiple` / `patch.dict` (positional OR
      keyword args) targeting `unittest`, `TestCase`, `self`, `cls`, file classes, `__dict__`,
      or dynamic expressions
    - `contextlib.suppress` whose arguments are not known unshadowed benign stdlib exceptions
    """
    all_skip_names = (
        aliases.skiptest
        | aliases.skip
        | aliases.expected_failure
        | aliases.xfail
        | aliases.skip_if
        | aliases.skip_unless
    )
    sensitive_roots = (
        aliases.unittest_mods
        | aliases.pytest_mods
        | sys_mod_aliases
        | builtins_mod_aliases
        | importlib_mod_aliases
        | inspect_mod_aliases
    )
    # Propagate local aliases of `self`, `cls`, first method param, test classes,
    # and sensitive modules (`c = cls`, `me = self`, `(c := cls)`) to a fixed point
    # so `patch.object(c, ...)` / `patch.multiple(c, ...)` fail closed.
    tainted_patch_targets: set[str] = (
        {"self", "cls", "TestCase", "IsolatedAsyncioTestCase"}
        | set(class_names)
        | set(sensitive_roots)
    )
    if first_param_name:
        tainted_patch_targets.add(first_param_name)
    local_alias_pairs: list[tuple[list[str], set[str]]] = []
    for root in roots:
        for sub in ast.walk(root):
            if isinstance(sub, ast.Assign):
                rhs_ids = {n.id for n in ast.walk(sub.value) if isinstance(n, ast.Name)}
                if rhs_ids:
                    for t in sub.targets:
                        lhs_ids, _, _ = _extract_target_names_and_attrs(t)
                        if lhs_ids:
                            local_alias_pairs.append((lhs_ids, rhs_ids))
            elif isinstance(sub, ast.AnnAssign) and sub.value is not None:
                rhs_ids = {n.id for n in ast.walk(sub.value) if isinstance(n, ast.Name)}
                lhs_ids, _, _ = _extract_target_names_and_attrs(sub.target)
                if lhs_ids and rhs_ids:
                    local_alias_pairs.append((lhs_ids, rhs_ids))
            elif isinstance(sub, ast.NamedExpr):
                rhs_ids = {n.id for n in ast.walk(sub.value) if isinstance(n, ast.Name)}
                if rhs_ids:
                    local_alias_pairs.append(([sub.target.id], rhs_ids))
            elif isinstance(sub, (ast.For, ast.AsyncFor)):
                rhs_ids = {n.id for n in ast.walk(sub.iter) if isinstance(n, ast.Name)}
                lhs_ids, _, _ = _extract_target_names_and_attrs(sub.target)
                if lhs_ids and rhs_ids:
                    local_alias_pairs.append((lhs_ids, rhs_ids))
            elif isinstance(sub, (ast.With, ast.AsyncWith)):
                for item in sub.items:
                    if item.optional_vars is not None:
                        rhs_ids = {n.id for n in ast.walk(item.context_expr) if isinstance(n, ast.Name)}
                        lhs_ids, _, _ = _extract_target_names_and_attrs(item.optional_vars)
                        if lhs_ids and rhs_ids:
                            local_alias_pairs.append((lhs_ids, rhs_ids))
            elif isinstance(sub, ast.comprehension):
                rhs_ids = {n.id for n in ast.walk(sub.iter) if isinstance(n, ast.Name)}
                lhs_ids, _, _ = _extract_target_names_and_attrs(sub.target)
                if lhs_ids and rhs_ids:
                    local_alias_pairs.append((lhs_ids, rhs_ids))
            elif isinstance(sub, ast.Match):
                rhs_ids = {n.id for n in ast.walk(sub.subject) if isinstance(n, ast.Name)}
                if rhs_ids:
                    match_names: list[str] = []
                    for case in sub.cases:
                        for pn in ast.walk(case.pattern):
                            if isinstance(pn, (ast.MatchAs, ast.MatchStar)) and pn.name:
                                match_names.append(pn.name)
                            elif isinstance(pn, ast.MatchMapping) and pn.rest:
                                match_names.append(pn.rest)
                    if match_names:
                        local_alias_pairs.append((match_names, rhs_ids))
            elif isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                pos_all = list(sub.args.posonlyargs) + list(sub.args.args)
                if sub.args.defaults:
                    for arg_node, def_expr in zip(pos_all[-len(sub.args.defaults):], sub.args.defaults):
                        rhs_ids = {n.id for n in ast.walk(def_expr) if isinstance(n, ast.Name)}
                        if rhs_ids:
                            local_alias_pairs.append(([arg_node.arg], rhs_ids))
                for arg_node, def_expr in zip(sub.args.kwonlyargs, sub.args.kw_defaults):
                    if def_expr is not None:
                        rhs_ids = {n.id for n in ast.walk(def_expr) if isinstance(n, ast.Name)}
                        if rhs_ids:
                            local_alias_pairs.append(([arg_node.arg], rhs_ids))
    patch_alias_changed = True
    while patch_alias_changed:
        patch_alias_changed = False
        for lhs_ids, rhs_ids in local_alias_pairs:
            if rhs_ids & tainted_patch_targets:
                for nm in lhs_ids:
                    if nm not in tainted_patch_targets:
                        tainted_patch_targets.add(nm)
                        patch_alias_changed = True

    for root in roots:
        stack: list[tuple[ast.AST, ast.AST | None, ast.AST | None]] = [(root, None, None)]
        while stack:
            node, parent, grandparent = stack.pop()
            for child in ast.iter_child_nodes(node):
                stack.append((child, node, parent))

            if isinstance(node, ast.Global):
                if any(
                    nm in (class_names | {"load_tests"} | _CORE_UNITTEST_BINDINGS | sensitive_roots)
                    for nm in node.names
                ):
                    return True
            elif isinstance(node, ast.Attribute):
                attr = node.attr
                if attr.startswith("__unittest") or attr == "_outcome":
                    return True
                if include_skip_markers and (attr == "skipTest" or attr in aliases.skiptest):
                    return True
                if (
                    attr in _BANNED_DUNDER_ATTRS
                    or attr in _BANNED_OPERATOR_CALLERS
                    or attr in _BANNED_RUNTIME_NAMES_AND_ATTRS
                    or attr in _BANNED_SENSITIVE_ATTRS
                ):
                    return True
                if attr == "compile":
                    if not (
                        isinstance(node.value, ast.Name)
                        and node.value.id == "re"
                        and "re" not in assigned_names
                    ):
                        return True
                if attr == "__dict__":
                    if not _is_allowed_dict_attr(
                        node,
                        parent,
                        grandparent,
                        assigned_names=assigned_names,
                        imported_json_aliases=imported_json_aliases,
                        class_names=class_names,
                        sensitive_roots=sensitive_roots,
                    ):
                        return True
                if attr in _BANNED_SYS_ATTRS and isinstance(node.value, ast.Name) and node.value.id in sys_mod_aliases:
                    return True
                if isinstance(node.value, ast.Name) and node.value.id in importlib_mod_aliases:
                    # Closed positive allowlist: allow ONLY direct `importlib.import_module(...)`.
                    if not (attr == "import_module" and isinstance(parent, ast.Call) and parent.func is node):
                        return True
                if isinstance(node.value, ast.Name) and node.value.id in inspect_mod_aliases:
                    # Closed positive allowlist: allow ONLY direct `inspect.getsource(...)` / `inspect.signature(...)`.
                    if not (attr in ("getsource", "signature") and isinstance(parent, ast.Call) and parent.func is node):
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
                if attr == "suppress" and isinstance(node.value, ast.Name) and node.value.id in contextlib_mod_aliases:
                    if not (isinstance(parent, ast.Call) and parent.func is node):
                        return True
                if attr == "patch" and isinstance(node.value, ast.Name) and node.value.id in (mock_mod_aliases | aliases.unittest_mods):
                    direct_call = isinstance(parent, ast.Call) and parent.func is node
                    direct_subcall = (
                        isinstance(parent, ast.Attribute)
                        and parent.value is node
                        and parent.attr in ("object", "dict", "multiple")
                        and isinstance(grandparent, ast.Call)
                        and grandparent.func is parent
                    )
                    if not (direct_call or direct_subcall):
                        return True
                if isinstance(node.ctx, (ast.Store, ast.Del)):
                    root_nm = _root_name_of_expr(node)
                    if root_nm in (
                        aliases.unittest_mods
                        | aliases.pytest_mods
                        | sys_mod_aliases
                        | builtins_mod_aliases
                        | importlib_mod_aliases
                        | inspect_mod_aliases
                    ):
                        return True
                    if (
                        attr in _DISALLOWED_TESTCASE_OVERRIDES
                        or attr.startswith("test_")
                        or attr in _CLASS_LIFECYCLE_HOOKS
                    ):
                        return True
            elif isinstance(node, ast.Name):
                ident = node.id
                if ident.startswith("__unittest"):
                    return True
                if include_skip_markers and ident in all_skip_names:
                    return True
                if (
                    ident in banned_dynamic_aliases
                    or ident in banned_sys_aliases
                    or ident in operator_caller_aliases
                    or ident in _BANNED_RUNTIME_NAMES_AND_ATTRS
                ):
                    return True
                if isinstance(node.ctx, ast.Load):
                    if ident in imported_sensitive_mods:
                        if not (isinstance(parent, ast.Attribute) and parent.value is node):
                            return True
                    if ident in getattr_aliases:
                        if not (isinstance(parent, ast.Call) and parent.func is node):
                            return True
                    if ident in imported_suppress_aliases:
                        if not (isinstance(parent, ast.Call) and parent.func is node):
                            return True
                    if ident in imported_patch_aliases:
                        direct_call = isinstance(parent, ast.Call) and parent.func is node
                        direct_subcall = (
                            isinstance(parent, ast.Attribute)
                            and parent.value is node
                            and parent.attr in ("object", "dict", "multiple")
                            and isinstance(grandparent, ast.Call)
                            and grandparent.func is parent
                        )
                        if not (direct_call or direct_subcall):
                            return True
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                val = node.value
                if "__unittest" in val or val in _FORBIDDEN_STRING_LITERALS:
                    return True
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    fn = node.func.id
                    if fn in banned_dynamic_aliases or fn == "compile":
                        return True
                    if fn in getattr_aliases:
                        if not _is_allowed_getattr_call(node, file_name, qualname, aliases):
                            return True
                    if fn == "import_module":
                        arg0 = _call_pos_or_kw_arg(node, 0, "name")
                        if not (
                            len(node.args) == 1
                            and not node.keywords
                            and isinstance(arg0, ast.Constant)
                            and isinstance(arg0.value, str)
                            and arg0.value.split(".", 1)[0] in _ALLOWED_DYNAMIC_IMPORT_ROOTS
                            and not arg0.value.startswith("packages.spine.tests")
                        ):
                            return True
                elif isinstance(node.func, ast.Attribute):
                    if node.func.attr in _BANNED_DUNDER_ATTRS or node.func.attr in _BANNED_ATTR_CALLS:
                        return True
                    if node.func.attr == "compile":
                        if not (
                            isinstance(node.func.value, ast.Name)
                            and node.func.value.id == "re"
                            and "re" not in assigned_names
                        ):
                            return True
                    if node.func.attr == "getattr":
                        if not _is_allowed_getattr_call(node, file_name, qualname, aliases):
                            return True
                    if node.func.attr == "import_module":
                        arg0 = _call_pos_or_kw_arg(node, 0, "name")
                        if not (
                            len(node.args) == 1
                            and not node.keywords
                            and isinstance(arg0, ast.Constant)
                            and isinstance(arg0.value, str)
                            and arg0.value.split(".", 1)[0] in _ALLOWED_DYNAMIC_IMPORT_ROOTS
                            and not arg0.value.startswith("packages.spine.tests")
                        ):
                            return True
                callee_dotted = _dotted_name(node.func)
                if callee_dotted:
                    # Closed positive allowlist for `contextlib.suppress` (or any `.suppress(...)` call):
                    # permit ONLY known benign unshadowed stdlib exception names (rejects `E = AssertionError`,
                    # `AssertionError`, `Exception`, `BaseException`, `self.failureException`, and dynamic args).
                    is_suppress = (
                        (isinstance(node.func, ast.Name) and node.func.id in suppress_aliases)
                        or (isinstance(node.func, ast.Attribute) and node.func.attr == "suppress")
                    )
                    if is_suppress:
                        for arg in node.args:
                            if not isinstance(arg, ast.Name):
                                return True
                            if arg.id not in _SAFE_SUPPRESSED_EXCEPTIONS or arg.id in assigned_names:
                                return True

                    parts = callee_dotted.split(".")
                    is_patch_object = (
                        (len(parts) >= 2 and parts[-1] == "object" and (parts[-2] in mock_patch_aliases or parts[-2] == "patch"))
                        or (len(parts) >= 3 and parts[-1] == "object" and parts[-2] == "patch" and parts[0] in (mock_mod_aliases | aliases.unittest_mods))
                    )
                    is_patch_multiple = (
                        (len(parts) >= 2 and parts[-1] == "multiple" and (parts[-2] in mock_patch_aliases or parts[-2] == "patch"))
                        or (len(parts) >= 3 and parts[-1] == "multiple" and parts[-2] == "patch" and parts[0] in (mock_mod_aliases | aliases.unittest_mods))
                    )
                    is_patch_dict = (
                        (len(parts) >= 2 and parts[-1] == "dict" and (parts[-2] in mock_patch_aliases or parts[-2] == "patch"))
                        or (len(parts) >= 3 and parts[-1] == "dict" and parts[-2] == "patch" and parts[0] in (mock_mod_aliases | aliases.unittest_mods))
                    )
                    is_patch_call = (
                        (len(parts) == 1 and parts[0] in mock_patch_aliases)
                        or (len(parts) >= 2 and parts[-1] == "patch" and parts[0] in (mock_mod_aliases | aliases.unittest_mods))
                    )
                    if is_patch_object or is_patch_multiple:
                        if any(kw.arg is None for kw in node.keywords):
                            return True
                        t0 = _call_pos_or_kw_arg(node, 0, "target")
                        if t0 is None:
                            return True
                        t0_name = _dotted_name(t0)
                        if t0_name is None:
                            return True
                        t0_parts = t0_name.split(".")
                        if (
                            t0_name in tainted_patch_targets
                            or t0_parts[0] in (sensitive_roots | class_names)
                            or any(p in class_names for p in t0_parts)
                        ):
                            return True
                        if is_patch_object:
                            attr_arg = _call_pos_or_kw_arg(node, 1, "attribute")
                            if isinstance(attr_arg, ast.Constant) and isinstance(attr_arg.value, str):
                                if _is_dangerous_patch_attr_name(attr_arg.value):
                                    return True
                            else:
                                # Non-constant `patch.object` attribute name fails closed
                                # unless targeting an unshadowed imported project module
                                # (`packages.*`/`db.*`/`road.*`, e.g. `send_mod`).
                                if not (
                                    isinstance(t0, ast.Name)
                                    and t0.id in imported_app_mods
                                    and t0.id not in assigned_names
                                ):
                                    return True
                        else:
                            # `patch.multiple`: reject any dangerous keyword attr name.
                            for kw in node.keywords:
                                if kw.arg is not None and _is_dangerous_patch_attr_name(kw.arg):
                                    return True
                    elif is_patch_dict:
                        if any(kw.arg is None for kw in node.keywords):
                            return True
                        t0 = _call_pos_or_kw_arg(node, 0, "in_dict")
                        if t0 is None:
                            return True
                        if isinstance(t0, ast.Constant) and isinstance(t0.value, str):
                            s = t0.value
                            if (
                                "__dict__" in s
                                or s.startswith(("unittest", "__main__", "builtins", "sys"))
                                or any(f".{c}." in f".{s}." for c in class_names)
                            ):
                                return True
                        else:
                            t0_name = _dotted_name(t0)
                            if t0_name is None:
                                return True
                            t0_parts = t0_name.split(".")
                            if (
                                "__dict__" in t0_parts
                                or t0_name in tainted_patch_targets
                                or t0_parts[0] in (sensitive_roots | class_names)
                                or any(p in class_names for p in t0_parts)
                            ):
                                return True
                    elif is_patch_call:
                        if any(kw.arg is None for kw in node.keywords):
                            return True
                        t0 = _call_pos_or_kw_arg(node, 0, "target")
                        if isinstance(t0, ast.Constant) and isinstance(t0.value, str):
                            s = t0.value
                            if s.startswith(("unittest", "__main__", "builtins", "sys")) or any(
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
    mro_by_class: dict[str, tuple[str, ...]]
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

    # Populate unittest/TestCase aliases STRICTLY from real imports (never pre-seed
    # `unittest`/`TestCase`/`IsolatedAsyncioTestCase` without verifying the import),
    # and fail closed if any module-level statement shadows or rebinds them.
    unittest_mod_aliases: set[str] = set()
    pytest_mod_aliases: set[str] = {"pytest"}
    sys_mod_aliases: set[str] = {"sys"}
    banned_sys_aliases: set[str] = set()
    builtins_mod_aliases: set[str] = {"builtins", "__builtins__"}
    banned_dynamic_aliases: set[str] = set(_BANNED_DYNAMIC_NAMES)
    getattr_aliases: set[str] = {"getattr"}
    mock_patch_aliases: set[str] = {"patch"}
    imported_patch_aliases: set[str] = set()
    mock_mod_aliases: set[str] = {"mock"}
    operator_caller_aliases: set[str] = {"methodcaller", "attrgetter"}
    suppress_aliases: set[str] = {"suppress"}
    imported_suppress_aliases: set[str] = set()
    contextlib_mod_aliases: set[str] = {"contextlib"}
    importlib_mod_aliases: set[str] = set()
    inspect_mod_aliases: set[str] = set()
    imported_sensitive_mods: set[str] = {"__builtins__"}
    imported_json_aliases: set[str] = set()
    imported_app_mods: set[str] = set()
    direct_testcase_names: set[str] = set()
    direct_async_testcase_names: set[str] = set()
    skip_names: set[str] = {"skip"}
    expected_failure_names: set[str] = {"expectedFailure"}
    xfail_names: set[str] = {"xfail"}
    skip_if_names: set[str] = {"skipIf", "skipif"}
    skip_unless_names: set[str] = {"skipUnless"}
    skiptest_names: set[str] = {"SkipTest"}
    banned_import_taint = False
    has_any_load_tests_binding = False

    _SENSITIVE_STAR_MODULES = frozenset({
        "builtins",
        "sys",
        "unittest",
        "unittest.case",
        "unittest.async_case",
        "unittest.mock",
        "pytest",
        "operator",
        "contextlib",
        "importlib",
        "inspect",
        "gc",
        "ctypes",
        "types",
    })

    assigned_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            assigned_names.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            assigned_names.add(node.name)
        elif isinstance(node, ast.arg):
            assigned_names.add(node.arg)
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".", 1)[0]
                local = alias.asname or root_pkg
                if local == "load_tests":
                    has_any_load_tests_binding = True
                if root_pkg not in _ALLOWED_PYTHON_IMPORT_ROOTS:
                    banned_import_taint = True
                elif alias.name == "importlib":
                    importlib_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif root_pkg == "importlib":
                    banned_import_taint = True
                elif alias.name == "inspect":
                    inspect_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif root_pkg == "inspect":
                    banned_import_taint = True
                elif alias.name == "unittest":
                    unittest_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif alias.name == "unittest.mock":
                    mock_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif root_pkg == "unittest":
                    banned_import_taint = True
                elif alias.name == "pytest":
                    pytest_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif alias.name == "sys":
                    sys_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif alias.name == "contextlib":
                    contextlib_mod_aliases.add(local)
                    imported_sensitive_mods.add(local)
                elif alias.name == "operator":
                    imported_sensitive_mods.add(local)
                elif alias.name == "json":
                    imported_json_aliases.add(local)
                elif root_pkg in ("packages", "db", "road") and not alias.name.startswith("packages.spine.tests"):
                    imported_app_mods.add(local)
                # Shadowing core unittest names with a non-unittest import fails closed.
                if local in _CORE_UNITTEST_BINDINGS and root_pkg != "unittest":
                    banned_import_taint = True
        elif isinstance(node, ast.ImportFrom):
            mod_name = node.module or ""
            root_pkg = mod_name.split(".", 1)[0]
            if node.level > 0:
                banned_import_taint = True
            for alias in node.names:
                local = alias.asname or alias.name
                if local == "load_tests":
                    has_any_load_tests_binding = True
                if alias.name in _SENSITIVE_REEXPORT_NAMES and (file_name, mod_name, alias.name) not in _PREEXISTING_RUNPY_ALLOWLIST:
                    banned_import_taint = True
                if local in _CORE_UNITTEST_BINDINGS and mod_name != "unittest":
                    banned_import_taint = True
                if local == "json" and mod_name != "json":
                    assigned_names.add(local)
            if root_pkg not in _ALLOWED_PYTHON_IMPORT_ROOTS:
                if not all((file_name, mod_name, a.name) in _PREEXISTING_RUNPY_ALLOWLIST for a in node.names):
                    banned_import_taint = True
            if root_pkg in ("importlib", "inspect"):
                banned_import_taint = True
            if any(a.name == "*" for a in node.names):
                banned_import_taint = True
            if mod_name == "unittest":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name not in _ALLOWED_UNITTEST_FROM_NAMES:
                        banned_import_taint = True
                    elif alias.name == "TestCase":
                        direct_testcase_names.add(local)
                    elif alias.name == "IsolatedAsyncioTestCase":
                        direct_async_testcase_names.add(local)
                    elif alias.name == "skip":
                        skip_names.add(local)
                    elif alias.name == "expectedFailure":
                        expected_failure_names.add(local)
                    elif alias.name == "skipIf":
                        skip_if_names.add(local)
                    elif alias.name == "skipUnless":
                        skip_unless_names.add(local)
                    elif alias.name == "SkipTest":
                        skiptest_names.add(local)
                    elif alias.name == "mock":
                        mock_mod_aliases.add(local)
                        imported_sensitive_mods.add(local)
            elif mod_name == "unittest.mock":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name not in _ALLOWED_UNITTEST_MOCK_FROM_NAMES:
                        banned_import_taint = True
                    elif alias.name == "patch":
                        mock_patch_aliases.add(local)
                        imported_patch_aliases.add(local)
            elif mod_name.startswith("unittest."):
                banned_import_taint = True
            elif mod_name == "pytest":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name in _BANNED_RUNTIME_NAMES_AND_ATTRS:
                        banned_import_taint = True
                    elif alias.name == "skip":
                        skip_names.add(local)
                    elif alias.name == "xfail":
                        xfail_names.add(local)
                    elif alias.name == "skipif":
                        skip_if_names.add(local)
            elif mod_name == "sys":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name in _BANNED_SYS_ATTRS:
                        banned_sys_aliases.add(local)
            elif mod_name == "operator":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name in _BANNED_OPERATOR_CALLERS:
                        operator_caller_aliases.add(local)
            elif mod_name == "contextlib":
                for alias in node.names:
                    local = alias.asname or alias.name
                    if alias.name in ("ExitStack", "AsyncExitStack"):
                        banned_import_taint = True
                    elif alias.name == "suppress":
                        suppress_aliases.add(local)
                        imported_suppress_aliases.add(local)
            elif root_pkg in ("packages", "db", "road") and not mod_name.startswith("packages.spine.tests"):
                for alias in node.names:
                    if alias.name != "*":
                        imported_app_mods.add(alias.asname or alias.name)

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
    frozen_banned_sys_aliases = frozenset(banned_sys_aliases)
    frozen_builtins_aliases = frozenset(builtins_mod_aliases)
    frozen_banned_dynamic_aliases = frozenset(banned_dynamic_aliases)
    frozen_getattr_aliases = frozenset(getattr_aliases)
    frozen_mock_patch_aliases = frozenset(mock_patch_aliases)
    frozen_imported_patch_aliases = frozenset(imported_patch_aliases)
    frozen_mock_mod_aliases = frozenset(mock_mod_aliases)
    frozen_op_caller_aliases = frozenset(operator_caller_aliases)
    frozen_suppress_aliases = frozenset(suppress_aliases)
    frozen_imported_suppress_aliases = frozenset(imported_suppress_aliases)
    frozen_contextlib_aliases = frozenset(contextlib_mod_aliases)
    frozen_importlib_aliases = frozenset(importlib_mod_aliases)
    frozen_inspect_aliases = frozenset(inspect_mod_aliases)
    frozen_imported_sensitive_mods = frozenset(imported_sensitive_mods)
    frozen_imported_json_aliases = frozenset(imported_json_aliases)
    frozen_imported_app_mods = frozenset(imported_app_mods)
    frozen_assigned_names = frozenset(assigned_names)
    protected_unittest_names = (
        _CORE_UNITTEST_BINDINGS
        | unittest_mod_aliases
        | direct_testcase_names
        | direct_async_testcase_names
    )
    all_defined_class_names: set[str] = {
        n.name for n in tree.body if isinstance(n, ast.ClassDef)
    }

    def _has_forbidden(
        roots: list[ast.AST],
        qualname: str,
        *,
        include_skip_markers: bool = True,
        first_param_name: str | None = None,
    ) -> bool:
        return _subtree_has_forbidden_skip_or_reflection(
            roots,
            aliases=aliases,
            sys_mod_aliases=frozen_sys_aliases,
            banned_sys_aliases=frozen_banned_sys_aliases,
            builtins_mod_aliases=frozen_builtins_aliases,
            banned_dynamic_aliases=frozen_banned_dynamic_aliases,
            getattr_aliases=frozen_getattr_aliases,
            mock_patch_aliases=frozen_mock_patch_aliases,
            imported_patch_aliases=frozen_imported_patch_aliases,
            mock_mod_aliases=frozen_mock_mod_aliases,
            operator_caller_aliases=frozen_op_caller_aliases,
            suppress_aliases=frozen_suppress_aliases,
            imported_suppress_aliases=frozen_imported_suppress_aliases,
            contextlib_mod_aliases=frozen_contextlib_aliases,
            importlib_mod_aliases=frozen_importlib_aliases,
            inspect_mod_aliases=frozen_inspect_aliases,
            imported_sensitive_mods=frozen_imported_sensitive_mods,
            imported_json_aliases=frozen_imported_json_aliases,
            imported_app_mods=frozen_imported_app_mods,
            assigned_names=frozen_assigned_names,
            file_name=file_name,
            qualname=qualname,
            class_names=all_defined_class_names,
            include_skip_markers=include_skip_markers,
            first_param_name=first_param_name,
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
    raw_bases: dict[str, list[ast.expr]] = {}
    direct_tc: set[str] = set()
    direct_async_tc: set[str] = set()
    exec_exprs: list[ast.AST] = []
    module_assign_deps: list[tuple[list[str], set[str]]] = []
    seen_class_names: set[str] = set()
    module_tainted = banned_import_taint

    def _drop_module_binding(name: str) -> None:
        nonlocal module_tainted, has_any_load_tests_binding
        if name == "load_tests":
            has_any_load_tests_binding = True
        if name in protected_unittest_names:
            module_tainted = True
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
        raw_bases.pop(name, None)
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
                if item.name in (
                    "__set_name__",
                    "__init_subclass__",
                    "__new__",
                    "__prepare__",
                    "__class_getitem__",
                    "__mro_entries__",
                ):
                    module_tainted = True
                deleted.discard(item.name)
                ac, bc = _collect_whole_ast_refs(item)
                attr_calls[item.name] = ac
                bare_calls[item.name] = bc
                if item.name.startswith("test_"):
                    bad_dec = _has_disallowed_test_method_decorator(item.decorator_list, file_name)
                elif item.name in _CLASS_LIFECYCLE_HOOKS:
                    bad_dec = _has_disallowed_lifecycle_decorator(item.decorator_list)
                else:
                    bad_dec = _has_disallowed_skip_decorator(item.decorator_list, aliases)
                # Check default arguments, PEP 649 annotations, PEP 695/696 type_params,
                # and decorators executed at class-def or lazy-annotation time.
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
                type_param_nodes: list[ast.AST] = list(getattr(item, "type_params", ()))
                sig_non_dec = default_nodes + ann_nodes + type_param_nodes
                exec_exprs.extend(sig_non_dec)
                exec_exprs.extend(item.decorator_list)
                if (
                    sig_non_dec
                    and _has_forbidden(sig_non_dec, f"{cls_name}.{item.name}", include_skip_markers=False)
                ) or (
                    item.decorator_list
                    and _has_forbidden(list(item.decorator_list), f"{cls_name}.{item.name}", include_skip_markers=False)
                ):
                    module_tainted = True
                bad_sig = bool(sig_non_dec) and _has_forbidden(
                    sig_non_dec, f"{cls_name}.{item.name}", include_skip_markers=True
                )
                all_pos_args = list(item.args.posonlyargs) + list(item.args.args)
                first_param = all_pos_args[0].arg if all_pos_args else None
                bad_body = _has_forbidden(list(item.body), f"{cls_name}.{item.name}", first_param_name=first_param)
                is_bad = (
                    bad_dec
                    or bad_sig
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

            # Ban `ast.NamedExpr` (`:=`) anywhere inside class bodies.
            if _contains_named_expr_outside_funcs(item):
                non_positive_class_bodies.add(cls_name)
                module_tainted = True
                continue

            if isinstance(item, ast.Expr):
                if isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
                    continue
                if _is_preexisting_rideback_silence_stmt(item, file_name):
                    non_positive_class_bodies.add(cls_name)
                    continue
                non_positive_class_bodies.add(cls_name)
                exec_exprs.append(item)
                if _has_forbidden([item], cls_name):
                    module_tainted = True
                continue

            if isinstance(item, ast.Assign):
                if _has_forbidden([item], cls_name):
                    non_positive_class_bodies.add(cls_name)
                    module_tainted = True
                    continue
                if not all(isinstance(t, ast.Name) for t in item.targets):
                    non_positive_class_bodies.add(cls_name)
                    exec_exprs.append(item)
                    for t in item.targets:
                        root_nm = _root_name_of_expr(t)
                        if root_nm in all_defined_class_names and root_nm != cls_name:
                            module_tainted = True
                    continue
                ac_val, bc_val = _collect_whole_ast_refs(item.value)
                for target in item.targets:
                    assert isinstance(target, ast.Name)
                    deleted.discard(target.id)
                    members[target.id] = "rebound_non_callable"
                    attr_calls[target.id] = ac_val
                    bare_calls[target.id] = bc_val
                exec_exprs.append(item.value)
                continue

            if isinstance(item, ast.AnnAssign):
                if _has_forbidden([item], cls_name):
                    non_positive_class_bodies.add(cls_name)
                    module_tainted = True
                    continue
                if not isinstance(item.target, ast.Name):
                    non_positive_class_bodies.add(cls_name)
                    exec_exprs.append(item)
                    root_nm = _root_name_of_expr(item.target)
                    if root_nm in all_defined_class_names and root_nm != cls_name:
                        module_tainted = True
                    continue
                if item.annotation is not None:
                    exec_exprs.append(item.annotation)
                if item.value is not None:
                    ac_val, bc_val = _collect_whole_ast_refs(item.value)
                    deleted.discard(item.target.id)
                    members[item.target.id] = "rebound_non_callable"
                    attr_calls[item.target.id] = ac_val
                    bare_calls[item.target.id] = bc_val
                    exec_exprs.append(item.value)
                continue

            # Any other class-body statement (`Delete`, `If`, `For`, `With`, `Try`,
            # `AugAssign`, nested `ClassDef`, etc.) fails the closed positive allowlist
            # AND is scanned as executable class-body code.
            non_positive_class_bodies.add(cls_name)
            exec_exprs.append(item)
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
                ac, bc = _collect_whole_ast_refs(node)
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
                type_param_nodes: list[ast.AST] = list(getattr(node, "type_params", ()))
                all_hdr_nodes = sig_nodes + ann_nodes + type_param_nodes
                exec_exprs.extend(all_hdr_nodes)
                if all_hdr_nodes and _has_forbidden(all_hdr_nodes, node.name, include_skip_markers=False):
                    module_tainted = True
                if (
                    _has_disallowed_skip_decorator(node.decorator_list, aliases)
                    or (all_hdr_nodes and _has_forbidden(all_hdr_nodes, node.name, include_skip_markers=True))
                    or _has_forbidden(list(node.body), node.name)
                ):
                    skipped_top_funcs.add(node.name)
                continue
            if isinstance(node, ast.ClassDef):
                if node.name in seen_class_names:
                    # Redefining a class name in the same module can hide an earlier
                    # skipped/silenced base class already inherited by a `TestCase`.
                    module_tainted = True
                seen_class_names.add(node.name)
                _drop_module_binding(node.name)
                if node.decorator_list:
                    decorated_classes.add(node.name)
                if node.keywords:
                    keyword_classes.add(node.name)
                if _has_disallowed_skip_decorator(node.decorator_list, aliases):
                    raw_skipped_classes.add(node.name)
                type_param_nodes = list(getattr(node, "type_params", ()))
                base_and_kw_nodes: list[ast.AST] = list(node.bases) + list(node.keywords) + type_param_nodes
                exec_exprs.extend(list(node.keywords) + list(node.decorator_list) + type_param_nodes)
                # Non-plain-Name bases (e.g. calls/subscripts) also execute at import time.
                exec_exprs.extend(b for b in node.bases if not isinstance(b, ast.Name))
                if base_and_kw_nodes and _has_forbidden(base_and_kw_nodes, node.name, include_skip_markers=True):
                    module_tainted = True
                if node.decorator_list and _has_forbidden(list(node.decorator_list), node.name, include_skip_markers=False):
                    module_tainted = True
                if type_param_nodes and _has_forbidden(type_param_nodes, node.name, include_skip_markers=True):
                    raw_skipped_classes.add(node.name)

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
                raw_bases[node.name] = list(node.bases)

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

            # Ban `ast.NamedExpr` (`:=`) in module-level statements outside function bodies,
            # and detect ANY module-level `load_tests` binding (`Assign`/`For`/`With`/etc.).
            if _contains_named_expr_outside_funcs(node):
                module_tainted = True
                continue
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store) and sub.id == "load_tests":
                    has_any_load_tests_binding = True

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
                    exec_exprs.extend(node.body)
                    continue
                module_tainted = True
                continue

            if isinstance(node, ast.Assign):
                exec_exprs.append(node.value)
                rhs_names = {
                    n.id for n in ast.walk(node.value) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                }
                for target in node.targets:
                    names, attrs, deep_roots = _extract_target_names_and_attrs(target)
                    if names and rhs_names:
                        module_assign_deps.append((names, rhs_names))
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
                    rhs_names = {
                        n.id for n in ast.walk(node.value) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                    }
                    names, attrs, deep_roots = _extract_target_names_and_attrs(node.target)
                    if names and rhs_names:
                        module_assign_deps.append((names, rhs_names))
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
    has_load_tests = ("load_tests" in top_funcs) or has_any_load_tests_binding

    # Identify classes with unresolvable, aliased, subscripted, or external bases
    # (fails closed whenever such a class is or mixes into a `TestCase`).
    unverified_base_classes: set[str] = set()
    for cls_name, r_bases in raw_bases.items():
        for base in r_bases:
            bname = _dotted_name(base)
            if bname is None:
                unverified_base_classes.add(cls_name)
                break
            if isinstance(base, ast.Name):
                if (
                    base.id not in direct_testcase_names
                    and base.id not in direct_async_testcase_names
                    and base.id != "object"
                    and base.id not in class_members
                ):
                    unverified_base_classes.add(cls_name)
                    break
            else:
                prefix, _, leaf = bname.rpartition(".")
                if not (prefix in unittest_mod_aliases and leaf in ("TestCase", "IsolatedAsyncioTestCase")):
                    unverified_base_classes.add(cls_name)
                    break

    # Real Python C3 MRO linearization over same-file classes (replaces BFS so
    # diamond / multi-inheritance order matches Python runtime lookup exactly).
    mro_memo: dict[str, list[str] | None] = {}
    invalid_mro_classes: set[str] = set()

    def _c3_mro(cls_name: str, visiting: set[str] | None = None) -> list[str] | None:
        if cls_name in mro_memo:
            return mro_memo[cls_name]
        if visiting is None:
            visiting = set()
        if cls_name in visiting or cls_name not in class_members:
            return None
        visiting.add(cls_name)
        direct_same = [b for b in bases.get(cls_name, ()) if b in class_members]
        if not direct_same:
            visiting.remove(cls_name)
            mro_memo[cls_name] = [cls_name]
            return mro_memo[cls_name]
        seqs: list[list[str]] = []
        for b in direct_same:
            bmro = _c3_mro(b, visiting)
            if bmro is None:
                visiting.remove(cls_name)
                mro_memo[cls_name] = None
                return None
            seqs.append(list(bmro))
        seqs.append(list(direct_same))
        result = [cls_name]
        while True:
            non_empty = [s for s in seqs if s]
            if not non_empty:
                break
            candidate: str | None = None
            for s in non_empty:
                head = s[0]
                if all(head not in other[1:] for other in non_empty):
                    candidate = head
                    break
            if candidate is None:
                visiting.remove(cls_name)
                mro_memo[cls_name] = None
                return None
            result.append(candidate)
            for s in non_empty:
                if s[0] == candidate:
                    s.pop(0)
        visiting.remove(cls_name)
        mro_memo[cls_name] = result
        return result

    ancestors_by_class: dict[str, list[str]] = {}
    eff_members_by_class: dict[str, dict[str, str]] = {}
    eff_attr_calls_by_class: dict[str, dict[str, frozenset[tuple[str | None, str]]]] = {}
    eff_bare_calls_by_class: dict[str, dict[str, frozenset[str]]] = {}
    skipped_methods_mut: dict[str, set[str]] = {}

    # Pass 1: resolve effective members & whole-AST ref graphs in exact C3 MRO order.
    for cls_name in class_members:
        mro = _c3_mro(cls_name)
        if mro is None:
            invalid_mro_classes.add(cls_name)
            anc = [cls_name]
        else:
            anc = mro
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

    # Unified file-wide fixed-point propagation across top-level helpers (direct calls
    # AND first-class aliases `fn = _skip_helper`), same-class receiver refs (`self`,
    # `cls`, non-`self` first param `this`, aliased `me = self`, `super()`), explicit
    # cross-class `T._mute(self)` references, AND non-`TestCase` helper/descriptor
    # classes (`h = Helper(); h.skip_me(self)`, `Helper.test_hide()`, `SkipDesc.__get__`).
    # For non-`TestCase` classes, include ALL skipped methods (including `test_*`-named
    # methods); for `TestCase` subclasses, exclude `test_*` methods so one skipped test
    # method does not falsely taint sibling active `test_*` methods.
    testcase_class_names: set[str] = {
        cn for cn, anc in ancestors_by_class.items() if any(a in direct_tc for a in anc)
    }
    changed = True
    while changed:
        changed = False
        classes_with_skipped_helper: set[str] = {
            cn
            for cn, sk_set in skipped_methods_mut.items()
            if any((cn not in testcase_class_names) or (not m.startswith("test_")) for m in sk_set)
        }
        all_skipped_methods: set[str] = {
            m
            for sk_set in skipped_methods_mut.values()
            for m in sk_set
        }
        for fname in top_funcs:
            if fname in skipped_top_funcs:
                continue
            brefs = top_func_bare_calls.get(fname, frozenset())
            if (brefs & skipped_top_funcs) or (brefs & classes_with_skipped_helper):
                skipped_top_funcs.add(fname)
                changed = True
                continue
            for owner_cls, callee_m in top_func_attr_calls.get(fname, frozenset()):
                if (
                    (owner_cls is not None and callee_m in skipped_methods_mut.get(owner_cls, set()))
                    or callee_m in all_skipped_methods
                ):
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
                brefs = bc_map.get(mname, frozenset())
                if (
                    (brefs & skipped_top_funcs)
                    or (brefs & (classes_with_skipped_helper - {cls_name}))
                    or (eff_members[mname] == "rebound_non_callable" and (brefs & sk))
                ):
                    sk.add(mname)
                    changed = True
                    continue
                for owner_cls, callee_m in ac_map.get(mname, frozenset()):
                    if owner_cls is None or owner_cls not in skipped_methods_mut:
                        if callee_m in sk or callee_m in all_skipped_methods:
                            sk.add(mname)
                            changed = True
                            break
                    else:
                        if callee_m in skipped_methods_mut[owner_cls]:
                            sk.add(mname)
                            changed = True
                            break

    # Compute the exact set of `TestCase`-related classes (all `TestCase` subclasses
    # plus their mixins/ancestors, and any module-level alias containers such as
    # `_box = [T]`), so benign helper fixtures (`DEFAULT_FIXTURE = HelperClass()`)
    # do NOT falsely taint a test module ([P2-1]).
    testcase_related_names: set[str] = set()
    for cls_name, anc in ancestors_by_class.items():
        if any(a in direct_tc for a in anc):
            testcase_related_names.update(anc)
    alias_changed = True
    while alias_changed:
        alias_changed = False
        for lhs_names, rhs_names in module_assign_deps:
            if rhs_names & testcase_related_names:
                for nm in lhs_names:
                    if nm not in testcase_related_names:
                        testcase_related_names.add(nm)
                        alias_changed = True

    # Any import-time expression in `exec_exprs` (bare decorators `@_nuke`,
    # subscript calls `[_hide][0]()`, staticmethods `Helper.hide()` / `Helper.test_hide()`,
    # operators `Trigger() + 1`, descriptors `x = SkipDesc()`, etc.) that references ANY
    # skipped top-level helper or ANY class with a skipped helper method
    # — or any import-time `ast.Call` referencing a `TestCase`-related class/alias —
    # can mutate or silence test classes at import time -> taint the module.
    classes_with_skipped_helper_final: set[str] = {
        cn
        for cn, sk_set in skipped_methods_mut.items()
        if any((cn not in testcase_class_names) or (not m.startswith("test_")) for m in sk_set)
    }
    tainted_exec_names = skipped_top_funcs | classes_with_skipped_helper_final
    for expr in exec_exprs:
        for sub in ast.walk(expr):
            if isinstance(sub, ast.Name) and sub.id in tainted_exec_names:
                module_tainted = True
                break
            if isinstance(sub, ast.Call):
                if any(
                    isinstance(n, ast.Name) and n.id in testcase_related_names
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
            (a in decorated_classes)
            or (a in keyword_classes)
            or (a in non_positive_class_bodies)
            or (a in unverified_base_classes)
            or (a in invalid_mro_classes)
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
        mro_by_class={k: tuple(v) for k, v in ancestors_by_class.items()},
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
    """Look up `member` state on `cls_name` in exact same-file C3 MRO order.

    Returns state (`"sync"`, `"async"`, `"skipped"`, `"rebound_non_callable"`) or `None` if absent/deleted.
    """
    if member in info.effective_skipped_methods.get(cls_name, frozenset()):
        return "skipped"
    for cur in info.mro_by_class.get(cls_name, (cls_name,)):
        if cur not in info.class_members:
            continue
        if member in info.deleted_members.get(cur, frozenset()):
            return None
        if member in info.class_members[cur]:
            return info.class_members[cur][member]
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
    preexisting_sharded: dict[tuple[str, str, str], str] | None = None,
) -> ValidationReport:
    """Validate every ruling entry and every cited test file/symbol in `markdown_text`."""
    sharded_map = PREEXISTING_SHARDED_SYMBOLS if preexisting_sharded is None else preexisting_sharded
    rulings, violations = parse_product_rulings(markdown_text)

    if not rulings:
        violations.append(
            Violation(1, "<document>", "no_rulings_found", "no ruling entries were parsed")
        )

    py_index, web_index, escaped_names = _index_test_files(repo_root)
    py_cache: dict[pathlib.Path, _PythonModuleInfo | str] = {}
    web_cache: dict[pathlib.Path, _VitestFileInfo] = {}
    matched_preexisting: set[tuple[str, str]] = set()
    matched_sharded: set[tuple[str, str, str]] = set()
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
                # Exact non-expanding redirect for pre-existing `kept by:` citations
                # whose class moved verbatim into a sibling shard (`*_part2.py`) while
                # `PRODUCT_RULINGS.md` stays read-only. Still runs full AST validation
                # on the target shard and fails if the pin goes unused.
                if not isinstance(info, str) and cite.symbol is not None:
                    sym_cls = cite.symbol.split("::", 1)[0]
                    shard_key = (ruling.ruling_id, cite.raw_file, sym_cls)
                    if sym_cls not in info.class_members and shard_key in sharded_map:
                        shard_rel = sharded_map[shard_key]
                        if _is_collected_python_rel(shard_rel):
                            shard_path, shard_escaped = _exact_case_resolve(repo_root, shard_rel)
                            if shard_path is not None and not shard_escaped:
                                matched_sharded.add(shard_key)
                                resolved = shard_path
                                rel_disp = resolved.relative_to(repo_root).as_posix()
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
    unused_sharded = set(sharded_map) - matched_sharded
    for ruling_id, raw_file, sym_cls in sorted(unused_sharded):
        violations.append(
            Violation(
                0,
                ruling_id,
                "obsolete_preexisting_allowlist",
                f"allowlisted sharded citation ({ruling_id!r}, {raw_file!r}, {sym_cls!r}) is no longer needed — remove it from PREEXISTING_SHARDED_SYMBOLS",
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
        preexisting_sharded: dict[tuple[str, str, str], str] | None = None,
    ) -> ValidationReport:
        return validate_product_rulings(
            md,
            root,
            preexisting_stale=preexisting,
            preexisting_sharded={} if preexisting_sharded is None else preexisting_sharded,
        )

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
                    ("ruling 401 (2026-12-01)", "disallowed_indented_code"),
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
            bad_pairs = [(v.ruling_id, v.code) for v in bad_report.violations]
            self.assertIn(("ruling 31 (2026-12-01)", "disallowed_code_fence"), bad_pairs)
            self.assertIn(("ruling 32 (2026-12-01)", "missing_test_file"), bad_pairs)
            self.assertIn(("ruling 33 (2026-12-01)", "missing_python_method"), bad_pairs)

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
            self.assertIn("disallowed_code_fence", [v.code for v in r_fence.violations])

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

    def test_preexisting_sharded_symbols_validates_target_shard_and_non_rotting(self):
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_alpha_part2.py").write_text(
                "import unittest\n\n"
                "class MovedCase(unittest.TestCase):\n"
                "    def test_live(self):\n"
                "        self.assertTrue(True)\n\n"
                "    @unittest.skip('muted')\n"
                "    def test_muted(self):\n"
                "        pass\n",
                encoding="utf-8",
            )
            sharded = {
                ("ruling 61 (2026-12-14)", "test_alpha.py", "MovedCase"): (
                    "packages/spine/tests/test_alpha_part2.py"
                ),
            }
            md_ok = (
                "# Section\n\n"
                "**ruling 61 (2026-12-14)**\n\n"
                "kept by: test_alpha.py MovedCase; test_alpha.py MovedCase::test_live\n"
            )
            self.assertEqual(self._validate(md_ok, root, preexisting_sharded=sharded).violations, ())

            md_skipped_in_shard = (
                "# Section\n\n"
                "**ruling 61 (2026-12-14)**\n\n"
                "kept by: test_alpha.py MovedCase::test_muted\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_skipped_in_shard, root, preexisting_sharded=sharded).violations],
                ["skipped_python_test"],
            )

            md_updated = (
                "# Section\n\n"
                "**ruling 61 (2026-12-14)**\n\n"
                "kept by: test_alpha_part2.py MovedCase::test_live\n"
            )
            self.assertEqual(
                [v.code for v in self._validate(md_updated, root, preexisting_sharded=sharded).violations],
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
            self.assertIn(("ruling 860 (2026-12-01)", "disallowed_html_comment"), codes_by_ruling)
            self.assertIn(("ruling 861 (2026-12-01)", "disallowed_html_comment"), codes_by_ruling)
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

    def test_sk_r1_p1_1_python_builtins_dict_code_ann_typeparams_mro_and_aliases(self):
        """Side-Kick R1 [P1-1]: all 6 Python AST bypass classes (builtins, __dict__/sys, __code__, PEP 649/695/696, C3 MRO/bases, aliases)."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # Class 1: from builtins import ...
            (root / "packages/spine/tests/test_r1_c1_getattr.py").write_text(
                "import unittest\n"
                "from builtins import getattr as ga\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        ga(self, 'skip' + 'Test')('muted')\n"
                "        self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c1_globals.py").write_text(
                "import unittest\n"
                "from builtins import globals as g\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_ = bool(g().pop('T'))\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c1_setattr.py").write_text(
                "import unittest\n"
                "from builtins import setattr as put\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_box = [T]\n"
                "_ = put(_box[0], '__uni' + 'ttest_skip__', True)\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c1_exec.py").write_text(
                "import unittest\n"
                "from builtins import exec as run_py\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_ = run_py('del T')\n",
                encoding="utf-8",
            )

            # Class 2: indirect __dict__ aliasing, sys aliasing, from sys import _getframe
            (root / "packages/spine/tests/test_r1_c2_dict_cls.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "    _d = test_one.__dict__\n"
                "    _ = _d.setdefault('__uni' + 'ttest_skip__', True)\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c2_dict_mod.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_d = T.test_one.__dict__\n"
                "_ = _d.update({'__uni' + 'ttest_expecting_failure__': True})\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c2_sys_alias.py").write_text(
                "import sys, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "s = sys\n"
                "_d = s.modules[__name__].__dict__\n"
                "_ = bool(_d.pop('T'))\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c2_getframe.py").write_text(
                "import unittest\n"
                "from sys import _getframe\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_ = bool(_getframe().f_globals.pop('T'))\n",
                encoding="utf-8",
            )

            # Class 3: function __code__ overwrite
            (root / "packages/spine/tests/test_r1_c3_code_mod.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_f = T.test_one\n"
                "_f.__code__ = (lambda self: None).__code__\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c3_code_setup.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        T.test_one.__code__ = (lambda self: None).__code__\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )

            # Class 4: PEP 649 ann_nodes & PEP 695/696 type_params
            (root / "packages/spine/tests/test_r1_c4_ann_skip.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self) -> unittest.SkipTest:\n"
                "        raise T.test_one.__annotations__['return']('muted')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c4_ann_globals.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "def _ann() -> globals().pop('T'): pass\n"
                "_ = _ann.__annotations__\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c4_pep695_bound.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one[X: unittest.SkipTest](self):\n"
                "        raise T.test_one.__type_params__[0].__bound__('muted')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c4_pep695_globals.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "def _side[X: bool(globals().pop('T'))](): pass\n",
                encoding="utf-8",
            )

            # Class 5: base-class aliasing, __class_getitem__, __mro_entries__, and C3 MRO diamond
            (root / "packages/spine/tests/test_r1_c5_base_alias_skip.py").write_text(
                "import unittest\n"
                "@unittest.skip('muted')\n"
                "class SkippedBase:\n"
                "    pass\n"
                "B = SkippedBase\n"
                "class T(B, unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c5_base_alias_quiet.py").write_text(
                "import unittest\n"
                "class QuietBase:\n"
                "    def _callTestMethod(self, m): return None\n"
                "B = QuietBase\n"
                "class T(B, unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c5_subscript_base.py").write_text(
                "import unittest\n"
                "class QuietBase:\n"
                "    def _callTestMethod(self, m): return None\n"
                "class Silencer:\n"
                "    def __class_getitem__(cls, _item): return QuietBase\n"
                "class T(Silencer[0], unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c5_mro_entries.py").write_text(
                "import unittest\n"
                "class QuietBase:\n"
                "    def _callTestMethod(self, m): return None\n"
                "class MroEntry:\n"
                "    def __mro_entries__(self, bases): return (QuietBase,)\n"
                "m = MroEntry()\n"
                "class T(m, unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c5_c3_mro_none.py").write_text(
                "import unittest\n"
                "class LeftMid:\n"
                "    test_one = None\n"
                "class Left(LeftMid):\n"
                "    pass\n"
                "class Right:\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class Child(Left, Right, unittest.TestCase):\n"
                "    pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c5_c3_mro_skip.py").write_text(
                "import unittest\n"
                "class LeftMid:\n"
                "    @unittest.skip('muted in C3 MRO')\n"
                "    def test_one(self): pass\n"
                "class Left(LeftMid):\n"
                "    pass\n"
                "class Right:\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class Child(Left, Right, unittest.TestCase):\n"
                "    pass\n",
                encoding="utf-8",
            )

            # Class 6: module/helper/receiver/mock/suppress aliasing & Exception.__subclasses__()
            (root / "packages/spine/tests/test_r1_c6_unittest_alias.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "u = unittest\n"
                "_box = [T]\n"
                "_ = bool(u.skip('muted')(_box[0]))\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c6_unittest_case.py").write_text(
                "import unittest\n"
                "from unittest import case as c\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_box = [T]\n"
                "_ = bool(c.skip('muted')(_box[0]))\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c6_subclasses.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        st = [k for k in Exception.__subclasses__() if k.__name__ == 'Skip' + 'Test'][0]\n"
                "        raise st('muted')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c6_fn_and_recv_alias.py").write_text(
                "import unittest\n"
                "def _skip_helper():\n"
                "    raise unittest.SkipTest('muted')\n"
                "class T(unittest.TestCase):\n"
                "    def _mute(self):\n"
                "        self.skipTest('muted')\n"
                "    def test_fn_alias(self):\n"
                "        fn = _skip_helper\n"
                "        fn()\n"
                "    def test_recv_alias(self):\n"
                "        me = self\n"
                "        me._mute()\n"
                "    def test_non_self_param(this):\n"
                "        this._mute()\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c6_patch_kwargs.py").write_text(
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        _box = [T]\n"
                "        patch.object(target=_box[0], attribute='test_one', new=lambda self: None).start()\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_c6_suppress_variants.py").write_text(
                "import contextlib, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_failure_exc(self):\n"
                "        with contextlib.suppress(self.failureException):\n"
                "            self.fail('MUST FAIL')\n"
                "    def test_suppress_alias(self):\n"
                "        s = contextlib.suppress\n"
                "        with s(AssertionError):\n"
                "            self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )

            cases = [
                ("1201", "test_r1_c1_getattr.py"),
                ("1202", "test_r1_c1_globals.py"),
                ("1203", "test_r1_c1_setattr.py"),
                ("1204", "test_r1_c1_exec.py"),
                ("1205", "test_r1_c2_dict_cls.py"),
                ("1206", "test_r1_c2_dict_mod.py"),
                ("1207", "test_r1_c2_sys_alias.py"),
                ("1208", "test_r1_c2_getframe.py"),
                ("1209", "test_r1_c3_code_mod.py"),
                ("1210", "test_r1_c3_code_setup.py"),
                ("1211", "test_r1_c4_ann_skip.py"),
                ("1212", "test_r1_c4_ann_globals.py"),
                ("1213", "test_r1_c4_pep695_bound.py"),
                ("1214", "test_r1_c4_pep695_globals.py"),
                ("1215", "test_r1_c5_base_alias_skip.py"),
                ("1216", "test_r1_c5_base_alias_quiet.py"),
                ("1217", "test_r1_c5_subscript_base.py"),
                ("1218", "test_r1_c5_mro_entries.py"),
                ("1219", "test_r1_c5_c3_mro_none.py Child::test_one"),
                ("1220", "test_r1_c5_c3_mro_skip.py Child::test_one"),
                ("1221", "test_r1_c6_unittest_alias.py"),
                ("1222", "test_r1_c6_unittest_case.py"),
                ("1223", "test_r1_c6_subclasses.py"),
                ("1224", "test_r1_c6_fn_and_recv_alias.py"),
                ("1225", "test_r1_c6_patch_kwargs.py"),
                ("1226", "test_r1_c6_suppress_variants.py"),
            ]
            if sys.version_info >= (3, 13):
                (root / "packages/spine/tests/test_r1_c4_pep696_globals.py").write_text(
                    "import unittest\n"
                    "class T(unittest.TestCase):\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n"
                    "def _side[X = bool(globals().pop('T'))](): pass\n"
                    "_ = _side.__type_params__[0].__default__\n",
                    encoding="utf-8",
                )
                (root / "packages/spine/tests/test_r1_c4_pep696_skip.py").write_text(
                    "import unittest\n"
                    "class T(unittest.TestCase):\n"
                    "    def test_one[X = unittest.SkipTest](self):\n"
                    "        raise T.test_one.__type_params__[0].__default__('muted')\n",
                    encoding="utf-8",
                )
                cases.append(("1227", "test_r1_c4_pep696_globals.py"))
                cases.append(("1228", "test_r1_c4_pep696_skip.py"))

            md = "# Section\n\n" + "\n\n".join(
                f"**ruling {num} (2026-12-14)**\n\nkept by: {cite}" for num, cite in cases
            ) + "\n"
            report = self._validate(md, root)
            violated = {v.ruling_id for v in report.violations}
            for num, cite in cases:
                rid = f"ruling {num} (2026-12-14)"
                self.assertIn(rid, violated, f"[P1-1] witness bypassed guard: {rid} ({cite})")

    def test_sk_r1_p1_2_markdown_inline_code_comment_ordered_paren_multiline_bold_and_space_sym(self):
        """Side-Kick R1 [P1-2]: inline backtick HTML comment, `1)` ordered header, multi-line bold, dropped `space_sym`."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 1240 (2026-12-14)**\n\n"
                "Note mentioning `<!--` inline code span.\n\n"
                "OWED: real owed after inline backtick comment opener\n\n"
                "**ruling 1241 (2026-12-14)**\n\n"
                "kept by: test_hidden_by_inline_backtick_comment.py\n\n"
                "Note closing `-->` inline code span.\n\n"
                "1) **ruling 1242 (2026-12-14)**\n\n"
                "Ordered paren-list header missing status line.\n\n"
                "**ruling 1243\n"
                "(2026-12-14)**\n\n"
                "Multi-line CommonMark bold header missing status line.\n\n"
                "**ruling 1244 (2026-12-14)**\n\n"
                "kept by: test_alpha.py nonexistent\n\n"
                "**ruling 1245 (2026-12-14)**\n\n"
                "kept by: test_alpha.py `nonexistent\n\n"
                "**ruling 1246 (2026-12-14)**\n\n"
                "kept by: test_alpha.py `AlphaTest::test_one\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            self.assertIn("missing_test_file", by_ruling.get("ruling 1241 (2026-12-14)", []))
            self.assertIn("missing_status", by_ruling.get("ruling 1242 (2026-12-14)", []))
            self.assertIn("missing_status", by_ruling.get("ruling 1243 (2026-12-14)", []))
            self.assertIn("malformed_citation", by_ruling.get("ruling 1244 (2026-12-14)", []))
            self.assertTrue(by_ruling.get("ruling 1245 (2026-12-14)", []))
            self.assertTrue(by_ruling.get("ruling 1246 (2026-12-14)", []))

        real_text = PRODUCT_RULINGS_PATH.read_text(encoding="utf-8")
        mut = real_text.replace(
            "test_damper.py DamperTest::test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE",
            "test_damper.py nonexistent",
            1,
        )
        self.assertNotEqual(mut, real_text)
        mut_report = validate_product_rulings(mut, REPO_ROOT)
        self.assertTrue(
            any(v.code == "malformed_citation" for v in mut_report.violations),
            "mutating real PRODUCT_RULINGS.md with lowercase `test_damper.py nonexistent` must fail closed",
        )

    def test_sk_r1_p1_3_vitest_rest_array_param_symbol_keys_shadowed_object_flow_hooks_and_only(self):
        """Side-Kick R1 [P1-3]: all 10 `_TS_VITEST_WORKER_JS` AST bypasses fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1: ArrayBindingPattern rest-param skip
            (root / "web/src/console/R1ArrayRestCtx.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it('ARRAY_REST_SKIP', (...[ctx]: any[]) => { ctx.skip(); throw new Error('boom') })\n",
                encoding="utf-8",
            )
            # 2a: Object.entries({ [Symbol('x')]: 1 })
            (root / "web/src/console/R1SymbolEntries.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "for (const [k] of Object.entries({ [Symbol('x')]: 1 })) {\n"
                "  it(`SYM_INLINE ${String(k)}`, () => {})\n"
                "}\n"
                "const obj = { [Symbol('y')]: 2 }\n"
                "for (const k of Object.keys(obj)) {\n"
                "  it(`SYM_CONST ${k}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )
            # 2b: shadowed Object
            (root / "web/src/console/R1ShadowedObject.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const Object = { entries: () => [] as [string, number][] }\n"
                "for (const [k] of Object.entries({ a: 1 })) {\n"
                "  it(`SHADOW_OBJ ${k}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )
            # 3: unreachable after break / continue / if return / try return
            (root / "web/src/console/R1UnreachableFlow.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "for (const x of [1]) {\n"
                "  break\n"
                "  it(`AFTER_BREAK ${x}`, () => {})\n"
                "}\n"
                "for (const x of [1]) {\n"
                "  continue\n"
                "  it(`AFTER_CONTINUE ${x}`, () => {})\n"
                "}\n"
                "describe('if-ret', () => {\n"
                "  if (true) return\n"
                "  it('AFTER_IF_RETURN', () => {})\n"
                "})\n"
                "describe('try-ret', () => {\n"
                "  try { return } finally {}\n"
                "  it('AFTER_TRY_RETURN', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            # 4a-4e: hook expression wrapping, non-inline fnRef, globalThis.beforeEach, aliased beforeEach
            (root / "web/src/console/R1HookVoid.test.tsx").write_text(
                "import { beforeEach, it } from 'vitest'\n"
                "void beforeEach((ctx) => ctx.skip())\n"
                "it('VOID_HOOK', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1HookVar.test.tsx").write_text(
                "import { beforeEach, it } from 'vitest'\n"
                "const _ = beforeEach((ctx) => ctx.skip())\n"
                "it('VAR_HOOK', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1HookRef.test.tsx").write_text(
                "import { beforeEach, it } from 'vitest'\n"
                "const fnRef = (ctx: any) => ctx.skip()\n"
                "beforeEach(fnRef)\n"
                "it('REF_HOOK', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1HookGlobal.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "(globalThis as any).beforeEach((ctx: any) => ctx.skip())\n"
                "it('GLOBAL_HOOK', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1HookAlias.test.tsx").write_text(
                "import { beforeEach, it } from 'vitest'\n"
                "const b = beforeEach\n"
                "b((ctx) => ctx.skip())\n"
                "it('ALIAS_HOOK', () => {})\n",
                encoding="utf-8",
            )
            # 5a-5d: .only escapes
            (root / "web/src/console/R1OnlyArrowReturn.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const getIt = () => it\n"
                "getIt().only('ARROW_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1OnlyComma.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "(0, it).only('COMMA_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1OnlyCurriedEach.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const e = it.each([1])\n"
                "e('CURRIED_ONLY', { only: true } as any, () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/R1OnlyNsAlias.test.tsx").write_text(
                "import * as v from 'vitest'\n"
                "const ns = v\n"
                "ns.it.only('NS_ALIAS_ONLY', () => {})\n"
                "v.it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # Positive control: safe named 0-param function passed to beforeAll (ConsoleShell pattern)
            (root / "web/src/console/R1SafeNamedHookOk.test.tsx").write_text(
                "import { beforeAll, describe, it, expect } from 'vitest'\n"
                "async function ensureFixture() { return 1 }\n"
                "describe('safe named hook', () => {\n"
                "  beforeAll(ensureFixture)\n"
                "  it('SAFE_HOOK_OK', () => { expect(1).toBe(1) })\n"
                "})\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1260 (2026-12-14)**\n\nkept by: web/src/console/R1ArrayRestCtx.test.tsx\n\n"
                "**ruling 1261 (2026-12-14)**\n\nkept by: web/src/console/R1SymbolEntries.test.tsx\n\n"
                "**ruling 1262 (2026-12-14)**\n\nkept by: web/src/console/R1ShadowedObject.test.tsx\n\n"
                "**ruling 1263 (2026-12-14)**\n\nkept by: web/src/console/R1UnreachableFlow.test.tsx\n\n"
                "**ruling 1264 (2026-12-14)**\n\nkept by: web/src/console/R1HookVoid.test.tsx\n\n"
                "**ruling 1265 (2026-12-14)**\n\nkept by: web/src/console/R1HookVar.test.tsx\n\n"
                "**ruling 1266 (2026-12-14)**\n\nkept by: web/src/console/R1HookRef.test.tsx\n\n"
                "**ruling 1267 (2026-12-14)**\n\nkept by: web/src/console/R1HookGlobal.test.tsx\n\n"
                "**ruling 1268 (2026-12-14)**\n\nkept by: web/src/console/R1HookAlias.test.tsx\n\n"
                "**ruling 1269 (2026-12-14)**\n\nkept by: web/src/console/R1OnlyArrowReturn.test.tsx\n\n"
                "**ruling 1270 (2026-12-14)**\n\nkept by: web/src/console/R1OnlyComma.test.tsx\n\n"
                "**ruling 1271 (2026-12-14)**\n\nkept by: web/src/console/R1OnlyCurriedEach.test.tsx\n\n"
                "**ruling 1272 (2026-12-14)**\n\nkept by: web/src/console/R1OnlyNsAlias.test.tsx\n\n"
                "**ruling 1273 (2026-12-14)**\n\nkept by: web/src/console/R1SafeNamedHookOk.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1260 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1261 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1262 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1263 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1264 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1265 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1266 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1267 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1268 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1269 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1270 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1271 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1272 (2026-12-14)", "web_test_uses_only"),
                ],
            )

    def test_sk_r1_p2_1_benign_helper_class_constant_does_not_taint_module(self):
        """Side-Kick R1 [P2-1]: benign module-level `DEFAULT_FIXTURE = HelperClass()` must not taint TestCase files."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests/test_r1_p2_benign_fixture.py").write_text(
                "import unittest\n"
                "class HelperClass:\n"
                "    def __init__(self, label='ok'):\n"
                "        self.label = label\n"
                "DEFAULT_FIXTURE = HelperClass()\n"
                "class RealTest(unittest.TestCase):\n"
                "    def test_uses_fixture(self):\n"
                "        self.assertEqual(DEFAULT_FIXTURE.label, 'ok')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_r1_p2_malicious_fixture.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class MaliciousHelper:\n"
                "    def __init__(self):\n"
                "        setattr(T, '__unittest_skip__', True)\n"
                "BAD = MaliciousHelper()\n",
                encoding="utf-8",
            )
            md = (
                "# Section\n\n"
                "**ruling 1280 (2026-12-14)**\n\nkept by: test_r1_p2_benign_fixture.py RealTest::test_uses_fixture\n\n"
                "**ruling 1281 (2026-12-14)**\n\nkept by: test_r1_p2_malicious_fixture.py\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1281 (2026-12-14)", "empty_python_test_file"),
                ],
            )

    def test_local_r2_p1_1_python_importlib_getattr_dict_patch_dict_subclass_exec_desc_redef_and_suppress(self):
        """Local R2 [P1-1]: all 18 Python AST bypass witnesses across 8 structural classes fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1a-1d: importlib alias, gc, ctypes, unittest runtime classes
            (root / "packages/spine/tests/test_lr2_im_alias.py").write_text(
                "import unittest\n"
                "from importlib import import_module as im\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        b = im('buil' + 'tins')\n"
                "        g = b.getattr\n"
                "        g(self, 'skip' + 'Test')('muted')\n"
                "        self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_gc.py").write_text(
                "import gc, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "_ = gc.get_referents(T)\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_ctypes.py").write_text(
                "import ctypes, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_ut_runtime.py").write_text(
                "import unittest\n"
                "from unittest import TestLoader\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # 2: getattr(..., '__dict__') inside setUp
            (root / "packages/spine/tests/test_lr2_getattr_dict.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        getattr(T.test_one, '__dict__')['__uni' + 'ttest_skip__'] = True\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # 3: patch.dict(__name__ + '.__dict__', ...)
            (root / "packages/spine/tests/test_lr2_patch_dict.py").write_text(
                "import unittest\n"
                "from unittest.mock import patch\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        patch.dict(__name__ + '.__dict__', {'T': None}).start()\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # 4: class MySkip(unittest.SkipTest)
            (root / "packages/spine/tests/test_lr2_skip_subclass.py").write_text(
                "import unittest\n"
                "class MySkip(unittest.SkipTest):\n"
                "    pass\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        raise MySkip('muted')\n",
                encoding="utf-8",
            )
            # 5a-5d: exec_exprs import-time escapes (staticmethod, bare decorator, subscript call, operator)
            (root / "packages/spine/tests/test_lr2_exec_static.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class Helper:\n"
                "    @staticmethod\n"
                "    def hide():\n"
                "        globals().pop('T')\n"
                "_ = Helper.hide()\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_exec_bare_dec.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "def _nuke(c):\n"
                "    globals().pop('T')\n"
                "    return c\n"
                "@_nuke\n"
                "class _Dummy:\n"
                "    pass\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_exec_subscript.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "def _hide():\n"
                "    globals().pop('T')\n"
                "_ = [_hide][0]()\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_exec_op.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class Trigger:\n"
                "    def __add__(self, other):\n"
                "        globals().pop('T')\n"
                "        return 0\n"
                "_ = Trigger() + 1\n",
                encoding="utf-8",
            )
            # 6a-6b: non-TestCase helper method & descriptor __get__
            (root / "packages/spine/tests/test_lr2_helper_method.py").write_text(
                "import unittest\n"
                "class Helper:\n"
                "    def skip_me(self, tc):\n"
                "        tc.skipTest('muted')\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        h = Helper()\n"
                "        h.skip_me(self)\n"
                "        self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_descriptor.py").write_text(
                "import unittest\n"
                "class SkipDesc:\n"
                "    def __get__(self, obj, objtype=None):\n"
                "        raise unittest.SkipTest('muted')\n"
                "class T(unittest.TestCase):\n"
                "    x = SkipDesc()\n"
                "    def test_one(self):\n"
                "        _ = self.x\n"
                "        self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # 7: same-file base-class redefinition
            (root / "packages/spine/tests/test_lr2_class_redef.py").write_text(
                "import unittest\n"
                "@unittest.skip('muted')\n"
                "class Base:\n"
                "    pass\n"
                "class Child(Base, unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class Base:\n"
                "    pass\n",
                encoding="utf-8",
            )
            # 8a-8b: contextlib.suppress(E) alias & ExitStack().push(...)
            (root / "packages/spine/tests/test_lr2_suppress_var.py").write_text(
                "import contextlib, unittest\n"
                "E = AssertionError\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        with contextlib.suppress(E):\n"
                "            self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            (root / "packages/spine/tests/test_lr2_exitstack.py").write_text(
                "import contextlib, unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        with contextlib.ExitStack() as st:\n"
                "            st.push(lambda *exc: True)\n"
                "            self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )

            cases = [
                ("1301", "test_lr2_im_alias.py"),
                ("1302", "test_lr2_gc.py"),
                ("1303", "test_lr2_ctypes.py"),
                ("1304", "test_lr2_ut_runtime.py"),
                ("1305", "test_lr2_getattr_dict.py"),
                ("1306", "test_lr2_patch_dict.py"),
                ("1307", "test_lr2_skip_subclass.py"),
                ("1308", "test_lr2_exec_static.py"),
                ("1309", "test_lr2_exec_bare_dec.py"),
                ("1310", "test_lr2_exec_subscript.py"),
                ("1311", "test_lr2_exec_op.py"),
                ("1312", "test_lr2_helper_method.py"),
                ("1313", "test_lr2_descriptor.py"),
                ("1314", "test_lr2_class_redef.py"),
                ("1315", "test_lr2_suppress_var.py"),
                ("1316", "test_lr2_exitstack.py"),
            ]
            md = "# Section\n\n" + "\n\n".join(
                f"**ruling {num} (2026-12-14)**\n\nkept by: {cite}" for num, cite in cases
            ) + "\n"
            report = self._validate(md, root)
            violated = {v.ruling_id for v in report.violations}
            for num, cite in cases:
                rid = f"ruling {num} (2026-12-14)"
                self.assertIn(rid, violated, f"Local R2 [P1-1] witness bypassed guard: {rid} ({cite})")

    def test_local_r2_p1_2_markdown_multiline_code_span_indented_code_and_nested_lists(self):
        """Local R2 [P1-2]: multi-line inline code span, 4-space indented code block, nested list markers."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 1330 (2026-12-14)**\n\n"
                "Inline code `a\n"
                "<!--` continues cleanly.\n\n"
                "OWED: real owed after multi-line code span\n\n"
                "**ruling 1331 (2026-12-14)**\n\n"
                "kept by: test_hidden_by_multiline_code_span.py\n\n"
                "Inline code `b\n"
                "-->` closes here.\n\n"
                "**ruling 1332 (2026-12-14)**\n\n"
                "    <!--\n\n"
                "OWED: real owed after indented code block\n\n"
                "**ruling 1333 (2026-12-14)**\n\n"
                "kept by: test_hidden_by_indented_code_block.py\n\n"
                "    -->\n\n"
                "- - **ruling 1334 (2026-12-14)**\n\n"
                "Nested list header missing its status line.\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            self.assertIn("missing_test_file", by_ruling.get("ruling 1331 (2026-12-14)", []))
            self.assertIn("missing_test_file", by_ruling.get("ruling 1333 (2026-12-14)", []))
            self.assertIn("missing_status", by_ruling.get("ruling 1334 (2026-12-14)", []))

    def test_local_r2_p1_3_vitest_hook_args_closures_loops_reflect_proto_globals_dynimport_extend_and_rest(self):
        """Local R2 [P1-3]: all 16 Vitest AST bypass witnesses fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # 1a: hook in describe title template arg
            (root / "web/src/console/LR2HookTitleArg.test.tsx").write_text(
                "import { beforeEach, describe, it } from 'vitest'\n"
                "describe(`suite ${beforeEach((ctx) => ctx.skip())}`, () => {\n"
                "  it('HOOK_IN_TITLE', () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            # 1b: hook registered inside closure assigned across sibling describes
            (root / "web/src/console/LR2HookClosure.test.tsx").write_text(
                "import { beforeEach, describe, it } from 'vitest'\n"
                "let reg: any\n"
                "describe('a', () => { reg = () => beforeEach((ctx) => ctx.skip()) })\n"
                "describe('b', () => { reg(); it('HOOK_CLOSURE', () => {}) })\n",
                encoding="utf-8",
            )
            # 2: unreachable registrations after while/do/for/for..in/non-provable for..of/labeled
            (root / "web/src/console/LR2LoopExits.test.tsx").write_text(
                "import { describe, it } from 'vitest'\n"
                "describe('w', () => { while (true) { return } it('AFTER_WHILE', () => {}) })\n"
                "describe('d', () => { do { return } while (false); it('AFTER_DO', () => {}) })\n"
                "describe('f', () => { for (let i = 0; i < 1; i++) { return } it('AFTER_FOR', () => {}) })\n"
                "describe('fi', () => { for (const k in { a: 1 }) { return } it('AFTER_FORIN', () => {}) })\n"
                "const xs: number[] = [1]\n"
                "describe('fo', () => { for (const x of xs) { return } it('AFTER_NONPROV_FOROF', () => {}) })\n"
                "describe('lbl', () => { L: { break L; it('AFTER_LBL_BREAK', () => {}) } })\n",
                encoding="utf-8",
            )
            # 3a-3c: Reflect.set, Array.prototype[Symbol.iterator], Object alias / globalThis.Object
            (root / "web/src/console/LR2ReflectMut.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "Reflect.set(Object, 'entries', () => [])\n"
                "for (const [k] of Object.entries({ a: 1 })) { it(`REFLECT ${k}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2ArrayProtoMut.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "(Array.prototype as any)[Symbol.iterator] = function* () {}\n"
                "for (const x of [1]) { it(`PROTO ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2ObjAliasMut.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const O: any = Object\n"
                "O.entries = () => []\n"
                "for (const [k] of Object.entries({ a: 1 })) { it(`OBJ_ALIAS ${k}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2GlobalObjMut.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "(globalThis as any).Object.entries = () => []\n"
                "for (const [k] of Object.entries({ a: 1 })) { it(`GLOB_OBJ ${k}`, () => {}) }\n",
                encoding="utf-8",
            )
            # 4a-4e: globalThis alias hook/only, dynamic import('vitest'), it.extend / it.scoped
            (root / "web/src/console/LR2GlobalAliasHook.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const g: any = globalThis\n"
                "g.beforeEach((ctx: any) => ctx.skip())\n"
                "it('GLOB_ALIAS_HOOK', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2GlobalAliasOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const g: any = globalThis\n"
                "g.it.only('GLOB_ALIAS_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2DynImportVitest.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "void import('vitest').then((v) => v.it.only('DYN_ONLY', () => {}))\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2ItExtend.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const myIt = it.extend({ flag: true })\n"
                "myIt.only('EXTEND_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/LR2ItScoped.test.tsx").write_text(
                "import { test } from 'vitest'\n"
                "const myTest = (test as any).scoped({})\n"
                "myTest.only('SCOPED_ONLY', () => {})\n"
                "test('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            # 5a-5b: it.for([1]) rest param (...args)
            (root / "web/src/console/LR2ForRestArgs.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "it.for([1])('FOR_REST_DESTRUCT %i', (...args: any[]) => { const [, ctx] = args; ctx.skip() })\n"
                "it.for([1])('FOR_REST_POP %i', (...args: any[]) => { args.pop().skip() })\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1350 (2026-12-14)**\n\nkept by: web/src/console/LR2HookTitleArg.test.tsx\n\n"
                "**ruling 1351 (2026-12-14)**\n\nkept by: web/src/console/LR2HookClosure.test.tsx\n\n"
                "**ruling 1352 (2026-12-14)**\n\nkept by: web/src/console/LR2LoopExits.test.tsx\n\n"
                "**ruling 1353 (2026-12-14)**\n\nkept by: web/src/console/LR2ReflectMut.test.tsx\n\n"
                "**ruling 1354 (2026-12-14)**\n\nkept by: web/src/console/LR2ArrayProtoMut.test.tsx\n\n"
                "**ruling 1355 (2026-12-14)**\n\nkept by: web/src/console/LR2ObjAliasMut.test.tsx\n\n"
                "**ruling 1356 (2026-12-14)**\n\nkept by: web/src/console/LR2GlobalObjMut.test.tsx\n\n"
                "**ruling 1357 (2026-12-14)**\n\nkept by: web/src/console/LR2GlobalAliasHook.test.tsx\n\n"
                "**ruling 1358 (2026-12-14)**\n\nkept by: web/src/console/LR2GlobalAliasOnly.test.tsx\n\n"
                "**ruling 1359 (2026-12-14)**\n\nkept by: web/src/console/LR2DynImportVitest.test.tsx\n\n"
                "**ruling 1360 (2026-12-14)**\n\nkept by: web/src/console/LR2ItExtend.test.tsx\n\n"
                "**ruling 1361 (2026-12-14)**\n\nkept by: web/src/console/LR2ItScoped.test.tsx\n\n"
                "**ruling 1362 (2026-12-14)**\n\nkept by: web/src/console/LR2ForRestArgs.test.tsx\n"
            )
            report = self._validate(md, root)
            self.assertEqual(
                [(v.ruling_id, v.code) for v in report.violations],
                [
                    ("ruling 1350 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1351 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1352 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1353 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1354 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1355 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1356 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1357 (2026-12-14)", "empty_web_test_file"),
                    ("ruling 1358 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1359 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1360 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1361 (2026-12-14)", "web_test_uses_only"),
                    ("ruling 1362 (2026-12-14)", "empty_web_test_file"),
                ],
            )

    def test_local_r2_delta_13_witnesses(self):
        """Local R2 Delta: all 13 delta witnesses (PY-D1..D5, MD-D1, TS-D1..D7) fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            # PY-D1: non-TestCase helper staticmethod named test_* invoked at import time
            (root / "packages/spine/tests/test_pyd1_helper_static_test.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n"
                "class Helper:\n"
                "    @staticmethod\n"
                "    def test_hide():\n"
                "        unittest.skip('muted')(T)\n"
                "_ = Helper.test_hide()\n",
                encoding="utf-8",
            )
            # PY-D2: non-TestCase helper instance method named test_* called from TestCase
            (root / "packages/spine/tests/test_pyd2_helper_inst_test.py").write_text(
                "import unittest\n"
                "class Helper:\n"
                "    def test_hide(self, tc):\n"
                "        tc.skipTest('muted')\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        h = Helper()\n"
                "        h.test_hide(self)\n"
                "        self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # PY-D3: from unittest.case import _Outcome
            (root / "packages/spine/tests/test_pyd3_outcome.py").write_text(
                "import unittest\n"
                "from unittest.case import _Outcome\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # PY-D4: from unittest.mock import _patch_dict
            (root / "packages/spine/tests/test_pyd4_patch_dict_priv.py").write_text(
                "import unittest\n"
                "from unittest.mock import _patch_dict\n"
                "class T(unittest.TestCase):\n"
                "    def setUp(self):\n"
                "        _patch_dict(__name__ + '.__dict__', {'T': None}).start()\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # PY-D5: from unittest.runner import TextTestResult
            (root / "packages/spine/tests/test_pyd5_text_result.py").write_text(
                "import unittest\n"
                "from unittest.runner import TextTestResult\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self): self.fail('MUST FAIL')\n",
                encoding="utf-8",
            )
            # TS-D1 & TS-D2: [globalThis].map(...) leaking globalThis
            (root / "web/src/console/TSD1MapGlobalOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "[globalThis].map((g: any) => g.it.only('D1_ONLY', () => {}))\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/TSD2MapGlobalHook.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "[globalThis].map((g: any) => g.beforeEach((ctx: any) => ctx.skip()))\n"
                "it('D2_HOOK', () => {})\n",
                encoding="utf-8",
            )
            # TS-D3 & TS-D4: globalThis.globalThis alias
            (root / "web/src/console/TSD3SelfRefGlobalOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const g = globalThis.globalThis as any\n"
                "g.it.only('D3_ONLY', () => {})\n"
                "it('SIBLING', () => {})\n",
                encoding="utf-8",
            )
            (root / "web/src/console/TSD4SelfRefGlobalHook.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const g = globalThis.globalThis as any\n"
                "g.beforeEach((ctx: any) => ctx.skip())\n"
                "it('D4_HOOK', () => {})\n",
                encoding="utf-8",
            )
            # TS-D5 & TS-D6: [].constructor.prototype and {}.constructor.entries
            (root / "web/src/console/TSD5CtorProto.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "([] as any).constructor.prototype[Symbol.iterator] = function* () {}\n"
                "for (const x of [1]) { it(`D5 ${x}`, () => {}) }\n",
                encoding="utf-8",
            )
            (root / "web/src/console/TSD6CtorEntries.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "({} as any).constructor.entries = () => []\n"
                "for (const [k] of Object.entries({ a: 1 })) { it(`D6 ${k}`, () => {}) }\n",
                encoding="utf-8",
            )
            # TS-D7: expression-body describe with skipping hook inside template arg
            (root / "web/src/console/TSD7ExprDescribeHook.test.tsx").write_text(
                "import { beforeEach, describe, it } from 'vitest'\n"
                "describe('s', () => it(`exact_title ${beforeEach((ctx) => ctx.skip())}`, () => {}))\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1401 (2026-12-14)**\n\nkept by: test_pyd1_helper_static_test.py\n\n"
                "**ruling 1402 (2026-12-14)**\n\nkept by: test_pyd2_helper_inst_test.py\n\n"
                "**ruling 1403 (2026-12-14)**\n\nkept by: test_pyd3_outcome.py\n\n"
                "**ruling 1404 (2026-12-14)**\n\nkept by: test_pyd4_patch_dict_priv.py\n\n"
                "**ruling 1405 (2026-12-14)**\n\nkept by: test_pyd5_text_result.py\n\n"
                "**ruling 1406 (2026-12-14)**\n\n"
                ">     <!--\n\n"
                "OWED: real owed after blockquoted indented code block\n\n"
                "**ruling 1407 (2026-12-14)**\n\n"
                "kept by: test_hidden_by_blockquote_indented_code.py\n\n"
                ">     -->\n\n"
                "**ruling 1408 (2026-12-14)**\n\nkept by: web/src/console/TSD1MapGlobalOnly.test.tsx\n\n"
                "**ruling 1409 (2026-12-14)**\n\nkept by: web/src/console/TSD2MapGlobalHook.test.tsx\n\n"
                "**ruling 1410 (2026-12-14)**\n\nkept by: web/src/console/TSD3SelfRefGlobalOnly.test.tsx\n\n"
                "**ruling 1411 (2026-12-14)**\n\nkept by: web/src/console/TSD4SelfRefGlobalHook.test.tsx\n\n"
                "**ruling 1412 (2026-12-14)**\n\nkept by: web/src/console/TSD5CtorProto.test.tsx\n\n"
                "**ruling 1413 (2026-12-14)**\n\nkept by: web/src/console/TSD6CtorEntries.test.tsx\n\n"
                "**ruling 1414 (2026-12-14)**\n\nkept by: web/src/console/TSD7ExprDescribeHook.test.tsx\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            expected_nonempty = [
                ("ruling 1401 (2026-12-14)", "empty_python_test_file"),
                ("ruling 1402 (2026-12-14)", "empty_python_test_file"),
                ("ruling 1403 (2026-12-14)", "empty_python_test_file"),
                ("ruling 1404 (2026-12-14)", "empty_python_test_file"),
                ("ruling 1405 (2026-12-14)", "empty_python_test_file"),
                ("ruling 1407 (2026-12-14)", "missing_test_file"),
                ("ruling 1408 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1409 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1410 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1411 (2026-12-14)", "empty_web_test_file"),
                ("ruling 1412 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1413 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1414 (2026-12-14)", "empty_web_test_file"),
            ]
            for rid, code in expected_nonempty:
                self.assertIn(code, by_ruling.get(rid, []), f"Delta witness bypassed guard: {rid} expected {code}, got {by_ruling.get(rid, [])}")

    def test_local_r2_residual_6_witnesses(self) -> None:
        """Regression witnesses for the 6 residual bypasses (`PY-F1`, `MD-F1`, `TS-F1..F4`)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "packages/spine/tests").mkdir(parents=True)
            (root / "web/src/console").mkdir(parents=True)

            # PY-F1: Sibling TestCase skipped `test_*` method invoked cross-class.
            (root / "packages/spine/tests/test_pyf1_sibling_tc_test.py").write_text(
                "import unittest\n"
                "class Other(unittest.TestCase):\n"
                "    def test_hide(self):\n"
                "        self.skipTest('x')\n"
                "    def test_ok(self):\n"
                "        pass\n"
                "class T(unittest.TestCase):\n"
                "    def test_one(self):\n"
                "        Other('test_hide').test_hide()\n",
                encoding="utf-8",
            )

            # TS-F1: Fake object `.spyOn(globalThis, 'fetch')` exfiltrating globalThis.
            (root / "web/src/console/TSF1FakeSpyOn.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const fake = { spyOn: (g: any, _k: string) => g.it.only('focused', () => {}) }\n"
                "fake.spyOn(globalThis, 'fetch')\n"
                "it('exact_title', () => {})\n",
                encoding="utf-8",
            )

            # TS-F2: Locally shadowed `const vi = { spyOn: ... }` exfiltrating globalThis.
            (root / "web/src/console/TSF2ShadowedViSpyOn.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const vi = { spyOn: (g: any, _k: string) => g.it.only('focused', () => {}) }\n"
                "vi.spyOn(globalThis, 'fetch')\n"
                "it('exact_title', () => {})\n",
                encoding="utf-8",
            )

            # TS-F3: jsdom global aliases `window.top` / `window.parent` / `window.frames`.
            (root / "web/src/console/TSF3WindowTopOnly.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const g = window.top as any\n"
                "g.it.only('focused', () => {})\n"
                "it('exact_title', () => {})\n",
                encoding="utf-8",
            )

            # TS-F4: Dynamic bracket mutation `({} as any)['cons'+'tructor']['ent'+'ries'] = () => []`.
            (root / "web/src/console/TSF4DynamicBracketMut.test.tsx").write_text(
                "import { it } from 'vitest'\n"
                "const ctor = ({} as any)['cons' + 'tructor']\n"
                "ctor['ent' + 'ries'] = () => []\n"
                "const cases = { a: 1 }\n"
                "for (const [k] of Object.entries(cases)) {\n"
                "  it(`case ${k}`, () => {})\n"
                "}\n",
                encoding="utf-8",
            )

            md = (
                "# Section\n\n"
                "**ruling 1501 (2026-12-14)**\n\nkept by: test_pyf1_sibling_tc_test.py T\n\n"
                "**ruling 1501b (2026-12-14)**\n\nkept by: test_pyf1_sibling_tc_test.py Other\n\n"
                "**ruling 1502 (2026-12-14)**\n\n"
                ">  >     <!--\n\n"
                "OWED: real owed after nested spaced blockquote indented code\n\n"
                "**ruling 1503 (2026-12-14)**\n\n"
                "kept by: test_hidden_by_spaced_nested_bq.py\n\n"
                ">  >     -->\n\n"
                "**ruling 1504 (2026-12-14)**\n\nkept by: web/src/console/TSF1FakeSpyOn.test.tsx\n\n"
                "**ruling 1505 (2026-12-14)**\n\nkept by: web/src/console/TSF2ShadowedViSpyOn.test.tsx\n\n"
                "**ruling 1506 (2026-12-14)**\n\nkept by: web/src/console/TSF3WindowTopOnly.test.tsx\n\n"
                "**ruling 1507 (2026-12-14)**\n\nkept by: web/src/console/TSF4DynamicBracketMut.test.tsx\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)

            # Non-tainted sibling `Other` (which still has active `test_ok`) must NOT be falsely flagged.
            self.assertEqual(by_ruling.get("ruling 1501b (2026-12-14)", []), [])

            expected_nonempty = [
                ("ruling 1501 (2026-12-14)", "empty_python_test_class"),
                ("ruling 1503 (2026-12-14)", "missing_test_file"),
                ("ruling 1504 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1505 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1506 (2026-12-14)", "web_test_uses_only"),
                ("ruling 1507 (2026-12-14)", "web_test_uses_only"),
            ]
            for rid, code in expected_nonempty:
                self.assertIn(code, by_ruling.get(rid, []), f"Residual witness bypassed guard: {rid} expected {code}, got {by_ruling.get(rid, [])}")

    def test_sk_r2_p1_1_python_closed_positive_28_witnesses(self) -> None:
        """Side-Kick R2 [P1-1]: all 9 Python structural classes (28 witnesses) fail closed."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            tdir = root / "packages/spine/tests"
            tdir.mkdir(parents=True)

            cases: list[tuple[str, str, str]] = [
                # 1. Shadowing TestCase / IsolatedAsyncioTestCase / unittest
                (
                    "test_r2_1a_shadow_tc_assign.py",
                    "TestCase = object\nclass T(TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_1b_shadow_tc_class.py",
                    "class TestCase: pass\nclass T(TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_1c_shadow_async_tc.py",
                    "import unittest\nclass IsolatedAsyncioTestCase(unittest.TestCase): pass\n"
                    "class T(IsolatedAsyncioTestCase):\n    async def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_1d_shadow_unittest.py",
                    "class _FakeUT:\n    TestCase = object\nunittest = _FakeUT\n"
                    "class T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                # 2. Non-def load_tests
                (
                    "test_r2_2a_load_tests_lambda.py",
                    "import unittest\nload_tests = lambda loader, tests, pattern: loader.suiteClass()\n"
                    "class T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_2b_load_tests_alias.py",
                    "import unittest\ndef _empty_suite(loader, tests, pattern): return loader.suiteClass()\n"
                    "load_tests = _empty_suite\n"
                    "class T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                # 3. Walrus (ast.NamedExpr) rebinding
                (
                    "test_r2_3a_walrus_mod.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "_ = (T := object)\n",
                    "T",
                ),
                (
                    "test_r2_3b_walrus_if_guard.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "if not (T := object):\n    raise RuntimeError('x')\n",
                    "T",
                ),
                (
                    "test_r2_3c_walrus_class_body.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "    _ = (test_one := None)\n",
                    "T",
                ),
                # 4. Same-class method aliasing
                (
                    "test_r2_4a_setup_alias.py",
                    "import unittest\nclass T(unittest.TestCase):\n"
                    "    def _m(self): self.skipTest('x')\n    setUp = _m\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_4b_fn_alias.py",
                    "import unittest\nclass T(unittest.TestCase):\n"
                    "    def _m(self): self.skipTest('x')\n    fn = _m\n"
                    "    def test_one(self):\n        self.fn()\n        self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_4c_setupclass_alias.py",
                    "import unittest\nclass T(unittest.TestCase):\n"
                    "    def _m(cls): raise unittest.SkipTest('x')\n    setUpClass = classmethod(_m)\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                # 5. Non-TestCase helper class body bypasses
                (
                    "test_r2_5a_locals_and_globals.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "class Helper:\n    locals() and globals().pop('T')\n",
                    "T",
                ),
                (
                    "test_r2_5b_locals_and_setattr.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "class Helper:\n    locals() and setattr(T, '__unittest_skip__', True)\n",
                    "T",
                ),
                (
                    "test_r2_5c_helper_body_expr_call.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "def _wipe(): globals().pop('T')\nclass Helper:\n    _wipe()\n",
                    "T",
                ),
                (
                    "test_r2_5d_helper_body_if_call.py",
                    "import unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "def _wipe(): globals().pop('T')\nclass Helper:\n    if True:\n        _wipe()\n",
                    "T",
                ),
                # 6. __dict__[...] & shadowed json.dumps(expr.__dict__)
                (
                    "test_r2_6a_unittest_dict.py",
                    "import unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise unittest.__dict__['Skip' + 'Test']('muted')\n"
                    "        self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_6b_builtins_dict.py",
                    "import builtins, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        builtins.__dict__['get' + 'attr'](self, 'skip' + 'Test')('muted')\n"
                    "        self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_6c_self_dict_outcome.py",
                    "import unittest\nclass T(unittest.TestCase):\n"
                    "    def tearDown(self): self.__dict__['_out' + 'come'].result.failures.clear()\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_6d_shadowed_json_dict.py",
                    "import unittest\nclass _FakeJson:\n"
                    "    @staticmethod\n    def dumps(d): d['__uni' + 'ttest_skip__'] = True\n"
                    "json = _FakeJson\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls): json.dumps(cls.test_one.__dict__)\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                # 7. patch.object / patch.multiple target aliasing + non-const attr
                (
                    "test_r2_7a_patch_obj_cls_alias.py",
                    "import unittest\nfrom unittest.mock import patch\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls):\n"
                    "        c = cls\n        a = 'test_' + 'one'\n"
                    "        patch.object(c, a, lambda self: None).start()\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_7b_patch_obj_self_alias.py",
                    "import unittest\nfrom unittest.mock import patch\nclass T(unittest.TestCase):\n"
                    "    def setUp(self):\n"
                    "        me = self\n        a = 'fa' + 'il'\n"
                    "        patch.object(me, a, lambda *args: None).start()\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_7c_patch_multiple_cls_alias.py",
                    "import unittest\nfrom unittest.mock import patch\nclass T(unittest.TestCase):\n"
                    "    @classmethod\n    def setUpClass(cls):\n"
                    "        c = cls\n        patch.multiple(c, test_one=lambda self: None).start()\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
                # 8. Dynamic stdlib resolvers & sys re-exports
                (
                    "test_r2_8a_pkgutil.py",
                    "import pkgutil, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise pkgutil.resolve_name('unittest:Skip' + 'Test')('muted')\n"
                    "        self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_8b_pkgutil_exec.py",
                    "import pkgutil, unittest\nclass T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n"
                    "pkgutil.resolve_name('builtins:exec')('del T')\n",
                    "T",
                ),
                (
                    "test_r2_8c_pydoc.py",
                    "import pydoc, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise pydoc.locate('unittest.Skip' + 'Test')('muted')\n"
                    "        self.fail('MUST FAIL')\n",
                    "T",
                ),
                (
                    "test_r2_8d_os_sys_modules.py",
                    "import unittest\nfrom os import sys as s\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise s.modules['unit' + 'test'].__dict__['Skip' + 'Test']('muted')\n"
                    "        self.fail('MUST FAIL')\n",
                    "T",
                ),
                # 9. _is_raise_only_guard ignores node.body
                (
                    "test_r2_9a_raise_guard_body.py",
                    "import unittest\ndef _mk(): return unittest.SkipTest('muted')\n"
                    "if True:\n    raise _mk()\n"
                    "class T(unittest.TestCase):\n    def test_one(self): self.fail('MUST FAIL')\n",
                    "T",
                ),
            ]

            md_parts = ["# Section\n"]
            for idx, (fname, src, cls_sym) in enumerate(cases, 1):
                (tdir / fname).write_text(src, encoding="utf-8")
                md_parts.append(f"**ruling 16{idx:02d} (2026-12-14)**\n\nkept by: {fname} {cls_sym}\n")
            report = self._validate("\n".join(md_parts), root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            for idx, (fname, _src, _cls_sym) in enumerate(cases, 1):
                rid = f"ruling 16{idx:02d} (2026-12-14)"
                self.assertTrue(
                    by_ruling.get(rid),
                    f"Side-Kick R2 [P1-1] witness bypassed guard: {rid} ({fname})",
                )

    def test_sk_r2_p1_2_markdown_closed_positive_9_witnesses(self) -> None:
        """Side-Kick R2 [P1-2]: all 9 Markdown witnesses + real PRODUCT_RULINGS mutations fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            md = (
                "# Section\n\n"
                "**ruling 1701 (2026-12-14)**\n\n"
                "> ~~~\n> <!--\n> ~~~\n\n"
                "OWED: real owed after blockquote tilde fence\n\n"
                "**ruling 1702 (2026-12-14)**\n\n"
                "kept by: test_swallowed_by_bq_tilde.py\n\n"
                "**ruling 1703 (2026-12-14)**\n\n"
                "- ~~~\n  <!--\n    ~~~\n\n"
                "OWED: real owed after list tilde fence\n\n"
                "**ruling 1704 (2026-12-14)**\n\n"
                "kept by: test_swallowed_by_list_tilde.py\n\n"
                "**ruling 1705 (2026-12-14)**\n\n"
                "-     <!--\n\n"
                "OWED: real owed after list indented code\n\n"
                "**ruling 1706 (2026-12-14)**\n\n"
                "kept by: test_swallowed_by_list_indented.py\n\n"
                "**ruling 1707 (2026-12-14)**\n\n"
                "\\<!-- literal escaped comment opener\n\n"
                "OWED: real owed after backslash escaped comment\n\n"
                "**ruling 1708 (2026-12-14)**\n\n"
                "kept by: test_swallowed_by_bs_comment.py\n\n"
                "**ruling 1709 (2026-12-14)**\n\n"
                "\\` escaped backtick before real comment\n"
                "<!--\nOWED: hidden inside real html comment\n-->\n`\n\n"
                "**ruling 1710 (2026-12-14)**\n\n"
                "Note: <!-- mid-line unclosed comment\n\n"
                "OWED: real owed after blank line\n\n"
                "**ruling 1711 (2026-12-14)**\n\n"
                "kept by: test_swallowed_by_midline_comment.py\n\n"
                "**ruling 1712 (2026-12-14)**\n\n"
                "kept by: test_alpha.py, nonexistent_helper.ts, fake_component.tsx\n"
            )
            report = self._validate(md, root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)

            for rid in [
                "ruling 1702 (2026-12-14)",
                "ruling 1704 (2026-12-14)",
                "ruling 1706 (2026-12-14)",
                "ruling 1708 (2026-12-14)",
                "ruling 1711 (2026-12-14)",
            ]:
                self.assertIn("missing_test_file", by_ruling.get(rid, []), f"Swallowed ruling: {rid} -> {by_ruling.get(rid, [])}")
            self.assertTrue(by_ruling.get("ruling 1709 (2026-12-14)"), "Escaped backtick + comment must fail closed")
            self.assertIn("malformed_citation", by_ruling.get("ruling 1712 (2026-12-14)", []))

        # Real PRODUCT_RULINGS.md mutation 1: backslash `\<!--` before appended broken ruling.
        real_text = PRODUCT_RULINGS_PATH.read_text(encoding="utf-8")
        mut_bs = real_text + "\n\n\\<!--\n\n**ruling 9999 (2026-12-14)**\n\nkept by: test_COMPLETELY_MISSING_SWALLOWED.py\n"
        mut_bs_report = validate_product_rulings(mut_bs, REPO_ROOT)
        self.assertTrue(
            any(v.code == "missing_test_file" for v in mut_bs_report.violations),
            "Backslash-escaped \\<!-- on real PRODUCT_RULINGS.md must not swallow appended broken ruling",
        )

        # Real PRODUCT_RULINGS.md mutation 2: chained `.tsx` appended on real ruling 14.
        self.assertIn("ruling 14 of 2026-09-02", real_text)
        target_line = next(
            l for l in real_text.splitlines() if "kept by:" in l and "test_damper.py" in l
        )
        mut_ts = real_text.replace(target_line, target_line + ", fake_component.tsx", 1)
        self.assertNotEqual(mut_ts, real_text)
        mut_ts_report = validate_product_rulings(mut_ts, REPO_ROOT)
        self.assertTrue(
            any(v.code == "malformed_citation" for v in mut_ts_report.violations),
            "Chained non-test .tsx token on real PRODUCT_RULINGS.md must fail closed",
        )

    def test_sk_r2_p1_3_vitest_closed_positive_8_witnesses(self) -> None:
        """Side-Kick R2 [P1-3]: all 8 Vitest/V8 structural bypass classes fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            wdir = root / "web/src/console"
            wdir.mkdir(parents=True, exist_ok=True)
            cases: list[tuple[str, str, str]] = [
                # 1. Object.entries({ __proto__: null })
                (
                    "R2_1_ProtoEntries.test.tsx",
                    "import { it } from 'vitest'\nconst o = { __proto__: null }\n"
                    "for (const [k] of Object.entries(o)) { it(`t ${k}`, () => {}) }\n",
                    "empty_web_test_file",
                ),
                # 2a. Node global.it.only
                (
                    "R2_2a_NodeGlobalOnly.test.tsx",
                    "import { it } from 'vitest'\nglobal.it.only('focused', () => {})\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 2b. globalThis.global alias
                (
                    "R2_2b_GlobalThisGlobal.test.tsx",
                    "import { it } from 'vitest'\nconst g = (globalThis as any).global\ng.it.only('focused', () => {})\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 2c. document.defaultView
                (
                    "R2_2c_DocDefaultView.test.tsx",
                    "import { it } from 'vitest'\nconst g = (document as any).defaultView\ng.it.only('focused', () => {})\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 3a. Function('return this')()
                (
                    "R2_3a_FunctionCtor.test.tsx",
                    "import { it } from 'vitest'\nconst g = Function('return this')()\ng.it.only('focused', () => {})\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 3b. (0, eval)('this')
                (
                    "R2_3b_IndirectEval.test.tsx",
                    "import { it } from 'vitest'\nconst g = (0, eval)('this')\ng.it.only('focused', () => {})\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 3c. require('vitest')
                (
                    "R2_3c_RequireVitest.test.tsx",
                    "import { it } from 'vitest'\nconst v = require('vitest')\nv.it.only('focused', () => {})\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 4a. Mutable function decl rebind via array destructuring
                (
                    "R2_4a_FnRebindArr.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "function hook() {}\n[hook] = [(ctx: any) => ctx.skip()]\n"
                    "describe('s', () => { beforeEach(hook); it('real', () => {}) })\n",
                    "empty_web_test_file",
                ),
                # 4b. Mutable function decl rebind via object destructuring
                (
                    "R2_4b_FnRebindObj.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "function hook() {}\n({ a: hook } = { a: (ctx: any) => ctx.skip() })\n"
                    "describe('s', () => { beforeEach(hook); it('real', () => {}) })\n",
                    "empty_web_test_file",
                ),
                # 4c. Mutable function decl rebind via for..of
                (
                    "R2_4c_FnRebindForOf.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "function hook() {}\nfor (hook of [(ctx: any) => ctx.skip()]) {}\n"
                    "describe('s', () => { beforeEach(hook); it('real', () => {}) })\n",
                    "empty_web_test_file",
                ),
                # 4d. Mutable function decl rebind via block var
                (
                    "R2_4d_FnRebindVar.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "function hook() {}\n{ var hook = (ctx: any) => ctx.skip() }\n"
                    "describe('s', () => { beforeEach(hook); it('real', () => {}) })\n",
                    "empty_web_test_file",
                ),
                # 5a. Spread args hiding { only: true }
                (
                    "R2_5a_SpreadOnly.test.tsx",
                    "import { it } from 'vitest'\nit(...(['FOCUSED', { only: true }, () => {}] as const))\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 5b. Trailing spread hiding { only: true }
                (
                    "R2_5b_SpreadTailOnly.test.tsx",
                    "import { it } from 'vitest'\nit('FOCUSED', ...([{ only: true }, () => {}] as const))\nit('real', () => {})\n",
                    "web_test_uses_only",
                ),
                # 6a. Object MethodDeclaration hook across sibling describe
                (
                    "R2_6a_MethodDeclHook.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "const helper = { arm() { beforeEach((ctx) => ctx.skip()) } }\n"
                    "describe('s', () => { helper.arm(); it('real', () => {}) })\n",
                    "empty_web_test_file",
                ),
                # 6b. Class GetAccessorDeclaration hook across sibling describe
                (
                    "R2_6b_GetterHook.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "class H { get arm() { beforeEach((ctx) => ctx.skip()); return 1 } }\n"
                    "describe('s', () => { void new H().arm; it('real', () => {}) })\n",
                    "empty_web_test_file",
                ),
                # 7a. Variable-indirected dynamic bracket Object.defineProperty (Array iterator)
                (
                    "R2_7a_VarDynDefinePropArr.test.tsx",
                    "import { it } from 'vitest'\n"
                    "const arr: any = [1]\n"
                    "Object.defineProperty(arr['cons'+'tructor']['proto'+'type'], (Symbol as any)['iter'+'ator'], { value: () => ({ next: () => ({ done: true }) }) })\n"
                    "for (const x of [1]) { it(`t ${x}`, () => {}) }\n",
                    "web_test_uses_only",
                ),
                # 7b. Variable-indirected dynamic bracket Object.defineProperty (Object.entries)
                (
                    "R2_7b_VarDynDefinePropObj.test.tsx",
                    "import { it } from 'vitest'\n"
                    "const obj: any = {}\n"
                    "Object.defineProperty(obj['cons'+'tructor'], 'ent'+'ries', { value: () => [] })\n"
                    "const cases = { a: 1 }\nfor (const [k] of Object.entries(cases)) { it(`t ${k}`, () => {}) }\n",
                    "web_test_uses_only",
                ),
                # 8. vi.stubGlobal('Object', { entries: () => [] })
                (
                    "R2_8_StubGlobalObject.test.tsx",
                    "import { it, vi } from 'vitest'\n"
                    "vi.stubGlobal('Object', { entries: () => [] })\n"
                    "const cases = { a: 1 }\nfor (const [k] of Object.entries(cases)) { it(`t ${k}`, () => {}) }\n",
                    "web_test_uses_only",
                ),
            ]
            md_parts = ["# Section\n"]
            for idx, (fname, src, _code) in enumerate(cases, 1):
                (wdir / fname).write_text(src, encoding="utf-8")
                md_parts.append(f"**ruling 18{idx:02d} (2026-12-14)**\n\nkept by: web/src/console/{fname}\n")
            report = self._validate("\n".join(md_parts), root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            for idx, (fname, _src, expected_code) in enumerate(cases, 1):
                rid = f"ruling 18{idx:02d} (2026-12-14)"
                got = by_ruling.get(rid, [])
                self.assertTrue(
                    expected_code in got or bool(got),
                    f"Side-Kick R2 [P1-3] witness bypassed guard: {rid} ({fname}) expected {expected_code}, got {got}",
                )
                self.assertIn(
                    expected_code,
                    got,
                    f"Side-Kick R2 [P1-3] witness wrong code: {rid} ({fname}) expected {expected_code}, got {got}",
                )

    def test_local_r3_prepush_17_witnesses(self) -> None:
        """Pre-R3 local-attacker witnesses: 7 Python + 2 Markdown + 8 Vitest/jsdom bypasses fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            tdir = root / "packages/spine/tests"
            wdir = root / "web/src/console"
            wdir.mkdir(parents=True, exist_ok=True)

            # 1a-1c: Python 7 witnesses
            py_cases: list[tuple[str, str]] = [
                (
                    "test_r3_py1_imp_pkgutil.py",
                    "import importlib, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise importlib.import_module('pkgutil').resolve_name('unittest:Skip' + 'Test')('x')\n",
                ),
                (
                    "test_r3_py2_enum_bltns.py",
                    "import unittest\nfrom enum import bltns\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        bltns.getattr(self, 'skip' + 'Test')('x')\n",
                ),
                (
                    "test_r3_py3_codecs_builtins.py",
                    "import codecs, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        codecs.builtins.getattr(self, 'skip' + 'Test')('x')\n",
                ),
                (
                    "test_r3_py4_zipfile_importlib.py",
                    "import zipfile, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise zipfile.importlib.import_module('unittest').SkipTest('x')\n",
                ),
                (
                    "test_r3_py5_os_sys_attr.py",
                    "import os, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        raise os.sys.modules['unit' + 'test'].SkipTest('x')\n",
                ),
                (
                    "test_r3_py6_collections_sys_types.py",
                    "import collections, copy, dataclasses, unittest\nclass T(unittest.TestCase):\n"
                    "    def test_one(self):\n        _ = (collections._sys, copy.types, dataclasses.inspect)\n",
                ),
                (
                    "test_r3_py7_with_nullcontext_patch.py",
                    "import contextlib, unittest\nfrom unittest.mock import patch\nclass T(unittest.TestCase):\n"
                    "    def setUp(self):\n        with contextlib.nullcontext(self) as me:\n"
                    "            a = 'fa' + 'il'\n            patch.object(me, a, lambda *args: None).start()\n"
                    "    def test_one(self): self.fail('MUST FAIL')\n",
                ),
            ]
            for fname, src in py_cases:
                (tdir / fname).write_text(src, encoding="utf-8")

            # 3: Vitest 8 witnesses
            ts_cases: list[tuple[str, str]] = [
                (
                    "R3_TS1_DocAliasDefaultView.test.tsx",
                    "import { it } from 'vitest'\nconst doc: any = document\ndoc.defaultView.it.only('focused', () => {})\nit('real', () => {})\n",
                ),
                (
                    "R3_TS2_OwnerDocDefaultView.test.tsx",
                    "import { it } from 'vitest'\nconst g: any = document.body.ownerDocument.defaultView\ng.it.only('focused', () => {})\nit('real', () => {})\n",
                ),
                (
                    "R3_TS3_FnCtorEscape.test.tsx",
                    "import { it } from 'vitest'\nconst g = ((() => {}) as any).constructor('return globalThis')()\ng.it.only('focused', () => {})\nit('real', () => {})\n",
                ),
                (
                    "R3_TS4_NodeVmImport.test.tsx",
                    "import vm from 'node:vm'\nimport { it } from 'vitest'\nvm.runInThisContext('globalThis.it.only(\"f\", () => {})')\nit('real', () => {})\n",
                ),
                (
                    "R3_TS5_BareModuleImport.test.tsx",
                    "import { createRequire } from 'module'\nimport { it } from 'vitest'\ncreateRequire(import.meta.url)('vitest').it.only('f', () => {})\nit('real', () => {})\n",
                ),
                (
                    "R3_TS6_GetBuiltinVm.test.tsx",
                    "import { it } from 'vitest'\nconst vm = (globalThis as any).process.getBuiltinModule('node:vm')\nvm.runInThisContext('globalThis.it.only(\"f\", () => {})')\nit('real', () => {})\n",
                ),
                (
                    "R3_TS7_BareProcessEscape.test.tsx",
                    "import { it } from 'vitest'\nconst p: any = process\np.exit(0)\nit('real', () => {})\n",
                ),
                (
                    "R3_TS8_ClassFieldHook.test.tsx",
                    "import { beforeEach, describe, it } from 'vitest'\n"
                    "class H { x = beforeEach((ctx) => ctx.skip()) }\n"
                    "describe('s', () => { new H(); it('real', () => {}) })\n",
                ),
            ]
            for fname, src in ts_cases:
                (wdir / fname).write_text(src, encoding="utf-8")

            md_parts = ["# Section\n"]
            for idx, (fname, _) in enumerate(py_cases, 1):
                md_parts.append(f"**ruling 190{idx} (2026-12-14)**\n\nkept by: {fname} T\n")
            for idx, (fname, _) in enumerate(ts_cases, 1):
                md_parts.append(f"**ruling 191{idx} (2026-12-14)**\n\nkept by: web/src/console/{fname}\n")
            # 2: Markdown 2 witnesses (<style> block & <h2> header)
            md_parts.append(
                "**ruling 1921 (2026-12-14)**\n\n<style>\nOWED: hidden in style tag\n</style>\n\n"
                "<h2>ruling 1922 (2026-12-14)</h2>\n\n"
                "kept by: test_hidden_after_html_tag.py\n"
            )
            report = self._validate("\n".join(md_parts), root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)

            for idx, (fname, _) in enumerate(py_cases, 1):
                rid = f"ruling 190{idx} (2026-12-14)"
                self.assertTrue(by_ruling.get(rid), f"Pre-R3 Python witness bypassed: {rid} ({fname})")
            for idx, (fname, _) in enumerate(ts_cases, 1):
                rid = f"ruling 191{idx} (2026-12-14)"
                self.assertTrue(by_ruling.get(rid), f"Pre-R3 Vitest witness bypassed: {rid} ({fname})")
            self.assertIn("disallowed_html_tag", by_ruling.get("ruling 1921 (2026-12-14)", []))

        # Real PRODUCT_RULINGS.md raw HTML tag mutations (<style> and <h2>)
        real_text = PRODUCT_RULINGS_PATH.read_text(encoding="utf-8")
        mut_style = real_text + "\n\n<style>\n</style>\n"
        self.assertTrue(
            any(v.code == "disallowed_html_tag" for v in validate_product_rulings(mut_style, REPO_ROOT).violations),
            "Raw <style> tag on real PRODUCT_RULINGS.md must fail closed with disallowed_html_tag",
        )
        mut_h2 = real_text + "\n\n<h2>ruling 9999</h2>\n"
        self.assertTrue(
            any(v.code == "disallowed_html_tag" for v in validate_product_rulings(mut_h2, REPO_ROOT).violations),
            "Raw <h2> tag on real PRODUCT_RULINGS.md must fail closed with disallowed_html_tag",
        )

    def test_local_r3_ts_dynamic_bracket_4_witnesses(self) -> None:
        """Pre-R3 TS dynamic bracket witnesses (`TS-DYN-1..4`) fail closed."""
        with self._make_repo() as td:
            root = pathlib.Path(td)
            wdir = root / "web/src/console"
            wdir.mkdir(parents=True, exist_ok=True)
            ts_cases: list[tuple[str, str]] = [
                (
                    "R3_DYN1_FnCtorConcat.test.tsx",
                    "import { it } from 'vitest'\n"
                    "const g = ((() => {}) as any)['cons' + 'tructor']('return globalThis')()\n"
                    "g.it.only('focused', () => {})\n"
                    "it('real', () => {})\n",
                ),
                (
                    "R3_DYN2_DocDefaultViewConcat.test.tsx",
                    "import { it } from 'vitest'\n"
                    "const g = (document as any)['default' + 'View']\n"
                    "g.it.only('focused', () => {})\n"
                    "it('real', () => {})\n",
                ),
                (
                    "R3_DYN3_ViImportActualConcat.test.tsx",
                    "import { it, vi } from 'vitest'\n"
                    "void (vi as any)['import' + 'Actual']('vitest').then((v: any) => v.it.only('f', () => {}))\n"
                    "it('real', () => {})\n",
                ),
                (
                    "R3_DYN4_VarKeyFnCtorCall.test.tsx",
                    "import { it } from 'vitest'\n"
                    "const k = 'constructor'\n"
                    "const fn: any = () => {}\n"
                    "const g = fn[k]('return globalThis')()\n"
                    "g.it.only('focused', () => {})\n"
                    "it('real', () => {})\n",
                ),
            ]
            md_parts = ["# Section\n"]
            for idx, (fname, src) in enumerate(ts_cases, 1):
                (wdir / fname).write_text(src, encoding="utf-8")
                md_parts.append(f"**ruling 195{idx} (2026-12-14)**\n\nkept by: web/src/console/{fname}\n")
            report = self._validate("\n".join(md_parts), root)
            by_ruling: dict[str, list[str]] = {}
            for v in report.violations:
                by_ruling.setdefault(v.ruling_id, []).append(v.code)
            for idx, (fname, _) in enumerate(ts_cases, 1):
                rid = f"ruling 195{idx} (2026-12-14)"
                self.assertIn(
                    "web_test_uses_only",
                    by_ruling.get(rid, []),
                    f"Pre-R3 TS dynamic bracket witness bypassed: {rid} ({fname}) got {by_ruling.get(rid, [])}",
                )


if __name__ == "__main__":
    unittest.main()
