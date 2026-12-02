"""A REFUSED PERSON IS TOLD BY WHO, NOT HOW MANY, AND AN ANSWER NEVER LETS A
CARD CLOSE OVER A REFUSAL NOBODY READ (issue 844, third round).

The last-inch sweep (`notify/restore_reach.py`) tells a named human of every
notice whose people it cannot read or classify: a follow-up of the kind
`last_inch_refused` on the card, sealed `report.stale_escalated`. Round three
changes two things, and this module drives both through the public entries:

* WHO, not how many. Each seal carries `commitments`: one salted commitment
  per person it names (HMAC-SHA256 under a salt kept once per notice, never
  sealed), so the record can tell a new person from one already told without
  holding a member reference. A (notice, code) is told again when the people
  refused now are not a subset of the people its still-telling seals name.
* The answer reopens what rode it, in its own transaction. A seal that rode a
  follow-up (it did not open it) may have committed after the operator's
  read; her answer opens ONE new follow-up for every such (notice, code), so
  a close in the same breath is held, as every terminal already is.

Ways it can fail, each named before the code and each witnessed below:
  (W1) someone new refused at the same count, or a set that shrinks and grows
       back, is told to nobody (the confirm round's first finding), on any of
       the arms that name people;
  (W2) the same people, or fewer, are asked about again;
  (W3) an answer and a close in one breath close the card over a rider: one
       rider, two riders on two notices (ONE reopened follow-up names both),
       more people on the opener's own (notice, code), an arm (a) rider, a
       rider under another code, a rider overlapping an earlier answer;
  (W4) the answer meets the sweep in the middle of sealing: the answer
       answers a seal it never saw, the sweep yields or throws its seal away,
       a deadlock, or a 500;
  (W5) the reverse: the sweep, waiting while the answer reopens, seals again;
  (W6) two answers at once on one card leave the axis down while a follow-up
       is open, or up when none is;
  (W7) an answer on a terminal card with a rider is refused, or the follow-up
       it opens is given an axis the card cannot carry;
  (W8) a replayed answer reopens anything;
  (W9) a failure inside the reopen commits the answer without it;
  (W10) another campus's seals, salts or follow-ups are touched or read;
  (W11) the follow-up an answer opened is not paged after hours, or is paged
        in business hours;
  (W12) a commitment is a plain hash, is the same across notices, differs for
        one person on one notice, or a member reference or a salt reaches a
        payload, a log line, a page, the holds read, the stale list, the
        worker's return or a response.

Public entries: the worker's beat on the application's runtime role
(`spine_app`) with the beat's `now` and window passed in, and the signed-in
console (`POST /api/console/stale/{id}/resolve`, `GET /api/console/stale`,
`GET /api/console/cards/{id}/holds`, `POST /api/console/cards/{id}/not-campus`).
Refused records are built by fixture rows (no product writer makes them);
every state of the record is built through the sweep, never by seal fixtures.
Races are held by a lock the test holds or by a patched seam at a named point,
observed in `pg_stat_activity`, never by a sleep. Commitments are asserted by
their properties, never by recomputing the HMAC. Every name, number and
address is fictional (`example.edu`, 201-555-01xx).
"""
import json
import pathlib
import re
import sys
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.tests.test_last_inch_refused import (  # noqa: E402
    ACTOR, APPROVER, COLLEAGUE, ESCALATION_409, KIND, LITERAL, NOW, OTHER,
    OWNER, T, UNRULED, _Campus, _phone, _WorkerDied, _Wire, after_hours, business)

#: The arm that names nobody, and the arm these tables use for a rider.
UNREADABLE = "signed_audience_unreadable"
NEED = "unclassifiable_person"
SUPPRESSION = "unknown_suppression_reason"
#: The answer's own lock on the card (the reopen's first statement), told
#: apart from the sweep's (`lock_notice_parent`: "SELECT base, protect").
ANSWER_LOCK = "SELECT base FROM spine.cards"
SWEEP_LOCK = "SELECT base, protect FROM spine.cards"
COMMITMENT = re.compile(r"\Ahmac-sha256-v1:[0-9a-f]{64}\Z")
LIVE = {"state": "notice_active"}


