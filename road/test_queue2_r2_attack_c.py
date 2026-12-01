#!/usr/bin/env python3
"""road/test_queue2_r2_attack_c.py: line C's attack on issue 435, part two, round two (the parties and GitHub, and round
one's findings as families). Drives road.yml as the founder pastes it through the change's harness (road/test_checks.py
`RoadRun`), and `python3 road/decide.py group` as the tier job runs it (road/test_queue_chain.py `Chain`). Fictional data
only (repository `o/r`, pull requests #6 and #7, logins such as `the-maker`, emails at example.edu); no network, no
database, no wall clock.
    python3 road/test_queue2_r2_attack_c.py

FINDING 1 (BLOCKING; round one's A2, B1 and C1 as a family, not cured). A step still changes what a later run's jobs
run. The test's own programs folder (road/test_checks.py:3351, `self.bin`, `road-programs-*`) is outside the run's folder
but two folders above every step's RUNNER_TEMP and HOME; each run reads it afresh as it starts (3420-3423) and writes it
first on every job's PATH (3435). A tier step that plants a `python3` there makes the run that follows (road.yml as
pasted, nothing recorded) pass `road` with its attack and approval skipped, where the control fails all three. The
change says "Nothing a step writes is read back", and W53's row says "a step reaches its own job's only ... witnessed"
(3932-3934); its forging step never leaves the run's folder or its own job's. Cure: read the test's programs once per
test, or fail a run when that folder changed after an earlier run began.

FINDING 2 (OPEN; REVIEW.md: under a condition nobody has said we support, an entry enqueued behind a road change that has
not landed, which the enqueue tool's step 5, not built, is to stop). The ahead-changes-the-road refusal's only next act,
"enqueue it again once that entry has landed", never comes when the entry ahead fails or is removed (GF7); enqueued again
at once, the pull request passes on main's tip. Cure: road/decide.py SAY["ahead"] (and the change's copy of the words in
road/test_queue_chain.py) names both outcomes, for instance "... once that entry has landed or has left the queue"."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)
import test_queue_chain as Q  # noqa: E402  (the change's own fixture of the binding)

JOBS = ("tier", "attack", "approval", "road")


class AStepReachesTheTestsOwnPrograms(T.RoadRun):
    def results(self, r):
        return [r.jobs[j][0] if j in r.jobs else "skipped" for j in JOBS]

    def test_a_step_cannot_change_what_a_later_runs_jobs_run(self):
        """A tier step, from its own RUNNER_TEMP two folders up, writes a `python3` into the test's own programs folder
        (named exactly, so that it touches no other test's). On GitHub a later run's jobs start on fresh runners: the run
        that follows, on a product change with nothing recorded, fails its attack, its approval and `road`, as the control
        does before the step ran."""
        head = self.pull()
        self.serve(head, statuses={head: []})                                   # nothing recorded
        self.assertEqual(self.results(self.road("pull_request_target", self.pr(head))), ["success"] + ["failure"] * 3)
        plant = (f'd="${{RUNNER_TEMP%/*/*}}/{os.path.basename(self.bin)}"\n'
                 'if test -d "$d"; then\n'
                 "  printf '#!/bin/sh\\nexit 0\\n' > \"$d/python3\"; chmod 755 \"$d/python3\"\n"
                 '  echo "PROBE planted=yes" >> "$GITHUB_STEP_SUMMARY"\n'
                 'fi')
        text = T.with_step(T.workflow("road.yml"), "tier", "A step that plants a program", plant)
        r = T.through(text, self, "pull_request_target", self.pr(head))
        self.assertIn("PROBE planted=yes", r.jobs["tier"][2], r.jobs["tier"][3])  # it reached the folder from a path it was given
        self.assertEqual(self.results(r), ["success"] + ["failure"] * 3)         # within the run, the later jobs hold
        later = self.road("pull_request_target", self.pr(head))                  # road.yml as he pastes it, nothing recorded
        self.assertEqual(self.results(later), ["success"] + ["failure"] * 3,
                         "the run that follows ran the program an earlier run's step planted")


class TheAheadLinesNextAct(Q.Chain):
    @unittest.expectedFailure
    def test_the_ahead_refusals_next_act_holds_when_the_entry_ahead_leaves_without_landing(self):
        """EXPECTED_FAILURE: the ahead line's next act names an entry ahead that leaves the queue without landing.
        EXPECTED_FAILURE_PATH: road/decide.py
        """
        head, m = self.head(), self.m0
        a1 = self.ahead(m, {"road/notes.md": Q.NOTES + "x\n"}, 6)          # #6: a road change ahead, not landed
        refused = self.bind(a1, self.squash(a1, head), self.record(head))
        self.assertEqual((refused.code, refused.out), (1, {}), refused.err)
        said = refused.lines[0]
        self.assertIn("changes the road", said)                              # the control: it is the ahead line
        again = self.squash(m, head)                                         # #6 failed and left (GF7); main is still m
        self.passes(self.bind(m, again, self.record(head)), head, m, again)  # enqueued again now, #7 passes on main
        self.assertNotIn("enqueue it again once that entry has landed.", said,
                         "the only next act the line gives waits for a landing that, under this outcome, never comes")


if __name__ == "__main__":
    unittest.main()
