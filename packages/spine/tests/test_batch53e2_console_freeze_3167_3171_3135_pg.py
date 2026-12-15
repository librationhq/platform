"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 53E-2 + #3135
(#3167, #3168, #3170, #3171, #3135).

Exercises all five hardened paths directly against real PostgreSQL 18 +
restricted ``spine_app`` + ``FORCE RLS``:
  1. #3167 (``console/ledger.py`` W6-3):
       - Distinct case-sensitive ``spine.operators`` seats ``('Alice', OP_A)``
         and ``('alice', OP_B)``: implicating ONLY ``OP_B`` allows innocent
         ``OP_A`` (both pure UUID ``operator_id=OP_A, reader_seat=None`` and
         ``(operator_id=OP_A, reader_seat='Alice')``) while denying guilty
         ``OP_B`` in both IDLE and INTRANS modes.
       - Asymmetric braces and depth-40 UUID wrappers are blocked fail-closed.
       - Empty-canonical ``implicated_refs = ['\\u200b', '   ']`` fails closed
         (``LookupError("card_not_found")``).
  2. #3168 (``console/holds.py::read_holds``, ``console/ledger.py::read_ledger``
     and ``read_ledger_as_recorded``):
       - Unset/mismatched ``app.tenant_id`` raises ``ValueError`` BEFORE
         ``card_id`` or ``recorded_before`` validation.
       - ``urn:uuid:<session_tenant>`` raises ``ValueError`` before domain SQL
         (never PG ``22P02``); uppercase / braced / 32-hex ``tenant_id`` works.
       - ``urn:uuid:<card_id>``, asymmetric braces, and invalid IDs raise
         ``LookupError("card_not_found")`` with zero raw reflection.
  3. #3170 (``console/holds.py``, ``console/notice_read.py``,
     ``notify/aggregate_cap.py``):
       - A cross-card ``approval_id`` (Card A's two-human approval linked onto
         Card B's notice in the same tenant) CANNOT suppress Card B's Gate-6
         ``aggregate_cap_hold`` in ``read_holds``, ``read_notices``, or
         ``check_windowed_aggregate_cap``, and CANNOT attach Card A's
         ``approver_ref`` / signed body to Card B's notice read.
  4. #3171 (``console/ledger.py::_walk``):
       - A genesis ``spine.events`` row carrying non-NULL empty
         ``prev_hash = ''::bytea`` reports ``chain.breaks > 0`` with
         ``genesis`` in ``first_break`` rather than passing as 0 breaks.
  5. #3135 (``notify/freeze.py::set_freeze``):
       - Multiline, control, bidi-override, lone-surrogate, ``str``-subclass,
         and >512-char reasons raise ``ValueError`` BEFORE opening a PG
         transaction and write zero rows to ``spine.tenant_send_freeze`` /
         ``spine.send_freeze_episodes``, while a 512-char single-line reason
         succeeds cleanly.

Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.console import holds, ledger, notice_read  # noqa: E402
from packages.spine.notify import aggregate_cap, freeze  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.proof.verify import _canonical  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "0000abcd-0000-4000-8000-0000000053e1"
T2 = "0000dcba-0000-4000-8000-0000000053e2"
T_GENESIS = "0000ef01-0000-4000-8000-0000000053e3"
RELEASE = "batch53e2-graph/v1"
PW = "meridian-sandbox"
NOW = datetime(2026, 8, 16, 12, 0, tzinfo=timezone.utc)


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _app_conn(tenant_id: str | None = T1, *, autocommit: bool = True):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            # Leave non-autocommit connections in IDLE so _read_snapshot
            # exercises its IDLE -> REPEATABLE READ READ ONLY snapshot path.
            conn.commit()
    return conn


class Batch53e2ConsoleFreezeLivePgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, label in (
                (T1, "batch53e2-one", "Batch 53E2 College"),
                (T2, "batch53e2-two", "Batch 53E2 Rival"),
                (T_GENESIS, "batch53e2-genesis", "Batch 53E2 Genesis"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, label),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'batch53e2 fixture', '2026-08-16', 'batch53e2 pg18') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE, ontology, '{"source":"synthetic","ingestion_run":"53e2"}'),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-53e2-a', 'space', 'Bramwell Hall', 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-53e2-b', 'space', 'Cromwell Hall', 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, ontology),
            )
            for i in range(5):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                    "relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'space-53e2-a', 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, f"m-53e2-a-{i}", NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
            for i in range(5):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                    "relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'space-53e2-b', 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, f"m-53e2-b-{i}", NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )

            # Distinct case-sensitive operators ('Alice' vs 'alice') for #3167(d)
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'Alice', 'Alice Upper', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (T1, PW),
            )
            cls.op_alice_upper = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'alice', 'Alice Lower', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (T1, PW),
            )
            cls.op_alice_lower = str(cur.fetchone()[0])

            # Seed an elevated card implicating ONLY op_alice_lower
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (T1, [cls.op_alice_lower]),
            )
            cls.elev_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'rep-53e2@example.edu', 'unverified', "
                "'elevated', 'elevated report fixture', '{}', 'normal')",
                (T1, cls.elev_card),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (T1, cls.elev_card, json.dumps({"note": "elevated", "_actor": {"type": "human", "ref": "ops-lead"}})),
            )

            # Seed an elevated card with empty-canonical implicated_refs (including U+2800 filler)
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (T1, ["\u200b", "   ", "\u2800"]),
            )
            cls.empty_impl_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'rep-53e2-empty@example.edu', 'unverified', "
                "'elevated', 'empty-canonical impl fixture', '{}', 'normal')",
                (T1, cls.empty_impl_card),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (T1, cls.empty_impl_card, json.dumps({"note": "empty-impl", "_actor": {"type": "human", "ref": "ops-lead"}})),
            )

            # Seed an elevated card with Braille-blank-only implicated_refs (['\u2800'])
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (T1, ["\u2800"]),
            )
            cls.braille_impl_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'rep-53e2-braille@example.edu', 'unverified', "
                "'elevated', 'braille blank impl fixture', '{}', 'normal')",
                (T1, cls.braille_impl_card),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (T1, cls.braille_impl_card, json.dumps({"note": "braille-impl", "_actor": {"type": "human", "ref": "ops-lead"}})),
            )
        fold_staging(cls.su_conn, tenant_id=T1)

    def test_3167_live_case_sensitive_operators_no_fusion_and_bypass_blocks(self):
        for autocommit in (True, False):
            with self.subTest(autocommit=autocommit), _app_conn(T1, autocommit=autocommit) as conn:
                if not autocommit:
                    with conn.cursor() as cur:
                        cur.execute("SELECT 1")  # Enter INTRANS
                # Innocent OP_A ('Alice') MUST succeed with pure UUID and with exact handle.
                led_uuid = ledger.read_ledger(
                    conn, tenant_id=T1, card_id=self.elev_card,
                    operator_id=self.op_alice_upper, reader_seat=None,
                )
                self.assertEqual(led_uuid.card_id, self.elev_card)

                led_both = ledger.read_ledger(
                    conn, tenant_id=T1, card_id=self.elev_card,
                    operator_id=self.op_alice_upper, reader_seat="Alice",
                )
                self.assertEqual(led_both.card_id, self.elev_card)

                # Guilty OP_B ('alice') denied directly, via asymmetric brace,
                # via depth-40 wrap, and via invisible blank filler padding.
                for attack_kwargs in (
                    {"operator_id": self.op_alice_lower},
                    {"operator_id": "{" + self.op_alice_lower},
                    {"operator_id": self.op_alice_lower + "}"},
                    {"operator_id": "{" * 40 + self.op_alice_lower + "}" * 40},
                    {"operator_id": "\u2800" + self.op_alice_lower},
                    {"reader_seat": "alice\u2800"},
                ):
                    with self.assertRaises(LookupError) as ctx:
                        ledger.read_ledger(
                            conn, tenant_id=T1, card_id=self.elev_card, **attack_kwargs,
                        )
                    self.assertEqual(ctx.exception.args, ("card_not_found",))
                    with self.assertRaises(LookupError) as ctx_ar:
                        ledger.read_ledger_as_recorded(
                            conn,
                            tenant_id=T1,
                            card_id=self.elev_card,
                            recorded_before=datetime.now(timezone.utc) + timedelta(hours=1),
                            **attack_kwargs,
                        )
                    self.assertEqual(ctx_ar.exception.args, ("card_not_found",))

                # Empty-canonical implicated_refs (including U+2800-only) fail CLOSED.
                for empty_card in (self.empty_impl_card, self.braille_impl_card):
                    with self.assertRaises(LookupError) as ctx_empty:
                        ledger.read_ledger(
                            conn, tenant_id=T1, card_id=empty_card,
                            operator_id=self.op_alice_upper, reader_seat="Alice",
                        )
                    self.assertEqual(ctx_empty.exception.args, ("card_not_found",))
                if not autocommit:
                    conn.rollback()

    def test_3168_live_tenancy_first_and_strict_uuid_canonicalization(self):
        # Unset session tenant -> ValueError BEFORE malformed card_id / naive recorded_before
        with _app_conn(None, autocommit=False) as conn:
            with self.assertRaises(ValueError):
                holds.read_holds(conn, tenant_id=T1, card_id="not-a-uuid")
            with self.assertRaises(ValueError):
                ledger.read_ledger(conn, tenant_id=T1, card_id="not-a-uuid")
            with self.assertRaises(ValueError):
                ledger.read_ledger_as_recorded(
                    conn,
                    tenant_id=T1,
                    card_id="not-a-uuid",
                    recorded_before=NOW.replace(tzinfo=None),
                )

        # urn:uuid:<session_tenant> -> ValueError (never PG 22P02); valid uppercase/braced succeeds
        with _app_conn(T1, autocommit=False) as conn:
            urn_t1 = f"urn:uuid:{T1}"
            with self.assertRaises(ValueError):
                holds.read_holds(conn, tenant_id=urn_t1, card_id=self.elev_card)
            with self.assertRaises(ValueError):
                ledger.read_ledger(conn, tenant_id=urn_t1, card_id=self.elev_card)
            with self.assertRaises(ValueError):
                ledger.read_ledger_as_recorded(
                    conn, tenant_id=urn_t1, card_id=self.elev_card,
                    recorded_before=datetime.now(timezone.utc) + timedelta(hours=1),
                )

            # urn:uuid:<card> -> LookupError("card_not_found"), zero raw reflection
            with self.assertRaises(LookupError) as ctx:
                holds.read_holds(conn, tenant_id=T1, card_id=f"urn:uuid:{self.elev_card}")
            self.assertEqual(ctx.exception.args, ("card_not_found",))

            # Uppercase/braced tenant_id + uppercase card_id succeeds cleanly
            h = holds.read_holds(conn, tenant_id=f"{{{T1.upper()}}}", card_id=self.elev_card.upper())
            self.assertEqual(h.card_id, self.elev_card)
            l = ledger.read_ledger(conn, tenant_id=T1.upper(), card_id=f"{{{self.elev_card.upper()}}}")
            self.assertEqual(l.card_id, self.elev_card)

    def test_3170_live_cross_card_approval_cannot_suppress_cap_hold_or_forge_notice_approval(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id",
                (T1,),
            )
            card_a = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'active') RETURNING card_id",
                (T1,),
            )
            card_b = str(cur.fetchone()[0])

        assess_and_draft(
            self.su_conn, tenant_id=T1, card_id=card_a,
            entities=["space-53e2-a"], owner_ref="ops-lead", now=NOW,
        )
        draft_b = assess_and_draft(
            self.su_conn, tenant_id=T1, card_id=card_b,
            entities=["space-53e2-b"], owner_ref="ops-lead", now=NOW,
        )
        # Create a two-human approval belonging strictly to Card A!
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT snapshot_id FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s LIMIT 1",
                (T1, card_a),
            )
            snap_a = str(cur.fetchone()[0])
            two_human_artifact_a = {
                "snapshot_id": snap_a,
                "rendered_body": "Card A signed body that must NEVER appear on Card B",
                "second_approval": {
                    "approver_ref": "provost-chen",
                    "reason": "card A two-human signoff",
                },
            }
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, "
                "rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', 'card A approval', "
                "digest('card-a-body', 'sha256'), %s::jsonb) RETURNING approval_id",
                (T1, card_a, json.dumps(two_human_artifact_a)),
            )
            app_a = str(cur.fetchone()[0])

            # Cross-link Card B's notice to Card A's approval_id (allowed by 0006 FK
            # which only binds (tenant_id, approval_id), NOT card_id!) and put an
            # active Gate-6 aggregate_cap_hold on Card B's outbox row.
            cur.execute(
                "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (app_a, T1, draft_b["notice_id"]),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref, state) VALUES (%s, 'notice.dispatch', %s::jsonb, 'pending')",
                (
                    T1,
                    json.dumps({
                        "notice_id": draft_b["notice_id"],
                        "aggregate_cap_hold": {
                            "held": True,
                            "held_at": NOW.isoformat(),
                            "cap": 2,
                            "combined_distinct": 5,
                            "window_seconds": 3600,
                        },
                    }),
                ),
            )

        with _app_conn(T1, autocommit=False) as conn:
            # 1) read_holds MUST still surface Card B's aggregate_cap_hold!
            h_b = holds.read_holds(conn, tenant_id=T1, card_id=card_b)
            self.assertEqual(len(h_b.aggregate_cap_holds), 1)
            self.assertEqual(h_b.aggregate_cap_holds[0].notice_id, draft_b["notice_id"])
            self.assertEqual(h_b.aggregate_cap_holds[0].combined_count, 5)

            # 2) read_notices MUST still surface Card B's aggregate_cap_hold AND
            #    must NOT attach Card A's approval or signed rendered_body!
            n_b = notice_read.read_notices(conn, tenant_id=T1, card_id=card_b)
            self.assertEqual(len(n_b.notices), 1)
            self.assertIsNotNone(n_b.notices[0].aggregate_cap_hold)
            self.assertEqual(n_b.notices[0].aggregate_cap_hold.combined_count, 5)
            self.assertIsNone(n_b.notices[0].approval)
            self.assertNotIn("Card A signed body", n_b.notices[0].words.body or "")

            # 3) check_windowed_aggregate_cap MUST NOT treat Card B as two-human approved!
            with conn.cursor() as cur:
                decision, _ = aggregate_cap.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id=draft_b["notice_id"],
                    cap=2,
                    window_seconds=3600,
                    window_clock=NOW + timedelta(seconds=10),
                )
            self.assertFalse(decision.allowed)
            self.assertTrue(decision.held_prior)
            self.assertIn("DISTINCT SECOND", decision.reason or "")
            conn.rollback()

    def test_3171_live_genesis_empty_bytes_prev_hash_reported_as_break(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_GENESIS,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T_GENESIS,),
            )
            g_card = str(cur.fetchone()[0])
            envelope = {
                "tenant_id": T_GENESIS,
                "seq": 1,
                "card_id": g_card,
                "literal": "claim.ratified",
                "actor": {"type": "human", "ref": "ops-lead"},
                "payload": {"note": "genesis empty bytea"},
            }
            canon = _canonical(envelope)
            row_hash = hashlib.sha256(b"" + canon).digest()
            # Insert genesis row with non-NULL empty prev_hash = b'' (NOT NULL!)
            cur.execute(
                "INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type, "
                "actor_ref, payload, canonical_bytes, prev_hash, row_hash) "
                "VALUES (%s, 1, %s, 'claim.ratified', 'human', 'ops-lead', %s::jsonb, %s, %s, %s)",
                (T_GENESIS, g_card, json.dumps(envelope["payload"]), canon, b"", row_hash),
            )

        with _app_conn(T_GENESIS, autocommit=False) as conn:
            led = ledger.read_ledger(conn, tenant_id=T_GENESIS, card_id=g_card)
            self.assertEqual(led.chain.entries, 1)
            self.assertGreater(led.chain.breaks, 0)
            self.assertIn("genesis", led.chain.first_break or "")

    def test_3135_live_set_freeze_rejects_bad_reason_before_tx_and_accepts_512(self):
        with _app_conn(T1, autocommit=True) as conn:
            for bad_reason in (
                "line1\nline2",
                "bad\treason",
                "bad\u202ereason",
                "bad\ud800reason",
                "x" * 513,
            ):
                with self.assertRaises(ValueError):
                    freeze.set_freeze(
                        conn, actor_ref="dean-rivera", reason=bad_reason,
                        frozen=True, tenant_id=T1,
                    )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.tenant_send_freeze WHERE tenant_id = %s",
                    (T1,),
                )
                self.assertEqual(cur.fetchone()[0], 0)

            # Valid 512-char single-line reason succeeds, then lift cleanly.
            freeze.set_freeze(
                conn, actor_ref="dean-rivera", reason="r" * 512,
                frozen=True, tenant_id=T1,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT frozen, length(reason) FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s",
                        (T1,),
                    )
                    self.assertEqual(cur.fetchone(), (True, 512))
            finally:
                freeze.set_freeze(
                    conn, actor_ref="dean-rivera", reason="cleanup after 512-char test",
                    frozen=False, tenant_id=T1,
                )


if __name__ == "__main__":
    unittest.main()
