"""Drive the normal versioned comparator with the original and current console formats."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HOST_JOB = HERE / "runner" / "host-job"
TOOL = HOST_JOB / "shadow_compare.py"
ORIGINAL = runpy.run_path(str(ROOT / "tools/runner_shadow_test.py"))


class Normal(ORIGINAL["ShadowEvidence"]):
    def run_tool(self, *options):
        return subprocess.run([sys.executable, str(TOOL), "--sha", self.sha, "--repo-tree", str(self.tree),
                               "--shadow-workflow", ".github/workflows/shadow.yml", "--shadow-prefix", "qualify / ",
                               "--shadow-runner", "23:fictional-runner", "--shadow-group", "42", "--shadow-label",
                               "fictional-shadow", *options, str(self.hosted), str(self.shadow)],
                              capture_output=True, text=True)

    def test_current_fixed_receipt_keeps_expected_failures(self):
        files = "Test Files  49 passed (49)"
        current = "Tests  1200 passed | 5 expected fail (1205)"
        self.write(self.hosted / "109-8.txt", [files, current])
        self.write(self.shadow / "209-8.txt", [files, current])
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        counts = json.loads(result.stdout)["fixed"]["Vitest"]["Tests"]
        self.assertEqual(counts, {"passed": 1200, "expected fail": 5})
        self.write(self.shadow / "209-8.txt", [files, "Tests  1205 passed (1205)"])
        self.reject("Vitest summary counts differ")
        self.write(self.shadow / "209-8.txt", [files, current])
        self.assertEqual(self.run_tool().returncode, 0)

    def test_two_summary_rows_are_ambiguous_before_count_validation(self):
        projector = runpy.run_path(str(HOST_JOB / "evidence.py"))
        current = ["Test Files  1 passed (1)", "Tests  1 passed | 1 expected fail (2)"]
        alternate_rows = ("Tests  1 passed | 1 expected failure (2)", "Test Files  1 file passed (1)",
                          "Tests  no tests", "Test Files")
        for alternate in alternate_rows:
            rows = [*current, alternate]
            with self.subTest(entry="projector", row=alternate):
                with self.assertRaisesRegex(projector["Refusal"], "missing or ambiguous"):
                    projector["project"]("vitest", 0, "\n".join(rows).encode(), None, None)
            with self.subTest(entry="normal comparison", row=alternate):
                self.write(self.hosted / "109-8.txt", rows)
                self.write(self.shadow / "209-8.txt", current)
                self.reject("missing or ambiguous")

    def test_incomplete_standalone_summary_is_invalid(self):
        projector = runpy.run_path(str(HOST_JOB / "evidence.py"))
        current = ["Test Files  1 passed (1)", "Tests  1 passed | 1 expected fail (2)"]
        for index, alternate in ((0, "  Test Files  "), (1, "Tests  no tests")):
            rows = list(current)
            rows[index] = alternate
            with self.subTest(entry="projector", row=alternate):
                with self.assertRaisesRegex(projector["Refusal"], "invalid Vitest .* summary"):
                    projector["project"]("vitest", 0, "\n".join(rows).encode(), None, None)
            with self.subTest(entry="normal comparison", row=alternate):
                self.write(self.hosted / "109-8.txt", rows)
                self.write(self.shadow / "209-8.txt", current)
                label = ("Test Files", "Tests")[index]
                self.reject(f"invalid Vitest {label} summary")

    def test_mixed_diagnostics_keep_the_same_counts_in_projection_and_emit(self):
        projector = runpy.run_path(str(HOST_JOB / "evidence.py"))
        current = ["Test Files  1 passed (1)", "Tests  1 passed | 1 expected fail (2)"]
        rows = ["[vitest] Tests changed since the previous run", current[0],
                "Test Filesystem discovery completed", current[1], "Testsuite collection finished"]

        def project(lines):
            return projector["project"]("vitest", 0, "\n".join(lines).encode(), None, None)

        projected = project(rows)
        self.assertEqual(projected, [" " + row for row in current])
        self.assertEqual(project(projected), projected)
        self.write(self.hosted / "109-8.txt", rows)
        self.write(self.shadow / "209-8.txt", projected)
        comparison = self.run_tool()
        self.assertEqual(comparison.returncode, 0, comparison.stderr)
        self.assertEqual(json.loads(comparison.stdout)["fixed"]["Vitest"]["Tests"],
                         {"passed": 1, "expected fail": 1})

    def test_unexpected_vitest_failure_is_not_a_paired_green_result(self):
        for folder, job in ((self.hosted, 109), (self.shadow, 209)):
            self.write(folder / f"{job}-8.txt", ["Test Files  1 failed (1)",
                                                  "Tests  1 failed | 1 expected fail (2)"])
        self.reject("Vitest counts do not reconcile with its exit")

    def test_current_categories_survive_the_ordinary_python_red_and_recovery(self):
        counts = ["Test Files  1 passed (1)", "Tests  1 passed | 1 expected fail (2)"]
        for folder, first, fixed in ((self.hosted, 101, 109), (self.shadow, 201, 209)):
            self.write(folder / f"{fixed}-8.txt", counts)
            self.write(folder / f"{first}-8.txt", self.suite_log(1, fail=True))
            self.edit_jobs(folder, lambda jobs: jobs[0].update(conclusion="failure"))
            self.edit_jobs(folder, lambda jobs: jobs[0]["steps"][-1].update(conclusion="failure"))
            if folder == self.hosted:
                self.edit_jobs(folder, lambda jobs: jobs[-1].update(conclusion="failure"))
            path = folder / "run.json"
            self.save(path, dict(json.loads(path.read_text()), conclusion="failure"))
        self.reject("ordinary failure")
        red = self.run_tool("--expect-failure", ORIGINAL["PROBE"])
        self.assertEqual(red.returncode, 0, red.stderr)
        paired = json.loads(red.stdout)
        self.assertEqual(paired["result"], "matched expected failure")
        self.assertEqual(paired["fixed"]["Vitest"]["Tests"], {"passed": 1, "expected fail": 1})
        for folder, run in ((self.hosted, 1), (self.shadow, 2)):
            self.make_side(folder, run)
            self.write(folder / f"{run * 100 + 9}-8.txt", counts)
        recovered = self.run_tool()
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        self.assertEqual(json.loads(recovered.stdout)["result"], "matched")

    def test_normal_comparison_with_current_counts_enters_the_calculator(self):
        fixtures = runpy.run_path(str(ROOT / "tools/runner_observation_test.py"))
        window = fixtures["Window"]()
        window.setUp()
        self.addCleanup(window.doCleanups)
        window.make(1)
        sha = window.landings[0]
        folders = [window.evidence / sha / side for side in ("hosted", "shadow")]
        for folder in folders:
            for job in json.loads((folder / "jobs.json").read_text())["jobs"]:
                role = job["name"].removeprefix("shadow / ")
                for step in job["steps"]:
                    name = step["name"]
                    if name == "Record checked-out commit":
                        lines = [sha]
                    elif name == ORIGINAL["SUITE"]:
                        group = int(role.split()[1])
                        lines = [line.replace(f"test_fictional_{group}_1", f"test_fictional_{2 * group - 2:02}")
                                 .replace(f"test_fictional_{group}_2", f"test_fictional_{2 * group - 1:02}")
                                 for line in self.suite_log(group)]
                    elif name == ORIGINAL["ORACLE"]:
                        lines = ["db-apply: GREEN — fictional result", "ok   db-apply: $ python3 db/apply_harness.py: exit 0, 0.1s"]
                    elif name == ORIGINAL["VITEST"]:
                        lines = ["Test Files  1 passed (1)", "Tests  1 passed | 1 expected fail (2)"]
                    else:
                        continue
                    self.write(folder / f"{job['id']}-{step['number']}.txt", lines)
        result = subprocess.run([sys.executable, str(TOOL), "--sha", sha, "--repo-tree", str(window.repo),
                                 "--shadow-workflow", fixtures["SHADOW"], "--shadow-prefix", "shadow / ",
                                 "--shadow-runner", "23:fictional-mac", "--shadow-group", "42", "--shadow-label",
                                 "fictional-shadow", *map(str, folders)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        window.write(f"{sha}/comparison.json", json.loads(result.stdout))
        receipt = window.observe()
        self.assertEqual(receipt["current_streak"]["landings"], 1)
        self.assertFalse(receipt["eligible"])


if __name__ == "__main__":
    unittest.main()
