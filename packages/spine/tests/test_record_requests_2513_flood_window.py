"""Issue #2513 · Rolling flood-open window in `packages/spine/record_requests.py`.

Zero-DB unit tests driving the public entry points (`record_requests.file_request`,
`record_requests.close_flood`, `record_requests.list_requests`) through a
deterministic in-memory relational store with an injected clock (never wall
clock), verifying:

1. After 21 spam filings open Flood #1 and `close_flood(answer_all=True)` closes
   it, the 1st genuine post-close request (and up to `FLOOD_PER_HOUR` = 20
   post-close requests) does NOT re-open Flood #2 (`flood_opens=False`,
   `flood_of=None`), and `list_requests()` reports zero open floods.
2. `close_flood(answer_all=False)` also resets the flood-open window so post-
   close genuine requests are not immediately captured by a phantom Flood #2.
3. A genuine SECOND flood (`> FLOOD_PER_HOUR` new post-close requests within
   1 hour) still opens Flood #2 cleanly on request #21; closing Flood #2 again
   protects subsequent genuine requests until a genuine THIRD surge arrives.
4. Once `flood_closed_at` is more than 1 hour in the past, the rolling 1-hour
   window (`GREATEST(at - 1h, max_closed_at)`) expires earlier post-close
   requests cleanly.
5. Exact-timestamp boundary (`created_at == flood_closed_at`): strict `>`
   excludes pre-close rows stamped at the same instant as `flood_closed_at`.
6. Concurrency D2 rule: a filing whose transaction started before
   `flood_closed_at` (`tx_now < flood_closed_at`) and waited on `_LOCK` reads
   `clock_timestamp()` after acquiring `_LOCK` so its `created_at` postdates
   `flood_closed_at` and counts toward any genuine post-close surge.
7. Multi-tenant isolation (`T1` vs `T2`): Tenant A's closed flood never shifts
   Tenant B's rolling window, and Tenant B's volume never triggers Tenant A's
   flood.
8. `assert_session_tenant` fails closed on unset or mismatched `app.tenant_id`.

`LongListTest` reads the seats' list through its route, with the real
`list_requests` and the real `access.seal` (#3599). The store's ORDER BY and
LIMIT are this file's own model, so nothing here proves the order PostgreSQL
returns: `test_ask_a_named_human` and `test_record_requests_member_reads_pg` do.

Fictional campus identities and dialable fictional numbers only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import functools
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import record_requests  # noqa: E402
from packages.spine.api import record_requests_api, session  # noqa: E402
from packages.spine.api.app import app  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000002513"
OFFICER = "shield-officer"
BACKUP = "shield-backup"
BASE_NOW = datetime(2026, 12, 14, 15, 0, 0, tzinfo=timezone.utc)


class _FakeStore:
    """In-memory relational model for `spine.record_requests` SQL with an
    injected clock (`tx_now` for `now()` and `clock_now` for `clock_timestamp()`)."""

    def __init__(self, *, now: datetime = BASE_NOW):
        self.tx_now: datetime = now
        self.clock_now: datetime = now
        self.guc_tenant: str | None = T1
        self.rows: list[dict] = []
        self.event_staging: list[dict] = []
        self.lock_keys: list[str] = []
        self.roles: dict[tuple[str, str], list[str]] = {
            (T1, "shield_officer"): [OFFICER],
            (T1, "shield_backup"): [BACKUP],
            (T2, "shield_officer"): [OFFICER],
            (T2, "shield_backup"): [BACKUP],
        }

    def advance(self, *, seconds: int = 0, minutes: int = 0,
                microseconds: int = 0) -> None:
        delta = timedelta(seconds=seconds, minutes=minutes,
                          microseconds=microseconds)
        self.tx_now += delta
        self.clock_now += delta

    def set_split_clock(self, *, tx_now: datetime, clock_now: datetime) -> None:
        """Simulate a transaction that began at `tx_now` and waited on `_LOCK`
        until `clock_now` before executing post-lock statements."""
        self.tx_now = tx_now
        self.clock_now = clock_now

    def set_tenant(self, tenant_id: str | None) -> None:
        self.guc_tenant = tenant_id

    def row_by_id(self, request_id: str) -> dict:
        for r in self.rows:
            if r["request_id"] == request_id:
                return r
        raise KeyError(request_id)


class _FakeCursor:
    def __init__(self, store: _FakeStore):
        self.store = store
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    @staticmethod
    @functools.lru_cache
    def _tid(value) -> str:
        return str(uuid.UUID(str(value)))

    def _rls_match(self, row_tid: str, want_tid: str) -> bool:
        if self.store.guc_tenant is None:
            return False
        return (self._tid(row_tid) == self._tid(self.store.guc_tenant)
                and self._tid(row_tid) == self._tid(want_tid))

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        ql = q.lower()
        self._rows = []
        self.rowcount = 0

        if "select spine.current_tenant()" in ql:
            val = (uuid.UUID(self.store.guc_tenant)
                   if self.store.guc_tenant else None)
            self._rows = [(val,)]
            return

        if "pg_advisory_xact_lock" in ql:
            self.store.lock_keys.append(str(params[0]))
            self._rows = [("",)]
            return

        if ql == "select clock_timestamp()":
            self._rows = [(self.store.clock_now,)]
            return

        if "from spine.operator_roles" in ql:
            if isinstance(params, dict):
                tid = self._tid(params["t"])
                role = params["r"]
                if (self.store.guc_tenant is not None
                        and self._tid(self.store.guc_tenant) == tid):
                    self._rows = [(h,) for h in self.store.roles.get((tid, role), [])]
            else:
                tid = self._tid(params[0])
                if (self.store.guc_tenant is not None
                        and self._tid(self.store.guc_tenant) == tid):
                    rows = []
                    for role in ("shield_officer", "shield_backup"):
                        for h in self.store.roles.get((tid, role), []):
                            rows.append((role, h))
                    self._rows = rows
            return

        # Group lookup in file_request
        if ("from spine.record_requests" in ql
                and "words_key = %s" in ql
                and "folded_into is null" in ql):
            tid, key = params[0], params[1]
            if len(params) == 4:
                ref_ts, mins = params[2], params[3]
            else:
                ref_ts, mins = self.store.tx_now, params[2]
            cutoff = ref_ts - timedelta(minutes=int(mins))
            matches = [
                r for r in self.store.rows
                if self._rls_match(r["tenant_id"], tid)
                and r["words_key"] == key
                and r["folded_into"] is None
                and r["final_class"] is None
                and r["created_at"] > cutoff
            ]
            matches.sort(key=lambda r: (r["created_at"], r["request_id"]))
            if matches:
                self._rows = [(matches[0]["request_id"],)]
            return

        # Open flood lookup in file_request
        if (ql.startswith("select request_id from spine.record_requests")
                and "flood_opens and flood_closed_at is null" in ql):
            tid = params[0]
            matches = [
                r for r in self.store.rows
                if self._rls_match(r["tenant_id"], tid)
                and r["flood_opens"]
                and r["flood_closed_at"] is None
            ]
            if matches:
                self._rows = [(matches[0]["request_id"],)]
            return

        # Flood rolling-window count in file_request (handles BOTH unfixed and
        # fixed SQL faithfully so the red-first run fails on the real defect)
        if ql.startswith("select count(*) from spine.record_requests where"):
            if isinstance(params, dict):
                tid = params["t"]
                ref_ts = params.get("at", self.store.tx_now)
            else:
                tid = params[0]
                ref_ts = self.store.tx_now

            window_start = ref_ts - timedelta(hours=1)
            if "max(flood_closed_at)" in ql:
                # Honor tenant scoping of the subquery exactly as written.
                subquery_scoped = ("where tenant_id = " in ql.split("max(flood_closed_at)", 1)[1])
                closed_times = [
                    r["flood_closed_at"] for r in self.store.rows
                    if (self._rls_match(r["tenant_id"], tid) if subquery_scoped
                        else (self.store.guc_tenant is not None
                              and self._tid(r["tenant_id"]) == self._tid(self.store.guc_tenant)))
                    and r["flood_opens"]
                    and r["flood_closed_at"] is not None
                ]
                if closed_times:
                    window_start = max(window_start, max(closed_times))

            require_unmarked = "flood_of is null" in ql
            inclusive = "created_at >=" in ql
            count = 0
            for r in self.store.rows:
                if not self._rls_match(r["tenant_id"], tid):
                    continue
                if require_unmarked and r["flood_of"] is not None:
                    continue
                if inclusive:
                    if r["created_at"] >= window_start:
                        count += 1
                else:
                    if r["created_at"] > window_start:
                        count += 1
            self._rows = [(count,)]
            return

        # INSERT into spine.record_requests
        if ql.startswith("insert into spine.record_requests"):
            if "created_at" in ql.split("values", 1)[0]:
                (tid, req_id, digest, words, key, tripwire, created_at,
                 folded_into, flood_of, flood_opens, salt) = params
            else:
                (tid, req_id, digest, words, key, tripwire,
                 folded_into, flood_of, flood_opens, salt) = params
                created_at = self.store.tx_now
            self.store.rows.append({
                "tenant_id": self._tid(tid),
                "request_id": str(req_id),
                "token_hash": digest,
                "words": words,
                "words_key": key,
                "tripwire": bool(tripwire),
                "created_at": created_at,
                "routed_to": "shield_officer",
                "escalated_at": None,
                "passed_at": None,
                "passed_by": None,
                "pass_reason": None,
                "interim_class": None,
                "interim_by": None,
                "interim_at": None,
                "final_class": None,
                "final_by": None,
                "final_at": None,
                "folded_into": folded_into,
                "flood_of": flood_of,
                "flood_opens": bool(flood_opens),
                "flood_closed_at": None,
                "flood_closed_by": None,
                "words_scrubbed_at": None,
                "seal_salt": salt,
            })
            self.rowcount = 1
            return

        # close_flood: SELECT flood_closed_at, seal_salt ... FOR UPDATE
        if (ql.startswith("select flood_closed_at, seal_salt from spine.record_requests")
                and "flood_opens" in ql):
            tid, flood_id = params
            for r in self.store.rows:
                if (self._rls_match(r["tenant_id"], tid)
                        and r["request_id"] == str(flood_id)
                        and r["flood_opens"]):
                    self._rows = [(r["flood_closed_at"], r["seal_salt"])]
                    return
            return

        # close_flood: bulk UPDATE final_class = 'not_a_record_request'
        if (ql.startswith("update spine.record_requests m set final_class")
                and "not_a_record_request" in ql):
            tid = params["t"]
            fid = str(params["f"])
            seat = params["s"]
            at = params["at"]
            updated = 0
            for r in self.store.rows:
                if (self._rls_match(r["tenant_id"], tid)
                        and r["flood_of"] == fid
                        and r["final_class"] is None
                        and r["interim_class"] is None
                        and r["passed_by"] != seat):
                    r["final_class"] = "not_a_record_request"
                    r["final_by"] = seat
                    r["final_at"] = at
                    updated += 1
            self.rowcount = updated
            return

        # close_flood: UPDATE flood_closed_at
        if ql.startswith("update spine.record_requests set flood_closed_at"):
            at, seat, tid, flood_id = params
            updated = 0
            for r in self.store.rows:
                if (self._rls_match(r["tenant_id"], tid)
                        and r["request_id"] == str(flood_id)):
                    r["flood_closed_at"] = at
                    r["flood_closed_by"] = seat
                    updated += 1
            self.rowcount = updated
            return

        # access.seal: the look's own record
        if (ql.startswith("insert into spine.event_staging")
                and len(params) == 4):
            tid, _card, literal, body = params
            self.store.event_staging.append({
                "tenant_id": self._tid(tid), "literal": literal,
                "payload": json.loads(body)})
            self.rowcount = 1
            return

        # _seal: INSERT INTO spine.event_staging
        if ql.startswith("insert into spine.event_staging"):
            tid, payload_json = params
            self.store.event_staging.append({
                "tenant_id": self._tid(tid),
                "literal": "access.door_answered",
                "payload": json.loads(payload_json),
            })
            self.rowcount = 1
            return

        # list_requests: _LIST, _MEMBERS, _WAITING
        if sql == record_requests._LIST:
            tid, _tid, answered_most, most = params
            groups: dict[str, list[dict]] = {}
            heads = []
            for r in self.store.rows:
                if self._rls_match(r["tenant_id"], tid):
                    if r["folded_into"] is None:
                        heads.append(r)
                    else:
                        groups.setdefault(r["folded_into"], []).append(r)
            waits = {h["request_id"]: any(
                r["final_class"] is None
                for r in (h, *groups.get(h["request_id"], ())))
                for h in heads}
            heads.sort(key=lambda h: (waits[h["request_id"]], h["created_at"]),
                       reverse=True)
            self._rows = [
                self._list_tuple(h) + (len(groups.get(h["request_id"], ())),
                                       waits[h["request_id"]])
                for place, h in enumerate(heads, 1)
                if waits[h["request_id"]] or place <= answered_most][:most]
            return
        if sql == record_requests._MEMBERS:
            tid, head_ids, answered_most, most = params
            members = [r for r in self.store.rows
                       if self._rls_match(r["tenant_id"], tid)
                       and r["folded_into"] in head_ids]
            members.sort(key=lambda r: (r["final_class"] is not None,
                                        r["created_at"], r["request_id"]))
            places: dict[str, int] = {}
            for r in members:
                place = places[r["folded_into"]] = (
                    places.get(r["folded_into"], 0) + 1)
                if r["final_class"] is None or place <= answered_most:
                    self._rows.append(self._list_tuple(r) + (r["folded_into"],))
            self._rows = self._rows[:most]
            return
        if sql == record_requests._WAITING:
            self._rows = [(sum(
                r["final_class"] is None for r in self.store.rows
                if self._rls_match(r["tenant_id"], params[0])),)]
            return

        # list_requests: open floods
        if "from spine.record_requests o where o.tenant_id = %(t)s and o.flood_opens and o.flood_closed_at is null" in ql:
            tid = params["t"]
            seat = params["s"]
            for o in self.store.rows:
                if (self._rls_match(o["tenant_id"], tid)
                        and o["flood_opens"]
                        and o["flood_closed_at"] is None):
                    marked = [
                        m for m in self.store.rows
                        if self._rls_match(m["tenant_id"], tid)
                        and m["flood_of"] == o["request_id"]
                    ]
                    unanswered = [
                        m for m in marked
                        if m["final_class"] is None
                        and m["interim_class"] is None
                        and m["passed_by"] != seat
                    ]
                    self._rows.append((
                        o["request_id"], o["created_at"],
                        len(marked), len(unanswered), o["seal_salt"],
                    ))
            return

        raise AssertionError(f"unexpected SQL in offline test harness: {q}")

    def _list_tuple(self, r: dict) -> tuple:
        age = round((self.store.tx_now - r["created_at"]).total_seconds() / 60)
        return (
            r["request_id"], r["created_at"], age, r["routed_to"],
            r["escalated_at"] is not None, r["passed_at"] is not None,
            r["passed_by"], r["pass_reason"], r["interim_class"],
            r["interim_by"], r["final_class"], r["final_by"], r["words"],
            r["words_scrubbed_at"] is not None, r["tripwire"], r["flood_of"],
            r["seal_salt"],
        )

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(self, store: _FakeStore):
        self.store = store

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return _FakeCursor(self.store)


class RecordRequestFloodWindowTest(unittest.TestCase):
    """Kill-table witnesses for issue #2513 (zero-DB, injected clock)."""

    def setUp(self):
        self.store = _FakeStore(now=BASE_NOW)
        self.conn = _FakeConn(self.store)

    def _file_n(self, n: int, *, tag: str, tenant_id: str = T1,
                step_seconds: int = 1) -> list[str]:
        self.store.set_tenant(tenant_id)
        ids = []
        for i in range(n):
            if step_seconds:
                self.store.advance(seconds=step_seconds)
            _tok, rid = record_requests.file_request(
                self.conn,
                tenant_id=tenant_id,
                words=f"Fictional ask {tag} item {i} from member@example.edu.",
                tripwire=False,
            )
            ids.append(rid)
        return ids

    def test_closing_flood_with_answer_all_true_does_not_reopen_on_genuine_ask(self):
        """Core #2513 defect: 21 spam filings open Flood #1; close_flood(answer_all=True)
        closes it; the 1st through 20th genuine post-close requests MUST NOT
        open Flood #2 or appear as an open flood in list_requests()."""
        spam = self._file_n(record_requests.FLOOD_PER_HOUR + 1, tag="spam-a")
        opener = spam[-1]
        self.assertTrue(self.store.row_by_id(opener)["flood_opens"])
        self.assertEqual(self.store.row_by_id(opener)["flood_of"], opener)

        self.store.advance(minutes=2)
        answered = record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=opener, seat=OFFICER,
            answer_all=True,
        )
        self.assertEqual(answered, 1)

        # 1st genuine post-close request must stay un-flooded.
        self.store.advance(minutes=1)
        genuine = self._file_n(1, tag="genuine-1")[0]
        row = self.store.row_by_id(genuine)
        self.assertFalse(
            row["flood_opens"],
            "1st genuine post-close request opened a phantom Flood #2 (#2513)",
        )
        self.assertIsNone(
            row["flood_of"],
            "1st genuine post-close request was marked into a flood (#2513)",
        )
        listed = record_requests.list_requests(self.conn, tenant_id=T1, seat=OFFICER)
        self.assertEqual(listed["floods"], [])

        # Up to FLOOD_PER_HOUR (20) total post-close genuine requests stay normal.
        more = self._file_n(record_requests.FLOOD_PER_HOUR - 1, tag="genuine-rest")
        for rid in more:
            r = self.store.row_by_id(rid)
            self.assertFalse(r["flood_opens"])
            self.assertIsNone(r["flood_of"])
        self.assertEqual(
            record_requests.list_requests(self.conn, tenant_id=T1, seat=OFFICER)["floods"],
            [],
        )

    def test_closing_flood_with_answer_all_false_also_bounds_window(self):
        """Closing Flood #1 without bulk denial (`answer_all=False`) equally
        prevents the 1st post-close genuine request from opening Flood #2."""
        spam = self._file_n(record_requests.FLOOD_PER_HOUR + 3, tag="spam-b")
        opener = spam[record_requests.FLOOD_PER_HOUR]
        self.assertTrue(self.store.row_by_id(opener)["flood_opens"])

        self.store.advance(minutes=2)
        answered = record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=opener, seat=BACKUP,
            answer_all=False,
        )
        self.assertEqual(answered, 0)

        self.store.advance(minutes=1)
        genuine = self._file_n(1, tag="genuine-after-no-bulk")[0]
        row = self.store.row_by_id(genuine)
        self.assertFalse(row["flood_opens"])
        self.assertIsNone(row["flood_of"])

    def test_genuine_second_and_third_floods_still_open_normally(self):
        """A real second surge (> FLOOD_PER_HOUR new requests after Flood #1's
        close within 1 hour) MUST open Flood #2 on #21; closing Flood #2 again
        protects the next genuine ask until a real third surge arrives."""
        # Flood #1
        surge1 = self._file_n(record_requests.FLOOD_PER_HOUR + 1, tag="surge1")
        opener1 = surge1[-1]
        self.store.advance(minutes=1)
        record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=opener1, seat=OFFICER,
            answer_all=True,
        )

        # Flood #2: 20 post-close requests stay normal, 21st opens Flood #2, 22nd joins it.
        self.store.advance(minutes=1)
        surge2 = self._file_n(record_requests.FLOOD_PER_HOUR + 2, tag="surge2")
        for rid in surge2[:record_requests.FLOOD_PER_HOUR]:
            self.assertFalse(self.store.row_by_id(rid)["flood_opens"])
            self.assertIsNone(self.store.row_by_id(rid)["flood_of"])
        opener2 = surge2[record_requests.FLOOD_PER_HOUR]
        follower2 = surge2[record_requests.FLOOD_PER_HOUR + 1]
        self.assertTrue(self.store.row_by_id(opener2)["flood_opens"])
        self.assertEqual(self.store.row_by_id(opener2)["flood_of"], opener2)
        self.assertFalse(self.store.row_by_id(follower2)["flood_opens"])
        self.assertEqual(self.store.row_by_id(follower2)["flood_of"], opener2)

        # Close Flood #2 -> 1st genuine ask does NOT open Flood #3.
        self.store.advance(minutes=1)
        record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=opener2, seat=BACKUP,
            answer_all=True,
        )
        self.store.advance(minutes=1)
        calm = self._file_n(1, tag="calm-after-flood2")[0]
        self.assertFalse(self.store.row_by_id(calm)["flood_opens"])
        self.assertIsNone(self.store.row_by_id(calm)["flood_of"])

        # 20 more requests (21 total post-Flood #2) -> Flood #3 opens on #21.
        surge3 = self._file_n(record_requests.FLOOD_PER_HOUR, tag="surge3")
        for rid in surge3[:-1]:
            self.assertFalse(self.store.row_by_id(rid)["flood_opens"])
            self.assertIsNone(self.store.row_by_id(rid)["flood_of"])
        opener3 = surge3[-1]
        self.assertTrue(self.store.row_by_id(opener3)["flood_opens"])
        self.assertEqual(self.store.row_by_id(opener3)["flood_of"], opener3)

    def test_rolling_one_hour_window_expires_older_post_close_requests(self):
        """When the latest `flood_closed_at` is more than 1 hour ago,
        `GREATEST(at - 1 hour, max(flood_closed_at))` equals `at - 1 hour`,
        so post-close requests older than 1 hour expire normally."""
        surge1 = self._file_n(record_requests.FLOOD_PER_HOUR + 1, tag="old-flood")
        record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=surge1[-1], seat=OFFICER,
            answer_all=True,
        )

        # 15 requests arrive 5 minutes after close (below threshold).
        self.store.advance(minutes=5)
        early = self._file_n(15, tag="early-post-close")
        for rid in early:
            self.assertIsNone(self.store.row_by_id(rid)["flood_of"])

        # Advance 65 minutes: both flood_closed_at and the 15 requests are > 1h old.
        self.store.advance(minutes=65)
        later = self._file_n(10, tag="later-after-hour")
        for rid in later:
            self.assertFalse(self.store.row_by_id(rid)["flood_opens"])
            self.assertIsNone(self.store.row_by_id(rid)["flood_of"])

        # 11 more requests within this new hour (21 total in last hour) open Flood #2.
        surge2 = self._file_n(11, tag="new-hour-surge")
        self.assertFalse(self.store.row_by_id(surge2[-2])["flood_opens"])
        self.assertTrue(self.store.row_by_id(surge2[-1])["flood_opens"])

    def test_same_timestamp_boundary_excludes_pre_close_rows(self):
        """Strict `created_at > GREATEST(...)` ensures pre-close rows stamped at
        the exact same timestamp as `flood_closed_at` are never counted."""
        # File 21 requests AND close Flood #1 all at the exact same instant.
        spam = self._file_n(
            record_requests.FLOOD_PER_HOUR + 1, tag="same-ts", step_seconds=0
        )
        opener = spam[-1]
        record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=opener, seat=OFFICER,
            answer_all=True,
        )
        self.assertEqual(
            self.store.row_by_id(opener)["flood_closed_at"],
            self.store.row_by_id(spam[0])["created_at"],
        )

        # Even 1 microsecond after close (or at the exact same instant), the 20
        # pre-close rows at `T == flood_closed_at` must NOT trigger Flood #2.
        for delta_us, tag in ((0, "at-exact-close"), (1, "one-us-after")):
            self.store.advance(microseconds=delta_us)
            rid = self._file_n(1, tag=tag, step_seconds=0)[0]
            self.assertFalse(self.store.row_by_id(rid)["flood_opens"])
            self.assertIsNone(self.store.row_by_id(rid)["flood_of"])

    def test_lock_wait_filing_uses_post_lock_clock_timestamp(self):
        """D2 concurrency rule: filings whose transactions began BEFORE
        `flood_closed_at` (`tx_now < flood_closed_at`) and waited on `_LOCK`
        until `clock_timestamp() > flood_closed_at` must stamp `created_at`
        using post-lock `clock_timestamp()` so a post-close surge is counted."""
        surge1 = self._file_n(record_requests.FLOOD_PER_HOUR + 1, tag="pre-lock")
        opener1 = surge1[-1]
        self.store.advance(seconds=5)
        closed_at = self.store.clock_now
        record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=opener1, seat=OFFICER,
            answer_all=True,
        )

        # Simulate 21 concurrent filings whose transactions started 3 seconds
        # BEFORE `closed_at`, blocked on `_LOCK`, and acquired `_LOCK` after close.
        pre_close_tx_now = closed_at - timedelta(seconds=3)
        rids = []
        for i in range(record_requests.FLOOD_PER_HOUR + 1):
            post_lock_ts = closed_at + timedelta(milliseconds=10 * (i + 1))
            self.store.set_split_clock(tx_now=pre_close_tx_now,
                                       clock_now=post_lock_ts)
            _tok, rid = record_requests.file_request(
                self.conn,
                tenant_id=T1,
                words=f"Fictional lock-wait surge {i}.",
                tripwire=False,
            )
            rids.append(rid)

        for rid in rids[:-1]:
            self.assertGreater(self.store.row_by_id(rid)["created_at"], closed_at)
            self.assertFalse(self.store.row_by_id(rid)["flood_opens"])
        self.assertTrue(
            self.store.row_by_id(rids[-1])["flood_opens"],
            "21 post-lock-wait filings were lost behind flood_closed_at because "
            "file_request stamped pre-wait now() instead of post-lock clock_timestamp()",
        )

    def test_multi_tenant_isolation_closed_flood_never_shifts_other_tenant(self):
        """Tenant A's closed flood never shifts Tenant B's rolling window, and
        Tenant B's volume never opens a flood on Tenant A."""
        # Tenant B files 20 requests (one short of a flood).
        t2_before = self._file_n(
            record_requests.FLOOD_PER_HOUR, tag="t2-pre", tenant_id=T2
        )
        self.assertIsNone(self.store.row_by_id(t2_before[-1])["flood_of"])

        # Tenant A opens and closes Flood #1 AFTER Tenant B's 20 requests.
        self.store.advance(minutes=1)
        t1_surge = self._file_n(
            record_requests.FLOOD_PER_HOUR + 1, tag="t1-flood", tenant_id=T1
        )
        self.store.advance(minutes=1)
        record_requests.close_flood(
            self.conn, tenant_id=T1, flood_id=t1_surge[-1], seat=OFFICER,
            answer_all=True,
        )

        # Tenant B's 21st request MUST STILL open Flood #1 on Tenant B (not shifted by T1's close!).
        self.store.advance(minutes=1)
        t2_21st = self._file_n(1, tag="t2-21st", tenant_id=T2)[0]
        self.assertTrue(
            self.store.row_by_id(t2_21st)["flood_opens"],
            "Tenant A's flood_closed_at leaked into Tenant B's window",
        )
        self.assertEqual(self.store.row_by_id(t2_21st)["flood_of"], t2_21st)

        # Tenant A's 1st post-close genuine request stays un-flooded despite T2's 21 rows.
        t1_genuine = self._file_n(1, tag="t1-genuine", tenant_id=T1)[0]
        self.assertFalse(self.store.row_by_id(t1_genuine)["flood_opens"])
        self.assertIsNone(self.store.row_by_id(t1_genuine)["flood_of"])

    def test_assert_session_tenant_fail_closed_on_unset_or_mismatched_guc(self):
        """Unset or mismatched `app.tenant_id` fails closed in `file_request`
        and `close_flood` before any write."""
        self.store.set_tenant(None)
        with self.assertRaises(ValueError) as unset_err:
            record_requests.file_request(
                self.conn, tenant_id=T1, words="Fictional unset GUC ask.",
                tripwire=False,
            )
        self.assertIn("app.tenant_id", str(unset_err.exception))
        self.assertEqual(self.store.rows, [])

        self.store.set_tenant(T2)
        with self.assertRaises(ValueError):
            record_requests.file_request(
                self.conn, tenant_id=T1, words="Fictional mismatched GUC ask.",
                tripwire=False,
            )
        with self.assertRaises(ValueError):
            record_requests.close_flood(
                self.conn, tenant_id=T1, flood_id=str(uuid.uuid4()),
                seat=OFFICER, answer_all=False,
            )
        self.assertEqual(self.store.rows, [])


