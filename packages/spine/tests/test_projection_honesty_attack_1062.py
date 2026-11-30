"""Attack on pull request 1062 (issue 457): the `claims_read` reader inventory.

`test_projection_honesty.test_delivery_honesty_has_one_console_reader` keeps
the list of console sources that read `claims_read`, "so the separate
rendering check can account for every reader of this wire field", and the
pull request's limits name it the "console `claims_read` reader inventory".
It walks `*.tsx` only. The console already keeps its words in plain `.ts`
modules (`lexicon.ts`, `reason.ts`), so a helper there that turns
`claims_read` into the words a rung is shown with is a second console reader
the inventory never lists, and the rendering check that trusts the list
never looks at it.

The witness copies today's `web/src` into a temporary folder, plants one
fictional reader beside the real ones, points the candidate's own test at
the copy, and runs it. Two controls show the copy alone is green and that
the same reader saved as `.tsx` is seen, so the failure is the extension and
nothing else. No file of the tree is written.
"""
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

from packages.spine.tests import test_projection_honesty as projection

#: A fictional helper in the console's own style: the words a delivery rung is
#: shown with, chosen off the wire's one honest boolean.
FICTIONAL_READER = (
    "// Fictional helper for an attack test: the words a rung is shown with.\n"
    "export function deliveryWords(d: { claims_read: boolean }): string {\n"
    "  return d.claims_read ? 'they read it' : 'sent'\n"
    "}\n"
)
INVENTORY_TEST = "test_delivery_honesty_has_one_console_reader"


def run_inventory_on_a_copy(planted: str | None) -> unittest.TestResult:
    """Run the candidate's inventory test over a copy of `web/src`, with one
    fictional reader saved at `console/<planted>` when `planted` is given."""
    result = unittest.TestResult()
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "web" / "src"
        shutil.copytree(projection.CONSOLE.parent, src)
        if planted is not None:
            (src / "console" / planted).write_text(FICTIONAL_READER)
        with mock.patch.object(projection, "CONSOLE", src / "console"):
            projection.ProjectionHonesty(INVENTORY_TEST).run(result)
    return result


def complaints(result: unittest.TestResult) -> str:
    return "\n".join(text for _, text in result.failures + result.errors)


class ClaimsReadInventoryAttack(unittest.TestCase):
    def test_the_copy_alone_is_green(self):
        result = run_inventory_on_a_copy(None)
        self.assertEqual(result.testsRun, 1)
        self.assertTrue(result.wasSuccessful(), complaints(result))

    def test_a_second_reader_saved_as_tsx_is_seen(self):
        result = run_inventory_on_a_copy("FictionalDeliveryWords.tsx")
        self.assertFalse(result.wasSuccessful(),
                         "control: a .tsx reader must already turn it red")
        self.assertIn("console/FictionalDeliveryWords.tsx", complaints(result))

    def test_a_second_reader_saved_as_ts_is_seen(self):
        """The blocking finding on pull request 1062: the same reader saved as
        a plain `.ts` console module leaves the one-reader inventory green, so a
        word for `claims_read` can reach an operator's screen through a source
        the rendering check is never told about."""
        result = run_inventory_on_a_copy("fictionalDeliveryWords.ts")
        self.assertEqual(result.testsRun, 1)
        self.assertFalse(
            result.wasSuccessful(),
            "a second console reader of claims_read, in "
            "web/src/console/fictionalDeliveryWords.ts, left "
            f"{INVENTORY_TEST} green: the inventory reads *.tsx only")
        self.assertIn("console/fictionalDeliveryWords.ts", complaints(result))


if __name__ == "__main__":
    unittest.main()
