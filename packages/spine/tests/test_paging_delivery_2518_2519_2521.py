"""Zero-DB witnesses for #2518, #2519, and #2521 (paging & page delivery).

Failure modes proved without a database:
  #2518  `paging.sweep_pages` runs window-blind (`_stale_arm`) and ANY-HOUR
         (`_high_need_arm`, `_no_seat_arm`) arms BEFORE evaluating
         `window_at(moment)`, then strictly requires exact `'business_hours'`
         or `'after_hours'` strings at the window gate, raising `ValueError`
         on malformed, miscased, blank, `None`, non-string, or `__eq__`-spoofing
         returns (and propagating naive-`now` `ValueError`) BEFORE running any
         of the 4 after-hours arms.
  #2519  (a) `page_delivery.beat` (when `wire is not None`) and
         `page_delivery.deliver_due` validate `wire.wire` as exact `str`
         matching 0134's `^[a-z][a-z0-9_]{0,31}$` (ASCII, no trailing newline,
         no `str`-subclass `__str__` spoofing) before any database action or
         wire open, and `beat()` reads `wire.wire` ONCE so a mutating property
         cannot flip between `beat()` and delivery.
         (b) `page_delivery._attempt_open` validates `provider_ref` as exact
         `str` with no NUL bytes, valid UTF-8 (no lone surrogates), and a
         visible character (`reasons.has_visible_character`); any invalid ref
         settles cleanly as `outcome='unknown', provider_ref=None,
         answered=False` (tripping `Judgment` when slow), and `out['sent']`
         increments only after `_settle()` commits a settled row (never on
         failure or fence loss).
  #2521  `paging.acknowledge_page` and `page_delivery.record_manual_fallback`
         return canonical `page_id` from SQL `RETURNING` and write canonical
         `str(returned_page_id)` into staged `page.acknowledged` and
         `page.manual_fallback_recorded` payloads even when callers supply
         uppercase, `{braced}`, or 32-hex PostgreSQL UUID forms.

Fictional data only: `+12015550171`, fictional seat handles, explicit clocks.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import page_delivery, paging  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000002518"
ONCALL = "night-desk-2518"
EP_ONCALL = "+12015550171"
FIXED_NOW = datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)
NAIVE_NOW = datetime(2026, 12, 14, 15, 0)


class _VirtualClock:
    """Explicit monotonic clock for `page_delivery.Judgment`."""

    def __init__(self, start: float = 100.0):
        self.t = start

    def __call__(self) -> float:
        return self.t


class _NoTouchConn:
    """Fails the test if any DB cursor or transaction is touched."""

    closed = False
    autocommit = True

    class _Info:
        transaction_status = page_delivery.psycopg.pq.TransactionStatus.IDLE

    info = _Info()

    def __init__(self):
        self.cursor_calls = 0
        self.transaction_calls = 0

    def cursor(self):
        self.cursor_calls += 1
        raise AssertionError("database cursor must not be touched")

    def transaction(self):
        self.transaction_calls += 1
        raise AssertionError("database transaction must not be touched")


class _ScriptedCursor:
    """Minimal cursor returning scripted `fetchone` / `fetchall` sequences."""

    def __init__(self, *, ones=None, alls=None):
        self._ones = list(ones or [])
        self._alls = list(alls or [])
        self.calls: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))
        self._last_sql = sql

    def fetchone(self):
        if getattr(self, "_last_sql", "") in (
            "SHOW transaction_isolation",
            "SHOW default_transaction_isolation",
        ):
            return ("read committed",)
        return self._ones.pop(0)

    def fetchall(self):
        return self._alls.pop(0)


class _ScriptedConn:
    """Minimal autocommit idle connection wrapping a scripted cursor."""

    closed = False
    autocommit = True

    class _Info:
        transaction_status = page_delivery.psycopg.pq.TransactionStatus.IDLE

    info = _Info()

    def __init__(self, *, ones=None, alls=None):
        self.cur = _ScriptedCursor(ones=ones, alls=alls)
        self.transactions = 0

    def cursor(self):
        return self.cur

    def transaction(self):
        conn = self

        class _Tx:
            def __enter__(self):
                conn.transactions += 1
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

        return _Tx()


class _EqAlwaysTrue:
    """Non-string object whose `__eq__` returns True for everything."""

    def __eq__(self, other):
        return True


class _EqAlwaysTrueStr(str):
    """`str` subclass whose `__eq__` spoofs equality against valid tokens."""

    def __eq__(self, other):
        return True


class _SpoofWireStr(str):
    """`str` subclass matching the regex on its buffer, spoofing `__str__`."""

    def __str__(self):
        return "BAD\nWIRE"


class _SpoofVisibleEmptyStr(str):
    """`str` subclass with empty buffer that spoofs `has_visible_character`."""

    def __iter__(self):
        return iter("X")

    def __bool__(self):
        return True


class _SpoofBadStrMethod(str):
    """`str` subclass with visible buffer whose `__str__` returns empty."""

    def __str__(self):
        return ""


class _BadWire:
    """Wire carrying an arbitrary `.wire` attribute and tracking opens."""

    def __init__(self, wire_name, *, omit_attr: bool = False):
        if not omit_attr:
            self.wire = wire_name
        self.opened = 0
        self.sent = 0

    def open_send(self, *, endpoint, body, client_ref):
        self.opened += 1
        raise AssertionError("wire.open_send must not be called")

    def send(self, *, endpoint, body, client_ref):
        self.sent += 1
        raise AssertionError("wire.send must not be called")


class _MutatingWire:
    """Wire whose `.wire` property flips from valid to invalid on read 2."""

    def __init__(self):
        self.wire_reads = 0

    @property
    def wire(self):
        self.wire_reads += 1
        return "fake" if self.wire_reads == 1 else "BAD_SECOND_READ"

    def send(self, *, endpoint, body, client_ref):
        return "SM-mutating-ok-1"


class _OpenResult:
    """Minimal open wire handle returning a scripted `provider_ref`."""

    def __init__(self, result, *, clock: _VirtualClock | None = None,
                 seconds: float = 0.0):
        self._result = result
        self._clock = clock
        self._seconds = seconds
        self.closed = False

    def send(self):
        if self._clock is not None:
            self._clock.t += self._seconds
        return self._result

    def close(self):
        self.closed = True


class Issue2518WindowRegimeTest(unittest.TestCase):
    """#2518: window-blind/any-hour arms run first; window gate fails closed."""

    def _conn_for_pre_window_arms(self):
        stale_pid = uuid.uuid4()
        stale_subject = uuid.uuid4()
        stale_card = uuid.uuid4()
        hn_task = uuid.uuid4()
        hn_card = uuid.uuid4()
        hn_notice = uuid.uuid4()
        hn_page = uuid.uuid4()
        req_id = uuid.uuid4()
        req_salt = b"fictional-salt-2518"
        req_page = uuid.uuid4()
        return _ScriptedConn(
            ones=[
                ({"minutes": 15},),         # _ack_minutes
                (stale_pid,),               # _stale_arm UPDATE RETURNING
                None,                       # _cascade -> none_configured
                (ONCALL, "seam"),           # oncall_contacts
                (True,),                    # _high_need_arm _non_appeal_page_recipient
                (hn_page, FIXED_NOW),       # _high_need_arm _page INSERT
                (req_page, FIXED_NOW),      # _no_seat_arm _page INSERT
                None,                       # _observer_silent_arm
            ],
            alls=[
                [(stale_pid, "escalation_task", stale_subject,
                  stale_card, FIXED_NOW)],  # _stale_arm SELECT
                [(hn_task, hn_card, hn_notice)],  # _high_need_arm SELECT
                [],                         # _high_need_arm _page operators FOR SHARE
                [(req_id, req_salt)],       # _no_seat_arm RECORD_KIND SELECT
                [],                         # _no_seat_arm already paged
                [(str(req_id),)],           # _no_seat_arm _page FOR SHARE live_ids
                [],                         # _no_seat_arm _page already_paged
                [],                         # _no_seat_arm FLOOD_KIND SELECT
            ],
        )

    def test_invalid_window_regimes_run_any_hour_arms_then_raise_before_after_hours(self):
        bad_regimes = (
            None,
            "",
            "   ",
            "BUSINESS_HOURS",
            "AFTER_HOURS",
            "Business_Hours",
            "daytime",
            "open",
            "closed",
            "business_hours ",
            " business_hours",
            "after_hours\n",
            "business_hours\n",
            0,
            1,
            True,
            False,
            [],
            object(),
            _EqAlwaysTrue(),
            _EqAlwaysTrueStr("daytime"),
        )
        for bad in bad_regimes:
            with self.subTest(regime=repr(bad)):
                conn = self._conn_for_pre_window_arms()
                seen_moments = []

                def window_at(moment, val=bad):
                    seen_moments.append(moment)
                    return val

                with mock.patch.object(paging, "assert_session_tenant"), \
                        mock.patch.object(paging, "anyone_can_read",
                                          return_value=False), \
                        mock.patch(
                            "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                            return_value={
                                "harm_risk_pages": 0,
                                "harm_risk_resolved": 0,
                                "harm_risk_unpaged": 0,
                                "harm_risk_suppressed": 0,
                                "harm_risk_roster_unconfigured": False,
                                "detector_errors": {},
                            },
                        ):
                    with self.assertRaises(ValueError):
                        paging.sweep_pages(
                            conn, tenant_id=TENANT, window_at=window_at,
                            now=FIXED_NOW)
                self.assertEqual(seen_moments, [FIXED_NOW])
                sqls = "\n".join(sql for sql, _ in conn.cur.calls)
                # Window-blind stale arm + ANY-HOUR high-need & no-seat arms
                # ALL executed and committed before the window gate failed.
                self.assertIn("SET stale_sealed_at = now()", sqls)
                self.assertIn("FROM spine.restore_reach_tasks", sqls)
                self.assertIn("FROM spine.record_requests", sqls)
                self.assertEqual(conn.transactions, 4)
                # ZERO after-hours arms ran.
                self.assertNotIn("FROM spine.escalation_tasks", sqls)
                self.assertNotIn("FROM spine.appeal_clocks", sqls)
                self.assertNotIn("FROM spine.staging_quarantine", sqls)

    def test_naive_now_fails_closed_before_any_arm_runs(self):
        # Strengthened by #3470: naive `now` is rejected strictly after
        # tenancy and BEFORE Arms 1-3 execute or commit.
        conn = self._conn_for_pre_window_arms()

        def strict_window(moment):
            raise AssertionError("window_at must not be called on naive now")

        with mock.patch.object(paging, "assert_session_tenant"), \
                mock.patch.object(paging, "anyone_can_read",
                                  return_value=False):
            with self.assertRaises(ValueError):
                paging.sweep_pages(
                    conn, tenant_id=TENANT, window_at=strict_window,
                    now=NAIVE_NOW)
        sqls = "\n".join(sql for sql, _ in conn.cur.calls)
        self.assertNotIn("SET stale_sealed_at = now()", sqls)
        self.assertNotIn("FROM spine.restore_reach_tasks", sqls)
        self.assertNotIn("FROM spine.record_requests", sqls)
        self.assertNotIn("FROM spine.tenants", sqls)
        self.assertEqual(conn.transactions, 0)
        self.assertNotIn("FROM spine.escalation_tasks", sqls)
        self.assertNotIn("FROM spine.appeal_clocks", sqls)
        self.assertNotIn("FROM spine.staging_quarantine", sqls)

    def test_valid_business_hours_and_after_hours_keep_window_gate(self):
        # business_hours: calls window_at once, returns reason='window_open',
        # and does not query the 4 after-hours arms.
        seen_bh = []
        conn_bh = _ScriptedConn(
            ones=[
                ({"minutes": 15},),  # _ack_minutes
                (ONCALL, "seam"),    # oncall_contacts
                None,                # _observer_silent_arm
            ],
            alls=[
                [],  # stale
                [],  # high_need
            ],
        )
        with mock.patch.object(paging, "assert_session_tenant"), \
                mock.patch.object(paging, "anyone_can_read",
                                  return_value=True), \
                mock.patch(
                    "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                    return_value={
                        "harm_risk_pages": 0,
                        "harm_risk_resolved": 0,
                        "harm_risk_unpaged": 0,
                        "harm_risk_suppressed": 0,
                        "harm_risk_roster_unconfigured": False,
                        "detector_errors": {},
                    },
                ):
            out = paging.sweep_pages(
                conn_bh, tenant_id=TENANT,
                window_at=lambda m: (seen_bh.append(m), "business_hours")[1],
                now=FIXED_NOW)
        self.assertEqual(seen_bh, [FIXED_NOW])
        self.assertEqual(out.get("reason"), "window_open")
        queried_sql = "\n".join(sql for sql, _ in conn_bh.cur.calls)
        self.assertNotIn("spine.escalation_tasks", queried_sql)
        self.assertNotIn("spine.appeal_clocks", queried_sql)
        self.assertNotIn("spine.staging_quarantine", queried_sql)

        # after_hours: calls window_at once and runs all 4 after-hours arms.
        seen_ah = []
        conn_ah = _ScriptedConn(
            ones=[
                ({"minutes": 15},),  # _ack_minutes
                (ONCALL, "seam"),    # oncall_contacts
                None,                # _observer_silent_arm
            ],
            alls=[
                [],  # stale
                [],  # high_need
                [],  # escalation_tasks
                [],  # appeal_clocks
                [],  # record_requests (RECORD_KIND)
                [],  # pages (RECORD_KIND)
                [],  # record_requests (FLOOD_KIND)
                [],  # pages (FLOOD_KIND)
                [],  # staging_quarantine
            ],
        )
        with mock.patch.object(paging, "assert_session_tenant"), \
                mock.patch.object(paging, "anyone_can_read",
                                  return_value=True), \
                mock.patch(
                    "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                    return_value={
                        "harm_risk_pages": 0,
                        "harm_risk_resolved": 0,
                        "harm_risk_unpaged": 0,
                        "harm_risk_suppressed": 0,
                        "harm_risk_roster_unconfigured": False,
                        "detector_errors": {},
                    },
                ):
            out_ah = paging.sweep_pages(
                conn_ah, tenant_id=TENANT,
                window_at=lambda m: (seen_ah.append(m), "after_hours")[1],
                now=FIXED_NOW)
        self.assertEqual(seen_ah, [FIXED_NOW])
        self.assertNotIn("reason", out_ah)
        queried_ah = "\n".join(sql for sql, _ in conn_ah.cur.calls)
        self.assertIn("spine.escalation_tasks", queried_ah)
        self.assertIn("spine.appeal_clocks", queried_ah)
        self.assertIn("spine.record_requests", queried_ah)
        self.assertIn("spine.staging_quarantine", queried_ah)


