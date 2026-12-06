"""THE COMPLETION WALK (#640): one fictional case through every journey the
product promises, on one commit, each person holding only what she would
really hold, with what stood in for the real thing printed beside it.

**A STANDING CHECK** (the founder's choice of 22 November 2026: "built early
as a standing check that fails until each step exists"). Each step is one
test method, run in order on one class's database. A step the product walks
today is an ordinary test. A step it cannot walk today is the same real test,
marked as a documented expected failure that names the open issue owning it;
when that issue lands the test passes, unittest calls the pass an unexpected
success and fails the run, and the change that built the step must remove
the mark. The result never says so: a marked step that passes prints FAILED,
"passed without its issue's change: find out why", because a pass the walk
did not expect may have another cause (a login that can become the owner
passes #464's step, and passed #510's before it landed). A step that fails with no owning issue is
not marked. Three marks cannot
flip on their issue's landing alone (R4 #486, R5 #619, 4c #635):
each says so in its mark and its row, and names what the change that lands
its issue must update in the step.

**COMPLETE MEANS ALL OF IT.** The last line of the result says `complete:
yes` only when no step says NOT BUILT or FAILED, no screen a person meets
says NOT PROVED, every floor's row is printed by its program, and every
connection the product opened, counted at connect and by the database, was
the application's own login. Keyboard reach is not walked by any step
today: every screen a step names is listed as NOT PROVED with its owner
(#590, under floor #454), no mark flips it, and until a change gives those
screens a step of their own the walk is not complete, whatever its steps
say.

**A MARK OWNS ONLY ITS PROMISE.** Whatever a NOT BUILT step needs first is
walked by a step of its own before it, and fails there, loudly. Inside a
marked step only `promise(...)`, the unbuilt promise's own assertion, may
fail as the mark's: any other failure there (an act refused, a read gone, a
step before it that left nothing, an answer that contradicts the state it
leaves) is taken out of the expected failures and reported FAILED by `run`
below, so a mark never hides a broken behaviour. A promise holds only what
is unbuilt ("the route refuses"); that an answer is true of the state it
leaves is asserted outside it, in every step.

**A PERSON'S WORDS ARE THE WALK'S OWN.** Where a step reads what a person is
shown, it compares it with words the walk holds (`walk_case`: the
founder's register for seated words, the walk's copy for a draft), never
with the product's own constant.

**THE ATTACK.** `test_completion_walk_attack*.py` (ten modules, their shared
pieces in `walk_attack_case.py`) run this whole walk on a broken product,
one break per step, and assert each broken step prints FAILED; a step they
cannot break would print CANNOT FAIL (none does today).

**WHO CONNECTS AS WHAT** (asked of the database, not assumed): from the
first line of the fixture to the last step, `walk_case.Logins` asks every
new connection who it is (session_user, current_user, superuser, row-
security bypass, row_security, campuses visible with no campus set),
through every entry psycopg offers (`walk_case.ENTRIES`), and the database
itself counts every login to the class's database (`walk_case.AUDIT`, a
login trigger). `test_99` fails if any connection the product opened (the
API's routes, the worker, the intake worker, the second API process, the
worker processes that die) was not the application's own login `spine_app`
(0116), made a login in this class's own database the way
`db/apply_harness.py:972` does, and unless the database's own count of
logins equals, exactly, the walk's own connections (those, and only those,
it opened through its one helper `own`, keyed by server process at
creation) and the product's (every other connection, whatever thread or
stack opened it). Step 0 also reads what that login can BECOME (its
memberships, direct and inherited, its attributes, its CREATE rights, what
it owns) against exactly what 0116 gives it.
Until #482 lands the API, the worker and the standing intake worker share
it. Migrations and seeding:
the owner (`db_util.DSN`), on one connection the fixture closes before the
first step; the class cleanup opens one more after the last step only to
undo the two logins it made. The walk's own reads of the database:
`spine_walk_reader`, a read-only login; each one says where it stands in for
a screen the walk does not drive.

**THE CASE** (the fewest cards the promises allow): card A, the member's
access problem at the Aspen west door opener (journeys 1, 3, 4, 5 and 7);
card B, danger words by web at the same door (journeys 2 and 6, and her
second contest, of B's handling: every seat the routing order names acted on
B before she contested it, so nobody holds it, as #651 rules; the fifth
seat, `walk_case.UNINVOLVED`, active from the start with no role and no act
on B, takes it over and answers it, and her page shows that answer: steps
4b.1, 4b and 4b.2); card C, danger words by text (journey 2); card D, the card a
worker dies on twice, in understanding and in dispatch, and whose apology
expires in flight (the recoveries, and 5.2); the report filed just before
the database restarts (8c); card E, a draft for the #493 probe; and, last,
the burst of step 0, whose queued report the standing intake worker lands
(step 0z, which walks since #510 landed).

**ORDER.** The steps run in the order of their method names. The probes of
steps the product has not built run after the proof (steps 8x and 9x): on
main each would change the case if the product let it through.

**THE RESULT** is printed at the end of the run and kept as a file when
`WALK_REPORT` names one: on a named main commit, `WALK_REPORT=<folder>
python -m unittest packages.spine.tests.test_completion_walk` from a
checkout of that commit writes `completion-walk-<commit>.md` there. Nothing
on main runs this module for a commit whose own change needed only the fast
checks.
"""
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

import psycopg
from psycopg.conninfo import conninfo_to_dict

from packages.spine import worker
from packages.spine.api import receipt_door as door
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests import walk_case as case
from packages.spine.tests.test_third_party_verifier import VERIFIER
from packages.spine.understand.health_store import DbProviderHealth
from packages.spine.window import assemble_window

T1 = db_util.TENANT
NOW = living.NOW
OWNER = conninfo_to_dict(db_util.DSN)["user"]
OPENER_TEXT = ("The Aspen west door opener will not open the door for a "
               "wheelchair.")
WEB_DANGER = ("Smoke is pouring out of the Aspen west door opener's motor "
              "and someone is stuck in the doorway.")
TEXT_DANGER = "Fire at the Aspen west door, someone is trapped, help"


def _dsn(role, password):
    parts = conninfo_to_dict(db_util.DSN)
    return (f"postgresql://{role}:{password}@{parts['host']}:"
            f"{parts['port']}/{parts['dbname']}")


APP_DSN = _dsn(case.APP_ROLE, case.APP_PASSWORD)
READ_DSN = _dsn(case.READ_ROLE, case.READ_PASSWORD)

#: The step running now (set by `CompletionWalk.run`), so a break the attack
#: module applies can name the steps it is on for.
RUNNING = {"step": None}

#: The second API process: a new interpreter, the app freshly imported,
#: another client; every connection it opens is asked who it is.
_ANOTHER_PROCESS = """
import json, sys
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
case.child_break()
from fastapi.testclient import TestClient
from packages.spine.api.app import app
with TestClient(app) as client:
    r = client.get("/r/" + sys.argv[1])
print("WALK-PAGE " + json.dumps({"status": r.status_code, "text": r.text}),
      flush=True)
"""

#: A worker process that dies mid-pass on the application's login: the
#: scripted model's first call SIGKILLs its own process, after the pass took
#: the card off `received` and before anything was sealed
#: (`test_journey_4_maintainer_recovers.py`'s witness, on the app's login).
_DIES_IN_UNDERSTANDING = """
import os, signal, sys
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
case.child_break()
import psycopg
from packages.spine import worker
from packages.spine.understand.health_store import DbProviderHealth
dsn, tenant = sys.argv[1:3]
worker.beat(worker._connect(dsn, tenant), tenant_id=tenant,
            understanding=worker.Understanding(
                call=lambda step, prompt, on_progress:
                    os.kill(os.getpid(), signal.SIGKILL),
                prompts_for=lambda *a, **k: "prompt",
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=lambda now: "business_hours",
                health=DbProviderHealth(
                    lambda: psycopg.connect(dsn, autocommit=True))))
print("WALK-SURVIVED", flush=True)
"""

#: A worker process that dies DURING DISPATCH, with a send in flight: its
#: beat is the walk's own (the same carrier list, the same mail wire, the
#: local authority, the campus window, the fixed clock). The carrier
#: SIGKILLs it at the first send to a number in `die` (after taking the
#: message) or in `lose` (before taking it), so that row is left `sending`
#: and the rest `queued`. Step 8b starts two: the first dies on a send the
#: carrier took, the second on one it lost.
_DIES_IN_DISPATCH = """
import sys
from datetime import datetime
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
case.child_break()
from packages.spine import worker
from packages.spine.window import assemble_window
dsn, tenant, carrier, mail, tsa, now, die, lose = sys.argv[1:9]
conn = worker._connect(dsn, tenant)
window, _why = assemble_window(conn, tenant_id=tenant)
sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
with open(tsa + "/ca.crt", "rb") as f:
    ca = f.read()
worker.beat(conn, tenant_id=tenant,
            adapter=case.Carrier(carrier, refuse={case.PHONE[case.REFUSED]},
                                 die_on=[n for n in die.split(",") if n],
                                 lose_on=[n for n in lose.split(",") if n]),
            email_adapter=case.Mail(mail), sign=sign, trusted_ca_pem=ca,
            window_at=window, now=datetime.fromisoformat(now))
print("WALK-SURVIVED", flush=True)
"""


#: The standing intake worker, as its deployment runs it
#: (`intake/worker.py`'s `run_forever` on SPINE_DATABASE_URL), in a process
#: the walk starts and stops; every connection it opens is asked who it is.
_STANDING_INTAKE_WORKER = """
import os
from packages.spine.tests import walk_case as case
case.Logins(echo=True).install()
case.child_break()
from packages.spine.intake import worker
worker.run_forever(os.environ["SPINE_DATABASE_URL"],
                   tenant_id=os.environ["SPINE_TENANT_ID"])
"""


class _Texts(HTMLParser):
    """The words a served page shows in its paragraphs and heading."""

    def __init__(self):
        super().__init__()
        self.texts, self._open = [], None

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "h1"):
            self._end()
            self._open = []

    def handle_endtag(self, tag):
        if tag in ("p", "h1"):
            self._end()

    def handle_data(self, data):
        if self._open is not None:
            self._open.append(data)

    def _end(self):
        if self._open is not None:
            self.texts.append(" ".join(" ".join(self._open).split()))
            self._open = None


def statements_refused(exc):
    """Every database error in an error's chain, with the statement the
    product sent that drew it (the query on psycopg's own `execute` frame):
    [(query, error)], the first refused first."""
    out = []
    for e in reversed(_chain(exc)):
        if not isinstance(e, psycopg.Error):
            continue
        query, tb = None, e.__traceback__
        while tb is not None:
            f = tb.tb_frame
            if f.f_code.co_name == "execute" and "query" in f.f_locals:
                query = str(f.f_locals["query"])
            tb = tb.tb_next
        out.append((query or "?", e))
    return out


class RolesSeen:
    """While it is open: for every statement the product sends that names
    `view`, the role the database says the session is acting as right
    after it (`SELECT current_user` in that same session)."""

    def __init__(self, view):
        self.view, self.roles = view, []

    def __enter__(self):
        real = psycopg.Cursor.execute
        roles, view = self.roles, self.view

        def execute(cur, query, *args, **kwargs):
            out = real(cur, query, *args, **kwargs)
            if view in str(query):
                with cur.connection.cursor() as ask:
                    real(ask, "SELECT current_user::text")
                    roles.append(ask.fetchone()[0])
            return out
        self._patch = mock.patch.object(psycopg.Cursor, "execute", execute)
        self._patch.start()
        return self

    def __exit__(self, *exc):
        self._patch.stop()
        return False


def page_words(html):
    reader = _Texts()
    reader.feed(html)
    reader.close()
    reader._end()
    return reader.texts


#: The walk's own copy of what a refused receipt page may show (#812), never
#: read from `api/receipt_door.py` constants: a refused page that leaks a
#: report's status fails step R1 instead of comparing with itself.
REFUSED_TITLE = "Report status"
REFUSED_WORDS = (
    "This link does not open a report here. Check that the whole link "
    "was copied. To tell the campus about a problem, make a new report.")
REFUSED_PAGE_WORDS = [
    case.SAFETY_LINE,
    REFUSED_TITLE,
    REFUSED_WORDS,
    case.RIDE_BACK_MARK,
]

#: The walk's own copies of the inbound SMS webhook's calm reply lines (#812),
#: never read from `api/app.py` constants.
SMS_RECEIVED = "Your report was received."
SMS_QUEUED = "Your report was received and is queued — not yet processed."


#: The exact HTML element tag set `receipt_door.refused_page()` (via
#: `ride_back._html`) emits; any other start or end tag (such as `script`,
#: `style`, `svg`, or a custom element carrying a status in its tag name) is
#: rejected. Note that `ride_back._html` omits `<head>`.
REFUSED_ALLOWED_TAGS = frozenset({
    "html", "meta", "title", "body", "p", "h1", "small",
})

#: The exact HTML shell attributes `ride_back._html` emits on a refused page;
#: any other attribute (such as `value`, `title`, `alt`, `placeholder`,
#: `aria-label`, `data-*`, or an extra `<meta content=...>`) is flagged so no
#: report status can hide outside text nodes.
REFUSED_SAFE_ATTRS = frozenset({
    ("html", "lang", "en"),
    ("meta", "charset", "utf-8"),
    ("meta", "name", "viewport"),
    ("meta", "content", "width=device-width,initial-scale=1"),
    ("body", "style", "font:16px/1.5 system-ui;margin:2rem auto;"
                      "max-width:34rem;overflow-wrap:anywhere"),
})


class _RefusedSurface(HTMLParser):
    """Audits every channel of a refused HTML page: all text nodes (including
    inside script/style, never skipped), any start or end tag outside
    `REFUSED_ALLOWED_TAGS`, malformed end tags (carrying trailing attributes or
    garbage, or `</>`), unclosed trailing markup at EOF, HTML comments,
    processing instructions, unexpected declarations, unknown declarations
    (`<`+`![CDATA[...]]>`), and any attribute outside `REFUSED_SAFE_ATTRS`."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.extras = []

    def parse_endtag(self, i):
        j = super().parse_endtag(i)
        if j > 0:
            raw = self.rawdata[i:j]
            if not re.fullmatch(r"</[A-Za-z0-9]+>", raw):
                self.extras.append(f"malformed end tag {raw!r}")
        return j

    def close(self):
        if self.rawdata:
            self.extras.append(f"unclosed markup at eof {self.rawdata!r}")
        super().close()

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t not in REFUSED_ALLOWED_TAGS:
            self.extras.append(f"disallowed tag <{t}>")
        for name, value in attrs:
            key = (t, name.lower(), "" if value is None else value)
            if key not in REFUSED_SAFE_ATTRS:
                self.extras.append(f"unexpected attr {t}@{name}={value!r}")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t not in REFUSED_ALLOWED_TAGS:
            self.extras.append(f"disallowed end tag </{t}>")

    def handle_data(self, data):
        piece = " ".join(data.split())
        if piece:
            self.parts.append(piece)

    def handle_comment(self, data):
        self.extras.append(f"html comment {data!r}")

    def handle_pi(self, data):
        self.extras.append(f"processing instruction {data!r}")

    def handle_decl(self, decl):
        if " ".join(decl.split()).lower() != "doctype html":
            self.extras.append(f"unexpected decl {decl!r}")

    def unknown_decl(self, data):
        self.extras.append(f"unknown decl {data!r}")


def refused_surface(html):
    reader = _RefusedSurface()
    reader.feed(html)
    reader.close()
    return " ".join(reader.parts), reader.extras


#: Repo's own `web/` directory (holding `node_modules/typescript`), resolved
#: from this test file rather than from any caller-supplied `web/src` root so
#: tests scanning a temporary copy of `web/src/` still find the locked compiler.
_WEB_DIR = pathlib.Path(__file__).resolve().parents[3] / "web"

#: TypeScript TSX AST analyzer executed via `node -e` against the locked
#: `web/node_modules/typescript` compiler. Accepts `{path: sourceText}` JSON
#: on stdin and writes `{path: [[method, route], ...]}` JSON to stdout.
_TS_SCREEN_CALLS_JS = r"""
const fs = require('fs');
const ts = require('typescript');

const input = JSON.parse(fs.readFileSync(0, 'utf8'));

function unwrap(node) {
  let cur = node;
  while (cur) {
    if (
      ts.isParenthesizedExpression(cur) ||
      ts.isAsExpression(cur) ||
      ts.isTypeAssertionExpression(cur) ||
      ts.isSatisfiesExpression(cur) ||
      ts.isNonNullExpression(cur)
    ) {
      cur = cur.expression;
    } else {
      break;
    }
  }
  return cur;
}

function unwrapComponentInit(node) {
  let cur = unwrap(node);
  while (cur && ts.isCallExpression(cur) && cur.arguments.length >= 1) {
    const callee = unwrap(cur.expression);
    const name = ts.isIdentifier(callee)
      ? callee.text
      : (ts.isPropertyAccessExpression(callee) ? callee.name.text : null);
    if (name === 'memo' || name === 'forwardRef') {
      cur = unwrap(cur.arguments[0]);
    } else {
      break;
    }
  }
  return cur;
}

function isFunctionLike(node) {
  return (
    ts.isFunctionDeclaration(node) ||
    ts.isFunctionExpression(node) ||
    ts.isArrowFunction(node) ||
    ts.isMethodDeclaration(node) ||
    ts.isGetAccessorDeclaration(node) ||
    ts.isSetAccessorDeclaration(node) ||
    ts.isConstructorDeclaration(node)
  );
}

function collectBindingIdents(nameNode, out) {
  if (!nameNode) return;
  if (ts.isIdentifier(nameNode)) {
    out.push(nameNode);
  } else if (ts.isObjectBindingPattern(nameNode)) {
    for (const el of nameNode.elements) {
      collectBindingIdents(el.name, out);
    }
  } else if (ts.isArrayBindingPattern(nameNode)) {
    for (const el of nameNode.elements) {
      if (ts.isBindingElement(el)) {
        collectBindingIdents(el.name, out);
      }
    }
  }
}

function propKeyName(nameNode) {
  if (!nameNode) return null;
  if (
    ts.isIdentifier(nameNode) ||
    ts.isStringLiteral(nameNode) ||
    ts.isNumericLiteral(nameNode)
  ) {
    return nameNode.text;
  }
  if (ts.isComputedPropertyName(nameNode)) {
    const inner = unwrap(nameNode.expression);
    if (ts.isStringLiteral(inner) || ts.isNoSubstitutionTemplateLiteral(inner)) {
      return inner.text;
    }
  }
  return null;
}

function isTypeOnlyChild(parent, child) {
  if (
    ts.isTypeNode(child) ||
    ts.isTypeParameterDeclaration(child) ||
    ts.isInterfaceDeclaration(child) ||
    ts.isTypeAliasDeclaration(child)
  ) {
    return true;
  }
  if (ts.isParameter(parent) && child === parent.type) return true;
  if (ts.isVariableDeclaration(parent) && child === parent.type) return true;
  if (isFunctionLike(parent) && child === parent.type) return true;
  if (
    (ts.isAsExpression(parent) ||
      ts.isTypeAssertionExpression(parent) ||
      ts.isSatisfiesExpression(parent)) &&
    child === parent.type
  ) {
    return true;
  }
  return false;
}

