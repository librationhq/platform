"""A row-ID length is an additional condition on the unchanged reason predicate."""
import unittest
from unittest.mock import patch

from packages.spine.tests import test_reason_visible as guard


class ConsoleRowLength(unittest.TestCase):
    def test_typed_local_length_preserves_the_row_id_length_property(self):
        panel = "Quarantine.tsx"
        source = guard._panel_source
        original = source(panel)
        before = "const ready = hasVisibleCharacter(reason) && !sending"
        self.assertEqual(original.count(before), 1)
        after = (
            "const length: number = q.quarantine_id.length\n"
            "  const ready = length > 0 && hasVisibleCharacter(reason) && !sending"
        )
        row_length = original.replace(before, after)
        with patch.object(guard, "_panel_source",
                          side_effect=lambda name: row_length if name == panel else source(name)):
            guard.ConsoleGateIsShared(
                "test_every_control_that_ARMS_an_act_routes_through_the_gate"
            ).test_every_control_that_ARMS_an_act_routes_through_the_gate()
