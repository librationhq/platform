"""#2060 · an arriving emergency takes a free place before waiting reports that
are no emergencies.

At most `cap` (20) `unverified` reports land per campus, channel and window;
the rest wait in `spine.intake_overflow`. The door used to seat up to three
waiting rows of any kind in front of whoever arrived, and then to count every
waiting row against her. So a person reporting a fire while places were free
was queued, with no card and no hand-off, behind reports of broken lamps.

The rule these tests hold: the queue's own order also holds at the door
(ruling 378: "Distress never yields"). An emergency is held back by what has
LANDED in the window and by the emergencies that wait on its channel, and by
nothing else. It has no place past the cap (ruling 379 did not choose a
separate limit), and an ordinary report's guaranteed share (ruling 212)
stands.

A test whose docstring begins GUARD is green without the cure too: it holds
what the cure must not move. Every other one was red before it.

Everything runs as `spine_app` on `test_overflow_mark_and_scrub`'s fixture,
through the doors people use. The window is an hour here and is rolled by
moving receipts back, so a slow machine cannot roll it under a test.
Fictional data only (`example.edu`, `555-01xx`).
"""
import json
import pathlib
import sys
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_overflow_mark_and_scrub as overflow  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402

T = db_util.TENANT
CAP = 20  # the shipped number; the cases of #2060 are told in it
WEB, SMS, MAIL = "member_web", "member_sms", "campus_email"


def _fire(tag):
    return f"There is a fire in the fictional {tag} stairwell."


class _Door(overflow._Fixture):
    """The doors, the queue and the readers; it holds no test."""

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.dict(damper.ADMISSION, {
            "unverified_per_window": CAP, "window_seconds": 3600}))
        damper._reset_claim_turns()
        self.addCleanup(damper._reset_claim_turns)
        self.tag = uuid.uuid4().hex[:8]

    # ── arrivals ────────────────────────────────────────────────────────
    def _submit(self, words, *, channel=WEB, conn=None, tier="unverified"):
        return damper.submit_report(
            conn or self.app, tenant_id=T, source_channel=channel,
            reporter_ref=f"r-{uuid.uuid4().hex[:8]}@example.edu",
            verification_tier=tier, content_text=words,
            provenance={"source": channel, "chain": "direct"})["disposition"]

    def _lamps(self, n, *, channel=WEB, name="lamp"):
        """`n` ordinary reports, each with its own words; what each was
        told."""
        return [self._submit(f"The fictional {self.tag} {name} {i} is out.",
                             channel=channel) for i in range(n)]

    def _text(self, words, number="+12015550147"):
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _web(self, words):
        code, body = self._report(words, f"her.{self.tag}@example.edu")
        self.assertEqual(code, 200, body)
        return body

    # ── the state a test stands on ──────────────────────────────────────
    def _all_places_free_and_twenty_lamps_wait(self, channel=WEB):
        told = self._lamps(2 * CAP, channel=channel)
        self.assertEqual(told, ["admitted"] * CAP + ["overflowed"] * CAP)
        self._roll_the_window()
        self.assertEqual(self._state(channel), (0, CAP))

    def _some_places_free(self, places, *, waiting, channel=WEB):
        """`waiting` lamps wait, and the `places` oldest receipts have left
        the window."""
        told = self._lamps(CAP + waiting, channel=channel)
        self.assertEqual(told, ["admitted"] * CAP + ["overflowed"] * waiting)
        self._free(places, channel=channel)
        self.assertEqual(self._state(channel), (CAP - places, waiting))

    def _free(self, places, *, channel=WEB):
        moved = self._own(
            "UPDATE spine.reports SET received_at = received_at - "
            "make_interval(secs => %s) WHERE report_id IN (SELECT report_id "
            "FROM spine.reports WHERE source_channel = %s AND received_at > "
            "now() - make_interval(secs => %s) ORDER BY received_at LIMIT %s)",
            damper.ADMISSION["window_seconds"] * 5, channel,
            damper.ADMISSION["window_seconds"], places)
        self.assertEqual(moved, places)

    def _wait(self, words, *, channel=WEB, conn=None, minutes=0):
        """One report queued through the door while the window is full, so
        its row is the door's own, then aged."""
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            self.assertEqual(self._submit(words, channel=channel, conn=conn),
                             "overflowed")
        self._own("UPDATE spine.intake_overflow SET enqueued_at = enqueued_at"
                  " - make_interval(mins => %s) WHERE "
                  "payload->>'content_text' = %s", minutes, words)

    # ── readers ─────────────────────────────────────────────────────────
    def _state(self, channel=WEB):
        """(landed in the window, waiting) on one channel, read raw."""
        return self._own(
            "SELECT (SELECT count(*) FROM spine.reports WHERE source_channel "
            "= %s AND received_at > now() - make_interval(secs => %s)), "
            "(SELECT count(*) FROM spine.intake_overflow WHERE source_channel"
            " = %s AND drained_at IS NULL)", channel,
            damper.ADMISSION["window_seconds"], channel)[0]

    def _card(self, words):
        """(card_id, overlay, lane, staged literals) of the one report with
        these words."""
        [row] = self._own(
            "SELECT c.card_id::text, c.overlay, r.intake_priority, "
            "ARRAY(SELECT e.literal FROM spine.event_staging e WHERE "
            "e.card_id = c.card_id ORDER BY e.staging_seq) FROM spine.reports"
            " r JOIN spine.cards c USING (tenant_id, card_id) WHERE "
            "r.content_text = %s", words)
        return row

    def _landing_order(self):
        """The words of every landed report, in the order they were sealed."""
        return [w for (w,) in self._own(
            "SELECT r.content_text FROM spine.event_staging e JOIN "
            "spine.reports r USING (tenant_id, card_id) WHERE e.literal = "
            "'report.received' ORDER BY e.staging_seq")]

    def _waiting(self, channel=WEB):
        return [w for (w,) in self._own(
            "SELECT payload->>'content_text' FROM spine.intake_overflow WHERE"
            " source_channel = %s AND drained_at IS NULL ORDER BY enqueued_at",
            channel)]

    def _is_held(self, words):
        card, overlay, lane, sealed = self._card(words)
        self.assertEqual((overlay, lane, sealed),
                         ("engaged", "tripwire_lexicon", ["report.received"]))
        return card


