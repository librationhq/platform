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
#: §0a reads the declaration through THE ONE READER rather than a pattern of
#: its own, so every bench carries the checker beside the control.
CHECKER = REPO / "evals" / "check_landing.py"
#: The reader's refusal marker, read from the reader rather than retyped.
MARKER_FOR_TESTS = next(
    line.split("=", 1)[1].strip().strip('"')
    for line in CHECKER.read_text(encoding="utf-8").splitlines()
    if line.startswith("MESSAGE_REFUSAL_MARKER"))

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

#: THE TRAILER BLOCK, and the reason `_msg` carries one by default: §0a of the
#: control refuses a message that declares no basis, and it refuses BEFORE
#: anything is staged or derived. Without a default, a test that runs the control
#: for some other reason would be proving the basis refusal by accident instead
#: of proving its own subject. Fixtures that mean to be refused set their own.
#:
#: A SYNTHETIC SESSION IDENTIFIER. Nothing here asserts anything about the
#: value: `evals/check_landing.py` matches the session trailer by SHAPE
#: (`^[a-z0-9]+-session$`), so any value serves the fixture.
SESSION_URL = "https://claude.ai/code/session_EXAMPLE"
#: ASSEMBLED, NOT LITERAL. `packages/spine/pii.py` classes the address in the
#: attribution trailer as non-fictional `email`, and the repo-wide register
#: guard scans this file; the exemption that admits it is `_COMMIT_TRAILER`'s
#: single row, that address under `evidence/`, which this path is not. §4.9 of
#: `exchange/THE_HANDOFF.md` states that rule of the address and of nothing
#: else. The convention is `test_pii.py`'s.
ATTRIB = "Co-Authored-By: Claude Opus 5 <%s>" % (
    "noreply" + "@" + "anthropic" + ".com")


def _msg(subject: str, basis: str = "unattended · a witness, not a landing") -> str:
    """A lawful message: a subject, a body, and ONE final paragraph of trailers.

    No blank line inside the block — that is the whole point. `git
    interpret-trailers --parse` reads only the last paragraph, so a blank line
    above a key puts it outside what git sees, which is the shape of the five
    commits `0358020`, `5cfa88f`, `08dd625`, `1990365` and `6bcfb75`.
    """
    return ("%s\n\nA body paragraph, so the trailer block is its own.\n\n"
            "Landing-Basis: %s\nClaude-Session: %s\n%s\n"
            % (subject, basis, SESSION_URL, ATTRIB))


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
    that risk. Built by `_bench`, torn down by cleanup.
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
    b.msg.write_text(_msg("C5-7 the minted word"))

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
    (b.repo / "evals").mkdir(parents=True, exist_ok=True)
    shutil.copy(CHECKER, b.repo / "evals" / "check_landing.py")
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


# ─────────────────────────────────────────────────────────────────────────────
# APPENDED 2026-08-19 — **THE ENDING IS A PULL REQUEST NOW.**
#
# The founder seated branch protection on `main` this morning (required check
# `success-condition (the oracle)`, `strict: true`, `enforce_admins: true`,
# force-pushes off) and on its first real test it refused the accountable
# hand's own push: `! [remote rejected] main -> main (protected branch hook
# declined)`. `scripts/land.sh` used to end in `git push` onto `main`, which
# that gate will now refuse forever, so the ending is gone and a branch + pull
# request stands in its place. Everything above this line is UNTOUCHED and
# must still pass — the binding, the order, the index pin, FOUNDER_HELD.
#
# **WHAT THESE WITNESSES CAN AND CANNOT REACH.** `LAND_VERIFY` disables every
# remote act (that is its whole guard and it was not weakened for the
# convenience of a test), so the GREEN ending — push, `gh pr create`, the
# handed-back url — is NOT drivable here and is not claimed to be. It was
# driven once, for real, against GitHub: this file's own landing. What IS
# driven below, hermetically: every refusal the branch name can earn, the
# post-condition that puts the commit on a branch and not on the trunk (with
# its can-it-fail mutant), and the REAL non-overridden path as far as a
# `file://` bare remote can carry it — where a red gate is shown to leave no
# branch, no commit, and no `gh` invocation at all.
# ─────────────────────────────────────────────────────────────────────────────

#: The two lines the mutants below rewrite. Anchored the way BINDING_IF is:
#: if either is reworded, the mutation witnesses go vacuous and say nothing.
CHECKOUT_LINE = 'git checkout -q -b "$BRANCH"'
HEAD_POSTCONDITION = '[ "$ON" = "$BRANCH" ] && [ "$ON" != "$BASE" ] || die \\'

#: A `gh` that refuses to be a pull request and only records that it was
#: reached. Nothing below expects a green ending, so it never needs to lie
#: convincingly — it needs to prove the ending was NOT reached.
GH_RECORDER = '''#!/bin/sh
printf '%s\\n' "$*" >> "$GH_CALLS"
exit 0
'''


