"""A SESSION SECRET WITH NO VISIBLE CHARACTER IS NO SECRET (issue #1018).

`SPINE_SESSION_SECRET` keys every operator's session cookie and, while no
receipt key is set, every member's receipt. On main its reader took any
non-empty value, so a value made only of white space or of invisible
characters (a pasted space, a zero-width space, a byte-order mark) was used
as the key, and anyone who guessed that the secret was blank could forge a
seat's cookie or a member's receipt. Nothing said so.

**THE RULE BUILT** (`api/session.py::_secret`): a value with no visible
character (`reasons.has_visible_character`, the tree's one emptiness gate)
is treated exactly as an absent one: the process signs with its own
ephemeral key, and one fixed line is logged, once, naming the variable and
no character of the value. A value with a visible character is used byte
for byte as before.

**WHAT IS READ.** Every assertion reads what a public route serves: the
operator sign-in (`POST /api/console/session/login`), the signed-in reads
(`GET /api/console/session/whoami`, `GET /api/console/queue`), the report
door (`POST /api/reports`) and her page (`GET` and `POST /r/{receipt}`). A
forged cookie or receipt is one whose MAC the test computes itself, as a
stranger would, under the blank value. The one fixed line is read from a
fresh interpreter's standard error, as a deploy's log would hold it. The
forged cookie's expiry is a fixed constant (the year 2100); no test reads a
clock.

**FAILURE MODES NAMED** (each a test below): F1 a stranger's cookie under
the blank value opens a seat (T1); F2 a stranger's receipt under it opens
her page or takes a contest (T4); F3 the cure refuses to start or breaks
sign-in instead of treating blank as absent (T2, T5); F4 the cure changes
the key for a visible value, stripping or rewriting it (T3); F5 the line is
missing, repeated per request, or carries the value (T7); F6 the receipt
door signs under the blank value, or accepts it as its accepted key (T6).

Fictional campus, keys and identities only; no key here is a real one.
"""
import base64
import contextlib
import hashlib
import hmac
import json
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

REPO = pathlib.Path(__file__).resolve().parents[3]
TENANT = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"
COOKIE = "spine_operator_session"
VAR = "SPINE_SESSION_SECRET"
CURRENT, ACCEPTED = "SPINE_RECEIPT_KEY", "SPINE_RECEIPT_KEY_ACCEPTED"
RECEIPT_DOMAIN = b"libration.receipt\x00"

#: Each has no visible character: a space, a tab, a newline, a zero-width
#: space, a byte-order mark, a no-break space, and a mix of them.
BLANKS = (" ", "\t", "\n", "​", "﻿", " ",
          " \t​﻿\n")
#: Each has at least one visible character, and is used byte for byte: the
#: white space around the second and the invisible inside the third are
#: part of the key.
VISIBLE = ("fictional-visible-secret", "  fictional padded secret\n",
           "fictional​secret", "​x", "fictional-café")
WRONG = b"fictional-wrong-key"
#: The forged cookie's expiry: 2100-01-01 UTC (47,482 days after the epoch),
#: a constant, not a clock.
FAR = 47482 * 86400

#: The one line, whole, pinned here as text (importing it would pin nothing).
BLANK_LINE = (
    "SPINE_SESSION_SECRET is set but has no visible character, so it is "
    "treated as unset — signing operator sessions with an EPHEMERAL "
    "per-process key. Sessions will not survive a restart, and this is NOT "
    "for production; set SPINE_SESSION_SECRET at deploy.")
#: Main's line for an absent variable, unchanged.
UNSET_LINE = (
    "SPINE_SESSION_SECRET is unset — signing operator sessions with an "
    "EPHEMERAL per-process key. Sessions will not survive a restart, "
    "and this is NOT for production; set SPINE_SESSION_SECRET at deploy.")

