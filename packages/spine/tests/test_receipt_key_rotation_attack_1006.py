"""THE ATTACK ON A RECEIPT THAT OUTLIVES A ROTATION OF ITS KEY (issue 601,
first slice; pull request 1006), round one, by a reviewer who built none of
it.

Driven through her doors (her page `GET /r/{receipt}`, her contest
`POST /r/{receipt}`, the report door's JSON contest, an un-anchored appeal's
page, and the render token's `POST /api/reports/{id}/deflection-rendered`),
the change's code kept every case I ran: across a rotation of the session
secret, a rotation of the receipt key with the old one accepted, the old one
then dropped, and no receipt key at all. What it does not keep is a WITNESS
for three of its own rules, each in a configuration the change tells an
operator to use. Under each break below, bound in this process only, every
test of `test_receipt_key_rotation.py` passes, so the rule is shown by
nothing and a later change that breaks it lands green:

  W1  the CURRENT key opens her receipt while an ACCEPTED key is listed
      (`api/receipt_door.py::_verifying_keys`, line 284): step (b) of the
      rotation the module's docstring prescribes, the state every rotation
      ends in. BLOCKING.
  W2  the ACCEPTED key only verifies and never signs, when no receipt key is
      set (`api/receipt_door.py::token`, line 309): Part A's own state, the
      one the description says "alone settles the walk's case" (T10a).
      BLOCKING.
  W3  once a receipt key is set and nothing is accepted, a MAC under the
      operators' SESSION secret opens nothing (`api/receipt_door.py::
      _verifying_keys`, line 284): the steady state between rotations. T8's
      added leg holds this only while an accepted key is listed. BLOCKING.

Each test runs the change's module whole, as the suite would (its own
class, its own database, its two fresh interpreters), with one break bound
in THIS process, and asserts that at least one of its tests fails. A break
bound here does not reach the fresh interpreters of T1 and T1b, so the leg
that cures a finding reads her receipt in the test's own process. An error
in that run (a database that did not start) is never counted as a kill.
Each finding is cured by a leg in `test_receipt_key_rotation.py`; this
module then passes unchanged. (Round two, 2026-11-27: T8b, T10c and T5b
cure W1, W2 and W3; this module passes on that head unchanged.)

ROUND TWO, the confirm round, adds one OPEN finding:

  O1  a receipt variable holding a byte that is not UTF-8 (a raw key, as
      `openssl rand 32` prints one) is neither used byte for byte nor
      ignored: `_env_key` encodes it with "utf-8" and raises, so with such a
      value only ACCEPTED, her receipt signed under the CURRENT key answers
      a bare 500 at her page. OPEN: a byte that is not UTF-8 in the process
      environment is not a supported way of running (the deploy's secret
      store holds strings), and `SPINE_SESSION_SECRET` fails the same way on
      main (`session._secret`).

Every campus, key and identity is fictional; no key here is a real one.
"""
import os
import unittest
from unittest import mock

from packages.spine.api import receipt_door as door
from packages.spine.intake import damper
from packages.spine.tests import db_util
# The change's own witness module, run whole under each break. Imported as a
# module (never its class, which the loader would collect twice), so the
# road's static scan sees that this module reaches the test database.
from packages.spine.tests import test_receipt_key_rotation as witness


