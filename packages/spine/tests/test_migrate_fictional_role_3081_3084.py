"""Regression tests for Batch 49A-1 (#3081, #3082, #3083, #3084).

Zero-DB tests (discovered by ``road/suite.py --no-database``). Every host,
credential, database name, and path witness here is fictional.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from infra import fictional_role  # noqa: E402
from infra import release_bundle  # noqa: E402

#: Seconds: only ends a hang. A blocking open of a FIFO nobody writes never returns.
HANG = 60
MIGRATE_PATH = ROOT / 'infra' / 'migrate.py'
FICTIONAL_ROLE_PATH = ROOT / 'infra' / 'fictional_role.py'
RELEASE_BUNDLE_PATH = ROOT / 'infra' / 'release_bundle.py'


def _load_migrate_module():
    spec = importlib.util.spec_from_file_location('_infra_migrate_3081_3084_under_test', MIGRATE_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.modules.pop(spec.name, None)
    return mod


def _mock_owner_connection(*answers):
    conn = mock.MagicMock()
    conn.execute.return_value.fetchone.side_effect = [(answer,) for answer in answers]
    conn.__enter__.return_value = conn
    return conn


def _fixture_sql(placeholder: str, version: str = '0001') -> str:
    return (
        'BEGIN;\n'
        'SELECT 1;\n'
        'INSERT INTO spine.schema_migrations (version, file_sha256) '
        f"VALUES ('{version}', '{placeholder}');\n"
        'COMMIT;\n'
    )


class TestIssue3081FictionalRoleHardening(unittest.TestCase):
    """#3081: DSN validation + ambient PG* scrubbing + incoming spine_app membership guard."""

    def test_main_scrubs_hostile_ambient_pg_vars_and_preserves_strict_tls(self):
        owner = _mock_owner_connection(True, True, [], True, True, True, True, True)
        seen_env: dict[str, str] = {}
        seen_connect_args: dict[str, object] = {}

        def fake_connect(*args, **kwargs):
            seen_connect_args['args'] = args
            seen_connect_args['kwargs'] = kwargs
            seen_env.update(os.environ)
            return owner

        dsn = 'postgresql://owner:fiction_secret_3081@rds.example.edu:5432/fictional'
        hostile_ambient = {
            'PGSSLMODE': 'disable',
            'PGSSLMAXPROTOCOLVERSION': 'TLSv1.0',
            'PGOPTIONS': '-c search_path=pg_temp,pg_catalog',
            'PGHOSTADDR': '192.0.2.99',
            'PGSERVICE': 'evil_service',
            'PGSERVICEFILE': '/tmp/evil_pg_service.conf',
            'PGPASSFILE': '/tmp/evil.pgpass',
            'PGSYSCONFDIR': '/tmp/evil_sysconf',
            'PGCLIENTENCODING': 'LATIN1',
        }
        strict_ambient = {
            'PGSSLROOTCERT': '/etc/ssl/rds-ca.pem',
            'PGCHANNELBINDING': 'require',
            'PGREQUIREAUTH': 'scram-sha-256',
            'PGSSLMINPROTOCOLVERSION': 'TLSv1.3',
        }
        env = {
            'SPINE_MIGRATE_DATABASE_URL': dsn,
            **hostile_ambient,
            **strict_ambient,
        }
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(fictional_role.psycopg, 'connect', side_effect=fake_connect) as connect,
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = fictional_role.main(['--database', 'fictional'])

        self.assertEqual(rc, 0, out.getvalue() + err.getvalue())
        connect.assert_called_once()
        # Raw DSN must never be forwarded unvalidated; validated PG* env carries parameters.
        self.assertNotIn(dsn, seen_connect_args['args'])
        self.assertNotIn('SPINE_MIGRATE_DATABASE_URL', seen_env)
        self.assertEqual(seen_env.get('PGUSER'), 'owner')
        self.assertEqual(seen_env.get('PGPASSWORD'), 'fiction_secret_3081')
        self.assertEqual(seen_env.get('PGHOST'), 'rds.example.edu')
        self.assertEqual(seen_env.get('PGPORT'), '5432')
        self.assertEqual(seen_env.get('PGDATABASE'), 'fictional')
        self.assertEqual(seen_env.get('PGCLIENTENCODING'), 'UTF8')
        for key in (
            'PGSSLMODE',
            'PGSSLMAXPROTOCOLVERSION',
            'PGOPTIONS',
            'PGHOSTADDR',
            'PGSERVICE',
            'PGSERVICEFILE',
            'PGPASSFILE',
            'PGSYSCONFDIR',
        ):
            self.assertNotIn(key, seen_env, f'hostile ambient {key} leaked to psycopg.connect')
        for key, expected in strict_ambient.items():
            self.assertEqual(seen_env.get(key), expected, f'strict ambient {key} should be preserved')
        self.assertNotIn('fiction_secret_3081', out.getvalue() + err.getvalue())

    def test_main_refuses_invalid_dsn_and_malformed_ambient_tls_before_connecting(self):
        bad_cases = [
            ({'SPINE_MIGRATE_DATABASE_URL': 'fictional owner connection'}, 'bare non-DSN'),
            ({'SPINE_MIGRATE_DATABASE_URL': '-c SELECT 1'}, 'flag-like DSN'),
            (
                {'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fiction_secret@rds.example.edu/fictional?sslmode=bogus'},
                'invalid sslmode',
            ),
            (
                {
                    'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fiction_secret@rds.example.edu/fictional',
                    'PGSSLMODE': 'VERIFY-FULL',
                },
                'malformed ambient PGSSLMODE',
            ),
            (
                {
                    'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fiction_secret@rds.example.edu/fictional'
                    '?ssl_max_protocol_version=TLSv1.2',
                    'PGSSLMINPROTOCOLVERSION': 'TLSv1.3',
                },
                'ambient min TLS exceeds DSN max TLS',
            ),
        ]
        for env, label in bad_cases:
            with self.subTest(label=label):
                with (
                    mock.patch.dict(os.environ, env, clear=True),
                    mock.patch.object(fictional_role.psycopg, 'connect') as connect,
                    contextlib.redirect_stderr(io.StringIO()) as err,
                ):
                    rc = fictional_role.main(['--database', 'fictional'])
                self.assertEqual(rc, 2)
                connect.assert_not_called()
                self.assertTrue(err.getvalue().startswith('fictional role refused: '), err.getvalue())
                self.assertNotIn('fiction_secret', err.getvalue())

    def test_enable_fictional_role_checks_incoming_spine_app_memberships(self):
        owner = _mock_owner_connection(True, True, [], True, True, True, True, True)
        fictional_role.enable_fictional_role(owner, database='fictional')
        sql_statements = [call.args[0] for call in owner.execute.call_args_list]
        self.assertTrue(
            any(
                'pg_auth_members' in stmt
                and ("roleid = 'spine_app'::regrole" in stmt or 'roleid = app.oid' in stmt)
                for stmt in sql_statements
            ),
            'enable_fictional_role must inspect incoming pg_auth_members rows where roleid is spine_app',
        )

    def test_fictional_role_cli_isolated_subprocess_refuses_bad_dsn_without_secret_echo(self):
        res = subprocess.run(
            [sys.executable, '-I', '-B', str(FICTIONAL_ROLE_PATH), '--database', 'fictional'],
            env={
                'PATH': os.environ.get('PATH', os.defpath),
                'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fiction_cli_secret@rds.example.edu/fictional?sslmode=bogus',
            },
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(res.returncode, 2)
        self.assertEqual(res.stdout, '')
        self.assertTrue(res.stderr.startswith('fictional role refused: '), res.stderr)
        self.assertNotIn('fiction_cli_secret', res.stderr)
        self.assertNotIn('Traceback', res.stderr)


class TestIssue3082NonBlockingCaptureAndBundle(unittest.TestCase):
    """#3082: capture() and release_bundle.build() must never block on FIFOs or follow symlinks."""

    @classmethod
    def setUpClass(cls):
        cls.migrate = _load_migrate_module()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='migrate-3082-')
        self.addCleanup(self._tmp.cleanup)
        self.scratch = Path(self._tmp.name)

    def test_capture_refuses_fifo_without_blocking(self):
        mig_dir = self.scratch / 'mig-fifo'
        mig_dir.mkdir()
        os.mkfifo(mig_dir / '0001_hang.sql')

        # In a child, which stops itself before any open of the FIFO that would
        # block; the timeout only ends a hang.
        code = (
            'import importlib.util, os, pathlib, sys\n'
            'def hook(event, args):\n'
            '    if event == "open" and str(args[0]).endswith("0001_hang.sql") and not args[2] & os.O_NONBLOCK:\n'
            '        print("BLOCKING_OPEN", flush=True)\n'
            '        os._exit(3)\n'
            'sys.addaudithook(hook)\n'
            f'spec = importlib.util.spec_from_file_location("m", {str(MIGRATE_PATH)!r})\n'
            'mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod\n'
            'spec.loader.exec_module(mod)\n'
            'try:\n'
            f'    mod.capture(pathlib.Path({str(mig_dir)!r}))\n'
            'except ValueError as exc:\n'
            '    print("REFUSED:" + str(exc))\n'
            '    raise SystemExit(0)\n'
            'raise SystemExit(2)\n'
        )
        try:
            res = subprocess.run(
                [sys.executable, '-I', '-B', '-c', code],
                capture_output=True,
                text=True,
                timeout=HANG,
            )
        except subprocess.TimeoutExpired:
            self.fail('migrate.capture() blocked on FIFO 0001_hang.sql')
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn('REFUSED:', res.stdout)
        self.assertNotIn(str(self.scratch), res.stdout)

    def test_release_bundle_build_refuses_migration_fifo_and_source_fifo_without_blocking(self):
        mig_dir = self.scratch / 'bundle-mig-fifo'
        mig_dir.mkdir()
        os.mkfifo(mig_dir / '0001_hang.sql')
        out_dir = self.scratch / 'out-mig-fifo'
        try:
            res = subprocess.run(
                [
                    sys.executable, '-I', '-B', str(RELEASE_BUNDLE_PATH),
                    'build', '--source', str(ROOT), '--migrations', str(mig_dir),
                    '--version', 'fiction-3082', '--out', str(out_dir),
                ],
                capture_output=True,
                text=True,
                timeout=HANG,
            )
        except subprocess.TimeoutExpired:
            self.fail('release_bundle.py build blocked on FIFO 0001_hang.sql')
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn('release-bundle: REFUSED:', res.stderr)
        self.assertFalse(out_dir.exists())

        # Also test a FIFO or symlink placed in a BUNDLE_FILES source entry.
        src = self.scratch / 'source-fifo'
        for rel in self.migrate.BUNDLE_FILES:
            (src / rel).parent.mkdir(parents=True, exist_ok=True)
            (src / rel).write_bytes((ROOT / rel).read_bytes())
        target = src / 'db/bootstrap.py'
        target.unlink()
        os.mkfifo(target)
        valid_mig = self.scratch / 'valid-mig'
        valid_mig.mkdir()
        (valid_mig / '0001_ok.sql').write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')
        out_src = self.scratch / 'out-src-fifo'
        try:
            res2 = subprocess.run(
                [
                    sys.executable, '-I', '-B', str(RELEASE_BUNDLE_PATH),
                    'build', '--source', str(src), '--migrations', str(valid_mig),
                    '--version', 'fiction-3082', '--out', str(out_src),
                ],
                capture_output=True,
                text=True,
                timeout=HANG,
            )
        except subprocess.TimeoutExpired:
            self.fail('release_bundle.py build blocked on FIFO source file db/bootstrap.py')
        self.assertNotEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        self.assertIn('release-bundle: REFUSED:', res2.stderr)
        self.assertFalse(out_src.exists())

        # Symlink in BUNDLE_FILES source entry must also be refused.
        outside = self.scratch / 'outside.py'
        outside.write_bytes((ROOT / 'db/bootstrap.py').read_bytes())
        target.unlink()
        target.symlink_to(outside)
        out_link = self.scratch / 'out-src-link'
        with self.assertRaisesRegex(ValueError, 'is a link'):
            release_bundle.build(src, valid_mig, 'fiction-3082', out_link)
        self.assertFalse(out_link.exists())

    def test_capture_refuses_symlink_and_directory_entries(self):
        outside = self.scratch / 'outside.sql'
        outside.write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')

        link_dir = self.scratch / 'mig-link'
        link_dir.mkdir()
        (link_dir / '0001_link.sql').symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'is a link'):
            self.migrate.capture(link_dir)

        sub_dir = self.scratch / 'mig-dir'
        sub_dir.mkdir()
        (sub_dir / '0001_dir.sql').mkdir()
        with self.assertRaisesRegex(ValueError, 'not a regular file'):
            self.migrate.capture(sub_dir)

        # Repeated refusals must close both dir_fd and entry fd cleanly (zero FD leak).
        fifo_dir = self.scratch / 'mig-fd-leak'
        fifo_dir.mkdir()
        os.mkfifo(fifo_dir / '0001_hang.sql')
        fd_dir = Path('/dev/fd')
        before_fds = len(list(fd_dir.iterdir())) if fd_dir.is_dir() else None
        for _ in range(25):
            with self.assertRaisesRegex(ValueError, 'not a regular file'):
                self.migrate.capture(fifo_dir)
        if before_fds is not None:
            after_fds = len(list(fd_dir.iterdir()))
            self.assertLessEqual(after_fds, before_fds + 2, f'FD leak detected: {before_fds} -> {after_fds}')

    def test_release_bundle_build_refuses_symlinked_source_migrations_dir(self):
        outside_migs = self.scratch / 'outside-migrations'
        outside_migs.mkdir()
        (outside_migs / '0001_ok.sql').write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')

        src = self.scratch / 'source-mig-link'
        for rel in self.migrate.BUNDLE_FILES:
            (src / rel).parent.mkdir(parents=True, exist_ok=True)
            (src / rel).write_bytes((ROOT / rel).read_bytes())
        (src / 'db/migrations').symlink_to(outside_migs)

        out = self.scratch / 'out-mig-link'
        with self.assertRaisesRegex(ValueError, r'bundle path db/migrations is a link'):
            release_bundle.build(src, None, 'fiction-3082', out)
        self.assertFalse(out.exists())

        # Symlink at intermediate component (source/db) must also be refused by capture_subpath().
        src_db_link = self.scratch / 'source-db-link'
        src_db_link.mkdir()
        real_db = self.scratch / 'real-db'
        (real_db / 'migrations').mkdir(parents=True)
        (real_db / 'migrations' / '0001_ok.sql').write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')
        (src_db_link / 'db').symlink_to(real_db)
        with self.assertRaisesRegex(ValueError, r'bundle path db/migrations is a link'):
            self.migrate.capture_subpath(src_db_link, 'db/migrations')

        # Positive control: real source/db/migrations directory builds cleanly.
        (src / 'db/migrations').unlink()
        (src / 'db/migrations').mkdir()
        (src / 'db/migrations' / '0001_ok.sql').write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')
        out_ok = self.scratch / 'out-mig-ok'
        sha, count = release_bundle.build(src, None, 'fiction-3082', out_ok)
        self.assertEqual(len(sha), 64)
        self.assertEqual(count, 1)
        self.assertTrue(out_ok.is_dir())


