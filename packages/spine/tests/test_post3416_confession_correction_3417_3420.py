"""Wave Post-#3416-A (#3417 [P0], #3418 [P1], #3419 [P1], #3420 [P1]) —
zero-DB witnesses for `notify/confession.py` and `notify/correction.py`.

Covers every mechanism in #3417-#3420 plus proactive hardening atop main@e4a72b16:
  1. #3420 [P1]: `mint_correction_audience()` enforces `assert_active_card()`
     BEFORE querying `spine.memberships` or calling `expand()` /
     `union_declared_dependencies()`, closing both the §5.5 anti-locating
     bypass on all four §5.9 terminal card states (`resolved`,
     `closed_unverified`, `closed_not_campus`, `merged`) and the `seeds is None`
     member-existence oracle.
  2. #3417 [P0]: `CrossTenantStr`, `EvilUUID`, `SplitUuidStr`, and metaclass
     `__eq__`-spoofing types are rejected fail-closed before any SQL or
     `pg_advisory_lock` across all 10 public entry points in `confession.py`
     and `correction.py`, and dead `_canonical_uuid` is removed.
  3. #3418 [P1]: `FlipTzToHostLocal` (under `TZ=UTC+8`), `FlipTzShiftFuture`,
     `timedelta`-subclass offsets, and naive/`datetime`-subclass expiries are
     rejected via `compose._require_aware_utc_expiry` (at most 1 `utcoffset()`
     call, never `astimezone()`), while valid future non-UTC instants normalize
     to exact UTC `datetime`.
  4. #3419 [P1]: `confession_reach()`, `confession_told_first()`,
     `correction_holds()`, and `active_correction_holds()` on `autocommit=False,
     IDLE` wrap reads in `SET TRANSACTION READ ONLY`, leaving `conn` `IDLE` on
     success, handled `reach_unreadable`, `ValueError`, and SQL error (never
     leaking `INTRANS` or `INERROR`), while preserving caller-owned `INTRANS`.
  5. Connection health & IntEnum `==` fail-open hardening: `conn=None`,
     `closed=True`, `closed=1`, `broken=True`, `broken=1`, `info=None`,
     `INERROR`, `UNKNOWN`, `tx_status=False` (`False == 0`), `tx_status=0`, and
     `EvilStatus(int)` overriding `__eq__`/`__ne__` all fail closed with
     `ValueError` and zero domain SQL / advisory lock calls.
  6. `HostileRepr` safety: untrusted objects whose `__repr__()` raises
     `RuntimeError` (including `HostileReprTz` inside an exact `datetime`)
     never trigger `__repr__()` in refusal messages across all entry points.
  7. Proactive payload/container hardening: `issue_correction()` rejects
     `memoryview` containers cleanly; `_authorize_under_the_lease_record()`
     rejects non-dict JSONB payloads, non-UUID `corrects_notice_id`, non-str
     `reason`, and non-str `actor_ref` with `ValueError`.

Fictional data only (`example.edu`, `555-01xx`). No database required.
"""
from __future__ import annotations

import os
import pathlib
import sys
import time
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest import mock
from uuid import UUID

from psycopg import pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify import correction as correction_mod  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-000000003417"
TENANT_B = "00000000-0000-4000-8000-000000003499"
CARD_ID = "11111111-1111-4111-8111-111111113417"
ORIG_NOTICE_ID = "22222222-2222-4222-8222-222222223417"
CONF_NOTICE_ID = "33333333-3333-4333-8333-333333333417"
CORR_EVENT_ID = "44444444-4444-4444-8444-444444443417"
DECOY_EVENT_ID = "55555555-5555-4555-8555-555555553417"
ORIG_EVENT_ID = "66666666-6666-4666-8666-666666663417"
SNAP_ID = "77777777-7777-4777-8777-777777773417"
MEMBERSHIP_ID = "88888888-8888-4888-8888-888888883417"
OP_ID = "99999999-9999-4999-8999-999999993417"

AUTHORIZER = {"operator_id": OP_ID, "handle": "ops-lead"}
FUTURE_EXPIRY = datetime(2099, 6, 15, 12, 0, tzinfo=timezone.utc)
NOW = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)


class _CrossTenantStr(str):
    """Carries victim UUID in its C buffer while `__str__()` returns decoy."""

    def __new__(cls, c_buf: str, spoofed: str):
        obj = super().__new__(cls, c_buf)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _EvilUUID(UUID):
    """Carries victim UUID in `.hex`/`.bytes` while `__str__()` returns decoy."""

    def __init__(self, real_hex: str, spoofed: str):
        super().__init__(real_hex)
        object.__setattr__(self, "_spoofed", spoofed)

    def __str__(self) -> str:
        return self._spoofed


class _HostileRepr:
    """Raises `RuntimeError` if `__repr__()` or `__str__()` is ever called."""

    def __repr__(self) -> str:
        raise RuntimeError("HOSTILE_REPR_TRIGGERED")

    def __str__(self) -> str:
        raise RuntimeError("HOSTILE_STR_TRIGGERED")


class _HostileReprStr(str):
    def __repr__(self) -> str:
        raise RuntimeError("HOSTILE_REPR_STR_TRIGGERED")


class _HostileReprTz(tzinfo):
    """Valid tzinfo whose `__repr__()` explodes when `repr(datetime)` runs."""

    def utcoffset(self, dt):
        return timedelta(0)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "HOSTILE"

    def __repr__(self) -> str:
        raise RuntimeError("HOSTILE_TZ_REPR_TRIGGERED")


class _FlipTzToHostLocal(tzinfo):
    """Returns `timedelta(0)` on call 1 and `None` on call 2 (#3418)."""

    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0) if self.calls == 1 else None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP_LOCAL"


