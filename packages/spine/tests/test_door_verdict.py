"""test_door_verdict.py — the door on `tools/door.py`'s own decisions.

`tools/door.py` makes THREE decisions of its own, counted by a code door after an
earlier version of this docstring said two: reading the model's last line
(`parse_verdict`), mapping what it read to an exit code (`exit_code`), and — the
one that was unwitnessed — what `main()` does when the reading is `None`. A
mutant that returned 0 on that branch approved on nothing and this suite stayed
green. Everything else is the model's judgement or the harness's transport. So
each of the three gets a witness that FAILS without the strictness, and the exit
map is IMPORTED from `door.py` rather than retyped.

THE FOURTH THING IT DECIDES IS HOW IT CALLS THE HARNESS, and that is now most of
this file. Since the founder's ruling of 2026-09-10 the door does not make an API
call: it runs `claude -p` as a subprocess on his subscription token. Every flag
in that argument list closes a documented trap — `--bare` would drop the token,
an `ANTHROPIC_API_KEY` in the environment would outrank it, and a non-bare
session runs the hooks and MCP servers of the directory it starts in, which on a
`pull_request` event would be the judged branch's own checkout. None of that is
visible in a verdict, so it is witnessed directly: a FAKE `claude` is written to
a temporary directory, prepended to `PATH`, and records the argument list, its
working directory, WHICH of three environment variables were present (never a
value) and its standard input to a JSON file. The tests read that record.

The failure paths that funnel through `could_not_judge` are fifteen sites in
`door.py`: `git()` on a non-zero exit, an absent base or head commit, the rubric
file unreadable, the rubric heading not found, the diff over the cap, a missing
or blank token, the harness timing out, the harness's usage-cap exit 4, any
other non-zero exit from the harness, its JSON failing to parse, its JSON not
being an object, an `is_error` result, a `result` that is not a string, a reply
with no verdict, and `main`'s catch-all for anything unforeseen. This file drives
NINE of them (git, absent commit, rubric heading, cap, blank token, exit 4,
`is_error`, no verdict, and the catch-all via a missing `--pr-body-file`); the
unreadable rubric file, the timeout, a non-4 non-zero exit, unparseable JSON, a
non-object JSON and a non-string `result` are not driven here, and that is said
rather than claimed.

The range handed to `git log` has its own witness: `A...B` is the symmetric
difference for `log` and the merge-base diff for `diff`, so a three-commit
repository where the base branch moved after the branch point tells the two
spellings apart — a mutant that hands `log` the diff's range lists a foreign
landing in the brief and fails here.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
DOOR = os.path.join(ROOT, "tools", "door.py")

# The three names the door manipulates in the child's environment. The fake
# records only whether each was PRESENT — never a value, because one of them is
# a live credential wherever this suite runs on a real machine.
WATCHED = ("ANTHROPIC_API_KEY", "CLAUDECODE", "CLAUDE_CODE_OAUTH_TOKEN")
TOKEN_STANDIN = "not-a-real-token-and-never-printed"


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
    """The parent's environment with every `DOOR_*` variable and all three
    watched names removed. This suite runs inside a real Claude Code checkout on
    a real machine, where `CLAUDECODE` is set and `CLAUDE_CODE_OAUTH_TOKEN` may
    be: a test that did not strip them would pass on the founder's machine for
    the wrong reason and could put a live credential on a child's environment."""
    return {k: v for k, v in os.environ.items()
            if not k.startswith("DOOR_") and k not in WATCHED}


def _run(repo, base, head, out, *extra):
    return subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
                           "--out", out, "--repo", repo, *extra],
                          capture_output=True, text=True, env=_clean_env())


