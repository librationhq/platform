#!/usr/bin/env python3
"""tools/archmap.py — the architecture map, generated from the tree (M-3).

Prints `ARCHITECTURE_MAP.md`, the as-built companion of the hand-written
`ARCHITECTURE.md` (THE_MEASURING_SYSTEM §2.5). `packages/spine/tests/
test_archmap.py` regenerates it in memory and refuses when the committed file
differs, so the map cannot go stale without the suite going red.

    python3 tools/archmap.py > ARCHITECTURE_MAP.md    # regenerate
    python3 tools/archmap.py --check                  # exit 1 + first differing line

**WHAT IT READS.** Only `WALK`: `packages/spine/` and `db/migrations/` (the
two docstrings §8 quotes lie inside it), plus `ARCHITECTURE_MAP.md` itself for
`--check`. `_read` is the ONLY door for a read: it resolves the path first, so a
`..` spelling or a symlink that leaves the walk is refused before anything is
opened, and `test_archmap` holds by `ast` that no other read exists. Source is read by
`ast`, NEVER by import: `api/app.py` imports psycopg and FastAPI and mounts the
console build only when one exists on disk, so importing it would make the map
depend on the machine. The one import is the state-model explorer
(`packages.spine.statespec.explore`), stdlib-only by design (D-079); it runs in
under a second at its default bounds, so its counts are measured, never copied.

**WHAT IT PRINTS.** Symbols, names and counts: never a row of data, an
environment value, an absolute path, a commit or a clock. Everything is sorted
or in the source's own order, so the same tree gives the same bytes on every
machine. A route, prefix, mount or organ shape it RECOGNISES and does not read
is listed under `## Could not read` by file:line and kind; a shape it does not
recognise is not seen, and the map's header names which are which.

**WHAT IT REFUSES.** A read outside the walk, or a missing anchor (`beat()`,
the worker's seam section, `proof/verify.py`), raises `Refused`: an ordinary
`Exception`, so inside a test it fails that module and nothing else; `main()`
maps it to exit 2.
"""
from __future__ import annotations

import ast
import enum
import re
import sys
from pathlib import Path

_HOME = Path(__file__).resolve().parents[1]
ROOT = _HOME  # the tree mapped; a witness points it at a planted tree
WALK = ("packages/spine", "db/migrations")
SPINE, TESTS, MIGRATIONS = "packages/spine", "packages/spine/tests", "db/migrations"
MAP = "ARCHITECTURE_MAP.md"
_WALLED = re.compile(r"DOSSIER|(^|/)\.env|(^|/)sheets/|exchange/(founder|sealed)-lane/"
                     r"|crucible/ANSWERS|(^|/)evidence/")

#: §2's laws, counted per migration over its CODE: the file with every `--`
#: comment and every single-quoted literal removed by `_NOISE`, left to right.
#: ponytail: a regex, not a SQL lexer — a `$$` body holding a lone apostrophe
#: outside a comment would mis-strip; a real tokenizer if one ever appears.
_NOISE = re.compile(r"'(?:[^']|'')*'|--[^\n]*")
LAWS = (("CREATE POLICY", r"\bCREATE\s+POLICY\b"),
        ("CREATE TRIGGER", r"\bCREATE\s+TRIGGER\b"),
        ("CHECK (", r"\bCHECK\s*\("),
        ("FORCE ROW LEVEL SECURITY", r"\bFORCE\s+ROW\s+LEVEL\s+SECURITY\b"),
        ("GRANT", r"\bGRANT\b"))
_VERBS = ("get", "post", "put", "patch", "delete", "head", "options")
#: Route registrations this map recognises and does not read — listed. The
#: call list carries the call forms of the decorator names too (bypass door
#: 4532 B1); only `route` stays decorator-only, because `x.route(…)` is this
#: product's own verb (door 4531 A5).
_UNREAD_DECORATORS = ("api_route", "route", "websocket", "websocket_route")
_UNREAD_CALLS = ("add_api_route", "add_route", "add_websocket_route",
                 "api_route", "websocket", "websocket_route")
_SEAM_HEADING = "## WHAT THIS PROCESS MAY NOT INVENT"


