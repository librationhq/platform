"""Real-PostgreSQL regression coverage for the separate gated release runner.

Uses the ordinary test image, current on-disk migrations and the existing
per-worker container identity, so forced shard cleanup also owns this fixture. The small psql proxy below transports real SQL; its
explicit fault modes exercise capture, final verification and client death.
No SQL results are mocked, no release authority is supplied outside fiction,
and missing Docker/image/runtime dependencies fail rather than skip.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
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
SECOND = f"""BEGIN;
INSERT INTO spine.release_effects VALUES (2);
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0002','{PLACEHOLDER}');
COMMIT;
"""
BUNDLER = ROOT / 'infra/release_bundle.py'
BUILT = re.compile(r'release-bundle: built (\S+) manifest ([0-9a-f]{64}) \(([0-9]+) migrations\)\n')


def fixture_corpus(directory: Path, second=SECOND) -> Path:
    """A two-migration fiction corpus outside the repository: FIXTURE as 0001, `second` as 0002."""
    directory.mkdir(parents=True)
    (directory / '0001_fixture.sql').write_text(FIXTURE, encoding='utf-8')
    (directory / '0002_fixture.sql').write_text(second, encoding='utf-8')
    return directory


def bundler(*args):
    """The bundle builder's own command line, as an operator runs it."""
    return subprocess.run([sys.executable, str(BUNDLER), *map(str, args)],
                          capture_output=True, text=True, timeout=60)


def appended(rel, tail):
    """A change to one bundle file after its build: `tail` appended."""
    return lambda root: (root / rel).write_bytes((root / rel).read_bytes() + tail)


def tree(directory: Path) -> dict:
    return {p.relative_to(directory).as_posix(): p.read_bytes()
            for p in sorted(directory.rglob('*')) if p.is_file()}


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
    elif fault in ('before', 'after', 'locked', 'bridge_before', 'bridge_after', 'bridge_complete'):
        if fault == 'bridge_before':
            marker = b'COMMIT;\n-- A lost acknowledgement'
        elif fault == 'bridge_after':
            marker = b'-- A lost acknowledgement'
        elif fault == 'bridge_complete':
            marker = b'-- RELEASE_AFTER_BRIDGE 0046\n'
        elif fault == 'locked':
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
        payload = payload.replace(marker, pause + marker if fault == 'bridge_before' else pause)
    else:
        assert not fault, fault
    command = [os.environ['RELEASE_TEST_DOCKER'], 'exec', '-i',
               '-e', 'PGCLIENTENCODING=' + os.environ.get('PGCLIENTENCODING', ''),
               container, 'sh', '-c',
               'echo $$ > "$1"; shift; exec psql "$@"', 'release-psql',
               f'/tmp/{label}.client', *args]
    return subprocess.run(command, input=payload).returncode


