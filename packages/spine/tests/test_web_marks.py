"""The web suite's expected failures and skips, held to the Python marks' discipline (issue 976, step one).

`REVIEW.md` asks, of a change that edits a path an expected-failure mark names, whether that test now passes:
"a deferred defect must not outlive its reason". `test_suite_integrity.py` keeps the Python marks honest; this
module keeps the web's: vitest's `it.fails` in `web/src/**/*.test.tsx`, with the tree's two comment lines
directly above it,

    // EXPECTED_FAILURE: the condition the test waits for, in words
    // EXPECTED_FAILURE_PATH: web/src/console/session.ts

and no web test skipped, left to do, or run alone. The reader is `web_marks.py`; it parses with the TypeScript
that `web/` installs, so a comment, a string, a template and JSX text are told apart by TypeScript's parser and
not by a pattern of this module's.

Ways it can fail, each witnessed below by a planted shape in a temporary tree, never the real one (the
classes that compare with vitest also have vitest collect their planted tree; the others ask the census alone):
- a skip, a todo or an `.only` in any form vitest 4.1.12 accepts (the chain, `skipIf`/`runIf`, an options
  object, a test with no function, a runtime `context.skip`);
- a test vitest never collects, so it never runs and vitest reports it nowhere: registered under a false
  condition, after a `return`, in a loop or table that is empty, in a function nobody calls, after collection,
  or by a helper in another file. The reader names the file and line of every registration, vitest names the
  line of every test it collects, and the two are compared in both directions (`web_marks.compare`), with the
  number of tests at each registration where the reader can count it;
- a mark with no condition, no path, a path that is not a repository-relative file (another letter case, a
  folder, a link, a file that is not there), in its first path or any other;
- the lines above a test that is not marked (a cured test that kept them), above a `describe`, or in a block
  comment or after code on the same line;
- mark-shaped text in a string, a template or JSX text taken for a mark, and a real mark missed behind one;
- `it.fails` reached through an alias, a wrapper, a loop, an import under another name, `globalThis` (also
  through a cast);
- a test registered through a binding named like the API that is not vitest's (the `test` vitest hands a
  describe body, a local that parks every `it`, a parameter, a binding taken from `globalThis`), which vitest may
  never collect: refused at its line. An ambient `declare` is no binding, so its calls are compared like any
  other. Reading a field through such a name, a field named `test`, and `typeof it` stay lawful;
- a mark or a test in a file vitest does not collect (a `.ts`, `.js` or `.mjs` file, a `.spec` file, a test
  outside `web/src`), and the reverse: product code that merely names a field `only` or a function `describe`
  taken for vitest's API;
- vitest's in-source tests (`import.meta.vitest`): every read of it, in a product script or a test file, refused,
  and a test registered through it refused at its own line; `import.meta` reached so the field read is hidden
  refused too; `import.meta.env`, `import.meta.url` and a type of `ImportMeta` untouched;
- the previous test's lines taken for this one's; a link among the test files followed; a file TypeScript
  cannot parse read as empty; a census that passes because it found no test file;
- the reader and vitest disagreeing, in each direction the comparison checks (`CompareDirectionsTest` gives the
  comparison made-up collections that disagree one way at a time).

What this keeps, and what it does not claim, is in `web_marks.py` ("WHAT THE COUNT KEEPS"): in the files vitest
collects and the scripts under `web/` that use vitest's API in the ways it lists, a test registered through
vitest's own names that vitest does not collect, a call through another binding named like the API, and a
collected test with no registration at its line are refused, and so is any read of `import.meta.vitest` (vitest's
in-source testing), with a test registered through it refused at its own line. Product code beyond that list is
not claimed: the family of routes to vitest's API other than its own names is listed there under "What it cannot
see", as examples, not a boundary.
"""
import os
import pathlib
import tempfile
import textwrap
import unittest

from road import expected_failures
from packages.spine.tests import web_marks

REPO = pathlib.Path(__file__).resolve().parents[3]
NODE_MODULES = REPO / "web" / "node_modules"
PATH_ON_DISK = "packages/fictional/writer.py"  # a file each planted tree holds, for a mark to name
MARK = (f"// EXPECTED_FAILURE: the fictional writer produces a receipt\n"
        f"// EXPECTED_FAILURE_PATH: {PATH_ON_DISK}\n")
BODY = "() => { throw new Error('fictional receipt missing') }"


def _plant(files):
    """A temporary repository: `files` maps a repository-relative path to its text, or to ("link", target)."""
    holder = tempfile.TemporaryDirectory(prefix="web-marks-")
    root = pathlib.Path(holder.name)
    files = {PATH_ON_DISK: "# fictional\n", "web/src/plain.test.tsx": "it('plain', () => {})\n", **files}
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, tuple):
            os.symlink(text[1], path)
        elif text is not None:
            path.write_text(textwrap.dedent(text), encoding="utf-8")
    return holder, root


def _census(files):
    holder, root = _plant(files)
    with holder:
        return web_marks.census(root, node_modules=NODE_MODULES)


def _both(files):
    """The census of a planted tree and what vitest itself collects from it."""
    holder, root = _plant(files)
    with holder:
        return (web_marks.census(root, node_modules=NODE_MODULES),
                web_marks.vitest_collect(root, node_modules=NODE_MODULES, own_config=False))


def _refused(census, path):
    return [r for r in census.refusals if r.path == path]


class AgreementMixin:
    def assert_agrees_with_vitest(self, census, collected):
        """The census and vitest's collection agree: `web_marks.compare` finds nothing. Its words name each file
        and line where they part."""
        found = [str(r) for r in web_marks.compare(census, collected)]
        if found:  # every disagreement in full: a list's diff would show only the first
            self.fail("the census and vitest's own collection disagree:\n" + "\n".join(found))


