"""A web report opens one connection and asks for each thing once.

The door named the campus only after being told that there was none, counted
the window a second time where nothing had waited, and then opened a second
connection for one answer about the breaker. Whoever sends a report waits for
each of these.

A test whose docstring begins GUARD holds what the shorter way must not move,
and names the shortcut that turns it red. It was green before the change too,
unless it needs a name that only the change brought. Every other one was red.

The class about a silent line was red before the door gave the lent connection
a second to answer: she waited until the operating system gave the line up.

Everything runs as `spine_app` through the doors people use, on
`test_emergency_takes_a_free_place`'s fixture. Fictional data only.
"""
import json
import os
import threading
import time
import unittest
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine import access
from packages.spine.api import app as api
from packages.spine.intake import damper
from packages.spine.tests import test_breaker_kept_connection as kept
from packages.spine.tests import test_emergency_takes_a_free_place as places
from packages.spine.understand.health_store import health_provider

CAP = 3  # so that a full window takes three reports and not twenty
LANDED = damper._ADMISSION_COUNT_SQL


def _counts(sent):
    """How often the window was counted: an emergency's count is one
    statement, everybody else's begins with this one."""
    return sum(LANDED in query for query in sent)


class _Counted(places._Door):
    """The doors, with every statement of the product's own connections."""

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.object(places, "CAP", CAP))
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": CAP}))
        self.addCleanup(self._breaker, open_=False)
        self._breaker(open_=False)

    def _breaker(self, *, open_):
        self._own("INSERT INTO spine.provider_health (provider, opened_at) "
                  "VALUES (%s, CASE WHEN %s THEN now() END) ON CONFLICT "
                  "(provider) DO UPDATE SET opened_at = EXCLUDED.opened_at",
                  health_provider(self.owner), open_)

    def _asked(self, act):
        """(what `act` returned, the connections it opened, the statements
        they sent, the statements that were refused)."""
        opened, sent, refused = [], [], []
        connect, execute = psycopg.connect, psycopg.Cursor.execute

        def connecting(*a, **kw):
            conn = connect(*a, **kw)
            opened.append(conn)
            return conn

        def executing(cur, query, params=None, **kw):
            if any(cur.connection is c for c in opened):
                sent.append(str(query))
            try:
                return execute(cur, query, params, **kw)
            except psycopg.Error:
                refused.append(str(query))
                raise
        with mock.patch.object(psycopg, "connect", connecting), \
                mock.patch.object(psycopg.Cursor, "execute", executing):
            got = act()
        return got, opened, sent, refused

    def _poison(self):
        """A row that waits on the web door and can never land."""
        self._own("INSERT INTO spine.intake_overflow (tenant_id, payload) "
                  "VALUES (%s, '{\"source_channel\": \"member_web\"}')",
                  places.T)


class WhatAReportCosts(_Counted):

    def test_a_web_report_with_nothing_waiting(self):
        """One connection. The campus is named once and the window counted
        once."""
        got, opened, sent, refused = self._asked(
            lambda: self._web(f"The fictional {self.tag} lamp is out."))
        self.assertEqual((got["disposition"], got["safety_line_elevated"]),
                         ("admitted", False))
        self.assertEqual(len(opened), 1, "a second connection was opened")
        self.assertTrue(opened[0].closed)
        self.assertEqual(
            sum("set_config('app.tenant_id'" in q for q in sent), 1)
        self.assertEqual(_counts(sent), 1, "the window was counted again")
        self.assertEqual(refused, [])

    def test_a_text_and_a_report_past_the_cap(self):
        """The same count on the other door, and for whoever is queued."""
        got, opened, sent, _ = self._asked(
            lambda: self._text(f"The fictional {self.tag} gate is stuck."))
        self.assertEqual(got["disposition"], "admitted")
        self.assertEqual((len(opened), _counts(sent)), (1, 1))

        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            got, opened, sent, _ = self._asked(
                lambda: self._web(f"The fictional {self.tag} door squeaks."))
        self.assertEqual(got["disposition"], "queued")
        self.assertEqual((len(opened), _counts(sent)), (1, 1))
        self.assertEqual(self._state(), (0, 1))


