"""The attack on #669 (pull request #683, head `f61f510f`), round one.

Finding 1 (`#690`) remains an OPEN documented expected failure; Finding 2
(`#678`) was reconciled under Founder Ruling F1 (7 Dec 2026) with landed
DD-009 (`#1063`, `_born_emergency`) and `0127` single-card uniqueness on
`spine.emergency_handoffs`, and now stands as an active end-to-end repeat-alarm
re-escalation witness. Entries are public: `POST /api/reports` with her receipt
and without one, `POST /api/reports/{id}/deflection-rendered`, the console's
roster, attempt, and confirmation routes as the signed-in fictional seat, and
the product's own worker beat. States are held by rows, by a lock held open, or
by an injected wait, never by the machine's speed. Fictional campus and
identities only.
"""
import os
import pathlib
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402


def _waiting(conn):
    """The sessions of this database waiting on a lock, other than `conn`."""
    return conn.execute(
        "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
        "'Lock' AND pid <> pg_backend_pid() AND datname = "
        "current_database()").fetchone()[0]


def _wait_or_done(conn, n, thread):
    """Until `n` sessions wait on a lock, or `thread` has finished. True when
    the waits were observed. Bounded: a failure, never a sleep that passes."""
    deadline = time.monotonic() + made.BOUND
    while time.monotonic() < deadline:
        if _waiting(conn) >= n:
            return True
        if not thread.is_alive():
            return False
        time.sleep(0.05)
    raise AssertionError("fixture: neither the lock waits nor the end came")


