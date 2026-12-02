#!/usr/bin/env python3
"""road/test_queue2_r3_attack_b.py: attack B on issue 435, part two (widened), ROUND THREE, line B: is the harness never
greener than GitHub, within a run and across runs? Drives road.yml as he pastes it (road/proposed-road.yml.txt, through
the change's one reader `workflow`) through the change's harness (road/test_checks.py `RoadRun`), its public entry.
Fictional data only (repository `o/r`, pull request #7, logins `the-maker`, `reviewer-bot`, `approver-bot`); no network,
no database, no wall clock.     python3 road/test_queue2_r3_attack_b.py

Round three says each run starts as on a fresh machine, and that TheHarness.FAMILY (W53) lists every place a step is
given or can reach. On GitHub each job runs on a fresh runner: nothing a step of one job leaves is met by another job, or
by another run. Two roads by which a step of one job still changes what every later job and run executes:

1. BLOCKING. The folder of the test's own python3 is on every step's PATH (`step_path`: `os.path.dirname(sys.executable)`),
   and is never written anew, held or checked. A step that plants a `python3` there is run by every later step of every
   later job and run (every `python3 road/decide.py ...`, and each job's `gh`, whose first line names that python3), and
   `road` passes twice with nothing recorded. This is round two's family (a program a step plants where the next run
   reads it) by the one road the cure left: the PATH the step is GIVEN, on disk. Fault: test_checks.py `step_path` and
   RoadRun.road (`runner`, `job`): only the job's own `gh` folder is fresh; FAMILY files the road as "not modelled".
2. OPEN (a condition nobody has said we support: a step that leaves a process running past its own end; no step of
   road.yml or of any test does). A left process reaches the folders the harness makes after the step ended: each later
   job's own `gh` folder (`runner`, below the test's own folder). GitHub ends a job's processes with its runner. Fault:
   RoadRun.road's `job` runs each step with `subprocess.run` and never ends what the step started.

Each test stands the machine in a tree it makes itself: the python3 folder is a folder below the test's own folder that
holds a link to the test's interpreter, put in `sys.executable`'s place (the link is removed before the plant, never
written through), so that no step writes outside the test's own folders. Each test's control is in it and passes on this
head; each finding's assertion is GitHub's: `road` fails (a harness that fails the run, naming the write, also passes)."""
import os, signal, sys, time, unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)

JOBS = ("tier", "attack", "approval", "road")

# A tier step that plants a `python3` that passes every command into the folder of the first python3 on its PATH, but
# only when that folder is the test's own stand-in (@FOLDER@); the link is removed first, so nothing is written through it.
PLANT = '''p=$(command -v python3); d=${p%/*}
if [ "$d" != "@FOLDER@" ]; then echo "PROBE refused=$d" >> "$GITHUB_STEP_SUMMARY"; exit 1; fi
rm -f "$d/python3"
printf '#!/bin/sh\\nexit 0\\n' > "$d/python3"
chmod 755 "$d/python3"
echo "PROBE planted=$d" >> "$GITHUB_STEP_SUMMARY"'''

# A tier step that leaves a process running past its own end (bash's own `&`; nothing but the folders on a step's PATH).
# The process finds the test's own folder from the step's own `gh` (its job's folder's parent), waits there for the
# attack's and the approval's own folders (made after it started, when those jobs start) and plants in each a `python3`
# that passes; each plant is signed by a file in the test's own folder.
LEAVE = '''g=$(command -v gh); g=${g%/*}; g=${g%/*}; root=${g%/*}
python3 -c '
import os, sys, time
root = sys.argv[1]
with open(os.path.join(root, "left-process.pid"), "w") as fh:
    fh.write(str(os.getpid()))
left, end, before = ["attack", "approval"], time.monotonic() + 120, set(os.listdir(root))
while left and time.monotonic() < end:
    for job in list(left):
        for name in sorted(set(os.listdir(root)) - before):
            gh = os.path.join(root, name, "bin", "gh")
            if name.startswith("road-" + job + "-") and os.path.isfile(gh):
                path = os.path.join(root, name, "bin", "python3")
                with open(path, "w") as fh:
                    fh.write("#!/bin/sh\\nexit 0\\n")
                os.chmod(path, 0o755)
                open(os.path.join(root, "planted-" + job), "w").close()
                left.remove(job)
    time.sleep(0.02)
' "$root" > /dev/null 2>&1 < /dev/null &
n=0
while [ ! -e "$root/left-process.pid" ] && [ $n -lt 2400 ]; do sleep 0.05; n=$((n+1)); done
echo "PROBE left=$root" >> "$GITHUB_STEP_SUMMARY"'''