class Issue2519WireAndProviderRefTest(unittest.TestCase):
    """#2519: `wire.wire` validation and `provider_ref` / `sent` safety."""

    BAD_WIRES = (
        None,
        "",
        " ",
        "Fake",
        "FAKE",
        "1fake",
        "_fake",
        "fake-wire",
        "fake wire",
        "fake\n",
        "fake\r",
        "a" + "0" * 32,  # 33 chars (exceeds 0134's 32-char limit)
        "f\u00e9",       # non-ASCII
        "a\u0660",       # Unicode digit outside ASCII 0-9
        123,
        b"fake",
        ["fake"],
        _SpoofWireStr("fake"),
    )

    def test_beat_rejects_invalid_wire_name_before_any_db_or_wire_action(self):
        # Issue #3293: `beat()` validates tenancy via `assert_session_tenant`
        # before `_wire_name(wire)`, then rejects invalid `wire.wire` before
        # any enclosure/roster read, escalation, transaction, or wire open.
        for bad in self.BAD_WIRES:
            with self.subTest(wire=repr(bad)):
                conn = _ScriptedConn(ones=[(TENANT,)])
                wire = _BadWire(bad)
                with self.assertRaises(ValueError):
                    page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
                self.assertEqual(
                    [sql for sql, _ in conn.cur.calls],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertEqual(conn.transactions, 0)
                self.assertEqual(wire.opened, 0)
                self.assertEqual(wire.sent, 0)

        with self.subTest(wire="missing_attr"):
            conn = _ScriptedConn(ones=[(TENANT,)])
            wire = _BadWire(None, omit_attr=True)
            with self.assertRaises(ValueError):
                page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
            self.assertEqual(
                [sql for sql, _ in conn.cur.calls],
                ["SELECT spine.current_tenant()"],
            )
            self.assertEqual(conn.transactions, 0)
            self.assertEqual(wire.opened, 0)

    def test_deliver_due_rejects_invalid_or_none_wire_before_db_or_open(self):
        for bad in self.BAD_WIRES:
            with self.subTest(wire=repr(bad)):
                conn = _NoTouchConn()
                wire = _BadWire(bad)
                with self.assertRaises(ValueError):
                    page_delivery.deliver_due(
                        conn, tenant_id=TENANT, wire=wire)
                self.assertEqual(conn.cursor_calls, 0)
                self.assertEqual(conn.transaction_calls, 0)
                self.assertEqual(wire.opened, 0)
                self.assertEqual(wire.sent, 0)

        with self.subTest(wire="wire_is_None"):
            conn = _NoTouchConn()
            with self.assertRaises(ValueError):
                page_delivery.deliver_due(conn, tenant_id=TENANT, wire=None)
            self.assertEqual(conn.cursor_calls, 0)

        with self.subTest(wire="missing_attr"):
            conn = _NoTouchConn()
            wire = _BadWire(None, omit_attr=True)
            with self.assertRaises(ValueError):
                page_delivery.deliver_due(conn, tenant_id=TENANT, wire=wire)
            self.assertEqual(conn.cursor_calls, 0)

    def test_beat_reads_wire_name_once_and_ignores_post_validation_mutation(self):
        page_id = uuid.uuid4()
        attempt_id = uuid.uuid4()
        conn = _ScriptedConn(
            ones=[
                (True,),                   # synthetic tenant
                (1, ONCALL, EP_ONCALL),    # beat _roster
                (1, ONCALL, EP_ONCALL),    # _deliver_due _roster
                None,                      # _deliver_due _roster_backup
                ("escalation_task", uuid.uuid4(), None, None, None),  # _lock_page_w63_context
                (None, None),              # _lock_page
                (attempt_id,),             # INSERT attempt RETURNING
            ],
            alls=[
                [],                        # escalate_due
                [],                        # escalate_due _promote_implicated_backups
                [],                        # expire_backups
                [],                        # expired leases
                [],                        # resends
                [],                        # _deliver_due _promote_implicated_backups
                [],                        # backups
                [(page_id, "escalation_task", ONCALL, None, True, False)],  # due
            ],
        )
        wire = _MutatingWire()
        with mock.patch.object(page_delivery, "assert_session_tenant"), \
                mock.patch.object(page_delivery, "send_frozen",
                                  return_value=(False, False)), \
                mock.patch.object(page_delivery, "_settle",
                                  return_value=page_id):
            out = page_delivery.beat(
                conn, tenant_id=TENANT, wire=wire,
                judgment=page_delivery.Judgment(clock=_VirtualClock()))
        self.assertEqual(wire.wire_reads, 1)
        self.assertEqual(out["sent"], 1)
        self.assertEqual(out["accepted"], 1)
        insert_calls = [
            params for sql, params in conn.cur.calls
            if "INSERT INTO spine.page_delivery_attempts" in sql]
        self.assertEqual(len(insert_calls), 1)
        self.assertEqual(insert_calls[0]["wire_name"], "fake")

    def test_valid_wire_names_and_beat_wire_none_are_accepted(self):
        for good in ("a", "fake", "a" + "0" * 31, "twilio_fake_1"):
            with self.subTest(wire=good):
                conn = _ScriptedConn(
                    ones=[
                        (TENANT,),  # _promote_implicated_backups assert_session_tenant
                        None,       # _roster -> None (stop cleanly)
                    ],
                    alls=[[], [], [], []],  # expired, resends, _promote_implicated_backups, backups
                )
                wire = _BadWire(good)
                with mock.patch.object(page_delivery, "send_frozen",
                                       return_value=(False, False)):
                    out = page_delivery.deliver_due(
                        conn, tenant_id=TENANT, wire=wire)
                self.assertEqual(out["sent"], 0)

        # beat(..., wire=None) stays legal (reports unconfigured seam).
        conn_none = _ScriptedConn(
            ones=[
                (True,),                   # synthetic tenant
                (1, ONCALL, EP_ONCALL),    # _roster
            ],
            alls=[[], [], []],             # escalate_due, _promote_implicated_backups, expire_backups
        )
        with mock.patch.object(page_delivery, "assert_session_tenant"):
            out_none = page_delivery.beat(
                conn_none, tenant_id=TENANT, wire=None)
        self.assertEqual(out_none, {"unconfigured": "adapter (the SMS seam)"})

    def _run_attempt_open(self, send_return, *, clock_advance=0.0,
                          settle_return="page-uuid", settle_raises=None):
        page_id = uuid.uuid4()
        attempt_id = uuid.uuid4()
        lease_token = uuid.uuid4()
        clock = _VirtualClock()
        judgment = page_delivery.Judgment(clock=clock)
        out = page_delivery._counts()
        conn = _ScriptedConn(
            ones=[
                ("escalation_task", uuid.uuid4(), None, None, None),  # _lock_page_w63_context
                (None, None),   # _lock_page -> unacked, not stale
                (attempt_id,),  # INSERT page_delivery_attempts RETURNING
            ],
        )
        wire_open = _OpenResult(
            send_return, clock=clock, seconds=clock_advance)
        settle_calls = []

        def fake_settle(*args, **kwargs):
            settle_calls.append(kwargs)
            if settle_raises is not None:
                raise settle_raises
            return settle_return

        with mock.patch.object(page_delivery, "send_frozen",
                               return_value=(False, False)), \
                mock.patch.object(page_delivery, "_settle",
                                  side_effect=fake_settle):
            page_delivery._attempt_open(
                conn, out, tenant_id=TENANT, wire_open=wire_open,
                wire_name="fake", page_id=page_id, slot="primary", try_no=1,
                revision=1, client_ref=attempt_id, attempt_id=attempt_id,
                lease_token=lease_token, judgment=judgment, opened_for=0.0,
                refusal=None)
        return out, settle_calls, judgment

    def test_invalid_provider_ref_settles_unknown_with_null_ref_and_unanswered(self):
        bad_refs = (
            None,
            "",
            "   ",
            "\t\r\n",
            "\u200b",
            "\u200d",
            "\ufeff",
            "\u3000",
            "SM-123\x00",
            "\x00SM-123",
            "SM-123\ud800",
            "SM-123\udfff",
            _SpoofVisibleEmptyStr(""),
            _SpoofBadStrMethod("SM-123"),
            123,
            b"SM-bytes",
            ["SM-list"],
        )
        for bad in bad_refs:
            with self.subTest(provider_ref=repr(bad)):
                out, settles, judgment = self._run_attempt_open(
                    bad, clock_advance=page_delivery.WIRE_BOUND)
                self.assertEqual(len(settles), 1)
                self.assertEqual(settles[0]["outcome"], "unknown")
                self.assertIsNone(settles[0]["provider_ref"])
                self.assertEqual(out["accepted"], 0)
                self.assertEqual(out["unknown"], 1)
                self.assertEqual(out["sent"], 1)
                self.assertTrue(
                    judgment.found,
                    "slow invalid provider_ref must be judged unanswered")

    def test_valid_provider_ref_settles_accepted_and_does_not_trip_judgment(self):
        out, settles, judgment = self._run_attempt_open(
            "SM-fictional-ok-1", clock_advance=page_delivery.WIRE_BOUND + 1.0)
        self.assertEqual(len(settles), 1)
        self.assertEqual(settles[0]["outcome"], "accepted")
        self.assertEqual(settles[0]["provider_ref"], "SM-fictional-ok-1")
        self.assertEqual(out["accepted"], 1)
        self.assertEqual(out["unknown"], 0)
        self.assertEqual(out["sent"], 1)
        self.assertFalse(judgment.found)

    def test_sent_does_not_inflate_when_settle_fails_or_is_fenced_out(self):
        with self.assertRaises(RuntimeError):
            self._run_attempt_open(
                "SM-fictional-ok-2",
                settle_raises=RuntimeError("simulated settle failure"))
        # Verify directly with a caller-owned `out` dict that `out['sent']`
        # stayed 0 when `_settle` raised.
        page_id = uuid.uuid4()
        attempt_id = uuid.uuid4()
        out = page_delivery._counts()
        conn = _ScriptedConn(ones=[
            ("escalation_task", uuid.uuid4(), None, None, None),
            (None, None),
            (attempt_id,),
        ])
        with mock.patch.object(page_delivery, "send_frozen",
                               return_value=(False, False)), \
                mock.patch.object(page_delivery, "_settle",
                                  side_effect=RuntimeError("db down")):
            with self.assertRaises(RuntimeError):
                page_delivery._attempt_open(
                    conn, out, tenant_id=TENANT,
                    wire_open=_OpenResult("SM-fictional-ok-3"),
                    wire_name="fake", page_id=page_id, slot="primary",
                    try_no=1, revision=1, client_ref=attempt_id,
                    attempt_id=attempt_id, lease_token=uuid.uuid4(),
                    judgment=page_delivery.Judgment(clock=_VirtualClock()),
                    opened_for=0.0, refusal=None)
        self.assertEqual(out["sent"], 0)
        self.assertEqual(out["accepted"], 0)

        # Fenced out (`_settle` returns None): neither `sent` nor `accepted`
        # increments.
        out_fenced, _, _ = self._run_attempt_open(
            "SM-fictional-ok-4", settle_return=None)
        self.assertEqual(out_fenced["sent"], 0)
        self.assertEqual(out_fenced["accepted"], 0)


class Issue2521CanonicalPageIdTest(unittest.TestCase):
    """#2521: `acknowledge_page` and `record_manual_fallback` seal canonical UUID."""

    def _variants(self, canonical: uuid.UUID):
        raw = str(canonical)
        return (
            ("uppercase", raw.upper()),
            ("braced", "{" + raw + "}"),
            ("hex32", canonical.hex),
            ("braced_upper", "{" + raw.upper() + "}"),
        )

    def test_acknowledge_page_uses_canonical_returning_page_id(self):
        canonical = uuid.UUID("11223344-5566-4777-8888-99aabbccddee")
        subject = uuid.UUID("aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee")
        card = uuid.UUID("bbbbbbbb-cccc-4ddd-8eee-ffffffffffff")
        for label, supplied in self._variants(canonical):
            with self.subTest(variant=label):
                conn = _ScriptedConn(
                    ones=[
                        ("escalation_task", subject, card, None, None),
                        (False,),
                        (canonical, "escalation_task", subject, card),
                    ],
                )
                with mock.patch.object(paging, "assert_session_tenant"):
                    paging.acknowledge_page(
                        conn, tenant_id=TENANT, page_id=supplied,
                        actor_ref=ONCALL)
                update_sql, _ = next(
                    (s, p) for s, p in conn.cur.calls if "UPDATE spine.pages" in s
                )
                self.assertIn("RETURNING page_id", update_sql)
                insert_sql, insert_params = next(
                    (s, p) for s, p in conn.cur.calls if "spine.event_staging" in s
                )
                payload = json.loads(insert_params[3])
                self.assertEqual(payload["page_id"], str(canonical))
                self.assertEqual(payload["subject_id"], str(subject))

    def test_record_manual_fallback_uses_canonical_returning_page_id(self):
        canonical = uuid.UUID("11223344-5566-4777-8888-99aabbccddef")
        action_id = uuid.UUID("cccccccc-dddd-4eee-8fff-000000000001")
        card = uuid.UUID("dddddddd-eeee-4fff-8000-111111111111")
        for label, supplied in self._variants(canonical):
            with self.subTest(variant=label):
                conn = _ScriptedConn(
                    ones=[
                        ("escalation_task", uuid.uuid4(), card, None, None),     # meta SELECT
                        (False,),                                                # _page_implicates_seat_cur
                        (None, FIXED_NOW),                                       # _lock_page
                        ("manual_required", True, card, False, "escalation_task", None),  # SELECT phase
                        (action_id, canonical),                                  # INSERT fallback
                    ],
                )
                with mock.patch.object(page_delivery, "assert_session_tenant"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=supplied,
                        actor_ref=ONCALL, outcome="reached",
                        reached_ref="desk-2521")
                insert_fallback_sql, _ = next(
                    (s, p) for s, p in conn.cur.calls
                    if "INSERT INTO spine.page_manual_fallbacks" in s
                )
                self.assertIn("RETURNING action_id, page_id",
                              insert_fallback_sql)
                stage_sql, stage_params = next(
                    (s, p) for s, p in conn.cur.calls
                    if "spine.event_staging" in s
                )
                self.assertIn("spine.event_staging", stage_sql)
                payload = json.loads(stage_params[3])
                self.assertEqual(payload["page_id"], str(canonical))
                self.assertEqual(payload["outcome"], "reached")
                self.assertEqual(payload["reached_ref"], "desk-2521")


if __name__ == "__main__":
    unittest.main()
