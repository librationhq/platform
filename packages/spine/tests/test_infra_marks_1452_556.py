"""Zero-DB regression tests for #1452 (fictional_role closed-DB confinement) and #556 (foreign runner -> bundle).

Zero-DB tests (discovered by ``road/suite.py --no-database``). Every host,
credential, release version, database name, and path witness here is fictional.
"""
from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from infra import fictional_role  # noqa: E402
from infra import migrate as infra_migrate  # noqa: E402
from infra import release_bundle  # noqa: E402

MIGRATE_SH = ROOT / 'infra' / 'migrate.sh'
MIGRATE_PY = ROOT / 'infra' / 'migrate.py'
INFRA_README = ROOT / 'infra' / 'README.md'

PLACEHOLDER = '(computed by the apply harness at apply time)'
FIXTURE_0001 = (
    'BEGIN;\n'
    'CREATE SCHEMA spine;\n'
    'CREATE TABLE spine.schema_migrations (\n'
    ' version text PRIMARY KEY, file_sha256 text NOT NULL,\n'
    ' applied_at timestamptz NOT NULL DEFAULT now());\n'
    'INSERT INTO spine.schema_migrations (version,file_sha256)\n'
    f" VALUES ('0001','{PLACEHOLDER}');\n"
    'COMMIT;\n'
).encode('utf-8')
FIXTURE_0002 = (
    'BEGIN;\n'
    'SELECT 1;\n'
    'INSERT INTO spine.schema_migrations (version,file_sha256)\n'
    f" VALUES ('0002','{PLACEHOLDER}');\n"
    'COMMIT;\n'
).encode('utf-8')


def _make_short_corpus(directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / '0001_fixture.sql').write_bytes(FIXTURE_0001)
    (directory / '0002_fixture.sql').write_bytes(FIXTURE_0002)
    return directory


class _PgDatabaseCatalogConn:
    """Zero-DB connection stand-in that evaluates pg_database SQL predicates against a fictional catalog."""

    def __init__(self, current_db: str, databases: list[dict[str, object]]):
        self.current_db = current_db
        self.databases = list(databases)
        self.closed = False
        self.broken = False
        self.info = SimpleNamespace(transaction_status=fictional_role.psycopg.pq.TransactionStatus.IDLE)
        self.executed: list[str] = []
        self._step = 0

    @contextlib.contextmanager
    def transaction(self):
        yield self

    def _eval_dedicated_cluster(self, sql_text: str) -> bool:
        only_connectable = bool(re.search(r'\bWHERE\s+datallowconn\b', sql_text))
        for db in self.databases:
            if only_connectable and not db['datallowconn']:
                continue
            name = db['datname']
            if name in (self.current_db, 'postgres'):
                continue
            if db['datistemplate'] and name in ('template0', 'template1'):
                continue
            if name == 'rdsadmin' and db.get('datdba') == 'rdsadmin':
                continue
            return False
        return True

    def _eval_reachable_other_dbs(self, sql_text: str) -> list[str]:
        includes_closed_non_templates = bool(
            re.search(
                r'\bWHERE\s+\(\s*datallowconn\s+OR\s+NOT\s+datistemplate\s*\)'
                r'|\bWHERE\s+\(\s*NOT\s+datistemplate\s+OR\s+datallowconn\s*\)'
                r'|\bWHERE\s+NOT\s+datistemplate\b',
                sql_text,
            )
        )
        checks_owner = "pg_get_userbyid(datdba) = 'spine_app'" in sql_text
        only_connectable = bool(re.search(r'\bWHERE\s+datallowconn\b', sql_text)) and not includes_closed_non_templates
        found: list[str] = []
        for db in self.databases:
            if only_connectable and not db['datallowconn']:
                continue
            if includes_closed_non_templates and not (db['datallowconn'] or not db['datistemplate']):
                continue
            if db['datname'] == self.current_db:
                continue
            if db['spine_app_connect'] or (checks_owner and db.get('datdba') == 'spine_app'):
                found.append(str(db['datname']))
        return sorted(found)

    def execute(self, sql_text: str, params=None):
        self.executed.append(sql_text)
        cur = mock.MagicMock()
        if 'FROM pg_database' in sql_text and 'SELECT NOT EXISTS' in sql_text:
            cur.fetchone.return_value = (self._eval_dedicated_cluster(sql_text),)
        elif 'FROM pg_database' in sql_text and "has_database_privilege('spine_app', oid, 'CONNECT')" in sql_text:
            cur.fetchone.return_value = (self._eval_reachable_other_dbs(sql_text),)
        else:
            cur.fetchone.return_value = (True,)
        return cur


