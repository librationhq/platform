#!/usr/bin/env python3
"""test_check_landing.py — the witness for `evals/check_landing.py`.

**WHAT THE FOUNDER ASKED FOR**, ruling 16 of 2026-09-12 in the option text he
selected: *"A script in CI enforces the mechanical invariants the door was
actually reliable at: no sealed path touched, append-only files really
append-only, trailers present, every digest a text claims matches the file it
names, the person-data guard clean. Free, instant, deterministic, and it works
when your subscription does not."*

Five invariants, so this file drives five checks IN BOTH DIRECTIONS — a clean
pass and a real refusal for each — plus the disposition that decides whether a
checker is worth having at all: what it does when it cannot read its subject.
A sixth check, the T3 trail (check 6), is driven both ways too, in `TheTrailCheck`
at the end; its benches also carry `evals/t3_trail.py`.

**THE ONE THAT THE DESIGN RESTS ON.** `Landing-Basis` is a GIT TRAILER, and a
trailer is a key in the commit message's LAST PARAGRAPH. Measured on the five
commits `0358020`, `5cfa88f`, `08dd625`, `1990365` and `6bcfb75`,
`git interpret-trailers --parse` returned exactly ONE trailer on each —
`Co-authored-by:` — because `Claude-Session:`
sat above a blank line and fell outside git's trailer block, while
`exchange/THE_HANDOFF.md` §4.9 claimed two were there. A declaration written
in that shape is not machine-checkable, and a checker that accepted it would
be reading a line that looks like a trailer rather than one git parses.
`test_THE_HISTORICAL_SHAPE_a_blank_line_above_the_session_is_REFUSED` and its
pair `test_the_SAME_THREE_KEYS_CONTIGUOUS_are_CLEAN` are that fact, driven.

**HOW THIS DRIVES IT — the real script, in throwaway repos, reading the
repository's REAL definitions.** `check_landing.py` loads `tools/session.py`
(for `SEALED`, `NEVER_OPEN`, `NEVER_OPEN_SUBSTR`) and `packages/spine/pii.py`
(for `non_fictional_pii`) by path, relative to its own location. So each bench
copies real files into a `tempfile.mkdtemp` tree and makes it a git repo — three
by default, four with `carry=WITH_REGISTER`, and two where copying only two is
the point — and most tests then run the real program as a subprocess; three load
it in process instead. A bench that faked the sealed list or the person-data
register would prove only that this file agrees with itself, which is the mirror
`evals/check_pins.py` records five green runs of.

**NO CONTAINER, NO NETWORK, NO DATABASE.** Every repo here is a `mkdtemp`
seeded by hand and torn down by `addCleanup`, with a git that cannot see the
developer's config, identity or signing key.

**THIS FILE CARRIES NO LITERAL PERSON-DATA**, because the repo-wide register
guard scans it. The real-looking fixtures are ASSEMBLED at run time from
fragments, the convention `packages/spine/tests/test_pii.py` sets: the runtime
VALUE matches the register's patterns, the SOURCE text does not.

**AND IT CARRIES ITS OWN CAN-IT-FAIL PROOFS**:
`test_the_SAME_REMOVAL_UNDECLARED_is_not_checked` proves the append-only
refusal came from the declaration and not from something incidental, and
`test_the_same_SEALED_path_under_HIS_DATED_WORD_is_CLEAN` proves the sealed
refusal came from the basis and not from the path being sealed at all.
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
CHECKER = REPO / "evals" / "check_landing.py"

#: The three real files a bench must carry, because the checker reads its
#: definitions out of the tree and refuses to guess them.
CARRIED = ("evals/check_landing.py", "tools/session.py", "packages/spine/pii.py")

#: Fixture dates only: `PRE` seeds the baseline and back-dates the
#: historical-shape commits; `POST` is the default date of the commit under test.
#: The landed checker compares no date to anything — its exemption is ancestry
#: from `BASIS_EPOCH_COMMIT`, a sha.
POST = "2026-09-13T10:00:00+05:30"
PRE = "2026-09-12T10:00:00+05:30"

SESSION_URL = "https://claude.ai/code/session_EXAMPLE"
#: SYNTHETIC. Nothing here asserts anything about the
#: VALUE: the checker matches the session trailer by SHAPE
#: (`^[a-z0-9]+-session$`), so any value serves the fixture.


def _asm(*parts: str) -> str:
    """Join fragments so this source file carries no literal person-data (it
    is scanned by the repo-wide register guard). The value is real-looking at
    run time; the source is clean. The convention is `test_pii.py`'s."""
    return "".join(parts)


#: THE ATTRIBUTION TRAILER, ASSEMBLED — and the reason is a finding, not
#: tidiness. `packages/spine/pii.py` classes the address in this trailer as
#: `email` outside the fictional register, and `test_fictional_register.py`
#: scans the working tree for it. So the trailer every
#: landing ends with may not appear as a literal in this file, and a
#: landing whose diff ADDS such a line outside `evidence/` is refused by the
#: checker's own fifth check. Commit messages are not diffed, so the trailer
#: itself is unaffected.
ATTRIB = "Co-Authored-By: Claude Opus 5 <%s>" % _asm("noreply", "@", "anthropic", ".com")


#: Outside the fictional register — a non-fiction domain, and a number outside
#: 555-01xx. Assembled, so no literal in this file matches.
_REAL_EMAIL = _asm("j.doe", "@", "realu", ".edu")
_REAL_PHONE = _asm("415", "-", "867", "-", "5309")
#: Inside the register — CLEAN, and therefore allowed to be literal.
_FICTIONAL = "reach the RA at ra@example.edu or 212-555-0134"


def _git_env(home: str) -> dict:
    """A git that cannot see the developer's config, identity or signing key.

    Without this the throwaway repos inherit `commit.gpgsign`, a global
    `core.excludesFile`, or hooks — and a witness whose result depends on
    whose laptop it runs on is not a witness.
    """
    return {
        **{k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"},
        "HOME": home,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_SYSTEM": os.devnull,
        "GIT_AUTHOR_NAME": "witness", "GIT_AUTHOR_EMAIL": "hand@example.edu",
        "GIT_COMMITTER_NAME": "witness",
        "GIT_COMMITTER_EMAIL": "hand@example.edu",
    }


def _restore_env(key: str, value: str | None) -> None:
    """Put `os.environ[key]` back as it was: `value`, or unset if it was unset.
    `evals/check_landing.py` sets `GIT_LITERAL_PATHSPECS` when it is loaded, so
    a test that loads it in process registers this for that variable."""
    if value is None:
        os.environ.pop(key, None)
    else:
        os.environ[key] = value


def msg(subject: str, basis: str | None = "unattended · ruling 19 of 2026-09-13",
        session: bool = True, attrib: bool = True, append_only: str | None = None,
        blank_before_session: bool = False, second_basis: str | None = None) -> str:
    """A commit message whose LAST PARAGRAPH is the trailer block.

    `blank_before_session` reproduces the shape of the five commits `0358020`,
    `5cfa88f`, `08dd625`, `1990365` and `6bcfb75`: a blank line that pushes the
    session key out of the block
    git parses, leaving `Co-authored-by:` alone inside it.
    """
    head = "%s\n\nA body paragraph, so the trailer block is its own.\n\n" % subject
    block = []
    if basis is not None:
        block.append("Landing-Basis: %s" % basis)
    if second_basis is not None:
        # A SECOND declaration, which is a shape a pull request can write and
        # the law does not admit. git parses both lines; the program refuses.
        block.append("Landing-Basis: %s" % second_basis)
    if append_only is not None:
        block.append("Landing-Append-Only: %s" % append_only)
    if session:
        block.append("Claude-Session: %s" % SESSION_URL)
    if attrib:
        block.append(ATTRIB)
    if blank_before_session and session:
        # Split the block exactly where the landed commits split it.
        i = next(i for i, ln in enumerate(block) if ln.startswith("Claude-Session"))
        return head + "\n".join(block[:i + 1]) + "\n\n" + "\n".join(block[i + 1:]) + "\n"
    return head + "\n".join(block) + "\n"


class _Bench:
    """One throwaway repo carrying the real checker.

    Not a TestCase and not nested in one: a helper class earns none of the risk
    that a `test_*` def the loader can never reach carries. Built by `_bench`,
    torn down by cleanup.
    """

    def __init__(self, root: pathlib.Path):
        self.root = root
        self.repo = root / "repo"
        self.env = _git_env(str(root))

    def git(self, *args: str, check: bool = True) -> str:
        return subprocess.run(["git", "-C", str(self.repo), *args],
                              capture_output=True, text=True, check=check,
                              env=self.env).stdout

    def write(self, rel: str, text: str) -> None:
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def commit(self, message: str, date: str = POST, add_all: bool = True) -> str:
        """`add_all=False` keeps whatever is already staged. A GITLINK staged by
        `update-index --cacheinfo` names no path in the worktree, so `add -A`
        would stage its deletion and undo the fixture."""
        mf = self.root / "msg.txt"
        mf.write_text(message, encoding="utf-8")
        env = dict(self.env)
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
        if add_all:
            subprocess.run(["git", "-C", str(self.repo), "add", "-A"],
                           check=True, env=env, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-q", "-F", str(mf)],
                       check=True, env=env, capture_output=True)
        return self.git("rev-parse", "HEAD").strip()

    def check(self, base: str = "HEAD~1", head: str = "HEAD",
              env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.repo / "evals" / "check_landing.py"),
             "--base", base, "--head", head],
            capture_output=True, text=True, cwd=str(self.repo),
            env={**self.env, **(env or {})})

    def breaking_git(self, subcommand: str) -> dict:
        """A `git` ON THE PATH that answers an error for ONE argument and
        passes everything else through — the environment failing, not absent.

        A shim that failed EVERYTHING would never reach `git()`: `run()` asks
        `is_commit()` first and would report the shas unreadable instead, which
        is a different could-not-judge. This one lets the program start and
        then lose its answer: `ls-tree` dies in `run()`'s own derivation before
        check 1 prints, `--numstat` dies inside check 2.
        """
        real = shutil.which("git")
        assert real, "no git on PATH"
        shim = self.root / "shim"
        shim.mkdir(exist_ok=True)
        (shim / "git").write_text(
            '#!/bin/sh\nfor a in "$@"; do case "$a" in %s) '
            'echo "fatal: the object store did not answer" >&2; exit 128;; esac; done\n'
            'exec %s "$@"\n' % (subcommand, real), encoding="utf-8")
        (shim / "git").chmod(0o755)
        return {"PATH": "%s:%s" % (shim, os.environ.get("PATH", ""))}


def _bench(case: unittest.TestCase, carry: tuple = CARRIED) -> _Bench:
    """A committed baseline: the files `carry` names (the checker among them),
    the two standing append-only files, a sealed file, `ARCHITECTURE.md`, and an
    ordinary code file."""
    root = pathlib.Path(tempfile.mkdtemp(prefix="checkland-"))
    case.addCleanup(shutil.rmtree, root, ignore_errors=True)
    b = _Bench(root)
    b.repo.mkdir()
    for rel in carry:
        dst = b.repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / rel, dst)
    b.write("fix_plan.md", "# fix_plan\n\n## Now\n\nthe first line\n")
    b.write("session/HANDOFF_LOG.md", "# log\n\n## an entry\n")
    b.write("AGENTS.md", "the sealed mirror\n")          # in tools/session.py SEALED
    b.write("ARCHITECTURE.md", "one\ntwo\nthree\n")
    b.write("code.py", "x = 1\n")
    subprocess.run(["git", "-C", str(b.repo), "-c", "init.defaultBranch=main",
                    "init", "-q"], check=True, env=b.env)
    b.commit("baseline\n", date=PRE)
    return b


