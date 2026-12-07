#!/usr/bin/env python3
"""road/test_queue_attack_b.py: reviewer B's attack on issue 435 (road judges a merge group), line "without anyone".
It runs the change's own harness (road/test_checks.py `MergeGroup.road`) on road.yml's text with one line added.
No network; small git repositories in a temporary folder.     python3 road/test_queue_attack_b.py"""
import os, sys, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness under attack)

GROUP_STEP = "        id: group\n        if: github.event_name == 'merge_group'\n"


class TheHarnessReadsEveryKeyThatDecidesAFailure(unittest.TestCase):
    def test_a_group_step_that_may_fail_is_not_read_as_one_that_stops_the_job(self):
        """Whoever edits road.yml could add `continue-on-error: true` to the `group` step. The harness refuses a step
        key it does not read before anything runs."""
        text = T.merge_group_road_yml()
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
        """Whoever edits road.yml could add `defaults:` or `env:` at the top of the file. The harness refuses a
        top-level key it does not read before anything runs."""
        text = T.merge_group_road_yml()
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
