"""Ruling 48 (2026-09-15) — Slice-Scoped Cryptographic Shredding Witness.

Founder ruling 48 (*"THE SHRED IS SLICE-SCOPED — RULED 2026-09-15"*):
  Asked whether erasure should stay slice-scoped by default (everything one
  person holds on one case, as built) or gain a narrower class-scoped erase
  alongside it, the founder selected:
      "Slice-scoped as built; narrower erase when a real need appears."
  Not selected: adding a class-scoped erase now.

This module witnesses both the offline public-API / scrub-registry contract and
the live PostgreSQL 18 slice-erasure physics across `spine.dek_registry`,
`spine.reports`, `spine.ai_prose`, `spine.ai_runs`, `spine.event_staging`, and
`spine.events`.

Kill table — failure modes refused by this witness:
  1. Speculative class-scoped erase API or `data_class` argument added to
     `shred_envelope`, or a narrow erase helper exported on `envelope`.
     -> Refused by `ShredSliceScopedOfflineContract`
        (`test_shred_envelope_exposes_only_slice_scoped_api`).
  2. `_CONTENT_OF_CLASS` drops `"report_content"` or `"ai_prose"`, drops
     `tenant_id` / `card_id` scoping, or lets the `'anonymous'` sentinel rule
     drift between the two classes.
     -> Refused by `ShredSliceScopedOfflineContract`
        (`test_content_of_class_registry_and_shared_sentinel_rule`).
  3. `content_commitment(salt, text)` loses determinism, salt-sensitivity,
     bare-hash separation, or its `sha256-salted-v1` envelope shape.
     -> Refused by `ShredSliceScopedOfflineContract`
        (`test_content_commitment_is_deterministic_and_salt_sensitive`).
  4. `shred_envelope` shreds only the single `dek_id` passed rather than the
     whole `(tenant_id, person_ref, card_id)` slice (in either direction:
     `report_content` -> `ai_prose` or `ai_prose` -> `report_content`), leaks
     erasure to another card of the same person or another person on the same
     card, or mutates sealed chain commitments.
     -> Refused by `ShredSliceScopedLivePgWitness`
        (`test_bidirectional_slice_erasure_preserves_other_cards_people_and_chain`).
  5. Mid-slice failure (unregistered `data_class` sorting after real scrubs, or
     a zero-row scrub after a sibling scrub already ran, or a missing backing
     row) commits a partial shred instead of rolling back atomically; a
     card-less slice (`card_id IS NULL`) silently claims erasure instead of
     raising; or a mismatched/unset session tenant or foreign-tenant `dek_id`
     erases another campus's data.
     -> Refused by `ShredSliceScopedLivePgWitness`
        (`test_atomic_rollback_cardless_and_cross_tenant_refusals`).
  6. Shredding the `'anonymous'` slice misses either `IS NULL` or literal
     `'anonymous'` rows in `spine.reports` / `spine.ai_prose`, or over-erases
     a named reporter's content and envelopes on the same card.
     -> Refused by `ShredSliceScopedLivePgWitness`
        (`test_anonymous_sentinel_erases_null_and_literal_without_touching_named`).

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import inspect
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402 — D-081.4: a missing dep fails loudly, never skips

from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.store.envelope import (  # noqa: E402
    content_commitment, ensure_envelope, shred_envelope,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import record_step, report_ref  # noqa: E402

FIXED_ARRIVED_AT = datetime(2026, 9, 15, 12, 0, tzinfo=timezone.utc)
OTHER_TENANT = "00000000-0000-4000-8000-000000000002"

PERSON_A = "member-r48-a@example.edu"
PERSON_B = "member-r48-b@example.edu"


class ShredSliceScopedOfflineContract(unittest.TestCase):
    """Zero-DB contract witness for Ruling 48's slice-scoped shred seam."""

    def test_shred_envelope_exposes_only_slice_scoped_api(self):
        sig = inspect.signature(envelope.shred_envelope)
        params = list(sig.parameters.values())
        self.assertEqual(
            [p.name for p in params],
            ["conn", "tenant_id", "dek_id"],
            "Ruling 48: shred_envelope must stay slice-scoped with exactly "
            "(conn, *, tenant_id, dek_id) — no data_class or narrower filter",
        )
        self.assertNotIn("data_class", sig.parameters)
        self.assertEqual(params[0].kind, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        self.assertEqual(params[1].kind, inspect.Parameter.KEYWORD_ONLY)
        self.assertEqual(params[2].kind, inspect.Parameter.KEYWORD_ONLY)
        self.assertIs(params[1].default, inspect.Parameter.empty)
        self.assertIs(params[2].default, inspect.Parameter.empty)

        defined_public = {
            name
            for name, obj in inspect.getmembers(envelope, inspect.isfunction)
            if obj.__module__ == envelope.__name__ and not name.startswith("_")
        }
        self.assertEqual(
            defined_public,
            {"ensure_envelope", "content_commitment", "shred_envelope"},
            "Ruling 48 refuses speculative class-scoped erase helpers on "
            "packages.spine.store.envelope",
        )
        shred_like_exports = sorted(
            name
            for name in dir(envelope)
            if not name.startswith("_")
            and ("shred" in name.lower() or "erase" in name.lower())
        )
        self.assertEqual(
            shred_like_exports,
            ["shred_envelope"],
            "only the slice-scoped shred_envelope primitive may be exported",
        )

    def test_content_of_class_registry_and_shared_sentinel_rule(self):
        registry = envelope._CONTENT_OF_CLASS
        self.assertIn("report_content", registry)
        self.assertIn("ai_prose", registry)
        self.assertEqual(
            set(registry),
            {"report_content", "ai_prose"},
            "expected both report_content and ai_prose registered in "
            "_CONTENT_OF_CLASS",
        )

        report_sql = " ".join(registry["report_content"].split())
        prose_sql = " ".join(registry["ai_prose"].split())

        self.assertTrue(
            report_sql.startswith("UPDATE spine.reports SET content_text = '' WHERE "),
            f"unexpected report_content scrub target: {report_sql!r}",
        )
        self.assertTrue(
            prose_sql.startswith("UPDATE spine.ai_prose SET prose = '{}'::jsonb WHERE "),
            f"unexpected ai_prose scrub target: {prose_sql!r}",
        )

        report_where = report_sql.split("WHERE ", 1)[1]
        prose_where = prose_sql.split("WHERE ", 1)[1]

        self.assertEqual(
            report_where,
            "tenant_id = %s AND card_id = %s "
            "AND (reporter_ref = %s "
            "OR (%s = 'anonymous' AND (reporter_ref IS NULL OR reporter_ref = '')))",
            "report_content scrub must scope by tenant_id + card_id and match "
            "literal 'anonymous', NULL, and empty-string '' reporter_ref",
        )
        self.assertEqual(
            prose_where,
            "tenant_id = %s AND card_id = %s "
            "AND (person_ref = %s "
            "OR (%s = 'anonymous' AND (person_ref IS NULL OR person_ref = '')))",
            "ai_prose scrub must scope by tenant_id + card_id and match "
            "literal 'anonymous', NULL, and empty-string '' person_ref",
        )
        self.assertEqual(
            report_where.replace("reporter_ref", "<person_col>"),
            prose_where.replace("person_ref", "<person_col>"),
            "report_content and ai_prose must apply the identical sentinel "
            "rule rather than two rules that can drift",
        )
        self.assertEqual(report_sql.count("%s"), 4)
        self.assertEqual(prose_sql.count("%s"), 4)

    def test_content_commitment_is_deterministic_and_salt_sensitive(self):
        salt_a = b"\x11" * 32
        salt_b = b"\x22" * 32
        text = "Loose handrail on the north stairwell, second floor."
        other_text = "Ceiling tile damp near the east study alcove."
        unicode_text = "El ascensor del ala norte no abre en el segundo piso."

        first = content_commitment(salt_a, text)
        second = content_commitment(salt_a, text)
        self.assertEqual(first, second, "content_commitment must be deterministic")
        self.assertEqual(set(first), {"alg", "hex"})
        self.assertEqual(first["alg"], "sha256-salted-v1")
        self.assertEqual(len(first["hex"]), 64)
        self.assertEqual(
            first["hex"],
            hashlib.sha256(salt_a + text.encode("utf-8")).hexdigest(),
        )
        self.assertNotEqual(
            first["hex"],
            hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "commitment must be salted, never the bare content sha256",
        )

        diff_salt = content_commitment(salt_b, text)
        self.assertEqual(diff_salt["alg"], "sha256-salted-v1")
        self.assertNotEqual(
            first["hex"],
            diff_salt["hex"],
            "different salts must yield different commitments for identical text",
        )

        diff_text = content_commitment(salt_a, other_text)
        self.assertNotEqual(
            first["hex"],
            diff_text["hex"],
            "different texts under the same salt must yield different commitments",
        )

        non_ascii = content_commitment(salt_a, unicode_text)
        self.assertEqual(
            non_ascii,
            {
                "alg": "sha256-salted-v1",
                "hex": hashlib.sha256(
                    salt_a + unicode_text.encode("utf-8")
                ).hexdigest(),
            },
        )


class ShredSliceScopedLivePgWitness(unittest.TestCase):
    """Live PostgreSQL 18 witness for slice-scoped shredding under Ruling 48."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (db_util.TENANT,),
            )

    def setUp(self):
        self._set_tenant(db_util.TENANT)

    def _set_tenant(self, tenant_id: str) -> None:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _add_report_on_card(
        self,
        *,
        tenant_id: str,
        card_id: str,
        reporter_ref: str | None,
        content_text: str,
        verification_tier: str = "authenticated_member",
    ) -> tuple[str, str, bytes]:
        """Attach a report + report_content envelope to an existing card."""
        provenance = {
            "source": "member_web",
            "chain": "direct",
            "time": FIXED_ARRIVED_AT.isoformat(),
        }
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s::uuid, 'member_web', %s, %s, %s, %s, 'normal') "
                    "RETURNING report_id",
                    (
                        tenant_id,
                        card_id,
                        reporter_ref,
                        verification_tier,
                        content_text,
                        json.dumps(provenance),
                    ),
                )
                report_id = str(cur.fetchone()[0])
            dek_id, salt = ensure_envelope(
                self.conn,
                tenant_id=tenant_id,
                person_ref=reporter_ref or "anonymous",
                data_class="report_content",
                card_id=card_id,
            )
        return report_id, dek_id, salt

    def _record_prose(
        self, *, tenant_id: str, card_id: str, report_id: str, rationale: str
    ) -> str:
        run_id, _out = record_step(
            self.conn,
            tenant_id=tenant_id,
            card_id=card_id,
            step="u1",
            model_id="claude-haiku-4-5",
            model_version="20251001",
            prompt="fictional slice-scoped witness prompt",
            input_refs=[report_ref(report_id)],
            source_refs=[report_ref(report_id)],
            response=C.U1Relevance(
                rationale=rationale,
                confidence=0.9,
                campus_relevant=True,
                emergency_like=False,
                category_hint=rationale,
                person_implicating=False,
            ),
        )
        return run_id

    def _slice_envelopes(
        self, tenant_id: str, person_ref: str, card_id: str
    ) -> dict[str, tuple[str, bytes, object, bytes]]:
        rows = self._q(
            "SELECT data_class, dek_id, wrapped_dek, shredded_at, salt_commitment "
            "FROM spine.dek_registry "
            "WHERE tenant_id = %s AND person_ref = %s AND card_id = %s::uuid",
            tenant_id,
            person_ref,
            card_id,
        )
        return {
            data_class: (str(dek_id), bytes(wrapped), shredded_at, bytes(salt_com))
            for data_class, dek_id, wrapped, shredded_at, salt_com in rows
        }

    def test_bidirectional_slice_erasure_preserves_other_cards_people_and_chain(
        self,
    ):
        t1 = db_util.TENANT

        # Card C1: Person A (intake_report + ai_prose) and Person B (report + ai_prose).
        text_a_c1 = "East entrance elevator door stalls between floors one and two."
        prose_a_c1 = "Member A reports the east entrance elevator door is stalling."
        out_a_c1 = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=PERSON_A,
            verification_tier="authenticated_member",
            content_text=text_a_c1,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c1 = out_a_c1["card_id"]
        rep_a_c1 = out_a_c1["report_id"]
        run_a_c1 = self._record_prose(
            tenant_id=t1, card_id=c1, report_id=rep_a_c1, rationale=prose_a_c1
        )

        text_b_c1 = "East entrance lobby call button light is flickering."
        prose_b_c1 = "Member B reports a flickering call button light at east lobby."
        rep_b_c1, _dek_b_c1, _salt_b_c1 = self._add_report_on_card(
            tenant_id=t1,
            card_id=c1,
            reporter_ref=PERSON_B,
            content_text=text_b_c1,
        )
        run_b_c1 = self._record_prose(
            tenant_id=t1, card_id=c1, report_id=rep_b_c1, rationale=prose_b_c1
        )

        # Card C2: Person A submits a second, separate case (report + ai_prose).
        text_a_c2 = "West courtyard walkway lamp flickers after dusk."
        prose_a_c2 = "Member A reports a flickering lamp on the west courtyard path."
        out_a_c2 = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=PERSON_A,
            verification_tier="authenticated_member",
            content_text=text_a_c2,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c2 = out_a_c2["card_id"]
        rep_a_c2 = out_a_c2["report_id"]
        run_a_c2 = self._record_prose(
            tenant_id=t1, card_id=c2, report_id=rep_a_c2, rationale=prose_a_c2
        )

        # Fold staged events into the sealed chain before shredding.
        folded = fold_staging(self.conn, tenant_id=t1)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 5)

        # Capture pre-shred envelopes, salts, prose bodies, and sealed commitments.
        pre_a_c1 = self._slice_envelopes(t1, PERSON_A, c1)
        pre_a_c2 = self._slice_envelopes(t1, PERSON_A, c2)
        pre_b_c1 = self._slice_envelopes(t1, PERSON_B, c1)

        for label, envs in (
            ("A/C1", pre_a_c1),
            ("A/C2", pre_a_c2),
            ("B/C1", pre_b_c1),
        ):
            self.assertEqual(
                set(envs), {"report_content", "ai_prose"}, f"{label} missing class"
            )
            for cls_name, (_dek, wrapped, shredded_at, salt_com) in envs.items():
                self.assertGreaterEqual(
                    len(wrapped), 16, f"{label}/{cls_name} salt missing pre-shred"
                )
                self.assertIsNone(
                    shredded_at, f"{label}/{cls_name} unexpectedly shredded"
                )
                self.assertEqual(salt_com, hashlib.sha256(wrapped).digest())

        a_c1_report_dek, a_c1_report_salt, _, a_c1_report_salt_com = pre_a_c1[
            "report_content"
        ]
        a_c1_prose_dek, a_c1_prose_salt, _, a_c1_prose_salt_com = pre_a_c1[
            "ai_prose"
        ]
        a_c2_prose_dek = pre_a_c2["ai_prose"][0]

        pre_prose_a_c1 = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_a_c1,
        )[0][0]
        pre_prose_a_c2 = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_a_c2,
        )[0][0]
        pre_prose_b_c1 = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_b_c1,
        )[0][0]
        self.assertEqual(pre_prose_a_c1["rationale"], prose_a_c1)
        self.assertEqual(pre_prose_a_c2["rationale"], prose_a_c2)
        self.assertEqual(pre_prose_b_c1["rationale"], prose_b_c1)

        # Verify pre-shred sealed commitments recompute from the pre-shred salts.
        sealed_c1_row = self._q(
            "SELECT payload, row_hash FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'report.received'",
            t1,
            c1,
        )[0]
        pre_event_payload, pre_event_hash = sealed_c1_row[0], bytes(sealed_c1_row[1])
        pre_event_com = pre_event_payload["content_commitment"]
        self.assertEqual(pre_event_com["alg"], "sha256-salted-v1")
        self.assertEqual(pre_event_com["dek_ref"], a_c1_report_dek)
        self.assertEqual(
            pre_event_com["hex"],
            content_commitment(a_c1_report_salt, text_a_c1)["hex"],
        )

        pre_staged_com = self._q(
            "SELECT payload->'content_commitment' FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'report.received'",
            t1,
            c1,
        )[0][0]
        self.assertEqual(pre_staged_com, pre_event_com)

        pre_run_output = self._q(
            "SELECT output FROM spine.ai_runs "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_a_c1,
        )[0][0]
        pre_prose_com = pre_run_output["_prose_commitment"]
        self.assertEqual(pre_prose_com["alg"], "sha256-salted-v1")
        self.assertEqual(pre_prose_com["dek_ref"], a_c1_prose_dek)
        self.assertEqual(
            pre_prose_com["hex"],
            content_commitment(
                a_c1_prose_salt, json.dumps(pre_prose_a_c1, sort_keys=True)
            )["hex"],
        )

        # Forward direction: call shred_envelope ONCE with ONLY A's report_content dek_id on C1.
        shred_envelope(self.conn, tenant_id=t1, dek_id=a_c1_report_dek)

        # 1. BOTH report_content AND ai_prose for Person A on C1 are erased + shredded.
        post_a_c1 = self._slice_envelopes(t1, PERSON_A, c1)
        for cls_name, expected_salt_com in (
            ("report_content", a_c1_report_salt_com),
            ("ai_prose", a_c1_prose_salt_com),
        ):
            _dek, wrapped, shredded_at, salt_com = post_a_c1[cls_name]
            self.assertEqual(
                wrapped,
                b"",
                f"A/C1 {cls_name} wrapped_dek must be destroyed by the one slice shred",
            )
            self.assertIsNotNone(
                shredded_at,
                f"A/C1 {cls_name} shredded_at must be stamped by the one slice shred",
            )
            self.assertEqual(
                salt_com,
                expected_salt_com,
                "salt_commitment stays intact as proof of which salt died",
            )

        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_a_c1,
            ),
            [("",)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_a_c1,
            ),
            [({},)],
        )

        # 2. Person A's other card (C2) is 100% intact.
        post_a_c2_after_first = self._slice_envelopes(t1, PERSON_A, c2)
        self.assertEqual(post_a_c2_after_first, pre_a_c2)
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_a_c2,
            ),
            [(text_a_c2,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_a_c2,
            ),
            [(pre_prose_a_c2,)],
        )

        # 3. Person B on the SAME card (C1) is 100% intact.
        post_b_c1_after_first = self._slice_envelopes(t1, PERSON_B, c1)
        self.assertEqual(post_b_c1_after_first, pre_b_c1)
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_b_c1,
            ),
            [(text_b_c1,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_b_c1,
            ),
            [(pre_prose_b_c1,)],
        )

        # 4. Sealed chain commitments remain intact while wrapped_dek is empty bytes.
        post_event_payload, post_event_hash = self._q(
            "SELECT payload, row_hash FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND literal = 'report.received'",
            t1,
            c1,
        )[0]
        self.assertEqual(post_event_payload["content_commitment"], pre_event_com)
        self.assertEqual(bytes(post_event_hash), pre_event_hash)
        self.assertEqual(
            self._q(
                "SELECT payload->'content_commitment' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND literal = 'report.received'",
                t1,
                c1,
            )[0][0],
            pre_event_com,
        )
        self.assertEqual(
            self._q(
                "SELECT output->'_prose_commitment' FROM spine.ai_runs "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_a_c1,
            )[0][0],
            pre_prose_com,
        )

        # Reverse direction: call shred_envelope ONCE using ONLY A's ai_prose dek_id on C2.
        shred_envelope(self.conn, tenant_id=t1, dek_id=a_c2_prose_dek)

        post_a_c2 = self._slice_envelopes(t1, PERSON_A, c2)
        for cls_name in ("ai_prose", "report_content"):
            _dek, wrapped, shredded_at, _salt_com = post_a_c2[cls_name]
            self.assertEqual(
                wrapped,
                b"",
                f"reverse shred via ai_prose dek_id must also destroy A/C2 {cls_name}",
            )
            self.assertIsNotNone(shredded_at)

        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_a_c2,
            ),
            [("",)],
            "reverse shred via ai_prose dek_id must erase A/C2 report_content",
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_a_c2,
            ),
            [({},)],
            "reverse shred via ai_prose dek_id must erase A/C2 ai_prose",
        )

        # Person B on C1 remains 100% untouched after both shreds.
        self.assertEqual(self._slice_envelopes(t1, PERSON_B, c1), pre_b_c1)
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_b_c1,
            ),
            [(text_b_c1,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_b_c1,
            ),
            [(pre_prose_b_c1,)],
        )

    def test_atomic_rollback_cardless_and_cross_tenant_refusals(self):
        t1 = db_util.TENANT

        # ── 1. Unregistered data_class sorting AFTER real scrubs rolls back all updates ──
        # ORDER BY data_class visits 'ai_prose' -> 'report_content' -> 'z_unregistered_class',
        # so BOTH real scrubs execute before the third envelope raises.
        unreg_person = "member-r48-unreg@example.edu"
        unreg_text = "South loading ramp curb chip near bay three."
        unreg_prose = "Member reports a chipped curb on the south loading ramp."
        out_unreg = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=unreg_person,
            verification_tier="authenticated_member",
            content_text=unreg_text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c_unreg = out_unreg["card_id"]
        rep_unreg = out_unreg["report_id"]
        run_unreg = self._record_prose(
            tenant_id=t1,
            card_id=c_unreg,
            report_id=rep_unreg,
            rationale=unreg_prose,
        )
        with self.conn.transaction():
            ensure_envelope(
                self.conn,
                tenant_id=t1,
                person_ref=unreg_person,
                data_class="z_unregistered_class",
                card_id=c_unreg,
            )
        pre_unreg_envs = self._slice_envelopes(t1, unreg_person, c_unreg)
        pre_unreg_prose = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_unreg,
        )[0][0]

        with self.assertRaises(ValueError) as caught_unreg:
            shred_envelope(
                self.conn,
                tenant_id=t1,
                dek_id=pre_unreg_envs["report_content"][0],
            )
        self.assertIn("no registered content location", str(caught_unreg.exception))
        self.assertEqual(
            self._slice_envelopes(t1, unreg_person, c_unreg),
            pre_unreg_envs,
            "unregistered data_class failure must roll back all slice envelopes",
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_unreg,
            ),
            [(unreg_text,)],
            "report_content scrub must roll back when a later class fails",
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_unreg,
            ),
            [(pre_unreg_prose,)],
            "ai_prose scrub must roll back when a later class fails",
        )

        # ── 2. Zero-row scrub refusal AFTER a real sibling scrub already executed ──
        # 'ai_prose' has a real row and scrubs first; 'report_content' has no
        # backing row and fails on rowcount == 0 -> ai_prose must roll back.
        zero_person = "member-r48-zero@example.edu"
        zero_text = "Library mezzanine bench bolt is loose."
        zero_prose = "Member reports a loose bench bolt on library mezzanine."
        out_zero = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=zero_person,
            verification_tier="authenticated_member",
            content_text=zero_text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c_zero = out_zero["card_id"]
        rep_zero = out_zero["report_id"]
        run_zero = self._record_prose(
            tenant_id=t1,
            card_id=c_zero,
            report_id=rep_zero,
            rationale=zero_prose,
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "DELETE FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (t1, rep_zero),
            )
        pre_zero_envs = self._slice_envelopes(t1, zero_person, c_zero)
        pre_zero_prose = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_zero,
        )[0][0]

        with self.assertRaises(ValueError) as caught_zero:
            shred_envelope(
                self.conn,
                tenant_id=t1,
                dek_id=pre_zero_envs["ai_prose"][0],
            )
        self.assertIn("erased no content", str(caught_zero.exception))
        self.assertEqual(
            self._slice_envelopes(t1, zero_person, c_zero),
            pre_zero_envs,
            "zero-row scrub on report_content must roll back sibling ai_prose envelope",
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_zero,
            ),
            [(pre_zero_prose,)],
            "zero-row scrub on report_content must roll back prior ai_prose UPDATE",
        )

        # Symmetric case: real report_content row + ai_prose envelope with no backing row.
        ghost_prose_person = "member-r48-ghost-prose@example.edu"
        ghost_text = "Bike rack anchor bolt missing beside hall six."
        out_ghost = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=ghost_prose_person,
            verification_tier="authenticated_member",
            content_text=ghost_text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c_ghost = out_ghost["card_id"]
        rep_ghost = out_ghost["report_id"]
        with self.conn.transaction():
            ensure_envelope(
                self.conn,
                tenant_id=t1,
                person_ref=ghost_prose_person,
                data_class="ai_prose",
                card_id=c_ghost,
            )
        pre_ghost_envs = self._slice_envelopes(t1, ghost_prose_person, c_ghost)
        with self.assertRaises(ValueError) as caught_ghost:
            shred_envelope(
                self.conn,
                tenant_id=t1,
                dek_id=pre_ghost_envs["report_content"][0],
            )
        self.assertIn("erased no content", str(caught_ghost.exception))
        self.assertEqual(
            self._slice_envelopes(t1, ghost_prose_person, c_ghost),
            pre_ghost_envs,
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_ghost,
            ),
            [(ghost_text,)],
        )

        # ── 3. Card-less slice (card_id IS NULL) refuses safely and rolls back ──
        with self.conn.transaction():
            cardless_dek, cardless_salt = ensure_envelope(
                self.conn,
                tenant_id=t1,
                person_ref="member-r48-cardless@example.edu",
                data_class="report_content",
                card_id=None,
            )
        with self.assertRaises(ValueError) as caught_cardless:
            shred_envelope(self.conn, tenant_id=t1, dek_id=cardless_dek)
        self.assertIn("erased no content", str(caught_cardless.exception))
        cardless_after = self._q(
            "SELECT wrapped_dek, shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND dek_id = %s::uuid",
            t1,
            cardless_dek,
        )[0]
        self.assertEqual(bytes(cardless_after[0]), cardless_salt)
        self.assertIsNone(cardless_after[1])

        # ── 4. Cross-tenant & unset-context refusals leave target campus untouched ──
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'shred-r48-campus-b', "
                "'Shred R48 Campus B (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (OTHER_TENANT,),
            )

        tenant_person = "member-r48-tenant@example.edu"
        tenant_text = "Atrium water fountain pressure is low."
        tenant_prose = "Member reports low water pressure at atrium fountain."
        out_t1 = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=tenant_person,
            verification_tier="authenticated_member",
            content_text=tenant_text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c_t1 = out_t1["card_id"]
        rep_t1 = out_t1["report_id"]
        run_t1 = self._record_prose(
            tenant_id=t1, card_id=c_t1, report_id=rep_t1, rationale=tenant_prose
        )
        pre_t1_envs = self._slice_envelopes(t1, tenant_person, c_t1)
        pre_t1_prose = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_t1,
        )[0][0]
        t1_dek = pre_t1_envs["report_content"][0]

        try:
            # (a) Mismatched session tenant: session is OTHER_TENANT, call names T1.
            self._set_tenant(OTHER_TENANT)
            with self.assertRaises(ValueError) as caught_mismatch:
                shred_envelope(self.conn, tenant_id=t1, dek_id=t1_dek)
            self.assertIn("different campus", str(caught_mismatch.exception))

            # (b) Foreign dek_id under matching session tenant OTHER_TENANT.
            with self.assertRaises(ValueError) as caught_foreign:
                shred_envelope(self.conn, tenant_id=OTHER_TENANT, dek_id=t1_dek)
            self.assertIn("no envelope", str(caught_foreign.exception))

            # (c) Unset session tenant context.
            self._set_tenant("")
            with self.assertRaises(ValueError) as caught_unset:
                shred_envelope(self.conn, tenant_id=t1, dek_id=t1_dek)
            self.assertIn("app.tenant_id", str(caught_unset.exception))
        finally:
            self._set_tenant(t1)

        self.assertEqual(
            self._slice_envelopes(t1, tenant_person, c_t1),
            pre_t1_envs,
            "cross-tenant refusals must leave target envelopes untouched",
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_t1,
            ),
            [(tenant_text,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_t1,
            ),
            [(pre_t1_prose,)],
        )

    def test_anonymous_sentinel_erases_null_and_literal_without_touching_named(
        self,
    ):
        t1 = db_util.TENANT

        # Card C3 holds three reporters: NULL, literal 'anonymous', and named PERSON_B.
        text_null = "Basement corridor exit sign bulb is out (null reporter)."
        prose_null = "Anonymous (null) report notes a dark basement exit sign."
        out_null = intake_report(
            self.conn,
            tenant_id=t1,
            source_channel="member_web",
            reporter_ref=None,
            verification_tier="unverified",
            content_text=text_null,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=FIXED_ARRIVED_AT,
        )
        c3 = out_null["card_id"]
        rep_null = out_null["report_id"]
        run_null = self._record_prose(
            tenant_id=t1, card_id=c3, report_id=rep_null, rationale=prose_null
        )

        text_lit = "Basement corridor door closer squeaks (literal anonymous)."
        prose_lit = "Literal 'anonymous' report notes a squeaking door closer."
        rep_lit, _dek_lit, _salt_lit = self._add_report_on_card(
            tenant_id=t1,
            card_id=c3,
            reporter_ref="anonymous",
            content_text=text_lit,
            verification_tier="unverified",
        )
        run_lit = self._record_prose(
            tenant_id=t1, card_id=c3, report_id=rep_lit, rationale=prose_lit
        )

        text_named = "Basement corridor floor mat is curled near stairs."
        prose_named = "Named member B reports a curled floor mat near stairs."
        rep_named, _dek_named, _salt_named = self._add_report_on_card(
            tenant_id=t1,
            card_id=c3,
            reporter_ref=PERSON_B,
            content_text=text_named,
        )
        run_named = self._record_prose(
            tenant_id=t1, card_id=c3, report_id=rep_named, rationale=prose_named
        )

        # Confirm both NULL and literal 'anonymous' truly exist before shredding.
        self.assertEqual(
            self._q(
                "SELECT reporter_ref, content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_null,
            ),
            [(None, text_null)],
        )
        self.assertEqual(
            self._q(
                "SELECT reporter_ref, content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_lit,
            ),
            [("anonymous", text_lit)],
        )
        self.assertEqual(
            self._q(
                "SELECT person_ref FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_null,
            ),
            [(None,)],
        )
        self.assertEqual(
            self._q(
                "SELECT person_ref FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_lit,
            ),
            [("anonymous",)],
        )

        pre_anon_envs = self._slice_envelopes(t1, "anonymous", c3)
        pre_named_envs = self._slice_envelopes(t1, PERSON_B, c3)
        pre_named_prose = self._q(
            "SELECT prose FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s::uuid",
            t1,
            run_named,
        )[0][0]
        self.assertEqual(set(pre_anon_envs), {"report_content", "ai_prose"})
        self.assertEqual(set(pre_named_envs), {"report_content", "ai_prose"})

        # Shred the 'anonymous' slice ONCE.
        shred_envelope(
            self.conn,
            tenant_id=t1,
            dek_id=pre_anon_envs["report_content"][0],
        )

        # BOTH NULL-reporter and literal-'anonymous' reports and ai_prose rows are erased.
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_null,
            ),
            [("",)],
            "NULL reporter_ref report must be erased by 'anonymous' slice shred",
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_lit,
            ),
            [("",)],
            "literal 'anonymous' report must be erased by 'anonymous' slice shred",
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_null,
            ),
            [({},)],
            "NULL person_ref ai_prose must be erased by 'anonymous' slice shred",
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_lit,
            ),
            [({},)],
            "literal 'anonymous' ai_prose must be erased by 'anonymous' slice shred",
        )

        post_anon_envs = self._slice_envelopes(t1, "anonymous", c3)
        for cls_name in ("report_content", "ai_prose"):
            _dek, wrapped, shredded_at, _salt_com = post_anon_envs[cls_name]
            self.assertEqual(wrapped, b"")
            self.assertIsNotNone(shredded_at)

        # Named Person B on the same card C3 stays 100% intact.
        self.assertEqual(
            self._slice_envelopes(t1, PERSON_B, c3),
            pre_named_envs,
            "shredding 'anonymous' must never touch named Person B's envelopes",
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                t1,
                rep_named,
            ),
            [(text_named,)],
        )
        self.assertEqual(
            self._q(
                "SELECT prose FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                t1,
                run_named,
            ),
            [(pre_named_prose,)],
        )


if __name__ == "__main__":
    unittest.main()
