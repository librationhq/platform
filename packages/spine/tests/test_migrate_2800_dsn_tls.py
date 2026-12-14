"""Regression tests for #2800: reject empty/invalid DSN TLS, host, hostaddr, dbname params
and guard ambient TLS merge in infra/migrate.py.

Zero-DB tests (discovered by ``road/suite.py --no-database``). Every host,
credential, and path witness here is fictional.
"""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
MIGRATE_PATH = ROOT / 'infra' / 'migrate.py'


def _load_migrate_module():
    spec = importlib.util.spec_from_file_location('_infra_migrate_2800_under_test', MIGRATE_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.modules.pop(spec.name, None)
    return mod


class TestMigrate2800DsnTlsValidation(unittest.TestCase):
    """Witnesses for #2800: empty/malformed DSN TLS/host/hostaddr/dbname params fail closed."""

    @classmethod
    def setUpClass(cls):
        cls.migrate = _load_migrate_module()

    def _make_migration_dir(self, base: Path) -> Path:
        mig_dir = base / 'migrations'
        mig_dir.mkdir(parents=True, exist_ok=True)
        (mig_dir / '0001_fixture.sql').write_text(
            "BEGIN;\nSELECT 1;\nINSERT INTO spine.schema_migrations (version, file_sha256) "
            f"VALUES ('0001', '{self.migrate.PLACEHOLDER}');\nCOMMIT;\n",
            encoding='utf-8',
        )
        return mig_dir

    def test_dsn_env_rejects_empty_tls_params_uri_and_conninfo(self):
        """Empty TLS params in URI query, conninfo '', or conninfo trailing EOF must fail closed."""
        tls_params = (
            'sslmode',
            'sslrootcert',
            'channel_binding',
            'require_auth',
            'ssl_min_protocol_version',
        )
        bad_dsns = [
            'postgresql://owner:fiction_secret@rds.example.edu/spine'
            '?sslmode=&sslrootcert=&channel_binding=&require_auth=&ssl_min_protocol_version=',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?%73%73%6C%6D%6F%64%65=',
        ]
        for param in tls_params:
            bad_dsns.extend([
                f'postgresql://owner:fiction_secret@rds.example.edu/spine?{param}=',
                f"host=rds.example.edu dbname=spine password=fiction_secret {param}=''",
                f'host=rds.example.edu dbname=spine password=fiction_secret {param}=',
            ])

        for bad in bad_dsns:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as ctx:
                    self.migrate.dsn_env(bad)
                self.assertNotIn('fiction_secret', str(ctx.exception))

    def test_dsn_env_rejects_empty_host_hostaddr_dbname_uri_and_conninfo(self):
        """Empty host, hostaddr, and dbname must fail closed symmetrically across URI and conninfo."""
        bad_dsns = [
            # URI query empty values
            'postgresql://owner:fiction_secret@/spine?host=',
            'postgresql://owner:fiction_secret@rds.example.edu/spine?hostaddr=',
            'postgresql://owner:fiction_secret@rds.example.edu?dbname=',
            'postgresql://owner:fiction_secret@rds.example.edu/?dbname=',
            'postgresql://owner:fiction_secret@rds.example.edu?dbname=%20%20',
            # Conninfo single-quoted empty values
            "host='' dbname=spine password=fiction_secret",
            "host='' hostaddr=192.0.2.10 dbname=spine password=fiction_secret",
            "hostaddr='' dbname=spine password=fiction_secret",
            "host=rds.example.edu hostaddr='' dbname=spine password=fiction_secret",
            "host=rds.example.edu dbname='' password=fiction_secret",
            # Conninfo trailing EOF empty values
            'dbname=spine password=fiction_secret host=',
            'dbname=spine password=fiction_secret hostaddr=',
            'host=rds.example.edu password=fiction_secret dbname=',
            # Empty comma entries in conninfo/URI host and hostaddr
            'host=h1.example.edu, dbname=spine',
            'host=,h1.example.edu dbname=spine',
            'hostaddr=192.0.2.10, dbname=spine',
            'hostaddr=,192.0.2.10 dbname=spine',
            'postgresql://owner@rds.example.edu/spine?hostaddr=192.0.2.10,',
        ]
        for bad in bad_dsns:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as ctx:
                    self.migrate.dsn_env(bad)
                self.assertNotIn('fiction_secret', str(ctx.exception))

    def test_dsn_env_validates_tls_values_with_ambient_tls_strictness(self):
        """Malformed/unrecognized DSN TLS params fail closed with static, non-echoing errors."""
        invalid_cases = [
            ('sslmode', 'verify_full'),
            ('sslmode', 'VERIFY-FULL'),
            ('sslmode', ' verify-full'),
            ('sslmode', 'require '),
            ('sslmode', 'strict-typo-token'),
            ('sslrootcert', '   '),
            ('sslrootcert', ' '),
            ('channel_binding', 'REQUIRE'),
            ('channel_binding', ' require'),
            ('channel_binding', 'invalid-cb-token'),
            ('require_auth', 'SCRAM-SHA-256'),
            ('require_auth', 'scram-sha-256,'),
            ('require_auth', ',scram-sha-256'),
            ('require_auth', 'scram-sha-256,,gss'),
            ('require_auth', 'scram-sha-256, gss'),
            ('require_auth', '!'),
            ('require_auth', '!unknown-auth-token'),
            ('require_auth', 'scram-sha-256,!md5'),
            ('require_auth', '!scram-sha-256,md5'),
            ('require_auth', 'scram-sha-256,scram-sha-256'),
            ('require_auth', '!none,!none'),
            ('require_auth', 'scram-sha-256,!scram-sha-256'),
            ('ssl_min_protocol_version', 'tlsv1.3'),
            ('ssl_min_protocol_version', 'TLSv1.0'),
            ('ssl_min_protocol_version', 'TLSv2.0'),
            ('ssl_min_protocol_version', ' TLSv1.3'),
        ]
        for key, bad_val in invalid_cases:
            uri_val = bad_val.replace(' ', '%20')
            candidates = [
                f'postgresql://owner:fiction_secret@rds.example.edu/spine?{key}={uri_val}',
                f"host=rds.example.edu dbname=spine password=fiction_secret {key}='{bad_val}'",
            ]
            for dsn in candidates:
                with self.subTest(key=key, bad_val=bad_val, dsn=dsn):
                    with self.assertRaises(ValueError) as ctx:
                        self.migrate.dsn_env(dsn)
                    msg = str(ctx.exception)
                    self.assertNotIn('fiction_secret', msg)
                    if bad_val.strip():
                        self.assertNotIn(bad_val.strip(), msg)

    def test_dsn_env_accepts_valid_explicit_tls_values(self):
        """All valid libpq values for the 5 TLS params remain accepted in explicit DSNs."""
        for mode in ('disable', 'allow', 'prefer', 'require', 'verify-ca', 'verify-full'):
            with self.subTest(sslmode=mode):
                uri_env = self.migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?sslmode={mode}')
                kv_env = self.migrate.dsn_env(f'host=rds.example.edu dbname=spine sslmode={mode}')
                self.assertEqual(uri_env['PGSSLMODE'], mode)
                self.assertEqual(kv_env['PGSSLMODE'], mode)

        for rootcert in ('/etc/ssl/rds-ca.pem', 'system', '/etc/ssl/campus ca.pem'):
            with self.subTest(sslrootcert=rootcert):
                uri_cert = rootcert.replace(' ', '%20')
                uri_env = self.migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?sslrootcert={uri_cert}')
                kv_env = self.migrate.dsn_env(f"host=rds.example.edu dbname=spine sslrootcert='{rootcert}'")
                self.assertEqual(uri_env['PGSSLROOTCERT'], rootcert)
                self.assertEqual(kv_env['PGSSLROOTCERT'], rootcert)

        for cb in ('disable', 'prefer', 'require'):
            with self.subTest(channel_binding=cb):
                uri_env = self.migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?channel_binding={cb}')
                kv_env = self.migrate.dsn_env(f'host=rds.example.edu dbname=spine channel_binding={cb}')
                self.assertEqual(uri_env['PGCHANNELBINDING'], cb)
                self.assertEqual(kv_env['PGCHANNELBINDING'], cb)

        for auth in ('scram-sha-256', 'scram-sha-256,gss,sspi', '!none,!password,!md5', 'password'):
            with self.subTest(require_auth=auth):
                uri_env = self.migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?require_auth={auth}')
                kv_env = self.migrate.dsn_env(f'host=rds.example.edu dbname=spine require_auth={auth}')
                self.assertEqual(uri_env['PGREQUIREAUTH'], auth)
                self.assertEqual(kv_env['PGREQUIREAUTH'], auth)

        for ver in ('TLSv1', 'TLSv1.1', 'TLSv1.2', 'TLSv1.3'):
            with self.subTest(ssl_min_protocol_version=ver):
                uri_env = self.migrate.dsn_env(
                    f'postgresql://owner@rds.example.edu/spine?ssl_min_protocol_version={ver}'
                )
                kv_env = self.migrate.dsn_env(
                    f'host=rds.example.edu dbname=spine ssl_min_protocol_version={ver}'
                )
                self.assertEqual(uri_env['PGSSLMINPROTOCOLVERSION'], ver)
                self.assertEqual(kv_env['PGSSLMINPROTOCOLVERSION'], ver)

    def test_main_and_cli_refuse_empty_dsn_tls_instead_of_wiping_ambient_tls(self):
        """Public entry witness: empty DSN TLS params must fail before execvp, never wiping ambient TLS."""
        strict_ambient = {
            'PGSSLMODE': 'verify-full',
            'PGSSLROOTCERT': '/etc/ssl/rds-ca.pem',
            'PGCHANNELBINDING': 'require',
            'PGREQUIREAUTH': 'scram-sha-256,gss',
            'PGSSLMINPROTOCOLVERSION': 'TLSv1.3',
        }
        empty_tls_dsns = [
            'postgresql://owner:fiction_secret@rds.example.edu:5432/spine'
            '?sslmode=&sslrootcert=&channel_binding=&require_auth=&ssl_min_protocol_version=',
            "host=rds.example.edu dbname=spine password=fiction_secret sslmode='' sslrootcert=''",
            'host=rds.example.edu dbname=spine password=fiction_secret ssl_min_protocol_version=',
        ]
        with tempfile.TemporaryDirectory(prefix='migrate-2800-') as tmp:
            mig_dir = self._make_migration_dir(Path(tmp))
            for dsn in empty_tls_dsns:
                with self.subTest(dsn=dsn):
                    env = {
                        'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                        'SPINE_MIGRATE_DATABASE_URL': dsn,
                        **strict_ambient,
                    }
                    with (
                        mock.patch.dict(os.environ, env, clear=True),
                        mock.patch.object(sys, 'argv', ['migrate.py', str(mig_dir)]),
                        mock.patch.object(os, 'execvp') as mock_exec,
                    ):
                        with self.assertRaises(ValueError):
                            self.migrate.main()
                        mock_exec.assert_not_called()

            # Real CLI subprocess invocation check (exit 1, static REFUSED stderr, no secret echo).
            cli_res = subprocess.run(
                [sys.executable, '-I', '-B', str(MIGRATE_PATH), str(mig_dir)],
                env={
                    'PATH': os.environ.get('PATH', os.defpath),
                    'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                    'SPINE_MIGRATE_DATABASE_URL': empty_tls_dsns[0],
                    **strict_ambient,
                },
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(cli_res.returncode, 1)
            self.assertEqual(cli_res.stdout, '')
            self.assertTrue(cli_res.stderr.startswith('migrate: REFUSED: '), cli_res.stderr)
            self.assertNotIn('fiction_secret', cli_res.stderr)
            self.assertNotIn('Traceback', cli_res.stderr)

    def test_main_ambient_tls_merge_defense_in_depth_ignores_empty_pg_env_values(self):
        """Defense-in-depth: even if pg_env carries empty TLS entries, main() preserves ambient TLS."""
        strict_ambient = {
            'PGSSLMODE': 'verify-full',
            'PGSSLROOTCERT': '/etc/ssl/rds-ca.pem',
            'PGCHANNELBINDING': 'require',
            'PGREQUIREAUTH': 'scram-sha-256,gss',
            'PGSSLMINPROTOCOLVERSION': 'TLSv1.3',
        }
        synthesized_pg_env = {
            'PGHOST': 'rds.example.edu',
            'PGDATABASE': 'spine',
            'PGSSLMODE': '',
            'PGSSLROOTCERT': '',
            'PGCHANNELBINDING': '',
            'PGREQUIREAUTH': '',
            'PGSSLMINPROTOCOLVERSION': '',
        }
        with tempfile.TemporaryDirectory(prefix='migrate-2800-did-') as tmp:
            mig_dir = self._make_migration_dir(Path(tmp))
            captured: dict[str, object] = {}

            def fake_execvp(file, args):
                captured['env'] = dict(os.environ)
                raise RuntimeError('execvp_intercepted')

            env = {
                'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine',
                **strict_ambient,
            }
            with (
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch.object(sys, 'argv', ['migrate.py', str(mig_dir)]),
                mock.patch.object(self.migrate, 'dsn_env', return_value=dict(synthesized_pg_env)),
                mock.patch.object(os, 'execvp', side_effect=fake_execvp),
                mock.patch.object(os, 'dup2'),
            ):
                with self.assertRaisesRegex(RuntimeError, 'execvp_intercepted'):
                    self.migrate.main()

            child_env = captured['env']
            for key, expected in strict_ambient.items():
                self.assertEqual(
                    child_env.get(key),
                    expected,
                    f'defense-in-depth failed: empty pg_env[{key!r}] overwrote ambient TLS',
                )


if __name__ == '__main__':
    unittest.main()
