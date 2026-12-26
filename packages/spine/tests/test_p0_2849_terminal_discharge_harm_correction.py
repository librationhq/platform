"""[P0] #2849 — zero-DB unit tests for:
  1. `worker._terminal()` holding `active` (`resolve_pending_proof`),
     `resolved_pending_proof` (`seal_proof`), and `active`/`work_done`
     (`close_unverified`) cards under lock (`belt=`) when unconfessed
     `correction.issued` events (sealed, staged, or quarantined) name
     `harmed_recipients` (Path A) OR when an ended `harm_correction`
     confession still has unreached harmed recipients under HR-2
     `confession_told_first()` (Path B).
  2. `console/holds.py::read_holds()` surfacing active-card harm-correction
     and HR-2 reach holds on `CardHolds.correction_holds`.
  3. `protect.discharge_audience()` refusing to discharge any audience slot
     bound to a `harm_correction = true` notice, `correction_event_id`, or
     confession `impact_snapshot` (including recalled/withdrawn confessions)
     BEFORE mutating `spine.audiences`, staging `protect.obligation_discharged`,
     or calling `complete_protect()`, while still allowing normal unserved
     audience discharge.

Fictional data only (`example.edu`, `555-01xx`). No database required.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys
import tempfile
import unittest
from contextlib import contextmanager, nullcontext
from types import SimpleNamespace
from unittest import mock

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import protect, ride_back, worker  # noqa: E402
from packages.spine.console.holds import CardHolds, read_holds  # noqa: E402
from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify.correction import RETURN_HOLDS  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.triage import ratify as ratify_mod  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000002849"
CARD = "11111111-1111-4111-8111-111111112849"
ASK = "22222222-2222-4222-8222-222222222849"
CORR_EVENT = "33333333-3333-4333-8333-333333332849"
NOTICE_CONF = "44444444-4444-4444-8444-444444442849"
NOTICE_ORD = "55555555-5555-4555-8555-555555552849"
APPROVAL_CONF = "66666666-6666-4666-8666-666666662849"
SNAP_CONF = "77777777-7777-4777-8777-777777772849"


class _TerminalStore:
    """In-memory psycopg-shaped double exercising REAL `worker._terminal`,
    `route/apply.py::commit_action`, `ride_back.terminal_close_belt`, and
    `notify/correction.py::active_correction_holds`."""

    def __init__(
        self,
        *,
        state: tuple[str, str, str, str, str | None],
        ask_state: str | None = None,
        sealed_unconfessed: list[tuple[str, int, str | None]] | None = None,
        staged_unconfessed: list[int] | None = None,
        quarantined_count: int = 0,
        ended_confessions: list[tuple[str, str | None]] | None = None,
        synthetic: bool = True,
    ):
        self.tenant = TENANT
        self.state = state
        self.ask_state = ask_state
        self.sealed_unconfessed = list(sealed_unconfessed or [])
        self.staged_unconfessed = list(staged_unconfessed or [])
        self.quarantined_count = quarantined_count
        self.ended_confessions = list(ended_confessions or [])
        self.synthetic = synthetic
        self.events: list[tuple[str, dict]] = []
        self.order: list[str] = []
        self._rows: list[tuple] = []
        self.rowcount = 0
        self.connection = self
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.on_seal_proof_card_lock = None

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            saved_state, saved_events = self.state, self.events[:]
            try:
                yield
            except BaseException:
                self.state, self.events = saved_state, saved_events
                raise
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        saved_state, saved_events = self.state, self.events[:]
        self.order.append("begin")
        try:
            yield
        except BaseException:
            self.state, self.events = saved_state, saved_events
            self.order.append("rollback")
            raise
        else:
            self.order.append("commit")
        finally:
            self.info.transaction_status = TransactionStatus.IDLE

    def execute(self, sql: str, args=()):
        q = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self.tenant,)]
        elif q.startswith("SELECT synthetic FROM spine.tenants"):
            if q.endswith("FOR SHARE"):
                self.order.append("tenant lock")
            self._rows = [(self.synthetic,)]
        elif q.startswith("SELECT card_id::text, base FROM spine.cards"):
            if (
                self.state[0] in ("active", "resolved_pending_proof")
                and self.state[1] == "verified_resolved"
                and self.state[2] == "protect_complete"
            ):
                self._rows = [(CARD, self.state[0])]
        elif q.startswith("SELECT c.card_id::text, n.ask_id::text"):
            if (
                self.state[:3] == ("active", "work_done", "protect_complete")
                and self.ask_state == "lapsed"
            ):
                self._rows = [(CARD, ASK)]
        elif q.startswith("SELECT a.ask_id, a.card_id, a.report_id"):
            if self.info.transaction_status != TransactionStatus.INTRANS:
                raise AssertionError("newest ask recheck is outside the write transaction")
            if self.ask_state is not None:
                self._rows = [(
                    ASK, CARD, CARD, CARD, "access.entrance",
                    self.ask_state, None, None, None, None, "fake", "token",
                )]
        elif q.startswith("SELECT CASE WHEN payload->>'leaf_source'"):
            self._rows = [(None,)]
        elif q.startswith("SELECT base, resolve, protect, overlay"):
            self.order.append("card lock")
            if (
                self.state[0] == "resolved_pending_proof"
                and self.on_seal_proof_card_lock is not None
            ):
                hook = self.on_seal_proof_card_lock
                self.on_seal_proof_card_lock = None
                hook()
            self._rows = [self.state + (False,)]
        elif q.startswith(("SELECT audience_idx, status", "SELECT state, audience_idx")):
            self._rows = []
        elif q.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._rows = [(False,)]
        elif q.startswith("WITH sealed_unconfessed AS ("):
            if self.info.transaction_status == TransactionStatus.INTRANS:
                self.order.append("correction_holds_under_lock")
            rows = []
            for ev_id, people, nid in self.sealed_unconfessed:
                rows.append(("sealed", ev_id, people, nid, 0))
            for people in self.staged_unconfessed:
                rows.append(("staged", None, people, None, 0))
            rows.append(("quarantined", None, self.quarantined_count, None, 0))
            for nid, corr_id in self.ended_confessions:
                rows.append(("ended", corr_id, 0, nid, 0))
            self._rows = rows
        elif q.startswith("SELECT pg_try_advisory_xact_lock_shared("):
            self._rows = [(True,)]
        elif q.startswith("SELECT EXISTS (SELECT 1 FROM spine.intake_overflow"):
            self._rows = [(False,)]
        elif q.startswith("SELECT c.card_id::text FROM spine.cards c WHERE c.tenant_id = %s AND c.card_id = ANY("):
            # which cards have a staged event: this store folds nothing
            self._rows = [(CARD,)] if self.staged_unconfessed or self.events else []
        elif q.startswith("UPDATE spine.cards SET base"):
            self.order.append("write card")
            self.state = args[:5]
            self.rowcount = 1
        elif q.startswith("INSERT INTO spine.event_staging"):
            self.order.append("stage proof")
            self.events.append((args[2], json.loads(args[3])))
            self.rowcount = 1
        else:
            raise AssertionError(f"unexpected SQL in _TerminalStore: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class TerminalHarmCorrectionGateTest(unittest.TestCase):
    def _run_terminal(self, store: _TerminalStore, *, told_first_map=None) -> dict:
        told_map = told_first_map or {}

        def _fake_told_first(_conn, *, tenant_id: str, notice_id: str) -> dict:
            self.assertEqual(tenant_id, TENANT)
            holding = told_map.get(notice_id, {})
            return {"told_first": not holding, "holding": holding}

        with (
            mock.patch.object(worker, "complete_recalls", return_value=0),
            mock.patch.object(worker, "_corrected", return_value={}),
            mock.patch.object(worker, "_verdict_errors", return_value=[]),
            mock.patch.object(worker, "rest_holds", return_value=[]),
            mock.patch.object(worker, "_seal", return_value={}),
            mock.patch.object(
                worker,
                "verify_export_for_terminal_seal",
                return_value=(worker.VerifyResult(True, None, "GREEN"), "0" * 64, set()),
            ),
            mock.patch.object(
                worker, "_checkpoint_over", return_value="fictional-checkpoint"
            ),
            mock.patch(
                "packages.spine.notify.correction.confession_told_first",
                side_effect=_fake_told_first,
            ),
        ):
            return worker._terminal(
                store,
                tenant_id=TENANT,
                sign=lambda v: v,
                trusted_ca_pem=self._ca_pem(),
            )

    @classmethod
    def _ca_pem(cls) -> bytes:
        if not hasattr(cls, "_cached_ca_pem"):
            tsa_dir = tempfile.mkdtemp(prefix="libration-2849-")
            cls.addClassCleanup(shutil.rmtree, tsa_dir, True)
            _generate_local_tsa(tsa_dir)
            cls._cached_ca_pem = pathlib.Path(tsa_dir, "ca.crt").read_bytes()
        return cls._cached_ca_pem

    def test_path_a_active_verified_card_held_on_sealed_staged_quarantined_and_unreadable_corrections(self):
        cases = [
            ("sealed", {"sealed_unconfessed": [(CORR_EVENT, 2, None)]}, "awaiting_confession"),
            ("staged", {"staged_unconfessed": [3]}, "correction_not_sealed"),
            ("quarantined", {"quarantined_count": 1}, "correction_unreadable"),
            ("unreadable_sealed", {"sealed_unconfessed": [(CORR_EVENT, -1, None)]}, "correction_unreadable"),
            ("unreadable_staged", {"staged_unconfessed": [-1]}, "correction_unreadable"),
        ]
        for label, kw, expected_reason in cases:
            with self.subTest(case=label):
                store = _TerminalStore(
                    state=("active", "verified_resolved", "protect_complete", "none", None),
                    **kw,
                )
                out = self._run_terminal(store)
                self.assertEqual(out["resolved"], 0)
                self.assertEqual(store.state[0], "active")
                self.assertEqual(store.events, [])
                self.assertEqual(len(out["held"]), 1)
                self.assertEqual(out["held"][0]["card_id"], CARD)
                self.assertEqual(out["held"][0]["layer"], "correction")
                self.assertIn(expected_reason, out["held"][0]["detail"])
                # Must have been checked inside the transaction under card lock!
                self.assertIn("correction_holds_under_lock", store.order)
                self.assertLess(
                    store.order.index("card lock"),
                    store.order.index("correction_holds_under_lock"),
                )
                self.assertIn("rollback", store.order)

    def test_path_a_resolved_pending_proof_held_from_seal_proof_under_lock(self):
        # Card ALREADY at resolved_pending_proof with an unconfessed sealed correction
        store = _TerminalStore(
            state=("resolved_pending_proof", "verified_resolved", "protect_complete", "none", None),
            sealed_unconfessed=[(CORR_EVENT, 1, None)],
        )
        out = self._run_terminal(store)
        self.assertEqual(out["resolved"], 0)
        self.assertEqual(store.state[0], "resolved_pending_proof")
        self.assertEqual(store.events, [])
        self.assertEqual(len(out["held"]), 1)
        self.assertEqual(out["held"][0]["layer"], "correction")
        self.assertIn("awaiting_confession", out["held"][0]["detail"])
        self.assertIn("correction_holds_under_lock", store.order)

    def test_path_a_concurrent_correction_between_resolve_pending_proof_and_seal_proof_is_caught_under_lock(self):
        # Card starts clean at active, moves to resolved_pending_proof, then a
        # staged harm correction lands before seal_proof takes the card lock.
        store = _TerminalStore(
            state=("active", "verified_resolved", "protect_complete", "none", None),
        )

        def _inject_concurrent_correction():
            store.staged_unconfessed.append(2)

        store.on_seal_proof_card_lock = _inject_concurrent_correction
        out = self._run_terminal(store)
        self.assertEqual(out["resolved"], 0)
        self.assertEqual(store.state[0], "resolved_pending_proof")
        self.assertEqual(store.events, [])
        self.assertEqual(len(out["held"]), 1)
        self.assertEqual(out["held"][0]["layer"], "correction")
        self.assertIn("correction_not_sealed", out["held"][0]["detail"])

    def test_path_a_work_done_lapsed_close_unverified_held_on_unconfessed_corrections(self):
        cases = [
            ("sealed", {"sealed_unconfessed": [(CORR_EVENT, 1, None)]}, "awaiting_confession"),
            ("staged", {"staged_unconfessed": [1]}, "correction_not_sealed"),
            ("quarantined", {"quarantined_count": 1}, "correction_unreadable"),
        ]
        for label, kw, expected_reason in cases:
            with self.subTest(case=label):
                store = _TerminalStore(
                    state=("active", "work_done", "protect_complete", "none", None),
                    ask_state="lapsed",
                    **kw,
                )
                out = self._run_terminal(store)
                self.assertEqual(out.get("closed", 0), 0)
                self.assertEqual(store.state[0], "active")
                self.assertEqual(store.events, [])
                self.assertEqual(len(out["held"]), 1)
                self.assertEqual(out["held"][0]["layer"], "correction")
                self.assertIn(expected_reason, out["held"][0]["detail"])
                self.assertIn("correction_holds_under_lock", store.order)

    def test_path_b_active_and_work_done_held_on_unreached_ended_confessions(self):
        for reason in ("last_inch_open", "never_sent", "unreached", "no_last_inch", "reach_unreadable"):
            for mode, state, ask_state in (
                ("verified_resolved", ("active", "verified_resolved", "protect_complete", "none", None), None),
                ("resolved_pending_proof", ("resolved_pending_proof", "verified_resolved", "protect_complete", "none", None), None),
                ("work_done_lapsed", ("active", "work_done", "protect_complete", "none", None), "lapsed"),
            ):
                with self.subTest(reason=reason, mode=mode):
                    store = _TerminalStore(
                        state=state,
                        ask_state=ask_state,
                        ended_confessions=[(NOTICE_CONF, CORR_EVENT)],
                    )
                    people = 0 if reason == "reach_unreadable" else 2
                    out = self._run_terminal(
                        store,
                        told_first_map={NOTICE_CONF: {reason: people}},
                    )
                    self.assertEqual(out["resolved"], 0)
                    self.assertEqual(out.get("closed", 0), 0)
                    self.assertEqual(store.state[0], state[0])
                    self.assertEqual(store.events, [])
                    self.assertEqual(len(out["held"]), 1)
                    self.assertEqual(out["held"][0]["layer"], "correction")
                    self.assertIn(reason, out["held"][0]["detail"])

    def test_clean_card_with_reached_confession_or_no_corrections_closes_normally(self):
        # Reached confession on active verified_resolved card -> closes to resolved
        store = _TerminalStore(
            state=("active", "verified_resolved", "protect_complete", "none", None),
            ended_confessions=[(NOTICE_CONF, CORR_EVENT)],
        )
        out = self._run_terminal(store, told_first_map={NOTICE_CONF: {}})
        self.assertEqual(out["resolved"], 1)
        self.assertEqual(out["held"], [])
        self.assertEqual(store.state[0], "resolved")

        # Clean work_done lapsed card -> closes to closed_unverified
        store2 = _TerminalStore(
            state=("active", "work_done", "protect_complete", "none", None),
            ask_state="lapsed",
            ended_confessions=[(NOTICE_CONF, CORR_EVENT)],
        )
        out2 = self._run_terminal(store2, told_first_map={NOTICE_CONF: {}})
        self.assertEqual(out2.get("closed"), 1)
        self.assertEqual(out2["held"], [])
        self.assertEqual(store2.state[0], "closed_unverified")


class ConsoleHoldsActiveCorrectionSurfaceTest(unittest.TestCase):
    def _make_holds_conn(self, *, base: str, sealed=None, staged=None, quarantined=0, ended=None):
        class _Cur:
            def __init__(self):
                self._next = None

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=()):
                q = " ".join(sql.split())
                if q == "SELECT spine.current_tenant()":
                    self._next = (TENANT,)
                elif q.startswith("WITH sealed_unconfessed AS ("):
                    rows = []
                    for ev_id, people, nid in (sealed or []):
                        rows.append(("sealed", ev_id, people, nid, 0))
                    for people in (staged or []):
                        rows.append(("staged", None, people, None, 0))
                    rows.append(("quarantined", None, quarantined, None, 0))
                    for nid, corr_id in (ended or []):
                        rows.append(("ended", corr_id, 0, nid, 0))
                    self._next = rows
                elif "FROM spine.cards" in q:
                    self._next = ("none", base)
                elif "FROM spine.audiences" in q:
                    self._next = []
                elif "FROM spine.notices" in q:
                    self._next = []
                elif "FROM spine.escalation_tasks" in q:
                    self._next = []
                elif "SELECT EXISTS" in q:
                    self._next = (False,)
                elif "SELECT COUNT(*)" in q and "redirect.contact_attempted" in q:
                    self._next = (0,)
                else:
                    raise AssertionError(f"unexpected SQL in holds stub: {q}")

            def fetchone(self):
                return self._next

            def fetchall(self):
                return self._next

        class _Conn:
            def cursor(self):
                return _Cur()

        return _Conn()

    def test_read_holds_surfaces_active_card_correction_and_reach_holds(self):
        for base in ("active", "resolved_pending_proof"):
            with self.subTest(base=base):
                conn = self._make_holds_conn(
                    base=base,
                    sealed=[(CORR_EVENT, 2, None)],
                    staged=[1],
                    quarantined=1,
                    ended=[(NOTICE_CONF, CORR_EVENT)],
                )
                with (
                    mock.patch("packages.spine.console.holds.assert_session_tenant"),
                    mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
                    mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
                    mock.patch("packages.spine.console.holds.sms_only", return_value=False),
                    mock.patch("packages.spine.console.holds.web_unrendered", return_value=None),
                    mock.patch("packages.spine.console.holds.bare_appeal", return_value=False),
                    mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
                    mock.patch(
                        "packages.spine.notify.correction.confession_told_first",
                        return_value={"told_first": False, "holding": {"last_inch_open": 1}},
                    ),
                ):
                    got = read_holds(conn, tenant_id=TENANT, card_id=CARD)
                self.assertIsInstance(got, CardHolds)
                reasons = [(h.reason, h.people) for h in got.correction_holds]
                self.assertEqual(
                    reasons,
                    [
                        ("correction_not_sealed", 1),
                        ("correction_unreadable", 0),
                        ("awaiting_confession", 2),
                        ("last_inch_open", 1),
                    ],
                )
                for h in got.correction_holds:
                    self.assertIn(h.reason, RETURN_HOLDS)

    def test_read_holds_active_card_with_no_correction_holds_is_empty(self):
        conn = self._make_holds_conn(base="active")
        with (
            mock.patch("packages.spine.console.holds.assert_session_tenant"),
            mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
            mock.patch("packages.spine.console.holds.sms_only", return_value=False),
            mock.patch("packages.spine.console.holds.web_unrendered", return_value=None),
            mock.patch("packages.spine.console.holds.bare_appeal", return_value=False),
            mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
        ):
            got = read_holds(conn, tenant_id=TENANT, card_id=CARD)
        self.assertEqual(got.correction_holds, [])


class _DischargeStore:
    """In-memory psycopg-shaped double exercising `protect.discharge_audience`
    SQL CAS semantics faithfully without a live PG container."""

    def __init__(
        self,
        *,
        audience_status: str = "unserved",
        notices: list[dict] | None = None,
        approvals: dict[str, dict] | None = None,
        snapshots: dict[str, bool] | None = None,
        staged_events: list[dict] | None = None,
        ended_replacements: dict[str, list[str]] | None = None,
    ):
        self.audience_status = audience_status
        self.notices = list(notices or [])
        self.approvals = dict(approvals or {})
        self.snapshots = dict(snapshots or {})
        self.staged_events = list(staged_events or [])
        self.ended_replacements = dict(ended_replacements or {})
        self.mutated_audiences = False
        self.staged_discharges: list[dict] = []
        self.queries: list[str] = []
        self._rows: list[tuple] = []
        self.rowcount = 0

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        yield

    def _slot_in_flight(self, states: list[str]) -> list[str]:
        return sorted(n["state"] for n in self.notices if n["state"] in states)

    def _slot_is_harm_correction(self) -> bool:
        for n in self.notices:
            if n.get("harm_correction"):
                return True
            if n.get("correction_event_id") is not None:
                return True
            ap_id = n.get("approval_id")
            if ap_id and ap_id in self.approvals:
                snap_id = self.approvals[ap_id].get("snapshot_id")
                if snap_id and self.snapshots.get(snap_id):
                    return True
            for ev in self.staged_events:
                if (
                    ev.get("literal") in ("notice.approved", "notice.withdrawn")
                    and ev.get("notice_id") == n.get("notice_id")
                ):
                    raw_ap = (ev.get("approval_id") or "").strip()
                    raw_sup = (ev.get("superseded_approval_id") or "").strip()
                    ev_ap = raw_ap or raw_sup
                    if ev_ap and ev_ap in self.approvals:
                        snap_id = self.approvals[ev_ap].get("snapshot_id")
                        if snap_id and self.snapshots.get(snap_id):
                            return True
        return False

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self.queries.append(q)
        self._rows = []
        self.rowcount = 0
        if q == "SELECT spine.current_tenant()":
            self._rows = [(TENANT,)]
        elif q.startswith("SELECT 1 FROM spine.cards"):
            self._rows = [(1,)]
        elif q.startswith("UPDATE spine.audiences AS a SET status = 'discharged'"):
            in_flight_states = params[5]
            blocked_in_flight = bool(self._slot_in_flight(in_flight_states))
            if "impact_snapshots" in q:
                # Primary CAS: forbids any harm_correction slot
                blocked_harm = self._slot_is_harm_correction()
                ok = (
                    self.audience_status == "unserved"
                    and not blocked_in_flight
                    and not blocked_harm
                )
            else:
                # Superseded-orphan CAS: re-asserts withdrawn/rejected, non-NULL
                # correction_event_id, and zero deliveries on every notice on slot
                bad_notice = any(
                    n["state"] not in ("withdrawn", "rejected")
                    or n.get("correction_event_id") is None
                    or bool(n.get("has_deliveries"))
                    for n in self.notices
                )
                ok = (
                    self.audience_status == "unserved"
                    and not blocked_in_flight
                    and not bad_notice
                )
            if ok:
                self.audience_status = "discharged"
                self.mutated_audiences = True
                self.rowcount = 1
            else:
                self.rowcount = 0
        elif q.startswith("SELECT a.status,"):
            in_flight_states = params[0]
            live = self._slot_in_flight(in_flight_states) or None
            if "harm_correction" in q:
                self._rows = [(self.audience_status, live, self._slot_is_harm_correction())]
            else:
                self._rows = [(self.audience_status, live)]
        elif q.startswith("SELECT n.notice_id::text, n.state, n.correction_event_id::text"):
            self._rows = [
                (
                    n["notice_id"],
                    n["state"],
                    n.get("correction_event_id"),
                    bool(n.get("has_deliveries")),
                )
                for n in self.notices
            ]
            self.rowcount = len(self._rows)
        elif q.startswith("SELECT DISTINCT n2.notice_id::text"):
            corr_id = params[3]
            self._rows = [(nid,) for nid in self.ended_replacements.get(corr_id, [])]
            self.rowcount = len(self._rows)
        elif q.startswith("INSERT INTO spine.event_staging"):
            self.staged_discharges.append(json.loads(params[2]))
            self.rowcount = 1
        else:
            raise AssertionError(f"unexpected SQL in _DischargeStore: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class ProtectDischargeHarmCorrectionGuardTest(unittest.TestCase):
    def test_refuses_discharging_withdrawn_recalled_harm_correction_slot(self):
        store = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": True,
                "approval_id": None,
                "correction_event_id": CORR_EVENT,
            }],
        )
        with mock.patch.object(protect, "complete_protect") as cp:
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="recalled confession should not be discharged",
                )
        self.assertFalse(store.mutated_audiences)
        self.assertEqual(store.audience_status, "unserved")
        self.assertEqual(store.staged_discharges, [])
        cp.assert_not_called()

    def test_refuses_discharging_draft_or_rejected_harm_correction_slot(self):
        for state in ("draft", "pending_approval", "rejected", "withdrawn"):
            with self.subTest(state=state):
                store = _DischargeStore(
                    audience_status="unserved",
                    notices=[{
                        "notice_id": NOTICE_CONF,
                        "state": state,
                        "harm_correction": True,
                        "approval_id": None,
                        "correction_event_id": None,
                    }],
                )
                with mock.patch.object(protect, "complete_protect") as cp:
                    with self.assertRaisesRegex(ValueError, "harm_correction"):
                        protect.discharge_audience(
                            store,
                            tenant_id=TENANT,
                            card_id=CARD,
                            audience_idx=1,
                            actor_ref="dean-rivera",
                            reason="attempt to drop confession slot",
                        )
                self.assertFalse(store.mutated_audiences)
                self.assertEqual(store.staged_discharges, [])
                cp.assert_not_called()

    def test_refuses_discharging_slot_bound_to_confession_snapshot_even_if_notice_flag_false(self):
        # Direct approval -> impact_snapshots(harm_correction=True)
        store_direct = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": False,
                "approval_id": APPROVAL_CONF,
                "correction_event_id": None,
            }],
            approvals={APPROVAL_CONF: {"snapshot_id": SNAP_CONF}},
            snapshots={SNAP_CONF: True},
        )
        with mock.patch.object(protect, "complete_protect") as cp:
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_direct,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="confession snapshot bound via approval",
                )
        self.assertFalse(store_direct.mutated_audiences)
        self.assertEqual(store_direct.staged_discharges, [])
        cp.assert_not_called()

        # Recalled notice with approval_id cleared + notice.withdrawn referencing confession approval
        store_recalled = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": False,
                "approval_id": None,
                "correction_event_id": None,
            }],
            approvals={APPROVAL_CONF: {"snapshot_id": SNAP_CONF}},
            snapshots={SNAP_CONF: True},
            staged_events=[{
                "literal": "notice.withdrawn",
                "notice_id": NOTICE_CONF,
                "superseded_approval_id": APPROVAL_CONF,
            }],
        )
        with mock.patch.object(protect, "complete_protect") as cp:
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_recalled,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="confession snapshot bound via recalled approval",
                )
        self.assertFalse(store_recalled.mutated_audiences)
        self.assertEqual(store_recalled.staged_discharges, [])
        cp.assert_not_called()

    def test_allows_discharging_normal_non_harm_correction_unserved_slot(self):
        for notices in (
            [],
            [{
                "notice_id": NOTICE_ORD,
                "state": "withdrawn",
                "harm_correction": False,
                "approval_id": None,
                "correction_event_id": None,
            }],
        ):
            with self.subTest(has_notice=bool(notices)):
                store = _DischargeStore(
                    audience_status="unserved",
                    notices=notices,
                )
                with mock.patch.object(protect, "complete_protect") as cp:
                    res = protect.discharge_audience(
                        store,
                        tenant_id=TENANT,
                        card_id=CARD,
                        audience_idx=0,
                        actor_ref="dean-rivera",
                        reason="ordinary audience no longer affected",
                    )
                self.assertEqual(res["status"], "discharged")
                self.assertTrue(store.mutated_audiences)
                self.assertEqual(store.audience_status, "discharged")
                self.assertEqual(len(store.staged_discharges), 1)
                self.assertEqual(store.staged_discharges[0]["audience_ref"], "0")
                cp.assert_called_once()

    def test_already_served_confession_slot_reports_served_status_not_pending(self):
        store = _DischargeStore(
            audience_status="served",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "notice_resolved",
                "harm_correction": True,
                "approval_id": APPROVAL_CONF,
                "correction_event_id": CORR_EVENT,
            }],
        )
        with mock.patch.object(protect, "complete_protect") as cp:
            with self.assertRaisesRegex(ValueError, "already 'served'"):
                protect.discharge_audience(
                    store,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="duplicate discharge over served confession",
                )
        self.assertFalse(store.mutated_audiences)
        self.assertEqual(store.staged_discharges, [])
        cp.assert_not_called()

    def test_superseded_zero_delivery_orphan_confession_slot_can_be_discharged_only_when_replacement_told_first(self):
        replacement_notice = "88888888-8888-4888-8888-888888882849"
        # Allowed: withdrawn, zero deliveries, non-NULL correction_event_id,
        # ended replacement on another slot with told_first=True.
        store_ok = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": True,
                "approval_id": None,
                "correction_event_id": CORR_EVENT,
                "has_deliveries": False,
            }],
            ended_replacements={CORR_EVENT: [replacement_notice]},
        )
        with (
            mock.patch.object(protect, "complete_protect") as cp,
            mock.patch.object(
                protect,
                "confession_told_first",
                return_value={"told_first": True, "holding": {}},
            ),
        ):
            res = protect.discharge_audience(
                store_ok,
                tenant_id=TENANT,
                card_id=CARD,
                audience_idx=1,
                actor_ref="dean-rivera",
                reason="superseded orphan slot after replacement resolved",
            )
        self.assertEqual(res["status"], "discharged")
        self.assertTrue(store_ok.mutated_audiences)
        self.assertEqual(len(store_ok.staged_discharges), 1)
        cp.assert_called_once()

        # Refused: replacement still has unreached people (`told_first=False`)
        store_unreached = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": True,
                "approval_id": None,
                "correction_event_id": CORR_EVENT,
                "has_deliveries": False,
            }],
            ended_replacements={CORR_EVENT: [replacement_notice]},
        )
        with (
            mock.patch.object(protect, "complete_protect") as cp,
            mock.patch.object(
                protect,
                "confession_told_first",
                return_value={"told_first": False, "holding": {"unreached": 1}},
            ),
        ):
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_unreached,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="replacement not reached yet",
                )
        self.assertFalse(store_unreached.mutated_audiences)
        cp.assert_not_called()

        # Refused: orphan slot carries delivery rows (`has_deliveries=True`)
        store_deliveries = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": True,
                "approval_id": None,
                "correction_event_id": CORR_EVENT,
                "has_deliveries": True,
            }],
            ended_replacements={CORR_EVENT: [replacement_notice]},
        )
        with (
            mock.patch.object(protect, "complete_protect") as cp,
            mock.patch.object(
                protect,
                "confession_told_first",
                return_value={"told_first": True, "holding": {}},
            ),
        ):
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store_deliveries,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="slot had delivery rows",
                )
        self.assertFalse(store_deliveries.mutated_audiences)
        cp.assert_not_called()

    def test_in_flight_harm_correction_slot_names_live_state_and_resolve_guidance(self):
        for live_state in ("approved", "dispatching", "notice_active"):
            with self.subTest(state=live_state):
                store = _DischargeStore(
                    audience_status="unserved",
                    notices=[{
                        "notice_id": NOTICE_CONF,
                        "state": live_state,
                        "harm_correction": True,
                        "approval_id": APPROVAL_CONF,
                        "correction_event_id": CORR_EVENT,
                    }],
                )
                with mock.patch.object(protect, "complete_protect") as cp:
                    with self.assertRaises(ValueError) as caught:
                        protect.discharge_audience(
                            store,
                            tenant_id=TENANT,
                            card_id=CARD,
                            audience_idx=1,
                            actor_ref="dean-rivera",
                            reason="attempt over live confession",
                        )
                msg = str(caught.exception)
                self.assertIn("harm_correction", msg)
                self.assertIn(live_state, msg)
                self.assertIn("RESOLVE THE NOTICE", msg)
                self.assertFalse(store.mutated_audiences)
                self.assertEqual(store.staged_discharges, [])
                cp.assert_not_called()

    def test_event_approval_uuid_nullifs_empty_approval_id_so_superseded_id_is_not_shadowed(self):
        # SQL predicate MUST wrap both legs of COALESCE in NULLIF(btrim(...), '')
        self.assertIn(
            "COALESCE(NULLIF(btrim(ev.payload->>'approval_id'), ''), "
            "NULLIF(btrim(ev.payload->>'superseded_approval_id'), ''))",
            protect._EVENT_APPROVAL_UUID,
        )
        # Empty-string approval_id alongside valid superseded_approval_id still refuses
        store = _DischargeStore(
            audience_status="unserved",
            notices=[{
                "notice_id": NOTICE_CONF,
                "state": "withdrawn",
                "harm_correction": False,
                "approval_id": None,
                "correction_event_id": None,
            }],
            approvals={APPROVAL_CONF: {"snapshot_id": SNAP_CONF}},
            snapshots={SNAP_CONF: True},
            staged_events=[{
                "literal": "notice.withdrawn",
                "notice_id": NOTICE_CONF,
                "approval_id": "   ",
                "superseded_approval_id": APPROVAL_CONF,
            }],
        )
        with mock.patch.object(protect, "complete_protect") as cp:
            with self.assertRaisesRegex(ValueError, "harm_correction"):
                protect.discharge_audience(
                    store,
                    tenant_id=TENANT,
                    card_id=CARD,
                    audience_idx=1,
                    actor_ref="dean-rivera",
                    reason="empty approval_id must not shadow superseded_approval_id",
                )
        self.assertFalse(store.mutated_audiences)
        self.assertEqual(store.staged_discharges, [])
        cp.assert_not_called()


class ConfessionRecallRetrySlotReuseTest(unittest.TestCase):
    def test_retry_reuses_existing_unserved_withdrawn_confession_slot_on_active_card(self):
        from datetime import datetime, timedelta, timezone

        class _ReuseCur:
            def __init__(self, *, reusable_idx: int | None):
                self._reusable_idx = reusable_idx
                self._rows: list[tuple] = []
                self.queries: list[str] = []

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql: str, _params=()):
                q = " ".join(sql.split())
                self.queries.append(q)
                self._rows = []
                if q == "SELECT spine.current_tenant()":
                    self._rows = [(TENANT,)]
                elif q == "SHOW transaction_isolation":
                    self._rows = [("read committed",)]
                elif q == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                    pass
                elif q.startswith("SELECT o.active FROM spine.operators o"):
                    self._rows = [(True,)]
                elif "shield_officer" in q and "FROM spine.operator_roles" in q:
                    self._rows = [(False,)]
                elif q.startswith("SELECT r.zone FROM spine.operator_roles r"):
                    self._rows = [(None,)]
                elif q.startswith("SELECT card_id, harm_correction FROM spine.impact_snapshots"):
                    self._rows = [(CARD, True)]
                elif q.startswith("SELECT base, protect FROM spine.cards"):
                    self._rows = [("active", "guiding")]
                elif q.startswith("SELECT a.audience_idx FROM spine.audiences a"):
                    self._rows = (
                        [(self._reusable_idx,)]
                        if self._reusable_idx is not None
                        else []
                    )
                elif q.startswith("SELECT COALESCE(MAX(audience_idx), -1)"):
                    self._rows = [(2,)]
                elif q.startswith("UPDATE spine.notices SET correction_event_id"):
                    pass
                else:
                    raise AssertionError(f"unexpected SQL in _ReuseCur: {q}")

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class _ReuseConn:
            def __init__(self, cur):
                self._cur = cur

            def cursor(self):
                return self._cur

            @contextmanager
            def transaction(self):
                yield

        expiry = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
        authorizer = {"operator_id": "99999999-9999-4999-8999-999999992849", "handle": "ops-lead"}

        # Case 1: reusable slot 1 found -> reuses slot 1 and skips `audience_added`
        cur_reuse = _ReuseCur(reusable_idx=1)
        conn_reuse = _ReuseConn(cur_reuse)
        with (
            mock.patch.object(confession_mod, "_refuse_under_freeze"),
            mock.patch.object(confession_mod, "commit_action") as ca,
            mock.patch.object(confession_mod, "compose_notice", return_value=NOTICE_CONF) as cn,
            mock.patch.object(confession_mod, "record_approval"),
            mock.patch.object(confession_mod, "_bound_snapshot_id", return_value=SNAP_CONF),
        ):
            nid = confession_mod.compose_and_approve_confession(
                conn_reuse,
                tenant_id=TENANT,
                card_id=CARD,
                confession_snapshot_id=SNAP_CONF,
                approver_ref="dean-rivera",
                reason="retry after recall",
                authorizer=authorizer,
                expiry=expiry,
                correction_event_id=CORR_EVENT,
            )
        self.assertEqual(nid, NOTICE_CONF)
        ca.assert_not_called()
        self.assertEqual(cn.call_args.kwargs["audience_idx"], 1)

        # Case 2: no reusable slot found -> calls `commit_action(..., 'audience_added')`
        cur_fresh = _ReuseCur(reusable_idx=None)
        conn_fresh = _ReuseConn(cur_fresh)
        with (
            mock.patch.object(confession_mod, "_refuse_under_freeze"),
            mock.patch.object(confession_mod, "commit_action") as ca,
            mock.patch.object(confession_mod, "compose_notice", return_value=NOTICE_CONF) as cn,
            mock.patch.object(confession_mod, "record_approval"),
            mock.patch.object(confession_mod, "_bound_snapshot_id", return_value=SNAP_CONF),
        ):
            confession_mod.compose_and_approve_confession(
                conn_fresh,
                tenant_id=TENANT,
                card_id=CARD,
                confession_snapshot_id=SNAP_CONF,
                approver_ref="dean-rivera",
                reason="fresh confession",
                authorizer=authorizer,
                expiry=expiry,
                correction_event_id=CORR_EVENT,
            )
        ca.assert_called_once()
        self.assertEqual(ca.call_args.args[3], "audience_added")
        self.assertEqual(cn.call_args.kwargs["audience_idx"], 2)


class TriageDisposeNotCampusHarmCorrectionBeltTest(unittest.TestCase):
    def test_dispose_not_campus_refuses_triaged_or_triage_review_card_with_active_harm_correction_hold(self):
        for base in ("triaged", "triage_review"):
            with self.subTest(base=base):
                store = _TerminalStore(
                    state=(base, "none", "none", "none", None),
                    sealed_unconfessed=[(CORR_EVENT, 2, None)],
                )

                orig_execute = store.execute

                def _exec(sql, args=()):
                    q = " ".join(sql.split())
                    if q.startswith("SELECT base FROM spine.cards"):
                        store._rows = [(store.state[0],)]
                        return
                    orig_execute(sql, args)

                store.execute = _exec  # type: ignore[assignment]
                with self.assertRaisesRegex(ValueError, "harm-correction") as caught:
                    ratify_mod.dispose_not_campus(
                        store,
                        tenant_id=TENANT,
                        card_id=CARD,
                        actor_ref="dean-rivera",
                        reason="not campus property",
                    )
                self.assertEqual(getattr(caught.exception, "holds", ()), ("harm_correction",))
                self.assertEqual(store.state[0], base)
                self.assertEqual(store.events, [])
                self.assertIn("correction_holds_under_lock", store.order)
                # #3163: ActionRefused is caught by commit_action so the
                # no-write transaction/savepoint closes cleanly without rolling
                # back and releasing the FOR NO KEY UPDATE card lock.
                self.assertIn("commit", store.order)
                self.assertNotIn("rollback", store.order)
                self.assertNotIn("write card", store.order)
                self.assertNotIn("stage proof", store.order)

    def test_dispose_not_campus_allows_clean_triaged_card_with_no_harm_correction_holds(self):
        store = _TerminalStore(
            state=("triaged", "none", "none", "none", None),
        )
        orig_execute = store.execute

        def _exec(sql, args=()):
            q = " ".join(sql.split())
            if q.startswith("SELECT base FROM spine.cards"):
                store._rows = [(store.state[0],)]
                return
            orig_execute(sql, args)

        store.execute = _exec  # type: ignore[assignment]
        ratify_mod.dispose_not_campus(
            store,
            tenant_id=TENANT,
            card_id=CARD,
            actor_ref="dean-rivera",
            reason="confirmed city sidewalk",
        )
        self.assertEqual(store.state[0], "closed_not_campus")
        self.assertEqual(len(store.events), 1)
        self.assertEqual(store.events[0][0], "report.dispositioned")


class CompletionWalkConfessionReachWitnessTest(unittest.TestCase):
    """Regression witness for PR #2936 Merge Queue failure on
    `test_completion_walk.CompletionWalk.test_20_the_work_is_closed_and_verified_and_the_card_resolves`:
      * Step 5.3 (`test_19`) sends the apology via `walk_case.Carrier` (SMS) and
        `walk_case.Mail` (email), both of which land in `dispatched` under #512.
      * Under #2849 (`worker._terminal()` enforcing HR-2 `confession_told_first`
        on active cards), a `dispatched`-only confession MUST hold step 1.6
        (`test_20`) at `active` until MX-250 reach (`gateway_accepted`) is
        delivered through `POST /webhooks/email/events` (or a human walks the
        last-inch task).
      * Step 5.3 MUST deliver the stand-in ESP's `delivery` webhook for every
        apology email sent in its second beat BEFORE its assertions run, so both
        the sound walk and attack modules (`attack_d`, `attack_i`) record MX-250
        reach on the confession before step 1.6 resolves card A.
    """

    def _run_step_19(self, *, send_fn):
        import os
        import shutil
        import tempfile
        from packages.spine.tests import test_completion_walk as walk_mod
        from packages.spine.tests import walk_case as case

        tmp = tempfile.mkdtemp(prefix="libration-2849-walk-w-")
        self.addCleanup(shutil.rmtree, tmp, True)
        carrier = case.Carrier(os.path.join(tmp, "carrier.jsonl"))
        mail = case.Mail(os.path.join(tmp, "mail.jsonl"))
        # Pre-seed step 1.5's prior sends (ordinary notice)
        carrier.send(
            endpoint=case.PHONE[case.HARMED],
            body="initial guidance",
            client_ref="00000000-0000-4000-8000-000000000001",
        )
        mail.send(
            endpoint=case.MAIL[case.STOPPED],
            subject="initial guidance",
            body="initial guidance",
            client_ref="00000000-0000-4000-8000-000000000002",
        )

        wire_posts: list[tuple[str, dict]] = []
        beat_calls = 0

        class _Resp:
            def __init__(self, status_code=200, payload=None):
                self.status_code = status_code
                self._payload = payload or {}
                self.text = json.dumps(self._payload)

            def json(self):
                return self._payload

        class _SeatClient:
            def __init__(self, state):
                self._state = state

            def get(self, url):
                if url.endswith("/ledger"):
                    entries = [{"event_id": "appr-ev-1", "literal": "notice.approved"}]
                    if self._state["folded_correction"]:
                        entries.append({"event_id": CORR_EVENT, "literal": "correction.issued"})
                    return _Resp(200, {"entries": entries})
                raise AssertionError(f"unexpected GET {url}")

            def post(self, url, json=None):
                if url.endswith("/corrections"):
                    self._state["corrected"] = True
                    return _Resp(200, {"harm_correction": True})
                if url.endswith("/confessions"):
                    self._state["confessed"] = True
                    return _Resp(200, {"notice_id": NOTICE_CONF})
                raise AssertionError(f"unexpected POST {url}")

        class _WireClient:
            def post(self, url, json=None):
                wire_posts.append((url, dict(json or {})))
                return _Resp(200, {"disposition": "accepted"})

        state = {"corrected": False, "confessed": False, "folded_correction": False}

        class _FakeWalk(unittest.TestCase):
            def runTest(self):
                pass

        fake = _FakeWalk()
        fake.case = {
            "a_card": CARD,
            "a_notice": NOTICE_ORD,
            "a_text": "initial guidance",
        }
        fake.carrier = carrier
        fake.mail = mail
        fake.wire = _WireClient()
        fake.need = lambda *keys: [fake.case[k] for k in keys]
        fake.seat = lambda _handle: _SeatClient(state)

        def _beat():
            nonlocal beat_calls
            beat_calls += 1
            if beat_calls == 1:
                state["folded_correction"] = True
            elif beat_calls == 2:
                send_fn(carrier, mail, case)
            return {"errors": {}}

        fake.beat = _beat
        return walk_mod.CompletionWalk.test_19_a_correction_reaches_the_person_harmed, fake, wire_posts

    def test_completion_walk_step_5_3_delivers_email_dlr_for_sound_walk(self):
        apology_ref = "aaaaaaaa-1111-4111-8111-111111111111"

        def _send_apology(carrier, mail, case):
            carrier.send(
                endpoint=case.PHONE[case.HARMED],
                body="apology sms",
                client_ref="bbbbbbbb-1111-4111-8111-111111111111",
            )
            mail.send(
                endpoint=case.MAIL[case.HARMED],
                subject="Correction",
                body="apology email",
                client_ref=apology_ref,
            )

        fn, fake, wire_posts = self._run_step_19(send_fn=_send_apology)
        fn(fake)
        self.assertEqual(
            wire_posts,
            [
                (
                    "/webhooks/email/events",
                    {"provider_ref": f"EM-{apology_ref[:8]}", "event": "delivery"},
                )
            ],
        )

    def test_completion_walk_step_5_3_delivers_email_dlr_before_attack_i_assertion_fails(self):
        stopped_ref = "cccccccc-2222-4222-8222-222222222222"

        def _send_to_stopped(carrier, mail, case):
            # Mirrors attack_i (`_apology_to_the_stopped`): SMS suppressed by
            # STOP, email dispatched to STOPPED, nothing sent to HARMED.
            mail.send(
                endpoint=case.MAIL[case.STOPPED],
                subject="Correction",
                body="apology email to stopped",
                client_ref=stopped_ref,
            )

        fn, fake, wire_posts = self._run_step_19(send_fn=_send_to_stopped)
        with self.assertRaisesRegex(
            AssertionError, "the apology did not reach the person harmed"
        ):
            fn(fake)
        # Delivery webhook MUST already have been posted for STOPPED's email so
        # step 1.6 (`test_20`) does not spread in `test_completion_walk_attack_i`.
        self.assertEqual(
            wire_posts,
            [
                (
                    "/webhooks/email/events",
                    {"provider_ref": f"EM-{stopped_ref[:8]}", "event": "delivery"},
                )
            ],
        )

    def test_dispatched_only_confession_holds_terminal_until_mx_delivery_reaches_gateway_accepted(self):
        # Prove #512 + #2849 interaction: `dispatched` on both channels is
        # `pending` (NOT `reached`) and MUST hold `_terminal()`, while MX-250
        # `gateway_accepted` on email is `reached` and lets `_terminal()` close.
        self.assertEqual(
            confession_mod._outcome_of({"sms": "dispatched", "email": "dispatched"})["outcome"],
            "pending",
        )
        self.assertEqual(
            confession_mod._outcome_of({"sms": "dispatched", "email": "gateway_accepted"})["outcome"],
            "reached",
        )

        store_held = _TerminalStore(
            state=("active", "verified_resolved", "protect_complete", "none", None),
            ended_confessions=[(NOTICE_CONF, CORR_EVENT)],
        )
        helper = TerminalHarmCorrectionGateTest()
        out_held = helper._run_terminal(
            store_held, told_first_map={NOTICE_CONF: {"unreached": 1}}
        )
        self.assertEqual(out_held["resolved"], 0)
        self.assertEqual(store_held.state[0], "active")
        self.assertEqual(out_held["held"][0]["layer"], "correction")
        self.assertIn("unreached", out_held["held"][0]["detail"])

        store_ok = _TerminalStore(
            state=("active", "verified_resolved", "protect_complete", "none", None),
            ended_confessions=[(NOTICE_CONF, CORR_EVENT)],
        )
        out_ok = helper._run_terminal(store_ok, told_first_map={NOTICE_CONF: {}})
        self.assertEqual(out_ok["resolved"], 1)
        self.assertEqual(out_ok["held"], [])
        self.assertEqual(store_ok.state[0], "resolved")


if __name__ == "__main__":
    unittest.main()