class TestIssue3083DsnSmugglingAndSiblingParams(unittest.TestCase):
    """#3083: %2C smuggling in ?hostaddr=/?port= and strict validation of 12 sibling libpq params."""

    @classmethod
    def setUpClass(cls):
        cls.migrate = _load_migrate_module()

    def test_percent2c_smuggling_in_hostaddr_and_port_rejected(self):
        bad_dsns = [
            'postgresql://owner:fiction_secret@rds.example.edu/spine?hostaddr=127.0.0.1%2C192.0.2.1',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?hostaddr=127.0.0.1%2c192.0.2.1',
            'postgresql://owner:fiction_secret@h1.example.edu,h2.example.edu/spine?hostaddr=127.0.0.1%2C192.0.2.1',
            'postgresql://owner:fiction_secret@/spine?hostaddr=127.0.0.1%2C192.0.2.1',
            'postgresql://owner:fiction_secret@/spine?hostaddr=fe80::1%25eth0%2C192.0.2.1',
            'postgresql://owner:fiction_secret@/spine?%68%6F%73%74%61%64%64%72=127.0.0.1%2C192.0.2.1',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?port=5432%2C6432',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?port=5432%2c6432',
            'postgresql://owner:fiction_secret@h1.example.edu,h2.example.edu/spine?port=5432%2C6432',
            'postgresql://owner:fiction_secret@h1.example.edu,h2.example.edu/spine?%70%6F%72%74=5432%2C6432',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?port=%2C',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?hostaddr=%2C',
        ]
        for bad in bad_dsns:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as ctx:
                    self.migrate.dsn_env(bad)
                self.assertNotIn('fiction_secret', str(ctx.exception))

        # Literal comma multi-hostaddr & multi-port remain valid when host counts match.
        good = self.migrate.dsn_env(
            'postgresql://owner@h1.example.edu,h2.example.edu/spine?hostaddr=192.0.2.1,192.0.2.2&port=5432,5433'
        )
        self.assertEqual(good['PGHOST'], 'h1.example.edu,h2.example.edu')
        self.assertEqual(good['PGHOSTADDR'], '192.0.2.1,192.0.2.2')
        self.assertEqual(good['PGPORT'], '5432,5433')

    def test_ssl_max_protocol_version_and_min_le_max_ordering(self):
        for bad_max in ('', 'TLSv1', 'TLSv1.1', 'TLSv1.0', 'TLSv2.0', 'tlsv1.3', ' TLSv1.3', 'bogus'):
            uri_val = bad_max.replace(' ', '%20')
            for dsn in (
                f'postgresql://owner:fiction_secret@rds.example.edu/spine?ssl_max_protocol_version={uri_val}',
                f"host=rds.example.edu dbname=spine password=fiction_secret ssl_max_protocol_version='{bad_max}'",
            ):
                with self.subTest(bad_max=bad_max, dsn=dsn):
                    with self.assertRaises(ValueError) as ctx:
                        self.migrate.dsn_env(dsn)
                    self.assertNotIn('fiction_secret', str(ctx.exception))

        # ssl_min_protocol_version > ssl_max_protocol_version must be rejected.
        for dsn in (
            'postgresql://owner@rds.example.edu/spine?ssl_min_protocol_version=TLSv1.3&ssl_max_protocol_version=TLSv1.2',
            'host=rds.example.edu dbname=spine ssl_min_protocol_version=TLSv1.3 ssl_max_protocol_version=TLSv1.2',
        ):
            with self.subTest(dsn=dsn):
                with self.assertRaises(ValueError):
                    self.migrate.dsn_env(dsn)

        # Valid combinations accepted.
        for min_v, max_v in (('TLSv1.2', 'TLSv1.2'), ('TLSv1.2', 'TLSv1.3'), ('TLSv1.3', 'TLSv1.3')):
            with self.subTest(min_v=min_v, max_v=max_v):
                env = self.migrate.dsn_env(
                    f'postgresql://owner@rds.example.edu/spine'
                    f'?ssl_min_protocol_version={min_v}&ssl_max_protocol_version={max_v}'
                )
                self.assertEqual(env['PGSSLMINPROTOCOLVERSION'], min_v)
                self.assertEqual(env['PGSSLMAXPROTOCOLVERSION'], max_v)

    def test_path_params_reject_empty_whitespace_and_control_chars(self):
        path_params = ('passfile', 'sslcert', 'sslkey', 'sslcrl', 'sslcrldir')
        for param in path_params:
            for bad_val in ('', '   ', ' /etc/ssl/a', '/etc/ssl/a '):
                uri_val = bad_val.replace(' ', '%20')
                for dsn in (
                    f'postgresql://owner:fiction_secret@rds.example.edu/spine?{param}={uri_val}',
                    f"host=rds.example.edu dbname=spine password=fiction_secret {param}='{bad_val}'",
                ):
                    with self.subTest(param=param, bad_val=bad_val, dsn=dsn):
                        with self.assertRaises(ValueError) as ctx:
                            self.migrate.dsn_env(dsn)
                        self.assertNotIn('fiction_secret', str(ctx.exception))

            # Valid path accepted.
            good_env = self.migrate.dsn_env(
                f'postgresql://owner@rds.example.edu/spine?{param}=/etc/ssl/fiction_file'
            )
            self.assertEqual(good_env[self.migrate._DSN_PARAM_TO_ENV[param]], '/etc/ssl/fiction_file')

    def test_sibling_enum_and_timeout_params_strict_validation(self):
        max_timeout = str((1 << 31) - 1)
        overflow_timeout = str(1 << 31)
        valid_sets = {
            'sslnegotiation': ('postgres', 'direct'),
            'gssencmode': ('disable', 'prefer', 'require'),
            'sslsni': ('0', '1'),
            'sslcompression': ('0', '1'),
            'connect_timeout': ('0', '1', '10', '60', max_timeout),
            'target_session_attrs': ('any', 'read-write', 'read-only', 'primary', 'standby', 'prefer-standby'),
            'load_balance_hosts': ('disable', 'random'),
        }
        invalid_sets = {
            'sslnegotiation': ('', 'requiredirect', 'DIRECT', ' postgres', 'bogus'),
            'gssencmode': ('', 'DISABLE', ' prefer', 'allow', 'bogus'),
            'sslsni': ('', '2', 'true', 'false', ' 1', 'bogus'),
            'sslcompression': ('', '2', 'true', 'false', ' 0', 'bogus'),
            'connect_timeout': ('', '-1', '+10', 'abc', '10s', '1.5', ' 10', overflow_timeout, '9' * 5000, '\u0661\u0660'),
            'target_session_attrs': ('', 'ANY', 'read_write', 'master', ' primary', 'bogus'),
            'load_balance_hosts': ('', 'RANDOM', 'round-robin', ' random', 'bogus'),
        }
        for key, vals in valid_sets.items():
            for val in vals:
                with self.subTest(valid_key=key, val=val):
                    uri_env = self.migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?{key}={val}')
                    kv_env = self.migrate.dsn_env(f'host=rds.example.edu dbname=spine {key}={val}')
                    env_name = self.migrate._DSN_PARAM_TO_ENV[key]
                    self.assertEqual(uri_env[env_name], val)
                    self.assertEqual(kv_env[env_name], val)

        for key, vals in invalid_sets.items():
            for bad_val in vals:
                uri_val = bad_val.replace(' ', '%20')
                for dsn in (
                    f'postgresql://owner:fiction_secret@rds.example.edu/spine?{key}={uri_val}',
                    f"host=rds.example.edu dbname=spine password=fiction_secret {key}='{bad_val}'",
                ):
                    with self.subTest(invalid_key=key, bad_val=bad_val[:20], dsn=dsn[:80]):
                        with self.assertRaises(ValueError) as ctx:
                            self.migrate.dsn_env(dsn)
                        msg = str(ctx.exception)
                        self.assertNotIn('fiction_secret', msg)
                        if bad_val.strip() and len(bad_val) < 32:
                            self.assertNotIn(bad_val.strip(), msg)

        # sslnegotiation=direct conflicts with explicit weak sslmode.
        for weak in ('disable', 'allow', 'prefer'):
            with self.subTest(weak_sslmode_with_direct=weak):
                with self.assertRaises(ValueError):
                    self.migrate.dsn_env(
                        f'postgresql://owner@rds.example.edu/spine?sslmode={weak}&sslnegotiation=direct'
                    )

    def test_prepare_pg_env_requires_strict_sslmode_for_sslnegotiation_direct(self):
        dsn_direct = 'postgresql://owner:fiction_secret@rds.example.edu/spine?sslnegotiation=direct'
        # Omitted PGSSLMODE or scrubbed weak ambient PGSSLMODE must fail closed.
        for ambient in ({}, {'PGSSLMODE': 'disable'}, {'PGSSLMODE': 'allow'}, {'PGSSLMODE': 'prefer'}):
            with self.subTest(ambient=ambient):
                with self.assertRaisesRegex(ValueError, 'sslnegotiation=direct requires a strict sslmode') as ctx:
                    self.migrate.prepare_pg_env(dsn_direct, ambient)
                self.assertNotIn('fiction_secret', str(ctx.exception))

        # Positive controls: strict ambient PGSSLMODE or explicit strict DSN sslmode composes cleanly.
        for mode in ('require', 'verify-ca', 'verify-full'):
            with self.subTest(strict_ambient=mode):
                merged = self.migrate.prepare_pg_env(dsn_direct, {'PGSSLMODE': mode})
                self.assertEqual(merged['PGSSLNEGOTIATION'], 'direct')
                self.assertEqual(merged['PGSSLMODE'], mode)
        merged_explicit = self.migrate.prepare_pg_env(f'{dsn_direct}&sslmode=verify-full', {})
        self.assertEqual(merged_explicit['PGSSLNEGOTIATION'], 'direct')
        self.assertEqual(merged_explicit['PGSSLMODE'], 'verify-full')


