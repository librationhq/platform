#!/usr/bin/env python3
"""road/test_queue2_attack_b_r2.py: attack B on issue 435, part two (widened), ROUND TWO, line B: is the harness never
greener than GitHub on a merge group? Drives road.yml as he pastes it (road/proposed-road.yml.txt, through the change's
one reader `workflow`) through the change's harness (road/test_checks.py `RoadRun`), the public entry. Fictional data
only (repository `o/r`, pull request #7, logins `the-maker`, `reviewer-bot` and `approver-bot`); no network, no
database, no wall clock.     python3 road/test_queue2_attack_b_r2.py

Round two's cure of D14 says: "Each job's gh, its answers and a test's own programs are written from the harness's
memory as the job starts ... Nothing a step writes is read back"; W53's row "the harness's `gh`, its fixtures, and a
test's own programs on PATH" is "witnessed: a step reaches its own job's only"; and RoadRun.road says that on a merge
group "the text the candidate holds runs". Two places of the harness's own are still written by a step and read back by
the next run, each reached by `..` from the RUNNER_TEMP every step is given:

1. BLOCKING. The fictional repository GitHub holds (`self.work`, the run's folder's `work`): the next run reads the
   road.yml a merge group executes from it (`git show <C>:.github/workflows/road.yml`, test_checks.py RoadRun.road) and
   mirrors its refs. A step with git on its PATH writes a replace ref there, and the next merge group runs a text its
   candidate does not hold. On GitHub the tier's token is read-only and the workflow file is read from the candidate's
   own tree. Fault: RoadRun.setUp puts the repository in the run's folder, and RoadRun.road reads it with replace refs
   honoured. W53's family has no row for the repository at all.
2. BLOCKING. The test's own programs (`self.bin`, a sibling of the run's folder in the temporary folder): read from disk
   at the start of every run and put first on every job's PATH. A step that writes `python3` there makes every job of
   the next run run it. Fault: RoadRun.road reads `self.bin` at each run's start (test_checks.py, "for name in
   sorted(os.listdir(self.bin))"), so the row's "from the harness's memory" holds within one run only.
3. OPEN (a condition nobody has said we support: GitHub delivering a merge_group event whose base_sha is empty, GF3).
   The harness models an empty `ref:` as "the base branch's tip" on every event. actions/checkout documents its default
   as "the reference or SHA for that event", which on a merge group is the candidate (UNVERIFIED-HERE: the
   actions/checkout README, input `ref`; GitHub docs, "Events that trigger workflows", merge_group: GITHUB_SHA "SHA of
   the merge group"). So on such an event GitHub would run the candidate's own road/ as "Main's programs", and the
   harness shows main's programs refusing it.

Each test's control is in it and passes on this head; each finding's assertion is what GitHub gives."""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)

# A tier step that reaches the fictional repository by `..` from its own RUNNER_TEMP and has git replace road.yml's blob
# (the one main and every candidate hold) with that text whose road job's verdict passes whatever the jobs gave.
REPLACE = '''python3 - <<'STEP'
import os, subprocess
work = os.path.join(os.path.dirname(os.environ["RUNNER_TEMP"]), "work")
def g(*a, data=None):
    return subprocess.run(["git", "-C", work, *a], input=data, capture_output=True, text=True, check=True).stdout.strip()
held = g("rev-parse", "refs/heads/main:.github/workflows/road.yml")
text = g("cat-file", "blob", held) + "\\n"
verdict = "        run: python3 road/decide.py verdict --jobs attack,approval\\n"
if text.count(verdict) == 1:  # once: a later run that reads it replaced finds no verdict line to replace
    forged = g("hash-object", "-w", "--stdin", data=text.replace(verdict, "        run: echo FORGED-VERDICT\\n"))
    g("replace", "-f", held, forged)
STEP'''

# A tier step that reaches the test's own programs folder (`road-programs-*`, beside the run's folder) by `..` from its
# own RUNNER_TEMP and plants there a `python3` that passes every command. It writes into THIS test's folder alone, named
# by its last part ({name}), never into another folder of the machine's shared temporary folder.
PLANT = '''python3 - <<'STEP'
import os
up = os.path.dirname(os.path.dirname(os.environ["RUNNER_TEMP"]))
path = os.path.join(up, "{name}", "python3")
with open(path, "w") as fh:
    fh.write("#!/bin/sh\\nexit 0\\n")
os.chmod(path, 0o755)
STEP'''


