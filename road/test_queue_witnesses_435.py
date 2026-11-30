#!/usr/bin/env python3
"""road/test_queue_witnesses_435.py: issue 435, slice 1a (`road` judges a merge group). The witnesses of the rules of its
description that the kill table by claim found with no test that fails when the rule is broken. Each drives road.yml's
own steps through the slice's harness (road/test_checks.py `MergeGroup.road`), or `road/decide.py` through its command
line, and asserts the words a person reads whole, written here and never read from road/decide.py. Fictional data only
(repository `o/r`, pull requests #7 and #12, logins such as `the-maker`, emails at example.edu); no network, no
database, no wall clock.     python3 road/test_queue_witnesses_435.py"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the slice's harness and its routine lines)

DECIDE = os.path.join(HERE, "decide.py")


def harness(test):
    """A MergeGroup harness of the slice's own (its setUp: a fictional origin whose main holds this road/, with a reviewer
    and an approver named), cleaned up with `test`."""
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


class TheBindingRefusesWhatItsRulesName(unittest.TestCase):
    def test_a_record_of_a_LOWER_number_than_the_branch_names_is_refused(self):
        """"GitHub's record of N: is pull request N". The slice's case serves #8 for a branch of #7 (a higher number);
        a binding that compared only one way would read the record of #7 as #12's."""
        g = harness(self)
        g.N = 12
        head = g.pull()
        cand = g.squash(g.base, head)
        for other in (7, 11):
            with self.subTest(record=other):
                g.serve(head, number=other)
                g.refused(g.road("merge_group", g.group(g.base, cand)), "other", m=other)

    def test_an_author_with_a_suffix_other_than_bot_is_not_a_login(self):
        """"has an author that is a GitHub login": a login is letters, digits and hyphens, or an app's `[bot]` account;
        `[app]` or any other bracketed word is no login GitHub gives."""
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        for login in ("the-maker[app]", "the-maker[admin]"):
            with self.subTest(login=login):
                g.serve(head, login=login)
                g.refused(g.road("merge_group", g.group(g.base, cand)), "author")
        g.serve(head, login="helper-bot[bot]")                                 # the control: an app's account is a login
        r = g.road("merge_group", g.group(g.base, cand))
        self.assertEqual((r.jobs["tier"][0], r.jobs["tier"][1]["author"]), ("success", "helper-bot[bot]"), r.jobs["tier"][3])

    def test_a_candidate_whose_one_parent_is_an_entry_ahead_of_the_base_is_refused_by_its_parent(self):
        """"The candidate has one parent, and that parent is B." Here the group's base is main's tip B, but the candidate's
        one parent is an entry built on B that has not landed (an empty one, so that git's merge of H onto B gives the
        very tree of the candidate). Only the parent rule stands between it and a pass: a binding that took a parent
        descending from B for B would bind it."""
        g = harness(self)
        head = g.pull()
        g.serve(head)
        ahead = T.git(g.work, "commit-tree", T.git(g.work, "rev-parse", f"{g.base}^{{tree}}"), "-p", g.base, "-m", "an entry (#6)")
        g.group(g.base, ahead, n=6)                                            # the entry ahead, as the queue keeps it
        cand = g.squash(ahead, head)
        self.assertEqual(T.git(g.work, "rev-parse", f"{cand}^{{tree}}"),
                         T.git(g.work, "merge-tree", "--write-tree", g.base, head).split("\n")[0])  # the tree alone binds it
        g.refused(g.road("merge_group", g.group(g.base, cand)), "parent", p=ahead, b=g.base)


