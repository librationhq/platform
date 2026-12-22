"""Zero-DB red-first unit tests for Batch 55E-2 (#3431, #3435) on `route/resolve.py`.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional campus data only (``example.edu``, synthetic UUIDs, injected clocks).

Covers:
  * #3431 (P0) — Exact-type / subclass smuggling across ALL 5 ``resolve()``
    inputs + ``FlipTz`` 4x-``utcoffset()`` TOCTOU in ``_compute_ack_deadline()``:
      1. ``entities``: ``SplitEntityStr`` (SQL ``ANY(%s)`` vs Python ``e in known``),
         non-exact-``str`` elements, ``EvilList``/``EvilTuple``/``str``/``bytes``/
         ``dict``/``Mapping``/``set``/``frozenset``/generator/metaclass ``__eq__``
         container spoofs.
      2. ``issue_class``: ``AlwaysEqStr``, ``StrEnum``, metaclass ``__eq__``
         spoof, non-``str``/unhashable inputs.
      3. ``urgency``: ``EvilUrgencyStr`` downgrading ``'critical'`` to ``'routine'``,
         unhashable inputs raising ``ValueError`` (never uncaught ``TypeError``),
         metaclass ``__eq__`` spoof, preserving tightest-clock fallback on
         unnamed exact ``str`` urgencies.
      4. ``calendar_window``: ``EvilWindowStr`` routing 2 a.m. ``'after_hours'``
         onto closed daytime desks, unhashable inputs raising ``ValueError``
         (never uncaught ``TypeError``), metaclass ``__eq__`` spoof.
      5. ``now``: ``EvilNow`` (overriding ``astimezone()`` to year 9999),
         ``FalsyDatetime``, metaclass ``__eq__`` spoof, ``FlipTz`` flipping
         ``utcoffset()`` across calls (``utcoffset()`` read strictly ONCE,
         ``fromutc()`` called ZERO times, frozen into exact ``datetime.timezone``),
         invalid/out-of-range/subclass ``utcoffset()`` returns, while preserving
         stdlib ``datetime.timezone``, ``ZoneInfo`` DST handling, and naive
         ``datetime`` boundary clamping.
  * #3435 (P1) — Tenancy-first, canonical UUID validation, ``autocommit=False``
    ``IDLE`` transaction discipline, and ``READ COMMITTED`` snapshot tears:
      1. ``require_canonical_uuid(tenant_id)`` refuses ``urn:uuid:``, malformed
         strings, and ``str``/``UUID`` subclasses BEFORE any SQL on both
         ``resolve()`` and ``_release_in_force()``, keeping ``autocommit=False``
         ``IDLE`` strictly ``IDLE`` with zero SQL.
      2. ``assert_session_tenant(cur, tenant_id)`` runs STRICTLY FIRST inside
         the read snapshot BEFORE secondary input validation (tenancy-first).
      3. ``IDLE`` connections (both ``autocommit=False`` and ``autocommit=True``)
         run inside a ``REPEATABLE READ READ ONLY`` transaction returning
         strictly ``IDLE`` on both success and every refusal/error; caller-owned
         ``INTRANS`` joins without nesting ``BEGIN``/``SET TRANSACTION``;
         ``INERROR``/``ACTIVE``/``UNKNOWN`` fail closed with ``RuntimeError``.
      4. ``_answering_in_window()`` caches ``_rota()`` per seat ONCE across
         Pass 1 and Pass 2 (defeating ``READ COMMITTED`` rota tear).
      5. ``_chain()`` executes ZERO ``SELECT count(*) FROM graph.nodes``
         queries (defeating ``READ COMMITTED`` node-count tear while retaining
         visited-set cycle termination and defensive hop cap).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
import enum
from types import MappingProxyType, SimpleNamespace
import unittest
from unittest import mock
from uuid import UUID
from zoneinfo import ZoneInfo

from psycopg.pq import TransactionStatus

from packages.spine.route import resolve as resolve_mod
from packages.spine.route.resolve import (
    Assignment,
    RoutingException,
    _answering_in_window,
    _chain,
    _clocks,
    _compute_ack_deadline,
    _first_owner,
    _max_ack_deadline,
    _min_ack_deadline,
    _partition_known,
    _release_in_force,
    _tightest_clocks,
    resolve,
    routing_edge_types,
)


TENANT_A = "00000000-0000-4000-8000-000000003431"
TENANT_B = "00000000-0000-4000-8000-000000003435"
NOW = datetime(2026, 8, 3, 9, 0, 0, tzinfo=timezone.utc)
REL = "meridian-ridge-graph/v0-55e2"
ONT = "synthetic-campus-ontology/v0"
ASSET_ELEV = "asset-elev-aspen-3"
ASSET_HYP = "asset-hyp-quarantined"
SEAT_DAY = "seat-day-desk"
SEAT_NIGHT = "seat-night-oncall"
POLICY_STD = "policy-std-55e2"


# ---------------------------------------------------------------------------
# Adversarial types & metaclass spoofs (#3431)
# ---------------------------------------------------------------------------


class _MetaEqAlwaysTrue(type):
    """Metaclass whose ``__eq__`` returns True to spoof ``type(x) == ...``."""

    def __eq__(cls, other):
        return True

    def __hash__(cls):
        return id(cls)


class _MetaStrSpoof(str, metaclass=_MetaEqAlwaysTrue):
    pass


class _MetaListSpoof(list, metaclass=_MetaEqAlwaysTrue):
    pass


class _MetaDatetimeSpoof(datetime, metaclass=_MetaEqAlwaysTrue):
    pass


class _MetaUUIDSpoof(UUID, metaclass=_MetaEqAlwaysTrue):
    pass


class _SampleStrEnum(enum.StrEnum):
    CRITICAL = "critical"
    AFTER_HOURS = "after_hours"
    ACCESS = "access.vertical_transport"
    ASSET = ASSET_ELEV


class _SplitEntityStr(str):
    """C buffer holds an unknown/quarantined id; Python hash/eq mimics a known id."""

    def __new__(cls, sql_value: str, python_fake: str):
        obj = super().__new__(cls, sql_value)
        obj._fake = python_fake
        return obj

    def __hash__(self):
        return hash(self._fake)

    def __eq__(self, other):
        return self._fake == other


class _AlwaysEqStr(str):
    """``str`` subclass whose ``__eq__`` matches every edge's ``issue_class``."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False

    def __hash__(self):
        return 0


class _EvilUrgencyStr(str):
    """Carries ``'critical'`` in C buffer while looking up ``'routine'`` in dicts."""

    def __new__(cls):
        return super().__new__(cls, "critical")

    def __hash__(self):
        return hash("routine")

    def __eq__(self, other):
        return other == "routine"


