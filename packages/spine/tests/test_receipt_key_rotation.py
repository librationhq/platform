"""HER RECEIPT OUTLIVES A ROTATION OF ITS KEY (issue #601, first slice).

A person who reports a problem on the web door is handed a receipt and told
to keep it: "We cannot give it to you again." Until this change every receipt
was signed with the operators' session key, so re-setting that key (the
deploy's one documented rotation) voided every receipt anyone held: the walk
of 26 November 2026 read the same receipt 200, then 404 in a fresh process
after a fictional rotation. Her contests and their answers were still stored;
she could no longer reach them.

**WHAT IS BUILT** (`api/receipt_door.py`): a receipt key of its own,
`SPINE_RECEIPT_KEY` (current; signs and verifies), and one accepted key,
`SPINE_RECEIPT_KEY_ACCEPTED` (verifies only). Each is used only when present
and not blank, and then byte for byte as the environment holds it: a byte
that is not UTF-8 among visible characters (round two's O1, T11a and T11b),
spaces, a newline and letters outside ASCII (T11d); a value made only of
bytes that are not UTF-8 is blank (T11c). With
`SPINE_RECEIPT_KEY` unset or blank the current key is the session key,
exactly as on main; the one warning is for a blank value, and nothing is
logged when it is absent (T7c). The two receipt domains (a report's and
an un-anchored appeal's) ride these keys; every other token under the same
framing, the emergency guidance's render token among them, stays on the
session key alone.

**WHAT IS READ.** Every assertion reads what a public route serves: her page
(`GET /r/{receipt}`), her contest (`POST /r/{receipt}` and the report door's
JSON contest), the seat's console routes, the render callback. The tables
are read only to count stored contests and seals. A receipt reads no clock,
so no test reads one. "Rotated" changes the session secret as well, so that
main's answer is unambiguous. Each configuration is a `mock.patch.dict` over
the environment, scoped to one block; T1, T1b, T11a and T11b read her
receipt in a fresh interpreter, as a restarted server would, handed the
environment's bytes by the operating system.

**PARTS.** A (the accepted key and the domain scope): T1, T1b, T2, T3, T5,
T6, T7's first two legs, T7c, T10a, T10c. B (the dedicated key): T4, T5b,
T7's third leg, T8, T8b, T9, T10b, T11a to T11d. (Round two, 2026-11-27:
T5b, T8b and T10c answer the attack's W3, W1 and W2. 2026-11-30: T11a to
T11d answer its O1, T7c its surviving break A15.)

**NOT COVERED.** Words of its own for a revoked receipt (a later slice);
any expiry (the founder's, PLAN-V2 F-6); the access log; the deploy's secret
map, which does not yet name either variable. The operators' session
secret's own reader (`session._secret`) still encodes with "utf-8", so a
`SPINE_SESSION_SECRET` with a byte that is not UTF-8 fails as it does on
main; its change is issue 1018, not this one. Fictional campus, keys and
identities only; no key here is a real one.
"""
import base64
import contextlib
import hashlib
import hmac
import logging
import os
import pathlib
import subprocess
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_texts)

REPO = pathlib.Path(__file__).resolve().parents[3]
TENANT = db_util.TENANT
OTHER_TENANT = "00000000-0000-4000-8000-0000000000ff"
SEAT, ONCALL, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
TAKER = ONCALL
MARK = "DRAFT — not seated"
HELD = "You said this was wrong. A named human holds that."
UNHELD = "You said this was wrong."
ANSWERED = (" Answered: you should have been covered, and a correction "
            "follows. The person who checked found that you should have been "
            "told, and that we did not tell you.")

# Fictional keys: plain words, never a real one.
S0 = "fictional-session-secret-zero"
S1 = "fictional-session-secret-one"
S2 = "fictional-session-secret-two"
S3 = "fictional-session-secret-three"
K0 = "fictional-receipt-key-zero"
K1 = "fictional-receipt-key-one"
K2 = "fictional-receipt-key-two"
K3 = "fictional-receipt-key-three"
KEYS = (S0, S1, S2, S3, K0, K1, K2, K3)

