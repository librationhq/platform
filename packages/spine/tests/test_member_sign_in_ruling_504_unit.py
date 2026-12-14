"""#2808 — Zero-DB unit tests proving `member_sign_in._check()` / `lane()` enforces Ruling #504.

Ruling #504 (quoted in `packages/spine/member_sign_in.py` and
`db/migrations/0151_a_member_signs_in_with_a_code.sql`):
  A sign-in code is eligible ONLY when:
    1. Exactly ONE distinct current member holds the SMS number, AND
    2. The campus's own records LAST gave that number to her, AND
    3. The number / holder is not opted out or suppressed, and under its cap.

Drives `member_sign_in.lane()` end-to-end with an in-memory transactional fake DB
and virtual clock, covering every Ruling #504 failure mode:
  * 2+ distinct current members sharing a phone -> `not_on_file`, ZERO OTP sent.
  * Non-campus / member-originated / self-asserted / blank / NULL / whitespace /
    invisible-char `source` (`member_sms_start`, `MEMBER_SMS_START`,
    ` member_sms_start `, `member_sms_stop`, `member_sms_stop_all`,
    `member.declaration`, `self_asserted`, `sms_start`, `unknown`, `""`, `"   "`,
    `None`, `" sis.contacts "`, `"sis.contacts\u200b"`, `"sis."`, `"sis..contacts"`)
    -> `not_on_file`, ZERO OTP sent.
  * Legitimate campus institutional mirror sources (`sis.contacts`, `sis.directory`,
    `sis.housing`, `hr.directory`, `campus.contacts`, `registrar.contacts`,
    `idp.directory`) -> `sent`.
  * STOPped / opted-out sole current member (`source='member_sms_stop'`,
    `opted_out=True` or `channel_suppressions=True`) -> `suppressed` (NOT
    regressed to `not_on_file`), ZERO OTP sent.
  * Departed + current member sharing a phone:
      - Departed older, current newer (campus source) -> `sent`.
      - Current older, departed newer (campus source) -> `not_on_file`, ZERO OTP sent.
      - Departed and current tied on `(as_of, mirrored_at)` -> `not_on_file`, ZERO OTP sent.
      - Departed opted-out + current not opted-out -> `suppressed`, ZERO OTP sent.
  * Duplicate rows for same `member_ref`:
      - Duplicate campus rows for one current member -> `sent`.
      - Older campus row + newer `member_sms_start` row -> `not_on_file`, ZERO OTP sent.
      - Older `member_sms_start` row + newer campus row -> `sent`.
      - Tied campus + non-campus rows for same member -> `not_on_file`, ZERO OTP sent.
      - Conflicting `current=True` and `current=False` for same `member_ref` -> `not_on_file`.
      - One `opted_out=True` and one `opted_out=False` for same `member_ref` -> `suppressed`.
      - NULL `as_of` or `mirrored_at` -> `not_on_file`.
      - Case-distinct two current members (`"member-a"` vs `"MEMBER-A"`) -> `not_on_file`.
      - Blank / whitespace-padded `member_ref` -> `not_on_file`.
  * Departed-only / zero-holder controls -> `not_sent_departed` / `not_on_file`.

Fictional data only (concrete dialable `+120155501xx` numbers; synthetic UUIDs).
"""
from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone
import hashlib
import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000002808"
SECRET = "test-session-secret-member-sign-in-r504"
CONTACT_ID = "00000000-0000-4000-8000-00000000c808"

T0 = datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc)
T1 = T0 + timedelta(hours=1)
T2 = T0 + timedelta(hours=2)

PHONE_BASE = "+12015550180"


def _sign_in_id(n: int) -> str:
    return f"00000000-0000-4000-8000-{n:012d}"


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _RecordingAdapter:
    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        outer = self

        class _Open:
            def send(self) -> str:
                outer.sent.append((endpoint, body, client_ref))
                return "SM" + "0" * 32

            def close(self) -> None:
                pass

        return _Open()


