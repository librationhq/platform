"""Issue 891, the attacker's round one: a fall-through resend goes to a number the roster REPLACED.

The change under review sends a person whose provider's list holds her text, and whose accept the schema refused,
down the window's road: one resend through the drive. The drive keeps the row's own address while any live contact
of hers remains (`send.py::_consent_why`, at the drive: the endpoint is re-resolved only when NONE is left). So when
the roster replaces her number inside the reconciliation window, the resend goes to the old number. On main she was
never resent; on the change her second text goes to a number that is no longer hers, and her record says it was
taken.

Ruling 7 of 2026-09-02: "the roster's word wins at the drive: re-resolve the live contact". The founder's answer 26
of 1 December 2026 (read from the orchestrator's record, not from this tree): "nothing goes to the replaced number".

Every act is a public entry where the tree has one: a signed seat approves at the console's route, `worker.beat`
sends, sweeps and reconciles through fake wires on a send clock passed in. Shapes no product door makes on this tree
are seated and say so: 0130's guard reinstalled from its own file (new code before its migration, as marks 41, 42
and 44 do), and the roster's replacement of her number (no roster-sync writer exists here; the only contact writers
are the STOP paths). The campus and the walk are `test_refused_reconcile_falls_through`'s, borrowed whole.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_refused_reconcile_falls_through as rf  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = rf.T1


class ReplacedNumber(rf._Campus, unittest.TestCase):
    """New code before its migration: 0130's guard reinstalled in this class's own database, where the reconcile's
    `outcome_ambiguous -> dispatched` on SMS is refused."""

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)
        rf._reinstall_0130(cls.conn)

    def _replace(self, who):
        """THE ROSTER REPLACES HER NUMBER: her SMS contact superseded and a new one live. Seated: it stands in for a
        roster sync, a writer no product door makes on this tree."""
        new = self._number()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = now() WHERE tenant_id = %s "
                        "AND member_ref = %s AND channel = 'sms' AND superseded_at IS NULL", (T1, who))
            self.assertEqual(cur.rowcount, 1)
            cur.execute("INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, "
                        "as_of, mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                        (T1, who, new, wf.NOW, wf.NOW))
        return new

    @unittest.expectedFailure
    def test_O1_a_FALL_THROUGH_resend_never_goes_to_a_number_the_roster_REPLACED(self):
        """EXPECTED_FAILURE: #1086 (its cure is #1146, rebuilt to the founder's answer 26 of 1 December 2026; ruling 7 of 2026-09-02): at the drive `_consent_why` re-resolves her contact only when none is left, so the resend #891's fall-through sends after the reconciliation window goes to the number the roster replaced while her text waited, and the provider's accept records it `dispatched`
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py

        OPEN, under conditions nobody has said we support: a provider whose message list answers (no product adapter
        has a `lookup`), code deployed before its migration, and a roster that replaces a number (no roster-sync
        writer exists on this tree). The fault is the drive's and stands on main for a person whose list never
        answers (her twin, through the ordinary resend); the change reaches it for a person main left ambiguous.

        Ola is texted; the transport dies after the bytes left; the provider's list holds the send and the schema
        refuses the reconcile's accept. Before the resend's beat the roster replaces her number. Property: no text
        goes to the replaced number after the roster replaced it, and she is texted at her live number or handed to a
        named human. Run on 46ef6cae: the resend goes to the old number and the provider takes it."""
        new = {}

        def replace(i, walk):
            if i == 2:   # the resend's beat (`_steps`): after her refusal, before her resend
                new["number"] = self._replace(walk.who)

        her = self._walk(answers=True, fate="taken", before=replace)
        old = her.end
        self.assertEqual(her.beats[1]["sent"], 1, her.beats)
        self.assertEqual(her.wire.sent.count(old), 1,
                         "a second text went to the number the roster replaced while hers waited: "
                         f"{her.beats[-1]}")
        reached = her.wire.sent.count(new["number"]) >= 1
        followed = her.who in self._escalations(her.notice)[1]
        self.assertTrue(reached or followed, "she was neither texted at her live number nor handed to a human")


if __name__ == "__main__":
    unittest.main()
