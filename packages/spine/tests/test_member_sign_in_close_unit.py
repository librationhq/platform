"""#2355 — `member_sign_in._one()` must settle T2 before closing the wire and isolate close errors (zero-DB unit tests).

Drives the public `member_sign_in.lane()` entry point with an in-memory transactional
fake database (enforcing 0151's state/scrub invariants and `_check()`'s quota predicate)
and a virtual clock (`SendBudget` with explicit clock), proving every failure mode:

  * F1  `wire_open.close()` raises `OSError(EBADF)` after `send()` succeeds ->
        T2 `_done(..., "sent", state="sending")` runs and commits BEFORE `close()`,
        row is `state='done'`, `outcome='sent'`, `contact_ids=None`, and `lane()`
        returns `{"sent": 1}` with no `"errors"`.
  * F2  `wire_open.close()` raises `OSError(EBADF)` after `send()` raises `SendRefused` ->
        T2 settles `outcome='refused'`, `contact_ids=None`, and does NOT leak quota
        (3 subsequent sends under `CAP_SHORT=(3, 15)` all succeed).
  * F3  `wire_open.close()` raises `OSError(EBADF)` after `send()` raises `SendAmbiguous` ->
        T2 settles `outcome='ambiguous'`, `contact_ids=None`, `lane()` returns
        `{"ambiguous": 1}` with no `"errors"`.
  * F4  `wire_open.send()` raises an unexpected exception (`RuntimeError`) AND `close()`
        raises `OSError` -> `close()` is called, row stays `'sending'`, and `lane()`
        records `"RuntimeError"` (original failure never masked by teardown `OSError`).
  * F5  T1 raises before `send()` AND `close()` raises `OSError` -> `send()` is not
        called, `close()` is called, T1 rolls back, and `lane()` records T1's
        original exception type (never masked by teardown `OSError`).
  * F6  T2 raises after `send()` AND `close()` raises `OSError` -> `close()` is called,
        T2 rolls back, and `lane()` records T2's original exception type (never masked).
  * F7  T1 early exits (`suppressed`, `contended`) while `close()` raises `OSError` ->
        `send()` is not called, `close()` is called, and the early-exit outcome is
        returned without turning into a lane error.
  * F8  Teardown close logging never leaks the member's phone number or OTP code even
        when the exception message itself embeds them.

Fictional data only (`555 01xx` numbers constructed at run time; synthetic UUIDs).
"""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import errno
import hashlib
import logging
import os
import pathlib
import re
import sys
import unittest
from contextlib import contextmanager
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000002355"
SECRET = "test-session-secret-member-sign-in-close"
CONTACT_ID = "00000000-0000-4000-8000-00000000c001"


_AREA = "312"


def _fictional_phone(line: int) -> str:
    return f"+1{_AREA}55501{line:02d}"


def _sign_in_id(n: int) -> str:
    return f"00000000-0000-4000-8000-{n:012d}"


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _FakeDB:
    """In-memory transactional stand-in for the tables `member_sign_in.lane()` touches."""

    def __init__(self, endpoint: str) -> None:
        self.endpoint = endpoint
        self.rows: dict[str, dict] = {}
        self.row_order: list[str] = []
        self.suppressed = False
        self.frozen = False
        self.events: list[str] = []
        self.on_t1_update = None
        self.on_t2_done = None
        self._in_tx = False
        self._snapshot = None

    def add_queued(self, n: int, *, endpoint: str | None = None) -> str:
        ep = endpoint or self.endpoint
        sid = _sign_in_id(n)
        self.rows[sid] = {
            "sign_in_id": sid,
            "tenant_id": TENANT_ID,
            "kind": "code",
            "channel": "sms",
            "challenge_hash": hashlib.sha256(f"challenge-{n}".encode()).digest(),
            "handle_mac": ms.handle_mac(SECRET.encode(), TENANT_ID, ep),
            "contact_ids": [CONTACT_ID],
            "state": "queued",
            "outcome": None,
            "code_mac": None,
            "requested_at": datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc),
        }
        self.row_order.append(sid)
        return sid

    @contextmanager
    def transaction(self):
        if self._in_tx:
            raise AssertionError("nested transaction not expected")
        self._in_tx = True
        self._snapshot = copy.deepcopy(self.rows)
        pending_events: list[str] = []
        self._pending_events = pending_events
        try:
            yield
        except BaseException:
            self.rows = self._snapshot
            raise
        else:
            self.events.extend(pending_events)
        finally:
            self._in_tx = False
            self._snapshot = None
            self._pending_events = None

    def cursor(self):
        return _FakeCursor(self)


