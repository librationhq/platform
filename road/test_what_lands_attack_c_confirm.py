#!/usr/bin/env python3
"""road/test_what_lands_attack_c_confirm.py: line C's confirm round on issue 1114, part one. Drives road.yml's own steps
through the change's harness (road/test_checks.py `RoadRun`). Fictional data only (repository `o/r`, pull request #7,
logins such as `the-maker`, `reviewer-bot` and `approver-bot`, emails at example.edu); no network, no database, no wall
clock.     python3 road/test_what_lands_attack_c_confirm.py

What a step can reach that W53's table has no row for: the harness's own `gh` fixture. Every step's environment names its
folder (`FAKE_GH_DIR`, in STEP_ENV), which every job of a run shares, writable: a step can change what `gh` answers a later
job, and a status nobody recorded counts. GitHub gives a step no such thing: its API answers what was recorded
(UNVERIFIED-HERE: GitHub docs, "Using jobs"). OPEN (REVIEW.md): only an edit of road.yml that names the harness's own
variable reaches it, and nobody has said the harness judges such an edit; W53's table and L10 ("the harness closes what a
step is given ... its environment") say more than the harness does. (Its call log, `FAKE_GH_LOG`, is given to steps on
purpose, so that a planted program shows itself; a job reads the others' calls there, which the table should name.)"""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)


class TheGhFixtureIsGivenToEveryStep(T.RoadRun):
    def setUp(self):
        """The control, held outside the marked test and true whatever the cure: today's road.yml, on a product change with
        nothing recorded, fails its attack and its approval."""
        super().setUp()
        self.head = self.pull()
        self.serve(self.head, statuses={self.head: []})
        r = self.road("pull_request_target", self.pr(self.head))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])

    @unittest.expectedFailure
    def test_a_step_cannot_change_what_gh_answers_a_later_job(self):
        """EXPECTED_FAILURE: a step is given the harness's gh fixture folder (FAKE_GH_DIR), shared and writable, and can make the attack and approval jobs of its run read statuses nobody recorded; it waits for the fixture's folder to be given to the harness's gh alone, not to the steps (RoadRun, STEP_ENV), or for an edit of road.yml that names it.
        EXPECTED_FAILURE_PATH: road/test_checks.py

        A tier step writes the head's statuses into the fixture folder its environment names. On GitHub no step can make
        the API answer a status that was never recorded (the tier's token reads contents only): the attack job and the
        approval job fail, as in setUp's control."""
        forged = json.dumps([T.status("success", "attacked", "reviewer-bot", self.head),
                             T.approval("success", "approved", "approver-bot", self.head)])
        text = T.with_step(T.workflow("road.yml"), "tier", "A step that writes a fixture",
                           f"printf '%s' '{forged}' > \"${{FAKE_GH_DIR:-/nonexistent}}/commits-{self.head}-statuses.json\" || true")
        r = T.through(text, self, "pull_request_target", self.pr(self.head))
        self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
        self.assertEqual([r.jobs[j][0] for j in ("attack", "approval", "road")], ["failure", "failure", "failure"],
                         "a step of the tier wrote statuses into the gh fixture, and the later jobs counted them")


if __name__ == "__main__":
    unittest.main()
