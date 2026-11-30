#!/usr/bin/env python3
"""road/test_queue_attack_b.py: reviewer B's attack on issue 435 (road judges a merge group), line "without anyone".
It runs the change's own harness (road/test_checks.py `MergeGroup.road`) on road.yml's real text with one line added.
No network; small git repositories in a temporary folder.     python3 road/test_queue_attack_b.py"""
import os, sys, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness under attack, as the change wrote it)

GROUP_STEP = "        id: group\n        if: github.event_name == 'merge_group'\n"


class TheHarnessReadsEveryKeyThatDecidesAFailure(unittest.TestCase):
    def test_a_group_step_that_may_fail_is_not_read_as_one_that_stops_the_job(self):
        """Whoever edits road.yml (a change the founder approves on the strength of these tests) could add one line,
        `continue-on-error: true`, to the `group` step. On GitHub the tier job then goes on past every refusal of the
        binding: the head output is empty, the plan runs on the candidate's own diff, and a group that is not one pull
        request's head squashed onto main's tip passes `road` whenever that diff asks for nobody (a group built on an
        entry not yet landed, or holding two pull requests, of documents). Every test of the change's harness stays
        green, because the harness reads only the step keys it knows and stops a job at any failing step: its
        refusal witnesses pass with the guarded wiring broken. It bites on any edit of road.yml that adds the key.
        Held means: the harness refuses a step key it does not read (as it refuses an expression outside its
        grammar), or reads it as GitHub does, so that the tier job goes on and the change's refusal tests turn red."""
        text = T.workflow("road.yml")
        self.assertEqual(text.count(GROUP_STEP), 1)
        broken = text.replace(GROUP_STEP, GROUP_STEP + "        continue-on-error: true\n")
        g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
        g.setUp()
        self.addCleanup(g.doCleanups)
        head = g.pull(files={"docs/only.md": "words\n"})
        g.serve(head)
        T.git(g.work, "checkout", "-q", "--detach", g.base)                     # an entry ahead of it, not landed (#6)
        ahead = g.squash(g.base, T.commit(g.work, "another change (#6)", **{"docs/b.md": "b\n"}))
        T.git(g.work, "checkout", "-q", "main")
        behind = g.squash(ahead, head)                                          # not the head on main's tip
        read = T.workflow
        try:
            with mock.patch.object(T, "workflow", lambda name: broken if name == "road.yml" else read(name)):
                r = g.road("merge_group", g.group(ahead, behind))
        except AssertionError as e:                                             # the harness refused what it does not read
            self.assertIn("continue-on-error", str(e))
            return
        result, outputs, summary, log = r.jobs["tier"]
        self.assertEqual(result, "success",
                         "the harness stopped the tier job at the refused `group` step, but GitHub, reading "
                         "`continue-on-error: true` on that step, goes on to the plan: this group would pass `road` "
                         f"unbound (head {outputs['head']!r}), and every refusal test of the harness stays green")


class TheHarnessReadsTheWorkflowsOwnKeys(unittest.TestCase):
    def test_a_key_at_the_top_of_road_yml_that_stops_every_script_is_not_left_unread(self):
        """Whoever edits road.yml (a change the founder approves on the strength of these tests) could add, at the top of
        the file, `defaults: {run: {shell: "true {0}"}}` or `env: SHELLOPTS: noexec`. GitHub gives every `run:` step of every job
        that shell, or that variable: `true` is handed the script and runs none of it, and bash with `noexec` reads the
        script and runs none of it. Each step then succeeds without running: `group` never refuses, the plan writes
        nothing, and the `road` job's verdict never runs, so `road` is green on a merge group that is not one pull
        request's head on main's tip (and on every pull request). The harness reads the jobs and their steps, and
        refuses a job or step key it does not read, but it never looks at the keys above `jobs:`; no Workflows pin
        refuses these two. It bites on any edit of road.yml that adds one of them. Held means: the harness refuses a
        top-level key it does not read, or reads it as GitHub does, so that the tier job goes on and the change's
        refusal tests turn red."""
        text = T.workflow("road.yml")
        self.assertEqual(text.count("\njobs:\n"), 1)
        for key, block in (("defaults", 'defaults: {run: {shell: "true {0}"}}\n'), ("env", "env:\n  SHELLOPTS: noexec\n")):
            with self.subTest(key=key):
                broken = text.replace("\njobs:\n", "\n" + block + "\njobs:\n")
                g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
                g.setUp()
                self.addCleanup(g.doCleanups)
                head = g.pull(files={"docs/only.md": "words\n"})
                g.serve(head)
                T.git(g.work, "checkout", "-q", "--detach", g.base)             # an entry ahead of it, not landed (#6)
                ahead = g.squash(g.base, T.commit(g.work, "another change (#6)", **{"docs/b.md": "b\n"}))
                T.git(g.work, "checkout", "-q", "main")
                behind = g.squash(ahead, head)                                  # not the head on main's tip
                read = T.workflow
                try:
                    with mock.patch.object(T, "workflow", lambda name: broken if name == "road.yml" else read(name)):
                        r = g.road("merge_group", g.group(ahead, behind))
                except AssertionError as e:                                     # the harness refused what it does not read
                    self.assertIn(key, str(e))
                    continue
                self.assertEqual(r.jobs["tier"][0], "success",
                                 f"the harness ran the `group` step with its own bash, but GitHub, reading `{key}:` at the "
                                 "top of road.yml, runs no script of the file: `group` never refuses and `road`'s verdict "
                                 "never runs, so this group would pass `road` unbound, and every refusal test stays green")


if __name__ == "__main__":
    unittest.main()
