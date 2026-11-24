"""Attack round three on #875 (#502 slice two), at 9d80a6fb: the narrowed handoff gate.

Each test here is a finding. `TheGateStaysShutWhereTheHeaderSaysItIs` is OPEN: it is marked as an expected failure
that names what it waits for. Its control is green.

Every number here is built at run time from parts, so this module holds no telephone number as a value. No
database. Fictional data only.
"""
import os
import tempfile
import unittest

from packages.spine.tests import test_dialable_fictional_numbers as law

PLANTED = "packages/spine/tests/test_planted_audience.py"


def _local(line):
    return "555" + "-01" + line


#: A member's number handed to the product at an `endpoint` keyword.
_BODY = ("def _probe(reply_thread, cur):\n"
         "    return reply_thread.thread(cur, tenant_id='t', endpoint='" + _local("82") + "', channel='sms')\n")
#: Code that says the handoff did NOT fire, in shapes the law's header says open nothing.
_SAYS_IT_DID_NOT_FIRE = {
    "a bare organ word read through an attribute (test_living_audience's own form)":
        "def _t(self, out):\n    self.assertTrue(out['errors']['emergency_handoff'].startswith('RuntimeError'))\n",
    "a bare organ word through .get on a subscript":
        "def _t(out):\n    return out['emergency_handoff'].get('ran')\n",
    "a write to the handoff's table inside a SQL line comment, within a string":
        "SQL = '-- this never INSERT INTO spine.emergency_handoff_artifacts\\nSELECT 1'\n",
    "a write to the handoff's table inside a SQL block comment, within a string":
        "SQL = '/* not UPDATE spine.emergency_handoffs */ SELECT 1'\n",
}


class TheGateStaysShutWhereTheHeaderSaysItIs(unittest.TestCase):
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
    def test_saying_the_handoff_did_NOT_fire_opens_nothing(self):
        """FINDING H3 (OPEN). Round two's H2 is cured: its five shapes open nothing. But the law's header (item 5)
        says "a comment, ... a bare organ word and a SQL read of those tables open nothing", and two of those shapes
        still open the gate.
        - A bare organ word inside an attribute chain. `drives_the_handoff` reads a chain by `ast.unparse` of the
          whole node (`test_dialable_fictional_numbers.py:371`), so a subscript's string inside it counts:
          `out['errors']['emergency_handoff'].startswith(...)`. That is how test_living_audience.py checks that the
          handoff organ ERRORED, and it is the only thing that opens that file on today's tree.
        - A SQL comment inside a string. `_string_reaches` (`test_dialable_fictional_numbers.py:346`) searches the
          whole string, comments included, though in a `.sql` file comments are read as prose.
        In a file so opened, a member's number in the handoff's form at an `endpoint` keyword passes. The header
        states that residue for files the gate opens. On today's tree no such file holds a contact-position value.
        The clause is temporary: #836 moves the handoff to the dialable form and deletes it.
        EXPECTED_FAILURE: #836 deletes the law's handoff clause, or the gate reads a chain by its names and a string's SQL outside its comments
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_dialable_fictional_numbers.py
        """
        opened = [name for name, code in _SAYS_IT_DID_NOT_FIRE.items()
                  if self.found(code + "\n" + _BODY) != [_local("82")]]
        self.assertEqual(opened, [], "code saying the handoff did not fire opened the clause for a member's number")


if __name__ == "__main__":
    unittest.main()
