"""The attacker's round one on the web suite's census of expected-failure marks and skips (issue 976, step one).

Each finding was a test that failed on 9f2eb30e, driven through the guard's own entries: `web_marks.census`,
`web_marks.vitest_collect` and the guard's comparison of the two (`AgreementMixin.assert_agrees_with_vitest`).
Every tree is planted in a temporary folder, never the real one, and holds fictional code only. Both findings
are cured as of round two (fad0758b); the tests stay as the witnesses of their cures.

FINDING BLOCKING, cured: a web test that vitest never collects (registered under a condition that is false,
after a `return` in a describe body, in a loop or `.each` over an empty list, or in shared cases nobody calls)
never ran, and neither the census nor its comparison with vitest said a word. The comparison by line
(`web_marks.compare`) now names the file and the line of each.

FINDING OPEN, cured: lawful product code under `web/` that names a field `only`, `skip` or `todo`, binds `suite`,
or declares a function `describe` was refused as "vitest's test API used outside a test file"; it now passes.
"""
import os
import pathlib
import tempfile
import textwrap
import unittest

from packages.spine.tests import web_marks
from packages.spine.tests.test_web_marks import AgreementMixin

REPO = pathlib.Path(__file__).resolve().parents[3]
NODE_MODULES = REPO / "web" / "node_modules"
DEFECT = "() => { throw new Error('fictional defect') }"


def _plant(files):
    holder = tempfile.TemporaryDirectory(prefix="web-marks-attack-")
    root = pathlib.Path(holder.name)
    for rel, text in {"packages/fictional/writer.py": "# fictional\n", **files}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")
    return holder, root


class NeverCollectedTest(AgreementMixin, unittest.TestCase):
    """FINDING BLOCKING (issue 976), cured at round two: a web test vitest never collects must be named.

    The test requires, for each planted file, a census refusal or a disagreement that names the file at the line
    of the test that never runs. What follows is the finding as it stood on 9f2eb30e. Where: `packages/spine/tests/web_marks.py`, `census` (it counts each registration, `Census.tests`, and keeps
    no record of where each stands) and `packages/spine/tests/test_web_marks.py`, `assert_agrees_with_vitest` (it
    asks only whether what vitest collects as skipped or expected to fail was read by the census, never whether
    what the census read as registered was collected by vitest). The real-tree guard compares only
    `census.tests > 300` and `len(collected.tests) > 300`.

    What happens: each planted file below defines a test that fails, and a test that passes. vitest collects only
    the passing one; the failing one never runs, and vitest reports it nowhere, not even as skipped. The census
    refuses nothing, the comparison agrees, the count of expected failures matches: the real-tree guard's three
    checks pass over this tree. The Python discipline this census says it matches refuses the same thing
    (`test_suite_integrity.py`: "THE SUITE MUST RUN EVERY TEST IT DEFINES"; a test defined and never collected is
    red there).

    Who is harmed: the member and the seat. A web witness of what they see, written under a capability check, a
    loop over a list a change empties, or an early `return`, stops running and the suite stays green, so a defect
    it would catch reaches them unseen, while everyone believes the census counts every web test.
    """
    SHAPES = {
        "registered only where the environment has a capability": (
            "it('runs', () => {})\n"
            "if (typeof ResizeObserver !== 'undefined') {\n"
            f"  it('the fictional panel reflows when it is resized', {DEFECT})\n"
            "}\n"),
        "a describe body that returns before its last test": (
            "describe('the fictional panel', () => {\n"
            "  it('runs', () => {})\n"
            "  if (!('fictionalSensor' in globalThis)) return\n"
            f"  it('keeps its focus after a re-read', {DEFECT})\n"
            "})\n"),
        "a loop over a list that is empty": (
            "const PANELS: string[] = []\n"
            "it('runs', () => {})\n"
            "for (const panel of PANELS) {\n"
            f"  it(`${{panel}} names its owner`, {DEFECT})\n"
            "}\n"),
        "an .each over a table that is empty": (
            "const ROWS: string[][] = []\n"
            "it('runs', () => {})\n"
            f"it.each(ROWS)('the fictional row %s is shown', {DEFECT})\n"),
        "shared cases nobody calls": (
            "function sharedCases() {\n"
            f"  it('the fictional receipt is kept', {DEFECT})\n"
            "}\n"
            "void sharedCases\n"
            "it('runs', () => {})\n"),
    }

    def test_a_web_test_vitest_never_collects_is_refused_or_named_by_the_comparison(self):
        files = {f"web/src/gone{i}.test.tsx": code for i, code in enumerate(self.SHAPES.values())}
        holder, root = _plant(files)
        with holder:
            census = web_marks.census(root, node_modules=NODE_MODULES)
            collected = web_marks.vitest_collect(root, node_modules=NODE_MODULES, own_config=False)
        try:
            self.assert_agrees_with_vitest(census, collected)
            disagreement = ""
        except AssertionError as error:
            disagreement = str(error)
        for i, (shape, code) in enumerate(self.SHAPES.items()):
            path = f"web/src/gone{i}.test.tsx"
            (dead,) = [n for n, text in enumerate(code.splitlines(), 1) if "fictional defect" in text]
            with self.subTest(shape=shape):
                names = [t.name for t in collected.tests if t.file == path]
                self.assertEqual(len(names), 1, f"precondition: vitest collects only the passing test: {names}")
                self.assertTrue(names[0].endswith("runs"), names)
                refused = [str(r) for r in census.refusals if r.path == path]
                self.assertTrue(
                    refused or f"{path}:{dead}:" in disagreement,
                    f"{path}: a failing web test is never collected, never run, and the guard says nothing "
                    f"(the census counted {census.tests} registrations in the tree, vitest collected "
                    f"{len(collected.tests)}; no refusal, the comparison agrees)")


class ProductCodeNamedLikeTheApiTest(unittest.TestCase):
    def test_product_code_that_names_a_field_like_the_test_api_is_not_refused(self):
        """FINDING OPEN (issue 976), cured at round two: lawful product code under web/ is not refused.

        The finding as it stood on 9f2eb30e. Where: `web_marks.py`, `census` reads every script under `web/` with the test files' rules (`.only`,
        `.skip`, `.todo` on anything, a binding named `it`, `test`, `describe` or `suite`), and refuses the file
        with the words "vitest's test API used outside a test file", which is untrue of these files. What happens:
        a console filter `{ only: 'mine' }`, an address's `suite`, a checklist's `todo` or a function `describe`
        turns the Python suite red. Why OPEN: no product code on main names one today (the census passes on
        main); the day one does, a maker loses a round to a false refusal and learns to edit the guard.
        """
        holder, root = _plant({
            "web/src/plain.test.tsx": "it('plain', () => {})\n",
            "web/src/console/filters.ts": ("export type Filter = { only: 'mine' | 'all' }\n"
                                           "export const showsAll = (f: Filter) => f.only === 'all'\n"),
            "web/src/address.ts": ("export function line({ street, suite }: { street: string; suite?: string }) {\n"
                                   "  return suite ? `${street}, Suite ${suite}` : street\n}\n"),
            "web/src/console/checklist.ts": "export const remaining = (c: { todo: string[] }) => c.todo.length\n",
            "web/src/hazard.ts": "export function describe(kind: string): string { return `a fictional ${kind}` }\n",
        })
        with holder:
            census = web_marks.census(root, node_modules=NODE_MODULES)
        self.assertEqual([str(r) for r in census.refusals], [])


if __name__ == "__main__":
    unittest.main()
