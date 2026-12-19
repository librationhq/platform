"""Issue #2589 zero-DB contract witness — null-only prose never mints ai_prose DEKs.

When EVERY `_PROSE_FIELDS` slot in an output is `None` (for example every
zero-model-call `Abstained(cause=..., detail=None)` such as `breaker_open`,
`spend_ceiling`, `first_progress`, `hard_timeout`, `refusal`, `not_dispatched`,
`card_deadline`), `_withhold_and_keep_prose()` must strip the key from `kept`
and return `withheld=[]`, `removed={}`.

When an output ALREADY carries at least one non-`None` prose value (every
`U1..U8` claim carrying `rationale`, `Abstained(detail="...")`, or mixed
nested dicts/lists), `_withhold_and_keep_prose()` must preserve explicit `None`
optional prose fields (such as `U7PacketDraft.source_and_timestamp=None` and
`U6MissingInfo.drafted_question=None`) losslessly in `withheld` and `removed`
so `evals.tranche.run_tranche.complete_claim` -> `score_walk` reconstructs the
explicit `None` faithfully.

Kill table — failure modes refused by this zero-DB witness:
  1. `_withhold_and_keep_prose()` returns non-empty `withheld`/`removed` when
     all stripped prose slots are `None` (`{"detail": None}`), causing `if prose:`
     in `record_step()` to treat absent prose as real prose.
     -> Refused by `WithholdAndKeepProseNullContract`.
  2. `record_step()` on `Abstained(..., detail=None)` queries `_prose_slice`, locks
     the slice via `_slice_already_shredded`, calls `ensure_envelope(...,
     data_class="ai_prose")` (minting a live 32-byte DEK), inserts `{"detail": null}`
     into `spine.ai_prose`, or seals `_prose_withheld` / `_prose_commitment` into
     `spine.ai_runs.output`.
     -> Refused by `RecordStepNullProseNoDekContract`.
  3. Non-`None` prose (substantive string `detail`, empty string `""`, claim
     `rationale`, or nested/list non-null prose) is dropped instead of withheld,
     committed, and stored in `spine.ai_prose`.
     -> Refused by `RecordStepNullProseNoDekContract` and
        `WithholdAndKeepProseNullContract`.
  4. Dropping explicit `None` optional prose fields (`source_and_timestamp=None`,
     `drafted_question=None`, `category_hint=None`) from claims that already carry
     non-`None` prose breaks lossless reconstruction in
     `evals.tranche.run_tranche.complete_claim` -> `score_walk` ->
     `newly_graded_evidence`.
     -> Refused by `LosslessClaimOptionalNullProseContract` and
        `WithholdAndKeepProseNullContract`.
  5. Legacy `_withhold_prose()` 2-tuple seam stops stripping `"detail"` or changes
     its pre-existing two-tuple contract depended on by `prompts.py` and
     `test_observation_attribution_witness.py`.
     -> Refused by `LegacyWithholdProseSeamContract`.

Fictional data only (`@example.edu`). No database (`db_util` never imported).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from evals.tranche import run_tranche as RT  # noqa: E402
from packages.spine.store.envelope import content_commitment  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import runs as R  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000000001"
PERSON_A = "member-2589-a@example.edu"

ZERO_MODEL_CALL_CAUSES = (
    "breaker_open",
    "spend_ceiling",
    "first_progress",
    "hard_timeout",
    "refusal",
    "not_dispatched",
    "card_deadline",
)


class _FakeTx:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _FakeCursor:
    def __init__(self, conn: "_FakeSpineConn"):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        self._conn.executed.append((sql, params))
        low = " ".join(sql.split()).lower()
        if "spine.current_tenant()" in low or "current_setting('app.tenant_id'" in low:
            self._rows = [(self._conn.session_tenant,)]
            return
        if "pg_advisory_xact_lock" in low:
            self._conn.lock_calls += 1
            self._rows = [()]
            return
        if "from spine.reports" in low:
            tenant_id, report_ids = params
            id_set = set(report_ids)
            matches = {
                (r["card_id"], r["reporter_ref"])
                for r in self._conn.reports
                if r["tenant_id"] == tenant_id and r["report_id"] in id_set
            }
            self._rows = list(matches)
            return
        if "from spine.dek_registry" in low:
            self._conn.dek_queries += 1
            self._rows = []
            return
        if low.startswith("insert into spine.ai_runs"):
            run_id = uuid.uuid4()
            self._conn.ai_runs.append(
                {
                    "run_id": str(run_id),
                    "tenant_id": params[0],
                    "card_id": params[1],
                    "step": params[2],
                    "output": json.loads(params[7]),
                    "confidence": params[8],
                    "source_refs": json.loads(params[13]),
                }
            )
            self._rows = [(run_id,)]
            return
        if low.startswith("insert into spine.ai_prose"):
            self._conn.ai_prose.append(
                {
                    "run_id": str(params[0]),
                    "tenant_id": params[1],
                    "card_id": params[2],
                    "person_ref": params[3],
                    "prose": json.loads(params[4]),
                }
            )
            self._rows = []
            return
        if low.startswith("insert into spine.event_staging"):
            self._conn.staged_events.append(
                {
                    "tenant_id": params[0],
                    "card_id": params[1],
                    "literal": params[2],
                    "payload": json.loads(params[3]),
                }
            )
            self._rows = []
            return
        raise AssertionError(f"unexpected SQL in zero-DB fake: {sql}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeSpineConn:
    def __init__(self, *, session_tenant: str = TENANT_A):
        self.session_tenant = session_tenant
        self.reports: list[dict] = []
        self.ai_runs: list[dict] = []
        self.ai_prose: list[dict] = []
        self.staged_events: list[dict] = []
        self.executed: list[tuple[str, object]] = []
        self.lock_calls = 0
        self.dek_queries = 0

    def cursor(self):
        return _FakeCursor(self)

    def transaction(self):
        return _FakeTx()


class WithholdAndKeepProseNullContract(unittest.TestCase):
    """`_withhold_and_keep_prose` treats `None` prose slots as absent, never prose."""

    def test_abstained_with_null_detail_yields_empty_withheld_and_empty_prose(self):
        for cause in (*ZERO_MODEL_CALL_CAUSES, "low_confidence"):
            with self.subTest(cause=cause):
                abstention = C.Abstained(cause=cause)
                kept, withheld, prose = R._withhold_and_keep_prose(
                    abstention.model_dump(mode="json")
                )
                self.assertEqual(
                    kept,
                    {"abstained": True, "cause": cause, "failure_kind": None},
                    "detail must remain absent from kept output",
                )
                self.assertNotIn("detail", kept)
                self.assertEqual(
                    withheld,
                    [],
                    f"null detail for {cause!r} must not be reported in withheld",
                )
                self.assertEqual(
                    prose,
                    {},
                    f"null detail for {cause!r} must produce falsy empty prose dict",
                )

    def test_abstained_with_non_null_detail_including_empty_string_is_withheld(self):
        for detail in ("leaf outside the ratified release", "", "   "):
            with self.subTest(detail=detail):
                abstention = C.Abstained(cause="invalid_output", detail=detail)
                kept, withheld, prose = R._withhold_and_keep_prose(
                    abstention.model_dump(mode="json")
                )
                self.assertNotIn("detail", kept)
                self.assertEqual(withheld, ["detail"])
                self.assertEqual(prose, {"detail": detail})

    def test_optional_null_prose_fields_on_claims_with_prose_are_preserved_losslessly(self):
        u1 = C.U1Relevance(
            rationale="elevator stopped on third floor",
            confidence=0.88,
            campus_relevant=True,
            emergency_like=False,
            category_hint=None,
            person_implicating=False,
        )
        kept, withheld, prose = R._withhold_and_keep_prose(u1.model_dump(mode="json"))
        self.assertNotIn("rationale", kept)
        self.assertNotIn("category_hint", kept)
        self.assertEqual(withheld, ["category_hint", "rationale"])
        self.assertEqual(
            prose,
            {"category_hint": None, "rationale": "elevator stopped on third floor"},
        )

        u6 = C.U6MissingInfo(
            rationale="exact floor is missing",
            confidence=0.8,
            missing=["floor number"],
            drafted_question=None,
        )
        kept6, withheld6, prose6 = R._withhold_and_keep_prose(
            u6.model_dump(mode="json")
        )
        self.assertNotIn("drafted_question", kept6)
        self.assertEqual(withheld6, ["drafted_question", "missing", "rationale"])
        self.assertEqual(
            prose6,
            {
                "drafted_question": None,
                "missing": ["floor number"],
                "rationale": "exact floor is missing",
            },
        )

    def test_nested_dicts_and_lists_collapse_only_when_all_prose_is_null(self):
        nested_null = {"outer": {"detail": None, "category_hint": None, "ok": True}}
        kept, withheld, prose = R._withhold_and_keep_prose(nested_null)
        self.assertEqual(kept, {"outer": {"ok": True}})
        self.assertEqual(withheld, [])
        self.assertEqual(prose, {})

        nested_mixed = {
            "outer": {"detail": "paraphrase", "category_hint": None, "ok": True}
        }
        kept_m, withheld_m, prose_m = R._withhold_and_keep_prose(nested_mixed)
        self.assertEqual(kept_m, {"outer": {"ok": True}})
        self.assertEqual(withheld_m, ["outer.category_hint", "outer.detail"])
        self.assertEqual(
            prose_m, {"outer": {"detail": "paraphrase", "category_hint": None}}
        )

        list_all_null = {
            "candidates": [
                {"card_ref": "c1", "evidence": None},
                {"card_ref": "c2", "evidence": None},
            ]
        }
        kept_ln, withheld_ln, prose_ln = R._withhold_and_keep_prose(list_all_null)
        self.assertEqual(
            kept_ln, {"candidates": [{"card_ref": "c1"}, {"card_ref": "c2"}]}
        )
        self.assertEqual(withheld_ln, [])
        self.assertEqual(prose_ln, {})

        list_mixed = {
            "candidates": [
                {"card_ref": "c1", "evidence": None},
                {"card_ref": "c2", "evidence": "same north stairwell"},
            ]
        }
        kept_lm, withheld_lm, prose_lm = R._withhold_and_keep_prose(list_mixed)
        self.assertEqual(
            kept_lm, {"candidates": [{"card_ref": "c1"}, {"card_ref": "c2"}]}
        )
        self.assertEqual(withheld_lm, ["candidates.evidence"])
        self.assertEqual(
            prose_lm,
            {"candidates": [{"evidence": None}, {"evidence": "same north stairwell"}]},
        )


class RecordStepNullProseNoDekContract(unittest.TestCase):
    """`record_step` mints zero ai_prose DEKs and writes zero ai_prose rows when detail=None."""

    def _conn_with_report(self) -> tuple[_FakeSpineConn, str, str]:
        conn = _FakeSpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        rep_id = str(uuid.uuid4())
        conn.reports.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "report_id": rep_id,
                "reporter_ref": PERSON_A,
            }
        )
        return conn, card_id, rep_id

    def test_zero_model_call_abstentions_mint_no_dek_and_write_no_ai_prose(self):
        for cause in ZERO_MODEL_CALL_CAUSES:
            with self.subTest(cause=cause):
                conn, card_id, rep_id = self._conn_with_report()
                ref = R.report_ref(rep_id)
                minted: list[dict] = []

                def fake_ensure_envelope(*args, **kwargs):
                    minted.append(kwargs)
                    return str(uuid.uuid4()), b"\x33" * 32

                with mock.patch.object(
                    R, "ensure_envelope", side_effect=fake_ensure_envelope
                ):
                    run_id, out = R.record_step(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=card_id,
                        step="u1",
                        model_id="fictional-model",
                        model_version="v1",
                        prompt="fictional prompt",
                        input_refs=[ref],
                        source_refs=[ref],
                        response=C.Abstained(cause=cause),
                    )

                self.assertIsInstance(out, C.Abstained)
                self.assertEqual(out.cause, cause)
                self.assertIsNone(out.detail)
                self.assertEqual(
                    minted,
                    [],
                    f"{cause!r} abstention with detail=None minted an ai_prose DEK",
                )
                self.assertEqual(
                    conn.lock_calls,
                    0,
                    f"{cause!r} abstention with detail=None acquired slice advisory lock",
                )
                self.assertEqual(
                    conn.dek_queries,
                    0,
                    f"{cause!r} abstention with detail=None queried dek_registry",
                )
                self.assertEqual(
                    conn.ai_prose,
                    [],
                    f"{cause!r} abstention with detail=None inserted spine.ai_prose",
                )
                self.assertEqual(len(conn.ai_runs), 1)
                sealed = conn.ai_runs[0]["output"]
                self.assertEqual(
                    sealed,
                    {"abstained": True, "cause": cause, "failure_kind": None},
                )
                self.assertNotIn("detail", sealed)
                self.assertNotIn("_prose_withheld", sealed)
                self.assertNotIn("_prose_commitment", sealed)
                self.assertEqual(len(conn.staged_events), 1)
                self.assertEqual(
                    conn.staged_events[0]["literal"], "understand.abstained"
                )
                self.assertEqual(conn.staged_events[0]["payload"]["cause"], cause)
                self.assertEqual(
                    conn.staged_events[0]["payload"]["ai_run_id"], run_id
                )

    def test_model_declination_without_detail_mints_no_dek_and_writes_no_ai_prose(self):
        for raw in (
            {"abstained": True, "cause": "low_confidence"},
            {"abstained": True, "cause": "low_confidence", "detail": None},
            {"abstained": True, "cause": "low_confidence", "detail": ""},
        ):
            with self.subTest(raw=raw):
                conn, card_id, rep_id = self._conn_with_report()
                ref = R.report_ref(rep_id)
                minted: list[dict] = []

                def fake_ensure_envelope(*args, **kwargs):
                    minted.append(kwargs)
                    return str(uuid.uuid4()), b"\x44" * 32

                with mock.patch.object(
                    R, "ensure_envelope", side_effect=fake_ensure_envelope
                ):
                    _run_id, out = R.record_step(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=card_id,
                        step="u3",
                        model_id="fictional-model",
                        model_version="v1",
                        prompt="fictional prompt",
                        input_refs=[ref],
                        source_refs=[ref],
                        response=raw,
                    )

                self.assertIsInstance(out, C.Abstained)
                self.assertEqual(out.cause, "low_confidence")
                self.assertIsNone(out.detail)
                self.assertEqual(minted, [])
                self.assertEqual(conn.ai_prose, [])
                sealed = conn.ai_runs[0]["output"]
                self.assertNotIn("_prose_withheld", sealed)
                self.assertNotIn("_prose_commitment", sealed)

    def test_abstained_with_non_null_detail_still_withholds_commits_and_stores_prose(self):
        conn, card_id, rep_id = self._conn_with_report()
        ref = R.report_ref(rep_id)
        dek_id = str(uuid.uuid4())
        salt = b"\x55" * 32
        minted: list[dict] = []

        def fake_ensure_envelope(*args, **kwargs):
            minted.append(kwargs)
            return dek_id, salt

        detail_text = "fictional declination prose about the west stairwell"
        with mock.patch.object(R, "ensure_envelope", side_effect=fake_ensure_envelope):
            run_id, out = R.record_step(
                conn,
                tenant_id=TENANT_A,
                card_id=card_id,
                step="u3",
                model_id="fictional-model",
                model_version="v1",
                prompt="fictional prompt",
                input_refs=[ref],
                source_refs=[ref],
                response=C.Abstained(cause="low_confidence", detail=detail_text),
            )

        self.assertIsInstance(out, C.Abstained)
        self.assertEqual(len(minted), 1)
        self.assertEqual(minted[0]["data_class"], "ai_prose")
        self.assertEqual(minted[0]["person_ref"], PERSON_A)
        self.assertEqual(minted[0]["card_id"], card_id)
        self.assertEqual(len(conn.ai_prose), 1)
        self.assertEqual(conn.ai_prose[0]["run_id"], run_id)
        self.assertEqual(conn.ai_prose[0]["prose"], {"detail": detail_text})
        sealed = conn.ai_runs[0]["output"]
        self.assertNotIn("detail", sealed)
        self.assertEqual(sealed["_prose_withheld"], ["detail"])
        expected_com = {
            **content_commitment(salt, json.dumps({"detail": detail_text}, sort_keys=True)),
            "dek_ref": dek_id,
        }
        self.assertEqual(sealed["_prose_commitment"], expected_com)


class LosslessClaimOptionalNullProseContract(unittest.TestCase):
    """Claims carrying non-null prose preserve explicit `None` prose fields for tranche grading."""

    def _seal_and_reconstruct(self, step: str, claim) -> dict:
        conn = _FakeSpineConn(session_tenant=TENANT_A)
        card_id = str(uuid.uuid4())
        rep_id = str(uuid.uuid4())
        conn.reports.append(
            {
                "tenant_id": TENANT_A,
                "card_id": card_id,
                "report_id": rep_id,
                "reporter_ref": PERSON_A,
            }
        )
        ref = R.report_ref(rep_id)
        dek_id = str(uuid.uuid4())
        salt = b"\x66" * 32
        with mock.patch.object(R, "ensure_envelope", return_value=(dek_id, salt)):
            R.record_step(
                conn,
                tenant_id=TENANT_A,
                card_id=card_id,
                step=step,
                model_id="fictional-model",
                model_version="v1",
                prompt=f"fictional prompt {step}",
                input_refs=[ref],
                source_refs=[ref],
                response=claim,
            )
        self.assertEqual(len(conn.ai_runs), 1)
        self.assertEqual(len(conn.ai_prose), 1)
        return RT.complete_claim(conn.ai_runs[0]["output"], conn.ai_prose[0]["prose"])

    def test_u7_null_source_and_timestamp_round_trips_into_score_walk(self):
        claim = C.U7PacketDraft(
            rationale="west elevator stopped on second floor",
            confidence=0.86,
            issue_description="West elevator stopped on second floor.",
            source_and_timestamp=None,
        )
        completed = self._seal_and_reconstruct("u7", claim)
        self.assertIn("source_and_timestamp", completed)
        self.assertIsNone(completed["source_and_timestamp"])

        observed = {"u7": (completed, "fictional-model", 0.86)}
        walk = {"route": "continue"}

        absent_case = {
            "id": "fictional-2589-u7-absent",
            "expect_model": {
                "u7": {"source_and_timestamp": {"absent": "no header timestamp"}}
            },
        }
        absent_score, _ = RT.score_walk(absent_case, walk, observed)
        self.assertEqual(absent_score["outcome"], "correct")
        self.assertEqual(absent_score["u7_source_observation"], "correct")
        self.assertTrue(absent_score["passed"])

        expected_case = {
            "id": "fictional-2589-u7-wrong-null",
            "expect_model": {
                "u7": {"source_and_timestamp": "member_web · 2026-11-21T09:30:00Z"}
            },
        }
        wrong_score, _ = RT.score_walk(expected_case, walk, observed)
        self.assertEqual(wrong_score["outcome"], "wrong")
        self.assertEqual(wrong_score["u7_source_observation"], "wrong")
        self.assertFalse(wrong_score["passed"])

    def test_u6_null_drafted_question_round_trips_into_score_walk_and_newly_graded_evidence(self):
        claim = C.U6MissingInfo(
            rationale="emergency report: never draft clarify question",
            confidence=0.91,
            missing=[],
            drafted_question=None,
        )
        completed = self._seal_and_reconstruct("u6", claim)
        self.assertIn("drafted_question", completed)
        self.assertIsNone(completed["drafted_question"])

        case = {
            "id": "fictional-2589-u6-absent",
            "expect_model": {
                "u6": {"drafted_question": {"absent": "emergency suppresses clarify"}}
            },
        }
        observed = {"u6": (completed, "fictional-model", 0.91)}
        walk = {"route": "continue"}

        score, fields = RT.score_walk(case, walk, observed)
        self.assertEqual(score["outcome"], "correct")
        self.assertTrue(score["passed"])
        evidence = RT.newly_graded_evidence(case, fields, score["passed"])
        self.assertIsNotNone(evidence)
        self.assertTrue(evidence["u6_draft_observed_null"])


class LegacyWithholdProseSeamContract(unittest.TestCase):
    """`_withhold_prose` preserves its pre-0124 two-tuple seam for existing callers."""

    def test_legacy_withhold_prose_keeps_two_tuple_contract_for_null_detail(self):
        abstention = C.Abstained(cause="refusal")
        kept, withheld = R._withhold_prose(abstention.model_dump(mode="json"))
        self.assertEqual(
            kept, {"abstained": True, "cause": "refusal", "failure_kind": None}
        )
        self.assertNotIn("detail", kept)
        self.assertEqual(withheld, ["detail"])

    def test_legacy_withhold_prose_keeps_identical_kept_shape_for_prompts(self):
        u1 = C.U1Relevance(
            rationale="the lift is stopped",
            confidence=0.86,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )
        kept_legacy, _ = R._withhold_prose(u1.model_dump(mode="json"))
        kept_new, _, _ = R._withhold_and_keep_prose(u1.model_dump(mode="json"))
        self.assertEqual(kept_legacy, kept_new)
        self.assertEqual(
            kept_new,
            {
                "confidence": 0.86,
                "campus_relevant": True,
                "emergency_like": False,
                "person_implicating": False,
            },
        )


if __name__ == "__main__":
    unittest.main()