class ARowThatWaitedIsCountedAgain(_Counted):

    def test_a_poisoned_row_does_not_cost_her_the_last_place(self):
        """GUARD. One place is free and the one row that waits cannot land.
        It is dead-lettered beside her arrival, and she takes the place. The
        drain reports nothing for such a row, so "it returned nothing" may
        not stand in for "nothing waited". Red when the first count stands."""
        self._some_places_free(1, waiting=0)
        self._poison()
        got, _, sent, _ = self._asked(
            lambda: self._web(f"The fictional {self.tag} lamp is out."))
        self.assertEqual(got["disposition"], "admitted")
        self.assertEqual(self._state(), (CAP, 0))
        self.assertEqual(len(self._dead_letters()), 1)
        self.assertEqual(_counts(sent), 2)

    def test_an_emergency_that_waited_takes_the_last_place_before_her(self):
        """GUARD. One place, one emergency waiting, one arriving. The first
        lands beside her arrival, so the window is full and she is queued:
        3 and never 4. Red when the first count stands."""
        self._some_places_free(1, waiting=0)
        first, hers = (places._fire(f"{self.tag} {n}")
                       for n in ("first", "hers"))
        self._wait(first, minutes=20)
        got, _, sent, _ = self._asked(lambda: self._web(hers))
        self.assertEqual((got["disposition"], got["emergency_redirect"]),
                         ("queued", True))
        self.assertEqual(self._state(), (CAP, 1))
        self.assertEqual(self._landing_order()[-1], first)
        self.assertEqual(self._waiting(), [hers])
        self.assertEqual(_counts(sent), 2)

    def test_a_good_and_a_poisoned_row_beside_an_ordinary_report(self):
        """GUARD. Both leave the queue beside her arrival, the good one lands
        first, and she lands after it. Red when the first count stands."""
        waited = f"The fictional {self.tag} clock stopped."
        self._wait(waited, minutes=20)
        self._poison()
        hers = f"The fictional {self.tag} rail is loose."
        got, _, sent, _ = self._asked(lambda: self._web(hers))
        self.assertEqual(got["disposition"], "admitted")
        self.assertEqual(self._landing_order()[-2:], [waited, hers])
        self.assertEqual((self._state(), len(self._dead_letters())),
                         ((2, 0), 1))
        self.assertEqual(_counts(sent), 2)

    def test_a_right_the_role_lacks_still_costs_her_nothing(self):
        """GUARD. The drain beside her is refused with a row waiting. She
        lands, the row keeps its words, and the window is counted again. Red
        when the first count stands."""
        waited = f"The fictional {self.tag} clock stopped."
        self._wait(waited, minutes=20)
        self._revoke("REVOKE UPDATE ON spine.intake_overflow FROM spine_app",
                     "GRANT UPDATE ON spine.intake_overflow TO spine_app")
        with self.assertLogs(damper.__name__, "WARNING"):
            got, _, sent, _ = self._asked(
                lambda: self._web(f"The fictional {self.tag} rail is loose."))
        self.assertEqual(got["disposition"], "admitted")
        self.assertEqual((self._state(), self._waiting()), ((1, 1), [waited]))
        self.assertEqual(_counts(sent), 2)


