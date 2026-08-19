#!/usr/bin/env python3
"""test_landing_control.py — the witness for `scripts/land.sh` (MX-06).

**WHAT THE OFFICE ASKED FOR.** *"Version and test a landing control that binds
the oracle verdict to the exact committed tree and fails when staging omits
any verified change; demonstrate it on the August 14 failure shape."*

**THE AUGUST 14 FAILURE SHAPE, from the hand's own confession** (commit
d672168, "repairing my own false green"): migration 0102 minted
`quarantine.readmitted`, a drift guard holds three homes set-equal — the
migration, the statespec mirror, and ARCHITECTURE.md §5.7's closed literal
table — *"the staging filter I wrote for the landing chain kept fix_plan.md
among the markdown files and silently dropped ARCHITECTURE.md and the
console's DESIGN.md with it."* Two commits shipped green with canon missing,
because *"the gated chain runs the suite against the WORKING TREE and then
stages a list. When the list is narrower than the tree, the thing verified
and the thing committed are two different states."*

**HOW THIS WITNESS DRIVES IT — the real script, in a throwaway repo, with a
lying `git` on PATH.** The 2026-08-14 hand-filter is planted as a decoy `git`
that drops ARCHITECTURE.md and design/console/DESIGN.md from the FIRST
`status --porcelain` — the DERIVATION's call — and passes every other call
through to real git. That is the point of the control and it is why the
binding is a POST-CONDITION rather than a restatement of the derivation: the
staging set can be narrowed by a hand list, a bad parse, a decoy or a
concurrent writer, and the control still refuses, because it re-reads the
tree AFTER staging and compares it to what the operator declared.

**NO CONTAINER, NO NETWORK, NO REAL GATE.** `LAND_VERIFY` replaces the three
real verification commands with one shell command; the script discloses that
loudly and disables its push whenever it is used. Every repo here is a
`tempfile.mkdtemp` seeded by hand and torn down by `addCleanup`.

**AND THIS FILE CARRIES ITS OWN CAN-IT-FAIL PROOFS**, because this campaign
has been burned four times by a witness that could not reach its condition:
`test_the_old_chains_hand_filter_STILL_LANDS_the_false_green` proves the
FIXTURE reproduces the historical failure, and
`test_DELETING_the_binding_lets_the_2026_08_14_shape_LAND` proves the
REFUSAL comes from the binding and not from something incidental.
"""
from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
LAND_SH = REPO / "scripts" / "land.sh"

#: The decoy. It lies to ONE call — the derivation's — and tells the truth to
#: every other, which is exactly the shape of a hand-written staging filter.
SHIM = '''#!/usr/bin/env python3
import os, subprocess, sys
REAL = os.environ["REAL_GIT"]
COUNT = os.environ["HANDFILTER_COUNT"]
DROP = set(filter(None, os.environ.get("HANDFILTER_DROP", "").split(":")))
a = sys.argv[1:]
if "status" in a and "--porcelain" in a and DROP:
    n = int(open(COUNT).read() or 0) if os.path.exists(COUNT) else 0
    open(COUNT, "w").write(str(n + 1))
    if n == 0:
        out = subprocess.run([REAL] + a, capture_output=True).stdout
        keep = [r for r in out.split(b"\\0") if r[3:].decode() not in DROP]
        sys.stdout.buffer.write(b"\\0".join(keep))
        sys.exit(0)
os.execv(REAL, [REAL] + a)
'''

#: The ONE-TOKEN MUTATION that removes the binding without touching anything
#: else in the file — the shape of "somebody deleted the guard".
BINDING_IF = 'if [ ${#BAD[@]} -gt 0 ] || [ ${#MISSING[@]} -gt 0 ]; then'


