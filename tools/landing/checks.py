"""Every pre-merge refusal, read-only: the inputs, the hand's records, the base,
the origin, the cites and the unit's true dependencies (ruling 282).

`check` runs these alone; `dry` and `run` run them first. Nothing here writes.
"""
import fnmatch
import os
import re
from pathlib import Path

from . import (ANCHOR, REGISTER, SLUG, git, gitrc, last_line, names, refuse,
               run, sha256, show, show_many, show_pairs, tree_attr_at)
from .carry import redact
from .manifest import HEADING, RULING_REF, check_fields, digest, fields, heading_number, load, norm, rulings_at

MIGRATION = re.compile(r"^db/migrations/(\d{4})_[^/]+\.sql$")
PS_ROW = re.compile(r"^\| PS-(\d+)(?![0-9])", re.M)


class Ctx:
    """One landing's run: the manifest, the clone, the hand's checkout, the clock."""

    def __init__(self, m, clone, hand, today, real, out=None):
        self.m, self.clone, self.hand, self.today, self.real = m, Path(clone), Path(hand), today, real
        self.out = Path(out) if out else None
        self.u = m["unit"]
        self.tip, self.base = self.u.get("_tip") or self.u["tip"], self.u["base"]
        self.pred = m["merge"].get("predecessor_tip")
        self.mb = self.pred or self.base          # the merge base the merge itself uses
        # the evidence directory: generated from the unit and the landing's date (`manifest.load` refuses a typed
        # one); a records part finds the code lane's on main (checks.base_records)
        self.edir = f"{self.u['id'].lower()}-{today}"
        self.ed, self.em = f"evidence/doors/{self.edir}", f"evidence/makers/{self.edir}"
        self.er = f"evidence/reviewers/{self.edir}"      # independent reviews that are not doors (6332 B1)
        self.tag = m["records"].get("door_tag") or self.u["id"].replace("-", "")
        self.facts = {}

    def say(self, line):
        print("  " + line)

    def hand_file(self, rel) -> Path:
        p = self.hand / rel
        if not p.is_file():
            refuse(f"no such report in the hand's checkout: {rel}")
        return p


# ---- the reads a test replaces: this module's network and gh reads (the gate's own are gate.check_runs) -----
def remote_main(clone) -> str:
    return remote_head(clone, "main")


