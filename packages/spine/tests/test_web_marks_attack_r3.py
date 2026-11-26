"""The attacker's round three on the web suite's census of expected-failure marks and skips (issue 976, step one).

The finding is a test that failed on 969d069e, driven through the guard's own entries: `web_marks.census`,
`web_marks.vitest_collect` and `web_marks.compare`, as the real-tree guard drives them. Every tree is planted in a
temporary folder, never the real one, and holds fictional code only.

FINDING, CURED in part two of the split (6e5becfd; BLOCKING on 969d069e, OPEN on part one): vitest's own
in-source tests (`if (import.meta.vitest) { const { it, expect } = import.meta.vitest; it(...) }`, vitest's
documented form, typed by the `vitest/importMeta.d.ts` vitest 4.1.12 ships) in a product script under `web/` never run, because `web/vitest.config.ts` has no `includeSource`, and
the census says nothing: the script is not in scope, since `import.meta.vitest` is not one of the ways the
reader knows a script uses vitest's API. On 969d069e `web_marks.py` said "A dead test cannot hide in product code
by any route the reader knows ... the routes it does not know are A and B below"; part one withdrew that claim
and names this route as open. It is OPEN, not BLOCKING, because the fault was there before the census (nothing
ran or checked an in-source test), the census neither makes nor reaches it, and the change no longer claims
product code. Part two cures it (decided on issue 976: an in-source test is refused, not allowed): every read
of `import.meta.vitest`, and `import.meta` reached so that the field read is hidden, is refused. The tests stay
as the witnesses of the cure; `ImportMetaRouteTest` holds three of its rules that the attack on part two found
held by no test (a renamed or computed destructuring of `import.meta`, and a cast of `import.meta` that reads a
lawful field).
"""
import pathlib
import tempfile
import textwrap
import unittest

from packages.spine.tests import web_marks

REPO = pathlib.Path(__file__).resolve().parents[3]
NODE_MODULES = REPO / "web" / "node_modules"


def _plant(files):
    holder = tempfile.TemporaryDirectory(prefix="web-marks-attack-r3-")
    root = pathlib.Path(holder.name)
    for rel, text in {"packages/fictional/writer.py": "# fictional\n", **files}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")
    return holder, root


