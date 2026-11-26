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

Ways it can fail, each witnessed below by a planted shape in a temporary tree, never the real one:
- a skip, a todo or an `.only` in any form vitest 4.1.12 accepts (the chain, `skipIf`/`runIf`, an options
  object, a test with no function, a runtime `context.skip`);
- a mark with no condition, no path, a path that is not a repository-relative file (another letter case, a
  folder, a link, a file that is not there);
- the lines above a test that is not marked (a cured test that kept them), above a `describe`, or in a block
  comment or after code on the same line;
- mark-shaped text in a string, a template or JSX text taken for a mark, and a real mark missed behind one;
- `it.fails` reached through an alias, a wrapper, a loop, an import under another name, `globalThis`;
- a mark in a file vitest does not run (a `.ts` file, a `.spec` file, a test outside `web/src`);
- the previous test's lines taken for this one's; a link among the test files followed; a file TypeScript
  cannot parse read as empty; a census that passes because it found no test file;
- the reader and vitest disagreeing: every planted shape is also collected by vitest itself, and whatever
  vitest collects as expected to fail, skipped, todo or only must be a mark the census read or stand in a file
  the census refused. The real tree gets the same comparison.

What this cannot see: a test vitest skips at run time by a means this reader refuses only by name (a skip
through a variable that holds the context's `skip`, say); see `web_marks.py` for the full list.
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
        """Nothing vitest marks or hides is unseen: each such test is inside a mark the census read, or in a file
        the census refused. And each mark the census read holds a test vitest expects to fail, and nothing else."""
        refused_files = {r.path for r in census.refusals}
        unseen, empty = [], []
        for test in collected.tests:
            if test.fails or test.mode != "run":
                inside = [m for m in census.marks.values()
                          if m.file == test.file and m.first_line <= test.line <= m.last_line]
                if test.file in refused_files:
                    continue
                if not (test.fails and test.mode == "run" and inside):
                    unseen.append(f"{test.file}:{test.line}: {test.name} (fails={test.fails}, mode={test.mode})")
        for test_id, mark in census.marks.items():
            within = [t for t in collected.tests
                      if t.file == mark.file and mark.first_line <= t.line <= mark.last_line]
            if not within or not all(t.fails for t in within):
                empty.append(f"{test_id}: vitest collects {[(t.name, t.fails) for t in within]}")
        self.assertEqual(unseen, [], "vitest marks or hides a test the census did not read")
        self.assertEqual(empty, [], "the census read a mark vitest does not collect as an expected failure")
        self.assertEqual(collected.files, census.files,
                         "vitest and the census do not read the same test files")


class RealTreeTest(AgreementMixin, unittest.TestCase):
    def test_the_web_tests_hide_nothing_and_every_mark_is_whole(self):
        census = web_marks.census(REPO)
        self.assertEqual([str(r) for r in census.refusals], [],
                         "a web test is skipped, todo or .only, or a web mark is malformed")
        self.assertGreater(len(census.files), 10, "the census found almost no web test file")
        self.assertGreater(census.tests, 300, "the census stopped finding the web suite's tests")

    def test_vitest_collects_exactly_what_the_census_reads(self):
        census = web_marks.census(REPO)
        collected = web_marks.vitest_collect(REPO)
        self.assertGreater(len(collected.tests), 300, "vitest collected almost nothing")
        self.assertEqual(collected.errors, (), "vitest could not collect a web test file")
        self.assert_agrees_with_vitest(census, collected)
        self.assertEqual(len([t for t in collected.tests if t.fails]),
                         sum(m.cases for m in census.marks.values()),
                         "vitest's count of expected failures is not the census's")

    def test_the_marks_have_the_roads_shape(self):
        marks = web_marks.read_tree(REPO)
        census = web_marks.census(REPO)
        self.assertEqual(set(marks), set(census.marks))
        for test_id, mark in marks.items():
            self.assertIsInstance(mark, expected_failures.Mark)
            self.assertTrue(test_id.startswith("web/src/") and " > " in test_id, test_id)
            self.assertEqual(mark, census.marks[test_id].mark)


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
                if kind == "hidden":
                    self.assertEqual({r.kind for r in refused}, {"hidden"}, [str(r) for r in refused])
                    self.assertEqual(web_marks.read_marks(code + "\n", "web/src/m.test.tsx"), {})
        self.assertEqual(_refused(census, "web/src/plain.test.tsx"), [])
        self.assert_agrees_with_vitest(census, collected)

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
        "each table": f"it.fails.each`\n  a | b\n  ${{1}} | ${{2}}\n`('x $a', {BODY})",
        "split": f"it\n  .fails(\n    'x',\n    {BODY},\n  )",
        "timeout": f"it.fails('x', {BODY}, 5000)",
        "options": f"it.fails('x', {{ timeout: 5000 }}, {BODY})",
    }

    def test_every_form_of_an_expected_failure_is_read_with_its_lines(self):
        files = {f"web/src/mark{i}.test.tsx": MARK + code + "\n" for i, code in enumerate(self.FORMS.values())}
        files["web/src/nested.test.tsx"] = (
            "describe('outer', () => {\n  describe.each([1])('inner %s', () => {\n"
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


class WhereTheTestsAreTest(unittest.TestCase):
    def test_a_mark_or_test_where_vitest_does_not_look_is_refused(self):
        for path in ("web/src/m.test.ts", "web/src/m.spec.tsx", "web/tests/m.test.tsx", "web/m.test.tsx",
                     "web/src/helper.ts", "web/src/console/helper.tsx"):
            with self.subTest(path=path):
                census = _census({path: MARK + f"it.fails('x', {BODY})\n"})
                self.assertTrue(_refused(census, path), "not refused")

    def test_a_helper_that_registers_or_skips_a_test_is_refused(self):
        for code in ("export function skipIt(context: any) { context.skip() }\n",
                     f"export function register() {{ it.fails('x', {BODY}) }}\n",
                     "export const later = () => test.skipIf(true)('x', () => {})\n",
                     "export const cast = <T,>(x: unknown) => <T>x\nexport function r() { it('x', () => {}) }\n"):
            with self.subTest(code=code):
                census = _census({"web/src/helper.ts": code})
                self.assertTrue(_refused(census, "web/src/helper.ts"), "not refused")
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
        self.assertTrue(web_marks.is_test_source("web/src/console/ConsoleSeat.test.tsx"))
        for path in ("web/src/x.test.ts", "web/x.test.tsx", "web/src/x.tsx", "packages/spine/tests/test_x.py"):
            self.assertFalse(web_marks.is_test_source(path), path)


if __name__ == "__main__":
    unittest.main()
