"""The sweep for people a notice never reached is not sent everybody who was
reached, and misses nobody by it.

`derive_unreached` used to be sent every delivery ever made, one row for each
person of each notice, and dropped all who have the notice. Now the server
leaves them out. ONE PERSON MISSED IS WORSE THAN EVERYTHING THAT SAVES, so what
is held here is first of all who must still come:

  * whoever is not at the bar on THIS notice, whatever she has on another and
    whatever her other channel says (`WhoIsStillSent`);
  * who falls below the bar later, on a notice long over (same class);
  * who is at the bar but carries a suppression word nobody ruled: her dispatch
    can end and her carrier's "failed" land between the sweep's two reads, and
    that word must then refuse her notice (`BetweenTheTwoReads`);
  * the few whom a slip in the shorter question would drop without a sound: on a
    channel nobody ruled, missed by a confession, beyond the thousandth person,
    with a ruled word in other letters, on a notice of years ago, or followed up
    before on another notice (`WhoWouldBeDroppedInSilence`);
  * the whole answer is what the loop alone would have said, on made-up
    histories, with and without such changes in between (`TheSameAnswer`).

Then what it costs, in rows and pages of the plan, never in time (`WhatItCosts`).
Every campus is seeded directly, with fictional people only."""
import random
import re
import unittest
from unittest import mock

import psycopg

from packages.spine.notify import restore_reach as rr
from packages.spine.notify.restore_reach import (
    UnknownSuppressionReason, derive_unreached)
from packages.spine.tests import db_util
# the module, not its classes: a TestCase imported here would run here too
from packages.spine.tests import test_last_inch_sweeps_once_pg as inch

ASKED = "GROUP BY d.notice_id, d.recipient_ref"
ENDED = "n.state = 'dispatch_expired'"
UNRULED = "a word nobody ruled"
GOT = "gateway_accepted"


def _texted(name):
    """Her text was delivered, so her email was cancelled: she has it."""
    return [(name, "sms", GOT, 90, None),
            (name, "email", "endpoint_suppressed", None,
             "cancelled: sms delivered first")]


def _nodes(plan):
    yield plan
    for child in plan.get("Plans", ()):
        yield from _nodes(child)


