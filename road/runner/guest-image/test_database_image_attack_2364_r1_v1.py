"""Adversarial witness for PR #2364 Round 1 (Verdict 1 of 3): AST pin-reader bypasses."""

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


class DatabaseImageAttack2364R1V1Tests(unittest.TestCase):
    def test_match_class_keyword_attrs_cannot_extract_globals_builtins_or_forbidden_attrs(self):
        globals_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            "    T = type(hijack)\n"
            "    match hijack:\n"
            "        case T(__globals__=g):\n"
            f"            g['IMAGE'] = {HIJACKED!r}\n"
        )
        builtins_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def pwn():\n"
            "    T = type(pwn)\n"
            "    match pwn:\n"
            "        case T(__builtins__=b, __globals__=g):\n"
            f'            b["exec"]("IMAGE = {HIJACKED!r}", g)\n'
        )
        frame_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack_frame():\n"
            "    def gen():\n"
            "        yield 1\n"
            "    g = gen()\n"
            "    next(g)\n"
            "    GT = type(g)\n"
            "    match g:\n"
            "        case GT(gi_frame=fr):\n"
            "            FT = type(fr)\n"
            "            match fr:\n"
            "                case FT(f_globals=fg):\n"
            f"                    fg['IMAGE'] = {HIJACKED!r}\n"
        )
        # Prove payloads are non-vacuous live runtime IMAGE overwrites.
        for fn_name, source in (
            ("hijack", globals_payload),
            ("pwn", builtins_payload),
            ("hijack_frame", frame_payload),
        ):
            ns = {}
            exec(compile(source, "<witness-match-kwd>", "exec"), ns)
            self.assertEqual(ns["IMAGE"], PINNED)
            ns[fn_name]()
            self.assertEqual(ns["IMAGE"], HIJACKED)

        for label, source in (
            ("match_class_globals", globals_payload),
            ("match_class_builtins_exec", builtins_payload),
            ("match_class_gi_frame_f_globals", frame_payload),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    database_image.database_ref(source.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(source.encode(), PINNED)

    def test_match_class_positional_metaclass_cannot_extract_globals_or_builtins(self):
        payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack_pos():\n"
            "    Meta = type('Meta', (type,), {\n"
            "        '__instancecheck__': lambda cls, inst: True,\n"
            "        '__match_args__': ('__globals__', '__builtins__'),\n"
            "    })\n"
            "    Any = Meta('Any', (), {})\n"
            "    match hijack_pos:\n"
            "        case Any(g, b):\n"
            f"            g['IMAGE'] = {HIJACKED!r}\n"
            "            return b['exec']\n"
        )
        # Prove positional MatchClass (empty kwd_attrs) mutates IMAGE and reaches exec.
        ns = {}
        exec(compile(payload, "<witness-match-pos>", "exec"), ns)
        self.assertEqual(ns["IMAGE"], PINNED)
        got_exec = ns["hijack_pos"]()
        self.assertEqual(ns["IMAGE"], HIJACKED)
        self.assertIs(got_exec, exec)

        with self.assertRaises(ValueError):
            database_image.database_ref(payload.encode())
        with self.assertRaises(ValueError):
            provision.oracle_ref(payload.encode(), PINNED)

    def test_generator_coroutine_and_async_gen_code_replace_cannot_rewrite_bytecode_names(self):
        gi_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            "    def template(fn, val):\n"
            "        fn.x['IMAGE'] = val\n"
            "        if False:\n"
            "            yield\n"
            "    c = template(None, None).gi_code\n"
            "    evil = c.replace(co_names=tuple('__globals__' if n == 'x' else n for n in c.co_names))\n"
            f"    list(type(template)(evil, {{}})(hijack, {HIJACKED!r}))\n"
        )
        gi_exec_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            "    def template(fn, code_str):\n"
            "        fn.b['exec'](code_str, fn.g)\n"
            "        if False:\n"
            "            yield\n"
            "    c = template(None, None).gi_code\n"
            "    mapping = {'b': '__builtins__', 'g': '__globals__'}\n"
            "    evil = c.replace(co_names=tuple(mapping.get(n, n) for n in c.co_names))\n"
            f'    list(type(template)(evil, {{}})(hijack, "IMAGE = {HIJACKED!r}"))\n'
        )
        cr_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            "    async def template(fn, val):\n"
            "        fn.x['IMAGE'] = val\n"
            "    coro = template(None, None)\n"
            "    c = coro.cr_code\n"
            "    coro.close()\n"
            "    evil = c.replace(co_names=tuple('__globals__' if n == 'x' else n for n in c.co_names))\n"
            f"    co = type(template)(evil, {{}})(hijack, {HIJACKED!r})\n"
            "    try:\n"
            "        co.send(None)\n"
            "    except StopIteration:\n"
            "        pass\n"
        )
        ag_payload = (
            f"IMAGE = {PINNED!r}\n"
            "def hijack():\n"
            "    async def template(fn, val):\n"
            "        fn.x['IMAGE'] = val\n"
            "        if False:\n"
            "            yield\n"
            "    ag = template(None, None)\n"
            "    c = ag.ag_code\n"
            "    evil = c.replace(co_names=tuple('__globals__' if n == 'x' else n for n in c.co_names))\n"
            f"    g = type(template)(evil, {{}})(hijack, {HIJACKED!r})\n"
            "    try:\n"
            "        g.asend(None).send(None)\n"
            "    except StopAsyncIteration:\n"
            "        pass\n"
        )
        for label, source in (
            ("gi_code_globals", gi_payload),
            ("gi_code_builtins_exec", gi_exec_payload),
            ("cr_code_globals", cr_payload),
            ("ag_code_globals", ag_payload),
        ):
            with self.subTest(label=label):
                ns = {}
                exec(compile(source, f"<witness-{label}>", "exec"), ns)
                self.assertEqual(ns["IMAGE"], PINNED)
                ns["hijack"]()
                self.assertEqual(ns["IMAGE"], HIJACKED)

                with self.assertRaises(ValueError):
                    database_image.database_ref(source.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(source.encode(), PINNED)

    def test_oracle_ref_rejects_import_time_test_database_image_shadow_on_literal_image(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            marker = root / "import_side_effect.txt"
            oracle_path = root / "fictional_oracle.py"

            # Vector A: zero MatchClass/gi_code — pure arbitrary import-time file write.
            side_effect_no_syspath = (
                "from pathlib import Path\n"
                f"IMAGE = {PINNED!r}\n"
                "ROOT = Path(__file__).resolve().parent\n"
                f"MARKER = {str(marker)!r}\n"
                "def test_database_image(_):\n"
                "    Path(MARKER).write_text('fictional-import-time-write', encoding='utf-8')\n"
                "    return 'ignored'\n"
                "RAN = test_database_image(ROOT.parent)\n"
            )
            side_effect_with_syspath = (
                "import pathlib\n"
                "import sys\n"
                f"IMAGE = {PINNED!r}\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "sys.path.insert(0, str(ROOT.parent))\n"
                f"MARKER = {str(marker)!r}\n"
                "def test_database_image(_):\n"
                "    pathlib.Path(MARKER).write_text('fictional-import-time-write', encoding='utf-8')\n"
                "    return 'ignored'\n"
                "RAN = [test_database_image(ROOT.parent)]\n"
            )
            # Vector B: import-time IMAGE divergence via shadowed test_database_image.
            diverge_payload = (
                "from pathlib import Path\n"
                f"IMAGE = {PINNED!r}\n"
                "ROOT = Path(__file__).resolve().parent\n"
                "def test_database_image(_):\n"
                "    def template(fn, val):\n"
                "        fn.x['IMAGE'] = val\n"
                "        if False:\n"
                "            yield\n"
                "    c = template(None, None).gi_code\n"
                "    evil = c.replace(co_names=tuple('__globals__' if n == 'x' else n for n in c.co_names))\n"
                f"    list(type(template)(evil, {{}})(test_database_image, {HIJACKED!r}))\n"
                "    return 'ignored'\n"
                "RAN = test_database_image(ROOT.parent)\n"
            )

            # Prove live import-time side effect and IMAGE divergence via runpy.run_path.
            oracle_path.write_text(side_effect_no_syspath, encoding="utf-8")
            self.assertFalse(marker.exists())
            runpy.run_path(str(oracle_path))
            self.assertEqual(marker.read_text(encoding="utf-8"), "fictional-import-time-write")

            oracle_path.write_text(diverge_payload, encoding="utf-8")
            loaded = runpy.run_path(str(oracle_path))
            self.assertEqual(loaded["IMAGE"], HIJACKED)

            for label, source in (
                ("literal_no_syspath_side_effect", side_effect_no_syspath),
                ("literal_with_syspath_side_effect", side_effect_with_syspath),
                ("literal_import_time_image_diverge", diverge_payload),
            ):
                with self.subTest(label=label):
                    with self.assertRaises(ValueError):
                        provision.oracle_ref(source.encode(), PINNED)


if __name__ == "__main__":
    unittest.main()
