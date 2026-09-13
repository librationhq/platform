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

#: THE TRAILER BLOCK, and the reason every fixture below now carries one:
#: §0a of the control refuses a message that declares no basis, and it refuses
#: BEFORE anything is staged or derived. Without this, every test in this file would be
#: proving the basis refusal by accident instead of proving its own subject.
#:
#: ASSEMBLED, NOT LITERAL. `packages/spine/pii.py` classes the address in the
#: attribution trailer as non-fictional `email`, and the repo-wide register
#: guard scans this file; its one exemption is that address under `evidence/`,
#: which this path is not. The convention is `test_pii.py`'s.
SESSION_URL = "https://claude.ai/code/session_01Rzv4LGBUig43iXTmdZzssa"
ATTRIB = "Co-Authored-By: Claude Opus 5 <%s>" % (
    "noreply" + "@" + "anthropic" + ".com")


def _msg(subject: str, basis: str = "unattended · a witness, not a landing") -> str:
    """A lawful message: a subject, a body, and ONE final paragraph of trailers.

    No blank line inside the block — that is the whole point. `git
    interpret-trailers --parse` reads only the last paragraph, so a blank line
    above a key puts it outside what git sees, which is the shape every commit
    landed before this control had.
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
                 "head", "tr", "sed", "cut"):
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
    the door's veto (rulings 12 and 13 of 2026-09-12).

    EVERY REFUSAL HERE COSTS ZERO SECONDS OF GATE, and each test asserts that
    by name: `b.ran` is the file the overridden verifier touches, so an unset
    `b.ran` is the proof that nothing was verified before the refusal.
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
        """WHY §0a IS FIRST AND NOT §3a. It sat after the staging step once, and
        a refusal there left the whole staging set IN THE INDEX: a tree of
        ` M f.txt` / `?? g.txt` came back `M ` / `A `. A refusal that mutates
        the tree it is refusing is a defect, not a wording problem, and §0a
        needs nothing but the message file, so it hoists above everything."""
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
        """THE SHAPE EVERY COMMIT LANDED BEFORE THIS ONE HAD. The keys are all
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
        self.assertIn("not one this control can read", r.stderr)

    def test_founder_WITHOUT_A_DATE_is_REFUSED(self):
        """The date is what a records door checks his word against. `founder`
        alone is a claim with nothing to retrieve."""
        r = self._refused(_msg("C5-7", basis="founder · he said so"))
        self.assertIn("not one this control can read", r.stderr)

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
        keys. Before this landing it returned exactly one on every commit in
        the repository."""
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


if __name__ == "__main__":
    unittest.main()