class TheWordsOfAGroupAreWhole(unittest.TestCase):
    def group_without_statuses(self):
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses={head: []})
        r = g.road("merge_group", g.group(g.base, g.squash(g.base, head)))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])
        return r, head

    def test_a_groups_attack_words_name_who_records_the_verdict_and_on_which_head(self):
        """The attack's failing words on a group, whole: who may record the verdict (a reviewer who built none of the
        change), on which head, and the next act."""
        r, head = self.group_without_statuses()
        again = "then enqueue the pull request again. Editing its description re-judges only the pull request, not a group."
        attack = (f"This pull request has left the merge queue: its head {head} has no passing attack that counts (it carries "
                  "no `attack` status that counts). A reviewer who built none of this change attacks it and records PASS on "
                  f"{head} with `road/attack_status.py --apply`; {again} Only a status created by `reviewer-bot` counts "
                  "(road/attack_identity.toml).")
        self.assertIn(attack, r.jobs["attack"][2].splitlines())

    def test_a_groups_approval_words_are_the_attacks_twin_and_name_who_may_approve(self):
        """The approval's failing words on a group, whole, the attack's twin: who may record the grant (an approver who
        neither made, attacked nor orchestrated the change), on which head, and the next act."""
        r, head = self.group_without_statuses()
        again = "then enqueue the pull request again. Editing its description re-judges only the pull request, not a group."
        approval = (f"This pull request has left the merge queue: its head {head} has no passing approval that counts (it "
                    "carries no `approval` status that counts). An approver who neither made, attacked nor orchestrated this "
                    f"change checks it as APPROVAL.md says and records GRANTED on {head} with `road/approval_status.py --apply`; "
                    f"{again} Only a status created by `approver-bot` counts (road/approval_identity.toml). `founder` is asked "
                    "by GitHub, through the code-owner file; `approval` is asked by this job.")
        self.assertIn(approval, r.jobs["approval"][2].splitlines())

    def test_on_a_pull_request_the_attack_and_approval_words_are_973s_whole(self):
        """"The pull request's failing words and their pins are unchanged": #973's words, whole, on a pull request."""
        g = harness(self)
        head = g.pull()
        g.serve(head, statuses={head: []})
        r = g.road("pull_request_target", {"pull_request": {"number": g.N, "head": {"sha": head}, "user": {"login": "the-maker"}}})
        attack = ("the tier asks for an attack before the merge and the head commit has none that passed: it carries no "
                  "`attack` status that counts. What is missing: a reviewer who built none of this change attacks it, and "
                  "`road/attack_status.py --apply` records PASS on this very commit. Then add a line that names the verdict to "
                  "the pull request's description: an edit of the description starts `road` again, and it judges again "
                  "(closing and reopening the pull request does it too, at the price of a second run of `checks`). Only a "
                  "status created by `reviewer-bot` counts (road/attack_identity.toml).")
        approval = ("the tier asks for an approval and the head commit has none that passed: it carries no `approval` status "
                    "that counts. What is missing: an approver who neither made, attacked nor orchestrated this change checks "
                    "it as APPROVAL.md says, and `road/approval_status.py --apply` records GRANTED on this very commit. Then "
                    "add a line that names the approval to the pull request's description: an edit of the description starts "
                    "`road` again, and it judges again. Only a status created by `approver-bot` counts "
                    "(road/approval_identity.toml). `founder` is asked by GitHub, through the code-owner file; `approval` is "
                    "asked by this job.")
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])
        self.assertIn(attack, r.jobs["attack"][2].splitlines())
        self.assertIn(approval, r.jobs["approval"][2].splitlines())


