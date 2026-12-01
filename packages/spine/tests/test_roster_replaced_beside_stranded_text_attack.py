"""#1086 (pull request 1146) beside #891: A REPLACED EMAIL WITHHELD NEXT TO A STRANDED TEXT.

The independent reviewer's evidence on the marks pull request 1146 touches.

FINDING, OPEN (expected failure naming #891): pull request 1146 withholds a
waiting row whose own address the roster replaced, `no_endpoint`, at the drive
(`send.py::_consent_why`, reached by the release of an email held behind its
text). `no_endpoint` never sends, so the last inch counts it only when nothing
else of hers is live (`restore_reach.py`, `_NEVER_SENDS` and `_LIVE`). Under
#891's condition her text is `outcome_ambiguous` and never leaves it: the schema
refuses the reconcile's move on every beat and the row is never resent, so the
last inch reads it as live for as long as her notice is in effect. A high-need
person in that shape was tasked before the change when her email's own 60-minute
clock ran out (the email went to her OLD address, which is #1086's own defect).
After the change she is never tasked: the change opens a new road into the
defect #891's marks describe ("never ambiguous and untasked"), the one
`test_sms_accept_is_dispatched_attack_r2`'s O4 names for a person with no email
on file.

OPEN, not BLOCKING, under REVIEW.md's own words: the condition is one nobody
has said we support. It is #891's: code and migration out of step (the new
writer on 0130's schema), and a provider whose message list answers (no product
adapter has a `lookup` today). On the supported way of running, her text is
resent after the reconciliation window and her follow-up opens as the change
claims.

Every act is a public entry where the tree has one: a signed seat approves on
the console's route, and `worker.beat` sends, reconciles, releases and sweeps
through fake wires, on a send clock passed in. The roster's move is written
directly, as the change's own witnesses write it (no roster-sync writer exists
on this tree). The campus and its helpers are `test_withdrawn_fallback`'s and
`test_sms_accept_is_dispatched`'s, borrowed whole (never inherited, so their
tests do not run here).

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1


class ReplacedEmailBesideAStrandedText(unittest.TestCase):
    """#891's condition on a two-seam beat: the new writer before 0144 is
    applied (0130's guard reinstalled in this class's own database), as
    `test_sms_accept_is_dispatched_attack_r2.NewWriterOldSchemaTwoSeams`."""

    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _db_now, _rows, _tasks = _wf["_db_now"], _wf["_rows"], _wf["_tasks"]
    _texted, _row = _sa["_texted"], _sa["_row"]

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)
        law = (db_util.REPO / "db" / "migrations"
               / "0130_an_ambiguous_send_reconciles_or_resends.sql").read_text()
        start = law.index(
            "CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful()")
        guard = law[start:law.index("END $$;", start) + len("END $$;")]
        with cls.conn.cursor() as cur:
            cur.execute(guard)

    def _roster(self, ref, channel, endpoint):
        """THE ROSTER'S MOVE, written directly (no roster-sync writer exists):
        her live contact on `channel` is superseded and `endpoint` inserted
        live in its place."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s "
                        "AND channel = %s AND superseded_at IS NULL",
                        (T1, ref, channel))
            self.assertEqual(cur.rowcount, 1)
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,%s,'sis.contacts',now(),now())",
                (T1, ref, channel, endpoint))

    @unittest.expectedFailure
    def test_a_HIGH_NEED_person_whose_held_EMAIL_was_REPLACED_beside_a_STRANDED_text_is_followed_up(
            self):
        """EXPECTED_FAILURE: #891 (owner: SMS-1, #512), made reachable by pull request 1146 (#1086): with the new writer on 0130's schema her text is stranded `outcome_ambiguous` and read as live while her notice is in effect; the change withholds her held email, whose address the roster replaced, as `no_endpoint`, which never sends and tasks nobody beside a live channel, so a high-need person whose email's own lapse tasked her before the change is never tasked
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: db/migrations/0144_a_providers_accept_is_dispatched.sql

        OPEN, #891's condition (code and migration out of step, and a
        provider whose message list answers). Hana is high-need, with a phone
        and an email. An elevated notice (it cascades: her email waits behind
        her text) is approved on the console's route and texts her 100
        minutes ago on the send clock passed in; the transport dies after the
        bytes left and the provider's list holds the send. While her email
        waits, the roster replaces its address. Beats run past the
        reconciliation window and past her email's due moment; by the
        database's clock an email accepted then would be past its own 60
        minutes. Nothing goes to either email address (the change's own
        promise, asserted first). Property (the #891 marks'): she ends
        reconciled, resent, or with a named human's task; never ambiguous and
        untasked. Run on the change's base, the same person is tasked
        `unreached_timeout` at her email's lapse."""
        hana = f"wf-hana-{wf._letters()}"
        s0 = self._db_now() - timedelta(minutes=100)
        mail = wf.Mail()
        notice, _, wire, _ = self._texted(
            {hana: {"high_need": True}}, urgency="elevated",
            wire=sa.Ambiguous(), mail=True, minutes_ago=100,
            window_at=sa._DAYTIME)
        with self.conn.cursor() as cur:
            cur.execute("SELECT deferred_until, endpoint FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s AND recipient_ref = %s AND "
                        "channel = 'email'", (T1, notice, hana))
            due, old = cur.fetchone()
        self.assertIsNotNone(due, "her email was not held behind her text")
        self.assertEqual(self._row(notice, hana, "sms")[0], "outcome_ambiguous")
        new = f"{hana}-new@example.edu"
        self._roster(hana, "email", new)
        unknown = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS + 1)
        released = max(due, s0 + send_mod.RECONCILIATION_WINDOW)
        for clock in (s0 + unknown, released + unknown,
                      released + 2 * unknown):
            worker.beat(self.conn, tenant_id=T1, adapter=wire,
                        email_adapter=mail, now=wf.NOW, send_clock=clock,
                        window_at=sa._DAYTIME)
        self.assertEqual((mail.sent.count(old), mail.sent.count(new)), (0, 0),
                         "her email went to an address (#1086's promise)")
        self.assertEqual(self._rows(notice)[(hana, "email")],
                         ("endpoint_suppressed", "no_endpoint"))
        state = self._row(notice, hana, "sms")[0]
        self.assertTrue(state != "outcome_ambiguous" or self._tasks(notice),
                        f"her text is {state!r}, never reconciled, never "
                        "resent, her email was withheld, and nobody is asked "
                        "to reach her")


if __name__ == "__main__":
    unittest.main()
