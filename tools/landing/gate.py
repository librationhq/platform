"""The gate and after: the hold (another gate's oracle, Docker; no load ceiling), `scripts/land.sh` in the
foreground with its capture, then CI read by the raw API (THE_HANDOFF §4.5) with the
check-run names derived from the workflow files, never typed — and the ruling-13
state printed: the suite, the signer, the basis. It runs no `git merge`. The `scripts/land.sh` it runs is the merged
tree's own; as main holds it, land.sh commits on a branch, pushes that branch and opens the pull request, and merges
nothing. The hand merges the pull request.

A26 (the founder's ruling; root's reading in its record): before land.sh runs, the gate recomputes the unit's selection
(`selection.compute`) over the clone's HEAD and the run's stamped tree, and refuses unless it is byte for byte the one
`run` stamped (and so the one the signing door read in the package). A narrowed selection is written to
`.git/landing-selection.txt` and handed to land.sh through its one A26 seam (`LAND_SELECTION`), with the sha256 of the
bytes written (`LAND_SELECTION_SHA256`, land.sh's environment, which the unit's code cannot change); land.sh reads it
before its web legs and runs that copy in place of the full oracle's line alone; land.sh itself still binds, commits,
pushes and opens its PR. A widened selection runs land.sh exactly as before, with both variables removed from its
environment. The capture reading accepts, for each route, only that route's own success form, and for a narrowed run
only land.sh's seam line naming the sha256 and the entry count the gate wrote; the merge reading after the pull request opens (CI on its head, every check
run derived from the workflows `completed|success`, the signing door SAFE, the basis read) is unchanged, and a narrowed
run's local GREEN never counts toward it.
"""
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

from . import SLUG, landing_tree, last_line, refuse, run, sha256
from . import checks, selection


def interpreter(ln: str) -> bool:
    """A `ps -axo args=` line's executable is a Python interpreter: the executable is its first word, or a longer
    leading run of its whitespace-separated words that is an existing file (an interpreter whose own path holds
    whitespace), and its basename contains `python` or begins `pypy`, in any case (`python3.13t`, `python3.7m`,
    `python3.12-dbg`, `pypy3`, `ipython3`, `bpython`, `micropython`, `cpython3`, Homebrew's re-exec'd
    `…/Python.app/Contents/MacOS/Python`). Seeing too much makes the gate wait, the safe side."""
    words = ln.split()
    return any(("python" in os.path.basename(run_).lower() or os.path.basename(run_).lower().startswith("pypy"))
               and (k == 1 or os.path.isfile(run_))
               for k, run_ in ((k, " ".join(words[:k])) for k in range(1, len(words) + 1)))


def oracle_running() -> bool:
    """Another gate's oracle on this host: a line of `ps -axo args=` whose executable is a Python interpreter
    (`interpreter`) and which names `evals/run_evals.py`. A process that only names the path (a shell, `pgrep -f`,
    `awk`, an editor) is no oracle; an unreadable process table refuses."""
    # ponytail: an interpreter whose basename neither contains python nor begins pypy (graalpy, pyston) and the
    # instant before an env launcher execs its interpreter (`/usr/bin/env python3 …`) are not seen, nor (as before) an
    # oracle in a container, one run as `-m evals.run_evals` or one run from inside evals/; a launcher-name list or a
    # container probe if they bite.
    p = run(["ps", "-axo", "args="])
    if p.returncode:
        refuse(f"ps exited {p.returncode}: the process table is unreadable, so another gate's oracle cannot be ruled out")
    return any(ln.split() and "evals/run_evals.py" in ln and interpreter(ln) for ln in p.stdout.split("\n"))


def hold(c) -> None:
    # no load, CPU or headroom ceiling: the windows' load hold rested on ruling 284, which rules session pacing, not load
    if oracle_running():
        refuse("another gate's oracle is running on this host (a Python interpreter on evals/run_evals.py): the gate "
               "waits (the rule the hand keeps for a quiet host, which ruling 288 names)")
    if run(["docker", "info"]).returncode:
        refuse("Docker is not running: the oracle's databases would red the gate at minute nine (THE_HANDOFF §4.3)")


