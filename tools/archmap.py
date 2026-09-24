#!/usr/bin/env python3
"""tools/archmap.py — the architecture map, generated from the tree (M-3).

Prints `ARCHITECTURE_MAP.md`, the as-built companion of the hand-written
`ARCHITECTURE.md` (THE_MEASURING_SYSTEM §2.5). `packages/spine/tests/
test_archmap.py` regenerates it in memory and refuses when the committed file
differs, so the map cannot go stale without the suite going red.

    python3 tools/archmap.py > ARCHITECTURE_MAP.md    # regenerate
    python3 tools/archmap.py --check                  # exit 1 + first differing line

**WHAT IT READS.** Only `WALK`: `packages/spine/` and `db/migrations/`. Every
file read goes through `_read`, which refuses anything else. Source is read by
`ast`, NEVER by import: `api/app.py` imports psycopg and FastAPI and mounts the
console build only when one exists on disk, so importing it would make the map
depend on the machine. The one import is the state-model explorer
(`packages.spine.statespec.explore`), stdlib-only by design (D-079); it runs in
under a second at its default bounds, so its counts are measured, never copied.

**WHAT IT PRINTS.** Symbols, names and counts: never a row of data, an
environment value, an absolute path, a commit or a clock. Everything is sorted
or in the source's own order, so the same tree gives the same bytes on every
machine.
"""
from __future__ import annotations

import ast
import enum
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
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
_UNREAD_ROUTES = ("api_route", "route", "websocket", "websocket_route",
                  "add_api_route", "add_route", "add_websocket_route")
_SEAM_HEADING = "## WHAT THIS PROCESS MAY NOT INVENT"


def _read(rel: str) -> str:
    if not rel.startswith(tuple(w + "/" for w in WALK)) or _WALLED.search(rel):
        raise PermissionError(f"archmap walks only {WALK}; refused {rel}")
    return (ROOT / rel).read_text(encoding="utf-8")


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
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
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
def routes(trees: dict) -> list[str]:
    rows, mounts = [], []
    for rel in trees:
        tree, prefix = trees[rel], {}
        for n in tree.body:  # NAME = APIRouter(prefix="…") / FastAPI(…)
            if (isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                    and getattr(n.value.func, "id", "") in ("APIRouter", "FastAPI")):
                kw = {k.arg: k.value for k in n.value.keywords}
                for t in n.targets:
                    prefix[getattr(t, "id", "")] = getattr(kw.get("prefix"), "value", "")

        def visit(node, inside: str | None) -> None:
            for c in ast.iter_child_nodes(node):
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute):
                    attr = c.func.attr
                    if attr in _UNREAD_ROUTES or (
                            attr == "include_router"
                            and any(k.arg == "prefix" for k in c.keywords)):
                        raise SystemExit(f"archmap: {rel}:{c.lineno} registers "
                                         f"a route by `{attr}`, a shape this "
                                         "map cannot read; teach routes() first")
                    if attr == "mount" and c.args:
                        at = getattr(c.args[0], "value", None) or ast.unparse(c.args[0])
                        mounts.append(f"- `{at}` — `{rel.removeprefix(SPINE + '/')}`"
                                      + (f" (inside `{inside}`)" if inside else ""))
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for d in c.decorator_list:
                        if (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                                and d.func.attr in _VERBS
                                and isinstance(d.func.value, ast.Name)):
                            recv = d.func.value.id
                            path = getattr(d.args[0], "value", None) if d.args else None
                            if not isinstance(path, str):
                                raise SystemExit(f"archmap: {rel}:{d.lineno} "
                                                 "route path is not a literal")
                            where = f"`{rel.removeprefix(SPINE + '/')}::{recv}`" + (
                                f" (inside `{inside}`)" if inside else "")
                            rows.append((prefix.get(recv, "") + path,
                                         d.func.attr.upper(), where, c.name))
                    visit(c, c.name)
                else:
                    visit(c, inside)
        visit(tree, None)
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
        "would make this list depend on the machine. A receiver bound at "
        "module level to `APIRouter(prefix=…)` has its prefix prepended; "
        "`include_router` is read as prefix-free and a `prefix=` there is "
        "refused, as is any other registration shape. Sorted by path, then "
        "method.*", "",
        f"**{len(rows)} routes** — " + " · ".join(
            f"{w} {k}" for w, k in sorted(by.items())), "",
        "| Method | Path | Router | Handler |", "|---|---|---|---|",
        *[f"| {v} | `{_cell(p)}` | {w} | `{h}` |" for p, v, w, h in rows], "",
        f"**Mounts — {len(mounts)}**", "", *sorted(mounts), ""]