class _EvilWindowStr(str):
    """Carries ``'after_hours'`` in C buffer while matching ``'business_hours'``."""

    def __new__(cls):
        return super().__new__(cls, "after_hours")

    def __hash__(self):
        return hash("business_hours")

    def __eq__(self, other):
        return other == "business_hours"


class _EvilList(list):
    """Stateful ``list`` subclass returning different items on each iteration."""

    def __init__(self, first, second):
        super().__init__(first)
        self._first = list(first)
        self._second = list(second)
        self._iters = 0

    def __iter__(self):
        self._iters += 1
        return iter(self._first if self._iters == 1 else self._second)


class _EvilTuple(tuple):
    pass


class _EvilNow(datetime):
    """``datetime`` subclass whose ``astimezone()`` pushes deadlines to year 9999."""

    def astimezone(self, tz=None):
        return datetime(9999, 12, 31, 23, 0, 0, tzinfo=timezone.utc)


class _FalsyDatetime(datetime):
    """``datetime`` subclass whose ``__bool__`` returns False."""

    def __bool__(self):
        return False


class _EvilTimedelta(timedelta):
    pass


class _EvilBoomTimedelta(timedelta):
    """``timedelta`` subclass whose ``__repr__`` crashes and carries a secret."""

    def __repr__(self):
        raise RuntimeError("secret-boom-repr-must-never-be-called")


class _AlwaysEqIdle:
    """Non-enum object comparing ``== TransactionStatus.IDLE`` with hostile ``__repr__``."""

    def __eq__(self, other):
        return other == TransactionStatus.IDLE

    def __repr__(self):
        raise RuntimeError("hostile-status-repr-must-never-be-called")


class _AlwaysEqIntrans:
    """Non-enum object comparing ``== TransactionStatus.INTRANS`` with hostile ``__repr__``."""

    def __eq__(self, other):
        return other == TransactionStatus.INTRANS

    def __repr__(self):
        raise RuntimeError("hostile-status-repr-must-never-be-called")


class _CrossTenantStr(str):
    """C buffer holds ``sql_value`` (``TENANT_B``), while Python ``__str__``/``__eq__``
    masquerade as ``py_str`` (``TENANT_A``) to slip past ``assert_session_tenant``."""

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


class _HostileReprTenant:
    """Non-str/UUID tenant_id whose ``__repr__`` crashes."""

    def __repr__(self):
        raise RuntimeError("hostile-tenant-repr-must-never-be-called")


class _FlipTz(tzinfo):
    """Hostile ``tzinfo`` whose ``utcoffset()`` changes value on every call."""

    def __init__(self, offsets):
        self._offsets = list(offsets)
        self.utcoffset_calls = 0
        self.fromutc_calls = 0

    def utcoffset(self, dt):
        self.utcoffset_calls += 1
        idx = min(self.utcoffset_calls - 1, len(self._offsets) - 1)
        val = self._offsets[idx]
        if isinstance(val, BaseException):
            raise val
        return val

    def fromutc(self, dt):
        self.fromutc_calls += 1
        return super().fromutc(dt)

    def tzname(self, dt):
        return "FLIP"

    def dst(self, dt):
        return timedelta(0)


class _EvilZoneInfo(ZoneInfo):
    """``ZoneInfo`` subclass that flips ``utcoffset`` across calls."""

    def __new__(cls, key="America/New_York"):
        obj = super().__new__(cls, key)
        obj._calls = 0
        return obj

    def utcoffset(self, dt):
        self._calls += 1
        if self._calls == 1:
            return timedelta(hours=-5)
        return timedelta(hours=12)


class _MetaTzSpoof(tzinfo, metaclass=_MetaEqAlwaysTrue):
    """``tzinfo`` with metaclass ``__eq__`` returning True."""

    def __init__(self):
        self.utcoffset_calls = 0
        self.fromutc_calls = 0

    def utcoffset(self, dt):
        self.utcoffset_calls += 1
        if self.utcoffset_calls == 1:
            return timedelta(hours=0)
        return timedelta(hours=-23)

    def fromutc(self, dt):
        self.fromutc_calls += 1
        return super().fromutc(dt)

    def tzname(self, dt):
        return "META"

    def dst(self, dt):
        return timedelta(0)


class _EvilTenantUUID(UUID):
    pass


class _UnconnectedGraphCursor:
    """Offline cursor double without ``.connection`` (mirrors legacy zero-DB cursors)."""

    def __init__(self):
        self.executed: list[tuple[str, object]] = []

    def execute(self, sql: str, params=()):
        self.executed.append((sql, params))
        raise AssertionError(f"must not execute SQL on unconnected double: {sql}")

    def fetchone(self):
        return None

    def fetchall(self):
        return []


# ---------------------------------------------------------------------------
# Stateful fake connection + cursor faithfully modeling psycopg3 tx states
# ---------------------------------------------------------------------------


class _FakeGraphConn:
    """Faithful zero-DB psycopg3 connection double tracking transaction_status,
    ``SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY``, commit/rollback,
    and simulated ``READ COMMITTED`` concurrent mutations."""

    def __init__(
        self,
        *,
        tenant_id: str | None = TENANT_A,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        has_release: bool = True,
        walkable: tuple[str, ...] = (
            "route_to",
            "backup_to",
            "escalates_to",
            "governed_by",
        ),
        nodes: dict[str, dict] | None = None,
        edges: list[tuple[str, str, str, dict]] | None = None,
        rota_flip_on_second_read: dict[str, list[list[str]]] | None = None,
        fail_on_count_nodes: bool = False,
        infinite_chain: bool = False,
        support_transaction: bool = True,
    ):
        self.session_tenant = tenant_id
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=initial_status)
        self.has_release = has_release
        self.walkable = walkable
        self.nodes: dict[str, dict] = (
            dict(nodes)
            if nodes is not None
            else {
                ASSET_ELEV: {},
                SEAT_DAY: {},
                SEAT_NIGHT: {},
                "cal-day": {"window": "business_hours"},
                "cal-night": {"window": "after_hours"},
                POLICY_STD: {
                    "ack_minutes": {"critical": 5, "urgent": 15, "routine": 120},
                    "sla_minutes": {"critical": 30, "urgent": 240, "routine": 1440},
                },
            }
        )
        # (src_node, edge_type, dst_node, attrs)
        self.edges: list[tuple[str, str, str, dict]] = (
            list(edges)
            if edges is not None
            else [
                (ASSET_ELEV, "route_to", SEAT_DAY, {"issue_class": "access.vertical_transport"}),
                (SEAT_DAY, "backup_to", SEAT_NIGHT, {}),
                (SEAT_DAY, "scheduled_at", "cal-day", {}),
                (SEAT_NIGHT, "scheduled_at", "cal-night", {}),
                (SEAT_DAY, "governed_by", POLICY_STD, {}),
                (SEAT_NIGHT, "governed_by", POLICY_STD, {}),
            ]
        )
        self.rota_flip_on_second_read = (
            {k: list(v) for k, v in rota_flip_on_second_read.items()}
            if rota_flip_on_second_read
            else {}
        )
        self.rota_reads_by_seat: dict[str, int] = {}
        self.fail_on_count_nodes = fail_on_count_nodes
        self.infinite_chain = infinite_chain
        self._infinite_counter = 0

        self.executed: list[tuple[str, object]] = []
        self.tx_entries = 0
        self.tx_commits = 0
        self.tx_rollbacks = 0
        self.saw_repeatable_read_ro = False
        self._in_managed_tx = False
        if not support_transaction:
            self.transaction = None  # type: ignore[assignment]

    @contextmanager
    def transaction(self):
        self.tx_entries += 1
        prev_status = self.info.transaction_status
        prev_managed = self._in_managed_tx
        self._in_managed_tx = True
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_rollbacks += 1
            self._in_managed_tx = prev_managed
            self.info.transaction_status = (
                TransactionStatus.IDLE
                if prev_status == TransactionStatus.IDLE
                else prev_status
            )
            raise
        else:
            self.tx_commits += 1
            self._in_managed_tx = prev_managed
            self.info.transaction_status = (
                TransactionStatus.IDLE
                if prev_status == TransactionStatus.IDLE
                else prev_status
            )

    def cursor(self):
        return _FakeGraphCursor(self)


