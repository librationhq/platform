"""The carry proof: whether a signing door's reading of a unit's package on one main (M1) holds on a later main (M2).

`python3 -m tools.landing carry … --signed DIR --signed-main M1` dries the unit on M2 and proves, or refuses:

- the signed side is what the door read: the folder's texts hash to the `PACKAGE` line the manifest's signing door
  quotes, that report ends SAFE, and the tip, the manifest digest, the base and the date are read from those hashed
  texts (the folder's DRY-STAMP.json must agree with them, and is never read alone);
- (a) the tip and the manifest digest are the signed ones, and M1 is a first-parent ancestor of M2, or M2 itself when
  the signed date is earlier than today's;
- (b) the texts: the engine regenerates the signed texts on M1 itself, from M2's dry with every main-dependent input
  read on M1, and requires them byte-equal to the signed folder; each text that differs between the two packages is
  attributed to the generated fields whose swap changes it, and a difference the regeneration does not reproduce
  refuses, class HAND; when M1 is M2, the date is the only input the regeneration and M2's dry do not share;
- (c) the paths every landing between M1 and M2 changed, read NUL-separated, classed against the unit's paths, its
  test modules, the shared test inputs, its static import closure and the every-landing paths; (d) the engine;
  (e) the hazards. Any class found is an OVERLAP: the same checker reads the unit again. The test modules that list
  the tree are named in the proof, and those CI's oracle runs are delegated to its run on the landing's pull request.

The proof is a JSON file over its inputs and its verdict, never over a text that prints its digest: the digest is
printed only in the real landing message, which is outside the PACKAGE digest (`texts.message`), so no circle.
`run` and `gate` accept a carried signature only by recomputing the proof (`recheck`) and finding it byte-equal.
"""
import ast
import copy
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

from . import FIX_PLAN, LOG, REGISTER, WALLED, Refused, git, last_line, read_file, refuse, run, sha256, show, show_many
from . import carry, checks, facts, texts, write
from .manifest import HEX40, digest

DIR, FILE, SIGNED = "carry", "PROOF.json", "signed"
#: The texts a dry writes and the PACKAGE digest covers (`texts.generate`, plus the wrapped banner).
TEXT = re.compile(r"land-msg\.txt|banner\.txt|banner-wrapped\.txt|log-entry\.txt|README-doors\.md|README-makers\.md"
                  r"|README-records-\d+-(?:door|reviewer|maker)s\.md")
#: The paths nearly every landing touches, judged by the manifest's merge rows and modes, not as the unit's own.
EVERY = (REGISTER, FIX_PLAN, LOG, "tools/landing/CATALOGUE_MAP.md", "ARCHITECTURE_MAP.md", "tools/stranger_sources.json")
CONTRACT = "tools/stranger_sources.json"
ENGINE = re.compile(r"^tools/landing/|^evals/check_landing\.py$|^scripts/land\.sh$")
TESTMOD = re.compile(r"(^|/)test[^/]*\.py$|\.test\.tsx?$")       # the witness list's own shapes (facts.witnesses)
#: How the tree's test modules list the tree: git's listings, any glob (glob, rglob, Path.glob, import.meta.glob), and
#: the directory reads of os and pathlib and node.
# ponytail: a source match; a walk made by a module the test loads (importlib, a helper, a script it runs) is not seen
WALKS = re.compile(r"ls-files|ls-tree|glob\(|os\.walk\(|scandir\(|iterdir\(|listdir\(|readdir(?:Sync)?\(")
#: The test modules CI's oracle runs: evals/statespec_shards.py discovers `test*.py` in packages/spine/tests, unrecursed.
CI_RUNS = re.compile(r"^packages/spine/tests/test[^/]*\.py$")
#: Who decides a walker on the new main (.github/workflows/ai-code-gates.yml runs evals/run_evals.py on every pull
#: request to main; tools/landing/gate.py `check_runs` and `gate` require each workflow job's check run completed
#: with success on the pull request's head).
DELEGATED = ("CI's oracle runs each delegated test module on the landing's pull request, merged with main, and the gate "
             "refuses unless the check run of each job of the pull-request workflows completed with success on the pull "
             "request's head")