class _FakeDB:
    """In-memory transactional fake DB modeling `spine.member_contacts` rows faithfully."""

    def __init__(
        self,
        endpoint: str,
        *,
        holders: list[dict],
        suppressed: bool = False,
    ) -> None:
        self.endpoint = endpoint
        self.holders = holders
        self.suppressed = suppressed
        self.rows: dict[str, dict] = {}
        self.row_order: list[str] = []
        self.holder_queries: list[str] = []

    def add_queued(self, n: int = 1) -> str:
        sid = _sign_in_id(n)
        self.rows[sid] = {
            "sign_in_id": sid,
            "tenant_id": TENANT_ID,
            "kind": "code",
            "channel": "sms",
            "challenge_hash": hashlib.sha256(f"r504-{n}".encode()).digest(),
            "handle_mac": ms.handle_mac(SECRET.encode(), TENANT_ID, self.endpoint),
            "contact_ids": [CONTACT_ID],
            "state": "queued",
            "outcome": None,
            "code_mac": None,
            "stale": False,
        }
        self.row_order.append(sid)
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
            self._result = [(False, False)]
            return
        if "pg_advisory_xact_lock" in sql:
            self._result = [(None,)]
            return
        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s" in sql:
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
            _stale_mins, tenant_id, sid = params
            r = db.rows.get(sid)
            if r is not None and r["tenant_id"] == tenant_id:
                self._result = [
                    (
                        r["state"],
                        r["challenge_hash"],
                        r["handle_mac"],
                        copy.deepcopy(r["contact_ids"]),
                        r["stale"],
                    )
                ]
            return
        if "SELECT DISTINCT c.endpoint FROM spine.member_contacts" in sql:
            _tenant_id, contact_ids = params
            if contact_ids:
                self._result = [(db.endpoint,)]
            return
        if "FROM spine.member_contacts c" in sql and "opted_out" in sql:
            db.holder_queries.append(sql)
            # Project the exact columns requested by the SQL SELECT list so tests
            # faithfully reflect both pre-fix (2 columns) and post-fix (6 columns).
            if "c.source" in sql and "c.member_ref" in sql:
                self._result = [
                    (
                        h["member_ref"],
                        h["opted_out"],
                        h["source"],
                        h["as_of"],
                        h["mirrored_at"],
                        h["current"],
                    )
                    for h in db.holders
                ]
            else:
                self._result = [(h["opted_out"], h["current"]) for h in db.holders]
            return
        if "FROM spine.channel_suppressions" in sql:
            self._result = [(db.suppressed,)]
            return
        if "count(*) FILTER" in sql and "spine.member_sign_ins" in sql:
            _short_mins, _long_mins, tenant_id, mac = params
            counted = sum(
                1
                for r in db.rows.values()
                if r["tenant_id"] == tenant_id
                and r["handle_mac"] == mac
                and (r["state"] == "sending" or r["outcome"] in ("sent", "ambiguous"))
            )
            self._result = [(counted, counted)]
            return
        if "UPDATE spine.member_sign_ins SET state = 'sending'" in sql:
            code_mac, _mins, tenant_id, sid = params
            r = db.rows[sid]
            if r["tenant_id"] == tenant_id and r["state"] == "queued":
                r["state"] = "sending"
                r["code_mac"] = code_mac
                self.rowcount = 1
            return
        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL" in sql:
            outcome, tenant_id, sid, expected_state = params
            r = db.rows[sid]
            if r["tenant_id"] == tenant_id and r["state"] == expected_state:
                r["state"] = "done"
                r["outcome"] = outcome
                r["contact_ids"] = None
                self.rowcount = 1
            return

        raise AssertionError(f"unexpected SQL in fake cursor: {sql}")

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


def _holder(
    member_ref: str = "member-alice",
    *,
    opted_out: bool = False,
    source: object = "sis.contacts",
    as_of: object = T1,
    mirrored_at: object = T1,
    current: bool = True,
) -> dict:
    return {
        "member_ref": member_ref,
        "opted_out": opted_out,
        "source": source,
        "as_of": as_of,
        "mirrored_at": mirrored_at,
        "current": current,
    }


