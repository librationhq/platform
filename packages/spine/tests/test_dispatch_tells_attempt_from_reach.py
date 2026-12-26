"""The dispatch read tells a page nobody attempted from one attempted, and from one the text provider took (issue
562, slice 1a).

Writing a `spine.pages` row sends nothing; `page_delivery.py` records each try in `spine.page_delivery_attempts`.
On main the operator's lane (`GET /api/console/dispatch`) never read that table, so a page with no attempt, an
attempt with no answer, and an attempt the provider took all read the same, and the lane named only the seat on the
page row, not the seat the roster had texted. The failures this module refuses, each written before the code:

  A1  the issue's own trace: a queued SOS paged with no roster reads as sent; once a roster is set, the wrong seat
      is named (the row's, not the roster primary's that was texted);
  A2  try 1 `unknown`, then try 2: both are shown, in order;
  A3  a lost reply: the attempt reads `submitting` while it is, and never `accepted`, until a beat declares it;
  A4  a refusal is shown as refused, and the page stays listed;
  A5  an endpoint, a provider or client reference, a lease or the wire's name leaks into the read;
  A6  one page's attempts are attached to another page;
  A7  a roster changed while a page is open renames the seat an earlier attempt went to;
  A8  the primary does not answer and the backup is tried: both seats are shown, each on its own attempt.

Everything enters by public doors: the SMS webhook, the intake drain, `worker.beat` (with `now`, `send_clock` and the
window passed in, never the wall clock), the roster route, and the lane as the signed-in fictional seat (0092's
`dean-rivera`). Deadlines on the database clock are aged by a row write, as the existing witnesses do; nothing
sleeps. Each test builds its own fictional campus, so no test reads another's rows. The SMS seam is this module's
own small fake. Fictional data only.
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
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.worker import drain_tick  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import db_util, wired_campus  # noqa: E402

NOW = datetime(2026, 11, 24, 3, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's seeded fictional seat
ROW_SEAT = "desk-seat-five"                    # the campus's on-call contact, named on the page row
SEAT_A, EP_A = "oncall-seat-alder", "+16175550150"
SEAT_B, EP_B = "oncall-seat-birch", "+16175550151"
KEYS = {"slot", "try_no", "state", "seat_ref", "created_at", "observed_at"}


class Crash(Exception):
    """The wire failing between the send and its answer (an ordinary exception: the organ catches it)."""


class Wire:
    """The SMS seam's shape (`wire`, `send(*, endpoint, body, client_ref)`), recording each call, then accepting,
    refusing an endpoint, answering ambiguously, or crashing."""

    wire = "dispatchreadfake"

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


def _at(text):
    return None if text is None else datetime.fromisoformat(text)


class DispatchTellsAttemptFromReach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def setUp(self):
        """A fresh fictional campus: a synthetic tenant, 0092's seat copied onto it, one on-call contact."""
        self.t = str(uuid.uuid4())
        with psycopg.connect(db_util.DSN, autocommit=True) as setup:
            setup.execute("SELECT set_config('app.tenant_id',%s,false)", (self.t,))
            setup.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                          "VALUES (%s, %s, 'Fictional Dispatch Campus', true)", (self.t, "disp-" + self.t[:8]))
            for handle in (SEAT, SEAT_A, SEAT_B):   # roster seats are active operators (#547, #3159)
                setup.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                              "SELECT %s, %s, display_name, password_hash, true FROM spine.operators "
                              "WHERE tenant_id = %s AND handle = %s", (self.t, handle, db_util.TENANT, SEAT))
            setup.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                          (self.t, ROW_SEAT))
        env = mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": self.t,
                                           "SPINE_SESSION_SECRET": "fictional-dispatch-read-562"})
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.t,))

    # ── the doors ───────────────────────────────────────────────────────────
    def _beat(self, wire=None):
        return worker.beat(self.conn, tenant_id=self.t, adapter=wire, window_at=AFTER_HOURS, now=NOW,
                           send_clock=NOW)

    def _sign_in(self, handle=SEAT):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login", json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _roster(self, primary, backup=None):
        body = {"primary_ref": primary[0], "primary_endpoint": primary[1]}
        if backup:
            body.update(backup_ref=backup[0], backup_endpoint=backup[1])
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _lane(self):
        """The lane as the operator reads it: `{page_id: page}`, and the body's text."""
        self._sign_in()
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return {p["page_id"]: p for p in r.json()["pages"]}, r.text

    def _attempts(self, page, lane=None):
        """The page's attempts as the lane lists them, and the body's text."""
        lane, text = lane or self._lane()
        self.assertIn(page, lane, "the page left the lane unanswered")
        self.assertIn("attempts", lane[page], "the lane lists no delivery attempts for the page")
        return lane[page]["attempts"], text

    def _shown(self, page):
        """The page's attempts as `[(slot, try_no, state, seat_ref)]`."""
        return [(a["slot"], a["try_no"], a["state"], a["seat_ref"]) for a in self._attempts(page)[0]]

    # ── what a stranger reads in the table ─────────────────────────────────
    def _rows(self, page):
        """The page's attempt rows: `[(slot, try_no, state, roster_revision, attempt_id, client_ref,
        provider_ref, lease_token, created_at, observed_at)]`, oldest first."""
        return self.conn.execute(
            "SELECT slot, try_no, state, roster_revision, attempt_id::text, client_ref::text, provider_ref, "
            "lease_token::text, created_at, observed_at FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s ORDER BY created_at, attempt_id", (self.t, page)).fetchall()

    def _times_agree(self, page):
        """The read's created and observed times are the rows' own, in the rows' order."""
        listed, _ = self._attempts(page)
        self.assertEqual([(_at(a["created_at"]), _at(a["observed_at"])) for a in listed],
                         [(r[8], r[9]) for r in self._rows(page)])

    def _breach(self):
        """FIXTURE: a received card nobody moved past its clock. The next beat's stale organ opens its task and
        organ 8 pages it; returns the card id."""
        card = str(self.conn.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') "
                                     "RETURNING card_id", (self.t,)).fetchone()[0])
        self.conn.execute("UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                          "WHERE tenant_id = %s AND card_id = %s", (self.t, card))
        return card

    def _page_of(self, card):
        [(page,)] = self.conn.execute(
            "SELECT p.page_id::text FROM spine.pages p JOIN spine.escalation_tasks t ON t.tenant_id = p.tenant_id "
            "AND t.task_id = p.subject_id WHERE p.tenant_id = %s AND t.tenant_id = %s AND t.card_id = %s",
            (self.t, self.t, card)).fetchall()
        return page

    def _clean(self, out, *allowed):
        self.assertEqual(set(out["errors"]), set(allowed), out["errors"])

    def _queued_sos_page(self):
        """The issue's trace: the SMS cap filled, a fictional SOS queued, the drain, one beat with no roster and
        no SMS seam. Returns the one page that beat recorded."""
        n = 0
        while damper.headroom(self.conn, tenant_id=self.t, source_channel="member_sms") > 0:
            r = self.client.post("/webhooks/sms/inbound", json={
                "from_number": "+12015550164", "body": f"the fictional lamp {n} in Alder Hall is out"})
            self.assertEqual(r.json()["disposition"], "admitted", r.text)
            n += 1
            self.assertLess(n, 50, "FIXTURE: the SMS cap was never reached")
        r = self.client.post("/webhooks/sms/inbound", json={"from_number": "+12015550165", "body": "SOS"})
        self.assertEqual((r.json()["disposition"], r.json()["emergency_redirect"]), ("queued", True), r.text)
        with mock.patch.dict(damper.ADMISSION, {"window_seconds": 0}):
            self.assertEqual(drain_tick(self.conn, tenant_id=self.t)["drained"], 1)
        out = self._beat()
        self._clean(out)
        self.assertEqual(out["page_delivery"], {"unconfigured": "oncall_roster"}, out["page_delivery"])
        [(page, kind, row_seat)] = self.conn.execute(
            "SELECT page_id::text, subject_kind, contact_ref FROM spine.pages WHERE tenant_id = %s",
            (self.t,)).fetchall()
        self.assertEqual((kind, row_seat), ("emergency_handoff", ROW_SEAT))
        return page

    # ── A1 ──────────────────────────────────────────────────────────────────
    def test_A1_a_queued_SOS_paged_with_NO_ROSTER_lists_NO_attempt_then_names_the_seat_the_roster_TEXTED(self):
        page = self._queued_sos_page()
        lane = self._lane()
        self.assertEqual((self._attempts(page, lane)[0], lane[0][page]["manual_required_at"]), ([], None),
                         "a page nobody attempted to deliver reads as attempted")
        self.assertEqual(self._rows(page), [])

        self._roster((SEAT_A, EP_A))
        wire = Wire()
        self._clean(self._beat(wire))
        self.assertEqual(self._shown(page), [("primary", 1, "accepted", SEAT_A)],
                         "the lane does not name the roster seat the page was texted to")
        lane, _ = self._lane()
        self.assertEqual(lane[page]["contact_ref"], ROW_SEAT)
        [row] = self._rows(page)
        self.assertEqual(row[3], self.conn.execute(
            "SELECT max(revision) FROM spine.oncall_roster WHERE tenant_id = %s", (self.t,)).fetchone()[0])
        self.assertEqual(wire.sent, [(EP_A, row[4])])
        self._times_agree(page)

    # ── A2 ──────────────────────────────────────────────────────────────────
    def test_A2_try_one_UNKNOWN_then_try_two_are_both_listed_IN_ORDER(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire(ambiguous=True)))
        page = self._page_of(card)
        self.assertEqual(self._shown(page), [("primary", 1, "unknown", SEAT_A)])
        self._clean(self._beat(Wire()))
        self.assertEqual(self._shown(page), [("primary", 1, "unknown", SEAT_A), ("primary", 2, "accepted", SEAT_A)])
        first, second = self._rows(page)
        self.assertEqual(second[5], first[4], "try 2 does not carry try 1's attempt as its client reference")
        self._times_agree(page)

    # ── A3 ──────────────────────────────────────────────────────────────────
    def test_A3_a_LOST_REPLY_reads_SUBMITTING_never_accepted_until_a_beat_declares_it_unknown(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        out = self._beat(Wire(crash=True))
        self._clean(out, "page_delivery")
        page = self._page_of(card)
        [row] = self._rows(page)
        [shown], text = self._attempts(page)
        self.assertEqual((shown["state"], shown["observed_at"]), ("submitting", None))
        self.assertNotIn(row[7], text, "the lease token reached the lane")

        self.conn.execute("UPDATE spine.page_delivery_attempts SET lease_until = now() - interval '1 second' "
                          "WHERE tenant_id = %s AND page_id = %s", (self.t, page))
        self.assertEqual(self._shown(page), [("primary", 1, "submitting", SEAT_A)],
                         "an attempt with no answer reads as more than started")
        seals = ("SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
                 "AND literal = 'page.delivery_attempted' AND payload->>'attempt_id' = %s")
        self.assertEqual(self.conn.execute(seals, (self.t, row[4])).fetchone()[0], 0)

        self._clean(self._beat(Wire()))
        first = self._attempts(page)[0][0]
        self.assertEqual((first["try_no"], first["state"]), (1, "unknown"))
        self.assertIsNotNone(first["observed_at"])
        self.assertEqual(self.conn.execute(seals, (self.t, row[4])).fetchone()[0], 1)
        self.assertEqual(self._rows(page)[0][2], "unknown")
        self._times_agree(page)

    # ── A4 ──────────────────────────────────────────────────────────────────
    def test_A4_a_REFUSED_delivery_is_shown_refused_and_the_page_STAYS_listed(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire(refuse={EP_A})))
        page = self._page_of(card)
        self.assertEqual(self._shown(page), [("primary", 1, "refused", SEAT_A)])
        [row] = self._rows(page)
        self.assertEqual((row[2], row[6]), ("refused", None))
        self._times_agree(page)

    # ── A5 ──────────────────────────────────────────────────────────────────
    def test_A5_an_attempt_carries_its_SIX_keys_and_NO_endpoint_reference_lease_or_wire(self):
        page = self._queued_sos_page()
        self._roster((SEAT_A, EP_A))
        self._clean(self._beat(Wire()))
        [shown], text = self._attempts(page)
        self.assertEqual(set(shown), KEYS)
        [row] = self._rows(page)
        self.assertIsNotNone(row[6])
        for needle in wired_campus.needles(EP_A) + [row[4], row[5], row[6], Wire.wire]:
            self.assertNotIn(needle, text, "a delivery detail the operator does not need reached the lane")

    # ── A6 ──────────────────────────────────────────────────────────────────
    def test_A6_attempts_are_listed_on_THEIR_OWN_page_only(self):
        self._roster((SEAT_A, EP_A))
        first_card = self._breach()
        self._clean(self._beat(Wire()))
        first = self._page_of(first_card)
        before, _ = self._attempts(first)
        self.assertEqual(len(before), 1)
        second_card = self._breach()
        out = self._beat()  # no SMS seam: the second page is recorded and nothing is attempted
        self._clean(out)
        second = self._page_of(second_card)
        lane = self._lane()
        self.assertEqual((self._attempts(second, lane)[0], self._attempts(first, lane)[0]), ([], before))
        self.assertEqual(self._rows(second), [])

    # ── A7 ──────────────────────────────────────────────────────────────────
    def test_A7_a_roster_CHANGED_while_the_page_is_open_keeps_the_seat_the_attempt_WENT_to(self):
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self._roster((SEAT_B, EP_B))
        self.assertEqual(self._shown(page), [("primary", 1, "accepted", SEAT_A)],
                         "the lane names the current roster's seat for an attempt made to another")
        [row] = self._rows(page)
        self.assertLess(row[3], self.conn.execute(
            "SELECT max(revision) FROM spine.oncall_roster WHERE tenant_id = %s", (self.t,)).fetchone()[0])

    # ── A8 ──────────────────────────────────────────────────────────────────
    def test_A8_the_primary_does_not_answer_and_the_BACKUP_is_tried_each_seat_on_its_own_attempt(self):
        self._roster((SEAT_A, EP_A), (SEAT_B, EP_B))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self.assertEqual(self._shown(page), [("primary", 1, "accepted", SEAT_A)])
        self.conn.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                          "WHERE tenant_id = %s AND page_id = %s", (self.t, page))
        wire = Wire()
        self._clean(self._beat(wire))
        self.assertEqual(self._shown(page), [("primary", 1, "accepted", SEAT_A), ("backup", 1, "accepted", SEAT_B)])
        self.assertEqual([r[0] for r in self._rows(page)], ["primary", "backup"])
        self.assertEqual([s[0] for s in wire.sent], [EP_B])
        self._times_agree(page)

    # ── found by the kill table (commit 3) ─────────────────────────────────
    def test_A9_an_ANSWERED_page_with_attempts_leaves_the_lane_and_the_lane_still_ANSWERS(self):
        """A read of every attempt row, not only the listed pages', met an answered page's rows and blanked the
        whole lane with a 500 (kill K07)."""
        self._roster((SEAT_A, EP_A))
        answered_card = self._breach()
        self._clean(self._beat(Wire()))
        answered = self._page_of(answered_card)
        waiting_card = self._breach()
        self._clean(self._beat(Wire(refuse={EP_A})))
        waiting = self._page_of(waiting_card)
        self._sign_in(SEAT_A)
        r = self.client.post(f"/api/console/pages/{answered}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        lane, _ = self._lane()
        self.assertNotIn(answered, lane)
        self.assertEqual(self._shown(waiting), [("primary", 1, "refused", SEAT_A)])
        self.assertEqual(len(self._rows(answered)), 1)

    def test_A10_another_campus_s_roster_at_the_SAME_revision_never_names_the_seat(self):
        """The attempt's seat is joined on revision and slot; another campus holds the same numbers (kills K11, K12
        are each one of two campus legs; this holds the pair)."""
        rival = str(uuid.uuid4())
        with psycopg.connect(db_util.DSN, autocommit=True) as setup:
            setup.execute("SELECT set_config('app.tenant_id',%s,false)", (rival,))
            setup.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                          "VALUES (%s, %s, 'Fictional Rival Campus', true)", (rival, "rival-" + rival[:8]))
            setup.execute("INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) "
                          "VALUES (%s, 1, 'primary', 'rival-seat-cedar', '+16175550152', 'rival-lead')", (rival,))
        self._roster((SEAT_A, EP_A))
        card = self._breach()
        self._clean(self._beat(Wire()))
        page = self._page_of(card)
        self.assertEqual(self._rows(page)[0][3], 1, "FIXTURE: the two campuses' revisions differ")
        self.assertEqual(self._shown(page), [("primary", 1, "accepted", SEAT_A)])


if __name__ == "__main__":
    unittest.main()
