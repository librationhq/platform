#!/usr/bin/env python3
"""Tests of road/verify_reviewer_model.py.

Covers transcript-attested reviewer verification:
- identity distinctness and fork/replay rejection
- strict JSONL parsing and per-step served-model verification
- flexible served-model field discovery and conflict refusal
- exact 40-hex head SHA and structured test-execution evidence
- bounded-scope enforcement against walled, floor, migration, and life-safety paths
- CLI and importable API happy paths and deterministic JSON receipts
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_reviewer_model as verifier  # noqa: E402

HEAD_SHA = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
BASE_SHA = "11223344556677889900aabbccddeeff00112233"
OTHER_SHA = "f" * 40
REVIEWER = "reviewer-session-alpha"
MAKER = "maker-session-beta"
ORCHESTRATOR = "orchestrator-session-gamma"
TOP_MODEL = "example-frontier-model-v1"
ALT_TOP_MODEL = "example-frontier-model-v2"
WEAK_MODEL = "example-lite-model-v1"


def write_jsonl(folder, name, records):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as fh:
        for rec in records:
            if isinstance(rec, str):
                fh.write(rec + "\n")
            else:
                fh.write(json.dumps(rec) + "\n")
    return path


def valid_records(head=HEAD_SHA, model=TOP_MODEL, reviewer=REVIEWER):
    return [
        {"type": "session_meta", "conversation_id": reviewer, "role": "system"},
        {"role": "user", "content": f"Attack commit {head} on bounded scope."},
        {
            "role": "assistant",
            "model": model,
            "content": "Inspecting changed files and running verification suite.",
            "tool_calls": [
                {"name": "run_command", "arguments": {"command": "python3 -m unittest packages.spine.tests.test_walk"}}
            ],
        },
        {
            "role": "tool",
            "name": "run_command",
            "command": "python3 -m unittest packages.spine.tests.test_walk",
            "exit_code": 0,
            "output": "Ran 12 tests in 0.21s\nOK\n",
        },
        {
            "role": "assistant",
            "served_model": model,
            "content": f"VERDICT: PASS for {head}; all 12 tests passed cleanly.",
        },
    ]


class VerifyReviewerModelTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def _run_cli(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "verify_reviewer_model.py"), *args],
            capture_output=True,
            text=True,
        )

    def test_happy_path_bounded_product_and_test_pr_returns_deterministic_receipt(self):
        transcript = write_jsonl(self.dir, "transcript.jsonl", valid_records())
        with open(transcript, "rb") as fh:
            want_sha256 = hashlib.sha256(fh.read()).hexdigest()

        receipt = verifier.verify_reviewer_model(
            transcript_path=transcript,
            reviewer_id=REVIEWER,
            maker_id=MAKER,
            orchestrator_id=ORCHESTRATOR,
            expected_models=[TOP_MODEL],
            head=HEAD_SHA,
            changed_paths=["packages/spine/walk.py", "packages/spine/tests/test_walk.py"],
        )
        self.assertEqual(receipt["verdict"], "ATTESTED")
        self.assertEqual(receipt["head"], HEAD_SHA)
        self.assertEqual(receipt["observed_model"], TOP_MODEL)
        self.assertEqual(receipt["model_steps"], 2)
        self.assertEqual(receipt["transcript_sha256"], want_sha256)
        self.assertEqual(receipt["reviewer_id"], REVIEWER)
        self.assertEqual(receipt["scope_class"], "BOUNDED_NON_WALL_NON_LIFE_SAFETY")

        # Also verify CLI with --json and --changed-paths-file
        paths_file = os.path.join(self.dir, "changed.txt")
        with open(paths_file, "w", encoding="utf-8") as fh:
            fh.write("packages/spine/walk.py\npackages/spine/tests/test_walk.py\n")

        res1 = self._run_cli(
            "--transcript", transcript,
            "--reviewer-id", REVIEWER,
            "--maker-id", MAKER,
            "--orchestrator-id", ORCHESTRATOR,
            "--expected-model", TOP_MODEL,
            "--head", HEAD_SHA,
            "--changed-paths-file", paths_file,
            "--json",
        )
        res2 = self._run_cli(
            "--transcript", transcript,
            "--reviewer-id", REVIEWER,
            "--maker-id", MAKER,
            "--orchestrator-id", ORCHESTRATOR,
            "--expected-model", TOP_MODEL,
            "--head", HEAD_SHA,
            "--changed-paths", "packages/spine/walk.py", "packages/spine/tests/test_walk.py",
            "--json",
        )
        self.assertEqual(res1.returncode, 0, res1.stderr)
        self.assertEqual(res1.stdout, res2.stdout)
        parsed = json.loads(res1.stdout)
        self.assertEqual(parsed["verdict"], "ATTESTED")
        self.assertEqual(parsed["transcript_sha256"], want_sha256)

    def test_happy_path_prose_and_tool_and_base_git_diff(self):
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo)
        git = lambda *a: subprocess.run(
            ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
             "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *a],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        git("init", "-q", "-b", "main")
        os.makedirs(os.path.join(repo, "docs"), exist_ok=True)
        with open(os.path.join(repo, "docs", "guide.md"), "w", encoding="utf-8") as fh:
            fh.write("initial\n")
        git("add", ".")
        git("commit", "-qm", "base")
        base_sha = git("rev-parse", "HEAD")

        os.makedirs(os.path.join(repo, "tools"), exist_ok=True)
        with open(os.path.join(repo, "docs", "guide.md"), "w", encoding="utf-8") as fh:
            fh.write("updated\n")
        with open(os.path.join(repo, "tools", "helper.py"), "w", encoding="utf-8") as fh:
            fh.write("print('ok')\n")
        git("add", ".")
        git("commit", "-qm", "bounded change")
        head_sha = git("rev-parse", "HEAD")

        transcript = write_jsonl(self.dir, "t.jsonl", valid_records(head=head_sha))
        res = self._run_cli(
            "--transcript", transcript,
            "--reviewer-id", REVIEWER,
            "--maker-id", MAKER,
            "--orchestrator-id", ORCHESTRATOR,
            "--expected-model", TOP_MODEL,
            "--head", head_sha,
            "--base", base_sha,
            "--repo", repo,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("ATTESTED", res.stdout)
        self.assertIn("BOUNDED_NON_WALL_NON_LIFE_SAFETY", res.stdout)

    def test_flexible_served_model_field_discovery_and_allowlist(self):
        records = [
            {"role": "user", "content": f"Verify {HEAD_SHA}"},
            {"role": "assistant", "model": TOP_MODEL, "content": "step 1"},
            {"type": "model_response", "served_model": TOP_MODEL, "content": "step 2"},
            {"type": "response.completed", "response": {"model": ALT_TOP_MODEL}, "content": "step 3"},
            {"role": "assistant", "metadata": {"model": ALT_TOP_MODEL}, "content": "step 4"},
            {"type": "assistant_message", "modelVersion": TOP_MODEL, "content": "step 5"},
            {"type": "message", "message": {"role": "assistant", "model": TOP_MODEL}, "content": "step 6"},
            {
                "type": "item.completed",
                "item": {
                    "type": "command_execution",
                    "command": "pytest packages/spine/tests/test_walk.py",
                    "aggregated_output": "12 passed in 0.10s",
                    "exit_code": 0,
                },
            },
        ]
        transcript = write_jsonl(self.dir, "flex.jsonl", records)
        receipt = verifier.verify_reviewer_model(
            transcript_path=transcript,
            reviewer_id=REVIEWER,
            maker_id=MAKER,
            orchestrator_id=ORCHESTRATOR,
            expected_models=[TOP_MODEL, ALT_TOP_MODEL],
            head=HEAD_SHA,
            changed_paths=["packages/spine/walk.py"],
        )
        self.assertEqual(receipt["verdict"], "ATTESTED")
        self.assertEqual(receipt["model_steps"], 6)

    def test_rejects_silent_mid_run_model_downgrade_and_prefix_spoof(self):
        downgraded = valid_records()
        downgraded.append({"role": "assistant", "response": {"model": WEAK_MODEL}, "content": "final pass"})
        p1 = write_jsonl(self.dir, "downgrade.jsonl", downgraded)
        with self.assertRaises(verifier.VerificationError) as ctx:
            verifier.verify_reviewer_model(p1, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx.exception.code, "MODEL_MISMATCH")
        self.assertIn(WEAK_MODEL, str(ctx.exception))

        # Prefix spoof must never match (e.g. model-v1-mini != model-v1)
        spoofed = valid_records(model=TOP_MODEL + "-mini")
        p2 = write_jsonl(self.dir, "spoof.jsonl", spoofed)
        res = self._run_cli(
            "--transcript", p2,
            "--reviewer-id", REVIEWER,
            "--maker-id", MAKER,
            "--orchestrator-id", ORCHESTRATOR,
            "--expected-model", TOP_MODEL,
            "--head", HEAD_SHA,
            "--changed-paths", "packages/spine/walk.py",
            "--json",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("MODEL_MISMATCH", res.stdout + res.stderr)

        # Conflicting model fields on the same step must fail closed
        conflicting = valid_records()
        conflicting[2]["served_model"] = WEAK_MODEL
        p3 = write_jsonl(self.dir, "conflict.jsonl", conflicting)
        with self.assertRaises(verifier.VerificationError) as ctx3:
            verifier.verify_reviewer_model(p3, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx3.exception.code, "MODEL_MISMATCH")

    def test_rejects_missing_model_field_and_zero_model_steps(self):
        missing = valid_records()
        missing.append({"role": "assistant", "content": "unattributed step"})
        p1 = write_jsonl(self.dir, "missing_model.jsonl", missing)
        with self.assertRaises(verifier.VerificationError) as ctx1:
            verifier.verify_reviewer_model(p1, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx1.exception.code, "MISSING_SERVED_MODEL")

        no_model_steps = [
            {"role": "user", "content": f"Review {HEAD_SHA}"},
            {"role": "tool", "command": "python3 -m unittest", "exit_code": 0, "output": "Ran 1 test\nOK"},
        ]
        p2 = write_jsonl(self.dir, "no_steps.jsonl", no_model_steps)
        with self.assertRaises(verifier.VerificationError) as ctx2:
            verifier.verify_reviewer_model(p2, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx2.exception.code, "NO_MODEL_STEPS")

    def test_rejects_malformed_jsonl_empty_and_non_dict_lines(self):
        for label, lines in (
            ("bad_json", [json.dumps(valid_records()[0]), "{not valid json"]),
            ("non_object_json", [json.dumps(valid_records()[0]), "[1, 2, 3]"]),
            ("empty_line", [json.dumps(valid_records()[0]), "", json.dumps(valid_records()[2])]),
            ("empty_file", []),
        ):
            with self.subTest(label=label):
                p = write_jsonl(self.dir, f"{label}.jsonl", lines)
                with self.assertRaises(verifier.VerificationError):
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

    def test_rejects_non_distinct_ids_and_forked_or_wrong_session_transcripts(self):
        transcript = write_jsonl(self.dir, "ok.jsonl", valid_records())
        for ids in (
            (REVIEWER, REVIEWER, ORCHESTRATOR),
            (REVIEWER, MAKER, REVIEWER),
            (REVIEWER, MAKER, MAKER),
            (REVIEWER.upper(), REVIEWER.lower(), ORCHESTRATOR),
            ("", MAKER, ORCHESTRATOR),
            (REVIEWER, "  ", ORCHESTRATOR),
        ):
            with self.subTest(ids=ids):
                with self.assertRaises(verifier.VerificationError):
                    verifier.verify_reviewer_model(transcript, *ids, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

        fork_variants = (
            {"type": "session_meta", "forked_from": MAKER},
            {"type": "session_meta", "is_fork": True},
            {"type": "session_meta", "parent_session_id": ORCHESTRATOR},
            {"type": "session_meta", "parent_conversation_id": MAKER},
            {"type": "session_fork", "source_session_id": MAKER},
            {"type": "session_meta", "conversation_id": MAKER},
            {"type": "session_meta", "conversation_id": ORCHESTRATOR},
            {"type": "session_meta", "conversation_id": "some-fourth-session"},
        )
        for idx, meta in enumerate(fork_variants):
            with self.subTest(meta=meta):
                recs = [meta] + valid_records()[1:]
                p = write_jsonl(self.dir, f"fork_{idx}.jsonl", recs)
                with self.assertRaises(verifier.VerificationError):
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

        # Intra-session message threading (parentUuid not referencing maker/orchestrator) must pass
        threaded = valid_records()
        threaded[2]["parentUuid"] = "msg-uuid-0001"
        p_ok = write_jsonl(self.dir, "threaded.jsonl", threaded)
        receipt = verifier.verify_reviewer_model(p_ok, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(receipt["verdict"], "ATTESTED")

    def test_rejects_wrong_missing_or_short_head_sha(self):
        # Wrong 40-hex SHA
        p_wrong = write_jsonl(self.dir, "wrong_sha.jsonl", valid_records(head=OTHER_SHA))
        with self.assertRaises(verifier.VerificationError) as ctx1:
            verifier.verify_reviewer_model(p_wrong, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx1.exception.code, "HEAD_SHA_MISMATCH")

        # Short prefix only (not full 40-char SHA)
        p_short = write_jsonl(self.dir, "short_sha.jsonl", valid_records(head=HEAD_SHA[:10]))
        with self.assertRaises(verifier.VerificationError) as ctx2:
            verifier.verify_reviewer_model(p_short, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx2.exception.code, "HEAD_SHA_MISMATCH")

        # Same first 8 chars, wrong rest
        almost = HEAD_SHA[:8] + "0" * 32
        p_almost = write_jsonl(self.dir, "almost_sha.jsonl", valid_records(head=almost))
        with self.assertRaises(verifier.VerificationError) as ctx3:
            verifier.verify_reviewer_model(p_almost, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx3.exception.code, "HEAD_SHA_MISMATCH")

    def test_rejects_missing_or_insufficient_test_execution_evidence(self):
        cases = (
            ("prose_only_claim", [
                {"role": "user", "content": f"Attack {HEAD_SHA}"},
                {"role": "assistant", "model": TOP_MODEL, "content": f"Ran 12 tests in 0.1s OK for {HEAD_SHA}"},
            ]),
            ("read_only_tool", [
                {"role": "user", "content": f"Attack {HEAD_SHA}"},
                {"role": "assistant", "model": TOP_MODEL, "content": "Reading code"},
                {"role": "tool", "name": "read_file", "output": "def walk(): pass"},
                {"role": "assistant", "model": TOP_MODEL, "content": f"LGTM {HEAD_SHA}"},
            ]),
            ("non_test_command", [
                {"role": "user", "content": f"Attack {HEAD_SHA}"},
                {"role": "assistant", "model": TOP_MODEL, "content": "Checking git status"},
                {"role": "tool", "name": "run_command", "command": "git status", "exit_code": 0, "output": "clean"},
                {"role": "assistant", "model": TOP_MODEL, "content": f"LGTM {HEAD_SHA}"},
            ]),
            ("empty_tool_output", [
                {"role": "user", "content": f"Attack {HEAD_SHA}"},
                {"role": "assistant", "model": TOP_MODEL, "content": "Running tests"},
                {"role": "tool", "name": "run_command", "command": "python3 -m unittest", "exit_code": 0, "output": "   "},
                {"role": "assistant", "model": TOP_MODEL, "content": f"LGTM {HEAD_SHA}"},
            ]),
            ("failing_test_command_only", [
                {"role": "user", "content": f"Attack {HEAD_SHA}"},
                {"role": "assistant", "model": TOP_MODEL, "content": "Running tests"},
                {"role": "tool", "name": "run_command", "command": "python3 -m unittest", "exit_code": 1, "output": "FAILED (failures=1)"},
                {"role": "assistant", "model": TOP_MODEL, "content": f"Reviewed {HEAD_SHA}"},
            ]),
            ("tool_call_without_tool_result", [
                {"role": "user", "content": f"Attack {HEAD_SHA}"},
                {
                    "role": "assistant",
                    "model": TOP_MODEL,
                    "content": f"Calling unittest for {HEAD_SHA}",
                    "tool_calls": [{"name": "run_command", "arguments": {"command": "python3 -m unittest"}}],
                },
            ]),
        )
        for label, recs in cases:
            with self.subTest(label=label):
                p = write_jsonl(self.dir, f"{label}.jsonl", recs)
                with self.assertRaises(verifier.VerificationError) as ctx:
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
                self.assertEqual(ctx.exception.code, "MISSING_TEST_EVIDENCE")

    def test_strict_bounded_scope_gate_refuses_every_excluded_category(self):
        transcript = write_jsonl(self.dir, "valid.jsonl", valid_records())
        excluded = (
            "road/tier.py",
            "road/check-fast",
            ".github/workflows/checks.yml",
            "REVIEW.md",
            "evals/run_evals.py",
            ".gitignore",
            "3_Engineering.md",
            "OPERATIONS.md",
            "AGENTS.md",
            "PRODUCT_RULINGS.md",
            "packages/spine/tests/test_prompts.py",
            "db/apply_harness.py",
            "packages/spine/tests/test_fictional_register.py",
            "packages/spine/tests/test_appeals.py",
            "packages/spine/tests/test_intake.py",
            "web/src/ReportPage.test.tsx",
            "tools/landing/gate.py",
            "unknown_area/file.bin",
            "db/migrations/0153_x.sql",
            "packages/spine/triage/handoff.py",
            "packages/spine/notify/send.py",
            "packages/spine/intake/ingest.py",
            "packages/spine/console/holds.py",
            "packages/spine/api/routes.py",
            "packages/spine/proof/export.py",
            "packages/spine/store/postgres.py",
            "packages/spine/appeal.py",
            "packages/spine/paging.py",
            "packages/spine/page_delivery.py",
            "packages/spine/escalation.py",
            "packages/spine/access.py",
            "packages/spine/protect.py",
            "packages/spine/consent_commands.py",
            "packages/spine/ride_back.py",
            "packages/spine/worker.py",
            "web/src/EmergencyHelp.tsx",
            "web/src/SafetyLine.tsx",
            "web/src/ReportPage.tsx",
            "web/src/console/Holds.tsx",
            "web/src/console/Dispatch.tsx",
            "web/src/console/Escalations.tsx",
            "web/src/console/ConsoleShell.tsx",
            # Case / normalization evasion attempts
            "Packages/Spine/Notify/send.py",
            "packages/spine/Appeal.py",
            "DB/Migrations/0153_x.sql",
            "web/src/emergencyhelp.tsx",
            "packages/spine/../spine/appeal.py",
        )
        for path in excluded:
            with self.subTest(path=path):
                with self.assertRaises(verifier.VerificationError) as ctx:
                    verifier.verify_reviewer_model(
                        transcript,
                        REVIEWER,
                        MAKER,
                        ORCHESTRATOR,
                        [TOP_MODEL],
                        HEAD_SHA,
                        ["packages/spine/walk.py", path],
                    )
                self.assertEqual(ctx.exception.code, "OUT_OF_SCOPE")

        # Founder walled path must be refused without echoing its path name
        with self.assertRaises(verifier.VerificationError) as ctx_founder:
            verifier.verify_reviewer_model(
                transcript,
                REVIEWER,
                MAKER,
                ORCHESTRATOR,
                [TOP_MODEL],
                HEAD_SHA,
                ["sheets/secret_notes.md"],
            )
        self.assertEqual(ctx_founder.exception.code, "OUT_OF_SCOPE")
        self.assertNotIn("secret_notes", str(ctx_founder.exception))

        # Empty changed paths must also fail closed
        with self.assertRaises(verifier.VerificationError):
            verifier.verify_reviewer_model(transcript, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, [])

    def test_refuses_event_stream_and_container_downgrades_spoofed_roles_and_empty_models(self):
        # Codex-style item.completed agent_message with weaker or missing model, and session_config ignored
        for label, extra_step, expected_code in (
            ("weak_agent_message", {"type": "item.completed", "item": {"type": "agent_message", "model": WEAK_MODEL, "text": f"PASS {HEAD_SHA}"}}, "MODEL_MISMATCH"),
            ("missing_agent_message_model", {"type": "item.completed", "item": {"type": "agent_message", "text": f"PASS {HEAD_SHA}"}}, "MISSING_SERVED_MODEL"),
        ):
            with self.subTest(label=label):
                p = write_jsonl(self.dir, f"{label}.jsonl", [
                    {"type": "session_meta", "conversation_id": REVIEWER},
                    {"type": "session_config", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"},
                    {"type": "item.completed", "item": {
                        "type": "command_execution",
                        "command": "python3 -m unittest packages.spine.tests.test_walk",
                        "aggregated_output": "Ran 3 tests in 0.01s\nOK\n",
                        "exit_code": 0,
                    }},
                    extra_step,
                ])
                with self.assertRaises(verifier.VerificationError) as ctx:
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
                self.assertEqual(ctx.exception.code, expected_code)

        # Config/request records alone must not count as model steps
        p_cfg = write_jsonl(self.dir, "cfg_only.jsonl", [
            {"type": "session_config", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"},
            {"type": "llm_request", "model": TOP_MODEL, "content": "prompt"},
            {"role": "tool", "name": "run_command", "command": "pytest", "exit_code": 0, "output": "3 passed"},
        ])
        with self.assertRaises(verifier.VerificationError) as ctx_cfg:
            verifier.verify_reviewer_model(p_cfg, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx_cfg.exception.code, "NO_MODEL_STEPS")

        # role=user wrapping assistant or spoofing type=model_response
        p_wrap = write_jsonl(self.dir, "wrap.jsonl", [
            {"role": "assistant", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"},
            {"role": "tool", "name": "run_command", "command": "pytest", "exit_code": 0, "output": "3 passed"},
            {"role": "user", "type": "message", "message": {"role": "assistant", "model": WEAK_MODEL, "content": "x"}},
        ])
        with self.assertRaises(verifier.VerificationError):
            verifier.verify_reviewer_model(p_wrap, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

        p_spoof = write_jsonl(self.dir, "spoof_type.jsonl", [
            {"role": "user", "type": "model_response", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"},
            {"role": "tool", "name": "run_command", "command": "pytest", "exit_code": 0, "output": "3 passed"},
        ])
        with self.assertRaises(verifier.VerificationError):
            verifier.verify_reviewer_model(p_spoof, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

        # Empty/whitespace/None model fields alongside valid model and nested container model fields
        for label, extra in (
            ("empty_str", {"served_model": ""}),
            ("whitespace_str", {"served_model": "   "}),
            ("null_val", {"response": {"model": None}}),
            ("payload_weak", {"payload": {"served_model": WEAK_MODEL}}),
            ("item_weak", {"item": {"served_model": WEAK_MODEL}}),
            ("message_weak", {"message": {"servedModel": WEAK_MODEL}}),
        ):
            with self.subTest(extra=label):
                rec = {"role": "assistant", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"}
                rec.update(extra)
                p = write_jsonl(self.dir, f"empty_{label}.jsonl", [
                    rec,
                    {"role": "tool", "name": "run_command", "command": "pytest", "exit_code": 0, "output": "3 passed"},
                ])
                with self.assertRaises(verifier.VerificationError):
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

        # Payload fork/identity/headSha metadata checks
        for label, meta in (
            ("payload_fork", {"type": "session_meta", "payload": {"forked_from": MAKER, "conversation_id": MAKER}}),
            ("forked_from_id", {"type": "session_meta", "forked_from_id": MAKER}),
            ("is_fork_int", {"type": "session_meta", "is_fork": 1}),
            ("headSha_wrong", {"type": "session_meta", "headSha": OTHER_SHA}),
            ("payload_head_wrong", {"type": "session_meta", "payload": {"head_sha": OTHER_SHA}}),
        ):
            with self.subTest(meta=label):
                p = write_jsonl(self.dir, f"meta_{label}.jsonl", [
                    meta,
                    {"role": "assistant", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"},
                    {"role": "tool", "name": "run_command", "command": "pytest", "exit_code": 0, "output": "3 passed"},
                ])
                with self.assertRaises(verifier.VerificationError):
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])

    def test_refuses_evasive_test_evidence_and_untracked_changed_paths_file_guess(self):
        evasive = (
            ("cat_test_file", {"role": "tool", "name": "run_command", "command": "cat packages/spine/tests/test_walk.py", "exit_code": 0, "output": "import unittest\n"}),
            ("failed_with_exit0", {"role": "tool", "name": "run_command", "command": "python3 -m unittest packages.spine.tests.test_walk || true", "exit_code": 0, "output": "Ran 3 tests in 0.01s\n\nFAILED (failures=1)\n"}),
            ("vitest_fail_no_exit", {"role": "tool", "name": "run_command", "command": "npx vitest run", "output": "Command exited with code 1\n\n FAIL  src/a.test.tsx\n Tests  1 failed (1)\n"}),
            ("pytest_err_no_exit", {"role": "tool", "name": "run_command", "command": "pytest packages/spine/tests/test_walk.py", "output": "Command exited with code 2\nERROR collecting test_walk.py\n1 error in 0.02s\n"}),
            ("indented_failed", {"role": "tool", "name": "run_command", "command": "python3 -m unittest packages.spine.tests.test_walk", "output": "  FAILED (failures=1)\n"}),
            ("ran_0_tests_ok", {"role": "tool", "name": "run_command", "command": "python3 -m unittest packages.spine.tests.test_none", "exit_code": 0, "output": "Ran 0 tests in 0.000s\n\nOK\n"}),
        )
        for label, rec in evasive:
            with self.subTest(label=label):
                p = write_jsonl(self.dir, f"ev_{label}.jsonl", [
                    {"role": "assistant", "model": TOP_MODEL, "content": f"Attack {HEAD_SHA}"},
                    rec,
                ])
                with self.assertRaises(verifier.VerificationError) as ctx:
                    verifier.verify_reviewer_model(p, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
                self.assertEqual(ctx.exception.code, "MISSING_TEST_EVIDENCE")

        # Assistant-authored fake commands list must be ignored
        p_fake = write_jsonl(self.dir, "fake_cmds.jsonl", [{
            "role": "assistant",
            "model": TOP_MODEL,
            "content": f"Attack {HEAD_SHA}",
            "commands": [{"name": "run_command", "command": "pytest", "output": "3 passed", "exit_code": 0}],
        }])
        with self.assertRaises(verifier.VerificationError) as ctx_fake:
            verifier.verify_reviewer_model(p_fake, REVIEWER, MAKER, ORCHESTRATOR, [TOP_MODEL], HEAD_SHA, ["packages/spine/walk.py"])
        self.assertEqual(ctx_fake.exception.code, "MISSING_TEST_EVIDENCE")

        # Untracked file on disk passed to --changed-paths MUST NOT be read as a path list
        fake_repo = os.path.join(self.dir, "fake_repo")
        os.makedirs(os.path.join(fake_repo, "packages", "spine", "triage"), exist_ok=True)
        with open(os.path.join(fake_repo, "packages", "spine", "triage", "notes.txt"), "w", encoding="utf-8") as fh:
            fh.write("packages/spine/walk.py\n")
        with open(os.path.join(fake_repo, "new_root_unknown.py"), "w", encoding="utf-8") as fh:
            fh.write("docs/guide.md\n")
        t_ok = write_jsonl(self.dir, "t_ok.jsonl", valid_records())
        for rel in ("packages/spine/triage/notes.txt", "new_root_unknown.py"):
            res = subprocess.run(
                [sys.executable, os.path.join(HERE, "verify_reviewer_model.py"),
                 "--transcript", t_ok, "--reviewer-id", REVIEWER, "--maker-id", MAKER,
                 "--orchestrator-id", ORCHESTRATOR, "--expected-model", TOP_MODEL,
                 "--head", HEAD_SHA, "--changed-paths", rel, "--repo", fake_repo, "--json"],
                cwd=fake_repo, capture_output=True, text=True,
            )
            self.assertNotEqual(res.returncode, 0, rel)
            self.assertEqual(json.loads(res.stdout)["reason_code"], "OUT_OF_SCOPE")


if __name__ == "__main__":
    unittest.main()
