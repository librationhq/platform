#!/usr/bin/env python3
"""road/test_queue2_r3_attack_a.py: line A's attack on issue 435, part two, round three (the binding and rule 1 on a
group). Drives `python3 road/decide.py group` as road.yml's tier job runs it (road/test_queue_chain.py `Chain`: a
checkout of the group's base, main's tip fetched, a fictional `file://` origin whose queue branches are GitHub's).
Fictional data only (repository `o/r`, pull request #7, the login `the-maker`, emails at example.edu); no network, no
database, no wall clock.     python3 road/test_queue2_r3_attack_a.py

FINDING 1 (OPEN; REVIEW.md: under a condition nobody has said we support, a re-run of the `road` run of a merge group
that has already landed: the agents may not re-run a job, and the rehearsal re-runs only a discarded group, R35). After
the group lands, GitHub's record of the pull request is closed and merged. The binding reads `state` alone (road/decide.py
`bind`, B2: `pull.get("state") != "open"` gives SAY["closed"]), so the re-run tells the person "The queue has dropped it.
If it was closed, reopen it; ... then enqueue it again, only if it should land into main": the change has landed, and a
merged pull request cannot be reopened. Cure: a record whose `merged` is true gets a line of its own that says it landed
and that a re-run judges nothing (road/decide.py SAY and `bind`; the change's copy of the words in road/test_queue_chain.py)."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_queue_chain as Q  # noqa: E402  (the change's own fixture of the binding)


class AReRunAfterTheGroupLanded(Q.Chain):
    @unittest.expectedFailure
    def test_a_rerun_after_the_group_landed_is_not_told_that_the_queue_dropped_it(self):
        """The group passes and lands (main's tip is the candidate; GitHub's record is closed and merged); its `road` run is
        run again. The refusal is fine, and nothing is written; its words must not say that the queue dropped a pull
        request that landed, nor ask for it to be reopened. The control: the same record closed WITHOUT merging gets the
        closed line, whose words are then true.
        EXPECTED_FAILURE: a re-run of a landed merge group's `road` run (GitHub's record then says merged); the record's line then names a merged pull request as landed.
        EXPECTED_FAILURE_PATH: road/decide.py
        """
        head = self.head()
        cand = self.squash(self.m0, head)
        self.passes(self.bind(self.m0, cand, self.record(head)), head, self.m0, cand)   # the group passes ...
        self.main_at(cand)                                                             # ... and lands
        dropped = self.bind(self.m0, cand, self.record(head, state="closed", merged=False))
        self.assertEqual((dropped.code, dropped.lines, dropped.out), (1, [Q.SAID["closed"].format(n=Q.N)], {}))  # the control
        r = self.bind(self.m0, cand, self.record(head, state="closed", merged=True))   # GitHub's record after the landing
        self.assertEqual((r.code, r.out, len(r.lines)), (1, {}, 1), r.err)
        for untrue in ("The queue has dropped it", "reopen it"):
            self.assertNotIn(untrue, r.lines[0], "a re-run after the group landed is told something untrue of a landed change")
        self.main_at(self.m0)


if __name__ == "__main__":
    unittest.main()