RULINGS = re.compile(r"^exchange/(?:.*/)?RULINGS[^/]*\.md$")
SHARDS = "evals/statespec_shards.py"
#: Languages the import closure does not read: a landing changing one under the unit's top directory fails closed.
UNREAD = {".ts": "ts", ".tsx": "ts", ".js": "ts", ".jsx": "ts", ".mjs": "ts", ".cjs": "ts", ".sql": "sql", ".sh": "sh"}
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def package(t: dict) -> str:
    from .__main__ import package_digest
    return package_digest(t)


# ---- reading paths, NUL-separated --------------------------------------------------------------------
def nul(out: str) -> list:
    return [p for p in out.split("\0") if p]


def clean(paths, where) -> list:
    for p in paths:
        if CONTROL.search(p):
            refuse(f"{where} holds a path with a control character ({p!r}): no carry is proven over it")
    return paths


def status_pairs(out: str) -> list:
    """`--name-status -z` output (no renames) as (status, path) pairs."""
    xs = nul(out)
    return list(zip(xs[0::2], xs[1::2]))


def landed(d, m1, m2) -> list:
    """(status, path) for the net change M1..M2 and every path any first-parent commit of M1..M2 names."""
    net = status_pairs(git(d, "diff", "-z", "--name-status", "--no-renames", m1, m2))
    per = status_pairs(git(d, "log", "-z", "--first-parent", "--diff-merges=first-parent", "--format=", "--name-status",
                           "--no-renames", f"{m1}..{m2}"))
    pairs = sorted(set(net + per))
    clean([p for _, p in pairs], "the landings between the two mains")
    return pairs


def tree(d, rev) -> list:
    return clean(nul(git(d, "ls-tree", "-r", "-z", "--name-only", rev)), f"the tree at {rev[:9]}")


# ---- the static import closure (ast) ----------------------------------------------------------------
def imports(src: str, rel: str, files: set) -> set:
    """The repository files a Python source's static imports name: `import a.b`, `from a.b import c`, relative forms,
    and a bare name beside the importing file (a test module that puts its own directory on sys.path)."""
    # ponytail: static imports only; importlib, __import__, subprocess calls and file reads are not seen
    try:
        nodes = ast.walk(ast.parse(src))
    except SyntaxError:
        return set()
    here = Path(rel).parent
    out = set()

    def mod(parts, base):
        for i in range(1, len(parts) + 1):
            stem = base.joinpath(*parts[:i]).as_posix()
            for cand in (f"{stem}/__init__.py", f"{stem}.py"):
                if cand in files:
                    out.add(cand)
    for n in nodes:
        if isinstance(n, ast.Import):
            for a in n.names:
                for base in (Path(""), here):
                    mod(a.name.split("."), base)
        elif isinstance(n, ast.ImportFrom):
            parts = n.module.split(".") if n.module else []
            if n.level:
                if n.level - 1 > len(here.parts):
                    continue
                bases = [Path(*here.parts[:len(here.parts) - (n.level - 1)])]
            else:
                bases = [Path(""), here]
            for base in bases:
                mod(parts, base)
                for a in n.names:
                    mod(parts + [a.name], base)
    return out


def closure(d, m2, tip, starts, unit, files) -> set:
    seen, todo = set(), [p for p in starts if p.endswith(".py")]
    while todo:
        p = todo.pop()
        if p in seen or WALLED.search(p):
            continue
        seen.add(p)
        src = show(d, tip if p in unit else m2, p) or ""
        todo += sorted(imports(src, p, files) - seen)
    return seen


