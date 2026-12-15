"""THE ATTACK ON THE DISPATCH READ'S DELIVERY ATTEMPTS (issue 562, slice 1, pull request #1011, "1a"), round one, by a
reviewer who built none of it.

`console/dispatch_read.py` now lists, on each unanswered page of `GET /api/console/dispatch`, that page's rows of
`spine.page_delivery_attempts`, oldest first, each with the seat of the roster revision that attempt used. This module
builds the cases the change's own ten witnesses do not reach, and reads each one through the signed-in seat's route.

WHAT RAN GREEN, AND WHY IT IS KEPT. Every test below held on the candidate (`ce5ccf81`). The round applied eighteen
breaks of the read, each once (its kill table, B01 to B18); sixteen left the change's own module green, three of them by
design. The tests that kill the other thirteen are kept for that, each named with its breaks:
  R1  three tries across two slots (primary try 1, backup try 1, primary try 2), whose ids the product drew in the
      reverse of their order: the list follows when each try was made, never the ids and never the slots (B01, which
      the change's module catches only by the draw of random ids, B02, B03, B10);
  R2  a try 2 made after the roster changed names the seat it was sent to (try 1's revision), not the roster in force
      (B04, B16);
  R3  a backup bound to a newer roster names that roster's backup, beside a primary try made under the older one (B05,
      B06);
  R4  a page on the manual path still lists what was attempted (B07);
  R5  three pages with two tries each: each page lists its own two, whatever the count of rows (B08, B09);
  R6  two pages on one card: each lists only its own attempts (B08, B18);
  R7  the read's two statements, with an act run between them: a page answered (R7a: B11), a page written and tried
      (R7b), a page gone stale and its backup tried (R7c: the change's declared limit, read), a lost try settled (R7d).
      The lane answers 200, a listed page keeps every attempt it has, and no unlisted page's attempt is shown;
  R11 a sender that crashed, read an hour later with no SMS seam after it: the try reads `submitting`, with no
      observed time, because its record does; the read never declares it (B04, B17).
The rest answer the round's questions and are kept as witnesses of what they read:
  R8  the refusals (signed out, an expired session, another campus's seat, a disabled seat) carry no attempt, no seat
      and no page;
  R9  the whole body, beside a rival campus at the same roster revision: no endpoint, reference, lease, wire name,
      attempt id or rival seat, and each entry has exactly its six keys (B08, B10, B15);
  R10 the read through the application's row-level-security role (`spine_app`) gives the route's answer;
  R12 a refused primary is never sent again, and the backup tried after it is listed beside it, in order.

THE DOORS. Every page comes from the worker's beat (the stale organ, the page lane, page delivery) after a card the
fixture ages, as the change's own witnesses do; the card itself is written by the fixture (a received card nobody
moved), as theirs is. The roster enters by its route, a stale task's answer by its route, an acknowledgment by the
writer the route calls (`paging.acknowledge_page`; R7 runs it inside the route's own read, where a second request
cannot go). `now` and `send_clock` are passed in; a database deadline or lease is moved by a row write, as the change's
witnesses do. Two seams are injected, each by construction: R1 gives `page_delivery` an id source that counts down, so
the ids run against the times whatever the machine draws; R7 wraps the route's own connection so that its act runs
after the pages statement and before the next. Nothing sleeps.

Fictional data only: the seeded fictional seat (0092's `dean-rivera`), fictional campuses, dialable fictional numbers.
"""
import contextlib
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.api import console_api, session  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.console import dispatch_read  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import db_util, wired_campus  # noqa: E402

NOW = datetime(2026, 11, 24, 3, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's seeded fictional seat
ROW_SEAT = "desk-seat-nine"                    # the campus's on-call contact, named on the page row
SEAT_A, EP_A = "oncall-seat-aspen", "+16175550160"
SEAT_B, EP_B = "oncall-seat-beech", "+16175550161"
SEAT_C, EP_C = "oncall-seat-cedar", "+16175550162"
SEAT_D, EP_D = "oncall-seat-dogwood", "+16175550163"
RIVAL_SEAT, RIVAL_EP = "rival-seat-elm", "+16175550164"
KEYS = {"slot", "try_no", "state", "seat_ref", "created_at", "observed_at"}


class Crash(Exception):
    """The wire failing between the send and its answer (an ordinary exception: the organ catches it)."""


class Wire:
    """The SMS seam's shape, recording each call; accepts, refuses an endpoint, answers ambiguously, or crashes."""

    wire = "attackfakewire"

    def __init__(self, refuse=(), ambiguous=False, crash=False):
        self.refuse, self.ambiguous, self.crash = set(refuse), ambiguous, crash
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, client_ref))
        if endpoint in self.refuse:
            raise SendRefused("the fictional carrier refused")
        if self.ambiguous:
            raise SendAmbiguous("the fictional transport died after the bytes left")
        if self.crash:
            raise Crash("the fictional wire fell over")
        return f"PR-{uuid.uuid4().hex}"


