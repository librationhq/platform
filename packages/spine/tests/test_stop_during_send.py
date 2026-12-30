"""A STOP OR A REVOCATION THAT ARRIVES WHILE A NOTICE IS BEING SENT IS HONOURED for everyone not yet handed to
the wire. Driven through `resume_send` and `release_deferred` on an in-memory campus, so no database is needed;
`test_stop_during_send_pg.py` drives the same acts through their real writers.

Fictional data only (`555-01xx`).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402
from packages.spine.notify.send import release_deferred, resume_send  # noqa: E402
from packages.spine.tests.test_notify_send_2299_synthetic_toctou import (  # noqa: E402
    CARD, FIXED_NOW, NOTICE, T, TOKEN_1, _FictionalTwoPhaseAdapter, _SendLockStore)


def _ref(i):
    return f"00000000-0000-4000-8000-0000000a{i:04d}"


def _delivery(i):
    return f"00000000-0000-4000-8000-0000000b{i:04d}"


def _phone(i):
    return "+1201" + f"55501{i:02d}"


class _Campus(_SendLockStore):
    """`people` recipients of one notice, each named by one signed reference (the last one's is a declaration, the
    others' are memberships) and queued on SMS. STOPs, revocations and the freeze are read at the statement that
    asks, as READ COMMITTED reads them."""

    def __init__(self, people, *, urgency="routine", harm_correction=False):
        self.people = [f"m-{i:02d}" for i in range(people)]
        super().__init__(deliveries=[
            {"delivery_id": _delivery(i), "notice_id": NOTICE, "recipient_ref": m, "channel": "sms",
             "endpoint": _phone(i), "page_token": TOKEN_1, "state": "queued", "due_since": FIXED_NOW}
            for i, m in enumerate(self.people)])
        self.named_by = {_ref(i): m for i, m in enumerate(self.people)}
        self.traces = [{"reason_refs": [r]} for r in self.named_by]
        self.contacts = [(m, "sms", _phone(i), False) for i, m in enumerate(self.people)]
        self.notice_class = (urgency, False, harm_correction)
        self.declared = {_ref(people - 1)}
        self.stopped, self.revoked, self.frozen = set(), set(), False
        self.before = lambda sql, locks: None
        self.seals, self.asked, self.rows_read = [], [], 0

    def _row(self, args):
        return self.deliveries[str(args["d"])]

    def _named(self, sql, refs):
        """`(person, reference)`, from the tables that `sql` names."""
        gone = self.revoked if "revoked_at IS NULL" in sql else set()
        return [(self.named_by[r], r) for r in refs
                if r not in gone and (r not in self.declared or "FROM spine.declared_dependencies" in sql)]

    def execute(self, sql, args=()):
        """`before(sql, locks)` runs first; `locks` is the person whose row this statement locks, or None."""
        self.asked.append(sql)
        locking = sql.startswith("SELECT 1 FROM spine.delivery_projections") and "FOR NO KEY UPDATE" in sql
        self.before(sql, self._row(args)["recipient_ref"] if locking else None)
        if sql.startswith("SELECT DISTINCT member_ref FROM spine.memberships"):
            self.rows = [(m,) for m in sorted({m for m, _ in self._named(sql, args[1])})]
        elif sql.startswith("SELECT member_ref, membership_id::text FROM spine.memberships"):
            self.rows = self._named(sql, args[1])
        elif sql.startswith("SELECT channel, endpoint FROM spine.channel_suppressions"):
            self.rows = [("sms", e) for e in sorted(self.stopped & set(args[2]))]
        elif locking:
            free = self._row(args)["state"] == args["expect"] and not self.frozen
            self.rows = [(1,)] if free else []
        elif sql.startswith("UPDATE spine.delivery_projections SET state = 'endpoint_suppressed'"):
            row = self.deliveries[args[3]]
            self.rowcount = int(row["state"] == "queued")
            if self.rowcount:
                row.update(state="endpoint_suppressed", detail=args[0], updated_at=args[1])
        elif (sql.startswith("UPDATE spine.delivery_projections SET state = %(to)s")
              and args["to"] == "sending" and self.frozen):
            self.rowcount = 0
        elif sql.startswith("SELECT state FROM spine.delivery_projections"):
            self.rows = [(self.deliveries[args[1]]["state"],)]
        else:
            super().execute(sql, args)
            if sql.startswith("SELECT a.artifact, a.rendering_hash, n.urgency"):
                (artifact, sealed, _u, _s, _h, *own), = self.rows
                self.rows = [(artifact, sealed, *self.notice_class, *own)]
            elif sql.startswith("INSERT INTO spine.event_staging"):
                self.seals.append((args[2], json.loads(args[3])))
        self.rows_read += len(self.rows)

    def withheld_seals(self):
        return [p for literal, p in self.seals if literal == "delivery.endpoint_suppressed"]


class _Wire(_FictionalTwoPhaseAdapter):
    """Counts how often each opened send is closed."""

    fictional_only = False

    def open_send(self, **kwargs):
        handle = super().open_send(**kwargs)
        handle.closes = 0

        def close():
            handle.closes += 1
        handle.close = close
        return handle


def _resume(campus, wire):
    with patch.object(send_mod, "verify_hold_epoch"):
        return resume_send(campus, tenant_id=T, notice_id=NOTICE, adapter=wire, send_clock=FIXED_NOW)


class StopDuringSend(unittest.TestCase):

    def _during_first_send(self, campus, act):
        """`act()` commits while the first recipient's message is at the wire."""
        return _Wire(on_send=lambda endpoint, _ref: act() if endpoint == _phone(0) else None)

    def _assert_only_the_last_is_withheld(self, campus, wire, out, why):
        self.assertEqual([e for e, _ in wire.sent], [_phone(0), _phone(1)],
                         "a person whose STOP, revocation or withdrawal was already recorded was sent the message")
        row = campus.deliveries[_delivery(2)]
        self.assertEqual((row["state"], row["detail"]), ("endpoint_suppressed", why))
        self.assertEqual((out["accepted"], out["withheld"]), (2, 1))
        self.assertEqual([(p["member_ref"], p["why"]) for p in campus.withheld_seals()], [("m-02", why)])
        self.assertEqual([h.closes for h in wire.handles][2:], [1], "the opened wire was not closed exactly once")

    def test_a_STOP_while_an_earlier_recipient_is_being_sent_withholds_hers(self):
        campus = _Campus(3)
        wire = self._during_first_send(campus, lambda: campus.stopped.add(_phone(2)))
        self._assert_only_the_last_is_withheld(campus, wire, _resume(campus, wire), "opted_out")

    def test_the_morning_release_honours_it_too(self):
        campus = _Campus(3)
        wire = self._during_first_send(campus, lambda: campus.stopped.add(_phone(2)))
        with patch.object(send_mod, "verify_hold_epoch"):
            out, = release_deferred(campus, tenant_id=T, adapter=wire, send_clock=FIXED_NOW)
        self._assert_only_the_last_is_withheld(campus, wire, out, "opted_out")

    def test_a_STOP_while_her_own_wire_OPENS_withholds_hers(self):
        campus = _Campus(3)
        wire = _Wire(on_open=lambda endpoint, _ref: campus.stopped.add(endpoint) if endpoint == _phone(2) else None)
        self._assert_only_the_last_is_withheld(campus, wire, _resume(campus, wire), "opted_out")

    def test_a_STOP_while_the_move_WAITS_FOR_ITS_LOCKS_withholds_hers(self):
        campus = _Campus(3)
        campus.before = lambda _sql, locks: campus.stopped.add(_phone(2)) if locks == "m-02" else None
        wire = _Wire()
        self._assert_only_the_last_is_withheld(campus, wire, _resume(campus, wire), "opted_out")

    def test_a_REVOCATION_during_the_send_withholds_hers_even_on_an_URGENT_notice(self):
        for urgency in ("routine", "urgent"):
            with self.subTest(urgency=urgency):
                campus = _Campus(3, urgency=urgency)
                wire = self._during_first_send(campus, lambda: campus.revoked.add(_ref(2)))
                self._assert_only_the_last_is_withheld(campus, wire, _resume(campus, wire), "declaration_revoked")

    def test_ONE_of_her_two_declarations_revoked_still_reaches_her_and_BOTH_do_not(self):
        for revoked in ({_ref(2)}, {_ref(90)}, {_ref(2), _ref(90)}):
            with self.subTest(revoked=sorted(revoked)):
                campus = _Campus(3, urgency="urgent")
                campus.named_by[_ref(90)] = "m-02"
                campus.declared.add(_ref(90))
                campus.traces.append({"reason_refs": [_ref(90)]})
                wire = self._during_first_send(campus, lambda: campus.revoked.update(revoked))
                out = _resume(campus, wire)
                if len(revoked) == 2:
                    self._assert_only_the_last_is_withheld(campus, wire, out, "declaration_revoked")
                else:
                    self.assertEqual([e for e, _ in wire.sent], [_phone(0), _phone(1), _phone(2)])

    def test_a_contact_the_roster_WITHDRAWS_during_the_send_withholds_hers_even_on_an_URGENT_notice(self):
        """Ruling 7 of 2026-09-02: the roster's word wins at the drive."""
        campus = _Campus(3, urgency="urgent")
        wire = self._during_first_send(campus, campus.contacts.pop)
        self._assert_only_the_last_is_withheld(campus, wire, _resume(campus, wire), "no_endpoint")

    def test_an_EMERGENCY_still_reaches_a_number_that_says_STOP(self):
        """The control: the class decides for the row exactly as it does for the list (Q-38)."""
        campus = _Campus(3, urgency="urgent")
        wire = self._during_first_send(campus, lambda: campus.stopped.add(_phone(2)))
        out = _resume(campus, wire)
        self.assertEqual([e for e, _ in wire.sent], [_phone(0), _phone(1), _phone(2)])
        self.assertEqual((out["accepted"], out["withheld"]), (3, 0))

    def test_an_urgent_CONFESSION_does_not(self):
        """R1 (2026-08-12): a harm correction never goes through a STOP."""
        campus = _Campus(3, urgency="urgent", harm_correction=True)
        wire = self._during_first_send(campus, lambda: campus.stopped.add(_phone(2)))
        self._assert_only_the_last_is_withheld(campus, wire, _resume(campus, wire), "opted_out")

    def test_a_row_withheld_LATE_ends_exactly_as_one_withheld_EARLY(self):
        early, late = _Campus(3), _Campus(3)
        early.stopped.add(_phone(2))
        wire = self._during_first_send(late, lambda: late.stopped.add(_phone(2)))
        self.assertEqual(_resume(early, _Wire()), _resume(late, wire))
        self.assertEqual(early.deliveries[_delivery(2)], late.deliveries[_delivery(2)])
        self.assertEqual(early.withheld_seals(), late.withheld_seals())
        self.assertEqual(len(late.withheld_seals()), 1)

    def test_an_act_already_recorded_ends_her_row_when_NO_WIRE_can_be_opened(self):
        """Why the list is still asked before the first row: no row of this pass reaches its move."""
        campus = _Campus(3)
        campus.stopped.add(_phone(1))
        campus.revoked.add(_ref(2))

        def down(*_):
            raise SendNotAttempted("not attempted: loopback unreachable")
        out = _resume(campus, _Wire(on_open=down))
        self.assertEqual((out["not_attempted"], out["withheld"]), (1, 2))
        self.assertEqual([(d["state"], d.get("detail")) for d in campus.deliveries.values()][1:],
                         [("endpoint_suppressed", "opted_out"), ("endpoint_suppressed", "declaration_revoked")])

    def test_a_FREEZE_wins_over_her_STOP_and_the_wire_is_closed_once(self):
        """What refuses the move still refuses it: a frozen row is not stamped with an answer, it stays queued."""
        campus = _Campus(1)

        def freeze_and_stop(endpoint, _ref):
            campus.frozen = True
            campus.stopped.add(endpoint)
        wire = _Wire(on_open=freeze_and_stop)
        with self.assertRaises(EpochStale):
            _resume(campus, wire)
        self.assertEqual(campus.deliveries[_delivery(0)]["state"], "queued")
        self.assertEqual((wire.sent, campus.withheld_seals(), [h.closes for h in wire.handles]), ([], [], [1]))

    def test_a_freeze_LIFTED_between_the_lock_and_the_update_moves_nobody_unasked(self):
        """The two statements see two snapshots: a row the lock did not find was not asked, so it stays queued."""
        campus = _Campus(2)

        def frozen_for_her_lock_only(_sql, locks):
            campus.frozen = locks == "m-01"
        campus.before = frozen_for_her_lock_only
        wire = _Wire(on_open=lambda endpoint, _ref: campus.stopped.add(endpoint) if endpoint == _phone(1) else None)
        with contextlib.suppress(EpochStale):
            _resume(campus, wire)
        self.assertEqual([e for e, _ in wire.sent], [_phone(0)], "a person who said STOP was sent the message, unasked")
        self.assertEqual(campus.deliveries[_delivery(1)]["state"], "queued")
        self.assertEqual([h.closes for h in wire.handles][1:], [1])

    def test_a_question_that_FAILS_sends_nothing_and_loses_nobody(self):
        """No answer is not a yes: her row stays queued, and the next pass sends to her and to those behind her."""
        for urgency in ("routine", "urgent"):
            with self.subTest(urgency=urgency):
                campus, wire, hers = _Campus(3, urgency=urgency), _Wire(), []

                def cut_off(sql, locks):
                    if locks == "m-01":
                        hers.append(sql)
                    if hers and sql.startswith("SELECT member_ref, channel, endpoint, opted_out"):
                        raise RuntimeError("canceling statement due to statement timeout")
                usual, campus.before = campus.before, cut_off
                with self.assertRaises(RuntimeError):
                    _resume(campus, wire)
                self.assertEqual([d["state"] for d in campus.deliveries.values()], ["dispatched", "queued", "queued"])
                self.assertEqual(([e for e, _ in wire.sent], [h.closes for h in wire.handles][1:]), ([_phone(0)], [1]))
                campus.before, later = usual, _Wire()
                out = _resume(campus, later)
                self.assertEqual([e for e, _ in later.sent], [_phone(1), _phone(2)])
                self.assertEqual((out["accepted"], out["withheld"]), (2, 0))

    def test_asking_costs_the_same_for_each_message_whatever_the_list(self):
        """Statements and rows read per message do not grow with the number of recipients."""
        def per_message(people):
            campus, marks = _Campus(people), []
            wire = _Wire(on_send=lambda *_: marks.append((len(campus.asked), campus.rows_read)))
            _resume(campus, wire)
            return {(b[0] - a[0], b[1] - a[1]) for a, b in zip(marks, marks[1:])}
        few, many = per_message(5), per_message(50)
        self.assertEqual(len(few), 1, few)
        self.assertEqual(few, many)


if __name__ == "__main__":
    unittest.main()
