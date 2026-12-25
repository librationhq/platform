#!/usr/bin/env python3
"""road/reach.py: which slow test modules a change does not reach, so that one run may leave them to a later one.

    choose(tree, changes, modules, weights) -> (modules to run, modules left out)
    every_module_runs(changes)              -> whether the change's paths alone make every module run; reads no file

One rule for every caller. `modules` are modules of packages/spine/tests that reach no database, `changes` is the list
[(status, path)] road/check-fast reads, `weights` the seconds of tools/suite_weights.tsv. A module is left out only
when it is slow (HEAVY seconds or more; one without a weight is new, and runs) and the change touches none of:
  - its own file, any file whose name its source spells, every file these import, at any remove, with the __init__.py of
    each package on the way (another test module that is only spelled is not followed), and any document or data file
    whose name, alone or at the end of a path, is a string in one of them. An import from packages, road, tools, evals
    or db in the text of a program spells what it names, on however many lines;
  - a folder that one of those files lists, or hands to a program: FOLDERS says which folder. A file that does either
    and has no line there may read anything, so its modules run for EVERY change, until somebody writes down what it
    reads. Two things are noticed, in tests, tools and product code alike: a call of a name of LISTERS (but ast.walk);
    and a string whose first word, or a part of that word between slashes, is a name of PROGRAMS, or that begins with
    git and holds such a name.
A path the change deletes counts like one it edits (a rename is one path deleted and one added): names are looked up
among the files of the tree and the paths of the change. A change to a file of EVERY, a change that is empty or cannot
be read, a file that cannot be read or parsed, and a choice that is empty all run every module.

WHAT IT CANNOT SEE: a folder read by any other call or program, or by one of LISTERS that the code renamed; a second
folder that a file of FOLDERS starts to read (its line speaks for the whole file); a name the program puts together; in
the text of a program, an import that is relative or by a bare name; a program, or any other .py file, that only a
helper's strings name. So it is no proof, and a caller may leave a module out only where a later run, before main, runs
EVERY module: the merge group's own jobs. They must never choose. The caller prints every name left out. Standard
library only."""
import ast, functools, os, posixpath, re

TESTS = "packages/spine/tests"
HEAVY = 5.0
# What every module runs on: the locks, the runner, the shared start of the tests. And all of .github/.
EVERY = frozenset({
    "Dockerfile", "packages/spine/pyproject.toml", "packages/spine/requirements-runtime.txt",
    f"{TESTS}/__init__.py", f"{TESTS}/db_util.py", "road/check-fast", "road/reach.py", "road/requirements.txt",
    "road/suite.py", "road/unittest_receipt.py", "tools/suite_weights.tsv", "web/package-lock.json", "web/package.json",
})
# What a file reads without naming it: the starts of the paths it lists, or that a program it starts reads.
FOLDERS = {
    "evals/statespec_shards.py": (TESTS + "/",),
    "evals/tranche/grade_private_twin.py": ("evals/",),
    "packages/spine/notify/living_candidate.py": (),  # "node" is a word of its answer: it starts no program
    "packages/spine/triage/handoff_fake.py": (),  # only the new, empty folder it is given
    "road/suite.py": (TESTS + "/",),
    f"{TESTS}/corpus_harness.py": ("evals/", f"{TESTS}/corpus/"),
    f"{TESTS}/db_util.py": ("db/migrations/",),
    f"{TESTS}/test_accessibility_pages.py": ("web/",),
    f"{TESTS}/test_accessibility_route_census.py": (),  # only the folders its own cases make
    f"{TESTS}/test_console_panel_sentences.py": ("web/src/console/", "design/console/"),
    f"{TESTS}/test_console_panel_sentences_attack_1175_r2.py": ("web/src/console/", "design/console/"),
    f"{TESTS}/test_gate_shards.py": (TESTS + "/", "db/bootstrap.py"),
    f"{TESTS}/test_keyboard_reach_590_browser.py": ("web/",),
    f"{TESTS}/test_no_silent_training_audit.py": ("evals/",),
    f"{TESTS}/test_sms_adapter.py": (),
    f"{TESTS}/web_marks.py": ("web/",),
}
ROOTS = ("", TESTS, "road", "tools", "evals", "db")  # where an imported name may start: some tests extend sys.path
LOADERS = frozenset({"import_module", "__import__", "run_module"})
LISTERS = frozenset({"copytree", "fwalk", "glob", "iglob", "iter_modules", "iterdir", "listdir", "rglob", "scandir",
                     "walk", "walk_packages"})
PROGRAMS = frozenset({".bin", "grep", "ls-files", "ls-tree", "node", "npm", "npx"})  # .bin: the web's own programs
MODULE = re.compile(r"\b(?:packages|road|tools|evals|db)(?:\.\w+)+")
# `from ... import ...` in a text, and what it names: all that the brackets hold, comments too, or the rest of the line
# and of the next one after a backslash. (?=) only looks at that and does not use it up: the next import is found too.
FROM = re.compile(r"from[\s\\]+((?:packages|road|tools|evals|db)(?:\.\w+)*)[\s\\]+import\b"
                  r"(?=[\s\\]*(\((?:#[^\n]*|[^)#])*|(?:\\\s+|[^\n;#])*))")