class TheFirstCountStandsOnlyWhereItIsHers(_Counted):
    """The door counts once for the drain and once for her place. The first
    count answers both only where nothing waits that the drain could take,
    where it is the count her lane is held to, and under the lock that keeps
    every other arrival on her channel out."""

    def test_an_emergency_passes_waiting_lamps_with_one_count(self):
        """No emergency waits, so the drain beside her takes nothing and the
        first count stands. The lamps wait on, and the ordinary report's turn
        stays where it stood."""
        lamps = [f"The fictional {self.tag} lamp {n} is out." for n in "ab"]
        for minutes, words in zip((20, 10), lamps):
            self._wait(words, minutes=minutes)
        damper._set_overdue_turn(places.T, places.WEB, True)
        got, _, sent, _ = self._asked(
            lambda: self._web(places._fire(self.tag)))
        self.assertEqual(got["disposition"], "admitted")
        self.assertEqual(_counts(sent), 1)
        self.assertEqual((self._state(), self._waiting()), ((1, 2), lamps))
        self.assertTrue(damper._is_overdue_turn(places.T, places.WEB))

    def test_an_emergency_behind_a_full_cap_of_older_lamps_is_seen(self):
        """GUARD. One place, an emergency waiting behind a full cap of older
        lamps, one arriving. The one that waited lands and she is queued. Red
        when the first count looks at the oldest rows only."""
        self._some_places_free(1, waiting=CAP)
        first, hers = (places._fire(f"{self.tag} {n}")
                       for n in ("first", "hers"))
        self._wait(first)
        self.assertEqual(self._web(hers)["disposition"], "queued")
        self.assertEqual(self._landing_order()[-1], first)
        self.assertEqual(self._waiting()[-1], hers)

    def test_a_reserved_word_is_an_emergency_on_a_text_only(self):
        """GUARD (ruling 127). One place is free and a lamp waits on the web.
        "SOS" typed into the web form is no emergency: the lamp goes first.
        The same word by text is one, and no web report stands before it. Red
        when the first count takes the word for an emergency everywhere."""
        self._some_places_free(1, waiting=0)
        lamp = f"The fictional {self.tag} lamp is out."
        self._wait(lamp, minutes=20)
        self.assertEqual(self._web("SOS")["disposition"], "queued")
        self.assertEqual(self._landing_order()[-1], lamp)
        self.assertEqual(self._text("SOS")["disposition"], "admitted")

    def test_a_count_that_is_handed_on_is_the_one_her_lane_is_held_to(self):
        """GUARD. Every kind of arrival beside every kind of waiting row: what
        the door hands on is what `has_room` would have counted itself, and it
        hands nothing on where a row waited that counts against her. Red when
        the first count asks another lane's question."""
        real, seen = damper.has_room, []

        def asked(conn, *, counted=None, **kw):
            seen.append((counted, damper.window_counts(
                conn, tenant_id=kw["tenant_id"],
                source_channel=kw["source_channel"],
                distress_only=kw["priority"] == "tripwire_lexicon")))
            return real(conn, counted=counted, **kw)
        self.enterContext(mock.patch.object(damper, "has_room", asked))
        lamp, fire = "The fictional clock stopped.", places._fire("north")
        waits = (None, (lamp, places.WEB), (lamp, places.MAIL),
                 (fire, places.WEB), (fire, places.SMS))
        arrivals = [("The fictional gate is stuck.", places.WEB),
                    ("SOS", places.WEB), (places._fire("south"), places.WEB),
                    ("The fictional gate is stuck.", places.SMS),
                    ("SOS", places.SMS)]
        handed = 0
        for wait in waits:
            for words, channel in arrivals:
                with self.subTest(waits=wait, arrives=words, on=channel):
                    self._roll_the_window()
                    self._own("DELETE FROM intake_meta.content_keys")
                    self._own("DELETE FROM spine.intake_overflow")
                    if wait:
                        self._own(
                            "INSERT INTO spine.intake_overflow (tenant_id, "
                            "payload, priority, not_before) VALUES (%s, %s, "
                            "%s, now() + interval '1 hour')", places.T,
                            json.dumps({"source_channel": wait[1],
                                        "content_text": wait[0]}),
                            damper.priority_of(wait[0],
                                               source_channel=wait[1]))
                    seen.clear()
                    self._submit(words, channel=channel)
                    [(counted, own)] = seen
                    self.assertEqual(counted, None if own[1] else own)
                    handed += counted is not None
        # nothing waits: all five. A lamp waits, on either channel: the two
        # emergencies. An emergency waits: the one on the other channel.
        self.assertEqual(handed, 5 + 2 * 2 + 2 * 1)

    def test_two_at_once_one_place_and_nothing_waits(self):
        """GUARD. The second waits for the channel's lock until the first has
        committed, and only then is the window counted: one lands, one is
        queued. Red when the count is made before the lock is held."""
        for name, words in (("lamp", "The fictional {} lamp is out."),
                            ("fire", places._fire("{}"))):
            with self.subTest(name):
                self._roll_the_window()
                self._own("DELETE FROM spine.intake_overflow")
                self._some_places_free(1, waiting=0)
                first, second = self._fresh(), self._fresh()
                told = []
                other = threading.Thread(target=lambda: told.append(
                    self._submit(words.format(f"{self.tag} second"),
                                 conn=second)))
                with first.transaction():
                    self.assertEqual(self._submit(
                        words.format(f"{self.tag} first"), conn=first),
                        "admitted")
                    other.start()
                    places.AnEmergencyTakesAFreePlace \
                        ._until_it_waits_for_the_lock(self, second)
                other.join(60)
                self.assertEqual(told, ["overflowed"])
                self.assertEqual(self._state(), (CAP, 1))

    def test_a_count_that_is_none_is_refused(self):
        """Two whole numbers, none negative, or nothing: anything else is
        refused before anything is read."""
        conn = self._fresh(cursor_factory=mock.Mock(
            side_effect=AssertionError("something was read")))
        for wrong in ((), (0,), (0, 0, 0), [0, 0], (0, -1), (-1, 0), (0, 0.0),
                      (True, 0), (0, None), ("0", 0), 0, False, "00"):
            with self.subTest(wrong=wrong), \
                    self.assertRaisesRegex(ValueError, "counted"):
                damper.has_room(conn, tenant_id=places.T,
                                source_channel=places.WEB,
                                priority="normal", counted=wrong)


    def test_a_missing_right_is_told_before_anything_waits(self):
        """GUARD. The drain needs a right on the queue, and its refusal is
        the line in the log that tells of the missing one. It comes with the
        first report, not only once somebody waits. Red when the drain is
        left out because the queue is empty."""
        self._revoke("REVOKE UPDATE ON spine.intake_overflow FROM spine_app",
                     "GRANT UPDATE ON spine.intake_overflow TO spine_app")
        for words in (f"The fictional {self.tag} rail is loose.",
                      places._fire(self.tag)):
            with self.subTest(words), \
                    self.assertLogs(damper.__name__, "WARNING") as logged:
                self.assertEqual(self._web(words)["disposition"], "admitted")
            self.assertEqual(len(logged.output), 1, logged.output)


