#!/usr/bin/env python3
"""road/test_queue_attack_b3.py: reviewer B's third-round attack on issue 435, slice 1a (`road` judges a merge group),
line "another candidate". It runs the change's own harness (road/test_checks.py `MergeGroup.road`, `load_workflow`,
`closed`) on road.yml's real text with one line edited, and compares what the harness reads and runs with what GitHub
reads and runs. Fictional data only (repository `o/r`, pull request #7, logins such as `the-maker`); no network, no
database, no wall clock.     python3 road/test_queue_attack_b3.py

Both findings are OPEN: neither is reachable through road.yml as published (it holds no pipeline, no more-indented line
in a folded block and no escape in a double-quoted scalar); each needs a later edit of road.yml, which the founder
approves. Each test is marked as an expected failure and names what it waits for."""
import os, subprocess, sys, tempfile, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness under attack, as the change wrote it)

GROUP_END = '          --base "$BASE_SHA" --head "$GROUP_SHA"\n'           # the last line of the `group` step's `>` block
VERDICT = "        run: python3 road/decide.py verdict --jobs attack,approval\n"
HARNESS_SHELL = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c"]  # how MergeGroup.road runs a step today


def as_github(real, folder):
    """subprocess.run as GitHub runs a `run:` step that names no `shell:` (road.yml names none, and refuses `defaults:`):
    the runner writes the script to a file and runs `bash -e {0}` (GitHub's documented command for an unnamed shell on
    Linux), without `-o pipefail`. Only the harness's own step call is changed; every other call is passed through."""
    def run(args, *a, **k):
        if isinstance(args, list) and args[:len(HARNESS_SHELL)] == HARNESS_SHELL:
            fd, script = tempfile.mkstemp(suffix=".sh", dir=folder)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(args[len(HARNESS_SHELL)])
            args = ["bash", "-e", script]
        return real(args, *a, **k)
    return run


def unbound_group(test):
    """A merge group that is NOT pull request #7's head squashed onto main's tip: it is built on an entry (#6) that has
    not landed, and both changes are documents, so the tier asks for no attack and no approval. -> (harness, base, cand)."""
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    head = g.pull(files={"docs/only.md": "words\n"})
    g.serve(head)
    T.git(g.work, "checkout", "-q", "--detach", g.base)
    ahead = g.squash(g.base, T.commit(g.work, "another change (#6)", **{"docs/b.md": "b\n"}))
    T.git(g.work, "checkout", "-q", "main")
    return g, ahead, g.squash(ahead, head)


class TheHarnessRunsAStepAsGitHubRunsIt(unittest.TestCase):
    def both(self, broken, g, event_name, event):
        """-> (what the harness says, what GitHub's unnamed shell gives), road.yml read as `broken`; None when the harness
        refuses the edit before anything runs."""
        read = T.workflow
        with mock.patch.object(T, "workflow", lambda name: broken if name == "road.yml" else read(name)):
            try:
                harness = g.road(event_name, event)
            except AssertionError as e:                                 # the harness refused what it does not run as GitHub
                self.assertIn("|", str(e))
                return None, None
            with mock.patch.object(subprocess, "run", as_github(subprocess.run, g.dir)):
                github = g.road(event_name, event)
        return harness, github

    @unittest.expectedFailure
    def test_a_pipe_after_the_binding_is_run_as_githubs_unnamed_shell_runs_it(self):
        """The harness runs each step with `bash --noprofile --norc -eo pipefail`, which is GitHub's command for
        `shell: bash` named explicitly. road.yml names no shell, and GitHub runs its steps with `bash -e {0}`: no
        pipefail, so a pipeline's status is its last command's. An edit of road.yml that pipes the `group` step through
        `tee` (to keep its words in a file) makes the binding inert on GitHub: every refusal exits 0, the tier job goes
        on with an empty head, and this group, built on an entry not yet landed, passes `road`. The harness still stops
        the tier job at the refusal, so every MergeGroup test, the witnesses and the queue attacks stay green with the
        edit (measured), and the founder would approve it on the strength of tests that cannot see it.
        Held means: the harness runs a step as GitHub runs road.yml's (`bash -e`, from a file), or refuses a pipeline.
        EXPECTED_FAILURE: the harness of road.yml runs each `run:` step as GitHub runs a step that names no shell (`bash -e {0}`), or refuses a pipeline in a step
        EXPECTED_FAILURE_PATH: road/test_checks.py
        """
        text = T.workflow("road.yml")
        self.assertEqual(text.count(GROUP_END), 1)
        broken = text.replace(GROUP_END, GROUP_END[:-1] + ' | tee -a "$RUNNER_TEMP/group.txt"\n')
        g, ahead, cand = unbound_group(self)
        harness, github = self.both(broken, g, "merge_group", g.group(ahead, cand))
        if harness is None:
            return
        self.assertEqual([github.jobs[j][0] for j in ("tier", "road")], ["success", "success"], github.jobs["tier"][3])
        self.assertEqual(github.jobs["tier"][1]["head"], "")                # GitHub: unbound, and `road` passes
        self.assertEqual([harness.jobs[j][0] for j in ("tier", "road")], [github.jobs[j][0] for j in ("tier", "road")],
                         "the harness refuses this group (pipefail), but GitHub runs road.yml's steps with `bash -e`, "
                         "without pipefail: there the `group` step's refusal is lost in the pipe, the tier job goes on "
                         "unbound, and a group built on an entry not yet landed passes `road`")

    @unittest.expectedFailure
    def test_a_pipe_after_the_verdict_is_run_as_githubs_unnamed_shell_runs_it(self):
        """The same reading, at the `road` job: piping `decide.py verdict` through `tee` makes `road` pass on GitHub with
        the attack it needs failed (on a pull request and on a group alike), while the harness says it fails.
        EXPECTED_FAILURE: the harness of road.yml runs each `run:` step as GitHub runs a step that names no shell (`bash -e {0}`), or refuses a pipeline in a step
        EXPECTED_FAILURE_PATH: road/test_checks.py
        """
        text = T.workflow("road.yml")
        self.assertEqual(text.count(VERDICT), 1)
        broken = text.replace(VERDICT, VERDICT[:-1] + ' | tee -a "$RUNNER_TEMP/verdict.txt"\n')
        g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
        g.setUp()
        self.addCleanup(g.doCleanups)
        head = g.pull()                                                     # a product change: the attack is asked for
        g.serve(head, statuses={head: []})                                  # and none was recorded
        harness, github = self.both(broken, g, "merge_group", g.group(g.base, g.squash(g.base, head)))
        if harness is None:
            return
        self.assertEqual([github.jobs[j][0] for j in ("tier", "attack", "road")], ["success", "failure", "success"])
        self.assertEqual(harness.jobs["road"][0], github.jobs["road"][0],
                         "the harness says `road` fails, but under GitHub's `bash -e` the verdict's exit is lost in the "
                         "pipe: `road` passes with the attack it needs failed")