def _git_env(home: str) -> dict:
    """A git that cannot see the developer's config, identity or signing key.

    Without this the throwaway repos inherit `commit.gpgsign`, a global
    `core.excludesFile`, or hooks — and a witness whose result depends on
    whose laptop it runs on is not a witness.
    """
    return {
        **os.environ,
        "HOME": home,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_SYSTEM": os.devnull,
        "GIT_AUTHOR_NAME": "witness", "GIT_AUTHOR_EMAIL": "hand@example.edu",
        "GIT_COMMITTER_NAME": "witness",
        "GIT_COMMITTER_EMAIL": "hand@example.edu",
    }


class _Bench:
    """One throwaway repo carrying the 2026-08-14 tree shape.

    Not a TestCase and not nested in one: `test_suite_integrity` refuses a
    `test_*` def the loader can never reach, and a helper class earns none of
    that risk. Built by a function each test calls, torn down by cleanup.
    """

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.repo = root / "repo"
        self.bin = root / "bin"
        self.msg = root / "msg.txt"
        self.ran = root / "VERIFIER_RAN"
        self.count = root / "count"
        self.env = _git_env(str(root))

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.repo), *args],
                              capture_output=True, text=True, check=True,
                              env=self.env).stdout

    def land(self, held: str = "", verify: str = "", decoy: str = "",
             script: str = "land.sh") -> subprocess.CompletedProcess:
        env = dict(self.env)
        env["FOUNDER_HELD"] = held
        env["LAND_VERIFY"] = verify or f"touch {self.ran}"
        if decoy:
            env["PATH"] = f"{self.bin}{os.pathsep}{env['PATH']}"
            env["REAL_GIT"] = shutil.which("git", path=os.environ["PATH"])
            env["HANDFILTER_COUNT"] = str(self.count)
            env["HANDFILTER_DROP"] = decoy
        return subprocess.run(
            ["bash", str(self.repo / "scripts" / script), str(self.msg)],
            capture_output=True, text=True, cwd=str(self.repo), env=env)

    def head(self) -> str:
        return self.git("rev-parse", "HEAD").strip()

    def committed(self) -> set:
        out = self.git("show", "--name-only", "--format=", "HEAD")
        return {line for line in out.splitlines() if line}


def _bench(case: unittest.TestCase) -> _Bench:
    """The 2026-08-14 tree, rebuilt: a committed baseline, then the arc —
    the migration that mints the word, the two canon files the drift guard
    holds set-equal to it, the plan file the hand-filter kept, a code file,
    and one sheet awaiting the founder's marks."""
    root = pathlib.Path(tempfile.mkdtemp(prefix="mx06-"))
    case.addCleanup(shutil.rmtree, root, ignore_errors=True)
    b = _Bench(root)
    (b.repo / "design" / "console").mkdir(parents=True)
    (b.repo / "db" / "migrations").mkdir(parents=True)
    (b.repo / "scripts").mkdir(parents=True)
    b.bin.mkdir()
    (b.bin / "git").write_text(SHIM)
    (b.bin / "git").chmod(0o755)
    b.msg.write_text("C5-7 the minted word\n")

    (b.repo / "ARCHITECTURE.md").write_text(
        "### 5.7 THE CLOSED LITERAL TABLE\n`quarantine.` reconciled\n")
    (b.repo / "design" / "console" / "DESIGN.md").write_text("## 11 register\n")
    (b.repo / "fix_plan.md").write_text("# fix_plan\n")
    (b.repo / "code.py").write_text("x = 1\n")
    subprocess.run(["git", "-C", str(b.repo), "-c", "init.defaultBranch=main",
                    "init", "-q"], check=True, env=b.env)
    b.git("add", "-A")
    b.git("commit", "-qm", "baseline")

    # The arc: three homes must move together, and one of them is a migration.
    (b.repo / "db" / "migrations" / "0102_the_word.sql").write_text(
        "INSERT INTO spine.event_literals VALUES ('quarantine.readmitted');\n")
    (b.repo / "ARCHITECTURE.md").write_text(
        "### 5.7 THE CLOSED LITERAL TABLE\n"
        "`quarantine.` reconciled · readmitted\n")
    (b.repo / "design" / "console" / "DESIGN.md").write_text(
        "## 11 register\nA42 the quarantine card\n")
    (b.repo / "fix_plan.md").write_text("# fix_plan\nC5-7 landed\n")
    (b.repo / "code.py").write_text("x = 2\n")
    (b.repo / "A45_SHEET.md").write_text("the sheet awaiting his marks\n")
    shutil.copy(LAND_SH, b.repo / "scripts" / "land.sh")
    return b


