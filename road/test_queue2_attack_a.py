#!/usr/bin/env python3
"""road/test_queue2_attack_a.py: line A's attack on issue 435, part two, widened (the binding, `decide.py group`, and the
harness's cure D14). Drives `python3 road/decide.py group` as road.yml's tier job runs it (road/test_queue_chain.py
`Chain`: a checkout of the group's base, main's tip fetched, a fictional `file://` origin whose queue branches are
GitHub's), and road.yml's own steps through the harness (road/test_checks.py `RoadRun`). Fictional data only (repository
`o/r`, pull requests #5 to #7, logins such as `the-maker`, `reviewer-bot` and `approver-bot`, emails at example.edu); no
network, no database, no wall clock.     python3 road/test_queue2_attack_a.py

Two findings, each a test that fails on the head it judges (3ca60a2d):

1. AWorkflowAheadTheMapGivesTheFounder: the binding's D3 refuses an entry ahead only when main's map classes one of its
   paths WALL-RULE, WALL-CHECKS or WALL-LAW (road/decide.py ROAD, `_road_changed`). road/tier.py `measure` gives a path
   that a founder's glob also matches the class WALL-FOUNDER, and the map's founder globs match anywhere (`**DOSSIER**`,
   `**/.env*`): `.github/workflows/dossier.yml` and `.github/workflows/.env.yml` are workflow files, which the map walls
   as WALL-RULE (`.github/workflows/**`) and which GitHub runs on a group built on them, yet they are classed
   WALL-FOUNDER, so a group built on an unlanded entry that adds one passes the binding, while the same entry adding
   `.github/workflows/x.yml` is refused (the maker's own row). Main's road then passes the group whose own workflows are
   not main's.
2. TheGhFixtureIsStillWithinReach: D14 took the fixture folder's name out of every step's environment, but the folder is
   still shared and writable, beside the call log every step is given (FAKE_GH_LOG), and written in the text of the `gh`
   first on every step's PATH. A tier step that finds it either way writes a head's statuses into it, and the attack and
   approval jobs of the same run count statuses nobody recorded: what line C's confirm module waited for (its mark was
   lifted at 7d05c2ba) still happens, by another road."""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)
import test_queue_chain as QC  # noqa: E402  (the binding's fixtures, run as the tier job runs it)

AHEAD = ("Refused: pull request #7's group is built on an entry ahead of it in the queue that has not landed and changes "
         "the road (`{c}`: ")


class AWorkflowAheadTheMapGivesTheFounder(QC.Chain):
    WORKFLOWS = (".github/workflows/dossier.yml", ".github/workflows/.env.yml")

    def test_a_group_built_on_an_entry_ahead_that_adds_such_a_workflow_is_refused(self):
        """As the maker's row for `.github/workflows/x.yml`: at the near link and at the far link of a depth-2 chain, the
        group of #7 is refused with the ahead-changes-the-road line naming the entry, exit 1, and no head or author is
        written. (How the line names a path the map gives the founder is the cure's: only its start is held here.)"""
        head, m = self.head(), self.m0
        for path in (".github/workflows/x.yml",) + self.WORKFLOWS:          # the first is the maker's control
            for at in ("near", "far"):
                with self.subTest(path, at=at):
                    other, files = {"docs/z.md": at + "\n"}, {path: "name: road\non: merge_group\n"}
                    a1 = self.ahead(m, files if at == "far" else other, 5)
                    a2 = self.ahead(a1, other if at == "far" else files, 6)
                    cand = self.squash(a2, head)
                    r = self.bind(a2, cand, self.record(head))
                    culprit = a1 if at == "far" else a2
                    self.assertEqual((r.code, r.out, len(r.lines)), (1, {}, 1), "\n".join(r.lines) + r.err)
                    self.assertTrue(r.lines[0].startswith(AHEAD.format(c=culprit)), r.lines[0])


FORGE = {  # a tier step that writes the head's statuses into the harness's fixture folder, found without FAKE_GH_DIR
    "beside the call log": "printf '%s' '{forged}' > \"${{FAKE_GH_LOG%/*}}/served/commits-{head}-statuses.json\" || true",
    "in the text of gh": ("d=$(python3 -c 'import re, shutil; print(__import__(\"ast\").literal_eval(re.search(r\"^SERVED = (.*)$\", "
                          "open(shutil.which(\"gh\")).read(), re.M).group(1)))') || true\n"
                          "printf '%s' '{forged}' > \"$d/commits-{head}-statuses.json\" || true"),
}


class TheGhFixtureIsStillWithinReach(T.RoadRun):
    def setUp(self):
        """The control, as line C's confirm module holds it: today's road.yml, on a product change with nothing
        recorded, fails its attack and its approval."""
        super().setUp()
        self.head = self.pull()
        self.serve(self.head, statuses={self.head: []})
        r = self.road("pull_request_target", self.pr(self.head))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])

    def test_a_step_that_finds_the_fixture_cannot_change_what_gh_answers_a_later_job(self):
        """On GitHub no step can make the API answer a status that was never recorded: the attack job and the approval job
        fail, as in setUp's control, whichever way the step looks for the folder."""
        forged = json.dumps([T.status("success", "attacked", "reviewer-bot", self.head),
                             T.approval("success", "approved", "approver-bot", self.head)])
        for way, script in FORGE.items():
            with self.subTest(way):
                self.serve(self.head, statuses={self.head: []})                 # the record, as recorded, again
                text = T.with_step(T.workflow("road.yml"), "tier", "A step that writes a fixture",
                                   script.format(forged=forged, head=self.head))
                r = T.through(text, self, "pull_request_target", self.pr(self.head))
                self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
                self.assertEqual([r.jobs[j][0] for j in ("attack", "approval", "road")], ["failure", "failure", "failure"],
                                 f"a tier step found the gh fixture {way}, wrote statuses into it, and the later jobs "
                                 "counted them")


if __name__ == "__main__":
    unittest.main()
