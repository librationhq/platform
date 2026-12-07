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


# ── what a screen calls, parsed via the TypeScript Compiler API (#812) ─────
_SCREEN_CALLS_JS = r"""
const readline = require('node:readline');
const ts = require('typescript');

const PARAM_SENTINEL = '\0PARAM';

function collectBindingNames(nameNode, out) {
  if (ts.isIdentifier(nameNode)) {
    out.push(nameNode.text);
  } else if (ts.isObjectBindingPattern(nameNode) || ts.isArrayBindingPattern(nameNode)) {
    for (const el of nameNode.elements) {
      if (ts.isBindingElement(el)) collectBindingNames(el.name, out);
    }
  }
}

function unwrapTypeExpr(node) {
  let cur = node;
  while (
    cur &&
    (ts.isParenthesizedExpression(cur) ||
      ts.isAsExpression(cur) ||
      ts.isSatisfiesExpression(cur) ||
      ts.isNonNullExpression(cur) ||
      ts.isTypeAssertionExpression(cur))
  ) {
    cur = cur.expression;
  }
  return cur;
}

function isAssignmentOp(kind) {
  return (
    kind >= ts.SyntaxKind.FirstAssignment &&
    kind <= ts.SyntaxKind.LastAssignment
  );
}

function rootIdentifierOfAccess(expr) {
  let cur = unwrapTypeExpr(expr);
  while (
    cur &&
    (ts.isPropertyAccessExpression(cur) || ts.isElementAccessExpression(cur))
  ) {
    cur = unwrapTypeExpr(cur.expression);
  }
  return cur && ts.isIdentifier(cur) ? cur : null;
}

function isAmbient(node) {
  return (ts.getCombinedModifierFlags(node) & ts.ModifierFlags.Ambient) !== 0;
}

function isFunctionLike(node) {
  return (
    ts.isFunctionDeclaration(node) ||
    ts.isFunctionExpression(node) ||
    ts.isArrowFunction(node) ||
    ts.isMethodDeclaration(node) ||
    ts.isGetAccessorDeclaration(node) ||
    ts.isSetAccessorDeclaration(node) ||
    ts.isConstructorDeclaration(node) ||
    ts.isClassStaticBlockDeclaration(node)
  );
}

function isTypeOnlyNode(node) {
  return (
    ts.isTypeNode(node) ||
    ts.isInterfaceDeclaration(node) ||
    ts.isTypeAliasDeclaration(node) ||
    ts.isTypeParameterDeclaration(node) ||
    ts.isMethodSignature(node) ||
    ts.isPropertySignature(node) ||
    ts.isCallSignatureDeclaration(node) ||
    ts.isConstructSignatureDeclaration(node) ||
    ts.isIndexSignatureDeclaration(node)
  );
}

function isSessionModule(modSpec) {
  return (
    (modSpec.startsWith('./') || modSpec.startsWith('../')) &&
    /(?:^|\/)session(?:\.(?:[cm]?[tj]sx?))?$/.test(modSpec)
  );
}

function makeEnv(parent, isFunctionScope, paramEnv = null) {
  return { parent, isFunctionScope, paramEnv, bindings: new Map() };
}

function nearestFunctionEnv(env) {
  let cur = env;
  while (cur && !cur.isFunctionScope) cur = cur.parent;
  return cur || env;
}

function lookup(env, name) {
  let cur = env;
  while (cur) {
    if (cur.bindings.has(name)) return cur.bindings.get(name);
    cur = cur.parent;
  }
  return null;
}

function isDeclVisible(declEnd, declEnv, usePos, useEnv, declNode = null, useNode = null) {
  if (declEnv && nearestFunctionEnv(useEnv) !== nearestFunctionEnv(declEnv)) {
    return true;
  }
  if (declNode && useNode) {
    const lca = lowestCommonAncestor(declNode, useNode);
    if (lca && isMutuallyExclusive(declNode, useNode, lca) && !hasCommonLoopInSameFn(declNode, useNode)) {
      return false;
    }
  }
  if (declEnd === undefined) return true;
  return declEnd <= usePos;
}

function getStaticPropName(nameNode) {
  if (!nameNode) return null;
  if (
    ts.isIdentifier(nameNode) ||
    ts.isStringLiteral(nameNode) ||
    ts.isNoSubstitutionTemplateLiteral(nameNode)
  ) {
    return nameNode.text;
  }
  if (ts.isComputedPropertyName(nameNode)) {
    const keyExpr = unwrapTypeExpr(nameNode.expression);
    if (
      keyExpr &&
      (ts.isStringLiteral(keyExpr) || ts.isNoSubstitutionTemplateLiteral(keyExpr))
    ) {
      return keyExpr.text;
    }
  }
  return null;
}

function isReactWrapperCallee(env, callee) {
  const inner = unwrapTypeExpr(callee);
  if (!inner) return false;
  const wrappers = new Set(['useCallback', 'memo', 'forwardRef']);
  if (ts.isIdentifier(inner)) {
    if (!wrappers.has(inner.text)) return false;
    const b = lookup(env, inner.text);
    return b === null || b.kind === 'other';
  }
  if (ts.isPropertyAccessExpression(inner) && wrappers.has(inner.name.text)) {
    const obj = unwrapTypeExpr(inner.expression);
    if (obj && ts.isIdentifier(obj)) {
      const b = lookup(env, obj.text);
      return (b === null && obj.text === 'React') || (b !== null && b.kind === 'other');
    }
  }
  return false;
}

function unwrapReactWrapper(node, env) {
  let cur = unwrapTypeExpr(node);
  while (
    cur &&
    ts.isCallExpression(cur) &&
    cur.arguments.length >= 1 &&
    isReactWrapperCallee(env, cur.expression)
  ) {
    cur = unwrapTypeExpr(cur.arguments[0]);
  }
  return cur;
}

function extractObjPropExpr(expr, propName) {
  if (!expr) return null;
  const obj = unwrapTypeExpr(expr);
  if (!obj || !ts.isObjectLiteralExpression(obj)) return null;
  let found = null;
  for (const prop of obj.properties) {
    if (ts.isSpreadAssignment(prop)) {
      const nested = extractObjPropExpr(prop.expression, propName);
      if (nested !== null) found = nested;
      else found = null;
    } else if (ts.isPropertyAssignment(prop)) {
      const pname = getStaticPropName(prop.name);
      if (pname === null) found = null;
      else if (pname === propName) found = prop.initializer;
    } else if (ts.isShorthandPropertyAssignment(prop)) {
      if (prop.name.text === propName) found = prop.name;
    } else if (ts.isMethodDeclaration(prop)) {
      const pname = getStaticPropName(prop.name);
      if (pname === null) found = null;
      else if (pname === propName) found = prop;
    } else {
      const pname = getStaticPropName(prop.name);
      if (pname === null || pname === propName) found = null;
    }
  }
  return found;
}

function staticTruthiness(expr, env) {
  const inner = unwrapTypeExpr(expr);
  if (!inner) return null;
  if (ts.isStringLiteral(inner) || ts.isNoSubstitutionTemplateLiteral(inner)) {
    return { truthy: inner.text.length > 0, nullish: false };
  }
  if (ts.isTemplateExpression(inner)) {
    if (inner.head.text.length > 0 || inner.templateSpans.some((s) => s.literal.text.length > 0)) {
      return { truthy: true, nullish: false };
    }
    return { truthy: null, nullish: false };
  }
  if (inner.kind === ts.SyntaxKind.TrueKeyword) return { truthy: true, nullish: false };
  if (inner.kind === ts.SyntaxKind.FalseKeyword) return { truthy: false, nullish: false };
  if (inner.kind === ts.SyntaxKind.NullKeyword) return { truthy: false, nullish: true };
  if (ts.isNumericLiteral(inner)) {
    const n = Number(inner.text);
    return { truthy: n !== 0 && !Number.isNaN(n), nullish: false };
  }
  if (ts.isBigIntLiteral(inner)) {
    const raw = inner.text.replace(/_/g, '').replace(/n$/i, '');
    try {
      const n = BigInt(raw);
      return { truthy: n !== 0n, nullish: false };
    } catch {
      return null;
    }
  }
  if (ts.isPrefixUnaryExpression(inner)) {
    if (inner.operator === ts.SyntaxKind.ExclamationToken) {
      const sub = staticTruthiness(inner.operand, env);
      if (sub && sub.truthy !== null) {
        return { truthy: !sub.truthy, nullish: false };
      }
      return { truthy: null, nullish: false };
    }
    if (inner.operator === ts.SyntaxKind.MinusToken || inner.operator === ts.SyntaxKind.PlusToken) {
      const opInner = unwrapTypeExpr(inner.operand);
      if (opInner && ts.isNumericLiteral(opInner)) {
        const n = Number(opInner.text);
        return { truthy: n !== 0 && !Number.isNaN(n), nullish: false };
      }
      if (opInner && ts.isBigIntLiteral(opInner)) {
        const raw = opInner.text.replace(/_/g, '').replace(/n$/i, '');
        try {
          const n = BigInt(raw);
          return { truthy: n !== 0n, nullish: false };
        } catch {
          return null;
        }
      }
    }
  }
  if (ts.isVoidExpression(inner)) return { truthy: false, nullish: true };
  if (ts.isIdentifier(inner) && inner.text === 'undefined' && lookup(env, 'undefined') === null) {
    return { truthy: false, nullish: true };
  }
  if (ts.isIdentifier(inner) && inner.text === 'NaN' && lookup(env, 'NaN') === null) {
    return { truthy: false, nullish: false };
  }
  if (
    ts.isObjectLiteralExpression(inner) ||
    ts.isArrayLiteralExpression(inner) ||
    ts.isArrowFunction(inner) ||
    ts.isFunctionExpression(inner)
  ) {
    return { truthy: true, nullish: false };
  }
  return null;
}

function hasOptionalChainRoot(expr) {
  let cur = expr;
  while (cur) {
    if (
      ts.isCallExpression(cur) ||
      ts.isPropertyAccessExpression(cur) ||
      ts.isElementAccessExpression(cur)
    ) {
      if (cur.questionDotToken) return true;
      cur = cur.expression;
    } else if (ts.isNonNullExpression(cur)) {
      cur = cur.expression;
    } else {
      break;
    }
  }
  return false;
}

function extractTemplateText(node) {
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
    return node.text;
  }
  if (ts.isTemplateExpression(node)) {
    let out = node.head.text;
    for (const span of node.templateSpans) {
      out += '{}' + span.literal.text;
    }
    return out;
  }
  return null;
}

function lowestCommonAncestor(a, b) {
  const ancestors = new Set();
  for (let cur = a; cur; cur = cur.parent) ancestors.add(cur);
  for (let cur = b; cur; cur = cur.parent) {
    if (ancestors.has(cur)) return cur;
  }
  return null;
}

function childUnder(node, ancestor) {
  let cur = node;
  while (cur && cur.parent !== ancestor) cur = cur.parent;
  return cur;
}

function stmtTerminates(stmt) {
  if (!stmt) return false;
  if (
    ts.isBreakStatement(stmt) ||
    ts.isReturnStatement(stmt) ||
    ts.isThrowStatement(stmt) ||
    ts.isContinueStatement(stmt)
  ) {
    return true;
  }
  if (ts.isBlock(stmt)) {
    for (const s of stmt.statements) {
      if (stmtTerminates(s)) return true;
    }
    return false;
  }
  if (ts.isIfStatement(stmt)) {
    return (
      Boolean(stmt.elseStatement) &&
      stmtTerminates(stmt.thenStatement) &&
      stmtTerminates(stmt.elseStatement)
    );
  }
  if (ts.isTryStatement(stmt)) {
    if (stmt.finallyBlock && stmtTerminates(stmt.finallyBlock)) return true;
    return (
      stmtTerminates(stmt.tryBlock) &&
      (!stmt.catchClause || stmtTerminates(stmt.catchClause.block))
    );
  }
  return false;
}

function isMutuallyExclusive(writeNode, useNode, lca) {
  if (!lca) return false;
  const wChild = childUnder(writeNode, lca);
  const uChild = childUnder(useNode, lca);
  if (!wChild || !uChild || wChild === uChild) return false;
  if (ts.isIfStatement(lca)) {
    return (
      (wChild === lca.thenStatement && uChild === lca.elseStatement) ||
      (wChild === lca.elseStatement && uChild === lca.thenStatement)
    );
  }
  if (ts.isConditionalExpression(lca)) {
    return (
      (wChild === lca.whenTrue && uChild === lca.whenFalse) ||
      (wChild === lca.whenFalse && uChild === lca.whenTrue)
    );
  }
  if (ts.isTryStatement(lca)) {
    return wChild === lca.catchClause && uChild === lca.tryBlock;
  }
  if (ts.isForInStatement(lca) || ts.isForOfStatement(lca)) {
    return wChild === lca.initializer && uChild === lca.expression;
  }
  if (ts.isCaseBlock(lca)) {
    const wIdx = lca.clauses.indexOf(wChild);
    const uIdx = lca.clauses.indexOf(uChild);
    if (wIdx < 0 || uIdx < 0) return false;
    if (wIdx > uIdx) return true;
    for (let i = wIdx; i < uIdx; i++) {
      if (lca.clauses[i].statements.some((s) => stmtTerminates(s))) {
        return true;
      }
    }
    return false;
  }
  return false;
}

function isUnconditionalUpTo(node, ancestor) {
  let cur = node;
  while (cur && cur !== ancestor) {
    const p = cur.parent;
    if (!p) return false;
    if (ts.isIfStatement(p) && (cur === p.thenStatement || cur === p.elseStatement)) {
      return false;
    }
    if (ts.isConditionalExpression(p) && (cur === p.whenTrue || cur === p.whenFalse)) {
      return false;
    }
    if (ts.isBinaryExpression(p) && cur === p.right) {
      const op = p.operatorToken.kind;
      if (
        op === ts.SyntaxKind.AmpersandAmpersandToken ||
        op === ts.SyntaxKind.BarBarToken ||
        op === ts.SyntaxKind.QuestionQuestionToken ||
        op === ts.SyntaxKind.AmpersandAmpersandEqualsToken ||
        op === ts.SyntaxKind.BarBarEqualsToken ||
        op === ts.SyntaxKind.QuestionQuestionEqualsToken
      ) {
        return false;
      }
      if (
        op === ts.SyntaxKind.EqualsToken &&
        p.parent &&
        (ts.isArrayLiteralExpression(p.parent) || ts.isPropertyAssignment(p.parent))
      ) {
        return false;
      }
    }
    if (ts.isWhileStatement(p) && cur === p.statement) return false;
    if (ts.isDoStatement(p) && cur === p.statement) return false;
    if (ts.isForStatement(p) && cur !== p.initializer) return false;
    if (ts.isForInStatement(p) || ts.isForOfStatement(p)) {
      if (cur !== p.initializer || p !== ancestor) return false;
    }
    if (ts.isLabeledStatement(p)) return false;
    if (ts.isSwitchStatement(p) && cur !== p.expression) return false;
    if ((ts.isCaseClause(p) || ts.isDefaultClause(p)) && p !== ancestor) {
      return false;
    }
    if (ts.isCatchClause(p)) return false;
    if (ts.isTryStatement(p) && cur === p.tryBlock) return false;
    if (isFunctionLike(p) || ts.isModuleBlock(p)) return false;
    if (
      ts.isPropertyDeclaration(p) &&
      cur === p.initializer &&
      (ts.getCombinedModifierFlags(p) & ts.ModifierFlags.Static) === 0
    ) {
      return false;
    }
    if (
      (ts.isCallExpression(p) && cur !== p.expression && hasOptionalChainRoot(p)) ||
      (ts.isElementAccessExpression(p) && cur === p.argumentExpression && hasOptionalChainRoot(p)) ||
      ((ts.isCallExpression(p) ||
        ts.isPropertyAccessExpression(p) ||
        ts.isElementAccessExpression(p)) &&
        p.questionDotToken &&
        cur !== p.expression)
    ) {
      return false;
    }
    if (ts.isBindingElement(p) && cur === p.initializer) return false;
    if (ts.isParameter(p) && cur === p.initializer) return false;
    if (ts.isShorthandPropertyAssignment(p) && cur === p.objectAssignmentInitializer) {
      return false;
    }
    cur = p;
  }
  return cur === ancestor;
}

function isLoopNode(node) {
  return (
    ts.isForStatement(node) ||
    ts.isForInStatement(node) ||
    ts.isForOfStatement(node) ||
    ts.isWhileStatement(node) ||
    ts.isDoStatement(node)
  );
}

function hasCommonLoopInSameFn(writeNode, useNode) {
  const lca = lowestCommonAncestor(writeNode, useNode);
  let start = lca;
  if (lca && (ts.isForInStatement(lca) || ts.isForOfStatement(lca))) {
    const wChild = childUnder(writeNode, lca);
    const uChild = childUnder(useNode, lca);
    if (wChild === lca.initializer && uChild === lca.expression) {
      start = lca.parent;
    }
  }
  for (let cur = start; cur; cur = cur.parent) {
    if (isFunctionLike(cur) || ts.isModuleBlock(cur)) return false;
    if (isLoopNode(cur)) return true;
  }
  return false;
}

function isNonReferenceIdentifier(node) {
  const p = node.parent;
  if (!p) return false;
  if (ts.isVariableDeclaration(p) && p.name === node) return true;
  if (ts.isPropertyAssignment(p) && p.name === node) return true;
  if (ts.isPropertyAccessExpression(p) && p.name === node) return true;
  if (
    (ts.isMethodDeclaration(p) ||
      ts.isGetAccessorDeclaration(p) ||
      ts.isSetAccessorDeclaration(p) ||
      ts.isPropertyDeclaration(p)) &&
    p.name === node
  ) {
    return true;
  }
  if (ts.isBindingElement(p) && p.propertyName === node) return true;
  if (ts.isJsxAttribute(p) && p.name === node) return true;
  if (
    (ts.isLabeledStatement(p) || ts.isBreakStatement(p) || ts.isContinueStatement(p)) &&
    p.label === node
  ) {
    return true;
  }
  if ((ts.isImportSpecifier(p) || ts.isExportSpecifier(p)) && p.propertyName === node) {
    return true;
  }
  return false;
}

function identifierMentionedIn(node, name) {
  if (!node || isTypeOnlyNode(node)) return false;
  if (ts.isIdentifier(node) && node.text === name && !isNonReferenceIdentifier(node)) {
    return true;
  }
  let found = false;
  ts.forEachChild(node, (ch) => {
    if (!found && identifierMentionedIn(ch, name)) found = true;
  });
  return found;
}

function analyze(source, isTsx = true) {
  const sf = ts.createSourceFile(
    isTsx ? 'screen.tsx' : 'screen.ts',
    source,
    ts.ScriptTarget.Latest,
    true,
    isTsx ? ts.ScriptKind.TSX : ts.ScriptKind.TS,
  );
  if (sf.parseDiagnostics && sf.parseDiagnostics.length > 0) {
    return [];
  }

  const allFns = [];
  const allCallSites = [];
  const fnStack = [];
  const fnEnvToNode = new Map();
  const fnNodeToParentEnv = new Map();

  function recordSite(node, env) {
    const site = { node, env };
    allCallSites.push(site);
    for (const fn of fnStack) fn.sites.push(site);
  }

  function hoistVars(node, fnEnv) {
    if (
      !node ||
      isTypeOnlyNode(node) ||
      isFunctionLike(node) ||
      ts.isModuleDeclaration(node) ||
      ts.isModuleBlock(node)
    ) {
      return;
    }
    if (ts.isVariableDeclarationList(node)) {
      const isBlockScoped =
        (node.flags & (ts.NodeFlags.Let | ts.NodeFlags.Const | ts.NodeFlags.Using)) !== 0;
      if (!isBlockScoped) {
        for (const decl of node.declarations) {
          if (ts.isIdentifier(decl.name)) {
            const vname = decl.name.text;
            if (fnEnv.paramEnv && fnEnv.paramEnv.bindings.has(vname)) {
              continue;
            }
            if (!fnEnv.bindings.has(vname)) {
              fnEnv.bindings.set(vname, {
                kind: 'var',
                declEnv: fnEnv,
                writes: [],
                reassigned: false,
              });
            }
          } else {
            const names = [];
            collectBindingNames(decl.name, names);
            for (const name of names) {
              if (fnEnv.paramEnv && fnEnv.paramEnv.bindings.has(name)) {
                continue;
              }
              fnEnv.bindings.set(name, { kind: 'other', declEnv: fnEnv });
            }
          }
        }
      }
      return;
    }
    ts.forEachChild(node, (ch) => hoistVars(ch, fnEnv));
  }

  function registerDeclListNames(list, env) {
    for (const decl of list.declarations) {
      if (ts.isIdentifier(decl.name)) {
        env.bindings.set(decl.name.text, {
          kind: 'var',
          declEnv: env,
          writes: [],
          reassigned: false,
        });
      } else {
        const names = [];
        collectBindingNames(decl.name, names);
        for (const name of names) {
          env.bindings.set(name, { kind: 'other', declEnv: env });
        }
      }
    }
  }

  function registerBlockDecls(stmts, env, includeImports) {
    if (includeImports) {
      for (const stmt of stmts) {
        if (!ts.isImportDeclaration(stmt) || !stmt.importClause || stmt.importClause.isTypeOnly) {
          continue;
        }
        const modSpec = ts.isStringLiteral(stmt.moduleSpecifier) ? stmt.moduleSpecifier.text : '';
        const isSessionMod = isSessionModule(modSpec);
        if (stmt.importClause.name) {
          env.bindings.set(stmt.importClause.name.text, { kind: 'other', declEnv: env });
        }
        const nb = stmt.importClause.namedBindings;
        if (nb && ts.isNamespaceImport(nb)) {
          env.bindings.set(nb.name.text, {
            kind: isSessionMod ? 'sessionNs' : 'other',
            declEnv: env,
          });
        } else if (nb && ts.isNamedImports(nb)) {
          for (const spec of nb.elements) {
            if (spec.isTypeOnly) continue;
            const orig = spec.propertyName ? spec.propertyName.text : spec.name.text;
            if (isSessionMod && orig === 'useConsoleRead') {
              env.bindings.set(spec.name.text, { kind: 'consoleReadHook', declEnv: env });
            } else {
              env.bindings.set(spec.name.text, { kind: 'other', declEnv: env });
            }
          }
        }
      }
    }
    for (const stmt of stmts) {
      if (ts.isFunctionDeclaration(stmt) && stmt.body && stmt.name && !isAmbient(stmt)) {
        env.bindings.set(stmt.name.text, {
          kind: 'fn',
          node: stmt,
          declEnv: env,
          writes: [],
          reassigned: false,
        });
      }
    }
    for (const stmt of stmts) {
      if (ts.isFunctionDeclaration(stmt) && !stmt.body && stmt.name) {
        if (!env.bindings.has(stmt.name.text)) {
          env.bindings.set(stmt.name.text, { kind: 'other', declEnv: env });
        }
      } else if (ts.isClassDeclaration(stmt) && stmt.name && !isAmbient(stmt)) {
        env.bindings.set(stmt.name.text, { kind: 'other', declEnv: env });
      } else if (ts.isEnumDeclaration(stmt) && stmt.name) {
        env.bindings.set(stmt.name.text, { kind: 'other', declEnv: env });
      } else if (
        ts.isModuleDeclaration(stmt) &&
        !isAmbient(stmt) &&
        ts.isIdentifier(stmt.name)
      ) {
        env.bindings.set(stmt.name.text, { kind: 'other', declEnv: env });
      } else if (ts.isVariableStatement(stmt) && !isAmbient(stmt)) {
        const list = stmt.declarationList;
        const isBlockScoped =
          (list.flags & (ts.NodeFlags.Let | ts.NodeFlags.Const | ts.NodeFlags.Using)) !== 0;
        if (isBlockScoped) {
          registerDeclListNames(list, env);
        }
      }
    }
  }

  function pushWrite(b, node, op, expr, env) {
    if (!b.writes) b.writes = [];
    b.writes.push({
      node,
      op,
      expr,
      env,
      fnEnv: nearestFunctionEnv(env),
      start: node.getStart(sf),
      end: node.getEnd(),
    });
  }

  function pushPropWrite(b, propName, node, op, expr, env) {
    if (!b.propWrites) b.propWrites = new Map();
    let list = b.propWrites.get(propName);
    if (!list) {
      list = [];
      b.propWrites.set(propName, list);
    }
    list.push({
      node,
      op,
      expr,
      env,
      fnEnv: nearestFunctionEnv(env),
      start: node.getStart(sf),
      end: node.getEnd(),
    });
  }

  function recordMutation(targetNode, writeNode, op, expr, env) {
    const lhs = unwrapTypeExpr(targetNode);
    if (!lhs) return;
    if (ts.isIdentifier(lhs)) {
      const b = lookup(env, lhs.text);
      if (b) {
        b.reassigned = true;
        pushWrite(b, writeNode, op, expr, env);
      }
      return;
    }
    if (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs)) {
      const obj = unwrapTypeExpr(lhs.expression);
      if (obj && ts.isIdentifier(obj)) {
        const b = lookup(env, obj.text);
        if (b && b.kind === 'param') {
          if (ts.isPropertyAccessExpression(lhs)) {
            b.reassignedProps.add(lhs.name.text);
            pushPropWrite(b, lhs.name.text, writeNode, op, expr, env);
          } else {
            const key = unwrapTypeExpr(lhs.argumentExpression);
            if (key && (ts.isStringLiteral(key) || ts.isNoSubstitutionTemplateLiteral(key))) {
              b.reassignedProps.add(key.text);
              pushPropWrite(b, key.text, writeNode, op, expr, env);
            } else {
              b.reassigned = true;
              pushWrite(b, writeNode, 'unknown', null, env);
            }
          }
        } else if (b && (b.kind === 'var' || b.kind === 'fn')) {
          b.propMutated = true;
        }
      } else {
        const rootId = rootIdentifierOfAccess(lhs.expression);
        if (rootId) {
          const rb = lookup(env, rootId.text);
          if (rb && (rb.kind === 'var' || rb.kind === 'fn')) {
            rb.propMutated = true;
          }
        }
      }
      return;
    }
    if (
      ts.isBinaryExpression(lhs) &&
      lhs.operatorToken.kind === ts.SyntaxKind.EqualsToken
    ) {
      recordMutation(lhs.left, writeNode, 'unknown', null, env);
      return;
    }
    if (ts.isArrayLiteralExpression(lhs)) {
      for (const el of lhs.elements) {
        if (ts.isSpreadElement(el)) recordMutation(el.expression, writeNode, 'unknown', null, env);
        else recordMutation(el, writeNode, 'unknown', null, env);
      }
      return;
    }
    if (ts.isObjectLiteralExpression(lhs)) {
      for (const prop of lhs.properties) {
        if (ts.isShorthandPropertyAssignment(prop)) {
          recordMutation(prop.name, writeNode, 'unknown', null, env);
        } else if (ts.isPropertyAssignment(prop)) {
          recordMutation(prop.initializer, writeNode, 'unknown', null, env);
        } else if (ts.isSpreadAssignment(prop)) {
          recordMutation(prop.expression, writeNode, 'unknown', null, env);
        }
      }
      return;
    }
  }

  function walkAssignTarget(lhs, env) {
    const inner = unwrapTypeExpr(lhs);
    if (!inner) return;
    if (ts.isIdentifier(inner)) return;
    if (
      ts.isBinaryExpression(inner) &&
      inner.operatorToken.kind === ts.SyntaxKind.EqualsToken
    ) {
      walkAssignTarget(inner.left, env);
      walk(inner.right, env);
      return;
    }
    if (ts.isArrayLiteralExpression(inner)) {
      for (const el of inner.elements) {
        if (ts.isSpreadElement(el)) walkAssignTarget(el.expression, env);
        else walkAssignTarget(el, env);
      }
      return;
    }
    if (ts.isObjectLiteralExpression(inner)) {
      for (const prop of inner.properties) {
        if (ts.isShorthandPropertyAssignment(prop)) {
          if (prop.objectAssignmentInitializer) {
            walk(prop.objectAssignmentInitializer, env);
          }
        } else if (ts.isPropertyAssignment(prop)) {
          if (ts.isComputedPropertyName(prop.name)) {
            walk(prop.name.expression, env);
          }
          walkAssignTarget(prop.initializer, env);
        } else if (ts.isSpreadAssignment(prop)) {
          walkAssignTarget(prop.expression, env);
        }
      }
      return;
    }
    walk(inner, env);
  }

  function walkBindingPattern(pattern, env) {
    if (!pattern) return;
    if (ts.isObjectBindingPattern(pattern) || ts.isArrayBindingPattern(pattern)) {
      for (const el of pattern.elements) {
        if (!ts.isBindingElement(el)) continue;
        if (el.propertyName && ts.isComputedPropertyName(el.propertyName)) {
          walk(el.propertyName.expression, env);
        }
        if (el.initializer) {
          walk(el.initializer, env);
        }
        walkBindingPattern(el.name, env);
      }
    }
  }

  function walkVarDeclList(list, curEnv) {
    const isBlockScoped =
      (list.flags & (ts.NodeFlags.Let | ts.NodeFlags.Const | ts.NodeFlags.Using)) !== 0;
    const targetEnv = isBlockScoped ? curEnv : nearestFunctionEnv(curEnv);
    for (const decl of list.declarations) {
      if (ts.isIdentifier(decl.name)) {
        const vname = decl.name.text;
        const init = decl.initializer ? unwrapReactWrapper(decl.initializer, curEnv) : null;
        let cur = targetEnv.bindings.get(vname);
        if (
          !isBlockScoped &&
          !cur &&
          targetEnv.paramEnv &&
          targetEnv.paramEnv.bindings.has(vname)
        ) {
          cur = targetEnv.paramEnv.bindings.get(vname);
        }
        if (cur && cur.kind === 'param') {
          if (decl.initializer) {
            cur.reassigned = true;
            pushWrite(cur, decl, '=', decl.initializer, curEnv);
          }
        } else if (init && (ts.isArrowFunction(init) || ts.isFunctionExpression(init))) {
          if (isBlockScoped || (cur && cur.kind === 'var' && cur.writes.length === 0)) {
            const priorWrites = cur && cur.writes ? [...cur.writes] : [];
            const priorReassigned = Boolean(cur && cur.reassigned);
            const binding = {
              kind: 'fn',
              node: init,
              declEnv: targetEnv,
              declNode: decl,
              declEnd: decl.getEnd(),
              writes: priorWrites,
              reassigned: priorReassigned,
            };
            binding.writes.push({
              node: decl,
              op: '=',
              expr: decl.initializer,
              env: curEnv,
              fnEnv: nearestFunctionEnv(curEnv),
              start: decl.getStart(sf),
              end: decl.getEnd(),
              isInit: true,
            });
            targetEnv.bindings.set(vname, binding);
          } else if (cur) {
            cur.reassigned = true;
            pushWrite(cur, decl, '=', decl.initializer, curEnv);
          } else {
            targetEnv.bindings.set(vname, { kind: 'other', declEnv: targetEnv, writes: [] });
          }
        } else if (cur && cur.kind === 'var') {
          if (decl.initializer) {
            pushWrite(cur, decl, '=', decl.initializer, curEnv);
          }
        } else if (isBlockScoped) {
          const binding = {
            kind: 'var',
            declEnv: targetEnv,
            writes: [],
            reassigned: false,
          };
          if (decl.initializer) {
            pushWrite(binding, decl, '=', decl.initializer, curEnv);
          }
          targetEnv.bindings.set(vname, binding);
        } else if (cur && (cur.kind === 'fn' || cur.kind === 'consoleReadHook')) {
          if (decl.initializer) {
            cur.reassigned = true;
            pushWrite(cur, decl, '=', decl.initializer, curEnv);
          }
        }
      } else {
        if (!isBlockScoped && targetEnv.paramEnv) {
          const names = [];
          collectBindingNames(decl.name, names);
          for (const name of names) {
            const pb = targetEnv.paramEnv.bindings.get(name);
            if (pb) {
              pb.reassigned = true;
              pushWrite(pb, decl, 'unknown', null, curEnv);
            }
          }
        }
        walkBindingPattern(decl.name, curEnv);
        if (ts.isObjectBindingPattern(decl.name) && decl.initializer) {
          const srcInit = unwrapTypeExpr(decl.initializer);
          if (srcInit && ts.isIdentifier(srcInit)) {
            const srcB = lookup(curEnv, srcInit.text);
            if (srcB && srcB.kind === 'sessionNs') {
              for (const el of decl.name.elements) {
                if (!ts.isBindingElement(el) || el.dotDotDotToken || !ts.isIdentifier(el.name)) {
                  continue;
                }
                const orig = el.propertyName
                  ? getStaticPropName(el.propertyName)
                  : el.name.text;
                if (orig === 'useConsoleRead') {
                  const existing = targetEnv.bindings.get(el.name.text);
                  const priorWrites = existing && existing.writes ? existing.writes : [];
                  const priorReassigned = Boolean(existing && existing.reassigned);
                  targetEnv.bindings.set(el.name.text, {
                    kind: 'consoleReadHook',
                    declEnv: targetEnv,
                    declNode: decl,
                    declEnd: decl.getEnd(),
                    writes: priorWrites,
                    reassigned: priorReassigned,
                  });
                }
              }
            } else if (srcB && srcB.kind === 'param') {
              for (const el of decl.name.elements) {
                if (!ts.isBindingElement(el) || el.dotDotDotToken || !ts.isIdentifier(el.name)) {
                  continue;
                }
                const orig = el.propertyName
                  ? getStaticPropName(el.propertyName)
                  : el.name.text;
                if (!orig) continue;
                if (srcB.accessedProps) srcB.accessedProps.add(orig);
                const existing = targetEnv.bindings.get(el.name.text);
                const priorWrites = existing && existing.writes ? [...existing.writes] : [];
                const binding = {
                  kind: 'var',
                  declEnv: targetEnv,
                  writes: priorWrites,
                  reassigned: Boolean(existing && existing.reassigned),
                };
                binding.writes.push({
                  node: el,
                  op: '=',
                  expr: null,
                  propOf: { binding: srcB, prop: orig },
                  env: curEnv,
                  fnEnv: nearestFunctionEnv(curEnv),
                  start: el.getStart(sf),
                  end: el.getEnd(),
                });
                if (el.initializer) {
                  binding.writes.push({
                    node: el.initializer,
                    op: '||=',
                    expr: el.initializer,
                    env: curEnv,
                    fnEnv: nearestFunctionEnv(curEnv),
                    start: el.initializer.getStart(sf),
                    end: el.initializer.getEnd(),
                    isDefault: true,
                  });
                }
                targetEnv.bindings.set(el.name.text, binding);
              }
            }
          }
        }
      }
      if (decl.initializer) walk(decl.initializer, curEnv);
    }
  }

  function walkFunctionLike(node, curEnv) {
    if (!node.body || isAmbient(node)) return;
    if (node.name && ts.isComputedPropertyName(node.name)) {
      walk(node.name.expression, curEnv);
    }
    fnNodeToParentEnv.set(node, curEnv);
    let parentEnv = curEnv;
    if (ts.isFunctionExpression(node) && node.name) {
      const nameEnv = makeEnv(parentEnv, false);
      nameEnv.bindings.set(node.name.text, {
        kind: 'fn',
        node,
        declEnv: nameEnv,
        writes: [],
        reassigned: false,
      });
      parentEnv = nameEnv;
    }
    const paramEnv = makeEnv(parentEnv, false);
    let firstUrlBinding = null;
    const propBindings = [];
    let propsObjBinding = null;

    const params = node.parameters || [];
    const paramDefaultWrites = [];
    for (let idx = 0; idx < params.length; idx++) {
      const param = params[idx];
      if (ts.isIdentifier(param.name)) {
        const b = {
          kind: 'param',
          declEnv: paramEnv,
          writes: [],
          reassigned: false,
          reassignedProps: new Set(),
          accessedProps: new Set(['url']),
        };
        paramEnv.bindings.set(param.name.text, b);
        if (idx === 0) {
          firstUrlBinding = b;
          propsObjBinding = b;
        }
        if (param.initializer) {
          paramDefaultWrites.push({ binding: b, node: param, expr: param.initializer });
        }
      } else if (idx === 0 && ts.isObjectBindingPattern(param.name)) {
        for (const el of param.name.elements) {
          if (!ts.isBindingElement(el)) continue;
          if (!el.dotDotDotToken && ts.isIdentifier(el.name)) {
            const b = {
              kind: 'param',
              declEnv: paramEnv,
              writes: [],
              reassigned: false,
              reassignedProps: new Set(),
            };
            paramEnv.bindings.set(el.name.text, b);
            const propName = el.propertyName
              ? getStaticPropName(el.propertyName)
              : el.name.text;
            if (propName) propBindings.push({ prop: propName, binding: b });
            if (el.initializer) {
              paramDefaultWrites.push({ binding: b, node: el, expr: el.initializer });
            }
          } else {
            const names = [];
            collectBindingNames(el.name, names);
            for (const name of names) {
              paramEnv.bindings.set(name, {
                kind: 'param',
                declEnv: paramEnv,
                writes: [],
                reassigned: false,
                reassignedProps: new Set(),
              });
            }
          }
        }
      } else {
        const names = [];
        collectBindingNames(param.name, names);
        for (const name of names) {
          paramEnv.bindings.set(name, {
            kind: 'param',
            declEnv: paramEnv,
            writes: [],
            reassigned: false,
            reassignedProps: new Set(),
          });
        }
      }
    }

    const bodyEnv = makeEnv(paramEnv, true, paramEnv);
    for (const pb of paramEnv.bindings.values()) {
      pb.declEnv = bodyEnv;
    }
    for (const dw of paramDefaultWrites) {
      dw.binding.writes.push({
        node: dw.node,
        op: '||=',
        expr: dw.expr,
        env: paramEnv,
        fnEnv: bodyEnv,
        start: dw.node.getStart(sf),
        end: dw.node.getEnd(),
        isDefault: true,
      });
    }
    fnEnvToNode.set(bodyEnv, node);
    const fnRec = {
      node,
      bodyEnv,
      firstUrlBinding,
      propBindings,
      propsObjBinding,
      sites: [],
    };
    allFns.push(fnRec);
    fnStack.push(fnRec);
    for (const param of params) {
      if (!ts.isIdentifier(param.name)) walkBindingPattern(param.name, paramEnv);
      if (param.initializer) walk(param.initializer, paramEnv);
    }
    if (ts.isBlock(node.body)) {
      for (const stmt of node.body.statements) hoistVars(stmt, bodyEnv);
      registerBlockDecls(node.body.statements, bodyEnv, false);
      for (const stmt of node.body.statements) walk(stmt, bodyEnv);
    } else {
      walk(node.body, bodyEnv);
    }
    fnStack.pop();
  }

  function walk(node, env) {
    if (!node || isTypeOnlyNode(node)) return;

    if (ts.isModuleDeclaration(node)) {
      if (isAmbient(node)) return;
      if (node.body) walk(node.body, env);
      return;
    }

    if (ts.isModuleBlock(node)) {
      const modEnv = makeEnv(env, true);
      fnEnvToNode.set(modEnv, node);
      for (const stmt of node.statements) hoistVars(stmt, modEnv);
      registerBlockDecls(node.statements, modEnv, false);
      for (const stmt of node.statements) walk(stmt, modEnv);
      return;
    }

    if (ts.isBlock(node)) {
      const blockEnv = makeEnv(env, false);
      registerBlockDecls(node.statements, blockEnv, false);
      for (const stmt of node.statements) walk(stmt, blockEnv);
      return;
    }

    if (ts.isVariableStatement(node)) {
      if (!isAmbient(node)) walkVarDeclList(node.declarationList, env);
      return;
    }

    if (ts.isForStatement(node)) {
      const forEnv = makeEnv(env, false);
      if (node.initializer) {
        if (ts.isVariableDeclarationList(node.initializer)) {
          const isBlockScoped =
            (node.initializer.flags &
              (ts.NodeFlags.Let | ts.NodeFlags.Const | ts.NodeFlags.Using)) !== 0;
          if (isBlockScoped) registerDeclListNames(node.initializer, forEnv);
          walkVarDeclList(node.initializer, forEnv);
        } else {
          walk(node.initializer, forEnv);
        }
      }
      if (node.condition) walk(node.condition, forEnv);
      if (node.incrementor) walk(node.incrementor, forEnv);
      walk(node.statement, forEnv);
      return;
    }

    if (ts.isForInStatement(node) || ts.isForOfStatement(node)) {
      const forEnv = makeEnv(env, false);
      if (ts.isVariableDeclarationList(node.initializer)) {
        const isBlockScoped =
          (node.initializer.flags &
            (ts.NodeFlags.Let | ts.NodeFlags.Const | ts.NodeFlags.Using)) !== 0;
        if (isBlockScoped) registerDeclListNames(node.initializer, forEnv);
        walkVarDeclList(node.initializer, forEnv);
        for (const decl of node.initializer.declarations) {
          const names = [];
          collectBindingNames(decl.name, names);
          for (const name of names) {
            const b = lookup(forEnv, name);
            if (b) {
              b.reassigned = true;
              pushWrite(b, node.initializer, 'unknown', null, forEnv);
            }
          }
        }
      } else {
        recordMutation(node.initializer, node.initializer, 'unknown', null, forEnv);
        walkAssignTarget(node.initializer, forEnv);
      }
      walk(node.expression, forEnv);
      walk(node.statement, forEnv);
      return;
    }

    if (ts.isSwitchStatement(node)) {
      walk(node.expression, env);
      const swEnv = makeEnv(env, false);
      const allStmts = [];
      for (const clause of node.caseBlock.clauses) {
        for (const s of clause.statements) allStmts.push(s);
      }
      registerBlockDecls(allStmts, swEnv, false);
      for (const clause of node.caseBlock.clauses) {
        if (ts.isCaseClause(clause)) walk(clause.expression, swEnv);
        for (const s of clause.statements) walk(s, swEnv);
      }
      return;
    }

    if (ts.isCatchClause(node)) {
      const catchEnv = makeEnv(env, false);
      if (node.variableDeclaration) {
        const names = [];
        collectBindingNames(node.variableDeclaration.name, names);
        for (const name of names) {
          catchEnv.bindings.set(name, { kind: 'other', declEnv: catchEnv });
        }
        if (!ts.isIdentifier(node.variableDeclaration.name)) {
          walkBindingPattern(node.variableDeclaration.name, catchEnv);
        }
      }
      const blockEnv = makeEnv(catchEnv, false);
      registerBlockDecls(node.block.statements, blockEnv, false);
      for (const stmt of node.block.statements) walk(stmt, blockEnv);
      return;
    }

    if (ts.isClassStaticBlockDeclaration(node)) {
      const staticEnv = makeEnv(env, true);
      fnEnvToNode.set(staticEnv, node);
      for (const stmt of node.body.statements) hoistVars(stmt, staticEnv);
      registerBlockDecls(node.body.statements, staticEnv, false);
      for (const stmt of node.body.statements) walk(stmt, staticEnv);
      return;
    }

    if (isFunctionLike(node)) {
      walkFunctionLike(node, env);
      return;
    }

    if (ts.isClassDeclaration(node) || ts.isClassExpression(node)) {
      if (isAmbient(node)) return;
      let clsEnv = env;
      if (ts.isClassExpression(node) && node.name) {
        clsEnv = makeEnv(env, false);
        clsEnv.bindings.set(node.name.text, { kind: 'other', declEnv: clsEnv });
      }
      if (node.heritageClauses) {
        for (const clause of node.heritageClauses) {
          if (clause.token === ts.SyntaxKind.ExtendsKeyword) {
            for (const exprWithType of clause.types) {
              walk(exprWithType.expression, clsEnv);
            }
          }
        }
      }
      for (const member of node.members) {
        if (ts.isPropertyDeclaration(member)) {
          if (member.name && ts.isComputedPropertyName(member.name)) {
            walk(member.name.expression, clsEnv);
          }
          if (member.initializer) walk(member.initializer, clsEnv);
        } else {
          walk(member, clsEnv);
        }
      }
      return;
    }

    if (
      ts.isAsExpression(node) ||
      ts.isSatisfiesExpression(node) ||
      ts.isTypeAssertionExpression(node)
    ) {
      walk(node.expression, env);
      return;
    }

    if (ts.isCallExpression(node)) {
      recordSite(node, env);
      const callee = unwrapTypeExpr(node.expression);
      if (callee && ts.isPropertyAccessExpression(callee)) {
        const obj = unwrapTypeExpr(callee.expression);
        const isObjMut =
          obj &&
          ts.isIdentifier(obj) &&
          obj.text === 'Object' &&
          lookup(env, 'Object') === null &&
          (callee.name.text === 'assign' ||
            callee.name.text === 'defineProperty' ||
            callee.name.text === 'defineProperties') &&
          node.arguments.length >= 2;
        const isReflectMut =
          obj &&
          ts.isIdentifier(obj) &&
          obj.text === 'Reflect' &&
          lookup(env, 'Reflect') === null &&
          (callee.name.text === 'set' ||
            callee.name.text === 'defineProperty' ||
            callee.name.text === 'deleteProperty') &&
          node.arguments.length >= 2;
        if (isObjMut || isReflectMut) {
          const rootId = rootIdentifierOfAccess(node.arguments[0]);
          if (rootId) {
            const tb = lookup(env, rootId.text);
            if (tb && (tb.kind === 'var' || tb.kind === 'fn')) tb.propMutated = true;
          }
        }
      }
      walk(node.expression, env);
      for (const arg of node.arguments) walk(arg, env);
      return;
    }

    if (ts.isNewExpression(node)) {
      walk(node.expression, env);
      if (node.arguments) {
        for (const arg of node.arguments) walk(arg, env);
      }
      return;
    }

    if (ts.isTaggedTemplateExpression(node)) {
      walk(node.tag, env);
      walk(node.template, env);
      return;
    }

    if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
      recordSite(node, env);
      walk(node.attributes, env);
      return;
    }

    if (ts.isDeleteExpression(node)) {
      const target = unwrapTypeExpr(node.expression);
      if (target && (ts.isPropertyAccessExpression(target) || ts.isElementAccessExpression(target))) {
        recordMutation(target, node, 'unknown', null, env);
      }
      walk(node.expression, env);
      return;
    }

    if (
      (ts.isPrefixUnaryExpression(node) || ts.isPostfixUnaryExpression(node)) &&
      (node.operator === ts.SyntaxKind.PlusPlusToken ||
        node.operator === ts.SyntaxKind.MinusMinusToken)
    ) {
      recordMutation(node.operand, node, 'unknown', null, env);
      walk(node.operand, env);
      return;
    }

    if (ts.isBinaryExpression(node) && isAssignmentOp(node.operatorToken.kind)) {
      const kind = node.operatorToken.kind;
      let op = 'unknown';
      let expr = null;
      if (kind === ts.SyntaxKind.EqualsToken) {
        op = '=';
        expr = node.right;
      } else if (kind === ts.SyntaxKind.BarBarEqualsToken) {
        op = '||=';
        expr = node.right;
      } else if (kind === ts.SyntaxKind.QuestionQuestionEqualsToken) {
        op = '??=';
        expr = node.right;
      } else if (kind === ts.SyntaxKind.AmpersandAmpersandEqualsToken) {
        op = '&&=';
        expr = node.right;
      }
      recordMutation(node.left, node, op, expr, env);
      walkAssignTarget(node.left, env);
      walk(node.right, env);
      return;
    }

    if (ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) {
      return;
    }

    if (ts.isPropertyAccessExpression(node)) {
      const obj = unwrapTypeExpr(node.expression);
      if (obj && ts.isIdentifier(obj)) {
        const b = lookup(env, obj.text);
        if (b && b.accessedProps) b.accessedProps.add(node.name.text);
      }
    } else if (ts.isElementAccessExpression(node)) {
      const obj = unwrapTypeExpr(node.expression);
      const key = unwrapTypeExpr(node.argumentExpression);
      if (
        obj &&
        ts.isIdentifier(obj) &&
        key &&
        (ts.isStringLiteral(key) || ts.isNoSubstitutionTemplateLiteral(key))
      ) {
        const b = lookup(env, obj.text);
        if (b && b.accessedProps) b.accessedProps.add(key.text);
      }
    }

    ts.forEachChild(node, (ch) => walk(ch, env));
  }

  const rootEnv = makeEnv(null, true);
  fnEnvToNode.set(rootEnv, sf);
  for (const stmt of sf.statements) hoistVars(stmt, rootEnv);
  registerBlockDecls(sf.statements, rootEnv, true);
  for (const stmt of sf.statements) walk(stmt, rootEnv);

  function stmtMustWrite(stmt, killSet) {
    if (!stmt) return false;
    if (ts.isBlock(stmt)) {
      for (const s of stmt.statements) {
        if (stmtMustWrite(s, killSet)) return true;
        if (stmtTerminates(s)) return false;
      }
      return false;
    }
    if (ts.isIfStatement(stmt)) {
      const tw = stmtMustWrite(stmt.thenStatement, killSet);
      const tt = stmtTerminates(stmt.thenStatement);
      const ew = stmt.elseStatement ? stmtMustWrite(stmt.elseStatement, killSet) : false;
      const et = stmt.elseStatement ? stmtTerminates(stmt.elseStatement) : false;
      return (tw || tt) && (ew || et) && (tw || ew);
    }
    if (ts.isTryStatement(stmt)) {
      if (stmt.finallyBlock && stmtMustWrite(stmt.finallyBlock, killSet)) return true;
      const tw = stmtMustWrite(stmt.tryBlock, killSet);
      if (!stmt.catchClause) return tw;
      const tt = stmtTerminates(stmt.tryBlock);
      const cw = stmtMustWrite(stmt.catchClause.block, killSet);
      const ct = stmtTerminates(stmt.catchClause.block);
      return (tw || tt) && (cw || ct) && (tw || cw);
    }
    for (const w of killSet) {
      if (w.start >= stmt.getStart(sf) && w.end <= stmt.getEnd()) {
        if (isUnconditionalUpTo(w.node, stmt)) return true;
      }
    }
    return false;
  }

  function findKillCutoff(writes, targetNode, targetPos, scopeFnEnv) {
    const killWrites = writes.filter(
      (w) =>
        w.fnEnv === scopeFnEnv &&
        (w.op === '=' || w.op === 'unknown' || w.op === '&&='),
    );
    let killBeforeStart = -1;
    let killingWrite = null;
    for (const w of killWrites) {
      if (w.end > targetPos) continue;
      const lca = lowestCommonAncestor(w.node, targetNode);
      if (!lca || isMutuallyExclusive(w.node, targetNode, lca)) continue;
      if (isUnconditionalUpTo(w.node, lca)) {
        if (w.start > killBeforeStart) {
          killBeforeStart = w.start;
          killingWrite = w;
        }
      }
    }
    // Also detect if/else or try/finally barriers preceding targetNode in any ancestor block.
    if (killWrites.length > 0) {
      for (let cur = targetNode; cur && cur.parent; cur = cur.parent) {
        const p = cur.parent;
        if (isFunctionLike(cur) || ts.isModuleBlock(cur)) break;
        const stmts =
          ts.isBlock(p) || ts.isSourceFile(p) || ts.isModuleBlock(p) || ts.isCaseClause(p) || ts.isDefaultClause(p)
            ? p.statements
            : null;
        if (!stmts) continue;
        for (const s of stmts) {
          if (s.getEnd() > cur.getStart(sf)) break;
          if ((ts.isIfStatement(s) || ts.isTryStatement(s)) && stmtMustWrite(s, killWrites)) {
            const sStart = s.getStart(sf);
            if (sStart > killBeforeStart) {
              killBeforeStart = sStart;
              killingWrite = null;
            }
          }
        }
      }
    }
    return { killBeforeStart, killingWrite };
  }

  function findClosureAnchorInFn(useNode, declFnEnv) {
    const declFnNode = fnEnvToNode.get(declFnEnv);
    let lastFn = null;
    for (let cur = useNode; cur && cur !== declFnNode; cur = cur.parent) {
      if (isFunctionLike(cur) || ts.isModuleBlock(cur)) {
        lastFn = cur;
      }
    }
    return lastFn;
  }

  function findClosureStatementInfo(closureNode, env) {
    if (!closureNode) return null;
    if (ts.isFunctionDeclaration(closureNode) && closureNode.name) {
      return { stmt: closureNode, name: closureNode.name.text, declList: null, declIndex: -1 };
    }
    let cur = closureNode;
    while (cur.parent) {
      if (
        ts.isParenthesizedExpression(cur.parent) ||
        ts.isAsExpression(cur.parent) ||
        ts.isSatisfiesExpression(cur.parent) ||
        ts.isNonNullExpression(cur.parent) ||
        ts.isTypeAssertionExpression(cur.parent)
      ) {
        cur = cur.parent;
        continue;
      }
      if (
        ts.isCallExpression(cur.parent) &&
        cur.parent.arguments.length >= 1 &&
        cur.parent.arguments[0] === cur &&
        env &&
        isReactWrapperCallee(env, cur.parent.expression)
      ) {
        cur = cur.parent;
        continue;
      }
      break;
    }
    if (
      cur.parent &&
      ts.isVariableDeclaration(cur.parent) &&
      cur.parent.initializer === cur &&
      ts.isIdentifier(cur.parent.name) &&
      cur.parent.parent &&
      ts.isVariableDeclarationList(cur.parent.parent) &&
      cur.parent.parent.parent &&
      ts.isVariableStatement(cur.parent.parent.parent)
    ) {
      const declList = cur.parent.parent;
      const declIndex = declList.declarations.indexOf(cur.parent);
      return {
        stmt: declList.parent,
        name: cur.parent.name.text,
        declList,
        declIndex,
      };
    }
    if (
      cur.parent &&
      ts.isBinaryExpression(cur.parent) &&
      cur.parent.operatorToken.kind === ts.SyntaxKind.EqualsToken &&
      cur.parent.right === cur
    ) {
      const lhs = unwrapTypeExpr(cur.parent.left);
      if (lhs && ts.isIdentifier(lhs)) {
        let stmtNode = cur.parent;
        while (stmtNode.parent && ts.isParenthesizedExpression(stmtNode.parent)) {
          stmtNode = stmtNode.parent;
        }
        if (stmtNode.parent && ts.isExpressionStatement(stmtNode.parent)) {
          return {
            stmt: stmtNode.parent,
            name: lhs.text,
            declList: null,
            declIndex: -1,
          };
        }
      }
    }
    return null;
  }

  function isClosureUnreferencedBefore(wAnchor, useNode, usePos, useFn) {
    if (!wAnchor || hasCommonLoopInSameFn(wAnchor, useNode)) return false;
    const wEnv = fnNodeToParentEnv.get(wAnchor) || useFn;
    const info = findClosureStatementInfo(wAnchor, wEnv);
    if (!info || !info.stmt.parent) return false;
    const container = info.stmt.parent;
    const stmts =
      ts.isBlock(container) ||
      ts.isSourceFile(container) ||
      ts.isModuleBlock(container) ||
      ts.isCaseClause(container) ||
      ts.isDefaultClause(container)
        ? container.statements
        : null;
    if (!stmts) return false;
    const idx = stmts.indexOf(info.stmt);
    if (idx < 0) return false;
    let cur = useNode;
    let inContainer = false;
    while (cur) {
      if (cur === container) {
        inContainer = true;
        break;
      }
      cur = cur.parent;
    }
    if (!inContainer) return false;
    if (!ts.isFunctionDeclaration(info.stmt) && !ts.isVariableStatement(info.stmt)) {
      return false;
    }
    const useFnNode = fnEnvToNode.get(useFn);
    if (
      ts.isVariableStatement(info.stmt) &&
      (info.stmt.declarationList.flags &
        (ts.NodeFlags.Let | ts.NodeFlags.Const | ts.NodeFlags.Using)) === 0 &&
      container !== useFnNode &&
      !(useFnNode && useFnNode.body === container)
    ) {
      return false;
    }
    if (info.declList && info.declIndex >= 0) {
      for (let d = 0; d < info.declList.declarations.length; d++) {
        if (d === info.declIndex) continue;
        const declD = info.declList.declarations[d];
        if (declD.getStart(sf) <= usePos && identifierMentionedIn(declD, info.name)) {
          return false;
        }
      }
    }
    for (let i = 0; i < stmts.length; i++) {
      if (i === idx) continue;
      const s = stmts[i];
      if (s.getStart(sf) <= usePos || ts.isFunctionDeclaration(s)) {
        if (identifierMentionedIn(s, info.name)) return false;
      }
    }
    return true;
  }

  function findClosureOuterKill(writes, closureAnchor, declFn) {
    if (!closureAnchor) {
      return { killBeforeStart: -1, killingWrite: null };
    }
    const preKill = findKillCutoff(
      writes,
      closureAnchor,
      closureAnchor.getStart(sf),
      declFn,
    );
    let killBeforeStart = preKill.killBeforeStart;
    let killingWrite = preKill.killingWrite;

    // If closureAnchor is a function/var/assign statement and an unconditional write
    // (or must-write if/else or try/finally) in the same statement block follows it
    // before any reference to that declaration, that overwrite also kills earlier writes.
    const closureEnv = fnNodeToParentEnv.get(closureAnchor) || declFn;
    const info = findClosureStatementInfo(closureAnchor, closureEnv);
    if (info && info.stmt.parent) {
      const container = info.stmt.parent;
      const stmts =
        ts.isBlock(container) ||
        ts.isSourceFile(container) ||
        ts.isModuleBlock(container) ||
        ts.isCaseClause(container) ||
        ts.isDefaultClause(container)
          ? container.statements
          : null;
      if (stmts) {
        const idx = stmts.indexOf(info.stmt);
        if (idx >= 0) {
          let calledBefore = false;
          for (let i = 0; i < idx; i++) {
            if (identifierMentionedIn(stmts[i], info.name)) {
              calledBefore = true;
              break;
            }
          }
          if (!calledBefore) {
            for (let i = idx + 1; i < stmts.length; i++) {
              if (ts.isFunctionDeclaration(stmts[i]) && identifierMentionedIn(stmts[i], info.name)) {
                calledBefore = true;
                break;
              }
            }
          }
          const killWrites = writes.filter(
            (w) =>
              w.fnEnv === declFn &&
              (w.op === '=' || w.op === 'unknown' || w.op === '&&='),
          );
          if (!calledBefore && info.declList && info.declIndex >= 0) {
            for (let d = 0; d < info.declIndex; d++) {
              if (identifierMentionedIn(info.declList.declarations[d], info.name)) {
                calledBefore = true;
                break;
              }
            }
          }
          if (!calledBefore && info.declList && info.declIndex >= 0) {
            for (let d = info.declIndex + 1; d < info.declList.declarations.length; d++) {
              const declD = info.declList.declarations[d];
              if (identifierMentionedIn(declD, info.name)) {
                calledBefore = true;
                break;
              }
              for (const w of killWrites) {
                if (
                  w.start >= declD.getStart(sf) &&
                  w.end <= declD.getEnd() &&
                  isUnconditionalUpTo(w.node, declD)
                ) {
                  if (w.start > killBeforeStart) {
                    killBeforeStart = w.start;
                    killingWrite = w;
                  }
                }
              }
            }
          }
          for (let i = idx + 1; i < stmts.length; i++) {
            const s = stmts[i];
            if (identifierMentionedIn(s, info.name)) {
              calledBefore = true;
            }
            if (calledBefore) break;
            if ((ts.isIfStatement(s) || ts.isTryStatement(s)) && stmtMustWrite(s, killWrites)) {
              const sStart = s.getStart(sf);
              if (sStart > killBeforeStart) {
                killBeforeStart = sStart;
                killingWrite = null;
              }
            }
            for (const w of killWrites) {
              if (
                w.start >= s.getStart(sf) &&
                w.end <= s.getEnd() &&
                isUnconditionalUpTo(w.node, container)
              ) {
                if (w.start > killBeforeStart) {
                  killBeforeStart = w.start;
                  killingWrite = w;
                }
              }
            }
          }
        }
      }
    }
    return { killBeforeStart, killingWrite };
  }

  function resolveReachingWrites(b, useNode, useEnv, usePos) {
    const writes = b.writes;
    if (!writes || writes.length === 0) return [];
    const useFn = nearestFunctionEnv(useEnv);
    const declFn = nearestFunctionEnv(b.declEnv);

    if (useFn === declFn) {
      const { killBeforeStart, killingWrite } = findKillCutoff(writes, useNode, usePos, useFn);
      const out = [];
      for (const w of writes) {
        if (w.fnEnv === useFn) {
          const lca = lowestCommonAncestor(w.node, useNode);
          if (lca && isMutuallyExclusive(w.node, useNode, lca) && !hasCommonLoopInSameFn(w.node, useNode)) {
            continue;
          }
          if (w.end > usePos) {
            if (!hasCommonLoopInSameFn(w.node, useNode)) continue;
            if (killBeforeStart >= 0) {
              const loopLca = lowestCommonAncestor(w.node, useNode);
              if (loopLca && killBeforeStart >= loopLca.getStart(sf)) continue;
            }
          } else {
            if (killBeforeStart >= 0 && w !== killingWrite && w.end <= killBeforeStart) {
              continue;
            }
          }
          out.push(w);
        } else {
          // Nested closure write inside declFn:
          const wAnchor = findClosureAnchorInFn(w.node, useFn);
          if (wAnchor && !ts.isFunctionDeclaration(wAnchor)) {
            if (w.start > usePos && !hasCommonLoopInSameFn(wAnchor, useNode)) {
              continue;
            }
            const lca = lowestCommonAncestor(wAnchor, useNode);
            if (lca && isMutuallyExclusive(wAnchor, useNode, lca) && !hasCommonLoopInSameFn(wAnchor, useNode)) {
              continue;
            }
          }
          if (wAnchor && isClosureUnreferencedBefore(wAnchor, useNode, usePos, useFn)) {
            continue;
          }
          out.push(w);
        }
      }
      return out;
    }

    // Cross-function / closure read (useFn !== declFn):
    // First check if a dominating write inside useFn itself kills all outer writes.
    const innerKill = findKillCutoff(writes, useNode, usePos, useFn);
    if (innerKill.killBeforeStart >= 0) {
      const out = [];
      for (const w of writes) {
        if (w.fnEnv !== useFn) continue;
        const lca = lowestCommonAncestor(w.node, useNode);
        if (lca && isMutuallyExclusive(w.node, useNode, lca) && !hasCommonLoopInSameFn(w.node, useNode)) {
          continue;
        }
        if (w.end > usePos) continue;
        if (w !== innerKill.killingWrite && w.end <= innerKill.killBeforeStart) continue;
        out.push(w);
      }
      return out;
    }

    // No dominating write in useFn: combine outer writes in declFn (allowing forward refs)
    // with any non-dominating writes inside useFn.
    const closureAnchor = findClosureAnchorInFn(useNode, declFn);
    const {
      killBeforeStart: outerKillBefore,
      killingWrite: outerKillingWrite,
    } = findClosureOuterKill(writes, closureAnchor, declFn);

    const out = [];
    for (const w of writes) {
      if (w.fnEnv === useFn) {
        const lca = lowestCommonAncestor(w.node, useNode);
        if (lca && isMutuallyExclusive(w.node, useNode, lca) && !hasCommonLoopInSameFn(w.node, useNode)) {
          continue;
        }
        if (w.end <= usePos || hasCommonLoopInSameFn(w.node, useNode)) {
          out.push(w);
        }
      } else if (w.fnEnv === declFn) {
        if (outerKillBefore >= 0 && w !== outerKillingWrite && w.end <= outerKillBefore) {
          continue;
        }
        out.push(w);
      } else {
        out.push(w);
      }
    }
    return out;
  }

  function isConditionalSingleIfWrite(w, useNode, allWrites) {
    const lca = lowestCommonAncestor(w.node, useNode);
    if (!lca) return false;
    let cur = w.node;
    while (cur && cur !== lca) {
      const p = cur.parent;
      if (!p) return false;
      if (ts.isIfStatement(p) && (cur === p.thenStatement || cur === p.elseStatement)) {
        const st = staticTruthiness(p.expression, w.env);
        if (cur === p.thenStatement && st && st.truthy === true) {
          cur = p;
          continue;
        }
        if (cur === p.elseStatement && st && st.truthy === false) {
          cur = p;
          continue;
        }
        const killWrites = allWrites.filter(
          (kw) => kw.fnEnv === w.fnEnv && !kw.isInit && (kw.op === '=' || kw.op === 'unknown' || kw.op === '&&='),
        );
        if (stmtMustWrite(p, killWrites)) {
          cur = p;
          continue;
        }
        return true;
      }
      cur = p;
    }
    return false;
  }

  function isCallableReassignedAt(b, useNode, useEnv, usePos, ignoreWrite) {
    const writes = b.writes;
    if (!writes || writes.length === 0) return false;
    const useFn = nearestFunctionEnv(useEnv);
    const declFn = nearestFunctionEnv(b.declEnv);
    for (const w of writes) {
      if (w === ignoreWrite) continue;
      if (ignoreWrite === null && w.isInit) continue;
      if (ignoreWrite && w.fnEnv === ignoreWrite.fnEnv && w.end <= ignoreWrite.start) {
        continue;
      }
      if (useFn === declFn) {
        if (w.fnEnv === useFn) {
          const lca = lowestCommonAncestor(w.node, useNode);
          if (lca && isMutuallyExclusive(w.node, useNode, lca) && !hasCommonLoopInSameFn(w.node, useNode)) {
            continue;
          }
          if (w.end > usePos && !hasCommonLoopInSameFn(w.node, useNode)) {
            continue;
          }
          if (isConditionalSingleIfWrite(w, useNode, writes)) {
            continue;
          }
          return true;
        }
        const wAnchor = findClosureAnchorInFn(w.node, useFn);
        if (
          w.end <= usePos ||
          (wAnchor && ts.isFunctionDeclaration(wAnchor)) ||
          (wAnchor && hasCommonLoopInSameFn(wAnchor, useNode))
        ) {
          return true;
        }
      } else {
        if (w.fnEnv === useFn) {
          const lca = lowestCommonAncestor(w.node, useNode);
          if (lca && isMutuallyExclusive(w.node, useNode, lca) && !hasCommonLoopInSameFn(w.node, useNode)) {
            continue;
          }
          if (w.end > usePos && !hasCommonLoopInSameFn(w.node, useNode)) {
            continue;
          }
          if (isConditionalSingleIfWrite(w, useNode, writes)) {
            continue;
          }
          return true;
        }
        return true;
      }
    }
    return false;
  }

  function isConsoleReadHook(env, callee, useNode, usePos, visited = new Set()) {
    const inner = unwrapTypeExpr(callee);
    if (!inner) return false;
    if (ts.isIdentifier(inner)) {
      const b = lookup(env, inner.text);
      if (b === null) return inner.text === 'useConsoleRead';
      if (b.kind === 'consoleReadHook') {
        if (!isDeclVisible(b.declEnd, b.declEnv, usePos, env, b.declNode, useNode)) return false;
        return !isCallableReassignedAt(b, useNode, env, usePos, null);
      }
      if (b.kind === 'var') {
        const reaching = resolveReachingWrites(b, useNode, env, usePos);
        for (const w of reaching) {
          if (
            w.expr &&
            !visited.has(w.node) &&
            !isCallableReassignedAt(b, useNode, env, usePos, w)
          ) {
            visited.add(w.node);
            const ok = isConsoleReadHook(w.env, w.expr, w.node, w.start, visited);
            visited.delete(w.node);
            if (ok) return true;
          }
        }
      }
      return false;
    }
    if (
      ts.isPropertyAccessExpression(inner) &&
      inner.name.text === 'useConsoleRead'
    ) {
      const obj = unwrapTypeExpr(inner.expression);
      if (obj && ts.isIdentifier(obj)) {
        const b = lookup(env, obj.text);
        return b !== null && b.kind === 'sessionNs';
      }
    }
    return false;
  }

  function isConsoleReadHookCall(expr, env, useNode, usePos) {
    const init = unwrapTypeExpr(expr);
    return Boolean(
      init &&
      ts.isCallExpression(init) &&
      init.arguments.length === 0 &&
      isConsoleReadHook(env, init.expression, useNode, usePos),
    );
  }

  function evalMethodStrings(expr, env, useNode, usePos, visited) {
    if (!expr) return null;
    const inner = unwrapTypeExpr(expr);
    if (!inner) return null;
    if (ts.isStringLiteral(inner) || ts.isNoSubstitutionTemplateLiteral(inner)) {
      return /^[A-Za-z]+$/.test(inner.text) ? [inner.text.toUpperCase()] : null;
    }
    if (ts.isConditionalExpression(inner)) {
      const st = staticTruthiness(inner.condition, env);
      if (st && st.truthy === true) return evalMethodStrings(inner.whenTrue, env, useNode, usePos, visited);
      if (st && st.truthy === false) return evalMethodStrings(inner.whenFalse, env, useNode, usePos, visited);
      const a = evalMethodStrings(inner.whenTrue, env, useNode, usePos, visited);
      const b = evalMethodStrings(inner.whenFalse, env, useNode, usePos, visited);
      if (!a || !b) return null;
      return [...new Set([...a, ...b])];
    }
    if (ts.isIdentifier(inner)) {
      const b = lookup(env, inner.text);
      if (b && b.kind === 'var') {
        const reaching = resolveReachingWrites(b, useNode, env, usePos);
        if (reaching.length === 0) return null;
        const out = [];
        for (const w of reaching) {
          if (!w.expr || visited.has(w.node)) return null;
          visited.add(w.node);
          const got = evalMethodStrings(w.expr, w.env, w.node, w.start, visited);
          visited.delete(w.node);
          if (!got) return null;
          out.push(...got);
        }
        return out.length > 0 ? [...new Set(out)] : null;
      }
      return null;
    }
    return null;
  }

  function extractMethodsFromObjectLiteral(obj, env, useNode, usePos, visited) {
    let methods = ['GET'];
    let hasExplicitMethod = false;
    for (const prop of obj.properties) {
      if (ts.isSpreadAssignment(prop)) {
        const spreadTarget = unwrapTypeExpr(prop.expression);
        if (spreadTarget && ts.isObjectLiteralExpression(spreadTarget)) {
          const sub = extractMethodsFromObjectLiteral(spreadTarget, env, useNode, usePos, visited);
          if (sub.hasExplicitMethod) {
            methods = sub.methods;
            hasExplicitMethod = true;
          }
        } else if (spreadTarget && ts.isIdentifier(spreadTarget)) {
          const sb = lookup(env, spreadTarget.text);
          if (sb && sb.kind === 'var' && !sb.propMutated && !visited.has(prop)) {
            const reaching = resolveReachingWrites(sb, useNode, env, usePos);
            if (reaching.length === 0) {
              methods = ['UNKNOWN'];
              hasExplicitMethod = true;
            } else {
              const merged = new Set();
              let ok = true;
              let anyExplicit = false;
              let allExplicit = true;
              const useFn = nearestFunctionEnv(env);
              const sbFn = nearestFunctionEnv(sb.declEnv);
              if (
                useFn === sbFn &&
                findKillCutoff(sb.writes, useNode, usePos, useFn).killBeforeStart < 0
              ) {
                allExplicit = false;
              }
              visited.add(prop);
              for (const w of reaching) {
                const wObj = w.expr ? unwrapTypeExpr(w.expr) : null;
                if (wObj && ts.isObjectLiteralExpression(wObj)) {
                  const sub = extractMethodsFromObjectLiteral(wObj, w.env, w.node, w.start, visited);
                  if (sub.hasExplicitMethod) {
                    anyExplicit = true;
                    for (const m of sub.methods) merged.add(m);
                  } else {
                    allExplicit = false;
                  }
                } else {
                  ok = false;
                }
              }
              visited.delete(prop);
              if (!ok) {
                methods = ['UNKNOWN'];
                hasExplicitMethod = true;
              } else if (anyExplicit) {
                if (!allExplicit) {
                  for (const m of methods) merged.add(m);
                }
                methods = [...merged];
                hasExplicitMethod = true;
              }
            }
          } else {
            methods = ['UNKNOWN'];
            hasExplicitMethod = true;
          }
        } else {
          methods = ['UNKNOWN'];
          hasExplicitMethod = true;
        }
      } else if (ts.isPropertyAssignment(prop)) {
        const pname = getStaticPropName(prop.name);
        if (pname === null) {
          methods = ['UNKNOWN'];
          hasExplicitMethod = true;
        } else if (pname === 'method') {
          const got = evalMethodStrings(prop.initializer, env, useNode, usePos, new Set());
          methods = got || ['UNKNOWN'];
          hasExplicitMethod = true;
        }
      } else if (ts.isShorthandPropertyAssignment(prop)) {
        if (prop.name.text === 'method') {
          const got = evalMethodStrings(prop.name, env, useNode, usePos, new Set());
          methods = got || ['UNKNOWN'];
          hasExplicitMethod = true;
        }
      } else {
        const pname = getStaticPropName(prop.name);
        if (pname === null || pname === 'method') {
          methods = ['UNKNOWN'];
          hasExplicitMethod = true;
        }
      }
    }
    return { methods, hasExplicitMethod };
  }

  function extractFetchMethods(optNode, env, useNode, usePos) {
    if (!optNode) return ['GET'];
    const obj = unwrapTypeExpr(optNode);
    if (!obj) return ['UNKNOWN'];
    if (ts.isIdentifier(obj) && obj.text === 'undefined' && lookup(env, 'undefined') === null) {
      return ['GET'];
    }
    if (ts.isObjectLiteralExpression(obj)) {
      return extractMethodsFromObjectLiteral(obj, env, useNode, usePos, new Set()).methods;
    }
    if (ts.isIdentifier(obj)) {
      const b = lookup(env, obj.text);
      if (b && b.kind === 'var') {
        if (b.propMutated) return ['UNKNOWN'];
        const reaching = resolveReachingWrites(b, useNode, env, usePos);
        if (reaching.length === 0) return ['UNKNOWN'];
        const out = new Set();
        const useFn = nearestFunctionEnv(env);
        const declFn = nearestFunctionEnv(b.declEnv);
        if (useFn === declFn) {
          if (findKillCutoff(b.writes, useNode, usePos, useFn).killBeforeStart < 0) {
            out.add('GET');
          }
        } else {
          const innerKill = findKillCutoff(b.writes, useNode, usePos, useFn).killBeforeStart;
          const closureAnchor = findClosureAnchorInFn(useNode, declFn);
          const outerKill = findClosureOuterKill(b.writes, closureAnchor, declFn).killBeforeStart;
          if (innerKill < 0 && outerKill < 0) {
            out.add('GET');
          }
        }
        for (const w of reaching) {
          const wObj = w.expr ? unwrapTypeExpr(w.expr) : null;
          if (
            wObj &&
            ts.isIdentifier(wObj) &&
            wObj.text === 'undefined' &&
            lookup(w.env, 'undefined') === null
          ) {
            out.add('GET');
          } else if (wObj && ts.isObjectLiteralExpression(wObj)) {
            for (const m of extractMethodsFromObjectLiteral(wObj, w.env, w.node, w.start, new Set()).methods) {
              out.add(m);
            }
          } else {
            out.add('UNKNOWN');
          }
        }
        return out.size > 0 ? [...out] : ['UNKNOWN'];
      }
    }
    return ['UNKNOWN'];
  }

  function isParamKilledAt(b, propName, useNode, useEnv, usePos) {
    const writes =
      propName === null
        ? b.writes
        : [...b.writes, ...((b.propWrites && b.propWrites.get(propName)) || [])];
    if (!writes || writes.length === 0) return false;
    const useFn = nearestFunctionEnv(useEnv);
    const paramFn = nearestFunctionEnv(b.declEnv);
    if (findKillCutoff(writes, useNode, usePos, useFn).killBeforeStart >= 0) {
      return true;
    }
    if (useFn !== paramFn) {
      const closureAnchor = findClosureAnchorInFn(useNode, paramFn);
      if (findClosureOuterKill(writes, closureAnchor, paramFn).killBeforeStart >= 0) {
        return true;
      }
    }
    return false;
  }

  function isDeadLogicalWrite(b, w) {
    if (w.isDefault) return false;
    if (w.op !== '||=' && w.op !== '??=' && w.op !== '&&=') return false;
    const prior = resolveReachingWrites(b, w.node, w.env, w.start);
    if (prior.length === 0) return false;
    const statuses = [];
    for (const pw of prior) {
      if (!pw.expr) return false;
      const st = staticTruthiness(pw.expr, pw.env);
      if (!st) return false;
      statuses.push(st);
    }
    if (w.op === '||=' && statuses.every((s) => s.truthy === true)) return true;
    if (w.op === '??=' && statuses.every((s) => s.nullish === false)) return true;
    if (w.op === '&&=' && statuses.every((s) => s.truthy === false)) return true;
    return false;
  }

  function evalUrls(expr, env, useNode, usePos, targetParam, visited) {
    if (!expr) return [];
    if (
      ts.isParenthesizedExpression(expr) ||
      ts.isAsExpression(expr) ||
      ts.isSatisfiesExpression(expr) ||
      ts.isNonNullExpression(expr) ||
      ts.isTypeAssertionExpression(expr)
    ) {
      return evalUrls(expr.expression, env, useNode, usePos, targetParam, visited);
    }
    if (ts.isBinaryExpression(expr)) {
      const op = expr.operatorToken.kind;
      if (op === ts.SyntaxKind.CommaToken) {
        return evalUrls(expr.right, env, useNode, usePos, targetParam, visited);
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        const st = staticTruthiness(expr.left, env);
        if (st && st.truthy === false) {
          return evalUrls(expr.left, env, useNode, usePos, targetParam, visited);
        }
        return evalUrls(expr.right, env, useNode, usePos, targetParam, visited);
      }
      if (op === ts.SyntaxKind.BarBarToken) {
        const st = staticTruthiness(expr.left, env);
        if (st && st.truthy === true) {
          return evalUrls(expr.left, env, useNode, usePos, targetParam, visited);
        }
        if (st && st.truthy === false) {
          return evalUrls(expr.right, env, useNode, usePos, targetParam, visited);
        }
        return [
          ...evalUrls(expr.left, env, useNode, usePos, targetParam, visited),
          ...evalUrls(expr.right, env, useNode, usePos, targetParam, visited),
        ];
      }
      if (op === ts.SyntaxKind.QuestionQuestionToken) {
        const st = staticTruthiness(expr.left, env);
        if (st && st.nullish === false) {
          return evalUrls(expr.left, env, useNode, usePos, targetParam, visited);
        }
        if (st && st.nullish === true) {
          return evalUrls(expr.right, env, useNode, usePos, targetParam, visited);
        }
        return [
          ...evalUrls(expr.left, env, useNode, usePos, targetParam, visited),
          ...evalUrls(expr.right, env, useNode, usePos, targetParam, visited),
        ];
      }
      return [];
    }
    if (ts.isConditionalExpression(expr)) {
      const st = staticTruthiness(expr.condition, env);
      if (st && st.truthy === true) {
        return evalUrls(expr.whenTrue, env, useNode, usePos, targetParam, visited);
      }
      if (st && st.truthy === false) {
        return evalUrls(expr.whenFalse, env, useNode, usePos, targetParam, visited);
      }
      return [
        ...evalUrls(expr.whenTrue, env, useNode, usePos, targetParam, visited),
        ...evalUrls(expr.whenFalse, env, useNode, usePos, targetParam, visited),
      ];
    }
    if (ts.isTemplateExpression(expr)) {
      if (
        expr.head.text === '' &&
        expr.templateSpans.length === 1 &&
        (expr.templateSpans[0].literal.text === '' ||
          expr.templateSpans[0].literal.text.startsWith('?'))
      ) {
        return evalUrls(expr.templateSpans[0].expression, env, useNode, usePos, targetParam, visited);
      }
      if (targetParam !== null) return [];
      const text = extractTemplateText(expr);
      return text !== null ? [{ url: text, pos: expr.getStart(sf) }] : [];
    }
    if (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr)) {
      if (targetParam !== null) return [];
      const text = extractTemplateText(expr);
      return text !== null ? [{ url: text, pos: expr.getStart(sf) }] : [];
    }
    if (ts.isIdentifier(expr)) {
      const b = lookup(env, expr.text);
      if (targetParam !== null && targetParam.prop === null && b === targetParam.binding) {
        if (isParamKilledAt(b, null, useNode, env, usePos)) return [];
        return [{ url: PARAM_SENTINEL, pos: expr.getStart(sf) }];
      }
      if (b && (b.kind === 'var' || (b.kind === 'param' && b.writes.length > 0))) {
        const reaching = resolveReachingWrites(b, useNode, env, usePos);
        const out = [];
        for (const w of reaching) {
          if (visited.has(w.node)) continue;
          if (isDeadLogicalWrite(b, w)) continue;
          if (w.propOf) {
            const { binding: pb, prop: pName } = w.propOf;
            if (targetParam !== null && targetParam.prop === pName && targetParam.binding === pb) {
              if (!isParamKilledAt(pb, pName, w.node, w.env, w.start)) {
                out.push({ url: PARAM_SENTINEL, pos: w.start });
              }
            } else if (targetParam === null) {
              const sanitized = pb.writes.map((ow) => ({
                ...ow,
                expr: extractObjPropExpr(ow.expr, pName),
              }));
              const combined = [...sanitized, ...((pb.propWrites && pb.propWrites.get(pName)) || [])];
              if (combined.length > 0) {
                visited.add(w.node);
                const pre = resolveReachingWrites(
                  { declEnv: pb.declEnv, writes: combined },
                  w.node,
                  w.env,
                  w.start,
                );
                for (const pw of pre) {
                  if (!pw.expr || visited.has(pw.node)) continue;
                  visited.add(pw.node);
                  out.push(...evalUrls(pw.expr, pw.env, pw.node, pw.start, targetParam, visited));
                  visited.delete(pw.node);
                }
                visited.delete(w.node);
              }
            }
            continue;
          }
          if (!w.expr) continue;
          visited.add(w.node);
          out.push(...evalUrls(w.expr, w.env, w.node, w.start, targetParam, visited));
          visited.delete(w.node);
        }
        return out;
      }
      return [];
    }
    if (
      (ts.isPropertyAccessExpression(expr) || ts.isElementAccessExpression(expr)) &&
      !expr.questionDotToken
    ) {
      let propName = null;
      if (ts.isPropertyAccessExpression(expr)) {
        propName = expr.name.text;
      } else {
        const key = unwrapTypeExpr(expr.argumentExpression);
        if (key && (ts.isStringLiteral(key) || ts.isNoSubstitutionTemplateLiteral(key))) {
          propName = key.text;
        }
      }
      if (propName !== null) {
        const obj = unwrapTypeExpr(expr.expression);
        if (obj && ts.isIdentifier(obj)) {
          const b = lookup(env, obj.text);
          if (
            targetParam !== null &&
            targetParam.prop === propName &&
            b === targetParam.binding
          ) {
            if (isParamKilledAt(targetParam.binding, targetParam.prop, useNode, env, usePos)) {
              return [];
            }
            return [{ url: PARAM_SENTINEL, pos: expr.getStart(sf) }];
          }
          if (targetParam === null && b && b.kind === 'param') {
            const propList = (b.propWrites && b.propWrites.get(propName)) || [];
            if (propList.length > 0 || b.writes.length > 0) {
              const sanitized = b.writes.map((ow) => ({
                ...ow,
                expr: extractObjPropExpr(ow.expr, propName),
              }));
              const combined = [...sanitized, ...propList];
              const reaching = resolveReachingWrites(
                { declEnv: b.declEnv, writes: combined },
                useNode,
                env,
                usePos,
              );
              const out = [];
              for (const w of reaching) {
                if (!w.expr || visited.has(w.node)) continue;
                visited.add(w.node);
                out.push(...evalUrls(w.expr, w.env, w.node, w.start, targetParam, visited));
                visited.delete(w.node);
              }
              return out;
            }
          }
        }
      }
      return [];
    }
    return [];
  }

  const helperMethod = new Map();
  const propMethod = new Map();

  function mergePropMaps(target, src) {
    if (!src) return;
    for (const [k, mSet] of src.entries()) {
      let dest = target.get(k);
      if (!dest) {
        dest = new Set();
        target.set(k, dest);
      }
      for (const m of mSet) dest.add(m);
    }
  }

  function applySpreadProps(spreadExpr, effectiveAttrs, env, useNode, usePos, visited = new Set()) {
    const spread = unwrapTypeExpr(spreadExpr);
    if (!spread) {
      effectiveAttrs.clear();
      return;
    }
    if (ts.isIdentifier(spread)) {
      const sb = lookup(env, spread.text);
      if (sb && sb.kind === 'var' && !sb.propMutated && !visited.has(sb)) {
        const reaching = resolveReachingWrites(sb, useNode, env, usePos);
        const useFn = nearestFunctionEnv(env);
        const declFn = nearestFunctionEnv(sb.declEnv);
        const isDefinitelyInit =
          useFn === declFn
            ? findKillCutoff(sb.writes, useNode, usePos, useFn).killBeforeStart >= 0
            : findKillCutoff(sb.writes, useNode, usePos, useFn).killBeforeStart >= 0 ||
              findClosureOuterKill(sb.writes, findClosureAnchorInFn(useNode, declFn), declFn)
                .killBeforeStart >= 0;
        if (isDefinitelyInit && reaching.length === 1 && reaching[0].expr) {
          const w = reaching[0];
          const wObj = unwrapTypeExpr(w.expr);
          if (wObj && (ts.isObjectLiteralExpression(wObj) || ts.isIdentifier(wObj))) {
            visited.add(sb);
            applySpreadProps(wObj, effectiveAttrs, w.env, w.node, w.start, visited);
            visited.delete(sb);
            return;
          }
        }
      }
      effectiveAttrs.clear();
      return;
    }
    if (!ts.isObjectLiteralExpression(spread)) {
      effectiveAttrs.clear();
      return;
    }
    for (const prop of spread.properties) {
      if (ts.isSpreadAssignment(prop)) {
        applySpreadProps(prop.expression, effectiveAttrs, env, useNode, usePos, visited);
      } else if (ts.isPropertyAssignment(prop)) {
        const pname = getStaticPropName(prop.name);
        if (pname === null) {
          effectiveAttrs.clear();
        } else {
          effectiveAttrs.set(pname, {
            expr: prop.initializer,
            exprEnv: env,
            exprNode: useNode,
            exprPos: usePos,
            isStringLiteral: false,
          });
        }
      } else if (ts.isShorthandPropertyAssignment(prop)) {
        effectiveAttrs.set(prop.name.text, {
          expr: prop.name,
          exprEnv: env,
          exprNode: useNode,
          exprPos: usePos,
          isStringLiteral: false,
        });
      } else {
        const pname = getStaticPropName(prop.name);
        if (pname === null) effectiveAttrs.clear();
        else effectiveAttrs.delete(pname);
      }
    }
  }

  function resolveCompExprToProps(compExpr, exprEnv, exprNode, exprPos, compProps, visited = new Set()) {
    const inner = unwrapReactWrapper(compExpr, exprEnv);
    if (!inner) return;
    if (
      ts.isArrowFunction(inner) ||
      ts.isFunctionExpression(inner) ||
      ts.isMethodDeclaration(inner)
    ) {
      mergePropMaps(compProps, propMethod.get(inner));
      return;
    }
    if (ts.isIdentifier(inner)) {
      const tb = lookup(exprEnv, inner.text);
      if (!tb || visited.has(tb)) return;
      visited.add(tb);
      if (
        tb.kind === 'fn' &&
        isDeclVisible(tb.declEnd, tb.declEnv, exprPos, exprEnv, tb.declNode, exprNode) &&
        !isCallableReassignedAt(tb, exprNode, exprEnv, exprPos, null)
      ) {
        mergePropMaps(compProps, propMethod.get(tb.node));
      }
      if (tb.kind === 'var' || tb.kind === 'fn') {
        const reaching = resolveReachingWrites(tb, exprNode, exprEnv, exprPos);
        for (const w of reaching) {
          if (!w.expr) continue;
          if (isCallableReassignedAt(tb, exprNode, exprEnv, exprPos, w)) continue;
          resolveCompExprToProps(w.expr, w.env, w.node, w.start, compProps, visited);
        }
      }
      visited.delete(tb);
    }
  }

  function evalSite(site, targetParam) {
    const { node, env } = site;
    const usePos = node.getStart(sf);
    if (ts.isCallExpression(node)) {
      if (node.arguments.length === 0) return [];
      const callee = unwrapTypeExpr(node.expression);
      if (!callee) return [];
      const methods = new Set();
      if (ts.isIdentifier(callee)) {
        const name = callee.text;
        const b = lookup(env, name);
        if (name === 'fetch' && b === null) {
          for (const m of extractFetchMethods(node.arguments[1], env, node, usePos)) {
            methods.add(m);
          }
        } else if (b && b.kind === 'fn') {
          if (
            isDeclVisible(b.declEnd, b.declEnv, usePos, env, b.declNode, node) &&
            !isCallableReassignedAt(b, node, env, usePos, null)
          ) {
            const ms = helperMethod.get(b.node);
            if (ms) for (const m of ms) methods.add(m);
          }
        }
        if (b && (b.kind === 'var' || b.kind === 'fn')) {
          const reaching = resolveReachingWrites(b, node, env, usePos);
          for (const w of reaching) {
            if (!w.expr) continue;
            if (isCallableReassignedAt(b, node, env, usePos, w)) continue;
            if (isConsoleReadHookCall(w.expr, w.env, w.node, w.start)) {
              methods.add('GET');
              continue;
            }
            const fnExpr = unwrapReactWrapper(w.expr, w.env);
            if (fnExpr && (ts.isArrowFunction(fnExpr) || ts.isFunctionExpression(fnExpr))) {
              const ms = helperMethod.get(fnExpr);
              if (ms) for (const m of ms) methods.add(m);
            } else if (fnExpr && ts.isIdentifier(fnExpr)) {
              const tb = lookup(w.env, fnExpr.text);
              if (
                tb &&
                tb.kind === 'fn' &&
                isDeclVisible(tb.declEnd, tb.declEnv, w.start, w.env, tb.declNode, w.node) &&
                !isCallableReassignedAt(tb, w.node, w.env, w.start, null)
              ) {
                const ms = helperMethod.get(tb.node);
                if (ms) for (const m of ms) methods.add(m);
              }
            }
          }
        }
      } else if (ts.isPropertyAccessExpression(callee)) {
        const obj = unwrapTypeExpr(callee.expression);
        if (
          callee.name.text === 'fetch' &&
          obj &&
          ts.isIdentifier(obj) &&
          (obj.text === 'window' || obj.text === 'globalThis') &&
          lookup(env, obj.text) === null
        ) {
          for (const m of extractFetchMethods(node.arguments[1], env, node, usePos)) {
            methods.add(m);
          }
        }
      } else if (isConsoleReadHookCall(callee, env, node, usePos)) {
        methods.add('GET');
      }
      if (methods.size === 0) return [];
      const urls = evalUrls(node.arguments[0], env, node, usePos, targetParam, new Set());
      const out = [];
      for (const m of methods) {
        for (const u of urls) out.push({ method: m, url: u.url, pos: u.pos });
      }
      return out;
    }

    if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
      let tag = null;
      const compProps = new Map();
      if (ts.isIdentifier(node.tagName)) {
        tag = node.tagName.text;
        const isIntrinsic = /^[a-z]/.test(tag);
        if (!isIntrinsic) {
          resolveCompExprToProps(node.tagName, env, node, usePos, compProps, new Set());
        }
      } else if (ts.isPropertyAccessExpression(node.tagName)) {
        const chain = [];
        let root = node.tagName;
        while (ts.isPropertyAccessExpression(root)) {
          chain.unshift(root.name.text);
          root = root.expression;
        }
        if (ts.isIdentifier(root)) {
          const rootB = lookup(env, root.text);
          if (rootB && rootB.kind === 'var' && !rootB.propMutated) {
            const reaching = resolveReachingWrites(rootB, node, env, usePos);
            for (const w of reaching) {
              if (!w.expr) continue;
              if (isCallableReassignedAt(rootB, node, env, usePos, w)) continue;
              let curExpr = w.expr;
              let curEnv = w.env;
              let curNode = w.node;
              let curPos = w.start;
              const seenObj = new Set([rootB]);
              for (const propName of chain) {
                if (!curExpr) break;
                let unwrapped = unwrapTypeExpr(curExpr);
                while (unwrapped && ts.isIdentifier(unwrapped)) {
                  const nb = lookup(curEnv, unwrapped.text);
                  if (!nb || nb.kind !== 'var' || nb.propMutated || seenObj.has(nb)) {
                    unwrapped = null;
                    break;
                  }
                  seenObj.add(nb);
                  const nReaching = resolveReachingWrites(nb, curNode, curEnv, curPos);
                  if (nReaching.length !== 1 || !nReaching[0].expr) {
                    unwrapped = null;
                    break;
                  }
                  curEnv = nReaching[0].env;
                  curNode = nReaching[0].node;
                  curPos = nReaching[0].start;
                  unwrapped = unwrapTypeExpr(nReaching[0].expr);
                }
                curExpr = unwrapped ? extractObjPropExpr(unwrapped, propName) : null;
              }
              if (curExpr) {
                resolveCompExprToProps(curExpr, curEnv, curNode, curPos, compProps, new Set());
              }
            }
          }
        }
      } else {
        return [];
      }

      const effectiveAttrs = new Map();
      for (const attr of node.attributes.properties) {
        if (ts.isJsxSpreadAttribute(attr)) {
          applySpreadProps(attr.expression, effectiveAttrs, env, node, usePos, new Set());
        } else if (ts.isJsxAttribute(attr) && ts.isIdentifier(attr.name)) {
          const propName = attr.name.text;
          const init = attr.initializer;
          if (!init) {
            effectiveAttrs.delete(propName);
          } else if (ts.isStringLiteral(init)) {
            effectiveAttrs.set(propName, {
              expr: init,
              exprEnv: env,
              exprNode: node,
              exprPos: usePos,
              isStringLiteral: true,
            });
          } else if (ts.isJsxExpression(init) && init.expression) {
            effectiveAttrs.set(propName, {
              expr: init.expression,
              exprEnv: env,
              exprNode: node,
              exprPos: usePos,
              isStringLiteral: false,
            });
          } else {
            effectiveAttrs.delete(propName);
          }
        }
      }

      const out = [];
      for (const [propName, entry] of effectiveAttrs.entries()) {
        if (tag === 'a' && propName === 'href') {
          if (!entry.isStringLiteral) {
            const urls = evalUrls(
              entry.expr,
              entry.exprEnv,
              entry.exprNode,
              entry.exprPos,
              targetParam,
              new Set(),
            );
            for (const u of urls) out.push({ method: 'GET', url: u.url, pos: u.pos });
          }
          continue;
        }
        const mSet = compProps.get(propName);
        if (!mSet || mSet.size === 0) continue;
        const urls = evalUrls(
          entry.expr,
          entry.exprEnv,
          entry.exprNode,
          entry.exprPos,
          targetParam,
          new Set(),
        );
        for (const m of mSet) {
          for (const u of urls) out.push({ method: m, url: u.url, pos: u.pos });
        }
      }
      return out;
    }
    return [];
  }

  function findParamFetchMethods(sites, targetParam) {
    const out = new Set();
    for (const site of sites) {
      const hits = evalSite(site, targetParam);
      for (const hit of hits) {
        if (hit.url === PARAM_SENTINEL) out.add(hit.method);
      }
    }
    return out;
  }

  let changed = true;
  while (changed) {
    changed = false;
    for (const fn of allFns) {
      if (fn.firstUrlBinding) {
        const ms = findParamFetchMethods(fn.sites, {
          binding: fn.firstUrlBinding,
          prop: null,
        });
        if (ms.size > 0) {
          let cur = helperMethod.get(fn.node);
          if (!cur) {
            cur = new Set();
            helperMethod.set(fn.node, cur);
          }
          for (const m of ms) {
            if (!cur.has(m)) {
              cur.add(m);
              changed = true;
            }
          }
        }
      }
      for (const pb of fn.propBindings) {
        const ms = findParamFetchMethods(fn.sites, {
          binding: pb.binding,
          prop: null,
        });
        if (ms.size > 0) {
          let map = propMethod.get(fn.node);
          if (!map) {
            map = new Map();
            propMethod.set(fn.node, map);
          }
          let cur = map.get(pb.prop);
          if (!cur) {
            cur = new Set();
            map.set(pb.prop, cur);
          }
          for (const m of ms) {
            if (!cur.has(m)) {
              cur.add(m);
              changed = true;
            }
          }
        }
      }
      if (fn.propsObjBinding) {
        const propNames = fn.propsObjBinding.accessedProps || new Set(['url']);
        for (const propName of propNames) {
          const ms = findParamFetchMethods(fn.sites, {
            binding: fn.propsObjBinding,
            prop: propName,
          });
          if (ms.size > 0) {
            let map = propMethod.get(fn.node);
            if (!map) {
              map = new Map();
              propMethod.set(fn.node, map);
            }
            let cur = map.get(propName);
            if (!cur) {
              cur = new Set();
              map.set(propName, cur);
            }
            for (const m of ms) {
              if (!cur.has(m)) {
                cur.add(m);
                changed = true;
              }
            }
          }
        }
      }
    }
  }

  const hits = [];
  const seen = new Set();
  for (const site of allCallSites) {
    for (const hit of evalSite(site, null)) {
      if (!hit.url.startsWith('/')) continue;
      const clean = hit.url.split('?')[0];
      const key = hit.method + '\0' + clean + '\0' + hit.pos;
      if (!seen.has(key)) {
        seen.add(key);
        hits.push({ method: hit.method, url: clean, pos: hit.pos });
      }
    }
  }
  hits.sort((a, b) => a.pos - b.pos);
  return hits.map((h) => [h.method, h.url]);
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  if (!line) return;
  try {
    const req = JSON.parse(line);
    const source = typeof req === 'string' ? req : req.source;
    const isTsx = typeof req === 'string' ? true : req.is_tsx !== false;
    process.stdout.write(JSON.stringify({ ok: true, calls: analyze(source, isTsx) }) + '\n');
  } catch (err) {
    process.stdout.write(JSON.stringify({ ok: false, error: String(err) }) + '\n');
  }
});
"""

