"""The merge, the nine resolution strategies of the catalogue's §2, and every check
the windows made on the merged state (catalogue §1.H and §1.E).

Each conflicted file is resolved by the ONE strategy its manifest row names; each
strategy asserts what it keeps and drops and refuses any other shape. Nothing is
resolved by hand and nothing is resolved by a typed literal outside a `bespoke`
file, whose pinned hunks and output sha the doors read.
"""
import ast
import collections
import json
import re
import shutil
import tempfile
from pathlib import Path

from . import REGISTER, WALLED, git, names, refuse, run, sha256, show, tree_attr
from .checks import MIGRATION

HUNK = re.compile(r"^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", re.S | re.M)
MARKER = re.compile(r"^(<<<<<<<|=======|>>>>>>>)( |$)", re.M)
ALWAYS = re.compile(r'r"ENABLE\\s\+ALWAYS\\s\+TRIGGER", s,\s*re\.IGNORECASE\)\)\s*for s in stripped\), (\d+),')
RLS = re.compile(r'r"ENABLE\\s\+ROW\\s\+LEVEL\\s\+SECURITY", s,\s*re\.IGNORECASE\)\) for s in stripped\), (\d+),')
ALWAYS_HEAD = re.compile(r' *self\.assertEqual\(\n *sum\(len\(re\.findall\(r"ENABLE\\s\+ALWAYS\\s\+TRIGGER", s, '
                         r're\.IGNORECASE\)\)\n *for s in stripped\), \d+,\n')
COUNT_LINE = re.compile(r"^(\*\*\d[\d,]* [^*]+\*\*|\| \*\*Total\*\* \|)")
MIG_ROW = re.compile(r"^\| `\d{4}_[^`]+\.sql` \|")
TEST_MIGRATIONS = "packages/spine/tests/test_migrations.py"


def hunks(text, path):
    hs = list(HUNK.finditer(text))
    if any(re.search(r"^\|\|\|\|\|\|\| ", h.group(1), re.M) for h in hs):
        refuse(f"{path} has a diff3 base section; the merge must use merge-style markers")
    if MARKER.search(HUNK.sub("", text)):
        refuse(f"{path} has a marker outside a well-formed hunk")
    return hs


def digits(line):
    return re.sub(r"\d[\d,]*", "#", line)


# ---- the strategies: (ctx, work tree, path, conflicted text or None) -> one sentence -------------
def register_append(c, w, p, t):
    rb, rh, rt = show(w, c.mb, p) or "", show(w, "HEAD", p) or "", show(w, c.tip, p) or ""
    if not rt.startswith(rb):
        refuse(f"{p}: the merge base's file is not a byte-prefix of the tip's (the unit only appends)")
    if not c.pred and not rh.startswith(rb):
        refuse(f"{p}: the merge base's file is not a byte-prefix of main's")
    x = rt[len(rb):]
    if t is not None:
        hs = hunks(t, p)
        if len(hs) != 1 or t[hs[0].end():]:
            refuse(f"{p} has {len(hs)} hunks, or text after its hunk")
        if t[:hs[0].start()] + hs[0].group(1) != rh:
            refuse(f"{p}: the hunk's main side, after the merged prefix, is not main's file: it would drop a line")
        th = hs[0].group(2)
        if not (x.endswith(th) and set(x[:len(x) - len(th)]) <= {"\n"}):
            refuse(f"{p}: the hunk's tip side is not the tip's addition over the merge base")
    elif (w / p).read_text(encoding="utf-8") != rh + x:
        refuse(f"{p} merged clean, but not to main's file whole then the tip's addition byte for byte")
    res = rh + x
    if p == REGISTER:
        heads = [ln for ln in x.split("\n") if ln.startswith("## ")]
        if any(res.split("\n").count(h) != 1 for h in heads):
            refuse("the unit's register headings do not stand once each in the merged register")
        entry = next((h for h in heads if re.match(r"^## \d+", h)), None)
        if not entry:
            refuse("the tip's register addition carries no entry heading")
        c.facts["entry_heading"] = entry[3:]
        res += (f"\n*Landing note, generated at landing (ruling 286): the entry directly above, headed "
                f"\"{entry[3:].split(' — ')[0]}\", lands as entry {c.facts['entry']}.*\n")
    (w / p).write_text(res, encoding="utf-8")
    c.facts.setdefault("appended", {})[p] = (x.count("\n"), len(x.encode()))
    return (f"main's file whole, then the unit's {x.count(chr(10)):,} lines over `{c.mb[:9]}` whole, "
            f"no line dropped" + ("; a generated landing note numbers the entry" if p == REGISTER else ""))