class Refused(Exception):
    """The generator will not read this path, or cannot find what it maps."""


def _read(rel: str) -> str:
    """THE ONE DOOR FOR A READ. Resolves first — `..` and symlinks included —
    and refuses anything outside `WALK` (or `MAP` itself, exactly), or walled
    by its spelling or by where it resolves, BEFORE anything is opened."""
    real = (ROOT / rel).resolve()
    ok = (real == ROOT / MAP if rel == MAP
          else any(real.is_relative_to(ROOT / w) for w in WALK))
    if not ok or _WALLED.search(rel) or _WALLED.search(
            real.relative_to(ROOT).as_posix()):
        raise Refused(f"reads only {WALK} (and {MAP} for --check); "
                      f"refused {rel}")
    if not real.is_file():
        raise Refused(f"{rel} is missing")
    return real.read_text(encoding="utf-8")


def _tree(trees: dict, rel: str) -> ast.Module:
    if rel not in trees:
        raise Refused(f"{rel} is missing")
    return trees[rel]


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def _modules() -> list[str]:
    # ponytail: the working tree, not `git ls-files` — an untracked .py under
    # packages/spine/ is mapped too (and reds the drift test until removed).
    return sorted(_rel(p) for p in (ROOT / SPINE).rglob("*.py")
                  if not _rel(p).startswith(TESTS + "/"))


def _parse(rel: str) -> ast.Module:
    return ast.parse(_read(rel), filename=rel)


def _doc(node) -> str | None:
    return ast.get_docstring(node, clean=False)


def _first(doc: str | None) -> str:
    return next((ln.strip() for ln in (doc or "").splitlines() if ln.strip()), "—")


def _cell(s: str) -> str:
    return s.replace("|", "\\|")


def _fenced(text: str) -> list[str]:
    ticks = max([3] + [len(m) + 1 for m in re.findall(r"`{3,}", text)])
    return ["`" * ticks + "text", *text.strip("\n").splitlines(), "`" * ticks]


# ── 1 · the modules ──────────────────────────────────────────────────────────
def modules(trees: dict) -> list[str]:
    body, nsym = [], 0
    for rel in trees:
        tree = trees[rel]
        syms = sorted(
            (n.name, {ast.ClassDef: "class", ast.FunctionDef: "def",
                      ast.AsyncFunctionDef: "async def"}[type(n)], _first(_doc(n)))
            for n in tree.body
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and not n.name.startswith("_"))
        nsym += len(syms)
        body += ["", f"### `{rel}`", "", _first(_doc(tree))]
        body += [""] * bool(syms) + [f"- `{kind} {name}` — {first}"
                                     for name, kind, first in syms]
    tests = sorted(p.name for p in (ROOT / TESTS).glob("*.py"))
    swept = [t for t in tests if t.startswith("test")]
    return [
        "## 1 · The modules — `packages/spine/`", "",
        "*A module is a `*.py` file under `packages/spine/` outside "
        "`packages/spine/tests/`. A public symbol is a top-level `def`, "
        "`async def` or `class` whose name does not start with `_`, sorted by "
        "name. The text after a module or a symbol is its docstring's first "
        "non-blank line (`—` when it has none). Read by `ast.parse`; nothing "
        "here is imported.*", "",
        f"**{len(trees)} modules · {nsym} public symbols**", *body, "",
        "### The tests — `packages/spine/tests/`, by name only", "",
        f"**{len(tests)} files** (`*.py` directly under the directory; "
        f"{len(swept)} match `test*.py`, the glob `evals/statespec_shards.py` "
        "sweeps into the `spine-statespec` shards)", "",
        *[f"- `{t}`" for t in tests], ""]