_TS_WORKER_LOCK = threading.Lock()
_TS_WORKER_PROC = None


def _close_ts_worker():
    global _TS_WORKER_PROC
    proc = _TS_WORKER_PROC
    _TS_WORKER_PROC = None
    if proc is not None:
        try:
            if proc.stdin:
                proc.stdin.close()
        except OSError:
            pass
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:  # noqa: BLE001 — best-effort exit cleanup
            try:
                proc.kill()
            except OSError:
                pass


atexit.register(_close_ts_worker)


def _ensure_ts_worker():
    global _TS_WORKER_PROC
    if _TS_WORKER_PROC is not None and _TS_WORKER_PROC.poll() is None:
        return _TS_WORKER_PROC
    _close_ts_worker()
    try:
        proc = subprocess.Popen(
            ["node", "-e", _SCREEN_CALLS_JS],
            cwd=REPO / "web",
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "screen_calls requires Node and web/node_modules/typescript"
        ) from exc
    _TS_WORKER_PROC = proc
    return proc


def screen_calls(text, *, is_tsx=True):
    """What a screen's source CALLS: [(method, url template)], parsed with
    the TypeScript Compiler API (`web/node_modules/typescript`, TSX mode when
    `is_tsx` is true and TS mode otherwise, failing closed on parse
    diagnostics or missing toolchain). A literal is a call only where it is in
    a value-producing AST position of `fetch(...)`, unshadowed
    `window.fetch(...)`/`globalThis.fetch(...)`, an unshadowed
    `useConsoleRead()` binding or direct call (including `./session` namespace
    imports), a local helper function whose own body fetches its `url`
    parameter, a prop passed to a component in lexical scope whose own body
    fetches that prop, or `<a href={...}>` (GET)."""
    payload = json.dumps({"source": text, "is_tsx": bool(is_tsx)}) + "\n"
    with _TS_WORKER_LOCK:
        proc = _ensure_ts_worker()
        try:
            proc.stdin.write(payload)
            proc.stdin.flush()
            reply = proc.stdout.readline()
        except OSError as exc:
            _close_ts_worker()
            raise RuntimeError(
                "screen_calls TypeScript worker I/O failed"
            ) from exc
        if not reply:
            err = ""
            try:
                err = proc.stderr.read()
            except OSError:
                pass
            _close_ts_worker()
            raise RuntimeError(
                f"screen_calls TypeScript worker exited unexpectedly: {err.strip()}"
            )
    result = json.loads(reply)
    if not result.get("ok"):
        raise RuntimeError(
            f"screen_calls TypeScript worker error: {result.get('error')}"
        )
    return [tuple(pair) for pair in result["calls"]]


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
