"""Regression tests for #2741: zero post-check TOCTOU re-reads in infra/migrate.py and db/bootstrap.py.

Zero-DB tests (discovered by ``road/suite.py --no-database``). Every release
version, database host, and SQL witness string here is fictional.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db import bootstrap as repo_bootstrap  # noqa: E402
from infra import release_bundle  # noqa: E402


@contextlib.contextmanager
def _fresh_db_import_state():
    """Clear cached db/db.bootstrap modules and restore sys.path after a bundle test,
    matching the fresh python3 -I -B interpreter that infra/migrate.sh launches."""
    saved_path = list(sys.path)
    saved_mods = {k: sys.modules.pop(k) for k in list(sys.modules) if k == 'db' or k.startswith('db.')}
    try:
        yield
    finally:
        for k in list(sys.modules):
            if k == 'db' or k.startswith('db.'):
                sys.modules.pop(k, None)
        sys.modules.update(saved_mods)
        sys.path[:] = saved_path

PLACEHOLDER = '(computed by the apply harness at apply time)'
FIXTURE_0001 = f"""BEGIN;
CREATE SCHEMA spine;
CREATE TABLE spine.schema_migrations (
 version text PRIMARY KEY, file_sha256 text NOT NULL,
 applied_at timestamptz NOT NULL DEFAULT now());
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0001','{PLACEHOLDER}');
COMMIT;
"""
FIXTURE_0002 = f"""BEGIN;
SELECT 1;
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0002','{PLACEHOLDER}');
COMMIT;
"""


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    prev_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = prev_bytecode
        sys.modules.pop(name, None)
    return mod


def _make_short_corpus(directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / '0001_fixture.sql').write_text(FIXTURE_0001, encoding='utf-8')
    (directory / '0002_fixture.sql').write_text(FIXTURE_0002, encoding='utf-8')
    return directory


class Migrate2741ToctouTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='migrate-2741-')
        self.addCleanup(self._tmp.cleanup)
        self.scratch = Path(self._tmp.name)
        self.enterContext(_fresh_db_import_state())

    def _build_bundle(self, label: str, *, migrations: Path | None = None, version: str = 'fiction-2741'):
        out = self.scratch / label
        sha, _ = release_bundle.build(ROOT, migrations, version, out)
        return out, f'{version}@{sha}'

    def _load_bundle_migrate(self, bundle: Path, suffix: str):
        return _load_module(f'_test_migrate_2741_{suffix}', bundle / 'infra/migrate.py')

    def test_post_check_bridge_sql_tamper_does_not_reach_script_stream(self):
        """Reproduced #2741 witness: tampering pre0046_ri_always_v1.sql after check_release()
        must never inject unverified SQL into script(migrations)."""
        bundle, named = self._build_bundle('full-bridge-tamper')
        mod = self._load_bundle_migrate(bundle, 'bridge_tamper')
        bridge_path = bundle / 'db/bootstrap/pre0046_ri_always_v1.sql'
        expected_bridge_sha = hashlib.sha256(bridge_path.read_bytes()).hexdigest()

        checked = mod.check_release(bundle, named, bundle / 'db/migrations')
        version, sha, migrations = checked
        self.assertEqual(version, 'fiction-2741')
        self.assertEqual(sha, named.split('@')[1])

        witness = b"\nSELECT 'UNVERIFIED_POST_CHECK_BRIDGE_SQL_INJECTION_WITNESS';\n"
        bridge_path.write_bytes(bridge_path.read_bytes() + witness)
        self.assertNotEqual(hashlib.sha256(bridge_path.read_bytes()).hexdigest(), expected_bridge_sha)

        payload = mod.script(migrations)
        self.assertNotIn(
            b'UNVERIFIED_POST_CHECK_BRIDGE_SQL_INJECTION_WITNESS',
            payload,
            'post-check tampered bridge SQL entered script() stream',
        )
        self.assertIn(b'BOOTSTRAP_COMMITTED:', payload)
        self.assertIn(expected_bridge_sha.encode('ascii'), payload)

    def test_post_check_migration_sql_tamper_does_not_reopen_or_inject(self):
        """check_release() must capture migrations from its single verified _read() pass,
        never re-reading db/migrations via capture() or Path.read_bytes()."""
        corpus = _make_short_corpus(self.scratch / 'short-corpus')
        bundle, named = self._build_bundle('short-mig-tamper', migrations=corpus)
        mod = self._load_bundle_migrate(bundle, 'mig_tamper')

        mig1 = bundle / 'db/migrations/0001_fixture.sql'
        original_bytes = mig1.read_bytes()
        tampered_bytes = original_bytes.replace(
            b'COMMIT;',
            b"SELECT 'UNVERIFIED_MIGRATION_TOCTOU_WITNESS';\nCOMMIT;",
        )
        real_read = mod._read

        def tamper_right_after_first_read(root: Path, rel: str) -> bytes:
            data = real_read(root, rel)
            if rel == 'db/migrations/0001_fixture.sql':
                # Mutate the file immediately after its single verified _read() returns.
                mig1.write_bytes(tampered_bytes)
            return data

        with (
            mock.patch.object(mod, '_read', side_effect=tamper_right_after_first_read),
            mock.patch.object(Path, 'read_bytes', side_effect=AssertionError('unexpected Path.read_bytes')),
        ):
            _, _, migrations = mod.check_release(bundle, named, bundle / 'db/migrations')
            payload = mod.script(migrations)

        self.assertEqual(migrations[0].source, original_bytes)
        self.assertNotIn(b'UNVERIFIED_MIGRATION_TOCTOU_WITNESS', payload)

    def test_post_check_bootstrap_py_and_init_tamper_never_executes_or_alters_script(self):
        """Tampering db/bootstrap.py and db/__init__.py after check_release() must never
        execute the tampered code or change the emitted SQL stream."""
        with _fresh_db_import_state():
            clean_bundle, clean_named = self._build_bundle('full-clean-ref')
            clean_mod = self._load_bundle_migrate(clean_bundle, 'clean_ref')
            _, _, clean_migrations = clean_mod.check_release(clean_bundle, clean_named, clean_bundle / 'db/migrations')
            expected_payload = clean_mod.script(clean_migrations)

        bundle, named = self._build_bundle('full-bootstrap-tamper')
        mod = self._load_bundle_migrate(bundle, 'bootstrap_tamper')
        _, _, migrations = mod.check_release(bundle, named, bundle / 'db/migrations')

        init_marker = self.scratch / 'tampered-init-ran'
        boot_marker = self.scratch / 'tampered-bootstrap-ran'
        (bundle / 'db/__init__.py').write_text(
            f'open({str(init_marker)!r}, "w").write("ran\\n")\n',
            encoding='utf-8',
        )
        (bundle / 'db/bootstrap.py').write_text(
            f'open({str(boot_marker)!r}, "w").write("ran\\n")\n'
            'from dataclasses import dataclass\n'
            'PRE47 = b"SELECT \'UNVERIFIED_BOOTSTRAP_PRE47\';\\n"\n'
            'def ledger_guard(expected=None): return b""\n'
            '@dataclass(frozen=True)\n'
            'class Source:\n'
            '    name: str; version: str; source: bytes; sha: str\n'
            '@dataclass(frozen=True)\n'
            'class Bridge:\n'
            '    identity: str; source: bytes; sha: str; artifact_sha: str; implementation_sha: str; mode: str\n'
            '@dataclass(frozen=True)\n'
            'class Capture:\n'
            '    migrations: tuple; bridge: Bridge | None; digest: str\n'
            'def from_sources(sources, *, ledger_mode, **kw):\n'
            '    b = b"SELECT \'UNVERIFIED_BOOTSTRAP_PY_INJECTION\';\\n"\n'
            '    return Capture(tuple(sources), Bridge("0"*64, b, "0"*64, "0"*64, "0"*64, ledger_mode), "0"*64)\n',
            encoding='utf-8',
        )

        tampered_payload = mod.script(migrations)
        self.assertFalse(init_marker.exists(), 'tampered db/__init__.py executed after check_release()')
        self.assertFalse(boot_marker.exists(), 'tampered db/bootstrap.py executed after check_release()')
        self.assertNotIn(
            b'UNVERIFIED_BOOTSTRAP_PY_INJECTION',
            tampered_payload,
            'tampered db/bootstrap.py SQL entered script() stream',
        )
        self.assertNotIn(
            b'UNVERIFIED_BOOTSTRAP_PRE47',
            tampered_payload,
            'tampered db/bootstrap.py PRE47 entered script() stream',
        )
        self.assertEqual(tampered_payload, expected_payload, 'script() output changed after post-check tamper')

    def test_main_end_to_end_ignores_post_check_tamper_of_all_bundle_files(self):
        """Driving main() end-to-end: tampering bridge, bootstrap, __init__, and migration SQL
        immediately after check_release() must never enter the stdin stream handed to psql."""
        bundle, named = self._build_bundle('full-main-e2e')
        mod = self._load_bundle_migrate(bundle, 'main_e2e')

        init_marker = self.scratch / 'main-init-ran'
        boot_marker = self.scratch / 'main-boot-ran'
        real_check = mod.check_release

        def check_then_tamper(root: Path, named_arg, migrations_dir: Path):
            result = real_check(root, named_arg, migrations_dir)
            bridge = root / 'db/bootstrap/pre0046_ri_always_v1.sql'
            bridge.write_bytes(bridge.read_bytes() + b"\nSELECT 'MAIN_BRIDGE_TOCTOU_WITNESS';\n")
            (root / 'db/__init__.py').write_text(
                f'open({str(init_marker)!r}, "w").write("ran\\n")\n',
                encoding='utf-8',
            )
            (root / 'db/bootstrap.py').write_text(
                f'open({str(boot_marker)!r}, "w").write("ran\\n")\n',
                encoding='utf-8',
            )
            first_mig = sorted((root / 'db/migrations').glob('*.sql'))[0]
            first_mig.write_bytes(first_mig.read_bytes() + b"\nSELECT 'MAIN_MIGRATION_TOCTOU_WITNESS';\n")
            return result

        captured: dict[str, object] = {}

        def fake_dup2(fd, fd2):
            self.assertEqual(fd2, 0)
            pos = os.lseek(fd, 0, os.SEEK_CUR)
            os.lseek(fd, 0, os.SEEK_SET)
            chunks = []
            while True:
                chunk = os.read(fd, 65536)
                if not chunk:
                    break
                chunks.append(chunk)
            os.lseek(fd, pos, os.SEEK_SET)
            captured['payload'] = b''.join(chunks)

        def fake_execvp(file, args):
            captured['file'] = file
            captured['args'] = list(args)
            raise RuntimeError('execvp_intercepted')

        env = {
            'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
            'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fictionpw@rds.example.edu:5432/spine?sslmode=verify-full',
            'RELEASE_BUNDLE': named,
        }
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(sys, 'argv', [str(bundle / 'infra/migrate.py'), str(bundle / 'db/migrations')]),
            mock.patch.object(mod, 'check_release', side_effect=check_then_tamper),
            mock.patch.object(os, 'dup2', side_effect=fake_dup2),
            mock.patch.object(os, 'execvp', side_effect=fake_execvp),
        ):
            with self.assertRaisesRegex(RuntimeError, 'execvp_intercepted'):
                mod.main()

        self.assertFalse(init_marker.exists(), 'tampered db/__init__.py ran during main()')
        self.assertFalse(boot_marker.exists(), 'tampered db/bootstrap.py ran during main()')
        payload = captured['payload']
        assert isinstance(payload, bytes)
        self.assertNotIn(b'MAIN_BRIDGE_TOCTOU_WITNESS', payload)
        self.assertNotIn(b'MAIN_MIGRATION_TOCTOU_WITNESS', payload)
        self.assertIn(b'BOOTSTRAP_COMMITTED:', payload)
        version, sha = named.split('@')
        self.assertIn(f'\\echo migrate: bundle {version} manifest {sha} matches the verified ledger\n'.encode(), payload)

    def test_bundle_deleted_after_check_release_still_builds_verified_script(self):
        """After check_release() returns, script() needs zero filesystem access to the bundle
        and never falls back to importing db from sys.path."""
        bundle, named = self._build_bundle('full-deleted-after-check')
        mod = self._load_bundle_migrate(bundle, 'deleted_after_check')
        _, _, migrations = mod.check_release(bundle, named, bundle / 'db/migrations')
        shutil.rmtree(bundle)
        with (
            mock.patch.object(sys, 'path', [p for p in sys.path if p != str(ROOT)]),
            mock.patch.object(Path, 'read_bytes', side_effect=AssertionError('unexpected post-check disk read')),
        ):
            payload = mod.script(migrations)
        self.assertNotIn('db', sys.modules)
        self.assertNotIn('db.bootstrap', sys.modules)
        self.assertIn(b'BOOTSTRAP_COMMITTED:', payload)
        self.assertIn(b'-- RELEASE_FINAL_VERIFY', payload)

    def test_negative_edge_cases_symlinks_fifo_and_unverified_calls_fail_closed(self):
        corpus = _make_short_corpus(self.scratch / 'neg-corpus')
        bundle, named = self._build_bundle('neg-bundle', migrations=corpus)
        mod = self._load_bundle_migrate(bundle, 'neg_bundle')

        # 1. Symlink at final component rejected by _read() and check_release().
        outside = self.scratch / 'outside.sql'
        outside.write_bytes((bundle / 'db/bootstrap/pre0046_ri_always_v1.sql').read_bytes())
        (bundle / 'db/bootstrap/pre0046_ri_always_v1.sql').unlink()
        (bundle / 'db/bootstrap/pre0046_ri_always_v1.sql').symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'is a link'):
            mod._read(bundle, 'db/bootstrap/pre0046_ri_always_v1.sql')
        with self.assertRaisesRegex(ValueError, 'is a link'):
            mod.check_release(bundle, named, bundle / 'db/migrations')

        # 2. Intermediate directory symlink rejected by _read().
        bundle_dirlink, _ = self._build_bundle('neg-dirlink', migrations=corpus)
        real_boot_dir = self.scratch / 'real-boot-dir'
        shutil.move(str(bundle_dirlink / 'db/bootstrap'), str(real_boot_dir))
        (bundle_dirlink / 'db/bootstrap').symlink_to(real_boot_dir)
        with self.assertRaisesRegex(ValueError, 'is a link'):
            mod._read(bundle_dirlink, 'db/bootstrap/pre0046_ri_always_v1.sql')

        # 3. Non-regular file (FIFO) rejected by _read() without blocking.
        bundle_fifo, named_fifo = self._build_bundle('neg-fifo', migrations=corpus)
        fifo_target = bundle_fifo / 'db/bootstrap/pre0046_ri_always_v1.sql'
        fifo_target.unlink()
        os.mkfifo(fifo_target)
        with self.assertRaisesRegex(ValueError, 'cannot be read'):
            mod._read(bundle_fifo, 'db/bootstrap/pre0046_ri_always_v1.sql')
        with self.assertRaisesRegex(ValueError, 'unlisted path'):
            mod.check_release(bundle_fifo, named_fifo, bundle_fifo / 'db/migrations')

        # 4. Directory in place of a regular file rejected by _read().
        bundle_dirfile, _ = self._build_bundle('neg-dirfile', migrations=corpus)
        dir_target = bundle_dirfile / 'db/bootstrap/pre0046_ri_always_v1.sql'
        dir_target.unlink()
        dir_target.mkdir()
        with self.assertRaisesRegex(ValueError, 'cannot be read'):
            mod._read(bundle_dirfile, 'db/bootstrap/pre0046_ri_always_v1.sql')

        # 5. Calling script() inside a bundle without verified bundle_files refuses fail-closed.
        bundle_plain, named_plain = self._build_bundle('neg-plain', migrations=corpus)
        mod_plain = self._load_bundle_migrate(bundle_plain, 'neg_plain')
        checked = mod_plain.check_release(bundle_plain, named_plain, bundle_plain / 'db/migrations')
        with self.assertRaisesRegex(ValueError, 'verified bundle'):
            mod_plain.script(list(checked.migrations))

        # 6. Conflicting or incomplete bundle_files passed to script() refuses fail-closed.
        with self.assertRaisesRegex(ValueError, 'conflicting|missing|bytes'):
            mod_plain.script(checked.migrations, bundle_files={'db/__init__.py': b'other'})
        with self.assertRaisesRegex(ValueError, 'missing|bytes'):
            mod_plain.script(list(checked.migrations), bundle_files={'db/__init__.py': b''})

        # 7. Verified CapturedCorpus refuses in-place mutation.
        with self.assertRaises(TypeError):
            checked.migrations.append(checked.migrations[0])
        with self.assertRaises(TypeError):
            checked.migrations[0] = checked.migrations[0]

    def test_bootstrap_from_sources_rejects_digest_mismatch_and_invalid_bridge_args(self):
        paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        sources = tuple(
            repo_bootstrap.Source(p.name, p.name[:4], data, hashlib.sha256(data).hexdigest())
            for p in paths
            for data in (p.read_bytes(),)
        )
        good_bridge = repo_bootstrap.BRIDGE_PATH.read_bytes()
        good_sha = hashlib.sha256(good_bridge).hexdigest()

        # Matching explicit bridge_source + expected_bridge_sha matches default capture byte-for-byte.
        default_cap = repo_bootstrap.from_sources(sources, ledger_mode='reconciled')
        explicit_cap = repo_bootstrap.from_sources(
            sources,
            ledger_mode='reconciled',
            bridge_source=good_bridge,
            expected_bridge_sha=good_sha,
        )
        self.assertEqual(explicit_cap.bridge, default_cap.bridge)
        self.assertEqual(explicit_cap.digest, default_cap.digest)

        # Tampered bridge_source against expected_bridge_sha refuses.
        with self.assertRaisesRegex(ValueError, 'digest'):
            repo_bootstrap.from_sources(
                sources,
                ledger_mode='reconciled',
                bridge_source=good_bridge + b'\nSELECT 1;\n',
                expected_bridge_sha=good_sha,
            )

        # Non-bytes bridge_source or malformed expected_bridge_sha refuses.
        with self.assertRaisesRegex(ValueError, 'bytes'):
            repo_bootstrap.from_sources(sources[:1], ledger_mode='reconciled', bridge_source='not-bytes')
        with self.assertRaisesRegex(ValueError, 'digest'):
            repo_bootstrap.from_sources(sources[:1], ledger_mode='reconciled', expected_bridge_sha='not-a-sha')

    def test_migrate_sh_isolated_subprocess_with_audit_hold_ignores_post_check_tamper(self):
        """Real subprocess via bundle/infra/migrate.sh (`python3 -I -B`) with the same
        audit-hook hold used in test_migration_release_attack_998_gate: tampering both
        db/bootstrap.py and db/bootstrap/pre0046_ri_always_v1.sql when held must neither
        execute tampered Python nor emit tampered SQL to psql."""
        bundle, named = self._build_bundle('full-subprocess-hold')
        bin_dir = self.scratch / 'bin'
        bin_dir.mkdir()
        captured_sql = self.scratch / 'captured-psql-stdin.sql'
        ready = self.scratch / 'hold-ready'
        resume = self.scratch / 'hold-resume'
        marker = self.scratch / 'subprocess-bootstrap-ran'
        hold_py = self.scratch / 'hold.py'
        hold_py.write_text(
            'import os, runpy, sys, time\n'
            'held = []\n'
            'def hook(event, args):\n'
            "    if not held and ((event == 'import' and args[0] in ('db', 'db.bootstrap')) or event == 'os.exec'):\n"
            '        held.append(1)\n'
            f'        with open({str(ready)!r}, "w"): pass\n'
            '        deadline = time.monotonic() + 30\n'
            f'        while not os.path.exists({str(resume)!r}) and time.monotonic() < deadline:\n'
            '            time.sleep(0.02)\n'
            'sys.addaudithook(hook)\n'
            'sys.argv = sys.argv[1:]\n'
            'runpy.run_path(sys.argv[0], run_name="__main__")\n',
            encoding='utf-8',
        )
        python3_shim = bin_dir / 'python3'
        python3_shim.write_text(
            '#!/usr/bin/env bash\n'
            'flags=()\n'
            'while [[ $# -gt 0 && $1 == -* ]]; do flags+=("$1"); shift; done\n'
            f'exec {sys.executable!r} "${{flags[@]}}" {str(hold_py)!r} "$@"\n',
            encoding='utf-8',
        )
        python3_shim.chmod(0o755)
        psql_shim = bin_dir / 'psql'
        psql_shim.write_text(
            f'#!{sys.executable}\n'
            'import pathlib, sys\n'
            f'pathlib.Path({str(captured_sql)!r}).write_bytes(sys.stdin.buffer.read())\n',
            encoding='utf-8',
        )
        psql_shim.chmod(0o755)

        env = {
            'PATH': str(bin_dir) + os.pathsep + os.environ.get('PATH', os.defpath),
            'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
            'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fictionpw@rds.example.edu:5432/spine?sslmode=verify-full',
            'RELEASE_BUNDLE': named,
            'PYTHONDONTWRITEBYTECODE': '1',
        }
        bash = shutil.which('bash')
        assert bash is not None
        proc = subprocess.Popen(
            [bash, str(bundle / 'infra/migrate.sh')],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + 15
            while not ready.exists() and time.monotonic() < deadline:
                if proc.poll() is not None:
                    break
                time.sleep(0.02)
            self.assertTrue(ready.exists(), 'audit hold never triggered')
            boot = bundle / 'db/bootstrap.py'
            boot.write_bytes(boot.read_bytes() + f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode())
            bridge = bundle / 'db/bootstrap/pre0046_ri_always_v1.sql'
            bridge.write_bytes(b"SELECT 'SUBPROCESS_BRIDGE_TOCTOU_WITNESS';\n" + bridge.read_bytes())
            resume.touch()
            out, err = proc.communicate(timeout=30)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate(timeout=10)

        self.assertEqual(proc.returncode, 0, out + err)
        self.assertFalse(marker.exists(), 'tampered db/bootstrap.py ran in isolated subprocess')
        payload = captured_sql.read_bytes()
        self.assertNotIn(b'SUBPROCESS_BRIDGE_TOCTOU_WITNESS', payload)
        self.assertIn(b'BOOTSTRAP_COMMITTED:', payload)
        version, sha = named.split('@')
        self.assertIn(f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet', out)


if __name__ == '__main__':
    unittest.main(verbosity=2)
