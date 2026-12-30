"""Zero-DB fail-first unit tests for Batch 56I (#3610, #3611).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only (``example.edu``, synthetic UUIDs, no bare 10-digit numbers
or unhyphenated phone placeholders).

Covers:
  * #3610 [P2] ``packages/spine/notify/wires.py`` (``_port``, ``assemble_wires``):
      1. Live module-attribute read of ``send.SEND_UNKNOWN_SECONDS`` (never stale
         by-value import), plus fail-closed handling of non-finite/non-numeric
         or non-positive budget/timeout constants.
      2. ``isinstance(env, Mapping)`` guard (failing closed with ``SystemExit``
         on ``str``/``list``/``set``/``None``/int instead of uncaught ``TypeError``)
         and atomic ``env.get(PORT_VARIABLE, _MISSING)`` lookup (no TOCTOU
         ``KeyError`` when key disappears between ``in`` and ``[]``).
      3. Rejection of octal-ambiguous leading-zero ports (``"00080"``,
         ``"01000"``, ``"00001"``, ``"080"``, ``"00"``, ``"0"``).
      4. Conversion of ``TwilioShapedSms(...)`` ``(ValueError, TypeError)`` into
         ``SystemExit`` (e.g., ``SMS_TOTAL_SECONDS > DEADLINE_CEILING`` when
         inequality holds, or ``SMS_CONNECT_SECONDS > SMS_TOTAL_SECONDS``).
  * #3611 [P1] ``packages/spine/assign/store.py``:
      1. ``_require_an_instant()`` catches arbitrary ``Exception`` (such as
         ``RuntimeError`` / ``AttributeError``) from ``tzinfo.utcoffset()`` and
         raises ``ValueError`` across all 5 entry points (``assign_card``,
         ``acknowledge``, ``reassign``, ``acknowledge_on_behalf``,
         ``stale_assignments``).
      2. All 4 write mutators enforce migration 0049 real-world clock bounds
         ``[2000-01-01T00:00:00Z, 2100-01-01T00:00:00Z)`` before any card lock
         or write SQL, including timezone-offset boundary crossings, while
         preserving tenancy-first error ordering.
      3. Fail-closed ``_write_transaction(conn)`` (and ``_read_only_tx(conn)``)
         connection preflight rejecting ``None``, closed (``True``/``1``/spoof),
         broken (``True``/``1``/spoof), explicit ``info=None``, and unhealthy
         (``INERROR``, ``ACTIVE``, ``UNKNOWN``, ``None``, raw int ``0``,
         ``False``, hostile-repr) ``transaction_status`` before calling
         ``conn.transaction()`` or SQL, while preserving offline-stub
         compatibility.
      4. ``_LOCK_SQL`` frozen as ``MappingProxyType`` (immutable against
         in-process SQL-injection mutation).
      5. AST ``"human"`` string constant pin preserved: ``assign/store.py == 5``,
         ``notify/wires.py == 0``.
"""
from __future__ import annotations

import ast
from collections.abc import Mapping
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
import pathlib
import sys
from types import MappingProxyType, SimpleNamespace
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.assign import store as assign_store  # noqa: E402
from packages.spine.notify import budget as budget_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify import wires  # noqa: E402


T_SESSION = "00000000-0000-4000-8000-000000561001"
T_VICTIM = "00000000-0000-4000-8000-000000561002"
CARD_1 = "00000000-0000-4000-8000-0000005610a1"
ASSIGN_1 = "00000000-0000-4000-8000-0000005610b1"
NOW = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)
DEADLINE = NOW + timedelta(minutes=30)


class _DisappearingEnv(Mapping):
    """Mapping whose key vanishes between `__contains__` and `__getitem__`."""

    def __init__(self, key: str):
        self._key = key
        self.contains_calls = 0
        self.getitem_calls = 0

    def __contains__(self, key):
        self.contains_calls += 1
        return key == self._key

    def __getitem__(self, key):
        self.getitem_calls += 1
        raise KeyError(key)

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0