class AKeyThatIsNotUtf8(unittest.TestCase):
    """O1 (OPEN), through her page: a malformed ACCEPTED value."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": witness.S2,
            witness.CURRENT: witness.K2})
        env.start()
        cls.addClassCleanup(env.stop)
        os.environ.pop(witness.ACCEPTED, None)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.her = TestClient(api.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.her.close)

    def setUp(self):
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.enterContext(mock.patch.dict(
            damper.BURST, {"window_seconds": 3600}))

    @unittest.expectedFailure
    def test_O1_an_ACCEPTED_key_that_is_not_UTF8_never_closes_her_CURRENT_receipt(self):  # noqa: E501
        """OPEN. She files under {session S2, receipt key K2}, nothing
        accepted, and her page opens. Then `SPINE_RECEIPT_KEY_ACCEPTED`
        holds a fictional key with one byte that is not UTF-8 (in the
        environment as raw bytes; Python reads it through
        `surrogateescape`). `_env_key` (`api/receipt_door.py`, the line
        `return value.encode("utf-8")`) raises `UnicodeEncodeError`, so
        `_verifying_keys` raises inside `read`: her page answers a bare
        500 "Internal Server Error" with no safety line, her page's
        contest 500, and the JSON contest 422 "Invalid report input"
        (the error is a `ValueError`), though her receipt is signed under
        the current key the change keeps; with such a value as the
        current key, a report is saved and no receipt is handed out. The
        description's "every non-blank value is still used byte for
        byte" does not hold for it. PROPERTY: a receipt signed under the
        current key opens whatever the accepted variable holds.
        EXPECTED_FAILURE: A receipt variable whose value is not UTF-8 is used byte for byte or counted as no key, so her receipt signed under the current key still opens (the condition: a byte that is not UTF-8 in the process environment, which nobody has said we support).
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
        """
        tag = "o1-fictional-hall"
        filed = self.her.post("/api/reports", json={
            "reporter_ref": f"{tag}@example.edu",
            "content_text": f"The fictional {tag} light is out."})
        self.assertEqual(filed.status_code, 200, filed.text[-300:])
        receipt = filed.json()["receipt"]
        self.assertEqual(self.her.get(f"/r/{receipt}").status_code, 200,
                         "fixture: her receipt does not open before")
        with mock.patch.dict(os.environ, {
                witness.ACCEPTED: "fictional-accepted-\udcff-key"}):
            page = self.her.get(f"/r/{receipt}")
        self.assertEqual(page.status_code, 200,
                         "her receipt, signed under the current key, does "
                         "not open while the accepted variable holds a byte "
                         f"that is not UTF-8 (status {page.status_code})")


class WitnessOfTheRotation(unittest.TestCase):
    """The change's witnesses, run under one break each."""

    def _kills(self, finding, patcher):
        with patcher:
            suite = unittest.defaultTestLoader.loadTestsFromModule(witness)
            result = unittest.TestResult()
            suite.run(result)
        failed = sorted(t.id().rsplit(".", 1)[1] for t, _tb in result.failures)
        errored = sorted(t.id() for t, _tb in result.errors)
        print(f"{finding}: the change's module ran {result.testsRun}; "
              f"failures {failed}; errors {errored}", flush=True)
        self.assertEqual(errored, [], f"{finding}: the change's module did "
                         "not run cleanly, so nothing here is a kill")
        self.assertGreaterEqual(result.testsRun, 16,
                                f"{finding}: the change's module ran less")
        self.assertTrue(failed, f"{finding}: every test of "
                        f"{witness.__name__} passes with this rule broken, "
                        "so nothing witnesses it")

    def test_W1_the_CURRENT_key_opens_her_receipt_while_an_ACCEPTED_key_is_listed(self):  # noqa: E501
        """BLOCKING. Break: once `SPINE_RECEIPT_KEY_ACCEPTED` is listed, a
        receipt is read under the accepted key alone, never the current one
        (`_verifying_keys` returns `(accepted,)` for `(signing, accepted)`).
        No test of the change reads a receipt signed under the current key
        while an accepted key is listed: T8 and T9 open only receipts
        signed under the key that became the accepted one. FAULT:
        `packages/spine/tests/test_receipt_key_rotation.py`, T8 and T9
        (no such leg), guarding `packages/spine/api/receipt_door.py:284`.
        TO A PERSON: after step (b) of a rotation (`SPINE_RECEIPT_KEY` the
        new key, the old one accepted), every receipt minted since the
        rotation answers the flat refusal, so she cannot find her decision
        or contest it, and was told "We cannot give it to you again". With
        this break every one of the change's tests stays green.
        CURE: a leg that mints under {receipt key K2, accepted K1} and opens
        that receipt under the same configuration, in this process."""
        real = door._verifying_keys

        def current_not_read(domain):
            candidates = real(domain)
            return candidates if len(candidates) == 1 else candidates[1:]

        self._kills("W1", mock.patch.object(door, "_verifying_keys",
                                            current_not_read))

    def test_W2_the_ACCEPTED_key_never_signs_when_no_receipt_key_is_set(self):  # noqa: E501
        """BLOCKING. Break: with `SPINE_RECEIPT_KEY` unset (or blank) and
        `SPINE_RECEIPT_KEY_ACCEPTED` listed, a new receipt is signed under
        the accepted key instead of the session key, which is current. The
        change's rule is that the accepted key "verifies only" (the
        description's first line; `token`'s "Signed with the current key
        only"); T8 and T9 hold it only while a receipt key is set, and the
        only test in Part A's state (T10a) mints before the rotation. FAULT:
        `packages/spine/tests/test_receipt_key_rotation.py`, T10a (no such
        leg), guarding `packages/spine/api/receipt_door.py:309`. TO A
        PERSON: a member who reports while the old session secret is
        accepted is handed a receipt signed under that retired secret (one
        perhaps retired because it leaked), and it stops opening when the
        operator drops it, though it was minted after the rotation and the
        change says a receipt survives one. With this break every one of
        the change's tests stays green. CURE: a leg that mints under
        {session S2, no receipt key, accepted S1} and opens that receipt
        under {session S2} alone, in this process."""
        real = door.token

        def accepted_signs(tenant_id, report_id, domain=door._DOMAIN):
            if (domain in door._RECEIPT_DOMAINS
                    and door._env_key(door._CURRENT) is None
                    and door._env_key(door._ACCEPTED) is not None):
                with mock.patch.object(
                        door, "_signing_key",
                        lambda _domain: door._env_key(door._ACCEPTED)):
                    return real(tenant_id, report_id, domain)
            return real(tenant_id, report_id, domain)

        self._kills("W2", mock.patch.object(door, "token", accepted_signs))

    def test_W3_the_SESSION_secret_opens_nothing_once_a_receipt_key_is_set_and_nothing_is_accepted(self):  # noqa: E501
        """BLOCKING. Break: with `SPINE_RECEIPT_KEY` set and nothing
        accepted, a MAC under `SPINE_SESSION_SECRET` still opens a receipt
        (the session key kept as a fallback reader, the natural shortcut
        for moving off it). The change says a key neither current nor
        accepted is revoked and that "the operators' key and hers are no
        longer one" (T4); T8's leg, added when the kill table's session-key
        break survived, holds the refusal only while an accepted key is
        listed, and no test forges a session-key MAC in the steady state.
        FAULT: `packages/spine/tests/test_receipt_key_rotation.py`, T5 and
        T8 (no such leg), guarding `packages/spine/api/receipt_door.py:284`.
        TO A PERSON: whoever holds the operators' session secret (any
        process, any operator tool, any leak of it) opens her page and
        contests in her name on every receipt of the campus, which is what
        a key of her own was for. With this break every one of the change's
        tests stays green. CURE: a leg that, under {session S2, receipt key
        K2, nothing accepted}, refuses a receipt whose MAC is under S2 with
        the one refusal page and no database connection, in this
        process."""
        real = door._verifying_keys

        def session_still_reads(domain):
            candidates = real(domain)
            if (domain in door._RECEIPT_DOMAINS
                    and door._env_key(door._CURRENT) is not None
                    and door._env_key(door._ACCEPTED) is None):
                return candidates + (door.session._secret(),)
            return candidates

        self._kills("W3", mock.patch.object(door, "_verifying_keys",
                                            session_still_reads))


if __name__ == "__main__":
    unittest.main()
