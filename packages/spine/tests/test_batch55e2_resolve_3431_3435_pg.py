"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 55E-2 (#3431, #3435).

Exercises every hardened cure in ``packages/spine/route/resolve.py`` end-to-end
against real PostgreSQL 18 under restricted ``spine_app`` (``NOSUPERUSER
NOBYPASSRLS``) + ``FORCE RLS``:

  1. #3431 (P0) — Exact-type / subclass smuggling across ALL 5 ``resolve()``
     inputs + ``FlipTz`` single-read ``utcoffset()`` isolation:
       * ``entities``: ``SplitEntityStr`` cannot smuggle quarantined
         ``hypothesis`` nodes into ``reached`` or SQL ``ANY(%s)``; container
         subclasses / ``str`` / ``dict`` / ``set`` / metaclass spoofs refused.
       * ``issue_class``: ``AlwaysEqStr`` / metaclass spoof refused.
       * ``urgency``: ``EvilUrgencyStr`` cannot downgrade ``'critical'`` to
         ``'routine'``; unhashable raises ``ValueError`` (never ``TypeError``).
       * ``calendar_window``: ``EvilWindowStr`` cannot route ``'after_hours'``
         onto a closed daytime desk; unhashable raises ``ValueError``.
       * ``now``: ``EvilNow`` / ``FalsyDatetime`` / metaclass spoof refused;
         ``FlipTz`` reads ``utcoffset()`` strictly ONCE (0 ``fromutc()`` calls),
         frozen into exact ``datetime.timezone`` with no +23h shift or crash.
  2. #3435 (P1) — Tenancy-first, canonical UUID validation, ``autocommit=False``
     ``IDLE`` transaction discipline, and ``READ COMMITTED`` snapshot tears:
       * ``urn:uuid:``, malformed strings, and ``str``/``UUID`` subclasses
         refused with ``ValueError`` before SQL (never PG ``22P02`` / ``INERROR``),
         leaving ``autocommit=False`` strictly ``IDLE``.
       * Unset or wrong-tenant ``app.tenant_id`` fails tenancy STRICTLY FIRST
         before secondary argument validation, rolling back cleanly to ``IDLE``.
       * ``IDLE`` connections (both ``autocommit=False`` and ``autocommit=True``)
         enter ``REPEATABLE READ READ ONLY`` and return strictly ``IDLE`` on
         success and every refusal; caller-owned ``INTRANS`` joins cleanly;
         ``INERROR`` fails closed with ``RuntimeError``.
       * Real concurrent ``READ COMMITTED`` ``INSERT`` of a ``scheduled_at``
         edge between Pass 1 and Pass 2 of ``_answering_in_window()`` cannot
         cause Pass 2 to re-query ``_rota()`` and tear to ``RoutingException``
         (``_rota()`` cached per seat once, honoring ``spine.forbid_release_mutation()``).
       * ``_chain()`` terminates cycles cleanly without cross-statement
         ``SELECT count(*) FROM graph.nodes``.

Fictional campus data only (``example.edu``, synthetic UUIDs, injected clocks).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone, tzinfo
import enum
import pathlib
import sys
from types import MappingProxyType
import unittest
from unittest import mock
from uuid import UUID
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.route import resolve as resolve_mod  # noqa: E402
from packages.spine.route.resolve import (  # noqa: E402
    Assignment,
    RoutingException,
    _chain,
    _max_ack_deadline,
    _min_ack_deadline,
    _read_snapshot,
    _release_in_force,
    resolve,
    routing_edge_types,
)
from packages.spine.tests import db_util  # noqa: E402


T1 = db_util.TENANT
T2 = str(UUID("00000000-0000-4000-8000-0000000055e2"))
NOW = datetime(2026, 8, 21, 9, 0, 0, tzinfo=timezone.utc)
CLASS = "access.vertical_transport"
_PROV = Jsonb(
    {
        "source_document": "batch55e2-witness",
        "page": 0,
        "ingestion_run": "batch55e2",
    }
)


class _MetaEqAlwaysTrue(type):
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