def regenerate_map(c, w, p, t):
    sides = [(h.group(1), h.group(2)) for h in hunks(t, p)] if t is not None else []
    if t is not None:
        (w / p).write_text(HUNK.sub(lambda h: h.group(1), t), encoding="utf-8")
    g = run(["python3", "-I", "-B", w / "tools/archmap.py"], cwd=w)
    if g.returncode:
        refuse(f"tools/archmap.py exited {g.returncode}: {g.stderr.strip()[:160]}")
    (w / p).write_text(g.stdout, encoding="utf-8")
    have = set(g.stdout.split("\n"))
    norm_have = {digits(ln) for ln in have}
    for i, (o, th) in enumerate(sides, 1):
        for ln in (o + th).split("\n"):
            if ln and ln not in have and not COUNT_LINE.match(ln) and digits(ln) not in norm_have:
                refuse(f"map hunk {i} drops a line that is neither a count line nor a re-counted row: {ln[:70]!r}")
            moved = c.facts.get("rekey") and Path(c.facts["rekey"][0]).name in ln      # a re-keyed file's own row
            if MIG_ROW.match(ln) and ln not in have and not moved:
                refuse(f"map hunk {i} loses a migration row: {ln[:70]!r}")
    mb = set((show(w, c.mb, p) or "").split("\n"))
    added = [ln for ln in (show(w, c.tip, p) or "").split("\n") if ln and ln not in mb and not COUNT_LINE.match(ln)]
    lost = [ln for ln in added if digits(ln) not in norm_have]
    if lost:
        refuse(f"a row the tip added to the map is not in the regenerated map: {lost[0][:70]!r}")
    return f"main's side, then regenerated by the tree's own `tools/archmap.py`; {len(added)} row(s) the unit added kept"


def always_anchor(c, w, p, t, f):
    if f["mode"] == "unmoved":
        if t is not None:
            refuse(f"{p} conflicts, and its anchor mode is unmoved")
        return "merged clean; the ALWAYS anchor does not move"
    joins, out = list(f.get("joins", [])), []
    for h in hunks(t, p):
        o, th = h.group(1), h.group(2)
        if ALWAYS.search(o + th):
            if f["mode"] == "literal":
                ol = o.splitlines(True)
                k = next((j for j, ln in enumerate(ol) if ln.strip().startswith("self.assertEqual(")), None)
                if k is None or not ALWAYS_HEAD.fullmatch("".join(ol[k:])):
                    refuse(f"{p}: the anchor hunk would drop more than main's one ALWAYS assertEqual head")
                if len(ALWAYS_HEAD.findall(th)) != 1:
                    refuse(f"{p}: the unit's side of the anchor hunk does not carry exactly one ALWAYS head")
                out.append("".join(ol[:k]) + th)
            else:   # delta: main's value plus the unit's own move, ALWAYS and RLS alike
                new = th
                for rx in (ALWAYS, RLS):
                    vb, vt, vh = (val(rx, show(w, r, p)) for r in (c.mb, c.tip, "HEAD"))
                    if None not in (vb, vt, vh) and rx.search(th):
                        new = rx.sub(lambda m: m.group(0).replace(m.group(1), str(vh + vt - vb)), new)
                out.append(new)
        else:
            if not joins:
                refuse(f"{p}: a non-anchor hunk has no join declared in the manifest")
            out.append(o + joins.pop(0) + th)
    if joins:
        refuse(f"{p}: the manifest declares {len(joins)} join(s) more than the file's hunks")
    it = iter(out)
    (w / p).write_text(HUNK.sub(lambda h: next(it), t), encoding="utf-8")
    return ("both sides whole, main's first, over one ENABLE ALWAYS assertion carrying the count measured on the "
            "merged corpus" if f["mode"] == "literal" else "both sides whole, the anchors moved by the unit's delta over main's")


def val(rx, text):
    m = rx.findall(text or "")
    return int(m[0]) if len(m) == 1 else None


