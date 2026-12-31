"""Zero-DB offline red-first witnesses for #2529, #2530, and #2531.

Covers three related live-main [P1] console reader issues:
  - #2529 (`console/ledger.py::_canonical_seat_ref`): strip all Unicode C*
    (Cc, Cf, Cs, Co, Cn), Z* (Zs, Zl, Zp), and non-Cf Default_Ignorable_Code_Point
    ranges BEFORE and AFTER NFKC so control chars and non-Cf invisibles never
    bypass W6-3 existence-scoping in `read_ledger` / `read_ledger_as_recorded`.
  - #2531 (`console/ledger.py::_read_snapshot`): fail closed (`RuntimeError`)
    on `INERROR` / `UNKNOWN` / `ACTIVE` / missing transaction status, and fold
    W6-3 + `spine.events` into ONE atomic CTE SQL statement on `INTRANS`
    connections so even `READ COMMITTED` callers share ONE MVCC snapshot.
  - #2530 (`console/queue.py::read_queue`, `read_evidence`): strict integer
    `limit` bounds (`1 <= limit <= 2**63 - 1`), strict `after` cursor checks
    (timezone-aware `card_created_at`, valid UUID `card_id`, signed 32-bit int
    `intake_rank`) before any SQL, and `READ ONLY` on both `SET LOCAL
    TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY` statements.
"""
from __future__ import annotations

import ast
import hashlib
import inspect
import pathlib
import sys
import types
import unicodedata
import unittest
import uuid
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone, tzinfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import ledger, queue  # noqa: E402
from packages.spine.proof.verify import _canonical  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002529"
CARD_ELEV = "00000000-0000-4000-8000-00000000c101"
CARD_OTHER = "00000000-0000-4000-8000-00000000c102"
OP_DEAN_ID = "00000000-0000-4000-8000-00000000d101"
OP_OPS_ID = "00000000-0000-4000-8000-00000000d102"
BASE_AT = datetime(2026, 8, 12, 10, 0, tzinfo=timezone.utc)
PRE_BIRTH = BASE_AT - timedelta(hours=1)
AFTER_EVENT = BASE_AT + timedelta(hours=1)
INT4_MIN = -(2**31)
INT4_MAX = 2**31 - 1
INT8_MAX = 2**63 - 1


class _NullOffsetTz(tzinfo):
    """A tzinfo subclass whose utcoffset() returns None (invalid aware dt)."""

    def utcoffset(self, dt):
        return None

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "NULL"


def _make_sealed_row(
    *,
    tenant_id: str,
    seq: int,
    card_id: str,
    literal: str,
    actor_type: str,
    actor_ref: str,
    payload: dict,
    prev_hash: bytes,
    recorded_at: datetime,
    observed_at: datetime,
) -> tuple[dict, bytes]:
    envelope = {
        "tenant_id": tenant_id,
        "seq": seq,
        "card_id": card_id,
        "literal": literal,
        "actor": {"type": actor_type, "ref": actor_ref},
        "payload": payload,
    }
    canonical = _canonical(envelope)
    row_hash = hashlib.sha256(prev_hash + canonical).digest()
    row = {
        "observed_at": observed_at,
        "event_id": uuid.UUID(f"00000000-0000-4000-8000-{seq:012x}"),
        "tenant_id": uuid.UUID(tenant_id),
        "seq": seq,
        "card_id": uuid.UUID(card_id),
        "literal": literal,
        "actor_type": actor_type,
        "actor_ref": actor_ref,
        "payload": payload,
        "canonical_bytes": canonical,
        "prev_hash": prev_hash if prev_hash else None,
        "row_hash": row_hash,
        "recorded_at": recorded_at,
    }
    return row, row_hash


def _sample_events() -> list[dict]:
    r1, h1 = _make_sealed_row(
        tenant_id=T1,
        seq=1,
        card_id=CARD_ELEV,
        literal="report.received",
        actor_type="human",
        actor_ref="reporter-2529@example.edu",
        payload={"report_id": "r-2529", "implicated_scope_basis": "presumed"},
        prev_hash=b"",
        recorded_at=BASE_AT,
        observed_at=AFTER_EVENT,
    )
    r2, _h2 = _make_sealed_row(
        tenant_id=T1,
        seq=2,
        card_id=CARD_ELEV,
        literal="claim.ratified",
        actor_type="human",
        actor_ref="ops-lead",
        payload={"implicated_scope": ["dean-rivera"]},
        prev_hash=h1,
        recorded_at=BASE_AT + timedelta(minutes=5),
        observed_at=AFTER_EVENT,
    )
    return [r1, r2]