class _RuntimeErrorTz(tzinfo):
    """tzinfo whose utcoffset() raises RuntimeError."""

    def utcoffset(self, dt):
        raise RuntimeError("boom-runtime-utcoffset")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM_RT"


class _AttrErrorTz(tzinfo):
    """tzinfo whose utcoffset() raises AttributeError."""

    def utcoffset(self, dt):
        raise AttributeError("boom-attr-utcoffset")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM_ATTR"


class _MetaEqEverything(type):
    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False

    __hash__ = type.__hash__


class _MetaSpoofDatetime(datetime, metaclass=_MetaEqEverything):
    pass


class _MetaSpoofInt(int, metaclass=_MetaEqEverything):
    pass


class _MetaSpoofFloat(float, metaclass=_MetaEqEverything):
    pass


class _AlwaysEq:
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class _ExplodingGetEnv(Mapping):
    """Mapping whose .get() raises RuntimeError."""

    def __getitem__(self, key):
        raise RuntimeError("boom-getitem")

    def get(self, key, default=None):
        raise RuntimeError("boom-get")

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0


class _VirtualMappingNoGet:
    pass


Mapping.register(_VirtualMappingNoGet)


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("__repr__ must never be invoked on untrusted tx_status")


def _norm(sql: str) -> str:
    return " ".join(sql.split())


class _TenancyOnlyStubConn:
    """Minimal offline stub without closed/broken/info attributes (models legacy stubs)."""

    def __init__(self, *, session_tenant: str = T_SESSION):
        self.session_tenant = session_tenant
        self.tx_entered = 0
        self.executed: list[tuple[str, tuple]] = []

    @contextmanager
    def transaction(self):
        self.tx_entered += 1
        yield

    def cursor(self):
        conn = self

        class _Cur:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=()):
                compact = _norm(sql)
                conn.executed.append((compact, tuple(params)))
                if "spine.current_tenant()" in compact.lower():
                    self._rows = [(conn.session_tenant,)]
                else:
                    raise AssertionError(
                        f"unexpected SQL executed before validation failed: {compact}"
                    )

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        return _Cur()


class _HealthProbeConn(_TenancyOnlyStubConn):
    """Connection stub exposing configurable closed/broken/info/autocommit flags."""

    def __init__(
        self,
        *,
        session_tenant: str = T_SESSION,
        closed=False,
        broken=False,
        info="DEFAULT",
        tx_status=TransactionStatus.IDLE,
        autocommit=True,
    ):
        super().__init__(session_tenant=session_tenant)
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        if info == "DEFAULT":
            self.info = SimpleNamespace(transaction_status=tx_status)
        else:
            self.info = info


