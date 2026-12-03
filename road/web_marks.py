'''Read the web suite's expected-failure marks and skips, as `road/expected_failures.py` reads the Python ones.

A web mark is vitest's `it.fails` (or `test.fails`) in a file vitest runs (`web/vitest.config.ts` collects
`src/**/*.test.tsx`), with its condition and one or more exact repository-relative paths in `//` lines directly
above it, before any code:

    // EXPECTED_FAILURE: an act whose answer is lost is not offered again
    // EXPECTED_FAILURE_PATH: web/src/console/session.ts
    it.fails('an act whose answer was lost is not offered again', async () => { ... })

Ordinary comment lines may stand above or between them. A test may expect to fail; no web test may be skipped,
left to do, or run alone (`.only`), as `test_suite_integrity.py` refuses a skipped Python test.

WHAT THE COUNT KEEPS, and no more (it does not claim that every web test is counted), in the files vitest
collects and in the scripts under `web/` that use vitest's API in the ways listed under THE SCOPE below:
- a test registered through vitest's own names that vitest then does not collect is refused at its line, as
  `test_suite_integrity.py` refuses a Python test defined and never collected;
- a call through another binding named like the API is refused at its line;
- a test vitest DOES collect at a line where the reader saw no registration is refused, whatever route put it
  there: every route tried in three rounds of attack (A, B and the call forms under "What it cannot see") is
  refused this way whenever vitest collects the test. One exception: a stray test that lands on the very lines
  of a registration the reader cannot count (a loop, a table held in a variable) is absorbed by it, since such a
  registration need only hold at least one;
- a script that reads `import.meta.vitest` (vitest's in-source testing) is refused, and a test it registers is
  refused at its own line, with words that say to write it in a test file the suite collects.
What it does not claim: anything about product code beyond that list. A script that reaches vitest's API by any
other route is product code to the census, and a test registered there that vitest never collects is not seen.

`read_marks(source, path)` answers as `road/expected_failures.read_marks` does: {test ID: Mark(condition, paths)}
with the road's own `Mark`. It raises ValueError for a malformed mark, and also for any shape in the file the
reader cannot follow (an alias of the test API, say), since a mark could hide behind one; a skip alone does not
make it raise. The test ID is the file, then each enclosing `describe` title, then the test's title, joined by
" > " as vitest joins them (titles as written: an `.each` title keeps its `%s`). `read_tree(tree)` gives every
web mark of a tree. `census(tree)` gives what the guard needs: the marks, every test registration with its lines
and, where the reader can count it, the number of tests vitest should collect there, and every refusal.
`vitest_collect(tree)` asks vitest itself what it collects, and `compare(census, collected)` says where the two
part.

THE READER IS TYPESCRIPT'S OWN PARSER AND BINDER, the TypeScript `web/` installs (`web/node_modules/typescript`),
run by `node`. So a comment, a string, a template, a regular expression and JSX text are told apart as the
compiler tells them apart, a call split over lines is one call, a file TypeScript cannot parse is refused, never
read as empty, and a name is vitest's only where TypeScript finds no binding of the file's own for it (vitest's
globals are injected, `globals: true`) or binds it to an import from `vitest`. An ambient declaration (`declare
const it`, or one in a declaration file under `web/`) is no binding: the build erases it, and at run time the
name is vitest's global, so its calls are registrations like any other. Without `node` or that TypeScript
the reader raises RuntimeError; it never answers "no marks".

The forms it knows are vitest 4.1.12's (`web/node_modules/@vitest/runner/dist/tasks.d-*.d.ts`:
`ChainableTestContextMap` = concurrent, sequential, only, skip, todo, fails; `ChainableSuiteContextMap` =
concurrent, sequential, only, skip, todo, shuffle; `each` and `for` on both; `ExtendedAPI` and `SuiteAPI` add
`skipIf` and `runIf`; `TestOptions` carries skip, only, todo, fails and tags; `parseArguments` and
`createSuiteCollector` in `dist/chunk-artifact.js` make a test or suite with no function a todo, and a suite's
options reach its tests; `TestContext.skip` skips at run time). vitest 4.1.12 has no `xit`, `xtest`,
`xdescribe`, `fit` or `fdescribe` (`globalApis` in `vitest/dist/chunks/constants.*.js`; not exported): a file
calling one fails to collect, and the comparison reports it.

What it refuses rather than guesses, in a test file (each is a refusal in `census`, so the guard fails on it):
- a call through a binding named `it`, `test`, `describe` or `suite` that is not vitest's (the `test` vitest
  hands a describe body, a local that parks every `it`, a parameter, a binding taken from `globalThis`): called
  directly, after modifiers of vitest's chain (`test.each(...)(...)`, `it.skip(...)`), or as a template's tag.
  The reader cannot read such a test, and if vitest never collects it, it never runs and nothing else says so;
  the refusal says to rename the binding or call vitest's own. Reading a field through such a name
  (`for (const test of CASES)` and `test.name`), a field named `test`, and `typeof it` are not calls;
- a reference to vitest's `it`, `test`, `describe` or `suite` that is not a direct call (an alias, an argument,
  a value), a modifier it does not know (`it.extend`, `it.describe`), `globalThis.it` (also under parentheses,
  `as`, `satisfies` or `!`), `it['fails']`, an import
  of them under another name, a namespace or default import of vitest, an import of `vitest/suite` or
  `@vitest/runner` (they export the task collectors), a re-export of vitest, and an import of one of those four
  names from a module that is not vitest;
- `.skip`, `.todo`, `.only`, `.fails`, `.skipIf`, `.runIf` on anything that is not vitest's API (the test
  context's `skip`, an alias), and a destructured `skip`;
- an expected failure written as an option (`{ fails: true }`), options it cannot read (a variable, a spread,
  `tags`, which the configuration can turn into skips, a skip option whose value is not `true` or `false`);
- a marked test that is not its own statement at the top of the file or directly in a `describe` body (a
  wrapper function or a loop registers it a number of times no reader of the source can know), and a mark over
  an `.each` or `.for` table it cannot count;
- an `.each` or `.for` over a tagged-template table: vitest 4.1.12 places those tests at a wrong line (measured:
  a table at lines 20 to 23 was reported at line 9, inside another test's lines), so they cannot be compared;
- mark lines above anything that is not a marked test, mark words in a block comment or after code on a line,
  and a line that begins `EXPECTED_FAILURE` in any other shape.

THE SCOPE of the test files' rules, the refusal of calls through other bindings among them: the files vitest
collects, and every other script under `web/` (outside `node_modules`, `.cache`, `dist`; read by the same
parser) that uses vitest's API: imports or re-exports from `vitest`, names vitest's injected `it`, `test`,
`describe` or `suite`, reaches one of them through `globalThis`, `window`, `global` or `self` by name
(`globalThis.it`, a cast of it, `globalThis['it']`, `const { it } = globalThis`), reads `import.meta.vitest`
(vitest's in-source testing: directly, by the literal key `'vitest'`, or by destructuring `import.meta`), or
reaches `import.meta` in a way that hides which field it reads (as a whole value, by a computed key, or by a rest
of it). Such a script is refused if it registers, hides or skips a test, or reads `import.meta.vitest` at all:
vitest does not collect it, so its tests never run, or run from whichever test file imports it, where no mark
line can stand above them. A script that does none of that is product code: only the word `EXPECTED_FAILURE` in
it is refused, so a field named `only`, a function named `describe` that it calls, or `import.meta.env` and
`import.meta.url`, are its own business. "Uses vitest's API" means exactly the ways listed above, together with a
dynamic `import` or `require` of `vitest`, and no other. In a test file, `import.meta.vitest` is refused the same
way: vitest does collect a test registered through it there (measured), but by a route the census does not read.

THE COMPARISON WITH VITEST (`compare`). vitest's collection (`Vitest.collect`) runs no test and no hook; it runs
module code, setup files and describe bodies, and places each test at its registration's line. The reader gives
the lines of every registration, from its `it` to the parenthesis that opens its arguments (vitest's line falls
there: measured for calls, chains and tables split over lines). Then, in each test file the census did not
already refuse, the comparison refuses: a registration at whose lines vitest collects nothing (a test under a
false condition, after a `return`, in an empty loop or table, in a function nobody calls, registered after
collection: it never runs, and vitest reports it nowhere, not even as skipped); a collected test at a line where
the reader saw no registration (a helper in another file, an alias, a re-export); a different number of tests
where the reader can count them (an inline table, times the rows of each enclosing `describe.each`); a test
vitest collects as skipped, todo or only, or as expected to fail with no mark over it; a mark over anything but
expected failures, or over a different number of them; a file one of the two reads and the other does not; a
module vitest could not collect; and more than one vitest project.

What it cannot see, said so nobody reads it as more:
- THE FAMILY: any route by which vitest's registration API is reached other than by its own names, where vitest
  then does not collect the test. When vitest does collect it, the comparison refuses it at its line. A census of
  sources does not close this family in general; the reviewer of a change is there for it. The examples three
  rounds of attack found are examples, not a boundary:
  - A. vitest's global through a variable that holds `globalThis` (`const g = globalThis as any`, then
    `if (cond) g.test(...)`), or `Reflect.get(globalThis, ...)`, or `globalThis[name]`. Closing it would mean
    refusing every `.test(` property call (main holds a lawful regular expression's `.test(` in
    `web/src/a11y.test.tsx`) or following aliases through the code;
  - B. a helper the census never reads (outside `web/`) that registers tests, called from a test file under a
    false condition. Called unconditionally it IS refused: vitest places its test at the call, a line with no
    registration;
  - calls through a binding that is not vitest's in forms the reader does not take for a call: `.call`,
    `.apply`, `.bind()()`, `new`, a comma expression, a cast such as `(it as any)(...)`;
  - a describe factory's parameter destructured, as in `({ each }) => ...`;
  - `vi.importActual('vitest')`;
- the right number of tests where the reader cannot count them (a loop, a function called twice, a table held
  in a variable): the comparison then asks only for at least one, so a loop over a list a change shortens from
  three to one still passes;
- registrations whose lines overlap (two on one line) are compared as one group: when their counts are unknown,
  one never collected beside one collected twice is not seen;
- a skip at run time through a name the reader does not know: the test context's `skip` reached by a computed
  key held in a variable, a hook that sets a task's mode, or a script that does not import vitest and calls
  `.skip()` on a context it was handed as `any`. vitest's collection does not see these either;
- anything a test does once it runs, and tests that are not vitest's (a script run by `node:test`, say);
- the count of expected failures agrees with vitest's summary line only when the suite is green (vitest counts
  a cured expected failure as failed).
'''
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
from typing import NamedTuple, Optional