class _Case(inch._Case):
    def listening(self, before_ended=None, **kw):
        """An app connection that keeps what the server sent for the sweep's
        first question; `before_ended` runs once, just before its second."""
        self.sent, self.question, waiting = [], None, [before_ended]
        case = self

        class Listening(psycopg.Cursor):
            def execute(self, query, params=None, **k):
                text = str(query)
                if ENDED in text and ASKED not in text and waiting[0]:
                    waiting.pop()(self.connection)
                    waiting.append(None)
                done = super().execute(query, params, **k)
                if ASKED in text:
                    case.question = (text, params)
                    case.sent.append([
                        (self.pgresult.get_value(i, 0).decode(),
                         self.pgresult.get_value(i, 1).decode())
                        for i in range(self.pgresult.ntuples)])
                return done
        return self.app(Listening, **kw)

    def derive(self, conn=None, notice=None, errors=None):
        return derive_unreached(conn or self.listening(),
                                tenant_id=self.campus.tenant,
                                notice_id=notice, errors=errors)

    def move(self, notice, name, channel, state, detail=None):
        """One lawful step of one delivery, as its own writer takes it."""
        done = self.owner.execute(
            "UPDATE spine.delivery_projections SET state = %s, "
            "detail = coalesce(%s, detail) WHERE tenant_id = %s "
            "AND notice_id = %s AND recipient_ref = %s AND channel = %s",
            (state, detail, self.campus.tenant, notice, name, channel))
        self.assertEqual(done.rowcount, 1)

    def end(self, notice, proven=()):
        """The clock ends a dispatch; its seal names who had it by then."""
        with self.owner.transaction():
            self.owner.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) SELECT n.tenant_id, n.card_id, "
                "'notice.expired', jsonb_build_object('notice_id', "
                "n.notice_id::text, 'to_state', 'dispatch_expired', "
                "'reached_at_end', (SELECT coalesce(jsonb_agg("
                "d.delivery_id::text), '[]') FROM spine.delivery_projections d "
                "WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                "AND d.state = %s AND d.recipient_ref = ANY(%s))) "
                "FROM spine.notices n WHERE n.tenant_id = %s "
                "AND n.notice_id = %s",
                (GOT, list(proven), self.campus.tenant, notice))
            self.owner.execute(
                "UPDATE spine.notices SET state = 'dispatch_expired' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (self.campus.tenant, notice))


class WhoIsStillSent(_Case):
    def test_a_quiet_sweep_is_sent_nobody_who_has_the_notice(self):
        sent = []
        for more in (4, 12):
            for i in range(more):
                names = [f"q{more}-{i}-{k}" for k in "abc"]
                self.campus.notice(
                    dict.fromkeys(names, False),
                    state=("notice_active", "notice_resolved")[i % 2],
                    rows=[row for n in names for row in _texted(n)])
            self.assertEqual(self.derive(), [])
            sent.append(self.sent)
        self.assertEqual(sent, [[[]], [[]]],
                         "the server sent people who have the notice")

    def test_one_person_is_judged_notice_by_notice_and_over_all_her_channels(self):
        c = self.campus
        has = c.notice({"ann": False}, rows=[
            ("ann", "sms", "failed", 90, "dlr:failed"),
            ("ann", "email", GOT, 90, None)])
        missed = c.notice({"ann": False}, rows=[
            ("ann", "sms", "failed", 90, "dlr:failed"),
            ("ann", "email", "failed", 90, "bounced")])
        moving = c.notice({"ann": False}, state="notice_active", rows=[
            ("ann", "sms", "failed", 1, "dlr:failed"),
            ("ann", "email", "queued", None, None)])
        waiting = c.notice({"ann": False}, state="notice_active", rows=[
            ("ann", "email", "queued", None, None)])
        self.assertEqual(
            [(r["notice_id"], r["member_ref"], r["reason"])
             for r in self.derive()], [(missed, "ann", "channel_failed")])
        # still being sent to: no task yet, and yet she is asked about
        self.assertEqual(self.sent, [sorted(
            [(missed, "ann"), (moving, "ann"), (waiting, "ann")])])
        self.assertNotIn(has, [n for n, _ in self.sent[0]])

    def test_who_falls_below_the_bar_after_the_end_is_asked_about(self):
        n = self.campus.notice({"ann": True, "ben": False}, rows=[
            *_texted("ann"), *_texted("ben")])
        self.assertEqual((self.derive(), self.sent), ([], [[]]))
        self.move(n, "ann", "sms", "failed", "dlr:failed")
        self.assertEqual(
            [(r["member_ref"], r["reason"], r["high_need"])
             for r in self.derive()], [("ann", "channel_failed", True)])
        self.assertEqual(self.sent, [[(n, "ann")]])

    def test_a_word_is_sent_exactly_when_the_loop_would_refuse_it(self):
        """The server and `_obligation_survives` know the same words."""
        words = [*rr._OBLIGATION_SURVIVES, *rr._OBLIGATION_ENDED,
                 "notice resolved: never sent",
                 "held for the night — notice expired: never sent — it is over",
                 "cancelled: sms delivered first", UNRULED, "", None,
                 "NO_ENDPOINT", " no_endpoint", "never sent", "delivered first"]
        want = []
        for i, word in enumerate(words):
            name = f"w{i:02d}"
            n = self.campus.notice({name: False}, rows=[
                (name, "sms", GOT, 90, None),
                (name, "email", "endpoint_suppressed", None, word)])
            try:
                rr._obligation_survives([word or ""], name)
            except UnknownSuppressionReason:
                want.append((n, name))
        self.assertEqual(len(want), 7)
        # the server looks for the marks with LIKE, the loop with `in`
        self.assertFalse(set("".join(rr._ENDING_MARKS)) & set("%_\\"))
        self.assertEqual(self.derive(), [])       # she has it, whatever the word
        self.assertEqual(self.sent, [sorted(want)])

    def test_the_question_itself_names_the_campus(self):
        """Asked on a connection that may see every campus, it is sent the
        people of its own: row security is the second lock, not the only one."""
        ours, rows = self.campus, [("ann", "sms", "failed", 90, "dlr:failed")]
        n = ours.notice({"ann": False}, rows=rows)
        other = inch._History(self.owner, "next-door")
        other.notice({"ann": False}, rows=rows)
        every = self.listening()
        every.execute("SET ROLE none")
        self.assertEqual(every.execute(
            "SELECT count(DISTINCT tenant_id) FROM spine.notices WHERE "
            "tenant_id = ANY(%s::uuid[])", ([ours.tenant, other.tenant],)
        ).fetchone(), (2,), "this connection was to see both")
        self.assertEqual([r["notice_id"] for r in self.derive(every)], [n])
        self.assertEqual(self.sent, [[(n, "ann")]])

    def test_a_named_notice_is_asked_as_before_and_the_sweep_asks_the_same(self):
        n = self.campus.notice({"ann": False}, rows=_texted("ann"))
        self.assertEqual(self.derive(notice=n), [])
        self.assertEqual(self.sent, [[(n, "ann")]])   # the loop drops her
        (named, _), scope = self.question, (
            "WHERE d.tenant_id = %(t)s "
            "  AND (%(n)s::uuid IS NULL OR d.notice_id = %(n)s::uuid) ")
        self.assertTrue(named.startswith("SELECT d.notice_id, "))
        self.assertTrue(named.endswith("ORDER BY d.notice_id, d.recipient_ref"))
        self.assertEqual(named.count(scope), 1)
        self.derive()
        self.assertEqual(
            self.question[0], rr._SWEEP_OPENS + named.replace(
                scope, "WHERE d.tenant_id = asked.tenant_id "
                "  AND (asked.notice_id IS NULL "
                "OR d.notice_id = asked.notice_id) ").replace(
                rr._RESEND_SEALED, rr._WAS_RESENT) + rr._SWEEP_CLOSES)

    def test_who_has_it_is_nobodys_question_whatever_her_other_channel(self):
        """The server leaves her out, so the loop must not find anything to
        say about her either: a channel nobody ruled refuses only a person
        whom the notice did not reach."""
        n = self.campus.notice({"ann": False}, rows=[
            ("ann", "sms", GOT, 90, None),
            ("ann", "voice", "failed", 90, None)])
        errors = []
        self.assertEqual(self.derive(errors=errors), [])
        self.assertEqual(self.sent, [[]])
        self.assertEqual(self.derive(notice=n, errors=errors), [])
        self.assertEqual((self.sent, errors), ([[(n, "ann")]], []))


class WhoWouldBeDroppedInSilence(_Case):
    def _sweep_says(self):
        return [(r["member_ref"], r["reason"], r["high_need"], r["refused"])
                for r in self.derive()]

    def test_a_channel_nobody_ruled_still_stops_the_sweep_aloud(self):
        self.campus.notice({"ann": False}, rows=[
            ("ann", "voice", "failed", 90, None)])
        with self.assertRaisesRegex(ValueError, "no ratified channel-timeout"):
            self.derive()

    def test_whom_a_confession_missed_is_sent(self):
        c = self.campus
        plain = c.notice({"ann": False}, rows=[])
        [(told,)] = self.owner.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry, harm_correction) SELECT "
            "tenant_id, card_id, audience_idx, 'notice_active', owner_ref, "
            "approval_id, expiry, true FROM spine.notices WHERE tenant_id = %s "
            "AND notice_id = %s RETURNING notice_id::text",
            (c.tenant, plain)).fetchall()
        c.delivery(told, "ann", "sms", "endpoint_suppressed", None,
                   "no_endpoint")
        c.delivery(told, "ann", "email", "dispatched", 1)
        self.assertEqual(self._sweep_says(),
                         [("ann", "endpoint_suppressed", False, None)])

    def test_twelve_hundred_missed_on_one_notice_all_come_with_their_need(self):
        c, names = self.campus, [f"m{i:04d}" for i in range(1200)]
        refs = dict(self.owner.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
            "relation, valid_from, source, as_of, mirrored_at) SELECT %s, n, "
            "'space-1', 'residence', now(), 'sis.housing', now(), now() "
            "FROM unnest(%s::text[]) n RETURNING member_ref, "
            "membership_id::text", (c.tenant, names)).fetchall())
        c.refs.update(refs)
        n = c.notice(dict.fromkeys(names, False), rows=[], traces=[
            {"reason_refs": [refs[m]], "high_need": i % 3 == 0}
            for i, m in enumerate(names)])
        self.owner.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state) SELECT %s, %s, m, "
            "'email', 'reader@example.edu', 'failed' FROM unnest(%s::text[]) m",
            (c.tenant, n, names))
        self.assertEqual(self._sweep_says(), [
            (m, "channel_failed", i % 3 == 0, None)
            for i, m in enumerate(names)])

    def test_a_mark_in_capitals_is_a_word_nobody_ruled(self):
        """The loop compares letter by letter, so the server must too."""
        want = []
        for word in ("notice resolved: Never Sent", "cancelled: SMS DELIVERED "
                     "FIRST", "Opted_Out"):
            name = f"w{len(want)}"
            n = self.campus.notice({name: False}, rows=[
                (name, "sms", "gateway_accepted", 90, None),
                (name, "email", "endpoint_suppressed", None, word)])
            with self.assertRaises(rr.UnknownSuppressionReason):
                rr._obligation_survives([word], name)
            want.append((n, name))
        self.assertEqual(self.derive(), [])
        self.assertEqual(self.sent, [sorted(want)])

    def _followed_up(self):
        """One pass of the worker: who is owed a follow-up, and whether it was
        opened just now."""
        return sorted((r["notice_id"], r["member_ref"], r["high_need"],
                       r["opened"]) for r in self.sweep())

    def test_a_notice_of_years_ago_is_still_asked_about(self):
        """No age ends the question: whom it missed then is still missed, and
        who falls below the bar only now gets her follow-up now."""
        c, long_ago = self.campus, "now() - interval '900 days'"
        n = c.notice({"ann": True, "ben": False}, rows=[])
        self.owner.execute(
            f"UPDATE spine.notices SET created_at = {long_ago}, "
            f"expiry = {long_ago} WHERE tenant_id = %s AND notice_id = %s",
            (c.tenant, n))
        for name, state in (("ann", "failed"), ("ben", GOT)):
            self.owner.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "accepted_at, created_at, updated_at) VALUES (%s, %s, %s, "
                f"'email', 'reader@example.edu', %s, {long_ago}, {long_ago}, "
                f"{long_ago})", (c.tenant, n, name, state))
        self.assertEqual(self._followed_up(), [(n, "ann", True, True)])
        self.move(n, "ben", "email", "failed", "dlr:failed")
        self.assertEqual(self._followed_up(), [
            (n, "ann", True, False), (n, "ben", False, True)])

    def test_a_closed_follow_up_says_nothing_of_another_notice(self):
        """Neither of one that had missed her too when it was closed, nor of
        the next one that misses her."""
        first, beside = [self.campus.notice({"ann": True}) for _ in range(2)]
        self.assertEqual(self._followed_up(), sorted(
            (n, "ann", True, True) for n in (first, beside)))
        self.resolve(first, "ann")
        self.assertEqual(self._followed_up(), [(beside, "ann", True, False)])
        self.resolve(beside, "ann")
        self.assertEqual(self._followed_up(), [])
        later = self.campus.notice({"ann": True})
        self.assertEqual(self._followed_up(), [(later, "ann", True, True)])


