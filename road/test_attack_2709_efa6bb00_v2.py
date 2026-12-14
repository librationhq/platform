#!/usr/bin/env python3
"""Adversarial attack witness for PR #2709 (head efa6bb0028aafc120e4259f2ebbb847621648d35).

Exercises `road/suite.py` (`needs_web_deps` / `needs-web-deps` CLI) on fictional temporary
trees only (stdlib only, no network, no Docker, no real Node execution).

Three blocking fail-open defect classes in the `needs-web-deps` gate that cause
`.github/workflows/checks.yml` to skip `npm ci` (`web/node_modules`) for a suite shard
whose tests invoke Node/web tooling or read web toolchain files:

  1. Cross-file subprocess/which wrappers and shared web-path helpers: per-file
     `(has_dynamic_subproc or has_which) and has_web_bin` and single-file `str_vars` miss
     tests calling an imported subprocess/which wrapper with a web binary or joining a
     shared web directory constant not named `*web*`.
  2. In-repo dependency walk gaps: `sys.path.insert` imports (used by repo tests),
     `importlib.import_module('.mod', __package__)`, dynamic/builtin loaders
     (`__import__`, `SourceFileLoader`, variable/f-string `import_module`), subprocess
     Python execution via `-m`, `cwd=`, or 2-step `Path`, enclosing package `__init__.py`
     and `from .. import sym`, and in-tree symlink relative imports.
  3. Single-file AST blind spots: missing stdlib process spawners (`subprocess.getoutput`,
     `subprocess.getstatusoutput`, `os.spawnlp`, `os.posix_spawnp`, `pty.spawn`), aliased
     imports/bindings (`from subprocess import run as ...`, `from shutil import which as ...`,
     `from os.path import join as ...`, `from importlib import import_module as ...`),
     the `vite` binary, shell-prefixed/quoted commands passed to a local subprocess helper,
     and split/starred/f-string/attribute/multi-step `web/` path joins.
"""
import contextlib
import io
import os
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import suite  # noqa: E402


def _put(root: pathlib.Path, rel: str, text: str = "") -> pathlib.Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _TreeCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = pathlib.Path(self._tmp.name).resolve()

    def put(self, rel: str, text: str = "") -> pathlib.Path:
        return _put(self.root, rel, text)

    def put_test(self, name: str, text: str) -> pathlib.Path:
        return self.put(f"{suite.TESTS}/{name}.py", text)


class Finding1CrossFileWrappersAndPaths(_TreeCase):
    def test_cross_file_subprocess_and_which_wrapper_detects_web_binary(self):
        self.put(
            "tools/cmd_helper.py",
            "import shutil, subprocess\n"
            "def run_tool(name, args):\n"
            "    exe = shutil.which(name)\n"
            "    return subprocess.run([exe, *args])\n",
        )
        self.put_test(
            "test_cross_node",
            "from tools.cmd_helper import run_tool\n"
            "def f():\n"
            "    return run_tool('node', ['-e', '1'])\n",
        )
        self.put_test(
            "test_cross_npx",
            "from tools.cmd_helper import run_tool\n"
            "def f():\n"
            "    return run_tool('npx', ['vitest', 'run'])\n",
        )
        for mod in ("test_cross_node", "test_cross_npx"):
            with self.subTest(module=mod):
                self.assertTrue(suite.needs_web_deps(str(self.root), [mod]))

    def test_cross_file_shared_web_dir_path_and_cwd_detects_web_deps(self):
        self.put("packages/__init__.py", "")
        self.put("packages/spine/__init__.py", "")
        self.put("packages/spine/tests/__init__.py", "")
        self.put(
            "packages/spine/tests/paths_helper.py",
            "from pathlib import Path\n"
            "CONSOLE_ROOT = Path(__file__).resolve().parents[3] / 'web'\n",
        )
        self.put_test(
            "test_shared_pkg",
            "from packages.spine.tests.paths_helper import CONSOLE_ROOT\n"
            "PKG = CONSOLE_ROOT / 'package.json'\n",
        )
        self.put_test(
            "test_shared_cwd",
            "import subprocess\n"
            "from packages.spine.tests.paths_helper import CONSOLE_ROOT\n"
            "def f():\n"
            "    return subprocess.run(['sh', '-c', 'echo check'], cwd=CONSOLE_ROOT)\n",
        )
        for mod in ("test_shared_pkg", "test_shared_cwd"):
            with self.subTest(module=mod):
                self.assertTrue(suite.needs_web_deps(str(self.root), [mod]))

    def test_cli_needs_web_deps_emits_true_for_cross_file_web_shard(self):
        self.put(
            "tools/cmd_helper.py",
            "import subprocess\n"
            "def run_cmd(argv):\n"
            "    return subprocess.run(argv)\n",
        )
        self.put_test(
            "test_cli_cross_web",
            "from tools.cmd_helper import run_cmd\n"
            "def f():\n"
            "    return run_cmd(['npx', 'vitest', 'run'])\n",
        )
        weights = self.put("weights.tsv", "test_cli_cross_web\t10.0\n")
        gh_out = self.root / "gh_output.txt"
        with patch.object(suite, "WEIGHTS", str(weights)), \
                patch.dict(os.environ, {"GITHUB_OUTPUT": str(gh_out)}):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                rc = suite.main(["needs-web-deps", "--tree", str(self.root), "--job", "1/1", "--workers", "4"])
        self.assertEqual(rc, 0)
        self.assertEqual(out.getvalue().strip(), "true")
        self.assertEqual(gh_out.read_text(encoding="utf-8").splitlines(), ["needed=true"])