class _FlipTzShiftFuture(tzinfo):
    """Returns `timedelta(0)` on call 1 and `-23h` on call 2 (#3418)."""

    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0) if self.calls == 1 else timedelta(hours=-23)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP_SHIFT"


class _EvilTimedelta(timedelta):
    pass


class _EvilStatus(int):
    """Int subclass spoofing `== TransactionStatus.IDLE` and `!= IDLE` -> False."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class _SpyConn:
    """Faithful psycopg3 connection spy supporting `autocommit=False`/`True`,
    `closed`/`broken`, `info`/`transaction_status`, and SQL recording."""

    def __init__(
        self,
        handler=None,
        *,
        autocommit: bool = False,
        initial_status=pq.TransactionStatus.IDLE,
        closed=False,
        broken=False,
        info_none: bool = False,
    ):
        self._handler = handler
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = (
            None
            if info_none
            else SimpleNamespace(transaction_status=initial_status)
        )
        self.queries: list[tuple[str, object]] = []
        self.pre_tx_queries = 0
        self.commits = 0
        self.rollbacks = 0
        self.savepoints = 0
        self.read_only_statements = 0
        self.rowcount = 0
        self._rows: list[tuple] = []
        self.connection = self

    @contextmanager
    def cursor(self):
        yield self

    @contextmanager
    def transaction(self):
        if self.info is not None and self.info.transaction_status is pq.TransactionStatus.INTRANS:
            self.savepoints += 1
            yield
            return
        if self.info is not None:
            self.info.transaction_status = pq.TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            if self.info is not None:
                self.info.transaction_status = pq.TransactionStatus.IDLE
            raise
        else:
            self.commits += 1
            if self.info is not None:
                self.info.transaction_status = pq.TransactionStatus.IDLE

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        if (
            not self.autocommit
            and self.info is not None
            and self.info.transaction_status is pq.TransactionStatus.IDLE
        ):
            self.pre_tx_queries += 1
            self.info.transaction_status = pq.TransactionStatus.INTRANS
        self.queries.append((q, params))
        if q == "SET TRANSACTION READ ONLY":
            self.read_only_statements += 1
            self._rows, self.rowcount = [], 0
            return
        if self._handler is None:
            raise AssertionError(f"unexpected SQL executed: {q}")
        try:
            self._rows, self.rowcount = self._handler(q, params)
        except BaseException:
            if (
                not self.autocommit
                and self.info is not None
                and self.info.transaction_status is pq.TransactionStatus.INTRANS
            ):
                self.info.transaction_status = pq.TransactionStatus.INERROR
            raise

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


def _valid_thresholds() -> dict:
    return {
        "depth_bound": 2,
        "doubt_expansion": {"doubt": False},
        "freshness_threshold_seconds": 86400,
        "ontology_release": "ont/v1",
        "rules_applied": [],
        "doubt_expansion_ceiling": {
            "consumed": False,
            "ratified_value": "10pct",
            "why": "not consumed",
        },
        "magnitude_seeds": {
            "consumed": False,
            "ratified_value": "5pct",
            "why": "not consumed",
        },
    }


class Issue3420MintAntiLocatingGuardTests(unittest.TestCase):
    """#3420 [P1]: `mint_correction_audience()` must enforce `assert_active_card()`
    before querying `spine.memberships` or calling `expand()`."""

    def _make_handler(self, *, card_base: str, seeds, membership_rows):
        signed_row = ("graph/v1", "criteria/v1", _valid_thresholds(), seeds)

        def _handle(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT s.graph_release_ref, s.criteria_version"):
                return [signed_row], 1
            if q.startswith("SELECT base FROM spine.cards"):
                return [(card_base,)], 1
            if "FROM spine.memberships" in q:
                return list(membership_rows), len(membership_rows)
            if q.startswith("INSERT INTO spine.impact_snapshots"):
                return [(SNAP_ID,)], 1
            if q.startswith("INSERT INTO spine.event_staging"):
                return [], 1
            raise AssertionError(f"unexpected SQL: {q}")

        return _handle

    def test_terminal_cards_never_query_memberships_or_expand_and_eliminate_existence_oracle(self):
        existing_row = (
            "student-exists@example.edu",
            "space-hall",
            "residence",
            "sis.housing",
            NOW - timedelta(hours=1),
            MEMBERSHIP_ID,
        )
        for terminal in ("resolved", "closed_unverified", "closed_not_campus", "merged"):
            for seeds_label, seeds in (("seeds_none", None), ("seeds_present", ["node-1"])):
                for member_label, mrows in (("member_exists", [existing_row]), ("member_missing", [])):
                    with self.subTest(terminal=terminal, seeds=seeds_label, member=member_label):
                        conn = _SpyConn(
                            self._make_handler(
                                card_base=terminal,
                                seeds=seeds,
                                membership_rows=mrows,
                            ),
                            autocommit=False,
                        )
                        with mock.patch.object(
                            confession_mod, "expand",
                            side_effect=AssertionError("expand() must not run on terminal card"),
                        ):
                            with self.assertRaisesRegex(ValueError, "TERMINAL") as caught:
                                confession_mod.mint_correction_audience(
                                    conn,
                                    tenant_id=TENANT_A,
                                    card_id=CARD_ID,
                                    corrected_notice_id=ORIG_NOTICE_ID,
                                    harmed_recipients=["student-exists@example.edu"],
                                )
                        self.assertIn(terminal, str(caught.exception))
                        self.assertNotIn("cannot be resolved to a membership", str(caught.exception))
                        membership_queries = [
                            q for q, _ in conn.queries if "spine.memberships" in q
                        ]
                        self.assertEqual(
                            membership_queries,
                            [],
                            f"§5.5 anti-locating violation on {terminal}: queried spine.memberships!",
                        )
                        self.assertEqual(conn.rollbacks, 1)
                        self.assertEqual(conn.commits, 0)
                        self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_positive_control_active_and_reopened_cards_still_seal(self):
        existing_row = (
            "student-exists@example.edu",
            "space-hall",
            "residence",
            "sis.housing",
            NOW - timedelta(hours=1),
            MEMBERSHIP_ID,
        )
        for non_terminal in ("active", "reopened_for_correction"):
            with self.subTest(base=non_terminal):
                conn = _SpyConn(
                    self._make_handler(
                        card_base=non_terminal,
                        seeds=None,
                        membership_rows=[existing_row],
                    ),
                    autocommit=False,
                )
                sid = confession_mod.mint_correction_audience(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_ID,
                    corrected_notice_id=ORIG_NOTICE_ID,
                    harmed_recipients=["student-exists@example.edu"],
                )
                self.assertEqual(sid, SNAP_ID)
                self.assertEqual(conn.commits, 1)
                self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)


class Issue3417CrossTenantAndSplitUuidTests(unittest.TestCase):
    """#3417 [P0]: CrossTenantStr, EvilUUID, SplitUuidStr, and metaclass-spoofing
    UUIDs refused before SQL or advisory lock across all 10 entry points."""

    def test_dead_canonical_uuid_helper_removed(self):
        self.assertFalse(hasattr(confession_mod, "_canonical_uuid"))

    def test_cross_tenant_str_evil_uuid_and_meta_spoof_rejected_before_sql_across_all_10_entrypoints(self):
        class _SpoofMeta(type):
            """Metaclass whose `__eq__` returns True against `str` and `UUID`."""
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return other is str or other is UUID or super().__eq__(other)

        class _MetaSpoofStr(str, metaclass=_SpoofMeta):
            pass

        bad_tenants = [
            ("CrossTenantStr", _CrossTenantStr(TENANT_B, TENANT_A)),
            ("EvilUUID", _EvilUUID(TENANT_B, TENANT_A)),
            ("MetaSpoofStr", _MetaSpoofStr(TENANT_A)),
        ]
        entrypoints = [
            ("mint_correction_audience", lambda c, t: confession_mod.mint_correction_audience(
                c, tenant_id=t, card_id=CARD_ID, corrected_notice_id=ORIG_NOTICE_ID, harmed_recipients=["m1@example.edu"])),
            ("compose_and_approve_confession", lambda c, t: confession_mod.compose_and_approve_confession(
                c, tenant_id=t, card_id=CARD_ID, confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera", reason="wrong hall", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("authorize_confession_send", lambda c, t: confession_mod.authorize_confession_send(
                c, tenant_id=t, card_id=CARD_ID, correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("authorize_confession_send_record", lambda c, t: confession_mod.authorize_confession_send_record(
                c, tenant_id=t, card_id=CARD_ID, correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("confession_reach", lambda c, t: confession_mod.confession_reach(
                c, tenant_id=t, notice_id=CONF_NOTICE_ID)),
            ("confession_told_first", lambda c, t: confession_mod.confession_told_first(
                c, tenant_id=t, notice_id=CONF_NOTICE_ID)),
            ("issue_correction", lambda c, t: correction_mod.issue_correction(
                c, tenant_id=t, card_id=CARD_ID, corrects_event_id=ORIG_EVENT_ID,
                reason="wrong hall", actor_ref="dean-rivera")),
            ("reopen_for_correction", lambda c, t: correction_mod.reopen_for_correction(
                c, tenant_id=t, card_id=CARD_ID, actor_ref="dean-rivera", reason="harm found")),
            ("correction_holds", lambda c, t: correction_mod.correction_holds(
                c, tenant_id=t, card_id=CARD_ID)),
            ("active_correction_holds", lambda c, t: correction_mod.active_correction_holds(
                c, tenant_id=t, card_id=CARD_ID)),
        ]
        for ep_name, call in entrypoints:
            for kind, bad_t in bad_tenants:
                with self.subTest(entrypoint=ep_name, payload=kind):
                    conn = _SpyConn(autocommit=True)
                    with self.assertRaises(ValueError):
                        call(conn, bad_t)
                    self.assertEqual(conn.queries, [])

    def test_forged_object_new_uuid_instances_rejected_with_value_error(self):
        """[P1-1]: `object.__new__(UUID)` (uninitialized, negative, >= 2^128,
        non-int, bool) must raise `ValueError` before any SQL or lock."""
        uninit = object.__new__(UUID)
        neg = object.__new__(UUID)
        object.__setattr__(neg, "int", -1)
        overflow = object.__new__(UUID)
        object.__setattr__(overflow, "int", 1 << 128)
        non_int = object.__new__(UUID)
        object.__setattr__(non_int, "int", "boom")
        bool_int = object.__new__(UUID)
        object.__setattr__(bool_int, "int", True)

        for label, bad_uuid in (
            ("uninitialized", uninit),
            ("negative", neg),
            ("overflow_1_lshift_128", overflow),
            ("non_int", non_int),
            ("bool_int", bool_int),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    confession_mod._require_uuid(bad_uuid, field="tenant_id")
                conn_a = _SpyConn(autocommit=True)
                with self.assertRaises(ValueError):
                    confession_mod.authorize_confession_send(
                        conn_a,
                        tenant_id=bad_uuid,
                        card_id=CARD_ID,
                        correction_event_id=CORR_EVENT_ID,
                        expiry=FUTURE_EXPIRY,
                        authorizer=AUTHORIZER,
                    )
                self.assertEqual(conn_a.queries, [])
                conn_b = _SpyConn(autocommit=False)
                with self.assertRaises(ValueError):
                    correction_mod.correction_holds(
                        conn_b, tenant_id=bad_uuid, card_id=CARD_ID
                    )
                self.assertEqual(conn_b.queries, [])
        # Positive control: valid initialized exact UUID passes.
        self.assertEqual(
            confession_mod._require_uuid(UUID(TENANT_A), field="tenant_id"),
            TENANT_A,
        )

    def test_split_uuid_str_on_correction_event_id_never_acquires_advisory_lock(self):
        split_ev = _CrossTenantStr(CORR_EVENT_ID, DECOY_EVENT_ID)
        evil_ev = _EvilUUID(CORR_EVENT_ID, DECOY_EVENT_ID)
        for label, bad_ev in (("SplitUuidStr", split_ev), ("EvilUUID", evil_ev)):
            for fn in (
                confession_mod.authorize_confession_send,
                confession_mod.authorize_confession_send_record,
            ):
                with self.subTest(fn=fn.__name__, payload=label):
                    def _handle(q, _p):
                        if q == "SELECT spine.current_tenant()":
                            return [(TENANT_A,)], 1
                        raise AssertionError(f"should not execute after bad event id: {q}")

                    conn = _SpyConn(_handle, autocommit=True)
                    with self.assertRaises(ValueError):
                        fn(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_ID,
                            correction_event_id=bad_ev,
                            expiry=FUTURE_EXPIRY,
                            authorizer=AUTHORIZER,
                        )
                    lock_sqls = [q for q, _ in conn.queries if "pg_advisory_lock" in q]
                    self.assertEqual(lock_sqls, [])


class Issue3418FlipTzExpiryHardeningTests(unittest.TestCase):
    """#3418 [P1]: FlipTz double-utcoffset host-TZ fallback & expiry forgery
    closed via single `utcoffset()` read in `compose._require_aware_utc_expiry`."""

    def _tenancy_only_conn(self, *, autocommit: bool = True) -> _SpyConn:
        def _handle(q, _p):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            raise AssertionError(f"should refuse bad expiry before SQL: {q}")

        return _SpyConn(_handle, autocommit=autocommit)

    def test_flip_tz_to_host_local_under_utc_plus_8_refused_with_single_utcoffset_call(self):
        old_tz = os.environ.get("TZ")
        os.environ["TZ"] = "UTC+8"
        if hasattr(time, "tzset"):
            time.tzset()
        try:
            one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
            flip = _FlipTzToHostLocal()
            past_flip = datetime(
                one_hour_ago.year, one_hour_ago.month, one_hour_ago.day,
                one_hour_ago.hour, one_hour_ago.minute, one_hour_ago.second,
                tzinfo=flip,
            )
            conn = self._tenancy_only_conn(autocommit=True)
            with self.assertRaisesRegex(ValueError, "not a future moment"):
                confession_mod.authorize_confession_send(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_ID,
                    correction_event_id=CORR_EVENT_ID,
                    expiry=past_flip,
                    authorizer=AUTHORIZER,
                )
            self.assertEqual(flip.calls, 1)
        finally:
            if old_tz is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = old_tz
            if hasattr(time, "tzset"):
                time.tzset()

    def test_flip_tz_shift_future_refused_with_single_utcoffset_call(self):
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        flip = _FlipTzShiftFuture()
        past_flip = datetime(
            one_hour_ago.year, one_hour_ago.month, one_hour_ago.day,
            one_hour_ago.hour, one_hour_ago.minute, one_hour_ago.second,
            tzinfo=flip,
        )
        conn = self._tenancy_only_conn(autocommit=True)
        with self.assertRaisesRegex(ValueError, "not a future moment"):
            confession_mod.authorize_confession_send_record(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=CORR_EVENT_ID,
                expiry=past_flip,
                authorizer=AUTHORIZER,
            )
        self.assertEqual(flip.calls, 1)

    def test_evil_timedelta_subclass_offset_and_naive_rejected(self):
        class _EvilDeltaTz(tzinfo):
            def utcoffset(self, dt):
                return _EvilTimedelta(0)

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "EVIL"

        bad_expiries = [
            ("naive", datetime(2099, 6, 15, 12, 0)),
            ("evil_timedelta_offset", datetime(2099, 6, 15, 12, 0, tzinfo=_EvilDeltaTz())),
            ("none", None),
            ("iso_str", "2099-06-15T12:00:00+00:00"),
        ]
        for label, bad in bad_expiries:
            with self.subTest(case=label):
                self.assertIsNone(confession_mod._normalize_utc_expiry(bad))
                conn = self._tenancy_only_conn(autocommit=True)
                with self.assertRaises(ValueError):
                    confession_mod.authorize_confession_send(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        correction_event_id=CORR_EVENT_ID,
                        expiry=bad,
                        authorizer=AUTHORIZER,
                    )

    def test_boom_tz_raising_runtime_error_in_utcoffset_refused_as_value_error(self):
        """[P1-3]: `tzinfo.utcoffset()` raising an arbitrary `Exception` must
        return `None` from `_normalize_utc_expiry` and raise `ValueError` at
        public entry points (never leaking unhandled `RuntimeError`)."""
        class _BoomTz(tzinfo):
            def utcoffset(self, dt):
                raise RuntimeError("BOOM_TZ_UTCOFFSET")

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "BOOM"

        boom_dt = datetime(2099, 6, 15, 12, 0, tzinfo=_BoomTz())
        self.assertIsNone(confession_mod._normalize_utc_expiry(boom_dt))
        with self.assertRaises(ValueError):
            confession_mod.authorize_confession_send(
                self._tenancy_only_conn(autocommit=True),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=CORR_EVENT_ID,
                expiry=boom_dt,
                authorizer=AUTHORIZER,
            )
        with self.assertRaises(ValueError):
            confession_mod.compose_and_approve_confession(
                self._tenancy_only_conn(autocommit=True),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera",
                reason="wrong hall",
                authorizer=AUTHORIZER,
                expiry=boom_dt,
            )

    def test_valid_future_offset_normalizes_to_exact_utc_datetime(self):
        ist = timezone(timedelta(hours=5, minutes=30))
        dt = datetime(2099, 6, 15, 17, 30, tzinfo=ist)
        norm = confession_mod._normalize_utc_expiry(dt)
        self.assertIs(type(norm), datetime)
        self.assertIs(norm.tzinfo, timezone.utc)
        self.assertEqual(norm, datetime(2099, 6, 15, 12, 0, tzinfo=timezone.utc))


class Issue3419ReadOnlyTxLeakTests(unittest.TestCase):
    """#3419 [P1]: `confession_reach`, `confession_told_first`, `correction_holds`,
    and `active_correction_holds` never leak `IDLE -> INTRANS` or `INERROR` on
    `autocommit=False` connections."""

    def test_confession_told_first_handled_reach_unreadable_leaves_conn_idle(self):
        def _handle(q, _p):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if "FROM spine.notices" in q:
                return [], 0  # triggers ValueError caught by confession_told_first
            raise AssertionError(f"unexpected SQL: {q}")

        conn = _SpyConn(_handle, autocommit=False)
        res = confession_mod.confession_told_first(
            conn, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID
        )
        self.assertEqual(res, {"told_first": False, "holding": {"reach_unreadable": 0}})
        self.assertEqual(conn.pre_tx_queries, 0)
        self.assertEqual(conn.read_only_statements, 1)
        self.assertEqual(conn.commits, 1)
        self.assertEqual(conn.rollbacks, 0)
        self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_confession_reach_and_told_first_sql_error_rolls_back_to_idle_not_inerror(self):
        def _boom_handle(q, _p):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            raise RuntimeError("simulated SQL 22P02 error")

        for fn in (confession_mod.confession_reach, confession_mod.confession_told_first):
            with self.subTest(fn=fn.__name__):
                conn = _SpyConn(_boom_handle, autocommit=False)
                with self.assertRaisesRegex(RuntimeError, "simulated SQL 22P02"):
                    fn(conn, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID)
                self.assertEqual(conn.pre_tx_queries, 0)
                self.assertEqual(conn.read_only_statements, 1)
                self.assertEqual(conn.rollbacks, 1)
                self.assertEqual(conn.commits, 0)
                self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_caller_owned_intrans_preserved_by_readers(self):
        def _handle(q, _p):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if "FROM spine.notices" in q:
                return [], 0
            raise AssertionError(f"unexpected SQL: {q}")

        conn = _SpyConn(
            _handle, autocommit=False, initial_status=pq.TransactionStatus.INTRANS
        )
        res = confession_mod.confession_told_first(
            conn, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID
        )
        self.assertEqual(res, {"told_first": False, "holding": {"reach_unreadable": 0}})
        self.assertEqual(conn.commits, 0)
        self.assertEqual(conn.read_only_statements, 0)
        self.assertIs(conn.info.transaction_status, pq.TransactionStatus.INTRANS)


class ConnectionHealthAndIntEnumFailOpenTests(unittest.TestCase):
    """Proactive audit: `conn.closed` (`True` and `1`), `conn.broken` (`True`
    and `1`), `info=None`, `INERROR`, `UNKNOWN`, `tx_status=False` (`False == 0`
    IntEnum trap), `tx_status=0`, and `EvilStatus(int)` fail closed across ALL
    10 entry points with ZERO SQL executed."""

    def _all_entrypoints(self):
        return [
            ("mint_correction_audience", lambda c: confession_mod.mint_correction_audience(
                c, tenant_id=TENANT_A, card_id=CARD_ID, corrected_notice_id=ORIG_NOTICE_ID,
                harmed_recipients=["m1@example.edu"])),
            ("compose_and_approve_confession", lambda c: confession_mod.compose_and_approve_confession(
                c, tenant_id=TENANT_A, card_id=CARD_ID, confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera", reason="wrong hall", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("authorize_confession_send", lambda c: confession_mod.authorize_confession_send(
                c, tenant_id=TENANT_A, card_id=CARD_ID, correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("authorize_confession_send_record", lambda c: confession_mod.authorize_confession_send_record(
                c, tenant_id=TENANT_A, card_id=CARD_ID, correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("confession_reach", lambda c: confession_mod.confession_reach(
                c, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID)),
            ("confession_told_first", lambda c: confession_mod.confession_told_first(
                c, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID)),
            ("issue_correction", lambda c: correction_mod.issue_correction(
                c, tenant_id=TENANT_A, card_id=CARD_ID, corrects_event_id=ORIG_EVENT_ID,
                reason="wrong hall", actor_ref="dean-rivera")),
            ("reopen_for_correction", lambda c: correction_mod.reopen_for_correction(
                c, tenant_id=TENANT_A, card_id=CARD_ID, actor_ref="dean-rivera", reason="harm found")),
            ("correction_holds", lambda c: correction_mod.correction_holds(
                c, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("active_correction_holds", lambda c: correction_mod.active_correction_holds(
                c, tenant_id=TENANT_A, card_id=CARD_ID)),
        ]

    def test_unhealthy_connections_fail_closed_before_any_sql_across_all_10_entrypoints(self):
        bad_conns = [
            ("none_conn", lambda: None),
            ("closed_true", lambda: _SpyConn(autocommit=True, closed=True)),
            ("closed_int_1", lambda: _SpyConn(autocommit=True, closed=1)),
            ("broken_true", lambda: _SpyConn(autocommit=True, broken=True)),
            ("broken_int_1", lambda: _SpyConn(autocommit=True, broken=1)),
            ("info_none_ac_true", lambda: _SpyConn(autocommit=True, info_none=True)),
            ("info_none_ac_false", lambda: _SpyConn(autocommit=False, info_none=True)),
            ("inerror", lambda: _SpyConn(autocommit=True, initial_status=pq.TransactionStatus.INERROR)),
            ("unknown", lambda: _SpyConn(autocommit=True, initial_status=pq.TransactionStatus.UNKNOWN)),
            ("tx_status_false_intenum_trap", lambda: _SpyConn(autocommit=True, initial_status=False)),
            ("tx_status_int_0", lambda: _SpyConn(autocommit=True, initial_status=0)),
            ("tx_status_evil_eq", lambda: _SpyConn(autocommit=True, initial_status=_EvilStatus(0))),
            ("tx_status_false_ac_false", lambda: _SpyConn(autocommit=False, initial_status=False)),
            ("tx_status_evil_eq_ac_false", lambda: _SpyConn(autocommit=False, initial_status=_EvilStatus(0))),
        ]
        for ep_name, call in self._all_entrypoints():
            for label, make_conn in bad_conns:
                with self.subTest(entrypoint=ep_name, conn_state=label):
                    conn = make_conn()
                    with self.assertRaises(ValueError):
                        call(conn)
                    if conn is not None:
                        self.assertEqual(conn.queries, [])

    def test_authorize_confession_send_rejects_int_1_autocommit_and_info_none(self):
        conn_int_ac = _SpyConn(autocommit=1, initial_status=pq.TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            confession_mod.authorize_confession_send(
                conn_int_ac,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY,
                authorizer=AUTHORIZER,
            )
        self.assertEqual(conn_int_ac.queries, [])

    def test_autocommit_false_without_info_attr_fails_closed_in_readers(self):
        class _NoInfoAcFalseConn:
            autocommit = False

            def cursor(self):
                raise AssertionError("must not open cursor without known tx_status")

        for fn in (
            lambda c: confession_mod.confession_reach(c, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID),
            lambda c: confession_mod.confession_told_first(c, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID),
            lambda c: correction_mod.correction_holds(c, tenant_id=TENANT_A, card_id=CARD_ID),
            lambda c: correction_mod.active_correction_holds(c, tenant_id=TENANT_A, card_id=CARD_ID),
        ):
            with self.assertRaises(ValueError):
                fn(_NoInfoAcFalseConn())

    def test_hostile_closed_broken_and_autocommit_subclasses_fail_closed(self):
        """[P1-2]: non-exact `closed`/`broken` flags (`EvilInt(1)`,
        `HostileBool`, `RaisingBool`) and non-exact `autocommit` values
        (`EvilInt(0)`, `1`, `None`, `HostileBool`) fail closed with `ValueError`
        and zero SQL executed."""
        class _EvilInt(int):
            pass

        class _HostileBool:
            def __bool__(self):
                raise RuntimeError("HOSTILE_BOOL_TRIGGERED")

            def __repr__(self):
                raise RuntimeError("HOSTILE_REPR_TRIGGERED")

        hostile_flags = [
            ("closed_evil_int_1", {"closed": _EvilInt(1)}),
            ("closed_hostile_bool", {"closed": _HostileBool()}),
            ("broken_evil_int_1", {"broken": _EvilInt(1)}),
            ("broken_hostile_bool", {"broken": _HostileBool()}),
        ]
        for label, kwargs in hostile_flags:
            for ep_name, call in self._all_entrypoints():
                with self.subTest(flag=label, entrypoint=ep_name):
                    conn = _SpyConn(autocommit=True, **kwargs)
                    with self.assertRaises(ValueError):
                        call(conn)
                    self.assertEqual(conn.queries, [])

        bad_reader_autocommits = [
            ("evil_int_0", _EvilInt(0)),
            ("exact_int_1", 1),
            ("none", None),
            ("hostile_bool", _HostileBool()),
            ("str_true", "true"),
        ]
        readers = [
            ("confession_reach", lambda c: confession_mod.confession_reach(
                c, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID)),
            ("confession_told_first", lambda c: confession_mod.confession_told_first(
                c, tenant_id=TENANT_A, notice_id=CONF_NOTICE_ID)),
            ("correction_holds", lambda c: correction_mod.correction_holds(
                c, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("active_correction_holds", lambda c: correction_mod.active_correction_holds(
                c, tenant_id=TENANT_A, card_id=CARD_ID)),
        ]
        for ac_label, bad_ac in bad_reader_autocommits:
            for r_name, call in readers:
                with self.subTest(autocommit=ac_label, reader=r_name):
                    conn = _SpyConn(
                        autocommit=bad_ac,
                        initial_status=pq.TransactionStatus.IDLE,
                    )
                    with self.assertRaises(ValueError):
                        call(conn)
                    self.assertEqual(conn.queries, [])
                    self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)


class HostileReprSafetyTests(unittest.TestCase):
    """Proactive audit: untrusted objects whose `__repr__()` raises must raise
    clean `ValueError`, never leaking or crashing inside `__repr__()`."""

    def _tenancy_conn(self, *, autocommit: bool = True) -> _SpyConn:
        def _handle(q, _p):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            raise AssertionError(f"unexpected domain SQL: {q}")

        return _SpyConn(_handle, autocommit=autocommit)

    def test_hostile_repr_on_uuids_never_invokes_repr(self):
        hostile = _HostileRepr()
        hostile_str = _HostileReprStr(TENANT_A)
        calls = [
            ("mint.tenant_id", lambda c, h: confession_mod.mint_correction_audience(
                c, tenant_id=h, card_id=CARD_ID, corrected_notice_id=ORIG_NOTICE_ID, harmed_recipients=["m1@example.edu"])),
            ("mint.card_id", lambda c, h: confession_mod.mint_correction_audience(
                c, tenant_id=TENANT_A, card_id=h, corrected_notice_id=ORIG_NOTICE_ID, harmed_recipients=["m1@example.edu"])),
            ("mint.corrected_notice_id", lambda c, h: confession_mod.mint_correction_audience(
                c, tenant_id=TENANT_A, card_id=CARD_ID, corrected_notice_id=h, harmed_recipients=["m1@example.edu"])),
            ("c1b.tenant_id", lambda c, h: confession_mod.compose_and_approve_confession(
                c, tenant_id=h, card_id=CARD_ID, confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera", reason="wrong hall", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("c1b.card_id", lambda c, h: confession_mod.compose_and_approve_confession(
                c, tenant_id=TENANT_A, card_id=h, confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera", reason="wrong hall", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("c1b.snapshot_id", lambda c, h: confession_mod.compose_and_approve_confession(
                c, tenant_id=TENANT_A, card_id=CARD_ID, confession_snapshot_id=h,
                approver_ref="dean-rivera", reason="wrong hall", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY)),
            ("c1b.correction_event_id", lambda c, h: confession_mod.compose_and_approve_confession(
                c, tenant_id=TENANT_A, card_id=CARD_ID, confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera", reason="wrong hall", authorizer=AUTHORIZER, expiry=FUTURE_EXPIRY,
                correction_event_id=h)),
            ("c1c.tenant_id", lambda c, h: confession_mod.authorize_confession_send(
                c, tenant_id=h, card_id=CARD_ID, correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("c1c.card_id", lambda c, h: confession_mod.authorize_confession_send(
                c, tenant_id=TENANT_A, card_id=h, correction_event_id=CORR_EVENT_ID,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("c1c.correction_event_id", lambda c, h: confession_mod.authorize_confession_send(
                c, tenant_id=TENANT_A, card_id=CARD_ID, correction_event_id=h,
                expiry=FUTURE_EXPIRY, authorizer=AUTHORIZER)),
            ("reach.tenant_id", lambda c, h: confession_mod.confession_reach(
                c, tenant_id=h, notice_id=CONF_NOTICE_ID)),
            ("reach.notice_id", lambda c, h: confession_mod.confession_reach(
                c, tenant_id=TENANT_A, notice_id=h)),
            ("told_first.tenant_id", lambda c, h: confession_mod.confession_told_first(
                c, tenant_id=h, notice_id=CONF_NOTICE_ID)),
            ("told_first.notice_id", lambda c, h: confession_mod.confession_told_first(
                c, tenant_id=TENANT_A, notice_id=h)),
            ("issue.tenant_id", lambda c, h: correction_mod.issue_correction(
                c, tenant_id=h, card_id=CARD_ID, corrects_event_id=ORIG_EVENT_ID,
                reason="wrong hall", actor_ref="dean-rivera")),
            ("issue.card_id", lambda c, h: correction_mod.issue_correction(
                c, tenant_id=TENANT_A, card_id=h, corrects_event_id=ORIG_EVENT_ID,
                reason="wrong hall", actor_ref="dean-rivera")),
            ("issue.corrects_event_id", lambda c, h: correction_mod.issue_correction(
                c, tenant_id=TENANT_A, card_id=CARD_ID, corrects_event_id=h,
                reason="wrong hall", actor_ref="dean-rivera")),
            ("issue.corrects_notice_id", lambda c, h: correction_mod.issue_correction(
                c, tenant_id=TENANT_A, card_id=CARD_ID, corrects_event_id=ORIG_EVENT_ID,
                reason="wrong hall", actor_ref="dean-rivera", corrects_notice_id=h)),
            ("reopen.tenant_id", lambda c, h: correction_mod.reopen_for_correction(
                c, tenant_id=h, card_id=CARD_ID, actor_ref="dean-rivera", reason="harm found")),
            ("reopen.card_id", lambda c, h: correction_mod.reopen_for_correction(
                c, tenant_id=TENANT_A, card_id=h, actor_ref="dean-rivera", reason="harm found")),
            ("holds.tenant_id", lambda c, h: correction_mod.correction_holds(
                c, tenant_id=h, card_id=CARD_ID)),
            ("holds.card_id", lambda c, h: correction_mod.correction_holds(
                c, tenant_id=TENANT_A, card_id=h)),
            ("active_holds.tenant_id", lambda c, h: correction_mod.active_correction_holds(
                c, tenant_id=h, card_id=CARD_ID)),
            ("active_holds.card_id", lambda c, h: correction_mod.active_correction_holds(
                c, tenant_id=TENANT_A, card_id=h)),
        ]
        for name, fn in calls:
            for kind, bad in (("HostileRepr", hostile), ("HostileReprStr", hostile_str)):
                with self.subTest(call=name, kind=kind):
                    conn = self._tenancy_conn(autocommit=True)
                    with self.assertRaises(ValueError):
                        fn(conn, bad)

    def test_hostile_repr_on_urgency_and_expiry_and_tzinfo_never_invokes_repr(self):
        hostile = _HostileRepr()
        hostile_str = _HostileReprStr("urgent")
        past_hostile_tz = datetime(2020, 1, 1, 0, 0, tzinfo=_HostileReprTz())

        # urgency in C1b and C1c
        for bad_urg in (hostile, hostile_str):
            with self.subTest(where="c1b_urgency", kind=type(bad_urg).__name__):
                with self.assertRaises(ValueError):
                    confession_mod.compose_and_approve_confession(
                        self._tenancy_conn(autocommit=True),
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        confession_snapshot_id=SNAP_ID,
                        approver_ref="dean-rivera",
                        reason="wrong hall",
                        authorizer=AUTHORIZER,
                        expiry=FUTURE_EXPIRY,
                        urgency=bad_urg,
                    )
            with self.subTest(where="c1c_urgency", kind=type(bad_urg).__name__):
                with self.assertRaises(ValueError):
                    confession_mod.authorize_confession_send(
                        self._tenancy_conn(autocommit=True),
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        correction_event_id=CORR_EVENT_ID,
                        expiry=FUTURE_EXPIRY,
                        authorizer=AUTHORIZER,
                        urgency=bad_urg,
                    )

        # expiry (HostileRepr AND exact datetime carrying HostileReprTz)
        with self.assertRaises(ValueError):
            confession_mod.compose_and_approve_confession(
                self._tenancy_conn(autocommit=True),
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                confession_snapshot_id=SNAP_ID,
                approver_ref="dean-rivera",
                reason="wrong hall",
                authorizer=AUTHORIZER,
                expiry=hostile,
            )
        for bad_exp in (hostile, past_hostile_tz):
            with self.subTest(where="c1c_expiry", kind=type(bad_exp).__name__):
                with self.assertRaises(ValueError):
                    confession_mod.authorize_confession_send(
                        self._tenancy_conn(autocommit=True),
                        tenant_id=TENANT_A,
                        card_id=CARD_ID,
                        correction_event_id=CORR_EVENT_ID,
                        expiry=bad_exp,
                        authorizer=AUTHORIZER,
                    )


class ProactivePayloadAndContainerHardeningTests(unittest.TestCase):
    """Proactive checks: `issue_correction` memoryview refusal and doctored
    `correction.issued` payload shape validation."""

    def test_issue_correction_rejects_memoryview_as_container(self):
        def _handle(q, _p):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            raise AssertionError(f"unexpected SQL: {q}")

        conn = _SpyConn(_handle, autocommit=False)
        with self.assertRaisesRegex(ValueError, "sequence/iterable"):
            correction_mod.issue_correction(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                corrects_event_id=ORIG_EVENT_ID,
                reason="wrong hall",
                actor_ref="dean-rivera",
                harmed_recipients=memoryview(b"alice"),
            )
        self.assertEqual(conn.rollbacks, 1)

    def test_authorize_under_lease_rejects_doctored_non_dict_or_bad_payload_fields_with_value_error(self):
        cases = [
            ("non_dict_payload", "human", "dean-rivera", ["not-a-dict"]),
            ("none_payload", "human", "dean-rivera", None),
            ("non_str_actor_ref", "human", None, {
                "harmed_recipients": ["m1@example.edu"],
                "corrects_notice_id": ORIG_NOTICE_ID,
                "reason": "wrong hall",
            }),
            ("bad_corrects_notice_id", "human", "dean-rivera", {
                "harmed_recipients": ["m1@example.edu"],
                "corrects_notice_id": "not-a-uuid",
                "reason": "wrong hall",
            }),
            ("non_str_reason", "human", "dean-rivera", {
                "harmed_recipients": ["m1@example.edu"],
                "corrects_notice_id": ORIG_NOTICE_ID,
                "reason": 12345,
            }),
        ]
        for label, actor_type, actor_ref, payload in cases:
            with self.subTest(case=label):
                def _handle(q, _p):
                    if q == "SELECT spine.current_tenant()":
                        return [(TENANT_A,)], 1
                    if "FROM spine.events WHERE tenant_id = %s AND event_id = %s" in q:
                        return [("correction.issued", actor_type, actor_ref, payload, CARD_ID)], 1
                    raise AssertionError(f"should refuse before SQL: {q}")

                conn = _SpyConn(_handle, autocommit=True)
                with mock.patch.object(confession_mod, "_refuse_under_freeze"):
                    with self.assertRaises(ValueError):
                        confession_mod._authorize_under_the_lease_record(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_ID,
                            correction_event_id=CORR_EVENT_ID,
                            expiry=FUTURE_EXPIRY,
                            authorizer=AUTHORIZER,
                            urgency="urgent",
                        )

    def test_authorize_under_lease_p2_5_hostile_literal_actor_type_subclass_and_hostile_bool_notice_id(self):
        """[P2-5]: `literal=_HostileRepr()`, `actor_type` str-subclass spoofing
        `'human'`, and `corrects_notice_id=_HostileBool()` all raise clean
        `ValueError` without invoking `__repr__` or `__bool__`."""
        class _EvilActorType(str):
            pass

        class _HostileBool:
            def __bool__(self):
                raise RuntimeError("HOSTILE_BOOL_IN_CORRECTS_NOTICE_ID")

            def __repr__(self):
                raise RuntimeError("HOSTILE_REPR_IN_CORRECTS_NOTICE_ID")

        valid_payload = {
            "harmed_recipients": ["m1@example.edu"],
            "corrects_notice_id": ORIG_NOTICE_ID,
            "reason": "wrong hall",
        }
        cases = [
            ("hostile_repr_literal", _HostileRepr(), "human", "dean-rivera", valid_payload),
            ("actor_type_str_subclass", "correction.issued", _EvilActorType("human"), "dean-rivera", valid_payload),
            ("hostile_bool_corrects_notice_id", "correction.issued", "human", "dean-rivera", {
                "harmed_recipients": ["m1@example.edu"],
                "corrects_notice_id": _HostileBool(),
                "reason": "wrong hall",
            }),
        ]
        for label, literal, actor_type, actor_ref, payload in cases:
            with self.subTest(case=label):
                def _handle(q, _p):
                    if q == "SELECT spine.current_tenant()":
                        return [(TENANT_A,)], 1
                    if "FROM spine.events WHERE tenant_id = %s AND event_id = %s" in q:
                        return [(literal, actor_type, actor_ref, payload, CARD_ID)], 1
                    raise AssertionError(f"should refuse before SQL: {q}")

                conn = _SpyConn(_handle, autocommit=True)
                with mock.patch.object(confession_mod, "_refuse_under_freeze"):
                    with self.assertRaises(ValueError):
                        confession_mod._authorize_under_the_lease_record(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_ID,
                            correction_event_id=CORR_EVENT_ID,
                            expiry=FUTURE_EXPIRY,
                            authorizer=AUTHORIZER,
                            urgency="urgent",
                        )


if __name__ == "__main__":
    unittest.main()