def _land(b: _Bench, held: str = "", verify: str = "", msg=None,
          script: str = "land.sh", path: str = None, gh_calls=None,
          real_gate: bool = False) -> subprocess.CompletedProcess:
    """`_Bench.land` with the two knobs the ending needs — PATH and a real
    (un-overridden) gate. A sibling rather than an edit: everything above is
    append-only, and a witness whose helper moved under it is not the witness
    that was reviewed."""
    env = dict(b.env)
    env["FOUNDER_HELD"] = held
    env["LAND_VERIFY"] = "" if real_gate else (verify or f"touch {b.ran}")
    if path is not None:
        env["PATH"] = path
    if gh_calls is not None:
        env["GH_CALLS"] = str(gh_calls)
    return subprocess.run(
        ["bash", str(b.repo / "scripts" / script), str(msg or b.msg)],
        capture_output=True, text=True, cwd=str(b.repo), env=env)


def _branches(b: _Bench) -> set:
    return set(b.git("branch", "--format=%(refname:short)").split())


def _origin(b: _Bench) -> pathlib.Path:
    """A REAL remote with no network: a bare repo on disk, reached by
    `file://`. It is what lets the un-overridden path be driven as far as the
    gate — the fetch, the currency comparison, and the remote-collision
    refusal are all real git against a real remote here."""
    bare = b.root / "origin.git"
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q",
                    "--bare", str(bare)], check=True, env=b.env)
    b.git("remote", "add", "origin", f"file://{bare}")
    b.git("push", "-q", "origin", "main")
    return bare


def _gh_path(b: _Bench) -> str:
    """PATH with the recording `gh` in front of the real one. Its own
    directory, never `b.bin` — that one holds the lying `git`, which needs
    the decoy's env and would take these runs somewhere else entirely."""
    d = b.root / "ghbin"
    d.mkdir(exist_ok=True)
    (d / "gh").write_text(GH_RECORDER)
    (d / "gh").chmod(0o755)
    return f"{d}{os.pathsep}{os.environ['PATH']}"


def _path_without_gh(b: _Bench) -> str:
    """PATH carrying exactly the tools the control reaches before it asks for
    `gh`, and nothing else. Hermetic: no assumption about where anybody's
    package manager put things."""
    d = b.root / "minbin"
    d.mkdir(exist_ok=True)
    for name in ("bash", "git", "dirname", "basename",
                 "head", "tr", "sed", "cut",
                 # §0a reads the declaration through `evals/check_landing.py
                 # --message` rather than a glob of its own, so the control
                 # reaches python3 before it reaches `gh`.
                 "python3"):
        (d / name).symlink_to(shutil.which(name, path=os.environ["PATH"]))
    return str(d)