class RealTreeTest(AgreementMixin, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The real tree is collected once (the module's dearest step) and read here once; `read_tree` reads it
        # again below, because that entry is what the test asks about.
        cls.census = web_marks.census(REPO)
        cls.collected = web_marks.vitest_collect(REPO)

    def test_the_web_tests_hide_nothing_and_every_mark_is_whole(self):
        self.assertEqual([str(r) for r in self.census.refusals], [],
                         "a web test is skipped, todo or .only, or a web mark is malformed")
        self.assertGreater(len(self.census.files), 10, "the census found almost no web test file")
        self.assertGreater(self.census.tests, 300, "the census stopped finding the web suite's tests")

    def test_vitest_collects_exactly_what_the_census_reads(self):
        self.assertEqual(self.collected.errors, (), "vitest could not collect a web test file")
        self.assert_agrees_with_vitest(self.census, self.collected)
        counted = [r.count for r in self.census.registrations if r.count is not None]
        self.assertEqual(len(self.census.registrations), self.census.tests)
        self.assertGreaterEqual(len(self.collected.tests), sum(counted) + len(self.census.registrations) - len(counted),
                                "vitest collects fewer tests than the census registers")

    def test_the_marks_have_the_roads_shape(self):
        marks = web_marks.read_tree(REPO)
        self.assertEqual(set(marks), set(self.census.marks))
        for test_id, mark in marks.items():
            self.assertIsInstance(mark, expected_failures.Mark)
            self.assertTrue(test_id.startswith("web/src/") and " > " in test_id, test_id)
            self.assertEqual(mark, self.census.marks[test_id].mark)


class HidingFormsTest(AgreementMixin, unittest.TestCase):
    # form -> (words the refusal names, its kind). A hiding form is "hidden": `read_marks` passes over it, so the
    # road's listing of marks still answers; a runtime skip the census cannot follow is "unreadable".
    # Every form in @vitest/runner 4.1.12's own declarations (`ChainableTestContextMap`, `ChainableSuiteContextMap`,
    # `ExtendedAPI`, `TestOptions`) and implementation (`createTaskCollector`, `parseArguments`: a test with no
    # function is a todo) that keeps a test from running, plus the test context's `skip`.
    FORMS = {
        "it.skip('x', () => {})": ("it.skip", "hidden"),
        "test.skip('x', () => {})": ("test.skip", "hidden"),
        "describe.skip('d', () => { it('x', () => {}) })": ("describe.skip", "hidden"),
        "suite.skip('d', () => { it('x', () => {}) })": ("suite.skip", "hidden"),
        "it.concurrent.skip('x', async () => {})": ("it.concurrent.skip", "hidden"),
        "it.skip.each([1, 2])('x %s', () => {})": ("it.skip.each", "hidden"),
        "it.todo('x')": ("it.todo", "hidden"),
        "test.todo('x')": ("test.todo", "hidden"),
        "describe.todo('d')": ("describe.todo", "hidden"),
        "it.only('x', () => {})": ("it.only", "hidden"),
        "test.only('x', () => {})": ("test.only", "hidden"),
        "describe.only('d', () => { it('x', () => {}) })": ("describe.only", "hidden"),
        "describe.concurrent.only('d', () => { it('x', () => {}) })": ("describe.concurrent.only", "hidden"),
        "it.skipIf(true)('x', () => {})": ("it.skipIf", "hidden"),
        "it.runIf(false)('x', () => {})": ("it.runIf", "hidden"),
        "test.skipIf(true).concurrent('x', async () => {})": ("test.skipIf", "hidden"),
        "describe.skipIf(true)('d', () => { it('x', () => {}) })": ("describe.skipIf", "hidden"),
        "describe.runIf(false)('d', () => { it('x', () => {}) })": ("describe.runIf", "hidden"),
        "it('x')": ("no function", "hidden"),
        "describe('d')": ("no function", "hidden"),
        "it('x', undefined)": ("no function", "hidden"),
        "it('x', { skip: true }, () => {})": ("skip", "hidden"),
        "it('x', { todo: true }, () => {})": ("todo", "hidden"),
        "it('x', { only: true }, () => {})": ("only", "hidden"),
        "describe('d', { skip: true }, () => { it('x', () => {}) })": ("skip", "hidden"),
        "it('x', (context) => { context.skip() })": (".skip", "unreadable"),
        "it('x', ({ skip }) => { skip() })": ("skip", "unreadable"),
        "it('x', (ctx) => { ctx['skip']() })": ("skip", "unreadable"),
    }

    def test_every_form_that_keeps_a_web_test_from_running_is_refused(self):
        files = {f"web/src/form{i}.test.tsx": f"{code}\n" for i, code in enumerate(self.FORMS)}
        census, collected = _both(files)
        for i, (code, (words, kind)) in enumerate(self.FORMS.items()):
            with self.subTest(code=code):
                refused = _refused(census, f"web/src/form{i}.test.tsx")
                self.assertTrue(refused, "not refused")
                self.assertIn(words, " ".join(r.words for r in refused if r.kind == kind), [str(r) for r in refused])
                if kind == "hidden":  # read_marks passes over a hidden test (RoadShapeTest asks it directly)
                    self.assertEqual({r.kind for r in refused}, {"hidden"}, [str(r) for r in refused])
        self.assertEqual(_refused(census, "web/src/plain.test.tsx"), [])
        self.assert_agrees_with_vitest(census, collected)
        # vitest turns `.only` into run (and its neighbours into skip) once it has collected a file.
        self.assertEqual({t.mode for t in collected.tests} - {"run"}, {"skip", "todo"},
                         "vitest's own modes did not reach the comparison")

    def test_an_expected_failure_that_is_also_skipped_is_refused(self):
        census = _census({"web/src/both.test.tsx": MARK + f"it.fails.skip('x', {BODY})\n"})
        self.assertTrue(any(r.kind == "hidden" for r in _refused(census, "web/src/both.test.tsx")))


class MarkFormsTest(AgreementMixin, unittest.TestCase):
    FORMS = {
        "it": f"it.fails('x', {BODY})",
        "test": f"test.fails('x', {BODY})",
        "concurrent first": f"it.concurrent.fails('x', async {BODY})",
        "concurrent last": f"test.fails.concurrent('x', async {BODY})",
        "sequential": f"it.sequential.fails('x', {BODY})",
        "each": f"it.fails.each([1, 2, 3])('x %s', {BODY})",
        "for": f"test.fails.for([1, 2])('x %s', {BODY})",
        "split": f"it\n  .fails(\n    'x',\n    {BODY},\n  )",
        "timeout": f"it.fails('x', {BODY}, 5000)",
        "options": f"it.fails('x', {{ timeout: 5000 }}, {BODY})",
    }

    def test_every_form_of_an_expected_failure_is_read_with_its_lines(self):
        files = {f"web/src/mark{i}.test.tsx": MARK + code + "\n" for i, code in enumerate(self.FORMS.values())}
        files["web/src/nested.test.tsx"] = (
            "describe('outer', () => {\n  describe.each([1, 2])('inner %s', () => {\n"
            + textwrap.indent(MARK, "    ") + f"    it.fails('deep', {BODY})\n  }})\n}})\n")
        census, collected = _both(files)
        self.assertEqual([str(r) for r in census.refusals], [])
        for i, name in enumerate(self.FORMS):
            with self.subTest(form=name):
                found = [m for m in census.marks.values() if m.file == f"web/src/mark{i}.test.tsx"]
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0].mark, expected_failures.Mark(
                    "the fictional writer produces a receipt", (PATH_ON_DISK,)))
        self.assertIn("web/src/nested.test.tsx > outer > inner %s > deep", census.marks)
        self.assertEqual(census.marks["web/src/nested.test.tsx > outer > inner %s > deep"].cases, 2)
        self.assertEqual(len([t for t in collected.tests if t.fails]), sum(m.cases for m in census.marks.values()))
        self.assert_agrees_with_vitest(census, collected)

    def test_a_mark_may_name_several_paths_and_say_why_above_its_lines(self):
        census = _census({
            "web/src/x.tsx": "export {}\n",
            "web/src/m.test.tsx": ("// Why: the fictional writer loses the receipt.\n" + MARK
                                   + "// EXPECTED_FAILURE_PATH: web/src/x.tsx\n" + f"it.fails('x', {BODY})\n")})
        self.assertEqual([str(r) for r in census.refusals], [])
        (mark,) = census.marks.values()
        self.assertEqual(mark.mark.paths, (PATH_ON_DISK, "web/src/x.tsx"))


