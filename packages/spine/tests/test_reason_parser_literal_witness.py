"""Review of #682: a valid reason gate that also requires a nonempty row id."""
import unittest
from unittest.mock import patch

from packages.spine.tests import test_reason_visible as guard


class ConsoleReasonLiteral(unittest.TestCase):
    def test_a_string_literal_in_an_independent_condition_stays_readable(self):
        panel = "Quarantine.tsx"
        original = guard._panel_source(panel)
        gate = "const ready = hasVisibleCharacter(reason) && !sending"
        self.assertEqual(original.count(gate), 1)
        checked = original.replace(
            gate,
            "const ready = q.quarantine_id !== '' && hasVisibleCharacter(reason) && !sending",
        )
        read = guard._panel_source
        test = guard.ConsoleGateIsShared(
            "test_every_control_that_ARMS_an_act_routes_through_the_gate"
        )
        with patch.object(guard, "_panel_source",
                          side_effect=lambda name: checked if name == panel else read(name)):
            test.test_every_control_that_ARMS_an_act_routes_through_the_gate()