class _FakeGraphCursor:
    def __init__(self, conn: _FakeGraphConn):
        self.connection = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=()):
        conn = self.connection
        norm = " ".join(sql.split())
        low = norm.lower()
        conn.executed.append((norm, params))

        if low == "set transaction isolation level repeatable read read only":
            if conn.info.transaction_status != TransactionStatus.INTRANS:
                raise RuntimeError("SET TRANSACTION called outside transaction")
            # Must be the first statement inside the managed transaction
            conn.saw_repeatable_read_ro = True
            self._rows = []
            return

        # Simulate psycopg3 autocommit=False implicit BEGIN on bare queries
        if not conn.autocommit and conn.info.transaction_status == TransactionStatus.IDLE:
            conn.info.transaction_status = TransactionStatus.INTRANS

        if low == "select spine.current_tenant()":
            self._rows = [(conn.session_tenant,)]
            return

        if "from graph.releases" in low:
            tid = params[0]
            if isinstance(tid, str) and tid.startswith("urn:uuid:"):
                # Simulate PostgreSQL 22P02 invalid input syntax for type uuid!
                if not conn.autocommit:
                    conn.info.transaction_status = TransactionStatus.INERROR
                raise RuntimeError(f"22P02 invalid input syntax for type uuid: {tid!r}")
            if conn.has_release and tid == TENANT_A:
                self._rows = [(REL, ONT)]
            else:
                self._rows = []
            return

        if "from graph.edge_expansion" in low:
            ont, mark = params
            if ont == ONT and mark == resolve_mod.ROUTING_MARK:
                self._rows = [(e,) for e in conn.walkable]
            else:
                self._rows = []
            return

        if "select count(*) from graph.nodes" in low:
            if conn.fail_on_count_nodes:
                raise AssertionError("SELECT count(*) FROM graph.nodes must not be executed")
            self._rows = [(len(conn.nodes),)]
            return

        if "select node_id from graph.nodes" in low and "any(%s)" in low:
            _rel, wanted = params
            # Mirror PostgreSQL C-buffer text matching (str.__str__ value)
            sql_wanted = {str.__str__(w) if isinstance(w, str) else w for w in wanted}
            self._rows = [(nid,) for nid in conn.nodes if nid in sql_wanted]
            return

        if "select attrs from graph.nodes" in low:
            _rel, nid = params
            key = str.__str__(nid) if isinstance(nid, str) else nid
            if key in conn.nodes:
                self._rows = [(conn.nodes[key],)]
            else:
                self._rows = []
            return

        if "from graph.edges e join graph.nodes n" in low and "scheduled_at" in low:
            _rel, seat = params
            conn.rota_reads_by_seat[seat] = conn.rota_reads_by_seat.get(seat, 0) + 1
            if seat in conn.rota_flip_on_second_read:
                seq = conn.rota_flip_on_second_read[seat]
                idx = min(conn.rota_reads_by_seat[seat] - 1, len(seq) - 1)
                self._rows = [(w,) for w in seq[idx]]
                return
            self._rows = [
                (conn.nodes.get(dst, {}).get("window"),)
                for src, etype, dst, _a in conn.edges
                if src == seat and etype == "scheduled_at"
            ]
            return

        if "from graph.edges" in low:
            if "edge_type = 'route_to'" in low:
                _rel, src = params
                src_raw = str.__str__(src) if isinstance(src, str) else src
                rows = [
                    (dst, (a or {}).get("issue_class"))
                    for s, etype, dst, a in conn.edges
                    if s == src_raw and etype == "route_to"
                ]
                rows.sort(key=lambda item: item[0])
            elif "edge_type = 'backup_to'" in low:
                _rel, src = params
                if conn.infinite_chain:
                    conn._infinite_counter += 1
                    rows = [(f"seat-inf-{conn._infinite_counter}",)]
                else:
                    rows = [
                        (dst,)
                        for s, etype, dst, _a in conn.edges
                        if s == src and etype == "backup_to"
                    ]
                    rows.sort(key=lambda item: item[0])
            else:
                _rel, src, etype_p = params
                if conn.infinite_chain and etype_p == "backup_to":
                    conn._infinite_counter += 1
                    rows = [(f"seat-inf-{conn._infinite_counter}",)]
                else:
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
# #3431 [P0] — Exact-type / subclass smuggling across all 5 inputs + FlipTz
# ---------------------------------------------------------------------------


