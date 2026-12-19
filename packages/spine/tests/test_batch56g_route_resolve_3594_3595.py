"""Zero-DB red-first unit tests for Batch 56G (#3594, #3595) on `route/resolve.py`.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional campus data only (``example.edu``, synthetic UUIDs, injected clocks).

Covers:
  * #3594 (P1) — Connection contract, transport error propagation, & single-walk
    backup snapshot:
      1. ``_read_snapshot(cur)`` enforces ``cur.closed is False``,
         ``conn.closed is False``, ``conn.broken is False`` (rejecting truthy
         and non-bool flags with ``RuntimeError``), and propagates
         ``psycopg.OperationalError`` / ``psycopg.InterfaceError`` unmasked
         from the session-tenant query (never masked into ``ValueError`` by
         ``tenancy.assert_session_tenant``).
      2. Explicit ``conn.info is None`` (and ``autocommit=False`` without
         ``.info``) fails closed with ``RuntimeError``, preventing uncommitted
         ``IDLE -> INTRANS`` leaks while preserving offline unconnected doubles.
      3. ``routing_edge_types()`` checks connection/cursor health BEFORE
         validating ``ontology_release``, so ``INERROR``/``ACTIVE``/``UNKNOWN``/
         ``closed``/``broken``/``info=None`` ``RuntimeError`` is never masked
         behind ``ValueError``.
      4. ``resolve()`` reuses ``_answering_in_window()``'s already-walked
         ``backup_to`` chain instead of re-querying ``graph.edges`` in
         ``_chain()``, preventing caller-owned ``INTRANS READ COMMITTED``
         contradictions across acyclic, cyclic, lasso, and self-loop graphs.
  * #3595 (P1) — Safe tenancy validation, forged UUIDs, NUL/surrogates, tzinfo
    exceptions, & Year-0001 positive-offset deadline arithmetic:
      1. Connected-cursor tenancy reads ``tenancy.session_tenant(cur)`` first
         (refusing unset/unreadable GUC without touching raw ``tenant_id``),
         validates/canonicalizes ``tenant_id`` (including forged
         ``object.__new__(UUID)`` ``.int`` bounds) without invoking untrusted
         ``__repr__``/``__str__`` or echoing raw values, then compares canonical
         session vs canonical tenant.
      2. NUL (``\\x00``) and lone UTF-16 surrogates (``\\ud800-\\udfff``) are
         refused on all exact-``str`` inputs (``entities``, ``issue_class``,
         ``urgency``, ``calendar_window``, ``ontology_release``) across
         ``resolve()``, ``routing_edge_types()``, and direct helpers.
      3. Custom ``tzinfo.utcoffset()`` raising ``RuntimeError`` /
         ``AttributeError`` / arbitrary ``Exception`` converts cleanly to
         value-free ``ValueError`` in ``_snapshot_now()``.
      4. ``_compute_ack_deadline()`` applies ``+ delta - offset`` before
         clamping Year-0001 underflow so valid Year-0001 positive-offset
         deadlines (e.g., ``0001-01-01T01:00:00+05:00`` + ``1440m`` ->
         ``0001-01-02T01:00:00+05:00`` = ``0001-01-01T20:00:00Z``) are not
         truncated 20h early.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
import unittest
from uuid import UUID
from zoneinfo import ZoneInfo

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.route import resolve as resolve_mod
from packages.spine.route.resolve import (
    Assignment,
    RoutingException,
    _answering_in_window,
    _clocks,
    _compute_ack_deadline,
    _first_owner,
    _max_ack_deadline,
    _min_ack_deadline,
    _partition_known,
    _read_snapshot,
    _release_in_force,
    _tightest_clocks,
    resolve,
    routing_edge_types,
)


TENANT_A = "00000000-0000-4000-8000-000000003594"
TENANT_B = "00000000-0000-4000-8000-000000003595"
NOW = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
REL = "meridian-ridge-graph/v0-56g"
ONT = "synthetic-campus-ontology/v0"
ASSET_ELEV = "asset-elev-56g"
SEAT_A = "seat-56g-a"
SEAT_B = "seat-56g-b"
SEAT_C = "seat-56g-c"
SEAT_MUT = "seat-56g-mutated"
POLICY_STD = "policy-56g-std"


# ---------------------------------------------------------------------------
# Adversarial doubles (metaclass __eq__ ALWAYS pairs with __hash__ = type.__hash__)
# ---------------------------------------------------------------------------


class _MetaEqTrue(type):
    def __eq__(cls, other):
        return True

    __hash__ = type.__hash__


class _MetaUUIDSpoof(UUID, metaclass=_MetaEqTrue):
    pass


class _MetaStrSpoof(str, metaclass=_MetaEqTrue):
    pass


class _HostileBool:
    def __bool__(self):
        raise RuntimeError("hostile-bool-must-never-be-called")

    def __repr__(self):
        raise RuntimeError("hostile-bool-repr-must-never-be-called")


class _HostileRepr:
    def __repr__(self):
        raise RuntimeError("hostile-repr-secret-3595")


class _HostileStr:
    def __str__(self):
        raise RuntimeError("hostile-str-secret-3595")


class _HostileReprStr:
    def __repr__(self):
        raise RuntimeError("hostile-repr-secret-3595")

    def __str__(self):
        raise RuntimeError("hostile-str-secret-3595")


class _EvilInt(int):
    pass


class _CrossTenantStr(str):
    def __new__(cls, sql_value: str, py_str: str):
        obj = super().__new__(cls, sql_value)
        obj._py = py_str
        return obj

    def __str__(self):
        return self._py

    def __repr__(self):
        raise RuntimeError("cross-tenant-repr-must-never-be-called")

    def __eq__(self, other):
        return self._py == other

    def __hash__(self):
        return hash(self._py)


class _AlwaysEqStr(str):
    def __eq__(self, other):
        return True

    def __hash__(self):
        return 0


class _ExplodingTz(tzinfo):
    def __init__(self, exc: Exception):
        self._exc = exc
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        raise self._exc

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM"


def _forged_uuid(raw_int: object, *, set_int: bool = True) -> UUID:
    obj = object.__new__(UUID)
    if set_int:
        object.__setattr__(obj, "int", raw_int)
    return obj


# ---------------------------------------------------------------------------
# Stateful fake connection + cursor faithfully modeling psycopg3 states
# ---------------------------------------------------------------------------


class _FakeConn56G:
    def __init__(
        self,
        *,
        tenant_id: str | None = TENANT_A,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        closed: object = False,
        broken: object = False,
        info_override: object = ...,
        tenant_exc: Exception | None = None,
        nodes: dict[str, dict] | None = None,
        edges: list[tuple[str, str, str, dict]] | None = None,
        mutate_backup_after_first_rota: list[tuple[str, str, str, dict]] | None = None,
        support_transaction: bool = True,
    ):
        self.session_tenant = tenant_id
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        if info_override is ...:
            self.info = SimpleNamespace(transaction_status=initial_status)
        else:
            self.info = info_override
        self.tenant_exc = tenant_exc
        self.nodes = (
            dict(nodes)
            if nodes is not None
            else {
                ASSET_ELEV: {},
                SEAT_A: {},
                SEAT_B: {},
                SEAT_C: {},
                SEAT_MUT: {},
                "cal-day": {"window": "business_hours"},
                "cal-night": {"window": "after_hours"},
                POLICY_STD: {
                    "ack_minutes": {"critical": 5, "urgent": 15, "routine": 1440},
                    "sla_minutes": {"critical": 30, "urgent": 240, "routine": 2880},
                },
            }
        )
        self.edges = (
            list(edges)
            if edges is not None
            else [
                (ASSET_ELEV, "route_to", SEAT_A, {"issue_class": "access.vertical_transport"}),
                (SEAT_A, "backup_to", SEAT_B, {}),
                (SEAT_B, "backup_to", SEAT_C, {}),
                (SEAT_A, "scheduled_at", "cal-day", {}),
                (SEAT_B, "scheduled_at", "cal-night", {}),
                (SEAT_A, "governed_by", POLICY_STD, {}),
                (SEAT_B, "governed_by", POLICY_STD, {}),
                (SEAT_C, "governed_by", POLICY_STD, {}),
            ]
        )
        self.mutate_backup_after_first_rota = mutate_backup_after_first_rota
        self.mutated_backup = False
        self.backup_queries_before_rota = 0
        self.backup_queries_after_rota = 0
        self.saw_rota_query = False
        self.executed: list[tuple[str, object]] = []
        self.tx_entries = 0
        self.tx_commits = 0
        self.tx_rollbacks = 0
        if not support_transaction:
            self.transaction = None  # type: ignore[assignment]

    @contextmanager
    def transaction(self):
        self.tx_entries += 1
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_rollbacks += 1
            self.info.transaction_status = (
                TransactionStatus.IDLE if prev == TransactionStatus.IDLE else prev
            )
            raise
        else:
            self.tx_commits += 1
            self.info.transaction_status = (
                TransactionStatus.IDLE if prev == TransactionStatus.IDLE else prev
            )

    def cursor(self, *, closed: object = False):
        return _FakeCursor56G(self, closed=closed)


class _FakeCursor56G:
    def __init__(self, conn: _FakeConn56G | None, *, closed: object = False):
        self.connection = conn
        self.closed = closed
        self._rows: list[tuple] = []
        self.executed: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        low = norm.lower()
        self.executed.append((norm, params))
        conn = self.connection
        if conn is None:
            raise AssertionError(f"must not execute SQL on unconnected stub: {norm}")
        conn.executed.append((norm, params))

        if low == "set transaction isolation level repeatable read read only":
            self._rows = []
            return

        if (
            not conn.autocommit
            and conn.info is not None
            and getattr(conn.info, "transaction_status", None) == TransactionStatus.IDLE
        ):
            conn.info.transaction_status = TransactionStatus.INTRANS

        if low == "select spine.current_tenant()":
            if conn.tenant_exc is not None:
                raise conn.tenant_exc
            self._rows = [(conn.session_tenant,)]
            return

        if "from graph.releases" in low:
            self._rows = [(REL, ONT)]
            return

        if "from graph.edge_expansion" in low:
            self._rows = [
                ("route_to",),
                ("backup_to",),
                ("escalates_to",),
                ("governed_by",),
            ]
            return

        if "select node_id from graph.nodes" in low and "any(%s)" in low:
            _rel, wanted = params
            self._rows = [(nid,) for nid in conn.nodes if nid in wanted]
            return

        if "select attrs from graph.nodes" in low:
            _rel, nid = params
            self._rows = [(conn.nodes[nid],)] if nid in conn.nodes else []
            return

        if "from graph.edges e join graph.nodes n" in low and "scheduled_at" in low:
            _rel, seat = params
            conn.saw_rota_query = True
            self._rows = [
                (conn.nodes.get(dst, {}).get("window"),)
                for src, etype, dst, _a in conn.edges
                if src == seat and etype == "scheduled_at"
            ]
            if (
                conn.mutate_backup_after_first_rota is not None
                and not conn.mutated_backup
            ):
                # Simulate concurrent READ COMMITTED graph mutation after walk!
                conn.edges = [
                    e for e in conn.edges if e[1] != "backup_to"
                ] + list(conn.mutate_backup_after_first_rota)
                conn.mutated_backup = True
            return

        if "from graph.edges" in low:
            if "edge_type = 'route_to'" in low:
                _rel, src = params
                rows = [
                    (dst, (a or {}).get("issue_class"))
                    for s, etype, dst, a in conn.edges
                    if s == src and etype == "route_to"
                ]
                rows.sort(key=lambda item: item[0])
            elif "edge_type = 'backup_to'" in low:
                if conn.saw_rota_query:
                    conn.backup_queries_after_rota += 1
                else:
                    conn.backup_queries_before_rota += 1
                _rel, src = params
                rows = [
                    (dst,)
                    for s, etype, dst, _a in conn.edges
                    if s == src and etype == "backup_to"
                ]
                rows.sort(key=lambda item: item[0])
            else:
                _rel, src, etype_p = params
                if etype_p == "backup_to":
                    if conn.saw_rota_query:
                        conn.backup_queries_after_rota += 1
                    else:
                        conn.backup_queries_before_rota += 1
                rows = [
                    (dst,)
                    for s, etype, dst, _a in conn.edges
                    if s == src and etype == etype_p
                ]
                rows.sort(key=lambda item: item[0])
            if "limit 1" in low:
                rows = rows[:1]
            self._rows = rows
            return

        raise AssertionError(f"unexpected SQL: {norm}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


# ---------------------------------------------------------------------------
# #3594 [P1] — Connection contract, OperationalError propagation, & single walk
# ---------------------------------------------------------------------------


class Issue3594ConnectionContractAndSingleBackupWalkTest(unittest.TestCase):
    """Fail-first witnesses for all four defects in #3594."""

    def _call_resolve(self, cur, **overrides):
        kw = dict(
            tenant_id=TENANT_A,
            issue_class="access.vertical_transport",
            entities=[ASSET_ELEV],
            urgency="critical",
            calendar_window="business_hours",
            now=NOW,
        )
        kw.update(overrides)
        return resolve(cur, **kw)

    def test_closed_cursor_closed_conn_broken_conn_and_non_bool_flags_refused(self):
        bad_flags = (
            ("true", True),
            ("int_one", 1),
            ("int_zero", 0),
            ("none", None),
            ("str_false", "false"),
            ("hostile_bool", _HostileBool()),
        )
        for status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            for label, flag in bad_flags:
                # 1. cur.closed
                with self.subTest(kind="cur.closed", status=status.name, flag=label):
                    conn = _FakeConn56G(initial_status=status)
                    with conn.cursor(closed=flag) as cur:
                        with self.assertRaises(RuntimeError):
                            self._call_resolve(cur)
                        with self.assertRaises(RuntimeError):
                            _release_in_force(cur, TENANT_A)
                        with self.assertRaises(RuntimeError):
                            routing_edge_types(cur, ONT)
                    self.assertEqual(conn.executed, [])

                # 2. conn.closed
                with self.subTest(kind="conn.closed", status=status.name, flag=label):
                    conn = _FakeConn56G(initial_status=status, closed=flag)
                    with conn.cursor() as cur:
                        with self.assertRaises(RuntimeError):
                            self._call_resolve(cur)
                        with self.assertRaises(RuntimeError):
                            _release_in_force(cur, TENANT_A)
                        with self.assertRaises(RuntimeError):
                            routing_edge_types(cur, ONT)
                    self.assertEqual(conn.executed, [])

                # 3. conn.broken
                with self.subTest(kind="conn.broken", status=status.name, flag=label):
                    conn = _FakeConn56G(initial_status=status, broken=flag)
                    with conn.cursor() as cur:
                        with self.assertRaises(RuntimeError):
                            self._call_resolve(cur)
                        with self.assertRaises(RuntimeError):
                            _release_in_force(cur, TENANT_A)
                        with self.assertRaises(RuntimeError):
                            routing_edge_types(cur, ONT)
                    self.assertEqual(conn.executed, [])

        # Unconnected cursor with explicit closed=True also refuses with RuntimeError
        cur_unconn = _FakeCursor56G(None, closed=True)
        with self.assertRaises(RuntimeError):
            self._call_resolve(cur_unconn)
        self.assertEqual(cur_unconn.executed, [])

        # Control: explicit False flags on open healthy connection succeed cleanly
        conn_ok = _FakeConn56G(closed=False, broken=False)
        with conn_ok.cursor(closed=False) as cur:
            got = self._call_resolve(cur)
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, SEAT_A)
        self.assertEqual(conn_ok.info.transaction_status, TransactionStatus.IDLE)

    def test_operational_and_interface_errors_propagate_unmasked(self):
        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            for entry in ("resolve", "_release_in_force"):
                with self.subTest(exc=exc_cls.__name__, entry=entry):
                    conn = _FakeConn56G(
                        autocommit=False,
                        tenant_exc=exc_cls("simulated transport loss"),
                    )
                    with conn.cursor() as cur:
                        with self.assertRaises(exc_cls):
                            if entry == "resolve":
                                self._call_resolve(cur)
                            else:
                                _release_in_force(cur, TENANT_A)
                    self.assertEqual(
                        conn.info.transaction_status, TransactionStatus.IDLE
                    )
                    self.assertEqual(conn.tx_rollbacks, 1)

        # Contrast: malformed GUC cast error (InvalidTextRepresentation) still
        # produces a tenancy ValueError naming app.tenant_id.
        conn_guc = _FakeConn56G(
            autocommit=False,
            tenant_exc=psycopg.errors.InvalidTextRepresentation(
                "invalid input syntax for type uuid"
            ),
        )
        with conn_guc.cursor() as cur:
            with self.assertRaises(ValueError) as caught:
                self._call_resolve(cur)
        self.assertIn("app.tenant_id", str(caught.exception))
        self.assertEqual(conn_guc.info.transaction_status, TransactionStatus.IDLE)

    def test_conn_info_none_refused_without_idle_to_intrans_leak(self):
        for autocommit in (False, True):
            with self.subTest(case="explicit_info_none", autocommit=autocommit):
                conn = _FakeConn56G(autocommit=autocommit, info_override=None)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        self._call_resolve(cur)
                    with self.assertRaises(RuntimeError):
                        _release_in_force(cur, TENANT_A)
                    with self.assertRaises(RuntimeError):
                        routing_edge_types(cur, ONT)
                    with self.assertRaises(RuntimeError):
                        with _read_snapshot(cur):
                            pass
                self.assertEqual(conn.executed, [])

        # Connected stub missing .info entirely when autocommit=False fails closed
        bare_conn = SimpleNamespace(autocommit=False, closed=False, broken=False)
        cur_bare = _FakeCursor56G(bare_conn)  # type: ignore[arg-type]
        with self.assertRaises(RuntimeError):
            with _read_snapshot(cur_bare):
                pass

    def test_forged_transaction_status_instances_fail_closed_with_runtime_error(self):
        """Forged `int.__new__(TransactionStatus, v)` lacks `_name_` and must
        fail closed with `RuntimeError` (never uncaught `AttributeError`) across
        all entry points with zero SQL."""
        for raw_val in (0, 2, 999):
            with self.subTest(forged_val=raw_val):
                forged = int.__new__(TransactionStatus, raw_val)
                conn = _FakeConn56G(initial_status=forged)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError) as caught_res:
                        self._call_resolve(cur)
                    self.assertIn("TransactionStatus", str(caught_res.exception))
                    with self.assertRaises(RuntimeError):
                        _release_in_force(cur, TENANT_A)
                    with self.assertRaises(RuntimeError):
                        routing_edge_types(cur, ONT)
                    with self.assertRaises(RuntimeError):
                        with _read_snapshot(cur):
                            pass
                self.assertEqual(conn.executed, [])

        # Control: genuine non-IDLE/INTRANS enum members still report their member name
        for member in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(member=member.name):
                conn = _FakeConn56G(initial_status=member)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError) as caught:
                        with _read_snapshot(cur):
                            pass
                self.assertIn(member.name, str(caught.exception))
                self.assertEqual(conn.executed, [])

    def test_routing_edge_types_checks_snapshot_health_before_ontology_validation(self):
        bad_onts = (None, 123, _AlwaysEqStr(ONT), "ont\x00bad", "ont\ud800bad")
        unhealthy_conns = (
            ("inerror", lambda: _FakeConn56G(initial_status=TransactionStatus.INERROR)),
            ("active", lambda: _FakeConn56G(initial_status=TransactionStatus.ACTIVE)),
            ("unknown", lambda: _FakeConn56G(initial_status=TransactionStatus.UNKNOWN)),
            ("conn_closed", lambda: _FakeConn56G(closed=True)),
            ("conn_broken", lambda: _FakeConn56G(broken=True)),
            ("info_none", lambda: _FakeConn56G(info_override=None)),
            ("no_tx", lambda: _FakeConn56G(support_transaction=False)),
        )
        for conn_label, make_conn in unhealthy_conns:
            for bad_ont in bad_onts:
                with self.subTest(conn=conn_label, ont=type(bad_ont).__name__):
                    conn = make_conn()
                    with conn.cursor() as cur:
                        with self.assertRaises(RuntimeError):
                            routing_edge_types(cur, bad_ont)
                    self.assertEqual(conn.executed, [])

        # Also cur.closed=True + bad ontology_release -> RuntimeError
        conn_ok = _FakeConn56G()
        with conn_ok.cursor(closed=True) as cur:
            with self.assertRaises(RuntimeError):
                routing_edge_types(cur, None)
        self.assertEqual(conn_ok.executed, [])

    def test_intrans_read_committed_single_backup_walk_no_second_query(self):
        # 1. Concurrent READ COMMITTED mutation changing SEAT_B -> SEAT_MUT
        #    after _answering_in_window() finishes MUST NOT be observed!
        conn = _FakeConn56G(
            initial_status=TransactionStatus.INTRANS,
            mutate_backup_after_first_rota=[
                (SEAT_A, "backup_to", SEAT_MUT, {}),
                (SEAT_B, "backup_to", SEAT_MUT, {}),
            ],
        )
        with conn.cursor() as cur:
            got = self._call_resolve(cur, calendar_window="after_hours")
        self.assertIsInstance(got, Assignment)
        self.assertTrue(conn.mutated_backup)
        self.assertEqual(got.owner_ref, SEAT_B)
        # Must reflect the single walked chain (SEAT_A -> SEAT_B -> SEAT_C),
        # NEVER SEAT_MUT!
        self.assertEqual(got.backups, (SEAT_C,))
        self.assertEqual(
            got.rule_path,
            (
                (ASSET_ELEV, "route_to", SEAT_A),
                (SEAT_A, "backup_to", SEAT_B),
                (SEAT_B, "backup_to", SEAT_C),
                (SEAT_B, "governed_by", POLICY_STD),
            ),
        )
        self.assertEqual(
            conn.backup_queries_after_rota,
            0,
            "resolve() must not re-query backup_to after _answering_in_window()",
        )

        # 2. Pure 3-cycle A -> B -> C -> A when owner is B must yield
        #    backups == (C, A) with ZERO re-queries!
        conn_cyc = _FakeConn56G(
            initial_status=TransactionStatus.INTRANS,
            edges=[
                (ASSET_ELEV, "route_to", SEAT_A, {"issue_class": "access.vertical_transport"}),
                (SEAT_A, "backup_to", SEAT_B, {}),
                (SEAT_B, "backup_to", SEAT_C, {}),
                (SEAT_C, "backup_to", SEAT_A, {}),
                (SEAT_A, "scheduled_at", "cal-day", {}),
                (SEAT_B, "scheduled_at", "cal-night", {}),
                (SEAT_B, "governed_by", POLICY_STD, {}),
            ],
        )
        with conn_cyc.cursor() as cur:
            got_cyc = self._call_resolve(cur, calendar_window="after_hours")
        self.assertIsInstance(got_cyc, Assignment)
        self.assertEqual(got_cyc.owner_ref, SEAT_B)
        self.assertEqual(got_cyc.backups, (SEAT_C, SEAT_A))
        self.assertEqual(
            got_cyc.rule_path,
            (
                (ASSET_ELEV, "route_to", SEAT_A),
                (SEAT_A, "backup_to", SEAT_B),
                (SEAT_B, "backup_to", SEAT_C),
                (SEAT_C, "backup_to", SEAT_A),
                (SEAT_B, "governed_by", POLICY_STD),
            ),
        )
        self.assertEqual(conn_cyc.backup_queries_after_rota, 0)

        # 3. Lasso A -> B -> C -> B when owner is C yields backups == (B,)
        conn_lasso = _FakeConn56G(
            initial_status=TransactionStatus.INTRANS,
            edges=[
                (ASSET_ELEV, "route_to", SEAT_A, {"issue_class": "access.vertical_transport"}),
                (SEAT_A, "backup_to", SEAT_B, {}),
                (SEAT_B, "backup_to", SEAT_C, {}),
                (SEAT_C, "backup_to", SEAT_B, {}),
                (SEAT_A, "scheduled_at", "cal-day", {}),
                (SEAT_B, "scheduled_at", "cal-day", {}),
                (SEAT_C, "scheduled_at", "cal-night", {}),
                (SEAT_C, "governed_by", POLICY_STD, {}),
            ],
        )
        with conn_lasso.cursor() as cur:
            got_lasso = self._call_resolve(cur, calendar_window="after_hours")
        self.assertIsInstance(got_lasso, Assignment)
        self.assertEqual(got_lasso.owner_ref, SEAT_C)
        self.assertEqual(got_lasso.backups, (SEAT_B,))
        self.assertEqual(conn_lasso.backup_queries_after_rota, 0)

        # 4. Self-loop A -> A yields backups == () with zero re-queries
        conn_self = _FakeConn56G(
            initial_status=TransactionStatus.INTRANS,
            edges=[
                (ASSET_ELEV, "route_to", SEAT_A, {"issue_class": "access.vertical_transport"}),
                (SEAT_A, "backup_to", SEAT_A, {}),
                (SEAT_A, "scheduled_at", "cal-day", {}),
                (SEAT_A, "governed_by", POLICY_STD, {}),
            ],
        )
        with conn_self.cursor() as cur:
            got_self = self._call_resolve(cur, calendar_window="business_hours")
        self.assertIsInstance(got_self, Assignment)
        self.assertEqual(got_self.owner_ref, SEAT_A)
        self.assertEqual(got_self.backups, ())
        self.assertEqual(conn_self.backup_queries_after_rota, 0)


