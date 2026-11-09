"""The measured record a landing's texts are generated from: the register's next number, read from main's
register and its history at the run (ruling 286), and the facts git gives about the unit — commits, authorship,
the net diff with its split, migrations, anchors, the contract's bound files. Nothing here is typed.
"""
import json
import re
from pathlib import Path

from . import REGISTER, git, names, refuse, sha256, show, tree_attr


# ---- the register's number, generated at landing (ruling 286) ------------------------------------
def register_number(c) -> int:
    """Main's numbered entries before the first provisional heading, plus one per first-parent landing on main that
    has added a numbered heading since: a single-parent commit on main's first-parent chain is one squash landing,
    however many headings it adds (a landing's sub-entries, notes and entries are one landing). A merge commit on
    that chain that adds headings refuses: it may hold several landings, and the register cannot say which."""
    d = c.clone
    reg = show(d, "HEAD", REGISTER) or ""
    heads = re.findall(r"^## (\d+)([a-z]?)( \(provisional[^)]*\))? · ", reg, re.M)
    lines = [ln for ln in reg.split("\n") if re.match(r"^## \d+[a-z]?( \(provisional[^)]*\))? · ", ln)]
    first = next((i for i, h in enumerate(heads) if h[2]), None)
    fixed = sorted({int(h[0]) for h in heads[:first if first is not None else len(heads)]})
    if fixed != list(range(1, len(fixed) + 1)):
        refuse(f"main's register's numbered entries are not 1..{len(fixed)} before its first provisional heading")
    c.facts["register_landings"] = []
    if first is None:
        return len(fixed) + 1
    landings = []
    log = git(d, "log", "--first-parent", "--diff-merges=first-parent", "-p", "--format=%x01%H %P%x02%s",
              "HEAD", "--", REGISTER)
    for chunk in log.split("\x01")[1:]:          # newest first: each first-parent commit with its diff to the register
        head, _, diff = chunk.partition("\n")
        ids, _, subject = head.partition("\x02")
        if len(ids.split()) < 2:
            break                                   # the root commit: nothing before it
        added = [ln[1:] for ln in diff.split("\n") if ln.startswith("+") and not ln.startswith("+++")]
        entries = sorted({int(m.group(1)) for ln in added if (m := re.match(r"^## (\d+)[a-z]?\b", ln))})
        if entries and len(ids.split()) > 2:
            refuse(f"the merge commit {landing_named(ids.split()[0], subject)} on main's first-parent chain adds register "
                   f"headings ({', '.join(map(str, entries))}): it may hold more than one landing, so main's register "
                   "cannot say which landing holds which number")
        if entries:
            landings.append(landing_named(ids.split()[0], subject))
            if lines[first] in added:
                break
    c.facts["register_landings"] = [(len(fixed) + i, x) for i, x in enumerate(reversed(landings), 1)]
    return len(fixed) + len(landings) + 1


def landing_of(d, sha) -> str:
    """A landing named from its own subject: its unit tag and pull request, or its short sha."""
    return landing_named(sha, git(d, "log", "-1", "--format=%s", sha).strip())


def landing_named(sha, subj) -> str:
    tag = re.search(r" — ([A-Z][A-Za-z0-9-]*)(?: \(| —|$)", subj)
    pr = re.search(r"\(#(\d+)\)$", subj)
    return " ".join(x for x in ((tag.group(1) if tag else ""), (f"#{pr.group(1)}" if pr else f"`{sha[:9]}`")) if x)