class BetweenTheTwoReads(_Case):
    """The rows and the notices the clock ended are two statements, so they
    see two moments (#921)."""

    def _dispatching(self, word):
        return self.campus.notice(
            {"ann": True, "ben": False}, state="dispatching", rows=[
                ("ann", "sms", GOT, 5, None),
                ("ann", "email", "endpoint_suppressed", None, word),
                ("ben", "sms", GOT, 5, None)])

    def test_a_word_nobody_ruled_refuses_though_she_had_it_at_the_first_read(self):
        n = self._dispatching(UNRULED)

        def bounce_and_end(_conn):
            self.move(n, "ann", "sms", "failed", "dlr:failed")
            self.end(n, proven=["ben"])
        # the sweep they land in, and the one after it
        for conn in (self.listening(bounce_and_end), self.listening()):
            errors = []
            with self.assertLogs(inch.LOGGER, "ERROR") as logged:
                out = self.sweep(conn, errors)
            self.assertEqual([(r["member_ref"], r["reason"], r["opened"])
                              for r in out], [("ann", None, False)])
            self.assertIn("unknown suppression reason", out[0]["refused"])
            self.assertEqual(errors, [{"notice_id": n, "code":
                                       "unknown_suppression_reason"}])
            self.assertEqual(len(logged.output), 1)
            self.assertEqual(self.tasks(), [])
        with self.assertRaises(UnknownSuppressionReason):
            self.derive(notice=n)

    def test_a_ruled_word_does_not_hold_her_follow_up_back(self):
        n = self._dispatching("opted_out")

        def bounce_and_end(_conn):
            self.move(n, "ann", "sms", "failed", "dlr:failed")
            self.end(n, proven=["ben"])
        out = self.sweep(self.listening(bounce_and_end))
        self.assertEqual(self.sent, [[]])
        self.assertEqual([(r["member_ref"], r["reason"], r["high_need"],
                           r["opened"]) for r in out],
                         [("ann", "dispatch_expired", True, True)])

    def test_the_end_proves_one_and_not_the_other(self):
        """Both at the bar when the clock ended it; the seal names one. The
        other's word nobody ruled refuses the notice, in the sweep and when it
        is named."""
        n = self._dispatching(UNRULED)
        self.end(n, proven=["ben"])
        errors = []
        with self.assertLogs(inch.LOGGER, "ERROR"):
            out = self.derive(errors=errors)
        self.assertEqual(self.sent, [[(n, "ann")]])
        self.assertEqual([(r["member_ref"], r["reason"]) for r in out],
                         [("ann", None)])
        self.assertEqual([e["code"] for e in errors],
                         ["unknown_suppression_reason"])
        with self.assertRaises(UnknownSuppressionReason) as caught:
            self.derive(notice=n)
        self.assertIn("ann", str(caught.exception))