class _FakeCursor:
    def __init__(self, db: _FakeDB) -> None:
        self._db = db
        self._result: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._result = []
        self.rowcount = 0
        db = self._db

        if "spine.current_tenant()" in sql:
            self._result = [(TENANT_ID,)]
            return

        if "SELECT synthetic FROM spine.tenants" in sql:
            self._result = [(True,)]
            return

        if "global_send_freeze" in sql:
            self._result = [(False, db.frozen)]
            return

        if "pg_advisory_xact_lock" in sql:
            self._result = [(None,)]
            return

        if "SELECT clock_timestamp()" in sql:
            self._result = [(datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc),)]
            return

        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s" in sql:
            # Batch _settle in lane()
            self.rowcount = 0
            return

        if "SELECT s.sign_in_id::text FROM spine.member_sign_ins" in sql:
            tenant_id, tried = params
            for sid in db.row_order:
                r = db.rows[sid]
                if r["tenant_id"] == tenant_id and r["state"] == "queued" and sid not in tried:
                    self._result = [(sid,)]
                    return
            return

        if "SELECT s.state, s.challenge_hash, s.handle_mac, s.contact_ids" in sql:
            tenant_id, sid = params
            r = db.rows.get(sid)
            if r is not None and r["tenant_id"] == tenant_id:
                self._result = [(r["state"], r["challenge_hash"], r["handle_mac"],
                                 copy.deepcopy(r["contact_ids"]), r["requested_at"])]
            return

        if "SELECT DISTINCT c.endpoint FROM spine.member_contacts" in sql:
            _tenant_id, contact_ids = params
            if contact_ids:
                self._result = [(db.endpoint,)]
            return

        if "FROM spine.member_contacts c" in sql and "opted_out" in sql:
            ts = datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc)
            self._result = [("close-member-1", False, "sis.contacts", ts, ts, True, True)]
            return

        if "FROM spine.channel_suppressions" in sql:
            self._result = [(db.suppressed,)]
            return

        if "count(*) FILTER" in sql and "spine.member_sign_ins" in sql:
            _at1, _short_mins, _at2, _long_mins, tenant_id, mac = params
            counted = sum(
                1 for r in db.rows.values()
                if r["tenant_id"] == tenant_id
                and r["handle_mac"] == mac
                and (r["state"] == "sending" or r["outcome"] in ("sent", "ambiguous"))
            )
            self._result = [(counted, counted)]
            return

        if "UPDATE spine.member_sign_ins SET state = 'sending'" in sql:
            if db.on_t1_update is not None:
                db.on_t1_update()
            code_mac, _sent_at, _exp_at, _mins, tenant_id, sid = params
            r = db.rows[sid]
            if r["tenant_id"] == tenant_id and r["state"] == "queued":
                r["state"] = "sending"
                r["code_mac"] = code_mac
                self.rowcount = 1
                if db._pending_events is not None:
                    db._pending_events.append(f"T1:commit:sending:{sid}")
            return

        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL" in sql:
            outcome, tenant_id, sid, expected_state = params
            if expected_state == "sending" and db.on_t2_done is not None:
                db.on_t2_done()
            r = db.rows[sid]
            if r["tenant_id"] == tenant_id and r["state"] == expected_state:
                r["state"] = "done"
                r["outcome"] = outcome
                r["contact_ids"] = None
                self.rowcount = 1
                if db._pending_events is not None:
                    tag = "T2" if expected_state == "sending" else "T1"
                    db._pending_events.append(f"{tag}:commit:done:{outcome}:{sid}")
            return

        raise AssertionError(f"unexpected SQL in fake cursor: {sql}")

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _TwoPhaseAdapter:
    """Two-phase SMS adapter (`open_send` on the class, as `provider.opened()` requires)."""

    wire = "fake"

    def __init__(
        self,
        db: _FakeDB,
        *,
        on_open=None,
        send_behavior=None,
        close_error=None,
        fail_close_from_call: int = 2,
    ) -> None:
        self._db = db
        self._on_open = on_open
        self._send_behavior = send_behavior
        self._close_error = close_error
        self._fail_close_from_call = fail_close_from_call
        self.sent_bodies: list[str] = []
        self.close_calls: list[int] = []
        self._open_seq = 0

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        self._open_seq += 1
        seq = self._open_seq
        if self._on_open is not None:
            self._on_open(seq, endpoint, body, client_ref)
        outer = self
        calls_for_this_open = [0]

        class _Open:
            def send(self) -> str:
                outer._db.events.append(f"wire:send:{client_ref}")
                outer.sent_bodies.append(body)
                if outer._send_behavior is not None:
                    return outer._send_behavior(seq, endpoint, body, client_ref)
                return f"SM{seq:032d}"

            def close(self) -> None:
                calls_for_this_open[0] += 1
                call_no = calls_for_this_open[0]
                outer.close_calls.append(call_no)
                outer._db.events.append(f"wire:close:{call_no}:{client_ref}")
                if outer._close_error is not None and call_no >= outer._fail_close_from_call:
                    err = outer._close_error
                    raise err(endpoint, body) if callable(err) else err

        return _Open()

    def send(self, **kw):
        raise AssertionError("one-phase send must not be called on a two-phase adapter")


class MemberSignInCloseUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        env = patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)

    def _run_lane(self, db: _FakeDB, adapter) -> dict:
        budget = SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock())
        return ms.lane(db, tenant_id=TENANT_ID, adapter=adapter, budget=budget)

    def test_F1_close_oserror_after_send_succeeds_settles_done_and_scrubs_contacts(self):
        """#2355 core trace: non-idempotent second `close()` raises `OSError(EBADF)` after `send()` succeeds.
        T2 `_done(..., 'sent', state='sending')` must commit BEFORE `wire_open.close()`, row is done/sent with
        `contact_ids=None`, and `lane()` returns `{'sent': 1}` with no errors."""
        ep = _fictional_phone(1)
        db = _FakeDB(ep)
        sid = db.add_queued(1)
        adapter = _TwoPhaseAdapter(
            db,
            close_error=OSError(errno.EBADF, "Bad file descriptor"),
            fail_close_from_call=2,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING) as logs:
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"sent": 1})
            self.assertEqual(len(adapter.sent_bodies), 1)
            self.assertEqual(adapter.close_calls, [1, 2])
            row = db.rows[sid]
            self.assertEqual(row["state"], "done")
            self.assertEqual(row["outcome"], "sent")
            self.assertIsNone(row["contact_ids"])
            self.assertIsNotNone(row["code_mac"])

            # Strict ordering proof: T2 commits BEFORE the post-send close in _one()'s finally block.
            t2_idx = db.events.index(f"T2:commit:done:sent:{sid}")
            close2_idx = db.events.index(f"wire:close:2:{sid}")
            self.assertLess(t2_idx, close2_idx, db.events)
        self.assertTrue(any("OSError" in line for line in logs.output), logs.output)

    def test_F2_close_oserror_after_send_refused_settles_refused_and_does_not_leak_quota(self):
        """A `SendRefused` followed by `close()` raising `OSError(EBADF)` must settle to `done/refused` with
        `contact_ids=None` so it never stays stranded at `'sending'` and never burns `CAP_SHORT` quota."""
        ep = _fictional_phone(2)
        db = _FakeDB(ep)
        sids = [db.add_queued(i) for i in range(1, 5)]

        def send_behavior(seq, _ep, _body, _ref):
            if seq == 1:
                raise SendRefused("provider rejected")
            return f"SM{seq:032d}"

        adapter = _TwoPhaseAdapter(
            db,
            send_behavior=send_behavior,
            close_error=OSError(errno.EBADF, "Bad file descriptor"),
            fail_close_from_call=2,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING):
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"refused": 1, "sent": 3})
            self.assertEqual(db.rows[sids[0]]["state"], "done")
            self.assertEqual(db.rows[sids[0]]["outcome"], "refused")
            self.assertIsNone(db.rows[sids[0]]["contact_ids"])
            for sid in sids[1:]:
                self.assertEqual(db.rows[sid]["state"], "done")
                self.assertEqual(db.rows[sid]["outcome"], "sent")
                self.assertIsNone(db.rows[sid]["contact_ids"])

    def test_F3_close_oserror_after_send_ambiguous_settles_ambiguous_and_scrubs_contacts(self):
        """A `SendAmbiguous` followed by `close()` raising `OSError(EBADF)` must settle to `done/ambiguous`
        with `contact_ids=None` before `close()` runs."""
        ep = _fictional_phone(3)
        db = _FakeDB(ep)
        sid = db.add_queued(3)
        adapter = _TwoPhaseAdapter(
            db,
            send_behavior=lambda *_a: (_ for _ in ()).throw(SendAmbiguous("502 after write")),
            close_error=OSError(errno.EBADF, "Bad file descriptor"),
            fail_close_from_call=2,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING):
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"ambiguous": 1})
            self.assertEqual(db.rows[sid]["state"], "done")
            self.assertEqual(db.rows[sid]["outcome"], "ambiguous")
            self.assertIsNone(db.rows[sid]["contact_ids"])
            self.assertLess(
                db.events.index(f"T2:commit:done:ambiguous:{sid}"),
                db.events.index(f"wire:close:2:{sid}"),
                db.events,
            )

    def test_F4_close_oserror_after_unexpected_send_crash_settles_ambiguous_and_scrubs_contacts(self):
        """#3684: when `send()` crashes outside the provider vocabulary (`RuntimeError`) after T1 committed
        `'sending'` AND `close()` also raises `OSError`, T2 settles `done/ambiguous` with `contact_ids=None`
        before `close()`, `close()` still runs with its `OSError` isolated, and `lane()` reports `ambiguous=1`."""
        ep = _fictional_phone(4)
        db = _FakeDB(ep)
        sid = db.add_queued(4)
        adapter = _TwoPhaseAdapter(
            db,
            send_behavior=lambda *_a: (_ for _ in ()).throw(RuntimeError("worker crashed mid-send")),
            close_error=OSError(errno.EBADF, "Bad file descriptor"),
            fail_close_from_call=2,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING) as logs:
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"ambiguous": 1})
            self.assertEqual(adapter.close_calls, [1, 2])
            self.assertEqual(db.rows[sid]["state"], "done")
            self.assertEqual(db.rows[sid]["outcome"], "ambiguous")
            self.assertIsNone(db.rows[sid]["contact_ids"])
            self.assertLess(
                db.events.index(f"T2:commit:done:ambiguous:{sid}"),
                db.events.index(f"wire:close:2:{sid}"),
                db.events,
            )
        joined = "\n".join(logs.output)
        self.assertIn("RuntimeError", joined)
        self.assertIn("OSError", joined)

    def test_F5_close_oserror_when_T1_raises_still_closes_wire_and_preserves_T1_error(self):
        """When T1 raises before `send()` AND `wire_open.close()` also raises `OSError`, `send()` never runs,
        `close()` is still called, T1 rolls back, and `lane()` records T1's original error (not `OSError`)."""
        ep = _fictional_phone(5)
        db = _FakeDB(ep)
        sid = db.add_queued(5)

        def fail_t1():
            raise ValueError("db lost in T1")

        db.on_t1_update = fail_t1
        adapter = _TwoPhaseAdapter(
            db,
            close_error=OSError(errno.EBADF, "Bad file descriptor"),
            fail_close_from_call=1,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING):
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"errors": [{"code": "send", "error": "ValueError"}]})
            self.assertEqual(adapter.sent_bodies, [])
            self.assertEqual(adapter.close_calls, [1])
            self.assertEqual(db.rows[sid]["state"], "queued")
            self.assertIsNone(db.rows[sid]["outcome"])

    def test_F6_close_oserror_when_T2_raises_still_closes_wire_and_preserves_T2_error(self):
        """When T2 raises after `send()` AND `wire_open.close()` also raises `OSError`, `close()` still runs,
        T2 rolls back cleanly, and `lane()` records T2's original error (not `OSError`)."""
        ep = _fictional_phone(6)
        db = _FakeDB(ep)
        sid = db.add_queued(6)

        def fail_t2():
            raise KeyError("db lost in T2")

        db.on_t2_done = fail_t2
        adapter = _TwoPhaseAdapter(
            db,
            close_error=OSError(errno.EBADF, "Bad file descriptor"),
            fail_close_from_call=2,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING):
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"errors": [{"code": "send", "error": "KeyError"}]})
            self.assertEqual(len(adapter.sent_bodies), 1)
            self.assertEqual(adapter.close_calls, [1, 2])
            self.assertEqual(db.rows[sid]["state"], "sending")
            self.assertIsNone(db.rows[sid]["outcome"])

    def test_F7_close_oserror_on_T1_early_exit_preserves_outcome_and_closes_wire(self):
        """When T1 exits early (`suppressed` or `contended`) after opening the wire and `close()` raises
        `OSError`, `send()` is not called, `close()` runs, and the committed outcome is preserved."""
        for label, mutate, expected in (
            ("suppressed", lambda db, _sid: setattr(db, "suppressed", True), "suppressed"),
            ("contended", lambda db, sid: db.rows[sid].__setitem__("state", "sending"), "contended"),
        ):
            with self.subTest(exit_path=label):
                ep = _fictional_phone(7 if label == "suppressed" else 8)
                db = _FakeDB(ep)
                sid = db.add_queued(7 if label == "suppressed" else 8)
                adapter = _TwoPhaseAdapter(
                    db,
                    on_open=lambda _seq, _ep, _body, ref, d=db: mutate(d, ref),
                    close_error=OSError(errno.EBADF, "Bad file descriptor"),
                    fail_close_from_call=1,
                )
                with self.assertLogs(ms.__name__, level=logging.WARNING):
                    report = self._run_lane(db, adapter)
                    self.assertEqual(report, {expected: 1})
                    self.assertEqual(adapter.sent_bodies, [])
                    self.assertEqual(adapter.close_calls, [1])
                    if expected == "suppressed":
                        self.assertEqual(db.rows[sid]["state"], "done")
                        self.assertEqual(db.rows[sid]["outcome"], "suppressed")
                        self.assertIsNone(db.rows[sid]["contact_ids"])

    def test_F8_close_error_log_never_leaks_endpoint_or_code_even_if_exception_contains_them(self):
        """F21 privacy/secret guarantee: even if a broken transport embeds the recipient's phone number and
        OTP code in the `OSError` message, teardown logging logs only the exception class name."""
        ep = _fictional_phone(9)
        db = _FakeDB(ep)
        db.add_queued(9)
        adapter = _TwoPhaseAdapter(
            db,
            close_error=lambda endpoint, body: OSError(errno.EBADF, f"EBADF closing {endpoint} body={body}"),
            fail_close_from_call=2,
        )
        with self.assertLogs(ms.__name__, level=logging.WARNING) as logs:
            report = self._run_lane(db, adapter)
            self.assertEqual(report, {"sent": 1})
        [body] = adapter.sent_bodies
        code = re.search(r"code is ([0-9]{8})\.", body).group(1)
        joined = "\n".join(logs.output)
        self.assertIn("OSError", joined)
        self.assertNotIn(code, joined)
        self.assertNotIn(ep, joined)
        self.assertNotIn(ep.lstrip("+"), joined)
        self.assertNotIn(body, joined)

    def test_F9_clean_close_commits_T2_before_close_and_logs_no_warning(self):
        """Happy path: when `close()` succeeds cleanly, T2 still commits strictly before the final `close()`,
        no warning is logged, and the row settles `done/sent` with `contact_ids=None`."""
        ep = _fictional_phone(10)
        db = _FakeDB(ep)
        sid = db.add_queued(10)
        adapter = _TwoPhaseAdapter(db, close_error=None)
        with self.assertNoLogs(ms.__name__, level=logging.WARNING):
            report = self._run_lane(db, adapter)

        self.assertEqual(report, {"sent": 1})
        self.assertEqual(adapter.close_calls, [1, 2])
        self.assertEqual(db.rows[sid]["state"], "done")
        self.assertEqual(db.rows[sid]["outcome"], "sent")
        self.assertIsNone(db.rows[sid]["contact_ids"])
        self.assertLess(
            db.events.index(f"T2:commit:done:sent:{sid}"),
            db.events.index(f"wire:close:2:{sid}"),
            db.events,
        )


if __name__ == "__main__":
    unittest.main()