class LandingControlReachable(unittest.TestCase):
    """Before anything else: the thing under test exists and is runnable."""

    def test_the_control_is_versioned_in_the_repo_and_parses(self):
        self.assertTrue(LAND_SH.is_file(),
                        f"{LAND_SH} — the landing control must be IN the repo, "
                        "versioned and reviewable, not a scratchpad script")
        self.assertEqual(
            0, subprocess.run(["bash", "-n", str(LAND_SH)]).returncode,
            "scripts/land.sh does not parse")
        text = LAND_SH.read_text()
        self.assertIn("FOUNDER_HELD", text)
        self.assertIn(BINDING_IF, text,
                      "the binding's refusal branch has been reworded — the "
                      "mutation witness below anchors on it and would go "
                      "vacuous; re-anchor it in the same act")


class TheAugustFourteenthShape(unittest.TestCase):
    """The office's named demonstration, both directions."""

    def test_the_old_chains_hand_filter_STILL_LANDS_the_false_green(self):
        """**CAN THIS FIXTURE FAIL?** The refusals below mean nothing unless
        the tree they run on actually reproduces 2026-08-14. So: run the OLD
        chain's staging step on it — `git add` the hand's list, commit — and
        watch the false green happen again. The commit carries the migration
        and not the canon; the canon sits on the tree, unstaged, after a
        landing that reported success. A fresh clone of that tip fails the
        drift guard on its first run."""
        b = _bench(self)
        b.git("add", "fix_plan.md", "code.py",
              "db/migrations/0102_the_word.sql")
        b.git("commit", "-qm", "C5-7 the minted word")
        landed = b.committed()
        self.assertIn("db/migrations/0102_the_word.sql", landed)
        self.assertNotIn("ARCHITECTURE.md", landed)
        self.assertNotIn("design/console/DESIGN.md", landed)
        residue = b.git("status", "--porcelain")
        self.assertIn("ARCHITECTURE.md", residue)
        self.assertIn("design/console/DESIGN.md", residue)

    def test_the_2026_08_14_shape_is_REFUSED_and_the_files_are_NAMED(self):
        """The same tree, the same hand-filter — now planted as a decoy `git`
        that narrows the DERIVATION — through the real control."""
        b = _bench(self)
        before = b.head()
        r = b.land(held="A45_SHEET.md",
                   decoy="ARCHITECTURE.md:design/console/DESIGN.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("ARCHITECTURE.md", r.stderr)
        self.assertIn("design/console/DESIGN.md", r.stderr)
        self.assertIn("OMITTED FROM STAGING", r.stderr)
        self.assertEqual(before, b.head(), "a commit was created anyway")

    def test_the_refusal_happens_BEFORE_a_second_of_verification(self):
        """Order is part of the law. A control that verifies first and
        refuses afterwards still spends the gate's whole wall clock proving
        something about bytes it is about to refuse to commit — and, worse,
        prints a GREEN oracle line into the transcript on the way."""
        b = _bench(self)
        b.land(held="A45_SHEET.md",
               decoy="ARCHITECTURE.md:design/console/DESIGN.md")
        self.assertFalse(b.ran.exists(),
                         "the verifier ran even though the binding refused")

    def test_the_same_tree_LANDS_the_canon_when_nobody_narrows_staging(self):
        """The cure half: with the derivation told the truth, the two files
        the hand dropped are IN the commit, and the founder's sheet is not."""
        b = _bench(self)
        r = b.land(held="A45_SHEET.md")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        landed = b.committed()
        self.assertIn("ARCHITECTURE.md", landed)
        self.assertIn("design/console/DESIGN.md", landed)
        self.assertIn("db/migrations/0102_the_word.sql", landed)
        self.assertNotIn("A45_SHEET.md", landed,
                         "a sheet awaiting the founder's marks was committed")
        self.assertIn("?? A45_SHEET.md", b.git("status", "--porcelain"))

    def test_DELETING_the_binding_lets_the_2026_08_14_shape_LAND(self):
        """**CAN THIS WITNESS FAIL?** A guard that cannot fail is a lie that
        says proven. Mutate one token — the binding's refusal branch becomes
        `if false` — and the identical run commits the identical false green.
        That is what pins the refusal above to the binding, and not to the
        decoy, the held list, or the message file."""
        b = _bench(self)
        mutant = b.repo / "scripts" / "mutant.sh"
        mutant.write_text(LAND_SH.read_text().replace(BINDING_IF, "if false; then"))
        r = b.land(held="A45_SHEET.md", script="mutant.sh",
                   decoy="ARCHITECTURE.md:design/console/DESIGN.md")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        landed = b.committed()
        self.assertNotIn("ARCHITECTURE.md", landed)
        self.assertNotIn("design/console/DESIGN.md", landed)


class TheBinding(unittest.TestCase):
    """Residue == FOUNDER_HELD, exactly, both directions — and the index
    held still across the verification."""

    def test_an_UNDECLARED_residue_of_any_kind_is_REFUSED(self):
        """The refusal is about the EQUALITY, not about canon filenames. Drop
        an ordinary code file from the derivation and it refuses just as
        loudly — which is what makes "a verified change omitted from staging"
        structurally impossible rather than a list of special cases."""
        b = _bench(self)
        before = b.head()
        r = b.land(held="A45_SHEET.md", decoy="code.py")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("code.py", r.stderr)
        self.assertEqual(before, b.head())

    def test_a_STALE_held_entry_is_REFUSED_at_the_door(self):
        """A held list naming something the tree is not carrying at all: the
        name rots, the file it once guarded lands, and the list still reads
        like a decision. Caught in the derivation, before staging."""
        b = _bench(self)
        before = b.head()
        r = b.land(held="A45_SHEET.md\nA44_SHEET.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("A44_SHEET.md", r.stderr)
        self.assertEqual(before, b.head())

    def test_a_held_sheet_ALREADY_IN_THE_INDEX_is_REFUSED(self):
        """**THE BINDING'S OTHER DIRECTION, AND IT WAS UNWITNESSED UNTIL A
        SABOTAGE SAID SO.** Driving M6 — the binding made one-directional —
        reddened nothing here, because the stale-name case above fires at an
        EARLIER check. So the `MISSING` branch, the half that asks whether a
        declared-held path really is still held, had no witness at all: a
        guard measuring a condition no test could reach.

        This is the condition. The sheet is dirty at derivation time, so the
        held list is honest and the door lets it through — but it is ALREADY
        STAGED (a hook, a `git add -A` in another window, a previous run),
        so after staging it is not residue, and the commit would carry the
        founder's unmarked sheet while the operator believed it held."""
        b = _bench(self)
        before = b.head()
        b.git("add", "A45_SHEET.md")
        r = b.land(held="A45_SHEET.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("DECLARED HELD BUT FULLY STAGED", r.stderr)
        self.assertIn("A45_SHEET.md", r.stderr)
        self.assertEqual(before, b.head(),
                         "the founder's unmarked sheet was committed")

    def test_a_PATTERN_in_the_held_list_is_REFUSED_by_name(self):
        """EXACTLY ONE exclusion mechanism, and it is a list of NAMES. A
        pattern is the 2026-08-14 defect itself — *"kept fix_plan.md among
        the markdown files"* — so it is refused at the door with its reason,
        rather than left to fail confusingly as an unmatched name."""
        b = _bench(self)
        before = b.head()
        r = b.land(held="*.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("PATTERN", r.stderr)
        self.assertEqual(before, b.head())

    def test_a_RENAME_a_DELETE_and_AWKWARD_PATHS_all_land_with_no_residue(self):
        """**THIS ONE FOUND A REAL BUG BY BEING DRIVEN, 2026-08-19.** A
        binding that refuses lawful landings is not a stricter control, it is
        a control nobody will use — and the first hand to hit it will reach
        for the old chain. The first version of the derivation staged BOTH
        fields of an `R` record; `git status` only reports `R` once the
        rename is already in the index, so the old path is gone from disk,
        `git add` died `did not match any files`, and a perfectly lawful
        landing was refused. The cure consumes the field without staging it.

        The other four shapes are here because a naive `git status`
        line-parse breaks on every one of them: a space, a quote, a dollar,
        and a newline INSIDE a path name (git quotes the first three in its
        human output and this control never reads that output — `-z` gives
        raw bytes, NUL-terminated). A staging bug can only ever produce a
        REFUSAL here, never a false green, because the binding re-reads the
        tree — which is the design working, and is also why the parser needs
        this one witness rather than a suite of its own."""
        b = _bench(self)
        b.git("mv", "code.py", "renamed.py")
        (b.repo / "fix_plan.md").unlink()
        (b.repo / "a file with spaces.md").write_text("space\n")
        (b.repo / 'quote"and$dollar.md').write_text("shell\n")
        (b.repo / "new\nline.md").write_text("nul\n")
        r = b.land(held="A45_SHEET.md")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        landed = b.committed()
        self.assertIn("renamed.py", landed)
        self.assertIn("fix_plan.md", landed)
        self.assertIn("a file with spaces.md", landed)
        self.assertIn('"quote\\"and$dollar.md"', landed)
        self.assertIn('"new\\nline.md"', landed)
        self.assertFalse((b.repo / "fix_plan.md").exists())
        self.assertEqual("?? A45_SHEET.md\n", b.git("status", "--porcelain"))

    def test_an_EDIT_between_the_verdict_and_the_commit_is_REFUSED(self):
        """The oracle's verdict is about one tree object. If the index moves
        while the verification runs, the commit records a tree nothing was
        ever run against — the same false-green class, arriving through time
        instead of through a filter."""
        b = _bench(self)
        before = b.head()
        r = b.land(held="A45_SHEET.md",
                   verify=f"printf 'late\\n' > {b.repo}/late.py && "
                          f"git -C {b.repo} add late.py")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("THE INDEX MOVED", r.stderr)
        self.assertEqual(before, b.head())

    def test_a_TREE_EDIT_during_the_gate_is_REFUSED_after_the_verdict(self):
        """The other half of "through time". `git write-tree` pins the INDEX;
        a WORKING-TREE edit during a long gate slips under it — the commit
        still records the verified bytes, so no false green lands, but the
        VERDICT was computed partly from bytes the commit does not carry, and
        that is the 2026-08-14 sentence word for word: *"the thing verified
        and the thing committed are two different states"*. So the binding is
        asked a second time, after the gate.

        It costs nothing: measured 2026-08-19, a full real gate here (vitest
        + tsc/vite + the sharded oracle's six containers + apply_harness)
        leaves exactly zero new residue on the tree."""
        b = _bench(self)
        before = b.head()
        r = b.land(held="A45_SHEET.md",
                   verify=f"printf 'late\\n' >> {b.repo}/code.py")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("after verification", r.stderr)
        self.assertIn("code.py", r.stderr)
        self.assertEqual(before, b.head())


class TheRedGate(unittest.TestCase):
    """The property the old chain did have, kept absolute."""

    def test_a_RED_verifier_leaves_NO_COMMIT_AT_ALL(self):
        b = _bench(self)
        before = b.head()
        r = b.land(held="A45_SHEET.md", verify="exit 3")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual(before, b.head(),
                         "the commit is reachable on RED")
        self.assertIn("Nothing committed", r.stderr)


if __name__ == "__main__":
    unittest.main()