class TheSameAnswer(_Case):
    """The loop still drops whoever has the notice: a named call needs it. So
    the sweep as it was is one condition away, and both are asked here in one
    transaction, with one now() and the same changes in between."""

    WORDS = ("no_endpoint", "opted_out", "declaration_revoked",
             "notice resolved: never sent", "cancelled: sms delivered first")
    STATES = ("queued", "sending", "dispatched", GOT, GOT, GOT,
              "outcome_ambiguous", "endpoint_suppressed", "endpoint_suppressed",
              "failed")
    LAWFUL = {GOT: ("failed",), "dispatched": (GOT, "failed"),
              "sending": ("dispatched", "failed", "outcome_ambiguous")}

    def test_made_up_histories_with_and_without_changes_in_between(self):
        everyone = rr._SWEEP_CLOSES.replace("w.reached IS NOT TRUE", "true")
        self.assertNotEqual(everyone, rr._SWEEP_CLOSES)
        self.reasons = set()
        for seed in range(8):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                self.campus = c = inch._History(self.owner, "same")
                self.names = [f"p{i:02d}" for i in range(20)]
                for name in self.names:
                    c.person(name, declared=rng.random() < .3)
                notices = [self._any_notice(rng) for _ in range(40)]
                changes = self._changes(rng, notices) if seed % 2 else None
                conn = self.listening(autocommit=False)
                with conn.transaction(force_rollback=True):
                    answers = [self._answer(conn, closes, changes)
                               for closes in (rr._SWEEP_CLOSES, everyone)]
                (now, less), (before, all_) = answers
                self.assertEqual(now, before)
                self.assertGreater(len(before[0]), 20)
                self.assertGreater(len(before[1]), 0)
                self.assertGreater(len(all_), len(less) + 10)
                self.assertEqual(less, [p for p in all_ if p in set(less)])
                self.reasons |= {r["reason"] for r in before[0]}
        self.assertEqual(self.reasons, {
            None, "channel_failed", "unreached_timeout", "outcome_unknown",
            "endpoint_suppressed", "dispatch_expired"})

    def _answer(self, conn, closes, changes):
        errors, self.sent[:] = [], []
        real, waiting = psycopg.Cursor.execute, [changes]

        def execute(cur, query, params=None, **k):
            text = str(query)
            if ENDED in text and ASKED not in text and waiting[0]:
                steps, waiting[0] = waiting[0], None
                for step in ("SET LOCAL ROLE none", *steps,
                             "SET LOCAL ROLE spine_app"):
                    real(cur, step)
            return real(cur, query, params, **k)
        with mock.patch.object(psycopg.Cursor, "execute", execute), \
                mock.patch.object(rr, "_SWEEP_CLOSES", closes), \
                self.assertLogs(inch.LOGGER, "ERROR") as logged, \
                conn.transaction(force_rollback=True):
            out = derive_unreached(conn, tenant_id=self.campus.tenant,
                                   errors=errors)
        self.assertTrue(waiting[0] is None, "the changes never happened")
        return (out, errors, logged.output), self.sent[0]

    def _any_notice(self, rng):
        c, people = self.campus, rng.sample(self.names, rng.randint(1, 5))
        traces = [{"reason_refs": [c.refs[n]], "high_need": rng.random() < .3}
                  for n in people]
        if rng.random() < .06:
            traces[-1].pop("high_need")
        rows = []
        for n in people:
            for channel in ("sms", "email")[:rng.choice((1, 2, 2, 2))]:
                state = rng.choice(self.STATES)
                rows.append((n, channel, state, None if state in (
                    "queued", "endpoint_suppressed")
                    else rng.choice((5, 29, 31, 45, 61, 500)),
                    None if state != "endpoint_suppressed" else
                    UNRULED if rng.random() < .05 else rng.choice(self.WORDS)))
        state = rng.choice(("dispatching", "dispatching", "notice_active",
                            "notice_resolved", "expired", "dispatch_expired"))
        n = c.notice(dict.fromkeys(people, False), traces=traces, rows=rows,
                     state=state)
        self.owner.execute(
            "UPDATE spine.notices SET urgency = %s, safety_adjacent = %s "
            "WHERE tenant_id = %s AND notice_id = %s",
            (rng.choice((None, "routine", "elevated", "urgent")),
             rng.random() < .3, c.tenant, n))
        if state == "dispatch_expired" and rng.random() < .7:
            self.end(n, proven=people[::2])
        return n, state, rows

    def _changes(self, rng, notices):
        """What other writers may do between the two reads: a dispatch ends,
        with its seal or without, a carrier answers, a held text is withdrawn,
        a word nobody ruled is written for somebody new."""
        steps, lit = [], lambda v: "'" + str(v).replace("'", "''") + "'"
        for n, state, rows in notices:
            row = (f" WHERE tenant_id = {lit(self.campus.tenant)} "
                   f"AND notice_id = {lit(n)}")
            for name, channel, was, *_ in rows:
                if was in self.LAWFUL and rng.random() < .4:
                    steps.append(
                        "UPDATE spine.delivery_projections SET state = "
                        + lit(rng.choice(self.LAWFUL[was])) + row
                        + f" AND recipient_ref = {lit(name)} "
                        f"AND channel = {lit(channel)}")
                elif was == "queued" and rng.random() < .5:
                    steps.append(
                        "UPDATE spine.delivery_projections SET state = "
                        "'endpoint_suppressed', detail = "
                        + lit(rng.choice((UNRULED, *self.WORDS))) + row
                        + f" AND recipient_ref = {lit(name)} "
                        f"AND channel = {lit(channel)}")
            if state == "dispatching" and rng.random() < .8:
                if rng.random() < .5:
                    steps.append(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) SELECT tenant_id, card_id, "
                        "'notice.expired', jsonb_build_object('notice_id', "
                        "notice_id::text, 'to_state', 'dispatch_expired', "
                        "'reached_at_end', (SELECT coalesce(jsonb_agg("
                        "d.delivery_id::text), '[]') FROM "
                        "spine.delivery_projections d WHERE d.notice_id = "
                        "n.notice_id AND d.state = 'gateway_accepted')) "
                        "FROM spine.notices n" + row)
                steps.append("UPDATE spine.notices SET state = "
                             "'dispatch_expired'" + row)
        return steps


