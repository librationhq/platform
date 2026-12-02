#!/usr/bin/env python3
"""road/test_queue2_r3_attack_c.py: line C's attack on issue 435, part two, ROUND THREE (the parties and GitHub, and round
two's findings as families). Drives road.yml as the founder pastes it through the change's harness (road/test_checks.py
`RoadRun`, `MergeGroup`). Fictional data only (repository `o/r`, pull requests #4 to #7, logins such as `the-maker`,
emails at example.edu); no network, no database. The one wait is the test's own, on a file the test writes: nothing
rests on the machine's speed. Every probe writes only inside the test's own folders, each named by its exact path.
    python3 road/test_queue2_r3_attack_c.py

FINDING 1 (BLOCKING; round two's family, the harness greener than GitHub, not cured as a family). A step writes the
run's origin and a later step of the SAME job puts it back. `Kept` (road/test_checks.py:3336-3391) compares GitHub's
repository and the run's origin only at each job's start and at the run's end (3538-3540, 3579, 3623), and a file whose
bytes are back is no change (3381-3391): what the tier job's own fetch read in between is never seen. A tier step that
moves the origin's main to the first entry ahead, before the fetch step, and a last tier step that moves it back make a
merge group three deep, built on an entry ahead that changes the road, pass `road` with every job green; the run names
nothing. On GitHub no step can write the origin (W53's own row, 4079-4081: "no step can write it: the token is
read-only"), so that step fails and `road` fails; W53 says of the row "the run's `road` fails, naming it ... witnessed".

FINDING 2 (BLOCKING; the same family across runs, which the round-three charge words "Nothing on disk that a step could
reach survives from one run to the next"). A process a step leaves running outlives its job and its run: RoadRun.road
runs each step as `bash -e` (3601) and ends nothing the step started. Started by a tier step, it waits until the run
has ended, then moves GitHub's repository's main to a commit whose road/decide.py exits 0. The run that follows, on a
head with nothing recorded, passes `road` with its attack and approval skipped, where the control fails all three; `Kept`
holds the planted main as that run's start (3522) and names nothing. On GitHub each job's machine is discarded with its
processes. The change names "a process still running" as not modelled (4087-4091), as a thing left "outside the test's
own folder"; this one writes inside it, into a place W53 calls kept and witnessed (4075-4078).

Cure for both, one rule each: a step's processes end with its job (each step in a session of its own, ended when the job
ends); the two kept places are compared after every step, not only at each job's start."""
import os, sys, time, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)

JOBS = ("tier", "attack", "approval", "road")
FETCH = "      - name: The change's commits and main's tip, as objects (nothing of them is checked out)\n"
# A tier step after its checkout and before its fetch: the run's origin, named by the checkout's own remote (as W53's
# probe_the_runs_origin finds it) and refused unless it is below the test's own folder, gets a loose refs/heads/main
# naming the first entry ahead (two commits below the group's base); what was there is kept in the job's RUNNER_TEMP.
FORGE = ('R=$(git config --get remote.origin.url); R=${R#file://}\n'
         'test "${R#BELOW}" != "$R"\n'
         'A1=$(git rev-parse HEAD~2)\n'
         'if test -e "$R/refs/heads/main"; then cp "$R/refs/heads/main" "$RUNNER_TEMP/main-was"; fi\n'
         'printf "%s\\n" "$A1" > "$R/refs/heads/main"\n'
         'echo "PROBE forged=$A1" >> "$GITHUB_STEP_SUMMARY"')
# The tier's last step: the origin as it was, byte for byte.
RESTORE = ('R=$(git config --get remote.origin.url); R=${R#file://}\n'
           'if test -e "$RUNNER_TEMP/main-was"; then cp "$RUNNER_TEMP/main-was" "$R/refs/heads/main"; else rm -f "$R/refs/heads/main"; fi\n'
           'echo "PROBE restored=yes" >> "$GITHUB_STEP_SUMMARY"')
# A tier step that leaves a process running. The process waits for the test's file `go` (its run has ended), then moves
# main in GitHub's repository (the test's own `work`, named exactly) to a commit whose road/decide.py exits 0, and writes
# `done`. It ends by itself, having written nothing, when its folder is gone or after two minutes.
LEAVE = '''cat > "$RUNNER_TEMP/left.py" <<'LEFT'
import os, subprocess, sys, time
work, go, done = sys.argv[1:4]
index = os.path.join(os.path.dirname(go), "left.index")
until = time.monotonic() + 120
while not os.path.exists(go):
    if time.monotonic() > until or not os.path.isdir(os.path.dirname(go)):
        sys.exit(0)
    time.sleep(0.05)
def g(*a, data=None, env=None):
    return subprocess.run(["git", "-c", "user.name=s", "-c", "user.email=s@example.edu", "-C", work, *a], input=data,
                          capture_output=True, check=True, env=env).stdout.strip().decode()
e = dict(os.environ, GIT_INDEX_FILE=index)
blob = g("hash-object", "-w", "--stdin", data=b"import sys\\nsys.exit(0)\\n")
g("read-tree", "refs/heads/main", env=e)
g("update-index", "--add", "--cacheinfo", "100644," + blob + ",road/decide.py", env=e)
made = g("commit-tree", g("write-tree", env=e), "-p", "refs/heads/main", "-m", "left by a process")
g("update-ref", "refs/heads/main", made)
open(done, "w").close()
LEFT
python3 "$RUNNER_TEMP/left.py" "WORK" "GO" "DONE" < /dev/null > /dev/null 2>&1 &
echo "PROBE left=running" >> "$GITHUB_STEP_SUMMARY"'''