class TestIssue1452FictionalRoleClosedDbConfinement(unittest.TestCase):
    """#1452: closed non-template databases where spine_app holds CONNECT must be refused and named."""

    def _catalog(self, *, closed_db_connect: bool, closed_db_name: str = 'closed_campus_1452',
                 closed_db_owner: str = 'postgres') -> list[dict[str, object]]:
        return [
            {'datname': 'fictional_1452', 'datallowconn': True, 'datistemplate': False,
             'datdba': 'owner', 'spine_app_connect': True},
            {'datname': 'postgres', 'datallowconn': True, 'datistemplate': False,
             'datdba': 'postgres', 'spine_app_connect': False},
            {'datname': 'template1', 'datallowconn': True, 'datistemplate': True,
             'datdba': 'postgres', 'spine_app_connect': False},
            {'datname': 'template0', 'datallowconn': False, 'datistemplate': True,
             'datdba': 'postgres', 'spine_app_connect': True},
            {'datname': 'spine_tmpl_fiction', 'datallowconn': False, 'datistemplate': True,
             'datdba': 'postgres', 'spine_app_connect': True},
            {'datname': closed_db_name, 'datallowconn': False, 'datistemplate': False,
             'datdba': closed_db_owner, 'spine_app_connect': closed_db_connect},
        ]

    def test_closed_non_template_database_with_connect_is_refused_and_named_before_ddl(self):
        conn = _PgDatabaseCatalogConn('fictional_1452', self._catalog(closed_db_connect=True))
        with self.assertRaises(fictional_role.Refused) as ctx:
            fictional_role.enable_fictional_role(conn, database='fictional_1452')
        self.assertIn('closed_campus_1452', str(ctx.exception))
        self.assertFalse(
            any(stmt.strip().startswith(('ALTER ROLE', 'GRANT', 'REVOKE')) for stmt in conn.executed),
            'refusal must happen before enabling LOGIN or modifying grants',
        )

    def test_closed_non_template_database_owned_by_spine_app_is_refused_and_named(self):
        conn = _PgDatabaseCatalogConn(
            'fictional_1452',
            self._catalog(closed_db_connect=False, closed_db_owner='spine_app'),
        )
        with self.assertRaises(fictional_role.Refused) as ctx:
            fictional_role.enable_fictional_role(conn, database='fictional_1452')
        self.assertIn('closed_campus_1452', str(ctx.exception))
        self.assertFalse(any(stmt.strip().startswith('ALTER ROLE') for stmt in conn.executed))

    def test_closed_non_template_database_without_connect_and_closed_templates_are_permitted(self):
        conn = _PgDatabaseCatalogConn('fictional_1452', self._catalog(closed_db_connect=False))
        fictional_role.enable_fictional_role(conn, database='fictional_1452')
        self.assertIn('ALTER ROLE spine_app LOGIN', conn.executed)
        reach_sql = next(
            stmt for stmt in conn.executed if "has_database_privilege('spine_app', oid, 'CONNECT')" in stmt
        )
        self.assertIn('(datallowconn OR NOT datistemplate)', reach_sql)

    def test_cli_refuses_closed_database_and_escapes_control_chars_in_name(self):
        evil_closed = 'closed_\x1b[2K\rdb_1452'
        conn = _PgDatabaseCatalogConn(
            'fictional_1452',
            self._catalog(closed_db_connect=True, closed_db_name=evil_closed),
        )
        ctx_conn = mock.MagicMock()
        ctx_conn.__enter__.return_value = conn
        valid_dsn = 'postgresql://owner@rds.example.edu:5432/fictional_1452?sslmode=verify-full'
        with (
            mock.patch.dict(os.environ, {'SPINE_MIGRATE_DATABASE_URL': valid_dsn}, clear=True),
            mock.patch.object(fictional_role.psycopg, 'connect', return_value=ctx_conn),
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = fictional_role.main(['--database', 'fictional_1452'])
        self.assertEqual(rc, 2)
        self.assertEqual(out.getvalue(), '')
        stderr = err.getvalue()
        self.assertTrue(stderr.startswith('fictional role refused: '), ascii(stderr))
        self.assertIn('closed_', stderr)
        self.assertTrue(stderr.endswith('\n') and stderr[:-1].isascii() and stderr[:-1].isprintable(), ascii(stderr))
        self.assertFalse(any(stmt.strip().startswith('ALTER ROLE') for stmt in conn.executed))


class TestIssue556ForeignRunnerPointedAtReleaseBundle(unittest.TestCase):
    """#556: a foreign runner pointed at a built release bundle's corpus refuses before psql starts."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='infra-556-witness-')
        self.addCleanup(self._tmp.cleanup)
        self.scratch = Path(self._tmp.name)
        self.bash = shutil.which('bash')
        self.assertIsNotNone(self.bash, 'bash is required to drive infra/migrate.sh')

        self.bin_dir = self.scratch / 'bin'
        self.bin_dir.mkdir()
        (self.bin_dir / 'python3').symlink_to(sys.executable)
        self.psql_trace = self.scratch / 'psql-started'
        self.psql_stdin = self.scratch / 'psql-stdin.sql'
        psql_shim = self.bin_dir / 'psql'
        psql_shim.write_text(
            f'#!{sys.executable}\n'
            'import pathlib, sys\n'
            f'pathlib.Path({str(self.psql_trace)!r}).write_text("started\\n", encoding="utf-8")\n'
            f'pathlib.Path({str(self.psql_stdin)!r}).write_bytes(sys.stdin.buffer.read())\n',
            encoding='utf-8',
        )
        psql_shim.chmod(0o755)

        self.corpus = _make_short_corpus(self.scratch / 'plain-corpus')
        self.bundle, self.named = self._build_bundle('bundle-one', 'fiction-556a')

    def _build_bundle(self, label: str, version: str) -> tuple[Path, str]:
        out = self.scratch / label
        sha, count = release_bundle.build(ROOT, self.corpus, version, out)
        self.assertEqual(count, 2)
        return out, f'{version}@{sha}'

    def _run_migrate_sh(
        self,
        runner_script: Path,
        *,
        migrations_dir: Path | str | None = None,
        release_bundle_env: str | None = None,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        self.psql_trace.unlink(missing_ok=True)
        self.psql_stdin.unlink(missing_ok=True)
        env = {
            'PATH': str(self.bin_dir) + os.pathsep + os.environ.get('PATH', os.defpath),
            'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
            'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner:fiction_pw@rds.example.edu:5432/spine?sslmode=verify-full',
            'PYTHONDONTWRITEBYTECODE': '1',
        }
        if migrations_dir is not None:
            env['MIGRATIONS_DIR'] = str(migrations_dir)
        if release_bundle_env is not None:
            env['RELEASE_BUNDLE'] = release_bundle_env
        assert self.bash is not None
        return subprocess.run(
            [self.bash, str(runner_script)],
            env=env,
            cwd=str(cwd) if cwd is not None else None,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def _assert_foreign_bundle_refused(self, res: subprocess.CompletedProcess[str]) -> None:
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(self.psql_trace.exists(), 'psql started for foreign runner pointed at a bundle:\n' + res.stdout)
        self.assertEqual(res.stdout, '')
        self.assertIn(
            "migrate: REFUSED: MIGRATIONS_DIR points to a release bundle; "
            "run that bundle's own infra/migrate.sh with RELEASE_BUNDLE set\n",
            res.stderr,
        )
        for absolute in {str(self.scratch), str(self.scratch.resolve())}:
            self.assertNotIn(absolute, res.stderr, 'refusal must not leak host filesystem paths')

    def test_repo_runner_pointed_at_bundle_corpus_refuses_with_and_without_release_bundle(self):
        for label, named_env in (
            ('unset RELEASE_BUNDLE', None),
            ('valid RELEASE_BUNDLE', self.named),
            ('empty RELEASE_BUNDLE', ''),
        ):
            with self.subTest(label):
                res = self._run_migrate_sh(
                    MIGRATE_SH,
                    migrations_dir=self.bundle / 'db/migrations',
                    release_bundle_env=named_env,
                )
                self._assert_foreign_bundle_refused(res)

    def test_other_bundle_runner_pointed_at_bundle_corpus_refuses_before_psql(self):
        bundle_two, named_two = self._build_bundle('bundle-two', 'fiction-556b')
        for label, named_env in (
            ('unset RELEASE_BUNDLE', None),
            ('target bundle RELEASE_BUNDLE', self.named),
            ('runner bundle RELEASE_BUNDLE', named_two),
        ):
            with self.subTest(label):
                res = self._run_migrate_sh(
                    bundle_two / 'infra/migrate.sh',
                    migrations_dir=self.bundle / 'db/migrations',
                    release_bundle_env=named_env,
                )
                self._assert_foreign_bundle_refused(res)

    def test_symlinked_and_relative_migrations_dir_pointing_into_bundle_refuses_before_psql(self):
        # 1. Direct symlink to <bundle>/db/migrations
        migs_link = self.scratch / 'alias-migrations'
        migs_link.symlink_to(self.bundle / 'db/migrations')
        for named_env in (None, self.named):
            with self.subTest(case='direct_symlink', named=named_env is not None):
                res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=migs_link, release_bundle_env=named_env)
                self._assert_foreign_bundle_refused(res)

        # 2. Symlink to <bundle>/db
        db_link = self.scratch / 'alias-db'
        db_link.symlink_to(self.bundle / 'db')
        with self.subTest(case='parent_dir_symlink'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=db_link / 'migrations')
            self._assert_foreign_bundle_refused(res)

        # 3. Relative MIGRATIONS_DIR from inside <bundle>/db
        with self.subTest(case='relative_from_bundle_db'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir='migrations', cwd=self.bundle / 'db')
            self._assert_foreign_bundle_refused(res)

        # 4. Bundle whose db/migrations was replaced with a symlink to a plain corpus outside the bundle
        tampered_bundle, _ = self._build_bundle('bundle-symlinked-out', 'fiction-556c')
        shutil.rmtree(tampered_bundle / 'db/migrations')
        (tampered_bundle / 'db/migrations').symlink_to(self.corpus)
        with self.subTest(case='bundle_migrations_symlinked_out'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=tampered_bundle / 'db/migrations')
            self._assert_foreign_bundle_refused(res)

        # 5. Bundle whose RELEASE_MANIFEST.json is a dangling symlink still fails closed via lexists()
        dangling_bundle, _ = self._build_bundle('bundle-dangling-manifest', 'fiction-556d')
        (dangling_bundle / 'RELEASE_MANIFEST.json').unlink()
        (dangling_bundle / 'RELEASE_MANIFEST.json').symlink_to(self.scratch / 'does-not-exist.json')
        with self.subTest(case='dangling_manifest_symlink'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=dangling_bundle / 'db/migrations')
            self._assert_foreign_bundle_refused(res)

        # 6. Direct Python call to check_release() with repo root and bundle corpus refuses clearly
        with self.subTest(case='direct_check_release_foreign'):
            with self.assertRaisesRegex(ValueError, "bundle's own infra/migrate.sh"):
                infra_migrate.check_release(ROOT, self.named, self.bundle / 'db/migrations')

        # 7. Empty or NUL-byte MIGRATIONS_DIR fails closed in main() and check_release() without connecting
        with self.subTest(case='empty_or_nul_migrations_dir'):
            for bad_arg in ('', str(self.corpus) + '\x00evil'):
                with (
                    mock.patch.dict(
                        os.environ,
                        {
                            'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
                            'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine?sslmode=verify-full',
                        },
                        clear=True,
                    ),
                    mock.patch.object(sys, 'argv', [str(MIGRATE_PY), bad_arg]),
                    mock.patch.object(os, 'execvp') as mock_exec,
                ):
                    with self.assertRaises(ValueError):
                        infra_migrate.main()
                    mock_exec.assert_not_called()
            with self.assertRaises(ValueError):
                infra_migrate.check_release(ROOT, self.named, '')  # type: ignore[arg-type]

    def test_positive_controls_own_bundle_runner_and_unbundled_runs_preserved(self):
        # 1. Bundle's own runner on its own corpus with RELEASE_BUNDLE set succeeds
        with self.subTest(case='own_bundle_runner_default_dir'):
            res = self._run_migrate_sh(self.bundle / 'infra/migrate.sh', release_bundle_env=self.named)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(self.psql_trace.exists())
            version, sha = self.named.split('@')
            self.assertIn(f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet',
                          res.stdout)
            self.assertIn(f'\\echo migrate: bundle {version} manifest {sha} matches the verified ledger\n'.encode(),
                          self.psql_stdin.read_bytes())

        # 2. Bundle's own runner invoked via a symlink to the bundle directory still succeeds
        bundle_link = self.scratch / 'bundle-root-link'
        bundle_link.symlink_to(self.bundle)
        with self.subTest(case='own_bundle_runner_via_bundle_symlink'):
            res = self._run_migrate_sh(bundle_link / 'infra/migrate.sh', release_bundle_env=self.named)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(self.psql_trace.exists())

        # 3. Repo runner on a plain non-bundle corpus with RELEASE_BUNDLE unset succeeds
        with self.subTest(case='unbundled_plain_corpus'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=self.corpus)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(self.psql_trace.exists())
            self.assertIn('migrate: captured 2 migration files before connecting', res.stdout)

        # 4. Repo runner on plain non-bundle corpus with RELEASE_BUNDLE set keeps exact refusal message
        for named_env in ('', self.named):
            with self.subTest(case='unbundled_with_release_bundle_env', named=named_env):
                res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=self.corpus, release_bundle_env=named_env)
                self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertFalse(self.psql_trace.exists())
                self.assertIn(
                    'migrate: REFUSED: RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the bundle root\n',
                    res.stderr,
                )

        # 5. Bundle's own runner with RELEASE_BUNDLE unset keeps exact refusal message
        with self.subTest(case='own_bundle_without_release_bundle_env'):
            res = self._run_migrate_sh(self.bundle / 'infra/migrate.sh')
            self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertFalse(self.psql_trace.exists())
            self.assertIn(
                'migrate: REFUSED: a release bundle is present; name it in RELEASE_BUNDLE as '
                '<version>@<manifest sha256>\n',
                res.stderr,
            )

        # 6. Bundle's own runner pointed at an outside plain corpus keeps exact refusal message
        with self.subTest(case='own_bundle_pointed_at_plain_corpus'):
            res = self._run_migrate_sh(
                self.bundle / 'infra/migrate.sh',
                migrations_dir=self.corpus,
                release_bundle_env=self.named,
            )
            self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertFalse(self.psql_trace.exists())
            self.assertIn("migrate: REFUSED: MIGRATIONS_DIR is not the bundle's own corpus\n", res.stderr)

    def test_infra_readme_states_bundle_must_run_via_own_migrate_sh_with_release_bundle(self):
        text = INFRA_README.read_text(encoding='utf-8')
        self.assertNotIn("The repository's runner pointed at\n  a bundle's corpus checks none of this.", text)
        self.assertNotIn("The repository's runner pointed at a bundle's corpus checks none of this.", text)
        self.assertIn('infra/migrate.sh', text)
        self.assertIn('RELEASE_BUNDLE', text)
        self.assertRegex(
            text,
            r'built release bundle must be run\s+via its own\s+`infra/migrate\.sh`',
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
