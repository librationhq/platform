"""ONE FAILING CARD DOES NOT STOP THE OTHERS in the clocks over waiting
(`escalation.sweep_stale`).

A card that cannot be escalated must not keep the campus from hearing of the
next one, on this pass and on every pass after it.

HOW IT CAN FAIL, each held here on a real server as `spine_app`:
  E1  a card that fails ends its list, or the clocks behind that list, or
      keeps the page about another card back.
  E2  the failure is told to nobody.
  E3  a failed card stays half written, or takes a neighbour's work with it.
  E4  a sick database is asked again for every card of a long list, or three
      cards that merely fail hide everything behind them.
  E5  a dead connection or a stop is not heard until the list is through.
  E6  a pass in which nothing fails asks the database for more than counted
      here, or writes for a clock that is open already.
  E7  an error about one card ends the whole beat, or one about the whole
      database does not.
  E8  a card is told as its list read, not as it is at its turn; or one that
      is overdue still is told to nobody; or an answer is undone by an attempt
      made before it, or outlasts one made after its task.

The refusals are the server's own: a lock another session holds, a card that
is closed meanwhile, and a trigger on this class's own database that raises
the SQLSTATE a session asks for. No guard of the product is ever switched
off here, and the class fails if one ends in another mode than it began in.
Every record is fictional.
"""
import json
import logging
import time
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from functools import partial
from unittest import mock

import psycopg

from packages.spine import escalation, work, worker
from packages.spine.api.session import WitnessedOperator
from packages.spine.assign.store import assign_card
from packages.spine.notify.lifecycle import withdraw_notice
from packages.spine.route.apply import commit_action, override
from packages.spine.tenancy import TenancyContextError
from packages.spine.tests import db_util
from packages.spine.triage import handoff, release

#: The six clocks of the stale sweep, in the order it asks them, each with
#: its count in the sweep's report.
CLOCKS = {"notice_draft": "notice_tasks",
          "card_waiting_triage_review": "card_tasks",
          "assignment_ack": "ack_tasks",
          "card_waiting_owner_assigned": "routed_tasks",
          "handoff_unconfirmed": "handoff_tasks",
          "handoff_unpaged": "handoff_tasks"}
#: Those with a part in it where somebody is on call: the last clock opens a
#: task only where nobody can be paged.
ON_CALL_CLOCKS = {clock: count for clock, count in CLOCKS.items()
                  if clock != "handoff_unpaged"}
SEAT = "dean-okonkwo"

#: Raises, for the card a session names in `test.refuse`, the SQLSTATE it
#: names there, at the seal, the last of the card's three writes. `kill` ends
#: that session where it stands.
_TRIGGER = """
CREATE FUNCTION public.refuse_on_request() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE code text := NULLIF(current_setting('test.refuse', true), '')::jsonb
                     ->> NEW.card_id::text;
BEGIN
    IF code = 'kill' THEN
        PERFORM pg_terminate_backend(pg_backend_pid());
        PERFORM pg_sleep(30);
    ELSIF code IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = code, MESSAGE = 'a fictional refusal';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER refuse_on_request BEFORE INSERT ON spine.event_staging
    FOR EACH ROW WHEN (NEW.literal LIKE '%.stale_escalated')
    EXECUTE FUNCTION public.refuse_on_request();
"""


class _Watched(psycopg.Cursor):
    """Keeps the statements and the lists of its connection, and calls the
    connection's `then` right after the first statement that holds its
    `after`. Where the connection has a set `wrote`, it collects there each
    transaction that has written: a row it locks counts, as for the server."""

    def execute(self, query, params=None, **kw):
        state = vars(self.connection)
        result = super().execute(query, params, **kw)
        state.setdefault("seen", []).append(str(query))
        if "wrote" in state:
            state["wrote"].update(psycopg.Cursor(self.connection).execute(
                "SELECT pg_current_xact_id_if_assigned()::text").fetchone())
        if state.get("after") and state["after"] in str(query):
            state["after"] = None
            state["then"]()
        return result

    def fetchall(self):
        rows = super().fetchall()
        vars(self.connection).setdefault("lists", []).append(rows)
        return rows