if __package__:
    from .expected_failures import CONDITION, PATH, Mark, _valid_path as valid_path
else:
    import expected_failures as _ef
    CONDITION, PATH, Mark, valid_path = _ef.CONDITION, _ef.PATH, _ef.Mark, _ef._valid_path

REPO = pathlib.Path(__file__).resolve().parents[1]
TESTS = "web/src"
CONFIG = "web/vitest.config.ts"
#: What `web/vitest.config.ts` collects (`include: ['src/**/*.test.tsx']`), relative to `web/`. The comparison
#: checks the census's files against vitest's own list, so a change to the configuration this misses fails there.
SUFFIX = ".test.tsx"
SCRIPT_SUFFIXES = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
NOT_OURS = frozenset({"node_modules", ".cache", "dist", ".git"})
WORD = "EXPECTED_FAILURE"
TIMEOUT = 300


class Refusal(NamedTuple):
    path: str
    line: int
    kind: str  # "hidden", "mark", "unreadable", "place" or "vitest" (the comparison)
    words: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.words}"


class WebMark(NamedTuple):
    file: str
    first_line: int
    last_line: int
    cases: int  # how many tests vitest collects from it (an `.each` table's rows)
    mark: Mark


class Registration(NamedTuple):
    file: str
    first_line: int  # the line of its `it` or `test`
    last_line: int  # the line of the parenthesis that opens its arguments
    count: Optional[int]  # the tests vitest should collect there; None where the reader cannot count them


