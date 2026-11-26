'''Read the web suite's expected-failure marks and skips, as `road/expected_failures.py` reads the Python ones.

A web mark is vitest's `it.fails` (or `test.fails`) in a file vitest runs (`web/vitest.config.ts` collects
`src/**/*.test.tsx`), with its condition and one or more exact repository-relative paths in `//` lines directly
above it, before any code:

    // EXPECTED_FAILURE: an act whose answer is lost is not offered again
    // EXPECTED_FAILURE_PATH: web/src/console/session.ts
    it.fails('an act whose answer was lost is not offered again', async () => { ... })

Ordinary comment lines may stand above or between them. A test may expect to fail; no web test may be skipped,
left to do, or run alone (`.only`), as `test_suite_integrity.py` refuses a skipped Python test.

`read_marks(source, path)` answers as `road/expected_failures.read_marks` does: {test ID: Mark(condition, paths)}
with the road's own `Mark`, and ValueError for a malformed mark. The test ID is the file, then each enclosing
`describe` title, then the test's title, joined by " > " as vitest joins them (titles as written: an `.each`
title keeps its `%s`). `read_tree(tree)` gives every web mark of a tree. `census(tree)` gives what the guard
needs: the marks with their lines, and every refusal.

THE READER IS TYPESCRIPT'S OWN PARSER, the one `web/` installs (`web/node_modules/typescript`), run by `node`.
So a comment, a string, a template, a regular expression and JSX text are told apart as the compiler tells them
apart, a call split over lines is one call, and a file TypeScript cannot parse is refused, never read as empty.
Without `node` or that TypeScript the reader raises RuntimeError; it never answers "no marks".

The forms it knows are vitest 4.1.12's (`web/node_modules/@vitest/runner/dist/tasks.d-*.d.ts`:
`ChainableTestContextMap` = concurrent, sequential, only, skip, todo, fails; `ChainableSuiteContextMap` =
concurrent, sequential, only, skip, todo, shuffle; `each` and `for` on both; `ExtendedAPI` and `SuiteAPI` add
`skipIf` and `runIf`; `TestOptions` carries skip, only, todo, fails and tags; `parseArguments` and
`createSuiteCollector` in `dist/chunk-artifact.js` make a test or suite with no function a todo, and a suite's
options reach its tests; `TestContext.skip` skips at run time). vitest 4.1.12 has no `xit`, `xtest`,
`xdescribe`, `fit` or `fdescribe` (`globalApis` in `vitest/dist/chunks/constants.*.js`; not exported): a file
calling one fails to collect.

What it refuses rather than guesses (each is a refusal in `census`, so the guard fails on it):
- any reference to `it`, `test`, `describe` or `suite` that is not a direct call (an alias, an argument, a
  value), a modifier it does not know (`it.extend`, `it.describe`), `globalThis.it`, `it['fails']`, an import of
  them under another name, a namespace or default import of vitest, any import of `vitest/suite` or
  `@vitest/runner` (they export the task collectors), and a local binding that takes one of their names;
- `.skip`, `.todo`, `.only`, `.fails`, `.skipIf`, `.runIf` on anything that is not one of those four (the test
  context's `skip`, an alias), and a destructured `skip`;
- an expected failure written as an option (`{ fails: true }`), options it cannot read (a variable, a spread,
  `tags`, which the configuration can turn into skips);
- a marked test that is not its own statement at the top of the file or directly in a `describe` body (a
  wrapper function or a loop registers it a number of times no reader of the source can know), and a mark over
  an `.each` or `.for` table it cannot count;
- mark lines above anything that is not a marked test, mark words in a block comment or after code on a line,
  and a line that begins `EXPECTED_FAILURE` in any other shape.

Every other script under `web/` (outside `node_modules`, `.cache`, `dist`) is read by the same parser, and any use
of the test API there is refused: a helper a test imports runs its registrations and skips where no mark line can
stand above them.

What it cannot see, said so nobody reads it as more: a skip at run time through a name it does not know (the
test context's `skip` reached by a computed key held in a variable, say); the configuration's own filters,
which `vitest_collect` and the guard's comparison with vitest catch in the real tree. The comparison is by
vitest's own collection (`Vitest.collect`), so it sees what vitest decides when it gathers the tests, and
nothing a test does once it runs.
'''
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
from typing import NamedTuple

