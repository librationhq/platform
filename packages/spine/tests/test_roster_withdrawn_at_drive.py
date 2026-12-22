"""#488 — A CONTACT THE ROSTER WITHDREW DURING A HOLD IS NOT TEXTED AT THE DRIVE.

Ruling 7 of 2026-09-02: "the roster's word wins at the drive: re-resolve the
live contact; none → withhold `no_endpoint` with the mint's own seal; the
last-inch task opens." Before #488 the drive asked consent of the row's own
address only (`send.py::_consent_why`): with the member's sole live contact
withdrawn while her notice was held, the lookup found nothing, nothing said
stop, and the bytes went to the old number, which may now be a stranger's. No
row became `endpoint_suppressed`, so no human was asked to reach her.

The failure modes these witness (#488's own, named before the code):
  W1 the drive hands the held text to the withdrawn number;
  W2 the row is withheld under a word the last inch does not read as owed,
     so no named human's follow-up opens;
  W3 the withholding's seal does not name the original delivery;
  W4 the rule over-reaches: a person with a contact still live is withheld
     on that channel, or followed up although she was reached;
  W5 a door into the drive other than the release skips the rule: the resume
     of a stranded notice, or the resend after an ambiguous outcome.

Every act is a public entry where the tree has one: a signed-in seat
approves through the console's route; `worker.beat` drives through fake
wires on a send clock passed in (`send_clock`, the beat's seam), derived from
the database's clock because the notice's own fences read that clock; the
signed escalations read is what a stranger checks (unsigned: 401). Two
shapes no product door makes on this tree are written directly and say so:
the WITHDRAWAL itself (no roster-sync writer exists; the only contact writers
are the STOP paths) and, for the resume, a notice a dead worker left
`dispatching` (`test_stop_during_hold`'s own crash-path shape).

The first person has no email: "sole contact" is her only contact. With an
email still live (W4's case), the released email is handed to her, her
provider reports it delivered, and nobody is asked to reach her.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import timedelta
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    RECONCILIATION_WINDOW, record_dlr)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "roster-withdrawn/v1"
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's seeded fictional seat
OWNER = "ops-lead"


class Phones:
    """The SMS seam's fake: no provider, no network. Records every number it
    is handed; for the numbers it is told to, the transport dies after the
    bytes left (the outcome nobody knows)."""

    wire = "fake"

    def __init__(self, ambiguous=()):
        self.ambiguous, self.sent = set(ambiguous), []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        if endpoint in self.ambiguous:
            raise SendAmbiguous("the transport died after the bytes left")
        return f"SM-rw-{client_ref[:8]}"


class Mail:
    """The email seam's fake: it records and accepts."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"EM-rw-{client_ref[:8]}"


def _letters():
    """An id fragment with no digits: a digit run is phone-shaped, and 0111's
    guard refuses a graph node id that could reach a person."""
    return uuid.uuid4().hex[:8].translate(str.maketrans("0123456789",
                                                        "ghijklmnop"))


