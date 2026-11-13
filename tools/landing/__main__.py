"""The driver: `python3 -m tools.landing <check|dry|run|gate|records> --manifest M --clone C --hand H [--out DIR]`.

check    every pre-merge refusal, read-only.
dry      the merge, the carry and the texts in a temporary shared clone; nothing written in <clone>;
         the generated texts, the wrapped banner and DRY-STAMP.json written to --out for a door to read.
run      the same pass again in a temporary clone, compared with the dry run's (refuses if the date,
         main, the manifest or any text moved), then the real write in <clone>: the merged tree and the
         carried records staged, the banner and the log entry unstaged — one squash-ready commit.
gate     the hold (another gate's oracle, Docker), the disclosure scan by main's scan module (`--accept-scan ID`
         admits a scan whose hits the hand judged benign; a walled path, a path holding a control character and
         an entry that resolves to no blob refuse always), scripts/land.sh in the foreground with its capture (its
         statespec leg left to CI's shard jobs unless the landing moves what defines them or the delegated module),
         CI by the raw API, the ruling-13 state printed. It runs no `git merge`; the land.sh it runs is the merged
         tree's own, which, as main holds it, commits on a branch, pushes that branch, opens a pull request for
         it and merges nothing; the hand merges the pull request.
records  after the code PR merged: records-lane part K built in <clone>, its message and RUN-STAMP.json to
         --out/records-K.
records --joint --manifest A [--manifest B ...] [--limit N]
         after the code PRs merged: one joint part built in <clone> from the owed reports of the landed units named,
         in that order, under carry.JOINT_LIMIT (N may lower it); its message and RUN-STAMP.json to --out/records-joint.
gate --part K, gate --joint --manifest A [--manifest B ...]
         the gate of a records part, given the options that named the part: it reads the part's message and stamp
         and binds them as it binds a code run's, then runs every step after the binding as for a code run.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

import tools.landing as landing
from . import REGISTER, Refused, git, landing_tree, names, refuse, run, sha256, show
from . import carry, checks, facts, gate, manifest, merge, merged, texts, write


def today() -> str:
    return time.strftime("%Y-%m-%d")      # the local clock; the texts' date is read here, never typed


manifest_digest = manifest.digest


def package_digest(texts_: dict) -> str:
    return sha256("".join(k + "\0" + texts_[k] for k in sorted(texts_)))[:16]


def part_of(cs, k) -> dict:
    """What a records stamp is a stamp of, and what its gate requires it to be: part K of one unit (`k`), or a joint
    part (`k` None) of the units named, in their order; each manifest's digest and tip in that order."""
    return {"kind": "records" if k else "joint", "units": [c.u["id"] for c in cs], "part": k,
            "manifests": [manifest_digest(c.m) for c in cs], "tips": [c.tip for c in cs]}


def records_stamp(cs, k, out: Path, msg: str) -> None:
    """The last act of a `records` or `records --joint` call that staged its part: the stamp its gate binds, beside the
    part's message (the date, main, what it is a stamp of, the message's sha256 and the tree land.sh would commit)."""
    # ponytail: the stamp is unsigned, as run's is: the gate binds it to the clone's tree and the message, never to its
    # writer; a keyed digest over the stamp if a stamp's writer must ever be bound.
    (out / "RUN-STAMP.json").write_text(json.dumps({**part_of(cs, k), "date": cs[0].today, "base": cs[0].head,
                                                    "message": sha256(msg), "tree": landing_tree(cs[0].clone)}, indent=1),
                                        encoding="utf-8")


def capture_path(c, out) -> Path:
    """The gate's capture, named in the `land-capture-*.txt` form THE_HANDOFF's capture counts glob
    (`exchange/THE_HANDOFF.md:1086`)."""
    return Path(out) / "run" / f"land-capture-{c.u['id'].lower()}.txt"


def prepare(c) -> None:
    checks.pre(c)
    missing = texts.ENGINE_RULINGS - set(facts.rulings(c))
    if missing:
        refuse(f"the generated texts cite rulings {sorted(missing)}, which no rulings file on main heads (rule 36)")
    for f, n, want in texts.TEMPLATE_CITES:
        lines = (show(c.clone, "HEAD", f) or "").split("\n")
        if len(lines) < n or not lines[n - 1].startswith(want):
            refuse(f"{f}:{n} does not open {want!r} (rule 36)")
    c.facts["entry"] = facts.register_number(c)
    if manifest.hand(c.m) == "codex":       # a Codex message's co-author is read from main's history before any pass
        texts.codex_address(c)


