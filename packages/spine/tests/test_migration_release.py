"""Real-PostgreSQL regression coverage for the separate gated release runner.

Uses the ordinary test image, current on-disk migrations and the existing
per-worker container identity, so forced shard cleanup also owns this fixture. The small psql proxy below transports real SQL; its
explicit fault modes exercise capture, final verification and client death.
No SQL results are mocked, no release authority is supplied outside fiction,
and missing Docker/image/runtime dependencies fail rather than skip.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.spine.tests.db_util import IMAGE, CONTAINER, remove_container  # noqa: E402

PLACEHOLDER = '(computed by the apply harness at apply time)'
FIXTURE = f"""BEGIN;
CREATE SCHEMA spine;
CREATE TABLE spine.schema_migrations (
 version text PRIMARY KEY, file_sha256 text NOT NULL,
 applied_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE spine.release_effects (id int NOT NULL);
INSERT INTO spine.release_effects VALUES (1);
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0001','{PLACEHOLDER}');
COMMIT;
"""


def psql_proxy() -> int:
    """Transport the actual runner's psql invocation, with named test faults."""
    args = sys.argv[2:]
    assert args[-2:] == ['-f', '-'], args
    payload = sys.stdin.buffer.read()
    label = os.environ['RELEASE_TEST_LABEL']
    container = os.environ['RELEASE_TEST_CONTAINER']
    assert container == CONTAINER
    assert label.startswith('attempt_') and label[8:].isalnum()
    Path(os.environ['RELEASE_TEST_TRACE']).write_text('psql dispatched\n')
    fault = os.environ.get('RELEASE_TEST_FAULT', '')
    if fault == 'source_edit':
        source = Path(os.environ['MIGRATIONS_DIR']) / '0001_fixture.sql'
        old = source.read_bytes()
        assert old.count(b'VALUES (1)') == 1
        source.write_bytes(old.replace(b'VALUES (1)', b'VALUES (999)'))
    elif fault == 'final_failure':
        marker = b'-- RELEASE_FINAL_VERIFY\n'
        assert payload.count(marker) == 1
        payload = payload.replace(marker, b'SELECT missing_release_final_check();\n')
    elif fault in ('before', 'after', 'locked'):
        if fault == 'locked':
            marker = b'-- RELEASE_LOCKED\n'
        else:
            version = os.environ['RELEASE_TEST_VERSION']
            marker = f'-- RELEASE_{fault.upper()}_COMMIT {version}\n'.encode()
        assert payload.count(marker) == 1
        # The server is idle while psql waits here, so killing the actual
        # client tests disconnect recovery rather than cancelling a SQL sleep.
        checkpoint = f'/tmp/{label}'
        pause = ("\\! sh -c 'echo $$ > " + checkpoint + ".waiter; touch " +
                 checkpoint + ".ready; while ! test -f " + checkpoint +
                 ".resume; do sleep 0.05; done' >/dev/null 2>&1\n").encode()
        payload = payload.replace(marker, pause)
    else:
        assert not fault, fault
    command = [os.environ['RELEASE_TEST_DOCKER'], 'exec', '-i',
               '-e', 'PGCLIENTENCODING=' + os.environ.get('PGCLIENTENCODING', ''),
               container, 'sh', '-c',
               'echo $$ > "$1"; shift; exec psql "$@"', 'release-psql',
               f'/tmp/{label}.client', *args]
    return subprocess.run(command, input=payload).returncode


class MigrationReleaseTests(unittest.TestCase):
    @classmethod
    def command(cls, *args, input=None, check=True, timeout=60):
        result = subprocess.run(args, input=input, text=True, capture_output=True,
                                timeout=timeout)
        if check and result.returncode:
            raise AssertionError(f'{args!r}\nexit {result.returncode}\n'
                                 f'{result.stdout}\n{result.stderr}')
        return result

    @classmethod
    def sql(cls, db, source):
        return cls.command(cls.docker, 'exec', '-i', '-e', 'PGCLIENTENCODING=UTF8',
                           cls.container, 'psql', '-X', '-w', '-U', 'postgres',
                           '-d', db, '-v', 'ON_ERROR_STOP=1', '-qtA',
                           input=source).stdout.strip()

    @classmethod
    def setUpClass(cls):
        cls.docker = shutil.which('docker')
        cls.bash = shutil.which('bash')
        if not cls.docker or not cls.bash:
            raise RuntimeError('Docker and Bash are required for release tests')
        cls.owner = uuid.uuid4().hex
        cls.container = CONTAINER
        cls.command(cls.docker, 'image', 'inspect', IMAGE)
        # Modules run sequentially within a worker. Reset its prior fixture
        # using the same ownership protocol as every start_db() caller. The
        # sealed shard sweep can then remove this fixture after forced death.
        # `remove_container()`, not `stop_db()`: since the template (db_util,
        # 2026-11-03) `stop_db()` ends a class's database and keeps the
        # container for the process's next class; this fixture needs the
        # container NAME itself free, and its own cleanup removes what it runs.
        remove_container()
        cls.temp = tempfile.TemporaryDirectory(prefix='spine-release-test-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.scratch = Path(cls.temp.name)
        cls.bin = cls.scratch / 'bin'
        cls.bin.mkdir()
        # The wrapper requires python3. Bind it to the interpreter actually
        # running this test on macOS and CI, without a machine-specific path.
        (cls.bin / 'python3').symlink_to(sys.executable)
        proxy = cls.bin / 'psql'
        proxy.write_text('#!' + sys.executable + '\nimport runpy, sys\n'
                         'sys.argv.insert(1, "--psql")\n'
                         'runpy.run_path(' + repr(str(Path(__file__).resolve())) +
                         ', run_name="__main__")\n')
        proxy.chmod(0o755)
        cls.addClassCleanup(cls.stop_container)
        # Reap orphaned psql command descendants outside the postmaster: as
        # PID 1, PostgreSQL treats their nonzero exits as server crashes.
        cls.command(cls.docker, 'run', '-d', '--init', '--pull=never', '--name', cls.container,
                    '--label', 'libration.release-test-owner=' + cls.owner,
                    '--network', 'none', '--memory', '1g', '--cpus', '2',
                    '--pids-limit', '128', '--read-only',
                    '--tmpfs', '/var/lib/postgresql:rw,nosuid,nodev,size=512m',
                    '--tmpfs', '/var/run/postgresql:rw,nosuid,nodev',
                    '--tmpfs', '/tmp:rw,nosuid,nodev',
                    '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', IMAGE)
        for _ in range(100):
            if not cls.command(cls.docker, 'exec', cls.container, 'pg_isready',
                               '-h', '127.0.0.1', '-U', 'postgres', check=False).returncode:
                break
            time.sleep(.1)
        else:
            raise RuntimeError('Owned PostgreSQL never became ready')
        shape = json.loads(cls.command(cls.docker, 'inspect', cls.container).stdout)[0]
        assert shape['HostConfig']['NetworkMode'] == 'none'
        assert not shape['HostConfig']['PortBindings']
        print('migration-release:', cls.container, shape['Image'],
              cls.sql('postgres', 'SELECT version()'), flush=True)

    @classmethod
    def stop_container(cls):
        inspected = cls.command(cls.docker, 'inspect', '--format',
                                '{{json .Config.Labels}}', cls.container, check=False)
        if inspected.returncode:
            names = cls.command(cls.docker, 'ps', '-a', '--format', '{{.Names}}').stdout.splitlines()
            if cls.container not in names:
                return  # Startup failed before creating a container.
            raise RuntimeError('Could not establish test container ownership for cleanup')
        if json.loads(inspected.stdout).get('libration.release-test-owner') != cls.owner:
            raise RuntimeError('Refusing cleanup of an unowned container')
        cls.command(cls.docker, 'rm', '-f', '-v', cls.container)
        print('migration-release: cleaned', cls.container, flush=True)

    def setUp(self):
        self.processes = []
        self.db = 'release_' + uuid.uuid4().hex
        self.sql('postgres', 'CREATE DATABASE ' + self.db)
        self.addCleanup(self.sql, 'postgres', 'DROP DATABASE ' + self.db + ' WITH (FORCE)')
        self.addCleanup(self.stop_processes)
        self.directory = self.scratch / self.db
        self.directory.mkdir()
        self.first = self.directory / '0001_fixture.sql'
        self.first.write_text(FIXTURE, encoding='utf-8')

    def stop_processes(self):
        for proc, label in self.processes:
            if proc.poll() is None:
                self.kill_client(label)
                try:
                    proc.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.communicate(timeout=10)

    def start(self, fault='', version='0002', *, gate=True, owner_dsn=True, database=None):
        label = 'attempt_' + uuid.uuid4().hex
        trace = self.scratch / label
        env = {k: v for k, v in os.environ.items() if not k.startswith('PG')}
        env.update(PATH=str(self.bin) + os.pathsep + os.environ.get('PATH', os.defpath),
                   RUN_GATED_MIGRATE='I-AM-THE-GATED-RELEASE-STEP' if gate else '',
                   SPINE_MIGRATE_DATABASE_URL=(
                       f'postgresql://postgres@/{database or self.db}?application_name={label}'
                       if owner_dsn else ''),
                   SPINE_DATABASE_URL='postgresql://postgres@/' + self.db,
                   MIGRATIONS_DIR=str(self.directory),
                   RELEASE_TEST_LABEL=label, RELEASE_TEST_TRACE=str(trace),
                   RELEASE_TEST_DOCKER=self.docker, RELEASE_TEST_CONTAINER=self.container,
                   RELEASE_TEST_FAULT=fault, RELEASE_TEST_VERSION=version,
                   PGCLIENTENCODING='LATIN1', PYTHONDONTWRITEBYTECODE='1')
        proc = subprocess.Popen([self.bash, str(ROOT / 'infra/migrate.sh')], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.processes.append((proc, label))
        return proc, label, trace

    def finish(self, running, success=True):
        proc, label, trace = running
        out, err = proc.communicate(timeout=90)
        if success:
            self.assertEqual(proc.returncode, 0, out + err)
        else:
            self.assertNotEqual(proc.returncode, 0, out + err)
            self.assertNotIn('migrate: verified', out)
        return out, err, trace.exists()

    def run_release(self, fault='', *, success=True, **kwargs):
        return self.finish(self.start(fault, **kwargs), success=success)

    def append(self, version, body=''):
        path = self.directory / f'{version:04d}_fixture.sql'
        path.write_text('BEGIN;\n' + body +
                        f"\nINSERT INTO spine.schema_migrations (version,file_sha256) "
                        f"VALUES ('{version:04d}','{PLACEHOLDER}');\nCOMMIT;\n",
                        encoding='utf-8')
        return path

    def ledger(self):
        return self.sql(self.db, 'SELECT version,file_sha256,applied_at '
                        'FROM spine.schema_migrations ORDER BY version')

    def effects(self):
        return self.sql(self.db, 'SELECT id FROM spine.release_effects ORDER BY id')

    def wait_for(self, predicate, description):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(.05)
        self.fail('Timed out waiting for ' + description)

    def checkpoint(self, label):
        self.wait_for(lambda: not self.command(self.docker, 'exec', self.container,
                      'test', '-f', '/tmp/' + label + '.ready', check=False).returncode,
                      'psql checkpoint ' + label)

    def resume(self, label):
        self.command(self.docker, 'exec', self.container,
                     'touch', '/tmp/' + label + '.resume')

    def kill_client(self, label, required=False):
        # These are PIDs written by this attempt inside its owned container.
        for suffix in ('client', 'waiter'):
            result = self.command(self.docker, 'exec', self.container, 'cat',
                                  '/tmp/' + label + '.' + suffix, check=False)
            if required:
                self.assertEqual(result.returncode, 0, result.stderr)
            if result.returncode == 0:
                pid = result.stdout.strip()
                self.assertRegex(pid, r'^[1-9][0-9]*$')
                self.command(self.docker, 'exec', self.container, 'sh', '-c',
                             'kill -KILL "$1"', 'release-test-kill', pid, check=required)

    def test_current_corpus_bootstrap_and_unchanged_repeat(self):
        self.first.unlink()
        sources = sorted((ROOT / 'db/migrations').glob('*.sql'))
        self.assertTrue(sources, 'The release corpus must not be empty')
        expected = []
        for source in sources:
            body = source.read_bytes()
            (self.directory / source.name).write_bytes(body)
            expected.append(source.name[:4] + '|' + hashlib.sha256(body).hexdigest())
        self.run_release()
        self.assertEqual(self.sql(self.db, 'SELECT version,file_sha256 FROM '
                                  'spine.schema_migrations ORDER BY version'), '\n'.join(expected))
        before = self.ledger()
        self.run_release()
        self.assertEqual(self.ledger(), before, 'repeat must preserve every timestamp and hash')
        print('migration-release: current corpus', len(sources), 'hashes and repeat verified', flush=True)

    def test_pending_suffix_runs_once(self):
        self.run_release()
        prefix = self.ledger()
        self.append(2, 'INSERT INTO spine.release_effects VALUES (2);')
        self.run_release()
        before = self.ledger()
        self.run_release()
        self.assertEqual(self.ledger(), before)
        self.assertEqual(before.splitlines()[0], prefix)
        self.assertEqual(self.effects(), '1\n2')

    def test_changed_applied_source_refuses_without_rewriting_history(self):
        self.run_release()
        before = self.ledger()
        self.first.write_bytes(self.first.read_bytes() + b'-- changed historical source\n')
        self.append(2, 'INSERT INTO spine.release_effects VALUES (2);')
        self.run_release(success=False)
        self.assertEqual(self.ledger(), before)
        self.assertEqual(self.effects(), '1')

    def test_ledger_corruption_refuses_before_pending_effect(self):
        mutations = (
            "UPDATE spine.schema_migrations SET file_sha256='changed' WHERE version='0001'",
            f"UPDATE spine.schema_migrations SET file_sha256='{PLACEHOLDER}' WHERE version='0001'",
            "DELETE FROM spine.schema_migrations WHERE version='0001'",
            "INSERT INTO spine.schema_migrations (version,file_sha256) VALUES ('9999','unknown')",
        )
        self.append(2)
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                self.sql(self.db, 'DROP SCHEMA IF EXISTS spine CASCADE')
                pending = self.directory / '0003_fixture.sql'
                pending.unlink(missing_ok=True)
                self.run_release()
                self.sql(self.db, mutation)
                before = self.ledger()
                self.append(3, 'INSERT INTO spine.release_effects VALUES (3);')
                self.run_release(success=False)
                self.assertEqual(self.ledger(), before)
                self.assertEqual(self.effects(), '1')

    def test_ambiguous_existing_schema_and_empty_ledger_refuse(self):
        for with_ledger in (False, True):
            with self.subTest(with_ledger=with_ledger):
                self.sql(self.db, 'DROP SCHEMA IF EXISTS spine CASCADE; CREATE SCHEMA spine;')
                if with_ledger:
                    self.sql(self.db, 'CREATE TABLE spine.schema_migrations '
                             '(version text PRIMARY KEY,file_sha256 text NOT NULL)')
                self.run_release(success=False)
                self.assertEqual(self.sql(self.db, "SELECT to_regclass('spine.release_effects') IS NULL"), 't')

    def test_failed_pending_transaction_rolls_back_and_retries(self):
        self.append(2, 'CREATE TABLE spine.pending_effect(id int); SELECT missing_release_function();')
        self.append(3, 'CREATE TABLE spine.later_effect(id int);')
        self.run_release(success=False)
        prefix = self.ledger()
        self.assertEqual(len(prefix.splitlines()), 1)
        self.assertEqual(self.sql(self.db, "SELECT to_regclass('spine.pending_effect') IS NULL "
                                  "AND to_regclass('spine.later_effect') IS NULL"), 't')
        self.append(2, 'CREATE TABLE spine.pending_effect(id int);')
        self.run_release()
        self.assertEqual(len(self.ledger().splitlines()), 3)
        self.assertEqual(self.ledger().splitlines()[0], prefix)

    def test_wrong_self_record_rolls_back_effect_and_stops_suffix(self):
        self.append(2, 'CREATE TABLE spine.wrong_effect(id int);').write_text(
            'BEGIN; CREATE TABLE spine.wrong_effect(id int); '
            f"INSERT INTO spine.schema_migrations (version,file_sha256) VALUES ('0003','{PLACEHOLDER}'); COMMIT;")
        self.run_release(success=False)
        self.assertEqual(len(self.ledger().splitlines()), 1)
        self.assertEqual(self.sql(self.db, "SELECT to_regclass('spine.wrong_effect') IS NULL"), 't')

    def test_session_lock_excludes_contenders_before_and_between_commits(self):
        self.append(2, 'INSERT INTO spine.release_effects VALUES (2);')
        for fault in ('locked', 'after'):
            with self.subTest(checkpoint=fault):
                first = self.start(fault, version='0001')
                self.checkpoint(first[1])
                if fault == 'locked':
                    self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')
                else:
                    self.assertEqual(len(self.ledger().splitlines()), 1)
                _, error, _ = self.run_release(success=False)
                self.assertIn('release lock busy', error)
                self.resume(first[1])
                self.finish(first)
                self.run_release()
                self.assertEqual(self.effects(), '1\n2')
                if fault == 'locked':
                    self.sql(self.db, 'DROP SCHEMA spine CASCADE')

    def test_client_death_before_and_after_commit_preserves_recoverable_prefix(self):
        # Client disconnect must not restart unrelated PostgreSQL backends.
        # The postmaster survives an internal restart, so its start time and
        # Docker's restart count cannot witness this continuity requirement.
        restart_marker = 'all server processes terminated; reinitializing'
        logs = self.command(self.docker, 'logs', self.container)
        restarts_before = (logs.stdout + logs.stderr).count(restart_marker)
        for bootstrap in (True, False):
            for fault in ('before', 'after'):
                with self.subTest(bootstrap=bootstrap, checkpoint=fault):
                    self.sql(self.db, 'DROP SCHEMA IF EXISTS spine CASCADE')
                    for file in self.directory.glob('000[23]_fixture.sql'):
                        file.unlink()
                    prefix = ''
                    if not bootstrap:
                        self.run_release()
                        prefix = self.ledger()
                        self.append(2, 'INSERT INTO spine.release_effects VALUES (2);')
                    version = '0001' if bootstrap else '0002'
                    self.append(2 if bootstrap else 3, 'CREATE TABLE spine.after_interruption(id int);')
                    first = self.start(fault, version=version)
                    self.checkpoint(first[1])
                    self.kill_client(first[1], required=True)
                    self.finish(first, success=False)
                    self.wait_for(lambda: self.sql('postgres',
                        "SELECT count(*) FROM pg_stat_activity WHERE application_name='" + first[1] + "'") == '0',
                        'client disconnect')
                    if bootstrap and fault == 'before':
                        self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')
                    else:
                        expected = (0 if bootstrap else 1) + (fault == 'after')
                        self.assertEqual(len(self.ledger().splitlines()), expected)
                        if prefix:
                            self.assertEqual(self.ledger().splitlines()[0], prefix)
                        self.assertEqual(self.sql(self.db, "SELECT to_regclass('spine.after_interruption') IS NULL"), 't')
                    self.run_release()
                    before = self.ledger()
                    self.run_release()
                    self.assertEqual(self.ledger(), before)
                    self.assertEqual(self.effects(), '1' if bootstrap else '1\n2')
                    if prefix:
                        self.assertEqual(before.splitlines()[0], prefix)
        logs = self.command(self.docker, 'logs', self.container)
        self.assertEqual((logs.stdout + logs.stderr).count(restart_marker), restarts_before,
                         'Client death restarted PostgreSQL backends:\n' +
                         logs.stdout + logs.stderr)

    def test_hash_binds_executed_capture_when_source_changes_after_capture(self):
        digest = hashlib.sha256(self.first.read_bytes()).hexdigest()
        self.run_release('source_edit')
        self.assertNotEqual(hashlib.sha256(self.first.read_bytes()).hexdigest(), digest)
        self.assertEqual(self.sql(self.db, 'SELECT file_sha256 FROM spine.schema_migrations'), digest)
        self.assertEqual(self.effects(), '1', 'the edited value 999 must not execute')
        before = self.ledger()
        self.run_release(success=False)
        self.assertEqual(self.ledger(), before)

    def test_required_final_query_failure_is_failure_then_honest_repeat(self):
        _, error, _ = self.run_release('final_failure', success=False)
        self.assertIn('missing_release_final_check', error)
        before = self.ledger()
        self.assertEqual(len(before.splitlines()), 1, 'migration committed before final verification')
        self.run_release()
        self.assertEqual(self.ledger(), before)
        self.assertEqual(self.effects(), '1')

    def test_gate_owner_dsn_and_connection_failure(self):
        for kwargs in ({'gate': False}, {'owner_dsn': False}):
            with self.subTest(kwargs=kwargs):
                _, _, dispatched = self.run_release(success=False, **kwargs)
                self.assertFalse(dispatched, 'app DSN alone cannot authorize migration')
        self.run_release(success=False, database='absent_' + self.db)
        self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')

    def test_invalid_filenames_and_transaction_envelopes_refuse_before_connection(self):
        for bad_name in ('0001_duplicate.sql', '0003_gap.sql', '0002_bad-name.sql'):
            with self.subTest(filename=bad_name):
                path = self.directory / bad_name
                path.write_text(FIXTURE)
                _, _, dispatched = self.run_release(success=False)
                self.assertFalse(dispatched)
                path.unlink()
        for source in (
            'BEGIN; SELECT 1; COMMIT; SELECT 2; COMMIT;',
            'BEGIN; SELECT 1; COMMIT AND CHAIN;',
            'BEGIN; SELECT 1; ROLLBACK;',
            "BEGIN; PREPARE TRANSACTION 'migration'; COMMIT;",
            'BEGIN;\n\\quit\nCOMMIT;',
            'BEGIN; DO $body$ BEGIN; END; COMMIT;',
            'BEGIN; /* COMMIT;',
            "BEGIN; SELECT 'COMMIT;",
            "BEGIN; SELECT E'first part '\n 'continued quote\\\' COMMIT; remains string'; COMMIT;",
        ):
            with self.subTest(source=source):
                self.first.write_text(source)
                _, _, dispatched = self.run_release(success=False)
                self.assertFalse(dispatched)
        self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')

    def test_cr_reset_and_unicode_escape_boundary_failures_refuse_before_connection(self):
        self.sql('postgres', 'ALTER DATABASE ' + self.db + ' SET standard_conforming_strings=off')
        failures = [
            '-- ordinary comment\rCOMMIT; BEGIN;\nSELECT missing_review_boundary_function();',
            "RESET ALL;\nSELECT 'first\\' || '; COMMIT; BEGIN; --';\nSELECT missing_review_reset_function();",
            "CREATE DOMAIN éE AS text;\nSELECT éE'first\\'; COMMIT; --';\nSELECT missing_review_unicode_function();",
        ]
        failures += [space + 'COMMIT; SELECT missing_control_whitespace_function();' for space in ('\v', '\f')]
        failures += [f"CREATE DOMAIN {name} AS text; SELECT {name}'first\\'; COMMIT; --';"
                     for name in ('aE', '_E', 'a_e', 'a$E', 'field9E', 'fooéE', 'e\u0301E', '漢E', '𐐀E', 'foöe')]
        for body in failures:
            with self.subTest(body=body):
                self.first.write_text(FIXTURE.replace('VALUES (1);', 'VALUES (1);\n' + body), encoding='utf-8')
                _, error, dispatched = self.run_release(success=False)
                self.assertIn('REFUSED', error)
                self.assertFalse(dispatched)
                self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')

    def test_parsing_controls_refuse_and_non_utf8_server_is_not_accepted(self):
        for body in (
            'RESET client_encoding;', 'DISCARD ALL;', "SET client_encoding='LATIN1';",
            "SET LOCAL client_encoding='LATIN1';", "SET NAMES 'LATIN1';",
            'SET standard_conforming_strings=off;', 'SET backslash_quote=off;',
            "SET SCHEMA 'public';", "SELECT pg_catalog.set_config('client_encoding','LATIN1',false);",
            "SELECT set_config('app.tenant_id','',true);",
        ):
            with self.subTest(body=body):
                self.first.write_text(FIXTURE.replace('BEGIN;', 'BEGIN;\n' + body, 1))
                _, _, dispatched = self.run_release(success=False)
                self.assertFalse(dispatched)
        self.first.write_text(FIXTURE)
        ascii_db = 'ascii_' + uuid.uuid4().hex
        self.sql('postgres', 'CREATE DATABASE ' + ascii_db +
                 " TEMPLATE template0 ENCODING 'SQL_ASCII' LC_COLLATE 'C' LC_CTYPE 'C'")
        self.addCleanup(self.sql, 'postgres', 'DROP DATABASE ' + ascii_db + ' WITH (FORCE)')
        _, error, _ = self.run_release(success=False, database=ascii_db)
        self.assertIn('UTF8 client/server and known string parsing are required', error)
        self.assertEqual(self.sql(ascii_db, "SELECT to_regnamespace('spine') IS NULL"), 't')

    def test_encoded_direct_parsing_control_cannot_escape_transaction(self):
        source = FIXTURE.replace('INSERT INTO spine.release_effects VALUES (1);',
            r'''INSERT INTO spine.release_effects VALUES (1);
SELECT U&"set\005fconfig"('standard_' || 'conforming_strings', 'off', false);
SELECT 'first\' || '; COMMIT; BEGIN; --';
SELECT missing_encoded_control_function();''')
        self.first.write_bytes(source.encode('utf-8'))
        self.run_release(success=False)
        self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NOT NULL"),
                         'f', 'encoded direct parsing control must not enable a premature COMMIT')

    def test_parser_defaults_are_bound_with_utf8_and_real_escape_strings(self):
        for setting in ("client_encoding='LATIN1'", 'standard_conforming_strings=off', 'backslash_quote=off'):
            self.sql('postgres', 'ALTER DATABASE ' + self.db + ' SET ' + setting)
        self.append(2, r"""SET LOCAL app.tenant_id = '';
CREATE TABLE spine.bound_environment (label text, escaped text, ordinary text);
INSERT INTO spine.bound_environment VALUES ('café', E'quote\'', 'one\' || 'two');""")
        self.run_release()
        self.assertEqual(self.sql(self.db, "SET client_encoding='UTF8'; SELECT label,escaped,ordinary FROM spine.bound_environment"),
                         "café|quote'|one\\two")

    def test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash(self):
        source = FIXTURE.replace('VALUES (1);', r'''VALUES (1);
-- café éE' COMMIT; 世界 🕊
/* outer café /* nested 漢E' COMMIT; */ end */
CREATE DOMAIN "éE" AS text;
CREATE FUNCTION spine."résumé"() RETURNS text LANGUAGE sql AS $body$
 SELECT 'café 世界';
$body$;
CREATE TABLE spine."café" (txt text, typed text, body text, escaped text);
INSERT INTO spine."café" VALUES ('café — 世界 🕊', "éE"'first\', spine."résumé"(), E'quote\' COMMIT; remains string');
CREATE TABLE spine."COMMIT;" ("BEGIN;" int);
SELECT 'doubled '' COMMIT;';
''').replace('BEGIN;\n', '-- envelope\rBEGIN;\n', 1).replace('\nCOMMIT;\n', '\n-- terminal\r\nCOMMIT;\n')
        self.first.write_bytes(source.encode('utf-8'))
        self.run_release()
        self.assertEqual(self.sql(self.db, 'SELECT txt,typed,body,escaped FROM spine."café"'),
                         "café — 世界 🕊|first\\|café 世界|quote' COMMIT; remains string")
        self.assertEqual(self.sql(self.db, 'SELECT file_sha256 FROM spine.schema_migrations'),
                         hashlib.sha256(source.encode('utf-8')).hexdigest())


if __name__ == '__main__':
    if sys.argv[1:2] == ['--psql']:
        raise SystemExit(psql_proxy())
    unittest.main(verbosity=2)