class LongListTest(unittest.TestCase):
    """The seats' list always loads, and its record names what it served."""

    def setUp(self):
        self.store = _FakeStore(now=BASE_NOW)
        self.conn = _FakeConn(self.store)
        seat = session.WitnessedOperator(
            operator_id="00000000-0000-4000-8000-0000000000a1", handle=OFFICER,
            display_name="Fictional officer", tenant_id=T1,
            campus="Meridian Ridge University (synthetic)")
        for patch in (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": T1}),
                mock.patch.dict(app.dependency_overrides,
                                {session.require_operator: lambda: seat}),
                mock.patch.object(record_requests_api, "_conn",
                                  lambda: contextlib.nullcontext(self.conn)),
                mock.patch.object(record_requests, "shield_role",
                                  return_value="shield_officer")):
            patch.start()
            self.addCleanup(patch.stop)
        self.client = TestClient(app, raise_server_exceptions=False)

    def _group(self, *finals):
        """One group, newer than those before it: a final class or None for
        its first request and for each one grouped with it. Returns the ids."""
        ids = []
        for final in finals:
            self.store.advance(seconds=1)
            ids.append(str(uuid.uuid4()))
            self.conn.cursor().execute(
                "INSERT INTO spine.record_requests (tenant_id, request_id, "
                "token_hash, words, words_key, tripwire, created_at, "
                "folded_into, flood_of, flood_opens, seal_salt) VALUES",
                (T1, ids[-1], b"", "Fictional ask.", b"", False,
                 self.store.tx_now, ids[0] if len(ids) > 1 else None, None,
                 False, uuid.UUID(ids[-1]).bytes * 2))
            self.store.rows[-1]["final_class"] = final
        return ids

    def _look(self):
        """One look: the reply, the requests in it, and that its access record
        names exactly those."""
        r = self.client.get("/api/console/record-requests")
        self.assertEqual(r.status_code, 200, "the seats' list did not load")
        body = r.json()
        listed = [one for item in body["requests"]
                  for one in (item, *item["folded"])]
        [record] = self.store.event_staging
        self.assertEqual(record["payload"]["subjects"]["record_request"],
                         sorted(one["seal_ref"] for one in listed))
        return body, listed

    def test_a_long_list_loads_and_its_record_names_every_request_in_it(self):
        each = record_requests.LISTED_MOST // record_requests.LIST_LIMIT + 1
        for _ in range(record_requests.LIST_LIMIT):
            self._group(*[None] * each)
        body, listed = self._look()
        self.assertEqual(len(listed), record_requests.LISTED_MOST)
        self.assertEqual(body["waiting"], record_requests.LIST_LIMIT * each)

    def test_a_short_list_is_whole(self):
        ids = {*self._group(None, None, "not_proved"), *self._group("not_proved")}
        body, listed = self._look()
        self.assertEqual({one["request_id"] for one in listed}, ids)
        self.assertEqual(body["waiting"], 2)

    def test_a_full_list_gives_up_what_is_answered_first(self):
        """Two waiting groups (three requests of the second wait) and three
        answered ones, newer than both, under a falling bound."""
        lone = self._group(None)
        group = self._group("not_proved", "not_proved", None, None)
        answered = [self._group("not_proved", "not_proved") for _ in range(3)]
        waiting = {lone[0], group[2], group[3]}
        for most in range(11, 2, -1):
            with self.subTest(most=most), mock.patch.object(
                    record_requests, "LISTED_MOST", most):
                self.store.event_staging.clear()
                body, listed = self._look()
                ids = {one["request_id"] for one in listed}
                self.assertEqual(len(ids), min(most, 11))
                self.assertEqual(body["waiting"], 3)
                # the first of a waiting group is there to carry it
                self.assertEqual(len(waiting & ids), min(3, most - 1))
                if most <= 4:
                    self.assertFalse(ids & {i for g in answered for i in g})


if __name__ == "__main__":
    unittest.main()