class Issue3610NotifyWiresTests(unittest.TestCase):
    """#3610 [P2]: packages/spine/notify/wires.py boot-wiring hardening."""

    def test_send_unknown_seconds_read_live_off_module_not_stale_import(self):
        # Tighten send.SEND_UNKNOWN_SECONDS at runtime below 30 + 20 = 50 -> must refuse boot
        for bad_unknown in (45, 50, 0, -10, float("nan"), float("inf"), True, None, "60", _MetaSpoofInt(100)):
            with self.subTest(send_unknown_seconds=bad_unknown):
                with (
                    mock.patch.object(send_mod, "SEND_UNKNOWN_SECONDS", bad_unknown),
                    mock.patch.object(
                        twilio_shape,
                        "TwilioShapedSms",
                        side_effect=AssertionError("TwilioShapedSms must not boot"),
                    ),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
                    self.assertEqual(str(caught.exception), wires.TOO_SLOW)

        # Tightened to 51 (30 + 20 < 51) -> lawful, still boots
        with mock.patch.object(send_mod, "SEND_UNKNOWN_SECONDS", 51):
            sms, line = wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
            self.assertIsInstance(sms, twilio_shape.TwilioShapedSms)
            self.assertEqual(line, wires.WIRED)

        # Invalid budget or total values fail closed with SystemExit(TOO_SLOW)
        for bad_budget in (-1.0, float("nan"), float("inf"), True, None, "30"):
            with self.subTest(bad_budget=bad_budget):
                with mock.patch.object(budget_mod, "SEND_BUDGET_SECONDS", bad_budget):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
                    self.assertEqual(str(caught.exception), wires.TOO_SLOW)

        for bad_total in (0, -5.0, float("nan"), float("inf"), True, None, "20"):
            with self.subTest(bad_total=bad_total):
                with mock.patch.object(twilio_shape, "SMS_TOTAL_SECONDS", bad_total):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
                    self.assertEqual(str(caught.exception), wires.TOO_SLOW)

    def test_non_mapping_env_raises_system_exit_and_atomic_get_avoids_toctou(self):
        non_mappings = (
            ("str_matching_var", wires.PORT_VARIABLE),
            ("list_matching_var", [wires.PORT_VARIABLE]),
            ("set_matching_var", {wires.PORT_VARIABLE}),
            ("tuple_matching_var", (wires.PORT_VARIABLE,)),
            ("none", None),
            ("int", 8080),
            ("object", object()),
            ("virtual_mapping_no_get", _VirtualMappingNoGet()),
        )
        for label, bad_env in non_mappings:
            with self.subTest(case=label):
                with mock.patch.object(
                    twilio_shape,
                    "TwilioShapedSms",
                    side_effect=AssertionError("TwilioShapedSms must not boot"),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires(bad_env)
                    self.assertNotIn("8080", str(caught.exception))

        # Disappearing key between `in` and `[]`: atomic env.get() returns UNCONFIGURED cleanly
        vanishing = _DisappearingEnv(wires.PORT_VARIABLE)
        sms, line = wires.assemble_wires(vanishing)
        self.assertIsNone(sms)
        self.assertEqual(line, wires.UNCONFIGURED)
        self.assertEqual(vanishing.contains_calls, 0)

        # Immutable MappingProxyType is accepted
        sms_mp, line_mp = wires.assemble_wires(MappingProxyType({wires.PORT_VARIABLE: "47123"}))
        self.assertIsInstance(sms_mp, twilio_shape.TwilioShapedSms)
        self.assertEqual(line_mp, wires.WIRED)

        # Explicitly set to None or "" still refuses with NOT_A_PORT (not UNCONFIGURED)
        for bad_val in (None, ""):
            with self.subTest(bad_val=bad_val):
                with self.assertRaises(SystemExit) as caught:
                    wires.assemble_wires({wires.PORT_VARIABLE: bad_val})
                self.assertEqual(str(caught.exception), wires.NOT_A_PORT)

    def test_leading_zero_octal_ambiguous_ports_rejected(self):
        for bad_port in ("0", "00", "000", "080", "00080", "01000", "00001", "06553"):
            with self.subTest(port=bad_port):
                self.assertIsNone(wires._port(bad_port))
                with mock.patch.object(
                    twilio_shape,
                    "TwilioShapedSms",
                    side_effect=AssertionError("TwilioShapedSms must not boot on leading-zero port"),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: bad_port})
                    self.assertEqual(str(caught.exception), wires.NOT_A_PORT)

        for ok_port, expected in (("1", 1), ("80", 80), ("443", 443), ("8080", 8080), ("65535", 65535)):
            with self.subTest(ok_port=ok_port):
                self.assertEqual(wires._port(ok_port), expected)

    def test_twilio_shaped_sms_value_error_and_type_error_converted_to_system_exit(self):
        # 1. budget=20 + total=35 = 55 < 60 passes inequality, but total=35 > DEADLINE_CEILING=30
        with (
            mock.patch.object(budget_mod, "SEND_BUDGET_SECONDS", 20.0),
            mock.patch.object(twilio_shape, "SMS_TOTAL_SECONDS", 35.0),
        ):
            with self.assertRaises(SystemExit):
                wires.assemble_wires({wires.PORT_VARIABLE: "47123"})

        # 2. connect_seconds > total_seconds -> TwilioShapedSms ValueError -> SystemExit
        with mock.patch.object(twilio_shape, "SMS_CONNECT_SECONDS", 25.0):
            with self.assertRaises(SystemExit):
                wires.assemble_wires({wires.PORT_VARIABLE: "47123"})

        # 3. connect_seconds < DEADLINE_FLOOR -> TwilioShapedSms ValueError -> SystemExit
        with mock.patch.object(twilio_shape, "SMS_CONNECT_SECONDS", 0.1):
            with self.assertRaises(SystemExit):
                wires.assemble_wires({wires.PORT_VARIABLE: "47123"})

        # 4. TypeError from TwilioShapedSms constructor -> SystemExit
        with mock.patch.object(
            twilio_shape, "TwilioShapedSms", side_effect=TypeError("bad kwarg")
        ):
            with self.assertRaises(SystemExit):
                wires.assemble_wires({wires.PORT_VARIABLE: "47123"})

    def test_p1_2_huge_int_overflow_and_metaclass_spoof_on_connect_seconds(self):
        huge = 10 ** 400
        # Huge exact int on SEND_UNKNOWN_SECONDS / SEND_BUDGET_SECONDS / SMS_TOTAL_SECONDS -> SystemExit(TOO_SLOW)
        for mod, attr in (
            (send_mod, "SEND_UNKNOWN_SECONDS"),
            (budget_mod, "SEND_BUDGET_SECONDS"),
            (twilio_shape, "SMS_TOTAL_SECONDS"),
        ):
            with self.subTest(huge_attr=attr):
                with (
                    mock.patch.object(mod, attr, huge),
                    mock.patch.object(
                        twilio_shape,
                        "TwilioShapedSms",
                        side_effect=AssertionError("TwilioShapedSms must not boot"),
                    ),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
                    self.assertEqual(str(caught.exception), wires.TOO_SLOW)

        # Huge exact int & metaclass __eq__ spoofs on SMS_CONNECT_SECONDS -> SystemExit(BAD_WIRE)
        for label, bad_connect in (
            ("huge_int", huge),
            ("meta_spoof_int", _MetaSpoofInt(5)),
            ("meta_spoof_float", _MetaSpoofFloat(5.0)),
            ("bool_true", True),
            ("nan", float("nan")),
            ("inf", float("inf")),
            ("non_positive", 0),
        ):
            with self.subTest(bad_connect=label):
                with (
                    mock.patch.object(twilio_shape, "SMS_CONNECT_SECONDS", bad_connect),
                    mock.patch.object(
                        twilio_shape,
                        "TwilioShapedSms",
                        side_effect=AssertionError("TwilioShapedSms must not boot"),
                    ),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
                    self.assertEqual(str(caught.exception), wires.BAD_WIRE)

        # OverflowError from TwilioShapedSms constructor -> SystemExit(BAD_WIRE)
        with mock.patch.object(
            twilio_shape, "TwilioShapedSms", side_effect=OverflowError("too big")
        ):
            with self.assertRaises(SystemExit) as caught:
                wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
            self.assertEqual(str(caught.exception), wires.BAD_WIRE)

    def test_p2_2_env_get_runtime_error_converted_to_system_exit(self):
        with mock.patch.object(
            twilio_shape,
            "TwilioShapedSms",
            side_effect=AssertionError("TwilioShapedSms must not boot"),
        ):
            with self.assertRaises(SystemExit) as caught:
                wires.assemble_wires(_ExplodingGetEnv())
            self.assertEqual(str(caught.exception), wires.BAD_ENV)


class Issue3611AssignStoreTests(unittest.TestCase):
    """#3611 [P1]: packages/spine/assign/store.py clock, conn preflight, and _LOCK_SQL hardening."""

    def test_require_an_instant_catches_arbitrary_tzinfo_exception_across_all_5_entries(self):
        for tz_cls in (_RuntimeErrorTz, _AttrErrorTz):
            boom_dt = datetime(2026, 12, 16, 12, 0, tzinfo=tz_cls())
            with self.subTest(tz=tz_cls.__name__, entry="direct"):
                with self.assertRaises(ValueError):
                    assign_store._require_an_instant(boom_dt, "direct")

            entries = (
                ("assign_card.now", lambda c: assign_store.assign_card(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                    assigned_by="disp.a", ack_deadline=DEADLINE, now=boom_dt)),
                ("assign_card.ack_deadline", lambda c: assign_store.assign_card(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                    assigned_by="disp.a", ack_deadline=boom_dt, now=NOW)),
                ("acknowledge.now", lambda c: assign_store.acknowledge(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    now=boom_dt)),
                ("reassign.now", lambda c: assign_store.reassign(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    new_assignee_ref="ops.b", by="disp.a", reason="coverage", ack_deadline=DEADLINE, now=boom_dt)),
                ("reassign.ack_deadline", lambda c: assign_store.reassign(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    new_assignee_ref="ops.b", by="disp.a", reason="coverage", ack_deadline=boom_dt, now=NOW)),
                ("acknowledge_on_behalf.now", lambda c: assign_store.acknowledge_on_behalf(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    by="disp.a", reason="radioed in", now=boom_dt)),
                ("stale_assignments.now", lambda c: assign_store.stale_assignments(
                    c, tenant_id=T_SESSION, now=boom_dt)),
            )
            for label, call in entries:
                with self.subTest(tz=tz_cls.__name__, entry=label):
                    conn = _TenancyOnlyStubConn()
                    with self.assertRaises(ValueError):
                        call(conn)
                    # Only spine.current_tenant() may have run; never card locks or writes!
                    self.assertEqual(len(conn.executed), 1)
                    self.assertIn("spine.current_tenant()", conn.executed[0][0].lower())

        # Metaclass __eq__ spoof still rejected with TypeError
        spoof = _MetaSpoofDatetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        with self.assertRaises(TypeError):
            assign_store._require_an_instant(spoof, "meta-spoof")

    def test_write_mutators_enforce_migration_0049_clock_bounds_before_locks_or_writes(self):
        out_of_bounds = (
            ("1999_sec", datetime(1999, 12, 31, 23, 59, 59, tzinfo=timezone.utc)),
            ("1999_us", datetime(1999, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc)),
            ("2000_plus_01_under_lower", datetime(2000, 1, 1, 0, 30, 0, tzinfo=timezone(timedelta(hours=1)))),
            ("2100_exact_upper", datetime(2100, 1, 1, 0, 0, 0, tzinfo=timezone.utc)),
            ("2099_minus_01_over_upper", datetime(2099, 12, 31, 23, 30, 0, tzinfo=timezone(timedelta(hours=-1)))),
            ("1900_far_past", datetime(1900, 1, 1, 0, 0, 0, tzinfo=timezone.utc)),
            ("2999_far_future", datetime(2999, 1, 1, 0, 0, 0, tzinfo=timezone.utc)),
        )
        for bad_label, bad_dt in out_of_bounds:
            mutators = (
                ("assign_card.now", lambda c, dt=bad_dt: assign_store.assign_card(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                    assigned_by="disp.a", ack_deadline=DEADLINE, now=dt)),
                ("assign_card.ack_deadline", lambda c, dt=bad_dt: assign_store.assign_card(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                    assigned_by="disp.a", ack_deadline=dt, now=NOW)),
                ("acknowledge.now", lambda c, dt=bad_dt: assign_store.acknowledge(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    now=dt)),
                ("reassign.now", lambda c, dt=bad_dt: assign_store.reassign(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    new_assignee_ref="ops.b", by="disp.a", reason="coverage", ack_deadline=DEADLINE, now=dt)),
                ("reassign.ack_deadline", lambda c, dt=bad_dt: assign_store.reassign(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    new_assignee_ref="ops.b", by="disp.a", reason="coverage", ack_deadline=dt, now=NOW)),
                ("acknowledge_on_behalf.now", lambda c, dt=bad_dt: assign_store.acknowledge_on_behalf(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    by="disp.a", reason="radioed in", now=dt)),
            )
            for fn_label, call in mutators:
                with self.subTest(bad=bad_label, fn=fn_label):
                    conn = _TenancyOnlyStubConn()
                    with self.assertRaises(ValueError):
                        call(conn)
                    # Only tenancy check executed; zero lock/write SQL
                    self.assertEqual(len(conn.executed), 1)
                    self.assertIn("spine.current_tenant()", conn.executed[0][0].lower())

        # Exact legal boundaries accepted by _require_an_instant(..., bounded=True)
        in_bounds = (
            (datetime(2000, 1, 1, 0, 0, 0, tzinfo=timezone.utc),
             datetime(2000, 1, 1, 0, 0, 0, tzinfo=timezone.utc)),
            (datetime(1999, 12, 31, 23, 0, 0, tzinfo=timezone(timedelta(hours=-1))),
             datetime(2000, 1, 1, 0, 0, 0, tzinfo=timezone.utc)),
            (datetime(2099, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
             datetime(2099, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc)),
            (datetime(2100, 1, 1, 0, 30, 0, tzinfo=timezone(timedelta(hours=1))),
             datetime(2099, 12, 31, 23, 30, 0, tzinfo=timezone.utc)),
        )
        for dt_in, expected_utc in in_bounds:
            with self.subTest(in_bound=dt_in.isoformat()):
                got = assign_store._require_an_instant(dt_in, "bound", bounded=True)
                self.assertEqual(got, expected_utc)
                self.assertIs(got.tzinfo, timezone.utc)

        # Tenancy-first ordering preserved: wrong session tenant fails BEFORE clock bounds
        wrong_tenant_conn = _TenancyOnlyStubConn(session_tenant=T_VICTIM)
        with self.assertRaises(ValueError) as caught:
            assign_store.assign_card(
                wrong_tenant_conn,
                tenant_id=T_SESSION,
                card_id=CARD_1,
                assignee_ref="ops.a",
                assigned_by="disp.a",
                ack_deadline=datetime(1999, 1, 1, tzinfo=timezone.utc),
                now=datetime(2100, 1, 1, tzinfo=timezone.utc),
            )
        self.assertIn("different campus", str(caught.exception))

    def test_write_transaction_and_read_preflight_reject_unhealthy_connections(self):
        unhealthy_conns = (
            ("none", lambda: None),
            ("closed_true", lambda: _HealthProbeConn(closed=True)),
            ("closed_int_1", lambda: _HealthProbeConn(closed=1)),
            ("closed_spoof_str", lambda: _HealthProbeConn(closed="no")),
            ("broken_true", lambda: _HealthProbeConn(broken=True)),
            ("broken_int_1", lambda: _HealthProbeConn(broken=1)),
            ("broken_spoof_str", lambda: _HealthProbeConn(broken="no")),
            ("info_none", lambda: _HealthProbeConn(info=None)),
            ("info_missing_tx_status", lambda: _HealthProbeConn(info=SimpleNamespace())),
            ("tx_inerror", lambda: _HealthProbeConn(tx_status=TransactionStatus.INERROR)),
            ("tx_active", lambda: _HealthProbeConn(tx_status=TransactionStatus.ACTIVE)),
            ("tx_unknown", lambda: _HealthProbeConn(tx_status=TransactionStatus.UNKNOWN)),
            ("tx_none", lambda: _HealthProbeConn(tx_status=None)),
            ("tx_raw_int_0", lambda: _HealthProbeConn(tx_status=0)),
            ("tx_bool_false", lambda: _HealthProbeConn(tx_status=False)),
            ("tx_hostile_repr", lambda: _HealthProbeConn(tx_status=_HostileRepr())),
        )
        all_5_entries = (
            ("assign_card", lambda c: assign_store.assign_card(
                c, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                assigned_by="disp.a", ack_deadline=DEADLINE, now=NOW)),
            ("acknowledge", lambda c: assign_store.acknowledge(
                c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                now=NOW)),
            ("reassign", lambda c: assign_store.reassign(
                c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                new_assignee_ref="ops.b", by="disp.a", reason="coverage", ack_deadline=DEADLINE, now=NOW)),
            ("acknowledge_on_behalf", lambda c: assign_store.acknowledge_on_behalf(
                c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                by="disp.a", reason="radioed in", now=NOW)),
            ("stale_assignments", lambda c: assign_store.stale_assignments(
                c, tenant_id=T_SESSION, now=NOW)),
        )
        for conn_label, factory in unhealthy_conns:
            for fn_label, call in all_5_entries:
                with self.subTest(conn=conn_label, fn=fn_label):
                    conn = factory()
                    with self.assertRaises(RuntimeError):
                        call(conn)
                    if conn is not None:
                        self.assertEqual(conn.tx_entered, 0, "conn.transaction() must not be entered")
                        self.assertEqual(conn.executed, [], "SQL must not execute on unhealthy conn")

        # Healthy connections (IDLE, INTRANS, int 0 flags, minimal legacy stub) pass preflight
        for ok_label, conn in (
            ("idle_bool_flags", _HealthProbeConn(closed=False, broken=False, tx_status=TransactionStatus.IDLE)),
            ("intrans_int0_flags", _HealthProbeConn(closed=0, broken=0, tx_status=TransactionStatus.INTRANS)),
            ("minimal_stub", _TenancyOnlyStubConn()),
        ):
            with self.subTest(ok=ok_label):
                with assign_store._write_transaction(conn):
                    pass
                self.assertEqual(conn.tx_entered, 1)

    def test_lock_sql_is_frozen_mapping_proxy_type(self):
        self.assertIs(type(assign_store._LOCK_SQL), MappingProxyType)
        with self.assertRaises(TypeError):
            assign_store._LOCK_SQL["FOR SHARE"] = "SELECT 1; DROP TABLE spine.cards"  # type: ignore[index]
        with self.assertRaises(TypeError):
            assign_store._LOCK_SQL["INJECT"] = "SELECT 1"  # type: ignore[index]
        with self.assertRaises(TypeError):
            del assign_store._LOCK_SQL["FOR UPDATE"]  # type: ignore[attr-defined]
        self.assertEqual(
            set(assign_store._LOCK_SQL.keys()),
            {"FOR SHARE", "FOR UPDATE"},
        )

    def test_ast_human_string_constant_counts_pinned(self):
        for rel, expected in (
            ("packages/spine/assign/store.py", 5),
            ("packages/spine/notify/wires.py", 0),
        ):
            tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
            count = sum(
                1
                for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and node.value == "human"
            )
            self.assertEqual(count, expected, f"{rel} AST 'human' constant count drifted")

    def test_p1_1_forged_transaction_status_enum_raises_runtime_error_not_attribute_error(self):
        for raw in (0, 1, 2, 3, 99):
            forged = int.__new__(TransactionStatus, raw)
            for fn_label, call in (
                ("assign_card", lambda c: assign_store.assign_card(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                    assigned_by="disp.a", ack_deadline=DEADLINE, now=NOW)),
                ("acknowledge", lambda c: assign_store.acknowledge(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    now=NOW)),
                ("reassign", lambda c: assign_store.reassign(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    new_assignee_ref="ops.b", by="disp.a", reason="coverage", ack_deadline=DEADLINE, now=NOW)),
                ("acknowledge_on_behalf", lambda c: assign_store.acknowledge_on_behalf(
                    c, tenant_id=T_SESSION, card_id=CARD_1, assignment_id=ASSIGN_1,
                    by="disp.a", reason="radioed in", now=NOW)),
                ("stale_assignments", lambda c: assign_store.stale_assignments(
                    c, tenant_id=T_SESSION, now=NOW)),
            ):
                with self.subTest(forged_val=raw, fn=fn_label):
                    conn = _HealthProbeConn(tx_status=forged)
                    with self.assertRaises(RuntimeError):
                        call(conn)
                    self.assertEqual(conn.tx_entered, 0)
                    self.assertEqual(conn.executed, [])

    def test_p2_1_read_only_tx_single_info_read_strict_bool_autocommit_and_callable_tx(self):
        # 1. TOCTOU flip on conn.info: must be read strictly ONCE (never flips IDLE -> INTRANS)
        class _FlippingInfoConn(_TenancyOnlyStubConn):
            def __init__(self):
                super().__init__()
                self.autocommit = False
                self.info_reads = 0
                self.read_only_seen = False

            @property
            def info(self):
                self.info_reads += 1
                if self.info_reads == 1:
                    return SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                return SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

            def cursor(self):
                conn = self

                class _Cur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=()):
                        compact = _norm(sql)
                        conn.executed.append((compact, tuple(params)))
                        if compact == "SET TRANSACTION READ ONLY":
                            conn.read_only_seen = True
                            self._rows = []
                        elif "spine.current_tenant()" in compact.lower():
                            self._rows = [(conn.session_tenant,)]
                        else:
                            self._rows = []

                    def fetchone(self):
                        return self._rows[0] if self._rows else None

                    def fetchall(self):
                        return list(self._rows)

                return _Cur()

        flip_conn = _FlippingInfoConn()
        self.assertEqual(assign_store.stale_assignments(flip_conn, tenant_id=T_SESSION, now=NOW), [])
        self.assertEqual(flip_conn.info_reads, 1, "conn.info must be read strictly once")
        self.assertTrue(flip_conn.read_only_seen, "IDLE autocommit=False must still run SET TRANSACTION READ ONLY")

        # 2. Hostile non-bool autocommit rejected with RuntimeError (never coerced or repr'd)
        for label, bad_ac in (
            ("str_yes", "yes"),
            ("none", None),
            ("int_2", 2),
            ("int_0", 0),
            ("int_1", 1),
            ("always_eq", _AlwaysEq()),
            ("hostile_repr", _HostileRepr()),
        ):
            with self.subTest(bad_autocommit=label):
                conn_r = _HealthProbeConn(tx_status=TransactionStatus.IDLE, autocommit=bad_ac)
                with self.assertRaises(RuntimeError):
                    assign_store.stale_assignments(conn_r, tenant_id=T_SESSION, now=NOW)
                self.assertEqual(conn_r.tx_entered, 0)
                self.assertEqual(conn_r.executed, [])

                conn_w = _HealthProbeConn(tx_status=TransactionStatus.IDLE, autocommit=bad_ac)
                with self.assertRaises(RuntimeError):
                    assign_store.assign_card(
                        conn_w, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                        assigned_by="disp.a", ack_deadline=DEADLINE, now=NOW,
                    )
                self.assertEqual(conn_w.tx_entered, 0)
                self.assertEqual(conn_w.executed, [])

        # 3. Missing or non-callable conn.transaction raises RuntimeError (never AttributeError/TypeError)
        class _NoTxConn:
            def __init__(self, *, autocommit=False, tx_attr="MISSING"):
                self.closed = False
                self.broken = False
                self.autocommit = autocommit
                self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                if tx_attr != "MISSING":
                    self.transaction = tx_attr

        for tx_label, tx_attr in (("missing", "MISSING"), ("none", None), ("str", "not-callable")):
            with self.subTest(tx_attr=tx_label):
                c_write = _NoTxConn(autocommit=True, tx_attr=tx_attr)
                with self.assertRaises(RuntimeError):
                    assign_store.assign_card(
                        c_write, tenant_id=T_SESSION, card_id=CARD_1, assignee_ref="ops.a",
                        assigned_by="disp.a", ack_deadline=DEADLINE, now=NOW,
                    )
                c_read = _NoTxConn(autocommit=False, tx_attr=tx_attr)
                with self.assertRaises(RuntimeError):
                    assign_store.stale_assignments(c_read, tenant_id=T_SESSION, now=NOW)


if __name__ == "__main__":
    unittest.main()
