#!/usr/bin/env python3
"""Adversarial witness tests for PR #2709 @ efa6bb00 (road/suite.py needs-web-deps).

Fictional data only; stdlib only; no network, no Docker, no walled paths.
Run with: python3 road/test_attack_2709_efa6bb00_v3.py
"""
import contextlib
import io
import os
import sys
import tempfile
import textwrap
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
        fh.write(textwrap.dedent(text))
    return path


class NeedsWebDepsAttack2709V3(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)
        _put(self.dir, "packages/__init__.py", "")
        _put(self.dir, "packages/spine/__init__.py", "")
        _put(self.dir, f"{suite.TESTS}/__init__.py", "")

    def make_test(self, name, code):
        return _put(self.dir, f"{suite.TESTS}/{name}.py", code)

    def test_transitive_walk_follows_python_dash_m_pkg_main_dunder_package_and_chained_paths(self):
        """FINDING 1: _in_repo_deps and _ordered_path_parts miss python -m <module>,
        package __main__.py, relative importlib.import_module(..., __package__),
        __import__, SourceFileLoader, and chained Path directory variables."""
        _put(self.dir, "tools/__init__.py", "")
        _put(self.dir, "tools/web_helper.py", """
            import subprocess
            def run():
                return subprocess.run(["node", "-e", "console.log(1)"], check=True)
        """)
        _put(self.dir, "tools/plain_helper.py", "VALUE = 1\n")
        _put(self.dir, "tools/web_pkg/__init__.py", "")
        _put(self.dir, "tools/web_pkg/__main__.py", """
            import subprocess
            subprocess.run(["npx", "tsc", "--noEmit"], check=True)
        """)
        _put(self.dir, f"{suite.TESTS}/local_web_helper.py", """
            import subprocess
            def check():
                return subprocess.run(["node", "-e", "1"], check=True)
        """)

        cases = {
            "test_subproc_dash_m": """
                import subprocess, sys
                def f():
                    subprocess.run([sys.executable, "-m", "tools.web_helper"], check=True)
            """,
            "test_subproc_dash_m_pkg_main": """
                import subprocess, sys
                def f():
                    subprocess.run([sys.executable, "-m", "tools.web_pkg"], check=True)
            """,
            "test_run_module_pkg_main": """
                import runpy
                def f():
                    runpy.run_module("tools.web_pkg", run_name="__main__")
            """,
            "test_import_module_dunder_pkg": """
                import importlib
                def f():
                    return importlib.import_module(".local_web_helper", package=__package__)
            """,
            "test_import_module_pos_dunder_pkg": """
                import importlib
                def f():
                    return importlib.import_module(".local_web_helper", __package__)
            """,
            "test_dunder_import": """
                def f():
                    return __import__("tools.web_helper", fromlist=["run"])
            """,
            "test_source_file_loader": """
                import importlib.machinery, importlib.util
                def f():
                    loader = importlib.machinery.SourceFileLoader("wh", "tools/web_helper.py")
                    return importlib.util.spec_from_loader("wh", loader)
            """,
            "test_chained_path_var_subproc_py": """
                from pathlib import Path
                import subprocess, sys
                TOOLS_DIR = Path(__file__).resolve().parents[3] / "tools"
                SCRIPT = TOOLS_DIR / "web_helper.py"
                def f():
                    subprocess.run([sys.executable, str(SCRIPT)], check=True)
            """,
            "test_chained_path_run_path": """
                from pathlib import Path
                import runpy
                TOOLS_DIR = Path(__file__).resolve().parents[3] / "tools"
                def f():
                    runpy.run_path(str(TOOLS_DIR / "web_helper.py"))
            """,
        }
        for mod, code in cases.items():
            self.make_test(mod, code)
            with self.subTest(module=mod):
                self.assertTrue(suite.needs_web_deps(self.dir, [mod]), mod)

        # Negative control: -m pointing to a pure Python helper stays False
        self.make_test("test_plain_dash_m", """
            import subprocess, sys
            def f():
                subprocess.run([sys.executable, "-m", "tools.plain_helper"], check=True)
        """)
        self.assertFalse(suite.needs_web_deps(self.dir, ["test_plain_dash_m"]))

        # CLI & GITHUB_OUTPUT integration check on a single-module tree using -m
        sub = os.path.join(self.dir, "cli_tree")
        _put(sub, "tools/__init__.py", "")
        _put(sub, "tools/web_helper.py", "import subprocess\nsubprocess.run(['node', '-e', '1'])\n")
        _put(sub, f"{suite.TESTS}/test_cli_dash_m.py",
             "import subprocess, sys\nsubprocess.run([sys.executable, '-m', 'tools.web_helper'])\n")
        gh_out = os.path.join(self.dir, "gh_out.txt")
        real_weights = suite.WEIGHTS
        suite.WEIGHTS = _put(self.dir, "weights.tsv", "test_cli_dash_m\t5.0\n")
        self.addCleanup(setattr, suite, "WEIGHTS", real_weights)
        with patch.dict(os.environ, {"GITHUB_OUTPUT": gh_out}):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                rc = suite.main(["needs-web-deps", "--tree", sub, "--job", "1/1", "--workers", "1"])
        self.assertEqual(rc, 0)
        self.assertEqual(out.getvalue(), "true\n")
        with open(gh_out, encoding="utf-8") as fh:
            self.assertEqual(fh.read().splitlines(), ["needed=true"])

    def test_single_file_ast_detects_missing_subproc_apis_aliases_vite_and_shell_vars(self):
        """FINDING 2: _analyze_web_file misses subprocess.getoutput/getstatusoutput,
        os.posix_spawnp/spawnlp, import aliases, vite (a web/package.json dep), and
        shell commands in f-string or concatenated variables."""
        cases = {
            "test_subprocess_getoutput": """
                import subprocess
                def f():
                    return subprocess.getoutput("node -e 'console.log(1)'")
            """,
            "test_subprocess_getstatusoutput": """
                import subprocess
                def f():
                    return subprocess.getstatusoutput("npx tsc --noEmit")
            """,
            "test_os_posix_spawnp": """
                import os
                def f():
                    return os.posix_spawnp("node", ["node", "-e", "1"], os.environ)
            """,
            "test_os_spawnlp": """
                import os
                def f():
                    return os.spawnlp(os.P_WAIT, "node", "node", "-e", "1")
            """,
            "test_import_alias_run": """
                from subprocess import run as exec_cmd
                def f():
                    exec_cmd(["node", "-e", "1"], check=True)
            """,
            "test_import_alias_which": """
                from shutil import which as find_bin
                def f():
                    return find_bin("node")
            """,
            "test_vite_binary": """
                import subprocess
                def f():
                    subprocess.run(["vite", "build"], check=True)
            """,
            "test_which_vite": """
                import shutil
                def f():
                    return shutil.which("vite")
            """,
            "test_shell_fstring_var": """
                import subprocess
                def f(extra=""):
                    cmd = f"CI=1 npx vitest run {extra}"
                    return subprocess.run(cmd, shell=True, check=True)
            """,
            "test_shell_concat_var": """
                import subprocess
                def f(code):
                    cmd = "env node -e " + code
                    return subprocess.run(cmd, shell=True, check=True)
            """,
        }
        for mod, code in cases.items():
            self.make_test(mod, code)
            with self.subTest(module=mod):
                self.assertTrue(suite.needs_web_deps(self.dir, [mod]), mod)

        # Negative control: non-web getoutput stays False
        self.make_test("test_plain_getoutput", """
            import subprocess
            def f():
                return subprocess.getoutput("git status")
        """)
        self.assertFalse(suite.needs_web_deps(self.dir, ["test_plain_getoutput"]))

    def test_path_expressions_for_web_config_and_node_modules_are_detected(self):
        """FINDING 3: _path_expr_needs_web drops .resolve(), BinOp(Div) inside join/Path,
        str(...) wrappers, list/starred join args, f-strings, and string concatenation."""
        cases = {
            "test_path_resolve_div_pkg": """
                from pathlib import Path
                P = Path("web").resolve() / "package.json"
            """,
            "test_os_join_div_pkg": """
                import os
                from pathlib import Path
                ROOT = Path(__file__).resolve().parents[3]
                P = os.path.join(ROOT / "web", "package.json")
            """,
            "test_path_ctor_div_pkg": """
                from pathlib import Path
                ROOT = Path(__file__).resolve().parents[3]
                P = Path(ROOT / "web", "package.json")
            """,
            "test_os_join_str_div_pkg": """
                import os
                from pathlib import Path
                ROOT = Path(__file__).resolve().parents[3]
                P = os.path.join(str(ROOT / "web"), "package.json")
            """,
            "test_str_join_list_nm": """
                P = "/".join(["web", "node_modules"])
            """,
            "test_os_join_starred_nm": """
                import os
                P = os.path.join(*["web", "node_modules"])
            """,
            "test_fstring_web_pkg": """
                from pathlib import Path
                CONSOLE = Path("web")
                P = f"{CONSOLE}/package.json"
            """,
            "test_concat_web_nm": """
                P = "web/" + "node_modules"
            """,
            "test_concat_web_pkg": """
                P = "web/" + "package.json"
            """,
        }
        for mod, code in cases.items():
            self.make_test(mod, code)
            with self.subTest(module=mod):
                self.assertTrue(suite.needs_web_deps(self.dir, [mod]), mod)

        # Negative control: non-web path join & bare vendor-skip set stay False
        self.make_test("test_non_web_paths", """
            import os
            from pathlib import Path
            ROOT = Path(__file__).resolve().parents[3]
            P = os.path.join(ROOT / "docs", "package.json")
            VENDOR = frozenset({"node_modules", "dist"})
        """)
        self.assertFalse(suite.needs_web_deps(self.dir, ["test_non_web_paths"]))

    def test_cross_file_subprocess_wrapper_and_imported_web_constants(self):
        """FINDING 4: splitting subprocess execution and web binary constants across two
        in-repo modules evades per-file analysis."""
        _put(self.dir, f"{suite.TESTS}/cmd_wrapper.py", """
            import subprocess
            def run_cmd(argv, cwd=None):
                return subprocess.run(argv, cwd=cwd, check=True, capture_output=True, text=True)
        """)
        _put(self.dir, f"{suite.TESTS}/web_consts.py", """
            NODE_BIN = "node"
        """)
        cases = {
            "test_cross_file_wrapper": """
                from packages.spine.tests.cmd_wrapper import run_cmd
                def f():
                    run_cmd(["npx", "vitest", "run"])
            """,
            "test_cross_file_const_subproc": """
                import subprocess
                from packages.spine.tests import web_consts
                def f():
                    subprocess.run([web_consts.NODE_BIN, "-e", "1"], check=True)
            """,
            "test_cross_file_const_which": """
                import shutil
                from packages.spine.tests import web_consts
                def f():
                    return shutil.which(web_consts.NODE_BIN)
            """,
        }
        for mod, code in cases.items():
            self.make_test(mod, code)
            with self.subTest(module=mod):
                self.assertTrue(suite.needs_web_deps(self.dir, [mod]), mod)

        # Negative control: generic wrapper called with git + unrelated "node" data tuple stays False
        self.make_test("test_wrapper_git_and_data", """
            from packages.spine.tests.cmd_wrapper import run_cmd
            def f():
                run_cmd(["git", "status"])
            ROW = ("node", {"id": "1"})
        """)
        self.assertFalse(suite.needs_web_deps(self.dir, ["test_wrapper_git_and_data"]))

    def test_fail_closed_on_self_symlink_escape_and_deep_path_division_ast(self):
        """FINDING 5: _analyze_web_file checks _SELF_REAL before tree_real symlink-escape
        enforcement and crashes with uncaught RecursionError on deep '/' expressions."""
        # 1. Symlink inside external tree pointing outside tree_real to road/suite.py
        link = os.path.join(self.dir, suite.TESTS, "test_escape_self.py")
        os.symlink(suite._SELF_REAL, link)
        with self.subTest(case="self_symlink_escape"):
            self.assertTrue(suite.needs_web_deps(self.dir, ["test_escape_self"]))

        # 2. Deeply nested '/' chain must not crash with RecursionError
        depth = 1200
        self.make_test("test_deep_div_plain", "P = " + " / ".join(["'a'"] * depth) + "\n")
        with self.subTest(case="deep_div_plain_no_crash"):
            res_plain = suite.needs_web_deps(self.dir, ["test_deep_div_plain"])
            self.assertIsInstance(res_plain, bool)

        self.make_test(
            "test_deep_div_web",
            "from pathlib import Path\nP = Path(" + " / ".join(["'a'"] * depth) + ") / 'web' / 'package.json'\n",
        )
        with self.subTest(case="deep_div_web_detected"):
            self.assertTrue(suite.needs_web_deps(self.dir, ["test_deep_div_web"]))


if __name__ == "__main__":
    unittest.main()
