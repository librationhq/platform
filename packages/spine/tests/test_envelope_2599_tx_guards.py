"""Issue #2599 witness — `ensure_envelope()` INTRANS & READ COMMITTED guards.

`packages/spine/store/envelope.py::ensure_envelope()` documents *"Runs inside
the caller's transaction"* and acquires `_lock_slice()` (`pg_advisory_xact_lock`)
to serialize slice reads/mints against `shred_envelope()` (#2388).

Before this cure:
  - Calling `ensure_envelope()` on an `autocommit=True` `IDLE` connection
    executed `SELECT pg_advisory_xact_lock(...)` in its own auto-committed
    single-statement transaction and immediately released the advisory lock
    before `SELECT`/`INSERT` on `spine.dek_registry`, defeating #2388's
    serialization.
  - Calling `ensure_envelope()` under `REPEATABLE READ` or `SERIALIZABLE`
    read from a pre-lock snapshot and could return an already-shredded DEK/salt
    without raising `"refusing to resurrect"`.

Kill table — failure modes refused by this witness:
  1. Non-`INTRANS` connections (`IDLE`, `INERROR`, `UNKNOWN`, `ACTIVE`, closed
     connections, or objects missing `.info`/`.info.transaction_status`) are
     accepted instead of failing closed with `RuntimeError` BEFORE any SQL or
     advisory lock executes.
     -> Refused by `EnvelopeTxGuardsOfflineContract`
        (`test_refuses_non_intrans_closed_and_missing_info_before_any_sql`)
        and `EnvelopeTxGuardsLivePgWitness`
        (`test_live_pg_refuses_idle_inerror_and_closed_connections`).
  2. Non-`READ COMMITTED` isolation levels (`repeatable read`, `serializable`,
     `read uncommitted`, or missing/malformed `SHOW transaction_isolation`)
     bypass the guard, acquire `_lock_slice()`, or return a stale pre-shred DEK
     from a `REPEATABLE READ` snapshot.
     -> Refused by `EnvelopeTxGuardsOfflineContract`
        (`test_refuses_non_read_committed_isolation_before_advisory_lock`)
        and `EnvelopeTxGuardsLivePgWitness`
        (`test_live_pg_refuses_repeatable_read_and_serializable_before_lock_and_blocks_stale_resurrection`).
  3. Lawful `INTRANS` + `READ COMMITTED` callers (including psycopg3's
     `with conn.transaction():` on `autocommit=True` connections) are broken,
     acquire `_lock_slice()` before checking `SHOW transaction_isolation`, or
     release the slice advisory lock before transaction commit.
     -> Refused by `EnvelopeTxGuardsOfflineContract`
        (`test_intrans_read_committed_checks_isolation_before_lock_and_preserves_shred_refusal`)
        and `EnvelopeTxGuardsLivePgWitness`
        (`test_live_pg_intrans_read_committed_holds_advisory_lock_until_commit_and_enforces_shred_refusal`).

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import types
import unittest
import uuid
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.store.envelope import (  # noqa: E402
    _lock_slice,
    ensure_envelope,
    shred_envelope,
)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
FIXED_NOW = datetime(2026, 12, 14, 4, 0, 0, tzinfo=timezone.utc)
PERSON_A = "m.okafor@example.edu"
PERSON_B = "r.castillo@example.edu"


def _norm_sql(sql: str) -> str:
    return " ".join(sql.split()).strip().lower()


class _TraceCursor:
    def __init__(self, conn: _TraceConn):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        low = _norm_sql(sql)
        self._conn.executed.append((low, tuple(params)))
        if low == "show transaction_isolation":
            self._rows = list(self._conn.isolation_rows)
            return
        if "pg_advisory_xact_lock(" in low:
            self._rows = [(None,)]
            return
        if low.startswith("select dek_id, wrapped_dek, shredded_at from spine.dek_registry"):
            self._rows = list(self._conn.lookup_rows)
            return
        if low.startswith("insert into spine.dek_registry"):
            self._conn.inserted.append(tuple(params))
            self._rows = [(self._conn.minted_dek_id,)]
            return
        raise AssertionError(f"unexpected SQL in ensure_envelope trace: {low}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _TraceConn:
    def __init__(
        self,
        *,
        tx_status=TransactionStatus.INTRANS,
        closed: bool = False,
        autocommit: bool = True,
        isolation_rows: list[tuple] | None = None,
        lookup_rows: list[tuple] | None = None,
        with_info: bool = True,
    ):
        self.closed = closed
        self.autocommit = autocommit
        if with_info:
            self.info = types.SimpleNamespace(transaction_status=tx_status)
        self.isolation_rows = (
            [("read committed",)] if isolation_rows is None else list(isolation_rows)
        )
        self.lookup_rows = [] if lookup_rows is None else list(lookup_rows)
        self.minted_dek_id = str(uuid.uuid4())
        self.executed: list[tuple[str, tuple]] = []
        self.inserted: list[tuple] = []

    def cursor(self):
        return _TraceCursor(self)


class EnvelopeTxGuardsOfflineContract(unittest.TestCase):
    """Zero-DB unit tests proving fail-closed INTRANS & READ COMMITTED checks."""

    def test_refuses_non_intrans_closed_and_missing_info_before_any_sql(self):
        card_id = str(uuid.uuid4())
        cases = [
            ("idle_autocommit_true", _TraceConn(tx_status=TransactionStatus.IDLE, autocommit=True)),
            ("idle_autocommit_false", _TraceConn(tx_status=TransactionStatus.IDLE, autocommit=False)),
            ("inerror", _TraceConn(tx_status=TransactionStatus.INERROR)),
            ("unknown", _TraceConn(tx_status=TransactionStatus.UNKNOWN)),
            ("active", _TraceConn(tx_status=TransactionStatus.ACTIVE)),
            ("closed_despite_intrans", _TraceConn(tx_status=TransactionStatus.INTRANS, closed=True)),
            ("missing_info_attr", _TraceConn(with_info=False)),
            ("info_is_none", types.SimpleNamespace(info=None, closed=False, cursor=lambda: _TraceCursor(_TraceConn()))),
            ("tx_status_is_none", _TraceConn(tx_status=None)),
            ("tx_status_string_spoof", _TraceConn(tx_status="INTRANS")),
            ("tx_status_raw_int_spoof", _TraceConn(tx_status=2)),
        ]
        for label, conn in cases:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError) as caught:
                    ensure_envelope(
                        conn,
                        tenant_id=T1,
                        person_ref=PERSON_A,
                        data_class="report_content",
                        card_id=card_id,
                    )
                self.assertIn("transaction", str(caught.exception).lower())
                if isinstance(conn, _TraceConn):
                    self.assertEqual(
                        conn.executed,
                        [],
                        f"{label}: ensure_envelope executed SQL before refusing non-INTRANS conn",
                    )
                    self.assertEqual(conn.inserted, [])

    def test_refuses_non_read_committed_isolation_before_advisory_lock(self):
        card_id = str(uuid.uuid4())
        cases = [
            ("repeatable_read", [("repeatable read",)]),
            ("repeatable_read_upper", [("REPEATABLE READ",)]),
            ("serializable", [("serializable",)]),
            ("read_uncommitted", [("read uncommitted",)]),
            ("empty_string", [("",)]),
            ("none_value", [(None,)]),
            ("no_row", []),
            ("non_string_value", [(123,)]),
        ]
        for label, iso_rows in cases:
            with self.subTest(isolation=label):
                conn = _TraceConn(
                    tx_status=TransactionStatus.INTRANS,
                    isolation_rows=iso_rows,
                )
                with self.assertRaises(RuntimeError) as caught:
                    ensure_envelope(
                        conn,
                        tenant_id=T1,
                        person_ref=PERSON_A,
                        data_class="report_content",
                        card_id=card_id,
                    )
                self.assertIn("read committed", str(caught.exception).lower())
                self.assertEqual(
                    [sql for sql, _ in conn.executed],
                    ["show transaction_isolation"],
                    f"{label}: must stop immediately after SHOW transaction_isolation "
                    "and NEVER acquire pg_advisory_xact_lock or touch spine.dek_registry",
                )
                self.assertEqual(conn.inserted, [])

    def test_intrans_read_committed_checks_isolation_before_lock_and_preserves_shred_refusal(
        self,
    ):
        card_id = str(uuid.uuid4())

        # 1. Fresh mint on INTRANS + READ COMMITTED (including psycopg3's
        #    autocommit=True inside `with conn.transaction():`).
        conn_mint = _TraceConn(
            tx_status=TransactionStatus.INTRANS,
            autocommit=True,
            isolation_rows=[("read committed",)],
        )
        dek_id, salt = ensure_envelope(
            conn_mint,
            tenant_id=T1,
            person_ref=PERSON_A,
            data_class="report_content",
            card_id=card_id,
        )
        self.assertEqual(dek_id, conn_mint.minted_dek_id)
        self.assertEqual(len(salt), 32)
        sqls = [sql for sql, _ in conn_mint.executed]
        self.assertEqual(sqls[0], "show transaction_isolation")
        self.assertIn("pg_advisory_xact_lock(", sqls[1])
        self.assertTrue(
            sqls[2].startswith("select dek_id, wrapped_dek, shredded_at from spine.dek_registry")
        )
        self.assertTrue(sqls[3].startswith("insert into spine.dek_registry"))

        # 2. Existing live envelope returns stored (dek_id, salt) without INSERT.
        live_dek = str(uuid.uuid4())
        live_salt = b"\x42" * 32
        conn_reuse = _TraceConn(
            tx_status=TransactionStatus.INTRANS,
            autocommit=False,
            isolation_rows=[("read committed",)],
            lookup_rows=[(live_dek, live_salt, None)],
        )
        got_dek, got_salt = ensure_envelope(
            conn_reuse,
            tenant_id=T1,
            person_ref=PERSON_A,
            data_class="report_content",
            card_id=card_id,
        )
        self.assertEqual(got_dek, live_dek)
        self.assertEqual(got_salt, live_salt)
        self.assertEqual(conn_reuse.inserted, [])

        # 3. Shredded envelope still raises domain ValueError (NOT RuntimeError).
        shred_dek = str(uuid.uuid4())
        conn_shred = _TraceConn(
            tx_status=TransactionStatus.INTRANS,
            isolation_rows=[("read committed",)],
            lookup_rows=[(shred_dek, b"", FIXED_NOW)],
        )
        with self.assertRaises(ValueError) as caught:
            ensure_envelope(
                conn_shred,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_id,
            )
        self.assertIn("already shredded", str(caught.exception))
        self.assertEqual(conn_shred.inserted, [])


class EnvelopeTxGuardsLivePgWitness(unittest.TestCase):
    """Live PostgreSQL 18 witness under `spine_app` + FORCE-RLS."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        cls.conn = psycopg.connect(cls.dsn, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
            assert who == ("spine_app", False, False), f"expected spine_app, got {who}"
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _open_conn(self, *, autocommit: bool) -> psycopg.Connection:
        c = psycopg.connect(self.dsn, autocommit=autocommit)
        self.addCleanup(lambda: None if c.closed else c.close())
        if autocommit:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return c

    def _new_card(self) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, overlay) "
                "VALUES (%s, 'none') RETURNING card_id",
                (T1,),
            )
            return str(cur.fetchone()[0])

    def _dek_count(self, card_id: str) -> int:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                (T1, card_id),
            )
            return int(cur.fetchone()[0])

    def test_live_pg_refuses_idle_inerror_and_closed_connections(self):
        # 1. Default autocommit=True IDLE connection is refused before any write.
        card_idle_auto = self._new_card()
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)
        with self.assertRaises(RuntimeError):
            ensure_envelope(
                self.conn,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_idle_auto,
            )
        self.assertEqual(self.conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._dek_count(card_idle_auto), 0)

        # 2. autocommit=False IDLE connection (no BEGIN yet) is refused AND stays
        #    IDLE (proves SHOW transaction_isolation did NOT run before INTRANS check).
        card_idle_manual = self._new_card()
        conn_manual = self._open_conn(autocommit=False)
        self.assertEqual(conn_manual.info.transaction_status, TransactionStatus.IDLE)
        with self.assertRaises(RuntimeError):
            ensure_envelope(
                conn_manual,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_idle_manual,
            )
        self.assertEqual(
            conn_manual.info.transaction_status,
            TransactionStatus.IDLE,
            "ensure_envelope must check INTRANS before issuing SHOW transaction_isolation",
        )
        self.assertEqual(self._dek_count(card_idle_manual), 0)

        # 3. INERROR (aborted transaction) is refused cleanly.
        card_inerror = self._new_card()
        with conn_manual.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
            with self.assertRaises(psycopg.errors.DivisionByZero):
                cur.execute("SELECT 1 / 0")
        self.assertEqual(conn_manual.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            ensure_envelope(
                conn_manual,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_inerror,
            )
        conn_manual.rollback()
        self.assertEqual(self._dek_count(card_inerror), 0)

        # 4. UNKNOWN (closed connection) is refused cleanly.
        card_closed = self._new_card()
        conn_closed = self._open_conn(autocommit=True)
        conn_closed.close()
        self.assertEqual(conn_closed.info.transaction_status, TransactionStatus.UNKNOWN)
        with self.assertRaises(RuntimeError):
            ensure_envelope(
                conn_closed,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_closed,
            )
        self.assertEqual(self._dek_count(card_closed), 0)

    def test_live_pg_refuses_repeatable_read_and_serializable_before_lock_and_blocks_stale_resurrection(
        self,
    ):
        # Part A: Prove REPEATABLE READ and SERIALIZABLE fail BEFORE `_lock_slice()`
        # by holding the exact slice advisory lock on conn_holder concurrently.
        # If ensure_envelope called _lock_slice() first, lock_timeout would raise
        # LockNotAvailable instead of RuntimeError.
        card_iso = self._new_card()
        conn_holder = self._open_conn(autocommit=True)
        conn_caller = self._open_conn(autocommit=True)

        with conn_holder.transaction():
            with conn_holder.cursor() as hcur:
                _lock_slice(
                    hcur,
                    tenant_id=T1,
                    person_ref=PERSON_A,
                    card_id=card_iso,
                )

            for iso_level in ("REPEATABLE READ", "SERIALIZABLE"):
                with self.subTest(tx_isolation=iso_level):
                    with conn_caller.transaction():
                        with conn_caller.cursor() as ccur:
                            ccur.execute(f"SET TRANSACTION ISOLATION LEVEL {iso_level}")
                            ccur.execute("SET LOCAL lock_timeout = '150ms'")
                        with self.assertRaises(RuntimeError) as caught:
                            ensure_envelope(
                                conn_caller,
                                tenant_id=T1,
                                person_ref=PERSON_A,
                                data_class="report_content",
                                card_id=card_iso,
                            )
                        self.assertIn("read committed", str(caught.exception).lower())
        self.assertEqual(self._dek_count(card_iso), 0)

        # Part B: Session-level `default_transaction_isolation = 'repeatable read'`
        # + stale pre-shred snapshot resurrection hazard (#2599).
        card_rr = self._new_card()
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s::uuid, 'member_web', %s, 'authenticated_member', "
                    "%s, %s, 'normal')",
                    (
                        T1,
                        card_rr,
                        PERSON_B,
                        "Fictional stairwell lighting report.",
                        json.dumps({"source": "member_web", "chain": "direct"}),
                    ),
                )
            dek_id, _salt = ensure_envelope(
                self.conn,
                tenant_id=T1,
                person_ref=PERSON_B,
                data_class="report_content",
                card_id=card_rr,
            )

        conn_rr = self._open_conn(autocommit=True)
        conn_shred = self._open_conn(autocommit=True)
        with conn_rr.cursor() as cur:
            cur.execute("SET default_transaction_isolation = 'repeatable read'")

        with conn_rr.transaction():
            # Establish the REPEATABLE READ snapshot BEFORE the shred commits.
            with conn_rr.cursor() as cur:
                cur.execute(
                    "SELECT shredded_at FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND dek_id = %s::uuid",
                    (T1, dek_id),
                )
                self.assertEqual(cur.fetchone(), (None,))

            # Commit erasure on a separate connection while conn_rr holds its snapshot.
            shred_envelope(conn_shred, tenant_id=T1, dek_id=dek_id)

            # Without the READ COMMITTED guard, conn_rr would read its stale
            # pre-shred snapshot and return the dead DEK/salt instead of refusing.
            with self.assertRaises(RuntimeError) as caught:
                ensure_envelope(
                    conn_rr,
                    tenant_id=T1,
                    person_ref=PERSON_B,
                    data_class="report_content",
                    card_id=card_rr,
                )
            self.assertIn("read committed", str(caught.exception).lower())

    def test_live_pg_intrans_read_committed_holds_advisory_lock_until_commit_and_enforces_shred_refusal(
        self,
    ):
        card_id = self._new_card()
        conn_writer = self._open_conn(autocommit=True)
        conn_shred = self._open_conn(autocommit=True)

        # Seed a live report + envelope first so shred_envelope has a slice to target.
        with conn_writer.transaction():
            with conn_writer.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s::uuid, 'member_web', %s, 'authenticated_member', "
                    "%s, %s, 'normal')",
                    (
                        T1,
                        card_id,
                        PERSON_A,
                        "Fictional hallway door report.",
                        json.dumps({"source": "member_web", "chain": "direct"}),
                    ),
                )
            rep_dek, rep_salt = ensure_envelope(
                conn_writer,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_id,
            )
            self.assertEqual(len(rep_salt), 32)
            # Confirm the transaction-scoped advisory lock is HELD inside this
            # transaction (not released early as on autocommit=True IDLE).
            with conn_writer.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM pg_locks "
                    "WHERE pid = pg_backend_pid() AND locktype = 'advisory' AND granted"
                )
                self.assertGreaterEqual(int(cur.fetchone()[0]), 1)

        # Prove concurrent shred_envelope blocks while an INTRANS READ COMMITTED
        # caller holds ensure_envelope's slice advisory lock, then completes cleanly
        # once the caller commits.
        shred_started = threading.Event()
        shred_done = threading.Event()
        shred_err: list[BaseException] = []

        def run_shred():
            shred_started.set()
            try:
                shred_envelope(conn_shred, tenant_id=T1, dek_id=rep_dek)
            except BaseException as exc:  # noqa: BLE001
                shred_err.append(exc)
            finally:
                shred_done.set()

        t = threading.Thread(target=run_shred, daemon=True)
        with conn_writer.transaction():
            got_dek, got_salt = ensure_envelope(
                conn_writer,
                tenant_id=T1,
                person_ref=PERSON_A,
                data_class="report_content",
                card_id=card_id,
            )
            self.assertEqual((got_dek, got_salt), (rep_dek, rep_salt))
            t.start()
            shred_started.wait(timeout=5.0)
            self.assertFalse(
                shred_done.wait(timeout=0.35),
                "shred_envelope did not block on ensure_envelope's advisory lock",
            )
        t.join(timeout=10.0)
        self.assertTrue(shred_done.is_set(), "shred_envelope did not finish after commit")
        self.assertEqual(shred_err, [], f"unexpected shred_envelope error: {shred_err!r}")

        # After commit + shred, a lawful INTRANS READ COMMITTED ensure_envelope
        # refuses resurrection with ValueError.
        with conn_writer.transaction():
            with self.assertRaises(ValueError) as caught:
                ensure_envelope(
                    conn_writer,
                    tenant_id=T1,
                    person_ref=PERSON_A,
                    data_class="report_content",
                    card_id=card_id,
                )
            self.assertIn("already shredded", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