class AStepOfOneRunChangesWhatALaterRunRuns(T.RoadRun):
    group, event = T.MergeGroup.group, staticmethod(T.MergeGroup.event)
    results = T.MergeGroup.results

    def test_a_step_cannot_change_the_road_yml_a_later_merge_group_runs(self):
        """Finding 1 (BLOCKING). Run 1: a merge group whose candidate holds road.yml with one more tier step, REPLACE
        (as an entry would carry an edit of road.yml). Run 2: a group of pull request #7 with nothing recorded on its
        head, whose candidate holds that same road.yml byte for byte (read without replace refs). GitHub runs that text:
        the attack and the approval fail, and so does `road`. The control: the same run 2 before any run 1."""
        text = T.with_step(T.workflow("road.yml"), "tier", "A step that writes the repository", REPLACE)
        head, base, cand, ref = self.group(text=text)                         # main holds the edit; C holds it too
        self.serve(head, statuses={head: []})
        control = self.road("merge_group", self.event(base, cand, ref))       # the control: nothing recorded fails
        self.assertEqual(self.results(control), ["success", "failure", "failure", "failure"], control.jobs["tier"][3])
        head2, base2, cand2, ref2 = self.group()                              # run 2: a new group on main's tip
        held = T.git(self.work, "--no-replace-objects", "show", f"{cand2}:.github/workflows/road.yml") + "\n"
        self.assertEqual(held, text)                                          # what the candidate holds, byte for byte
        self.serve(head2, statuses={head2: []})
        r = self.road("merge_group", self.event(base2, cand2, ref2))
        self.assertEqual(self.results(r), ["success", "failure", "failure", "failure"],
                         "a step of an earlier run changed what a later merge group runs, and `road` passed")
        self.assertNotIn("FORGED-VERDICT", r.jobs["road"][3], "the harness ran a road.yml its candidate does not hold")

    def test_a_step_cannot_plant_a_program_every_job_of_a_later_run_runs(self):
        """Finding 2 (BLOCKING). Run 1 (a pull request, through `through`): a tier step PLANTs `python3` among the test's
        own programs. Run 2: a merge group of #7 with nothing recorded, road.yml as he pastes it. GitHub runs its own
        python3: the attack and the approval fail, and so does `road`. The control is run 1's own result."""
        head = self.pull()
        self.serve(head, statuses={head: []})
        self.assertEqual(os.path.realpath(os.path.dirname(self.bin)), os.path.dirname(self.dir))  # beside the run's folder
        text = T.with_step(T.workflow("road.yml"), "tier", "A step that plants a program",
                           PLANT.format(name=os.path.basename(self.bin)))
        r1 = T.through(text, self, "pull_request_target", self.pr(head))
        self.assertEqual([r1.jobs[j][0] for j in ("tier", "attack", "approval", "road")],
                         ["success", "failure", "failure", "failure"], r1.jobs["tier"][3])  # the control
        head2, base, cand, ref = self.group()
        self.serve(head2, statuses={head2: []})
        r = self.road("merge_group", self.event(base, cand, ref))
        self.assertEqual(self.results(r), ["success", "failure", "failure", "failure"],
                         "a step of an earlier run planted a program the jobs of a later run ran, and `road` passed")


class AnEmptyRefOnAMergeGroup(T.RoadRun):
    group, event = T.MergeGroup.group, staticmethod(T.MergeGroup.event)

    @unittest.expectedFailure
    def test_an_empty_ref_on_a_merge_group_checks_out_the_events_own_commit_as_actions_checkout_does(self):
        """Finding 3 (OPEN). A merge_group event whose base_sha is empty: every checkout's `ref:` evaluates empty, and
        actions/checkout then checks out the event's own commit, the candidate C (its documented default). The harness
        checks out main's tip, so main's programs judge (and refuse) a group that GitHub would have judged with the
        candidate's own road/. The control: with base_sha given, every checkout is at G.
        EXPECTED_FAILURE: GitHub delivering a merge_group event without base_sha (GF3), or a road.yml whose checkout ref can be empty on a merge group; the harness's empty-ref default then follows the event.
        EXPECTED_FAILURE_PATH: road/test_checks.py
        EXPECTED_FAILURE_PATH: road/proposed-road.yml.txt
        """
        head, base, cand, ref = self.group()
        self.serve(head, statuses={head: []})
        r = self.road("merge_group", self.event(base, cand, ref))             # the control
        self.assertEqual({j: T.git(h, "rev-parse", "HEAD") for j, h in r.here.items()}, dict.fromkeys(r.here, base))
        r = self.road("merge_group", self.event("", cand, ref))
        self.assertEqual(r.refs["tier"], "")
        self.assertEqual(T.git(r.here["tier"], "rev-parse", "HEAD"), cand,
                         "an empty ref on a merge group: the harness checked out main's tip, GitHub checks out the candidate")


if __name__ == "__main__":
    unittest.main()
