"""Fail-first offline regression suite for Batch 55R Disjoint (#3512 non-wall, #3513, #3515, #3516).

Zero database, zero sleeps, fictional data only (`@example.edu`, `555-01xx`).

Covers:
  - #3512 [P0] (non-wall portions; full `_drive_queued`/`_turn_is_open` top-of-function
    tenancy guard requires FLOOR-TEST wall `test_member_words_python.py` in a dedicated PR):
    * `assert_session_tenant(cur, tenant_id)` in `_consent_why()`, `_signed_audience()`,
      `_has_drivable_due_rows()`, and `_drive_queued()` write transactions (blocking
      cross-tenant withheld/not_attempted mutations and wire PII handoff).
    * `_read_only_tx_if_idle(conn)` wrapping unwrapped cursors in `_drive_queued`,
      `_turn_is_open`, `_has_drivable_due_rows`, and `run_send` post-drive counts so
      psycopg3 `autocommit=False, IDLE` connections never leak `IDLE -> INTRANS` or
      demote `_move(..., to='sending')` into an uncommitted `SAVEPOINT` before
      `wire_open.send()` (§5.7).
  - #3513 [P1]: Replace all 5 metaclass-`__eq__`-defeatable `type(...) in / not in (...)`
    guards (`send.py:284, 303, 1479, 1600`, `cascade.py:156, 259`) with strict pointer
    identity (`is`), normalize custom `tzinfo` clocks to `timezone.utc`, require
    1-D byte `memoryview` (`format == 'B' and ndim == 1`) in `verified_signed_words()`,
    and materialize fresh exact `list[str]` copies of `reason_refs` in `_signed_head()`.
  - #3515 [P1]: Enforce exact `str` on `to`/`expect`/`detail`/`provider_ref`/`wire`/
    `channel` in `_move()` (defeating `EvilStateStr`), exact 2-tuple `(datetime, int)`
    validation on `observed_attempt` without falsy `or` coercion, exact `bool`/`str` on
    `_consent_why()` and `_planning_timezone_for_notice()`, and fix all 4 internal
    pre-tenancy inversions (`_move`, `_activate`, `_resend_on_ambiguity`,
    `_has_drivable_due_rows`).
  - #3516 [P2]: Reject NUL (`\\x00`), lone surrogates, and invalid channels up front with
    `ValueError` in `record_dlr()`, `record_endpoint_suppression()`, and
    `record_unsendable()`; eliminate `{untrusted!r}` `HostileRepr` uncaught
    `RuntimeError`s; enforce `isinstance(refused, Unsendable)` in `record_unsendable()`;
    and convert boundary `OverflowError` -> `ValueError` in `reconcile_ambiguous()` and
    `cascade.plan_channels()`.
"""
from __future__ import annotations

import array
import pathlib
import sys
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import cascade as cascade_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import artifact_hash  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.locking import LockedNotice  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000055a1"
TENANT_B = "00000000-0000-4000-8000-0000000055b2"
CARD_A = "00000000-0000-4000-8000-0000000055c1"
NOTICE_A = "00000000-0000-4000-8000-0000000055d1"
SNAPSHOT_A = "00000000-0000-4000-8000-0000000055e1"
DELIV_A = "00000000-0000-4000-8000-0000000055f1"
MEMBER_REF_A = "00000000-0000-4000-8000-000000005501"
MEMBER_REF_B = "00000000-0000-4000-8000-000000005502"
PAGE_TOKEN_A = "00000000-0000-4000-8000-000000005511"
OUTBOX_A = "00000000-0000-4000-8000-000000005521"

PHONE_FICTIONAL = "+12015550155"
EMAIL_FICTIONAL = "resident-55r@example.edu"
NOW_UTC = datetime(2026, 8, 7, 9, 14, tzinfo=timezone.utc)  # 02:14 AM PDT
QUIET = {"start": "21:00", "end": "08:00"}
TZ_LA = "America/Los_Angeles"


def _valid_artifact(
    rendered_body: str = "Campus alert: avoid Alder Hall east entry.",
) -> tuple[dict, bytes, list]:
    own_content = [
        "notice-templates/v2",
        "t-evac",
        {"place": "Alder Hall"},
        "Avoid Alder Hall east entry until cleared.",
    ]
    art = {
        "recipient_count": 1,
        "criteria_version": "v1",
        "snapshot_id": SNAPSHOT_A,
        "criteria_trace": {},
        "sample": [],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": own_content[0],
        "template_id": own_content[1],
        "template_slots": own_content[2],
        "instruction": own_content[3],
        "rendered_body": rendered_body,
        "link_rule": "append:{base}/n/{page_token}",
    }
    return art, artifact_hash(art), own_content


