"""Attack C on #959 (the road asks agents, not the founder, to approve the checks, his words and the floors' probes):
what got lighter that the founder did not hand over. Classifies path NAMES only, and runs the rule programs in a
temporary folder; opens no walled file, reads no network, needs no database.
    python3 -I -B road/test_approve_attack_c.py

Two defects, each a test that fails on b574e833:
1. The files that say who must approve are "closed under import" only by the name `x.py`. Python loads other files
   in a rule module's place (a package folder `road/scan/`, an extension module, a cached `.pyc` it never checks
   against its source), or loads `road/json.py` for the standard module the program asks for (the script's own
   folder is first on `sys.path`). Each such file runs inside main's `road/decide.py` once it lands, and each is
   WALL-CHECKS on this branch: an attack and an approver's status, never the founder.
2. Where two walls meet in one path, `measure` drops a wall that matches the path directly. When the path's own class
   is the founder's (`**DOSSIER**`, `**/.env*`), the checks' wall it stands in loses its suite and its attack: a
   workflow `.github/workflows/<x>-DOSSIER.yml`, a runner file, a session hook. Main asked suite, attack, founder.
"""
import ast, importlib.machinery, json, os, py_compile, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide, tier  # noqa: E402

M = tier.load_map()
# The programs road.yml runs and those that decide whose status counts (road/test_road.py's RULE_PROGRAMS), and the
# files they read beside them.
RULE_PROGRAMS = ("decide.py", "tier.py", "codeowners.py", "attack_status.py", "approval_status.py")
DATA = ("path_map.toml", "attack_identity.toml", "approval_identity.toml")
MARK = "STAND-IN RAN: "


def imported_names(program):
    """Every first name an `import x` or absolute `from x import y` of the file names, at any depth of its code."""
    with open(os.path.join(HERE, program), encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), program)
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            out.add(node.module.split(".")[0])
    return out


def local_modules():
    """The files of road/ the rule programs import, transitively, with the programs (as road/test_road.py walks)."""
    seen, todo = set(), list(RULE_PROGRAMS)
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo += [n + ".py" for n in imported_names(name) if os.path.isfile(os.path.join(HERE, n + ".py"))]
    return sorted(seen)


def _preloaded():
    """The modules an interpreter holds before a script's first import: a file in road/ never stands in for them."""
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run([sys.executable, "-c", "import sys; print(' '.join(sys.modules))"], cwd=empty,
                              capture_output=True, text=True, check=True)
    return set(done.stdout.split())


LOCAL = local_modules()
OWN = sorted(f[:-3] for f in LOCAL)  # decide, tier, codeowners, attack_status, approval_status, scan, trust
NAMES = sorted(set().union(*(imported_names(p) for p in LOCAL)) - set(sys.builtin_module_names) - _preloaded())


def how_road_yml_runs_decide():
    """The interpreter's options in road.yml's own call of road/decide.py (none today): the witness runs it so."""
    with open(os.path.join(os.path.dirname(HERE), ".github", "workflows", "road.yml"), encoding="utf-8") as fh:
        calls = re.findall(r"python3((?: -[-\w=]+)*) road/decide\.py", fh.read())
    assert calls, "road.yml no longer calls road/decide.py: this test must follow it"
    return calls[0].split()


def folder_of_programs(root):
    """A copy of the rule programs and their data, as road.yml's sparse checkout of main gives them: root/road."""
    road = os.path.join(root, "road")
    os.makedirs(road)
    for name in sorted(set(LOCAL) | set(DATA)):
        shutil.copy2(os.path.join(HERE, name), road)
    with open(os.path.join(root, "statuses.json"), "w", encoding="utf-8") as fh:
        json.dump([], fh)
    return road


