#!/usr/bin/env python3
"""Adversarial witness for PR #2709 @ efa6bb0028aafc120e4259f2ebbb847621648d35 (Ruling 9 V1).

Proves four blocking fail-open bypass classes in `road/suite.py`'s `needs_web_deps` AST analyzer
and transitive walk, which `.github/workflows/checks.yml` uses to gate `npm ci` (`web/node_modules`)
in every `suite` shard:
  1. Cross-file subprocess/which wrappers, shared path/binary helpers, and aliased call sites.
  2. Enclosing package `__init__.py` files (`packages/`, `packages/spine/`, `packages/spine/tests/`)
     executed by `python3 -m unittest` before test module import (including symlink escapes).
  3. Transitive execution & dynamic imports: `sys.executable -m`/`-c`, chained `Path` variables,
     command lists containing `Path` calls, `parents[1]` / `cwd=` script launches,
     `importlib.import_module(..., package=__package__)`, unresolvable dynamic imports,
     `SourceFileLoader`, `__import__`, and `sys.path.insert`.
  4. Shipping `vite` binary (`web/package.json`), stdlib `os.posix_spawn*`/`os.execl*`,
     `os.path.join(str(WEB_DIR), "package.json")`, `f"env node ..."` shell commands, and
     instance-attribute web paths (`self.console_dir` / `self.web_dir`).

Standalone, stdlib-only, fictional data only. Run:
    python3 -B -W error::DeprecationWarning -W error::ResourceWarning road/test_attack_2709_efa6bb00_v1.py
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import suite  # noqa: E402


def _put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = os.path.realpath(self._tmp.name)
        _put(self.root, "packages/__init__.py", "")
        _put(self.root, "packages/spine/__init__.py", "")
        _put(self.root, "packages/spine/tests/__init__.py", "")
        _put(self.root, "tools/__init__.py", "")
        _put(
            self.root,
            "tools/web_helper.py",
            "import subprocess\ndef run():\n    subprocess.run(['node', '-e', '1'])\n",
        )
        _put(self.root, "tools/pure_helper.py", "VALUE = 'fictional-pure'\n")
        _put(self.root, "packages/spine/web_bridge.py", "P = 'web/node_modules/typescript'\n")
        _put(self.root, "packages/spine/pure_bridge.py", "VALUE = 1\n")

    def add_test(self, name, text):
        return _put(self.root, f"{suite.TESTS}/{name}.py", text)


class Finding1CrossFileAndAliasedWebInvocation(_Base):
    """FINDING 1: cross-file subprocess/which wrappers, shared path/binary constants, and aliased calls."""

    def test_cross_file_wrappers_shared_constants_and_aliases_require_web_deps(self):
        _put(
            self.root,
            f"{suite.TESTS}/proc_helper.py",
            "import subprocess\n"
            "def run_cmd(argv, cwd=None):\n"
            "    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, check=True)\n",
        )
        _put(
            self.root,
            f"{suite.TESTS}/which_helper.py",
            "import shutil\ndef find_tool(name):\n    return shutil.which(name)\n",
        )
        _put(
            self.root,
            f"{suite.TESTS}/console_paths.py",
            "from pathlib import Path\n"
            "CONSOLE_ROOT = Path(__file__).resolve().parents[3] / 'web'\n"
            "RUNNER_BIN = 'node'\n",
        )
        positives = {
            "test_xfile_subproc_npx": (
                "from packages.spine.tests.proc_helper import run_cmd\n"
                "def test_tc():\n    run_cmd(['npx', 'tsc', '--noEmit'])\n"
            ),
            "test_xfile_subproc_mjs": (
                "from packages.spine.tests.proc_helper import run_cmd\n"
                "def test_m():\n    run_cmd(['node', 'tools/check.mjs'])\n"
            ),
            "test_xfile_subproc_cwd": (
                "from packages.spine.tests.proc_helper import run_cmd\n"
                "def test_c():\n    run_cmd(['npm', 'run', 'build'], cwd='web')\n"
            ),
            "test_xfile_which": (
                "from packages.spine.tests.which_helper import find_tool\n"
                "def test_w():\n    find_tool('node')\n"
            ),
            "test_xfile_const_subproc": (
                "import subprocess\n"
                "from packages.spine.tests.console_paths import CONSOLE_ROOT, RUNNER_BIN\n"
                "def test_r():\n    subprocess.run([RUNNER_BIN, '-v'], cwd=CONSOLE_ROOT)\n"
            ),
            "test_xfile_const_join": (
                "from packages.spine.tests.console_paths import CONSOLE_ROOT\n"
                "def test_p():\n    return (CONSOLE_ROOT / 'package.json').read_text()\n"
            ),
            "test_alias_subproc_import": (
                "from subprocess import run as _run\n"
                "def test_a():\n    _run(['node', '-e', '1'])\n"
            ),
            "test_alias_subproc_var": (
                "import subprocess\nexec_cmd = subprocess.run\n"
                "def test_a():\n    exec_cmd(['node', '-e', '1'])\n"
            ),
            "test_alias_which": (
                "from shutil import which as find_bin\n"
                "def test_a():\n    find_bin('node')\n"
            ),
        }
        negatives = {
            "test_xfile_pure_git": (
                "from packages.spine.tests.proc_helper import run_cmd\n"
                "def test_g():\n    run_cmd(['git', 'status'])\n"
            ),
        }
        for name, body in {**positives, **negatives}.items():
            self.add_test(name, body)

        for name in positives:
            with self.subTest(positive=name):
                self.assertTrue(
                    suite.needs_web_deps(self.root, [name]),
                    f"{name} invokes web tooling/paths across helper or alias but needs_web_deps returned False",
                )
        for name in negatives:
            with self.subTest(negative=name):
                self.assertFalse(suite.needs_web_deps(self.root, [name]), name)

    def test_cli_needs_web_deps_writes_true_for_wrapper_shard(self):
        sub = os.path.join(self.root, "cli_shard")
        _put(sub, "packages/__init__.py", "")
        _put(sub, "packages/spine/__init__.py", "")
        _put(sub, "packages/spine/tests/__init__.py", "")
        _put(
            sub,
            f"{suite.TESTS}/proc_helper.py",
            "import subprocess\ndef run_cmd(argv):\n    return subprocess.run(argv, check=True)\n",
        )
        _put(
            sub,
            f"{suite.TESTS}/test_console_check.py",
            "from packages.spine.tests.proc_helper import run_cmd\n"
            "def test_tc():\n    run_cmd(['npx', 'tsc', '--noEmit'])\n",
        )
        weights_file = _put(self.root, "weights.tsv", "test_console_check\t5.0\n")
        gh_out = os.path.join(self.root, "gh_output.txt")
        with patch.object(suite, "WEIGHTS", weights_file), patch.dict(os.environ, {"GITHUB_OUTPUT": gh_out}):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                rc = suite.main(["needs-web-deps", "--tree", sub, "--job", "1/1", "--workers", "1"])
        self.assertEqual(rc, 0)
        self.assertEqual(out.getvalue(), "true\n")
        with open(gh_out, encoding="utf-8") as fh:
            self.assertEqual(fh.read().splitlines(), ["needed=true"])


class Finding2EnclosingPackageInitWalk(unittest.TestCase):
    """FINDING 2: enclosing package `__init__.py` files executed by `python3 -m unittest`."""

    def test_enclosing_init_web_deps_syntax_error_and_symlink_escape_fail_closed(self):
        for init_rel in (
            "packages/spine/tests/__init__.py",
            "packages/spine/__init__.py",
            "packages/__init__.py",
        ):
            with self.subTest(web_dep_in=init_rel), tempfile.TemporaryDirectory() as tmp:
                tree = os.path.realpath(tmp)
                _put(tree, "packages/__init__.py", "")
                _put(tree, "packages/spine/__init__.py", "")
                _put(tree, "packages/spine/tests/__init__.py", "")
                _put(tree, init_rel, "import subprocess\nsubprocess.run(['node', '-e', '1'])\n")
                _put(tree, f"{suite.TESTS}/test_plain.py", "X = 1\n")
                self.assertTrue(
                    suite.needs_web_deps(tree, ["test_plain"]),
                    f"web dep in enclosing {init_rel} bypassed needs_web_deps",
                )

        with self.subTest(case="syntax_error_init"), tempfile.TemporaryDirectory() as tmp:
            tree = os.path.realpath(tmp)
            _put(tree, "packages/__init__.py", "")
            _put(tree, "packages/spine/__init__.py", "")
            _put(tree, "packages/spine/tests/__init__.py", "def broken(:\n")
            _put(tree, f"{suite.TESTS}/test_plain.py", "X = 1\n")
            self.assertTrue(
                suite.needs_web_deps(tree, ["test_plain"]),
                "syntax error in packages/spine/tests/__init__.py failed open",
            )

        with self.subTest(case="symlink_escape_init"), tempfile.TemporaryDirectory() as tmp, \
                tempfile.TemporaryDirectory() as outside:
            tree = os.path.realpath(tmp)
            escaped = _put(os.path.realpath(outside), "escaped_init.py", "X = 1\n")
            _put(tree, "packages/__init__.py", "")
            _put(tree, "packages/spine/__init__.py", "")
            os.makedirs(os.path.join(tree, suite.TESTS), exist_ok=True)
            os.symlink(escaped, os.path.join(tree, suite.TESTS, "__init__.py"))
            _put(tree, f"{suite.TESTS}/test_plain.py", "X = 1\n")
            self.assertTrue(
                suite.needs_web_deps(tree, ["test_plain"]),
                "symlink-escaped packages/spine/tests/__init__.py failed open",
            )

        # Negative control: clean enclosing __init__.py files stay False.
        with self.subTest(case="clean_init_negative_control"), tempfile.TemporaryDirectory() as tmp:
            tree = os.path.realpath(tmp)
            _put(tree, "packages/__init__.py", "")
            _put(tree, "packages/spine/__init__.py", "")
            _put(tree, "packages/spine/tests/__init__.py", "'''guard only'''\n")
            _put(tree, f"{suite.TESTS}/test_plain.py", "X = 1\n")
            self.assertFalse(suite.needs_web_deps(tree, ["test_plain"]))


class Finding3TransitiveScriptAndDynamicImports(_Base):
    """FINDING 3: python -m/-c, chained paths, cwd scripts, __package__ dynamic imports, sys.path."""

    def test_transitive_script_and_dynamic_import_bypasses(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        escaped = _put(os.path.realpath(outside.name), "escaped.py", "X = 1\n")
        os.symlink(escaped, os.path.join(self.root, "tools", "escaped.py"))

        positives = {
            "test_py_minus_m": (
                "import subprocess, sys\n"
                "def test_m():\n    subprocess.run([sys.executable, '-m', 'tools.web_helper'])\n"
            ),
            "test_py_minus_c": (
                "import subprocess, sys\n"
                "def test_c():\n    subprocess.run([sys.executable, '-c', 'import tools.web_helper; tools.web_helper.run()'])\n"
            ),
            "test_chained_path_var": (
                "from pathlib import Path\nimport subprocess, sys\n"
                "ROOT = Path(__file__).resolve().parents[3]\n"
                "TOOLS = ROOT / 'tools'\n"
                "SCRIPT = TOOLS / 'web_helper.py'\n"
                "def test_s():\n    subprocess.run([sys.executable, str(SCRIPT)])\n"
            ),
            "test_chained_symlink_escape": (
                "from pathlib import Path\nimport subprocess, sys\n"
                "TOOLS = Path('tools')\n"
                "SCRIPT = TOOLS / 'escaped.py'\n"
                "def test_s():\n    subprocess.run([sys.executable, str(SCRIPT)])\n"
            ),
            "test_cmd_list_with_path": (
                "from pathlib import Path\nimport subprocess, sys\n"
                "CMD = [sys.executable, str(Path('tools') / 'web_helper.py')]\n"
                "def test_s():\n    subprocess.run(CMD, check=True)\n"
            ),
            "test_parents1_script": (
                "from pathlib import Path\nimport subprocess, sys\n"
                "SCRIPT = Path(__file__).resolve().parents[1] / 'web_bridge.py'\n"
                "def test_s():\n    subprocess.run([sys.executable, str(SCRIPT)])\n"
            ),
            "test_script_with_cwd": (
                "import subprocess, sys\n"
                "def test_s():\n    subprocess.run([sys.executable, 'web_helper.py'], cwd='tools')\n"
            ),
            "test_dyn_dunder_package_kw": (
                "import importlib\n"
                "def test_d():\n    importlib.import_module('..web_bridge', package=__package__)\n"
            ),
            "test_dyn_dunder_package_pos": (
                "import importlib\n"
                "def test_d():\n    importlib.import_module('..web_bridge', __package__)\n"
            ),
            "test_dyn_fstring_fail_closed": (
                "import importlib\nNAME = 'web_helper'\n"
                "def test_d():\n    importlib.import_module(f'tools.{NAME}')\n"
            ),
            "test_source_file_loader": (
                "import importlib.machinery\n"
                "loader = importlib.machinery.SourceFileLoader('wh', 'tools/web_helper.py')\n"
            ),
            "test_dunder_import": (
                "def test_d():\n    __import__('tools.web_helper')\n"
            ),
            "test_sys_path_insert": (
                "import sys\nfrom pathlib import Path\n"
                "sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools'))\n"
                "import web_helper\n"
            ),
        }
        negatives = {
            "test_py_minus_m_pure": (
                "import subprocess, sys\n"
                "def test_m():\n    subprocess.run([sys.executable, '-m', 'tools.pure_helper'])\n"
            ),
            "test_script_with_cwd_pure": (
                "import subprocess, sys\n"
                "def test_s():\n    subprocess.run([sys.executable, 'pure_helper.py'], cwd='tools')\n"
            ),
            "test_dyn_dunder_package_pure": (
                "import importlib\n"
                "def test_d():\n    importlib.import_module('..pure_bridge', package=__package__)\n"
            ),
        }
        for name, body in {**positives, **negatives}.items():
            self.add_test(name, body)

        for name in positives:
            with self.subTest(positive=name):
                self.assertTrue(
                    suite.needs_web_deps(self.root, [name]),
                    f"{name} executes or imports web-dependent/escaped code but needs_web_deps returned False",
                )
        for name in negatives:
            with self.subTest(negative=name):
                self.assertFalse(suite.needs_web_deps(self.root, [name]), name)


class Finding4MissingViteSpawnApisAndPathForms(_Base):
    """FINDING 4: shipping vite binary, os.posix_spawn*/os.execl*, str(Path), f-strings, attr paths."""

    def test_vite_spawn_apis_and_path_expressions(self):
        positives = {
            "test_vite_subproc": "import subprocess\ndef test_v():\n    subprocess.run(['vite', 'build'])\n",
            "test_vite_which": "import shutil\ndef test_v():\n    shutil.which('vite')\n",
            "test_posix_spawnp": (
                "import os\ndef test_p():\n    os.posix_spawnp('node', ['node', '-e', '1'], os.environ)\n"
            ),
            "test_execlp": "import os\ndef test_p():\n    os.execlp('node', 'node', '-e', '1')\n",
            "test_os_join_str_web": (
                "import os\nfrom pathlib import Path\n"
                "WEB_DIR = Path(__file__).resolve().parents[3] / 'web'\n"
                "P = os.path.join(str(WEB_DIR), 'package.json')\n"
            ),
            "test_fstring_env_node": (
                "import subprocess\nARG = '1'\nCMD = f'env node -e {ARG}'\n"
                "def test_f():\n    subprocess.run(CMD, shell=True)\n"
            ),
            "test_attr_web_dir_cwd": (
                "import subprocess\nfrom pathlib import Path\n"
                "class T:\n    def f(self):\n        self.web_dir = Path('web')\n"
                "        subprocess.run(['vite', 'build'], cwd=self.web_dir)\n"
            ),
            "test_attr_console_dir_pkg": (
                "from pathlib import Path\n"
                "class T:\n    def f(self):\n        self.console_dir = Path('web')\n"
                "        return self.console_dir / 'package.json'\n"
            ),
        }
        negatives = {
            "test_plain_git_and_vendor": (
                "import subprocess\n_VENDOR = frozenset({'node_modules', 'dist'})\n"
                "def test_g():\n    subprocess.run(['git', 'status'])\n"
            ),
            "test_non_web_join": (
                "import os\nfrom pathlib import Path\n"
                "OTHER = Path('docs')\nP = os.path.join(str(OTHER), 'package.json')\n"
            ),
        }
        for name, body in {**positives, **negatives}.items():
            self.add_test(name, body)

        for name in positives:
            with self.subTest(positive=name):
                self.assertTrue(
                    suite.needs_web_deps(self.root, [name]),
                    f"{name} invokes vite/node or reads web manifest but needs_web_deps returned False",
                )
        for name in negatives:
            with self.subTest(negative=name):
                self.assertFalse(suite.needs_web_deps(self.root, [name]), name)


if __name__ == "__main__":
    unittest.main()