class MalformedMarkTest(unittest.TestCase):
    def assert_refused(self, files, words, path="web/src/m.test.tsx", read=0):
        census = _census(files)
        refused = _refused(census, path)
        self.assertTrue(refused, f"not refused: {files}")
        self.assertIn(words, " ".join(r.words for r in refused))
        self.assertEqual(len(census.marks), read, "a malformed mark was read as a mark")
        return refused

    def test_a_mark_needs_one_condition_in_words(self):
        path = f"// EXPECTED_FAILURE_PATH: {PATH_ON_DISK}\n"
        for lines, words in (
                (path, "EXPECTED_FAILURE:"),
                ("// EXPECTED_FAILURE:\n" + path, "EXPECTED_FAILURE:"),
                ("// EXPECTED_FAILURE:    \n" + path, "EXPECTED_FAILURE:"),
                ("// EXPECTED_FAILURE: one\n// EXPECTED_FAILURE: two\n" + path, "EXPECTED_FAILURE:"),
                ("", "EXPECTED_FAILURE:")):
            with self.subTest(lines=lines):
                self.assert_refused({"web/src/m.test.tsx": lines + f"it.fails('x', {BODY})\n"}, words)

    def test_a_mark_needs_existing_files_named_exactly(self):
        condition = "// EXPECTED_FAILURE: the fictional writer produces a receipt\n"
        cases = {
            "": ("EXPECTED_FAILURE_PATH", {}),
            "// EXPECTED_FAILURE_PATH:\n": ("EXPECTED_FAILURE_PATH", {}),
            "// EXPECTED_FAILURE_PATH: ../writer.py\n": ("EXPECTED_FAILURE_PATH", {}),
            "// EXPECTED_FAILURE_PATH: /packages/fictional/writer.py\n": ("EXPECTED_FAILURE_PATH", {}),
            "// EXPECTED_FAILURE_PATH: packages/fictional/*.py\n": ("EXPECTED_FAILURE_PATH", {}),
            f"// EXPECTED_FAILURE_PATH: {PATH_ON_DISK}\n// EXPECTED_FAILURE_PATH: {PATH_ON_DISK}\n":
                ("EXPECTED_FAILURE_PATH", {}),
            "// EXPECTED_FAILURE_PATH: packages/fictional/gone.py\n": ("no file", {}),
            "// EXPECTED_FAILURE_PATH: packages/fictional/Writer.py\n": ("letter case", {}),
            "// EXPECTED_FAILURE_PATH: Packages/fictional/writer.py\n": ("letter case", {}),
            "// EXPECTED_FAILURE_PATH: packages/fictional\n": ("not a file", {}),
            "// EXPECTED_FAILURE_PATH: packages/fictional/linked.py\n":
                ("link", {"packages/fictional/linked.py": ("link", "writer.py")}),
            "// EXPECTED_FAILURE_PATH: packages/door/writer.py\n":
                ("link", {"packages/door": ("link", "fictional")}),
        }
        for lines, (words, extra) in cases.items():
            with self.subTest(lines=lines):
                self.assert_refused({"web/src/m.test.tsx": condition + lines + f"it.fails('x', {BODY})\n", **extra},
                                    words)

    def test_every_path_of_a_mark_is_checked_not_only_the_first(self):
        self.assert_refused({"web/src/m.test.tsx": (
            MARK + "// EXPECTED_FAILURE_PATH: packages/fictional/gone.py\n" + f"it.fails('x', {BODY})\n")},
            "packages/fictional/gone.py: no file")

    def test_malformed_mark_lines_are_refused_not_passed_over(self):
        for lines in ("// EXPECTED_FAILURES: plural\n", "//EXPECTED_FAILURE_PATHS: web/src/x.tsx\n",
                      "// EXPECTED_FAILURE - a dash\n"):
            with self.subTest(lines=lines):
                self.assert_refused({"web/src/m.test.tsx": MARK + lines + f"it.fails('x', {BODY})\n"}, "mark line")

    def test_lines_above_a_test_that_is_not_marked_are_refused(self):
        for code in ("it('cured', () => {})", "test.concurrent('cured', async () => {})",
                     f"describe('d', () => {{ it.fails('x', {BODY}) }})", "const x = 1", "export {}"):
            with self.subTest(code=code):
                self.assert_refused({"web/src/m.test.tsx": MARK + code + "\n"}, "not an expected failure")
        self.assert_refused({"web/src/m.test.tsx": f"it('x', () => {{}})\n{MARK}"}, "not an expected failure")

    def test_mark_lines_in_a_block_comment_or_after_code_are_refused(self):
        self.assert_refused({"web/src/m.test.tsx": "/*\n" + MARK + "*/\n" + f"it.fails('x', {BODY})\n"},
                            "block comment")
        self.assert_refused({"web/src/m.test.tsx": (
            "const a = 1 // EXPECTED_FAILURE: the fictional writer produces a receipt\n"
            f"// EXPECTED_FAILURE_PATH: {PATH_ON_DISK}\nit.fails('x', {BODY})\n")}, "same line")

    def test_an_expected_failure_written_as_an_option_is_refused(self):
        self.assert_refused({"web/src/m.test.tsx": MARK + f"it('x', {{ fails: true }}, {BODY})\n"}, "fails")
        self.assert_refused({"web/src/m.test.tsx": (
            f"describe('d', {{ fails: true }}, () => {{ it('x', {BODY}) }})\n")}, "fails")

    def test_two_marks_with_one_name_are_refused(self):
        self.assert_refused({"web/src/m.test.tsx": (MARK + f"it.fails('x', {BODY})\n") * 2}, "twice", read=1)

    def test_the_previous_tests_lines_are_not_this_ones(self):
        refused = self.assert_refused({"web/src/m.test.tsx": (
            MARK + f"it.fails('a', {BODY})\nit.fails('b', {BODY})\n")}, "EXPECTED_FAILURE:", read=1)
        census = _census({"web/src/m.test.tsx": MARK + f"it.fails('a', {BODY})\nit('b', () => {{}})\n"})
        self.assertEqual([str(r) for r in census.refusals], [])
        self.assertEqual(list(census.marks), ["web/src/m.test.tsx > a"])
        self.assertTrue(all(r.line == 4 for r in refused), [str(r) for r in refused])


class LookAlikeTest(unittest.TestCase):
    def test_mark_shaped_text_that_is_not_a_comment_is_not_a_mark(self):
        code = (
            "const s = '// EXPECTED_FAILURE: a string, not a mark'\n"
            "const t = `\n" + MARK + "`\n"
            "const j = <p>\n" + MARK + "</p>\n"
            "const r = /\\/\\/ EXPECTED_FAILURE: a pattern/\n"
            "const u = 'it.skip(\\'x\\', () => {}) and it.fails'\n"
            "it('plain', () => { expect(`it.only(${s})`).toBeTruthy() })\n")
        census = _census({"web/src/m.test.tsx": code})
        self.assertEqual([str(r) for r in census.refusals], [])
        self.assertEqual(census.marks, {})

    def test_a_real_mark_behind_a_look_alike_is_still_read(self):
        code = (
            "const t = `it.skip('x') // EXPECTED_FAILURE: in a template ${'`'}`\n"
            "const r = /'/\n"
            "const j = <p>don't // it.skip(</p>\n"
            + MARK + f"it.fails('real', {BODY})\n"
            "it.skip('hidden after look-alikes', () => {})\n")
        census = _census({"web/src/m.test.tsx": code})
        self.assertEqual(list(census.marks), ["web/src/m.test.tsx > real"])
        self.assertEqual([(r.kind, r.line) for r in census.refusals], [("hidden", 7)])