class InSourceTestTest(unittest.TestCase):
    """FINDING (issue 976), cured in part two: vitest's in-source tests in product code are refused.

    What follows is the finding as found on 969d069e (BLOCKING then; OPEN on part one).

    Where: `packages/spine/tests/web_marks.py`, `census` and `_READER`. A script under `web/` that is not a test
    file is held to the test files' rules only if it "uses vitest's API": imports or re-exports from `vitest`,
    names vitest's injected `it`, `test`, `describe` or `suite`, or reaches one through `globalThis` by name. vitest
    hands its API to product code a fourth way, `import.meta.vitest` (in-source testing, typed by
    `vitest/importMeta.d.ts`). The reader does not look at it, so the script is product code to the census, and
    the test it registers is no registration: nothing to compare.

    What happens: each planted product script holds an in-source test that fails, in vitest's documented form;
    a test file beside it imports the script and holds a test that passes. vitest, run with the configuration
    main has (no `includeSource`), collects only the passing test; the in-source test never runs and is reported
    nowhere. The census refuses nothing and `compare` finds nothing. Planted in the real tree with main's own
    `web/vitest.config.ts` (removed after, tree clean), the real-tree guard's three tests pass and `npx vitest run`
    says `Tests 1 passed (1)`. The configuration is a wall path, so the maker who writes such a test cannot add
    `includeSource` in passing, and nothing tells it the test does not run.

    Who is harmed: the member and the seat. A witness written beside the product code it checks, the way vitest
    documents, stops running before it ever ran, the suite stays green, and the census's own words say no dead
    test can hide in product code but by two deliberate routes.

    A cure the code allows: take `import.meta.vitest` for a use of vitest's API (the script enters the scope, and
    a test registered there is refused: vitest does not collect it), and say so in the scope's words.
    """
    SHAPES = {
        "destructured from import.meta.vitest, as vitest documents it": (
            "export const showsAll = (only: 'mine' | 'all') => only === 'all'\n"
            "\n"
            "if (import.meta.vitest) {\n"
            "  const { it, expect } = import.meta.vitest\n"
            "  it('shows everything when asked for all', () => { expect(showsAll('all')).toBe(false) })\n"
            "}\n"),
        "called through import.meta.vitest": (
            "export const label = (kind: string) => `a fictional ${kind}`\n"
            "import.meta.vitest?.test('labels a flood', () => { throw new Error('fictional defect') })\n"),
    }

    def test_an_in_source_test_that_never_runs_is_refused_or_named(self):
        """An in-source test in a product script, which vitest never runs, is refused or named by the comparison."""
        self._an_in_source_test_that_never_runs_is_refused_or_named()

    def _an_in_source_test_that_never_runs_is_refused_or_named(self):
        files = {}
        for i, code in enumerate(self.SHAPES.values()):
            files[f"web/src/console/product{i}.ts"] = code
            files[f"web/src/console/product{i}.test.tsx"] = (
                "import { expect, it } from 'vitest'\n"
                f"import * as product from './product{i}'\n"
                "it('runs', () => { expect(product).toBeTruthy() })\n")
        holder, root = _plant(files)
        with holder:
            census = web_marks.census(root, node_modules=NODE_MODULES)
            collected = web_marks.vitest_collect(root, node_modules=NODE_MODULES, own_config=False)
        disagreements = web_marks.compare(census, collected)
        for i, shape in enumerate(self.SHAPES):
            product = f"web/src/console/product{i}.ts"
            with self.subTest(shape=shape):
                names = [t.name for t in collected.tests if t.file in (product, f"web/src/console/product{i}.test.tsx")]
                self.assertEqual(names, ["runs"], "precondition: vitest collects only the passing test")
                said = ([str(r) for r in census.refusals if r.path == product]
                        + [str(r) for r in disagreements if r.path == product])
                self.assertTrue(
                    said,
                    f"{product}: an in-source vitest test never runs, and neither the census nor the comparison "
                    "says a word")



class ImportMetaRouteTest(unittest.TestCase):
    """Rules of part two that no test held when it was attacked (issue 976): each break below survived the guard's
    own module. A renamed or computed destructuring of `import.meta` is a read of `import.meta.vitest` (or hides
    which field it reads), so the product script that holds one is refused; without the rule, an in-source test
    written behind it never runs and nothing says so. A cast of `import.meta` that reads `env` is lawful, and must
    not be taken for `import.meta` as a whole value."""

    def test_a_renamed_or_computed_destructuring_of_import_meta_is_refused(self):
        for code in ("const { vitest: vt } = import.meta as any\nexport const label = 'x'\n"
                     "vt?.it('never runs', () => { throw new Error('fictional defect') })\n",
                     "const { ['vi' + 'test']: vt } = import.meta as any\nexport const label = 'x'\n"
                     "vt?.it('never runs', () => { throw new Error('fictional defect') })\n"):
            with self.subTest(code=code):
                holder, root = _plant({"web/src/console/product.ts": code,
                                       "web/src/console/product.test.tsx": "it('runs', () => {})\n"})
                with holder:
                    census = web_marks.census(root, node_modules=NODE_MODULES)
                refused = [r for r in census.refusals if r.path == "web/src/console/product.ts"]
                self.assertTrue(refused, "a destructuring of import.meta that reaches vitest was not refused")
                self.assertIn("line 1:", refused[0].words)

    def test_a_cast_of_import_meta_that_reads_a_lawful_field_is_not_refused(self):
        holder, root = _plant({
            "web/src/console/settings.ts": (
                "export const api = (import.meta as unknown as { env: Record<string, string> }).env.VITE_API\n"
                "export const mode = (import.meta).env.MODE\n"
                "export const icon = new URL('./icon.svg', (import.meta as ImportMeta).url).href\n"),
            "web/src/console/settings.test.tsx": "it('runs', () => {})\n"})
        with holder:
            census = web_marks.census(root, node_modules=NODE_MODULES)
        self.assertEqual([str(r) for r in census.refusals], [])


if __name__ == "__main__":
    unittest.main()