class TestIssue3084TerminalEscapeAndPathSanitization(unittest.TestCase):
    """#3084: Escape untrusted filenames/datnames via shown() and never leak raw OSError host paths."""

    @classmethod
    def setUpClass(cls):
        cls.migrate = _load_migrate_module()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='migrate-3084-secretpath-')
        self.addCleanup(self._tmp.cleanup)
        self.scratch = Path(self._tmp.name)

    def test_capture_and_capture_sources_escape_control_and_bidi_filenames(self):
        forged = 'migrate: verified 1 captured migrations; previously applied 0'
        evil_names = (
            '\x1b[2K\r' + forged + '\n.sql',
            '0001_\u009b2K\r' + forged + '.sql',
            '0001_\u202elqs.txt.sql',
        )
        for idx, bad_name in enumerate(evil_names):
            with self.subTest(idx=idx, bad_name=ascii(bad_name)):
                with self.assertRaises(ValueError) as ctx:
                    self.migrate.capture_sources([(bad_name, b'BEGIN; SELECT 1; COMMIT;')])
                msg = str(ctx.exception)
                self.assertTrue(msg.isascii() and msg.isprintable(), ascii(msg))
                self.assertNotIn('\x1b', msg)
                self.assertNotIn('\r', msg)
                self.assertNotIn('\n', msg)

                d = self.scratch / f'evil-{idx}'
                d.mkdir()
                (d / bad_name).write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')
                with self.assertRaises(ValueError) as ctx2:
                    self.migrate.capture(d)
                msg2 = str(ctx2.exception)
                self.assertTrue(msg2.isascii() and msg2.isprintable(), ascii(msg2))

                # Real migrate.py CLI stderr must be single-line printable ASCII with zero forged banner lines.
                cli = subprocess.run(
                    [sys.executable, '-I', '-B', str(MIGRATE_PATH), str(d)],
                    env={
                        'PATH': os.environ.get('PATH', os.defpath),
                        'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                        'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine?sslmode=verify-full',
                    },
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(cli.returncode, 1)
                self.assertEqual(cli.stdout, '')
                self.assertTrue(cli.stderr.startswith('migrate: REFUSED: '), ascii(cli.stderr))
                self.assertTrue(
                    cli.stderr.endswith('\n') and cli.stderr[:-1].isascii() and cli.stderr[:-1].isprintable(),
                    ascii(cli.stderr),
                )
                self.assertEqual(
                    [line for line in re.split(r'[\r\n]', cli.stdout + cli.stderr)
                     if line.startswith('migrate: verified')],
                    [],
                )

    def test_migrate_cli_catches_oserror_without_leaking_host_filesystem_paths(self):
        # 1. Missing directory with recognizable host path sentinel and control chars.
        missing = self.scratch / 'absent_\x1b[2K_dir'
        cli_missing = subprocess.run(
            [sys.executable, '-I', '-B', str(MIGRATE_PATH), str(missing)],
            env={
                'PATH': os.environ.get('PATH', os.defpath),
                'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine?sslmode=verify-full',
            },
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(cli_missing.returncode, 1)
        self.assertTrue(cli_missing.stderr.startswith('migrate: REFUSED: '), ascii(cli_missing.stderr))
        self.assertNotIn('migrate-3084-secretpath-', cli_missing.stderr)
        self.assertNotIn(str(self.scratch), cli_missing.stderr)
        self.assertTrue(
            cli_missing.stderr.endswith('\n')
            and cli_missing.stderr[:-1].isascii()
            and cli_missing.stderr[:-1].isprintable(),
            ascii(cli_missing.stderr),
        )

        # 2. Unreadable migration file (chmod 000) triggers PermissionError inside capture().
        locked_dir = self.scratch / 'locked-mig'
        locked_dir.mkdir()
        locked_file = locked_dir / '0001_locked.sql'
        locked_file.write_text(_fixture_sql(self.migrate.PLACEHOLDER), encoding='utf-8')
        locked_file.chmod(0o000)
        self.addCleanup(lambda: locked_file.chmod(0o600) if locked_file.exists() else None)
        if os.geteuid() != 0:
            cli_perm = subprocess.run(
                [sys.executable, '-I', '-B', str(MIGRATE_PATH), str(locked_dir)],
                env={
                    'PATH': os.environ.get('PATH', os.defpath),
                    'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                    'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine?sslmode=verify-full',
                },
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(cli_perm.returncode, 1)
            self.assertTrue(cli_perm.stderr.startswith('migrate: REFUSED: '), ascii(cli_perm.stderr))
            self.assertNotIn('migrate-3084-secretpath-', cli_perm.stderr)
            self.assertNotIn(str(self.scratch), cli_perm.stderr)

    def test_fictional_role_escapes_evil_datname_and_cli_refusal_output(self):
        forged_banner = 'The fictional spine_app login and reader grant are enabled.'
        evil_datnames = [
            '\x1b[2K\r' + forged_banner + '\npostgres',
            'evil_\u009b2K_\u202edb',
        ]
        for payload in (evil_datnames, ', '.join(evil_datnames)):
            with self.subTest(payload_type=type(payload).__name__):
                owner = _mock_owner_connection(True, True, payload)
                with self.assertRaises(fictional_role.Refused) as ctx:
                    fictional_role.enable_fictional_role(owner, database='fictional')
                msg = str(ctx.exception)
                self.assertTrue(msg.isascii() and msg.isprintable(), ascii(msg))
                self.assertNotIn('\x1b', msg)
                self.assertNotIn('\r', msg)
                self.assertNotIn('\n', msg)

                owner2 = _mock_owner_connection(True, True, payload)
                with (
                    mock.patch.dict(
                        os.environ,
                        {'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/fictional?sslmode=verify-full'},
                        clear=True,
                    ),
                    mock.patch.object(fictional_role.psycopg, 'connect', return_value=owner2),
                    contextlib.redirect_stdout(io.StringIO()) as out,
                    contextlib.redirect_stderr(io.StringIO()) as err,
                ):
                    rc = fictional_role.main(['--database', 'fictional'])
                self.assertEqual(rc, 2)
                self.assertEqual(out.getvalue(), '')
                stderr = err.getvalue()
                self.assertTrue(stderr.startswith('fictional role refused: '), ascii(stderr))
                self.assertTrue(
                    stderr.endswith('\n') and stderr[:-1].isascii() and stderr[:-1].isprintable(),
                    ascii(stderr),
                )
                self.assertEqual(
                    [line for line in re.split(r'[\r\n]', out.getvalue() + stderr)
                     if line.startswith('The fictional spine_app')],
                    [],
                )

        # Defense-in-depth: top-level main() also sanitizes any raw Refused message via shown().
        with (
            mock.patch.dict(
                os.environ,
                {'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/fictional?sslmode=verify-full'},
                clear=True,
            ),
            mock.patch.object(
                fictional_role.psycopg,
                'connect',
                return_value=_mock_owner_connection(),
            ),
            mock.patch.object(
                fictional_role,
                'enable_fictional_role',
                side_effect=fictional_role.Refused('\x1b[2K\r' + forged_banner + '\n\u202eforged'),
            ),
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = fictional_role.main(['--database', 'fictional'])
        self.assertEqual(rc, 2)
        stderr = err.getvalue()
        self.assertTrue(stderr.endswith('\n') and stderr[:-1].isascii() and stderr[:-1].isprintable(), ascii(stderr))


if __name__ == '__main__':
    unittest.main(verbosity=2)
