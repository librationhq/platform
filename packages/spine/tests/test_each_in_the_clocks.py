"""ONE FAILING ITEM DOES NOT STOP THE OTHERS in the clocks over waiting
(`escalation.sweep_stale`, `record_requests.sweep`).

A card that cannot be escalated must not keep the campus from hearing of the
next one, on this pass and on every pass after it.

HOW IT CAN FAIL, each held here on a real server as `spine_app`:
  E1  an item that fails ends its list, or the clocks behind that list.
  E2  the failure is told to nobody.
  E3  a failed item stays half written, or takes a neighbour's work with it.
  E4  a sick database is asked again for every item of a long list, or three
      items that merely fail hide everything behind them.
  E5  a dead connection or a stop is not heard until the list is through.
  E6  words whose time is over stay, because one request cannot be escalated.
  E7  a pass in which nothing fails asks the database for more than counted
      here.
  E8  a request that somebody else holds, as an answer being written does,
      makes the others or the beat wait, or is passed by and nobody is told;
      or it is never paged once it is free, or paged twice.
  E9  what another session commits between a statement's look and its lock is
      written over, or called held.

The refusals are the server's own: a lock another session holds, a card that
is closed meanwhile, and a trigger on this class's own database that raises
the SQLSTATE a session asks for. Every record is fictional.
"""
import json
import logging
import threading
import time
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine import escalation, record_requests, worker
from packages.spine.tests import db_util

#: The five clocks of the stale sweep, in the order it asks them.
CLOCKS = ("notice_draft", "card_waiting_triage_review", "assignment_ack",
          "card_waiting_owner_assigned", "handoff_unconfirmed")
SEAT = "dean-okonkwo"

#: Raises, for the card or request a session names in `test.refuse`, the
#: SQLSTATE it names there: for a card at the seal, the last of its three
#: writes. `kill` ends that session where it stands.
_TRIGGER = """
CREATE FUNCTION public.refuse_on_request() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE code text := NULLIF(current_setting('test.refuse', true), '')::jsonb
                     ->> (to_jsonb(NEW)->>TG_ARGV[0]);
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
    EXECUTE FUNCTION public.refuse_on_request('card_id');
CREATE TRIGGER refuse_on_request BEFORE UPDATE ON spine.record_requests
    FOR EACH ROW WHEN (OLD.escalated_at IS DISTINCT FROM NEW.escalated_at)
    EXECUTE FUNCTION public.refuse_on_request('request_id');
"""


#: Whoever holds this advisory lock keeps `held_at_the_gate()` waiting.
GATE = 991199
_TRIGGER += f"""
CREATE FUNCTION public.held_at_the_gate() RETURNS boolean
LANGUAGE plpgsql VOLATILE SECURITY DEFINER AS $$
BEGIN
    PERFORM pg_advisory_lock({GATE});
    PERFORM pg_advisory_unlock({GATE});
    RETURN true;
END $$;
"""


