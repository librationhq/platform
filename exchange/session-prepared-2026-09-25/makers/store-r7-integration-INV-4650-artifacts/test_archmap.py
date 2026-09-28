"""M-3 — the architecture map's drift guard, and the teeth behind it.

`ARCHITECTURE_MAP.md` is GENERATED from the tree by `tools/archmap.py` (THE
MEASURING SYSTEM §2.5). The ways it fails, written before the code, each with
its witness:

  F1 THE MAP GOES STALE — the tree moves and the committed file does not.
     -> `test_the_committed_map_is_the_tree`: regenerate in memory, demand
        byte equality, name the first differing line.
  F2 NONDETERMINISM — dict/set/filesystem order, a clock, the locale, Mac vs
     Linux line endings or separators. The generator sorts, writes `\\n` and
     `as_posix()`, and stamps nothing; F1's test is the cross-machine witness
     (CI regenerates on Linux / 3.12 against bytes committed elsewhere).
  F3 THE GENERATOR READS A WALLED PATH — by name, by a `..` spelling, by a
     symlink, or by a read primitive that bypasses `_read` (doors 4531 A2,
     4532 A1), including one the AST cannot name: an alias, `linecache`, a
     helper module, `importlib`, `open.__call__` (door 4532 A10, T1-T5).
     -> `test_the_generator_reads_only_its_walk`,
        `test_read_resolves_before_it_opens`,
        `test_every_read_goes_through_read`,
        `test_no_read_or_process_escapes_at_run_time`.
  F4 A PRIVATE SYMBOL, A PERSON-SHAPED VALUE, AN ABSOLUTE PATH OR A STAMP
     LEAKS INTO THE MAP — a stamp ANYWHERE, not only in the header (door
     4531 A7: `*as of <today>*` appended to §8 stayed green on its day). The
     committed map quotes docstrings that carry ruling dates, so the stamp
     scan reads the whole of a generation from a planted tree that carries
     no date, time or sha: any it prints, the generator made.
     -> `test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp`.
  F5 IMPORT SIDE EFFECTS — importing `api/app.py` pulls in psycopg and
     FastAPI and depends on a console build on disk; the map reads by `ast`.
     -> `test_only_the_explorer_is_imported`.
  F6 THE EXPLORER'S COST — measured at under a second at its defaults; not
     a test.
  F7 A REFUSAL ENDS THE SHARD — a `SystemExit` raised while `setUpClass`
     generates escapes unittest and kills the whole shard child, so every
     module after this one goes unreported (doors 4531 A5, 4532 A4).
     -> `test_a_refusal_is_this_modules_own_failure`.
  F8 A SHAPE THE GENERATOR RECOGNISES AND DOES NOT READ IS DROPPED
     SILENTLY — a router prefix that is not a literal, a dotted receiver, a
     call-form `api_route`, a nested `organ()` — and the map is then false by
     omission while every tooth is green (doors 4531 A3 A4, 4532 A5 B1 A9).
     A shape it does not recognise at all is not seen; the map's header says
     so, and no tooth here can see it either.
     -> `test_an_unread_shape_is_listed_never_dropped`.
  F8b A ROUTE PRINTED WITHOUT ITS PREFIX, OR A REGISTRATION DROPPED AS A
     DECORATOR — a route on a router built by a factory, bound inside a
     function or imported, or on a router whose `.prefix` is set or whose
     name is bound again after construction, printed prefix-less as if read;
     `@x.add_api_route(…)`, `@x.mount(…)`, `@x.include_router(…)` silent
     (door 4532 A13, A15). A parameter annotated `FastAPI` is an app, which
     has no prefix, and is read. And (doors 4535 A5 A6a, 4536 A5 A6): a
     router constructed twice under one name; a `FastAPI` parameter that
     shares a router's name, is re-bound in its body or is shadowed in a
     nested def; a router built with `**` keywords; an `include_router` into
     a router; a router or app mounted as a sub-app; a router's name re-bound
     by an import, a `def`/`class` or an `except … as`; a `.prefix` set
     through an alias, a subscript or a parameter — each printed a false
     path, and each is listed.
     -> `test_a_router_the_reader_cannot_resolve_is_listed`.
  F9 AN OPENSSL RUN THE CHAIN DOES NOT SEE — §7 printed `—` under openssl
     for `proof/tsa.py`, which runs it through a name bound by discovery
     (door 4531 A1). The rule, one for every module: an argument list whose
     first element is the literal `"openssl"`, or a name the module binds at
     its top level to an expression in which that literal appears. Its edges
     (door 4535 A9): a name bound to a path literal (`'/usr/bin/openssl'`)
     was not seen, and a name bound to an unrelated expression that holds
     the literal (`{'tool': 'openssl', 'other': 'git'}`) was read as openssl.
     -> `test_an_openssl_run_through_a_name_is_seen`.
  F3c THE TEETH RUN A PATCHED GENERATOR — DISCLOSED NARROWING of `d1deb55e`
     (doors 4535 A2, 4536 B1): `setUpClass` replaced the generator's
     `state_model` with a cached lambda before any spy existed, so F3's
     in-process spy never saw a read made inside §3's builder (a
     `getattr(Path(<outside>), 'read_text')()` there went from RED to
     GREEN). The teeth now run the tool's own code, unpatched; only the
     planted generators reuse §3's lines, which do not depend on the tree.
     -> `test_the_teeth_run_the_generator_unpatched`.
  F4b A STAMP MADE ONLY FOR THE REAL TREE, OUTSIDE THE HEADER — the planted
     generation cannot see it and the header scan does not reach it (doors
     4535 A7, 4536 A4).
     -> `test_the_generator_calls_no_clock`: by `ast`, no clock in the tool.

Two residual ceilings of the run-time read witness stay ceilings, in the
doors' own words (door 4531's second re-check; door 4532's A14 H8 and H3):
  - "The hook does not judge an `open` outside the checkout, so a bypass
    read of an out-of-repo path, such as a vault path, would pass."
  - "The hook judges `os.path.normpath(...)`, not `os.path.realpath(...)`,
    so a symlink inside the walk hides its target from it."

No database, no network; the planted trees live under `tempfile` and never
in the repository. F4's failure messages name a line NUMBER and a shape's
CLASS, never the matched text. F1's names the whole differing lines: they are
the committed map's own, and nothing in it is secret.
"""
from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
TOOL = REPO / "tools" / "archmap.py"
MAP = REPO / "ARCHITECTURE_MAP.md"
REGEN = "regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md"