class CountDown:
    """`page_delivery`'s id source, counting DOWN: each attempt the product writes draws a smaller id than the one
    before it, so an order by id is the reverse of the order in time by construction, never by chance."""

    UUID = uuid.UUID

    def __init__(self):
        self._next = 0xEE

    def uuid4(self):
        self._next -= 1
        return uuid.UUID(int=self._next << 120, version=4)


class BetweenCursor:
    """The route's own cursor. Right after the read's pages statement has its rows, one act runs, before the next
    statement is sent."""

    def __init__(self, cur, act, fired):
        self._cur, self._act, self._fired = cur, act, fired

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, *exc):
        return self._cur.__exit__(*exc)

    def execute(self, query, params=None, **kwargs):
        self._cur.execute(query, params, **kwargs)
        if query == dispatch_read._PAGES and not self._fired:
            self._fired.append(query)
            self._act()
        return self

    def __getattr__(self, name):
        return getattr(self._cur, name)


class BetweenConnection:
    """The route's own connection, whose cursors are `BetweenCursor`s."""

    def __init__(self, conn, act, fired):
        self._conn, self._act, self._fired = conn, act, fired

    def cursor(self, *args, **kwargs):
        return BetweenCursor(self._conn.cursor(*args, **kwargs), self._act, self._fired)

    def __getattr__(self, name):
        return getattr(self._conn, name)


def _at(text):
    return None if text is None else datetime.fromisoformat(text)