class _ByWho(_Campus):
    """`_Campus` and the round's own builders and reads."""

    LOGIN = "li844r3_login"

    # ── the record, raw ────────────────────────────────────────────────
    def raw(self, notice):
        """Every seal of this kind naming `notice`, raw, oldest first."""
        return [p for (p,) in self._q(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = %s "
            "AND payload->>'kind' = %s AND payload->>'notice_id' = %s "
            "ORDER BY staging_seq", (T, LITERAL, KIND, notice))]

    def card_seals(self, card):
        """`[(notice, payload)]` of every seal of this kind on `card`."""
        return [(p["notice_id"], p) for (p,) in self._q(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = %s "
            "AND payload->>'kind' = %s ORDER BY staging_seq",
            (T, card, LITERAL, KIND))]

    def committed(self, payload):
        """A seal's commitments, checked by their properties: the
        algorithm's tag and 64 hex characters each, sorted and distinct,
        as many as `people`; None exactly when `people` is None."""
        self.assertIn("commitments", payload)
        cs = payload["commitments"]
        if payload["people"] is None:
            self.assertIsNone(cs)
            return None
        self.assertEqual(cs, sorted(set(cs)))
        self.assertEqual(len(cs), payload["people"])
        for c in cs:
            self.assertRegex(c, COMMITMENT)
        return set(cs)

    def whole(self, payload, task, notice, code, people, *, opening,
              holder=OWNER, basis="notice_owner"):
        """The seal asserted whole: every key and value, the commitments by
        their properties."""
        self.committed(payload)
        self.assertEqual({k: v for k, v in payload.items()
                          if k != "commitments"}, {
            "kind": KIND, "task_id": task, "notice_id": notice,
            "code": code, "people": people, "holder": holder,
            "basis": basis, "opening": opening, "_actor": ACTOR})

    def named(self, card):
        """`[(task, [(notice, code, people)], holder)]` the holds read names."""
        return [(t["task_id"], [(r["notice_id"], r["code"], r["people"])
                                for r in t["refused"]], t["holder"])
                for t in self.held_tasks(card)]

    def salts(self, *notices):
        """`{notice: salt hex}`, read as the owner (outside the product)."""
        return dict(self._q(
            "SELECT notice_id::text, encode(salt, 'hex') FROM "
            "spine.last_inch_refusal_salts WHERE notice_id = ANY(%s::uuid[])",
            (list(notices),)))

    def written(self, cards):
        """Every task and seal of this kind on `cards`, to compare beats."""
        return {c: (self.tasks(c), self.card_seals(c)) for c in cards}

    # ── a live notice whose signed people are sent one by one ──────────
    def signed(self, card, code, signed=4, sent=2, owner=OWNER):
        """A live notice over a hall of `signed` residents, all signed on
        it, refused on `code`; only the first `sent` have a row yet (rows
        are minted as the dispatch goes). Returns the notice and, for every
        resident, `(ref, phone)`."""
        real, got = self.people, {}

        def some_sent(n):
            node, refs = real(n)
            got["who"] = [(r, _phone(self._n * 6 + i))
                          for i, r in enumerate(refs)]
            return node, refs[:sent]
        with mock.patch.object(self, "people", some_sent):
            notice, people, _refs = self.refused(card, code, signed,
                                                 owner=owner, **LIVE)
        self.assertEqual(people, sent)
        return notice, got["who"]

    def send(self, notice, code, who):
        """`who`'s text on `notice` goes out now and is refused on `code`."""
        ref, phone = who
        unruled = code == SUPPRESSION
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, detail) "
                "VALUES (%s,%s,%s,'sms',%s,%s,%s)",
                (T, notice, ref, phone,
                 "endpoint_suppressed" if unruled else "failed",
                 UNRULED if unruled else None))

    def reach(self, notice, who):
        """`who`'s mail on `notice` is delivered: she is reached."""
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state) VALUES "
                "(%s,%s,%s,'email','li844r3-mail@example.edu',"
                "'carrier_delivered')", (T, notice, who[0]))

    def other_kind(self, card):
        """An open escalation of another kind on the card, by fixture rows
        (`escalation._open`'s task and axis)."""
        (task,) = self._q(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
            "VALUES (%s,%s,'notice_draft') RETURNING task_id::text",
            (T, card))[0]
        self._q("UPDATE spine.cards SET stale_pending = true "
                "WHERE card_id = %s", (card,))
        return task

    def deadlocks(self):
        """The database's deadlock count, read on the owner's connection
        (`_Campus` builds the database; this class reads only through it)."""
        return self._q("SELECT deadlocks FROM pg_stat_database "
                       "WHERE datname = current_database()")[0][0]


