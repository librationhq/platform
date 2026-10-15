"""The driver: `python3 -m tools.landing <check|dry|run|gate|records> --manifest M --clone C --hand H [--out DIR]`.

check    every pre-merge refusal, read-only.
dry      the merge, the carry and the texts in a temporary shared clone; nothing written in <clone>;
         the generated texts, the wrapped banner and DRY-STAMP.json written to --out for a door to read.
run      the same pass again in a temporary clone, compared with the dry run's (refuses if the date,
         main, the manifest or any text moved), then the real write in <clone>: the merged tree and the
         carried records staged, the banner and the log entry unstaged — one squash-ready commit.
gate     the load hold, Docker, scripts/land.sh in the foreground with its capture, CI by the raw API,
         the ruling-13 state printed. Never merges.
records  after the code PR merged: records-lane part K built in <clone>, its message to --out.
"""
import argparse
import importlib.util
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

import tools.landing as landing
from . import REGISTER, Refused, git, names, refuse, run, sha256, show
from . import carry, checks, facts, gate, manifest, merge, texts, write


def today() -> str:
    return time.strftime("%Y-%m-%d")      # the local clock; the texts' date is read here, never typed


def manifest_digest(m) -> str:
    keep = json.loads(json.dumps({k: v for k, v in m.items() if k != "_path"}, sort_keys=True, default=str))
    keep.get("records", {}).pop("signing_door", None)
    return sha256(json.dumps(keep, sort_keys=True))


def package_digest(texts_: dict) -> str:
    return sha256("".join(k + "\0" + texts_[k] for k in sorted(texts_)))[:16]


def tree_pii(w):
    spec = importlib.util.spec_from_file_location("pii_of_the_tree", Path(w) / "packages/spine/pii.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.non_fictional_pii


def prepare(c) -> None:
    checks.pre(c)
    ls = git(c.clone, "ls-tree", "-r", "--name-only", "HEAD", "exchange").split("\n")
    missing = texts.ENGINE_RULINGS - manifest.rulings_on(c.clone, "HEAD", ls, show)
    if missing:
        refuse(f"the generated texts cite rulings {sorted(missing)}, which no rulings file on main heads (rule 36)")
    for f, n, want in texts.TEMPLATE_CITES:
        lines = (show(c.clone, "HEAD", f) or "").split("\n")
        if len(lines) < n or not lines[n - 1].startswith(want):
            refuse(f"{f}:{n} does not open {want!r} (rule 36)")
    c.facts["entry"] = facts.register_number(c)


def basis_reads(c, w, msg_path, records=False) -> None:
    """T14/T15: the tree's own check_landing reads exactly the basis the manifest declares."""
    p = run(["python3", "-I", "-B", Path(w) / "evals/check_landing.py", "--message", msg_path])
    if p.returncode:
        refuse("check_landing.py --message reads no basis in the message")
    want = (c.m["records"].get("basis") if records else None) or c.m["basis"]
    if not p.stdout.strip().startswith(f"founder {want['date']}" if want["kind"] == "founder" else "unattended"):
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
    merge.after(c, w, wrote)
    f = facts.facts(c)
    real, ph = texts.generate(c, f, lane), texts.generate(c, f, plane)
    info = write.write(c, w, real["banner.txt"], real["log-entry.txt"], tree_pii(w))
    size = carry.diff_bytes(w)
    capline = carry.cap_line(size, lane["cap"], 1)     # the code PR is one diff: over the cap is ruling 290's remainder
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
        if st["package"] not in (c.hand / sd["path"]).read_text(encoding="utf-8"):
            refuse(f"the signing door's report does not name the package it read (PACKAGE {st['package']})")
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
        stamp.write_text(json.dumps({"date": c.today, "base": c.head, "manifest": manifest_digest(c.m), "package": pkg,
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
    res = one_pass(c, c.clone, out / "run")       # the real write, the same pass in <clone>
    for k, v in res["real"].items():
        (out / "run" / k).write_text(v, encoding="utf-8")
    print(f"READY — {c.u['id']} staged in {c.clone} on main at {c.head[:9]}; {res['capline']}. Next: python3 -m "
          f"tools.landing gate --manifest {c.m['_path']} --clone {c.clone} --hand {c.hand} --out {out}")
    return 0


def records(c, k: int) -> int:
    checks.base_records(c)
    lane = carry.lanes(c)
    if not 1 <= k <= len(lane["parts"]):
        refuse(f"there is no records part {k}; the lane has {len(lane['parts'])}")
    for rp in lane["code"]:
        if git(c.clone, "rev-parse", "-q", "--verify", f"HEAD:{carry.dest(c, rp)}", ok=(0, 1)).strip() != \
                git(c.clone, "hash-object", "--stdin", input=carry.carried_bytes(rp)).strip():
            refuse(f"the code lane has not landed: {carry.dest(c, rp)} is not on main at its carried bytes")
    for j, part in enumerate(lane["parts"], 1):
        on = [run(["git", "-C", c.clone, "cat-file", "-e", f"HEAD:{carry.dest(c, rp)}"]).returncode == 0 for rp in part]
        if j < k and not all(on):
            refuse(f"records part {j} has not landed; parts land in order")
        if j == k and any(on):
            refuse(f"records part {k} is already on main")
    out = Path(c.out) / f"records-{k}"
    for w in (None, c.clone):
        out.mkdir(parents=True, exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix="records.", dir=out)) if w is None else None
        try:
            ww = shared_clone(c, root) if w is None else w
            carry.records_part(c, ww, lane, k)
            size = carry.diff_bytes(ww)
            capline = carry.cap_line(size, lane["cap"], len(lane["parts"][k - 1]))
            t = texts.records_texts(c, lane, k, capline)
            write.append_entry(c, ww, t["log-entry.txt"])
            out.mkdir(parents=True, exist_ok=True)
            for name, v in t.items():
                (out / name).write_text(v, encoding="utf-8")
            basis_reads(c, ww, out / "land-msg.txt", records=True)
        finally:
            if root:
                shutil.rmtree(root, ignore_errors=True)
    print(f"READY — records part {k} of {len(lane['parts'])} staged in {c.clone}; {capline}. Its message: {out / 'land-msg.txt'}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.landing", description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=["check", "dry", "run", "gate", "records"])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--clone", required=True, help="a fresh clone of main, on main")
    ap.add_argument("--hand", required=True, help="the hand's checkout, where the unit's reports are saved")
    ap.add_argument("--out", help="where the generated texts are written (dry, run, gate, records)")
    ap.add_argument("--part", type=int, default=1, help="records: which part of the records lane")
    a = ap.parse_args(argv)
    show.cache_clear()
    landing._names.cache_clear()
    try:
        if a.command != "check" and not a.out:
            refuse(f"{a.command} needs --out")
        c = checks.Ctx(manifest.load(a.manifest), Path(a.clone).resolve(), Path(a.hand).resolve(), today(),
                       real=a.command in ("run", "gate", "records"), out=a.out)
        if a.command == "gate":
            return gate.gate(c, Path(a.out) / "run" / "land-msg.txt", Path(a.out) / "run" / "land-capture.txt")
        if a.command == "records":
            return records(c, a.part)
        return land(c, a.command)
    except Refused as e:
        print(f"REFUSE: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
