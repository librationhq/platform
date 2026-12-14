"""Issue #2589 live PostgreSQL 18 witness under spine_app + FORCE RLS.

Drives real `intake_report`, `record_step`, `shred_envelope`, and
`console.card_evidence` against PostgreSQL 18 under non-superuser roles
(`spine_app` for writes/reads, `spine_console_reader` for the evidence view)
to verify:
  1. Zero-model-call abstentions (`Abstained(cause=..., detail=None)`) and
     model declinations without `detail` mint ZERO `ai_prose` DEKs in
     `spine.dek_registry`, insert ZERO rows in `spine.ai_prose`, and seal
     `spine.ai_runs.output` without `detail`, `_prose_withheld`, or
     `_prose_commitment`.
  2. `console.card_evidence` serves those abstentions cleanly with no `_prose`
     key, and still withholds them (`evidence_withheld=True, claim=None`) once
     the ancestor report's envelope is shredded.
  3. Non-`None` `detail` prose on `Abstained` still mints an `ai_prose` DEK,
     stores `{"detail": ...}` in `spine.ai_prose`, seals `_prose_withheld` +
     salted `_prose_commitment` in `spine.ai_runs.output`, and erases cleanly
     when `shred_envelope` shreds the ancestor report's slice.

Explicit fixed clocks and fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from evals.tranche import run_tranche as RT  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.envelope import (  # noqa: E402
    content_commitment,
    shred_envelope,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

T1 = db_util.TENANT
FIXED_NOW = datetime(2026, 9, 15, 16, 0, tzinfo=timezone.utc)
PERSON_A = "member-2589-pg-a@example.edu"
PERSON_B = "member-2589-pg-b@example.edu"


class NullProseAbstentionLivePg(unittest.TestCase):
    """Live PG18 + spine_app + FORCE RLS witness for issue #2589."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        cls.addClassCleanup(cls.conn.close)
        cls.console_conn = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_console_reader"),
            autocommit=True,
        )
        cls.addClassCleanup(cls.console_conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
            assert who == ("spine_app", False, False), f"expected spine_app, got {who}"
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        with cls.console_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        with self.console_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _intake_card(self, *, reporter_ref: str, text: str) -> tuple[str, str, str]:
        out = intake_report(
            self.conn,
            tenant_id=T1,
            source_channel="member_web",
            verification_tier="authenticated_member",
            content_text=text,
            reporter_ref=reporter_ref,
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": FIXED_NOW.isoformat(),
            },
            intake_priority="normal",
            arrived_at=FIXED_NOW,
        )
        card_id = str(out["card_id"])
        rep_id = str(out["report_id"])
        dek_id = str(
            self._q(
                "SELECT dek_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND person_ref = %s AND data_class = 'report_content'",
                T1,
                card_id,
                reporter_ref,
            )[0][0]
        )
        return card_id, rep_id, dek_id

    def test_null_detail_abstentions_mint_no_dek_and_write_no_ai_prose_on_pg18(self):
        card_id, rep_id, report_dek = self._intake_card(
            reporter_ref=PERSON_A,
            text="West stairwell handrail is loose on the second floor.",
        )
        ref = report_ref(rep_id)
        cases = (
            ("u1", C.Abstained(cause="breaker_open")),
            ("u2", C.Abstained(cause="spend_ceiling")),
            ("u3", C.Abstained(cause="first_progress")),
            ("u4", C.Abstained(cause="hard_timeout")),
            ("u5", C.Abstained(cause="not_dispatched")),
            ("u6", C.Abstained(cause="refusal")),
            ("u7", C.Abstained(cause="card_deadline")),
            ("u8", {"abstained": True, "cause": "low_confidence"}),
        )
        run_ids: list[str] = []
        for step, response in cases:
            run_id, out = record_step(
                self.conn,
                tenant_id=T1,
                card_id=card_id,
                step=step,
                model_id="fictional-model",
                model_version="v1",
                prompt=f"fictional prompt {step}",
                input_refs=[ref],
                source_refs=[ref],
                response=response,
            )
            self.assertIsInstance(out, C.Abstained)
            self.assertIsNone(out.detail)
            run_ids.append(run_id)

        ai_prose_deks = self._q(
            "SELECT count(*) FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND data_class = 'ai_prose'",
            T1,
            card_id,
        )[0][0]
        self.assertEqual(
            ai_prose_deks,
            0,
            "zero-prose abstentions must not mint an ai_prose DEK in dek_registry",
        )
        ai_prose_rows = self._q(
            "SELECT count(*) FROM spine.ai_prose "
            "WHERE tenant_id = %s AND card_id = %s::uuid",
            T1,
            card_id,
        )[0][0]
        self.assertEqual(
            ai_prose_rows,
            0,
            "zero-prose abstentions must not insert into spine.ai_prose",
        )

        sealed_rows = self._q(
            "SELECT step, output FROM spine.ai_runs "
            "WHERE tenant_id = %s AND card_id = %s::uuid ORDER BY step",
            T1,
            card_id,
        )
        self.assertEqual(len(sealed_rows), len(cases))
        for step, output in sealed_rows:
            self.assertNotIn("detail", output, f"{step}: detail leaked into output")
            self.assertNotIn(
                "_prose_withheld",
                output,
                f"{step}: _prose_withheld sealed for null detail",
            )
            self.assertNotIn(
                "_prose_commitment",
                output,
                f"{step}: _prose_commitment sealed for null detail",
            )

        with self.console_conn.cursor() as cur:
            cur.execute(
                "SELECT step, evidence_withheld, claim "
                "FROM console.card_evidence WHERE card_id = %s::uuid ORDER BY step",
                (card_id,),
            )
            evidence_rows = cur.fetchall()
        self.assertEqual(len(evidence_rows), len(cases))
        for step, withheld, claim in evidence_rows:
            self.assertFalse(withheld, f"{step}: live card should not be withheld")
            self.assertNotIn("_prose", claim)
            self.assertNotIn("_prose_withheld", claim)
            self.assertNotIn("_prose_commitment", claim)
            self.assertNotIn("detail", claim)

        # Shredding the report slice still succeeds cleanly with no ai_prose DEK
        # and makes console.card_evidence withhold all abstention rows.
        shred_envelope(self.conn, tenant_id=T1, dek_id=report_dek)
        with self.console_conn.cursor() as cur:
            cur.execute(
                "SELECT evidence_withheld, claim "
                "FROM console.card_evidence WHERE card_id = %s::uuid",
                (card_id,),
            )
            after_shred = cur.fetchall()
        self.assertEqual(after_shred, [(True, None)] * len(cases))

    def test_non_null_detail_abstention_still_mints_dek_commits_and_erases_on_pg18(self):
        card_id, rep_id, report_dek = self._intake_card(
            reporter_ref=PERSON_B,
            text="East elevator door stalls between the first and second floors.",
        )
        ref = report_ref(rep_id)
        detail_text = "fictional model declination citing east wing ambiguity"
        run_id, out = record_step(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            step="u3",
            model_id="fictional-model",
            model_version="v1",
            prompt="fictional prompt u3",
            input_refs=[ref],
            source_refs=[ref],
            response=C.Abstained(cause="low_confidence", detail=detail_text),
        )
        self.assertIsInstance(out, C.Abstained)

        deks = self._q(
            "SELECT dek_id::text, wrapped_dek FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND data_class = 'ai_prose' AND shredded_at IS NULL",
            T1,
            card_id,
        )
        self.assertEqual(len(deks), 1)
        dek_id, salt = deks[0][0], bytes(deks[0][1])

        prose_rows = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            T1,
            run_id,
        )
        self.assertEqual(prose_rows, [({"detail": detail_text},)])

        sealed = self._q(
            "SELECT output FROM spine.ai_runs WHERE tenant_id = %s AND run_id = %s::uuid",
            T1,
            run_id,
        )[0][0]
        self.assertNotIn("detail", sealed)
        self.assertEqual(sealed["_prose_withheld"], ["detail"])
        self.assertEqual(
            sealed["_prose_commitment"],
            {
                **content_commitment(
                    salt, json.dumps({"detail": detail_text}, sort_keys=True)
                ),
                "dek_ref": dek_id,
            },
        )

        # Erasing the report slice also scrubs spine.ai_prose and shreds the ai_prose DEK.
        shred_envelope(self.conn, tenant_id=T1, dek_id=report_dek)
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
                T1,
                run_id,
            ),
            [({},)],
        )
        self.assertIsNotNone(
            self._q(
                "SELECT shredded_at FROM spine.dek_registry "
                "WHERE tenant_id = %s AND dek_id = %s::uuid",
                T1,
                dek_id,
            )[0][0]
        )

    def test_claims_with_prose_preserve_explicit_null_optional_prose_fields_on_pg18(self):
        card_id, rep_id, _report_dek = self._intake_card(
            reporter_ref=PERSON_B,
            text="South stairwell light is flickering near the roof exit.",
        )
        ref = report_ref(rep_id)
        u6_id, _ = record_step(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            step="u6",
            model_id="fictional-model",
            model_version="v1",
            prompt="fictional prompt u6",
            input_refs=[ref],
            source_refs=[ref],
            response=C.U6MissingInfo(
                rationale="emergency suppresses clarify question",
                confidence=0.9,
                missing=[],
                drafted_question=None,
            ),
        )
        u7_id, _ = record_step(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            step="u7",
            model_id="fictional-model",
            model_version="v1",
            prompt="fictional prompt u7",
            input_refs=[ref],
            source_refs=[ref],
            response=C.U7PacketDraft(
                rationale="south stairwell light flickering",
                confidence=0.88,
                issue_description="South stairwell light flickering near roof exit.",
                source_and_timestamp=None,
            ),
        )
        rows = self._q(
            "SELECT r.step, r.output, p.prose FROM spine.ai_runs r "
            "JOIN spine.ai_prose p ON p.tenant_id = r.tenant_id AND p.run_id = r.run_id "
            "WHERE r.tenant_id = %s AND r.run_id = ANY(%s::uuid[]) ORDER BY r.step",
            T1,
            [u6_id, u7_id],
        )
        self.assertEqual(len(rows), 2)
        completed = {step: RT.complete_claim(out, prose) for step, out, prose in rows}
        self.assertIn("drafted_question", completed["u6"])
        self.assertIsNone(completed["u6"]["drafted_question"])
        self.assertIn("source_and_timestamp", completed["u7"])
        self.assertIsNone(completed["u7"]["source_and_timestamp"])

        case = {
            "id": "fictional-2589-pg-absent",
            "expect_model": {
                "u6": {"drafted_question": {"absent": "emergency suppresses clarify"}},
                "u7": {"source_and_timestamp": {"absent": "no header timestamp"}},
            },
        }
        observed = {
            "u6": (completed["u6"], "fictional-model", 0.9),
            "u7": (completed["u7"], "fictional-model", 0.88),
        }
        score, fields = RT.score_walk(case, {"route": "continue"}, observed)
        self.assertEqual(score["outcome"], "correct")
        self.assertEqual(score["u7_source_observation"], "correct")
        evidence = RT.newly_graded_evidence(case, fields, score["passed"])
        self.assertIsNotNone(evidence)
        self.assertTrue(evidence["u6_draft_observed_null"])


if __name__ == "__main__":
    unittest.main()