def check_run_names(repo) -> list:
    """Every job name of every pull-request workflow, a `${{ matrix.X }}` expanded over its list. Read line by
    line (a top-level `on:` block naming `pull_request`, then each job's own `name:` and flow-list matrix)."""
    out = []
    for wf in sorted(Path(repo, ".github/workflows").glob("*.yml")):
        lines = wf.read_text(encoding="utf-8").split("\n")
        on, jobs = [], {}
        top, job = None, None
        for ln in lines:
            if ln and not ln[0].isspace() and not ln.startswith("#"):
                top = ln.split(":", 1)[0].strip().strip("'\"")
                if top == "on" and ln.split(":", 1)[1].strip():
                    on.append(ln.split(":", 1)[1])            # `on: [push, pull_request]` or `on: pull_request`
                continue
            if top == "on":
                on.append(ln)
            elif top == "jobs":
                m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", ln)
                if m:
                    job = jobs.setdefault(m.group(1), [])
                elif job is not None:
                    job.append(ln)
        if not any(re.search(r"\bpull_request\b", x) for x in on):
            continue
        for block in jobs.values():
            name = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in block if re.match(r"^    name:", ln)), None)
            if not name:
                continue
            var = re.search(r"\$\{\{\s*matrix\.(\w+)\s*\}\}", name)
            if var:
                vals = next((re.match(rf"^\s+{var.group(1)}: \[([^\]]*)\]", ln) for ln in block
                             if re.match(rf"^\s+{var.group(1)}: \[", ln)), None)
                if not vals:
                    refuse(f"{wf.name}: the matrix {var.group(1)} of {name!r} is not a flow list")
                out += [name.replace(var.group(0), v.strip()) for v in vals.group(1).split(",")]
            else:
                out.append(name)
    if not out:
        refuse("no pull-request workflow names a job")
    return sorted(out)


ROUTE_SAYS = {"narrowed": "land.sh's A26 seam runs the selection in place of the full oracle; CI's full run is the gate of record",
              "widened": "land.sh runs the full oracle, unchanged"}
#: land.sh's line when its A26 seam ran the selection (scripts/land.sh, step 4a).
SEAM_RAN = "-- 4a · A26 SEAM: the local step runs the engine's saved selection"


def seam_ran(seam: str) -> str:
    """land.sh's seam line for the seam text the gate wrote: its sha256 and its entry count (scripts/land.sh, step 4a)."""
    n = len([x for x in seam.split("\n")[3:] if x])
    return f"{SEAM_RAN} (sha256 {sha256(seam)}, {n} entries), NOT the full oracle."


def capture_state(text: str, route: str = "widened", seam: str = ""):
    """(result, BINDING HOLDS count, pull request). Widened: the oracle's last `RESULT:` word, as before. Narrowed: GREEN
    only when land.sh's seam line names the sha256 and the entry count of `seam`, the text the gate wrote (so the selection
    land.sh ran is the one the run stamped), the runner's verdict lines are exactly one `A26-SELECTION: GREEN`, and no
    `RESULT:` line shows the full oracle ran instead (a refused seam falls back to it, and the texts would be false)."""
    result = (re.findall(r"RESULT: ([A-Z]+)", text) or [None])[-1]
    pr = (re.findall(r"pull/(\d+)", text) or [None])[-1]
    if route == "narrowed":
        verdicts = [ln.strip() for ln in text.split("\n") if ln.lstrip().startswith("A26-SELECTION:")]
        ran = [ln.strip() for ln in text.split("\n") if ln.lstrip().startswith(SEAM_RAN)]
        ok = bool(seam) and ran == [seam_ran(seam)] and verdicts == ["A26-SELECTION: GREEN"] and result is None
        result = "GREEN" if ok else f"NOT-A26-GREEN (seam lines {ran}, verdicts {verdicts}, oracle {result})"
    return result, text.count("BINDING HOLDS"), pr


def check_runs(clone, pr: str) -> dict:
    p = run(["gh", "pr", "view", pr, "--repo", SLUG, "--json", "headRefOid", "-q", ".headRefOid"], cwd=clone)
    if p.returncode:
        refuse(f"gh pr view {pr} exited {p.returncode}")
    q = run(["gh", "api", f"repos/{SLUG}/commits/{p.stdout.strip()}/check-runs", "--paginate", "-q",
             '.check_runs[] | "\\(.name)|\\(.status)|\\(.conclusion)"'], cwd=clone)
    if q.returncode:
        refuse(f"gh api check-runs exited {q.returncode}")
    runs = {}
    for ln in q.stdout.split("\n"):
        if ln.count("|") >= 2:
            n, s, k = ln.rsplit("|", 2)
            runs[n] = f"{s}|{k}"
    return runs


def base_check_landing(c, message: Path) -> subprocess.CompletedProcess:
    """Main's own `evals/check_landing.py`, read from the base — never the merged tree's copy — over the message."""
    with tempfile.TemporaryDirectory() as t:
        src = run(["git", "-C", c.clone, "show", "HEAD:evals/check_landing.py"])
        if src.returncode:
            refuse("main holds no evals/check_landing.py to read the basis with")
        (Path(t) / "evals").mkdir()
        (Path(t) / "evals/check_landing.py").write_text(src.stdout, encoding="utf-8")
        return run(["python3", "-I", "-B", Path(t) / "evals/check_landing.py", "--message", message])


