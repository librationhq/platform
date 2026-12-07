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
import unittest
from unittest.mock import DEFAULT, MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import retention  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.store import envelope  # noqa: E402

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
        for weird in (
            None, "bad", {}, {"kind": "future_scope"},
            {"kind": "card", "card_id": "not-a-uuid"},
            {"kind": "report"}, {"kind": "person", "person_ref": ""},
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

    def __init__(self, handlers):
        self.handlers = handlers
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
                res = action(norm, params) if callable(action) else action
                self._result = list(res) if res is not None else []
                return
        self._result = []

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _ScriptedConn:
    def __init__(self, handlers):
        self.handlers = handlers
        self.closed = False
        self.executed: list[tuple[str, object]] = []
        self.tx_committed = 0
        self.tx_rolled_back = 0

    def cursor(self):
        cur = _ScriptedCursor(self.handlers)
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
            (lambda sql, _p: "spine.current_tenant()" in sql, [(tenant,)]),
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
        self.assertEqual(staged[0]["scope"], {"kind": "person", "scoped": True})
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
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(CARD_1, "member-a@example.edu", "received", DEK_1, None)],
                ),
                (
                    lambda sql, _p: "FROM spine.retention_pauses" in sql,
                    [(PAUSE_1, "discovery", FIXED_T0 - timedelta(days=1))],
                ),
                (lambda sql, _p: "FROM spine.event_staging" in sql, []),
                (lambda sql, _p: "FROM spine.events" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.reports r2" in sql, []),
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
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "paused")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(CARD_1, "member-a@example.edu", "received", DEK_1, None)],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.reports r2" in sql, []),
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
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(CARD_1, "member-a@example.edu", "received", DEK_1, FIXED_T0)],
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
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql, []),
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
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(CARD_1, "member-a@example.edu", "reopened_for_correction", DEK_1, None)],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (lambda sql, _p: "FROM spine.reports r2" in sql, []),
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
        conn_sib = _ScriptedConn(
            self._base_handlers()
            + [
                (lambda sql, _p: "FROM spine.retention_policies" in sql, []),
                (
                    lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                    [(CLK_1,)],
                ),
                (
                    lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql,
                    [(CLK_1, f"report:{REP_1}", "report_content", "pol-7d", FIXED_T0, "running")],
                ),
                (
                    lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                    [(CARD_1, "member-a@example.edu", "received", DEK_1, None)],
                ),
                (lambda sql, _p: "FROM spine.retention_pauses" in sql, []),
                (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                (lambda sql, _p: "FROM spine.appeals" in sql, []),
                (
                    lambda sql, _p: "FROM spine.reports r2" in sql,
                    [(REP_2, "00000000-0000-4000-8000-000000000e02", FIXED_T0 + timedelta(days=30), "running")],
                ),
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
                        lambda sql, _p: "SELECT clock_id FROM spine.retention_clocks" in sql,
                        [(CLK_1,)],
                    ),
                    (
                        lambda sql, _p: "FOR UPDATE SKIP LOCKED" in sql,
                        [(CLK_1, f"report:{REP_1}", "report_content", "pol-6d", nominal_exp, "paused")],
                    ),
                    (
                        lambda sql, _p: "FROM spine.reports r JOIN spine.cards" in sql,
                        [(CARD_1, "member-a@example.edu", "received", DEK_1, None)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.retention_pauses" in sql,
                        [(PAUSE_1, "hold", paused_at)],
                    ),
                    (
                        lambda sql, _p: "FROM spine.event_staging" in sql,
                        [(retention.WORKER_ACTOR_REF,)],
                    ),
                    (lambda sql, _p: "FROM spine.legal_holds" in sql, []),
                    (lambda sql, _p: "FROM spine.appeals" in sql, []),
                    (lambda sql, _p: "FROM spine.reports r2" in sql, []),
                    (
                        lambda sql, _p: "INSERT INTO spine.event_staging" in sql,
                        lambda s, p: staged.append((s, json.loads(p[2]))) or [],
                    ),
                ]
            )

        # (a) Simulated crash inside shred_envelope rolls back the clock transaction
        conn_crash = make_conn()
        with patch(
            "packages.spine.retention.shred_envelope",
            side_effect=RuntimeError("simulated crash"),
        ):
            with self.assertRaises(RuntimeError):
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


if __name__ == "__main__":
    unittest.main()
