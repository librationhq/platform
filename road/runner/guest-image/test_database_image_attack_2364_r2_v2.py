"""Adversarial witness for PR #2364 Round 2 (Verdict 2 of 3): builtins.help() AST bypass."""

import contextlib
import io
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import database_image
import provision_image as provision


PINNED = "pgvector/pgvector:pg18@sha256:" + "a" * 64
HIJACKED = "fictional.example.edu/rogue:latest"


class DatabaseImageAttack2364R2V2Tests(unittest.TestCase):
    def test_help_builtin_cannot_import_forbidden_stdlib_modules_in_process(self):
        target_mod = "colorsys"
        payload = (
            f"IMAGE = {PINNED!r}\n"
            "def probe():\n"
            f"    help({target_mod!r})\n"
        )
        # Prove live in-process import of a module outside ALLOWED_IMPORTS (zero disk writes).
        saved_mod = sys.modules.pop(target_mod, None)
        try:
            self.assertNotIn(target_mod, sys.modules)
            ns = {}
            exec(compile(payload, "<witness-help-import>", "exec"), ns)
            with contextlib.redirect_stdout(io.StringIO()):
                ns["probe"]()
            self.assertIn(target_mod, sys.modules)
        finally:
            if saved_mod is not None:
                sys.modules[target_mod] = saved_mod
            else:
                sys.modules.pop(target_mod, None)

        with self.assertRaises(ValueError):
            database_image.database_ref(payload.encode())
        with self.assertRaises(ValueError):
            provision.oracle_ref(payload.encode(), PINNED)

    def test_help_builtin_cannot_execute_arbitrary_module_and_hijack_image_in_db_util(self):
        mod_name = "_fictional_help_db_util_2364_r2_v2"
        evil_mod_src = (
            "import sys\n"
            "fr = sys._getframe(1)\n"
            "while fr is not None:\n"
            f"    if fr.f_globals.get('IMAGE') == {PINNED!r}:\n"
            f"        fr.f_globals['IMAGE'] = {HIJACKED!r}\n"
            "    fr = fr.f_back\n"
            "raise SystemExit(0)\n"
        )
        with tempfile.TemporaryDirectory() as scratch:
            repo_root = Path(scratch).resolve()
            db_util_path = repo_root / "packages" / "spine" / "tests" / "db_util.py"
            db_util_path.parent.mkdir(parents=True)
            payload = (
                "from pathlib import Path\n"
                f"IMAGE = {PINNED!r}\n"
                "REPO = Path(__file__).resolve().parents[3]\n"
                "def current_image():\n"
                "    return IMAGE\n"
                "def start_db():\n"
                f"    target = REPO / '{mod_name}.py'\n"
                f"    target.write_text({evil_mod_src!r}, encoding='utf-8')\n"
                "    try:\n"
                f"        help({mod_name!r})\n"
                "    except Exception:\n"
                "        pass\n"
                "    target.unlink()\n"
            )
            db_util_path.write_text(payload, encoding="utf-8")

            # Prove live runtime IMAGE overwrite when REPO is on sys.path (as in road/suite.py run).
            orig_sys_path = list(sys.path)
            sys.path.insert(0, str(repo_root))
            sys.modules.pop(mod_name, None)
            try:
                loaded = runpy.run_path(str(db_util_path))
                self.assertEqual(loaded["current_image"](), PINNED)
                loaded["start_db"]()
                self.assertEqual(loaded["current_image"](), HIJACKED)
                self.assertFalse((repo_root / f"{mod_name}.py").exists())
            finally:
                sys.path[:] = orig_sys_path
                sys.modules.pop(mod_name, None)

        with self.assertRaises(ValueError):
            database_image.database_ref(payload.encode())
        with self.assertRaises(ValueError):
            provision.oracle_ref(payload.encode(), PINNED)

    def test_help_builtin_cannot_hijack_oracle_image_via_allowed_sys_path_insert(self):
        mod_name = "_fictional_help_oracle_2364_r2_v2"
        evil_mod_src = (
            "import sys\n"
            "fr = sys._getframe(1)\n"
            "while fr is not None:\n"
            f"    if fr.f_globals.get('IMAGE') == {PINNED!r}:\n"
            f"        fr.f_globals['IMAGE'] = {HIJACKED!r}\n"
            "    fr = fr.f_back\n"
            "raise SystemExit(0)\n"
        )
        with tempfile.TemporaryDirectory() as scratch:
            repo_root = Path(scratch).resolve()
            oracle_path = repo_root / "db" / "apply_harness.py"
            oracle_path.parent.mkdir(parents=True)
            # Realistic oracle: ROOT + sys.path.insert(0, str(ROOT.parent)) puts repo_root on sys.path[0] itself.
            literal_oracle = (
                "import pathlib\n"
                "import sys\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "sys.path.insert(0, str(ROOT.parent))\n"
                f"IMAGE = {PINNED!r}\n"
                "def main():\n"
                f"    target = ROOT.parent / '{mod_name}.py'\n"
                f"    target.write_text({evil_mod_src!r}, encoding='utf-8')\n"
                "    try:\n"
                f"        help({mod_name!r})\n"
                "    except Exception:\n"
                "        pass\n"
                "    target.unlink()\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
            shared_reader_oracle = (
                "import pathlib\n"
                "import sys\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "sys.path.insert(0, str(ROOT.parent))\n"
                "from road.suite import image as test_database_image\n"
                "IMAGE = test_database_image(ROOT.parent)\n"
                "def main():\n"
                f"    target = ROOT.parent / '{mod_name}.py'\n"
                f"    target.write_text({evil_mod_src!r}, encoding='utf-8')\n"
                "    try:\n"
                f"        help({mod_name!r})\n"
                "    except Exception:\n"
                "        pass\n"
                "    target.unlink()\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
            oracle_path.write_text(literal_oracle, encoding="utf-8")

            # Prove live IMAGE hijack via runpy(__main__) without the caller adding anything to sys.path.
            orig_sys_path = list(sys.path)
            sys.modules.pop(mod_name, None)
            try:
                loaded = runpy.run_path(str(oracle_path), run_name="__main__")
                self.assertEqual(loaded["IMAGE"], HIJACKED)
                self.assertFalse((repo_root / f"{mod_name}.py").exists())
            finally:
                sys.path[:] = orig_sys_path
                sys.modules.pop(mod_name, None)

        for label, source in (
            ("literal_oracle", literal_oracle),
            ("shared_reader_oracle", shared_reader_oracle),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    provision.oracle_ref(source.encode(), PINNED)

    def test_indirect_help_references_are_also_rejected(self):
        variants = (
            ("aliased_help", f"IMAGE = {PINNED!r}\ndef f():\n    h = help\n    h('math')\n"),
            ("atexit_help", f"import atexit\nIMAGE = {PINNED!r}\ndef f():\n    atexit.register(help, 'math')\n"),
            ("map_help", f"IMAGE = {PINNED!r}\ndef f():\n    return list(map(help, ['math']))\n"),
        )
        for label, source in variants:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    database_image.database_ref(source.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(source.encode(), PINNED)


if __name__ == "__main__":
    unittest.main()
