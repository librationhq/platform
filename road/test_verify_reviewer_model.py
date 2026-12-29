#!/usr/bin/env python3
"""Tests of road/verify_reviewer_model.py and model-agnostic review policy.

    python3 -I -B road/test_verify_reviewer_model.py
    python3 -m unittest road.test_verify_reviewer_model

No network, no database."""
import contextlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import verify_reviewer_model as vrm  # noqa: E402


def _write_lines(folder, name, lines, *, bom=False):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        if bom:
            fh.write("\ufeff")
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


class TestModelIdAndPolicyGuards(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_model_ids(self):
        for model_id in (
            "model-alpha-1",
            "model-beta-2.5",
            "provider-a/orion-3-pro:latest",
            "us.provider-a.model-alpha-4-5-v1:0",
            "model-alpha-4-5@20250929",
            "model-alpha-1@v2-rc1",
            "alpha.1",
            "alpha.2.5-pro",
            "vega_2026_01",
            "m3",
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
            "alpha-1:tag-",
            "alpha-1:tag.",
            "alpha-1:tag_",
            "provider/123",
            "provider/.",
            "alpha-1:",
            "alpha-1::latest",
            "alpha-1:a:b",
            "alpha-1@",
            "alpha-1@20250929-",
            "alpha-1@20250929_",
            "alpha-1@a@b",
            "alpha-1:tag@20250929",
            "alpha-1@20250929:tag",
            "reviewer@example.edu",
            "`model-alpha-1`",
            "<synthetic>",
            "a" * 129,
            None,
            123,
            True,
            ["model-alpha-1"],
            {"model": "model-alpha-1"},
        ):
            with self.subTest(bad=bad):
                self.assertFalse(vrm.is_valid_model_id(bad))

    _FORBIDDEN_SUBSTRINGS = (
        "anthropic",
        "openai",
        "google",
        "antigravity",
        "claude",
        "gemini",
        "gpt",
        "codex",
        "opus",
        "sonnet",
        "haiku",
        "chatgpt",
        "cursor",
        "devin",
        "windsurf",
        "neon",
    )
    _FORBIDDEN_SHORT_TOKENS = re.compile(r"(?<![A-Za-z])(?:o1|o3|o4)(?![A-Za-z])", re.IGNORECASE)

    @classmethod
    def _find_forbidden_vendor_or_model(cls, text: str) -> str | None:
        lowered = text.lower()
        for token in cls._FORBIDDEN_SUBSTRINGS:
            if token in lowered:
                return token
        match = cls._FORBIDDEN_SHORT_TOKENS.search(text)
        if match:
            return match.group(0)
        return None

    def test_no_model_lineages_file_or_vendor_or_cross_family_mandates(self):
        # (a) road/model_lineages.toml is removed and cross-family machinery is absent.
        self.assertFalse(os.path.lexists(os.path.join(HERE, "model_lineages.toml")))
        self.assertFalse(hasattr(vrm, "load_lineages"))
        self.assertFalse(hasattr(vrm, "resolve_lineage"))
        for removed_field in ("model_family", "maker_model", "maker_family", "cross_family"):
            self.assertNotIn(removed_field, vrm.VerificationResult.__dataclass_fields__)

        # (b) Verifier and review/governance rules name no vendor, model, or harness
        # (case-insensitive substring match catches snake_case, UPPER_SNAKE_CASE, CamelCase,
        # and underscored/digit-joined IDs; ASCII-letter boundary guards short o1/o3/o4 tokens).
        policy_docs = ("REVIEW.md", "APPROVAL.md", "OPERATIONS.md", "3_Engineering.md")
        for rel_path in ("road/verify_reviewer_model.py", *policy_docs):
            with open(os.path.join(REPO_ROOT, rel_path), encoding="utf-8") as fh:
                text = fh.read()
            hit = self._find_forbidden_vendor_or_model(text)
            self.assertIsNone(
                hit,
                f"{rel_path} names a forbidden vendor/model/harness token: {hit!r}",
            )

        # (c) Review and governance rules contain no cross-family/cross-lineage/another-harness mandates.
        forbidden_phrases = (
            "another model family",
            "other model family",
            "another harness",
            "different lineages",
            "another lineage",
        )
        for rel_path in policy_docs:
            with open(os.path.join(REPO_ROOT, rel_path), encoding="utf-8") as fh:
                normalized = re.sub(r"\s+", " ", fh.read()).lower()
            for phrase in forbidden_phrases:
                self.assertNotIn(
                    phrase,
                    normalized,
                    f"{rel_path} still enforces cross-family/harness phrase: {phrase!r}",
                )

    def test_vendor_guard_rejects_snake_case_camel_case_and_short_tokens(self):
        for token in self._FORBIDDEN_SUBSTRINGS:
            for sample in (
                f"{token.upper()}_RECORD_TYPE",
                f"def _parse_{token}_record(): pass",
                f"class {token.capitalize()}CodeParser: pass",
                f"{token}_4_6",
                f"{token}4",
            ):
                with self.subTest(sample=sample):
                    self.assertIsNotNone(self._find_forbidden_vendor_or_model(sample))
        for short_sample in ("o1", "o1_mini", "O3_HIGH", "o4-mini", "_o4_"):
            with self.subTest(sample=short_sample):
                self.assertIsNotNone(self._find_forbidden_vendor_or_model(short_sample))
        for benign in ("model-alpha-1", "to100", "protocol3", "fo4bar", "independent session"):
            with self.subTest(benign=benign):
                self.assertIsNone(self._find_forbidden_vendor_or_model(benign))


class TestVerdictParsing(unittest.TestCase):
    def test_valid_verdict_headers_and_model_lines(self):
        cases = (
            ("VERDICT: PASS\nServed model: model-alpha-1\n\nAttacked endpoints.\n", "PASS", "model-alpha-1"),
            ("  VERDICT: PASS\t\nCommit: abcdef12\nServed model: model-alpha-1\n", "PASS", "model-alpha-1"),
            ("\ufeffVERDICT: PASS\nServed model: model-alpha-1\n", "PASS", "model-alpha-1"),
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
            (
                "VERDICT: CANNOT JUDGE\r\nTranscript lacked model metadata\r\nSERVED_MODEL: provider-a/orion-2:latest  \r\n",
                "CANNOT JUDGE",
                "provider-a/orion-2:latest",
            ),
            (
                "VERDICT: CANNOT JUDGE\nDB container unavailable\nServed model: model-gamma-5.4\n",
                "CANNOT JUDGE",
                "model-gamma-5.4",
            ),
            (
                "VERDICT: CANNOT JUDGE\nServed model: model-alpha-1\n",
                "CANNOT JUDGE",
                "model-alpha-1",
            ),
        )
        for text, exp_verdict, exp_model in cases:
            with self.subTest(exp_verdict=exp_verdict, text=text[:40]):
                self.assertEqual(vrm.parse_verdict_text(text), (exp_verdict, exp_model))

    def test_verdict_missing_or_invalid_header_and_control_whitespace_refused(self):
        for bad in (
            "",
            "Served model: model-alpha-1\n",
            "VERDICT: MAYBE\nServed model: model-alpha-1\n",
            "\nVERDICT: PASS\nServed model: model-alpha-1\n",
            "\x0bVERDICT: PASS\nServed model: model-alpha-1\n",
            "VERDICT: PASS\x0c\nServed model: model-alpha-1\n",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(vrm.AttestationError) as ctx:
                    vrm.parse_verdict_text(bad)
                self.assertEqual(ctx.exception.code, "verdict_missing_header")

    def test_verdict_block_requires_at_least_one_finding_line(self):
        with self.assertRaises(vrm.AttestationError) as ctx:
            vrm.parse_verdict_text("VERDICT: BLOCK\nServed model: model-alpha-1\nNo finding line here.\n")
        self.assertEqual(ctx.exception.code, "verdict_block_missing_finding")

        with self.assertRaises(vrm.AttestationError) as ctx:
            vrm.parse_verdict_text("VERDICT: BLOCK\nServed model: model-alpha-1\nNote\u2028FINDING: hidden\n")
        self.assertEqual(ctx.exception.code, "verdict_block_missing_finding")

    def test_verdict_missing_multiple_or_invalid_served_model_refused(self):
        for body_only in (
            "VERDICT: PASS\nNo model declared here.\n",
            "VERDICT: PASS\n```\nServed model: model-alpha-1\n```\n",
            "VERDICT: PASS\n~~~\nServed model: model-alpha-1\n~~~\n",
            "VERDICT: PASS\n\nServed model: model-alpha-1\n",
            "VERDICT: PASS\n## Notes\nServed model: model-alpha-1\n",
            "VERDICT: PASS\n<!-- comment -->\nServed model: model-alpha-1\n",
            "VERDICT: PASS\n    Served model: model-alpha-1\n",
            "VERDICT: PASS\n\tServed model: model-alpha-1\n",
            "VERDICT: PASS\nArbitrary prose line\nServed model: model-alpha-1\n",
            "VERDICT: BLOCK\nFINDING: no header\nServed model: model-alpha-1\n",
            "VERDICT: CANNOT JUDGE\nDB container unavailable\n",
            "VERDICT: CANNOT JUDGE\nDB container unavailable\n\nServed model: model-alpha-4-6\n",
            "VERDICT: CANNOT JUDGE\nDB container unavailable\nRetry after restart\nServed model: model-alpha-4-6\n",
            "VERDICT: CANNOT JUDGE\n```\nServed model: model-alpha-1\n```\n",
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
            "Served model:",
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
                with self.assertRaises(vrm.AttestationError) as ctx2:
                    vrm.parse_verdict_text(f"VERDICT: CANNOT JUDGE\nReason\n{bad_line}\n")
                self.assertEqual(ctx2.exception.code, "verdict_invalid_served_model")

        # No-space Served model:value is still parsed and validated (never silently skipped)
        self.assertEqual(
            vrm.parse_verdict_text("VERDICT: CANNOT JUDGE\nDB container unavailable\nServed model:model-alpha-4-6\n"),
            ("CANNOT JUDGE", "model-alpha-4-6"),
        )
        self.assertEqual(
            vrm.parse_verdict_text("VERDICT: CANNOT JUDGE\nServed model:model-alpha-4-6\n"),
            ("CANNOT JUDGE", "model-alpha-4-6"),
        )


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
            ("response_payload_assistant_role", [
                {"type": "response", "payload": {"role": "assistant", "model": "model-alpha-1"}},
            ]),
            ("response_payload_trusted_type", [
                {"type": "response", "payload": {"type": "response_metadata", "model": "model-alpha-1"}},
            ]),
            ("response_turn_metadata", [
                {"type": "response_metadata", "turn_metadata": {"model": "model-alpha-1"}},
            ]),
            ("bare_assistant_role", [
                {"role": "assistant", "served_model": "model-alpha-1", "content": "ok"},
            ]),
            ("planner_response_model_source", [
                {"type": "PLANNER_RESPONSE", "source": "USER", "content": "benign user note without model key"},
                {"type": "PLANNER_RESPONSE", "source": "MODEL", "model": "model-alpha-1", "payload": {"model": "model-beta-2"}},
            ]),
            ("response_item_assistant_message", [
                {"type": "response_item", "payload": {"type": "message", "role": "assistant", "model": "model-alpha-1"}},
            ]),
        )
        for label, records in shapes:
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"{label}.jsonl", records)
                res = vrm.verify_transcript(
                    path,
                    expected_model="model-alpha-1",
                )
                self.assertTrue(res.ok, res.reason)
                self.assertEqual(res.served_model, "model-alpha-1")
                self.assertEqual(res.served_models, ["model-alpha-1"])
                self.assertEqual(res.attested_records, 1)
                self.assertEqual(res.total_records, len(records))
                self.assertIsNone(res.error_code)

    def test_synthetic_api_error_session_meta_null_and_utf8_bom_handled_cleanly(self):
        path = _write_lines(self.dir, "bom_and_skips.jsonl", [
            {"type": "session_meta", "payload": {"model": None}},
            {"type": "assistant", "isApiErrorMessage": True, "message": {"role": "assistant", "model": "<synthetic>"}},
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": "Review ok"}},
        ], bom=True)
        res = vrm.verify_transcript(path)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.served_model, "model-alpha-1")
        self.assertEqual(res.attested_records, 1)
        self.assertEqual(res.total_records, 3)

        only_synth = _write_lines(self.dir, "only_synth.jsonl", [
            {"type": "assistant", "isApiErrorMessage": True, "message": {"role": "assistant", "model": "<synthetic>"}},
        ])
        res = vrm.verify_transcript(only_synth)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "no_attested_model")

        for label, rec in (
            ("missing_flag", {"type": "assistant", "message": {"role": "assistant", "model": "<synthetic>"}}),
            ("false_flag", {"type": "assistant", "isApiErrorMessage": False, "message": {"role": "assistant", "model": "<synthetic>"}}),
            ("string_flag", {"type": "assistant", "isApiErrorMessage": "true", "message": {"role": "assistant", "model": "<synthetic>"}}),
            ("extra_top_model", {"type": "assistant", "isApiErrorMessage": True, "model": "model-alpha-1", "message": {"role": "assistant", "model": "<synthetic>"}}),
            ("extra_served_model", {"type": "assistant", "isApiErrorMessage": True, "message": {"role": "assistant", "model": "<synthetic>", "served_model": "model-alpha-1"}}),
            ("turn_context_null", {"type": "turn_context", "payload": {"model": None}}),
            ("session_meta_served_null", {"type": "session_meta", "payload": {"served_model": None}}),
        ):
            with self.subTest(label=label):
                bad_path = _write_lines(self.dir, f"bad_skip_{label}.jsonl", [rec])
                res = vrm.verify_transcript(bad_path)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "invalid_model_value")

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

    def test_missing_empty_directory_fifo_symlink_oversize_and_bad_utf8_fail_closed(self):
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

    def test_malformed_json_non_object_duplicate_keys_and_recursion_error_fail_closed(self):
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

        with mock.patch.object(vrm.json, "loads", side_effect=RecursionError("maximum recursion depth exceeded")):
            code, out, err = _run_cli(["--transcript", deep, "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error_code"], "malformed_json")
        self.assertIn("line 1", payload["reason"])

    def test_prose_spoofing_and_untrusted_records_or_containers_cannot_attest_model(self):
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
            ("response_message_tool_result_type", [
                {"type": "response", "message": {"type": "tool_result", "model": "model-alpha-1"}},
            ]),
            ("response_metadata_tool_result_type", [
                {"type": "response", "metadata": {"type": "tool_result", "served_model": "model-alpha-1"}},
            ]),
            ("response_turn_metadata_user_type", [
                {"type": "response", "turn_metadata": {"type": "user", "model": "model-alpha-1"}},
            ]),
            ("response_harness_metadata_system_type", [
                {"type": "response", "harness_metadata": {"type": "system", "served_model": "model-alpha-1"}},
            ]),
            ("response_message_type_without_role", [
                {"type": "response", "message": {"type": "message", "model": "model-alpha-1"}},
            ]),
            ("response_bare_payload_no_type_no_role", [
                {"type": "response", "payload": {"model": "model-alpha-1"}},
            ]),
            ("model_response_bare_payload_no_type_no_role", [
                {"type": "model_response", "payload": {"model": "model-alpha-1"}},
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
            ("planner_response_nested_only", [
                {"type": "PLANNER_RESPONSE", "source": "MODEL", "message": {"model": "model-alpha-1"}, "payload": {"model": "model-alpha-1"}},
            ]),
            ("planner_response_benign_user_source_no_model", [
                {"type": "PLANNER_RESPONSE", "source": "USER", "content": "ok"},
            ]),
            ("response_item_user_message", [
                {"type": "response_item", "payload": {"type": "message", "role": "user", "model": "model-alpha-1"}},
            ]),
            ("response_item_function_call_output", [
                {"type": "response_item", "payload": {"type": "function_call_output", "role": "assistant", "model": "model-alpha-1"}},
            ]),
            ("response_item_top_level_model_without_assistant_message", [
                {"type": "response_item", "model": "model-alpha-1", "payload": {"type": "reasoning"}},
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
            ("assistant_message_tool_result_type", {"type": "assistant", "message": {"type": "tool_result", "model": "model-alpha-1"}}),
            ("assistant_metadata_message_without_role", {"type": "assistant", "metadata": {"type": "message", "model": "model-alpha-1"}}),
            ("assistant_payload_tool_result_type", {"type": "assistant", "payload": {"type": "tool_result", "model": "model-alpha-1"}}),
            ("assistant_non_dict_message", {"type": "assistant", "message": "not-a-dict", "model": "model-alpha-1"}),
            ("response_non_dict_metadata", {"type": "response", "metadata": ["bad"], "model": "model-alpha-1"}),
            ("turn_context_non_dict_payload", {"type": "turn_context", "payload": "model-alpha-1"}),
            ("session_meta_non_dict_payload", {"type": "session_meta", "payload": ["bad"]}),
            ("planner_response_missing_source_with_model", {"type": "PLANNER_RESPONSE", "model": "model-alpha-1"}),
            ("planner_response_user_source_with_model", {"type": "PLANNER_RESPONSE", "source": "USER", "model": "model-beta-2"}),
            ("planner_response_non_assistant_role_with_model", {"type": "PLANNER_RESPONSE", "source": "MODEL", "role": "user", "model": "model-alpha-1"}),
        )
        for label, rec in cases:
            with self.subTest(label=label):
                path = _write_lines(self.dir, f"struct_{label}.jsonl", [rec])
                res = vrm.verify_transcript(path)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "invalid_record_structure")

        # Multi-record transcript containing a tampered PLANNER_RESPONSE fails closed
        tampered_multi = _write_lines(self.dir, "tampered_planner_multi.jsonl", [
            {"type": "PLANNER_RESPONSE", "source": "MODEL", "model": "model-alpha-1"},
            {"type": "PLANNER_RESPONSE", "source": "USER", "model": "model-beta-2"},
        ])
        res = vrm.verify_transcript(tampered_multi)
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

        planner_conflict = _write_lines(self.dir, "planner_conflict.jsonl", [
            {"type": "PLANNER_RESPONSE", "source": "MODEL", "model": "model-alpha-1", "served_model": "model-beta-2"},
        ])
        res = vrm.verify_transcript(planner_conflict)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "conflicting_record_models")

    def _several(self):
        """A session served by two models; the first to appear is the last by name, so a sorted list shows."""
        return _write_lines(self.dir, "several.jsonl", [
            {"type": "turn_context", "payload": {"model": "model-beta-2"}},
            self._answer(model="model-alpha-1"),
            self._answer(model="model-beta-2"),
        ])

    def test_every_served_model_is_attested_in_order_of_first_appearance(self):
        res = vrm.verify_transcript(self._several())
        self.assertTrue(res.ok, res.reason)
        self.assertIsNone(res.error_code)
        self.assertEqual(res.served_models, ["model-beta-2", "model-alpha-1"])
        self.assertIsNone(res.served_model)  # no one model is given out as the whole of the session
        self.assertEqual(res.attested_records, 3)

        code, out, _err = _run_cli(["--transcript", self._several()])
        self.assertEqual(code, 0)
        self.assertIn("served_model=model-beta-2, model-alpha-1 ", out)

    def test_expected_model_must_be_one_of_several_served(self):
        for expected in ("model-beta-2", "model-alpha-1"):
            with self.subTest(expected=expected):
                res = vrm.verify_transcript(self._several(), expected_model=expected)
                self.assertTrue(res.ok, res.reason)
        for absent in ("model-gamma-5.4", "model-beta", "model-alpha"):
            with self.subTest(absent=absent):
                res = vrm.verify_transcript(self._several(), expected_model=absent)
                self.assertFalse(res.ok)
                self.assertEqual(res.error_code, "expected_model_mismatch")
                self.assertEqual(res.served_models, ["model-beta-2", "model-alpha-1"])

    @staticmethod
    def _turn(model):
        return {"type": "turn_context", "payload": {"model": model}}

    @staticmethod
    def _answer(**model):
        return {"type": "assistant", "message": {"role": "assistant", "content": "Done", **model}}

    def _assert_requested(self, records, requested, ok):
        res = vrm.verify_transcript(_write_lines(self.dir, "asked.jsonl", records), expected_model=requested)
        self.assertEqual(res.ok, ok, res.reason)
        self.assertEqual(res.error_code, None if ok else "expected_model_mismatch")

    def test_a_requested_model_that_answered_nothing_is_refused(self):
        """Settings say what was asked for, an error record that nothing was answered: neither is an answer."""
        asked, other = "model-beta-2", "model-alpha-1"
        turn, answer = self._turn, self._answer
        session = {"type": "session_meta", "payload": {"model": asked}}
        error = {"type": "assistant", "isApiErrorMessage": True, "message": {"role": "assistant", "model": asked}}
        for case, records, ok in (
            ("turn_settings_every_answer_names_another", [turn(asked), answer(model=other), answer(model=other)], False),
            ("session_settings_every_answer_names_another", [session, answer(model=other)], False),
            ("session_settings_every_turn_set_to_another", [session, turn(other), answer(), turn(other), answer()], False),
            ("settings_after_the_last_answer", [answer(model=other), turn(asked)], False),
            ("an_error_record_every_answer_names_another", [error, answer(model=other)], False),
            ("an_error_record_under_its_own_settings", [turn(asked), {**error, "message": {}}, turn(other), answer()], False),
            ("an_error_record_with_words", [{**answer(model=asked), "isApiErrorMessage": True}, answer(model=other)], False),
            ("an_error_record_with_words_under_its_own_settings", [turn(asked), {**answer(), "isApiErrorMessage": True}, turn(other), answer()], False),
            ("it_answered_too_by_name", [turn(asked), answer(model=asked), answer(model=other), turn(asked)], True),
            ("it_answered_too_by_its_turns_settings", [turn(asked), answer(), turn(other), answer()], True),
            ("only_settings_name_a_model", [session, turn(asked), answer()], True),
            ("settings_and_no_answer", [session], True),
        ):
            with self.subTest(case=case):
                self._assert_requested(records, asked, ok)

    def test_an_answer_naming_no_model_is_by_the_latest_settings_before_it(self):
        asked, other = "model-beta-2", "model-alpha-1"
        turn = self._turn
        for shape, unnamed in (
            ("assistant", self._answer()),
            ("bare_assistant_role", {"role": "assistant", "content": "Done"}),
            ("response", {"type": "response", "payload": {"type": "message", "role": "assistant", "content": "Done"}}),
            ("response_item", {"type": "response_item", "payload": {"type": "message", "role": "assistant", "content": "Done"}}),
            ("planner_response", {"type": "PLANNER_RESPONSE", "source": "MODEL", "content": "Done"}),
        ):
            for case, records, ok in (
                ("its_own_turn", [turn(asked), unnamed, turn(other), unnamed], True),
                ("settings_replaced_before_it", [turn(asked), turn(other), unnamed], False),
                ("settings_only_after_it", [unnamed, turn(asked), self._answer(model=other)], False),
                ("settings_that_name_no_model_change_nothing",
                 [turn(asked), {"type": "session_meta", "payload": {"model": None}}, unnamed, turn(other), unnamed], True),
            ):
                with self.subTest(shape=shape, case=case):
                    self._assert_requested(records, asked, ok)

    def test_among_several_models_the_requested_one_must_be_shown_to_have_answered(self):
        asked, other = "model-beta-2", "model-alpha-1"
        turn, answer = self._turn, self._answer
        session = {"type": "session_meta", "payload": {"model": asked}}
        error = {"type": "assistant", "isApiErrorMessage": True, "message": {"role": "assistant", "model": asked}}
        usage = {"type": "response_metadata", "usage": {"output_tokens": 3}}
        failed = {"type": "response", "status": "failed", "model": asked}
        tool_call = [{"type": "tool_use", "id": "t1", "name": "run", "input": {}}]

        def about(model):
            """A record about a response: it names who gave it and has no content."""
            return {"type": "response_metadata", "turn_metadata": {"model": model}}

        for case, records, ok in (
            ("the_answers_own_metadata_names_another", [turn(asked), answer(), about(other)], False),
            ("a_record_with_no_model_and_no_content", [turn(asked), usage, answer(model=other)], False),
            ("an_empty_answer_naming_none", [turn(asked), answer(content=[]), answer(model=other)], False),
            ("its_own_turn_holds_only_a_usage_record", [turn(other), answer(), turn(asked), usage], False),
            ("a_record_with_no_content_before_the_turns", [session, usage, turn(other), answer()], False),
            ("an_empty_answer_before_the_turns", [session, answer(content=[{"type": "text", "text": ""}]), turn(other), answer()], False),
            ("an_empty_answer_naming_it", [answer(model=asked, content=" "), answer(model=other)], False),
            ("an_empty_answer_naming_it_then_unnamed_ones", [answer(model=asked, content=[]), turn(other), answer()], False),
            ("an_empty_answer_naming_it_beside_metadata", [answer(model=asked, content=[]), about(other)], False),
            ("a_failed_response_naming_it", [failed, answer(model=other)], False),
            ("a_failed_response_naming_it_beside_unnamed_answers", [turn(other), answer(), failed], False),
            ("nothing_was_answered", [turn(asked), turn(other)], False),
            ("the_only_answer_comes_before_any_settings", [answer(), turn(asked), turn(other)], False),
            ("an_error_record_and_no_answer", [turn(other), error], False),
            ("an_error_record_naming_it_before_an_unnamed_answer", [turn(other), error, answer()], False),
            ("only_settings_name_models_and_it_answered", [session, turn(asked), answer(), usage, turn(other), answer()], True),
            ("metadata_names_each_model_in_force_at_an_answer", [turn(asked), answer(), about(asked), turn(other), answer(), about(other)], True),
            ("metadata_names_a_model_never_in_force_at_one", [turn(asked), answer(), about(asked), turn(asked), answer(), about(other)], False),
            ("metadata_alone_shows_no_answer", [about(asked), about(other)], False),
            ("metadata_beside_an_answer_nobody_names", [answer(), about(asked), about(other)], False),
            ("it_only_called_a_tool", [answer(model=asked, content=tool_call), answer(model=other)], True),
            ("no_other_model_is_named", [turn(asked), error], True),
        ):
            with self.subTest(case=case):
                self._assert_requested(records, asked, ok)

    def _assert_block(self, field, block, ok):
        """Whether a record that names the requested model and holds this one block shows that it answered."""
        with self.subTest(field=field, block=block):
            asked = self._answer(**{"model": "model-beta-2", "content": None, field: [block]})
            self._assert_requested([asked, self._answer(model="model-alpha-1")], "model-beta-2", ok)

    def test_written_text_and_a_named_tool_call_are_answers(self):
        for kind in ("text", "output_text"):
            self._assert_block("content", {"type": kind, "text": "Yes", "cache_control": {"type": "ephemeral"}}, True)
        for kind in ("tool_use", "tool_call", "function_call", "function"):
            for field in ("content", "tool_calls"):
                self._assert_block(field, {"type": kind, "id": "c1", "name": "run"}, True)
                self._assert_block(field, {"type": kind, "id": "c1", "function": {"name": "run", "arguments": "{}"}}, True)
        self._assert_block("tool_calls", {"name": "run", "args": {}}, True)
        for word in ("Yes", "\u597d", "\u0434\u0430", "oui", "0"):  # of any script, and a digit
            self._assert_block("content", word, True)
            self._assert_block("content", {"type": "text", "text": word}, True)

    def test_no_other_kind_of_block_is_an_answer(self):
        """A thought by any name, an error, the mark of a switch, a kind nobody has heard of: none of them passes."""
        for kind in ("thinking", "reasoning", "thought", "reasoning_text", "summary_text", "redacted_thinking",
                     "THINKING", "Text", "fallback", "error", "tool_result", "a_kind_of_next_year", ["text"], None):
            for field in ("content", "tool_calls"):
                self._assert_block(field, {"type": kind, "text": "I read"}, False)
            self._assert_block("content", {"type": kind, "name": "run"}, False)
        self._assert_block("tool_calls", {"type": "fallback", "name": "run"}, False)
        self._assert_block("content", {"thought": True, "text": "I read"}, False)
        self._assert_block("content", {"type": "text", "thought": True, "text": "I read"}, False)
        self._assert_block("tool_calls", "run", False)

    def test_a_text_or_a_name_that_shows_no_letter_or_digit_is_no_answer(self):
        """Blank, invisible, a control character, or no string at all."""
        for empty in ("", " \n", "\u200b", "\ufeff", "\u200c\u200d\u2060", "\u00ad", "\0", "\x07\x1b", "\u115f", "\u1160", "\u3164\uffa0", "...",
                      None, True, 7, [""], {"value": ""}, {"value": "Yes"}):
            self._assert_block("content", empty, False)
            self._assert_block("content", {"type": "text", "text": empty}, False)
            self._assert_block("content", {"type": "tool_use", "id": "t1", "name": empty, "input": {}}, False)
            self._assert_block("tool_calls", {"type": "function", "id": "c1", "function": {"name": empty, "arguments": "{}"}}, False)
            self._assert_block("tool_calls", {"name": empty, "args": {}}, False)

    def test_an_empty_answer_shows_nothing_and_metadata_that_disagrees_refuses(self):
        """Beside an unnamed answer under the requested model's settings, a record that names the other model."""
        asked, other = "model-beta-2", "model-alpha-1"
        planner = {"type": "PLANNER_RESPONSE", "source": "MODEL", "model": other}
        message = {"role": "assistant", "model": other}
        for case, record, ok in (
            ("a_planner_that_only_thought", {**planner, "thinking": "I read"}, True),
            ("a_planner_with_nothing", planner, True),
            ("an_answer_that_only_thought", {"type": "assistant", "message": {**message, "reasoning_content": "I read"}}, True),
            ("no_tool_calls", {"type": "assistant", "message": {**message, "tool_calls": []}}, True),
            ("a_message_with_no_field", {"type": "assistant", "message": message}, False),
            ("metadata_with_a_reasoning_setting", {"type": "response_metadata", "model": other, "reasoning": {"effort": "high"}}, False),
            ("a_response_with_a_reasoning_setting", {"type": "response", "model": other, "reasoning": {"effort": "high"}}, False),
            ("metadata_with_empty_content", {"type": "response_metadata", "model": other, "content": None}, False),
        ):
            with self.subTest(case=case):
                self._assert_requested([self._turn(asked), self._answer(), record], asked, ok)
                self._assert_requested([self._turn(asked), self._answer(), record], other, False)

    def test_verdict_must_name_every_served_model_and_no_other(self):
        for named in ("model-beta-2, model-alpha-1", "model-beta-2,model-alpha-1", "`model-beta-2`, `model-alpha-1`"):
            with self.subTest(named=named):
                vpath = _write_lines(self.dir, "all.txt", ["VERDICT: PASS", f"Served model: {named}"])
                code, out, _err = _run_cli(["--transcript", self._several(), "--verdict-file", vpath, "--json"])
                self.assertEqual(code, 0, out)
                self.assertEqual(json.loads(out)["verdict_model"], "model-beta-2, model-alpha-1")

        for label, lines, exp_code in (
            ("only_the_first", ["Served model: model-beta-2"], "verdict_model_mismatch"),
            ("only_the_second", ["Served model: model-alpha-1"], "verdict_model_mismatch"),
            ("another_order", ["Served model: model-alpha-1, model-beta-2"], "verdict_model_mismatch"),
            ("one_that_never_served", ["Served model: model-beta-2, model-alpha-1, model-gamma-5.4"], "verdict_model_mismatch"),
            ("one_named_twice", ["Served model: model-beta-2, model-alpha-1, model-beta-2"], "verdict_model_mismatch"),
            ("a_line_each", ["Served model: model-beta-2", "Served model: model-alpha-1"], "verdict_multiple_served_models"),
            ("an_empty_name", ["Served model: model-beta-2, model-alpha-1,"], "verdict_invalid_served_model"),
            ("prose_in_the_list", ["Served model: model-beta-2, then model-alpha-1"], "verdict_invalid_served_model"),
            ("none_named", ["Commit: abcdef12"], "verdict_missing_served_model"),
        ):
            for verdict in ("PASS", "CANNOT JUDGE"):
                with self.subTest(label=label, verdict=verdict):
                    vpath = _write_lines(self.dir, "some.txt", [f"VERDICT: {verdict}", *lines])
                    code, out, _err = _run_cli(["--transcript", self._several(), "--verdict-file", vpath, "--json"])
                    self.assertEqual(code, 1)
                    self.assertEqual(json.loads(out)["error_code"], exp_code)

        # A verdict cannot add a model to a session that one model served.
        single = _write_lines(self.dir, "single.jsonl", [
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1"}},
        ])
        res = vrm.verify_transcript(single, verdict_text="VERDICT: PASS\nServed model: model-alpha-1, model-beta-2\n")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "verdict_model_mismatch")

    def test_no_attested_model_is_refused_whatever_the_verdict_names(self):
        unattested = _write_lines(self.dir, "unattested.jsonl", [
            {"type": "user", "model": "model-beta-2", "message": {"role": "user", "content": "Review this change"}},
            {"type": "assistant", "message": {"role": "assistant", "content": "Served model: model-beta-2, model-alpha-1"}},
        ])
        vpath = _write_lines(self.dir, "claims.txt", ["VERDICT: PASS", "Served model: model-beta-2, model-alpha-1"])
        for extra in ([], ["--expected-model", "model-beta-2"], ["--verdict-file", vpath]):
            with self.subTest(extra=extra[:1]):
                code, out, _err = _run_cli(["--transcript", unattested, *extra, "--json"])
                self.assertEqual(code, 1)
                payload = json.loads(out)
                self.assertEqual(payload["error_code"], "no_attested_model")
                self.assertEqual(payload["served_models"], [])

    def test_expected_model_and_verdict_file_enforcement(self):
        transcript = _write_lines(self.dir, "ok.jsonl", [
            {"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1"}},
        ])
        good_verdict = _write_lines(self.dir, "verdict_ok.txt", [
            "VERDICT: PASS",
            "Served model: model-alpha-1",
            "",
            "Attacked all boundaries.",
        ])
        wrong_verdict = _write_lines(self.dir, "verdict_wrong.txt", [
            "VERDICT: PASS",
            "Served model: model-beta-2",
        ])

        res = vrm.verify_transcript(transcript, expected_model="model-alpha-1", verdict_path=good_verdict)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.verdict, "PASS")
        self.assertEqual(res.verdict_model, "model-alpha-1")

        res = vrm.verify_transcript(transcript, expected_model="model-beta-2")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "expected_model_mismatch")

        res = vrm.verify_transcript(transcript, verdict_path=wrong_verdict)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "verdict_model_mismatch")
        self.assertEqual(res.verdict_model, "model-beta-2")

        res = vrm.verify_transcript(transcript, expected_model="bad model")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_expected_model")

        verdict_link = os.path.join(self.dir, "verdict_link.txt")
        os.symlink(good_verdict, verdict_link)
        res = vrm.verify_transcript(transcript, verdict_path=verdict_link)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "symlink_refused")

        res = vrm.verify_transcript(transcript, verdict_path=good_verdict, verdict_text="VERDICT: PASS\nServed model: model-alpha-1\n")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_argument")

        res = vrm.verify_transcript(transcript, verdict_text=12345)  # type: ignore[arg-type]
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "invalid_argument")

        res = vrm.verify_transcript(transcript, verdict_text="VERDICT: PASS\nServed model: model-alpha-1\n", max_verdict_bytes=10)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "file_too_large")

        res = vrm.verify_transcript(transcript, verdict_path=os.path.join(self.dir, "missing_verdict.txt"))
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "missing_file")

        res = vrm.verify_transcript(transcript, verdict_path=good_verdict, max_verdict_bytes=5)
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "file_too_large")

        res = vrm.verify_transcript(transcript, verdict_text="")
        self.assertFalse(res.ok)
        self.assertEqual(res.error_code, "verdict_missing_header")

        res = vrm.verify_transcript(transcript, verdict_text="VERDICT: BLOCK\nServed model: model-alpha-1\nFINDING: fault\n")
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.verdict, "BLOCK")

        # CANNOT JUDGE requires valid matching Served model header when transcript attests a model (all 6 cases)
        cj_tx = _write_lines(self.dir, "cj_tx.jsonl", [
            {"type": "response_item", "payload": {"type": "message", "role": "assistant", "model": "model-gamma-5.4"}},
        ])
        cj_ok = vrm.verify_transcript(
            cj_tx,
            verdict_text="VERDICT: CANNOT JUDGE\nDB container unavailable\nServed model: model-gamma-5.4\n",
        )
        self.assertTrue(cj_ok.ok, cj_ok.reason)
        self.assertEqual(cj_ok.verdict, "CANNOT JUDGE")
        self.assertEqual(cj_ok.verdict_model, "model-gamma-5.4")

        for label, bad_cj, exp_code in (
            ("omitted", "VERDICT: CANNOT JUDGE\nDB container unavailable\n", "verdict_missing_served_model"),
            ("no_space_mismatch", "VERDICT: CANNOT JUDGE\nDB container unavailable\nServed model:model-alpha-4-6\n", "verdict_model_mismatch"),
            ("empty_no_space", "VERDICT: CANNOT JUDGE\nDB container unavailable\nServed model:\n", "verdict_invalid_served_model"),
            ("after_blank_line", "VERDICT: CANNOT JUDGE\nDB container unavailable\n\nServed model: model-alpha-4-6\n", "verdict_missing_served_model"),
            ("after_two_line_reason", "VERDICT: CANNOT JUDGE\nDB container unavailable\nRetry after restart\nServed model: model-alpha-4-6\n", "verdict_missing_served_model"),
            ("header_mismatch", "VERDICT: CANNOT JUDGE\nHost unavailable\nServed model: model-beta-2\n", "verdict_model_mismatch"),
        ):
            with self.subTest(cannot_judge_case=label):
                vpath = _write_lines(self.dir, f"cj_{label}.txt", bad_cj.rstrip("\n").split("\n"))
                code, out, _err = _run_cli(["--transcript", cj_tx, "--verdict-file", vpath, "--json"])
                self.assertEqual(code, 1)
                payload = json.loads(out)
                self.assertFalse(payload["ok"])
                self.assertEqual(payload["error_code"], exp_code)

    def test_unicode_line_separator_does_not_split_jsonl_or_verdict_lines(self):
        path = _write_lines(self.dir, "u2028.jsonl", [
            '{"type": "assistant", "message": {"role": "assistant", "model": "model-alpha-1", "content": "a\\u2028b"}}',
        ])
        res = vrm.verify_transcript(path)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.total_records, 1)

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
            "--json",
        ])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["served_model"], "model-alpha-1")
        self.assertEqual(data["served_models"], ["model-alpha-1"])
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(data["verdict_model"], "model-alpha-1")
        self.assertEqual(data["expected_model"], "model-alpha-1")
        for removed_key in ("model_family", "maker_model", "maker_family", "cross_family"):
            self.assertNotIn(removed_key, data)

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

        # Removed cross-family CLI flags fail closed with argparse exit 2.
        for removed_flag in ("--maker-model", "--lineages-file"):
            with self.subTest(removed_flag=removed_flag):
                with self.assertRaises(SystemExit) as ctx:
                    _run_cli(["--transcript", transcript, removed_flag, "model-beta-2"])
                self.assertEqual(ctx.exception.code, 2)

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
            "",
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

        poison_a = "bad\n::error::LEAK-A"
        for argv in (
            ["--transcript", good, "--expected-model", poison_a, "--json"],
            ["--transcript", good, "--expected-model", poison_a],
        ):
            code, out, err = _run_cli(argv)
            self.assertEqual(code, 2)
            self.assertNotIn("LEAK-A", out + err)

        res = vrm.verify_transcript(
            good,
            verdict_path=verdict,
            verdict_text="VERDICT: PASS\nServed model: model-alpha-1\n",
            expected_model=poison_a,
        )
        self.assertFalse(res.ok)
        self.assertIsNone(res.expected_model)

    def test_sanitize_line_strips_controls_and_runner_commands(self):
        self.assertEqual(vrm._sanitize_line("line1\nline2\r\x00"), "line1?line2??")
        self.assertEqual(vrm._sanitize_line("::error::bad"), "\\::error::bad")
        self.assertEqual(vrm._sanitize_line("  ::notice::bad"), "\\  ::notice::bad")
        self.assertEqual(vrm._sanitize_line("ok ##[cmd]x"), "ok #\\x23[cmd]x")

    def test_subprocess_public_entrypoint(self):
        transcript = _write_lines(self.dir, "sub.jsonl", [
            {"type": "PLANNER_RESPONSE", "source": "MODEL", "model": "model-alpha-1"},
        ])
        script = os.path.join(HERE, "verify_reviewer_model.py")
        proc = subprocess.run(
            [
                sys.executable,
                script,
                "--transcript",
                transcript,
                "--expected-model",
                "model-alpha-1",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["served_model"], "model-alpha-1")
        self.assertEqual(payload["served_models"], ["model-alpha-1"])
        self.assertEqual(payload["expected_model"], "model-alpha-1")


if __name__ == "__main__":
    unittest.main()