class _Watched(psycopg.Cursor):
    """Keeps the statements and the lists of its connection, and calls the
    connection's `then` right after the first statement that holds its
    `after`. A `gated` connection stops at the gate inside each statement
    that skips held rows: its look is over, its row lock not yet taken."""

    def execute(self, query, params=None, **kw):
        state = vars(self.connection)
        if state.get("gated"):
            query = query.replace(
                "FOR NO KEY UPDATE SKIP LOCKED",
                "AND public.held_at_the_gate() FOR NO KEY UPDATE SKIP LOCKED")
        result = super().execute(query, params, **kw)
        state.setdefault("seen", []).append(str(query))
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

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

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
        self.admin.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'Dean Okonkwo', '$2b$no-sign-in')",
            (self.campus, SEAT))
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
        self._sweep()
        self._refuse(self.conn, {})
        [order] = [rows for rows in self.conn.lists
                   if {str(row[0]) for row in rows} == set(cards)]
        self.assertEqual(self._not_told(cards), list(cards))
        return [str(row[0]) for row in order]

    def _overdue(self, clock, n=3):
        """`n` cards whose time is over on `clock`, and on no other."""
        return [getattr(self, "_" + clock)() for _ in range(n)]

    def _notice_draft(self):
        card = self._card()
        self.admin.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
            "VALUES (%s, %s, 0)", (self.campus, card))
        self.admin.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "owner_ref, urgency, created_at) VALUES (%s, %s, 0, 'ops-lead', "
            "'urgent', now() - interval '45 minutes')", (self.campus, card))
        return card

    def _card_waiting_triage_review(self):
        return self._card("triage_review", minutes=300)

    def _assignment_ack(self):
        card = self._card()
        self.admin.execute(
            "INSERT INTO spine.assignment_states (tenant_id, card_id, state, "
            "assignee_ref, assigned_by, assigned_at, ack_deadline) VALUES "
            "(%s, %s, 'assigned', %s, %s, now() - interval '2 hours', "
            "now() - interval '1 hour')", (self.campus, card, SEAT, SEAT))
        return card

    def _card_waiting_owner_assigned(self):
        return self._card(minutes=300)

    def _handoff_unconfirmed(self):
        """DIRECT FIXTURE: an episode a named human claimed ten minutes ago,
        past the guards that only the handoff's own moves may pass."""
        card, episode = self._card("triage_review", "engaged"), uuid.uuid4()
        with self.admin.transaction():
            self.admin.execute("ALTER TABLE spine.emergency_handoffs "
                               "DISABLE TRIGGER USER")
            self.admin.execute("ALTER TABLE spine.event_staging "
                               "DISABLE TRIGGER USER")
            self.admin.execute(
                "INSERT INTO spine.emergency_handoffs (tenant_id, episode_id, "
                "card_id, origin_at, origin_basis, phase, manual_reason, "
                "owner_operator_id) SELECT %s, %s, %s, now(), "
                "'discovery_only', 'manual_required', "
                "'no_compatible_predecessor', operator_id FROM "
                "spine.operators WHERE tenant_id = %s",
                (self.campus, episode, card, self.campus))
            self.admin.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                "payload, created_at) VALUES (%s, %s, "
                "'redirect.handoff_progress', %s, "
                "now() - interval '10 minutes')",
                (self.campus, card, json.dumps(
                    {"episode_id": str(episode), "revision": 2,
                     "operation": "owner_claimed"})))
            self.admin.execute("ALTER TABLE spine.event_staging "
                               "ENABLE TRIGGER USER")
        return card

    def _asked(self, *, words="where is my record", minutes=0):
        """One request through the product's own writer, then aged."""
        _, request = record_requests.file_request(
            self.conn, tenant_id=self.campus, tripwire=False,
            words=f"{words} {uuid.uuid4()}"[:record_requests.WORDS_MAX])
        self.admin.execute(
            "UPDATE spine.record_requests SET created_at = created_at - "
            "make_interval(mins => %s) WHERE request_id = %s",
            (minutes, request))
        return request

    def _answered_31_days_ago(self):
        request = self._asked(minutes=32 * 24 * 60)
        self.admin.execute(
            "UPDATE spine.record_requests SET final_class = "
            "'not_a_record_request', final_by = %s, "
            "final_at = now() - interval '31 days' WHERE request_id = %s",
            (SEAT, request))
        return request

    def _on_call(self, *, shield=True):
        """The campus's on-call contact and, unless it has left, the seat
        that reads record requests. Taken after the cards: one owner each."""
        self.admin.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (self.campus, SEAT))
        if shield:
            self.admin.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, 'shield-officer', "
                "'Officer Vale', '$2b$no-sign-in')", (self.campus,))
            self.admin.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "granted_by) VALUES (%s, 'shield-officer', 'shield_officer', "
                "%s)", (self.campus, SEAT))

    def _night_beat(self):
        """One whole beat after hours, with no error in it."""
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker",
                          window_at=lambda now: "after_hours")
        self.assertEqual(out["errors"], {})
        return out

    def _pages(self):
        """(what it is about, how many requests it counts) of each page."""
        return self.admin.execute(
            "SELECT subject_kind, item_count FROM spine.pages WHERE "
            "tenant_id = %s ORDER BY sent_at, subject_kind",
            (self.campus,)).fetchall()

    def _holding(self, *requests, how="FOR UPDATE"):
        """Another session's open transaction, which ends with the block."""
        holder = psycopg.connect(db_util.DSN)
        holder.execute("SELECT 1 FROM spine.record_requests WHERE "
                       f"request_id = ANY(%s) {how}", (list(requests),))
        return holder

    # ── what a pass did ──────────────────────────────────────────────────
    @staticmethod
    def _refuse(conn, codes):
        conn.execute("SELECT set_config('test.refuse', %s, false)",
                     (json.dumps(codes),))
        conn.seen = []

    def _sweep(self, sweep=escalation.sweep_stale):
        """(the report, the error) of one pass of one clock; what it logged
        is in `self.said`."""
        self.said = []
        try:
            return sweep(self.conn, tenant_id=self.campus), None
        except Exception as exc:  # noqa: BLE001 — each test says which
            return None, exc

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

    def _request(self, request, column):
        return self.admin.execute(
            f"SELECT {column} FROM spine.record_requests WHERE "
            "request_id = %s", (request,)).fetchone()[0]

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
                    self.assertEqual(sum(report.values()), 1, report)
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
        the list and its turn, and the store refuses a clock on it."""
        clock = "card_waiting_triage_review"
        cards = dict.fromkeys(self._overdue(clock), clock)
        closed = self._in_the_walk_s_order(cards)[0]
        self.conn.after = "SELECT c.card_id, c.base, c.created_at"
        self.conn.then = lambda: self.admin.execute(
            "UPDATE spine.cards SET base = 'closed_not_campus' "
            "WHERE card_id = %s", (closed,))
        _, exc = self._sweep()
        self.assertIsInstance(exc, psycopg.errors.CheckViolation)
        self.assertEqual(self._not_told(cards), [closed])
        self.assertEqual(self._sweep()[1], None)  # its clock is over

    def test_a_list_that_cannot_be_read_stops_no_other_clock(self):
        """One card dated before year one: the driver cannot hold it, so the
        whole list of its clock is refused, on every pass."""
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
        cards = {u: self._notice_draft() for u in minutes}
        for urgency, card in cards.items():
            self.admin.execute(
                "UPDATE spine.notices SET urgency = %s, created_at = now() - "
                "interval '30 days' WHERE card_id = %s", (urgency, card))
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
            self.assertIsNotNone(self._sweep()[1])
            self.assertEqual(self._told(good)[2], True)
            self.assertIn(f"{bad} CheckViolation", "\n".join(self.said))
            self.admin.execute(
                "UPDATE spine.escalation_tasks SET resolved_at = now(), "
                "resolved_by = %s, resolution_note = 'fictional' "
                "WHERE tenant_id = %s", (SEAT, self.campus))

    def test_a_beat_names_the_failure_and_finishes(self):
        cards = dict.fromkeys(self._overdue("card_waiting_triage_review"),
                              "card_waiting_triage_review")
        asked = [self._asked(minutes=241) for _ in range(3)]
        old = self._answered_31_days_ago()
        bad = list(cards)[0]
        self._refuse(self.conn, {bad: "23514", asked[0]: "23514"})
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker")
        for organ in ("stale", "record_request_clock"):
            self.assertIn("CheckViolation: a fictional refusal",
                          out["errors"].get(organ, ""), out["errors"])
        self.assertEqual(self._not_told(cards), [bad])
        self.assertIsNone(self._request(old, "words"))
        # and what did move stands beside the failure
        self.assertEqual(out["stale"]["card_tasks"], 2)
        self.assertEqual(out["record_request_clock"],
                         {"escalated": 2, "scrubbed": 1})
        self.assertIsNotNone(self.admin.execute(
            "SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s",
            (self.campus,)).fetchone()[0], "the beat did not end")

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
                self.assertIsNotNone(self._sweep()[1])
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
        self.assertIn("INSERT INTO spine.escalation_tasks",
                      self.conn.seen[-2])  # nothing after the death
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

    def test_a_stop_is_heard_between_two_requests_and_loses_none(self):
        asked = [self._asked(minutes=241) for _ in range(4)]
        old = self._answered_31_days_ago()
        self.enterContext(mock.patch.object(worker, "_STOPPING", False))
        self.conn.after = "SET escalated_at"
        self.conn.then = lambda: setattr(worker, "_STOPPING", True)
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker")
        self.assertEqual(out["errors"], {})
        self.assertEqual(sum(self._request(r, "escalated_at") is None
                             for r in asked), 3)
        self.assertIsNone(self._request(old, "words"))
        self.assertEqual(self._pass_over_requests(), ({"escalated": 3}, None))

    # ── E6 · the record request's clock and the words' own time ──────────
    def _pass_over_requests(self):
        return self._sweep(record_requests.sweep)

    def test_one_request_that_fails_stops_no_other_and_no_removal(self):
        for nth in range(3):
            with self.subTest(nth=nth):
                self.conn = self._new_campus()
                asked = [self._asked(minutes=241 + n) for n in (3, 2, 1)]
                old = self._answered_31_days_ago()
                self._refuse(self.conn, {asked[nth]: "23514"})
                _, exc = self._pass_over_requests()
                self.assertIsInstance(exc, psycopg.errors.CheckViolation)
                self.assertEqual(
                    [r for r in asked
                     if self._request(r, "escalated_at") is None],
                    [asked[nth]])
                for column in ("words", "words_key", "seal_salt"):
                    self.assertIsNone(self._request(old, column))
                self.assertIsNotNone(self._request(asked[nth], "words"))
                # counted in the log, but never by an id that would outlive
                # the request's salt there
                self.assertIn("1 failed, 2 went well", "\n".join(self.said))
                self.assertNotIn(asked[nth], "\n".join(self.said))
                self._refuse(self.conn, {})
                self.assertEqual(self._pass_over_requests(),
                                 ({"escalated": 1}, None))

    def test_words_past_their_time_go_although_their_own_clock_fails(self):
        """The longest words the door takes, never answered for 91 days, of
        the one request that cannot be escalated."""
        old = self._asked(words="\u202e\U0001f98a\u0301" * 700,
                          minutes=91 * 24 * 60)
        self.assertEqual(len(self._request(old, "words")),
                         record_requests.WORDS_MAX)
        self._refuse(self.conn, {old: "57014"})
        self.assertIsInstance(self._pass_over_requests()[1],
                              psycopg.errors.QueryCanceled)
        self.assertIsNone(self._request(old, "words"))
        self.assertIsNone(self._request(old, "escalated_at"))

    def test_a_removal_that_fails_is_the_pass_s_error(self):
        self.admin.execute(
            "CREATE TRIGGER refuse_the_removal BEFORE UPDATE ON "
            "spine.record_requests FOR EACH ROW WHEN (OLD.words IS NOT NULL "
            "AND NEW.words IS NULL) "
            "EXECUTE FUNCTION public.refuse_on_request('request_id')")
        self.addCleanup(self.admin.execute, "DROP TRIGGER refuse_the_removal "
                                            "ON spine.record_requests")
        old, asked = self._answered_31_days_ago(), self._asked(minutes=241)
        self._refuse(self.conn, {old: "23514"})
        self.assertIsInstance(self._pass_over_requests()[1],
                              psycopg.errors.CheckViolation)
        self.assertIsNotNone(self._request(old, "words"))
        self.assertIsNotNone(self._request(asked, "escalated_at"))

    def test_a_look_for_held_words_that_fails_hides_no_removal(self):
        old = self._answered_31_days_ago()

        def cancelled():
            raise psycopg.errors.QueryCanceled("a fictional refusal")
        self.conn.after = "SELECT 1 FROM spine.record_requests r WHERE"
        self.conn.then = cancelled
        out = worker.beat(self.conn, tenant_id=self.campus,
                          claimant="fictional-clock-worker")
        self.assertEqual(out["errors"], {
            "record_request_clock": "QueryCanceled: a fictional refusal"})
        self.assertIsNone(self._request(old, "words"))
        self.assertEqual(out["record_request_clock"], {"scrubbed": 1})

    def test_a_clock_with_no_number_still_removes_the_words(self):
        """The number is a policy row's; the 30 days are not."""
        old, waiting = self._answered_31_days_ago(), self._asked(minutes=9999)
        with mock.patch.object(record_requests, "CLOCK_KEY", "no_such_row"):
            self.assertIsInstance(self._pass_over_requests()[1], LookupError)
        self.assertIsNone(self._request(old, "words"))
        self.assertIsNone(self._request(waiting, "escalated_at"))

    def test_a_connection_that_dies_at_a_request_removes_nothing(self):
        asked = [self._asked(minutes=241 + n) for n in (3, 2, 1)]
        old = self._answered_31_days_ago()
        self._refuse(self.conn, {asked[1]: "kill"})
        self.assertIsInstance(self._pass_over_requests()[1],
                              psycopg.OperationalError)
        self.assertEqual([self._request(r, "escalated_at") is None
                          for r in asked], [False, True, True])
        self.assertIsNotNone(self._request(old, "words"))
        self.conn = self._worker()
        self.assertEqual(self._pass_over_requests(),
                         ({"escalated": 2, "scrubbed": 1}, None))

    def test_another_campus_s_session_moves_nothing(self):
        asked, old = self._asked(minutes=241), self._answered_31_days_ago()
        cards = dict.fromkeys(self._overdue("notice_draft"), "notice_draft")
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (str(uuid.uuid4()),))
        self.conn.seen = []
        for sweep in (escalation.sweep_stale, record_requests.sweep):
            self.assertIsNotNone(self._sweep(sweep)[1])
        self.assertEqual([s for s in self.conn.seen if "UPDATE" in s
                          or "INSERT" in s], [])
        self.assertEqual(self._not_told(cards), list(cards))
        self.assertIsNone(self._request(asked, "escalated_at"))
        self.assertIsNotNone(self._request(old, "words"))

    # ── E8 · a request somebody else holds ───────────────────────────────
    # Nothing planted. The lock limit of 5 s is these tests' own: where a pass
    # waits for a held row, it ends as an error instead.
    def test_a_request_somebody_holds_is_passed_by_until_it_is_free(self):
        for nth in range(3):
            with self.subTest(nth=nth):
                self.conn = self._new_campus(
                    options="-c lock_timeout=5s")
                asked = [self._asked(minutes=241 + n) for n in (3, 2, 1)]
                old = self._answered_31_days_ago()
                with self._holding(asked[nth]):
                    for moved in ({"escalated": 2, "scrubbed": 1}, {}):
                        self.assertEqual(self._pass_over_requests(),
                                         ({**moved, "held": 1}, None))
                self.assertEqual(
                    [r for r in asked
                     if self._request(r, "escalated_at") is None],
                    [asked[nth]])
                self.assertIsNone(self._request(old, "words"))
                self.assertEqual(self._pass_over_requests(),
                                 ({"escalated": 1}, None))

    def test_words_somebody_holds_keep_no_others(self):
        self.conn = self._new_campus(options="-c lock_timeout=5s")
        old = [self._answered_31_days_ago() for _ in range(3)]
        with self._holding(old[1]):
            for moved in ({"scrubbed": 2}, {}):
                self.assertEqual(self._pass_over_requests(),
                                 ({**moved, "words_held": 1}, None))
        self.assertEqual([self._request(r, "words") is None for r in old],
                         [True, False, True])
        self.assertEqual(self._pass_over_requests(), ({"scrubbed": 1}, None))

    def test_an_answer_that_is_being_written_wins(self):
        """The product's own answer, not yet committed."""
        self.conn = self._new_campus(options="-c lock_timeout=5s")
        asked = [self._asked(minutes=241 + n) for n in (2, 1)]
        writer = self._worker()
        with writer.transaction():
            record_requests.answer(
                writer, tenant_id=self.campus, request_id=asked[0], seat=SEAT,
                answer_class="not_a_record_request")
            self.assertEqual(self._pass_over_requests(),
                             ({"escalated": 1, "held": 1}, None))
        self.assertEqual(self._pass_over_requests(), ({}, None))
        self.assertIsNone(self._request(asked[0], "escalated_at"))
        self.assertIsNotNone(self._request(asked[1], "escalated_at"))

    def test_a_request_answered_meanwhile_is_not_called_held(self):
        asked = [self._asked(minutes=241 + n) for n in (3, 2, 1)]
        self.conn.after = "SELECT request_id FROM spine.record_requests"
        self.conn.then = lambda: self.admin.execute(
            "UPDATE spine.record_requests SET final_class = "
            "'not_a_record_request', final_by = %s, final_at = now() "
            "WHERE request_id = %s", (SEAT, asked[1]))
        self.assertEqual(self._pass_over_requests(), ({"escalated": 2}, None))
        self.assertIsNone(self._request(asked[1], "escalated_at"))

    def test_a_request_another_row_refers_to_is_not_held(self):
        """The lock the server takes on the first of a group while a second
        one is filed into it."""
        self.conn = self._new_campus(options="-c lock_timeout=5s")
        first, old = self._asked(minutes=241), self._answered_31_days_ago()
        with self._holding(first, old, how="FOR KEY SHARE"):
            self.assertEqual(self._pass_over_requests(),
                             ({"escalated": 1, "scrubbed": 1}, None))

    def test_a_held_request_stops_neither_the_beat_nor_another_page(self):
        """Through the whole beat, page lane included: a request that is due,
        one whose clock ran out by day and is paged at night, and one of a
        campus whose shield seat has left, where every open one is paged."""
        kind = "card_waiting_triage_review"
        task, request = ("escalation_task", None), "record_request_unanswered"
        for case, shield, by_day in (("due", True, False),
                                     ("escalated by day", True, True),
                                     ("no seat can read it", False, False)):
            with self.subTest(case=case):
                self.conn = self._new_campus(options="-c lock_timeout=5s")
                cards = dict.fromkeys(self._overdue(kind), kind)
                self._on_call(shield=shield)
                asked = self._asked(minutes=241)
                if by_day:
                    self.assertEqual(self._pass_over_requests(),
                                     ({"escalated": 1}, None))
                with self._holding(asked):
                    self._night_beat()
                    self.assertEqual(self._not_told(cards), [])
                    self.assertEqual(self._pages(), [task] * 3)
                # free again, unanswered: one page, and no second one
                for _ in range(2):
                    self._night_beat()
                    self.assertEqual(self._pages(), [task] * 3 + [(request, 1)])

    def test_the_others_share_one_page_and_the_held_one_gets_its_own(self):
        self.conn = self._new_campus(options="-c lock_timeout=5s")
        asked = [self._asked(minutes=241 + n) for n in range(4)]
        self._on_call()
        request = "record_request_unanswered"
        with self._holding(asked[2]):
            for _ in range(2):
                self._night_beat()
                self.assertEqual(self._pages(), [(request, 3)])
        for _ in range(2):
            self._night_beat()
            self.assertEqual(self._pages(), [(request, 3), (request, 1)])
        self.assertEqual(self.admin.execute(
            "SELECT count(*), count(DISTINCT subject_id) FROM "
            "spine.record_request_page_items WHERE tenant_id = %s",
            (self.campus,)).fetchone(), (4, 4))

    def test_a_request_answered_while_it_was_held_is_never_paged(self):
        """The product's own answer: committed, then rolled back."""
        for committed in (True, False):
            for by_day in (True, False):
                with self.subTest(committed=committed, by_day=by_day):
                    self.conn = self._new_campus(options="-c lock_timeout=5s")
                    asked = self._asked(minutes=241)
                    self._on_call()
                    if by_day:
                        self._pass_over_requests()
                    writer = self._worker()
                    with writer.transaction(force_rollback=not committed):
                        record_requests.answer(
                            writer, tenant_id=self.campus, request_id=asked,
                            seat="shield-officer",
                            answer_class="not_a_record_request")
                        self._night_beat()
                        self.assertEqual(self._pages(), [])
                    for _ in range(2):
                        self._night_beat()
                        self.assertEqual(
                            self._pages(), [] if committed
                            else [("record_request_unanswered", 1)])

    def _flood(self):
        """One request more than a quiet hour brings: the id of the one that
        opened the flood, and that the flood's own page is about."""
        for _ in range(record_requests.FLOOD_PER_HOUR + 1):
            self._asked()
        [(opener,)] = self.admin.execute(
            "SELECT request_id::text FROM spine.record_requests WHERE "
            "tenant_id = %s AND flood_opens", (self.campus,)).fetchall()
        return opener

    def test_a_flood_s_held_request_stops_no_page_but_its_own(self):
        """Held on three beats: on the fourth it is free, and the flood gets
        its own page, exactly once."""
        kind = "card_waiting_triage_review"
        task, flood = ("escalation_task", None), ("record_request_flood", None)
        others = ("record_request_unanswered", record_requests.FLOOD_PER_HOUR)
        for shield in (True, False):
            with self.subTest(shield=shield):
                self.conn = self._new_campus(options="-c lock_timeout=5s")
                cards = dict.fromkeys(self._overdue(kind), kind)
                self._on_call(shield=shield)
                # where no seat can read them, the others share a page too
                now = [task] * 3 + ([] if shield else [others])
                with self._holding(self._flood()):
                    for _ in range(3):
                        self._night_beat()
                        self.assertEqual(self._not_told(cards), [])
                        self.assertCountEqual(self._pages(), now)
                for _ in range(2):
                    self._night_beat()
                    self.assertCountEqual(self._pages(), now + [flood])

    def test_a_flood_closed_while_it_was_held_is_never_paged(self):
        """The product's own close: committed, then rolled back."""
        for committed in (True, False):
            with self.subTest(committed=committed):
                self.conn = self._new_campus(options="-c lock_timeout=5s")
                self._on_call()
                opener, writer = self._flood(), self._worker()
                with writer.transaction(force_rollback=not committed):
                    record_requests.close_flood(
                        writer, tenant_id=self.campus, flood_id=opener,
                        seat="shield-officer", answer_all=False)
                    self._night_beat()
                    self.assertEqual(self._pages(), [])
                for _ in range(2):
                    self._night_beat()
                    self.assertEqual(self._pages(), [] if committed
                                     else [("record_request_flood", None)])

    # ── E9 · between a statement's look and its lock ─────────────────────
    def _at_the_gate(self, meanwhile):
        """One pass over the requests, with `meanwhile` committed between the
        look of the statement that skips held rows and its row lock."""
        conn, box = self._worker(), []
        conn.gated = True
        sweep = threading.Thread(daemon=True, target=lambda: box.append(
            record_requests.sweep(conn, tenant_id=self.campus)))
        with psycopg.connect(db_util.DSN, autocommit=True) as gate:
            gate.execute("SELECT pg_advisory_lock(%s)", (GATE,))
            sweep.start()
            for _ in range(600):
                if self.admin.execute(
                        "SELECT wait_event = 'advisory' FROM pg_stat_activity "
                        "WHERE pid = %s", (conn.info.backend_pid,)
                        ).fetchone()[0]:
                    break
                time.sleep(0.05)
            else:
                self.fail("the sweep never came to the gate")
            meanwhile()
        sweep.join(60)
        [report] = box
        return report

    def test_an_answer_committed_between_the_look_and_the_lock_wins(self):
        for answer in ("not_a_record_request", "proofing_needed"):
            with self.subTest(answer=answer):
                asked, writer = self._asked(minutes=241), self._worker()
                self.assertEqual(self._at_the_gate(
                    lambda: record_requests.answer(
                        writer, tenant_id=self.campus, request_id=asked,
                        seat=SEAT, answer_class=answer)), {})
                self.assertIsNone(self._request(asked, "escalated_at"))

    def test_what_another_worker_has_just_done_is_not_done_again(self):
        asked, old = self._asked(minutes=241), self._answered_31_days_ago()
        other, done = self._worker(), []
        self.assertEqual(self._at_the_gate(lambda: done.append(
            record_requests.sweep(other, tenant_id=self.campus))), {})
        self.assertEqual(done, [{"escalated": 1, "scrubbed": 1}])
        self.assertIsNotNone(self._request(asked, "escalated_at"))
        self.assertIsNone(self._request(old, "words"))

    # ── E7 · what a good pass asks for ───────────────────────────────────
    def test_a_good_pass_asks_exactly_what_its_items_need(self):
        """As counted before the walk was guarded (26 December 2026): 14 for
        the stale sweep's own reads and 3 a card, 5 for the request clock's
        reads and its removal and 6 a request. Since then the request clock
        asks once more: whose words stay because somebody holds the row."""
        for n in (0, 3, 30):
            with self.subTest(n=n):
                self.conn = self._new_campus()
                self._overdue("card_waiting_triage_review", n)
                for _ in range(n):
                    self._asked(minutes=241)
                counted = []
                for sweep in (escalation.sweep_stale, record_requests.sweep):
                    self.conn.seen = []
                    self.assertIsNone(self._sweep(sweep)[1])
                    counted.append(len(self.conn.seen))
                self.assertEqual(counted, [14 + 3 * n, 6 + 6 * n])


if __name__ == "__main__":
    unittest.main()
