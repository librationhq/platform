"""A26's narrowed local step (the founder's ruling A26; root's reading in its record): before the landing pull request,
the gate verifies only the test modules a unit's changed paths reach through the import graph (a changed test module
seeds that reach as any changed module does), the changed test modules themselves, and a fixed guard set; CI's full run on the pull request stays the gate of record, and the merge reading is
unchanged. The selection is a pure function of two trees (git's own diff and blobs; nothing from the manifest, the
environment or the network), and it fails closed: whatever it cannot place exactly widens the run to the full oracle,
naming the path and the class.

    python3 -m tools.landing select --clone C --base B --tip T      prints a selection (B..T, both read from C's store)
    python3 -m tools.landing.selection run -                          the runner land.sh's seam calls (the seam on stdin)

The seam file is data: a header binding it to the tree land.sh verifies, then one `module <name>` or `check <row>` per
line. The gate passes the sha256 of the bytes it wrote (`LAND_SELECTION_SHA256`); land.sh reads the file once, before its
web legs run any of the unit's code, refuses bytes that are not the gate's, validates every line against `ENTRY`, and
feeds the runner that in-memory copy on its stdin (`run -`); the runner validates again.
"""
import ast
import json
import re
import subprocess
import sys
import tomllib
from fnmatch import fnmatch

from . import FIX_PLAN, LOG, git, literal_of, refuse, sha256, show_pairs

TESTS = "packages/spine/tests/"
PKG = "packages.spine.tests"
#: The roots an import is resolved under: the repository (the tests' own `sys.path.insert` of `parents[3]`), and the
#: directories the measured inserts name (the tests' own directory, evals/, tools/). Every root's candidate is an edge.
# ponytail: a fixed root list stands in for each module's sys.path changes; a test that inserts another root has imports
# that resolve under none of these, which is the unresolved class, so it widens. Model each insert by AST if that bites.
ROOTS = ("", TESTS, "evals/", "tools/")
#: Third-party import names: packages/spine/pyproject.toml's dependencies, read from the tree, plus the import names
#: their distributions install under another name. Anything else outside the tree and the stdlib is unresolved.
ALIASES = {"psycopg": ("psycopg", "psycopg_binary"), "fastapi": ("fastapi", "starlette", "pydantic"),
           "uvicorn": ("uvicorn",), "procrastinate": ("procrastinate",), "httpx": ("httpx",)}
#: The guard set, by name, as A26's reading lists it: test_fictional_register, test_pii, test_tenancy_guard (with
#: test_tenant_coherence), test_suite_integrity, test_archmap, test_stranger*; then the suites measured to read the paths the engine writes itself
#: (fix_plan.md, session/HANDOFF_LOG.md, the carried evidence and READMEs) — FINAL.md gives the measurement.
GUARD_MODULES = ("test_fictional_register", "test_pii", "test_tenancy_guard", "test_tenant_coherence",
                 "test_suite_integrity", "test_archmap", "test_stranger", "test_stranger_ceremony",
                 "test_stranger_namespace")
READS_ENGINE_PATHS = ("test_capability_ledger", "test_check_record", "test_corpus")
#: The oracle's quick legs, each through its own function or row: GATES' canon-pins, the drift and card guards, and the
#: map's own check. The gate-check rows are read from evals/run_evals.py (GATE_CHECKS less GATE_CHECK_WAIVERS).
QUICK = ("canon-pins", "drift-guard", "card-guard", "archmap-check")
ARCHMAP_CHECK = "python3 tools/archmap.py --check"
#: One seam entry. land.sh holds the same two patterns (scripts/land.sh, the A26 seam); a witness holds them equal.
ENTRY = re.compile(r"^(module packages\.spine\.tests\.test[a-z0-9_]*|check [a-z0-9-]+)$")
HEADER = "a26-selection 1"
#: The code that judges a narrowed run: the runner and the engine (tools/landing/), the oracle's row lists and functions it
#: reads (evals/), and land.sh's directory. A unit that changes any of it widens, so its own copy never judges it locally.
MACHINERY = ("tools/landing/", "evals/", "scripts/")
#: Reach no import names. A test module, or a helper of the tests' own directory in its closure, that carries one is
#: always selected: a dynamic import, exec/eval/compile, runpy, or a string that names Python source or runs it (a
#: `.py` path or pattern, `-m`, a Python `-c`, git's `ls-files`). Reading a file is not a class by itself: every changed
#: path that is not Python widens, `web/` included (a Python suite reads `web/`: doors 7095 and 7096, B2), and the engine's
#: own writes are read by the guard set, which always runs.
# ponytail: shapes, not resolved reach: a test naming any `.py` runs on every narrowed landing, and a Python path built
# with no `.py` string anywhere in the module (a name joined to a computed suffix) is not seen; exact edges if it bites.
# The shapes are read in the tests' own directory only, so a product module's dynamic import is not seen (latent today,
# doors 7095 A5 and 7096 A2): read them over the whole closure if a product loader appears.
NAMED = {"exec": "exec-eval", "eval": "exec-eval", "compile": "exec-eval", "__import__": "dynamic-import",
         "import_module": "dynamic-import"}