def remote_head(clone, branch) -> str:
    p = run(["git", "-C", clone, "ls-remote", "origin", f"refs/heads/{branch}"],
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if p.returncode:
        refuse(f"git ls-remote origin exited {p.returncode}")
    return p.stdout.split("\t")[0].strip()


def open_prs(clone) -> int:
    p = run(["gh", "pr", "list", "--repo", SLUG, "--state", "open", "--json", "number", "-q", "length"], cwd=clone)
    if p.returncode:
        refuse(f"gh pr list exited {p.returncode}: {p.stderr.strip()[:160]}")
    return int(p.stdout.strip() or 0)


# ---- A, B: the inputs and the hand's records -------------------------------------------------
def inputs(c: Ctx) -> None:
    r = c.m["records"]
    rows = {Path(x["path"]).name for x in r["lane"]} | {Path(r["final_maker"]["path"]).name}
    rows |= {Path(x["path"]).name for x in r["not_carried"]}
    fm = r["final_maker"]
    if Path(fm["path"]).name.startswith("REVIEW-"):        # 6342 A3: carry.report would class it a review, filed apart
        refuse(f"{fm['path']} is named REVIEW-: the final maker's report is a maker's claim, filed under makers/ beside "
               "the code lane's README, never a review")
    p = c.hand_file(fm["path"])
    got = sha256(p.read_bytes())
    if fm.get("sha256") == "at-dry":    # a manifest in the unit's own tree: the hand saves this report after its commit
        c.facts["final_maker_sha"] = got
        c.say(f"FINAL MAKER: {fm['path']} at sha256 {got[:16]}, "
              + ("compared at run with the dry run's pin" if c.real else "pinned at this dry run (the manifest says at-dry)"))
    elif got != fm.get("sha256"):
        refuse(f"{fm['path']} in the hand's checkout is not the pinned bytes")
    if fm.get("last") is not None and redact(last_line(p.read_text(encoding="utf-8")))[0] != fm["last"]:
        refuse(f"{fm['path']} does not end with its pinned last line")
    if Path(fm["path"]).name in {Path(x["path"]).name for x in r["lane"]}:
        refuse(f"{fm['path']} is the final maker's report and a records-lane row at once")
    for x in r["lane"]:
        p = c.hand_file(x["path"])
        if sha256(p.read_bytes()) != x["sha256"]:
            refuse(f"{x['path']} in the hand's checkout is not the pinned bytes")
        if x.get("last") is not None and redact(last_line(p.read_text(encoding="utf-8")))[0] != x["last"]:
            refuse(f"{x['path']} does not end with its pinned last line")      # optional, as the final maker's: sha256 binds every byte
    for x in r["not_carried"]:
        c.hand_file(x["path"])
        if not x.get("why"):
            refuse(f"{x['path']} is not carried and the manifest gives no reason")
    # S3 (the bypass door's question): a held report never passes as carried. A carried file lands under its file name
    # alone (`carry.dest`), so a row named twice, or a not-carried report sharing a carried row's file name in any
    # directory, refuses before any text is generated (the signing door's overlap refuses below, as a fixed row's)
    carried = [Path(x["path"]).name for x in r["lane"]] + [Path(fm["path"]).name]
    for n in sorted({n for n in carried if carried.count(n) > 1}):
        refuse(f"{n} is named twice among the carried rows")
    for x in r["not_carried"]:
        if Path(x["path"]).name in carried:
            refuse(f"{x['path']} is named not carried and is a carried row by its file name")
    sd = r.get("signing_door")
    if sd:
        bn = Path(sd["path"]).name
        if not re.match(r"^exchange/[A-Za-z0-9._/-]+/DOOR-[A-Za-z0-9-]+\.md$", sd["path"]) or ".." in sd["path"].split("/"):
            refuse(f"not a door report path under exchange/: {sd['path']}")
        p = c.hand_file(sd["path"])
        if last_line(p.read_text(encoding="utf-8")) != "SAFE":
            refuse(f"the report does not end SAFE: {sd['path']}")
        if not re.fullmatch(rf"DOOR-{re.escape(c.tag)}-banner(-r\d+)?-\d{{4}}\.md", bn):
            refuse(f"the signing door's report is not named DOOR-{c.tag}-banner[-rN]-NNNN.md: {bn}")
        if bn in rows:
            refuse(f"{bn} is a fixed carried row, never the signing door's report")
        if sd.get("sha256") and sha256(p.read_bytes()) != sd["sha256"]:
            refuse(f"{sd['path']} in the hand's checkout is not the pinned bytes")
        # no path-length check (the windows' A11): the banner names a carried file only as a REFUSED report's
        # basename, and a basename longer than the wrap refuses there (`write.wrap_banner`)
        said = " ".join(f[1] for f in fields(c.m))          # every hand-typed field (A12)
        if bn in said or sd["path"] in said:
            refuse(f"the hand's words already name {bn}")
    # the not-carried list: every report the hand saved for this unit is carried or named
    every = set()
    for g in r["globs"]:
        root = c.hand / Path(g).parent
        every |= {str(Path(g).parent / n) for n in (os.listdir(root) if root.is_dir() else [])
                  if fnmatch.fnmatch(n, Path(g).name)}
    told = ({x["path"] for x in r["lane"] + r["not_carried"]} | {fm["path"]}
            | ({sd["path"]} if sd else set()))
    if every - told:
        refuse(f"saved for this unit and neither carried nor named not-carried: {sorted(every - told)[:4]}")
    for f in c.m["merge"]["file"]:
        if f["strategy"] == "bespoke" and not (Path(c.m["_path"]).parent / Path(f["pinned"]).name).is_file():
            refuse(f"missing {f['pinned']}")


# ---- C, D: the base and the origin ------------------------------------------------------------
def base(c: Ctx) -> None:
    d = c.clone
    st = git(d, "status", "--porcelain=v2", "--branch").split("\n")      # HEAD, its branch and the residue, one call
    c.head = next((ln.split()[2] for ln in st if ln.startswith("# branch.oid ")), "")
    if next((ln.split(" ", 2)[2] for ln in st if ln.startswith("# branch.head ")), "") != "main":
        refuse("not on main")
    if any(ln and not ln.startswith("#") for ln in st):     # covers fix_plan.md and the log too (catalogue C14)
        refuse("tree dirty")
    if (d / ".git" / "MERGE_HEAD").exists():
        refuse("a merge is already in progress")
    if c.u["tip"] == "self":         # the manifest sits in the unit's own tree, so it cannot name its own tip
        if not c.u.get("_tip"):
            refuse("[unit].tip is self: the hand passes --tip <sha>, the branch's head on origin")
        head = remote_head(d, c.u["branch"])
        if head != c.tip:
            refuse(f"--tip {c.tip[:9]} is not the head of {c.u['branch']} on origin ({head[:9] or 'no such branch'})")
        c.say(f"TIP: {c.tip}, from --tip, the head of {c.u['branch']} on origin by ls-remote")
    revs = ((c.tip, "the tip"), (c.base, "the unit's base")) + (((c.pred, "the predecessor's tip"),) if c.pred else ())
    refs = (f"refs/remotes/origin/{c.u['branch']}", f"refs/heads/{c.u['branch']}")
    found = git(d, "cat-file", "--batch-check", input="".join(f"{r}^{{commit}}\n" for r, _ in revs)
                + "".join(f"{r}\n" for r in refs)).split("\n")       # the commits and the branch's refs, one call
    for (rev, what), ln in zip(revs, found):
        if ln.split()[:2] != [rev, "commit"]:
            refuse(f"{what} {rev[:9]} is not in this clone")
    for ref, ln in zip(refs, found[len(revs):]):
        if ln and not ln.endswith(" missing") and ln.split()[0] != c.tip:
            refuse(f"{ref} is {ln.split()[0][:9]}, not the tip")
    mb = git(d, "merge-base", "HEAD", c.tip).strip()
    if mb != c.base or mb == c.tip:     # one git call on the way that lands; the reason read only when it refuses
        if gitrc(d, "merge-base", "--is-ancestor", c.base, "HEAD"):
            refuse(f"the unit's base {c.base[:9]} is not an ancestor of main")
        if mb == c.tip:
            refuse("the tip is already on main")
        refuse(f"the merge base of main and the tip is not {c.base[:9]}")
    if c.pred and gitrc(d, "merge-base", "--is-ancestor", c.pred, c.tip):
        refuse("the predecessor's tip is not in the tip's history")
    if c.pred and not gitrc(d, "merge-base", "--is-ancestor", c.pred, "HEAD"):
        refuse("the predecessor's tip is on main itself, so the merge is a plain one: drop merge-tree")


MANIFESTS = "tools/landing/manifests"


def committed_manifest(c: Ctx, rel: str):
    """A file under the committed manifests: in the tip's tree for a `tip = "self"` manifest (the unit's own tree), else
    in main's (the clone's HEAD), since a manifest cannot name the sha of the commit that holds it. None if absent."""
    return show(c.clone, c.tip if c.u["tip"] == "self" else "HEAD", rel)


def bound(c: Ctx) -> None:
    """6459 item 4(d), 6333 A1: the `--manifest` is the committed manifest of its name, digest for digest (the digest
    drops `[records].signing_door`, named only before `run`), and a bespoke row's pinned file is the committed one
    beside it, byte for byte. Run after `base`, so the tip's objects are present."""
    rel = f"{MANIFESTS}/{Path(c.m['_path']).name}"
    where = "the tip's tree" if c.u["tip"] == "self" else "main's tree"
    text = committed_manifest(c, rel)
    if text is None:
        refuse(f"{rel} is not in {where}: --manifest must be a copy of the committed manifest of its name")
    if digest(load(rel, text)) != digest(c.m):
        refuse(f"--manifest is not {rel} as {where} holds it (they differ beyond [records].signing_door): the engine "
               "lands only the committed manifest")
    for f in c.m["merge"]["file"]:
        if f["strategy"] == "bespoke":
            rel_pin = f"{MANIFESTS}/{Path(f['pinned']).name}"
            mine = Path(c.m["_path"]).parent / Path(f["pinned"]).name
            if not mine.is_file() or mine.read_text(encoding="utf-8") != committed_manifest(c, rel_pin):
                refuse(f"{f['pinned']} beside --manifest is not {rel_pin} as {where} holds it")


def origin(c: Ctx) -> None:
    d, real = c.clone, c.real
    cfg = [ln.split(" ", 1) + [""] for ln in git(d, "config", "--get-regexp",
           r"^(remote\.origin\.(url|pushurl)|url\..*\.pushinsteadof)$", ok=(0, 1)).split("\n") if ln]
    urls = [v for k, v, *_ in cfg if k == "remote.origin.url"]
    if len(urls) != 1:
        refuse("origin has no URL or more than one")
    if not ANCHOR.match(urls[0]):
        refuse(f"origin is not the GitHub remote: {urls[0]}")
    fetch = git(d, "ls-remote", "--get-url", "origin").strip()
    c.standin = not ANCHOR.match(fetch)
    if c.standin:
        if real:
            refuse(f"git rewrites origin to {fetch} (a url.<base>.insteadOf), which is not the GitHub remote")
        c.say(f"DRY: origin {urls[0]} is rewritten by url.<base>.insteadOf to the stand-in {fetch}; a real run refuses this")
    for k, u, *_ in cfg:
        if k == "remote.origin.pushurl" and not ANCHOR.match(u):
            refuse(f"a configured push URL of origin is not the GitHub remote: {u}")
    if any(k.endswith(".pushinsteadof") for k, *_ in cfg):
        refuse("a pushInsteadOf rule would send the gate's push elsewhere")
    push = [u for u in git(d, "remote", "get-url", "--push", "--all", "origin").split("\n") if u]
    if push != [fetch]:
        refuse(f"origin's push URL(s) {push} are not its fetch URL")
    bad = [u for u in push if not ANCHOR.match(u)]
    if bad and real:
        refuse(f"a push URL of origin is not the GitHub remote: {bad}")
    if remote_main(d) != c.head:
        refuse(f"the remote's main is not {c.head[:9]}")
    if c.standin:
        c.say("DRY: the open pull requests are read only on a real run (this origin is a stand-in)")
    elif open_prs(d):
        refuse("a PR is open")


# ---- F: rule 36, every cite on main at this base (or in the hand's checkout, said so) ---------
def cites(c: Ctx) -> None:
    for x in c.m["basis"].get("cites", []):
        f, n, want = x["file"], int(x["line"]), x["opening"]
        if x.get("at") == "hand":
            lines = c.hand_file(f).read_text(encoding="utf-8").split("\n")
            if len(lines) < n or not lines[n - 1].lstrip(" -*").startswith(want):
                refuse(f"{f}:{n} in the hand's checkout does not open {want!r}")
            on = (show(c.clone, "HEAD", f) or "").split("\n")
            x["_main"] = ("absent" if not show(c.clone, "HEAD", f) else
                          "carries" if any(want in ln for ln in on) else f"{len(on) - 1} lines, without it")
            continue
        lines = (show(c.clone, "HEAD", f) or "").split("\n")
        if len(lines) < n or not lines[n - 1].startswith(want):
            refuse(f"{f}:{n} does not open {want!r}")
        h = HEADING.match(lines[n - 1])
        if not h or want != h.group(0):     # the opening is the line's heading marker and nothing more: ruling 241 (exchange/RULINGS_2026-10-11.md:29)
            refuse(f"{f}:{n}'s opening {want!r} is not exactly its line's heading marker: a cite's words are its `what`")
        if x.get("quote") and lines[n - 1].count(x["quote"]) < 1:
            refuse(f"{f}:{n} does not carry the quoted words {x['quote']!r}")
        x["_ruling"] = heading_number(lines[n - 1])
    # rule 36 on every ruling number the texts carry: each one cited, its line on main heading that ruling
    u, b = c.m["unit"], c.m["basis"]
    cited = {x["_ruling"] for x in c.m["basis"].get("cites", []) if x.get("_ruling")}
    asked = [("[unit].rulings", map(int, re.findall(r"\d+", u["rulings"]))),
             ("[unit].ruling_tag", (int(n) for r in RULING_REF.finditer(u.get("ruling_tag", "")) for n in re.findall(r"\d+", r.group(1)))),
             ("[basis].under", (int(n) for r in RULING_REF.finditer(b.get("under", "")) for n in re.findall(r"\d+", r.group(1))))]
    if b["kind"] == "founder":
        asked.append(("[basis].ruling", [int(b["ruling"])]))
    for where, nums in asked:
        for n in nums:
            if n not in cited:
                refuse(f"{where} names ruling {n}, and no [[basis.cites]] row cites a line on main that heads it (rule 36)")
    if b["kind"] == "founder":
        f, _, n = b["cite"].partition(":")
        line = ((show(c.clone, "HEAD", f) or "").split("\n") + [""] * int(n))[int(n) - 1]
        if heading_number(line) != int(b["ruling"]):
            refuse(f"[basis].ruling is {b['ruling']}, but {b['cite']} heads ruling {heading_number(line)} (rule 36)")
        # ponytail: no verbatim test of the basis (ruling 241 (exchange/RULINGS_2026-10-11.md:29)): its statement is the engine's own words,
        # read by the field rule; whether it is true of the cited line is the door's reading, never a program's
        day = re.search(r"RULINGS_(\d{4}-\d{2}-\d{2})\.md$", f)       # the date is the rulings file's, never typed apart
        if not day or day.group(1) != b["date"]:
            refuse(f"[basis].date is {b['date']}, but the basis cites {f}" + ("" if day else ", whose name carries no date"))
    # the delegation a basis lands under: each of its cited lines on main heads a ruling it names, and every ruling it
    # names has such a line (checked as a cite is)
    named = {int(n) for r in RULING_REF.finditer(b.get("under", "")) for n in re.findall(r"\d+", r.group(1))}
    headed = set()
    for x in b.get("under_cites", []):
        f, _, n = x.partition(":")
        lines = (show(c.clone, "HEAD", f) or "").split("\n")
        h = heading_number(lines[int(n) - 1]) if n.isdigit() and 0 < int(n) <= len(lines) else None
        if h not in named:
            refuse(f"[basis].under_cites {x} heads " + (f"ruling {h}" if h else "no ruling") + f", which [basis].under does not name")
        headed.add(h)
    if named - headed:
        refuse(f"[basis].under names rulings {sorted(named - headed)} that no [basis].under_cites line heads (rule 36)")
    # a decision that rests on a ruling cites its line (`cite = "<file>:<line>"`): rule 36, the line on main heads a ruling
    for d in c.m["decisions"]:
        if d.get("cite"):
            f, _, n = str(d["cite"]).partition(":")
            lines = (show(c.clone, "HEAD", f) or "").split("\n")
            h = heading_number(lines[int(n) - 1]) if n.isdigit() and 0 < int(n) <= len(lines) else None
            if h is None:
                refuse(f"[[decisions]] door {d.get('door')} {d.get('id')} cites {d['cite']}, whose line on main heads no "
                       "ruling (rule 36)")
    if cited & {64, 89} and not c.m["substance"]["checker_moves"].strip():
        refuse("the cites name ruling 64 or 89, instrument changes, so [substance].checker_moves must say what instrument moved")


# ---- G, E, X: the unit's true dependencies (ruling 282) ---------------------------------------
def deps(c: Ctx) -> None:
    d, dp = c.clone, c.m["deps"]
    main_migs = sorted(int(m.group(1)) for p in git(d, "ls-tree", "-r", "--name-only", "HEAD", "db/migrations").split("\n")
                       if (m := MIGRATION.match(p)))
    new = sorted(p for p in names(d, c.mb, c.tip, "--diff-filter=A") if MIGRATION.match(p))
    c.facts["new_migrations"] = new
    rekey = any(f["strategy"] == "migration-rekey" for f in c.m["merge"]["file"])
    last = main_migs[-1] if main_migs else 0
    for i, p in enumerate(new):
        if run(["git", "-C", d, "cat-file", "-e", f"HEAD:{p}"]).returncode == 0:
            refuse(f"main already holds {p}")
        if not rekey and int(MIGRATION.match(p).group(1)) != last + 1 + i:
            refuse(f"main's last migration is {last:04d}, so {p} does not follow it contiguously")
    show_pairs(d, [("HEAD", REGISTER), (c.mb, REGISTER), (c.tip, REGISTER), ("HEAD", "tools/session.py")]
               + ([(c.base, REGISTER), (c.pred, REGISTER)] if c.pred else []))       # one process for deps' reads
    reg = (show(d, "HEAD", REGISTER) or "").split("\n")
    want = list(dp.get("register_headings_once", []))
    if c.pred:      # the predecessor landed: its register addition's headings stand once on main
        pb, pt = show(d, c.base, REGISTER) or "", show(d, c.pred, REGISTER) or ""
        want += [ln for ln in pt[len(pb):].split("\n") if re.match(r"^## \d+[a-z]?\b", ln)] if pt.startswith(pb) else []
    for h in want:
        if sum(ln.startswith(h) for ln in reg) != 1:
            refuse(f"main's register holds {h[:60]!r} {sum(ln.startswith(h) for ln in reg)} times, not once")
    tb, tt = show(d, c.mb, REGISTER) or "", show(d, c.tip, REGISTER) or ""
    own = [ln for ln in tt[len(tb):].split("\n") if re.match(r"^## \d+", ln)] if tt.startswith(tb) else []
    if any(ln in reg for ln in own):
        refuse("main already holds the unit's own register entry")
    for p in dp.get("files_absent", []):
        if run(["git", "-C", d, "cat-file", "-e", f"HEAD:{p}"]).returncode == 0:
            refuse(f"main already holds {p}")
    if git(d, "ls-tree", "--name-only", "HEAD", c.ed, c.em, c.er).strip():
        refuse(f"main already holds {c.ed} or {c.em}, or its reviewers' directory {c.er}")
    st = dp.get("settings_contiguous")
    if st:
        nums = [int(n) for n in PS_ROW.findall(show(d, "HEAD", st["file"]) or "")]
        if sorted(nums) != list(range(1, st["through"] + 1)):
            refuse(f"main's provisional settings are not PS-1..PS-{st['through']}, contiguous (highest "
                   f"{max(nums or [0])}, {len(nums)} rows)")
    sealed_main = set(tree_attr_at(d, "HEAD", "tools/session.py", "SEALED"))
    moves = set(dp.get("sealed_moves", []))
    tip_moves = sealed_main & set(names(d, c.mb, c.tip))
    if tip_moves != moves:
        refuse(f"the tip moves the sealed paths {sorted(tip_moves)}, not the {sorted(moves)} the manifest admits")
    if moves and c.m["basis"]["kind"] != "founder":
        refuse("a sealed path may move under founder, never under unattended")
    if moves and sealed_main & set(names(d, c.base, "HEAD")):
        refuse(f"main moved a sealed path since {c.base[:9]}, so the unit's seal must be re-derived first")
    for spec in dp.get("requires_import", []):
        mod, _, ver = spec.partition("==")
        p = run(["python3", "-P", "-c", f"import {mod}; print({mod}.__version__)"])
        if p.returncode or p.stdout.strip() != ver:
            if c.real:
                refuse(f"this python3 does not import {spec}, so the gate's oracle would fail on import")
            c.say(f"DRY: this python3 does not import {spec}; a real run refuses")


def substance(c: Ctx) -> None:
    """The field rule over every hand-typed field (manifest.check_fields); each quotation checked against the tip's
    files and against every report the landing takes, in either lane."""
    d, r = c.clone, c.m["records"]
    corpus = [norm(t or "") for t in show_many(d, c.tip, names(d, c.mb, c.tip))]
    reports = [x["path"] for x in r["lane"]] + [r["final_maker"]["path"]] + ([r["signing_door"]["path"]] if r.get("signing_door") else [])
    corpus += [norm(redact((c.hand / p).read_text(encoding="utf-8"))[0]) for p in reports if (c.hand / p).is_file()]
    ls = git(d, "ls-tree", "-r", "--name-only", "HEAD", "exchange").split("\n")
    show_many(d, "HEAD", [p for p in ls if "RULINGS_" in p])        # one process for every rulings file rule 36 reads
    check_fields(c.m, corpus, rulings_at(d, "HEAD", ls, show), resolver(c))


def resolver(c: Ctx):
    """exists(path, line): a `path:line` cite resolves on main or at the tip."""
    d, trees = c.clone, {}

    def exists(path, line):
        if "/" not in path:            # a bare file name: some file of that name, on main or at the tip
            for rev in ("HEAD", c.tip):
                trees.setdefault(rev, git(d, "ls-tree", "-r", "--name-only", rev).split("\n"))
            path = next((p for rev in trees for p in trees[rev] if p.rsplit("/", 1)[-1] == path), path)
        for rev in ("HEAD", c.tip):
            t = show(d, rev, path)
            if t is not None and line <= t.count("\n") + 1:
                return True
        return False
    return exists


# ---- the register entry's generated lines and the text lint (ruling 278's engine) -----------------
def own_register(c: Ctx):
    """The unit's register addition over the merge base, and the tip's line number of its first line; ("", 0) when the
    tip adds nothing or does not only append (`merge.register_append` refuses that)."""
    rb, rt = show(c.clone, c.mb, REGISTER) or "", show(c.clone, c.tip, REGISTER) or ""
    return (rt[len(rb):], rb.count("\n") + 1) if rt.startswith(rb) and rt != rb else ("", 0)


def register_entry(c: Ctx) -> None:
    """(b) When the unit's register addition heads an entry (`## <number>`), a Commits, Doors, Revert or Digest line in
    it, in any shape `texts.mechanical` reads: a Revert line not in the reviewed-reversal form (`texts.REVIEWED`, and no
    `git revert`) refuses; and a line disagrees with its generated one, and refuses, when it is not byte for byte one of
    the lines `texts.register_lines` writes for this entry."""
    from .facts import facts
    from .texts import REVIEWED, mechanical, register_lines
    x, first = own_register(c)
    heading = next((h[3:] for h in x.split("\n") if re.match(r"^## \d+", h)), None)
    if heading is None:
        return
    gen = register_lines(c, facts(c), heading)
    for i, ln in enumerate(x.split("\n")):
        kind = mechanical(ln)
        if kind == "Revert" and ("git revert" in ln or not REVIEWED.search(ln)):
            refuse(f"{REGISTER}:{first + i} is a hand-typed Revert line not in the reviewed-reversal form (a reviewed pull "
                   "request takes back the code; the entry, its landing note and every append-only line stay): the engine "
                   "writes the Revert line, so delete it")
        if kind and ln not in gen:
            refuse(f"{REGISTER}:{first + i} is a hand-typed {kind} line that disagrees with the one the engine "
                   "generates (byte for byte): the engine writes it, so delete it")


#: A wording-ledger row's class, by the rule that matched (`lint`).
LEDGER_CLASS = {"S": "sha", "R36": "ruling", "P": "cite", "U": "universal"}


def lint(c: Ctx) -> list:
    """(c) The text lint over the hand's words: the manifest's fields (`fields`), the committed manifest's comment lines
    (read from its raw text; a comment after a value on the same line is not read), and the unit's register addition
    but the lines `texts.mechanical` reads (`register_entry` checks those). Sentence by sentence, quoted spans set aside
    (double-quoted ones only, for S), it finds `NARRATION` (N1-N9), a sha's shape (S), a ruling no rulings file on main
    heads (R36), a `path:line` that does not resolve (P), and a universal or absence word (`UNIVERSAL`) with no witness
    resolving at the tip (a `test_` name defined there, or a resolving `path:line`; U). No finding refuses: it returns one
    wording-ledger row per finding, `path`, `line`, `class` and `rule` tab-separated, which `texts.generate` writes to the
    package as `wording-ledger.tsv`. For a finding in a manifest field that `manifest.fields` names, `line` is n, the
    number of the committed manifest's line that holds the field's value whole (that line, read alone as TOML, or as one
    element of an array, yields the value under its key), or, only where the value spans more than one line, the
    field's name: `[unit].<key>`, `[basis].<key>`, `[substance].<key>`, `[[basis.cites]][<i>].what`,
    `[records].not_carried[<i>].why` or `[[decisions]][<i>].disposition`, where `<i>` is the entry's 0-based position
    in its array. A comment line's or a register line's `line` is its line number."""
    from .manifest import DOUBLE_QUOTED, NARRATION, PATH_LINE, QUOTED, SHA_SHAPE, UNIVERSAL
    from .texts import mechanical
    from .facts import rulings
    exists, ruled, d = resolver(c), rulings(c), c.clone
    rel = f"{MANIFESTS}/{Path(c.m['_path']).name}"
    src = committed_manifest(c, rel) or ""          # the committed manifest, `bound`'s; the field and comment rows number it
    at, seen = field_lines(src), {}
    arrays = {"[[basis.cites]]": (("basis", "cites"), "what"), "[records].not_carried": (("records", "not_carried"), "why"),
              "[[decisions]]": (("decisions",), "disposition")}

    def place(name, value):
        """A field's `line`, found by its table, key and entry position, never by its text (two entries may hold equal
        text); where no one line holds the value, its name, with the entry's position for an array's entry."""
        head = name.split(" ")[0]
        if head in arrays:
            seen[head] = i = seen.get(head, -1) + 1             # `fields` lists an array's entries in their order
            path, form = arrays[head][0] + (i, arrays[head][1]), f"{head}[{i}].{arrays[head][1]}"
        else:
            table, _, key = head[1:].partition("].")
            path, form = (table, key), head
        n, v = at.get(path, (0, None))
        # ponytail: a value the committed bytes do not hold takes its name; `bound` refuses that case before `lint` on
        # every route, so only a caller that skips `bound` sees it; raise there if such a caller ever needs the line
        return n if n and v == value else form
    units = [[((rel, place(name, text)), text)] for name, text, *_ in fields(c.m)]
    block = []
    for n, ln in enumerate(src.split("\n") + [""], 1):
        if re.match(r"^\s*#", ln):
            block.append(((rel, n), re.sub(r"^\s*#+\s?", "", ln)))
        elif block:
            units.append(block)
            block = []
    x, first = own_register(c)
    units += [[((REGISTER, first + i), ln)] for i, ln in enumerate(x.split("\n")) if ln.strip() and not mechanical(ln)]
    tests = {}

    def witnessed(s):
        for p in PATH_LINE.findall(s):
            path, _, line = p.partition(":")
            if exists(path, int(line.split("-")[0])):
                return True
        for t in re.findall(r"\btest_\w+", s):
            if t not in tests:
                tests[t] = run(["git", "-C", d, "grep", "-q", "-E", rf"^[[:space:]]*(async[[:space:]]+)?def {t}\(", c.tip, "--"]).returncode == 0
            if tests[t]:
                return True
        return False
    rows = []
    for parts in units:
        text, starts = "", []
        for loc, t in parts:                    # wrapped lines joined, each sentence located at the line it opens on
            starts.append((len(text), loc))
            text += t + " "
        for m in re.finditer(r"\S.*?(?:[.!?](?=\s)|$)", text, re.S):
            s, (path, line) = m.group(0).strip(), max((a for a in starts if a[0] <= m.start()), key=lambda a: a[0])[1]
            masked = QUOTED.sub(" ", s)
            found = [f"N{k}" for k, rx in enumerate(NARRATION, 1) if rx.search(masked)]
            found += ["S"] if SHA_SHAPE.search(DOUBLE_QUOTED.sub(" ", s)) else []
            found += ["R36"] if any(int(r) not in ruled for ref in RULING_REF.finditer(masked)
                                    for r in re.findall(r"\d+", ref.group(1))) else []
            found += ["P"] if any(not exists(p.partition(":")[0], int(p.partition(":")[2].split("-")[0]))
                                  for p in PATH_LINE.findall(masked)) else []
            found += ["U"] if UNIVERSAL.search(masked) and not witnessed(s) else []
            rows += [f"{path}\t{line}\t{LEDGER_CLASS.get(r, 'narration')}\t{r}" for r in found]
    return rows


def field_lines(text: str) -> dict:
    """{path: (n, value)} for each value that line n of the manifest's text `text` holds whole: that line, read alone as
    TOML under its `[table]` or `[[table]]` heading, or as one element of an array, yields the value. A path is the keys
    and 0-based array positions that reach the value in the parsed manifest (`("decisions", 1, "disposition")`). A
    value written over more than one line has no path here."""
    import tomllib
    # ponytail: a `[a.b]` heading after a `[[a]]` entry is read as its own table, not as that entry's sub-table, and a
    # line holding several array entries places each of them on that line; a TOML reader that reports positions if a
    # manifest is ever written in either shape
    key = r"""(?:[\w-]+|"[^"\n]*"|'[^'\n]*')(?:\s*\.\s*(?:[\w-]+|"[^"\n]*"|'[^'\n]*'))*"""

    def leaves(x, p):
        if isinstance(x, dict):
            for k, y in x.items():
                yield from leaves(y, p + (k,))
        else:
            yield p, x

    def entries(d, p):                        # the array at `p` in a parsed prefix (`p` relative to the prefix's root)
        for k in p:
            d = d[k]
        return len(d)
    out, at, seen, ls, i = {}, (), {}, text.split("\n"), 0
    while i < len(ls):
        ln, i = ls[i], i + 1
        h = re.match(rf"\s*(\[\[?)\s*({key})\s*\]\]?\s*(?:#.*)?$", ln)
        if h:                                 # a [table] heading, or the next entry of a [[table]] array
            t = next(leaves(tomllib.loads(h.group(2) + " = 0"), ()))[0]
            if h.group(1) == "[[":
                seen[t] = seen.get(t, -1) + 1
            at = t + ((seen[t],) if h.group(1) == "[[" else ())
            continue
        if not re.match(rf"\s*{key}\s*=", ln):
            continue
        j = i                                 # the value ends on the first line that completes it as TOML
        while True:
            try:
                parsed = tomllib.loads("\n".join(ls[i - 1:j]))
                break
            except tomllib.TOMLDecodeError:
                if j == len(ls):
                    return out
                j += 1
        for p, v in leaves(parsed, at):
            if j == i:
                out[p] = (i, v)
            if not isinstance(v, list):
                continue
            done, spans = 0, False            # entries complete by the last line that closes the array as TOML
            for L in range(i, j + 1):
                try:
                    now = len(v) if L == j else entries(tomllib.loads("\n".join(ls[i - 1:L]) + "\n]"), p[len(at):])
                except (tomllib.TOMLDecodeError, KeyError, TypeError):
                    spans = True              # an entry is open across this line
                    continue
                for e in range(done + spans, now):      # the open entry, if any, spans lines; the rest are whole on L
                    out.update((q, (L, x)) for q, x in leaves(v[e], p + (e,)) if isinstance(v[e], dict))
                done, spans = now, False
        i = j
    return out


def base_records(c: Ctx) -> None:
    """A records-lane part: main, clean, the origin anchored, no PR open, its basis's line on main, the pins."""
    d = c.clone
    if git(d, "branch", "--show-current").strip() != "main":
        refuse("not on main")
    if git(d, "status", "--porcelain").strip():
        refuse("tree dirty")
    if (d / ".git" / "MERGE_HEAD").exists():
        refuse("a merge is already in progress")
    c.head = git(d, "rev-parse", "HEAD").strip()
    origin(c)
    name = Path(c.m["records"]["final_maker"]["path"]).name     # the code lane's directory, found on main by that report
    hits = sorted({p.split("/")[2] for p in git(d, "ls-tree", "-r", "--name-only", "HEAD", "evidence/makers").split("\n")
                   if p.endswith("/" + name) and p.split("/")[2].startswith(c.u["id"].lower() + "-")})
    if len(hits) != 1:
        refuse(f"the code lane is not on main once under evidence/makers/{c.u['id'].lower()}-<date>/ ({len(hits)} found)")
    c.edir = hits[0]
    c.ed, c.em, c.er = f"evidence/doors/{c.edir}", f"evidence/makers/{c.edir}", f"evidence/reviewers/{c.edir}"
    inputs(c)


def pre(c: Ctx) -> None:
    inputs(c), base(c), bound(c), origin(c), cites(c), deps(c), substance(c)
