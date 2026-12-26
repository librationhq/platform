"""The attacker's round one on the web suite's census of expected-failure marks and skips (issue 976, step one).

The finding was a test that failed on 9f2eb30e, driven through the guard's own entries: `web_marks.census`,
`web_marks.vitest_collect` and the guard's comparison of the two (`AgreementMixin.assert_agrees_with_vitest`).
Every tree is planted in a temporary folder, never the real one, and holds fictional code only. The finding
is cured as of round two (fad0758b); the test stays as the witness of its cure.

FINDING BLOCKING, cured: a web test that vitest never collects (registered under a condition that is false,
after a `return` in a describe body, in a loop or `.each` over an empty list, or in shared cases nobody calls)
never ran, and neither the census nor its comparison with vitest said a word. The comparison by line
(`web_marks.compare`) now names the file and the line of each.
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


if __name__ == "__main__":
    unittest.main()
