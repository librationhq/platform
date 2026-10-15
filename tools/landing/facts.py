"""The measured record a landing's texts are generated from: the register's next number, read from main's
register and its history at the run (ruling 286), and the facts git gives about the unit — commits, authorship,
the net diff with its split, migrations, anchors, the contract's bound files. Nothing here is typed.
"""
import json
import re
from pathlib import Path

from . import REGISTER, git, refuse, sha256, show, tree_attr


# ---- the register's number, generated at landing (ruling 286) ------------------------------------
def register_number(c) -> int:
    """Main's numbered entries before the first provisional heading, plus one per first-parent landing
    on main that has added a numbered heading since (a landing's sub-entries and notes are one entry)."""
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
        if any(re.match(r"^## \d+[a-z]?\b", ln) for ln in added):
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
    try:
        bound = set(json.loads(show(d, "HEAD", "tools/stranger_sources.json") or "{}").get("files", {}))
    except ValueError:
        bound = set()
    f["bound"], f["bound_touched"] = len(bound), sorted(bound & set(f.get("staged", [])))
    st = c.m["deps"].get("settings_contiguous")
    f["settings"] = st
    return f
