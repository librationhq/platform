"""Batch 54J — Offline Fail-First Unit Witnesses for [P0] #3305 & #3306.

Covers every defect and invariant across:
  1. [P0] #3305 (`packages/spine/appeal.py`):
     - `CrossTenantStr` / `CrossTenantUUID` / `str` subclass / `urn:uuid:`
       rejected via `require_canonical_uuid(tenant_id, field="tenant_id")`
       BEFORE any SQL or receipt check across `open_appeal`, `submit_appeal`,
       `_settle`, `answer_appeal`, `take_over_appeal`, and `open_appeals`.
     - Literal `assert_session_tenant(cur, tenant_id)` executes STRICTLY
       BEFORE secondary argument validation (including `receipt_door.read`,
       `by`, `words`, `outcome`, `reason`, `policy`, `appeal_id`, `report_id`,
       `checked_cards`, and `seat`) across all 6 entry points.
     - Post-tenancy canonicalization of `report_id`, `appeal_id`, and
       `checked_cards` via `require_canonical_uuid` so `urn:uuid:` and
       subclasses never reach PostgreSQL `::uuid` (`22P02`) and only exact
       primitive `str` values are bound into SQL.
     - Transaction hygiene: `INERROR`/`ACTIVE`/`UNKNOWN` and `closed=True`
       fail closed with `RuntimeError`; `autocommit=False IDLE` reads return
       cleanly to `IDLE` (no `IDLE -> INTRANS` leak) on normal return and
       exceptions; `INTRANS` joins without nesting `SET TRANSACTION`;
       `MagicMock` connections pass cleanly via `isinstance(tx_status, ...)`.

  2. [P0] #3306 (`packages/spine/record_requests.py`):
     - `_commit()` (and `seal_ref`, `flood_ref`, `page_subject`, `ref`)
       canonicalizes `tenant_id` and `request_id` via `require_canonical_uuid`,
       preventing `CrossTenantStr` HMAC split-brain and `urn:uuid:` mismatches.
     - `CrossTenantStr` / `CrossTenantUUID` / `str` subclass / `urn:uuid:`
       rejected BEFORE SQL across all DB functions (`fictional`,
       `anyone_can_read`, `file_request`, `her_state_with_tie`, `her_state`,
       `shield_role`, `list_requests`, `answer`, `pass_to_backup`,
       `close_flood`, `sweep`).
     - Literal `assert_session_tenant(cur, tenant_id)` runs STRICTLY BEFORE
       ALL secondary validations (`hash_of(token)`, `words`, `tripwire`,
       `answer_class`, `reason`, `request_id`, `flood_id`, `seat`, `handle`,
       `answer_all`).
     - `EvilMatchStr` subclass smuggling blocked for `answer_class`, `reason`,
       `seat`, `handle`, and `words`.
     - Post-tenancy canonicalization of `request_id` and `flood_id` via
       `require_canonical_uuid` so `urn:uuid:` / subclasses never hit `22P02`.
     - Transaction hygiene: `INERROR`/closed fail closed with `RuntimeError`;
       `autocommit=False IDLE` reads and `sweep()` initial read return cleanly
       to `IDLE`; `MagicMock` cursor compatibility.

Fictional data only (`example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
import json
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import appeal, record_requests  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402

T1 = "00000000-0000-4000-8000-00000000ab11"
T2 = "00000000-0000-4000-8000-00000000cd22"
CARD_1 = "11111111-1111-4111-8111-11111111ab01"
CARD_2 = "11111111-1111-4111-8111-11111111ab02"
REPORT_1 = "22222222-2222-4222-8222-22222222ab01"
APPEAL_1 = "33333333-3333-4333-8333-33333333ab01"
REQ_1 = "44444444-4444-4444-8444-44444444ab01"
FLOOD_1 = "55555555-5555-4555-8555-55555555ab01"
NOW = datetime(2026, 12, 16, 1, 0, 0, tzinfo=timezone.utc)
SALT = b"\x54" * 32


class CrossTenantStr(str):
    """Hostile `str` subclass: `__str__` returns `spoof` (passing
    `assert_session_tenant`'s `_canonical(str(val))`), while its underlying
    `str` value is `real` (which psycopg3 binds directly into SQL!)."""

    def __new__(cls, real: str, *, spoof: str):
        obj = super().__new__(cls, real)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class CrossTenantUUID(uuid.UUID):
    """Hostile `uuid.UUID` subclass: `__str__` returns `spoof` while `bytes`
    / `hex` / adapter holds `real`."""

    def __init__(self, real: str, *, spoof: str):
        super().__init__(real)
        object.__setattr__(self, "_spoof", spoof)

    def __str__(self) -> str:
        return self._spoof


class PlainStrSub(str):
    """Benign-looking `str` subclass that must still be refused by exact-`str` guards."""


class EvilMatchStr(str):
    """Hostile `str` subclass overriding `__eq__` to smuggle arbitrary attacker
    text past `val in ALLOWED_SET` membership checks."""

    def __new__(cls, payload: str, *, match: str):
        obj = super().__new__(cls, payload)
        obj._match = match
        return obj

    def __eq__(self, other: object) -> bool:
        if other == self._match:
            return True
        return super().__eq__(other)

    def __hash__(self) -> int:
        return hash(self._match)


def _iter_params(params):
    if params is None:
        return ()
    if isinstance(params, dict):
        return tuple(params.values())
    if isinstance(params, (list, tuple)):
        return tuple(params)
    return (params,)


class _TxCursor:
    """State-machine cursor enforcing PG `uuid_in` (`urn:uuid:` -> 22P02) and
    tracking exact types of all bound SQL parameters."""

    def __init__(self, conn: "_TxConn"):
        self._conn = conn
        self.connection = conn
        self._one = None
        self._rows: list = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None):
        compact = " ".join(sql.split())
        if self._conn.closed:
            raise AssertionError("SQL executed on closed connection")
        if self._conn.info.transaction_status not in (
            TransactionStatus.IDLE,
            TransactionStatus.INTRANS,
        ):
            raise AssertionError(
                f"SQL executed on unhealthy status {self._conn.info.transaction_status!r}"
            )
        if (
            not self._conn.autocommit
            and self._conn.info.transaction_status == TransactionStatus.IDLE
        ):
            self._conn.info.transaction_status = TransactionStatus.INTRANS
            self._conn.implicit_tx_opened = True
        if compact.upper().startswith("SET TRANSACTION"):
            if self._conn.queries_in_tx > 0:
                raise AssertionError(
                    "SET TRANSACTION executed after queries already ran in transaction"
                )
            self._conn.set_tx_statements.append(compact)
            self._conn.sql_log.append((compact, params))
            self._one = None
            self._rows = []
            return self
        self._conn.queries_in_tx += 1
        self._conn.sql_log.append((compact, params))

        # Simulate PostgreSQL uuid_in rejecting urn:uuid: with 22P02
        for val in _iter_params(params):
            if isinstance(val, str) and val.lower().startswith("urn:uuid:"):
                raise RuntimeError(f"simulated PG 22P02 InvalidTextRepresentation: {val!r}")
            if isinstance(val, list):
                for elem in val:
                    if isinstance(elem, str) and elem.lower().startswith("urn:uuid:"):
                        raise RuntimeError(
                            f"simulated PG 22P02 InvalidTextRepresentation: {elem!r}"
                        )

        if compact == "SELECT spine.current_tenant()":
            self._one = (self._conn.session_tenant,)
            self._rows = [self._one]
            return self

        res = self._conn.handler(compact, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._rows = list(res[1])
            self._one = self._rows[0] if self._rows else None
            self.rowcount = len(self._rows)
        elif isinstance(res, tuple) and len(res) == 2 and res[0] == "__rowcount__":
            self._rows = []
            self._one = None
            self.rowcount = int(res[1])
        else:
            self._one = res
            self._rows = [res] if res is not None else []
            self.rowcount = 1 if res is not None else 0
        return self

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._rows)


class _TxConn:
    """Psychopg3-like connection double tracking closed/broken state,
    `TransactionStatus`, implicit tx leaks, nested savepoints, and SQL
    parameter types."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        closed: bool = False,
        broken: bool = False,
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = SimpleNamespace(transaction_status=initial_status)
        self.handler = handler or (lambda sql, params: None)
        self.sql_log: list[tuple[str, object]] = []
        self.set_tx_statements: list[str] = []
        self.tx_events: list[str] = []
        self.implicit_tx_opened = False
        self.queries_in_tx = 1 if initial_status == TransactionStatus.INTRANS else 0
        self._tx_depth = 0

    def cursor(self):
        return _TxCursor(self)

    @contextmanager
    def transaction(self):
        if self.closed:
            raise AssertionError("conn.transaction() called on closed connection")
        if self.info.transaction_status not in (
            TransactionStatus.IDLE,
            TransactionStatus.INTRANS,
        ):
            raise AssertionError(
                f"conn.transaction() called on status {self.info.transaction_status!r}"
            )
        outer_was_idle = self.info.transaction_status == TransactionStatus.IDLE
        if outer_was_idle:
            self.info.transaction_status = TransactionStatus.INTRANS
            self.queries_in_tx = 0
            self.tx_events.append("begin")
        else:
            self.tx_events.append("savepoint")
        self._tx_depth += 1
        try:
            yield
        except BaseException:
            self._tx_depth -= 1
            if outer_was_idle:
                self.tx_events.append("rollback")
                self.info.transaction_status = TransactionStatus.IDLE
                self.queries_in_tx = 0
            else:
                self.tx_events.append("rollback_savepoint")
            raise
        else:
            self._tx_depth -= 1
            if outer_was_idle:
                self.tx_events.append("commit")
                self.info.transaction_status = TransactionStatus.IDLE
                self.queries_in_tx = 0
            else:
                self.tx_events.append("release_savepoint")


# ═══════════════════════════════════════════════════════════════════════════
# [P0] #3305 — packages/spine/appeal.py
# ═══════════════════════════════════════════════════════════════════════════
class Issue3305AppealTenancyAndHygieneTest(unittest.TestCase):
    """[P0] #3305: `appeal.py` strict canonical UUID, tenancy-first, and tx hygiene."""

    def _bad_tenants(self):
        return (
            ("CrossTenantStr", CrossTenantStr(T2, spoof=T1)),
            ("CrossTenantUUID", CrossTenantUUID(T2, spoof=T1)),
            ("PlainStrSub", PlainStrSub(T1)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-tenant-uuid"),
            ("none", None),
        )

    def _appeal_calls(self, conn, *, tenant_id):
        """All 6 DB entry points in `appeal.py`."""
        return (
            (
                "open_appeal",
                lambda: appeal.open_appeal(
                    conn,
                    tenant_id=tenant_id,
                    by="member@example.edu",
                    words="Fictional contest words.",
                    where="North Hall",
                    when="today",
                ),
            ),
            (
                "submit_appeal",
                lambda: appeal.submit_appeal(
                    conn,
                    tenant_id=tenant_id,
                    by="member@example.edu",
                    words="Fictional contest words.",
                    provenance={"source": "member_web", "chain": "direct"},
                    where="North Hall",
                    when="today",
                ),
            ),
            (
                "_settle",
                lambda: appeal._settle(conn, tenant_id, APPEAL_1, by="ops-lead"),
            ),
            (
                "answer_appeal",
                lambda: appeal.answer_appeal(
                    conn,
                    tenant_id=tenant_id,
                    appeal_id=APPEAL_1,
                    by="ops-lead",
                    outcome="covered",
                    reason="Fictional: confirmed coverage.",
                    checked_cards=[],
                ),
            ),
            (
                "take_over_appeal",
                lambda: appeal.take_over_appeal(
                    conn,
                    tenant_id=tenant_id,
                    appeal_id=APPEAL_1,
                    by="ops-lead",
                    reason="Fictional: duty handoff.",
                ),
            ),
            (
                "open_appeals",
                lambda: appeal.open_appeals(conn, tenant_id=tenant_id, seat="ops-lead"),
            ),
        )

    def test_rejects_cross_tenant_subclasses_and_urn_uuid_before_sql_across_all_6_entries(self):
        for bad_label, bad_tenant in self._bad_tenants():
            for fn_name, call in self._appeal_calls(_TxConn(session_tenant=T1), tenant_id=bad_tenant):
                conn = _TxConn(session_tenant=T1)
                # Re-bind call to fresh conn
                fresh_call = dict(self._appeal_calls(conn, tenant_id=bad_tenant))[fn_name]
                with self.subTest(fn=fn_name, tenant=bad_label):
                    with self.assertRaises(ValueError):
                        fresh_call()
                    self.assertEqual(
                        conn.sql_log,
                        [],
                        f"{fn_name} executed SQL before rejecting {bad_label}: {conn.sql_log}",
                    )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_pre_tenancy_validation_inversions_cured_across_all_6_entries(self):
        """Unset (`None`) and cross-tenant (`T2`) sessions MUST fail tenancy
        STRICTLY BEFORE secondary argument validation or `receipt_door.read()`."""
        for sess_tenant, expected_tok in (
            (None, "app.tenant_id"),
            (T2, "session's tenant"),
        ):
            # 1. open_appeal with blank/subclass `by` and bad `report_id`
            for kwargs in (
                dict(by="", words="Fictional words."),
                dict(by=None, words="Fictional words."),
                dict(by=PlainStrSub("a@example.edu"), words="Fictional words."),
                dict(by=None, words="Fictional words.", report_id="not-a-uuid"),
            ):
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(fn="open_appeal", sess=sess_tenant, kwargs=kwargs):
                    with self.assertRaises(ValueError) as ctx:
                        appeal.open_appeal(conn, tenant_id=T1, **kwargs)
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(
                        [s for s, _ in conn.sql_log],
                        ["SELECT spine.current_tenant()"],
                    )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 2. submit_appeal: forged receipt, non-str receipt, empty words, blank `by`
            for kwargs in (
                dict(by=None, words="Fictional words.", receipt="forged-receipt"),
                dict(by=None, words="Fictional words.", receipt=12345),
                dict(by=None, words="", receipt=None),
                dict(by="   ", words="Fictional words.", receipt=None),
                dict(by="a@example.edu", words="NUL\x00bad", receipt=None),
            ):
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(fn="submit_appeal", sess=sess_tenant, kwargs=kwargs):
                    with mock.patch.object(
                        receipt_door, "read", side_effect=AssertionError("receipt_door.read ran pre-tenancy!")
                    ):
                        with self.assertRaises(ValueError) as ctx:
                            appeal.submit_appeal(
                                conn,
                                tenant_id=T1,
                                provenance={"source": "member_web", "chain": "direct"},
                                **kwargs,
                            )
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(
                        [s for s, _ in conn.sql_log],
                        ["SELECT spine.current_tenant()"],
                    )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 3. _settle: subclass `by` and malformed `appeal_id`
            for bad_by, bad_aid in (
                (PlainStrSub("ops-lead"), APPEAL_1),
                ("ops-lead", "not-a-uuid"),
                ("ops-lead", f"urn:uuid:{APPEAL_1}"),
            ):
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(fn="_settle", sess=sess_tenant, by=bad_by, aid=bad_aid):
                    with self.assertRaises(ValueError) as ctx:
                        appeal._settle(conn, T1, bad_aid, by=bad_by)
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 4. answer_appeal: bad outcome, blank by/reason/policy, malformed appeal_id/checked_cards
            for kwargs in (
                dict(appeal_id=APPEAL_1, by="ops-lead", outcome="bogus", reason="ok"),
                dict(appeal_id=APPEAL_1, by="", outcome="covered", reason="ok"),
                dict(appeal_id=APPEAL_1, by="ops-lead", outcome="covered", reason="   "),
                dict(appeal_id=APPEAL_1, by="ops-lead", outcome="record_expired", reason="ok", policy="   "),
                dict(appeal_id="not-a-uuid", by="ops-lead", outcome="covered", reason="ok"),
                dict(appeal_id=APPEAL_1, by="ops-lead", outcome="covered", reason="ok", checked_cards=["not-a-uuid"]),
            ):
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(fn="answer_appeal", sess=sess_tenant, kwargs=kwargs):
                    with self.assertRaises(ValueError) as ctx:
                        appeal.answer_appeal(conn, tenant_id=T1, **kwargs)
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 5. take_over_appeal: blank by/reason, malformed appeal_id
            for kwargs in (
                dict(appeal_id=APPEAL_1, by="", reason="ok"),
                dict(appeal_id=APPEAL_1, by="ops-lead", reason="   "),
                dict(appeal_id="not-a-uuid", by="ops-lead", reason="ok"),
            ):
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(fn="take_over_appeal", sess=sess_tenant, kwargs=kwargs):
                    with self.assertRaises(ValueError) as ctx:
                        appeal.take_over_appeal(conn, tenant_id=T1, **kwargs)
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 6. open_appeals: non-exact `seat`
            for bad_seat in (PlainStrSub("ops-lead"), 123):
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(fn="open_appeals", sess=sess_tenant, seat=bad_seat):
                    with self.assertRaises(ValueError) as ctx:
                        appeal.open_appeals(conn, tenant_id=T1, seat=bad_seat)  # type: ignore[arg-type]
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_post_tenancy_uuid_canonicalization_blocks_urn_and_subclasses_without_22p02(self):
        # report_id in open_appeal
        for bad_rid in (f"urn:uuid:{REPORT_1}", PlainStrSub(REPORT_1), CrossTenantUUID(REPORT_1, spoof=REPORT_1), "bad"):
            conn = _TxConn(session_tenant=T1)
            with self.subTest(fn="open_appeal.report_id", rid=bad_rid):
                with self.assertRaises(ValueError):
                    appeal.open_appeal(
                        conn, tenant_id=T1, by=None, words="Fictional words.", report_id=bad_rid  # type: ignore[arg-type]
                    )
                self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])

        # appeal_id in _settle, answer_appeal, take_over_appeal -> LookupError without 22P02
        for bad_aid in (f"urn:uuid:{APPEAL_1}", PlainStrSub(APPEAL_1), CrossTenantUUID(APPEAL_1, spoof=APPEAL_1), "bad"):
            for fn_name in ("_settle", "answer_appeal", "take_over_appeal"):
                conn = _TxConn(session_tenant=T1)
                with self.subTest(fn=fn_name, aid=bad_aid):
                    with self.assertRaises(LookupError):
                        if fn_name == "_settle":
                            appeal._settle(conn, T1, bad_aid, by="ops-lead")
                        elif fn_name == "answer_appeal":
                            appeal.answer_appeal(
                                conn, tenant_id=T1, appeal_id=bad_aid, by="ops-lead",  # type: ignore[arg-type]
                                outcome="covered", reason="Fictional reason.", checked_cards=[],
                            )
                        else:
                            appeal.take_over_appeal(
                                conn, tenant_id=T1, appeal_id=bad_aid, by="ops-lead",  # type: ignore[arg-type]
                                reason="Fictional handoff.",
                            )
                    # Only tenancy check (and optional SET TRANSACTION READ ONLY), ZERO appeal table SQL!
                    self.assertFalse(
                        any("spine.appeals" in s for s, _ in conn.sql_log),
                        f"{fn_name} queried spine.appeals with bad appeal_id {bad_aid!r}",
                    )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # checked_cards in answer_appeal -> ValueError without 22P02
        for bad_cards in ([f"urn:uuid:{CARD_1}"], [PlainStrSub(CARD_1)], CARD_1, ["not-a-uuid"]):
            conn = _TxConn(session_tenant=T1)
            with self.subTest(fn="answer_appeal.checked_cards", cards=bad_cards):
                with self.assertRaises(ValueError):
                    appeal.answer_appeal(
                        conn,
                        tenant_id=T1,
                        appeal_id=APPEAL_1,
                        by="ops-lead",
                        outcome="covered",
                        reason="Fictional reason.",
                        checked_cards=bad_cards,  # type: ignore[arg-type]
                    )
                self.assertFalse(any("spine.cards" in s for s, _ in conn.sql_log))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_valid_tenant_and_uuid_variants_canonicalize_to_exact_primitive_str(self):
        for t_variant in (T1.upper(), T1.replace("-", ""), f"{{{T1}}}", uuid.UUID(T1)):
            conn = _TxConn(
                session_tenant=T1,
                handler=lambda sql, _p: ("__rows__", []) if "FROM spine.appeals a" in sql else None,
            )
            with self.subTest(fn="open_appeals", variant=repr(t_variant)):
                out = appeal.open_appeals(conn, tenant_id=t_variant, seat="ops-lead")  # type: ignore[arg-type]
                self.assertEqual(out, [])
                q_params = next(p for s, p in conn.sql_log if "FROM spine.appeals a" in s)
                self.assertIs(type(q_params["t"]), str)
                self.assertEqual(q_params["t"], T1)

    def test_transaction_hygiene_and_magicmock_compatibility(self):
        # 1. Unhealthy states (INERROR, ACTIVE, UNKNOWN) and closed=True fail closed with RuntimeError
        for label, status, closed in (
            ("INERROR", TransactionStatus.INERROR, False),
            ("ACTIVE", TransactionStatus.ACTIVE, False),
            ("UNKNOWN", TransactionStatus.UNKNOWN, False),
            ("closed", TransactionStatus.IDLE, True),
        ):
            for fn_name in ("open_appeal", "submit_appeal", "_settle", "answer_appeal", "take_over_appeal", "open_appeals"):
                conn = _TxConn(session_tenant=T1, initial_status=status, closed=closed)
                call = dict(self._appeal_calls(conn, tenant_id=T1))[fn_name]
                with self.subTest(state=label, fn=fn_name):
                    with self.assertRaises(RuntimeError):
                        call()
                    self.assertEqual(conn.sql_log, [])

        # 2. autocommit=False IDLE on open_appeals & _settle -> returns to IDLE on normal AND exception!
        conn_ok = _TxConn(
            session_tenant=T1,
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            handler=lambda sql, _p: ("__rows__", []) if "FROM spine.appeals a" in sql else None,
        )
        self.assertEqual(appeal.open_appeals(conn_ok, tenant_id=T1, seat="ops-lead"), [])
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)
        self.assertFalse(conn_ok.implicit_tx_opened)
        self.assertEqual(
            conn_ok.set_tx_statements,
            ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )

        # Exception during open_appeals -> rollback, IDLE
        conn_err = _TxConn(session_tenant=T2, autocommit=False, initial_status=TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            appeal.open_appeals(conn_err, tenant_id=T1, seat="ops-lead")
        self.assertEqual(conn_err.info.transaction_status, TransactionStatus.IDLE)
        self.assertFalse(conn_err.implicit_tx_opened)

        # _settle normal return & LookupError -> IDLE, zero leak
        def settle_ok_handler(sql, _p):
            if "FROM spine.appeals a" in sql:
                return (CARD_1, True, NOW, "routed", False, None)
            if "pg_stat_clear_snapshot" in sql:
                return (None,)
            if "track_activities" in sql:
                return (False, [], False)
            return None

        conn_s_ok = _TxConn(session_tenant=T1, autocommit=False, handler=settle_ok_handler)
        self.assertEqual(appeal._settle(conn_s_ok, T1, APPEAL_1, by="ops-lead"), (CARD_1, True))
        self.assertEqual(conn_s_ok.info.transaction_status, TransactionStatus.IDLE)
        self.assertFalse(conn_s_ok.implicit_tx_opened)

        conn_s_miss = _TxConn(session_tenant=T1, autocommit=False, handler=lambda _s, _p: None)
        with self.assertRaises(LookupError):
            appeal._settle(conn_s_miss, T1, APPEAL_1, by="ops-lead")
        self.assertEqual(conn_s_miss.info.transaction_status, TransactionStatus.IDLE)
        self.assertFalse(conn_s_miss.implicit_tx_opened)

        # 3. INTRANS joins without SET TRANSACTION
        conn_intrans = _TxConn(
            session_tenant=T1,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            handler=lambda sql, _p: ("__rows__", []) if "FROM spine.appeals a" in sql else None,
        )
        self.assertEqual(appeal.open_appeals(conn_intrans, tenant_id=T1, seat="ops-lead"), [])
        self.assertEqual(conn_intrans.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_intrans.set_tx_statements, [])

        # 4. MagicMock cursor/conn compatibility (closed & transaction_status are MagicMocks)
        mock_conn = mock.MagicMock()
        mock_cur = mock_conn.cursor.return_value.__enter__.return_value
        mock_cur.fetchone.return_value = (T1,)
        mock_cur.fetchall.return_value = []
        self.assertEqual(appeal.open_appeals(mock_conn, tenant_id=T1, seat="ops-lead"), [])


# ═══════════════════════════════════════════════════════════════════════════
# [P0] #3306 — packages/spine/record_requests.py
# ═══════════════════════════════════════════════════════════════════════════
class Issue3306RecordRequestsTenancyAndHygieneTest(unittest.TestCase):
    """[P0] #3306: `record_requests.py` canonical UUID, HMAC integrity,
    tenancy-first, exact-`str` anti-smuggling, and transaction hygiene."""

    def _bad_tenants(self):
        return (
            ("CrossTenantStr", CrossTenantStr(T2, spoof=T1)),
            ("CrossTenantUUID", CrossTenantUUID(T2, spoof=T1)),
            ("PlainStrSub", PlainStrSub(T1)),
            ("urn_uuid", f"urn:uuid:{T1}"),
            ("malformed", "not-a-tenant-uuid"),
            ("none", None),
        )

    def _rr_calls(self, conn, *, tenant_id):
        token, _ = record_requests.new_token()
        return (
            ("fictional", lambda: record_requests.fictional(conn, tenant_id)),
            ("anyone_can_read", lambda: record_requests.anyone_can_read(conn, tenant_id)),
            (
                "file_request",
                lambda: record_requests.file_request(
                    conn, tenant_id=tenant_id, words="Fictional record question.", tripwire=False
                ),
            ),
            (
                "her_state_with_tie",
                lambda: record_requests.her_state_with_tie(conn, tenant_id=tenant_id, token=token),
            ),
            (
                "her_state",
                lambda: record_requests.her_state(conn, tenant_id=tenant_id, token=token),
            ),
            (
                "shield_role",
                lambda: record_requests.shield_role(conn, tenant_id=tenant_id, handle="shield-officer"),
            ),
            (
                "list_requests",
                lambda: record_requests.list_requests(conn, tenant_id=tenant_id, seat="shield-officer"),
            ),
            (
                "answer",
                lambda: record_requests.answer(
                    conn,
                    tenant_id=tenant_id,
                    request_id=REQ_1,
                    seat="shield-officer",
                    answer_class="proofing_needed",
                ),
            ),
            (
                "pass_to_backup",
                lambda: record_requests.pass_to_backup(
                    conn,
                    tenant_id=tenant_id,
                    request_id=REQ_1,
                    seat="shield-officer",
                    reason="conflict_of_interest",
                ),
            ),
            (
                "close_flood",
                lambda: record_requests.close_flood(
                    conn,
                    tenant_id=tenant_id,
                    flood_id=FLOOD_1,
                    seat="shield-officer",
                    answer_all=False,
                ),
            ),
            ("sweep", lambda: record_requests.sweep(conn, tenant_id=tenant_id)),
        )

    def test_commit_and_commitment_helpers_reject_subclasses_and_urn_uuid(self):
        expected = record_requests._commit(SALT, T1, "seal", REQ_1)
        # Valid canonical forms match byte-for-byte
        for t_var in (T1.upper(), T1.replace("-", ""), f"{{{T1}}}", uuid.UUID(T1)):
            for r_var in (REQ_1.upper(), REQ_1.replace("-", ""), f"{{{REQ_1}}}", uuid.UUID(REQ_1)):
                self.assertEqual(record_requests._commit(SALT, t_var, "seal", r_var), expected)

        # Hostile subclasses & urn:uuid: rejected in tenant_id and request_id
        for label, bad_t in self._bad_tenants():
            with self.subTest(field="tenant_id", kind=label):
                with self.assertRaises(ValueError):
                    record_requests._commit(SALT, bad_t, "seal", REQ_1)
                with self.assertRaises(ValueError):
                    record_requests.seal_ref(SALT, bad_t, REQ_1)
                with self.assertRaises(ValueError):
                    record_requests.flood_ref(SALT, bad_t, FLOOD_1)
                with self.assertRaises(ValueError):
                    record_requests.page_subject(SALT, bad_t, "unanswered", REQ_1)

        for label, bad_r in (
            ("CrossTenantStr", CrossTenantStr(FLOOD_1, spoof=REQ_1)),
            ("CrossTenantUUID", CrossTenantUUID(FLOOD_1, spoof=REQ_1)),
            ("PlainStrSub", PlainStrSub(REQ_1)),
            ("urn_uuid", f"urn:uuid:{REQ_1}"),
        ):
            with self.subTest(field="request_id", kind=label):
                with self.assertRaises(ValueError):
                    record_requests._commit(SALT, T1, "seal", bad_r)
                with self.assertRaises(ValueError):
                    record_requests.ref(bad_r)

    def test_rejects_cross_tenant_subclasses_and_urn_uuid_before_sql_across_all_db_functions(self):
        for bad_label, bad_tenant in self._bad_tenants():
            names = [name for name, _ in self._rr_calls(_TxConn(), tenant_id=T1)]
            for fn_name in names:
                conn = _TxConn(session_tenant=T1)
                call = dict(self._rr_calls(conn, tenant_id=bad_tenant))[fn_name]
                with self.subTest(fn=fn_name, tenant=bad_label):
                    with self.assertRaises(ValueError):
                        call()
                    self.assertEqual(
                        conn.sql_log,
                        [],
                        f"{fn_name} ran SQL before rejecting {bad_label}: {conn.sql_log}",
                    )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_pre_tenancy_validation_inversions_cured_across_all_record_request_functions(self):
        """Unset (`None`) and cross-tenant (`T2`) sessions MUST fail tenancy
        STRICTLY BEFORE `hash_of(token)`, `words`, `answer_class`, `reason`,
        `request_id`, `flood_id`, `seat`, `handle`, or `answer_all` checks."""
        for sess_tenant, expected_tok in (
            (None, "app.tenant_id"),
            (T2, "session's tenant"),
        ):
            cases = (
                (
                    "her_state_with_tie(bad_token)",
                    lambda c: record_requests.her_state_with_tie(c, tenant_id=T1, token="short"),
                ),
                (
                    "her_state_with_tie(none_token)",
                    lambda c: record_requests.her_state_with_tie(c, tenant_id=T1, token=None),  # type: ignore[arg-type]
                ),
                (
                    "her_state(bad_token)",
                    lambda c: record_requests.her_state(c, tenant_id=T1, token="short"),
                ),
                (
                    "file_request(non_str_words)",
                    lambda c: record_requests.file_request(c, tenant_id=T1, words=None, tripwire=False),  # type: ignore[arg-type]
                ),
                (
                    "file_request(subclass_words)",
                    lambda c: record_requests.file_request(
                        c, tenant_id=T1, words=PlainStrSub("hi"), tripwire=False
                    ),
                ),
                (
                    "file_request(bad_tripwire)",
                    lambda c: record_requests.file_request(
                        c, tenant_id=T1, words="Fictional words.", tripwire="yes"  # type: ignore[arg-type]
                    ),
                ),
                (
                    "answer(bad_class)",
                    lambda c: record_requests.answer(
                        c, tenant_id=T1, request_id=REQ_1, seat="shield-officer", answer_class="bogus"
                    ),
                ),
                (
                    "answer(evil_class)",
                    lambda c: record_requests.answer(
                        c,
                        tenant_id=T1,
                        request_id=REQ_1,
                        seat="shield-officer",
                        answer_class=EvilMatchStr("injected", match="proofing_needed"),
                    ),
                ),
                (
                    "answer(bad_request_id)",
                    lambda c: record_requests.answer(
                        c, tenant_id=T1, request_id="bad", seat="shield-officer", answer_class="proofing_needed"
                    ),
                ),
                (
                    "pass_to_backup(bad_reason)",
                    lambda c: record_requests.pass_to_backup(
                        c, tenant_id=T1, request_id=REQ_1, seat="shield-officer", reason="bogus"
                    ),
                ),
                (
                    "pass_to_backup(evil_reason)",
                    lambda c: record_requests.pass_to_backup(
                        c,
                        tenant_id=T1,
                        request_id=REQ_1,
                        seat="shield-officer",
                        reason=EvilMatchStr("injected", match="conflict_of_interest"),
                    ),
                ),
                (
                    "close_flood(bad_flood_id)",
                    lambda c: record_requests.close_flood(
                        c, tenant_id=T1, flood_id="bad", seat="shield-officer", answer_all=False
                    ),
                ),
                (
                    "shield_role(subclass_handle)",
                    lambda c: record_requests.shield_role(
                        c, tenant_id=T1, handle=PlainStrSub("shield-officer")
                    ),
                ),
                (
                    "list_requests(subclass_seat)",
                    lambda c: record_requests.list_requests(
                        c, tenant_id=T1, seat=PlainStrSub("shield-officer")
                    ),
                ),
            )
            for label, fn in cases:
                conn = _TxConn(session_tenant=sess_tenant)
                with self.subTest(sess=sess_tenant, case=label):
                    with self.assertRaises(ValueError) as ctx:
                        fn(conn)
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_evil_match_str_smuggling_blocked_in_answer_pass_and_actor_fields(self):
        # 1. EvilMatchStr in answer_class
        evil_class = EvilMatchStr("attacker_injected_class", match="proofing_needed")
        self.assertIn(evil_class, record_requests.ANSWER_CLASSES)
        conn = _TxConn(session_tenant=T1)
        with self.assertRaises(ValueError):
            record_requests.answer(
                conn,
                tenant_id=T1,
                request_id=REQ_1,
                seat="shield-officer",
                answer_class=evil_class,
            )
        self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])

        # 2. EvilMatchStr in pass_to_backup reason
        evil_reason = EvilMatchStr("attacker_injected_reason", match="conflict_of_interest")
        self.assertIn(evil_reason, record_requests.PASS_REASONS)
        conn2 = _TxConn(session_tenant=T1)
        with self.assertRaises(ValueError):
            record_requests.pass_to_backup(
                conn2,
                tenant_id=T1,
                request_id=REQ_1,
                seat="shield-officer",
                reason=evil_reason,
            )
        self.assertEqual([s for s, _ in conn2.sql_log], ["SELECT spine.current_tenant()"])

        # 3. EvilMatchStr / PlainStrSub in seat, handle, words
        evil_seat = EvilMatchStr("other-seat", match="shield-officer")
        for label, fn in (
            (
                "answer.seat",
                lambda c: record_requests.answer(
                    c, tenant_id=T1, request_id=REQ_1, seat=evil_seat, answer_class="proofing_needed"
                ),
            ),
            (
                "pass.seat",
                lambda c: record_requests.pass_to_backup(
                    c, tenant_id=T1, request_id=REQ_1, seat=evil_seat, reason="conflict_of_interest"
                ),
            ),
            (
                "close_flood.seat",
                lambda c: record_requests.close_flood(
                    c, tenant_id=T1, flood_id=FLOOD_1, seat=evil_seat, answer_all=False
                ),
            ),
            (
                "shield_role.handle",
                lambda c: record_requests.shield_role(c, tenant_id=T1, handle=evil_seat),
            ),
            (
                "list_requests.seat",
                lambda c: record_requests.list_requests(c, tenant_id=T1, seat=evil_seat),
            ),
            (
                "file_request.words",
                lambda c: record_requests.file_request(
                    c, tenant_id=T1, words=PlainStrSub("Fictional."), tripwire=False
                ),
            ),
        ):
            c = _TxConn(session_tenant=T1)
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    fn(c)
                self.assertFalse(any("record_requests" in s for s, _ in c.sql_log))
                self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)

    def test_post_tenancy_request_id_and_flood_id_canonicalization(self):
        for bad_id in (f"urn:uuid:{REQ_1}", PlainStrSub(REQ_1), CrossTenantUUID(REQ_1, spoof=REQ_1), "not-a-uuid"):
            for fn_name, call_factory in (
                (
                    "answer",
                    lambda c, i=bad_id: record_requests.answer(
                        c, tenant_id=T1, request_id=i, seat="shield-officer", answer_class="proofing_needed"
                    ),
                ),
                (
                    "pass_to_backup",
                    lambda c, i=bad_id: record_requests.pass_to_backup(
                        c, tenant_id=T1, request_id=i, seat="shield-officer", reason="conflict_of_interest"
                    ),
                ),
                (
                    "close_flood",
                    lambda c, i=bad_id: record_requests.close_flood(
                        c, tenant_id=T1, flood_id=i, seat="shield-officer", answer_all=False
                    ),
                ),
            ):
                conn = _TxConn(session_tenant=T1)
                with self.subTest(fn=fn_name, id=bad_id):
                    with self.assertRaises(ValueError):
                        call_factory(conn)
                    self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])

        # Uppercase / braced UUIDs canonicalize to lowercase exact str in SQL & seal commitment
        def ans_handler(sql, _p):
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operator_roles" in sql:
                return ("__rows__", [("shield-backup",)])
            if "FROM spine.record_requests" in sql and "FOR UPDATE" in sql:
                return (None, None, None, SALT)
            return None

        conn_ok = _TxConn(session_tenant=T1, handler=ans_handler)
        record_requests.answer(
            conn_ok,
            tenant_id=T1.upper(),
            request_id=f"{{{REQ_1.upper()}}}",
            seat="shield-officer",
            answer_class="proofing_needed",
        )
        upd_params = next(p for s, p in conn_ok.sql_log if "UPDATE spine.record_requests" in s)
        self.assertIs(type(upd_params[2]), str)
        self.assertIs(type(upd_params[3]), str)
        self.assertEqual(upd_params[2], T1)
        self.assertEqual(upd_params[3], REQ_1)
        seal_params = next(p for s, p in conn_ok.sql_log if "INSERT INTO spine.event_staging" in s)
        payload = json.loads(seal_params[1])
        self.assertEqual(payload["request_ref"], record_requests.seal_ref(SALT, T1, REQ_1))

    def test_transaction_hygiene_and_magicmock_compatibility(self):
        # 1. Unhealthy states & closed fail closed with RuntimeError
        names = [name for name, _ in self._rr_calls(_TxConn(), tenant_id=T1)]
        for label, status, closed in (
            ("INERROR", TransactionStatus.INERROR, False),
            ("ACTIVE", TransactionStatus.ACTIVE, False),
            ("UNKNOWN", TransactionStatus.UNKNOWN, False),
            ("closed", TransactionStatus.IDLE, True),
        ):
            for fn_name in names:
                conn = _TxConn(session_tenant=T1, initial_status=status, closed=closed)
                call = dict(self._rr_calls(conn, tenant_id=T1))[fn_name]
                with self.subTest(state=label, fn=fn_name):
                    with self.assertRaises(RuntimeError):
                        call()
                    self.assertEqual(conn.sql_log, [])

        # 2. autocommit=False IDLE reads + sweep return cleanly to IDLE with ZERO leak!
        def read_handler(sql, _p):
            if "SELECT synthetic FROM spine.tenants" in sql:
                return (True,)
            if "FROM spine.operator_roles" in sql:
                return ("__rows__", [("shield-officer",)])
            if "SELECT EXISTS" in sql and "spine.operator_roles" in sql:
                return (True,)
            if "FROM spine.record_requests r" in sql and "token_hash" in sql:
                return (REQ_1, None, None, False, "shield_officer", SALT)
            if "FROM spine.record_requests r" in sql and "folded_into IS NULL" in sql:
                return ("__rows__", [])
            if "FROM spine.record_requests o" in sql and "flood_opens" in sql:
                return ("__rows__", [])
            if "FROM spine.send_policy" in sql:
                return (Decimal(240), 1)
            if "SELECT request_id FROM spine.record_requests" in sql:
                return ("__rows__", [])
            if "UPDATE spine.record_requests SET words = NULL" in sql:
                return ("__rowcount__", 0)
            return None

        tok, _ = record_requests.new_token()
        read_cases = (
            ("fictional", lambda c: record_requests.fictional(c, T1)),
            ("anyone_can_read", lambda c: record_requests.anyone_can_read(c, T1)),
            ("her_state_with_tie", lambda c: record_requests.her_state_with_tie(c, tenant_id=T1, token=tok)),
            ("her_state", lambda c: record_requests.her_state(c, tenant_id=T1, token=tok)),
            ("shield_role", lambda c: record_requests.shield_role(c, tenant_id=T1, handle="shield-officer")),
            ("list_requests", lambda c: record_requests.list_requests(c, tenant_id=T1, seat="shield-officer")),
            ("sweep", lambda c: record_requests.sweep(c, tenant_id=T1)),
        )
        for label, fn in read_cases:
            conn = _TxConn(session_tenant=T1, autocommit=False, handler=read_handler)
            with self.subTest(mode="IDLE", fn=label):
                fn(conn)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(conn.implicit_tx_opened, f"{label} opened implicit tx on autocommit=False")
                self.assertEqual(
                    conn.set_tx_statements,
                    ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
                )

            # INTRANS joins without SET TRANSACTION
            conn_in = _TxConn(
                session_tenant=T1,
                autocommit=False,
                initial_status=TransactionStatus.INTRANS,
                handler=read_handler,
            )
            with self.subTest(mode="INTRANS", fn=label):
                fn(conn_in)
                self.assertEqual(conn_in.info.transaction_status, TransactionStatus.INTRANS)
                self.assertEqual(conn_in.set_tx_statements, [])

        # 3. MagicMock cursor compatibility
        mock_conn = mock.MagicMock()
        mock_cur = mock_conn.cursor.return_value.__enter__.return_value
        mock_cur.fetchone.side_effect = [(T1,), (True,)]
        self.assertTrue(record_requests.fictional(mock_conn, T1))