# ── (W1), (W2): ONE table over the refusal codes, by who is refused now ─────
class ToldByWho(_ByWho):
    """A (notice, code) told and answered; then the people refused change
    by their relation to the people told. Told again exactly when someone
    is refused whom no still-telling seal names."""

    #: relation → the steps after the answer, in beats (each a list of
    #: `(reach or send, resident index)`; every beat but the last must tell
    #: nothing), and who is refused at the end (None: nothing is told).
    RELATIONS = {
        "same": ([[]], None),
        "subset": ([[("reach", 1)]], None),
        "superset": ([[("send", 2)]], (0, 1, 2)),
        "disjoint": ([[("reach", 0), ("reach", 1), ("send", 2)]], (2,)),
        "overlapping": ([[("reach", 0), ("send", 2)]], (1, 2)),
        "shrink_then_grow_back": ([[("reach", 1)], [("send", 2)]], (0, 2)),
    }

    def test_each_code_tells_again_exactly_when_someone_new_is_refused(self):
        """ONE table over `REFUSAL_CODES`, imported: a row per code and
        relation, each its own card, all swept by the same beats. Arm (a)
        names nobody and seals once. Each row whole: the new follow-up's
        seal (keys, values, opening mark), its commitments against the told
        ones, the holds read, the close, and a next beat that writes
        nothing."""
        codes = self.codes()
        app = self._app("li844r3-who")
        rows = {}
        for code in codes:
            if code == UNREADABLE:
                card = self.card()
                notice, _p, _r = self.refused(card, code)
                rows[(code, "once")] = {"card": card, "notice": notice,
                                        "beats": [[]], "end": None}
                continue
            for relation, (beats, end) in self.RELATIONS.items():
                card = self.card()
                notice, who = self.signed(card, code)
                rows[(code, relation)] = {"card": card, "notice": notice,
                                          "who": who, "beats": beats,
                                          "end": end}
        self.beat(app)
        for (code, relation), row in rows.items():
            (row["told"], _o, _b), = self.tasks(row["card"])
            (opener,) = self.raw(row["notice"])
            people = None if code == UNREADABLE else 2
            self.whole(opener, row["told"], row["notice"], code, people,
                       opening=True)
            row["commitments"] = self.committed(opener)
            self.assertEqual(self.answer(row["told"]).status_code, 200)
        for phase in range(2):
            for (code, relation), row in rows.items():
                for step, i in (row["beats"][phase]
                                if phase < len(row["beats"]) else []):
                    if step == "reach":
                        self.reach(row["notice"], row["who"][i])
                    else:
                        self.send(row["notice"], code, row["who"][i])
            before = self.written([r["card"] for r in rows.values()])
            self.beat(app)
            for key, row in rows.items():
                if phase < len(row["beats"]) - 1:
                    # it shrank: nothing is told before it grows back
                    self.assertEqual(self.written([row["card"]]),
                                     {row["card"]: before[row["card"]]},
                                     f"{key}: told before it grew back")
        for (code, relation), row in rows.items():
            with self.subTest(code=code, relation=relation):
                card, notice, end = row["card"], row["notice"], row["end"]
                seals = self.raw(notice)
                if end is None:
                    self.assertEqual(len(seals), 1)
                    self.assertEqual(self.tasks(card),
                                     [(row["told"], False, APPROVER)])
                    self.assertEqual(self.held_tasks(card), [])
                    continue
                (_t, _o, _b), (new, is_open, by) = self.tasks(card)
                self.assertEqual((is_open, by), (True, None))
                self.assertEqual(len(seals), 2)
                self.whole(seals[1], new, notice, code, len(end),
                           opening=True)
                now = self.committed(seals[1])
                # the same person on the same notice has the same
                # commitment; a different person a different one
                kept = len([i for i in end if i in (0, 1)])
                self.assertEqual(len(now & row["commitments"]), kept)
                self.assertEqual(self.named(card),
                                 [(new, [(notice, code, len(end))], OWNER)])
                r = self.close_card(card)
                self.assertEqual((r.status_code, r.json()),
                                 (409, {"detail": ESCALATION_409}))
        before = self.written([r["card"] for r in rows.values()])
        self.beat(app)
        self.assertEqual(self.written([r["card"] for r in rows.values()]),
                         before, "a next beat told something again")


