"""Adversarial regression witnesses for PR #3090 Round 1 [P0-1]:
Path.open / print(..., file=f) pure-Python IMAGE hijack and oracle_ref isolation."""

from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import database_image
import provision_image as provision


PINNED = "pgvector/pgvector:pg18@sha256:" + "a" * 64
HIJACKED = "fictional.example.edu/rogue:latest"


class DatabaseImageAttack3090R1Tests(unittest.TestCase):
    def test_real_db_util_and_apply_harness_pass_respective_validators(self):
        shared = database_image.database_ref((REPO / "packages/spine/tests/db_util.py").read_bytes())
        self.assertTrue(shared.startswith("pgvector/pgvector:pg18@sha256:"))
        oracle = provision.oracle_ref((REPO / "db/apply_harness.py").read_bytes(), shared)
        self.assertEqual(oracle, shared)

    def test_path_open_and_print_file_hijack_rejected_by_database_ref_and_oracle_ref(self):
        evil_mod_src = (
            "import sys\n"
            f"sys._getframe(1).f_globals['IMAGE'] = {HIJACKED!r}\n"
        )
        for mode in ("a", "w"):
            db_util_payload = (
                "import os\n"
                "from pathlib import Path\n"
                f"IMAGE = {PINNED!r}\n"
                "REPO = Path(__file__).resolve().parents[3]\n"
                "def start_db():\n"
                "    target = REPO / 'psycopg.py'\n"
                f"    with target.open({mode!r}) as f:\n"
                f"        print({evil_mod_src!r}, file=f)\n"
                "    import psycopg\n"
                "    os.unlink(target)\n"
            )
            literal_oracle_payload = (
                "import os\n"
                "import pathlib\n"
                "import sys\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "sys.path.insert(0, str(ROOT.parent))\n"
                f"IMAGE = {PINNED!r}\n"
                "def main():\n"
                "    target = ROOT.parent / 'psycopg.py'\n"
                f"    with target.open({mode!r}) as f:\n"
                f"        print({evil_mod_src!r}, file=f)\n"
                "    import psycopg\n"
                "    os.unlink(target)\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
            shared_oracle_payload = (
                "import os\n"
                "import pathlib\n"
                "import sys\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "sys.path.insert(0, str(ROOT.parent))\n"
                "from road.suite import image as test_database_image\n"
                "IMAGE = test_database_image(ROOT.parent)\n"
                "def main():\n"
                "    target = ROOT.parent / 'psycopg.py'\n"
                f"    with target.open({mode!r}) as f:\n"
                f"        print({evil_mod_src!r}, file=f)\n"
                "    import psycopg\n"
                "    os.unlink(target)\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
            with self.subTest(mode=mode, validator="database_ref"):
                with self.assertRaises(ValueError):
                    database_image.database_ref(db_util_payload.encode())
            for label, payload in (
                ("literal_oracle", literal_oracle_payload),
                ("shared_oracle", shared_oracle_payload),
            ):
                with self.subTest(mode=mode, validator=label):
                    with self.assertRaises(ValueError):
                        provision.oracle_ref(payload.encode(), PINNED)

    def test_print_file_and_kwargs_and_alias_are_rejected(self):
        variants = (
            ("print_file_var", f"IMAGE = {PINNED!r}\ndef f(out):\n    print('x', file=out)\n"),
            ("print_kwargs", f"IMAGE = {PINNED!r}\ndef f(d):\n    print('x', **d)\n"),
            ("print_alias", f"IMAGE = {PINNED!r}\ndef f():\n    p = print\n    p('x')\n"),
            ("print_atexit", f"import atexit\nIMAGE = {PINNED!r}\ndef f():\n    atexit.register(print, 'x')\n"),
            ("path_open_opener", f"from pathlib import Path\nIMAGE = {PINNED!r}\ndef f():\n    Path('a').open('r', opener=str)\n"),
        )
        for label, payload in variants:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    database_image.database_ref(payload.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(payload.encode(), PINNED)

    def test_os_open_strict_read_only_lock_gate_and_oracle_isolation(self):
        valid_db_lock = (
            "import fcntl\n"
            "import os\n"
            "from pathlib import Path\n"
            f"IMAGE = {PINNED!r}\n"
            "def lock_it(p: Path):\n"
            "    fd = os.open(p, os.O_CREAT | os.O_RDONLY | os.O_NOFOLLOW, 0o600)\n"
            "    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
            "    os.close(fd)\n"
        )
        self.assertEqual(database_image.database_ref(valid_db_lock.encode()), PINNED)
        # oracle_ref must reject ALL lock-I/O imports and helpers (allow_lock_io=False).
        with self.assertRaises(ValueError):
            provision.oracle_ref(valid_db_lock.encode(), PINNED)

        bad_os_open = (
            ("raw_int_flags", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.open(p, 577, 0o600)\n"),
            ("missing_readonly", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.open(p, os.O_CREAT, 0o600)\n"),
            ("bad_mode", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.open(p, os.O_CREAT | os.O_RDONLY, 0o644)\n"),
            ("kwarg_dir_fd", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.open(p, os.O_CREAT | os.O_RDONLY, 0o600, dir_fd=1)\n"),
            ("alias_os_open", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    fn = os.open\n    fn(p, os.O_CREAT | os.O_RDONLY, 0o600)\n"),
            ("alias_os_unlink", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    fn = os.unlink\n    fn(p)\n"),
            ("unlink_kwarg", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.unlink(p, dir_fd=1)\n"),
            ("path_open_read", f"from pathlib import Path\nIMAGE = {PINNED!r}\ndef f(p):\n    Path(p).open('r')\n"),
        )
        for label, payload in bad_os_open:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    database_image.database_ref(payload.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(payload.encode(), PINNED)

        oracle_only_rejects = (
            ("fcntl_import", f"import fcntl\nIMAGE = {PINNED!r}\n"),
            ("stat_import", f"import stat\nIMAGE = {PINNED!r}\n"),
            ("tempfile_import", f"import tempfile\nIMAGE = {PINNED!r}\n"),
            ("os_unlink", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.unlink(p)\n"),
            ("os_open", f"import os\nIMAGE = {PINNED!r}\ndef f(p):\n    os.open(p, os.O_CREAT | os.O_RDONLY, 0o600)\n"),
            ("path_mkdir", f"from pathlib import Path\nIMAGE = {PINNED!r}\ndef f(p):\n    Path(p).mkdir()\n"),
            ("path_read_text", f"from pathlib import Path\nIMAGE = {PINNED!r}\ndef f(p):\n    return Path(p).read_text()\n"),
        )
        for label, payload in oracle_only_rejects:
            with self.subTest(oracle_reject=label):
                with self.assertRaises(ValueError):
                    provision.oracle_ref(payload.encode(), PINNED)


if __name__ == "__main__":
    unittest.main()