class UnreadableShapeTest(AgreementMixin, unittest.TestCase):
    SHAPES = {
        "alias of the modifier": f"const f = it.fails\n{MARK}f('x', {BODY})",
        "alias of a skip, the only sign": "const s = it.skip\ns('x', () => {})",
        "the root handed to a helper, the only sign": "const later = (api: any) => api\nlater(it)('x', () => {})",
        "alias of the root": f"const t = it\n{MARK}t.fails('x', {BODY})",
        "root passed on": f"function run(api: any) {{ api.fails('x', {BODY}) }}\nrun(it)",
        "wrapper": f"function xfail(name: string) {{\n{MARK}  it.fails(name, {BODY})\n}}\nxfail('a')\nxfail('b')",
        "loop": f"for (const n of ['a', 'b']) {{\n{MARK}  it.fails(n, {BODY})\n}}",
        "computed": f"{MARK}it['fails']('x', {BODY})",
        "comma": f"{MARK}(0, it.fails)('x', {BODY})",
        "void": f"{MARK}void it.fails('x', {BODY})",
        "expression body": f"describe('d', () =>\n  it.fails('x', {BODY}))",
        "globalThis": f"{MARK}globalThis.it.fails('x', {BODY})",
        "import alias": f"import {{ it as spec }} from 'vitest'\n{MARK}spec.fails('x', {BODY})",
        "namespace import": f"import * as v from 'vitest'\n{MARK}v.it.fails('x', {BODY})",
        "extend": f"const mine = it.extend({{}})\n{MARK}mine.fails('x', {BODY})",
        "runner": f"import {{ createTaskCollector }} from 'vitest/suite'\nconst c = createTaskCollector(() => {{}})",
        "options variable": f"const o = {{ fails: true }}\n{MARK}it('x', o, {BODY})",
        "spread options": f"const o = {{ fails: true }}\n{MARK}it('x', {{ ...o }}, {BODY})",
        "unknown modifier": f"it.sometimes('x', {BODY})",
        "local it": f"const it = (globalThis as any).it\n{MARK}it.fails('x', {BODY})",
        "tagged table": f"{MARK}it.fails.each`\n  a | b\n  ${{1}} | ${{2}}\n`('x $a', {BODY})",
        "unparsable": f"{MARK}it.fails('x', {BODY}",
    }

    def test_shapes_the_census_cannot_follow_are_refused_and_vitest_agrees(self):
        files = {f"web/src/shape{i}.test.tsx": code + "\n" for i, code in enumerate(self.SHAPES.values())}
        holder, root = _plant(files)
        with holder:
            census = web_marks.census(root, node_modules=NODE_MODULES)
            for i, name in enumerate(self.SHAPES):
                with self.subTest(shape=name):
                    self.assertTrue(_refused(census, f"web/src/shape{i}.test.tsx"), "not refused")
            self.assertEqual([m.file for m in census.marks.values() if not _refused(census, m.file)], [],
                             "a mark was read from a shape the census did not refuse")
            unparsable = f"web/src/shape{list(self.SHAPES).index('unparsable')}.test.tsx"
            os.unlink(root / unparsable)
            census = web_marks.census(root, node_modules=NODE_MODULES)
            collected = web_marks.vitest_collect(root, node_modules=NODE_MODULES, own_config=False)
        self.assertGreater(len([t for t in collected.tests if t.fails]), 5, "vitest itself collected no planted mark")
        self.assertEqual([file for file, _message in collected.errors],
                         [f"web/src/shape{list(self.SHAPES).index('unknown modifier')}.test.tsx"])
        self.assert_agrees_with_vitest(census, collected)

    def test_a_tagged_template_table_alone_is_refused_by_the_census(self):
        census = _census({"web/src/t.test.tsx": "it.each`\n  a\n  ${1}\n`('x $a', () => {})\n"})
        self.assertIn("tagged-template", " ".join(r.words for r in _refused(census, "web/src/t.test.tsx")))

    def test_globalThis_alone_is_refused_by_the_census(self):
        census = _census({"web/src/g.test.tsx": "globalThis.it('x', () => {})\n"})
        self.assertTrue(_refused(census, "web/src/g.test.tsx"))


class WhereTheTestsAreTest(unittest.TestCase):
    def test_a_mark_or_test_where_vitest_does_not_look_is_refused(self):
        for path in ("web/src/m.test.ts", "web/src/m.spec.tsx", "web/tests/m.test.tsx", "web/m.test.tsx",
                     "web/src/helper.ts", "web/src/console/helper.tsx"):
            with self.subTest(path=path):
                census = _census({path: MARK + f"it.fails('x', {BODY})\n"})
                self.assertTrue(_refused(census, path), "not refused")

    def test_a_helper_that_registers_or_skips_a_test_is_refused(self):
        for code in ("import type { TestContext } from 'vitest'\n"
                     "export function skipIt(context: TestContext) { context.skip() }\n",
                     f"export function register() {{ it.fails('x', {BODY}) }}\n",
                     "export const later = () => test.skipIf(true)('x', () => {})\n",
                     "export const cast = <T,>(x: unknown) => <T>x\nexport function r() { it('x', () => {}) }\n"):
            with self.subTest(code=code):
                census = _census({"web/src/helper.ts": code})
                self.assertTrue(_refused(census, "web/src/helper.ts"), "not refused")
        for path in ("web/src/helper.js", "web/src/helper.mjs", "web/src/helper.cjs", "web/src/a11y.profile.test.mjs"):
            with self.subTest(path=path):
                census = _census({path: "export function r() { it('x', () => {}) }\n"})
                self.assertTrue(_refused(census, path), "not refused")
        census = _census({"web/src/helper.ts": "export const cast = <T,>(x: unknown) => <T>x\n"})
        self.assertEqual([str(r) for r in census.refusals], [], "a .ts helper was not parsed as TypeScript")

    def test_a_link_among_the_tests_is_reported_and_not_followed(self):
        outside = MARK + f"it.fails('x', {BODY})\nit.skip('y', () => {{}})\n"
        for files in ({"elsewhere/x.test.tsx": outside, "web/src/l.test.tsx": ("link", "../../elsewhere/x.test.tsx")},
                      {"elsewhere/x.test.tsx": outside, "web/src/linked": ("link", "../../elsewhere")}):
            with self.subTest(files=sorted(files)):
                census = _census(files)
                self.assertTrue(any("link" in r.words for r in census.refusals), [str(r) for r in census.refusals])
                self.assertEqual(census.marks, {})
                self.assertFalse(any(r.kind == "hidden" for r in census.refusals), "the link was followed")

    def test_no_test_file_at_all_is_refused(self):
        for files in ({"web/src/plain.test.tsx": None}, {"web/src/plain.test.tsx": None, "web/src/a.tsx": "x\n"}):
            with self.subTest(files=files):
                census = _census(files)
                self.assertEqual(census.files, ())
                self.assertTrue(any("no web test file" in r.words for r in census.refusals))

    def test_the_reader_without_its_toolchain_raises_rather_than_reads_nothing(self):
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(RuntimeError):
                web_marks.read_marks(MARK + f"it.fails('x', {BODY})\n", "web/src/m.test.tsx",
                                     node_modules=pathlib.Path(empty))


class RoadShapeTest(unittest.TestCase):
    def test_read_marks_answers_as_the_roads_reader_does(self):
        source = ("describe('outer', () => {\n" + MARK + f"  it.fails('x', {BODY})\n}})\n"
                  "it.skip(\"a skip is the guard's business, not the reader's\", () => {})\n")
        marks = web_marks.read_marks(source, "web/src/m.test.tsx")
        self.assertEqual(marks, {"web/src/m.test.tsx > outer > x": expected_failures.Mark(
            "the fictional writer produces a receipt", (PATH_ON_DISK,))})
        self.assertEqual(web_marks.read_marks("it('x', () => {})\n", "web/src/m.test.tsx"), {})
        with self.assertRaisesRegex(ValueError, "EXPECTED_FAILURE_PATH"):
            web_marks.read_marks("// EXPECTED_FAILURE: words\n" + f"it.fails('x', {BODY})\n", "web/src/m.test.tsx")
        with self.assertRaisesRegex(ValueError, "not an expected failure"):
            web_marks.read_marks(MARK + "it('cured', () => {})\n", "web/src/m.test.tsx")
        with self.assertRaisesRegex(ValueError, "EXPECTED_FAILURE_PATH"):
            web_marks.read_marks("// EXPECTED_FAILURE: words\n// EXPECTED_FAILURE_PATH: ../writer.py\n"
                                 f"it.fails('x', {BODY})\n", "web/src/m.test.tsx")
        with self.assertRaisesRegex(ValueError, "used as a value"):
            web_marks.read_marks("const s = it.skip\ns('x', () => {})\n", "web/src/m.test.tsx")
        self.assertTrue(web_marks.is_test_source("web/src/console/ConsoleSeat.test.tsx"))
        for path in ("web/src/x.test.ts", "web/x.test.tsx", "web/src/x.tsx", "packages/spine/tests/test_x.py"):
            self.assertFalse(web_marks.is_test_source(path), path)