class AnEmergencyTakesAFreePlace(_Door):

    def test_every_place_is_free_and_twenty_ordinary_reports_wait(self):
        """The rush has passed and nothing landed in this window. She is
        admitted, held and told so exactly as on a quiet day; the twenty who
        waited still wait, and the next beat seats nineteen of them."""
        quiet = self._web(_fire("quiet-day"))
        self.assertEqual(quiet["disposition"], "admitted")
        self._is_held(_fire("quiet-day"))
        self._roll_the_window()

        self._all_places_free_and_twenty_lamps_wait()
        words = _fire(self.tag)
        got = self._web(words)
        self.assertEqual(got["disposition"], "admitted", got)
        self.assertEqual(self._is_held(words), got["card_id"])
        self.assertTrue(got["emergency_redirect"])
        self.assertTrue(got["receipt"] and got["render_token"])
        self.assertEqual({k for k, v in got.items() if v},
                         {k for k, v in quiet.items() if v},
                         "she was not answered as on a quiet day")
        self.assertEqual(self._state(), (1, CAP))

        self.assertEqual(worker.drain_tick(self.app, tenant_id=T)["drained"],
                         CAP - 1)
        self.assertEqual(self._state(), (CAP, 1))

    def test_three_places_are_free_and_three_ordinary_reports_wait(self):
        """The issue's case. Three lamps used to take the last three places
        while she stood at the door."""
        self._some_places_free(3, waiting=3)
        words = _fire(self.tag)
        got = self._web(words)
        self.assertEqual(got["disposition"], "admitted", got)
        self._is_held(words)
        self.assertEqual(self._state(), (CAP - 2, 3))
        worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(self._state(), (CAP, 1))

    def test_the_waiting_reports_are_on_another_channel(self):
        """The half of #1202 and #1614 an emergency met: the campus's whole
        backlog held her back on a channel where nothing had happened, so a
        text about a fire was queued behind waiting web reports. The cap is
        each channel's own, so neither the lamps nor the emergencies that
        wait on another one stand in front of her."""
        for busy, hers, arrives in ((MAIL, WEB, self._web),
                                    (WEB, SMS, self._text)):
            with self.subTest(busy=busy, hers=hers):
                self._roll_the_window()
                self._own("DELETE FROM spine.intake_overflow")
                self._lamps(CAP, channel=busy, name=f"{busy} lamp")
                for i in range(CAP):
                    self._submit(_fire(f"{self.tag} {busy} {i}"),
                                 channel=busy)
                self._lamps(CAP, channel=busy, name=f"{busy} door")
                self.assertEqual((self._state(busy), self._state(hers)),
                                 ((CAP, 2 * CAP), (0, 0)))
                words = _fire(f"{self.tag} {hers} own")
                self.assertEqual(arrives(words)["disposition"], "admitted")
                self._is_held(words)
                self.assertEqual((self._state(busy), self._state(hers)),
                                 ((CAP, 2 * CAP), (1, 0)))

    def test_a_text_with_a_reserved_word_and_one_with_a_danger_phrase(self):
        """Ruling 127's two kinds of texted emergency, in both cases of the
        issue: the same hold, and the reply says received, not queued."""
        for words in ("SOS", _fire(self.tag)):
            for case, arrange in (
                    ("the rush has passed", lambda: self.
                     _all_places_free_and_twenty_lamps_wait(SMS)),
                    ("three places free", lambda: self.
                     _some_places_free(3, waiting=3, channel=SMS))):
                with self.subTest(words=words, case=case):
                    self._roll_the_window()
                    self._own("DELETE FROM spine.intake_overflow")
                    self._own("DELETE FROM intake_meta.content_keys")
                    self._own("DELETE FROM spine.reports WHERE content_text "
                              "= %s", words)
                    arrange()
                    landed, waiting = self._state(SMS)
                    got = self._text(words)
                    self.assertEqual(got["disposition"], "admitted", got)
                    self.assertTrue(got["emergency_redirect"])
                    self.assertTrue(got["reply"].endswith(
                        "Your report was received."), got["reply"])
                    self._is_held(words)
                    self.assertEqual(self._state(SMS), (landed + 1, waiting))

    def test_a_readmitted_emergency_lands_is_sealed_and_its_copy_is_cut(self):
        """`readmit_quarantined` enters through the same door, so it is cured
        with it: the named human's reversal is sealed and the quarantine's
        copy of her words is cut (ruling 174), which only `admitted` does."""
        words = _fire(self.tag)
        self._wait(words)
        with mock.patch.object(damper, "intake_report",
                               side_effect=ValueError("the fixture's refusal")):
            worker.drain_tick(self.app, tenant_id=T)
        [(qid, before)] = self._own(
            "SELECT quarantine_id::text, staging_row::text FROM "
            "spine.staging_quarantine")
        self.assertIn(words, before)

        self._some_places_free(3, waiting=3)
        out = damper.readmit_quarantined(
            self.app, tenant_id=T, quarantine_id=qid,
            operator_ref="dean-rivera", reason="the refusal was wrong")
        self.assertEqual(out["disposition"], "admitted", out)
        card, overlay, lane, sealed = self._card(words)
        self.assertEqual((overlay, lane), ("engaged", "tripwire_lexicon"))
        self.assertEqual(sealed, ["report.received", "quarantine.readmitted"])
        self.assertEqual(card, out["card_id"])
        [(copy,)] = self._own("SELECT staging_row FROM "
                              "spine.staging_quarantine")
        self.assertEqual(copy["payload"], {"source_channel": WEB})
        self.assertNotIn(self.tag, json.dumps(copy))
        self.assertEqual(self._state(), (CAP - 2, 3))

    def test_a_waiting_emergency_that_cannot_land_costs_her_no_place(self):
        """The poisoned row. It is dead-lettered beside her arrival, as any
        poison is, and no lamp takes the place it left."""
        self._some_places_free(3, waiting=3)
        poison = _fire(f"{self.tag} poisoned")
        self._wait(poison)
        real = damper.intake_report

        def refuses_the_poison(conn, **kw):
            if kw["content_text"] == poison:
                raise ValueError("the fixture's refusal")
            return real(conn, **kw)
        with mock.patch.object(damper, "intake_report", refuses_the_poison):
            self.assertEqual(self._submit(_fire(self.tag)), "admitted")
        self.assertEqual(self._state(), (CAP - 2, 3))
        [(letter, _reason)] = self._dead_letters()
        self.assertEqual(letter["payload"]["content_text"], poison)

    def test_a_right_the_role_lacks_costs_her_no_place(self):
        """The drain beside her is refused (its claim needs UPDATE on the
        queue). She still takes the free place, and nothing is filed as
        poison."""
        self._all_places_free_and_twenty_lamps_wait()
        self._revoke("REVOKE UPDATE ON spine.intake_overflow FROM spine_app",
                     "GRANT UPDATE ON spine.intake_overflow TO spine_app")
        with self.assertLogs(damper.__name__, "WARNING") as logged:
            self.assertEqual(self._submit(_fire(self.tag)), "admitted")
        self.assertEqual(len(logged.output), 1, logged.output)
        self._is_held(_fire(self.tag))
        self.assertEqual(self._state(), (1, CAP))
        self.assertEqual(self._dead_letters(), [])

    def test_two_at_once_and_one_place(self):
        """Two emergencies on two connections, one free place, one lamp
        waiting. The second is held at the channel's lock until the first
        has committed, so one lands, one is queued, and never 21."""
        self._some_places_free(1, waiting=1)
        first, second = self._fresh(), self._fresh()
        told = []
        other = threading.Thread(target=lambda: told.append(self._submit(
            _fire(f"{self.tag} second"), conn=second)))
        with first.transaction():
            self.assertEqual(self._submit(_fire(f"{self.tag} first"),
                                          conn=first), "admitted")
            other.start()
            self._until_it_waits_for_the_lock(second)
        other.join(60)
        self.assertEqual(told, ["overflowed"])
        self.assertEqual(self._state(), (CAP, 2))
        self._is_held(_fire(f"{self.tag} first"))

    def test_an_emergency_spends_no_ordinary_turn(self):
        """Ruling 212's turn is the ordinary report's. An emergency that
        arrives between two drains leaves it where it stood, so the report
        that waited longest is still the next one."""
        oldest = f"The fictional {self.tag} gate has been stuck for hours."
        self._wait(oldest, minutes=120)
        for i in range(3):
            self._wait(f"Kapı {i} açılmıyor lütfen yardım edin kampüste",
                       minutes=60 - i)
        damper.drain_overflow(self.app, tenant_id=T, source_channel=WEB,
                              limit=1)
        self.assertTrue(damper._is_overdue_turn(T, WEB))
        self.assertNotIn(oldest, self._landing_order())
        self.assertEqual(self._submit(_fire(self.tag)), "admitted")
        self.assertTrue(damper._is_overdue_turn(T, WEB))
        self.assertIn(oldest, self._waiting())
        damper.drain_overflow(self.app, tenant_id=T, source_channel=WEB,
                              limit=1)
        self.assertEqual(self._landing_order()[-1], oldest)

    # ── guards ──────────────────────────────────────────────────────────
    def test_sixty_emergencies_in_one_window_land_twenty(self):
        """GUARD. No separate limit for distress (ruling 379): the cap is the
        cap. Whoever finds the window full is queued and told so at once with
        the emergency words, and the next drain takes the emergencies first,
        oldest first, before a lamp that waited longer."""
        fires = [_fire(f"{self.tag} {i}") for i in range(3 * CAP)]
        told = [self._submit(w) for w in fires[:-1]]
        lamp = f"The fictional {self.tag} lamp waited longest."
        self._wait(lamp, minutes=30)
        got = self._web(fires[-1])
        self.assertEqual(told, ["admitted"] * CAP
                         + ["overflowed"] * (2 * CAP - 1))
        self.assertEqual((got["disposition"], got["emergency_redirect"]),
                         ("queued", True))
        self.assertFalse(got.get("receipt") or got.get("card_id"))
        self.assertEqual(self._state(), (CAP, 2 * CAP + 1))
        self._roll_the_window()
        self.assertEqual(worker.drain_tick(self.app, tenant_id=T)["drained"],
                         CAP)
        self.assertEqual(self._landing_order(), fires[:2 * CAP])

    def test_those_who_wait_already_are_landed_before_her(self):
        """GUARD. An emergency passes the lamps and never another emergency:
        the waiting ones land first, in their order, then she does."""
        first, then, hers = (_fire(f"{self.tag} {n}")
                             for n in ("first", "then", "hers"))
        self._wait(f"The fictional {self.tag} lamp is out.", minutes=30)
        self._wait(first, minutes=20)
        self._wait(then, minutes=10)
        self.assertEqual(self._submit(hers), "admitted")
        order = self._landing_order()
        self.assertEqual([w for w in order if w in (first, then, hers)],
                         [first, then, hers])

    def test_those_who_wait_already_count_against_her(self):
        """GUARD. Four emergencies wait and four places are free. The drain
        beside her carries three, the fourth is owed the last place, and she
        is queued behind it."""
        self._some_places_free(4, waiting=0)
        waiting = [_fire(f"{self.tag} {i}") for i in range(4)]
        for i, words in enumerate(waiting):
            self._wait(words, minutes=20 - i)
        hers = _fire(f"{self.tag} hers")
        self.assertEqual(self._submit(hers), "overflowed")
        self.assertEqual(self._waiting(), [waiting[3], hers])
        worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(self._landing_order()[-4:], waiting)
        self.assertEqual(self._state(), (CAP, 1))

    def test_an_emergency_no_claim_can_take_is_still_owed_its_place(self):
        """GUARD. One place is free and an emergency waits that the drain
        beside her skips: another connection holds its row, or it is
        deferred. It counts against her, so when it lands the window holds
        20 and not 21."""
        self._some_places_free(1, waiting=0)
        stuck = _fire(f"{self.tag} stuck")
        self._wait(stuck, minutes=20)
        holder = self._fresh()
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.intake_overflow WHERE "
                           "drained_at IS NULL FOR UPDATE")
            self.assertEqual(self._submit(_fire(f"{self.tag} hers")),
                             "overflowed")
        worker.drain_tick(self.app, tenant_id=T)
        self.assertEqual(self._landing_order()[-1], stuck)
        self.assertEqual(self._state(), (CAP, 1))

        self._free(1)
        self._own("DELETE FROM spine.intake_overflow")
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority,"
            " not_before) VALUES (%s, %s, 'tripwire_lexicon', now() + "
            "interval '1 hour')", T, json.dumps({
                "source_channel": WEB, "content_text": stuck}))
        self.assertEqual(self._submit(_fire(f"{self.tag} later")),
                         "overflowed")
        self.assertEqual(self._state(), (CAP - 1, 2))

    def test_an_ordinary_arrival_keeps_the_guaranteed_share(self):
        """GUARD (ruling 212). No emergency waits, an ordinary report
        arrives: the drain beside it alternates between the law's order and
        the report that has waited longest, and the backlog still holds the
        arrival itself back."""
        oldest = f"The fictional {self.tag} gate has been stuck for hours."
        self._wait(oldest, minutes=120)
        lep = [f"Kapı {i} açılmıyor lütfen yardım edin kampüste"
               for i in range(CAP)]
        for i, words in enumerate(lep):
            self._wait(words, minutes=60 - i)
        self.assertEqual(self._submit(f"The fictional {self.tag} lamp."),
                         "overflowed")
        self.assertEqual(self._landing_order(), [lep[0], oldest, lep[1]])

    def test_a_verified_emergency_still_carries_the_queue_forward(self):
        """GUARD. A verified arrival is never queued, so nothing waits in
        front of it, and the drain beside it is the usual one."""
        self._all_places_free_and_twenty_lamps_wait()
        self.assertEqual(self._submit(_fire(self.tag), tier="operator"),
                         "admitted")
        self.assertEqual(self._waiting()[0],
                         f"The fictional {self.tag} lamp {CAP + 3} is out.")

    def test_who_waits_is_read_at_the_head_of_the_queue(self):
        """The count behind her decision is bounded: with thousands of lamps
        waiting it reads at most `cap` rows, from 0141's index, as the role
        whose row security keeps a lane filter out of that index."""
        self._own(
            "INSERT INTO spine.intake_overflow (tenant_id, payload) SELECT "
            "%s, jsonb_build_object('source_channel', 'member_web', "
            "'content_text', 'Fictional lamp ' || g) FROM "
            "generate_series(1, 5000) g", T)
        self._own("ANALYZE spine.intake_overflow")
        (plan,) = self.app.execute(
            "EXPLAIN (ANALYZE, FORMAT JSON) "
            + damper._DISTRESS_WAITING_COUNT_SQL, (T, WEB, CAP)).fetchone()
        nodes, reads = [plan[0]["Plan"]], []
        while nodes:
            node = nodes.pop()
            nodes += node.get("Plans", [])
            if "Relation Name" in node:
                reads.append((node.get("Index Name"), node["Actual Rows"],
                              node.get("Rows Removed by Filter", 0)))
        self.assertEqual(reads, [
            ("intake_overflow_waiting_claim_by_channel", CAP, 0)])

    # ── two connections ─────────────────────────────────────────────────
    def _fresh(self):
        conn = self._app_conn(T)
        self.addCleanup(conn.close)
        return conn

    def _until_it_waits_for_the_lock(self, conn):
        pid = conn.info.backend_pid
        deadline = time.monotonic() + 60
        while not self._own("SELECT 1 FROM pg_locks WHERE pid = %s AND "
                            "locktype = 'advisory' AND NOT granted", pid):
            self.assertLess(time.monotonic(), deadline,
                            "the second arrival never waited for the first")
            time.sleep(0.02)


class TheHandOffFollows(_Door):
    """Its own class, so its own database: an episode is never deleted, and
    `_Fixture.setUp` empties the cards an episode names."""

    def test_the_safety_desk_hears_of_a_web_and_a_texted_emergency(self):
        """What the free place is for. Twenty lamps wait and the window is
        empty. The web reporter's page shows her the emergency words and
        confirms them; the text needs no page. The next beat opens one
        hand-off for each, as it does for any admitted emergency."""
        self._all_places_free_and_twenty_lamps_wait()
        words = _fire(self.tag)
        got = self._web(words)
        self.assertEqual(got["disposition"], "admitted", got)
        r = self.client.post(
            f"/api/reports/{got['report_id']}/deflection-rendered",
            json={"render_token": got["render_token"]})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._text("SOS")["disposition"], "admitted")
        cards = {self._card(words)[0], self._card("SOS")[0]}
        beat = handoff.sweep(self.app, tenant_id=T, fake=None,
                             claimant="fictional-beat")
        self.assertEqual((beat["discovered"], beat["failures"]), (2, []))
        self.assertEqual({c for (c,) in self._own(
            "SELECT card_id::text FROM spine.emergency_handoffs")}, cards)


if __name__ == "__main__":
    unittest.main()
