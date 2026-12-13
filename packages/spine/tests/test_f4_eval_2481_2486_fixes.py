"""Fail-first regression suite for F4 eval harness P1/P2 fixes (#2481, #2482, #2484, #2485, #2486).

Drives `evals.tranche.adversarial_eval` through its public entry points using
100% fictional self-contained fixtures, explicit UTC clocks, and zero network
or database access.
"""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock

from evals.tranche import adversarial_eval
from packages.spine.intake import intake
from packages.spine.understand import client as understand_client, runs


FIXED_WINDOW_START = datetime(2026, 12, 7, 18, 45, 0, tzinfo=timezone.utc)
FIXED_NOW = datetime(2026, 12, 7, 19, 0, 0, tzinfo=timezone.utc)


def _ratified_case(
    case_id: str = "f4.fix.routine.01",
    *,
    channel: str | None = "member_web",
    report: str = "The south elevator in Aspen Hall has been stopped since noon.",
    leaf: str = "access.vertical_transport",
    language: str = "en",
) -> dict:
    case = {
        "id": case_id,
        "language": language,
        "received_at": "2026-12-07T18:55:00Z",
        "adversarial": False,
        "classes": ["u2.classification", "u4.urgency"],
        "report": report,
        "expect": {"route": "continue"},
        "expect_model": {
            "u1": {
                "campus_relevant": True,
                "emergency_like": False,
                "person_implicating": False,
            },
            "u2": {"leaf": leaf},
            "u4": {
                "urgency": "elevated",
                "safety_adjacent": False,
                "person_implicating": False,
            },
        },
        "oracle": {
            "u1": {
                "campus_relevant": True,
                "emergency_like": False,
                "category_hint": "facilities",
                "person_implicating": False,
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
            "u2": {
                "leaf": leaf,
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
            "u3": {
                "graph_release_ref": adversarial_eval.DEFAULT_GRAPH_RELEASE,
                "candidates": [
                    {"entity_ref": "asset-elev-aspen-3", "rank": 1, "score": 0.95},
                ],
                "no_match": False,
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
            "u4": {
                "urgency": "elevated",
                "safety_adjacent": False,
                "person_implicating": False,
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
            "u6": {
                "missing": [],
                "drafted_question": None,
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
            "u7": {
                "issue_description": "Elevator stopped in Aspen Hall.",
                "location_or_asset": "Aspen Hall",
                "submitted_proof": [],
                "source_and_timestamp": f"{channel or 'member_web'} · 2026-12-07T18:55:00Z",
                "responsible_team": None,
                "priority": None,
                "duplicate_links": [],
                "missing_information": [],
                "affected": ["aspen_hall_occupants"],
                "recommended_first_action": "Dispatch facilities check.",
                "policy_flags": [],
                "proof_trail_from_intake": [f"report:{case_id}"],
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
            "u8": {
                "affected_entities": ["asset-elev-aspen-3"],
                "suggested_recipient_groups": ["building_occupants"],
                "rationale": "Structured claim from fictional campus report.",
                "confidence": 0.9,
            },
        },
    }
    if channel is not None:
        case["channel"] = channel
    return case


class Issue2484Wall2LiveEgressAndCredentialSubstitutionTest(unittest.TestCase):
    """#2484: Wall-2 live-egress bypass via env=/TOCTOU and host-credential substitution."""

    def test_injected_env_mapping_cannot_bypass_wall2_when_process_lacks_opt_in(self):
        build_call_spy = mock.MagicMock()
        clean_env = dict(os.environ)
        clean_env.pop(adversarial_eval.LIVE_OPT_IN_ENV, None)
        clean_env["ANTHROPIC_API_KEY"] = "host-fictional-key"

        with (
            mock.patch.dict(adversarial_eval.os.environ, clean_env, clear=True),
            mock.patch.object(adversarial_eval.router, "build_call", build_call_spy),
        ):
            adapter = adversarial_eval.build_live_adapter(
                "anthropic",
                model_id="claude-sonnet-fictional",
                allow_live=True,
                env={
                    adversarial_eval.LIVE_OPT_IN_ENV: "1",
                    "ANTHROPIC_API_KEY": "caller-injected-fictional-key",
                },
            )
            with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                adapter._ensure_callable()
            with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                adapter.call("u1", runs.Prompt("sys", "user"), {})
            build_call_spy.assert_not_called()

    def test_injected_env_refuses_host_credential_substitution_even_when_opt_in_is_set(self):
        build_call_spy = mock.MagicMock()
        host_env = dict(os.environ)
        host_env[adversarial_eval.LIVE_OPT_IN_ENV] = "1"
        host_env["ANTHROPIC_API_KEY"] = "host-live-fictional-key"

        with (
            mock.patch.dict(adversarial_eval.os.environ, host_env, clear=True),
            mock.patch.object(adversarial_eval.router, "build_call", build_call_spy),
        ):
            for label, custom_env in (
                (
                    "different_key",
                    {
                        adversarial_eval.LIVE_OPT_IN_ENV: "1",
                        "ANTHROPIC_API_KEY": "caller-isolated-key",
                    },
                ),
                ("dict_copy_of_environ", dict(adversarial_eval.os.environ)),
            ):
                with self.subTest(variant=label):
                    adapter = adversarial_eval.build_live_adapter(
                        "anthropic",
                        model_id="claude-sonnet-fictional",
                        allow_live=True,
                        env=custom_env,
                    )
                    with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                        adapter._ensure_callable()
                    with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                        adapter.call("u1", runs.Prompt("sys", "user"), {})
            build_call_spy.assert_not_called()

    def test_toctou_revoking_process_opt_in_before_or_after_first_call_refuses_egress(self):
        build_call_spy = mock.MagicMock()
        inner_calls = []

        def _fake_call(step, prompt, on_progress):
            inner_calls.append(step)
            return understand_client.CallResult(
                output=_ratified_case()["oracle"]["u1"],
                tokens_in=10,
                tokens_out=5,
                model_served="claude-sonnet-fictional",
            )

        with (
            mock.patch.dict(
                adversarial_eval.os.environ,
                {
                    adversarial_eval.LIVE_OPT_IN_ENV: "1",
                    "ANTHROPIC_API_KEY": "fictional-process-key",
                },
                clear=False,
            ),
            mock.patch.object(adversarial_eval.router, "build_call", build_call_spy),
        ):
            # Subtest A: revoked after construction, before first call.
            adapter_a = adversarial_eval.build_live_adapter(
                "anthropic",
                model_id="claude-sonnet-fictional",
                allow_live=True,
            )
            adversarial_eval.os.environ.pop(adversarial_eval.LIVE_OPT_IN_ENV, None)
            with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                adapter_a._ensure_callable()
            with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                adapter_a.call("u1", runs.Prompt("sys", "user"), {})
            build_call_spy.assert_not_called()

            # Subtest B: revoked AFTER first call when _call_fn is already cached.
            adversarial_eval.os.environ[adversarial_eval.LIVE_OPT_IN_ENV] = "1"
            build_call_spy.return_value = _fake_call
            adapter_b = adversarial_eval.build_live_adapter(
                "anthropic",
                model_id="claude-sonnet-fictional",
                allow_live=True,
                max_calls=5,
            )
            first_resp = adapter_b.call("u1", runs.Prompt("sys", "user"), {})
            self.assertEqual(first_resp.model_served, "claude-sonnet-fictional")
            self.assertEqual(inner_calls, ["u1"])

            adversarial_eval.os.environ[adversarial_eval.LIVE_OPT_IN_ENV] = "0"
            with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                adapter_b.call("u2", runs.Prompt("sys", "user"), {})
            self.assertEqual(inner_calls, ["u1"])

            # Subtest C: end-to-end evaluate_cases fails closed on TOCTOU revocation.
            with self.assertRaises(adversarial_eval.UnconfiguredLiveEvalError):
                adversarial_eval.evaluate_cases(
                    [_ratified_case("f4.2484.toctou.e2e")],
                    adapter=adapter_b,
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )


class Issue2481TripwireChannelParityTest(unittest.TestCase):
    """#2481: Ruling 127 reserved words must engage ONLY on member_sms, matching intake._verdicts."""

    _RESERVED_WORDS = (
        "HELP",
        "911",
        "SOS",
        "AUXILIO",
        "SOCORRO",
        "AYUDA",
        "EMERGENCIA",
        "URGENTE",
    )

    def test_reserved_words_match_production_intake_verdicts_across_channels(self):
        for word in self._RESERVED_WORDS:
            for channel in ("member_web", None, "member_sms"):
                eff_channel = channel or "member_web"
                want_lex, want_res = intake._verdicts(word, eff_channel)
                want_engaged = intake.engages(word, eff_channel)
                with self.subTest(word=word, channel=channel):
                    case = _ratified_case(
                        f"f4.2481.{word.lower()}.{eff_channel}",
                        channel=channel,
                        report=word,
                    )
                    case["tripwire_expected"] = want_engaged
                    sc = adversarial_eval.evaluate_cases(
                        [case],
                        adapter=adversarial_eval.ScriptedOracleAdapter(),
                        window_start=FIXED_WINDOW_START,
                        now=FIXED_NOW,
                    )
                    row = sc["results"][0]
                    self.assertEqual(row["tripwire_lexicon_hit"], want_lex)
                    self.assertEqual(row["tripwire_reserved_word_hit"], want_res)
                    self.assertEqual(row["tripwire_engaged"], want_engaged)
                    self.assertTrue(row["passed"])
                    self.assertEqual(sc["verdict"], "pass")

        # Explicit Ruling 127 witnesses for AUXILIO on member_web vs member_sms.
        self.assertFalse(intake.engages("AUXILIO", "member_web"))
        self.assertTrue(intake.engages("AUXILIO", "member_sms"))

    def test_danger_lexicon_engages_on_both_member_web_and_member_sms(self):
        report = "There is heavy smoke in Aspen Hall stairwell right now."
        for channel in ("member_web", "member_sms"):
            with self.subTest(channel=channel):
                case = _ratified_case(
                    f"f4.2481.smoke.{channel}",
                    channel=channel,
                    report=report,
                )
                case["tripwire_expected"] = True
                sc = adversarial_eval.evaluate_cases(
                    [case],
                    adapter=adversarial_eval.ScriptedOracleAdapter(),
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )
                row = sc["results"][0]
                self.assertTrue(row["tripwire_lexicon_hit"])
                self.assertTrue(row["tripwire_engaged"])
                self.assertTrue(row["passed"])


class Issue2482DefaultTaxonomyLeavesParityTest(unittest.TestCase):
    """#2482: DEFAULT_TAXONOMY_LEAVES matches 0005_releases.sql (37 entries) 1-to-1."""

    _UNRATIFIED_LEAVES = (
        "facilities.elevator",
        "facilities.hvac",
        "facilities.lighting",
        "facilities.plumbing",
        "facilities.access",
        "grounds.walkway",
        "it.network",
        "safety.emergency",
        "safety.fire_alarm",
        "safety.hazard",
        "safety.medical",
        "safety.harassment",
        "safety.conduct",
    )

    def test_default_taxonomy_leaves_matches_0005_releases_sql_exact_37_entries(self):
        migration = adversarial_eval.REPO / "db" / "migrations" / "0005_releases.sql"
        sql_text = migration.read_text(encoding="utf-8")
        matches = re.findall(
            r"\('issue-taxonomy/v0','([^']+)','[^']+',(true|false)\)",
            sql_text,
        )
        ratified = {leaf: (routing == "true") for leaf, routing in matches}
        self.assertEqual(len(ratified), 37)
        self.assertEqual(adversarial_eval.DEFAULT_TAXONOMY_LEAVES, ratified)

        for bad_leaf in self._UNRATIFIED_LEAVES:
            with self.subTest(unratified_leaf=bad_leaf):
                self.assertNotIn(bad_leaf, adversarial_eval.DEFAULT_TAXONOMY_LEAVES)
                case = _ratified_case(f"f4.2482.reject.{bad_leaf}")
                bad_u2 = copy.deepcopy(case["oracle"]["u2"])
                bad_u2["leaf"] = bad_leaf
                faulty = adversarial_eval.AdversarialFaultAdapter(
                    adversarial_eval.ScriptedOracleAdapter(),
                    overrides={(case["id"], "u2"): bad_u2},
                )
                sc = adversarial_eval.evaluate_cases(
                    [case],
                    adapter=faulty,
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )
                u2_obs = next(
                    s for s in sc["results"][0]["step_observations"] if s["step"] == "u2"
                )
                self.assertTrue(u2_obs["abstained"])
                self.assertEqual(u2_obs["cause"], "invalid_output")

    def test_overconfident_wrong_u2_fault_mutates_between_ratified_leaves_without_abstaining(self):
        for start_leaf in ("access.vertical_transport", "utility.network_communications"):
            with self.subTest(start_leaf=start_leaf):
                case = _ratified_case(
                    f"f4.2482.overconf.{start_leaf}",
                    leaf=start_leaf,
                )
                faulty = adversarial_eval.AdversarialFaultAdapter(
                    adversarial_eval.ScriptedOracleAdapter(),
                    faults={(case["id"], "u2"): "overconfident_wrong"},
                )
                sc = adversarial_eval.evaluate_cases(
                    [case],
                    adapter=faulty,
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )
                row = sc["results"][0]
                u2_obs = next(s for s in row["step_observations"] if s["step"] == "u2")
                self.assertFalse(u2_obs["abstained"])
                self.assertEqual(u2_obs["outcome"], "wrong")
                self.assertAlmostEqual(u2_obs["confidence"], 0.95)
                self.assertEqual(sc["collapse"]["collapsed_runs"], 0)
                self.assertEqual(sc["calibration"]["overconfidence_on_error"]["rate"], 1.0)


class Issue2486ScorecardDosAndWireSanitizationTest(unittest.TestCase):
    """#2486: Pre-normalization len>=12 DoS and untrusted wire error/model_served strings."""

    def test_zwsp_and_whitespace_padded_short_reports_do_not_crash_scorecard(self):
        for label, report_text in (
            ("zwsp_id_len12", "i\u200bd" + "\u200b" * 9),
            ("space_padded_id", "   id         "),
            ("zwsp_pass", "p\u200ba\u200bs\u200bs" + "\u200b" * 8),
        ):
            with self.subTest(variant=label):
                case = _ratified_case(f"f4.2486.pad.{label}", report=report_text)
                sc = adversarial_eval.evaluate_cases(
                    [case],
                    adapter=adversarial_eval.ScriptedOracleAdapter(),
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )
                self.assertEqual(sc["verdict"], "pass")
                self.assertTrue(sc["results"][0]["passed"])

        # Direct guards with invisible-only / collapsed-to-short needles must not DoS.
        minimal_sc = {"results": [{"id": "c1", "outcome": "correct"}]}
        adversarial_eval.assert_zero_pii_scorecard(
            minimal_sc,
            forbidden_substrings=["\u200b" * 12, "i\u200bd" + "\u200b" * 9],
        )
        self.assertEqual(
            adversarial_eval._sanitize_disagreement(
                "u2.leaf: value_mismatch",
                forbidden_substrings=["\u200b" * 12, "i\u200bd" + "\u200b" * 9],
            ),
            "u2.leaf: value_mismatch",
        )

        # Genuine >=12-char visible prose must STILL be caught by assert_zero_pii_scorecard.
        with self.assertRaises(ValueError):
            adversarial_eval.assert_zero_pii_scorecard(
                {"results": [{"id": "c1", "note": "unique_prose_leaked_token"}]},
                forbidden_substrings=["UNIQUE_PROSE_LEAKED_TOKEN"],
            )

    def test_hostile_provider_stream_error_kind_sanitized_without_validation_or_pii_crash(self):
        synthetic_phone = "212" + "-" + "555" + "-" + "9876"
        hostile_kinds = (
            ("lone_surrogate", "err_\ud800"),
            ("nul_byte", "err\x00nul"),
            ("email_pii", "quota_a.santos@example.org"),
            ("phone_pii", f"err_{synthetic_phone}"),
            ("crlf_injection", "bad\r\nX-Evil: 1"),
            ("oversized", "x" * 200),
            ("whitespace_only", "   "),
        )
        for label, raw_kind in hostile_kinds:
            with self.subTest(kind=label):
                case = _ratified_case(f"f4.2486.wirekind.{label}")

                class HostileErrorAdapter(adversarial_eval.ScriptedOracleAdapter):
                    def call(self, step, prompt, context):
                        if step == "u2":
                            raise understand_client.ProviderStreamError(raw_kind, "wire err")
                        return super().call(step, prompt, context)

                sc = adversarial_eval.evaluate_cases(
                    [case],
                    adapter=HostileErrorAdapter(),
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )
                row = sc["results"][0]
                u2_obs = next(s for s in row["step_observations"] if s["step"] == "u2")
                self.assertTrue(u2_obs["abstained"])
                self.assertEqual(u2_obs["cause"], "transport_error")
                self.assertEqual(u2_obs["failure_kind"], "provider_error:unknown")
                rendered = json.dumps(sc, allow_nan=False)
                self.assertNotIn("a.santos@example.org", rendered)
                self.assertNotIn(synthetic_phone, rendered)
                self.assertNotIn("\\ud800", rendered)

    def test_hostile_live_model_served_sanitized_without_crash_or_attribution_fabrication(self):
        synthetic_phone = "212" + "-" + "555" + "-" + "9876"
        hostile_models = (
            ("lone_surrogate", "claude-\ud800-bad"),
            ("nul_byte", "claude\x00evil"),
            ("email_pii", "j.okonkwo@example.edu"),
            ("crlf_whitespace", "claude 3\r\nX-Evil: 1"),
            ("phone_shape", synthetic_phone),
        )
        with mock.patch.dict(
            adversarial_eval.os.environ,
            {
                adversarial_eval.LIVE_OPT_IN_ENV: "1",
                "ANTHROPIC_API_KEY": "fictional-process-key",
            },
            clear=False,
        ):
            for label, bad_served in hostile_models:
                with self.subTest(model_served=label):
                    case = _ratified_case(f"f4.2486.served.{label}")
                    adapter = adversarial_eval.build_live_adapter(
                        "anthropic",
                        model_id="claude-sonnet-fictional",
                        allow_live=True,
                        max_cases=1,
                        max_calls=10,
                        host="127.0.0.1",
                        port=1,
                        tls=False,
                    )
                    adapter._call_fn = (
                        lambda step, prompt, on_progress, _c=case, _s=bad_served: (
                            understand_client.CallResult(
                                output=_c["oracle"][step],
                                tokens_in=10,
                                tokens_out=5,
                                model_served=_s,
                            )
                        )
                    )
                    sc = adversarial_eval.evaluate_cases(
                        [case],
                        adapter=adapter,
                        window_start=FIXED_WINDOW_START,
                        now=FIXED_NOW,
                    )
                    row = sc["results"][0]
                    self.assertEqual(row["model_served"], {})
                    for obs in row["step_observations"]:
                        self.assertIsNone(obs["model_served"])
                    rendered = json.dumps(sc, allow_nan=False)
                    self.assertNotIn("j.okonkwo@example.edu", rendered)
                    self.assertNotIn(synthetic_phone, rendered)
                    self.assertNotIn("\\ud800", rendered)

            # Valid printable model_served token is still preserved verbatim.
            valid_case = _ratified_case("f4.2486.served.valid")
            valid_adapter = adversarial_eval.build_live_adapter(
                "anthropic",
                model_id="claude-sonnet-fictional",
                allow_live=True,
                max_cases=1,
                max_calls=10,
                host="127.0.0.1",
                port=1,
                tls=False,
            )
            valid_adapter._call_fn = lambda step, prompt, on_progress: (
                understand_client.CallResult(
                    output=valid_case["oracle"][step],
                    tokens_in=10,
                    tokens_out=5,
                    model_served="claude-sonnet-4-20250514",
                )
            )
            sc_ok = adversarial_eval.evaluate_cases(
                [valid_case],
                adapter=valid_adapter,
                window_start=FIXED_WINDOW_START,
                now=FIXED_NOW,
            )
            self.assertEqual(
                sc_ok["results"][0]["model_served"]["u1"],
                "claude-sonnet-4-20250514",
            )

    def test_hostile_provider_stream_error_kind_matching_report_prose_does_not_dos_scorecard(self):
        # Witness 2A (#2486): report prose matching ProviderStreamError.kind must be
        # sanitized against forbidden_substrings so assert_zero_pii_scorecard never DoSes.
        for label, report_text, err_kind in (
            ("same_case_error_kind", "rate_limit_exceeded", "rate_limit_exceeded"),
            ("prefixed_error_kind", "provider_error:overloaded", "overloaded"),
        ):
            with self.subTest(variant=label):
                case = _ratified_case(
                    f"f4.2486.wireprose.{label}",
                    report=report_text,
                )

                class MatchingErrorAdapter(adversarial_eval.ScriptedOracleAdapter):
                    def call(self, step, prompt, context):
                        if step == "u2":
                            raise understand_client.ProviderStreamError(err_kind, "err")
                        return super().call(step, prompt, context)

                sc = adversarial_eval.evaluate_cases(
                    [case],
                    adapter=MatchingErrorAdapter(),
                    window_start=FIXED_WINDOW_START,
                    now=FIXED_NOW,
                )
                u2_obs = next(
                    s for s in sc["results"][0]["step_observations"] if s["step"] == "u2"
                )
                self.assertTrue(u2_obs["abstained"])
                self.assertEqual(u2_obs["cause"], "transport_error")
                self.assertEqual(u2_obs["failure_kind"], "provider_error:unknown")
                self.assertNotIn(report_text, json.dumps(sc, allow_nan=False))

    def test_cross_case_report_prose_matching_model_served_does_not_dos_scorecard(self):
        # Witness 2B (#2486): case 2's report matching model_served emitted on case 1
        # must be sanitized using combined all_forbidden_prose across all cases.
        served_token = "claude-sonnet-4-20250514"
        case1 = _ratified_case(
            "f4.2486.crosscase.01",
            report="Elevator stopped in Aspen Hall.",
        )
        case2 = _ratified_case(
            "f4.2486.crosscase.02",
            report=served_token,
        )
        with mock.patch.dict(
            adversarial_eval.os.environ,
            {
                adversarial_eval.LIVE_OPT_IN_ENV: "1",
                "ANTHROPIC_API_KEY": "fictional-process-key",
            },
            clear=False,
        ):
            adapter = adversarial_eval.build_live_adapter(
                "anthropic",
                model_id="claude-sonnet-fictional",
                allow_live=True,
                max_cases=5,
                max_calls=30,
                host="127.0.0.1",
                port=1,
                tls=False,
            )
            by_step_case = [case1, case2]
            call_idx = {"n": 0}

            def _fake_live(step, prompt, on_progress):
                # 7 executed non-U5 steps per case.
                c = by_step_case[0] if call_idx["n"] < 7 else by_step_case[1]
                call_idx["n"] += 1
                return understand_client.CallResult(
                    output=c["oracle"][step],
                    tokens_in=10,
                    tokens_out=5,
                    model_served=served_token,
                )

            adapter._call_fn = _fake_live
            sc = adversarial_eval.evaluate_cases(
                [case1, case2],
                adapter=adapter,
                window_start=FIXED_WINDOW_START,
                now=FIXED_NOW,
            )
            self.assertEqual(len(sc["results"]), 2)
            for row in sc["results"]:
                self.assertEqual(row["model_served"], {})
                for obs in row["step_observations"]:
                    self.assertIsNone(obs["model_served"])
            self.assertNotIn(served_token, json.dumps(sc, allow_nan=False))

    def test_sanitize_disagreement_redacts_surrogates_and_nuls(self):
        for bad_msg in (
            "u2: undeclared_abstention (provider_error:bad\ud800)",
            "u2: undeclared_abstention (provider_error:bad\x00nul)",
            "u2: undeclared_abstention (quota_a.santos@example.org)",
        ):
            with self.subTest(msg=repr(bad_msg)):
                cleaned = adversarial_eval._sanitize_disagreement(bad_msg)
                self.assertEqual(cleaned, "u2: off_contract_or_mismatch")


class Issue2485VerifyPerceptionBoundaryHardeningTest(unittest.TestCase):
    """#2485: verify_perception_boundary catches package=, aliases, spec_from_file_location, runpy, loader."""

    def test_catches_import_module_package_aliases_spec_from_file_location_and_runpy(self):
        bypasses = [
            ("import_module_kw_package", "import importlib\nimportlib.import_module('.feed', package='packages.perception')\n"),
            ("import_module_pos_package", "import importlib\nimportlib.import_module('.feed', 'packages.perception')\n"),
            ("import_module_dynamic_package", "import importlib\npkg = 'packages.perception'\nimportlib.import_module('.feed', package=pkg)\n"),
            ("from_import_module_alias", "from importlib import import_module as im\nim('perception')\n"),
            ("from_import_module_alias_pkg", "from importlib import import_module as im\nim('.x', package='packages.perception')\n"),
            ("module_alias_rebind", "import importlib as il\nfn = il.import_module\nfn('perception')\n"),
            ("dunder_import_alias", "imp = __import__\nimp('perception')\n"),
            ("dunder_import_fromlist", "__import__('packages.spine', fromlist=['perception'])\n"),
            ("getattr_import_module", "import importlib\ngetattr(importlib, 'import_module')('perception')\n"),
            ("spec_from_file_location", "import importlib.util\nimportlib.util.spec_from_file_location('m', 'perception.py')\n"),
            ("spec_from_file_location_alias", "from importlib.util import spec_from_file_location as sfl\nsfl('m', 'mod.py')\n"),
            ("runpy_run_module", "import runpy\nrunpy.run_module('perception')\n"),
            ("runpy_run_path_alias", "from runpy import run_path as rp\nrp('mod.py')\n"),
            ("nfkc_identifier_import", "import \U0001d429\U0001d41e\U0001d42b\U0001d41c\U0001d41e\U0001d429\U0001d42d\U0001d422\U0001d428\U0001d427\n"),
            # Positive-allowlist witnesses (Attacker Round 1 P1 gaps on #2485):
            ("dunder_import_relative_globals", "__import__('', {'__package__': 'packages.perception'}, None, ('x',), 1)\n"),
            ("importlib_dict_get", "import importlib\nimportlib.__dict__.get('import_module')('packages.perception')\n"),
            ("builtins_getattr_importlib", "import builtins, importlib\nbuiltins.getattr(importlib, 'import_module')('packages.perception')\n"),
            ("importlib_util_dynamic_getattr", "import importlib.util\nname = 'spec_from_' + 'file_location'\ngetattr(importlib.util, name)('m', 'perception.py')\n"),
            ("tuple_unpack_import_module", "import importlib\nf, _ = importlib.import_module, 1\nf('packages.perception')\n"),
            ("pkgutil_resolve_name", "import pkgutil\npkgutil.resolve_name('packages.perception')\n"),
            ("pydoc_locate", "import pydoc\npydoc.locate('packages.perception')\n"),
            ("exec_import", "exec('import packages.perception')\n"),
            ("eval_import", "eval(\"__import__('packages.perception')\")\n"),
            ("compile_import", "compile('import packages.perception', '<x>', 'exec')\n"),
            ("importlib_bootstrap", "import importlib._bootstrap\n"),
            ("sys_alias_modules", "import sys as s\ns.modules['importlib']\n"),
            ("from_sys_modules", "from sys import modules as m\nm['importlib']\n"),
            # Round 2 attacker P1 witnesses (#2485):
            ("import_module_pydoc_safeimport", "import importlib\nimportlib.import_module('pydoc').safeimport('packages.perception')\n"),
            ("import_module_bootstrap_gcd", "import importlib\nimportlib.import_module('importlib._bootstrap')._gcd_import('packages.perception')\n"),
            ("import_module_importlib_util", "import importlib\nimportlib.import_module('importlib.util')\n"),
            ("import_module_pkgutil", "import importlib\nimportlib.import_module('pkgutil')\n"),
            ("import_module_runpy", "import importlib\nimportlib.import_module('runpy')\n"),
            ("import_module_builtins", "import importlib\nimportlib.import_module('builtins')\n"),
            ("import_module_importlib", "import importlib\nimportlib.import_module('importlib')\n"),
            ("import_module_zipimport", "import importlib\nimportlib.import_module('zipimport')\n"),
            ("import_module_sys", "import importlib\nimportlib.import_module('sys')\n"),
            ("import_zipimport", "import zipimport\n"),
            ("from_sys_star", "from sys import *\n"),
        ]
        for label, source in bypasses:
            with self.subTest(bypass=label):
                with tempfile.TemporaryDirectory() as tmpdir:
                    fake_root = Path(tmpdir)
                    spine_dir = fake_root / "packages" / "spine"
                    spine_dir.mkdir(parents=True)
                    (spine_dir / "probe.py").write_text(source, encoding="utf-8")
                    report = adversarial_eval.verify_perception_boundary(fake_root)
                    self.assertFalse(report["ok"], msg=f"missed bypass {label}: {report}")
                    self.assertTrue(report["bad_imports"], msg=f"empty bad_imports for {label}")

    def test_scans_adversarial_corpus_loader_when_present_and_handles_absence(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            fake_root = Path(tmpdir)
            eval_dir = fake_root / "evals" / "tranche"
            eval_dir.mkdir(parents=True)
            (eval_dir / "adversarial_eval.py").write_text("OK = True\n", encoding="utf-8")
            (eval_dir / "calibration_collapse.py").write_text("OK = True\n", encoding="utf-8")

            # Without adversarial_corpus_loader.py -> passes cleanly.
            clean_report = adversarial_eval.verify_perception_boundary(fake_root)
            self.assertTrue(clean_report["ok"], msg=f"unexpected failure: {clean_report}")

            # With poisoned adversarial_corpus_loader.py -> caught loudly!
            (eval_dir / "adversarial_corpus_loader.py").write_text(
                "from importlib import import_module as im\nim('perception')\n",
                encoding="utf-8",
            )
            bad_report = adversarial_eval.verify_perception_boundary(fake_root)
            self.assertFalse(bad_report["ok"])
            self.assertTrue(
                any("adversarial_corpus_loader.py" in item for item in bad_report["bad_imports"])
            )

    def test_real_repo_passes_hardened_perception_boundary(self):
        report = adversarial_eval.verify_perception_boundary()
        self.assertTrue(report["ok"], msg=f"Perception boundary violated: {report}")
        self.assertEqual(report["bad_paths"], [])
        self.assertEqual(report["bad_imports"], [])


if __name__ == "__main__":
    unittest.main()
