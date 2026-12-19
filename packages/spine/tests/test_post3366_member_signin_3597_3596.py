"""Post-#3366 red-first zero-DB unit tests for `packages/spine/member_sign_in.py`
(`#3597` [P0] and `#3596` [P1]).

Classified ``--no-database`` by ``road/suite.py`` (pure in-memory doubles, zero
database imports or connections). All fixtures use synthetic UUIDs, fictional
``@example.edu`` addresses, and concrete dialable fictional numbers
(``+12015550171``..``+12015550179``).

Kill table:
  - #3597 [P0] Defect 1 (secret rotation K1 -> K2): queued K1 rows are refused
    and settled (`done/not_on_file`, `contact_ids=None`, `code_mac=None`),
    never bypassing `CAP_SHORT=3` / `CAP_LONG=5`, never splitting advisory
    locks across disjoint MACs, and never minting split-key `code_mac` rows.
  - #3597 [P0] Defect 2 (`SplitEndpointStr` & non-exact `challenge_hash`):
    `request()` and `handle_mac()` refuse `str` subclasses whose `.encode()`
    emits distinct bytes while their C buffer matches the victim's phone, and
    `request()` refuses non-exact or non-32-byte `challenge_hash`.
  - #3597 [P0] Defect 3 (missing `c.channel = 'sms'`): `_check()` filters
    `contact_ids` lookup strictly with `AND c.channel = 'sms'`, refusing email
    contacts and never letting a mixed email row poison SMS resolution.
  - #3596 [P1] (pre-lock `now()` freeze across blocking `pg_advisory_xact_lock`):
    `_ROW` selects `s.requested_at`, `_check()` reads `SELECT clock_timestamp()`
    strictly AFTER `pg_advisory_xact_lock`, and evaluates staleness, membership
    `valid_from`/`valid_to`, `CAP_SHORT`/`CAP_LONG` windows, `sent_at`, and
    `expires_at` against that post-lock instant (`_settle` also uses
    `clock_timestamp()`).
  - Defensive hardening: forged `object.__new__(uuid.UUID)` `.int` bounds,
    metaclass `__eq__` spoofs, forged `int.__new__(TransactionStatus, ...)` via
    identity-only matching (zero `.name` / `{val!r}`), single-read `conn.info` /
    `autocommit` / `transaction_status` (no TOCTOU), exact `False` checks on
    `closed`/`broken`, `callable(conn.cursor)`/`callable(conn.transaction)`,
    single-read `utcoffset()` catching `Exception`, NUL/surrogate hygiene,
    zero raw-value reflection / `HostileRepr` safety, and offline-stub /
    `MagicMock` compatibility.
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
from datetime import datetime, timedelta, timezone, tzinfo
import hashlib
import hmac
import os
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402

T1 = "00000000-0000-4000-8000-000000003597"
T2 = "00000000-0000-4000-8000-000000003596"
SIGN_IN_ID = "11111111-1111-4111-8111-111111113597"
SMS_CONTACT_ID = "22222222-2222-4222-8222-222222223597"
EMAIL_CONTACT_ID = "33333333-3333-4333-8333-333333333597"

SECRET_K1 = "fictional-post3366-session-secret-k1"
SECRET_K2 = "fictional-post3366-session-secret-k2"
PHONE_1 = "+12015550171"
PHONE_2 = "+12015550172"
EMAIL_1 = "member-3597@example.edu"
CHALLENGE_1 = hashlib.sha256(b"fictional-challenge-3597-1").digest()
BASE_TS = datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)


class _SplitEndpointStr(str):
    """#3597 adversary: C-level string value is the victim's real SMS endpoint
    (bound into SQL `contact_ids`), while `.encode()` returns distinct attacker
    bytes so `handle_mac` produces unique digests that bypass dedup & caps."""

    def __new__(cls, victim_endpoint: str, salt: bytes):
        obj = super().__new__(cls, victim_endpoint)
        obj._salt = salt
        return obj

    def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
        return super().encode(encoding, errors) + self._salt


class _EvilBytesSub(bytes):
    pass


class _EvilIntSub(int):
    pass


class _EvilListSub(list):
    pass


class _EvilTupleSub(tuple):
    pass


class _EvilDatetimeSub(datetime):
    pass


class _EvilTimedeltaSub(timedelta):
    pass


class _SpoofTypeMeta(type):
    """Adversarial metaclass overriding `__eq__` to spoof `str`/`UUID`."""

    def __eq__(cls, other: object) -> bool:
        if other in (str, uuid.UUID, bytes, int, bool, datetime, list, tuple):
            return True
        return super().__eq__(other)

    __hash__ = type.__hash__


class _SpoofedValue(metaclass=_SpoofTypeMeta):
    def __repr__(self) -> str:
        raise AssertionError("must never call __repr__ on hostile spoofed value")

    def __str__(self) -> str:
        raise AssertionError("must never call __str__ on hostile spoofed value")


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class _CountingFlipTz(tzinfo):
    """Tracks `utcoffset()` call count and flips offset on any second read."""

    def __init__(self) -> None:
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(hours=0)
        return timedelta(hours=5)

    def tzname(self, dt):
        return "FLIP"

    def dst(self, dt):
        return timedelta(0)


class _BadTz(tzinfo):
    def __init__(self, *, mode: str) -> None:
        self._mode = mode

    def utcoffset(self, dt):
        if self._mode == "raise":
            raise RuntimeError("hostile utcoffset boom")
        if self._mode == "none":
            return None
        if self._mode == "int":
            return 0
        if self._mode == "sub":
            return _EvilTimedeltaSub(0)
        if self._mode == "out_of_range":
            return timedelta(hours=24)
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"

    def dst(self, dt):
        return timedelta(0)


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


class _FaithfulMemberSignInDB:
    """In-memory PostgreSQL-faithful double for `member_sign_in` testing.

    Faithfully distinguishes transaction-start `now()` from post-lock
    `clock_timestamp()`, tracks `spine.member_contacts.channel`, evaluates
    `spine.memberships` `valid_from`/`valid_to` against the exact SQL timestamp
    parameter (or tx-start `now()` when SQL uses `now()`), enforces 0151 unique
    queued dedup `(tenant_id, challenge_hash, handle_mac)`, and records every
    advisory lock key and SQL statement in order.
    """

    def __init__(
        self,
        *,
        tenant_id: str = T1,
        tx_start: datetime = BASE_TS,
        lock_wait: timedelta = timedelta(0),
        frozen: tuple[bool, bool] = (False, False),
        suppressed: bool = False,
    ) -> None:
        self.tenant_id = tenant_id
        self.autocommit = False
        self.closed = False
        self.broken = False
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.tx_start = tx_start
        self.clock_now = tx_start
        self.lock_wait = lock_wait
        self.frozen = frozen
        self.suppressed = suppressed
        self.contacts: dict[str, dict] = {}
        self.memberships: list[dict] = []
        self.rows: dict[str, dict] = {}
        self.row_order: list[str] = []
        self.locks_acquired: list[tuple[str, str]] = []
        self.executed: list[tuple[str, object]] = []
        self._seq = 0
        self._tx_depth = 0
        self._current_tx_start = tx_start

    def add_contact(
        self,
        contact_id: str,
        *,
        member_ref: str = "member-alice",
        channel: str = "sms",
        endpoint: str = PHONE_1,
        source: str = "sis.contacts",
        as_of: datetime = BASE_TS - timedelta(hours=2),
        mirrored_at: datetime = BASE_TS - timedelta(hours=2),
        opted_out: bool = False,
        superseded: bool = False,
    ) -> None:
        self.contacts[contact_id] = {
            "contact_id": contact_id,
            "tenant_id": self.tenant_id,
            "member_ref": member_ref,
            "channel": channel,
            "endpoint": endpoint,
            "source": source,
            "as_of": as_of,
            "mirrored_at": mirrored_at,
            "opted_out": opted_out,
            "superseded": superseded,
        }

    def add_membership(
        self,
        member_ref: str = "member-alice",
        *,
        valid_from: datetime = BASE_TS - timedelta(days=30),
        valid_to: datetime | None = None,
        superseded: bool = False,
    ) -> None:
        self.memberships.append({
            "tenant_id": self.tenant_id,
            "member_ref": member_ref,
            "valid_from": valid_from,
            "valid_to": valid_to,
            "superseded": superseded,
        })

    def add_raw_row(
        self,
        *,
        challenge_hash: bytes,
        handle_mac: bytes,
        contact_ids: list[str] | None,
        requested_at: datetime | None = None,
        state: str = "queued",
        outcome: str | None = None,
        code_mac: bytes | None = None,
        sent_at: datetime | None = None,
        expires_at: datetime | None = None,
    ) -> str:
        self._seq += 1
        sid = f"00000000-0000-4000-8000-{self._seq:012d}"
        self.rows[sid] = {
            "sign_in_id": sid,
            "tenant_id": self.tenant_id,
            "kind": "code",
            "channel": "sms",
            "challenge_hash": challenge_hash,
            "handle_mac": handle_mac,
            "contact_ids": list(contact_ids) if contact_ids is not None else None,
            "requested_at": requested_at if requested_at is not None else self.clock_now,
            "state": state,
            "outcome": outcome,
            "code_mac": code_mac,
            "sent_at": sent_at,
            "expires_at": expires_at,
        }
        self.row_order.append(sid)
        return sid

    @contextmanager
    def transaction(self):
        snap = copy.deepcopy(self.rows)
        is_outer = self._tx_depth == 0 and self.info.transaction_status == TransactionStatus.IDLE
        prev_status = self.info.transaction_status
        self._tx_depth += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        if is_outer:
            self._current_tx_start = self.tx_start
        try:
            yield
        except BaseException:
            self.rows = snap
            self._tx_depth -= 1
            self.info.transaction_status = TransactionStatus.IDLE if is_outer else prev_status
            raise
        else:
            self._tx_depth -= 1
            self.info.transaction_status = TransactionStatus.IDLE if is_outer else prev_status

    def cursor(self):
        return _FaithfulCursor(self)


class _FaithfulCursor:
    def __init__(self, db: _FaithfulMemberSignInDB) -> None:
        self._db = db
        self.connection = db
        self.closed = False
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None) -> None:
        q = " ".join(sql.split())
        db = self._db
        db.executed.append((q, params))
        self._rows = []
        self.rowcount = 0

        if q.startswith("SET TRANSACTION "):
            return
        if q == "SELECT spine.current_tenant()":
            self._rows = [(db.tenant_id,)]
            return
        if q.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
            return
        if "global_send_freeze" in q:
            self._rows = [db.frozen]
            return
        if q == "SELECT clock_timestamp()":
            self._rows = [(db.clock_now,)]
            return
        if "pg_advisory_xact_lock" in q:
            tid, mac_hex = params
            db.locks_acquired.append((tid, mac_hex))
            # Simulate blocking wait on the advisory lock advancing wall clock
            # while transaction-start `now()` stays frozen at `_current_tx_start`.
            if db.lock_wait:
                db.clock_now = db._current_tx_start + db.lock_wait
            self._rows = [(None,)]
            return
        if q.startswith("INSERT INTO spine.member_sign_ins"):
            t = params["t"]
            c = bytes(params["c"])
            h = bytes(params["h"])
            e = str(params["e"])
            # Enforce unique index `member_sign_ins_one_queued`
            for r in db.rows.values():
                if (
                    r["tenant_id"] == t
                    and r["state"] == "queued"
                    and r["challenge_hash"] == c
                    and r["handle_mac"] == h
                ):
                    return
            cids = sorted(
                cid for cid, row in db.contacts.items()
                if row["tenant_id"] == t
                and row["channel"] == "sms"
                and row["endpoint"] == e
                and not row["superseded"]
            )
            req_ts = db.clock_now if "clock_timestamp()" in q else db._current_tx_start
            db.add_raw_row(
                challenge_hash=c,
                handle_mac=h,
                contact_ids=cids,
                requested_at=req_ts,
            )
            self.rowcount = 1
            return
        if "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s" in q:
            outcome = params["o"]
            t = params["t"]
            mins = params["m"]
            ref_ts = db.clock_now if "clock_timestamp()" in q else db._current_tx_start
            count = 0
            for r in db.rows.values():
                if r["tenant_id"] != t or r["state"] != "queued":
                    continue
                if "requested_at <" in q:
                    if not (r["requested_at"] < ref_ts - timedelta(minutes=mins)):
                        continue
                elif "cardinality(s.contact_ids) = 0" in q:
                    if r["contact_ids"]:
                        continue
                r["state"] = "done"
                r["outcome"] = outcome
                r["contact_ids"] = None
                count += 1
            self.rowcount = count
            return
        if q.startswith("SELECT s.sign_in_id::text FROM spine.member_sign_ins"):
            t, tried = params
            for sid in db.row_order:
                r = db.rows[sid]
                if r["tenant_id"] == t and r["state"] == "queued" and sid not in tried:
                    self._rows = [(sid,)]
                    return
            return
        if q.startswith("SELECT s.state, s.challenge_hash, s.handle_mac, s.contact_ids"):
            if "make_interval" in q:
                mins, t, sid = params
                r = db.rows.get(sid)
                if r is not None and r["tenant_id"] == t:
                    stale = r["requested_at"] < db._current_tx_start - timedelta(minutes=mins)
                    self._rows = [(r["state"], r["challenge_hash"], r["handle_mac"],
                                   copy.deepcopy(r["contact_ids"]), stale)]
            else:
                t, sid = params
                r = db.rows.get(sid)
                if r is not None and r["tenant_id"] == t:
                    self._rows = [(r["state"], r["challenge_hash"], r["handle_mac"],
                                   copy.deepcopy(r["contact_ids"]), r["requested_at"])]
            return
        if q.startswith("SELECT DISTINCT c.endpoint FROM spine.member_contacts"):
            t, cids = params
            filter_sms = "c.channel = 'sms'" in q
            eps = sorted({
                row["endpoint"]
                for cid in cids
                if (row := db.contacts.get(cid)) is not None
                and row["tenant_id"] == t
                and (not filter_sms or row["channel"] == "sms")
            })
            self._rows = [(ep,) for ep in eps]
            return
        if "FROM spine.member_contacts c" in q and "opted_out" in q:
            if len(params) == 5:
                t_m, at_from, at_to, t_c, ep = params
            else:
                t_m, t_c, ep = params
                at_from = db._current_tx_start
                at_to = db._current_tx_start
            out = []
            for row in db.contacts.values():
                if row["tenant_id"] != t_c or row["channel"] != "sms" or row["endpoint"] != ep:
                    continue
                is_current = any(
                    m["tenant_id"] == t_m
                    and m["member_ref"] == row["member_ref"]
                    and not m["superseded"]
                    and m["valid_from"] <= at_from
                    and (m["valid_to"] is None or m["valid_to"] > at_to)
                    for m in db.memberships
                )
                out.append((
                    row["member_ref"],
                    row["opted_out"],
                    row["source"],
                    row["as_of"],
                    row["mirrored_at"],
                    is_current,
                    not row["superseded"],
                ))
            self._rows = out
            return
        if "FROM spine.channel_suppressions" in q:
            self._rows = [(db.suppressed,)]
            return
        if "count(*) FILTER" in q and "spine.member_sign_ins" in q:
            if len(params) == 6:
                at_s, s_mins, at_l, l_mins, t, mac = params
            else:
                s_mins, l_mins, t, mac = params
                at_s = db._current_tx_start
                at_l = db._current_tx_start
            short_n = 0
            long_n = 0
            for r in db.rows.values():
                if (
                    r["tenant_id"] == t
                    and r["handle_mac"] == bytes(mac)
                    and (r["state"] == "sending" or r["outcome"] in ("sent", "ambiguous"))
                    and r["sent_at"] is not None
                ):
                    if r["sent_at"] > at_s - timedelta(minutes=s_mins):
                        short_n += 1
                    if r["sent_at"] > at_l - timedelta(minutes=l_mins):
                        long_n += 1
            self._rows = [(short_n, long_n)]
            return
        if q.startswith("UPDATE spine.member_sign_ins SET state = 'sending'"):
            if len(params) == 6:
                cmac, sent_ts, exp_base, mins, t, sid = params
                exp_ts = exp_base + timedelta(minutes=mins)
            else:
                cmac, mins, t, sid = params
                sent_ts = db._current_tx_start
                exp_ts = db._current_tx_start + timedelta(minutes=mins)
            r = db.rows[sid]
            if r["tenant_id"] == t and r["state"] == "queued":
                r["state"] = "sending"
                r["code_mac"] = bytes(cmac)
                r["sent_at"] = sent_ts
                r["expires_at"] = exp_ts
                self.rowcount = 1
            return
        if q.startswith("UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL"):
            outcome, t, sid, expected_state = params
            r = db.rows[sid]
            if r["tenant_id"] == t and r["state"] == expected_state:
                r["state"] = "done"
                r["outcome"] = outcome
                r["contact_ids"] = None
                self.rowcount = 1
            return
        raise AssertionError(f"Unexpected SQL in _FaithfulCursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


def _forged_uuid(raw_int: object, *, unset: bool = False) -> uuid.UUID:
    obj = object.__new__(uuid.UUID)
    if not unset:
        object.__setattr__(obj, "int", raw_int)
    return obj


class Post3366MemberSignIn3597Tests(unittest.TestCase):
    """#3597 [P0]: secret rotation K1->K2 cap/lock/split-key, SplitEndpointStr,
    exact challenge_hash, and `c.channel = 'sms'` filter."""

    def _setup_db(self) -> _FaithfulMemberSignInDB:
        db = _FaithfulMemberSignInDB()
        db.add_contact(SMS_CONTACT_ID, member_ref="member-alice", channel="sms", endpoint=PHONE_1)
        db.add_membership("member-alice")
        return db

    def test_3597_secret_rotation_k1_to_k2_blocks_k1_rows_enforces_caps_and_zero_split_key_macs(self):
        db = self._setup_db()
        k1_bytes = SECRET_K1.encode("utf-8")
        k2_bytes = SECRET_K2.encode("utf-8")
        k1_mac = ms.handle_mac(k1_bytes, T1, PHONE_1)
        k2_mac = ms.handle_mac(k2_bytes, T1, PHONE_1)

        # Queue 3 requests under K1
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            for i in range(3):
                ms.request(
                    db,
                    tenant_id=T1,
                    challenge_hash=hashlib.sha256(f"k1-{i}".encode()).digest(),
                    endpoint=PHONE_1,
                )

        # Rotate to K2 and queue 4 more requests for the same phone
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            for i in range(4):
                ms.request(
                    db,
                    tenant_id=T1,
                    challenge_hash=hashlib.sha256(f"k2-{i}".encode()).digest(),
                    endpoint=PHONE_1,
                )

            adapter = _RecordingAdapter()
            report = ms.lane(
                db,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )

        # Strict CAP_SHORT=3 enforcement: ZERO K1 sends, 3 K2 sends, 1 K2 throttled
        self.assertEqual(len(adapter.sent), 3, f"sent={len(adapter.sent)} report={report}")
        self.assertEqual(report.get("sent"), 3)
        self.assertEqual(report.get("throttled"), 1)
        self.assertEqual(report.get("not_on_file"), 3)

        # Every K1 row settled done/not_on_file with contact_ids scrubbed and ZERO split-key code_mac!
        k1_rows = [r for r in db.rows.values() if r["handle_mac"] == k1_mac]
        self.assertEqual(len(k1_rows), 3)
        for r in k1_rows:
            self.assertEqual(r["state"], "done")
            self.assertEqual(r["outcome"], "not_on_file")
            self.assertIsNone(r["contact_ids"])
            self.assertIsNone(r["code_mac"])

        # Advisory lock was NEVER acquired on the rotated-out K1 MAC
        self.assertTrue(db.locks_acquired)
        self.assertEqual({hex_key for _, hex_key in db.locks_acquired}, {k2_mac.hex()})

    def test_3597_mismatched_handle_mac_row_refused_without_lock_or_send(self):
        db = self._setup_db()
        forged_mac = hashlib.sha256(b"attacker-forged-handle-mac").digest()
        sid = db.add_raw_row(
            challenge_hash=CHALLENGE_1,
            handle_mac=forged_mac,
            contact_ids=[SMS_CONTACT_ID],
            requested_at=BASE_TS,
        )
        adapter = _RecordingAdapter()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            report = ms.lane(
                db,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(adapter.sent, [])
        self.assertEqual(report, {"not_on_file": 1})
        self.assertEqual(db.rows[sid]["state"], "done")
        self.assertEqual(db.rows[sid]["outcome"], "not_on_file")
        self.assertIsNone(db.rows[sid]["contact_ids"])
        self.assertIsNone(db.rows[sid]["code_mac"])
        self.assertEqual(db.locks_acquired, [])

    def test_3597_split_endpoint_str_and_non_exact_challenge_hash_refused(self):
        db = self._setup_db()
        split = _SplitEndpointStr(PHONE_1, b"-salt-1")
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            with self.assertRaises(ValueError):
                ms.request(db, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=split)
            self.assertEqual(db.rows, {})

            with self.assertRaises(ValueError):
                ms.handle_mac(SECRET_K1.encode("utf-8"), T1, split)

            for bad_ch in (
                bytearray(CHALLENGE_1),
                memoryview(CHALLENGE_1),
                _EvilBytesSub(CHALLENGE_1),
                CHALLENGE_1[:31],
                CHALLENGE_1 + b"\x00",
                "x" * 32,
                None,
            ):
                with self.subTest(bad_challenge=type(bad_ch).__name__):
                    with self.assertRaises(ValueError):
                        ms.request(db, tenant_id=T1, challenge_hash=bad_ch, endpoint=PHONE_1)
            self.assertEqual(db.rows, {})

    def test_3597_contact_ids_lookup_enforces_channel_sms_filter(self):
        # 1) A row whose contact_ids points only to an `email` contact row (even if
        #    the endpoint text happens to match PHONE_1) MUST be filtered out by
        #    `AND c.channel = 'sms'` and settled `not_on_file` with zero SMS sent.
        db_email_only = _FaithfulMemberSignInDB()
        db_email_only.add_contact(
            EMAIL_CONTACT_ID,
            member_ref="member-alice",
            channel="email",
            endpoint=PHONE_1,
        )
        db_email_only.add_contact(
            SMS_CONTACT_ID,
            member_ref="member-alice",
            channel="sms",
            endpoint=PHONE_1,
        )
        db_email_only.add_membership("member-alice")
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        sid = db_email_only.add_raw_row(
            challenge_hash=CHALLENGE_1,
            handle_mac=mac,
            contact_ids=[EMAIL_CONTACT_ID],
            requested_at=BASE_TS,
        )
        adapter = _RecordingAdapter()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            report = ms.lane(
                db_email_only,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(adapter.sent, [])
        self.assertEqual(report, {"not_on_file": 1})
        self.assertEqual(db_email_only.rows[sid]["outcome"], "not_on_file")
        ep_sqls = [
            q for q, _ in db_email_only.executed
            if q.startswith("SELECT DISTINCT c.endpoint FROM spine.member_contacts")
        ]
        self.assertTrue(ep_sqls)
        for q in ep_sqls:
            self.assertIn("c.channel = 'sms'", q)

        # 2) Mixed [SMS_CONTACT_ID, EMAIL_CONTACT_ID] where email contact holds an
        #    email address: `c.channel = 'sms'` isolates the single SMS endpoint cleanly.
        db_mixed = _FaithfulMemberSignInDB()
        db_mixed.add_contact(
            SMS_CONTACT_ID, member_ref="member-alice", channel="sms", endpoint=PHONE_1
        )
        db_mixed.add_contact(
            EMAIL_CONTACT_ID, member_ref="member-alice", channel="email", endpoint=EMAIL_1
        )
        db_mixed.add_membership("member-alice")
        db_mixed.add_raw_row(
            challenge_hash=CHALLENGE_1,
            handle_mac=mac,
            contact_ids=[SMS_CONTACT_ID, EMAIL_CONTACT_ID],
            requested_at=BASE_TS,
        )
        adapter2 = _RecordingAdapter()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            report2 = ms.lane(
                db_mixed,
                tenant_id=T1,
                adapter=adapter2,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(report2, {"sent": 1})
        self.assertEqual(len(adapter2.sent), 1)
        self.assertEqual(adapter2.sent[0][0], PHONE_1)


class Post3366MemberSignIn3596ClockTests(unittest.TestCase):
    """#3596 [P1]: post-lock `SELECT clock_timestamp()` (D2 rule) across blocking
    `pg_advisory_xact_lock` for staleness, membership validity, rate-cap windows,
    `sent_at`, and `expires_at`."""

    def test_3596_lock_wait_past_stale_minutes_settles_stale_with_zero_sms(self):
        # Transaction starts at BASE_TS + 5m; request was queued at BASE_TS (5m old,
        # NOT stale under pre-lock `now()`). Waiting on `pg_advisory_xact_lock`
        # advances `clock_timestamp()` by 11m -> BASE_TS + 16m (> STALE_MINUTES=10).
        db = _FaithfulMemberSignInDB(
            tx_start=BASE_TS + timedelta(minutes=5),
            lock_wait=timedelta(minutes=11),
        )
        db.add_contact(SMS_CONTACT_ID, member_ref="member-alice", endpoint=PHONE_1)
        db.add_membership("member-alice")
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        sid = db.add_raw_row(
            challenge_hash=CHALLENGE_1,
            handle_mac=mac,
            contact_ids=[SMS_CONTACT_ID],
            requested_at=BASE_TS,
        )
        adapter = _RecordingAdapter()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            report = ms.lane(
                db,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(adapter.sent, [])
        self.assertEqual(report, {"stale": 1})
        self.assertEqual(db.rows[sid]["state"], "done")
        self.assertEqual(db.rows[sid]["outcome"], "stale")
        self.assertIsNone(db.rows[sid]["contact_ids"])
        self.assertIsNone(db.rows[sid]["code_mac"])

        # Verify `SELECT clock_timestamp()` ran strictly AFTER `pg_advisory_xact_lock`
        sqls = [q for q, _ in db.executed]
        lock_idx = next(i for i, q in enumerate(sqls) if "pg_advisory_xact_lock" in q)
        clock_idx = next(i for i, q in enumerate(sqls) if q == "SELECT clock_timestamp()")
        self.assertGreater(clock_idx, lock_idx)

    def test_3596_lock_wait_past_membership_valid_to_settles_departed_with_zero_sms(self):
        # tx_start = BASE_TS + 5m, lock_wait = 11m -> post-lock at = BASE_TS + 16m.
        # Request queued at BASE_TS + 14m (only 2m old at post-lock `at` -> NOT stale).
        # Membership `valid_to = BASE_TS + 10m` (LIVE at pre-lock `now()`, EXPIRED
        # 6 minutes ago at post-lock `clock_timestamp()`!).
        db = _FaithfulMemberSignInDB(
            tx_start=BASE_TS + timedelta(minutes=5),
            lock_wait=timedelta(minutes=11),
        )
        db.add_contact(SMS_CONTACT_ID, member_ref="member-alice", endpoint=PHONE_1)
        db.add_membership(
            "member-alice",
            valid_from=BASE_TS - timedelta(days=30),
            valid_to=BASE_TS + timedelta(minutes=10),
        )
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        sid = db.add_raw_row(
            challenge_hash=CHALLENGE_1,
            handle_mac=mac,
            contact_ids=[SMS_CONTACT_ID],
            requested_at=BASE_TS + timedelta(minutes=14),
        )
        adapter = _RecordingAdapter()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            report = ms.lane(
                db,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(adapter.sent, [])
        self.assertEqual(report, {"not_sent_departed": 1})
        self.assertEqual(db.rows[sid]["state"], "done")
        self.assertEqual(db.rows[sid]["outcome"], "not_sent_departed")
        self.assertIsNone(db.rows[sid]["code_mac"])

    def test_3596_post_lock_clock_stamps_unexpired_sent_at_expires_at_and_evaluates_cap_windows(self):
        # tx_start = BASE_TS, lock_wait = 11m -> post-lock at = BASE_TS + 11m.
        # Request queued at BASE_TS + 5m (6m old at post-lock `at` -> fresh).
        # 3 prior sends occurred at BASE_TS - 10m (inside 15m CAP_SHORT window at
        # pre-lock `now()=BASE_TS`, OUTSIDE 15m window at post-lock `at=BASE_TS+11m`
        # since 21m > 15m, and 3 < CAP_LONG=5!).
        db = _FaithfulMemberSignInDB(
            tx_start=BASE_TS,
            lock_wait=timedelta(minutes=11),
        )
        db.add_contact(SMS_CONTACT_ID, member_ref="member-alice", endpoint=PHONE_1)
        db.add_membership("member-alice")
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        prior_sent_at = BASE_TS - timedelta(minutes=10)
        for i in range(3):
            db.add_raw_row(
                challenge_hash=hashlib.sha256(f"prior-{i}".encode()).digest(),
                handle_mac=mac,
                contact_ids=None,
                requested_at=prior_sent_at - timedelta(seconds=10),
                state="done",
                outcome="sent",
                code_mac=hashlib.sha256(f"cmac-{i}".encode()).digest(),
                sent_at=prior_sent_at,
                expires_at=prior_sent_at + timedelta(minutes=10),
            )
        sid = db.add_raw_row(
            challenge_hash=CHALLENGE_1,
            handle_mac=mac,
            contact_ids=[SMS_CONTACT_ID],
            requested_at=BASE_TS + timedelta(minutes=5),
        )
        adapter = _RecordingAdapter()
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            report = ms.lane(
                db,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(report, {"sent": 1})
        self.assertEqual(len(adapter.sent), 1)
        post_lock_at = BASE_TS + timedelta(minutes=11)
        self.assertEqual(db.rows[sid]["sent_at"], post_lock_at)
        self.assertEqual(db.rows[sid]["expires_at"], post_lock_at + timedelta(minutes=ms.CODE_MINUTES))
        self.assertGreater(db.rows[sid]["expires_at"], db.clock_now)

        # Ensure zero pre-lock `now()` remains in `_ROW`, `_check` queries, or `_one` UPDATE
        for q, _ in db.executed:
            if (
                "FROM spine.member_contacts c" in q
                or "count(*) FILTER" in q
                or "SET state = 'sending'" in q
                or q.startswith("SELECT s.state, s.challenge_hash")
            ):
                self.assertNotIn("now()", q, f"pre-lock now() still used in SQL: {q}")


class Post3366MemberSignInDefensiveHardeningTests(unittest.TestCase):
    """Defensive hardening witnesses: forged UUIDs, forged TransactionStatus,
    single-read connection health, exact closed/broken, callable checks,
    single-read utcoffset(), HostileRepr / zero reflection, and NUL/surrogate hygiene."""

    def setUp(self) -> None:
        self._env = mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1})
        self._env.start()
        self.addCleanup(self._env.stop)

    def test_forged_uuid_metaclass_spoof_and_hostile_repr_rejected_without_reflection(self):
        secret_like = "PII-555-0199-SECRET-TOKEN-NOT-UUID"
        bad_uuids = (
            ("forged_unset_int", _forged_uuid(None, unset=True)),
            ("forged_neg_int", _forged_uuid(-1)),
            ("forged_overflow_int", _forged_uuid(1 << 128)),
            ("forged_bool_int", _forged_uuid(True)),
            ("forged_int_subclass", _forged_uuid(_EvilIntSub(1))),
            ("forged_str_int", _forged_uuid("1234")),
            ("metaclass_spoof", _SpoofedValue()),
            ("hostile_repr", _HostileRepr()),
            ("secret_string", secret_like),
            ("nul_in_uuid", f"{T1[:35]}\x00"),
            ("surrogate_in_uuid", f"{T1[:35]}\ud800"),
        )
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        valid_row = ("queued", CHALLENGE_1, mac, [SMS_CONTACT_ID], BASE_TS)
        for label, bad in bad_uuids:
            with self.subTest(uuid_case=label):
                with self.assertRaises(ValueError) as ctx_hm:
                    ms.handle_mac(SECRET_K1.encode("utf-8"), bad, PHONE_1)
                self.assertNotIn(secret_like, str(ctx_hm.exception))

                with self.assertRaises(ValueError) as ctx_cm:
                    ms.code_mac(SECRET_K1.encode("utf-8"), bad, CHALLENGE_1, "12345678")
                self.assertNotIn(secret_like, str(ctx_cm.exception))

                db = _FaithfulMemberSignInDB()
                for entry_name, fn in (
                    ("request", lambda: ms.request(db, tenant_id=bad, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)),
                    ("lane", lambda: ms.lane(db, tenant_id=bad, adapter=_RecordingAdapter(),
                                             budget=SendBudget(5.0, clock=_VirtualClock()))),
                    ("_one", lambda: ms._one(db, bad, SECRET_K1.encode("utf-8"), _RecordingAdapter(), [], [])),
                    ("_check", lambda: ms._check(db.cursor(), bad, valid_row)),
                    ("_settle", lambda: ms._settle(db.cursor(), bad, "stale", "")),
                    ("_done", lambda: ms._done(db.cursor(), bad, SIGN_IN_ID, "stale")),
                ):
                    with self.subTest(entry=entry_name):
                        with self.assertRaises(ValueError) as ctx:
                            fn()
                        self.assertNotIn(secret_like, str(ctx.exception))
                self.assertEqual(db.executed, [])

    def test_forged_transaction_status_identity_only_never_calls_name_or_repr(self):
        forged_statuses = (
            ("forged_idle_0", int.__new__(TransactionStatus, 0)),
            ("forged_intrans_2", int.__new__(TransactionStatus, 2)),
            ("forged_unmapped_99", int.__new__(TransactionStatus, 99)),
            ("raw_int_0", 0),
            ("raw_int_3", 3),
            ("raw_bool_false", False),
            ("raw_str_idle", "IDLE"),
            ("hostile_repr", _HostileRepr()),
        )
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        valid_row = ("queued", CHALLENGE_1, mac, [SMS_CONTACT_ID], BASE_TS)
        for label, bad_status in forged_statuses:
            with self.subTest(status=label):
                db = _FaithfulMemberSignInDB()
                db.info = SimpleNamespace(transaction_status=bad_status)
                for fn in (
                    lambda: ms.request(db, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1),
                    lambda: ms.lane(db, tenant_id=T1, adapter=_RecordingAdapter(),
                                    budget=SendBudget(5.0, clock=_VirtualClock())),
                    lambda: ms._one(db, T1, SECRET_K1.encode("utf-8"), _RecordingAdapter(), [], []),
                    lambda: ms._check(db.cursor(), T1, valid_row),
                    lambda: ms._settle(db.cursor(), T1, "stale", ""),
                    lambda: ms._done(db.cursor(), T1, SIGN_IN_ID, "stale"),
                ):
                    with self.assertRaises(RuntimeError):
                        fn()
                self.assertEqual(db.executed, [])

    def test_conn_single_read_no_toctou_and_exact_closed_broken_and_callable_guards(self):
        # 1) Single-read TOCTOU: flipping conn.closed / broken / autocommit / info / tx_status
        class _FlippingConn:
            def __init__(self) -> None:
                self.reads = {"closed": 0, "broken": 0, "autocommit": 0, "info": 0, "tx": 0}
                self.executed: list[str] = []

            @property
            def closed(self):
                self.reads["closed"] += 1
                return False if self.reads["closed"] == 1 else True

            @property
            def broken(self):
                self.reads["broken"] += 1
                return False if self.reads["broken"] == 1 else True

            @property
            def autocommit(self):
                self.reads["autocommit"] += 1
                return False if self.reads["autocommit"] == 1 else True

            @property
            def info(self):
                self.reads["info"] += 1
                outer = self
                if self.reads["info"] > 1:
                    return SimpleNamespace(transaction_status=TransactionStatus.INERROR)

                class _Info:
                    @property
                    def transaction_status(self):
                        outer.reads["tx"] += 1
                        return TransactionStatus.IDLE if outer.reads["tx"] == 1 else TransactionStatus.INERROR

                return _Info()

            @contextmanager
            def transaction(self):
                yield

            def cursor(self):
                outer = self

                class _Cur:
                    def __enter__(self):
                        return self

                    def __exit__(self, *exc):
                        return False

                    def execute(self, sql, params=None):
                        outer.executed.append(" ".join(sql.split()))

                    def fetchone(self):
                        if outer.executed[-1] == "SELECT spine.current_tenant()":
                            return (T1,)
                        return (False,)

                return _Cur()

        c_req = _FlippingConn()
        ms.request(c_req, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)
        for attr, count in c_req.reads.items():
            self.assertEqual(count, 1, f"attribute {attr} read {count} times (TOCTOU!)")

        # 2) Non-exact closed / broken values (1, 0, None, "false", MagicMock on non-mock) fail closed
        for field in ("closed", "broken"):
            for bad_val in (True, 1, 0, None, "false", mock.MagicMock(), _HostileRepr()):
                with self.subTest(field=field, bad_val=type(bad_val).__name__):
                    db = _FaithfulMemberSignInDB()
                    setattr(db, field, bad_val)
                    with self.assertRaises(RuntimeError):
                        ms.request(db, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)
                    self.assertEqual(db.executed, [])

        # 3) Non-callable conn.cursor or conn.transaction fails closed with RuntimeError
        for attr in ("cursor", "transaction"):
            for bad_attr in (None, 42, "not-callable"):
                with self.subTest(attr=attr, bad_attr=repr(bad_attr)):
                    db = _FaithfulMemberSignInDB()
                    setattr(db, attr, bad_attr)
                    with self.assertRaises(RuntimeError):
                        ms.request(db, tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)
                    self.assertEqual(db.executed, [])

        # 4) Raising @property on conn.closed / info / autocommit fails closed with RuntimeError
        class _RaisingPropConn:
            @property
            def closed(self):
                raise ValueError("hostile property")

        with self.assertRaises(RuntimeError):
            ms.request(_RaisingPropConn(), tenant_id=T1, challenge_hash=CHALLENGE_1, endpoint=PHONE_1)

        # 5) MagicMock with explicitly bad closed=True or INERROR still fails closed
        mm_closed = mock.MagicMock()
        mm_closed.closed = True
        with self.assertRaises(RuntimeError):
            ms.lane(mm_closed, tenant_id=T1, adapter=_RecordingAdapter(),
                    budget=SendBudget(5.0, clock=_VirtualClock()))

        mm_err = mock.MagicMock()
        mm_err.info.transaction_status = TransactionStatus.INERROR
        with self.assertRaises(RuntimeError):
            ms.lane(mm_err, tenant_id=T1, adapter=_RecordingAdapter(),
                    budget=SendBudget(5.0, clock=_VirtualClock()))

    def test_single_utcoffset_read_and_naive_or_hostile_datetimes_fail_closed(self):
        db = _FaithfulMemberSignInDB()
        db.add_contact(SMS_CONTACT_ID, member_ref="member-alice", endpoint=PHONE_1)
        db.add_membership("member-alice")
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)

        # 1) Single-read utcoffset() on requested_at: flipping tzinfo called ONCE only
        flip_tz = _CountingFlipTz()
        dt_flip = datetime(2026, 12, 18, 12, 0, 0, tzinfo=flip_tz)
        with db.transaction(), db.cursor() as cur:
            outcome, ep = ms._check(cur, T1, ("queued", CHALLENGE_1, mac, [SMS_CONTACT_ID], dt_flip))
        self.assertIsNone(outcome)
        self.assertEqual(ep, PHONE_1)
        self.assertEqual(flip_tz.calls, 1)

        # 2) Bad requested_at in _check(): bool, naive datetime, datetime subclass, bad tzinfo
        bad_dts = (
            ("bool_false", False),
            ("bool_true", True),
            ("naive", datetime(2026, 12, 18, 12, 0, 0)),
            ("dt_subclass", _EvilDatetimeSub(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)),
            ("tz_raises", datetime(2026, 12, 18, 12, 0, 0, tzinfo=_BadTz(mode="raise"))),
            ("tz_none", datetime(2026, 12, 18, 12, 0, 0, tzinfo=_BadTz(mode="none"))),
            ("tz_int", datetime(2026, 12, 18, 12, 0, 0, tzinfo=_BadTz(mode="int"))),
            ("tz_td_sub", datetime(2026, 12, 18, 12, 0, 0, tzinfo=_BadTz(mode="sub"))),
            ("tz_24h", datetime(2026, 12, 18, 12, 0, 0, tzinfo=_BadTz(mode="out_of_range"))),
        )
        for label, bad_dt in bad_dts:
            with self.subTest(requested_at=label):
                with db.transaction(), db.cursor() as cur:
                    with self.assertRaises(ValueError):
                        ms._check(cur, T1, ("queued", CHALLENGE_1, mac, [SMS_CONTACT_ID], bad_dt))

        # 3) _campus_records_last_gave_to fails closed on ALL-naive datetimes & hostile tzinfo
        naive_t0 = datetime(2026, 12, 14, 12, 0, 0)
        naive_t1 = datetime(2026, 12, 14, 13, 0, 0)
        all_naive = [("member-alice", False, "sis.contacts", naive_t1, naive_t1, True, True)]
        self.assertFalse(ms._campus_records_last_gave_to(all_naive, [], "member-alice"))

        bad_tz_dt = datetime(2026, 12, 14, 13, 0, 0, tzinfo=_BadTz(mode="raise"))
        hostile_rows = [("member-alice", False, "sis.contacts", bad_tz_dt, BASE_TS, True, True)]
        self.assertFalse(ms._campus_records_last_gave_to(hostile_rows, [], "member-alice"))

        # Single-read utcoffset inside _campus_records_last_gave_to too
        tz_a = _CountingFlipTz()
        tz_b = _CountingFlipTz()
        dt_a = datetime(2026, 12, 14, 13, 0, 0, tzinfo=tz_a)
        dt_b = datetime(2026, 12, 14, 12, 0, 0, tzinfo=tz_b)
        self.assertTrue(
            ms._campus_records_last_gave_to(
                [
                    ("member-alice", False, "sis.contacts", dt_a, dt_a, True, True),
                    ("member-bob", False, "sis.contacts", dt_b, dt_b, False, True),
                ],
                [],
                "member-alice",
            )
        )
        self.assertEqual(tz_a.calls, 2)  # once for as_of, once for mirrored_at (never on comparisons)
        self.assertEqual(tz_b.calls, 2)
        self.assertFalse(ms._campus_records_last_gave_to(
            [("member-alice", False, "sis.contacts", naive_t0, naive_t0, True, True)],
            [],
            "member-alice",
        ))

    def test_nul_surrogate_secret_and_mac_hygiene_plus_one_moved_list_guard(self):
        # 1) secret() rejects lone surrogates, NUL, blanks, and non-exact str
        for bad_secret in (
            "valid\udc80secret",
            "valid\x00secret",
            "  \u200b  ",
            "",
            _SplitEndpointStr(SECRET_K1, b""),
        ):
            with self.subTest(bad_secret=repr(bad_secret)):
                with mock.patch.object(ms.os, "environ", {"SPINE_SESSION_SECRET": bad_secret}):
                    self.assertIsNone(ms.secret())

        # 2) handle_mac / code_mac reject NUL, lone surrogates, empty, non-ASCII code
        for bad_handle in ("", f"{PHONE_1}\x00", f"{PHONE_1}\ud800"):
            with self.assertRaises(ValueError) as ctx:
                ms.handle_mac(SECRET_K1.encode("utf-8"), T1, bad_handle)
            self.assertNotIn(PHONE_1, str(ctx.exception))

        for bad_code in ("", "1234\x00567", "1234\ud800567", "1234567\u00e9"):
            with self.assertRaises(ValueError) as ctx:
                ms.code_mac(SECRET_K1.encode("utf-8"), T1, CHALLENGE_1, bad_code)
            self.assertNotIn("1234", str(ctx.exception))

        # 3) _one rejects non-exact `moved` (e.g. tuple, list subclass) before _CLAIM
        for bad_moved in ((), _EvilListSub(), None):
            db = _FaithfulMemberSignInDB()
            with self.assertRaises(ValueError):
                ms._one(db, T1, SECRET_K1.encode("utf-8"), _RecordingAdapter(), [], bad_moved)
            self.assertEqual([q for q, _ in db.executed], ["SELECT spine.current_tenant()"])

        # 4) _check rejects tuple subclass row
        db = _FaithfulMemberSignInDB()
        mac = ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)
        with db.transaction(), db.cursor() as cur:
            with self.assertRaises(ValueError):
                ms._check(cur, T1, _EvilTupleSub(("queued", CHALLENGE_1, mac, [SMS_CONTACT_ID], BASE_TS)))

        # 5) _check rejects non-exact key, released memoryview, & wrong-length mac/challenge
        released_mv = memoryview(bytearray(32))
        released_mv.release()
        with db.transaction(), db.cursor() as cur:
            with self.assertRaises(ValueError):
                ms._check(
                    cur,
                    T1,
                    ("queued", CHALLENGE_1, mac, [SMS_CONTACT_ID], BASE_TS),
                    key=_EvilBytesSub(SECRET_K1.encode("utf-8")),
                )
            with self.assertRaises(ValueError):
                ms._check(
                    cur,
                    T1,
                    ("queued", released_mv, mac, [SMS_CONTACT_ID], BASE_TS),
                )
            with self.assertRaises(ValueError):
                ms._check(
                    cur,
                    T1,
                    ("queued", CHALLENGE_1, released_mv, [SMS_CONTACT_ID], BASE_TS),
                )
            with self.assertRaises(ValueError):
                ms._check(
                    cur,
                    T1,
                    ("queued", CHALLENGE_1, b"short", [SMS_CONTACT_ID], BASE_TS),
                )
            with self.assertRaises(ValueError):
                ms._check(
                    cur,
                    T1,
                    ("queued", CHALLENGE_1, mac, _SpoofedValue(), BASE_TS),
                )
        # 6) lane() rejects invalid budget before opening settle transaction
        with self.assertRaises(ValueError):
            ms.lane(db, tenant_id=T1, adapter=_RecordingAdapter(), budget=None)
        # 7) _SETTLE_WHERES stale predicate uses clock_timestamp(), not frozen now()
        self.assertIn("clock_timestamp()", ms._SETTLE_STALE_WHERE)
        self.assertNotIn("now()", ms._SETTLE_STALE_WHERE)
        self.assertTrue(hmac.compare_digest(mac, ms.handle_mac(SECRET_K1.encode("utf-8"), T1, PHONE_1)))


if __name__ == "__main__":
    unittest.main()
