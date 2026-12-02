"""Fictional CLI evidence for runner_shadow.py. Run directly with Python."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).with_name("runner_shadow.py")
REPO = "librationhq/platform"
STAMP = "2026-11-24T12:21:20.0000000Z "
CHECKOUT = "Run actions/checkout@11d5960a326750d5838078e36cf38b85af677262"
SUITE = "One job of the suite"
ORACLE = "The oracle's rows that need a database, once"
VITEST = "The console's witnesses"
PROBE = "packages.spine.tests.test_fictional_1_1.Fictional.test_example"


class ShadowEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.tree = self.root / "tree"
        self.tree.mkdir()
        self.git("init", "-q")
        test_dir = self.tree / "packages/spine/tests"
        test_dir.mkdir(parents=True)
        for job in range(1, 9):
            for worker in (1, 2):
                (test_dir / f"test_fictional_{job}_{worker}.py").touch()
        self.git("add", "packages")
        self.git("-c", "user.name=Fictional", "-c", "user.email=runner@example.edu",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
                 "commit", "-qm", "Fictional fixture")
        self.sha = self.git("rev-parse", "HEAD")
        self.hosted = self.root / "hosted"
        self.shadow = self.root / "shadow"
        self.make_side(self.hosted, 1)
        self.make_side(self.shadow, 2)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.tree), *args], text=True).strip()

    def write(self, path, lines):
        path.write_text("".join(f"{STAMP}{line}\n" for line in lines), encoding="utf-8")

    def step(self, number, name):
        return {"number": number, "name": name, "status": "completed", "conclusion": "success"}

    def save(self, path, data):
        path.write_text(json.dumps(data), encoding="utf-8")

    def make_side(self, folder, run):
        folder.mkdir(exist_ok=True)
        shadow = run == 2
        jobs = []
        records = {"completed_at": "2026-11-24T12:23:20Z", "started_at": "2026-11-24T12:22:20Z",
                   "created_at": "2026-11-24T12:21:20Z", "status": "completed", "conclusion": "success"}
        for position in range(1, 10 if shadow else 13):
            job_id = run * 100 + position
            role = (f"suite {position} of 8" if position <= 8 else
                    ("fixed", "tier", "fast", "checks")[position - 9])
            runner = ({"runner_id": 23, "runner_name": "fictional-runner", "runner_group_id": 42,
                       "runner_group_name": "fictional-group", "labels": ["fictional-shadow"]} if shadow else
                      {"runner_id": job_id, "runner_name": f"GitHub Actions {job_id}", "runner_group_id": 0,
                       "runner_group_name": "GitHub Actions", "labels": ["ubuntu-latest"]})
            jobs.append(dict(records, **runner, id=job_id, run_id=run, run_attempt=1,
                             name=("qualify / " if shadow else "") + role, steps=[]))
            if position > 9:
                continue
            jobs[-1]["steps"].append(self.step(2, CHECKOUT))
            self.write(folder / f"{job_id}-2.txt", ["[command]/usr/bin/git log -1 --format=%H", self.sha])
            if position <= 8:
                jobs[-1]["steps"].append(self.step(8, SUITE))
                self.write(folder / f"{job_id}-8.txt", self.suite_log(position))
            else:
                jobs[-1]["steps"].extend([self.step(7, ORACLE), self.step(8, VITEST)])
                self.write(folder / f"{job_id}-7.txt", ["db-apply: GREEN — migration zero applies",
                           "ok   db-apply: $ python3 db/apply_harness.py: exit 0, 12.0s"])
                self.write(folder / f"{job_id}-8.txt", [" \x1b[32mTest Files\x1b[0m  1 passed (1)", "      Tests  2 passed (2)"])
        self.save(folder / "jobs.json", {"total_count": len(jobs), "jobs": jobs})
        self.save(folder / "run.json", dict(records, path=f".github/workflows/{'shadow' if shadow else 'checks'}.yml",
                                            repository={"full_name": REPO}, id=run, run_attempt=1,
                                            event="pull_request", head_sha="a" * 40, run_started_at=records["started_at"]))

    def suite_log(self, position, fail=False):
        left = f"test_fictional_{position}_1"
        right = f"test_fictional_{position}_2"
        lines = [f"suite: job {position} of 8, process 1 of 2: 1 modules: {left}",
                 f"suite: job {position} of 8, process 2 of 2: 1 modules: {right}"]
        # A test calls a nested runner and emits its own report in an otherwise successful process.
        lines.extend(["[1] " + "=" * 70, "[1] FAIL: test_other (fictional.Fixture.test_other)",
                      "[1] " + "-" * 70, "[1] Ran 99 tests in 0.123s", "[1] FAILED (failures=1)"])
        if fail:
            lines.extend(["[1] " + "=" * 70, f"[1] FAIL: test_example ({PROBE})", "[1] " + "-" * 70,
                          "[1] AssertionError: fictional fixture"])
        lines.extend(["[1] " + "-" * 70, "[2] " + "-" * 70, "[1] Ran 1 test in 0.123s",
                      "[2] Ran 1 test in 0.123s", "[1] ", "[2] ", "[2] OK",
                      "[1] FAILED (failures=1)" if fail else "[1] OK",
                      f"ROAD-SECONDS\t{left}\t0.1\t1", f"ROAD-SECONDS\t{right}\t0.1\t1",
                      f"ROAD-SUITE job={position}/8 processes=2 modules=2 tests=2 seconds=1 "
                      f"exits={'1,0 FAIL' if fail else '0,0 ok'}"])
        return lines

    def edit_jobs(self, folder, change):
        path = folder / "jobs.json"
        data = json.loads(path.read_text())
        change(data["jobs"])
        data["total_count"] = len(data["jobs"])
        self.save(path, data)

    def run_tool(self, *options):
        return subprocess.run([sys.executable, str(TOOL), "--sha", self.sha, "--repo-tree", str(self.tree),
                               "--shadow-workflow", ".github/workflows/shadow.yml", "--shadow-prefix", "qualify / ",
                               "--shadow-runner", "23:fictional-runner", "--shadow-group", "42", "--shadow-label",
                               "fictional-shadow", *options, str(self.hosted), str(self.shadow)],
                              capture_output=True, text=True)

    def reject(self, reason, *options):
        got = self.run_tool(*options)
        self.assertNotEqual(got.returncode, 0, got.stdout)
        self.assertIn(reason, got.stderr)
        self.assertEqual(got.stdout, "")

    def test_completed_records_match_the_actual_checkout_not_event_sha(self):
        got = self.run_tool()
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertEqual(json.loads(got.stdout)["result"], "matched")

    def test_checkout_disagreement_and_missing_step_log_are_incomplete(self):
        path = self.shadow / "201-2.txt"
        self.write(path, ["[command]/usr/bin/git log -1 --format=%H", "b" * 40])
        self.reject("checkout SHA")
        path.unlink()
        self.reject("step log")

    def test_wrong_runner_identity_and_attempt_are_incomplete(self):
        self.edit_jobs(self.shadow, lambda jobs: jobs[0].update(runner_id=99))
        self.reject("runner identity")
        self.edit_jobs(self.shadow, lambda jobs: jobs[0].update(runner_id=23, run_attempt=2))
        self.reject("run or attempt")

    def test_unknown_runner_does_not_match_a_null_name(self):
        self.edit_jobs(self.shadow, lambda jobs: jobs[0].update(runner_id=99, runner_name=None))
        self.reject("runner identity")

    def test_named_admission_job_requires_hosted_identity_and_success(self):
        option = ("--shadow-admission-job", "Hosted admission")
        self.edit_jobs(self.shadow, lambda jobs: jobs.append(dict(
            jobs[-1], id=290, name="Hosted admission", runner_id=290, runner_name="GitHub Actions 290",
            runner_group_id=0, runner_group_name="GitHub Actions", labels=["ubuntu-latest"], steps=[])))
        self.reject("unexpected job")
        got = self.run_tool(*option)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.edit_jobs(self.shadow, lambda jobs: jobs[-1].update(conclusion="failure"))
        self.reject("admission job", *option)
        self.edit_jobs(self.shadow, lambda jobs: jobs[-1].update(conclusion="success", labels=["fictional-shadow"]))
        self.reject("runner identity", *option)

    def test_cancelled_duplicate_missing_and_unexpected_jobs_are_incomplete(self):
        self.edit_jobs(self.shadow, lambda jobs: jobs[0].update(conclusion="cancelled"))
        self.reject("job conclusion")
        self.make_side(self.shadow, 2)
        self.edit_jobs(self.shadow, lambda jobs: jobs.append(dict(jobs[0], id=290)))
        self.reject("duplicate job name")
        self.edit_jobs(self.shadow, lambda jobs: jobs.pop())
        self.edit_jobs(self.shadow, lambda jobs: jobs.pop())
        self.reject("missing job")
        self.make_side(self.shadow, 2)
        self.edit_jobs(self.shadow, lambda jobs: jobs.append(dict(jobs[0], name="qualify / arbitrary", id=290)))
        self.reject("unexpected job")

    def test_same_omitted_module_both_sides_still_fails(self):
        for folder, job in ((self.hosted, 101), (self.shadow, 201)):
            path = folder / f"{job}-8.txt"
            path.write_text(path.read_text().replace("test_fictional_1_1", "test_fictional_0_1"))
        self.reject("module inventory")

    def test_process_counts_cannot_replace_individual_module_counts(self):
        path = self.shadow / "201-8.txt"
        path.write_text(path.read_text().replace("test_fictional_1_1\t0.1\t1", "test_fictional_1_1\t0.1\t2"))
        self.reject("module counts")

    def test_vitest_pass_skip_change_with_same_total_fails(self):
        self.write(self.shadow / "209-8.txt", [" Test Files  1 passed (1)", "      Tests  1 passed | 1 skipped (2)"])
        self.reject("Vitest summary counts differ")

    def test_missing_oracle_record_fails_despite_successful_steps(self):
        self.write(self.shadow / "209-7.txt", ["ok   something-else: $ python3 db/apply_harness.py: exit 0, 12.0s"])
        self.reject("db-apply")

    def test_only_requested_ordinary_failure_can_match_red_runs(self):
        for folder, job in ((self.hosted, 101), (self.shadow, 201)):
            self.write(folder / f"{job}-8.txt", self.suite_log(1, fail=True))
            self.edit_jobs(folder, lambda jobs: jobs[0].update(conclusion="failure"))
            self.edit_jobs(folder, lambda jobs: jobs[0]["steps"][-1].update(conclusion="failure"))
            if folder == self.hosted:
                self.edit_jobs(folder, lambda jobs: jobs[-1].update(conclusion="failure"))
            path = folder / "run.json"
            self.save(path, dict(json.loads(path.read_text()), conclusion="failure"))
        self.reject("ordinary failure")
        self.reject("ordinary failure", "--expect-failure", PROBE.replace("test_example", "test_other"))
        got = self.run_tool("--expect-failure", PROBE)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertEqual(json.loads(got.stdout)["result"], "matched expected failure")


    def supplement_fixture(self):
        repo = {"id": 1315624832, "full_name": REPO, "private": True}
        supplement = self.root / "supplement"
        self.make_side(supplement, 3)

        def exact_main(path, override):
            run = json.loads(path.read_text())
            self.save(path, dict(run, head_branch="main", head_sha=self.sha, event="push",
                                 repository=repo, head_repository=repo, **override))

        exact_main(self.hosted / "run.json", {"workflow_id": 422382547})
        exact_main(self.shadow / "run.json", {"path": ".github/workflows/runner-shadow.yml"})
        exact_main(supplement / "run.json", {"path": ".github/workflows/runner-shadow-hosted.yml"})
        workflow = ".github/workflows/runner-shadow-hosted.yml"
        caller = self.tree / workflow
        caller.parent.mkdir(parents=True, exist_ok=True)
        caller.write_text("# inert fictional approved supplement\n")
        self.git("add", workflow)
        self.git("-c", "user.name=Fictional", "-c", "user.email=runner@example.edu",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "Fictional caller")
        caller_sha = self.git("rev-parse", "HEAD")
        approved_blob = self.git("rev-parse", f"{caller_sha}:{workflow}")
        downstream = supplement / "run.json"
        self.save(downstream, dict(json.loads(downstream.read_text()),
                                   event="workflow_run", head_sha=caller_sha, created_at="2026-11-24T12:24:20Z",
                                   run_started_at="2026-11-24T12:24:21Z", updated_at="2026-11-24T12:26:20Z"))

        def skipped(jobs):
            jobs[:] = jobs[8:]
            jobs.insert(0, dict(jobs[0], id=101, name="suite ${{ matrix.group }} of 8"))
            for job in jobs:
                job.update(head_sha=self.sha, head_branch="main")
            jobs[-1]["steps"] = [self.step(1, "Did every needed job pass?")]
            for job in jobs[:2]:
                job.update(conclusion="skipped", runner_id=None, runner_name=None, steps=[],
                           runner_group_id=None, runner_group_name=None)

        self.edit_jobs(self.hosted, skipped)

        def add_admission(jobs):
            del jobs[9:]
            jobs.append(dict(jobs[0], id=390, name="hosted supplement admission",
                             steps=[self.step(1, "Record skipped hosted attempt")]))

            for job in jobs:
                job.update(head_sha=caller_sha, head_branch="main", created_at="2026-11-24T12:24:20Z",
                           started_at="2026-11-24T12:24:21Z", completed_at="2026-11-24T12:26:20Z")

        def shadow_heads(jobs):
            for job in jobs:
                job.update(head_sha=self.sha, head_branch="main")

        self.edit_jobs(self.shadow, shadow_heads)
        self.edit_jobs(supplement, add_admission)
        self.write_supplement_proof(supplement, 1)
        return supplement, ("--hosted-supplement", str(supplement), "--supplement-workflow-blob", approved_blob,
                            "--shadow-workflow", ".github/workflows/runner-shadow.yml")

    def write_supplement_proof(self, supplement, attempt, extra=()):
        line = f"RUNNER-SHADOW-HOSTED source_run_id=1 source_attempt={attempt} sha={self.sha}"
        self.write(supplement / "390-1.txt", [line, *extra])

    def test_free_landing_uses_the_exact_linked_hosted_and_mac_attempts(self):
        supplement, options = self.supplement_fixture()
        result = self.run_tool(*options)
        self.assertEqual(result.returncode, 0, result.stderr)
        proof = json.loads(result.stdout)
        self.assertEqual(proof["result"], "matched")
        self.assertEqual(proof["deciding"], {"run_id": 1, "attempt": 1})
        self.assertEqual(proof["hosted"]["run_id"], 3)
        self.assertEqual(proof["shadow"]["run_id"], 2)
        self.reject("unexpected job", "--shadow-workflow", ".github/workflows/runner-shadow.yml")
        (self.shadow / "201-8.txt").unlink()
        self.reject("step log", *options)

    def test_supplement_refuses_wrong_ambiguous_and_failed_origin_without_a_match(self):
        supplement, options = self.supplement_fixture()
        self.write_supplement_proof(supplement, 2)
        self.reject("exact normal attempt", *options)
        self.write_supplement_proof(supplement, 1, ["RUNNER-SHADOW-HOSTED source_run_id=4 source_attempt=1 sha="
                                                  + self.sha])
        self.reject("exact normal attempt", *options)
        self.write_supplement_proof(supplement, 1)
        self.edit_jobs(self.hosted, lambda jobs: jobs[0].update(conclusion="cancelled"))
        self.reject("not both unscheduled", *options)

    def test_supplement_requires_approved_caller_and_real_decision(self):
        supplement, options = self.supplement_fixture()
        self.reject("approved workflow blob", *options, "--supplement-workflow-blob", "d" * 40)
        self.edit_jobs(self.hosted, lambda jobs: jobs[-1]["steps"][0].update(conclusion="skipped"))
        self.reject("step", *options)

    def test_supplement_rejects_a_different_source_workflow_or_job_attempt(self):
        supplement, options = self.supplement_fixture()
        path = self.hosted / "run.json"
        source = json.loads(path.read_text())
        self.save(path, dict(source, workflow_id=7))
        self.reject("normal protected-main checks", *options)
        self.save(path, source)
        self.edit_jobs(supplement, lambda jobs: jobs[0].update(run_attempt=2))
        self.reject("different run or attempt", *options)

    def test_supplement_job_event_and_tested_checkout_are_separate(self):
        supplement, options = self.supplement_fixture()
        caller_sha = json.loads((supplement / "run.json").read_text())["head_sha"]
        self.assertNotEqual(caller_sha, self.sha)
        self.edit_jobs(supplement, lambda jobs: jobs[0].update(head_sha=self.sha))
        self.reject("job head", *options)
        self.edit_jobs(supplement, lambda jobs: jobs[0].update(head_sha=caller_sha))
        self.write(supplement / "301-2.txt", ["[command]/usr/bin/git log -1 --format=%H", caller_sha])
        self.reject("checkout SHA", *options)

    def test_supplement_cannot_predate_the_deciding_attempt(self):
        supplement, options = self.supplement_fixture()
        path = supplement / "run.json"
        self.save(path, dict(json.loads(path.read_text()), created_at="2026-11-24T12:20:20Z"))
        self.reject("predates", *options)

    def test_supplement_refuses_arbitrary_path_and_non_main_mac_event(self):
        supplement, options = self.supplement_fixture()
        path = supplement / "run.json"
        run = json.loads(path.read_text())
        self.save(path, dict(run, path=".github/workflows/unrelated.yml"))
        self.reject("unexpected repository or workflow path", *options)
        self.save(path, run)
        shadow = self.shadow / "run.json"
        self.save(shadow, dict(json.loads(shadow.read_text()), event="pull_request"))
        self.reject("exact protected-main shadow push", *options)


if __name__ == "__main__":
    unittest.main()