class Census(NamedTuple):
    files: tuple  # the test files read, repository-relative, sorted
    tests: int  # the test registrations found (an `.each` counts once)
    marks: dict  # test ID -> WebMark
    refusals: tuple  # Refusal
    registrations: tuple = ()  # Registration, in the test files


class Collected(NamedTuple):
    files: tuple
    tests: tuple  # VitestTest
    errors: tuple  # (file, message): a module vitest could not collect
    projects: tuple = ("",)  # the names of the vitest projects the modules belong to


class VitestTest(NamedTuple):
    file: str
    line: int
    name: str
    fails: bool
    mode: str


def is_test_source(path):
    return re.fullmatch(re.escape(TESTS) + r"/(?:[^/]+/)*[^/]+" + re.escape(SUFFIX), path) is not None


def read_mark_records(source, path, node_modules=None):
    """Return test ID -> WebMark for one web test source. Raise ValueError for a malformed mark, and for any
    shape in the source the reader cannot follow; a hidden test alone does not raise."""
    node_modules = pathlib.Path(os.path.abspath(node_modules or REPO / "web" / "node_modules"))
    facts = _facts({path: source}, node_modules, REPO)[path]
    marks, refusals, _registrations = _judge(path, facts)
    bad = [r for r in refusals if r.kind != "hidden"]
    if bad:
        raise ValueError("; ".join(str(r) for r in bad))
    return marks


def read_marks(source, path, node_modules=None):
    """Return test ID -> Mark for one web test source. Raise ValueError for a malformed mark, and for any shape
    in the source the reader cannot follow; a hidden test alone does not raise."""
    return {test_id: web.mark for test_id, web in read_mark_records(source, path, node_modules).items()}


def read_tree(tree=REPO, node_modules=None):
    """Every web mark of the tree: test ID -> Mark. Raise ValueError when the census refuses anything but a
    hidden test."""
    found = census(tree, node_modules)
    bad = [r for r in found.refusals if r.kind != "hidden"]
    if bad:
        raise ValueError("; ".join(str(r) for r in bad))
    return {test_id: web.mark for test_id, web in found.marks.items()}


def census(tree=REPO, node_modules=None, is_private=lambda path: False):
    tree = pathlib.Path(os.path.abspath(tree))
    node_modules = pathlib.Path(os.path.abspath(node_modules or tree / "web" / "node_modules"))
    refusals, sources, scripts = [], {}, {}
    web = tree / "web"
    for folder, dirs, files in os.walk(web, onerror=lambda e: refusals.append(
            Refusal("web", 0, "place", f"cannot list the web folder: {e.strerror}"))):
        folder = pathlib.Path(folder)
        rel_dir = folder.relative_to(tree).as_posix()
        if rel_dir != "." and is_private(rel_dir):
            dirs[:] = []
            continue
        dirs[:] = sorted(
            d for d in dirs
            if d not in NOT_OURS and not is_private((folder / d).relative_to(tree).as_posix())
        )
        for name in sorted(dirs) + sorted(files):
            path = folder / name
            rel = path.relative_to(tree).as_posix()
            if is_private(rel):
                continue
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                refusals.append(Refusal(rel, 0, "place", "a link among the web sources: reported, not followed"))
                continue
            if not stat.S_ISREG(mode):
                continue
            if is_test_source(rel):
                sources[rel] = path.read_text(encoding="utf-8")
            elif name.endswith(SCRIPT_SUFFIXES):
                scripts[rel] = path.read_text(encoding="utf-8", errors="replace")
                if WORD in scripts[rel]:
                    refusals.append(Refusal(rel, 0, "place", f"{WORD} in a file vitest does not collect as a "
                                            f"test (it collects {TESTS}/**/*{SUFFIX}): a mark there never runs"))
    if not sources:
        refusals.append(Refusal(TESTS, 0, "place", f"no web test file (*{SUFFIX}) under {TESTS}: nothing to check"))
    marks, registrations = {}, []
    every = {**sources, **scripts}
    for path, facts in (_facts(every, node_modules, tree) if every else {}).items():
        file_marks, file_refusals, file_registrations = _judge(path, facts)
        if path in scripts:
            if facts["uses_vitest"] and (file_registrations or file_marks or file_refusals):
                refusals.append(Refusal(path, 0, "place", (
                    f"vitest's test API in a file vitest does not collect as a test (it collects "
                    f"{TESTS}/**/*{SUFFIX}): a test registered or skipped here never runs, or runs from whichever "
                    "test file imports it, where no mark line can stand above it: "
                    + "; ".join([f"line {r.line}: {r.words}" for r in file_refusals]
                                or [f"{len(file_registrations)} test registration(s)"]))))
            continue
        registrations.extend(file_registrations)
        refusals.extend(file_refusals)
        for test_id, mark in file_marks.items():
            missing = [f"{p}: {why}" for p in mark.mark.paths if (why := _not_a_file(tree, p))]
            if missing:
                refusals.append(Refusal(path, mark.first_line, "mark",
                                        f"{test_id}: {PATH} names {'; '.join(missing)}"))
            else:
                marks[test_id] = mark
    return Census(tuple(sorted(sources)), len(registrations), marks, tuple(sorted(refusals)),
                  tuple(sorted(registrations)))