class TheEndingIsAPullRequest(unittest.TestCase):
    """The commit goes to a BRANCH; `main` is reached only through a pull
    request a named human merges."""

    def test_the_control_still_carries_the_lines_the_mutants_rewrite(self):
        text = LAND_SH.read_text()
        self.assertIn(CHECKOUT_LINE, text,
                      "the branch creation has been reworded — the mutation "
                      "witnesses below anchor on it and would go vacuous")
        self.assertIn(HEAD_POSTCONDITION, text,
                      "the HEAD post-condition has been reworded — re-anchor "
                      "it in the same act")

    def test_THERE_IS_NO_PUSH_TO_MAIN_LEFT_IN_THE_CONTROL(self):
        """**THE OLD ENDING IS REMOVED, NOT FLAGGED OFF.** A script with a
        working push-to-main is a script somebody will use on the day the
        protection is lifted for five minutes — and a flag is a thing that
        gets set. So there is exactly one push in the file and its target is
        the derived branch, checked here because "we deleted it" is a claim
        about a file that keeps being edited."""
        pushes = [ln.strip() for ln in LAND_SH.read_text().splitlines()
                  if ln.strip().startswith("git push")]
        self.assertEqual(['git push -q -u origin "$BRANCH"'], pushes,
                         "the landing control pushes somewhere other than the "
                         "branch it derived")

    def test_the_commit_lands_ON_A_BRANCH_and_main_never_moves(self):
        """The whole point, stated as state rather than as intention: after a
        green landing HEAD is on the derived branch, the commit is there, and
        `main` is exactly where it was."""
        b = _bench(self)
        before = b.git("rev-parse", "main").strip()
        r = _land(b, held="A45_SHEET.md")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual("c5-7-the-minted-word",
                         b.git("rev-parse", "--abbrev-ref", "HEAD").strip())
        self.assertEqual(before, b.git("rev-parse", "main").strip(),
                         "the landing moved main")
        self.assertIn("ARCHITECTURE.md", b.committed())
        self.assertIn("PULL REQUEST SKIPPED", r.stdout)

    def test_a_subject_that_derives_THE_TRUNKS_OWN_NAME_is_REFUSED(self):
        """**THE SABOTAGE, DRIVEN WITH AN HONEST INPUT.** No mutation is
        needed to point this control at `main`: any commit subject that
        slugifies to the trunk's own name does it — `main`, `Main.`, `MAIN —`
        — and a placeholder subject is exactly what a tired hand types.
        Refused before the gate, with no branch and no commit.

        The assertion below it is not decoration: the first draft of this
        fixture used `MAIN — the trunk`, which derives `main-the-trunk`, and
        the refusal it "proved" would have been about a name the guard never
        looks at."""
        b = _bench(self)
        before = b.head()
        msg = b.root / "trunk.txt"
        msg.write_text(_msg("MAIN —"))
        self.assertEqual("main", _land(b, held="A45_SHEET.md", msg=msg).stdout
                         .split("branch derived from the message: ")[1]
                         .splitlines()[0],
                         "the fixture no longer derives 'main' — the refusal "
                         "below would be about something else")
        r = _land(b, held="A45_SHEET.md", msg=msg)
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("the protected trunk", r.stderr)
        self.assertEqual(before, b.head())
        self.assertEqual({"main"}, _branches(b))
        self.assertFalse(b.ran.exists(), "the gate ran for a branch name that "
                                         "could never have been pushed")

    def test_a_subject_with_NO_LETTER_OR_DIGIT_derives_nothing_and_is_REFUSED(self):
        """`— · —` is a subject this repo could plausibly write. It slugifies
        to the empty string, and an empty branch name is `git push origin ''`
        — refused at the door instead."""
        b = _bench(self)
        msg = b.root / "punct.txt"
        msg.write_text(_msg("— · —"))
        r = _land(b, held="A45_SHEET.md", msg=msg)
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("no letter or digit", r.stderr)
        self.assertEqual({"main"}, _branches(b))

    def test_an_EXISTING_LOCAL_BRANCH_of_that_name_is_REFUSED(self):
        """Two landings with the same subject is the one collision this
        derivation can produce. It is loud: appending a second commit to a
        branch whose pull request was reviewed as something else is the
        2026-08-14 lesson wearing a different hat."""
        b = _bench(self)
        b.git("branch", "c5-7-the-minted-word")
        r = _land(b, held="A45_SHEET.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("already exists", r.stderr)
        self.assertFalse(b.ran.exists())

    def test_REMOVING_the_branch_creation_REFUSES_before_the_commit(self):
        """The post-condition is on HEAD, not on the checkout command — the
        same independence the binding has. Delete the branch creation and the
        control refuses with the commit still unmade."""
        b = _bench(self)
        before = b.head()
        mutant = b.repo / "scripts" / "no_checkout.sh"
        mutant.write_text(LAND_SH.read_text().replace(CHECKOUT_LINE, ":"))
        r = _land(b, held="A45_SHEET.md", script="no_checkout.sh")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("HEAD is on 'main'", r.stderr)
        self.assertEqual(before, b.head(), "the commit was created anyway")

    def test_DELETING_the_postcondition_TOO_lets_the_commit_land_on_main(self):
        """**CAN THAT WITNESS FAIL?** Neuter the post-condition as well and
        the identical run puts the commit straight onto `main` — which is the
        exact act the protection refused this morning. That is what pins the
        refusal above to this guard rather than to git's own complaint."""
        b = _bench(self)
        before = b.head()
        mutant = b.repo / "scripts" / "no_guard.sh"
        mutant.write_text(LAND_SH.read_text()
                          .replace(CHECKOUT_LINE, ":")
                          .replace(HEAD_POSTCONDITION, "true || die \\"))
        r = _land(b, held="A45_SHEET.md", script="no_guard.sh")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual({"main"}, _branches(b))
        self.assertNotEqual(before, b.git("rev-parse", "main").strip(),
                            "main did not move — the mutant proves nothing")

    def test_EVERY_EARLIER_REFUSAL_ALSO_LEAVES_THE_BRANCH_UNCREATED(self):
        """The refusals that existed before this change kept their property —
        no commit — and now owe a second one: no branch either. A ref left
        behind by a refused run is a landing that half happened, and the next
        run's collision check would refuse for the wrong reason."""
        for name, kwargs in (
            ("the 2026-08-14 shape",
             dict(decoy_drop="ARCHITECTURE.md:design/console/DESIGN.md")),
            ("a stale held name", dict(held="A45_SHEET.md\nA44_SHEET.md")),
            ("a pattern in the held list", dict(held="*.md")),
            ("a red gate", dict(verify="exit 3")),
            ("an index moved under the gate",
             dict(verify="__INDEX_DRIFT__")),
        ):
            with self.subTest(refusal=name):
                b = _bench(self)
                drop = kwargs.pop("decoy_drop", "")
                kwargs.setdefault("held", "A45_SHEET.md")
                if kwargs.get("verify") == "__INDEX_DRIFT__":
                    kwargs["verify"] = (f"printf 'late\\n' > {b.repo}/late.py"
                                        f" && git -C {b.repo} add late.py")
                r = (b.land(decoy=drop, **kwargs) if drop
                     else _land(b, **kwargs))
                self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
                self.assertEqual({"main"}, _branches(b),
                                 "a refused run left a branch behind")


class TheRemoteHalf(unittest.TestCase):
    """The un-overridden path, driven as far as a `file://` bare remote can
    carry it — which is all the way to the gate."""

    def test_a_RED_GATE_leaves_NO_BRANCH_NO_COMMIT_AND_NO_PULL_REQUEST(self):
        """**NO OVERRIDE AT ALL.** `LAND_VERIFY` is empty, so the real three
        commands run and fail in this throwaway tree — a genuine red gate on
        the genuine path. The remote is real (`file://`), `gh` is real enough
        to record being reached, and afterwards: no branch, no commit, `main`
        where it was, and the `gh` recorder empty. The pull request is not
        "skipped" here; it is never approached."""
        b = _bench(self)
        _origin(b)
        calls = b.root / "gh_calls"
        before = b.head()
        r = _land(b, held="A45_SHEET.md", real_gate=True,
                  path=_gh_path(b), gh_calls=calls)
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("RED", r.stderr)
        self.assertIn("Nothing committed", r.stderr)
        self.assertEqual(before, b.head())
        self.assertEqual({"main"}, _branches(b))
        self.assertFalse(calls.exists(),
                         f"`gh` was invoked on a red gate: "
                         f"{calls.read_text() if calls.exists() else ''}")

    def test_a_branch_of_that_name_ALREADY_ON_ORIGIN_is_REFUSED(self):
        """The local check cannot see it: a name free here can be taken
        there. Pushing onto it would append this commit to a branch whose
        pull request was opened for something else."""
        b = _bench(self)
        _origin(b)
        b.git("push", "-q", "origin", "main:refs/heads/c5-7-the-minted-word")
        r = _land(b, held="A45_SHEET.md", real_gate=True,
                  path=_gh_path(b), gh_calls=b.root / "gh_calls")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("origin already carries a branch", r.stderr)
        self.assertEqual({"main"}, _branches(b))

    def test_a_branch_NOT_CURRENT_with_origin_is_REPORTED_and_NEVER_REBASED(self):
        """`strict: true` means the branch must contain `main`'s tip to
        merge. Somebody else landed while this tree was being worked, so it
        does not — and the control says so BEFORE it spends a gate, then
        keeps going. It does not rebase: that would rewrite work no gate here
        verified, and hand somebody else's commit a green it did not earn.
        The proof it did not is that the other commit is still absent from
        this tree afterwards."""
        b = _bench(self)
        bare = _origin(b)
        other = b.root / "other"
        subprocess.run(["git", "clone", "-q", f"file://{bare}", str(other)],
                       check=True, env=b.env)
        (other / "elsewhere.txt").write_text("someone else landed\n")
        subprocess.run(["git", "-C", str(other), "add", "-A"],
                       check=True, env=b.env)
        subprocess.run(["git", "-C", str(other), "commit", "-qm", "elsewhere"],
                       check=True, env=b.env)
        subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"],
                       check=True, env=b.env)

        r = _land(b, held="A45_SHEET.md", real_gate=True,
                  path=_gh_path(b), gh_calls=b.root / "gh_calls")
        self.assertIn("NOT CURRENT", r.stdout)
        self.assertIn("does not rebase for you", r.stdout)
        self.assertFalse((b.repo / "elsewhere.txt").exists(),
                         "the control rebased somebody else's work in")

    def test_a_MISSING_gh_is_REFUSED_BEFORE_the_gate_runs(self):
        """The landing ends in a pull request, so the tool that opens one is
        a precondition — and finding that out after a six-minute gate is the
        same disrespect for the operator's clock the binding's ordering
        refuses."""
        b = _bench(self)
        _origin(b)
        path = _path_without_gh(b)
        self.assertIsNone(shutil.which("gh", path=path),
                          "the fixture still has gh on PATH")
        r = _land(b, held="A45_SHEET.md", real_gate=True, path=path)
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("`gh` is not on PATH", r.stderr)
        self.assertIn("after the gate", r.stderr)
        self.assertEqual({"main"}, _branches(b))


