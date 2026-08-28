"""THE DISPATCHER LANE — the read and the three acts, witnessed.

FOUNDER RULING (2026-08-29 council): **"one lane, both organs — open
escalations' pages and assignments in the Escalations grammar, the seat's
name on every act (acknowledge page · assign · acknowledge assignment);
locked in the same breath."** Until this lane, `paging.acknowledge_page`
and `assign/store.py`'s `assign_card`/`acknowledge` had ZERO production
callers and the pages ledger rendered nowhere. This file holds the
properties the surface cannot hold for itself:

  1. the READ is gated — 401 flat and naming nothing for a cookieless
     caller, the lists for a witnessed seat;
  2. pages come back STALE FIRST then longest-waiting (the read's own
     ORDER BY, the debt daylight does not forgive leading);
  3. each act drives its store's seal into `event_staging` and FOLDS
     CLEAN into the chain as a HUMAN act — the page ack naming the
     SESSION's operator, the assign naming the SESSION's dispatcher, and
     the assignment ack naming the ASSIGNEE on the row (the store's own
     law: no `acknowledged_by` column exists), each witnessed as such;
  4. a body carrying anything the act does not take → 422, and nothing
     is written;
  5. a second ack / a second assign → 409 carrying the store's own
     sentence, never a silent double-seal or a quiet reassignment;
  6. a missing id and a rival campus's id are ONE flat 404 (the refusal
     does not say which, and the witness holds the two details EQUAL);
  7. a rival campus's pages and assignments never leak onto this seat,
     and this seat's acts cannot touch them;
  8. an UNSET tenant GUC REFUSES rather than reading the calm empty —
     the silent zero that would read as the best possible news.

The campus is this file's OWN (a fresh tenant uuid, unclaimed across the
suite — the tenant-squatting a door once caught), its seat minted the way
0092 mints one (bcrypt via pgcrypto, never a plaintext column). No graph,
no notices: pages and assignments hang off `spine.cards` alone, so the
fixture is a card, not a campus's whole reporting machinery.
"""
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.dispatch_read import open_dispatch  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

#: This file's OWN campus — d8 was unclaimed across packages/spine/tests
#: when this file was written (grep the 00000000-0000-4000-8000-0000000000??
#: family before borrowing it).
TENANT = "00000000-0000-4000-8000-0000000000d8"
#: The rival campus for the isolation witnesses — d9, same discipline.
RIVAL = "00000000-0000-4000-8000-0000000000d9"
HANDLE = "dean-rivera"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"


class Dispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        # A FIXED signing secret (the test_console_approve.py protocol) —
        # unset, session.py signs with an ephemeral per-process key and the
        # cookie this file mints would depend on which module booted the
        # process.
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'dispatch-lane','Dispatch Lane "
                "College',true)", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            # The seat, minted 0092's own way — the column's CHECK requires
            # a bcrypt hash, so plaintext is refused at the schema.
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Dean Rivera',"
                "crypt(%s,gen_salt('bf')))", (TENANT, HANDLE, PW))
        # THE RIVAL CAMPUS on its OWN connection, whose session tenant is
        # the rival's for the rest of the run (the _seed_campus discipline:
        # this connection acts AS that campus; cls.conn stays TENANT's).
        cls.rival = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.rival.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'dispatch-rival','Dispatch Rival "
                "College',true)", (RIVAL,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (RIVAL,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.rival.close()

    # ── fixtures ─────────────────────────────────────────────────────────
    def _card(self, *, conn=None, tenant=TENANT):
        with (conn or self.conn).cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant,))
            return str(cur.fetchone()[0])

    def _page(self, *, conn=None, tenant=TENANT, subject_kind=None,
              card_id=None, sent_ago_minutes=60, deadline_in_minutes=30,
              stale=False):
        """One page row, the sweep's own shape (0120): a card-carrying
        `escalation_task` page unless told otherwise; `fold_quarantine`
        pages are card-free by the card-scope law."""
        kind = subject_kind or (
            "escalation_task" if card_id else "fold_quarantine")
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, "
                "subject_id, card_id, contact_ref, channel, sent_at, "
                "ack_deadline, stale_sealed_at) VALUES (%s,%s,%s,%s,"
                "'oncall-night','seam',"
                "now() - make_interval(mins => %s),"
                "now() + make_interval(mins => %s),"
                f"{'now()' if stale else 'NULL'}) RETURNING page_id",
                (tenant, kind, str(uuid.uuid4()), card_id,
                 sent_ago_minutes, deadline_in_minutes))
            return str(cur.fetchone()[0])

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": HANDLE, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _read(self):
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _page_row(self, page_id, *, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT acked_at, acked_by FROM spine.pages "
                        "WHERE page_id = %s", (page_id,))
            return cur.fetchone()

    def _assignment_row(self, card_id, *, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "SELECT assignment_id, state, assignee_ref, assigned_by, "
                "assigned_at, ack_deadline, acknowledged_at "
                "FROM spine.assignment_states WHERE card_id = %s",
                (card_id,))
            return cur.fetchone()

    def _staged(self, literal, key, value):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = %s AND "
                        "payload->>%s = %s", (TENANT, literal, key, value))
            return [r[0] for r in cur.fetchall()]

    def _sealed(self, literal, key, value):
        """The FOLDED record — staging proves the act wrote something; only
        this proves it became the sealed chain a verifier reads."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type, actor_ref, payload, card_id "
                        "FROM spine.events WHERE tenant_id = %s AND "
                        "literal = %s AND payload->>%s = %s",
                        (TENANT, literal, key, value))
            return cur.fetchall()

    def _fold_clean(self):
        """Fold, then hold that NOTHING this lane staged was quarantined —
        a seal that folds dirty leaves the act with no permanent record
        (the M5a corpse)."""
        fold_staging(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s AND reconciled_at IS NULL",
                        (TENANT,))
            stranded = [r[0] for r in cur.fetchall()]
        self.assertEqual(stranded, [],
                         "an act's seal QUARANTINED at the fold instead of "
                         "sealing — the act has no permanent record")

    # ── the witnesses ────────────────────────────────────────────────────

    def test_the_READ_refuses_unsigned_401_flat_and_ANSWERS_a_witnessed_seat(
            self):
        """The lane was born gated beside its three acts: a witnessed seat
        gets the lists or nothing. The refusal is the acting-plane guard's
        own flat sentence, and it names nothing — not a page, not a seat,
        not a count. RED-first: the route without `Depends(require_
        operator)` publishes the campus's paging posture to any caller."""
        page_id = self._page(card_id=self._card())
        self.client.cookies.clear()
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"],
                      "the refusal is not the guard's own flat sentence — "
                      "a second string here is a second contract")
        self.assertNotIn(page_id, r.text,
                         "the 401 leaked a page id through the refusal")
        # THE POSITIVE CONTROL, load-bearing: a route that refused EVERYONE
        # would pass the witness above while the lane went unreachable.
        self._sign_in()
        got = self._read()
        self.assertIn(page_id, [p["page_id"] for p in got["pages"]],
                      "a signed-in seat cannot see an unanswered page — "
                      "the gate closed the lane instead of guarding it")
        for p in got["pages"]:
            self.assertNotIn("member_ref", p,
                             "a page row carries member data — 0120's "
                             "content-minimal law broken on the wire")

    def test_pages_order_STALE_FIRST_then_longest_waiting(self):
        """The read's own ORDER BY: a page whose OWN ack clock already ran
        out unanswered outranks every fresh one, then the longest-sent
        leads. SABOTAGE (the `stale_sealed_at IS NULL` sort key dropped):
        the stale page sinks to last by sent-age and this goes red."""
        card = self._card()
        old = self._page(card_id=card, sent_ago_minutes=180)
        fresh = self._page(card_id=card, sent_ago_minutes=60)
        # sent LAST of the three — only the stale sort key can lift it.
        stale = self._page(card_id=card, sent_ago_minutes=30, stale=True)
        self._sign_in()
        mine = [p["page_id"] for p in self._read()["pages"]
                if p["page_id"] in (old, fresh, stale)]
        self.assertEqual(mine, [stale, old, fresh],
                         "pages are not stale-first-then-longest-waiting — "
                         "the page that already missed its clock is buried")
        got_stale = next(p for p in self._read()["pages"]
                         if p["page_id"] == stale)
        self.assertIsNotNone(got_stale["stale_sealed_at"],
                             "the stale mark did not travel — the surface's "
                             "amber rides on exactly this field")

    def test_the_PAGE_ack_seals_the_SESSIONS_human_and_FOLDS_clean(self):
        """**THE FIRST PRODUCTION CALL `acknowledge_page` EVER HAD.** The
        row takes `acked_at`/`acked_by` together (0120's both-or-neither
        CHECK), the seal stages `page.acknowledged` as a HUMAN act naming
        the SESSION's operator — never a string a caller supplied — and it
        folds into the chain exactly once, card-scoped beside its card.
        The answered page then drops off the read: this is the live lane,
        not a history. And the CARD-FREE class folds too — a quarantine
        page has no card by the card-scope law, so its seal must carry
        `scope` and fold through 0120's enumerated card-free arm."""
        page_id = self._page(card_id=self._card())
        self._sign_in()
        r = self.client.post(f"/api/console/pages/{page_id}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["acknowledged_by"], HANDLE,
                         "the act's own answer does not name the session "
                         "operator")
        acked_at, acked_by = self._page_row(page_id)
        self.assertIsNotNone(acked_at, "the page did not close")
        self.assertEqual(acked_by, HANDLE,
                         "the row does not name the SESSION operator — the "
                         "answering hand is anonymous or a caller's string")
        staged = self._staged("page.acknowledged", "page_id", page_id)
        self.assertEqual(len(staged), 1,
                         "the ack did not seal, or sealed twice")
        self.assertEqual(staged[0]["_actor"], {"type": "human",
                                               "ref": HANDLE})
        self._fold_clean()
        sealed = self._sealed("page.acknowledged", "page_id", page_id)
        self.assertEqual(len(sealed), 1,
                         "the ack did not fold into the chain exactly once")
        actor_type, actor_ref, payload, card_id = sealed[0]
        self.assertEqual((actor_type, actor_ref), ("human", HANDLE))
        self.assertIsNotNone(card_id, "an escalation-task page's seal "
                                      "folded card-free")
        self.assertNotIn(page_id,
                         [p["page_id"] for p in self._read()["pages"]],
                         "an answered page is still on the lane — the read "
                         "shows the history, not the open work")
        # the card-free leg: a fold-quarantine page, acked, folds through
        # the card-scope law's enumerated card-free arm.
        free = self._page(card_id=None)
        r = self.client.post(f"/api/console/pages/{free}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        self._fold_clean()
        sealed = self._sealed("page.acknowledged", "page_id", free)
        self.assertEqual(len(sealed), 1)
        self.assertIsNone(sealed[0][3])
        self.assertEqual(sealed[0][2].get("scope"), "system",
                         "a card-free page seal without `scope` — the "
                         "card_scope CHECK would have quarantined it; a "
                         "sealed row without it means the guard moved")

    def test_a_SECOND_page_ack_refuses_409_with_the_STORES_own_sentence(
            self):
        """A page answers ONCE. The second operator learns a colleague (or
        their own earlier hand) already answered — the store's own sentence,
        surfaced whole, never narrowed — and nothing is double-sealed."""
        page_id = self._page(card_id=self._card())
        self._sign_in()
        first = self.client.post(
            f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(first.status_code, 200, first.text)
        again = self.client.post(
            f"/api/console/pages/{page_id}/acknowledge", json={})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn("already acknowledged", again.json()["detail"],
                      "the 409 does not carry the store's own sentence")
        self.assertEqual(
            len(self._staged("page.acknowledged", "page_id", page_id)), 1,
            "a refused second ack still staged a seal — one answer, two "
            "records")

    def test_the_ASSIGN_act_lands_row_seal_and_the_ack_clock(self):
        """**§5.4's DISPATCHER, ASSIGNING FROM PRODUCTION AT LAST.** The
        row lands `assigned` with the SESSION's operator as `assigned_by`,
        the deadline is the route's own clock plus exactly the minutes the
        seat typed (the store takes an instant, the route computes it),
        the seal (`assign.assigned`) names the human and folds clean, and
        the read then carries the assignment for the lane to render."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 45})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["assigned_by"], HANDLE)
        assignment_id = r.json()["assignment_id"]
        (row_id, state, assignee, by, at, deadline,
         acked) = self._assignment_row(card)
        self.assertEqual((str(row_id), state, assignee, by, acked),
                         (assignment_id, "assigned", "facilities-day",
                          HANDLE, None))
        self.assertEqual(int((deadline - at).total_seconds()), 45 * 60,
                         "the ack deadline is not the typed clock — the "
                         "minutes the dispatcher granted moved in transit")
        staged = self._staged("assign.assigned", "assignment_id",
                              assignment_id)
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["_actor"], {"type": "human",
                                               "ref": HANDLE})
        self.assertEqual(staged[0]["assignee"], "facilities-day")
        self._fold_clean()
        sealed = self._sealed("assign.assigned", "assignment_id",
                              assignment_id)
        self.assertEqual(len(sealed), 1)
        self.assertEqual((sealed[0][0], sealed[0][1]), ("human", HANDLE))
        got = [a for a in self._read()["assignments"]
               if a["assignment_id"] == assignment_id]
        self.assertEqual(len(got), 1,
                         "the open assignment is not on the lane")
        self.assertEqual(got[0]["assignee_ref"], "facilities-day")

    def test_a_SECOND_assign_refuses_409_no_quiet_reassignment(self):
        """§5.4's sub-machine has no reassignment edge — re-assigning is a
        decision somebody must make, not a write that quietly wins. The
        store's CAS refuses; the route surfaces its sentence as 409."""
        card = self._card()
        self._sign_in()
        first = self.client.post(f"/api/console/cards/{card}/assign",
                                 json={"assignee_ref": "facilities-day",
                                       "ack_minutes": 30})
        self.assertEqual(first.status_code, 200, first.text)
        again = self.client.post(f"/api/console/cards/{card}/assign",
                                 json={"assignee_ref": "grounds-night",
                                       "ack_minutes": 30})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn("already carries an assignment",
                      again.json()["detail"])
        _, _, assignee, _, _, _, _ = self._assignment_row(card)
        self.assertEqual(assignee, "facilities-day",
                         "the refused reassignment WROTE — the quiet win "
                         "the CAS exists to refuse")

    def test_the_ASSIGNMENT_ack_starts_the_clock_and_seals_the_ASSIGNEES_statement(
            self):
        """The row moves to `assignee_acknowledged` with its time (0049's
        CHECK: neither without the other), the acknowledged assignment
        drops off the lane, and **the seal names the ASSIGNEE — who IS the
        session, because the guard admits no one else** (door 1's finding
        3): an ack is a person's own statement, so the assignment here is
        made to the SEAT'S OWN handle and the self-ack is the only green
        path. A second ack refuses 409 with the store's own sentence."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": HANDLE,
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        r = self.client.post(
            f"/api/console/assignments/{assignment_id}/acknowledge",
            json={})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["state"], "assignee_acknowledged")
        _, state, _, _, _, _, acked = self._assignment_row(card)
        self.assertEqual(state, "assignee_acknowledged")
        self.assertIsNotNone(acked, "the ack state landed without its "
                                    "time — 0049's CHECK should refuse it")
        staged = self._staged("assign.acknowledged", "by", HANDLE)
        by_card = [s for s in staged]
        self.assertTrue(by_card, "the ack did not seal")
        self.assertEqual(by_card[-1]["_actor"],
                         {"type": "human", "ref": HANDLE},
                         "the seal's statement-maker is not the assignee — "
                         "the store's law moved, or the route re-attributed "
                         "the assignee's statement to the cookie-holder")
        self._fold_clean()
        self.assertNotIn(
            assignment_id,
            [a["assignment_id"] for a in self._read()["assignments"]],
            "an acknowledged assignment is still on the lane")
        again = self.client.post(
            f"/api/console/assignments/{assignment_id}/acknowledge",
            json={})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn("already acknowledged", again.json()["detail"])

    def test_an_OTHER_SEATS_ack_refuses_403_an_acks_the_assignees_own_act(
            self):
        """**THE GUARD IS THE LOCK'S TRUTH** (door 1's finding 3): a
        witnessed seat that is NOT the row's assignee may not mint that
        person's own statement — the route refuses 403 naming the law,
        the row does not move, and nothing stages."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        r = self.client.post(
            f"/api/console/assignments/{assignment_id}/acknowledge",
            json={})
        self.assertEqual(r.status_code, 403, r.text)
        self.assertIn("the assignee's own act", r.json()["detail"])
        _, state, _, _, _, _, acked = self._assignment_row(card)
        self.assertEqual(state, "assigned",
                         "a refused ack MOVED the row")
        self.assertIsNone(acked)
        self.assertEqual(
            self._staged("assign.acknowledged", "by", "facilities-day"), [],
            "a refused ack STAGED a fabricated statement")

    def test_a_body_with_EXTRA_fields_or_a_MALFORMED_fact_refuses_422_and_writes_NOTHING(
            self):
        """`extra="forbid"` on every body: an ack smuggling an actor and an
        assign smuggling a dispatcher are REFUSED, never silently dropped
        and re-attributed. The malformed facts refuse at the edge with
        words — a seat ref the schema's CHECK would bounce, a zero ack
        clock — before anything opens a connection."""
        card = self._card()
        page_id = self._page(card_id=card)
        self._sign_in()
        r = self.client.post(f"/api/console/pages/{page_id}/acknowledge",
                             json={"actor_ref": "somebody-else"})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIsNone(self._page_row(page_id)[0],
                          "a refused ack WROTE — the page closed under a "
                          "422")
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30,
                                   "assigned_by": "somebody-else"})
        self.assertEqual(r.status_code, 422, r.text)
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "not a seat name",
                                   "ack_minutes": 30})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIn("printable ASCII", r.text,
                      "the malformed-ref refusal lost its words — it would "
                      "die in the database as a 500 instead")
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 0})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIsNone(self._assignment_row(card),
                          "a refused assign WROTE a row")

    def test_a_MISSING_or_CROSS_TENANT_id_answers_the_FLAT_404_and_the_rival_stands(
            self):
        """A fabricated id and a rival campus's real id are ONE answer per
        organ — the flat-miss family's law, held here by EQUALITY of the
        two details, so the route cannot become an oracle for which pages
        another campus is being sent. And the rival's rows stand
        untouched: this seat's acts cannot reach them."""
        rival_card = self._card(conn=self.rival, tenant=RIVAL)
        rival_page = self._page(conn=self.rival, tenant=RIVAL,
                                card_id=rival_card)
        from packages.spine.assign.store import assign_card
        rival_assignment = assign_card(
            self.rival, tenant_id=RIVAL, card_id=rival_card,
            assignee_ref="rival-seat", assigned_by="rival-dispatcher",
            ack_deadline=datetime(2026, 9, 1, tzinfo=timezone.utc),
            now=datetime.now(timezone.utc))
        self._sign_in()
        for organ, missing, crossing in (
                ("pages", f"/api/console/pages/{uuid.uuid4()}/acknowledge",
                 f"/api/console/pages/{rival_page}/acknowledge"),
                ("assignments",
                 f"/api/console/assignments/{uuid.uuid4()}/acknowledge",
                 f"/api/console/assignments/{rival_assignment}"
                 "/acknowledge"),
        ):
            a = self.client.post(missing, json={})
            b = self.client.post(crossing, json={})
            self.assertEqual((a.status_code, b.status_code), (404, 404),
                             f"{organ}: the miss is not flat")
            self.assertEqual(a.json()["detail"], b.json()["detail"],
                             f"{organ}: absent and cross-campus answer "
                             "DIFFERENTLY — an enumeration oracle")
        a = self.client.post(f"/api/console/cards/{uuid.uuid4()}/assign",
                             json={"assignee_ref": "x", "ack_minutes": 5})
        b = self.client.post(f"/api/console/cards/{rival_card}/assign",
                             json={"assignee_ref": "x", "ack_minutes": 5})
        self.assertEqual((a.status_code, b.status_code), (404, 404))
        self.assertEqual(a.json()["detail"], b.json()["detail"])
        self.assertIsNone(self._page_row(rival_page, conn=self.rival)[0],
                          "this seat ACKED a rival campus's page")
        with self.rival.cursor() as cur:
            cur.execute("SELECT state, assignee_ref FROM "
                        "spine.assignment_states WHERE assignment_id = %s",
                        (rival_assignment,))
            self.assertEqual(cur.fetchone(), ("assigned", "rival-seat"),
                             "this seat MOVED a rival campus's assignment")

    def test_NO_OTHER_CAMPUS_rows_leak_onto_this_seat(self):
        """The read carries its own `WHERE tenant_id = %s` (the belt — RLS
        does not bind on the superuser connection, the sibling reads'
        measured wall), so the rival's pages and assignments never render
        on this campus's lane."""
        rival_card = self._card(conn=self.rival, tenant=RIVAL)
        rival_page = self._page(conn=self.rival, tenant=RIVAL,
                                card_id=rival_card, sent_ago_minutes=999)
        self._sign_in()
        got = self._read()
        self.assertNotIn(rival_page,
                         [p["page_id"] for p in got["pages"]],
                         "a rival campus's page leaked onto this seat")
        self.assertNotIn("rival-seat",
                         [a["assignee_ref"] for a in got["assignments"]],
                         "a rival campus's assignment leaked onto this "
                         "seat")

    def test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY(self):
        """The tenancy tooth, on this lane's own read: with no session
        tenant the guard refuses LOUDLY (naming the GUC) instead of
        returning the calm empty — 'nothing waits' said because the tenant
        context was forgotten is the silent zero this lane exists to end."""
        bare = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with self.assertRaises(ValueError) as caught:
                open_dispatch(bare, tenant_id=TENANT)
            self.assertIn("app.tenant_id", str(caught.exception),
                          "the refusal does not name the GUC an operator "
                          "must fix")
        finally:
            bare.close()

    def test_the_ACTS_refuse_401_without_a_session_and_write_NOTHING(self):
        """No cookie → the guard's flat 401 before any body runs, on all
        three acts, and the record stands exactly where it was — there is
        no machine path through this lane."""
        card = self._card()
        page_id = self._page(card_id=card)
        self.client.cookies.clear()
        for url, body in (
                (f"/api/console/pages/{page_id}/acknowledge", {}),
                (f"/api/console/cards/{card}/assign",
                 {"assignee_ref": "facilities-day", "ack_minutes": 30}),
                (f"/api/console/assignments/{uuid.uuid4()}/acknowledge",
                 {}),
        ):
            r = self.client.post(url, json=body)
            self.assertEqual(r.status_code, 401, f"{url}: {r.text}")
            self.assertIn("no witnessed session", r.json()["detail"])
        self.assertIsNone(self._page_row(page_id)[0],
                          "an unwitnessed caller CLOSED a page")
        self.assertIsNone(self._assignment_row(card),
                          "an unwitnessed caller ASSIGNED a card")


if __name__ == "__main__":
    unittest.main()