from road.expected_failures import CONDITION, PATH, Mark, _valid_path

REPO = pathlib.Path(__file__).resolve().parents[3]
TESTS = "web/src"
#: What `web/vitest.config.ts` collects (`include: ['src/**/*.test.tsx']`), relative to `web/`. The guard compares
#: the census's files with vitest's own list, so a change to the configuration that this misses fails there.
SUFFIX = ".test.tsx"
SCRIPT_SUFFIXES = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
TEST_LIKE = (".test.", ".spec.")
NOT_OURS = frozenset({"node_modules", ".cache", "dist", ".git"})
WORD = "EXPECTED_FAILURE"
TIMEOUT = 300


class Refusal(NamedTuple):
    path: str
    line: int
    kind: str  # "hidden", "mark", "unreadable" or "place"
    words: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.words}"


class WebMark(NamedTuple):
    file: str
    first_line: int
    last_line: int
    cases: int  # how many tests vitest collects from it (an `.each` table's rows)
    mark: Mark


class Census(NamedTuple):
    files: tuple  # the test files read, repository-relative, sorted
    tests: int  # the test registrations found (an `.each` counts once)
    marks: dict  # test ID -> WebMark
    refusals: tuple  # Refusal


class Collected(NamedTuple):
    files: tuple
    tests: tuple  # VitestTest
    errors: tuple  # (file, message): a module vitest could not collect


class VitestTest(NamedTuple):
    file: str
    line: int
    name: str
    fails: bool
    mode: str


def is_test_source(path):
    return re.fullmatch(re.escape(TESTS) + r"/(?:[^/]+/)*[^/]+" + re.escape(SUFFIX), path) is not None


def read_marks(source, path, node_modules=None):
    """Return test ID -> Mark for one web test source. Raise ValueError for a malformed or unreadable mark."""
    facts = _facts({path: source}, node_modules or REPO / "web" / "node_modules")[path]
    marks, refusals, _tests = _judge(path, facts)
    bad = [r for r in refusals if r.kind != "hidden"]
    if bad:
        raise ValueError("; ".join(str(r) for r in bad))
    return {test_id: web.mark for test_id, web in marks.items()}


def read_tree(tree=REPO, node_modules=None):
    """Every web mark of the tree: test ID -> Mark. Raise ValueError when a mark is malformed or unreadable."""
    found = census(tree, node_modules)
    bad = [r for r in found.refusals if r.kind != "hidden"]
    if bad:
        raise ValueError("; ".join(str(r) for r in bad))
    return {test_id: web.mark for test_id, web in found.marks.items()}


def census(tree=REPO, node_modules=None):
    tree = pathlib.Path(tree)
    node_modules = pathlib.Path(node_modules or tree / "web" / "node_modules")
    refusals, sources, helpers = [], {}, {}
    web = tree / "web"
    for folder, dirs, files in os.walk(web, onerror=lambda e: refusals.append(
            Refusal("web", 0, "place", f"cannot list the web folder: {e.strerror}"))):
        folder = pathlib.Path(folder)
        dirs[:] = sorted(d for d in dirs if d not in NOT_OURS)
        for name in sorted(dirs) + sorted(files):
            path = folder / name
            rel = path.relative_to(tree).as_posix()
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                refusals.append(Refusal(rel, 0, "place", "a link among the web sources: reported, not followed"))
                continue
            if not stat.S_ISREG(mode):
                continue
            if is_test_source(rel):
                sources[rel] = path.read_text(encoding="utf-8")
            elif any(marker in name for marker in TEST_LIKE) and name.endswith(SCRIPT_SUFFIXES):
                refusals.append(Refusal(rel, 0, "place", f"named like a test, but vitest runs only "
                                        f"{TESTS}/**/*{SUFFIX}: its tests and marks would never run"))
            elif name.endswith(SCRIPT_SUFFIXES):
                helpers[rel] = path.read_text(encoding="utf-8", errors="replace")
                if WORD in helpers[rel]:
                    refusals.append(Refusal(rel, 0, "place", f"{WORD} in a file vitest does not run as a test"))
    if not sources:
        refusals.append(Refusal(TESTS, 0, "place", f"no web test file (*{SUFFIX}) under {TESTS}: nothing to check"))
    marks, tests = {}, 0
    every = {**sources, **helpers}
    for path, facts in (_facts(every, node_modules) if every else {}).items():
        file_marks, file_refusals, file_tests = _judge(path, facts)
        if path in helpers:
            # A source that is not a test file may still be imported by one, and what it registers or skips then
            # runs where no mark line can stand above it. None does today; the first that does stops here.
            if file_tests or file_marks or file_refusals:
                refusals.append(Refusal(path, 0, "place", "vitest's test API used outside a test file (a test "
                                        "registered, hidden or skipped from a helper runs where the census cannot "
                                        "attribute it): " + "; ".join(
                                            [r.words for r in file_refusals] or [f"{file_tests} test(s)"])))
            continue
        tests += file_tests
        refusals.extend(file_refusals)
        for test_id, mark in file_marks.items():
            missing = [f"{p}: {why}" for p in mark.mark.paths if (why := _not_a_file(tree, p))]
            if missing:
                refusals.append(Refusal(path, mark.first_line, "mark",
                                        f"{test_id}: {PATH} names {'; '.join(missing)}"))
            else:
                marks[test_id] = mark
    return Census(tuple(sorted(sources)), tests, marks, tuple(sorted(refusals)))