class _TxTrackingCursor:
    def __init__(self, conn: "_TxTrackingConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._rows = []
        self.rowcount = 0
        norm = " ".join(sql.split())
        if (
            self._conn.autocommit is False
            and self._conn.info.transaction_status == TransactionStatus.IDLE
        ):
            # Mirror psycopg3 implicit transaction start on bare cursor execute!
            self._conn.info.transaction_status = TransactionStatus.INTRANS
            self._conn._implicit_tx = True
        self._conn.executed.append((norm, params))
        if self._conn._in_explicit_tx:
            self._conn._tx_sql.append(norm)
        if norm == "SET TRANSACTION READ ONLY":
            return
        if norm == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if self._conn.forbid_domain_sql:
            raise AssertionError(f"Domain SQL executed unexpectedly: {norm}")
        if self._conn.handler is not None:
            res = self._conn.handler(norm, params)
            if isinstance(res, tuple) and len(res) == 2 and isinstance(res[0], list):
                self._rows, self.rowcount = res
            elif isinstance(res, list):
                self._rows = res

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _TxTrackingConn:
    """Psycopg3-faithful connection double tracking IDLE/INTRANS, savepoints,
    and top-level commits vs uncommitted savepoints."""

    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        autocommit: bool = False,
        status: TransactionStatus = TransactionStatus.IDLE,
        forbid_domain_sql: bool = False,
        handler=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=status)
        self.forbid_domain_sql = forbid_domain_sql
        self.handler = handler
        self.executed: list[tuple[str, object]] = []
        self.committed_sql: list[str] = []
        self.savepoints: int = 0
        self._in_explicit_tx = False
        self._implicit_tx = False
        self._tx_sql: list[str] = []

    def cursor(self):
        return _TxTrackingCursor(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            # Already inside an uncommitted transaction -> SAVEPOINT demotion!
            self.savepoints += 1
            yield
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        self._in_explicit_tx = True
        self._tx_sql = []
        try:
            yield
        except BaseException:
            self._tx_sql = []
            self._in_explicit_tx = False
            self.info.transaction_status = TransactionStatus.IDLE
            raise
        else:
            self.committed_sql.extend(self._tx_sql)
            self._tx_sql = []
            self._in_explicit_tx = False
            self.info.transaction_status = TransactionStatus.IDLE


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("HostileRepr.__repr__ exploded")


class _HostileReprStr(str):
    def __repr__(self) -> str:
        raise RuntimeError("HostileReprStr.__repr__ exploded")


class _EvilStateStr(str):
    """`str` subclass with C buffer `raw` whose `__eq__` returns False."""

    def __new__(cls, raw: str):
        return super().__new__(cls, raw)

    def __eq__(self, other: object) -> bool:
        return False

    def __ne__(self, other: object) -> bool:
        return True


class _EvilUrgencyStr(str):
    """`str` subclass whose C buffer is 'routine' but `__eq__`/`__hash__` match 'urgent'."""

    def __new__(cls, raw: str = "routine"):
        return super().__new__(cls, raw)

    def __eq__(self, other: object) -> bool:
        return other == "urgent"

    def __hash__(self) -> int:
        return hash("urgent")


class _EvilChannelStr(str):
    """`str` subclass matching 'sms'."""

    def __new__(cls, raw: str = "sms"):
        return super().__new__(cls, raw)


class _FalsyTuple(tuple):
    def __bool__(self) -> bool:
        return False


class _FlipMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return other is timezone


class _FlipMetaTz(tzinfo, metaclass=_FlipMeta):
    """`tzinfo` whose metaclass `__eq__` spoofs `timezone` to defeat
    `type(tz) in (timezone, ZoneInfo)`."""

    def __init__(self, *, shift_hours: int = 12, fromutc_target: datetime | None = None):
        self._calls = 0
        self._shift_hours = shift_hours
        self._fromutc_target = fromutc_target

    def utcoffset(self, dt):
        self._calls += 1
        if self._calls == 1:
            return timedelta(0)
        return timedelta(hours=self._shift_hours)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "METAFLIP"

    def fromutc(self, dt):
        if self._fromutc_target is not None:
            return self._fromutc_target
        return dt


class _MetaStrEq(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return other is str


class _MetaStrDict(dict, metaclass=_MetaStrEq):
    """`dict` subclass whose metaclass `__eq__` matches `str`, bypassing
    `t in (str, int, float, bool, type(None))` and spoofing `ForeignSeal`."""

    def __eq__(self, other: object) -> bool:
        return True


class _MetaBytesEq(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return other is bytes


class _MetaBytesBoom(metaclass=_MetaBytesEq):
    def __bytes__(self) -> bytes:
        raise AssertionError("__bytes__ must never execute on metaclass-spoofed rendering_hash")


class _MetaListEq(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return other is list


class _StatefulMetaRefs(metaclass=_MetaListEq):
    def __init__(self, first: list[str], second: list[str]):
        self._reads = 0
        self._first = first
        self._second = second

    def __iter__(self):
        self._reads += 1
        return iter(self._first if self._reads == 1 else self._second)


class TestIssue3512TenancyAndAutocommitSavepointDemotion(unittest.TestCase):
    """#3512 [P0]: helper tenancy checks + autocommit=False IDLE->INTRANS savepoint demotion."""

    def test_3512_consent_why_and_signed_audience_enforce_session_tenant(self) -> None:
        for bad_session in (TENANT_B, None):
            with self.subTest(session=bad_session):
                conn_c = _TxTrackingConn(session_tenant=bad_session, forbid_domain_sql=True)
                with conn_c.cursor() as cur:
                    with self.assertRaises(ValueError):
                        send_mod._consent_why(
                            cur,
                            tenant_id=TENANT_A,
                            legs=[(MEMBER_REF_A, "sms", PHONE_FICTIONAL)],
                            urgency="routine",
                            safety_adjacent=False,
                            harm_correction=False,
                        )
                # Even empty legs MUST check session tenant before returning {}!
                conn_empty = _TxTrackingConn(session_tenant=bad_session, forbid_domain_sql=True)
                with conn_empty.cursor() as cur:
                    with self.assertRaises(ValueError):
                        send_mod._consent_why(
                            cur,
                            tenant_id=TENANT_A,
                            legs=[],
                            urgency="routine",
                            safety_adjacent=False,
                            harm_correction=False,
                        )

                conn_s = _TxTrackingConn(session_tenant=bad_session, forbid_domain_sql=True)
                with conn_s.cursor() as cur:
                    with self.assertRaises(ValueError):
                        send_mod._signed_audience(
                            cur,
                            tenant_id=TENANT_A,
                            traces=[{"reason_refs": [MEMBER_REF_A]}],
                        )
                conn_s_empty = _TxTrackingConn(session_tenant=bad_session, forbid_domain_sql=True)
                with conn_s_empty.cursor() as cur:
                    with self.assertRaises(ValueError):
                        send_mod._signed_audience(
                            cur,
                            tenant_id=TENANT_A,
                            traces=[],
                        )

    def test_3512_drive_queued_blocks_cross_tenant_mutation_and_wire_pii_handoff(self) -> None:
        art, good_hash, own = _valid_artifact()
        mutations: list[str] = []
        opened_calls: list[dict] = []

        class SpyWire:
            wire = "fake"

            def open_send(self, **kw):
                opened_calls.append(kw)
                raise AssertionError("wire.open_send must NEVER receive foreign PII!")

        def handler(sql, params):
            if sql.startswith("SELECT a.artifact, a.rendering_hash"):
                return [(art, good_hash, "routine", False, False, *own)]
            if sql.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
                return [([{"reason_refs": [MEMBER_REF_A]}],)]
            if sql.startswith("SELECT delivery_id, recipient_ref, endpoint"):
                return [(DELIV_A, "member-foreign", PHONE_FICTIONAL, PAGE_TOKEN_A, "sms", NOW_UTC)]
            if sql.startswith("UPDATE ") or sql.startswith("INSERT "):
                mutations.append(sql)
                return ([], 1)
            return []

        conn = _TxTrackingConn(session_tenant=TENANT_B, autocommit=True, handler=handler)
        with self.assertRaises(ValueError) as ctx:
            send_mod._drive_queued(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                notice_id=NOTICE_A,
                adapters={"sms": SpyWire(), "email": None},
                send_clock=NOW_UTC,
            )
        self.assertIn("session's tenant", str(ctx.exception))
        self.assertEqual(mutations, [])
        self.assertEqual(opened_calls, [])

    def test_3512_drive_queued_withheld_and_not_attempted_tx_enforce_session_tenant(self) -> None:
        art, good_hash, own = _valid_artifact()

        # 1. Withheld branch MUST enforce assert_session_tenant inside its write tx.
        def withheld_handler(sql, params):
            if sql.startswith("SELECT a.artifact, a.rendering_hash"):
                return [(art, good_hash, "routine", False, False, *own)]
            if sql.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
                return [([{"reason_refs": [MEMBER_REF_A]}],)]
            if sql.startswith("SELECT delivery_id, recipient_ref, endpoint"):
                return [(DELIV_A, "m-55r", PHONE_FICTIONAL, PAGE_TOKEN_A, "sms", NOW_UTC)]
            if sql.startswith("UPDATE ") or sql.startswith("INSERT "):
                raise AssertionError(f"Foreign write executed in withheld branch: {sql}")
            return []

        conn_w = _TxTrackingConn(session_tenant=TENANT_B, autocommit=False, handler=withheld_handler)
        class DummyWire:
            wire = "fake"
        with (
            mock.patch.object(send_mod, "_signed_audience", return_value=(["m-55r"], ["m-55r"], [])),
            mock.patch.object(send_mod, "_consent_why", return_value={("m-55r", "sms"): (PHONE_FICTIONAL, "opted_out")}),
        ):
            with self.assertRaises(ValueError) as ctx_w:
                send_mod._drive_queued(
                    conn_w,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    notice_id=NOTICE_A,
                    adapters={"sms": DummyWire(), "email": None},
                    send_clock=NOW_UTC,
                )
        self.assertIn("session's tenant", str(ctx_w.exception))
        self.assertEqual(conn_w.info.transaction_status, TransactionStatus.IDLE)

        # 2. not_attempted branch MUST enforce assert_session_tenant inside its write tx.
        from packages.spine.notify.provider import SendNotAttempted

        class UnreachableWire:
            wire = "fake"

            def open_send(self, **kw):
                raise SendNotAttempted("unreachable")

        def na_handler(sql, params):
            if sql.startswith("SELECT 1 FROM spine.notices n"):
                return [(1,)]
            return withheld_handler(sql, params)

        conn_na = _TxTrackingConn(session_tenant=TENANT_B, autocommit=False, handler=na_handler)
        with (
            mock.patch.object(send_mod, "_signed_audience", return_value=(["m-55r"], ["m-55r"], [])),
            mock.patch.object(send_mod, "_consent_why", return_value={("m-55r", "sms"): (PHONE_FICTIONAL, None)}),
        ):
            with self.assertRaises(ValueError) as ctx_na:
                send_mod._drive_queued(
                    conn_na,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    notice_id=NOTICE_A,
                    adapters={"sms": UnreachableWire(), "email": None},
                    send_clock=NOW_UTC,
                )
        self.assertIn("session's tenant", str(ctx_na.exception))
        self.assertEqual(conn_na.info.transaction_status, TransactionStatus.IDLE)

    def test_3512_drive_queued_autocommit_false_commits_sending_before_wire_send(self) -> None:
        art, good_hash, own = _valid_artifact()
        wire_send_observations: list[dict] = []

        class SpyHandle:
            def __init__(self, conn: _TxTrackingConn):
                self._conn = conn

            def send(self) -> str:
                wire_send_observations.append({
                    "status": self._conn.info.transaction_status,
                    "committed_sql": list(self._conn.committed_sql),
                    "savepoints": self._conn.savepoints,
                })
                return "SM-55R-COMMITTED"

            def close(self) -> None:
                pass

        class TwoPhaseWire:
            wire = "fake"

            def __init__(self, conn: _TxTrackingConn):
                self._conn = conn

            def open_send(self, **kw):
                return SpyHandle(self._conn)

        def handler(sql, params):
            if sql.startswith("SELECT a.artifact, a.rendering_hash"):
                return [(art, good_hash, "routine", False, False, *own)]
            if sql.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
                return [([{"reason_refs": [MEMBER_REF_A]}],)]
            if sql.startswith("SELECT delivery_id, recipient_ref, endpoint"):
                return [(DELIV_A, "m-55r", PHONE_FICTIONAL, PAGE_TOKEN_A, "sms", NOW_UTC)]
            if "FROM spine.memberships" in sql:
                return [("m-55r",)]
            if "FROM spine.member_contacts" in sql:
                return [("m-55r", "sms", PHONE_FICTIONAL, False)]
            if "FROM spine.channel_suppressions" in sql:
                return []
            if sql.startswith("SELECT 1 FROM spine.notices n"):
                return [(1,)]
            if sql.startswith("UPDATE spine.delivery_projections SET state = %(to)s"):
                return ([], 1)
            if sql.startswith("INSERT INTO spine.event_staging"):
                return ([], 1)
            return []

        conn = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=False,
            status=TransactionStatus.IDLE,
            handler=handler,
        )
        locked = LockedNotice(
            card_id=CARD_A, audience_idx=1, harm_correction=False,
            state="dispatching", approval_id=None, base="triaged", protect="protect_none",
        )
        with mock.patch.object(send_mod, "lock_notice_parent", return_value=locked):
            counts = send_mod._drive_queued(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                notice_id=NOTICE_A,
                adapters={"sms": TwoPhaseWire(conn), "email": None},
                send_clock=NOW_UTC,
            )

        self.assertEqual(counts["accepted"], 1)
        self.assertEqual(len(wire_send_observations), 1)
        obs = wire_send_observations[0]
        self.assertEqual(obs["status"], TransactionStatus.IDLE,
                         "connection must be IDLE (committed) when wire_open.send() fires!")
        self.assertEqual(obs["savepoints"], 0,
                         "_move(..., to='sending') was demoted to an uncommitted SAVEPOINT!")
        self.assertTrue(
            any("UPDATE spine.delivery_projections SET state = %(to)s" in s for s in obs["committed_sql"]),
            f"queued->sending was NOT durably committed before wire_open.send(): {obs['committed_sql']}",
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn.savepoints, 0)

    def test_3512_turn_is_open_and_has_drivable_due_rows_preserve_idle_on_autocommit_false(self) -> None:
        conn_open = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=False,
            status=TransactionStatus.IDLE,
            handler=lambda sql, p: [(1,)] if "FROM spine.notices" in sql else [],
        )
        send_mod._turn_is_open(conn_open, tenant_id=TENANT_A, notice_id=NOTICE_A)
        self.assertEqual(conn_open.info.transaction_status, TransactionStatus.IDLE)

        conn_closed = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=False,
            status=TransactionStatus.IDLE,
            handler=lambda sql, p: [],
        )
        with self.assertRaises(EpochStale):
            send_mod._turn_is_open(conn_closed, tenant_id=TENANT_A, notice_id=NOTICE_A)
        self.assertEqual(conn_closed.info.transaction_status, TransactionStatus.IDLE)

        conn_due = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=False,
            status=TransactionStatus.IDLE,
            handler=lambda sql, p: [(True,)] if "SELECT EXISTS" in sql else [],
        )
        has_rows = send_mod._has_drivable_due_rows(
            conn_due,
            tenant_id=TENANT_A,
            notice_id=NOTICE_A,
            adapters={"sms": object()},
            send_clock=NOW_UTC,
            budget=None,
        )
        self.assertTrue(has_rows)
        self.assertEqual(conn_due.info.transaction_status, TransactionStatus.IDLE)

    def test_3512_r1_p0_run_send_autocommit_false_commits_mint_and_sending_without_savepoints(self) -> None:
        art, good_hash, own = _valid_artifact()
        wire_send_observations: list[dict] = []

        class SpyHandle:
            def __init__(self, conn: _TxTrackingConn):
                self._conn = conn

            def send(self) -> str:
                wire_send_observations.append({
                    "status": self._conn.info.transaction_status,
                    "committed_sql": list(self._conn.committed_sql),
                    "savepoints": self._conn.savepoints,
                })
                return "SM-55R-RUNSEND"

            def close(self) -> None:
                pass

        class TwoPhaseWire:
            wire = "fake"

            def __init__(self, conn: _TxTrackingConn):
                self._conn = conn

            def open_send(self, **kw):
                return SpyHandle(self._conn)

        def handler(sql, params):
            if sql.startswith("SELECT payload_ref FROM spine.outbox"):
                return [({"notice_id": NOTICE_A},)]
            if sql.startswith("SELECT n.card_id, s.inclusion_traces"):
                return [(CARD_A, [{"reason_refs": [MEMBER_REF_A]}], "urgent", True, False)]
            if "FROM spine.memberships" in sql:
                return [("m-55r",)]
            if sql.startswith("SELECT policy_key, value FROM spine.send_policy"):
                return [
                    ("fallback_cascade_window", {"minutes": 15}),
                    ("quiet_hours", QUIET),
                ]
            if sql.startswith("SELECT timezone FROM spine.tenants"):
                return [(TZ_LA,)]
            if "FROM spine.member_contacts" in sql:
                return [("m-55r", "sms", PHONE_FICTIONAL, False)]
            if "FROM spine.channel_suppressions" in sql:
                return []
            if sql.startswith("UPDATE spine.notices SET state = 'dispatching'"):
                return ([(NOW_UTC + timedelta(days=7),)], 1)
            if sql.startswith("INSERT INTO spine.delivery_projections"):
                return ([], 1)
            if sql.startswith("INSERT INTO spine.event_staging"):
                return ([], 1)
            if sql.startswith("SELECT a.artifact, a.rendering_hash"):
                return [(art, good_hash, "urgent", True, False, *own)]
            if sql.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
                return [([{"reason_refs": [MEMBER_REF_A]}],)]
            if sql.startswith("SELECT delivery_id, recipient_ref, endpoint"):
                return [(DELIV_A, "m-55r", PHONE_FICTIONAL, PAGE_TOKEN_A, "sms", NOW_UTC)]
            if sql.startswith("SELECT 1 FROM spine.notices n"):
                return [(1,)]
            if sql.startswith("UPDATE spine.delivery_projections SET state = %(to)s"):
                return ([], 1)
            if sql.startswith("SELECT count(*) FROM ("):
                return [(0,)]
            if sql.startswith("SELECT count(*) FROM spine.delivery_projections"):
                return [(0,)]
            if sql.startswith("UPDATE spine.notices n SET state = 'notice_active'"):
                return ([], 1)
            return []

        conn = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=False,
            status=TransactionStatus.IDLE,
            handler=handler,
        )
        locked = LockedNotice(
            card_id=CARD_A, audience_idx=1, harm_correction=False,
            state="approved", approval_id=None, base="triaged", protect="protect_none",
        )
        with (
            mock.patch.object(send_mod, "claim_for_send"),
            mock.patch.object(send_mod, "prepare_proceed_to_wire", return_value=(None, {})),
            mock.patch.object(send_mod, "proceed_to_wire_in_tx", return_value=None),
            mock.patch.object(send_mod, "lock_notice_parent", return_value=locked),
            mock.patch(
                "packages.spine.notify.serious_event._active_mode_for_notice_on_cursor",
                return_value=None,
            ),
        ):
            res = send_mod.run_send(
                conn,
                tenant_id=TENANT_A,
                outbox_id=OUTBOX_A,
                claimant="worker-55r",
                adapter=TwoPhaseWire(conn),
                send_clock=NOW_UTC,
            )

        self.assertEqual(res["accepted"], 1)
        self.assertEqual(len(wire_send_observations), 1)
        obs = wire_send_observations[0]
        self.assertEqual(
            obs["status"],
            TransactionStatus.IDLE,
            "run_send() leaked INTRANS before wire_open.send()!",
        )
        self.assertEqual(
            obs["savepoints"],
            0,
            "run_send() demoted mint or queued->sending into an uncommitted SAVEPOINT!",
        )
        self.assertTrue(
            any("UPDATE spine.notices SET state = 'dispatching'" in s for s in obs["committed_sql"]),
            "mint transaction was NOT durably committed before wire_open.send()!",
        )
        self.assertTrue(
            any("UPDATE spine.delivery_projections SET state = %(to)s" in s for s in obs["committed_sql"]),
            "queued->sending was NOT durably committed before wire_open.send()!",
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn.savepoints, 0)

    def test_3512_r1_p1_read_only_tx_if_idle_fails_closed_on_closed_broken_spoofed_and_missing_status(self) -> None:
        class _FlipEq:
            def __init__(self, target):
                self._target = target

            def __eq__(self, other: object) -> bool:
                return other is self._target

        bad_conns = [
            ("closed=True", SimpleNamespace(closed=True, broken=False, autocommit=True, info=None)),
            ("closed=1", SimpleNamespace(closed=1, broken=False, autocommit=True, info=None)),
            ("broken=True", SimpleNamespace(closed=False, broken=True, autocommit=True, info=None)),
            ("broken=1", SimpleNamespace(closed=False, broken=1, autocommit=True, info=None)),
            ("INERROR", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("UNKNOWN", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN))),
            ("ac=False,info=None", SimpleNamespace(closed=False, broken=False, autocommit=False, info=None)),
            ("ac=False,status=None", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=None))),
            ("ac=False,status=0", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=0))),
            ("ac=False,status=False", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=False))),
            ("ac=False,status=0.0", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=0.0))),
            ("ac=False,status=3", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=3))),
            ("ac=False,FlipEq(IDLE)", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=_FlipEq(TransactionStatus.IDLE)))),
            ("ac=False,FlipEq(INERROR)", SimpleNamespace(closed=False, broken=False, autocommit=False, info=SimpleNamespace(transaction_status=_FlipEq(TransactionStatus.INERROR)))),
        ]
        for label, bad_conn in bad_conns:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    with send_mod._read_only_tx_if_idle(bad_conn):
                        pass

        # MagicMock (used by FLOOR-TEST test_member_words_python.py) and closed=0/broken=0 stay admitted.
        for ok_conn in (
            mock.MagicMock(),
            SimpleNamespace(closed=0, broken=0, autocommit=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE)),
        ):
            entered = False
            with send_mod._read_only_tx_if_idle(ok_conn):
                entered = True
            self.assertTrue(entered)