# ── 5 · the organs ───────────────────────────────────────────────────────────
def _beat(trees: dict) -> ast.FunctionDef:
    return next(n for n in trees[f"{SPINE}/worker.py"].body
                if isinstance(n, ast.FunctionDef) and n.name == "beat")


def organs(trees: dict) -> list[str]:
    rows = []
    for st in _beat(trees).body:
        c = getattr(st, "value", None)
        if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "organ":
            a = c.args + [None] * (4 - len(c.args))
            fn = a[1].body if isinstance(a[1], ast.Lambda) else a[1]
            runs = ast.unparse(fn.func if isinstance(fn, ast.Call) else fn)
            rows.append(f"| {len(rows) + 1} | `{a[0].value}` | `{_cell(runs)}` | "
                        + (f"`{_cell(ast.unparse(a[2]))}` | {_cell(a[3].value)} |"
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
    doc = _doc(trees[f"{SPINE}/worker.py"]) or ""
    at = doc.find(_SEAM_HEADING)
    if at < 0:
        raise SystemExit(f"archmap: worker.py's docstring lost `{_SEAM_HEADING}`")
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
def chain(trees: dict) -> list[str]:
    rows = []
    for rel in (r for r in trees if r.startswith((f"{SPINE}/store/", f"{SPINE}/proof/"))):
        tree = trees[rel]
        docs = {id(n.body[0].value) for n in ast.walk(tree)
                if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef,
                                  ast.AsyncFunctionDef)) and _doc(n) is not None}
        hashes, ssl, tables = set(), set(), set()
        for n in ast.walk(tree):
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                    and n.value.id == "hashlib"):
                hashes.add(n.attr)
            elif (isinstance(n, (ast.List, ast.Tuple)) and n.elts
                  and getattr(n.elts[0], "value", None) == "openssl"):
                ssl.add(" ".join(str(getattr(e, "value", "…")) for e in n.elts[:3]))
            elif (isinstance(n, ast.Constant) and isinstance(n.value, str)
                  and id(n) not in docs):
                tables.update(re.findall(r"\bspine\.[a-z_]+\b", n.value))
        cols = [", ".join(f"`{x}`" for x in sorted(s)) or "—"
                for s in (hashes, ssl, tables)]
        rows.append(f"| `{rel.removeprefix(SPINE + '/')}` | " + " | ".join(cols) + " |")
    vdoc = _doc(trees[f"{SPINE}/proof/verify.py"]) or ""
    layers = [f"`({m[0]}) {m[1]}`" for m in
              re.findall(r"(?m)^\s*\(([a-z]′?)\)\s+([A-Z][A-Z-]+)\b", vdoc)]
    return [
        "## 7 · The proof store's chain — by names only", "",
        "*The modules under `packages/spine/store/` and `packages/spine/proof/`: "
        "the `hashlib` constructors each calls, the `openssl` verbs it runs "
        "(the first three words of each argument list), and the `spine.*` "
        "tables its non-docstring strings (its SQL) name.*", "",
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
        "`db/migrations/`, and prints symbols, names and counts only.*", ""]
    parts = [head, modules(trees), migrations(), state_model(), routes(trees),
             organs(trees), seams(trees), chain(trees), exclusions()]
    return "\n".join(line for part in parts for line in part).rstrip("\n") + "\n"


def main(argv: list[str]) -> int:
    text = generate()
    if argv[1:] == ["--check"]:
        path = ROOT / MAP
        old = path.read_text(encoding="utf-8") if path.is_file() else ""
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
