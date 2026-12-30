"""Issue #854 — Institutional Retention Clock & Worker Shredder (Zero-DB Contract).

Zero-DB failing-first witness covering:
  1. Pure helpers: UUID canonicalization, policy_ref / retention_seconds bounds,
     report_subject_ref / parse_report_subject_ref round-trip & refusals,
     aware-datetime enforcement (never naive / wall clock), effective_expiry
     computation across pauses, and legal-hold scope validation & fail-closed
     matching.
  2. Policy establishment, legal hold, pause/resume, and clock-attachment entry
     points: authorization role sets, input refusals, and exact tenant scoping.
  3. Worker `sweep_retention` decision logic and `worker.beat` organ wiring:
     pre-expiry non-erasure, active hold respect (`retention_pauses`,
     `legal_holds`, active appeals, harm-correction reopen, sibling-slice
     protection), idempotent skip of already-shredded envelopes, single-shot
     call to `envelope.shred_envelope`, and crash/retry consistency.

Kill table — failure modes refused by this witness:
  K1. Naive datetime accepted instead of timezone-aware clock -> ValueError.
  K2. `retention_seconds` accepts bool (`True`/`False`), zero, < 60, or > 10y.
  K3. `policy_ref` accepts blanks, whitespace, control chars, or > 128 chars.
  K4. `legal_hold_matches` fails open on malformed/unknown scope shapes.
  K5. `validate_legal_hold_scope` admits extra keys, unknown kind, or bad UUID.
  K6. `effective_expiry` ignores completed pauses or subtracts negative deltas.
  K7. `sweep_retention` calls `shred_envelope` when a manual pause, legal hold,
      active appeal, harm-correction reopen, or un-expired sibling slice holds.
  K8. `sweep_retention` auto-resumes a human-placed (non-worker) pause.
  K9. `sweep_retention` calls `shred_envelope` twice on an already-shredded DEK.
  K10. `worker.beat` omits the `retention` organ or runs it after `chain`.

Fictional data only (`@example.edu`).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import inspect
import json
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import DEFAULT, MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import retention  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.notify import compose  # noqa: E402
from packages.spine.notify import correction  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.tests.staged_rows import staged_rows  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000001"
CARD_1 = "00000000-0000-4000-8000-000000000c01"
CARD_2 = "00000000-0000-4000-8000-000000000c02"
REP_1 = "00000000-0000-4000-8000-000000000a01"
REP_2 = "00000000-0000-4000-8000-000000000a02"
DEK_1 = "00000000-0000-4000-8000-000000000d01"
CLK_1 = "00000000-0000-4000-8000-000000000e01"
PAUSE_1 = "00000000-0000-4000-8000-000000000f01"
HOLD_1 = "00000000-0000-4000-8000-000000000b01"
APPEAL_1 = "00000000-0000-4000-8000-000000000901"

FIXED_T0 = datetime(2026, 10, 1, 12, 0, 0, tzinfo=timezone.utc)


class RetentionPureContractTest(unittest.TestCase):
    """Zero-DB contract tests for pure retention validation & matching helpers."""

    def test_report_subject_ref_roundtrip_and_refusals(self):
        upper = REP_1.upper()
        ref = retention.report_subject_ref(upper)
        self.assertEqual(ref, f"report:{REP_1}")
        self.assertEqual(retention.parse_report_subject_ref(ref), REP_1)
        self.assertEqual(
            retention.parse_report_subject_ref(f"report:{upper}"), REP_1
        )
        for bad in ("", "report:", "report:not-a-uuid", f"card:{CARD_1}",
                    f"report:{REP_1} ", f" report:{REP_1}", None, 123):
            self.assertIsNone(
                retention.parse_report_subject_ref(bad),  # type: ignore[arg-type]
                f"must reject malformed subject_ref {bad!r}",
            )
        with self.assertRaises(ValueError):
            retention.report_subject_ref("not-a-uuid")

    def test_retention_seconds_and_policy_ref_bounds(self):
        # Lawful boundaries
        self.assertEqual(
            retention._validate_retention_seconds(retention.MIN_RETENTION_SECONDS),
            retention.MIN_RETENTION_SECONDS,
        )
        self.assertEqual(
            retention._validate_retention_seconds(retention.MAX_RETENTION_SECONDS),
            retention.MAX_RETENTION_SECONDS,
        )
        # Refused values (including bool trap!)
        for bad in (True, False, 0, -1, 59, retention.MAX_RETENTION_SECONDS + 1,
                    "3600", 3600.0, None):
            with self.assertRaises(ValueError, msg=f"must refuse {bad!r}"):
                retention._validate_retention_seconds(bad)  # type: ignore[arg-type]

        self.assertEqual(
            retention._validate_policy_ref("meridian-content-7d"),
            "meridian-content-7d",
        )
        for bad_ref in ("", "   ", "has space", "line\nbreak", "a" * 129,
                        "non-ascii-\u00e9", "\x00bad", None):
            with self.assertRaises(ValueError, msg=f"must refuse {bad_ref!r}"):
                retention._validate_policy_ref(bad_ref)  # type: ignore[arg-type]

    def test_require_aware_utc_refuses_naive_datetimes(self):
        naive = datetime(2026, 10, 1, 12, 0, 0)
        with self.assertRaises(ValueError):
            retention._require_aware_utc(naive, "now")
        plus2 = datetime(2026, 10, 1, 14, 0, 0, tzinfo=timezone(timedelta(hours=2)))
        self.assertEqual(retention._require_aware_utc(plus2, "now"), FIXED_T0)

    def test_effective_expiry_extends_by_completed_pauses_only(self):
        nominal = FIXED_T0 + timedelta(days=7)
        # No pauses -> nominal
        self.assertEqual(retention.effective_expiry(nominal, []), nominal)
        # One completed 2-day pause + one still-open pause -> +2 days
        pauses = [
            (FIXED_T0 + timedelta(days=2), FIXED_T0 + timedelta(days=4)),
            (FIXED_T0 + timedelta(days=6), None),
        ]
        self.assertEqual(
            retention.effective_expiry(nominal, pauses),
            nominal + timedelta(days=2),
        )
        # Reversed / negative pause interval is clamped to 0, never shortens clock
        reversed_pause = [
            (FIXED_T0 + timedelta(days=5), FIXED_T0 + timedelta(days=3)),
        ]
        self.assertEqual(
            retention.effective_expiry(nominal, reversed_pause),
            nominal,
        )
        # [P1 #5] Overlapping pauses [T0+1d, T0+10d] and [T0+2d, T0+10d] merge to +9d (NOT +17d!)
        overlapping = [
            (FIXED_T0 + timedelta(days=1), FIXED_T0 + timedelta(days=10)),
            (FIXED_T0 + timedelta(days=2), FIXED_T0 + timedelta(days=10)),
        ]
        self.assertEqual(
            retention.effective_expiry(nominal, overlapping),
            nominal + timedelta(days=9),
        )
        # Partially overlapping + disjoint pauses coalesce cleanly
        mixed = [
            (FIXED_T0 + timedelta(days=3), FIXED_T0 + timedelta(days=6)),
            (FIXED_T0 + timedelta(days=1), FIXED_T0 + timedelta(days=4)),
            (FIXED_T0 + timedelta(days=8), FIXED_T0 + timedelta(days=10)),
        ]
        self.assertEqual(
            retention.effective_expiry(nominal, mixed),
            nominal + timedelta(days=7),  # [1..6] (5d) + [8..10] (2d) = 7d
        )

    def test_validate_legal_hold_scope_and_fail_closed_matching(self):
        # Valid write-time scopes canonicalize UUIDs
        self.assertEqual(
            retention.validate_legal_hold_scope(
                {"kind": "card", "card_id": CARD_1.upper()}
            ),
            {"kind": "card", "card_id": CARD_1},
        )
        self.assertEqual(
            retention.validate_legal_hold_scope(
                {"kind": "report", "report_id": REP_1.upper()}
            ),
            {"kind": "report", "report_id": REP_1},
        )
        self.assertEqual(
            retention.validate_legal_hold_scope({"kind": "tenant"}),
            {"kind": "tenant"},
        )
        self.assertEqual(
            retention.validate_legal_hold_scope(
                {"kind": "person", "person_ref": "member-a@example.edu"}
            ),
            {"kind": "person", "person_ref": "member-a@example.edu"},
        )

        # Invalid write-time scopes refused loudly
        for bad_scope in (
            None, [], {}, {"kind": "unknown"},
            {"kind": "card"}, {"kind": "card", "card_id": "bad-uuid"},
            {"kind": "card", "card_id": CARD_1, "extra": 1},
            {"kind": "report", "report_id": "bad"},
            {"kind": "tenant", "card_id": CARD_1},
            {"kind": "person", "person_ref": "   "},
        ):
            with self.assertRaises(ValueError, msg=f"must refuse {bad_scope!r}"):
                retention.validate_legal_hold_scope(bad_scope)

        # Matching logic: targeted matches & non-matches
        matched, _ = retention.legal_hold_matches(
            {"kind": "card", "card_id": CARD_1.upper()},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertTrue(matched)
        matched, _ = retention.legal_hold_matches(
            {"kind": "card", "card_id": CARD_2},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertFalse(matched)

        matched, _ = retention.legal_hold_matches(
            {"kind": "report", "report_id": REP_1},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertTrue(matched)
        matched, _ = retention.legal_hold_matches(
            {"kind": "report", "report_id": REP_2},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertFalse(matched)

        matched, _ = retention.legal_hold_matches(
            {"kind": "person", "person_ref": "member-a@example.edu"},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertTrue(matched)
        matched, _ = retention.legal_hold_matches(
            {"kind": "person", "person_ref": "member-b@example.edu"},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertFalse(matched)

        matched, _ = retention.legal_hold_matches(
            {"kind": "tenant"},
            card_id=CARD_1, report_id=REP_1, person_ref="member-a@example.edu",
        )
        self.assertTrue(matched)

        # CRITICAL fail-closed: malformed or unknown active hold scope MUST HOLD
        # [P1 #4] Including extra keys on card/report/person/tenant scopes!
        for weird in (
            None, "bad", {}, {"kind": "future_scope"},
            {"kind": "card", "card_id": "not-a-uuid"},
            {"kind": "card", "card_id": CARD_2, "extra": "leak"},
            {"kind": "report"},
            {"kind": "report", "report_id": REP_2, "extra": 1},
            {"kind": "person", "person_ref": ""},
            {"kind": "person", "person_ref": "member-b@example.edu", "extra": 1},
            {"kind": "tenant", "extra": 1},
        ):
            matched, detail = retention.legal_hold_matches(
                weird,
                card_id=CARD_1, report_id=REP_1,
                person_ref="member-a@example.edu",
            )
            self.assertTrue(
                matched,
                f"active hold with unrecognized scope {weird!r} MUST fail closed",
            )
            self.assertIn("fail_closed", detail)

        # [P1 #4] _sealed_scope_summary strict whitelist: never leaks person_ref or extra keys
        self.assertEqual(
            retention._sealed_scope_summary({"kind": "card", "card_id": CARD_1, "secret": "x"}),
            {"kind": "card", "card_id": CARD_1},
        )
        self.assertEqual(
            retention._sealed_scope_summary({"kind": "report", "report_id": REP_1, "secret": "x"}),
            {"kind": "report", "report_id": REP_1},
        )
        self.assertEqual(
            retention._sealed_scope_summary({"kind": "tenant", "secret": "x"}),
            {"kind": "tenant"},
        )
        self.assertEqual(
            retention._sealed_scope_summary(
                {"kind": "person", "person_ref": "member-a@example.edu", "secret": "x"}
            ),
            {"kind": "person", "person_ref_redacted": True},
        )
        self.assertEqual(
            retention._sealed_scope_summary({"kind": "unknown_kind", "secret": "x"}),
            {"kind": "unknown"},
        )

    def test_ruling_48_envelope_signature_preserved(self):
        sig = inspect.signature(envelope.shred_envelope)
        self.assertEqual(list(sig.parameters), ["conn", "tenant_id", "dek_id"])


class RetentionWorkerWiringContractTest(unittest.TestCase):
    """Zero-DB contract tests for `worker.beat` retention organ wiring & ordering."""

    def test_worker_beat_runs_retention_before_chain_with_injected_clock(self):
        order: list[str] = []
        conn = MagicMock(closed=False)
        conn.cursor.return_value.__enter__.return_value = MagicMock()

        def record(name, ret):
            def _fn(*args, **kwargs):
                order.append((name, kwargs.get("now")))
                return ret
            return _fn

        with patch.multiple(
            worker,
            _handoff=MagicMock(side_effect=record("emergency_handoff", {})),
            _expire=MagicMock(side_effect=record("lifecycle", {})),
            _sweep=MagicMock(side_effect=record("last_inch", {})),
            _retention_clock=MagicMock(
                side_effect=record("retention", {"shredded": 1})
            ),
            _seal=MagicMock(side_effect=record("chain", {"sealed": 1})),
            _draft_work_orders=MagicMock(side_effect=record("workorder", {})),
            sweep_stale=MagicMock(side_effect=record("stale", {})),
            _appeal_clock=MagicMock(side_effect=record("appeal_clock", {})),
            _record_request_clock=MagicMock(
                side_effect=record("record_request_clock", {})
            ),
            _page_lane=MagicMock(
                return_value={
                    "unconfigured": "calendar_window (the page fires after hours)"
                }
            ),
            _expire_serious_event_modes=MagicMock(
                side_effect=record("serious_event_expiry", [])
            ),
            _waiting_too_long=MagicMock(return_value=None),
            _mark_beat=MagicMock(return_value=None),
        ), patch("packages.spine.page_delivery.beat", return_value={}):
            out = worker.beat(conn, tenant_id=T1, now=FIXED_T0)

        self.assertEqual(out["errors"], {})
        self.assertEqual(out["retention"], {"shredded": 1})
        names = [n for n, _ in order]
        self.assertIn("retention", names)
        self.assertIn("chain", names)
        self.assertLess(
            names.index("retention"),
            names.index("chain"),
            "retention organ must run BEFORE chain so staged retention.* "
            "events fold and anchor on the same beat",
        )
        ret_now = dict(order)["retention"]
        self.assertEqual(ret_now, FIXED_T0)


class _ScriptedCursor:
    """Minimal cursor matching SQL substrings to deterministic canned results."""

    def __init__(self, handlers, connection=None):
        self.handlers = handlers
        self.connection = connection
        self.executed: list[tuple[str, object]] = []
        self._result: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self.executed.append((norm, params))
        for predicate, action in self.handlers:
            if predicate(norm, params):
                if callable(action):  # once for each event it writes
                    self._result = [
                        row for one in staged_rows(norm, params)
                        for row in action(norm, one) or ()]
                else:
                    self._result = list(action) if action is not None else []
                return
        self._result = []

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _ScriptedConn:
    def __init__(
        self,
        handlers,
        *,
        autocommit: bool = True,
        isolation_level=None,
        transaction_status=psycopg.pq.TransactionStatus.IDLE,
    ):
        self.handlers = handlers
        self.closed = False
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=transaction_status)
        self.executed: list[tuple[str, object]] = []
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _ScriptedCursor(self.handlers, connection=self)
        orig_exec = cur.execute

        def tracked(sql, params=None):
            orig_exec(sql, params)
            self.executed.append(cur.executed[-1])

        cur.execute = tracked
        return cur

    @contextmanager
    def transaction(self):
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            raise
        self.tx_committed += 1


class RetentionExecutionContractTest(unittest.TestCase):
    """Zero-DB behavioral & kill-table tests over `packages.spine.retention`."""

    def _base_handlers(self, *, tenant=T1):
        return [
            (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
            (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
            (
                lambda sql, _p: "FROM spine.operators" in sql and "FROM spine.appeals" not in sql,
                [(True,)],
            ),
            (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
            (
                lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE SKIP LOCKED" in sql,
                [("received", "none")],
            ),
            (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(DEK_1,)]),
        ]

    def test_establish_policy_refuses_unauthorized_and_backdated_supersession(self):
        conn = _ScriptedConn(self._base_handlers())
        with patch("packages.spine.retention.holds_role", return_value=False):
            with self.assertRaises(PermissionError):
                retention.establish_retention_policy(
                    conn,
                    tenant_id=T1,
                    policy_ref="meridian-7d",
                    retention_seconds=7 * 86400,
                    established_by="r-okafor",
                    now=FIXED_T0,
                )
        self.assertEqual(conn.tx_committed, 0)
        self.assertEqual(conn.tx_rolled_back, 1)

        # Superseding with timestamp earlier than prior established_at refuses
        prior_t = FIXED_T0 + timedelta(days=5)
        conn2 = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql,
                    [("00000000-0000-4000-8000-000000000077", "old-pol", prior_t)],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.establish_retention_policy(
                    conn2,
                    tenant_id=T1,
                    policy_ref="newer-pol",
                    retention_seconds=14 * 86400,
                    established_by="dean-rivera",
                    now=FIXED_T0,
                )
        self.assertEqual(conn2.tx_committed, 0)
        self.assertEqual(conn2.tx_rolled_back, 1)

    def test_person_scoped_legal_hold_omits_raw_person_ref_from_sealed_event(self):
        staged: list[dict] = []

        def capture_stage(_sql, params):
            staged.append(json.loads(params[2]))
            return []

        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
                (
                    lambda sql, _p: "INSERT INTO spine.legal_holds" in sql,
                    [(HOLD_1, FIXED_T0)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    capture_stage,
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            out = retention.place_legal_hold(
                conn,
                tenant_id=T1,
                scope={"kind": "person", "person_ref": "member-secret@example.edu"},
                placed_by="shield-officer",
                reason="Fictional litigation preservation.",
                now=FIXED_T0,
            )
        self.assertEqual(out["hold_id"], HOLD_1)
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["scope"], {"kind": "person", "person_ref_redacted": True})
        self.assertNotIn("member-secret@example.edu", json.dumps(staged[0]))
        self.assertEqual(
            staged[0]["_actor"], {"type": "human", "ref": "shield-officer"}
        )

    def test_sweep_respects_manual_pause_and_never_auto_resumes_or_shreds(self):
        staged: list[tuple[str, dict]] = []
        clock_updates: list[tuple] = []

        def capture_stage(_sql, params):
            staged.append((params[1], json.loads(params[2])))
            return []

        def capture_update(_sql, params):
            clock_updates.append(params)
            return []

        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql,
                    [(PAUSE_1, "discovery", FIXED_T0 - timedelta(days=1), None)],
                ),
                (lambda sql, _p: "FROM spine.event_staging" in sql, []),
                (lambda sql, _p: "FROM spine.events" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "UPDATE spine.retention_clocks SET state = 'paused'" in sql,
                    capture_update,
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    capture_stage,
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(
                conn, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res.get("held"), 1)
        self.assertNotIn("shredded", res)
        self.assertNotIn("resumed", res)
        self.assertEqual(len(clock_updates), 1)
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0][1]["pause_id"], PAUSE_1)
        self.assertEqual(staged[0][1]["cause"], "discovery")
        self.assertEqual(
            staged[0][1]["_actor"],
            {"type": "system_job", "ref": retention.WORKER_ACTOR_REF},
        )

    def test_sweep_fails_closed_on_paused_state_without_pause_rows(self):
        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(
                conn, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res.get("held"), 1)
        self.assertEqual(res["held_details"][0]["reasons"], ["clock_state_paused"])

    def test_sweep_skips_already_shredded_and_locked_clocks_idempotently(self):
        # Case A: already shredded DEK -> zero shred_envelope calls, zero staging
        conn_done = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", FIXED_T0)],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(
                conn_done, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res, {"already_shredded": 1})

        # Case B: locked by concurrent worker -> skipped_locked
        conn_locked = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res_l = retention.sweep_retention(
                conn_locked, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res_l, {"skipped_locked": 1})

    def test_sweep_holds_on_harm_correction_reopen_and_sibling_slice(self):
        # Harm-correction reopen -> discovery pause, never shreds
        staged_hc: list[dict] = []
        conn_hc = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "reopened_for_correction", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql,
                    [(PAUSE_1,)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda _s, p: staged_hc.append(json.loads(p[2])) or [],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res_hc = retention.sweep_retention(
                conn_hc, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res_hc.get("held"), 1)
        self.assertEqual(staged_hc[0]["cause"], "discovery")
        self.assertEqual(staged_hc[0]["reasons"], ["harm_correction_reopen"])

        # Sibling report on same slice with later expiry -> holds, never shreds
        clk2 = "00000000-0000-4000-8000-000000000e02"
        conn_sib = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [
                        (REP_1, "first words", "received", "none"),
                        (REP_2, "second words", "received", "none"),
                    ],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,), (clk2,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [
                        (CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running"),
                        (clk2, f"report:{REP_2}", "report_content", "pol-30d", FIXED_T0 + timedelta(days=30), "running"),
                    ],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql,
                    [(PAUSE_1,)],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res_sib = retention.sweep_retention(
                conn_sib, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res_sib.get("held"), 1)
        self.assertIn(
            "sibling_slice_report_not_due",
            res_sib["held_details"][0]["reasons"],
        )

    def test_sweep_resumes_cleared_worker_pause_shreds_once_and_rolls_back_on_crash(self):
        due_t = FIXED_T0 + timedelta(days=8)
        paused_at = FIXED_T0 + timedelta(days=7)
        nominal_exp = FIXED_T0 + timedelta(days=6)
        staged: list[tuple[str, dict]] = []

        def make_conn():
            return _ScriptedConn(
                self._base_handlers()
                + [
                    (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                    (
                        lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                        [(CARD_1, "member-a@example.edu")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(DEK_1, "report_content", None)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                        [(REP_1, "report words", "received", "none")],
                    ),
                    (
                        lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                        [(CLK_1,)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(CLK_1, f"report:{REP_1}", "report_content", "pol-6d", nominal_exp, "paused")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_pauses" in sql,
                        [(PAUSE_1, "hold", paused_at, None)],
                    ),
                    (
                        lambda sql, _p: "payload->>'managed_by'" in sql and "FROM spine.event_staging" in sql,
                        [("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF)],
                    ),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.appeals" in sql, []),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda s, p: staged.append((s, json.loads(p[2]))) or [],
                    ),
                ]
            )

        # (a) Simulated WORLD crash inside shred_envelope rolls back the clock transaction
        conn_crash = make_conn()
        with patch(
            "packages.spine.retention.shred_envelope",
            side_effect=OSError("simulated crash"),
        ):
            with self.assertRaises(OSError):
                retention.sweep_retention(conn_crash, tenant_id=T1, now=due_t)
        self.assertEqual(conn_crash.tx_rolled_back, 1)

        # (b) Clean retry resumes worker pause, calls shred_envelope once, stages retention.shredded
        staged.clear()
        conn_ok = make_conn()
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(conn_ok, tenant_id=T1, now=due_t)
        mock_shred.assert_called_once_with(conn_ok, tenant_id=T1, dek_id=DEK_1)
        self.assertEqual(res, {"shredded": 1, "resumed": 1})
        # Staged both retention.clock_resumed AND retention.shredded with {clock, policy}
        self.assertEqual(len(staged), 2)
        self.assertIn("retention.clock_resumed", staged[0][0])
        self.assertIn("retention.shredded", staged[1][0])
        shred_payload = staged[1][1]
        self.assertEqual(shred_payload["policy"], "pol-6d")
        self.assertEqual(shred_payload["dek_ref"], DEK_1)
        self.assertEqual(shred_payload["clock"]["clock_id"], CLK_1)
        self.assertEqual(
            shred_payload["clock"]["effective_expires_at"],
            (nominal_exp + timedelta(days=1)).isoformat(),
        )

    def test_p0_1_sibling_report_scoped_hold_blocks_shared_slice_shred(self):
        """[P0 #1] R1 expired + R2 on SAME slice under report-scoped legal hold -> NO shred."""
        clk2 = "00000000-0000-4000-8000-000000000e02"
        due_t = FIXED_T0 + timedelta(days=8)
        staged: list[tuple[str, dict]] = []
        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [
                        (REP_1, "first words", "received", "none"),
                        (REP_2, "second words", "received", "none"),
                    ],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,), (clk2,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [
                        (CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0 + timedelta(days=7), "running"),
                        (clk2, f"report:{REP_2}", "report_content", "pol-7d", FIXED_T0 + timedelta(days=7), "running"),
                    ],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql,
                    [(HOLD_1, {"kind": "report", "report_id": REP_2})],
                ),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql,
                    [(PAUSE_1,)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda s, p: staged.append((s, json.loads(p[2]))) or [],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        mock_shred.assert_not_called()
        self.assertEqual(res.get("held"), 2)
        self.assertNotIn("shredded", res)
        self.assertIn("legal_hold:report", res["held_details"][0]["reasons"])

    def test_p0_2_two_report_slice_resumes_and_shreds_together_without_deadlock(self):
        """[P0 #2] Both clocks worker-paused on shared slice -> hold lifted -> BOTH resume & shred ONCE."""
        clk2 = "00000000-0000-4000-8000-000000000e02"
        pause2 = "00000000-0000-4000-8000-000000000f02"
        due_t = FIXED_T0 + timedelta(days=10)
        paused_at = FIXED_T0 + timedelta(days=8)
        nominal_exp = FIXED_T0 + timedelta(days=7)
        staged: list[tuple[str, dict]] = []

        def pauses_for(_sql, params):
            cid = str(params[1])
            if cid == CLK_1:
                return [(PAUSE_1, "hold", paused_at, None)]
            return [(pause2, "hold", paused_at, None)]

        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [
                        (REP_1, "first words", "received", "none"),
                        (REP_2, "second words", "received", "none"),
                    ],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,), (clk2,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [
                        (CLK_1, f"report:{REP_1}", "report_content", "pol-7d", nominal_exp, "paused"),
                        (clk2, f"report:{REP_2}", "report_content", "pol-7d", nominal_exp, "paused"),
                    ],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, pauses_for),
                (
                    lambda sql, _p: "payload->>'managed_by'" in sql and "FROM spine.event_staging" in sql,
                    [("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF)],
                ),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                    lambda s, p: staged.append((s, json.loads(p[2]))) or [],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        mock_shred.assert_called_once_with(conn, tenant_id=T1, dek_id=DEK_1)
        self.assertEqual(res.get("resumed"), 2)
        self.assertEqual(res.get("shredded"), 2)
        shred_events = [p for s, p in staged if "retention.shredded" in s]
        self.assertEqual(len(shred_events), 2)

    def test_p0_3_active_emergency_overlay_holds_report_from_shredding(self):
        """[P0 #3] Life-safety: cards.overlay IN ('engaged', 'contact_attempted') MUST NOT shred."""
        for overlay in ("engaged", "contact_attempted"):
            staged: list[dict] = []
            conn = _ScriptedConn(
                self._base_handlers()
                + [
                    (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                    (
                        lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                        [(CARD_1, "member-a@example.edu")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(DEK_1, "report_content", None)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                        [(REP_1, "emergency words", "received", overlay)],
                    ),
                    (
                        lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                        [(CLK_1,)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(CLK_1, f"report:{REP_1}", "report_content", "pol-60s", FIXED_T0, "running")],
                    ),
                    (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.appeals" in sql, []),
                    (
                        lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql,
                        [(PAUSE_1,)],
                    ),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda _s, p: staged.append(json.loads(p[2])) or [],
                    ),
                ]
            )
            with patch("packages.spine.retention.shred_envelope") as mock_shred:
                res = retention.sweep_retention(
                    conn, tenant_id=T1, now=FIXED_T0 + timedelta(seconds=120)
                )
            mock_shred.assert_not_called()
            self.assertEqual(res.get("held"), 1)
            self.assertIn("active_emergency_overlay", res["held_details"][0]["reasons"])
            self.assertEqual(staged[0]["cause"], "hold")
            self.assertIn("active_emergency_overlay", staged[0]["reasons"])

    def test_p2_8_rejects_backdated_lift_backdated_resume_and_shredded_resume(self):
        """[P2 #8] lift_legal_hold < placed_at, resume < paused_at, resume on shredded DEK refused."""
        # 1. lift_legal_hold with now < placed_at
        conn_lift = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "card", "card_id": CARD_1}, FIXED_T0 + timedelta(days=2), None)],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.lift_legal_hold(
                    conn_lift,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason="Fictional backdated lift.",
                    now=FIXED_T0,
                )

        # 2. resume_retention_clock when DEK already shredded
        conn_shred = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql,
                    [(DEK_1, FIXED_T0)],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.resume_retention_clock(
                    conn_shred,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason="Fictional resume after shred.",
                    now=FIXED_T0 + timedelta(days=1),
                )

        # 3. resume_retention_clock when now < paused_at
        conn_back = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0 + timedelta(days=7), "paused")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql,
                    [(DEK_1, None)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql,
                    [(PAUSE_1, "hold", FIXED_T0 + timedelta(days=5), None)],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.resume_retention_clock(
                    conn_back,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason="Fictional backdated resume.",
                    now=FIXED_T0 + timedelta(days=2),
                )

    def test_p1_6_migration_pins_search_path_on_trigger_function(self):
        """[P1 #6] `0156` pins `SET search_path = pg_catalog, pg_temp` on trigger function."""
        sql_path = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db/migrations/0156_institutional_retention_schedule.sql"
        )
        sql = sql_path.read_text()
        self.assertIn("CREATE FUNCTION spine.a_retention_policy_is_kept()", sql)
        self.assertIn("SET search_path = pg_catalog, pg_temp", sql)

    def test_p1_5_resume_retention_clock_merges_overlapping_pauses(self):
        """[P1 #5] Overlapping pauses [T0+1d, T0+10d] and [T0+2d, T0+10d] add +9d, not +17d."""
        pause2 = "00000000-0000-4000-8000-000000000f02"
        nominal = FIXED_T0 + timedelta(days=7)
        resume_t = FIXED_T0 + timedelta(days=10)
        # Simultaneous resume of two overlapping open pauses
        conn_sim = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", nominal, "paused")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "member-a@example.edu")]),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql,
                    [(DEK_1, None)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql,
                    [
                        (PAUSE_1, "hold", FIXED_T0 + timedelta(days=1), None),
                        (pause2, "discovery", FIXED_T0 + timedelta(days=2), None),
                    ],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            out_sim = retention.resume_retention_clock(
                conn_sim,
                tenant_id=T1,
                clock_id=CLK_1,
                resumed_by="shield-officer",
                reason="Fictional release of both overlapping pauses.",
                now=resume_t,
            )
        self.assertEqual(out_sim["effective_expires_at"], nominal + timedelta(days=9))
        self.assertEqual(out_sim["state"], "running")

        # Sequential resume: PAUSE_1 already completed [T0+1d, T0+10d] (already shifted
        # expires_at to nominal+9d), now resuming overlapping pause2 [T0+2d, T0+10d] adds +0d!
        conn_seq = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", nominal + timedelta(days=9), "paused")],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "member-a@example.edu")]),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql,
                    [(DEK_1, None)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql,
                    [
                        (PAUSE_1, "hold", FIXED_T0 + timedelta(days=1), resume_t),
                        (pause2, "discovery", FIXED_T0 + timedelta(days=2), None),
                    ],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            out_seq = retention.resume_retention_clock(
                conn_seq,
                tenant_id=T1,
                clock_id=CLK_1,
                pause_id=pause2,
                resumed_by="shield-officer",
                reason="Fictional sequential release.",
                now=resume_t,
            )
        self.assertEqual(out_seq["effective_expires_at"], nominal + timedelta(days=9))

    def test_p2_9_and_p2_10_candidate_excludes_shredded_and_checks_emergency_appeals(self):
        """[P2 #9, #10] Candidate SQL filters `d.shredded_at IS NULL`; appeals SQL checks `concerns->'emergency'`."""
        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, [(APPEAL_1,)]),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1,)]),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(
                conn, tenant_id=T1, now=FIXED_T0 + timedelta(days=1)
            )
        mock_shred.assert_not_called()
        self.assertEqual(res.get("held"), 1)
        sqls = [sql for sql, _ in conn.executed]
        cand_sql = next(s for s in sqls if "SELECT DISTINCT r.card_id" in s)
        self.assertIn("d.shredded_at IS NULL", cand_sql)
        appeal_sql = next(s for s in sqls if "FROM spine.appeals" in s)
        self.assertIn("concerns->'emergency'->>'card_id'", appeal_sql)
        self.assertIn("concerns->'emergency'->>'report_id'", appeal_sql)

    def test_d1_partial_dek_lock_skips_slice_without_shredding(self):
        """[P0 D1] Partial slice DEK lock (D1a ai_prose locked; D1b report_content locked) -> skipped_locked == 1."""
        dek_prose = "00000000-0000-4000-8000-000000000d02"
        due_t = FIXED_T0 + timedelta(days=1)

        # D1a: ai_prose locked by concurrent session, report_content unlocked
        conn_d1a = _ScriptedConn(
            [
                (
                    lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql,
                    [(dek_prose,), (DEK_1,)],
                ),
            ]
            + self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred_a:
            res_a = retention.sweep_retention(conn_d1a, tenant_id=T1, now=due_t)
        mock_shred_a.assert_not_called()
        self.assertEqual(res_a, {"skipped_locked": 1})

        # D1b: report_content locked by concurrent session, ai_prose unlocked
        conn_d1b = _ScriptedConn(
            [
                (
                    lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql,
                    [(dek_prose,), (DEK_1,)],
                ),
            ]
            + self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(dek_prose, "ai_prose", None)],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred_b:
            res_b = retention.sweep_retention(conn_d1b, tenant_id=T1, now=due_t)
        mock_shred_b.assert_not_called()
        self.assertEqual(res_b, {"skipped_locked": 1})

    def test_d2_worker_pause_after_clock_now_refuses_resume_and_shred(self):
        """[P1 D2] Open worker_pause with paused_at > now MUST hold (never resume_at < paused_at or shred)."""
        expires_at = FIXED_T0 + timedelta(days=7)
        paused_at = FIXED_T0 + timedelta(days=10)
        earlier_now = FIXED_T0 + timedelta(days=9)
        pause_updates: list[tuple] = []

        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql,
                    [(DEK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", expires_at, "paused")],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql,
                    [(PAUSE_1, "hold", paused_at, None)],
                ),
                (
                    lambda sql, _p: "payload->>'managed_by'" in sql and "FROM spine.event_staging" in sql,
                    [("system_job", retention.WORKER_ACTOR_REF, retention.WORKER_ACTOR_REF)],
                ),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "UPDATE spine.retention_pauses SET resumed_at" in sql,
                    lambda _s, p: pause_updates.append(p) or [],
                ),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(conn, tenant_id=T1, now=earlier_now)
        mock_shred.assert_not_called()
        self.assertEqual(pause_updates, [], "must never write resumed_at < paused_at")
        self.assertEqual(res.get("held"), 1)
        self.assertEqual(res.get("shredded", 0), 0)
        self.assertEqual(res.get("resumed", 0), 0)
        self.assertIn(
            "worker_pause_after_clock_now",
            res["held_details"][0]["reasons"],
        )

    def test_w1_canonical_locks_skip_contended_hold_appeal_card_and_refuse_shredded_hold(self):
        """[P0 W1] sweep_retention takes non-blocking canonical locks (legal_hold, appeal, slice,
        cards FOR SHARE SKIP LOCKED); place_legal_hold takes EXCL lock and refuses already-shredded targets."""
        due_t = FIXED_T0 + timedelta(days=1)

        def make_due_handlers(overrides):
            return (
                overrides
                + self._base_handlers()
                + [
                    (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                    (
                        lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                        [(CARD_1, "member-a@example.edu")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(DEK_1, "report_content", None)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                        [(REP_1, "report words", "received", "none")],
                    ),
                    (
                        lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                        [(CLK_1,)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                    ),
                    (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.appeals" in sql, []),
                ]
            )

        # (a) Contended legal-hold lock -> skipped_locked == 1, NO shred
        conn_lh = _ScriptedConn(
            make_due_handlers([
                (
                    lambda sql, p: "pg_try_advisory_xact_lock_shared" in sql and p and "legal_hold" in str(p[0]),
                    [(False,)],
                ),
            ])
        )
        with patch("packages.spine.retention.shred_envelope") as m_lh:
            res_lh = retention.sweep_retention(conn_lh, tenant_id=T1, now=due_t)
        m_lh.assert_not_called()
        self.assertEqual(res_lh, {"skipped_locked": 1})

        # (b) Contended appeal lock -> skipped_locked == 1, NO shred
        conn_ap = _ScriptedConn(
            make_due_handlers([
                (
                    lambda sql, p: "pg_try_advisory_xact_lock_shared" in sql and p and ":appeal" in str(p[0]),
                    [(False,)],
                ),
            ])
        )
        with patch("packages.spine.retention.shred_envelope") as m_ap:
            res_ap = retention.sweep_retention(conn_ap, tenant_id=T1, now=due_t)
        m_ap.assert_not_called()
        self.assertEqual(res_ap, {"skipped_locked": 1})

        # (c) Contended spine.cards FOR SHARE SKIP LOCKED -> skipped_locked == 1, NO shred
        conn_card = _ScriptedConn(
            make_due_handlers([
                (
                    lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE SKIP LOCKED" in sql,
                    [],
                ),
            ])
        )
        with patch("packages.spine.retention.shred_envelope") as m_card:
            res_card = retention.sweep_retention(conn_card, tenant_id=T1, now=due_t)
        m_card.assert_not_called()
        self.assertEqual(res_card, {"skipped_locked": 1})

        # (d) place_legal_hold acquires canonical EXCL advisory lock and refuses already-shredded card/report
        conn_hold_shred = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FILTER" in sql,
                    [(1, 0)],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaisesRegex(ValueError, "already shredded"):
                retention.place_legal_hold(
                    conn_hold_shred,
                    tenant_id=T1.upper(),
                    scope={"kind": "card", "card_id": CARD_1},
                    placed_by="shield-officer",
                    reason="Fictional hold after shred.",
                    now=due_t,
                )
        lock_calls = [
            (s, p) for s, p in conn_hold_shred.executed if "pg_advisory_xact_lock(" in s
        ]
        self.assertGreaterEqual(len(lock_calls), 1)
        self.assertIn(f"retention:legal_hold:{T1}", str(lock_calls[0][1]))

    def test_w2_understanding_hold_partial_shred_recovery_and_slice_lock_key(self):
        """[P0 W2] Holds base='understanding', discovers partially-shredded slices across ALL DEK classes,
        shreds surviving ai_prose when report_content already shredded, and canonicalizes slice_lock_key."""
        due_t = FIXED_T0 + timedelta(days=1)
        dek_prose = "00000000-0000-4000-8000-000000000d02"

        # (a) Canonical _slice_lock_key shared between envelope, retention, and understand.runs
        self.assertEqual(
            envelope._slice_lock_key(T1.upper(), "member-a@example.edu", f" {CARD_1.upper()} "),
            envelope._slice_lock_key(T1, "member-a@example.edu", CARD_1),
        )
        self.assertEqual(
            envelope._slice_lock_key(T1, "", CARD_1),
            envelope._slice_lock_key(T1, None, CARD_1),
        )

        # (b) base='understanding' holds the slice with reason 'active_understanding'
        conn_u = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report words", "understanding", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1,)]),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_u:
            res_u = retention.sweep_retention(conn_u, tenant_id=T1, now=due_t)
        mock_u.assert_not_called()
        self.assertEqual(res_u.get("held"), 1)
        self.assertIn("active_understanding", res_u["held_details"][0]["reasons"])

        # (c) Partial shred (report_content shredded, ai_prose still live) -> MUST NOT skip!
        conn_part = _ScriptedConn(
            [
                (
                    lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql,
                    [(dek_prose,), (DEK_1,)],
                ),
            ]
            + self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(dek_prose, "ai_prose", None), (DEK_1, "report_content", FIXED_T0)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_part:
            res_part = retention.sweep_retention(conn_part, tenant_id=T1, now=due_t)
        mock_part.assert_called_once()
        self.assertEqual(res_part.get("shredded"), 1)
        cand_sql = next(
            s for s, _ in conn_part.executed if "SELECT DISTINCT r.card_id" in s
        )
        self.assertIn("EXISTS (", cand_sql)
        self.assertIn("FROM spine.dek_registry d", cand_sql)
        self.assertNotIn("d.data_class = k.data_class", cand_sql)

    def test_w3_unconfessed_harm_correction_holds_non_reopened_active_card(self):
        """[P0 W3] Unconfessed correction.issued or in-flight harm_correction notice holds active card."""
        due_t = FIXED_T0 + timedelta(days=1)
        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "active card report words", "active", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "correction.issued" in sql and "harm_correction" in sql,
                    [(True,)],
                ),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1,)]),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as mock_shred:
            res = retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        mock_shred.assert_not_called()
        self.assertEqual(res.get("held"), 1)
        self.assertIn("active_harm_correction", res["held_details"][0]["reasons"])

    def test_w4_poisoned_slice_isolated_with_zero_pii_and_world_propagates(self):
        """[P1 W4] Non-WORLD slice error rolls back only that slice, emits zero-PII summary,
        and shreds subsequent healthy due slices; WORLD errors still propagate."""
        due_t = FIXED_T0 + timedelta(days=1)
        dek_2 = "00000000-0000-4000-8000-000000000d02"
        clk_2 = "00000000-0000-4000-8000-000000000e02"

        conn = _ScriptedConn(
            [
                (
                    lambda sql, p: "SELECT dek_id FROM spine.dek_registry" in sql,
                    lambda _s, p: [(DEK_1,)] if p[-1] == CARD_1 else [(dek_2,)],
                ),
                (
                    lambda sql, p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    lambda _s, p: [(DEK_1, "report_content", None)]
                    if p[-1] == CARD_1
                    else [(dek_2, "report_content", None)],
                ),
                (
                    lambda sql, p: "FROM spine.reports r JOIN spine.cards" in sql,
                    lambda _s, p: [(REP_1, "poisoned", "received", "none")]
                    if p[1] == CARD_1
                    else [(REP_2, "healthy", "received", "none")],
                ),
                (
                    lambda sql, p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    lambda _s, p: [(CLK_1,)] if f"report:{REP_1}" in p[2] else [(clk_2,)],
                ),
                (
                    lambda sql, p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    lambda _s, p: [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")]
                    if f"report:{REP_1}" in p[2]
                    else [(clk_2, f"report:{REP_2}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
            ]
            + self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [
                        (CARD_1, "poison-person@example.edu"),
                        (CARD_2, "healthy-person@example.edu"),
                    ],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
            ]
        )

        def flaky_shred(_conn, *, tenant_id: str, dek_id: str) -> None:
            if dek_id == DEK_1:
                raise ValueError("poison-person@example.edu raw text must not leak")

        with patch("packages.spine.retention.shred_envelope", side_effect=flaky_shred):
            with self.assertRaises(retention.RetentionSweepPartial) as cm:
                retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        res = cm.exception.report

        self.assertEqual(res.get("shredded"), 1)
        self.assertEqual(res.get("failed_slices"), 1)
        self.assertEqual(
            res.get("slice_errors"),
            [{"card_id": CARD_1, "error_type": "ValueError"}],
        )
        self.assertNotIn("poison-person@example.edu", json.dumps(res))
        self.assertEqual(conn.tx_rolled_back, 1)

        # WORLD errors MUST propagate (never swallowed)
        conn_world = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "report", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
            ]
        )
        with patch(
            "packages.spine.retention.shred_envelope",
            side_effect=OSError("simulated DB link drop"),
        ):
            with self.assertRaises(OSError):
                retention.sweep_retention(conn_world, tenant_id=T1, now=due_t)

    def test_w5_constant_unknown_scope_reason_two_person_review_validation_and_backfill_alignment(self):
        """[P2 W5] Constant fail-closed reason (never interpolates kind), non-dict two_person_review
        rejected, and backfill clock start aligned with provenance.time / arrived_at."""
        # (a) Constant detail for unknown scope kind (no interpolation!)
        matched, detail = retention.legal_hold_matches(
            {"kind": "sensitive-user@example.edu"},
            card_id=CARD_1,
            report_id=REP_1,
            person_ref="member-a@example.edu",
        )
        self.assertTrue(matched)
        self.assertEqual(detail, "unknown_scope_kind_fail_closed")
        self.assertNotIn("sensitive-user", detail)

        # (b) Reject non-dict two_person_review before touching DB
        conn_unused = _ScriptedConn(self._base_handlers())
        for bad_tpr in ("string", ["list"], 42, True):
            with self.assertRaises(ValueError, msg=f"must reject {bad_tpr!r}"):
                retention.place_legal_hold(
                    conn_unused,
                    tenant_id=T1,
                    scope={"kind": "tenant"},
                    placed_by="shield-officer",
                    reason="Fictional hold with bad review field.",
                    two_person_review=bad_tpr,  # type: ignore[arg-type]
                    now=FIXED_T0,
                )
        self.assertEqual(conn_unused.executed, [])

        # (c) Backfill anchors strictly to server-recorded received_at (#3143),
        #     never trusting caller/channel-supplied provenance.time.
        arrived = FIXED_T0
        wall_received = FIXED_T0 + timedelta(days=30)
        inserted_expires: list[datetime] = []
        conn_bf = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_policies" in sql,
                    [("pol-7d", 7 * 86400)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r WHERE r.tenant_id" in sql,
                    [
                        (REP_1, wall_received, arrived.isoformat()),
                        (REP_2, wall_received, "not-a-timestamp"),
                    ],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_clocks" in sql,
                    lambda _s, p: inserted_expires.append(p[4]) or [(CLK_1,)],
                ),
            ]
        )
        attached = retention._backfill_missing_clocks(conn_bf, tenant_id=T1)
        self.assertEqual(attached, 2)
        self.assertEqual(inserted_expires[0], wall_received + timedelta(days=7))
        self.assertEqual(inserted_expires[1], wall_received + timedelta(days=7))

    def test_f1_waiting_alarm_in_intake_overflow_and_member_web_lock(self):
        """[P0 F1] Contended {tid}:member_web lock skips slice; undrained appeal in intake_overflow holds."""
        due_t = FIXED_T0 + timedelta(days=1)

        def make_due(overrides):
            return (
                overrides
                + self._base_handlers()
                + [
                    (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                    (
                        lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                        [(CARD_1, "member-a@example.edu")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(DEK_1, "report_content", None)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                        [(REP_1, "report words", "received", "none")],
                    ),
                    (
                        lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                        [(CLK_1,)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                    ),
                    (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.appeals" in sql, []),
                    (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1,)]),
                ]
            )

        # (a) Contended {tid}:member_web advisory lock -> skipped_locked == 1, NO shred
        conn_web = _ScriptedConn(
            make_due([
                (
                    lambda sql, p: "pg_try_advisory_xact_lock_shared" in sql and p and ":member_web" in str(p[0]),
                    [(False,)],
                ),
            ])
        )
        with patch("packages.spine.retention.shred_envelope") as m_web:
            res_web = retention.sweep_retention(conn_web, tenant_id=T1, now=due_t)
        m_web.assert_not_called()
        self.assertEqual(res_web, {"skipped_locked": 1})

        # (b) Undrained queued appeal in spine.intake_overflow -> holds with waiting_alarm, NO shred
        conn_ov = _ScriptedConn(
            make_due([
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(True,)]),
            ])
        )
        with patch("packages.spine.retention.shred_envelope") as m_ov:
            res_ov = retention.sweep_retention(conn_ov, tenant_id=T1, now=due_t)
        m_ov.assert_not_called()
        self.assertEqual(res_ov.get("held"), 1)
        self.assertIn("waiting_alarm", res_ov["held_details"][0]["reasons"])

    def test_f2_ended_harm_correction_with_unreached_people_holds_non_reopened_card(self):
        """[P0 F2] Ended harm_correction notice with confession_told_first == False holds active card."""
        due_t = FIXED_T0 + timedelta(days=1)
        notice_id = "00000000-0000-4000-8000-000000000701"

        def make_conn():
            return _ScriptedConn(
                self._base_handlers()
                + [
                    (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                    (
                        lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                        [(CARD_1, "member-a@example.edu")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(DEK_1, "report_content", None)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                        [(REP_1, "active card words", "active", "none")],
                    ),
                    (
                        lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                        [(CLK_1,)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                        [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                    ),
                    (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.appeals" in sql, []),
                    (
                        lambda sql, _p: "SELECT DISTINCT n.notice_id::text FROM spine.notices" in sql,
                        [(notice_id,)],
                    ),
                    (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1,)]),
                ]
            )

        with patch("packages.spine.retention.shred_envelope") as m_hold, patch(
            "packages.spine.notify.confession.confession_told_first",
            return_value={"told_first": False, "holding": {"last_inch_open": 1}},
        ):
            res_hold = retention.sweep_retention(make_conn(), tenant_id=T1, now=due_t)
        m_hold.assert_not_called()
        self.assertEqual(res_hold.get("held"), 1)
        self.assertIn("active_harm_correction", res_hold["held_details"][0]["reasons"])

        with patch("packages.spine.retention.shred_envelope") as m_ok, patch(
            "packages.spine.notify.confession.confession_told_first",
            return_value={"told_first": True, "holding": {}},
        ):
            res_ok = retention.sweep_retention(make_conn(), tenant_id=T1, now=due_t)
        m_ok.assert_called_once()
        self.assertEqual(res_ok.get("shredded"), 1)

    def test_f3_connection_contract_refuses_non_autocommit_intrans_and_non_read_committed(self):
        """[P0 F3] sweep_retention requires autocommit+IDLE+READ COMMITTED; place_legal_hold requires READ COMMITTED."""
        due_t = FIXED_T0 + timedelta(days=1)

        # (a) autocommit=False refused before SQL
        conn_no_ac = _ScriptedConn(self._base_handlers(), autocommit=False)
        with self.assertRaisesRegex(ValueError, "autocommit"):
            retention.sweep_retention(conn_no_ac, tenant_id=T1, now=due_t)
        self.assertEqual(conn_no_ac.executed, [])

        # (b) TransactionStatus.INTRANS refused before SQL
        conn_in_tx = _ScriptedConn(
            self._base_handlers(),
            autocommit=True,
            transaction_status=psycopg.pq.TransactionStatus.INTRANS,
        )
        with self.assertRaisesRegex(ValueError, "transaction"):
            retention.sweep_retention(conn_in_tx, tenant_id=T1, now=due_t)
        self.assertEqual(conn_in_tx.executed, [])

        # (c) psycopg isolation_level=REPEATABLE_READ refused before SQL
        conn_rr_attr = _ScriptedConn(
            self._base_handlers(),
            isolation_level=psycopg.IsolationLevel.REPEATABLE_READ,
        )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.sweep_retention(conn_rr_attr, tenant_id=T1, now=due_t)
        self.assertEqual(conn_rr_attr.executed, [])

        # (d) Server-side SHOW transaction_isolation == 'repeatable read' refused
        conn_rr_srv = _ScriptedConn(
            [(lambda sql, _p: "SHOW transaction_isolation" in sql, [("repeatable read",)])]
            + self._base_handlers()
        )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            retention.sweep_retention(conn_rr_srv, tenant_id=T1, now=due_t)

        # (e) place_legal_hold refuses REPEATABLE READ (both conn attr and SHOW transaction_isolation)
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                retention.place_legal_hold(
                    conn_rr_attr,
                    tenant_id=T1,
                    scope={"kind": "tenant"},
                    placed_by="shield-officer",
                    reason="Fictional hold under repeatable read.",
                    now=due_t,
                )
            with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                retention.place_legal_hold(
                    conn_rr_srv,
                    tenant_id=T1,
                    scope={"kind": "tenant"},
                    placed_by="shield-officer",
                    reason="Fictional hold under server repeatable read.",
                    now=due_t,
                )

    def test_f4b_shred_envelope_locks_slice_and_backfill_catches_partial_pre_policy_slice(self):
        """[P0 F4B] shred_envelope takes canonical _slice_lock_key before dek_registry FOR UPDATE;
        _backfill_missing_clocks discovers any live slice DEK without content_text <> '' or report_content-only join."""
        # Public export surface on envelope remains strictly Ruling 48's 3 functions
        public_fns = {
            name
            for name, obj in inspect.getmembers(envelope, inspect.isfunction)
            if obj.__module__ == envelope.__name__ and not name.startswith("_")
        }
        self.assertEqual(public_fns, {"ensure_envelope", "content_commitment", "shred_envelope"})

        conn_shred = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (
                    lambda sql, _p: "SELECT person_ref, card_id FROM spine.dek_registry" in sql,
                    [("member-a@example.edu", CARD_1)],
                ),
                (
                    lambda sql, _p: "SELECT dek_id, data_class FROM spine.dek_registry" in sql,
                    [(DEK_1, "report_content")],
                ),
            ]
        )
        # Make rowcount == 1 for UPDATE spine.reports in scripted cursor
        orig_cursor = conn_shred.cursor

        def cursor_with_rowcount():
            cur = orig_cursor()
            cur.rowcount = 1
            return cur

        conn_shred.cursor = cursor_with_rowcount
        envelope.shred_envelope(conn_shred, tenant_id=T1.upper(), dek_id=DEK_1)

        sqls = [s for s, _ in conn_shred.executed]
        lock_idx = next(i for i, s in enumerate(sqls) if "pg_advisory_xact_lock" in s)
        for_upd_idx = next(i for i, s in enumerate(sqls) if "ORDER BY data_class FOR UPDATE" in s)
        self.assertLess(lock_idx, for_upd_idx)
        # Initial lookup must NOT take FOR UPDATE before the advisory lock
        first_lookup = next(s for s in sqls if "SELECT person_ref, card_id" in s)
        self.assertNotIn("FOR UPDATE", first_lookup)

        # Backfill SQL checks EXISTS across ALL DEKs in slice without content_text <> ''
        conn_bf = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-7d", 7 * 86400)]),
                (lambda sql, _p: "FROM spine.reports r" in sql, []),
            ]
        )
        retention._backfill_missing_clocks(conn_bf, tenant_id=T1)
        bf_sql = next(s for s, _ in conn_bf.executed if "FROM spine.reports r" in s)
        self.assertIn("EXISTS (", bf_sql)
        self.assertIn("FROM spine.dek_registry d", bf_sql)
        self.assertNotIn("r.content_text <> ''", bf_sql)
        self.assertNotIn("d.data_class = %s", bf_sql)

    def test_f5_branch_a_rollback_buffers_held_resumed_and_held_details(self):
        """[P1 F5] Failure on clock 2 in Branch A rolls back slice without inflating held/resumed/held_details."""
        due_t = FIXED_T0 + timedelta(days=1)
        clk2 = "00000000-0000-4000-8000-000000000e02"
        pause_inserts = {"n": 0}

        def fail_second_pause(_s, _p):
            pause_inserts["n"] += 1
            if pause_inserts["n"] == 2:
                raise ValueError("simulated Branch A clock 2 failure")
            return [(PAUSE_1,)]

        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [
                        (REP_1, "first words", "received", "engaged"),
                        (REP_2, "second words", "received", "engaged"),
                    ],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,), (clk2,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [
                        (CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running"),
                        (clk2, f"report:{REP_2}", "report_content", "pol-7d", FIXED_T0, "running"),
                    ],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, fail_second_pause),
            ]
        )
        with self.assertRaises(retention.RetentionSweepPartial) as cm:
            retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        res = cm.exception.report
        self.assertEqual(res.get("failed_slices"), 1)
        self.assertEqual(res.get("slice_errors"), [{"card_id": CARD_1, "error_type": "ValueError"}])
        self.assertNotIn("held", res)
        self.assertNotIn("resumed", res)
        self.assertNotIn("held_details", res)
        self.assertEqual(conn.tx_rolled_back, 1)

    def test_f6_backfill_clock_start_handles_extreme_iso_overflow(self):
        """[P1 F6] Extreme ISO offsets that trigger OverflowError in astimezone fall back to received_at."""
        for extreme in (
            "9999-12-31T23:59:59-05:00",
            "0001-01-01T00:00:00+05:00",
        ):
            self.assertEqual(
                retention._backfill_clock_start(FIXED_T0, extreme),
                FIXED_T0,
            )

    def test_r2_1_issue_correction_and_compose_harm_correction_lock_card_for_no_key_update(self):
        """[P0 R2-1] issue_correction(harmed) and compose_notice(harm_correction=True) acquire
        spine.cards FOR NO KEY UPDATE before staging/inserting so sweep_retention skips."""
        ev_id = "00000000-0000-4000-8000-000000000991"
        notice_id = "00000000-0000-4000-8000-000000000992"

        # (a) issue_correction with non-empty harmed_recipients locks spine.cards FOR NO KEY UPDATE
        conn_ic = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.events" in sql, [(ev_id, CARD_1)]),
            ]
        )
        is_harm = correction.issue_correction(
            conn_ic,
            tenant_id=T1,
            card_id=CARD_1,
            corrects_event_id=ev_id,
            reason="Fictional harm correction R2-1.",
            actor_ref="shield-officer",
            harmed_recipients=["member-harmed@example.edu"],
        )
        self.assertTrue(is_harm)
        ic_sqls = [s for s, _ in conn_ic.executed]
        lock_idx = next(
            (i for i, s in enumerate(ic_sqls) if "FROM spine.cards" in s and "FOR NO KEY UPDATE" in s),
            -1,
        )
        stage_idx = next(i for i, s in enumerate(ic_sqls) if "INSERT INTO spine.event_staging" in s)
        self.assertGreaterEqual(lock_idx, 0, "issue_correction(harmed) must lock spine.cards FOR NO KEY UPDATE")
        self.assertLess(lock_idx, stage_idx)

        # (b) compose_notice(harm_correction=True) locks spine.cards FOR NO KEY UPDATE before INSERT
        conn_cn = _ScriptedConn(
            [
                (lambda sql, _p: "spine.current_tenant()" in sql, [(T1,)]),
                (lambda sql, _p: "FROM spine.impact_snapshots" in sql, [(1,)]),
                (lambda sql, _p: "INSERT INTO spine.notices" in sql, [(notice_id,)]),
            ]
        )
        fake_sel = SimpleNamespace(
            release_id="rel-1",
            template_id="tpl-1",
            slots={"campus": "Meridian"},
        )
        with patch("packages.spine.notify.compose.select_and_fill", return_value=fake_sel), patch(
            "packages.spine.notify.compose.as_json", return_value="{}"
        ):
            out_nid = compose.compose_notice(
                conn_cn,
                tenant_id=T1,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="shield-officer",
                entities=[],
                urgency="urgent",
                harm_correction=True,
            )
        self.assertEqual(out_nid, notice_id)
        cn_sqls = [s for s, _ in conn_cn.executed]
        cn_lock_idx = next(
            (i for i, s in enumerate(cn_sqls) if "FROM spine.cards" in s and "FOR NO KEY UPDATE" in s),
            -1,
        )
        cn_ins_idx = next(i for i, s in enumerate(cn_sqls) if "INSERT INTO spine.notices" in s)
        self.assertGreaterEqual(cn_lock_idx, 0, "compose_notice(harm_correction=True) must lock spine.cards FOR NO KEY UPDATE")
        self.assertLess(cn_lock_idx, cn_ins_idx)

    def test_r2_2_pause_and_resume_enforce_read_committed_canonical_locks_and_all_dek_classes(self):
        """[P0 R2-2] pause_retention_clock & resume_retention_clock enforce READ COMMITTED,
        acquire slice lock -> dek_registry FOR SHARE -> retention_clocks FOR UPDATE, and allow
        pause/resume when ai_prose is still live on a partially-shredded slice."""
        due_t = FIXED_T0 + timedelta(days=1)
        dek_prose = "00000000-0000-4000-8000-000000000d02"

        # (a) Reject REPEATABLE READ (both psycopg attr and server SHOW transaction_isolation)
        conn_rr_attr = _ScriptedConn(
            self._base_handlers(),
            isolation_level=psycopg.IsolationLevel.REPEATABLE_READ,
        )
        conn_rr_srv = _ScriptedConn(
            [(lambda sql, _p: "SHOW transaction_isolation" in sql, [("repeatable read",)])]
            + self._base_handlers()
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            for c in (conn_rr_attr, conn_rr_srv):
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    retention.pause_retention_clock(
                        c,
                        tenant_id=T1,
                        clock_id=CLK_1,
                        cause="hold",
                        paused_by="shield-officer",
                        reason="Fictional pause under repeatable read.",
                        now=due_t,
                    )
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    retention.resume_retention_clock(
                        c,
                        tenant_id=T1,
                        clock_id=CLK_1,
                        resumed_by="shield-officer",
                        reason="Fictional resume under repeatable read.",
                        now=due_t,
                    )

        # (b) Canonical lock order in pause_retention_clock: slice EXCL -> dek_registry FOR SHARE -> clock FOR UPDATE
        #     AND partially shredded slice (report_content shredded, ai_prose live) IS allowed to pause!
        conn_pause = _ScriptedConn(
            self._base_handlers()
            + [
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql,
                    [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports" in sql,
                    [(CARD_1, "member-a@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql,
                    [(dek_prose, None), (DEK_1, FIXED_T0)],
                ),
                (
                    lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql,
                    [(PAUSE_1, due_t)],
                ),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            out_p = retention.pause_retention_clock(
                conn_pause,
                tenant_id=T1,
                clock_id=CLK_1,
                cause="hold",
                paused_by="shield-officer",
                reason="Fictional pause while ai_prose is still live.",
                now=due_t,
            )
        self.assertEqual(out_p["state"], "paused")
        p_sqls = [s for s, _ in conn_pause.executed]
        sl_idx = next((i for i, s in enumerate(p_sqls) if "pg_advisory_xact_lock(" in s), -1)
        dek_idx = next((i for i, s in enumerate(p_sqls) if "FROM spine.dek_registry" in s and "FOR SHARE" in s), -1)
        clk_idx = next((i for i, s in enumerate(p_sqls) if "FROM spine.retention_clocks" in s and "FOR UPDATE" in s), -1)
        self.assertGreaterEqual(sl_idx, 0)
        self.assertLess(sl_idx, dek_idx)
        self.assertLess(dek_idx, clk_idx)
        # Verify slice lock key matches envelope._slice_lock_key
        sl_params = conn_pause.executed[sl_idx][1]
        self.assertEqual(
            sl_params,
            (envelope._slice_lock_key(T1, "member-a@example.edu", CARD_1),),
        )

    def test_r2_3_intake_overflow_waiting_alarm_joins_card_wide_reports(self):
        """[P1 R2-3] Waiting-alarm check in intake_overflow joins spine.reports by card_id (not slice_report_ids)."""
        due_t = FIXED_T0 + timedelta(days=1)
        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "alice@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "alice report", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(True,)]),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1,)]),
            ]
        )
        with patch("packages.spine.retention.shred_envelope") as m_shred:
            res = retention.sweep_retention(conn, tenant_id=T1, now=due_t)
        m_shred.assert_not_called()
        self.assertEqual(res.get("held"), 1)
        ov_sql, ov_params = next(
            (s, p) for s, p in conn.executed if "FROM spine.intake_overflow" in s
        )
        self.assertIn("JOIN spine.reports r", ov_sql)
        self.assertIn("r.card_id = %s::uuid", ov_sql)
        self.assertEqual(ov_params, (T1, CARD_1))

    def test_r2_5_place_legal_hold_acquires_slice_lock_on_card_and_report_scopes(self):
        """[P2 R2-5] place_legal_hold acquires the canonical (tenant, person, card) slice lock
        after retention:legal_hold:{tid} and before cards FOR SHARE / dek_registry check."""
        due_t = FIXED_T0 + timedelta(days=1)
        for scope, extra_handlers in (
            (
                {"kind": "card", "card_id": CARD_1},
                [
                    (lambda sql, _p: "SELECT card_id FROM spine.cards" in sql, [(CARD_1,)]),
                    (lambda sql, _p: "SELECT DISTINCT person_ref FROM (" in sql, [("member-a@example.edu",)]),
                ],
            ),
            (
                {"kind": "report", "report_id": REP_1},
                [
                    (lambda sql, _p: "SELECT card_id FROM spine.reports" in sql, [(CARD_1,)]),
                    (
                        lambda sql, _p: "COALESCE(NULLIF(reporter_ref, ''), 'anonymous')" in sql,
                        [(CARD_1, "member-a@example.edu")],
                    ),
                ],
            ),
        ):
            conn = _ScriptedConn(
                self._base_handlers()
                + extra_handlers
                + [
                    (lambda sql, _p: "FROM spine.dek_registry" in sql and "FILTER" in sql, [(1, 1)]),
                    (lambda sql, _p: "INSERT INTO spine.legal_holds" in sql, [(HOLD_1, due_t)]),
                ]
            )
            with patch("packages.spine.retention.holds_role", return_value=True):
                retention.place_legal_hold(
                    conn,
                    tenant_id=T1,
                    scope=scope,
                    placed_by="shield-officer",
                    reason="Fictional hold R2-5.",
                    now=due_t,
                )
            sqls = [s for s, _ in conn.executed]
            adv_locks = [
                (i, p[0])
                for i, (s, p) in enumerate(conn.executed)
                if "pg_advisory_xact_lock(" in s
            ]
            self.assertEqual(
                [k for _, k in adv_locks],
                [
                    f"retention:legal_hold:{T1}",
                    envelope._slice_lock_key(T1, "member-a@example.edu", CARD_1),
                ],
                f"expected legal_hold then slice lock for scope {scope}",
            )
            card_share_idx = next(
                i for i, s in enumerate(sqls) if "FROM spine.cards" in s and "FOR SHARE" in s
            )
            self.assertLess(adv_locks[1][0], card_share_idx)

    def test_r3_1_sweep_probes_all_tenant_case_variants_for_appeal_and_member_web_locks(self):
        """[P0 R3-1] sweep_retention probes pg_try_advisory_xact_lock_shared for all
        deterministic tenant-id case variants (tid, tid.upper(), raw_tid) on both
        :appeal and :member_web, and skips the slice if ANY variant is held."""
        due_t = FIXED_T0 + timedelta(days=1)
        t_lower = "a1b2c3d4-e5f6-4000-8000-000000000854"
        t_upper = t_lower.upper()
        t_mixed = "A1b2C3d4-E5f6-4000-8000-000000000854"

        # (a) Canonicalization parity for legal_hold & slice locks across all casings
        for variant in (t_lower, t_upper, t_mixed, f"  {t_upper}  "):
            self.assertEqual(
                retention._legal_hold_lock_key(variant),
                f"retention:legal_hold:{t_lower}",
            )
            self.assertEqual(
                envelope._slice_lock_key(variant, "member-a@example.edu", CARD_1.upper()),
                f'["spine.dek_slice","{t_lower}","member-a@example.edu","{CARD_1}"]',
            )

        def _slice_handlers(tenant_ctx: str, blocked_key: str | None = None):
            handlers = [
                (lambda sql, _p: "SHOW transaction_isolation" in sql, [("read committed",)]),
                (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant_ctx,)]),
                (
                    lambda sql, p, bk=blocked_key: (
                        "pg_try_advisory_xact_lock_shared" in sql
                        and bk is not None
                        and p == (bk,)
                    ),
                    [(False,)],
                ),
                (lambda sql, _p: "pg_try_advisory_xact_lock" in sql, [(True,)]),
                (
                    lambda sql, _p: "FROM spine.cards" in sql and "FOR SHARE SKIP LOCKED" in sql,
                    [("received", "none")],
                ),
                (lambda sql, _p: "SELECT dek_id FROM spine.dek_registry" in sql, [(DEK_1,)]),
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT DISTINCT r.card_id" in sql,
                    [(CARD_1, "member-r3@example.edu")],
                ),
                (
                    lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(DEK_1, "report_content", None)],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(REP_1, "R3-1 report words.", "received", "none")],
                ),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
            ]
            return handlers

        # (b) Mixed-case caller probes all 3 ordered variants for :appeal and :member_web
        conn_mixed = _ScriptedConn(_slice_handlers(t_mixed))
        with patch("packages.spine.retention.shred_envelope") as m_shred:
            res_mixed = retention.sweep_retention(conn_mixed, tenant_id=t_mixed, now=due_t)
        self.assertEqual(res_mixed.get("shredded"), 1)
        m_shred.assert_called_once()
        shared_keys_mixed = [
            p[0]
            for s, p in conn_mixed.executed
            if "pg_try_advisory_xact_lock_shared" in s and p
        ]
        self.assertEqual(
            shared_keys_mixed,
            [
                f"retention:legal_hold:{t_lower}",
                f"{t_lower}:appeal",
                f"{t_upper}:appeal",
                f"{t_mixed}:appeal",
                f"{t_lower}:member_web",
                f"{t_upper}:member_web",
                f"{t_mixed}:member_web",
            ],
        )

        # (c) Uppercase caller deduplicates lock_tids to (t_lower, t_upper)
        conn_upper = _ScriptedConn(_slice_handlers(t_upper))
        with patch("packages.spine.retention.shred_envelope") as m_shred:
            res_upper = retention.sweep_retention(conn_upper, tenant_id=t_upper, now=due_t)
        self.assertEqual(res_upper.get("shredded"), 1)
        m_shred.assert_called_once()
        shared_keys_upper = [
            p[0]
            for s, p in conn_upper.executed
            if "pg_try_advisory_xact_lock_shared" in s and p
        ]
        self.assertEqual(
            shared_keys_upper,
            [
                f"retention:legal_hold:{t_lower}",
                f"{t_lower}:appeal",
                f"{t_upper}:appeal",
                f"{t_lower}:member_web",
                f"{t_upper}:member_web",
            ],
        )

        # (d) Contention on ANY variant (lowercase, uppercase, or mixed-case) on
        #     EITHER :appeal OR :member_web MUST skip the slice (zero spoliation)
        for caller_tid in (t_lower, t_upper, t_mixed):
            expected_variants = tuple(dict.fromkeys((t_lower, t_upper, caller_tid)))
            for suffix in (":appeal", ":member_web"):
                for held_tid in expected_variants:
                    blocked_key = f"{held_tid}{suffix}"
                    conn_blk = _ScriptedConn(_slice_handlers(caller_tid, blocked_key=blocked_key))
                    with patch("packages.spine.retention.shred_envelope") as m_shred:
                        res_blk = retention.sweep_retention(
                            conn_blk, tenant_id=caller_tid, now=due_t
                        )
                    m_shred.assert_not_called()
                    self.assertEqual(
                        res_blk.get("shredded", 0),
                        0,
                        f"must not shred when {blocked_key!r} is held (caller={caller_tid!r})",
                    )
                    self.assertEqual(
                        res_blk.get("skipped_locked"),
                        1,
                        f"must skip locked slice when {blocked_key!r} is held (caller={caller_tid!r})",
                    )

    def test_r2_f1_migration_0156_allows_replica_restore_of_superseded_policy(self):
        """[P1 R2-F1] 0156 INSERT arm permits session_replication_role = 'replica' restore
        of historically superseded policies while UPDATE/DELETE/TRUNCATE stay ENABLE ALWAYS."""
        sql_path = (
            pathlib.Path(__file__).resolve().parents[3]
            / "db/migrations/0156_institutional_retention_schedule.sql"
        )
        sql = sql_path.read_text()
        self.assertIn("session_replication_role", sql)
        self.assertIn("'replica'", sql)
        self.assertIn("ENABLE ALWAYS TRIGGER a_retention_policy_is_kept", sql)
        self.assertIn("ENABLE ALWAYS TRIGGER a_retention_policy_is_kept_by_truncate", sql)

    def test_r2_f2_all_five_mutators_enforce_read_committed_and_lock_operator_authority(self):
        """[P1 R2-F2] All 5 retention/hold mutators enforce READ COMMITTED (attr + server FIRST
        inside transaction) and lock spine.operators FOR SHARE -> spine.operator_roles IN SHARE MODE
        before roles.holds() and before any domain locks/writes."""
        due_t = FIXED_T0 + timedelta(days=1)

        def _invoke_all_five(conn):
            return [
                (
                    "establish_retention_policy",
                    lambda: retention.establish_retention_policy(
                        conn,
                        tenant_id=T1,
                        policy_ref="r2-pol-7d",
                        retention_seconds=7 * 86400,
                        established_by="dean-rivera",
                        now=due_t,
                    ),
                ),
                (
                    "place_legal_hold",
                    lambda: retention.place_legal_hold(
                        conn,
                        tenant_id=T1,
                        scope={"kind": "tenant"},
                        placed_by="shield-officer",
                        reason="Fictional R2 hold.",
                        now=due_t,
                    ),
                ),
                (
                    "lift_legal_hold",
                    lambda: retention.lift_legal_hold(
                        conn,
                        tenant_id=T1,
                        hold_id=HOLD_1,
                        lifted_by="shield-officer",
                        reason="Fictional R2 lift.",
                        now=due_t,
                    ),
                ),
                (
                    "pause_retention_clock",
                    lambda: retention.pause_retention_clock(
                        conn,
                        tenant_id=T1,
                        clock_id=CLK_1,
                        cause="hold",
                        paused_by="shield-officer",
                        reason="Fictional R2 pause.",
                        now=due_t,
                    ),
                ),
                (
                    "resume_retention_clock",
                    lambda: retention.resume_retention_clock(
                        conn,
                        tenant_id=T1,
                        clock_id=CLK_1,
                        resumed_by="shield-officer",
                        reason="Fictional R2 resume.",
                        now=due_t,
                    ),
                ),
            ]

        # (a) psycopg isolation_level=REPEATABLE_READ refused BEFORE any SQL on all 5 mutators
        for name, _ in _invoke_all_five(None):
            conn_attr = _ScriptedConn(
                self._base_handlers(),
                isolation_level=psycopg.IsolationLevel.REPEATABLE_READ,
            )
            fn = dict(_invoke_all_five(conn_attr))[name]
            with patch("packages.spine.retention.holds_role", return_value=True):
                with self.assertRaisesRegex(ValueError, "READ COMMITTED", msg=name):
                    fn()
            self.assertEqual(conn_attr.executed, [], f"{name} must fail before SQL")

        # (b) Server SHOW transaction_isolation == 'repeatable read' refused FIRST inside tx,
        #     BEFORE spine.operators lock, LOCK TABLE operator_roles, or holds_role!
        for name, _ in _invoke_all_five(None):
            conn_srv = _ScriptedConn(
                [(lambda sql, _p: "SHOW transaction_isolation" in sql, [("repeatable read",)])]
                + self._base_handlers()
            )
            fn = dict(_invoke_all_five(conn_srv))[name]
            with patch("packages.spine.retention.holds_role", return_value=True) as mock_holds:
                with self.assertRaisesRegex(ValueError, "READ COMMITTED", msg=name):
                    fn()
            mock_holds.assert_not_called()
            sqls = [s for s, _ in conn_srv.executed]
            self.assertEqual(len(sqls), 1, f"{name} must fail on first SQL: {sqls}")
            self.assertIn("SHOW transaction_isolation", sqls[0])

        # (c) Missing or inactive operator fails PermissionError BEFORE LOCK TABLE operator_roles
        for op_rows, label in (([], "missing"), ([(False,)], "inactive")):
            for name, _ in _invoke_all_five(None):
                conn_op = _ScriptedConn(
                    [(lambda sql, _p: "FROM spine.operators" in sql, op_rows)]
                    + self._base_handlers()
                )
                fn = dict(_invoke_all_five(conn_op))[name]
                with patch("packages.spine.retention.holds_role", return_value=True) as mock_holds:
                    with self.assertRaises(PermissionError, msg=f"{name}/{label}"):
                        fn()
                mock_holds.assert_not_called()
                sqls = [s for s, _ in conn_op.executed]
                self.assertTrue(
                    any("FROM spine.operators" in s and "FOR SHARE" in s for s in sqls),
                    f"{name}/{label} must lock spine.operators FOR SHARE: {sqls}",
                )
                self.assertFalse(
                    any("LOCK TABLE spine.operator_roles" in s for s in sqls),
                    f"{name}/{label} must not lock operator_roles for {label} operator",
                )

        # (d) Authorized execution order on all 5 mutators:
        #     SHOW transaction_isolation -> spine.operators FOR SHARE -> LOCK TABLE spine.operator_roles IN SHARE MODE -> domain SQL
        extra_by_name = {
            "establish_retention_policy": [
                (lambda sql, _p: "FROM spine.retention_policies" in sql and "FOR UPDATE" in sql, []),
                (lambda sql, _p: "INSERT INTO spine.retention_policies" in sql, [("00000000-0000-4000-8000-000000000077", due_t)]),
            ],
            "place_legal_hold": [
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
                (lambda sql, _p: "INSERT INTO spine.legal_holds" in sql, [(HOLD_1, due_t)]),
            ],
            "lift_legal_hold": [
                (
                    lambda sql, _p: "FROM spine.legal_holds" in sql and "FOR UPDATE" in sql,
                    [({"kind": "tenant"}, FIXED_T0, None)],
                ),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1,)]),
            ],
            "pause_retention_clock": [
                (lambda sql, _p: "FROM spine.retention_clocks" in sql, [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")]),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "member-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                (lambda sql, _p: "INSERT INTO spine.retention_pauses" in sql, [(PAUSE_1, due_t)]),
            ],
            "resume_retention_clock": [
                (lambda sql, _p: "FROM spine.retention_clocks" in sql, [(f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")]),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "member-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql, [(PAUSE_1, "hold", FIXED_T0, None)]),
            ],
        }
        for name, extra in extra_by_name.items():
            conn_ok = _ScriptedConn(
                [(lambda sql, _p: "FROM spine.operators" in sql, [(True,)])]
                + self._base_handlers()
                + extra
            )
            fn = dict(_invoke_all_five(conn_ok))[name]
            with patch("packages.spine.retention.holds_role", return_value=True):
                fn()
            sqls = [s for s, _ in conn_ok.executed]
            iso_idx = next((i for i, s in enumerate(sqls) if "SHOW transaction_isolation" in s), -1)
            op_idx = next((i for i, s in enumerate(sqls) if "FROM spine.operators" in s and "FOR SHARE" in s), -1)
            role_idx = next((i for i, s in enumerate(sqls) if "LOCK TABLE spine.operator_roles IN SHARE MODE" in s), -1)
            self.assertEqual(iso_idx, 0, f"{name}: SHOW transaction_isolation must be first SQL: {sqls}")
            self.assertGreater(op_idx, iso_idx, f"{name}: must lock spine.operators FOR SHARE: {sqls}")
            self.assertGreater(role_idx, op_idx, f"{name}: must lock operator_roles IN SHARE MODE after operators: {sqls}")

    def test_r2_f3_extreme_timestamps_and_expiry_overflow_raise_value_error(self):
        """[P2 R2-F3] Extreme aware timestamps and expiry arithmetic raise domain ValueError (never raw OverflowError)."""
        from packages.spine.intake.intake import intake_report

        extreme_hi = datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-2)))
        extreme_lo = datetime(1, 1, 1, 1, 0, tzinfo=timezone(timedelta(hours=2)))
        for dt in (extreme_hi, extreme_lo):
            with self.assertRaises(ValueError):
                retention._require_aware_utc(dt, "now")

        near_max = datetime(9999, 12, 31, 23, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            retention.effective_expiry(
                near_max,
                [(FIXED_T0, FIXED_T0 + timedelta(days=2))],
            )

        # attach_report_clock with 9995-01-01Z + 10-year policy -> ValueError
        arrived_9995 = datetime(9995, 1, 1, tzinfo=timezone.utc)
        ten_years = retention.MAX_RETENTION_SECONDS
        conn_att = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-10y", ten_years)]),
            ]
        )
        with self.assertRaises(ValueError):
            retention.attach_report_clock(
                conn_att,
                tenant_id=T1,
                report_id=REP_1,
                started_at=arrived_9995,
            )

        # intake_report with arrived_at=9995-01-01Z + 10-year policy -> ValueError & atomic rollback
        conn_intake = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "INSERT INTO spine.cards" in sql, [(CARD_1,)]),
                (lambda sql, _p: "INSERT INTO spine.reports" in sql, [(REP_1, FIXED_T0)]),
                (lambda sql, _p: "FROM spine.retention_policies" in sql, [("pol-10y", ten_years)]),
            ]
        )
        with patch("packages.spine.intake.intake.ensure_envelope", return_value=(DEK_1, b"\x00" * 32)):
            with self.assertRaises(ValueError):
                intake_report(
                    conn_intake,
                    tenant_id=T1,
                    source_channel="member_web",
                    reporter_ref="member-a@example.edu",
                    verification_tier="authenticated_member",
                    content_text="Fictional overflow report.",
                    provenance={"source": "member_web", "chain": "direct"},
                    intake_priority="normal",
                    arrived_at=arrived_9995,
                )
        self.assertEqual(conn_intake.tx_committed, 0)
        self.assertEqual(conn_intake.tx_rolled_back, 1)

        # intake_report with extreme offset 9999-12-31T23:00-02:00 -> ValueError & atomic rollback
        conn_intake_hi = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "INSERT INTO spine.cards" in sql, [(CARD_1,)]),
                (lambda sql, _p: "INSERT INTO spine.reports" in sql, [(REP_1, FIXED_T0)]),
            ]
        )
        with patch("packages.spine.intake.intake.ensure_envelope", return_value=(DEK_1, b"\x00" * 32)):
            with self.assertRaises(ValueError):
                intake_report(
                    conn_intake_hi,
                    tenant_id=T1,
                    source_channel="member_web",
                    reporter_ref="member-a@example.edu",
                    verification_tier="authenticated_member",
                    content_text="Fictional extreme offset report.",
                    provenance={"source": "member_web", "chain": "direct"},
                    intake_priority="normal",
                    arrived_at=extreme_hi,
                )
        self.assertEqual(conn_intake_hi.tx_committed, 0)
        self.assertEqual(conn_intake_hi.tx_rolled_back, 1)

        # resume_retention_clock expiry overflow -> ValueError
        conn_res = _ScriptedConn(
            [(lambda sql, _p: "FROM spine.operators" in sql, [(True,)])]
            + self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_clocks" in sql, [(f"report:{REP_1}", "report_content", "pol-10y", near_max, "paused")]),
                (lambda sql, _p: "FROM spine.reports" in sql, [(CARD_1, "member-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR SHARE" in sql, [(DEK_1, None)]),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql and "FOR UPDATE" in sql, [(PAUSE_1, "hold", FIXED_T0, None)]),
            ]
        )
        with patch("packages.spine.retention.holds_role", return_value=True):
            with self.assertRaises(ValueError):
                retention.resume_retention_clock(
                    conn_res,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason="Fictional overflow resume.",
                    now=FIXED_T0 + timedelta(days=2),
                )

    def test_r2_f4_mutators_reject_bidi_newline_line_sep_nul_surrogate_and_blank_reasons(self):
        """[P2 R2-F4] place_legal_hold, lift_legal_hold, pause_retention_clock, and
        resume_retention_clock enforce reasons.require_visible_single_line before any SQL."""
        bad_reasons = (
            "",
            "   ",
            "\u200b",
            "\ufeff",
            "valid\nsecond line",
            "valid\rcarriage",
            "valid\u2028line-sep",
            "valid\u2029para-sep",
            "valid\u202ebidi-override",
            "valid\u2066bidi-isolate",
            "valid\x00nul",
            "valid\ud800surrogate",
        )
        for bad in bad_reasons:
            conn = _ScriptedConn(self._base_handlers())
            with self.assertRaises(ValueError, msg=f"place_legal_hold must refuse {bad!r}"):
                retention.place_legal_hold(
                    conn,
                    tenant_id=T1,
                    scope={"kind": "tenant"},
                    placed_by="shield-officer",
                    reason=bad,
                    now=FIXED_T0,
                )
            with self.assertRaises(ValueError, msg=f"lift_legal_hold must refuse {bad!r}"):
                retention.lift_legal_hold(
                    conn,
                    tenant_id=T1,
                    hold_id=HOLD_1,
                    lifted_by="shield-officer",
                    reason=bad,
                    now=FIXED_T0,
                )
            with self.assertRaises(ValueError, msg=f"pause_retention_clock must refuse {bad!r}"):
                retention.pause_retention_clock(
                    conn,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    cause="hold",
                    paused_by="shield-officer",
                    reason=bad,
                    now=FIXED_T0,
                )
            with self.assertRaises(ValueError, msg=f"resume_retention_clock must refuse {bad!r}"):
                retention.resume_retention_clock(
                    conn,
                    tenant_id=T1,
                    clock_id=CLK_1,
                    resumed_by="shield-officer",
                    reason=bad,
                    now=FIXED_T0,
                )
            self.assertEqual(conn.executed, [], f"must fail before SQL for {bad!r}")

    def test_r2_f5_overflow_uses_indexed_contested_report_id_and_appeals_match_case_insensitive(self):
        """[P2 R2-F5] _collect_slice_external_holds queries 0155's indexed leakproof
        contested_report_id (no non-leakproof payload->'appeal' / ::text scan) and matches
        spine.appeals.concerns UUIDs case-insensitively with canonical lowercase params."""
        due_t = FIXED_T0 + timedelta(days=1)
        conn = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (lambda sql, _p: "SELECT DISTINCT r.card_id" in sql, [(CARD_1.upper(), "member-a@example.edu")]),
                (lambda sql, _p: "FROM spine.dek_registry" in sql and "FOR UPDATE SKIP LOCKED" in sql, [(DEK_1, "report_content", None)]),
                (lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql, [(REP_1.upper(), "words", "received", "none")]),
                (lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql, [(CLK_1,)]),
                (lambda sql, _p: "FROM spine.retention_clocks" in sql and "FOR UPDATE SKIP LOCKED" in sql, [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")]),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.intake_overflow" in sql, [(False,)]),
            ]
        )
        with patch("packages.spine.retention.shred_envelope"):
            retention.sweep_retention(conn, tenant_id=T1, now=due_t)

        ov_sql, _ov_params = next(
            (s, p) for s, p in conn.executed if "FROM spine.intake_overflow" in s
        )
        self.assertIn("o.contested_report_id", ov_sql)
        self.assertIn("o.priority = 'tripwire_lexicon'", ov_sql)
        self.assertIn("o.contested_report_id IS NOT NULL", ov_sql)
        self.assertNotIn("o.payload", ov_sql)
        self.assertNotIn("report_id::text", ov_sql)

        ap_sql, ap_params = next(
            (s, p) for s, p in conn.executed if "FROM spine.appeals" in s
        )
        self.assertIn("lower(concerns->>'card_id')", ap_sql)
        self.assertIn("lower(concerns->'emergency'->>'card_id')", ap_sql)
        self.assertIn("lower(concerns->>'report_id')", ap_sql)
        self.assertIn("lower(concerns->'emergency'->>'report_id')", ap_sql)
        self.assertEqual(ap_params[1], CARD_1)
        self.assertEqual(ap_params[2], CARD_1)
        self.assertEqual(ap_params[3], CARD_1)
        self.assertEqual(ap_params[4], [REP_1])
        self.assertEqual(ap_params[5], [REP_1])


if __name__ == "__main__":
    unittest.main()
