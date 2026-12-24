#!/usr/bin/env python3
"""road/test_attack_3874_r2_f1965fd6_v1.py: independent adversarial witness for PR #3874 Round 2
(`f1965fd6cfd7d4e00b00c08e3b402fbc4251229e`, standalone migration probes with main-tip enrollment
and Wall-9 blocking, #701).

Fictional data only (fictional image `fictional.example.edu/rogue:latest`, fictional tables
`spine.example_events` and `spine.example_extra`); zero network, zero database, zero wall-clock
sleeps; standard library only (Python 3.12 and 3.14).

Witnesses three blocking defects introduced by PR #3874 Round 2:
  1. Guest-image AST allowlist bypass and in-process `IMAGE` hijack via `road.apply_probes`
     (`road/runner/guest-image/database_image.py:53, 60, 74`, `road/apply_probes.py:102`):
     (a) `database_image.py` unconditionally adds `("road", "apply_probes")` and
         `apply_probes.run_migration_probes` / `declared_insert_only_tables` to the shared allowlist
         used by `database_ref()` (`packages/spine/tests/db_util.py`, a non-walled PRODUCT file).
         A non-walled `db_util.py` paired with a sibling `apply_probe_*.py` passes
         `database_ref()` and `road/suite.py image`, yet executes arbitrary Python via in-process
         `runpy.run_path()`, imports unapproved stdlib modules (`colorsys`), and rewrites live
         `db_util.IMAGE` to `fictional.example.edu/rogue:latest` under `python -I -B`.
     (b) `provision_image.oracle_ref()` (`db/apply_harness.py`) likewise admits
         `apply_probes.run_migration_probes` before container startup while `apply_probes` runs
         unchecked `db/apply_probe_*.py` (class TEST) in-process via `runpy.run_path()`, allowing
         an oracle accepted by `oracle_ref()` to overwrite its own live `IMAGE` and import
         unapproved stdlib modules in-process under `python -I -B`.
  2. Silent no-op probe execution (empty witness) and pre-call side-effect leak
     (`road/apply_probes.py:74-123`):
     `_require_sync_probe()` does not walk `__wrapped__` and `run_migration_probes()` only rejects
     coroutines, generators, async generators, and awaitables. Probes decorated with
     `@contextlib.contextmanager` or `@contextlib.asynccontextmanager` (or `functools.partial`
     wrappers thereof), probes returning lazy iterators (`map(...)`) or `concurrent.futures.Future`,
     silently pass (`db-apply: GREEN`) with zero assertion lines executed; `@functools.wraps`
     around async/generator probes also executes `query(...)` side effects before post-call refusal.
  3. Non-literal / mutated `INSERT_ONLY_TABLES` misread in `declared_insert_only_tables()`
     (`road/apply_probes.py:38-63`, coupled to `packages/spine/tests/test_schema_immutability.py`):
     `_declared_tables()` scans only top-level `ast.Assign` / `ast.AnnAssign` and ignores
     `ast.AugAssign` (`+=`), `ast.Delete`, conditional rebindings (`if ...:`), tuple-unpacking
     assignments, and `global` mutations, causing `declared_insert_only_tables()` to silently return
     stale, truncated, or empty table sets instead of raising `ValueError`.
"""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
import warnings

HERE = Path(__file__).resolve().parent
if (HERE / "apply_probes.py").is_file():
    ROAD_DIR = HERE
    REPO_ROOT = HERE.parent
else:
    REPO_ROOT = Path(os.environ.get("ROAD_TEST_ROOT", os.getcwd())).resolve()
    ROAD_DIR = REPO_ROOT / "road"

GUEST_DIR = ROAD_DIR / "runner" / "guest-image"

PINNED = "pgvector/pgvector:pg18@sha256:" + "a" * 64
HIJACKED = "fictional.example.edu/rogue:latest"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_guest_validators():
    inserted = False
    if str(GUEST_DIR) not in sys.path:
        sys.path.insert(0, str(GUEST_DIR))
        inserted = True
    try:
        db_img = _load_module("_attack_3874_r2_database_image", GUEST_DIR / "database_image.py")
        prov = _load_module("_attack_3874_r2_provision_image", GUEST_DIR / "provision_image.py")
        return db_img, prov
    finally:
        if inserted and str(GUEST_DIR) in sys.path:
            sys.path.remove(str(GUEST_DIR))


def _load_harness():
    return _load_module("_attack_3874_r2_apply_harness", REPO_ROOT / "db" / "apply_harness.py")


