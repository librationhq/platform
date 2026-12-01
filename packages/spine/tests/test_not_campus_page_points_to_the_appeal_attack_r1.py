"""ATTACK, ISSUE 1048, ROUND ONE: THE FORM HER PAGE NOW POINTS HER TO
DROPS HER WHY WHEN SHE HAS ALREADY CONTESTED.

The change under attack (`packages/spine/api/receipt_door.py`,
`DRAFTS["not_campus"]`) replaces "If you think that is wrong, report it again
and say why." with "If you think that is wrong, say why in the form below."
On main, a member who follows her page makes a new report, and her words
reach the campus's queue. With the change, she says why in the form below
(`POST /r/{receipt}`, `api/app.py::_contest_from_page`), which files an
anchored contest through `appeal.open_appeal`.

THE CASE THE MAKER DID NOT BUILD. She has already used that same form once,
while her report was still being looked at (a calm contest, so it is open
and unanswered). Inside the appeal burst window (`appeal.APPEAL_BURST`,
24 hours), a named human decides her report is not the campus's. Her page now
tells her to say why in the form below. She does. `open_appeal`'s identity
leg collapses her new contest into the earlier open one and keeps nothing of
her new words (`appeal.py`, "a later submission's words are not kept"). Her
page answers 200 and still shows one contest held by a named human. The
named human who must answer reads only her earlier words: her reason for
saying the decision is wrong reaches nobody. On main, following her page
(a new report) put those words in front of a person: on main's bytes, in
this same state, the page says "report it again and say why", and her new
report's words are on the seat's queue (`GET /api/console/queue`).

BLOCKING: she is left unanswered and misled who was not on main. The fold is
older (issue #809's open mark, `test_appeal_holder_answers_attack`'s K5,
names it for who answers); what is new is her page's own sentence sending
her into it. THE PROPERTY this test holds: a page that tells her to say why
in the form keeps what she says there in front of a named human. It passes
on main's bytes (the page did not send her to the form) and passes on either
cure: the form keeps her words, or her page does not send her there in this
state.

THE ACTORS, each using only what that actor holds: the member reports and
contests through the report page's body and her receipt page's own form,
from a new client each time; the worker's beat (clock passed in, stub
model, local test authority) hands her report to a person; a fictional seat
signs in, decides not-campus through the console's route, and reads the
appeals through the console's own read (`GET /api/console/appeals`), which
is where a named human finds what he must answer. Fictional data only.
"""
import os
import re
import shutil
import tempfile
import unittest

import psycopg
from fastapi.testclient import TestClient

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests.test_journey_1_member_reports import _page_texts
from packages.spine.understand.health_store import (DbProviderHealth,
                                                    health_provider)

T1 = db_util.TENANT
DECIDER = "dean-rivera"
LOUNGE = "The Loop Hall lounge lights are out and the hallway is dark."
#: Her first contest, calm, while the report is still being looked at.
EARLY = "Nobody has said anything yet and the lounge is still dark."
REASON = "The lounge is the city's building, not ours."
#: What she says in the form below after the decision: why it is wrong.
WHY = "The lounge is inside Loop Hall, and the campus runs Loop Hall."


def _not_the_campus(step):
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


class TheFormHerPagePointsToKeepsHerWhy(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        living.prepare_living_campus(cls)
        from packages.spine.api import app as api
        from packages.spine.tests.local_tsa import _generate_local_tsa
        cls.api = api
        cls.tsa = tempfile.mkdtemp(prefix="libration-1048-attack-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        with open(os.path.join(cls.tsa, "ca.crt"), "rb") as f:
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
        c = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(c.close)
        return c

    def _says_in_the_form(self, receipt, words):
        r = self._browser().post(f"/r/{receipt}", data={"why": words})
        self.assertEqual(r.status_code, 200, r.text)
        return _page_texts(r.text)

    def test_her_WHY_said_in_the_FORM_BELOW_reaches_the_named_human_after_an_EARLIER_contest(self):  # noqa: E501
        # ── She reports through the report page's own request body.
        r = self._browser().post("/api/reports",
                                 json={"content_text": LOUNGE})
        self.assertEqual(r.status_code, 200, r.text)
        filed = r.json()
        self.assertEqual(filed["disposition"], "admitted", r.text)
        receipt, card = filed["receipt"], filed["card_id"]

        # ── While it is still being looked at, she uses her page's form
        # once, calmly: an open, unanswered contest.
        self._says_in_the_form(receipt, EARLY)

        # ── The worker hands it to a person; a signed-in seat decides,
        # through the console's route, that it is not the campus's.
        out = worker.beat(self.conn, tenant_id=T1, adapter=None,
                          understanding=_mind(), sign=self.authority[0],
                          window_at=lambda now: "business_hours",
                          now=living.NOW, trusted_ca_pem=self.authority[1])
        self.assertEqual(out["errors"], {}, out)
        desk = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(desk.close)
        signed = desk.post("/api/console/session/login",
                           json={"handle": DECIDER, "password": living.PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        decided = desk.post(f"/api/console/cards/{card}/not-campus",
                            json={"reason": REASON})
        self.assertEqual(decided.status_code, 200, decided.text)

        # ── She returns and reads her page. Does it send her to the form?
        page = self._browser().get(f"/r/{receipt}")
        self.assertEqual(page.status_code, 200, page.text)
        texts = _page_texts(page.text)
        pointed = [t for t in texts if re.search(r"\bform\b", t.lower())]

        # ── She says why in the form below.
        self._says_in_the_form(receipt, WHY)

        # ── The receiving side: the console's read of the appeals a named
        # human must answer.
        seen = desk.get("/api/console/appeals")
        self.assertEqual(seen.status_code, 200, seen.text)
        hers = [a["concerns"].get("description")
                for a in seen.json()["appeals"]
                if a["concerns"].get("report_id") == filed["report_id"]]
        self.assertIn(EARLY, hers, hers)
        # The property: a page that tells her to say why in the form keeps
        # what she says there in front of a named human. (A page that does
        # not send her to the form in this state, as main's did not, owes
        # nothing here; main's sentence sent her to a new report, which
        # reaches the queue.)
        if pointed:
            self.assertIn(WHY, hers,
                          f"her page told her {pointed[0]!r}; she said why "
                          "the decision is wrong in that form, and no named "
                          "human can read it: her open contests carry only "
                          f"{hers}")


if __name__ == "__main__":
    unittest.main()
