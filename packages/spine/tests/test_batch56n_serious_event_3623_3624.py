"""Batch 56N fail-first zero-DB unit tests for #3623 and #3624 in
`packages/spine/notify/serious_event.py`.

Drives every defect through its public entry points with fictional data only
(`example.edu`, `555-01xx`, synthetic UUIDs, explicit clocks; compatible with
both Python 3.12 `.venv` and stdlib-only Python 3.14):

  - #3623 [P1]:
      1. Exact `object.__new__(SeriousEventEpisode)` (forged 100-year TTL,
         non-UUID `mode_id`, empty reason, newline `activated_by`, or
         uninitialized) and `object.__setattr__`-tampered episodes are refused
         with `SeriousEventError` across `is_live_at()`,
         `is_mode_active_for_notice()`, `_live_modes_ordered()`,
         `plan_channels_under_mode()`, and `schedule_pending_notices()` (never
         activating forged permanent mode or crashing with `AttributeError`).
      2. Uninitialized or `object.__new__(NoticeScheduleItem)` instances raise
         `SeriousEventError` in `schedule_pending_notices()` (never raw
         `AttributeError`).
      3. `_live_modes_ordered()` sorts using exact UTC `datetime` without
         float `.timestamp()` precision loss on distant years or `.astimezone()`.
      4. `_SYSTEM_ACTOR` is frozen via `MappingProxyType` and serializes cleanly
         inside `_stage_serious_event_proof()`.
      5. `require_aware_utc()` catches arbitrary `Exception` from
         `tzinfo.utcoffset()` as `SeriousEventError`.
      6. `HostileRepr` never escapes non-`SeriousEventError` across
         `SeriousEventEpisode`, `_validate_channels`, `_validate_channel_set`,
         and `schedule_pending_notices`, `_validate_uuid()` never reflects raw
         caller values, and forged `object.__new__(uuid.UUID)` fails closed.
  - #3624 [P1]:
      1. `_require_idle_autocommit_connection()` rejects `None`, non-exact-`False`
         `closed`/`broken` (`closed=1`, `broken=True`, `HostileBool`), `info=None`,
         non-exact `TransactionStatus` (`0`, `0.0`, `Decimal(0)`, `AlwaysEq()`,
         forged `int.__new__(TransactionStatus, 0)`), and `HostileRepr` without
         `Enum.__repr__` or `repr()` crashes.
      2. `require_serious_event_authority()`, `active_serious_event_modes()`,
         `active_serious_event_mode()`, and `list_serious_event_episodes()` fail
         closed on `conn is None`, `info=None`, `closed=1`, `broken=True`,
         `INERROR`/`UNKNOWN`/`ACTIVE`, and spoofed statuses with zero SQL /
         zero `IDLE -> INTRANS` or `LOCK TABLE` leaks.
      3. All 4 write mutators (`activate_serious_event_mode`,
         `renew_serious_event_mode`, `stand_down_serious_event_mode`,
         `expire_serious_event_modes`) preflight connection health before
         `with conn.transaction():`.
      4. `expire_serious_event_modes()` unconditionally requires callable
         `cur.fetchone` returning exact `str` `"read committed"` (refusing
         missing/non-callable `fetchone`, `AlwaysEqStr`, `str` subclasses, and
         `HostileRepr` without crashing).
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal
from types import MappingProxyType, SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import serious_event as se  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
SERIOUS_EVENT_MOD = REPO / "packages" / "spine" / "notify" / "serious_event.py"

T_A = "00000000-0000-4000-8000-000000005601"
NOTICE_1 = "00000000-0000-4000-8000-000000005611"
MODE_1 = "00000000-0000-4000-8000-000000005621"
MODE_2 = "00000000-0000-4000-8000-000000005622"

NOW = datetime(2026, 8, 7, 10, 0, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "21:00", "end": "08:00"}
CAMPUS_TZ = "America/New_York"

try:
    from psycopg.pq import TransactionStatus as _PG_TX_STATUS
except ImportError:
    _PG_TX_STATUS = None


def _tx_idle():
    return _PG_TX_STATUS.IDLE if _PG_TX_STATUS is not None else 0


def _tx_intrans():
    return _PG_TX_STATUS.INTRANS if _PG_TX_STATUS is not None else 2


def _tx_active():
    return _PG_TX_STATUS.ACTIVE if _PG_TX_STATUS is not None else 1


def _tx_inerror():
    return _PG_TX_STATUS.INERROR if _PG_TX_STATUS is not None else 3


def _tx_unknown():
    return _PG_TX_STATUS.UNKNOWN if _PG_TX_STATUS is not None else 4


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("hostile_repr_boom")

    def __str__(self) -> str:
        raise RuntimeError("hostile_str_boom")


class _HostileBool:
    def __bool__(self) -> bool:
        raise RuntimeError("hostile_bool_boom")

    def __repr__(self) -> str:
        raise RuntimeError("hostile_bool_repr_boom")


class _AlwaysEq:
    def __eq__(self, other: object) -> bool:
        return True

    def __repr__(self) -> str:
        return "<AlwaysEq>"


class _AlwaysEqStr(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False

    def __hash__(self) -> int:
        return super().__hash__()


class _StrSub(str):
    pass


class _EvilInt(int):
    pass


def _valid_episode(
    *,
    tenant_id: str = T_A,
    mode_id: str = MODE_1,
    scope_zone: str | None = None,
    activated_at: datetime | None = None,
    ttl_minutes: int = 60,
) -> se.SeriousEventEpisode:
    act = activated_at if activated_at is not None else NOW - timedelta(minutes=10)
    return se.SeriousEventEpisode(
        tenant_id=tenant_id,
        mode_id=mode_id,
        activated_by="dean-rivera",
        reason="Active campus emergency",
        scope_zone=scope_zone,
        activated_at=act,
        ttl_minutes=ttl_minutes,
        expires_at=act + timedelta(minutes=ttl_minutes),
    )


def _forged_permanent_episode() -> se.SeriousEventEpisode:
    ep = object.__new__(se.SeriousEventEpisode)
    object.__setattr__(ep, "tenant_id", T_A)
    object.__setattr__(ep, "mode_id", "forged-not-a-uuid")
    object.__setattr__(ep, "activated_by", "fake\nactor")
    object.__setattr__(ep, "reason", "")
    object.__setattr__(ep, "scope_zone", None)
    object.__setattr__(ep, "activated_at", NOW - timedelta(minutes=10))
    object.__setattr__(ep, "ttl_minutes", 52_560_000)
    object.__setattr__(ep, "expires_at", NOW + timedelta(days=36500))
    object.__setattr__(ep, "ended_at", None)
    object.__setattr__(ep, "ended_reason", None)
    object.__setattr__(ep, "ended_by", None)
    object.__setattr__(ep, "end_reason_text", None)
    object.__setattr__(ep, "supersedes_mode_id", None)
    return ep


class Issue3623EpisodeForgeryActorTzHostileReprTest(unittest.TestCase):
    """[P1] #3623: object.__new__ forgery, mutable _SYSTEM_ACTOR,
    require_aware_utc arbitrary tzinfo exception, and HostileRepr/UUID reflection."""

    def test_3623_forged_object_new_episode_rejected_across_all_apis(self):
        forged_ep = _forged_permanent_episode()
        item = se.NoticeScheduleItem(
            notice_id=NOTICE_1,
            created_at=NOW - timedelta(minutes=1),
            urgency="routine",
        )

        # Also test a forged episode that steals any private seal attribute from a valid episode
        valid_ep = _valid_episode()
        stolen_seal_ep = _forged_permanent_episode()
        for k, v in valid_ep.__dict__.items():
            if k.startswith("_"):
                object.__setattr__(stolen_seal_ep, k, v)

        # Also test mutating a valid episode in-place via object.__setattr__
        tampered_ep = _valid_episode()
        object.__setattr__(tampered_ep, "ttl_minutes", 52_560_000)
        object.__setattr__(tampered_ep, "expires_at", NOW + timedelta(days=36500))

        for label, bad_ep in (
            ("forged_object_new", forged_ep),
            ("forged_with_stolen_seal", stolen_seal_ep),
            ("tampered_valid_episode", tampered_ep),
        ):
            with self.subTest(case=label):
                with self.assertRaises(se.SeriousEventError):
                    bad_ep.is_live_at(NOW)
                with self.assertRaises(se.SeriousEventError):
                    se.is_mode_active_for_notice(bad_ep, tenant_id=T_A, now=NOW)
                with self.assertRaises(se.SeriousEventError):
                    se._live_modes_ordered(bad_ep, tenant_id=T_A, now_utc=NOW)
                with self.assertRaises(se.SeriousEventError):
                    se._live_modes_ordered([bad_ep], tenant_id=T_A, now_utc=NOW)
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="urgent",
                        safety_adjacent=True,
                        channels=("sms",),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=15,
                        now=NOW,
                        mode=bad_ep,
                        tenant_id=T_A,
                    )
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        [item],
                        mode=bad_ep,
                        tenant_id=T_A,
                        now=NOW,
                    )

    def test_3623_uninitialized_object_new_episode_and_notice_item_raise_serious_event_error(self):
        bare_ep = object.__new__(se.SeriousEventEpisode)
        item = se.NoticeScheduleItem(
            notice_id=NOTICE_1,
            created_at=NOW - timedelta(minutes=1),
            urgency="routine",
        )
        with self.assertRaises(se.SeriousEventError):
            bare_ep.is_live_at(NOW)
        with self.assertRaises(se.SeriousEventError):
            se.is_mode_active_for_notice(bare_ep, tenant_id=T_A, now=NOW)
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="urgent",
                safety_adjacent=True,
                channels=("sms",),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=15,
                now=NOW,
                mode=bare_ep,
                tenant_id=T_A,
            )
        with self.assertRaises(se.SeriousEventError):
            se.schedule_pending_notices([item], mode=bare_ep, tenant_id=T_A, now=NOW)

        # Uninitialized, partially initialized, and attribute-deleted NoticeScheduleItem
        bare_item = object.__new__(se.NoticeScheduleItem)
        partial_item = object.__new__(se.NoticeScheduleItem)
        object.__setattr__(partial_item, "notice_id", NOTICE_1)
        deleted_attr_item = se.NoticeScheduleItem(
            notice_id=NOTICE_1,
            created_at=NOW - timedelta(minutes=1),
            urgency="routine",
        )
        object.__delattr__(deleted_attr_item, "notice_id")

        for label, bad_item in (
            ("bare_object_new", bare_item),
            ("partial_object_new", partial_item),
            ("deleted_attr", deleted_attr_item),
        ):
            with self.subTest(item=label):
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        [bad_item], mode=None, tenant_id=T_A, now=NOW
                    )

    def test_3623_live_modes_ordered_exact_utc_microsecond_order_no_float_timestamp(self):
        # Year 9999: IEEE-754 float `.timestamp()` loses microsecond resolution
        # (`t1.timestamp() == t2.timestamp()`), so exact UTC datetime ordering is required.
        t1 = datetime(9999, 12, 31, 10, 0, 0, 1, tzinfo=timezone.utc)
        t2 = datetime(9999, 12, 31, 10, 0, 0, 2, tzinfo=timezone.utc)
        now_far = datetime(9999, 12, 31, 10, 5, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(t1.timestamp(), t2.timestamp())

        ep_older = _valid_episode(
            mode_id=MODE_1, scope_zone="zone-a", activated_at=t1, ttl_minutes=30
        )
        ep_newer = _valid_episode(
            mode_id=MODE_2, scope_zone="zone-a", activated_at=t2, ttl_minutes=30
        )
        ordered = se._live_modes_ordered(
            [ep_older, ep_newer], tenant_id=T_A, now_utc=now_far
        )
        self.assertEqual([e.mode_id for e in ordered], [MODE_2, MODE_1])

        # AST guard: _live_modes_ordered must not call .timestamp() or .astimezone()
        tree = ast.parse(SERIOUS_EVENT_MOD.read_text(encoding="utf-8"))
        fn = next(
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "_live_modes_ordered"
        )
        attrs = {
            sub.func.attr
            for sub in ast.walk(fn)
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
        }
        self.assertNotIn("timestamp", attrs)
        self.assertNotIn("astimezone", attrs)

    def test_3623_system_actor_is_immutable_mapping_proxy_and_stages_cleanly(self):
        self.assertIsInstance(se._SYSTEM_ACTOR, MappingProxyType)
        self.assertEqual(se._SYSTEM_ACTOR["type"], "system_job")
        self.assertEqual(se._SYSTEM_ACTOR["ref"], "notify.serious_event")
        with self.assertRaises(TypeError):
            se._SYSTEM_ACTOR["type"] = "human"  # type: ignore[index]

        captured: list[tuple] = []

        class _Cur:
            def execute(self, sql, params=None):
                captured.append((sql, params))

        se._stage_serious_event_proof(
            _Cur(),
            tenant_id=T_A,
            literal="degrade.exited",
            actor=se._SYSTEM_ACTOR,
            payload={"mode": "serious_event", "action": "expired"},
        )
        self.assertEqual(len(captured), 1)
        payload = json.loads(captured[0][1][2])
        self.assertEqual(
            payload["_actor"],
            {"type": "system_job", "ref": "notify.serious_event"},
        )

    def test_3623_require_aware_utc_catches_arbitrary_utcoffset_exceptions(self):
        for exc_cls in (RuntimeError, KeyError, ZeroDivisionError, AttributeError):
            class _HostileTz(tzinfo):
                def utcoffset(self, dt, _e=exc_cls):
                    raise _e("hostile_utcoffset_boom")

                def tzname(self, dt):
                    return "HOSTILE"

                def dst(self, dt):
                    return timedelta(0)

            bad_dt = datetime(2026, 8, 7, 10, 0, tzinfo=_HostileTz())
            with self.subTest(exc=exc_cls.__name__):
                with self.assertRaises(se.SeriousEventError):
                    se.require_aware_utc(bad_dt)

    def test_3623_hostile_repr_and_uuid_reflection_and_forged_uuid_eliminated(self):
        hostile = _HostileRepr()
        act = NOW - timedelta(minutes=10)
        exp = act + timedelta(minutes=60)

        # 1) SeriousEventEpisode.__post_init__ ended_reason=HostileRepr
        with self.assertRaises(se.SeriousEventError):
            se.SeriousEventEpisode(
                tenant_id=T_A,
                mode_id=MODE_1,
                activated_by="dean-rivera",
                reason="Active emergency",
                scope_zone=None,
                activated_at=act,
                ttl_minutes=60,
                expires_at=exp,
                ended_at=NOW,
                ended_reason=hostile,  # type: ignore[arg-type]
            )

        # 2) _validate_channels([HostileRepr])
        with self.assertRaises(se.SeriousEventError):
            se._validate_channels([hostile])

        # 3) _validate_channel_set([HostileRepr])
        with self.assertRaises(se.SeriousEventError):
            se._validate_channel_set([hostile], name="opted_out_channels")

        # 4) schedule_pending_notices item.recipient_count=HostileRepr
        bad_rc_item = se.NoticeScheduleItem(
            notice_id=NOTICE_1,
            created_at=act,
            urgency="routine",
            recipient_count=hostile,  # type: ignore[arg-type]
        )
        with self.assertRaises(se.SeriousEventError):
            se.schedule_pending_notices([bad_rc_item], mode=None, tenant_id=T_A, now=NOW)

        # 5) _validate_uuid must NOT reflect raw caller-supplied secret/PII string
        secret_probe = "raw-secret-pii-value"
        with self.assertRaises(se.SeriousEventError) as ctx:
            se._validate_uuid(secret_probe, name="tenant_id")
        self.assertNotIn(secret_probe, str(ctx.exception))
        if ctx.exception.__cause__ is not None:
            self.assertNotIn(secret_probe, str(ctx.exception.__cause__))

        # 6) Forged object.__new__(uuid.UUID) with missing/out-of-bounds .int
        bare_uuid = object.__new__(uuid.UUID)
        neg_uuid = object.__new__(uuid.UUID)
        object.__setattr__(neg_uuid, "int", -1)
        huge_uuid = object.__new__(uuid.UUID)
        object.__setattr__(huge_uuid, "int", 1 << 128)
        str_int_uuid = object.__new__(uuid.UUID)
        object.__setattr__(str_int_uuid, "int", "not-an-int")

        for label, bad_u in (
            ("bare_uuid", bare_uuid),
            ("neg_int_uuid", neg_uuid),
            ("overflow_int_uuid", huge_uuid),
            ("str_int_uuid", str_int_uuid),
        ):
            with self.subTest(forged_uuid=label):
                with self.assertRaises(se.SeriousEventError):
                    se._validate_uuid(bad_u, name="tenant_id")
                bad_row = (
                    bad_u,
                    MODE_1,
                    "dean-rivera",
                    "Emergency",
                    None,
                    act,
                    60,
                    exp,
                    None,
                    None,
                    None,
                    None,
                    None,
                )
                with self.assertRaises(se.SeriousEventError):
                    se._row_to_episode(bad_row)

    def test_3623_standing_gates_human_literal_pin_and_no_forbidden_constructs(self):
        src = SERIOUS_EVENT_MOD.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(SERIOUS_EVENT_MOD))
        human_consts = [
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and n.value == "human"
        ]
        self.assertEqual(
            len(human_consts),
            1,
            f"test_human_act_actor.py pins notify/serious_event.py to EXACTLY 1 'human' constant, got {len(human_consts)}",
        )
        self.assertNotIn("__getattribute__", src)
        self.assertNotIn("sys.modules.get", src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                self.assertNotIn(
                    node.func.attr,
                    ("strip", "lstrip", "rstrip"),
                    f"forbidden .{node.func.attr}() in serious_event.py",
                )


class Issue3624ConnectionHealthAndIsolationFailClosedTest(unittest.TestCase):
    """[P1] #3624: shared fail-closed connection-health preflight, strict
    TransactionStatus pointer identity, zero IDLE->INTRANS / LOCK TABLE leak
    on info=None/closed/broken/INERROR/UNKNOWN, and strict READ COMMITTED guard."""

    def _make_probe_conn(
        self,
        *,
        autocommit=True,
        closed=False,
        broken=False,
        info="DEFAULT_IDLE",
        include_autocommit: bool = True,
        include_info: bool = True,
    ):
        tx_entries: list[int] = []
        cursor_entries: list[int] = []

        class _Cur:
            def __enter__(self):
                cursor_entries.append(1)
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                raise AssertionError(f"SQL must not execute on unhealthy conn: {sql}")

            def fetchone(self):
                return (T_A,)

            def fetchall(self):
                return []

        class _Tx:
            def __enter__(self):
                tx_entries.append(1)
                return self

            def __exit__(self, *a):
                return False

        attrs: dict[str, object] = {
            "closed": closed,
            "broken": broken,
            "cursor": lambda self_c: _Cur(),
            "transaction": lambda self_c: _Tx(),
        }
        if include_autocommit:
            attrs["autocommit"] = autocommit
        if include_info:
            attrs["info"] = (
                SimpleNamespace(transaction_status=_tx_idle())
                if info == "DEFAULT_IDLE"
                else info
            )
        conn_cls = type("_ProbeConn", (), attrs)
        return conn_cls(), tx_entries, cursor_entries

    def _unhealthy_conns(self):
        cases: list[tuple[str, object]] = [
            ("none_conn", None),
            ("closed_true", self._make_probe_conn(closed=True)),
            ("closed_int_1", self._make_probe_conn(closed=1)),
            ("closed_evil_int", self._make_probe_conn(closed=_EvilInt(1))),
            ("closed_hostile_bool", self._make_probe_conn(closed=_HostileBool())),
            ("broken_true", self._make_probe_conn(broken=True)),
            ("broken_int_1", self._make_probe_conn(broken=1)),
            ("broken_hostile_bool", self._make_probe_conn(broken=_HostileBool())),
            ("info_none_autocommit_false", self._make_probe_conn(autocommit=False, info=None)),
            ("info_none_autocommit_true", self._make_probe_conn(autocommit=True, info=None)),
            ("info_missing_autocommit_false", self._make_probe_conn(autocommit=False, include_info=False)),
            ("status_inerror", self._make_probe_conn(info=SimpleNamespace(transaction_status=_tx_inerror()))),
            ("status_unknown", self._make_probe_conn(info=SimpleNamespace(transaction_status=_tx_unknown()))),
            ("status_active", self._make_probe_conn(info=SimpleNamespace(transaction_status=_tx_active()))),
            ("closed_1_plus_inerror", self._make_probe_conn(closed=1, info=SimpleNamespace(transaction_status=_tx_inerror()))),
            ("broken_true_plus_unknown", self._make_probe_conn(broken=True, info=SimpleNamespace(transaction_status=_tx_unknown()))),
            ("status_float_zero", self._make_probe_conn(info=SimpleNamespace(transaction_status=0.0))),
            ("status_decimal_zero", self._make_probe_conn(info=SimpleNamespace(transaction_status=Decimal(0)))),
            ("status_bool_false", self._make_probe_conn(info=SimpleNamespace(transaction_status=False))),
            ("status_always_eq", self._make_probe_conn(info=SimpleNamespace(transaction_status=_AlwaysEq()))),
            ("status_hostile_repr", self._make_probe_conn(info=SimpleNamespace(transaction_status=_HostileRepr()))),
            ("status_none", self._make_probe_conn(info=SimpleNamespace(transaction_status=None))),
            ("autocommit_hostile_repr", self._make_probe_conn(autocommit=_HostileRepr())),
        ]
        if _PG_TX_STATUS is not None:
            forged_tx = int.__new__(_PG_TX_STATUS, 0)
            cases.append(
                ("status_raw_int_0", self._make_probe_conn(info=SimpleNamespace(transaction_status=0)))
            )
            cases.append(
                ("status_forged_int_new_enum", self._make_probe_conn(info=SimpleNamespace(transaction_status=forged_tx)))
            )
        return cases

    def test_3624_snapshot_entries_reject_all_unhealthy_connections(self):
        cases = list(self._unhealthy_conns())
        cases.extend([
            ("autocommit_false_idle", self._make_probe_conn(autocommit=False)),
            ("intrans", self._make_probe_conn(autocommit=True, info=SimpleNamespace(transaction_status=_tx_intrans()))),
        ])
        for label, item in cases:
            if item is None:
                conn, tx_entries, cursor_entries = None, [], []
            else:
                conn, tx_entries, cursor_entries = item
            for fn_name, fn in (
                (
                    "evaluate_notice_dispatch_posture",
                    lambda c: se.evaluate_notice_dispatch_posture(
                        c, tenant_id=T_A, notice_id=NOTICE_1, now=NOW
                    ),
                ),
                (
                    "order_pending_outbox_items",
                    lambda c: se.order_pending_outbox_items(
                        c, tenant_id=T_A, now=NOW
                    ),
                ),
            ):
                with self.subTest(entry=fn_name, case=label):
                    with self.assertRaises(se.SeriousEventError):
                        fn(conn)
                    self.assertEqual(tx_entries, [])
                    self.assertEqual(cursor_entries, [])

    def test_3624_readers_and_authority_fail_closed_with_zero_sql(self):
        for label, item in self._unhealthy_conns():
            if item is None:
                conn, tx_entries, cursor_entries = None, [], []
            else:
                conn, tx_entries, cursor_entries = item
            for fn_name, fn in (
                (
                    "require_serious_event_authority",
                    lambda c: se.require_serious_event_authority(
                        c, tenant_id=T_A, actor_ref="dean-rivera", scope_zone=None
                    ),
                ),
                (
                    "active_serious_event_modes",
                    lambda c: se.active_serious_event_modes(
                        c, tenant_id=T_A, now=NOW
                    ),
                ),
                (
                    "active_serious_event_mode",
                    lambda c: se.active_serious_event_mode(
                        c, tenant_id=T_A, now=NOW, scope_zone=None
                    ),
                ),
                (
                    "list_serious_event_episodes",
                    lambda c: se.list_serious_event_episodes(
                        c, tenant_id=T_A, limit=10
                    ),
                ),
            ):
                with self.subTest(entry=fn_name, case=label):
                    with self.assertRaises(se.SeriousEventError):
                        fn(conn)
                    self.assertEqual(tx_entries, [])
                    self.assertEqual(cursor_entries, [])

    def test_3624_write_mutators_preflight_connection_health_before_transaction(self):
        for label, item in self._unhealthy_conns():
            if item is None:
                conn, tx_entries, cursor_entries = None, [], []
            else:
                conn, tx_entries, cursor_entries = item
            for fn_name, fn in (
                (
                    "activate_serious_event_mode",
                    lambda c: se.activate_serious_event_mode(
                        c,
                        tenant_id=T_A,
                        actor_ref="dean-rivera",
                        reason="Active emergency",
                        now=NOW,
                        ttl_minutes=30,
                    ),
                ),
                (
                    "renew_serious_event_mode",
                    lambda c: se.renew_serious_event_mode(
                        c,
                        tenant_id=T_A,
                        mode_id=MODE_1,
                        actor_ref="dean-rivera",
                        reason="Continued emergency",
                        now=NOW,
                        ttl_minutes=30,
                    ),
                ),
                (
                    "stand_down_serious_event_mode",
                    lambda c: se.stand_down_serious_event_mode(
                        c,
                        tenant_id=T_A,
                        mode_id=MODE_1,
                        actor_ref="dean-rivera",
                        reason="All clear",
                        now=NOW,
                    ),
                ),
                (
                    "expire_serious_event_modes",
                    lambda c: se.expire_serious_event_modes(
                        c, tenant_id=T_A, now=NOW
                    ),
                ),
            ):
                with self.subTest(entry=fn_name, case=label):
                    with self.assertRaises(se.SeriousEventError):
                        fn(conn)
                    self.assertEqual(tx_entries, [])
                    self.assertEqual(cursor_entries, [])

    def test_3624_expire_serious_event_modes_strict_read_committed_and_no_hostile_repr(self):
        def _run_with_cursor(cur_obj):
            class _Conn:
                autocommit = True
                closed = False
                broken = False
                info = SimpleNamespace(transaction_status=_tx_idle())

                def transaction(self):
                    class _Tx:
                        def __enter__(self_tx):
                            return self_tx

                        def __exit__(self_tx, *a):
                            return False

                    return _Tx()

                def cursor(self):
                    return cur_obj

            with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
                return se.expire_serious_event_modes(_Conn(), tenant_id=T_A, now=NOW)

        # 1) Cursor lacking fetchone completely -> ValueError naming READ COMMITTED
        class _NoFetchoneCur:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                if "UPDATE" in str(sql):
                    raise AssertionError("UPDATE must not execute without fetchone")

        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            _run_with_cursor(_NoFetchoneCur())

        # 2) Cursor with non-callable fetchone -> ValueError naming READ COMMITTED
        class _NonCallableFetchoneCur(_NoFetchoneCur):
            fetchone = "not-callable"

        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            _run_with_cursor(_NonCallableFetchoneCur())

        # 3) Bad isolation values: AlwaysEqStr, str subclass, HostileRepr, None, empty tuple, non-str
        for label, row_val in (
            ("always_eq_str", (_AlwaysEqStr("repeatable read"),)),
            ("str_subclass", (_StrSub("read committed"),)),
            ("hostile_repr", (_HostileRepr(),)),
            ("none_row", None),
            ("empty_tuple", ()),
            ("int_isolation", (123,)),
            ("repeatable_read", ("repeatable read",)),
        ):
            class _BadIsoCur(_NoFetchoneCur):
                def fetchone(self, _rv=row_val):
                    return _rv

            with self.subTest(isolation_case=label):
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    _run_with_cursor(_BadIsoCur())

        # 4) Exact tuple or list containing exact str "read committed" succeeds cleanly
        for good_row in (("read committed",), ["read committed"]):
            class _GoodIsoCur:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def execute(self, sql, params=None):
                    pass

                def fetchone(self, _r=good_row):
                    return _r

                def fetchall(self):
                    return []

            with self.subTest(good_iso_row_type=type(good_row).__name__):
                self.assertEqual(_run_with_cursor(_GoodIsoCur()), [])

    def test_3624_single_read_toctou_missing_autocommit_non_callable_cursor_tx_and_spoof_tuple(self):
        # [P1-1] Single-read TOCTOU: flipping autocommit/info/transaction_status on 2nd read
        class _ToctouInfo:
            def __init__(self, first_status=None):
                self.reads = 0
                self._first_status = _tx_idle() if first_status is None else first_status

            @property
            def transaction_status(self):
                self.reads += 1
                if self.reads == 1:
                    return self._first_status
                return _tx_inerror()

        class _ToctouConn:
            closed = False
            broken = False

            def __init__(self, first_ac: bool, second_ac: bool, *, first_status=None):
                self._ac_reads = 0
                self._info_reads = 0
                self._first_ac = first_ac
                self._second_ac = second_ac
                self._info_obj = _ToctouInfo(first_status=first_status)
                self.tx_entries = 0

            @property
            def autocommit(self):
                self._ac_reads += 1
                return self._first_ac if self._ac_reads == 1 else self._second_ac

            @property
            def info(self):
                self._info_reads += 1
                return self._info_obj if self._info_reads == 1 else None

            def transaction(self):
                outer = self

                class _Tx:
                    def __enter__(self_tx):
                        outer.tx_entries += 1
                        return self_tx

                    def __exit__(self_tx, *a):
                        return False

                return _Tx()

            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        pass

                    def fetchone(self_c):
                        return None

                    def fetchall(self_c):
                        return []

                return _Cur()

        # 1a) _require_idle_autocommit_connection reads autocommit, info, transaction_status ONCE
        # on BOTH happy path (IDLE) and error path (INTRANS -> never re-reads info/status!)
        c_snap = _ToctouConn(True, False)
        se._require_idle_autocommit_connection(c_snap, caller="test_snap")
        self.assertEqual(c_snap._ac_reads, 1)
        self.assertEqual(c_snap._info_reads, 1)
        self.assertEqual(c_snap._info_obj.reads, 1)

        c_intrans = _ToctouConn(True, False, first_status=_tx_intrans())
        with self.assertRaises(se.SeriousEventError) as ctx_intrans:
            se._require_idle_autocommit_connection(c_intrans, caller="test_snap_intrans")
        self.assertEqual(c_intrans._ac_reads, 1)
        self.assertEqual(c_intrans._info_reads, 1)
        self.assertEqual(c_intrans._info_obj.reads, 1)
        self.assertNotIn("INERROR", str(ctx_intrans.exception))
        if _PG_TX_STATUS is not None:
            self.assertIn("INTRANS", str(ctx_intrans.exception))

        # 1b) All 3 readers read autocommit ONCE (so False->True flip still wraps in tx!)
        for name, fn in (
            ("active_serious_event_modes", lambda c: se.active_serious_event_modes(c, tenant_id=T_A, now=NOW)),
            ("active_serious_event_mode", lambda c: se.active_serious_event_mode(c, tenant_id=T_A, now=NOW)),
            ("list_serious_event_episodes", lambda c: se.list_serious_event_episodes(c, tenant_id=T_A, limit=5)),
        ):
            with self.subTest(toctou_reader=name):
                c_rd = _ToctouConn(False, True)
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
                    fn(c_rd)
                self.assertEqual(c_rd._ac_reads, 1)
                self.assertEqual(c_rd._info_reads, 1)
                self.assertEqual(c_rd._info_obj.reads, 1)
                self.assertEqual(c_rd.tx_entries, 1)

        # [P1-2] Connection with .info (IDLE) present but missing .autocommit fails closed
        class _InfoNoAutocommitConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=_tx_idle())

            def cursor(self):
                raise AssertionError("cursor must not be called when autocommit is missing")

            def transaction(self):
                raise AssertionError("transaction must not be called when autocommit is missing")

        for name, fn in (
            ("active_serious_event_modes", lambda c: se.active_serious_event_modes(c, tenant_id=T_A, now=NOW)),
            ("active_serious_event_mode", lambda c: se.active_serious_event_mode(c, tenant_id=T_A, now=NOW)),
            ("list_serious_event_episodes", lambda c: se.list_serious_event_episodes(c, tenant_id=T_A, limit=5)),
            ("require_serious_event_authority", lambda c: se.require_serious_event_authority(c, tenant_id=T_A, actor_ref="dean-rivera")),
            ("activate_serious_event_mode", lambda c: se.activate_serious_event_mode(c, tenant_id=T_A, actor_ref="dean-rivera", reason="Emergency", now=NOW)),
        ):
            with self.subTest(missing_autocommit=name):
                with self.assertRaises(se.SeriousEventError):
                    fn(_InfoNoAutocommitConn())

        # [P1-3] Missing/non-callable .cursor and .transaction raise SeriousEventError (never AttributeError/TypeError)
        no_cursor = SimpleNamespace(
            autocommit=True,
            closed=False,
            broken=False,
            info=SimpleNamespace(transaction_status=_tx_idle()),
            transaction=lambda: None,
        )
        bad_cursor = SimpleNamespace(
            autocommit=True,
            closed=False,
            broken=False,
            info=SimpleNamespace(transaction_status=_tx_idle()),
            cursor="not-callable",
            transaction=lambda: None,
        )
        def _boom_cursor():
            raise AssertionError("cursor must not be called when transaction() is missing/non-callable")

        no_tx_ac_false = SimpleNamespace(
            autocommit=False,
            closed=False,
            broken=False,
            info=SimpleNamespace(transaction_status=_tx_idle()),
            cursor=_boom_cursor,
        )
        bad_tx_ac_true = SimpleNamespace(
            autocommit=True,
            closed=False,
            broken=False,
            info=SimpleNamespace(transaction_status=_tx_idle()),
            cursor=_boom_cursor,
            transaction="not-callable",
        )
        for label, bad_c in (("no_cursor", no_cursor), ("bad_cursor", bad_cursor)):
            for fn_name, fn in (
                ("active_serious_event_modes", lambda c: se.active_serious_event_modes(c, tenant_id=T_A, now=NOW)),
                ("active_serious_event_mode", lambda c: se.active_serious_event_mode(c, tenant_id=T_A, now=NOW)),
                ("list_serious_event_episodes", lambda c: se.list_serious_event_episodes(c, tenant_id=T_A, limit=5)),
                ("require_serious_event_authority", lambda c: se.require_serious_event_authority(c, tenant_id=T_A, actor_ref="dean-rivera")),
                ("activate_serious_event_mode", lambda c: se.activate_serious_event_mode(c, tenant_id=T_A, actor_ref="dean-rivera", reason="Emergency", now=NOW)),
                ("renew_serious_event_mode", lambda c: se.renew_serious_event_mode(c, tenant_id=T_A, mode_id=MODE_1, actor_ref="dean-rivera", reason="Renew", now=NOW)),
                ("stand_down_serious_event_mode", lambda c: se.stand_down_serious_event_mode(c, tenant_id=T_A, mode_id=MODE_1, actor_ref="dean-rivera", reason="Clear", now=NOW)),
                ("expire_serious_event_modes", lambda c: se.expire_serious_event_modes(c, tenant_id=T_A, now=NOW)),
                ("evaluate_notice_dispatch_posture", lambda c: se.evaluate_notice_dispatch_posture(c, tenant_id=T_A, notice_id=NOTICE_1, now=NOW)),
                ("order_pending_outbox_items", lambda c: se.order_pending_outbox_items(c, tenant_id=T_A, now=NOW)),
            ):
                with self.subTest(missing_cursor=label, entry=fn_name):
                    with self.assertRaises(se.SeriousEventError):
                        fn(bad_c)

        for fn_name, fn in (
            ("active_serious_event_modes", lambda c: se.active_serious_event_modes(c, tenant_id=T_A, now=NOW)),
            ("active_serious_event_mode", lambda c: se.active_serious_event_mode(c, tenant_id=T_A, now=NOW)),
            ("list_serious_event_episodes", lambda c: se.list_serious_event_episodes(c, tenant_id=T_A, limit=5)),
            ("require_serious_event_authority", lambda c: se.require_serious_event_authority(c, tenant_id=T_A, actor_ref="dean-rivera")),
        ):
            with self.subTest(missing_tx_ac_false=fn_name):
                with self.assertRaises(se.SeriousEventError):
                    fn(no_tx_ac_false)

        for fn_name, fn in (
            ("activate_serious_event_mode", lambda c: se.activate_serious_event_mode(c, tenant_id=T_A, actor_ref="dean-rivera", reason="Emergency", now=NOW)),
            ("renew_serious_event_mode", lambda c: se.renew_serious_event_mode(c, tenant_id=T_A, mode_id=MODE_1, actor_ref="dean-rivera", reason="Renew", now=NOW)),
            ("stand_down_serious_event_mode", lambda c: se.stand_down_serious_event_mode(c, tenant_id=T_A, mode_id=MODE_1, actor_ref="dean-rivera", reason="Clear", now=NOW)),
            ("expire_serious_event_modes", lambda c: se.expire_serious_event_modes(c, tenant_id=T_A, now=NOW)),
            ("evaluate_notice_dispatch_posture", lambda c: se.evaluate_notice_dispatch_posture(c, tenant_id=T_A, notice_id=NOTICE_1, now=NOW)),
            ("order_pending_outbox_items", lambda c: se.order_pending_outbox_items(c, tenant_id=T_A, now=NOW)),
            ("require_serious_event_authority", lambda c: se.require_serious_event_authority(c, tenant_id=T_A, actor_ref="dean-rivera")),
        ):
            with self.subTest(bad_tx_ac_true=fn_name):
                with self.assertRaises(se.SeriousEventError):
                    fn(bad_tx_ac_true)

        # Preserve autocommit=True, IDLE test doubles lacking .transaction on all 3 bare readers
        class _IdleAutocommitNoTxConn:
            autocommit = True
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=_tx_idle())

            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        pass

                    def fetchone(self_c):
                        return None

                    def fetchall(self_c):
                        return []

                return _Cur()

        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            self.assertEqual(
                se.list_serious_event_episodes(_IdleAutocommitNoTxConn(), tenant_id=T_A, limit=5),
                [],
            )
            self.assertEqual(
                se.active_serious_event_modes(_IdleAutocommitNoTxConn(), tenant_id=T_A, now=NOW),
                [],
            )
            self.assertIsNone(
                se.active_serious_event_mode(_IdleAutocommitNoTxConn(), tenant_id=T_A, now=NOW)
            )

        # [P1-4] SpoofTuple, HostileTuple, SpoofList & HostileList in expire_serious_event_modes isolation check
        class _SpoofTuple(tuple):
            def __getitem__(self, idx):
                return "read committed"

        class _HostileTuple(tuple):
            def __getitem__(self, idx):
                raise RuntimeError("hostile_tuple_getitem")

        class _SpoofList(list):
            def __getitem__(self, idx):
                return "read committed"

        class _HostileList(list):
            def __getitem__(self, idx):
                raise RuntimeError("hostile_list_getitem")

        for label, bad_row in (
            ("spoof_tuple", _SpoofTuple(("repeatable read",))),
            ("hostile_tuple", _HostileTuple(("repeatable read",))),
            ("spoof_list", _SpoofList(["repeatable read"])),
            ("hostile_list", _HostileList(["repeatable read"])),
        ):
            class _RowCur:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def execute(self, sql, params=None):
                    if "UPDATE" in str(sql):
                        raise AssertionError("UPDATE must not execute on spoofed isolation row")

                def fetchone(self, _r=bad_row):
                    return _r

            class _RowConn:
                autocommit = True
                closed = False
                broken = False
                info = SimpleNamespace(transaction_status=_tx_idle())

                def transaction(self):
                    class _Tx:
                        def __enter__(self_tx):
                            return self_tx

                        def __exit__(self_tx, *a):
                            return False

                    return _Tx()

                def cursor(self):
                    return _RowCur()

            with self.subTest(isolation_row_type=label):
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
                    with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                        se.expire_serious_event_modes(_RowConn(), tenant_id=T_A, now=NOW)

    def test_3623_init_subclass_refused_on_episode_and_notice_item(self):
        with self.assertRaises(TypeError):
            class _SubEp(se.SeriousEventEpisode):
                pass
        with self.assertRaises(TypeError):
            type("_DynSubEp", (se.SeriousEventEpisode,), {})
        with self.assertRaises(TypeError):
            class _SubItem(se.NoticeScheduleItem):
                pass
        with self.assertRaises(TypeError):
            type("_DynSubItem", (se.NoticeScheduleItem,), {})


if __name__ == "__main__":
    unittest.main()