class TheBreakerIsReadAfterHerReportIsSaved(_Counted):

    def _when_the_breaker_is_read(self, see):
        """Call `see(conn)` just before the door's first read of the breaker."""
        real, seen = api.health_provider, []

        def reading(conn):
            if not seen:
                seen.append(see(conn))
            return real(conn)
        self.enterContext(mock.patch.object(api, "health_provider", reading))
        return seen

    def test_it_is_saved_and_the_lock_is_free_and_no_campus_is_named(self):
        """GUARD. By then another connection reads her report, nobody waits
        for the channel's lock, and the campus's name has gone with her
        transaction (ARCHITECTURE.md 7.2). Red when the read moves into the
        transaction, or the name is set for the session."""
        words = f"The fictional {self.tag} lamp is out."

        def see(conn):
            pid = conn.info.backend_pid
            return (self._reports_saying(words), self._own(
                "SELECT count(*) FROM pg_locks WHERE pid = %s AND locktype = "
                "'advisory'", pid)[0][0], conn.execute(
                    "SELECT spine.current_tenant()").fetchone()[0])
        seen = self._when_the_breaker_is_read(see)
        self.assertEqual(self._web(words)["disposition"], "admitted")
        self.assertEqual(seen, [(1, 0, None)])

    def test_the_server_ends_the_connection_before_it_is_read(self):
        """Her report is saved and the connection ends before the breaker is
        read. The door asks again on a new one, so she is told what
        the breaker says and not what a lost connection leaves open. Red when
        the lost connection's answer stands."""
        for open_ in (False, True):
            with self.subTest(breaker_open=open_):
                self._breaker(open_=open_)
                words = f"The fictional {self.tag} lamp {open_} is out."
                seen = self._when_the_breaker_is_read(
                    lambda conn: self._own(
                        "SELECT pg_terminate_backend(%s, 5000)",
                        conn.info.backend_pid))
                got, opened, _, _ = self._asked(lambda: self._web(words))
                self.assertEqual(seen, [[(True,)]])
                self.assertEqual((got["disposition"],
                                  got["safety_line_elevated"]),
                                 ("admitted", open_))
                self.assertEqual((self._reports_saying(words), len(opened)),
                                 (1, 2))

    def test_an_open_breaker_is_asked_once(self):
        """The crisis line leads because the breaker is open, not because a
        connection was lost: one connection answers it."""
        self._breaker(open_=True)
        got, opened, _, _ = self._asked(
            lambda: self._web(f"The fictional {self.tag} lamp is out."))
        self.assertEqual((got["safety_line_elevated"], len(opened)), (True, 1))