def compare(census, collected):
    """-> [Refusal]: where the census and vitest's own collection part. See the module's words above."""
    out = []

    def say(path, line, words):
        out.append(Refusal(path, line, "vitest", words))
    projects = sorted(set(collected.projects))
    if len(projects) > 1:
        say(CONFIG, 0, f"vitest collects the web tests under {len(projects)} projects "
            f"({', '.join(repr(p) for p in projects)}); the census compares one reading with one collection: "
            "teach it projects before adding one")
        return out
    refused = {r.path for r in census.refusals}  # a file the census refuses is left to its refusal
    for path, message in collected.errors:
        if path not in refused:
            say(path, 0, f"vitest could not collect this file: {message[:300]}")
    files, seen = set(census.files), set(collected.files)
    for path in sorted(seen - files):
        say(path, 0, "vitest collects this file as a test file, and the census did not read it")
    for path in sorted(files - seen):
        say(path, 0, "the census read this file as a test file, and vitest does not collect it")
    errored = {path for path, _message in collected.errors}
    for path in sorted((files & seen) - refused - errored):
        tests = [t for t in collected.tests if t.file == path]
        groups = []  # registrations whose lines overlap: vitest's line cannot say which of them a test is
        for r in sorted(r for r in census.registrations if r.file == path):
            if groups and r.first_line <= groups[-1][1]:
                groups[-1] = (groups[-1][0], max(groups[-1][1], r.last_line), groups[-1][2] + [r])
            else:
                groups.append((r.first_line, r.last_line, [r]))
        held = [[] for _group in groups]
        for t in tests:
            home = [i for i, (first, last, _rs) in enumerate(groups) if first <= t.line <= last]
            if home:
                held[home[0]].append(t)
            else:
                say(path, t.line, f"vitest collects a test here ({t.name!r}) where the reader saw no registration "
                    "(a helper in another file, an alias, a re-export?): register it with a plain `it` or `test` "
                    "in the test file itself")
        for (first, _last, rs), tests_here in zip(groups, held):
            counts = [r.count for r in rs]
            known = sum(c for c in counts if c is not None)
            if not tests_here:
                say(path, first, "vitest never collects the test registered here, so it never runs and vitest "
                    "reports it nowhere (a false condition, a return before it, an empty list or table, a function "
                    "nobody calls, a registration after collection?): remove the dead test, or make it run")
            elif None not in counts and len(tests_here) != known:
                say(path, first, f"vitest collects {len(tests_here)} test(s) here, the census counts {known}")
            elif None in counts and len(tests_here) < known + counts.count(None):
                say(path, first, f"vitest collects {len(tests_here)} test(s) here, fewer than the registrations "
                    "on these lines")
        for t in tests:
            inside = [m for m in census.marks.values() if m.file == path and m.first_line <= t.line <= m.last_line]
            if t.mode != "run":
                say(path, t.line, f"vitest collects {t.name!r} as {t.mode}, and the census did not refuse it")
            elif t.fails and not inside:
                say(path, t.line, f"vitest expects {t.name!r} to fail, and the census read no mark over it")
        for test_id, mark in census.marks.items():
            if mark.file != path:
                continue
            within = [t for t in tests if mark.first_line <= t.line <= mark.last_line]
            if not within or not all(t.fails for t in within):
                say(path, mark.first_line, f"{test_id}: the census reads a mark here and vitest collects "
                    f"{[(t.name, t.fails) for t in within]}")
            elif len(within) != mark.cases:
                say(path, mark.first_line, f"{test_id}: vitest collects {len(within)} expected failure(s) under "
                    f"this mark, the census counts {mark.cases}")
    return out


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
    """-> ({test ID: WebMark}, [Refusal], [Registration]), from the parser's facts about one file."""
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
        elif not paths or len(set(paths)) != len(paths) or not all(valid_path(p) for p in paths):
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
    registrations = [Registration(path, r["first_line"], r["last_line"], r["count"]) for r in facts["registrations"]]
    return marks, refusals, registrations


def _toolchain(node_modules):
    node = shutil.which("node")
    typescript = pathlib.Path(node_modules) / "typescript"
    if node is None:
        raise RuntimeError("no `node` on PATH: the web marks are read by TypeScript's parser; install the "
                           "shipping Node, as CI's jobs do")
    if not (typescript / "package.json").is_file():
        raise RuntimeError(f"no TypeScript at {typescript.name} under the node_modules given: run `npm ci` in "
                           "web/ first, as CI's jobs do, or pass the tree's web/node_modules")
    return node, typescript


def _quiet(text, tree, node_modules):
    """Node's error text with the machine's paths taken out: the tree and the node_modules folder by name."""
    for base, name in ((node_modules, "<node_modules>"), (tree, "<tree>")):
        base = pathlib.Path(base)
        forms = {str(base), str(base.resolve()), base.as_uri(), base.resolve().as_uri()}
        for form in sorted(forms, key=len, reverse=True):
            text = text.replace(form, name)
    home = str(pathlib.Path.home())
    return text.replace(home, "~")[-1500:]


