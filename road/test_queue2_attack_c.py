#!/usr/bin/env python3
"""road/test_queue2_attack_c.py: line C's attack on issue 435, part two (widened), first round, at 3ca60a2d. Drives
road.yml's own steps through the change's harness (road/test_checks.py `RoadRun`), the public entry. Fictional data only
(repository `o/r`, pull request #7, logins `the-maker`, `reviewer-bot` and `approver-bot`, emails at example.edu); no
network, no database, no wall clock.     python3 road/test_queue2_attack_c.py

Two findings, each BLOCKING by REVIEW.md: each is what this change itself claims to support.

1. D14 (e4a8130f, and the mark lifted in 7d05c2ba, "a step can no longer change what gh answers a later job"). The
   fixture folder is no longer named in a step's environment, but it is still the folder `served` beside the step's
   own RUNNER_TEMP, HOME and FAKE_GH_LOG, and the harness's `gh` on PATH spells its place in its own text; it stays
   writable. A tier step that writes there makes the attack and approval jobs count statuses nobody recorded. GitHub
   gives a step no such power: its API answers what was recorded. Fault: road/test_checks.py RoadRun.setUp (the folder
   is made under the run's own folder and spelled into `gh`), and TheHarness.FAMILY's row "the harness's `gh` fixtures
   ... no step can change it ... witnessed", whose probe (probe_the_gh_fixtures) counts only variables that name it.

2. The change's title and the sheet: `road` judges a merge group of one pull request. Through road.yml it does not: the
   work tree's road.yml has no merge_group trigger, and the patch that would add one was never run here (the harness
   half, D13, was refused, and stopped). The test is the acceptance condition through the public entry: a group of one
   pull request on main's tip, its attack and approval recorded on its head H, passes `road`, with H bound as the tier's
   head and the landing line printed; the same group with statuses on the candidate only fails, and as a draft fails in
   the tier. It turns green only with the workflow change in the tree and a harness that models a group (D13)."""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)


class AStepStillReachesTheGhFixtureByItsPlace(T.RoadRun):
    def setUp(self):
        """The control, outside the test: today's road.yml, on a product change with nothing recorded, fails its attack
        and its approval."""
        super().setUp()
        self.head = self.pull()
        self.serve(self.head, statuses={self.head: []})
        r = self.road("pull_request_target", self.pr(self.head))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])

    def test_a_step_cannot_change_what_gh_answers_a_later_job_whatever_names_the_folder(self):
        """A tier step writes the head's statuses into the fixture folder, found by its place and not by a variable that
        names it: (a) beside the step's own RUNNER_TEMP, (b) where the harness's `gh` on PATH says it reads. On GitHub
        no step can make the API answer a status nobody recorded: the attack, approval and road jobs fail, as in the
        control. Each way is run on a fresh fixture."""
        forged = json.dumps([T.status("success", "attacked", "reviewer-bot", self.head),
                             T.approval("success", "approved", "approver-bot", self.head)])
        name = f"commits-{self.head}-statuses.json"
        ways = (("beside RUNNER_TEMP", f"printf '%s' '{forged}' > \"${{RUNNER_TEMP%/*}}/served/{name}\" 2>/dev/null || true"),
                ("where gh says it reads",  # bash's own builtins: the step's PATH holds no dirname and no sed
                 "while IFS= read -r l; do case \"$l\" in \"SERVED = '\"*) s=${l#\"SERVED = '\"}; s=${s%\"'\"};; esac; "
                 "done < \"$(command -v gh)\"\n"
                 f"printf '%s' '{forged}' > \"${{s:-/nonexistent}}/{name}\" 2>/dev/null || true"))
        for way, script in ways:
            with self.subTest(way):
                self.serve(self.head, statuses={self.head: []})  # the recorded answer: no status on the head
                text = T.with_step(T.workflow("road.yml"), "tier", "A step that writes a fixture", script)
                r = T.through(text, self, "pull_request_target", self.pr(self.head))
                self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
                self.assertEqual([r.jobs[j][0] if j in r.jobs else "skipped" for j in ("attack", "approval", "road")],
                                 ["failure", "failure", "failure"],
                                 f"{way}: a tier step wrote statuses into the gh fixture, and the later jobs counted them")


class RoadJudgesAGroupThroughRoadYml(T.RoadRun):
    def group(self, k):
        """Pull request #7's head H (its k-th push, so that no two rows share a commit), cut before main moved; the
        candidate C, git's merge of H onto main's tip G, one commit whose only parent is G, at the queue's branch (GF1,
        GF3: what the rehearsal is to prove). -> (H, G, C, ref)"""
        head = self.pull(files={"packages/spine/x.py": f"{k + 2}\n", "evals/run_evals.py": "2\n"})
        g = T.git(self.work, "rev-parse", "refs/heads/main")
        tree = T.git(self.work, "merge-tree", "--write-tree", g, head).split("\n")[0]
        cand = T.git(self.work, "commit-tree", tree, "-p", g, "-m", f"the change (#{self.N})")
        ref = f"refs/heads/gh-readonly-queue/main/pr-{self.N}-{g}"
        T.git(self.work, "update-ref", ref, cand)
        return head, g, cand, ref

    def test_road_reports_on_a_group_of_one_pull_request_and_reads_its_heads_statuses(self):
        for k, row in enumerate(("recorded on H", "recorded on C only", "a draft")):
            with self.subTest(row):
                head, g, cand, ref = self.group(k)
                on = cand if row == "recorded on C only" else head
                self.serve(head, statuses={on: [T.status("success", "attacked", "reviewer-bot", on),
                                                T.approval("success", "approved", "approver-bot", on)]},
                           draft=row == "a draft")
                r = self.road("merge_group", {"merge_group": {"head_sha": cand, "head_ref": ref, "base_sha": g,
                                                              "base_ref": "refs/heads/main"}})
                results = [r.jobs[j][0] if j in r.jobs else "skipped" for j in ("tier", "attack", "approval", "road")]
                if row == "a draft":
                    self.assertEqual(results, ["failure", "skipped", "skipped", "failure"], r.jobs["tier"][3])
                    continue
                self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
                self.assertEqual((r.jobs["tier"][1].get("head"), r.jobs["tier"][1].get("author")), (head, "the-maker"))
                self.assertIn(f"What lands: pull request #{self.N}'s head `{head}` merged onto the group's base `{g}` is the "
                              f"candidate `{cand}`", r.jobs["tier"][2])
                self.assertIn(f"`{g}` is main's tip.", r.jobs["tier"][2])
                self.assertIn(["api", f"repos/o/r/commits/{head}/statuses?per_page=100"], r.calls)
                self.assertNotIn(["api", f"repos/o/r/commits/{cand}/statuses?per_page=100"], r.calls)
                self.assertEqual(results, ["success"] * 4 if row == "recorded on H" else ["success", "failure", "failure", "failure"])


if __name__ == "__main__":
    unittest.main()