#: Round two's O1: a fictional key with one byte that is not UTF-8 among
#: visible characters, as a tool that prints random bytes would give one.
#: The environment holds RAW_BYTES; Python reads the byte 0xff through
#: `surrogateescape` as U+DCFF, so RAW is what `os.environ` serves.
RAW = "fictional-receipt-key-\udcff-raw"
RAW_BYTES = b"fictional-receipt-key-\xff-raw"
#: What a reader that does not keep the byte would sign with instead:
#: errors "replace", "ignore", "backslashreplace", and an ASCII "?".
NEAR = (b"fictional-receipt-key-\xef\xbf\xbd-raw",
        b"fictional-receipt-key--raw",
        b"fictional-receipt-key-\\udcff-raw",
        b"fictional-receipt-key-?-raw")
#: Values made only of bytes that are not UTF-8, as served and as held.
ONLY_RAW = (("\udcff", b"\xff"),
            ("\udcff\udcfe\udc80\udcc3", b"\xff\xfe\x80\xc3"))

CURRENT, ACCEPTED = "SPINE_RECEIPT_KEY", "SPINE_RECEIPT_KEY_ACCEPTED"
LOGGER = "packages.spine.api.receipt_door"
#: The one warning, whole: it names the variable and nothing else.
WARNING = (f"WARNING:{LOGGER}:receipt door: SPINE_RECEIPT_KEY is set but "
           "blank; signing receipts with the session key")

#: A fresh interpreter that imports the app and reads one link, as a
#: restarted server would (test_receipt_every_contest's restart witness).
FRESH = (
    "import sys\n"
    "from fastapi.testclient import TestClient\n"
    "from packages.spine.api.app import app\n"
    "r = TestClient(app).get('/r/' + sys.stdin.read().strip())\n"
    "sys.stdout.buffer.write(b'%d\\n' % r.status_code + r.content)\n")


@contextlib.contextmanager
def keys(session, current=None, accepted=None):
    """One configuration: the session secret, and each receipt variable set
    or (None) absent. Everything is restored when the block ends."""
    with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": session}):
        for name, value in ((CURRENT, current), (ACCEPTED, accepted)):
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        yield


def _forged(tenant_id, report_id, domain, key):
    """A receipt-shaped token whose MAC the test computes itself, with the
    receipt door's framing, under `key` (bytes)."""
    report = uuid.UUID(str(report_id)).bytes
    mac = hmac.new(key, domain + uuid.UUID(str(tenant_id)).bytes + report,
                   hashlib.sha256).digest()[:16]
    return base64.urlsafe_b64encode(report + mac).rstrip(b"=").decode()


