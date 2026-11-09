"""The merged state, after the carry is staged: every check the windows made on it (catalogue §1.H's
merged-state rows, §1.E's seal, §1.I's staged set) — the branch side at the tip's blob or carrying both
sides' patches, the staged set exactly the branch side and the records, no marker left, the sealed set,
the §22 seal, the migrations and their anchors, the map, the stranger contract, the capability ledger.
"""
import ast
import collections
import re
import shutil
import tempfile
from pathlib import Path

from . import WALLED, git, names, refuse, run, show, tree_attr, tree_attr_at
from .checks import MIGRATION
from .merge import ALWAYS, MARKER, RLS, TEST_MIGRATIONS


def stranger(w):
    """The tree's own `check_source` over the merged tree: None when it passes, else its refusal."""
    if not (w / "tools/stranger.py").is_file():
        return None
    p = run(["python3", "-I", "-B", "-c", "import sys, pathlib; sys.path.insert(0, sys.argv[1]); from tools import "
             "stranger; c = stranger.check_source(pathlib.Path(sys.argv[1])); print(len(c['files']))", w])
    return None if p.returncode == 0 else ((p.stderr.strip().splitlines() or ["?"])[-1])


def after(c, w, records) -> dict:
    staged = {x for x in git(w, "diff", "--cached", "--name-only", "--no-renames", "HEAD").split("\n") if x}
    rows = {f["path"]: f for f in c.m["merge"]["file"]}
    theirs, ours = set(names(w, c.mb, c.tip)), set(names(w, c.mb, "HEAD"))
    rk = c.facts.get("rekey")
    side = (theirs - {rk[0]}) | {rk[1]} if rk else theirs
    paths = sorted(theirs)
    tb, hb, mb_, ib = (blobs(w, r, paths) for r in (c.tip, "HEAD", c.mb, ":"))
    deleted = {q for q in theirs if q not in tb}
    both = (theirs & ours) - set(rows)
    if both:
        refuse(f"changed on both sides and declared by no manifest row: {sorted(both)}")
    lfl = {q for q, f in rows.items() if f["strategy"] == "line-for-line"}
    if lfl - (theirs & ours):
        refuse(f"declared line-for-line, but not changed on both sides: {sorted(lfl - (theirs & ours))}")
    kinds = {"tip": [], "clean": [], "resolved": sorted(c.facts["resolved"]), "deleted": sorted(deleted)}
    off_tip = {x for x in git(w, "diff", "--name-only", "--no-renames", c.tip, "--", *paths).split("\n") if x} if paths else set()
    for q in sorted(theirs - set(c.facts["resolved"]) - ({rk[0]} if rk else set())):
        i = ib.get(q)
        if q in deleted:
            if i is not None or (w / q).exists():
                refuse(f"{q}, deleted at the tip, is present")
        elif q in ours:          # declared line-for-line: both sides' patches, line for line, both ways
            if None in (mb_.get(q), hb.get(q), i) or patch(w, hb[q], i) != patch(w, mb_[q], tb[q]) \
                    or patch(w, tb[q], i) != patch(w, mb_[q], hb[q]):
                refuse(f"{q}: the clean merge does not carry both sides' patches line for line")
            kinds["clean"].append(q)
        else:
            if i != tb.get(q):
                refuse(f"{q} in the index is not the tip's blob")
            if q in off_tip:
                refuse(f"{q} on disk is not the tip's blob")
            kinds["tip"].append(q)
    want = side | set(records)
    if staged != want:
        refuse(f"the staged set is not the branch-side files and the records: extra {sorted(staged - want)[:3]}, "
               f"missing {sorted(want - staged)[:3]}")
    if git(w, "diff", "--name-only").strip():
        refuse("the working tree differs from the index after staging")
    for q in sorted(side - deleted):
        t = (w / q).read_text(encoding="utf-8", errors="replace")
        if MARKER.search(t) and not any(MARKER.search(show(w, r, q) or "") for r in ("HEAD", c.tip)):
            refuse(f"a conflict marker is left in {q}")
    sealed = set(tree_attr(w, "tools/session.py", "SEALED"))
    moves = set(c.m["deps"].get("sealed_moves", []))
    if staged & sealed != moves:
        refuse(f"the staged sealed paths are {sorted(staged & sealed)}, not the {sorted(moves)} the manifest admits")
    if "tools/session.py" not in moves and sealed != set(tree_attr_at(w, "HEAD", "tools/session.py", "SEALED")):
        refuse("the merged tree's SEALED is not main's")
    if (w / "evals/check_pins.py").is_file():
        p = run(["python3", "-I", "-B", w / "evals/check_pins.py"], cwd=w)
        if p.returncode:
            refuse("evals/check_pins.py refuses the merged tree")
        if not any(ln.startswith("• §22 seal: ✓ intact") for ln in p.stdout.split("\n")):
            refuse("check_pins.py did not print the §22 seal intact")
    migrations(c, w)
    if (w / "tools/archmap.py").is_file() and run(["python3", "-I", "-B", w / "tools/archmap.py", "--check"], cwd=w).returncode:
        refuse("archmap --check is not byte-equal after regeneration")
    why = stranger(w)
    if why:
        refuse(f"check_source refuses the merged tree: {why[:160]}")
    if "exchange/CAPABILITY_LEDGER.md" in staged:
        ledger(w)
    c.facts["kinds"], c.facts["staged"] = kinds, sorted(staged)
    return kinds


