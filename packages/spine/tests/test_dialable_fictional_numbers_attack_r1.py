"""Attack round one on #875 (#502 slice two): the fictional campus's numbers are dialable, and the roster's door
keeps them so.

`TheHandoffClauseIsOpenedOnlyByTheHandoff` is a finding (H1, BLOCKING): it fails on the candidate.

`ASenderOfAnyShapeStillHasAnOwner` is NOT a failing test. It is finding L1's cure: the witness the scripted move took
from the inbound and suppression suites, restored. It passes on the candidate, and it fails under each of the
attack's mutants IN1 to IN6, SU1, SU1b and SU3, of which IN2, IN4, IN5, IN6, SU1b and SU3 were killed by the base's
own suites and by none of the head's.

Every number here is built at run time from parts, so this module holds no telephone number as a value.
Fictional data only.
"""
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper  # noqa: E402
from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_dialable_fictional_numbers as law  # noqa: E402
from packages.spine.tests.test_reply_thread import T1, _campus, _Helpers  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]


def _local(line):
    """`555-01xx`: the governed handoff's ruled form, which the law exempts in a handoff file."""
    return "555" + "-01" + line


class TheHandoffClauseIsOpenedOnlyByTheHandoff(unittest.TestCase):
    """FINDING H1 (BLOCKING). The law exempts the handoff's ruled `555-01xx` "only in a file that drives the
    handoff", and says that every exemption is by structure and that comments never reach the check. But the clause
    opens on a bare substring of the whole file text (`test_dialable_fictional_numbers.py:176`,
    `handoff = any(mark in text for mark in HANDOFF_MARKS)`), so a COMMENT or a docstring that names the handoff opens
    it. Twenty-nine files under the law name a mark today; four hold the handoff's form. Among the others are page
    delivery's own module and its tests, the home of the on-call roster's fixtures, whose only marks are comments.
    A roster number written there in the local form passes the law; once wired, a page to it is refused before any
    byte and never sent again, which is the harm the law was added to prevent. The cure measured: open the clause
    only on a mark the code carries (an import, a name, or a string that is not prose), and spell the law's two
    planted handoff witnesses' marks in code; the real tree stays green and these three tests pass."""

    def violations_of(self, files):
        with tempfile.TemporaryDirectory() as root:
            for path, text in files.items():
                full = os.path.join(root, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w", encoding="utf-8") as f:
                    f.write(text)
            return law.violations(root, list(files))

    def test_a_COMMENT_naming_the_handoff_exempts_no_roster_number_in_page_deliverys_own_tests(self):
        """The roster's fixtures (`EP, EP_BACKUP, EP_B = ...`), each respelled in the local form; nothing else in
        the real file is touched. The file's only marks are two comments (`emergency_handoff`)."""
        path = "packages/spine/tests/test_page_delivery.py"
        text = (REPO / path).read_text(encoding="utf-8")
        self.assertEqual(self.violations_of({path: text}), [], "the real file is green before the plant")
        [line] = [ln for ln in text.splitlines() if ln.startswith("EP, EP_BACKUP, EP_B = ")]
        numbers = [hit for _, hit in law._hits(line)]
        self.assertEqual(len(numbers), 3, line)
        respelled = line
        for number in numbers:
            respelled = respelled.replace(number, _local(number[-2:]))
        found = [hit for _, _, hit in self.violations_of({path: text.replace(line, respelled)})]
        self.assertEqual(found, [_local(n[-2:]) for n in numbers],
                         "page delivery's roster numbers in the local form passed the law: the handoff clause "
                         "was opened by a comment that names the handoff organ")

    def test_a_COMMENT_naming_the_handoff_exempts_no_number_in_the_page_delivery_MODULE(self):
        path = "packages/spine/page_delivery.py"
        text = (REPO / path).read_text(encoding="utf-8")
        planted = text + '\n#: a fallback pager number\nFALLBACK_ENDPOINT = "' + _local("61") + '"\n'
        found = [hit for _, _, hit in self.violations_of({path: planted})]
        self.assertEqual(found, [_local("61")], "a product literal in the local form passed the law")

    def test_a_planted_file_whose_only_mark_is_a_comment_is_held_to_the_rule(self):
        path = "packages/spine/tests/test_planted.py"
        for prose in ("# unlike emergency_handoff, this pages a roster\n",
                      '"""Not triage.handoff: a roster."""\n'):
            with self.subTest(prose=prose):
                found = self.violations_of({path: prose + 'ROSTER = {"primary_endpoint": "' + _local("61") + '"}\n'})
                self.assertEqual([hit for _, _, hit in found], [_local("61")])


class ASenderOfAnyShapeStillHasAnOwner(_Helpers, unittest.TestCase):
    """FINDING L1's CURE (a lost witness; this class passes on the candidate). Ruling 322's Q-001: every inbound text
    but a consent word or INFO has a named owner from the moment it arrives; the change says the inbound door is
    unchanged and stores a number "as received". At the base every inbound and suppression test texted from, or
    suppressed, a number outside the dialable form, so the suites failed if the phone match, a STOP or START, the
    endpoint's own opt-out, the reply thread or the send-time suppression treated such a number differently. The move
    gave every sender and endpoint the dialable form, and nothing at the head sees their shape any more. The senders
    here: a short `+1555` number, a number under an area code off the adapter's allow-list (305: a member's own phone
    is not chosen from that list, which is a send-side rule for fiction), and the local form."""

    # OUTSIDE THE DIALABLE FORM ON PURPOSE (#502): every other new fixture number is dialable; this class exists to
    # hold senders that are not, so the inbound and suppression paths are seen to own them. Built at run time.
    SENDERS = {"short": "+1" + "555" + "0143",
               "an area code off the allow-list": "+1" + "305" + "555" + "0144",
               "local": "555" + "-0145"}

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _campus(cls)
        cap = mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 10000})
        cap.start()
        cls.addClassCleanup(cap.stop)

    def test_the_SENDERS_are_outside_the_dialable_form(self):
        for sender in self.SENDERS.values():
            self.assertFalse(is_dialable_fictional_number(sender), sender)

    def _contact(self, ref, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',now(),now())", (T1, ref, endpoint))

    def _suppressed(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("SELECT suppressed FROM spine.channel_suppressions WHERE tenant_id = %s AND channel = 'sms' "
                        "AND endpoint = %s AND superseded_at IS NULL", (T1, endpoint))
            return [row[0] for row in cur.fetchall()]

    def test_a_text_from_each_is_ADMITTED_and_STORED_AS_RECEIVED_with_its_phone_match(self):
        for i, (name, sender) in enumerate(self.SENDERS.items()):
            with self.subTest(name):
                matched = i % 2 == 0
                if matched:
                    self._contact(f"rp1-shape-{i}", sender)
                r = self._post(sender, f"the fictional lamp {i} in Reply Hall anti is out")
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(r.json()["disposition"], "admitted", r.text)
                [(_card, provenance)] = self._reports(sender)
                self.assertIs(provenance["endpoint_matched"], matched)

    def test_its_STOP_and_START_are_kept_on_that_exact_spelling(self):
        sender = self.SENDERS["short"][:-1] + "6"
        self._contact("rp1-shape-stop", sender)
        self.assertEqual(self._post(sender, "STOP").json()["disposition"], "consent")
        self.assertEqual(self._suppressed(sender), [True])
        with self.conn.cursor() as cur:
            cur.execute("SELECT opted_out FROM spine.member_contacts WHERE tenant_id = %s AND endpoint = %s "
                        "AND superseded_at IS NULL", (T1, sender))
            self.assertEqual([row[0] for row in cur.fetchall()], [True])
        self.assertEqual(self._post(sender, "START").json()["disposition"], "consent")
        self.assertEqual(self._suppressed(sender), [False])

    def test_an_unmatched_STOP_still_withholds_a_later_notice_to_that_spelling(self):
        sender = self.SENDERS["an area code off the allow-list"][:-1] + "7"
        self.assertEqual(self._post(sender, "STOP").json()["disposition"], "consent")
        self.assertEqual(self._suppressed(sender), [True])
        _, rows = self._send("win", [("rp1-shape-late", sender)])
        self.assertEqual([(endpoint, state) for _, endpoint, _, state in rows], [(sender, "endpoint_suppressed")])

    def test_its_reply_THREADS_to_the_notice_sent_to_that_spelling(self):
        sender = self.SENDERS["short"][:-1] + "8"
        _, rows = self._send("iso", [("rp1-shape-thread", sender)])
        [(delivery, endpoint, _, _)] = rows
        self.assertEqual(endpoint, sender)
        r = self._post(sender, "the notice about Reply Hall reached me")
        self.assertEqual(r.status_code, 200, r.text)
        self._assert_threaded(sender, delivery)


if __name__ == "__main__":
    unittest.main()