def basis_reads(c, w, msg_path, records=False) -> None:
    """T14/T15: the tree's own check_landing reads exactly the basis the manifest declares."""
    p = run(["python3", "-I", "-B", Path(w) / "evals/check_landing.py", "--message", msg_path])
    if p.returncode:
        refuse("check_landing.py --message reads no basis in the message")
    want = c.m["basis"]
    opening = ("founder " if records else f"founder {want['date']}" if want["kind"] == "founder" else "unattended")
    if not p.stdout.strip().startswith(opening):
        refuse(f"the message's basis does not open as the manifest declares: {p.stdout.strip()[:80]!r}")


def one_pass(c, w, out: Path) -> dict:
    """The merge, the carry and the texts in work tree `w`; returns the texts and the write's figures."""
    lane, plane = carry.lanes(c), carry.lanes(c, placeholder=True)
    merge.merge(c, w)
    # the records lane, guarded before anything is carried, against the merged tree's own code (J3's allowlist)
    carry.guard(c, w, [], {carry.dest(c, rp): carry.carried_bytes(rp) for rp in lane["records"]})
    wrote = carry.code_lane(c, w, lane)
    if REGISTER in names(w, c.mb, c.tip) and REGISTER not in c.facts["resolved"]:
        refuse("the unit changes the register, and no register-append row numbers its entry")
    merged.after(c, w, wrote)
    f = facts.facts(c)
    real, ph = texts.generate(c, f, lane), texts.generate(c, f, plane)
    if real["banner.txt"] != ph["banner.txt"]:
        refuse("the banner depends on the signing door's report, so the door would not read the banner that lands")
    info = write.write(c, w, real["banner.txt"], real["log-entry.txt"], carry.tree_pii(w))
    ph["banner-wrapped.txt"] = info["wrapped"]          # the wrapped bytes enter the PACKAGE digest
    size = carry.diff_bytes(w)
    capline = carry.size_line(size, lane, 1, code=lane["code"])     # the code PR: over the threshold refuses
    # door 7004's A2: the message is guarded as every carried file is, `_COMMIT_TRAILER`'s addresses set aside (and, for a
    # Codex manifest, its last line when that is the co-author line this pass wrote, `texts.guarded`), before it is
    # written; joining a wrapped heading can make a shape the guard never saw in the carried file
    carry.guard(c, w, [], {"land-msg.txt": texts.guarded(c, real["land-msg.txt"])})
    out.mkdir(parents=True, exist_ok=True)
    (out / "land-msg.txt").write_text(real["land-msg.txt"], encoding="utf-8")
    basis_reads(c, w, out / "land-msg.txt")
    return {"real": real, "ph": ph, "info": info, "capline": capline, "lane": lane}


def shared_clone(c, root: Path) -> Path:
    w = root / "m"
    p = run(["git", "clone", "-q", "--shared", c.clone, w])
    if p.returncode:
        refuse(f"git clone --shared exited {p.returncode}")
    return w


