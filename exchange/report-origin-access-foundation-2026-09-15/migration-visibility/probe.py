"""Fictional PostgreSQL mechanism check; no product migration is applied."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import time

import psycopg

HERE = Path(__file__).resolve().parent
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'libration-migration-visibility-4316'
LABEL = 'migration-visibility-20260915-4316'
PORT = 9817
DSN = f'host=127.0.0.1 port={PORT} dbname=postgres user=postgres'
for key in tuple(os.environ):
    if key.startswith('SPINE_'):
        del os.environ[key]
record = HERE / 'result-02.json'
assert not record.exists()
owned = False
observations = {}


def docker(*args):
    return subprocess.run(['docker', *args], check=True, text=True,
                          capture_output=True, timeout=30)


def present():
    return NAME in docker('ps', '-a', '--format', '{{.Names}}').stdout.splitlines()


def connect(role=None):
    c = psycopg.connect(DSN, autocommit=True, connect_timeout=3)
    c.execute("SET statement_timeout='8s'")
    if role:
        assert role in ('fixture_owner', 'fixture_app')
        c.execute(f'SET ROLE {role}')
    return c


def flags(c):
    return c.execute("SELECT relrowsecurity,relforcerowsecurity FROM pg_class "
                     "WHERE oid='fixture.rows'::regclass").fetchone()


def open_seed(c):
    c.execute('LOCK TABLE fixture.rows IN ACCESS EXCLUSIVE MODE')
    # Unknown restrictive policies must never silently filter the seed.
    if c.execute("SELECT EXISTS(SELECT FROM pg_policy WHERE "
                 "polrelid='fixture.rows'::regclass AND NOT polpermissive)").fetchone()[0]:
        raise ValueError('Restrictive policy requires explicit migration treatment')
    c.execute('CREATE POLICY migration_seed ON fixture.rows FOR SELECT '
              'TO CURRENT_USER USING (true)')


def close_seed(c):
    c.execute('DROP POLICY migration_seed ON fixture.rows')


def count_after_wait(role, started):
    with connect(role) as c:
        c.execute("SET app.tenant_id='1'")
        started.append(c.info.backend_pid)
        c.execute('PREPARE fixture_read AS SELECT array_agg(id ORDER BY id) FROM fixture.rows')
        return c.execute('EXECUTE fixture_read').fetchone()[0]


try:
    assert not present(), 'Owned name occupied'
    with socket.socket() as s:
        s.bind(('127.0.0.1', PORT))
    assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() == IMAGE
    docker('run', '-d', '--pull=never', '--memory=1g', '--cpus=2',
           '--pids-limit=256', '--label', 'libration.candidate=' + LABEL,
           '--name', NAME, '-p', f'127.0.0.1:{PORT}:5432',
           '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', IMAGE)
    owned = True
    deadline = time.monotonic() + 20
    while True:
        try:
            admin = connect()
            break
        except psycopg.OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(.1)
    with admin:
        admin.execute('CREATE ROLE fixture_owner NOLOGIN NOSUPERUSER NOBYPASSRLS')
        admin.execute('CREATE ROLE fixture_app NOLOGIN NOSUPERUSER NOBYPASSRLS')
        admin.execute('CREATE SCHEMA fixture AUTHORIZATION fixture_owner')
        admin.execute('SET ROLE fixture_owner')
        admin.execute('CREATE TABLE fixture.rows(id integer PRIMARY KEY,tenant_id integer NOT NULL)')
        admin.execute('ALTER TABLE fixture.rows ENABLE ROW LEVEL SECURITY')
        admin.execute('ALTER TABLE fixture.rows FORCE ROW LEVEL SECURITY')
        admin.execute("CREATE POLICY tenant_isolation ON fixture.rows USING "
                      "(tenant_id=nullif(current_setting('app.tenant_id',true),'')::integer)")
        admin.execute('GRANT USAGE ON SCHEMA fixture TO fixture_app')
        admin.execute('GRANT SELECT ON fixture.rows TO fixture_app')
        admin.execute("SET app.tenant_id='1'")
        admin.execute('INSERT INTO fixture.rows VALUES(11,1)')
        admin.execute("SET app.tenant_id='2'")
        admin.execute('INSERT INTO fixture.rows VALUES(22,2)')
        admin.execute("SET app.tenant_id=''")
        assert admin.execute('SELECT count(*) FROM fixture.rows').fetchone()[0] == 0
        observations['owner_flags'] = admin.execute(
            'SELECT rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
        assert observations['owner_flags'] == (False, False)
        # row_security=off refuses; it does not grant complete visibility.
        try:
            with admin.transaction():
                admin.execute('SET LOCAL row_security=off')
                admin.execute('SELECT * FROM fixture.rows')
        except psycopg.errors.InsufficientPrivilege as e:
            observations['row_security_off'] = e.sqlstate
        else:
            raise AssertionError('row_security=off unexpectedly granted access')

        for end in ('commit', 'rollback'):
            pids = []
            pool = concurrent.futures.ThreadPoolExecutor(max_workers=2)
            futures = []
            try:
                admin.execute('BEGIN')
                open_seed(admin)
                assert flags(admin) == (True, True)
                seeded = admin.execute('SELECT array_agg(id ORDER BY id) FROM fixture.rows').fetchone()[0]
                assert seeded == [11, 22]
                # Even inside the DDL transaction, SET ROLE app gets only its tenant.
                admin.execute('SET LOCAL ROLE fixture_app')
                admin.execute("SET LOCAL app.tenant_id='1'")
                assert admin.execute('SELECT array_agg(id) FROM fixture.rows').fetchone()[0] == [11]
                admin.execute('SET LOCAL ROLE fixture_owner')
                admin.execute("SET LOCAL app.tenant_id=''")
                for role in ('fixture_app', 'fixture_owner'):
                    futures.append(pool.submit(count_after_wait, role, pids))
                deadline = time.monotonic() + 4
                with connect() as monitor:
                    while True:
                        waiting = monitor.execute(
                            "SELECT count(*) FROM pg_stat_activity WHERE pid=ANY(%s) AND wait_event_type='Lock'",
                            (list(pids),)).fetchone()[0] if pids else 0
                        if waiting == 2:
                            break
                        assert time.monotonic() < deadline, 'Readers did not enter actual lock waits'
                        time.sleep(.02)
                if end == 'commit':
                    close_seed(admin)
                    assert flags(admin) == (True, True)
                    admin.execute('COMMIT')
                else:
                    # Simulates abort after policy creation and source selection.
                    admin.execute('ROLLBACK')
                reads = [f.result(timeout=8) for f in futures]
                assert reads == [[11], [11]]
                assert flags(admin) == (True, True)
                assert not admin.execute("SELECT EXISTS(SELECT FROM pg_policy WHERE "
                                         "polrelid='fixture.rows'::regclass AND polname='migration_seed')").fetchone()[0]
                observations[end] = {'seeded': seeded, 'actual_waiters': waiting,
                                     'after_wait': reads, 'force_preserved': True,
                                     'temporary_policy_absent': True}
            finally:
                admin.execute('ROLLBACK')
                pool.shutdown(wait=True)
        admin.execute('CREATE POLICY restricted_fixture ON fixture.rows AS RESTRICTIVE USING (tenant_id=1)')
        try:
            with admin.transaction():
                open_seed(admin)
        except ValueError:
            observations['restrictive_policy'] = 'refused before seed'
        else:
            raise AssertionError('Unknown restriction silently filtered seed')
        admin.execute('DROP POLICY restricted_fixture ON fixture.rows')
        with connect('fixture_app') as app:
            try:
                with app.transaction():
                    open_seed(app)
            except psycopg.errors.InsufficientPrivilege as e:
                observations['nonowner'] = e.sqlstate
            else:
                raise AssertionError('Application role acquired migration privilege')
        observations['success'] = True
finally:
    if owned:
        assert docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME).stdout.strip() == LABEL
        docker('rm', '-f', '-v', NAME)
        observations['owned_fixture_absent'] = not present()
    observations['probe_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    observations['image'] = IMAGE
    observations['scope'] = 'Fictional mechanism only: no actual Libration migration, hosted RDS, role provisioning or full deployment qualification'
    record.write_text(json.dumps(observations, indent=2) + '\n')
    print(json.dumps(observations, indent=2))
