"""ISSUE 1048 — WHEN A NAMED HUMAN DECIDES HER REPORT IS NOT THE CAMPUS'S,
HER PAGE POINTS HER TO THE FORM BELOW IT, NOT TO A NEW REPORT.

Her receipt page for a not-campus decision said the founder's seated first
sentence, then the hand's DRAFT "If you think that is wrong, report it again
and say why.", and directly below it the contest form ("What is wrong with
how this was handled?", "Say this is wrong", ruling 261). Reporting again
makes a new case; the form below makes a contest a named human must answer.
The page sent her to the wrong door.

THE WAYS IT CAN FAIL, each refused by the one test below:
  1. the page still tells her to report it again;
  2. the sentence that points her to the form is shown without the DRAFT
     mark, so an unseated sentence reads as seated (ruling 69);
  3. the founder's seated first sentence is dropped, moved or reworded;
  4. the pointing sentence lands below the form, or above his sentence;
  5. the page's other parts move: the safety line first, D12 with its mark,
     the form right after D12, the page's own mark last; or D11 ("You do
     not need to report it again.") is added to a decided report;
  6. the pointing sentence shows on a page that has no decision (the
     received page), where it would answer nothing;
  7. (round one's attack) the page points her to the form while a contest
     of hers is open and unanswered, where the form folds what she says
     next into that contest and keeps none of it;
  8. the cure of 7 overreaches: the page never points her to the form
     again, even once a named human has answered and the form keeps her
     words.
Failures 1-6 are refused by the first test, 7 and 8 by the second; 7 with
a contest filed before the decision is the attack module's (round one).

THE ACTORS, each using only what that actor holds: the member reports
through the report page's own request body (`POST /api/reports`) and opens
her receipt link from a new client each time; the worker's beat (clock
passed in, stub model, local test authority) hands her report to a person;
a fictional seat signs in through the console's sign-in door and decides
not-campus through the console's own route. What she sees is read off
`GET /r/{receipt}`: its paragraphs, then its bytes.

THE WORDS. The founder's seated first sentence is copied here from
`api/receipt_door.py` SEATED (his §3 table). The pointing sentence is the
hand's, marked DRAFT; his seated second sentence for this state is in his
register, which the agents' brief does not let this slice open, so it was
not compared and the DRAFT waits for his seating (the pull request's "For
the seating docket"). Both are written out here, never read from the renderer,
so a change there cannot move the expectation with it. Fictional data only.
"""
import os
import shutil
import tempfile
import unittest

import psycopg
from fastapi.testclient import TestClient

from packages.spine import ride_back, worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests.test_journey_1_member_reports import (_page_html,
                                                                _page_texts)
from packages.spine.understand.health_store import (DbProviderHealth,
                                                    health_provider)

T1 = db_util.TENANT
#: The seat that decides her report (a living-loop campus seat).
DECIDER = "dean-rivera"
#: The DRAFT mark beside every unseated sentence (ruling 69).
MARK = "DRAFT — not seated"
#: The founder's seated first sentence for this state, byte for byte.
NOT_CAMPUS = "Your report is not something the campus can act on."
#: The hand's sentence that points her to the form below it (issue 1048).
POINTS_TO_THE_FORM = "If you think that is wrong, say why in the form below."
#: The page's other sentences on a fictional campus, the hand's (DRAFT).
RECEIVED = ("We have your report. It is with the campus. This page will say "
            "what happens next.")
STILL_OPEN = "You do not need to report it again."
PRIVATE = ("Anyone with this link can see this page and contest in your "
           "name, so keep it to yourself.")
LOUNGE = "The Loop Hall lounge lights are out and the hallway is dark."
REASON = "The lounge is the city's building, not ours."
#: Her contest while a named human holds it (`appeal.HELD`), the hand's.
HELD = "You said this was wrong. A named human holds that."
#: Failures 7 and 8: another report, and what she says in the form.
STUDY = "The Loop Hall study room ceiling tile is hanging loose."
WHY = "The study room is inside Loop Hall, and the campus runs Loop Hall."
WHY_AGAIN = "The tile is still hanging over the desks in Loop Hall."