class ASilentLineDoesNotHoldHerAnswer(_Counted):
    """Her report is saved, and then the line of her connection falls silent
    without closing. A new connection is served."""

    def setUp(self):
        super().setUp()
        self.line = kept.Forwarder()
        self.addCleanup(self.line.cut)
        self.enterContext(mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": make_conninfo(
                os.environ["SPINE_DATABASE_URL"], host="127.0.0.1",
                port=self.line.port, sslmode="disable",
                gssencmode="disable")}))

    def _silent_at(self, question):
        """The line falls silent before that question about the breaker, of
        those the door asks once her report is saved."""
        ask, wait, asked = api._safety_line_elevated, psycopg.Connection.wait, []

        def waiting(conn, *a, **kw):
            asked.append(None)
            if len(asked) == question:
                self.line.silence()
            return wait(conn, *a, **kw)

        def asking():
            with mock.patch.object(psycopg.Connection, "wait", waiting):
                return ask()
        return mock.patch.object(api, "_safety_line_elevated", asking)

    def _told(self, words):
        """What she is told, or nothing while she is held."""
        told = []
        waits = threading.Thread(target=lambda: told.append(self._web(words)),
                                 daemon=True)
        waits.start()
        waits.join(kept.SOON)
        held = waits.is_alive()
        self.line.cut()
        waits.join(kept.SOON)
        self.assertFalse(held, "she was held on a silent line")
        return told[0]

    def _served_when_silent_at(self, question):
        """She has her answer with the emergency redirect and what the breaker
        says; her report is saved once."""
        fire = places._fire(self.tag)
        with self._silent_at(question):
            got, opened, _, _ = self._asked(lambda: self._told(fire))
        self.assertTrue(self.line.swallowed.is_set(), "nothing fell silent")
        self.assertEqual((got["disposition"], got["emergency_redirect"],
                          got["safety_line_elevated"]),
                         ("admitted", True, False))
        self.assertEqual((self._reports_saying(fire), len(opened)), (1, 2))
        self.assertTrue(all(conn.closed for conn in opened))

    def test_as_the_door_begins_to_ask(self):
        self._served_when_silent_at(1)

    def test_at_the_question_which_provider_is_asked(self):
        self._served_when_silent_at(2)

    def test_at_the_question_about_the_breaker(self):
        self._served_when_silent_at(3)

    def test_at_the_end_of_the_reading(self):
        self._served_when_silent_at(4)

    def test_the_limit_is_for_the_whole_reading(self):
        """No answer takes that long, the four together do. She waits for the
        lent connection once, not once for each question."""
        wait, each = psycopg.Connection.wait, access.LENT_ANSWER_SECONDS * 0.4

        def slowly(conn, *a, **kw):
            if "wait" in vars(conn):  # only while the limit is on it
                time.sleep(each)
            return wait(conn, *a, **kw)
        with mock.patch.object(psycopg.Connection, "wait", slowly):
            got, opened, _, _ = self._asked(
                lambda: self._web(f"The fictional {self.tag} lamp is out."))
        self.assertEqual((got["safety_line_elevated"], len(opened)),
                         (False, 2))

    def test_a_database_that_is_merely_slow_does_nothing_twice(self):
        """GUARD. Every answer comes later than the door waits for it. The
        breaker is read on a new connection, which has no limit; her report is
        saved once. Red when the second reading is limited too."""
        self._breaker(open_=False)
        fire = places._fire(self.tag)
        with mock.patch.object(access, "LENT_ANSWER_SECONDS", 0):
            got, opened, _, _ = self._asked(lambda: self._web(fire))
        self.assertEqual((got["disposition"], got["emergency_redirect"],
                          got["safety_line_elevated"]),
                         ("admitted", True, False))
        self.assertEqual((self._reports_saying(fire), len(opened)), (1, 2))


class TheCampusIsStillProved(_Counted):

    def test_a_name_that_did_not_take_never_reaches_the_intake(self):
        """GUARD. The door names the campus without asking first, and still
        proves it before the intake sees her words. Red when the proof is
        dropped with the first question."""
        execute = psycopg.Cursor.execute

        def unnamed(cur, query, params=None, **kw):
            if "set_config('app.tenant_id'" in str(query):
                query, params = "SELECT 1", None
            return execute(cur, query, params, **kw)
        with mock.patch.object(api, "submit_report") as intake, \
                mock.patch.object(psycopg.Cursor, "execute", unnamed):
            code, _ = self._report("Fictional words.", None)
        self.assertEqual(code, 500)
        intake.assert_not_called()


if __name__ == "__main__":
    unittest.main()