class TheDeclaredBasis(unittest.TestCase):
    """§0a — the thing that makes a landing lawful since the founder retired
    the door's approval requirement (rulings 12 and 13 of 2026-09-12).

    EVERY REFUSAL HERE COSTS ZERO SECONDS OF GATE. Where a test asserts that,
    it does so by name: `b.ran` is the file the overridden verifier touches, so
    an unset `b.ran` is the proof that nothing was verified before the refusal.
    """

    def _refused(self, subject_and_msg: str):
        b = _bench(self)
        b.msg.write_text(subject_and_msg)
        r = _land(b, held="A45_SHEET.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual({"main"}, _branches(b))
        self.assertFalse(b.ran.exists(),
                         "the gate RAN before the basis was read — a landing "
                         "that cannot end must not spend a second verifying")
        return r

    def test_a_message_with_NO_DECLARATION_does_not_open_a_gate(self):
        r = self._refused("C5-7 the minted word\n")
        self.assertIn("declares no basis", r.stderr)

    def test_the_refusal_STAGES_NOTHING_and_leaves_the_index_untouched(self):
        """WHY §0a IS FIRST AND NOT AFTER §2. A refusal after the staging step
        would leave the whole staging set IN THE INDEX, and a refusal that
        mutates the tree it is refusing is a defect, not a wording problem, so
        §0a hoists above everything."""
        b = _bench(self)
        before = b.git("status", "--porcelain")
        b.msg.write_text("C5-7 the minted word\n")          # no declaration
        r = _land(b, held="A45_SHEET.md")
        self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual("", b.git("diff", "--cached", "--name-only"),
                         "a §0a refusal staged something; it must leave the "
                         "index exactly as it found it")
        self.assertEqual(before, b.git("status", "--porcelain"),
                         "the tree is not byte-identical after a refusal")

    def test_a_BASIS_GIT_CANNOT_PARSE_is_REFUSED(self):
        """THE SHAPE OF `0358020`, `5cfa88f`, `08dd625`, `1990365` AND
        `6bcfb75`. The keys are all
        present and a human reads them as trailers; the blank line puts the
        first two OUTSIDE the last paragraph, and `git interpret-trailers
        --parse` returns only what follows it. A declaration git cannot parse
        is not machine-checkable, which is the whole design decision."""
        r = self._refused(
            "C5-7 the minted word\n\nA body.\n\n"
            "Landing-Basis: founder 2026-09-13 · his word\n"
            "Claude-Session: %s\n\n%s\n" % (SESSION_URL, ATTRIB))
        self.assertIn("declares no basis", r.stderr)
        self.assertIn("blank line", r.stderr)

    def test_a_basis_that_is_NEITHER_FORM_is_REFUSED(self):
        r = self._refused(_msg("C5-7", basis="because I decided to"))
        self.assertIn("does not declare one basis this campaign can read", r.stderr)
        # THE READER'S OWN WORDS, not a second copy of them in this script.
        self.assertIn("it must begin `founder <YYYY-MM-DD>`", r.stderr)

    def test_founder_WITHOUT_A_DATE_is_REFUSED(self):
        """The date is what his word is checked against. `founder`
        alone is a claim with nothing to retrieve."""
        r = self._refused(_msg("C5-7", basis="founder · he said so"))
        self.assertIn("does not declare one basis this campaign can read", r.stderr)
        self.assertIn("it must begin `founder <YYYY-MM-DD>`", r.stderr)

    def test_HIS_WORD_WITH_A_DATE_lands(self):
        b = _bench(self)
        b.msg.write_text(_msg("C5-7 the minted word",
                              basis="founder 2026-09-13 · ruling 23"))
        r = _land(b, held="A45_SHEET.md")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("basis declared: founder 2026-09-13", r.stdout)

    def test_UNATTENDED_lands(self):
        """Ruling 19 of 2026-09-13. The hand acting alone is a lawful basis;
        it is not a lesser one, and this control does not rank them."""
        b = _bench(self)
        b.msg.write_text(_msg("C5-7 the minted word",
                              basis="unattended · green oracle; checker signed"))
        r = _land(b, held="A45_SHEET.md")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("basis declared: unattended", r.stdout)

    def test_the_BASIS_IS_READ_BEFORE_THE_BRANCH_IS_NAMED(self):
        """Ordering, asserted rather than read off the file: a message that
        would ALSO fail the branch guard fails the basis guard first, so the
        refusal a hand sees is the fundamental one."""
        b = _bench(self)
        b.msg.write_text("MAIN —\n")          # derives the trunk's own name
        r = _land(b, held="A45_SHEET.md")
        self.assertIn("declares no basis", r.stderr)
        self.assertNotIn("the protected trunk", r.stderr)

    def test_THE_COMMIT_CARRIES_THE_DECLARATION_AS_GIT_PARSES_IT(self):
        """The end-to-end fact the checker in CI depends on: after a green
        run, `git interpret-trailers --parse` on the COMMIT returns all three
        keys. Measured at `main` = `92c19335` over the 740 commits reachable
        there: 51 parse zero, 174 exactly one and 515 two or more, so the count
        this landing changes is its own, not the repository's."""
        b = _bench(self)
        b.msg.write_text(_msg("C5-7 the minted word",
                              basis="founder 2026-09-13 · ruling 23"))
        self.assertEqual(0, _land(b, held="A45_SHEET.md").returncode)
        body = b.git("log", "-1", "--format=%B")
        parsed = subprocess.run(["git", "-C", str(b.repo), "interpret-trailers",
                                 "--parse"], input=body, capture_output=True,
                                text=True, env=b.env).stdout
        keys = [ln.split(":", 1)[0].lower() for ln in parsed.splitlines() if ":" in ln]
        self.assertIn("landing-basis", keys)
        self.assertIn("claude-session", keys)
        self.assertIn("co-authored-by", keys)
        self.assertEqual(3, len(keys), "git parsed %r" % (keys,))


# ── THERE IS ONE READER, AND THIS WITNESSES THE PROPERTY, NOT ITS INSTANCES ──
#
# Several readers of the declaration, each with its own idea of which instance
# counted, disagree by construction: a shell glob in `scripts/land.sh` that knew
# four spellings and no calendar would make one message "no basis at all" to the
# control and his dated word to the checker, and an impossible day would walk
# through §0a into the gate.
#
# Curing each difference as it is found is a race nobody wins — the next one is a
# folded continuation, a CRLF, a trailing space, a look-alike in the key. What is
# witnessed here is that THERE IS NOTHING LEFT TO DIFFER: for every hostile shape
# below, the reader's verdict and §0a's verdict are IDENTICAL, and where both
# accept, the VALUE is identical too. A row can be added to the table without a
# new assertion being written.

#: Each row: (name, the trailer block as the message carries it).
#: Every shape driven against the two readers.
HOSTILE = [
    ("lawful founder",      "Landing-Basis: founder 2026-09-13 · his word"),
    ("lawful unattended",   "Landing-Basis: unattended · ruling 19 of 2026-09-13"),
    ("two, hand first",     "Landing-Basis: unattended · a\n"
                            "Landing-Basis: founder 2026-09-13 · b"),
    ("two, his first",      "Landing-Basis: founder 2026-09-13 · b\n"
                            "Landing-Basis: unattended · a"),
    ("three declarations",  "Landing-Basis: unattended · a\n"
                            "Landing-Basis: unattended · b\n"
                            "Landing-Basis: founder 2026-09-13 · c"),
    ("upper-case key",      "LANDING-BASIS: founder 2026-09-13 · his word"),
    ("mixed-case key",      "LaNdInG-bAsIs: founder 2026-09-13 · his word"),
    ("lower-case key",      "landing-basis: founder 2026-09-13 · his word"),
    ("folded continuation", "Landing-Basis: founder 2026-09-13 · his word\n"
                            "  continued on a folded line"),
    ("impossible date",     "Landing-Basis: founder 2026-99-99 · his word"),
    ("february 30",         "Landing-Basis: founder 2026-02-30 · his word"),
    ("not a leap year",     "Landing-Basis: founder 2026-02-29 · his word"),
    ("founder banana",      "Landing-Basis: founder banana"),
    ("undated founder",     "Landing-Basis: founder"),
    ("trailing whitespace", "Landing-Basis: founder 2026-09-13 · his word   "),
    ("no basis at all",     "Landing-Note: nothing to declare"),
    ("blank line inside",   "Landing-Basis: founder 2026-09-13 · his word\n"),
]


def _hostile_message(block: str, crlf: bool = False) -> str:
    """A message whose LAST PARAGRAPH is `block` plus the session and
    attribution trailers. `blank line inside` is the one row that deliberately
    breaks that: its own trailing newline pushes the rest out of git's block."""
    body = ("a hostile shape\n\nA body paragraph, so the trailer block is its "
            "own.\n\n%s\nClaude-Session: %s\n%s\n" % (block, SESSION_URL, ATTRIB))
    return body.replace("\n", "\r\n") if crlf else body


def _reader_says(repo: pathlib.Path, msg: pathlib.Path, env: dict):
    """(accepted, value) from THE ONE READER."""
    r = subprocess.run(["python3", str(repo / "evals" / "check_landing.py"),
                        "--message", str(msg)],
                       capture_output=True, text=True, cwd=str(repo), env=env)
    return r.returncode == 0, r.stdout.strip()


def _zero_a_says(b: "_Bench", msg: pathlib.Path):
    """(accepted, value) from `scripts/land.sh` §0a, read off its own line."""
    r = _land(b, held="A45_SHEET.md", msg=msg)
    for line in r.stdout.splitlines():
        if line.startswith("-- 0a · basis declared: "):
            return True, line[len("-- 0a · basis declared: "):].strip()
    return False, ""


class ThereIsOneReader(unittest.TestCase):
    """The property, over a table. Add a row, not an assertion."""

    def test_the_reader_and_land_sh_agree_on_EVERY_hostile_shape(self):
        b = _bench(self)
        disagreed = []
        for name, block in HOSTILE:
            for crlf in (False, True):
                m = b.root / ("hostile.txt")
                m.write_bytes(_hostile_message(block, crlf).encode("utf-8"))
                r_ok, r_val = _reader_says(b.repo, m, b.env)
                l_ok, l_val = _zero_a_says(b, m)
                label = "%s%s" % (name, " (CRLF)" if crlf else "")
                if (r_ok, r_val) != (l_ok, l_val):
                    disagreed.append("%-26s reader=(%s, %r)  land.sh=(%s, %r)"
                                     % (label, r_ok, r_val, l_ok, l_val))
        self.assertEqual([], disagreed,
                         "the one-reader property is broken on %d row(s):\n%s"
                         % (len(disagreed), "\n".join(disagreed)))

    def test_the_table_exercises_BOTH_verdicts(self):
        """CAN-IT-FAIL GUARD FOR THE TABLE ITSELF. A table every row of which
        refuses would pass the agreement test with two readers that both always
        say no, so the table must contain accepted rows and refused ones."""
        b = _bench(self)
        ok = ref = 0
        for _, block in HOSTILE:
            m = b.root / "t.txt"
            m.write_text(_hostile_message(block), encoding="utf-8")
            accepted, _ = _reader_says(b.repo, m, b.env)
            ok += accepted
            ref += not accepted
        self.assertGreaterEqual(ok, 3, "fewer than three accepted rows — the table is one-sided")
        self.assertGreaterEqual(ref, 6, "fewer than six refused rows — the table is one-sided")

    def test_A_PRIVATE_GLOB_BREAKS_THE_AGREEMENT(self):
        """CAN-IT-FAIL. Put a private glob into §0a — a copy of the
        control that reads the field itself instead of calling the reader — and
        the table must catch it. If this test ever passes with an empty
        `disagreed`, the agreement test above has stopped being able to fail."""
        b = _bench(self)
        glob_sh = b.repo / "scripts" / "land_glob.sh"
        src = (b.repo / "scripts" / "land.sh").read_text(encoding="utf-8")
        # ANCHORED ON THE TWO STABLE MARKERS, not on the body between them,
        # which is the part a cure moves. If either anchor ever goes missing
        # this errors loudly rather than quietly testing nothing.
        self.assertIn('READER="evals/check_landing.py"', src)
        start = src.index('READER="evals/check_landing.py"')
        end = src.index('say "-- 0a · basis declared: $DECL"')
        # A private reader: four spellings of the key, a shape for the value.
        old = (
            'DECL=""\n'
            'PARSED="$(git interpret-trailers --parse < "$MSGFILE" 2>/dev/null)" || PARSED=""\n'
            'while IFS= read -r _line; do\n'
            '  case "$_line" in\n'
            '    [Ll]anding-[Bb]asis:*)\n'
            '      [ -z "$DECL" ] || continue\n'
            '      DECL="${_line#*:}"\n'
            '      while [ "${DECL# }" != "$DECL" ]; do DECL="${DECL# }"; done ;;\n'
            '  esac\n'
            'done <<< "$PARSED"\n'
            '[ -n "$DECL" ] || die "land: ✗ REFUSED — the message declares no basis."\n'
            'case "$DECL" in\n'
            '  founder\\ [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]*) : ;;\n'
            '  unattended|unattended\\ *) : ;;\n'
            '  *) die "land: ✗ REFUSED — the declared basis is not one this control can read." ;;\n'
            'esac\n')
        glob_sh.write_text(src[:start] + old + src[end:], encoding="utf-8")

        disagreed = []
        for name, block in HOSTILE:
            m = b.root / "cif.txt"
            m.write_text(_hostile_message(block), encoding="utf-8")
            r_ok, r_val = _reader_says(b.repo, m, b.env)
            r = _land(b, held="A45_SHEET.md", msg=m, script="land_glob.sh")
            l_ok, l_val = False, ""
            for line in r.stdout.splitlines():
                if line.startswith("-- 0a · basis declared: "):
                    l_ok, l_val = True, line[len("-- 0a · basis declared: "):].strip()
            if (r_ok, r_val) != (l_ok, l_val):
                disagreed.append(name)
        self.assertTrue(disagreed,
                        "the private glob agreed with the reader on every row, "
                        "so this table cannot detect a second parser at all")
        for expected in ("upper-case key", "impossible date"):
            self.assertIn(expected, disagreed)


class TheReaderItselfIsMissing(unittest.TestCase):
    """A condition the message's author cannot cause."""

    def test_land_sh_RECORDS_a_could_not_run_and_REFUSES(self):
        b = _bench(self)
        (b.repo / "evals" / "check_landing.py").unlink()
        r = _land(b, held="A45_SHEET.md")
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("COULD NOT RUN", r.stderr)
        self.assertIn("evals/check_landing.py", r.stderr)
        # It must NOT be written as an approval, and it must NOT stage.
        self.assertNotIn("0a · basis declared", r.stdout)
        self.assertNotIn("staged", r.stdout)

    def test_the_SAME_message_lands_when_the_reader_is_there(self):
        """CAN-IT-FAIL PAIR: identical message, identical tree, the reader
        restored — §0a reads it and the control goes on."""
        b = _bench(self)
        r = _land(b, held="A45_SHEET.md")
        self.assertIn("0a · basis declared: unattended", r.stdout)


# ── §0a ACCEPTS TWO SHAPES AND CLASSIFIES EVERYTHING ELSE AS AN INABILITY ────
#
#   exit 0, exactly one non-empty line on stdout   -> the declaration
#   exit 1, whose whole first line is the marker   -> the message was refused
#   anything else                                  -> COULD NOT RUN
#
# The third arm is the complement of the first two, not a list of statuses: a
# Python program exits 1 both when this reader refuses and when it dies.

#: Readers that answer in neither accepted shape. Each is a whole program.
STUB_READERS = [
    ("traceback, exit 1",
     'import sys\n'
     'sys.stderr.write("Traceback (most recent call last):\\n  boom\\n")\n'
     'sys.exit(1)\n'),
    ("silent exit 1", 'import sys\nsys.exit(1)\n'),
    ("exit 0, empty stdout", 'import sys\nsys.exit(0)\n'),
    ("exit 0, two lines", 'print("founder 2026-09-13")\nprint("and another")\n'),
    ("exit 2", 'import sys\nsys.stderr.write("something else\\n")\nsys.exit(2)\n'),
    ("killed by a signal",
     'import os, signal\nos.kill(os.getpid(), signal.SIGTERM)\n'),
    ("marker on stdout, not stderr",
     'print("check_landing --message: REFUSED")\nimport sys\nsys.exit(1)\n'),
    ("marker not first on stderr",
     'import sys\n'
     'sys.stderr.write("noise\\ncheck_landing --message: REFUSED\\n")\n'
     'sys.exit(1)\n'),
]


def _with_reader(b: "_Bench", source: str) -> None:
    (b.repo / "evals").mkdir(parents=True, exist_ok=True)
    (b.repo / "evals" / "check_landing.py").write_text(source, encoding="utf-8")


class TheControlAcceptsTwoShapes(unittest.TestCase):

    def test_EVERY_other_answer_is_COULD_NOT_RUN(self):
        wrong = []
        for name, source in STUB_READERS:
            b = _bench(self)
            _with_reader(b, source)
            r = _land(b, held="A45_SHEET.md")
            said = ("COULD NOT RUN" in r.stderr)
            judged = ("REFUSED — the message" in r.stderr)
            landed = ("0a · basis declared" in r.stdout)
            if not said or judged or landed:
                wrong.append("%-28s could_not_run=%s judged=%s landed=%s"
                             % (name, said, judged, landed))
            self.assertEqual(1, r.returncode, name)
        self.assertEqual([], wrong, "\n".join(wrong))

    def test_THE_MARKER_IS_ONE_STRING(self):
        """The control's copy against the reader's constant. If either moves
        alone, exit 1 stops being readable as a refusal."""
        control = (REPO / "scripts" / "land.sh").read_text(encoding="utf-8")
        checker = CHECKER.read_text(encoding="utf-8")
        ns = {}
        for line in checker.splitlines():
            if line.startswith("MESSAGE_REFUSAL_MARKER"):
                exec(line, ns)                                  # noqa: S102
        self.assertIn("MESSAGE_REFUSAL_MARKER", ns,
                      "the reader no longer defines the marker")
        self.assertIn('READER_REFUSED="%s"' % ns["MESSAGE_REFUSAL_MARKER"], control)

    def test_the_REAL_reader_gives_a_NAMED_line_on_every_bad_input(self):
        """Never a traceback, and the right band: a message the reader cannot
        read at all is an inability, not a verdict on a declaration."""
        b = _bench(self)
        bad = b.root / "bad.txt"
        bad.write_bytes(b"s \xc3(\n\nb.\n\nLanding-Basis: founder 2026-09-13\n"
                        b"Claude-Session: x\nCo-Authored-By: y\n")
        adir = b.root / "adir"; adir.mkdir()
        cases = [
            ("invalid UTF-8 byte", bad, 0),
            ("a missing file", b.root / "nope.txt", 3),
            ("a directory", adir, 3),
        ]
        for name, path, want in cases:
            r = subprocess.run(
                ["python3", str(b.repo / "evals" / "check_landing.py"),
                 "--message", str(path)],
                capture_output=True, text=True, cwd=str(b.repo), env=b.env)
            self.assertEqual(want, r.returncode, "%s: %s%s" % (name, r.stdout, r.stderr))
            self.assertNotIn("Traceback", r.stderr, name)
            if want != 0:
                self.assertTrue(r.stderr.startswith("check_landing --message:"), name)
                self.assertNotIn(MARKER_FOR_TESTS, r.stderr.splitlines()[0], name)

    def test_an_UNREADABLE_file_is_an_inability_not_a_refusal(self):
        b = _bench(self)
        locked = b.root / "locked.txt"
        locked.write_text("x\n", encoding="utf-8")
        locked.chmod(0o000)
        self.addCleanup(locked.chmod, 0o600)
        if os.geteuid() == 0:
            self.skipTest("root reads anything; this witness needs a real refusal")
        r = subprocess.run(
            ["python3", str(b.repo / "evals" / "check_landing.py"),
             "--message", str(locked)],
            capture_output=True, text=True, cwd=str(b.repo), env=b.env)
        self.assertEqual(3, r.returncode, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_a_CLASSIFICATION_THAT_IGNORES_STDERR_FAILS_THIS_TABLE(self):
        """CAN-IT-FAIL. A control that accepted exit 1 as a refusal without
        looking at stderr, and enumerated the inabilities, passes messages this
        table refuses. Put that shape into the copy and the table must go red."""
        b = _bench(self)
        src = (b.repo / "scripts" / "land.sh").read_text(encoding="utf-8")
        # Anchored on `_0A_ERR=` and the `say` line either side, not on the
        # body between them, which is the part a cure moves; the `assertIn`
        # below is a separate guard that the marker constant is still there.
        self.assertIn('READER_REFUSED=', src)
        start = src.index('_0A_ERR=')
        end = src.index('say "-- 0a · basis declared: $DECL"')
        old = ('DECL=""\n'
               '_RC=0\n'
               'DECL="$(python3 "$READER" --message "$MSGFILE" 2>&1)" || _RC=$?\n'
               '[ "$_RC" -le 1 ] || die "land: ⚠ COULD NOT RUN — exited $_RC"\n'
               'if [ "$_RC" = 1 ]; then\n'
               '  die "land: ✗ REFUSED — the message does not declare one basis."\n'
               'fi\n')
        (b.repo / "scripts" / "land_ignores_stderr.sh").write_text(
            src[:start] + old + src[end:], encoding="utf-8")
        mis = []
        for name, source in STUB_READERS:
            _with_reader(b, source)
            r = _land(b, held="A45_SHEET.md", script="land_ignores_stderr.sh")
            if "REFUSED — the message" in r.stderr:
                mis.append(name)
        self.assertTrue(mis, "the old classification passed every stub, so this "
                             "table cannot detect it")
        for expected in ("traceback, exit 1", "silent exit 1"):
            self.assertIn(expected, mis)


if __name__ == "__main__":
    unittest.main()