# ── (W3): ONE table over what rode an answered follow-up ────────────────────
class WhatRodeIsReopenedByTheAnswer(_ByWho):
    """Each state built through the sweep: a follow-up opened by one notice
    (`X`, one person on a live notice, the need arm), and what rode it. Her
    answer opens ONE new follow-up for every (notice, code) that rode it, in
    the riders' order, in the answer's own transaction: the close in the same
    breath is refused."""

    ROWS = ("nothing", "a_rider_on_another_notice",
            "two_riders_on_two_notices", "more_people_on_the_openers_own",
            "the_openers_notice_under_another_code", "an_arm_a_rider",
            "a_rider_overlapping_an_earlier_answer",
            "two_riders_on_the_openers_own_one_leaving")

    def test_every_rider_is_reopened_whole_on_one_follow_up(self):
        app = self._app("li844r3-rode")
        rows = {}
        for name in self.ROWS:
            card = self.card()
            if name in ("a_rider_overlapping_an_earlier_answer",
                        "two_riders_on_the_openers_own_one_leaving"):
                x, who = self.signed(card, NEED, signed=3, sent=1)
                rows[name] = {"card": card, "x": x, "who": who}
            else:
                x, _p, refs = self.refused(card, NEED, 1, **LIVE)
                rows[name] = {"card": card, "x": x, "refs": refs}
        self.beat(app)
        for row in rows.values():
            (row["opened"], _o, _b), = self.tasks(row["card"])
        # what rides, built through the sweep
        o = rows["a_rider_overlapping_an_earlier_answer"]
        self.assertEqual(self.answer(o["opened"]).status_code, 200)
        o["y"] = self.refused(o["card"], NEED, 1, owner=COLLEAGUE, **LIVE)[0]
        r = rows["a_rider_on_another_notice"]
        r["y"] = self.refused(r["card"], NEED, 1, owner=COLLEAGUE, **LIVE)[0]
        r = rows["two_riders_on_two_notices"]
        r["y"] = self.refused(r["card"], NEED, 1, owner=COLLEAGUE, **LIVE)[0]
        r["z"] = self.refused(r["card"], NEED, 2, **LIVE)[0]
        r = rows["more_people_on_the_openers_own"]
        self.ghost(r["x"], "r3-more")
        r = rows["the_openers_notice_under_another_code"]
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, detail)"
                " VALUES (%s,%s,%s,'email','li844r3-mail@example.edu',"
                "'endpoint_suppressed',%s)", (T, r["x"], r["refs"][0],
                                              UNRULED))
        r = rows["an_arm_a_rider"]
        r["y"] = self.refused(r["card"], UNREADABLE)[0]
        r = rows["two_riders_on_the_openers_own_one_leaving"]
        self.send(r["x"], NEED, r["who"][1])           # rides: A and B
        self.beat(app)
        # the overlapping row: the second notice opened its own follow-up
        # (X's was answered); now X's second resident is refused and rides
        (o["second"], _o, _b) = self.tasks(o["card"])[1]
        self.send(o["x"], NEED, o["who"][1])
        # and A is reached while C is refused: the second rider names B and
        # C, and the reopen names all three the riders named
        r = rows["two_riders_on_the_openers_own_one_leaving"]
        self.reach(r["x"], r["who"][0])
        self.send(r["x"], NEED, r["who"][2])
        self.beat(app)
        # what rode, and the follow-up each row's answer answers
        rode = {
            "nothing": [],
            "a_rider_on_another_notice": [
                ("y", NEED, 1, COLLEAGUE)],
            "two_riders_on_two_notices": sorted(
                [("y", NEED, 1, COLLEAGUE), ("z", NEED, 2, OWNER)],
                key=lambda w: rows["two_riders_on_two_notices"][w[0]]),
            "more_people_on_the_openers_own": [("x", NEED, 2, OWNER)],
            "the_openers_notice_under_another_code": [
                ("x", SUPPRESSION, 1, OWNER)],
            "an_arm_a_rider": [("y", UNREADABLE, None, OWNER)],
            "a_rider_overlapping_an_earlier_answer": [("x", NEED, 2, OWNER)],
            "two_riders_on_the_openers_own_one_leaving": [
                ("x", NEED, 3, OWNER)],
        }
        #: the riders themselves, where they are not one per reopened seal
        riders_of = {"two_riders_on_the_openers_own_one_leaving": [
            ("x", NEED, 2, OWNER), ("x", NEED, 2, OWNER)]}
        for name, row in rows.items():
            row["answered"] = row.get("second", row["opened"])
            with self.subTest(row=name, step="rode"):
                riders = [p for _n, p in self.card_seals(row["card"])
                          if p["task_id"] == row["answered"]
                          and not p["opening"]]
                want = riders_of.get(name, rode[name])
                self.assertEqual(len(riders), len(want))
                for p, (w, code, people, holder) in zip(riders, want):
                    self.whole(p, row["answered"], row[w], code, people,
                               opening=False, holder=holder)
        before = self.written([r["card"] for r in rows.values()])
        for name, row in rows.items():
            with self.subTest(row=name, step="the answer and the close"):
                r = self.answer(row["answered"])
                self.assertEqual((r.status_code, r.json()), (200, {
                    "resolved": True, "task_id": row["answered"]}))
                r = self.close_card(row["card"])          # the same breath
                tasks = self.tasks(row["card"])
                old_tasks, old_seals = before[row["card"]]
                self.assertEqual(tasks[:len(old_tasks)], [
                    (t, False, APPROVER) if t == row["answered"]
                    else (t, o, by) for t, o, by in old_tasks])
                seals = self.card_seals(row["card"])
                self.assertEqual(seals[:len(old_seals)], old_seals)
                if not rode[name]:
                    self.assertEqual(len(tasks), len(old_tasks))
                    self.assertEqual(seals, old_seals)
                    self.assertEqual(self.held_tasks(row["card"]), [])
                    continue
                self.assertEqual((r.status_code, r.json()),
                                 (409, {"detail": ESCALATION_409}))
                (new, is_open, by), = tasks[len(old_tasks):]
                self.assertEqual((is_open, by), (True, None))
                opened = seals[len(old_seals):]
                self.assertEqual(len(opened), len(rode[name]))
                for (n, p), (w, code, people, holder) in zip(opened,
                                                             rode[name]):
                    self.whole(p, new, row[w], code, people, opening=True,
                               holder=holder)
                self.assertEqual(self.named(row["card"]), [(
                    new, [(row[w], code, people)
                          for w, code, people, _h in rode[name]],
                    rode[name][0][3])])
                self.assertEqual(self.card_row(row["card"]),
                                 ("triaged", True))
        # who: the reopened seal carries the riders' people, the same
        # person with the same commitment as in every earlier seal
        o = rows["a_rider_overlapping_an_earlier_answer"]
        first, rider, reopened = self.raw(o["x"])
        self.assertEqual(self.committed(rider), self.committed(reopened))
        self.assertLess(self.committed(first), self.committed(reopened))
        c = rows["the_openers_notice_under_another_code"]
        first, rider, reopened = self.raw(c["x"])
        self.assertEqual(self.committed(first), self.committed(reopened))
        m = rows["more_people_on_the_openers_own"]
        first, rider, reopened = self.raw(m["x"])
        self.assertLess(self.committed(first), self.committed(reopened))
        w = rows["two_riders_on_the_openers_own_one_leaving"]
        first, one, two, reopened = self.raw(w["x"])
        self.assertEqual(len(self.committed(one) & self.committed(two)), 1)
        self.assertEqual(self.committed(reopened),
                         self.committed(one) | self.committed(two))
        # a next beat writes nothing
        before = self.written([r["card"] for r in rows.values()])
        self.beat(app)
        self.assertEqual(self.written([r["card"] for r in rows.values()]),
                         before)