# ═══════════════════════════════════════════════════════════════════════════
# Brutal Local Attacker Round 1 Cures (4 P1 + 2 P2)
# ═══════════════════════════════════════════════════════════════════════════
class EvilList(list):
    """Hostile `list` subclass with custom `__bool__` / `__iter__`."""


class EvilTuple(tuple):
    """Hostile `tuple` subclass."""


class EvilDict(dict):
    """Hostile `dict` subclass."""


class Batch54JAttackerRound1CuresTest(unittest.TestCase):
    """Fail-first regression witnesses for all 6 Attacker R1 findings."""

    def test_p1_1_contests_and_folds_enforce_tenancy_before_report_id_and_receipt_stays_mock_safe(self):
        for sess_t, expected_tok in ((None, "app.tenant_id"), (T2, "session's tenant")):
            for fn_name, fn in (
                ("contests", lambda c: appeal.contests(c, tenant_id=T1, report_id="not-a-uuid")),
                (
                    "folds_her_next_contest",
                    lambda c: appeal.folds_her_next_contest(c, tenant_id=T1, report_id="not-a-uuid"),
                ),
            ):
                conn = _TxConn(session_tenant=sess_t)
                with self.subTest(fn=fn_name, sess=sess_t):
                    with self.assertRaises(ValueError) as ctx:
                        fn(conn.cursor())
                    self.assertIn(expected_tok, str(ctx.exception))
                    self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])

        # appeal.receipt() MUST stay MagicMock-safe (FLOOR-TEST test_member_words_python.py:136-139)
        mcur = mock.MagicMock()
        mcur.fetchone.return_value = (None, None, None)
        self.assertEqual(appeal.receipt(mcur, tenant_id=T1, appeal_id=APPEAL_1), appeal.UNHELD)
        self.assertEqual(mcur.execute.call_count, 1)
        self.assertNotIn("current_tenant", mcur.execute.call_args.args[0])

    def test_p1_2_record_requests_page_subject_kind_and_commit_purpose_validation(self):
        bad_labels = (
            ("str_subclass", PlainStrSub("unanswered")),
            ("empty", ""),
            ("whitespace", "   \t\n "),
            ("nul", "un\x00answered"),
            ("non_ascii", "café"),
            ("int", 42),
            ("none", None),
        )
        for label, bad in bad_labels:
            with self.subTest(fn="page_subject", kind=label):
                with self.assertRaises(ValueError):
                    record_requests.page_subject(SALT, T1, bad, REQ_1)  # type: ignore[arg-type]
            with self.subTest(fn="_commit", purpose=label):
                with self.assertRaises(ValueError):
                    record_requests._commit(SALT, T1, bad, REQ_1)  # type: ignore[arg-type]

    def test_p1_3_answer_appeal_rejects_list_and_tuple_subclasses_for_checked_cards(self):
        for bad_cards in (EvilList([CARD_1]), EvilList([]), EvilTuple((CARD_1,)), EvilTuple(())):
            conn = _TxConn(session_tenant=T1)
            with self.subTest(cards_type=type(bad_cards).__name__):
                with self.assertRaises(ValueError):
                    appeal.answer_appeal(
                        conn,
                        tenant_id=T1,
                        appeal_id=APPEAL_1,
                        by="ops-lead",
                        outcome="covered",
                        reason="Fictional reason.",
                        checked_cards=bad_cards,  # type: ignore[arg-type]
                    )
                self.assertFalse(any("spine.appeals" in s or "spine.cards" in s for s, _ in conn.sql_log))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_p1_4_nul_surrogate_sanitization_allow_nan_false_and_exact_dict_provenance(self):
        # 1. NUL bytes and lone UTF-16 surrogates rejected post-tenancy across appeal.py & record_requests.py
        for bad_txt in ("bad\x00text", "bad\ud800surrogate", "bad\udfffsurrogate"):
            appeal_cases = (
                (
                    "open_appeal.by",
                    lambda c, v=bad_txt: appeal.open_appeal(c, tenant_id=T1, by=v, words="ok"),
                ),
                (
                    "open_appeal.words",
                    lambda c, v=bad_txt: appeal.open_appeal(c, tenant_id=T1, by="a@example.edu", words=v),
                ),
                (
                    "open_appeal.where",
                    lambda c, v=bad_txt: appeal.open_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="ok", where=v
                    ),
                ),
                (
                    "open_appeal.when",
                    lambda c, v=bad_txt: appeal.open_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="ok", when=v
                    ),
                ),
                (
                    "open_appeal.provenance_val",
                    lambda c, v=bad_txt: appeal.open_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="ok", provenance={"source": v}
                    ),
                ),
                ("_settle.by", lambda c, v=bad_txt: appeal._settle(c, T1, APPEAL_1, by=v)),
                (
                    "answer_appeal.by",
                    lambda c, v=bad_txt: appeal.answer_appeal(
                        c, tenant_id=T1, appeal_id=APPEAL_1, by=v, outcome="covered", reason="ok"
                    ),
                ),
                (
                    "answer_appeal.reason",
                    lambda c, v=bad_txt: appeal.answer_appeal(
                        c, tenant_id=T1, appeal_id=APPEAL_1, by="ops-lead", outcome="covered", reason=v
                    ),
                ),
                (
                    "answer_appeal.policy",
                    lambda c, v=bad_txt: appeal.answer_appeal(
                        c,
                        tenant_id=T1,
                        appeal_id=APPEAL_1,
                        by="ops-lead",
                        outcome="record_expired",
                        reason="ok",
                        policy=v,
                    ),
                ),
                (
                    "take_over_appeal.by",
                    lambda c, v=bad_txt: appeal.take_over_appeal(
                        c, tenant_id=T1, appeal_id=APPEAL_1, by=v, reason="ok"
                    ),
                ),
                (
                    "take_over_appeal.reason",
                    lambda c, v=bad_txt: appeal.take_over_appeal(
                        c, tenant_id=T1, appeal_id=APPEAL_1, by="ops-lead", reason=v
                    ),
                ),
                ("open_appeals.seat", lambda c, v=bad_txt: appeal.open_appeals(c, tenant_id=T1, seat=v)),
                (
                    "rr.file_request.words",
                    lambda c, v=bad_txt: record_requests.file_request(c, tenant_id=T1, words=v, tripwire=False),
                ),
                (
                    "rr.shield_role.handle",
                    lambda c, v=bad_txt: record_requests.shield_role(c, tenant_id=T1, handle=v),
                ),
                (
                    "rr.list_requests.seat",
                    lambda c, v=bad_txt: record_requests.list_requests(c, tenant_id=T1, seat=v),
                ),
                (
                    "rr.answer.seat",
                    lambda c, v=bad_txt: record_requests.answer(
                        c, tenant_id=T1, request_id=REQ_1, seat=v, answer_class="proofing_needed"
                    ),
                ),
                (
                    "rr.pass_to_backup.seat",
                    lambda c, v=bad_txt: record_requests.pass_to_backup(
                        c, tenant_id=T1, request_id=REQ_1, seat=v, reason="conflict_of_interest"
                    ),
                ),
                (
                    "rr.close_flood.seat",
                    lambda c, v=bad_txt: record_requests.close_flood(
                        c, tenant_id=T1, flood_id=FLOOD_1, seat=v, answer_all=False
                    ),
                ),
            )
            for label, fn in appeal_cases:
                conn = _TxConn(session_tenant=T1)
                with self.subTest(case=label, val=repr(bad_txt)):
                    with self.assertRaises(ValueError):
                        fn(conn)
                    self.assertFalse(
                        any("spine.appeals" in s or "spine.record_requests" in s for s, _ in conn.sql_log),
                        f"{label} reached domain SQL with {bad_txt!r}",
                    )

        # 2. Exact dict check for provenance (rejects dict subclass in open_appeal and submit_appeal)
        evil_prov = EvilDict({"source": "member_web", "chain": "direct"})
        for fn_name, fn in (
            (
                "open_appeal",
                lambda c: appeal.open_appeal(
                    c, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=evil_prov
                ),
            ),
            (
                "submit_appeal",
                lambda c: appeal.submit_appeal(
                    c, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=evil_prov
                ),
            ),
        ):
            conn = _TxConn(session_tenant=T1)
            with self.subTest(fn=fn_name, kind="EvilDict_provenance"):
                with self.assertRaises(ValueError):
                    fn(conn)
                self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])

        # 3. Strict JSON (allow_nan=False) in appeal._stage and record_requests._seal
        cur = _TxConn(session_tenant=T1).cursor()
        for bad_float in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(fn="appeal._stage", val=bad_float):
                with self.assertRaises(ValueError):
                    appeal._stage(
                        cur, T1, CARD_1, "appeal.opened", {"score": bad_float}, {"type": "human", "ref": "ops-lead"}
                    )
            with self.subTest(fn="record_requests._seal", val=bad_float):
                with self.assertRaises(ValueError):
                    record_requests._seal(cur, T1, {"score": bad_float}, "shield-officer")

    def test_p2_5_broken_connection_fails_closed_while_magicmock_passes(self):
        broken_conn = _TxConn(session_tenant=T1, broken=True)
        with self.assertRaises(RuntimeError):
            appeal.open_appeals(broken_conn, tenant_id=T1, seat="ops-lead")
        with self.assertRaises(RuntimeError):
            appeal.open_appeal(broken_conn, tenant_id=T1, by="a@example.edu", words="Fictional.")
        with self.assertRaises(RuntimeError):
            record_requests.fictional(broken_conn, T1)
        with self.assertRaises(RuntimeError):
            record_requests.file_request(broken_conn, tenant_id=T1, words="Fictional.", tripwire=False)
        self.assertEqual(broken_conn.sql_log, [])

        # MagicMock has truthy .broken (a MagicMock, NOT True) -> MUST still work
        mock_conn = mock.MagicMock()
        mock_cur = mock_conn.cursor.return_value.__enter__.return_value
        mock_cur.fetchone.side_effect = [(T1,), (True,)]
        self.assertTrue(record_requests.fictional(mock_conn, T1))

    def test_p2_6_exact_bool_with_tie_and_exact_dict_str_in_said(self):
        # 1. her_state rejects non-bool with_tie AFTER tenancy (even on short/missing token)
        for bad_wt in (1, 0, "true", None, []):
            conn = _TxConn(session_tenant=T1)
            with self.subTest(with_tie=repr(bad_wt)):
                with self.assertRaises(ValueError) as ctx:
                    record_requests.her_state(conn, tenant_id=T1, token="short", with_tie=bad_wt)  # type: ignore[arg-type]
                self.assertIn("with_tie", str(ctx.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Tenancy still wins over bad with_tie on cross-tenant session
        bad_sess_conn = _TxConn(session_tenant=T2)
        with self.assertRaises(ValueError) as ctx:
            record_requests.her_state(bad_sess_conn, tenant_id=T1, token="short", with_tie=1)  # type: ignore[arg-type]
        self.assertIn("session's tenant", str(ctx.exception))

        # 2. appeal._said requires exact dict for `answer` and exact str for `policy`
        self.assertEqual(
            appeal._said("ops-lead", "record_expired", EvilDict({"policy": "campus-30d"})),
            appeal.HELD,
        )
        self.assertEqual(
            appeal._said("ops-lead", "covered", EvilDict({"policy": "campus-30d"})),
            appeal.HELD,
        )
        self.assertEqual(
            appeal._said("ops-lead", "record_expired", {"policy": PlainStrSub("campus-30d")}),
            appeal.HELD,
        )


# ═══════════════════════════════════════════════════════════════════════════
# PR #3359 Side-Kick Round 1 Cures (2 P1 in appeal._validate_provenance)
# ═══════════════════════════════════════════════════════════════════════════
class EvilInt(int):
    """Hostile `int` subclass."""


class EvilFloat(float):
    """Hostile `float` subclass."""


class Batch54JSidekickP1ProvenanceTest(unittest.TestCase):
    """Fail-first witnesses for PR #3359 Side-Kick P1-1 & P1-2."""

    def test_p1_1_cyclic_dict_and_list_provenance_rejected_without_hang(self):
        cyclic_dict: dict = {"source": "member_web", "chain": "direct"}
        cyclic_dict["self"] = cyclic_dict

        cyclic_list: list = []
        cyclic_list.append(cyclic_list)
        wrapped_list = {"source": "member_web", "chain": "direct", "items": cyclic_list}

        for label, prov in (("cyclic_dict", cyclic_dict), ("cyclic_list", wrapped_list)):
            for fn_name, fn in (
                (
                    "open_appeal",
                    lambda c, p=prov: appeal.open_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=p
                    ),
                ),
                (
                    "submit_appeal",
                    lambda c, p=prov: appeal.submit_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=p
                    ),
                ),
            ):
                conn = _TxConn(session_tenant=T1)
                with self.subTest(case=label, fn=fn_name):
                    with self.assertRaisesRegex(ValueError, "cyclic"):
                        fn(conn)
                    self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])

    def test_p1_1_depth_cap_node_cap_and_shared_dag_memoization(self):
        # 1. Depth > 64 rejected with ValueError
        deep: dict = {"leaf": "ok"}
        for _ in range(70):
            deep = {"nested": deep}
        deep["source"] = "member_web"
        deep["chain"] = "direct"
        conn_deep = _TxConn(session_tenant=T1)
        with self.assertRaisesRegex(ValueError, "depth"):
            appeal.open_appeal(
                conn_deep, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=deep
            )

        # 2. Node count > 10,000 rejected with ValueError
        wide = {"source": "member_web", "chain": "direct", "items": [i for i in range(10_005)]}
        conn_wide = _TxConn(session_tenant=T1)
        with self.assertRaisesRegex(ValueError, "node|size|limit|count"):
            appeal.open_appeal(
                conn_wide, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=wide
            )

        # 3. 40-level binary diamond DAG (2^40 paths, depth 41 <= 64) finishes fast (no exponential blowup)
        node: dict = {"k": "ok"}
        for _ in range(40):
            node = {"a": node, "b": node}
        dag = {"source": "member_web", "chain": "direct", "dag": node}
        appeal._validate_provenance(dag)

        # 4. Shared DAG whose total depth exceeds 64 through reuse still raises ValueError
        shared_sub: dict = {"k": "ok"}
        for _ in range(35):
            shared_sub = {"x": shared_sub}
        top: dict = {"first": shared_sub}
        deep_branch: dict = shared_sub
        for _ in range(35):
            deep_branch = {"y": deep_branch}
        top["second"] = deep_branch
        with self.assertRaisesRegex(ValueError, "depth"):
            appeal._validate_provenance(top)

    def test_p1_2_provenance_rejects_list_tuple_and_primitive_subclasses(self):
        bad_payloads = (
            ("EvilList_nul", {"source": "member_web", "chain": "direct", "x": EvilList(["bad\x00"])}),
            ("EvilList_surrogate", {"source": "member_web", "chain": "direct", "x": EvilList(["bad\ud800"])}),
            ("EvilTuple_nul", {"source": "member_web", "chain": "direct", "x": EvilTuple(("bad\x00",))}),
            ("EvilTuple_surrogate", {"source": "member_web", "chain": "direct", "x": EvilTuple(("bad\ud800",))}),
            ("EvilList_clean", {"source": "member_web", "chain": "direct", "x": EvilList(["ok"])}),
            ("EvilTuple_clean", {"source": "member_web", "chain": "direct", "x": EvilTuple(("ok",))}),
            ("EvilDict_nested", {"source": "member_web", "chain": "direct", "x": EvilDict({"k": "v"})}),
            ("PlainStrSub_val", {"source": "member_web", "chain": "direct", "x": PlainStrSub("ok")}),
            ("PlainStrSub_key", {"source": "member_web", "chain": "direct", PlainStrSub("k"): "v"}),
            ("EvilInt", {"source": "member_web", "chain": "direct", "x": EvilInt(1)}),
            ("EvilFloat", {"source": "member_web", "chain": "direct", "x": EvilFloat(1.5)}),
            ("nan_float", {"source": "member_web", "chain": "direct", "x": float("nan")}),
            ("inf_float", {"source": "member_web", "chain": "direct", "x": float("inf")}),
            ("neg_inf_float", {"source": "member_web", "chain": "direct", "x": float("-inf")}),
            ("custom_obj", {"source": "member_web", "chain": "direct", "x": object()}),
            ("set_val", {"source": "member_web", "chain": "direct", "x": {"a"}}),
        )
        for label, bad_prov in bad_payloads:
            for fn_name, fn in (
                (
                    "open_appeal",
                    lambda c, p=bad_prov: appeal.open_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=p
                    ),
                ),
                (
                    "submit_appeal",
                    lambda c, p=bad_prov: appeal.submit_appeal(
                        c, tenant_id=T1, by="a@example.edu", words="Fictional words.", provenance=p
                    ),
                ),
            ):
                conn = _TxConn(session_tenant=T1)
                with self.subTest(case=label, fn=fn_name):
                    with self.assertRaises(ValueError):
                        fn(conn)
                    self.assertEqual([s for s, _ in conn.sql_log], ["SELECT spine.current_tenant()"])


if __name__ == "__main__":
    unittest.main()