class EachInTheClocks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(_TRIGGER)
        db_util.step_clock(0)  # installed now: later it only moves a number
        cls.guards = cls._guards()

    @classmethod
    def tearDownClass(cls):
        guards = cls._guards()
        db_util.stop_db()
        changed = guards ^ cls.guards
        if changed or not guards:
            raise AssertionError(f"a test changed these guards: {changed}")

    @staticmethod
    def _guards():
        """Every trigger of the database with the mode it is in."""
        with psycopg.connect(db_util.DSN) as conn:
            return set(conn.execute(
                "SELECT tgrelid::regclass::text, tgname, tgenabled "
                "FROM pg_trigger").fetchall())

    def setUp(self):
        self.admin = self.enterContext(
            psycopg.connect(db_util.DSN, autocommit=True))
        self.conn = self._new_campus()
        self.said = []
        self.log = logging.Handler("WARNING")
        self.log.emit = lambda record: self.said.append(record.getMessage())
        logging.getLogger("packages.spine.work").addHandler(self.log)
        self.addCleanup(logging.getLogger("packages.spine.work").removeHandler,
                        self.log)

    # ── the campus ───────────────────────────────────────────────────────
    def _new_campus(self, **connect):
        self.campus = str(uuid.uuid4())
        self.admin.execute("SELECT set_config('app.tenant_id', %s, false)",
                           (self.campus,))
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional Clock Campus', true)",
            (self.campus, f"clock-{self.campus[:8]}"))
        [seat] = self.admin.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'Dean Okonkwo', '$2b$no-sign-in') "
            "RETURNING operator_id::text", (self.campus, SEAT)).fetchone()
        self.seat = WitnessedOperator(
            operator_id=seat, handle=SEAT, display_name="Dean Okonkwo",
            tenant_id=self.campus, campus="Fictional Clock Campus")
        return self._worker(**connect)

    def _worker(self, **connect):
        """A worker's own session, as the deployed role."""
        conn = psycopg.connect(db_util.DSN, autocommit=True,
                               cursor_factory=_Watched, **connect)
        self.addCleanup(conn.close)
        conn.execute("SET ROLE spine_app")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (self.campus,))
        conn.seen = []
        return conn

    def _card(self, base="active", overlay="none", minutes=0, card=None):
        track = (("owner_assigned", "impact_assessing") if base == "active"
                 else (None, None))
        return self.admin.execute(
            "INSERT INTO spine.cards (tenant_id, card_id, base, overlay, "
            "resolve, protect, created_at) VALUES (%s, %s, %s, %s, "
            "coalesce(%s, 'none'), coalesce(%s, 'none'), "
            "now() - make_interval(mins => %s)) RETURNING card_id::text",
            (self.campus, card or uuid.uuid4(), base, overlay, *track,
             minutes)).fetchone()[0]

    def _in_the_walk_s_order(self, cards):
        """The list has no order of its own: ask it, with every card refused."""
        self._refuse(self.conn, dict.fromkeys(cards, "23514"))
        self.conn.lists = []
        self.assertIsInstance(self._sweep()[1],
                              psycopg.errors.CheckViolation)
        self._refuse(self.conn, {})
        [order] = [rows for rows in self.conn.lists
                   if {str(row[0]) for row in rows} == set(cards)]
        self.assertEqual(self._not_told(cards), list(cards))
        return [str(row[0]) for row in order]

    def _overdue(self, clock, n=3):
        """`n` cards whose time is over on `clock`, and on no other."""
        return [getattr(self, "_" + clock)() for _ in range(n)]

    #: The clocks that wait for a card somebody holds, as the writes would.
    WAITING = ("notice_draft", "card_waiting_triage_review",
               "card_waiting_owner_assigned", "handoff_unconfirmed")

    def _overdue_everywhere(self, n):
        return {card: clock for clock in self.WAITING
                for card in self._overdue(clock, n)}

    def _notice_draft(self, urgency="urgent", minutes=45):
        card = self._card(minutes=minutes + 5)
        self.admin.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s, %s, 0)", (self.campus, card))
        self._draft(card, urgency, minutes)
        return card

    def _draft(self, card, urgency, minutes, notice=None):
        self.admin.execute(
            "INSERT INTO spine.notices (tenant_id, notice_id, card_id, "
            "audience_idx, owner_ref, urgency, created_at) VALUES (%s, %s, "
            "%s, 0, 'ops-lead', %s, now() - make_interval(mins => %s))",
            (self.campus, notice or uuid.uuid4(), card, urgency, minutes))

    def _card_waiting_triage_review(self):
        return self._card("triage_review", minutes=300)

    def _assignment_ack(self):
        card = self._card(minutes=150)
        self.admin.execute(
            "INSERT INTO spine.assignment_states (tenant_id, card_id, state, "
            "assignee_ref, assigned_by, assigned_at, ack_deadline) VALUES "
            "(%s, %s, 'assigned', %s, %s, now() - interval '2 hours', "
            "now() - interval '1 hour')", (self.campus, card, SEAT, SEAT))
        return card

    def _card_waiting_owner_assigned(self):
        return self._card(minutes=300)

    def _handoff_unpaged(self):
        """The same emergency, found ten minutes ago and claimed by nobody."""
        return self._handoff_unconfirmed(claimed=False)

    def _handoff_unconfirmed(self, claimed=True):
        """An emergency the seat claimed ten minutes ago, by the product's own
        two moves and past every guard. A claim cannot be dated back, so it is
        the database's clock that moves."""
        db_util.step_clock(-600)
        try:
            card = self._card("triage_review", "engaged")
            handoff._discover(self.admin, self.campus, card, {"discovered": 0})
            if claimed:
                [episode] = self.admin.execute(
                    "SELECT episode_id::text FROM spine.emergency_handoffs "
                    "WHERE card_id = %s", (card,)).fetchone()
                handoff.claim_handoff(
                    self.admin, tenant_id=self.campus, operator=self.seat,
                    episode_id=episode, body={"request_id": str(uuid.uuid4()),
                                              "reason": "A fictional claim."})
        finally:
            db_util.step_clock(600)
        return card

    def _attempt(self, conn, card):
        release.record_contact_attempt(
            conn, tenant_id=self.campus, card_id=card, actor_ref=SEAT,
            reason="A fictional call nobody answered.")

    def _cadence_spent(self):
        """The same emergency, of a person who texted, with the attempts that
        restart its two minutes all made, the last one five minutes ago."""
        card = self._handoff_unconfirmed()
        self.admin.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority) "
            "VALUES (%s, %s, 'member_sms', 'unverified', 'A fictional text.', "
            "'{}', 'tripwire_lexicon')", (self.campus, card))
        db_util.step_clock(-300)
        try:
            for _ in range(escalation.HANDOFF_ATTEMPTS_PER_RUNG):
                self._attempt(self.admin, card)
        finally:
            db_util.step_clock(300)
        return card

    def _on_call(self):
        self.admin.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (self.campus, SEAT))

    def _waits_for(self, other, conn, running):
        """Whether `conn`, at work in `running`, comes to wait for `other`."""
        until = time.monotonic() + 30
        while not (waits := self.admin.execute(
                "SELECT %s = ANY(pg_blocking_pids(%s))",
                (other.info.backend_pid,
                 conn.info.backend_pid)).fetchone()[0]):
            if running.done() or time.monotonic() > until:
                break
            time.sleep(0.02)
        return waits

    # ── what a pass did ──────────────────────────────────────────────────
    @staticmethod
    def _refuse(conn, codes):
        conn.execute("SELECT set_config('test.refuse', %s, false)",
                     (json.dumps(codes),))
        conn.seen = []

    def _sweep(self):
        """(the report, the error) of one pass; what it logged is in
        `self.said`."""
        self.said = []
        try:
            return escalation.sweep_stale(
                self.conn, tenant_id=self.campus), None
        except Exception as exc:  # noqa: BLE001 — each test says which
            return None, exc

    def _beat_after_hours(self):
        """The whole beat. The handoff organ keeps its failures in its own
        report and not in the beat's errors, so they are asked for here."""
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker",
                          window_at=lambda now: "after_hours")
        self.assertEqual(out["emergency_handoff"]["failures"], [])
        return out

    def _paged(self):
        """The cards the on-call person has a page about, from this sweep."""
        return [card for (card,) in self.admin.execute(
            "SELECT card_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND subject_kind = 'escalation_task'",
            (self.campus,)).fetchall()]

    def _last_beat(self):
        return self.admin.execute(
            "SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s",
            (self.campus,)).fetchone()[0]

    def _told(self, card):
        """(open tasks, sealed clocks, the card's own flag)."""
        def kinds(sql):
            return [k for (k,) in self.admin.execute(
                sql, (self.campus, card)).fetchall()]
        return (kinds("SELECT kind FROM spine.escalation_tasks WHERE "
                      "tenant_id = %s AND card_id = %s"),
                kinds("SELECT payload->>'kind' FROM spine.event_staging WHERE "
                      "tenant_id = %s AND card_id = %s AND literal LIKE "
                      "'%%.stale_escalated'"),
                kinds("SELECT stale_pending FROM spine.cards WHERE "
                      "tenant_id = %s AND card_id = %s")[0])

    def _not_told(self, cards):
        """The cards of `{card: clock}` nobody was told of. What was told is
        whole, and what was not is untouched."""
        missing = []
        for card, clock in cards.items():
            told = self._told(card)
            if told != ([clock], [clock], True):
                self.assertEqual(told, ([], [], False), clock)
                missing.append(card)
        return missing

    # ── E1, E2, E3 · one card, two cards ─────────────────────────────────
    def test_one_card_that_fails_stops_no_other_card_and_no_other_clock(self):
        """Each of three cards in turn: so the first, the middle and the last
        of the list, whatever its order."""
        for clock in CLOCKS:
            for nth in range(3):
                with self.subTest(clock=clock, nth=nth):
                    self.conn = self._new_campus()
                    cards = {card: c for c in CLOCKS
                             for card in self._overdue(c)}
                    bad = [c for c in cards if cards[c] == clock][nth]
                    self._refuse(self.conn, {bad: "23514"})
                    for _ in range(2):  # and on every pass after it
                        _, exc = self._sweep()
                        self.assertIsInstance(
                            exc, psycopg.errors.CheckViolation)
                        self.assertIn("a fictional refusal", str(exc))
                        self.assertEqual(self._not_told(cards), [bad])
                    self._refuse(self.conn, {})
                    report, exc = self._sweep()
                    self.assertIsNone(exc)
                    self.assertEqual({k: n for k, n in report.items() if n},
                                     {CLOCKS[clock]: 1})
                    self.assertEqual(self._not_told(cards), [])

    def test_two_cards_that_fail_are_both_named_and_the_first_is_raised(self):
        drafts = self._overdue("notice_draft")
        waiting = self._overdue("card_waiting_triage_review")
        cards = {**dict.fromkeys(drafts, "notice_draft"),
                 **dict.fromkeys(waiting, "card_waiting_triage_review")}
        self._refuse(self.conn, {drafts[1]: "P0001", waiting[0]: "23514",
                                 waiting[2]: "22P02"})
        _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.errors.RaiseException)
        self.assertCountEqual(self._not_told(cards),
                              [drafts[1], waiting[0], waiting[2]])
        said = "\n".join(self.said)
        for card in (drafts[1], waiting[0], waiting[2]):
            self.assertIn(card, said)
        for card in (drafts[0], drafts[2], waiting[1]):
            self.assertNotIn(card, said)
        self.assertNotIn("a fictional refusal", said)  # types, never texts

    def test_a_card_that_closes_meanwhile_stops_no_other(self):
        """Nothing planted: one of three cards is closed between the read of
        the list and its turn. No clock is owed on it, and that is no error."""
        clock = "card_waiting_triage_review"
        cards = dict.fromkeys(self._overdue(clock), clock)
        closed = self._in_the_walk_s_order(cards)[0]
        self.conn.after = "SELECT c.card_id, c.base, c.created_at"
        self.conn.then = lambda: commit_action(
            self.admin, self.campus, closed, "early_not_campus",
            {"_actor": {"type": "human", "ref": SEAT}})
        report, exc = self._sweep()
        self.assertIsNone(exc)
        self.assertEqual(report["card_tasks"], 2)
        self.assertEqual(self._not_told(cards), [closed])

    def test_a_list_somebody_locks_stops_no_other_clock(self):
        """Nothing planted: another session holds a table that only the second
        list needs, as a migration does, and this connection gives up a lock
        wait after 100 ms."""
        self.conn = self._new_campus(options="-c lock_timeout=100ms")
        cards = {self._overdue(clock, 1)[0]: clock for clock in CLOCKS}
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute("LOCK TABLE spine.appeals")
            _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.errors.LockNotAvailable)
        self.assertEqual(self._not_told(cards), list(cards)[1:2])
        self.assertIsNone(self._sweep()[1])
        self.assertEqual(self._not_told(cards), [])

    def test_a_list_that_cannot_be_read_stops_no_other_clock(self):
        """One card dated before year one: the driver cannot hold it, so the
        whole list of its clock is refused, on every pass. No path of the
        product writes such a date: it stands for any row the driver cannot
        hold."""
        late = self._overdue("handoff_unconfirmed")
        self._overdue("card_waiting_triage_review", 1)
        self.admin.execute(
            "UPDATE spine.cards SET created_at = '0044-03-15 BC' WHERE "
            "tenant_id = %s AND overlay = 'none'", (self.campus,))
        _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.DataError)
        self.assertEqual(self._not_told(
            dict.fromkeys(late, "handoff_unconfirmed")), [])

    def test_a_late_draft_is_sealed_with_its_own_clock(self):
        """An urgent and a routine draft have different minutes."""
        policy = self.admin.execute(
            "SELECT value FROM spine.send_policy WHERE policy_key = "
            "'approval_escalation' ORDER BY version DESC LIMIT 1"
            ).fetchone()[0]
        minutes = {u: policy[f"{u}_minutes"] for u in ("urgent", "routine")}
        self.assertNotEqual(minutes["urgent"], minutes["routine"])
        cards = {u: self._notice_draft(u, minutes[u] + 5) for u in minutes}
        self.assertIsNone(self._sweep()[1])
        self.assertEqual({u: self.admin.execute(
            "SELECT payload->'clock_minutes' FROM spine.event_staging WHERE "
            "card_id = %s AND literal = 'notice.stale_escalated'",
            (card,)).fetchone()[0] for u, card in cards.items()}, minutes)

    def test_the_least_and_the_greatest_id_are_cards_like_any_other(self):
        ends = [self._card("triage_review", minutes=300, card=uuid.UUID(int=n))
                for n in (0, 2 ** 128 - 1)]
        for bad, good in (ends, ends[::-1]):
            self._refuse(self.conn, {bad: "23514"})
            self.assertIsInstance(self._sweep()[1],
                                  psycopg.errors.CheckViolation)
            self.assertEqual([self._told(c)[2] for c in (good, bad)],
                             [True, False])
            self.assertIn(f"{bad} CheckViolation", "\n".join(self.said))
            [task] = self.admin.execute(
                "SELECT task_id::text FROM spine.escalation_tasks WHERE "
                "tenant_id = %s AND resolved_at IS NULL",
                (self.campus,)).fetchone()
            escalation.resolve_stale_task(
                self.admin, tenant_id=self.campus, task_id=task,
                actor_ref=SEAT, reason="A fictional answer.")

    def test_a_beat_names_the_failure_and_finishes(self):
        cards = dict.fromkeys(self._overdue("card_waiting_triage_review"),
                              "card_waiting_triage_review")
        bad = list(cards)[0]
        self._refuse(self.conn, {bad: "23514"})
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker")
        self.assertEqual(list(out["errors"]), ["stale"], out["errors"])
        self.assertIn("CheckViolation: a fictional refusal",
                      out["errors"]["stale"])
        self.assertEqual(self._not_told(cards), [bad])
        # and what did move stands beside the failure
        self.assertEqual(out["stale"]["card_tasks"], 2)
        self.assertIsNotNone(self._last_beat(), "the beat did not end")

    def test_after_hours_every_other_card_is_paged_on_the_same_beat(self):
        """The whole beat, page lane included, with one card of the first
        clock refused: one page for each of the others, none twice, and none
        for the refused one until it is escalated."""
        cards = {card: clock for clock in ON_CALL_CLOCKS
                 for card in self._overdue(clock, 2)}
        self._on_call()
        bad, *others = cards
        self._refuse(self.conn, {bad: "23514"})
        for _ in range(2):
            out = self._beat_after_hours()
            self.assertEqual(list(out["errors"]), ["stale"], out["errors"])
            self.assertCountEqual(self._paged(), others)
        self._refuse(self.conn, {})
        self.assertEqual(self._beat_after_hours()["errors"], {})
        self.assertCountEqual(self._paged(), list(cards))

    # ── E4 · three in a row ──────────────────────────────────────────────
    def test_a_sick_database_ends_the_list_after_three(self):
        cards = dict.fromkeys(self._overdue("card_waiting_triage_review", 8),
                              "card_waiting_triage_review")
        late = dict.fromkeys(self._overdue("handoff_unconfirmed"),
                             "handoff_unconfirmed")
        self._refuse(self.conn, dict.fromkeys(cards, "57014"))
        _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.errors.QueryCanceled)
        self.assertEqual(sum("INSERT INTO spine.escalation_tasks" in s
                             for s in self.conn.seen), 3 + 3)
        self.assertEqual(len(self._not_told(cards)), 8)
        self.assertEqual(self._not_told(late), [])  # the next clock ran
        self.assertIn("5 left", "\n".join(self.said))
        self._refuse(self.conn, {})
        self.assertEqual(self._sweep()[1], None)
        self.assertEqual(self._not_told(cards), [])

    def test_three_cards_that_merely_fail_hide_nothing(self):
        for code in ("23514", "42501"):
            with self.subTest(code=code):
                self.conn = self._new_campus()
                cards = dict.fromkeys(
                    self._overdue("card_waiting_triage_review", 5),
                    "card_waiting_triage_review")
                bad = self._in_the_walk_s_order(cards)[:3]
                self._refuse(self.conn, dict.fromkeys(bad, code))
                self.assertEqual(self._sweep()[1].sqlstate, code)
                self.assertCountEqual(self._not_told(cards), bad)

    def test_three_cards_somebody_holds_hide_nothing(self):
        """Nothing planted: another session holds the first three of five
        cards, and this connection gives up a lock wait after 100 ms."""
        self.conn = self._new_campus(options="-c lock_timeout=100ms")
        cards = dict.fromkeys(self._overdue("card_waiting_triage_review", 5),
                              "card_waiting_triage_review")
        held = self._in_the_walk_s_order(cards)[:3]
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute("SELECT 1 FROM spine.cards WHERE card_id = ANY(%s) "
                           "FOR UPDATE", (held,))
            _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.errors.LockNotAvailable)
        self.assertCountEqual(self._not_told(cards), held)
        self.assertEqual(self._sweep()[1], None)
        self.assertEqual(self._not_told(cards), [])

    # ── E5 · a dead connection, a stop ───────────────────────────────────
    def test_a_connection_that_dies_in_the_middle_ends_the_pass(self):
        cards = dict.fromkeys(self._overdue("card_waiting_triage_review"),
                              "card_waiting_triage_review")
        late = dict.fromkeys(self._overdue("handoff_unconfirmed"),
                             "handoff_unconfirmed")
        self._refuse(self.conn, {list(cards)[1]: "kill"})
        _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.OperationalError)
        self.assertTrue(self.conn.closed)
        self.assertIn(list(cards)[1], self._not_told(cards))
        self.assertEqual(self._not_told(late), list(late))
        self.assertIn("SET stale_pending = true",
                      self.conn.seen[-1])  # nothing after the death
        self.conn = self._worker()
        self.assertEqual(self._sweep()[1], None)
        self.assertEqual(self._not_told({**cards, **late}), [])

    def test_a_stop_is_heard_between_two_cards_and_loses_none(self):
        cards = dict.fromkeys(self._overdue("card_waiting_triage_review", 4),
                              "card_waiting_triage_review")
        self.enterContext(mock.patch.object(worker, "_STOPPING", False))
        self.conn.after = "INSERT INTO spine.escalation_tasks"
        self.conn.then = lambda: setattr(worker, "_STOPPING", True)
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker")
        self.assertEqual(out["errors"], {})
        self.assertEqual(len(self._not_told(cards)), 3)
        worker._STOPPING = False
        self.assertEqual(self._sweep()[1], None)
        self.assertEqual(self._not_told(cards), [])

    def test_each_clock_hears_the_stop(self):
        for clock in CLOCKS:
            with self.subTest(clock=clock):
                self.conn, asked = self._new_campus(), []
                cards = dict.fromkeys(self._overdue(clock, 2), clock)
                self.conn.after = "INSERT INTO spine.escalation_tasks"
                self.conn.then = lambda asked=asked: asked.append(True)
                report = escalation.sweep_stale(
                    self.conn, tenant_id=self.campus, stop=lambda: any(asked))
                self.assertEqual(report[CLOCKS[clock]], 1)
                self.assertEqual(len(self._not_told(cards)), 1)
                self.assertIsNone(self._sweep()[1])
                self.assertEqual(self._not_told(cards), [])

    def test_each_list_is_read_when_its_clock_s_turn_comes(self):
        """What becomes late while the first clock works is told on the same
        pass: no list is read ahead, or a card handled meanwhile would still
        be escalated."""
        self._overdue("notice_draft", 1)
        later = {}
        self.conn.after = "INSERT INTO spine.escalation_tasks"
        self.conn.then = lambda: later.update(
            (self._overdue(clock, 1)[0], clock) for clock in list(CLOCKS)[1:])
        self.assertIsNone(self._sweep()[1])
        self.assertEqual(len(later), 5)
        self.assertEqual(self._not_told(later), [])

    def test_another_campus_s_session_moves_nothing(self):
        cards = dict.fromkeys(self._overdue("notice_draft"), "notice_draft")
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (str(uuid.uuid4()),))
        self.conn.seen = []
        self.assertIsInstance(self._sweep()[1], TenancyContextError)
        self.assertEqual([s for s in self.conn.seen if "UPDATE" in s
                          or "INSERT" in s], [])
        self.assertEqual(self._not_told(cards), list(cards))

    # ── E7 · about one card, or about the whole database ─────────────────
    def test_an_error_about_one_card_does_not_end_the_beat(self):
        """The whole beat after hours, once for every code the walk takes for
        a card's own (`work._NOT_SICK`), the driver's "internal errors" 2D000
        and XX among them: the other cards are paged, and the beat reports
        the failure and ends as it should."""
        codes = ("2D000", "XX000", "XX001", "XX002", "54001", "27000", "2F002",
                 "38001", "39000", "55000", "55P03", "40P01", "40001")
        self.assertEqual([entry for entry in work._NOT_SICK if not any(
            code.startswith(entry) for code in codes)], [])
        for code in codes:
            with self.subTest(code=code):
                self.conn = self._new_campus()
                self._on_call()
                cards = {self._overdue(clock, 1)[0]: clock
                         for clock in ON_CALL_CLOCKS}
                _, bad, *_ = cards
                self._refuse(self.conn, {bad: code})
                out = self._beat_after_hours()
                self.assertEqual(list(out["errors"]), ["stale"])
                self.assertIn(f"{psycopg.errors.lookup(code).__name__}: "
                              "a fictional refusal", out["errors"]["stale"])
                self.assertEqual(out["stale"], {
                    n: int(c != cards[bad]) for c, n in ON_CALL_CLOCKS.items()})
                self.assertEqual(self._not_told(cards), [bad])
                self.assertCountEqual(self._paged(), set(cards) - {bad})
                self.assertLessEqual(
                    {"appeal_clock", "record_request_clock", "page",
                     "page_delivery", "member_code"}, set(out))
                self.assertIsNotNone(self._last_beat())

    def test_a_server_that_turns_read_only_ends_the_beat_at_once(self):
        """Nothing planted there: after one card merely failed, the server
        takes no more writes, as one that has become a standby does (#3475)."""
        [draft] = self._overdue("notice_draft", 1)
        waiting = dict.fromkeys(self._overdue("card_waiting_triage_review"),
                                "card_waiting_triage_review")
        self._refuse(self.conn, {draft: "23514"})
        self.conn.after = "SELECT c.card_id, c.base, c.created_at"
        self.conn.then = lambda: self.conn.execute(
            "SET default_transaction_read_only = on")
        with self.assertRaises(psycopg.errors.ReadOnlySqlTransaction):
            self._beat_after_hours()
        self.assertEqual(self._not_told(waiting), list(waiting))
        self.assertIsNone(self._last_beat())
        drafts, cards = self.said  # and the card's own failure is still told
        self.assertIn(f"{draft} CheckViolation", drafts)
        self.assertIn("0 failed, 0 went well, 3 left", cards)

    def test_an_error_about_the_world_ends_the_beat_at_once(self):
        """The driver's "internal error" that names no code or one that is no
        card's, by itself or as the cause of another error, behind a card
        that merely failed (#3475)."""
        for name, error in (("bare", psycopg.InternalError("fictional")),
                            ("25P02", psycopg.errors.lookup("25P02")()),
                            ("25006", psycopg.errors.lookup("25006")())):
            for wrapped in (False, True):
                with self.subTest(name=name, wrapped=wrapped):
                    self.conn = self._new_campus()
                    cards = {self._overdue(c, 1)[0]: c for c in CLOCKS}
                    first, bad, *_ = cards
                    self._refuse(self.conn, {first: "23514"})
                    real = escalation._open

                    def opened(conn, *, card_id, bad=bad, error=error,
                               wrapped=wrapped, real=real, **kw):
                        if card_id == bad and wrapped:
                            raise RuntimeError("about it") from error
                        if card_id == bad:
                            raise error
                        return real(conn, card_id=card_id, **kw)
                    with mock.patch.object(escalation, "_open", opened):
                        with self.assertRaises(type(error)) as got:
                            self._beat_after_hours()
                    self.assertIs(got.exception, error)
                    self.assertEqual(self._not_told(cards), list(cards))
                    self.assertIsNone(self._last_beat())

    def test_a_failed_transaction_of_the_caller_ends_the_pass_at_once(self):
        """The worker calls with none open. For a caller that has one, a list
        that cannot be read fails the whole of it: nothing behind it is tried,
        and what goes up is the list's own error."""
        self.conn = self._new_campus(options="-c lock_timeout=100ms")
        cards = {self._overdue(clock, 1)[0]: clock for clock in CLOCKS}
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute("LOCK TABLE spine.notices")
            with self.assertRaises(psycopg.errors.LockNotAvailable) as got:
                with self.conn.transaction():
                    self.conn.execute(
                        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                    escalation.sweep_stale(self.conn, tenant_id=self.campus)
        self.assertEqual(self.said, [])  # no second clock was tried
        self.assertFalse(hasattr(got.exception, "walked"))
        self.assertEqual(self._not_told(cards), list(cards))

    # ── E6 · what a good pass asks for ───────────────────────────────────
    def test_a_good_pass_asks_exactly_what_its_cards_need(self):
        """18 for the sweep's own reads. A card takes 5: the three writes,
        and between the first two its lock and whether it is overdue still."""
        for n in (0, 3, 30):
            with self.subTest(n=n):
                self.conn = self._new_campus()
                self._overdue("card_waiting_triage_review", n)
                self.conn.seen = []
                self.assertIsNone(self._sweep()[1])
                self.assertEqual(len(self.conn.seen), 18 + 5 * n)

    def test_a_clock_that_is_open_already_costs_no_write(self):
        """It stays on its list until a person answers it, so it is asked for
        on every pass. The first pass opens eight and shows that the count
        itself works."""
        self._overdue_everywhere(2)
        for writes in (8, 0):
            self.conn.wrote = set()
            self.assertIsNone(self._sweep()[1])
            self.assertEqual(len(self.conn.wrote - {None}), writes)

    # ── E8 · as the card is at its turn, not as the list read ────────────
    def test_what_a_person_settles_meanwhile_is_not_told(self):
        """The product's own acts, each committed between the read of the
        list and the card's turn."""
        now = datetime.now(timezone.utc)
        named = {"actor_ref": SEAT, "reason": "A fictional reason."}
        for clock, overdue, listed, act, still in (
            ("notice_draft", self._notice_draft,
             "FROM spine.notices n JOIN spine.cards c",
             lambda card: withdraw_notice(
                 self.admin, tenant_id=self.campus, notice_id=self.admin.execute(
                     "SELECT notice_id::text FROM spine.notices WHERE "
                     "card_id = %s", (card,)).fetchone()[0], **named), []),
            ("card_waiting_routing_exception",
             lambda: self._card("routing_exception", minutes=300),
             "SELECT c.card_id, c.base, c.created_at",
             lambda card: override(self.admin, tenant_id=self.campus,
                                   card_id=card, owner_ref=SEAT, **named),
             # placed by hand it has an owner and nobody assigned: the next
             # clock of this pass times that, by the card's own age
             ["card_waiting_owner_assigned"]),
            ("card_waiting_owner_assigned", self._card_waiting_owner_assigned,
             "SELECT c.card_id, r.ack_deadline",
             lambda card: assign_card(
                 self.admin, tenant_id=self.campus, card_id=card,
                 assignee_ref=SEAT, assigned_by=SEAT, now=now,
                 ack_deadline=now + timedelta(minutes=30)), []),
            ("handoff_unconfirmed",
             lambda: self.admin.execute(
                 "UPDATE spine.cards SET overlay = 'contact_attempted' WHERE "
                 "card_id = %s RETURNING card_id::text",
                 (self._handoff_unconfirmed(),)).fetchone()[0],
             "SELECT h.card_id, h.episode_id, greatest(k.at, a.at)",
             lambda card: release.confirm_handoff(
                 self.admin, tenant_id=self.campus, card_id=card, **named), []),
        ):
            with self.subTest(clock=clock):
                self.conn = self._new_campus()
                card = overdue()
                self.conn.after = listed
                self.conn.then = lambda act=act, card=card: act(card)
                self.assertIsNone(self._sweep()[1])
                self.assertIsNone(self.conn.after, "the list was not read")
                self.assertEqual(self._told(card),
                                 (still, still, bool(still)))

    def test_a_card_that_only_moves_to_another_wait_is_told_as_listed(self):
        """The router finds no owner for it between the read of the list and
        its turn: nobody has it in hand, so this pass tells it."""
        card = self._card("triaged", minutes=300)
        self.conn.after = "SELECT c.card_id, c.base, c.created_at"
        self.conn.then = lambda: commit_action(
            self.admin, self.campus, card, "routing_exception",
            {"reason": "A fictional gap.",
             "_actor": {"type": "system_job", "ref": "route.resolve"}})
        self.assertIsNone(self._sweep()[1])
        self.assertEqual(
            self._told(card),
            (["card_waiting_triaged"], ["card_waiting_triaged"], True))
        self.assertEqual(self.admin.execute(
            "SELECT c.base, s.payload->>'base' FROM spine.cards c "
            "JOIN spine.event_staging s USING (tenant_id, card_id) WHERE "
            "c.card_id = %s AND s.literal = 'report.stale_escalated'",
            (card,)).fetchall(), [("routing_exception", "triaged")])

    def test_the_seal_names_the_oldest_draft_that_still_waits(self):
        """Its id, its age and its clock are one draft's, whatever the order
        of the ids, and also when the oldest is withdrawn meanwhile."""
        for step, withdrawn in ((0, False), (10, True)):
            first, second, third = (
                str(uuid.UUID(int=step + n)) for n in (1, 2, 3))
            named = third if withdrawn else second
            with self.subTest(withdrawn=withdrawn):
                self.conn = self._new_campus()
                card = self._notice_draft(minutes=35)
                for notice, urgency, minutes in ((first, "urgent", 40),
                                                 (second, "routine", 250),
                                                 (third, "urgent", 60)):
                    self._draft(card, urgency, minutes, notice)
                if withdrawn:
                    self.conn.after = "FROM spine.notices n JOIN spine.cards c"
                    self.conn.then = lambda: withdraw_notice(
                        self.admin, tenant_id=self.campus, notice_id=second,
                        actor_ref=SEAT, reason="A fictional reason.")
                self.assertIsNone(self._sweep()[1])
                [seal] = self.admin.execute(
                    "SELECT payload FROM spine.event_staging WHERE card_id = "
                    "%s AND literal = 'notice.stale_escalated'",
                    (card,)).fetchone()
                [born] = self.admin.execute(
                    "SELECT created_at FROM spine.notices WHERE tenant_id = "
                    "%s AND notice_id = %s", (self.campus, named)).fetchone()
                self.assertEqual(
                    (seal["notice_id"],
                     datetime.fromisoformat(seal["oldest_draft_at"]),
                     seal["clock_minutes"]),
                    (named, born, 240 if named == second else 30))

    def test_a_card_held_for_several_passes_is_told_when_it_is_let_go(self):
        """Another session holds every card for two passes, and this one gives
        up a lock wait after 100 ms: each is a failure somebody hears of, and
        no card is lost. Once told, a held card is waited for no more."""
        self.conn = self._new_campus(options="-c lock_timeout=100ms")
        cards = self._overdue_everywhere(1)
        for told in (False, True):
            with psycopg.connect(db_util.DSN) as holder:
                # as an override holds it: a new task's reference to the card
                # does not wait for this, only the card's own lock does
                holder.execute("SELECT 1 FROM spine.cards WHERE card_id = "
                               "ANY(%s) FOR NO KEY UPDATE", (list(cards),))
                for _ in range(2):
                    _, exc = self._sweep()
                    if told:
                        self.assertIsNone(exc)
                    else:
                        self.assertIsInstance(
                            exc, psycopg.errors.LockNotAvailable)
                        self.assertEqual(self._not_told(cards), list(cards))
            self.assertIsNone(self._sweep()[1])
            self.assertEqual(self._not_told(cards), [])

    def test_an_act_under_way_is_waited_for_and_counts(self):
        """The assignment is written and not committed when the card's turn
        comes: the sweep waits for it at the card, and only then asks."""
        [card] = self._overdue("card_waiting_owner_assigned", 1)
        now = datetime.now(timezone.utc)
        with ThreadPoolExecutor(1) as pool:
            with self.admin.transaction():
                assign_card(self.admin, tenant_id=self.campus, card_id=card,
                            assignee_ref=SEAT, assigned_by=SEAT, now=now,
                            ack_deadline=now + timedelta(minutes=30))
                sweep = pool.submit(self._sweep)
                blocked = self._waits_for(self.admin, self.conn, sweep)
            _, exc = sweep.result(30)
        self.assertTrue(blocked, "the sweep did not wait for the act")
        self.assertIsNone(exc)
        self.assertEqual(self._told(card), ([], [], False))

    def test_an_attempt_and_a_task_that_meet_keep_their_order(self):
        """One of them holds the card, the other waits for it. An attempt the
        sweep has waited for is answered with its task; one recorded behind
        the task starts the clock again. No time tells the two apart: where
        the campus has an appeal an attempt is dated by the clock, and
        elsewhere by the start of its transaction."""
        for appeal, waiting, again in ((True, "the sweep", 0),
                                       (False, "the sweep", 0),
                                       (True, "the attempt", 1),
                                       (False, "the attempt", 1)):
            with self.subTest(appeal=appeal, waiting=waiting):
                self.conn = self._new_campus()
                seat = self._worker()
                if appeal:
                    self.admin.execute(
                        "INSERT INTO spine.appeals (tenant_id, opened_by, "
                        "concerns) VALUES (%s, 'fictional@example.edu', "
                        "'{\"q\": \"A fictional question.\"}')", (self.campus,))
                card = self._cadence_spent()
                sweep = (self.conn, "INSERT INTO spine.escalation_tasks",
                         self._sweep)
                attempt = (seat, "SELECT overlay FROM spine.cards",
                           partial(self._attempt, seat, card))
                (first, holds, act), (second, _, other) = (
                    (attempt, sweep) if waiting == "the sweep"
                    else (sweep, attempt))
                met = []
                with ThreadPoolExecutor(1) as pool:
                    def meet(pool=pool, met=met, first=first, second=second,
                             other=other):
                        met.append(pool.submit(other))
                        met.append(self._waits_for(first, second, met[0]))
                    first.after, first.then = holds, meet
                    act()
                    met[0].result(30)
                self.assertTrue(met[1], f"{waiting} did not wait")
                [task] = [t for (t,) in self.admin.execute(
                    "SELECT task_id::text FROM spine.escalation_tasks WHERE "
                    "card_id = %s", (card,)).fetchall()]
                escalation.resolve_stale_task(
                    self.admin, tenant_id=self.campus, task_id=task,
                    actor_ref=SEAT, reason="A fictional answer.")
                report, exc = self._sweep()
                self.assertIsNone(exc)
                self.assertEqual(report["handoff_tasks"], again)

    def test_an_answer_under_way_is_waited_for(self):
        """The card waits still, so its next clock opens as soon as the answer
        to the last one is there, not a pass later."""
        self.conn = self._new_campus(options="-c lock_timeout=100ms")
        [card] = self._overdue("card_waiting_triage_review", 1)
        self.assertIsNone(self._sweep()[1])
        [task] = self.admin.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE card_id "
            "= %s", (card,)).fetchone()
        with self.admin.transaction():
            escalation.resolve_stale_task(
                self.admin, tenant_id=self.campus, task_id=task,
                actor_ref=SEAT, reason="A fictional answer.")
            self.assertIsInstance(self._sweep()[1],
                                  psycopg.errors.LockNotAvailable)
        report, exc = self._sweep()
        self.assertIsNone(exc)
        self.assertEqual(report["card_tasks"], 1)


if __name__ == "__main__":
    unittest.main()
