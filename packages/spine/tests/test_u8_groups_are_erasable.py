"""A U8 group is free text of the model: it may be kept only where a person's erasure can reach it (#1807).
Drives the real `run_pipeline`, `record_step` and `shred_envelope` over an in-memory store, no database."""
import json
import unittest
import uuid

from packages.spine.store.envelope import ensure_envelope, shred_envelope
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.tests.test_envelope_2500_empty_ref import T1, _InMemoryEnvelopeConn
from packages.spine.understand import runs

FIELD = "suggested_recipient_groups"


def a_pass_answers(groups):
    """The store, the reporter's envelope and the packet after one whole pass whose U8 names `groups`."""
    store, card, report, person = _InMemoryEnvelopeConn(), str(uuid.uuid4()), str(uuid.uuid4()), "k.diallo@example.edu"
    store.reports.append({"tenant_id": T1, "card_id": card, "report_id": report, "reporter_ref": person,
                          "content_text": "The gallery latch sticks."})
    envelope, _ = ensure_envelope(store, tenant_id=T1, person_ref=person, data_class="report_content", card_id=card)
    refs = [runs.report_ref(report)]

    def seal(_, **kwargs):
        return runs.record_step(store, **{**kwargs, "tenant_id": T1, "card_id": card,
                                          "input_refs": refs, "source_refs": refs})

    packet, _ = pipeline_packet(seal=seal, u8={FIELD: groups})
    return store, envelope, packet


class U8GroupsAreErasable(unittest.TestCase):
    def test_a_group_is_kept_in_the_erasable_row_alone_and_an_erasure_takes_it(self):
        # Numbers are joined at run time (`test_dialable_fictional_numbers`).
        area, line = "201", "555"
        for group in (f"+1{area}{line}0188", f"tel:+1{area}{line}0188", f"({area}) {line} 0188",
                      f"{area}.{line}.0188", f"{line}0142", f"+1{line}0142", f"+1 {line} 0142", f"call {line}0142",
                      f"x{line}0142", f"residents, text {line} 0142", f"tel\u200b:+1{area}{line}0188",
                      "a.santos\uff20example.edu", "a.santos at example dot edu", "front desk ext. 0142",
                      "A. Santos, night porter", "residents of the north wing"):
            with self.subTest(group=group):
                store, envelope, packet = a_pass_answers(["staff", group])
                self.assertEqual((packet["claims"]["u8"].suggested_recipient_groups, packet["route"]),
                                 (["staff", group], "continue"))
                row = next(r for r in store.ai_runs if r["run_id"] == packet["runs"]["u8"])
                for_good = json.dumps([[r["output"] for r in store.ai_runs], store.staged_events], ensure_ascii=False)
                self.assertNotIn(group, for_good, "a group is in a row that can never be erased")
                self.assertIn(FIELD, row["output"]["_prose_withheld"])
                erasable = {p["run_id"]: p["prose"] for p in store.ai_prose}
                self.assertEqual(erasable[row["run_id"]][FIELD], ["staff", group])
                shred_envelope(store, tenant_id=T1, dek_id=envelope)
                self.assertEqual({json.dumps(p["prose"]) for p in store.ai_prose}, {"{}"})


if __name__ == "__main__":
    unittest.main()