class RepeatAlarmHoldsAttack(unittest.TestCase):
    """One class database (`start_db`); the maker's helpers, borrowed by
    name so none of the maker's tests runs twice."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = made._client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (db_util.TENANT, made.ONCALL))

    def setUp(self):
        self.client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _opened_on = made.RepeatAlarmHolds._opened_on
    _report = made.RepeatAlarmHolds._report
    _contest = made.RepeatAlarmHolds._contest
    _burst_live = made.RepeatAlarmHolds._burst_live
    _sign_in = made.RepeatAlarmHolds._sign_in
    _seat = made.RepeatAlarmHolds._seat
    _age = made.RepeatAlarmHolds._age
    _release = made.RepeatAlarmHolds._release

    def _held(self):
        """Her report, and her first alarm, which holds her card."""
        report, tag = self._report()
        alarm = made._alarm(tag)
        first = self._contest(report["receipt"], alarm)
        self.assertEqual(self._card(report["card_id"])[0], "engaged",
                         "fixture: her first alarm did not hold her card")
        return report, alarm, first["appeal_id"]

    # ── finding 1: her alarm on a held card waits behind its row lock ────
    @unittest.expectedFailure
    def test_OPEN_her_alarm_on_a_held_card_and_the_campus_door_never_wait_on_its_row_lock(self):
        """OPEN (attack on #683, round one). Her card is already held by her
        first alarm. The handoff sweep works exactly such cards: each pass
        takes the card's row FOR UPDATE (`triage/handoff.py::_rows`) and
        the dispatch pass holds it across the provider call ("the locks
        stayed held throughout", `fake.accept`). Here a second session holds
        that lock open by construction. She sends her alarm again (the
        burst live); then another member files an emergency report at the
        web door. On main her repeat folds without touching the card row,
        and neither door waits. With the change, every anchored alarm reads
        `_CAN_ENGAGE` FOR NO KEY UPDATE (`appeal.py`, `open_appeal`), with
        no lock timeout, while it holds the campus's `appeal` lock and, from
        `submit_appeal`, the campus's `member_web` lock: her 911 reply waits
        for the holder, and so does every web report and every appeal on
        the campus. On a held card that read decides nothing: no product
        write returns an overlay to `none`, so `_CAN_ENGAGE` stays false.
        (Main already waits the same way for an alarm that opens its own
        appeal on a held card: its insert's foreign-key check takes a key
        share on her card row, which the sweep's FOR UPDATE blocks. Measured
        with the product's own beat paused inside `fake.accept`, on main and
        on the change alike. This change brings the fold into that wait.)
        OPEN, not blocking: with the in-process fake every holder of a card
        row is short; the wait grows with a provider call that is slow (a
        provider not wired, or the fake on a stalled disk, which its own
        module says no budget preempts) or any transaction on her card that
        stays open.
        EXPECTED_FAILURE: #690, an anchored alarm takes her card's row lock only where `_CAN_ENGAGE` can still change (overlay `none`), or bounds that wait, so a holder of a held card's row never stalls her 911 reply or the campus's web door
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        report, alarm, first = self._held()
        other, other_tag = self._report()
        self._burst_live(report["report_id"], alarm)
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
        hers, theirs = made._client(), made._client()
        self.addCleanup(hers.close)
        self.addCleanup(theirs.close)
        with holder.transaction():
            # the sweep's own lock on her card (`handoff._rows`)
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE",
                           (db_util.TENANT, report["card_id"]))
            th, bh = made._run(
                lambda: self._contest(report["receipt"], alarm, hers))
            her_waited = _wait_or_done(self.conn, 1, th)
            to, bo = made._run(lambda: theirs.post("/api/reports", json={
                "reporter_ref": f"other-{other_tag}@example.edu",
                "content_text": f"There is smoke in the fictional {other_tag} lab."}))
            their_waited = _wait_or_done(self.conn, 2, to)
            held_back = (th.is_alive(), to.is_alive())
            # each stays stuck for as long as the holder holds; release it
        again, filed = made._result(self, th, bh), made._result(self, to, bo)
        self.assertEqual((again["appeal_id"], again["emergency_redirect"]),
                         (first, True), "fixture: her repeat did not fold")
        self.assertEqual((filed.status_code, filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         (200, "admitted", True), filed.text)
        self.assertEqual(
            (her_waited, their_waited, held_back),
            (False, False, (False, False)),
            "her 911 reply, and another member's emergency report at the "
            "web door, waited on a lock behind the session holding her "
            "already-held card's row")

    # ── finding 2: a new alarm after a released hold re-escalates to a human ──
    def test_OPEN_her_new_alarm_after_her_hold_was_released_holds_her_again(self):
        """Reconciled under Founder Ruling F1 (7 Dec 2026) with landed DD-009
        (`#1063`, `_born_emergency`) and `0127` single-card uniqueness on
        `spine.emergency_handoffs`.

        Originally filed as OPEN (`#678`, attack on `#683`, round one, 22 Nov
        2026) before DD-009 existed, when a new alarm on a released card
        (`handoff_confirmed`) told her 911 and did nothing else. Under DD-009
        and `0127` (`UNIQUE(tenant_id, card_id)`), her released card stays at
        `("handoff_confirmed", "received")` with its confirmed episode intact,
        and her new alarm instead births a new `engaged` emergency card linked
        both ways to her appeal, returns `emergency_report` for render
        confirmation, and is swept to a distinct `emergency_handoffs` episode
        and paged to the named on-call human. This witness is strictly stronger
        than the pre-DD-009 check and still fails on the pre-DD-009 base
        (`d1009ca9`), where no emergency card was born, swept, or paged.
        """
        from packages.spine import page_delivery, worker
        from packages.spine.tests import test_page_delivery as pd
        from packages.spine.tests.local_tsa import _generate_local_tsa

        tsa = tempfile.mkdtemp(prefix="libration-repeat-678-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})

        self._sign_in()
        roster = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": made.ONCALL,
            "primary_endpoint": made.EP_ONCALL,
        })
        self.client.cookies.clear()
        self.assertEqual(roster.status_code, 200, roster.text)

        wires = []

        def beat():
            [(now,)] = self._rows("SELECT clock_timestamp()")
            wire = pd.FakeWire()
            wires.append(wire)
            out = worker.beat(
                self.conn, tenant_id=db_util.TENANT, adapter=wire,
                sign=sign, now=now, claimant="fictional-repeat-678")
            self.assertEqual(out["errors"], {}, out)
            return out

        report, alarm, first = self._held()
        self._age(report["card_id"])
        beat()
        [(orig_episode, orig_phase)] = self._rows(
            "SELECT episode_id::text, phase FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND card_id = %s",
            db_util.TENANT, report["card_id"])
        self.assertEqual(orig_phase, "manual_required",
                         "fixture: first hold was not swept before release")

        self._release(report["card_id"])
        [(orig_phase_after,)] = self._rows(
            "SELECT phase FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND episode_id = %s",
            db_util.TENANT, orig_episode)
        self.assertEqual(orig_phase_after, "human_confirmed",
                         "fixture: release did not confirm original episode")

        before = self._opened_on(report["card_id"])
        again = self._contest(report["receipt"],
                              "There is a fire in the fictional east annex.")
        self.assertTrue(again["emergency_redirect"])
        self.assertEqual(self._opened_on(report["card_id"]), before + 1,
                         "fixture: her new alarm sealed no act of its own")

        # 1. Her new alarm sealed its own true-hit act linked to a born card.
        [(opened_payload,)] = self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'appeal.opened' "
            "AND payload->>'appeal_id' = %s",
            db_util.TENANT, report["card_id"], again["appeal_id"])
        self.assertEqual(
            opened_payload["tripwire"],
            {"version": made.TRIPWIRE_VERSION, "hit": True},
            "her new alarm did not seal a true tripwire verdict")
        born_ref = opened_payload.get("emergency")
        self.assertIsInstance(
            born_ref, dict,
            "her new alarm after a released hold birthed no emergency card: "
            "told 911, no sweep, no page")
        born_card = born_ref["card_id"]
        born_report = born_ref["report_id"]
        self.assertNotEqual(
            born_card, report["card_id"],
            "the born emergency reused her released card instead of honoring "
            "0127 single-card uniqueness")

        # 2. Her original released card and its confirmed episode stay intact.
        self.assertEqual(
            self._card(report["card_id"]), ("handoff_confirmed", "received"),
            "her released card was rewritten instead of honoring DD-009 and "
            "0127 single-card uniqueness")

        # 3. JSON reply exposes emergency_report and born card starts engaged.
        pair = again.get("emergency_report")
        self.assertIsInstance(
            pair, dict,
            "the JSON reply named no born emergency_report for her page to "
            "confirm")
        self.assertEqual(pair["report_id"], born_report)
        self.assertIsInstance(pair["render_token"], str)
        self.assertEqual(
            self._card(born_card), ("engaged", "received"),
            "her new alarm's born emergency card was not held engaged")

        # 4. Render confirmation + worker beats open a distinct episode and
        #    page the named on-call human (Floor 4).
        confirmed = self.client.post(
            f"/api/reports/{pair['report_id']}/deflection-rendered",
            json={"render_token": pair["render_token"]})
        self.assertEqual(
            (confirmed.status_code, confirmed.json()),
            (200, {"sealed": True, "already_sealed": False}),
            confirmed.text)
        self.assertEqual(
            self._card(born_card), ("contact_attempted", "received"),
            "confirming the born emergency's deflection did not move it to "
            "contact_attempted")

        beat()
        beat()
        [(born_episode, born_phase, born_page)] = self._rows(
            "SELECT episode_id::text, phase, page_id::text "
            "FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s AND card_id = %s",
            db_util.TENANT, born_card)
        self.assertNotEqual(
            born_episode, orig_episode,
            "her repeat alarm did not open a distinct handoff episode")
        self.assertEqual(born_phase, "manual_required")
        self.assertIsNotNone(
            born_page,
            "the handoff sweep did not page the named on-call human for her "
            "repeat alarm")

        [(page_kind, page_contact)] = self._rows(
            "SELECT subject_kind, contact_ref FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s",
            db_util.TENANT, born_page)
        self.assertEqual((page_kind, page_contact),
                         ("emergency_handoff", made.ONCALL))
        expected_body = page_delivery.PAGE_BODY.format(page_id=born_page)
        sent = [(ep, body) for wire in wires
                for ep, body, _ in wire.sent if body == expected_body]
        self.assertEqual(
            sent, [(made.EP_ONCALL, expected_body)],
            "the on-call's pager did not receive one page for her repeat alarm")

        # Confirm original card still has only its one confirmed episode.
        self.assertEqual(
            self._rows(
                "SELECT episode_id::text, phase FROM spine.emergency_handoffs "
                "WHERE tenant_id = %s AND card_id = %s",
                db_util.TENANT, report["card_id"]),
            [(orig_episode, "human_confirmed")])


if __name__ == "__main__":
    unittest.main()