#: A fresh interpreter: a seat signs in and reads three times, a member
#: reports (under the tag it is given) and opens her receipt twice. It prints the statuses; its log lines go
#: to standard error, as a deploy's would.
FRESH = (
    "import json, sys\n"
    "from fastapi.testclient import TestClient\n"
    "from packages.spine.intake import damper\n"
    "damper.ADMISSION['unverified_per_window'] = 500\n"
    "damper.BURST['window_seconds'] = 3600\n"
    "from packages.spine.api.app import app\n"
    "seat, her = TestClient(app), TestClient(app)\n"
    "out = [seat.post('/api/console/session/login', json={'handle': "
    f"'{SEAT}', 'password': '{PW}'}}).status_code]\n"
    "out += [seat.get('/api/console/session/whoami').status_code "
    "for _ in range(3)]\n"
    "tag = sys.argv[1]\n"
    "r = her.post('/api/reports', json={'reporter_ref': "
    "f'fresh-{tag}@example.edu', 'content_text': "
    "f'The fictional {tag} hall light is out.'})\n"
    "out.append(r.status_code)\n"
    "out.append(her.get('/r/' + r.json()['receipt']).status_code)\n"
    "out.append(her.get('/r/' + r.json()['receipt']).status_code)\n"
    "print(json.dumps(out))\n")


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _hmac_b64(key: bytes, msg: str) -> str:
    return _b64e(hmac.new(key, msg.encode("ascii"), hashlib.sha256).digest())


def _cookie(operator_id: str, key: bytes) -> str:
    """A session cookie a stranger builds: the open payload shape, signed
    under `key`. It carries a well-formed session id (issue #602: a token
    without one is refused before its seat is read), so a refusal of this
    cookie is its signature's, never the missing id's."""
    msg = _b64e(json.dumps({"op": operator_id, "tid": TENANT,
                            "sid": "00000000-0000-4000-8000-000000001018",
                            "iat": FAR - 3600, "exp": FAR},
                           separators=(",", ":"),
                           sort_keys=True).encode("utf-8"))
    return f"{msg}.{_hmac_b64(key, msg)}"


def _receipt(report_id: str, key: bytes) -> str:
    """A receipt a stranger builds: the receipt door's framing, under
    `key`."""
    report = uuid.UUID(str(report_id)).bytes
    mac = hmac.new(key, RECEIPT_DOMAIN + uuid.UUID(TENANT).bytes + report,
                   hashlib.sha256).digest()[:16]
    return _b64e(report + mac)


@contextlib.contextmanager
def secret(value, current=None, accepted=None):
    """One configuration: the session secret set to `value` or (None)
    absent, and each receipt variable set or (None) absent. Restored when
    the block ends."""
    with mock.patch.dict(os.environ, {}):
        for name, v in ((VAR, value), (CURRENT, current),
                        (ACCEPTED, accepted)):
            if v is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = v
        yield