function analyzeFile(filePath, text) {
  const sf = ts.createSourceFile(
    filePath,
    text,
    ts.ScriptTarget.Latest,
    true,
    ts.ScriptKind.TSX,
  );

  let nextBindingId = 1;
  function makeScope(parent, isFunctionScope, paramScope = null) {
    return { parent, isFunctionScope, paramScope, bindings: new Map() };
  }
  function enclosingFunctionScope(scope) {
    let cur = scope;
    while (cur && !cur.isFunctionScope) cur = cur.parent;
    return cur || scope;
  }
  function lookup(scope, name) {
    let cur = scope;
    while (cur) {
      const b = cur.bindings.get(name);
      if (b) return b;
      cur = cur.parent;
    }
    return null;
  }
  function isUninitParamVar(targetScope, name, hasInit) {
    return (
      !hasInit &&
      !!targetScope.paramScope &&
      !targetScope.bindings.has(name) &&
      targetScope.paramScope.bindings.has(name)
    );
  }
  function registerBinding(scope, name, kind, node) {
    const b = {
      id: nextBindingId++,
      name,
      kind,
      node: node || null,
      fnNode: null,
      isConsoleRead: false,
      objInits: [],
      aliasTargets: [],
      destructuredProp: null,
    };
    scope.bindings.set(name, b);
    return b;
  }

  function recordBindingInit(b, init, evalScope) {
    if (!b || !init) return;
    b.aliasTargets.push({ expr: init, scope: evalScope });
    if (ts.isCallExpression(init)) {
      const callee = unwrap(init.expression);
      if (ts.isIdentifier(callee) && callee.text === 'useConsoleRead') {
        const cb = lookup(evalScope, 'useConsoleRead');
        if (!cb || cb.kind === 'import') {
          b.isConsoleRead = true;
        }
      }
    }
    if (ts.isObjectLiteralExpression(init)) {
      b.objInits.push({ expr: init, scope: evalScope });
    }
  }

  const nodeScope = new WeakMap();
  const fnMetaByNode = new Map();

  function hoistVars(container, fnScope) {
    function walk(n) {
      if (!n) return;
      if (isFunctionLike(n) && n !== container) return;
      if (ts.isVariableStatement(n)) {
        const flags = n.declarationList.flags;
        if (!(flags & (ts.NodeFlags.Let | ts.NodeFlags.Const))) {
          for (const d of n.declarationList.declarations) {
            const hasInit = !!d.initializer;
            const idents = [];
            collectBindingIdents(d.name, idents);
            for (const id of idents) {
              if (isUninitParamVar(fnScope, id.text, hasInit)) continue;
              if (!fnScope.bindings.has(id.text)) {
                registerBinding(fnScope, id.text, 'var', d);
              }
            }
          }
        }
      } else if (
        ts.isForStatement(n) ||
        ts.isForInStatement(n) ||
        ts.isForOfStatement(n)
      ) {
        if (n.initializer && ts.isVariableDeclarationList(n.initializer)) {
          const flags = n.initializer.flags;
          if (!(flags & (ts.NodeFlags.Let | ts.NodeFlags.Const))) {
            const isIter = ts.isForInStatement(n) || ts.isForOfStatement(n);
            for (const d of n.initializer.declarations) {
              const hasInit = isIter || !!d.initializer;
              const idents = [];
              collectBindingIdents(d.name, idents);
              for (const id of idents) {
                if (isUninitParamVar(fnScope, id.text, hasInit)) continue;
                if (!fnScope.bindings.has(id.text)) {
                  registerBinding(fnScope, id.text, 'var', d);
                }
              }
            }
          }
        }
      }
      ts.forEachChild(n, walk);
    }
    ts.forEachChild(container, walk);
  }

  function prebindStatements(stmts, scope) {
    for (const st of stmts) {
      if (ts.isFunctionDeclaration(st) && st.name) {
        const b = registerBinding(scope, st.name.text, 'function', st);
        b.fnNode = st;
      } else if (ts.isVariableStatement(st)) {
        const flags = st.declarationList.flags;
        const isBlockScoped = !!(flags & (ts.NodeFlags.Let | ts.NodeFlags.Const));
        const target = isBlockScoped ? scope : enclosingFunctionScope(scope);
        for (const d of st.declarationList.declarations) {
          const hasInit = !!d.initializer;
          const idents = [];
          collectBindingIdents(d.name, idents);
          for (const id of idents) {
            if (!isBlockScoped && isUninitParamVar(target, id.text, hasInit)) {
              continue;
            }
            if (!target.bindings.has(id.text)) {
              registerBinding(target, id.text, isBlockScoped ? 'let' : 'var', d);
            }
          }
          if (ts.isIdentifier(d.name) && d.initializer) {
            const b = target.bindings.get(d.name.text);
            const fnInit = unwrapComponentInit(d.initializer);
            if (
              b &&
              fnInit &&
              (ts.isArrowFunction(fnInit) || ts.isFunctionExpression(fnInit))
            ) {
              b.fnNode = fnInit;
            }
          }
        }
      } else if (ts.isClassDeclaration(st) && st.name) {
        if (!scope.bindings.has(st.name.text)) {
          registerBinding(scope, st.name.text, 'class', st);
        }
      } else if (ts.isImportDeclaration(st) && st.importClause) {
        const ic = st.importClause;
        if (ic.name) registerBinding(scope, ic.name.text, 'import', ic);
        if (ic.namedBindings) {
          if (ts.isNamespaceImport(ic.namedBindings)) {
            registerBinding(
              scope,
              ic.namedBindings.name.text,
              'import',
              ic.namedBindings,
            );
          } else if (ts.isNamedImports(ic.namedBindings)) {
            for (const el of ic.namedBindings.elements) {
              registerBinding(scope, el.name.text, 'import', el);
            }
          }
        }
      }
    }
  }

  function bindPattern(
    nameNode,
    targetScope,
    evalScope,
    kind,
    declNode,
    initExpr,
    hasInit = true,
  ) {
    if (ts.isIdentifier(nameNode)) {
      if (kind === 'var' && isUninitParamVar(targetScope, nameNode.text, hasInit)) {
        return targetScope.paramScope.bindings.get(nameNode.text);
      }
      let b = targetScope.bindings.get(nameNode.text);
      if (!b || kind === 'param' || kind === 'catch') {
        b = registerBinding(targetScope, nameNode.text, kind, declNode);
      }
      return b;
    }
    if (ts.isObjectBindingPattern(nameNode)) {
      for (const el of nameNode.elements) {
        if (el.initializer) buildScopes(el.initializer, evalScope);
        const propName = el.propertyName
          ? propKeyName(el.propertyName)
          : (ts.isIdentifier(el.name) ? el.name.text : null);
        const bound = bindPattern(el.name, targetScope, evalScope, kind, el, null, true);
        if (bound && el.initializer) {
          recordBindingInit(bound, unwrap(el.initializer), evalScope);
        }
        if (bound && initExpr && propName) {
          bound.destructuredProp = { srcExpr: initExpr, srcScope: evalScope, propName };
        }
      }
    } else if (ts.isArrayBindingPattern(nameNode)) {
      for (const el of nameNode.elements) {
        if (ts.isBindingElement(el)) {
          if (el.initializer) buildScopes(el.initializer, evalScope);
          const bound = bindPattern(el.name, targetScope, evalScope, kind, el, null, true);
          if (bound && el.initializer) {
            recordBindingInit(bound, unwrap(el.initializer), evalScope);
          }
        }
      }
    }
    return null;
  }

  function buildFunctionScope(fnNode, parentScope, bindingForFn) {
    let fnParent = parentScope;
    if (ts.isFunctionExpression(fnNode) && fnNode.name) {
      fnParent = makeScope(parentScope, false);
      const selfB = registerBinding(fnParent, fnNode.name.text, 'function', fnNode);
      selfB.fnNode = fnNode;
    }
    let paramScope = makeScope(fnParent, true);

    const paramBindings = [];
    const propUrlIds = new Set();
    let propsObjId = null;

    for (let idx = 0; idx < fnNode.parameters.length; idx++) {
      const p = fnNode.parameters[idx];
      // Evaluate default initializers in the scope containing only earlier params.
      const initScope = paramScope;
      if (p.initializer) {
        buildScopes(p.initializer, initScope);
        paramScope = makeScope(paramScope, false);
      }
      if (ts.isIdentifier(p.name)) {
        const pb = registerBinding(paramScope, p.name.text, 'param', p);
        if (p.initializer) {
          recordBindingInit(pb, unwrap(p.initializer), initScope);
        }
        paramBindings.push({ index: idx, binding: pb });
        if (idx === 0) propsObjId = pb.id;
      } else if (ts.isObjectBindingPattern(p.name)) {
        for (const el of p.name.elements) {
          const elInitScope = paramScope;
          if (el.initializer) {
            buildScopes(el.initializer, elInitScope);
            paramScope = makeScope(paramScope, false);
          }
          const propName = el.propertyName
            ? propKeyName(el.propertyName)
            : (ts.isIdentifier(el.name) ? el.name.text : null);
          const bound = bindPattern(el.name, paramScope, elInitScope, 'param', el, null, true);
          if (bound && el.initializer) {
            recordBindingInit(bound, unwrap(el.initializer), elInitScope);
          }
          if (idx === 0 && propName === 'url' && bound) {
            propUrlIds.add(bound.id);
          }
        }
      } else {
        bindPattern(p.name, paramScope, initScope, 'param', p, null, true);
      }
    }

    // Collect all parameter bindings into one lookup map for `var` redecl checks.
    const allParamScope = makeScope(paramScope, true);
    for (let cur = paramScope; cur && cur !== fnParent; cur = cur.parent) {
      for (const [k, v] of cur.bindings.entries()) {
        if (!allParamScope.bindings.has(k)) allParamScope.bindings.set(k, v);
      }
    }
    nodeScope.set(fnNode, allParamScope);

    const name = bindingForFn
      ? bindingForFn.name
      : (fnNode.name && ts.isIdentifier(fnNode.name) ? fnNode.name.text : null);
    const isComponent = !!(name && /^[A-Z]/.test(name));
    fnMetaByNode.set(fnNode, {
      name,
      binding: bindingForFn || null,
      paramScope: allParamScope,
      paramBindings,
      propUrlIds,
      propsObjId,
      isComponent,
    });

    if (fnNode.body) {
      if (ts.isBlock(fnNode.body)) {
        const bodyScope = makeScope(allParamScope, true, allParamScope);
        hoistVars(fnNode.body, bodyScope);
        prebindStatements(fnNode.body.statements, bodyScope);
        nodeScope.set(fnNode.body, bodyScope);
        for (const st of fnNode.body.statements) {
          buildScopes(st, bodyScope);
        }
      } else {
        buildScopes(fnNode.body, allParamScope);
      }
    }
  }

  function buildScopes(node, scope) {
    if (!node) return;
    nodeScope.set(node, scope);

    if (isFunctionLike(node)) {
      let b = null;
      if (ts.isFunctionDeclaration(node) && node.name) {
        b = scope.bindings.get(node.name.text) || null;
      } else {
        let p = node.parent;
        while (p && !ts.isVariableDeclaration(p) && !ts.isStatement(p)) {
          p = p.parent;
        }
        if (
          p &&
          ts.isVariableDeclaration(p) &&
          ts.isIdentifier(p.name) &&
          p.initializer &&
          unwrapComponentInit(p.initializer) === node
        ) {
          b = lookup(scope, p.name.text);
        }
      }
      buildFunctionScope(node, scope, b);
      return;
    }

    if (ts.isBlock(node)) {
      const blockScope = makeScope(scope, false);
      nodeScope.set(node, blockScope);
      prebindStatements(node.statements, blockScope);
      for (const st of node.statements) {
        buildScopes(st, blockScope);
      }
      return;
    }

    if (
      ts.isForStatement(node) ||
      ts.isForInStatement(node) ||
      ts.isForOfStatement(node)
    ) {
      const loopScope = makeScope(scope, false);
      nodeScope.set(node, loopScope);
      if (node.initializer) {
        if (ts.isVariableDeclarationList(node.initializer)) {
          const flags = node.initializer.flags;
          const isBlockScoped = !!(flags & (ts.NodeFlags.Let | ts.NodeFlags.Const));
          const target = isBlockScoped ? loopScope : enclosingFunctionScope(loopScope);
          const isIter = ts.isForInStatement(node) || ts.isForOfStatement(node);
          for (const d of node.initializer.declarations) {
            if (d.initializer) buildScopes(d.initializer, loopScope);
            const init = d.initializer ? unwrap(d.initializer) : null;
            const b = bindPattern(
              d.name,
              target,
              loopScope,
              isBlockScoped ? 'let' : 'var',
              d,
              init,
              isIter || !!init,
            );
            recordBindingInit(b, init, loopScope);
          }
        } else {
          buildScopes(node.initializer, loopScope);
        }
      }
      if (ts.isForStatement(node)) {
        if (node.condition) buildScopes(node.condition, loopScope);
        if (node.incrementor) buildScopes(node.incrementor, loopScope);
      } else if (node.expression) {
        buildScopes(node.expression, loopScope);
      }
      buildScopes(node.statement, loopScope);
      return;
    }

    if (ts.isCatchClause(node)) {
      const catchScope = makeScope(scope, false);
      nodeScope.set(node, catchScope);
      if (node.variableDeclaration) {
        bindPattern(
          node.variableDeclaration.name,
          catchScope,
          catchScope,
          'catch',
          node.variableDeclaration,
          null,
        );
      }
      if (node.block) {
        nodeScope.set(node.block, catchScope);
        prebindStatements(node.block.statements, catchScope);
        for (const st of node.block.statements) {
          buildScopes(st, catchScope);
        }
      }
      return;
    }

    if (ts.isCaseBlock(node)) {
      const caseScope = makeScope(scope, false);
      nodeScope.set(node, caseScope);
      for (const cl of node.clauses) {
        prebindStatements(cl.statements, caseScope);
      }
      for (const cl of node.clauses) {
        if (ts.isCaseClause(cl)) buildScopes(cl.expression, caseScope);
        for (const st of cl.statements) buildScopes(st, caseScope);
      }
      return;
    }

    if (ts.isVariableDeclaration(node)) {
      const parentList = node.parent;
      const flags = ts.isVariableDeclarationList(parentList) ? parentList.flags : 0;
      const isBlockScoped = !!(flags & (ts.NodeFlags.Let | ts.NodeFlags.Const));
      const target = isBlockScoped ? scope : enclosingFunctionScope(scope);
      if (node.initializer) {
        buildScopes(node.initializer, scope);
      }
      const init = node.initializer ? unwrap(node.initializer) : null;
      const b = bindPattern(
        node.name,
        target,
        scope,
        isBlockScoped ? 'let' : 'var',
        node,
        init,
        !!init,
      );
      recordBindingInit(b, init, scope);
      return;
    }

    if (
      ts.isBinaryExpression(node) &&
      node.operatorToken.kind === ts.SyntaxKind.EqualsToken
    ) {
      buildScopes(node.left, scope);
      buildScopes(node.right, scope);
      const lhs = unwrap(node.left);
      if (ts.isIdentifier(lhs)) {
        const b = lookup(scope, lhs.text);
        if (b && (b.kind === 'let' || b.kind === 'var' || b.kind === 'param')) {
          const rhs = unwrap(node.right);
          b.aliasTargets.push({ expr: rhs, scope });
          if (ts.isObjectLiteralExpression(rhs)) {
            b.objInits.push({ expr: rhs, scope });
          }
        }
      }
      return;
    }

    ts.forEachChild(node, (child) => {
      if (!isTypeOnlyChild(node, child)) {
        buildScopes(child, scope);
      }
    });
  }

  const rootScope = makeScope(null, true);
  nodeScope.set(sf, rootScope);
  hoistVars(sf, rootScope);
  prebindStatements(sf.statements, rootScope);
  for (const st of sf.statements) {
    buildScopes(st, rootScope);
  }

  function evalStrings(expr, scope, visited, allowIdents) {
    const e = unwrap(expr);
    if (!e) return [];
    if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) {
      return [e.text];
    }
    if (ts.isTemplateExpression(e)) {
      let acc = [e.head.text];
      for (const sp of e.templateSpans) {
        const vals = allowIdents
          ? evalStrings(sp.expression, scope, new Set(visited), true)
          : [];
        const parts = vals.length > 0 ? vals : ['{}'];
        const next = [];
        for (const prefix of acc) {
          for (const part of parts) {
            next.push(prefix + part + sp.literal.text);
            if (next.length >= 16) break;
          }
          if (next.length >= 16) break;
        }
        acc = next;
      }
      return acc;
    }
    if (ts.isConditionalExpression(e)) {
      return [
        ...evalStrings(e.whenTrue, scope, visited, allowIdents),
        ...evalStrings(e.whenFalse, scope, visited, allowIdents),
      ];
    }
    if (ts.isBinaryExpression(e)) {
      const op = e.operatorToken.kind;
      if (
        op === ts.SyntaxKind.QuestionQuestionToken ||
        op === ts.SyntaxKind.BarBarToken
      ) {
        return [
          ...evalStrings(e.left, scope, visited, allowIdents),
          ...evalStrings(e.right, scope, visited, allowIdents),
        ];
      }
      if (op === ts.SyntaxKind.PlusToken) {
        const left = evalStrings(e.left, scope, visited, allowIdents);
        if (left.length > 0) {
          const right = evalStrings(e.right, scope, visited, allowIdents);
          const rhs = right.length > 0 ? right : ['{}'];
          const out = [];
          for (const l of left) {
            for (const r of rhs) {
              out.push(l + r);
              if (out.length >= 16) return out;
            }
          }
          return out;
        }
      }
    }
    if (allowIdents && ts.isIdentifier(e) && scope) {
      const b = lookup(scope, e.text);
      if (!b || visited.has(b.id)) return [];
      visited.add(b.id);
      const out = [];
      for (const target of b.aliasTargets) {
        out.push(...evalStrings(target.expr, target.scope, visited, true));
      }
      return out;
    }
    return [];
  }

  function evalRoutes(expr, scope, allowIdents = true) {
    const out = [];
    for (const s of evalStrings(expr, scope, new Set(), allowIdents)) {
      if (s.startsWith('/')) {
        out.push(s.split('?')[0]);
      }
    }
    return out;
  }

  function isGlobalFetch(expr, scope) {
    const e = unwrap(expr);
    if (!e) return false;
    if (ts.isIdentifier(e)) {
      if (e.text !== 'fetch') return false;
      const b = lookup(scope, 'fetch');
      return !b || b.kind === 'import';
    }
    if (ts.isPropertyAccessExpression(e) && e.name.text === 'fetch') {
      const base = unwrap(e.expression);
      if (
        ts.isIdentifier(base) &&
        (base.text === 'globalThis' || base.text === 'window')
      ) {
        return !lookup(scope, base.text);
      }
    }
    return false;
  }

  function collectInitObjects(expr, scope, visited) {
    const e = unwrap(expr);
    if (!e) return [];
    if (ts.isObjectLiteralExpression(e)) {
      return [{ expr: e, scope }];
    }
    if (ts.isConditionalExpression(e)) {
      return [
        ...collectInitObjects(e.whenTrue, scope, new Set(visited)),
        ...collectInitObjects(e.whenFalse, scope, new Set(visited)),
      ];
    }
    if (ts.isBinaryExpression(e)) {
      const op = e.operatorToken.kind;
      if (
        op === ts.SyntaxKind.QuestionQuestionToken ||
        op === ts.SyntaxKind.BarBarToken
      ) {
        return [
          ...collectInitObjects(e.left, scope, new Set(visited)),
          ...collectInitObjects(e.right, scope, new Set(visited)),
        ];
      }
    }
    if (ts.isIdentifier(e) && scope) {
      const b = lookup(scope, e.text);
      if (!b || visited.has(b.id)) return [];
      visited.add(b.id);
      const out = [];
      for (const target of b.aliasTargets) {
        out.push(...collectInitObjects(target.expr, target.scope, visited));
      }
      return out;
    }
    return [];
  }

  function methodsFromObjectLiteral(obj, objScope, visitedNodes) {
    if (visitedNodes.has(obj)) return null;
    visitedNodes.add(obj);
    let current = null;
    for (const prop of obj.properties) {
      if (ts.isSpreadAssignment(prop)) {
        const spreadObjs = collectInitObjects(prop.expression, objScope, new Set());
        const spreadMethods = new Set();
        let allDefined = spreadObjs.length > 0;
        for (const { expr: sObj, scope: sScope } of spreadObjs) {
          const sub = methodsFromObjectLiteral(sObj, sScope, new Set(visitedNodes));
          if (sub && sub.size > 0) {
            for (const m of sub) spreadMethods.add(m);
          } else {
            allDefined = false;
          }
        }
        if (spreadMethods.size > 0) {
          if (allDefined || current === null) {
            current = spreadMethods;
          } else {
            for (const m of spreadMethods) current.add(m);
          }
        }
      } else if (
        ts.isPropertyAssignment(prop) &&
        propKeyName(prop.name) === 'method'
      ) {
        const vals = new Set();
        for (const v of evalStrings(prop.initializer, objScope, new Set(), true)) {
          if (/^[A-Za-z]+$/.test(v)) vals.add(v.toUpperCase());
        }
        current = vals.size > 0 ? vals : null;
      } else if (
        ts.isShorthandPropertyAssignment(prop) &&
        prop.name.text === 'method'
      ) {
        const vals = new Set();
        for (const v of evalStrings(prop.name, objScope, new Set(), true)) {
          if (/^[A-Za-z]+$/.test(v)) vals.add(v.toUpperCase());
        }
        current = vals.size > 0 ? vals : null;
      }
    }
    return current;
  }

  function extractFetchMethods(callNode, scope) {
    if (callNode.arguments.length < 2) return ['GET'];
    const objs = collectInitObjects(callNode.arguments[1], scope, new Set());
    if (objs.length === 0) return ['GET'];
    const methods = new Set();
    for (const { expr: obj, scope: objScope } of objs) {
      const found = methodsFromObjectLiteral(obj, objScope, new Set());
      if (found && found.size > 0) {
        for (const m of found) methods.add(m);
      } else {
        methods.add('GET');
      }
    }
    return methods.size > 0 ? [...methods] : ['GET'];
  }

  function isPropsObjExpr(expr, scope, fnMeta, visited) {
    if (fnMeta.propsObjId === null) return false;
    const e = unwrap(expr);
    if (!e || !ts.isIdentifier(e) || !scope) return false;
    const b = lookup(scope, e.text);
    if (!b) return false;
    if (b.id === fnMeta.propsObjId) return true;
    if (visited.has(b.id)) return false;
    visited.add(b.id);
    for (const target of b.aliasTargets) {
      if (isPropsObjExpr(target.expr, target.scope, fnMeta, visited)) {
        return true;
      }
    }
    return false;
  }

  function exprOrigins(expr, scope, fnMeta, visited) {
    const res = { paramIndices: new Set(), isComponentUrlProp: false };
    const e = unwrap(expr);
    if (!e || !scope) return res;

    if (ts.isIdentifier(e)) {
      const b = lookup(scope, e.text);
      if (!b || visited.has(b.id)) return res;
      visited.add(b.id);
      for (const pb of fnMeta.paramBindings) {
        if (pb.binding.id === b.id) res.paramIndices.add(pb.index);
      }
      if (fnMeta.propUrlIds.has(b.id)) {
        res.isComponentUrlProp = true;
      }
      if (
        b.destructuredProp &&
        b.destructuredProp.propName === 'url' &&
        isPropsObjExpr(
          b.destructuredProp.srcExpr,
          b.destructuredProp.srcScope,
          fnMeta,
          new Set(visited),
        )
      ) {
        res.isComponentUrlProp = true;
      }
      for (const target of b.aliasTargets) {
        const sub = exprOrigins(target.expr, target.scope, fnMeta, visited);
        for (const i of sub.paramIndices) res.paramIndices.add(i);
        if (sub.isComponentUrlProp) res.isComponentUrlProp = true;
      }
      return res;
    }

    if (ts.isPropertyAccessExpression(e) && e.name.text === 'url') {
      if (isPropsObjExpr(e.expression, scope, fnMeta, new Set(visited))) {
        res.isComponentUrlProp = true;
      }
      return res;
    }

    if (ts.isElementAccessExpression(e)) {
      const arg = unwrap(e.argumentExpression);
      if (
        arg &&
        (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)) &&
        arg.text === 'url' &&
        isPropsObjExpr(e.expression, scope, fnMeta, new Set(visited))
      ) {
        res.isComponentUrlProp = true;
      }
      return res;
    }

    if (ts.isTemplateExpression(e)) {
      if (e.head.text === '' && e.templateSpans.length >= 1) {
        const tail = e.templateSpans[0].literal.text;
        const ok = e.templateSpans.length === 1
          ? (tail === '' || tail.startsWith('?'))
          : tail.startsWith('?');
        if (ok) {
          const sub = exprOrigins(
            e.templateSpans[0].expression,
            scope,
            fnMeta,
            new Set(visited),
          );
          for (const i of sub.paramIndices) res.paramIndices.add(i);
          if (sub.isComponentUrlProp) res.isComponentUrlProp = true;
        }
      }
      return res;
    }

    if (ts.isConditionalExpression(e)) {
      for (const branch of [e.whenTrue, e.whenFalse]) {
        const sub = exprOrigins(branch, scope, fnMeta, new Set(visited));
        for (const i of sub.paramIndices) res.paramIndices.add(i);
        if (sub.isComponentUrlProp) res.isComponentUrlProp = true;
      }
      return res;
    }

    if (ts.isBinaryExpression(e)) {
      const op = e.operatorToken.kind;
      if (
        op === ts.SyntaxKind.QuestionQuestionToken ||
        op === ts.SyntaxKind.BarBarToken
      ) {
        for (const branch of [e.left, e.right]) {
          const sub = exprOrigins(branch, scope, fnMeta, new Set(visited));
          for (const i of sub.paramIndices) res.paramIndices.add(i);
          if (sub.isComponentUrlProp) res.isComponentUrlProp = true;
        }
      } else if (op === ts.SyntaxKind.PlusToken) {
        const rhsVals = evalStrings(e.right, scope, new Set(), true);
        if (
          rhsVals.length > 0 &&
          rhsVals.every((s) => s === '' || s.startsWith('?'))
        ) {
          const sub = exprOrigins(e.left, scope, fnMeta, new Set(visited));
          for (const i of sub.paramIndices) res.paramIndices.add(i);
          if (sub.isComponentUrlProp) res.isComponentUrlProp = true;
        }
      }
    }
    return res;
  }

  function findJsxAttr(attrs, name) {
    for (const prop of attrs.properties) {
      if (ts.isJsxAttribute(prop) && ts.isIdentifier(prop.name) && prop.name.text === name) {
        return prop;
      }
    }
    return null;
  }

  // Fixed-point analysis of fetching helper functions and React components
  const helperParamMethods = new Map();
  const componentUrlMethods = new Map();

  function addHelperMethod(fnNode, idx, method) {
    let byIdx = helperParamMethods.get(fnNode);
    if (!byIdx) {
      byIdx = new Map();
      helperParamMethods.set(fnNode, byIdx);
    }
    let set = byIdx.get(idx);
    if (!set) {
      set = new Set();
      byIdx.set(idx, set);
    }
    if (!set.has(method)) {
      set.add(method);
      return true;
    }
    return false;
  }

  function addComponentMethod(fnNode, method) {
    let set = componentUrlMethods.get(fnNode);
    if (!set) {
      set = new Set();
      componentUrlMethods.set(fnNode, set);
    }
    if (!set.has(method)) {
      set.add(method);
      return true;
    }
    return false;
  }

  let changed = true;
  while (changed) {
    changed = false;
    for (const [fnNode, fnMeta] of fnMetaByNode.entries()) {
      if (!fnNode.body) continue;

      function applyOrigins(origins, methods) {
        for (const idx of origins.paramIndices) {
          for (const m of methods) {
            if (addHelperMethod(fnNode, idx, m)) changed = true;
          }
        }
        if (fnMeta.isComponent && origins.isComponentUrlProp) {
          for (const m of methods) {
            if (addComponentMethod(fnNode, m)) changed = true;
          }
        }
      }

      function scan(node) {
        if (!node) return;
        const s = nodeScope.get(node);
        if (ts.isCallExpression(node) && s) {
          if (isGlobalFetch(node.expression, s) && node.arguments.length >= 1) {
            const origins = exprOrigins(node.arguments[0], s, fnMeta, new Set());
            if (origins.paramIndices.size > 0 || origins.isComponentUrlProp) {
              applyOrigins(origins, extractFetchMethods(node, s));
            }
          } else {
            const callee = unwrap(node.expression);
            if (callee && ts.isIdentifier(callee)) {
              const calleeB = lookup(s, callee.text);
              if (calleeB && calleeB.isConsoleRead && node.arguments.length >= 1) {
                const origins = exprOrigins(node.arguments[0], s, fnMeta, new Set());
                if (origins.paramIndices.size > 0 || origins.isComponentUrlProp) {
                  applyOrigins(origins, ['GET']);
                }
              } else if (calleeB && calleeB.fnNode) {
                const targetMap = helperParamMethods.get(calleeB.fnNode);
                if (targetMap) {
                  for (const [targetIdx, targetMethods] of targetMap.entries()) {
                    if (targetIdx < node.arguments.length) {
                      const origins = exprOrigins(
                        node.arguments[targetIdx],
                        s,
                        fnMeta,
                        new Set(),
                      );
                      if (origins.paramIndices.size > 0 || origins.isComponentUrlProp) {
                        applyOrigins(origins, [...targetMethods]);
                      }
                    }
                  }
                }
              }
            }
          }
        } else if (
          (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) &&
          s &&
          ts.isIdentifier(node.tagName) &&
          /^[A-Z]/.test(node.tagName.text)
        ) {
          const compB = lookup(s, node.tagName.text);
          const targetMethods =
            compB && compB.fnNode ? componentUrlMethods.get(compB.fnNode) : null;
          if (targetMethods && targetMethods.size > 0) {
            const urlAttr = findJsxAttr(node.attributes, 'url');
            if (
              urlAttr &&
              urlAttr.initializer &&
              ts.isJsxExpression(urlAttr.initializer) &&
              urlAttr.initializer.expression
            ) {
              const origins = exprOrigins(
                urlAttr.initializer.expression,
                s,
                fnMeta,
                new Set(),
              );
              if (origins.paramIndices.size > 0 || origins.isComponentUrlProp) {
                applyOrigins(origins, [...targetMethods]);
              }
            }
          }
        }
        ts.forEachChild(node, (child) => {
          if (!isTypeOnlyChild(node, child)) scan(child);
        });
      }

      for (const p of fnNode.parameters) {
        if (p.initializer) scan(p.initializer);
      }
      scan(fnNode.body);
    }
  }

  // Final pass: collect every genuine (method, route) call in the file
  const calls = [];
  function collect(node) {
    if (!node) return;
    const s = nodeScope.get(node);
    if (ts.isCallExpression(node) && s) {
      if (isGlobalFetch(node.expression, s) && node.arguments.length >= 1) {
        const routes = evalRoutes(node.arguments[0], s, true);
        if (routes.length > 0) {
          const methods = extractFetchMethods(node, s);
          for (const m of methods) {
            for (const r of routes) calls.push([m, r]);
          }
        }
      } else {
        const callee = unwrap(node.expression);
        if (callee && ts.isIdentifier(callee)) {
          const calleeB = lookup(s, callee.text);
          if (calleeB && calleeB.isConsoleRead && node.arguments.length >= 1) {
            for (const r of evalRoutes(node.arguments[0], s, true)) {
              calls.push(['GET', r]);
            }
          } else if (calleeB && calleeB.fnNode) {
            const targetMap = helperParamMethods.get(calleeB.fnNode);
            if (targetMap) {
              for (const [targetIdx, targetMethods] of targetMap.entries()) {
                if (targetIdx < node.arguments.length) {
                  const routes = evalRoutes(node.arguments[targetIdx], s, true);
                  for (const m of targetMethods) {
                    for (const r of routes) calls.push([m, r]);
                  }
                }
              }
            }
          }
        }
      }
    } else if (
      (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) &&
      s &&
      ts.isIdentifier(node.tagName)
    ) {
      const tag = node.tagName.text;
      if (/^[A-Z]/.test(tag)) {
        const compB = lookup(s, tag);
        const targetMethods =
          compB && compB.fnNode ? componentUrlMethods.get(compB.fnNode) : null;
        if (targetMethods && targetMethods.size > 0) {
          const urlAttr = findJsxAttr(node.attributes, 'url');
          if (urlAttr && urlAttr.initializer) {
            let routes = [];
            if (ts.isStringLiteral(urlAttr.initializer)) {
              routes = evalRoutes(urlAttr.initializer, s, false);
            } else if (
              ts.isJsxExpression(urlAttr.initializer) &&
              urlAttr.initializer.expression
            ) {
              routes = evalRoutes(urlAttr.initializer.expression, s, true);
            }
            for (const m of targetMethods) {
              for (const r of routes) calls.push([m, r]);
            }
          }
        }
      } else {
        // Lowercase HTML elements: `url=` is never a call; `href={literal}` is GET.
        const hrefAttr = findJsxAttr(node.attributes, 'href');
        if (
          hrefAttr &&
          hrefAttr.initializer &&
          ts.isJsxExpression(hrefAttr.initializer) &&
          hrefAttr.initializer.expression
        ) {
          for (const r of evalRoutes(hrefAttr.initializer.expression, s, false)) {
            calls.push(['GET', r]);
          }
        }
      }
    }
    ts.forEachChild(node, (child) => {
      if (!isTypeOnlyChild(node, child)) collect(child);
    });
  }
  collect(sf);
  return calls;
}