def _not_a_file(tree, rel):
    """Why `rel` is not exactly a regular file of the tree, letter for letter, through no link; or None."""
    here = pathlib.Path(tree)
    for part in rel.split("/"):
        try:
            names = os.listdir(here)
        except OSError:
            return "no file there"
        if part not in names:
            folded = [n for n in names if n.casefold() == part.casefold()]
            return f"no file there (in another letter case: {folded[0]})" if folded else "no file there"
        here = here / part
        if here.is_symlink():
            return "a link, not the file itself"
    return None if here.is_file() else "not a file"


def _judge(path, facts):
    """-> ({test ID: WebMark}, [Refusal], number of tests), from the parser's facts about one file."""
    refusals = [Refusal(path, r["line"], r["kind"], r["words"]) for r in facts["refusals"]]
    refusals += [Refusal(path, h["line"], "hidden", f"`{h['form']}` keeps a web test from running: "
                         "the suite refuses a skipped, todo or .only test, as it refuses a skipped Python test")
                 for h in facts["hidden"]]
    owners = {m["start"]: (m, []) for m in facts["marks"]}
    for line in facts["lines"]:
        if line["owner"] in owners:
            owners[line["owner"]][1].append(line)
        else:
            refusals.append(Refusal(path, line["line"], "mark", "mark lines stand above something that is not an "
                                    "expected failure (a cured test that kept its lines?): remove them, or mark "
                                    "the test it.fails"))
    marks = {}
    for mark, lines in owners.values():
        test_id = " > ".join([path, *mark["titles"]])
        conditions, paths, wrong = [], [], []
        for line in lines:
            text = line["text"]
            if text.startswith(PATH):
                paths.append(text[len(PATH):].strip())
            elif text.startswith(CONDITION):
                conditions.append(text[len(CONDITION):].strip())
            else:
                wrong.append(line)
        for line in wrong:
            refusals.append(Refusal(path, line["line"], "mark", f"a mark line must begin `// {CONDITION}` or "
                                    f"`// {PATH}`: {line['text'][:60]!r}"))
        if len(conditions) != 1 or not conditions[0]:
            refusals.append(Refusal(path, mark["first_line"], "mark",
                                    f"{test_id}: give the mark one nonempty `// {CONDITION}` condition"))
        elif not paths or len(set(paths)) != len(paths) or not all(_valid_path(p) for p in paths):
            refusals.append(Refusal(path, mark["first_line"], "mark", f"{test_id}: give the mark one or more "
                                    f"distinct `// {PATH}` paths relative to the repository"))
        elif mark["cases"] is None:
            refusals.append(Refusal(path, mark["first_line"], "mark", f"{test_id}: an expected failure over a "
                                    "table the census cannot count; write the table inline as an array literal"))
        elif test_id in marks:
            refusals.append(Refusal(path, mark["first_line"], "mark", f"{test_id}: two marks have this name; "
                                    "the second is named twice"))
        elif not wrong:
            marks[test_id] = WebMark(path, mark["first_line"], mark["last_line"], mark["cases"],
                                     Mark(conditions[0], tuple(paths)))
    return marks, refusals, facts["tests"]