# THE FAKE HARNESS. `call_harness` runs the executable named `claude` found on
# the child's `PATH`; this is that executable. It writes what it was given to
# `DOOR_FAKE_OUT`, prints `DOOR_FAKE_STDOUT` (a success result by default) and
# exits `DOOR_FAKE_EXIT` (0 by default). Nothing reaches a socket and no real
# harness is ever started.
_FAKE_CLAUDE = textwrap.dedent('''
    import json, os, sys
    DEFAULT = json.dumps({
        "type": "result", "subtype": "success", "is_error": False,
        "result": "# Report\\n\\nGROUND 1: fine\\n\\nRECORDS SAFE",
        "usage": {"input_tokens": 111, "output_tokens": 222},
        "modelUsage": {"claude-fable-5-1": {"inputTokens": 111, "outputTokens": 222,
                                            "costUSD": 0.19}},
        "total_cost_usd": 0.19,
    })
    record = {
        "argv": sys.argv[1:],
        "cwd": os.getcwd(),
        # PRESENT OR ABSENT, NEVER THE VALUE.
        "env_present": {k: (k in os.environ) for k in %(watched)r},
        "stdin": sys.stdin.read(),
    }
    out = os.environ.get("DOOR_FAKE_OUT")
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(record, fh)
    sys.stdout.write(os.environ.get("DOOR_FAKE_STDOUT") or DEFAULT)
    sys.exit(int(os.environ.get("DOOR_FAKE_EXIT") or "0"))
''') % {"watched": WATCHED}


def _fake_claude_dir(tmp):
    """Write the fake `claude` into `<tmp>/bin` and return that directory."""
    bindir = os.path.join(tmp, "bin")
    os.makedirs(bindir, exist_ok=True)
    path = os.path.join(bindir, "claude")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("#!" + sys.executable + "\n" + _FAKE_CLAUDE)
    os.chmod(path, 0o755)
    return bindir


def _judge(tmp, env=None, extra=()):
    """Run the door end to end against the fake harness.

    Returns `(process, report, what the fake recorded, repo, base, head)`. A
    value of `None` in `env` REMOVES that variable from the child, which is how
    the absent-token case is driven apart from the blank-token one.
    """
    repo, base, head = _throwaway_repo(tmp)
    out, rep = os.path.join(tmp, "t.md"), os.path.join(tmp, "t.report.md")
    record = os.path.join(tmp, "record.json")
    e = _clean_env()
    e["PATH"] = _fake_claude_dir(tmp) + os.pathsep + e.get("PATH", "")
    e["CLAUDE_CODE_OAUTH_TOKEN"] = TOKEN_STANDIN
    # Both of these must be GONE from the harness's own environment; the door
    # removes them, and the fake reports whether it did.
    e["ANTHROPIC_API_KEY"] = "not-a-real-key-and-must-never-outrank-the-token"
    e["CLAUDECODE"] = "1"
    e["DOOR_FAKE_OUT"] = record
    for k, v in (env or {}).items():
        if v is None:
            e.pop(k, None)
        else:
            e[k] = v
    r = subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
                        "--out", out, "--report", rep, "--repo", repo, *extra],
                       capture_output=True, text=True, env=e)
    return r, _read(rep), _read_json(record), repo, base, head


def _read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _read_json(path):
    text = _read(path)
    return json.loads(text) if text else None


def _value_of(argv, flag):
    """The argument that follows `flag`. Raises if the flag is absent."""
    return argv[argv.index(flag) + 1]


def _result_json(result, **over):
    payload = {"type": "result", "subtype": "success", "is_error": False,
               "result": result, "usage": {"input_tokens": 1, "output_tokens": 2},
               "modelUsage": {"claude-fable-5-1": {}}, "total_cost_usd": 0.01}
    payload.update(over)
    return json.dumps(payload)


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