# ── 2 · the migrations ───────────────────────────────────────────────────────
def migrations() -> list[str]:
    rows, totals = [], [0] * len(LAWS)
    for p in sorted((ROOT / MIGRATIONS).glob("*.sql")):
        code = _NOISE.sub("", _read(_rel(p)))
        n = [len(re.findall(rx, code, re.IGNORECASE)) for _, rx in LAWS]
        totals = [a + b for a, b in zip(totals, n)]
        rows.append(f"| `{p.name}` | " + " | ".join(map(str, n)) + " |")
    regexes = "; ".join(f"`{name}` = `{rx}`" for name, rx in LAWS)
    return [
        "## 2 · The migrations — `db/migrations/`", "",
        "*Each count is `len(re.findall(REGEX, code, re.IGNORECASE))` over the "
        "file's code: the file with every `--` comment and every single-quoted "
        f"literal removed by `{_NOISE.pattern}`, left to right. The regexes: "
        f"{regexes}.*", "",
        f"**{len(rows)} migrations**", "",
        "| Migration | " + " | ".join(n for n, _ in LAWS) + " |",
        "|---|" + "---:|" * len(LAWS), *rows,
        "| **Total** | " + " | ".join(f"**{t}**" for t in totals) + " |", ""]


# ── 3 · the state model ──────────────────────────────────────────────────────
def state_model() -> list[str]:
    if str(_HOME) not in sys.path:
        sys.path.insert(0, str(_HOME))
    from packages.spine.statespec import explore as ex, model
    r = ex.explore()
    axes = sorted((k, v) for k, v in vars(model).items()
                  if isinstance(v, type) and issubclass(v, enum.Enum)
                  and v.__module__ == model.__name__)
    fams: dict[str, list[str]] = {}
    for lit in sorted(model.CLOSED_LITERALS):
        fams.setdefault(lit.split(".")[0], []).append(lit.split(".", 1)[1])
    proposed = sorted(e for es in model.PROPOSED_LITERALS.values() for e in es)
    return [
        "## 3 · The state model — `packages/spine/statespec/`", "",
        "*Measured by running `explore.explore()` at its own defaults (1 "
        "audience, 1 notice, commutation checked) — the one import this "
        "generator makes. The axes are the `enum.Enum` classes `model.py` "
        "declares, sorted by name, each member in the model's own order; the "
        "closed literals are `model.CLOSED_LITERALS`, sorted, by family.*", "",
        f"**{r.states} reachable states · {r.edges} transitions · "
        f"{len(r.fired)} actions** · {sum(1 for k in r.fired.values() if k == 0)}"
        f" never fired · {len(r.invariant_violations)} invariant violations · "
        f"{len(r.commutation_violations)} commutation violations", "",
        "### The axes", "",
        *[f"- `{k}`: " + " · ".join(f"`{m.value}`" for m in v) for k, v in axes],
        "", f"### The closed literals — {len(model.CLOSED_LITERALS)}", "",
        *[f"- `{f}.` " + " · ".join(f"`{x}`" for x in xs)
          for f, xs in sorted(fams.items())],
        "", "**Proposed literals:** "
        + (" · ".join(f"`{e}`" for e in proposed) or "none"), ""]


# ── 4 · the routes ───────────────────────────────────────────────────────────
def _literal(node) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(
        node.value, str) else None


def _binds(n) -> list[str]:
    """The names node `n` binds: an assignment's (or `for`/`with`/walrus)
    target, an import, a `def` or `class`, an `except … as`."""
    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
        return [n.id]
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        return [(a.asname or a.name).split(".")[0] for a in n.names]
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [n.name]
    return [n.name] if isinstance(n, ast.ExceptHandler) and n.name else []