ATTR = {"import_module": "dynamic-import", "spec_from_file_location": "dynamic-import", "exec_module": "dynamic-import",
        "load_module": "dynamic-import", "run_path": "runpy", "run_module": "runpy"}
MODULES = {"runpy": "runpy", "importlib": "dynamic-import"}
SOURCE = re.compile(r"\.py$|^-m$|^ls-files$")


def _diff(repo, base, tree) -> list:
    """`git diff --raw -z -M -C` of base against tree: (status, [paths], [modes])."""
    out = git(repo, "diff", "--raw", "-z", "-M", "-C", "--no-abbrev", "--no-ext-diff", base, tree).split("\0")
    recs, i = [], 0
    while i < len(out) - 1:
        head = out[i].split()
        st = head[4][0]
        n = 2 if st in "RC" else 1
        recs.append((st, out[i + 1:i + 1 + n], [m.lstrip(":") for m in head[:2]]))   # raw's first mode carries a colon
        i += 1 + n
    return recs


def _files(repo, rev) -> dict:
    """path -> mode for every blob of rev."""
    out = {}
    for rec in git(repo, "ls-tree", "-r", "-z", "--full-tree", rev).split("\0"):
        if rec:
            meta, rel = rec.split("\t", 1)
            out[rel] = meta.split()[0]
    return out


def _calls(tree) -> set:
    """The reach classes a module's source carries, by shape."""
    found = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in NAMED:
            found.add(NAMED[n.func.id])
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ATTR:
            found.add(ATTR[n.func.attr])
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and SOURCE.search(n.value.strip()):
            found.add("names-python-source")
        elif isinstance(n, (ast.List, ast.Tuple)) and any(isinstance(e, ast.Constant) and e.value == "-c" for e in n.elts) \
                and any(getattr(e, "attr", "") == "executable" or (isinstance(e, ast.Constant) and "python" in str(e.value))
                        for e in n.elts):
            found.add("names-python-source")          # `python -c CODE`; a bare `-c` is another program's flag
        elif isinstance(n, (ast.Import, ast.ImportFrom)) and not getattr(n, "level", 0):
            for a in n.names:
                top = (n.module if isinstance(n, ast.ImportFrom) and n.module else a.name).split(".")[0]
                if top in MODULES:
                    found.add(MODULES[top])
    return found