class LineComparisonTest(AgreementMixin, unittest.TestCase):
    """A test vitest never collects never runs, and vitest reports it nowhere, not even as skipped. The reader
    names the lines of every registration; the comparison refuses one at whose lines vitest collects nothing, and
    a collected test at a line where the reader saw none (round one's finding on #981)."""
    # shape -> (the test file, the line of the test that never runs)
    NEVER_COLLECTED = {
        "a false condition": ("it('runs', () => {})\nif (typeof ResizeObserver !== 'undefined') {\n"
                              "  it('the fictional panel reflows', () => {})\n}\n", 3),
        "after a return": ("describe('d', () => {\n  it('runs', () => {})\n"
                           "  if (!('fictionalSensor' in globalThis)) return\n  it('after', () => {})\n})\n", 4),
        "an empty loop": ("const PANELS: string[] = []\nit('runs', () => {})\nfor (const p of PANELS) {\n"
                          "  it(`${p} names its owner`, () => {})\n}\n", 4),
        "an empty table in a variable": ("const ROWS: string[][] = []\nit('runs', () => {})\n"
                                         "it.each(ROWS)('row %s', () => {})\n", 3),
        "an empty table": ("it('runs', () => {})\nit.each([])('row %s', () => {})\n", 2),
        "a describe.each over an empty table": ("it('runs', () => {})\ndescribe.each([])('d %s', () => {\n"
                                                "  it('inner', () => {})\n})\n", 3),
        "a function nobody calls": ("function shared() {\n  it('shared', () => {})\n}\nit('runs', () => {})\n", 2),
        "after collection": ("it('runs', () => {})\nsetTimeout(() => { it('late', () => {}) }, 0)\n", 2),
        "a helper in another file": ("import { register } from './register'\nit('runs', () => {})\nregister()\n", 3),
        "a test inside a test": ("it('runs', () => {\n  it('inner', () => {})\n})\n", 2),
    }
    COLLECTED = {
        "a loop over three": "for (const n of ['a', 'b', 'c']) {\n  it(`loop ${n}`, () => {})\n}\n",
        "a function called twice": ("function shared(n: string) {\n  it(`shared ${n}`, () => {})\n}\n"
                                    "shared('a')\nshared('b')\n"),
        "a true condition": "if (typeof globalThis === 'object') {\n  it('true branch', () => {})\n}\n",
        "two on a line": "it('a', () => {}); it('b', () => {})\n",
        "counted tables": ("it.each([1, 2, 3])('row %s', () => {})\ndescribe.each([1, 2])('d %s', () => {\n"
                           "  it.each([1, , 2])('inner %s', () => {})\n})\n"),
        "chains over lines": ("it.each([\n  1,\n  2,\n])(\n  'each %s',\n  () => {},\n)\nit\n  .concurrent\n"
                              "  .each([3])\n  ('chain %s', async () => {})\ndescribe.each([\n  'a',\n])('d %s', () => {\n"
                              "  it(\n    'inner',\n    () => {},\n  )\n})\ntest.for([\n  [1, 2],\n])('for %s', () => {})\n"),
    }

    def test_a_test_vitest_never_collects_is_named_and_one_it_collects_is_not(self):
        files = {f"web/src/gone{i}.test.tsx": code for i, (code, _line) in enumerate(self.NEVER_COLLECTED.values())}
        files.update({f"web/src/kept{i}.test.tsx": code for i, code in enumerate(self.COLLECTED.values())})
        files["web/src/register.ts"] = "export function register() {\n  it('from a helper', () => {})\n}\n"
        census, collected = _both(files)
        disagreements = web_marks.compare(census, collected)
        for i, (shape, (code, line)) in enumerate(self.NEVER_COLLECTED.items()):
            with self.subTest(shape=shape):
                path = f"web/src/gone{i}.test.tsx"
                runs = ["d > runs"] if code.startswith("describe") else ["runs"]
                if shape == "a helper in another file":  # vitest places it at the call in the test file
                    runs.append("from a helper")
                self.assertEqual([t.name for t in collected.tests if t.file == path], runs,
                                 "precondition: vitest collects only the test that runs")
                named = [r for r in disagreements if r.path == path]
                self.assertEqual([r.line for r in named], [line], [str(r) for r in disagreements])
        self.assertTrue(_refused(census, "web/src/register.ts"), "the helper that registers a test was not refused")
        for i, shape in enumerate(self.COLLECTED):
            with self.subTest(shape=shape):
                path = f"web/src/kept{i}.test.tsx"
                self.assertEqual([str(r) for r in _refused(census, path)]
                                 + [str(r) for r in disagreements if r.path == path], [])
        counted = {r.first_line: r.count for r in census.registrations
                   if r.file == f"web/src/kept{list(self.COLLECTED).index('counted tables')}.test.tsx"}
        self.assertEqual(counted, {1: 3, 3: 4})
        loops = [r.count for r in census.registrations
                 if r.file == f"web/src/kept{list(self.COLLECTED).index('a loop over three')}.test.tsx"]
        self.assertEqual(loops, [None], "a registration in a loop was given a count")