def _archmap():
    spec = importlib.util.spec_from_file_location("_archmap_under_test", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


#: The least tree the generator can map: every anchor it reads, nothing else.
#: Fictional throughout; planted under `tempfile`, never in the repository.
_ANCHORS = {
    "packages/spine/worker.py": (
        '"""W.\n\n## WHAT THIS PROCESS MAY NOT INVENT — planted\n\nx\n"""\n'
        "def beat():\n"
        "    organ('top', lambda: f())\n"),
    "packages/spine/proof/verify.py": '"""V.\n\n  (a) CANONICAL — x\n"""\n',
    "packages/spine/walk.py": '"""Walk."""\n',
    "packages/spine/tests/test_walk_join.py": '"""Join."""\n',
    "db/migrations/0001_planted.sql": "SELECT 1;\n",
}


class ArchitectureMapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.am = _archmap()
        cls.text = cls.am.generate()
        # ponytail: §3 is the explorer's, imported from the repository and
        # never from ROOT, so a planted tree prints the same lines: the
        # planted generators reuse them (0.5 s a run). The teeth's own
        # generator is never patched (F3c; doors 4535 A2, 4536 B1).
        cls._sm_lines = cls.am.state_model()

    def _planted(self, files: dict):
        """A fresh generator pointed at a planted tree under `tempfile`."""
        root = pathlib.Path(tempfile.mkdtemp(prefix="archmap-")).resolve()
        self.addCleanup(shutil.rmtree, root)
        for rel, text in {**_ANCHORS, **files}.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        am = _archmap()
        am.ROOT = root
        am.state_model = lambda: self._sm_lines
        return am, root

    def test_the_committed_map_is_the_tree(self):
        """F1: the committed bytes ARE a fresh regeneration, or RED."""
        self.assertTrue(MAP.is_file(), f"{MAP.name} is missing. {REGEN}")
        committed = MAP.read_bytes().decode("utf-8")
        if committed == self.text:
            return
        a, b = committed.splitlines(), self.text.splitlines()
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y),
                 min(len(a), len(b)))
        self.fail(f"{MAP.name} differs from the tree at line {i + 1}:\n"
                  f"  committed: {a[i] if i < len(a) else '<end of file>'}\n"
                  f"  generated: {b[i] if i < len(b) else '<end of file>'}\n"
                  f"{REGEN}")

    def test_the_generator_reads_only_its_walk(self):
        """F3: every file read during a generation is inside the walk, and
        `_read` refuses a walled path even inside it."""
        self.assertEqual(self.am.WALK, ("packages/spine", "db/migrations"))
        real = pathlib.Path.read_text
        with mock.patch.object(pathlib.Path, "read_text", autospec=True,
                               side_effect=real) as spy:
            self.am.generate()
        read = [pathlib.Path(c.args[0]).resolve().relative_to(REPO).as_posix()
                for c in spy.call_args_list]
        self.assertTrue(read, "the spy saw no read at all — it is blind")
        outside = [p for p in read
                   if not p.startswith(tuple(w + "/" for w in self.am.WALK))]
        self.assertEqual(outside, [], "the generator read outside its walk")
        for walled in ("sheets/x.md", "exchange/founder-lane/x.md",
                       "exchange/sealed-lane/x.md", "crucible/ANSWERS.md",
                       ".env", "evidence/x.md", "packages/spine/.env",
                       "packages/spine/X_DOSSIER.md", "START_HERE.md"):
            with self.assertRaises(self.am.Refused, msg=walled):
                self.am._read(walled)

    def test_read_resolves_before_it_opens(self):
        """F3: `_read` resolves a path BEFORE it opens it. A `..` spelling
        or a symlink that leaves the walk is refused, and nothing is read."""
        am, root = self._planted({})
        (root / "outside.py").write_text('"""planted outside"""\n')
        (root / "packages/spine/zz_link.py").symlink_to(root / "outside.py")
        with mock.patch.object(pathlib.Path, "read_text", autospec=True) as spy:
            for rel in ("packages/spine/zz_link.py",
                        "packages/spine/../../outside.py",
                        "db/migrations/../../outside.py"):
                with self.assertRaises(am.Refused, msg=rel):
                    am._read(rel)
        self.assertEqual(spy.call_count, 0, "a refused path was opened")

    def test_every_read_goes_through_read(self):
        """F3: `_read` is the only door. No `open(`, `.open(`,
        `.read_text(` or `.read_bytes(` anywhere in the generator outside
        `_read` itself. By `ast`, this names those four spellings and no
        others: a read through an alias, `linecache`, a helper module,
        `importlib` or `open.__call__` passes it, and is caught at run time
        by `test_no_read_or_process_escapes_at_run_time` instead."""
        tree = ast.parse(TOOL.read_text(encoding="utf-8"))
        door = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == "_read")
        inside = {id(n) for n in ast.walk(door)}
        bad = [n.lineno for n in ast.walk(tree)
               if isinstance(n, ast.Call) and id(n) not in inside
               and (getattr(n.func, "id", None) == "open"
                    or getattr(n.func, "attr", None) in (
                        "open", "read_text", "read_bytes"))]
        self.assertEqual(bad, [], "tools/archmap.py reads outside `_read` "
                                  "at these lines")

    def test_a_refusal_is_this_modules_own_failure(self):
        """F7: a planted refused shape — a module that is a symlink out of
        the walk — raises `Refused`, an ordinary `Exception` that unittest
        contains inside this module, never a `SystemExit`; `main()` maps it
        to exit 2 with its message."""
        am, root = self._planted({})
        (root / "outside.py").write_text('"""planted outside"""\n')
        (root / "packages/spine/zz_planted.py").symlink_to(root / "outside.py")
        self.assertTrue(issubclass(am.Refused, Exception))
        with self.assertRaises(am.Refused):
            am.generate()
        err = io.StringIO()
        with mock.patch.object(am, "generate", side_effect=am.Refused("planted")), \
                contextlib.redirect_stderr(err):
            self.assertEqual(am.main(["archmap.py"]), 2)
        self.assertIn("planted", err.getvalue())

    def test_an_unread_shape_is_listed_never_dropped(self):
        """F8: every shape the header names as listed — route, router prefix,
        mount, `organ()` — that the generator meets and does not read is
        listed under `## Could not read` by file:line and kind, once per
        occurrence, and never its value."""
        worker = (_ANCHORS["packages/spine/worker.py"]                   # 1-8
                  + "    r = organ('zz-planted-assigned', lambda: h())\n"    # 9
                    "    if x:\n"                                            # 10
                    "        organ('zz-planted-organ', lambda: g())\n")      # 11
        api = ("from fastapi import APIRouter\n"                          # 1
               "_P = '/zz-planted-prefix'\n"                              # 2
               "router = APIRouter(prefix=_P)\n"                          # 3
               "@router.get('/a')\n"                                      # 4
               "def a(): ...\n"                                           # 5
               "@ns.router.post('/zz-planted-dotted')\n"                  # 6
               "def b(): ...\n"                                           # 7
               "@app.get(_P)\n"                                           # 8
               "def c(): ...\n"                                           # 9
               "@app.api_route('/zz-planted-api-route')\n"                # 10
               "def d(): ...\n"                                           # 11
               "app.add_api_route('/zz-planted-added', a)\n"              # 12
               "app.include_router(router, prefix='/zz-planted-include')\n"   # 13
               "app.api_route('/zz-planted-call-api-route')(a)\n"          # 14
               "app.websocket('/zz-planted-call-ws')(a)\n"                 # 15
               "app.websocket_route('/zz-planted-call-ws-route')(a)\n"     # 16
               "app.add_api_route('/zz-planted-x', a); "
               "app.add_api_route('/zz-planted-y', a)\n"                   # 17
               "engine.route('/zz-planted-plain-call')\n"                  # 18
               "api = APIRouter()\n"                                       # 19
               "api.get('/zz-planted-verb-call')(a)\n")                    # 20
        am, _ = self._planted({"packages/spine/worker.py": worker,
                               "packages/spine/api/zz.py": api})
        text = am.generate()
        self.assertNotIn("zz-planted", text,
                         "a value the generator could not read reached the map")
        self.assertIn("\n## Could not read\n", text)
        unread = [ln for ln in text.split("\n## Could not read\n", 1)[1].splitlines()
                  if ln.startswith("- `")]
        # B1: the call forms of api_route/websocket/websocket_route (14-16)
        # are listed as their decorator forms are; A9: two on one line are
        # two (17); a plain `.route(` call is not a route shape (18); a verb
        # called on a module-level router outside a decorator is listed (20).
        want = [f"- `packages/spine/api/zz.py:{n}`"
                for n in (3, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 17, 20)]
        want += ["- `packages/spine/worker.py:9`", "- `packages/spine/worker.py:11`"]
        self.assertEqual([ln.split(" — ")[0] for ln in unread], want)
        self.assertIn(f"**{len(want)} shapes**", text)
        # A9: `r = organ(…)` sits AT the top level; its kind must not say
        # otherwise.
        self.assertEqual({ln.split(" — ", 1)[1] for ln in unread[-2:]},
                         {"an `organ()` call that is not a bare top-level "
                          "statement of `beat()`"})

    def test_a_router_the_reader_cannot_resolve_is_listed(self):
        """F8b: a route whose receiver is not a name bound once, at module
        level, to `APIRouter(…)`/`FastAPI(…)` (nor a parameter annotated
        `FastAPI`) is listed by kind, never printed without its prefix; a
        decorator named in the call list is listed, never dropped."""
        api = ("from fastapi import APIRouter, FastAPI\n"                   # 1
               "from .zz_other import imported\n"                           # 2
               "router = APIRouter(prefix='/zz-planted-p')\n"               # 3
               "router.prefix = '/zz-planted-after'\n"                      # 4
               "@router.get('/zz-planted-a')\n"                             # 5
               "def a(): ...\n"                                             # 6
               "made = make_router()\n"                                     # 7
               "@made.get('/zz-planted-factory')\n"                         # 8
               "def b(): ...\n"                                             # 9
               "@imported.get('/zz-planted-imported')\n"                    # 10
               "def c(): ...\n"                                             # 11
               "def build():\n"                                             # 12
               "    local = APIRouter(prefix='/zz-planted-local')\n"        # 13
               "    @local.get('/zz-planted-in-fn')\n"                      # 14
               "    def d(): ...\n"                                         # 15
               "app = FastAPI()\n"                                          # 16
               "@app.add_api_route('/zz-planted-deco')\n"                   # 17
               "def e(): ...\n"                                             # 18
               "@app.mount('/zz-planted-deco-mount')\n"                     # 19
               "def f(): ...\n"                                             # 20
               "@app.include_router(router, prefix='/zz-planted-deco-inc')\n"  # 21
               "def g(): ...\n"                                             # 22
               "again = APIRouter()\n"                                      # 23
               "again = make_other()\n"                                     # 24
               "@again.get('/zz-planted-rebound')\n"                        # 25
               "def h(): ...\n"                                             # 26
               "def mount_it(target: FastAPI):\n"                           # 27
               "    @target.get('/read-on-an-app')\n"                       # 28
               "    def i(): ...\n"                                         # 29
               "twice = APIRouter(prefix='/zz-planted-first')\n"            # 30
               "twice = APIRouter(prefix='/zz-planted-second')\n"           # 31
               "@twice.get('/zz-planted-twice')\n"                          # 32
               "def j(): ...\n"                                             # 33
               "_P2 = '/zz-planted-np'\n"                                   # 34
               "shadowed = APIRouter(prefix=_P2)\n"                         # 35
               "def k(shadowed: FastAPI):\n"                                # 36
               "    @shadowed.get('/zz-planted-s24')\n"                     # 37
               "    def l(): ...\n"                                         # 38
               "def m(app2: FastAPI):\n"                                    # 39
               "    app2 = APIRouter(prefix='/zz-planted-z')\n"             # 40
               "    @app2.get('/zz-planted-rebound-param')\n"               # 41
               "    def n(): ...\n"                                         # 42
               "def o(app3: FastAPI):\n"                                    # 43
               "    def inner():\n"                                         # 44
               "        app3 = APIRouter(prefix='/zz-planted-z2')\n"        # 45
               "        @app3.get('/zz-planted-nested')\n"                  # 46
               "        def p(): ...\n"                                     # 47
               "kw = APIRouter(**{'prefix': '/zz-planted-kw'})\n"           # 48
               "@kw.get('/zz-planted-kw-route')\n"                          # 49
               "def q(): ...\n"                                             # 50
               "inner_r = APIRouter(prefix='/zz-planted-inner')\n"          # 51
               "outer_r = APIRouter(prefix='/zz-planted-outer')\n"          # 52
               "outer_r.include_router(inner_r)\n"                          # 53
               "@inner_r.get('/zz-planted-included')\n"                     # 54
               "def r2(): ...\n"                                            # 55
               "sub = FastAPI()\n"                                          # 56
               "app.mount('/mounted-sub', sub)\n"                           # 57
               "@sub.get('/zz-planted-in-sub')\n"                           # 58
               "def s(): ...\n"                                             # 59
               "imp = APIRouter(prefix='/zz-planted-imp')\n"                # 60
               "from .zz_other import imp\n"                                # 61
               "@imp.get('/zz-planted-imp-route')\n"                        # 62
               "def t(): ...\n"                                             # 63
               "exc = APIRouter(prefix='/zz-planted-exc')\n"                # 64
               "try:\n"                                                     # 65
               "    pass\n"                                                 # 66
               "except Exception as exc:\n"                                 # 67
               "    pass\n"                                                 # 68
               "@exc.get('/zz-planted-exc-route')\n"                        # 69
               "def u(): ...\n"                                             # 70
               "dr = APIRouter(prefix='/zz-planted-def')\n"                 # 71
               "def dr(): ...\n"                                            # 72
               "@dr.get('/zz-planted-def-route')\n"                         # 73
               "def v(): ...\n")                                            # 74
        # a `.prefix` set through a name that is not one of the module's
        # routers: every route of that module is listed
        api2 = ("from fastapi import APIRouter, FastAPI\n"                  # 1
                "al = APIRouter(prefix='/zz-planted-al')\n"                 # 2
                "r2 = al\n"                                                 # 3
                "r2.prefix = '/zz-planted-al2'\n"                           # 4
                "@al.get('/zz-planted-al-route')\n"                         # 5
                "def a(): ...\n"                                            # 6
                "rs = [al]\n"                                               # 7
                "rs[0].prefix = '/zz-planted-sub2'\n"                       # 8
                "def w(app: FastAPI):\n"                                    # 9
                "    app.router.prefix = '/zz-planted-pp'\n"                # 10
                "    @app.get('/zz-planted-param-route')\n"                 # 11
                "    def b(): ...\n")                                       # 12
        am, _ = self._planted({"packages/spine/api/zz.py": api,
                               "packages/spine/api/zz2.py": api2})
        text = am.generate()
        self.assertNotIn("zz-planted", text,
                         "a route was printed without the prefix it may carry")
        self.assertIn("| GET | `/read-on-an-app` | `api/zz.py::target` "
                      "(inside `mount_it`) | `i` |", text)
        unread = [ln.split(" — ")[0] for ln in
                  text.split("\n## Could not read\n", 1)[1].splitlines()
                  if ln.startswith("- `")]
        self.assertEqual(unread, [f"- `packages/spine/api/zz.py:{n}`" for n in
                                  (4, 5, 8, 10, 14, 17, 19, 21, 24, 25)
                                  + (31, 32, 35, 37, 41, 46, 48, 49, 53, 54,
                                     57, 58, 61, 62, 67, 69, 72, 73)]
                         + [f"- `packages/spine/api/zz2.py:{n}`"
                            for n in (4, 5, 8, 10, 11)])

    def test_an_openssl_run_through_a_name_is_seen(self):
        """F9: an argument list headed by a name the module binds to an
        expression holding the literal `"openssl"` is an openssl run, and
        §7 prints its verbs."""
        ssl = ("import shutil, subprocess\n"
               "SSL = shutil.which('openssl') or 'openssl'\n"
               "def f():\n"
               "    subprocess.run([SSL, 'ts', '-query'])\n")
        edges = ("import subprocess\n"
                 "PATH_SSL = '/usr/bin/openssl'\n"
                 "X = {'tool': 'openssl', 'other': 'git'}\n"
                 "def f():\n"
                 "    subprocess.run([PATH_SSL, 'cms', '-sign'])\n"
                 "    subprocess.run([X, 'status'])\n")
        am, _ = self._planted({"packages/spine/proof/zz_ssl.py": ssl,
                               "packages/spine/proof/zz_ssl2.py": edges})
        text = am.generate()
        self.assertIn("| `proof/zz_ssl.py` | — | `openssl ts -query` | — |",
                      text)
        # door 4535 A9: a path literal is openssl; a dict that holds the
        # word beside another is not
        self.assertIn("| `proof/zz_ssl2.py` | — | `openssl cms -sign` | — |",
                      text)

    def test_the_teeth_run_the_generator_unpatched(self):
        """F3c: every function of the generator the teeth run is the tool's
        own code — nothing a spy or a scan needs to see is swapped for a
        test double."""
        swapped = sorted(k for k, v in vars(self.am).items()
                         if isinstance(v, types.FunctionType)
                         and v.__code__.co_filename != str(TOOL))
        self.assertEqual(swapped, [], "the teeth run a patched generator")

    def test_the_generator_calls_no_clock(self):
        """F4b: no clock in `tools/archmap.py` — no import of `datetime`,
        `time`, `calendar` or `zoneinfo`, no name or string naming one, and
        no `.today`/`.now`/`.strftime`-like call or file-time attribute.
        Ceiling: a clock reached through a computed name (`getattr` of a
        joined string) is a door's reading."""
        clocks = {"datetime", "time", "calendar", "zoneinfo"}
        calls = {"today", "now", "utcnow", "strftime", "localtime", "gmtime",
                 "ctime", "asctime", "time_ns", "fromtimestamp", "st_mtime",
                 "st_ctime", "st_atime", "getmtime", "getctime"}
        tree = ast.parse(TOOL.read_text(encoding="utf-8"))
        bad = sorted({n.lineno for n in ast.walk(tree) if
                      (isinstance(n, ast.Import)
                       and any(a.name.split(".")[0] in clocks for a in n.names))
                      or (isinstance(n, ast.ImportFrom)
                          and (n.module or "").split(".")[0] in clocks)
                      or (isinstance(n, ast.Name) and n.id in clocks)
                      or (isinstance(n, ast.Attribute) and n.attr in calls)
                      or (isinstance(n, ast.Constant)
                          and isinstance(n.value, str) and n.value in clocks)})
        self.assertEqual(bad, [], "tools/archmap.py reaches a clock at these "
                                  "lines — the map must record no stamp")

    def test_no_read_or_process_escapes_at_run_time(self):
        """F3 at run time (door 4532 A10; door 4531 A2's residual): a fresh
        interpreter installs `sys.addaudithook` BEFORE it loads the
        generator, then runs `--check`. Every `open` event on a path inside
        the repository must be inside the walk, the tool's own source, the
        empty `packages/__init__` (and their bytecode) or the map; any
        `subprocess.*`, `socket.*` or `os.system`/`exec`/`spawn` event is
        refused. One hook sees every read primitive, the ones the AST
        tooth cannot name included. Ceiling: an `open` outside the
        repository is not judged here (the interpreter's own stdlib reads
        look the same)."""
        probe = (
            "import contextlib, importlib.util, io, json, os, sys\n"
            f"REPO = {str(REPO)!r}\n"
            "EXACT = {'packages/__init__.py', 'tools/archmap.py', "
            "'ARCHITECTURE_MAP.md'}\n"
            "PREFIX = ('packages/spine/', 'db/migrations/', "
            "'packages/__pycache__/__init__.', 'tools/__pycache__/archmap.')\n"
            "BAD = ('subprocess.', 'socket.', 'os.system', 'os.exec', "
            "'os.posix_spawn', 'os.spawn')\n"
            "seen = []\n"
            "def hook(event, args):\n"
            "    if event == 'open' and isinstance(args[0], (str, bytes)):\n"
            "        p = os.path.normpath(os.path.join(REPO, os.fsdecode(args[0])))\n"
            "        rel = p[len(REPO) + 1:]\n"
            "        if p.startswith(REPO + os.sep) and rel not in EXACT "
            "and not rel.startswith(PREFIX):\n"
            "            seen.append(rel)\n"
            "    elif event.startswith(BAD):\n"
            "        seen.append(event)\n"
            "sys.addaudithook(hook)\n"
            "spec = importlib.util.spec_from_file_location("
            "'a', os.path.join(REPO, 'tools', 'archmap.py'))\n"
            "m = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(m)\n"
            "with contextlib.redirect_stdout(io.StringIO()):\n"
            "    m.main(['archmap.py', '--check'])\n"
            "print(json.dumps(sorted(set(seen))))\n")
        out = subprocess.run([sys.executable, "-c", probe], cwd=REPO,
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        self.assertEqual(json.loads(out.stdout), [],
                         "a generation read outside its walk, or started a "
                         "process or a socket, at run time")

    def test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp(self):
        """F4, by the map's own bytes."""
        lines = self.text.splitlines()
        shapes = {
            "an email address": re.compile(r"[\w.%+-]+@[\w-]+\.[\w.-]*[A-Za-z]"),
            "a phone number": re.compile(
                r"555-01\d\d|\+\d{7,15}\b|\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
            "an absolute path": re.compile(
                r"(?<![\w.])/(?:Users|home|private|tmp|var|opt|root|etc)/"
                r"|\b[A-Za-z]:\\"),
        }
        here = (str(REPO), str(pathlib.Path.home()))
        for n, line in enumerate(lines, 1):
            for cls, rx in shapes.items():
                self.assertFalse(bool(rx.search(line)), f"map line {n} carries {cls}")
            self.assertFalse(any(h in line for h in here),
                             f"map line {n} carries this machine's path")
            sym = re.match(r"- `(?:class|def|async def) (\w+)`", line)
            self.assertFalse(sym and sym.group(1).startswith("_"),
                             f"map line {n} lists a private symbol")
        am, _ = self._planted({})
        planted = am.generate()
        stamp = re.compile(r"\d{4}-\d{2}-\d{2}|\b\d{1,2}:\d{2}\b"
                           r"|\b[0-9a-f]{7,40}\b")
        self.assertEqual([n for n, line in enumerate(planted.splitlines(), 1)
                          if stamp.search(line)], [],
                         "the generator prints a date, a time or a sha at these "
                         "lines of a tree that carries none — the map must "
                         "record none, or it fights its own drift test")
        # and the committed map's own header, as before: a stamp the
        # generator makes only for the real tree is caught there too
        self.assertFalse(bool(stamp.search(self.text.split("\n## ", 1)[0])),
                         "the header carries a date, a time or a sha")

    def test_only_the_explorer_is_imported(self):
        """F5: a generation in a fresh interpreter imports no project module
        but the state-model explorer, and no database or web framework."""
        probe = (
            "import importlib.util, json, sys\n"
            f"spec = importlib.util.spec_from_file_location('a', {str(TOOL)!r})\n"
            "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            "m.generate()\n"
            "print(json.dumps(sorted(k for k in sys.modules if k.split('.')[0] "
            "in ('packages', 'psycopg', 'fastapi', 'starlette', 'pydantic'))))\n")
        out = subprocess.run([sys.executable, "-c", probe], cwd=REPO,
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        self.assertEqual(json.loads(out.stdout), [
            "packages", "packages.spine", "packages.spine.statespec",
            "packages.spine.statespec.explore", "packages.spine.statespec.model"])


if __name__ == "__main__":
    unittest.main()
