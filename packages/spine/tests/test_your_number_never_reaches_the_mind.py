"""PII-1 · W1 — A NUMBER A PERSON TYPES OR TEXTS IN E.164 NEVER REACHES THE MIND.

**THE FAILURE MODE, WRITTEN BEFORE THE CURE** (investigator 4748's plan,
§5; plan door 4751): a reporter gives a call-back number the way a
text-message provider writes every number — `+`, the country code, the
digits, no separator — and the person-data guard (`packages/spine/pii.py`)
does not see it. The founder's ratified builder puts the reporter's words
in verbatim (`understand/prompts.py::render_report`), so the number rides
every prompt to the model, and the model's provider is outside the
building.

**WHAT IS DRIVEN, END TO END, AND NOTHING ELSE:** the member's two public
entries — `POST /api/reports` and `POST /webhooks/sms/inbound` — then ONE
real `worker.beat` carrying the ratified `prompts_for` (held by identity,
never a copy) with a spy in the model's seat, then the operator's own
ledger behind a sign-in. What is read back: every prompt the spy was
handed, the beat's own report, the card's base, its sealed
`understand.pipeline_degraded`, the absence of any `ai_runs` row, and the
ledger the operator reads.

**WHAT IT CANNOT DO.** The spy answers like `test_living_loop`'s stub; no
provider, key or network is behind it. ONE spelling is driven end to end
(named at `_NUMBER`).

**THE NUMBER IS ASSEMBLED AT RUN TIME** (`test_pii`'s `_asm` pattern, the
same fragments): this file is scanned by the register guard and a literal
would be the leak. No assertion message carries the value: every check
that holds it is written `assertTrue(x not in y, msg)`, whose message names
the leg and the place.
"""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.understand.prompts import (  # noqa: E402
    prompts_for as ratified_prompts)

T1 = living.T1
#: The ten digits a leak would carry in ANY spelling; the E.164 form is what
#: the person wrote.
# ponytail: one NANP number with its `+1` (eleven digits) is the only spelling
# driven end to end; the other E.164 lengths and settings are `test_pii`'s
# detector witnesses and the register scan's forms. Add a leg here if a length
# or a setting ever takes a different path to the model.
_DIGITS = "".join(("415", "867", "5309"))
_NUMBER = "+1" + _DIGITS


class YourNumberNeverReachesTheMind(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        living.prepare_living_campus(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _mind(self, seen):
        """The seams the worker takes — the ratified builder, and a spy that
        records, per step, whether the words it was handed carry the
        number."""
        def call(step, prompt, on_progress):
            # a `Prompt` is (system, user), and both halves go on the wire
            words = "".join(prompt)
            seen.append((step, _DIGITS in words))
            return living._confident(step)
        return worker.Understanding(
            call=call, prompts_for=ratified_prompts,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))

    def _walk(self, leg, card):
        seen = []
        mind = self._mind(seen)
        self.assertIs(mind.prompts_for, ratified_prompts)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T1, understanding=mind,
                          now=living.NOW)
        # 1 — THE FAILURE MODE ITSELF: a step whose prompt carried the number.
        self.assertEqual([step for step, leaked in seen if leaked], [])
        # 2 — and the model was not asked at all: the card goes to a person.
        self.assertEqual(seen, [])
        # 3 — the beat says so, by class, and never with the value.
        fails = [f for f in out["understanding"]["failures"]
                 if f["card_id"] == card]
        self.assertEqual(len(fails), 1,
                         f"{leg}: the beat did not carry one refusal")
        self.assertTrue(fails[0]["error"].startswith("PersonalDataInPrompt"),
                        f"{leg}: the refusal is not the person-data guard's")
        self.assertTrue(_DIGITS not in json.dumps(out, default=str),
                        f"{leg}: the beat's report echoed the number")
        with self.conn.cursor() as cur:
            # 4 — in front of a person.
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], "triage_review",
                             f"{leg}: the card is not in the triage queue")
            # 5 — explained, in the sealed chain, by the exception's type.
            cur.execute("SELECT payload->>'build_failed' FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s AND literal "
                        "= 'understand.pipeline_degraded'", (T1, card))
            self.assertEqual([why for (why,) in cur.fetchall()],
                             ["PersonalDataInPrompt"],
                             f"{leg}: no sealed degraded event")
            cur.execute("SELECT payload::text FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s UNION ALL "
                        "SELECT payload::text FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card, T1, card))
            self.assertTrue(all(_DIGITS not in p for (p,) in cur.fetchall()),
                            f"{leg}: an event payload carries the number")
            # 6 — no unerasable row sealed for a pass that never ran.
            cur.execute("SELECT count(*) FROM spine.ai_runs WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             f"{leg}: an ai_runs row was sealed")
        # 7 — what the operator reads, through the route and a sign-in.
        self.client.cookies.clear()
        signed = self.client.post("/api/console/session/login",
                                  json={"handle": living.SEAT,
                                        "password": living.PW})
        self.assertEqual(signed.status_code, 200, f"{leg}: sign-in refused")
        ledger = self.client.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, f"{leg}: ledger refused")
        self.assertIn("understand.pipeline_degraded",
                      [e["literal"] for e in ledger.json()["entries"]])
        self.assertTrue(_DIGITS not in ledger.text,
                        f"{leg}: the ledger carries the number")

    def test_a_number_TYPED_on_the_web_never_reaches_the_mind(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "wren@example.edu",
            "content_text": "The Loop Annex door will not latch tonight. "
                            f"Call me back on {_NUMBER} please."})
        self.assertEqual(r.status_code, 200, "web: the report was not taken")
        self.assertEqual(r.json()["disposition"], "admitted",
                         "web: the report was not admitted")
        self.assertTrue(_DIGITS not in r.text,
                        "web: the intake's answer echoed the number")
        self._walk("web", r.json()["card_id"])

    def test_a_number_TEXTED_never_reaches_the_mind(self):
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": living.EP[living.OKAFOR],
            "body": "Loop Annex door will not latch. "
                    f"Call me back on {_NUMBER}"})
        self.assertEqual(r.status_code, 200, "sms: the text was not taken")
        self.assertEqual(r.json()["disposition"], "admitted",
                         "sms: the text was not admitted")
        self.assertTrue(_DIGITS not in r.text,
                        "sms: the intake's reply echoed the number")
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.reports WHERE tenant_id = "
                        "%s ORDER BY received_at DESC LIMIT 1", (T1,))
            card = str(cur.fetchone()[0])
        self._walk("sms", card)


if __name__ == "__main__":
    unittest.main()