def routes(trees: dict, unread: list) -> list[str]:
    rows, mounts = [], []
    for rel in trees:
        tree, prefix, blind, built, apps = trees[rel], {}, set(), set(), set()
        blind_all = False  # a `.prefix` set through a name that is no router here
        for n in tree.body:  # NAME[: T] = APIRouter(prefix="…") / FastAPI(…)
            v = getattr(n, "value", None)
            callee = isinstance(v, ast.Call) and (
                getattr(v.func, "id", None) or getattr(v.func, "attr", ""))
            if (isinstance(n, (ast.Assign, ast.AnnAssign))
                    and callee in ("APIRouter", "FastAPI")):
                kw = {k.arg: k.value for k in v.keywords}
                # a name's FIRST construction; any later binding is listed below
                targets = [t for t in (n.targets if isinstance(n, ast.Assign)
                                       else [n.target])
                           if getattr(t, "id", "") not in prefix]
                names = [getattr(t, "id", "") for t in targets]
                built.update(id(t) for t in targets)
                if None in kw:  # `**` keywords may carry any prefix
                    unread.append((rel, n.lineno, "a router built with `**` "
                                                  "keywords"))
                    blind.update(names)
                elif "prefix" in kw and _literal(kw["prefix"]) is None:
                    unread.append((rel, n.lineno, "a router's `prefix=` that is "
                                                  "not a literal"))
                    blind.update(names)
                for name in names:
                    prefix[name] = _literal(kw.get("prefix")) or ""
                    if callee == "FastAPI":
                        apps.add(name)
        decorators = {id(d) for n in ast.walk(tree) if isinstance(
            n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            for d in n.decorator_list}
        for n in ast.walk(tree):  # a router changed after its construction
            for name in [] if id(n) in built else _binds(n):
                if name in prefix:
                    unread.append((rel, n.lineno, "a router's name bound again "
                                                  "after its construction"))
                    blind.add(name)
            if (isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)
                    and n.attr == "prefix"):
                unread.append((rel, n.lineno, "a `prefix` set after construction"))
                base = n.value
                while isinstance(base, ast.Attribute):
                    base = base.value
                if getattr(base, "id", None) in prefix:
                    blind.add(base.id)
                else:  # an alias, a subscript, a parameter: any router may be it
                    blind_all = True
            elif (isinstance(n, ast.Call) and id(n) not in decorators
                  and isinstance(n.func, ast.Attribute)):
                if (n.func.attr == "include_router"
                        and getattr(n.func.value, "id", None) not in apps):
                    blind.update(getattr(a, "id", "") for a in n.args[:1])
                elif n.func.attr == "mount":
                    blind.update(getattr(a, "id", "") for a in n.args[1:2]
                                 + [k.value for k in n.keywords if k.arg == "app"])

        decos: set = set()  # decorator Calls: judged as decorators, once

        def visit(node, inside: str | None, params: dict) -> None:
            for c in ast.iter_child_nodes(node):
                if (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                        and id(c) not in decos):
                    attr = c.func.attr
                    if attr in _UNREAD_CALLS:
                        unread.append((rel, c.lineno, f"a route registered by `{attr}`"))
                    elif (attr in _VERBS and isinstance(c.func.value, ast.Name)
                          and c.func.value.id in prefix):
                        unread.append((rel, c.lineno, "a route verb called on a "
                                                      "router outside a decorator"))
                    elif (attr == "include_router"
                          and getattr(c.func.value, "id", None) not in apps):
                        unread.append((rel, c.lineno, "an `include_router` on a "
                                       "receiver that is not a module-level "
                                       "`FastAPI(…)`"))
                    elif attr == "include_router" and any(
                            k.arg == "prefix" for k in c.keywords):
                        unread.append((rel, c.lineno, "an `include_router` with a "
                                                      "`prefix=`"))
                    elif attr == "mount":
                        at = _literal(c.args[0]) if c.args else None
                        if at is None:
                            unread.append((rel, c.lineno, "a mount whose path is "
                                                          "not a literal"))
                        else:
                            mounts.append(f"- `{at}` — `{rel.removeprefix(SPINE + '/')}`"
                                          + (f" (inside `{inside}`)" if inside else ""))
                        if any(getattr(a, "id", None) in prefix for a in c.args[1:2]
                               + [k.value for k in c.keywords if k.arg == "app"]):
                            unread.append((rel, c.lineno, "a router or app of this "
                                                          "module mounted as a sub-app"))
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    decos.update(id(d) for d in c.decorator_list)
                    for d in c.decorator_list:
                        if not (isinstance(d, ast.Call)
                                and isinstance(d.func, ast.Attribute)):
                            continue
                        verb = d.func.attr
                        if verb in _UNREAD_DECORATORS + _UNREAD_CALLS:
                            unread.append((rel, d.lineno,
                                           f"a route registered by `{verb}`"))
                            continue
                        if verb in ("mount", "include_router"):
                            unread.append((rel, d.lineno,
                                           f"`{verb}` used as a decorator"))
                            continue
                        if verb not in _VERBS:
                            continue
                        if not isinstance(d.func.value, ast.Name):
                            unread.append((rel, d.lineno, "a route decorator on a "
                                                          "receiver that is not a bare name"))
                            continue
                        path = _literal(d.args[0]) if d.args else None
                        recv = d.func.value.id
                        if path is None:
                            unread.append((rel, d.lineno, "a route path that is "
                                                          "not a literal"))
                        elif blind_all or (recv in blind and recv not in params):
                            unread.append((rel, d.lineno, "a route on a router whose "
                                                          "prefix could not be read"))
                        elif not (params.get(recv) or (recv in prefix
                                                       and recv not in params)):
                            unread.append((rel, d.lineno, "a route on a receiver not "
                                           "bound at module level to `APIRouter(…)` "
                                           "or `FastAPI(…)`"))
                        else:
                            where = f"`{rel.removeprefix(SPINE + '/')}::{recv}`" + (
                                f" (inside `{inside}`)" if inside else "")
                            rows.append((("" if recv in params else prefix[recv])
                                         + path, verb.upper(), where, c.name))
                    # a `FastAPI` parameter is an app only if nothing in its
                    # function (nested functions included) re-binds it and it
                    # is no module router's name (doors 4535 A5, 4536 A5); a
                    # local re-binding of a module router's name is listed by
                    # the walk above
                    a, here = c.args, {x for m in ast.walk(c) if m is not c
                                       for x in _binds(m)}
                    visit(c, c.name, {**params, **{
                        p.arg: p.arg not in here and p.arg not in prefix
                        and "FastAPI" in (getattr(p.annotation, "id", None),
                                          getattr(p.annotation, "attr", None))
                        for p in a.posonlyargs + a.args + a.kwonlyargs
                        + [x for x in (a.vararg, a.kwarg) if x]}})
                else:
                    visit(c, inside, params)
        visit(tree, None, {})
    rows.sort()
    by: dict[str, int] = {}
    for *_, where, _h in rows:
        by[where] = by.get(where, 0) + 1
    return [
        "## 4 · The routes", "",
        "*Read by `ast` over the route decorators — `@<receiver>.<verb>(\"<path>\")` "
        "on any function in `packages/spine/` — never by importing the app: "
        "`api/app.py` imports psycopg and FastAPI and registers its SPA "
        "catch-all only when a console build exists on disk, so an import "
        "would make this list depend on the machine. A receiver bound once at "
        "module level to `APIRouter(prefix=…)` has its literal prefix "
        "prepended; a parameter annotated `FastAPI` is an app, with none; "
        "`include_router` is read as prefix-free. The shapes the "
        "header names as listed go under *Could not read*; a shape this reader "
        "does not recognise is not seen at all (the header says which are "
        "which). Sorted by path, then method.*", "",
        f"**{len(rows)} routes** — " + " · ".join(
            f"{w} {k}" for w, k in sorted(by.items())), "",
        "| Method | Path | Router | Handler |", "|---|---|---|---|",
        *[f"| {v} | `{_cell(p)}` | {w} | `{h}` |" for p, v, w, h in rows], "",
        f"**Mounts — {len(mounts)}**", "", *sorted(mounts), ""]


