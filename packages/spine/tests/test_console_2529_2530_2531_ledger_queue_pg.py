"""Live PG18 integration witnesses for #2529, #2530, and #2531 under `spine_app`
+ FORCE-RLS.

Proves on a real PostgreSQL 18 instance:
  1. #2529: all non-whitespace Cc control chars and non-Cf Unicode
     Default_Ignorable_Code_Point bypasses (`\\u034f`, `\\ufe0f`, `\\u180b`,
     `\\u3164`, `\\x7f`, `\\x07`, UUIDs with `\\u034f`/`\\x07`, etc.) are
     blocked with `LookupError` by `read_ledger` and `read_ledger_as_recorded`
     under `spine_app` + FORCE-RLS.
  2. #2531: `INTRANS` `READ COMMITTED` connections (`autocommit=False` after
     `set_config('app.tenant_id', ...)`) execute W6-3 + `spine.events` in ONE
     single CTE SQL statement (single MVCC snapshot), closing the
     retro-elevation TOCTOU window; and `INERROR` / `UNKNOWN` connections fail
     closed with `RuntimeError`.
  3. #2530: `read_queue` rejects invalid `limit` and invalid `after` cursors
     (naive timestamp, bad UUID `card_id`, int4-overflow / bool `intake_rank`)
     before any SQL; and both `read_queue` and `read_evidence` execute
     `SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY`, which
     PG18 enforces as read-only (`ReadOnlySqlTransaction`).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import types
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import ledger, queue  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002531"
BASE_AT = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc)
PRE_BIRTH = BASE_AT - timedelta(hours=1)
AFTER_EVENT = BASE_AT + timedelta(hours=1)
PW = "meridian-sandbox"
INT4_MAX = 2**31 - 1
INT4_MIN = -(2**31)
INT8_MAX = 2**63 - 1


class _RecordingCursor:
    """Thin proxy around a real psycopg3 cursor that logs executed SQL and
    optionally fires a hook after matching statements."""

    def __init__(self, real_cur, parent: "_RecordingPGConn"):
        self._cur = real_cur
        self._parent = parent

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        return self._cur.__exit__(exc_type, exc, tb)

    @property
    def description(self):
        return self._cur.description

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self._parent.executed.append(norm)
        res = self._cur.execute(sql, params)
        if self._parent.after_execute is not None:
            self._parent.after_execute(norm)
        return res

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()


class _RecordingPGConn:
    """Thin proxy around a real psycopg3 PG18 connection."""

    def __init__(self, real_conn, *, after_execute=None):
        self._conn = real_conn
        self.after_execute = after_execute
        self.executed: list[str] = []

    @property
    def info(self):
        return self._conn.info

    def transaction(self):
        return self._conn.transaction()

    def cursor(self):
        return _RecordingCursor(self._conn.cursor(), self)


class ConsoleLedgerQueue2529_2530_2531LivePG18Test(unittest.TestCase):
    """Live PG18 integration witnesses under restricted `spine_app` + FORCE-RLS."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'console-2529-pg', 'Console 2529 College', true) "
            "ON CONFLICT DO NOTHING",
            (T1,),
        )
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.op_ids: dict[str, str] = {}
        for handle, display in (
            ("dean-rivera", "Dean Rivera"),
            ("ops-lead", "Operations Lead"),
            ("shield-inv-op", "Shield Invisible Operator"),
        ):
            row = cls.conn.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (T1, handle, display, PW),
            ).fetchone()
            cls.op_ids[handle] = str(row[0])

        cls.elevated_card = cls._seed_card(
            shield_level="elevated",
            implicated_refs=[
                "dean-rivera",
                "shield\u034f-inv\u3164-op\ufe0f",
            ],
        )

    @classmethod
    def _seed_card(
        cls,
        *,
        shield_level: str,
        implicated_refs: list[str] | None,
    ) -> str:
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        card_id = str(
            cls.conn.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, 'triaged', %s) RETURNING card_id",
                (T1, implicated_refs),
            ).fetchone()[0]
        )
        cls.conn.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "reporter_ref, verification_tier, shield_level, content_text, "
            "provenance, intake_priority) VALUES "
            "(%s, %s, 'member_web', 'reporter-2529@example.edu', 'unverified', "
            "%s, 'Fictional PG18 witness report', '{}', 'normal')",
            (T1, card_id, shield_level),
        )
        cls._append_event(
            card_id,
            "report.received",
            "human",
            "reporter-2529@example.edu",
            {"report_id": f"r-{card_id[:8]}", "implicated_scope_basis": "presumed"},
            BASE_AT,
        )
        return card_id

    @classmethod
    def _append_event(
        cls,
        card_id: str,
        literal: str,
        actor_type: str,
        actor_ref: str,
        payload: dict,
        recorded_at: datetime,
        *,
        conn=None,
    ) -> int:
        c = conn or cls.conn
        c.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        row = c.execute(
            "SELECT seq, row_hash FROM spine.events WHERE tenant_id = %s "
            "ORDER BY seq DESC LIMIT 1",
            (T1,),
        ).fetchone()
        seq, prev = (row[0] + 1, bytes(row[1])) if row else (1, b"")
        envelope = {
            "tenant_id": T1,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": actor_type, "ref": actor_ref},
            "payload": payload,
        }
        canonical = json.dumps(
            envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
        row_hash = hashlib.sha256(prev + canonical).digest()
        c.execute(
            "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
            "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
            "row_hash, recorded_at) VALUES "
            "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                T1,
                seq,
                card_id,
                literal,
                actor_type,
                actor_ref,
                json.dumps(payload),
                canonical,
                prev or None,
                row_hash,
                recorded_at,
            ),
        )
        return seq

    def test_2529_all_invisible_and_cc_bypasses_blocked_under_spine_app_force_rls(self):
        dean_id = self.op_ids["dean-rivera"]
        bypasses = [
            ("cgj_handle", {"reader_seat": "dean\u034f-rivera"}),
            ("vs16_handle", {"reader_seat": "dean-rivera\ufe0f"}),
            ("mongolian_fvs1_handle", {"reader_seat": "dean\u180b-rivera"}),
            ("hangul_filler_handle", {"reader_seat": "dean\u3164-rivera"}),
            ("del_cc_handle", {"reader_seat": "dean\x7f-rivera"}),
            ("bel_cc_handle", {"reader_seat": "dean\x07-rivera"}),
            ("khmer_aq_handle", {"reader_seat": "dean\u17b4-rivera"}),
            ("vs_supplement_handle", {"reader_seat": "dean\U000e0100-rivera"}),
            ("uuid_with_cgj", {"operator_id": f"{dean_id[:8]}\u034f{dean_id[8:]}"}),
            ("uuid_with_bel", {"operator_id": f"{dean_id[:8]}\x07{dean_id[8:]}"}),
            ("stored_invisible_handle", {"reader_seat": "shield-inv-op"}),
            ("stored_invisible_uuid", {"operator_id": self.op_ids["shield-inv-op"]}),
        ]
        with psycopg.connect(db_util.DSN, autocommit=True) as app_conn:
            app_conn.execute("SET ROLE spine_app")
            app_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for label, kwargs in bypasses:
                with self.subTest(case=label):
                    with self.assertRaises(LookupError):
                        ledger.read_ledger(
                            app_conn,
                            tenant_id=T1,
                            card_id=self.elevated_card,
                            **kwargs,
                        )
                    with self.assertRaises(LookupError):
                        ledger.read_ledger_as_recorded(
                            app_conn,
                            tenant_id=T1,
                            card_id=self.elevated_card,
                            recorded_before=PRE_BIRTH,
                            **kwargs,
                        )

            # Session GUC bypass attempt with CGJ + DEL is also blocked.
            app_conn.execute(
                "SELECT set_config('app.reader_seat', %s, false)",
                ("dean\u034f\x7f-rivera",),
            )
            try:
                with self.assertRaises(LookupError):
                    ledger.read_ledger(
                        app_conn, tenant_id=T1, card_id=self.elevated_card
                    )
            finally:
                app_conn.execute("SELECT set_config('app.reader_seat', '', false)")

            # Positive control: non-implicated operator reads cleanly.
            ok = ledger.read_ledger(
                app_conn,
                tenant_id=T1,
                card_id=self.elevated_card,
                reader_seat="ops-lead",
                operator_id=self.op_ids["ops-lead"],
            )
            self.assertEqual(len(ok.entries), 1)
            self.assertEqual(ok.chain.breaks, 0)

    def test_2531_intrans_read_committed_single_snapshot_closes_retro_elevation_toctou_and_fails_closed_on_inerror_unknown(self):
        # 1. Retro-elevation TOCTOU witness on a REAL INTRANS READ COMMITTED spine_app conn.
        race_card = self._seed_card(shield_level="default", implicated_refs=None)
        elevated_once = {"done": False, "post_seq": None}

        def commit_retro_elevation_on_second_conn(norm_sql: str):
            # If production code ever runs a separate spine.cards check before
            # a separate spine.events read, trigger retro-elevation + a new
            # sealed event right after the spine.cards query commits!
            if (
                not elevated_once["done"]
                and "FROM spine.cards" in norm_sql
                and "FROM spine.events" not in norm_sql
            ):
                elevated_once["done"] = True
                with psycopg.connect(db_util.DSN, autocommit=True) as writer:
                    writer.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    with writer.transaction():
                        writer.execute(
                            "UPDATE spine.cards SET implicated_refs = ARRAY['dean-rivera'] "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (T1, race_card),
                        )
                        writer.execute(
                            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                            "reporter_ref, verification_tier, shield_level, content_text, "
                            "provenance, intake_priority) VALUES "
                            "(%s, %s, 'member_web', 'reporter-2531@example.edu', 'unverified', "
                            "'elevated', 'Retro-elevated report', '{}', 'normal')",
                            (T1, race_card),
                        )
                        elevated_once["post_seq"] = self._append_event(
                            race_card,
                            "claim.ratified",
                            "human",
                            "ops-lead",
                            {"implicated_scope": ["dean-rivera"]},
                            BASE_AT + timedelta(minutes=5),
                            conn=writer,
                        )

        with psycopg.connect(db_util.DSN, autocommit=False) as intrans_conn:
            intrans_conn.execute("SET ROLE spine_app")
            intrans_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            self.assertEqual(
                intrans_conn.info.transaction_status,
                psycopg.pq.TransactionStatus.INTRANS,
            )
            self.assertEqual(
                intrans_conn.execute("SHOW transaction_isolation").fetchone()[0],
                "read committed",
            )
            proxy = _RecordingPGConn(
                intrans_conn, after_execute=commit_retro_elevation_on_second_conn
            )
            res = ledger.read_ledger(
                proxy,
                tenant_id=T1,
                card_id=race_card,
                reader_seat="dean-rivera",
            )
            # Single atomic CTE: no separate pre-events spine.cards statement existed,
            # so retro-elevation could NOT slip between W6-3 check and spine.events.
            table_queries = [
                q
                for q in proxy.executed
                if any(
                    tbl in q
                    for tbl in (
                        "FROM spine.cards",
                        "FROM spine.operators",
                        "FROM spine.events",
                    )
                )
            ]
            self.assertEqual(
                len(table_queries),
                1,
                f"INTRANS READ COMMITTED ran multiple table queries: {table_queries}",
            )
            self.assertFalse(
                elevated_once["done"],
                "split W6-3 / spine.events statements reopened retro-elevation TOCTOU",
            )
            self.assertEqual(len(res.entries), 1)
            intrans_conn.rollback()

        # 2. Implicated elevated card on INTRANS READ COMMITTED is blocked in 1 CTE.
        with psycopg.connect(db_util.DSN, autocommit=False) as intrans_conn:
            intrans_conn.execute("SET ROLE spine_app")
            intrans_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            proxy = _RecordingPGConn(intrans_conn)
            with self.assertRaises(LookupError):
                ledger.read_ledger(
                    proxy,
                    tenant_id=T1,
                    card_id=self.elevated_card,
                    reader_seat="dean\u034f-rivera",
                )
            with self.assertRaises(LookupError):
                ledger.read_ledger_as_recorded(
                    proxy,
                    tenant_id=T1,
                    card_id=self.elevated_card,
                    recorded_before=PRE_BIRTH,
                    operator_id=self.op_ids["dean-rivera"],
                )
            intrans_conn.rollback()

        # 3. INERROR fails closed with RuntimeError on real PG18.
        with psycopg.connect(db_util.DSN, autocommit=False) as err_conn:
            err_conn.execute("SET ROLE spine_app")
            err_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with self.assertRaises(psycopg.errors.DivisionByZero):
                err_conn.execute("SELECT 1 / 0")
            self.assertEqual(
                err_conn.info.transaction_status,
                psycopg.pq.TransactionStatus.INERROR,
            )
            with self.assertRaises(RuntimeError):
                ledger.read_ledger(
                    err_conn, tenant_id=T1, card_id=self.elevated_card
                )
            with self.assertRaises(RuntimeError):
                ledger.read_ledger_as_recorded(
                    err_conn,
                    tenant_id=T1,
                    card_id=self.elevated_card,
                    recorded_before=AFTER_EVENT,
                )
            err_conn.rollback()

        # 4. UNKNOWN (closed connection) fails closed with RuntimeError.
        closed_conn = psycopg.connect(db_util.DSN, autocommit=True)
        closed_conn.close()
        self.assertEqual(
            closed_conn.info.transaction_status,
            psycopg.pq.TransactionStatus.UNKNOWN,
        )
        with self.assertRaises(RuntimeError):
            ledger.read_ledger(
                closed_conn, tenant_id=T1, card_id=self.elevated_card
            )
        with self.assertRaises(RuntimeError):
            ledger.read_ledger_as_recorded(
                closed_conn,
                tenant_id=T1,
                card_id=self.elevated_card,
                recorded_before=AFTER_EVENT,
            )

    def test_2530_queue_validation_and_read_only_enforced_on_pg18(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as q_conn:
            proxy = _RecordingPGConn(q_conn)
            for bad_limit in (None, True, False, 0, -1, 1.5, INT8_MAX + 1):
                with self.subTest(bad_limit=bad_limit):
                    with self.assertRaises(ValueError):
                        queue.read_queue(proxy, tenant_id=T1, limit=bad_limit)
            bad_cursors = [
                types.SimpleNamespace(
                    intake_rank=1,
                    card_created_at=datetime(2026, 8, 15, 12, 0),
                    card_id=self.elevated_card,
                ),
                types.SimpleNamespace(
                    intake_rank=1,
                    card_created_at=BASE_AT,
                    card_id="not-a-uuid",
                ),
                types.SimpleNamespace(
                    intake_rank=INT4_MAX + 1,
                    card_created_at=BASE_AT,
                    card_id=self.elevated_card,
                ),
                types.SimpleNamespace(
                    intake_rank=INT4_MIN - 1,
                    card_created_at=BASE_AT,
                    card_id=self.elevated_card,
                ),
                types.SimpleNamespace(
                    intake_rank=True,
                    card_created_at=BASE_AT,
                    card_id=self.elevated_card,
                ),
            ]
            for bad_after in bad_cursors:
                with self.subTest(bad_after=bad_after):
                    with self.assertRaises(ValueError):
                        queue.read_queue(proxy, tenant_id=T1, after=bad_after)
            self.assertEqual(
                proxy.executed,
                [],
                "invalid limit/after must raise ValueError BEFORE any SQL",
            )

            # Valid read_queue (including INT8_MAX limit) and read_evidence run
            # REPEATABLE READ READ ONLY on real PG18.
            page = queue.read_queue(proxy, tenant_id=T1, limit=INT8_MAX)
            self.assertGreaterEqual(len(page.rows), 1)
            self.assertIn(
                "SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                proxy.executed,
            )

            ev_proxy = _RecordingPGConn(q_conn)
            queue.read_evidence(
                ev_proxy, tenant_id=T1, card_id=self.elevated_card
            )
            self.assertIn(
                "SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                ev_proxy.executed,
            )

            # Verify PostgreSQL 18 enforces READ ONLY on that exact statement.
            with q_conn.transaction():
                with q_conn.cursor() as cur:
                    cur.execute(
                        "SET LOCAL TRANSACTION ISOLATION LEVEL "
                        "REPEATABLE READ READ ONLY"
                    )
                    cur.execute("SHOW transaction_read_only")
                    self.assertEqual(cur.fetchone()[0], "on")
                    with self.assertRaises(psycopg.errors.ReadOnlySqlTransaction):
                        cur.execute(
                            "INSERT INTO spine.tenants "
                            "(tenant_id, slug, display_name, synthetic) "
                            "VALUES (%s, 'ro-probe', 'RO Probe', true)",
                            ("00000000-0000-4000-8000-000000009999",),
                        )


if __name__ == "__main__":
    unittest.main()
