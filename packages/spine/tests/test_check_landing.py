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

**THE ONE THAT THE DESIGN RESTS ON.** `Landing-Basis` is a GIT TRAILER, and a
trailer is a key in the commit message's LAST PARAGRAPH. Measured on the five
commits landed before this one, `git interpret-trailers --parse` returned
exactly ONE trailer on each — `Co-authored-by:` — because `Claude-Session:`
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
copies those three real files into a `tempfile.mkdtemp` tree, makes it a git
repo, and runs the real program as a subprocess. NOTHING IS STUBBED: a bench
that faked the sealed list or the person-data register would prove only that
this file agrees with itself, which is the mirror `evals/check_pins.py`
records five green runs of.

**NO CONTAINER, NO NETWORK, NO DATABASE.** Every repo here is a `mkdtemp`
seeded by hand and torn down by `addCleanup`, with a git that cannot see the
developer's config, identity or signing key.

**THIS FILE CARRIES NO LITERAL PERSON-DATA**, because the repo-wide register
guard scans it. The real-looking fixtures are ASSEMBLED at run time from
fragments, the convention `packages/spine/tests/test_pii.py` sets: the runtime
VALUE matches the register's patterns, the SOURCE text does not.

**AND IT CARRIES ITS OWN CAN-IT-FAIL PROOFS**, because this campaign has been
burned by witnesses that could not reach their condition:
`test_the_SAME_REMOVAL_UNDECLARED_is_not_checked` proves the append-only
refusal came from the declaration and not from something incidental, and
`test_the_same_SEALED_path_under_HIS_DATED_WORD_is_CLEAN` proves the sealed
refusal came from the basis and not from the path being sealed at all.
"""
from __future__ import annotations

import hashlib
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

#: On or after `BASIS_EPOCH` in the checker; before it. A date is the whole
#: difference between "this commit must declare" and "this commit could not".
POST = "2026-09-13T10:00:00+05:30"
PRE = "2026-09-12T10:00:00+05:30"

SESSION_URL = "https://claude.ai/code/session_01Rzv4LGBUig43iXTmdZzssa"


def _asm(*parts: str) -> str:
    """Join fragments so this source file carries no literal person-data (it
    is scanned by the repo-wide register guard). The value is real-looking at
    run time; the source is clean. The convention is `test_pii.py`'s."""
    return "".join(parts)


#: THE ATTRIBUTION TRAILER, ASSEMBLED — and the reason is a finding, not
#: tidiness. `packages/spine/pii.py` classes the address in this trailer as
#: `email` outside the fictional register, and `test_fictional_register.py`
#: named THIS FILE when the address was a literal here. So the trailer every
#: landing ends with may not appear as a literal in a TRACKED file, and a
#: landing whose diff ADDS such a line is refused by the checker's own fifth
#: check. Commit messages are not diffed, so the trailer itself is unaffected.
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
        **os.environ,
        "HOME": home,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_SYSTEM": os.devnull,
        "GIT_AUTHOR_NAME": "witness", "GIT_AUTHOR_EMAIL": "hand@example.edu",
        "GIT_COMMITTER_NAME": "witness",
        "GIT_COMMITTER_EMAIL": "hand@example.edu",
    }