class Graph:
    """The import graph over the Python files of both trees: a file's edges are the union of its two versions'."""

    def __init__(self, repo, base, tree, third):
        self.repo, self.revs, self.third = repo, (base, tree), third
        self.files = [_files(repo, base), _files(repo, tree)]
        self.py = set(p for f in self.files for p in f if p.endswith(".py"))
        #: every directory of either tree: a dotted name naming one is a namespace package, which loads no file
        self.dirs = {"/".join(p.split("/")[:k]) for f in self.files for p in f for k in range(1, p.count("/") + 1)}
        self.memo, self.unresolved, self.classes = {}, {}, {}
        for rev, f in zip(self.revs, self.files):          # one `git cat-file --batch` per tree, not one per file
            show_pairs(repo, [(rev, p) for p in sorted(f) if p.endswith(".py")])

    def _parse(self, rel):
        trees = []
        for rev, f in zip(self.revs, self.files):
            if rel in f:
                src = show_pairs(self.repo, [(rev, rel)])[0]
                try:
                    trees.append(ast.parse(src or ""))
                except SyntaxError:
                    self.unresolved.setdefault(rel, set()).add("<syntax error>")
        return trees

    def _module(self, dotted):
        """The files a dotted name may load, under every root: its module, and each package __init__ on the way."""
        parts, hits = dotted.split("."), []
        for root in ROOTS:
            for k in range(1, len(parts) + 1):
                stem = root + "/".join(parts[:k])
                hits += [x for x in (stem + ".py", stem + "/__init__.py") if x in self.py]
        return hits

    def _external(self, dotted):
        top = dotted.split(".")[0]
        return top in sys.stdlib_module_names or top in self.third

    def edges(self, rel):
        if rel in self.memo:
            return self.memo[rel]
        out, here = set(), rel.rsplit("/", 1)[0] if "/" in rel else ""
        trees = self._parse(rel)
        for t in trees:
            self.classes.setdefault(rel, set()).update(_calls(t))
            for n in ast.walk(t):
                names = []
                if isinstance(n, ast.Import):
                    names = [(a.name, True) for a in n.names]
                elif isinstance(n, ast.ImportFrom) and n.level:
                    d = here.split("/") if here else []
                    d = d[:len(d) - (n.level - 1)] if n.level > 1 else d
                    base = "/".join(d + (n.module.split(".") if n.module else []))
                    cands = [x for x in (base + ".py", base + "/__init__.py") if x in self.py]
                    cands += [x for a in n.names for x in (f"{base}/{a.name}.py", f"{base}/{a.name}/__init__.py") if x in self.py]
                    if not cands:
                        self.unresolved.setdefault(rel, set()).add("." * n.level + (n.module or ""))
                    out.update(cands)
                    continue
                elif isinstance(n, ast.ImportFrom):
                    names = [(n.module, True)] + [(f"{n.module}.{a.name}", False) for a in n.names]
                for dotted, must in names:
                    hits = self._module(dotted)
                    stem = "/".join(dotted.split("."))
                    full = any(r + stem + ".py" in self.py or r + stem + "/__init__.py" in self.py
                               or r + stem in self.dirs for r in ROOTS)
                    out.update(hits)
                    if must and not full and not self._external(dotted):
                        self.unresolved.setdefault(rel, set()).add(dotted)
        self.memo[rel] = out
        return out

    def chains(self, start):
        """Every file start reaches, each with one shortest chain (a list of files) from start."""
        seen, todo = {start: [start]}, [start]
        while todo:
            nxt = []
            for f in todo:
                for e in sorted(self.edges(f)):
                    if e not in seen:
                        seen[e] = seen[f] + [e]
                        nxt.append(e)
            todo = nxt
        return seen


def third_party(repo, tree) -> set:
    src = show_pairs(repo, [(tree, "packages/spine/pyproject.toml")])[0]
    if src is None:
        return set()
    p = tomllib.loads(src)["project"]
    deps = p.get("dependencies", []) + [d for v in p.get("optional-dependencies", {}).values() for d in v]
    names = {re.split(r"[\[<>=!~ ;]", d, 1)[0].lower().replace("-", "_") for d in deps}
    return {x for n in names for x in ALIASES.get(n, (n,))}


def guard_checks(repo, tree) -> list:
    """The oracle's wired, unwaived gate-check rows, read from the tree's evals/run_evals.py, then the quick legs."""
    src = show_pairs(repo, [(tree, "evals/run_evals.py")])[0]
    if src is None:
        refuse("the merged tree holds no evals/run_evals.py to read the guard set's rows from")
    rows = literal_of(src, "GATE_CHECKS", "evals/run_evals.py")
    waived = literal_of(src, "GATE_CHECK_WAIVERS", "evals/run_evals.py")
    gates = dict(literal_of(src, "GATES", "evals/run_evals.py"))
    if "canon-pins" not in gates:
        refuse("evals/run_evals.py's GATES carries no canon-pins row")
    return [(label, "guard: the oracle's gate-check row") for label, _ in rows if label not in waived] + \
        [(q, "guard: the oracle's quick leg") for q in QUICK]