class _FakeInfo:
    def __init__(self, status):
        self.transaction_status = status


class _FakeCol:
    def __init__(self, name: str):
        self.name = name


class _LedgerFakeCursor:
    """Offline cursor stub that tracks exact statements and simulates both
    IDLE multi-query REPEATABLE READ snapshots and INTRANS single-CTE snapshots."""

    def __init__(self, conn: "_LedgerFakeConn"):
        self._conn = conn
        self.description = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        if norm.startswith("SET TRANSACTION ISOLATION LEVEL"):
            self._conn.isolation_statements.append(norm)
            self.description = []
            self._rows = []
            return
        if "spine.current_tenant()" in norm:
            self.description = [_FakeCol("current_tenant")]
            self._rows = [(self._conn.session_tenant,)]
            return
        if self._conn.force_empty_cte and norm.startswith("WITH ") and "FROM spine.events" in norm:
            self.description = [_FakeCol("row_kind")]
            self._rows = []
            return
        if norm.startswith("WITH ") and "FROM spine.events" in norm:
            self._conn.table_statements += 1
            self._conn.cte_statements += 1
            tid = str(params["t"])
            cid = str(params["card_id"])
            g = self._conn.gucs
            reader_gucs = [
                g.get("app.reader_seat"),
                g.get("app.operator_ref"),
                g.get("app.reader_operator_id"),
                g.get("app.operator_id"),
            ]
            card = self._conn.cards.get((tid, cid))
            implicated_refs = (
                list(card["implicated_refs"])
                if card is not None and card["elevated"] and card["implicated_refs"]
                else None
            )
            operators = (
                [
                    [op_id, handle]
                    for op_tid, op_id, handle in self._conn.operators
                    if op_tid == tid
                ]
                if implicated_refs
                else []
            )
            cols = [
                "row_kind",
                "reader_gucs",
                "implicated_refs",
                "operators",
                "observed_at",
                "event_id",
                "tenant_id",
                "seq",
                "card_id",
                "literal",
                "actor_type",
                "actor_ref",
                "payload",
                "canonical_bytes",
                "prev_hash",
                "row_hash",
                "recorded_at",
            ]
            self.description = [_FakeCol(c) for c in cols]
            out = [
                (
                    0,
                    reader_gucs,
                    implicated_refs,
                    operators,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                )
            ]
            for ev in self._conn.events:
                if str(ev["tenant_id"]) != tid:
                    continue
                out.append(
                    (
                        1,
                        None,
                        None,
                        None,
                        ev["observed_at"],
                        ev["event_id"],
                        ev["tenant_id"],
                        ev["seq"],
                        ev["card_id"],
                        ev["literal"],
                        ev["actor_type"],
                        ev["actor_ref"],
                        ev["payload"],
                        ev["canonical_bytes"],
                        ev["prev_hash"],
                        ev["row_hash"],
                        ev["recorded_at"],
                    )
                )
            self._rows = out
            return
        if "current_setting('app.reader_seat'" in norm:
            g = self._conn.gucs
            self.description = [
                _FakeCol("r1"), _FakeCol("r2"), _FakeCol("r3"), _FakeCol("r4")]
            self._rows = [(
                g.get("app.reader_seat"),
                g.get("app.operator_ref"),
                g.get("app.reader_operator_id"),
                g.get("app.operator_id"),
            )]
            return
        if "FROM spine.cards" in norm and "implicated_refs" in norm:
            self._conn.table_statements += 1
            self.description = [_FakeCol("implicated_refs")]
            cid = str(params["card_id"])
            tid = str(params["t"])
            card = self._conn.cards.get((tid, cid))
            if card is not None and card["elevated"] and card["implicated_refs"]:
                self._rows = [(list(card["implicated_refs"]),)]
            else:
                self._rows = [] if card is None else [(None,)]
            return
        if "FROM spine.operators" in norm:
            self._conn.table_statements += 1
            self.description = [_FakeCol("operator_id"), _FakeCol("handle")]
            tid = str(params["t"])
            self._rows = [
                (uuid.UUID(op_id), handle)
                for op_tid, op_id, handle in self._conn.operators
                if op_tid == tid
            ]
            return
        if "FROM spine.events" in norm:
            self._conn.table_statements += 1
            tid = str(params["t"])
            rows = [r for r in self._conn.events if str(r["tenant_id"]) == tid
                    and not norm.endswith("seq IS NULL")]
            if "statement_timestamp() AS observed_at" in norm:
                cols = [
                    "observed_at", "event_id", "tenant_id", "seq", "card_id",
                    "literal", "actor_type", "actor_ref", "payload",
                    "canonical_bytes", "prev_hash", "row_hash", "recorded_at",
                ]
            else:
                cols = [
                    "event_id", "tenant_id", "seq", "card_id", "literal",
                    "actor_type", "actor_ref", "payload", "canonical_bytes",
                    "prev_hash", "row_hash", "recorded_at",
                ]
            self.description = [_FakeCol(c) for c in cols]
            self._rows = [tuple(r[c] for c in cols) for r in rows]
            return
        raise AssertionError(f"Unexpected SQL in ledger stub: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _LedgerFakeConn:
    def __init__(
        self,
        *,
        implicated_refs=None,
        gucs: dict[str, str | None] | None = None,
        tx_status=psycopg.pq.TransactionStatus.IDLE,
        force_empty_cte: bool = False,
    ):
        self.session_tenant = T1
        self.cards = {
            (T1, CARD_ELEV): {
                "elevated": True,
                "implicated_refs": (
                    ["dean-rivera"] if implicated_refs is None else implicated_refs
                ),
            },
        }
        self.operators = [
            (T1, OP_DEAN_ID, "dean-rivera"),
            (T1, OP_OPS_ID, "ops-lead"),
        ]
        self.events = _sample_events()
        self.gucs = gucs or {}
        self.info = _FakeInfo(tx_status)
        self.force_empty_cte = force_empty_cte
        self.executed: list[tuple[str, object]] = []
        self.isolation_statements: list[str] = []
        self.transactions_opened = 0
        self.table_statements = 0
        self.cte_statements = 0

    @contextmanager
    def transaction(self):
        self.transactions_opened += 1
        prev = self.info.transaction_status
        self.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.info.transaction_status = prev

    def cursor(self):
        return _LedgerFakeCursor(self)


class _QueueFakeCursor:
    def __init__(self, conn: "_QueueFakeConn"):
        self._conn = conn
        self.description = []
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        norm = " ".join(sql.split())
        self._conn.executed.append((norm, params))
        if norm.startswith("SET LOCAL TRANSACTION ISOLATION LEVEL"):
            self._conn.isolation_statements.append(norm)
            self.description = []
            self._rows = []
            return
        if norm.startswith("SET LOCAL ROLE "):
            self.description = []
            self._rows = []
            return
        if norm.startswith("SELECT set_config("):
            self.description = [_FakeCol("set_config")]
            self._rows = [(params[0],)]
            return
        if norm.startswith("SELECT coalesce(array_agg("):
            self._rows = [([], None, [])]
            return
        if "FROM console.queue" in norm:
            self._conn.queue_params.append(params)
            self.description = []
            self._rows = []
            return
        if "FROM console.intake_backlog" in norm:
            self.description = [
                _FakeCol("waiting"),
                _FakeCol("waiting_tripwire"),
                _FakeCol("oldest_enqueued_at"),
                _FakeCol("waiting_deferred"),
            ]
            self._rows = [(0, 0, None, 0)]
            return
        if "FROM console.card_evidence" in norm:
            self.description = [
                _FakeCol("step"),
                _FakeCol("model_id"),
                _FakeCol("model_version"),
                _FakeCol("confidence"),
                _FakeCol("latency_ms"),
                _FakeCol("created_at"),
                _FakeCol("evidence_withheld"),
                _FakeCol("claim"),
                _FakeCol("prompt_hash"),
            ]
            self._rows = []
            return
        raise AssertionError(f"Unexpected SQL in queue stub: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _QueueFakeConn:
    def __init__(self, tx_status=psycopg.pq.TransactionStatus.IDLE):
        self.info = _FakeInfo(tx_status)
        self.executed: list[tuple[str, object]] = []
        self.isolation_statements: list[str] = []
        self.queue_params: list[object] = []
        self.transactions_opened = 0

    @contextmanager
    def transaction(self):
        self.transactions_opened += 1
        prev = self.info.transaction_status
        self.info.transaction_status = psycopg.pq.TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.info.transaction_status = prev

    def cursor(self):
        return _QueueFakeCursor(self)


def _valid_cursor(**overrides):
    defaults = dict(
        intake_rank=10,
        card_created_at=BASE_AT,
        card_id=CARD_ELEV,
    )
    defaults.update(overrides)
    return types.SimpleNamespace(**defaults)


class Issue2529CanonicalSeatRefTest(unittest.TestCase):
    """#2529: _canonical_seat_ref must strip all C*, Z*, and non-Cf
    Default_Ignorable_Code_Point code points before and after NFKC."""

    def test_strips_all_non_whitespace_cc_control_chars_from_handles_and_uuids(self):
        cc_non_ws = [
            chr(cp)
            for cp in range(sys.maxunicode + 1)
            if unicodedata.category(chr(cp)) == "Cc" and not chr(cp).isspace()
        ]
        self.assertEqual(len(cc_non_ws), 55)
        for ch in cc_non_ws:
            self.assertEqual(
                ledger._canonical_seat_ref(f"{ch}dean{ch}-rivera{ch}"),
                "dean-rivera",
                f"Cc char U+{ord(ch):04X} survived handle canonicalization",
            )
            self.assertEqual(
                ledger._canonical_seat_ref(
                    f"urn:{ch}uuid:{{{ch}{OP_DEAN_ID}{ch}}}"
                ),
                OP_DEAN_ID,
                f"Cc char U+{ord(ch):04X} survived UUID canonicalization",
            )
            self.assertIsNone(
                ledger._canonical_seat_ref(ch * 3),
                f"Cc-only string U+{ord(ch):04X} must canonicalize to None",
            )

    def test_strips_all_non_cf_default_ignorable_and_other_c_z_categories(self):
        non_cf_ignorables = (
            [0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x3164, 0xFFA0]
            + list(range(0x180B, 0x1810))
            + list(range(0xFE00, 0xFE10))
            + list(range(0xE0100, 0xE01F0))
        )
        for cp in non_cf_ignorables:
            ch = chr(cp)
            self.assertEqual(
                ledger._canonical_seat_ref(f"{ch}dean{ch}-rivera{ch}"),
                "dean-rivera",
                f"Default_Ignorable U+{cp:04X} survived handle canonicalization",
            )
            self.assertEqual(
                ledger._canonical_seat_ref(f"{ch}{OP_DEAN_ID}{ch}"),
                OP_DEAN_ID,
                f"Default_Ignorable U+{cp:04X} survived UUID canonicalization",
            )
            self.assertIsNone(
                ledger._canonical_seat_ref(ch * 2),
                f"Default_Ignorable-only U+{cp:04X} must canonicalize to None",
            )

        # Representative Cs (surrogate), Co (private use), Cn (unassigned), Zs/Zl/Zp.
        for cp in (0xD800, 0xE000, 0x2065, 0xFFF0, 0x00A0, 0x2028, 0x2029):
            ch = chr(cp)
            self.assertEqual(
                ledger._canonical_seat_ref(f"{ch}dean{ch}-rivera{ch}"),
                "dean-rivera",
                f"C*/Z* U+{cp:04X} survived handle canonicalization",
            )
            self.assertIsNone(ledger._canonical_seat_ref(ch))

        # Characters whose NFKC decomposition emits a stripped space (post-NFKC strip).
        # U+00A8 (DIAERESIS) -> U+0020 + U+0308; stripping post-NFKC removes the space.
        self.assertEqual(
            ledger._canonical_seat_ref("dean\u3164-rivera\uffa0"),
            "dean-rivera",
        )
        self.assertNotIn(" ", ledger._canonical_seat_ref("dean\u00a8-rivera"))

    def test_read_ledger_and_as_recorded_block_all_invisible_and_cc_bypasses(self):
        bypasses = [
            ("cgj_handle", {"reader_seat": "dean\u034f-rivera"}),
            ("vs16_handle", {"reader_seat": "dean-rivera\ufe0f"}),
            ("mongolian_fvs1_handle", {"reader_seat": "dean\u180b-rivera"}),
            ("hangul_filler_handle", {"reader_seat": "dean\u3164-rivera"}),
            ("del_cc_handle", {"reader_seat": "dean\x7f-rivera"}),
            ("bel_cc_handle", {"reader_seat": "dean\x07-rivera"}),
            ("vs_supplement_handle", {"reader_seat": "dean\U000e0100-rivera"}),
            ("khmer_aq_handle", {"reader_seat": "dean\u17b4-rivera"}),
            ("uuid_with_cgj", {"operator_id": f"{OP_DEAN_ID[:8]}\u034f{OP_DEAN_ID[8:]}"}),
            ("uuid_with_bel", {"operator_id": f"{OP_DEAN_ID[:8]}\x07{OP_DEAN_ID[8:]}"}),
        ]
        for label, kwargs in bypasses:
            with self.subTest(case=label, side="caller_arg"):
                conn = _LedgerFakeConn()
                with self.assertRaises(LookupError):
                    ledger.read_ledger(
                        conn, tenant_id=T1, card_id=CARD_ELEV, **kwargs
                    )
                conn_as = _LedgerFakeConn()
                with self.assertRaises(LookupError):
                    ledger.read_ledger_as_recorded(
                        conn_as,
                        tenant_id=T1,
                        card_id=CARD_ELEV,
                        recorded_before=PRE_BIRTH,
                        **kwargs,
                    )

        # Same invisible/Cc chars stored inside spine.cards.implicated_refs.
        for label, stored in (
            ("stored_cgj", "dean\u034f-rivera"),
            ("stored_vs16", "dean-rivera\ufe0f"),
            ("stored_fvs1", "dean\u180b-rivera"),
            ("stored_hangul", "dean\u3164-rivera"),
            ("stored_del", "dean\x7f-rivera"),
            ("stored_uuid_bel", f"{OP_DEAN_ID[:8]}\x07{OP_DEAN_ID[8:]}"),
        ):
            with self.subTest(case=label, side="implicated_refs"):
                conn = _LedgerFakeConn(implicated_refs=[stored])
                with self.assertRaises(LookupError):
                    ledger.read_ledger(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ELEV,
                        reader_seat="dean-rivera",
                    )

        # Positive control: non-implicated operator still succeeds.
        ok_conn = _LedgerFakeConn()
        res = ledger.read_ledger(
            ok_conn,
            tenant_id=T1,
            card_id=CARD_ELEV,
            reader_seat="ops-lead",
            operator_id=OP_OPS_ID,
        )
        self.assertEqual(len(res.entries), 2)


class Issue2531LedgerSnapshotTest(unittest.TestCase):
    """#2531: fail closed on INERROR/UNKNOWN/ACTIVE/missing tx_status, and
    execute INTRANS reads as a single atomic CTE SQL statement."""

    def test_non_idle_non_intrans_status_fails_closed_before_any_sql(self):
        bad_statuses = [
            psycopg.pq.TransactionStatus.INERROR,
            psycopg.pq.TransactionStatus.UNKNOWN,
            psycopg.pq.TransactionStatus.ACTIVE,
            None,
        ]
        for status in bad_statuses:
            with self.subTest(status=status, fn="read_ledger"):
                conn = _LedgerFakeConn(tx_status=status)
                with self.assertRaises(RuntimeError):
                    ledger.read_ledger(
                        conn, tenant_id=T1, card_id=CARD_ELEV, reader_seat="ops-lead"
                    )
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.transactions_opened, 0)
            with self.subTest(status=status, fn="read_ledger_as_recorded"):
                conn = _LedgerFakeConn(tx_status=status)
                with self.assertRaises(RuntimeError):
                    ledger.read_ledger_as_recorded(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ELEV,
                        recorded_before=AFTER_EVENT,
                        reader_seat="ops-lead",
                    )
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.transactions_opened, 0)

        # Connection missing .info completely also fails closed.
        class _BareConn:
            pass

        with self.assertRaises(RuntimeError):
            ledger.read_ledger(
                _BareConn(), tenant_id=T1, card_id=CARD_ELEV, reader_seat="ops-lead"
            )

    def test_intrans_uses_single_atomic_cte_for_both_read_ledger_and_as_recorded(self):
        # 1. Implicated caller (handle, Cc/invisible, UUID alias, and GUC) blocked in 1 CTE.
        for label, kwargs, gucs in (
            ("direct_handle", {"reader_seat": "dean-rivera"}, {}),
            ("cgj_handle", {"reader_seat": "dean\u034f-rivera"}, {}),
            ("uuid_alias", {"operator_id": OP_DEAN_ID}, {}),
            ("guc", {}, {"app.reader_seat": "dean\x7f-rivera"}),
        ):
            with self.subTest(case=label, fn="read_ledger"):
                conn = _LedgerFakeConn(
                    tx_status=psycopg.pq.TransactionStatus.INTRANS, gucs=gucs
                )
                with self.assertRaises(LookupError):
                    ledger.read_ledger(
                        conn, tenant_id=T1, card_id=CARD_ELEV, **kwargs
                    )
                self.assertEqual(conn.transactions_opened, 0)
                self.assertEqual(conn.isolation_statements, [])
                self.assertEqual(
                    conn.table_statements,
                    1,
                    "INTRANS read must use ONE single atomic CTE statement",
                )
                self.assertEqual(conn.cte_statements, 1)

            with self.subTest(case=label, fn="read_ledger_as_recorded"):
                conn = _LedgerFakeConn(
                    tx_status=psycopg.pq.TransactionStatus.INTRANS, gucs=gucs
                )
                with self.assertRaises(LookupError):
                    ledger.read_ledger_as_recorded(
                        conn,
                        tenant_id=T1,
                        card_id=CARD_ELEV,
                        recorded_before=PRE_BIRTH,
                        **kwargs,
                    )
                self.assertEqual(conn.transactions_opened, 0)
                self.assertEqual(conn.isolation_statements, [])
                self.assertEqual(conn.table_statements, 1)
                self.assertEqual(conn.cte_statements, 1)

        # 2. Non-implicated caller on INTRANS succeeds in 1 single CTE statement.
        ok = _LedgerFakeConn(tx_status=psycopg.pq.TransactionStatus.INTRANS)
        led = ledger.read_ledger(
            ok,
            tenant_id=T1,
            card_id=CARD_ELEV,
            reader_seat="ops-lead",
            operator_id=OP_OPS_ID,
        )
        self.assertEqual(len(led.entries), 2)
        self.assertEqual(led.chain.breaks, 0)
        self.assertEqual(ok.table_statements, 1)
        self.assertEqual(ok.cte_statements, 1)

        ok_as = _LedgerFakeConn(tx_status=psycopg.pq.TransactionStatus.INTRANS)
        as_rec = ledger.read_ledger_as_recorded(
            ok_as,
            tenant_id=T1,
            card_id=CARD_ELEV,
            recorded_before=BASE_AT,
            reader_seat="ops-lead",
            operator_id=OP_OPS_ID,
        )
        self.assertEqual(len(as_rec.entries), 1)
        self.assertEqual(as_rec.observed_at, AFTER_EVENT)
        self.assertEqual(ok_as.table_statements, 1)
        self.assertEqual(ok_as.cte_statements, 1)

        # 3. Missing guard row in CTE fails closed with RuntimeError.
        broken = _LedgerFakeConn(
            tx_status=psycopg.pq.TransactionStatus.INTRANS,
            force_empty_cte=True,
        )
        with self.assertRaises(RuntimeError):
            ledger.read_ledger(
                broken, tenant_id=T1, card_id=CARD_ELEV, reader_seat="ops-lead"
            )