class Finding2InRepoDependencyWalkGaps(_TreeCase):
    def setUp(self):
        super().setUp()
        self.put("packages/__init__.py", "")
        self.put("packages/spine/__init__.py", "")
        self.put("packages/spine/tests/__init__.py", "")
        self.put(
            "tools/web_helper.py",
            "import subprocess\n"
            "def check():\n"
            "    return subprocess.run(['node', '-e', '1'])\n",
        )
        self.put(
            "evals/web_gate.py",
            "import subprocess\n"
            "def run():\n"
            "    return subprocess.run(['npx', 'vitest', 'run'])\n",
        )
        self.put(
            "packages/spine/tests/web_local.py",
            "import shutil\n"
            "NODE = shutil.which('node')\n",
        )

    def test_sys_path_insert_import_walks_in_repo_helper(self):
        self.put_test(
            "test_sys_path_evals",
            "import pathlib, sys\n"
            "REPO = pathlib.Path(__file__).resolve().parents[3]\n"
            "sys.path.insert(0, str(REPO / 'evals'))\n"
            "import web_gate\n",
        )
        self.assertTrue(suite.needs_web_deps(str(self.root), ["test_sys_path_evals"]))

    def test_dynamic_and_builtin_imports_resolve_or_fail_closed(self):
        cases = {
            "test_dyn_dunder_package": (
                "import importlib\n"
                "MOD = importlib.import_module('.web_local', __package__)\n"
            ),
            "test_dyn_param": (
                "import importlib\n"
                "def load(name):\n"
                "    return importlib.import_module(name)\n"
                "MOD = load('tools.web_helper')\n"
            ),
            "test_dyn_fstring": (
                "import importlib\n"
                "PKG = 'tools'\n"
                "MOD = importlib.import_module(f'{PKG}.web_helper')\n"
            ),
            "test_builtin_import": (
                "MOD = __import__('tools.web_helper', fromlist=['check'])\n"
            ),
            "test_source_file_loader": (
                "import importlib.machinery, importlib.util\n"
                "loader = importlib.machinery.SourceFileLoader('wh', 'tools/web_helper.py')\n"
                "spec = importlib.util.spec_from_loader('wh', loader)\n"
            ),
        }
        for name, src in cases.items():
            self.put_test(name, src)
            with self.subTest(module=name):
                self.assertTrue(suite.needs_web_deps(str(self.root), [name]))

    def test_subprocess_python_dash_m_cwd_and_two_step_path(self):
        cases = {
            "test_python_dash_m": (
                "import subprocess, sys\n"
                "def f():\n"
                "    subprocess.run([sys.executable, '-m', 'tools.web_helper'])\n"
            ),
            "test_python_cwd": (
                "import subprocess, sys\n"
                "def f():\n"
                "    subprocess.run([sys.executable, 'web_helper.py'], cwd='tools')\n"
            ),
            "test_python_two_step_path": (
                "from pathlib import Path\n"
                "import subprocess, sys\n"
                "REPO = Path(__file__).resolve().parents[3]\n"
                "TOOLS = REPO / 'tools'\n"
                "SCRIPT = TOOLS / 'web_helper.py'\n"
                "def f():\n"
                "    subprocess.run([sys.executable, str(SCRIPT)])\n"
            ),
        }
        for name, src in cases.items():
            self.put_test(name, src)
            with self.subTest(module=name):
                self.assertTrue(suite.needs_web_deps(str(self.root), [name]))

    def test_package_init_and_relative_parent_init_and_intree_symlink(self):
        with self.subTest(case="enclosing_tests_init"):
            sub = self.root / "case_init"
            _put(sub, "packages/__init__.py", "")
            _put(sub, "packages/spine/__init__.py", "")
            _put(sub, "packages/spine/tests/web_local.py", "import shutil\nNODE = shutil.which('node')\n")
            _put(sub, "packages/spine/tests/__init__.py", "from . import web_local\n")
            _put(sub, "packages/spine/tests/test_plain_under_web_init.py", "X = 1\n")
            self.assertTrue(suite.needs_web_deps(str(sub), ["test_plain_under_web_init"]))

        with self.subTest(case="relative_parent_init_symbol"):
            sub = self.root / "case_parent_init"
            _put(sub, "packages/__init__.py", "")
            _put(sub, "packages/spine/web_bridge.py", "TS = 'web/node_modules/typescript'\n")
            _put(sub, "packages/spine/__init__.py", "from .web_bridge import TS\n")
            _put(sub, "packages/spine/tests/__init__.py", "")
            _put(sub, "packages/spine/tests/test_rel_parent_init_symbol.py", "from .. import TS\n")
            self.assertTrue(suite.needs_web_deps(str(sub), ["test_rel_parent_init_symbol"]))

        with self.subTest(case="intree_symlink_relative_import"):
            sub = self.root / "case_symlink_rel"
            _put(sub, "packages/__init__.py", "")
            _put(sub, "packages/spine/__init__.py", "")
            _put(sub, "packages/spine/tests/__init__.py", "")
            _put(sub, "packages/spine/tests/web_local.py", "TS = 'web/node_modules/typescript'\n")
            _put(sub, "tools/sym_target.py", "from . import web_local\n")
            os.symlink(
                sub / "tools/sym_target.py",
                sub / "packages/spine/tests/test_sym_rel.py",
            )
            self.assertTrue(suite.needs_web_deps(str(sub), ["test_sym_rel"]))


