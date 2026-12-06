#!/usr/bin/env python3
"""Tests of road/verify_reviewer_model.py: deterministic served-model attestation from harness transcripts.

    python3 -I -B road/test_verify_reviewer_model.py
    python3 -m unittest road.test_verify_reviewer_model

Fictional identifiers only (`model-alpha-1`, `model-beta-2`, `orion-*`, `vega-*`). No network, no database."""
import contextlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import verify_reviewer_model as vrm  # noqa: E402


def _write_lines(folder, name, lines):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for line in lines:
            if isinstance(line, str):
                fh.write(line + "\n")
            else:
                fh.write(json.dumps(line) + "\n")
    return path


def _run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = vrm.main(argv)
    return code, out.getvalue(), err.getvalue()


class TestModelIdAndFamily(unittest.TestCase):
    def test_valid_model_ids(self):
        for model_id in (
            "model-alpha-1",
            "model-beta-2.5",
            "provider-a/orion-3-pro:latest",
            "us.cloud.fict-sonnet-4-5-v1:0",
            "alpha.1",
            "alpha.2.5-pro",
            "vega_2026_01",
            "m3-mini",
            "a1",
            "a" * 128,
        ):
            with self.subTest(model_id=model_id):
                self.assertTrue(vrm.is_valid_model_id(model_id))

    def test_invalid_model_ids_fail_closed(self):
        for bad in (
            "",
            "   ",
            " model-alpha-1",
            "model-alpha-1 ",
            "model alpha 1",
            "model-alpha-1\n",
            "model-alpha-1\r",
            "model-alpha-1\x00",
            "-leading-dash",
            ".leading-dot",
            "trailing-dash-",
            "trailing-dot.",
            "123456",
            "2026-01-01",
            "provider/",
            "provider/---",
            "provider/:latest",
            "provider/___:tag",
            "a/:",
            "alpha-1:tag/---",
            "alpha-1:tag/beta-2",
            "provider/123",
            "provider/.",
            "alpha-1:",
            "alpha-1::latest",
            "alpha-1:a:b",
            "reviewer@example.edu",
            "`model-alpha-1`",
            "a" * 129,
            None,
            123,
            True,
            ["model-alpha-1"],
            {"model": "model-alpha-1"},
        ):
            with self.subTest(bad=bad):
                self.assertFalse(vrm.is_valid_model_id(bad))

    def test_same_family_detection(self):
        pairs = (
            ("model-alpha-1", "model-alpha-1"),
            ("model-alpha-1", "model-alpha-2"),
            ("model-alpha-1-pro", "model-alpha-2-mini"),
            ("model-alpha-fast-1", "model-alpha-max-2"),
            ("provider-a/model-alpha-1", "provider-b/model-alpha-2:high"),
            ("orion-pro-20260101", "orion-mini-20260201"),
            ("orion-v1", "orion-v2-turbo"),
            ("orion_r1", "orion_r2"),
            ("orion:latest", "orion:high"),
            ("orion:latest", "orion"),
            ("orion-flash-lite", "orion-pro"),
            ("orion-pro2", "orion-mini"),
            ("orion-coder-2", "orion-2-coder"),
            ("alpha-pro-vision", "alpha-2.5-pro"),
            ("alpha.1", "alpha-1"),
            ("alpha.2.5-pro", "alpha-2.5-pro"),
            ("fict-opus-4-6", "fict-sonnet-4-6"),
            ("fict-opus-4-6", "fict-3-5-sonnet-20241022"),
            ("fict-haiku-4-5", "fict-sonnet-4-6"),
            ("us.cloud.fict-sonnet-4-5-v1:0", "fict-sonnet-4-5"),
            ("provider.alpha-4-5", "alpha-4-6"),
            ("us.cloud.alpha.2.5-pro", "alpha-2.5-pro"),
            ("alpha1", "alpha2"),
            ("alpha2-pro", "alpha1"),
            ("MODEL-ALPHA-1", "model-alpha-2"),
            ("m3-mini", "m3-pro"),
        )
        for left, right in pairs:
            with self.subTest(left=left, right=right):
                self.assertEqual(vrm.model_family(left), vrm.model_family(right))

    def test_distinct_family_detection(self):
        pairs = (
            ("model-alpha-1", "model-beta-2"),
            ("model-alpha-1", "model-beta-1"),
            ("orion-pro-2", "vega-pro-2"),
            ("provider-a/model-alpha-1", "provider-a/model-beta-1"),
            ("alpha-1", "beta-1"),
            ("fict-sonnet-4-6", "vega-pro-2"),
            ("m3-mini", "m4-mini"),
        )
        for left, right in pairs:
            with self.subTest(left=left, right=right):
                self.assertNotEqual(vrm.model_family(left), vrm.model_family(right))

    def test_model_family_rejects_invalid_id_and_handles_leading_digits(self):
        with self.assertRaises(ValueError):
            vrm.model_family("not a model id")
        with self.assertRaises(ValueError):
            vrm.model_family("provider/---")
        self.assertEqual(vrm.model_family("1.2-alpha-3"), "1-2-alpha")


