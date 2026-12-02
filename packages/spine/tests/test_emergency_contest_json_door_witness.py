"""WITNESSES, ISSUE 1063, SECOND CHANGE (pull request 1135): two rules the
JSON contest door keeps that neither the change's own module
(`test_emergency_contest_json_door`) nor round one's attack module stays red
under when broken. The reviewer of round one wrote both; they pass on main.

  G1  ruling 160 on a FOLD: the same emergency words again inside the burst,
      through the JSON door, fold into her open emergency contest, and the
      server's answer to that fold seals nothing; only her page's
      confirmation seals the born card, once. Killed: a server that seals
      the born card on a folded contest's own answer.
  G2  decision 3: a calm contest on the same receipt after her emergency
      contest collapses into her open appeal, and its reply carries no
      `emergency_report`. Killed: every collapsed reply re-reading its
      appeal's born pair.

The fixture is the change's own class (`EmergencyContestJsonDoor`: one class
database, one fictional campus with its on-call roster; the doors run as
`spine_app`), with its own tests switched off so only these run here.
Fictional data only.
"""
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_emergency_contest_json_door as base  # noqa: E402


class Witnesses(base.EmergencyContestJsonDoor):
    # the maker's own tests are not re-run here
    test_J1_her_json_contest_reaches_the_on_call_after_her_page_confirms = None
    test_J2_every_state_by_door_by_wording = None
    test_J3_a_reply_with_no_born_emergency_is_byte_for_byte_as_on_main = None
    test_J4_the_same_words_again_name_the_same_pair_and_page_once = None
    test_J5_unconfirmed_is_paged_by_the_clock_and_a_late_render_reuses_it = None
    test_J6_another_receipt_or_campus_gets_no_born_pair = None
    test_J7_a_seal_fault_warning_is_the_born_card_and_the_class_only = None
    test_J8_an_unminted_capability_keeps_her_911_reply = None

    # ── G1: ruling 160 on a FOLD (witness candidate) ─────────────────────
    def test_G1_a_folded_json_contest_is_not_sealed_on_the_servers_answer(self):
        """Her emergency contest through the JSON door, NO confirmation yet,
        then the same words again inside the burst through the JSON door
        (the fold). After the fold's answer the born card is still as born:
        engaged, no seal staged, no contact attempt. Only her page's
        confirmation seals it, once."""
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = base._alarm(uuid.uuid4().hex[:12])
        first = self._json_contest(report["receipt"], words)
        pair = first.json()["emergency_report"]
        [born] = self._queue_cards(words)
        self._burst_live(report["report_id"], words)
        again = self._json_contest(report["receipt"], words)
        self.assertEqual(again.content, first.content)
        self.assertEqual(self._card(born), ("engaged", "received"),
                         "the fold's own answer moved the born card")
        self.assertEqual(self._sealed(born), [],
                         "the fold's own answer sealed the born card")
        self.assertNotIn("redirect.contact_attempted", self._literals(born))
        confirmed = self._confirm(pair["report_id"], pair["render_token"])
        self.assertEqual((confirmed.status_code, confirmed.json()),
                         (200, {"sealed": True, "already_sealed": False}))
        self.assertEqual(len(self._sealed(born)), 1)

    # ── G2: a calm contest after her emergency names no pair ─────────────
    def test_G2_a_calm_contest_after_her_emergency_names_no_pair(self):
        """Her emergency contest through the JSON door (a pair), then a calm
        contest on the same receipt inside the burst (the identity leg
        collapses it into her open appeal): the calm reply carries no
        `emergency_report`; no emergency was born or folded by it."""
        tag = uuid.uuid4().hex[:12]
        report = self._in_state("closed_not_campus", tag)
        first = self._json_contest(report["receipt"], base._alarm(tag))
        self.assertIn("emergency_report", first.json())
        calm = self._json_contest(report["receipt"], base._calm(tag))
        self.assertEqual(calm.status_code, 200, calm.text)
        self.assertIs(calm.json()["emergency_redirect"], False)
        self.assertNotIn("emergency_report", calm.json(),
                         "a calm contest's reply carries a born pair")


if __name__ == "__main__":
    unittest.main()
