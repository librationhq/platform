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
     the assignment ack naming the ASSIGNEE on the row (who since 0122
     is also RECORDED in `acknowledged_by`; the seal's statement-maker
     stays the assignee), each witnessed as such;
  4. a body carrying anything the act does not take → 422, and nothing
     is written;
  5. a second ack / a second assign → 409 carrying the store's own
     sentence, never a silent double-seal or a quiet reassignment;
  6. a missing id and a rival campus's id are ONE flat 404 (the refusal
     does not say which, and the witness holds the two details EQUAL);
  7. a rival campus's pages and assignments never leak onto this seat,
     and this seat's acts cannot touch them;
  8. an UNSET tenant GUC REFUSES rather than reading the calm empty —
     the silent zero that would read as the best possible news;
  9. (the 4AM council's assign forks, 2026-08-29 · 0122) a ghost seat
     refuses at assign time with the store's locked-room sentence and
     nothing written; the REASSIGN edge closes the old row
     ('reassigned' + its seal, the redirecting human's name and typed
     reason) and mints the new one (its own assign.assigned), folds
     clean, refuses an ACKNOWLEDGED row, and the swept ack-clock
     ignores 'reassigned' history; the ON-BEHALF close records the
     DISPATCHER in acknowledged_by and seals the dispatcher's OWN act
     naming the absent assignee — while the plain ack stays the
     assignee's alone (the 403 guard unmoved) and now also records its
     closer;
 10. (the terminal-orphan cure, same arc) a terminal'd card's stuck
     assignment VANISHES from the lane — the read mirrors the
     escalation arm's terminal exclusion — while the row itself stands
     untouched in the table, its no-honest-end residue ⚑ on the sheet.
 11. (F-008 (A), 2026-09-24) the console close seals the SESSION's human
     with its typed cause, walks a `done` to `work_done` and no further,
     and refuses as its siblings do (401 · 422 · 404 flat · 409).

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
from unittest import mock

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
#: Two door-made ASCII markers (fictional), each a shape-lawful seat ref: one
#: no operators row carries, one seated and disabled. No 6-character piece of
#: either may come back in a refusal (door 4472 A2).
GHOST = "u2hGq7Zx4477Wk"
GONE = "u2hDp4Xw4477Zq"


class Dispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.open_dispatch_fixture()

    @classmethod
    def open_dispatch_fixture(cls):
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
            # VALIDATE-AT-ASSIGN (0122): every seat this file assigns
            # to must be a witnessed operators row now — the ghost-seat
            # witness below is the one that stays unminted on purpose.
            for seat in ("facilities-day", "grounds-night",
                         "switchboard-night"):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf')))", (TENANT, seat, seat, PW))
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
            # the rival's own seat, for the same 0122 reason.
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,'rival-seat',"
                "'Rival Seat',crypt(%s,gen_salt('bf')))", (RIVAL, PW))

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
        pages are card-free by the card-scope law. Its contact is the seat
        this file signs in as, so that seat may answer it (#547)."""
        kind = subject_kind or (
            "escalation_task" if card_id else "fold_quarantine")
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, "
                "subject_id, card_id, contact_ref, channel, sent_at, "
                "ack_deadline, stale_sealed_at) VALUES (%s,%s,%s,%s,"
                "%s,'seam',"
                "now() - make_interval(mins => %s),"
                "now() + make_interval(mins => %s),"
                f"{'now()' if stale else 'NULL'}) RETURNING page_id",
                (tenant, kind, str(uuid.uuid4()), card_id, HANDLE,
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

    def _staged_reassignments(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'assign.reassigned'", (TENANT, card_id))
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

    def test_manual_required_is_visible_until_a_witnessed_record_exists(self):
        """PG-2's unanswered manual obligation travels on the same gated
        dispatch read. The read never calls an ordinary or already-recorded
        page a pending manual act, and the POST's recorded result removes
        the obligation without removing the still-unacknowledged page."""
        card = self._card()
        waiting = self._page(card_id=card, stale=True)
        ordinary = self._page(card_id=card)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                "sealed_cascade, phase, escalated_at, manual_required_at) "
                "VALUES (%s, %s, 'none_configured', 'manual_required', "
                "now(), now())", (TENANT, waiting))
        self._sign_in()
        rows = {p["page_id"]: p for p in self._read()["pages"]}
        self.assertIsNotNone(rows[waiting]["manual_required_at"])
        self.assertIsNone(rows[ordinary]["manual_required_at"])
        recorded = self.client.post(
            f"/api/console/pages/{waiting}/manual-fallback",
            json={"outcome": "attempted"})
        self.assertEqual(recorded.status_code, 200, recorded.text)
        rows = {p["page_id"]: p for p in self._read()["pages"]}
        self.assertIn(waiting, rows, "manual record must not acknowledge page")
        self.assertIsNone(rows[waiting]["manual_required_at"],
                          "already-recorded manual work still looks owed")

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
        """Re-assigning is a decision somebody must make, not a write that
        quietly wins — ~~§5.4 had no reassignment edge~~ (0122 opened the
        RULED one, named + reasoned); a bare second /assign still
        refuses: the edge is `/reassign`, never a quiet overwrite. The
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
        # 0122: the plain self-ack now RECORDS its closer — the row's own
        # assignee, because this path is that person's own statement.
        with self.conn.cursor() as cur:
            cur.execute("SELECT acknowledged_by FROM "
                        "spine.assignment_states WHERE assignment_id = %s",
                        (assignment_id,))
            self.assertEqual(cur.fetchone()[0], HANDLE,
                             "the self-ack did not record the assignee as "
                             "its own closer (0122's by-column)")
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

    def test_a_REASSIGNED_AWAY_seat_cannot_ack_the_OLD_row_and_flip_the_LIVE_one(
            self):
        """**THE LIVE-ROW GUARD, RED-FIRST (door 1's DRIVEN finding 1).**
        Since 0122 a card carries history rows beside its one open row,
        and the store keys on the CARD — so before the guard, the
        reassigned-away seat could POST the OLD row's id, pass the 403
        (the named row's assignee IS the session), and mint the NEW
        assignee's statement from their own cookie: the exact
        fabricated-actor F5 harm, driven live by the door. Now: the
        named row must BE the live row — 409 on every route, the live
        row unmoved, nothing staged."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        old_id = r.json()["assignment_id"]
        r = self.client.post(
            f"/api/console/assignments/{old_id}/reassign",
            json={"assignee_ref": "switchboard-night", "ack_minutes": 30,
                  "reason": "the day seat is off shift"})
        self.assertEqual(r.status_code, 200, r.text)
        # the reassigned-away seat, at their own witnessed session
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": "facilities-day",
                                   "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.post(
            f"/api/console/assignments/{old_id}/acknowledge", json={})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("not the card's live one", r.json()["detail"])
        # the other two routes refuse the stale row by the same guard
        r = self.client.post(
            f"/api/console/assignments/{old_id}/reassign",
            json={"assignee_ref": "facilities-day", "ack_minutes": 30,
                  "reason": "trying to take it back through history"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("not the card's live one", r.json()["detail"])
        r = self.client.post(
            f"/api/console/assignments/{old_id}/acknowledge-on-behalf",
            json={"reason": "closing through the dead row"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("not the card's live one", r.json()["detail"])
        # the LIVE row never moved and no ack sealed
        state, assignee, acked_by, acked = self._row_by_id_live(card)
        self.assertEqual((state, assignee, acked),
                         ("assigned", "switchboard-night", None),
                         "the stale-row path REACHED the live row")
        self.assertEqual(
            self._staged("assign.acknowledged", "by", "switchboard-night"), [],
            "a fabricated statement STAGED through the dead row")
        self._sign_in()

    def _row_by_id_live(self, card):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, assignee_ref, acknowledged_by, "
                "acknowledged_at FROM spine.assignment_states "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND state = 'assigned'", (TENANT, card))
            return cur.fetchone()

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
                                card_id=rival_card, sent_ago_minutes=999,
                                stale=True)
        with self.rival.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                "sealed_cascade, phase, escalated_at, manual_required_at) "
                "VALUES (%s, %s, 'none_configured', 'manual_required', "
                "now(), now())", (RIVAL, rival_page))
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

    # ── the 4AM council's assign forks (2026-08-29 · 0122) ────────────

    def _row_by_id(self, assignment_id):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, assignee_ref, assigned_by, acknowledged_at, "
                "acknowledged_by FROM spine.assignment_states "
                "WHERE assignment_id = %s", (assignment_id,))
            return cur.fetchone()

    def test_a_GHOST_seat_refuses_at_assign_time_and_writes_NOTHING(self):
        """VALIDATE-AT-ASSIGN, the locked-room cure: a seat the
        operators directory has never witnessed refuses 409 with the
        store's own sentence, and no row lands — the assignment that no
        seat could ever acknowledge is now unmintable. The refusal is a
        CONFLICT with the directory (the ref is shape-lawful), so it
        rides the 409 mold, not the malformed-body 422."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "gh0st-seat",
                                   "ack_minutes": 30})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("matches no operator seat", r.json()["detail"])
        self.assertIn("locked room", r.json()["detail"],
                      "the sentence lost the harm it exists to name")
        self.assertIsNone(self._assignment_row(card),
                          "a refused ghost-seat assign WROTE a row")
        # …and the validator binds the REASSIGN target too (the same
        # room with a second door): a real assignment cannot be
        # redirected to a ghost, and the open row stands unmoved.
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        r = self.client.post(
            f"/api/console/assignments/{assignment_id}/reassign",
            json={"assignee_ref": "gh0st-seat", "ack_minutes": 30,
                  "reason": "sending it to the night seat"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("matches no operator seat", r.json()["detail"])
        self.assertEqual(self._row_by_id(assignment_id)[0], "assigned",
                         "a refused reassign MOVED the open row")

    def test_a_GHOST_or_DEPARTED_seat_is_refused_WITHOUT_its_ref(self):
        """Door 4472 A2: both VALIDATE-AT-ASSIGN refusals quoted the ref the
        dispatcher typed. Each now states its fact alone, on the assign door
        and the reassign door, and nothing is written."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash, active) VALUES (%s,%s,"
                "'Departed Seat',crypt(%s,gen_salt('bf')),false)",
                (TENANT, GONE, PW))
        facts = {GHOST: "matches no operator seat", GONE: "has left"}
        card = self._card()
        self._sign_in()

        def refused(url, body, ref):
            r = self.client.post(url, json=body)
            self.assertEqual(r.status_code, 409, r.text)
            self.assertIn(facts[ref], r.json()["detail"])
            pieces = {ref[i:i + 6] for i in range(len(ref) - 5)}
            self.assertEqual(sorted(p for p in pieces if p in r.text), [],
                             "the refusal quoted the ref back")

        for ref in facts:
            with self.subTest(door="assign", ref=ref):
                refused(f"/api/console/cards/{card}/assign",
                        {"assignee_ref": ref, "ack_minutes": 30}, ref)
        self.assertIsNone(self._assignment_row(card),
                          "a refused assign WROTE a row")
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        assignment_id = r.json()["assignment_id"]
        for ref in facts:
            with self.subTest(door="reassign", ref=ref):
                refused(f"/api/console/assignments/{assignment_id}/reassign",
                        {"assignee_ref": ref, "ack_minutes": 30,
                         "reason": "sending it to the night seat"}, ref)
        self.assertEqual(self._row_by_id(assignment_id)[0], "assigned",
                         "a refused reassign MOVED the open row")

    def test_the_REASSIGN_closes_the_old_row_mints_the_new_and_seals_BOTH(
            self):
        """The ruled edge, end to end: old row → 'reassigned' (its seal
        naming from/to/by/reason, the SESSION human's own act), new row
        'assigned' to the new seat with its own `assign.assigned`, both
        folding clean; the lane then carries the NEW assignment only."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 45})
        old_id = r.json()["assignment_id"]
        r = self.client.post(
            f"/api/console/assignments/{old_id}/reassign",
            json={"assignee_ref": "grounds-night", "ack_minutes": 30,
                  "reason": "facilities-day is off shift until Monday"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["reassigned_by"], HANDLE)
        new_id = r.json()["assignment_id"]
        self.assertNotEqual(new_id, old_id,
                            "the reassign reused the old row instead of "
                            "minting the new assignment")
        self.assertEqual(self._row_by_id(old_id),
                         ("reassigned", "facilities-day", HANDLE, None,
                          None),
                         "the old row is not closed history")
        state, assignee, by, acked_at, _ = self._row_by_id(new_id)
        self.assertEqual((state, assignee, by, acked_at),
                         ("assigned", "grounds-night", HANDLE, None))
        why = "facilities-day is off shift until Monday"
        staged = self._staged_reassignments(card)
        self.assertEqual(len(staged), 1,
                         "the closure did not seal, or sealed twice")
        self.assertEqual(staged[0]["reason"], why)
        self.assertEqual(staged[0]["from"], "facilities-day")
        self.assertEqual(staged[0]["to"], "grounds-night")
        self.assertEqual(staged[0]["by"], HANDLE)
        self.assertEqual(staged[0]["_actor"], {"type": "human",
                                               "ref": HANDLE})
        new_seal = self._staged("assign.assigned", "assignment_id", new_id)
        self.assertEqual(len(new_seal), 1,
                         "the new assignment did not seal its own act")
        self.assertEqual(new_seal[0]["assignee"], "grounds-night")
        self._fold_clean()
        sealed = self.conn.execute(
            "SELECT actor_type, actor_ref, card_id::text, payload->>'from', "
            "payload->>'to', payload->>'by', payload->>'reason' "
            "FROM spine.events WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'assign.reassigned'", (TENANT, card)).fetchall()
        self.assertEqual(sealed, [("human", HANDLE, card, "facilities-day",
                                   "grounds-night", HANDLE, why)])
        mine = [a for a in self._read()["assignments"]
                if a["card_id"] == card]
        self.assertEqual([a["assignment_id"] for a in mine], [new_id],
                         "the lane shows the closed history, or lost the "
                         "live hand-off")

    def test_a_REASSIGN_overtaken_by_another_never_closes_the_seat_it_did_not_name(
            self):
        """Two redirects of one hand-off, both past the route's guard: the
        first commits before the second's write, and the second is refused."""
        from packages.spine.api import console_api
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        named = r.json()["assignment_id"]

        def redirect(to):
            return self.client.post(
                f"/api/console/assignments/{named}/reassign",
                json={"assignee_ref": to, "ack_minutes": 30,
                      "reason": "facilities-day does not answer the radio"})

        store_reassign, first = console_api.reassign, []

        def overtaken(conn, **kw):
            with mock.patch.object(console_api, "reassign", store_reassign):
                first.append(redirect("grounds-night"))
            return store_reassign(conn, **kw)

        with mock.patch.object(console_api, "reassign", overtaken):
            second = redirect("switchboard-night")
        self.assertEqual([r.status_code for r in first], [200])
        self.assertEqual(
            [(p["from"], p["to"]) for p in self._staged_reassignments(card)],
            [("facilities-day", "grounds-night")],
            "the second redirect closed an assignment it did not name")
        self.assertEqual(
            self._row_by_id(first[0].json()["assignment_id"])[:2],
            ("assigned", "grounds-night"))
        self.assertEqual(second.status_code, 409, second.text)
        self.assertIn("not the card's live one", second.json()["detail"])

    def test_an_ACKNOWLEDGED_assignment_REFUSES_the_reassign(self):
        """An acknowledged assignment is someone WORKING — taking work
        off a person who said 'I have it' is a different decision, and
        this edge refuses it with its own sentence, writing nothing."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": HANDLE,
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        self.client.post(
            f"/api/console/assignments/{assignment_id}/acknowledge",
            json={})
        r = self.client.post(
            f"/api/console/assignments/{assignment_id}/reassign",
            json={"assignee_ref": "grounds-night", "ack_minutes": 30,
                  "reason": "trying to take acknowledged work"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("ACKNOWLEDGED", r.json()["detail"])
        self.assertIn("different decision", r.json()["detail"])
        self.assertEqual(self._row_by_id(assignment_id)[0],
                         "assignee_acknowledged",
                         "a refused reassign moved an acknowledged row")
        self.assertEqual(
            self._staged_reassignments(card), [],
            "a refused reassign STAGED a closure")

    def test_the_swept_ack_clock_IGNORES_reassigned_history(self):
        """The escalation arm's WHERE covers `state = 'assigned'` only
        (verified against escalation.py's third arm), so a 'reassigned'
        row whose old deadline has long passed is HISTORY, not debt.
        Anchored by a positive control — an overdue row left open on a
        second card DOES open its task — so a broken sweep cannot pass
        this as a vacuous zero."""
        from packages.spine.escalation import sweep_stale
        self._sign_in()
        # the reassigned card: overdue, then redirected with fresh clock.
        card = self._card()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        old_id = r.json()["assignment_id"]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.assignment_states SET "
                        "assigned_at = now() - interval '2 hours', "
                        "ack_deadline = now() - interval '90 minutes' "
                        "WHERE assignment_id = %s", (old_id,))
        r = self.client.post(
            f"/api/console/assignments/{old_id}/reassign",
            json={"assignee_ref": "grounds-night", "ack_minutes": 240,
                  "reason": "redirected before the sweep"})
        self.assertEqual(r.status_code, 200, r.text)
        # the anchor: a second card's assignment, overdue and left open.
        anchor = self._card()
        r = self.client.post(f"/api/console/cards/{anchor}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.assignment_states SET "
                        "assigned_at = now() - interval '2 hours', "
                        "ack_deadline = now() - interval '90 minutes' "
                        "WHERE assignment_id = %s",
                        (r.json()["assignment_id"],))
        sweep_stale(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.escalation_tasks "
                        "WHERE tenant_id = %s AND kind = 'assignment_ack' "
                        "AND card_id IN (%s, %s)", (TENANT, card, anchor))
            swept = {str(c) for (c,) in cur.fetchall()}
        self.assertIn(anchor, swept,
                      "the anchor's overdue open assignment did not "
                      "escalate — the sweep is broken and the zero below "
                      "proves nothing")
        self.assertNotIn(card, swept,
                         "the sweep escalated a 'reassigned' history row "
                         "— redirected work is being paged as if still "
                         "owed by the old seat")

    def test_the_ON_BEHALF_close_is_the_DISPATCHERS_own_sealed_act(self):
        """The third fork: a witnessed seat that is NOT the assignee
        closes the ack with a typed reason. The row records the
        DISPATCHER in `acknowledged_by` (0122's by-column), the seal is
        `assign.acknowledged_on_behalf` with the dispatcher as its HUMAN
        actor and the absent assignee under `for` — never the
        assignee's own statement — and it folds clean. The plain-ack
        403 keeps standing one witness over (`test_an_OTHER_SEATS_ack_
        refuses_403…`): this route is the lawful door, not a hole in
        that wall."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        r = self.client.post(
            f"/api/console/assignments/{assignment_id}"
            "/acknowledge-on-behalf",
            json={"reason": "facilities-day radioed in from the roof"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["acknowledged_by"], HANDLE)
        self.assertEqual(r.json()["on_behalf_of"], "facilities-day")
        state, assignee, _, acked_at, acked_by = self._row_by_id(
            assignment_id)
        self.assertEqual(state, "assignee_acknowledged")
        self.assertIsNotNone(acked_at)
        self.assertEqual(acked_by, HANDLE,
                         "the row does not name the DISPATCHER as the "
                         "closer — the act is being dressed as the "
                         "assignee's")
        self.assertEqual(assignee, "facilities-day",
                         "the close rewrote the assignee")
        staged = self._staged("assign.acknowledged_on_behalf", "for",
                              "facilities-day")
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["by"], HANDLE)
        self.assertIn("radioed", staged[0]["reason"])
        self.assertEqual(staged[0]["_actor"], {"type": "human",
                                               "ref": HANDLE},
                         "the seal's actor is not the dispatcher — a "
                         "human act minted in the absent person's name")
        self._fold_clean()
        sealed = self._sealed("assign.acknowledged_on_behalf", "for",
                              "facilities-day")
        self.assertEqual(len(sealed), 1)
        self.assertEqual((sealed[0][0], sealed[0][1]), ("human", HANDLE))
        # a second close (either flavor) refuses on the store's sentence.
        again = self.client.post(
            f"/api/console/assignments/{assignment_id}"
            "/acknowledge-on-behalf",
            json={"reason": "second close"})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn("already acknowledged", again.json()["detail"])

    def test_the_new_bodies_refuse_EXTRAS_and_INVISIBLE_reasons_422(self):
        """The forbidden-extras family, sixth and seventh instances: a
        reassign smuggling a `by`, an on-behalf smuggling a `for`, and a
        zero-width reason on each → 422, nothing written."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        for url, body in (
                (f"/api/console/assignments/{assignment_id}/reassign",
                 {"assignee_ref": "grounds-night", "ack_minutes": 30,
                  "reason": "x", "by": "somebody-else"}),
                (f"/api/console/assignments/{assignment_id}/reassign",
                 {"assignee_ref": "grounds-night", "ack_minutes": 30,
                  "reason": "​"}),
                (f"/api/console/assignments/{assignment_id}"
                 "/acknowledge-on-behalf",
                 {"reason": "x", "for": "somebody-else"}),
                (f"/api/console/assignments/{assignment_id}"
                 "/acknowledge-on-behalf",
                 {"reason": "​"}),
        ):
            r = self.client.post(url, json=body)
            self.assertEqual(r.status_code, 422, f"{url}: {r.text}")
        state, assignee, _, acked_at, acked_by = self._row_by_id(
            assignment_id)
        self.assertEqual((state, assignee, acked_at, acked_by),
                         ("assigned", "facilities-day", None, None),
                         "a refused body WROTE")

    def test_a_TERMINALED_cards_stuck_assignment_LEAVES_the_lane(self):
        """The terminal-orphan cure: the read excludes terminal bases
        with the escalation arm's own list, so the lane stops showing a
        row no act can clear — while the ROW ITSELF stands untouched in
        the table (its no-honest-end residue is real and ⚑ on the sheet
        until a VOID edge exists). The ack and the reassign both still
        refuse it at the store's terminal guard."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": "facilities-day",
                                   "ack_minutes": 30})
        assignment_id = r.json()["assignment_id"]
        self.assertIn(assignment_id,
                      [a["assignment_id"] for a in
                       self._read()["assignments"]],
                      "the live assignment never reached the lane, so "
                      "its vanishing below proves nothing")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'closed_not_campus' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card))
        self.assertNotIn(assignment_id,
                         [a["assignment_id"] for a in
                          self._read()["assignments"]],
                         "a terminal'd card's orphaned assignment is "
                         "still listed — a row on the lane no act can "
                         "ever clear")
        self.assertEqual(self._row_by_id(assignment_id)[0], "assigned",
                         "the cure MOVED the row — vanishing from the "
                         "read is triage; the table keeps the orphan "
                         "honestly until the void edge")
        r = self.client.post(
            f"/api/console/assignments/{assignment_id}/reassign",
            json={"assignee_ref": "grounds-night", "ack_minutes": 30,
                  "reason": "trying to move a closed card's work"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("TERMINAL", r.json()["detail"])

    # ── F-008 (A): the human's console close (2026-09-24) ─────────────

    def _work_order(self, card, *, conn=None, tenant=TENANT):
        """A `linked` work order through the REAL own-store path — the
        lease, the packet, the three seals — so the close meets the row
        production would hand it."""
        from packages.spine.workorder.contract import Created
        from packages.spine.workorder.store import OwnStore, draft_work_order
        conn = conn or self.conn
        wo, out = draft_work_order(conn, tenant_id=tenant, card_id=card,
                                   port=OwnStore(conn, tenant))
        self.assertIsInstance(out, Created)
        return wo

    def _wo_state(self, wo, *, conn=None, tenant=TENANT):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT state FROM spine.work_orders "
                        "WHERE tenant_id = %s AND wo_id = %s", (tenant, wo))
            return cur.fetchone()[0]

    def test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings(
            self):
        """**F-008 (A)'s DOOR — the "console close, AC-7 debt"
        `workorder/store.py` named.** A witnessed seat closes a work order
        with a typed cause: the row closes, `workorder.closed {cause,
        reason}` seals with the SESSION's human as its actor — never
        `system_job` — and folds as a human act, and a `done` cause walks
        the card to `work_done` (and not one step past: no
        `verification.*` word). The refusals are the siblings': 401 flat
        with nothing written; 422 for a cause outside the set, a missing
        cause, a body naming the closer, a note that is not one visible
        plain line; 404 FLAT for an absent and a rival campus's id alike,
        the rival's row untouched; 409 with the store's own sentence for
        a work order no longer closable. And (ruling 115, 2026-09-25) the
        machine's "no human asserted it" never rides this human's seal."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, "
                "protect) VALUES (%s,'active','owner_assigned',"
                "'impact_assessing') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
        wo = self._work_order(card)
        url = f"/api/console/work-orders/{wo}/close"
        # ── 401: no session, nothing written ─────────────────────────
        self.client.cookies.clear()
        r = self.client.post(url, json={"cause": "done"})
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"])
        self.assertEqual(self._wo_state(wo), "linked",
                         "an unwitnessed caller CLOSED a work order")
        # ── 422: the body is the cause and a note, and nothing else ──
        self._sign_in()
        for body in ({"cause": "finished"}, {},
                     {"cause": "done", "closed_by": "somebody-else"},
                     {"cause": "done", "note": "​"},
                     {"cause": "done", "note": "line one\nline two"}):
            r = self.client.post(url, json=body)
            self.assertEqual(r.status_code, 422, f"{body}: {r.text}")
        self.assertEqual(self._wo_state(wo), "linked",
                         "a refused body CLOSED the work order")
        self.assertEqual(self._staged("workorder.closed", "wo_id", wo), [],
                         "a refused body sealed a close")
        # ── 404 FLAT: absent and cross-campus are one answer ─────────
        rival_wo = self._work_order(self._card(conn=self.rival,
                                               tenant=RIVAL),
                                    conn=self.rival, tenant=RIVAL)
        a = self.client.post(f"/api/console/work-orders/{uuid.uuid4()}"
                             "/close", json={"cause": "done"})
        b = self.client.post(f"/api/console/work-orders/{rival_wo}/close",
                             json={"cause": "done"})
        self.assertEqual((a.status_code, b.status_code), (404, 404))
        self.assertEqual(a.json()["detail"], b.json()["detail"],
                         "absent and cross-campus answer DIFFERENTLY — an "
                         "enumeration oracle")
        self.assertEqual(self._wo_state(rival_wo, conn=self.rival,
                                        tenant=RIVAL), "linked",
                         "this seat CLOSED a rival campus's work order")
        # ── the human's close: assigned, acknowledged, then done ─────
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": HANDLE,
                                   "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.post(f"/api/console/assignments/"
                             f"{r.json()['assignment_id']}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        note = "the opener cycles on power and by hand"
        r = self.client.post(url, json={"cause": "done", "note": note})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"wo_id": wo, "state": "closed",
                                    "cause": "done", "closed_by": HANDLE})
        self.assertEqual(self._wo_state(wo), "closed")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card))
            self.assertEqual(cur.fetchone(), ("active", "work_done"),
                             "the human's done close did not walk the "
                             "card to work_done")
        staged = self._staged("workorder.closed", "wo_id", wo)
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["_actor"], {"type": "human",
                                               "ref": HANDLE},
                         "the close sealed a machine actor — the human who "
                         "closed it is missing from the record")
        self.assertEqual((staged[0]["cause"], staged[0]["reason"]),
                         ("done", note))
        self._fold_clean()
        sealed = self._sealed("workorder.closed", "wo_id", wo)
        self.assertEqual(len(sealed), 1)
        self.assertEqual((sealed[0][0], sealed[0][1]), ("human", HANDLE),
                         "the close folded as system_job")
        # ruling 115's F3: the machine's "no human asserted it" never rides
        # a human's close (`test_workorder`'s machine-done witness has F1-F4).
        self.assertNotIn("human_asserted", sealed[0][2],
                         "the proof says no human asserted a close the "
                         "session's named human made")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal LIKE 'verification.%%'",
                        (TENANT, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a close sealed a verification word")
        # ── 409: a closed work order is not closable again ───────────
        again = self.client.post(url, json={"cause": "released"})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn("was not in", again.json()["detail"],
                      "the 409 does not carry the store's own sentence")
        self.assertEqual(len(self._staged("workorder.closed", "wo_id", wo)),
                         1, "a refused second close still sealed")


if __name__ == "__main__":
    unittest.main()