class SessionSecretVisible(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": TENANT})
        env.start()
        cls.addClassCleanup(env.stop)
        for name in (VAR, CURRENT, ACCEPTED):
            os.environ.pop(name, None)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.api = api
        cls.seat = TestClient(api.app)
        cls.addClassCleanup(cls.seat.close)
        cls.stranger = TestClient(api.app)
        cls.addClassCleanup(cls.stranger.close)
        cls.her = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.her.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT operator_id FROM spine.operators "
                        "WHERE tenant_id = %s AND handle = %s", (TENANT, SEAT))
            cls.operator_id = str(cur.fetchone()[0])

    def setUp(self):
        for client in (self.seat, self.stranger, self.her):
            client.cookies.clear()
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        # the burst clock held open by construction, not by speed
        self.enterContext(mock.patch.dict(
            damper.BURST, {"window_seconds": 3600}))

    # ── fixtures, each through its public door ──────────────────────────
    def _sign_in(self):
        self.seat.cookies.clear()
        r = self.seat.post("/api/console/session/login",
                           json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return r.cookies[COOKIE]

    def _read(self, cookie, path="/api/console/session/whoami"):
        self.stranger.cookies.clear()
        self.stranger.cookies.set(COOKIE, cookie)
        try:
            return self.stranger.get(path)
        finally:
            self.stranger.cookies.clear()

    def _report(self):
        tag = uuid.uuid4().hex[:12]
        r = self.her.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"The fictional {tag} hall light is out."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted")
        return r.json()

    def _stored(self, report_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id "
                        "= %s AND concerns->>'report_id' = %s",
                        (TENANT, report_id))
            return cur.fetchone()[0]

    def _opens(self, receipt, why):
        r = self.her.get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200,
                         f"{why}: her receipt does not open "
                         f"(status {r.status_code})")

    def _refused(self, response, why):
        nowhere = self.her.get("/r/x")
        self.assertEqual((response.status_code, response.content),
                         (404, nowhere.content),
                         f"{why}: not the one refusal page "
                         f"(status {response.status_code})")

    def _no_database(self):
        return mock.patch.object(self.api, "_conn", side_effect=AssertionError(
            "a refused receipt reached the database"))

    def _fresh(self, value):
        env = {k: v for k, v in os.environ.items()
               if k not in (VAR, CURRENT, ACCEPTED)}
        if value is not None:
            env[VAR] = value
        run = subprocess.run([sys.executable, "-c", FRESH,
                              uuid.uuid4().hex[:12]], cwd=REPO, env=env,
                             capture_output=True, timeout=300)
        self.assertEqual(run.returncode, 0,
                         run.stderr.decode(errors="replace")[-3000:])
        lines = run.stderr.decode("utf-8").splitlines()
        return (json.loads(run.stdout.decode().splitlines()[-1]),
                [line for line in lines if VAR in line])

    # ── T1: a stranger's cookie under the blank value opens no seat ──────
    def test_T1_a_STRANGER_s_COOKIE_under_a_BLANK_secret_opens_NOTHING(self):
        for blank in BLANKS:
            with self.subTest(blank=repr(blank)), secret(blank):
                forged = _cookie(self.operator_id, blank.encode("utf-8"))
                wrong = _cookie(self.operator_id, WRONG)
                for path in ("/api/console/session/whoami",
                             "/api/console/queue"):
                    want = self._read(wrong, path)
                    self.assertEqual(want.status_code, 401, want.text)
                    got = self._read(forged, path)
                    self.assertEqual(
                        (got.status_code, got.content),
                        (want.status_code, want.content),
                        f"{path}: a cookie signed under the blank value is "
                        "not refused as any forged one is")

    # ── T2: a seat still signs in, as when the variable is unset ─────────
    def test_T2_a_SEAT_SIGNS_IN_under_a_BLANK_secret_as_when_UNSET(self):
        with secret(None):
            unset_cookie = self._sign_in()
        for blank in BLANKS:
            with self.subTest(blank=repr(blank)):
                with secret(blank):
                    cookie = self._sign_in()
                    msg, sig = cookie.split(".")
                    self.assertNotEqual(
                        sig, _hmac_b64(blank.encode("utf-8"), msg),
                        "the cookie was signed under the blank value")
                    who = self._read(cookie)
                    self.assertEqual(who.status_code, 200, who.text)
                    self.assertEqual(who.json()["handle"], SEAT)
                    self.assertEqual(
                        self._read(cookie, "/api/console/queue").status_code,
                        200)
                    # the key a blank value gives is the unset one
                    self.assertEqual(self._read(unset_cookie).status_code, 200,
                                     "a cookie minted unset does not open "
                                     "under the blank value")
                with secret(None):
                    self.assertEqual(self._read(cookie).status_code, 200,
                                     "a cookie minted under the blank value "
                                     "does not open unset")

    # ── T3: a visible value is the key, byte for byte, as on main ────────
    def test_T3_a_VISIBLE_secret_signs_BYTE_FOR_BYTE_as_before(self):
        for value in VISIBLE:
            with self.subTest(value=repr(value)), secret(value):
                key = value.encode("utf-8")
                cookie = self._sign_in()
                msg, sig = cookie.split(".")
                self.assertEqual(sig, _hmac_b64(key, msg),
                                 "the cookie is not the HMAC under the "
                                 "visible secret")
                self.assertEqual(self._read(cookie).status_code, 200)
                forged = _cookie(self.operator_id, key)
                self.assertEqual(self._read(forged).status_code, 200,
                                 "a cookie under the visible secret is the "
                                 "seat's, as on main")
                report = self._report()
                self.assertEqual(report["receipt"],
                                 _receipt(report["report_id"], key),
                                 "the receipt is not the MAC under the "
                                 "visible secret")
                self._opens(report["receipt"], "under the visible secret")

    # ── T4: a stranger's receipt under the blank value opens nothing ─────
    def test_T4_a_STRANGER_s_RECEIPT_under_a_BLANK_secret_opens_NOTHING(self):
        for blank in BLANKS:
            with self.subTest(blank=repr(blank)), secret(blank):
                report = self._report()
                rid = report["report_id"]
                forged = _receipt(rid, blank.encode("utf-8"))
                self.assertNotEqual(report["receipt"], forged,
                                    "her receipt was signed under the blank "
                                    "value")
                with self._no_database() as conn:
                    self._refused(self.her.get(f"/r/{forged}"),
                                  "a blank-key MAC at GET")
                    self._refused(self.her.post(
                        f"/r/{forged}", data={"why": "This was wrong."}),
                        "a blank-key MAC at POST")
                    conn.assert_not_called()
                self._refused(self.her.post("/api/reports", json={
                    "content_text": "This was wrong.",
                    "appeal": {"receipt": forged}}), "a blank-key MAC at JSON")
                self.assertEqual(self._stored(rid), 0,
                                 "a contest was stored on a forged receipt")
                self._opens(report["receipt"], "her own, under the blank value")

    # ── T5: a receipt keyed unset opens blank, and the reverse ───────────
    def test_T5_her_RECEIPT_under_BLANK_is_her_receipt_UNSET(self):
        with secret(None):
            unset = self._report()
        for blank in BLANKS:
            with self.subTest(blank=repr(blank)):
                with secret(blank):
                    self._opens(unset["receipt"], "minted unset, read blank")
                    report = self._report()
                with secret(None):
                    self._opens(report["receipt"], "minted blank, read unset")

    # ── T6: the receipt door with a blank session secret ─────────────────
    def test_T6a_NO_receipt_key_a_receipt_is_NOT_signed_under_the_BLANK(self):
        # no receipt key: absent, and blank (the door's own fallback)
        for blank in BLANKS:
            for current in (None, "  "):
                with self.subTest(blank=repr(blank), current=repr(current)), \
                        secret(blank, current):
                    report = self._report()
                    forged = _receipt(report["report_id"],
                                      blank.encode("utf-8"))
                    self.assertNotEqual(report["receipt"], forged,
                                        "a receipt was signed under the "
                                        "blank session secret")
                    self._refused(self.her.get(f"/r/{forged}"),
                                  "a blank-key MAC")
                    self._opens(report["receipt"], "her own")

    def test_T6b_a_BLANK_session_secret_LISTED_as_ACCEPTED_opens_NOTHING(self):
        key = "fictional-receipt-key-1018"
        for blank in BLANKS:
            with self.subTest(blank=repr(blank)), secret(blank, key, blank):
                report = self._report()
                self.assertEqual(report["receipt"],
                                 _receipt(report["report_id"], key.encode()),
                                 "the receipt is not signed by the receipt "
                                 "key")
                forged = _receipt(report["report_id"], blank.encode("utf-8"))
                with self._no_database() as conn:
                    self._refused(self.her.get(f"/r/{forged}"),
                                  "a MAC under the blank accepted key")
                    conn.assert_not_called()
                self._opens(report["receipt"], "under the receipt key")

    # ── T7: one fixed line, once, in a fresh process ─────────────────────
    def test_T7_ONE_FIXED_line_ONCE_per_process_naming_NO_value(self):
        for value in ("​", " \t​﻿\n"):
            with self.subTest(value=repr(value)):
                statuses, said = self._fresh(value)
                self.assertEqual(statuses, [200] * 7, "the fresh process "
                                 "did not sign in, read and open as unset")
                self.assertEqual(said, [BLANK_LINE],
                                 "not one fixed line, once, over seven "
                                 "requests")

    def test_T7b_a_VISIBLE_secret_logs_NOTHING_and_UNSET_logs_main_s_line(self):
        statuses, said = self._fresh("fictional-visible-secret")
        self.assertEqual((statuses, said), ([200] * 7, []))
        statuses, said = self._fresh(None)
        self.assertEqual((statuses, said), ([200] * 7, [UNSET_LINE]))


if __name__ == "__main__":
    unittest.main()