# ---- the facts git gives ------------------------------------------------------------------------
def facts(c) -> dict:
    d, f = c.clone, dict(c.facts)
    count = lambda a, b, *o: int(git(d, "rev-list", "--count", *o, f"{a}..{b}").strip())
    f["commits"], f["merges"] = count(c.base, c.tip), count(c.base, c.tip, "--merges")
    f["shas"] = git(d, "rev-list", "--reverse", f"{c.mb}..{c.tip}").split()       # the register's Commits line
    if c.pred:
        f["pred_commits"], f["own_commits"] = count(c.base, c.pred), count(c.pred, c.tip)
    who = {}
    for block in git(d, "log", "--format=%x01%(trailers:key=Co-Authored-By,valueonly,separator=%x02)",
                     f"{c.mb}..{c.tip}").split("\x01")[1:]:
        names_ = sorted({v.split("<")[0].strip() for v in block.strip().split("\x02") if v.strip()}) or ["no Co-Authored-By"]
        for n in names_:
            who[n] = who.get(n, 0) + 1
    f["coauthors"] = who
    status = dict(ln.split("\t", 1)[::-1] for ln in git(d, "diff", "--name-status", "--no-renames", c.mb, c.tip).split("\n") if ln)
    rows = []
    for ln in git(d, "diff", "--numstat", "--no-renames", c.mb, c.tip).split("\n"):
        if ln:
            a, r, p = ln.split("\t", 2)
            rows.append((p, status.get(p, "M"), 0 if a == "-" else int(a), 0 if r == "-" else int(r)))
    f["numstat"] = sorted(rows, key=lambda x: (-x[2] - x[3], x[0]))
    f["files"] = len(rows)
    f["split"] = {k: sum(1 for x in rows if x[1] == k) for k in "AMD"}
    f["ins"], f["del"] = sum(x[2] for x in rows), sum(x[3] for x in rows)
    staged = set(f.get("staged", []))
    f["sealed_moved"] = sorted(staged & set(tree_attr(c.clone, "tools/session.py", "SEALED")))
    f["contract"] = "tools/stranger_sources.json" in staged
    f["ledger"] = "exchange/CAPABILITY_LEDGER.md" in staged
    f["head"] = c.head
    migs = sorted(p for p in git(d, "ls-tree", "-r", "--name-only", "HEAD", "db/migrations").split("\n") if re.search(r"/\d{4}_[^/]+\.sql$", p))
    if migs:
        f["main_last_mig"] = (Path(migs[-1]).name, landing_of(d, git(d, "log", "-1", "--format=%H", "HEAD", "--", migs[-1]).strip()))
    new = [f["rekey"][1]] if f.get("rekey") else (f.get("new_migrations") or [])
    f["mig_sha"] = {p: sha256(show(d, c.tip, f["rekey"][0] if f.get("rekey") else p) or "")[:16] for p in new}
    from .merge import ALWAYS, val
    f["main_always"] = val(ALWAYS, show(d, "HEAD", "packages/spine/tests/test_migrations.py"))
    contract = show(d, "HEAD", "tools/stranger_sources.json")
    try:
        bound = set(json.loads(contract)["files"]) if contract is not None else set()
    except (ValueError, KeyError, TypeError):
        refuse("tools/stranger_sources.json on main does not parse as the contract (a files table): the bound-files fact cannot be computed")
    f["bound"], f["bound_touched"] = len(bound), sorted(bound & set(f.get("staged", [])))
    f["settings"] = c.m["deps"].get("settings_contiguous")
    f["witnesses"] = witnesses(c)
    return f


def witnesses(c) -> list:
    """The witness inventory: per test module the net diff touches, the test definitions it adds and the module's
    total at the tip (`def test_` in Python; `it(` and `test(` calls, and `.each(` tables apart, in TypeScript)."""
    out = []
    for p in sorted(names(c.clone, c.mb, c.tip)):
        py = re.search(r"(^|/)test[^/]*\.py$", p)
        ts = re.search(r"\.test\.tsx?$", p)
        if not (py or ts):
            continue
        rx = re.compile(r"^\s*(?:async\s+)?def (test\w*)\(" if py else r"^\s*(?:it|test)\(\s*['\"`]", re.M)
        each = re.compile(r"^\s*(?:it|test)\.each\(", re.M)       # a table: one call site, many cases (door 5147's B2)
        whole = show(c.clone, c.tip, p) or ""
        if py and py_tests(whole) is not None and py_tests(show(c.clone, c.mb, p) or "") is not None:
            added = []                  # counted by the parse below; the diff's lines are read only when it cannot
        else:
            added = [ln[1:] for ln in git(c.clone, "diff", "-U0", "--no-renames", c.mb, c.tip, "--", p).split("\n")
                     if ln.startswith("+") and not ln.startswith("+++")]
        n_added = sum(1 for ln in added if rx.match(ln))
        if py:                  # by the parse, not the text: a `def test_` inside a fixture's string is no test
            now, before = py_tests(whole), py_tests(show(c.clone, c.mb, p) or "")
            if now is not None and before is not None:
                n_added, total = len(now - before), len(now)
            else:
                total = len(rx.findall(whole))
            if n_added:
                out.append((p, n_added, total))
        elif ts and (n_added or any(each.match(ln) for ln in added)):
            out.append((p, n_added, len(rx.findall(whole)), sum(1 for ln in added if each.match(ln)), len(each.findall(whole))))
    return out


def py_tests(src: str):
    """The qualified names of a module's test functions (`Class.test_x`, or `test_x` at top level), or None when the
    source does not parse."""
    import ast
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    out = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            out.add(node.name)
        elif isinstance(node, ast.ClassDef):
            out |= {f"{node.name}.{f.name}" for f in node.body
                    if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test")}
    return out


def rulings(c) -> dict:
    """{ruling: (file, line)} on main at the base, read once per command."""
    if "rulings_at" not in c.facts:
        from .manifest import rulings_at
        ls = git(c.clone, "ls-tree", "-r", "--name-only", "HEAD", "exchange").split("\n")
        c.facts["rulings_at"] = rulings_at(c.clone, "HEAD", ls, show)
    return c.facts["rulings_at"]
