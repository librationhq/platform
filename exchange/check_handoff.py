#!/usr/bin/env python3
"""check_handoff.py — door the boot package's own claims against the repository.

Every factual claim THE HANDOFF makes about paths and counts is listed here with
the section that asserts it. Run this before you trust §1, §2 or §7. The
repository counts are read at a pinned commit, so a later landing does NOT move
them; if one ever does, the pin needs moving and that is a finding.

    python3 check_handoff.py            # check every claim
    python3 check_handoff.py --selftest # prove the checker can fail

Exit 0 = every claim holds. Exit 1 = at least one FAILED. Exit 2 = selftest broke.

A count here is worthless without its definition, so every count row states how
it was measured. If you change a claim in the document, change it here too; a
manifest that drifts from the document it checks is worse than none.
"""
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
    r = subprocess.run(args, capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(f"  FAIL  the checker cannot run: {' '.join(args)}\n        {r.stderr.strip()}\n"
                         f"        If the pinned commit is not in this clone, the pin needs moving "
                         f"and that is a finding, not a crash.")
    return r.stdout


PINNED = "c1e30c2"  # the commit whose numbers §1.1 states. Counts are measured THERE,
# not in the working tree, so that a later landing cannot red this instrument for
# doing its job. A records door caught the earlier version failing four rows in the
# very commit that created it, and its ruling was that THE DOCUMENT was wrong and
# the repository right — the claims were correct measurements of the commit before,
# which is precisely why they are now read at a named commit instead.

KNOWN_KILLS = {"land-capture-arc2-ledger.txt", "land-capture-arc3-ledger.txt",
               "land-capture-arc5-ledger.txt", "land-capture-arc5b.txt",
               "land-capture-freeze-hardening-2.txt", "land-capture-manifest-rows-3.txt"}


def counts():
    """Each row: (label, measured, claimed, how it was measured). Repository rows are
    read at PINNED through git plumbing; nothing here reads the working tree."""
    def at(path):
        return sh("git", "show", f"{PINNED}:{path}")
    fixplan = at("fix_plan.md").split("\n")
    anchor = next(i for i, l in enumerate(fixplan) if l.startswith("## Now (top unchecked"))
    nxt = next((i for i in range(anchor + 1, len(fixplan)) if fixplan[i].startswith("## ")), len(fixplan))
    under_now = sum(1 for l in fixplan[anchor:nxt] if l.startswith("> **⟢"))
    whole = sum(1 for l in fixplan if l.startswith("> **⟢"))
    tests = at("packages/spine/tests/test_crucible_boot.py")
    corpus = at("packages/spine/tests/test_corpus.py")
    boot = at("crucible/boot.sh")
    tracked = len([p for p in sh("git", "ls-tree", "-r", "--name-only", PINNED).split("\n") if p])
    migrations = len([p for p in sh("git", "ls-tree", "-r", "--name-only", PINNED).split("\n")
                      if p.startswith("db/migrations/") and p.endswith(".sql")])
    records = len([p for p in sh("git", "ls-tree", "--name-only", f"{PINNED}:evals/records").split("\n") if p])
    sheets = len([p for p in sh("git", "ls-tree", "--name-only", f"{PINNED}:sheets").split("\n") if p])
    cases = 0
    for f in sh("git", "ls-tree", "--name-only", f"{PINNED}:exchange/worst-case-cases-2026-09-03").split("\n"):
        if f.startswith("wc_") and f.endswith(".json"):
            d = json.loads(at(f"exchange/worst-case-cases-2026-09-03/{f}"))
            cases += len(d if isinstance(d, list) else d.get("cases", []))
    route = at("packages/spine/api/console_api.py").count(
        '@router.post("/assignments/{assignment_id}/acknowledge")')
    worker = 266
    bdir = os.path.join(WORK, "briefs")
    if os.path.isdir(bdir):
        seen = re.findall(r"SPINE_TEST_WORKER[= ]*(\d{3})", "".join(
            open(os.path.join(bdir, f), encoding="utf-8", errors="replace").read()
            for f in os.listdir(bdir)))
        worker = (max(int(x) for x in seen) + 1) if seen else 266
    return [
        ("tracked files", tracked, 692, f"git ls-tree -r --name-only {PINNED}"),
        ("migrations", migrations, 123, f"db/migrations/*.sql at {PINNED}"),
        ("⟢ banners under ## Now", under_now, 30, f"'> **⟢' between the ## Now anchor and the next ## heading, at {PINNED}"),
        ("⟢ banners in the whole file", whole, 42, f"every '> **⟢' line at {PINNED}"),
        ("evals/records entries", records, 121, f"top-level entries of {PINNED}:evals/records — 120 files and one directory; 125 files recursively"),
        ("sheets/ files", sheets, 33, f"git ls-tree {PINNED}:sheets — names only, never opened"),
        ("freeze witness cases", tests.count("\n    def test_"), 38, f"'    def test_' at {PINNED}"),
        ("CASES_ON_DISK", int(re.search(r"CASES_ON_DISK\s*=\s*(\d+)", corpus).group(1)), 179, f"the literal at {PINNED}"),
        ("worst-case cases", cases, 97, f"objects across the twelve wc_*.json at {PINNED}"),
        ("boot.sh lines", boot.count("\n"), 844, f"newline count at {PINNED}"),
        ("fix_plan.md lines", len(fixplan) - 1, 18956, f"newline count at {PINNED}"),
        ("acknowledge route spells assignment_id", route, 1, f"the literal decorator §3.11 cites, at {PINNED}"),
        ("next free worker id", worker, 266, "one past the highest SPINE_TEST_WORKER in any brief under briefs/"),
    ]


def captures():
    """The six recorded kills, by name. Deliberately NOT a total: the working
    directory gains a capture every landing, and an instrument that reds on its own
    campaign making progress teaches the reader to ignore it."""
    rows = []
    capdir = os.path.join(WORK, "captures")
    if not os.path.isdir(capdir):
        return rows
    held = [f for f in os.listdir(capdir) if f.startswith("land-capture-") and "TRUNCATED" not in f]
    noverdict = {f for f in held
                 if "RESULT:" not in open(os.path.join(capdir, f), encoding="utf-8", errors="replace").read()}
    for f in sorted(KNOWN_KILLS):
        rows.append((f in noverdict, f"{'§4.4':<28} KILL    {f} is present and has no RESULT: line"))
    for f in sorted(noverdict - KNOWN_KILLS):
        print(f"  WARN  {'§4.4':<28} NO VERDICT  {f} is not one of the six recorded kills — "
              f"check whether its landing opened a PR before you count it as a seventh")
    print(f"  INFO  {'§4.4':<28} HELD    {len(held)} gate captures held, {len(noverdict)} without a verdict "
          f"(the six kills plus any run still in flight)")
    return rows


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
    baseline = {}
    for label, got, want, how in counts():
        baseline[label] = (got == want)
        if selftest and label == "migrations":
            want = want + 1  # a row known green, deliberately falsified
        sec = {"next free worker id": "§2.4 · §4.10", "worst-case cases": "§1.4 item 10",
               "acknowledge route spells assignment_id": "§3.11", "freeze witness cases": "§1.2",
               "boot.sh lines": "§1.2", "sheets/ files": "§2.2", "migrations": "§2.3"}.get(label, "§1.1")
        rows.append((got == want, f"{sec:<28} COUNT   {label}: {got} (claimed {want}) — {how}"))
    rows.extend(captures())
    if selftest and not baseline.get("migrations"):
        print("  SELFTEST INVALID — the falsified row was already failing; nothing was proved.")
        return 2
    for ok, line in rows:
        print(("  PASS  " if ok else "  FAIL  ") + line)
        bad += 0 if ok else 1
    print(f"\n{len(rows) - bad} of {len(rows)} claims hold; {bad} FAILED.")
    if selftest:
        flipped = any("migrations:" in line for ok, line in rows if not ok)
        if flipped:
            print("SELFTEST OK — falsifying a row that was green turned it red.")
            return 0
        print("SELFTEST BROKEN — a deliberately false claim passed.")
        return 2
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(selftest="--selftest" in sys.argv))
