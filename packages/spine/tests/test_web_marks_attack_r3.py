"""The attacker's round three on the web suite's census of expected-failure marks and skips (issue 976, step one).

Driven through the guard's own entry `web_marks.census`. Every tree is planted in a temporary folder, never the
real one, and holds fictional code only.

FINDING, CURED in part two of the split (6e5becfd; BLOCKING on 969d069e, OPEN on part one): vitest's own
in-source tests (`if (import.meta.vitest) { const { it, expect } = import.meta.vitest; it(...) }`, vitest's
documented form, typed by the `vitest/importMeta.d.ts` vitest 4.1.12 ships) in a product script under `web/` never run, because `web/vitest.config.ts` has no `includeSource`, and
the census says nothing: the script is not in scope, since `import.meta.vitest` is not one of the ways the
reader knows a script uses vitest's API. On 969d069e `web_marks.py` said "A dead test cannot hide in product code
by any route the reader knows ... the routes it does not know are A and B below"; part one withdrew that claim
and names this route as open. It is OPEN, not BLOCKING, because the fault was there before the census (nothing
ran or checked an in-source test), the census neither makes nor reaches it, and the change no longer claims
product code. Part two cures it (decided on issue 976: an in-source test is refused, not allowed): every read
of `import.meta.vitest`, and `import.meta` reached so that the field read is hidden, is refused.
`ImportMetaRouteTest` holds three of its rules that the attack on part two found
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