class TheReaderReadsAScalarAsYamlReadsIt(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_more_indented_line_of_a_folded_block_and_an_escape_are_read_as_yaml_reads_them(self):
        """The description: `load_workflow` "refuses ... any line it does not read" and "a `>` block is folded as YAML
        folds it". YAML 1.2.2, 8.1.3: a more-indented line of a folded block is not folded; its line breaks stay
        (Ruby's Psych, here, reads `>` / `a` / `  b` / `c` as "a\\n  b\\nc\\n"). In a double-quoted scalar `\\n` is a line
        break. `load_workflow` joins every line of a `>` block with a blank, and drops the backslash of any escape.
        So an edit of the `group` step that adds ` || exit 0` and a more-indented `:` line reads, in the harness,
        `... || exit 0   :` (bash: `exit: too many arguments`, the step fails, every refusal test stays green), and on
        GitHub `... || exit 0` then `:` (every refusal exits 0: the binding is inert).
        Held means: the reader gives YAML's text, or refuses the line.
        EXPECTED_FAILURE: load_workflow reads a more-indented line of a `>` block and an escape of a double-quoted scalar as YAML does, or refuses them
        EXPECTED_FAILURE_PATH: road/test_checks.py
        """
        for text, yaml in (("run: >\n  a\n    b\n  c\n", {"run": "a\n  b\nc\n"}),      # YAML 1.2.2, example 8.10's rule
                           ('run: "exit 0\\n:"\n', {"run": "exit 0\n:"})):          # a double-quoted escape
            with self.subTest(text=text):
                try:
                    got = T.load_workflow(text)
                except AssertionError:
                    continue                                                # refused: held
                self.assertEqual(got, yaml)
        road = T.workflow("road.yml")
        self.assertEqual(road.count(GROUP_END), 1)
        broken = road.replace(GROUP_END, GROUP_END[:-1] + " || exit 0\n            :\n")
        try:
            tree = T.closed(broken)
        except AssertionError:
            return
        group = [s for s in tree["jobs"]["tier"]["steps"] if s.get("id") == "group"][0]
        self.assertEqual(group["run"], 'python3 road/decide.py group --ref "$GROUP_REF" --pull "$RUNNER_TEMP/pull.json" '
                                       '--base "$BASE_SHA" --head "$GROUP_SHA" || exit 0\n  :\n',
                         "GitHub reads this step as two lines (YAML keeps the break around a more-indented line): "
                         "`... || exit 0` swallows every refusal of the binding, where the harness runs `exit 0   :`, "
                         "which fails, so the harness's refusal tests stay green")


if __name__ == "__main__":
    unittest.main()
