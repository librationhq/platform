"""Zero-DB witnesses for Founder Ruling F1 (#678) reconciliation with DD-009
(`#1063`, `_born_emergency`) and `0127` single-card uniqueness.

Verifies without a live PostgreSQL instance:
  1. The `#678` expected-failure mark and `@unittest.expectedFailure` decorator
     are removed from `test_repeat_alarm_holds_attack.py`, and `#690` has since
     been cured too so zero standing marks remain in that module.
  2. `appeal.open_appeal` routes a new true alarm on a released non-terminal
     card (`handoff_confirmed` -> `can_engage=False, held_now=False`) through
     DD-009's `_born_emergency`, never mutating `spine.cards.overlay` on the
     released card, while still engaging an unheld open card (`none`) in place
     and leaving a live hold (`engaged`/`contact_attempted`) untouched.
  3. `appeal._CAN_ENGAGE` and `appeal._HELD_NOW` partition `statespec.model`
     overlays so `handoff_confirmed` deterministically enters `_born_emergency`,
     and `0127` + `triage/handoff.py` preserve single-episode-per-card
     uniqueness (`UNIQUE(tenant_id,card_id)`).
"""
import ast
import contextlib
import inspect
import json
import pathlib
import sys
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from packages.spine import appeal  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.statespec.model import (  # noqa: E402
    OVERLAY_LIVE, Overlay, TERMINALS, actions)
from packages.spine.triage import handoff  # noqa: E402
from road import expected_failures  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000006780"
ORIG_CARD = "00000000-0000-4000-8000-000000006781"
ORIG_REPORT = "00000000-0000-4000-8000-000000006782"
BORN_CARD = "00000000-0000-4000-8000-000000006783"
BORN_REPORT = "00000000-0000-4000-8000-000000006784"
FALLBACK_APPEAL = "00000000-0000-4000-8000-000000006785"
ONCALL_SEAT = "ops-lead"
FIXED_PROVENANCE = {
    "source": "member_web",
    "chain": "direct",
    "time": "2026-12-07T12:00:00+00:00",
}


class _FakeCursor:
    """Minimal cursor capturing writes and answering `appeal.open_appeal` reads."""

    def __init__(self, conn, *, can_engage: bool, held_now: bool,
                 overlay: str | None = None):
        self.connection = conn
        self._can_engage = can_engage
        self._held_now = held_now
        self._overlay = (
            overlay if overlay is not None
            else ("none" if can_engage else ("engaged" if held_now else "handoff_confirmed"))
        )
        self._last = None
        self._all = []
        self.executed = []
        self.card_updates = []
        self.appeals_inserted = []
        self.staged = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        self.executed.append(sql)
        self._last = None
        self._all = []
        if "spine.current_tenant()" in sql:
            self._last = (TENANT,)
        elif "SHOW transaction_isolation" in sql:
            self._last = ("read committed",)
        elif "FROM spine.operators o" in sql and "FOR SHARE" in sql:
            self._all = []
        elif "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
            self._last = None
        elif "FROM spine.reports r" in sql and "r.verification_tier" in sql:
            self._last = (ORIG_CARD, "unverified")
        elif "FROM spine.cards" in sql and "FOR NO KEY UPDATE" in sql:
            if "overlay = 'none'" in sql and self._overlay != "none":
                self._last = None
            else:
                self._last = (self._can_engage, self._held_now)
        elif "FROM spine.cards" in sql and "FOR KEY SHARE" in sql:
            self._last = (1,)
        elif "FROM spine.cards" in sql and "FOR SHARE" in sql:
            self._last = (self._held_now,)
        elif "FROM spine.reports" in sql and "FOR SHARE" in sql:
            self._last = (1,)
            self._all = [(1,)]
        elif "shield_level <> 'default'" in sql and "implicated_refs" in sql:
            self._last = (False, None)
        elif sql.startswith("UPDATE spine.cards SET overlay = 'engaged'"):
            self.card_updates.append((sql, params))
        elif "contested AS (" in sql:
            self._last = (ONCALL_SEAT, [], [])
        elif sql.startswith("INSERT INTO spine.appeals"):
            chosen_id = params[0] or FALLBACK_APPEAL
            self.appeals_inserted.append({
                "appeal_id": chosen_id,
                "card_id": params[2],
                "opened_by": params[3],
                "concerns": json.loads(params[4]),
                "state": params[5],
                "routed_to": params[6],
            })
            self._last = (chosen_id,)
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.staged.append({
                "tenant_id": params[0],
                "card_id": params[1],
                "literal": params[2],
                "payload": json.loads(params[3]),
            })

    def fetchone(self):
        return self._last

    def fetchall(self):
        return list(self._all)


