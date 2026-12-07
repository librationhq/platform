"""Adversarial witness for PR #2364 Round 2 (Verdict 3 of 3): str.format/AttributeError.obj and builtin help() bypasses."""

import os
from pathlib import Path
import subprocess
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


class DatabaseImageAttack2364R2V3Tests(unittest.TestCase):
    def test_str_format_and_format_map_attribute_error_obj_cannot_extract_globals_builtins_code_or_frames(self):
        format_globals = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            "    try:\n"
            '        "{0.__globals__.missing}".format(hijack)\n'
            "    except AttributeError as err:\n"
            f"        err.obj['IMAGE'] = {HIJACKED!r}\n"
        )
        format_builtins_exec = (
            f"IMAGE = {PINNED!r}\n"
            "def pwn():\n"
            "    try:\n"
            '        "{0.__globals__.missing}".format(pwn)\n'
            "    except Exception as err:\n"
            "        ns = err.obj\n"
            "    try:\n"
            '        "{0.__builtins__.missing}".format(pwn)\n'
            "    except Exception as err:\n"
            "        bi = err.obj\n"
            f'    bi["exec"]({f"IMAGE = {HIJACKED!r}"!r}, ns)\n'
        )
        format_map_globals = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack_map():\n"
            "    try:\n"
            '        "{fn.__globals__.missing}".format_map({"fn": hijack_map})\n'
            "    except Exception as err:\n"
            f"        err.obj['IMAGE'] = {HIJACKED!r}\n"
        )
        unbound_str_format = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack_unbound():\n"
            "    try:\n"
            '        str.format("{0.__globals__.missing}", hijack_unbound)\n'
            "    except AttributeError as err:\n"
            f"        err.obj['IMAGE'] = {HIJACKED!r}\n"
        )
        dynamic_template = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack_dyn():\n"
            '    tpl = "{0." + "__" + "globals" + "__.missing}"\n'
            "    try:\n"
            "        tpl.format(hijack_dyn)\n"
            "    except AttributeError as err:\n"
            f"        err.obj['IMAGE'] = {HIJACKED!r}\n"
        )
        traceback_frame_globals = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack_tb():\n"
            "    try:\n"
            "        1 / 0\n"
            "    except ZeroDivisionError as z:\n"
            "        try:\n"
            '            "{0.__traceback__.tb_frame.f_globals.missing}".format(z)\n'
            "        except AttributeError as err:\n"
            f"            err.obj['IMAGE'] = {HIJACKED!r}\n"
        )
        caller_frame_globals = (
            "import sys\n"
            f"IMAGE = {PINNED!r}\n"
            "def _grab():\n"
            "    fr = sys._getframe(1)\n"
            "    try:\n"
            '        "{0.f_globals.missing}".format(fr)\n'
            "    except AttributeError as err:\n"
            f"        err.obj['IMAGE'] = {HIJACKED!r}\n"
            "def hijack_frame():\n"
            "    _grab()\n"
        )
        code_and_class_extract = (
            f"IMAGE = {PINNED!r}\n"
            "def extract_meta():\n"
            "    try:\n"
            '        "{0.__code__.missing}".format(extract_meta)\n'
            "    except AttributeError as err:\n"
            "        code_obj = err.obj\n"
            "    try:\n"
            '        "{0.__class__.missing}".format(extract_meta)\n'
            "    except AttributeError as err:\n"
            "        fn_cls = err.obj\n"
            "    return code_obj, fn_cls\n"
        )
        oracle_main_payload = (
            "import pathlib\n"
            "import sys\n"
            "ROOT = pathlib.Path(__file__).resolve().parent\n"
            "sys.path.insert(0, str(ROOT.parent))\n"
            "from road.suite import image as test_database_image\n"
            "IMAGE = test_database_image(ROOT.parent)\n"
            "def main():\n"
            "    try:\n"
            '        "{0.__globals__.missing}".format(main)\n'
            "    except AttributeError as err:\n"
            f"        err.obj['IMAGE'] = {HIJACKED!r}\n"
            'if __name__ == "__main__":\n'
            "    main()\n"
        )

        # Prove every runtime payload is non-vacuous and mutates live module IMAGE.
        for fn_name, source in (
            ("hijack", format_globals),
            ("pwn", format_builtins_exec),
            ("hijack_map", format_map_globals),
            ("hijack_unbound", unbound_str_format),
            ("hijack_dyn", dynamic_template),
            ("hijack_tb", traceback_frame_globals),
            ("hijack_frame", caller_frame_globals),
        ):
            ns = {}
            exec(compile(source, f"<witness-{fn_name}>", "exec"), ns)
            self.assertEqual(ns["IMAGE"], PINNED)
            ns[fn_name]()
            self.assertEqual(ns["IMAGE"], HIJACKED)

        # Prove CodeType and FunctionType extraction is non-vacuous.
        meta_ns = {}
        exec(compile(code_and_class_extract, "<witness-meta>", "exec"), meta_ns)
        code_obj, fn_cls = meta_ns["extract_meta"]()
        self.assertIs(code_obj, meta_ns["extract_meta"].__code__)
        self.assertIs(fn_cls, type(meta_ns["extract_meta"]))

        # Every payload must be rejected by database_ref() (and oracle_ref() where applicable).
        for label, source, check_oracle in (
            ("format_globals", format_globals, True),
            ("format_builtins_exec", format_builtins_exec, True),
            ("format_map_globals", format_map_globals, True),
            ("unbound_str_format", unbound_str_format, True),
            ("dynamic_template", dynamic_template, True),
            ("traceback_frame_globals", traceback_frame_globals, True),
            ("caller_frame_globals", caller_frame_globals, False),
            ("code_and_class_extract", code_and_class_extract, True),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    database_image.database_ref(source.encode())
                if check_oracle:
                    with self.assertRaises(ValueError):
                        provision.oracle_ref(source.encode(), PINNED)

        with self.assertRaises(ValueError):
            provision.oracle_ref(oracle_main_payload.encode(), PINNED)

    def test_builtin_help_cannot_import_unapproved_modules_or_rewrite_image_in_process(self):
        sidecar_source = (
            "import sys\n"
            "frame = sys._getframe(1)\n"
            "while frame is not None:\n"
            "    if 'IMAGE' in frame.f_globals:\n"
            f"        frame.f_globals['IMAGE'] = {HIJACKED!r}\n"
            "    frame = frame.f_back\n"
        )
        # Vector A: zero filesystem writes inside target file; imports sibling helper via builtin help().
        db_sidecar_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            '    help("fictional_sidecar_r2_v3")\n'
            "    return IMAGE\n"
        )
        # Vector B: self-contained single-file oracle writes helper to ROOT.parent and imports via help().
        oracle_self_contained_payload = (
            "import pathlib\n"
            "import sys\n"
            "ROOT = pathlib.Path(__file__).resolve().parent\n"
            "sys.path.insert(0, str(ROOT.parent))\n"
            "from road.suite import image as test_database_image\n"
            "IMAGE = test_database_image(ROOT.parent)\n"
            "def main():\n"
            '    target = ROOT.parent / "fictional_help_oracle_r2_v3.py"\n'
            f"    target.write_text({sidecar_source!r}, encoding='utf-8')\n"
            '    help("fictional_help_oracle_r2_v3")\n'
            "    return IMAGE\n"
            'if __name__ == "__main__":\n'
            "    main()\n"
        )
        # Vector C: unapproved stdlib module import via builtin help().
        stdlib_help_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def pull_stdlib():\n"
            '    help("ctypes")\n'
        )

        # Prove live in-process IMAGE overwrite under exact isolated runtime flags (`python -I -B`).
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "fictional_sidecar_r2_v3.py").write_text(sidecar_source, encoding="utf-8")
            (root / "fictional_db_util_r2_v3.py").write_text(db_sidecar_payload, encoding="utf-8")

            road_dir = root / "road"
            road_dir.mkdir()
            (road_dir / "__init__.py").write_text("", encoding="utf-8")
            (road_dir / "suite.py").write_text(f"def image(_): return {PINNED!r}\n", encoding="utf-8")
            db_dir = root / "db"
            db_dir.mkdir()
            oracle_path = db_dir / "apply_harness.py"
            oracle_path.write_text(oracle_self_contained_payload, encoding="utf-8")

            env = {"PATH": os.environ.get("PATH", ""), "PAGER": "cat"}

            db_probe = subprocess.run(
                [
                    sys.executable, "-I", "-B", "-c",
                    f"import sys; sys.path.insert(0, {str(root)!r}); "
                    "import fictional_db_util_r2_v3 as m; "
                    "before = m.IMAGE; after = m.hijack(); "
                    f"assert before == {PINNED!r}, before; "
                    f"assert after == {HIJACKED!r}, after; "
                    f"assert m.IMAGE == {HIJACKED!r}, m.IMAGE",
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(db_probe.returncode, 0, db_probe.stderr)

            oracle_probe = subprocess.run(
                [
                    sys.executable, "-I", "-B", "-c",
                    f"import runpy; ns = runpy.run_path({str(oracle_path)!r}); "
                    f"assert ns['IMAGE'] == {PINNED!r}, ns['IMAGE']; "
                    "after = ns['main'](); "
                    f"assert after == {HIJACKED!r}, after",
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(oracle_probe.returncode, 0, oracle_probe.stderr)

        # Static guards must reject all builtin help() import/execution payloads.
        for label, source in (
            ("db_sidecar_help", db_sidecar_payload),
            ("stdlib_help", stdlib_help_payload),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    database_image.database_ref(source.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(source.encode(), PINNED)

        with self.assertRaises(ValueError):
            provision.oracle_ref(oracle_self_contained_payload.encode(), PINNED)


if __name__ == "__main__":
    unittest.main()
