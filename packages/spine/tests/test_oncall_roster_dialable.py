"""The on-call roster's door admits only the dialable fictional form (#502 slice two).

The failures this witnesses, named before the door changed:
- A roster number the door admits that slice one's adapter refuses. A page to it would be refused before any byte,
  and page delivery never re-sends a refusal: the on-call human is never paged.
- A door holding its own copy of the rule, drifting from the adapter's one definition (`is_dialable_fictional_number`).
- A non-fictional campus given a roster at all (it must still get 409, whatever the number's spelling).
- A number stored other than as it was sent.

Each witness goes through the public route (`PUT /api/console/oncall/roster`) with a signed-in seat. The end-to-end
witness then pages the roster's number through `page_delivery.beat`, handed slice one's `TwilioShapedSms` over the
separate-process provider fake, and reads the fake's own ledger: the number the route stored is the number the fake
received. That is the adapter given to page delivery directly, as a test may; `worker.main()` still wires no adapter
(slice three's wiring).

Fictional data only: every number here is the dialable form or is built at run time from parts.
"""
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402

from packages.spine import page_delivery, pii  # noqa: E402
from packages.spine.notify.twilio_shape import GEOGRAPHIC_AREA_CODES, TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402
from packages.spine.tests.test_page_delivery import _breach_page, _session, _tenant  # noqa: E402

A = db_util.TENANT                                  # synthetic (0001 seed)
C = "00000000-0000-4000-8000-000000000ac3"          # NOT synthetic, minted here
SEAT, PW = "dean-rivera", "meridian-sandbox"
REAL_DESK = "nr-c-desk"
ROUTE = "/api/console/oncall/roster"
DIALABLE = "+12015550161"
SENDER = "+12015550100"
ACCOUNT, SECRET = "fictional-account", "fictional-secret-placeholder"


def _full_width(text):
    return text.translate(str.maketrans("0123456789", "".join(chr(0xFF10 + d) for d in range(10))))


#: Every spelling the door must refuse on a fictional campus. Built at run time: each is refused on purpose.
REFUSED = {
    "short": "+1" + "555" + "0161",
    "short, dashed": "+1-" + "555" + "-0161",
    "local": "555" + "-0161",
    "local, unseparated": "555" + "0161",
    "formatted, bracketed": "(212) " + "555" + "-0161",
    "spaced, with an admitted code": "+1 201 " + "555" + " 0161",
    "a service code (911)": "+1911" + "555" + "0161",
    "toll-free (800)": "+1800" + "555" + "0161",
    "premium (900)": "+1900" + "555" + "0161",
    "the code 555": "+1555" + "555" + "0161",
    "geographic, not on the list (305)": "+1305" + "555" + "0161",
    "a trailing space": DIALABLE + " ",
    "a leading space": " " + DIALABLE,
    "full-width digits": _full_width(DIALABLE),
    "an extension": DIALABLE + ";ext=1",
}


