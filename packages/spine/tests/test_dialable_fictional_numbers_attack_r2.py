"""Attack round two on #875 (#502 slice two), at a31b5139: the law's handoff clause, per literal and by code.

Each test here is a finding. `TheClauseOpensOnlyForTheHandoffsCode` is OPEN: it is marked as an expected failure
that names what it waits for.

Every number here is built at run time from parts, so this module holds no telephone number as a value. No
database. Fictional data only.
"""
import os
import tempfile
import unittest

from packages.spine.tests import test_dialable_fictional_numbers as law

PLANTED = "packages/spine/tests/test_planted_reply.py"


def _local(line):
    return "555" + "-01" + line


#: A member's number handed to the product at an `endpoint` keyword, as `test_reply_thread.py` hands its own today.
_BODY = ("def _probe(reply_thread, cur):\n"
         "    return reply_thread.thread(cur, tenant_id='t', endpoint='" + _local("82") + "', channel='sms')\n")
#: Code that names the governed handoff in passing, and drives nothing of it.
_IN_PASSING = {
    "an assertion message": "def _m(t):\n    t.assertTrue(True, 'a reply never opens an emergency_handoff')\n",
    "an error text": "def _e():\n    raise AssertionError('an emergency_handoff was opened by a reply')\n",
    "a variable named like a mark": "emergency_handoffs_seen = 0\n",
    "an attribute named like a mark": "def _a(self):\n    return self.no_emergency_handoff\n",
    "an import of an unrelated module whose name carries a mark": "import emergency_handoff_report_tools\n",
}


class TheClauseOpensOnlyForTheHandoffsCode(unittest.TestCase):
    def found(self, text):
        with tempfile.TemporaryDirectory() as root:
            full = os.path.join(root, PLANTED)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(text)
            return [hit for _, _, hit in law.violations(root, [PLANTED])]

    def test_the_control_a_members_endpoint_in_the_local_form_is_red(self):
        """Not a finding: the control for the one below. With no mark in the file the value is red."""
        self.assertEqual(self.found(_BODY), [_local("82")])

    @unittest.expectedFailure
    def test_naming_the_handoff_IN_PASSING_exempts_no_members_number(self):
        """FINDING H2 (OPEN). Round one's H1 is cured: a comment or a docstring opens nothing, and the clause is per
        literal. But the gate (`drives_the_handoff`, `test_dialable_fictional_numbers.py:300-329`) opens on any
        string constant that is not a bare statement, and on any import, name or attribute whose text merely CONTAINS
        a mark. So an assertion message, an error text, a variable or attribute whose name contains the organ's, or
        an unrelated module whose name contains a mark opens it. In that file the clause then exempts the
        handoff's form at EVERY `endpoint` key or keyword and inside `contacts`, for any number. Here it is a
        member's number handed to the reply thread, in a file that drives no handoff. The law's header and the pull
        request state the residue as "a roster's number written as a contact's endpoint ... in a file whose code also
        drives the handoff", which is narrower than what passes. None of this is on today's tree. Of the 27 files the
        gate opens, the only contact-position values are the governed handoff's 14, in the four files that drive it.
        The clause is temporary: #836 moves the handoff to the dialable form and deletes it.
        EXPECTED_FAILURE: #836 deletes the law's handoff clause, or the gate stops opening on a mark named in passing
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_dialable_fictional_numbers.py
        """
        opened = []
        for name, code in _IN_PASSING.items():
            if self.found(code + "\n" + _BODY) != [_local("82")]:
                opened.append(name)
        self.assertEqual(opened, [], "a mark named in passing opened the handoff clause for a member's number")


if __name__ == "__main__":
    unittest.main()