class AnAuthorsTextIsPrintedThroughShown(unittest.TestCase):
    def folder(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        return tmp

    def test_a_branch_name_is_printed_through_shown(self):
        """"The texts an author chose (a branch name, ...) are printed through `shown`": a newline, a backtick or a
        backslash of theirs becomes an escape, so it can neither end the line nor close the code span."""
        tmp = self.folder()
        ref = "gh-readonly-queue/main/pr-7-x`\n::error::y\\"
        done = subprocess.run([sys.executable, DECIDE, "number", "--ref", ref], capture_output=True, text=True, cwd=tmp,
                              env=dict(T.own_env(), GITHUB_OUTPUT=T.put(tmp, "out")))
        self.assertEqual((done.returncode, done.stdout), (1, T.SAID["branch"] + "\nThe branch name, as given: "
                                                          "`gh-readonly-queue/main/pr-7-x\\x60\\x0a::error::y\\x5c`.\n"))

    def test_a_records_number_is_printed_through_shown(self):
        """"The texts an author chose (..., a record's number ...) are printed through `shown`": a record whose number is
        text is refused, and that text is printed with its backtick, backslash and angle brackets escaped."""
        tmp = self.folder()
        good = "gh-readonly-queue/main/pr-7-" + "0" * 40
        for number, m in (("7`\n", '"7\\x60\\x5cn"'), ("<b>7</b>", '"\\x3cb\\x3e7\\x3c/b\\x3e"')):
            with self.subTest(number=number):
                pull = T.put(tmp, "pull.json", json.dumps({"number": number, "state": "open", "base": {"ref": "main"},
                                                           "head": {"sha": "1" * 40}, "user": {"login": "the-maker"}}))
                done = subprocess.run([sys.executable, DECIDE, "group", "--ref", good, "--pull", pull, "--base", "0" * 40,
                                       "--head", "2" * 40], capture_output=True, text=True, cwd=tmp, env=T.own_env())
                self.assertEqual((done.returncode, done.stdout), (1, T.SAID["other"].format(n=7, m=m) + "\n"))


class NothingIsStored(unittest.TestCase):
    def test_number_and_group_write_no_file_of_their_own_where_they_run(self):
        """"Nothing is stored: `number` and `group` only read, and the slice writes no file ... of its own": run in the
        tier job's checkout at the group's base, a group that binds leaves the checkout as it was (with Python's own
        bytecode cache off) and writes only its two outputs."""
        g = harness(self)
        head = g.pull()
        cand = g.squash(g.base, head)
        event = g.group(g.base, cand)["merge_group"]
        origin = os.path.join(g.dir, "origin.git")
        T.git(g.dir, "clone", "-q", "--mirror", g.work, origin)
        T.git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        here = os.path.join(g.dir, "here")
        T.git(g.dir, "clone", "-q", "file://" + origin, here)
        T.git(here, "checkout", "-q", "--detach", g.base)
        pull = T.put(g.dir, "pull.json", json.dumps({"number": g.N, "state": "open", "base": {"ref": "main"},
                                                     "head": {"sha": head}, "user": {"login": "the-maker"}}))
        out = T.put(g.dir, "out")
        env = dict(T.own_env(), GITHUB_OUTPUT=out, PYTHONDONTWRITEBYTECODE="1")
        listed = lambda: T.git(here, "status", "--porcelain", "--ignored", "--untracked-files=all")  # noqa: E731
        self.assertEqual(listed(), "")
        for argv in (["number", "--ref", event["head_ref"]],
                     ["group", "--ref", event["head_ref"], "--pull", pull, "--base", g.base, "--head", cand]):
            done = subprocess.run([sys.executable, "road/decide.py", *argv], cwd=here, capture_output=True, text=True, env=env)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(listed(), "", argv[0])
        with open(out, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), f"number={g.N}\nhead={head}\nauthor=the-maker\n")


# Third round (line B's two findings): the harness runs a step as GitHub runs a step that names no shell, and reads a
# scalar as YAML reads it, or refuses it.
GROUP_RUN = ('        run: >\n'
             '          python3 road/decide.py group --ref "$GROUP_REF" --pull "$RUNNER_TEMP/pull.json"\n'
             '          --base "$BASE_SHA" --head "$GROUP_SHA"\n')
GROUP_CMD = 'python3 road/decide.py group --ref "$GROUP_REF" --pull "$RUNNER_TEMP/pull.json" --base "$BASE_SHA" --head "$GROUP_SHA"'
VERDICT_RUN = "        run: python3 road/decide.py verdict --jobs attack,approval\n"
VERDICT_CMD = "python3 road/decide.py verdict --jobs attack,approval"
# Every way a shell can swallow a failing command, as a step's script around it (CMD), with what GitHub's `bash -e {0}`
# gives when CMD fails. `wait` without an operand returns 0 whatever its jobs gave; it is there so that the background
# command has finished (and written its outputs) before the step ends.
SWALLOWS = (("a pipe after it", 'CMD | tee -a "$RUNNER_TEMP/said.txt"', "success"),
            ("|| with a right side that succeeds", "CMD || true", "success"),
            ("; and a command that succeeds, at the end", "CMD; true", "failure"),
            ("a subshell ( ... ) || true", "( CMD ) || true", "success"),
            ("set +e before it", "set +e\nCMD\necho done", "success"),
            ("a background &", "CMD &\nwait", "success"),
            ("exit 0 on a later line", "CMD\nexit 0", "failure"))