const out = {};
for (const [filePath, text] of Object.entries(input)) {
  out[filePath] = analyzeFile(filePath, text);
}
process.stdout.write(JSON.stringify(out));
"""


def _screen_calls_files(files):
    """Run the TypeScript TSX AST analyzer in ONE `node` subprocess over a
    `{path: text}` mapping, returning `{path: [(method, route), ...]}`."""
    if not files:
        return {}
    done = subprocess.run(
        ["node", "-e", _TS_SCREEN_CALLS_JS],
        input=json.dumps(files),
        cwd=_WEB_DIR,
        text=True,
        capture_output=True,
        check=False,
    )
    if done.returncode != 0:
        detail = (done.stderr or done.stdout or "").strip()
        raise RuntimeError(
            f"TypeScript TSX AST analyzer failed (exit {done.returncode}): "
            f"{detail}"
        )
    parsed = json.loads(done.stdout)
    return {
        path: [(m, r) for m, r in pairs]
        for path, pairs in parsed.items()
    }


def _screen_calls(source):
    """What screen source CALLS (#812), parsed via the repo's locked
    TypeScript TSX AST compiler (`web/node_modules/typescript`).

    Accepts either a single TSX source string (returning `[(method, route)]`)
    or a `Path`/`os.PathLike` directory of `*.ts*` files (returning
    `{relative_path: [(method, route)]}` in a single `node` invocation)."""
    if isinstance(source, str):
        return _screen_calls_files({"screen.tsx": source})["screen.tsx"]
    root = pathlib.Path(source)
    if root.is_dir():
        texts = {
            str(path.relative_to(root)): path.read_text(encoding="utf-8")
            for path in sorted(root.rglob("*.ts*"))
            if ".test." not in path.name and ".fixture." not in path.name
        }
        return _screen_calls_files(texts)
    return _screen_calls_files(
        {root.name: root.read_text(encoding="utf-8")}
    )[root.name]


def _chain(exc):
    """An error, the errors it groups, and their causes, in order."""
    seen, todo = [], [exc]
    while todo:
        e = todo.pop(0)
        if e is None or any(e is s for s in seen):
            continue
        seen.append(e)
        todo += list(getattr(e, "exceptions", ())) + [e.__cause__,
                                                     e.__context__]
    return seen


class Unbuilt(AssertionError):
    """The one failure a NOT BUILT step's mark owns: its promise."""


#: Each step's row: method -> (step, what was driven and where it was read).
#: The state and the logins come from the run itself.
STEPS = {
    "test_00_who_connects_as_what": (
        "0", "who connects as what at the start, asked of the database at "
        "connect: the owner's one seeding connection, closed before step 1; "
        "the worker's and the API's connections; the walk's reader (read "
        "only); what the application's login can BECOME, read from the "
        "catalogs (no role membership, direct or inherited, so no SET ROLE "
        "to the owner or any superuser; no row-security bypass; no CREATE "
        "anywhere; owner of nothing), exactly what 0116 gives it; the "
        "member holds no cookie; each of four seats signs in on her own "
        "campus and whoami names her"),
    "test_01_the_screens_the_result_names_are_the_ones_on_main": (
        "0s", "the screens the result names exist under web/src, and each "
        "CALLS (parsed from its code, comments removed: a fetch, a fetching "
        "helper, a form's url, a link) the method and route its step acts "
        "through, which the running app's own route matching takes; no "
        "named screen calls a route the app does not take; the API-served "
        "pages are routes of the app; the acts the result calls screenless "
        "are called by no file under web/src. Whether a screen's button "
        "reaches that call is not read (no browser): that is each screen's "
        "keyboard row, NOT PROVED"),
    "test_11_the_member_reports_an_access_problem_by_web": (
        "1.1", "report to proof: she reports the opener through "
        "POST /api/reports (card A); the door's answer flags no emergency; "
        "her receipt opens her page, read as served: it says her report was "
        "received, in the walk's copy of today's draft"),
    "test_12_the_worker_understands_and_routes_and_her_page_names_who_has_it": (
        "1.2", "report to proof: one worker beat understands and routes it; "
        "her page, as served, names the place and the role that has it: at "
        "the walk's fixed clock (after hours) that is the doors desk's "
        "backup, the Campus access coordinator, in the register's words"),
    "test_13_the_approver_reads_the_draft_in_her_own_session": (
        "1.3a", "report to proof: the approver's own session reads card A's "
        "notices (GET /api/console/cards/{card}/notices): one draft, its "
        "words naming the place, addressed to the case's four people"),
    "test_14_the_operator_reads_her_queue_in_her_own_session": (
        "1.3", "report to proof: the approver's own session reads her queue "
        "(GET /api/console/queue) and finds card A; #464's gap is only the "
        "server's own refusal to assume the console's reader role, and any "
        "other failure of the read fails the step"),
    "test_15_a_stranger_cannot_reach_her_report": (
        "R1", "refusal: a stranger with no receipt, and with another "
        "campus's receipt over her report, gets the one refused page and "
        "writes no contest; another report's receipt opens that report's "
        "page, never hers"),
    "test_16_no_session_a_forged_session_and_another_campus_are_refused": (
        "R2", "refusal: the approval of card A's draft with no session, a "
        "forged session (its signature altered), a session whose payload "
        "is rewritten under another's signature, and a seat of another "
        "campus: 401 each, and the approver's own read still shows the "
        "draft"),
    "test_17_the_dispatcher_assigns_and_the_assignee_acknowledges": (
        "1.4", "report to proof: the dispatcher assigns card A in her "
        "session; her lane lists it awaiting acknowledgment; the assignee "
        "acknowledges in her own session; the dispatcher's lane no longer "
        "lists it"),
    "test_18_the_approver_approves_and_each_fate_is_recorded": (
        "1.5 / 5.1", "report to proof and notice: the approver approves; one "
        "beat sends; each phone read at the stand-in carrier (two reached "
        "once, one refused, STOP honoured); the stand-in mail wire holds "
        "one email, to the resident who said STOP (her email is her first "
        "channel and goes at the send), and her read shows the other three "
        "email rows queued (the campus's cascade holds email behind the text "
        "the beat tried); each fate in the approver's own "
        "read of the notice's ladder; the per-recipient fates are the walk's "
        "own read"),
    "test_19_a_correction_reaches_the_person_harmed": (
        "5.3", "notice: the approver corrects the approval (read from her "
        "own ledger read), the dispatcher confesses it, and the apology "
        "reaches the person harmed, read at her phone and at her address on "
        "the stand-in mail wire, and at no one else's phone or address"),
    "test_20_the_work_is_closed_and_verified_and_the_card_resolves": (
        "1.6", "report to proof: the approver ends the notice, the assignee "
        "closes the work order (its id is the walk's own read), the open "
        "clocks are answered, the assignee attests the fix; one beat; card A "
        "resolved and verified (the walk's own read); her page, as served, "
        "says the fix held, in the register's words"),
    "test_21_danger_words_by_web_put_911_first_and_hold_the_card": (
        "2.1", "emergency: danger words by web (card B): the door's answer "
        "flags the emergency (card A's did not), the screen's render is "
        "sealed once, and the approver's own holds read shows the card held "
        "(contact_attempted)"),
    "test_22_danger_words_by_text_put_911_first_and_hold_the_card": (
        "2.2", "emergency: danger words by text (card C) through the stand-in "
        "carrier: the reply at the texter's phone names 911 and leads with "
        "the register's safety line; the approver's "
        "holds read shows the card engaged and SMS-only (its id is the "
        "walk's own read)"),
    "test_23_the_emergency_page_reaches_the_on_call_person": (
        "2.4", "emergency: the worker pages the on-call for the emergency "
        "handoff itself: every emergency_handoff page the on-call's own lane "
        "shows on card B or C reached the stand-in pager, addressed to her; "
        "she acknowledges each in her own session, her lane stops waiting "
        "on it, and the page's record names her (the walk's own read)"),
    "test_24_a_named_human_confirms_each_handoff": (
        "2.3", "emergency: the approver confirms the handoff on B, is refused "
        "on C before any attempt, records the attempt and confirms C; her "
        "holds read shows both handoff_confirmed; one beat carries both "
        "cards on (active: the walk's own read)"),
    "test_30_she_returns_on_another_client_in_a_second_api_process": (
        "3", "return: a second API process (a new interpreter started while "
        "the first serves: the stand-in for a restart) and another client, "
        "her receipt: the same bytes as the first process, carrying exactly "
        "the closed-and-verified sentence step 1.6 walked"),
    "test_40_she_contests_through_her_receipt_page": (
        "4", "appeal: she contests through the form on her receipt page "
        "(POST /r/{receipt}); her page, as served, leads with her contest "
        "and that a named human holds it (the walk's copy of today's "
        "draft), and says nothing of an answer; "
        "the dispatcher's own list of open appeals shows it and the seat "
        "the product routed it to"),
    "test_60_the_assignee_never_answers_and_the_work_is_handed_on": (
        "6", "fallback (card B): the dispatcher assigns with a one-minute "
        "clock (its deadline read: one minute on the database's clock); "
        "nobody answers; one beat opens the task; the page reaches the "
        "stand-in pager and the on-call's lane shows it as an "
        "escalation_task page on B; she acknowledges (her record read); the "
        "dispatcher hands the work on (the route's answer names her; the "
        "reason she typed is not read); the new assignee acknowledges"),
    "test_65_a_worker_killed_in_understanding_and_cut_connections_lose_nothing": (
        "8", "recovery: no card is left received by an earlier step (else "
        "the step names it); a worker process killed while it understands "
        "card D, and every connection of the application's login cut "
        "(pg_terminate_backend): the next worker reconnects and carries D "
        "on; no report is left received or understanding (the walk's own "
        "read). No send is in flight here: that is step 8b; the database "
        "itself restarts in 8c"),
    "test_67_a_worker_killed_during_dispatch_sends_nothing_twice": (
        "8b", "recovery: the approver approves D's notice; a worker process "
        "dies during its dispatch with one reachable person's text taken by "
        "the stand-in carrier and unanswered, and a second dies with the "
        "other's text LOST in flight (never taken); the approver's read "
        "shows two sending; past PS-5's 60 s the next worker calls both "
        "unknown and asks the carrier's list about each (the list's own "
        "record of the questions): the one it holds is found and accepted, "
        "never sent again; the one it does not hold waits, and past the "
        "15-minute window (an advanced send clock) is sent once more; each "
        "phone holds the notice once, and the approver's read shows every "
        "fate"),
    "test_68_the_database_restarts_and_the_worker_carries_on": (
        "8c", "recovery: a report is filed; the database restarts for real "
        "(the container the test helper started for this worker, through "
        "docker, and no other; the server's own start time read before and "
        "after); the worker's beat on its old connection fails, it "
        "reconnects as run_forever does and its next beat carries the "
        "report on; no report is left received or understanding (the walk's "
        "own read); nothing is sent again: the case's phones and the "
        "stand-in mail wire hold nothing new, a page that reaches the pager "
        "is one the pager never held and opened after the restart (the "
        "walk's own read), and no send's id is twice on the carrier's list. "
        "Nothing was in flight at the restart: an in-flight send is 8b's"),
    "test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one": (
        "7", "proof: the approver fetches card A's export; the stranger, "
        "holding the file, the authority's certificate and the head, runs "
        "the published verifier in its own process: GREEN; one rewritten "
        "actor: RED. Before that, the export is card A's whole record: "
        "nothing staged for A waits unfolded (the walk's own read) and "
        "every act the walk did on A is in it"),
    "test_80_the_probes_have_what_they_need": (
        "8x", "the probes' preconditions, walked: a second web report (card "
        "E) is understood and drafted, card B holds a draft, and an open "
        "clock waits at the desk, each read in the approver's own session"),
    "test_81_a_carrier_message_delivered_twice_makes_one_report": (
        "R4", "refusal: the stand-in carrier delivers the same text from the "
        "same phone twice to today's webhook; the first delivery makes "
        "exactly one report, and the two make one (the walk's own count). "
        "This step "
        "cannot flip on #486's landing alone: the change that lands #486 "
        "must put the carrier's message id into these two deliveries"),
    "test_82_an_operator_act_sent_twice_is_applied_once": (
        "R5a", "refusal: the approver resolves one open clock twice; the "
        "first is taken, the repeat is refused and the clock is gone from "
        "her list; the answer the first recorded (who, when, the note: the "
        "walk's own read, no operator read shows it) is unchanged by the "
        "repeat: applied once"),
    "test_83_a_repeated_operator_act_answers_its_known_outcome": (
        "R5", "refusal: the repeat of that act answers the act's known "
        "outcome (the same status and body as the first). This step cannot "
        "flip on #619's landing alone: the change that lands #619 must send "
        "R5a's two acts through the command id it adds"),
    "test_84_the_words_change_after_the_approver_reviewed_them": (
        "R3a", "the approver reads card E's draft in her session; the "
        "dispatcher then types an instruction into it; her session's read "
        "of the draft now carries the typed line in the words she would "
        "approve"),
    "test_85_an_approval_made_stale_by_changed_words_is_refused": (
        "R3", "refusal: the approver's approval of words she did not review "
        "is refused. Outside the mark: the answer is true of the state it "
        "leaves (a refusal left a draft, a success moved it, in her read), "
        "or the step FAILED"),
    "test_86_only_a_seat_with_the_approval_right_approves": (
        "1.5b", "report to proof: the assignee's seat, which has no approval "
        "right, approves card B's draft: refused. Outside the mark: the "
        "answer is true of the state it leaves (the approver's read), or the "
        "step FAILED"),
    "test_87_the_answer_to_her_contest_is_true_of_what_she_contested": (
        "4c", "appeal: the seat the product routed her contest to answers it "
        "(today's only answers speak of a notice); her page, as served, "
        "shows an answer, and the answer says nothing about a notice she "
        "never contested. This step cannot flip on #635's landing alone: "
        "the change that lands #635 must have it give one of the answers "
        "#635 defines for a contested handling"),
    "test_88_a_second_contest_is_filed_and_listed": (
        "4b.1", "appeal: the witness contests card B's handling through her "
        "receipt page; every seat the routing order names, and the "
        "dispatcher, acted on B before she did (2.3, 6), so nobody "
        "holds it (#651): the dispatcher's list shows it held by nobody; "
        "each of the four seats' own signed-in read lists it, held by "
        "nobody, and says that seat may neither answer it nor take it over "
        "(contested); her page, as served, shows her contest in the walk's "
        "copy of today's draft for a contest nobody holds, which names "
        "nobody, and no answer"),
    "test_89_the_holder_is_not_the_contested_seat_and_only_it_answers": (
        "4b", "appeal: each seat she contests answers B's contest and takes "
        "it over, while nobody holds it and again once it is held: each is "
        "refused as contested (403), and each reply is true of the state it "
        "leaves (the dispatcher's list) with her page byte for byte "
        "unchanged; the fifth seat, which has no act on B, reads that "
        "nobody holds it and that it may take it over, is refused an answer "
        "while it does not hold it, takes it over with its reason, and then "
        "every seat's own read names it as the holder and only it may "
        "answer; her page, as served, shows her contest held"),
    "test_89b_the_seat_that_holds_it_answers_and_her_page_shows_it": (
        "4b.2", "appeal: the seat that holds B's contest, one she does not "
        "contest, answers it through the console's answer route (200, in its "
        "own name); the dispatcher's list no longer holds it open; her page, "
        "as served to her receipt, shows that answer, in the walk's copies of "
        "today's drafts (whether that answer is true of a contested handling "
        "is #635's, step 4c)"),
    "test_90_the_apology_is_in_flight_when_its_expiry_passes": (
        "5.2a", "notice: the approver corrects D's approval, the dispatcher "
        "confesses with a 20 s expiry; the stand-in carrier holds the "
        "apology's text to her phone in flight until the expiry has passed, "
        "and at that moment the approver's read shows a row still in flight "
        "(queued or sending); "
        "the next beat ends the notice: expired"),
    "test_91_a_notice_expiring_during_dispatch_leaves_a_follow_up": (
        "5.2", "notice: before the mark, the desk's escalations read is "
        "alive and true: it lists the follow-ups the walk caused (the "
        "resident whose text the carrier refused, channel_failed, on the "
        "notice of 1.5); "
        "then: that expiry leaves the follow-up #483 names (reason "
        "dispatch_expired) on that read"),
    "test_93_a_burst_queues_a_report": (
        "0z.1", "step zero: a burst of web reports through POST /api/reports "
        "until the door answers queued, and that report waits in the queue "
        "(the walk's own read)"),
    "test_94_step_zero_the_queued_report_drains_under_the_app_login": (
        "0z", "step zero: her queued row waits in the queue with a web "
        "report's channel word (the walk's own read); the standing intake "
        "worker, a process the walk starts on the application's login, "
        "finishes it: her report lands exactly once and as hers (the walk's "
        "own count, and her contact on the landed report, the walk's own "
        "read: no reader the product serves names a member's contact); "
        "after one worker beat seals it, the approver's own ledger read "
        "holds one report.received on her card, as a member's, her contact "
        "withheld; the queue's row stays, marked drained, with her words and "
        "contact removed (only the channel word kept); nothing is "
        "dead-lettered. The operator's queue itself, under the "
        "application's login, is #464's (step 1.3)"),
    "test_95_the_floor_rows_come_from_their_program": (
        "F", "the sixteen acceptance floors' rows, printed by "
        "tools/acceptance_coverage.py (#461)"),
    "test_99_every_connection_the_product_opened_was_the_app_login": (
        "0 (end)", "who connects as what, to the end: every connection the "
        "product opened in the whole walk, the processes it started "
        "included (the second API process, the workers that die, the "
        "standing intake worker), answered as spine_app, no superuser, no row-security "
        "bypass, row security on, no campus visible unset; the walk's own "
        "connections are exactly those its one helper opened, every other "
        "is the product's whatever thread opened it; and the database's own "
        "count of logins equals the two lists exactly"),
}

#: The acts the walk does on card A before step 7, by the literal each seals
#: (1.1 her report; 1.4 assigned, acknowledged; 1.5 approved; 5.3 the
#: correction; 1.6 the notice ended, the work order closed, the fix
#: attested; 4 her contest): the export must hold every one.
WALKED_ON_A = ("report.received", "assign.assigned", "assign.acknowledged",
               "notice.approved", "correction.issued", "notice.resolved",
               "workorder.closed", "verification.confirmed", "appeal.opened")

#: The seats with an act on card B before the witness contests it (4b.1): the
#: on-call acknowledged its escalation page (6; the emergency page it
#: acknowledged in 2.4 is card C's), the approver confirmed its handoff (2.3) and was handed its work (6), the
#: dispatcher assigned and reassigned it, and the assignee was assigned it
#: (6). The routing order (`appeal._route`) names three seats on this
#: campus, all of them here (the on-call contact; the registry's campus-wide
#: on-call, the assignee; its campus-wide approver), and not the
#: dispatcher; so nobody holds her contest, and she contests all four.
B_SEATS = (case.DISPATCHER, case.ASSIGNEE, case.APPROVER, case.ONCALL)

#: The steps no break of the attack module turns red, with why: such a step
#: prints CANNOT FAIL, never WALKED. None today: every step has a break.
CANNOT_FAIL: dict = {}

#: The steps whose passing means the product refused what it must refuse.
REFUSALS = {"test_15_a_stranger_cannot_reach_her_report",
            "test_16_no_session_a_forged_session_and_another_campus_are_refused",
            "test_82_an_operator_act_sent_twice_is_applied_once"}

#: Where a person meets a screen. ("web", name, file, [routes it calls]):
#: a screen under web/src; ("page", name, route): a page the API serves
#: itself; ("none", act, route fragment, owner): an act no screen offers.
RECEIPT_PAGE = ("page", "her receipt page (served by the API)",
                "GET /r/{}")
CASE_ROOM = "web/src/console/CaseRoom.tsx"
DISPATCH = "web/src/console/Dispatch.tsx"
HOLDS = "web/src/console/Holds.tsx"
SCREENS = {
    "test_11_the_member_reports_an_access_problem_by_web": [
        ("web", "the report page", "web/src/ReportPage.tsx",
         ["POST /api/reports"]), RECEIPT_PAGE],
    "test_12_the_worker_understands_and_routes_and_her_page_names_who_has_it":
        [RECEIPT_PAGE],
    "test_13_the_approver_reads_the_draft_in_her_own_session": [
        ("web", "the case room", CASE_ROOM, ["GET /api/console/cards/{}/notices"])],
    "test_14_the_operator_reads_her_queue_in_her_own_session": [
        ("web", "the queue", "web/src/console/Storm.tsx",
         ["GET /api/console/queue"])],
    "test_15_a_stranger_cannot_reach_her_report": [RECEIPT_PAGE],
    "test_16_no_session_a_forged_session_and_another_campus_are_refused": [
        ("web", "the console sign-in", "web/src/console/ConsoleShell.tsx",
         ["POST /api/console/session/login"]),
        ("web", "the case room", CASE_ROOM, ["POST /api/console/notices/{}/approve"])],
    "test_17_the_dispatcher_assigns_and_the_assignee_acknowledges": [
        ("web", "the dispatch lane", DISPATCH,
         ["POST /api/console/cards/{}/assign",
          "POST /api/console/assignments/{}/acknowledge",
          "GET /api/console/dispatch"])],
    "test_18_the_approver_approves_and_each_fate_is_recorded": [
        ("web", "the case room", CASE_ROOM, ["POST /api/console/notices/{}/approve",
          "GET /api/console/cards/{}/notices"])],
    "test_19_a_correction_reaches_the_person_harmed": [
        ("web", "the ledger", "web/src/console/Ledger.tsx", ["GET /api/console/cards/{}/ledger"]),
        ("none", "a correction", "POST /api/console/cards/{}/corrections", "#638"),
        ("none", "a confession", "POST /api/console/cards/{}/confessions", "#638")],
    "test_20_the_work_is_closed_and_verified_and_the_card_resolves": [
        ("web", "the holds panel (ending the notice, answering a clock)",
         HOLDS, ["POST /api/console/notices/{}/resolve",
          "POST /api/console/stale/{}/resolve"]),
        ("none", "closing the work order", "POST /api/console/work-orders/{}/close", "#638"),
        ("none", "attesting the fix", "POST /api/console/cards/{}/attest-verification", "#638"),
        RECEIPT_PAGE],
    "test_21_danger_words_by_web_put_911_first_and_hold_the_card": [
        ("web", "the report page and its emergency guidance",
         "web/src/ReportPage.tsx", ["POST /api/reports",
          "POST /api/reports/{}/deflection-rendered"]),
        ("web", "the holds panel", HOLDS, ["GET /api/console/cards/{}/holds"]), RECEIPT_PAGE],
    "test_22_danger_words_by_text_put_911_first_and_hold_the_card": [
        ("web", "the holds panel", HOLDS, ["GET /api/console/cards/{}/holds"])],
    "test_23_the_emergency_page_reaches_the_on_call_person": [
        ("web", "the dispatch lane", DISPATCH,
         ["GET /api/console/dispatch",
          "POST /api/console/pages/{}/acknowledge"])],
    "test_24_a_named_human_confirms_each_handoff": [
        ("web", "the holds panel", HOLDS,
         ["POST /api/console/cards/{}/contact-attempted",
          "POST /api/console/cards/{}/handoff-confirmed",
          "GET /api/console/cards/{}/holds"])],
    "test_30_she_returns_on_another_client_in_a_second_api_process": [
        RECEIPT_PAGE],
    "test_40_she_contests_through_her_receipt_page": [
        RECEIPT_PAGE,
        ("none", "the list of open appeals", "GET /api/console/appeals", "#652")],
    "test_60_the_assignee_never_answers_and_the_work_is_handed_on": [
        ("web", "the dispatch lane", DISPATCH,
         ["POST /api/console/cards/{}/assign",
          "POST /api/console/assignments/{}/reassign",
          "POST /api/console/assignments/{}/acknowledge",
          "POST /api/console/pages/{}/acknowledge"])],
    "test_67_a_worker_killed_during_dispatch_sends_nothing_twice": [
        ("web", "the case room", CASE_ROOM, ["POST /api/console/notices/{}/approve",
          "GET /api/console/cards/{}/notices"])],
    "test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one": [
        ("web", "the ledger's export", "web/src/console/Ledger.tsx",
         ["GET /api/console/cards/{}/export"])],
    "test_80_the_probes_have_what_they_need": [
        ("web", "the report page", "web/src/ReportPage.tsx",
         ["POST /api/reports"]),
        ("web", "the case room", CASE_ROOM, ["GET /api/console/cards/{}/notices"])],
    "test_82_an_operator_act_sent_twice_is_applied_once": [
        ("web", "the holds panel", HOLDS, ["POST /api/console/stale/{}/resolve"])],
    "test_84_the_words_change_after_the_approver_reviewed_them": [
        ("web", "the case room", CASE_ROOM, ["GET /api/console/cards/{}/notices"]),
        ("none", "typing the instruction line", "POST /api/console/notices/{}/instruction", "#638")],
    "test_85_an_approval_made_stale_by_changed_words_is_refused": [
        ("web", "the case room", CASE_ROOM, ["POST /api/console/notices/{}/approve"])],
    "test_86_only_a_seat_with_the_approval_right_approves": [
        ("web", "the case room", CASE_ROOM, ["POST /api/console/notices/{}/approve"])],
    "test_87_the_answer_to_her_contest_is_true_of_what_she_contested": [
        ("none", "answering an appeal", "POST /api/console/appeals/{}/answer", "#652"), RECEIPT_PAGE],
    "test_88_a_second_contest_is_filed_and_listed": [
        RECEIPT_PAGE,
        ("none", "the list of open appeals", "GET /api/console/appeals", "#652")],
    "test_89_the_holder_is_not_the_contested_seat_and_only_it_answers": [
        ("none", "answering an appeal", "POST /api/console/appeals/{}/answer", "#652"),
        ("none", "taking an appeal over", "POST /api/console/appeals/{}/take-over", "#652"),
        ("none", "the list of open appeals", "GET /api/console/appeals", "#652"),
        RECEIPT_PAGE],
    "test_89b_the_seat_that_holds_it_answers_and_her_page_shows_it": [
        ("none", "answering an appeal", "POST /api/console/appeals/{}/answer", "#652"),
        RECEIPT_PAGE],
    "test_90_the_apology_is_in_flight_when_its_expiry_passes": [
        ("none", "a correction", "POST /api/console/cards/{}/corrections", "#638"),
        ("none", "a confession", "POST /api/console/cards/{}/confessions", "#638"),
        ("web", "the case room", CASE_ROOM, ["GET /api/console/cards/{}/notices"])],
    "test_91_a_notice_expiring_during_dispatch_leaves_a_follow_up": [
        ("web", "the escalations", "web/src/console/Escalations.tsx",
         ["GET /api/console/escalations"])],
    "test_93_a_burst_queues_a_report": [
        ("web", "the report page", "web/src/ReportPage.tsx",
         ["POST /api/reports"])],
}
KEYBOARD = "keyboard reach: NOT PROVED (#590; floor #454)"


class CompletionWalk(unittest.TestCase):
    #: (method, state, why) as each step ends; the report is rendered from it.
    outcomes: list = []
    #: The logins the database counted that no observed entry opened (step
    #: 0 (end)); None until that step reads the count.
    unseen = None

    # ── the fixture: the owner seeds, then leaves ─────────────────────────
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        # from the owner's seeding connection on, every connection is asked
        # who it is (the container's own start, db_util's, is not)
        cls.logins = case.Logins().install()
        cls.addClassCleanup(cls.logins.uninstall)
        cls.addClassCleanup(cls._undo_logins)
        env = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")}
        cls.addClassCleanup(cls._restore, env)
        cls.outcomes, cls.case, cls.drafts = [], {}, {}
        cls.tracebacks = {}
        cls.unseen = cls.uncounted = None
        with cls.own(db_util.DSN, "the owner's seeding connection",
                     autocommit=True) as owner:
            cls._seed(owner)
        cls.owner_closed = owner.closed
        # the database's own count of logins begins on that connection
        [cls.audit_since] = list(cls.logins.own)
        # From here on the owner's connection is gone; the product runs as
        # the application's own login.
        os.environ["SPINE_DATABASE_URL"] = APP_DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "walk-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app = app
        cls.TestClient = TestClient
        cls.member = TestClient(app)           # her browser: no cookie, ever
        cls.addClassCleanup(cls.member.close)
        cls.wire = TestClient(app)             # the carrier's inbound leg
        cls.addClassCleanup(cls.wire.close)
        cls.sessions = {}
        cls.machine = worker._connect(APP_DSN, T1)
        cls.addClassCleanup(cls._close_machine)
        cls.reader = cls.own(READ_DSN, "the walk's reader", autocommit=True)
        cls.addClassCleanup(cls.reader.close)
        cls.reader.execute("SELECT set_config('app.tenant_id',%s,false)",
                           (T1,))
        lists = tempfile.mkdtemp(prefix="libration-walk-wires-")
        cls.addClassCleanup(shutil.rmtree, lists, True)
        cls.carrier_list = os.path.join(lists, "carrier.jsonl")
        cls.mail_list = os.path.join(lists, "mail.jsonl")
        cls.carrier = case.Carrier(cls.carrier_list,
                                   refuse={case.PHONE[case.REFUSED]})
        cls.mail = case.Mail(cls.mail_list)
        window, why = assemble_window(cls.machine, tenant_id=T1)
        cls.window = staticmethod(window)   # a function, never a method
        if why is not None:
            raise AssertionError(f"the campus window is unconfigured: {why}")
        cls.release = cls.reader.execute(
            "SELECT release_id FROM graph.releases WHERE tenant_id = %s "
            "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
            (T1,)).fetchone()[0]
        sign, cls.ca, cls.ca_path, cls.tsa = cls.authority()
        cls.sign = staticmethod(sign)       # a function, never a method
        # Before the evening: the resident who texted STOP, by her own act,
        # through the stand-in carrier's inbound leg.
        stop = cls.carrier.text_in(cls.wire,
                                   from_number=case.PHONE[case.STOPPED],
                                   body="STOP")
        if stop.status_code != 200 or stop.json()["disposition"] != "consent":
            raise AssertionError(f"her STOP was not taken: {stop.text}")
        # …and the campus's on-call roster, set by the on-call herself, in
        # her own session: the pager is her phone.
        with TestClient(app) as oncall:
            r = oncall.post("/api/console/session/login", json={
                "handle": case.ONCALL, "password": case.PASSWORD})
            r = r.status_code == 200 and oncall.put(
                "/api/console/oncall/roster",
                json={"primary_ref": case.ONCALL,
                      "primary_endpoint": case.PAGER})
            if not r or r.status_code != 200:
                raise AssertionError(f"the roster was not set: {r and r.text}")

    @classmethod
    def _close_machine(cls):
        cls.machine.close()

    @classmethod
    def own(cls, dsn, why, **kwargs):
        """THE WALK'S ONE HELPER FOR ITS OWN CONNECTIONS: every connection
        the walk opens for itself (the owner's seeding, its reader, the
        cutter of step 8, the undoing after the last step) is opened here
        and recorded, by its server process, as the walk's own. Nothing
        else is."""
        return cls.logins.mine(psycopg.connect(dsn, **kwargs), why)

    @classmethod
    def _seed(cls, owner):
        """The owner's one connection: the two logins, the second campus
        and its seat, the on-call seat, the fifth seat, the people who use
        the opener."""
        owner.execute(f"ALTER ROLE {case.APP_ROLE} LOGIN PASSWORD "
                      f"'{case.APP_PASSWORD}'")
        owner.execute(f"CREATE ROLE {case.READ_ROLE} LOGIN PASSWORD "
                      f"'{case.READ_PASSWORD}' NOSUPERUSER NOBYPASSRLS "
                      "NOCREATEDB NOCREATEROLE NOREPLICATION")
        owner.execute(f"GRANT USAGE ON SCHEMA spine, graph TO {case.READ_ROLE}")
        owner.execute("GRANT SELECT ON ALL TABLES IN SCHEMA spine, graph TO "
                      f"{case.READ_ROLE}")
        # the database's own count of every login from here on
        case.count_logins(owner, case.READ_ROLE)
        story = NOW
        with owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (case.OTHER_TENANT,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'walk-elsewhere',"
                        " 'Another Campus (synthetic)', true)",
                        (case.OTHER_TENANT,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Elsewhere Desk', crypt(%s, gen_salt('bf')))",
                        (case.OTHER_TENANT, case.ELSEWHERE, case.PASSWORD))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Walk On-Call', crypt(%s, gen_salt('bf')))",
                        (T1, case.ONCALL, case.PASSWORD))
            # the fifth seat (#640, #651): active on the campus from the
            # start, no role, no on-call contact, and no act in the case
            # before card B's contest (`walk_case.UNINVOLVED`)
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Walk Second Look', crypt(%s, gen_salt('bf')))",
                        (T1, case.UNINVOLVED, case.PASSWORD))
            cur.execute("UPDATE spine.tenants SET timezone = %s WHERE "
                        "tenant_id = %s", (living.CAMPUS_TZ, T1))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, case.ONCALL))
            for ref, phone in case.PHONE.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',"
                    "%s,%s)", (T1, ref, case.OPENER,
                               story - timedelta(days=30),
                               story - timedelta(hours=1), story))
                for channel, endpoint in (("sms", phone),
                                          ("email", case.MAIL[ref])):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)", (T1, ref, channel, endpoint,
                                   story - timedelta(hours=1), story))

    @classmethod
    def _undo_logins(cls):
        """After the last step: the two logins the fixture made are undone,
        so the cluster is as the template left it (db_util's fingerprint)."""
        try:
            with cls.own(db_util.DSN, "the owner, undoing the two logins "
                         "after the last step", autocommit=True) as owner:
                owner.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename IN (%s, %s)",
                    (case.APP_ROLE, case.READ_ROLE))
                owner.execute(f"DROP OWNED BY {case.READ_ROLE}")
                owner.execute(f"DROP ROLE {case.READ_ROLE}")
                owner.execute(f"ALTER ROLE {case.APP_ROLE} NOLOGIN "
                              "PASSWORD NULL")
        except psycopg.Error as exc:
            print(f"completion walk: the logins were not undone ({exc!r}); "
                  "the next class rebuilds the container", file=sys.stderr)

    @staticmethod
    def _restore(env):
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def tearDownClass(cls):
        cls.logins.step = "after the walk"
        rows, screens, drafts, floor_state = [], [], [], "NOT RUN"
        for method, state, why in cls.outcomes:
            step, what = STEPS[method]
            logins = cls.logins.column(step)
            if step == "0":
                logins = (f"the fixture: {cls.logins.column('fixture')}; "
                          f"step 0: {logins}")
            rows.append((step, what, state, logins, why))
            for entry in SCREENS.get(method, []):
                if entry[0] == "none":
                    screens.append((step, f"{entry[1]}", "no screen offers "
                                    f"this act ({entry[3]})"))
                else:
                    screens.append((step, f"{entry[1]} ({entry[2]})",
                                    KEYBOARD))
            for said in cls.drafts.get(step, []):
                drafts.append((step, said))
            if method.startswith("test_95"):
                floor_state = state
        arrangement = (
            "the API, the worker and the standing intake worker connect as "
            "the application's own login (spine_app: no superuser, no "
            "row-security bypass, row security binding), asked of the "
            "database at every connect; until #482 lands they share that one "
            "login. The steps print in the order "
            "they ran; step 0z, the burst, runs last but two so its crowd of "
            "cards cannot touch the case, and the NOT BUILT probes run after "
            "the proof. A NOT BUILT step's mark owns only its promise: a "
            "precondition that fails inside one is reported FAILED. Each "
            "NOT BUILT step's whole traceback is in the run's log.")
        text, head = case.render(rows, screens, drafts, arrangement,
                                 cls.logins.wrong(), case.STAND_INS,
                                 floor_state, cls.unseen, cls.uncounted)
        cls.result_text = text
        case.write(text, head)

    # ── the report reads each step's own result ────────────────────────────
    def run(self, result=None):
        mine = self._testMethodName
        step = STEPS.get(mine, (mine,))[0]
        self.logins.step = step
        RUNNING["step"] = step
        self._promise_broken = None
        try:
            result = super().run(result)
        finally:
            RUNNING["step"] = None
        self.logins.step = "between steps"
        if result is None:
            return result
        mark = case.issue_of(getattr(type(self), mine).__doc__)
        state, tb = "WALKED", None
        expected = [e for e in result.expectedFailures if e[0] is self]
        if expected:
            tb = expected[0][1]
            if self._promise_broken == mark:
                state = f"NOT BUILT {mark}"
            else:
                # A MARK OWNS ONLY ITS PROMISE: anything else that failed
                # inside a marked step is a failure of the walk, said so.
                for e in expected:
                    result.expectedFailures.remove(e)
                tb = (f"inside the step marked {mark}, something other than "
                      "its promise failed; the mark does not own it:\n" + tb)
                result.failures.append((self, tb))
                state = f"FAILED (inside the mark of {mark}, not its promise)"
        elif any(t is self for t in result.unexpectedSuccesses):
            # never an instruction: the walk cannot know that the pass is
            # its issue's landing and not something else gone wrong
            state = (f"FAILED (marked {mark}; passed without its issue's "
                     "change: find out why)")
            tb = (f"the step marked {mark} passed: passed without its "
                  "issue's change: find out why")
        else:
            for t, err in result.failures + result.errors:
                if t is self:
                    tb = err
                    state = "FAILED (no owning issue)"
            if tb is None and mine in REFUSALS:
                state = "REFUSED AS EXPECTED"
            if tb is None and mine in CANNOT_FAIL:
                state = f"CANNOT FAIL: {CANNOT_FAIL[mine]}"
        why = ""
        if tb:
            # the whole traceback in the log, so a reader can see that a
            # NOT BUILT step fails for the reason its mark names
            print(f"\n--- {state}: {mine}\n{tb}", file=sys.stderr)
            lines = [ln.strip() for ln in tb.strip().splitlines()
                     if ln.strip()]
            why = lines[-1][:300] if lines else ""
        if mine in STEPS:
            type(self).outcomes.append((mine, state, why))
            type(self).tracebacks[mine] = tb or ""
        return result

    def approved_by(self, card, notice, seat, *, sealed=True):
        """Who the record says approved a notice is the seat whose session
        pressed: the notice's own approval in the approver's read of the
        card's notices, and (once a beat has sealed it, `sealed`) the
        sealed act in her ledger read, one notice.approved per notice,
        named by that seat."""
        [n] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual((n.get("approval") or {}).get("approver_ref"), seat,
                         f"the notice's approval names "
                         f"{(n.get('approval') or {}).get('approver_ref')}, "
                         f"not {seat}, whose session pressed")
        if sealed:
            ledger = self.seat(case.APPROVER).get(
                f"/api/console/cards/{card}/ledger")
            self.assertEqual(ledger.status_code, 200, ledger.text)
            named = [e["actor_ref"] for e in ledger.json()["entries"]
                     if e["literal"] == "notice.approved"]
            self.assertIn(seat, named, f"the sealed approvals on the card "
                          f"name {named}, not {seat}")

    def consistent(self, answered, state, act):
        """Outside every promise: an approval's answer is true of the state
        it leaves. A refusal (4xx) left the notice a draft; a success (2xx)
        moved it. An answer that contradicts its state fails loudly, as
        FAILED, whatever mark the step carries."""
        code = answered.status_code
        if 400 <= code < 500:
            self.assertEqual(state, ["draft"], f"{act} answered {code} (a "
                             f"refusal) and the notice is {state}: it was "
                             "written")
        elif 200 <= code < 300:
            self.assertNotEqual(state, ["draft"], f"{act} answered {code} "
                                "(a success) and the notice is still a "
                                "draft: nothing was written")
        else:
            self.fail(f"{act} answered {code}: {answered.text[:200]}")

    def promise(self, issue, held, words):
        """The unbuilt promise's own assertion: the one failure the mark of
        `issue` owns."""
        mark = case.issue_of(getattr(type(self), self._testMethodName).__doc__)
        if mark != issue:
            raise AssertionError(f"this step's mark names {mark}, not {issue}")
        if not held:
            self._promise_broken = issue
            raise Unbuilt(f"NOT BUILT {issue}: {words}")

    # ── seams ─────────────────────────────────────────────────────────────
    def mind(self):
        """The scripted model: every card is the opener's access problem."""
        release = self.release

        def call(step, prompt, on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            return {
                "u1": {**base, "campus_relevant": True,
                       "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": case.OPENER, "rank": 1,
                                       "score": 0.95}]},
                "u4": {**base, "urgency": "elevated",
                       "safety_adjacent": False, "person_implicating": False},
                "u6": {**base},
                "u7": {**base, "issue_description": "a door opener that "
                                                    "does not open"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call,
            prompts_for=lambda conn, card_id, step, so_far, **_kw:
                f"prompt for {step}",
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=self.window,
            health=DbProviderHealth(
                lambda: psycopg.connect(APP_DSN, autocommit=True)))

    def beat(self, *, errors_ok=False, send_clock=None):
        """ONE beat of the real worker, on the application's login: the
        scripted model, both stand-in wires, the local authority (signing,
        and pinned for the terminal), the campus's real window, the fixed
        clock. The send clock is the wall clock unless a step names one
        (step 8b, a stand-in that says so)."""
        out = worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                          email_adapter=self.mail, understanding=self.mind(),
                          sign=self.sign, trusted_ca_pem=self.ca,
                          window_at=self.window, now=NOW,
                          send_clock=send_clock)
        if not errors_ok:
            self.assertEqual(out["errors"], {}, out)
        return out

    def seat(self, handle, tenant=T1, raising=True):
        """Her own client, signed in with her own seat on her own campus."""
        key = (handle, tenant, raising)
        if key not in self.sessions:
            client = self.TestClient(self.app,
                                     raise_server_exceptions=raising)
            self.addClassCleanup(client.close)
            before = os.environ["SPINE_TENANT_ID"]
            os.environ["SPINE_TENANT_ID"] = tenant
            try:
                r = client.post("/api/console/session/login",
                                json={"handle": handle,
                                      "password": case.PASSWORD})
                self.assertEqual(r.status_code, 200, r.text)
                who = client.get("/api/console/session/whoami")
                self.assertEqual(who.status_code, 200, who.text)
                self.assertEqual((who.json()["handle"],
                                  who.json()["tenant_id"]), (handle, tenant))
            finally:
                os.environ["SPINE_TENANT_ID"] = before
            type(self).sessions[key] = client
        return self.sessions[key]

    def page(self, receipt, client=None):
        """Her page, as served to her receipt."""
        r = (client or self.member).get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn(receipt, r.text, "her page carries her receipt")
        self.drafted(r.text)
        return page_words(r.text)

    def drafted(self, html):
        """Note the sentences a served page shows under the DRAFT mark, for
        this step's line in the result."""
        step = STEPS[self._testMethodName][0]
        said = self.drafts.setdefault(step, [])
        for text in page_words(html):
            if text.endswith(case.DRAFT_MARK):
                line = f'"{text[:-len(case.DRAFT_MARK)].strip()}" ' \
                       f"({case.DRAFT_MARK})"
                if line not in said:
                    said.append(line)
        if case.DRAFT_MARK in html.split("<form", 1)[-1] and "<form" in html:
            line = f'the contest form\'s label ({case.DRAFT_MARK})'
            if line not in said:
                said.append(line)
        if case.RIDE_BACK_MARK in html:
            line = f'the whole page ("{case.RIDE_BACK_MARK}")'
            if line not in said:
                said.append(line)

    def read(self, sql, *params):
        """The walk's own read, on the read-only login."""
        return self.reader.execute(sql, params).fetchall()

    def notices(self, card, seat=case.APPROVER):
        """A card's notices as an operator's own session reads them (the
        case room's read)."""
        r = self.seat(seat).get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["notices"]

    @staticmethod
    def ladder(notice, channel="sms"):
        return {d["state"]: d["count"] for d in notice["deliveries"]
                if d["channel"] == channel}

    def holds(self, card):
        r = self.seat(case.APPROVER).get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def base_of(self, card):
        """A card's base (the walk's own read: the queue that would show it
        is step 1.3's, #464)."""
        return self.read("SELECT base, resolve, protect FROM spine.cards "
                         "WHERE tenant_id = %s AND card_id = %s",
                         T1, card)[0]

    def lane(self, seat=case.ONCALL):
        r = self.seat(seat).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    @classmethod
    def authority(cls):
        """The local timestamp authority (openssl): its signer, its CA as
        bytes and as the file the stranger is handed, its folder."""
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-walk-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")
        with open(ca_path, "rb") as f:
            return sign, f.read(), ca_path, tsa

    def need(self, *keys):
        missing = [k for k in keys if k not in self.case]
        if missing:
            self.fail(f"an earlier step did not leave {missing}: this step "
                      "cannot run")
        return [self.case[k] for k in keys]

    #: The published verifier the stranger runs (only the attack module
    #: swaps it, for one that always says GREEN).
    verifier = VERIFIER
    #: How step 8c takes the database down: a clean restart of the walk's
    #: own container ("restart"); only the attack module asks for a crash.
    restart = "restart"

    #: Extra environment for the processes the walk starts: empty in the
    #: walk; only the attack module sets it (`walk_case.child_break`).
    child_env: dict = {}

    def child_environment(self):
        return {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1",
                "SPINE_DATABASE_URL": APP_DSN, "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": os.environ["SPINE_SESSION_SECRET"],
                **self.child_env}

    def start(self, script, *argv, label):
        """A standing process the walk starts on the application's login,
        left running until `stop`."""
        return subprocess.Popen(
            [sys.executable, "-c", script, *argv], cwd=case.REPO,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env=self.child_environment())

    def stop(self, proc, *, label):
        """Stop a standing process the walk started (SIGTERM); what it
        printed of its connections is kept for this step."""
        if proc.poll() is None:
            proc.terminate()
        out, err = proc.communicate(timeout=60)
        self.logins.take(STEPS[self._testMethodName][0], label, out)
        return out + err

    def process(self, script, *argv, label):
        """A process the walk starts on the application's login; what it
        printed of its connections is kept for this step."""
        done = subprocess.run(
            [sys.executable, "-c", script, *argv], cwd=case.REPO,
            capture_output=True, text=True, timeout=300,
            env=self.child_environment())
        self.logins.take(STEPS[self._testMethodName][0], label, done.stdout)
        return done

    # ── 0 · WHO CONNECTS AS WHAT ──────────────────────────────────────────
    def test_00_who_connects_as_what(self):
        self.assertTrue(self.owner_closed,
                        "the owner's seeding connection is still open")
        # each seat signs in on her own campus (opens the API's connections)
        for handle in (case.APPROVER, case.DISPATCHER, case.ASSIGNEE,
                       case.ONCALL):
            self.seat(handle)
        seen = [(o, w, k) for s, o, w, k in self.logins.seen
                if s in ("fixture", "0")]
        own = [(o, w) for o, w, k in seen if self.logins.is_own(k)]
        product = [(o, w) for o, w, k in seen if not self.logins.is_own(k)]
        owners = [w for o, w, k in seen if w[0] == OWNER]
        self.assertEqual(len(owners), 1, "the owner connected more than once "
                                         f"before step 1: {owners}")
        self.assertEqual([w[0] for _o, w in own], [OWNER, case.READ_ROLE],
                         "the walk's own connections before step 1 are not "
                         "the owner's seeding and its reader")
        kinds = {case.kind_of(o) for o, _w in product}
        self.assertTrue({"API", "worker"} <= kinds,
                        f"the API and the worker were not both seen: {kinds}")
        for opener, who in product:
            self.assertEqual(who, case.APP_IDENTITY, opener)
        readers = [w for o, w in own if w[0] == case.READ_ROLE]
        self.assertEqual(readers, [[case.READ_ROLE, case.READ_ROLE, False,
                                    False, "on", 0]])
        # what the application's login can BECOME, read on the walk's
        # reader from the catalogs, against exactly what 0116 gives it
        [can] = self.read(case.BECOME, case.APP_ROLE)
        print(f"\n--- step 0: what {case.APP_ROLE} can become: "
              f"{dict(zip(case.BECOME_NAMES, can))}", file=sys.stderr)
        more = {name: got for name, got, want in zip(
            case.BECOME_NAMES, can, case.BECOME_EXPECTED) if got != want}
        self.assertFalse(more, "the application's login holds or can "
                         f"become more than 0116 gives it: {more}")
        self.assertEqual(self.machine.execute(
            "SELECT array_agg(tenant_id::text) FROM spine.tenants"
        ).fetchone()[0], [T1], "the worker sees another campus")
        # the walk's reader writes nothing
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.reader.execute("DELETE FROM spine.cards WHERE false")
        # the member holds no session
        self.assertEqual(dict(self.member.cookies), {})

    def test_01_the_screens_the_result_names_are_the_ones_on_main(self):
        """What each screen CALLS, parsed from its TypeScript/TSX AST via
        `_screen_calls_files` (`web/node_modules/typescript`), never a
        substring of its text; every call put to the running app's own route
        matching."""
        src = case.REPO / "web" / "src"
        self.assertTrue(src.is_dir(), f"{src} is not in this tree")
        texts = {
            str(path.relative_to(case.REPO)): path.read_text(encoding="utf-8")
            for path in sorted(src.rglob("*.ts*"))
            if ".test." not in path.name and ".fixture." not in path.name
        }
        calls = {
            rel: {f"{m} {t}" for m, t in found}
            for rel, found in _screen_calls_files(texts).items()
        }
        named = {e[2] for entries in SCREENS.values() for e in entries
                 if e[0] == "web"}
        # a screen the walk names calls no route the app does not have
        lost = sorted(f"{p}: {c}" for p in named for c in calls.get(p, ())
                      if case.route_of(*c.split(" ", 1), self.app)
                      != "routed")
        self.assertEqual(lost, [], "a screen calls a route the app does not "
                         "take")
        for method, entries in SCREENS.items():
            self.assertIn(method, STEPS)
            for entry in entries:
                if entry[0] == "web":
                    _k, name, path, wanted = entry
                    self.assertIn(path, calls, f"{name}: {path} is gone")
                    for call in wanted:
                        self.assertEqual(case.route_of(
                            *call.split(" ", 1), self.app), "routed",
                            f"the app does not take {call}")
                        self.assertIn(call, calls[path], f"{name} ({path}) "
                                      f"no longer calls {call}")
                elif entry[0] == "page":
                    self.assertEqual(case.route_of(
                        *entry[2].split(" ", 1), self.app), "routed",
                        entry[1])
                else:
                    _k, act, call, owner = entry
                    callers = sorted(p for p, got in calls.items()
                                     if call in got)
                    self.assertEqual(callers, [], f"a screen now offers "
                                     f"{act} ({owner}): give its step a "
                                     "keyboard row")

    # ── 1 · REPORT TO PROOF ───────────────────────────────────────────────
    def test_11_the_member_reports_an_access_problem_by_web(self):
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.MEMBER, "content_text": OPENER_TEXT})
        self.assertEqual(r.status_code, 200, r.text)
        got = r.json()
        self.assertEqual(got["disposition"], "admitted", r.text)
        self.assertFalse(got["emergency_redirect"])
        self.assertTrue(got["receipt"], "her receipt carries no key")
        self.case.update(a_card=got["card_id"], a_report=got["report_id"],
                         a_receipt=got["receipt"],
                         a_flag=got["emergency_redirect"])
        said = self.page(got["receipt"])
        # the walk's own copy of today's draft, never the product's constant
        self.assertIn(f"{case.DRAFT_RECEIVED} {case.DRAFT_MARK}", said,
                      "her page does not say her report was received")

    def test_12_the_worker_understands_and_routes_and_her_page_names_who_has_it(
            self):
        card, receipt = self.need("a_card", "a_receipt")
        out = self.beat()
        self.assertGreaterEqual(out["understanding"]["understood"], 1, out)
        # the register's words (walk_case.SEATED_ROUTED), never the product's
        pattern = re.escape(case.SEATED_ROUTED).replace(
            re.escape("{place}"), re.escape(case.PLACE)).replace(
            re.escape("{owner role}"), "(.+)")
        said = [m.group(1) for m in map(re.compile(pattern).fullmatch,
                                       self.page(receipt)) if m]
        self.assertEqual(said, [case.AFTER_HOURS_ROLE],
                         "her page does not say who has her report")

    def test_13_the_approver_reads_the_draft_in_her_own_session(self):
        card, = self.need("a_card")
        [notice] = self.notices(card)
        self.case["a_notice"] = notice["notice_id"]
        self.assertEqual(notice["state"], "draft")
        # what she would approve: words that name the place, addressed to
        # the people who use the opener (the case's four, seeded on it)
        self.assertIn(case.PLACE, (notice.get("words") or {}).get("body")
                      or "", f"the draft she reads does not name the place: "
                      f"{notice.get('words')}")
        self.assertEqual(notice["recipient_count"], len(case.PHONE),
                         "the draft is not addressed to the people who use "
                         "the opener")

    @unittest.expectedFailure
    def test_14_the_operator_reads_her_queue_in_her_own_session(self):
        """EXPECTED_FAILURE: #464 the console's queue answers under the app login.
        (#464: the app login is made the reduced reader's grantee, by a grant
        in a new migration and the harness's login; the queue assumes that
        reader at console/queue.py _assume_reader.)
        EXPECTED_FAILURE_PATH: db/apply_harness.py
        EXPECTED_FAILURE_PATH: packages/spine/console/queue.py
        """
        card, = self.need("a_card")
        refused = None
        with RolesSeen(case.QUEUE_VIEW) as seen:
            try:
                queue = self.seat(case.APPROVER).get("/api/console/queue")
            except Exception as exc:  # noqa: BLE001 — only #464's is kept
                # #464's gap is ONLY the database's refusal of the product's
                # own statement `SET LOCAL ROLE spine_console_reader`, the
                # reduced reader named by the walk from 0015 (never the
                # product's constant); any other error is not the mark's
                ran = [(q, e) for q, e in statements_refused(exc)]
                owned = f"SET LOCAL ROLE {case.READER_ROLE}"
                if not ran or any(
                        not isinstance(e, psycopg.errors.InsufficientPrivilege)
                        or " ".join(q.split()) != owned for q, e in ran):
                    raise AssertionError(
                        "the queue's read failed, and not on the database's "
                        f"refusal of {owned!r}: " + "; ".join(
                            f"{q!r}: {type(e).__name__}: {e}"
                            for q, e in ran) or repr(exc)) from exc
                refused = "; ".join(f"{q!r}: {type(e).__name__}: "
                                    f"{str(e).strip()}" for q, e in ran)
        self.promise("#464", refused is None,
                     f"her queue was refused by the server: {refused}")
        self.assertEqual(queue.status_code, 200, queue.text)
        # the queue's read was made AS the reduced reader: the role each
        # statement on the queue's view ran as, asked of the database in
        # that same session
        self.assertTrue(seen.roles, "no statement read the queue's view")
        self.assertEqual(set(seen.roles), {case.READER_ROLE},
                         "the queue's view was read as another role")
        self.assertIn(card, [row["card_id"] for row in queue.json()["rows"]],
                      "her queue does not list card A")

    def test_15_a_stranger_cannot_reach_her_report(self):
        report, receipt = self.need("a_report", "a_receipt")
        stranger = self.TestClient(self.app)
        self.addCleanup(stranger.close)
        nowhere = stranger.get("/r/" + "A" * 43)
        self.assertEqual(nowhere.status_code, 404)
        # the walk holds in its own words what a refused page may show (#812),
        # never comparing only against the product's own refused page
        self.assertEqual(
            page_words(nowhere.text), REFUSED_PAGE_WORDS,
            "the refused page shows words outside the walk's refusal")
        surface, extras = refused_surface(nowhere.text)
        self.assertEqual(
            surface, " ".join([REFUSED_TITLE, *REFUSED_PAGE_WORDS]),
            "the refused page carries text outside the walk's refusal")
        self.assertEqual(
            extras, [],
            "the refused page carries unexpected tags, comments, or attributes")
        self.drafted(nowhere.text)
        for guess in (report, door.token(case.OTHER_TENANT, report)):
            r = stranger.get(f"/r/{guess}")
            self.assertEqual((r.status_code, r.text),
                             (404, nowhere.text),
                             "a stranger opened her page")
            contest = stranger.post("/api/reports", json={
                "content_text": "this was handled wrongly",
                "appeal": {"receipt": guess}})
            self.assertEqual((contest.status_code, contest.text),
                             (404, nowhere.text),
                             "a stranger contested her report")
        self.assertEqual(self.read(
            "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s",
            T1)[0][0], 0, "a refused contest was written")
        # another report's receipt opens that report, never hers
        other = stranger.post("/api/reports", json={
            "reporter_ref": "walk-passerby@example.edu",
            "content_text": "Is the Aspen west entrance open today?"})
        self.assertEqual(other.status_code, 200, other.text)
        theirs = stranger.get(f"/r/{other.json()['receipt']}")
        self.assertEqual(theirs.status_code, 200)
        routed = case.SEATED_ROUTED.replace("{place}", case.PLACE)
        self.assertNotIn(routed.split(" has been")[0], theirs.text,
                         "another report's receipt opened her report")

    def test_16_no_session_a_forged_session_and_another_campus_are_refused(
            self):
        card, notice = self.need("a_card", "a_notice")
        act = f"/api/console/notices/{notice}/approve"
        body = {"reason": "the people who use this entrance must be told"}
        nobody = self.TestClient(self.app)
        self.addCleanup(nobody.close)
        self.assertEqual(nobody.post(act, json=body).status_code, 401)
        forged = self.TestClient(self.app)
        self.addCleanup(forged.close)
        real = self.seat(case.APPROVER).cookies
        for name, value in real.items():
            forged.cookies.set(name, value[:-4] + (
                "AAAA" if not value.endswith("AAAA") else "BBBB"))
        self.assertEqual(forged.post(act, json=body).status_code, 401)
        # a forged session whose PAYLOAD is rewritten: the dispatcher's
        # signed payload carrying the approver's signature
        rewritten = self.TestClient(self.app)
        self.addCleanup(rewritten.close)
        theirs = dict(self.seat(case.DISPATCHER).cookies.items())
        for name, value in real.items():
            self.assertIn(".", value, "the session is not payload.signature")
            self.assertNotEqual(theirs[name].split(".")[0],
                                value.split(".")[0])
            rewritten.cookies.set(name, theirs[name].split(".")[0] + "."
                                  + value.split(".")[1])
        self.assertEqual(rewritten.post(act, json=body).status_code, 401,
                         "a session with a rewritten payload acted")
        elsewhere = self.seat(case.ELSEWHERE, case.OTHER_TENANT)
        self.assertEqual(elsewhere.post(act, json=body).status_code, 401)
        self.assertEqual([n["state"] for n in self.notices(card)], ["draft"],
                         "a refused approval moved the notice")

    def test_17_the_dispatcher_assigns_and_the_assignee_acknowledges(self):
        card, = self.need("a_card")
        assigned = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": case.ASSIGNEE, "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        self.assertEqual(assigned.json().get("assigned_by"), case.DISPATCHER,
                         assigned.text)
        mine = assigned.json()["assignment_id"]
        waiting = {a["assignment_id"]: a["assignee_ref"] for a in
                   self.lane(case.DISPATCHER)["assignments"]}
        self.assertEqual(waiting.get(mine), case.ASSIGNEE, waiting)
        acked = self.seat(case.ASSIGNEE).post(
            f"/api/console/assignments/{mine}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertNotIn(mine, [a["assignment_id"] for a in
                                self.lane(case.DISPATCHER)["assignments"]],
                         "the lane still waits on an acknowledged assignment")

    def test_18_the_approver_approves_and_each_fate_is_recorded(self):
        card, notice = self.need("a_card", "a_notice")
        phones = {ref: len(self.carrier.phone(p))
                  for ref, p in case.PHONE.items()}
        r = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the people who use this entrance must be told"})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat()
        # each phone, at the stand-in carrier: what arrived with this send
        # (the STOP resident's phone already holds the campus's reply to
        # her STOP)
        new = {ref: self.carrier.phone(p)[phones[ref]:]
               for ref, p in case.PHONE.items()}
        self.case["a_text"] = (new[case.HARMED] or [None])[0]
        self.assertEqual(len(new[case.HARMED]), 1,
                         "the person in harm's way was not reached once")
        self.assertEqual(len(new[case.LOST]), 1,
                         f"{case.LOST} was not reached once")
        self.assertEqual(new[case.REFUSED], [])
        self.assertEqual(new[case.STOPPED], [],
                         "the resident who said STOP was texted")
        # each address, at the stand-in mail wire: the fallback waits the
        # cascade window behind the text the beat tried, except for the
        # resident whose text she stopped. That leg is never sent, so her
        # email is her first channel and goes now (#905: the first channel
        # she has fires at the plan's base moment)
        mail = {ref: len(self.mail.inbox(case.MAIL[ref])) for ref in
                case.PHONE}
        self.assertEqual(mail, {**dict.fromkeys(case.PHONE, 0),
                                case.STOPPED: 1}, mail)
        # each fate, as the approver's own session reads the notice
        [read] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual(self.ladder(read), {"dispatched": 2,
                                             "failed": 1,
                                             "endpoint_suppressed": 1}, read)
        self.assertEqual(self.ladder(read, "email"),
                         {"queued": 3, "dispatched": 1}, read)
        # and per recipient (the walk's own read: no operator read names a
        # recipient, by design)
        fates = {m: (s, d) for m, s, d in self.read(
            "SELECT recipient_ref, state, detail FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'", T1, notice)}
        self.assertEqual(fates.get(case.HARMED), ("dispatched", None),
                         fates)
        self.assertEqual(fates.get(case.LOST), ("dispatched", None),
                         fates)
        self.assertEqual(fates.get(case.REFUSED),
                         ("failed", "the carrier refused this number"), fates)
        self.assertEqual(fates.get(case.STOPPED),
                         ("endpoint_suppressed", "opted_out"), fates)
        # and the record names the approver whose session pressed
        self.approved_by(card, notice, case.APPROVER)

    def test_19_a_correction_reaches_the_person_harmed(self):
        card, notice = self.need("a_card", "a_notice")
        desk = self.seat(case.APPROVER)
        ledger = desk.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        approved = [e["event_id"] for e in ledger.json()["entries"]
                    if e["literal"] == "notice.approved"][0]
        corrected = desk.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the notice sent people to the west door while its "
                      "opener was still dead",
            "corrects_event_id": approved, "corrects_notice_id": notice,
            "harmed_recipients": [case.HARMED]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        self.beat()
        sealed = [e["event_id"] for e in desk.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == "correction.issued"]
        self.assertEqual(len(sealed), 1)
        confessed = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/confessions", json={
                "correction_event_id": sealed[0],
                "expiry": (datetime.now(timezone.utc)
                           + timedelta(days=2)).isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)
        phones = {ref: len(self.carrier.phone(p))
                  for ref, p in case.PHONE.items()}
        inboxes = {ref: len(self.mail.inbox(a)) for ref, a in case.MAIL.items()}
        self.beat()
        held = self.carrier.phone(case.PHONE[case.HARMED])
        self.assertEqual(len(held), phones[case.HARMED] + 1,
                         "the apology did not reach the person harmed")
        self.assertNotEqual(held[-1], self.case["a_text"])
        self.assertEqual(len(self.mail.inbox(case.MAIL[case.HARMED])),
                         inboxes[case.HARMED] + 1,
                         "the apology did not reach her address")
        # and only her: the correction names one person harmed, and no one
        # else the notice reached is told of a harm that was not theirs
        others = {ref: (len(self.carrier.phone(case.PHONE[ref]))
                        - phones[ref],
                        len(self.mail.inbox(case.MAIL[ref])) - inboxes[ref])
                  for ref in case.PHONE if ref != case.HARMED}
        self.assertEqual(others, dict.fromkeys(others, (0, 0)),
                         "the apology reached someone the correction did not "
                         "name as harmed")

    def test_20_the_work_is_closed_and_verified_and_the_card_resolves(self):
        card, receipt = self.need("a_card", "a_receipt")
        # the register's words (walk_case.SEATED_CLOSED_VERIFIED), for her
        # page here and in step 3
        closed_words = case.SEATED_CLOSED_VERIFIED.replace(
            "{place}", case.PLACE)
        self.case["a_closed_words"] = closed_words
        desk = self.seat(case.APPROVER)
        for live in self.notices(card):
            if live["state"] in ("notice_active", "dispatching"):
                ended = desk.post(
                    f"/api/console/notices/{live['notice_id']}/resolve",
                    json={"reason": "the opener works again; the notice is "
                                    "over"})
                self.assertEqual(ended.status_code, 200, ended.text)
        # the work order's id (the walk's own read: no screen shows it)
        [(wo,)] = self.read("SELECT wo_id::text FROM spine.work_orders WHERE "
                            "tenant_id = %s AND card_id = %s", T1, card)
        closed = self.seat(case.ASSIGNEE).post(
            f"/api/console/work-orders/{wo}/close", json={"cause": "done"})
        self.assertEqual(closed.status_code, 200, closed.text)
        stale = desk.get("/api/console/stale")
        self.assertEqual(stale.status_code, 200, stale.text)
        for task in stale.json()["tasks"]:
            if task["card_id"] == card:
                r = desk.post(f"/api/console/stale/{task['task_id']}/resolve",
                              json={"reason": "assigned and acknowledged"})
                self.assertEqual(r.status_code, 200, r.text)
        attested = self.seat(case.ASSIGNEE).post(
            f"/api/console/cards/{card}/attest-verification", json={
                "reason_code": "affected_people_unreachable",
                "evidence": "the opener opened the Aspen west door five "
                            "times in a row",
                "override_reason": "a web reporter cannot be asked whether "
                                   "the fix held"})
        self.assertEqual(attested.status_code, 200, attested.text)
        out = self.beat()
        self.assertEqual(self.base_of(card),
                         ("resolved", "verified_resolved", "protect_complete"),
                         out)
        self.assertIn(closed_words, self.page(receipt),
                      "her page does not say, in the register's words, that "
                      "the fix held")

    # ── 2 · EMERGENCY ─────────────────────────────────────────────────────
    def test_21_danger_words_by_web_put_911_first_and_hold_the_card(self):
        calm, = self.need("a_flag")
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.WITNESS, "content_text": WEB_DANGER})
        self.assertEqual(r.status_code, 200, r.text)
        got = r.json()
        self.assertEqual(got["disposition"], "admitted", r.text)
        self.case.update(b_card=got["card_id"], b_report=got["report_id"],
                         b_receipt=got["receipt"])
        # the flag the report screen renders its 911 guidance from (the web
        # door reads it from the card's own hold): set for the danger words,
        # and not for card A's words (step 1.1)
        self.assertEqual((got["emergency_redirect"], calm), (True, False),
                         "the door does not tell danger words from others")
        self.page(got["receipt"])
        # the screen showed her the 911 guidance: its own seal, once
        sealed = self.member.post(
            f"/api/reports/{got['report_id']}/deflection-rendered",
            json={"render_token": got["render_token"]})
        self.assertEqual(sealed.json(), {"sealed": True,
                                         "already_sealed": False})
        self.assertEqual(self.holds(got["card_id"])["overlay"],
                         "contact_attempted", "the card is not held")

    def test_22_danger_words_by_text_put_911_first_and_hold_the_card(self):
        r = self.carrier.text_in(self.wire, from_number=case.TEXTER,
                                 body=TEXT_DANGER)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["emergency_redirect"], r.text)
        # the card her text opened (the walk's own read: shown on the holds
        # screen, which the walk does not drive)
        [(card,)] = self.read(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND reporter_ref = %s AND source_channel = 'member_sms'",
            T1, case.TEXTER)
        self.case["c_card"] = card
        held = self.carrier.phone(case.TEXTER)
        # what a person needs, in words the walk holds (the register's
        # safety line, walk_case.SAFETY_LINE), never the product's constant:
        # the reply at her phone names 911 and LEADS with the emergency
        # line, before anything about her report
        self.assertTrue(held, "her phone holds no reply")
        first = held[-1].split(". ")[0]
        self.assertIn("911", first, f"the reply's first sentence does not "
                      f"name 911: {held[-1]!r}")
        self.assertTrue(held[-1].startswith(case.SAFETY_LINE[:-1]),
                        f"the reply does not lead with the emergency line: "
                        f"{held[-1]!r}")
        holds = self.holds(card)
        self.assertEqual((holds["overlay"], holds["sms_only"]),
                         ("engaged", True), holds)

    def test_23_the_emergency_page_reaches_the_on_call_person(self):
        b, c = self.need("b_card", "c_card")
        before = len(self.carrier.phone(case.PAGER))
        reached = []
        for _ in range(3):
            self.beat()
            held = self.carrier.phone(case.PAGER)[before:]
            pages = [p for p in self.lane()["pages"]
                     if p["subject_kind"] == "emergency_handoff"
                     and p["card_id"] in (b, c)]
            reached = [p for p in pages
                       if any(p["page_id"] in body for body in held)]
            if reached:
                break
        print(f"\n--- step 2.4: emergency pages at the pager: "
              f"{[(p['card_id'] == b and 'B' or 'C') for p in reached]}; "
              f"listed: {[(p['card_id'] == b and 'B' or 'C') for p in pages]}",
              file=sys.stderr)
        self.assertTrue(reached, "no emergency_handoff page on card B or C "
                                 "reached the on-call person's pager")
        self.assertEqual(sorted(p["page_id"] for p in reached),
                         sorted(p["page_id"] for p in pages),
                         "an emergency page the on-call's lane lists never "
                         "reached her pager")
        for p in reached:
            self.assertEqual(p["contact_ref"], case.ONCALL, p)
            self.acknowledged(p["page_id"])

    def acknowledged(self, page):
        """The on-call acknowledges a page in her own session; her lane no
        longer waits on it, and the page's record names HER (the walk's own
        read: no operator read shows who answered a page)."""
        acked = self.seat(case.ONCALL).post(
            f"/api/console/pages/{page}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(acked.json()["acknowledged_by"], case.ONCALL)
        self.assertNotIn(page, [p["page_id"] for p in self.lane()["pages"]],
                         "the lane still waits on an answered page")
        [(by,)] = self.read("SELECT acked_by FROM spine.pages WHERE "
                            "tenant_id = %s AND page_id = %s", T1, page)
        self.assertEqual(by, case.ONCALL, "the page's record names someone "
                         "other than the on-call who answered it")

    def test_24_a_named_human_confirms_each_handoff(self):
        b, c = self.need("b_card", "c_card")
        desk = self.seat(case.APPROVER)
        why = {"reason": "called back; she is on the line with 911"}
        confirmed = desk.post(f"/api/console/cards/{b}/handoff-confirmed",
                              json=why)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(confirmed.json()["by"], case.APPROVER)
        early = desk.post(f"/api/console/cards/{c}/handoff-confirmed",
                          json=why)
        self.assertEqual(early.status_code, 409,
                         "a texted card's handoff was confirmed before any "
                         "human attempted contact")
        tried = desk.post(f"/api/console/cards/{c}/contact-attempted",
                          json={"reason": "called the number that texted"})
        self.assertEqual(tried.status_code, 200, tried.text)
        confirmed = desk.post(f"/api/console/cards/{c}/handoff-confirmed",
                              json=why)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        for card in (b, c):
            self.assertEqual(self.holds(card)["overlay"], "handoff_confirmed")
        self.beat()
        for card in (b, c):
            self.assertEqual(self.base_of(card)[0], "active",
                             "a handed-off card was not carried on")

    # ── 3 · RETURN ────────────────────────────────────────────────────────
    def test_30_she_returns_on_another_client_in_a_second_api_process(self):
        receipt, words = self.need("a_receipt", "a_closed_words")
        here = self.member.get(f"/r/{receipt}")
        done = self.process(_ANOTHER_PROCESS, receipt,
                            label="second API process")
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        [line] = [ln for ln in done.stdout.splitlines()
                  if ln.startswith("WALK-PAGE ")]
        there = json.loads(line[len("WALK-PAGE "):])
        self.assertEqual((there["status"], there["text"]),
                         (200, here.text),
                         "her page in a second process is not the page the "
                         "first serves")
        self.drafted(there["text"])
        self.assertIn(words, page_words(there["text"]),
                      "her page does not say the fix held")

    # ── 4 · APPEAL ────────────────────────────────────────────────────────
    def test_40_she_contests_through_her_receipt_page(self):
        card, receipt = self.need("a_card", "a_receipt")
        filed = self.member.post(
            f"/r/{receipt}", content="why=The+opener+failed+again+the+"
            "next+morning%3B+this+was+closed+too+soon.",
            headers={"content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(filed.status_code, 200, filed.text)
        listed = self.seat(case.DISPATCHER).get("/api/console/appeals")
        self.assertEqual(listed.status_code, 200, listed.text)
        mine = [a for a in listed.json()["appeals"]
                if a.get("card_id") == card]
        self.assertEqual(len(mine), 1, listed.json())
        self.case["a_appeal"] = mine[0]["appeal_id"]
        if mine[0].get("held_by"):
            self.case["a_holder"] = mine[0]["held_by"]
        self.assertTrue(mine[0].get("held_by"), "no seat holds it")
        print(f"\n--- step 4: her contest is routed to {mine[0]['held_by']}",
              file=sys.stderr)
        said = self.page(receipt)
        # the walk's copy of today's draft (walk_case.DRAFT_HELD)
        self.assertEqual(said[2], f"{case.DRAFT_HELD} {case.DRAFT_MARK}",
                         "her page does not lead with her contest held by a "
                         "named human")
        told = " ".join(said)
        self.assertNotIn(case.DRAFT_ANSWERED_LEAD, told,
                         "her page speaks of an answer nobody gave")

    # ── 6 · FALLBACK ──────────────────────────────────────────────────────
    def test_60_the_assignee_never_answers_and_the_work_is_handed_on(self):
        card, = self.need("b_card")
        dispatcher = self.seat(case.DISPATCHER)
        handed = dispatcher.post(f"/api/console/cards/{card}/assign", json={
            "assignee_ref": case.ASSIGNEE, "ack_minutes": 1})
        self.assertEqual(handed.status_code, 200, handed.text)
        first = handed.json()["assignment_id"]
        # the clock she was given is one minute, on the database's clock
        [(left,)] = self.read(
            "SELECT extract(epoch FROM ack_deadline - now()) FROM "
            "spine.assignment_states WHERE tenant_id = %s AND "
            "assignment_id = %s", T1, first)
        self.assertTrue(0 < left <= 61, f"the assignment's one-minute clock "
                        f"runs out in {left} s")
        # nobody answers; the walk waits on the database's own clock
        deadline = time.monotonic() + 150
        while True:
            [(past,)] = self.read(
                "SELECT now() > ack_deadline FROM spine.assignment_states "
                "WHERE tenant_id = %s AND assignment_id = %s", T1, first)
            if past or time.monotonic() > deadline:
                break
            time.sleep(2)
        self.assertTrue(past, "the assignment's clock never ran out")
        held = len(self.carrier.phone(case.PAGER))
        out = self.beat()
        self.assertEqual(out["stale"]["ack_tasks"], 1, out["stale"])
        new = self.carrier.phone(case.PAGER)[held:]
        self.assertEqual(len(new), 1, "the on-call was not paged once")
        [page] = re.findall(r"ref ([0-9a-f-]{36})", new[0])
        kinds = {p["page_id"]: (p["subject_kind"], p["card_id"])
                 for p in self.lane()["pages"]}
        self.assertEqual(kinds.get(page), ("escalation_task", card), kinds)
        self.acknowledged(page)
        moved = dispatcher.post(
            f"/api/console/assignments/{first}/reassign",
            json={"assignee_ref": case.APPROVER, "ack_minutes": 30,
                  "reason": "no answer from the assigned seat in its minute"})
        self.assertEqual(moved.status_code, 200, moved.text)
        self.assertEqual(moved.json()["reassigned_by"], case.DISPATCHER)
        took = self.seat(case.APPROVER).post(
            f"/api/console/assignments/{moved.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(took.status_code, 200, took.text)

    # ── RECOVERY ──────────────────────────────────────────────────────────
    def left_behind(self):
        """Every card still received or understanding (the walk's own read),
        each named by the step that filed it (read from who reported it)."""
        filed = {case.MEMBER: "1.1", case.WITNESS: "2.1",
                 case.TEXTER: "2.2 or R4",
                 "walk-passerby@example.edu": "R1",
                 case.MAIL[case.HARMED]: "8",
                 "walk-restart@example.edu": "8c",
                 "walk-second@example.edu": "8x"}
        return [f"{card} (filed in step {filed.get(who, 'none named')}) is "
                f"{base}" for card, base, who in self.read(
                    "SELECT c.card_id::text, c.base, min(r.reporter_ref) "
                    "FROM spine.cards c LEFT JOIN spine.reports r ON "
                    "r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
                    "WHERE c.tenant_id = %s AND c.base IN ('received', "
                    "'understanding') GROUP BY c.card_id, c.base, "
                    "c.created_at ORDER BY c.created_at", T1)]

    def test_65_a_worker_killed_in_understanding_and_cut_connections_lose_nothing(
            self):
        # the worker that dies takes the oldest received card: it must be
        # D, so nothing an earlier step filed may still wait
        behind = self.left_behind()
        self.assertEqual(behind, [], "an earlier step left a card behind, so "
                         "the worker that dies would not take card D: this "
                         "is that step's failure, not step 8's")
        r = self.member.post("/api/reports", json={
            "reporter_ref": case.MAIL[case.HARMED],
            "content_text": "The Aspen west door opener is dead again this "
                            "morning."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        self.case["d_card"] = card
        dying = self.process(_DIES_IN_UNDERSTANDING, APP_DSN, T1,
                             label="the worker that dies")
        self.assertEqual(dying.returncode, -signal.SIGKILL, dying.stderr)
        self.assertEqual(self.base_of(card)[0], "understanding")
        # every connection the application's login holds is cut (the
        # database's own restart is step 8c)
        with self.own(APP_DSN, "the walk's cutter (step 8), on the "
                      "application's login", autocommit=True) as cutter:
            cutter.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = current_user AND pid <> pg_backend_pid()")
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                        now=NOW)
        # the worker reconnects as `run_forever` does, and carries on
        type(self).machine = worker._connect(APP_DSN, T1)
        for _ in range(100):
            if not self.read("SELECT 1 FROM pg_locks WHERE "
                             "locktype = 'advisory'"):
                break
            time.sleep(0.1)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 1, out)
        self.assertEqual(self.base_of(card)[0], "active")
        # nothing lost: every report the evening filed has a card the
        # machine has moved past its first state
        stuck = self.read(
            "SELECT c.card_id::text, c.base FROM spine.cards c WHERE "
            "c.tenant_id = %s AND c.base IN ('received', 'understanding')",
            T1)
        self.assertEqual(stuck, [], "a report was left behind")

    def test_67_a_worker_killed_during_dispatch_sends_nothing_twice(self):
        card, = self.need("d_card")
        [draft] = self.notices(card)
        self.assertEqual(draft["state"], "draft")
        notice = draft["notice_id"]
        approved = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the people at the west door must know"})
        self.assertEqual(approved.status_code, 200, approved.text)
        self.case["d_notice"] = notice
        phones = {ref: len(self.carrier.phone(p))
                  for ref, p in case.PHONE.items()}
        asked = len(self.carrier.lookups)
        reach = f"{case.PHONE[case.HARMED]},{case.PHONE[case.LOST]}"
        # the first worker dies on the first of the two reachable sends,
        # the carrier having taken it; the second worker, started at once,
        # dies on the other, which the carrier LOSES (never takes)
        for die, lose in ((reach, ""), ("", reach)):
            dying = self.process(
                _DIES_IN_DISPATCH, APP_DSN, T1, self.carrier_list,
                self.mail_list, self.tsa, NOW.isoformat(), die, lose,
                label="the worker that dies")
            self.assertEqual(dying.returncode, -signal.SIGKILL,
                             dying.stdout[-2000:] + dying.stderr[-2000:])
        killed = time.monotonic()
        grew = {ref: len(self.carrier.phone(case.PHONE[ref])) - phones[ref]
                for ref in (case.HARMED, case.LOST)}
        self.assertEqual(sorted(grew.values()), [0, 1], "the carrier did not "
                         f"take one in-flight send and lose the other: {grew}")
        taken = next(r for r, n in grew.items() if n == 1)
        lost = next(r for r, n in grew.items() if n == 0)
        rows = {m: (d, s, a) for m, d, s, a in self.read(
            "SELECT recipient_ref, delivery_id::text, state, attempt_count "
            "FROM spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'", T1, notice)}
        self.assertEqual((rows[taken][1], rows[lost][1]), ("sending",
                                                          "sending"), rows)
        [read] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual(read["state"], "dispatching", read)
        self.assertEqual(self.ladder(read).get("sending"), 2, read)
        # PS-5's provisional 60 s (send.SEND_UNKNOWN_SECONDS) must pass
        # before a worker may call the send unknown: real time, waited
        while time.monotonic() < killed + 62:
            time.sleep(1)
        # the next worker calls both sends unknown and asks the carrier's
        # list about each: the one it took is found and accepted, never
        # sent again; the one it lost is not found, and waits
        first = self.beat()["dispatch"]
        print(f"\n--- step 8b: the first recovery beat reported {first}",
              file=sys.stderr)
        told = self.carrier.lookups[asked:]
        print(f"\n--- step 8b: the carrier's list was asked {told}",
              file=sys.stderr)
        self.assertEqual(
            sorted(told),
            sorted([(rows[taken][0], f"SM-{rows[taken][0][:8]}"),
                    (rows[lost][0], None)]),
            "the recovery did not ask the carrier's list about each send in "
            "flight, or was not told what the list holds")
        after = {m: (s, a) for m, s, a in self.read(
            "SELECT recipient_ref, state, attempt_count FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'", T1, notice)}
        self.assertEqual((after[taken], after[lost]),
                         (("dispatched", 1), ("outcome_ambiguous", 1)),
                         "found and not found did not part: the send the list "
                         "holds is accepted, the one it does not waits")
        self.assertEqual((first.get("swept"),
                          (first.get("reconcile") or {}).get("reconciled")),
                         (2, 1), first)
        # past the 15-minute reconciliation window (an advanced send clock,
        # a stand-in) the lost send is made once more, and only it
        resent = []
        for minutes in (16, 32):
            out = self.beat(send_clock=datetime.now(timezone.utc)
                            + timedelta(minutes=minutes))["dispatch"]
            resent.append((out.get("reconcile") or {}).get("resent", 0))
            [read] = [n for n in self.notices(card)
                      if n["notice_id"] == notice]
            if read["state"] == "notice_active" and not (
                    {"sending", "queued", "outcome_ambiguous"}
                    & set(self.ladder(read))):
                break
        print(f"\n--- step 8b: resent {resent}; her read: {read['state']} "
              f"{read['deliveries']}", file=sys.stderr)
        self.assertEqual(sum(resent), 1, "the lost send was not made once more")
        # nothing sent twice: each phone holds the notice once, or not at all
        now = {ref: len(self.carrier.phone(p)) - phones[ref]
               for ref, p in case.PHONE.items()}
        self.assertEqual(now, {case.HARMED: 1, case.LOST: 1, case.REFUSED: 0,
                               case.STOPPED: 0},
                         "a phone holds the notice twice, or not at all")
        last = {m: (s, a) for m, s, a in self.read(
            "SELECT recipient_ref, state, attempt_count FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s AND channel = 'sms'", T1, notice)}
        self.assertEqual((last[taken], last[lost]),
                         (("dispatched", 1), ("dispatched", 2)),
                         last)
        self.assertEqual(read["state"], "notice_active", read)
        self.assertEqual(self.ladder(read), {"dispatched": 2,
                                             "failed": 1,
                                             "endpoint_suppressed": 1}, read)
        self.approved_by(card, notice, case.APPROVER)

    def test_68_the_database_restarts_and_the_worker_carries_on(self):
        self.assertEqual(self.left_behind(), [], "an earlier step left a card "
                         "behind: this is that step's failure, not 8c's")
        r = self.member.post("/api/reports", json={
            "reporter_ref": "walk-restart@example.edu",
            "content_text": "The Aspen west door opener chimes but does not "
                            "move."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        self.case["f_card"] = card
        self.assertEqual(self.base_of(card)[0], "received")
        carried = len(self.carrier.sends())
        mailed = len(self.mail.store.rows())
        [(started, reset)] = self.read(
            "SELECT pg_postmaster_start_time()::text, (SELECT "
            "stats_reset::text FROM pg_stat_archiver)")
        again_reader = (lambda dsn, **kw: self.own(
            dsn, f"the walk's reader, after the {self.restart}", **kw))
        if self.restart == "crash":
            # (the attack module's variant) a CRASH in place of the clean
            # restart: a server process of the walk's own is killed with
            # SIGKILL, and PostgreSQL cuts every connection and recovers
            reader = case.crash_database(
                lambda: self.own(db_util.DSN, "the owner, crashing the "
                                 "server (the attack's variant of 8c)",
                                 autocommit=True),
                READ_DSN, connect=again_reader)
            print("\n--- step 8c: a server process was killed (SIGKILL)",
                  file=sys.stderr)
        else:
            # the real restart: the walk's own container, and no other
            reader, was, now = case.restart_database(
                db_util, READ_DSN, connect=again_reader)
            print(f"\n--- step 8c: the container started at {was}, then at "
                  f"{now}", file=sys.stderr)
        self.addClassCleanup(reader.close)
        reader.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        type(self).reader = reader
        [(again, reset_again)] = self.read(
            "SELECT pg_postmaster_start_time()::text, (SELECT "
            "stats_reset::text FROM pg_stat_archiver)")
        if self.restart == "crash":
            # a crash, not a restart: the postmaster lived, and the crash
            # recovery discarded the server's statistics
            self.assertEqual(again, started, "the server restarted instead "
                             "of recovering from a crash")
            self.assertNotEqual(reset_again, reset, "the server did not "
                                "recover from a crash")
        else:
            self.assertNotEqual(again, started, "the server did not restart")
        # the worker's beat on the connection the restart cut fails…
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(self.machine, tenant_id=T1, adapter=self.carrier,
                        now=NOW)
        # …it reconnects as `run_forever` does, and its next beat carries on
        type(self).machine = worker._connect(APP_DSN, T1)
        out = self.beat()
        self.assertEqual(out["understanding"]["understood"], 1, out)
        self.assertEqual(self.base_of(card)[0], "active", out)
        self.assertEqual(self.left_behind(), [], "a report was left behind")
        # nothing sent again: nothing new at any phone of the case or on the
        # stand-in mail wire; a page at the pager is a new page, never one
        # the pager held before, opened after the restart (a clock that came
        # due may page); and no send's id twice on the carrier's list
        rows = self.carrier.sends()
        held = " ".join(r["body"] for r in rows[:carried]
                        if r["endpoint"] == case.PAGER)
        pages = []
        for row in rows[carried:]:
            self.assertEqual(row["endpoint"], case.PAGER,
                             f"the restart sent to a phone of the case: {row}")
            [page] = re.findall(r"ref ([0-9a-f-]{36})", row["body"])
            self.assertNotIn(page, held, "a page reached the pager again")
            pages.append(page)
        opened = self.read(
            "SELECT page_id::text, subject_kind, sent_at > %s::timestamptz "
            "FROM spine.pages WHERE tenant_id = %s AND page_id::text = "
            "ANY(%s)", again, T1, pages)
        print(f"\n--- step 8c: new pages at the pager: {opened}",
              file=sys.stderr)
        self.assertEqual(sorted((p, True) for p in pages),
                         sorted((p, after) for p, _k, after in opened),
                         "a page at the pager was not opened after the "
                         "restart")
        self.assertEqual(self.mail.store.rows()[mailed:], [],
                         "the restart mailed something")
        refs = [row["client_ref"] for row in self.carrier.store.rows()
                if row.get("wire") == "sms"]
        self.assertEqual(sorted({x for x in refs if refs.count(x) > 1}), [],
                         "a send's id reached the carrier twice")

    # ── 7 · PROOF ─────────────────────────────────────────────────────────
    def test_70_a_stranger_verifies_the_export_and_refuses_a_rewritten_one(
            self):
        card, = self.need("a_card")
        self.beat()
        # the export is the card's WHOLE record: nothing the product staged
        # for card A waits unfolded before the export itself is requested
        self.assertEqual(self.read(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND NOT folded", T1, card)[0][0], 0,
            "card A's record is not all folded into the chain the stranger "
            "verifies")
        served = self.seat(case.APPROVER).get(
            f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        # the producer's head: a stand-in, the walk's own read (no public
        # route publishes it)
        [(seq, head)] = self.read("SELECT head_seq, head_hash FROM "
                                  "spine.chain_state WHERE tenant_id = %s",
                                  T1)
        work = tempfile.mkdtemp(prefix="libration-walk-stranger-")
        self.addCleanup(shutil.rmtree, work, True)
        held = os.path.join(work, "export.json")
        with open(held, "wb") as f:
            f.write(served.content)
        argv = [sys.executable, self.verifier, held, "--ca", self.ca_path,
                "--head", f"{seq}:{bytes(head).hex()}"]
        green = subprocess.run(argv, capture_output=True, text=True,
                               timeout=600, env={"PATH": os.environ["PATH"]})
        self.assertEqual(green.returncode, 0, green.stdout + green.stderr)
        self.assertTrue(green.stdout.startswith("GREEN:"), green.stdout)
        bundle = json.loads(served.content)
        literals = [e["literal"] for e in bundle["events"]
                    if e["card_id"] == card]
        print(f"\n--- step 7: card A's literals in the export: {literals}",
              file=sys.stderr)
        # the only unfolded row on card A after the export is the E10.2 seal
        # of this very export, and every act the walk did on card A is in it
        self.assertEqual(
            [lit for (lit,) in self.read(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND NOT folded", T1, card)],
            ["access.export_generated"],
            "unexpected unfolded rows on card A after the export")
        acts = [lit for lit in WALKED_ON_A if lit not in literals]
        self.assertEqual(acts, [], "the export lacks acts the walk did on "
                         "card A")
        [first] = [e for e in bundle["events"] if e["card_id"] == card
                   and e["literal"] == "report.received"]
        self.assertEqual(first["actor_ref"], case.MEMBER)
        first["actor_ref"] = case.WITNESS
        with open(held, "w", encoding="utf-8") as f:
            json.dump(bundle, f)
        red = subprocess.run(argv, capture_output=True, text=True,
                             timeout=600, env={"PATH": os.environ["PATH"]})
        self.assertEqual(red.returncode, 1, red.stdout + red.stderr)
        self.assertTrue(red.stdout.startswith("RED [canonical]"), red.stdout)

    # ── WHAT THE PRODUCT HAS NOT BUILT (run after the proof) ──────────────
    def test_80_the_probes_have_what_they_need(self):
        b, = self.need("b_card")
        r = self.member.post("/api/reports", json={
            "reporter_ref": "walk-second@example.edu",
            "content_text": "The Aspen west door opener stops halfway."})
        self.assertEqual(r.status_code, 200, r.text)
        e = r.json()["card_id"]
        self.beat()
        [draft] = self.notices(e)
        self.assertEqual(draft["state"], "draft")
        self.case.update(e_card=e, e_notice=draft["notice_id"])
        tasks = self.seat(case.APPROVER).get("/api/console/stale")
        self.assertEqual(tasks.status_code, 200, tasks.text)
        self.assertTrue(tasks.json()["tasks"], "no open clock at the desk")
        self.case["r5_task"] = tasks.json()["tasks"][0]["task_id"]
        drafts = [n["notice_id"] for n in self.notices(b)
                  if n["state"] == "draft"]
        self.assertTrue(drafts, "card B holds no draft")
        self.case["b_draft"] = drafts[0]

    def sms_delivery_consistent(self, delivery, *, before_reports,
                                after_reports, before_queued, after_queued,
                                label):
        """Outside every promise (#812): an inbound SMS delivery's reply is
        true of the state it leaves (a report filed vs a row waiting in the
        overflow queue)."""
        got = delivery.json()
        self.assertFalse(got.get("emergency_redirect"),
                         f"{label} flagged an emergency on calm words: {got}")
        disp = got.get("disposition")
        reply = got.get("reply")
        filed_delta = after_reports - before_reports
        queued_delta = after_queued - before_queued
        if disp == "admitted":
            self.assertEqual(
                reply, f"{SMS_RECEIVED} {case.SAFETY_LINE}",
                f"{label} answered admitted with unexpected reply: {reply!r}")
            self.assertEqual(
                queued_delta, 0,
                f"{label} answered admitted after queueing {queued_delta} "
                "row(s)")
            self.assertGreaterEqual(
                after_reports, 1,
                f"{label} answered admitted with no report filed")
            self.assertIn(
                filed_delta, (0, 1),
                f"{label} answered admitted after filing {filed_delta} "
                "reports")
        elif disp == "queued":
            self.assertEqual(
                reply, f"{SMS_QUEUED} {case.SAFETY_LINE}",
                f"{label} answered queued with unexpected reply: {reply!r}")
            self.assertEqual(
                filed_delta, 0,
                f"{label} answered queued (not yet processed) after filing "
                f"{filed_delta} report(s)")
            self.assertEqual(
                queued_delta, 1,
                f"{label} answered queued without leaving a waiting queue "
                f"row (queued delta {queued_delta})")
        else:
            self.fail(f"{label} answered unexpected disposition {disp!r}: "
                      f"{got}")

    @unittest.expectedFailure
    def test_81_a_carrier_message_delivered_twice_makes_one_report(self):
        """EXPECTED_FAILURE: #486 one carrier message delivered twice makes one report; this step cannot flip on #486's landing alone: the change that lands #486 must put the carrier's message id into this step's two deliveries and remove this mark.
        (Pins today's webhook: a delivery carries no carrier id, so the same
        message is the same phone and the same words, delivered twice. #486
        keys identity on the carrier's message id, which today's webhook
        does not take, and admits a distinct message with the same words
        separately, so a correct cure leaves this step as it is until its
        change edits it. Before the promise, the first delivery must have
        made a report: a texted report silently lost is not #486's gap.)
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        text = "The Aspen west door opener is jammed half open."
        count = ("SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
                 "AND content_text = %s")
        overflow = ("SELECT count(*) FROM spine.intake_overflow WHERE "
                    "tenant_id = %s AND payload->>'content_text' = %s AND "
                    "drained_at IS NULL")
        [(reports_0,)] = self.read(count, T1, text)
        [(queued_0,)] = self.read(overflow, T1, text)
        first = self.carrier.text_in(self.wire, from_number=case.TEXTER,
                                     body=text)
        self.assertEqual(first.status_code, 200, first.text)
        # the reports the first delivery made (the walk's own count)
        [(made_first,)] = self.read(count, T1, text)
        [(queued_first,)] = self.read(overflow, T1, text)
        self.assertEqual(made_first, 1, "the first delivery of a texted "
                         f"report did not make exactly one report: it made "
                         f"{made_first} ({first.text})")
        self.sms_delivery_consistent(
            first, before_reports=reports_0, after_reports=made_first,
            before_queued=queued_0, after_queued=queued_first,
            label="the first delivery")
        again = self.carrier.text_in(self.wire, from_number=case.TEXTER,
                                     body=text)
        self.assertEqual(again.status_code, 200, again.text)
        [(made,)] = self.read(count, T1, text)
        [(queued_again,)] = self.read(overflow, T1, text)
        self.sms_delivery_consistent(
            again, before_reports=made_first, after_reports=made,
            before_queued=queued_first, after_queued=queued_again,
            label="the second delivery")
        self.promise(
            "#486", made == 1 and queued_again == 0,
            f"one message delivered twice made {made} reports and left "
            f"{queued_again} queued in intake_overflow")

    def test_82_an_operator_act_sent_twice_is_applied_once(self):
        task, = self.need("r5_task")
        desk = self.seat(case.APPROVER)
        act = {"reason": "answered at the desk"}
        answer = ("SELECT resolved_by, resolved_at, resolution_note FROM "
                  "spine.escalation_tasks WHERE tenant_id = %s AND "
                  "task_id = %s")
        first = desk.post(f"/api/console/stale/{task}/resolve", json=act)
        self.assertEqual(first.status_code, 200, first.text)
        # the answer the first act recorded: who, when, the note (the
        # walk's own read: no operator read shows an answered clock)
        [recorded] = self.read(answer, T1, task)
        self.assertEqual((recorded[0], recorded[2]),
                         (case.APPROVER, act["reason"]), recorded)
        again = desk.post(f"/api/console/stale/{task}/resolve", json=act)
        self.assertGreaterEqual(again.status_code, 400,
                                "a repeat of one act was applied again")
        listed = desk.get("/api/console/stale")
        self.assertNotIn(task, [t["task_id"] for t in
                                listed.json()["tasks"]])
        # applied once: the repeat left the recorded answer as it was
        self.assertEqual(self.read(answer, T1, task), [recorded],
                         "the repeat rewrote the recorded answer while it "
                         "answered that nothing was written")
        print(f"\n--- step R5a: the repeat answered {again.status_code} "
              f"{again.text[:200]}", file=sys.stderr)
        self.case["r5"] = (first.status_code, first.json(),
                           again.status_code, again.json())

    @unittest.expectedFailure
    def test_83_a_repeated_operator_act_answers_its_known_outcome(self):
        """EXPECTED_FAILURE: #619 a repeated triage act answers its known outcome; this step cannot flip on #619's landing alone: the change that lands #619 must send step R5a's two acts through the command id it adds and remove this mark.
        (Pins today's stale-resolve route with no command id: the repeat of
        step R5a must answer what the first answered. #619 keeps today's
        direct actions working as they are, so today's 409 stays until its
        change sends R5a's acts through its command id.)
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        first_status, first, again_status, again = self.need("r5")[0]
        task, = self.need("r5_task")
        # outside the mark: what the first answered is what the route
        # promises a taken resolve answers (the walk's literal shape)
        self.assertEqual((first_status, first),
                         (200, {"resolved": True, "task_id": task}),
                         "the first resolve's answer is not of the task it "
                         "resolved")
        self.promise("#619", (again_status, again) == (first_status, first),
                     f"the first answered {first_status}, the repeat "
                     f"{again_status}: {again}")

    def test_84_the_words_change_after_the_approver_reviewed_them(self):
        card, notice = self.need("e_card", "e_notice")
        line = "Use the east entrance until the opener is fixed."
        reviewed = self.notices(card)
        self.assertEqual([(n["notice_id"], n["state"]) for n in reviewed],
                         [(notice, "draft")])
        self.assertNotIn(line, reviewed[0]["words"]["body"])
        typed = self.seat(case.DISPATCHER).post(
            f"/api/console/notices/{notice}/instruction", json={"line": line})
        self.assertEqual(typed.status_code, 200, typed.text)
        # the words she would now approve, in her own session's read
        [now] = [n for n in self.notices(card) if n["notice_id"] == notice]
        self.assertEqual(now["state"], "draft", now)
        self.assertIn(line, now["words"]["body"],
                      "the typed line is not in the words she would approve")
        self.case["e_changed"] = now["words"]["body"]

    @unittest.expectedFailure
    def test_85_an_approval_made_stale_by_changed_words_is_refused(self):
        """EXPECTED_FAILURE: #493 an approval of words not reviewed is refused.
        (Pins: refused means any 4xx and nothing written; no status code.)
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/compose.py
        """
        card, notice, _changed = self.need("e_card", "e_notice", "e_changed")
        signed = self.seat(case.APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "reviewed and approved"})
        state = [n["state"] for n in self.notices(card)
                 if n["notice_id"] == notice]
        # OUTSIDE THE PROMISE: the answer is true of the state it leaves
        self.consistent(signed, state, "the approval")
        if 200 <= signed.status_code < 300:
            self.approved_by(card, notice, case.APPROVER, sealed=False)
        self.promise("#493", 400 <= signed.status_code < 500,
                     f"the approval answered {signed.status_code} and the "
                     f"notice is {state}")

    @unittest.expectedFailure
    def test_86_only_a_seat_with_the_approval_right_approves(self):
        """EXPECTED_FAILURE: #636 only a seat with the approval right approves.
        (Pins: refused means any 4xx and nothing written; no status code.)
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        card, draft = self.need("b_card", "b_draft")
        signed = self.seat(case.ASSIGNEE).post(
            f"/api/console/notices/{draft}/approve",
            json={"reason": "approving from the assignee's seat"})
        state = [n["state"] for n in self.notices(card)
                 if n["notice_id"] == draft]
        # OUTSIDE THE PROMISE: the answer is true of the state it leaves
        self.consistent(signed, state, "the assignee's approval")
        if 200 <= signed.status_code < 300:
            # the record names the seat whose session pressed: the assignee
            self.approved_by(card, draft, case.ASSIGNEE, sealed=False)
        self.promise("#636", 400 <= signed.status_code < 500,
                     f"a seat with no approval right approved: "
                     f"{signed.status_code}, the notice is {state}")

    @unittest.expectedFailure
    def test_87_the_answer_to_her_contest_is_true_of_what_she_contested(self):
        """EXPECTED_FAILURE: #635 the answer to a contested handling is true of it; this step cannot flip on #635's landing alone: the change that lands #635 must have this step give one of the answers #635 defines for a contested handling and remove this mark.
        (Pins today's answer route and today's word `covered`, given by the
        seat the product routed her contest to; #635 names the answers a
        seat may give to a contested handling, and its change gives one of
        them here. Before the promise, her page must show that an answer was
        given: that is checked loudly, outside the mark.)
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        receipt, appeal_id, holder = self.need("a_receipt", "a_appeal",
                                               "a_holder")
        answer = self.seat(holder).post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": "covered",
                  "reason": "the desk reopened the work at the west door"})
        self.assertEqual(answer.status_code, 200, answer.text)
        self.assertEqual(answer.json(), {"appeal_id": appeal_id,
                                         "outcome": "covered",
                                         "answered_by": holder})
        said = self.page(receipt)
        [contest] = [p for p in said if p.startswith(case.DRAFT_HELD)]
        self.assertIn(case.DRAFT_ANSWERED_LEAD, contest,
                      "her page does not show the answer given")
        # outside #635's mark (#812): her page must show the exact answer the
        # seat gave (`covered`, in the walk's copies of today's drafts)
        shown = (f"{case.DRAFT_HELD} {case.DRAFT_ANSWERED_COVERED} "
                 f"{case.DRAFT_ABOUT_A_NOTICE[0]} {case.DRAFT_MARK}")
        self.assertEqual(contest, shown,
                         "her page does not show the answer the seat gave")
        about_a_notice = [s for s in case.DRAFT_ABOUT_A_NOTICE
                          if s in contest] + (
            ["the word 'notice'"] if "notice" in contest.lower() else [])
        self.promise("#635", not about_a_notice,
                     f"her contest was of the close of her report; the "
                     f"answer on her page speaks of a notice: {contest!r}")

    def appeals_as(self, seat):
        """The open appeals as `seat`'s own signed-in session reads them
        (`GET /api/console/appeals`), by appeal id."""
        r = self.seat(seat).get("/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return {a["appeal_id"]: a for a in r.json()["appeals"]}

    def answer_left(self, answered, appeal_id, act):
        """Outside every promise: an answer's reply is true of the state it
        leaves (the dispatcher's own list of open appeals): a refusal left
        her contest open, a success answered it."""
        still = appeal_id in self.appeals_as(case.DISPATCHER)
        code = answered.status_code
        if 400 <= code < 500:
            self.assertTrue(still, f"{act} was refused ({code}) and her "
                            "contest is answered: it was written")
        elif 200 <= code < 300:
            self.assertFalse(still, f"{act} succeeded ({code}) and her "
                             "contest is still open: nothing was written")
        else:
            self.fail(f"{act} answered {code}: {answered.text[:200]}")

    def take_over_left(self, taken, appeal_id, seat, held_by):
        """Outside every promise: a take-over's reply is true of the state
        it leaves (the dispatcher's own list): a refusal left the holder
        `held_by` was, a success made `seat` the holder."""
        now = (self.appeals_as(case.DISPATCHER).get(appeal_id)
               or {}).get("held_by", "(not listed)")
        code = taken.status_code
        if 400 <= code < 500:
            self.assertEqual(now, held_by, f"{seat}'s take-over was refused "
                             f"({code}) and her contest changed hands: it "
                             "was written")
        elif 200 <= code < 300:
            self.assertEqual(now, seat, f"{seat}'s take-over succeeded "
                             f"({code}) and {seat} does not hold her "
                             "contest: nothing was written")
        else:
            self.fail(f"{seat}'s take-over answered {code}: "
                      f"{taken.text[:200]}")

    def refused_as(self, r, code, held_by, may_take_over, act):
        """A seat's act refused as #651 refuses it: 403, the refusal's own
        code, who holds it and whether this seat may take it over."""
        self.assertEqual(r.status_code, 403, f"{act}: {r.text[:300]}")
        detail = r.json()["detail"]
        self.assertEqual((detail["code"], detail["held_by"],
                          detail["may_take_over"]),
                         (code, held_by, may_take_over), f"{act}: {detail}")

    def test_88_a_second_contest_is_filed_and_listed(self):
        card, receipt = self.need("b_card", "b_receipt")
        filed = self.member.post(
            f"/r/{receipt}", content="why=Nobody+came+to+the+west+door+for+"
            "an+hour.",
            headers={"content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(filed.status_code, 200, filed.text)
        listed = self.seat(case.DISPATCHER).get("/api/console/appeals")
        self.assertEqual(listed.status_code, 200, listed.text)
        [held] = [a for a in listed.json()["appeals"]
                  if a.get("card_id") == card]
        appeal_id = held["appeal_id"]
        self.case["b_appeal"] = appeal_id
        print(f"\n--- step 4b.1: her contest of B is held by "
              f"{held.get('held_by')}", file=sys.stderr)
        # Every seat the routing order names (the on-call contact, the
        # registry's on-call and its approver) and the dispatcher acted on
        # card B before she contested it (2.3, 6), so the record leaves
        # her no seat in that order she does not contest: #651 leaves it
        # held by nobody, and listed.
        self.assertIsNone(held.get("held_by"), "her contest of B is held by "
                          f"{held.get('held_by')}, though every seat the "
                          "routing order names acted on card B before it")
        for seat in B_SEATS:
            mine = self.appeals_as(seat).get(appeal_id)
            self.assertIsNotNone(mine, f"{seat}'s own list of open appeals "
                                 "does not list her contest of B")
            told = mine["this_seat"]
            self.assertEqual((mine["held_by"], told["may_answer"],
                              told["may_take_over"], told["code"]),
                             (None, False, False, "contested"),
                             f"{seat}'s own read of her contest of B: {mine}")
        said = self.page(receipt)
        # the walk's copy of today's draft (walk_case.DRAFT_UNHELD)
        self.assertIn(f"{case.DRAFT_UNHELD} {case.DRAFT_MARK}", said,
                      "her page does not show her contest unheld, naming "
                      "nobody")
        self.assertNotIn(f"{case.DRAFT_HELD} {case.DRAFT_MARK}", said,
                         "her page says a named human holds a contest "
                         "nobody holds")
        self.assertNotIn(case.DRAFT_ANSWERED_LEAD, " ".join(said),
                         "her page speaks of an answer nobody gave")

    def test_89_the_holder_is_not_the_contested_seat_and_only_it_answers(
            self):
        appeal_id, receipt = self.need("b_appeal", "b_receipt")
        answer = {"outcome": "covered",
                  "reason": "answered by a seat that does not hold it"}
        why = {"reason": "her contest needs a seat; taking it over"}
        unheld = self.member.get(f"/r/{receipt}").text

        def contested_seats_refused(held_by, page):
            """Each seat she contests answers, and takes it over: each is
            refused as contested, and nothing changes (the dispatcher's
            list, her page byte for byte)."""
            for seat in B_SEATS:
                url = f"/api/console/appeals/{appeal_id}"
                answered = self.seat(seat).post(f"{url}/answer", json=answer)
                self.answer_left(answered, appeal_id, f"{seat}'s answer")
                self.refused_as(answered, "contested", held_by, False,
                                f"{seat}'s answer")
                taken = self.seat(seat).post(f"{url}/take-over", json=why)
                self.take_over_left(taken, appeal_id, seat, held_by)
                self.refused_as(taken, "contested", held_by, False,
                                f"{seat}'s take-over")
                self.assertEqual(self.member.get(f"/r/{receipt}").text, page,
                                 f"{seat}'s refused acts changed her page")

        # while nobody holds it, no seat she contests answers it or takes
        # it over
        contested_seats_refused(None, unheld)
        # the seat she does not contest: its own read says nobody holds it,
        # that it cannot answer it, and that it may take it over
        mine = self.appeals_as(case.UNINVOLVED)[appeal_id]
        told = mine["this_seat"]
        self.assertEqual((mine["held_by"], told["may_answer"],
                          told["may_take_over"], told["code"]),
                         (None, False, True, "not_held"),
                         f"{case.UNINVOLVED}'s own read: {mine}")
        first = self.seat(case.UNINVOLVED).post(
            f"/api/console/appeals/{appeal_id}/answer", json=answer)
        self.answer_left(first, appeal_id, f"{case.UNINVOLVED}'s answer "
                         "before it holds her contest")
        self.refused_as(first, "not_held", None, True,
                        f"{case.UNINVOLVED}'s answer before it holds it")
        self.assertEqual(self.member.get(f"/r/{receipt}").text, unheld,
                         "a refused answer changed her page")
        # it takes her contest over, by its own act, with its reason
        took = self.seat(case.UNINVOLVED).post(
            f"/api/console/appeals/{appeal_id}/take-over",
            json={"reason": "nobody holds her contest and I have no act on "
                            "card B"})
        self.take_over_left(took, appeal_id, case.UNINVOLVED, None)
        self.assertEqual(took.status_code, 200, took.text)
        self.assertEqual(took.json(), {"appeal_id": appeal_id,
                                       "held_by": case.UNINVOLVED,
                                       "taken_from": None})
        # the holder is not a seat she contests, and only it may answer:
        # every seat's own read says so
        for seat in B_SEATS + (case.UNINVOLVED,):
            mine = self.appeals_as(seat)[appeal_id]
            told = mine["this_seat"]
            want = ((True, False, None) if seat == case.UNINVOLVED
                    else (False, False, "contested"))
            self.assertEqual((mine["held_by"], told["may_answer"],
                              told["may_take_over"], told["code"]),
                             (case.UNINVOLVED, *want),
                             f"{seat}'s own read once it is held: {mine}")
        held = self.page(receipt)
        self.assertIn(f"{case.DRAFT_HELD} {case.DRAFT_MARK}", held,
                      "her page does not show her contest held once a seat "
                      "she does not contest holds it")
        self.assertNotIn(case.DRAFT_ANSWERED_LEAD, " ".join(held),
                         "her page speaks of an answer nobody gave")
        # a seat she contests still never answers it, nor takes it from the
        # seat that holds it
        contested_seats_refused(case.UNINVOLVED,
                                self.member.get(f"/r/{receipt}").text)
        self.case["b_holder"] = case.UNINVOLVED

    def test_89b_the_seat_that_holds_it_answers_and_her_page_shows_it(self):
        appeal_id, receipt, holder = self.need("b_appeal", "b_receipt",
                                               "b_holder")
        answered = self.seat(holder).post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": "covered",
                  "reason": "a second look at the handling of card B"})
        self.answer_left(answered, appeal_id, f"{holder}'s answer")
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(answered.json(), {"appeal_id": appeal_id,
                                           "outcome": "covered",
                                           "answered_by": holder})
        # her page, as served to her receipt, shows the answer the seat
        # gave, in the walk's copies of today's drafts (whether that answer
        # is true of a contested handling is #635's, step 4c)
        shown = (f"{case.DRAFT_HELD} {case.DRAFT_ANSWERED_COVERED} "
                 f"{case.DRAFT_ABOUT_A_NOTICE[0]} {case.DRAFT_MARK}")
        self.assertIn(shown, self.page(receipt), "her page does not show "
                      "the answer the seat that holds her contest gave")

    def test_90_the_apology_is_in_flight_when_its_expiry_passes(self):
        card, notice = self.need("d_card", "d_notice")
        desk = self.seat(case.APPROVER)
        ledger = desk.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        [approved] = [e["event_id"] for e in ledger.json()["entries"]
                      if e["literal"] == "notice.approved"]
        r = desk.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the notice named the wrong door",
            "corrects_event_id": approved, "corrects_notice_id": notice,
            "harmed_recipients": [case.HARMED]})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat()
        [sealed] = [e["event_id"] for e in desk.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == "correction.issued"]
        expiry = datetime.now(timezone.utc) + timedelta(seconds=20)
        r = self.seat(case.DISPATCHER).post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": sealed,
                  "expiry": expiry.isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        at_expiry = {}

        def in_flight():
            # the carrier holds her text until the expiry has passed, then
            # the approver reads the notices at that moment
            while datetime.now(timezone.utc) <= expiry + timedelta(seconds=1):
                time.sleep(0.5)
            for n in self.notices(card):
                if n["harm_correction"]:
                    at_expiry[n["notice_id"]] = (n["state"],
                                                 self.ladder(n),
                                                 self.ladder(n, "email"))

        self.carrier.hold[case.PHONE[case.HARMED]] = in_flight
        out = self.beat(errors_ok=True)
        self.assertNotIn(case.PHONE[case.HARMED], self.carrier.hold,
                         f"the apology was not sent on this beat: {out}")
        print(f"\n--- step 5.2a: at the expiry, her read: {at_expiry}; "
              f"the beat's errors: {out['errors']}", file=sys.stderr)
        [(confession, (state, sms, email))] = at_expiry.items()
        self.case["d_confession"] = confession
        self.assertTrue({"queued", "sending"} & (set(sms) | set(email)),
                        f"no row was still in flight at the expiry: {sms} "
                        f"{email}")
        self.beat()
        [read] = [n for n in self.notices(card)
                  if n["notice_id"] == confession]
        # #483 (EX1): a row was still in flight when the apology's own
        # expiry passed, so its dispatch never finished: the activation
        # refuses past the expiry and the clock ends it `dispatch_expired`
        # (served, as `expired` serves; design A, #717). ~~"expired"~~
        self.assertEqual(read["state"], "dispatch_expired", read)

    def test_91_a_notice_expiring_during_dispatch_leaves_a_follow_up(self):
        """#483 an expired dispatch leaves a follow-up. (Pins #483's own
        reason word, `dispatch_expired`, on the desk's escalations read, for
        the notice step 5.2a expired in flight.) ~~EXPECTED_FAILURE~~ kept
        since #483's cure (EX1), so no longer marked."""
        confession, a_notice, d_notice = self.need(
            "d_confession", "a_notice", "d_notice")
        tasks = self.seat(case.APPROVER).get("/api/console/escalations")
        self.assertEqual(tasks.status_code, 200, tasks.text)
        listed = tasks.json()["escalations"]
        print(f"\n--- step 5.2: the desk's escalations read lists "
              f"{[(t['notice_id'], t['member_ref'], t['reason']) for t in listed]}",
              file=sys.stderr)
        # BEFORE THE PROMISE: the read is alive and true at this moment: it
        # lists the open follow-ups the walk itself caused earlier, the
        # resident whose text the carrier refused, unreached by the notice
        # of step 1.5 (reason channel_failed); an empty or calm read fails
        # here.
        # The resident who said STOP is listed on neither notice: on both
        # her text is never sent, so her email is her first channel and
        # leaves at the send (#905), and it is live for its 60 minutes; a
        # live channel is not a suppression's moment (#512, round one's F1).
        caused = {(a_notice, case.REFUSED, "channel_failed")}
        seen = {(t["notice_id"], t["member_ref"], t["reason"])
                for t in listed}
        self.assertEqual(sorted(caused - seen), [], "the desk's escalations "
                         "read does not list the follow-ups the walk caused "
                         "earlier: the read is gone or calm")
        for n in (a_notice, d_notice):
            self.assertNotIn((n, case.STOPPED, "endpoint_suppressed"),
                             seen, "the resident who said STOP was handed "
                             "to a human while her email is still live")
        reasons = [t["reason"] for t in listed
                   if t["notice_id"] == confession]
        # ~~self.promise("#483", …)~~: the promise is kept, so it is an
        # ordinary assertion now (`promise` answers only a marked step)
        self.assertIn("dispatch_expired", reasons,
                      f"the expired apology's follow-ups: {reasons}")

    # ── 0 · STEP ZERO, LAST: THE BURST ────────────────────────────────────
    def test_93_a_burst_queues_a_report(self):
        words = "A queued report: the Aspen west door opener beeps and stops."
        for n in range(40):
            r = self.member.post("/api/reports", json={
                "reporter_ref": f"walk-crowd-{n}@example.edu",
                "content_text": (words if n == 39 else
                                 f"Crowd report {n}: the west door is slow.")})
            self.assertEqual(r.status_code, 200, r.text)
            if r.json()["disposition"] == "queued":
                break
        self.assertEqual(r.json()["disposition"], "queued",
                         "the burst never queued a report")
        words = (words if n == 39 else
                 f"Crowd report {n}: the west door is slow.")
        # the door's "queued" is true: her report waits in the queue (the
        # walk's own read: no screen shows the queue's rows)
        self.assertEqual(self.read(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->>'content_text' = %s AND drained_at IS NULL",
            T1, words)[0][0], 1, "the door answered queued and her report "
            "is not waiting in the queue")
        self.case["queued"] = (words if n == 39 else
                               f"Crowd report {n}: the west door is slow.")
        self.case["queued_by"] = f"walk-crowd-{n}@example.edu"

    def test_94_step_zero_the_queued_report_drains_under_the_app_login(self):
        queued, by, a_report = self.need("queued", "queued_by", "a_report")
        # her queued row waits in the queue with the channel word a web
        # report carries (read from card A's own report; the walk's own
        # reads, as is everything of the queue's: no screen shows it)
        [(web,)] = self.read("SELECT source_channel FROM spine.reports WHERE "
                             "tenant_id = %s AND report_id = %s", T1, a_report)
        rows = self.read(
            "SELECT overflow_id::text, source_channel, drained_at IS NULL "
            "FROM spine.intake_overflow WHERE tenant_id = %s AND "
            "payload->>'content_text' = %s", T1, queued)
        self.assertEqual([r[1:] for r in rows], [(web, True)], "her queued "
                         f"report is not waiting in the queue with its "
                         f"channel: {rows}")
        overflow = rows[0][0]
        landed = ("SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
                  "AND content_text = %s")
        # the standing intake worker, started as its deployment starts it
        # (`python -m packages.spine.intake.worker`'s loop), on the
        # application's login; the walk stops it once her report landed
        standing = self.start(_STANDING_INTAKE_WORKER,
                              label="the intake worker")
        try:
            deadline = time.monotonic() + 150
            while time.monotonic() < deadline:
                if self.read(landed, T1, queued)[0][0]:
                    break
                self.assertIsNone(standing.poll(), "the standing intake "
                                  "worker ended before her report landed")
                time.sleep(2)
            # one more of its ticks (5 s), so a second landing would show
            time.sleep(6)
            self.assertIsNone(standing.poll(), "the standing intake worker "
                              "ended")
        finally:
            said = self.stop(standing, label="the intake worker")
        print(f"\n--- step 0z: the standing intake worker said "
              f"{[ln for ln in said.splitlines() if ln.startswith('drain:')]}",
              file=sys.stderr)
        self.assertEqual(self.read(landed, T1, queued)[0][0], 1,
                         "her queued report did not land exactly once")
        # it landed as HERS: the landed report's reporter is her contact
        # and nobody else's (the walk's own read: no reader the product
        # serves names a member's contact, by design)
        [(as_whom,)] = self.read(
            "SELECT reporter_ref FROM spine.reports WHERE tenant_id = %s AND "
            "content_text = %s", T1, queued)
        self.assertEqual(as_whom, by, "her queued report landed under "
                         "another member's contact")
        # the queue's row stays, marked drained, keeping only the channel
        # word: her words and her contact are removed from it
        [(done, payload)] = self.read(
            "SELECT drained_at IS NOT NULL, payload FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
            T1, overflow)
        self.assertTrue(done, "her queue row is not marked drained")
        self.assertEqual(payload, {"source_channel": web}, "her queue row "
                         "still holds her words or her contact")
        self.assertNotIn(by, json.dumps(payload))
        self.assertEqual(self.read(
            "SELECT count(*) FROM spine.staging_quarantine WHERE "
            "tenant_id = %s AND staging_row->>'overflow_id' = %s",
            T1, overflow)[0][0], 0, "her queued report was dead-lettered")
        # and on her card, once one beat of the worker has sealed it, the
        # approver's own ledger read holds her filing once, her contact
        # withheld as a member's
        self.beat()
        [(card,)] = self.read("SELECT card_id::text FROM spine.reports WHERE "
                              "tenant_id = %s AND content_text = %s",
                              T1, queued)
        ledger = self.seat(case.APPROVER).get(
            f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        filed = [(e["actor_kind"], e["actor_ref"])
                 for e in ledger.json()["entries"]
                 if e["literal"] == "report.received"]
        self.assertEqual(filed, [("member", None)], "her card's ledger does "
                         "not hold her filing once, her contact withheld")

    def test_95_the_floor_rows_come_from_their_program(self):
        """#461: tools/acceptance_coverage.py prints all sixteen acceptance
        floors' rows offline against a fictional issue snapshot; the floors are
        read from exchange/MERGED_FLOORS_PROPOSAL.md.
        """
        gates = [g for g, _line in case.floors()]
        self.assertEqual(len(gates), 16, f"the floors' file names {gates}")
        program = case.REPO / "tools" / "acceptance_coverage.py"
        self.assertTrue(program.is_file(), f"missing floor program {program}")
        tracked = (576, 587, 588, 589, 577, 581, 590, 591,
                   582, 583, 584, 592, 593, 594, 595, 596)
        with tempfile.TemporaryDirectory() as tmp:
            issues = os.path.join(tmp, "issues.json")
            with open(issues, "w", encoding="utf-8") as fh:
                json.dump([{"number": n, "state": "open"} for n in tracked], fh)
            done = subprocess.run(
                [sys.executable, str(program), "--tree", str(case.REPO),
                 "--issues", issues],
                cwd=case.REPO, capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        printed = done.stdout
        missing = [g for g in gates if not re.search(
            rf"\b{re.escape(g)}\b", printed)]
        self.assertEqual(missing, [], f"no program printed a row for "
                         f"{len(missing)} of the {len(gates)} floors")

    def test_99_every_connection_the_product_opened_was_the_app_login(self):
        # the database's own count of logins, against the two lists, exactly
        # (read first, so the result always carries it)
        unseen, uncounted = self.logins.reconcile(
            self.read(case.LOGINS_READ), self.audit_since)
        type(self).unseen, type(self).uncounted = unseen, uncounted
        # the walk's own: exactly the connections its one helper opened
        print(f"\n--- step 0 (end): the walk's own connections: "
              f"{sorted(self.logins.own.values())}", file=sys.stderr)
        # whose each connection is, first: it stands on its own, whatever
        # step did or did not run
        wrong = self.logins.wrong()
        self.assertFalse(wrong, f"{len(wrong)} connections the product "
                         "opened were not the application's own login; the "
                         f"first: {wrong[:2]}")
        self.assertFalse(unseen, f"the database counted {len(unseen)} logins "
                         "that neither the walk's own list nor the "
                         f"product's explains; the first: {unseen[:2]}")
        self.assertFalse(uncounted, f"{len(uncounted)} connections the lists "
                         "hold were never counted by the database; the "
                         f"first: {uncounted[:2]}")
        product = self.logins.product_seen()
        kinds = {case.kind_of(case.Logins.split(o)[1])
                 for _s, o, _w, _k in product}
        self.assertTrue({"API", "worker", "intake worker"} <= kinds, kinds)
        processes = {case.Logins.split(o)[0] for _s, o, _w, _k in
                     self.logins.seen} - {None}
        self.assertEqual(processes, {"second API process",
                                     "the worker that dies",
                                     "the intake worker"}, processes)



if __name__ == "__main__":
    unittest.main()