def msg(subject: str, basis: str | None = "unattended · ruling 19 of 2026-09-13",
        session: bool = True, attrib: bool = True, append_only: str | None = None,
        blank_before_session: bool = False) -> str:
    """A commit message whose LAST PARAGRAPH is the trailer block.

    `blank_before_session` reproduces the shape every commit landed before this
    checker had: a blank line that pushes the session key out of the block git
    parses, leaving `Co-authored-by:` alone inside it.
    """
    head = "%s\n\nA body paragraph, so the trailer block is its own.\n\n" % subject
    block = []
    if basis is not None:
        block.append("Landing-Basis: %s" % basis)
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
    """One throwaway repo carrying the real checker and its two definitions.

    Not a TestCase and not nested in one: a helper class earns none of the risk
    that a `test_*` def the loader can never reach carries. Built by a function
    each test calls, torn down by cleanup.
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

    def commit(self, message: str, date: str = POST) -> str:
        mf = self.root / "msg.txt"
        mf.write_text(message, encoding="utf-8")
        env = dict(self.env)
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
        subprocess.run(["git", "-C", str(self.repo), "add", "-A"],
                       check=True, env=env, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-q", "-F", str(mf)],
                       check=True, env=env, capture_output=True)
        return self.git("rev-parse", "HEAD").strip()

    def check(self, base: str = "HEAD~1", head: str = "HEAD") -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.repo / "evals" / "check_landing.py"),
             "--base", base, "--head", head],
            capture_output=True, text=True, cwd=str(self.repo), env=self.env)


def _bench(case: unittest.TestCase, carry: tuple = CARRIED) -> _Bench:
    """A committed baseline: the checker, its two definitions, the two standing
    append-only files, a sealed file, and an ordinary code file."""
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


class TheCheckerIsReachable(unittest.TestCase):
    """Before anything else: the thing under test exists and is runnable."""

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
        self.assertIn("all five checks clean", r.stdout)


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

    def test_a_SEALED_path_BEFORE_the_epoch_is_NOT_CHECKABLE_and_LANDS(self):
        """The whole reason the epoch exists: `6bcfb75` moved the sealed
        AGENTS.md under his ruling 2 of 2026-09-12, before any commit could
        carry a declaration. A checker that refused it would contradict him."""
        b = _bench(self)
        b.write("AGENTS.md", "the sealed mirror, edited\n")
        b.commit(msg("the historical shape", basis=None, blank_before_session=True),
                 date=PRE)
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("NOT CHECKABLE (no declaration existed to read)", r.stdout)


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
        """THE MEASUREMENT THIS LANDING RESTS ON. Every commit landed before
        this checker carried `Claude-Session:` above a blank line, so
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

    def test_a_pre_epoch_commit_needs_NO_declaration(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("history", basis=None, blank_before_session=True), date=PRE)
        r = b.check()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("before the 2026-09-13 epoch — exempt", r.stdout)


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
        repository. Named, not failed — the one deliberate exception to fail
        closed, and the reason it is safe is that it cannot hide a MISMATCH,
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
        # THE PATH AND THE KIND TOGETHER. A refusal that named the kind but not
        # the file left a hand grepping a whole landing for a value the report
        # deliberately does not print.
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
        """This report is posted publicly on the pull request. The register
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
                         "the checker printed the address it found; the report "
                         "is posted publicly and must carry the KIND only")
        self.assertNotIn(_REAL_PHONE, whole,
                         "the checker printed the number it found")


class FailClosed(unittest.TestCase):
    """The disposition that decides whether a checker is worth having: what it
    does when it cannot read its subject. Exit 2, never exit 0."""

    def test_a_NONEXISTENT_base_sha_is_EXIT_2_and_says_COULD_NOT_RUN(self):
        b = _bench(self)
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check(base="0" * 40)
        self.assertEqual(2, r.returncode, r.stdout + r.stderr)
        self.assertIn("COULD NOT RUN", r.stderr)
        self.assertIn("this is NOT a clean bill", r.stderr)

    def test_a_tree_MISSING_the_person_data_guard_is_EXIT_2(self):
        """A checker that shrugged and passed when its register was gone would
        be worse than no checker: it would print a clean bill over unscanned
        lines."""
        b = _bench(self, carry=("evals/check_landing.py", "tools/session.py"))
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check()
        self.assertEqual(2, r.returncode, r.stdout + r.stderr)
        self.assertIn("packages/spine/pii.py is missing", r.stderr)

    def test_a_tree_MISSING_the_sealed_list_is_EXIT_2(self):
        b = _bench(self, carry=("evals/check_landing.py", "packages/spine/pii.py"))
        b.write("code.py", "x = 2\n")
        b.commit(msg("fine"))
        r = b.check()
        self.assertEqual(2, r.returncode, r.stdout + r.stderr)
        self.assertIn("tools/session.py is missing", r.stderr)


#: The register guard, whose `_COMMIT_TRAILER` row the checker reads.
WITH_REGISTER = CARRIED + ("packages/spine/tests/test_fictional_register.py",)


class TheRegistersOwnExemption(unittest.TestCase):
    """AN EXEMPTION NOBODY DRIVES IS NOT A CHECK — the register guard's own
    phrase about this same row, and the reason both directions are here.

    Without this row the fifth check refuses every lawful evidence landing: a
    records door's report quotes the commit it judged, trailer and all, and
    ruling 18 of 2026-09-12 keeps landing exactly those reports. With any wider
    row it stops seeing a real address. The repository already settled where
    that line sits — `{("evidence/", b"noreply@…")}`, that local part, that one
    prefix — so the checker reads the row rather than deciding again.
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

    def test_an_UNREADABLE_register_scans_with_NO_exemptions_and_SAYS_SO(self):
        """Fail closed means STRICTER, never looser. With the register absent
        the checker refuses the evidence report it would otherwise pass, and
        names the reason in its own output rather than going quiet."""
        b = _bench(self, carry=CARRIED)          # the register is NOT carried
        b.write("evidence/doors/door-report.md",
                "the commit it judged ended:\n\n    %s\n" % ATTRIB)
        b.commit(msg("the same report, with no register to read"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ evidence/doors/door-report.md: email", r.stdout)

    def test_a_FORGED_DIFF_HEADER_cannot_move_a_line_under_the_exemption(self):
        """THE CODE DOOR'S E13, WHICH DEFEATED AN EARLIER VERSION.

        An added line whose own CONTENT begins `++ b/<path>` renders in a
        unified diff as `+++ b/<path>` once the diff's own `+` is prefixed.
        The parser that read each file's name out of the diff text consumed it
        as a header and re-attributed every following added line to the
        attacker's chosen path — `evidence/…`, the one prefix the exemption is
        scoped to. The forged commit passed; the same value without the forged
        line refused.

        The path now comes from git, one `git diff -- <path>` at a time, so no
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
        """The narrower half of the same attack: the forged path is what made
        `text.replace(value, "")` strip the exempted address. Outside
        `evidence/` it is not stripped, whatever the content claims."""
        b = _bench(self, carry=WITH_REGISTER)
        b.write("exchange/NOTES.md",
                "a line\n++ b/evidence/fake.md\n    %s\n" % ATTRIB)
        b.commit(msg("a forged header over the exempt value"))
        r = b.check()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn("✗ exchange/NOTES.md: email", r.stdout)

    def test_MOVING_a_sealed_file_is_REFUSED_not_cleared(self):
        """RENAME DETECTION IS ON BY DEFAULT, and it reported a moved file under
        its NEW name only — so `git mv AGENTS.md …` exited 0 printing
        `✓ none of the 12 sealed paths touched`, an AFFIRMATIVE CLEARANCE for
        the exact act this check exists to refuse. A pure `git rm` was always
        caught, so deletion was refused and moving was not. `--no-renames` makes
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
        """A tripwire on the flag itself. If any `git diff` here loses
        `--no-renames`, a moved sealed file is cleared again and a renamed
        file's content stops being scanned at all."""
        text = CHECKER.read_text(encoding="utf-8")
        calls = re.findall(r'git\("diff"(?:, "(--[a-z-]+)")?', text)
        self.assertTrue(calls, "no git diff calls found — re-anchor this witness")
        self.assertEqual([], [c for c in calls if c != "--no-renames"],
                         "every git diff in check_landing.py must carry "
                         "--no-renames; found %r" % (calls,))

    def test_a_NON_ASCII_FILENAME_is_scanned_and_REFUSED(self):
        """THE CODE DOOR'S SECOND ROUTE IN. `git diff --name-only` C-quotes any
        path carrying a non-ASCII byte, a quote, a backslash, a newline or a
        tab — `exchange/naïve.md` arrives as `"exchange/na\\303\\257ve.md"` — and
        the quoted string matches NOTHING when fed back as a pathspec, so the
        file's added lines were never scanned and four probes exited 0 printing
        `0 added line(s) in 0 file(s)`. `-z` never quotes."""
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

    def test_the_path_derivations_BOTH_carry_minus_z(self):
        """The separator is the whole cure, so it gets a tripwire. If either
        derivation loses `-z`, git quotes again and the scan goes silent."""
        # UNIVERSAL, NOT EXISTENTIAL. A code door mutation-tested the first
        # draft: dropping `-z` went red, but ADDING A SECOND `--name-only` call
        # without `-z` stayed green, because two `assertRegex` calls only ask
        # whether a matching call exists somewhere. This asks it of EVERY
        # `--name-only` in the file, which is the same shape as its sibling
        # `test_every_diff_in_the_checker_is_RENAME_BLIND`.
        flat = " ".join(CHECKER.read_text(encoding="utf-8").split())
        after = re.findall(r'"--name-only"(?:, "([^"]*)")?', flat)
        self.assertTrue(after, "no --name-only call found — re-anchor this witness")
        self.assertEqual([], [a for a in after if a != "-z"],
                         "every --name-only in check_landing.py must be followed "
                         "by -z, or git C-quotes the path; found %r" % (after,))

    def test_a_QUOTED_path_reaching_the_lane_wall_FAILS_CLOSED(self):
        """Defence in depth on the §2.2 wall. `run()` cannot produce a quoted
        path any more, but a quoted name begins `"`, which sits exactly where
        `/sheets/` needs its leading slash — so the lane test would PASS a path
        into the founder's own lanes. It refuses instead."""
        import importlib.util
        # Same rule as the checker's own: load without leaving a .pyc in the tree.
        self.addCleanup(setattr, sys, "dont_write_bytecode", sys.dont_write_bytecode)
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("_chk", str(CHECKER))
        chk = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(chk)
        session = chk.load("tools/session.py", "_sess_for_lane_test")
        for p in ('"sheets/na\\303\\257ve.md"',
                  '"exchange/founder-lane/na\\303\\257ve.md"'):
            ok, lines = chk.check_sealed([p], session, [], False)
            self.assertFalse(ok, "a quoted path passed the §2.2 lane wall: %r" % p)
            self.assertIn("C-QUOTED", "\n".join(lines))

    def test_the_checker_does_not_read_paths_out_of_the_diffs_text(self):
        text = CHECKER.read_text(encoding="utf-8")
        self.assertNotIn('startswith("+++ b/")', text,
                         "reading a file's name out of the diff text is the "
                         "defect the code door drove; the path comes from git")

    def test_the_exemption_is_READ_from_the_register_never_retyped(self):
        text = CHECKER.read_text(encoding="utf-8")
        self.assertIn("packages/spine/tests/test_fictional_register.py", text,
                      "the checker must READ the exemption table from the file "
                      "that owns it; a retyped row is a second answer that "
                      "drifts the moment the register narrows")
        self.assertNotIn(_asm("noreply", "@", "anthropic", ".com"), text,
                         "the checker must not carry the exempt VALUE as a "
                         "literal — it reads it, and evals/ is not evidence/")


if __name__ == "__main__":
    unittest.main()
