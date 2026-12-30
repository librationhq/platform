"""Issue #2368 · Ruling 165 durable throttle logging for `intake/damper.py`.

Zero-DB unit tests driving the public entry points (`damper.submit_report`,
`damper.drain_overflow`, `damper.read_throttle_log`) through a deterministic
in-memory store with an injected clock (never wall clock), verifying:

1. Normal burst-collapse (`burst > identical_tolerance`), LEP burst-collapse
   (`priority == 'lep_low_confidence'`, `deferred == False`, `not_before=None`),
   and channel-cap overflow (`landed + queued >= cap`, including emergency
   `tripwire_lexicon` reports past cap) ALL stage a durable card-free
   `degrade.entered` throttle log event into `spine.event_staging` in the same
   transaction as `spine.intake_overflow`, carrying `scope='intake.damper'`,
   `cause` (`burst_collapse` vs `channel_cap`), `channel`, `priority_lane`,
   `deferred`, `deferral_seconds`, `overflow_id`, `not_before`, and
   `throttled_at` — with ZERO reporter PII or content words.
2. Durable throttle log records survive `drain_overflow()` (`_FINISH_SQL` scrub
   to `{'source_channel': ...}` under Ruling 160 / PR #2366), `fold_staging()`
   into `spine.events`, and Ruling 172 maintenance purge of finished
   `spine.intake_overflow` rows.
3. Drained `report.received` events add NO conditional `throttle` key, so
   `console/ledger.py::_entry()` produces the exact same projection (including
   `payload_keys`) for admitted and throttled-then-drained reports on both
   `member_web` and `member_sms` (#675 / `test_B_no_value_links_one_persons_acts`).
4. Non-throttled admissions write 0 throttle log entries.
5. Multi-tenant isolation (`T1` vs `T2`), uppercase/mixed-case `tenant_id`
   canonicalization (including the advisory lock key), and
   `assert_session_tenant` fail-closed behavior on unset or mismatched
   `app.tenant_id`.
6. Strict validation of throttle payload timestamps, deferral invariants, and
   `read_throttle_log` limit bounds, quarantine exclusion, and deterministic
   tie-breaking.

Fictional campus identities and dialable fictional numbers only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.console import ledger as console_ledger  # noqa: E402
from packages.spine.intake import damper, intake  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
T2 = "00000000-0000-4000-8000-000000000002"
PRIORITY_RANK = {name: idx for idx, name in enumerate(intake.PRIORITY_ORDER)}


class _FakeStore:
    """In-memory relational model for damper/intake SQL with injected clock."""

    def __init__(self, *, now: datetime):
        self.now = now
        self.guc_tenant: str | None = T1
        self.cards: list[dict] = []
        self.reports: list[dict] = []
        self.appeals: list[dict] = []
        self.overflow: list[dict] = []
        self.content_keys: dict[tuple[str, str, bytes], dict] = {}
        self.event_staging: list[dict] = []
        self.events: list[dict] = []
        self.quarantine: list[dict] = []
        self.lock_keys: list[str] = []
        self._seq = 0
        self._staging_seq = 0

    def advance(self, seconds: int) -> None:
        self.now = self.now + timedelta(seconds=seconds)

    def set_tenant(self, tenant_id: str | None) -> None:
        self.guc_tenant = tenant_id

    def fold_staging(self, tenant_id: str) -> int:
        """Minimal faithful fold enforcing 0127 card_scope for card-free rows."""
        want = str(tenant_id).lower()
        sealed = 0
        for row in self.event_staging:
            if str(row["tenant_id"]).lower() != want or row["folded"]:
                continue
            payload = dict(row["payload"])
            actor = payload.pop("_actor", None)
            if not isinstance(actor, dict):
                raise AssertionError(f"missing _actor on staged {row['literal']}")
            if row["card_id"] is None:
                ns = row["literal"].split(".", 1)[0]
                if "scope" not in payload or ns not in ("degrade", "restore", "anchor"):
                    raise AssertionError(
                        f"card_scope violation for card-free {row['literal']}: {payload}"
                    )
            self._seq += 1
            self.events.append({
                "event_id": str(uuid.uuid4()),
                "tenant_id": row["tenant_id"],
                "seq": self._seq,
                "card_id": row["card_id"],
                "literal": row["literal"],
                "actor_type": actor["type"],
                "actor_ref": actor["ref"],
                "payload": payload,
                "recorded_at": self.now,
            })
            row["folded"] = True
            sealed += 1
        return sealed

    def purge_finished_overflow(self) -> int:
        """Simulate Ruling 172 maintenance DELETE of drained overflow rows."""
        before = len(self.overflow)
        self.overflow = [r for r in self.overflow if r["drained_at"] is None]
        return before - len(self.overflow)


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
    def _tid_eq(a, b) -> bool:
        return str(a).lower() == str(b).lower()

    def _rls_ok(self, tenant_id: str) -> bool:
        return (
            self.store.guc_tenant is not None
            and self._tid_eq(self.store.guc_tenant, tenant_id)
        )

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        ql = q.lower()
        self._rows = []
        self.rowcount = 0

        if ql.startswith("set transaction"):
            return

        if "current_setting('app.tenant_id', true)" in ql:
            self._rows = [(self.store.guc_tenant or "",)]
            return

        if ql == "select spine.current_tenant()":
            val = uuid.UUID(self.store.guc_tenant) if self.store.guc_tenant else None
            self._rows = [(val,)]
            return

        if "pg_advisory_xact_lock" in ql:
            if params:
                self.store.lock_keys.append(str(params[0]))
            self._rows = [(None,)]
            return

        if ql.startswith("select (select count(*) from spine.reports"):
            # An emergency's two numbers come from one statement (#2060).
            self.execute("select count(*) from spine.reports", params[:3])
            landed = self._rows[0][0]
            if "from spine.appeals" in ql:
                self.execute("select count(*) from spine.appeals", params[3:5])
                landed += self._rows[0][0]
            tenant_id, source_channel, cap = params[-3:]
            n = sum(
                1 for r in self.store.overflow
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["source_channel"] == source_channel
                and r["priority"] == "tripwire_lexicon"
                and r["drained_at"] is None
            )
            self._rows = [(landed, min(n, cap))]
            return

        if ql.startswith("select count(*) from spine.reports"):
            tenant_id, source_channel, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for r in self.store.reports
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["source_channel"] == source_channel
                and r["verification_tier"] == "unverified"
                and r["received_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if ql.startswith("select count(*) from spine.appeals"):
            tenant_id, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for a in self.store.appeals
                if self._tid_eq(a["tenant_id"], tenant_id)
                and self._rls_ok(a["tenant_id"])
                and a["created_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if "from (select 1 from spine.intake_overflow" in ql:
            tenant_id, cap = params
            n = sum(
                1 for r in self.store.overflow
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["drained_at"] is None
            )
            self._rows = [(min(n, cap),)]
            return

        if ql.startswith("insert into intake_meta.content_keys"):
            tenant_id, source_channel, key, secs_ins, secs_upd = params
            k = (str(tenant_id).lower(), source_channel, bytes(key))
            existing = self.store.content_keys.get(k)
            if existing is None or existing["expires_at"] < self.store.now:
                seen = 1
            else:
                seen = existing["seen_count"] + 1
            self.store.content_keys[k] = {
                "seen_count": seen,
                "expires_at": self.store.now + timedelta(seconds=secs_upd),
            }
            self._rows = [(seen,)]
            return

        if ql.startswith("insert into spine.cards"):
            tenant_id, overlay = params
            cid = uuid.uuid4()
            self.store.cards.append({
                "card_id": cid, "tenant_id": tenant_id, "overlay": overlay,
            })
            self._rows = [(cid,)]
            return

        if ql.startswith("insert into spine.reports"):
            (report_id, tenant_id, card_id, source_channel, reporter_ref,
             verification_tier, content_text, occurred_at, provenance_json,
             intake_priority) = params
            rid = report_id or uuid.uuid4()
            self.store.reports.append({
                "report_id": rid,
                "tenant_id": tenant_id,
                "card_id": card_id,
                "source_channel": source_channel,
                "reporter_ref": reporter_ref,
                "verification_tier": verification_tier,
                "content_text": content_text,
                "occurred_at": occurred_at,
                "provenance": json.loads(provenance_json),
                "intake_priority": intake_priority,
                "received_at": self.store.now,
            })
            self._rows = (
                [(rid, self.store.now)]
                if "returning report_id, received_at" in ql
                else [(rid,)]
            )
            return

        if "from spine.retention_policies" in ql:
            self._rows = []
            return

        if ql.startswith("insert into spine.intake_overflow"):
            key, tenant_id, payload_json, priority, deferred, window_secs = params
            oid = key or uuid.uuid4()
            payload = json.loads(payload_json)
            sc = payload.get("source_channel")
            source_channel = sc if sc in damper.ALLOWED_CHANNELS else None
            not_before = (
                self.store.now + timedelta(seconds=window_secs)
                if deferred else None
            )
            row = {
                "overflow_id": oid,
                "tenant_id": tenant_id,
                "payload": payload,
                "source_channel": source_channel,
                "priority": priority,
                "enqueued_at": self.store.now,
                "not_before": not_before,
                "drained_at": None,
            }
            self.store.overflow.append(row)
            if "returning overflow_id, enqueued_at, not_before" in ql:
                self._rows = [(oid, row["enqueued_at"], row["not_before"])]
            else:
                self._rows = [(oid,)]
            return

        if ql.startswith("insert into spine.event_staging"):
            self.store._staging_seq += 1
            if "values (%s, %s, 'report.received', %s)" in ql:
                tenant_id, card_id, payload_json = params
                literal = "report.received"
            elif "values (%s, null, %s, %s)" in ql:
                tenant_id, literal, payload_json = params
                card_id = None
            else:
                tenant_id, card_id, literal, payload_json = params
            self.store.event_staging.append({
                "staging_id": str(uuid.uuid4()),
                "staging_seq": self.store._staging_seq,
                "tenant_id": tenant_id,
                "card_id": str(card_id) if card_id is not None else None,
                "literal": literal,
                "payload": json.loads(payload_json),
                "created_at": self.store.now,
                "folded": False,
            })
            self.rowcount = 1
            return

        if "from spine.intake_overflow" in ql and "for update skip locked" in ql:
            is_lane_probe = "make_interval(secs => %s)" in ql
            is_distress_probe = "priority) = 1" in ql
            is_by_id = "and overflow_id = %s" in ql
            if is_by_id:
                tenant_id, source_channel, overflow_id = params
                for r in self.store.overflow:
                    if (
                        self._tid_eq(r["tenant_id"], tenant_id)
                        and self._rls_ok(r["tenant_id"])
                        and r["source_channel"] == source_channel
                        and r["drained_at"] is None
                        and (r["not_before"] is None or r["not_before"] <= self.store.now)
                        and str(r["overflow_id"]) == str(overflow_id)
                    ):
                        self._rows = [(
                            r["overflow_id"], dict(r["payload"]), r["priority"],
                            r["enqueued_at"],
                        )]
                        break
                return
            if is_lane_probe:
                tenant_id, source_channel, lane_rank, overdue_secs = params
                cutoff = self.store.now - timedelta(seconds=overdue_secs)
            else:
                tenant_id, source_channel = params
                lane_rank = None
                cutoff = None
            eligible = [
                r for r in self.store.overflow
                if self._tid_eq(r["tenant_id"], tenant_id)
                and self._rls_ok(r["tenant_id"])
                and r["source_channel"] == source_channel
                and r["drained_at"] is None
                and (r["not_before"] is None or r["not_before"] <= self.store.now)
                and (not is_distress_probe or r["priority"] == "tripwire_lexicon")
                and (
                    not is_lane_probe
                    or (
                        (PRIORITY_RANK.get(r["priority"], 99) + 1) == lane_rank
                        and r["enqueued_at"] <= cutoff
                    )
                )
            ]
            if is_lane_probe or is_distress_probe:
                eligible.sort(key=lambda r: (r["enqueued_at"], str(r["overflow_id"])))
            else:
                eligible.sort(
                    key=lambda r: (PRIORITY_RANK.get(r["priority"], 99), r["enqueued_at"])
                )
            if eligible:
                r = eligible[0]
                if is_lane_probe:
                    self._rows = [(r["overflow_id"], r["enqueued_at"])]
                elif "enqueued_at, not_before" in ql:
                    self._rows = [(
                        r["overflow_id"], dict(r["payload"]), r["priority"],
                        r["enqueued_at"], r["not_before"],
                    )]
                else:
                    self._rows = [(
                        r["overflow_id"], dict(r["payload"]), r["priority"],
                        r["enqueued_at"],
                    )]
            return

        if ql.startswith("update spine.intake_overflow set drained_at = now()"):
            tenant_id, overflow_id = params
            for r in self.store.overflow:
                if (
                    self._tid_eq(r["tenant_id"], tenant_id)
                    and self._rls_ok(r["tenant_id"])
                    and str(r["overflow_id"]) == str(overflow_id)
                    and r["drained_at"] is None
                ):
                    r["drained_at"] = self.store.now
                    r["payload"] = (
                        {} if r["source_channel"] is None
                        else {"source_channel": r["source_channel"]}
                    )
                    self._rows = [(r["overflow_id"],)]
                    self.rowcount = 1
                    return
            return

        if "from spine.events" in ql and "union all" in ql and "from spine.event_staging" in ql:
            t_ev, lit_ev, scope_ev, t_st, lit_st, scope_st, limit = params
            quarantined_ids = {
                q["staging_row"].get("staging_id")
                for q in self.store.quarantine
                if self._tid_eq(q["tenant_id"], t_st) and self._rls_ok(q["tenant_id"])
            }
            include_staging_seq = "staging_seq" in ql
            found = []
            for e in self.store.events:
                if (
                    self._tid_eq(e["tenant_id"], t_ev)
                    and self._rls_ok(e["tenant_id"])
                    and e["card_id"] is None
                    and e["literal"] == lit_ev
                    and e["payload"].get("scope") == scope_ev
                ):
                    if include_staging_seq:
                        found.append((
                            e["event_id"], e["seq"], None, True,
                            e["recorded_at"], dict(e["payload"]),
                        ))
                    else:
                        found.append((
                            e["event_id"], e["seq"], True,
                            e["recorded_at"], dict(e["payload"]),
                        ))
            for s in self.store.event_staging:
                if (
                    self._tid_eq(s["tenant_id"], t_st)
                    and self._rls_ok(s["tenant_id"])
                    and not s["folded"]
                    and s["card_id"] is None
                    and s["literal"] == lit_st
                    and s["payload"].get("scope") == scope_st
                    and (
                        "staging_quarantine" not in ql
                        or s["staging_id"] not in quarantined_ids
                    )
                ):
                    if include_staging_seq:
                        found.append((
                            s["staging_id"], None, s["staging_seq"], False,
                            s["created_at"], dict(s["payload"]),
                        ))
                    else:
                        found.append((
                            s["staging_id"], None, False,
                            s["created_at"], dict(s["payload"]),
                        ))
            if include_staging_seq:
                found.sort(
                    key=lambda row: (
                        row[4],
                        1 if row[1] is None else 0,
                        row[1] if row[1] is not None else 0,
                        row[2] if row[2] is not None else -1,
                        row[0],
                    ),
                    reverse=True,
                )
            else:
                found.sort(
                    key=lambda row: (
                        row[3],
                        1 if row[1] is None else 0,
                        row[1] if row[1] is not None else 0,
                    ),
                    reverse=True,
                )
            self._rows = found[:limit]
            return

        raise AssertionError(f"Unhandled fake SQL: {q}")

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows = list(self._rows)
        self._rows.clear()
        return rows


class _FakeConnInfo:
    def __init__(self):
        from psycopg.pq import TransactionStatus
        self.transaction_status = TransactionStatus.IDLE


class _FakeConn:
    def __init__(self, store: _FakeStore):
        self.store = store
        self.autocommit = True
        self.closed = False
        self.broken = False
        self.info = _FakeConnInfo()

    def cursor(self):
        return _FakeCursor(self.store)

    @contextlib.contextmanager
    def transaction(self):
        yield


class DamperThrottleLogUnitTest(unittest.TestCase):
    def setUp(self):
        damper._reset_claim_turns()
        self.addCleanup(damper._reset_claim_turns)
        self.t0 = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)
        self.store = _FakeStore(now=self.t0)
        self.conn = _FakeConn(self.store)
        self._env_patch = mock.patch.object(
            intake,
            "ensure_envelope",
            return_value=("00000000-0000-4000-8000-00000000de01", b"fictional-salt-32-bytes-00000001"),
        )
        self._env_patch.start()
        self.addCleanup(self._env_patch.stop)

    def _submit(self, text: str, *, tenant_id: str = T1, channel: str = "member_web",
                ref: str = "member-burst@example.edu", tier: str = "unverified"):
        return damper.submit_report(
            self.conn,
            tenant_id=tenant_id,
            source_channel=channel,
            reporter_ref=ref,
            verification_tier=tier,
            content_text=text,
            provenance={"source": channel, "chain": "direct"},
        )

    def test_normal_burst_collapse_writes_durable_throttle_event_with_zero_pii(self):
        secret_words = "The west hall radiator valve leaks near stairwell B."
        secret_ref = "member-secret-ref@example.edu"
        self.assertEqual(self._submit(secret_words, ref=secret_ref)["disposition"], "admitted")
        self.assertEqual(self._submit(secret_words, ref=secret_ref)["disposition"], "admitted")
        self.assertEqual(
            damper.read_throttle_log(self.conn, tenant_id=T1), [],
            "admitted reports under tolerance must write 0 throttle logs",
        )

        out = self._submit(secret_words, ref=secret_ref)
        self.assertEqual(out["disposition"], "overflowed")

        # Staged directly in spine.event_staging in the same transaction.
        staged = [
            s for s in self.store.event_staging
            if s["literal"] == damper.THROTTLE_EVENT_LITERAL and s["card_id"] is None
        ]
        self.assertEqual(len(staged), 1, "burst collapse must stage 1 durable throttle event")
        payload = staged[0]["payload"]
        self.assertEqual(payload["scope"], "intake.damper")
        self.assertEqual(payload["cause"], "burst_collapse")
        self.assertEqual(payload["channel"], "member_web")
        self.assertEqual(payload["priority_lane"], "normal")
        self.assertTrue(payload["deferred"])
        self.assertEqual(payload["deferral_seconds"], damper.BURST["window_seconds"])
        self.assertEqual(payload["window"], damper.BURST["window_seconds"])
        self.assertEqual(payload["overflow_id"], out["overflow_id"])
        self.assertIsNotNone(payload["not_before"])
        self.assertIsNotNone(payload["throttled_at"])
        self.assertEqual(payload["_actor"], {"type": "system_job", "ref": "intake.damper"})

        # Zero reporter PII / content words anywhere in the throttle event.
        blob = json.dumps(payload)
        self.assertNotIn("radiator", blob)
        self.assertNotIn("stairwell", blob)
        self.assertNotIn(secret_ref, blob)
        self.assertNotIn("member-secret", blob)
        self.assertEqual(non_fictional_pii(blob), [])

        # Queryable before fold AND deduplicated after fold.
        pre_fold = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(pre_fold), 1)
        self.assertFalse(pre_fold[0]["sealed"])
        self.assertEqual(pre_fold[0]["cause"], "burst_collapse")

        self.store.fold_staging(T1)
        post_fold = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(post_fold), 1)
        self.assertTrue(post_fold[0]["sealed"])
        self.assertIsNotNone(post_fold[0]["seq"])
        self.assertEqual(post_fold[0]["cause"], "burst_collapse")

    def test_lep_burst_collapse_records_burst_cause_distinct_from_cap_despite_no_deferral(self):
        # Accented Spanish non-emergency report -> priority == 'lep_low_confidence'.
        lep_text = "La puerta del edificio oeste no cierra bien hoy en la mañana."
        self.assertEqual(damper.priority_of(lep_text, source_channel="member_web"), "lep_low_confidence")
        self.assertEqual(self._submit(lep_text)["disposition"], "admitted")
        self.assertEqual(self._submit(lep_text)["disposition"], "admitted")

        out = self._submit(lep_text)
        self.assertEqual(out["disposition"], "overflowed")
        # LEP carve-out from deferral stays intact (no starvation).
        self.assertIsNone(self.store.overflow[-1]["not_before"])

        logs = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(logs), 1)
        rec = logs[0]
        self.assertEqual(rec["cause"], "burst_collapse")
        self.assertEqual(rec["priority_lane"], "lep_low_confidence")
        self.assertFalse(rec["deferred"])
        self.assertEqual(rec["deferral_seconds"], 0)
        self.assertIsNone(rec["not_before"])
        self.assertEqual(rec["overflow_id"], out["overflow_id"])
        self.assertNotIn("puerta", json.dumps(rec))
        self.assertNotIn("edificio", json.dumps(rec))

    def test_channel_cap_overflow_writes_durable_throttle_event_and_distinguishes_from_burst(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 2}):
            self.assertEqual(self._submit("First ordinary report on campus.")["disposition"], "admitted")
            self.assertEqual(self._submit("Second ordinary report on campus.")["disposition"], "admitted")
            self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])

            cap_normal = self._submit("Third ordinary report past cap.")
            cap_emergency = self._submit("There is a fire near the south stairs.")
            self.assertEqual(cap_normal["disposition"], "overflowed")
            self.assertEqual(cap_emergency["disposition"], "overflowed")

        logs = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(logs), 2)
        by_oid = {row["overflow_id"]: row for row in logs}
        self.assertEqual(by_oid[cap_normal["overflow_id"]]["cause"], "channel_cap")
        self.assertEqual(by_oid[cap_normal["overflow_id"]]["priority_lane"], "normal")
        self.assertFalse(by_oid[cap_normal["overflow_id"]]["deferred"])
        self.assertEqual(by_oid[cap_normal["overflow_id"]]["deferral_seconds"], 0)
        self.assertIsNone(by_oid[cap_normal["overflow_id"]]["not_before"])

        self.assertEqual(by_oid[cap_emergency["overflow_id"]]["cause"], "channel_cap")
        self.assertEqual(by_oid[cap_emergency["overflow_id"]]["priority_lane"], "tripwire_lexicon")
        self.assertFalse(by_oid[cap_emergency["overflow_id"]]["deferred"])
        self.assertEqual(by_oid[cap_emergency["overflow_id"]]["deferral_seconds"], 0)
        self.assertNotIn("fire", json.dumps(by_oid[cap_emergency["overflow_id"]]))

    def test_throttle_log_and_proof_chain_survive_drain_scrub_and_overflow_purge(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 3}):
            # 2 identical admitted -> 3rd triggers burst_collapse (cap still 3, landed=2, queued=0)
            burst_text = "The locker room door handle is loose."
            self.assertEqual(self._submit(burst_text)["disposition"], "admitted")
            self.assertEqual(self._submit(burst_text)["disposition"], "admitted")
            burst_out = self._submit(burst_text)
            self.assertEqual(burst_out["disposition"], "overflowed")

            # Now landed=2 + queued=1 >= cap=3 -> next distinct submission triggers channel_cap
            cap_out = self._submit("Distinct corridor lighting outage report.")
            self.assertEqual(cap_out["disposition"], "overflowed")

        # Advance clock past burst deferral window so both rows are claimable.
        self.store.advance(damper.BURST["window_seconds"] + 5)
        self.store.fold_staging(T1)

        drained = damper.drain_overflow(self.conn, tenant_id=T1, source_channel="member_web", limit=10)
        self.assertEqual(len(drained), 2)

        # Ruling 160 / PR #2366: drained overflow payload scrubbed strictly to {'source_channel': ...}.
        for row in self.store.overflow:
            self.assertIsNotNone(row["drained_at"])
            self.assertEqual(row["payload"], {"source_channel": "member_web"})

        # Ruling 172 maintenance purge deletes finished overflow rows.
        purged = self.store.purge_finished_overflow()
        self.assertEqual(purged, 2)
        self.assertEqual(self.store.overflow, [])

        # Durable throttle log entries STILL survive scrub + purge!
        logs = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(logs), 2)
        causes_by_oid = {row["overflow_id"]: row["cause"] for row in logs}
        self.assertEqual(causes_by_oid, {
            burst_out["overflow_id"]: "burst_collapse",
            cap_out["overflow_id"]: "channel_cap",
        })

        # Fold drained report.received events: NO conditional `throttle` key is
        # added onto report.received, so card-ledger `payload_keys` remain
        # identical between admitted and drained reports (#675).
        self.store.fold_staging(T1)
        received_by_card = {
            e["card_id"]: e["payload"]
            for e in self.store.events
            if e["literal"] == "report.received"
        }
        drained_by_oid = {d["overflow_id"]: d["card_id"] for d in drained}
        admitted_cards = set(received_by_card) - set(drained_by_oid.values())
        self.assertEqual(len(admitted_cards), 2)
        admitted_keys = sorted(received_by_card[next(iter(admitted_cards))])
        for cid, rcvd in received_by_card.items():
            self.assertNotIn("throttle", rcvd)
            self.assertEqual(
                sorted(rcvd), admitted_keys,
                f"card {cid} report.received keys diverged from admitted web report",
            )

    def test_drained_report_received_has_identical_ledger_projection_to_admitted_report(self):
        """Regression for #675 (`test_B_no_value_links_one_persons_acts`):
        `console/ledger.py::_entry()` projects every `report.received` entry
        including `payload_keys=sorted(payload)`. Throttling must NEVER alter
        `report.received` keys on either `member_web` or `member_sms`, so
        admitted and throttled-then-drained reports project identically."""
        def _ledger_projection(card_id: str) -> dict:
            [ev] = [
                e for e in self.store.events
                if e["card_id"] == card_id and e["literal"] == "report.received"
            ]
            entry = console_ledger._entry(ev).model_dump()
            return {
                k: v for k, v in entry.items()
                if k not in ("event_id", "seq", "recorded_at")
            }

        # Web: directly admitted, burst-collapsed, and cap-overflowed reports.
        web_admitted = self._submit(
            "West lounge light fixture flickers.",
            channel="member_web", ref="member-a@example.edu",
        )
        self.assertEqual(web_admitted["disposition"], "admitted")
        self.assertEqual(
            self._submit(
                "West lounge light fixture flickers.",
                channel="member_web", ref="member-b@example.edu",
            )["disposition"],
            "admitted",
        )
        web_burst = self._submit(
            "West lounge light fixture flickers.",
            channel="member_web", ref="member-c@example.edu",
        )
        self.assertEqual(web_burst["disposition"], "overflowed")
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            web_cap = self._submit(
                "East hall staircase railing is loose.",
                channel="member_web", ref="member-d@example.edu",
            )
            self.assertEqual(web_cap["disposition"], "overflowed")

        # SMS: directly admitted and cap-overflowed reports (dialable fictional numbers).
        sms_admitted = self._submit(
            "Annex north door latch sticks.",
            channel="member_sms", ref="+12015550141",
        )
        self.assertEqual(sms_admitted["disposition"], "admitted")
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            sms_cap = self._submit(
                "Annex loading dock gate is jammed.",
                channel="member_sms", ref="+12015550143",
            )
            self.assertEqual(sms_cap["disposition"], "overflowed")

        # Drain both channels and fold everything into spine.events.
        self.store.advance(damper.BURST["window_seconds"] + 5)
        drained_web = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=10
        )
        drained_sms = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_sms", limit=10
        )
        self.assertEqual(len(drained_web), 2)
        self.assertEqual(len(drained_sms), 1)
        self.store.fold_staging(T1)

        # All web projections (admitted + burst-drained + cap-drained) are identical.
        web_projs = [
            _ledger_projection(web_admitted["card_id"]),
            *[_ledger_projection(d["card_id"]) for d in drained_web],
        ]
        self.assertTrue(
            all(p == web_projs[0] for p in web_projs),
            f"web ledger projections diverged: {web_projs}",
        )
        self.assertIsNone(web_projs[0]["actor_ref"])
        self.assertEqual(web_projs[0]["actor_kind"], "member")

        # All SMS projections (admitted + cap-drained) are identical.
        sms_projs = [
            _ledger_projection(sms_admitted["card_id"]),
            _ledger_projection(drained_sms[0]["card_id"]),
        ]
        self.assertEqual(sms_projs[0], sms_projs[1])
        self.assertIsNone(sms_projs[0]["actor_ref"])
        self.assertEqual(sms_projs[0]["actor_kind"], "member")

        # Durable throttle log still captured all 3 throttles cleanly.
        logs = damper.read_throttle_log(self.conn, tenant_id=T1, limit=20)
        self.assertEqual(
            {r["overflow_id"]: r["cause"] for r in logs},
            {
                web_burst["overflow_id"]: "burst_collapse",
                web_cap["overflow_id"]: "channel_cap",
                sms_cap["overflow_id"]: "channel_cap",
            },
        )

    def test_non_throttled_admissions_write_zero_throttle_logs(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 4}):
            # 3 identical emergency reports under cap: carved out of burst throttle -> all admitted.
            for _ in range(3):
                out = self._submit("There is a fire in the east stairwell.")
                self.assertEqual(out["disposition"], "admitted")
            # Verified tier report even after cap is reached -> admitted without throttle.
            out_auth = self._submit(
                "Routine hallway bulb check.",
                tier="authenticated_member",
            )
            self.assertEqual(out_auth["disposition"], "admitted")

        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1), [])
        throttle_staged = [
            s for s in self.store.event_staging
            if s["literal"] == damper.THROTTLE_EVENT_LITERAL
        ]
        self.assertEqual(throttle_staged, [])

    def test_multi_tenant_isolation_and_assert_session_tenant_fail_closed(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            out = self._submit("Queued under tenant one.", tenant_id=T1)
            self.assertEqual(out["disposition"], "overflowed")
        self.store.fold_staging(T1)

        # Tenant T2 sees 0 rows from T1.
        self.store.set_tenant(T2)
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T2), [])

        # Mismatched tenant_id vs session GUC fails closed on BOTH read and write.
        with self.assertRaises(ValueError):
            damper.read_throttle_log(self.conn, tenant_id=T1)
        with self.assertRaises(ValueError):
            self._submit("Cross-tenant write attempt.", tenant_id=T1)

        # Unset app.tenant_id fails closed naming the missing setting.
        self.store.set_tenant(None)
        with self.assertRaises(ValueError) as read_err:
            damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertIn("app.tenant_id", str(read_err.exception))
        with self.assertRaises(ValueError) as write_err:
            self._submit("Unset GUC write attempt.", tenant_id=T1)
        self.assertIn("app.tenant_id", str(write_err.exception))

    def test_uppercase_tenant_id_canonicalizes_advisory_lock_and_throttle_log_queries(self):
        mixed = "00000000-0000-4000-8000-0000000000AB"
        canonical = mixed.lower()
        self.store.set_tenant(canonical)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            out_lower = self._submit("Lowercase tenant report.", tenant_id=canonical)
            out_upper = self._submit("Uppercase tenant report.", tenant_id=mixed)
        self.assertEqual(out_lower["disposition"], "overflowed")
        self.assertEqual(out_upper["disposition"], "overflowed")
        # Both calls must serialize on the EXACT SAME advisory lock key.
        self.assertEqual(
            self.store.lock_keys,
            [f"{canonical}:member_web", f"{canonical}:member_web"],
        )
        # Reading with uppercase or lowercase UUID returns both throttle entries.
        logs_upper = damper.read_throttle_log(self.conn, tenant_id=mixed, limit=10)
        logs_lower = damper.read_throttle_log(self.conn, tenant_id=canonical, limit=10)
        self.assertEqual(
            {r["overflow_id"] for r in logs_upper},
            {out_lower["overflow_id"], out_upper["overflow_id"]},
        )
        self.assertEqual(logs_upper, logs_lower)

    def test_build_throttle_payload_rejects_invalid_inputs_and_never_accepts_pii(self):
        oid = str(uuid.uuid4())
        t_nb = datetime(2026, 12, 7, 12, 1, 0, tzinfo=timezone.utc)
        base = dict(
            cause="channel_cap",
            channel="member_web",
            priority_lane="normal",
            deferred=False,
            deferral_seconds=0,
            window_seconds=60,
            overflow_id=oid,
            not_before=None,
            throttled_at=self.t0,
        )
        for overrides in (
            {"cause": "invented_cause"},
            {"channel": "unknown_channel"},
            {"priority_lane": "bogus_lane"},
            {"deferred": "yes"},
            {"deferral_seconds": -1},
            {"deferral_seconds": True},
            {"window_seconds": 0},
            {"window_seconds": True},
            {"window_seconds": 86400 * 365 + 1},
            {"overflow_id": "not-a-uuid"},
            {"overflow_id": None},
            {"deferred": True, "deferral_seconds": 60, "not_before": "not-an-iso-time"},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    damper._build_throttle_payload(**{**base, **overrides})

        built = damper._build_throttle_payload(
            cause="burst_collapse",
            channel="member_web",
            priority_lane="normal",
            deferred=True,
            deferral_seconds=60,
            window_seconds=60,
            overflow_id=oid,
            not_before=t_nb,
            throttled_at=self.t0,
        )
        self.assertEqual(
            set(built),
            {
                "scope", "window", "cause", "channel", "priority_lane",
                "deferred", "deferral_seconds", "overflow_id",
                "not_before", "throttled_at", "_actor",
            },
        )
        self.assertEqual(built["_actor"], {"type": "system_job", "ref": "intake.damper"})

    def test_sms_burst_collapse_never_logs_phone_number_and_legacy_row_drains_cleanly(self):
        phone = "+12015550142"
        sms_text = "The parking gate keypad blinks red on level two."
        # The logged row holds two ids. Random ones hold "0142" by chance about
        # once in 2,300 runs, so this test issues every id itself, a plain count
        # that does not reach the number's ending. The search below still covers
        # the whole row, ids included: an id built from the number is a leak
        # like any other.
        issued: list[str] = []

        def next_id() -> uuid.UUID:
            made = uuid.UUID(f"aaaaaaaa-aaaa-4aaa-8aaa-{len(issued) + 0xb00000000000:012x}")
            issued.append(str(made))
            return made

        ids = mock.patch.object(uuid, "uuid4", next_id)
        ids.start()
        self.addCleanup(ids.stop)
        self.assertEqual(
            self._submit(sms_text, channel="member_sms", ref=phone)["disposition"],
            "admitted",
        )
        self.assertEqual(
            self._submit(sms_text, channel="member_sms", ref=phone)["disposition"],
            "admitted",
        )
        out = self._submit(sms_text, channel="member_sms", ref=phone)
        self.assertEqual(out["disposition"], "overflowed")

        logs = damper.read_throttle_log(self.conn, tenant_id=T1)
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["cause"], "burst_collapse")
        self.assertEqual(logs[0]["channel"], "member_sms")
        blob = json.dumps(logs[0])
        self.assertNotIn(phone, blob)
        self.assertNotIn(phone.lstrip("+"), blob)
        local, last = phone[-7:], phone[-4:]
        for ending in (local, f"{local[:3]}-{last}", last):
            self.assertNotIn(ending, blob)
        for field in ("id", "overflow_id"):
            self.assertIn(logs[0][field], issued)
        self.assertNotIn("keypad", blob)
        self.assertEqual(non_fictional_pii(blob), [])

        # Legacy overflow row drains cleanly with unchanged report.received keys.
        legacy_oid = uuid.uuid4()
        self.store.overflow.append({
            "overflow_id": legacy_oid,
            "tenant_id": T1,
            "payload": {
                "source_channel": "member_web",
                "reporter_ref": "member-legacy@example.edu",
                "verification_tier": "unverified",
                "content_text": "Pre-upgrade queued report about a bench.",
                "provenance": {"source": "member_web", "chain": "direct"},
            },
            "source_channel": "member_web",
            "priority": "normal",
            "enqueued_at": self.t0,
            "not_before": None,
            "drained_at": None,
        })
        drained = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=5
        )
        self.assertEqual(len(drained), 1)
        self.assertEqual(drained[0]["overflow_id"], str(legacy_oid))
        staged_legacy = [
            s["payload"] for s in self.store.event_staging
            if s["card_id"] == drained[0]["card_id"] and s["literal"] == "report.received"
        ][0]
        self.assertNotIn("throttle", staged_legacy)

    def test_timestamp_normalizer_rejects_control_chars_week_dates_bad_separators_and_non_datetimes(self):
        class _FakeIsoObj:
            def isoformat(self):
                return "2026-12-07T12:01:00+00:00\x00"

        bad_timestamps = (
            "2026-12-07T12:01:00+00:00\x00",
            "2026-12-07T12:01:00+00:00\n",
            "2026-12-07T12:01:00+00:00\r",
            "2026-12-07T12:01:00+00:00\x1b",
            "2026-W31-5",
            "2026-12-07X12:01:00+00:00",
            "2026-12-07T12:01:00",
            datetime(2026, 12, 7, 12, 1, 0),  # naive datetime
            12345,
            _FakeIsoObj(),
        )
        oid = str(uuid.uuid4())
        valid_nb = datetime(2026, 12, 7, 12, 1, 0, tzinfo=timezone.utc)
        for bad in bad_timestamps:
            with self.subTest(field="not_before", bad=bad):
                with self.assertRaises(ValueError):
                    damper._build_throttle_payload(
                        cause="burst_collapse",
                        channel="member_web",
                        priority_lane="normal",
                        deferred=True,
                        deferral_seconds=60,
                        window_seconds=60,
                        overflow_id=oid,
                        not_before=bad,
                        throttled_at=self.t0,
                    )
            with self.subTest(field="throttled_at", bad=bad):
                with self.assertRaises(ValueError):
                    damper._build_throttle_payload(
                        cause="burst_collapse",
                        channel="member_web",
                        priority_lane="normal",
                        deferred=True,
                        deferral_seconds=60,
                        window_seconds=60,
                        overflow_id=oid,
                        not_before=valid_nb,
                        throttled_at=bad,
                    )

        # Space separator + Z suffix canonicalizes to parsed.isoformat().
        non_canonical = "2026-12-07 12:01:00Z"
        expected_canonical = "2026-12-07T12:01:00+00:00"
        built = damper._build_throttle_payload(
            cause="burst_collapse",
            channel="member_web",
            priority_lane="normal",
            deferred=True,
            deferral_seconds=60,
            window_seconds=60,
            overflow_id=oid,
            not_before=non_canonical,
            throttled_at=non_canonical,
        )
        self.assertEqual(built["not_before"], expected_canonical)
        self.assertEqual(built["throttled_at"], expected_canonical)

    def test_deferral_contradictions_and_unbounded_deferral_seconds_refused(self):
        oid = str(uuid.uuid4())
        t_nb = datetime(2026, 12, 7, 12, 1, 0, tzinfo=timezone.utc)
        max_secs = 86400 * 365
        bad_cases = (
            ("not_deferred_nonzero_secs", False, 999, None),
            ("not_deferred_with_not_before", False, 0, t_nb),
            ("deferred_zero_secs", True, 0, t_nb),
            ("deferred_without_not_before", True, 60, None),
            ("huge_deferral_seconds", True, 10 ** 5000, t_nb),
            ("above_max_deferral_seconds", True, max_secs + 1, t_nb),
        )
        for label, deferred, secs, nb in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    damper._build_throttle_payload(
                        cause="burst_collapse",
                        channel="member_web",
                        priority_lane="normal",
                        deferred=deferred,
                        deferral_seconds=secs,
                        window_seconds=60,
                        overflow_id=oid,
                        not_before=nb,
                    )

        # Upper boundary (exactly 365 days) is accepted cleanly.
        ok = damper._build_throttle_payload(
            cause="burst_collapse",
            channel="member_web",
            priority_lane="normal",
            deferred=True,
            deferral_seconds=max_secs,
            window_seconds=60,
            overflow_id=oid,
            not_before=t_nb,
        )
        self.assertEqual(ok["deferral_seconds"], max_secs)

    def test_read_throttle_log_bounds_limit_excludes_quarantined_and_orders_deterministically(self):
        for bad_limit in (0, -1, 10001, True, False, "10"):
            with self.subTest(bad_limit=bad_limit):
                with self.assertRaises(ValueError):
                    damper.read_throttle_log(self.conn, tenant_id=T1, limit=bad_limit)
        # Upper boundary 10000 is allowed.
        self.assertEqual(damper.read_throttle_log(self.conn, tenant_id=T1, limit=10000), [])

        # Stage three throttles at the EXACT same timestamp (self.t0) to test tie-breaking
        # and quarantine exclusion.
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            o1 = self._submit("Tie-break report one.")
            o2 = self._submit("Tie-break report two.")
            o3 = self._submit("Tie-break report three.")

        staged = [
            s for s in self.store.event_staging
            if s["literal"] == damper.THROTTLE_EVENT_LITERAL
        ]
        self.assertEqual(len(staged), 3)
        # Quarantine the middle staged row; read_throttle_log must exclude it.
        self.store.quarantine.append({
            "tenant_id": T1,
            "staging_row": {"staging_id": staged[1]["staging_id"]},
            "reason": "fictional quarantine probe",
        })
        logs = damper.read_throttle_log(self.conn, tenant_id=T1, limit=10)
        self.assertEqual(
            [row["overflow_id"] for row in logs],
            [o3["overflow_id"], o1["overflow_id"]],
            "quarantined staged row must be excluded and ties ordered deterministically newest-first",
        )


if __name__ == "__main__":
    unittest.main()