class _FakeConn:
    def __init__(self, *, can_engage: bool, held_now: bool,
                 overlay: str | None = None):
        self.cur = _FakeCursor(
            self, can_engage=can_engage, held_now=held_now, overlay=overlay,
        )

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class RepeatAlarm678ReconciliationTest(unittest.TestCase):
    def test_678_mark_is_removed_and_reconciled_witness_has_no_expected_failure(self):
        path = REPO / "packages/spine/tests/test_repeat_alarm_holds_attack.py"
        source = path.read_text(encoding="utf-8")
        rel = "packages/spine/tests/test_repeat_alarm_holds_attack.py"
        marks = expected_failures.read_marks(source, rel)

        target_id = (
            "packages.spine.tests.test_repeat_alarm_holds_attack."
            "RepeatAlarmHoldsAttack."
            "test_OPEN_her_new_alarm_after_her_hold_was_released_holds_her_again"
        )
        self.assertNotIn(target_id, marks,
                         "#678 expected-failure mark is still present")
        self.assertTrue(
            all("#678" not in mark.condition for mark in marks.values()),
            f"#678 still referenced in standing marks: {marks}")
        self.assertEqual(
            list(marks),
            [],
            "no standing marks should remain in test_repeat_alarm_holds_attack.py "
            "(both #678 and #690 are lifted)")

        tree = ast.parse(source, filename=rel)
        cls = next(n for n in tree.body
                   if isinstance(n, ast.ClassDef)
                   and n.name == "RepeatAlarmHoldsAttack")
        method = next(
            n for n in cls.body
            if isinstance(n, ast.FunctionDef)
            and n.name == "test_OPEN_her_new_alarm_after_her_hold_was_released_holds_her_again")
        self.assertEqual(method.decorator_list, [],
                         "reconciled #678 witness must not carry expectedFailure")

    def test_open_appeal_births_new_emergency_card_on_released_hold_without_mutating_card(self):
        conn = _FakeConn(can_engage=False, held_now=False)
        born_calls = []

        def fake_born(c, tenant_id, **kwargs):
            born_calls.append((tenant_id, kwargs))
            return {"card_id": BORN_CARD, "report_id": BORN_REPORT}

        with (mock.patch.object(damper, "record_content_key", return_value=1),
              mock.patch.object(appeal, "_born_emergency", side_effect=fake_born),
              mock.patch.object(appeal, "start_appeal_clock") as start_clock):
            out = appeal.open_appeal(
                conn, tenant_id=TENANT, by=None,
                words="There is a fire in the fictional east annex.",
                report_id=ORIG_REPORT, provenance=FIXED_PROVENANCE)

        self.assertEqual(conn.cur.card_updates, [],
                         "released card must not be mutated in place under DD-009")
        # P2-4 / P1-1: released (`handoff_confirmed`) card missed `overlay = 'none'
        # FOR NO KEY UPDATE` and took `FOR SHARE` on `spine.cards` strictly BEFORE
        # `spine.reports FOR SHARE` (serializing against `confirm_handoff`).
        card_share_i = next(
            i for i, q in enumerate(conn.cur.executed)
            if "FROM spine.cards" in q and "FOR SHARE" in q
        )
        rep_share_i = next(
            i for i, q in enumerate(conn.cur.executed)
            if "FROM spine.reports" in q and "FOR SHARE" in q
        )
        self.assertLess(card_share_i, rep_share_i, conn.cur.executed)
        self.assertEqual(len(born_calls), 1,
                         "new alarm on released card must call _born_emergency once")
        self.assertEqual(born_calls[0][0], TENANT)
        self.assertEqual(born_calls[0][1]["report_id"], ORIG_REPORT)
        self.assertEqual(born_calls[0][1]["appeal_id"], out["appeal_id"])
        self.assertEqual(out["card_id"], ORIG_CARD)
        self.assertEqual(out["emergency"],
                         {"card_id": BORN_CARD, "report_id": BORN_REPORT})
        self.assertEqual(out["held_by"], ONCALL_SEAT)
        self.assertFalse(out["collapsed"])
        start_clock.assert_called_once()

        [inserted] = conn.cur.appeals_inserted
        self.assertEqual(inserted["concerns"]["emergency"],
                         {"card_id": BORN_CARD, "report_id": BORN_REPORT})
        opened = [s for s in conn.cur.staged if s["literal"] == "appeal.opened"]
        self.assertEqual(len(opened), 1)
        self.assertEqual(opened[0]["card_id"], ORIG_CARD)
        self.assertIs(opened[0]["payload"]["tripwire"]["hit"], True)
        self.assertEqual(opened[0]["payload"]["emergency"],
                         {"card_id": BORN_CARD, "report_id": BORN_REPORT})

    def test_open_appeal_engages_unheld_open_card_in_place_and_skips_born_on_live_hold(self):
        # Unheld open card (`none`): engages in place, births no second card.
        open_conn = _FakeConn(can_engage=True, held_now=False)
        with (mock.patch.object(damper, "record_content_key", return_value=1),
              mock.patch.object(appeal, "_born_emergency") as born_open,
              mock.patch.object(appeal, "start_appeal_clock")):
            out_open = appeal.open_appeal(
                open_conn, tenant_id=TENANT, by=None,
                words="There is smoke in the fictional north wing.",
                report_id=ORIG_REPORT, provenance=FIXED_PROVENANCE)
        born_open.assert_not_called()
        self.assertEqual(len(open_conn.cur.card_updates), 1)
        self.assertIsNone(out_open["emergency"])

        # Live hold (`engaged`/`contact_attempted`): births no second card, and
        # any overlay UPDATE is guarded by `_CAN_ENGAGE` (`overlay = 'none'`),
        # so it is a 0-row CAS no-op on a live hold.
        live_conn = _FakeConn(can_engage=False, held_now=True)
        with (mock.patch.object(damper, "record_content_key", return_value=1),
              mock.patch.object(appeal, "_born_emergency") as born_live,
              mock.patch.object(appeal, "start_appeal_clock")):
            out_live = appeal.open_appeal(
                live_conn, tenant_id=TENANT, by=None,
                words="There is smoke in the fictional south wing.",
                report_id=ORIG_REPORT, provenance=FIXED_PROVENANCE)
        born_live.assert_not_called()
        self.assertEqual(len(live_conn.cur.card_updates), 1)
        self.assertIn(appeal._CAN_ENGAGE, live_conn.cur.card_updates[0][0])
        self.assertIsNone(out_live["emergency"])
        live_card_share_i = next(
            i for i, q in enumerate(live_conn.cur.executed)
            if "FROM spine.cards" in q and "FOR SHARE" in q
        )
        live_rep_share_i = next(
            i for i, q in enumerate(live_conn.cur.executed)
            if "FROM spine.reports" in q and "FOR SHARE" in q
        )
        self.assertLess(live_card_share_i, live_rep_share_i, live_conn.cur.executed)

    def test_overlay_predicates_and_0127_single_card_uniqueness_align(self):
        self.assertIn("overlay = 'none'", appeal._CAN_ENGAGE)
        for terminal in TERMINALS:
            self.assertIn(f"'{terminal.value}'", appeal._CAN_ENGAGE)
        self.assertNotIn(Overlay.HANDOFF_CONFIRMED.value, appeal._CAN_ENGAGE)
        for live in OVERLAY_LIVE:
            self.assertIn(f"'{live.value}'", appeal._HELD_NOW)
        self.assertNotIn(Overlay.HANDOFF_CONFIRMED.value, appeal._HELD_NOW)

        # Statespec keeps overlay_reengage intact for model verification.
        self.assertIn("overlay_reengage", {a.name for a in actions()})

        # 0127 preserves single-card uniqueness on spine.emergency_handoffs,
        # and every handoff discovery pass respects it.
        m0127 = (REPO / "db/migrations/0127_governed_emergency_handoff.sql"
                 ).read_text(encoding="utf-8")
        self.assertIn("UNIQUE(tenant_id,card_id)", m0127)
        for sql in (handoff._UNDISCOVERED, handoff._SMS_ONLY_ENGAGED,
                    handoff._UNRENDERED_ENGAGED, handoff._APPEAL_ENGAGED):
            self.assertIn("NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs",
                          sql)
        self.assertIn("ON CONFLICT (tenant_id,card_id) DO NOTHING",
                      inspect.getsource(handoff._discover))


if __name__ == "__main__":
    unittest.main()