class WhatItCosts(_Case):
    """Counted from the server's plans. `visited`: rows a step looked at,
    kept or thrown away, once for every time it ran."""

    def _notices(self, many, people, state=GOT):
        """`many` finished notices to `people` each, seeded in bulk."""
        first = self.campus.notice({"m0": False}, rows=[])
        self.owner.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) SELECT tenant_id, card_id, "
            "audience_idx, state, owner_ref, approval_id, expiry "
            "FROM spine.notices, generate_series(2, %s) "
            "WHERE tenant_id = %s AND notice_id = %s",
            (many, self.campus.tenant, first))
        self.owner.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) "
            "SELECT tenant_id, notice_id, 'm' || p, channel, "
            "'reader@example.edu', %s, now() FROM spine.notices, "
            "generate_series(1, %s) p, unnest(ARRAY['sms','email']) channel "
            "WHERE tenant_id = %s", (state, people, self.campus.tenant))

    def _plan(self, conn, prepared=None):
        """The plan of the sweep's first question, run on this connection:
        made for its values, or the one the driver keeps prepared there."""
        text, params = self.question
        with psycopg.ClientCursor(conn) as cur:
            if prepared:
                # the driver numbers the values as they first appear
                order = dict.fromkeys(re.findall(r"%\((\w+)\)s", text))
                text = (f"EXECUTE {prepared} (" + ", ".join(
                    f"%({name})s" for name in order) + ")")
            cur.execute("EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) "
                        + text, params, prepare=False)
            return cur.fetchone()[0][0]["Plan"]

    @staticmethod
    def _pages(plan):
        return sum(plan[k] for k in (
            "Shared Hit Blocks", "Shared Read Blocks", "Temp Read Blocks",
            "Temp Written Blocks"))

    @staticmethod
    def _visited(plan):
        return sum(n["Actual Loops"] * (
            n["Actual Rows"] + n.get("Rows Removed by Filter", 0)
            + n.get("Rows Removed by Join Filter", 0)) for n in _nodes(plan))

    def test_a_worker_that_has_lived_a_while_meets_an_urgent_notice(self):
        """Its connection keeps one plan for all values, chosen while the
        campus was quiet. With 600 people not reached yet that plan still reads
        the table about once: it does not go and fetch them one by one."""
        self._notices(60, 40)
        self.owner.execute("ANALYZE spine.delivery_projections")
        self.owner.execute("ANALYZE spine.notices")
        conn = self.listening()
        conn.execute("SET plan_cache_mode = force_generic_plan")
        for _ in range(16):
            self.assertEqual(self.derive(conn), [])
        self.campus.notice({"m0": False}, state="notice_active", rows=[])
        self.owner.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) "
            "SELECT tenant_id, notice_id, 'u' || p, channel, "
            "'reader@example.edu', 'dispatched', now() FROM spine.notices, "
            "generate_series(1, 600) p, unnest(ARRAY['sms','email']) channel "
            "WHERE tenant_id = %s AND state = 'notice_active'",
            (self.campus.tenant,))
        self.assertEqual(self.derive(conn), [])
        self.assertEqual(len(self.sent[-1]), 600)
        [(name, kept)] = conn.execute(
            "SELECT name, generic_plans FROM pg_prepared_statements "
            "WHERE position(%s IN statement) > 0 AND name LIKE '\\_pg3%%'",
            (ASKED,)).fetchall()
        self.assertGreater(kept, 5, "the driver's own prepared statement")
        [(table,)] = self.owner.execute(
            "SELECT pg_table_size('spine.delivery_projections') / 8192"
        ).fetchall()
        for prepared in (name, None):
            with self.subTest(prepared=bool(prepared)):
                self.assertLess(self._pages(self._plan(conn, prepared)),
                                3 * table)

    def test_a_campus_the_statistics_do_not_know(self):
        """It has just moved in, or sends its first notice: the planner takes
        it for one row. What the server looks at still grows in step with the
        people."""
        self._notices(30, 40)
        self.owner.execute("ANALYZE spine.delivery_projections")
        self.owner.execute("ANALYZE spine.notices")
        for what, state, sizes in (
                ("first notice", "dispatched", ((1, 100), (1, 400))),
                ("moved in, all reached", GOT, ((20, 10), (80, 10))),
                ("moved in, nobody reached", "failed", ((20, 10), (80, 10)))):
            with self.subTest(what=what):
                visited = []
                for many, people in sizes:
                    self.campus = inch._History(self.owner, "new")
                    self._notices(many, people, state)
                    conn = self.listening(prepare_threshold=None)
                    with mock.patch.object(rr, "_LOG"):   # nobody signed them
                        self.derive(conn)
                    visited.append(self._visited(self._plan(conn)))
                self.assertLess(visited[1], 6 * visited[0], visited)


if __name__ == "__main__":
    unittest.main()