class CompareDirectionsTest(unittest.TestCase):
    """The comparison, given made-up collections that disagree one way at a time."""
    F = "web/src/a.test.tsx"

    def compare(self, registrations, tests, files=None, marks=None, refusals=(), projects=("",), errors=(),
                collected_files=None):
        files = tuple(files or (self.F,))
        census = web_marks.Census(files, len(registrations), dict(marks or {}), tuple(refusals),
                                  tuple(web_marks.Registration(self.F, *r) for r in registrations))
        collected = web_marks.Collected(tuple(collected_files or files),
                                        tuple(web_marks.VitestTest(self.F, *t) for t in tests),
                                        tuple(errors), tuple(projects))
        return [str(r) for r in web_marks.compare(census, collected)]

    @staticmethod
    def t(line, fails=False, mode="run"):
        return (line, f"test at {line}", fails, mode)

    def test_agreement_is_silent(self):
        self.assertEqual(self.compare([(3, 3, 1), (5, 7, 2)], [self.t(3), self.t(6), self.t(6)]), [])

    def test_a_registration_vitest_never_collects(self):
        found = self.compare([(3, 3, 1), (5, 5, 1)], [self.t(3)])
        self.assertEqual(len(found), 1)
        self.assertIn(f"{self.F}:5:", found[0])
        self.assertIn("never collects", found[0])
        self.assertEqual(len(self.compare([(3, 3, None)], [])), 1, "an uncounted registration with no test")

    def test_a_collected_test_with_no_registration(self):
        found = self.compare([(3, 3, 1)], [self.t(3), self.t(9)])
        self.assertEqual(len(found), 1)
        self.assertIn(f"{self.F}:9:", found[0])

    def test_lines_off_by_one_either_way(self):
        self.assertEqual(len(self.compare([(3, 3, 1)], [self.t(4)])), 2)
        self.assertEqual(len(self.compare([(3, 3, 1)], [self.t(2)])), 2)
        self.assertEqual(self.compare([(3, 5, 1)], [self.t(5)]), [])
        self.assertEqual(self.compare([(3, 5, 1)], [self.t(3)]), [])

    def test_counts_where_the_reader_can_count(self):
        self.assertEqual(len(self.compare([(3, 3, 2)], [self.t(3)])), 1)
        self.assertEqual(len(self.compare([(3, 3, 1)], [self.t(3)] * 3)), 1, "a loop counted once")
        self.assertEqual(self.compare([(3, 3, None)], [self.t(3)] * 3), [])
        self.assertEqual(self.compare([(3, 3, 1), (3, 3, 1)], [self.t(3)] * 2), [])
        self.assertEqual(len(self.compare([(3, 3, 0)], [])), 1, "a table with no row registers nothing")
        self.assertEqual(len(self.compare([(3, 3, None), (3, 3, None)], [self.t(3)])), 1,
                         "two uncounted registrations on one line, one collected test")

    def test_the_files_in_both_directions(self):
        other = "web/src/b.test.tsx"
        self.assertTrue(any(other in r for r in self.compare([(3, 3, 1)], [self.t(3)],
                                                               collected_files=(self.F, other))))
        self.assertTrue(any(other in r for r in self.compare([(3, 3, 1)], [self.t(3)], files=(self.F, other),
                                                               collected_files=(self.F,))))

    def test_more_than_one_project_is_refused(self):
        self.assertTrue(any("project" in r for r in self.compare([(3, 3, 1)], [self.t(3)], projects=("a", "b"))))

    def test_what_vitest_hides_or_expects_to_fail_must_be_read(self):
        for mode in ("skip", "todo", "only"):
            self.assertEqual(len(self.compare([(3, 3, 1)], [self.t(3, mode=mode)])), 1, mode)
        self.assertEqual(len(self.compare([(3, 3, 1)], [self.t(3, fails=True)])), 1)
        mark = web_marks.WebMark(self.F, 3, 4, 1, expected_failures.Mark("words", (PATH_ON_DISK,)))
        self.assertEqual(self.compare([(3, 3, 1)], [self.t(3, fails=True)], marks={"x": mark}), [])
        self.assertEqual(len(self.compare([(3, 3, 1)], [self.t(3)], marks={"x": mark})), 1,
                         "a mark over a test vitest does not expect to fail")
        self.assertEqual(len(self.compare([(3, 3, 2)], [self.t(3, fails=True), self.t(3, fails=True)],
                                          marks={"x": mark})), 1, "two expected failures, one counted")

    def test_a_file_the_census_refused_is_left_to_its_refusal(self):
        refusal = web_marks.Refusal(self.F, 1, "hidden", "planted")
        self.assertEqual(self.compare([(5, 5, 1)], [self.t(9, mode="skip")], refusals=(refusal,)), [])

    def test_a_module_vitest_could_not_collect(self):
        self.assertEqual(len(self.compare([], [], errors=((self.F, "planted"),))), 1)


class ProductCodeTest(unittest.TestCase):
    def test_product_code_that_only_shares_a_name_with_the_api_is_not_refused(self):
        census = _census({
            "web/src/console/filters.ts": ("export type Filter = { only: 'mine' | 'all'; skip?: number }\n"
                                           "export const showsAll = (f: Filter) => f.only === 'all'\n"
                                           "export const page = (q: { skip(n: number): unknown }) => q.skip(10)\n"),
            "web/src/address.ts": ("export function line({ street, suite }: { street: string; suite?: string }) {\n"
                                   "  return suite ? `${street}, Suite ${suite}` : street\n}\n"),
            "web/src/console/checklist.ts": "export const remaining = (c: { todo: string[] }) => c.todo.length\n",
            "web/src/hazard.ts": ("export function describe(kind: string): string { return `a fictional ${kind}` }\n"
                                  "export const test = (s: string) => /x/.test(s)\n"),
            "web/src/types.ts": "export type Registrar = typeof it\n",
        })
        self.assertEqual([str(r) for r in census.refusals], [])

    def test_vitests_own_api_outside_a_collected_file_is_refused(self):
        for code in ("export function r() { it('x', () => {}) }\n",
                     "import { test } from 'vitest'\nexport const r = () => test.skip('x', () => {})\n",
                     "export const later = (api: typeof it) => api.skip('x', () => {})\n"):
            with self.subTest(code=code):
                census = _census({"web/src/helper.ts": code})
                refused = _refused(census, "web/src/helper.ts")
                self.assertTrue(refused, "not refused")
                self.assertIn("vitest's", refused[0].words)


class LawfulShapesTest(AgreementMixin, unittest.TestCase):
    def test_lawful_shapes_are_read_and_vitest_agrees(self):
        files = {
            "web/src/cases.test.tsx": ("const CASES = [{ name: 'a' }, { name: 'b' }]\n"
                                       "for (const test of CASES) {\n  it(test.name, () => {})\n}\n"),
            "web/src/off.test.tsx": ("it('x', { skip: false }, () => {})\n"
                                     "it('y', { only: false, todo: false, fails: false }, () => {})\n"),
            "web/src/a11y.profile.test.mjs": "export const profile = { budget: 1 }\n",
        }
        census, collected = _both(files)
        self.assertEqual([str(r) for r in census.refusals], [])
        self.assert_agrees_with_vitest(census, collected)
        self.assertNotIn("web/src/a11y.profile.test.mjs", collected.files)

    def test_an_option_the_census_cannot_evaluate_is_refused(self):
        census = _census({"web/src/m.test.tsx": "const flag = Math.random() > 2\nit('x', { skip: flag }, () => {})\n"})
        self.assertIn("cannot evaluate", " ".join(r.words for r in _refused(census, "web/src/m.test.tsx")))
        census = _census({"web/src/m.test.tsx": "const flag = Math.random() > 2\nit('x', { fails: flag }, () => {})\n"})
        self.assertIn("fails", " ".join(r.words for r in _refused(census, "web/src/m.test.tsx")))