def compute(repo, base, tree, exempt=frozenset()) -> dict:
    """The selection of tree against base. `exempt`: the paths the engine itself wrote in this pass that the unit's own
    diff does not touch (`exempt_paths`); they neither select nor widen, because the guard set always runs."""
    widen, changed_tests, changed_py, skipped = [], set(), set(), []
    files = _files(repo, tree)
    third = third_party(repo, tree)
    #: a module named like a stdlib or third-party top-level name, under a root an import resolves from, shadows that name
    #: for the runner and for every module it starts (door 7096's A1), so it widens
    shadow = set(sys.stdlib_module_names) | third
    population = sorted(p for p in files if p.startswith(TESTS) and "/" not in p[len(TESTS):]
                        and fnmatch(p[len(TESTS):], "test*.py"))
    if any(p.startswith(TESTS) and p.endswith("/__init__.py") and p.count("/") > TESTS.count("/") for p in files):
        widen.append(("tests-subpackage", TESTS))
    for st, paths, modes in _diff(repo, base, tree):
        if st not in "AMDRC":
            widen += [("unhandled-status-" + st, p) for p in paths]
            continue
        if {"120000", "160000"} & set(modes):
            widen += [("symlink-or-submodule", p) for p in paths]
            continue
        for p in paths:
            if p in exempt:
                skipped.append(p)
            elif not p.endswith(".py"):
                widen.append(("non-python" if not p.startswith("db/migrations/") else "migration", p))
            elif any(p.startswith(r) and p[len(r):].split("/")[0].removesuffix(".py") in shadow for r in ROOTS):
                widen.append(("shadows-a-top-level-name", p))
            elif p.endswith("/__init__.py") or p == "__init__.py":
                widen.append(("package-init", p))
            elif p == "db/apply_harness.py":
                widen.append(("migration-harness", p))
            elif p.startswith(MACHINERY):
                widen.append(("gate-machinery", p))
            elif p in population or (p.startswith(TESTS) and fnmatch(p.rsplit("/", 1)[1], "test*.py")):
                changed_tests.add(p)
            else:
                changed_py.add(p)
    g = Graph(repo, base, tree, third)
    picked, reached = {}, set()
    #: every changed Python module seeds the reach, a changed test module included: a test importing it, directly or
    #: through any helper, is selected (door 7104's B1)
    seeds = changed_py | changed_tests
    for t in population:
        ch = g.chains(t)
        reached.update(ch)
        mod = f"{PKG}.{t[len(TESTS):-3]}"
        hit = sorted(seeds & set(ch), key=lambda x: (len(ch[x]), x))
        if t in changed_tests:
            picked[mod] = "changed test module"
        elif hit:
            picked[mod] = "imports " + " -> ".join(ch[hit[0]])
        else:
            cls = sorted(set().union(*(g.classes.get(f, set()) for f in ch if f == t or f.startswith(TESTS))))
            if cls:
                picked[mod] = "always: " + ", ".join(cls)
        bad = sorted((f, n) for f in ch for n in g.unresolved.get(f, ()))
        widen += [("unresolved-import", f"{f}: {n}") for f, n in bad]
    for p in sorted(seeds - reached):
        widen.append(("outside-graph", p))
    for t in sorted(changed_tests - set(population)):
        widen.append(("outside-population", t))
    for name in GUARD_MODULES + READS_ENGINE_PATHS:
        if f"{TESTS}{name}.py" not in population:
            refuse(f"the guard {name} is not a test module of the merged tree: a guard is never dropped")
        picked[f"{PKG}.{name}"] = "guard: " + ("A26's named guard suites" if name in GUARD_MODULES
                                                else "reads a path the engine writes itself")
    rec = {"a26": 1, "route": "widened" if widen else "narrowed", "widen": sorted(set(widen)),
           "modules": sorted(picked.items()), "checks": guard_checks(repo, tree), "population": len(population)}
    rec["_skipped"] = sorted(skipped)
    return rec