class _MigrationReleaseFixture(unittest.TestCase):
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
        # `remove_container()`, not `stop_db()`: this fixture needs the
        # container NAME itself free.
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

    def start(self, fault='', version='0002', *, gate=True, owner_dsn=True, database=None,
              bundle=None, named=None, migrations_dir=None):
        label = 'attempt_' + uuid.uuid4().hex
        trace = self.scratch / label
        env = {k: v for k, v in os.environ.items()
               if not k.startswith('PG') and k not in ('RELEASE_BUNDLE', 'MIGRATIONS_DIR')}
        env.update(PATH=str(self.bin) + os.pathsep + os.environ.get('PATH', os.defpath),
                   RUN_GATED_MIGRATE='I-AM-THE-GATED-RELEASE-STEP' if gate else '',
                   SPINE_MIGRATE_DATABASE_URL=(
                       f'postgresql://postgres@/{database or self.db}?application_name={label}'
                       if owner_dsn else ''),
                   SPINE_DATABASE_URL='postgresql://postgres@/' + self.db,
                   RELEASE_TEST_LABEL=label, RELEASE_TEST_TRACE=str(trace),
                   RELEASE_TEST_DOCKER=self.docker, RELEASE_TEST_CONTAINER=self.container,
                   RELEASE_TEST_FAULT=fault, RELEASE_TEST_VERSION=version,
                   PGCLIENTENCODING='LATIN1', PYTHONDONTWRITEBYTECODE='1')
        # A bundle runs its own migrate.sh on its own corpus unless the test names another.
        if migrations_dir is not None or bundle is None:
            env['MIGRATIONS_DIR'] = str(migrations_dir or self.directory)
        if named is not None:
            env['RELEASE_BUNDLE'] = named
        proc = subprocess.Popen([self.bash, str((bundle or ROOT) / 'infra/migrate.sh')], env=env,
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

class MigrationReleaseTests(_MigrationReleaseFixture):
    def test_current_corpus_bootstrap_and_unchanged_repeat(self):
        self.first.unlink()
        sources = sorted((ROOT / 'db/migrations').glob('*.sql'))
        self.assertTrue(sources, 'The release corpus must not be empty')
        expected = []
        for source in sources:
            body = source.read_bytes()
            (self.directory / source.name).write_bytes(body)
            expected.append(source.name[:4] + '|' + hashlib.sha256(body).hexdigest())
        cold, _, _ = self.run_release()
        self.assertEqual(cold.count('BOOTSTRAP_COMMITTED:'), 1)
        receipt = json.loads(next(line.split(':',1)[1] for line in cold.splitlines()
                                  if line.startswith('BOOTSTRAP_COMMITTED:')))
        self.assertGreater(receipt['targets'], 0)
        self.assertEqual(self.sql(self.db, 'SELECT version,file_sha256 FROM '
                                  'spine.schema_migrations ORDER BY version'), '\n'.join(expected))
        before = self.ledger()
        repeated, _, _ = self.run_release()
        self.assertNotIn('BOOTSTRAP_COMMITTED:', repeated)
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


class BootstrapPending47Recovery(_MigrationReleaseFixture):
    def test_interrupted0046_refuses_broader_backlog_then_resumes0047_without_bridge(self):
        """An exact committed46 prefix is an upgrade, never a historical bridge retry.

        Stop the real client after0046 COMMIT with0047 pending. A natural
        intake_meta backlog must refuse without repair; after removing only
        that fixture, the pending0047 must apply without a bridge or receipt.
        """
        self.first.unlink()
        sources = sorted((ROOT / 'db/migrations').glob('*.sql'))
        self.assertEqual([p.name[:4] for p in sources[:47]],
                         [f'{n:04d}' for n in range(1, 48)])
        for source in sources[:45]:
            (self.directory / source.name).write_bytes(source.read_bytes())
        self.run_release()
        original45 = self.ledger()
        self.assertEqual(len(original45.splitlines()), 45)
        for source in sources[45:47]:
            (self.directory / source.name).write_bytes(source.read_bytes())
        running = self.start('after', version='0046')
        self.checkpoint(running[1])
        self.kill_client(running[1], required=True)
        out, _, dispatched = self.finish(running, success=False)
        self.assertTrue(dispatched)
        self.assertEqual(out.count('BOOTSTRAP_COMMITTED:'), 1)
        self.wait_for(lambda: self.sql('postgres',
            "SELECT count(*) FROM pg_stat_activity WHERE application_name='" + running[1] + "'") == '0',
            '0046 client disconnect')
        prefix46 = self.ledger()
        self.assertEqual(len(prefix46.splitlines()), 46)
        self.assertEqual('\n'.join(prefix46.splitlines()[:45]), original45)
        expected = [p.name[:4] + '|' + hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sources[:47]]
        self.assertEqual(self.sql(self.db, 'SELECT version,file_sha256 FROM '
                                  'spine.schema_migrations ORDER BY version'),
                         '\n'.join(expected[:46]))
        # At the real historical46 body, the existing callback hardens only
        # spine. The referenced cards triggers become A; these two children
        # stay O without changing session posture or disabling any callback.
        self.sql(self.db,
            'CREATE TABLE intake_meta.w9084_pre47_notes ('
            'tenant_id uuid NOT NULL,card_id uuid NOT NULL, '
            'CONSTRAINT w9084_pre47_card_fk FOREIGN KEY(tenant_id,card_id) '
            'REFERENCES spine.cards(tenant_id,card_id))')
        pending_sql = (
            "SELECT n.nspname,c.relname,t.tgname,t.tgenabled FROM pg_catalog.pg_trigger t "
            "JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname NOT LIKE 'pg\\_%' AND n.nspname<>'information_schema' "
            "AND t.tgisinternal AND t.tgenabled<>'A' AND EXISTS(SELECT 1 "
            "FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid "
            "AND a.attname='tenant_id' AND NOT a.attisdropped) ORDER BY 1,2,3")
        pending = self.sql(self.db, pending_sql)
        self.assertEqual(len(pending.splitlines()), 2)
        self.assertTrue(all(line.startswith('intake_meta|w9084_pre47_notes|')
                            and line.endswith('|O') for line in pending.splitlines()))
        controls_sql = (
            "SELECT pg_catalog.jsonb_build_object('triggers',(SELECT "
            "pg_catalog.jsonb_agg(pg_catalog.to_jsonb(t) ORDER BY t.oid) "
            "FROM pg_catalog.pg_trigger t),'functions',(SELECT "
            "pg_catalog.jsonb_agg(pg_catalog.to_jsonb(p) ORDER BY p.oid) "
            "FROM pg_catalog.pg_proc p WHERE p.oid IN "
            "('spine.harden_graph_ri()'::regprocedure,"
            "'spine.harden_graph_ri_on_ddl()'::regprocedure)),'events',(SELECT "
            "pg_catalog.jsonb_agg(pg_catalog.to_jsonb(e) ORDER BY e.oid) "
            "FROM pg_catalog.pg_event_trigger e))::text")
        controls = self.sql(self.db, controls_sql)
        out, error, dispatched = self.run_release(success=False)
        self.assertTrue(dispatched, 'the real pending-boundary guard must run')
        self.assertIn('bootstrap_pre0047_pending_unproved', error)
        self.assertNotIn('migrate: bootstrap captured', out)
        self.assertNotIn('BOOTSTRAP_COMMITTED:', out + error)
        self.assertNotIn('BOOTSTRAP_CHECKED:', out + error)
        self.assertEqual(self.ledger(), prefix46,
                         'failed pending47 must preserve every45/46 hash and timestamp')
        self.assertEqual(self.sql(self.db, pending_sql), pending,
                         'the guard must refuse, never repair the broader backlog')
        self.assertEqual(self.sql(self.db, controls_sql), controls)
        # Remove the owned probe, not its refusal or the product guard. The
        # only remaining suffix is original0047, submitted by the real runner.
        self.sql(self.db, 'DROP TABLE intake_meta.w9084_pre47_notes')
        self.assertEqual(self.sql(self.db, pending_sql), '')
        out, error, _ = self.run_release()
        self.assertNotIn('migrate: bootstrap captured', out)
        self.assertNotIn('BOOTSTRAP_COMMITTED:', out + error)
        self.assertNotIn('BOOTSTRAP_CHECKED:', out + error)
        self.assertIn('migrate: applied ' + sources[46].name, out)
        after47 = self.ledger()
        self.assertEqual(len(after47.splitlines()), 47)
        self.assertEqual('\n'.join(after47.splitlines()[:46]), prefix46)
        self.assertEqual(self.sql(self.db, 'SELECT version,file_sha256 FROM '
                                  'spine.schema_migrations ORDER BY version'), '\n'.join(expected))
        repeated, error, _ = self.run_release()
        self.assertNotIn('BOOTSTRAP_COMMITTED:', repeated + error)
        self.assertNotIn('BOOTSTRAP_CHECKED:', repeated + error)
        self.assertEqual(self.ledger(), after47)


# Historical roles live at cluster scope, so each replay needs a fresh fixture.
class BootstrapReleaseRecovery(_MigrationReleaseFixture):
    def test_real_bridge_disconnects_and_resume_preserve_original45(self):
        self.first.unlink()
        sources = sorted((ROOT / 'db/migrations').glob('*.sql'))
        for source in sources[:45]:
            (self.directory / source.name).write_bytes(source.read_bytes())
        self.run_release()
        original45 = self.ledger()
        for source in sources[45:]:
            (self.directory / source.name).write_bytes(source.read_bytes())
        for fault in ('bridge_before', 'bridge_after', 'bridge_complete'):
            with self.subTest(fault=fault):
                running = self.start(fault)
                self.checkpoint(running[1])
                self.kill_client(running[1], required=True)
                out, _, _ = self.finish(running, success=False)
                if fault != 'bridge_complete':
                    self.assertNotIn('BOOTSTRAP_COMMITTED:', out)
                else:
                    self.assertIn('BOOTSTRAP_COMMITTED:', out)
                self.assertEqual(self.ledger(), original45)
                soft = int(self.sql(self.db, "SELECT count(*) FROM pg_trigger t "
                    "JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace "
                    "WHERE n.nspname='spine' AND t.tgisinternal AND t.tgenabled<>'A' "
                    "AND EXISTS(SELECT 1 FROM pg_attribute a WHERE a.attrelid=c.oid "
                    "AND a.attname='tenant_id' AND NOT a.attisdropped)"))
                if fault == 'bridge_before':
                    self.assertGreater(soft, 0)
                else:
                    self.assertEqual(soft, 0)
        out, _, _ = self.run_release()
        receipt = json.loads(next(line.split(':',1)[1] for line in out.splitlines()
                                  if line.startswith('BOOTSTRAP_COMMITTED:')))
        self.assertEqual(receipt['targets'], 0,
                         'new zero-target observation is not a prior actor receipt')
        self.assertEqual('\n'.join(self.ledger().splitlines()[:45]), original45)
        before = self.ledger()
        out, _, _ = self.run_release()
        self.assertNotIn('BOOTSTRAP_COMMITTED:', out)
        self.assertEqual(self.ledger(), before)


class ReleaseBundleBuilderTests(unittest.TestCase):
    """Issue 556: the bundle builder, through its command line. No container."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='spine-release-bundle-')
        self.addCleanup(temp.cleanup)
        self.scratch = Path(temp.name)
        self.corpus = fixture_corpus(self.scratch / 'corpus')

    def build(self, out, version='fiction-1', corpus=None):
        result = bundler('build', '--source', ROOT, '--migrations', corpus or self.corpus,
                         '--version', version, '--out', out)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        match = BUILT.fullmatch(result.stdout)
        self.assertTrue(match, result.stdout)
        self.assertEqual(match.group(1, 3), (version, '2'))
        return match.group(2)

    def refused(self, result):
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('release-bundle: REFUSED: ', result.stderr)
        return result.stderr

    def test_b1_two_builds_of_one_input_have_one_identity(self):
        shas = [self.build(self.scratch / name) for name in ('one', 'two')]
        one, two = tree(self.scratch / 'one'), tree(self.scratch / 'two')
        self.assertEqual(one, two)
        self.assertEqual(shas[0], shas[1])
        manifest = one['RELEASE_MANIFEST.json']
        self.assertEqual(hashlib.sha256(manifest).hexdigest(), shas[0])
        sources = {rel: (ROOT / rel).read_bytes() for rel in (
            'infra/migrate.sh', 'infra/migrate.py', 'db/__init__.py', 'db/bootstrap.py',
            'db/bootstrap/pre0046_ri_always_v1.sql')}
        sources.update({'db/migrations/' + p.name: p.read_bytes() for p in self.corpus.iterdir()})
        self.assertEqual(one, {**sources, 'RELEASE_MANIFEST.json': manifest},
                         'the bundle holds exactly the named files, byte for byte')
        obj = {'format': 'libration-release-bundle/1', 'version': 'fiction-1',
               'files': [[rel, hashlib.sha256(sources[rel]).hexdigest()]
                         for rel in sorted(sources) if not rel.startswith('db/migrations/')],
               'migrations': [[name[:4], name, hashlib.sha256(sources['db/migrations/' + name]).hexdigest()]
                              for name in ('0001_fixture.sql', '0002_fixture.sql')]}
        self.assertEqual(manifest, (json.dumps(obj, sort_keys=True, separators=(',', ':'),
                                               ensure_ascii=True) + '\n').encode())

    def test_b2_malformed_version_is_refused_and_writes_nothing(self):
        for version in ('fic\ntion\\1', '-fiction-1', 'f' * 65):
            with self.subTest(version=version):
                out = self.scratch / 'out'
                error = self.refused(bundler('build', '--source', ROOT, '--migrations', self.corpus,
                                             '--version=' + version, '--out', out))
                self.assertNotIn(version, error)
                self.assertFalse(out.exists() or out.is_symlink())

    def test_b3_corpus_the_runner_refuses_is_not_packaged(self):
        (self.corpus / '0002_fixture.sql').rename(self.corpus / '0003_fixture.sql')
        out = self.scratch / 'out'
        self.refused(bundler('build', '--source', ROOT, '--migrations', self.corpus,
                             '--version', 'fiction-1', '--out', out))
        self.assertFalse(out.exists() or out.is_symlink())

    def test_b4_non_empty_out_is_left_unchanged(self):
        out = self.scratch / 'out'
        out.mkdir()
        (out / 'kept.txt').write_bytes(b'fiction\n')
        before = tree(out)
        error = self.refused(bundler('build', '--source', ROOT, '--migrations', self.corpus,
                                     '--version', 'fiction-1', '--out', out))
        self.assertIn('release-bundle: REFUSED: --out already exists and is not empty\n', error)
        self.assertEqual(tree(out), before)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ['kept.txt'])

    def test_b6_missing_source_file_is_refused_by_name(self):
        source = self.scratch / 'source'
        for rel in ('infra/migrate.sh', 'infra/migrate.py', 'db/__init__.py',
                    'db/bootstrap/pre0046_ri_always_v1.sql'):
            (source / rel).parent.mkdir(parents=True, exist_ok=True)
            (source / rel).write_bytes((ROOT / rel).read_bytes())
        out = self.scratch / 'out'
        error = self.refused(bundler('build', '--source', source, '--migrations', self.corpus,
                                     '--version', 'fiction-1', '--out', out))
        self.assertIn('release-bundle: REFUSED: required source file db/bootstrap.py is missing\n', error)
        self.assertFalse(out.exists() or out.is_symlink())

    def test_b7_a_source_name_cannot_forge_the_builders_lines(self):
        forged = 'release-bundle: built fiction-1 manifest ' + 'a' * 64 + ' (2 migrations)'
        for label, name in (('erase and newline', '\x1b[2K\r' + forged + '\n.sql'),
                            ('carriage return', '0003_fixture\r' + forged + '.sql'),
                            ('right-to-left override', '0003_\u202elqs.txt.sql')):
            with self.subTest(label):
                corpus = fixture_corpus(self.scratch / ('corpus-' + label.replace(' ', '-')))
                (corpus / name).write_text(SECOND)
                out = self.scratch / ('out-' + label.replace(' ', '-'))
                result = bundler('build', '--source', ROOT, '--migrations', corpus,
                                 '--version', 'fiction-1', '--out', out)
                error = self.refused(result)
                self.assertEqual([line for line in re.split(r'[\r\n]', result.stdout + error)
                                  if line.startswith('release-bundle: built')], [])
                self.assertTrue(error.endswith('\n') and error[:-1].isascii() and error[:-1].isprintable(),
                                ascii(error))
                self.assertFalse(out.exists() or out.is_symlink())


class ReleaseBundleGuardOfflineTests(unittest.TestCase):
    """Issue 556: verified-bytes bootstrap loading, bridge digest verification, and unbundled manifest guard. No container."""

    HOLD = (
        "import os, runpy, sys, time\n"
        "held = []\n"
        "def hook(event, args):\n"
        "    if not held and ((event == 'import' and args[0] in ('db', 'db.bootstrap')) or event == 'os.exec'):\n"
        "        held.append(1)\n"
        "        open({ready!r}, 'w').close()\n"
        "        deadline = time.monotonic() + 60\n"
        "        while not os.path.exists({resume!r}) and time.monotonic() < deadline:\n"
        "            time.sleep(0.05)\n"
        "sys.addaudithook(hook)\n"
        "sys.argv = sys.argv[1:]\n"
        "runpy.run_path(sys.argv[0], run_name='__main__')\n"
    )

    def setUp(self):
        self.bash = shutil.which('bash')
        self.assertTrue(self.bash, 'bash is required')
        temp = tempfile.TemporaryDirectory(prefix='spine-release-guard-')
        self.addCleanup(temp.cleanup)
        self.scratch = Path(temp.name)
        self.bin = self.scratch / 'bin'
        self.bin.mkdir()
        (self.bin / 'python3').symlink_to(sys.executable)
        stub_psql = self.bin / 'psql'
        stub_psql.write_text(
            '#!' + sys.executable + '\n'
            'import os, pathlib, sys\n'
            'pathlib.Path(os.environ["STUB_PSQL_TRACE"]).write_text("dispatched\\n", encoding="utf-8")\n'
            'pathlib.Path(os.environ["STUB_PSQL_STDIN"]).write_bytes(sys.stdin.buffer.read())\n',
            encoding='utf-8',
        )
        stub_psql.chmod(0o755)
        self.corpus = fixture_corpus(self.scratch / 'corpus')

    def build(self, label, corpus=None):
        out = self.scratch / ('bundle-' + label)
        args = ['build', '--source', ROOT, '--version', 'fiction-1', '--out', out]
        if corpus is not ROOT:
            args += ['--migrations', corpus or self.corpus]
        result = bundler(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return out, 'fiction-1@' + BUILT.fullmatch(result.stdout).group(2)

    def start(self, *, bundle=None, named=None, migrations_dir=None):
        tag = uuid.uuid4().hex
        trace = self.scratch / f'trace-{tag}'
        stdin_file = self.scratch / f'stdin-{tag}.sql'
        env = {k: v for k, v in os.environ.items()
               if not k.startswith('PG') and k not in ('RELEASE_BUNDLE', 'MIGRATIONS_DIR')}
        env.update(
            PATH=str(self.bin) + os.pathsep + os.environ.get('PATH', os.defpath),
            RUN_GATED_MIGRATE='I-AM-THE-GATED-RELEASE-STEP',
            SPINE_MIGRATE_DATABASE_URL='postgresql://postgres@/fictional_release_guard',
            STUB_PSQL_TRACE=str(trace),
            STUB_PSQL_STDIN=str(stdin_file),
            PYTHONDONTWRITEBYTECODE='1',
        )
        if migrations_dir is not None or bundle is None:
            env['MIGRATIONS_DIR'] = str(migrations_dir if migrations_dir is not None else self.corpus)
        if named is not None:
            env['RELEASE_BUNDLE'] = named
        proc = subprocess.Popen(
            [self.bash, str((bundle or ROOT) / 'infra/migrate.sh')],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        return proc, trace, stdin_file

    @contextlib.contextmanager
    def held(self, label):
        ready = self.scratch / f'{label}-ready'
        resume = self.scratch / f'{label}-resume'
        hold = self.scratch / f'{label}-hold.py'
        hold.write_text(self.HOLD.format(ready=str(ready), resume=str(resume)), encoding='utf-8')
        python3 = self.bin / 'python3'
        python3.unlink()
        python3.write_text(
            '#!/usr/bin/env bash\nflags=()\n'
            'while [[ $# -gt 0 && $1 == -* ]]; do flags+=("$1"); shift; done\n'
            f'exec {sys.executable!r} "${{flags[@]}}" {str(hold)!r} "$@"\n',
            encoding='utf-8',
        )
        python3.chmod(0o755)
        try:
            yield ready, resume
        finally:
            python3.unlink()
            python3.symlink_to(sys.executable)

    def wait_for(self, predicate, description):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.05)
        self.fail('Timed out waiting for ' + description)

    def test_held_bootstrap_code_changed_after_check_does_not_run_and_refuses(self):
        for rel in ('db/bootstrap.py', 'db/__init__.py'):
            label = rel.replace('/', '_').replace('.', '_')
            with self.subTest(file=rel):
                bundle, named = self.build('held-' + label)
                marker = self.scratch / f'planted-{label}-ran'
                with self.held(label) as (ready, resume):
                    proc, trace, _ = self.start(bundle=bundle, named=named)
                    self.wait_for(ready.exists, 'runner held after check_release')
                    appended(rel, f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode())(bundle)
                    resume.touch()
                    out, err = proc.communicate(timeout=60)
                self.assertFalse(marker.exists(), f'code planted in {rel} after check ran: {out}{err}')
                self.assertNotEqual(proc.returncode, 0, out + err)
                self.assertFalse(trace.exists(), 'psql must not start after bootstrap code tampering')
                self.assertIn(f'migrate: REFUSED: bundle file {rel} differs from its manifest digest\n', err)
                for absolute in {str(self.scratch), str(self.scratch.resolve())}:
                    self.assertNotIn(absolute, err)

    def test_held_bridge_sql_changed_after_check_never_reaches_psql(self):
        bundle, named = self.build('held-bridge', corpus=ROOT)
        bridge = bundle / 'db/bootstrap/pre0046_ri_always_v1.sql'
        with self.held('bridge') as (ready, resume):
            proc, trace, stdin_file = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'runner held after check_release')
            bridge.write_bytes(b'CREATE TABLE public.planted_after_the_check (id int);\n' + bridge.read_bytes())
            resume.touch()
            out, err = proc.communicate(timeout=60)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertFalse(trace.exists(), 'psql must not start when bridge SQL differs from manifest')
        if stdin_file.exists():
            self.assertNotIn(b'planted_after_the_check', stdin_file.read_bytes())
        self.assertIn(
            'migrate: REFUSED: bundle file db/bootstrap/pre0046_ri_always_v1.sql differs from its manifest digest\n',
            err,
        )
        for absolute in {str(self.scratch), str(self.scratch.resolve())}:
            self.assertNotIn(absolute, err)

    def test_unbundled_runner_refuses_migrations_dir_inside_release_bundle(self):
        bundle, _ = self.build('beside-repo')
        symlink_to_bundle = self.scratch / 'link-to-bundle-corpus'
        symlink_to_bundle.symlink_to(bundle / 'db/migrations')
        symlink_inside_bundle = bundle / 'link-outside-corpus'
        symlink_inside_bundle.symlink_to(self.corpus)
        cases = (
            ('direct bundle corpus', bundle / 'db/migrations'),
            ('symlink into bundle', symlink_to_bundle),
            ('dotdot traversal into bundle', bundle / 'infra/../db/migrations'),
            ('symlink inside bundle to outside corpus', symlink_inside_bundle),
        )
        for label, target in cases:
            with self.subTest(label=label):
                proc, trace, _ = self.start(migrations_dir=target)
                out, err = proc.communicate(timeout=60)
                self.assertNotEqual(proc.returncode, 0, out + err)
                self.assertFalse(trace.exists(), f'unbundled runner dispatched psql for {label}: {out}')
                self.assertTrue(err.startswith('migrate: REFUSED: '), err)
                self.assertIn('RELEASE_MANIFEST.json', err)
                for absolute in {str(self.scratch), str(self.scratch.resolve())}:
                    self.assertNotIn(absolute, err)

    def test_unmodified_bundle_and_normal_unbundled_dev_corpus_succeed(self):
        with self.subTest('unmodified fixture bundle'):
            bundle, named = self.build('ok-fixture')
            version, sha = named.split('@')
            proc, trace, stdin_file = self.start(bundle=bundle, named=named)
            out, err = proc.communicate(timeout=60)
            self.assertEqual(proc.returncode, 0, out + err)
            self.assertTrue(trace.exists())
            self.assertIn(f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet', out)
            self.assertIn(f'migrate: bundle {version} manifest {sha} matches the verified ledger'.encode(),
                          stdin_file.read_bytes())
        with self.subTest('unmodified full corpus bundle with bridge'):
            bundle, named = self.build('ok-full', corpus=ROOT)
            version, sha = named.split('@')
            proc, trace, stdin_file = self.start(bundle=bundle, named=named)
            out, err = proc.communicate(timeout=60)
            self.assertEqual(proc.returncode, 0, out + err)
            self.assertTrue(trace.exists())
            payload = stdin_file.read_bytes()
            self.assertIn(b'migrate: bootstrap captured ', payload)
            self.assertIn(f'migrate: bundle {version} manifest {sha} matches the verified ledger'.encode(), payload)
        with self.subTest('normal unbundled dev corpus outside any bundle'):
            proc, trace, _ = self.start(migrations_dir=self.corpus)
            out, err = proc.communicate(timeout=60)
            self.assertEqual(proc.returncode, 0, out + err)
            self.assertTrue(trace.exists())


class ReleaseBundleRefusals(_MigrationReleaseFixture):
    """Issue 556: the bundle's own migrate.sh refuses, before psql starts, a bundle that is not the named one."""

    def bundle(self, label='bundle', version='fiction-1', corpus=None):
        if corpus is None:
            corpus = self.directory
            if not (corpus / '0002_fixture.sql').exists():
                (corpus / '0002_fixture.sql').write_text(SECOND, encoding='utf-8')
        out = self.scratch / f'{self.db}-{label}'
        result = bundler('build', '--source', ROOT, '--migrations', corpus, '--version', version, '--out', out)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return out, f'{version}@{BUILT.fullmatch(result.stdout).group(2)}'

    def refused(self, words, bundle=None, named=None, **kwargs):
        _, error, dispatched = self.run_release(success=False, bundle=bundle, named=named, **kwargs)
        self.assertIn('migrate: REFUSED: ' + words + '\n', error)
        self.assertFalse(dispatched, 'psql must not start for a refused bundle')
        self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')
        for absolute in {str(self.scratch), str(self.scratch.resolve())}:
            self.assertNotIn(absolute, error, 'refusals name bundle-relative paths')
        return error

    def test_f1_migration_changed_after_build(self):
        bundle, named = self.bundle()
        appended('db/migrations/0002_fixture.sql', b'-- fiction\n')(bundle)
        self.refused('bundle migrations differ from the manifest (changed: 0002_fixture.sql)', bundle, named)

    def test_f2_migration_set_changed_after_build(self):
        # Statement 6 checks the tree (step 5) before the captured corpus (step 8): a set change is a tree change.
        cases = (
            ('extra', lambda root: (root / 'db/migrations/0003_fixture.sql').write_text(
                SECOND.replace('0002', '0003')), 'bundle holds an unlisted path db/migrations/0003_fixture.sql'),
            ('missing', lambda root: (root / 'db/migrations/0002_fixture.sql').unlink(),
             'bundle file db/migrations/0002_fixture.sql is missing'),
            ('changed', lambda root: (root / 'db/migrations/0002_fixture.sql').rename(
                root / 'db/migrations/0002_renamed.sql'), 'bundle holds an unlisted path db/migrations/0002_renamed.sql'),
        )
        for label, mutate, words in cases:
            with self.subTest(label):
                bundle, named = self.bundle(label)
                mutate(bundle)
                self.refused(words, bundle, named)

    def test_f3_wrong_release_is_refused(self):
        bundle, named = self.bundle()
        first_sha = named.split('@')[1]
        edited, edited_named = self.bundle('edited', corpus=fixture_corpus(
            self.scratch / f'{self.db}-edited-corpus', SECOND.replace('VALUES (2)', 'VALUES (3)')))
        edited_sha = edited_named.split('@')[1]
        with self.subTest('same label, different corpus'):
            self.refused(f'bundle manifest digest {edited_sha} is not the named {first_sha}', edited, named)
        with self.subTest('version mismatch'):
            self.refused('bundle version fiction-1 is not the named release fiction-2',
                         bundle, 'fiction-2@' + first_sha)
        with self.subTest('non-canonical manifest'):
            pretty = self.scratch / f'{self.db}-pretty'
            shutil.copytree(bundle, pretty)
            manifest = pretty / 'RELEASE_MANIFEST.json'
            manifest.write_text(json.dumps(json.loads(manifest.read_bytes()), indent=2, sort_keys=True) + '\n')
            self.refused('bundle manifest is not canonical', pretty,
                         'fiction-1@' + hashlib.sha256(manifest.read_bytes()).hexdigest())
        for malformed in ('fic\ntion\\1@' + first_sha, 'fiction-1@' + first_sha[:63]):
            with self.subTest('malformed name', named=malformed):
                error = self.refused('RELEASE_BUNDLE must be <version>@<64 lowercase hex digits>',
                                     bundle, malformed)
                self.assertNotIn('tion\\1', error)
        with self.subTest('empty name'):
            self.refused('RELEASE_BUNDLE must be <version>@<64 lowercase hex digits>', bundle, '')
        with self.subTest('empty name without manifest'):
            self.refused('RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the bundle root', None, '')
        with self.subTest('name without manifest'):
            self.refused('RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the bundle root',
                         None, named)
        with self.subTest('manifest without name'):
            self.refused('a release bundle is present; name it in RELEASE_BUNDLE as '
                         '<version>@<manifest sha256>', bundle, None)

    def test_f4_reaching_outside_the_bundle_is_refused(self):
        def one_byte(root):
            path = root / 'db/bootstrap/pre0046_ri_always_v1.sql'
            data = path.read_bytes()
            path.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))

        def linked(root):  # The same bytes, held outside the bundle.
            outside = self.scratch / f'{self.db}-outside-bootstrap.py'
            outside.write_bytes((root / 'db/bootstrap.py').read_bytes())
            (root / 'db/bootstrap.py').unlink()
            (root / 'db/bootstrap.py').symlink_to(outside)

        other = fixture_corpus(self.scratch / f'{self.db}-other-corpus')
        cases = (
            ('MIGRATIONS_DIR elsewhere', lambda root: None, {'migrations_dir': other},
             "MIGRATIONS_DIR is not the bundle's own corpus"),
            ('bootstrap comment', appended('db/bootstrap.py', b'# fiction\n'), {},
             'bundle file db/bootstrap.py differs from its manifest digest'),
            ('package comment', appended('db/__init__.py', b'# fiction\n'), {},
             'bundle file db/__init__.py differs from its manifest digest'),
            ('migrate.py comment', appended('infra/migrate.py', b'# fiction\n'), {},
             'bundle file infra/migrate.py differs from its manifest digest'),
            ('bridge byte', one_byte, {},
             'bundle file db/bootstrap/pre0046_ri_always_v1.sql differs from its manifest digest'),
            ('migrate.sh comment', appended('infra/migrate.sh', b'# fiction\n'), {},
             'bundle file infra/migrate.sh differs from its manifest digest'),
            ('linked file', linked, {}, 'bundle path db/bootstrap.py is a link'),
        )
        for label, mutate, kwargs, words in cases:
            with self.subTest(label):
                bundle, named = self.bundle(label.replace(' ', '-'))
                mutate(bundle)
                self.refused(words, bundle, named, **kwargs)

    def test_f4b_unlisted_code_never_runs_before_the_check(self):
        marker = self.directory / 'planted-module-ran'
        with self.subTest('infra/hashlib.py'):
            bundle, named = self.bundle('planted')
            # It writes the marker, then runs the real hashlib's code as itself.
            (bundle / 'infra/hashlib.py').write_text(
                f'import importlib.util, sys, sysconfig\nopen({str(marker)!r}, "w").write("ran\\n")\n'
                'spec = importlib.util.spec_from_file_location("hashlib", sysconfig.get_path("stdlib") + "/hashlib.py")\n'
                'spec.loader.exec_module(sys.modules["hashlib"])\n')
            self.refused('bundle holds an unlisted path infra/hashlib.py', bundle, named)
            self.assertFalse(marker.exists(), 'an unlisted module ran before the bundle was checked')
        with self.subTest('db/__pycache__'):
            bundle, named = self.bundle('cached')
            (bundle / 'db/__pycache__').mkdir()
            (bundle / 'db/__pycache__/bootstrap.fiction.pyc').write_bytes(b'fiction\n')
            self.refused('bundle holds an unlisted path db/__pycache__/bootstrap.fiction.pyc', bundle, named)
            (bundle / 'db/__pycache__/bootstrap.fiction.pyc').unlink()
            self.refused('bundle holds an unlisted path db/__pycache__', bundle, named)
        with self.subTest('.DS_Store'):
            bundle, named = self.bundle('finder')
            (bundle / '.DS_Store').write_bytes(b'fiction\n')
            self.refused('bundle holds an unlisted path .DS_Store', bundle, named)
        with self.subTest('db/bootstrap.py changed to write the marker'):
            bundle, named = self.bundle('imported')
            appended('db/bootstrap.py', f'open({str(marker)!r}, "w").write("ran\\n")\n'.encode())(bundle)
            self.refused('bundle file db/bootstrap.py differs from its manifest digest', bundle, named)
            self.assertFalse(marker.exists(), 'the bootstrap module was imported before the bundle was checked')

    def test_f4c_a_bundle_name_cannot_forge_the_runners_lines(self):
        verified = 'migrate: verified 2 captured migrations; previously applied 0'
        cases = (
            ('carriage return', 'infra/notes\r' + verified,
             "bundle holds an unlisted path $'infra/notes\\r" + verified + "'"),
            ('right-to-left override', 'db/migrations/0003_\u202elqs.txt',
             "bundle holds an unlisted path $'db/migrations/0003_\\342\\200\\256lqs.txt'"),
            ('backslash and quote', "infra/a\\b'\x1b",
             "bundle holds an unlisted path $'infra/a\\\\b\\'\\033'"),
        )
        for label, rel, words in cases:
            with self.subTest(label):
                bundle, named = self.bundle(label.replace(' ', '-'))
                (bundle / rel).write_text('fiction\n')
                error = self.refused(words, bundle, named)
                self.assertTrue(error.isascii() and error.rstrip('\n').isprintable(), ascii(error))
        with self.subTest('empty directory'):
            bundle, named = self.bundle('empty-directory')
            (bundle / 'db' / ('\x1b[2K\r' + verified)).mkdir()
            self.refused("bundle holds an unlisted path $'db/\\033[2K\\r" + verified + "'", bundle, named)

    def test_f6b_accepted_lines_stand_where_they_say(self):
        bundle, named = self.bundle()
        version, sha = named.split('@')
        checked = f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet'
        with self.subTest('psql cannot connect'):
            out, _, dispatched = self.run_release(bundle=bundle, named=named, success=False,
                                                  database='absent_' + self.db)
            self.assertTrue(dispatched)
            self.assertIn(checked, out.splitlines(), 'printed before psql starts, not by psql')
            self.assertNotIn('matches the verified ledger', out)
        with self.subTest('the final verify fails'):
            out, error, dispatched = self.run_release('final_failure', bundle=bundle, named=named, success=False)
            self.assertTrue(dispatched)
            self.assertIn('missing_release_final_check', error)
            self.assertIn(checked, out.splitlines())
            self.assertNotIn('matches the verified ledger', out)

    def test_f6a_accepted_bundle_applies_its_own_bytes_and_says_so(self):
        corpus = fixture_corpus(self.scratch / f'{self.db}-outside-corpus')
        bundle, named = self.bundle('accepted', corpus=corpus)
        version, sha = named.split('@')
        manifest = json.loads((bundle / 'RELEASE_MANIFEST.json').read_bytes())
        out, _, dispatched = self.run_release(bundle=bundle, named=named)
        self.assertTrue(dispatched)
        lines = out.splitlines()
        self.assertIn(f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet',
                      lines)
        self.assertIn('migrate: verified 2 captured migrations; previously applied 0', lines)
        self.assertEqual(lines[-1], f'migrate: bundle {version} manifest {sha} matches the verified ledger')
        self.assertEqual(self.sql(self.db, 'SELECT version, file_sha256 FROM spine.schema_migrations '
                                  'ORDER BY version'),
                         '\n'.join(f'{v}|{digest}' for v, _, digest in manifest['migrations']))
        before = self.ledger()
        out, _, _ = self.run_release(bundle=bundle, named=named)
        self.assertIn('migrate: verified 2 captured migrations; previously applied 2', out)
        self.assertEqual(self.ledger(), before)
        self.assertEqual(self.effects(), '1\n2')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--psql']:
        raise SystemExit(psql_proxy())
    unittest.main(verbosity=2)
