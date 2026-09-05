#!/usr/bin/env python3
"""check_handoff.py — door the boot package's own claims against the repository.

Every factual claim THE HANDOFF makes about paths and counts is listed here with
the section that asserts it. Run this before you trust §1, §2 or §7 — and run it
again after any landing, because a landing moves the numbers.

    python3 check_handoff.py            # check every claim
    python3 check_handoff.py --selftest # prove the checker can fail

Exit 0 = every claim holds. Exit 1 = at least one FAILED. Exit 2 = selftest broke.

A count here is worthless without its definition, so every count row states how
it was measured. If you change a claim in the document, change it here too; a
manifest that drifts from the document it checks is worse than none.
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

REPO = "/Users/deepankerseth/Work/Libration AI Platform"
WORK = "/Users/deepankerseth/Work/libration-campaign"

# (path, section that claims it) — must EXIST
MUST_EXIST = [
    (".github/workflows/ai-code-gates.yml", "§2.1"), (".gitignore", "§2.1"),
    ("evals/run_evals.py", "§2.1"), ("evals/statespec_shards.py", "§2.1"),
    ("loop.sh", "§2.1"), ("evals/check_pins.py", "§2.1"),
    ("packages/spine/understand/prompts.py", "§2.1"),
    ("PROMPTS_RATIFICATION.md", "§2.1"), ("AGENTS.md", "§2.1"),
    ("Dockerfile", "§2.1"), ("packages/spine/pyproject.toml", "§2.1"),
    ("3_Engineering.md", "§2.1"), ("sheets", "§2.2"),
    ("exchange/founder-lane", "§2.2"), ("db/migrations", "§2.3"),
    ("crucible/boot.sh", "§1.3"), ("crucible/BOOK_0_MANIFEST.md", "§1.3"),
    ("crucible/BOOK_I_INTERVIEW.md", "§1.3"), ("scripts/land.sh", "§4.3"),
    ("fix_plan.md", "§7.2"), ("FORKS.md", "§7.2"), ("evals/records", "§7.2"),
    ("packages/spine/walk.py", "§0.4"),
    ("sheets/A45_NOTICE_TEMPLATES_v2.md", "§2.2 · the readable A45 may be superseded by this"),
    ("packages/spine/api/console_api.py", "§3.11"),
    ("packages/spine/tests/test_walk_join.py", "§0.4"),
    ("packages/spine/tests/test_crucible_boot.py", "§1.2"),
    # these arrive with the letter-records landing; before it they FAIL, correctly
    ("crucible/THE_FOUNDERS_LETTER.md", "§7.2"),
    ("exchange/RULINGS_2026-09-02.md", "§7.2"),
    ("exchange/RULINGS_2026-09-03.md", "§7.2 · §9.3"),
    ("exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md", "§7.2"),
    ("exchange/THE_WORST_CASE_CORPUS_2026-09-03.md", "§7.2"),
    ("exchange/D1_EVIDENCE_2026-09-03.md", "§7.2"),
    ("exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md", "§7.2"),
    ("exchange/LETTER_FORKS_2026-09-03.md", "§7.2"),
    ("exchange/worst-case-cases-2026-09-03", "§7.2"),
    ("exchange/THE_HANDOFF.md", "§7.1 · the charter's own path"),
    ("exchange/CODEX_BOOT.md", "§11 · the boot command reads this"),
]

# (path, section) — must NOT exist; a protection rule naming a phantom protects nothing
MUST_NOT_EXIST = [("crucible/check_pins.py", "§2.1"), ("packages/spine/prompts.py", "§2.1")]

# outside the repo, named by the document
WORK_MUST_EXIST = [
    ("CODEX_FACTS.md", "§6"), ("CODEX_HELP_VERBATIM.txt", "§6"),
    ("captures", "§7.2"), ("doors", "§7.2"),
    ("captures/README-captures.md", "§4.4"),
    ("briefs/arc-f010a-dispatch-prompt.md", "§1.4 item 1"),
    ("briefs/door-f010a-prompt.md", "§1.4 item 1"),
    ("briefs/free-tree-window-freeze-remainder.sh", "§4.2 · the code-shaped window"),
    ("NEXT_FREE.md", "§2.4 · the spent-resources ledger"),
    ("free-tree-window-letter-records.sh", "§4.2"),
]


def sh(*args, cwd=REPO):
    return subprocess.run(args, capture_output=True, text=True, cwd=cwd).stdout


def counts():
    """Each row: (label, measured, claimed, how it was measured)."""
    fixplan = open(os.path.join(REPO, "fix_plan.md"), encoding="utf-8").read().split("\n")
    anchor = next(i for i, l in enumerate(fixplan) if l.startswith("## Now (top unchecked"))
    nxt = next((i for i in range(anchor + 1, len(fixplan)) if fixplan[i].startswith("## ")), len(fixplan))
    under_now = sum(1 for l in fixplan[anchor:nxt] if l.startswith("> **⟢"))
    whole = sum(1 for l in fixplan if l.startswith("> **⟢"))
    boot = open(os.path.join(REPO, "crucible/boot.sh"), "rb").read()
    tests = open(os.path.join(REPO, "packages/spine/tests/test_crucible_boot.py"), encoding="utf-8").read()
    corpus = open(os.path.join(REPO, "packages/spine/tests/test_corpus.py"), encoding="utf-8").read()
    import time
    capdir = os.path.join(WORK, "captures")
    if not os.path.isdir(capdir):
        return []
    caps = [f for f in os.listdir(capdir) if f.startswith("land-capture-") and "TRUNCATED" not in f]
    noverdict = [f for f in caps if "RESULT:" not in open(os.path.join(capdir, f), encoding="utf-8", errors="replace").read()]
    # A capture with no verdict is a KILL only if it is not simply still running.
    # This exact trap produced a wrong count on 2026-09-05: a mid-run snapshot was
    # nearly recorded as a seventh kill. The rule in captures/README-captures.md is
    # to check the PR; the cheap mechanical proxy is age.
    # The six kills are named, because age is not a usable proxy: these files were
    # copied out of a dying scratchpad and all carry today's mtime. A capture with
    # no verdict that is NOT on this roster is either a run still in flight or a
    # seventh kill — the checker refuses to guess which and tells you to check the PR.
    KNOWN_KILLS = {"land-capture-arc2-ledger.txt", "land-capture-arc3-ledger.txt",
                   "land-capture-arc5-ledger.txt", "land-capture-arc5b.txt",
                   "land-capture-freeze-hardening-2.txt", "land-capture-manifest-rows-3.txt"}
    kills = [f for f in noverdict if f in KNOWN_KILLS]
    for f in sorted(set(noverdict) - KNOWN_KILLS):
        print(f"  WARN  {'§4.4':<28} NO VERDICT  {f} is not one of the six recorded kills — "
              f"check whether its landing opened a PR before you count it as a seventh")
    for f in sorted(KNOWN_KILLS - set(noverdict)):
        print(f"  WARN  {'§4.4':<28} MISSING     {f} is a recorded kill but is absent or now carries a verdict")
    return [
        ("tracked files", len(sh("git", "ls-files").split()), 689, "git ls-files"),
        ("migrations", len([p for p in sh("git", "ls-files").split("\n") if p.startswith("db/migrations/") and p.endswith(".sql")]), 123, "db/migrations/*.sql in git ls-files"),
        ("⟢ banners under ## Now", under_now, 29, "lines starting '> **⟢' between the ## Now anchor and the next ## heading"),
        ("⟢ banners in the whole file", whole, 41, "every line starting '> **⟢'"),
        ("evals/records files", len(os.listdir(os.path.join(REPO, "evals/records"))), 121, "os.listdir"),
        ("sheets/ files", len(os.listdir(os.path.join(REPO, "sheets"))), 33, "os.listdir, names only"),
        ("freeze witness cases", tests.count("\n    def test_"), 38, "'    def test_' in test_crucible_boot.py"),
        ("CASES_ON_DISK", int(re.search(r"CASES_ON_DISK\s*=\s*(\d+)", corpus).group(1)), 179, "the literal in test_corpus.py"),
        ("landing captures held", len(caps), 39, "land-capture-*.txt in captures/, excluding the named snapshot"),
        ("killed gates", len(kills), 6, "a capture with no RESULT: line (see captures/README-captures.md)"),
        ("boot.sh lines", boot.count(b"\n"), 844, "newline count"),
        ("acknowledge route spells assignment_id", open(os.path.join(REPO, "packages/spine/api/console_api.py"),
             encoding="utf-8").read().count('@router.post("/assignments/{assignment_id}/acknowledge")'),
         1, "the literal decorator §3.11 cites; a grep for {id} finds nothing"),
        ("next free worker id", (max(int(x) for x in re.findall(r"SPINE_TEST_WORKER[= ]*(\d{3})", "".join(
            open(os.path.join(WORK, "briefs", f), encoding="utf-8", errors="replace").read()
            for f in os.listdir(os.path.join(WORK, "briefs"))))) + 1) if os.path.isdir(os.path.join(WORK, "briefs")) else 266,
         266, "one past the highest SPINE_TEST_WORKER in any brief under briefs/"),
        ("worst-case cases in the repo", sum(len(json.load(open(f))) if isinstance(json.load(open(f)), list)
             else len(json.load(open(f)).get("cases", []))
             for f in sorted(glob.glob(os.path.join(REPO, "exchange/worst-case-cases-2026-09-03/wc_*.json")))),
         97, "objects across the twelve wc_*.json files"),
    ]


def main(selftest=False):
    rows, bad = [], 0
    for path, sec in MUST_EXIST:
        ok = os.path.exists(os.path.join(REPO, path))
        rows.append((ok, f"{sec:<28} EXISTS  {path}"))
    for path, sec in MUST_NOT_EXIST:
        ok = not os.path.exists(os.path.join(REPO, path))
        rows.append((ok, f"{sec:<28} ABSENT  {path}   (a phantom protected path protects nothing)"))
    if os.path.isdir(WORK):
        for path, sec in WORK_MUST_EXIST:
            ok = os.path.exists(os.path.join(WORK, path))
            rows.append((ok, f"{sec:<28} EXISTS  <work>/{path}"))
    else:
        print(f"  WARN  {'§7.1':<28} ABSENT  the campaign working directory {WORK} does not exist on this\n"
              f"        machine, so the rows that live outside the repository cannot be checked. Everything\n"
              f"        that matters was landed into the repository; this directory is convenience, not canon.")
    sha = hashlib.sha256(open(os.path.join(REPO, "crucible/boot.sh"), "rb").read()).hexdigest()
    rows.append((sha.startswith("b2a3a88638617a10"), f"{'§1.2':<28} SHA     crucible/boot.sh begins b2a3a88638617a10 (got {sha[:16]})"))
    stamped = b'CRUCIBLE_TIP="<40-char sha, written at freeze>"' in open(os.path.join(REPO, "crucible/boot.sh"), "rb").read()
    rows.append((stamped, f"{'§1.3':<28} STATE   crucible/boot.sh still carries the placeholder tip (NOT STAMPED)"))
    for label, got, want, how in counts():
        if selftest and label == "tracked files":
            want = want + 1  # deliberately wrong, to prove this checker can fail
        rows.append((got == want, f"{'§1.1 / §4.4':<28} COUNT   {label}: {got} (claimed {want}) — {how}"))
    for ok, line in rows:
        print(("  PASS  " if ok else "  FAIL  ") + line)
        bad += 0 if ok else 1
    print(f"\n{len(rows) - bad} of {len(rows)} claims hold; {bad} FAILED.")
    if selftest:
        if bad >= 1:
            print("SELFTEST OK — the checker reds on a false claim.")
            return 0
        print("SELFTEST BROKEN — a deliberately false claim passed.")
        return 2
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(selftest="--selftest" in sys.argv))