class Finding3SingleFileAstBlindSpots(_TreeCase):
    def setUp(self):
        super().setUp()
        self.put("tools/web_helper.py", "import subprocess\ndef check(): subprocess.run(['node', '-e', '1'])\n")

    def test_missing_stdlib_process_spawners_and_aliased_callers(self):
        cases = {
            "test_getoutput": "import subprocess\nOUT = subprocess.getoutput('node -e 1')\n",
            "test_getstatusoutput": "import subprocess\nRC, OUT = subprocess.getstatusoutput('npx vitest --version')\n",
            "test_spawnlp": "import os\ndef f(): os.spawnlp(os.P_WAIT, 'node', 'node', '-e', '1')\n",
            "test_posix_spawnp": "import os\ndef f(): os.posix_spawnp('node', ['node', '-e', '1'], os.environ)\n",
            "test_pty_spawn": "import pty\ndef f(): pty.spawn(['node', '-e', '1'])\n",
            "test_alias_subproc_import": "from subprocess import run as exec_cmd\ndef f(): exec_cmd(['node', '-e', '1'])\n",
            "test_alias_subproc_var": "import subprocess\nrunner = subprocess.run\ndef f(): runner(['node', '-e', '1'])\n",
            "test_alias_which": "from shutil import which as find_bin\nNODE = find_bin('node')\n",
            "test_alias_os_join": "from os.path import join as pjoin\nP = pjoin('web', 'package.json')\n",
            "test_alias_import_module": "from importlib import import_module as load_mod\nM = load_mod('tools.web_helper')\n",
        }
        for name, src in cases.items():
            self.put_test(name, src)
            with self.subTest(module=name):
                self.assertTrue(suite.needs_web_deps(str(self.root), [name]))

    def test_vite_binary_and_shell_prefixed_local_wrapper_commands(self):
        cases = {
            "test_subproc_vite": "import subprocess\ndef f(): subprocess.run(['vite', 'build'])\n",
            "test_which_vite": "import shutil\nV = shutil.which('vite')\n",
            "test_env_prefix_shell": (
                "import subprocess\n"
                "def run_sh(cmd): return subprocess.run(cmd, shell=True)\n"
                "def f(): return run_sh('NODE_ENV=test node -e 1')\n"
            ),
            "test_timeout_npx": (
                "import subprocess\n"
                "def run_sh(cmd): return subprocess.run(cmd, shell=True)\n"
                "def f(): return run_sh('timeout 30 npx vitest run')\n"
            ),
            "test_quoted_node_bin": (
                "import subprocess\n"
                "def run_sh(cmd): return subprocess.run(cmd, shell=True)\n"
                "def f(): return run_sh('\"/usr/bin/node\" -e 1')\n"
            ),
        }
        for name, src in cases.items():
            self.put_test(name, src)
            with self.subTest(module=name):
                self.assertTrue(suite.needs_web_deps(str(self.root), [name]))

    def test_split_starred_fstring_attribute_and_multistep_web_paths(self):
        cases = {
            "test_str_join_list": "P = '/'.join(['web', 'node_modules', 'typescript'])\n",
            "test_os_join_starred": (
                "import os\n"
                "PARTS = ('web', 'node_modules', 'typescript')\n"
                "P = os.path.join(*PARTS)\n"
            ),
            "test_path_starred": (
                "from pathlib import Path\n"
                "PARTS = ('web', 'package.json')\n"
                "P = Path(*PARTS)\n"
            ),
            "test_fstring_pkg": "D = 'web'\nP = f'{D}/package.json'\n",
            "test_fstring_nm": "NM = 'node_modules'\nP = f'web/{NM}'\n",
            "test_attr_web_dir": (
                "from pathlib import Path\n"
                "class T:\n"
                "    def f(self):\n"
                "        self.ui = Path('web')\n"
                "        return self.ui / 'package.json'\n"
            ),
            "test_alias_var_web_dir": (
                "from pathlib import Path\n"
                "UI = Path('web')\n"
                "DIR = UI\n"
                "P = DIR / 'package.json'\n"
            ),
            "test_two_step_web_sub": (
                "from pathlib import Path\n"
                "UI = Path('web')\n"
                "SUB = UI / 'sub'\n"
                "P = SUB / 'package.json'\n"
            ),
            "test_tuple_unpack_join": (
                "import os\n"
                "d, f = 'web', 'package.json'\n"
                "P = os.path.join(d, f)\n"
            ),
        }
        for name, src in cases.items():
            self.put_test(name, src)
            with self.subTest(module=name):
                self.assertTrue(suite.needs_web_deps(str(self.root), [name]))