class MemberSignInRuling504UnitTests(unittest.TestCase):
    def setUp(self) -> None:
        env = patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)

    def _run(
        self,
        holders: list[dict],
        *,
        suppressed: bool = False,
        endpoint: str = PHONE_BASE,
    ) -> tuple[dict, list[tuple[str, str, str]], dict, _FakeDB]:
        db = _FakeDB(endpoint, holders=holders, suppressed=suppressed)
        sid = db.add_queued(1)
        adapter = _RecordingAdapter()
        budget = SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock())
        report = ms.lane(db, tenant_id=TENANT_ID, adapter=adapter, budget=budget)
        return report, adapter.sent, db.rows[sid], db

    def test_two_current_members_sharing_number_refused_with_zero_sms(self):
        """#2808 Defect 1: 2+ distinct current members sharing a phone must NEVER receive an OTP."""
        report, sent, row, db = self._run(
            [
                _holder("member-alice", source="sis.contacts", as_of=T0, mirrored_at=T0, current=True),
                _holder("member-bob", source="sis.contacts", as_of=T1, mirrored_at=T1, current=True),
            ]
        )
        self.assertEqual(sent, [])
        self.assertEqual(report, {"not_on_file": 1})
        self.assertEqual((row["state"], row["outcome"], row["contact_ids"]), ("done", "not_on_file", None))
        self.assertTrue(any("c.member_ref" in q and "c.source" in q for q in db.holder_queries))

    def test_three_current_members_and_case_distinct_current_members_refused(self):
        """#2808 Defect 1: 3 current members or case-distinct member_refs (`alice` vs `ALICE`) refuse."""
        for label, holders in (
            (
                "three_current",
                [
                    _holder("member-a", as_of=T0, mirrored_at=T0),
                    _holder("member-b", as_of=T1, mirrored_at=T1),
                    _holder("member-c", as_of=T2, mirrored_at=T2),
                ],
            ),
            (
                "case_distinct_refs",
                [
                    _holder("member-alice", as_of=T0, mirrored_at=T0),
                    _holder("MEMBER-ALICE", as_of=T1, mirrored_at=T1),
                ],
            ),
            (
                "two_current_mixed_sources",
                [
                    _holder("member-alice", source="sis.contacts", as_of=T1, mirrored_at=T1),
                    _holder("member-bob", source="member_sms_start", as_of=T0, mirrored_at=T0),
                ],
            ),
        ):
            with self.subTest(case=label):
                report, sent, row, _db = self._run(holders)
                self.assertEqual(sent, [])
                self.assertEqual(report, {"not_on_file": 1})
                self.assertEqual(row["outcome"], "not_on_file")

    def test_non_campus_sources_and_malformed_sources_refused(self):
        """#2808 Defect 2: `member_sms_start`, self-asserted, blank, NULL, whitespace, and malformed sources refuse."""
        bad_sources = (
            "member_sms_start",
            "MEMBER_SMS_START",
            " member_sms_start ",
            "member_sms_stop",
            "member_sms_stop_all",
            "member.declaration",
            "member_self",
            "member_web",
            "member_sms",
            "self_asserted",
            "self.asserted",
            "sms_start",
            "sms_stop",
            "unknown",
            "manual",
            "",
            "   ",
            None,
            " sis.contacts",
            "sis.contacts ",
            "sis.contacts\n",
            "sis.contacts\u200b",
            "sis.",
            ".contacts",
            "sis..contacts",
            "sis.contacts.",
            "sis.-bad",
            "sis.contacts" + "x" * 60,
        )
        for src in bad_sources:
            with self.subTest(source=repr(src)):
                report, sent, row, _db = self._run([_holder("member-alice", source=src)])
                self.assertEqual(sent, [])
                self.assertEqual(report, {"not_on_file": 1})
                self.assertEqual((row["state"], row["outcome"], row["contact_ids"]), ("done", "not_on_file", None))

    def test_legitimate_campus_sources_send_for_sole_current_member(self):
        """#2808 positive control: institutional campus mirror feeds send cleanly for one current member."""
        for src in (
            "sis.contacts",
            "sis.directory",
            "sis.housing",
            "hr.directory",
            "campus.contacts",
            "registrar.contacts",
            "idp.directory",
        ):
            with self.subTest(source=src):
                report, sent, row, _db = self._run([_holder("member-alice", source=src)])
                self.assertEqual(len(sent), 1)
                self.assertEqual(report, {"sent": 1})
                self.assertEqual((row["state"], row["outcome"], row["contact_ids"]), ("done", "sent", None))
                self.assertIsNotNone(row["code_mac"])

    def test_stopped_sole_current_member_remains_suppressed_not_not_on_file(self):
        """#2808 precedence: a STOPped sole current member (`source='member_sms_stop'`, `opted_out=True`)
        or endpoint suppression MUST still settle as `suppressed` (preserving F16 / H6)."""
        for label, holders, suppressed in (
            (
                "sms_stop_row_and_suppression",
                [_holder("member-alice", opted_out=True, source="member_sms_stop")],
                True,
            ),
            (
                "roster_opt_out_no_suppression",
                [_holder("member-alice", opted_out=True, source="sis.contacts")],
                False,
            ),
            (
                "unmatched_stop_suppression_only",
                [_holder("member-alice", opted_out=False, source="sis.contacts")],
                True,
            ),
            (
                "departed_opted_out_with_newer_current",
                [
                    _holder("member-departed", opted_out=True, source="member_sms_stop", as_of=T0, mirrored_at=T0, current=False),
                    _holder("member-alice", opted_out=False, source="sis.contacts", as_of=T1, mirrored_at=T1, current=True),
                ],
                False,
            ),
        ):
            with self.subTest(case=label):
                report, sent, row, _db = self._run(holders, suppressed=suppressed)
                self.assertEqual(sent, [])
                self.assertEqual(report, {"suppressed": 1})
                self.assertEqual(row["outcome"], "suppressed")

    def test_departed_and_current_sharing_phone_respects_last_gave_ordering(self):
        """#2808 Ruling #504 ('the campus's own records last gave it to her'):
        - Departed older + current newer -> sent (preserves F12).
        - Current older + departed newer -> refused (`not_on_file`), zero SMS.
        - Departed and current tied on `(as_of, mirrored_at)` -> refused (`not_on_file`), zero SMS.
        """
        # Departed older, current newer -> ELIGIBLE
        report, sent, row, _db = self._run(
            [
                _holder("member-departed", source="sis.contacts", as_of=T0, mirrored_at=T0, current=False),
                _holder("member-current", source="sis.contacts", as_of=T1, mirrored_at=T1, current=True),
            ]
        )
        self.assertEqual(len(sent), 1)
        self.assertEqual(report, {"sent": 1})
        self.assertEqual(row["outcome"], "sent")

        # Current older, departed newer -> REFUSED (campus last gave number to departed member)
        report, sent, row, _db = self._run(
            [
                _holder("member-current", source="sis.contacts", as_of=T0, mirrored_at=T0, current=True),
                _holder("member-departed", source="sis.contacts", as_of=T1, mirrored_at=T1, current=False),
            ]
        )
        self.assertEqual(sent, [])
        self.assertEqual(report, {"not_on_file": 1})
        self.assertEqual(row["outcome"], "not_on_file")

        # Exact timestamp tie between departed and current -> fail closed (`not_on_file`)
        report, sent, row, _db = self._run(
            [
                _holder("member-departed", source="sis.contacts", as_of=T1, mirrored_at=T1, current=False),
                _holder("member-current", source="sis.contacts", as_of=T1, mirrored_at=T1, current=True),
            ]
        )
        self.assertEqual(sent, [])
        self.assertEqual(report, {"not_on_file": 1})
        self.assertEqual(row["outcome"], "not_on_file")

    def test_duplicate_rows_same_member_ref_and_malformed_fields(self):
        """#2808 edge cases for duplicate rows of one `member_ref`, NULL timestamps, and malformed refs."""
        # Duplicate campus rows for same single current member -> allowed
        report, sent, _row, _db = self._run(
            [
                _holder("member-alice", source="sis.contacts", as_of=T0, mirrored_at=T0),
                _holder("member-alice", source="sis.directory", as_of=T1, mirrored_at=T1),
            ]
        )
        self.assertEqual((report, len(sent)), ({"sent": 1}, 1))

        # Older member_sms_start + newer sis.contacts for same member -> campus last gave it -> allowed
        report, sent, _row, _db = self._run(
            [
                _holder("member-alice", source="member_sms_start", as_of=T0, mirrored_at=T0),
                _holder("member-alice", source="sis.contacts", as_of=T1, mirrored_at=T1),
            ]
        )
        self.assertEqual((report, len(sent)), ({"sent": 1}, 1))

        # Older sis.contacts + newer member_sms_start for same member -> refused
        report, sent, _row, _db = self._run(
            [
                _holder("member-alice", source="sis.contacts", as_of=T0, mirrored_at=T0),
                _holder("member-alice", source="member_sms_start", as_of=T1, mirrored_at=T1),
            ]
        )
        self.assertEqual((report, sent), ({"not_on_file": 1}, []))

        # Tied sis.contacts + member_sms_start for same member -> fail closed
        report, sent, _row, _db = self._run(
            [
                _holder("member-alice", source="sis.contacts", as_of=T1, mirrored_at=T1),
                _holder("member-alice", source="member_sms_start", as_of=T1, mirrored_at=T1),
            ]
        )
        self.assertEqual((report, sent), ({"not_on_file": 1}, []))

        # Same member_ref with one opted_out=True and one opted_out=False -> suppressed
        report, sent, _row, _db = self._run(
            [
                _holder("member-alice", opted_out=True, source="sis.contacts", as_of=T0, mirrored_at=T0),
                _holder("member-alice", opted_out=False, source="sis.contacts", as_of=T1, mirrored_at=T1),
            ]
        )
        self.assertEqual((report, sent), ({"suppressed": 1}, []))

        # Same member_ref conflicting current=True / current=False -> fail closed
        report, sent, _row, _db = self._run(
            [
                _holder("member-alice", source="sis.contacts", as_of=T0, mirrored_at=T0, current=False),
                _holder("member-alice", source="sis.contacts", as_of=T1, mirrored_at=T1, current=True),
            ]
        )
        self.assertEqual((report, sent), ({"not_on_file": 1}, []))

        # NULL timestamps or malformed member_ref -> fail closed
        for label, bad_holders in (
            ("null_as_of", [_holder("member-alice", as_of=None)]),
            ("null_mirrored_at", [_holder("member-alice", mirrored_at=None)]),
            ("blank_member_ref", [_holder("   ")]),
            ("padded_member_ref", [_holder(" member-alice ")]),
            ("null_member_ref", [_holder(None)]),  # type: ignore[arg-type]
        ):
            with self.subTest(case=label):
                report, sent, _row, _db = self._run(bad_holders)
                self.assertEqual((report, sent), ({"not_on_file": 1}, []))

    def test_departed_only_and_zero_holders_controls(self):
        """Controls: zero holders -> `not_on_file`; departed-only -> `not_sent_departed`."""
        report, sent, _row, _db = self._run([])
        self.assertEqual((report, sent), ({"not_on_file": 1}, []))

        report, sent, _row, _db = self._run(
            [_holder("member-departed", source="sis.contacts", current=False)]
        )
        self.assertEqual((report, sent), ({"not_sent_departed": 1}, []))


if __name__ == "__main__":
    unittest.main()