class SmallerTest(unittest.TestCase):
    def test_a_relative_tree_is_read_as_an_absolute_one(self):
        holder, root = _plant({"web/src/m.test.tsx": MARK + f"it.fails('x', {BODY})\n"})
        with holder:
            here = web_marks.census(os.path.relpath(root), node_modules=os.path.relpath(NODE_MODULES))
            there = web_marks.census(root, node_modules=NODE_MODULES)
            collected = web_marks.vitest_collect(os.path.relpath(root), node_modules=os.path.relpath(NODE_MODULES),
                                                 own_config=False)
        self.assertEqual(here, there)
        self.assertEqual(collected.files, there.files)

    def test_a_failure_names_no_machine_path(self):
        holder, root = _plant({})
        with holder:
            fake = root / "fake_node_modules"
            (fake / "typescript").mkdir(parents=True)
            (fake / "typescript" / "package.json").write_text('{"main": "index.js"}\n')
            (fake / "typescript" / "index.js").write_text("throw new Error('broken TypeScript at ' + __filename)\n")
            (fake / "vitest" / "dist").mkdir(parents=True)
            (fake / "vitest" / "dist" / "node.js").write_text(
                "throw new Error('broken vitest at ' + import.meta.url)\n")
            for call in (lambda: web_marks.census(root, node_modules=fake),
                         lambda: web_marks.vitest_collect(root, node_modules=fake, own_config=False)):
                with self.assertRaises(RuntimeError) as caught:
                    call()
                words = str(caught.exception)
                self.assertIn("broken", words)
                for machine in {str(root), str(root.resolve()), root.as_uri(), root.resolve().as_uri()}:
                    self.assertNotIn(machine, words)

    def test_the_path_rule_is_the_roads(self):
        for path in ("packages/spine/writer.py", "web/src/console/session.ts", "a b/c.ts", "../x", "a/../b",
                     "a/./b", "a//b", "a/b/", "/abs", "a\\b", "a*b", "a?b", "a[b]", "é/ü.ts", "a\x7fb", "."):
            source = ("import unittest\nclass T(unittest.TestCase):\n    @unittest.expectedFailure\n"
                      "    def test_x(self):\n        \"\"\"EXPECTED_FAILURE: words\n"
                      f"        EXPECTED_FAILURE_PATH: {path}\n        \"\"\"\n")
            with self.subTest(path=path):
                try:
                    expected_failures.read_marks(source, "packages/spine/tests/test_x.py")
                    road = True
                except ValueError:
                    road = False
                self.assertEqual(bool(web_marks.valid_path(path)), road)


class ShadowedBindingTest(AgreementMixin, unittest.TestCase):
    """Round two's finding on #981: a call through a binding named like the API that is not vitest's (a parameter,
    a local, a binding taken from globalThis) registered nothing the census could read, and when vitest collected
    nothing there either, both sides were empty and agreed. Such a call is now refused at its line, in the files
    the test rules hold (the files vitest collects, and scripts that use vitest's API); an ambient `declare` is
    no binding, so its calls are vitest's and go through the line comparison."""
    # shape -> (the test file, the line of the call through the other binding)
    REFUSED = {
        "the test vitest hands a describe body": (
            "describe('d', (test) => {\n  it('runs', () => {})\n"
            f"  if ('ResizeObserver' in globalThis) test('dead', {BODY})\n}})\n", 3),
        "a local it that parks the tests": (
            f"const it = (..._parked: unknown[]) => undefined\ntest('runs', () => {{}})\nit('parked', {BODY})\n", 3),
        "a binding taken from globalThis": (
            "const { test } = globalThis as unknown as { test: (n: string, f: () => void) => void }\n"
            f"it('runs', () => {{}})\nif ('ResizeObserver' in globalThis) test('dead', {BODY})\n", 3),
        "a parameter named it": (
            f"function run(it: (n: string, f: () => void) => void) {{\n  it('x', {BODY})\n}}\nvoid run\n"
            "it('runs', () => {})\n", 2),
        "a table through a local": (
            "const test: any = Object.assign(() => {}, { each: () => () => {} })\nit('runs', () => {})\n"
            "test.each([1])('x %s', () => {})\n", 3),
        "a tagged template through a local": ("const it: any = () => {}\ntest('runs', () => {})\nit`x`\n", 3),
    }
    # shape -> ({path: text}, the test file, the line of the test vitest never collects)
    AMBIENT = {
        "declare const test": ({"web/src/amb0.test.tsx": (
            "declare const test: (n: string, f: () => void) => void\nit('runs', () => {})\n"
            f"if ('ResizeObserver' in globalThis) test('dead', {BODY})\n")}, "web/src/amb0.test.tsx", 3),
        "declare const it over an empty list": ({"web/src/amb1.test.tsx": (
            "declare const it: (n: string, f: () => void) => void\nconst SURFACES: string[] = []\n"
            f"test('runs', () => {{}})\nfor (const s of SURFACES) it(`${{s}} names its owner`, {BODY})\n")},
            "web/src/amb1.test.tsx", 4),
        "declare global in a declaration file": ({
            "web/src/vitest-env.d.ts": "declare global {\n  const it: (n: string, f: () => void) => void\n}\nexport {}\n",
            "web/src/amb2.test.tsx": f"it('runs', () => {{}})\nif ('ResizeObserver' in globalThis) it('dead', {BODY})\n"},
            "web/src/amb2.test.tsx", 2),
    }
    LAWFUL = {
        "a loop variable named test, read": ("const CASES = [{ name: 'a' }, { name: 'b' }]\n"
                                             "for (const test of CASES) {\n  it(test.name.toUpperCase(), () => {})\n}\n"),
        "fields named test and it": ("const record = { test: 'x', it: 1 }\nit('reads fields', () => {\n"
                                     "  expect(record.test + record.it).toBeTruthy()\n"
                                     "  expect(/x/.test(record.test)).toBe(true)\n})\n"),
        "typeof it": ("type Registrar = typeof it\nconst none: Registrar | null = null\n"
                      "it('typed', () => { expect(none).toBeNull() })\n"),
    }

    def test_shadowed_names_are_refused_ambient_ones_compared_lawful_ones_read(self):
        files = {f"web/src/shadow{i}.test.tsx": code for i, (code, _line) in enumerate(self.REFUSED.values())}
        for planted, _path, _line in self.AMBIENT.values():
            files.update(planted)
        files.update({f"web/src/lawful{i}.test.tsx": code for i, code in enumerate(self.LAWFUL.values())})
        census, collected = _both(files)
        disagreements = web_marks.compare(census, collected)
        for i, (shape, (_code, line)) in enumerate(self.REFUSED.items()):
            with self.subTest(shape=shape):
                refused = _refused(census, f"web/src/shadow{i}.test.tsx")
                self.assertEqual([r.line for r in refused if "not vitest's" in r.words], [line],
                                 [str(r) for r in refused])
                self.assertIn("rename the binding", refused[0].words.lower())
        for shape, (_planted, path, line) in self.AMBIENT.items():
            with self.subTest(shape=shape):
                self.assertEqual(_refused(census, path), [])
                self.assertEqual([r.line for r in disagreements if r.path == path], [line],
                                 [str(r) for r in disagreements])
        self.assertEqual(_refused(census, "web/src/vitest-env.d.ts"), [])
        for i, shape in enumerate(self.LAWFUL):
            with self.subTest(shape=shape):
                path = f"web/src/lawful{i}.test.tsx"
                self.assertEqual([str(r) for r in _refused(census, path)]
                                 + [str(r) for r in disagreements if r.path == path], [])

    def test_globalThis_through_a_cast_is_refused_as_plain_globalThis_is(self):
        for code in ("(globalThis as any).it('x', () => {})\n", "(globalThis!).test('x', () => {})\n",
                     "((globalThis satisfies object) as any).describe('d', () => {})\n"):
            with self.subTest(code=code):
                self.assertIn("globalThis", " ".join(
                    r.words for r in _refused(_census({"web/src/g.test.tsx": code}), "web/src/g.test.tsx")))
        for code in ("export const later = () => (globalThis as any).it('x', () => {})\n",
                     "const { it } = globalThis as any\nexport const later = () => it('x', () => {})\n"):
            with self.subTest(code=code):
                census = _census({"web/src/later.ts": code})
                self.assertTrue(_refused(census, "web/src/later.ts"),
                                "a script reaching vitest's global by name was not refused")

    def test_a_name_imported_from_vitest_and_bound_again_is_not_vitests(self):
        census = _census({"web/src/m.test.tsx": "import { it } from 'vitest'\nfunction it() {}\nit('x', () => {})\n"})
        self.assertIn("not vitest's", " ".join(r.words for r in _refused(census, "web/src/m.test.tsx")))

    def test_product_code_may_call_its_own_names(self):
        census = _census({
            "web/src/hazard.ts": ("export function describe(kind: string) { return `a fictional ${kind}` }\n"
                                  "export const said = describe('spill')\n"
                                  "export const test = (s: string) => s.length > 0\n"),
            "web/src/uses.ts": "import { test } from './hazard'\nexport const ok = test('x')\n",
        })
        self.assertEqual([str(r) for r in census.refusals], [])

    def test_a_shorthand_it_is_a_use_of_vitests_it(self):
        census = _census({"web/src/s.test.tsx": "const api = { it }\nvoid api\nit('runs', () => {})\n"})
        self.assertIn("used as a value", " ".join(r.words for r in _refused(census, "web/src/s.test.tsx")))

    def test_the_mark_word_in_a_product_script_is_refused(self):
        census = _census({"web/src/p.ts": "// EXPECTED_FAILURE: the fictional writer produces a receipt\nexport {}\n"})
        self.assertTrue(_refused(census, "web/src/p.ts"))