def _toolchain(node_modules):
    node = shutil.which("node")
    typescript = pathlib.Path(node_modules) / "typescript"
    if node is None:
        raise RuntimeError("no `node` on PATH: the web marks are read by TypeScript's parser; install the "
                           "shipping Node, as CI's jobs do")
    if not (typescript / "package.json").is_file():
        raise RuntimeError(f"no TypeScript at {typescript}: run `npm ci` in web/ first, as CI's jobs do")
    return node, typescript


def _facts(sources, node_modules):
    node, typescript = _toolchain(node_modules)
    payload = json.dumps({"typescript": os.fspath(typescript),
                          "files": [{"path": p, "source": s} for p, s in sources.items()]})
    run = subprocess.run([node, "-e", _READER], input=payload, capture_output=True, text=True, timeout=TIMEOUT)
    if run.returncode != 0:
        raise RuntimeError(f"the web marks' reader failed: {run.stderr[-2000:]}")
    found = json.loads(run.stdout)["files"]
    if sorted(f["path"] for f in found) != sorted(sources):
        raise RuntimeError("the web marks' reader did not answer for every file it was given")
    return {f["path"]: f for f in found}


def vitest_collect(tree=REPO, node_modules=None, own_config=True):
    """What vitest itself collects from the tree's `web/` folder, without running a test: every test's file,
    line, name, whether it is expected to fail, and its mode (run, skip, todo or only). With `own_config=False`
    the planted trees of the tests are collected with globals, in node, from `src/**/*.test.tsx`."""
    tree = pathlib.Path(tree)
    node_modules = pathlib.Path(node_modules or tree / "web" / "node_modules")
    node, _typescript = _toolchain(node_modules)
    vitest = node_modules / "vitest" / "dist" / "node.js"
    if not vitest.is_file():
        raise RuntimeError(f"no vitest at {vitest}: run `npm ci` in web/ first")
    payload = json.dumps({"vitest": vitest.as_uri(), "root": os.fspath(tree / "web"), "own": own_config})
    run = subprocess.run([node, "--input-type=module", "-e", _COLLECTOR], input=payload, capture_output=True,
                         text=True, timeout=TIMEOUT, cwd=tree / "web")
    # vitest sets a failing exit code when a module fails to collect; the answer is the last line, and the
    # modules' errors are in it. No last line is no answer.
    last = run.stdout.strip().splitlines()[-1:] or [""]
    if not last[0].startswith('{"files"'):
        raise RuntimeError(f"vitest could not collect the web tests: {run.stderr[-2000:]}")
    found = json.loads(last[0])
    web = (tree / "web").resolve()

    def rel(module):
        return "web/" + pathlib.Path(module).resolve().relative_to(web).as_posix()
    return Collected(tuple(sorted(rel(m) for m in found["files"])),
                     tuple(VitestTest(rel(t["file"]), t["line"], t["name"], bool(t["fails"]), t["mode"])
                           for t in found["tests"]),
                     tuple((rel(e["file"]), e["message"]) for e in found["errors"]))


_COLLECTOR = r"""
let input = ''
for await (const chunk of process.stdin) input += chunk
const { vitest, root, own } = JSON.parse(input)
const { createVitest } = await import(vitest)
const options = own
  ? { watch: false, root, includeTaskLocation: true, reporters: [] }
  : { watch: false, root, config: false, include: ['src/**/*.test.tsx'], globals: true, environment: 'node',
      includeTaskLocation: true, reporters: [] }
const v = await createVitest('test', options)
const { testModules } = await v.collect()
const files = [], tests = [], errors = []
for (const m of testModules) {
  files.push(m.moduleId)
  for (const e of m.errors()) errors.push({ file: m.moduleId, message: String(e.message || e) })
  for (const t of m.children.allTests()) {
    tests.push({ file: m.moduleId, line: t.location?.line ?? 0, name: t.fullName,
                 fails: !!t.options.fails, mode: t.options.mode })
  }
}
await v.close()
process.stdout.write('\n' + JSON.stringify({ files, tests, errors }) + '\n')
"""