class RosterWithdrawnAtDrive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (#488)',"
                "'2026-11-30','the roster-withdrawn campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"rw"}'))
        cls._phone = iter(range(140, 200))

    # ── fixture ──────────────────────────────────────────────────────
    def _number(self):
        return f"+1201555{next(self._phone):04d}"

    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _drafted(self, urgency, ref, *, email):
        """A card and its drafted notice for one hall whose one resident is
        `ref`, with an SMS contact and, when `email`, an email contact.
        Returns the notice id and her phone."""
        tag = _letters()
        space = f"space-rw-{tag}"
        anchor = self._db_now()
        phone = self._number()
        contacts = [("sms", phone)]
        if email:
            contacts.append(("email", f"{ref}@example.edu"))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, self.ontology, space, f"Roster Hall {tag}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, ref, space, anchor - timedelta(days=30),
                 anchor - timedelta(hours=1), anchor))
            for channel, endpoint in contacts:
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                    (T1, ref, channel, endpoint, anchor - timedelta(hours=1),
                     anchor))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref=OWNER,
                                   now=anchor, urgency=urgency)
        self.assertEqual(drafted["recipient_count"], 1, drafted)
        return drafted["notice_id"], phone

    def _withdraw(self, ref, channel):
        """THE ROSTER WITHDRAWS HER CONTACT, with no replacement. Written
        directly: it stands in for a roster sync, a writer no product door
        makes on this tree (the only contact writers are the STOP paths)."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s "
                        "AND channel = %s AND superseded_at IS NULL",
                        (T1, ref, channel))
            self.assertEqual(cur.rowcount, 1)

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _approve(self, notice):
        self._sign_in()
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            (card,) = cur.fetchone()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == str(notice)
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the outage affects this hall",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)

    def _beat(self, clock, phones=None, mail=None):
        """One beat on the send clock passed in (and the same instant as the
        beat's domain `now`)."""
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=phones or Phones(),
                          email_adapter=mail or Mail(), now=clock,
                          send_clock=clock)
        for organ in ("lifecycle", "dispatch", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, recipient_ref, channel, state, "
                "coalesce(detail,'') FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            return {(m, c): (d, s, x) for d, m, c, s, x in cur.fetchall()}

    def _withheld_seals(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'delivery.endpoint_suppressed' AND "
                        "payload->>'notice_id' = %s", (notice,))
            return [p for (p,) in cur.fetchall()]

    def _escalations(self, notice):
        """What a signed-in seat reads on the escalations list for this
        notice, and the unsigned read's status (R3: 401)."""
        self.client.cookies.clear()
        unsigned = self.client.get("/api/console/escalations").status_code
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        mine = {e["member_ref"]: (e["reason"], e["notice_owner_ref"])
                for e in r.json()["escalations"] if e["notice_id"] == notice}
        return unsigned, mine

    def _quiet_over(self, instant):
        """A quiet window covering `instant` (the campus clock and the
        global policy row restored afterwards) — `test_send_clock`'s own."""
        tz = "America/Los_Angeles"
        with self.conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants "
                        "WHERE tenant_id = %s", (T1,))
            old_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'quiet_hours'")
            old = cur.fetchone()[0]
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (tz, T1))

        def restore():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (old_tz, T1))
                cur.execute("UPDATE spine.send_policy SET value = %s "
                            "WHERE policy_key = 'quiet_hours'",
                            (json.dumps(old),))
        self.addCleanup(restore)
        local = instant.astimezone(ZoneInfo(tz))
        window = {"start": (local - timedelta(minutes=30)).strftime("%H:%M"),
                  "end": (local + timedelta(minutes=60)).strftime("%H:%M")}
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps(window),))

    def _assert_withheld_and_followed_up(self, notice, ref, phones):
        """W1, W2, W3 and the human's list, read from the receiving side:
        her follow-up is listed under the suppression's own reason."""
        self.assertEqual(
            phones.sent, [],
            "W1: the drive handed the held text to a number the roster "
            "withdrew — it may be a stranger's now")
        delivery_id, state, detail = self._rows(notice)[(ref, "sms")]
        self.assertEqual((state, detail), ("endpoint_suppressed",
                                           "no_endpoint"),
                         "W2: the withdrawn row does not carry the word the "
                         "last inch reads as still owed")
        seals = [p for p in self._withheld_seals(notice)
                 if p["member_ref"] == ref and p["channel"] == "sms"]
        self.assertEqual(len(seals), 1, seals)
        self.assertEqual(
            {k: seals[0].get(k) for k in ("delivery_id", "notice_id",
                                          "member_ref", "channel", "why")},
            {"delivery_id": delivery_id, "notice_id": notice,
             "member_ref": ref, "channel": "sms", "why": "no_endpoint"},
            "W3: the drive's seal does not name the original delivery")
        unsigned, listed = self._escalations(notice)
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed, {ref: ("endpoint_suppressed", OWNER)},
                         "W2: no named human is asked to reach her")

    # ── the witnesses ────────────────────────────────────────────────

    def test_a_a_HELD_text_to_a_WITHDRAWN_sole_contact_is_withheld_at_RELEASE(
            self):
        """W1, W2, W3. A routine notice is approved on the console's route
        while a quiet window holds her text; she has no email. The roster
        withdraws her one contact during the hold; the window ends and the
        beat's release drives the row."""
        ann = f"rw-ann-{_letters()}"
        notice, phone = self._drafted("routine", ann, email=False)
        start = self._db_now()
        self._quiet_over(start)
        self._approve(notice)
        held = Phones()
        self._beat(start, held)
        self.assertEqual(held.sent, [])
        self.assertEqual(self._rows(notice)[(ann, "sms")][1], "queued",
                         "the quiet window did not hold her text")
        self._withdraw(ann, "sms")
        phones = Phones()
        self._beat(start + timedelta(hours=2), phones)
        self._assert_withheld_and_followed_up(notice, ann, phones)

    def test_b_a_STRANDED_notice_s_RESUME_withholds_the_withdrawn_contact(
            self):
        """W5, the resume door. A notice a dead worker left `dispatching`
        with her text still queued (written directly: the crash-path shape
        `test_stop_during_hold` uses; approved by the compose step's
        `record_approval`, since the console route would also arm it on
        the rail). The roster withdraws her contact; the beat finds the
        notice stranded and `resume_send` drives it."""
        bo = f"rw-bo-{_letters()}"
        notice, phone = self._drafted("routine", bo, email=False)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=SEAT,
                        reason="the outage affects this hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state) "
                "VALUES (%s,%s,%s,'sms',%s,'queued')",
                (T1, notice, bo, phone))
        self._withdraw(bo, "sms")
        phones = Phones()
        out = self._beat(self._db_now() + timedelta(minutes=5), phones)
        self.assertEqual(out["dispatch"].get("resumed", {}).get("resumed"), 1,
                         out["dispatch"])
        self._assert_withheld_and_followed_up(notice, bo, phones)

    def test_c_the_RESEND_after_an_AMBIGUOUS_send_withholds_too(self):
        """W5, the resend door (`_resend_on_ambiguity`). An elevated notice
        is approved and sent at once; the transport dies after the bytes
        left, so nobody knows whether she got it. The roster then withdraws
        her contact. Past the reconciliation window the beat moves the row
        back to `queued` and the release drives it: it is withheld, not
        sent a second time to the withdrawn number."""
        cy = f"rw-cy-{_letters()}"
        notice, phone = self._drafted("elevated", cy, email=False)
        self._approve(notice)
        start = self._db_now()
        first = Phones(ambiguous={phone})
        self._beat(start, first)
        self.assertEqual(first.sent, [phone])
        self.assertEqual(self._rows(notice)[(cy, "sms")][1],
                         "outcome_ambiguous")
        self._withdraw(cy, "sms")
        phones = Phones()
        out = self._beat(start + RECONCILIATION_WINDOW + timedelta(minutes=1),
                         phones)
        self.assertEqual(out["dispatch"].get("reconcile", {}).get("resent"),
                         1, out["dispatch"])
        self._assert_withheld_and_followed_up(notice, cy, phones)

    def test_d_with_her_EMAIL_still_live_she_is_reached_and_nobody_is_tasked(
            self):
        """W4. The same hold, but she also has an email the roster did not
        touch. At release her text is withheld `no_endpoint` and her email
        is handed to its seam; her provider reports it delivered; no
        follow-up opens for her and nothing is listed."""
        di = f"rw-di-{_letters()}"
        notice, phone = self._drafted("routine", di, email=True)
        start = self._db_now()
        self._quiet_over(start)
        self._approve(notice)
        self._beat(start, Phones())
        self.assertEqual({k: v[1] for k, v in self._rows(notice).items()},
                         {(di, "sms"): "queued", (di, "email"): "queued"})
        self._withdraw(di, "sms")
        phones, mail = Phones(), Mail()
        later = start + timedelta(hours=2)
        self._beat(later, phones, mail)
        self.assertEqual(phones.sent, [], "W1: the withdrawn number was sent")
        self.assertEqual(mail.sent, [f"{di}@example.edu"],
                         "W4: her live email was not handed to its seam")
        rows = self._rows(notice)
        self.assertEqual(rows[(di, "sms")][1:], ("endpoint_suppressed",
                                                 "no_endpoint"))
        self.assertEqual(rows[(di, "email")][1], "dispatched")
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "recipient_ref = %s AND channel = 'email'",
                        (T1, notice, di))
            receipt = cur.fetchone()[0]
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered", channel="email")
        self._beat(later + timedelta(minutes=1))
        self.assertEqual(self._rows(notice)[(di, "email")][1],
                         "gateway_accepted")
        unsigned, listed = self._escalations(notice)
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed, {},
                         "W4: a person her email reached was followed up")


if __name__ == "__main__":
    unittest.main()