class _SampleStrEnum(enum.StrEnum):
    CRITICAL = "critical"
    AFTER_HOURS = "after_hours"


class _SplitEntityStr(str):
    def __new__(cls, sql_value: str, python_fake: str):
        obj = super().__new__(cls, sql_value)
        obj._fake = python_fake
        return obj

    def __hash__(self):
        return hash(self._fake)

    def __eq__(self, other):
        return self._fake == other


class _AlwaysEqStr(str):
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False

    def __hash__(self):
        return 0


class _EvilUrgencyStr(str):
    def __new__(cls):
        return super().__new__(cls, "critical")

    def __hash__(self):
        return hash("routine")

    def __eq__(self, other):
        return other == "routine"


class _EvilWindowStr(str):
    def __new__(cls):
        return super().__new__(cls, "after_hours")

    def __hash__(self):
        return hash("business_hours")

    def __eq__(self, other):
        return other == "business_hours"


class _EvilList(list):
    def __init__(self, first, second):
        super().__init__(first)
        self._first = list(first)
        self._second = list(second)
        self._iters = 0

    def __iter__(self):
        self._iters += 1
        return iter(self._first if self._iters == 1 else self._second)


class _EvilNow(datetime):
    def astimezone(self, tz=None):
        return datetime(9999, 12, 31, 23, 0, 0, tzinfo=timezone.utc)


class _FalsyDatetime(datetime):
    def __bool__(self):
        return False


class _EvilBoomTimedelta(timedelta):
    def __repr__(self):
        raise RuntimeError("secret-boom-repr-must-never-be-called")


class _FlipTz(tzinfo):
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


class _CrossTenantStr(str):
    """C buffer holds ``sql_value`` (``T2``) while Python ``__str__``/``__eq__``
    masquerade as ``py_str`` (``T1``)."""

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


class _EvilTenantUUID(UUID):
    pass


