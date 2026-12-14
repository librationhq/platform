"""Zero-DB regression witnesses for [P1] #2704: complete cross-card binding
across every lifecycle path in `packages/spine/ride_back.py`.

Covers all four sibling lifecycle paths missed by #2642 (#2582 PR 1/2):
1. `housekeep()` pass ordering + `_recover()`:
   - Stale (and fresh) `'sending'` asks pointing to another card's `approval_id`
     or `report_id` must be withdrawn as `approval_card_mismatch` /
     `report_card_mismatch` (honoring `0128`'s `ride_back_ask_moves` trigger
     transitions) and MUST NEVER stage `verification.ride_back_sent`.
2. `housekeep()` pass ordering + `_withdraw()` + `_lapse()` + `_not_sent()`:
   - `_withdraw()` must run BEFORE `_lapse()` and enforce binding even on
     expired live (`sent` / `outcome_ambiguous`) asks; `_lapse()` must also
     enforce cross-card binding directly so mismatched live asks are always
     withdrawn and NEVER transition to `'lapsed'`.
   - `_not_sent()` must withdraw expired mismatched `'approved'` asks with
     their mismatch why rather than `'not_sent'`.
3. `terminal_close_candidates()`:
   - Must require BOTH `(tenant_id, card_id, approval_id)` in `spine.approvals`
     and `(tenant_id, card_id, report_id)` in `spine.reports`, so a mismatched
     `'lapsed'` ask can never auto-close an unasked victim card.
4. `newest_ask()`, `attestation_refusal()`, `approve()`, `_count_answered_no()`,
   `holds_rows()`, and `answer(..., word='no')` negatives count:
   - Mismatched asks must be ignored so they can neither bypass the
     "ask the reporter first" attestation gate (`answered`/`yes`), nor
     deadlock `attestation_refusal()` / lawful `approve()` (`lapsed`/`OPEN`),
     nor inflate `answered_no` / `negatives` counts or open premature
     `ride_back_negatives` escalations.

Zero `db_util` import so this module runs in `road/check-fast`.
All fixtures use fictional data only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import ride_back  # noqa: E402


TENANT = "00000000-0000-4000-8000-000000000001"
CARD_A = "00000000-0000-4000-8000-000000000011"
CARD_B = "00000000-0000-4000-8000-000000000012"
REPORT_A = "00000000-0000-4000-8000-000000000021"
REPORT_B = "00000000-0000-4000-8000-000000000022"
APPROVAL_A = "00000000-0000-4000-8000-000000000031"
APPROVAL_B = "00000000-0000-4000-8000-000000000032"
ASK_A = "00000000-0000-4000-8000-000000000041"
ASK_B = "00000000-0000-4000-8000-000000000042"
TOKEN_A = "00000000-0000-4000-8000-00000000005a"
TOKEN_B = "00000000-0000-4000-8000-00000000005b"
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
PLACE = "Aspen Hall west entrance"


def _make_ask(
    *,
    ask_id: str = ASK_A,
    card_id: str = CARD_A,
    report_id: str = REPORT_A,
    approval_id: str = APPROVAL_A,
    state: str = "sent",
    answer: str | None = None,
    why: str | None = None,
    created_at: datetime = NOW - timedelta(hours=2),
    sending_at: datetime | None = None,
    window_ends_at: datetime | None = None,
    wire: str | None = "fictional_sms_2704",
    page_token: str = TOKEN_A,
) -> dict:
    return {
        "ask_id": ask_id,
        "tenant_id": TENANT,
        "card_id": card_id,
        "report_id": report_id,
        "approval_id": approval_id,
        "leaf": "access.entrance",
        "state": state,
        "answer": answer,
        "why": why,
        "created_at": created_at,
        "sending_at": sending_at,
        "window_ends_at": window_ends_at,
        "wire": wire,
        "page_token": page_token,
    }


class _RideBack2704Store:
    """In-memory SQL store honoring 0128's `ride_back_ask_moves` trigger and
    evaluating `EXISTS (... spine.approvals ...)` / `EXISTS (... spine.reports ...)`
    binding predicates faithfully based on the SQL text actually issued."""

    def __init__(
        self,
        *,
        asks: list[dict] | None = None,
        cards: dict[str, dict] | None = None,
        approvals: dict[str, str] | None = None,
        reports: dict[str, dict] | None = None,
        synthetic: bool = True,
        now: datetime = NOW,
    ):
        self.asks: list[dict] = [dict(a) for a in (asks or [])]
        self.cards: dict[str, dict] = {
            cid: dict(rec)
            for cid, rec in (
                cards
                or {
                    CARD_A: {
                        "base": "active",
                        "resolve": "work_done",
                        "protect": "protect_complete",
                        "created_at": NOW - timedelta(days=2),
                    },
                    CARD_B: {
                        "base": "active",
                        "resolve": "work_done",
                        "protect": "protect_complete",
                        "created_at": NOW - timedelta(days=1),
                    },
                }
            ).items()
        }
        # approval_id -> card_id
        self.approvals: dict[str, str] = dict(
            approvals if approvals is not None else {APPROVAL_A: CARD_A, APPROVAL_B: CARD_B}
        )
        # report_id -> {"card_id": ..., "shield_level": ...}
        self.reports: dict[str, dict] = {
            rid: dict(rec)
            for rid, rec in (
                reports
                if reports is not None
                else {
                    REPORT_A: {"card_id": CARD_A, "shield_level": "default"},
                    REPORT_B: {"card_id": CARD_B, "shield_level": "default"},
                }
            ).items()
        }
        self.synthetic = synthetic
        self.now = now
        self.staged: list[tuple[str, str, dict]] = []
        self.queries: list[tuple[str, tuple]] = []
        self.rows: list[tuple] = []
        self.rowcount: int = 0
        self.inserted_approvals: list[str] = []
        self.inserted_asks: list[str] = []

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        snap_asks = [dict(a) for a in self.asks]
        snap_staged = list(self.staged)
        try:
            yield
        except BaseException:
            self.asks = snap_asks
            self.staged = snap_staged
            raise

    def _ask_by_id(self, ask_id: str) -> dict | None:
        return next((a for a in self.asks if a["ask_id"] == ask_id), None)

    def _is_bound(self, ask: dict, *, check_approval: bool, check_report: bool) -> bool:
        if check_approval and self.approvals.get(ask["approval_id"]) != ask["card_id"]:
            return False
        if check_report:
            rep = self.reports.get(ask["report_id"])
            if rep is None or rep["card_id"] != ask["card_id"]:
                return False
        return True

    def _check_trigger_transition(self, old_state: str, new_state: str, *, why: str | None, window_ends_at):
        """Enforce `0128_the_reporter_is_asked.sql::ride_back_ask_moves` + CHECKs."""
        if old_state != new_state:
            allowed = (
                (old_state == "approved" and new_state in ("sending", "suppressed", "withdrawn"))
                or (old_state == "sending" and new_state in ("sent", "failed", "outcome_ambiguous"))
                or (
                    old_state in ("sent", "outcome_ambiguous")
                    and new_state in ("answered", "lapsed", "withdrawn")
                )
            )
            if not allowed:
                raise RuntimeError(
                    f"a ride-back ask does not move from {old_state} to {new_state}"
                )
        if new_state in ("sent", "outcome_ambiguous", "answered", "lapsed") and window_ends_at is None:
            raise RuntimeError("ride_back_window_once_sent violated")
        if new_state in ("suppressed", "failed", "withdrawn") and not (why and why.strip()):
            raise RuntimeError("ride_back_an_end_says_why violated")

    def _row_tuple(self, ask: dict) -> tuple:
        return tuple(ask[col] for col in ride_back._ASK_COLUMNS)

    def execute(self, sql: str, params=()):
        self.rows = []
        self.rowcount = 0
        compact = " ".join(sql.split())
        self.queries.append((compact, tuple(params)))

        if compact == "SELECT spine.current_tenant()":
            self.rows = [(TENANT,)]
            return

        if compact.startswith("SELECT synthetic FROM spine.tenants"):
            self.rows = [(self.synthetic,)]
            return

        if compact.startswith("SELECT now(), t.timezone"):
            self.rows = [(self.now, "UTC", None)]
            return

        if compact.startswith("SELECT value FROM spine.verification_params"):
            self.rows = [("72",)]
            return

        if compact.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self.rows = [(False,)]
            return

        if compact.startswith("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE"):
            _t, card_id = params
            if card_id in self.cards:
                self.rows = [(1,)]
            return

        if compact.startswith("SELECT card_id FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s"):
            _t, ask_id = params
            ask = self._ask_by_id(ask_id)
            if ask is not None:
                self.rows = [(ask["card_id"],)]
            return

        # _lock()
        if compact.startswith("SELECT a.ask_id, a.card_id,") and "a.ask_id = %s FOR UPDATE" in compact:
            _t, ask_id = params
            ask = self._ask_by_id(ask_id)
            if ask is not None:
                self.rows = [self._row_tuple(ask)]
            return

        # newest_ask()
        if compact.startswith("SELECT a.ask_id, a.card_id,") and "a.card_id = %s" in compact:
            _t, card_id = params
            check_appr = "spine.approvals" in compact and "card_id = a.card_id" in compact
            check_rep = "spine.reports" in compact and "card_id = a.card_id" in compact
            matching = [
                a
                for a in self.asks
                if a["card_id"] == card_id
                and self._is_bound(a, check_approval=check_appr, check_report=check_rep)
            ]
            matching.sort(key=lambda a: (a["created_at"], a["ask_id"]), reverse=True)
            if matching:
                self.rows = [self._row_tuple(matching[0])]
            return

        # _asks_in()
        if compact.startswith("SELECT a.ask_id FROM spine.ride_back_asks a WHERE a.tenant_id = %s AND a.state = ANY(%s)"):
            _t, states = params
            check_expired = "a.window_ends_at <= now()" in compact
            out = []
            for a in self.asks:
                if a["state"] not in states:
                    continue
                if check_expired and not (a["window_ends_at"] is not None and a["window_ends_at"] <= self.now):
                    continue
                out.append((a["ask_id"],))
            self.rows = out
            return

        # _binding_mismatch() / _withdraw() 4a check
        if compact.startswith("SELECT EXISTS (SELECT 1 FROM spine.approvals ap"):
            _t1, card_id_1, approval_id, _t2, card_id_2, report_id = params
            appr_ok = self.approvals.get(approval_id) == card_id_1
            rep = self.reports.get(report_id)
            rep_ok = rep is not None and rep["card_id"] == card_id_2
            self.rows = [(appr_ok, rep_ok)]
            return

        # receivable()
        if compact.startswith("SELECT t.synthetic, a.state IN ('sent', 'outcome_ambiguous')"):
            _t, ask_id = params
            ask = self._ask_by_id(ask_id)
            if ask is None:
                return
            card = self.cards[ask["card_id"]]
            live = (
                ask["state"] in ride_back.LIVE
                and ask["window_ends_at"] is not None
                and ask["window_ends_at"] > self.now
            )
            at_work_done = card["base"] == "active" and card["resolve"] == "work_done"
            shielded = any(
                r["card_id"] == ask["card_id"] and r["shield_level"] != "default"
                for r in self.reports.values()
            )
            appr_ok = self.approvals.get(ask["approval_id"]) == ask["card_id"]
            rep = self.reports.get(ask["report_id"])
            rep_ok = rep is not None and rep["card_id"] == ask["card_id"]
            self.rows = [(self.synthetic, live, at_work_done, shielded, appr_ok, rep_ok)]
            return

        # _recover() UPDATE sending -> outcome_ambiguous (stale or mismatched)
        if compact.startswith("UPDATE spine.ride_back_asks SET state = 'outcome_ambiguous'"):
            if "sending_at < now()" in compact:
                hours, _t, ask_id, stale_secs = params
                ask = self._ask_by_id(ask_id)
                if (
                    ask is not None
                    and ask["state"] == "sending"
                    and ask["sending_at"] is not None
                    and ask["sending_at"] < self.now - timedelta(seconds=stale_secs)
                ):
                    new_window = ask["window_ends_at"] or (self.now + timedelta(hours=hours))
                    self._check_trigger_transition(
                        ask["state"], "outcome_ambiguous", why=ask["why"], window_ends_at=new_window
                    )
                    ask["state"] = "outcome_ambiguous"
                    ask["window_ends_at"] = new_window
                    self.rowcount = 1
                    self.rows = [(new_window,)]
            else:
                _t, ask_id = params
                ask = self._ask_by_id(ask_id)
                if ask is not None and ask["state"] == "sending":
                    new_window = ask["window_ends_at"] or self.now
                    self._check_trigger_transition(
                        ask["state"], "outcome_ambiguous", why=ask["why"], window_ends_at=new_window
                    )
                    ask["state"] = "outcome_ambiguous"
                    ask["window_ends_at"] = new_window
                    self.rowcount = 1
            return

        # _lapse() UPDATE LIVE -> lapsed
        if compact.startswith("UPDATE spine.ride_back_asks SET state = 'lapsed'"):
            _t, ask_id, states = params
            ask = self._ask_by_id(ask_id)
            if (
                ask is not None
                and ask["state"] in states
                and ask["window_ends_at"] is not None
                and ask["window_ends_at"] <= self.now
            ):
                self._check_trigger_transition(
                    ask["state"], "lapsed", why=ask["why"], window_ends_at=ask["window_ends_at"]
                )
                ask["state"] = "lapsed"
                self.rowcount = 1
            return

        # _end() UPDATE state, why
        if compact.startswith("UPDATE spine.ride_back_asks SET state = %s, why = %s"):
            state, why, _t, ask_id = params
            ask = self._ask_by_id(ask_id)
            if ask is not None:
                self._check_trigger_transition(
                    ask["state"], state, why=why, window_ends_at=ask["window_ends_at"]
                )
                ask["state"] = state
                ask["why"] = why
                self.rowcount = 1
            return

        # _seal_sent() / stage_class_selection()
        if compact.startswith("INSERT INTO spine.event_staging"):
            if len(params) == 3:
                _t, card_id, payload = params
                literal = "verification.ride_back_sent"
            else:
                _t, card_id, literal, payload = params
            self.staged.append((card_id, literal, json.loads(payload)))
            self.rowcount = 1
            return

        # terminal_close_candidates()
        if compact.startswith("SELECT c.card_id::text, n.ask_id::text FROM spine.cards c"):
            check_appr = "spine.approvals" in compact and "card_id = a.card_id" in compact
            check_rep = "spine.reports" in compact and "card_id = a.card_id" in compact
            out = []
            for cid, card in sorted(
                self.cards.items(), key=lambda kv: (kv[1]["created_at"], kv[0])
            ):
                if (card["base"], card["resolve"], card["protect"]) != (
                    "active",
                    "work_done",
                    "protect_complete",
                ):
                    continue
                card_asks = [
                    a
                    for a in self.asks
                    if a["card_id"] == cid
                    and self._is_bound(a, check_approval=check_appr, check_report=check_rep)
                ]
                card_asks.sort(key=lambda a: (a["created_at"], a["ask_id"]), reverse=True)
                if card_asks and card_asks[0]["state"] == "lapsed":
                    out.append((cid, card_asks[0]["ask_id"]))
            self.rows = out
            return

        # _count_answered_no()
        if compact.startswith("SELECT count(*) FROM spine.cards c WHERE c.tenant_id = %s AND c.base = 'active'"):
            check_appr = "spine.approvals" in compact and "card_id = a.card_id" in compact
            check_rep = "spine.reports" in compact and "card_id = a.card_id" in compact
            count = 0
            for cid, card in self.cards.items():
                if card["base"] != "active":
                    continue
                card_asks = [
                    a
                    for a in self.asks
                    if a["card_id"] == cid
                    and self._is_bound(a, check_approval=check_appr, check_report=check_rep)
                ]
                card_asks.sort(key=lambda a: (a["created_at"], a["ask_id"]), reverse=True)
                if card_asks and card_asks[0]["state"] == "answered" and card_asks[0]["answer"] == "no":
                    count += 1
            self.rows = [(count,)]
            return

        # answer() word == 'no' prior negatives count
        if compact.startswith("SELECT count(*) FROM spine.ride_back_asks"):
            _t, card_id = params
            check_appr = "spine.approvals" in compact and "card_id = a.card_id" in compact
            check_rep = "spine.reports" in compact and "card_id = a.card_id" in compact
            count = sum(
                1
                for a in self.asks
                if a["card_id"] == card_id
                and a["state"] == "answered"
                and a["answer"] == "no"
                and self._is_bound(a, check_approval=check_appr, check_report=check_rep)
            )
            self.rows = [(count,)]
            return

        # approve() helper queries
        if compact.startswith("SELECT report_id FROM spine.reports WHERE tenant_id = %s AND card_id = %s"):
            _t, card_id = params
            for rid, rec in self.reports.items():
                if rec["card_id"] == card_id:
                    self.rows = [(rid,)]
                    return
            return

        if compact.startswith("INSERT INTO spine.approvals"):
            new_appr = "00000000-0000-4000-8000-000000000099"
            self.approvals[new_appr] = params[1]
            self.inserted_approvals.append(new_appr)
            self.rows = [(new_appr,)]
            self.rowcount = 1
            return

        if compact.startswith("INSERT INTO spine.ride_back_asks"):
            new_ask = "00000000-0000-4000-8000-000000000098"
            self.inserted_asks.append(new_ask)
            self.asks.append(
                _make_ask(
                    ask_id=new_ask,
                    card_id=params[1],
                    report_id=params[2],
                    approval_id=params[3],
                    state="approved",
                    created_at=self.now,
                )
            )
            self.rows = [(new_ask,)]
            self.rowcount = 1
            return

        # answer() live token + update answered
        if compact.startswith("SELECT a.ask_id, a.card_id, a.leaf, a.page_token::text"):
            _t, token = params
            for a in self.asks:
                if (
                    a["page_token"] == token
                    and a["state"] in ride_back.LIVE
                    and a["window_ends_at"] is not None
                    and a["window_ends_at"] > self.now
                    and self.synthetic
                    and self._is_bound(a, check_approval=True, check_report=True)
                ):
                    self.rows = [(a["ask_id"], a["card_id"], a["leaf"], a["page_token"])]
                    return
            return

        if compact.startswith("UPDATE spine.ride_back_asks SET state = 'answered'"):
            word, _t, ask_id = params
            ask = self._ask_by_id(ask_id)
            if ask is not None:
                self._check_trigger_transition(
                    ask["state"], "answered", why=ask["why"], window_ends_at=ask["window_ends_at"]
                )
                ask["state"] = "answered"
                ask["answer"] = word
                self.rowcount = 1
            return

        raise AssertionError(f"unexpected SQL in _RideBack2704Store: {compact}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)


class RideBack2704OfflineTest(unittest.TestCase):
    """Zero-DB regression witnesses for all 4 mechanisms of [P1] #2704."""

    # ── Mechanism 1: _recover() cross-card binding ────────────────────────
    def test_recover_withdraws_stale_sending_cross_card_asks_without_sealing(self):
        stale_at = NOW - timedelta(seconds=ride_back.STALE_SENDING_SECONDS + 60)
        cases = (
            ("cross_approval", REPORT_A, APPROVAL_B, "approval_card_mismatch"),
            ("cross_report", REPORT_B, APPROVAL_A, "report_card_mismatch"),
            ("both_mismatched", REPORT_B, APPROVAL_B, "approval_card_mismatch"),
        )
        for label, rep_id, appr_id, expected_why in cases:
            with self.subTest(case=label):
                ask = _make_ask(
                    card_id=CARD_A,
                    report_id=rep_id,
                    approval_id=appr_id,
                    state="sending",
                    sending_at=stale_at,
                )
                store = _RideBack2704Store(asks=[ask])
                report: dict = {}
                ride_back._recover(store, TENANT, report)
                self.assertEqual(store.asks[0]["state"], "withdrawn")
                self.assertEqual(store.asks[0]["why"], expected_why)
                self.assertEqual(store.staged, [], "mismatched ask must NEVER seal ride_back_sent")
                self.assertEqual(report, {"withdrawn": 1})

    def test_recover_withdraws_fresh_sending_cross_card_ask_without_sealing(self):
        fresh_at = NOW - timedelta(seconds=5)
        ask = _make_ask(
            card_id=CARD_A,
            report_id=REPORT_B,
            approval_id=APPROVAL_A,
            state="sending",
            sending_at=fresh_at,
        )
        store = _RideBack2704Store(asks=[ask])
        report: dict = {}
        ride_back._recover(store, TENANT, report)
        self.assertEqual(store.asks[0]["state"], "withdrawn")
        self.assertEqual(store.asks[0]["why"], "report_card_mismatch")
        self.assertEqual(store.staged, [])
        self.assertEqual(report, {"withdrawn": 1})

    def test_recover_preserves_lawful_stale_and_fresh_sending_asks(self):
        stale_at = NOW - timedelta(seconds=ride_back.STALE_SENDING_SECONDS + 60)
        fresh_at = NOW - timedelta(seconds=10)
        stale_ask = _make_ask(
            ask_id=ASK_A,
            card_id=CARD_A,
            report_id=REPORT_A,
            approval_id=APPROVAL_A,
            state="sending",
            sending_at=stale_at,
        )
        fresh_ask = _make_ask(
            ask_id=ASK_B,
            card_id=CARD_B,
            report_id=REPORT_B,
            approval_id=APPROVAL_B,
            state="sending",
            sending_at=fresh_at,
            page_token=TOKEN_B,
        )
        store = _RideBack2704Store(asks=[stale_ask, fresh_ask])
        report: dict = {}
        ride_back._recover(store, TENANT, report)
        self.assertEqual(store.asks[0]["state"], "outcome_ambiguous")
        self.assertEqual(store.asks[1]["state"], "sending")
        self.assertEqual(report, {"recovered": 1})
        self.assertEqual(len(store.staged), 1)
        cid, literal, payload = store.staged[0]
        self.assertEqual((cid, literal), (CARD_A, "verification.ride_back_sent"))
        self.assertEqual(payload["outcome"], "outcome_ambiguous")
        self.assertTrue(payload["recovered"])

    # ── Mechanism 2: housekeep() ordering + _withdraw() + _lapse() ────────
    def test_housekeep_runs_withdraw_before_lapse(self):
        order: list[str] = []
        with (
            mock.patch.object(ride_back, "_not_sent", side_effect=lambda *_: order.append("not_sent")),
            mock.patch.object(ride_back, "_recover", side_effect=lambda *_: order.append("recover")),
            mock.patch.object(ride_back, "_withdraw", side_effect=lambda *_: order.append("withdraw")),
            mock.patch.object(ride_back, "_lapse", side_effect=lambda *_: order.append("lapse")),
            mock.patch.object(ride_back, "_count_answered_no", side_effect=lambda *_: order.append("count")),
        ):
            ride_back.housekeep(mock.MagicMock(), tenant_id=TENANT)
        self.assertEqual(order, ["not_sent", "recover", "withdraw", "lapse", "count"])
        self.assertLess(order.index("withdraw"), order.index("lapse"))

    def test_housekeep_withdraws_expired_live_cross_card_asks_instead_of_lapsing(self):
        expired = NOW - timedelta(minutes=5)
        for state in ride_back.LIVE:
            for label, rep_id, appr_id, expected_why in (
                ("cross_approval", REPORT_A, APPROVAL_B, "approval_card_mismatch"),
                ("cross_report", REPORT_B, APPROVAL_A, "report_card_mismatch"),
            ):
                with self.subTest(state=state, case=label):
                    ask = _make_ask(
                        card_id=CARD_A,
                        report_id=rep_id,
                        approval_id=appr_id,
                        state=state,
                        window_ends_at=expired,
                    )
                    store = _RideBack2704Store(asks=[ask])
                    out = ride_back.housekeep(store, tenant_id=TENANT)
                    self.assertEqual(store.asks[0]["state"], "withdrawn")
                    self.assertEqual(store.asks[0]["why"], expected_why)
                    self.assertEqual(out, {"withdrawn": 1})

    def test_lapse_direct_withdraws_expired_live_cross_card_asks_never_lapses(self):
        expired = NOW - timedelta(minutes=5)
        for state in ride_back.LIVE:
            for label, rep_id, appr_id, expected_why in (
                ("cross_approval", REPORT_A, APPROVAL_B, "approval_card_mismatch"),
                ("cross_report", REPORT_B, APPROVAL_A, "report_card_mismatch"),
            ):
                with self.subTest(state=state, case=label):
                    ask = _make_ask(
                        card_id=CARD_A,
                        report_id=rep_id,
                        approval_id=appr_id,
                        state=state,
                        window_ends_at=expired,
                    )
                    store = _RideBack2704Store(asks=[ask])
                    report: dict = {}
                    ride_back._lapse(store, TENANT, report)
                    self.assertEqual(store.asks[0]["state"], "withdrawn")
                    self.assertEqual(store.asks[0]["why"], expected_why)
                    self.assertEqual(report, {"withdrawn": 1})

    def test_housekeep_still_lapses_lawful_expired_live_ask(self):
        ask = _make_ask(
            card_id=CARD_A,
            report_id=REPORT_A,
            approval_id=APPROVAL_A,
            state="sent",
            window_ends_at=NOW - timedelta(minutes=5),
        )
        store = _RideBack2704Store(asks=[ask])
        out = ride_back.housekeep(store, tenant_id=TENANT)
        self.assertEqual(store.asks[0]["state"], "lapsed")
        self.assertEqual(out, {"lapsed": 1})

    def test_not_sent_withdraws_expired_approved_cross_card_ask_with_mismatch_why(self):
        old_created = NOW - timedelta(seconds=ride_back.UNSENT_ASK_SECONDS + 120)
        for label, rep_id, appr_id, expected_why in (
            ("cross_approval", REPORT_A, APPROVAL_B, "approval_card_mismatch"),
            ("cross_report", REPORT_B, APPROVAL_A, "report_card_mismatch"),
            ("lawful", REPORT_A, APPROVAL_A, "not_sent"),
        ):
            with self.subTest(case=label):
                ask = _make_ask(
                    card_id=CARD_A,
                    report_id=rep_id,
                    approval_id=appr_id,
                    state="approved",
                    created_at=old_created,
                )
                store = _RideBack2704Store(asks=[ask])
                report: dict = {}
                ride_back._not_sent(store, TENANT, report)
                self.assertEqual(store.asks[0]["state"], "withdrawn")
                self.assertEqual(store.asks[0]["why"], expected_why)
                self.assertEqual(report, {"withdrawn": 1})

    # ── Mechanism 3: terminal_close_candidates() ──────────────────────────
    def test_terminal_close_candidates_ignores_mismatched_lapsed_asks(self):
        for label, rep_id, appr_id in (
            ("cross_approval", REPORT_A, APPROVAL_B),
            ("cross_report", REPORT_B, APPROVAL_A),
        ):
            with self.subTest(case=label):
                mismatched = _make_ask(
                    ask_id=ASK_A,
                    card_id=CARD_A,
                    report_id=rep_id,
                    approval_id=appr_id,
                    state="lapsed",
                    window_ends_at=NOW - timedelta(hours=1),
                )
                lawful = _make_ask(
                    ask_id=ASK_B,
                    card_id=CARD_B,
                    report_id=REPORT_B,
                    approval_id=APPROVAL_B,
                    state="lapsed",
                    window_ends_at=NOW - timedelta(hours=1),
                    page_token=TOKEN_B,
                )
                store = _RideBack2704Store(asks=[mismatched, lawful])
                candidates = ride_back.terminal_close_candidates(store, TENANT)
                self.assertEqual(candidates, {CARD_B: ASK_B})
                self.assertNotIn(CARD_A, candidates)
                sql = next(q for q, _p in store.queries if "SELECT c.card_id::text" in q)
                self.assertIn("spine.approvals", sql)
                self.assertIn("ap.card_id = a.card_id", sql)
                self.assertIn("spine.reports", sql)
                self.assertIn("ar.card_id = a.card_id", sql)

    # ── Mechanism 4: newest_ask / attestation_refusal / approve / counts ──
    def test_newest_ask_ignores_mismatched_asks_and_finds_older_lawful_ask(self):
        older_lawful = _make_ask(
            ask_id=ASK_A,
            card_id=CARD_A,
            report_id=REPORT_A,
            approval_id=APPROVAL_A,
            state="answered",
            answer="no",
            created_at=NOW - timedelta(hours=5),
            window_ends_at=NOW + timedelta(hours=60),
        )
        newer_mismatched = _make_ask(
            ask_id=ASK_B,
            card_id=CARD_A,
            report_id=REPORT_B,
            approval_id=APPROVAL_A,
            state="answered",
            answer="yes",
            created_at=NOW - timedelta(hours=1),
            window_ends_at=NOW + timedelta(hours=70),
            page_token=TOKEN_B,
        )
        store = _RideBack2704Store(asks=[older_lawful, newer_mismatched])
        found = ride_back.newest_ask(store, TENANT, CARD_A)
        self.assertIsNotNone(found)
        self.assertEqual(found["ask_id"], ASK_A)
        self.assertEqual(found["answer"], "no")

    def test_attestation_refusal_does_not_bypass_gate_on_mismatched_asks(self):
        bypass_shapes = (
            ("answered_yes_bad_approval", "answered", "yes", None, REPORT_A, APPROVAL_B),
            ("answered_yes_bad_report", "answered", "yes", None, REPORT_B, APPROVAL_A),
            ("withdrawn_not_sent_bad_approval", "withdrawn", None, "not_sent", REPORT_A, APPROVAL_B),
            ("suppressed_bad_report", "suppressed", None, "opted_out", REPORT_B, APPROVAL_A),
            ("failed_bad_approval", "failed", None, "provider_refused", REPORT_A, APPROVAL_B),
        )
        for label, state, ans, why, rep_id, appr_id in bypass_shapes:
            with self.subTest(case=label):
                ask = _make_ask(
                    card_id=CARD_A,
                    report_id=rep_id,
                    approval_id=appr_id,
                    state=state,
                    answer=ans,
                    why=why,
                    window_ends_at=NOW + timedelta(hours=70) if state == "answered" else None,
                )
                store = _RideBack2704Store(asks=[ask])
                with mock.patch.object(ride_back, "askable", return_value=(True, None)):
                    refusal = ride_back.attestation_refusal(store, TENANT, CARD_A)
                self.assertEqual(refusal, "'reporter_ride_back': ask the reporter first")

    def test_attestation_refusal_does_not_deadlock_on_mismatched_lapsed_or_open(self):
        for state in ride_back.OPEN + ("lapsed",):
            for label, rep_id, appr_id in (
                ("cross_approval", REPORT_A, APPROVAL_B),
                ("cross_report", REPORT_B, APPROVAL_A),
            ):
                with self.subTest(state=state, case=label):
                    ask = _make_ask(
                        card_id=CARD_A,
                        report_id=rep_id,
                        approval_id=appr_id,
                        state=state,
                        window_ends_at=NOW + timedelta(hours=70)
                        if state in ("sent", "outcome_ambiguous", "lapsed")
                        else None,
                    )
                    store = _RideBack2704Store(asks=[ask])
                    # Non-askable card must fall through (None), not deadlock.
                    with mock.patch.object(ride_back, "askable", return_value=(False, "not_an_sms_report")):
                        self.assertIsNone(ride_back.attestation_refusal(store, TENANT, CARD_A))
                    # Askable card must ask reporter first, not deadlock on mismatched state.
                    with mock.patch.object(ride_back, "askable", return_value=(True, None)):
                        self.assertEqual(
                            ride_back.attestation_refusal(store, TENANT, CARD_A),
                            "'reporter_ride_back': ask the reporter first",
                        )

    def test_approve_not_deadlocked_by_mismatched_lapsed_ask_but_refuses_lawful_lapsed(self):
        for label, rep_id, appr_id, should_succeed in (
            ("mismatched_approval", REPORT_A, APPROVAL_B, True),
            ("mismatched_report", REPORT_B, APPROVAL_A, True),
            ("lawful_lapsed", REPORT_A, APPROVAL_A, False),
        ):
            with self.subTest(case=label):
                ask = _make_ask(
                    card_id=CARD_A,
                    report_id=rep_id,
                    approval_id=appr_id,
                    state="lapsed",
                    window_ends_at=NOW - timedelta(hours=1),
                )
                store = _RideBack2704Store(asks=[ask])
                with (
                    mock.patch.object(ride_back, "require_active_non_shield_operator"),
                    mock.patch.object(ride_back, "askable", return_value=(True, None)),
                    mock.patch.object(
                        ride_back,
                        "leaf_class_and_source",
                        return_value=("access.entrance", "machine", "reporter_ride_back", {}),
                    ),
                    mock.patch.object(ride_back, "words", return_value=ride_back.SMS.replace("{place}", PLACE)),
                    mock.patch.object(ride_back, "stage_class_selection"),
                ):
                    if should_succeed:
                        out = ride_back.approve(
                            store,
                            tenant_id=TENANT,
                            card_id=CARD_A,
                            approver_ref="dean-rivera",
                            reason="fictional 2704 approval",
                        )
                        self.assertEqual(out["state"], "approved")
                        self.assertEqual(len(store.inserted_asks), 1)
                    else:
                        with self.assertRaisesRegex(ValueError, "lapsed"):
                            ride_back.approve(
                                store,
                                tenant_id=TENANT,
                                card_id=CARD_A,
                                approver_ref="dean-rivera",
                                reason="fictional 2704 approval",
                            )

    def test_count_answered_no_ignores_mismatched_no_asks(self):
        mismatched_no = _make_ask(
            ask_id=ASK_A,
            card_id=CARD_A,
            report_id=REPORT_B,
            approval_id=APPROVAL_A,
            state="answered",
            answer="no",
            window_ends_at=NOW + timedelta(hours=60),
        )
        lawful_no = _make_ask(
            ask_id=ASK_B,
            card_id=CARD_B,
            report_id=REPORT_B,
            approval_id=APPROVAL_B,
            state="answered",
            answer="no",
            window_ends_at=NOW + timedelta(hours=60),
            page_token=TOKEN_B,
        )
        store = _RideBack2704Store(asks=[mismatched_no, lawful_no])
        report: dict = {}
        ride_back._count_answered_no(store, TENANT, report)
        self.assertEqual(report, {"answered_no": 1})

        # Only mismatched No -> zero count (key omitted).
        store_only_bad = _RideBack2704Store(asks=[mismatched_no])
        report_bad: dict = {}
        ride_back._count_answered_no(store_only_bad, TENANT, report_bad)
        self.assertEqual(report_bad, {})

    def test_holds_rows_ignores_mismatched_asks(self):
        mismatched = _make_ask(
            card_id=CARD_A,
            report_id=REPORT_A,
            approval_id=APPROVAL_B,
            state="sent",
            window_ends_at=NOW + timedelta(hours=60),
        )
        store = _RideBack2704Store(asks=[mismatched])
        self.assertEqual(ride_back.holds_rows(store, TENANT, CARD_A), [])

    def test_answer_no_ignores_prior_mismatched_no_when_counting_negatives(self):
        prior_mismatched_no = _make_ask(
            ask_id=ASK_A,
            card_id=CARD_A,
            report_id=REPORT_B,
            approval_id=APPROVAL_A,
            state="answered",
            answer="no",
            created_at=NOW - timedelta(days=1),
            window_ends_at=NOW + timedelta(hours=24),
        )
        live_lawful = _make_ask(
            ask_id=ASK_B,
            card_id=CARD_A,
            report_id=REPORT_A,
            approval_id=APPROVAL_A,
            state="sent",
            created_at=NOW - timedelta(hours=1),
            window_ends_at=NOW + timedelta(hours=71),
            page_token=TOKEN_B,
        )
        store = _RideBack2704Store(asks=[prior_mismatched_no, live_lawful])
        committed = []
        opened_tasks = []
        with (
            mock.patch.object(
                ride_back,
                "commit_action",
                side_effect=lambda _c, _t, cid, action, payload, **kw: committed.append(
                    (cid, action, payload)
                ),
            ),
            mock.patch.object(
                ride_back,
                "open_task",
                side_effect=lambda *a, **kw: opened_tasks.append((a, kw)) or "task-1",
            ),
        ):
            ok = ride_back.answer(store, tenant_id=TENANT, token=TOKEN_B, word="no")
        self.assertTrue(ok)
        self.assertEqual(opened_tasks, [], "prior mismatched No must NOT trigger escalation on first lawful No")
        self.assertEqual(len(committed), 1)
        self.assertEqual(committed[0][2]["negatives"], 1)


if __name__ == "__main__":
    unittest.main()
