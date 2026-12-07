"""Issue #2368 · Ruling 165 durable throttle logging for `intake/damper.py`.

Zero-DB unit tests driving the public entry points (`damper.submit_report`,
`damper.drain_overflow`, `damper.read_throttle_log`, `intake.intake_report`)
through a deterministic in-memory store with an injected clock (never wall
clock), verifying:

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
   `spine.intake_overflow` rows; drained `report.received` events also seal
   non-PII `throttle` metadata into the card's own proof chain.
3. Non-throttled admissions write 0 throttle log entries and carry no
   `throttle` key on `report.received`.
4. Multi-tenant isolation (`T1` vs `T2`) and `assert_session_tenant`
   fail-closed behavior on unset or mismatched `app.tenant_id`.
5. `intake_report(..., throttle=...)` enforces a strict non-PII allowlist and
   rejects malformed throttle metadata.

Fictional campus identities and 555-01xx numbers only (`example.edu`).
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
        self._seq = 0
        self._staging_seq = 0

    def advance(self, seconds: int) -> None:
        self.now = self.now + timedelta(seconds=seconds)

    def set_tenant(self, tenant_id: str | None) -> None:
        self.guc_tenant = tenant_id

    def fold_staging(self, tenant_id: str) -> int:
        """Minimal faithful fold enforcing 0127 card_scope for card-free rows."""
        sealed = 0
        for row in self.event_staging:
            if row["tenant_id"] != tenant_id or row["folded"]:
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

    def _rls_ok(self, tenant_id: str) -> bool:
        return (
            self.store.guc_tenant is not None
            and str(self.store.guc_tenant).lower() == str(tenant_id).lower()
        )

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        ql = q.lower()
        self._rows = []
        self.rowcount = 0

        if "current_setting('app.tenant_id', true)" in ql:
            self._rows = [(self.store.guc_tenant or "",)]
            return

        if ql == "select spine.current_tenant()":
            val = uuid.UUID(self.store.guc_tenant) if self.store.guc_tenant else None
            self._rows = [(val,)]
            return

        if "pg_advisory_xact_lock" in ql:
            self._rows = [(None,)]
            return

        if ql.startswith("select count(*) from spine.reports"):
            tenant_id, source_channel, secs = params
            cutoff = self.store.now - timedelta(seconds=secs)
            n = sum(
                1 for r in self.store.reports
                if r["tenant_id"] == tenant_id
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
                if a["tenant_id"] == tenant_id
                and self._rls_ok(a["tenant_id"])
                and a["created_at"] > cutoff
            )
            self._rows = [(n,)]
            return

        if "from (select 1 from spine.intake_overflow" in ql:
            tenant_id, cap = params
            n = sum(
                1 for r in self.store.overflow
                if r["tenant_id"] == tenant_id
                and self._rls_ok(r["tenant_id"])
                and r["drained_at"] is None
            )
            self._rows = [(min(n, cap),)]
            return

        if ql.startswith("insert into intake_meta.content_keys"):
            tenant_id, source_channel, key, secs_ins, secs_upd = params
            k = (tenant_id, source_channel, bytes(key))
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
            self._rows = [(rid,)]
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
            tenant_id, source_channel = params
            eligible = [
                r for r in self.store.overflow
                if r["tenant_id"] == tenant_id
                and self._rls_ok(r["tenant_id"])
                and r["source_channel"] == source_channel
                and r["drained_at"] is None
                and (r["not_before"] is None or r["not_before"] <= self.store.now)
            ]
            eligible.sort(
                key=lambda r: (PRIORITY_RANK.get(r["priority"], 99), r["enqueued_at"])
            )
            if eligible:
                r = eligible[0]
                if "enqueued_at, not_before" in ql:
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
                    r["tenant_id"] == tenant_id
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
                if q["tenant_id"] == t_st and self._rls_ok(q["tenant_id"])
            }
            include_staging_seq = "staging_seq" in ql
            found = []
            for e in self.store.events:
                if (
                    e["tenant_id"] == t_ev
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
                    s["tenant_id"] == t_st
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


class _FakeConn:
    def __init__(self, store: _FakeStore):
        self.store = store
        self.autocommit = True

    def cursor(self):
        return _FakeCursor(self.store)

    @contextlib.contextmanager
    def transaction(self):
        yield


class DamperThrottleLogUnitTest(unittest.TestCase):
    def setUp(self):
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
        secret_ref = "member-secret-555-0142@example.edu"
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
        self.assertNotIn("555-0142", blob)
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

        # Drained report.received events ALSO carry non-PII throttle metadata into the proof chain.
        self.store.fold_staging(T1)
        received_by_card = {
            e["card_id"]: e["payload"]
            for e in self.store.events
            if e["literal"] == "report.received"
        }
        drained_by_oid = {d["overflow_id"]: d["card_id"] for d in drained}
        burst_rcvd = received_by_card[drained_by_oid[burst_out["overflow_id"]]]
        cap_rcvd = received_by_card[drained_by_oid[cap_out["overflow_id"]]]

        self.assertEqual(burst_rcvd["throttle"]["cause"], "burst_collapse")
        self.assertTrue(burst_rcvd["throttle"]["deferred"])
        self.assertEqual(burst_rcvd["throttle"]["deferral_seconds"], damper.BURST["window_seconds"])
        self.assertEqual(burst_rcvd["throttle"]["overflow_id"], burst_out["overflow_id"])
        self.assertNotIn("locker", json.dumps(burst_rcvd["throttle"]))

        self.assertEqual(cap_rcvd["throttle"]["cause"], "channel_cap")
        self.assertFalse(cap_rcvd["throttle"]["deferred"])
        self.assertEqual(cap_rcvd["throttle"]["deferral_seconds"], 0)
        self.assertEqual(cap_rcvd["throttle"]["overflow_id"], cap_out["overflow_id"])
        self.assertNotIn("corridor", json.dumps(cap_rcvd["throttle"]))

        # Earlier admitted reports carry NO throttle key.
        admitted_cards = set(received_by_card) - set(drained_by_oid.values())
        self.assertEqual(len(admitted_cards), 2)
        for cid in admitted_cards:
            self.assertNotIn("throttle", received_by_card[cid])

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

    def test_intake_report_rejects_invalid_or_pii_laden_throttle_metadata(self):
        base_kw = dict(
            conn=self.conn,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-valid@example.edu",
            verification_tier="unverified",
            content_text="Ordinary campus bench needs a bolt.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        for bad in (
            "not-a-dict",
            {"cause": "invented_cause", "deferred": False, "deferral_seconds": 0},
            {"cause": "channel_cap", "deferred": "yes", "deferral_seconds": 0},
            {"cause": "channel_cap", "deferred": False, "deferral_seconds": -1},
            {"cause": "channel_cap", "deferred": False, "deferral_seconds": True},
            {"cause": "channel_cap", "deferred": False, "deferral_seconds": 0, "overflow_id": "not-a-uuid"},
            {"cause": "channel_cap", "deferred": False, "deferral_seconds": 0, "not_before": "not-an-iso-time"},
            {"cause": "channel_cap", "deferred": False, "deferral_seconds": 0, "priority_lane": "bogus_lane"},
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    intake.intake_report(**base_kw, throttle=bad)

        # Extra unallowlisted keys (e.g. accidental PII) are stripped by strict allowlist.
        oid = str(uuid.uuid4())
        out = intake.intake_report(
            **base_kw,
            throttle={
                "cause": "burst_collapse",
                "priority_lane": "normal",
                "deferred": True,
                "deferral_seconds": 60,
                "overflow_id": oid,
                "reporter_ref": "leaked-contact@example.edu",
                "content_text": "leaked body text",
            },
        )
        staged = [
            s["payload"] for s in self.store.event_staging
            if s["card_id"] == out["card_id"] and s["literal"] == "report.received"
        ][0]
        self.assertEqual(
            staged["throttle"],
            {
                "cause": "burst_collapse",
                "channel": "member_web",
                "priority_lane": "normal",
                "deferred": True,
                "deferral_seconds": 60,
                "overflow_id": oid,
            },
        )

    def test_sms_burst_collapse_never_logs_phone_number_and_legacy_row_drains_cleanly(self):
        phone = "+1-555-0142"
        sms_text = "The parking gate keypad blinks red on level two."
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
        self.assertNotIn("555-0142", blob)
        self.assertNotIn("keypad", blob)
        self.assertEqual(non_fictional_pii(blob), [])

        # Legacy overflow row (no `throttle` key in payload) drains cleanly with no invented cause.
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
        base_intake = dict(
            conn=self.conn,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-ts@example.edu",
            verification_tier="unverified",
            content_text="Ordinary campus bench needs paint.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        oid = str(uuid.uuid4())
        for bad in bad_timestamps:
            for field in ("not_before", "throttled_at"):
                with self.subTest(target="intake_report", field=field, bad=bad):
                    with self.assertRaises(ValueError):
                        intake.intake_report(
                            **base_intake,
                            throttle={
                                "cause": "burst_collapse",
                                "deferred": True,
                                "deferral_seconds": 60,
                                "overflow_id": oid,
                                field: bad,
                            },
                        )
                with self.subTest(target="damper_payload", field=field, bad=bad):
                    with self.assertRaises(ValueError):
                        damper._build_throttle_payload(
                            cause="burst_collapse",
                            channel="member_web",
                            priority_lane="normal",
                            deferred=True,
                            deferral_seconds=60,
                            window_seconds=60,
                            overflow_id=oid,
                            **{field: bad},
                        )

        # Space separator + Z suffix canonicalizes to parsed.isoformat() in both paths.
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

        out = intake.intake_report(
            **base_intake,
            throttle={
                "cause": "burst_collapse",
                "deferred": True,
                "deferral_seconds": 60,
                "overflow_id": oid,
                "not_before": non_canonical,
                "throttled_at": non_canonical,
            },
        )
        staged = [
            s["payload"] for s in self.store.event_staging
            if s["card_id"] == out["card_id"] and s["literal"] == "report.received"
        ][0]
        self.assertEqual(staged["throttle"]["not_before"], expected_canonical)
        self.assertEqual(staged["throttle"]["throttled_at"], expected_canonical)

    def test_deferral_contradictions_and_unbounded_deferral_seconds_refused(self):
        oid = str(uuid.uuid4())
        t_nb = datetime(2026, 12, 7, 12, 1, 0, tzinfo=timezone.utc)
        max_secs = 86400 * 365
        bad_cases = (
            ("not_deferred_nonzero_secs", False, 999, None),
            ("not_deferred_with_not_before", False, 0, t_nb),
            ("deferred_zero_secs", True, 0, t_nb),
            ("huge_deferral_seconds", True, 10 ** 5000, t_nb),
            ("above_max_deferral_seconds", True, max_secs + 1, t_nb),
        )
        base_intake = dict(
            conn=self.conn,
            tenant_id=T1,
            source_channel="member_web",
            reporter_ref="member-def@example.edu",
            verification_tier="unverified",
            content_text="Ordinary campus sign is tilted.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        for label, deferred, secs, nb in bad_cases:
            with self.subTest(target="intake_report", case=label):
                with self.assertRaises(ValueError):
                    intake.intake_report(
                        **base_intake,
                        throttle={
                            "cause": "burst_collapse",
                            "deferred": deferred,
                            "deferral_seconds": secs,
                            "overflow_id": oid,
                            "not_before": nb,
                        },
                    )
            with self.subTest(target="damper_payload", case=label):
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