def _facts(sources, node_modules, tree):
    node, typescript = _toolchain(node_modules)
    payload = json.dumps({"typescript": os.fspath(typescript),
                          "files": [{"path": p, "source": s} for p, s in sources.items()]})
    run = subprocess.run([node, "-e", _READER], input=payload, capture_output=True, text=True, timeout=TIMEOUT)
    if run.returncode != 0:
        raise RuntimeError(f"the web marks' reader failed: {_quiet(run.stderr, tree, node_modules)}")
    found = json.loads(run.stdout)["files"]
    if sorted(f["path"] for f in found) != sorted(sources):
        raise RuntimeError("the web marks' reader did not answer for every file it was given")
    return {f["path"]: f for f in found}


def vitest_collect(tree=REPO, node_modules=None, own_config=True, workers=None):
    """What vitest itself collects from the tree's `web/` folder, without running a test: every test's file,
    line, name, whether it is expected to fail, and its mode (run, skip, todo or only). With `own_config=False`
    the planted trees of the tests are collected with globals, in node, from `src/**/*.test.tsx`. `workers`
    caps vitest's workers (None: vitest's own choice)."""
    tree = pathlib.Path(os.path.abspath(tree))
    node_modules = pathlib.Path(os.path.abspath(node_modules or tree / "web" / "node_modules"))
    node, _typescript = _toolchain(node_modules)
    vitest = node_modules / "vitest" / "dist" / "node.js"
    if not vitest.is_file():
        raise RuntimeError("no vitest under the node_modules given: run `npm ci` in web/ first")
    payload = json.dumps({"vitest": vitest.as_uri(), "root": os.fspath(tree / "web"), "own": own_config,
                          "workers": workers})
    run = subprocess.run([node, "--input-type=module", "-e", _COLLECTOR], input=payload, capture_output=True,
                         text=True, timeout=TIMEOUT, cwd=tree / "web")
    # vitest sets a failing exit code when a module fails to collect; the answer is the last line, and the
    # modules' errors are in it. No last line is no answer.
    last = run.stdout.strip().splitlines()[-1:] or [""]
    if not last[0].startswith('{"files"'):
        raise RuntimeError(f"vitest could not collect the web tests: {_quiet(run.stderr, tree, node_modules)}")
    found = json.loads(last[0])
    web = (tree / "web").resolve()

    def rel(module):
        return "web/" + pathlib.Path(module).resolve().relative_to(web).as_posix()
    return Collected(tuple(sorted(rel(m) for m in found["files"])),
                     tuple(VitestTest(rel(t["file"]), t["line"], t["name"], bool(t["fails"]), t["mode"])
                           for t in found["tests"]),
                     tuple((rel(e["file"]), _quiet(e["message"], tree, node_modules)) for e in found["errors"]),
                     tuple(sorted(set(found["projects"]))))


