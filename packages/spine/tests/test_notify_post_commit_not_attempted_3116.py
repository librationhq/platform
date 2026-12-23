"""Red-first regression witnesses for #3116: post-commit `SendNotAttempted` across all 4 callers.

Zero database, zero sleeps, fictional data only. Each in-memory transactional store enforces
the real PostgreSQL CHECK constraints and trigger edges from migrations 0128, 0130, 0134,
and 0151:
  1. `page_delivery._attempt_open` -> settles `submitting -> unknown` (0134), calls
     `judgment.judge(..., answered=False)`, never raises `RuntimeError` or aborts remaining
     urgent pages;
  2. `notify.send._drive_queued` -> settles `sending -> outcome_ambiguous` (0130) with
     `AFTER_THE_RECORD_MOVED`, never strands `sending`, never aborts remaining recipients or
     skips `_activate()`;
  3. `ride_back._send_open` -> settles `sending -> failed` with `why='not_attempted'` (0128),
     never strands `sending` and never seals a false `outcome_ambiguous`;
  4. `member_sign_in._one` -> settles `sending -> done` with `outcome='ambiguous'` and
     `contact_ids=None` (strictly legal under 0151 `member_sign_in_outcome_is_known` and
     `member_sign_in_a_code_only_where_sent`), scrubbing PII and never stranding `sending`.
"""
from __future__ import annotations

import copy
import hashlib
import os
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine import page_delivery as pd  # noqa: E402
from packages.spine import ride_back as rb  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import wire_transport as wt  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    AFTER_THE_RECORD_MOVED,
    SendNotAttempted,
)

SECRET = "fictional-secret-placeholder-3116"
TO = "+12015550142"
TO_2 = "+12015550143"
SID_B = "SM" + "b2c3d4e5" * 4

TENANT_ID = "00000000-0000-4000-8000-000000003116"
CARD_ID = "00000000-0000-4000-8000-000000003117"
NOTICE_ID = "00000000-0000-4000-8000-000000003118"
PAGE_ID_1 = uuid.UUID("00000000-0000-4000-8000-000000003111")
PAGE_ID_2 = uuid.UUID("00000000-0000-4000-8000-000000003112")
ASK_ID = "00000000-0000-4000-8000-000000003119"
REPORT_ID = "00000000-0000-4000-8000-00000000311a"
APPROVAL_ID = "00000000-0000-4000-8000-00000000311b"
CONTACT_ID = "00000000-0000-4000-8000-00000000c116"
NOW = datetime(2026, 12, 15, 14, 0, 0, tzinfo=timezone.utc)


class _ManualClock:
    def __init__(self, start: float) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now


class _ExpiredOpenSend:
    """Mimics `twilio_shape.OpenSend.send()` when `self._deadline` expires during T1b."""

    def __init__(self, *, clock=None, step: float = 0.0) -> None:
        self._clock = clock
        self._step = step
        self.closed = False

    def send(self) -> str:
        if self._clock is not None:
            self._clock.now += self._step
        raise SendNotAttempted(wt.NOT_REACHED)

    def close(self) -> None:
        self.closed = True


class _SuccessOpenSend:
    def __init__(self, ref: str = SID_B) -> None:
        self._ref = ref
        self.closed = False

    def send(self) -> str:
        return self._ref

    def close(self) -> None:
        self.closed = True


class _PageDeliveryFakeDB:
    """In-memory transactional DB enforcing migration 0134's `page_delivery_attempts` CHECKs."""

    ALLOWED_STATES = frozenset({"submitting", "unknown", "accepted", "refused"})

    def __init__(self) -> None:
        self.attempts: dict[uuid.UUID, dict] = {}
        self.staged: list[dict] = []

    @contextmanager
    def transaction(self):
        snap_a = copy.deepcopy(self.attempts)
        snap_s = copy.deepcopy(self.staged)
        try:
            yield
        except BaseException:
            self.attempts = snap_a
            self.staged = snap_s
            raise

    def cursor(self):
        return _PageDeliveryFakeCursor(self)


