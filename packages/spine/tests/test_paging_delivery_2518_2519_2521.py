"""Zero-DB witnesses for #2518, #2519, and #2521 (paging & page delivery).

Failure modes proved without a database:
  #2518  `paging.sweep_pages` accepts only exact `'business_hours'` or
         `'after_hours'` strings from `window_at(moment)`, raising `ValueError`
         before any database read or sweep write on malformed, miscased, blank,
         `None`, non-string, or `__eq__`-spoofing returns.
  #2519  (a) `page_delivery.beat` (when `wire is not None`) and
         `page_delivery.deliver_due` validate `wire.wire` against 0134's
         `^[a-z][a-z0-9_]{0,31}$` (ASCII, no trailing newline) before any
         database action or wire open.
         (b) `page_delivery._attempt_open` validates `provider_ref` as a string
         with a visible character (`reasons.has_visible_character`); `None`,
         non-string, empty, whitespace, and invisible-only refs settle cleanly
         as `outcome='unknown', provider_ref=None, answered=False` (tripping
         `Judgment` when slow), and `out['sent']` increments only after
         `_settle()` commits a settled row (never on failure or fence loss).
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

    def fetchone(self):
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
    """#2518: `sweep_pages` rejects any regime outside the two exact strings."""

    def test_invalid_window_regimes_raise_before_any_db_activity(self):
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
                conn = _NoTouchConn()
                seen_moments = []

                def window_at(moment):
                    seen_moments.append(moment)
                    return bad

                with self.assertRaises(ValueError):
                    paging.sweep_pages(
                        conn, tenant_id=TENANT, window_at=window_at,
                        now=FIXED_NOW)
                self.assertEqual(seen_moments, [FIXED_NOW])
                self.assertEqual(conn.cursor_calls, 0)
                self.assertEqual(conn.transaction_calls, 0)

    def test_valid_business_hours_and_after_hours_keep_window_gate(self):
        # business_hours: calls window_at once, returns reason='window_open',
        # and does not query the 4 after-hours arms.
        seen_bh = []
        conn_bh = _ScriptedConn(
            ones=[
                ({"minutes": 15},),  # _ack_minutes
                (ONCALL, "seam"),    # oncall_contacts
            ],
            alls=[
                [],  # stale
                [],  # high_need
            ],
        )
        with mock.patch.object(paging, "assert_session_tenant"), \
                mock.patch.object(paging, "anyone_can_read",
                                  return_value=True):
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
                                  return_value=True):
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
    )

    def test_beat_rejects_invalid_wire_name_before_any_db_or_wire_action(self):
        for bad in self.BAD_WIRES:
            with self.subTest(wire=repr(bad)):
                conn = _NoTouchConn()
                wire = _BadWire(bad)
                with self.assertRaises(ValueError):
                    page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
                self.assertEqual(conn.cursor_calls, 0)
                self.assertEqual(conn.transaction_calls, 0)
                self.assertEqual(wire.opened, 0)
                self.assertEqual(wire.sent, 0)

        with self.subTest(wire="missing_attr"):
            conn = _NoTouchConn()
            wire = _BadWire(None, omit_attr=True)
            with self.assertRaises(ValueError):
                page_delivery.beat(conn, tenant_id=TENANT, wire=wire)
            self.assertEqual(conn.cursor_calls, 0)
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

    def test_valid_wire_names_and_beat_wire_none_are_accepted(self):
        for good in ("a", "fake", "a" + "0" * 31, "twilio_fake_1"):
            with self.subTest(wire=good):
                conn = _ScriptedConn(
                    ones=[None],  # _roster -> None (stop cleanly)
                    alls=[[], [], []],  # expired, resends, backups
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
            alls=[[], []],                 # escalate_due, expire_backups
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
                    "slow blank/None provider_ref must be judged unanswered")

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
        conn = _ScriptedConn(ones=[(None, None), (attempt_id,)])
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
                    ones=[(canonical, "escalation_task", subject, card)],
                )
                with mock.patch.object(paging, "assert_session_tenant"):
                    paging.acknowledge_page(
                        conn, tenant_id=TENANT, page_id=supplied,
                        actor_ref=ONCALL)
                update_sql, _ = conn.cur.calls[0]
                self.assertIn("RETURNING page_id", update_sql)
                insert_sql, insert_params = conn.cur.calls[1]
                self.assertIn("spine.event_staging", insert_sql)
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
                        (None, FIXED_NOW),                       # _lock_page
                        ("manual_required", True, card, False),  # SELECT phase
                        (action_id, canonical),                  # INSERT fallback
                    ],
                )
                with mock.patch.object(page_delivery, "assert_session_tenant"):
                    page_delivery.record_manual_fallback(
                        conn, tenant_id=TENANT, page_id=supplied,
                        actor_ref=ONCALL, outcome="reached",
                        reached_ref="desk-2521")
                insert_fallback_sql, _ = conn.cur.calls[2]
                self.assertIn("RETURNING action_id, page_id",
                              insert_fallback_sql)
                stage_sql, stage_params = conn.cur.calls[3]
                self.assertIn("spine.event_staging", stage_sql)
                payload = json.loads(stage_params[3])
                self.assertEqual(payload["page_id"], str(canonical))
                self.assertEqual(payload["outcome"], "reached")
                self.assertEqual(payload["reached_ref"], "desk-2521")


if __name__ == "__main__":
    unittest.main()