def _not_the_campus(step):
    """The stub model reads her report as not the campus's (calm, not an
    emergency), so the worker hands it to a person."""
    answer = living._confident(step)
    if step == "u1":
        answer.update(campus_relevant=False, emergency_like=False)
    return answer


def _mind():
    return worker.Understanding(
        call=lambda step, prompt, on_progress: _not_the_campus(step),
        prompts_for=living._scripted_prompt,
        model_for=lambda step: ("stub-model", "v0"),
        taxonomy_release="issue-taxonomy/v0",
        window_at=lambda now: "business_hours",
        health=DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True)))


def _drafted(words):
    return f"{words} {MARK}"


def _page(*said):
    return [ride_back.SAFETY, "Report status", *said, ride_back.DRAFT_MARK]


class NotCampusPagePointsToTheAppeal(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        living.prepare_living_campus(cls)
        from packages.spine.api import app as api
        from packages.spine.tests.local_tsa import _generate_local_tsa
        cls.api = api
        cls.tsa = tempfile.mkdtemp(prefix="libration-1048-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        with open(os.path.join(cls.tsa, "ca.crt"), "rb") as f:
            # a tuple, never a bare function on the class: an instance
            # would bind it as a method
            cls.authority = (sign, f.read())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa, True)
        cls.client.close()
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health WHERE provider "
                        "= %s", (health_provider(self.conn),))

    def _browser(self):
        """A new client: no cookie, nothing remembered."""
        c = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(c.close)
        return c

    def _reads(self, receipt):
        r = self._browser().get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200, r.text)
        return _page_texts(r.text), r.text

    def test_her_NOT_CAMPUS_page_POINTS_her_to_the_FORM_below_and_never_to_a_NEW_report(self):  # noqa: E501
        # ── She reports through the report page's own request body.
        r = self._browser().post("/api/reports",
                                 json={"content_text": LOUNGE})
        self.assertEqual(r.status_code, 200, r.text)
        filed = r.json()
        self.assertEqual(filed["disposition"], "admitted", r.text)
        receipt, card = filed["receipt"], filed["card_id"]

        # ── Before any decision, her page carries no pointing sentence:
        # there is nothing yet to say is wrong (failure 6).
        texts, _ = self._reads(receipt)
        self.assertEqual(texts, _page(_drafted(RECEIVED),
                                      _drafted(STILL_OPEN),
                                      _drafted(PRIVATE)))

        # ── The worker hands it to a person; a signed-in seat reads it on
        # the queue and decides, through the console's route, that it is
        # not the campus's.
        out = worker.beat(self.conn, tenant_id=T1, adapter=None,
                          understanding=_mind(), sign=self.authority[0],
                          window_at=lambda now: "business_hours",
                          now=living.NOW, trusted_ca_pem=self.authority[1])
        self.assertEqual(out["errors"], {}, out)
        self.assertGreaterEqual(out["understanding"]["to_a_human"], 1, out)
        desk = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(desk.close)
        signed = desk.post("/api/console/session/login",
                           json={"handle": DECIDER, "password": living.PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        queue = desk.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        [row] = [x for x in queue.json()["rows"]
                 if x["report_id"] == filed["report_id"]]
        self.assertEqual(row["base"], "triage_review", row)
        decided = desk.post(f"/api/console/cards/{card}/not-campus",
                            json={"reason": REASON})
        self.assertEqual(decided.status_code, 200, decided.text)

        # ── She returns from a new client and reads the decision.
        texts, page = self._reads(receipt)
        # failures 1-5: his sentence, then the pointing sentence under its
        # mark, then D12, the page's mark last, and nothing else.
        self.assertEqual(texts, _page(NOT_CAMPUS,
                                      _drafted(POINTS_TO_THE_FORM),
                                      _drafted(PRIVATE)))
        # failure 5: the bytes, the form right after D12 included (journey
        # 1's literal page, written out there, never taken from the renderer).
        self.assertEqual(page, _page_html(texts))
        # failure 4: the sentence that says "the form below" stands above
        # the form it names.
        self.assertLess(page.index(POINTS_TO_THE_FORM),
                        page.index("<form method=post>"))
        self.assertIn(">Say this is wrong</button>", page)
        # failure 1: no sentence on her page sends her to report again.
        for text in texts:
            self.assertNotIn("report it again", text.lower(), texts)
        # the reason the seat typed stays off her page
        self.assertNotIn("city's building", page)

    def _decide_not_campus(self, card):
        """The worker hands her report to a person; a signed-in seat decides,
        through the console's route, that it is not the campus's. Returns
        the seat's signed-in client."""
        out = worker.beat(self.conn, tenant_id=T1, adapter=None,
                          understanding=_mind(), sign=self.authority[0],
                          window_at=lambda now: "business_hours",
                          now=living.NOW, trusted_ca_pem=self.authority[1])
        self.assertEqual(out["errors"], {}, out)
        desk = self._browser()
        signed = desk.post("/api/console/session/login",
                           json={"handle": DECIDER, "password": living.PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        decided = desk.post(f"/api/console/cards/{card}/not-campus",
                            json={"reason": REASON})
        self.assertEqual(decided.status_code, 200, decided.text)
        return desk

    def _her_open_contests(self, desk, report_id):
        """Her open contests as the console's appeals read serves them to a
        named human: (appeal id, holder, her words)."""
        seen = desk.get("/api/console/appeals")
        self.assertEqual(seen.status_code, 200, seen.text)
        return [(a["appeal_id"], a["held_by"], a["concerns"].get("description"))
                for a in seen.json()["appeals"]
                if a["concerns"].get("report_id") == report_id]

    def _says_in_the_form(self, receipt, words):
        r = self._browser().post(f"/r/{receipt}", data={"why": words})
        self.assertEqual(r.status_code, 200, r.text)

    def test_once_she_has_SAID_WHY_her_page_stops_pointing_to_the_form_until_a_named_human_ANSWERS(self):  # noqa: E501
        """Failure 7 (round one's attack): her page points her to the form
        while a contest she filed through it is open and unanswered, so a
        second "why" she writes there folds into that contest and is kept
        nowhere (`appeal.open_appeal`'s identity leg). Failure 8, its
        over-cure: the page stops pointing her to the form for good, even
        once a named human has answered and the form keeps her words
        again."""
        r = self._browser().post("/api/reports",
                                 json={"content_text": STUDY})
        self.assertEqual(r.status_code, 200, r.text)
        filed = r.json()
        self.assertEqual(filed["disposition"], "admitted", r.text)
        receipt, report_id = filed["receipt"], filed["report_id"]
        desk = self._decide_not_campus(filed["card_id"])
        texts, _ = self._reads(receipt)
        self.assertIn(_drafted(POINTS_TO_THE_FORM), texts,
                      "fixture: the decided page points her to the form")

        # ── She says why in the form below; a named human can read it.
        self._says_in_the_form(receipt, WHY)
        [(appeal_id, holder, words)] = self._her_open_contests(desk,
                                                               report_id)
        self.assertEqual(words, WHY)
        self.assertIsNotNone(holder, "fixture: a named human holds it")

        # failure 7: while that contest is open, her page no longer sends
        # her to the form; her contest leads, then his sentence, then D12.
        texts, page = self._reads(receipt)
        self.assertEqual(texts, _page(_drafted(HELD), NOT_CAMPUS,
                                      _drafted(PRIVATE)))
        self.assertEqual(page, _page_html(texts))

        # ── The named human who holds it answers it (the console's route,
        # signed in on his own client).
        seat = self._browser()
        signed = seat.post("/api/console/session/login",
                           json={"handle": holder, "password": living.PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        answered = seat.post(f"/api/console/appeals/{appeal_id}/answer",
                             json={"outcome": "correctly_not_covered",
                                   "reason": "Fictional: the decision was "
                                             "checked and stands."})
        self.assertEqual(answered.status_code, 200, answered.text)

        # failure 8: answered, the form keeps her words again, and her page
        # points her to it again, below his sentence and above D12.
        texts, _ = self._reads(receipt)
        self.assertEqual(texts[-4:], [NOT_CAMPUS,
                                      _drafted(POINTS_TO_THE_FORM),
                                      _drafted(PRIVATE), ride_back.DRAFT_MARK])
        self._says_in_the_form(receipt, WHY_AGAIN)
        self.assertEqual(
            [w for _, _, w in self._her_open_contests(desk, report_id)],
            [WHY_AGAIN])


if __name__ == "__main__":
    unittest.main()
