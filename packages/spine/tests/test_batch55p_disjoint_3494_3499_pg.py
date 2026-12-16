"""Batch 55P-Disjoint live Docker PostgreSQL 18 witnesses (#3494, #3496).

Verifies against real PostgreSQL 18 with FORCE RLS and real transactions:
  - #3494 (`packages/spine/triage/release.py`):
      * Real two-connection `READ COMMITTED` race where `confirm_handoff()`'s
        initial `UPDATE` returns `rowcount == 0` on an `engaged` card, a
        concurrent `record_contact_attempt()` commits `contact_attempted`, and
        `confirm_handoff()` acquires `FOR UPDATE`, retries the CAS under lock,
        and seals `redirect.handoff_confirmed` cleanly (never raising
        `"the overlay is 'contact_attempted', not 'contact_attempted'"`).
      * Real closed and `INERROR` psycopg3 connections fail closed with
        `RuntimeError`.
  - #3496 (`packages/spine/triage/ratify.py`):
      * Real `spine.staging_quarantine` exclusion in `ratify()`'s `staged_count`
        subquery (both canonical and uppercase `staging_id` in `staging_row`,
        plus malformed non-UUID `staging_id` rows never raising PG `22P02`).
      * First ratification with a quarantined staging row seals `claim.ratified`
        (no `supersedes_seq`).
      * Subsequent ratification after fold with a quarantined staging row seals
        `claim.reratified` carrying exact `supersedes_seq == seq1` (not `None`).
      * Live unquarantined unfolded staging row still yields `supersedes_seq=None`.

Fictional data only (`example.edu`, `+120155501xx`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import unittest
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import dispose_not_campus, ratify  # noqa: E402
from packages.spine.triage.release import (  # noqa: E402
    confirm_handoff,
    record_contact_attempt,
)

# Isolated tenant dedicated to Batch 55P-Disjoint live PG18 witnesses.
T_55P_PG = "00000000-0000-4000-8000-00000055a101"
ACTOR = "dean-rivera"
REASON = "Fictional live PG18 verification note."


class Batch55pDisjointPgTest(unittest.TestCase):
    """Live PG18 witnesses for #3494 (triage/release.py) and #3496 (triage/ratify.py)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'batch55p-disjoint-campus', 'Batch 55P Disjoint Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T_55P_PG,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_55P_PG,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _new_card(self, *, base: str = "triage_review", overlay: str = "none") -> str:
        card_id = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, card_id, base, overlay) "
                "VALUES (%s, %s, %s, %s)",
                (T_55P_PG, card_id, base, overlay),
            )
        return card_id

    def _insert_quarantined_staging_ratification(
        self, card_id: str, literal: str, *, uppercase_id: bool = False
    ) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload, folded) "
                "VALUES (%s, %s, %s, %s, false) RETURNING staging_id",
                (
                    T_55P_PG,
                    card_id,
                    literal,
                    json.dumps({
                        "issue_class": "access.egress_blocked",
                        "entities": ["space-halvorsen-1"],
                        "urgency": "urgent",
                        "safety_adjacent": True,
                        "ratification_reason": "poisoned fictional row",
                    }),
                ),
            )
            staging_id = str(cur.fetchone()[0])
            recorded_sid = staging_id.upper() if uppercase_id else staging_id
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s)",
                (
                    T_55P_PG,
                    json.dumps({
                        "staging_id": recorded_sid,
                        "card_id": card_id,
                        "literal": literal,
                        "payload": {},
                    }),
                    "fictional quarantine test witness",
                ),
            )
        return staging_id

    # ── #3496: triage/ratify.py live PG18 ─────────────────────────────

    def test_3496_quarantined_staging_row_does_not_force_reratified_when_unsealed(self):
        card_id = self._new_card(base="triage_review")
        q_sid = self._insert_quarantined_staging_ratification(card_id, "claim.ratified")

        ratify(
            self.conn,
            tenant_id=T_55P_PG,
            card_id=card_id,
            issue_class="access.egress_blocked",
            entity_ref="space-halvorsen-1",
            urgency="urgent",
            safety_adjacent=True,
            actor_ref=ACTOR,
            reason=REASON,
        )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT staging_id::text, literal, payload "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY staging_seq",
                (T_55P_PG, card_id),
            )
            rows = cur.fetchall()
        live_rows = [(sid, lit, pl) for sid, lit, pl in rows if sid != q_sid]
        self.assertEqual(len(live_rows), 1)
        self.assertEqual(live_rows[0][1], "claim.ratified")
        self.assertNotIn("supersedes_seq", live_rows[0][2])

    def test_3496_quarantined_staging_row_preserves_supersedes_seq_and_tolerates_malformed_quarantine(self):
        card_id = self._new_card(base="triage_review")
        ratify(
            self.conn,
            tenant_id=T_55P_PG,
            card_id=card_id,
            issue_class="access.egress_blocked",
            entity_ref="space-halvorsen-1",
            urgency="urgent",
            safety_adjacent=True,
            actor_ref=ACTOR,
            reason="initial ratification",
        )
        fold_out = fold_staging(self.conn, tenant_id=T_55P_PG)
        self.assertGreaterEqual(fold_out["sealed"], 1)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT max(seq) FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'claim.ratified'",
                (T_55P_PG, card_id),
            )
            seq1 = cur.fetchone()[0]
            self.assertIsNotNone(seq1)
            # Also insert a quarantine row with malformed non-UUID staging_id to
            # verify the regex guard never raises PG 22P02.
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s)",
                (
                    T_55P_PG,
                    json.dumps({"staging_id": "{not-a-valid-uuid", "card_id": card_id}),
                    "malformed staging_id resilience witness",
                ),
            )

        q_sid = self._insert_quarantined_staging_ratification(
            card_id, "claim.reratified", uppercase_id=True
        )

        ratify(
            self.conn,
            tenant_id=T_55P_PG,
            card_id=card_id,
            issue_class="access.egress_blocked",
            entity_ref="space-halvorsen-2",
            urgency="critical",
            safety_adjacent=True,
            actor_ref=ACTOR,
            reason="second ratification after quarantined poison row",
        )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT staging_id::text, literal, payload "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND folded = false "
                "ORDER BY staging_seq",
                (T_55P_PG, card_id),
            )
            unfolded = [(sid, lit, pl) for sid, lit, pl in cur.fetchall() if sid != q_sid]
        self.assertEqual(len(unfolded), 1)
        self.assertEqual(unfolded[0][1], "claim.reratified")
        self.assertEqual(unfolded[0][2]["supersedes_seq"], seq1)

        # Control: a THIRD ratification while unfolded #2 is still live-unfolded
        # must still carry supersedes_seq = None.
        ratify(
            self.conn,
            tenant_id=T_55P_PG,
            card_id=card_id,
            issue_class="access.egress_blocked",
            entity_ref="space-halvorsen-3",
            urgency="elevated",
            safety_adjacent=True,
            actor_ref=ACTOR,
            reason="third ratification while second is still unfolded",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT staging_id::text, literal, payload "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND folded = false "
                "ORDER BY staging_seq",
                (T_55P_PG, card_id),
            )
            live_after = [(sid, lit, pl) for sid, lit, pl in cur.fetchall() if sid != q_sid]
        self.assertEqual(len(live_after), 2)
        self.assertEqual(live_after[1][1], "claim.reratified")
        self.assertIsNone(live_after[1][2]["supersedes_seq"])

    # ── #3494: triage/release.py live PG18 ────────────────────────────

    def test_3494_confirm_handoff_concurrent_contact_attempt_race_succeeds_cleanly(self):
        card_id = self._new_card(base="triage_review", overlay="engaged")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_sms', 'unverified', "
                "'Fictional channel fixture', '{}', 'tripwire_lexicon')",
                (T_55P_PG, card_id),
            )

        after_first_update = threading.Event()
        resume_confirm = threading.Event()
        outcome = {}

        class _PausedCursor:
            def __init__(self, real_cur):
                self._cur = real_cur
                self._paused_once = False

            def __enter__(self):
                self._cur.__enter__()
                return self

            def __exit__(self, *exc):
                return self._cur.__exit__(*exc)

            @property
            def rowcount(self):
                return self._cur.rowcount

            def fetchone(self):
                return self._cur.fetchone()

            def fetchall(self):
                return self._cur.fetchall()

            def execute(self, sql, params=None):
                res = self._cur.execute(sql, params)
                if (
                    not self._paused_once
                    and sql.startswith("UPDATE spine.cards SET overlay = 'handoff_confirmed'")
                    and self._cur.rowcount == 0
                ):
                    self._paused_once = True
                    after_first_update.set()
                    resume_confirm.wait(30)
                return res

        class _SeamConn:
            def __init__(self, real_conn):
                self._conn = real_conn

            @property
            def closed(self):
                return self._conn.closed

            @property
            def broken(self):
                return self._conn.broken

            @property
            def info(self):
                return self._conn.info

            def transaction(self):
                return self._conn.transaction()

            def cursor(self):
                return _PausedCursor(self._conn.cursor())

        conn_a = psycopg.connect(db_util.DSN, autocommit=True)
        conn_b = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn_a.close)
        self.addCleanup(conn_b.close)
        conn_a.execute("SELECT set_config('app.tenant_id', %s, false)", (T_55P_PG,))
        conn_b.execute("SELECT set_config('app.tenant_id', %s, false)", (T_55P_PG,))

        def _run_confirm():
            try:
                confirm_handoff(
                    _SeamConn(conn_a),
                    tenant_id=T_55P_PG,
                    card_id=card_id,
                    actor_ref=ACTOR,
                    reason="Fictional: dispatch confirmed emergency transfer.",
                )
                outcome["ok"] = True
            except Exception as exc:  # pragma: no cover - captured for assertion
                outcome["error"] = exc

        t = threading.Thread(target=_run_confirm)
        t.start()
        try:
            self.assertTrue(
                after_first_update.wait(15),
                "confirm_handoff never reached initial rowcount=0 UPDATE",
            )
            # Concurrent writer commits engaged -> contact_attempted
            record_contact_attempt(
                conn_b,
                tenant_id=T_55P_PG,
                card_id=card_id,
                actor_ref=ACTOR,
                reason="Fictional: called +12015550142 and reached responder.",
            )
        finally:
            resume_confirm.set()
            t.join(30)

        self.assertNotIn("error", outcome, f"confirm_handoff raised: {outcome.get('error')!r}")
        self.assertTrue(outcome.get("ok"))

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T_55P_PG, card_id),
            )
            self.assertEqual(cur.fetchone()[0], "handoff_confirmed")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'",
                (T_55P_PG, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 1)

    def test_3494_and_3496_real_closed_and_inerror_psycopg_connections_fail_closed(self):
        card_id = self._new_card(base="triage_review", overlay="contact_attempted")

        closed_conn = psycopg.connect(db_util.DSN, autocommit=True)
        closed_conn.close()
        with self.assertRaises(RuntimeError):
            confirm_handoff(
                closed_conn,
                tenant_id=T_55P_PG,
                card_id=card_id,
                actor_ref=ACTOR,
                reason=REASON,
            )
        with self.assertRaises(RuntimeError):
            ratify(
                closed_conn,
                tenant_id=T_55P_PG,
                card_id=card_id,
                issue_class="access.egress_blocked",
                entity_ref="space-halvorsen-1",
                urgency="urgent",
                safety_adjacent=False,
                actor_ref=ACTOR,
                reason=REASON,
            )
        with self.assertRaises(RuntimeError):
            dispose_not_campus(
                closed_conn,
                tenant_id=T_55P_PG,
                card_id=card_id,
                actor_ref=ACTOR,
                reason=REASON,
            )

        err_conn = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(err_conn.close)
        try:
            err_conn.execute("SELECT 1 / 0")
        except psycopg.errors.DivisionByZero:
            pass
        with self.assertRaises(RuntimeError):
            confirm_handoff(
                err_conn,
                tenant_id=T_55P_PG,
                card_id=card_id,
                actor_ref=ACTOR,
                reason=REASON,
            )
        with self.assertRaises(RuntimeError):
            ratify(
                err_conn,
                tenant_id=T_55P_PG,
                card_id=card_id,
                issue_class="access.egress_blocked",
                entity_ref="space-halvorsen-1",
                urgency="urgent",
                safety_adjacent=False,
                actor_ref=ACTOR,
                reason=REASON,
            )
        with self.assertRaises(RuntimeError):
            dispose_not_campus(
                err_conn,
                tenant_id=T_55P_PG,
                card_id=card_id,
                actor_ref=ACTOR,
                reason=REASON,
            )


if __name__ == "__main__":
    unittest.main()
