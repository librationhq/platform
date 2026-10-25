"""Prospective legacy26 bootstrap owner; UNRUN, no execution authority.

The outer fixed controller must own the disposable instance and its exclusive
actor admission across every COMMIT. It supplies a privately retained endpoint
and independently observed database identity after all required overlays and
actor discharge. This module neither establishes nor asserts those conditions.
It never accepts an existing connection, reconnects, repairs or retries.

The single new connection is dedicated to the pinned fixture SQL. Its close is
local client retirement, NOT proof that its server backend has disappeared.
The outer controller must establish that separately before another actor starts.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re

import psycopg


_SQL_SHA256 = '71e3769bfbcf76fef5b7c4e22e60d9de0b6a2908022a0b48eb9b1b00dc0578b5'
_SQL_BYTES = 10651
_IDENTITY_SQL = (
    "SELECT current_database(),(SELECT oid::text FROM pg_database "
    "WHERE datname=current_database()),pg_postmaster_start_time(),"
    "current_setting('server_version_num'),pg_backend_pid(),"
    "(SELECT backend_start FROM pg_stat_activity WHERE pid=pg_backend_pid()),"
    "current_user,session_user,current_setting('row_security')")


class BootstrapRefused(RuntimeError):
    pass


@dataclass(frozen=True, repr=False)
class OwnedLoopbackEndpoint:
    """Input data, not an ownership credential or authenticated lease.

    The controller's qualified Docker lifecycle must bind these values to its
    actually created immutable container ID. A fixed loopback publication plus
    a fresh private per-instance secret is a controlled-actor design, not a
    private socket or protection from privileged host/Docker operators.
    """
    container_id: str
    port: int
    password: str = field(repr=False)


def _require(ok, reason):
    if not ok:
        raise BootstrapRefused(reason)


def _aware(value):
    _require(type(value) is datetime and value.tzinfo is not None and
             value.utcoffset() is not None, 'actual aware database timestamp required')
    return value.astimezone(timezone.utc).isoformat()


def _idle(conn):
    # The actual driver connection, not an injected callback or supplied cursor.
    _require(not conn.closed and conn.autocommit is True and
             int(conn.info.transaction_status) == 0,
             'new dedicated bootstrap must be open, autocommit and IDLE')


def _identity(conn):
    row = conn.execute(_IDENTITY_SQL).fetchone()
    _require(row is not None and len(row) == 9 and
             row[6:] == ('postgres', 'postgres', 'on'),
             'actual postgres bootstrap with row_security on required')
    _require(type(row[4]) is int and row[4] > 0, 'actual positive backend PID required')
    return {
        'database': {'name': row[0], 'oid': row[1],
                     'postmaster_started_at': _aware(row[2]),
                     'server_version_num': row[3]},
        'backend': {'pid': row[4], 'started_at': _aware(row[5])},
        'current_user': row[6], 'session_user': row[7], 'row_security': row[8]}


def install_legacy_owner(endpoint, expected_database, record):
    """Apply exactly one pinned script on exactly one newly acquired connection.

    ``record`` is an initially empty caller-owned evidence dictionary, populated
    even when an exception propagates. It contains no password/DSN/error text.
    The outer supervisor must retain the actual exception securely as well as
    this record. Failure to retain evidence is failure, never implicit success.
    No arbitrary SQL/path/role/connection factory or resource selector is accepted.
    The controller owns absolute wall bounds, process custody and durable record
    publication; connect/statement limits here are not a whole-phase deadline.
    """
    _require(type(record) is dict and not record, 'fresh empty evidence record required')
    record.update(format='legacy26_fixture_bootstrap_v1',
                  status='not-started', connection_attempted=False,
                  connection_returned=False, script_dispatch_attempted=False,
                  script_execute_returned=False, all_results_drained=False,
                  commit_response_observed=False, post_commit_identity_verified=False,
                  client_close_attempted=False, client_close_returned=False,
                  server_backend_discharge_proved=False,
                  transaction_outcome='no-script-dispatched',
                  command_tags=[], primary_error_type=None, close_error_type=None,
                  authenticated_process_evidence=False, qualification=None)
    conn = None
    primary = None
    try:
        _require(type(endpoint) is OwnedLoopbackEndpoint,
                 'exact fixed endpoint data type required')
        _require(type(endpoint.container_id) is str and
                 re.fullmatch(r'[0-9a-f]{64}', endpoint.container_id) is not None,
                 'actual retained immutable container ID required')
        _require(type(endpoint.port) is int and 1024 <= endpoint.port <= 65535,
                 'retained nonprivileged loopback port required')
        _require(type(endpoint.password) is str and
                 re.fullmatch(r'[0-9a-f]{64}', endpoint.password) is not None,
                 'fresh privately retained per-instance secret required')
        _require(type(expected_database) is dict and set(expected_database) ==
                 {'name', 'oid', 'postmaster_started_at', 'server_version_num'} and
                 expected_database['name'] == 'postgres' and
                 all(type(value) is str and value for value in expected_database.values()),
                 'complete independently retained original database identity required')
        # Copy the controller's expectation before any connection or SQL action.
        expected = dict(expected_database)
        payload = Path(__file__).with_name('legacy_ack_fixture_owner.sql').read_bytes()
        _require(len(payload) == _SQL_BYTES and
                 hashlib.sha256(payload).hexdigest() == _SQL_SHA256,
                 'exact independently reviewed fixture script required')
        sql = payload.decode('ascii')
        record.update(container_id=endpoint.container_id, port=endpoint.port,
                      expected_database=expected, script_sha256=_SQL_SHA256,
                      script_bytes=len(payload), connection_attempted=True,
                      status='connecting')
        # All routing/credential/role/database fields are explicit. No alternate
        # host, DSN, service, pool or connect factory is supplied by the caller.
        conn = psycopg.Connection.connect(
            host='127.0.0.1', hostaddr='127.0.0.1', port=endpoint.port,
            dbname='postgres', user='postgres', password=endpoint.password,
            autocommit=True, connect_timeout=3, sslmode='disable',
            gssencmode='disable', passfile='/dev/null', require_auth='scram-sha-256',
            application_name='libration-fictional-legacy26-bootstrap',
            options='-c statement_timeout=5000 -c lock_timeout=4000 -c row_security=on')
        record.update(connection_returned=True, status='connected')
        _idle(conn)  # Before even the identity SELECT; never cure a dirty state.
        before = _identity(conn)
        record['before'] = before
        _require(before['database'] == expected, 'original retained database identity mismatch')
        _idle(conn)  # Immediate actual boundary before first script statement.
        record['pre_dispatch'] = {'autocommit': conn.autocommit,
                                  'transaction_status': int(conn.info.transaction_status)}
        record.update(script_dispatch_attempted=True,
                      transaction_outcome='unknown-after-dispatch', status='dispatching')
        # Simple-query multi-statement execution is deliberate: the immutable
        # script owns BEGIN/COMMIT, without a caller transaction or savepoint.
        cursor = conn.execute(sql, prepare=False)
        record['script_execute_returned'] = True
        result_error = None
        try:
            while True:
                tag = cursor.statusmessage
                record['command_tags'].append(tag)
                # Observation and overall script success are separate facts.
                # Preserve a returned COMMIT even if nextset/close later fails.
                if tag == 'COMMIT':
                    record.update(commit_response_observed=True,
                                  transaction_outcome='commit-response-returned')
                if cursor.nextset() is None:
                    break
            record['all_results_drained'] = True
            _require(record['command_tags'] == ['BEGIN', 'SET', 'SET', 'SET', 'DO', 'COMMIT'],
                     'complete exact script command responses required')
        except BaseException as exc:
            result_error = exc
            record['script_result_error_type'] = type(exc).__name__
            raise
        finally:
            try:
                cursor.close()
            except BaseException as exc:
                record['cursor_close_error_type'] = type(exc).__name__
                if result_error is None:
                    raise
                raise BaseExceptionGroup('script results and cursor close failed',
                                         [result_error, exc]) from None
        _idle(conn)
        after = _identity(conn)
        record['after'] = after
        _require(after == before, 'bootstrap database/backend/role identity changed')
        _idle(conn)
        record['post_commit_identity_verified'] = True
    except BaseException as exc:
        primary = exc
        record.update(status='failed', primary_error_type=type(exc).__name__)
        raise
    finally:
        if conn is not None:
            record['client_close_attempted'] = True
            try:
                # close() cannot commit pending work. No rollback/retry/reconnect
                # or server cleanup is attempted to turn uncertainty into success.
                conn.close()
                _require(conn.closed, 'client connection closure unconfirmed')
                record['client_close_returned'] = True
            except BaseException as exc:
                record.update(status='failed', close_error_type=type(exc).__name__)
                if primary is None:
                    raise
                # Both actual exceptions survive for secure outer capture. The
                # original failure remains the first member; neither is hidden
                # behind a successful close/rollback or a replacement attempt.
                raise BaseExceptionGroup('bootstrap and client close failed',
                                         [primary, exc]) from None
    record['status'] = 'script-committed-client-closed-backend-discharge-owed'
    return record
