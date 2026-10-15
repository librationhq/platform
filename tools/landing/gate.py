"""The gate and after: the load hold (ruling 284), Docker, `scripts/land.sh` in the
foreground with its capture, then CI read by the raw API (THE_HANDOFF §4.5) with the
check-run names derived from the workflow files, never typed — and the ruling-13
state printed: the suite, the signer, the basis. It never merges: the hand merges.
"""
import os
import re
import subprocess
import time
from pathlib import Path

from . import LOAD_CEILING, SLUG, last_line, refuse, run


def load_1min() -> float:
    return os.getloadavg()[0]


def oracle_running() -> bool:
    """Another gate's oracle on this host (`evals/run_evals.py` in the process table)."""
    p = run(["ps", "-A", "-o", "command="])
    return any("evals/run_evals.py" in ln and "grep" not in ln for ln in p.stdout.split("\n"))


def hold(c) -> None:
    load = load_1min()
    if load >= LOAD_CEILING:
        refuse(f"the 1-minute load is {load:.2f}, {LOAD_CEILING:g} or more: the gate waits (ruling 284)")
    if oracle_running():
        refuse("another gate's oracle is running on this host (evals/run_evals.py): the gate waits (ruling 284)")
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


def capture_state(text: str):
    result = (re.findall(r"RESULT: ([A-Z]+)", text) or [None])[-1]
    pr = (re.findall(r"pull/(\d+)", text) or [None])[-1]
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


def gate(c, message: Path, capture: Path, poll=60, timeout=3600) -> int:
    hold(c)
    if not message.is_file():
        refuse(f"no generated message: {message}; run the engine first")
    if not run(["git", "-C", c.clone, "status", "--porcelain"]).stdout.strip():
        refuse("the clone holds no staged landing; run the engine first")
    with open(capture, "w", encoding="utf-8") as fh:
        subprocess.run([str(c.clone / "scripts/land.sh"), str(message)], cwd=c.clone, stdout=fh,
                       stderr=subprocess.STDOUT)
    result, binding, pr = capture_state(capture.read_text(encoding="utf-8", errors="replace"))
    print(f"  capture: RESULT: {result}, BINDING HOLDS ×{binding}, pull request {pr}")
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
    b = run(["python3", "-I", "-B", c.clone / "evals/check_landing.py", "--message", message])
    print(f"  RULING 13 — suite: {'GREEN' if green else 'NOT GREEN'} ({len(names)} check runs from the workflows); "
          f"signer: {sd if signed else 'NONE'}; basis: {b.stdout.strip() or 'UNREADABLE'}")
    print("  The engine never merges. The hand merges, under THE_HANDOFF §4.6 and ruling 28, or does not.")
    if not (green and signed and b.returncode == 0):
        refuse("ruling 13's three conditions do not all hold; nothing to merge")
    return 0