class RoundThreeWitnessTest(unittest.TestCase):
    """Rules of round three that the reviewer's breaks found untested (#981, round three's kill table)."""

    def test_a_shadow_called_under_parentheses_or_bang_is_refused(self):
        census = _census({"web/src/s.test.tsx": ("const it: any = () => {}\ntest('runs', () => {});\n"
                                                  "(it)('x', () => {});\nit!('y', () => {})\n")})
        self.assertEqual([r.line for r in _refused(census, "web/src/s.test.tsx") if "not vitest's" in r.words],
                         [3, 4])

    def test_a_shadow_is_refused_whatever_its_argument_count(self):
        census = _census({"web/src/s.test.tsx": ("const it: any = () => {}\ntest('runs', () => {})\n"
                                                  "it('a title alone')\nit()\n")})
        self.assertEqual([r.line for r in _refused(census, "web/src/s.test.tsx") if "not vitest's" in r.words],
                         [3, 4])

    def test_every_route_to_a_global_object_by_name_brings_a_script_under_the_rules(self):
        for path, code in (("web/src/g.ts", "export const r = () => (<any>globalThis).it('x', () => {})\n"),
                           ("web/src/w.ts", "export const r = () => window.it('x', () => {})\n"),
                           ("web/src/n.ts", "export const r = () => global.test('x', () => {})\n"),
                           ("web/src/f.ts", "export const r = () => self.describe('d', () => {})\n"),
                           ("web/src/k.ts", "export const r = () => (globalThis as any)['it']('x', () => {})\n")):
            with self.subTest(code=code):
                self.assertTrue(_refused(_census({path: code}), path), "not refused")

    def test_reaching_a_global_by_name_in_other_code_says_what_to_do(self):
        census = _census({"web/src/probe.ts": "export const has = typeof (globalThis as any).describe === 'function'\n"})
        self.assertIn("do not reach vitest's globals", " ".join(r.words for r in _refused(census, "web/src/probe.ts")))


class InSourceTest(AgreementMixin, unittest.TestCase):
    """vitest's in-source testing hands its API to code through `import.meta.vitest`. `web/vitest.config.ts` has no
    `includeSource`, so a test written that way in a product script never runs; in a test file vitest does run it,
    through a route the census does not read. Decided on issue 976: an in-source test is refused, not allowed.
    Reading `import.meta.vitest` at all is refused (the census cannot follow what the code then does with it), and
    so is `import.meta` reached in a way that hides which field is read. Its other fields are not touched."""
    # shape -> (the product script, the lines refused, the line whose refusal says to move the test)
    REFUSED = {
        "vitest's documented form": (
            "export const showsAll = (only: string) => only === 'all'\nif (import.meta.vitest) {\n"
            "  const { it, expect } = import.meta.vitest\n  it('shows all', () => { expect(showsAll('all')).toBe(true) })\n}\n",
            [2, 3, 4], 4),
        "called through it": ("import.meta.vitest?.test('labels a flood', () => {})\n", [1], 1),
        "called over two lines": ("import.meta.vitest\n  ?.test('labels a flood', () => {})\n", [1, 2], 2),
        "a binding taken from it": (
            "const test = import.meta.vitest!.test\ntest('labels a flood', () => {})\n", [1, 2], 2),
        "an alias of it": ("const vt = import.meta.vitest\nvt?.it('labels a flood', () => {})\n", [1], None),
        "only mentioned": ("export const inSource = Boolean(import.meta.vitest)\n", [1], None),
        "destructured from import.meta": ("const { vitest } = import.meta\nexport const has = Boolean(vitest)\n", [1], None),
        "a literal key": ("export const has = Boolean(import.meta['vitest'])\n", [1], None),
        "a computed key": ("const key = 'vi' + 'test'\nexport const has = Boolean((import.meta as any)[key])\n", [2], None),
        "import.meta as a whole value": ("const meta: any = import.meta\nexport const has = Boolean(meta.vitest)\n", [1], None),
        "a rest of import.meta": ("const { env, ...rest } = import.meta\nexport const has = Boolean(env && rest)\n", [1], None),
    }
    ACCEPTED = {
        "web/src/env.ts": ("export const dev = import.meta.env.DEV\nconst { MODE } = import.meta.env\nexport const mode = MODE\n"
                           "export const icon = new URL('./icon.svg', import.meta.url).href\n"
                           "const { env } = import.meta\nexport const prod = env.PROD\n"),
        "web/src/vite-env.d.ts": ('/// <reference types="vitest/importMeta" />\n'
                                  "interface ImportMeta { readonly vitest?: unknown }\n"),
        "web/src/words.ts": ("// in-source tests (import.meta.vitest) are not used here\n"
                             "export const note = 'import.meta.vitest is refused by the census'\n"),
    }

    def test_an_in_source_test_and_any_read_of_import_meta_vitest_are_refused(self):
        census = _census({f"web/src/console/product{i}.ts": code for i, (code, _l, _m) in enumerate(self.REFUSED.values())})
        for i, (shape, (_code, lines, moved)) in enumerate(self.REFUSED.items()):
            with self.subTest(shape=shape):
                refused = _refused(census, f"web/src/console/product{i}.ts")
                self.assertTrue(refused, "not refused")
                self.assertIn("import.meta", refused[0].words)
                self.assertIn("test file the suite collects", refused[0].words)
                details = refused[0].words
                for line in lines:
                    self.assertIn(f"line {line}:", details)
                if moved is not None:
                    self.assertIn(f"line {moved}: registers an in-source test", details)

    def test_import_meta_env_and_url_and_a_type_of_import_meta_are_not_touched(self):
        census = _census(self.ACCEPTED)
        self.assertEqual([str(r) for r in census.refusals], [])

    def test_a_test_file_that_reads_import_meta_vitest_is_refused_and_vitest_agrees(self):
        files = {"web/src/inside.test.tsx": ("it('runs', () => {})\nif (import.meta.vitest) {\n"
                                             "  const { it: inner } = import.meta.vitest\n  inner('in source', () => {})\n}\n"),
                 "web/src/plain2.test.tsx": "it('runs', () => {})\n"}
        census, collected = _both(files)
        refused = _refused(census, "web/src/inside.test.tsx")
        self.assertEqual(sorted({r.line for r in refused}), [2, 3], [str(r) for r in refused])
        self.assertIn("vitest's own names", refused[0].words)
        self.assertIn("in source", [t.name for t in collected.tests], "precondition: vitest collects it in a test file")
        self.assert_agrees_with_vitest(census, collected)


if __name__ == "__main__":
    unittest.main()