# ── 5 · the organs ───────────────────────────────────────────────────────────
def _beat(trees: dict) -> ast.FunctionDef:
    beat = next((n for n in _tree(trees, f"{SPINE}/worker.py").body
                 if isinstance(n, ast.FunctionDef) and n.name == "beat"), None)
    if beat is None:
        raise Refused("worker.py has no top-level `beat()`")
    return beat


def organs(trees: dict, unread: list) -> list[str]:
    rows, worker, beat = [], f"{SPINE}/worker.py", _beat(trees)
    top = [st.value for st in beat.body if isinstance(st, ast.Expr)
           and isinstance(st.value, ast.Call)
           and getattr(st.value.func, "id", "") == "organ"]
    unread += [(worker, n.lineno, "an `organ()` call that is not a bare "
                                  "top-level statement of `beat()`")
               for n in ast.walk(beat) if isinstance(n, ast.Call)
               and getattr(n.func, "id", "") == "organ" and n not in top]
    for c in top:
        a = c.args + [None] * (4 - len(c.args))
        for k in c.keywords:
            if k.arg in ("name", "fn", "seam", "seam_name"):
                a[("name", "fn", "seam", "seam_name").index(k.arg)] = k.value
        name, words = _literal(a[0]), _literal(a[3]) if a[3] is not None else ""
        if name is None or a[1] is None or words is None:
            unread.append((worker, c.lineno, "an `organ()` call whose name or "
                                             "seam words are not literals"))
            continue
        fn = a[1].body if isinstance(a[1], ast.Lambda) else a[1]
        runs = ast.unparse(fn.func if isinstance(fn, ast.Call) else fn)
        rows.append(f"| {len(rows) + 1} | `{name}` | `{_cell(runs)}` | "
                    + (f"`{_cell(ast.unparse(a[2]))}` | {_cell(words)} |"
                       if a[2] is not None else "— | — |"))
    return [
        "## 5 · The organs — `packages/spine/worker.py`", "",
        "*The `organ(name, fn, seam, seam_name)` calls in `beat()`, in the "
        "order the beat runs them (the order is the law, so it is kept, not "
        "sorted). An organ whose seam argument is `None` reports "
        "`unconfigured` and drives nothing; the last column is the seam in "
        "`beat`'s own words.*", "",
        f"**{len(rows)} organs**", "",
        "| # | Organ | Runs | Seam | The seam, as `beat` names it |",
        "|---|---|---|---|---|", *rows, ""]


