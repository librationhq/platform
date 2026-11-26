"""The attacker's round two on the web suite's census of expected-failure marks and skips (issue 976, step one).

Each finding was a test that failed on fad0758b, driven through the guard's own entries: `web_marks.census`,
`web_marks.vitest_collect` and `web_marks.compare`, as the real-tree guard drives them. Every tree is planted in a
temporary folder, never the real one, and holds fictional code only. The finding is cured as of round three
(969d069e); the test stays as the witness of its cure, and requires the refusal or the disagreement at the line
of the test that never runs.

FINDING BLOCKING, cured: a test registered through a name the reader takes for the file's own (the `test` vitest hands
a describe body, an ambient `declare`, a binding taken from `globalThis`) is not a registration to the census, so
when vitest never collects it, nothing compares it with anything: round one's dead test returns behind one name.
And a local `it` that does nothing turns every `it(...)` in its file into a test that never runs. Round one's
census refused every binding named like the API; this round accepts them on the promise that "a registration
hidden behind such a name would still be caught by the line comparison". It is caught only when vitest collects
it.
"""
import pathlib
import tempfile
import textwrap
import unittest

from packages.spine.tests import web_marks

REPO = pathlib.Path(__file__).resolve().parents[3]
NODE_MODULES = REPO / "web" / "node_modules"
DEFECT = "() => { throw new Error('fictional defect') }"


def _plant(files):
    holder = tempfile.TemporaryDirectory(prefix="web-marks-attack-r2-")
    root = pathlib.Path(holder.name)
    for rel, text in {"packages/fictional/writer.py": "# fictional\n", **files}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")
    return holder, root


class ShadowedNameTest(unittest.TestCase):
    """FINDING BLOCKING (issue 976), cured at round three: a test behind such a name is refused or named at its line.

    What follows is the finding as it stood on fad0758b.

    Where: `packages/spine/tests/web_marks.py`, `_READER`, `vitestRoot`: a name is vitest's only where the file
    binds it to nothing or to an import from `vitest`. Any other binding of `it`, `test`, `describe` or `suite`
    (a parameter, an ambient `declare` that the build erases, a binding destructured from `globalThis`, a local
    function) makes its calls invisible to the census: no registration, no line, no count. `compare` can then
    only refuse a test vitest DOES collect at a line with no registration; a call vitest never collects, or a call
    to a local function that registers nothing, leaves both sides empty and agreeing.

    What happens: each planted file holds a passing test and a failing one. vitest collects only the passing one;
    the failing one never runs and vitest reports it nowhere. The census refuses nothing and `compare` finds
    nothing. Planted in the real tree (three files, removed after, tree clean), the real-tree guard's three tests
    pass and `npx vitest run` says `Tests 3 passed (3)`. Round one's census refused all five shapes (a local
    binding named like the API); the description now says "A registration hidden behind such a name would still
    be caught by the line comparison", which these five shapes show false.

    Who is harmed: the member and the seat. A web witness of what they see can be parked by one line above it (a
    local `it` that does nothing) or lost behind a false condition with one ambient declaration, the suite stays
    green, and everyone believes the census sees every web test.

    A cure the code allows: refuse any call through a binding named `it`, `test`, `describe` or `suite` that is not
    vitest's, taking an ambient `declare` for no binding at all (the build erases it). `for (const test of CASES)`
    calls nothing through `test` and stays lawful.
    """
    SHAPES = {
        "the test that vitest hands a describe body, under a false condition": (
            "import { describe, it } from 'vitest'\n"
            "describe('the fictional panel', (test) => {\n"
            "  it('runs', () => {})\n"
            f"  if ('ResizeObserver' in globalThis) test('reflows when it is resized', {DEFECT})\n"
            "})\n"),
        "an ambient declaration of test, under a false condition": (
            "declare const test: (name: string, fn: () => void) => void\n"
            "it('runs', () => {})\n"
            f"if ('ResizeObserver' in globalThis) test('reflows when it is resized', {DEFECT})\n"),
        "an ambient declaration of it, over an empty list": (
            "declare const it: (name: string, fn: () => void) => void\n"
            "const SURFACES: string[] = []\n"
            "test('runs', () => {})\n"
            f"for (const surface of SURFACES) it(`${{surface}} names its owner`, {DEFECT})\n"),
        "a binding taken from globalThis, under a false condition": (
            "const { test } = globalThis as unknown as { test: (n: string, f: () => void) => void }\n"
            "it('runs', () => {})\n"
            f"if ('ResizeObserver' in globalThis) test('reflows when it is resized', {DEFECT})\n"),
        "a local it that parks every it in the file": (
            "import { test } from 'vitest'\n"
            "// parked while the fictional panel is reworked\n"
            "const it = (..._parked: unknown[]) => undefined\n"
            "test('runs', () => {})\n"
            f"it('keeps its focus after a re-read', {DEFECT})\n"),
    }

    def test_a_test_behind_a_shadowed_name_that_never_runs_is_refused_or_named(self):
        files = {f"web/src/shadow{i}.test.tsx": code for i, code in enumerate(self.SHAPES.values())}
        holder, root = _plant(files)
        with holder:
            census = web_marks.census(root, node_modules=NODE_MODULES)
            collected = web_marks.vitest_collect(root, node_modules=NODE_MODULES, own_config=False)
        disagreements = web_marks.compare(census, collected)
        for i, (shape, code) in enumerate(self.SHAPES.items()):
            path = f"web/src/shadow{i}.test.tsx"
            (dead,) = [n for n, text in enumerate(code.splitlines(), 1) if "fictional defect" in text]
            with self.subTest(shape=shape):
                names = [t.name for t in collected.tests if t.file == path]
                self.assertEqual(len(names), 1, f"precondition: vitest collects only the passing test: {names}")
                self.assertTrue(names[0].endswith("runs"), names)
                refused = [str(r) for r in census.refusals if r.path == path and r.line == dead]
                named = [str(r) for r in disagreements if r.path == path and r.line == dead]
                self.assertTrue(
                    refused or named,
                    f"{path}:{dead}: a failing web test behind a shadowed name never runs, and neither the census "
                    f"nor the comparison says a word (refusals {refused}, disagreements "
                    f"{[str(r) for r in disagreements if r.path == path]})")


if __name__ == "__main__":
    unittest.main()
