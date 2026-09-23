"""Independent, finite causal-posture challenges; owned fictional PG only."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time
import traceback
import uuid

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[3]
CORE = ROOT / 'exchange/r6-freeze-review-binding-2026-09-14'
sys.path.insert(0, str(ROOT))
import psycopg

WORKER = 4289
PORT = 9790
NAME = 'spine-intake-test-pg-4289'
LABEL = 'r6-posture-v2-independent-one'
IMAGE = 'pgvector/pgvector:pg18'
DSN = 'postgresql://postgres:test@127.0.0.1:9790/postgres'
T = '00000000-0000-4000-8000-000000000001'
results = []
manifest = {'worker': WORKER, 'port': PORT, 'label': LABEL,
            'python': sys.version, 'psycopg': psycopg.__version__}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(*args, stdin=None, timeout=120):
    return subprocess.run(args, input=stdin, capture_output=True, timeout=timeout)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def connect():
    conn = psycopg.connect(DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
    conn.execute("SET statement_timeout='8s'")
    return conn


def check(name, fn):
    try:
        evidence = fn()
        results.append({'name': name, 'status': 'PASS', 'evidence': evidence})
        print('PASS', name, flush=True)
    except Exception as exc:
        results.append({'name': name, 'status': 'FAIL', 'type': type(exc).__name__,
                        'message': str(exc), 'traceback': traceback.format_exc()})
        print('FAIL', name, traceback.format_exc(), flush=True)


def throws(cls, fn):
    try:
        fn()
    except cls as exc:
        lines = str(exc).splitlines()
        return lines[0] if lines else cls.__name__
    raise AssertionError(f'Expected {cls.__name__}')


def apply(path):
    result = command('docker', 'exec', '-i', NAME, 'psql', '-U', 'postgres',
                     '-v', 'ON_ERROR_STOP=1', '-q', stdin=path.read_bytes())
    if result.returncode:
        raise RuntimeError(f'{path.name}: {result.stderr.decode()}')


def cleanup():
    found = command('docker', 'inspect', '--format',
                    '{{index .Config.Labels "libration.candidate"}}', NAME)
    if found.returncode == 0:
        if found.stdout.decode().strip() != LABEL:
            raise RuntimeError('Owned label mismatch; no removal performed')
        removed = command('docker', 'rm', '-f', '-v', NAME)
        if removed.returncode:
            raise RuntimeError(removed.stderr.decode())
    names = command('docker', 'ps', '-a', '--format', '{{.Names}}')
    assert names.returncode == 0 and NAME not in names.stdout.decode().splitlines()
    manifest['owned_container_absent_after_cleanup'] = True
    print('Owned worker4289 absent after label-checked cleanup.', flush=True)


bound = {
    'README.md': 'a5df88a291724c295e26865434ee64174d43c67f10a975b0811a73049e1e8182',
    'candidate.patch': '55bbf933fcb1e1a5723d82af24060e3f8caabe8684a023e645918b87a59de108',
    'source-manifest.json': 'd5a1bd3f782ca1111ad7dc038afa6a9e52dd8f906f340d3a8975f0d00339f1ae',
}
for path, expected in bound.items():
    assert digest(PACKET / path) == expected, path
subject = json.loads((PACKET / 'source-manifest.json').read_text())
for name, entry in subject['files'].items():
    assert digest(PACKET / 'files' / name) == entry['candidate_sha256'], name
    if entry['source_sha256']:
        assert digest(ROOT / name) == entry['source_sha256'], name
assert digest(CORE / 'candidate.patch') == subject['core_patch_sha256']
assert digest(CORE / 'files/packages/spine/notify/freeze.py') == subject['core_candidate_files']['packages/spine/notify/freeze.py']
manifest['frozen_subject'] = bound
manifest['four_candidate_files'] = subject['files']
manifest['core_set_freeze_sha256'] = subject['core_candidate_files']['packages/spine/notify/freeze.py']
migrations = sorted((ROOT / 'db/migrations').glob('[0-9]*.sql'))
assert len(migrations) == 124 and migrations[-1].name.startswith('0124_')
manifest['actual_public_migrations'] = {str(p.relative_to(ROOT)): digest(p) for p in migrations}
migration = PACKET / 'files/db/migrations/0125_the_switch_names_its_actual_episode.sql'
posture = load('reviewer_one_posture', PACKET / 'files/packages/spine/console/posture.py')
old = load('reviewer_one_old_posture', ROOT / 'packages/spine/console/posture.py')
freeze = load('reviewer_one_freeze', CORE / 'files/packages/spine/notify/freeze.py')

names = command('docker', 'ps', '-a', '--format', '{{.Names}}')
assert names.returncode == 0 and NAME not in names.stdout.decode().splitlines(), 'worker occupied'
manifest['owned_worker_absent_before'] = True
with socket.socket() as probe:
    probe.bind(('127.0.0.1', PORT))
image = command('docker', 'image', 'inspect', IMAGE, '--format', '{{.Id}}')
assert image.returncode == 0, 'image absent; no pull permitted'
manifest['existing_image_id'] = image.stdout.decode().strip()

try:
    created = command('docker', 'run', '-d', '--pull=never', '--memory=1g',
                      '--cpus=2', '--pids-limit=256', '--label',
                      f'libration.candidate={LABEL}', '--name', NAME,
                      '-e', 'POSTGRES_PASSWORD=test', '-p', f'127.0.0.1:{PORT}:5432',
                      IMAGE, '-c', 'max_connections=24')
    assert created.returncode == 0, created.stderr.decode()
    for _ in range(40):
        ready = command('docker', 'exec', NAME, 'pg_isready', '-U', 'postgres')
        if ready.returncode == 0:
            break
        time.sleep(0.25)
    else:
        raise RuntimeError('PostgreSQL did not become ready')
    # Same local test protocol's second startup phase, without a service call.
    time.sleep(2)
    for path in migrations:
        if path.name[:4] <= '0083':
            apply(path)
    conn = connect()
    manifest['postgres_version'] = conn.execute('SELECT version()').fetchone()[0]

    def flip(scope, frozen, actor='independent-fixture', connection=None, reason='Fictional causal review grounds.'):
        freeze.set_freeze(connection or conn, tenant_id=scope, frozen=frozen,
                          actor_ref=actor, reason=reason)

    def state(scope, connection=None):
        c = connection or conn
        if scope is None:
            return c.execute("SELECT (value->>'frozen')::boolean,version,updated_at,current_episode_id FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()
        return c.execute('SELECT frozen,version,updated_at,current_episode_id FROM spine.tenant_send_freeze WHERE tenant_id=%s', (scope,)).fetchone()

    def open_scope(scope):
        row = state(scope)
        if row and row[0]:
            flip(scope, False)

    def history():
        return conn.execute('SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at FROM spine.send_freeze_episodes ORDER BY episode_id').fetchall()

    with conn.transaction():
        for scope in (T, None):
            for frozen, actor in ((True, 'independent-legacy-first'), (False, 'independent-legacy-lift'), (True, 'independent-legacy-current')):
                flip(scope, frozen, actor)
            conn.execute("INSERT INTO spine.send_freeze_episodes(scope,tenant_id,action,actor_ref,reason,at) VALUES(%s,%s,'frozen','independent-forged','Fictional historical distractor.','2099-01-01')", ('global' if scope is None else 'tenant', scope))
    legacy = history()
    for path in migrations:
        if path.name[:4] > '0083':
            apply(path)

    def catalogs():
        return {
            'acl': conn.execute("SELECT c.relname,c.relacl,c.relrowsecurity,c.relforcerowsecurity FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname IN ('send_policy','tenant_send_freeze','send_freeze_episodes') ORDER BY c.relname").fetchall(),
            'policies': conn.execute("SELECT tablename,policyname,roles,cmd,qual,with_check FROM pg_policies WHERE schemaname='spine' AND tablename IN ('send_policy','tenant_send_freeze','send_freeze_episodes') ORDER BY tablename,policyname").fetchall(),
            'trigger_seats': conn.execute("SELECT c.relname,t.tgname,t.tgenabled,t.tgfoid::regprocedure::text FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid WHERE NOT t.tgisinternal AND t.tgrelid IN ('spine.send_policy'::regclass,'spine.tenant_send_freeze'::regclass,'spine.send_freeze_episodes'::regclass) ORDER BY c.relname,t.tgname").fetchall(),
            'function_authority': conn.execute("SELECT proowner::regrole::text,proacl,prosecdef,proconfig,provolatile,proparallel,proleakproof FROM pg_proc WHERE oid='spine.a_freeze_names_its_human()'::regprocedure").fetchone(),
        }

    before_catalogs = catalogs()
    before_function = conn.execute("SELECT pg_get_functiondef('spine.a_freeze_names_its_human()'::regprocedure)").fetchone()[0]

    def migration_rollback():
        class DeliberateRollback(Exception):
            pass
        text = migration.read_text()
        assert text.count('\nBEGIN;\n') == 1 and text.endswith('COMMIT;\n')
        body = text.replace('\nBEGIN;\n', '\n', 1)[:-len('COMMIT;\n')]
        def exercise():
            with conn.transaction():
                conn.execute(body, prepare=False)
                assert state(None)[3] is None
                raise DeliberateRollback()
        throws(DeliberateRollback, exercise)
        assert conn.execute("SELECT count(*) FROM information_schema.columns WHERE table_schema='spine' AND column_name='current_episode_id'").fetchone()[0] == 0
        assert conn.execute("SELECT count(*) FROM spine.schema_migrations WHERE version='0125'").fetchone()[0] == 0
        assert before_function == conn.execute("SELECT pg_get_functiondef('spine.a_freeze_names_its_human()'::regprocedure)").fetchone()[0]
        assert history() == legacy
        return {'boundary': 'Exact migration body in deliberate outer rollback; BEGIN/COMMIT delimiters removed only in this probe.', 'columns_and_registration_absent_after_rollback': True}

    check('migration_body_is_transactional_and_rolls_back_without_history_change', migration_rollback)
    apply(migration)

    def upgrade():
        assert history() == legacy
        assert state(T)[3] is None and state(None)[3] is None
        global_result = posture.read_send_posture(conn, tenant_id=T)
        assert global_result.attribution_source == 'unavailable'
        assert (global_result.scope, global_result.thrown_by, global_result.reason, global_result.at) == ('global', None, None, None)
        flip(None, False)
        campus_result = posture.read_send_posture(conn, tenant_id=T)
        assert campus_result.attribution_source == 'campus_record'
        assert campus_result.thrown_by == 'independent-legacy-current'
        row = conn.execute('SELECT thrown_by,reason,updated_at FROM spine.tenant_send_freeze WHERE tenant_id=%s', (T,)).fetchone()
        assert (campus_result.thrown_by, campus_result.reason, campus_result.at) == row
        flip(T, False)
        assert posture.read_send_posture(conn, tenant_id=T).attribution_source is None
        return {'original_episode_count': len(legacy), 'all_original_fields_unchanged': True, 'global': global_result.model_dump(mode='json'), 'campus': campus_result.model_dump(mode='json')}

    check('actual_0083_0093_0125_upgrade_keeps_unbound_legacy_truth', upgrade)

    def catalog_integrity():
        assert catalogs() == before_catalogs
        fks = conn.execute("SELECT conrelid::regclass::text,condeferrable,condeferred,convalidated FROM pg_constraint WHERE contype='f' AND confrelid='spine.send_freeze_episodes'::regclass ORDER BY conrelid::regclass::text").fetchall()
        assert fks == [('spine.send_policy', True, True, True), ('spine.tenant_send_freeze', True, True, True)]
        assert not conn.execute("SELECT p.oid FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE p.prosecdef AND n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_%'").fetchall()
        return {'existing_catalog_facts_unchanged': before_catalogs, 'new_foreign_keys': fks}

    check('existing_grants_policies_trigger_seats_function_authority_unchanged', catalog_integrity)

    def reverse_start_order():
        evidence = []
        for scope in (T, None):
            open_scope(scope)
            with connect() as older:
                older.execute('BEGIN')
                start = older.execute('SELECT now()').fetchone()[0]
                try:
                    with conn.transaction():
                        flip(scope, True, 'independent-newer-transaction')
                        flip(scope, False, 'independent-intervening-lift')
                    flip(scope, True, 'independent-actual-last', connection=older)
                    older.commit()
                    old_result = old.read_send_posture(conn, tenant_id=T)
                    actual = posture.read_send_posture(conn, tenant_id=T)
                    assert old_result.thrown_by != 'independent-actual-last'
                    assert actual.thrown_by == 'independent-actual-last' and actual.at == start
                    pointer = state(scope)[3]
                    linked = conn.execute('SELECT actor_ref,action FROM spine.send_freeze_episodes WHERE episode_id=%s', (pointer,)).fetchone()
                    assert linked == ('independent-actual-last', 'frozen')
                    evidence.append({'scope': scope or 'global', 'old_actor': old_result.thrown_by, 'new_actor': actual.thrown_by, 'pointer': str(pointer), 'actual_episode_time': str(actual.at)})
                finally:
                    older.rollback()
                    open_scope(scope)
        return evidence

    check('both_scopes_use_causal_pointer_despite_reversed_transaction_start', reverse_start_order)

    def one_snapshot():
        captures = []
        for reader, expect_mixed in ((old.read_send_posture, True), (posture.read_send_posture, False)):
            open_scope(None); open_scope(T)
            conn.execute("UPDATE spine.tenants SET last_beat_at='2001-01-01' WHERE tenant_id=%s", (T,))
            flip(T, True, 'independent-snapshot-before')
            initial = reader(conn, tenant_id=T)
            with connect() as writer:
                fired = []
                class Cursor:
                    def __init__(self, cur): self.cur = cur
                    def execute(self, sql, params=None):
                        result = self.cur.execute(sql, params)
                        if not fired:
                            fired.append(True)
                            with writer.transaction():
                                writer.execute("UPDATE spine.tenants SET last_beat_at='2002-02-02' WHERE tenant_id=%s", (T,))
                                flip(None, True, 'independent-snapshot-global', connection=writer)
                                flip(T, False, connection=writer)
                                flip(T, True, 'independent-snapshot-after', connection=writer)
                        return result
                    def fetchone(self): return self.cur.fetchone()
                class Connection:
                    @contextmanager
                    def cursor(self):
                        with conn.cursor() as cur:
                            yield Cursor(cur)
                try:
                    during = reader(Connection(), tenant_id=T)
                    after = reader(conn, tenant_id=T)
                    def facts(p): return (p.frozen_globally, p.frozen_for_campus, p.thrown_by, p.last_beat_at)
                    is_mixed = facts(during) not in (facts(initial), facts(after))
                    assert is_mixed is expect_mixed
                    captures.append({'reader': 'old' if expect_mixed else 'candidate', 'before': facts(initial), 'interleaved': facts(during), 'after': facts(after), 'mixed': is_mixed})
                finally:
                    open_scope(None); open_scope(T)
        return {'boundary': 'Actual writer commits after first SELECT completes, before any next reader statement.', 'captures': captures}

    check('one_statement_keeps_heartbeat_state_and_attribution_in_one_snapshot', one_snapshot)

    def nested_rollback():
        evidence = []
        class RollbackProbe(Exception): pass
        for scope in (T, None):
            open_scope(scope)
            before = state(scope)
            history_before = history()
            def outer():
                with conn.transaction():
                    flip(scope, True, 'independent-outer-stop')
                    stop = state(scope)
                    def inner():
                        with conn.transaction():
                            flip(scope, False, 'independent-inner-lift')
                            raise RollbackProbe()
                    throws(RollbackProbe, inner)
                    assert state(scope) == stop
                    assert posture.read_send_posture(conn, tenant_id=T).thrown_by == 'independent-outer-stop'
                    conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                    raise RollbackProbe()
            throws(RollbackProbe, outer)
            assert state(scope) == before and history() == history_before
            evidence.append({'scope': scope or 'global', 'savepoint_reverted_lift': True, 'outer_rollback_restored_pointer_state_history': True})
        return evidence

    check('savepoint_and_outer_rollback_restore_exact_pointer_and_history', nested_rollback)

    def new_campus():
        campus = str(uuid.uuid4())
        conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)', (campus, 'fictional-independent-'+campus, 'Fictional Independent Campus'))
        return campus

    def hostile_ids_and_role():
        own, foreign = new_campus(), new_campus()
        flip(foreign, True, 'independent-other-campus')
        captures = []
        with connect() as app:
            app.execute('SET ROLE spine_app')
            app.execute("SELECT set_config('app.tenant_id',%s,false)", (own,))
            for scope in (own, None):
                forged = uuid.uuid4()
                app.execute("INSERT INTO spine.send_freeze_episodes(episode_id,scope,tenant_id,action,actor_ref,reason,at) VALUES(%s,%s,%s,'frozen','independent-forged','Fictional fabricated pointer target.','2099-01-01')", (forged, 'global' if scope is None else 'tenant', scope))
                with app.transaction():
                    app.execute("SELECT set_config('app.freeze_actor','independent-causal-current',true),set_config('app.freeze_reason','Fictional forced identity.',true)")
                    if scope is None:
                        app.execute("UPDATE spine.send_policy SET value='{"+'"frozen":true'+"}',current_episode_id=%s WHERE policy_key='global_send_freeze'", (forged,))
                    else:
                        app.execute('INSERT INTO spine.tenant_send_freeze(tenant_id,frozen,thrown_by,reason,current_episode_id) VALUES(%s,true,%s,%s,%s)', (own, 'ignored', 'ignored', forged))
                row = state(scope, app)
                assert row[3] != forged
                result = posture.read_send_posture(app, tenant_id=own)
                assert result.thrown_by == 'independent-causal-current' and result.attribution_source == 'episode'
                def replace_only():
                    with app.transaction():
                        app.execute("SELECT set_config('app.freeze_actor','independent-forged',true),set_config('app.freeze_reason','Fictional pointer-only attempt.',true)")
                        if scope is None:
                            app.execute("UPDATE spine.send_policy SET current_episode_id=%s WHERE policy_key='global_send_freeze'", (forged,))
                        else:
                            app.execute('UPDATE spine.tenant_send_freeze SET current_episode_id=%s WHERE tenant_id=%s', (forged, own))
                message = throws(psycopg.errors.RaiseException, replace_only)
                assert state(scope, app) == row
                captures.append({'scope': scope or 'global', 'supplied': str(forged), 'actual': str(row[3]), 'pointer_only_refusal': message})
                flip(scope, False, connection=app)
            assert app.execute('SELECT count(*) FROM spine.tenant_send_freeze WHERE tenant_id=%s', (foreign,)).fetchone()[0] == 0
            assert app.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s', (foreign,)).fetchone()[0] == 0
            throws(psycopg.errors.InsufficientPrivilege, lambda: flip(foreign, False, connection=app))
        return {'scope_checks': captures, 'cross_tenant_read_zero_and_write_refused': True}

    check('app_fabricated_rows_cannot_become_current_cause_or_cross_tenant_read', hostile_ids_and_role)

    def failure_and_replica():
        campus = new_campus()
        before = history()
        throws(psycopg.errors.CheckViolation, lambda: flip(campus, True, reason='x'*513))
        assert state(campus) is None and history() == before
        conn.execute('SET session_replication_role=replica')
        try:
            flip(campus, True, 'independent-replica-actor')
            stopped = state(campus)
            assert posture.read_send_posture(conn, tenant_id=campus).thrown_by == 'independent-replica-actor'
            before = history()
            throws(psycopg.errors.CheckViolation, lambda: flip(campus, False, reason='x'*513))
            assert state(campus) == stopped and history() == before
            throws(psycopg.errors.RaiseException, lambda: flip(campus, True))
            assert state(campus) == stopped
        finally:
            conn.execute('SET session_replication_role=origin')
        return {'invalid_first_insert_absent': True, 'replica_always_guard_and_failed_update_atomic': True}

    check('constraint_failure_and_replica_preserve_whole_transition_atomicity', failure_and_replica)

    def concurrent_first_row():
        campus = new_campus()
        observed = []
        errors = []
        with connect() as first, connect() as second:
            first.execute('BEGIN')
            flip(campus, True, 'independent-first-throw', connection=first)
            first_pointer = state(campus, first)[3]
            def lift():
                try:
                    flip(campus, False, 'independent-serialized-lift', connection=second)
                except Exception as exc:
                    errors.append(repr(exc))
            thread = threading.Thread(target=lift, daemon=True)
            thread.start()
            try:
                for _ in range(80):
                    wait = conn.execute('SELECT wait_event_type,wait_event FROM pg_stat_activity WHERE pid=%s', (second.info.backend_pid,)).fetchone()
                    if wait and wait[0] == 'Lock':
                        observed.append(wait)
                        break
                    time.sleep(0.025)
                assert observed, 'contender was not observed waiting'
                before = posture.read_send_posture(conn, tenant_id=campus)
                assert before.sends_open and before.thrown_by is None
                first.commit()
                thread.join(timeout=10)
                assert not thread.is_alive() and not errors, errors
                final = state(campus)
                assert final[0] is False and final[3] != first_pointer
                linked = conn.execute('SELECT actor_ref,action FROM spine.send_freeze_episodes WHERE episode_id=%s', (final[3],)).fetchone()
                assert linked == ('independent-serialized-lift', 'unfrozen')
                events = conn.execute('SELECT action,actor_ref FROM spine.send_freeze_episodes WHERE tenant_id=%s ORDER BY episode_seq', (campus,)).fetchall()
                assert events == [('frozen', 'independent-first-throw'), ('unfrozen', 'independent-serialized-lift')]
                return {'actual_wait': observed, 'uncommitted_throw_not_exposed': True, 'committed_events': events, 'final_pointer': str(final[3])}
            finally:
                first.rollback()
                thread.join(timeout=10)

    check('concurrent_first_upsert_serializes_and_never_exposes_uncommitted_cause', concurrent_first_row)

    def history_walls():
        before = history()
        errors = []
        for sql, kind in (("UPDATE spine.send_freeze_episodes SET actor_ref='independent-forged'", psycopg.errors.RaiseException), ('DELETE FROM spine.send_freeze_episodes', psycopg.errors.RaiseException), ('TRUNCATE spine.send_freeze_episodes', psycopg.errors.FeatureNotSupported), ('TRUNCATE spine.send_freeze_episodes CASCADE', psycopg.errors.RaiseException)):
            errors.append(throws(kind, lambda sql=sql: conn.execute(sql)))
            assert history() == before
        return {'all_episode_rows_unchanged': True, 'refusals': errors}

    check('update_delete_and_both_truncate_paths_preserve_episode_history', history_walls)
    conn.close()
finally:
    cleanup()
    for path, expected in bound.items():
        assert digest(PACKET / path) == expected
    for name, entry in subject['files'].items():
        assert digest(PACKET / 'files' / name) == entry['candidate_sha256']
        if entry['source_sha256']:
            assert digest(ROOT / name) == entry['source_sha256']
    manifest['frozen_subject_unchanged_after'] = True
    (HERE / 'independent-results.json').write_text(json.dumps({'results': results, 'passed': sum(r['status']=='PASS' for r in results), 'failed': sum(r['status']=='FAIL' for r in results)}, indent=2, default=str)+'\n')
    manifest['runner_sha256'] = digest(Path(__file__))
    (HERE / 'independent-runtime-manifest.json').write_text(json.dumps(manifest, indent=2, default=str)+'\n')

print(f"Independent checks: {sum(r['status']=='PASS' for r in results)} passed / {sum(r['status']=='FAIL' for r in results)} failed", flush=True)
raise SystemExit(1 if any(r['status']=='FAIL' for r in results) else 0)