def dumps(rec) -> str:
    """The saved record: every key but the exempted paths (at dry, a placeholder stands for the signing door's report)."""
    return json.dumps({k: v for k, v in rec.items() if not k.startswith("_")}, indent=1, sort_keys=True) + "\n"


def digest(rec) -> str:
    return sha256(dumps(rec))[:16]


def lines(rec) -> list:
    out = [f"A26 selection {digest(rec)}: {rec['route']}, {len(rec['modules'])} of {rec['population']} test modules, "
           f"{len(rec['checks'])} oracle rows"]
    out += [f"  widen {c}: {p}" for c, p in rec["widen"]]
    out += [f"  module {m}  <- {why}" for m, why in rec["modules"]]
    out += [f"  check {n}  <- {why}" for n, why in rec["checks"]]
    out += [f"  exempt {p}  <- written by the engine in this pass" for p in rec.get("_skipped", [])]
    return out


def engine_writes(c) -> set:
    """Every path the engine's own writers put in the landing tree: write.write's two (FIX_PLAN, LOG), and carry.code_lane's
    carried reports and READMEs (`carry.put`'s `wrote`); `one_pass` refuses if `wrote` ever holds a path not named here."""
    from . import carry
    code = carry.lanes(c)["code"]
    paths = {FIX_PLAN, LOG, f"{c.em}/README.md", *(carry.dest(c, rp) for rp in code)}
    if any(rp["kind"] == "door" for rp in code):
        paths.add(f"{c.ed}/README.md")
    return paths


def exempt_paths(c, w) -> set:
    from . import names
    return engine_writes(c) - set(names(w, c.mb, c.tip))


def seam(rec, base, tree) -> str:
    """The file land.sh's seam reads: the header binding it to HEAD and the index tree, then the entries."""
    body = [f"check {n}" for n, _ in rec["checks"]] + [f"module {m}" for m, _ in rec["modules"]]
    text = "\n".join([HEADER, f"base {base}", f"tree {tree}", *body]) + "\n"
    bad = [x for x in body if not ENTRY.match(x)]
    if bad:
        refuse(f"a selection entry is not of the seam's form: {bad[0]!r}")
    return text


def runner(path) -> int:
    """Run a seam's entries in the current tree, one process at a time; GREEN only if every entry ran and passed. `-` reads
    the seam on stdin, as land.sh feeds it the copy it read before its web legs."""
    import importlib.util
    text = (sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()).split("\n")
    entries = [x for x in text[3:] if x]
    if text[:1] != [HEADER] or not entries or any(not ENTRY.match(x) for x in entries):
        print("A26-SELECTION: RED")
        print("  the seam file is not of its form; nothing ran")
        return 1
    spec = importlib.util.spec_from_file_location("a26_run_evals", "evals/run_evals.py")
    r = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r)
    rows = dict(r.GATES + [row for row in r.GATE_CHECKS if row[0] not in r.GATE_CHECK_WAIVERS])
    rows["archmap-check"] = ARCHMAP_CHECK
    ok = True
    for e in entries:
        kind, name = e.split(" ", 1)
        if kind == "check" and name == "drift-guard":
            good = r.run_drift_guard()
        elif kind == "check" and name == "card-guard":
            good = r.run_card_guard()
        elif kind == "check" and name in rows:
            good = r.run_command_list([(name, rows[name])], "a26-check")[0]
        elif kind == "check":
            print(f"• a26-check: {name} names no oracle row: could not run")
            good = False
        else:
            # ponytail: one module at a time, no timeout, the environment's own SPINE_TEST_WORKER; shard if it is slow
            print(f"• a26-module: {name}")
            p = subprocess.run(["python3", "-m", "unittest", name], capture_output=True, text=True)
            good = p.returncode == 0
            print("  ✓ pass" if good else f"  ✗ FAIL (exit {p.returncode})")
            if not good:
                print("    " + "\n    ".join((p.stdout + p.stderr).strip().splitlines()[-15:]))
        ok = ok and bool(good)
    print(f"A26-SELECTION: {'GREEN' if ok else 'RED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:2] != ["run"] or len(sys.argv) != 3:
        sys.exit("usage: python3 -m tools.landing.selection run <seam-file | - for stdin>")
    sys.exit(runner(sys.argv[2]))