def land(c, mode: str) -> int:
    prepare(c)
    if mode == "check":
        print(f"CHECK: every pre-merge refusal passed for {c.u['id']} on main at {c.head[:9]}; register entry "
              f"{c.facts['entry']} is next; nothing written")
        return 0
    out = Path(c.out)
    stamp = out / "DRY-STAMP.json"
    if mode == "run":
        if not stamp.is_file():
            refuse("no dry run in --out: run dry first, and have the banner door read it")
        st = json.loads(stamp.read_text(encoding="utf-8"))
        if st["date"] != c.today:
            refuse(f"the date changed since the dry run ({st['date']} then, {c.today} now): dry again")
        if st["base"] != c.head:
            refuse(f"main moved since the dry run ({st['base'][:9]} then, {c.head[:9]} now)")
        if st["manifest"] != manifest_digest(c.m):
            refuse("the manifest changed since the dry run beyond its signing door")
        sd = c.m["records"].get("signing_door")
        if not sd:
            refuse("the real run needs [records].signing_door: the banner door's SAFE report on the dry run's package")
        signed = (c.hand / sd["path"]).read_text(encoding="utf-8")
        if not re.search(rf"^\W*PACKAGE {st['package']}\b", signed, re.M):
            refuse(f"the signing door's report carries no line `PACKAGE {st['package']}`: it did not quote the package it read")
        fm = Path(c.m["records"]["final_maker"]["path"]).name      # the texts say the final maker's is "the claim that door read"
        if fm not in signed:
            refuse(f"the signing door's report does not name the final maker's report, `{fm}`: the texts would say that door "
                   "read a claim it does not name")
        if st.get("tip") != c.tip:
            refuse(f"the tip changed since the dry run ({str(st.get('tip'))[:9]} then, {c.tip[:9]} now)")
        if st.get("final_maker") != c.facts.get("final_maker_sha"):
            refuse("the final maker's report changed since the dry run that pinned it")
    out.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="landing.", dir=out))
    try:
        res = one_pass(c, shared_clone(c, root), out / ("run" if mode == "run" else "dry"))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    pkg = package_digest(res["ph"])
    info = res["info"]
    if mode == "dry":
        for k, v in res["real"].items():
            (out / k).write_text(v, encoding="utf-8")
        (out / "banner-wrapped.txt").write_text(info["wrapped"], encoding="utf-8")
        stamp.write_text(json.dumps({"date": c.today, "base": c.head, "tip": c.tip, "final_maker": c.facts.get("final_maker_sha"),
                                     "manifest": manifest_digest(c.m), "package": pkg,
                                     "texts": {k: sha256(v) for k, v in res["ph"].items()}}, indent=1), encoding="utf-8")
        print(f"DRY RUN — nothing written in <clone>. Would insert {info['lines']} banner lines + 1 blank at fix_plan.md "
              f"line {info['at']}, directly under the Now anchor (longest line {info['longest']}); would append the "
              f"six-line entry after the log's line {info['log_after']}. The code PR: {res['capline']}. The records lane: "
              f"{len(res['lane']['records'])} reports in {len(res['lane']['parts'])} part(s).")
        print(f"PACKAGE {pkg} — the texts are in {out}; the signing door's report must quote this line.")
        return 0
    st = json.loads(stamp.read_text(encoding="utf-8"))
    moved = sorted(k for k, v in res["ph"].items() if sha256(v) != st["texts"].get(k))
    if moved or pkg != st["package"]:
        refuse(f"the texts moved since the dry run the door read: {moved}")
    try:                                          # the real write, the same pass in <clone>
        res = one_pass(c, c.clone, out / "run")
    except Refused as e:
        refuse(f"{e} — the real pass had begun writing in <clone>, which is left dirty; reset it (git reset --hard; "
               "git clean -fd) before the next run, which refuses a dirty tree")
    for k, v in res["real"].items():
        (out / "run" / k).write_text(v, encoding="utf-8")
    (out / "run" / "RUN-STAMP.json").write_text(json.dumps({"kind": "run", "date": c.today, "base": c.head, "tip": c.tip,
                                                            "manifest": manifest_digest(c.m),
                                                            "message": sha256(res["real"]["land-msg.txt"]),
                                                            "tree": landing_tree(c.clone)}, indent=1),
                                                encoding="utf-8")
    print(f"READY — {c.u['id']} staged in {c.clone} on main at {c.head[:9]}; {res['capline']}. Next: python3 -m "
          f"tools.landing gate --manifest {c.m['_path']} --clone {c.clone} --hand {c.hand} --out {out}")
    return 0