class DispatchAttemptsAttack1011(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def _campus(self, tenant, slug):
        with psycopg.connect(db_util.DSN, autocommit=True) as setup:
            setup.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            setup.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                          "VALUES (%s, %s, 'Fictional Attack Campus', true)", (tenant, slug + tenant[:8]))
            for handle in (SEAT, SEAT_A, SEAT_B, SEAT_C, SEAT_D, RIVAL_SEAT):
                setup.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                              "SELECT %s, %s, display_name, password_hash, true FROM spine.operators "
                              "WHERE tenant_id = %s AND handle = %s", (tenant, handle, db_util.TENANT, SEAT))
            setup.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                          (tenant, ROW_SEAT))
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        return conn

    def setUp(self):
        self.t = str(uuid.uuid4())
        self.conn = self._campus(self.t, "atk-")
        env = mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": self.t,
                                           "SPINE_SESSION_SECRET": "fictional-dispatch-attack-1011"})
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    # ── the doors ───────────────────────────────────────────────────────────
    def _beat(self, wire=None, conn=None, tenant=None):
        return worker.beat(conn or self.conn, tenant_id=tenant or self.t, adapter=wire, window_at=AFTER_HOURS,
                           now=NOW, send_clock=NOW)

    def _clean(self, out, *allowed):
        self.assertEqual(set(out["errors"]), set(allowed), out["errors"])

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _roster(self, primary, backup=None):
        body = {"primary_ref": primary[0], "primary_endpoint": primary[1]}
        if backup:
            body.update(backup_ref=backup[0], backup_endpoint=backup[1])
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _lane(self):
        """The lane as the signed-in seat reads it: `{page_id: page}`, and the body's text."""
        self._sign_in()
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return {p["page_id"]: p for p in r.json()["pages"]}, r.text

    def _listed(self, page, lane=None):
        """The page's attempts as the lane lists them: `[(slot, try_no, state, seat_ref)]`."""
        lane = lane if lane is not None else self._lane()[0]
        self.assertIn(page, lane, "the page left the lane unanswered")
        return [(a["slot"], a["try_no"], a["state"], a["seat_ref"]) for a in lane[page]["attempts"]]

    # ── what a stranger reads in the tables ─────────────────────────────────
    def _rows(self, page, conn=None, tenant=None):
        """`[(slot, try_no, state, roster_revision, attempt_id, client_ref, provider_ref, lease_token, created_at,
        observed_at)]`, in time order."""
        return (conn or self.conn).execute(
            "SELECT slot, try_no, state, roster_revision, attempt_id::text, client_ref::text, provider_ref, "
            "lease_token::text, created_at, observed_at FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s ORDER BY created_at", (tenant or self.t, page)).fetchall()

    def _times_agree(self, page, lane=None):
        """The listed created and observed times are the rows' own, in time order, with no two times alike."""
        lane = lane if lane is not None else self._lane()[0]
        rows = self._rows(page)
        self.assertEqual(len({r[8] for r in rows}), len(rows), "FIXTURE: two tries share a moment")
        self.assertEqual([(_at(a["created_at"]), _at(a["observed_at"])) for a in lane[page]["attempts"]],
                         [(r[8], r[9]) for r in rows])

    def _breach(self, conn=None, tenant=None):
        """FIXTURE: a received card nobody moved, aged past its clock. The next beat's stale organ opens its task and
        the page lane pages it; returns the card id."""
        conn, tenant = conn or self.conn, tenant or self.t
        card = str(conn.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') "
                                "RETURNING card_id", (tenant,)).fetchone()[0])
        conn.execute("UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                     "WHERE tenant_id = %s AND card_id = %s", (tenant, card))
        return card

    def _pages_of(self, card, conn=None, tenant=None):
        """`[(page_id, task_id)]` of the card's escalation-task pages, oldest first."""
        tenant = tenant or self.t
        return [(p, s) for p, s in (conn or self.conn).execute(
            "SELECT p.page_id::text, p.subject_id::text FROM spine.pages p "
            "JOIN spine.escalation_tasks t ON t.tenant_id = p.tenant_id AND t.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND t.tenant_id = %s AND t.card_id = %s ORDER BY p.sent_at, p.page_id",
            (tenant, tenant, card)).fetchall()]

    def _page_of(self, card, conn=None, tenant=None):
        [(page, _task)] = self._pages_of(card, conn, tenant)
        return page

    def _age(self, page):
        """The page's own ack clock runs out, on the database clock."""
        self.conn.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                          "WHERE tenant_id = %s AND page_id = %s", (self.t, page))

    def _lease(self, page, interval):
        """A try still `submitting` gets its lease moved on the database clock (`'1 hour'`, `'-1 second'`)."""
        self.conn.execute("UPDATE spine.page_delivery_attempts SET lease_until = now() + %s::interval "
                          "WHERE tenant_id = %s AND page_id = %s AND state = 'submitting'", (interval, self.t, page))

    @contextlib.contextmanager
    def _between_statements(self, act):
        """The route's read runs `act` after its pages statement and before its attempts statement."""
        real, fired = console_api._conn, []

        @contextlib.contextmanager
        def wrapped():
            with real() as conn:
                yield BetweenConnection(conn, act, fired)
        with mock.patch.object(console_api, "_conn", wrapped):
            yield
        self.assertEqual(len(fired), 1, "FIXTURE: the act never ran between the read's statements")

    # ── R1 ──────────────────────────────────────────────────────────────────
    def test_R1_three_tries_across_two_slots_are_listed_in_TIME_order_whatever_their_ids(self):
        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        with mock.patch.object(page_delivery, "uuid", CountDown()):
            self._clean(self._beat(Wire(crash=True)), "page_delivery")
            page = self._page_of(card)
            self._lease(page, "1 hour")      # the next beat comes inside the primary's lease
            self._age(page)
            wire = Wire()
            self._clean(self._beat(wire))
            self.assertEqual([r[:3] for r in self._rows(page)],
                             [("primary", 1, "submitting"), ("backup", 1, "accepted")])
            self.assertEqual([s[0] for s in wire.sent], [EP_B])
            self._lease(page, "-1 second")   # the primary's lease runs out: a beat declares it, then try 2
            wire = Wire()
            self._clean(self._beat(wire))
            self.assertEqual([s[0] for s in wire.sent], [EP_A])
        rows = self._rows(page)
        self.assertEqual([r[:3] for r in rows],
                         [("primary", 1, "unknown"), ("backup", 1, "accepted"), ("primary", 2, "accepted")])
        ids = [r[4] for r in rows]
        self.assertEqual(ids, sorted(ids, reverse=True), "FIXTURE: the ids do not run against the times")
        lane, _ = self._lane()
        self.assertEqual(self._listed(page, lane),
                         [("primary", 1, "unknown", SEAT_A), ("backup", 1, "accepted", SEAT_B),
                          ("primary", 2, "accepted", SEAT_A)],
                         "the lane's order is not the order in which the tries were made")
        self._times_agree(page, lane)

    # ── R2 ──────────────────────────────────────────────────────────────────
    def test_R2_a_try_TWO_after_the_roster_changed_names_the_seat_it_was_SENT_to(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire(ambiguous=True)))
        page = self._page_of(card)
        self.assertEqual(self._listed(page), [("primary", 1, "unknown", SEAT_A)])
        self._roster((SEAT_C, EP_C))
        wire = Wire()
        self._clean(self._beat(wire))
        first, second = self._rows(page)
        self.assertEqual(wire.sent, [(EP_A, first[4])], "FIXTURE: try 2 was not re-sent to try 1's endpoint")
        self.assertEqual(second[3], first[3])
        self.assertEqual(self._listed(page), [("primary", 1, "unknown", SEAT_A), ("primary", 2, "accepted", SEAT_A)],
                         "try 2 names the roster in force, not the seat it was sent to")

    # ── R3 ──────────────────────────────────────────────────────────────────
    def test_R3_a_BACKUP_bound_to_a_NEWER_roster_names_its_own_roster_s_backup(self):
        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self._roster((SEAT_C, EP_C), (SEAT_D, EP_D))
        self._age(page)
        wire = Wire()
        self._clean(self._beat(wire))
        self.assertEqual([s[0] for s in wire.sent], [EP_D], "FIXTURE: the backup bound was not the newer roster's")
        primary, backup = self._rows(page)
        self.assertLess(primary[3], backup[3])
        self.assertEqual(self._listed(page), [("primary", 1, "accepted", SEAT_A), ("backup", 1, "accepted", SEAT_D)])

    # ── R4 ──────────────────────────────────────────────────────────────────
    def test_R4_a_page_on_the_MANUAL_PATH_still_lists_what_was_attempted(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self._age(page)
        self._clean(self._beat(Wire()))
        lane, _ = self._lane()
        self.assertIsNotNone(lane[page]["manual_required_at"], "FIXTURE: the page is not on the manual path")
        self.assertEqual(self._listed(page, lane), [("primary", 1, "accepted", SEAT_A)])

    # ── R5 ──────────────────────────────────────────────────────────────────
    def test_R5_three_pages_with_two_tries_EACH_each_list_their_own_two(self):
        self._roster((SEAT_A, EP_A))
        cards = [self._breach() for _ in range(3)]
        self._clean(self._beat(Wire(ambiguous=True)))
        pages = [self._page_of(c) for c in cards]
        self._clean(self._beat(Wire()))
        lane, _ = self._lane()
        for page in pages:
            self.assertEqual(self._listed(page, lane),
                             [("primary", 1, "unknown", SEAT_A), ("primary", 2, "accepted", SEAT_A)])
            self._times_agree(page, lane)

    # ── R6 ──────────────────────────────────────────────────────────────────
    def test_R6_two_pages_on_ONE_CARD_each_list_only_their_own_attempts(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire(ambiguous=True)))
        [(first, task)] = self._pages_of(card)
        self._sign_in()
        r = self.client.post(f"/api/console/stale/{task}/resolve",
                             json={"reason": "fictional: the desk took the first clock by hand"})
        self.assertEqual(r.status_code, 200, r.text)
        self._clean(self._beat(Wire()))
        pages = [p for p, _ in self._pages_of(card)]
        self.assertEqual(len(pages), 2, "FIXTURE: the card was not paged a second time")
        second = pages[1]
        lane, _ = self._lane()
        self.assertEqual((lane[first]["card_id"], lane[second]["card_id"]), (card, card))
        self.assertEqual(self._listed(first, lane),
                         [("primary", 1, "unknown", SEAT_A), ("primary", 2, "accepted", SEAT_A)])
        self.assertEqual(self._listed(second, lane), [("primary", 1, "accepted", SEAT_A)])

    # ── R7 ──────────────────────────────────────────────────────────────────
    def test_R7a_a_page_ANSWERED_between_the_two_statements_keeps_every_attempt_it_has(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self._sign_in()
        with self._between_statements(lambda: paging.acknowledge_page(
                self.conn, tenant_id=self.t, page_id=page, actor_ref=SEAT)):
            r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIsNotNone(self.conn.execute("SELECT acked_at FROM spine.pages WHERE tenant_id = %s "
                                               "AND page_id = %s", (self.t, page)).fetchone()[0])
        lane = {p["page_id"]: p for p in r.json()["pages"]}
        self.assertEqual(self._listed(page, lane), [("primary", 1, "accepted", SEAT_A)],
                         "a page listed unanswered reads as never attempted")

    def test_R7b_a_page_WRITTEN_and_tried_between_the_two_statements_is_neither_listed_nor_leaked(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        later = {}

        def act():
            later["card"] = self._breach()
            self._clean(self._beat(Wire()))
        self._sign_in()
        with self._between_statements(act):
            r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        newer = self._page_of(later["card"])
        [row] = self._rows(newer)
        lane = {p["page_id"]: p for p in r.json()["pages"]}
        self.assertNotIn(newer, lane)
        self.assertNotIn(newer, r.text)
        self.assertEqual(self._listed(page, lane), [("primary", 1, "accepted", SEAT_A)])
        listed = [_at(a["created_at"]) for p in lane.values() for a in p["attempts"]]
        self.assertNotIn(row[8], listed, "the unlisted page's attempt reached the lane")

    def test_R7c_a_page_gone_STALE_and_its_BACKUP_tried_between_the_two_statements(self):
        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)

        def act():
            self._age(page)
            self._clean(self._beat(Wire()))
        self._sign_in()
        with self._between_statements(act):
            r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        lane = {p["page_id"]: p for p in r.json()["pages"]}
        # THE CHANGE'S DECLARED LIMIT, READ: the page's own fields are the first statement's, its attempts the second's.
        self.assertIsNone(lane[page]["stale_sealed_at"])
        self.assertEqual(self._listed(page, lane),
                         [("primary", 1, "accepted", SEAT_A), ("backup", 1, "accepted", SEAT_B)])
        self._times_agree(page, lane)

    def test_R7d_a_LOST_try_settled_between_the_two_statements_reads_as_its_record(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire(crash=True)), "page_delivery")
        page = self._page_of(card)

        def act():
            self._lease(page, "-1 second")
            self._clean(self._beat(Wire()))
        self._sign_in()
        with self._between_statements(act):
            r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        lane = {p["page_id"]: p for p in r.json()["pages"]}
        self.assertEqual(self._listed(page, lane),
                         [("primary", 1, "unknown", SEAT_A), ("primary", 2, "accepted", SEAT_A)])
        self._times_agree(page, lane)

    # ── R8 ──────────────────────────────────────────────────────────────────
    def test_R8_every_REFUSAL_carries_no_attempt_no_seat_and_no_page(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self.assertEqual(self._listed(page), [("primary", 1, "accepted", SEAT_A)])
        flat = session._unwitnessed().detail
        op = str(self.conn.execute("SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = %s",
                                   (self.t, SEAT)).fetchone()[0])
        rival = str(uuid.uuid4())
        self._campus(rival, "atkr-")
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": rival}):
            self._sign_in()
        rival_cookie = self.client.cookies.get(session.SESSION_COOKIE)
        self.assertTrue(rival_cookie, "FIXTURE: the rival campus's seat never signed in")
        refusals = {}
        self.client.cookies.clear()
        refusals["signed out"] = self.client.get("/api/console/dispatch")
        for why, token in (("expired", session.mint_token(op, self.t, now=0)),   # issued in 1970: long expired
                           ("another campus's seat", rival_cookie)):
            refusals[why] = self.client.get("/api/console/dispatch",
                                            headers={"cookie": f"{session.SESSION_COOKIE}={token}"})
        self._sign_in()
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = %s",
                          (self.t, SEAT))
        refusals["a disabled seat"] = self.client.get("/api/console/dispatch")
        for why, r in refusals.items():
            with self.subTest(why):
                self.assertEqual((r.status_code, r.json()), (401, {"detail": flat}), r.text)
                for needle in ("attempts", page, SEAT_A, ROW_SEAT, "seat_ref"):
                    self.assertNotIn(needle, r.text)

    # ── R9 ──────────────────────────────────────────────────────────────────
    def test_R9_the_WHOLE_BODY_carries_six_keys_per_try_and_nothing_else_of_the_attempt_or_of_a_rival(self):
        rival = str(uuid.uuid4())
        rconn = self._campus(rival, "atkr-")
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": rival}):
            self._roster((RIVAL_SEAT, RIVAL_EP))
        rcard = self._breach(rconn, rival)
        self._clean(self._beat(Wire(), rconn, rival))
        rpage = self._page_of(rcard, rconn, rival)
        rrows = self._rows(rpage, rconn, rival)
        self.assertEqual([(r[2], r[3]) for r in rrows], [("accepted", 1)])

        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        self._clean(self._beat(Wire(ambiguous=True)))
        page = self._page_of(card)
        self._clean(self._beat(Wire()))
        self._age(page)
        self._clean(self._beat(Wire(refuse={EP_B})))
        held_card = self._breach()
        self._clean(self._beat(Wire(crash=True)), "page_delivery")
        held = self._page_of(held_card)

        lane, text = self._lane()
        self.assertNotIn(rpage, lane)
        self.assertEqual(self._listed(page, lane),
                         [("primary", 1, "unknown", SEAT_A), ("primary", 2, "accepted", SEAT_A),
                          ("backup", 1, "refused", SEAT_B)])
        self.assertEqual(self._listed(held, lane), [("primary", 1, "submitting", SEAT_A)])
        for p in lane.values():
            for a in p["attempts"]:
                self.assertEqual(set(a), KEYS)
        rows = self._rows(page) + self._rows(held)
        secrets = [v for r in rows + rrows for v in (r[4], r[5], r[6], r[7]) if v]
        self.assertTrue(any(r[7] for r in rows) and any(r[6] for r in rows), "FIXTURE: no lease or reference to seek")
        needles = (wired_campus.needles(EP_A) + wired_campus.needles(EP_B) + wired_campus.needles(RIVAL_EP)
                   + secrets + [Wire.wire, RIVAL_SEAT, rpage])
        for needle in needles:
            self.assertNotIn(needle, text, "a delivery detail, or a rival campus's, reached the lane")

    # ── R10 ─────────────────────────────────────────────────────────────────
    def test_R10_the_application_s_ROW_SECURITY_role_reads_the_route_s_answer(self):
        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        self._clean(self._beat(Wire(ambiguous=True)))
        page = self._page_of(card)
        self._clean(self._beat(Wire()))
        self._sign_in()
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        with psycopg.connect(db_util.DSN, autocommit=True) as role:
            role.execute("SET ROLE spine_app")
            role.execute("SELECT set_config('app.tenant_id',%s,false)", (self.t,))
            self.assertEqual(role.execute("SELECT current_user, rolbypassrls FROM pg_roles "
                                          "WHERE rolname = current_user").fetchone(), ("spine_app", False))
            read = dispatch_read.open_dispatch(role, tenant_id=self.t).model_dump(mode="json")
        self.assertEqual(read, r.json())
        self.assertEqual(len(read["pages"][0]["attempts"]), 2)
        self.assertEqual(read["pages"][0]["page_id"], page)

    # ── R11 ─────────────────────────────────────────────────────────────────
    def test_R11_a_CRASHED_send_with_no_seam_after_it_reads_submitting_for_as_long_as_its_record_does(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire(crash=True)), "page_delivery")
        page = self._page_of(card)
        # AN HOUR LATER, on the database clock, by a row write (as the fixture ages a card): the intent's moment and
        # its lease both move back.
        self.conn.execute("UPDATE spine.page_delivery_attempts SET created_at = created_at - interval '1 hour', "
                          "lease_until = now() - interval '59 minutes' WHERE tenant_id = %s AND page_id = %s",
                          (self.t, page))
        out = self._beat()   # the seam is gone: no beat can declare the lapsed lease
        self._clean(out)
        self.assertEqual(out["page_delivery"], {"unconfigured": "adapter (the SMS seam)"}, out["page_delivery"])
        [row] = self._rows(page)
        self.assertEqual((row[2], row[9]), ("submitting", None))
        lane, _ = self._lane()
        [shown] = lane[page]["attempts"]
        self.assertEqual((shown["state"], shown["observed_at"], _at(shown["created_at"])), ("submitting", None, row[8]))

    # ── R12 ─────────────────────────────────────────────────────────────────
    def test_R12_a_REFUSED_primary_is_never_tried_again_and_the_backup_after_it_is_listed_beside_it(self):
        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        self._clean(self._beat(Wire(refuse={EP_A})))
        page = self._page_of(card)
        wire = Wire()
        self._clean(self._beat(wire))
        self.assertEqual(wire.sent, [], "FIXTURE: a refusal was sent again")
        self.assertEqual(self._listed(page), [("primary", 1, "refused", SEAT_A)])
        self._age(page)
        self._clean(self._beat(wire))
        self.assertEqual([s[0] for s in wire.sent], [EP_B])
        lane, _ = self._lane()
        self.assertEqual(self._listed(page, lane),
                         [("primary", 1, "refused", SEAT_A), ("backup", 1, "accepted", SEAT_B)])
        self._times_agree(page, lane)


if __name__ == "__main__":
    unittest.main()
