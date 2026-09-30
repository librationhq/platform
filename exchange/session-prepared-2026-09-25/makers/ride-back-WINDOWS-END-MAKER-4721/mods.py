"""Run whole test modules one at a time (sequential, one container), from
the current directory (run.sh proves it is WT's root), each to its own
log; print one summary line per module: result line, exit code, wall.

usage: python3 mods.py <logdir> <module> [<module> ...]
"""
import pathlib
import subprocess
import sys
import time

logdir = pathlib.Path(sys.argv[1])
logdir.mkdir(parents=True, exist_ok=True)
for mod in sys.argv[2:]:
    log = logdir / f"{mod}.log"
    t0 = time.monotonic()
    with open(log, "wb") as f:
        rc = subprocess.run(
            [sys.executable, "-B", "-m", "unittest",
             f"packages.spine.tests.{mod}"],
            stdout=f, stderr=subprocess.STDOUT).returncode
    wall = time.monotonic() - t0
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    ran = next((ln for ln in reversed(lines) if ln.startswith("Ran ")), "?")
    verdict = next((ln for ln in reversed(lines)
                    if ln.startswith(("OK", "FAILED"))), "?")
    line = f"{mod}: {ran} · {verdict} · exit {rc} · wall {wall:.1f} s"
    print(line, flush=True)
    with open(logdir / "summary.txt", "a", encoding="utf-8") as s:
        s.write(line + "\n")