def admit(c) -> dict:
    """The checks either records form makes of one manifest, but `code_landed`'s; returns its lane (`carry.lanes`)."""
    if not c.m["records"].get("signing_door"):      # 6404 A4: a self tip's committed copy on main names none
        refuse("records needs the manifest run read, which names [records].signing_door; this manifest names none")
    checks.base_records(c)
    # 6342 B1, 6343 B1 and B2: records admits only a manifest whose digest is the one the code lane's README carries on
    # main (generated, and PACKAGE-bound, so the signing door read it); the --manifest may sit at any path.
    # ponytail: the binding is that README's line on main; a later landing that edits the README moves it. Read the
    # digest from the code landing's own commit if that ever matters.
    landed = re.search(r"^\*\*The unit's manifest\.\*\* .*?`([0-9a-f]{64})`", show(c.clone, "HEAD", f"{c.em}/README.md") or "", re.M)
    if not landed:
        refuse(f"{c.em}/README.md on main carries no manifest digest: the code lane did not land through this engine")
    if landed.group(1) != manifest_digest(c.m):
        refuse(f"the manifest's digest {manifest_digest(c.m)[:16]} is not the one the code lane's README carries on main "
               f"({landed.group(1)[:16]}): records admits only a manifest with the digest the code landing recorded")
    return carry.lanes(c)


def code_landed(c, lane) -> None:
    for rp in lane["code"]:
        if git(c.clone, "rev-parse", "-q", "--verify", f"HEAD:{carry.dest(c, rp)}", ok=(0, 1)).strip() != \
                git(c.clone, "hash-object", "--stdin", input=carry.carried_bytes(rp)).strip():
            refuse(f"the code lane has not landed: {carry.dest(c, rp)} is not on main at its carried bytes")


def records(c, k: int) -> int:
    out = Path(c.out) / f"records-{k}"
    (out / "RUN-STAMP.json").unlink(missing_ok=True)         # a call that refuses leaves no stamp of this part
    lane = admit(c)
    if not 1 <= k <= len(lane["parts"]):
        refuse(f"there is no records part {k}; the lane has {len(lane['parts'])}")
    code_landed(c, lane)
    for j, part in enumerate(lane["parts"], 1):
        on = [run(["git", "-C", c.clone, "cat-file", "-e", f"HEAD:{carry.dest(c, rp)}"]).returncode == 0 for rp in part]
        if j < k and not all(on):
            refuse(f"records part {j} has not landed; parts land in order")
        if j == k and any(on):
            refuse(f"records part {k} is already on main")
    for w in (None, c.clone):
        out.mkdir(parents=True, exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix="records.", dir=out)) if w is None else None
        try:
            ww = shared_clone(c, root) if w is None else w
            carry.records_part(c, ww, lane, k)
            ent = texts.records_entry(c, lane, k)
            write.append_entry(c, ww, ent)              # every write first: the size is measured after the last
            size = carry.diff_bytes(ww)
            capline = carry.size_line(size, lane, len(lane["parts"][k - 1]))
            t = {"log-entry.txt": ent, "land-msg.txt": texts.records_message(c, lane, k, capline)}
            carry.guard(c, ww, [], {"land-msg.txt": texts.guarded(c, t["land-msg.txt"])})      # door 7004's A2, as `one_pass` guards
            out.mkdir(parents=True, exist_ok=True)
            for name, v in t.items():
                (out / name).write_text(v, encoding="utf-8")
            basis_reads(c, ww, out / "land-msg.txt", records=True)
        finally:
            if root:
                shutil.rmtree(root, ignore_errors=True)
    records_stamp([c], k, out, t["land-msg.txt"])
    print(f"READY — records part {k} of {len(lane['parts'])} staged in {c.clone}; {capline}. Its message: {out / 'land-msg.txt'}. "
          f"Its gate: gate --part {k}, with the options that named it")
    return 0