def blobs(w, rev, paths) -> dict:
    """{path: blob id} for `paths` at `rev` (":" is the index), in one git call."""
    if not paths:
        return {}
    if rev == ":":
        out = git(w, "ls-files", "-s", "--", *paths)
        return {ln.split("\t", 1)[1]: ln.split()[1] for ln in out.split("\n") if ln}
    out = git(w, "ls-tree", "-r", rev, "--", *paths)
    return {ln.split("\t", 1)[1]: ln.split()[2] for ln in out.split("\n") if ln}


def patch(w, a, b):
    d = git(w, "diff", "--no-ext-diff", "-U0", a, b).split("\n")
    return (collections.Counter(ln[1:] for ln in d if ln.startswith("+") and not ln.startswith("+++")),
            collections.Counter(ln[1:] for ln in d if ln.startswith("-") and not ln.startswith("---")))


def migrations(c, w):
    migs = sorted(q for q in git(w, "ls-files", "db/migrations").split("\n") if MIGRATION.match(q))
    nums = [int(MIGRATION.match(q).group(1)) for q in migs]
    if nums and nums != list(range(1, len(nums) + 1)):
        refuse("the merged migrations are not contiguous")
    new = [c.facts["rekey"][1]] if c.facts.get("rekey") else c.facts.get("new_migrations", [])
    if new and migs[-1] != new[-1]:
        refuse(f"the last migration is {migs[-1]}, not the unit's {new[-1]}")
    c.facts["last_migration"] = migs[-1] if migs else None
    tm = w / TEST_MIGRATIONS
    if not tm.is_file() or not (w / "packages/spine/tests/sqltext.py").is_file():
        return
    src = tm.read_text(encoding="utf-8")
    p = run(["python3", "-I", "-B", "-c", "import sys, re, importlib.util as u; s = u.spec_from_file_location('q', sys.argv[1]);"
             " m = u.module_from_spec(s); s.loader.exec_module(m); t = [m.strip_comments(open(f).read()) for f in sys.argv[2:]];"
             " print(sum(len(re.findall(r'ENABLE\\s+ALWAYS\\s+TRIGGER', x, re.I)) for x in t),"
             " sum(len(re.findall(r'ENABLE\\s+ROW\\s+LEVEL\\s+SECURITY', x, re.I)) for x in t))",
             w / "packages/spine/tests/sqltext.py", *[w / q for q in migs]])
    if p.returncode:
        refuse(f"the tree's own stripper failed on the merged corpus: {p.stderr.strip()[-160:]}")
    always, rls = map(int, p.stdout.split())
    for rx, name, measured in ((ALWAYS, "ALWAYS", always), (RLS, "ROW LEVEL SECURITY", rls)):
        vals = rx.findall(src)
        if rx is ALWAYS and len(vals) != 1:
            refuse(f"test_migrations.py holds {len(vals)} ALWAYS anchor assertions, not one")
        if vals and int(vals[0]) != measured:
            refuse(f"the {name} anchor: the assertion says {vals[0]}, the tree's own stripper counts {measured}")
    c.facts["always"], c.facts["rls"] = always, rls
    keys = None
    for node in ast.walk(ast.parse(src)):
        tgt = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else None)
        if isinstance(tgt, ast.Name) and tgt.id == "ALLOWED_WEAKENINGS" and isinstance(node.value, ast.Dict):
            keys = [k.value for k in node.value.keys]
    if keys is None:
        refuse("ALLOWED_WEAKENINGS not found")
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        refuse(f"ALLOWED_WEAKENINGS: duplicate keys {dup}")
    if any(MIGRATION.match(q).group(1) not in keys for q in new) and "ALLOWED_WEAKENINGS.get(version, [])" not in src:
        refuse("a new migration has no ALLOWED_WEAKENINGS key, and L6 no longer reads ALLOWED_WEAKENINGS.get(version, [])")


def ledger(w):
    """test_capability_ledger on the merged tree, in a copy of the files the clone's index names, the walled paths
    excluded, whose own git index lists what was copied, for the module's `git ls-files`."""
    with tempfile.TemporaryDirectory() as t:
        for q in git(w, "ls-files").split("\n"):
            if q and not WALLED.search(q):
                (Path(t) / q).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(w / q, Path(t) / q)
        git(t, "init", "-q")
        git(t, "add", "-A", "-f")    # -f: an ignore rule never narrows the copied set
        p = run(["python3", "-m", "unittest", "packages.spine.tests.test_capability_ledger"], cwd=t)
        if p.returncode:
            refuse(f"test_capability_ledger is red on the merged tree: {p.stderr.strip().splitlines()[-1:]}")