class TheArgumentListTheHarnessIsGiven(unittest.TestCase):
    """The model, the effort and the six flags — read back off a fake `claude`.

    None of this is visible in a verdict. A mutant that dropped
    `--strict-mcp-config`, or passed `--bare`, or sent an empty `--model`, would
    still return SAFE from a cooperative harness and every verdict test would
    stay green."""

    def test_the_fallbacks_are_the_rule_not_a_pin(self):
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            r, _report, saw, _repo, _b, _h = _judge(tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(_value_of(saw["argv"], "--model"), door.MODEL_DEFAULT)
            self.assertEqual(_value_of(saw["argv"], "--effort"), door.EFFORT_DEFAULT)
            self.assertEqual((door.MODEL_DEFAULT, door.EFFORT_DEFAULT), ("best", "max"),
                             "the alias, not a model id: the harness resolves the latest")

    def test_the_repository_variables_re_point_model_and_effort(self):
        with tempfile.TemporaryDirectory() as tmp:
            _r, _report, saw, _repo, _b, _h = _judge(
                tmp, env={"DOOR_MODEL": "opus", "DOOR_EFFORT": "xhigh"})
            self.assertEqual(_value_of(saw["argv"], "--model"), "opus")
            self.assertEqual(_value_of(saw["argv"], "--effort"), "xhigh")

    def test_an_empty_variable_falls_back_and_never_reaches_argv(self):
        # `env:` in Actions exports an unset variable as the empty string. An
        # empty `--model ""` would be a request for no model at all.
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            _r, _report, saw, _repo, _b, _h = _judge(
                tmp, env={"DOOR_MODEL": "", "DOOR_EFFORT": ""})
            self.assertEqual(_value_of(saw["argv"], "--model"), door.MODEL_DEFAULT)
            self.assertEqual(_value_of(saw["argv"], "--effort"), door.EFFORT_DEFAULT)
            self.assertEqual(saw["argv"].count(""), 1,
                             "exactly one empty argument may exist in the whole list")
            self.assertEqual(saw["argv"][saw["argv"].index("") - 1], "--tools",
                             "and it is --tools' own value, not a collapsed model or effort")

    def test_every_flag_that_closes_a_trap_is_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            _r, _report, saw, _repo, _b, _h = _judge(tmp)
            argv = saw["argv"]
            self.assertIn("-p", argv, "print mode, or nothing is headless")
            self.assertEqual(_value_of(argv, "--tools"), "",
                             'the judge gets no tools at all: --tools ""')
            self.assertEqual(_value_of(argv, "--max-turns"), "1")
            self.assertEqual(_value_of(argv, "--setting-sources"), "user",
                             "never the judged branch's project settings")
            self.assertEqual(_value_of(argv, "--output-format"), "json")
            self.assertIn("--strict-mcp-config", argv,
                          "never the judged branch's MCP servers")
            self.assertIn("--no-session-persistence", argv)
            self.assertNotIn("--bare", argv,
                             "bare mode does not read CLAUDE_CODE_OAUTH_TOKEN")

    def test_the_harness_runs_outside_the_checkout(self):
        # Without --bare a `-p` session runs the hooks in the working directory's
        # .claude/settings.json. On a pull_request event that directory would be
        # the judged branch's own head.
        with tempfile.TemporaryDirectory() as tmp:
            _r, _report, saw, repo, _b, _h = _judge(tmp)
            self.assertNotEqual(os.path.realpath(saw["cwd"]), os.path.realpath(repo))
            self.assertNotEqual(os.path.realpath(saw["cwd"]), os.path.realpath(ROOT))
            self.assertTrue(os.path.basename(saw["cwd"]).startswith("door-"),
                            "a fresh temporary directory, not somebody's cwd")

    def test_the_key_that_would_outrank_the_token_is_stripped(self):
        # In `-p` an ANTHROPIC_API_KEY "is always used when present": left in the
        # environment it would bill per token and silently ignore the founder's
        # subscription. CLAUDECODE would tell the child it is already nested.
        with tempfile.TemporaryDirectory() as tmp:
            _r, _report, saw, _repo, _b, _h = _judge(tmp)
            self.assertEqual(saw["env_present"]["ANTHROPIC_API_KEY"], False)
            self.assertEqual(saw["env_present"]["CLAUDECODE"], False)
            self.assertEqual(saw["env_present"]["CLAUDE_CODE_OAUTH_TOKEN"], True)

    def test_the_two_turns_reach_the_harness_unaltered_and_apart(self):
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            _r, _report, saw, repo, base, head = _judge(tmp)
            system, user = door.build_brief(repo, base, head)
            self.assertEqual(_value_of(saw["argv"], "--system-prompt"), system,
                             "the system turn goes as --system-prompt, never in the user turn")
            self.assertEqual(saw["stdin"], user,
                             "the user turn goes on stdin, whole")


class TheHarnessesAnswersMapToExitCodes(unittest.TestCase):
    """Every way the harness can answer, and the exit code it becomes. Exit 1 is
    posted as REQUEST_CHANGES in the founder's name, so nothing but a REFUSED
    verdict may reach it."""

    def test_a_safe_last_line_exits_zero_and_posts_the_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("GROUND 1: fine", report)
            self.assertNotIn("+changed", report,
                             "the report is what gets posted; never the diff")

    def test_a_refused_last_line_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(
                tmp, env={"DOOR_FAKE_STDOUT": _result_json("GROUND 1: bad\n\nRECORDS REFUSED")})
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("GROUND 1: bad", report)

    def test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(
                tmp, env={"DOOR_FAKE_STDOUT": _result_json(
                    "GROUND 1: real\n\nRECORDS SAFE\n\nps: one advisory")})
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("COULD NOT JUDGE", report)
            self.assertIn("GROUND 1: real", report,
                          "a malformed verdict must not erase the findings")

    def test_a_usage_cap_is_could_not_judge_never_a_refusal(self):
        # Exit 4 is the harness saying the founder's window is spent. A landing
        # stalls; it is not refused.
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(tmp, env={"DOOR_FAKE_EXIT": "4"})
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("COULD NOT JUDGE", report)
            self.assertIn("usage cap", report)
            self.assertIn("exit 4", report)

    def test_an_is_error_result_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(
                tmp, env={"DOOR_FAKE_STDOUT": _result_json(
                    "Invalid API key · Please run /login", is_error=True,
                    subtype="error_during_execution")})
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("COULD NOT JUDGE", report)
            self.assertIn("error result", report)

    def test_the_report_records_the_model_that_actually_served(self):
        # `best` is an alias. What served is read from the harness's own
        # `modelUsage`, so a re-pointed alias cannot silently change the judge.
        #
        # THE INPUT FIGURE IS THE SUM OF THREE COUNTERS. The hand's live
        # judgement of pull request #142 on 2026-09-10 reported `input_tokens`
        # = 2 on a 224,430-byte brief, with 115,726 in
        # `cache_creation_input_tokens`; those are that run's real numbers, and
        # a door that printed "2" would read as one that never saw the diff.
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(
                tmp, env={"DOOR_FAKE_STDOUT": json.dumps({
                    "is_error": False, "result": "fine\n\nRECORDS SAFE",
                    "usage": {"input_tokens": 2, "cache_creation_input_tokens": 115726,
                              "cache_read_input_tokens": 0, "output_tokens": 58341},
                    "modelUsage": {"claude-somefuture-9-9": {"costUSD": 0.5}},
                    "total_cost_usd": 5.23})})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("model served: claude-somefuture-9-9", report)
            self.assertIn("tokens in/out: 115728/58341", report)
            self.assertNotIn("tokens in/out: 2/", report,
                             "`input_tokens` alone would say the door read nothing")
            self.assertIn("notional API cost as the harness reports it: $5.23", report)


class TheCredentialIsRequiredAndNeverPrinted(unittest.TestCase):
    """A missing token is exit 2 with the VARIABLE NAME in the report — the one
    thing about a credential a public review body may carry."""

    def test_an_absent_token_is_exit_two_and_names_the_variable(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report, saw, _repo, _b, _h = _judge(
                tmp, env={"CLAUDE_CODE_OAUTH_TOKEN": None})
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", report)
            self.assertIsNone(saw, "no harness may be started without the credential")

    def test_a_blank_token_is_treated_as_absent(self):
        # Actions exports an unset secret as the empty string, and a value that
        # is only whitespace is the same failure one step later.
        for blank in ("", "   \n"):
            with self.subTest(blank=repr(blank)), tempfile.TemporaryDirectory() as tmp:
                r, report, saw, _repo, _b, _h = _judge(
                    tmp, env={"CLAUDE_CODE_OAUTH_TOKEN": blank})
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", report)
                self.assertIsNone(saw)

    def test_the_token_is_in_neither_output_nor_either_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, report, _saw, _repo, _b, _h = _judge(tmp)
            out = os.path.join(tmp, "t.md")
            transcript = _read(out)
            for where, text in (("stdout", r.stdout), ("stderr", r.stderr),
                                ("report", report), ("transcript", transcript)):
                with self.subTest(where=where):
                    self.assertNotIn(TOKEN_STANDIN, text)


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

    def test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too(self):
        door = _load()
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, head = _throwaway_repo(tmp)
            out = os.path.join(tmp, "t.md")
            env = dict(_clean_env(), DOOR_MODEL="", DOOR_EFFORT="")
            r = subprocess.run([sys.executable, DOOR, "--base", base, "--head", head,
                                "--out", out, "--repo", repo, "--dry-run"],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(out, encoding="utf-8") as fh:
                header = fh.read()
            self.assertIn(f"_model: {door.MODEL_DEFAULT}; effort: {door.EFFORT_DEFAULT};",
                          header,
                          "Actions exports an unset variable as '', which must read as unset")


if __name__ == "__main__":
    unittest.main()