class NegativeControlsRemainFalse(_TreeCase):
    """Ensure a cure does not degenerate into unconditional True on pure-Python tests."""

    def test_pure_python_and_db_graph_node_and_vendor_skip_stay_false(self):
        self.put("packages/__init__.py", "")
        self.put("packages/spine/__init__.py", "")
        self.put("packages/spine/tests/__init__.py", "")
        self.put(
            "packages/spine/tests/db_util.py",
            "import subprocess\n"
            "IMAGE = 'pgvector/pgvector:pg18'\n"
            "def _run(*args): return subprocess.run(args, capture_output=True)\n",
        )
        self.put("packages/spine/api/__init__.py", "")
        self.put("packages/spine/api/notes.py", "MSG = 'run `npm run build` in web/ first'\n")
        controls = {
            "test_plain_py": "X = 1\n",
            "test_db_with_graph_node": (
                "from packages.spine.tests import db_util\n"
                "ROW = ('node', {'id': '1'})\n"
            ),
            "test_vendor_skip": "_VENDOR = frozenset({'node_modules', 'dist'})\n",
            "test_git_and_log": (
                "import subprocess\n"
                "from packages.spine.api import notes\n"
                "subprocess.run(['git', 'status'])\n"
                "S = notes.MSG\n"
            ),
        }
        for name, src in controls.items():
            self.put_test(name, src)
            with self.subTest(module=name):
                self.assertFalse(suite.needs_web_deps(str(self.root), [name]))


if __name__ == "__main__":
    unittest.main()