def gate(c, message: Path, capture: Path, digest: str, today: str, poll=60, timeout=3600) -> int:
    hold(c)
    if not message.is_file():
        refuse(f"no generated message: {message}; run the engine first")
    stamp = message.parent / "RUN-STAMP.json"
    if not stamp.is_file():
        refuse("no run stamp beside the message: run the engine first")
    st = json.loads(stamp.read_text(encoding="utf-8"))
    c.head = run(["git", "-C", c.clone, "rev-parse", "HEAD"]).stdout.strip()
    if st["base"] != c.head:
        refuse(f"main moved since the run ({st['base'][:9]} then, {c.head[:9]} now)")
    if st["date"] != today:
        refuse(f"the date changed since the run ({st['date']} then, {today} now): dry and run again")
    if st["manifest"] != digest:
        refuse("the manifest changed since the run")
    if sha256(message.read_text(encoding="utf-8")) != st["message"]:
        refuse("the message moved since the run wrote it")
    if st.get("tip") != c.tip:
        refuse(f"the tip changed since the run ({str(st.get('tip'))[:9]} then, {c.tip[:9]} now): pass the run's --tip")
    if os.environ.get("FOUNDER_HELD"):         # land.sh would hold those paths, so its commit is not the stamped tree
        refuse("FOUNDER_HELD is set: the gate's commit would differ from the stamped tree")
    if landing_tree(c.clone) != st.get("tree"):          # the bytes land.sh would commit are the run's (door 5146's A3)
        refuse("the staged tree changed since the run: the clone no longer holds the bytes the run produced")
    checks.origin(c)                     # D1–D7, the remote's main and no open PR, again, just before land.sh pushes
    if not run(["git", "-C", c.clone, "status", "--porcelain"]).stdout.strip():
        refuse("the clone holds no staged landing; run the engine first")
    b = base_check_landing(c, message)
    if b.returncode:
        refuse("main's own check_landing.py reads no basis in the message")
    rec = selection.compute(c.clone, c.head, st["tree"], selection.exempt_paths(c, c.clone))
    if sha256(selection.dumps(rec)) != st.get("selection"):
        refuse("the selection changed since the run: the tree or the code that selects no longer gives the selection the "
               "run stamped and the signing door read")
    print("\n".join("  " + ln for ln in selection.lines(rec)))
    env = {k: v for k, v in os.environ.items() if k not in ("LAND_SELECTION", "LAND_SELECTION_SHA256")}
    text = ""
    if rec["route"] == "narrowed":
        gd = run(["git", "-C", c.clone, "rev-parse", "--absolute-git-dir"])
        if gd.returncode:
            refuse(f"git rev-parse --absolute-git-dir exited {gd.returncode}")
        seam = Path(gd.stdout.strip()) / "landing-selection.txt"
        text = selection.seam(rec, c.head, st["tree"])
        seam.write_bytes(text.encode("utf-8"))
        env["LAND_SELECTION"], env["LAND_SELECTION_SHA256"] = str(seam), sha256(text)
    print(f"  route: {rec['route']} — {ROUTE_SAYS[rec['route']]}")
    land_sh = c.clone / "scripts/land.sh"
    print(f"  land.sh: the merged tree's own scripts/land.sh (sha256 {sha256(land_sh.read_bytes())[:16]}), as the windows "
          f"ran it; the basis read by main's own check_landing.py: {b.stdout.strip()[:120]}")
    with open(capture, "w", encoding="utf-8") as fh:
        subprocess.run([str(land_sh), str(message)], cwd=c.clone, stdout=fh, stderr=subprocess.STDOUT, env=env)
    result, binding, pr = capture_state(capture.read_text(encoding="utf-8", errors="replace"), rec["route"], text)
    print(f"  capture {capture.name}: RESULT: {result}, BINDING HOLDS ×{binding}, pull request {pr}")
    if result != "GREEN" or binding != 2 or not pr:
        refuse(f"the gate's capture is not one healthy run (RESULT: {result}, BINDING HOLDS {binding} times, PR {pr})")
    names = check_run_names(c.clone)
    start = time.monotonic()
    while True:
        runs = check_runs(c.clone, pr)
        if all(runs.get(n, "").startswith("completed|") for n in names) or time.monotonic() - start > timeout:
            break
        time.sleep(poll)
    green = all(runs.get(n) == "completed|success" for n in names)
    for n in names:
        print(f"  check run: {n} — {runs.get(n, 'absent')}")
    sd = c.m["records"].get("signing_door", {}).get("path")
    signed = bool(sd) and last_line((c.hand / sd).read_text(encoding="utf-8")) == "SAFE"
    print(f"  RULING 13 — suite: {'GREEN' if green else 'NOT GREEN'} ({len(names)} check runs from the workflows; "
          f"informational: a could-not-judge door does not block under the standing rule); signer: {sd if signed else 'NONE'}; "
          f"basis: {b.stdout.strip() or 'UNREADABLE'}")
    print("  The gate runs no `git merge`; the land.sh it ran is the merged tree's own, which as main holds it merges "
          "nothing: the hand merges the pull request, under THE_HANDOFF §4.6 and ruling 28, or does not.")
    if not (green and signed):
        refuse("ruling 13's three conditions do not all read as held; nothing to merge on this reading")
    return 0
