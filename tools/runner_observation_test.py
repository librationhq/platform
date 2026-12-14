"""Synthetic CLI fixtures for the offline observation calculator."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

TOOL = Path(__file__).with_name("runner_observation.py")
REPO = {"full_name": "librationhq/platform", "id": 1315624832, "private": True}
CHECKS = ".github/workflows/checks.yml"
SHADOW = ".github/workflows/runner-shadow.yml"
SUPPLEMENT = ".github/workflows/runner-shadow-hosted.yml"
CALLEE = "a" * 40
INSTALL = "b" * 64
WORKFLOW = ("name: Runner shadow\non:\n  push:\n    branches: [main]\npermissions: {}\n"
            "jobs:\n  shadow:\n    name: shadow\n    permissions:\n      contents: read\n"
            f"    uses: librationhq/platform/.github/workflows/runner-guest-jobs.yml@{CALLEE}\n"
            f"    with:\n      installation_config_sha256: {INSTALL}\n")
CHECKOUT = "Record checked-out commit"
SUITE = "One job of the suite"
ORACLE = "The oracle's rows that need a database, once"
VITEST = "The console's witnesses"
TEST_ROLES = [*(f"suite {i} of 8" for i in range(1, 9)), "fixed"]
BASE_TIME = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)


def stamp(value):
    return value.isoformat().replace("+00:00", "Z")


class Window(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.repo, self.evidence = root / "git", root / "evidence"
        self.repo.mkdir()
        self.evidence.mkdir()
        self.git("init", "-q")
        tests = self.repo / "packages/spine/tests"
        tests.mkdir(parents=True)
        workflow = self.repo / SHADOW
        workflow.parent.mkdir(parents=True)
        workflow.write_text(WORKFLOW)
        for i in range(16):
            (tests / f"test_fictional_{i:02}.py").touch()
        self.git("add", ".")
        self.base = self.commit()
        self.landings = []
        self.supplement_args = []

    def git(self, *words):
        return subprocess.check_output(["git", "-C", str(self.repo), "-c", "user.name=Fictional",
                                       "-c", "user.email=runner@example.edu", "-c", "commit.gpgsign=false",
                                       "-c", "core.hooksPath=/dev/null", *words], text=True).strip()

    def commit(self):
        self.git("commit", "-qm", "Fictional observation landing", "--allow-empty")
        return self.git("rev-parse", "HEAD")

    def write(self, relative, value):
        target = self.evidence / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value))

    def read(self, relative):
        return json.loads((self.evidence / relative).read_text())

    def jobs(self, sha, merged, role, roles, run_id):
        path, event = {"hosted": (CHECKS, "push"), "shadow": (SHADOW, "push"), "supplement": (SUPPLEMENT, "workflow_run")}[role]
        delay = 100 if role == "supplement" else 0
        sec = lambda offset: stamp(merged + timedelta(seconds=offset + delay))
        run = {"id": run_id, "run_attempt": 1, "workflow_id": 422382547 if path == CHECKS else 422382548,
               "path": path, "event": event, "head_branch": "main", "head_sha": sha, "status": "completed",
               "conclusion": "success", "created_at": sec(5), "run_started_at": sec(7),
               "updated_at": sec(85), "repository": REPO, "head_repository": REPO}
        result = []
        for position, name in enumerate(roles, 1):
            job_id = run_id * 100 + position
            local = role == "shadow" and name in TEST_ROLES
            runner = dict(runner_id=23, runner_name="fictional-mac", runner_group_id=42,
                          runner_group_name="Fictional", labels=["fictional-shadow"]) if local else dict(
                          runner_id=job_id, runner_name=f"GitHub Actions {job_id}", runner_group_id=0,
                          runner_group_name="GitHub Actions", labels=["ubuntu-latest"])
            skipped = name in {"suite ${{ matrix.group }} of 8", "fixed"} and "suite ${{ matrix.group }} of 8" in roles
            start, end = 20, 80
            if "suite ${{ matrix.group }} of 8" in roles and not skipped:
                start = {"tier": 12, "fast": 25, "checks": 40}[name]
                end = start + 8
            if name == "hosted supplement admission":
                start, end = 12, 18
            steps = []
            if not skipped:
                names = [CHECKOUT, SUITE] if name.startswith("suite ") else [CHECKOUT, ORACLE, VITEST] if name == "fixed" else [
                    "Record skipped hosted attempt" if name == "hosted supplement admission" else "Did every needed job pass?"
                ]
                if name == "checks":
                    names = ["Run actions/checkout@11d5960a326750d5838078e36cf38b85af677262", *names]
                steps = [{"number": i, "name": step, "status": "completed", "conclusion": "success",
                          "started_at": sec(start + i), "completed_at": sec(start + i)}
                         for i, step in enumerate(names, 1)]
            if skipped:
                runner = dict(runner_id=None, runner_name=None, runner_group_id=None, runner_group_name=None,
                              labels=["ubuntu-latest"])
            result.append(dict(runner, id=job_id, run_id=run_id, run_attempt=1,
                               name=f"shadow / {name}" if local else name, head_branch="main", head_sha=sha,
                               status="completed", conclusion="skipped" if skipped else "success",
                               created_at=sec(10), started_at=sec(start), completed_at=sec(end), steps=steps))
        return run, result

    def make(self, count, *, supplemental=(), span=None):
        if supplemental:
            (self.repo / SUPPLEMENT).write_text("# fictional reviewed hosted supplement\n")
            self.git("add", SUPPLEMENT)
            self.supplement_args = ["--supplement-workflow-id", "422382548", "--supplement-workflow-blob",
                                    self.git("hash-object", SUPPLEMENT)]
        for i in range(count):
            parent = self.landings[-1] if self.landings else self.base
            sha = self.commit()
            self.landings.append(sha)
            elapsed = span * i // (count - 1) if span is not None else 9 * 3600 * i
            merged = BASE_TIME + timedelta(seconds=elapsed)
            self.write(f"{sha}/pr.json", {"number": i + 1, "merged": True, "state": "closed", "merged_at": stamp(merged),
                                          "merge_commit_sha": sha, "head": {"sha": "c" * 40, "repo": REPO},
                                          "base": {"ref": "main", "sha": parent, "repo": REPO}})
            normal_roles = ["tier", "fast", "checks"]
            if i in supplemental:
                deciding, deciding_jobs = self.jobs(sha, merged, "hosted", [*normal_roles, "suite ${{ matrix.group }} of 8", "fixed"], 12 + i * 10)
                hosted, hosted_jobs = self.jobs(sha, merged, "supplement", [*TEST_ROLES, "hosted supplement admission"], 10 + i * 10)
                extra = {"deciding": {"run_id": deciding["id"], "attempt": 1}}
                folder = self.evidence / sha / "hosted"
                folder.mkdir()
                with zipfile.ZipFile(folder / f"logs-{hosted['id']}-1.zip", "w") as archive:
                    for index, job in enumerate(hosted_jobs):
                        archive.writestr(f"{index}_{job['name']}.txt", "ordinary fictional summary\n")
                    step = hosted_jobs[-1]["steps"][0]
                    archive.writestr(f"hosted supplement admission/1_{step['name']}.txt",
                                     f"{step['started_at']} RUNNER-SHADOW-HOSTED source_run_id={deciding['id']} "
                                     f"source_attempt=1 sha={sha}\n")
                self.write(f"{sha}/deciding/run.json", deciding)
                self.write(f"{sha}/deciding/jobs.json", {"total_count": len(deciding_jobs), "jobs": deciding_jobs})
            else:
                hosted, hosted_jobs = self.jobs(sha, merged, "hosted", [*normal_roles, *TEST_ROLES], 10 + i * 10)
                extra = {}
            shadow, shadow_jobs = self.jobs(sha, merged, "shadow", TEST_ROLES, 11 + i * 10)
            for side, run, jobs in (("hosted", hosted, hosted_jobs), ("shadow", shadow, shadow_jobs)):
                self.write(f"{sha}/{side}/run.json", run)
                self.write(f"{sha}/{side}/jobs.json", {"total_count": len(jobs), "jobs": jobs})
            suite = {}
            for n, role in enumerate(TEST_ROLES[:-1]):
                workers = []
                for worker in range(2):
                    module = f"test_fictional_{n * 2 + worker:02}"
                    workers.append({"order": [module], "modules": {module: {"tests": 1, "verdict": "success"}}, "unittest": {}})
                suite[role] = workers
            pair = {"result": "matched", "checkout_sha": sha, **extra, "suite": suite,
                    "fixed": {"oracle": {"db-apply": "success"}, "Vitest": {"Test Files": {"passed": 1}, "Tests": {"passed": 2}}}}
            for side, run, jobs in (("hosted", hosted, hosted_jobs), ("shadow", shadow, shadow_jobs)):
                timed = [j for j in jobs if j["name"].removeprefix("shadow / ") in TEST_ROLES]
                pair[side] = {"run_id": run["id"], "attempt": 1, "jobs": {
                    j["name"].removeprefix("shadow / "): {"job_id": j["id"], "runner_id": j["runner_id"],
                                                        "queue_seconds": 10, "elapsed_seconds": 60} for j in timed}}
            self.write(f"{sha}/comparison.json", pair)

    def observe(self, installation=INSTALL, workflow=WORKFLOW, *, tool=TOOL):
        result = subprocess.run([sys.executable, str(tool), "--base", self.base, "--tip", self.landings[-1],
                                 "--repo-tree", str(self.repo), "--caller-sha256", hashlib.sha256(workflow.encode()).hexdigest(),
                                 "--callee-sha", CALLEE, "--installation-config-sha256", installation, "--shadow-runner", "23:fictional-mac",
                                 "--shadow-group", "42", "--shadow-label", "fictional-shadow", "--shadow-prefix", "shadow / ",
                                 *self.supplement_args, str(self.evidence)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_two_file_operator_counts_normal_landings_without_the_supplement_reader(self):
        self.make(2, supplemental=(0,))
        operator = self.repo.parent / "operator"
        operator.mkdir()
        for script in (TOOL, TOOL.with_name("runner_shadow.py")):
            shutil.copyfile(script, operator / script.name)
        report = self.observe(tool=operator / TOOL.name)
        self.assertEqual([row["matched"] for row in report["landings"]], [False, True])
        self.assertIn("supplemental admission reader", report["landings"][0]["reason"])
        self.assertEqual(report["current_streak"]["landings"], 1)

    def test_twenty_consecutive_landings_and_exact_seven_day_boundary(self):
        self.make(20, supplemental=(0,), span=168*3600 - 1)
        short = self.observe()
        self.assertFalse(short["eligible"])
        self.assertEqual(short["current_streak"]["landings"], 20)
        sha = self.landings[-1]
        pr = self.read(f"{sha}/pr.json")
        pr["merged_at"] = stamp(BASE_TIME + timedelta(hours=168))
        self.write(f"{sha}/pr.json", pr)
        out = self.observe()
        self.assertTrue(out["eligible"])
        self.assertEqual(out["current_streak"]["span_seconds"], 168 * 3600)
        self.assertEqual(out["current_streak"]["potential_hosted_heavy_seconds"], 20 * 9 * 60)
        self.assertEqual(out["current_streak"]["supplemental_hosted_heavy_seconds"], 9 * 60)
        self.assertEqual(out["current_streak"]["actual_hosted_seconds_displaced_during_shadow"], 0)
        self.assertEqual(out["landings"][0]["hosted_comparison"]["job_queue_seconds"], 90)
        self.assertIn("substitute", out["timing_basis"])

    def test_missing_landing_breaks_the_run_but_later_clean_twenty_can_qualify(self):
        self.make(23)
        missing = self.landings[2]
        shutil.rmtree(self.evidence / missing)
        out = self.observe()
        self.assertTrue(out["eligible"])
        self.assertFalse(out["landings"][2]["matched"])
        self.assertEqual(out["current_streak"]["landings"], 20)
        self.assertEqual(out["current_streak"]["first_sha"], self.landings[3])

    def test_vitest_expected_failures_are_distinct_successful_test_counts(self):
        self.make(5)
        for sha, label, counts in zip(self.landings[1:],
                                     ("Tests", "Test Files", "Tests", "Tests"),
                                     ({"passed": 1, "expected fail": 1, "skipped": 1, "todo": 1},
                                      {"passed": 1, "expected fail": 1},
                                      {"passed": 1, "expected fail": True},
                                      {"passed": 1, "expected fail": 1, "failed": 1}), strict=True):
            path = f"{sha}/comparison.json"
            pair = self.read(path)
            pair["fixed"]["Vitest"][label] = counts
            self.write(path, pair)
        out = self.observe()
        self.assertEqual([entry["matched"] for entry in out["landings"]], [True, True, False, False, False])
        self.assertFalse(out["eligible"])

    def test_metadata_and_replay_cannot_turn_flags_into_eligibility(self):
        self.make(4)
        a, b, c, d = self.landings
        pair = self.read(f"{a}/comparison.json")
        pair["suite"] = {}
        self.write(f"{a}/comparison.json", pair)
        run = self.read(f"{b}/shadow/run.json")
        run["head_branch"] = "fictional-pr"
        run["event"] = "pull_request"
        self.write(f"{b}/shadow/run.json", run)
        c_pair = self.read(f"{c}/comparison.json")
        d_pair = self.read(f"{d}/comparison.json")
        d_pair["shadow"] = dict(c_pair["shadow"], attempt=2)
        self.write(f"{d}/comparison.json", d_pair)
        out = self.observe()
        self.assertFalse(out["eligible"])
        self.assertEqual([entry["matched"] for entry in out["landings"]], [False] * 4)
        self.assertIn("reused", out["landings"][2]["reason"])

    def test_caller_pin_and_duplicate_pr_are_checked_against_git_and_records(self):
        self.make(3)
        a, b, _c = self.landings
        pr = self.read(f"{b}/pr.json")
        pr["number"] = self.read(f"{a}/pr.json")["number"]
        self.write(f"{b}/pr.json", pr)
        out = self.observe()
        self.assertEqual([entry["matched"] for entry in out["landings"]], [False, False, True])
        self.assertIn("pull request reused", out["landings"][0]["reason"])
        wrong_pin = self.observe(installation="e" * 64)
        self.assertIn("installation pins", wrong_pin["landings"][2]["reason"])
        self.assertEqual(wrong_pin["current_streak"]["landings"], 0)

    def test_materialized_caller_accepts_only_unambiguous_literal_config_pins(self):
        for literal, accepted in ((f"'{INSTALL}'", True), (f'"{INSTALL}"', True),
                                  ("${{ inputs.config }}", False),
                                  (f"'{INSTALL}'\n      installation_config_sha256: '{INSTALL}'", False)):
            with self.subTest(accepted=accepted, shape=literal[:4]):
                if self.landings:
                    self.base = self.landings[-1]
                    self.landings = []
                workflow = WORKFLOW.replace(f"installation_config_sha256: {INSTALL}",
                                            f"installation_config_sha256: {literal}")
                (self.repo / SHADOW).write_text(workflow)
                self.git("add", SHADOW)
                self.make(1)
                report = self.observe(workflow=workflow)["landings"][0]
                self.assertEqual(report["matched"], accepted, report)

    def test_ref_update_one_second_before_github_pr_stamp_still_counts(self):
        self.make(1)
        sha = self.landings[0]
        pr = self.read(f"{sha}/pr.json")
        pr["merged_at"] = stamp(BASE_TIME + timedelta(seconds=1))
        self.write(f"{sha}/pr.json", pr)
        self.write(f"{sha}/activity.json", {"id": 49, "activity_type": "pr_merge", "ref": "refs/heads/main",
                                            "before": self.base, "after": sha, "timestamp": stamp(BASE_TIME)})
        report = self.observe()
        self.assertEqual(report["current_streak"]["landings"], 1, report["landings"])
        self.assertFalse(report["eligible"])
        landing = report["landings"][0]
        self.assertEqual(landing["push_to_deciding_seconds"], 80)
        self.assertEqual(landing["merged_to_deciding_seconds"], 79)
        self.assertNotIn("push_substitute_to_deciding_seconds", landing)

    def test_ref_activity_measures_push_and_wrong_ref_update_cannot_fall_back(self):
        self.make(4)
        measured, fallback, wrong_parent, wrong_time = self.landings
        for idx, sha, before in ((0, measured, self.base), (2, wrong_parent, measured), (3, wrong_time, wrong_parent)):
            self.write(f"{sha}/activity.json", {"id": 50 + idx, "activity_type": "pr_merge", "ref": "refs/heads/main",
                                                "before": before, "after": sha,
                                                "timestamp": stamp(BASE_TIME + timedelta(hours=idx * 9,
                                                                                       seconds=6 if idx == 3 else 1))})
        out = self.observe()
        actual, proxy, conflicting, late = out["landings"]
        self.assertEqual(actual["push_activity_id"], 50)
        self.assertEqual(actual["push_at"], stamp(BASE_TIME + timedelta(seconds=1)))
        self.assertEqual(actual["push_to_deciding_seconds"], 79)
        self.assertEqual(actual["push_to_shadow_seconds"], 79)
        self.assertNotIn("push_substitute_to_deciding_seconds", actual)
        self.assertEqual(proxy["sha"], fallback)
        self.assertEqual(proxy["push_substitute_to_deciding_seconds"], 75)
        self.assertNotIn("push_at", proxy)
        self.assertIn("ref update", conflicting["reason"])
        self.assertIn("timestamps", late["reason"])
        self.assertNotIn("push_substitute_to_deciding_seconds", conflicting)
        self.assertNotIn("push_substitute_to_deciding_seconds", late)
        self.assertEqual(out["current_streak"]["landings"], 0)

    def test_skipped_job_and_mismatched_pr_squash_reset(self):
        self.make(3)
        a, b, c = self.landings
        jobs = self.read(f"{a}/shadow/jobs.json")
        jobs["jobs"][0]["conclusion"] = "skipped"
        self.write(f"{a}/shadow/jobs.json", jobs)
        pr = self.read(f"{b}/pr.json")
        pr["merge_commit_sha"] = a
        self.write(f"{b}/pr.json", pr)
        out = self.observe()
        self.assertEqual([entry["matched"] for entry in out["landings"]], [False, False, True])
        self.assertEqual(out["current_streak"]["first_sha"], c)


if __name__ == "__main__":
    unittest.main()