def function_block(c, w, p, t):
    def piece(h):
        o, th = h.group(1), h.group(2)
        return o + ("\n\n" if o.startswith("def ") and th.startswith("def ") else "") + th
    res = HUNK.sub(piece, t)
    try:
        tree = ast.parse(res)
    except SyntaxError as e:
        refuse(f"{p}: the joined blocks do not parse: {e.msg} at line {e.lineno}")
    top = collections.Counter(n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
    for h in hunks(t, p):
        for name in re.findall(r"^def (\w+)", h.group(1) + h.group(2), re.M):
            if top[name] != 1:
                refuse(f"{p}: {name} is defined {top[name]} times at top level, not once")
    (w / p).write_text(res, encoding="utf-8")
    return "both sides' whole top-level blocks, main's first, each defined once"


def contract(c, w, p, t, f):
    mb, hd, tp = (json.loads(show(w, r, p) or "{}") for r in (c.mb, "HEAD", c.tip))
    if t is not None:
        def pick(h):
            o, th, out = h.group(1).splitlines(True), h.group(2).splitlines(True), []
            if len(o) != len(th):
                refuse(f"{p}: a hunk's two sides are not line for line")
            for lo, lt in zip(o, th):
                ko, kt = re.match(r'\s*"([^"]+)":', lo), re.match(r'\s*"([^"]+)":', lt)
                if not (ko and kt and ko.group(1) == kt.group(1)):
                    if lo != lt:
                        refuse(f"{p}: a hunk's lines do not pair key for key")
                    out.append(lo)
                    continue
                k = ko.group(1)
                out.append(lt if tp.get("files", {}).get(k) != mb.get("files", {}).get(k) else lo)
            return "".join(out)
        (w / p).write_text(HUNK.sub(pick, t), encoding="utf-8")
    got = json.loads((w / p).read_text(encoding="utf-8"))
    for k in (set(mb) | set(hd) | set(tp)) - {"files"}:
        if (tp.get(k) != mb.get(k) or got.get(k) != hd.get(k)):
            refuse(f"{p}: the contract's {k} is moved by the tip or is not main's")
    for k in set(mb["files"]) | set(hd["files"]) | set(tp["files"]):
        a, h, x = mb["files"].get(k), hd["files"].get(k), tp["files"].get(k)
        if h != a and x != a and h != x:
            refuse(f"{p}: {k} is moved by both sides to different digests")
        want = x if x != a else h
        if got["files"].get(k) != want and k not in f.get("rebind", []):
            refuse(f"{p}: {k} is not taken from the side that moved it")
    if f["mode"] == "rebind":
        if stranger(w) is None:
            refuse(f"{p}: check_source passes before the re-binding, so there is nothing to re-bind")
        text = (w / p).read_text(encoding="utf-8")
        for k in f["rebind"]:
            new = run(["python3", "-I", "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); from packages.spine."
                       "tests import stranger_capture as s; print(s.digest(open(sys.argv[2], 'rb').read()))",
                       w, w / k]).stdout.strip()
            text = re.sub(rf'("{re.escape(k)}":\s*")[^"]*(")', lambda m: m.group(1) + new + m.group(2), text)
        (w / p).write_text(text, encoding="utf-8")
    return {"clean": "merged clean, key by key from the side that moved it",
            "lines": "line by line from the side that moved each binding",
            "rebind": f"re-bound for {', '.join(f.get('rebind', []))} by the tree's own digest"}[f["mode"]]


def migration_rekey(c, w, p, t):
    old = MIGRATION.match(p).group(1)
    last = max(int(MIGRATION.match(q).group(1)) for q in git(w, "ls-tree", "-r", "--name-only", "HEAD",
                                                               "db/migrations").split("\n") if MIGRATION.match(q))
    new = f"db/migrations/{last + 1:04d}{p[len('db/migrations/') + 4:]}"
    body = show(w, c.tip, p)
    generated = {f["path"] for f in c.m["merge"]["file"] if f["strategy"] == "regenerate-map"}
    for q in sorted(set(names(w, c.mb, c.tip)) - generated - {p}):
        if re.search(rf'(?<!\d){old}_|"{old}"|probe_{old}', show(w, c.tip, q) or ""):
            refuse(f"{q} names migration {old} by number; a re-key that rewrites references is the maker's, on the branch")
    git(w, "rm", "-q", "--cached", "--", p)
    (w / p).unlink()
    (w / new).write_text(body, encoding="utf-8")
    git(w, "add", "--", new)
    c.facts["rekey"] = (p, new)
    return f"re-keyed to `{new}`, the next free number, bytes unchanged"


def bespoke(c, w, p, t, f):
    pin = json.loads((Path(c.m["_path"]).parent / Path(f["pinned"]).name).read_text(encoding="utf-8"))
    hs = hunks(t, p)
    if [(h.group(1), h.group(2)) for h in hs] != [(x["ours"], x["theirs"]) for x in pin["hunks"]]:
        refuse(f"{p}'s conflict hunks are not the {len(pin['hunks'])} the pinned file names, side for side")
    it = iter(x["out"] for x in pin["hunks"])
    res = HUNK.sub(lambda h: next(it), t)
    if sha256(res) != pin["result_sha256"]:
        refuse(f"the pinned resolution wrote {p} at {sha256(res)[:16]}, not the pinned {pin['result_sha256'][:16]}")
    (w / p).write_text(res, encoding="utf-8")
    return f"{len(hs)} hunk(s) by the pinned resolution, its output at sha256 `{pin['result_sha256'][:16]}`"


# ---- the merge ------------------------------------------------------------------------------------
def merge(c, w) -> None:
    rows = {f["path"]: f for f in c.m["merge"]["file"]}
    if c.pred:
        p = run(["git", "-C", w, "-c", "merge.conflictStyle=merge", "merge-tree", "--write-tree", "--name-only",
                 "--no-messages", f"--merge-base={c.pred}", "HEAD", c.tip])
        out = p.stdout.split("\n")
        if not re.fullmatch(r"[0-9a-f]{40}", out[0]):
            refuse("git merge-tree printed no tree")
        conflicted = sorted({x for x in out[1:] if x})
    else:
        p = run(["git", "-C", w, "-c", "merge.conflictStyle=merge", "merge", "--no-ff", "--no-commit", c.tip])
        conflicted = sorted(x for x in git(w, "diff", "--name-only", "--diff-filter=U").split("\n") if x)
    if p.returncode != (1 if conflicted else 0):
        refuse(f"the merge exited {p.returncode} with {len(conflicted)} conflicted file(s)")
    must = {q for q, f in rows.items() if f["strategy"] not in ("line-for-line", "migration-rekey") and not f.get("clean_ok")}
    may = {q for q, f in rows.items() if f.get("clean_ok")}
    if not must <= set(conflicted) <= must | may:
        refuse(f"the conflicted set is {conflicted}, not the manifest's {sorted(must)} (with {sorted(may)} admitted clean)")
    if c.pred:
        git(w, "read-tree", "-m", "-u", "HEAD", out[0])
    c.facts["entry"] = c.facts.get("entry")
    c.facts["resolved"] = {}
    # the register first (its note needs the number); the map last (it is generated from the resolved tree)
    for q in sorted(rows, key=lambda q: (q != REGISTER, rows[q]["strategy"] == "regenerate-map")):
        f = rows[q]
        if f["strategy"] == "line-for-line":
            continue
        t = (w / q).read_text(encoding="utf-8") if q in conflicted else None
        if t is not None and f.get("hunks") is not None and len(HUNK.findall(t)) != f["hunks"]:
            refuse(f"{q} has {len(HUNK.findall(t))} conflict hunks, not {f['hunks']}")
        s = f["strategy"]
        if t is None and s in ("function-block", "bespoke"):
            refuse(f"{q} merged clean, and its strategy {s} resolves a conflict")
        say = {"register-append": lambda: register_append(c, w, q, t), "regenerate-map": lambda: regenerate_map(c, w, q, t),
               "always-anchor": lambda: always_anchor(c, w, q, t, f), "function-block": lambda: function_block(c, w, q, t),
               "contract": lambda: contract(c, w, q, t, f), "migration-rekey": lambda: migration_rekey(c, w, q, t),
               "bespoke": lambda: bespoke(c, w, q, t, f)}[s]()
        c.facts["resolved"][q] = say
        if s != "migration-rekey":
            git(w, "add", "--", q)
        c.say(f"{q}: {say}")
    if not c.pred:
        git(w, "merge", "--quit")
    if (w / ".git" / "MERGE_HEAD").exists():
        refuse("the merge did not quit")


# ---- the merged state, after the carry is staged ----------------------------------------------------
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
    paths = sorted(theirs | ours & theirs)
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
    want = (side - deleted) | deleted | set(records)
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
    if "tools/session.py" not in moves and sealed != set(tree_attr_head(w)):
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


def tree_attr_head(w):
    from .checks import tree_attr_at
    return tree_attr_at(w, "HEAD", "tools/session.py", "SEALED")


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
    """test_capability_ledger on the merged tree, in a checkout-index copy with the walled paths excluded."""
    with tempfile.TemporaryDirectory() as t:
        for q in git(w, "ls-files").split("\n"):
            if q and not WALLED.search(q):
                (Path(t) / q).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(w / q, Path(t) / q)
        p = run(["python3", "-m", "unittest", "packages.spine.tests.test_capability_ledger"], cwd=t)
        if p.returncode:
            refuse(f"test_capability_ledger is red on the merged tree: {p.stderr.strip().splitlines()[-1:]}")