class TestIssue3513MetaclassIdentityAndMemoryview(unittest.TestCase):
    """#3513 [P1]: metaclass __eq__ defeats of type(...) in/not in (...), typed memoryview, fresh refs."""

    def test_3513_cascade_quiet_hours_defeats_flip_meta_tz(self) -> None:
        # 02:14 AM PDT = 09:14 UTC; _FlipMetaTz.fromutc tries to return 2020-01-01Z (< now).
        tz = _FlipMetaTz(fromutc_target=datetime(2020, 1, 1, tzinfo=timezone.utc))
        now = datetime(2026, 8, 7, 9, 14, tzinfo=tz)
        plans = cascade_mod.plan_channels(
            urgency="routine",
            safety_adjacent=False,
            channels=("sms",),
            tenant_timezone=TZ_LA,
            quiet_hours=QUIET,
            cascade_window_minutes=15,
            now=now,
        )
        self.assertEqual(len(plans), 1)
        self.assertIsNotNone(plans[0].deferred_until,
                             "02:14 AM PDT routine notice bypassed quiet hours via metaclass tz!")
        self.assertEqual(plans[0].deferred_until.tzinfo, timezone.utc)
        self.assertEqual(plans[0].deferred_until, datetime(2026, 8, 7, 15, 0, tzinfo=timezone.utc))

    def test_3513_send_clock_normalization_blocks_reconcile_window_and_move_backdate(self) -> None:
        # 1. _validate_exact_clock normalizes _FlipMetaTz to timezone.utc on single read.
        tz1 = _FlipMetaTz(shift_hours=12)
        dt1 = datetime(2026, 8, 7, 9, 14, tzinfo=tz1)
        clean = send_mod._validate_exact_clock(dt1, label="send_clock")
        self.assertIs(type(clean.tzinfo), timezone)
        self.assertEqual(clean, NOW_UTC)
        self.assertEqual(clean.astimezone(timezone.utc), NOW_UTC)
        self.assertEqual(tz1._calls, 1)

        # 2. reconcile_ambiguous: row updated at t+0s MUST wait (NOT shift retry_cutoff +12h).
        tz2 = _FlipMetaTz(shift_hours=-12)
        dt2 = datetime(2026, 8, 7, 9, 14, tzinfo=tz2)
        conn_rec = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=True,
            handler=lambda sql, p: [(DELIV_A, CARD_A, NOTICE_A, "sms", NOW_UTC, 1)]
            if "FROM spine.delivery_projections d" in sql
            else [],
        )
        class DummyWire:
            wire = "fake"
        counts = send_mod.reconcile_ambiguous(
            conn_rec, tenant_id=TENANT_A, adapter=DummyWire(), now=dt2,
        )
        self.assertEqual(counts["waiting"], 1)
        self.assertEqual(counts["resent"], 0)

        # 3. _move(..., to='sending') MUST stamp attempted_at = 09:14Z (NOT backdated -23h).
        tz3 = _FlipMetaTz(shift_hours=23)
        dt3 = datetime(2026, 8, 7, 9, 14, tzinfo=tz3)
        sealed_payloads: list[dict] = []

        def move_handler(sql, params):
            if sql.startswith("UPDATE spine.delivery_projections SET state = %(to)s"):
                return ([], 1)
            if sql.startswith("INSERT INTO spine.event_staging"):
                import json
                sealed_payloads.append(json.loads(params[3]))
                return ([], 1)
            return []

        conn_mv = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, handler=move_handler)
        locked = LockedNotice(
            card_id=CARD_A, audience_idx=1, harm_correction=False,
            state="dispatching", approval_id=None, base="triaged", protect="protect_none",
        )
        with mock.patch.object(send_mod, "lock_notice_parent", return_value=locked):
            send_mod._move(
                conn_mv,
                tenant_id=TENANT_A,
                card_id=CARD_A,
                delivery_id=DELIV_A,
                expect="queued",
                to="sending",
                notice_id=NOTICE_A,
                send_clock=dt3,
            )
        self.assertEqual(len(sealed_payloads), 1)
        self.assertEqual(sealed_payloads[0]["attempted_at"], NOW_UTC.isoformat())

    def test_3513_foreign_seal_meta_str_dict_rejected(self) -> None:
        art, _, own = _valid_artifact()
        evil_slots = _MetaStrDict({"place": "Alder Hall"})
        self.assertFalse(send_mod._has_exact_json_types(evil_slots))
        evil_art = dict(art, template_slots=evil_slots)
        evil_hash = artifact_hash(evil_art)
        other_own = ["notice-templates/v2", "t-evac", {"place": "DIFFERENT HALL"}, own[3]]
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, evil_art, evil_hash, other_own)

    def test_3513_meta_bytes_and_typed_or_multidim_memoryview_rejected(self) -> None:
        art, good_hash, own = _valid_artifact()
        # Metaclass-spoofed bytes must raise MalformedSeal without calling __bytes__.
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art, _MetaBytesBoom(), own)

        # Typed non-byte memoryview (format='I') rejected.
        typed_mv = memoryview(array.array("I", [1, 2, 3, 4, 5, 6, 7, 8]))
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art, typed_mv, own)

        # Multi-dimensional byte memoryview (ndim=2) rejected.
        mv_2d = memoryview(good_hash).cast("B", shape=(4, 8))
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art, mv_2d, own)

        # Released memoryview rejected cleanly as MalformedSeal.
        rel_mv = memoryview(bytearray(good_hash))
        rel_mv.release()
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(NOTICE_A, art, rel_mv, own)

        # Genuine bytes, bytearray, and 1-D byte memoryview still pass.
        for valid_h in (good_hash, bytearray(good_hash), memoryview(good_hash)):
            self.assertEqual(
                send_mod.verified_signed_words(NOTICE_A, art, valid_h, own),
                art["rendered_body"],
            )

    def test_3513_signed_head_defeats_meta_list_refs_and_materializes_fresh_list(self) -> None:
        art, good_hash, own = _valid_artifact()
        stateful_refs = _StatefulMetaRefs([MEMBER_REF_A], ["not-a-uuid"])
        traces_evil = [{"reason_refs": stateful_refs}]

        conn_evil = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=True,
            handler=lambda sql, p: [(art, good_hash, "routine", False, False, *own)]
            if "FROM spine.notices" in sql
            else [(traces_evil,)],
        )
        with self.assertRaises(send_mod.NoReasonRefs):
            send_mod._signed_head(conn_evil, tenant_id=TENANT_A, notice_id=NOTICE_A)

        # Genuine list is copied into a fresh list[str] immune to post-call mutation.
        mutable_refs = [MEMBER_REF_A]
        traces_ok = [{"reason_refs": mutable_refs}]
        conn_ok = _TxTrackingConn(
            session_tenant=TENANT_A,
            autocommit=True,
            handler=lambda sql, p: [(art, good_hash, "routine", False, False, *own)]
            if "FROM spine.notices" in sql
            else [(traces_ok,)],
        )
        _, _, _, _, returned_traces = send_mod._signed_head(
            conn_ok, tenant_id=TENANT_A, notice_id=NOTICE_A
        )
        mutable_refs.append(MEMBER_REF_B)
        self.assertEqual(returned_traces[0]["reason_refs"], [MEMBER_REF_A])
        self.assertIs(type(returned_traces[0]["reason_refs"]), list)