# ── 6 · the wires and seams ──────────────────────────────────────────────────
def seams(trees: dict) -> list[str]:
    doc = _doc(_tree(trees, f"{SPINE}/worker.py")) or ""
    at = doc.find(_SEAM_HEADING)
    if at < 0:
        raise Refused(f"worker.py's docstring lost `{_SEAM_HEADING}`")
    nxt = doc.find("\n## ", at + 1)
    wires = []
    for rel in trees:
        for cls in (n for n in ast.walk(trees[rel]) if isinstance(n, ast.ClassDef)):
            for n in cls.body:
                t = getattr(n, "target", None) or (n.targets[0] if isinstance(
                    n, ast.Assign) and len(n.targets) == 1 else None)
                if getattr(t, "id", "") == "wire":
                    wires.append(f"- `{rel}::{cls.name}` — `{ast.unparse(n)}`")
    named = [f"- `{rel}` — {_first(_doc(trees[rel]))}" for rel in trees
             if re.search(r"\b(seams?|adapter|stub\w*)\b",
                          _first(_doc(trees[rel])), re.IGNORECASE)]
    return [
        "## 6 · The wires and seams — in their own words", "",
        "*Nothing here is classified by this generator: each seam is quoted as "
        "the code declares itself.*", "",
        "### The worker's declaration of its injected seams", "",
        f"*`packages/spine/worker.py`'s module docstring, its `{_SEAM_HEADING}` "
        "section, whole:*", "",
        *_fenced(doc[at:nxt if nxt > 0 else None]), "",
        "### Which wire answers — the `wire` declarations (ruling 71)", "",
        "*Every class in a module of §1 that declares or assigns an attribute "
        "named `wire`, as its source reads. A seam without one is refused "
        "before any row moves (`notify/send.py::_declared_wires`).*", "",
        f"**{len(wires)} declarations**", "", *sorted(wires), "",
        "### Modules whose docstring's first line names a seam, an adapter or "
        "a stub", "", f"**{len(named)} modules**", "", *named, ""]


# ── 7 · the proof store's chain ──────────────────────────────────────────────
def _openssl(expr) -> bool:
    """An expression names openssl when it holds a string literal and every
    one is `"openssl"` or a path ending `/openssl`."""
    words = [c.value for c in ast.walk(expr)
             if isinstance(c, ast.Constant) and isinstance(c.value, str)]
    return bool(words) and all(w == "openssl" or w.endswith("/openssl")
                               for w in words)