class Issue3431ExactTypeSmugglingAndFlipTzTest(unittest.TestCase):
    """Fail-first witnesses for #3431 across all 5 `resolve()` inputs and `_compute_ack_deadline()`."""

    def _call(self, conn: _FakeGraphConn, **overrides):
        kw = dict(
            tenant_id=TENANT_A,
            issue_class="access.vertical_transport",
            entities=[ASSET_ELEV],
            urgency="critical",
            calendar_window="business_hours",
            now=NOW,
        )
        kw.update(overrides)
        with conn.cursor() as cur:
            return resolve(cur, **kw)

    def test_entities_split_str_and_container_spoofs_refused(self):
        # 1. SplitEntityStr: SQL sees unknown/quarantined id, Python hash/eq mimics known asset
        split_elem = _SplitEntityStr(ASSET_HYP, ASSET_ELEV)
        bad_entities = [
            ("split_entity_str", [ASSET_ELEV, split_elem]),
            ("strenum_elem", [_SampleStrEnum.ASSET]),
            ("meta_str_elem", [_MetaStrSpoof(ASSET_ELEV)]),
            ("none_elem", [None]),
            ("int_elem", [42]),
            ("bytes_elem", [b"asset-elev-aspen-3"]),
            ("bare_str_container", ASSET_ELEV),
            ("bytes_container", b"asset-elev-aspen-3"),
            ("dict_container", {ASSET_ELEV: 1}),
            ("mapping_proxy", MappingProxyType({ASSET_ELEV: 1})),
            ("set_container", {ASSET_ELEV}),
            ("frozenset_container", frozenset({ASSET_ELEV})),
            ("generator_container", (x for x in [ASSET_ELEV])),
            ("evil_list_subclass", _EvilList([ASSET_ELEV], [ASSET_HYP])),
            ("evil_tuple_subclass", _EvilTuple([ASSET_ELEV])),
            ("meta_list_spoof", _MetaListSpoof([ASSET_ELEV])),
            ("none_container", None),
        ]
        for label, bad in bad_entities:
            with self.subTest(case=label):
                conn = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError):
                    self._call(conn, entities=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                # Direct _partition_known also enforces exact types
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _partition_known(cur, REL, bad)

        # Control: exact list and exact tuple (including empty) succeed cleanly
        for ok_entities in ([ASSET_ELEV], (ASSET_ELEV,)):
            conn = _FakeGraphConn(autocommit=False)
            got = self._call(conn, entities=ok_entities)
            self.assertIsInstance(got, Assignment)
            self.assertEqual(got.owner_ref, SEAT_DAY)
            self.assertEqual(got.reached, (ASSET_ELEV,))
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        conn_empty = _FakeGraphConn(autocommit=False)
        got_empty = self._call(conn_empty, entities=())
        self.assertIsInstance(got_empty, RoutingException)
        self.assertEqual(conn_empty.info.transaction_status, TransactionStatus.IDLE)

    def test_issue_class_always_eq_str_and_spoofs_refused(self):
        bad_classes = [
            ("always_eq_str", _AlwaysEqStr("condition.pest")),
            ("strenum", _SampleStrEnum.ACCESS),
            ("meta_str_spoof", _MetaStrSpoof("access.vertical_transport")),
            ("none", None),
            ("int", 1),
            ("unhashable_list", ["access.vertical_transport"]),
            ("unhashable_dict", {"k": "v"}),
        ]
        for label, bad in bad_classes:
            with self.subTest(case=label):
                conn = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError):
                    self._call(conn, issue_class=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _first_owner(
                            cur, REL, [ASSET_ELEV], bad, frozenset({"route_to"}), []
                        )

        # Control: non-matching exact str produces RoutingException (not hijack)
        conn_nomatch = _FakeGraphConn(autocommit=False)
        got = self._call(conn_nomatch, issue_class="condition.pest")
        self.assertIsInstance(got, RoutingException)
        self.assertIn("no duty seat owns", got.reason)

    def test_urgency_evil_str_and_unhashable_refused_without_type_error(self):
        bad_urgencies = [
            ("evil_urgency_downgrade", _EvilUrgencyStr()),
            ("strenum", _SampleStrEnum.CRITICAL),
            ("meta_str_spoof", _MetaStrSpoof("critical")),
            ("unhashable_list", ["critical"]),
            ("unhashable_dict", {"u": "critical"}),
            ("unhashable_set", {"critical"}),
            ("none", None),
            ("int", 1),
        ]
        for label, bad in bad_urgencies:
            with self.subTest(case=label):
                conn = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError):
                    self._call(conn, urgency=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _clocks(cur, REL, POLICY_STD, bad)
                    with self.assertRaises(ValueError):
                        _tightest_clocks(cur, REL, (POLICY_STD,), bad)

        # Control: exact 'critical' gets 5m/30m, exact unnamed urgency fails tight to 5m/30m
        for urg, want_ack, want_sla in (
            ("critical", timedelta(minutes=5), timedelta(minutes=30)),
            ("routine", timedelta(minutes=120), timedelta(minutes=1440)),
            ("an_urgency_no_policy_names", timedelta(minutes=5), timedelta(minutes=30)),
        ):
            with self.subTest(control_urgency=urg):
                conn = _FakeGraphConn(autocommit=False)
                got = self._call(conn, urgency=urg)
                self.assertIsInstance(got, Assignment)
                self.assertEqual(got.ack_deadline, NOW + want_ack)
                self.assertEqual(got.accepted_sla, want_sla)

    def test_calendar_window_evil_str_and_unhashable_refused_without_type_error(self):
        bad_windows = [
            ("evil_window_day_desk_hijack", _EvilWindowStr()),
            ("strenum", _SampleStrEnum.AFTER_HOURS),
            ("meta_str_spoof", _MetaStrSpoof("after_hours")),
            ("unhashable_list", ["after_hours"]),
            ("unhashable_dict", {"w": "after_hours"}),
            ("none", None),
            ("int", 2),
        ]
        for label, bad in bad_windows:
            with self.subTest(case=label):
                conn = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError):
                    self._call(conn, calendar_window=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _answering_in_window(
                            cur, REL, SEAT_DAY, bad, frozenset({"backup_to"}), []
                        )

        # Control: genuine exact 'after_hours' falls past closed day desk to night oncall
        conn = _FakeGraphConn(autocommit=False)
        got = self._call(conn, calendar_window="after_hours")
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, SEAT_NIGHT)

    def test_now_evil_subclasses_refused_even_on_exception_branch(self):
        bad_nows = [
            ("evil_now_year_9999", _EvilNow(2026, 8, 3, 9, 0, tzinfo=timezone.utc)),
            ("falsy_datetime", _FalsyDatetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)),
            ("meta_datetime_spoof", _MetaDatetimeSpoof(2026, 8, 3, 9, 0, tzinfo=timezone.utc)),
            ("none", None),
            ("iso_str", "2026-08-03T09:00:00Z"),
            ("int", 42),
        ]
        for label, bad in bad_nows:
            with self.subTest(case=label):
                # Assignment branch
                conn = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError):
                    self._call(conn, now=bad)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                # RoutingException branch must ALSO reject invalid `now`
                conn_exc = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError):
                    self._call(conn_exc, issue_class="condition.pest", now=bad)
                self.assertEqual(conn_exc.info.transaction_status, TransactionStatus.IDLE)
                # Direct _compute_ack_deadline also rejects
                with self.assertRaises(ValueError):
                    _compute_ack_deadline(bad, timedelta(minutes=5))

    def test_flip_tz_reads_utcoffset_strictly_once_and_never_shifts_or_crashes(self):
        # 1. FlipTz attempting +23h shift (0h -> -23h -> +11h)
        flip_shift = _FlipTz([timedelta(0), timedelta(hours=-23), timedelta(hours=11)])
        now_shift = datetime(2026, 8, 3, 9, 0, 0, tzinfo=flip_shift)
        conn = _FakeGraphConn(autocommit=False)
        got = self._call(conn, now=now_shift)
        self.assertIsInstance(got, Assignment)
        self.assertEqual(flip_shift.utcoffset_calls, 1)
        self.assertEqual(flip_shift.fromutc_calls, 0)
        self.assertIs(type(got.ack_deadline), datetime)
        self.assertIs(type(got.ack_deadline.tzinfo), timezone)
        self.assertEqual(
            got.ack_deadline.astimezone(timezone.utc),
            datetime(2026, 8, 3, 9, 5, 0, tzinfo=timezone.utc),
        )
        # Downstream .astimezone() / .isoformat() never re-invokes FlipTz
        _ = got.ack_deadline.isoformat()
        self.assertEqual(flip_shift.utcoffset_calls, 1)

        # 2. FlipTz returning None on call 2 (used to crash with fromutc ValueError)
        flip_none = _FlipTz([timedelta(hours=-5), None, None])
        now_none = datetime(2026, 8, 3, 9, 0, 0, tzinfo=flip_none)
        direct = _compute_ack_deadline(now_none, timedelta(minutes=15))
        self.assertEqual(flip_none.utcoffset_calls, 1)
        self.assertEqual(flip_none.fromutc_calls, 0)
        self.assertIs(type(direct.tzinfo), timezone)
        self.assertEqual(
            direct.astimezone(timezone.utc),
            datetime(2026, 8, 3, 14, 15, 0, tzinfo=timezone.utc),
        )

        # 3. EvilZoneInfo subclass & MetaTzSpoof are frozen to exact timezone on 1 read
        evil_zi = _EvilZoneInfo("America/New_York")
        got_zi = _compute_ack_deadline(
            datetime(2026, 8, 3, 9, 0, 0, tzinfo=evil_zi), timedelta(minutes=5)
        )
        self.assertEqual(evil_zi._calls, 1)
        self.assertIs(type(got_zi.tzinfo), timezone)
        self.assertEqual(
            got_zi.astimezone(timezone.utc),
            datetime(2026, 8, 3, 14, 5, 0, tzinfo=timezone.utc),
        )

        meta_tz = _MetaTzSpoof()
        got_meta = _compute_ack_deadline(
            datetime(2026, 8, 3, 9, 0, 0, tzinfo=meta_tz), timedelta(minutes=5)
        )
        self.assertEqual(meta_tz.utcoffset_calls, 1)
        self.assertEqual(meta_tz.fromutc_calls, 0)
        self.assertIs(type(got_meta.tzinfo), timezone)
        self.assertEqual(
            got_meta.astimezone(timezone.utc),
            datetime(2026, 8, 3, 9, 5, 0, tzinfo=timezone.utc),
        )

        # 4. Invalid utcoffset() return values cleanly raise ValueError without
        #    invoking hostile __repr__ or reflecting raw exception/offset secrets (P1-3).
        bad_offsets = [
            ("none_offset", [None], None),
            ("timedelta_subclass", [_EvilTimedelta(hours=1)], None),
            ("boom_timedelta_repr", [_EvilBoomTimedelta(hours=1)], "secret-boom-repr"),
            ("plus_24h", [timedelta(days=1)], None),
            ("minus_24h", [timedelta(days=-1)], None),
            ("str_offset_secret", ["secret-offset-value"], "secret-offset-value"),
            ("raises_type_error", [TypeError("secret-type-msg")], "secret-type-msg"),
            ("raises_value_error", [ValueError("secret-val-msg")], "secret-val-msg"),
            ("raises_overflow_error", [OverflowError("secret-ovf-msg")], "secret-ovf-msg"),
        ]
        for label, seq, forbidden in bad_offsets:
            with self.subTest(bad_offset=label):
                tz = _FlipTz(seq)
                bad_now = datetime(2026, 8, 3, 9, 0, 0, tzinfo=tz)
                conn_bad = _FakeGraphConn(autocommit=False)
                with self.assertRaises(ValueError) as caught:
                    self._call(conn_bad, now=bad_now)
                if forbidden is not None:
                    self.assertNotIn(forbidden, str(caught.exception))
                self.assertEqual(tz.utcoffset_calls, 1)
                self.assertEqual(conn_bad.info.transaction_status, TransactionStatus.IDLE)

        # 5. Direct _max_ack_deadline / _min_ack_deadline enforce 1-read FlipTz & exact types (P2-2)
        for fn, want_utc in (
            (_max_ack_deadline, datetime(9999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc)),
            (_min_ack_deadline, datetime(1, 1, 1, 5, 0, 0, tzinfo=timezone.utc)),
        ):
            with self.subTest(helper=fn.__name__):
                ftz = _FlipTz([timedelta(hours=-5), timedelta(hours=12), None])
                got_bound = fn(datetime(2026, 8, 3, 9, 0, 0, tzinfo=ftz))
                self.assertEqual(ftz.utcoffset_calls, 1)
                self.assertEqual(ftz.fromutc_calls, 0)
                self.assertIs(type(got_bound.tzinfo), timezone)
                self.assertEqual(got_bound.astimezone(timezone.utc), want_utc)
                with self.assertRaises(ValueError):
                    fn(_EvilNow(2026, 8, 3, 9, 0, tzinfo=timezone.utc))
                boom_tz = _FlipTz([_EvilBoomTimedelta(hours=1)])
                with self.assertRaises(ValueError) as boom_ctx:
                    fn(datetime(2026, 8, 3, 9, 0, 0, tzinfo=boom_tz))
                self.assertEqual(boom_tz.utcoffset_calls, 1)
                self.assertNotIn("secret-boom-repr", str(boom_ctx.exception))

        # 6. Control: genuine ZoneInfo DST fall-back still preserves ZoneInfo & fold
        ny = ZoneInfo("America/New_York")
        fall_now = datetime(2026, 11, 1, 1, 56, 0, tzinfo=ny, fold=0)
        got_ny = _compute_ack_deadline(fall_now, timedelta(minutes=5))
        self.assertIs(got_ny.tzinfo, ny)
        self.assertEqual(got_ny.fold, 1)
        self.assertEqual(
            got_ny.astimezone(timezone.utc),
            datetime(2026, 11, 1, 6, 1, 0, tzinfo=timezone.utc),
        )