# ---------------------------------------------------------------------------
# #3595 [P1] — Safe tenancy, forged UUIDs, NUL/surrogates, tzinfo, Year-0001
# ---------------------------------------------------------------------------


class Issue3595TenancyInputUnicodeClockTest(unittest.TestCase):
    """Fail-first witnesses for all four defects in #3595."""

    def _call_resolve(self, cur, **overrides):
        kw = dict(
            tenant_id=TENANT_A,
            issue_class="access.vertical_transport",
            entities=[ASSET_ELEV],
            urgency="critical",
            calendar_window="business_hours",
            now=NOW,
        )
        kw.update(overrides)
        return resolve(cur, **kw)

    def test_connected_cursor_tenancy_never_invokes_hostile_repr_str_or_echoes_raw_tenant(
        self,
    ):
        bad_tenants = (
            ("hostile_repr", _HostileRepr(), "hostile-repr-secret"),
            ("hostile_str", _HostileStr(), "hostile-str-secret"),
            ("hostile_repr_str", _HostileReprStr(), "hostile-"),
            ("raw_secret_str", "secret-raw-tenant-3595", "secret-raw-tenant-3595"),
            ("urn_uuid", f"urn:uuid:{TENANT_A}", TENANT_A),
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, TENANT_A), TENANT_B),
            ("meta_uuid_spoof", _MetaUUIDSpoof(TENANT_A), TENANT_A),
            ("meta_str_spoof", _MetaStrSpoof(TENANT_A), TENANT_A),
            ("forged_uninit_uuid", _forged_uuid(None, set_int=False), None),
            ("forged_neg_uuid", _forged_uuid(-1), None),
            ("forged_ovf_uuid", _forged_uuid(1 << 128), None),
            ("forged_bool_uuid", _forged_uuid(True), None),
            ("forged_int_sub_uuid", _forged_uuid(_EvilInt(1)), None),
            ("forged_str_int_uuid", _forged_uuid("1"), None),
            ("forged_none_int_uuid", _forged_uuid(None), None),
        )
        for sess_label, sess_tid in (
            ("set_A", TENANT_A),
            ("set_B", TENANT_B),
            ("unset", None),
        ):
            for label, bad_tid, forbidden in bad_tenants:
                for entry in ("resolve", "_release_in_force"):
                    with self.subTest(session=sess_label, tid=label, entry=entry):
                        conn = _FakeConn56G(tenant_id=sess_tid, autocommit=False)
                        with conn.cursor() as cur:
                            with self.assertRaises(ValueError) as caught:
                                if entry == "resolve":
                                    self._call_resolve(cur, tenant_id=bad_tid)
                                else:
                                    _release_in_force(cur, bad_tid)
                        msg = str(caught.exception)
                        if forbidden is not None:
                            self.assertNotIn(forbidden, msg)
                        if sess_tid is None:
                            self.assertIn("app.tenant_id", msg)
                        else:
                            self.assertEqual(
                                msg,
                                "tenant_id must be a valid UUID "
                                "(hyphenated, 32-hex, or braced)",
                            )
                        self.assertEqual(
                            conn.info.transaction_status, TransactionStatus.IDLE
                        )
                        self.assertFalse(
                            any("from graph." in q.lower() for q, _ in conn.executed)
                        )

        # Control: valid UUID forms (UUID, uppercase, 32-hex, braced) succeed on match
        for form_label, ok_tid in (
            ("exact_uuid", UUID(TENANT_A)),
            ("upper", TENANT_A.upper()),
            ("compact_32", TENANT_A.replace("-", "")),
            ("braced", f"{{{TENANT_A}}}"),
        ):
            with self.subTest(control=form_label):
                conn = _FakeConn56G(tenant_id=TENANT_A, autocommit=False)
                with conn.cursor() as cur:
                    got = self._call_resolve(cur, tenant_id=ok_tid)
                self.assertIsInstance(got, Assignment)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Control: valid different canonical UUID fails tenancy comparison cleanly
        conn_diff = _FakeConn56G(tenant_id=TENANT_B, autocommit=False)
        with conn_diff.cursor() as cur:
            with self.assertRaises(ValueError) as caught_diff:
                self._call_resolve(cur, tenant_id=TENANT_A)
        self.assertIn("session's tenant", str(caught_diff.exception))
        self.assertIn("different campus", str(caught_diff.exception))
        self.assertEqual(conn_diff.info.transaction_status, TransactionStatus.IDLE)

    def test_nul_and_lone_surrogates_refused_across_all_exact_str_inputs(self):
        poison_strings = (
            ("nul_only", "\x00"),
            ("embedded_nul", "prefix\x00suffix"),
            ("low_surrogate", "\udc00"),
            ("high_surrogate", "\ud800"),
            ("embedded_surrogate", "asset-\ud800-elev"),
            ("surrogate_pair_codepoints", "\ud800\udc00"),
        )
        for label, bad in poison_strings:
            # 1. entities
            with self.subTest(field="entities", case=label):
                conn = _FakeConn56G(autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        self._call_resolve(cur, entities=[ASSET_ELEV, bad])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("from graph." in q.lower() for q, _ in conn.executed)
                )
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _partition_known(cur, REL, [bad])

            # 2. issue_class
            with self.subTest(field="issue_class", case=label):
                conn = _FakeConn56G(autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        self._call_resolve(cur, issue_class=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("from graph." in q.lower() for q, _ in conn.executed)
                )
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _first_owner(
                            cur, REL, [ASSET_ELEV], bad, frozenset({"route_to"}), []
                        )

            # 3. urgency
            with self.subTest(field="urgency", case=label):
                conn = _FakeConn56G(autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        self._call_resolve(cur, urgency=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("from graph." in q.lower() for q, _ in conn.executed)
                )
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _tightest_clocks(cur, REL, (POLICY_STD,), bad)
                    with self.assertRaises(ValueError):
                        _clocks(cur, REL, POLICY_STD, bad)

            # 4. calendar_window
            with self.subTest(field="calendar_window", case=label):
                conn = _FakeConn56G(autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        self._call_resolve(cur, calendar_window=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("from graph." in q.lower() for q, _ in conn.executed)
                )
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _answering_in_window(
                            cur, REL, SEAT_A, bad, frozenset({"backup_to"}), []
                        )

            # 5. ontology_release
            with self.subTest(field="ontology_release", case=label):
                conn = _FakeConn56G(autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        routing_edge_types(cur, bad)
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Control: valid non-ASCII Unicode strings are accepted
        conn_uni = _FakeConn56G(autocommit=False)
        with conn_uni.cursor() as cur:
            got = self._call_resolve(
                cur,
                entities=[ASSET_ELEV, "hall-café-α"],
                issue_class="access.vertical_transport",
                urgency="critical",
                calendar_window="business_hours",
            )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.unknown_entities, ("hall-café-α",))

    def test_custom_tzinfo_utcoffset_runtime_and_attribute_errors_raise_value_error(
        self,
    ):
        for exc_cls, secret in (
            (RuntimeError, "secret-rt-tz-3595"),
            (AttributeError, "secret-attr-tz-3595"),
            (KeyError, "secret-key-tz-3595"),
            (ZeroDivisionError, "secret-zde-tz-3595"),
        ):
            with self.subTest(exc=exc_cls.__name__):
                tz = _ExplodingTz(exc_cls(secret))
                bad_now = datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz)
                conn = _FakeConn56G(autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        self._call_resolve(cur, now=bad_now)
                self.assertEqual(tz.calls, 1)
                self.assertIn(exc_cls.__name__, str(caught.exception))
                self.assertNotIn(secret, str(caught.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                for helper in (
                    lambda dt: _compute_ack_deadline(dt, timedelta(minutes=5)),
                    _max_ack_deadline,
                    _min_ack_deadline,
                ):
                    tz_h = _ExplodingTz(exc_cls(secret))
                    with self.assertRaises(ValueError) as caught_h:
                        helper(datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz_h))
                    self.assertEqual(tz_h.calls, 1)
                    self.assertNotIn(secret, str(caught_h.exception))

    def test_year_0001_positive_offset_valid_deadline_not_truncated_early(self):
        plus5 = timezone(timedelta(hours=5))
        now_y1 = datetime(1, 1, 1, 1, 0, 0, tzinfo=plus5)

        # 1. Exact #3595 witness: 0001-01-01T01:00:00+05:00 + 1440m
        #    -> 0001-01-02T01:00:00+05:00 (= 0001-01-01T20:00:00Z)
        got_direct = _compute_ack_deadline(now_y1, timedelta(minutes=1440))
        self.assertEqual(
            got_direct, datetime(1, 1, 2, 1, 0, 0, tzinfo=plus5)
        )
        self.assertEqual(
            got_direct.astimezone(timezone.utc),
            datetime(1, 1, 1, 20, 0, 0, tzinfo=timezone.utc),
        )

        # End-to-end through resolve() with routine ack=1440m
        conn = _FakeConn56G(autocommit=False)
        with conn.cursor() as cur:
            res = self._call_resolve(cur, urgency="routine", now=now_y1)
        self.assertIsInstance(res, Assignment)
        self.assertEqual(
            res.ack_deadline, datetime(1, 1, 2, 1, 0, 0, tzinfo=plus5)
        )
        self.assertEqual(
            res.ack_deadline.astimezone(timezone.utc),
            datetime(1, 1, 1, 20, 0, 0, tzinfo=timezone.utc),
        )

        # 2. Exact boundary (+240m -> 0001-01-01T00:00:00Z = 0001-01-01T05:00:00+05:00)
        got_edge = _compute_ack_deadline(now_y1, timedelta(minutes=240))
        self.assertEqual(got_edge, datetime(1, 1, 1, 5, 0, 0, tzinfo=plus5))
        self.assertEqual(
            got_edge.astimezone(timezone.utc),
            datetime(1, 1, 1, 0, 0, 0, tzinfo=timezone.utc),
        )

        # 3. Genuine underflow (+60m -> true 0000-12-31T21:00:00Z) still clamps cleanly
        got_under = _compute_ack_deadline(now_y1, timedelta(minutes=60))
        self.assertEqual(got_under, datetime(1, 1, 1, 5, 0, 0, tzinfo=plus5))
        self.assertEqual(
            got_under.astimezone(timezone.utc),
            datetime(1, 1, 1, 0, 0, 0, tzinfo=timezone.utc),
        )

        # 4. Year-0001 ZoneInfo positive offset (+1440m) preserves ZoneInfo cleanly
        tokyo = ZoneInfo("Asia/Tokyo")
        now_tokyo = datetime(1, 1, 1, 1, 0, 0, tzinfo=tokyo)
        got_tokyo = _compute_ack_deadline(now_tokyo, timedelta(minutes=1440))
        self.assertIs(got_tokyo.tzinfo, tokyo)
        self.assertEqual(got_tokyo.year, 1)
        self.assertEqual(got_tokyo.month, 1)
        self.assertEqual(got_tokyo.day, 2)
        self.assertEqual(got_tokyo.hour, 1)
        self.assertIsNotNone(got_tokyo.astimezone(timezone.utc))

        # 5. Year-9999 negative-offset overflow & _UNGOVERNED_ACK fallback preserved
        minus5 = timezone(timedelta(hours=-5))
        now_y9999_fit = datetime(9999, 12, 31, 18, 50, 0, tzinfo=minus5)
        got_fit = _compute_ack_deadline(now_y9999_fit, timedelta(minutes=15))
        self.assertEqual(got_fit, datetime(9999, 12, 31, 18, 55, 0, tzinfo=minus5))
        self.assertEqual(
            got_fit.astimezone(timezone.utc),
            datetime(9999, 12, 31, 23, 55, 0, tzinfo=timezone.utc),
        )

        now_y9999_ovf = datetime(9999, 12, 31, 22, 0, 0, tzinfo=minus5)
        got_ovf = _compute_ack_deadline(now_y9999_ovf, timedelta(minutes=15))
        self.assertEqual(
            got_ovf.astimezone(timezone.utc),
            datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
        )


if __name__ == "__main__":
    unittest.main()