def chain(trees: dict) -> list[str]:
    rows = []
    for rel in (r for r in trees if r.startswith((f"{SPINE}/store/", f"{SPINE}/proof/"))):
        tree = trees[rel]
        docs = {id(n.body[0].value) for n in ast.walk(tree)
                if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef,
                                  ast.AsyncFunctionDef)) and _doc(n) is not None}
        hashes, ssl, tables = set(), set(), set()
        # an openssl run: an argument list headed by the literal "openssl", or
        # by a name this module binds at its top level to an expression whose
        # every string literal is an openssl literal (`proof/tsa.py`'s
        # `OPENSSL`; doors 4531 A1, 4535 A9)
        via = {t.id for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
               and n.value is not None and _openssl(n.value)
               for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
               if isinstance(t, ast.Name)}
        for n in ast.walk(tree):
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                    and n.value.id == "hashlib"):
                hashes.add(n.attr)
            elif (isinstance(n, (ast.List, ast.Tuple)) and n.elts
                  and (getattr(n.elts[0], "value", None) == "openssl"
                       or getattr(n.elts[0], "id", None) in via)):
                ssl.add(" ".join(["openssl"] + [str(getattr(e, "value", "…"))
                                                for e in n.elts[1:3]]))
            elif (isinstance(n, ast.Constant) and isinstance(n.value, str)
                  and id(n) not in docs):
                tables.update(re.findall(r"\bspine\.[a-z_]+\b", n.value))
        cols = [", ".join(f"`{x}`" for x in sorted(s)) or "—"
                for s in (hashes, ssl, tables)]
        rows.append(f"| `{rel.removeprefix(SPINE + '/')}` | " + " | ".join(cols) + " |")
    vdoc = _doc(_tree(trees, f"{SPINE}/proof/verify.py")) or ""
    layers = [f"`({m[0]}) {m[1]}`" for m in
              re.findall(r"(?m)^\s*\(([a-z]′?)\)\s+([A-Z][A-Z-]+)\b", vdoc)]
    return [
        "## 7 · The proof store's chain — by names only", "",
        "*The modules under `packages/spine/store/` and `packages/spine/proof/`: "
        "the `hashlib` constructors each calls, the `openssl` verbs it runs, "
        "and the `spine.*` tables its non-docstring strings (its SQL) name. An "
        "openssl run is an argument list whose first element is the literal "
        "`\"openssl\"`, or a name the module binds at its top level to an "
        "expression that holds a string literal and whose every string "
        "literal is `\"openssl\"` or a path ending `/openssl`; it is printed "
        "as `openssl` and the next two words. NOT SEEN by that rule: a path "
        "literal written in the list itself, a name imported from another "
        "module or bound inside a function, and a first element built any "
        "other way (a call, a lookup, an f-string).*", "",
        "| Module | hashlib | openssl | Tables its SQL names |",
        "|---|---|---|---|", *rows, "",
        f"**The verifier's layers** (`proof/verify.py`'s docstring, in its own "
        f"order): {' · '.join(layers) or 'none found'}", "",
        "**The files that docstring names:** " + (" · ".join(
            f"`{p}`" for p in sorted(set(re.findall(r"`([\w/.-]+\.py)`", vdoc))))
            or "none"), ""]


# ── 8 · the exclusions the code names about itself ───────────────────────────
def exclusions() -> list[str]:
    out = [
        "## 8 · The exclusions the code names about itself", "",
        "*The honest account `START_HERE.md` points at instead of any banner: "
        "the module docstrings of `packages/spine/tests/test_walk_join.py` and "
        "`packages/spine/walk.py`, quoted whole.*", ""]
    for rel in (f"{TESTS}/test_walk_join.py", f"{SPINE}/walk.py"):
        out += [f"### `{rel}`", "", *_fenced(_doc(_parse(rel)) or "—"), ""]
    return out