def blob_id(text: str) -> str:
    data = text.encode("utf-8")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def joint(cs, limit: int) -> int:
    """records --joint: each manifest admitted as `records` admits it, then one part of their owed reports
    (`carry.joint_plan`), carried, measured and texted as a part is, under the limit."""
    (Path(cs[0].out) / "records-joint" / "RUN-STAMP.json").unlink(missing_ok=True)    # a call that refuses leaves no stamp
    ids = [c.u["id"] for c in cs]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        refuse(f"{i} is named twice: its reports would be carried twice")
    units = []
    for c in cs:
        lane = admit(c)
        code_landed(c, lane)
        got = re.search(r"in (\S+ pull requests?) after this one", show(c.clone, "HEAD", f"{c.em}/README.md") or "")
        if not got:
            refuse(f"{c.em}/README.md on main gives no count of records pull requests for the joint part to correct")
        units.append({"c": c, "lane": lane, "landed": got.group(1)})
    c0, cap = cs[0], units[0]["lane"]["cap"]
    if not 0 < limit <= min(carry.JOINT_LIMIT, cap):
        refuse(f"--limit {limit} is not a whole number of bytes from 1 to the joint limit, {landing.fmt(carry.JOINT_LIMIT)}, "
               f"and the CI door's {landing.fmt(cap)}-byte cap: an argument may lower the limit, never raise it")
    on = {ln.split("\t")[1]: ln.split()[2] for ln in git(c0.clone, "ls-tree", "-r", "HEAD", "evidence").split("\n") if ln}
    prefixes = tuple(landing.tree_attr(c0.clone, carry.CAP_FILE, carry.PREFIXES))
    for u in units:
        for rp in u["lane"]["records"]:
            d = carry.dest(u["c"], rp)
            if d.startswith(prefixes):          # the CI door reads no byte under its MANIFEST_PREFIXES
                refuse(f"{d} falls under the CI door's MANIFEST_PREFIXES, so the door would not read it")
            if d in on and on[d] != blob_id(carry.carried_bytes(rp)):
                refuse(f"{d} is on main at other bytes than its pin's")
    part = carry.joint_plan(units, limit, set(on))
    seen = {}
    for u, rp in part:
        b, d = blob_id(carry.carried_bytes(rp)), carry.dest(u["c"], rp)
        if b in seen:
            refuse(f"{rp['name']}'s carried bytes would ride this part twice, at {seen[b]} and {d}: a report is never carried twice")
        if b in on.values():
            refuse(f"{rp['name']}'s carried bytes already stand on main at {min(p for p, x in on.items() if x == b)}: a report "
                   "is never carried twice")
        seen[b] = d
    for u in units:                              # nothing dropped or added silently: every owed row, where it goes
        rides = [rp["name"] for x, rp in part if x is u]
        left = [rp["name"] for rp in u["owed"][:u["stop"]] if rp["name"] not in rides]
        whole = [rp["name"] for rp in u["owed"][u["stop"]:]]
        print(f"  {u['c'].u['id']}: {landing.plural(len(u['owed']), 'owed records-lane report')} of "
              f"{landing.fmt(len(u['lane']['records']))}; {landing.fmt(len(rides))} {'rides' if len(rides) == 1 else 'ride'} this part"
              + (f" ({landing.listing(rides)})" if rides else "") + f"; {landing.fmt(len(left))} left for a later joint part"
              + (f" ({landing.listing(left)})" if left else "")
              + (f"; {landing.fmt(len(whole))} left to the one-manifest form, as a report in their part of the lane is over "
                 f"the limit alone ({landing.listing(whole)})" if whole else ""))
    if not part:
        refuse("the joint part is empty: no named unit owes a report the joint form may carry"
               + ("; a report over the limit alone is left, with its part of the lane, to records --part"
                  if any(u["stop"] < len(u["owed"]) for u in units) else ""))
    out = Path(c0.out) / "records-joint"
    for w in (None, c0.clone):
        out.mkdir(parents=True, exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix="records.", dir=out)) if w is None else None
        try:
            ww = shared_clone(c0, root) if w is None else w
            readmes = carry.joint_readmes(part, set(on))
            for u, rows, rd, _ in readmes:
                carry.put(u["c"], ww, rows, rd)
            ent = texts.joint_entry(part, readmes)
            write.append_entry(c0, ww, ent)              # every write first: the size is measured after the last
            size = carry.diff_bytes(ww)
            if size > limit:
                refuse(f"this joint part's diff is {landing.fmt(size)} bytes, over its {landing.fmt(limit)}-byte limit: a "
                       "joint part over the limit refuses, whatever its file count")
            capline = (f"its diff, measured as the CI door measures it, is {landing.fmt(size)} bytes, against the joint part's "
                       f"{landing.fmt(limit)}-byte limit (the CI door's cap is {landing.fmt(cap)}), under it")
            t = {"log-entry.txt": ent, "land-msg.txt": texts.joint_message(part, readmes, capline)}
            carry.guard(c0, ww, [], {"land-msg.txt": texts.guarded(part[0][0]["c"], t["land-msg.txt"])})      # as `records` guards
            out.mkdir(parents=True, exist_ok=True)
            for name, v in t.items():
                (out / name).write_text(v, encoding="utf-8")
            basis_reads(c0, ww, out / "land-msg.txt", records=True)
        finally:
            if root:
                shutil.rmtree(root, ignore_errors=True)
    records_stamp(cs, None, out, t["land-msg.txt"])
    print(f"READY — a joint records part of {landing.plural(len(part), 'report')} from "
          f"{landing.plural(len(readmes), 'unit')} staged in {c0.clone}; {capline}. Its message: {out / 'land-msg.txt'}. "
          "Its gate: gate --joint, with the same --manifest options in the same order")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.landing", description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=["check", "dry", "run", "gate", "records"])
    ap.add_argument("--manifest", required=True, action="append", help="once; records --joint: once per unit, in order")
    ap.add_argument("--clone", required=True, help="a fresh clone of main, on main")
    ap.add_argument("--hand", required=True, help="the hand's checkout, where the unit's reports are saved")
    ap.add_argument("--out", help="where the generated texts are written (dry, run, gate, records)")
    ap.add_argument("--part", type=int, help="records: which part of the records lane (1 if not given); gate: that part's gate")
    ap.add_argument("--joint", action="store_true", help="records, gate: one joint part from several landed units' owed reports")
    ap.add_argument("--limit", type=int, help="records --joint: a limit below carry.JOINT_LIMIT")
    ap.add_argument("--tip", help='the unit\'s tip, for a manifest whose [unit].tip is "self": the branch\'s head on origin')
    ap.add_argument("--accept-scan", help="gate: the id of a disclosure scan whose every hit the hand judged benign")
    a = ap.parse_args(argv)
    show.cache_clear()
    landing._names.cache_clear()
    try:
        if a.command != "check" and not a.out:
            refuse(f"{a.command} needs --out")
        if a.joint:
            if a.command not in ("records", "gate") or a.part is not None or a.tip:
                refuse("--joint is a form of records and of its gate, which read no --part and no --tip")
            day = today()
            cs = [checks.Ctx(manifest.load(p), Path(a.clone).resolve(), Path(a.hand).resolve(), day, real=True, out=a.out)
                  for p in a.manifest]
            if a.command == "gate":
                if a.limit is not None:
                    refuse("--limit is read only by records --joint")
                msg = Path(a.out) / "records-joint" / "land-msg.txt"
                return gate.gate(cs[0], msg, msg.parent / capture_path(cs[0], a.out).name, None, day,
                                 accept=a.accept_scan, of=part_of(cs, None), signers=cs)
            return joint(cs, carry.JOINT_LIMIT if a.limit is None else a.limit)
        if len(a.manifest) > 1 or a.limit is not None:
            refuse("several --manifest, or a --limit, are read only by records --joint")
        m = manifest.load(a.manifest[0])
        if a.tip:
            if m["unit"]["tip"] != "self":
                refuse('--tip is admitted only for a manifest whose [unit].tip is "self"')
            if not manifest.HEX40.match(a.tip):
                refuse(f"--tip is not 40 hex: {a.tip}")
            m["unit"]["_tip"] = a.tip            # stamped and printed as the tip; the typed "self" stays the manifest's
        c = checks.Ctx(m, Path(a.clone).resolve(), Path(a.hand).resolve(), today(),
                       real=a.command in ("run", "gate", "records"), out=a.out)
        if a.command == "gate" and a.part is not None:       # a records part's gate: its own message and stamp
            msg = Path(a.out) / f"records-{a.part}" / "land-msg.txt"
            return gate.gate(c, msg, msg.parent / capture_path(c, a.out).name, manifest_digest(c.m), today(),
                             accept=a.accept_scan, of=part_of([c], a.part))
        if a.command == "gate":
            return gate.gate(c, Path(a.out) / "run" / "land-msg.txt", capture_path(c, a.out), manifest_digest(c.m), today(),
                             accept=a.accept_scan)
        if a.command == "records":
            return records(c, 1 if a.part is None else a.part)
        return land(c, a.command)
    except Refused as e:
        print(f"REFUSE: {e}")
        return 1
    except Exception as e:                         # fail closed, in one line, on anything the engine did not foresee
        print(f"REFUSE: the engine raised {type(e).__name__}: {' '.join(str(e).split())[:200]}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
