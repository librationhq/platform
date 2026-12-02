"""Issue 941, the forced cure of its web mark: THE PREMISE the web tests mock.

The console's cure (`web/src/console/session.ts`, `Holds.tsx`, `Dispatch.tsx`)
is proved in the web suite, whose world answers `fetch` by hand: a request
for a named human's attempt to reach a person reaches the server, the server
seals it, and the answer is lost on the way back. This module pins, through
the product's own public doors on a real database, the behaviour that world
stands for. It passes on main by design: it is a premise, not the cure's
proof.

  P1 a fictional person texts a danger word: one texted card, its hold live,
     the attempt offered (`attempt_open`, `sms_only`).
  P2 a signed-in seat posts one attempt with her words: 200.
  P3 the holds read shows `contact_attempted`, the hold still live and the
     attempt STILL OFFERED (ruling 126 "allows repeated attempts"): a page
     that read again after a lost answer offers the form again.
  P4 the folded record holds exactly one attempt, in her name, in her words.
  P5 a second post of the same words is sealed too: two attempts in her name.
     This is the harm the console's NOT KNOWN guards: one more hold, after an
     answer that was lost, seals an act she did not make again.

No moment is read: a texted card's attempt has no clock, and the fold seals
what was staged before it. Every person, seat and number is fictional
(`555-01xx`). A failure names a class, never a value of hers.
"""
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's fictional seat
PHONE = "+12015550147"                          # a fictional texter
DANGER = "There is smoke in the fictional Aldine Hall stairwell, a lost-answer premise."
WORDS = "Fictional: rang back from the campus desk; no answer."


class ALostAnswersAttemptIsSealedAndOfferedAgain(unittest.TestCase):
    """P1 to P5, in order, on one class database."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

    def _sealed(self, card):
        """The card's folded attempts: (actor type, actor, payload)."""
        fold_staging(self.conn, tenant_id=db_util.TENANT)
        return [tuple(r) for r in self.conn.execute(
            "SELECT actor_type, actor_ref, payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' ORDER BY seq",
            (db_util.TENANT, card)).fetchall()]

    def _holds(self, card):
        read = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(read.status_code, 200, "the holds read did not answer the seat")
        body = read.json()
        return (body["overlay"], body["overlay"] in body["live_overlays"],
                body.get("sms_only"), body.get("attempt_open"))

    def test_one_attempt_is_sealed_in_her_name_offered_again_and_a_second_post_seals_two(self):
        # P1. a fictional person texts a danger word
        texted = self.client.post("/webhooks/sms/inbound",
                                  json={"from_number": PHONE, "body": DANGER})
        self.assertEqual(texted.status_code, 200, "the text door did not answer")
        self.assertIs(texted.json().get("emergency_redirect"), True,
                      "FIXTURE: the danger text was not redirected")
        [(card,)] = self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (db_util.TENANT, DANGER)).fetchall()
        signed = self.client.post("/api/console/session/login",
                                  json={"handle": SEAT, "password": PW})
        self.assertEqual(signed.status_code, 200, "the fictional seat could not sign in")
        self.assertEqual(self._holds(card), ("engaged", True, True, True),
                         "FIXTURE: the texted card's hold is not live with the attempt offered")
        self.assertEqual(self._sealed(card), [], "an attempt was sealed before any post")

        # P2. one attempt, with her words
        first = self.client.post(f"/api/console/cards/{card}/contact-attempted",
                                 json={"reason": WORDS})
        self.assertEqual(first.status_code, 200, "the seat's attempt was not accepted")

        # P3. the read after it: recorded, the hold live, the attempt offered again
        self.assertEqual(self._holds(card), ("contact_attempted", True, True, True),
                         "after one attempt the read does not offer the attempt again")

        # P4. the folded record: one attempt, hers, in her words
        mine = ("human", SEAT, {"variant": "human_recorded", "by": SEAT, "reason": WORDS})
        self.assertEqual(self._sealed(card), [mine],
                         "the record does not hold exactly one attempt in her name")

        # P5. one more post of the same words: a second attempt sealed in her name
        second = self.client.post(f"/api/console/cards/{card}/contact-attempted",
                                  json={"reason": WORDS})
        self.assertEqual(second.status_code, 200, "the second post was refused")
        self.assertEqual(self._sealed(card), [mine, mine],
                         "a second post did not seal a second attempt in her name")
        self.assertEqual(self._holds(card), ("contact_attempted", True, True, True))


if __name__ == "__main__":
    unittest.main()