def generate() -> str:
    trees = {rel: _parse(rel) for rel in _modules()}
    head = [
        "# ARCHITECTURE MAP — the platform as built, generated from the tree", "",
        "*GENERATED by `python3 tools/archmap.py` — never edit it by hand; "
        "regenerate with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`. "
        "Checked by `packages/spine/tests/test_archmap.py`, which regenerates "
        "it in memory and refuses when this file differs.*", "",
        "*The as-built COMPANION of `ARCHITECTURE.md`, the hand-written spec. "
        "It never replaces it: the spec says what the design is, this map says "
        "what the tree holds.*", "",
        "*It records no commit and no date: a generated file that changed with "
        "every commit would fight its own drift test. The tree it describes is "
        "the tree it is committed in. It reads only `packages/spine/` and "
        "`db/migrations/`, and prints symbols, names and counts only.*", "",
        "*What sections 4 and 5 READ: a route as a decorator "
        "`@<name>.<verb>(\"<literal path>\")` with the verb one of "
        + ", ".join(f"`{v}`" for v in _VERBS) + " on a receiver that is "
        "either a name bound once, at module level, to `APIRouter(…)` or "
        "`FastAPI(…)` and never bound again (its literal `prefix=` "
        "prepended), or a parameter annotated `FastAPI` (an app: no prefix) "
        "that its function does not re-bind, that no nested function "
        "shadows, and that does not share a module-level router's name; a "
        "mount as `.mount(\"<literal path>\", …)`; an organ as a bare "
        "top-level `organ(\"<literal name>\", …)` statement of `beat()`. "
        "What `## Could not read`, at the end, LISTS by file:line and kind, "
        "never its value: a `prefix=` or path that is not a literal, and a "
        "router built with `**` keywords; an assignment to any `.prefix`; a "
        "router's name bound again after its construction, by an assignment, "
        "an import, a `def` or `class`, or an `except … as`; an "
        "`include_router` on a receiver that is not a module-level "
        "`FastAPI(…)`; a router or app of the module mounted as a sub-app — "
        "with every route on each router so changed, and every route of the "
        "module when a `.prefix` is set through a name that is not one of its "
        "routers (an alias, a subscript, a parameter); a verb decorator on "
        "any other receiver (a router built by a factory, bound inside a "
        "function, imported or passed in) or on a dotted one; the decorators "
        + ", ".join(f"`{d}`" for d in _UNREAD_DECORATORS)
        + ", and a decorator named as one of the calls, `mount` or "
        "`include_router`; the calls " + ", ".join(f"`{c}`" for c in _UNREAD_CALLS)
        + "; a verb called on a module-level router outside a decorator; an "
        "`include_router` with a `prefix=`; a mount whose path is not a "
        "literal; any other `organ()` call in `beat()`. So a router built by "
        "a factory or given a prefix after construction is NOT SEEN as a "
        "router: its routes are listed, never printed without the prefix. A "
        "shape on neither list is NOT SEEN at all, absent from sections 4 and "
        "5 and from that list alike: an aliased verb; a `getattr`; a prefix "
        "given by `setattr`; a router given its routes another way; a "
        "router's name re-bound by a `match` capture; and the routes, in "
        "their own module, of a router whose `.prefix` another module "
        "assigns, that another module includes into a router, or that "
        "another module mounts. `none` there means only that nothing on the "
        "second list was found. Section 7 counts an openssl run by the rule, "
        "and the edges, its own paragraph states.*", ""]
    unread: list = []
    parts = [head, modules(trees), migrations(), state_model(),
             routes(trees, unread), organs(trees, unread), seams(trees),
             chain(trees), exclusions()]
    shapes = sorted(unread)  # by occurrence: two on one line are two
    parts.append([
        "## Could not read", "",
        f"**{len(shapes)} shapes**", "",
        *([f"- `{rel}:{line}` — {kind}" for rel, line, kind in shapes] or ["none"]),
        ""])
    return "\n".join(line for part in parts for line in part).rstrip("\n") + "\n"


def main(argv: list[str]) -> int:
    try:
        text = generate()
        old = _read(MAP) if argv[1:] == ["--check"] and (ROOT / MAP).is_file() else ""
    except Refused as exc:
        print(f"archmap: refused — {exc}", file=sys.stderr)
        return 2
    if argv[1:] == ["--check"]:
        if old == text:
            print(f"archmap: {MAP} is byte-equal to regeneration")
            return 0
        a, b = old.splitlines(), text.splitlines()
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        print(f"archmap: {MAP} differs from regeneration at line {i + 1}\n"
              f"  committed: {a[i] if i < len(a) else '<end of file>'}\n"
              f"  generated: {b[i] if i < len(b) else '<end of file>'}\n"
              f"regenerate: python3 tools/archmap.py > {MAP}")
        return 1
    if argv[1:]:
        print(__doc__)
        return 2
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