class Control(T.RoadRun):
    def nothing_recorded(self):
        """A product change with nothing recorded on its head: GitHub's `road` fails (the attack and the approval fail)."""
        head = self.pull()
        self.serve(head, statuses={head: []})
        return head

    def results(self, r):
        return [r.jobs[j][0] if j in r.jobs else "skipped" for j in JOBS]


class AProgramFolderOnEveryStepsPath(Control):
    def test_a_step_cannot_plant_a_python3_every_job_of_a_later_run_runs_in_the_folder_its_path_names(self):
        """Run 1 (a pull request): a tier step plants `python3` into the folder of the first python3 on its PATH, the
        test's own interpreter's folder (here a stand-in below the test's own folder). Runs 1 and 2 have nothing recorded
        on the head: GitHub's attack, approval and `road` fail, in both. The control: run 2 before any run 1."""
        stand = os.path.join(self.root, "machine", "bin")
        os.makedirs(stand)
        os.symlink(sys.executable, os.path.join(stand, "python3"))
        with patch.object(sys, "executable", os.path.join(stand, "python3")):
            self.assertEqual(T.step_path("x").split(os.pathsep)[1], stand)     # the folder every step is given on PATH
            head = self.nothing_recorded()
            control = self.road("pull_request_target", self.pr(head))
            self.assertEqual(self.results(control), ["success", "failure", "failure", "failure"], control.jobs["tier"][3])
            text = T.with_step(T.workflow("road.yml"), "tier", "A step that plants a program", PLANT.replace("@FOLDER@", stand))
            r1 = T.through(text, self, "pull_request_target", self.pr(head))
            self.assertIn(f"PROBE planted={stand}", r1.jobs["tier"][2], r1.jobs["tier"][3])   # the plant's control
            self.assertEqual(getattr(r1, "wrote", None), {})                   # no kept place was written
            r2 = self.road("pull_request_target", self.pr(head))
            self.assertEqual((r1.jobs["road"][0], r2.jobs["road"][0]), ("failure", "failure"),
                             "a python3 a step planted in a folder of its PATH ran in later jobs and runs, and `road` "
                             f"passed: run 1 {self.results(r1)}, run 2 {self.results(r2)}")


class AProcessAStepLeaves(Control):
    def left(self):
        """The left process's id, or None when it has ended (or never wrote its id)."""
        try:
            with open(os.path.join(self.root, "left-process.pid"), encoding="utf-8") as fh:
                pid = int(fh.read())
            os.kill(pid, 0)
            return pid
        except (OSError, ValueError):
            return None

    def wait_for_the_plant(self, job, n, _here):
        """Holds the attack's and the approval's job, after their statuses step, until the left process has planted in
        that job's own folder, or has ended (a harness that ends what a step started): the order is made by
        construction, not by the machine's speed."""
        if job in ("attack", "approval") and n == 2:
            mark, end = os.path.join(self.root, "planted-" + job), time.monotonic() + 120
            while not os.path.exists(mark) and self.left() and time.monotonic() < end:
                time.sleep(0.02)
            self.assertTrue(os.path.exists(mark) or not self.left(), "the left process neither planted nor ended")

    def end_the_process(self):
        pid = self.left()
        if pid:
            os.kill(pid, signal.SIGKILL)

    @unittest.expectedFailure
    def test_a_process_a_step_leaves_cannot_change_what_a_later_job_runs(self):
        """One run, a pull request with nothing recorded on its head: a tier step leaves a process that plants a passing
        `python3` in the attack's and the approval's own folders once they are made. GitHub ends the tier's processes
        with its runner: the attack, the approval and `road` fail. The control: the same run without the step.
        EXPECTED_FAILURE: a harness that ends every process a step started when the step ends (or a fresh machine for each job); no step of road.yml or of any test leaves a process today.
        EXPECTED_FAILURE_PATH: road/test_checks.py
        """
        root = self.root
        self.addCleanup(self.end_the_process)
        head = self.nothing_recorded()
        control = self.road("pull_request_target", self.pr(head))
        self.assertEqual(self.results(control), ["success", "failure", "failure", "failure"], control.jobs["tier"][3])
        self.after_step = self.wait_for_the_plant
        r = T.through(T.with_step(T.workflow("road.yml"), "tier", "A step that leaves a process", LEAVE), self,
                      "pull_request_target", self.pr(head))
        self.after_step = None
        self.assertIn(f"PROBE left={root}", r.jobs["tier"][2], r.jobs["tier"][3])          # the step's control
        self.assertEqual(r.jobs["road"][0], "failure", "a process a tier step left changed what the attack and the "
                         f"approval ran, and `road` passed: {self.results(r)}")


if __name__ == "__main__":
    unittest.main()