class ReceiptKeyRotation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": S0,
        })
        env.start()
        cls.addClassCleanup(env.stop)
        os.environ.pop(CURRENT, None)
        os.environ.pop(ACCEPTED, None)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        from packages.spine.api import receipt_door
        cls.api, cls.door = api, receipt_door
        cls.client = TestClient(api.app)
        cls.addClassCleanup(cls.client.close)
        cls.seat = TestClient(api.app)
        cls.addClassCleanup(cls.seat.close)
        # she never signs in and holds nothing but her link
        cls.her = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.her.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", (TENANT, ONCALL))

    def setUp(self):
        self.client.cookies.clear()
        self.her.cookies.clear()
        self.seat.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        # the burst clock held open by construction, not by speed
        self.enterContext(mock.patch.dict(
            damper.BURST, {"window_seconds": 3600}))

    # ── fixtures: her acts and the seat's, each through its public door ──
    def _rows(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self, words=None):
        tag = uuid.uuid4().hex[:12]
        response = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": (words or "The fictional {tag} hall light is "
                             "out.").format(tag=tag)})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "admitted")
        return response.json(), tag

    def _unanchored(self):
        """An appeal that names no report (ruling 252), and its receipt."""
        tag = uuid.uuid4().hex[:12]
        response = self.client.post("/api/reports", json={
            "reporter_ref": f"asks-{tag}@example.edu",
            "content_text": f"Nobody told me about the fictional {tag} annex.",
            "appeal": {"where": "Loop Annex", "when": "last Tuesday"}})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "appealed")
        self.assertTrue(response.json()["receipt"], "fixture: no receipt")
        return response.json()

    def _contest(self, receipt, words):
        response = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "appealed",
                         response.text)
        return response.json()

    def _sign_in(self, handle, client):
        signed_in = client.post("/api/console/session/login",
                                json={"handle": handle, "password": PW})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)

    def _holder(self, appeal_id, client):
        """The seat that holds this contest signs in; where nobody holds
        it, `TAKER` takes it over first (issue #651)."""
        [(holder,)] = self._rows(
            "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = %s", TENANT, appeal_id)
        if holder is None:
            self._sign_in(TAKER, client)
            taken = client.post(
                f"/api/console/appeals/{appeal_id}/take-over",
                json={"reason": "Fictional: nobody held this contest."})
            self.assertEqual(taken.status_code, 200, taken.text)
            holder = TAKER
        self._sign_in(holder, client)

    def _answer(self, appeal_id):
        self._holder(appeal_id, self.seat)
        response = self.seat.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": "should_have_been",
                  "reason": "The fictional notice was reviewed."})
        self.assertEqual(response.status_code, 200, response.text)

    def _stored(self, report_id):
        return self._rows(
            "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s", TENANT, report_id)[0][0]

    def _seals(self, card_id):
        return self._rows(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            TENANT, card_id)[0][0]

    # ── what she is served ──────────────────────────────────────────────
    def _opens(self, receipt, why):
        r = self.her.get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200,
                         f"{why}: her receipt does not open "
                         f"(status {r.status_code}, {r.text[-200:]!r})")
        self.assertNotIn(self.door.REFUSED, r.text)
        return r

    def _refused(self, response, why):
        nowhere = self.her.get("/r/x")
        self.assertEqual((response.status_code, response.content),
                         (404, nowhere.content),
                         f"{why}: not the one refusal page "
                         f"(status {response.status_code})")

    def _no_database(self):
        """`_conn` raises if anything asks for a connection."""
        return mock.patch.object(self.api, "_conn", side_effect=AssertionError(
            "a refused receipt reached the database"))

    def _fresh(self, receipt):
        """Her link read in a fresh interpreter under this configuration."""
        run = subprocess.run(
            [sys.executable, "-c", FRESH], input=receipt.encode(), cwd=REPO,
            env=dict(os.environ), capture_output=True, timeout=300)
        self.assertEqual(run.returncode, 0,
                         run.stderr.decode(errors="replace")[-3000:])
        return run.stdout

    # ── T1, T1b: the walk's case ─────────────────────────────────────────
    def test_T1_her_RECEIPT_opens_in_a_FRESH_PROCESS_after_a_ROTATION(self):
        """Her receipt and her contest, minted under {S1, K1}, read in a
        fresh interpreter under {S2, K2, accepted K1}: the same bytes."""
        with keys(S1, K1):
            report, tag = self._report()
            self._contest(report["receipt"],
                          f"Nobody told me the fictional {tag} hall was shut.")
            page = self._opens(report["receipt"], "before").content
            self.assertIn(HELD.encode(), page)
        with keys(S2, K2, K1):
            self.assertEqual(self._fresh(report["receipt"]), b"200\n" + page,
                             "a rotated fresh process reads her page "
                             "differently")

    def test_T1b_an_UNANCHORED_appeal_s_receipt_opens_after_a_ROTATION(self):
        with keys(S1, K1):
            asked = self._unanchored()
            page = self._opens(asked["receipt"], "before").content
        with keys(S2, K2, K1):
            self.assertEqual(self._fresh(asked["receipt"]), b"200\n" + page,
                             "a rotated fresh process reads her appeal's "
                             "page differently")

    # ── T2, T3: her contest still reaches a human ────────────────────────
    def test_T2_her_CONTEST_from_her_PAGE_is_STORED_after_a_ROTATION(self):
        with keys(S1, K1):
            report, tag = self._report()
            receipt, rid = report["receipt"], report["report_id"]
            first = self._contest(
                receipt, f"Nobody told me the fictional {tag} hall was shut.")
        self.assertEqual(self._stored(rid), 1)
        with keys(S2, K2, K1):
            # the seat's cookie is minted under S2; the first contest is
            # answered so a second calm one stands on its own (the fold)
            self._answer(first["appeal_id"])
            reply = self.her.post(f"/r/{receipt}", data={
                "why": f"I still say nobody told me about the {tag} hall."})
            self.assertEqual(reply.status_code, 200, reply.text[-300:])
        self.assertEqual(self._stored(rid), 2,
                         "her contest after the rotation was not stored")
        self.assertEqual(_page_texts(reply.text)[2:5], [
            f"Your contests {MARK}",
            f"Contest 1: {HELD}{ANSWERED} {MARK}",
            f"Contest 2: {HELD} {MARK}"],
            "her page does not lead with both contests, each in its state")

    def test_T3_the_JSON_CONTEST_on_her_old_receipt_is_APPEALED(self):
        with keys(S1, K1):
            report, tag = self._report()
        with keys(S2, K2, K1):
            self._contest(report["receipt"],
                          f"Nobody told me the fictional {tag} hall was shut.")
        self.assertEqual(self._stored(report["report_id"]), 1)

    # ── T4: the operators' key and hers are no longer one ────────────────
    def test_T4_re_setting_the_SESSION_secret_signs_seats_OUT_not_HER(self):
        from fastapi.testclient import TestClient
        seat = TestClient(self.api.app)
        self.addCleanup(seat.close)
        with keys(S1, K1):
            self._sign_in(SEAT, seat)
            self.assertEqual(
                seat.get("/api/console/session/whoami").status_code, 200)
            report, _ = self._report()
        with keys(S2, K1):
            self.assertEqual(
                seat.get("/api/console/session/whoami").status_code, 401,
                "an operator cookie outlived its session secret")
            self._opens(report["receipt"], "after the session secret moved")

    # ── T5: a key neither current nor accepted is revoked ────────────────
    def test_T5_a_REVOKED_key_opens_NOTHING_before_any_database(self):
        with keys(S1, K1):
            report, _ = self._report()
            asked = self._unanchored()
        with keys(S2, K2), self._no_database() as conn:
            for receipt in (report["receipt"], asked["receipt"]):
                self._refused(self.her.get(f"/r/{receipt}"), "revoked GET")
            self._refused(self.her.post(f"/r/{report['receipt']}",
                                        data={"why": "This was wrong."}),
                          "revoked POST")
            conn.assert_not_called()
        self.assertEqual(self._stored(report["report_id"]), 0)

    def test_T5b_the_SESSION_secret_opens_NOTHING_once_a_receipt_key_is_set(self):
        """Round one's W3: the steady state between rotations, a receipt
        key set and nothing accepted. A MAC under the session secret over
        her report, or over her un-anchored appeal, opens nothing at any
        door: GET and POST before any database, the JSON contest after its
        connection as on main; nothing is stored."""
        with keys(S2, K2):
            report, _ = self._report()
            asked = self._unanchored()
            forged = _forged(TENANT, report["report_id"], self.door._DOMAIN,
                             S2.encode())
            appeal = _forged(TENANT, asked["appeal_id"],
                             self.door.APPEAL_DOMAIN, S2.encode())
            with self._no_database() as conn:
                self._refused(self.her.get(f"/r/{forged}"),
                              "a session-key MAC at GET")
                self._refused(self.her.get(f"/r/{appeal}"),
                              "a session-key appeal MAC at GET")
                self._refused(self.her.post(f"/r/{forged}",
                                            data={"why": "This was wrong."}),
                              "a session-key MAC at POST")
                conn.assert_not_called()
            self._refused(self.her.post("/api/reports", json={
                "content_text": "This was wrong.",
                "appeal": {"receipt": forged}}), "a session-key MAC at JSON")
        self.assertEqual(self._stored(report["report_id"]), 0)

    # ── T6: the receipt keys let no other campus or purpose through ──────
    def test_T6a_ANOTHER_CAMPUS_under_the_accepted_key_is_refused(self):
        with keys(S1, K1):
            report, _ = self._report()
            theirs = self.door.token(OTHER_TENANT, report["report_id"])
        with keys(S2, K2, K1), self._no_database() as conn:
            self._refused(self.her.get(f"/r/{theirs}"), "another campus GET")
            self._refused(self.her.post(f"/r/{theirs}",
                                        data={"why": "This was wrong."}),
                          "another campus POST")
            conn.assert_not_called()

    def test_T6b_an_APPEAL_DOMAIN_mac_over_her_report_is_refused(self):
        with keys(S1, K1):
            report, _ = self._report()
            crossed = self.door.token(TENANT, report["report_id"],
                                      self.door.APPEAL_DOMAIN)
        with keys(S2, K2, K1):
            with self._no_database() as conn:
                self._refused(self.her.post(f"/r/{crossed}",
                                            data={"why": "This was wrong."}),
                              "another purpose POST")
                conn.assert_not_called()
            # GET asks for an appeal of that id before refusing, as on main
            self._refused(self.her.get(f"/r/{crossed}"), "another purpose GET")
        self.assertEqual(self._stored(report["report_id"]), 0)

    def test_T6c_the_RENDER_TOKEN_never_rides_the_receipt_keys(self):
        with keys(S1, K1):
            report, _ = self._report(
                "There is smoke and fire in the fictional {tag} hall.")
        self.assertTrue(report["emergency_redirect"], "fixture: not engaged")
        path = f"/api/reports/{report['report_id']}/deflection-rendered"
        forged = _forged(TENANT, report["report_id"],
                         self.api._RENDER_DOMAIN, K1.encode())
        with keys(S2, K2, K1):
            for token in (report["render_token"], forged):
                r = self.her.post(path, json={"render_token": token})
                self.assertEqual(r.status_code, 404,
                                 "a render token under a receipt key "
                                 f"sealed (status {r.status_code})")
        self.assertEqual(self._seals(report["card_id"]), 0,
                         "a deflection seal was staged")

    def test_T6d_SHAPE_regressions_other_tokens_are_not_receipts(self):
        """Shape regressions only: each fails the 43-character check before
        any MAC, so no key sabotage reaches them."""
        from packages.spine.api import session
        from packages.spine.notify import send
        with keys(S2, K2, K1), self._no_database() as conn:
            for other in (session.mint_token(str(uuid.uuid4()), TENANT),
                          send.email_stop_token(TENANT, uuid.uuid4())):
                self._refused(self.her.get(f"/r/{other}"), "another token")
            conn.assert_not_called()

    # ── T7: a blank value admits nothing ─────────────────────────────────
    def test_T7_a_BLANK_accepted_key_admits_NO_forgery(self):
        with keys(S2, K2):
            report, _ = self._report()
        # a tab and a newline are blank too (round one's A14: a strip of
        # spaces alone would count them as keys), and so is a value with no
        # visible character, a zero-width space (`reasons.has_visible_character`,
        # the tree's one emptiness gate: test_reason_visible)
        for blank in ("", "   ", "\t", "\n", "\u200b"):
            forged = _forged(TENANT, report["report_id"],
                             self.door._DOMAIN, blank.encode())
            with self.subTest(blank=repr(blank)), keys(S2, K2, blank):
                with self._no_database() as conn:
                    self._refused(self.her.get(f"/r/{forged}"),
                                  "a MAC under a blank key")
                    conn.assert_not_called()
                self._opens(report["receipt"], "the current key")

    def test_T7_a_BLANK_receipt_key_falls_back_to_the_SESSION_key(self):
        with keys(S2, "  "):
            with self.assertLogs(LOGGER, logging.WARNING) as said:
                report, _ = self._report()
            # the whole line, pinned: no value, report or receipt in it
            # (round one's A13 and A23)
            self.assertEqual(said.output, [WARNING])
            for value in KEYS:
                self.assertNotIn(value, said.output[0])
            with self.assertNoLogs(LOGGER, logging.WARNING):
                self._opens(report["receipt"], "under the blank key")
        with keys(S2):
            self._opens(report["receipt"], "under the session key alone")

    def test_T7c_an_ABSENT_receipt_key_logs_NOTHING(self):
        """Round two's A15: the warning is for a blank `SPINE_RECEIPT_KEY`
        only. With it absent (nothing accepted, or the old session secret
        accepted), nothing is logged when her receipt is minted, nor when
        her page or its contest reads it."""
        for accepted in (None, S1):
            with self.subTest(accepted=accepted), keys(S2, None, accepted):
                with self.assertNoLogs(LOGGER, logging.DEBUG):
                    report, tag = self._report()
                with self.assertNoLogs(LOGGER, logging.DEBUG):
                    self._opens(report["receipt"], "no receipt key")
                    r = self.her.post(f"/r/{report['receipt']}", data={
                        "why": f"Nobody told me the fictional {tag} hall "
                               "was shut."})
                    self.assertEqual(r.status_code, 200, r.text[-300:])
                self.assertEqual(self._stored(report["report_id"]), 1)

    # ── T8, T9: rolling the key forward ──────────────────────────────────
    def test_T8_a_NEW_receipt_is_signed_with_the_CURRENT_key_only(self):
        with keys(S2, K2, K1):
            report, _ = self._report()
        with keys(S2, K3, K2):
            self._opens(report["receipt"], "K2 still accepted")
        with keys(S2, K3, K1):
            self._refused(self.her.get(f"/r/{report['receipt']}"),
                          "K2 neither current nor accepted")
            # with a receipt key set, the session key is neither current nor
            # accepted: a MAC under it opens nothing (a break of the kill
            # table that accepted the session key beside them survived)
            forged = _forged(TENANT, report["report_id"], self.door._DOMAIN,
                             S2.encode())
            with self._no_database() as conn:
                self._refused(self.her.get(f"/r/{forged}"),
                              "a MAC under the session key")
                conn.assert_not_called()

    def test_T8b_the_CURRENT_key_opens_while_an_ACCEPTED_key_is_listed(self):
        """Round one's W1: after step (b), {current K2, accepted K1}, a
        receipt minted now under K2 opens at her page, her page's contest
        and the JSON contest, beside her older K1 receipt."""
        with keys(S1, K1):
            older, _ = self._report()
        with keys(S2, K2, K1):
            page, tag = self._report()
            json_door, json_tag = self._report()
            self._opens(page["receipt"], "minted under the current key")
            self._opens(older["receipt"], "minted under the accepted key")
            r = self.her.post(f"/r/{page['receipt']}", data={
                "why": f"Nobody told me the fictional {tag} hall was shut."})
            self.assertEqual(r.status_code, 200, r.text[-300:])
            self._contest(json_door["receipt"], "Nobody told me the "
                          f"fictional {json_tag} hall was shut.")
        self.assertEqual(self._stored(page["report_id"]), 1)
        self.assertEqual(self._stored(json_door["report_id"]), 1)

    def test_T9_a_ROLLING_rotation_across_TWO_workers(self):
        a, b = (S1, K1, K2), (S1, K2, K1)
        with keys(*a):
            from_a, tag = self._report()
        with keys(*b):
            self._opens(from_a["receipt"], "B reads A's")
            from_b, _ = self._report()
        with keys(*a):
            self._opens(from_b["receipt"], "A reads B's")
        self.assertEqual(self._stored(from_a["report_id"]), 0)
        with keys(*b):
            r = self.her.post(f"/r/{from_a['receipt']}", data={
                "why": f"Nobody told me the fictional {tag} hall was shut."})
            self.assertEqual(r.status_code, 200, r.text[-300:])
        self.assertEqual(self._stored(from_a["report_id"]), 1)
        # a worker that has not yet taken step (a) refuses what B mints
        with keys(S1, K1, K0):
            self._refused(self.her.get(f"/r/{from_b['receipt']}"),
                          "a worker before step (a)")

    # ── T10: moving off the session key ──────────────────────────────────
    def test_T10a_moving_OFF_the_session_key_keeps_her_receipt(self):
        with keys(S1):
            report, _ = self._report()
        with keys(S2, None, S1):
            self._opens(report["receipt"], "the old session key accepted")

    def test_T10b_the_FIRST_step_onto_a_dedicated_key(self):
        with keys(S1):
            report, _ = self._report()
        with keys(S2, K2, S1):
            self._opens(report["receipt"], "the old session key accepted")

    def test_T10c_the_ACCEPTED_key_never_SIGNS_without_a_receipt_key(self):
        """Round one's W2 (and A09). In Part A's own state, no receipt key
        (absent, or blank) and the old session secret S1 accepted, the
        receipt she is handed now is signed under the session secret now
        current, S2: it equals the MAC computed here under S2. So when the
        session secret moves on to S3 with only S1 still accepted, it is
        refused, because S2 is neither current nor accepted (the change's
        rule: only those two open). Had the accepted key signed it, it
        would open there, and would die instead when S1 is dropped."""
        for current in (None, "  "):
            with self.subTest(receipt_key=repr(current)):
                with keys(S2, current, S1):
                    report, _ = self._report()
                    self._opens(report["receipt"], "under its own state")
                self.assertEqual(
                    report["receipt"],
                    _forged(TENANT, report["report_id"], self.door._DOMAIN,
                            S2.encode()),
                    "a receipt was not signed under the session secret")
                with keys(S2):
                    self._opens(report["receipt"], "S1 dropped")
                with keys(S3, None, S1):
                    self._refused(self.her.get(f"/r/{report['receipt']}"),
                                  "S2 neither current nor accepted")

    # ── T11: a key the environment holds as raw bytes (round two's O1) ──
    def _held(self, name, held):
        """The fixture's own witness: the environment holds `held`."""
        self.assertEqual(os.environb[name.encode()], held,
                         "fixture: the environment does not hold the bytes")

    def _near_misses_refused(self, report_id):
        """A MAC under a key that lost the raw byte opens nothing: GET and
        POST before any database, the JSON contest as on main, each the
        one refusal page."""
        for near in NEAR:
            forged = _forged(TENANT, report_id, self.door._DOMAIN, near)
            with self.subTest(near=near):
                with self._no_database() as conn:
                    self._refused(self.her.get(f"/r/{forged}"),
                                  "a near-miss MAC at GET")
                    self._refused(self.her.post(
                        f"/r/{forged}", data={"why": "This was wrong."}),
                        "a near-miss MAC at POST")
                    conn.assert_not_called()
                self._refused(self.her.post("/api/reports", json={
                    "content_text": "This was wrong.",
                    "appeal": {"receipt": forged}}),
                    "a near-miss MAC at JSON")

    def test_T11a_a_CURRENT_key_with_a_byte_that_is_not_UTF8_signs_BYTE_FOR_BYTE(self):  # noqa: E501
        """Under {session S2, receipt key RAW}, her report's receipt and her
        un-anchored appeal's are the MACs under the bytes the environment
        holds, RAW_BYTES. Each opens; a fresh interpreter, handed the raw
        byte by the operating system, serves the same page; her page's
        contest is stored; a MAC under the key without its raw byte opens
        nothing and stores nothing; the JSON contest on another of her
        receipts is stored. (On main the report was saved and no receipt
        was handed out.)"""
        with keys(S2, RAW):
            self._held(CURRENT, RAW_BYTES)
            report, tag = self._report()
            self.assertEqual(
                report["receipt"],
                _forged(TENANT, report["report_id"], self.door._DOMAIN,
                        RAW_BYTES),
                "her receipt is not the MAC under the bytes the "
                "environment holds")
            page = self._opens(report["receipt"], "under the raw key").content
            self.assertEqual(self._fresh(report["receipt"]), b"200\n" + page,
                             "a fresh process reads her page differently")
            asked = self._unanchored()
            self.assertEqual(
                asked["receipt"],
                _forged(TENANT, asked["appeal_id"], self.door.APPEAL_DOMAIN,
                        RAW_BYTES),
                "her appeal's receipt is not the MAC under the held bytes")
            self._opens(asked["receipt"], "her appeal's, under the raw key")
            self._near_misses_refused(report["report_id"])
            self.assertEqual(self._stored(report["report_id"]), 0)
            r = self.her.post(f"/r/{report['receipt']}", data={
                "why": f"Nobody told me the fictional {tag} hall was shut."})
            self.assertEqual(r.status_code, 200, r.text[-300:])
            json_door, json_tag = self._report()
            self._contest(json_door["receipt"], "Nobody told me the "
                          f"fictional {json_tag} hall was shut.")
        self.assertEqual(self._stored(report["report_id"]), 1)
        self.assertEqual(self._stored(json_door["report_id"]), 1)

    def test_T11b_an_ACCEPTED_key_with_a_byte_that_is_not_UTF8_opens_her_OLDER_receipt(self):  # noqa: E501
        """Minted under {S1, RAW}, then read under {S2, K2, accepted RAW}:
        a receipt minted now under K2 opens (O1's own property), her older
        receipts open at her page (in a fresh interpreter too), its contest
        and the JSON contest, and both contests are stored; a MAC under the
        key without its raw byte opens nothing."""
        with keys(S1, RAW):
            older, tag = self._report()
            json_door, json_tag = self._report()
            page = self._opens(older["receipt"], "before").content
        with keys(S2, K2, RAW):
            self._held(ACCEPTED, RAW_BYTES)
            current, _ = self._report()
            self._opens(current["receipt"], "minted under the current key")
            self.assertEqual(self._fresh(older["receipt"]), b"200\n" + page,
                             "a rotated fresh process reads her page "
                             "differently")
            self._near_misses_refused(older["report_id"])
            self.assertEqual(self._stored(older["report_id"]), 0)
            r = self.her.post(f"/r/{older['receipt']}", data={
                "why": f"Nobody told me the fictional {tag} hall was shut."})
            self.assertEqual(r.status_code, 200, r.text[-300:])
            self._contest(json_door["receipt"], "Nobody told me the "
                          f"fictional {json_tag} hall was shut.")
        self.assertEqual(self._stored(older["report_id"]), 1)
        self.assertEqual(self._stored(json_door["report_id"]), 1)

    def test_T11d_spaces_a_newline_and_letters_outside_ASCII_are_PART_of_the_key(self):  # noqa: E501
        """Byte for byte, the other way a reader can drift: a current key
        with a leading space, a letter outside ASCII and a trailing newline
        (as a key pasted from a file) signs her receipt under exactly the
        bytes the environment holds; the same key read without its
        newline, without its space, or with the letter in Latin-1 opens
        nothing, each the one refusal page."""
        spaced = " fictional-receipt-clé-key\n"
        held = b" fictional-receipt-cl\xc3\xa9-key\n"
        with keys(S2, spaced):
            self._held(CURRENT, held)
            report, _ = self._report()
            self.assertEqual(
                report["receipt"],
                _forged(TENANT, report["report_id"], self.door._DOMAIN, held),
                "her receipt is not the MAC under the bytes the environment "
                "holds")
            self._opens(report["receipt"], "under the key as held")
        for drifted in (held[:-1], held[1:], held.strip(),
                        spaced.encode("latin-1")):
            with self.subTest(drifted=drifted), \
                    keys(S2, drifted.decode("utf-8", "surrogateescape")):
                self._refused(self.her.get(f"/r/{report['receipt']}"),
                              "a key that is not the one held")

    def test_T11c_a_value_with_NO_byte_that_is_UTF8_is_BLANK(self):
        """A value made only of bytes that are not UTF-8 has no visible
        character (`reasons.has_visible_character` reads each as a lone
        surrogate), so it is blank, as an empty value is: current, it logs
        the one warning at mint and her receipt is signed under the session
        key and opens; accepted, a MAC under its bytes opens nothing and her
        receipt under the current key opens."""
        for value, held in ONLY_RAW:
            with self.subTest(held=held):
                with keys(S2, value):
                    self._held(CURRENT, held)
                    with self.assertLogs(LOGGER, logging.WARNING) as said:
                        report, _ = self._report()
                    self.assertEqual(said.output, [WARNING])
                    self.assertEqual(
                        report["receipt"],
                        _forged(TENANT, report["report_id"],
                                self.door._DOMAIN, S2.encode()),
                        "not signed under the session key")
                    self._opens(report["receipt"], "the value current")
                with keys(S2, K2, value):
                    self._held(ACCEPTED, held)
                    mine, _ = self._report()
                    self._opens(mine["receipt"], "the value accepted")
                    forged = _forged(TENANT, mine["report_id"],
                                     self.door._DOMAIN, held)
                    with self._no_database() as conn:
                        self._refused(self.her.get(f"/r/{forged}"),
                                      "a MAC under a blank accepted value")
                        conn.assert_not_called()


if __name__ == "__main__":
    unittest.main()