class TheRosterDoorOnTheFictionalCampus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = A
        os.environ["SPINE_SESSION_SECRET"] = "fictional-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = _session(A)
        with cls.conn.cursor() as cur:
            for handle in ("nr-oncall", "nr-backup"):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) ON CONFLICT DO NOTHING",
                    (A, handle, f"Seat {handle}", PW))
        r = cls.client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.text

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def put(self, primary, backup=None):
        body = {"primary_ref": "nr-oncall", "primary_endpoint": primary}
        if backup is not None:
            body.update(backup_ref="nr-backup", backup_endpoint=backup)
        return self.client.put(ROUTE, json=body)

    def roster(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT slot, endpoint FROM spine.oncall_roster WHERE tenant_id = %s AND revision = "
                        "(SELECT max(revision) FROM spine.oncall_roster WHERE tenant_id = %s) ORDER BY slot",
                        (A, A))
            return cur.fetchall()

    def test_the_DIALABLE_form_under_every_admitted_code_is_taken_and_stored_exactly(self):
        for area in sorted(GEOGRAPHIC_AREA_CODES):
            number = "+1" + area + "555" + "0161"
            with self.subTest(area=area):
                r = self.put(number, backup="+1" + area + "555" + "0162")
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(self.roster(), [("backup", "+1" + area + "555" + "0162"), ("primary", number)])

    def test_every_OTHER_spelling_is_refused_with_what_to_write_and_the_roster_is_unchanged(self):
        r = self.put(DIALABLE)
        self.assertEqual(r.status_code, 200, r.text)
        before = self.roster()
        for name, spelling in REFUSED.items():
            with self.subTest(name):
                r = self.put(spelling)
                self.assertEqual(r.status_code, 422, r.text)
                self.assertIn("a line from 0100 to 0199", r.text)  # the message says what to write
                self.assertEqual(pii.PHONE.findall(r.text.encode()), [])  # and carries no whole number
                r = self.put(DIALABLE, backup=spelling)
                self.assertEqual(r.status_code, 422, r.text)
                self.assertEqual(self.roster(), before)

    def test_a_number_the_route_STORED_is_the_number_a_page_carries_to_the_PROVIDERS_LEDGER(self):
        """End to end, as far as this tree goes without the wiring: the route stores the number; the page lane
        writes a page; page delivery, handed slice one's adapter, sends it; the separate-process fake's own ledger
        shows that very number and the page's body."""
        number = "+1" + "617" + "555" + "0171"
        r = self.put(number)
        self.assertEqual(r.status_code, 200, r.text)
        page, _card, _task = _breach_page(self.conn, A)
        fake = FakeProvider(account=ACCOUNT, secret=SECRET, sender=SENDER)
        self.addCleanup(fake.stop)
        adapter = TwilioShapedSms(port=fake.port, account=ACCOUNT, secret=SECRET, sender=SENDER,
                                  connect_seconds=0.5, total_seconds=3.0)
        out = page_delivery.beat(self.conn, tenant_id=A, wire=adapter)
        self.assertEqual(out["accepted"], 1, out)
        [row] = fake.rows()
        self.assertEqual((row["to_number"], row["from_number"], row["decision"]), (number, SENDER, "accepted"))
        self.assertEqual(row["body"].decode(), page_delivery.PAGE_BODY.format(page_id=page))
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, provider_ref, wire FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s AND page_id = %s", (A, page))
            self.assertEqual(cur.fetchall(), [("accepted", row["sid"], "fake")])


class TheRosterDoorOnARealCampus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = C
        os.environ["SPINE_SESSION_SECRET"] = "fictional-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = _session(C)
        with cls.conn.cursor() as cur:
            _tenant(cur, C, "nr-c", False)
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, %s, 'NR Desk', crypt(%s, gen_salt('bf')))", (C, REAL_DESK, PW))
        r = cls.client.post("/api/console/session/login", json={"handle": REAL_DESK, "password": PW})
        assert r.status_code == 200, r.text

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_a_campus_that_is_not_fictional_is_answered_EXACTLY_as_before(self):
        """Unchanged: a spelling inside the fictional register reaches the campus check and gets 409; one outside
        it is refused by the field's shape first (422), as it always was. The dialable rule never applies here."""
        for name, spelling in {"dialable": DIALABLE, **REFUSED}.items():
            with self.subTest(name):
                r = self.client.put(ROUTE, json={"primary_ref": "nr-c-oncall", "primary_endpoint": spelling})
                if pii.ALLOWED_PHONE.match(spelling.encode("utf-8")):
                    self.assertEqual(r.status_code, 409, r.text)
                    self.assertEqual(r.json()["detail"]["code"], "ROSTER_FICTIONAL_ONLY")
                else:
                    self.assertEqual(r.status_code, 422, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.oncall_roster WHERE tenant_id = %s", (C,))
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