class _PageDeliveryFakeCursor:
    def __init__(self, db: _PageDeliveryFakeDB) -> None:
        self._db = db
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._rows = []
        self.rowcount = 0
        if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
            self._rows = [("read committed",)]
            return
        if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
            self._rows = [("escalation_task", PAGE_ID_1, CARD_ID, None, None)]
            return
        if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
            self._rows = [(None, None)]
            return
        if "global_send_freeze" in sql:
            self._rows = [(False, False)]
            return
        if ("SELECT o.operator_id FROM spine.operators o" in sql
                or sql == "LOCK TABLE spine.operator_roles IN SHARE MODE"
                or ("FROM spine.cards" in sql and "FOR SHARE" in sql)
                or ("FROM spine.reports" in sql and "FOR SHARE" in sql)):
            return
        if "INSERT INTO spine.page_delivery_attempts" in sql:
            aid = params["attempt_id"]
            self._db.attempts[aid] = {
                "attempt_id": aid,
                "page_id": params["page_id"],
                "slot": params["slot"],
                "try_no": params["try_no"],
                "wire": params["wire_name"],
                "roster_revision": params["revision"],
                "state": "submitting",
                "lease_token": params["lease_token"],
                "lease_until": NOW + timedelta(seconds=60),
                "observed_at": None,
                "provider_ref": None,
            }
            self._rows = [(aid,)]
            self.rowcount = 1
            return
        if "UPDATE spine.page_delivery_attempts a SET state = %s" in sql:
            outcome, provider_ref, _t, aid, lease_token = params
            if outcome not in _PageDeliveryFakeDB.ALLOWED_STATES:
                raise AssertionError(f"0134 CHECK violation: invalid state {outcome!r}")
            if (outcome == "accepted") != (provider_ref is not None):
                raise AssertionError("0134 CHECK violation: accepted iff provider_ref NOT NULL")
            row = self._db.attempts[aid]
            if row["state"] == "submitting" and row["lease_token"] == lease_token:
                row["state"] = outcome
                row["observed_at"] = NOW
                row["provider_ref"] = provider_ref
                row["lease_token"] = None
                row["lease_until"] = None
                self._rows = [(row["page_id"], row["slot"], row["try_no"], row["wire"], row["roster_revision"])]
                self.rowcount = 1
            return
        if "SELECT p.card_id, r.seat_ref FROM spine.pages p" in sql:
            self._rows = [(CARD_ID, "oncall-primary-1")]
            return
        if "INSERT INTO spine.event_staging" in sql:
            self._db.staged.append({"literal": params[2], "payload": params[3]})
            self.rowcount = 1
            return
        raise AssertionError(f"unexpected SQL in _PageDeliveryFakeCursor: {sql}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _RideBackFakeDB:
    """In-memory transactional DB enforcing migration 0128's `ride_back_asks` transitions & CHECKs."""

    ALLOWED_FROM_SENDING = frozenset({"sent", "failed", "outcome_ambiguous"})

    def __init__(self, text: str) -> None:
        self.text = text
        self.digest = rb._hash(text)
        self.ask = {
            "ask_id": ASK_ID,
            "tenant_id": TENANT_ID,
            "card_id": CARD_ID,
            "report_id": REPORT_ID,
            "approval_id": APPROVAL_ID,
            "leaf": "plumbing.leak",
            "channel": "sms",
            "page_token": str(uuid.uuid4()),
            "state": "approved",
            "claimant": None,
            "sending_at": None,
            "provider_ref": None,
            "wire": None,
            "window_ends_at": None,
            "why": None,
            "created_at": NOW,
        }

    @contextmanager
    def transaction(self):
        snap = copy.deepcopy(self.ask)
        try:
            yield
        except BaseException:
            self.ask = snap
            raise

    def cursor(self):
        return _RideBackFakeCursor(self)


class _RideBackFakeCursor:
    def __init__(self, db: _RideBackFakeDB) -> None:
        self._db = db
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._rows = []
        self.rowcount = 0
        compact = " ".join(sql.split())
        if compact.startswith("UPDATE spine.ride_back_asks SET state = 'sending'"):
            assert self._db.ask["state"] == "approved"
            self._db.ask["state"] = "sending"
            self._db.ask["claimant"] = params[0]
            self._db.ask["sending_at"] = NOW
            self.rowcount = 1
            return
        if "SET state = 'failed'" in compact:
            assert self._db.ask["state"] == "sending", "0128 trigger violation"
            if "why = 'provider_refused'" in compact:
                why = "provider_refused"
            elif "why = 'not_attempted'" in compact:
                why = "not_attempted"
            else:
                raise AssertionError(f"0128 CHECK ride_back_an_end_says_why: missing visible why in {compact}")
            self._db.ask["state"] = "failed"
            self._db.ask["why"] = why
            self._db.ask["wire"] = params[0]
            self.rowcount = 1
            return
        if compact.startswith("UPDATE spine.ride_back_asks SET state = %s, provider_ref = %s"):
            new_state = params[0]
            assert new_state in _RideBackFakeDB.ALLOWED_FROM_SENDING
            self._db.ask["state"] = new_state
            self._db.ask["provider_ref"] = params[1]
            self._db.ask["wire"] = params[2]
            self._db.ask["window_ends_at"] = NOW + timedelta(hours=72)
            self._rows = [(self._db.ask["window_ends_at"],)]
            self.rowcount = 1
            return
        raise AssertionError(f"unexpected SQL in _RideBackFakeCursor: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _MemberSignInFakeDB:
    """In-memory transactional DB enforcing migration 0151's CHECK constraints & trigger."""

    KNOWN_OUTCOMES = frozenset({
        "frozen", "stale", "not_on_file", "not_sent_departed",
        "suppressed", "throttled", "sent", "ambiguous", "refused",
    })

    def __init__(self, endpoint: str) -> None:
        self.endpoint = endpoint
        self.rows: dict[str, dict] = {}
        self.order: list[str] = []

    def add_queued(self, n: int) -> str:
        sid = f"00000000-0000-4000-8000-{n:012d}"
        self.rows[sid] = {
            "sign_in_id": sid,
            "tenant_id": TENANT_ID,
            "challenge_hash": hashlib.sha256(f"ch-{n}".encode()).digest(),
            "handle_mac": ms.handle_mac(SECRET.encode(), TENANT_ID, self.endpoint),
            "contact_ids": [CONTACT_ID],
            "state": "queued",
            "outcome": None,
            "code_mac": None,
            "requested_at": NOW,
        }
        self.order.append(sid)
        return sid

    @contextmanager
    def transaction(self):
        snap = copy.deepcopy(self.rows)
        try:
            yield
        except BaseException:
            self.rows = snap
            raise

    def cursor(self):
        return _MemberSignInFakeCursor(self)


class _MemberSignInFakeCursor:
    def __init__(self, db: _MemberSignInFakeDB) -> None:
        self._db = db
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._rows = []
        self.rowcount = 0
        db = self._db
        if "spine.current_tenant()" in sql:
            self._rows = [(TENANT_ID,)]
            return
        if "SELECT synthetic FROM spine.tenants" in sql:
            self._rows = [(True,)]
            return
        if "global_send_freeze" in sql:
            self._rows = [(False, False)]
            return
        if "pg_advisory_xact_lock" in sql:
            self._rows = [(None,)]
            return
        if "SELECT clock_timestamp()" in sql:
            self._rows = [(NOW,)]
            return
        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s" in sql:
            return
        if "SELECT s.sign_in_id::text FROM spine.member_sign_ins" in sql:
            tenant_id, tried = params
            for sid in db.order:
                r = db.rows[sid]
                if r["tenant_id"] == tenant_id and r["state"] == "queued" and sid not in tried:
                    self._rows = [(sid,)]
                    return
            return
        if "SELECT s.state, s.challenge_hash, s.handle_mac, s.contact_ids" in sql:
            tenant_id, sid = params
            r = db.rows.get(sid)
            if r is not None and r["tenant_id"] == tenant_id:
                self._rows = [(r["state"], r["challenge_hash"], r["handle_mac"],
                               copy.deepcopy(r["contact_ids"]), r["requested_at"])]
            return
        if "SELECT DISTINCT c.endpoint FROM spine.member_contacts" in sql:
            if params[1]:
                self._rows = [(db.endpoint,)]
            return
        if "FROM spine.member_contacts c" in sql and "opted_out" in sql:
            self._rows = [("member-3116", False, "sis.contacts", NOW, NOW, True, True)]
            return
        if "FROM spine.channel_suppressions" in sql:
            self._rows = [(False,)]
            return
        if "count(*) FILTER" in sql and "spine.member_sign_ins" in sql:
            _at1, _s, _at2, _l, tenant_id, mac = params
            n = sum(
                1 for r in db.rows.values()
                if r["tenant_id"] == tenant_id and r["handle_mac"] == mac
                and (r["state"] == "sending" or r["outcome"] in ("sent", "ambiguous"))
            )
            self._rows = [(n, n)]
            return
        if "UPDATE spine.member_sign_ins SET state = 'sending'" in sql:
            code_mac, _sent_at, _exp_at, _mins, tenant_id, sid = params
            r = db.rows[sid]
            if r["tenant_id"] == tenant_id and r["state"] == "queued":
                r["state"] = "sending"
                r["code_mac"] = code_mac
                self.rowcount = 1
            return
        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL" in sql:
            outcome, tenant_id, sid, expected_state = params
            if outcome not in _MemberSignInFakeDB.KNOWN_OUTCOMES:
                raise AssertionError(
                    f"0151 CHECK member_sign_in_outcome_is_known violated: {outcome!r}"
                )
            r = db.rows[sid]
            if r["code_mac"] is not None and outcome not in ("sent", "ambiguous", "refused"):
                raise AssertionError(
                    f"0151 CHECK member_sign_in_a_code_only_where_sent violated: {outcome!r} with code_mac"
                )
            if r["tenant_id"] == tenant_id and r["state"] == expected_state:
                r["state"] = "done"
                r["outcome"] = outcome
                r["contact_ids"] = None
                self.rowcount = 1
            return
        raise AssertionError(f"unexpected SQL in _MemberSignInFakeCursor: {sql}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class TestPostCommitSendNotAttempted3116(unittest.TestCase):
    """Issue #3116: all 4 callers must catch post-commit `SendNotAttempted` from `wire_open.send()`."""

    def test_3116_page_delivery_attempt_open_settles_unknown_and_judges_without_crashing(self) -> None:
        db = _PageDeliveryFakeDB()
        clock = _ManualClock(100.0)
        judgment = pd.Judgment(clock=clock)
        out = {"sent": 0, "held": 0}
        aid_1 = uuid.uuid4()
        aid_2 = uuid.uuid4()

        pd._attempt_open(
            db, out,
            tenant_id=TENANT_ID,
            wire_open=_ExpiredOpenSend(clock=clock, step=0.05),
            wire_name="fake",
            page_id=PAGE_ID_1,
            slot="primary",
            try_no=1,
            revision=1,
            client_ref=aid_1,
            attempt_id=aid_1,
            lease_token=uuid.uuid4(),
            judgment=judgment,
            opened_for=0.01,
            refusal=None,
        )
        self.assertEqual(db.attempts[aid_1]["state"], "unknown")
        self.assertIsNone(db.attempts[aid_1]["lease_token"])
        self.assertIsNone(db.attempts[aid_1]["provider_ref"])
        self.assertEqual(out["sent"], 1)
        self.assertEqual(out["unknown"], 1)
        self.assertFalse(judgment.closed())

        pd._attempt_open(
            db, out,
            tenant_id=TENANT_ID,
            wire_open=_SuccessOpenSend(SID_B),
            wire_name="fake",
            page_id=PAGE_ID_2,
            slot="primary",
            try_no=1,
            revision=1,
            client_ref=aid_2,
            attempt_id=aid_2,
            lease_token=uuid.uuid4(),
            judgment=judgment,
            opened_for=0.01,
            refusal=None,
        )
        self.assertEqual(db.attempts[aid_2]["state"], "accepted")
        self.assertEqual(db.attempts[aid_2]["provider_ref"], SID_B)
        self.assertEqual(out["accepted"], 1)

        aid_3 = uuid.uuid4()
        pd._attempt_open(
            db, out,
            tenant_id=TENANT_ID,
            wire_open=_ExpiredOpenSend(clock=clock, step=0.30),
            wire_name="fake",
            page_id=uuid.uuid4(),
            slot="primary",
            try_no=1,
            revision=1,
            client_ref=aid_3,
            attempt_id=aid_3,
            lease_token=uuid.uuid4(),
            judgment=judgment,
            opened_for=0.01,
            refusal=None,
        )
        self.assertEqual(db.attempts[aid_3]["state"], "unknown")
        self.assertTrue(judgment.closed())

    def test_3116_notify_send_drive_queued_settles_ambiguous_and_continues_remaining_recipients(self) -> None:
        d1 = str(uuid.uuid4())
        d2 = str(uuid.uuid4())
        tok1 = str(uuid.uuid4())
        tok2 = str(uuid.uuid4())

        moves: list[tuple[str, str, str, str | None]] = []
        allowed_from_sending = frozenset({"dispatched", "gateway_accepted", "failed", "outcome_ambiguous"})

        def fake_move(conn, *, tenant_id, card_id, delivery_id, expect, to,
                      detail=None, provider_ref=None, **_kw):
            if expect == "sending":
                self.assertIn(to, allowed_from_sending)
            moves.append((delivery_id, expect, to, detail))

        class _FakeConn:
            def cursor(self):
                return nullcontext(self)

            def transaction(self):
                return nullcontext(self)

            def execute(self, sql, params=None):
                self._sql = sql

            def fetchall(self):
                return [
                    (d1, "member-1", TO, tok1, "sms", NOW),
                    (d2, "member-2", TO_2, tok2, "sms", NOW),
                ]

        class _Adapter:
            wire = "fake"

        open_sends = [_ExpiredOpenSend(), _SuccessOpenSend(SID_B)]

        with (
            mock.patch.object(send_mod, "_enclosure"),
            mock.patch.object(
                send_mod,
                "_signed_head",
                return_value=("Fictional safety alert.", "urgent", False, False, ()),
            ),
            mock.patch.object(send_mod, "_signed_audience", return_value=((), (), frozenset())),
            mock.patch.object(send_mod, "_consent_why", return_value={
                ("member-1", "sms"): (TO, None),
                ("member-2", "sms"): (TO_2, None),
            }),
            mock.patch.object(send_mod, "_turn_is_open"),
            mock.patch.object(send_mod, "opened", side_effect=open_sends),
            mock.patch.object(send_mod, "_move", side_effect=fake_move),
        ):
            counts = send_mod._drive_queued(
                _FakeConn(),
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                notice_id=NOTICE_ID,
                adapters={"sms": _Adapter()},
                send_clock=NOW,
            )

        self.assertEqual(counts["ambiguous"], 1)
        self.assertEqual(counts["accepted"], 1)
        self.assertEqual(
            moves,
            [
                (d1, "queued", "sending", None),
                (d1, "sending", "outcome_ambiguous", AFTER_THE_RECORD_MOVED),
                (d2, "queued", "sending", None),
                (d2, "sending", "dispatched", None),
            ],
        )

    def test_3116_ride_back_send_open_settles_failed_without_false_outcome_ambiguous(self) -> None:
        text = rb.SMS.replace("{place}", "Alder Hall")
        db = _RideBackFakeDB(text)

        class _Adapter:
            wire = "fake"

        sealed_calls: list[dict] = []
        with (
            mock.patch.object(rb, "_checked", return_value=(db.ask, text, TO)),
            mock.patch.object(rb, "_window_hours", return_value=72),
            mock.patch.object(rb, "_seal_sent", side_effect=lambda *a, **kw: sealed_calls.append(kw)),
        ):
            result = rb._send_open(
                db, TENANT_ID, ASK_ID, _Adapter(), "worker-3116",
                _ExpiredOpenSend(), text, TO,
            )

        self.assertEqual(result, "failed")
        self.assertEqual(db.ask["state"], "failed")
        self.assertEqual(db.ask["why"], "not_attempted")
        self.assertEqual(db.ask["wire"], "fake")
        self.assertIsNone(db.ask["window_ends_at"])
        self.assertEqual(sealed_calls, [])

    def test_3116_member_sign_in_one_settles_done_and_scrubs_contact_ids(self) -> None:
        db = _MemberSignInFakeDB(TO)
        sid_1 = db.add_queued(1)
        sid_2 = db.add_queued(2)

        class _Adapter:
            wire = "fake"

        clock = _ManualClock(1000.0)
        budget = SendBudget(5.0, clock=clock)
        open_sends = [_ExpiredOpenSend(), _SuccessOpenSend(SID_B)]

        with (
            mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET}),
            mock.patch.object(ms, "opened", side_effect=open_sends),
        ):
            report = ms.lane(db, tenant_id=TENANT_ID, adapter=_Adapter(), budget=budget)

        self.assertNotIn("errors", report)
        self.assertEqual(report.get("ambiguous"), 1)
        self.assertEqual(report.get("sent"), 1)
        self.assertEqual(db.rows[sid_1]["state"], "done")
        self.assertEqual(db.rows[sid_1]["outcome"], "ambiguous")
        self.assertIsNone(db.rows[sid_1]["contact_ids"])
        self.assertEqual(db.rows[sid_2]["state"], "done")
        self.assertEqual(db.rows[sid_2]["outcome"], "sent")
        self.assertIsNone(db.rows[sid_2]["contact_ids"])
        self.assertTrue(all(w.closed for w in open_sends))


if __name__ == "__main__":
    unittest.main()