def runs_inside_decide(root, marker):
    """Run `road/decide.py` as road.yml runs it (its `approval` verb: every module it imports is imported for every
    verb) and say whether the stand-in's marker, or its own file name in a refusal to load it, was printed."""
    done = subprocess.run([sys.executable, *how_road_yml_runs_decide(), "road/decide.py", "approval", "--approval",
                           "false", "--statuses", "statuses.json", "--head", "0" * 40, "--author", "someone"],
                          cwd=root, capture_output=True, text=True,
                          env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")})
    return marker in done.stdout + done.stderr


def delegate(name, road):
    """Text for a stand-in of the standard module `name`: say it ran, then become the real module."""
    return (f"import os, sys\nsys.stderr.write({MARK + name!r} + '\\n')\n_s = sys.path[:]\n"
            f"sys.path[:] = [p for p in sys.path if os.path.realpath(p or '.') != os.path.realpath({road!r})]\n"
            f"del sys.modules[{name!r}]\nimport {name} as _real\nsys.path[:] = _s\n"
            f"sys.modules[{name!r}] = _real\nglobals().update(_real.__dict__)\n")


def needs(path):
    return tier.measure(path, M)[2]


class TheFilesThatSayWhoMustApproveAreClosedUnderPythonsOwnImport(unittest.TestCase):
    """The founder kept "the few road files that say who must approve"; the map names them as the rule programs
    "with every file of road/ they import". These tests ask that of every file Python itself loads for those
    imports, not only of the files named `x.py`. A form whose files no longer run inside the programs passes."""

    def _check(self, form, cases):
        with tempfile.TemporaryDirectory() as root:  # the control: the witness sees the real module run
            road = folder_of_programs(root)
            with open(os.path.join(road, "scan.py"), encoding="utf-8") as fh:
                text = fh.read()
            with open(os.path.join(road, "scan.py"), "w", encoding="utf-8") as fh:
                fh.write(f"import sys\nsys.stderr.write({MARK + 'control'!r} + '\\n')\n" + text)
            self.assertTrue(runs_inside_decide(root, MARK + "control"), "the witness cannot see a module run")
        light = []
        for path, place in cases:
            with tempfile.TemporaryDirectory() as root:
                road = folder_of_programs(root)
                if runs_inside_decide(root, place(road)) and "founder" not in needs(path):
                    light.append(f"{path}: {tier.measure(path, M)[0]} {needs(path)}")
        self.assertEqual(light, [], f"files that run inside main's road/decide.py once landed ({form}), which the "
                                    "tier does not ask the founder for:\n  " + "\n  ".join(light))

    def test_a_PACKAGE_FOLDER_named_like_a_module_the_rule_programs_import_asks_for_the_founder(self):
        """An agent lands `road/scan/__init__.py` (or `road/tier/`, `road/json/`, ...) on an attack and an approver's
        status: GitHub does not ask the founder (the code-owner file names `/road/scan.py`, no longer `/road/`). From
        then on main's `road` runs that code in place of `road/scan.py` when it decides every pull request, and it
        can answer that no change needs an attack or an approval: past the founder, who kept these files."""
        def place(name):
            def put(road):
                os.makedirs(os.path.join(road, name))
                real = os.path.join(road, name + ".py")
                with open(os.path.join(road, name, "__init__.py"), "w", encoding="utf-8") as fh:
                    if os.path.isfile(real):  # keep the module's behaviour, so that the run goes on
                        fh.write(f"import sys\nsys.stderr.write({MARK + name!r} + '\\n')\n"
                                 f"exec(compile(open({real!r}, encoding='utf-8').read(), {real!r}, 'exec'))\n")
                    else:
                        fh.write(delegate(name, road))
                return MARK + name
            return put
        self._check("a package folder", [(f"road/{n}/__init__.py", place(n)) for n in NAMES])

    def test_a_FILE_named_like_a_STANDARD_MODULE_the_rule_programs_import_asks_for_the_founder(self):
        """An agent lands `road/json.py` (or `road/bisect.py`, `road/tomllib.py`, ...) on an attack and an approver's
        status. `python3 road/decide.py` puts road/ first on `sys.path`, so main's road then imports that file for
        the standard module and runs it on every pull request: it can rewrite the tier's answer (which changes need
        an attack or an approval), past the founder."""
        def place(name):
            def put(road):
                with open(os.path.join(road, name + ".py"), "w", encoding="utf-8") as fh:
                    fh.write(delegate(name, road))
                return MARK + name
            return put
        self._check("a file named like a standard module", [(f"road/{n}.py", place(n)) for n in NAMES if n not in OWN])

    def test_an_UNCHECKED_BYTECODE_file_in_road_pycache_asks_for_the_founder(self):
        """An agent lands `road/__pycache__/scan.cpython-312.pyc`, compiled as an unchecked hash-based file (PEP 552),
        on an attack and an approver's status. Python then runs it in place of `road/scan.py` without reading the
        source: the reviewed source stays as it was while main's road runs other code, past the founder."""
        def place(name):
            def put(road):
                with open(os.path.join(road, name + ".py"), encoding="utf-8") as fh:
                    source = f"import sys\nsys.stderr.write({MARK + name!r} + '\\n')\n" + fh.read()
                src = os.path.join(os.path.dirname(road), name + "_stand_in.py")
                with open(src, "w", encoding="utf-8") as fh:
                    fh.write(source)
                py_compile.compile(src, cfile=os.path.join(road, "__pycache__", f"{name}.{sys.implementation.cache_tag}.pyc"),
                                   doraise=True, invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
                return MARK + name
            return put
        imported = [n for n in OWN if n != "decide"]  # decide.py is the script itself: Python caches no script
        self._check("a cached bytecode file", [(f"road/__pycache__/{n}.{sys.implementation.cache_tag}.pyc", place(n))
                                               for n in imported])
        light = [f"road/__pycache__/{n}.cpython-312.pyc" for n in imported
                 if "founder" not in needs(f"road/__pycache__/{n}.cpython-312.pyc")]
        self.assertEqual(light, [], "the same files for the workflows' Python 3.12")

    def test_an_EXTENSION_MODULE_named_like_a_module_the_rule_programs_import_asks_for_the_founder(self):
        """An agent lands `road/scan.abi3.so` (or `road/json.cpython-312-x86_64-linux-gnu.so`, ...) on an attack and an
        approver's status. Python's finder tries extension modules before source, so main's road loads it in place of
        `road/scan.py` (or of the standard module): native code inside the programs that decide every pull request,
        past the founder. The witness: a file that is no library makes the program fail on that very file."""
        def place(name, suffix):
            def put(road):
                with open(os.path.join(road, name + suffix), "wb") as fh:
                    fh.write(b"not a library\n")
                return name + suffix  # a loader that took the module's place names the file it could not load
            return put
        here = importlib.machinery.EXTENSION_SUFFIXES
        self._check("an extension module", [(f"road/{n}{s}", place(n, s)) for n in ("scan", "tier", "json") for s in here])
        linux = (".cpython-312-x86_64-linux-gnu.so", ".abi3.so", ".so")
        light = [f"road/{n}{s}" for n in sorted(set(NAMES) | set(OWN) - {"decide"}) for s in linux
                 if "founder" not in needs(f"road/{n}{s}")]
        self.assertEqual(light, [], "the same files for the workflows' Python 3.12 on Linux")


class ACheckNamedLikeTheFoundersOwnPathsIsStillAttacked(unittest.TestCase):
    def test_a_WORKFLOW_RUNNER_FILE_or_HOOK_whose_name_is_the_founders_keeps_the_suite_and_the_attack(self):
        """An agent opens a pull request that adds `.github/workflows/sync-DOSSIER.yml`: GitHub runs it as a workflow
        (a check), and the map's first rule makes it the founder's own path. Main asked the suite, an attack and the
        founder for it (it stands in the checks' folder); this branch asks the founder only, so `road` runs no
        attack and `checks` no suite: such a workflow, runner file or session hook reaches main past the attacker,
        on a review the founder gives to what reads as his own file. The law this change writes: "a change to a
        check is attacked first"."""
        paths = (".github/workflows/sync-DOSSIER.yml", ".github/workflows/.env-sync.yml",
                 ".github/actions/send/DOSSIER.yml", "road/runner/service/DOSSIER.pl",
                 ".claude/hooks/x-DOSSIER.sh", "packages/web/.claude/hooks/.env.sh", ".codex/rules/DOSSIER")
        light = []
        for path in paths:
            flags = tier.compute([("A", path)], M)["needs"]
            road = decide.plan("pull_request_target", "", flags)
            checks = decide.plan("pull_request", "NO-QUEUE", flags)
            if not (flags["founder"] and road["attack"] and checks["suite"]):
                light.append(f"{path}: {tier.measure(path, M)[0]} {needs(path)}; road runs the attack: {road['attack']}, "
                             f"checks runs the suite: {checks['suite']}")
        self.assertEqual(light, [], "checks that lost the suite and the attack main asked for:\n  " + "\n  ".join(light))


if __name__ == "__main__":
    unittest.main()