class TestVerdictParsing(unittest.TestCase):
    def test_valid_verdict_headers_and_model_lines(self):
        cases = (
            ("VERDICT: PASS\nServed model: model-alpha-1\nAttacked endpoints.\n", "PASS", "model-alpha-1"),
            ("  VERDICT: PASS  \nServed model: model-alpha-1\n", "PASS", "model-alpha-1"),
            ("VERDICT: BLOCK\nServed-Model: `model-beta-2`\nFINDING: edge case\n", "BLOCK", "model-beta-2"),
            (
                "VERDICT: BLOCK\nServed model: model-alpha-1\n\nFINDING: mismatch\n```\nServed model: model-beta-2\n```\n",
                "BLOCK",
                "model-alpha-1",
            ),
            (
                "VERDICT: BLOCK\nServed model: model-alpha-1\nFINDING: mismatch\nServed model: model-beta-2\n",
                "BLOCK",
                "model-alpha-1",
            ),
            ("VERDICT: CANNOT JUDGE\r\n  SERVED_MODEL: provider-a/orion-2:latest  \r\n", "CANNOT JUDGE", "provider-a/orion-2:latest"),
        )
        for text, exp_verdict, exp_model in cases:
            with self.subTest(exp_verdict=exp_verdict, text=text[:30]):
                self.assertEqual(vrm.parse_verdict_text(text), (exp_verdict, exp_model))

    def test_verdict_missing_or_invalid_header_refused(self):
        for bad in (
            "Served model: model-alpha-1\n",
            "VERDICT: MAYBE\nServed model: model-alpha-1\n",
            "\nVERDICT: PASS\nServed model: model-alpha-1\n",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(vrm.AttestationError) as ctx:
                    vrm.parse_verdict_text(bad)
                self.assertEqual(ctx.exception.code, "verdict_missing_header")

    def test_verdict_missing_multiple_or_invalid_served_model_refused(self):
        for body_only in (
            "VERDICT: PASS\nNo model declared here.\n",
            "VERDICT: PASS\n```\nServed model: model-alpha-1\n```\n",
            "VERDICT: PASS\n~~~\nServed model: model-alpha-1\n~~~\n",
            "VERDICT: PASS\n\nServed model: model-alpha-1\n",
            "VERDICT: PASS\n## Notes\nServed model: model-alpha-1\n",
            "VERDICT: BLOCK\nFINDING: no header\nServed model: model-alpha-1\n",
        ):
            with self.subTest(body_only=body_only):
                with self.assertRaises(vrm.AttestationError) as ctx:
                    vrm.parse_verdict_text(body_only)
                self.assertEqual(ctx.exception.code, "verdict_missing_served_model")

        with self.assertRaises(vrm.AttestationError) as ctx:
            vrm.parse_verdict_text(
                "VERDICT: PASS\nServed model: model-alpha-1\nServed model: model-beta-2\n"
            )
        self.assertEqual(ctx.exception.code, "verdict_multiple_served_models")

        with self.assertRaises(vrm.AttestationError) as ctx:
            vrm.parse_verdict_text(
                "VERDICT: PASS\nServed model: model-alpha-1\nServed model: model-alpha-1\n"
            )
        self.assertEqual(ctx.exception.code, "verdict_multiple_served_models")

        for bad_line in (
            "Served model: ",
            "Served model: model-alpha-1 or model-beta-2",
            "Served model: ``model-alpha-1``",
            "Served model: `model-alpha-1",
            "Served model: model-alpha-1`",
        ):
            with self.subTest(bad_line=bad_line):
                with self.assertRaises(vrm.AttestationError) as ctx:
                    vrm.parse_verdict_text(f"VERDICT: PASS\n{bad_line}\n")
                self.assertEqual(ctx.exception.code, "verdict_invalid_served_model")


class TestTranscriptVerification(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_supported_harness_metadata_shapes_verify_cleanly(self):
        shapes = (
            ("assistant_message", [
                {"type": "user", "message": {"role": "user", "content": "Review this change"}},
                {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": [{"type": "text", "text": "Done"}]}},
            ]),
            ("turn_context_payload", [
                {"type": "turn_context", "payload": {"model": "model-alpha-1"}},
                {"type": "assistant", "message": {"role": "assistant", "content": "Checked tests."}},
            ]),
            ("session_meta_metadata", [
                {"type": "session_meta", "metadata": {"served_model": "model-alpha-1"}},
            ]),
            ("response_harness_metadata", [
                {"type": "response", "harness_metadata": {"served_model": "model-alpha-1"}},
            ]),
            ("response_payload_assistant_message", [
                {"type": "response", "payload": {"type": "message", "role": "assistant", "model": "model-alpha-1"}},
            ]),
            ("response_turn_metadata", [
                {"type": "response_metadata", "turn_metadata": {"model": "model-alpha-1"}},
            ]),
            ("bare_assistant_role", [
                {"role": "assistant", "served_model": "model-alpha-1", "content": "ok"},
            ]),
        )
        for label, records in shapes:
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"{label}.jsonl", records)
                res = vrm.verify_transcript(path, expected_model="model-alpha-1", maker_model="model-beta-2")
                self.assertTrue(res.ok, res.reason)
                self.assertEqual(res.served_model, "model-alpha-1")
                self.assertEqual(res.served_models, ["model-alpha-1"])
                self.assertEqual(res.model_family, "model-alpha")
                self.assertEqual(res.maker_family, "model-beta")
                self.assertTrue(res.cross_family)
                self.assertEqual(res.attested_records, 1)
                self.assertEqual(res.total_records, len(records))
                self.assertIsNone(res.error_code)

    def test_blank_lines_and_multiple_matching_turns_counted_accurately(self):
        path = _write_lines(self.dir, "multi.jsonl", [
            "",
            {"type": "turn_context", "payload": {"model": "model-alpha-1"}},
            "   ",
            {"type": "user", "message": {"role": "user", "content": "Run probes"}},
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": "Turn 1"}},
            {"type": "assistant", "served_model": "model-alpha-1", "message": {"role": "assistant", "model": "model-alpha-1"}},
        ])
        res = vrm.verify_transcript(path)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.served_model, "model-alpha-1")
        self.assertEqual(res.attested_records, 3)
        self.assertEqual(res.total_records, 4)

    def test_missing_empty_directory_symlink_oversize_and_bad_utf8_fail_closed(self):
        missing = os.path.join(self.dir, "does-not-exist.jsonl")
        res = vrm.verify_transcript(missing)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "missing_file")

        empty = _write_lines(self.dir, "empty.jsonl", [])
        res = vrm.verify_transcript(empty)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "empty_transcript")

        blank = _write_lines(self.dir, "blank.jsonl", ["", "   \t  "])
        res = vrm.verify_transcript(blank)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "empty_transcript")

        res = vrm.verify_transcript(self.dir)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "non_regular_file")

        fifo_path = os.path.join(self.dir, "pipe.jsonl")
        os.mkfifo(fifo_path)
        res = vrm.verify_transcript(fifo_path)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "non_regular_file")

        res = vrm.verify_transcript(os.path.join(self.dir, "bad\x00path.jsonl"))
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_argument")

        real = _write_lines(self.dir, "real.jsonl", [
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1"}},
        ])
        link = os.path.join(self.dir, "link.jsonl")
        os.symlink(real, link)
        res = vrm.verify_transcript(link)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "symlink_refused")

        res = vrm.verify_transcript(real, max_transcript_bytes=10)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "file_too_large")

        exact_size = os.path.getsize(real)
        res = vrm.verify_transcript(real, max_transcript_bytes=exact_size)
        self.assertTrue(res.ok, res.reason)
        res = vrm.verify_transcript(real, max_transcript_bytes=exact_size - 1)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "file_too_large")

        # Growing file: fstat reports 0 bytes, but actual read exceeds max_bytes (M38)
        fake_stat = mock.MagicMock(st_mode=stat.S_IFREG | 0o600, st_size=0)
        with mock.patch("os.fstat", return_value=fake_stat):
            res = vrm.verify_transcript(real, max_transcript_bytes=exact_size - 1)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "file_too_large")

        for bad_bound in (0, -5, True):
            with self.subTest(bad_bound=bad_bound):
                res = vrm.verify_transcript(real, max_transcript_bytes=bad_bound)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "invalid_argument")

        # Multi-chunk (> 64 KiB) transcript and CRLF line endings
        big = os.path.join(self.dir, "big_crlf.jsonl")
        line = json.dumps({
            "type": "assistant",
            "message": {"role": "assistant", "model": "model-alpha-1", "content": "x" * 1000},
        })
        with open(big, "w", encoding="utf-8", newline="") as fh:
            for _ in range(70):
                fh.write(line + "\r\n")
        res = vrm.verify_transcript(big)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.attested_records, 70)
        self.assertEqual(res.total_records, 70)

        bad_utf8 = os.path.join(self.dir, "bad.jsonl")
        with open(bad_utf8, "wb") as fh:
            fh.write(b"\xff\xfe\xfd\n")
        res = vrm.verify_transcript(bad_utf8)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_utf8")

    def test_malformed_json_non_object_duplicate_keys_and_non_finite_constants_fail_closed(self):
        malformed = _write_lines(self.dir, "bad_json.jsonl", [
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1"}},
            '{"type": "assistant", "broken": ',
        ])
        res = vrm.verify_transcript(malformed)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "malformed_json")
        self.assertIn("line 2", res.reason)

        for label, line in (
            ("array", '["model-alpha-1"]'),
            ("string", '"model-alpha-1"'),
            ("number", "42"),
            ("null", "null"),
            ("bool", "true"),
        ):
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"non_obj_{label}.jsonl", [line])
                res = vrm.verify_transcript(path)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "non_object_record")

        dup = _write_lines(self.dir, "dup.jsonl", [
            '{"type": "assistant", "model": "model-beta-2", "model": "model-alpha-1"}',
        ])
        res = vrm.verify_transcript(dup)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "duplicate_json_key")

        nan_line = _write_lines(self.dir, "nan.jsonl", [
            '{"type": "assistant", "model": "model-alpha-1", "score": NaN}',
        ])
        res = vrm.verify_transcript(nan_line)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "malformed_json")

        deep = _write_lines(self.dir, "deep.jsonl", [
            '{"a":' * 2000 + "1" + "}" * 2000,
        ])
        res = vrm.verify_transcript(deep)
        self.assertFalse(res.ok)
        self.assertIn(res.error_code, ("malformed_json", "no_attested_model"))

        # Deterministic RecursionError probe across all Python versions / C-stack sizes
        with mock.patch.object(vrm.json, "loads", side_effect=RecursionError("maximum recursion depth exceeded")):
            code, out, err = _run_cli(["--transcript", deep, "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error_code"], "malformed_json")
        self.assertIn("line 1", payload["reason"])

    def test_prose_spoofing_and_untrusted_record_types_cannot_attest_model(self):
        spoofs = (
            ("prose_string", [
                {"type": "assistant", "message": {"role": "assistant", "content": "Served model: model-alpha-1"}},
            ]),
            ("prose_blocks", [
                {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": '{"served_model": "model-alpha-1"}'}]}},
            ]),
            ("prose_dict_content", [
                {"type": "assistant", "message": {"role": "assistant", "content": {"model": "model-alpha-1", "served_model": "model-alpha-1"}}},
            ]),
            ("user_record_with_model", [
                {"type": "user", "model": "model-alpha-1", "message": {"role": "user", "model": "model-alpha-1", "content": "hi"}},
            ]),
            ("user_record_without_role", [
                {"type": "user", "model": "model-alpha-1", "content": "hi"},
            ]),
            ("untyped_roleless_object", [
                {"model": "model-alpha-1", "served_model": "model-alpha-1"},
            ]),
            ("tool_result_with_model", [
                {"type": "tool_result", "model": "model-alpha-1", "served_model": "model-alpha-1", "output": "ok"},
            ]),
            ("tool_use_with_model", [
                {"type": "tool_use", "input": {"model": "model-alpha-1"}, "model": "model-alpha-1"},
            ]),
            ("system_record_with_model", [
                {"type": "system", "model": "model-alpha-1", "metadata": {"served_model": "model-alpha-1"}},
            ]),
            ("response_wrapping_user_payload", [
                {"type": "response", "payload": {"role": "user", "model": "model-alpha-1"}},
            ]),
            ("response_top_level_user_role", [
                {"type": "response", "role": "user", "model": "model-alpha-1"},
            ]),
            ("response_metadata_user_role", [
                {"type": "response", "metadata": {"role": "user", "served_model": "model-alpha-1"}},
            ]),
            ("response_turn_metadata_tool_role", [
                {"type": "response_metadata", "turn_metadata": {"role": "tool", "model": "model-alpha-1"}},
            ]),
            ("response_harness_metadata_system_role", [
                {"type": "response", "harness_metadata": {"role": "system", "served_model": "model-alpha-1"}},
            ]),
            ("response_payload_tool_result_type", [
                {"type": "response", "payload": {"type": "tool_result", "model": "model-alpha-1"}},
            ]),
            ("response_payload_function_call_output_type", [
                {"type": "response", "payload": {"type": "function_call_output", "model": "model-alpha-1"}},
            ]),
            ("response_payload_message_without_assistant_role", [
                {"type": "response", "payload": {"type": "message", "model": "model-alpha-1"}},
            ]),
            ("bare_assistant_role_with_payload_only", [
                {"role": "assistant", "payload": {"model": "model-alpha-1"}},
            ]),
            ("bare_user_role", [
                {"role": "user", "model": "model-alpha-1"},
            ]),
            ("non_string_type_ignored", [
                {"type": 123, "role": "assistant", "model": "model-alpha-1"},
            ]),
            ("unknown_record_type", [
                {"type": "custom_event", "model": "model-alpha-1"},
            ]),
        )
        for label, records in spoofs:
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"spoof_{label}.jsonl", records)
                res = vrm.verify_transcript(path)
                self.assertFalse(res.ok, f"spoof {label} should fail closed")
                self.assertEqual(res.error_code, "no_attested_model")
                self.assertIsNone(res.served_model)
                self.assertEqual(res.served_models, [])

    def test_contradictory_assistant_role_or_malformed_containers_fail_closed(self):
        cases = (
            ("assistant_type_user_role", {"type": "assistant", "message": {"role": "user", "model": "model-alpha-1"}}),
            ("assistant_top_level_user_role", {"type": "assistant", "role": "user", "model": "model-alpha-1"}),
            ("assistant_metadata_user_role", {"type": "assistant", "metadata": {"role": "user", "model": "model-alpha-1"}}),
            ("assistant_payload_tool_result_type", {"type": "assistant", "payload": {"type": "tool_result", "model": "model-alpha-1"}}),
            ("assistant_non_dict_message", {"type": "assistant", "message": "not-a-dict", "model": "model-alpha-1"}),
            ("response_non_dict_metadata", {"type": "response", "metadata": ["bad"], "model": "model-alpha-1"}),
            ("turn_context_non_dict_payload", {"type": "turn_context", "payload": "model-alpha-1"}),
            ("session_meta_non_dict_payload", {"type": "session_meta", "payload": ["bad"]}),
        )
        for label, rec in cases:
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"struct_{label}.jsonl", [rec])
                res = vrm.verify_transcript(path)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "invalid_record_structure")

    def test_invalid_model_value_and_same_record_conflict_fail_closed(self):
        for label, value in (
            ("empty", ""),
            ("spaces", "   "),
            ("int", 42),
            ("bool", True),
            ("null", None),
            ("email_shape", "reviewer@example.edu"),
            ("trailing_nl", "model-alpha-1\n"),
        ):
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"badval_{label}.jsonl", [
                    {"type": "assistant", "message": {"role": "assistant", "model": value}},
                ])
                res = vrm.verify_transcript(path)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "invalid_model_value")

        conflict = _write_lines(self.dir, "conflict.jsonl", [
            {"type": "assistant", "served_model": "model-alpha-1", "message": {"role": "assistant", "model": "model-beta-2"}},
        ])
        res = vrm.verify_transcript(conflict)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "conflicting_record_models")

    def test_mixed_or_switched_served_models_mid_session_rejected(self):
        mixed = _write_lines(self.dir, "mixed.jsonl", [
            {"type": "turn_context", "payload": {"model": "model-beta-2"}},
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1"}},
            {"type": "assistant", "message": {"role": "assistant", "model": "model-beta-2"}},
        ])
        res = vrm.verify_transcript(mixed)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "mixed_served_models")
        self.assertIsNone(res.served_model)
        self.assertEqual(res.served_models, ["model-alpha-1", "model-beta-2"])

    def test_expected_model_verdict_file_and_cross_family_enforcement(self):
        transcript = _write_lines(self.dir, "ok.jsonl", [
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1"}},
        ])
        good_verdict = _write_lines(self.dir, "verdict_ok.txt", [
            "VERDICT: PASS",
            "Served model: model-alpha-1",
            "Attacked all boundaries.",
        ])
        wrong_verdict = _write_lines(self.dir, "verdict_wrong.txt", [
            "VERDICT: PASS",
            "Served model: model-beta-2",
        ])

        res = vrm.verify_transcript(
            transcript,
            expected_model="model-alpha-1",
            verdict_path=good_verdict,
            maker_model="model-beta-2",
        )
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.verdict, "PASS")
        self.assertEqual(res.verdict_model, "model-alpha-1")
        self.assertTrue(res.cross_family)

        res = vrm.verify_transcript(transcript, expected_model="model-beta-2")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "expected_model_mismatch")

        res = vrm.verify_transcript(transcript, verdict_path=wrong_verdict)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "verdict_model_mismatch")
        self.assertEqual(res.verdict_model, "model-beta-2")

        res = vrm.verify_transcript(transcript, maker_model="model-alpha-2")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "same_model_family")
        self.assertFalse(res.cross_family)

        res = vrm.verify_transcript(transcript, expected_model="bad model")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_expected_model")

        res = vrm.verify_transcript(transcript, maker_model="bad model")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_maker_model")

        with mock.patch.object(vrm, "model_family", side_effect=ValueError("synthetic")):
            res = vrm.verify_transcript(transcript, maker_model="model-beta-2")
            self.assertFalse(res.ok)
            self.assertEqual(res.error_code, "invalid_maker_model")
            res = vrm.verify_transcript(transcript)
            self.assertFalse(res.ok)
            self.assertEqual(res.error_code, "invalid_model_value")

        verdict_link = os.path.join(self.dir, "verdict_link.txt")
        os.symlink(good_verdict, verdict_link)
        res = vrm.verify_transcript(transcript, verdict_path=verdict_link)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "symlink_refused")

        res = vrm.verify_transcript(transcript, verdict_path=good_verdict, verdict_text="VERDICT: PASS\nServed model: model-alpha-1\n")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_argument")

        res = vrm.verify_transcript(transcript, verdict_path=os.path.join(self.dir, "missing_verdict.txt"))
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "missing_file")

        res = vrm.verify_transcript(transcript, verdict_path=good_verdict, max_verdict_bytes=5)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "file_too_large")

        res = vrm.verify_transcript(transcript, verdict_text="")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "verdict_missing_header")

        for verdict_label in ("BLOCK", "CANNOT JUDGE"):
            res = vrm.verify_transcript(
                transcript,
                verdict_text=f"VERDICT: {verdict_label}\nServed model: model-alpha-1\n",
            )
            self.assertTrue(res.ok, res.reason)
            self.assertEqual(res.verdict, verdict_label)

    def test_unicode_line_separator_does_not_split_jsonl_or_verdict_lines(self):
        # U+2028 inside JSON string must stay one JSON line, not split into invalid fragments
        path = _write_lines(self.dir, "u2028.jsonl", [
            '{"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": "a\\u2028b"}}',
        ])
        res = vrm.verify_transcript(path)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.total_records, 1)

        # Raw U+2028 inside a verdict line must NOT split a spoofed Served model line into its own header
        verdict = "VERDICT: PASS\nNote: text\u2028Served model: model-alpha-1\n"
        res = vrm.verify_transcript(path, verdict_text=verdict)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "verdict_missing_served_model")


