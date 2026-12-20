"""Zero-DB regression tests for #1452 (fictional_role closed-DB confinement) and #556 (foreign runner -> bundle).

Zero-DB tests (discovered by ``road/suite.py --no-database``). Every host,
credential, release version, database name, and path witness here is fictional.
"""
from __future__ import annotations

import contextlib
import errno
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

    def __init__(
        self,
        current_db: str,
        databases: list[dict[str, object]],
        *,
        existing_roles: set[str] | None = None,
    ):
        self.current_db = current_db
        self.databases = list(databases)
        self.existing_roles = (
            set(existing_roles)
            if existing_roles is not None
            else {'postgres', 'owner', 'rdsadmin', 'spine_app', 'spine_console_reader'}
        )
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
        normalized = ' '.join(sql_text.split())
        # Distinguish whether ownership/grant checks apply across ALL other DBs (incl. closed templates)
        # vs gated behind WHERE (datallowconn OR NOT datistemplate).
        gated_by_allowconn_or_nontempl = bool(
            re.search(r'\bWHERE\s+\(datallowconn OR NOT datistemplate\)', normalized)
        )
        only_connectable = bool(re.search(r'\bWHERE\s+datallowconn\b', normalized)) and not gated_by_allowconn_or_nontempl
        connect_checks_closed_non_templates = (
            '(datallowconn OR NOT datistemplate)' in normalized
            or '(NOT datistemplate OR datallowconn)' in normalized
        )
        checks_app_owner = (
            "pg_get_userbyid(datdba) = 'spine_app'" in normalized
            or "pg_get_userbyid(datdba) IN ('spine_app', 'spine_console_reader')" in normalized
        )
        checks_reader_owner = (
            "pg_get_userbyid(datdba) IN ('spine_app', 'spine_console_reader')" in normalized
            or "pg_get_userbyid(datdba) = 'spine_console_reader'" in normalized
        )
        checks_reader_grant_opt = (
            "'CONNECT WITH GRANT OPTION'" in normalized
            and 'spine_console_reader' in normalized
        )
        reader_grant_guarded = (
            'FROM pg_roles' in normalized
            and "rolname = 'spine_console_reader'" in normalized
        )
        if checks_reader_grant_opt and not reader_grant_guarded and 'spine_console_reader' not in self.existing_roles:
            raise RuntimeError('role "spine_console_reader" does not exist')

        found: list[str] = []
        for db in self.databases:
            if db['datname'] == self.current_db:
                continue
            if only_connectable and not db['datallowconn']:
                continue
            if gated_by_allowconn_or_nontempl and not (db['datallowconn'] or not db['datistemplate']):
                continue

            app_connect_applies = (
                (db['datallowconn'] or not db['datistemplate'])
                if connect_checks_closed_non_templates
                else bool(db['datallowconn'])
            )
            matched = False
            if app_connect_applies and db.get('spine_app_connect'):
                matched = True
            if checks_app_owner and db.get('datdba') == 'spine_app':
                matched = True
            if checks_reader_owner and db.get('datdba') == 'spine_console_reader':
                matched = True
            if (
                checks_reader_grant_opt
                and 'spine_console_reader' in self.existing_roles
                and db.get('reader_connect_grant_option')
            ):
                matched = True
            if matched:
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
        msg = str(ctx.exception)
        self.assertIn('closed_campus_1452', msg)
        self.assertIn('own', msg)
        self.assertIn('reassign ownership', msg)
        self.assertIn('spine_console_reader', msg)
        self.assertFalse(any(stmt.strip().startswith('ALTER ROLE') for stmt in conn.executed))

    def test_closed_template_ownership_and_console_reader_escalation_are_refused(self):
        # 1. Closed template owned by spine_app or spine_console_reader must be refused and named.
        for owner_role in ('spine_app', 'spine_console_reader'):
            with self.subTest(closed_template_owner=owner_role):
                catalog = self._catalog(closed_db_connect=False)
                catalog.append({
                    'datname': 'closed_tmpl_owned_1452',
                    'datallowconn': False,
                    'datistemplate': True,
                    'datdba': owner_role,
                    'spine_app_connect': False,
                })
                conn = _PgDatabaseCatalogConn('fictional_1452', catalog)
                with self.assertRaises(fictional_role.Refused) as ctx:
                    fictional_role.enable_fictional_role(conn, database='fictional_1452')
                self.assertIn('closed_tmpl_owned_1452', str(ctx.exception))
                self.assertIn('reassign ownership', str(ctx.exception))
                self.assertFalse(any(stmt.strip().startswith('ALTER ROLE') for stmt in conn.executed))

        # 2. Closed non-template DB owned by spine_console_reader must be refused and named.
        with self.subTest(closed_db_owner='spine_console_reader'):
            conn = _PgDatabaseCatalogConn(
                'fictional_1452',
                self._catalog(closed_db_connect=False, closed_db_owner='spine_console_reader'),
            )
            with self.assertRaises(fictional_role.Refused) as ctx:
                fictional_role.enable_fictional_role(conn, database='fictional_1452')
            self.assertIn('closed_campus_1452', str(ctx.exception))
            self.assertFalse(any(stmt.strip().startswith('ALTER ROLE') for stmt in conn.executed))

        # 3. Other DB where spine_console_reader holds CONNECT WITH GRANT OPTION must be refused
        #    (both on an open stock DB allowed by the dedicated-cluster check and on a closed DB).
        for target_db in ('postgres', 'closed_campus_1452'):
            with self.subTest(reader_grant_opt_db=target_db):
                catalog = self._catalog(closed_db_connect=False)
                for row in catalog:
                    if row['datname'] == target_db:
                        row['reader_connect_grant_option'] = True
                conn = _PgDatabaseCatalogConn('fictional_1452', catalog)
                with self.assertRaises(fictional_role.Refused) as ctx:
                    fictional_role.enable_fictional_role(conn, database='fictional_1452')
                self.assertIn(target_db, str(ctx.exception))
                self.assertFalse(any(stmt.strip().startswith('ALTER ROLE') for stmt in conn.executed))

        # 4. Guarded pg_roles subquery must not crash if spine_console_reader does not exist in catalog.
        with self.subTest(missing_reader_role=True):
            conn = _PgDatabaseCatalogConn(
                'fictional_1452',
                self._catalog(closed_db_connect=False),
                existing_roles={'postgres', 'owner', 'rdsadmin', 'spine_app'},
            )
            fictional_role.enable_fictional_role(conn, database='fictional_1452')
            self.assertIn('ALTER ROLE spine_app LOGIN', conn.executed)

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

    def test_lstat_non_enoent_errors_fail_closed_in_main_check_release_and_script(self):
        """[P1] ENAMETOOLONG / EACCES / ELOOP during manifest checks must refuse fail-closed, never return False."""
        real_lstat = os.lstat
        env = {
            'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
            'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine?sslmode=verify-full',
        }

        for err_no, err_msg in (
            (errno.ENAMETOOLONG, 'File name too long'),
            (errno.EACCES, 'Permission denied'),
            (errno.ELOOP, 'Too many levels of symbolic links'),
        ):
            def fail_manifest_lstat(path, *args, _err_no=err_no, _err_msg=err_msg, **kwargs):
                if os.fspath(path).endswith(infra_migrate.MANIFEST):
                    raise OSError(_err_no, _err_msg)
                return real_lstat(path, *args, **kwargs)

            with self.subTest(stage='main_unbundled', errno=err_no):
                with (
                    mock.patch.dict(os.environ, env, clear=True),
                    mock.patch.object(sys, 'argv', [str(MIGRATE_PY), str(self.corpus)]),
                    mock.patch.object(os, 'lstat', side_effect=fail_manifest_lstat),
                    mock.patch.object(os, 'execvp') as mock_exec,
                ):
                    with self.assertRaisesRegex(ValueError, 'release manifest presence could not be verified'):
                        infra_migrate.main()
                    mock_exec.assert_not_called()

            with self.subTest(stage='script_unbundled', errno=err_no):
                migs = infra_migrate.capture(self.corpus)
                with mock.patch.object(os, 'lstat', side_effect=fail_manifest_lstat):
                    with self.assertRaisesRegex(ValueError, 'release manifest presence could not be verified'):
                        infra_migrate.script(migs)

            with self.subTest(stage='check_release_root_manifest', errno=err_no):
                with mock.patch.object(os, 'lstat', side_effect=fail_manifest_lstat):
                    with self.assertRaisesRegex(ValueError, 'release manifest presence could not be verified'):
                        infra_migrate.check_release(ROOT, self.named, self.corpus)

    def test_real_near_path_max_bundle_is_refused_before_psql(self):
        """[P1] A real bundle placed near PATH_MAX so <bundle>/RELEASE_MANIFEST.json exceeds PATH_MAX refuses."""
        path_max = os.pathconf(str(self.scratch), 'PC_PATH_MAX')
        if path_max > 2048:
            # Skip deep-dir creation only on filesystems with huge PATH_MAX; simulated ENAMETOOLONG above still runs.
            return
        # Build nested directories under self.scratch so deep_bundle length sits in
        # [path_max - 20, path_max - 15]: deep_bundle/db/migrations (< path_max) opens,
        # while deep_bundle/RELEASE_MANIFEST.json (len + 22 > path_max) triggers real kernel ENAMETOOLONG.
        cur = self.scratch.resolve()
        target_len = path_max - 18
        while len(str(cur)) + 60 < target_len:
            cur = cur / ('d' * 59)
            cur.mkdir()
        rem = target_len - len(str(cur)) - 1
        self.assertGreater(rem, 4)
        deep_bundle = cur / ('b' * rem)
        # Move an already-built bundle into deep_bundle (dir rename stays below path_max).
        staged, _ = self._build_bundle('near-path-max-stage', 'fiction-556pm')
        staged.rename(deep_bundle)
        # Confirm kernel ENAMETOOLONG on the full manifest path while db/migrations opens cleanly.
        with self.assertRaises(OSError) as lstat_exc:
            os.lstat(deep_bundle / 'RELEASE_MANIFEST.json')
        self.assertEqual(lstat_exc.exception.errno, errno.ENAMETOOLONG)
        fd = os.open(deep_bundle / 'db/migrations', os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
        os.close(fd)

        # 1. Direct near-PATH_MAX path to repo runner refuses fail-closed before psql.
        with self.subTest(case='direct_near_path_max'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=deep_bundle / 'db/migrations')
            self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertFalse(self.psql_trace.exists(), 'near-PATH_MAX bundle ran unchecked!')
            self.assertIn('migrate: REFUSED: ', res.stderr)

        # 2. Short symlink pointing to deep_bundle/db/migrations refuses fail-closed before psql.
        short_link = self.scratch / 'short-to-deep'
        short_link.symlink_to(deep_bundle / 'db/migrations')
        with self.subTest(case='short_symlink_to_near_path_max_bundle'):
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=short_link)
            self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertFalse(self.psql_trace.exists(), 'symlinked near-PATH_MAX bundle ran unchecked!')
            self.assertIn('migrate: REFUSED: ', res.stderr)
            for absolute in {str(self.scratch), str(self.scratch.resolve())}:
                self.assertNotIn(absolute, res.stderr)

        # 3. dir_fd-anchored check independently detects ../../RELEASE_MANIFEST.json despite PATH_MAX!
        with self.subTest(case='dir_fd_anchored_detects_manifest_beyond_path_max'):
            runner_stat = os.stat(ROOT)
            dfd = os.open(deep_bundle / 'db/migrations', os.O_RDONLY | os.O_DIRECTORY | os.O_NONBLOCK)
            try:
                with self.assertRaisesRegex(ValueError, "bundle's own infra/migrate.sh"):
                    infra_migrate._check_not_foreign_bundle_fd(runner_stat, dfd)
            finally:
                os.close(dfd)

    def test_toctou_symlink_swap_on_open_cannot_bypass_foreign_bundle_guard(self):
        """[P1] Retargeting a symlink from plain corpus to <bundle>/db/migrations at os.open refuses before psql."""
        # 1. Real isolated subprocess with sys.addaudithook swapping the symlink on the 'open' event.
        swap_link = self.scratch / 'toctou-migs-link'
        swap_link.symlink_to(self.corpus)
        swapped_flag = self.scratch / 'toctou-swapped'
        hold_py = self.scratch / 'toctou-swap.py'
        hold_py.write_text(
            'import os, runpy, sys\n'
            f'TARGET = {str(swap_link)!r}\n'
            f'BUNDLE_MIGS = {str(self.bundle / "db/migrations")!r}\n'
            f'FLAG = {str(swapped_flag)!r}\n'
            'done = [False]\n'
            'def hook(event, args):\n'
            '    if not done[0] and event == "open" and args and isinstance(args[0], (str, os.PathLike)):\n'
            '        if os.fspath(args[0]) == TARGET:\n'
            '            done[0] = True\n'
            '            tmp = TARGET + ".next"\n'
            '            os.symlink(BUNDLE_MIGS, tmp)\n'
            '            os.replace(tmp, TARGET)\n'
            '            with open(FLAG, "w") as f: f.write("swapped\\n")\n'
            'sys.addaudithook(hook)\n'
            'sys.argv = sys.argv[1:]\n'
            'runpy.run_path(sys.argv[0], run_name="__main__")\n',
            encoding='utf-8',
        )
        python3_shim = self.bin_dir / 'python3'
        python3_shim.unlink()
        python3_shim.write_text(
            '#!/usr/bin/env bash\n'
            'flags=()\n'
            'while [[ $# -gt 0 && $1 == -* ]]; do flags+=("$1"); shift; done\n'
            f'exec {sys.executable!r} "${{flags[@]}}" {str(hold_py)!r} "$@"\n',
            encoding='utf-8',
        )
        python3_shim.chmod(0o755)
        try:
            res = self._run_migrate_sh(MIGRATE_SH, migrations_dir=swap_link)
        finally:
            python3_shim.unlink()
            python3_shim.symlink_to(sys.executable)
        self.assertTrue(swapped_flag.exists(), 'audit hook did not trigger symlink swap on open')
        self._assert_foreign_bundle_refused(res)

        # 2. In-process os.open swap also refuses cleanly and leaks zero file descriptors.
        swap_link2 = self.scratch / 'toctou-migs-link-2'
        swap_link2.symlink_to(self.corpus)
        real_open = os.open

        def swap_then_open(path, flags, *args, **kwargs):
            if os.fspath(path) == str(swap_link2):
                tmp = str(swap_link2) + '.next'
                os.symlink(self.bundle / 'db/migrations', tmp)
                os.replace(tmp, swap_link2)
            return real_open(path, flags, *args, **kwargs)

        env = {
            'RUN_GATED_MIGRATE': 'I-AM-THE-GATED-RELEASE-STEP',
            'SPINE_MIGRATE_DATABASE_URL': 'postgresql://owner@rds.example.edu/spine?sslmode=verify-full',
        }
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(sys, 'argv', [str(MIGRATE_PY), str(swap_link2)]),
            mock.patch.object(os, 'open', side_effect=swap_then_open),
            mock.patch.object(os, 'execvp') as mock_exec,
        ):
            with self.assertRaisesRegex(ValueError, "bundle's own infra/migrate.sh"):
                infra_migrate.main()
            mock_exec.assert_not_called()

    def test_inode_identity_accepts_case_variant_and_bind_mount_paths_of_own_bundle(self):
        """[P2] Candidate vs runner root and check_release corpus match by inode (samefile/samestat), not path string."""
        # 1. On case-insensitive filesystems (e.g. macOS APFS), case-variant MIGRATIONS_DIR of own bundle succeeds.
        upper_bundle = self.bundle.parent / self.bundle.name.upper()
        if upper_bundle != self.bundle and upper_bundle.exists() and os.path.samefile(upper_bundle, self.bundle):
            with self.subTest(case='apfs_case_variant_own_bundle'):
                res = self._run_migrate_sh(
                    self.bundle / 'infra/migrate.sh',
                    migrations_dir=upper_bundle / 'db/migrations',
                    release_bundle_env=self.named,
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertTrue(self.psql_trace.exists())

        # 2. Platform-independent bind-mount witness: two distinct path strings sharing (st_dev, st_ino)
        #    are recognized as the same bundle by check_release() even when realpath() differs.
        real_stat = os.stat
        real_realpath = os.path.realpath
        bind_root = self.scratch / 'bind-mount-alias'
        bind_migs = bind_root / 'db/migrations'
        bind_migs.mkdir(parents=True)
        (bind_root / 'RELEASE_MANIFEST.json').write_bytes((self.bundle / 'RELEASE_MANIFEST.json').read_bytes())

        bundle_stat = real_stat(self.bundle)
        bundle_migs_stat = real_stat(self.bundle / 'db/migrations')

        def bind_stat(path, *args, dir_fd=None, **kwargs):
            p = os.fspath(path)
            if dir_fd is None:
                if p == str(bind_root):
                    return bundle_stat
                if p == str(bind_migs):
                    return bundle_migs_stat
            elif p == '../..':
                # Opened bind_migs -> '../..' represents bind_root sharing bundle_stat.
                return bundle_stat
            return real_stat(path, *args, dir_fd=dir_fd, **kwargs)

        def distinct_realpath(path, *args, **kwargs):
            # Force distinct canonical strings to prove identity uses samestat/samefile, never string equality.
            return os.path.abspath(os.fspath(path))

        with (
            mock.patch.object(os, 'stat', side_effect=bind_stat),
            mock.patch.object(os.path, 'realpath', side_effect=distinct_realpath),
        ):
            checked = infra_migrate.check_release(self.bundle, self.named, bind_migs)
            self.assertEqual(checked.version, 'fiction-556a')


if __name__ == '__main__':
    unittest.main(verbosity=2)