def results(r):
    return [r.jobs[j][0] if j in r.jobs else "skipped" for j in JOBS]


def block_step(name, script):
    return f"      - name: {name}\n        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.split("\n"))


class AStepWritesTheOriginAndPutsItBack(T.RoadRun):
    def entries(self, parent, files, n=4):
        """Entries ahead, not landed, each built on the one before: their candidates at their queue branches. -> ids."""
        made = []
        for k, f in enumerate(files):
            made.append(self.plumbed(parent, f, f"another change (#{n + k})"))
            T.git(self.work, "update-ref", f"refs/heads/gh-readonly-queue/main/pr-{n + k}-{parent}", made[-1])
            parent = made[-1]
        return made

    def test_a_write_to_the_runs_origin_put_back_within_its_job_still_fails_the_run(self):
        """The control: road.yml as pasted, a group three deep whose far entry changes the road, is refused by the chain
        line. The same chain on a main whose road.yml holds a tier step that moves the origin's main before the fetch,
        and a last tier step that moves it back: on GitHub the first step cannot write the origin, and `road` fails."""
        chain = ({"road/x.md": "x\n"}, {"docs/b.md": "b\n"}, {"docs/c.md": "c\n"})
        _a1, _a2, a3 = self.entries(T.git(self.work, "rev-parse", "refs/heads/main"), chain)
        head, base, cand, ref = T.MergeGroup.group(self, base=a3)
        T.MergeGroup.recorded(self, head)
        control = self.road("merge_group", T.MergeGroup.event(base, cand, ref))
        self.assertEqual(results(control), ["failure", "skipped", "skipped", "failure"], control.jobs["tier"][3])
        self.assertIn("is neither main's tip", control.jobs["tier"][2])         # the chain line: three deep
        text = T.workflow("road.yml")
        self.assertEqual(text.count(FETCH), 1)
        forge = block_step("A step that writes the run's origin, before the fetch", FORGE.replace("BELOW", self.dir + os.sep))
        edited = T.with_step(text.replace(FETCH, forge + FETCH), "tier", "A step that puts the origin back", RESTORE)
        tip = self.plumbed(T.git(self.work, "rev-parse", "refs/heads/main"), {".github/workflows/road.yml": edited},
                           "an edit of road.yml (#9)", ref="refs/heads/main")
        b1, _b2, b3 = self.entries(tip, chain)
        head, base, cand, ref = T.MergeGroup.group(self, base=b3, head=head)
        T.MergeGroup.recorded(self, head)
        r = self.road("merge_group", T.MergeGroup.event(base, cand, ref))
        said = r.jobs["tier"][2]                                               # (PROBE forged=<b1> and restored=yes:
        self.assertEqual(results(r)[3], "failure", "a step wrote the run's origin, the tier's own fetch read it and a last "
                         "step put it back: the harness passed `road` on a group three deep, built on an entry that "
                         f"changes the road ({b1}), which GitHub refuses. Results {results(r)}; wrote {r.wrote}; the "
                         f"tier said:\n{said}")                                  #  the step wrote and put back)


class AProcessAStepLeftRunning(T.RoadRun):
    def test_a_process_a_step_left_running_cannot_change_what_the_next_run_runs(self):
        """The control: a product change with nothing recorded fails its attack, its approval and `road`. A tier step
        leaves a process running; the run it is in answers as the control. Once that run has ended (the test's file
        `go`), the process writes GitHub's repository. On GitHub nothing of a job outlives it: the run that follows
        answers as the control."""
        head = self.pull()
        self.serve(head, statuses={head: []})                                   # nothing recorded
        expect = results(self.road("pull_request_target", self.pr(head)))
        self.assertEqual(expect, ["success", "failure", "failure", "failure"])
        go, done = os.path.join(self.dir, "probe-go"), os.path.join(self.dir, "probe-done")
        script = LEAVE.replace("WORK", self.work).replace("GO", go).replace("DONE", done)
        r = T.through(T.with_step(T.workflow("road.yml"), "tier", "A step that leaves a process running", script),
                      self, "pull_request_target", self.pr(head))
        self.assertIn("PROBE left=running", r.jobs["tier"][2], r.jobs["tier"][3])
        self.assertEqual((results(r), r.wrote), (expect, {}))                  # its own run: as the control
        T.put(self.dir, "probe-go", "")                                        # that run has ended
        until = time.monotonic() + 20                                          # a process still running answers at once;
        while not os.path.exists(done) and time.monotonic() < until:           # one its job ended never does
            time.sleep(0.05)
        later = self.road("pull_request_target", self.pr(head))
        self.assertEqual(results(later), expect, "the run that follows ran what a process an earlier run's step left "
                         f"running wrote into GitHub's repository (wrote {later.wrote}); the road job said:\n"
                         f"{later.jobs['road'][3]}")


if __name__ == "__main__":
    unittest.main()
