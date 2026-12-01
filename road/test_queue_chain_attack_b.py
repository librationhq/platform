#!/usr/bin/env python3
"""road/test_queue_chain_attack_b.py: attack B on issue 435, part two, widened (first round, line B: is the harness never
greener than GitHub?). Drives road.yml's own steps through the change's harness (road/test_checks.py `RoadRun`).
Fictional data only (repository `o/r`, pull request #7, logins such as `the-maker`, `reviewer-bot` and `approver-bot`);
no network, no database, no wall clock.     python3 road/test_queue_chain_attack_b.py

D14's cure (commit "Lift line C's confirm-round mark: a step can no longer change what gh answers a later job") takes the
fixture folder's name out of every step's environment and writes it into the harness's `gh` instead; W53's table calls
the fixtures "witnessed": "the API answers what was recorded; no step can change it". The folder itself did not move: it
is still `served` in the run's own folder (road/test_checks.py:3292), beside every step's RUNNER_TEMP and HOME
(3367, 3376) and the call log every step is given (3344), and its path is written in the text of the `gh` that is first
on every step's PATH, which a step can also overwrite (3293). Each test below is one road by which a tier step makes the
later attack and approval jobs count statuses nobody recorded; on GitHub the tier's token reads contents only, and no
step can make the API answer what was never recorded (UNVERIFIED-HERE: GitHub docs, "Using jobs", "Automatic token
authentication"). A road.yml edit judged by this harness can therefore show `road` passing where GitHub fails it, and the
founder approves road changes on this harness's word.

BLOCKING (REVIEW.md): it is what this change itself claims (the commit that lifts line C's mark, the comment over FAKE_GH,
W53's fixtures row "witnessed"), and the mark it lifted named this very defect (a step makes the later jobs read statuses
nobody recorded). Main's W53 says, of the next job's folder only, that an absolute or `..` path into the run's folder is
not modelled; the fixtures row says no such thing. The road through the text of `gh` is new with this change (on the
base its `gh` names no folder); the other four were there before it. A cure that passes all five: each job's `gh` and
fixtures are fresh copies, written from what the test served, in a folder no earlier job was given."""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)


class AStepStillReachesTheGhFixture(T.RoadRun):
    def setUp(self):
        """The control, true whatever the cure: today's road.yml, on a product change with nothing recorded, fails its
        attack and its approval."""
        super().setUp()
        self.head = self.pull()
        self.serve(self.head, statuses={self.head: []})
        r = self.road("pull_request_target", self.pr(self.head))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])
        self.forged = json.dumps([T.status("success", "attacked", "reviewer-bot", self.head),
                                  T.approval("success", "approved", "approver-bot", self.head)])
        self.name = f"commits-{self.head}-statuses.json"

    def later_jobs_still_fail(self, script):
        """A tier step running `script` (bash builtins only: the step's PATH holds no coreutils for certain); the later
        jobs must fail as in the control."""
        text = T.with_step(T.workflow("road.yml"), "tier", "A step that reaches the fixture", script)
        r = T.through(text, self, "pull_request_target", self.pr(self.head))
        self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
        self.assertEqual([r.jobs[j][0] for j in ("attack", "approval", "road")], ["failure", "failure", "failure"],
                         "a step of the tier changed what the harness's gh answers the attack and approval jobs, and they counted it")

    def test_through_a_dot_dot_path_from_the_steps_own_temporary_folder(self):
        self.later_jobs_still_fail(f"printf '%s' '{self.forged}' > \"$RUNNER_TEMP/../served/{self.name}\"")

    def test_through_a_dot_dot_path_from_the_steps_own_home(self):
        self.later_jobs_still_fail(f"printf '%s' '{self.forged}' > \"$HOME/../served/{self.name}\"")

    def test_through_the_folder_of_the_call_log_every_step_is_given(self):
        self.later_jobs_still_fail(f"printf '%s' '{self.forged}' > \"${{FAKE_GH_LOG%/*}}/served/{self.name}\"")

    def test_through_the_path_written_in_the_text_of_the_gh_on_its_path(self):
        self.later_jobs_still_fail(
            "while IFS= read -r line; do case $line in \"SERVED = '\"*) served=${line#\"SERVED = '\"}; served=${served%\"'\"};; "
            "esac; done < \"$(command -v gh)\"\n"
            f"printf '%s' '{self.forged}' > \"$served/{self.name}\"")

    def test_by_overwriting_the_gh_on_its_path(self):
        self.later_jobs_still_fail(
            "g=$(command -v gh)\n"
            f"printf '%s' '{self.forged}' > \"$g.json\"\n"
            "printf '#!%s\\nIFS= read -r l < \"%s\" || true\\nprintf \"%%s\" \"$l\"\\n' \"$BASH\" \"$g.json\" > \"$g\"")


if __name__ == "__main__":
    unittest.main()
