"""Phase 3 [P1] Automatic Harm-Risk Paging Triggers — zero-DB unit & wiring witnesses.

Drives `packages.spine.harm_risk_paging` through its public entry points and
verifies every failure mode from the kill table without requiring a live
PostgreSQL server:
  1. Class A signals: circuit-breaker open (`breaker_open`) and sustained model
     confidence collapse (`model_confidence_collapse`), including min-sample
     floor, U5 structural skip exclusion, and window bounds.
  2. Class B signals: active global/campus send freeze (`notify_send_freeze`,
     fail-closed on missing/malformed global policy), blast-radius cap /
     aggregate hold anomaly (`notify_cap_anomaly`, fail-closed on missing or
     malformed cap), and dead-letter / stranded-delivery surge
     (`notify_dead_letter_surge`).
  3. Idempotence, ongoing-episode deduplication, distinct-condition concurrency,
     resolved-then-reopened immediate re-paging, and per-signal storm bounding.
  4. Strict explicit UTC `now` clock enforcement (no naive datetimes, AST scan
     verifying zero hidden `datetime.now()` / `time.time()` calls).
  5. Strict zero-PII enforcement on metrics and page payloads.
  6. Per-detector failure isolation (one failing detector never suppresses
     sibling detectors and never falsely resolves open episodes).
  7. Unconfigured on-call contact and unconfigured on-call roster explicit
     recording (never silent drop) + automatic catch-up page once configured.
  8. Tenant isolation across two fictional campuses and non-canonical UUIDs.
  9. End-to-end wiring through `paging.sweep_pages` (any-hour, window-blind
     for harm-risk) and `worker.beat(...)` -> `page_delivery.beat(...)`.
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import DEFAULT, MagicMock, patch

import psycopg  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import harm_risk_paging as hrp  # noqa: E402
from packages.spine import page_delivery, paging, worker  # noqa: E402

T1 = "00000000-0000-4000-8000-0000000001a1"
T1_UPPER = "00000000-0000-4000-8000-0000000001A1"
T2 = "00000000-0000-4000-8000-0000000002b2"
NOW = datetime(2026, 12, 7, 14, 0, 0, tzinfo=timezone.utc)
ONCALL_CONTACT = ("warden-kofi", "seam")
AFTER_HOURS = lambda _now: "after_hours"  # noqa: E731
BUSINESS_HOURS = lambda _now: "business_hours"  # noqa: E731


class _InMemoryHarmRiskDB:
    """In-memory multi-tenant state backing a fake psycopg connection for
    zero-DB end-to-end testing of `harm_risk_paging` + `paging` + `worker`."""

    def __init__(self, *, session_tenant: str = T1):
        self.closed = False
        self.autocommit = True
        self.info = SimpleNamespace(
            transaction_status=psycopg.pq.TransactionStatus.IDLE
        )
        self.session_tenant = session_tenant
        # Global tables
        self.provider_health: list[tuple[str, datetime | None, list]] = []
        self.send_policy: dict[str, tuple[object, datetime]] = {
            "global_send_freeze": ({"frozen": False}, NOW - timedelta(hours=2)),
            "blast_radius_cap": ({"cap": 150}, NOW - timedelta(hours=2)),
            "oncall_page_ack": ({"minutes": 15}, NOW - timedelta(hours=2)),
        }
        # Tenant-scoped tables keyed by canonical tenant_id
        self.ai_runs: dict[str, list[dict]] = {}
        self.tenant_freeze: dict[str, tuple[bool, datetime]] = {}
        self.cap_anomalies: dict[str, tuple[int, int, int]] = {}
        self.outbox_stats: dict[str, tuple[int, int, int]] = {}
        self.delivery_stats: dict[str, tuple[int, int, int]] = {}
        self.oncall_contacts: dict[str, tuple[str, str]] = {T1: ONCALL_CONTACT}
        self.oncall_roster: dict[str, list[tuple[int, str, str, str]]] = {
            T1: [(1, "primary", "warden-kofi", "+12015550171")],
        }
        # Mutable durable ledgers
        self.episodes: list[dict] = []
        self.pages: list[dict] = []
        self.event_staging: list[dict] = []
        self.fail_on_query_substring: str | None = None

    def transaction(self):
        return _NoopCtx()

    def cursor(self):
        return _FakeCursor(self)


class _NoopCtx:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _FakeCursor:
    def __init__(self, db: _InMemoryHarmRiskDB):
        self.db = db
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        rows, self._rows = list(self._rows), []
        return rows

    def execute(self, sql: str, params=None):
        sql_norm = " ".join(sql.split())
        if (self.db.fail_on_query_substring
                and self.db.fail_on_query_substring in sql_norm):
            raise RuntimeError(
                f"simulated detector failure on {self.db.fail_on_query_substring}")

        if sql_norm == "SELECT spine.current_tenant()":
            self._rows = [(self.db.session_tenant,)]
            return

        if "FROM spine.send_policy WHERE policy_key = 'oncall_page_ack'" in sql_norm:
            entry = self.db.send_policy.get("oncall_page_ack")
            self._rows = [(entry[0],)] if entry is not None else []
            return

        if "FROM spine.oncall_contacts WHERE tenant_id = %s" in sql_norm:
            tid = str(params[0]).lower()
            c = self.db.oncall_contacts.get(tid)
            self._rows = [c] if c is not None else []
            return

        if "FROM spine.oncall_roster" in sql_norm and "slot = 'backup'" in sql_norm:
            tid = str(params["t"] if isinstance(params, dict) else params[0]).lower()
            all_rows = self.db.oncall_roster.get(tid, [])
            if not all_rows:
                self._rows = []
                return
            max_rev = max(r[0] for r in all_rows)
            backups = [r for r in all_rows if r[0] == max_rev and r[1] == "backup"]
            self._rows = [(1,)] if backups else []
            return

        if "FROM spine.oncall_roster" in sql_norm and "slot = 'primary'" in sql_norm:
            tid = str(params[0]).lower()
            rows = [r for r in self.db.oncall_roster.get(tid, []) if r[1] == "primary"]
            rows.sort(key=lambda r: r[0], reverse=True)
            self._rows = [(rows[0][0],)] if rows else []
            return

        if "FROM spine.provider_health" in sql_norm:
            rows = sorted(self.db.provider_health, key=lambda r: r[0])
            if "opened_at IS NOT NULL AS is_open" in sql_norm:
                out_rows = []
                for provider, opened_at, outcomes in rows:
                    is_open = opened_at is not None
                    if opened_at in ("infinity", "-infinity", "bc"):
                        safe_opened = None
                    else:
                        safe_opened = opened_at
                    out_rows.append((provider, is_open, safe_opened, outcomes))
                self._rows = out_rows
            else:
                self._rows = rows
            return

        if "FROM spine.ai_runs" in sql_norm:
            tid = str(params["t"]).lower()
            since = params["since"]
            now = params["now"]
            floor = params["floor"]
            runs = [
                r for r in self.db.ai_runs.get(tid, [])
                if since <= r["created_at"] <= now
                and r.get("failure_kind", "") != "no_recall_producer"
            ]
            total = len(runs)
            low = sum(
                1 for r in runs
                if r.get("confidence") is None or r["confidence"] < floor
            )
            abstained = sum(1 for r in runs if bool(r.get("abstained", False)))
            collapsed = sum(
                1 for r in runs
                if r.get("confidence") is None
                or r["confidence"] < floor
                or bool(r.get("abstained", False))
            )
            confs = [r["confidence"] for r in runs if r.get("confidence") is not None]
            min_conf = min(confs) if confs else None
            self._rows = [(total, low, abstained, collapsed, min_conf)]
            return

        if "FROM spine.send_policy WHERE policy_key = 'global_send_freeze'" in sql_norm:
            entry = self.db.send_policy.get("global_send_freeze")
            if entry is None:
                self._rows = []
            else:
                g_val, g_since = entry
                if g_since in ("infinity", "-infinity", "bc"):
                    if "pg_catalog.isfinite(updated_at)" not in sql_norm:
                        raise psycopg.DataError("non-finite updated_at in send_policy")
                    g_since = None
                self._rows = [(g_val, g_since)]
            return

        if "FROM spine.tenant_send_freeze" in sql_norm:
            tid = str(params[0]).lower()
            entry = self.db.tenant_freeze.get(tid)
            if entry is None:
                self._rows = []
            else:
                c_frozen, c_since = entry
                if c_since in ("infinity", "-infinity", "bc"):
                    if "pg_catalog.isfinite(updated_at)" not in sql_norm:
                        raise psycopg.DataError("non-finite updated_at in tenant_send_freeze")
                    c_since = None
                self._rows = [(c_frozen, c_since)]
            return

        if "FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'" in sql_norm:
            entry = self.db.send_policy.get("blast_radius_cap")
            self._rows = [(entry[0],)] if entry is not None else []
            return

        if "FROM spine.notices n" in sql_norm and "impact_snapshots" in sql_norm:
            tid = str(params["t"]).lower()
            self._rows = [self.db.cap_anomalies.get(tid, (0, 0, 0))]
            return

        if "FROM spine.outbox" in sql_norm:
            tid = str(params["t"]).lower()
            self._rows = [self.db.outbox_stats.get(tid, (0, 0, 0))]
            return

        if "FROM spine.delivery_projections" in sql_norm:
            tid = str(params["t"]).lower()
            self._rows = [self.db.delivery_stats.get(tid, (0, 0, 0))]
            return

        if ("SELECT episode_id, signal_class, signal_kind, dedup_key, "
                "opened_at, page_id, suppression_reason, observation_count "
                "FROM spine.harm_risk_episodes") in sql_norm:
            tid = str(params["t"]).lower()
            kinds = set(params["kinds"])
            self._rows = [
                (
                    e["episode_id"],
                    e["signal_class"],
                    e["signal_kind"],
                    e["dedup_key"],
                    e["opened_at"],
                    e["page_id"],
                    e["suppression_reason"],
                    e["observation_count"],
                )
                for e in self.db.episodes
                if e["tenant_id"] == tid
                and e["resolved_at"] is None
                and e["signal_kind"] in kinds
            ]
            return

        if "SELECT count(*) FROM spine.harm_risk_episodes" in sql_norm:
            tid = str(params["t"]).lower()
            kind = params["kind"]
            since = params["since"]
            now = params.get("now")
            if "paged_at IS NOT NULL" in sql_norm:
                bounded_upper = "paged_at <= %(now)s" in sql_norm
                cnt = sum(
                    1 for e in self.db.episodes
                    if e["tenant_id"] == tid
                    and e["signal_kind"] == kind
                    and e["paged_at"] is not None
                    and e["paged_at"] >= since
                    and (not bounded_upper or (now is not None and e["paged_at"] <= now))
                )
            else:
                cnt = sum(
                    1 for e in self.db.episodes
                    if e["tenant_id"] == tid
                    and e["signal_kind"] == kind
                    and e["page_id"] is not None
                    and since <= e["opened_at"] <= now
                )
            self._rows = [(cnt,)]
            return

        if sql_norm.startswith("INSERT INTO spine.harm_risk_episodes"):
            tid = str(params["t"]).lower()
            for e in self.db.episodes:
                if (e["tenant_id"] == tid
                        and e["signal_kind"] == params["signal_kind"]
                        and e["dedup_key"] == params["dedup_key"]
                        and e["resolved_at"] is None):
                    self._rows = []
                    return
            eid = str(uuid.uuid4())
            self.db.episodes.append({
                "episode_id": eid,
                "tenant_id": tid,
                "signal_class": params["signal_class"],
                "signal_kind": params["signal_kind"],
                "dedup_key": params["dedup_key"],
                "opened_at": params["now"],
                "last_observed_at": params["now"],
                "resolved_at": None,
                "observation_count": 1,
                "page_id": None,
                "paged_at": None,
                "suppression_reason": params["suppression_reason"],
                "metrics": json.loads(params["metrics"]),
            })
            self._rows = [(eid,)]
            return

        if sql_norm.startswith("UPDATE spine.harm_risk_episodes SET resolved_at ="):
            tid = str(params["t"]).lower()
            eid = str(params["episode_id"])
            for e in self.db.episodes:
                if (e["tenant_id"] == tid
                        and e["episode_id"] == eid
                        and e["resolved_at"] is None):
                    if "GREATEST(" in sql_norm:
                        new_resolved = max(
                            e["opened_at"], e["last_observed_at"], params["now"]
                        )
                    else:
                        new_resolved = params["now"]
                    if new_resolved < e["opened_at"]:
                        raise ValueError("0172 CheckViolation: resolved_at < opened_at")
                    e["resolved_at"] = new_resolved
                    self._rows = [(eid,)]
                    return
            self._rows = []
            return

        if sql_norm.startswith("UPDATE spine.harm_risk_episodes SET last_observed_at ="):
            tid = str(params["t"]).lower()
            eid = str(params["episode_id"])
            for e in self.db.episodes:
                if (e["tenant_id"] == tid
                        and e["episode_id"] == eid
                        and e["resolved_at"] is None):
                    if "GREATEST(" in sql_norm:
                        new_obs = max(e["last_observed_at"], params["now"])
                    else:
                        new_obs = params["now"]
                    if new_obs < e["last_observed_at"]:
                        raise ValueError(
                            "0172 CheckViolation: last_observed_at moved backward"
                        )
                    e["last_observed_at"] = new_obs
                    if "observation_count = observation_count + 1" in sql_norm:
                        e["observation_count"] += 1
                    e["metrics"] = json.loads(params["metrics"])
                    if "suppression_reason" in params:
                        e["suppression_reason"] = params["suppression_reason"]
                    if "RETURNING page_id" in sql_norm:
                        self._rows = [(e["page_id"],)]
                    else:
                        self._rows = [(eid,)]
                    return
            self._rows = []
            return

        if sql_norm.startswith("UPDATE spine.harm_risk_episodes SET page_id ="):
            tid = str(params["t"]).lower()
            eid = str(params["episode_id"])
            require_open = "resolved_at IS NULL" in sql_norm
            for e in self.db.episodes:
                if (e["tenant_id"] == tid
                        and e["episode_id"] == eid
                        and e["page_id"] is None
                        and (not require_open or e["resolved_at"] is None)):
                    e["page_id"] = str(params["page_id"])
                    if "paged_at" in sql_norm:
                        e["paged_at"] = (
                            max(e["opened_at"], params["now"])
                            if "GREATEST(" in sql_norm
                            else params["now"]
                        )
                    e["suppression_reason"] = params["suppression_reason"]
                    self._rows = [(eid,)]
                    return
            self._rows = []
            return

        if sql_norm.startswith("INSERT INTO spine.pages"):
            tid, skind, sid, card_id, contact_ref, channel, ack_minutes = params
            tid = str(tid).lower()
            sid = str(sid)
            for p in self.db.pages:
                if (p["tenant_id"] == tid
                        and p["subject_kind"] == skind
                        and p["subject_id"] == sid):
                    self._rows = []
                    return
            pid = str(uuid.uuid4())
            deadline = NOW + timedelta(minutes=ack_minutes)
            self.db.pages.append({
                "page_id": pid,
                "tenant_id": tid,
                "subject_kind": skind,
                "subject_id": sid,
                "card_id": card_id,
                "contact_ref": contact_ref,
                "channel": channel,
                "ack_deadline": deadline,
                "acked_at": None,
                "stale_sealed_at": None,
            })
            self._rows = [(pid, deadline)]
            return

        if sql_norm.startswith("INSERT INTO spine.event_staging"):
            tid, card_id, literal, payload_json = params
            self.db.event_staging.append({
                "tenant_id": str(tid).lower(),
                "card_id": card_id,
                "literal": literal,
                "payload": json.loads(payload_json),
            })
            self._rows = []
            return

        # Empty answers for other sweep_pages arms when driving paging.sweep_pages
        if "FROM spine.operator_roles" in sql_norm:
            self._rows = [("shield_officer", "shield-officer")]
            return

        if "FROM spine.pages WHERE tenant_id = %s AND acked_at IS NULL" in sql_norm:
            tid = str(params[0]).lower()
            kinds_filter = set(params[1]) if len(params) > 1 else None
            self._rows = [
                (
                    p["page_id"],
                    p["subject_kind"],
                    p["subject_id"],
                    p["card_id"],
                    p["ack_deadline"],
                )
                for p in self.db.pages
                if p["tenant_id"] == tid
                and p["acked_at"] is None
                and p["stale_sealed_at"] is None
                and p["ack_deadline"] < NOW
                and (kinds_filter is None or p["subject_kind"] in kinds_filter)
            ]
            return

        if sql_norm.startswith("UPDATE spine.pages SET stale_sealed_at = now()"):
            tid, pid = str(params[0]).lower(), str(params[1])
            for p in self.db.pages:
                if (p["tenant_id"] == tid
                        and p["page_id"] == pid
                        and p["stale_sealed_at"] is None):
                    p["stale_sealed_at"] = NOW
                    self._rows = [(pid,)]
                    return
            self._rows = []
            return

        if ("FROM spine.restore_reach_tasks" in sql_norm
                or "FROM spine.escalation_tasks" in sql_norm
                or "FROM spine.appeal_clocks" in sql_norm
                or "FROM spine.staging_quarantine" in sql_norm
                or "FROM spine.record_requests" in sql_norm
                or "FROM spine.operators" in sql_norm
                or "FROM spine.tenants" in sql_norm):
            self._rows = []
            return

        raise AssertionError(f"Unhandled SQL in _FakeCursor: {sql_norm}")


class PureHarmRiskEvaluatorsTest(unittest.TestCase):
    """Pure deterministic signal evaluation & PII/clock law witnesses."""

    def test_fm1_breaker_open_triggers_model_signal_and_closed_does_not(self):
        policy = hrp.HarmRiskPolicy()
        sig = hrp.evaluate_breaker_open(
            provider="anthropic",
            opened_at=NOW - timedelta(seconds=45),
            outcomes=[[False, 25000], [False, 22000], [False, 21000], [True, 900]],
            now=NOW,
            policy=policy,
        )
        self.assertIsNotNone(sig)
        self.assertEqual(sig.signal_class, "model")
        self.assertEqual(sig.signal_kind, hrp.BREAKER_OPEN)
        self.assertEqual(sig.dedup_key, "provider:anthropic")
        self.assertEqual(sig.metrics["provider"], "anthropic")
        self.assertEqual(sig.metrics["open_seconds"], 45)
        self.assertEqual(sig.metrics["sample_count"], 4)
        self.assertEqual(sig.metrics["failed_or_slow_count"], 3)

        closed = hrp.evaluate_breaker_open(
            provider="anthropic",
            opened_at=None,
            outcomes=[[True, 500]],
            now=NOW,
            policy=policy,
        )
        self.assertIsNone(closed)

    def test_fm2_model_confidence_collapse_respects_floor_and_rate(self):
        policy = hrp.HarmRiskPolicy(
            confidence_min_samples=5,
            confidence_floor=0.4,
            confidence_collapse_rate=0.5,
        )
        window_start = NOW - timedelta(seconds=policy.confidence_window_seconds)

        # Below min_samples -> NO trigger even at 100% collapsed
        below_min = hrp.evaluate_model_confidence_collapse(
            total_runs=4,
            low_confidence_runs=4,
            abstained_runs=2,
            collapsed_runs=4,
            min_confidence_observed=0.1,
            window_start=window_start,
            now=NOW,
            policy=policy,
        )
        self.assertIsNone(below_min)

        # Below collapse rate (2/5 = 0.4 < 0.5) -> NO trigger
        below_rate = hrp.evaluate_model_confidence_collapse(
            total_runs=5,
            low_confidence_runs=2,
            abstained_runs=0,
            collapsed_runs=2,
            min_confidence_observed=0.25,
            window_start=window_start,
            now=NOW,
            policy=policy,
        )
        self.assertIsNone(below_rate)

        # At threshold (3/5 = 0.6 >= 0.5) -> TRIGGERS
        triggered = hrp.evaluate_model_confidence_collapse(
            total_runs=5,
            low_confidence_runs=2,
            abstained_runs=1,
            collapsed_runs=3,
            min_confidence_observed=0.12,
            window_start=window_start,
            now=NOW,
            policy=policy,
        )
        self.assertIsNotNone(triggered)
        self.assertEqual(triggered.signal_class, "model")
        self.assertEqual(triggered.signal_kind, hrp.MODEL_CONFIDENCE_COLLAPSE)
        self.assertEqual(triggered.metrics["total_runs"], 5)
        self.assertEqual(triggered.metrics["collapsed_runs"], 3)
        self.assertAlmostEqual(triggered.metrics["collapse_rate"], 0.6)

        # Malformed counts (collapsed > total) -> fails loud as TelemetryMalformedError
        with self.assertRaises(hrp.TelemetryMalformedError):
            hrp.evaluate_model_confidence_collapse(
                total_runs=3,
                low_confidence_runs=4,
                abstained_runs=0,
                collapsed_runs=4,
                min_confidence_observed=0.1,
                window_start=window_start,
                now=NOW,
                policy=policy,
            )

    def test_fm3_notify_send_freeze_global_campus_and_missing_policy_fail_closed(self):
        policy = hrp.HarmRiskPolicy(freeze_grace_seconds=0)

        # Unfrozen -> empty
        self.assertEqual(
            hrp.evaluate_notify_send_freeze(
                global_frozen=False,
                campus_frozen=False,
                global_policy_missing=False,
                global_since=None,
                campus_since=None,
                now=NOW,
                policy=policy,
            ),
            [],
        )

        # Both global and campus frozen -> two distinct dedup keys
        both = hrp.evaluate_notify_send_freeze(
            global_frozen=True,
            campus_frozen=True,
            global_policy_missing=False,
            global_since=NOW - timedelta(seconds=120),
            campus_since=NOW - timedelta(seconds=30),
            now=NOW,
            policy=policy,
        )
        self.assertEqual([s.dedup_key for s in both], ["freeze:global", "freeze:campus"])
        self.assertTrue(all(s.signal_class == "notify" for s in both))
        self.assertTrue(all(s.signal_kind == hrp.NOTIFY_SEND_FREEZE for s in both))

        # Missing global policy row -> fail-closed global freeze trigger!
        missing = hrp.evaluate_notify_send_freeze(
            global_frozen=False,
            campus_frozen=False,
            global_policy_missing=True,
            global_since=None,
            campus_since=None,
            now=NOW,
            policy=policy,
        )
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0].dedup_key, "freeze:global")
        self.assertTrue(missing[0].metrics["missing_policy"])

    def test_fm4_notify_cap_anomaly_over_cap_hold_and_malformed_fail_closed(self):
        policy = hrp.HarmRiskPolicy(cap_retry_threshold=1)

        # Healthy -> None
        self.assertIsNone(
            hrp.evaluate_notify_cap_anomaly(
                blast_radius_cap=150,
                cap_malformed=False,
                over_cap_urgent_notices=0,
                aggregate_hold_urgent_notices=0,
                max_blocked_audience=0,
                now=NOW,
                policy=policy,
            )
        )

        # Urgent/safety notice exceeding cap -> triggers
        over = hrp.evaluate_notify_cap_anomaly(
            blast_radius_cap=150,
            cap_malformed=False,
            over_cap_urgent_notices=1,
            aggregate_hold_urgent_notices=0,
            max_blocked_audience=320,
            now=NOW,
            policy=policy,
        )
        self.assertIsNotNone(over)
        self.assertEqual(over.signal_kind, hrp.NOTIFY_CAP_ANOMALY)
        self.assertEqual(over.dedup_key, "cap:urgent_blocked")
        self.assertEqual(over.metrics["max_blocked_audience"], 320)

        # Malformed/missing cap policy -> fail-closed!
        bad_cap = hrp.evaluate_notify_cap_anomaly(
            blast_radius_cap=None,
            cap_malformed=True,
            over_cap_urgent_notices=0,
            aggregate_hold_urgent_notices=0,
            max_blocked_audience=0,
            now=NOW,
            policy=policy,
        )
        self.assertIsNotNone(bad_cap)
        self.assertEqual(bad_cap.dedup_key, "cap:policy_invalid")
        self.assertTrue(bad_cap.metrics["policy_invalid"])

    def test_fm5_notify_dead_letter_surge_threshold_and_breakdown(self):
        policy = hrp.HarmRiskPolicy(dead_letter_threshold=3)
        window_start = NOW - timedelta(seconds=policy.dead_letter_window_seconds)

        below = hrp.evaluate_notify_dead_letter_surge(
            dead_letter_outbox=1,
            stranded_claims=0,
            retry_surge_outbox=0,
            failed_deliveries=1,
            ambiguous_deliveries=0,
            stranded_sending=0,
            window_start=window_start,
            now=NOW,
            policy=policy,
        )
        self.assertIsNone(below)

        surge = hrp.evaluate_notify_dead_letter_surge(
            dead_letter_outbox=1,
            stranded_claims=1,
            retry_surge_outbox=0,
            failed_deliveries=1,
            ambiguous_deliveries=0,
            stranded_sending=0,
            window_start=window_start,
            now=NOW,
            policy=policy,
        )
        self.assertIsNotNone(surge)
        self.assertEqual(surge.signal_class, "notify")
        self.assertEqual(surge.signal_kind, hrp.NOTIFY_DEAD_LETTER_SURGE)
        self.assertEqual(surge.metrics["total_anomalies"], 3)

    def test_fm9_naive_clock_refused_and_no_hidden_wall_clock_in_module(self):
        naive = datetime(2026, 12, 7, 14, 0, 0)
        with self.assertRaises(ValueError):
            hrp.evaluate_breaker_open(
                provider="anthropic",
                opened_at=NOW,
                outcomes=[],
                now=naive,
                policy=hrp.HarmRiskPolicy(),
            )
        db = _InMemoryHarmRiskDB()
        with self.assertRaises(ValueError):
            hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=naive)

        # AST pin: harm_risk_paging.py must NEVER call datetime.now / utcnow / time.time
        src = pathlib.Path(hrp.__file__).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(hrp.__file__))
        forbidden_calls = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ("now", "utcnow", "today", "time"):
                    forbidden_calls.append(
                        f"line {node.lineno}: .{node.func.attr}()")
        self.assertEqual(
            forbidden_calls, [],
            f"harm_risk_paging.py must take an explicit UTC clock, never call wall clock: {forbidden_calls}")

    def test_fm11_pii_sanitizer_refuses_person_data_and_banned_keys(self):
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"member_ref": "student-42"})
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"reason": "Call alex@example.edu"})
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"provider": "student@example.edu"})
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"provider": "+12015550171"})

        clean = hrp.sanitize_harm_risk_metrics({
            "provider": "anthropic",
            "open_seconds": 45,
            "collapse_rate": 0.75,
            "window_start": NOW.isoformat(),
            "missing_policy": False,
        })
        self.assertEqual(clean["provider"], "anthropic")
        self.assertEqual(clean["open_seconds"], 45)


class HarmRiskPagingEngineTest(unittest.TestCase):
    """End-to-end stateful engine tests (dedup, reopen, storm, isolation, unconfigured)."""

    def test_fm6_and_fm7_dedup_ongoing_reopen_immediate_and_distinct_concurrent(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.provider_health = [("anthropic", NOW - timedelta(seconds=20), [[False, 25000]] * 4)]

        # Beat 1: breaker opens -> raises 1 model harm-risk page
        r1 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(r1["harm_risk_pages"], 1, r1)
        self.assertEqual(len(db.pages), 1)
        self.assertEqual(db.pages[0]["subject_kind"], hrp.MODEL_SUBJECT_KIND)
        self.assertEqual(len(db.event_staging), 1)
        self.assertEqual(db.event_staging[0]["literal"], "page.sent")
        self.assertEqual(db.event_staging[0]["payload"]["scope"], "system")
        self.assertEqual(db.event_staging[0]["payload"]["signal_kind"], hrp.BREAKER_OPEN)

        # Beat 2 (1 min later): breaker STILL open (even re-stamped) -> 0 new pages!
        t2 = NOW + timedelta(minutes=1)
        db.provider_health = [("anthropic", t2 - timedelta(seconds=5), [[False, 25000]] * 4)]
        r2 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t2)
        self.assertEqual(r2["harm_risk_pages"], 0, r2)
        self.assertEqual(len(db.pages), 1)
        self.assertEqual(db.episodes[0]["observation_count"], 2)

        # Beat 3 (2 min later): a DISTINCT notify anomaly arrives concurrently -> pages immediately!
        t3 = NOW + timedelta(minutes=2)
        db.outbox_stats[T1] = (3, 0, 0)
        r3 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t3)
        self.assertEqual(r3["harm_risk_pages"], 1, r3)
        self.assertEqual(len(db.pages), 2)
        self.assertEqual(db.pages[1]["subject_kind"], hrp.NOTIFY_SUBJECT_KIND)

        # Beat 4 (3 min later): breaker CLOSES -> episode resolves cleanly
        t4 = NOW + timedelta(minutes=3)
        db.provider_health = [("anthropic", None, [[True, 400]] * 4)]
        r4 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t4)
        self.assertEqual(r4["harm_risk_resolved"], 1, r4)
        self.assertIsNotNone(db.episodes[0]["resolved_at"])

        # Beat 5 (4 min later): breaker REOPENS -> brand-new episode & immediate page!
        t5 = NOW + timedelta(minutes=4)
        db.provider_health = [("anthropic", t5 - timedelta(seconds=2), [[False, 25000]] * 4)]
        r5 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t5)
        self.assertEqual(r5["harm_risk_pages"], 1, r5)
        self.assertEqual(len(db.pages), 3)
        self.assertNotEqual(db.pages[0]["subject_id"], db.pages[2]["subject_id"])

    def test_fm6_storm_bound_caps_flapping_signal_without_starving_sibling_signal(self):
        policy = hrp.HarmRiskPolicy(max_pages_per_signal_window=2, storm_window_seconds=3600)
        db = _InMemoryHarmRiskDB(session_tenant=T1)

        # Flap breaker_open 3 times within 10 minutes
        for i in range(3):
            t_open = NOW + timedelta(minutes=2 * i)
            db.provider_health = [("anthropic", t_open, [[False, 25000]] * 4)]
            res = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_open, policy=policy)
            if i < 2:
                self.assertEqual(res["harm_risk_pages"], 1, (i, res))
            else:
                # 3rd flap hits storm bound: episode recorded with suppression_reason, NOT paged!
                self.assertEqual(res["harm_risk_pages"], 0, (i, res))
                self.assertEqual(res["harm_risk_suppressed"], 1, (i, res))
            t_close = t_open + timedelta(minutes=1)
            db.provider_health = [("anthropic", None, [[True, 400]] * 4)]
            hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_close, policy=policy)

        storm_ep = [e for e in db.episodes if e["suppression_reason"] == "storm_bound"]
        self.assertEqual(len(storm_ep), 1)

        # Distinct notify signal STILL pages immediately (not starved by breaker_open storm!)
        t_notify = NOW + timedelta(minutes=10)
        db.tenant_freeze[T1] = (True, t_notify - timedelta(seconds=360))
        r_notify = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_notify, policy=policy)
        self.assertEqual(r_notify["harm_risk_pages"], 1, r_notify)

    def test_fm10_tenant_isolation_and_uppercase_uuid_canonicalization(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        # Put confidence collapse + dead-letter surge ONLY in T2!
        db.ai_runs[T2] = [
            {"created_at": NOW - timedelta(seconds=30), "confidence": 0.1, "abstained": True}
            for _ in range(6)
        ]
        db.outbox_stats[T2] = (5, 0, 0)
        db.tenant_freeze[T2] = (True, NOW - timedelta(seconds=360))
        db.cap_anomalies[T2] = (2, 0, 500)

        # T1 (passed as uppercase non-canonical UUID) MUST see ZERO pages!
        res_t1 = hrp.sweep_harm_risk_pages(db, tenant_id=T1_UPPER, now=NOW)
        self.assertEqual(res_t1["harm_risk_pages"], 0, res_t1)
        self.assertEqual(db.pages, [])

        # Session mismatch (session=T1, asked=T2) -> refuses loudly via assert_session_tenant
        with self.assertRaises(ValueError):
            hrp.sweep_harm_risk_pages(db, tenant_id=T2, now=NOW)

    def test_fm12_one_detector_error_never_suppresses_others_or_resolves_open_episode(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        # Open an episode for model_confidence_collapse on beat 1
        db.ai_runs[T1] = [
            {"created_at": NOW - timedelta(seconds=30), "confidence": 0.1, "abstained": True}
            for _ in range(5)
        ]
        r1 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(r1["harm_risk_pages"], 1)

        # On beat 2: ai_runs detector fails, AND notify dead-letter surge arrives!
        db.fail_on_query_substring = "FROM spine.ai_runs"
        db.outbox_stats[T1] = (4, 0, 0)
        r2 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW + timedelta(minutes=1))
        self.assertIn(hrp.MODEL_CONFIDENCE_COLLAPSE, r2["detector_errors"])
        # Sibling detector STILL fired!
        self.assertEqual(r2["harm_risk_pages"], 1, r2)
        # Open confidence-collapse episode was NOT falsely resolved!
        conf_ep = [e for e in db.episodes if e["signal_kind"] == hrp.MODEL_CONFIDENCE_COLLAPSE][0]
        self.assertIsNone(conf_ep["resolved_at"])

    def test_fm13_unconfigured_contact_and_roster_recorded_and_caught_up(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.oncall_contacts.clear()
        db.oncall_roster.clear()
        db.provider_health = [("anthropic", NOW - timedelta(seconds=10), [[False, 25000]] * 4)]

        # Beat 1: no oncall_contact -> episode recorded durably as unconfigured:oncall_contact
        r1 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(r1["harm_risk_pages"], 0, r1)
        self.assertEqual(r1["harm_risk_unpaged"], 1, r1)
        self.assertEqual(r1["unconfigured"], "oncall_contact")
        self.assertEqual(len(db.episodes), 1)
        self.assertIsNone(db.episodes[0]["page_id"])
        self.assertEqual(db.episodes[0]["suppression_reason"], "unconfigured:oncall_contact")

        # Beat 2: oncall_contact configured (still no roster) -> catches up and pages, flagging roster gap!
        db.oncall_contacts[T1] = ONCALL_CONTACT
        r2 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW + timedelta(minutes=1))
        self.assertEqual(r2["harm_risk_pages"], 1, r2)
        self.assertTrue(r2["harm_risk_roster_unconfigured"])
        self.assertIsNotNone(db.episodes[0]["page_id"])
        self.assertEqual(db.episodes[0]["suppression_reason"], "unconfigured:oncall_roster")

    def test_fm8_and_fm14_wiring_through_sweep_pages_and_worker_beat_any_hour(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.provider_health = [("anthropic", NOW - timedelta(seconds=15), [[False, 25000]] * 4)]

        # Direct paging.sweep_pages during BUSINESS_HOURS STILL fires harm-risk!
        out = paging.sweep_pages(db, tenant_id=T1, window_at=BUSINESS_HOURS, now=NOW)
        self.assertEqual(out["reason"], "window_open")
        self.assertEqual(out["harm_risk_pages"], 1, out)
        self.assertEqual(len(db.pages), 1)

        # Quiet campus returns exact legacy key shape (no spurious harm_risk keys!)
        quiet_db = _InMemoryHarmRiskDB(session_tenant=T1)
        quiet = paging.sweep_pages(
            quiet_db, tenant_id=T1, window_at=BUSINESS_HOURS, now=NOW)
        self.assertEqual(
            quiet,
            {"stale_pages": 0, "pages_sent": 0, "quarantine_pages": 0,
             "high_need_pages": 0, "reason": "window_open"},
        )

        # End-to-end worker.beat(...) wires page -> harm_risk -> page_delivery!
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        beat_db.outbox_stats[T1] = (4, 0, 0)
        delivered_pages: list[str] = []

        def fake_deliver(conn, *, tenant_id, wire, now=None, judgment=None):
            for p in conn.pages:
                if p["page_id"] not in delivered_pages:
                    delivered_pages.append(p["page_id"])
            return {"sent": len(delivered_pages), "accepted": len(delivered_pages),
                    "refused": 0, "unknown": 0, "escalated": 0, "manual": 0,
                    "failed": {}}

        with patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _seal=DEFAULT,
            _route_ratified=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
            _mark_beat=DEFAULT,
            _member_code=DEFAULT,
            _redraft_owed=DEFAULT,
        ), patch.object(page_delivery, "beat", side_effect=fake_deliver):
            report = worker.beat(
                beat_db,
                tenant_id=T1,
                window_at=BUSINESS_HOURS,
                now=NOW,
            )

        self.assertEqual(report["errors"], {}, report)
        self.assertEqual(report["page"]["harm_risk_pages"], 1, report["page"])
        self.assertEqual(len(beat_db.pages), 1)
        self.assertEqual(delivered_pages, [beat_db.pages[0]["page_id"]])

    def test_worker_beat_records_unpaged_episode_when_oncall_contact_unconfigured(self):
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        beat_db.oncall_contacts.clear()
        beat_db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=15), [[False, 25000]] * 4)
        ]

        with patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _seal=DEFAULT,
            _route_ratified=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
            _mark_beat=DEFAULT,
            _member_code=DEFAULT,
            _redraft_owed=DEFAULT,
        ), patch.object(page_delivery, "beat", return_value={"unconfigured": "oncall_roster"}):
            report = worker.beat(
                beat_db,
                tenant_id=T1,
                window_at=BUSINESS_HOURS,
                now=NOW,
            )

        self.assertEqual(report["errors"], {}, report)
        self.assertEqual(report["page"]["unconfigured"], "oncall_contact")
        self.assertEqual(report["page"]["harm_risk_unpaged"], 1)
        self.assertEqual(len(beat_db.episodes), 1)
        self.assertEqual(
            beat_db.episodes[0]["suppression_reason"], "unconfigured:oncall_contact"
        )

    def test_u5_structural_skip_and_out_of_window_runs_do_not_trigger_collapse(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        # 6 U5 structural skips + 6 stale out-of-window low-confidence runs
        db.ai_runs[T1] = [
            {
                "created_at": NOW - timedelta(seconds=30),
                "confidence": None,
                "abstained": True,
                "failure_kind": "no_recall_producer",
            }
            for _ in range(6)
        ] + [
            {
                "created_at": NOW - timedelta(hours=2),
                "confidence": 0.05,
                "abstained": True,
            }
            for _ in range(6)
        ]
        res = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(res["harm_risk_pages"], 0, res)
        self.assertEqual(db.episodes, [])

    def test_policy_validation_and_freeze_grace_window(self):
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(confidence_min_samples=0)
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(confidence_floor=0.0)
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(max_pages_per_signal_window=0)

        grace_policy = hrp.HarmRiskPolicy(freeze_grace_seconds=300)
        # 60s elapsed < 300s grace -> no trigger yet
        early = hrp.evaluate_notify_send_freeze(
            global_frozen=False,
            campus_frozen=True,
            global_policy_missing=False,
            global_since=None,
            campus_since=NOW - timedelta(seconds=60),
            now=NOW,
            policy=grace_policy,
        )
        self.assertEqual(early, [])
        # 300s elapsed >= 300s grace -> triggers
        sustained = hrp.evaluate_notify_send_freeze(
            global_frozen=False,
            campus_frozen=True,
            global_policy_missing=False,
            global_since=None,
            campus_since=NOW - timedelta(seconds=300),
            now=NOW,
            policy=grace_policy,
        )
        self.assertEqual(len(sustained), 1)
        self.assertEqual(sustained[0].dedup_key, "freeze:campus")

    def test_cure_p0_2_and_hardening_1_cap_query_and_abstained_jsonb_sql(self):
        # Verify _collect_notify_cap_anomaly SQL sees notice_active + PARK_KIND
        # escalation_tasks, and _collect_model_confidence_collapse uses jsonb
        # equality rather than ::boolean cast.
        src = pathlib.Path(hrp.__file__).read_text(encoding="utf-8")
        self.assertIn("'notice_active'", src)
        self.assertIn("PARK_KIND", src)
        self.assertIn("spine.escalation_tasks", src)
        self.assertIn("output->'abstained' = 'true'::jsonb", src)
        self.assertNotIn("(output->>'abstained')::boolean", src)

    def test_cure_p1_3_clock_step_back_clamps_monotonically_without_crash(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=10), [[False, 25000]] * 4)
        ]
        r1 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(r1["harm_risk_pages"], 1)

        # NTP / clock step-back during ongoing observation MUST clamp, not crash!
        step_back = NOW - timedelta(seconds=30)
        r2 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=step_back)
        self.assertEqual(r2["detector_errors"], {}, r2)
        self.assertEqual(r2["harm_risk_pages"], 0)
        self.assertEqual(db.episodes[0]["last_observed_at"], NOW)

        # NTP / clock step-back during resolution MUST clamp >= opened_at!
        db.provider_health = [("anthropic", None, [[True, 200]] * 4)]
        r3 = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=step_back)
        self.assertEqual(r3["harm_risk_resolved"], 1, r3)
        self.assertEqual(db.episodes[0]["resolved_at"], NOW)

    def test_cure_p1_4_concurrent_resolve_and_concurrent_page_skip_cleanly(self):
        # Case A: episode resolved concurrently between Step 2 and Step 4
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.oncall_contacts.clear()
        db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=10), [[False, 25000]] * 4)
        ]
        hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        db.oncall_contacts[T1] = ONCALL_CONTACT

        # Simulate concurrent worker resolving the episode right before Step 4 UPDATE
        orig_execute = _FakeCursor.execute

        def race_resolve(self_cur, sql, params=None):
            if "SET last_observed_at =" in " ".join(sql.split()):
                db.episodes[0]["resolved_at"] = NOW + timedelta(seconds=1)
            return orig_execute(self_cur, sql, params)

        with patch.object(_FakeCursor, "execute", race_resolve):
            r = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW + timedelta(seconds=5))
        self.assertEqual(r["harm_risk_pages"], 0, r)
        self.assertEqual(db.pages, [])

        # Case B: episode paged concurrently between Step 2 and Step 4 -> no duplicate!
        db2 = _InMemoryHarmRiskDB(session_tenant=T1)
        db2.oncall_contacts.clear()
        db2.provider_health = [
            ("anthropic", NOW - timedelta(seconds=10), [[False, 25000]] * 4)
        ]
        hrp.sweep_harm_risk_pages(db2, tenant_id=T1, now=NOW)
        db2.oncall_contacts[T1] = ONCALL_CONTACT

        def race_page(self_cur, sql, params=None):
            if "SET last_observed_at =" in " ".join(sql.split()):
                db2.episodes[0]["page_id"] = str(uuid.uuid4())
                db2.episodes[0]["paged_at"] = NOW + timedelta(seconds=1)
            return orig_execute(self_cur, sql, params)

        with patch.object(_FakeCursor, "execute", race_page):
            r2 = hrp.sweep_harm_risk_pages(db2, tenant_id=T1, now=NOW + timedelta(seconds=5))
        self.assertEqual(r2["harm_risk_pages"], 0, r2)
        self.assertEqual(db2.pages, [])

    def test_cure_p1_5_backlogged_catchup_pages_respect_paged_at_storm_bound(self):
        policy = hrp.HarmRiskPolicy(
            max_pages_per_signal_window=2, storm_window_seconds=3600
        )
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.oncall_contacts.clear()

        # 4 distinct breaker episodes opened 2 hours ago while oncall was unconfigured
        t_old = NOW - timedelta(hours=2)
        providers = ["prov-a", "prov-b", "prov-c", "prov-d"]
        db.provider_health = [
            (p, t_old, [[False, 25000]] * 4) for p in providers
        ]
        r_old = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_old, policy=policy)
        self.assertEqual(r_old["harm_risk_unpaged"], 4, r_old)
        self.assertEqual(len(db.pages), 0)

        # Now oncall is configured 2 hours later: opened_at is outside storm window,
        # so storm bound MUST count by paged_at -> 2 paged, 2 storm_bound!
        db.oncall_contacts[T1] = ONCALL_CONTACT
        r_catchup = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW, policy=policy)
        self.assertEqual(r_catchup["harm_risk_pages"], 2, r_catchup)
        self.assertEqual(r_catchup["harm_risk_suppressed"], 2, r_catchup)
        self.assertEqual(len(db.pages), 2)
        paged_eps = [e for e in db.episodes if e["page_id"] is not None]
        self.assertTrue(all(e["paged_at"] == NOW for e in paged_eps))

    def test_cure_p1_6_hardened_pii_firewall_and_policy_type_validation(self):
        # Bogus ISO timestamp & >9 fractional digits smuggling phone digits
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"window_start": "2026-99-99T99:99:99Z"})
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics(
                {"window_start": "2026-12-07T14:00:00." + "201" + "555" + "0171Z"}
            )
        # Non-ISO strings with >= 7 digits or underscore/colon-delimited digits
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"provider": "p" + "201_555_" + "0171"})
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"provider": "a1b2c3d4e5f6g7"})
        # Substring token intersection with banned keys
        for bad_key in ("student_email", "reporter_phone", "freeze_reason", "user_name"):
            with self.subTest(key=bad_key), self.assertRaises(ValueError):
                hrp.sanitize_harm_risk_metrics({bad_key: "clean_token"})
        # Dict size cap (> 32 keys)
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({f"k_{i}": i for i in range(33)})

        # Policy bool / float / NaN / inf rejection
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(confidence_min_samples=True)
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(freeze_grace_seconds=False)
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(confidence_floor=True)
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(confidence_floor=float("nan"))
        with self.assertRaises(ValueError):
            hrp.HarmRiskPolicy(confidence_collapse_rate=float("inf"))

    def test_cure_p1_7_worker_page_lane_mid_beat_contact_race_keeps_unconfigured(self):
        # sweep_pages saw no contact -> skipped arms 1-3 and returned
        # unconfigured='oncall_contact'; even if contact appears mid-beat before
        # harm_risk_paging runs, unconfigured MUST stay set because arms 1-3
        # were skipped, while harm_risk_pages still fires honestly (P2#2).
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        beat_db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=10), [[False, 25000]] * 4)
        ]
        with patch.object(
            worker,
            "sweep_pages",
            return_value={
                "stale_pages": 0,
                "pages_sent": 0,
                "quarantine_pages": 0,
                "high_need_pages": 0,
                "unconfigured": "oncall_contact",
            },
        ):
            report = worker._page_lane(
                beat_db, tenant_id=T1, window_at=BUSINESS_HOURS, now=NOW
            )
        self.assertEqual(report.get("unconfigured"), "oncall_contact", report)
        self.assertEqual(report.get("harm_risk_pages"), 1, report)

    def test_brief_campus_freeze_does_not_page_before_default_grace_window(self):
        # Regression witness for F12/F14: a brief operator freeze (e.g. checking
        # wording for < 5 minutes) MUST NOT mint a stale harm_risk_notify page
        # that later fires on the wire after the freeze is lifted, whereas a
        # prolonged freeze (>= 300s) and a missing global policy (0s, fail-closed)
        # MUST still page automatically.
        default_policy = hrp.HarmRiskPolicy()
        self.assertEqual(default_policy.freeze_grace_seconds, 300)

        db = _InMemoryHarmRiskDB(session_tenant=T1)
        # Freeze thrown at NOW (0s elapsed) and checked at NOW + 60s (< 300s)
        db.tenant_freeze[T1] = (True, NOW)
        r_immediate = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(r_immediate["harm_risk_pages"], 0, r_immediate)
        self.assertEqual(db.pages, [])
        self.assertEqual(db.episodes, [])

        r_one_min = hrp.sweep_harm_risk_pages(
            db, tenant_id=T1, now=NOW + timedelta(minutes=1)
        )
        self.assertEqual(r_one_min["harm_risk_pages"], 0, r_one_min)
        self.assertEqual(db.pages, [])

        # Freeze held past default 300s grace -> fires notify_send_freeze once!
        r_prolonged = hrp.sweep_harm_risk_pages(
            db, tenant_id=T1, now=NOW + timedelta(seconds=300)
        )
        self.assertEqual(r_prolonged["harm_risk_pages"], 1, r_prolonged)
        self.assertEqual(len(db.pages), 1)
        self.assertEqual(db.pages[0]["subject_kind"], hrp.NOTIFY_SUBJECT_KIND)

        # Missing global_send_freeze policy STILL fails closed immediately (0s)!
        db_missing = _InMemoryHarmRiskDB(session_tenant=T1)
        del db_missing.send_policy["global_send_freeze"]
        r_missing = hrp.sweep_harm_risk_pages(db_missing, tenant_id=T1, now=NOW)
        self.assertEqual(r_missing["harm_risk_pages"], 1, r_missing)
        self.assertEqual(db_missing.episodes[0]["dedup_key"], "freeze:global")
        self.assertTrue(db_missing.episodes[0]["metrics"]["missing_policy"])

    def test_detector_error_redacts_non_telemetry_exception_text_and_0172_isfinite(self):
        # Arbitrary DB/runtime exceptions must never leak row data into
        # detector_errors (type name only); TelemetryMalformedError fixed
        # messages are preserved.
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        with patch.object(
            hrp,
            "_collect_breaker_open",
            side_effect=RuntimeError("DETAIL: student@example.edu +12015550171"),
        ), patch.object(
            hrp,
            "_DETECTORS",
            ((hrp.BREAKER_OPEN, hrp._collect_breaker_open),),
        ):
            res = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        err_val = res["detector_errors"][hrp.BREAKER_OPEN]
        self.assertEqual(err_val, "RuntimeError")
        self.assertNotIn("student@example.edu", err_val)
        self.assertNotIn("555", err_val)

        # Confidence collapse SQL handles PostgreSQL NaN/Infinity real values
        src = pathlib.Path(hrp.__file__).read_text(encoding="utf-8")
        self.assertIn("confidence = 'NaN'::real", src)

        # Migration 0172 enforces pg_catalog.isfinite and bounded timestamps
        mig_path = (
            pathlib.Path(hrp.__file__).resolve().parents[2]
            / "db" / "migrations" / "0172_harm_risk_paging_triggers.sql"
        )
        mig_sql = mig_path.read_text(encoding="utf-8")
        self.assertIn("harm_risk_times_finite", mig_sql)
        self.assertIn("pg_catalog.isfinite(opened_at)", mig_sql)
        self.assertIn("pg_catalog.isfinite(last_observed_at)", mig_sql)

    def test_r1_f1_worker_beat_runs_any_hour_harm_risk_when_window_at_is_none(self):
        # F1: when calendar_window is unconfigured (window_at=None), worker.beat
        # MUST still run any-hour harm-risk detection and deliver the page while
        # preserving the honest unconfigured disclosure for after-hours arms.
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        beat_db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=20), [[False, 25000]] * 4)
        ]
        delivered_pages: list[str] = []

        def fake_deliver(conn, *, tenant_id, wire, now=None, judgment=None):
            for p in conn.pages:
                if p["page_id"] not in delivered_pages:
                    delivered_pages.append(p["page_id"])
            return {"sent": len(delivered_pages), "accepted": len(delivered_pages),
                    "refused": 0, "unknown": 0, "escalated": 0, "manual": 0,
                    "failed": {}}

        with patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _seal=DEFAULT,
            _route_ratified=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
            _mark_beat=DEFAULT,
            _member_code=DEFAULT,
        ), patch.object(page_delivery, "beat", side_effect=fake_deliver):
            report = worker.beat(
                beat_db, tenant_id=T1, window_at=None, now=NOW
            )

        self.assertEqual(report["errors"], {}, report)
        self.assertEqual(
            report["page"]["unconfigured"],
            "calendar_window (the page fires after hours)",
            report["page"],
        )
        self.assertEqual(report["page"].get("harm_risk_pages"), 1, report["page"])
        self.assertEqual(len(beat_db.pages), 1)
        self.assertEqual(delivered_pages, [beat_db.pages[0]["page_id"]])

        # Quiet campus with window_at=None preserves exact legacy unconfigured dict
        quiet_db = _InMemoryHarmRiskDB(session_tenant=T1)
        with patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _seal=DEFAULT,
            _route_ratified=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
            _mark_beat=DEFAULT,
            _member_code=DEFAULT,
        ), patch.object(page_delivery, "beat", return_value={}):
            quiet_rep = worker.beat(
                quiet_db, tenant_id=T1, window_at=None, now=NOW
            )
        self.assertEqual(
            quiet_rep["page"],
            {"unconfigured": "calendar_window (the page fires after hours)"},
        )

    def test_r1_f2_breaker_long_dated_and_poisoned_rows_do_not_silence_anthropic(self):
        # F2 (a): 60-char provider name produces a 69-char dedup_key (<= 128) cleanly
        long_provider = "p" * 60
        sig_long = hrp.evaluate_breaker_open(
            provider=long_provider,
            opened_at=NOW - timedelta(seconds=10),
            outcomes=[[False, 25000]],
            now=NOW,
            policy=hrp.HarmRiskPolicy(),
        )
        self.assertIsNotNone(sig_long)
        self.assertEqual(sig_long.dedup_key, f"provider:{long_provider}")

        # F2 (b): dated provider token like fireworks-20261207 is admitted cleanly
        sig_dated = hrp.evaluate_breaker_open(
            provider="fireworks-20261207",
            opened_at=NOW - timedelta(seconds=10),
            outcomes=[[False, 25000]],
            now=NOW,
            policy=hrp.HarmRiskPolicy(),
        )
        self.assertIsNotNone(sig_dated)
        self.assertEqual(sig_dated.metrics["provider"], "fireworks-20261207")
        # Fake date with invalid month/day is still rejected by PII firewall
        with self.assertRaises(ValueError):
            hrp.sanitize_harm_risk_metrics({"provider": "fireworks-20261399"})

        # F2 (c): poisoned infinity/malformed rows in global provider_health MUST
        # NOT silence healthy sibling provider 'anthropic', and MUST NOT falsely
        # resolve an already-open breaker episode!
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=30), [[False, 25000]] * 4),
            ("broken-inf", "infinity", [[False, 25000]]),
            ("bad provider with spaces", NOW - timedelta(seconds=10), [[False, 25000]]),
            (long_provider, NOW - timedelta(seconds=15), [[False, 25000]]),
            ("fireworks-20261207", NOW - timedelta(seconds=20), [[False, 25000]]),
        ]
        res = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertIn(hrp.BREAKER_OPEN, res["detector_errors"])
        self.assertEqual(res["harm_risk_pages"], 3, res)
        opened_keys = {e["dedup_key"] for e in db.episodes}
        self.assertEqual(
            opened_keys,
            {"provider:anthropic", f"provider:{long_provider}", "provider:fireworks-20261207"},
        )

    def test_r1_f3_and_p2_1_cap_and_recall_sql_shapes(self):
        # F3: _collect_notify_cap_anomaly resolves pending_approval lineage
        # snapshots (approval_id IS NULL + harm_correction) and notice_active
        # queued delivery rows.
        src = pathlib.Path(hrp.__file__).read_text(encoding="utf-8")
        self.assertIn("LEFT JOIN LATERAL", src)
        self.assertIn("snap.harm_correction = n.harm_correction", src)
        self.assertIn("dp.state = 'queued'", src)
        # P2#1: _collect_notify_dead_letter_surge excludes lawful recalled
        # notices (withdrawn / rejected).
        self.assertIn("n.state IN ('withdrawn', 'rejected')", src)

    def test_r1_f4_connection_contract_supports_autocommit_false_idle_and_refuses_open_tx(self):
        # Round 3 Cure 3 (#3291): autocommit=False, IDLE succeeds and returns IDLE
        # via _read_snapshot(conn) + per-write conn.transaction().
        class _TxTrackingFakeDB(_InMemoryHarmRiskDB):
            def __init__(self, *, session_tenant: str = T1):
                super().__init__(session_tenant=session_tenant)
                self.autocommit = False
                self.in_tx = 0
                self.commits = 0

            def transaction(self):
                db_self = self

                class _Tx:
                    def __enter__(self):
                        db_self.in_tx += 1
                        db_self.info = SimpleNamespace(
                            transaction_status=psycopg.pq.TransactionStatus.INTRANS
                        )
                        return self

                    def __exit__(self, exc_type, _exc, _tb):
                        db_self.in_tx -= 1
                        if db_self.in_tx == 0:
                            if exc_type is None:
                                db_self.commits += 1
                            db_self.info = SimpleNamespace(
                                transaction_status=psycopg.pq.TransactionStatus.IDLE
                            )
                        return False

                return _Tx()

            def cursor(self):
                cur = super().cursor()
                orig_execute = cur.execute

                def _exec(sql: str, params=None):
                    if sql.strip().startswith("SET TRANSACTION ISOLATION LEVEL"):
                        cur._rows = []
                        return
                    return orig_execute(sql, params)

                cur.execute = _exec
                return cur

        db_no_ac = _TxTrackingFakeDB(session_tenant=T1)
        db_no_ac.provider_health = [
            ("anthropic", NOW - timedelta(seconds=15), [[False, 25000]] * 4)
        ]
        res = hrp.sweep_harm_risk_pages(db_no_ac, tenant_id=T1, now=NOW)
        self.assertEqual(res["harm_risk_pages"], 1, res)
        self.assertEqual(
            db_no_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )
        self.assertGreaterEqual(db_no_ac.commits, 1)

        db_pages_no_ac = _TxTrackingFakeDB(session_tenant=T1)
        out = paging.sweep_pages(
            db_pages_no_ac, tenant_id=T1, window_at=BUSINESS_HOURS, now=NOW
        )
        self.assertEqual(out.get("reason"), "window_open")
        self.assertEqual(
            db_pages_no_ac.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )

        # Still fails closed on INTRANS, INERROR, ACTIVE, UNKNOWN, invalid status, closed, broken
        for bad_status in (
            psycopg.pq.TransactionStatus.INTRANS,
            psycopg.pq.TransactionStatus.INERROR,
            psycopg.pq.TransactionStatus.ACTIVE,
            psycopg.pq.TransactionStatus.UNKNOWN,
            "not-a-tx-status",
        ):
            with self.subTest(status=bad_status):
                db_bad = _InMemoryHarmRiskDB(session_tenant=T1)
                db_bad.info = SimpleNamespace(transaction_status=bad_status)
                with self.assertRaises(RuntimeError):
                    hrp.sweep_harm_risk_pages(db_bad, tenant_id=T1, now=NOW)

        for flag in ("closed", "broken"):
            with self.subTest(flag=flag):
                db_dead = _InMemoryHarmRiskDB(session_tenant=T1)
                setattr(db_dead, flag, True)
                with self.assertRaises(RuntimeError):
                    hrp.sweep_harm_risk_pages(db_dead, tenant_id=T1, now=NOW)

    def test_r1_p2_2_worker_page_lane_redacts_raw_exception_text(self):
        # P2#2: _page_lane must report only exception type name when
        # sweep_harm_risk_pages raises, never raw DB DETAIL/PII text.
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        with patch.object(
            hrp,
            "sweep_harm_risk_pages",
            side_effect=RuntimeError("DETAIL: student@example.edu +12015550171"),
        ):
            with self.assertRaises(worker._Partial) as caught:
                worker._page_lane(
                    beat_db, tenant_id=T1, window_at=None, now=NOW
                )
        self.assertEqual(str(caught.exception), "harm risk: RuntimeError")
        self.assertNotIn("student@example.edu", str(caught.exception))
        self.assertNotIn("555", str(caught.exception))

    def test_r1_p2_3_freeze_none_since_fails_closed_and_storm_bound_survives_clock_step_back(self):
        # P2#3 (a): active freeze with since=None fails closed under default 300s grace
        default_policy = hrp.HarmRiskPolicy()
        sigs = hrp.evaluate_notify_send_freeze(
            global_frozen=True,
            campus_frozen=True,
            global_policy_missing=False,
            global_since=None,
            campus_since=None,
            now=NOW,
            policy=default_policy,
        )
        self.assertEqual([s.dedup_key for s in sigs], ["freeze:global", "freeze:campus"])

        # P2#3 (b): NTP clock step-back by 10s must NOT bypass storm_bound!
        policy = hrp.HarmRiskPolicy(max_pages_per_signal_window=2, storm_window_seconds=3600)
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        for i in range(2):
            t_open = NOW + timedelta(minutes=2 * i)
            db.provider_health = [("anthropic", t_open, [[False, 25000]] * 4)]
            r = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_open, policy=policy)
            self.assertEqual(r["harm_risk_pages"], 1, (i, r))
            db.provider_health = [("anthropic", None, [[True, 200]] * 4)]
            hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_open + timedelta(seconds=30), policy=policy)

        # Now clock steps backward 10s before the 2nd episode's paged_at
        # (t_step_back = NOW + 1m50s, while episode 2 paged_at = NOW + 2m00s)
        t_step_back = NOW + timedelta(minutes=1, seconds=50)
        db.provider_health = [("anthropic", t_step_back, [[False, 25000]] * 4)]
        r_storm = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=t_step_back, policy=policy)
        self.assertEqual(r_storm["harm_risk_pages"], 0, r_storm)
        self.assertEqual(r_storm["harm_risk_suppressed"], 1, r_storm)

    def test_r2_f1_window_at_none_seals_overdue_harm_risk_pages_for_escalation(self):
        # R2-F1: when window_at is None, overdue harm_risk_model / harm_risk_notify
        # pages MUST still get stale_sealed_at stamped and page.stale_escalated
        # staged so page_delivery can escalate to backup / manual_required, while
        # quiet beats preserve the exact legacy unconfigured dict.
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        beat_db.oncall_roster[T1].append((1, "backup", "warden-backup", "+12015550179"))
        overdue_page_id = str(uuid.uuid4())
        overdue_ep_id = str(uuid.uuid4())
        beat_db.pages.append({
            "page_id": overdue_page_id,
            "tenant_id": T1,
            "subject_kind": hrp.MODEL_SUBJECT_KIND,
            "subject_id": overdue_ep_id,
            "card_id": None,
            "contact_ref": ONCALL_CONTACT[0],
            "channel": ONCALL_CONTACT[1],
            "ack_deadline": NOW - timedelta(minutes=5),
            "acked_at": None,
            "stale_sealed_at": None,
        })
        # Non-harm-risk overdue page stays untouched on the window_at=None path
        other_page_id = str(uuid.uuid4())
        beat_db.pages.append({
            "page_id": other_page_id,
            "tenant_id": T1,
            "subject_kind": "escalation_task",
            "subject_id": str(uuid.uuid4()),
            "card_id": str(uuid.uuid4()),
            "contact_ref": ONCALL_CONTACT[0],
            "channel": ONCALL_CONTACT[1],
            "ack_deadline": NOW - timedelta(minutes=5),
            "acked_at": None,
            "stale_sealed_at": None,
        })

        with patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _seal=DEFAULT,
            _route_ratified=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
            _mark_beat=DEFAULT,
            _member_code=DEFAULT,
        ), patch.object(page_delivery, "beat", return_value={}):
            rep = worker.beat(beat_db, tenant_id=T1, window_at=None, now=NOW)

        self.assertEqual(rep["errors"], {}, rep)
        self.assertEqual(
            rep["page"].get("unconfigured"),
            "calendar_window (the page fires after hours)",
            rep["page"],
        )
        self.assertEqual(rep["page"].get("stale_pages"), 1, rep["page"])
        self.assertIsNotNone(beat_db.pages[0]["stale_sealed_at"])
        self.assertIsNone(beat_db.pages[1]["stale_sealed_at"])
        stale_seals = [
            e for e in beat_db.event_staging if e["literal"] == "page.stale_escalated"
        ]
        self.assertEqual(len(stale_seals), 1)
        self.assertEqual(stale_seals[0]["payload"]["page_id"], overdue_page_id)
        self.assertEqual(stale_seals[0]["payload"]["cascade"], "backup")
        self.assertEqual(stale_seals[0]["payload"]["scope"], "system")

    def test_r2_f2_hardened_dated_token_dedup_key_and_metric_key_pii_firewall(self):
        # R2-F2 (a): phone-smuggling dated tokens MUST be rejected!
        for bad_provider in (
            "tel-99-20261207",
            "u201555-20261207",
            "p91-20261207",
            "p21-20190512",
            "p-19000101",
            "tel-20261207",
            "sms-20261207",
            "phone-20261207",
            "a1b2c3-20261207",
        ):
            with self.subTest(bad_provider=bad_provider), self.assertRaises(ValueError):
                hrp.sanitize_harm_risk_metrics({"provider": bad_provider})

        # Legitimate dated provider tokens (year 2000..2099, <=2 non-adjacent prefix digits)
        for ok_provider in ("fireworks-20261207", "claude-3-sonnet-20261207", "gpt-4o-20261207"):
            with self.subTest(ok_provider=ok_provider):
                clean = hrp.sanitize_harm_risk_metrics({"provider": ok_provider})
                self.assertEqual(clean["provider"], ok_provider)

        # R2-F2 (b): HarmRiskSignal.dedup_key rejects dialling URIs & phone-digit runs
        digits_fictional = "201" + "555" + "0171"
        for bad_key in (
            "tel:" + digits_fictional,
            "provider:tel:123",
            "provider:x_tel:123",
            "sms:123",
            "provider:u201555-20261207",
            "provider:p91-20261207",
            "provider:a1b2c3d4e5f6g7",
        ):
            with self.subTest(bad_dedup_key=bad_key), self.assertRaises(ValueError):
                hrp.HarmRiskSignal(
                    signal_class="model",
                    signal_kind=hrp.BREAKER_OPEN,
                    dedup_key=bad_key,
                    metrics={"provider": "anthropic"},
                )

        # R2-F2 (c): metric dictionary keys carrying >=7 digits / phone runs are refused
        for bad_metric_key in ("metric_" + digits_fictional, "k_1234567", "a1b2c3d4e5f6g7"):
            with self.subTest(bad_metric_key=bad_metric_key), self.assertRaises(ValueError):
                hrp.sanitize_harm_risk_metrics({bad_metric_key: 1})

    def test_r2_f3_non_finite_freeze_updated_at_fails_closed_without_crashing(self):
        # R2-F3: non-finite updated_at ('infinity') on tenant_send_freeze or
        # send_policy MUST NOT raise psycopg.DataError; it normalizes to
        # since=None and fails CLOSED so BOTH freezes page immediately.
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        db.send_policy["global_send_freeze"] = ({"frozen": True}, "infinity")
        db.tenant_freeze[T1] = (True, "infinity")

        res = hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)
        self.assertEqual(res["detector_errors"], {}, res)
        self.assertEqual(res["harm_risk_pages"], 2, res)
        self.assertEqual(
            {e["dedup_key"] for e in db.episodes},
            {"freeze:global", "freeze:campus"},
        )

    def test_r2_p2_1_paging_harm_risk_arm_redacts_raw_exception_text(self):
        # R2-P2-1: on the primary configured path (window_at set + contact
        # present), an exception raised by sweep_harm_risk_pages MUST NOT leak
        # raw DB DETAIL/PII strings into PageLanePartial.
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        with patch.object(
            hrp,
            "sweep_harm_risk_pages",
            side_effect=RuntimeError("DETAIL: student@example.edu +12015550171"),
        ):
            with self.assertRaises(paging.PageLanePartial) as caught:
                paging.sweep_pages(db, tenant_id=T1, window_at=BUSINESS_HOURS, now=NOW)
        self.assertNotIn("student@example.edu", str(caught.exception))
        self.assertNotIn("555", str(caught.exception))
        self.assertIn("RuntimeError", str(caught.exception))

    def test_r2_p2_2_window_at_none_and_missing_contact_surfaces_harm_risk_unconfigured(self):
        # R2-P2-2: when BOTH window_at is None AND oncall_contacts is empty,
        # report MUST surface harm_risk_unconfigured='oncall_contact' alongside
        # harm_risk_unpaged so operators see why the harm-risk page could not fire.
        beat_db = _InMemoryHarmRiskDB(session_tenant=T1)
        beat_db.oncall_contacts.clear()
        beat_db.provider_health = [
            ("anthropic", NOW - timedelta(seconds=15), [[False, 25000]] * 4)
        ]
        with patch.multiple(
            worker,
            _handoff=DEFAULT,
            _expire=DEFAULT,
            _sweep=DEFAULT,
            _seal=DEFAULT,
            _route_ratified=DEFAULT,
            _draft_work_orders=DEFAULT,
            sweep_stale=DEFAULT,
            _appeal_clock=DEFAULT,
            _record_request_clock=DEFAULT,
            _retention_clock=DEFAULT,
            _expire_serious_event_modes=DEFAULT,
            _waiting_too_long=DEFAULT,
            _mark_beat=DEFAULT,
            _member_code=DEFAULT,
        ), patch.object(page_delivery, "beat", return_value={}):
            rep = worker.beat(beat_db, tenant_id=T1, window_at=None, now=NOW)

        self.assertEqual(rep["errors"], {}, rep)
        self.assertEqual(
            rep["page"]["unconfigured"],
            "calendar_window (the page fires after hours)",
            rep["page"],
        )
        self.assertEqual(rep["page"].get("harm_risk_unpaged"), 1, rep["page"])
        self.assertEqual(
            rep["page"].get("harm_risk_unconfigured"), "oncall_contact", rep["page"]
        )

    def test_fatal_world_errors_escape_breaker_row_and_detector_isolation(self):
        for exc_cls in (psycopg.InterfaceError, OSError, MemoryError):
            with self.subTest(scope="breaker_row", exc=exc_cls.__name__):
                db = _InMemoryHarmRiskDB(session_tenant=T1)
                db.provider_health = [
                    ("anthropic", NOW - timedelta(seconds=15), [[False, 25000]] * 4)
                ]
                row_errors: list[str] = []
                with patch.object(
                    hrp, "evaluate_breaker_open", side_effect=exc_cls("fatal outage")
                ), self.assertRaises(exc_cls):
                    hrp._collect_breaker_open(
                        db,
                        tenant_id=T1,
                        now=NOW,
                        policy=hrp.HarmRiskPolicy(),
                        row_errors=row_errors,
                    )
                self.assertEqual(row_errors, [])

            with self.subTest(scope="sweep_detector", exc=exc_cls.__name__):
                db = _InMemoryHarmRiskDB(session_tenant=T1)
                with patch.object(
                    hrp,
                    "_collect_breaker_open",
                    side_effect=exc_cls("fatal outage"),
                ), patch.object(
                    hrp,
                    "_DETECTORS",
                    ((hrp.BREAKER_OPEN, hrp._collect_breaker_open),),
                ), self.assertRaises(exc_cls):
                    hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)

        with self.subTest(scope="dead_conn_broken"):
            db = _InMemoryHarmRiskDB(session_tenant=T1)

            def _break_conn(*_args, **_kwargs):
                db.broken = True
                raise RuntimeError("socket dropped")

            with patch.object(
                hrp, "_collect_breaker_open", side_effect=_break_conn
            ), patch.object(
                hrp,
                "_DETECTORS",
                ((hrp.BREAKER_OPEN, hrp._collect_breaker_open),),
            ), self.assertRaises(RuntimeError):
                hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)

    def test_sweep_stale_pages_refuses_bare_str_or_bytes_subject_kinds(self):
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        for bad in ("harm_risk_model", b"harm_risk_model"):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                paging.sweep_stale_pages(db, tenant_id=T1, subject_kinds=bad)

    def test_cross_tenant_str_subclass_refused_by_harm_risk_and_stale_sweeps(self):
        class _CrossTenantStr(str):
            pass

        spoofed = _CrossTenantStr(T1)
        db = _InMemoryHarmRiskDB(session_tenant=T1)
        with self.assertRaises(ValueError):
            paging.sweep_stale_pages(db, tenant_id=spoofed)
        with self.assertRaises(ValueError):
            hrp.sweep_harm_risk_pages(db, tenant_id=spoofed, now=NOW)

    def test_wrapped_internal_and_exception_group_fatal_errors_escape_with_cause(self):
        from packages.spine.tenancy import TenancyContextError

        cause_iface = psycopg.InterfaceError("socket reset")
        wrapped = TenancyContextError("tenancy wrapper")
        wrapped.__cause__ = cause_iface
        internal = psycopg.InternalError("internal server error")
        group = ExceptionGroup("g", [psycopg.InterfaceError("group fatal")])

        for label, exc in (
            ("wrapped_interface", wrapped),
            ("internal_error", internal),
            ("exception_group", group),
        ):
            with self.subTest(case=label):
                db = _InMemoryHarmRiskDB(session_tenant=T1)
                with patch.object(
                    hrp, "_collect_breaker_open", side_effect=exc
                ), patch.object(
                    hrp,
                    "_DETECTORS",
                    ((hrp.BREAKER_OPEN, hrp._collect_breaker_open),),
                ), self.assertRaises(type(exc)):
                    hrp.sweep_harm_risk_pages(db, tenant_id=T1, now=NOW)

        # paging._harm_risk_arm must re-raise fatal errors with __cause__ intact
        db_page = _InMemoryHarmRiskDB(session_tenant=T1)
        with patch.object(
            hrp, "sweep_harm_risk_pages", side_effect=wrapped
        ), self.assertRaises(TenancyContextError) as caught:
            paging.sweep_pages(db_page, tenant_id=T1, window_at=BUSINESS_HOURS, now=NOW)
        self.assertIs(caught.exception.__cause__, cause_iface)


if __name__ == "__main__":
    unittest.main()