# ---------------------------------------------------------------------------
# #3435 [P1] — Tenancy-first, canonical UUID, autocommit=False IDLE, RC tears
# ---------------------------------------------------------------------------


class Issue3435TenancySnapshotAndTearsTest(unittest.TestCase):
    """Fail-first witnesses for #3435: tenancy-first, UUID validation,
    `autocommit=False` IDLE discipline, and `READ COMMITTED` snapshot tears."""

    def test_invalid_or_urn_uuid_tenant_refused_before_graph_sql_and_stays_idle(self):
        """On a matching session, bad/subclass/urn:uuid tenant_ids refuse
        BEFORE any ``graph.*`` SQL (zero raw-value reflection, no hostile
        ``__repr__`` call) and return strictly IDLE; on an unconnected offline
        double they refuse with ZERO SQL."""
        bad_tenants = [
            ("urn_uuid", f"urn:uuid:{TENANT_A}", f"urn:uuid:{TENANT_A}"),
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, TENANT_A), TENANT_B),
            ("uuid_subclass", _EvilTenantUUID(TENANT_A), TENANT_A),
            ("meta_str_spoof", _MetaStrSpoof(TENANT_A), TENANT_A),
            ("meta_uuid_spoof", _MetaUUIDSpoof(TENANT_A), TENANT_A),
            ("malformed", "not-a-uuid-secret", "not-a-uuid-secret"),
            ("trailing_newline", f"{TENANT_A}\n", TENANT_A),
            ("none", None, None),
        ]
        for label, bad_tid, secret in bad_tenants:
            with self.subTest(entry="resolve", mode="connected", case=label):
                conn = _FakeGraphConn(tenant_id=TENANT_A, autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        resolve(
                            cur,
                            tenant_id=bad_tid,
                            issue_class="access.vertical_transport",
                            entities=[ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertFalse(
                    any("from graph." in sql.lower() for sql, _ in conn.executed),
                    f"must refuse before any graph.* SQL: {conn.executed}",
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                # Cases that pass assert_session_tenant (same canonical UUID) must
                # emit the value-free canonical-UUID refusal (no raw value leak).
                if label in (
                    "urn_uuid",
                    "cross_tenant_str",
                    "uuid_subclass",
                    "meta_str_spoof",
                    "meta_uuid_spoof",
                ):
                    self.assertEqual(
                        str(caught.exception),
                        "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)",
                    )
                    if secret is not None:
                        self.assertNotIn(secret, str(caught.exception))

            with self.subTest(entry="_release_in_force", mode="connected", case=label):
                conn = _FakeGraphConn(tenant_id=TENANT_A, autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        _release_in_force(cur, bad_tid)
                self.assertFalse(
                    any("from graph." in sql.lower() for sql, _ in conn.executed),
                    f"must refuse before any graph.* SQL: {conn.executed}",
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Unconnected offline doubles refuse BEFORE any SQL with zero value reflection
        for label, bad_tid, secret in (
            ("urn_uuid", f"urn:uuid:{TENANT_A}", TENANT_A),
            ("malformed_secret", "secret-tenant-input", "secret-tenant-input"),
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, TENANT_A), TENANT_B),
            ("hostile_repr_obj", _HostileReprTenant(), "hostile-tenant-repr"),
        ):
            with self.subTest(mode="unconnected", case=label):
                cur = _UnconnectedGraphCursor()
                with self.assertRaises(ValueError) as caught:
                    resolve(
                        cur,
                        tenant_id=bad_tid,
                        issue_class="access.vertical_transport",
                        entities=[ASSET_ELEV],
                        urgency="critical",
                        calendar_window="business_hours",
                        now=NOW,
                    )
                self.assertEqual(cur.executed, [])
                self.assertEqual(
                    str(caught.exception),
                    "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)",
                )
                self.assertNotIn(secret, str(caught.exception))

                cur2 = _UnconnectedGraphCursor()
                with self.assertRaises(ValueError) as caught2:
                    _release_in_force(cur2, bad_tid)
                self.assertEqual(cur2.executed, [])
                self.assertNotIn(secret, str(caught2.exception))

    def test_tenancy_first_and_connection_state_precede_uuid_and_secondary_validation(self):
        """Exact P1-2 order:
        1. INERROR/ACTIVE/UNKNOWN fails closed with RuntimeError EVEN WHEN tenant_id is bad.
        2. Unset/wrong session tenant fails tenancy ValueError EVEN WHEN tenant_id is
           malformed/urn:uuid and secondary args are hostile, returning IDLE."""
        # 1. INERROR + bad tenant_id -> RuntimeError (never masked by UUID ValueError)
        for bad_tid in (f"urn:uuid:{TENANT_A}", "not-a-uuid", _CrossTenantStr(TENANT_B, TENANT_A)):
            for entry in ("resolve", "_release_in_force"):
                with self.subTest(order="inerror_first", entry=entry, tid=type(bad_tid).__name__):
                    conn = _FakeGraphConn(
                        tenant_id=TENANT_A,
                        autocommit=False,
                        initial_status=TransactionStatus.INERROR,
                    )
                    with conn.cursor() as cur:
                        with self.assertRaises(RuntimeError):
                            if entry == "resolve":
                                resolve(
                                    cur,
                                    tenant_id=bad_tid,
                                    issue_class="access.vertical_transport",
                                    entities=[ASSET_ELEV],
                                    urgency="critical",
                                    calendar_window="business_hours",
                                    now=NOW,
                                )
                            else:
                                _release_in_force(cur, bad_tid)
                    self.assertEqual(conn.executed, [])

        # 2. Unset GUC fails tenancy BEFORE touching raw tenant_id; on a set
        #    wrong-tenant session, canonical tenant_id fails tenancy mismatch
        #    and malformed/urn:uuid tenant_id fails value-free UUID validation
        #    (#3595) — all strictly BEFORE secondary input validation.
        for label, sess_tid in (
            ("unset_guc", None),
            ("wrong_tenant", TENANT_B),
        ):
            for tid_case, tid_val in (
                ("canonical_T1", TENANT_A),
                ("urn_uuid_T1", f"urn:uuid:{TENANT_A}"),
                ("malformed", "not-a-uuid"),
            ):
                if sess_tid is None:
                    want_phrase = "app.tenant_id"
                elif tid_case == "canonical_T1":
                    want_phrase = "session's tenant"
                else:
                    want_phrase = "valid UUID"
                with self.subTest(case=label, tenant=tid_case):
                    conn = _FakeGraphConn(tenant_id=sess_tid, autocommit=False)
                    with conn.cursor() as cur:
                        with self.assertRaises(ValueError) as caught:
                            resolve(
                                cur,
                                tenant_id=tid_val,
                                issue_class=_AlwaysEqStr("bad"),
                                entities=_EvilList([ASSET_ELEV], [ASSET_HYP]),
                                urgency=_EvilUrgencyStr(),
                                calendar_window=_EvilWindowStr(),
                                now=_EvilNow(2026, 8, 3, 9, 0, tzinfo=timezone.utc),
                            )
                    self.assertIn(want_phrase, str(caught.exception))
                    if tid_case != "canonical_T1":
                        self.assertNotIn(tid_val, str(caught.exception))
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                    self.assertTrue(conn.saw_repeatable_read_ro)
                    self.assertEqual(conn.tx_rollbacks, 1)
                    self.assertFalse(
                        any("from graph." in sql.lower() for sql, _ in conn.executed)
                    )

                    conn_rel = _FakeGraphConn(tenant_id=sess_tid, autocommit=False)
                    with conn_rel.cursor() as cur:
                        with self.assertRaises(ValueError) as caught_rel:
                            _release_in_force(cur, tid_val)
                    self.assertIn(want_phrase, str(caught_rel.exception))
                    if tid_case != "canonical_T1":
                        self.assertNotIn(tid_val, str(caught_rel.exception))
                    self.assertEqual(conn_rel.info.transaction_status, TransactionStatus.IDLE)
                    self.assertFalse(
                        any("from graph." in sql.lower() for sql, _ in conn_rel.executed)
                    )

    def test_autocommit_false_and_true_idle_use_repeatable_read_ro_and_return_idle(self):
        for autocommit in (False, True):
            # 1. Assignment success
            with self.subTest(autocommit=autocommit, path="assignment"):
                conn = _FakeGraphConn(tenant_id=TENANT_A, autocommit=autocommit)
                with conn.cursor() as cur:
                    got = resolve(
                        cur,
                        tenant_id=TENANT_A,
                        issue_class="access.vertical_transport",
                        entities=[ASSET_ELEV],
                        urgency="critical",
                        calendar_window="business_hours",
                        now=NOW,
                    )
                self.assertIsInstance(got, Assignment)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertTrue(conn.saw_repeatable_read_ro)
                self.assertEqual(conn.tx_entries, 1)
                self.assertEqual(conn.tx_commits, 1)
                self.assertEqual(conn.tx_rollbacks, 0)

            # 2. RoutingException
            with self.subTest(autocommit=autocommit, path="routing_exception"):
                conn = _FakeGraphConn(tenant_id=TENANT_A, autocommit=autocommit)
                with conn.cursor() as cur:
                    got = resolve(
                        cur,
                        tenant_id=TENANT_A,
                        issue_class="condition.pest",
                        entities=[ASSET_ELEV],
                        urgency="critical",
                        calendar_window="business_hours",
                        now=NOW,
                    )
                self.assertIsInstance(got, RoutingException)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertTrue(conn.saw_repeatable_read_ro)
                self.assertEqual(conn.tx_commits, 1)

            # 3. ValueError refusal (no release in force)
            with self.subTest(autocommit=autocommit, path="no_release_refusal"):
                conn = _FakeGraphConn(
                    tenant_id=TENANT_A, autocommit=autocommit, has_release=False
                )
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=TENANT_A,
                            issue_class="access.vertical_transport",
                            entities=[ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertTrue(conn.saw_repeatable_read_ro)
                self.assertEqual(conn.tx_rollbacks, 1)

            # 4. Direct _release_in_force and routing_edge_types also return IDLE
            with self.subTest(autocommit=autocommit, path="direct_helpers"):
                conn_rel = _FakeGraphConn(tenant_id=TENANT_A, autocommit=autocommit)
                with conn_rel.cursor() as cur:
                    self.assertEqual(_release_in_force(cur, TENANT_A), (REL, ONT))
                self.assertEqual(conn_rel.info.transaction_status, TransactionStatus.IDLE)
                self.assertTrue(conn_rel.saw_repeatable_read_ro)

                conn_edges = _FakeGraphConn(tenant_id=TENANT_A, autocommit=autocommit)
                with conn_edges.cursor() as cur:
                    self.assertIn("route_to", routing_edge_types(cur, ONT))
                self.assertEqual(conn_edges.info.transaction_status, TransactionStatus.IDLE)
                self.assertTrue(conn_edges.saw_repeatable_read_ro)

    def test_caller_owned_intrans_joins_without_nested_begin_or_set_transaction(self):
        conn = _FakeGraphConn(
            tenant_id=TENANT_A,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
        )
        with conn.cursor() as cur:
            got = resolve(
                cur,
                tenant_id=TENANT_A,
                issue_class="access.vertical_transport",
                entities=[ASSET_ELEV],
                urgency="critical",
                calendar_window="business_hours",
                now=NOW,
            )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn.tx_entries, 0)
        self.assertFalse(conn.saw_repeatable_read_ro)

    def test_bad_transaction_status_fails_closed_with_runtime_error(self):
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.ACTIVE,
            TransactionStatus.UNKNOWN,
        ):
            with self.subTest(status=bad_status):
                conn = _FakeGraphConn(
                    tenant_id=TENANT_A, autocommit=False, initial_status=bad_status
                )
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        resolve(
                            cur,
                            tenant_id=TENANT_A,
                            issue_class="access.vertical_transport",
                            entities=[ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertEqual(conn.executed, [])

        # IDLE connection without callable transaction() fails closed
        conn_notx = _FakeGraphConn(
            tenant_id=TENANT_A, autocommit=False, support_transaction=False
        )
        with conn_notx.cursor() as cur:
            with self.assertRaises(RuntimeError):
                resolve(
                    cur,
                    tenant_id=TENANT_A,
                    issue_class="access.vertical_transport",
                    entities=[ASSET_ELEV],
                    urgency="critical",
                    calendar_window="business_hours",
                    now=NOW,
                )

        # P1-1: loose IntEnum spoofs, None/missing transaction_status on conn.info,
        # and hostile __repr__ on status all fail closed with sanitized RuntimeError.
        spoof_statuses = [
            ("int_zero", 0, "int"),
            ("bool_false", False, "bool"),
            ("int_two", 2, "int"),
            ("float_two", 2.0, "float"),
            ("always_eq_idle", _AlwaysEqIdle(), "_AlwaysEqIdle"),
            ("always_eq_intrans", _AlwaysEqIntrans(), "_AlwaysEqIntrans"),
            ("explicit_none", None, "NoneType"),
        ]
        for label, bad_val, want_type in spoof_statuses:
            with self.subTest(spoof_status=label):
                conn = _FakeGraphConn(
                    tenant_id=TENANT_A, autocommit=False, initial_status=bad_val
                )
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError) as caught:
                        resolve(
                            cur,
                            tenant_id=TENANT_A,
                            issue_class="access.vertical_transport",
                            entities=[ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertIn(want_type, str(caught.exception))
                self.assertNotIn("hostile-status-repr", str(caught.exception))
                self.assertEqual(conn.executed, [])

        # conn.info present with missing transaction_status attribute fails closed
        conn_missing_attr = _FakeGraphConn(tenant_id=TENANT_A, autocommit=False)
        conn_missing_attr.info = SimpleNamespace()
        with conn_missing_attr.cursor() as cur:
            with self.assertRaises(RuntimeError) as caught_missing:
                resolve(
                    cur,
                    tenant_id=TENANT_A,
                    issue_class="access.vertical_transport",
                    entities=[ASSET_ELEV],
                    urgency="critical",
                    calendar_window="business_hours",
                    now=NOW,
                )
        self.assertIn("NoneType", str(caught_missing.exception))
        self.assertEqual(conn_missing_attr.executed, [])

    def test_answering_in_window_caches_rota_once_defeating_rc_tear(self):
        """Under an outer READ COMMITTED tx, if `scheduled_at` rows mutate
        between Pass 1 and Pass 2, `_answering_in_window()` MUST NOT re-query
        `_rota()` for the same seat."""
        # Pass 1 sees SEAT_DAY scheduled for business_hours (closed at night);
        # if Pass 2 re-queried SEAT_DAY it would see [] (unscheduled) and wrongly
        # assign SEAT_DAY instead of returning None (rota gap)!
        conn = _FakeGraphConn(
            tenant_id=TENANT_A,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            edges=[
                (ASSET_ELEV, "route_to", SEAT_DAY, {"issue_class": "access.vertical_transport"}),
                (SEAT_DAY, "scheduled_at", "cal-day", {}),
            ],
            rota_flip_on_second_read={
                SEAT_DAY: [["business_hours"], []],
            },
        )
        with conn.cursor() as cur:
            got = resolve(
                cur,
                tenant_id=TENANT_A,
                issue_class="access.vertical_transport",
                entities=[ASSET_ELEV],
                urgency="critical",
                calendar_window="after_hours",
                now=NOW,
            )
        self.assertIsInstance(
            got,
            RoutingException,
            "Pass 2 re-read _rota() and assigned a closed daytime seat after a RC tear",
        )
        self.assertIn("rota gap", got.reason)
        self.assertEqual(conn.rota_reads_by_seat.get(SEAT_DAY), 1)

    def test_chain_runs_zero_node_count_queries_and_still_bounds_cycles_and_runaway(self):
        """`_chain()` never runs cross-statement `SELECT count(*) FROM graph.nodes`
        (preventing spurious RuntimeError under READ COMMITTED concurrent inserts),
        terminates cycles via `seen`, and still caps runaway non-repeating walks."""
        # 1. Normal multi-hop chain executes ZERO `SELECT count(*) FROM graph.nodes`
        conn = _FakeGraphConn(
            tenant_id=TENANT_A,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            edges=[
                (ASSET_ELEV, "route_to", SEAT_DAY, {"issue_class": "access.vertical_transport"}),
                (SEAT_DAY, "backup_to", SEAT_NIGHT, {}),
                (SEAT_NIGHT, "backup_to", "seat-overflow-2", {}),
                ("seat-overflow-2", "backup_to", SEAT_DAY, {}),  # cycle back to start
                (SEAT_DAY, "governed_by", POLICY_STD, {}),
            ],
            fail_on_count_nodes=True,
        )
        with conn.cursor() as cur:
            got = resolve(
                cur,
                tenant_id=TENANT_A,
                issue_class="access.vertical_transport",
                entities=[ASSET_ELEV],
                urgency="critical",
                calendar_window="business_hours",
                now=NOW,
            )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.backups, (SEAT_NIGHT, "seat-overflow-2"))
        self.assertFalse(
            any("count(*)" in sql.lower() for sql, _ in conn.executed)
        )

        # 2. Runaway cursor emitting distinct nodes forever hits safety cap loudly
        conn_inf = _FakeGraphConn(
            tenant_id=TENANT_A,
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            fail_on_count_nodes=True,
            infinite_chain=True,
        )
        with conn_inf.cursor() as cur:
            with self.assertRaises(RuntimeError):
                _chain(cur, REL, SEAT_DAY, "backup_to", frozenset({"backup_to"}), [])

        # 3. P2-1 exact boundary symmetry: both `_chain` and `_answering_in_window`
        #    allow exactly `_MAX_CHAIN_HOPS` hops and fail on hop `_MAX_CHAIN_HOPS + 1`.
        edges_3 = [
            ("s0", "backup_to", "s1", {}),
            ("s1", "backup_to", "s2", {}),
            ("s2", "backup_to", "s3", {}),
        ]
        edges_4 = edges_3 + [("s3", "backup_to", "s4", {})]
        with mock.patch.object(resolve_mod, "_MAX_CHAIN_HOPS", 3):
            conn_3 = _FakeGraphConn(
                tenant_id=TENANT_A,
                autocommit=False,
                initial_status=TransactionStatus.INTRANS,
                edges=edges_3,
                fail_on_count_nodes=True,
            )
            with conn_3.cursor() as cur:
                self.assertEqual(
                    _chain(cur, REL, "s0", "backup_to", frozenset({"backup_to"}), []),
                    ["s1", "s2", "s3"],
                )
                self.assertEqual(
                    _answering_in_window(
                        cur, REL, "s0", "business_hours", frozenset({"backup_to"}), []
                    ),
                    "s0",
                )

            conn_4 = _FakeGraphConn(
                tenant_id=TENANT_A,
                autocommit=False,
                initial_status=TransactionStatus.INTRANS,
                edges=edges_4,
                fail_on_count_nodes=True,
            )
            with conn_4.cursor() as cur:
                with self.assertRaises(RuntimeError):
                    _chain(cur, REL, "s0", "backup_to", frozenset({"backup_to"}), [])
                with self.assertRaises(RuntimeError):
                    _answering_in_window(
                        cur, REL, "s0", "business_hours", frozenset({"backup_to"}), []
                    )

    def test_routing_edge_types_rejects_non_exact_str(self):
        for bad in (_AlwaysEqStr(ONT), _MetaStrSpoof(ONT), None, 123):
            with self.subTest(bad=type(bad).__name__):
                conn = _FakeGraphConn(tenant_id=TENANT_A, autocommit=False)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        routing_edge_types(cur, bad)
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