def _text(node):
    """The string a node holds, or None: bytes as text, and an f-string whole, with `_` for each value put into it."""
    if isinstance(node, ast.JoinedStr):
        return "".join(_text(part) or "_" for part in node.values)
    value = node.value if isinstance(node, ast.Constant) else None
    return value.decode("latin-1") if isinstance(value, bytes) else value if isinstance(value, str) else None


def _facts(source, here):
    """What a file in the folder `here` holds: (the dotted names it imports, the dotted names its strings hold, its
    strings, whether it lists a folder or starts a program that may)."""
    names, spelled, strings, opens = set(), set(), set(), False
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            up = here.split("/")[:len(here.split("/")) - node.level + 1] if node.level else []
            names |= {".".join([*up, *([node.module] if node.module else []), a.name]) for a in node.names}
        elif isinstance(node, ast.Call):
            called = getattr(node.func, "attr", getattr(node.func, "id", None))
            opens |= called in LISTERS and getattr(getattr(node.func, "value", None), "id", None) != "ast"
            if called in LOADERS and node.args and isinstance(getattr(node.args[0], "value", None), str):
                names.add(node.args[0].value)
        elif (text := _text(node)) is not None:
            strings.add(text)
            words = text.split()
            command = words if words[:1] == ["git"] else words[:1]
            opens |= not PROGRAMS.isdisjoint("/".join(command).split("/"))
            spelled.update(MODULE.findall(text))
            spelled |= {f"{m[1]}.{word}" for m in FROM.finditer(text) for word in re.findall(r"\w+", m[2])}
    return frozenset(names), frozenset(spelled), frozenset(strings), opens


def _reader(tree, changed):
    """-> a function: test module -> (the files it reaches, the starts of the paths it reads without naming them)."""
    @functools.cache
    def there(path):
        return path in changed or os.path.isfile(os.path.join(tree, path))

    def find(name, here):
        """The files of a dotted name, its packages' own among them; or of a program's path."""
        if name.endswith(".py"):
            stems = [posixpath.normpath(posixpath.join(root, name[:-3])) for root in ROOTS]
            return {stem + ".py" for stem in stems if there(stem + ".py")}
        parts = [p for p in name.split(".") if p]
        stems = [posixpath.join(root, *parts[:n]) for root in {here, *ROOTS} for n in range(1, len(parts) + 1)]
        return {f for stem in stems for f in (stem + ".py", stem + "/__init__.py") if there(f)}

    def source(path):
        with open(os.path.join(tree, path), "rb") as fh:
            return fh.read()

    @functools.cache
    def follow(path):
        """-> (the files this one imports and the changed documents and data it names, the programs and modules its
        strings name, the starts of the paths it reads)"""
        if not path.endswith(".py") or not os.path.isfile(os.path.join(tree, path)):
            return set(), set(), ()  # the change deletes it: that it is imported is all there is to know
        here = posixpath.dirname(path)
        names, spelled, strings, opens = _facts(source(path), here)
        bare = {posixpath.basename(text) for text in strings}
        return ({f for name in names for f in find(name, here)}
                | {p for p in changed if not p.endswith(".py") and posixpath.basename(p) in bare},
                {f for name in spelled.union(t for t in strings if t.endswith(".py")) for f in find(name, here)},
                FOLDERS.get(path, ("",) if opens else ()))

    def reached(module):
        own = f"{TESTS}/{module}.py"
        text = source(own)
        todo = {own, *find(f"{TESTS}/{module}".replace("/", "."), TESTS)}
        todo |= {f for f in follow(own)[1] if not posixpath.basename(f).startswith("test_")}  # a program it starts
        seen, starts = todo | {p for p in changed if posixpath.basename(p).encode() in text}, set()
        while todo:
            files, _, read = follow(todo.pop())
            todo |= files - seen
            seen |= files
            starts.update(read)
        return seen, tuple(starts)
    return reached


def every_module_runs(changes):
    """Whether the paths of the change alone make every module run: it is empty or cannot be read, or it touches a
    file of EVERY or of .github/. No file is read, so a job without the product's files can ask this. A False is no
    promise that something is left out: that needs the files, and `choose` reads them. Nor does it speak for road/,
    evals/ or the law: they start the road tests, and `fast` then runs every module. A caller asks for both."""
    try:
        if not isinstance(changes, list) or not all(isinstance(c, (list, tuple)) for c in changes):
            return True
        changed = {path for _status, path in changes}
        return not changed or bool(changed & EVERY) or any(not p.strip() or p.startswith(".github/") for p in changed)
    except Exception:
        return True


def choose(tree, changes, modules, weights):
    """Split `modules` into those to run for this change and those left out; both keep the order given."""
    everything = list(modules), []
    try:
        if every_module_runs(changes):
            return everything
        changed = {path for _status, path in changes}
        reached, left = _reader(tree, changed), set()
        for module in modules:
            if weights.get(module, 0) >= HEAVY:
                files, folders = reached(module)
                if not (changed & files or any(p.startswith(folders) for p in changed)):
                    left.add(module)
    except Exception:  # what cannot be read is not judged: nothing is left out
        return everything
    run = [m for m in modules if m not in left]
    return (run, [m for m in modules if m in left]) if run else everything
