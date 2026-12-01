"""Attack on #504 slice 1.1, first part (the record and the lane): a session secret with no visible character.

`member_sign_in.secret()` takes `SPINE_SESSION_SECRET` as the MAC key whenever it is non-empty, so a value of white
space or zero-width characters only (a mistyped deploy variable) becomes the key of every number's and every code's
MAC. Anyone who reads `spine.member_sign_ins` and guesses that the key is blank recovers the number from
`handle_mac` by trying every number, and a code from `code_mac` by trying every eight digits: the record keeps the
very values the change says it never keeps. Main treats such a value as unset since pull request 1049
(`api/session.py::_secret`, gated by `reasons.has_visible_character`, the tree's one emptiness gate); the door's own
reading must say `unconfigured`, as it does for an unset or empty one, and draw and send nothing.

Driven through the public entries: the lane's one entry for a request (`member_sign_in.request`, which the `/m/code`
route calls in the second part), `worker.beat` with the product's `TwilioShapedSms` against the provider fake in its
own process, and the fake's ledger read afterwards. The database clock throughout; nothing waits on time.

Fictional data only: `555 01xx` numbers under an area code the register admits, built at run time.
"""
import hashlib
import hmac
import os
import pathlib
import secrets
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import member_sign_in, worker  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

T1 = db_util.TENANT
SECRET = "test-session-secret-attack-504-one"
#: Values with no visible character: white space only, and zero-width characters only.
BLANKS = (" ", "\t \n", chr(0x200B) * 2)
#: An area code the register admits and the wired campus does not use.
AREA = "303"
_HANDLE = b"libration.member_handle\x00"
_FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}


def fictional(line: int) -> str:
    """`+1`, the area code, `555`, the line `01xx`."""
    return f"+1{AREA}55501{line:02d}"


def mac_of(key: bytes, endpoint: str) -> bytes:
    """What anyone holding the row and a guessed key computes for a number (the door's own spelling of it)."""
    return hmac.new(key, _HANDLE + T1.encode() + endpoint.encode("utf-8"), hashlib.sha256).digest()


class ASecretWithNoVisibleCharacterKeysNothing(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        saved = os.environ.get("SPINE_SESSION_SECRET")
        self.addCleanup(lambda: os.environ.__setitem__("SPINE_SESSION_SECRET", saved) if saved is not None
                        else os.environ.pop("SPINE_SESSION_SECRET", None))
        os.environ["SPINE_SESSION_SECRET"] = SECRET

    def _q(self, sql, *params):
        cur = self.conn.execute(sql, params)
        return cur.fetchall() if cur.description else []

    def _member(self, endpoint):
        ref = f"attack-{wc.letters()}"
        self._q("INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, source, "
                "as_of) VALUES (%s, %s, 'space-attack', 'residence', now() - interval '30 days', 'sis.housing', "
                "now() - interval '1 hour')", T1, ref)
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, "
                "mirrored_at) VALUES (%s, %s, 'sms', %s, 'sis.contacts', now(), now())", T1, ref, endpoint)

    def _ask(self, endpoint) -> bool:
        """Her request from a fresh browser through the lane's one entry. False when the entry refuses it."""
        try:
            member_sign_in.request(self.conn, tenant_id=T1, challenge_hash=hashlib.sha256(secrets.token_bytes(32))
                                   .digest(), endpoint=endpoint)
        except ValueError:
            return False
        return True

    def test_a_blank_looking_secret_keeps_no_recoverable_number_and_draws_and_texts_no_code(self):
        """A request asked while the secret is good, then the deploy's secret set to a value with no visible
        character, a second request, and one beat. The lane must say `unconfigured` as for an unset secret: no row
        may hold a MAC under that key (her number would be recovered by trying the hundred `555 01xx` lines, and
        every other number by trying them all), no code may be drawn, and the fake must take no text."""
        for n, blank in enumerate(BLANKS):
            with self.subTest(blank=repr(blank)):
                ep = fictional(70 + n)
                self._member(ep)
                self.assertTrue(self._ask(ep))
                fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
                self.addCleanup(fake.stop)
                adapter = TwilioShapedSms(port=fake.port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                                          **_FAST)
                os.environ["SPINE_SESSION_SECRET"] = blank
                try:
                    self._ask(ep)
                    out = worker.beat(self.conn, tenant_id=T1, adapter=adapter, now=wc.NOW)
                finally:
                    os.environ["SPINE_SESSION_SECRET"] = SECRET
                key = blank.encode("utf-8")
                kept = [bytes(m) for (m,) in self._q(
                    "SELECT handle_mac FROM spine.member_sign_ins WHERE tenant_id = %s AND kind = 'code'", T1)]
                recovered = [line for line in range(100) if mac_of(key, fictional(line)) in kept]
                drawn = self._q("SELECT count(*) FROM spine.member_sign_ins WHERE tenant_id = %s AND kind = 'code' "
                                "AND code_mac IS NOT NULL AND handle_mac = ANY(%s)", T1,
                                [mac_of(SECRET.encode(), ep), mac_of(key, ep)])[0][0]
                texted = sum(1 for r in fake.rows() if r["to_number"] == ep)
                self.assertEqual(len(recovered), 0, "a sign-in row keeps a number's MAC under a secret with no "
                                                    "visible character: the number is recovered from the row "
                                                    "by trying every line")
                self.assertEqual(drawn, 0, "a code was drawn and its MAC kept under a secret with no visible "
                                           "character")
                self.assertEqual(texted, 0, "a code was texted under a secret with no visible character")
                self.assertEqual(out.get("member_code"), {"unconfigured": "SPINE_SESSION_SECRET"})


if __name__ == "__main__":
    unittest.main()
