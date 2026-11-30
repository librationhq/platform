"""Issue 1068, round one: the attack on "a bare Spanish cry for help by text
is held and paged, as the English one is" (delegated decision DD-012).

Two OPEN findings, each an expected failure. Neither leaves a person worse
off than main: the change holds and pages the five bare cries, and these
two gaps were on main before it.

F1. A held Spanish cry seals the reserved-word verdict under the label
    "v1.15", and the rule that label names (the reserved-word rule as it
    stood on 31 October 2026, with the HELP clause) holds no Spanish word.
    The same words texted on main sealed `hit: false` under the same label.
    The tree's own rule for its labels: "the version bump is the record".
F2. The issue's last row, "por favor ayuda estoy en peligro", texted, is
    still an ordinary report: no hold, no emergency lane, no page.

Through the public entries only: `POST /webhooks/sms/inbound`, the staged
`report.received` row the intake seals, and the worker's signed beat. Each
test runs on its own fictional campus (`gh.handoff_isolated_store_fixture`);
no wall clock, no sleep. Fictional campuses, contacts and 555-01xx numbers.
"""
import importlib
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402

#: main cf3634b8's English 911 reply and slice 1's Spanish DRAFT redirect.
_EN_REDIRECT = ("If this is an emergency, call 911 or campus safety now — "
                "do not wait for this channel. Your report was still received.")
_ES_REDIRECT = ("Si es una emergencia, llame ahora al 911 o a la seguridad "
                "del campus; no espere a este canal.")


def _rule_v1_15(text):
    """The reserved-word rule the label "v1.15" names, as it was sealed from
    31 October 2026: every word one of EMERGENCY, 911, URGENT, SOS; or every
    word HELP; or 911 or SOS standing apart. The reading of a word is the
    tree's own (`tripwire._fold`, `tripwire._TOKEN`, decimal digits read as
    their values), which this change did not alter."""
    words = ["".join(str(int(c)) for c in t) if t.isdecimal() else t
             for t in tripwire._TOKEN.findall(
                 tripwire._fold(text).casefold())]
    return bool(words) and (
        all(w in {"emergency", "911", "urgent", "sos"} for w in words)
        or all(w == "help" for w in words)
        or not {"911", "sos"}.isdisjoint(words))


class SpanishCriesAttackRoundOne(unittest.TestCase):
    _authority = living.LivingLoop._authority
    _overlay_of = orl.SmsDistressCardIsSeenByTheHumanOnCall._overlay_of

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _sms(self, number, words):
        response = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _card(self, words):
        rows = self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (db_util.TENANT, words)).fetchall()
        self.assertEqual(len(rows), 1,
                         f"FIXTURE: {words!r} was not filed once on this campus")
        return rows[0][0]

    def _sealed(self, card):
        return self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            (db_util.TENANT, card)).fetchone()[0]

    @unittest.expectedFailure
    def test_F1_a_held_Spanish_cry_seals_its_verdict_under_a_label_whose_rule_held_it(self):  # noqa: E501
        """OPEN (nothing is deployed, so no sealed record outside a test
        carries the label yet; the condition is a campus that seals a
        Spanish cry before the label moves). Each of the five bare cries,
        texted, is held, and its `report.received` seals
        `{"version": "v1.15", "hit": true}`. The rule "v1.15" names holds
        none of them, and on main the same words sealed `hit: false` under
        the same label. A reader of the record (the human who ends the card,
        an auditor, a stranger verifying the export) is told the English
        rule held a text it did not hold. The charge's decision 6 and the
        issue's cure both ask for the bump; the change declares it owed
        (`tripwire.py`, the DD-012 note above `RESERVED_WORD_VERSION`).
        EXPECTED_FAILURE: #1068, the reserved-word label moves past v1.15 with its pin in test_sms_inbound (the bare-HELP witness), so a held Spanish cry seals a label whose rule held it
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_inbound.py
        """
        gh.handoff_isolated_store_fixture(self)
        numbers = ("+12015550193", "+12015550194", "+12015550195",
                   "+12015550196", "+12015550197")
        cries = ("EMERGENCIA", "URGENTE", "AUXILIO", "SOCORRO", "AYUDA")
        sealed = {}
        for number, words in zip(numbers, cries):
            self.assertIs(self._sms(number, words)["emergency_redirect"], True,
                          f"FIXTURE: a bare {words!r} is not held")
            verdict = self._sealed(self._card(words)).get("reserved_word")
            self.assertEqual(verdict and verdict.get("hit"), True,
                             f"FIXTURE: {words!r} sealed no reserved-word hit")
            sealed[words] = verdict
        self.assertEqual(
            {w: v for w, v in sealed.items()
             if v["version"] == "v1.15" and v["hit"] != _rule_v1_15(w)},
            {}, "a held cry seals a verdict under a label whose rule gives "
                "the opposite verdict for the same words")

    @unittest.expectedFailure
    def test_F2_the_issues_last_row_texted_is_held_laned_answered_and_paged(self):  # noqa: E501
        """OPEN (on main before this change, which declares it as a limit and
        lists phrases for the seating docket without building them). A person
        in danger texts "por favor ayuda estoy en peligro", the issue's last
        row. It is a longer text, so DD-012's decision 2 leaves it to the
        danger tripwire, which does not catch it: an ordinary English
        receipt, an ordinary card, no page to the human on call. The charge's
        decision 4 asks for the first-person danger phrases that would.
        EXPECTED_FAILURE: #1068 (DD-012 decision 4), the Spanish block of the danger tripwire gains first-person danger phrases such as "estoy en peligro", with the lexicon's version and its pins, so this text is held and paged
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tripwire_spanish.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_inbound.py
        """
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, "fictional-attack-1068-oncall"))
        words = "por favor ayuda estoy en peligro"
        answer = self._sms("+12015550198", words)
        card = self._card(words)
        beat = gh.cutc_beat(self, None, "fictional-attack-1068",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        pages = self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'",
            (db_util.TENANT, card)).fetchone()[0]
        self.assertEqual(
            (answer["emergency_redirect"], self._overlay_of(card), pages,
             answer["reply"].startswith(_EN_REDIRECT),
             _ES_REDIRECT in answer["reply"]),
            (True, "engaged", 1, True, True),
            "a Spanish text naming present danger got an ordinary receipt "
            "and no human was paged: " + json.dumps(answer))


if __name__ == "__main__":
    unittest.main()