_READER = r"""
const input = JSON.parse(require('fs').readFileSync(0, 'utf8'))
const ts = require(input.typescript)
const K = ts.SyntaxKind
const ROOTS = new Set(['it', 'test', 'describe', 'suite'])
const SUITES = new Set(['describe', 'suite'])
const NEUTRAL = new Set(['concurrent', 'sequential', 'shuffle'])
const TABLES = new Set(['each', 'for'])
const CONDITIONS = new Set(['skipIf', 'runIf'])
const HIDES = new Set(['skip', 'todo', 'only'])
const MODIFIERS = new Set(['skip', 'todo', 'only', 'fails', 'skipIf', 'runIf'])
const OPTIONS = new Set(['skip', 'todo', 'only', 'fails', 'tags'])
const GLOBALS = new Set(['globalThis', 'window', 'global', 'self'])
const vitestModule = (s) => s === 'vitest' || s.startsWith('vitest/') || s.startsWith('@vitest/')
// The modules that export vitest's task collectors (createTaskCollector, getCurrentSuite, setFn).
const MACHINERY = new Set(['vitest/suite', '@vitest/runner'])

function readFile(path, text) {
  const facts = { path, tests: 0, marks: [], hidden: [], refusals: [], lines: [] }
  const kind = /\.[mc]?ts$/.test(path) ? ts.ScriptKind.TS : /\.[mc]?js$/.test(path) ? ts.ScriptKind.JS
    : /\.jsx$/.test(path) ? ts.ScriptKind.JSX : ts.ScriptKind.TSX
  const sf = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true, kind)
  const lineOf = (pos) => sf.getLineAndCharacterOfPosition(pos).line + 1
  const at = (n) => (typeof n === 'number' ? lineOf(n) : lineOf(n.getStart(sf)))
  const refuse = (n, kind, words) => facts.refusals.push({ line: at(n), kind, words })
  if (!Array.isArray(sf.parseDiagnostics)) refuse(0, 'unreadable', 'this TypeScript reports no parse result')
  for (const d of sf.parseDiagnostics || []) {
    refuse(d.start || 0, 'unreadable', 'TypeScript cannot parse this file: ' + ts.flattenDiagnosticMessageText(d.messageText, ' '))
  }
  const registrations = []  // { call, root, mods, form }
  const suiteCalls = new Set()

  const isFunction = (e) => e && (ts.isArrowFunction(e) || ts.isFunctionExpression(e))
  const isUndefined = (e) => !e || (ts.isIdentifier(e) && e.text === 'undefined') || ts.isVoidExpression(e)
  const leftmost = (e) => {
    for (;;) {
      if (ts.isPropertyAccessExpression(e) || ts.isElementAccessExpression(e) || ts.isCallExpression(e)
          || ts.isParenthesizedExpression(e) || ts.isNonNullExpression(e)) e = e.expression
      else if (ts.isTaggedTemplateExpression(e)) e = e.tag
      else return e
    }
  }
  const isReference = (id) => {
    const p = id.parent
    if (ts.isShorthandPropertyAssignment(p)) return true
    if (ts.isImportSpecifier(p) || ts.isImportClause(p) || ts.isNamespaceImport(p) || ts.isExportSpecifier(p)) return false
    if (ts.isQualifiedName(p) && p.right === id) return false
    if (ts.isJsxAttribute(p) || ts.isLabeledStatement(p) || ts.isBreakOrContinueStatement(p)) return false
    if (p.name === id || p.propertyName === id) {
      if (ts.isVariableDeclaration(p) || ts.isParameter(p) || ts.isFunctionDeclaration(p) || ts.isClassDeclaration(p)
          || (ts.isBindingElement(p) && p.name === id)) {
        refuse(id, 'unreadable', `a local binding named \`${id.text}\` stands where vitest's is`)
      }
      return false
    }
    return true
  }

  function onRoot(id) {
    let node = id
    const mods = []
    let call = null
    for (;;) {
      const p = node.parent
      const last = mods[mods.length - 1]
      if ((ts.isParenthesizedExpression(p) || ts.isNonNullExpression(p)) && p.expression === node) { node = p; continue }
      if (ts.isPropertyAccessExpression(p) && p.expression === node) { mods.push(p.name.text); node = p; continue }
      if (ts.isCallExpression(p) && p.expression === node) {
        if (TABLES.has(last) || CONDITIONS.has(last)) { mods.push('(…)'); node = p; continue }
        call = p
        break
      }
      if (ts.isTaggedTemplateExpression(p) && p.tag === node && TABLES.has(last)) { mods.push('`…`'); node = p; continue }
      break
    }
    const form = id.text + mods.map((m) => (m[0] === '(' || m[0] === '`' ? m : '.' + m)).join('')
    const suite = SUITES.has(id.text)
    let fails = false, table = undefined, ended = false
    const hides = []
    for (let i = 0; i < mods.length; i++) {
      const m = mods[i]
      if (m === '(…)' || m === '`…`') {
        if (TABLES.has(mods[i - 1])) { ended = true; table = node_table(id, i) }
        continue
      }
      if (ended) { refuse(id, 'unreadable', `\`${form}\` is not a form vitest gives: nothing follows a table`); return }
      if ((TABLES.has(m) || CONDITIONS.has(m)) && !(mods[i + 1] === '(…)' || (TABLES.has(m) && mods[i + 1] === '`…`'))) {
        refuse(id, 'unreadable', `\`${form}\` uses \`${m}\` without calling it`); return
      }
      if (m === 'fails' && !suite) fails = true
      else if (m === 'fails') { refuse(id, 'mark', `\`${form}\`: a describe cannot expect to fail; mark the test it.fails`); return }
      else if (HIDES.has(m) || CONDITIONS.has(m)) hides.push(m)
      else if (!NEUTRAL.has(m) && !TABLES.has(m)) {
        refuse(id, 'unreadable', `\`${form}\`: the census does not know \`.${m}\`, so it cannot tell what the test does`); return
      }
    }
    if (call === null) {
      refuse(id, 'unreadable', `\`${form}\` is used as a value (an alias, an argument, a wrapper's input); the census reads a test only where it is called directly`)
      return
    }
    if (hides.length) facts.hidden.push({ line: at(id), form })
    const args = call.arguments
    if (args.length === 0) { refuse(call, 'unreadable', `\`${form}()\` names no test`); return }
    let options = null, fn = args[1]
    if (args[1] && ts.isObjectLiteralExpression(args[1])) { options = args[1]; fn = args[2] }
    else if (args.length >= 3 && !isFunction(args[1]) && !ts.isNumericLiteral(args[2])) {
      refuse(args[1], 'unreadable', `\`${form}\` takes options the census cannot read; write them as an object literal`)
    }
    if (isUndefined(fn)) facts.hidden.push({ line: at(call), form: `${form}(...) with no function (a todo)` })
    if (options) {
      for (const prop of options.properties) {
        const key = prop.name && (ts.isIdentifier(prop.name) || ts.isStringLiteral(prop.name)) ? prop.name.text : null
        if (key === null) refuse(prop, 'unreadable', `\`${form}\` takes options the census cannot read (a spread or a computed key)`)
        else if (key === 'fails') refuse(prop, 'mark', `\`${form}\` expects to fail through an option \`fails\`; write it as it.fails with its mark lines`)
        else if (HIDES.has(key)) facts.hidden.push({ line: at(prop), form: `${form}(..., { ${key} }, ...)` })
        else if (OPTIONS.has(key)) refuse(prop, 'unreadable', `\`${form}\` takes \`${key}\`, which the configuration can turn into a skip`)
      }
    }
    registrations.push({ call, id, suite, fails, table, form })
    if (suite) suiteCalls.add(call)
    else facts.tests += 1
  }

  // The rows of the table that follows mods[i - 1] (each/for), or null when it cannot be counted.
  function node_table(id, i) {
    let node = id
    for (let k = 0; k <= i; k++) node = climbOne(node)
    if (ts.isCallExpression(node)) {
      const a = node.arguments
      if (a.length === 1 && ts.isArrayLiteralExpression(a[0]) && !a[0].elements.some(ts.isSpreadElement)) return a[0].elements.length
      return null
    }
    if (ts.isTaggedTemplateExpression(node) && ts.isTemplateExpression(node.template)) {
      const strings = [node.template.head.text, ...node.template.templateSpans.map((s) => s.literal.text)]
      const header = strings.join('').trim().replace(/ /g, '').split('\n')[0].split('|')
      return Math.floor(node.template.templateSpans.length / header.length)
    }
    return null
  }
  function climbOne(node) {
    let p = node.parent
    while ((ts.isParenthesizedExpression(p) || ts.isNonNullExpression(p)) && p.expression === node) { node = p; p = node.parent }
    return p
  }

  function visit(n) {
    if (ts.isIdentifier(n) && ROOTS.has(n.text)) {
      if (isReference(n)) onRoot(n)
    } else if (ts.isPropertyAccessExpression(n)) {
      const name = n.name.text
      if (MODIFIERS.has(name)) {
        const left = leftmost(n.expression)
        if (!(ts.isIdentifier(left) && ROOTS.has(left.text))) {
          refuse(n.name, 'unreadable', `\`.${name}\` on something that is not vitest's test API (a runtime skip through the test context, or an alias): the census cannot follow it`)
        }
      }
      if (ROOTS.has(name) && ts.isIdentifier(n.expression) && GLOBALS.has(n.expression.text)) {
        refuse(n, 'unreadable', `\`${n.expression.text}.${name}\`: the census reads vitest's API only by its own name`)
      }
    } else if (ts.isElementAccessExpression(n)) {
      const a = n.argumentExpression
      if (a && ts.isStringLiteralLike(a) && (MODIFIERS.has(a.text) || ROOTS.has(a.text))) {
        refuse(n, 'unreadable', `\`['${a.text}']\`: a computed ${a.text} the census cannot follow (a skip?)`)
      }
    } else if (ts.isBindingElement(n)) {
      const name = n.propertyName || n.name
      if (ts.isIdentifier(name) && MODIFIERS.has(name.text)) {
        refuse(n, 'unreadable', `destructures \`${name.text}\` (the test context's skip?): the census cannot follow it`)
      }
    } else if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier) && vitestModule(n.moduleSpecifier.text)) {
      const clause = n.importClause
      const spec = n.moduleSpecifier.text
      if (clause && !clause.isTypeOnly) {
        if (MACHINERY.has(spec)) refuse(n, 'unreadable', `imports from \`${spec}\`, vitest's own machinery, which can register tests the census cannot see`)
        if (clause.name) refuse(n, 'unreadable', `a default import of \`${spec}\``)
        if (clause.namedBindings && ts.isNamespaceImport(clause.namedBindings)) refuse(n, 'unreadable', `a namespace import of \`${spec}\`: the census reads vitest's API only by its own names`)
        if (clause.namedBindings && ts.isNamedImports(clause.namedBindings)) {
          for (const s of clause.namedBindings.elements) {
            const imported = (s.propertyName || s.name).text
            if ((ROOTS.has(imported) || ROOTS.has(s.name.text)) && imported !== s.name.text) {
              refuse(s, 'unreadable', `imports \`${imported}\` as \`${s.name.text}\`: the census reads vitest's API only by its own names`)
            }
          }
        }
      }
    } else if (ts.isImportDeclaration(n) && n.importClause && !n.importClause.isTypeOnly && n.importClause.namedBindings
               && ts.isNamedImports(n.importClause.namedBindings)) {
      for (const s of n.importClause.namedBindings.elements) {
        if (ROOTS.has(s.name.text)) refuse(s, 'unreadable', `imports a \`${s.name.text}\` that is not vitest's`)
      }
    } else if (ts.isCallExpression(n) && (n.expression.kind === K.ImportKeyword || (ts.isIdentifier(n.expression) && n.expression.text === 'require'))
               && n.arguments[0] && ts.isStringLiteralLike(n.arguments[0]) && vitestModule(n.arguments[0].text)) {
      refuse(n, 'unreadable', `loads \`${n.arguments[0].text}\` at run time: the census reads vitest's API only by its own names`)
    }
    ts.forEachChild(n, visit)
  }
  visit(sf)

  const titleOf = (e) => {
    if (!e) return '<no title>'
    if (ts.isStringLiteralLike(e)) return e.text
    if (ts.isParenthesizedExpression(e)) return titleOf(e.expression)
    if (ts.isBinaryExpression(e) && e.operatorToken.kind === K.PlusToken) return titleOf(e.left) + titleOf(e.right)
    return e.getText(sf)
  }
  const inSuiteBody = (block) => {
    const fn = block.parent
    return ts.isBlock(block) && isFunction(fn) && ts.isCallExpression(fn.parent) && suiteCalls.has(fn.parent)
      && fn.parent.arguments.includes(fn)
  }
  for (const r of registrations) {
    if (!r.fails) continue
    const stmt = r.call.parent
    const ownStatement = ts.isExpressionStatement(stmt) && stmt.expression === r.call
    if (!ownStatement || !(ts.isSourceFile(stmt.parent) || inSuiteBody(stmt.parent))) {
      refuse(r.call, 'mark', `\`${r.form}\` must be its own statement at the top of the file or directly in a describe body; inside a function, a loop or an expression it may register any number of tests`)
      continue
    }
    const titles = [titleOf(r.call.arguments[0])]
    let cases = r.table === undefined ? 1 : r.table
    for (let n = stmt.parent; n && !ts.isSourceFile(n); n = n.parent) {
      if (ts.isCallExpression(n) && suiteCalls.has(n)) {
        titles.unshift(titleOf(n.arguments[0]))
        const outer = registrations.find((x) => x.call === n)
        if (outer && outer.table !== undefined) cases = outer.table === null || cases === null ? null : cases * outer.table
      }
    }
    facts.marks.push({ titles, first_line: at(stmt), last_line: lineOf(stmt.end), start: stmt.getStart(sf), cases })
  }

  // Every token, in order: the comments are the trivia between them.
  const tokens = []
  const collect = (n) => {
    if (n.kind >= K.FirstJSDocNode && n.kind <= K.LastJSDocNode) return
    const kids = n.getChildren(sf)
    if (kids.length === 0) { if (n.end > n.pos || n.kind === K.EndOfFileToken) tokens.push(n); return }
    kids.forEach(collect)
  }
  collect(sf)
  const seen = new Set()
  for (let idx = text.indexOf('EXPECTED_FAILURE'); idx !== -1; idx = text.indexOf('EXPECTED_FAILURE', idx + 1)) {
    let lo = 0, hi = tokens.length - 1
    while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (tokens[mid].pos <= idx) lo = mid; else hi = mid - 1 }
    const t = tokens[lo]
    if (!t || idx < t.pos || (idx >= t.end && t.kind !== K.EndOfFileToken)) { refuse(idx, 'unreadable', 'EXPECTED_FAILURE where the census cannot place it'); continue }
    if (t.kind === K.JsxText || t.kind === K.JsxTextAllWhiteSpaces) continue
    const start = t.kind === K.EndOfFileToken ? text.length : t.getStart(sf)
    if (idx >= start) continue  // inside a string, a template, a regular expression or a name
    const ranges = [...(ts.getLeadingCommentRanges(text, t.pos) || []), ...(ts.getTrailingCommentRanges(text, t.pos) || [])]
    const r = ranges.find((c) => c.pos <= idx && idx < c.end)
    if (!r) { refuse(idx, 'unreadable', 'EXPECTED_FAILURE in trivia that is not a comment'); continue }
    if (seen.has(r.pos)) continue
    seen.add(r.pos)
    const body = text.slice(r.pos, r.end)
    if (r.kind === K.MultiLineCommentTrivia) {
      if (body.split('\n').some((l) => l.replace(/^[\s/*]+/, '').startsWith('EXPECTED_FAILURE'))) {
        refuse(r.pos, 'mark', 'mark words in a block comment: write each as its own // line directly above the test')
      }
      continue
    }
    const content = body.slice(2).trim()
    if (!content.startsWith('EXPECTED_FAILURE')) continue  // prose that mentions the word
    const lineStart = text.lastIndexOf('\n', r.pos - 1) + 1
    if (text.slice(lineStart, r.pos).trim() !== '') {
      refuse(r.pos, 'mark', 'a mark line on the same line as code: write it on its own line directly above the test')
      continue
    }
    facts.lines.push({ line: lineOf(r.pos), text: content, owner: start })
  }
  return facts
}

const files = input.files.map((f) => readFile(f.path, f.source))
process.stdout.write(JSON.stringify({ typescript: ts.version, files }))
"""