class Issue2530QueueValidationAndReadOnlyTest(unittest.TestCase):
    """#2530: strict limit & after validation before SQL, plus READ ONLY on
    read_queue and read_evidence transactions."""

    def test_read_queue_rejects_bad_limit_before_any_sql(self):
        bad_limits = [
            None,
            True,
            False,
            0,
            -1,
            -100,
            1.5,
            1.0,
            float("inf"),
            "10",
            INT8_MAX + 1,
            2**100,
        ]
        for bad in bad_limits:
            with self.subTest(limit=bad):
                conn = _QueueFakeConn()
                with self.assertRaises(ValueError):
                    queue.read_queue(conn, tenant_id=T1, limit=bad)
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.transactions_opened, 0)

        # Boundary valid limits succeed.
        for good in (1, 200, INT8_MAX):
            with self.subTest(limit=good):
                conn = _QueueFakeConn()
                page = queue.read_queue(conn, tenant_id=T1, limit=good)
                self.assertEqual(page.rows, [])
                self.assertEqual(conn.queue_params[-1][-1], good)

    def test_read_queue_rejects_invalid_after_cursor_before_any_sql(self):
        bad_cursors = [
            ("naive_created_at", _valid_cursor(card_created_at=datetime(2026, 8, 12, 10, 0))),
            ("null_utcoffset_tz", _valid_cursor(card_created_at=datetime(2026, 8, 12, 10, 0, tzinfo=_NullOffsetTz()))),
            ("date_not_datetime", _valid_cursor(card_created_at=date(2026, 8, 12))),
            ("str_created_at", _valid_cursor(card_created_at="2026-08-12T10:00:00Z")),
            ("none_created_at", _valid_cursor(card_created_at=None)),
            ("bad_uuid_str", _valid_cursor(card_id="not-a-uuid")),
            ("empty_uuid_str", _valid_cursor(card_id="")),
            ("padded_uuid_str", _valid_cursor(card_id=f" {CARD_ELEV} ")),
            ("none_card_id", _valid_cursor(card_id=None)),
            ("int_card_id", _valid_cursor(card_id=123)),
            ("bool_true_rank", _valid_cursor(intake_rank=True)),
            ("bool_false_rank", _valid_cursor(intake_rank=False)),
            ("float_rank", _valid_cursor(intake_rank=1.5)),
            ("str_rank", _valid_cursor(intake_rank="1")),
            ("none_rank", _valid_cursor(intake_rank=None)),
            ("int4_overflow_high", _valid_cursor(intake_rank=INT4_MAX + 1)),
            ("int4_overflow_low", _valid_cursor(intake_rank=INT4_MIN - 1)),
            ("int8_rank", _valid_cursor(intake_rank=2**60)),
            ("missing_attrs", object()),
        ]
        for label, cursor in bad_cursors:
            with self.subTest(cursor=label):
                conn = _QueueFakeConn()
                with self.assertRaises(ValueError):
                    queue.read_queue(conn, tenant_id=T1, after=cursor)
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.transactions_opened, 0)

        # Boundary valid cursors succeed and canonicalize card_id.
        non_utc = datetime(2026, 8, 12, 15, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        for rank in (INT4_MIN, 0, INT4_MAX):
            with self.subTest(rank=rank):
                conn = _QueueFakeConn()
                queue.read_queue(
                    conn,
                    tenant_id=T1,
                    after=_valid_cursor(
                        intake_rank=rank,
                        card_created_at=non_utc,
                        card_id=CARD_ELEV.upper(),
                    ),
                )
                params = conn.queue_params[-1]
                self.assertEqual(params[0], rank)
                self.assertEqual(params[1], rank)
                self.assertEqual(params[2], non_utc)
                self.assertEqual(params[3], CARD_ELEV)

    def test_read_queue_and_read_evidence_enforce_repeatable_read_read_only_and_refuse_busy(self):
        q_conn = _QueueFakeConn()
        queue.read_queue(q_conn, tenant_id=T1)
        self.assertEqual(
            q_conn.isolation_statements,
            ["SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )

        ev_conn = _QueueFakeConn()
        queue.read_evidence(ev_conn, tenant_id=T1, card_id=CARD_ELEV)
        self.assertEqual(
            ev_conn.isolation_statements,
            ["SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )

        # Both functions pin REPEATABLE READ READ ONLY in executable AST literals.
        for fn in (queue.read_queue, queue.read_evidence):
            tree = ast.parse(inspect.getsource(fn))
            executed_literals = [
                ast.literal_eval(node)
                for call in ast.walk(tree)
                if isinstance(call, ast.Call)
                and getattr(call.func, "attr", None) == "execute"
                for node in ast.walk(call)
                if isinstance(node, ast.Constant) and isinstance(node.value, str)
            ]
            self.assertTrue(
                any(
                    "REPEATABLE READ" in s and "READ ONLY" in s
                    for s in executed_literals
                ),
                f"{fn.__name__} must execute REPEATABLE READ READ ONLY",
            )

        # Both refuse non-IDLE statuses (INTRANS, INERROR, UNKNOWN, ACTIVE).
        for status in (
            psycopg.pq.TransactionStatus.INTRANS,
            psycopg.pq.TransactionStatus.INERROR,
            psycopg.pq.TransactionStatus.UNKNOWN,
            psycopg.pq.TransactionStatus.ACTIVE,
        ):
            with self.subTest(status=status):
                c1 = _QueueFakeConn(tx_status=status)
                with self.assertRaises(RuntimeError):
                    queue.read_queue(c1, tenant_id=T1)
                self.assertEqual(c1.executed, [])

                c2 = _QueueFakeConn(tx_status=status)
                with self.assertRaises(RuntimeError):
                    queue.read_evidence(c2, tenant_id=T1, card_id=CARD_ELEV)
                self.assertEqual(c2.executed, [])


if __name__ == "__main__":
    unittest.main()