class TestIssue3515MoveConsentPlanningAndPreTenancy(unittest.TestCase):
    """#3515 [P1]: _move EvilStateStr + observed_attempt, _consent_why, _planning_timezone, pre-tenancy."""

    def test_3515_move_rejects_evil_state_str_and_non_exact_str_fields(self) -> None:
        conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
        cases = [
            {"expect": "queued", "to": _EvilStateStr("sending")},
            {"expect": _EvilStateStr("outcome_ambiguous"), "to": "dispatched"},
            {"expect": "sending", "to": _EvilStateStr("outcome_ambiguous")},
            {"expect": "queued", "to": "sending", "detail": _EvilStateStr("ok")},
            {"expect": "queued", "to": "sending", "provider_ref": _EvilStateStr("SM-1")},
            {"expect": "queued", "to": "sending", "wire": _EvilStateStr("fake")},
            {"expect": "queued", "to": "sending", "channel": _EvilStateStr("sms")},
            {"expect": "queued", "to": "sending", "detail": "bad\x00detail"},
            {"expect": "queued", "to": "sending", "provider_ref": "bad\ud800ref"},
        ]
        for kw in cases:
            with self.subTest(kw=kw):
                with self.assertRaises(ValueError):
                    send_mod._move(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_A,
                        delivery_id=DELIV_A,
                        **kw,
                    )

    def test_3515_move_rejects_falsy_or_malformed_observed_attempt(self) -> None:
        conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
        bad_attempts = [
            _FalsyTuple((NOW_UTC, 1)),
            [NOW_UTC, 1],
            (NOW_UTC,),
            (NOW_UTC, 1, "extra"),
            (datetime(2026, 8, 7, 9, 14), 1),  # naive datetime
            (NOW_UTC, True),  # bool subclass of int
            (NOW_UTC, -1),
            ("2026-08-07T09:14:00Z", 1),
        ]
        for bad in bad_attempts:
            with self.subTest(observed_attempt=repr(bad)):
                with self.assertRaises(ValueError):
                    send_mod._move(
                        conn,
                        tenant_id=TENANT_A,
                        card_id=CARD_A,
                        delivery_id=DELIV_A,
                        expect="sending",
                        to="outcome_ambiguous",
                        observed_attempt=bad,
                    )

    def test_3515_consent_why_rejects_non_exact_bool_and_evil_urgency_str(self) -> None:
        bad_kwargs = [
            {"urgency": "routine", "safety_adjacent": "false", "harm_correction": False},
            {"urgency": "routine", "safety_adjacent": 1, "harm_correction": False},
            {"urgency": "routine", "safety_adjacent": False, "harm_correction": 0},
            {"urgency": "routine", "safety_adjacent": False, "harm_correction": "false"},
            {"urgency": "routine", "safety_adjacent": False, "harm_correction": False, "at_drive": 1},
            {"urgency": _EvilUrgencyStr("routine"), "safety_adjacent": False, "harm_correction": False},
            {"urgency": 123, "safety_adjacent": False, "harm_correction": False},
        ]
        for kw in bad_kwargs:
            with self.subTest(kw=kw):
                conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        send_mod._consent_why(
                            cur,
                            tenant_id=TENANT_A,
                            legs=[(MEMBER_REF_A, "sms", PHONE_FICTIONAL)],
                            **kw,
                        )

    def test_3515_planning_timezone_for_notice_rejects_non_exact_bool_and_str(self) -> None:
        bad_cases = [
            ("America/Los_Angeles", {"urgency": "routine", "safety_adjacent": "false", "harm_correction": False}),
            ("America/Los_Angeles", {"urgency": "routine", "safety_adjacent": False, "harm_correction": 1}),
            ("America/Los_Angeles", {"urgency": _EvilUrgencyStr("routine"), "safety_adjacent": False, "harm_correction": False}),
            (_EvilStateStr("America/Los_Angeles"), {"urgency": "routine", "safety_adjacent": False, "harm_correction": False}),
        ]
        for tz_val, kw in bad_cases:
            with self.subTest(tz=tz_val, kw=kw):
                with self.assertRaises(ValueError):
                    send_mod._planning_timezone_for_notice(tz_val, **kw)

    def test_3515_four_internal_helpers_enforce_tenancy_before_secondary_checks(self) -> None:
        class SpentBudget:
            def spent(self) -> bool:
                return True

        entries = [
            (
                "_move",
                lambda c: send_mod._move(
                    c,
                    tenant_id=TENANT_A,
                    card_id="not-a-uuid",
                    delivery_id="not-a-uuid",
                    expect=123,
                    to=456,
                    fictional_only="yes",
                ),
            ),
            (
                "_activate",
                lambda c: send_mod._activate(
                    c,
                    tenant_id=TENANT_A,
                    notice_id="not-a-uuid",
                    fictional_only="yes",
                ),
            ),
            (
                "_resend_on_ambiguity",
                lambda c: send_mod._resend_on_ambiguity(
                    c,
                    tenant_id=TENANT_A,
                    card_id="not-a-uuid",
                    notice_id="not-a-uuid",
                    delivery_id="not-a-uuid",
                    channel="sms",
                    read_attempts=1,
                    read_since=NOW_UTC,
                    send_clock="not-a-clock",
                    fictional_only="yes",
                ),
            ),
            (
                "_has_drivable_due_rows_bad_args",
                lambda c: send_mod._has_drivable_due_rows(
                    c,
                    tenant_id=TENANT_A,
                    notice_id="not-a-uuid",
                    adapters={},
                    send_clock="not-a-clock",
                    budget=SpentBudget(),
                ),
            ),
            (
                "_has_drivable_due_rows_early_return",
                lambda c: send_mod._has_drivable_due_rows(
                    c,
                    tenant_id=TENANT_A,
                    notice_id=NOTICE_A,
                    adapters={},
                    send_clock=NOW_UTC,
                    budget=SpentBudget(),
                ),
            ),
        ]
        for label, fn in entries:
            with self.subTest(helper=label):
                conn = _TxTrackingConn(
                    session_tenant=TENANT_B,
                    autocommit=False,
                    status=TransactionStatus.IDLE,
                    forbid_domain_sql=True,
                )
                with self.assertRaises(ValueError) as ctx:
                    fn(conn)
                self.assertIn("session's tenant", str(ctx.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


class TestIssue3516NulHostileReprUnsendableAndOverflow(unittest.TestCase):
    """#3516 [P2]: NUL/surrogates/channels, HostileRepr, Unsendable type, OverflowError->ValueError."""

    def test_3516_record_dlr_rejects_hostile_repr_nul_surrogates_and_invalid_channels(self) -> None:
        conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
        cases = [
            {"provider_ref": "SM-1", "status": _HostileRepr(), "channel": "sms"},
            {"provider_ref": "SM-1", "status": _HostileReprStr("delivered"), "channel": "sms"},
            {"provider_ref": "SM-1", "status": "delivered", "channel": _HostileRepr()},
            {"provider_ref": _HostileRepr(), "status": "delivered", "channel": "sms"},
            {"provider_ref": "SM-\x001", "status": "delivered", "channel": "sms"},
            {"provider_ref": "SM-\ud8001", "status": "delivered", "channel": "sms"},
            {"provider_ref": "SM-1", "status": "delivered", "channel": "sms\x00"},
            {"provider_ref": "SM-1", "status": "delivered", "channel": "sms\ud800"},
            {"provider_ref": "SM-1", "status": "delivered", "channel": "push"},
            {"provider_ref": "SM-1", "status": "delivered", "channel": "in_app"},
            {"provider_ref": "SM-1", "status": "delivered", "channel": _EvilChannelStr("sms")},
        ]
        for kw in cases:
            with self.subTest(kw=type(kw["status"]).__name__ + "/" + type(kw["channel"]).__name__):
                with self.assertRaises(ValueError):
                    send_mod.record_dlr(conn, tenant_id=TENANT_A, **kw)

    def test_3516_r1_p2_dlr_row_enforces_tenancy_before_pg_str_validation(self) -> None:
        for bad_session, expected_phrase in ((TENANT_B, "session's tenant"), (None, "app.tenant_id")):
            with self.subTest(session=bad_session):
                conn = _TxTrackingConn(
                    session_tenant=bad_session,
                    autocommit=False,
                    status=TransactionStatus.IDLE,
                    forbid_domain_sql=True,
                )
                with self.assertRaises(ValueError) as ctx:
                    send_mod._dlr_row(
                        conn,
                        tenant_id=TENANT_A,
                        provider_ref="SM\x001",
                        channel="sms\x00",
                    )
                self.assertIn(expected_phrase, str(ctx.exception))
                self.assertNotIn("NUL", str(ctx.exception))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3516_verified_signed_words_and_move_never_trigger_hostile_repr(self) -> None:
        art, good_hash, own = _valid_artifact()
        # HostileRepr notice_id on LegacySeal, MalformedSeal, BrokenSeal, ForeignSeal
        with self.assertRaises(send_mod.LegacySeal):
            send_mod.verified_signed_words(_HostileRepr(), "not-a-dict", good_hash, own)
        with self.assertRaises(send_mod.LegacySeal):
            send_mod.verified_signed_words(_HostileReprStr(NOTICE_A), {}, good_hash, own)
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(_HostileRepr(), art, "not-bytes", own)
        with self.assertRaises(send_mod.BrokenSeal):
            send_mod.verified_signed_words(_HostileRepr(), art, b"\x00" * 32, own)
        with self.assertRaises(send_mod.ForeignSeal):
            send_mod.verified_signed_words(
                _HostileRepr(), art, good_hash, ["other", "other", {}, "other"]
            )
        bad_body_art = dict(art, rendered_body="Line1\r\nLine2")
        with self.assertRaises(send_mod.MalformedSeal):
            send_mod.verified_signed_words(
                _HostileRepr(), bad_body_art, artifact_hash(bad_body_art), own
            )

        # HostileRepr expect in _move raises ValueError (never RuntimeError)
        conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
        for bad_expect in (_HostileRepr(), _HostileReprStr("queued")):
            with self.assertRaises(ValueError):
                send_mod._move(
                    conn,
                    tenant_id=TENANT_A,
                    card_id=CARD_A,
                    delivery_id=DELIV_A,
                    expect=bad_expect,
                    to="sending",
                )

    def test_3516_record_endpoint_suppression_validates_exact_str_nul_surrogate_and_channel(self) -> None:
        bad_cases = [
            {"channel": "push", "endpoint": PHONE_FICTIONAL, "source": "sms_stop"},
            {"channel": "sms\x00", "endpoint": PHONE_FICTIONAL, "source": "sms_stop"},
            {"channel": _EvilChannelStr("sms"), "endpoint": PHONE_FICTIONAL, "source": "sms_stop"},
            {"channel": "sms", "endpoint": PHONE_FICTIONAL + "\x00", "source": "sms_stop"},
            {"channel": "sms", "endpoint": PHONE_FICTIONAL + "\ud800", "source": "sms_stop"},
            {"channel": "sms", "endpoint": _EvilChannelStr(PHONE_FICTIONAL), "source": "sms_stop"},
            {"channel": "sms", "endpoint": "", "source": "sms_stop"},
            {"channel": "email", "endpoint": EMAIL_FICTIONAL, "source": "complaint\x00"},
            {"channel": "email", "endpoint": EMAIL_FICTIONAL, "source": "complaint\ud800"},
            {"channel": "email", "endpoint": EMAIL_FICTIONAL, "source": _EvilChannelStr("complaint")},
            {"channel": "email", "endpoint": EMAIL_FICTIONAL, "source": ""},
        ]
        for kw in bad_cases:
            with self.subTest(kw=kw):
                conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        send_mod.record_endpoint_suppression(
                            cur, tenant_id=TENANT_A, suppressed=True, **kw
                        )

    def test_3516_record_unsendable_requires_unsendable_instance_and_clean_text(self) -> None:
        conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)
        for bad_refused in (
            "plain string",
            ValueError("plain value error"),
            None,
            123,
            _HostileRepr(),
            send_mod.LegacySeal("bad\x00nul"),
            send_mod.BrokenSeal("bad\ud800surrogate"),
        ):
            with self.subTest(refused=type(bad_refused).__name__):
                with self.assertRaises(ValueError):
                    send_mod.record_unsendable(
                        conn,
                        tenant_id=TENANT_A,
                        notice_id=NOTICE_A,
                        refused=bad_refused,
                    )

    def test_3516_overflow_errors_converted_to_value_error(self) -> None:
        conn = _TxTrackingConn(session_tenant=TENANT_A, autocommit=True, forbid_domain_sql=True)

        class DummyWire:
            wire = "fake"

        # 1. reconcile_ambiguous at year 0001-01-01T00:05Z (subtracting 15m overflows)
        with self.assertRaises(ValueError):
            send_mod.reconcile_ambiguous(
                conn,
                tenant_id=TENANT_A,
                adapter=DummyWire(),
                now=datetime(1, 1, 1, 0, 5, tzinfo=timezone.utc),
            )

        # 2. cascade.plan_channels with huge cascade_window_minutes
        for channels, window_mins in ((("sms", "email"), 10**12), (("sms",), 10**13)):
            with self.assertRaises(ValueError):
                cascade_mod.plan_channels(
                    urgency="routine",
                    safety_adjacent=False,
                    channels=channels,
                    tenant_timezone=TZ_LA,
                    quiet_hours=QUIET,
                    cascade_window_minutes=window_mins,
                    now=NOW_UTC,
                )

        # 3. cascade.plan_channels at year-9999 boundary (quiet-hours rollover,
        # timezone conversion, and stagger addition all convert OverflowError -> ValueError)
        for tz_name, boundary_now in (
            ("UTC", datetime(9999, 12, 31, 23, 0, tzinfo=timezone.utc)),
            ("Asia/Tokyo", datetime(9999, 12, 31, 23, 0, tzinfo=timezone.utc)),
            (TZ_LA, datetime(9999, 12, 31, 23, 55, tzinfo=timezone.utc)),
        ):
            with self.subTest(tz_name=tz_name, now=boundary_now.isoformat()):
                with self.assertRaises(ValueError):
                    cascade_mod.plan_channels(
                        urgency="routine",
                        safety_adjacent=False,
                        channels=("sms", "email"),
                        tenant_timezone=tz_name,
                        quiet_hours=QUIET,
                        cascade_window_minutes=15,
                        now=boundary_now,
                    )


if __name__ == "__main__":
    unittest.main()