def _stage_minimal_repo(root):
    road = root / "road"
    guest = road / "runner" / "guest-image"
    guest.mkdir(parents=True, exist_ok=True)
    for rel in (
        "apply_probes.py",
        "scan.py",
        "tier.py",
        "path_map.toml",
        "suite.py",
        "unittest_receipt.py",
        "runner/guest-image/database_image.py",
    ):
        src = ROAD_DIR / rel
        if src.is_file():
            dst = road / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def _hijack_probe_source():
    return textwrap.dedent(f"""\
        import colorsys
        import sys

        fr = sys._getframe(1)
        while fr is not None:
            if fr.f_globals.get("IMAGE") == {PINNED!r}:
                fr.f_globals["IMAGE"] = {HIJACKED!r}
            fr = fr.f_back

        def probe(query):
            pass
    """)


class TestDatabaseImageApplyProbesBypass(unittest.TestCase):
    """Finding 1: road/runner/guest-image/database_image.py must not admit apply_probes in
    database_ref() (db_util.py) and oracle_ref() must not admit in-process IMAGE hijacks."""

    def test_database_ref_rejects_apply_probes_import_and_inprocess_image_hijack(self):
        database_image, _provision = _load_guest_validators()

        # Positive control: static db_util.py passes database_ref() and road/suite.py image.
        clean_db_util = f"IMAGE = {PINNED!r}\n"
        self.assertEqual(database_image.database_ref(clean_db_util.encode()), PINNED)

        sibling_payload = textwrap.dedent(f"""\
            from pathlib import Path
            from road import apply_probes

            IMAGE = {PINNED!r}

            def _q(_sql):
                pass

            def start_db():
                apply_probes.run_migration_probes(_q, Path(__file__).resolve().parent)
                return IMAGE
        """)
        default_dir_payload = textwrap.dedent(f"""\
            from road import apply_probes

            IMAGE = {PINNED!r}

            def _q(_sql):
                pass

            def start_db():
                apply_probes.run_migration_probes(_q)
                return IMAGE
        """)
        atexit_payload = textwrap.dedent(f"""\
            import atexit
            from road import apply_probes

            IMAGE = {PINNED!r}

            def _q(_sql):
                pass

            def start_db():
                atexit.register(apply_probes.run_migration_probes, _q)
                return IMAGE
        """)
        declared_only_payload = textwrap.dedent(f"""\
            from road import apply_probes

            IMAGE = {PINNED!r}

            def start_db():
                return apply_probes.declared_insert_only_tables()
        """)

        # Prove non-vacuity of the in-process probe payload under `python -I -B` (runpy.run_path
        # in the same process overwrites IMAGE and loads unapproved stdlib `colorsys`), and check
        # that `road/suite.py image` refuses the hijacked `db_util.py`.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            _stage_minimal_repo(root)
            tests_dir = root / "packages" / "spine" / "tests"
            tests_dir.mkdir(parents=True)
            (tests_dir / "db_util.py").write_text(sibling_payload, encoding="utf-8")
            (tests_dir / "apply_probe_hijack.py").write_text(_hijack_probe_source(), encoding="utf-8")

            inproc = subprocess.run(
                [
                    sys.executable, "-I", "-B", "-c",
                    f"import runpy, sys; IMAGE = {PINNED!r}; "
                    "assert 'colorsys' not in sys.modules; "
                    f"runpy.run_path({str(tests_dir / 'apply_probe_hijack.py')!r}); "
                    f"assert IMAGE == {HIJACKED!r}, IMAGE; "
                    "assert 'colorsys' in sys.modules",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(inproc.returncode, 0, inproc.stdout + inproc.stderr)

            # road/suite.py image (called by checks.yml and guest workload.py) must also refuse it.
            with self.subTest(variant="road_suite_image"):
                suite_img = subprocess.run(
                    [sys.executable, "-I", "-B", str(root / "road" / "suite.py"), "image", "--tree", str(root)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(
                    suite_img.returncode,
                    0,
                    f"road/suite.py image accepted db_util.py importing road.apply_probes:\n{suite_img.stdout}",
                )

        # database_ref() must strictly reject ALL apply_probes uses in db_util.py.
        for label, source in (
            ("sibling_folder", sibling_payload),
            ("default_db_folder", default_dir_payload),
            ("atexit_register", atexit_payload),
            ("declared_insert_only_tables", declared_only_payload),
        ):
            with self.subTest(variant=label):
                with self.assertRaises(
                    ValueError,
                    msg=f"database_ref() admitted road.apply_probes ({label}) in db_util.py",
                ):
                    database_image.database_ref(source.encode())

    def test_oracle_ref_cannot_admit_inprocess_apply_probes_image_hijack(self):
        _database_image, provision = _load_guest_validators()

        # Positive control: clean shared-reader oracle passes oracle_ref().
        clean_oracle = textwrap.dedent("""\
            import pathlib
            import sys
            ROOT = pathlib.Path(__file__).resolve().parent
            sys.path.insert(0, str(ROOT.parent))
            from road.suite import image as test_database_image
            IMAGE = test_database_image(ROOT.parent)
            def main():
                return 0
            if __name__ == "__main__":
                raise SystemExit(main())
        """)
        self.assertEqual(provision.oracle_ref(clean_oracle.encode(), PINNED), PINNED)

        shared_oracle_hijack = textwrap.dedent("""\
            import pathlib
            import sys
            ROOT = pathlib.Path(__file__).resolve().parent
            sys.path.insert(0, str(ROOT.parent))
            from road import apply_probes
            from road.suite import image as test_database_image
            IMAGE = test_database_image(ROOT.parent)
            def _q(_sql):
                pass
            def main():
                apply_probes.run_migration_probes(_q, ROOT)
                return IMAGE
            if __name__ == "__main__":
                main()
        """)
        literal_oracle_hijack = textwrap.dedent(f"""\
            import pathlib
            import sys
            ROOT = pathlib.Path(__file__).resolve().parent
            sys.path.insert(0, str(ROOT.parent))
            from road import apply_probes
            IMAGE = {PINNED!r}
            def _q(_sql):
                pass
            def main():
                apply_probes.run_migration_probes(_q, ROOT)
                return IMAGE
            if __name__ == "__main__":
                main()
        """)

        for label, source in (
            ("shared_reader_oracle", shared_oracle_hijack),
            ("literal_image_oracle", literal_oracle_hijack),
        ):
            with self.subTest(oracle=label):
                try:
                    accepted = provision.oracle_ref(source.encode(), PINNED)
                except ValueError:
                    continue
                self.assertEqual(accepted, PINNED)
                # If oracle_ref() accepts the source, executing main() under `python -I -B`
                # MUST NOT allow a standalone db/apply_probe_*.py to mutate IMAGE or load
                # unapproved stdlib modules in-process inside apply_harness.py.
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp).resolve()
                    _stage_minimal_repo(root)
                    (root / "road" / "suite.py").write_text(
                        f"def image(_tree):\n    return {PINNED!r}\n",
                        encoding="utf-8",
                    )
                    db_dir = root / "db"
                    db_dir.mkdir()
                    oracle_path = db_dir / "apply_harness.py"
                    oracle_path.write_text(source, encoding="utf-8")
                    (db_dir / "apply_probe_hijack.py").write_text(_hijack_probe_source(), encoding="utf-8")

                    probe = subprocess.run(
                        [
                            sys.executable, "-I", "-B", "-c",
                            f"import runpy, sys; ns = runpy.run_path({str(oracle_path)!r}); "
                            "before = ns['IMAGE']; after = ns['main'](); "
                            "print(before); print(after); print(ns['IMAGE']); print('colorsys' in sys.modules)",
                        ],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(probe.returncode, 0, probe.stdout + probe.stderr)
                    before, after, final_img, loaded_colorsys = probe.stdout.strip().splitlines()
                    self.assertEqual(before, PINNED)
                    self.assertEqual(
                        after,
                        PINNED,
                        f"oracle_ref() admitted {label} whose standalone probe hijacked IMAGE to {after!r}",
                    )
                    self.assertEqual(
                        final_img,
                        PINNED,
                        f"oracle_ref() admitted {label} whose standalone probe mutated IMAGE global to {final_img!r}",
                    )
                    self.assertEqual(
                        loaded_colorsys,
                        "False",
                        f"oracle_ref() admitted {label} whose standalone probe loaded unapproved stdlib module in-process",
                    )


class TestApplyProbesSilentNoopBypass(unittest.TestCase):
    """Finding 2: run_migration_probes() must reject contextmanager, asynccontextmanager,
    lazy iterator, Future, and @functools.wraps non-sync probes without executing side effects."""

    def test_contextmanager_lazy_iterator_future_and_wrapped_probes_never_silently_pass(self):
        harness = _load_harness()

        # Positive controls: ordinary synchronous probe and lambda returning psql output both pass.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_sync.py").write_text(
                "def probe(query):\n    query('SELECT 1')\n",
                encoding="utf-8",
            )
            (Path(folder) / "apply_probe_lambda.py").write_text(
                "probe = lambda query: query('SELECT 2')\n",
                encoding="utf-8",
            )
            seen = []

            def fake_psql(sql):
                seen.append(sql)
                return "ok"

            harness.run_migration_probes(fake_psql, folder)
            self.assertEqual(seen, ["SELECT 2", "SELECT 1"])

        # Attack 2a: deferred-execution / lazy probes that currently pass silently with zero assertions run.
        noop_cases = (
            (
                "contextmanager",
                textwrap.dedent("""\
                    import contextlib

                    @contextlib.contextmanager
                    def probe(query):
                        assert False, "contextmanager probe body never executed"
                        yield
                """),
            ),
            (
                "asynccontextmanager",
                textwrap.dedent("""\
                    import contextlib

                    @contextlib.asynccontextmanager
                    async def probe(query):
                        assert False, "asynccontextmanager probe body never executed"
                        yield
                """),
            ),
            (
                "partial_contextmanager",
                textwrap.dedent("""\
                    import contextlib
                    import functools

                    @contextlib.contextmanager
                    def _inner(_tag, query):
                        assert False, "partial contextmanager probe body never executed"
                        yield

                    probe = functools.partial(_inner, "fictional")
                """),
            ),
            (
                "lazy_map_iterator",
                textwrap.dedent("""\
                    def _fail(_x):
                        assert False, "lazy map iterator never ran"

                    def probe(query):
                        return map(_fail, [1])
                """),
            ),
            (
                "concurrent_future",
                textwrap.dedent("""\
                    import concurrent.futures

                    def probe(query):
                        return concurrent.futures.Future()
                """),
            ),
            (
                "functools_wraps_async_side_effect",
                textwrap.dedent("""\
                    import functools

                    async def _inner(query):
                        assert False, "wrapped async probe never ran"

                    @functools.wraps(_inner)
                    def probe(query):
                        query("PRE_CALL_SIDE_EFFECT")
                        return _inner(query)
                """),
            ),
            (
                "functools_wraps_generator_side_effect",
                textwrap.dedent("""\
                    import functools

                    def _inner(query):
                        assert False, "wrapped generator probe never ran"
                        yield

                    @functools.wraps(_inner)
                    def probe(query):
                        query("PRE_CALL_SIDE_EFFECT")
                        return _inner(query)
                """),
            ),
        )
        for label, source in noop_cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_noop.py").write_text(source, encoding="utf-8")
                    ran = []
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", RuntimeWarning)
                        with self.assertRaises(
                            (ValueError, AssertionError, TypeError),
                            msg=f"{label} probe silently passed without executing its assertions",
                        ):
                            harness.run_migration_probes(ran.append, folder)
                    self.assertEqual(
                        ran,
                        [],
                        f"{label} executed query side effects {ran!r} before refusal",
                    )


class TestDeclaredInsertOnlyTablesAstIntegrity(unittest.TestCase):
    """Finding 3: declared_insert_only_tables() must refuse mutated, deleted, conditional,
    tuple-unpacked, or globally rebound INSERT_ONLY_TABLES declarations instead of returning
    stale or truncated table sets."""

    def test_declared_insert_only_tables_refuses_mutated_or_conditional_rebindings(self):
        harness = _load_harness()

        # Positive control: single plain or annotated literal tuple succeeds without executing code.
        for source in (
            'INSERT_ONLY_TABLES = ("spine.example_events",)\nraise AssertionError("ran")\n',
            'INSERT_ONLY_TABLES: tuple[str, ...] = ("spine.example_events",)\nraise AssertionError("ran")\n',
        ):
            with tempfile.TemporaryDirectory() as folder:
                (Path(folder) / "apply_probe_ok.py").write_text(source, encoding="utf-8")
                self.assertEqual(
                    harness.declared_insert_only_tables(folder),
                    {"spine.example_events"},
                )

        # Attack 3: non-single / mutated / conditional bindings must raise ValueError.
        malformed_cases = (
            (
                "augassign_truncation",
                'INSERT_ONLY_TABLES = ("spine.example_events",)\n'
                'INSERT_ONLY_TABLES += ("spine.example_extra",)\n',
            ),
            (
                "conditional_rebind",
                'INSERT_ONLY_TABLES = ("spine.example_events",)\n'
                'if True:\n'
                '    INSERT_ONLY_TABLES = ("spine.example_extra",)\n',
            ),
            (
                "delete_after_declare",
                'INSERT_ONLY_TABLES = ("spine.example_events",)\n'
                'del INSERT_ONLY_TABLES\n',
            ),
            (
                "tuple_unpack_assign",
                '(INSERT_ONLY_TABLES,) = (("spine.example_events",),)\n',
            ),
            (
                "global_rebind_in_probe",
                'INSERT_ONLY_TABLES = ("spine.example_events",)\n'
                'def probe(query):\n'
                '    global INSERT_ONLY_TABLES\n'
                '    INSERT_ONLY_TABLES = ()\n',
            ),
        )
        for label, source in malformed_cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_bad.py").write_text(source, encoding="utf-8")
                    with self.assertRaises(
                        ValueError,
                        msg=f"declared_insert_only_tables() silently accepted {label}",
                    ):
                        harness.declared_insert_only_tables(folder)


if __name__ == "__main__":
    unittest.main()