def edited(text, step_run, script):
    """road.yml with one step's `run:` replaced by `script` as a literal block (CMD in it stands for the step's command)."""
    assert text.count(step_run) == 1, step_run
    cmd = GROUP_CMD if step_run == GROUP_RUN else VERDICT_CMD
    return text.replace(step_run, "        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.replace("CMD", cmd).split("\n")))


def as_github(script):
    """What GitHub gives a step that names no shell when its command fails: the script (CMD a command that fails)
    written to a file and run as `bash -e {0}`, here, outside the harness. -> "success" or "failure"."""
    d = tempfile.mkdtemp()
    try:
        path = T.put(d, "step.sh", script.replace("CMD", "false") + "\n")
        done = subprocess.run(["bash", "-e", path], cwd=d, capture_output=True, env=dict(T.own_env(), RUNNER_TEMP=d))
        return "success" if done.returncode == 0 else "failure"
    finally:
        shutil.rmtree(d, True)


def through(text, g, event_name, event):
    """The harness run on road.yml read as `text`."""
    read = T.workflow
    with mock.patch.object(T, "workflow", lambda name: text if name == "road.yml" else read(name)):
        return g.road(event_name, event)


class TheHarnessIsNeverGreenerThanGitHubsShell(unittest.TestCase):
    def test_each_way_a_shell_swallows_the_bindings_refusal_gives_in_the_harness_what_bash_e_gives(self):
        """The `group` step of road.yml, edited each way a shell can swallow its command's failure, on a group the
        binding refuses (built on an entry #6 not landed; documents only, so nothing else is asked for). The tier job's
        result in the harness is what `bash -e <file>` gives the same script run directly: never greener than GitHub."""
        text = T.workflow("road.yml")
        for name, script, github in SWALLOWS:
            with self.subTest(swallow=name):
                self.assertEqual(as_github(script), github)                   # GitHub's shell, run here directly
                g = harness(self)
                head = g.pull(files={"docs/only.md": "words\n"})
                g.serve(head)
                T.git(g.work, "checkout", "-q", "--detach", g.base)
                ahead = g.squash(g.base, T.commit(g.work, "another change (#6)", **{"docs/b.md": "b\n"}))
                T.git(g.work, "checkout", "-q", "main")
                r = through(edited(text, GROUP_RUN, script), g, "merge_group", g.group(ahead, g.squash(ahead, head)))
                result, outputs, summary, log = r.jobs["tier"]
                self.assertTrue([l for l in summary.splitlines() if l.startswith("Refused:")], summary + log)  # it refused
                self.assertEqual(result, github, log)                          # and the harness says what GitHub says
                self.assertEqual(r.jobs["road"][0], github, r.jobs["road"][3])

    def test_each_way_a_shell_swallows_the_verdicts_failure_gives_in_the_harness_what_bash_e_gives(self):
        """The `road` job's verdict step, edited the same ways, on a group whose attack is asked for and failed."""
        text = T.workflow("road.yml")
        for name, script, github in SWALLOWS:
            with self.subTest(swallow=name):
                self.assertEqual(as_github(script), github)
                g = harness(self)
                head = g.pull()                                                # a product change: the attack is asked for
                g.serve(head, statuses={head: []})                             # and none was recorded
                r = through(edited(text, VERDICT_RUN, script), g, "merge_group", g.group(g.base, g.squash(g.base, head)))
                self.assertEqual((r.jobs["tier"][0], r.jobs["attack"][0]), ("success", "failure"), r.jobs["attack"][3])
                self.assertEqual(r.jobs["road"][0], github, r.jobs["road"][3])

    def test_a_shell_named_by_a_step_a_job_or_the_workflow_is_refused_before_anything_runs(self):
        """The harness runs GitHub's command for a step that names no shell; a shell named anywhere is a key it does not
        read, refused by `closed` (and so by `MergeGroup.road`) before anything runs."""
        text = T.workflow("road.yml")
        for where, old, new in (("a step", "        id: group\n", "        id: group\n        shell: bash\n"),
                                ("a job", "  tier:\n", "  tier:\n    defaults:\n      run:\n        shell: bash\n"),
                                ("the workflow", "\njobs:\n", "\ndefaults:\n  run:\n    shell: bash\njobs:\n")):
            with self.subTest(where=where):
                self.assertEqual(text.count(old), 1)
                with self.assertRaises(AssertionError) as caught:
                    T.closed(text.replace(old, new))
                self.assertIn("a key the harness does not read", str(caught.exception))
                self.assertIn("shell" if where == "a step" else "defaults", str(caught.exception))


REFUSED = "refused"
# Every scalar style the two workflow files use, and those the reader takes beside them, with YAML's value written out by
# hand (YAML 1.2.2; no YAML parser is installed in this project's Pythons). A row whose YAML value differs from what a
# join of its lines would give, or which YAML refuses, is one the reader must refuse, naming the line.
SCALARS = (  # (style, text, the value the reader gives, or REFUSED; YAML's own value, or None where YAML refuses)
    ("plain", "run: echo a#b # said\n", "echo a#b", "echo a#b"),
    ("plain", "run: git fetch origin +refs/heads/main:refs/remotes/origin/main\n", *["git fetch origin +refs/heads/main:"
                                                                                     "refs/remotes/origin/main"] * 2),
    ("plain", "if: github.event_name == 'merge_group'\n", *["github.event_name == 'merge_group'"] * 2),
    ("plain", "run: echo note: a\n", REFUSED, None),
    ("plain", "run: @a\n", REFUSED, None),
    ("flow", "needs: [tier, attack]\n", ["tier", "attack"], ["tier", "attack"]),
    ("flow", "needs: [tier, ]\n", REFUSED, ["tier"]),
    ("plain", "steps:\n  - # said\n", REFUSED, [None]),
    ("'", "run: 'it''s # not said'\n", "it's # not said", "it's # not said"),
    ('"', 'python-version: "3.12"\n', "3.12", "3.12"),
    ('"', 'run: "a\\"b\\\\c"\n', 'a"b\\c', 'a"b\\c'),
    ('"', 'run: "exit 0\\n:"\n', REFUSED, "exit 0\n:"),
    ('"', 'run: "a\\tb"\n', REFUSED, "a\tb"),
    ('"', 'run: "\\x41"\n', REFUSED, "A"),
    ("|", "run: |\n  a\n\n  b\n  # c\nk: v\n", "a\n\nb\n# c\n", "a\n\nb\n# c\n"),
    ("|", "run: |\n  a\n    b\nk: v\n", "a\n  b\n", "a\n  b\n"),
    ("|", "run: |\n  a\n  \nk: v\n", "a\n", "a\n"),
    ("|", "run: |\n    a\n  b\n", REFUSED, None),
    ("|", "run: |\n  a\n # c\n", REFUSED, "a\n"),
    ("|", "run: |\n  a\n   \nk: v\n", REFUSED, "a\n \n"),
    (">", "run: >\n  a  \n  b\n  c\n", "a   b c\n", "a   b c\n"),
    (">", "run: >\n  a\n    b\n  c\n", REFUSED, "a\n  b\nc\n"),
    (">", "run: >\n  a\n\n  b\n", REFUSED, "a\nb\n"),
    (">", "run: >\n    a\n  b\n", REFUSED, None),
    (">-", "run: >-\n  a\n  b\n", "a b", "a b"),
    ("|-", "run: |-\n  a\n  b\n", "a\nb", "a\nb"),
    ("|+", "run: |+\n  a\n\n", REFUSED, "a\n\n"),
    ("|2", "run: |2\n    a\n", REFUSED, "  a\n"),
    ("> #", "run: > # said\n  a\n", REFUSED, "a\n"),
)


class TheReaderGivesWhatYamlGives(unittest.TestCase):
    def test_each_scalar_style_reads_as_yaml_reads_it_or_is_refused_naming_its_line(self):
        for style, text, reader, yaml in SCALARS:
            with self.subTest(style=style, text=text):
                if reader is REFUSED:
                    with self.assertRaises(AssertionError) as caught:
                        T.load_workflow(text)
                    self.assertIn("the workflow reader refuses line ", str(caught.exception))
                else:
                    self.assertEqual(reader, yaml)                             # a row that reads gives YAML's value
                    self.assertEqual(T.load_workflow(text)[text.split(":")[0]], reader)

    def test_every_style_the_two_workflow_files_use_is_a_row_that_reads(self):
        """A style used in road.yml or checks.yml (a block header, a quote) that no row above reads fails here, until a
        row says what YAML gives for it."""
        read = {style for style, _, reader, _ in SCALARS if reader is not REFUSED}
        for name in ("road.yml", "checks.yml"):
            for n, line in enumerate(T.workflow(name).split("\n"), 1):
                if line.lstrip().startswith("#"):
                    continue
                for header in re.findall(r":\s+([|>]\S*)\s*(?:#.*)?$", line) + re.findall(r":\s+(['\"])", line):
                    with self.subTest(file=name, line=n):
                        self.assertIn(header, read, line)


if __name__ == "__main__":
    unittest.main()
