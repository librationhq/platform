"""Ordinary offline CLI records for the operator's supplemental comparison."""

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
import zipfile

import runner_observation_test as window
import runner_shadow_test as old

TOOL = Path(__file__).with_name("runner_shadow_supplement.py")
START = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)


def stamp(second):
    return (START + timedelta(seconds=second)).isoformat().replace("+00:00", "Z")


class Supplement(unittest.TestCase):
    def setUp(self):
        data = self.data = old.ShadowEvidence()
        data.setUp()
        self.addCleanup(data.doCleanups)
        self.base = data.sha
        caller = data.tree / window.SHADOW
        caller.parent.mkdir(parents=True)
        caller.write_text(window.WORKFLOW)
        self.sha = self.commit(caller)
        data.sha = self.sha
        for role, run in (("deciding", 1), ("hosted", 3), ("shadow", 2)):
            data.make_side(data.root / role, run)
        supplement = data.tree / window.SUPPLEMENT
        supplement.write_text("# fictional reviewed workflow\n")
        self.tip = self.commit(supplement)
        self.blob = data.git("rev-parse", f"{self.tip}:{window.SUPPLEMENT}")
        self.folders = {k: data.root / k for k in ("deciding", "hosted", "shadow")}
        for role in self.folders:
            self.attempt(role)

    def commit(self, path):
        self.data.git("add", str(path))
        self.data.git(
            "-c",
            "user.name=Fictional",
            "-c",
            "user.email=runner@example.edu",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "Fictional landing",
        )
        return self.data.git("rev-parse", "HEAD")

    def attempt(self, role):
        data = self.data
        folder = self.folders[role]
        run = json.loads((folder / "run.json").read_text())
        jobs = json.loads((folder / "jobs.json").read_text())["jobs"]
        start = 100 if role == "hosted" else 0
        rev = self.tip if role == "hosted" else self.sha
        workflow_id = {"deciding": 422382547, "hosted": 98, "shadow": 99}[role]
        run.update(
            path={"deciding": window.CHECKS, "hosted": window.SUPPLEMENT, "shadow": window.SHADOW}[role],
            event="workflow_run" if role == "hosted" else "push",
            workflow_id=workflow_id,
            head_branch="main",
            head_sha=rev,
            repository=window.REPO,
            head_repository=window.REPO,
            created_at=stamp(start),
            run_started_at=stamp(start + 1),
            updated_at=stamp(start + 90),
        )
        if role == "deciding":
            jobs = [dict(jobs[8], id=199, name="suite ${{ matrix.group }} of 8"), *jobs[8:]]
            for j in jobs[:2]:
                j.update(
                    conclusion="skipped",
                    runner_id=None,
                    runner_name=None,
                    runner_group_id=None,
                    runner_group_name=None,
                    steps=[],
                    started_at=None,
                    completed_at=None,
                )
            jobs[-1]["steps"] = [data.step(2, old.CHECKOUT), data.step(3, "Did every needed job pass?")]
        if role == "hosted":
            jobs = jobs[:9] + [
                dict(
                    jobs[0],
                    name="hosted supplement admission",
                    id=390,
                    steps=[data.step(2, "Record skipped hosted attempt")],
                )
            ]
        data.save(folder / "run.json", run)
        with zipfile.ZipFile(folder / f"logs-{run['id']}-1.zip", "w") as archive:
            for index, j in enumerate(jobs):
                j.update(head_sha=rev, head_branch="main", created_at=stamp(start + 1))
                if j["conclusion"] == "skipped":
                    continue
                begin = {"tier": 5, "fast": 25, "checks": 50, "hosted supplement admission": 5}.get(
                    j["name"], 30
                )
                j.update(started_at=stamp(start + begin), completed_at=stamp(start + begin + 15))
                archive.writestr(f"{index}_{j['name'].replace('/', '_')}.txt", b"ordinary job summary\n")
                for k, step in enumerate(j["steps"]):
                    tick = start + begin + k * 3 + 1
                    step.update(started_at=stamp(tick), completed_at=stamp(tick + 1))
                    name = step["name"]
                    if name == "Record skipped hosted attempt":
                        lines = [f"RUNNER-SHADOW-HOSTED source_run_id=1 source_attempt=1 sha={self.sha}"]
                    elif j["name"] == "checks":
                        lines = (
                            ["[command]/usr/bin/git log -1 --format=%H", self.sha]
                            if name == old.CHECKOUT
                            else ["required jobs passed"]
                        )
                    else:
                        path = folder / f"{j['id']}-{step['number']}.txt"
                        lines = [
                            line.removeprefix(old.STAMP) for line in path.read_text().split("\n") if line
                        ]
                    body = "".join(stamp(tick) + " " + line + "\n" for line in lines)
                    archive.writestr(
                        f"{j['name'].replace('/', '_')}/{step['number']}_{name.replace('/', '_')}.txt", body
                    )
        data.save(folder / "jobs.json", {"jobs": jobs, "total_count": len(jobs)})

    def run_cli(self, *extra):
        return subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "--sha",
                self.sha,
                "--protected-tip",
                self.tip,
                "--repo-tree",
                str(self.data.tree),
                "--supplement-workflow-blob",
                self.blob,
                "--shadow-group",
                "42",
                "--shadow-label",
                "fictional-shadow",
                "--shadow-prefix",
                "qualify / ",
                "--shadow-runner",
                "23:fictional-runner",
                "--deciding",
                "1/1",
                "--hosted",
                "3/1",
                "--shadow",
                "2/1",
                *extra,
                str(self.data.root),
            ],
            capture_output=True,
            text=True,
        )

    def edit(self, role, file, change):
        path = self.folders[role] / file
        value = json.loads(path.read_text())
        change(value)
        self.data.save(path, value)

    def reject(self, reason, *extra):
        got = self.run_cli(*extra)
        self.assertNotEqual(got.returncode, 0)
        self.assertEqual(got.stdout, "")
        self.assertIn(reason, got.stderr)

    def change_zip(self, fn, *, path=None):
        path = path or self.folders["hosted"] / "logs-3-1.zip"
        with zipfile.ZipFile(path) as z:
            entries = [(i.filename, z.read(i)) for i in z.infolist()]
        with zipfile.ZipFile(path, "w") as z:
            for name, body in entries:
                changed = fn(name, body)
                if changed is not None:
                    z.writestr(name, changed)

    def test_matched_supplement_enters_observer(self):
        got = self.run_cli()
        self.assertEqual(got.returncode, 0, got.stderr)
        pair = json.loads(got.stdout)
        self.assertEqual(pair["deciding"], {"run_id": 1, "attempt": 1})
        self.observer_accepts(got.stdout)

    def test_expected_fail_counts_match_but_cannot_turn_into_passes(self):
        rows = ["Test Files  1 passed (1)", "Tests  2 passed | 1 expected fail | 1 skipped | 1 todo (5)"]
        for role, job in (("hosted", 309), ("shadow", 209)):
            self.data.write(self.folders[role] / f"{job}-8.txt", rows)
            self.attempt(role)
        got = self.run_cli()
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertEqual(json.loads(got.stdout)["fixed"]["Vitest"]["Tests"],
                         {"passed": 2, "expected fail": 1, "skipped": 1, "todo": 1})
        # Operators replay the admission independently using a three-file projection.
        projection = self.data.root / "observation-tools"
        projection.mkdir()
        for tool in (window.TOOL, TOOL, TOOL.with_name("runner_shadow.py")):
            (projection / tool.name).write_bytes(tool.read_bytes())
        with patch.object(window, "TOOL", projection / window.TOOL.name):
            self.observer_accepts(got.stdout)
        self.data.write(self.folders["shadow"] / "209-8.txt", [rows[0], "Tests  3 passed | 1 skipped | 1 todo (5)"])
        self.attempt("shadow")
        self.reject("suite or fixed counts, selections or verdicts differ")

    def observer_accepts(self, comparison):
        root = self.data.root
        # The calculator consumes the exact same REST metadata and the public CLI's output.
        landing = root / self.sha
        landing.mkdir()
        for role, folder in self.folders.items():
            (landing / role).mkdir()
            for file in ("run.json", "jobs.json"):
                (landing / role / file).write_bytes((folder / file).read_bytes())
        (landing / "comparison.json").write_text(comparison)
        self.data.save(
            landing / "pr.json",
            dict(
                number=1,
                merged=True,
                state="closed",
                merge_commit_sha=self.sha,
                merged_at=stamp(-1),
                head={"sha": "a" * 40, "repo": window.REPO},
                base={"ref": "main", "repo": window.REPO, "sha": self.base},
            ),
        )

        def observe(*pins):
            result = subprocess.run(
                [
                    sys.executable,
                    str(window.TOOL),
                    "--base",
                    self.base,
                    "--tip",
                    self.sha,
                    "--repo-tree",
                    str(self.data.tree),
                    "--caller-sha256",
                    hashlib.sha256(window.WORKFLOW.encode()).hexdigest(),
                    "--callee-sha",
                    window.CALLEE,
                    "--installation-config-sha256",
                    window.INSTALL,
                    "--shadow-group",
                    "42",
                    "--shadow-label",
                    "fictional-shadow",
                    "--shadow-prefix",
                    "qualify / ",
                    "--shadow-runner",
                    "23:fictional-runner",
                    *pins,
                    str(root),
                ], capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

        self.assertFalse(observe()["landings"][0]["matched"])
        identity = ("--supplement-workflow-id", "98")
        workflow = ("--supplement-workflow-blob", self.blob)
        tip = ("--supplement-protected-tip", self.tip)
        self.assertFalse(observe(*identity, *workflow, *tip)["landings"][0]["matched"])
        archive = self.folders["hosted"] / "logs-3-1.zip"
        saved = landing / "hosted" / archive.name
        saved.write_bytes(archive.read_bytes())
        for omitted in (identity, workflow):
            self.assertFalse(observe(*omitted, *tip)["landings"][0]["matched"])
        shadow_id = json.loads((self.folders["shadow"] / "run.json").read_text())["workflow_id"]
        self.assertFalse(observe("--supplement-workflow-id", str(shadow_id), *workflow, *tip)["landings"][0]["matched"])
        accepted = observe(*identity, *workflow, *tip)
        self.assertEqual(accepted["current_streak"]["landings"], 1)
        self.assertFalse(accepted["eligible"])
        source = accepted["landings"][0]["hosted_comparison"]
        self.assertEqual((source["workflow_id"], source["workflow_blob"], source["caller_sha"]),
                         (98, self.blob, self.tip))
        self.change_zip(lambda name, body: None if name.endswith("_Record skipped hosted attempt.txt") else body,
                        path=saved)
        self.assertFalse(observe(*identity, *workflow, *tip)["landings"][0]["matched"])

    def test_original_slot_reader_pin(self):
        reader = TOOL.with_name("runner_shadow.py").read_bytes()
        self.assertEqual(
            hashlib.sha256(reader).hexdigest(),
            "ac9221653d262f1a2e10b4f8f9f1d51a2f3f4ecd635d61f5863b6bd561a2bf8c",
        )

    def test_missing_and_truncated_step(self):
        self.change_zip(lambda name, body: body[:-1] if name.startswith("suite 1 of 8/8_") else body)
        self.reject("line ending")
        self.change_zip(lambda name, body: None if name.startswith("suite 1 of 8/8_") else body)
        self.reject("step log")

    def test_utf8_signature_at_start_of_step_file(self):
        self.change_zip(lambda name, body: b"\xef\xbb\xbf" + body if "/" in name else body)
        got = self.run_cli()
        self.assertEqual(got.returncode, 0, got.stderr)

    def test_multiline_checkout_setup_preserves_physical_boundaries(self):
        prefix = "suite 1 of 8/2_"
        self.change_zip(
            lambda name, body: b"fictional setup continuation\n" + body if name.startswith(prefix) else body
        )
        got = self.run_cli()
        self.assertEqual(got.returncode, 0, got.stderr)

        def unfinished(name, body):
            if name.startswith(prefix):
                return body.replace(b"--format=%H\n", b"--format=%H\nfictional setup continuation\n")
            return body

        self.change_zip(unfinished)
        self.reject("checkout SHA")

    def test_supported_crlf_and_unsupported_line_ending(self):
        self.change_zip(lambda name, body: body.replace(b"\n", b"\r\n"))
        self.assertEqual(self.run_cli().returncode, 0)
        self.change_zip(lambda name, body: body.replace(b"\r\n", b"\r"))
        self.reject("line ending")

    def test_exact_attempt_and_workflow_pin(self):
        self.reject("attempt", "--hosted", "3/2")
        self.reject("workflow blob", "--supplement-workflow-blob", "d" * 40)
        self.reject("first-parent", "--protected-tip", self.sha)

    def test_decision_must_finish_before_supplement_creation(self):
        self.edit("deciding", "run.json", lambda r: r.update(updated_at=stamp(110)))
        self.reject("deciding attempt")

    def test_job_cannot_finish_outside_run_window(self):
        self.edit("shadow", "jobs.json", lambda v: v["jobs"][0].update(completed_at=stamp(91)))
        self.reject("job timestamps")

    def test_heavy_jobs_wait_for_own_admission(self):
        self.edit("hosted", "jobs.json", lambda v: v["jobs"][0].update(started_at=stamp(115)))
        self.reject("admission")

    def test_compacted_deciding_logs_still_have_an_authenticated_verdict(self):
        source = self.folders["deciding"] / "logs-1-1.zip"
        with zipfile.ZipFile(source) as z:
            aggregates = [(i.filename, z.read(i)) for i in z.infolist() if "/" not in i.filename]
        with zipfile.ZipFile(source, "w") as z:
            for name, data in aggregates:
                z.writestr(name, data)
        got = self.run_cli()
        self.assertEqual(got.returncode, 0, got.stderr)
        self.edit(
            "deciding", "jobs.json", lambda v: v["jobs"][-1]["steps"][-1].update(conclusion="skipped")
        )
        self.reject("step")

    def test_decision_waits_for_fast(self):
        self.edit("deciding", "jobs.json", lambda v: v["jobs"][-1].update(started_at=stamp(35)))
        self.reject("deciding jobs")

    def test_metadata_is_unambiguous_and_regular(self):
        path = self.folders["hosted"] / "run.json"
        data = path.read_bytes()
        path.write_bytes(data.replace(b'"run_attempt": 1', b'"run_attempt": 1, "run_attempt": 1'))
        self.reject("duplicate")
        saved = path.with_suffix(".saved")
        path.rename(saved)
        path.symlink_to(saved)
        self.reject("regular")

    def test_zip_must_have_all_unique_job_summaries(self):
        self.change_zip(lambda name, body: None if name == "0_suite 1 of 8.txt" else body)
        self.reject("archive job inventory")

    def test_tested_checkout_is_the_landing(self):
        caller = self.tip.encode()
        landing = self.sha.encode()
        self.change_zip(
            lambda name, body: body.replace(landing, caller) if name.startswith("suite 1 of 8/2_") else body
        )
        self.reject("checkout SHA")

    def test_admission_and_step_belong_to_that_attempt(self):
        self.change_zip(
            lambda name, body: body.replace(b"source_attempt=1", b"source_attempt=2")
            if name.startswith("hosted supplement admission/2_")
            else body
        )
        self.reject("admission")

    def test_step_log_time_outside_its_rest_step(self):
        self.change_zip(
            lambda name, body: body.replace(stamp(134).encode(), stamp(150).encode())
            if name.startswith("suite 1 of 8/8_")
            else body
        )
        self.reject("step log timestamp")

    def test_truncated_numbered_log_at_record_boundary(self):
        def trim(name, body):
            return body[: body.rfind(b"\n", 0, -1) + 1] if name.startswith("suite 1 of 8/8_") else body

        self.change_zip(trim)
        self.reject("suite summary")

    def test_require_actual_integer_ids(self):
        self.edit("deciding", "jobs.json", lambda v: v["jobs"][0].update(run_attempt=True))
        self.reject("attempt")

    def test_unscheduled_sixteen_shard_suite_and_fixed_pair_is_accepted(self):
        self.edit(
            "deciding",
            "jobs.json",
            lambda v: v["jobs"][0].update(name="suite ${{ matrix.group }} of 16"),
        )
        got = self.run_cli()
        self.assertEqual(got.returncode, 0, got.stderr)
        self.observer_accepts(got.stdout)

    def test_mixed_unscheduled_eight_and_sixteen_shard_suite_jobs_are_refused(self):
        # Mixed "of 8" + "of 16" without "fixed"
        self.edit(
            "deciding",
            "jobs.json",
            lambda v: v["jobs"][1].update(name="suite ${{ matrix.group }} of 16"),
        )
        self.reject("unscheduled")
        # Restore "fixed" and add a third skipped job ("of 8" + "of 16" + "fixed")
        def add_third(v):
            v["jobs"][1]["name"] = "fixed"
            extra = dict(v["jobs"][0], id=198, name="suite ${{ matrix.group }} of 16")
            v["jobs"].insert(1, extra)
            v["total_count"] = len(v["jobs"])

        self.edit("deciding", "jobs.json", add_third)
        self.reject("unscheduled")


if __name__ == "__main__":
    unittest.main()