_COLLECTOR = r"""
let input = ''
for await (const chunk of process.stdin) input += chunk
const { vitest, root, own, workers } = JSON.parse(input)
const { createVitest } = await import(vitest)
const options = own
  ? { watch: false, root, includeTaskLocation: true, reporters: [] }
  : { watch: false, root, config: false, include: ['src/**/*.test.tsx'], globals: true, environment: 'node',
      includeTaskLocation: true, reporters: [] }
if (workers) options.maxWorkers = workers
const v = await createVitest('test', options)
const { testModules } = await v.collect()
const files = [], tests = [], errors = [], projects = []
for (const m of testModules) {
  files.push(m.moduleId)
  projects.push(m.project.name || '')
  for (const e of m.errors()) errors.push({ file: m.moduleId, message: String(e.message || e) })
  for (const t of m.children.allTests()) {
    tests.push({ file: m.moduleId, line: t.location?.line ?? 0, name: t.fullName,
                 fails: !!t.options.fails, mode: t.options.mode })
  }
}
await v.close()
process.stdout.write('\n' + JSON.stringify({ files, tests, errors, projects }) + '\n')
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
const GLOBALS = new Set(['globalThis', 'window', 'global', 'self'])
const vitestModule = (s) => s === 'vitest' || s.startsWith('vitest/') || s.startsWith('@vitest/')
// The modules that export vitest's task collectors (createTaskCollector, getCurrentSuite, setFn).
const MACHINERY = new Set(['vitest/suite', '@vitest/runner'])
const kindOf = (path) => (/\.[mc]?ts$/.test(path) ? ts.ScriptKind.TS : /\.[mc]?js$/.test(path) ? ts.ScriptKind.JS
  : /\.jsx$/.test(path) ? ts.ScriptKind.JSX : ts.ScriptKind.TSX)

// One program over every file, with no library and no module resolution: its binder says, of each name, whether
// the file binds it itself. A name bound nowhere is one of vitest's injected globals (`globals: true`).
const HOME = '/__web_marks__/'
const given = new Map(input.files.map((f) => [HOME + f.path, f]))
const host = {
  getSourceFile: (name, target) => {
    const f = given.get(name)
    return f ? ts.createSourceFile(name, f.source, target, true, kindOf(f.path)) : undefined
  },
  getDefaultLibFileName: () => HOME + '__no_library__.d.ts', writeFile: () => {}, getCurrentDirectory: () => HOME,
  getDirectories: () => [], getCanonicalFileName: (n) => n, useCaseSensitiveFileNames: () => true,
  getNewLine: () => '\n', fileExists: (n) => given.has(n), readFile: (n) => given.get(n)?.source,
}
const program = ts.createProgram({
  rootNames: [...given.keys()], host,
  // Every file is a module of its own (vitest loads each as one): a script's top-level names must not become
  // globals that every other file then binds to.
  options: { noLib: true, noResolve: true, allowJs: true, jsx: ts.JsxEmit.Preserve, types: [], noEmit: true,
             target: ts.ScriptTarget.Latest, moduleDetection: ts.ModuleDetectionKind.Force },
})
const checker = program.getTypeChecker()

function readFile(path, text) {
  const facts = { path, tests: 0, registrations: [], marks: [], hidden: [], refusals: [], lines: [], uses_vitest: false }
  const sf = program.getSourceFile(HOME + path)
  if (!sf) {
    facts.refusals.push({ line: 0, kind: 'unreadable', words: 'TypeScript did not take this file' })
    facts.uses_vitest = true
    return facts
  }
  const lineOf = (pos) => sf.getLineAndCharacterOfPosition(pos).line + 1
  const at = (n) => (typeof n === 'number' ? lineOf(n) : lineOf(n.getStart(sf)))
  const refuse = (n, kind, words) => facts.refusals.push({ line: at(n), kind, words })
  if (!Array.isArray(sf.parseDiagnostics)) refuse(0, 'unreadable', 'this TypeScript reports no parse result')
  for (const d of sf.parseDiagnostics || []) {
    refuse(d.start || 0, 'unreadable', 'TypeScript cannot parse this file: ' + ts.flattenDiagnosticMessageText(d.messageText, ' '))
  }
  const registrations = []  // { call, id, suite, fails, table, form }
  const byCall = new Map()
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
    if (p.name === id || p.propertyName === id) return false
    return true
  }
  // `it`, `test`, `describe` or `suite` where the name is vitest's: bound by nothing in the file (the injected
  // global), or bound to an import of that same name from vitest. Otherwise null. An ambient declaration
  // (`declare const it`, or one in a declaration file) is no binding: the build erases it, and at run time the
  // name is vitest's global. (TypeScript flags every declaration in a declaration file as ambient.)
  const ambient = (d) => (d.flags & ts.NodeFlags.Ambient) !== 0
  const vitestRoot = (id) => {
    if (!ts.isIdentifier(id) || !ROOTS.has(id.text)) return null
    const sym = ts.isShorthandPropertyAssignment(id.parent) && id.parent.name === id
      ? checker.getShorthandAssignmentValueSymbol(id.parent) : checker.getSymbolAtLocation(id)
    const decls = ((sym && sym.declarations) || []).filter((d) => !ambient(d))
    if (decls.length === 0) return id.text
    const fromVitest = (d) => ts.isImportSpecifier(d) && vitestModule(d.parent.parent.parent.moduleSpecifier.text)
      && (d.propertyName || d.name).text === id.text
    return decls.every(fromVitest) ? id.text : null
  }
  // Whether a name is used as a registration would use it: called directly, called after modifiers vitest's
  // chain knows (`test.each(...)(...)`, `it.skip(...)`), or as a template's tag. Reading a field is not.
  const CHAIN = new Set([...NEUTRAL, ...TABLES, ...CONDITIONS, ...HIDES, 'fails'])
  const calledAsRegistration = (id) => {
    let node = id, last
    for (;;) {
      const p = node.parent
      if ((ts.isParenthesizedExpression(p) || ts.isNonNullExpression(p)) && p.expression === node) { node = p; continue }
      if (ts.isPropertyAccessExpression(p) && p.expression === node && CHAIN.has(p.name.text)) { last = p.name.text; node = p; continue }
      if (ts.isCallExpression(p) && p.expression === node) {
        if (TABLES.has(last) || CONDITIONS.has(last)) { last = '(…)'; node = p; continue }
        return true
      }
      return ts.isTaggedTemplateExpression(p) && p.tag === node
    }
  }
  // `globalThis` (or `window`, `global`, `self`) under parentheses, `as`, `satisfies`, `!` or a type assertion.
  const isGlobalObject = (e) => {
    while (e && (ts.isParenthesizedExpression(e) || ts.isAsExpression(e) || ts.isSatisfiesExpression(e)
                 || ts.isNonNullExpression(e) || ts.isTypeAssertionExpression(e))) e = e.expression
    return !!e && ts.isIdentifier(e) && GLOBALS.has(e.text)
  }
  // vitest's in-source testing: `import.meta.vitest` hands the same API to any code. Reading it at all is a use of
  // vitest's API; `import.meta` reached so that the field read cannot be seen is refused as well. Its other fields
  // (`import.meta.env`, `import.meta.url`) are not touched.
  const IN_SOURCE = "vitest's in-source testing, which the census does not read: in a product script vitest never runs a test written there (web/vitest.config.ts has no includeSource), and in a test file the same API is vitest's own `it` and `test`. Write the test with vitest's own names in a test file the suite collects (web/src/**/*.test.tsx)"
  const unwrapped = (e) => {
    while (e && (ts.isParenthesizedExpression(e) || ts.isNonNullExpression(e) || ts.isAsExpression(e)
                 || ts.isSatisfiesExpression(e) || ts.isTypeAssertionExpression(e))) e = e.expression
    return e
  }
  const isImportMeta = (e) => !!e && ts.isMetaProperty(e) && e.keywordToken === K.ImportKeyword && e.name.text === 'meta'
  // Whether an expression is `import.meta.vitest` or something read from it (`import.meta.vitest!.test`).
  const fromImportMetaVitest = (e) => {
    for (e = unwrapped(e); e; e = unwrapped(e.expression)) {
      if (ts.isPropertyAccessExpression(e) && e.name.text === 'vitest' && isImportMeta(unwrapped(e.expression))) return true
      if (!ts.isPropertyAccessExpression(e) && !ts.isElementAccessExpression(e)) return false
    }
    return false
  }
  // Whether a name is bound to something read from `import.meta.vitest` (`const { it } = import.meta.vitest`).
  const boundInSource = (id) => {
    const sym = checker.getSymbolAtLocation(id)
    for (let d of (sym && sym.declarations) || []) {
      while (ts.isBindingElement(d)) d = d.parent.parent
      if (ts.isVariableDeclaration(d) && fromImportMetaVitest(d.initializer)) return true
    }
    return false
  }
  const inSource = (at, how) => {
    facts.uses_vitest = true
    refuse(at, 'unreadable', `${how} \`import.meta.vitest\`, ${IN_SOURCE}`)
  }
  const unseenField = (at, how) => {
    facts.uses_vitest = true
    refuse(at, 'unreadable', `${how} \`import.meta\`: the census cannot see whether it reaches \`import.meta.vitest\`, ${IN_SOURCE}. Read the fields the code needs directly (\`import.meta.env\`, \`import.meta.url\`)`)
  }
  // A test registered straight through `import.meta.vitest` (`import.meta.vitest?.test(...)`), at its own line.
  const registeredThrough = (vitestNode) => {
    let node = vitestNode
    while ((ts.isParenthesizedExpression(node.parent) || ts.isNonNullExpression(node.parent)) && node.parent.expression === node) node = node.parent
    const q = node.parent
    if (ts.isPropertyAccessExpression(q) && q.expression === node && ROOTS.has(q.name.text) && calledAsRegistration(q)) {
      refuse(q.name, 'unreadable', `registers an in-source test through \`import.meta.vitest\`, ${IN_SOURCE}`)
    }
  }
  function onImportMeta(m) {
    let node = m
    while (node.parent && unwrapped(node.parent) !== node.parent && node.parent.expression === node) node = node.parent
    const p = node.parent
    if (ts.isPropertyAccessExpression(p) && p.expression === node) {
      if (p.name.text === 'vitest') { inSource(p, 'reads'); registeredThrough(p) }
    } else if (ts.isElementAccessExpression(p) && p.expression === node) {
      const a = p.argumentExpression
      if (!(a && ts.isStringLiteralLike(a))) unseenField(p, 'a computed field of')
      else if (a.text === 'vitest') { inSource(p, 'reads'); registeredThrough(p) }
    } else if (ts.isVariableDeclaration(p) && p.initializer === node && ts.isObjectBindingPattern(p.name)) {
      for (const e of p.name.elements) {
        const key = e.propertyName || e.name
        if (e.dotDotDotToken) unseenField(e, 'a rest of')
        else if (!ts.isIdentifier(key) && !ts.isStringLiteral(key)) unseenField(e, 'a computed field of')
        else if (key.text === 'vitest') inSource(e, 'destructures')
      }
    } else {
      unseenField(node, 'the whole value of')
    }
  }
  const inType = (id) => {
    let p = id.parent
    while (ts.isQualifiedName(p)) p = p.parent
    return ts.isTypeQueryNode(p)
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
      if (m === '`…`') {
        refuse(id, 'unreadable', `\`${form}\` takes a tagged-template table: vitest 4.1.12 places its tests at a wrong line, so the census cannot compare them with vitest; write the table as an array of rows`)
        return
      }
      if (m === '(…)') {
        if (TABLES.has(mods[i - 1])) { ended = true; table = rowsOf(id, i) }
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
        const value = ts.isPropertyAssignment(prop) ? prop.initializer : null
        const isFalse = value !== null && value.kind === K.FalseKeyword
        const isTrue = value !== null && value.kind === K.TrueKeyword
        if (key === null) refuse(prop, 'unreadable', `\`${form}\` takes options the census cannot read (a spread or a computed key)`)
        else if (key === 'fails' && !isFalse) refuse(prop, 'mark', `\`${form}\` expects to fail through an option \`fails\`; write it as it.fails with its mark lines`)
        else if (HIDES.has(key) && isTrue) facts.hidden.push({ line: at(prop), form: `${form}(..., { ${key}: true }, ...)` })
        else if (HIDES.has(key) && !isFalse) refuse(prop, 'unreadable', `\`${form}\` takes \`${key}\` with a value the census cannot evaluate; write true or false`)
        else if (key === 'tags') refuse(prop, 'unreadable', `\`${form}\` takes \`tags\`, which the configuration can turn into a skip`)
      }
    }
    const r = { call, id, suite, fails, table, form }
    registrations.push(r)
    byCall.set(call, r)
    if (suite) suiteCalls.add(call)
  }

  // The rows of the table that follows mods[i - 1] (each/for), or null when they cannot be counted.
  function rowsOf(id, i) {
    let node = id
    for (let k = 0; k <= i; k++) node = climbOne(node)
    if (ts.isCallExpression(node)) {
      const a = node.arguments
      if (a.length === 1 && ts.isArrayLiteralExpression(a[0]) && !a[0].elements.some(ts.isSpreadElement)) {
        return a[0].elements.filter((e) => !ts.isOmittedExpression(e)).length
      }
    }
    return null
  }
  function climbOne(node) {
    let p = node.parent
    while ((ts.isParenthesizedExpression(p) || ts.isNonNullExpression(p)) && p.expression === node) { node = p; p = node.parent }
    return p
  }

  function visit(n) {
    if (ts.isIdentifier(n) && ROOTS.has(n.text) && isReference(n)) {
      if (vitestRoot(n)) {
        facts.uses_vitest = true
        if (!inType(n)) onRoot(n)
      } else if (!inType(n) && calledAsRegistration(n) && boundInSource(n)) {
        refuse(n, 'unreadable', `registers an in-source test through \`import.meta.vitest\`, ${IN_SOURCE}`)
      } else if (!inType(n) && calledAsRegistration(n)) {
        refuse(n, 'unreadable', `\`${n.text}\` here is not vitest's (a parameter, a local, a binding taken from globalThis), yet it is called as a test is registered: the census cannot read that test, and if vitest never collects it, it never runs and nothing says so. Rename the binding, or call vitest's own \`${n.text}\``)
      }
    } else if (isImportMeta(n)) {
      onImportMeta(n)
    } else if (ts.isPropertyAccessExpression(n)) {
      const name = n.name.text
      if (MODIFIERS.has(name) && !vitestRoot(leftmost(n.expression))) {
        refuse(n.name, 'unreadable', `\`.${name}\` on something that is not vitest's test API (a runtime skip through the test context, or an alias): the census cannot follow it`)
      }
      if (ROOTS.has(name) && isGlobalObject(n.expression)) {
        facts.uses_vitest = true
        refuse(n, 'unreadable', `\`globalThis.${name}\` (or a cast of it) reaches vitest's API by another route: the census reads it only by its own names. In a test file, call vitest's own \`${name}\`; in other code, do not reach vitest's globals at all (even to test whether one exists), since that puts the file under the test files' rules`)
      }
    } else if (ts.isElementAccessExpression(n)) {
      const a = n.argumentExpression
      if (a && ts.isStringLiteralLike(a) && ROOTS.has(a.text) && isGlobalObject(n.expression)) facts.uses_vitest = true
      if (a && ts.isStringLiteralLike(a) && (MODIFIERS.has(a.text) || ROOTS.has(a.text))) {
        refuse(n, 'unreadable', `\`['${a.text}']\`: a computed ${a.text} the census cannot follow (a skip?)`)
      }
    } else if (ts.isBindingElement(n)) {
      const name = n.propertyName || n.name
      const holder = n.parent.parent
      if (ts.isIdentifier(name) && ROOTS.has(name.text) && ts.isVariableDeclaration(holder) && isGlobalObject(holder.initializer)) {
        facts.uses_vitest = true  // a binding taken from globalThis is vitest's global under the file's own name
      }
      if (ts.isIdentifier(name) && MODIFIERS.has(name.text)) {
        refuse(n, 'unreadable', `destructures \`${name.text}\` (the test context's skip?): the census cannot follow it`)
      }
    } else if ((ts.isImportDeclaration(n) || ts.isExportDeclaration(n)) && n.moduleSpecifier
               && ts.isStringLiteral(n.moduleSpecifier) && vitestModule(n.moduleSpecifier.text)) {
      facts.uses_vitest = true
      const spec = n.moduleSpecifier.text
      if (ts.isExportDeclaration(n)) {
        if (!n.isTypeOnly) refuse(n, 'unreadable', `re-exports from \`${spec}\`: a test registered through the re-export cannot be read`)
      } else {
        const clause = n.importClause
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
      }
    } else if (ts.isImportDeclaration(n) && n.importClause && !n.importClause.isTypeOnly && n.importClause.namedBindings
               && ts.isNamedImports(n.importClause.namedBindings)) {
      for (const s of n.importClause.namedBindings.elements) {
        if (ROOTS.has(s.name.text)) refuse(s, 'unreadable', `imports a \`${s.name.text}\` that is not vitest's`)
      }
    } else if (ts.isCallExpression(n) && (n.expression.kind === K.ImportKeyword || (ts.isIdentifier(n.expression) && n.expression.text === 'require'))
               && n.arguments[0] && ts.isStringLiteralLike(n.arguments[0]) && vitestModule(n.arguments[0].text)) {
      facts.uses_vitest = true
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
  // How many times the statement holding `call` runs while vitest collects, or null when the reader cannot say:
  // once at the top of the file; the rows of each enclosing describe.each inside describe bodies; null anywhere
  // else (a function, a loop, a condition, an expression).
  const timesRun = (call) => {
    const stmt = call.parent
    if (!(ts.isExpressionStatement(stmt) && stmt.expression === call)) return null
    if (ts.isSourceFile(stmt.parent)) return 1
    if (!inSuiteBody(stmt.parent)) return null
    const outerCall = stmt.parent.parent.parent
    const rows = byCall.get(outerCall).table
    const outer = timesRun(outerCall)
    if (outer === null || rows === null) return null
    return outer * (rows === undefined ? 1 : rows)
  }
  for (const r of registrations) {
    if (r.suite) continue
    const times = timesRun(r.call)
    const count = times === null || r.table === null ? null : times * (r.table === undefined ? 1 : r.table)
    facts.registrations.push({ first_line: at(r.id), last_line: lineOf(r.call.arguments.pos - 1), count })
    if (!r.fails) continue
    const stmt = r.call.parent
    const ownStatement = ts.isExpressionStatement(stmt) && stmt.expression === r.call
    if (!ownStatement || !(ts.isSourceFile(stmt.parent) || inSuiteBody(stmt.parent))) {
      refuse(r.call, 'mark', `\`${r.form}\` must be its own statement at the top of the file or directly in a describe body; inside a function, a loop or an expression it may register any number of tests`)
      continue
    }
    const titles = [titleOf(r.call.arguments[0])]
    for (let n = stmt.parent; n && !ts.isSourceFile(n); n = n.parent) {
      if (ts.isCallExpression(n) && suiteCalls.has(n)) titles.unshift(titleOf(n.arguments[0]))
    }
    facts.marks.push({ titles, first_line: at(stmt), last_line: lineOf(stmt.end), start: stmt.getStart(sf), cases: count })
  }
  facts.tests = facts.registrations.length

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