class TestCliAndNoLeakage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_cli_json_and_text_outputs_and_exit_codes(self):
        transcript = _write_lines(self.dir, "session.jsonl", [
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": "OK"}},
        ])
        verdict = _write_lines(self.dir, "verdict.txt", [
            "VERDICT: PASS",
            "Served model: model-alpha-1",
        ])

        code, out, err = _run_cli([
            "--transcript", transcript,
            "--expected-model", "model-alpha-1",
            "--verdict-file", verdict,
            "--maker-model", "model-beta-2",
            "--json",
        ])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["served_model"], "model-alpha-1")
        self.assertEqual(data["served_models"], ["model-alpha-1"])
        self.assertEqual(data["verdict"], "PASS")
        self.assertTrue(data["cross_family"])

        code, out, err = _run_cli(["--transcript", transcript])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(len(out.strip().splitlines()), 1)
        self.assertIn("OK:", out)
        self.assertIn("model-alpha-1", out)

        code, out, err = _run_cli(["--transcript", transcript, "--expected-model", "model-beta-2", "--json"])
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertEqual(data["error_code"], "expected_model_mismatch")

        code, out, err = _run_cli(["--transcript", os.path.join(self.dir, "nope.jsonl")])
        self.assertEqual(code, 2)
        self.assertIn("FAIL [missing_file]:", out)

        code, out, err = _run_cli(["--transcript", transcript, "--max-bytes", "0"])
        self.assertEqual(code, 2)
        self.assertIn("FAIL [invalid_argument]:", out)

    def test_never_leaks_transcript_or_verdict_body_on_success_or_error(self):
        sentinel_a = "SENTINEL-TRANSCRIPT-BODY-NEVER-PRINT-A"
        sentinel_b = "SENTINEL-MALFORMED-LINE-NEVER-PRINT-B"
        sentinel_c = "SENTINEL-VERDICT-BODY-NEVER-PRINT-C"

        good = _write_lines(self.dir, "good.jsonl", [
            {"type": "user", "message": {"role": "user", "content": sentinel_a}},
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": sentinel_a}},
        ])
        verdict = _write_lines(self.dir, "verdict.txt", [
            "VERDICT: PASS",
            "Served model: model-beta-2",
            sentinel_c,
        ])
        bad_json = _write_lines(self.dir, "bad.jsonl", [
            f'{{"type": "assistant", "content": "{sentinel_b}',
        ])

        for argv in (
            ["--transcript", good],
            ["--transcript", good, "--json"],
            ["--transcript", good, "--verdict-file", verdict],
            ["--transcript", good, "--verdict-file", verdict, "--json"],
            ["--transcript", bad_json],
            ["--transcript", bad_json, "--json"],
        ):
            _code, out, err = _run_cli(argv)
            combined = out + err
            for sentinel in (sentinel_a, sentinel_b, sentinel_c):
                self.assertNotIn(sentinel, combined)

        # Unvalidated CLI expected_model/maker_model must never echo into early-error JSON or text output
        poison_a = "bad\n::error::LEAK-A"
        poison_b = "bad\n::error::LEAK-B"
        for argv in (
            ["--transcript", good, "--expected-model", poison_a, "--maker-model", poison_b, "--json"],
            ["--transcript", good, "--expected-model", poison_a, "--maker-model", poison_b],
        ):
            code, out, err = _run_cli(argv)
            self.assertEqual(code, 2)
            self.assertNotIn("LEAK-A", out + err)
            self.assertNotIn("LEAK-B", out + err)

        res = vrm.verify_transcript(
            good,
            verdict_path=verdict,
            verdict_text="VERDICT: PASS\nServed model: model-alpha-1\n",
            expected_model=poison_a,
            maker_model=poison_b,
        )
        self.assertFalse(res.ok)
        self.assertIsNone(res.expected_model)
        self.assertIsNone(res.maker_model)

    def test_sanitize_line_strips_controls_and_runner_commands(self):
        self.assertEqual(vrm._sanitize_line("line1\nline2\r\x00"), "line1?line2??")
        self.assertEqual(vrm._sanitize_line("::error::bad"), "\\::error::bad")
        self.assertEqual(vrm._sanitize_line("  ::notice::bad"), "\\  ::notice::bad")
        self.assertEqual(vrm._sanitize_line("ok ##[cmd]x"), "ok #\\x23[cmd]x")

    def test_subprocess_public_entrypoint(self):
        transcript = _write_lines(self.dir, "sub.jsonl", [
            {"type": "turn_context", "payload": {"model": "model-alpha-1"}},
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": "Clean"}},
        ])
        script = os.path.join(HERE, "verify_reviewer_model.py")
        proc = subprocess.run(
            [sys.executable, script, "--transcript", transcript, "--expected-model", "model-alpha-1", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["served_model"], "model-alpha-1")


if __name__ == "__main__":
    unittest.main()
