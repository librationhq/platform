"""test_door_verdict.py — the door on `tools/door.py`'s own decisions.

`tools/door.py` makes THREE decisions of its own, counted by a code door after an
earlier version of this docstring said two: reading the model's last line
(`parse_verdict`), mapping what it read to an exit code (`exit_code`), and — the
one that was unwitnessed — what `main()` does when the reading is `None`. A
mutant that returned 0 on that branch approved on nothing and this suite stayed
green. Everything else is the model's judgement or the spine's transport. So each
of the three gets a witness that FAILS without the strictness, the exit map is
IMPORTED from `door.py` rather than retyped, and the real reply path is driven
end to end through a FAKE SEAM installed in `sys.modules` — no network, no key,
no database, no container, no `SPINE_TEST_WORKER`.

The failure paths that funnel through `could_not_judge` are ten sites in
`door.py`: `git()` on a non-zero exit, an absent base or head commit, the rubric
file unreadable, the rubric heading not found, the diff over the cap, no API
key, the seam failing to import, the call raising, a reply with no verdict, and
`main`'s catch-all for anything unforeseen. This file drives eight of them
(git, absent commit, rubric not found, cap, no key, the call raising, no
verdict, and the catch-all via a missing `--pr-body-file`); the unreadable
rubric file and the import failure are not driven here, and that is said rather
than claimed. A code door counted nine in an earlier version of this paragraph
and found the tenth.

The range handed to `git log` has its own witness: `A...B` is the symmetric
difference for `log` and the merge-base diff for `diff`, so a three-commit
repository where the base branch moved after the branch point tells the two
spellings apart — a mutant that hands `log` the diff's range lists a foreign
landing in the brief and fails here.
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
DOOR = os.path.join(ROOT, "tools", "door.py")


def _load():
    spec = importlib.util.spec_from_file_location("door", DOOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True,
                          text=True, check=True).stdout.strip()


def _throwaway_repo(tmp, extra_bytes=0):
    """A two-commit repository with a real §4.7 stand-in the door can find."""
    repo = os.path.join(tmp, "r")
    os.makedirs(os.path.join(repo, "exchange"))
    _git(tmp, "init", "-q", repo)
    _git(repo, "config", "user.email", "door@example.edu")
    _git(repo, "config", "user.name", "door")
    with open(os.path.join(repo, "exchange", "THE_HANDOFF.md"), "w") as fh:
        fh.write("### 4.7 What a records door checks\n\n"
                 "1. **Shape** — stand-in.\n2. **The doored files** — stand-in.\n\n"
                 "### 4.8 The banner door\n\ntext\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD")
    with open(os.path.join(repo, "a.md"), "w") as fh:
        fh.write("changed\n" + ("x" * 79 + "\n") * (extra_bytes // 80))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "head: one file")
    head = _git(repo, "rev-parse", "HEAD")
    return repo, base, head


def _clean_env():
    return {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "DOOR_MODEL")}


def _run(repo, base, head, out, *extra):
    return subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
                           "--out", out, "--repo", repo, *extra],
                          capture_output=True, text=True, env=_clean_env())


# THE FAKE SEAM. `call_model` imports `packages.spine.understand.provider` and
# `.runs` AFTER inserting the repo root on sys.path; a module already present in
# sys.modules wins over the filesystem, so this child pre-installs both with a
# `make_anthropic_call` that returns whatever reply the test names, or raises.
# The real provider is never imported and nothing reaches a socket.
_HARNESS = textwrap.dedent('''
    import collections, importlib.util, os, sys, types
    reply = os.environ["DOOR_FAKE_REPLY"]
    raises = os.environ.get("DOOR_FAKE_RAISES") == "1"
    CallResult = collections.namedtuple("CallResult", "output tokens_in tokens_out model_served")
    Prompt = collections.namedtuple("Prompt", "system user")
    def make_anthropic_call(**kw):
        def call(step, prompt, on_progress):
            assert isinstance(prompt, Prompt) and prompt.system and prompt.user
            if raises:
                raise RuntimeError("Aborted: first_progress budget")
            out = {"verdict": "RECORDS SAFE"} if reply == "__JSON__" else reply
            return CallResult(out, 10, 20, kw.get("model"))
        return call
    for name in ("packages", "packages.spine", "packages.spine.understand"):
        sys.modules.setdefault(name, types.ModuleType(name))
    prov = types.ModuleType("packages.spine.understand.provider"); prov.make_anthropic_call = make_anthropic_call
    runs = types.ModuleType("packages.spine.understand.runs"); runs.Prompt = Prompt
    sys.modules["packages.spine.understand.provider"] = prov
    sys.modules["packages.spine.understand.runs"] = runs
    spec = importlib.util.spec_from_file_location("door", sys.argv[1])
    door = importlib.util.module_from_spec(spec); spec.loader.exec_module(door)
    sys.exit(door.main(sys.argv[2:]))
''')


def _run_with_fake_seam(tmp, reply, raises=False):
    repo, base, head = _throwaway_repo(tmp)
    harness = os.path.join(tmp, "harness.py")
    with open(harness, "w", encoding="utf-8") as fh:
        fh.write(_HARNESS)
    out, rep = os.path.join(tmp, "t.md"), os.path.join(tmp, "t.report.md")
    env = _clean_env()
    env.update(ANTHROPIC_API_KEY="not-a-real-key-and-never-sent",
               DOOR_FAKE_REPLY=reply, DOOR_FAKE_RAISES="1" if raises else "0")
    r = subprocess.run([sys.executable, harness, DOOR, "--base", base, "--head", head,
                        "--out", out, "--report", rep, "--repo", repo],
                       capture_output=True, text=True, env=env)
    report = open(rep, encoding="utf-8").read() if os.path.exists(rep) else ""
    return r, report


class VerdictIsTheLastLineExactly(unittest.TestCase):
    """§4.6: 'SAFE with a defect' is not a landing. The parser must agree."""

    def setUp(self):
        self.door = _load()

    def test_safe_and_refused_are_read(self):
        self.assertEqual(self.door.parse_verdict("…\n\nRECORDS SAFE\n"), "SAFE")
        self.assertEqual(self.door.parse_verdict("…\nRECORDS REFUSED"), "REFUSED")

    def test_markdown_emphasis_around_the_verdict_is_tolerated(self):
        self.assertEqual(self.door.parse_verdict("body\n**RECORDS SAFE**"), "SAFE")
        self.assertEqual(self.door.parse_verdict("body\n`RECORDS REFUSED`"), "REFUSED")

    def test_safe_with_a_defect_never_approves(self):
        for tail in ("RECORDS SAFE with one advisory",
                     "RECORDS SAFE.",
                     "RECORDS SAFE — see ground 3",
                     "Verdict: RECORDS SAFE"):
            with self.subTest(tail=tail):
                self.assertIsNone(self.door.parse_verdict("body\n" + tail))

    def test_a_verdict_not_on_the_last_line_is_no_verdict(self):
        self.assertIsNone(self.door.parse_verdict("RECORDS SAFE\n\nbut also note that…"))

    def test_empty_and_json_are_no_verdict(self):
        self.assertIsNone(self.door.parse_verdict(""))
        self.assertIsNone(self.door.parse_verdict("   \n\n"))
        self.assertIsNone(self.door.parse_verdict('{"verdict": "RECORDS SAFE"}'))


class TheExitMapIsTheProgramsOwn(unittest.TestCase):
    """Imported, not retyped. Change `door.EXIT` or `exit_code` and this fails."""

    def setUp(self):
        self.door = _load()

    def test_only_safe_is_zero(self):
        self.assertEqual(self.door.exit_code("SAFE"), 0)
        self.assertEqual(self.door.exit_code("REFUSED"), 1)
        self.assertEqual(self.door.exit_code(None), 2)
        self.assertEqual(self.door.EXIT, {"SAFE": 0, "REFUSED": 1})
        self.assertEqual(self.door.COULD_NOT_JUDGE, 2)

    def test_nothing_but_the_verdict_maps_to_zero(self):
        for v in (None, "", "SAFE ", "safe", "RECORDS SAFE", "REFUSED", 0, False, "anything"):
            with self.subTest(v=v):
                self.assertEqual(self.door.exit_code(v), 0 if v == "SAFE" else
                                 (1 if v == "REFUSED" else 2))


class TheRealReplyPathThroughAFakeSeam(unittest.TestCase):
    """The third decision — what main() does with the reading — driven end to end.
    A code door found a one-token mutant here (`return 0` on a None verdict) that
    approved on nothing while the previous suite stayed green."""

    def test_safe_last_line_exits_zero_and_posts_the_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report = _run_with_fake_seam(tmp, "# Report\n\nGROUND 1: fine\n\nRECORDS SAFE")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("GROUND 1: fine", report)
            self.assertNotIn("+changed", report, "the report is what gets posted; never the diff")

    def test_refused_last_line_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report = _run_with_fake_seam(tmp, "GROUND 1: bad\n\nRECORDS REFUSED")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("GROUND 1: bad", report)

    def test_a_malformed_verdict_exits_two_and_keeps_the_findings(self):
        # The model wrote findings and fumbled the last line: exit 2, and the
        # report the workflow posts must still carry what the door said.
        with tempfile.TemporaryDirectory() as tmp:
            r, report = _run_with_fake_seam(tmp, "GROUND 1: real\n\nRECORDS SAFE\n\nps: one advisory")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("COULD NOT JUDGE", report)
            self.assertIn("GROUND 1: real", report, "a malformed verdict must not erase the findings")

    def test_empty_and_json_replies_exit_two(self):
        for reply in ("", "   \n", "__JSON__"):
            with self.subTest(reply=reply), tempfile.TemporaryDirectory() as tmp:
                r, report = _run_with_fake_seam(tmp, reply)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("COULD NOT JUDGE", report)

    def test_a_call_that_raises_exits_two_with_the_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report = _run_with_fake_seam(tmp, "unused", raises=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("did not complete", report)
            self.assertIn("first_progress", report)


class EveryDrivenFailurePathExitsTwoWithAReport(unittest.TestCase):
    """A failure is 'could not judge': exit 2, the reason in the report, never 1,
    because exit 1 is posted as REQUEST_CHANGES in the founder's name."""

    def test_dry_run_writes_the_brief_with_the_rubric_from_the_canon(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, head, out, "--dry-run")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(out, encoding="utf-8") as fh:
                brief = fh.read()
            self.assertIn("1. **Shape** — stand-in.", brief,
                          "the rubric must be read from THE_HANDOFF.md, not retyped")
            self.assertIn("+changed", brief, "the diff must be in the brief")
            self.assertIn(f"base {base}, head {head}", brief, "the tip must be stated")
            self.assertNotIn("THE DOOR'S REPORT", brief, "a dry run makes no call")

    def test_a_diff_over_the_cap_is_exit_two_with_the_reason(self):
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp, extra_bytes=door.MAX_DIFF_BYTES + 4096)
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, head, out, "--dry-run")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            with open(os.path.join(tmp, "t.report.md"), encoding="utf-8") as fh:
                report = fh.read()
            self.assertIn("COULD NOT JUDGE", report)
            self.assertIn("over the", report)
            self.assertNotIn("+changed", report, "a cap hit must not smuggle a truncated diff")

    def test_no_key_is_exit_two_not_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, head, out)            # no --dry-run, no key
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            with open(os.path.join(tmp, "t.report.md"), encoding="utf-8") as fh:
                self.assertIn("ANTHROPIC_API_KEY", fh.read())

    def test_an_absent_commit_is_exit_two_not_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, "deadbeef" * 5, out, "--dry-run")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            with open(os.path.join(tmp, "t.report.md"), encoding="utf-8") as fh:
                self.assertIn("not a commit", fh.read())

    def test_a_missing_rubric_is_exit_two_not_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            with open(os.path.join(repo, "exchange", "THE_HANDOFF.md"), "w") as fh:
                fh.write("### 4.6 something else\n\ntext\n### 4.8 next\n")
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, head, out, "--dry-run")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_git_on_a_failing_command_raises_rather_than_returning_empty(self):
        # A `git()` that swallowed its return code would brief the model with an
        # empty diff. It must raise instead.
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            repo, _base, _head = _throwaway_repo(tmp)
            with self.assertRaises(door.CouldNotJudge):
                door.git(repo, "diff", "no-such-ref-xyz..no-such-ref-abc")

    def test_the_catch_all_is_exit_two_with_the_exception_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, head, out, "--dry-run",
                     "--pr-body-file", os.path.join(tmp, "no-such-body.txt"))
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            with open(os.path.join(tmp, "t.report.md"), encoding="utf-8") as fh:
                self.assertIn("unexpected FileNotFoundError", fh.read())

    def test_the_brief_lists_only_the_pull_requests_own_commits(self):
        # C0 on main; C1 on the branch; then C2 lands on main. base = C2, head = C1.
        # The diff must be C1's file alone (merge-base, not a reversal of C2), and
        # the commit list must be C1 alone — not C2, which `log A...B` would add.
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "r")
            os.makedirs(os.path.join(repo, "exchange"))
            _git(tmp, "init", "-q", "-b", "main", repo)
            _git(repo, "config", "user.email", "door@example.edu")
            _git(repo, "config", "user.name", "door")
            with open(os.path.join(repo, "exchange", "THE_HANDOFF.md"), "w") as fh:
                fh.write("### 4.7 What a records door checks\n\n1. **Shape** — stand-in.\n\n### 4.8 next\n")
            _git(repo, "add", "-A"); _git(repo, "commit", "-q", "-m", "C0 base")
            _git(repo, "checkout", "-q", "-b", "pr")
            with open(os.path.join(repo, "pr.txt"), "w") as fh:
                fh.write("THE PULL REQUEST'S OWN FILE\n")
            _git(repo, "add", "-A"); _git(repo, "commit", "-q", "-m", "C1 THE PULL REQUEST'S OWN COMMIT")
            head = _git(repo, "rev-parse", "HEAD")
            _git(repo, "checkout", "-q", "main")
            with open(os.path.join(repo, "other.txt"), "w") as fh:
                fh.write("landed on main after the branch point\n")
            _git(repo, "add", "-A"); _git(repo, "commit", "-q", "-m", "C2 SOMEBODY ELSE LANDED THIS ON MAIN")
            base = _git(repo, "rev-parse", "HEAD")
            out = os.path.join(tmp, "t.md")
            r = _run(repo, base, head, out, "--dry-run")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(out, encoding="utf-8") as fh:
                brief = fh.read()
            self.assertIn("C1 THE PULL REQUEST'S OWN COMMIT", brief)
            self.assertNotIn("SOMEBODY ELSE LANDED THIS ON MAIN", brief,
                             "git log must take A..B, not A...B — the symmetric difference")
            self.assertIn("A\tpr.txt", brief)
            self.assertNotIn("D\tother.txt", brief,
                             "git diff must take A...B — two-dot shows C2 as a deletion")

    def test_an_unwritable_output_exits_two_not_one(self):
        # The one failure that cannot write its own explanation must still not
        # exit 1, because 1 is REQUEST_CHANGES.
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "no", "such", "dir", "t.md")
            r = _run(repo, base, head, out, "--dry-run")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_an_empty_DOOR_MODEL_falls_back_to_the_default(self):
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "t.md")
            env = dict(os.environ, DOOR_MODEL="")
            env.pop("ANTHROPIC_API_KEY", None)
            r = subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
                                "--out", out, "--repo", repo, "--dry-run"],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(out, encoding="utf-8") as fh:
                self.assertIn(f"_model: {door.MODEL_DEFAULT};", fh.read(),
                              "Actions exports an unset variable as '', which must read as unset")


if __name__ == "__main__":
    unittest.main()