# ---- the signed side ------------------------------------------------------------------------------
def signed_texts(folder: Path) -> dict:
    if not folder.is_dir():
        refuse(f"no signed package folder: {folder}")
    t = {p.name: read_file(p) for p in sorted(folder.iterdir()) if p.is_file() and TEXT.fullmatch(p.name)}
    if "land-msg.txt" not in t or "banner.txt" not in t or "README-makers.md" not in t:
        refuse(f"{folder} holds no dry's texts (land-msg.txt, banner.txt and README-makers.md at least)")
    return t


def one(rx, text, what) -> str:
    hits = re.findall(rx, text, re.M)
    if len(hits) != 1:
        refuse(f"the signed texts state {what} {len(hits)} times, not once")
    return hits[0]


def authenticate(c, folder: Path, m1: str, m2: str) -> dict:
    """The signed side, from its hashed texts: its package against the signing door's PACKAGE line, the tip, the
    manifest digest, the base and the date read from those texts; M1 resolved, its prefix, first-parent ancestry; M1
    equal to M2 only with a signed date earlier than today's."""
    t1 = signed_texts(folder)
    pkg1 = package(t1)
    sd = c.m["records"].get("signing_door")
    if not sd:
        refuse("carry needs [records].signing_door: the report that signed the package on the earlier main")
    rep = read_file(c.hand_file(sd["path"]))
    if last_line(rep) != "SAFE":
        refuse(f"the signing door's report does not end SAFE: {sd['path']}")
    if not re.search(rf"^\W*PACKAGE {pkg1}\b", rep, re.M):
        refuse(f"the signed folder's texts hash to PACKAGE {pkg1}, and the signing door's report quotes no such line")
    s = {"tip": one(r"What changes\. `[^`\n]+` at ([0-9a-f]{40}) is ", t1["land-msg.txt"], "a tip"),
         "manifest": one(r"^\*\*The unit's manifest\.\*\* .*?`([0-9a-f]{64})`", t1["README-makers.md"], "a manifest digest"),
         "base9": one(r"This landing's base is main at ([0-9a-f]{9})\.", t1["land-msg.txt"], "a base"),
         "date": one(r"^\*\*⟢ (\d{4}-\d{2}-\d{2}) · ", t1["banner.txt"], "a date"),
         "package": pkg1, "texts": t1, "report": sd["path"]}
    st_path = folder / "DRY-STAMP.json"
    if not st_path.is_file():
        refuse(f"the signed folder holds no DRY-STAMP.json: {folder}")
    st = json.loads(read_file(st_path))
    if (st.get("package"), st.get("tip"), st.get("manifest"), str(st.get("base"))[:9], st.get("date")) != \
            (pkg1, s["tip"], s["manifest"], s["base9"], s["date"]) or st.get("base") != m1:
        refuse("the signed folder's DRY-STAMP.json names another package, tip, manifest, base or date than its hashed "
               "texts and --signed-main")
    # git's reads redirected: an object store, a replace ref or a graft could make any commit look like an ancestor
    redirect = sorted(k for k in os.environ if k in ("GIT_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                                                     "GIT_REPLACE_REF_BASE", "GIT_GRAFT_FILE", "GIT_INDEX_FILE"))
    if git(c.clone, "for-each-ref", "--count=1", "refs/replace/").strip():
        redirect.append("a replace ref in the clone")
    if Path(git(c.clone, "rev-parse", "--path-format=absolute", "--git-common-dir").strip(), "info/grafts").exists():
        redirect.append("a grafts file in the clone")
    if redirect:
        refuse(f"git's reads could be redirected ({', '.join(redirect)}): no carry is proven over them")
    if not HEX40.match(m1 or ""):
        refuse(f"--signed-main is not 40 hex: {m1}")
    if run(["git", "-C", c.clone, "cat-file", "-e", f"{m1}^{{commit}}"]).returncode:
        refuse(f"the signed main {m1[:9]} is not in this clone")
    if m1[:9] != s["base9"]:
        refuse(f"the signed texts' base is {s['base9']}, not --signed-main {m1[:9]}")
    if m1 == m2 and s["date"] >= c.today:            # on one main only an earlier date carries (`regenerate`)
        refuse("the signed main is this main: nothing to carry, the signing report quotes this package or it does not")
    if m1 not in git(c.clone, "rev-list", "--first-parent", m2).split():
        refuse(f"the signed main {m1[:9]} is not a first-parent ancestor of main at {m2[:9]}")
    # (a) no carry for a moved head or a moved manifest
    if s["tip"] != c.tip:
        refuse(f"the head moved: the signed texts name the tip {s['tip'][:9]}, this landing's is {c.tip[:9]}; no carry")
    if s["manifest"] != digest(c.m):
        refuse(f"the manifest digest moved: the signed texts name {s['manifest'][:16]}, this manifest's is "
               f"{digest(c.m)[:16]}; no carry")
    return s


# ---- (b) the texts, regenerated on M1 --------------------------------------------------------------
def side(c, w: Path, m1: str, date: str):
    """A copy of the context whose main is M1 (a shared clone checked out there), every main-dependent input read on
    M1 and the date the signed texts carry; the merge's own facts are M2's dry's."""
    c1 = copy.copy(c)
    c1.m = copy.deepcopy(c.m)
    c1.u, c1.clone, c1.head, c1.today = c1.m["unit"], w, m1, date
    c1.edir = f"{c1.u['id'].lower()}-{date}"
    c1.ed, c1.em, c1.er = f"evidence/doors/{c1.edir}", f"evidence/makers/{c1.edir}", f"evidence/reviewers/{c1.edir}"
    c1.facts = {k: v for k, v in c.facts.items() if k not in ("entry", "register_landings", "rulings_at")}
    checks.cites(c1)                                  # the cites' lines and rows, read on M1
    c1.facts["entry"] = facts.register_number(c1)
    return c1


def gen(c, f, lane) -> dict:
    t = texts.generate(c, f, lane)
    t["banner-wrapped.txt"] = write.wrap_banner(t["banner.txt"])
    return t


def regenerate(c, m1, date, t1, ph2, root) -> dict:
    w = root / "m1"
    git(root, "clone", "-q", "--shared", "--no-checkout", c.clone, w)
    git(w, "checkout", "-q", "--detach", m1)
    c1 = side(c, w, m1, date)
    f1, f2 = facts.facts(c1), facts.facts(c)
    lane1 = carry.lanes(c1, placeholder=True)
    r1 = gen(c1, f1, lane1)
    if sorted(r1) != sorted(t1) or sorted(ph2) != sorted(t1):
        refuse(f"class HAND: the signed folder's texts {sorted(t1)} are not the texts the engine generates "
               f"({sorted(r1)} on the signed main, {sorted(ph2)} on this one)")
    hand = sorted(k for k in t1 if r1[k] != t1[k])
    if hand:
        refuse(f"class HAND: {', '.join(hand)} in the signed folder differ from what the engine generates on the signed "
               "main from this manifest and tip, so a difference is not a generated field's")
    fields = {k: f2.get(k) for k in sorted(set(f1) | set(f2) - {"rulings_at"}) if f1.get(k) != f2.get(k)}    # read below
    swaps = {f"facts.{k}": (lambda k=k: (c1, {**f1, k: fields[k]})) for k in fields}
    if c.today != date:
        swaps["today"] = lambda: (side(c, w, m1, c.today), f1)
    if facts.rulings(c1) != facts.rulings(c):
        swaps["rulings"] = lambda: (_with(c1, rulings_at=facts.rulings(c)), f1)
    moved = {}
    for k in sorted(t1):
        if t1[k] != ph2[k]:
            moved[k] = []
    for name, make in swaps.items():
        cx, fx = make()
        try:
            rx = gen(cx, fx, carry.lanes(cx, placeholder=True))
        except Refused:                  # a field that cannot print alone on the earlier main: attributed jointly below
            continue
        for k in moved:
            if rx[k] != r1[k]:
                moved[k].append(name)
    for k in moved:
        if k == "banner-wrapped.txt":
            moved[k].append("write.wrap_banner")
        if not moved[k]:
            moved[k] = ["jointly: " + ", ".join(sorted(swaps))]
    return {"fields": sorted(swaps), "differ": moved}


def _with(c1, **facts_):
    cx = copy.copy(c1)
    cx.facts = {**c1.facts, **facts_}
    return cx


# ---- (c) to (e) the paths ---------------------------------------------------------------------------
def unit_tests(d, m2, tip, unit, files) -> list:
    """The unit's test modules: those it changes, and every test module at M2 whose source names a path the unit
    changes, its dotted module, or imports it (static imports, `imports`)."""
    # ponytail: a literal or static-import search; a test reading a unit file through a computed path is not seen
    tests = sorted(p for p in files if TESTMOD.search(p) and not WALLED.search(p))
    words = set(unit) | {p[:-3].replace("/", ".").removesuffix(".__init__") for p in unit if p.endswith(".py")}
    out = {p for p in unit if TESTMOD.search(p)}
    for p, src in zip(tests, show_many(d, m2, tests)):
        src = src or ""
        if any(w in src for w in words) or (p.endswith(".py") and imports(src, p, files) & set(unit)):
            out.add(p)
    return sorted(out)


def shared(p: str) -> bool:
    parts = p.split("/")
    return (parts[-1].startswith("conftest") or ("tests" in parts[:-1] and not TESTMOD.search(p))
            or p.startswith("db/migrations/") or p == "web/vitest.config.ts" or bool(re.search(r"\.fixture\.tsx?$", p))
            or p == SHARDS)


def contract_keys(d, rev):
    try:
        return json.loads(show(d, rev, CONTRACT) or "{}")
    except ValueError:
        refuse(f"{CONTRACT} at {rev[:9]} does not parse")


def moved_keys(a: dict, b: dict) -> set:
    out = {k for k in set(a) | set(b) if k != "files" and a.get(k) != b.get(k)}
    fa, fb = a.get("files") or {}, b.get("files") or {}
    return out | {f"files/{k}" for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)}


def classify(c, m1, m2, root) -> dict:
    d = c.clone
    pairs = landed(d, m1, m2)
    pl = sorted({p for _, p in pairs})
    unit = clean(nul(git(d, "diff", "-z", "--name-only", "--no-renames", c.mb, c.tip)), "the unit's change")
    files = set(tree(d, m2)) | set(unit)
    uts = unit_tests(d, m2, c.tip, unit, files)
    clo = closure(d, m2, c.tip, set(unit) | set(uts), set(unit), files)
    rows = {f["path"]: f for f in c.m["merge"]["file"]}
    hit = set()
    every = {}
    for p in pl:
        if p in unit and p not in EVERY:
            hit.add((p, "UNIT-PATH"))
        if p in uts:
            hit.add((p, "UNIT-TEST"))
        if shared(p):
            hit.add((p, "SHARED-INPUT"))
        if p in clo:
            hit.add((p, "IMPORT"))
        if RULINGS.match(p):
            hit.add((p, "SCREEN-CORPUS"))
    for p in sorted(set(pl) & set(unit) & set(EVERY) - {CONTRACT}):
        mode = rows.get(p, {}).get("strategy")
        if p in (FIX_PLAN, LOG):
            ok, every[p] = False, "written after the merge as generated insertions, and the unit changes it: not shown"
        elif mode == "register-append":    # both sides an append, each compared on `show`'s lossless text of the bytes
            ok = ((show(d, c.tip, p) or "").startswith(show(d, c.mb, p) or "")
                  and (show(d, m2, p) or "").startswith(show(d, m1, p) or ""))
            every[p] = "register-append: the unit's appended bytes" + ("" if ok else ", NOT shown: a side is not an append")
        elif mode in ("regenerate-map", "line-for-line"):
            ok, every[p] = True, f"{mode}: the dry on this main ran its check"
        else:
            ok, every[p] = False, f"{mode or 'no row'}: no property shown"
        if not ok:
            hit.add((p, "EVERY-LANDING"))
    # the contract, key by key
    a, b, mb, tp = (contract_keys(d, r) for r in (m1, m2, c.mb, c.tip))
    bound = set((a.get("files") or {})) | set((b.get("files") or {}))
    stranger = "unmoved by the landings"
    if CONTRACT in pl:
        lk, uk = moved_keys(a, b), moved_keys(mb, tp)
        if CONTRACT not in unit and not bound & set(unit):
            stranger = f"the landings moved {sorted(lk)}; the unit changes neither the contract nor a file it binds"
        else:
            bad = {k for k in lk if k in uk or k.removeprefix("files/") in unit or not k.startswith("files/")}
            stranger = f"the landings moved {sorted(lk)}; the unit moves {sorted(uk)}"
            hit |= {(CONTRACT + (f" {k}" if k else ""), "STRANGER-KEY") for k in bad}
    # languages the closure does not read
    for q in unit:
        lang = UNREAD.get(Path(q).suffix)
        if lang:
            top = q.split("/")[0]
            hit |= {(p, "CLOSURE-UNREAD") for p in pl if UNREAD.get(Path(p).suffix) == lang and p.split("/")[0] == top}
    # (e) the shard deal and the tree walkers
    added_removed = sorted({p for s, p in pairs if s in ("A", "D")})
    hit |= {(p, "SHARD-DEAL") for p in added_removed if TESTMOD.search(p) and p.endswith(".py")}
    if SHARDS in pl:
        hit.add((SHARDS, "SHARD-DEAL"))
    # a walker's verdict on this main is CI's run on the landing's pull request (DELEGATED), unless CI does not run it
    tms = [p for p in files if TESTMOD.search(p) and not WALLED.search(p)]
    other = sorted(p for p in tms if p not in unit)
    srcs = {**dict(zip(other, show_many(d, m2, other))), **{p: show(d, c.tip, p) for p in tms if p in unit}}
    walk = sorted(p for p, src in srcs.items() if WALKS.search(src or ""))
    walkers = {"delegated": [{"path": p, "unit_test": p in uts} for p in walk if CI_RUNS.match(p)],
               "not_run_by_ci": [{"path": p, "unit_test": p in uts} for p in walk if not CI_RUNS.match(p)],
               "decided_by": DELEGATED}
    if added_removed and any(w["unit_test"] for w in walkers["not_run_by_ci"]):
        hit |= {(p, "TREE-WALK") for p in added_removed}
    # (d) the engine: a landing that moved one of its modules is proven only under main's own engine
    eng = [p for p in pl if ENGINE.search(p)]
    engine = {"moved": eng}
    if eng:
        here = Path(__file__).resolve().parent
        mine = sorted(p.name for p in here.glob("*.py"))
        main_py = sorted(Path(p).name for p in tree(d, m2) if re.fullmatch(r"tools/landing/[^/]+\.py", p))
        same = mine == main_py and all(read_file(here / n) == show(d, m2, f"tools/landing/{n}")
                                       for n in mine)
        if not same and any(re.fullmatch(r"tools/landing/[^/]+\.py", p) for p in eng):
            refuse(f"the landings moved the engine ({', '.join(eng)}), and the engine running this proof is not main's "
                   "own: run carry with main's engine, so check and dry pass under it")
        engine["ran"] = ("check and dry passed under this engine, whose modules are main's own" if same else
                         "check and dry passed under this engine; the landings moved no module of it")
    return {"landed": pl, "unit": sorted(unit), "unit_tests": uts, "import_closure": sorted(clo),
            "shared_inputs": sorted(p for p in files if shared(p) and not WALLED.search(p)),
            "tree_walkers": walkers, "every_landing": every, "stranger": stranger, "engine": engine,
            "overlap": sorted([p, k] for p, k in hit)}


# ---- the proof ------------------------------------------------------------------------------------
def prove(c, folder: Path, m1: str, ph2: dict) -> dict:
    """The proof over M2's dry `ph2` (its placeholder texts and wrapped banner) and the signed `folder`; refuses, or
    returns the proof with its verdict, CARRIES or OVERLAP. Deterministic: no clock, no absolute path."""
    m2 = c.head
    s = authenticate(c, folder, m1, m2)
    root = Path(tempfile.mkdtemp(prefix="carry.", dir=c.out))
    try:
        txt = regenerate(c, m1, s["date"], s["texts"], ph2, root)
        paths = classify(c, m1, m2, root)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return {"carry_proof": 1, "unit": c.u["id"], "tip": c.tip, "manifest": s["manifest"],
            "signed": {"main": m1, "package": s["package"], "report": s["report"], "date": s["date"]},
            "main": m2, "package": package(ph2), "texts": txt, **paths,
            "hazards": HAZARDS, "verdict": "OVERLAP" if paths["overlap"] else "CARRIES"}


#: 8071's hazards, each to the check of this proof that holds it.
HAZARDS = {"H1": "IMPORT", "H2": "UNIT-TEST", "H3": "texts (b) and the dry", "H4": "texts (b) and the dry",
           "H5": "STRANGER-KEY", "H6": "SHARED-INPUT", "H7": "engine (d)", "H8": "SCREEN-CORPUS", "H9": "SHARD-DEAL",
           "H10": "tree_walkers: delegated to CI's run, or TREE-WALK for a unit's walker CI's oracle does not run",
           "H11": "texts (b) and the dry", "H12": "texts (b) and the dry",
           "H13": "a stated limit: import and test-discovery order are not read"}


def dump(p: dict) -> str:
    return json.dumps(p, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def proof_digest(text: str) -> str:
    return sha256(text)[:16]


def save(out: Path, folder: Path) -> Path:
    """The signed texts and their stamp copied into `--out/carry/signed/` (their package authenticates the copy)."""
    d = out / DIR
    shutil.rmtree(d, ignore_errors=True)
    (d / SIGNED).mkdir(parents=True)
    for p in sorted(folder.iterdir()):
        if p.is_file() and (TEXT.fullmatch(p.name) or p.name == "DRY-STAMP.json"):
            shutil.copyfile(p, d / SIGNED / p.name)
    return d / SIGNED


def recheck(c, out: Path, ph2: dict) -> dict:
    """`run`'s and `gate`'s acceptance: the proof in `--out` recomputed from its inputs, never read for its verdict,
    and byte-equal to the file; returns the proof and its digest, or refuses."""
    f = out / DIR / FILE
    if not f.is_file():
        refuse(f"no carry proof in {out / DIR}")
    kept = read_file(f)
    try:
        m1 = json.loads(kept)["signed"]["main"]
    except (ValueError, KeyError, TypeError) as e:
        refuse(f"the carry proof in --out is not a proof the engine writes ({type(e).__name__})")
    try:
        p = prove(c, out / DIR / SIGNED, str(m1), ph2)
    except Refused as e:
        refuse(f"the carry proof in --out does not hold on recompute: {e}")
    if dump(p) != kept:
        refuse("the carry proof in --out is not the proof the engine recomputes from its inputs")
    return {"proof": p, "digest": proof_digest(kept)}


def regate(c, out: Path, want: str) -> None:
    """The gate's acceptance of a carried signature: the dry on this main made again in a temporary shared clone (the
    clone holds the staged landing), then the proof recomputed against it (`recheck`); its digest must be the one the run
    stamped and printed, and its verdict CARRIES."""
    from .__main__ import one_pass, shared_clone
    checks.inputs(c), checks.bound(c), checks.cites(c), checks.deps(c)
    c.facts["entry"] = facts.register_number(c)
    root = Path(tempfile.mkdtemp(prefix="landing.", dir=out))
    try:
        res = one_pass(c, shared_clone(c, root), root / "dry")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    r = recheck(c, out, res["ph"])
    if r["proof"]["verdict"] != "CARRIES" or r["digest"] != want:
        refuse(f"the carry proof recomputed at the gate is {r['proof']['verdict']} {r['digest']}, not the CARRIES {want} "
               "the run stamped")