# ── (W4) to (W9): the answer against the sweep, and against itself ──────────
class TheAnswerAndTheSweep(_ByWho):

    def _opened_and_rode(self, card=None, name="r3"):
        """A card whose follow-up was opened by X and ridden by Y (another
        notice, another owner), both through the sweep."""
        card = card or self.card()
        x = self.refused(card, NEED, 1, **LIVE)[0]
        app = self._app(f"li844r3-{name}")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        y = self.refused(card, NEED, 1, owner=COLLEAGUE, **LIVE)[0]
        self.beat(app)
        self.assertEqual(self.named(card), [(task, [(x, NEED, 1), (y, NEED, 1)],
                                             OWNER)])
        return app, card, task, x, y

    def test_an_answer_while_the_sweep_is_mid_seal_waits_and_reopens_its_seal(
            self):
        """The sweep has read the seals and is about to seal one more person
        against the open follow-up; her answer comes. It waits for the card
        (seen in `pg_stat_activity`), the sweep's rider commits, and the
        answer reopens it: 200, the close in the same breath is 409. No
        deadlock, no 500, and the sweep wrote its seal."""
        card = self.card()
        notice, _p, refs = self.refused(card, NEED, 1, **LIVE)
        app = self._app("li844r3-mid-seal")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.ghost(notice, "r3-mid-seal")
        real = restore_reach._needs_telling
        held, go = threading.Event(), threading.Event()

        def after_the_seal_read(cur, **kw):
            out = real(cur, **kw)
            if kw.get("notice_id") == notice and not held.is_set():
                held.set()
                go.wait(30)
            return out
        deadlocks = self.deadlocks()
        with mock.patch.object(restore_reach, "_needs_telling",
                               after_the_seal_read), \
                ThreadPoolExecutor(max_workers=2) as pool:
            sweep = pool.submit(self.beat, app)
            self.assertTrue(held.wait(30))
            answer = pool.submit(self.answer, task)
            self.until(lambda: self.waiting_on(ANSWER_LOCK) == 1,
                       "her answer waiting on the card")
            go.set()
            sweep.result(timeout=60)
            r = answer.result(timeout=60)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"resolved": True, "task_id": task}))
        r = self.close_card(card)
        self.assertEqual((r.status_code, r.json()),
                         (409, {"detail": ESCALATION_409}))
        (_t, o1, by), (new, o2, _b) = self.tasks(card)
        self.assertEqual((o1, by, o2), (False, APPROVER, True))
        opener, rider, reopened = self.raw(notice)
        self.whole(opener, task, notice, NEED, 1, opening=True)
        self.whole(rider, task, notice, NEED, 2, opening=False)
        self.whole(reopened, new, notice, NEED, 2, opening=True)
        self.assertEqual(self.committed(rider), self.committed(reopened))
        self.assertEqual(self.named(card), [(new, [(notice, NEED, 2)],
                                             OWNER)])
        self.assertEqual(self.deadlocks(), deadlocks)

    def test_the_sweep_waiting_while_the_answer_reopens_seals_nothing_more(
            self):
        """The reverse: her answer holds the card inside its reopen, the
        sweep waits for the card (seen), then reads the follow-up the answer
        opened and writes nothing more."""
        card = self.card()
        notice, _p, _r = self.refused(card, NEED, 1, **LIVE)
        app = self._app("li844r3-reverse")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.ghost(notice, "r3-reverse")
        self.beat(app)                               # the rider
        real = restore_reach._needs_telling
        held, go = threading.Event(), threading.Event()

        def inside_the_answer(cur, **kw):
            if not held.is_set():
                held.set()
                go.wait(30)
            return real(cur, **kw)
        with mock.patch.object(restore_reach, "_needs_telling",
                               inside_the_answer), \
                ThreadPoolExecutor(max_workers=2) as pool:
            answer = pool.submit(self.answer, task)
            self.assertTrue(held.wait(30))
            sweep = pool.submit(self.beat, app)
            self.until(lambda: self.waiting_on(SWEEP_LOCK) == 1,
                       "the sweep waiting on the card")
            go.set()
            r = answer.result(timeout=60)
            sweep.result(timeout=60)
        self.assertEqual(r.status_code, 200, r.text)
        (_t, _o1, _b1), (new, is_open, _b2) = self.tasks(card)
        self.assertTrue(is_open)
        opener, rider, reopened = self.raw(notice)
        self.whole(reopened, new, notice, NEED, 2, opening=True)
        self.assertEqual(self.card_row(card), ("triaged", True))

    def test_two_answers_at_once_keep_the_axis_while_a_follow_up_is_open(self):
        """Her answer to this kind waits on the card (held by a third
        connection, seen); another kind's answer on the same card commits
        meanwhile. With a rider, the reopened follow-up keeps the axis up;
        with none, the last answer lowers it."""
        for riders in (True, False):
            with self.subTest(riders=riders):
                card = self.card()
                self.refused(card, NEED, 1, **LIVE)
                app = self._app(f"li844r3-two-{riders}")
                self.beat(app)
                (task, _o, _b), = self.tasks(card)
                if riders:
                    self.refused(card, NEED, 1, owner=COLLEAGUE, **LIVE)
                    self.beat(app)
                other = self.other_kind(card)
                with ThreadPoolExecutor(max_workers=1) as pool:
                    with self.conn.transaction(), self.conn.cursor() as cur:
                        cur.execute("SELECT 1 FROM spine.cards WHERE "
                                    "card_id = %s FOR NO KEY UPDATE", (card,))
                        mine = pool.submit(self.answer, task)
                        self.until(lambda: self.waiting_on(ANSWER_LOCK) == 1,
                                   "her answer waiting on the card")
                        r = self.client(COLLEAGUE).post(
                            f"/api/console/stale/{other}/resolve",
                            json={"reason": "the draft was sent by hand"})
                        self.assertEqual(r.status_code, 200, r.text)
                    r = mine.result(timeout=60)
                self.assertEqual(r.status_code, 200, r.text)
                if riders:
                    (_t, _o1, _b1), (_n, is_open, _b2) = self.tasks(card)
                    self.assertTrue(is_open)
                    self.assertEqual(self.card_row(card), ("triaged", True))
                else:
                    self.assertEqual(self.tasks(card),
                                     [(task, False, APPROVER)])
                    self.assertEqual(self.held_tasks(card), [])
                    self.assertEqual(self.card_row(card), ("triaged", False))

    def test_an_answer_on_a_terminal_card_with_a_rider_opens_it_with_no_axis(
            self):
        """The worker killed between the end and the sweep, and the card
        closed in that window: the next beat opens the follow-up with no
        axis and the second notice rides it. Her answer returns 200 and
        opens the rider's follow-up with no axis, listed on the stale
        lane; the close is not undone."""
        card = self.card()
        x = self.refused(card, UNREADABLE)[0]
        y = self.refused(card, UNREADABLE)[0]
        app = self._app("li844r3-terminal")
        with mock.patch.object(worker, "_sweep", side_effect=_WorkerDied()):
            with self.assertRaises(_WorkerDied):
                worker.beat(app, tenant_id=T, adapter=_Wire(),
                            email_adapter=_Wire(), window_at=business,
                            now=NOW)
        self.assertEqual(self.close_card(card).status_code, 200)
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        (opener_notice, _p), (rider_notice, rider) = self.card_seals(card)
        self.assertEqual({opener_notice, rider_notice}, {x, y})
        self.assertFalse(rider["opening"])
        r = self.answer(task)
        self.assertEqual(r.status_code, 200, r.text)
        (_t, o1, _b1), (new, o2, _b2) = self.tasks(card)
        self.assertEqual((o1, o2), (False, True))
        self.assertEqual(self.card_row(card), ("closed_not_campus", False))
        self.whole(self.raw(rider_notice)[-1], new, rider_notice, UNREADABLE,
                   None, opening=True)
        self.assertEqual([t["kind"] for t in self.lane_row(new)], [KIND])
        self.assertEqual(self.named(card), [(new, [(rider_notice, UNREADABLE,
                                                    None)], OWNER)])

    def test_a_replayed_answer_is_refused_and_reopens_nothing(self):
        app, card, task, x, y = self._opened_and_rode(name="replay")
        self.assertEqual(self.answer(task).status_code, 200)
        before = self.written([card])
        r = self.answer(task)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self.written([card]), before)

    def test_a_failure_inside_the_reopen_refuses_the_whole_answer(self):
        """A planted fault inside the reopen, after its follow-up is
        written: the answer is refused whole (the route maps only its two
        refusals to 409, so this is a 500), the answered follow-up stays
        open, the card held, nothing half-written. The same answer then
        commits with its reopen."""
        app, card, task, x, y = self._opened_and_rode(name="fault")
        before = self.written([card])
        browser = self.TestClient(self.app, raise_server_exceptions=False)
        self.addCleanup(browser.close)
        r = browser.post("/api/console/session/login",
                         json={"handle": APPROVER, "password":
                               "meridian-sandbox"})
        self.assertEqual(r.status_code, 200, r.text)

        def fault(*_a, **_k):
            raise RuntimeError("a planted fault inside the reopen")
        with mock.patch.object(restore_reach.owed, "resolve_holder", fault):
            r = browser.post(f"/api/console/stale/{task}/resolve",
                             json={"reason": "walked the hall"})
        self.assertEqual(r.status_code, 500)
        self.assertEqual(self.written([card]), before)
        self.assertEqual(self.card_row(card), ("triaged", True))
        self.assertEqual(self.named(card), [(task, [(x, NEED, 1),
                                                    (y, NEED, 1)], OWNER)])
        self.assertEqual(self.answer(task).status_code, 200)
        (_t, _o1, _b1), (new, is_open, _b2) = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.named(card), [(new, [(y, NEED, 1)], COLLEAGUE)])

    def test_another_campus_is_untouched(self):
        """Another campus's refused notice, told on its own campus: this
        campus's beats and answers leave its follow-up and seal as they
        were, and neither campus's runtime role reads the other's salts."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s,'li844r3-other',"
                        "'Other College (synthetic)',true)", (OTHER,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OTHER,))
        try:
            theirs = self.card(tenant=OTHER)
            self.refused(theirs, UNREADABLE, state="dispatch_expired",
                         tenant=OTHER)
        finally:
            self._q("SELECT set_config('app.tenant_id',%s,false)", (T,))
        their_app = self._app("li844r3-theirs", OTHER)
        self.beat(their_app, tenant=OTHER)

        def theirs_now():
            return self._q(
                "SELECT t.task_id::text, t.resolved_at IS NULL, "
                "(SELECT json_agg(s.payload ORDER BY s.staging_seq) FROM "
                " spine.event_staging s WHERE s.card_id = t.card_id) "
                "FROM spine.escalation_tasks t WHERE t.card_id = %s",
                (theirs,))
        before = theirs_now()
        self.assertEqual(len(before), 1)
        app, card, task, x, y = self._opened_and_rode(name="ours")
        self.assertEqual(self.answer(task).status_code, 200)
        self.beat(app)
        self.assertEqual(theirs_now(), before)
        self.assertEqual(len(self.salts(x, y)), 2)
        self.assertEqual(their_app.execute(
            "SELECT count(*) FROM spine.last_inch_refusal_salts")
            .fetchone()[0], 0)
        self.assertEqual(app.execute(
            "SELECT count(*) FROM spine.last_inch_refusal_salts "
            "WHERE tenant_id = %s", (OTHER,)).fetchone()[0], 0)

    def test_the_follow_up_her_answer_opened_is_paged_after_hours_only(self):
        """The beat's `now` and window are passed in, never the wall
        clock: after hours the follow-up her answer opened is paged on the
        next beat; in business hours it is not."""
        for window, paged in ((after_hours, 1), (business, 0)):
            with self.subTest(window=window.__name__):
                app, card, task, x, y = self._opened_and_rode(
                    name=window.__name__)
                self.assertEqual(self.answer(task).status_code, 200)
                (_t, _o, _b), (new, _o2, _b2) = self.tasks(card)
                self.beat(app, window)
                self.assertEqual(self.pages(new), [
                    ("escalation_task", new, card, COLLEAGUE, "seam",
                     None)] * paged)


# ── (W12): who, and nothing of her ─────────────────────────────────────────
class TheCommitments(_ByWho):

    def test_a_commitment_is_per_person_and_notice_and_nothing_of_her_leaks(
            self):
        """Two notices over the same hall, on one card: the same residents
        are refused on both. Each notice's seals commit to its people under
        its own salt: the same person on the same notice has the same
        commitment in every seal, a different person a different one, and
        the same person on the other notice a different one. No member
        reference, part of one, or salt reaches a seal, a log line, a page,
        the holds read, the stale list, the worker's return or a response;
        the salt is written once and kept."""
        card = self.card()
        real, hall = self.people, {}

        def capture(n):
            hall["it"] = real(n)
            return hall["it"]
        with mock.patch.object(self, "people", capture):
            x, _p, refs = self.refused(card, NEED, 2, **LIVE)
        with mock.patch.object(self, "people", lambda n: hall["it"]):
            y, _p, refs_y = self.refused(card, NEED, 2, owner=COLLEAGUE,
                                         **LIVE)
        self.assertEqual(refs, refs_y)
        app = self._app("li844r3-commit")
        texts = []
        with self.assertLogs("packages.spine", "DEBUG") as logged:
            texts.append(json.dumps(self.beat(app, after_hours),
                                    default=str))
            (task, _o, _b), = self.tasks(card)
            self.ghost(x, "r3-quince")
            texts.append(json.dumps(self.beat(app, after_hours),
                                    default=str))
            r = self.answer(task)
            texts.append(r.text)
            (_t, _o, _b), (new, _o2, _b2) = self.tasks(card)
            texts.append(json.dumps(self.beat(app, after_hours),
                                    default=str))
            texts.append(self.close_card(card).text)
        x1, x2, x3 = self.raw(x)
        y1 = self.raw(y)[0]
        cx1, cx2, cx3, cy = (self.committed(p) for p in (x1, x2, x3, y1))
        self.assertEqual(len(cx1), 2)
        self.assertLess(cx1, cx2)                  # the same two, and one new
        self.assertEqual(cx2, cx3)                 # reopened whole
        self.assertEqual(len(cy), 2)
        self.assertEqual(cx1 & cy, set())          # another notice
        salts = self.salts(x, y)
        self.assertEqual(len(salts), 2)
        self.assertNotEqual(salts[x], salts[y])
        texts += [json.dumps(self.raw(x) + self.raw(y)),
                  "\n".join(logged.output),
                  json.dumps(self.pages(task) + self.pages(new), default=str),
                  json.dumps(self.page_seals(task) + self.page_seals(new)),
                  json.dumps(self.held_tasks(card)),
                  json.dumps(self.get("/api/console/stale"))]
        text = "\n".join(texts)
        for ref in refs + ["li844-r3-quince"]:
            for part in (ref, ref.rsplit("-", 1)[1]):
                self.assertNotIn(part, text)
        for salt in salts.values():
            for part in (salt, salt[:16], salt[-16:]):
                self.assertNotIn(part, text)
        # written once and kept
        self.beat(app)
        self.assertEqual(self.salts(x, y), salts)
        for sql in ("UPDATE spine.last_inch_refusal_salts SET salt = "
                    "salt WHERE notice_id = %s",
                    "DELETE FROM spine.last_inch_refusal_salts "
                    "WHERE notice_id = %s"):
            with self.subTest(sql=sql.split()[0]):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    self._q(sql, (x,))
        self.assertEqual(self.salts(x, y), salts)


if __name__ == "__main__":
    unittest.main()