class Batch55E2ResolveLivePG18Test(unittest.TestCase):
    """Live PG18 witnesses under restricted `spine_app` (`NOSUPERUSER NOBYPASSRLS`)."""

    LOGIN = "fix55e2_app_login"
    PASSWORD = "fix55e2-fictional-pass"

    ASSET_ELEV = "asset-55e2-elev"
    ASSET_HYP = "asset-55e2-hyp"
    ASSET_RC_TEAR = "asset-55e2-rctear"
    SEAT_DAY = "seat-55e2-day"
    SEAT_NIGHT = "seat-55e2-night"
    SEAT_OVERFLOW = "seat-55e2-overflow"
    SEAT_RC_TEAR = "seat-55e2-rctear"
    SEAT_CYC_A = "seat-55e2-cyc-a"
    SEAT_CYC_B = "seat-55e2-cyc-b"
    CAL_DAY = "cal-55e2-day"
    CAL_NIGHT = "cal-55e2-night"
    POLICY_STD = "policy-55e2-std"

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.su = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su.close)

        with cls.su.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T1,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")
            cur.execute(
                f"CREATE ROLE {cls.LOGIN} LOGIN PASSWORD '{cls.PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {cls.LOGIN}")
        cls.addClassCleanup(cls._drop_login)

        cls.app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{cls.LOGIN}:{cls.PASSWORD}@"
        )
        cls._seed_fixtures()

        # Verify restricted spine_app role has zero superuser / bypassrls privileges
        with psycopg.connect(cls.app_dsn, autocommit=True) as check_conn:
            with check_conn.cursor() as cur:
                cur.execute(
                    "SELECT rolsuper, rolbypassrls FROM pg_roles "
                    "WHERE rolname = CURRENT_USER"
                )
                assert cur.fetchone() == (False, False)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (cls.LOGIN,),
            )
            c.execute(f"DROP ROLE IF EXISTS {cls.LOGIN}")

    @classmethod
    def _node(
        cls,
        cur,
        tenant: str,
        release: str,
        node_id: str,
        node_type: str,
        attrs: dict | None = None,
        epistemic: str = "asserted_fact",
    ):
        if epistemic == "hypothesis":
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs, method_model, "
                "confidence, expiry) VALUES "
                "(%s,%s,%s,%s,%s,%s,'hypothesis',%s,%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (
                    tenant,
                    release,
                    cls.ontology,
                    node_id,
                    node_type,
                    node_id,
                    _PROV,
                    Jsonb(attrs or {}),
                    "claude-haiku-4-5/20251001",
                    0.65,
                    "2027-01-01T00:00:00+00:00",
                ),
            )
        else:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (
                    tenant,
                    release,
                    cls.ontology,
                    node_id,
                    node_type,
                    node_id,
                    epistemic,
                    _PROV,
                    Jsonb(attrs or {}),
                ),
            )

    @classmethod
    def _edge(
        cls,
        cur,
        tenant: str,
        release: str,
        edge_type: str,
        src: str,
        dst: str,
        attrs: dict | None = None,
    ):
        cur.execute(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, "
            "epistemic_class, provenance, attrs) VALUES "
            "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s) ON CONFLICT DO NOTHING",
            (
                tenant,
                release,
                cls.ontology,
                edge_type,
                src,
                dst,
                _PROV,
                Jsonb(attrs or {}),
            ),
        )

    @classmethod
    def _seed_fixtures(cls):
        with cls.su.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cls._node(cur, T1, cls.release, cls.ASSET_ELEV, "asset")
            cls._node(
                cur,
                T1,
                cls.release,
                cls.ASSET_HYP,
                "asset",
                epistemic="hypothesis",
            )
            cls._node(cur, T1, cls.release, cls.ASSET_RC_TEAR, "asset")
            for seat in (
                cls.SEAT_DAY,
                cls.SEAT_NIGHT,
                cls.SEAT_OVERFLOW,
                cls.SEAT_RC_TEAR,
                cls.SEAT_CYC_A,
                cls.SEAT_CYC_B,
            ):
                cls._node(cur, T1, cls.release, seat, "duty_seat")
            cls._node(
                cur,
                T1,
                cls.release,
                cls.CAL_DAY,
                "calendar_window",
                {"window": "business_hours"},
            )
            cls._node(
                cur,
                T1,
                cls.release,
                cls.CAL_NIGHT,
                "calendar_window",
                {"window": "after_hours"},
            )
            cls._node(
                cur,
                T1,
                cls.release,
                cls.POLICY_STD,
                "escalation_policy",
                {
                    "ack_minutes": {"critical": 5, "urgent": 15, "routine": 120},
                    "sla_minutes": {"critical": 30, "urgent": 240, "routine": 1440},
                },
            )
            cls._edge(
                cur,
                T1,
                cls.release,
                "route_to",
                cls.ASSET_ELEV,
                cls.SEAT_DAY,
                {"issue_class": CLASS},
            )
            cls._edge(
                cur,
                T1,
                cls.release,
                "route_to",
                cls.ASSET_HYP,
                cls.SEAT_DAY,
                {"issue_class": CLASS},
            )
            cls._edge(
                cur,
                T1,
                cls.release,
                "route_to",
                cls.ASSET_RC_TEAR,
                cls.SEAT_RC_TEAR,
                {"issue_class": CLASS},
            )
            cls._edge(cur, T1, cls.release, "backup_to", cls.SEAT_DAY, cls.SEAT_NIGHT)
            cls._edge(
                cur, T1, cls.release, "backup_to", cls.SEAT_NIGHT, cls.SEAT_OVERFLOW
            )
            cls._edge(cur, T1, cls.release, "backup_to", cls.SEAT_CYC_A, cls.SEAT_CYC_B)
            cls._edge(cur, T1, cls.release, "backup_to", cls.SEAT_CYC_B, cls.SEAT_CYC_A)
            cls._edge(
                cur, T1, cls.release, "scheduled_at", cls.SEAT_DAY, cls.CAL_DAY
            )
            cls._edge(
                cur, T1, cls.release, "scheduled_at", cls.SEAT_NIGHT, cls.CAL_NIGHT
            )
            cls._edge(
                cur, T1, cls.release, "governed_by", cls.SEAT_DAY, cls.POLICY_STD
            )
            cls._edge(
                cur, T1, cls.release, "governed_by", cls.SEAT_NIGHT, cls.POLICY_STD
            )

            # Second tenant (no graph release) for cross-tenant & no-release tests
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'zz-batch55e2', "
                "'Fictional Campus 55E2', true) ON CONFLICT DO NOTHING",
                (T2,),
            )

    def _app_conn(self, *, tenant_id: str | None = T1, autocommit: bool = False):
        conn = psycopg.connect(self.app_dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if tenant_id is not None:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
            if not autocommit:
                conn.commit()
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        return conn

    def test_pg18_3431_all_five_inputs_and_fliptz_defeated_under_spine_app(self):
        conn = self._app_conn(tenant_id=T1, autocommit=False)

        # 1. entities: SplitEntityStr, container subclasses, non-list/tuple, metaclass spoof
        for label, bad_entities in (
            ("split_entity_hyp", [self.ASSET_ELEV, _SplitEntityStr(self.ASSET_HYP, self.ASSET_ELEV)]),
            ("evil_list", _EvilList([self.ASSET_ELEV], [self.ASSET_HYP])),
            ("bare_str", self.ASSET_ELEV),
            ("dict", {self.ASSET_ELEV: 1}),
            ("mapping", MappingProxyType({self.ASSET_ELEV: 1})),
            ("set", {self.ASSET_ELEV}),
            ("meta_list", _MetaListSpoof([self.ASSET_ELEV])),
        ):
            with self.subTest(entities=label):
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=bad_entities,
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 2. issue_class: AlwaysEqStr & metaclass spoof refused
        for label, bad_cls in (
            ("always_eq", _AlwaysEqStr("condition.pest")),
            ("meta_str", _MetaStrSpoof(CLASS)),
            ("unhashable", [CLASS]),
        ):
            with self.subTest(issue_class=label):
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=bad_cls,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 3. urgency: EvilUrgencyStr & unhashable refused (never downgraded / TypeError)
        for label, bad_urg in (
            ("evil_downgrade", _EvilUrgencyStr()),
            ("strenum", _SampleStrEnum.CRITICAL),
            ("unhashable_list", ["critical"]),
            ("unhashable_dict", {"u": "critical"}),
        ):
            with self.subTest(urgency=label):
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency=bad_urg,
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 4. calendar_window: EvilWindowStr & unhashable refused
        for label, bad_win in (
            ("evil_window", _EvilWindowStr()),
            ("strenum", _SampleStrEnum.AFTER_HOURS),
            ("unhashable_list", ["after_hours"]),
        ):
            with self.subTest(calendar_window=label):
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window=bad_win,
                            now=NOW,
                        )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 5. now: EvilNow / FalsyDatetime / metaclass spoof refused; FlipTz reads once
        for label, bad_now in (
            ("evil_now", _EvilNow(2026, 8, 21, 9, 0, tzinfo=timezone.utc)),
            ("falsy_dt", _FalsyDatetime(2026, 8, 21, 9, 0, tzinfo=timezone.utc)),
            ("meta_dt", _MetaDatetimeSpoof(2026, 8, 21, 9, 0, tzinfo=timezone.utc)),
        ):
            with self.subTest(now=label):
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=bad_now,
                        )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        flip = _FlipTz([timedelta(0), timedelta(hours=-23), None])
        with conn.cursor() as cur:
            got = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=(self.ASSET_ELEV,),
                urgency="critical",
                calendar_window="after_hours",
                now=datetime(2026, 8, 21, 9, 0, 0, tzinfo=flip),
            )
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, self.SEAT_NIGHT)
        self.assertEqual(got.accepted_sla, timedelta(minutes=30))
        self.assertEqual(flip.utcoffset_calls, 1)
        self.assertEqual(flip.fromutc_calls, 0)
        self.assertIs(type(got.ack_deadline.tzinfo), timezone)
        self.assertEqual(
            got.ack_deadline.astimezone(timezone.utc),
            datetime(2026, 8, 21, 9, 5, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # P1-3 & P2-2: EvilBoomTimedelta & hostile utcoffset exceptions fail cleanly
        # without invoking __repr__ or leaking raw secrets; _max/_min enforce 1-read FlipTz.
        for label, seq, secret in (
            ("boom_td", [_EvilBoomTimedelta(hours=1)], "secret-boom-repr"),
            ("val_err", [ValueError("secret-pg-tz-msg")], "secret-pg-tz-msg"),
        ):
            with self.subTest(bad_tz=label):
                bad_tz = _FlipTz(seq)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=datetime(2026, 8, 21, 9, 0, 0, tzinfo=bad_tz),
                        )
                self.assertEqual(bad_tz.utcoffset_calls, 1)
                self.assertNotIn(secret, str(caught.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        for fn in (_max_ack_deadline, _min_ack_deadline):
            ftz = _FlipTz([timedelta(hours=-5), timedelta(hours=12), None])
            got_b = fn(datetime(2026, 8, 21, 9, 0, 0, tzinfo=ftz))
            self.assertEqual(ftz.utcoffset_calls, 1)
            self.assertEqual(ftz.fromutc_calls, 0)
            self.assertIs(type(got_b.tzinfo), timezone)

        # DST ZoneInfo still works cleanly on live PG18
        ny = ZoneInfo("America/New_York")
        fall_now = datetime(2026, 11, 1, 1, 56, 0, tzinfo=ny, fold=0)
        with conn.cursor() as cur:
            got_ny = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_ELEV],
                urgency="critical",
                calendar_window="business_hours",
                now=fall_now,
            )
        self.assertIsInstance(got_ny, Assignment)
        self.assertIs(got_ny.ack_deadline.tzinfo, ny)
        self.assertEqual(got_ny.ack_deadline.fold, 1)
        self.assertEqual(
            got_ny.ack_deadline.astimezone(timezone.utc),
            datetime(2026, 11, 1, 6, 1, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_pg18_3435_urn_uuid_and_tenancy_first_under_spine_app(self):
        # 1. Raw urn:uuid:, malformed, and CrossTenantStr/UUID subclass tenant_ids
        #    raise ValueError before any graph.* SQL (never PG 22P02 / INERROR,
        #    zero raw-value reflection on canonical-UUID check) and stay IDLE.
        conn = self._app_conn(tenant_id=T1, autocommit=False)
        for label, bad_tid, secret in (
            ("urn_uuid", f"urn:uuid:{T1}", f"urn:uuid:{T1}"),
            ("cross_tenant_str", _CrossTenantStr(T2, T1), T2),
            ("evil_uuid", _EvilTenantUUID(T1), T1),
            ("malformed", "not-a-uuid", None),
        ):
            with self.subTest(bad_tid=label):
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        resolve(
                            cur,
                            tenant_id=bad_tid,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                    if secret is not None:
                        self.assertNotIn(secret, str(caught.exception))
                    with self.assertRaises(ValueError) as caught_rel:
                        _release_in_force(cur, bad_tid)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                    if secret is not None:
                        self.assertNotIn(secret, str(caught_rel.exception))
        # Prove connection is NOT in INERROR by running a clean resolve immediately
        with conn.cursor() as cur:
            ok = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_ELEV],
                urgency="critical",
                calendar_window="business_hours",
                now=NOW,
            )
        self.assertIsInstance(ok, Assignment)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 2. Tenancy-first (P1-2 / #3595): unset GUC fails tenancy BEFORE
        #    touching raw tenant_id; on a set wrong-tenant session, canonical
        #    tenant_id fails tenancy mismatch and malformed/urn:uuid tenant_id
        #    fails value-free canonical UUID validation without echoing raw
        #    input — all strictly BEFORE secondary input validation, returning
        #    strictly IDLE.
        for label, sess_tid in (
            ("unset_guc", None),
            ("wrong_tenant_T2", T2),
        ):
            for tid_label, bad_tid in (
                ("canonical_T1", T1),
                ("urn_uuid_T1", f"urn:uuid:{T1}"),
                ("malformed", "not-a-uuid"),
            ):
                if sess_tid is None:
                    phrase = "app.tenant_id"
                elif tid_label == "canonical_T1":
                    phrase = "session's tenant"
                else:
                    phrase = "valid UUID"
                with self.subTest(tenancy=label, tid=tid_label):
                    c = self._app_conn(tenant_id=sess_tid, autocommit=False)
                    with c.cursor() as cur:
                        with self.assertRaises(ValueError) as caught:
                            resolve(
                                cur,
                                tenant_id=bad_tid,
                                issue_class=_AlwaysEqStr("bad"),
                                entities=_EvilList([self.ASSET_ELEV], [self.ASSET_HYP]),
                                urgency=_EvilUrgencyStr(),
                                calendar_window=_EvilWindowStr(),
                                now=_EvilNow(2026, 8, 21, 9, 0, tzinfo=timezone.utc),
                            )
                    self.assertIn(phrase, str(caught.exception))
                    if tid_label != "canonical_T1":
                        self.assertNotIn(bad_tid, str(caught.exception))
                    self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)

    def test_pg18_3435_snapshot_discipline_idle_autocommit_intrans_and_inerror(self):
        # 1. IDLE (both autocommit=False and autocommit=True) opens
        #    REPEATABLE READ READ ONLY and returns strictly IDLE.
        for autocommit in (False, True):
            with self.subTest(autocommit=autocommit):
                c = self._app_conn(tenant_id=T1, autocommit=autocommit)
                with c.cursor() as cur:
                    with _read_snapshot(cur):
                        cur.execute(
                            "SELECT current_setting('transaction_isolation'), "
                            "current_setting('transaction_read_only')"
                        )
                        self.assertEqual(cur.fetchone(), ("repeatable read", "on"))
                self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(c.autocommit, autocommit)

                # Assignment, RoutingException, _release_in_force, routing_edge_types
                with c.cursor() as cur:
                    self.assertIsInstance(
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        ),
                        Assignment,
                    )
                    self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)

                    self.assertIsInstance(
                        resolve(
                            cur,
                            tenant_id=T1,
                            issue_class="condition.pest",
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        ),
                        RoutingException,
                    )
                    self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)

                    rel_id, ont_id = _release_in_force(cur, T1)
                    self.assertEqual((rel_id, ont_id), (self.release, self.ontology))
                    self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)

                    self.assertIn("route_to", routing_edge_types(cur, self.ontology))
                    self.assertEqual(c.info.transaction_status, TransactionStatus.IDLE)

            # No-release refusal on T2 also returns strictly IDLE
            with self.subTest(autocommit=autocommit, case="no_release_T2"):
                c2 = self._app_conn(tenant_id=T2, autocommit=autocommit)
                with c2.cursor() as cur:
                    with self.assertRaises(ValueError):
                        resolve(
                            cur,
                            tenant_id=T2,
                            issue_class=CLASS,
                            entities=[self.ASSET_ELEV],
                            urgency="critical",
                            calendar_window="business_hours",
                            now=NOW,
                        )
                self.assertEqual(c2.info.transaction_status, TransactionStatus.IDLE)

        # 2. Caller-owned INTRANS joins seamlessly without SET TRANSACTION error
        c_tx = self._app_conn(tenant_id=T1, autocommit=False)
        with c_tx.cursor() as cur:
            cur.execute("SELECT 1")
            self.assertEqual(c_tx.info.transaction_status, TransactionStatus.INTRANS)
            got = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_ELEV],
                urgency="urgent",
                calendar_window="business_hours",
                now=NOW,
            )
            self.assertIsInstance(got, Assignment)
            self.assertEqual(c_tx.info.transaction_status, TransactionStatus.INTRANS)
        c_tx.commit()
        self.assertEqual(c_tx.info.transaction_status, TransactionStatus.IDLE)

        # 3. INERROR connection fails closed with RuntimeError EVEN WHEN tenant_id is bad (P1-2)
        c_err = self._app_conn(tenant_id=T1, autocommit=False)
        with c_err.cursor() as cur:
            with self.assertRaises(psycopg.Error):
                cur.execute("SELECT 1 / 0")
            self.assertEqual(c_err.info.transaction_status, TransactionStatus.INERROR)
            for bad_tid in (T1, f"urn:uuid:{T1}", "not-a-uuid"):
                with self.assertRaises(RuntimeError):
                    resolve(
                        cur,
                        tenant_id=bad_tid,
                        issue_class=CLASS,
                        entities=[self.ASSET_ELEV],
                        urgency="critical",
                        calendar_window="business_hours",
                        now=NOW,
                    )
                with self.assertRaises(RuntimeError):
                    _release_in_force(cur, bad_tid)
        c_err.rollback()

    def test_pg18_3435_rc_rota_tear_and_chain_cycle_under_spine_app(self):
        """Real live PG18 READ COMMITTED tear witness (INSERT-only compliant):
        committing a concurrent `INSERT INTO spine.graph_edges` adding
        `(SEAT_RC_TEAR, 'scheduled_at', CAL_DAY)` right after Pass 1 reads
        `_rota()` MUST NOT cause Pass 2 to re-query `_rota()` and tear to
        `RoutingException`."""
        real_rota = resolve_mod._rota
        rota_calls = {"count": 0}
        inserted = {"done": False}

        def _tearing_rota(cur, release_id, seat):
            rota_calls["count"] += 1
            res = real_rota(cur, release_id, seat)
            if seat == self.SEAT_RC_TEAR and not inserted["done"]:
                # Lawful INSERT-only mutation on a separate connection under READ COMMITTED!
                with self.su.cursor() as scur:
                    scur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (T1,)
                    )
                    self._edge(
                        scur,
                        T1,
                        self.release,
                        "scheduled_at",
                        self.SEAT_RC_TEAR,
                        self.CAL_DAY,
                    )
                inserted["done"] = True
            return res

        # Caller-owned READ COMMITTED transaction (mirroring route/apply.py:1074)
        c_rc = self._app_conn(tenant_id=T1, autocommit=False)
        with c_rc.cursor() as cur:
            cur.execute("SELECT 1")  # opens READ COMMITTED INTRANS
            with mock.patch.object(resolve_mod, "_rota", _tearing_rota):
                got = resolve(
                    cur,
                    tenant_id=T1,
                    issue_class=CLASS,
                    entities=[self.ASSET_RC_TEAR],
                    urgency="critical",
                    calendar_window="after_hours",
                    now=NOW,
                )
        c_rc.commit()
        self.assertTrue(inserted["done"])
        self.assertEqual(rota_calls["count"], 1)
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, self.SEAT_RC_TEAR)

        # Two-sided proof: a subsequent resolve() now observes the committed
        # daytime-only rota and returns RoutingException (rota gap) at after_hours!
        c_after = self._app_conn(tenant_id=T1, autocommit=False)
        with c_after.cursor() as cur:
            after = resolve(
                cur,
                tenant_id=T1,
                issue_class=CLASS,
                entities=[self.ASSET_RC_TEAR],
                urgency="critical",
                calendar_window="after_hours",
                now=NOW,
            )
        self.assertIsInstance(after, RoutingException)
        self.assertIn("rota gap", after.reason)
        self.assertEqual(c_after.info.transaction_status, TransactionStatus.IDLE)

        # `_chain()` terminates cycles cleanly under spine_app without count(*)
        c_cyc = self._app_conn(tenant_id=T1, autocommit=False)
        with c_cyc.cursor() as cur:
            path: list[tuple[str, str, str]] = []
            chain = _chain(
                cur,
                self.release,
                self.SEAT_CYC_A,
                "backup_to",
                frozenset({"backup_to"}),
                path,
            )
            self.assertEqual(chain, [self.SEAT_CYC_B])
            self.assertEqual(
                path, [(self.SEAT_CYC_A, "backup_to", self.SEAT_CYC_B)]
            )
        c_cyc.rollback()


if __name__ == "__main__":
    unittest.main()
