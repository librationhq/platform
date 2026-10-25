"""UNRUN model controls, not psycopg/PostgreSQL/native qualification.

These fault doubles test evidence ordering and refusal before script dispatch.
They cannot establish real driver tags, COMMIT behavior, connection ownership,
credential containment, native close or server backend discharge.
"""
from datetime import datetime, timezone
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from qualification import legacy_ack_fixture_bootstrap as subject


class ResultFault(RuntimeError):
    pass


class CursorCloseFault(RuntimeError):
    pass


class ConnectionCloseFault(RuntimeError):
    pass


class Cursor:
    def __init__(self, *, fail_after_commit=False, fail_close=False):
        self.tags = ['BEGIN', 'SET', 'SET', 'SET', 'DO', 'COMMIT']
        self.position = 0
        self.fail_after_commit = fail_after_commit
        self.fail_close = fail_close
        self.close_calls = 0

    @property
    def statusmessage(self):
        return self.tags[self.position]

    def nextset(self):
        if self.position == len(self.tags) - 1:
            if self.fail_after_commit:
                raise ResultFault('fictional result read failure after COMMIT')
            return None
        self.position += 1
        return True

    def close(self):
        self.close_calls += 1
        if self.fail_close:
            raise CursorCloseFault('fictional cursor close failure')


class Connection:
    def __init__(self, *, status=0, autocommit=True, cursor=None,
                 fail_close=False, wrong_database=False):
        self.info = SimpleNamespace(transaction_status=status)
        self.autocommit = autocommit
        self.closed = False
        self.cursor = cursor or Cursor()
        self.fail_close = fail_close
        self.wrong_database = wrong_database
        self.sql_calls = []
        self.close_calls = 0

    def execute(self, sql, **kwargs):
        self.sql_calls.append(sql)
        if sql == subject._IDENTITY_SQL:
            timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
            row = ('foreign' if self.wrong_database else 'postgres', '5', timestamp,
                   '180000', 101, timestamp, 'postgres', 'postgres', 'on')
            return SimpleNamespace(fetchone=lambda: row)
        return self.cursor

    def close(self):
        self.close_calls += 1
        if self.fail_close:
            raise ConnectionCloseFault('fictional connection close failure')
        self.closed = True


class BootstrapEvidenceModels(unittest.TestCase):
    def setUp(self):
        self.endpoint = subject.OwnedLoopbackEndpoint('a' * 64, 55432, '4' * 64)
        self.database = dict(name='postgres', oid='5',
                             postmaster_started_at='2026-01-01T00:00:00+00:00',
                             server_version_num='180000')
        self.record = {}

    def invoke(self, conn):
        with patch.object(subject.psycopg.Connection, 'connect', return_value=conn) as connect:
            try:
                return subject.install_legacy_owner(self.endpoint, self.database, self.record)
            finally:
                self.assertEqual(connect.call_count, 1)

    def test_dirty_initial_connection_never_dispatches_any_sql(self):
        conn = Connection(status=2)
        with self.assertRaises(subject.BootstrapRefused):
            self.invoke(conn)
        self.assertEqual(conn.sql_calls, [])
        self.assertFalse(self.record['script_dispatch_attempted'])
        self.assertEqual(conn.close_calls, 1)

    def test_non_autocommit_connection_is_not_repaired(self):
        conn = Connection(autocommit=False)
        with self.assertRaises(subject.BootstrapRefused):
            self.invoke(conn)
        self.assertFalse(conn.autocommit)
        self.assertEqual(conn.sql_calls, [])
        self.assertFalse(self.record['script_dispatch_attempted'])

    def test_database_mismatch_stops_before_script(self):
        conn = Connection(wrong_database=True)
        with self.assertRaises(subject.BootstrapRefused):
            self.invoke(conn)
        self.assertEqual(conn.sql_calls, [subject._IDENTITY_SQL])
        self.assertFalse(self.record['script_dispatch_attempted'])

    def test_script_pin_failure_precedes_connection_attempt(self):
        with patch.object(subject.Path, 'read_bytes', return_value=b'not the reviewed SQL'), \
             patch.object(subject.psycopg.Connection, 'connect') as connect:
            with self.assertRaises(subject.BootstrapRefused):
                subject.install_legacy_owner(self.endpoint, self.database, self.record)
            connect.assert_not_called()
        self.assertFalse(self.record['connection_attempted'])

    def test_observed_commit_survives_final_nextset_failure(self):
        conn = Connection(cursor=Cursor(fail_after_commit=True))
        with self.assertRaises(ResultFault):
            self.invoke(conn)
        self.assertTrue(self.record['commit_response_observed'])
        self.assertEqual(self.record['transaction_outcome'], 'commit-response-returned')
        self.assertFalse(self.record['all_results_drained'])
        self.assertFalse(self.record['post_commit_identity_verified'])
        self.assertEqual(self.record['status'], 'failed')

    def test_observed_commit_survives_cursor_close_failure(self):
        conn = Connection(cursor=Cursor(fail_close=True))
        with self.assertRaises(CursorCloseFault):
            self.invoke(conn)
        self.assertTrue(self.record['commit_response_observed'])
        self.assertTrue(self.record['all_results_drained'])
        self.assertFalse(self.record['post_commit_identity_verified'])
        self.assertEqual(self.record['status'], 'failed')

    def test_result_and_both_close_failures_retain_all_three_exceptions(self):
        conn = Connection(cursor=Cursor(fail_after_commit=True, fail_close=True), fail_close=True)
        with self.assertRaises(BaseExceptionGroup) as captured:
            self.invoke(conn)
        group = captured.exception
        self.assertEqual(type(group.exceptions[1]), ConnectionCloseFault)
        self.assertEqual([type(e) for e in group.exceptions[0].exceptions],
                         [ResultFault, CursorCloseFault])
        self.assertTrue(self.record['commit_response_observed'])
        self.assertFalse(self.record['client_close_returned'])
        self.assertEqual(conn.close_calls, 1)
        self.assertEqual(conn.cursor.close_calls, 1)

    def test_successful_model_still_withholds_backend_and_native_qualification(self):
        result = self.invoke(Connection())
        self.assertIs(result, self.record)
        self.assertTrue(result['commit_response_observed'])
        self.assertTrue(result['client_close_returned'])
        self.assertFalse(result['server_backend_discharge_proved'])
        self.assertFalse(result['authenticated_process_evidence'])
        self.assertIsNone(result['qualification'])
        self.assertEqual(result['status'],
                         'script-committed-client-closed-backend-discharge-owed')
        self.assertNotIn(self.endpoint.password, json.dumps(result))


# No discovery/run entry is armed here. Every model above remains UNRUN.