#: Check 6's verifier, loaded from this checkout. The trail benches carry it,
#: and build every fixture trail with its own `row()` and `row_hash()`.
T3V = "evals/t3_trail.py"
TRAIL = "exchange/T3_TRAIL.md"
_spec = importlib.util.spec_from_file_location("_t3_for_benches", REPO / T3V)
T3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T3)


def _trail(n: int) -> str:
    """A fixture trail of `n` valid rows of fictional acts. `_trail(n)` is a
    byte-exact prefix of `_trail(n + 1)`, so the second is a lawful append."""
    lines, prev = [], T3.GENESIS_PREV
    for i in range(1, n + 1):
        line = T3.row((str(i), "2026-10-31", "2026-10-31", "the founder", "6",
                       "fictional act %d" % i, "W/none", "null", prev))
        lines.append(line)
        prev = T3.row_hash(line)
    return "# fixture trail\n\n" + T3.SEPARATOR + "\n" + "".join(x + "\n" for x in lines)


def _with_row(b: "_Bench") -> None:
    """Give a range its trail row: copy the verifier in and write a one-row
    trail beside the governed edit (these benches start with no trail)."""
    shutil.copy(REPO / T3V, b.repo / T3V)
    b.write(TRAIL, _trail(1))


class TheCheckerIsReachable(unittest.TestCase):
    """The thing under test exists and is runnable."""

    def test_the_checker_is_versioned_in_the_repo_and_compiles(self):
        self.assertTrue(CHECKER.is_file(),
                        f"{CHECKER} — ruling 16's script must be IN the repo, "
                        "versioned and reviewable, not a scratchpad program")
        self.assertEqual(0, subprocess.run(
            [sys.executable, "-m", "py_compile", str(CHECKER)]).returncode,
            "evals/check_landing.py does not compile")

    def test_it_reads_the_repositorys_OWN_sealed_list_not_a_copy(self):
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn("tools/session.py", text,
                      "the sealed set must be READ from tools/session.py; a list "
                      "re-typed in the checker is a mirror, and a mirror cannot refuse")
        self.assertIn("packages/spine/pii.py", text,
                      "the person-data register must be the repository's own")

    def test_a_CLEAN_landing_passes_every_check(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.write("fix_plan.md", "# fix_plan\n\n## Now\n\nthe first line\nappended\n")
        b.commit(msg("a lawful landing"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("all six checks clean", r.stdout)


class TheSealedSet(unittest.TestCase):
    """Check 1. His by seal (§2.1), and his in the stronger sense (§2.2)."""

    def test_a_diff_touching_nothing_sealed_is_CLEAN(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("an ordinary change"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("none of the 12 sealed paths touched", r.stdout)

    def test_a_SEALED_path_under_an_UNATTENDED_basis_is_REFUSED(self):
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        _with_row(b)                    # so the pair below differs only in the basis
        b.commit(msg("move a sealed file unattended"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("SEALED, THE FOUNDER'S HAND ONLY", r.stdout)
        self.assertIn("AGENTS.md", r.stdout)
        self.assertIn("`unattended` is not a basis for a sealed path", r.stdout)

    def test_the_same_SEALED_path_under_HIS_DATED_WORD_is_CLEAN(self):
        """CAN-IT-FAIL PAIR for the test above: the refusal came from the
        BASIS, not from the path being sealed. Same file, same diff, his word
        instead of the hand's, and it lands — which is what ruling 2 of
        2026-09-12 actually did with this very file."""
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        _with_row(b)                    # check 6: a governed change brings its row
        b.commit(msg("move a sealed file on his word",
                     basis="founder 2026-09-12 · ruling 2, START_HERE first"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("every commit in range declares the founder's own dated word",
                      r.stdout)

    def test_a_NEVER_OPEN_lane_is_REFUSED_EVEN_under_his_word(self):
        """§2.2 is *do not even read*, which no declaration can license. This
        half has no lawful motion by a machine at all."""
        b = _bench(self)
        b.write("sheets/A99_SHEET.md", "words a frightened person will read\n")
        b.commit(msg("open his lane", basis="founder 2026-09-13 · he said so"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("HIS LANE, NEVER OPENED", r.stdout)
        self.assertIn("sheets/A99_SHEET.md", r.stdout)

    def test_a_DOSSIER_name_anywhere_in_the_path_is_REFUSED(self):
        b = _bench(self)
        b.write("notes/THE_DOSSIER_2026.md", "his\n")
        b.commit(msg("a dossier", basis="founder 2026-09-13 · he said so"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("HIS LANE, NEVER OPENED", r.stdout)

    def test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_SEALED_CHECK(self):
        """THE BYPASS THIS FIXTURE HAS THE SHAPE OF.

        An exemption for any commit whose AUTHOR DATE sorts below a constant is
        claimed with one environment variable: `--format=%ad` is written from
        `GIT_AUTHOR_DATE` by whoever makes the commit, so a commit that edits
        the sealed `AGENTS.md`, declares no basis at all and back-dates itself
        clears BOTH flagship controls at once.

        The fixture keeps that shape and asserts a refusal. The exemption is
        ancestry
        from a pinned sha now, and a throwaway repo carries no such ancestor,
        so nothing here is exempt — which is the fail-closed direction.
        """
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        b.commit(msg("the historical shape", basis=None, blank_before_session=True),
                 date=PRE)
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ SEALED, THE FOUNDER'S HAND ONLY (§2.1): AGENTS.md", r.stdout)
        self.assertNotIn("NOT CHECKABLE", r.stdout)

    def test_a_REVERSED_range_is_REFUSED_not_five_clean_checks(self):
        """`--base <newer> --head <older>` yields no commits — though
        a reversed range does diff, so paths are reported — which a
        program whose whole disposition is to
        fail closed must not read as clean. The same guard closes a `git replace --graft` defeat,
        which works by making head unreachable from base.

        EXIT 1, AND THE REASON IS RULING 28 OF 2026-09-13.
        Both shas are in this checkout — `run()` established that before asking
        about reachability — so what this program read is the pull request's own
        graph and what it did was JUDGE it. A judgement that refuses blocks."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("one real commit"))
        r = b.check(base="HEAD", head="HEAD~1")
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("as an ancestor of head", r.stdout)
        self.assertIn("REFUSED", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_an_EMPTY_range_is_REFUSED(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("one real commit"))
        r = b.check(base="HEAD", head="HEAD")
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("is EMPTY", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_TRAILER_CHECK(self):
        """The other half of the same bypass, on an ordinary file so the
        sealed refusal cannot be what produces the exit code."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("back-dated, undeclared", basis=None), date=PRE)
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("no landing-basis trailer", r.stdout)

    def test_the_EXEMPTION_IS_ANCESTRY_not_a_date(self):
        """A tripwire on the mechanism itself: the deciding question must be
        `merge-base --is-ancestor`, and the author date must not be read at
        all. This asserts the absence of the literal `"--format=%ad"` as the
        source spells it; a differently spelled call would pass it."""
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn("merge-base", text)
        self.assertIn("--is-ancestor", text)
        flat = " ".join(text.split())
        self.assertNotIn('"--format=%ad"', flat,
                         "the author date is committer-written and must not "
                         "decide any exemption")

    def test_THE_HISTORICAL_LANDING_IS_NAMED_BY_SHA(self):
        """The legitimate case, kept and keyed on something unforgeable:
        `6bcfb75` touched the sealed `AGENTS.md` under his ruling 2 of
        2026-09-12. It is named in `SEALED_BY_HIS_WORD` by full sha, which a
        pull request cannot write itself into."""
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn("SEALED_BY_HIS_WORD", text)
        self.assertIn("6bcfb751a8ffd0bd950128a688f688070ad64a04", text)


class AppendOnly(unittest.TestCase):
    """Check 2. §4.7's first check: *zero deletions, every base line present in
    order* — which a diff that removes no line satisfies both halves of, because
    a rewrite is a deletion plus an add."""

    def test_a_PURE_APPEND_to_fix_plan_is_CLEAN(self):
        b = _bench(self)
        b.write("fix_plan.md", "# fix_plan\n\n## Now\n\nthe first line\na banner\n")
        b.commit(msg("append a banner"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("fix_plan.md +1 -0", r.stdout)

    def test_a_REMOVED_line_from_fix_plan_is_REFUSED(self):
        b = _bench(self)
        b.write("fix_plan.md", "# fix_plan\n\n## Now\n\n")
        b.commit(msg("rewrite history in the plan"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("fix_plan.md REMOVED 1 line(s)", r.stdout)

    def test_a_REMOVED_line_from_the_HANDOFF_LOG_is_REFUSED(self):
        b = _bench(self)
        b.write("session/HANDOFF_LOG.md", "# log\n\n")   # drops "## an entry"
        b.commit(msg("drop an entry"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("session/HANDOFF_LOG.md REMOVED 1 line(s)", r.stdout)

    def test_a_path_the_LANDING_DECLARES_append_only_is_ENFORCED_TOO(self):
        b = _bench(self)
        b.write("ARCHITECTURE.md", "one\nthree\n")
        b.commit(msg("edit a declared file", append_only="ARCHITECTURE.md"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("ARCHITECTURE.md REMOVED 1 line(s)", r.stdout)
        self.assertIn("1 declared by this landing's landing-append-only trailer",
                      r.stdout)

    def test_the_SAME_REMOVAL_UNDECLARED_is_not_checked(self):
        """CAN-IT-FAIL PAIR: the refusal above came from the DECLARATION. The
        identical diff without the trailer is not an append-only question at
        all, and lands."""
        b = _bench(self)
        b.write("ARCHITECTURE.md", "one\nthree\n")
        b.commit(msg("edit an undeclared file"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("0 declared by this landing's landing-append-only trailer",
                      r.stdout)


class Trailers(unittest.TestCase):
    """Check 3. The declaration ruling 13 of 2026-09-12 put in the place of the
    door's approving review — read as GIT parses it, never as prose."""

    def test_THE_HISTORICAL_SHAPE_a_blank_line_above_the_session_is_REFUSED(self):
        """THE MEASUREMENT THIS LANDING RESTS ON. On each of `0358020`,
        `5cfa88f`, `08dd625`, `1990365` and `6bcfb75`, `Claude-Session:` sat
        above a blank line, so
        `git interpret-trailers --parse` returned exactly one trailer —
        `Co-authored-by:` — while §4.9 claimed two were there. A declaration
        written in that shape is not machine-checkable."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("the landed shape", blank_before_session=True))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("no <hand>-Session trailer", r.stdout)
        self.assertIn("A blank line above a key puts it OUTSIDE the trailer block",
                      r.stdout)

    def test_the_SAME_THREE_KEYS_CONTIGUOUS_are_CLEAN(self):
        """CAN-IT-FAIL PAIR: the refusal above is about the BLANK LINE and
        nothing else. Identical keys, identical values, one paragraph."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("the checkable shape", blank_before_session=False))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_a_post_epoch_commit_with_NO_BASIS_is_REFUSED(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("no declaration at all", basis=None))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("no landing-basis trailer", r.stdout)

    def test_a_basis_in_NEITHER_LAWFUL_FORM_is_REFUSED(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("a vague basis", basis="because it seemed fine"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("it must begin `founder <YYYY-MM-DD>`", r.stdout)

    def test_a_FOUNDER_basis_WITHOUT_A_DATE_is_REFUSED(self):
        """His word is only checkable against the record if it says WHEN."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("undated", basis="founder said so"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("it must begin `founder <YYYY-MM-DD>`", r.stdout)

    # ── TWO DECLARATIONS ARE NOT A DECLARATION ───────────────────────────────
    # Both orders below. Check 1, check 3 and `scripts/land.sh` §0a all read the
    # declaration through `read_basis`, which refuses a second `Landing-Basis:`
    # by name.

    def test_TWO_BASES_cannot_move_a_SEALED_path__UNATTENDED_FIRST(self):
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        b.commit(msg("two declarations, the hand's first",
                     basis="unattended · ruling 19 of 2026-09-13",
                     second_basis="founder 2026-09-13 · he said so"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("landing-basis declared 2 times", r.stdout)
        # AND check 1 must not have printed its affirmative sentence about a
        # declaration check 3 is refusing.
        self.assertNotIn("declares the founder's own dated word", r.stdout)

    def test_TWO_BASES_cannot_move_a_SEALED_path__FOUNDER_FIRST(self):
        """THE ORDER REVERSED: his word first, the hand's second."""
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        _with_row(b)                    # identical diff to the pair that lands
        b.commit(msg("two declarations, his first",
                     basis="founder 2026-09-13 · he said so",
                     second_basis="unattended · ruling 19 of 2026-09-13"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("landing-basis declared 2 times", r.stdout)
        self.assertNotIn("declares the founder's own dated word", r.stdout)

    def test_TWO_BASES_are_REFUSED_with_NO_SEALED_PATH_AT_ALL(self):
        """The form is refused because it is outside the form, not because a
        sealed path happened to make it profitable."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("two declarations, nothing sealed",
                     basis="unattended · ruling 19 of 2026-09-13",
                     second_basis="unattended · and again"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("a landing declares ONE", r.stdout)

    def test_ONE_BASIS_with_THE_SAME_SEALED_EDIT_LANDS(self):
        """CAN-IT-FAIL PAIR for `test_TWO_BASES_cannot_move_a_SEALED_path__FOUNDER_FIRST`:
        identical diff, identical sealed path, identical first declaration —
        only the duplicate line removed — and it lands. The refusal there is the
        second declaration and nothing else."""
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        _with_row(b)                    # check 6: a governed change brings its row
        b.commit(msg("one declaration, his word",
                     basis="founder 2026-09-13 · he said so"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("declares the founder's own dated word", r.stdout)

    def test_an_IMPOSSIBLE_DATE_cannot_move_a_SEALED_path(self):
        """A shape is not a day. `founder 2026-99-99` matches `BASIS_FORMS`, so
        a shape check alone lets it move the sealed `AGENTS.md`."""
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        b.commit(msg("a date that does not exist",
                     basis="founder 2026-99-99 · he said so"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("on a date that exists", r.stdout)
        self.assertNotIn("declares the founder's own dated word", r.stdout)

    def test_CHECK_1_AND_CHECK_3_READ_THE_SAME_DECLARATION(self):
        """`founder banana` is not a dated word. A check 1 that printed its ✓
        sentence over it would leave the program exiting 1 only because check 3
        refused — a hole closed by COMPOSITION, which is an accident, not a
        design. Check 1 cannot see a declaration check 3 rejects."""
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        b.commit(msg("a basis that is not dated", basis="founder banana"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertNotIn("declares the founder's own dated word", r.stdout)
        self.assertIn("SEALED, THE FOUNDER'S HAND ONLY", r.stdout)

    def test_a_MISSING_ATTRIBUTION_trailer_is_REFUSED(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("no co-author", attrib=False))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("no co-authored-by trailer", r.stdout)

    def test_a_CODEX_session_trailer_SATISFIES_the_shape(self):
        """§4.9: *Codex runs carry Codex's own attribution; keep the shape,
        change the name.* The check is on the SHAPE, so it does not privilege
        one harness — which is the founder's own architecture rule."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit("codex lands one\n\nbody\n\n"
                 "Landing-Basis: founder 2026-09-13 · his live word\n"
                 "Codex-Session: https://example.edu/s/1\n"
                 "Co-authored-by: Codex <noreply@example.edu>\n")
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_a_BACK_DATED_commit_is_NOT_exempt(self):
        """A date-keyed exemption would let a back-dated, undeclared commit
        exit 0.
        The exemption is ancestry, a throwaway repo has no ancestor of the
        pinned sha, and nothing here is exempt. Fail-closed is the direction:
        a checker that cannot establish a commit is history treats it as new.
        """
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("history", basis=None, blank_before_session=True), date=PRE)
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("no landing-basis trailer", r.stdout)
        self.assertNotIn("epoch", r.stdout)


class Digests(unittest.TestCase):
    """Check 4. Every digest a landed text claims matches the file it names."""

    def test_a_digest_claim_that_MATCHES_is_CLEAN(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        want = hashlib.sha256(b"x = 2\n").hexdigest()
        b.write("report.md", "the maker's report\n\n%s  code.py\n" % want)
        b.commit(msg("a true digest"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("1 claim(s) added, 1 checkable", r.stdout)

    def test_a_digest_claim_that_DISAGREES_is_REFUSED(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        stale = hashlib.sha256(b"x = 1\n").hexdigest()      # the OLD bytes
        b.write("report.md", "the maker's report\n\n%s  code.py\n" % stale)
        b.commit(msg("a stale digest"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("code.py CLAIMS", r.stdout)
        self.assertIn("BUT IS", r.stdout)

    def test_a_digest_naming_a_path_ABSENT_at_head_is_NOT_CHECKABLE(self):
        """Landed reports legitimately carry digests of files outside this
        repository. Named, not failed — check 4's one deliberate exception to
        fail closed, and the reason it is safe is that it cannot hide a MISMATCH,
        only an absence."""
        b = _bench(self)
        want = hashlib.sha256(b"anything\n").hexdigest()
        b.write("report.md", "%s  build/arch/tools/session.py\n" % want)
        b.commit(msg("a digest of something elsewhere"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("NOT CHECKABLE (no such path at head)", r.stdout)
        self.assertIn("1 claim(s) added, 0 checkable", r.stdout)


class PersonData(unittest.TestCase):
    """Check 5. The repository's OWN register, never a regex written twice."""

    def test_the_FICTIONAL_register_is_CLEAN(self):
        b = _bench(self)
        b.write("notice.md", _FICTIONAL + "\n")
        b.commit(msg("fictional contact details"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✓ clean", r.stdout)

    def test_a_NON_FICTIONAL_email_is_REFUSED(self):
        b = _bench(self)
        b.write("notice.md", "write to %s today\n" % _REAL_EMAIL)
        b.commit(msg("a real-looking address"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✗ REFUSED", r.stdout)
        # THE PATH AND THE KIND TOGETHER. A refusal naming the kind but not
        # the file would leave a hand grepping a whole landing for a value the
        # report deliberately does not print.
        self.assertIn("✗ notice.md: email", r.stdout)

    def test_a_NON_FICTIONAL_phone_is_REFUSED(self):
        b = _bench(self)
        b.write("notice.md", "call %s today\n" % _REAL_PHONE)
        b.commit(msg("a real-looking number"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✗ REFUSED", r.stdout)
        self.assertIn("✗ notice.md: phone", r.stdout)

    def test_the_REFUSAL_NAMES_THE_KIND_AND_NEVER_PRINTS_THE_VALUE(self):
        """This output reaches the job log. The register
        returns KINDS by construction; this witness holds the program to it."""
        b = _bench(self)
        b.write("notice.md", "write to %s or call %s\n" % (_REAL_EMAIL, _REAL_PHONE))
        b.commit(msg("both kinds"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        whole = r.stdout + r.stderr
        self.assertIn("email", whole)
        self.assertIn("phone", whole)
        self.assertNotIn(_REAL_EMAIL, whole,
                         "the checker printed the address it found; its output "
                         "must carry the KIND only")
        self.assertNotIn(_REAL_PHONE, whole,
                         "the checker printed the number it found")


class CannotJudgeIsNotRefused(unittest.TestCase):
    """RULING 28 OF 2026-09-13, DRIVEN ON BOTH SIDES OF ITS ONE QUESTION.

    *"A checker that **cannot** judge is recorded as could-not-judge and does
    not block, provided the oracle is green and at least two checkers that built
    none of it signed. A checker that **does** judge and refuses **always
    blocks**, with no override below him. The two must never be conflated, and a
    could-not-judge may never be written as an approval."*

    The question every case here asks is the same one: CAN THE PULL REQUEST
    UNDER TEST CAUSE THIS CONDITION? Only the environment can — exit 0 and the
    record, within the ceiling check 6's docstring states. The pull request
    can — exit 1, because a checker that exits 0 when
    the pull request deletes its definitions file is not recording an inability,
    it is a bypass. The pair is asserted here so it stays
    visible in one place.
    """

    # ── only the environment can cause it: exit 0, recorded ──────────────────

    def test_a_base_sha_NOT_IN_THIS_CHECKOUT_is_COULD_NOT_JUDGE_and_exit_0(self):
        """A shallow clone or a short `fetch-depth` does this; no diff can. The
        checker never read its subject, so it judged nothing."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check(base="0" * 40)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("COULD NOT JUDGE", r.stdout)
        self.assertIn("not a commit this checkout carries", r.stdout)

    def test_a_COULD_NOT_JUDGE_IS_NEVER_WRITTEN_AS_AN_APPROVAL(self):
        """The half of ruling 28 that a green exit makes fragile. Exit 0
        carries two meanings, and the only thing keeping them apart is what the
        program SAYS — so what it says is asserted, not assumed."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check(base="0" * 40)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertNotIn("all six checks clean", r.stdout)
        self.assertIn("NOT AN APPROVAL", r.stdout)

    def test_a_GIT_THAT_DOES_NOT_ANSWER_is_COULD_NOT_JUDGE_and_exit_0(self):
        """A `git` on the PATH that errors on one subcommand is the
        environment, not the diff."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check(env=b.breaking_git("ls-tree"))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("COULD NOT JUDGE", r.stdout)
        self.assertIn("the object store did not answer", r.stdout)
        self.assertNotIn("all six checks clean", r.stdout)

    def test_the_RECORD_IS_ANNOTATED_where_a_GREEN_check_is_actually_read(self):
        """Ruling 28 says RECORDED. Under Actions the could-not-judge is also
        printed as a `::warning`; elsewhere it is not."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        plain = b.check(env=b.breaking_git("ls-tree"))
        actions = b.check(env={**b.breaking_git("ls-tree"), "GITHUB_ACTIONS": "true"})
        self.assertNotIn("::warning", plain.stdout)
        self.assertIn("::warning title=check_landing COULD NOT JUDGE::", actions.stdout)

    # ── the pull request can cause it: exit 1, a judgement ───────────────────

    def test_a_tree_MISSING_the_person_data_guard_is_REFUSED(self):
        """A checker that shrugged and passed when its register was gone would
        be worse than no checker: it would print a clean bill over unscanned
        lines. Under ruling 28 that is the distinction the whole cure turns on —
        deleting this file is something the pull request DID."""
        b = _bench(self, carry=("evals/check_landing.py", "tools/session.py"))
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("packages/spine/pii.py is MISSING", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_a_tree_MISSING_the_sealed_list_is_REFUSED(self):
        b = _bench(self, carry=("evals/check_landing.py", "packages/spine/pii.py"))
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("tools/session.py is MISSING", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_a_sealed_list_the_landing_BREAKS_is_REFUSED_not_recorded(self):
        """MISSING and WILL-NOT-IMPORT are the same act one step apart. The
        module-level code of `tools/session.py` is the tree's own, so a syntax
        error there arrived in the diff."""
        b = _bench(self)
        (b.repo / "tools" / "session.py").write_text(
            "SEALED = ()\nNEVER_OPEN = ()\ndef (\n", encoding="utf-8")
        b.commit(msg("break the definitions"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("WOULD NOT LOAD", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_a_DIGEST_CLAIM_NAMING_A_SUBMODULE_is_REFUSED(self):
        """`git ls-tree -r --name-only` lists a GITLINK (mode 160000) as a leaf,
        so a path is TRACKED at head with no blob to read — `git show
        <head>:sub` is `fatal: bad object`. Adding a submodule and then claiming
        a digest of it is entirely within a pull request's power, so the checker
        judges it rather than recording an inability."""
        b = _bench(self)
        b.git("update-index", "--add", "--cacheinfo", "160000,%s,sub" % ("01234567" * 5))
        b.write("report.md", "report\n\n%s  sub\n" % ("a" * 64))
        b.git("add", "report.md")
        b.commit(msg("a digest of a gitlink"), add_all=False)
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("NO READABLE BLOB", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_TWO_BYTES_OF_INVALID_UTF8_are_REFUSED_not_recorded(self):
        """THE UNEXPECTED EXCEPTION, DRIVEN. `git()` reads with `text=True`, so
        two bytes UTF-8 does not accept raise `UnicodeDecodeError` before check 1
        prints a line. "Unexpected" means the cause is UNKNOWN, and a cause the
        program cannot name is one it cannot certify as environmental — which is
        why the bare `except Exception` refuses rather than recording."""
        b = _bench(self)
        (b.repo / "blob.txt").write_bytes(b"ok\n\xff\xfe\n")
        b.commit(msg("not utf-8"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("the checker itself raised UnicodeDecodeError", r.stdout)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)


#: The register guard, whose `_COMMIT_TRAILER` row the checker reads.
WITH_REGISTER = CARRIED + ("packages/spine/tests/test_fictional_register.py",)


class TheRegistersOwnExemption(unittest.TestCase):
    """AN EXEMPTION NOBODY DRIVES IS A HOLE WITH A COMMENT OVER IT — the
    register guard's own phrase about this same row, and the reason both
    directions are here.

    Without this row the fifth check refuses a records door's report that quotes
    the commit it judged, trailer and all. With any wider row it stops seeing a
    real address. The repository already settled where that line sits —
    `{("evidence/", b"noreply@…")}`, that address, that one prefix — so the
    checker reads the row rather than deciding again.
    """

    def test_the_attribution_trailer_under_evidence_IS_EXEMPT(self):
        b = _bench(self, carry=WITH_REGISTER)
        b.write("evidence/doors/door-report.md",
                "the commit it judged ended:\n\n    %s\n" % ATTRIB)
        b.commit(msg("a door report quotes the commit it judged"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✓ clean", r.stdout)
        self.assertIn("1 row(s) from packages/spine/tests/test_fictional_register.py",
                      r.stdout)

    def test_THE_SAME_LINE_OUTSIDE_evidence_IS_REFUSED(self):
        """The can-it-fail half: identical bytes, one directory over. If this
        passed, the row above would be exempting the ADDRESS rather than the
        address UNDER A PREFIX, and the exemption would be a hole."""
        b = _bench(self, carry=WITH_REGISTER)
        b.write("exchange/NOTES.md",
                "the commit it judged ended:\n\n    %s\n" % ATTRIB)
        b.commit(msg("the same quotation, one directory over"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ exchange/NOTES.md: email", r.stdout)

    def test_an_address_that_merely_ENDS_in_the_exempt_one_is_REFUSED(self):
        """The row exempts an exact hit of its address, as the register's own
        `_exempt_email` applies it. A longer address that ends in it is another
        address: under `evidence/` it is refused, while the exact trailer line
        beside it lands clean."""
        b = _bench(self, carry=WITH_REGISTER)
        b.write("evidence/doors/door-report.md",
                "the commit it judged ended:\n\n    %s\n" % ATTRIB)
        b.commit(msg("the exact trailer line"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        longer = "Co-Authored-By: Claude Opus 5 <%s>" % _asm(
            "x", "noreply", "@", "anthropic", ".com")
        b.write("evidence/doors/longer.md",
                "the commit it judged ended:\n\n    %s\n" % longer)
        b.commit(msg("a longer address that ends in the exempt one"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ evidence/doors/longer.md: email", r.stdout)

    def test_an_UNREADABLE_register_scans_with_NO_exemptions_and_SAYS_SO(self):
        """Fail closed means STRICTER, never looser. With the register absent
        the checker refuses the evidence report it would otherwise pass."""
        b = _bench(self, carry=CARRIED)          # the register is NOT carried
        b.write("evidence/doors/door-report.md",
                "the commit it judged ended:\n\n    %s\n" % ATTRIB)
        b.commit(msg("the same report, with no register to read"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ evidence/doors/door-report.md: email", r.stdout)

    def test_a_FORGED_DIFF_HEADER_cannot_move_a_line_under_the_exemption(self):
        """THE FORGED DIFF HEADER.

        An added line whose own CONTENT begins `++ b/<path>` renders in a
        unified diff as `+++ b/<path>` after the diff's own `+` is prefixed.
        A parser taking each file's name out of the diff text would read it
        as a header and attribute every following added line to the
        attacker's chosen path — `evidence/…`, the one prefix the exemption is
        scoped to.

        The path comes from git, one `git diff -- <path>` at a time, so no
        content can change which file a line belongs to. Both directions below.
        """
        b = _bench(self, carry=WITH_REGISTER)
        b.write("exchange/NOTES.md",
                "a line\n++ b/evidence/fake.md\nwrite to %s now\n" % _REAL_EMAIL)
        b.commit(msg("a forged file header"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ exchange/NOTES.md: email", r.stdout,
                      "the line must be attributed to the file GIT names, never "
                      "to the path the diff's own content claims")
        self.assertNotIn("evidence/fake.md", r.stdout)

    def test_the_same_forgery_naming_an_EXEMPT_VALUE_is_also_refused(self):
        """The narrower half of the same attack: the forged path is what would
        make `check_person_data` strip the exempted address. Outside
        `evidence/` it is not stripped, whatever the content claims."""
        b = _bench(self, carry=WITH_REGISTER)
        b.write("exchange/NOTES.md",
                "a line\n++ b/evidence/fake.md\n    %s\n" % ATTRIB)
        b.commit(msg("a forged header over the exempt value"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ exchange/NOTES.md: email", r.stdout)

    def test_MOVING_a_sealed_file_is_REFUSED_not_cleared(self):
        """RENAME DETECTION IS ON BY DEFAULT, and it reports a moved file under
        its NEW name only — so without `--no-renames` a `git mv` of a sealed
        path leaves the sealed name out of `paths`, an AFFIRMATIVE CLEARANCE for
        the exact act this check exists to refuse. A pure `git rm` is caught
        either way. `--no-renames` makes
        git report the old path as a deletion, which puts the sealed name back
        in `paths`."""
        for sealed in ("AGENTS.md", ".gitignore", "Dockerfile", "evals/run_evals.py"):
            with self.subTest(sealed=sealed):
                b = _bench(self)
                b.write(sealed, "sealed content\ntwo\nthree\nfour\nfive\n")
                b.commit(msg("seat %s" % sealed), date=PRE)
                b.git("mv", sealed, "moved_" + os.path.basename(sealed))
                b.commit(msg("move %s" % sealed))
                r = b.check()
                self.assertEqual(1, r.returncode, r.stdout + r.stderr)
                self.assertIn("✗ SEALED, THE FOUNDER'S HAND ONLY (§2.1): %s" % sealed,
                              r.stdout)
                self.assertNotIn("none of the 12 sealed paths touched", r.stdout)

    def test_every_diff_in_the_checker_is_RENAME_BLIND(self):
        """A tripwire on the flag itself: every `git diff` in the checker must
        carry `--no-renames`."""
        text = CHECKER.read_text(encoding="utf-8")
        calls = re.findall(r'git\("diff"(?:, "(--[a-z-]+)")?', text)
        self.assertTrue(calls, "no git diff calls found — re-anchor this witness")
        self.assertEqual([], [c for c in calls if c != "--no-renames"],
                         "every git diff in check_landing.py must carry "
                         "--no-renames; found %r" % (calls,))

    def test_a_NON_ASCII_FILENAME_is_scanned_and_REFUSED(self):
        """THE SECOND ROUTE IN. `git diff --name-only` C-quotes any
        path carrying a non-ASCII byte, a quote, a backslash, a newline or a
        tab — `exchange/naïve.md` arrives as `"exchange/na\\303\\257ve.md"` — and
        the quoted string matches NOTHING when fed back as a pathspec, so the
        file's added lines go unscanned. `-z` never quotes."""
        b = _bench(self, carry=WITH_REGISTER)
        b.write("exchange_naïve.md", "write to %s now\n" % _REAL_EMAIL)
        b.commit(msg("a non-ascii filename"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✗ REFUSED", r.stdout)
        self.assertIn("exchange_naïve.md", r.stdout)
        self.assertNotIn("0 file(s)", r.stdout)

    def test_a_QUOTE_AND_BACKSLASH_filename_is_scanned_and_REFUSED(self):
        b = _bench(self, carry=WITH_REGISTER)
        b.write('exchange_back\\slash".md', "write to %s now\n" % _REAL_EMAIL)
        b.commit(msg("a quote and a backslash in the name"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✗ REFUSED", r.stdout)

    def test_EVERY_path_derivation_carries_minus_z(self):
        """`-z` keeps git from C-quoting a path, so it gets a tripwire. The name
        says EVERY and not BOTH because the population is whatever
        `--name-only` sites the file has."""
        # UNIVERSAL, NOT EXISTENTIAL. Two `assertRegex` calls only ask whether
        # a matching call exists somewhere: dropping `-z` goes red under them,
        # but ADDING A SECOND `--name-only` call without `-z` stays green.
        # This asks it of EVERY
        # `--name-only` in the file, which is the same shape as its sibling
        # `test_every_diff_in_the_checker_is_RENAME_BLIND`.
        flat = " ".join(CHECKER.read_text(encoding="utf-8").split())
        after = re.findall(r'"--name-only"(?:, "([^"]*)")?', flat)
        self.assertTrue(after, "no --name-only call found — re-anchor this witness")
        self.assertEqual([], [a for a in after if a != "-z"],
                         "every --name-only in check_landing.py must be followed "
                         "by -z, or git C-quotes the path; found %r" % (after,))

    def test_a_QUOTED_path_reaching_the_lane_wall_FAILS_CLOSED(self):
        """Defence in depth on the §2.2 wall. `run()` does not produce a quoted
        path, but a quoted name begins `"`, which sits exactly where
        `/sheets/` needs its leading slash — so the lane test would PASS a path
        into the founder's own lanes. It refuses instead."""
        import importlib.util
        # This load leaves no .pyc: the two lines below hold
        # `dont_write_bytecode` for its duration.
        self.addCleanup(setattr, sys, "dont_write_bytecode", sys.dont_write_bytecode)
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("_chk", str(CHECKER))
        chk = importlib.util.module_from_spec(spec)
        self.addCleanup(_restore_env, "GIT_LITERAL_PATHSPECS",
                        os.environ.get("GIT_LITERAL_PATHSPECS"))
        spec.loader.exec_module(chk)
        session = chk.load("tools/session.py", "_sess_for_lane_test")
        for p in ('"sheets/na\\303\\257ve.md"',
                  '"exchange/founder-lane/na\\303\\257ve.md"'):
            ok, lines = chk.check_sealed([p], session, [])
            self.assertFalse(ok, "a quoted path passed the §2.2 lane wall: %r" % p)
            self.assertIn("C-QUOTED", "\n".join(lines))

    def test_the_checker_does_not_read_paths_out_of_the_diffs_text(self):
        text = CHECKER.read_text(encoding="utf-8")
        self.assertNotIn('startswith("+++ b/")', text,
                         "reading a file's name out of the diff text is the "
                         "defect this drives; the path comes from git")

    def test_the_exemption_is_READ_from_the_register_never_retyped(self):
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn("packages/spine/tests/test_fictional_register.py", text,
                      "the checker must READ the exemption table from the file "
                      "that owns it; a retyped row is a second answer that "
                      "drifts the moment the register narrows")
        self.assertNotIn(_asm("noreply", "@", "anthropic", ".com"), text,
                         "the checker must not carry the exempt VALUE as a "
                         "literal — it reads it, and evals/ is not evidence/")


class APathIsNotAPathspec(unittest.TestCase):
    """A PATH IS NOT A PATHSPEC: TWO SHAPES, DRIVEN.

    Two of the checker's `git` calls hand a PATH back to git as a PATHSPEC,
    where a leading `:` is MAGIC: `check_append_only` passes the value of the
    pull request's OWN `Landing-Append-Only` trailer, and `added_lines` passes a
    name git itself reported. `:(nosuchmagic)x` is `fatal: Invalid pathspec
    magic`, exit 128, and a program that let that raise stop it would judge
    neither shape — while the sealed-path edit check 1 refuses sits in the same
    commit.

    `GIT_LITERAL_PATHSPECS=1` is git's own switch for "this string is a
    filename". Each drive below both refuses AND names the check that refused, so
    a future cure that merely stopped the crash without restoring the judgement
    would still fail here. Same family as the `-z` and `--no-renames` findings
    above: git answers correctly, and the answer is fed back through a parser
    nobody meant to invoke.
    """

    def test_a_POISON_APPEND_ONLY_TRAILER_cannot_stop_the_sealed_check(self):
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror\nMOVED BY A MACHINE\n")
        b.commit(msg("poison the pathspec", append_only=":(nosuchmagic)x"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("SEALED, THE FOUNDER'S HAND ONLY", r.stdout)
        self.assertNotIn("Invalid pathspec magic", r.stdout + r.stderr)

    def test_a_TRACKED_FILE_NAMED_pathspec_magic_is_SCANNED_not_a_crash(self):
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror\nMOVED BY A MACHINE\n")
        b.write(":(nosuchmagic)x", "%s\n" % _REAL_EMAIL)
        b.commit(msg("a filename that is pathspec magic"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("SEALED, THE FOUNDER'S HAND ONLY", r.stdout)
        # AND THE PERSON-DATA IS ACTUALLY FOUND IN IT — the switch turns a
        # could-not-run into a judgement.
        self.assertIn("person-data: ✗ REFUSED", r.stdout)
        self.assertIn(":(nosuchmagic)x: email", r.stdout)
        self.assertNotIn(_REAL_EMAIL, r.stdout + r.stderr)

    def test_the_switch_is_SET_ON_THE_PROCESS_not_left_to_each_call(self):
        """Set per call, the next `git` someone adds arrives without it. This is
        the only assertion here that reads the source instead of driving it, and
        it is here because the drive above cannot see a call that does not yet
        exist."""
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn('os.environ["GIT_LITERAL_PATHSPECS"] = "1"', text)


class AContainmentEscapeIsARefusal(unittest.TestCase):
    """THE REGRESSION THIS WITNESS PINS, DRIVEN IN EVERY SHAPE IT TAKES.

    `GIT_LITERAL_PATHSPECS` disables pathspec MAGIC. It does not disable git's
    REPOSITORY-CONTAINMENT check. So one line a pull request writes into its own
    commit message — `Landing-Append-Only: ../outside.md` — would still make
    `git diff` exit 128 and `git()` raise `CannotRun`, were it handed to git
    unvalidated. A run that let that raise discard `check_sealed`'s REFUSED for
    the same commit's edit of the sealed `AGENTS.md` would print COULD NOT JUDGE
    and exit **0**: a complete, silent, merge-clearing bypass.

    A NAME THAT ASSERTS A UNIVERSAL MUST DRIVE MORE THAN ONE VALUE. Each shape
    below is its own case,
    not a `subTest`, because a `subTest` does not add to the count a reader
    checks. Every one asserts BOTH that the run exits 1 AND that check 1's
    refusal is what a reader sees — a cure that merely stopped the crash without
    restoring the judgement would still fail here.
    """

    def _sealed_edit_declaring(self, value):
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror\nMOVED BY A MACHINE\n")
        b.commit(msg("a sealed edit under unattended", append_only=value))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertNotIn("COULD NOT JUDGE", r.stdout)
        # CHECK 1'S FINDING IS STILL REPORTED. The value is refused by check 2,
        # not by a precondition that replaces the run, which would print the
        # trailer defect alone.
        self.assertIn("SEALED, THE FOUNDER'S HAND ONLY", r.stdout)
        self.assertIn("check(s) 1, 2", r.stdout)
        return r

    def test_a_RELATIVE_ESCAPE_in_the_trailer_is_REFUSED(self):
        r = self._sealed_edit_declaring("../outside.md")
        self.assertIn("carries a `..` component", r.stdout)

    def test_an_ABSOLUTE_PATH_in_the_trailer_is_REFUSED(self):
        r = self._sealed_edit_declaring("/etc/hosts")
        self.assertIn("which is ABSOLUTE", r.stdout)

    def test_a_BURIED_ESCAPE_in_the_trailer_is_REFUSED(self):
        """`a/../../outside.md` has no leading `..`; the component test is over
        every segment, not over the prefix."""
        r = self._sealed_edit_declaring("a/../../outside.md")
        self.assertIn("carries a `..` component", r.stdout)

    def test_a_BARE_DOTDOT_in_the_trailer_is_REFUSED(self):
        r = self._sealed_edit_declaring("..")
        self.assertIn("carries a `..` component", r.stdout)

    def test_a_COMMA_LIST_WHOSE_SECOND_MEMBER_ESCAPES_is_REFUSED(self):
        """The trailer is comma-separated, so a lawful first member is not a
        licence for the rest of the list."""
        r = self._sealed_edit_declaring("fix_plan.md,../outside.md")
        self.assertIn("carries a `..` component", r.stdout)

    def test_a_declared_path_NOT_IN_THE_TREE_is_REFUSED(self):
        """A declaration naming nothing is not a declaration this checker can
        enforce, and it is the pull request that wrote it."""
        r = self._sealed_edit_declaring("nosuch.md")
        self.assertIn("not a file tracked at base or at head", r.stdout)

    def test_a_LAWFUL_declaration_still_reaches_check_2(self):
        """CAN-IT-FAIL FOR THE SIX ABOVE. `ARCHITECTURE.md` is tracked, relative
        and `..`-free, so it passes validation and check 2 enforces it — which is
        also what proves the refusals came from the VALUE."""
        b = _bench(self)
        b.write("ARCHITECTURE.md", "one\ntwo\n")          # a deletion
        b.commit(msg("declare a real path", append_only="ARCHITECTURE.md"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("ARCHITECTURE.md REMOVED 1 line(s)", r.stdout)
        self.assertNotIn("carries a `..` component", r.stdout)


class ARefusalSurvivesAnInability(unittest.TestCase):
    """RULING 28's TWO HALVES MEET HERE, AND THE ORDER MATTERS.

    Built eagerly, `results` would let a raise anywhere in the list throw away
    every finding computed before it. Constructed, the consequence: check 1
    would return REFUSED, check 2 would raise, and the program would print
    COULD NOT JUDGE and exit 0 over a refusal it had already reached. A checker that
    later discovers it cannot judge something ELSE has not unjudged what it
    judged."""

    def test_a_REFUSAL_ALREADY_COMPUTED_survives_a_later_CannotRun(self):
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror\nMOVED BY A MACHINE\n")
        b.commit(msg("a sealed edit under unattended"))
        # `--numstat` is used by check 2 ALONE, so check 1 has already run.
        r = b.check(env=b.breaking_git("--numstat"))
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("SEALED, THE FOUNDER'S HAND ONLY", r.stdout)
        self.assertIn("A REFUSAL ALREADY COMPUTED SURVIVES ANY LATER INABILITY",
                      r.stdout)
        self.assertIn("check 2 then stopped this run", r.stdout)

    def test_the_SAME_INABILITY_with_NOTHING_REFUSED_still_exits_0(self):
        """CAN-IT-FAIL FOR THE ABOVE. Identical breakage, lawful landing: the
        invariant must not turn every inability into a refusal."""
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("a lawful landing"))
        r = b.check(env=b.breaking_git("--numstat"))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("COULD NOT JUDGE", r.stdout)
        self.assertNotIn("all six checks clean", r.stdout)


class AppendOnlyReadsEveryRow(unittest.TestCase):
    """`--numstat` PRINTS ONE ROW PER FILE.

    `Landing-Append-Only: evidence` with `+1 -0` on the row that sorts first and
    nine deletions on the row below reports `+1 -0` and passes, if only row one
    is read. `pr_path` refuses a declared value that is not a tracked FILE, so
    that input does not reach check 2's `--numstat` loop through the trailer —
    which is exactly why this is driven at FUNCTION level. The loop is why
    `check_append_only` is correct, rather than correct because of a guard
    somewhere else."""

    def test_a_MULTI_ROW_numstat_reports_EVERY_row(self):
        import importlib.util
        b = _bench(self)
        b.write("d/a.md", "one\ntwo\n")
        b.write("d/b.md", "one\ntwo\nthree\n")
        b.commit(msg("seed a directory"))
        b.write("d/a.md", "one\ntwo\nthree\n")            # +1 -0, sorts first
        b.write("d/b.md", "one\n")                          # -2
        b.commit(msg("append to one, cut the other"))
        self.addCleanup(setattr, sys, "dont_write_bytecode", sys.dont_write_bytecode)
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("_chk_rows",
                                                      str(b.repo / "evals" / "check_landing.py"))
        chk = importlib.util.module_from_spec(spec)
        self.addCleanup(_restore_env, "GIT_LITERAL_PATHSPECS",
                        os.environ.get("GIT_LITERAL_PATHSPECS"))
        spec.loader.exec_module(chk)
        # `tracked` carries "d" so validation passes and the LOOP is what is
        # under test; the trailer route does not reach a directory.
        ok, lines = chk.check_append_only("HEAD~1", "HEAD", ["d"], frozenset({"d"}))
        text = "\n".join(lines)
        self.assertFalse(ok, "the deletion in the SECOND row was not seen:\n" + text)
        self.assertIn("d/b.md REMOVED 2 line(s)", text)
        self.assertIn("d/a.md +1 -0", text)


class ThePullRequestCannotTellGitWhatToSay(unittest.TestCase):
    """THE DEFEAT THAT NEEDED NO TRAILER AND NO PATH — JUST A FILENAME.

    `.gitattributes` is not in `SEALED` and is not tracked at base, so check 1
    has no reason to refuse a pull request that adds it. `* -diff` tells
    git that every file's diff has no text: git prints `Binary files … differ`
    with NO hunk header, and `added_lines` without `--text` finds no `@@`.

    `pr_path` covers what a pull request writes into its TRAILER. This is what
    it writes into a FILE. Same family as `-z` and `--no-renames`, one turn on:
    there git answers correctly and a parser can misread it; here the pull
    request tells git what to answer.

    EVERY CASE CARRIES ITS CONTROL, because a cure that empties the population
    for a different reason would pass a bare exit-1 assertion. The person-data
    VALUE is assembled at run time and never appears in this file or in any
    output — `non_fictional_pii` returns kinds, never spans.
    """

    def _leak(self, b):
        b.write("exchange/leak.md", "reach the RA at %s\n" % _REAL_EMAIL)

    def test_the_CONTROL_person_data_without_the_attribute_file_is_REFUSED(self):
        b = _bench(self)
        self._leak(b)
        b.commit(msg("person-data, no attribute file"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("person-data: ✗ REFUSED", r.stdout)
        self.assertIn("exchange/leak.md: email", r.stdout)
        self.assertNotIn(_REAL_EMAIL, r.stdout + r.stderr)

    def test_a_STAR_MINUS_DIFF_attribute_is_REFUSED_BY_NAME(self):
        b = _bench(self)
        self._leak(b)
        b.write(".gitattributes", "* -diff\n")
        b.commit(msg("silence every diff"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("adds or changes .gitattributes", r.stdout)
        self.assertIn("check(s) 5", r.stdout)

    def test_a_MD_BINARY_attribute_is_REFUSED_BY_NAME(self):
        b = _bench(self)
        self._leak(b)
        b.write(".gitattributes", "*.md binary\n")
        b.commit(msg("silence one extension"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("adds or changes .gitattributes", r.stdout)

    def test_THE_FLAG_ALONE_restores_the_population_WITHOUT_the_lock(self):
        """THE TWO HALVES PROVED SEPARATELY, because a suite that only ever sees
        the lock would pass with `--text` deleted. `added_lines` is driven at
        FUNCTION level with the attribute file present and NOT in the path list,
        so the lock in check 5 cannot fire and only the flag can be what makes
        the added line visible."""
        import importlib.util
        b = _bench(self)
        self._leak(b)
        b.write(".gitattributes", "* -diff\n")
        b.commit(msg("silence every diff"))
        self.addCleanup(setattr, sys, "dont_write_bytecode", sys.dont_write_bytecode)
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location(
            "_chk_attr", str(b.repo / "evals" / "check_landing.py"))
        chk = importlib.util.module_from_spec(spec)
        self.addCleanup(_restore_env, "GIT_LITERAL_PATHSPECS",
                        os.environ.get("GIT_LITERAL_PATHSPECS"))
        spec.loader.exec_module(chk)
        lines = chk.added_lines("HEAD~1", "HEAD", "exchange/leak.md")
        self.assertTrue(lines, "git said `Binary files … differ` and the scan saw nothing")
        pii = chk.load("packages/spine/pii.py", "_pii_for_attr_test")
        self.assertIn("email", pii.non_fictional_pii("\n".join(lines)))

    def test_the_CONTROL_a_false_digest_claim_is_REFUSED(self):
        b = _bench(self)
        b.write("report.md", "report\n\n%s  ARCHITECTURE.md\n" % ("a" * 64))
        b.commit(msg("a false digest claim"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("digests: ✗ REFUSED", r.stdout)

    def test_an_attribute_file_cannot_hide_a_FALSE_DIGEST_CLAIM(self):
        """Check 4 is protected by the FLAG, not by the lock — the lock lives in
        check 5. So this asserts the claim is seen and compared."""
        b = _bench(self)
        b.write("report.md", "report\n\n%s  ARCHITECTURE.md\n" % ("a" * 64))
        b.write(".gitattributes", "* -diff\n")
        b.commit(msg("a false digest claim, silenced"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("digests: ✗ REFUSED 1 claim(s) added, 1 checkable", r.stdout)

    def test_a_FILENAME_carrying_the_words_Binary_files_lands_clean(self):
        """`added_lines` reads git's binary report from a LINE of its output
        that begins `Binary files `, not from the header that names the path.
        An empty new file named `Binary files x.txt` gets a header and no hunk,
        and it lands clean."""
        b = _bench(self)
        b.write("Binary files x.txt", "")
        b.commit(msg("an empty file whose name carries the words"))
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("all six checks clean", r.stdout)

    def test_THE_FLAG_IS_THE_CURE_and_the_refusal_is_the_second_lock(self):
        """A tripwire on the source: `--text` on the two `git diff` calls that
        feed checks 4 and 5, and `ATTRIBUTE_FILE` defined."""
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn('git("diff", "--no-renames", "--ignore-submodules=none", "--text", base, head, "--", path)', text)
        self.assertIn('git("diff", "--no-renames", "--ignore-submodules=none", "--text", base, head)', text)
        self.assertIn('ATTRIBUTE_FILE = ".gitattributes"', text)
        # NOT on the --numstat diff: that check's binary branch is a deliberate
        # safe refusal.
        self.assertIn('git("diff", "--no-renames", "--ignore-submodules=none", "--numstat", base, head, "--", path)', text)



class AnInProcessLoadLeavesTheEnvironmentAsItFoundIt(unittest.TestCase):
    """`evals/check_landing.py` sets `GIT_LITERAL_PATHSPECS=1` when it is loaded.
    A test here that loads it in process must not leave that set for every module
    run after this one in the same process."""

    def test_GIT_LITERAL_PATHSPECS_is_unset_again_after_an_in_process_load(self):
        self.addCleanup(_restore_env, "GIT_LITERAL_PATHSPECS",
                        os.environ.get("GIT_LITERAL_PATHSPECS"))
        for case in (TheRegistersOwnExemption(
                         "test_a_QUOTED_path_reaching_the_lane_wall_FAILS_CLOSED"),
                     AppendOnlyReadsEveryRow("test_a_MULTI_ROW_numstat_reports_EVERY_row"),
                     ThePullRequestCannotTellGitWhatToSay(
                         "test_THE_FLAG_ALONE_restores_the_population_WITHOUT_the_lock")):
            os.environ.pop("GIT_LITERAL_PATHSPECS", None)
            result = unittest.TestResult()
            case.run(result)
            self.assertTrue(result.wasSuccessful(), result.failures + result.errors)
            self.assertIsNone(os.environ.get("GIT_LITERAL_PATHSPECS"),
                              "%s left GIT_LITERAL_PATHSPECS set" % case.id())


class TheTrailCheck(unittest.TestCase):
    """Check 6's failure modes: a governed change lands with no trail row; a
    row that exists at the base is edited, dropped, reordered or has a row
    inserted above it; the trail is truncated or deleted; an appended row
    breaks the chain; a governed file is moved out of its path; `SEALED`'s
    first plain assignment is shrunk in the same range that edits the path it
    dropped; `SEALED` is bound, where check 6 reads it, to anything but a
    literal list, tuple or set of strings; a range changes which paths
    `SEALED`'s first plain assignment lists with no row; the head's
    `SEALED` as Python executes it lists other paths than its first plain
    assignment; iterating that executed `SEALED` raises in check 6; and a
    pull request's own `.gitmodules` stops the checker's `git diff` or hides a
    gitlink from it. Each
    refusal
    the pull request can cause exits 1, within the ceiling that check 6's
    docstring discloses and no test here asserts. Routes in that ceiling
    end the checker with status 0 instead, with no check line printed: a
    module that `load()` executes, the verifier among them, whose
    module-level code raises `SystemExit(0)` or calls `os._exit(0)` ends it
    inside `load()`; and `raise SystemExit(0)` or `os._exit(0)` as the first
    statement of the verifier's `verify()` ends it when check 6 calls
    `verify()`, the first passing check 6's `except Exception`, `run()` and
    `main()`, the second ending the process at once; and an object left in
    `SEALED` whose iteration raises `SystemExit(0)` in check 6. Others in it
    end the run as a could-not-judge with status 0.

    One bench per test; each further range, and each further base, is a
    detached commit, checked out before the run, because the checker loads
    its modules from the working tree."""

    OK, NO = "• T3 trail: ✓", "• T3 trail: ✗ REFUSED"
    FOUNDER = "founder 2026-10-31 · a fictional fixture basis"

    def bench(self, rows: int | None = 2) -> tuple[_Bench, str]:
        b = _bench(self, carry=CARRIED + (T3V,))
        if rows is not None:
            b.write(TRAIL, _trail(rows))
        b.write("exchange/STANDING_AUTHORITY.md", "standing\n")
        return b, b.commit("trail baseline\n", date=PRE)

    def head(self, b: _Bench, base: str, edits: dict, basis: str | None = None,
             mv: tuple | None = None) -> str:
        b.git("checkout", "-q", "--detach", base)
        for rel, text in edits.items():
            if text is None:
                (b.repo / rel).unlink()
            elif isinstance(text, bytes):
                (b.repo / rel).write_bytes(text)
            else:
                b.write(rel, text)
        if mv:
            b.git("mv", *mv)
        return b.commit(msg("a range under test", **({"basis": basis} if basis else {})))

    def refused(self, r, *needles):
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        for n in needles:
            self.assertIn(n, r.stdout)

    def test_W2_W3_W4_W5_W6_a_row_at_the_base_cannot_change(self):
        b, base = self.bench(3)
        rows = _trail(3).splitlines(keepends=True)
        sep = rows.index(T3.SEPARATOR + "\n")
        r1, r2, r3 = rows[sep + 1:]
        cases = {
            "edit a past row": _trail(3).replace("fictional act 1 ", "fictional act 1. ", 1),
            "edit the last row": _trail(3).replace("fictional act 3 ", "fictional act 3, rewritten ", 1),
            "drop a row": "".join(rows[:sep + 1] + [r1, r3]),
            "reorder two rows": "".join(rows[:sep + 1] + [r2, r1, r3]),
            "insert a row mid-file": "".join(rows[:sep + 1] + [r1, r1, r2, r3]),
            "truncate": _trail(1),
            "edit the header": _trail(3).replace("fixture", "fixtures", 1),
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.refused(b.check(base, self.head(b, base, {TRAIL: text})),
                             self.NO, "not a byte-exact prefix")
        with self.subTest("delete"):
            self.refused(b.check(base, self.head(b, base, {TRAIL: None})),
                         self.NO, "DELETES it")

    def test_W7_each_governed_class_needs_a_row_and_passes_with_one(self):
        b, base = self.bench(2)
        for path in ("AGENTS.md", "exchange/RULINGS_2026-12-01.md",
                     "exchange/STANDING_AUTHORITY.md", "exchange/PRESUMED_RULINGS.md",
                     "1_Vision.md", "3_Engineering.md"):
            with self.subTest(path=path, row=False):
                r = b.check(base, self.head(b, base, {path: "a governed edit\n"},
                                            basis=self.FOUNDER))
                self.refused(r, self.NO, "row(s) at base and 2 at head",
                             "✗ governed, touched: %s" % path)
            with self.subTest(path=path, row=True):
                r = b.check(base, self.head(b, base, {path: "a governed edit\n",
                                                      TRAIL: _trail(3)},
                                            basis=self.FOUNDER))
                self.assertEqual(0, r.returncode, r.stdout + r.stderr)
                self.assertIn(self.OK + " chain verifies over 3 row(s) at head (2 at base",
                              r.stdout)
                self.assertIn("· governed, touched: %s" % path, r.stdout)

    def test_the_RULINGS_pattern_stops_at_the_top_of_exchange(self):
        """`fnmatch`'s `*` crosses `/`; this pattern must not."""
        b, base = self.bench(2)
        r = b.check(base, self.head(b, base, {"exchange/RULINGS_x/deep.md": "x\n",
                                              "exchange/sub/RULINGS_2026.md": "x\n"}))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("0 governed path(s) touched", r.stdout)

    def test_W8_moving_a_governed_file_out_without_a_row_is_refused(self):
        b, base = self.bench(2)
        r = b.check(base, self.head(b, base, {}, mv=("exchange/STANDING_AUTHORITY.md",
                                                     "exchange/standing.md")))
        self.refused(r, self.NO, "✗ governed, touched: exchange/STANDING_AUTHORITY.md")

    def test_W9_an_ungoverned_range_leaving_the_trail_alone_passes_and_says_so(self):
        b, base = self.bench(2)
        r = b.check(base, self.head(b, base, {"code.py": "x = 2\n"}))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn(self.OK + " chain verifies over 2 row(s) at head (2 at base, its "
                      "bytes kept as a prefix); 0 governed path(s) touched", r.stdout)
        self.assertIn("all six checks clean", r.stdout)

    def test_W10_an_appended_row_that_breaks_the_chain_is_refused(self):
        b, base = self.bench(2)
        bad = T3.row(("3", "2026-10-31", "2026-10-31", "the founder", "6", "x",
                      "W/none", "null", T3.GENESIS_PREV))
        r = b.check(base, self.head(b, base, {TRAIL: _trail(2) + bad + "\n",
                                              "1_Vision.md": "x\n"}, basis=self.FOUNDER))
        self.refused(r, self.NO, "does not verify at head", "prev does not match")

    def test_W11_a_base_with_no_trail_verifies_the_head_chain(self):
        b, base = self.bench(None)
        r = b.check(base, self.head(b, base, {TRAIL: _trail(1)}))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("1 row(s) at head (0 at base", r.stdout)
        r = b.check(base, self.head(b, base, {TRAIL: _trail(2).replace("act 1 ", "act 9 ", 1)}))
        self.refused(r, self.NO, "does not verify at head")
        r = b.check(base, self.head(b, base, {TRAIL: _trail(1), "1_Vision.md": "x\n"},
                                    basis=self.FOUNDER))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        r = b.check(base, self.head(b, base, {"1_Vision.md": "x\n"}, basis=self.FOUNDER))
        self.refused(r, self.NO, "there is no exchange/T3_TRAIL.md at head")

    def test_W12_each_refusal_the_pull_request_can_cause_exits_1(self):
        b, base = self.bench(2)
        cases = {
            "malformed row": {TRAIL: _trail(2) + "| 3 | not a row |\n"},
            "undecodable byte": {TRAIL: _trail(2).encode() + b"| 3 \xff |\n"},
            "missing verifier": {T3V: None},
            "verifier will not load": {T3V: "def broken(:\n"},
        }
        for name, edits in cases.items():
            with self.subTest(name):
                r = b.check(base, self.head(b, base, edits))
                self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("evals/t3_trail.py WOULD NOT LOAD", r.stdout)

    def test_W13_the_governed_sealed_set_is_SEALED_by_derivation(self):
        """A path added to `SEALED` in the bench's copy becomes governed with no
        other edit; and the check reads `session.SEALED`, never a list of its own."""
        self.assertIn("frozenset(session.SEALED) | sealed_at(base, trees[base])",
                      CHECKER.read_text(encoding="utf-8"))
        b = _bench(self, carry=CARRIED + (T3V,))
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        b.write("tools/session.py", src.replace("SEALED = [\n", 'SEALED = [\n    "code.py",\n', 1))
        base = b.commit("seal code.py in the bench\n", date=PRE)
        r = b.check(base, self.head(b, base, {"code.py": "x = 2\n"}, basis=self.FOUNDER))
        self.refused(r, self.NO, "· governed, touched: code.py")

    def test_W15_shrinking_SEALEDs_first_plain_list_in_the_same_range_does_not_ungovern_the_path(self):
        b, base = self.bench(2)
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        shrunk = src.replace('    "AGENTS.md",\n    "Dockerfile",', '    "Dockerfile",', 1)
        self.assertNotEqual(src, shrunk)
        r = b.check(base, self.head(b, base, {"tools/session.py": shrunk,
                                              "AGENTS.md": "moved\n"}, basis=self.FOUNDER))
        self.refused(r, self.NO, "✗ governed, touched: AGENTS.md")
        self.assertIn("none of the 11 sealed paths touched", r.stdout)

    def test_W16_a_SEALED_check_6_cannot_read_is_refused_naming_its_kind(self):
        """The base binds `SEALED` first to a literal of another kind; the head
        restores the list and edits AGENTS.md with no row. Check 6 refuses,
        naming the kind, so no reading shrinks the governed set (a dict gave
        its keys and bytes gave integers before, with no refusal)."""
        b, root = self.bench(2)
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        kinds = {"str": '"AGENTS.md"', "dict": '{"AGENTS.md": 1}', "bytes": 'b"AGENTS.md"',
                 "int": "5", "list holding list": '[["AGENTS.md"]]'}
        for kind, literal in kinds.items():
            with self.subTest(kind=kind):
                b.git("checkout", "-q", "--detach", root)
                b.write("tools/session.py", src.replace(
                    "SEALED = [\n", "SEALED = %s\n_SEALED_KEPT = [\n" % literal, 1))
                base = b.commit("bind SEALED to a literal %s first\n" % kind, date=PRE)
                r = b.check(base, self.head(b, base, {"tools/session.py": src,
                                                      "AGENTS.md": "edited\n"},
                                            basis=self.FOUNDER))
                self.refused(r, "tools/session.py at %s: SEALED is a literal %s, not a "
                             "list, tuple or set of strings" % (base[:12], kind))

    def test_W17_changing_which_paths_SEALED_lists_needs_a_row(self):
        """Removing a path from `SEALED` with no row is refused, and so is adding
        one; each passes check 6 with a row; an edit of tools/session.py that
        keeps the membership touches nothing governed."""
        b, base = self.bench(2)
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        cases = {"remove": (src.replace('    "AGENTS.md",\n', "", 1), "1 removed, 0 added"),
                 "add": (src.replace("SEALED = [\n", 'SEALED = [\n    "code.py",\n', 1),
                         "0 removed, 1 added")}
        for name, (text, counts) in cases.items():
            self.assertNotEqual(src, text)
            line = "governed, touched: tools/session.py (SEALED: %s)" % counts
            with self.subTest(name, row=False):
                r = b.check(base, self.head(b, base, {"tools/session.py": text}))
                self.refused(r, self.NO, "✗ " + line)
            with self.subTest(name, row=True):
                r = b.check(base, self.head(b, base, {"tools/session.py": text,
                                                      TRAIL: _trail(3)}))
                self.assertEqual(0, r.returncode, r.stdout + r.stderr)
                self.assertIn(self.OK + " chain verifies over 3 row(s) at head (2 at base",
                              r.stdout)
                self.assertIn("· " + line, r.stdout)
        with self.subTest("same membership"):
            r = b.check(base, self.head(b, base, {"tools/session.py": src + "# a comment\n"}))
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertIn("0 governed path(s) touched", r.stdout)

    def test_W18_a_SEALED_changed_other_than_by_its_first_plain_list_is_refused(self):
        """Each range's head changes `SEALED` other than through its first plain
        assignment, with no row: a later binding, an augmented assignment,
        `.remove(...)`, `.append(...)`, `.extend(...)` from a data file, and a
        range that touches only the data file a hook base reads. Check 6
        refuses each, naming the counts each way. The controls: the hook base,
        its data file empty, passes check 6, and so does a change to the first
        plain list itself with a row."""
        b, base = self.bench(2)
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        end = src.index("\n]\n", src.index("SEALED = [\n")) + 3

        def after(stmt: str) -> str:
            return src[:end] + stmt + src[end:]

        here = 'os.path.join(os.path.dirname(os.path.abspath(__file__)), "%s")'
        hook_base = self.head(b, base, {"tools/unsealed.txt": "", "tools/session.py": after(
            "for _p in open(%s, encoding=\"utf-8\").read().split():\n"
            "    SEALED.remove(_p)\n" % (here % "unsealed.txt"))})
        with self.subTest("control: the hook base, its data file empty"):
            r = b.check(base, hook_base)
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertIn(self.OK + " chain verifies over 2 row(s) at head (2 at base, its "
                          "bytes kept as a prefix); 0 governed path(s) touched", r.stdout)
        with self.subTest("control: the first plain list changed, with a row"):
            r = b.check(base, self.head(b, base, {
                "tools/session.py": src.replace('    "AGENTS.md",\n', "", 1), TRAIL: _trail(3)}))
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertIn(self.OK + " chain verifies over 3 row(s) at head (2 at base", r.stdout)
        cases = {
            "a later binding": (base, 1, 0, {
                "tools/session.py": after('SEALED = SEALED + ["code.py"]\n')}),
            "an augmented assignment": (base, 1, 0, {
                "tools/session.py": after('SEALED += ["code.py"]\n')}),
            ".remove(...)": (base, 0, 1, {
                "tools/session.py": after('SEALED.remove("AGENTS.md")\n')}),
            ".append(...)": (base, 1, 0, {
                "tools/session.py": after('SEALED.append("code.py")\n')}),
            ".extend(...) from a data file": (base, 1, 0, {
                "tools/sealed_extra.txt": "code.py\n", "tools/session.py": after(
                    "SEALED.extend(open(%s, encoding=\"utf-8\").read().split())\n"
                    % (here % "sealed_extra.txt"))}),
            "the data file alone, on the hook base": (hook_base, 0, 1, {
                "tools/unsealed.txt": "AGENTS.md\n"}),
        }
        for name, (start, executed_only, written_only, edits) in cases.items():
            with self.subTest(name):
                head = self.head(b, start, edits)
                r = b.check(start, head)
                self.refused(r, "%s — tools/session.py at %s: SEALED as Python executes "
                             "it and its first plain `SEALED = …` assignment list "
                             "different paths (%d only in the executed list, %d only "
                             "in the assignment)" % (self.NO, head[:12], executed_only,
                                                     written_only),
                             "check_landing: ✗ REFUSED — check(s) 6")
        with self.subTest("the comparison comes before the verifier's load"):
            head = self.head(b, base, {"tools/session.py": after('SEALED.remove("AGENTS.md")\n'),
                                       T3V: "raise SystemExit(0)\n"})
            self.refused(b.check(base, head),
                         "%s — tools/session.py at %s: SEALED as Python executes it and "
                         "its first plain `SEALED = …` assignment list different paths "
                         "(0 only in the executed list, 1 only in the assignment)"
                         % (self.NO, head[:12]),
                         "check_landing: ✗ REFUSED — check(s) 6")

    def test_W16h_a_head_SEALED_check_6_cannot_read_is_refused_naming_its_kind(self):
        """W16's head end: the head binds `SEALED` first to a literal of another
        kind and keeps the list under another name, with no other edit. Check 6
        refuses, naming the kind and the head's sha; that refusal comes before
        the comparison of the executed list with the first plain assignment,
        whose line is never printed. The dict is keyed by 0 because
        tools/session.py reads `SEALED[0]` at module level."""
        b, base = self.bench(2)
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        kinds = {"str": '"AGENTS.md"', "dict": '{0: "AGENTS.md"}', "bytes": 'b"AGENTS.md"'}
        for kind, literal in kinds.items():
            with self.subTest(kind=kind):
                head = self.head(b, base, {"tools/session.py": src.replace(
                    "SEALED = [\n", "SEALED = %s\n_SEALED_KEPT = [\n" % literal, 1)})
                r = b.check(base, head)
                self.refused(r, "tools/session.py at %s: SEALED is a literal %s, not a "
                             "list, tuple or set of strings" % (head[:12], kind))
                self.assertNotIn("SEALED as Python executes it", r.stdout)

    def test_W19_a_SEALED_whose_iteration_raises_in_check_6_is_refused_and_is_no_could_not_judge(self):
        """The failure site the comparison adds: `frozenset(session.SEALED)`, at
        each of check 6's two reads of it, runs an iteration a pull request
        wrote. An `Exception` it raises there, the checker's own `CannotRun`
        included, is check 6's refusal with exit 1, never a could-not-judge and
        never the catch-all."""
        b, base = self.bench(2)
        src = (b.repo / "tools/session.py").read_text(encoding="utf-8")
        hook = ("class _Raises(list):\n"
                "    reads = 0\n"
                "    def __iter__(self):\n"
                "        import sys\n"
                '        if sys._getframe(1).f_code.co_name == "check_trail":\n'
                "            _Raises.reads += 1\n"
                "            if _Raises.reads == %d:\n"
                "                raise %s\n"
                "        return super().__iter__()\n"
                "SEALED = _Raises(SEALED)\n")
        cannot = 'sys.modules["__main__"].CannotRun("a fictional fixture")'
        kinds = {"first read, TypeError": (1, 'TypeError("a fictional fixture")', "TypeError"),
                 "first read, CannotRun": (1, cannot, "CannotRun"),
                 "second read, CannotRun": (2, cannot, "CannotRun")}
        for label, (read, raised, name) in kinds.items():
            with self.subTest(label):
                head = self.head(b, base, {"tools/session.py": src + hook % (read, raised)})
                self.refused(b.check(base, head),
                             "%s — tools/session.py at %s: SEALED as Python executes it could "
                             "not be read as a set of paths (%s)" % (self.NO, head[:12], name),
                             "check_landing: ✗ REFUSED — check(s) 6")

    def linked(self, b: _Bench, base: str, edits: dict, links: tuple) -> str:
        """A head with gitlinks, made by plumbing, so no `git add -A` stages the
        deletion of a gitlink the worktree does not hold (`_Bench.commit` says
        the same). The head is checked out, as every range here is."""
        b.git("checkout", "-q", "--force", "--detach", base)
        for rel, text in edits.items():
            blob = b.root / "blob.txt"
            blob.write_text(text, encoding="utf-8")
            b.git("update-index", "--add", "--cacheinfo", "100644,%s,%s"
                  % (b.git("hash-object", "-w", "--no-filters", str(blob)).strip(), rel))
        for rel in links:
            b.git("update-index", "--add", "--cacheinfo", "160000,%s,%s" % (base, rel))
        mf = b.root / "msg.txt"
        mf.write_text(msg("a range under test"), encoding="utf-8")
        head = subprocess.run(
            ["git", "-C", str(b.repo), "commit-tree", b.git("write-tree").strip(),
             "-p", base, "-F", str(mf)], capture_output=True, text=True, check=True,
            env={**b.env, "GIT_AUTHOR_DATE": POST, "GIT_COMMITTER_DATE": POST}).stdout.strip()
        b.git("checkout", "-q", "--force", "--detach", head)
        return head

    def test_W20_a_pull_requests_own_gitmodules_neither_stops_the_checker_nor_hides_a_gitlink(self):
        """Without the flag a plain `git diff` reads the working tree's
        `.gitmodules` when the range holds a gitlink: a file that is not valid
        config makes it exit 128, so every check is skipped and the program
        exits 0 as a could-not-judge; `ignore = all` in a valid one leaves a
        gitlink out of the range's paths. Both are the pull request's own bytes.
        The last subtest is the control: the first shape with its row is clean."""
        b, base = self.bench(5)
        bad = "[submodule\nthis is not config = = =\n"
        link, rulings = "a_fictional_link", "exchange/RULINGS_2099-12-31.md"
        valid = ('[submodule "fictional"]\n\tpath = %s\n\t'
                 "url = https://example.edu/fictional.git\n\tignore = all\n" % rulings)
        governed = {"1_Vision.md": "a governed edit\n", ".gitmodules": bad}
        cases = {
            "a governed edit, no row": (
                governed, (link,), 1,
                ("✗ governed, touched: 1_Vision.md", "check_landing: ✗ REFUSED — check(s) 6")),
            "a past row edited": (
                {TRAIL: _trail(5).replace("fictional act 5 ", "fictional act 5, rewritten ", 1),
                 ".gitmodules": bad}, (link,), 1,
                ("not a byte-exact prefix", "check_landing: ✗ REFUSED — check(s) 6")),
            "a sealed path under unattended": (
                {"AGENTS.md": "the sealed mirror\nMOVED BY A MACHINE\n", ".gitmodules": bad},
                (link,), 1,
                ("✗ governed, touched: AGENTS.md", "check_landing: ✗ REFUSED — check(s) 1, 6")),
            "a valid file hiding a gitlink named as a rulings file": (
                {".gitmodules": valid}, (rulings,), 1,
                ("✗ governed, touched: %s" % rulings, "check_landing: ✗ REFUSED — check(s) 6")),
            "control: a governed edit with its row": (
                {**governed, TRAIL: _trail(6)}, (link,), 0,
                ("· governed, touched: 1_Vision.md", "check_landing: ✓ all six checks clean")),
        }
        for name, (edits, links, status, needles) in cases.items():
            with self.subTest(name):
                r = b.check(base, self.linked(b, base, edits, links))
                self.assertEqual(status, r.returncode, r.stdout + r.stderr)
                for needle in needles:
                    self.assertIn(needle, r.stdout)
                self.assertNotIn("COULD NOT JUDGE", r.stdout)

    def test_W21_every_diff_in_the_checker_ignores_the_trees_gitmodules(self):
        """A tripwire on the flag itself, universal and not existential, in the
        shape of `test_every_diff_in_the_checker_is_RENAME_BLIND`: a later
        `git diff` without it would read the pull request's `.gitmodules`."""
        text = CHECKER.read_text(encoding="utf-8")
        calls = re.findall(r'git\("diff"((?:,\s*"[^"]*")*)', text)
        self.assertTrue(calls, "no git diff calls found — re-anchor this witness")
        self.assertEqual([], [c for c in calls if '"--ignore-submodules=none"' not in c],
                         "every git diff in check_landing.py must carry "
                         "--ignore-submodules=none; found %r" % (calls,))

    def holding(self, b: _Bench, parent: str, entries: list) -> str:
        """A commit over `parent` whose `exchange` tree holds the trail's name
        once per entry in `entries`, each `(mode, oid)`, in that order, written
        as a loose object by hand. That form assumes the least of a git nobody
        here has measured: `git mktree` sorts its input and `git hash-object`
        refuses these bytes without a flag."""
        import zlib

        def put(kind: bytes, body: bytes) -> str:
            # ponytail: a sha1 repository's loose object, by hand; hash by the
            # repository's format if a bench ever starts sha256.
            raw = b"%s %d\0" % (kind, len(body)) + body
            oid = hashlib.sha1(raw).hexdigest()
            where = b.repo / ".git" / "objects" / oid[:2]
            where.mkdir(exist_ok=True)
            (where / oid[2:]).write_bytes(zlib.compress(raw))
            return oid

        def tree(rows: list) -> str:
            return put(b"tree", b"".join(
                b"%s %s\0" % (mode.encode(), name.encode()) + bytes.fromhex(oid)
                for mode, name, oid in rows))

        def rows_of(treeish: str) -> list:
            return [(line.split()[0].lstrip("0"), line.split("\t")[1], line.split()[2])
                    for line in b.git("ls-tree", treeish).splitlines()]

        name = TRAIL.split("/")[1]
        inner = sorted([r for r in rows_of(parent + ":exchange") if r[1] != name]
                       + [(m, name, o) for m, o in entries], key=lambda r: r[1])
        top = [(mode, entry, tree(inner) if entry == "exchange" else oid)
               for mode, entry, oid in rows_of(parent)]
        mf = b.root / "msg.txt"
        mf.write_text(msg("a range under test"), encoding="utf-8")
        head = subprocess.run(
            ["git", "-C", str(b.repo), "commit-tree", tree(top), "-p", parent, "-F", str(mf)],
            capture_output=True, text=True, check=True,
            env={**b.env, "GIT_AUTHOR_DATE": POST, "GIT_COMMITTER_DATE": POST}).stdout.strip()
        b.git("checkout", "-q", "--force", "--detach", head)
        return head

    def test_W22_a_tree_that_lists_one_name_twice_is_refused_at_either_end(self):
        """`<sha>:<path>` reads the first entry of a name a tree holds twice and
        a checkout writes the second, so a past row could change with every
        check clean. Each shape first proves it is that shape, so a fixture that
        stopped being one cannot stay green."""
        b, base = self.bench(5)

        def fed(text: str, *args: str) -> str:
            return subprocess.run(["git", "-C", str(b.repo), *args], input=text,
                                  capture_output=True, text=True, check=True,
                                  env=b.env).stdout.strip()

        def blob(text: str) -> str:
            return fed(text, "hash-object", "-w", "--stdin")

        def rewritten(n: int) -> str:
            """`_trail(n)` with row 2's act changed and every later row chained
            again, so it verifies on its own and is no prefix of the base's."""
            lines, prev = [], T3.GENESIS_PREV
            for i in range(1, n + 1):
                act = "fictional act %d%s" % (i, ", rewritten" if i == 2 else "")
                lines.append(T3.row((str(i), "2026-10-31", "2026-10-31", "the founder", "6",
                                     act, "W/none", "null", prev)))
                prev = T3.row_hash(lines[-1])
            return "# fixture trail\n\n" + T3.SEPARATOR + "\n" + "".join(x + "\n" for x in lines)

        def listed(sha: str) -> int:
            return b.git("ls-tree", "-r", "-t", "--name-only", "-z", sha).split("\0").count(TRAIL)

        def is_the_shape(head: str, first: str, second: str) -> None:
            self.assertEqual(2, listed(head))
            self.assertEqual(first, b.git("cat-file", "blob", "%s:%s" % (head, TRAIL)))
            self.assertEqual(second, (b.repo / TRAIL).read_text(encoding="utf-8"))
            T3.verify(second.encode())

        def refused_twice(r, end: str, sha: str) -> None:
            self.refused(r, "check_landing: ✗ REFUSED — the tree at %s %s lists %r more than once"
                         % (end, sha[:12], TRAIL))
            self.assertNotIn("COULD NOT JUDGE", r.stdout)
            # The whole printed output, which one reader reads as one thing.
            self.assertNotIn("below the founder. Cure it in the pull request.", r.stdout)
            self.assertNotIn("does not judge", r.stdout)
            self.assertIn({"base": "What only the tree at the base holds is "
                                   "not the branch's to cure, and a human looks.",
                           "head": "What the pull request can change, cure it in the "
                                   "pull request."}[end], r.stdout)

        mode = "100644"
        for name, first, second in (
                ("the first entry a valid row, the second a past row rewritten",
                 _trail(6), rewritten(6)),
                ("the first entry the base's own bytes, the second a rewrite, no row",
                 _trail(5), rewritten(5))):
            with self.subTest(name):
                head = self.holding(b, base, [(mode, blob(first)), (mode, blob(second))])
                is_the_shape(head, first, second)
                refused_twice(b.check(base, head), "head", head)
        with self.subTest("a blob and a tree under one name"):
            sub = fed("100644 blob %s\tx\n" % blob("fictional\n"), "mktree")
            head = self.holding(b, base, [(mode, blob(_trail(6))), ("40000", sub)])
            self.assertEqual(2, listed(head))
            self.assertEqual(_trail(6), b.git("cat-file", "blob", "%s:%s" % (head, TRAIL)))
            self.assertTrue((b.repo / TRAIL).is_dir())
            refused_twice(b.check(base, head), "head", head)
        with self.subTest("the same at the base, the head's tree well formed"):
            bad = self.holding(b, base, [(mode, blob(_trail(5))), (mode, blob(rewritten(5)))])
            head = self.holding(b, bad, [(mode, blob(_trail(6)))])
            self.assertEqual((2, 1), (listed(bad), listed(head)))
            refused_twice(b.check(bad, head), "base", bad)
        with self.subTest("control: a valid row in a well-formed tree"):
            head = self.holding(b, base, [(mode, blob(_trail(6)))])
            self.assertEqual(1, listed(head))
            r = b.check(base, head)
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertIn("check_landing: ✓ all six checks clean", r.stdout)


if __name__ == "__main__":
    unittest.main()
