"""Hypothetical queue-delete grant must not turn a privilege fault into bad data."""
import psycopg
from packages.spine.intake import damper
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests import db_util, test_quarantine_review as fixture

observations = []


class PermissionFault(fixture.QuarantineReview):
    def test_permission_failure_leaves_good_payload_queued(self):
        overflow = self.backlog()
        before = self.snapshot()
        self.assertFalse(self.conn.execute(
            "SELECT has_table_privilege('spine_app','spine.intake_overflow','DELETE')"
        ).fetchone()[0])
        self.assertTrue(self.conn.execute(
            "SELECT has_table_privilege('spine_app','spine.reports','INSERT')"
        ).fetchone()[0])
        # Two deliberate fixture alterations, not a production grant proposal:
        # permit queue consumption, then cause an actual destination permission fault.
        self.conn.execute('GRANT DELETE ON spine.intake_overflow TO spine_app')
        self.conn.execute('REVOKE INSERT ON spine.reports FROM spine_app')
        fault = None
        returned = None
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                conn.execute('SET ROLE spine_app')
                with tenant_transaction(conn, tenant_id=db_util.TENANT):
                    try:
                        returned = damper.drain_overflow(conn, tenant_id=db_util.TENANT,
                            source_channel='member_sms', limit=1)
                    except psycopg.Error as exc:
                        fault = {'sqlstate': exc.sqlstate, 'type': type(exc).__name__}
            remaining = self.conn.execute(
                'SELECT count(*) FROM spine.intake_overflow WHERE overflow_id=%s',
                (overflow,)).fetchone()[0]
            quarantine = self.conn.execute(
                "SELECT reason,staging_row->>'overflow_id' FROM spine.staging_quarantine "
                "WHERE staging_row->>'overflow_id'=%s", (overflow,)).fetchall()
            observations.append({'scope': 'Hypothetical table-only DELETE grant plus revoked destination INSERT',
                'returned': returned, 'raised': fault, 'queue_rows_remaining': remaining,
                'quarantine': quarantine, 'snapshot_unchanged': self.snapshot() == before})
            self.assertEqual(fault, {'sqlstate': '42501', 'type': 'InsufficientPrivilege'})
            self.assertEqual(remaining, 1)
            self.assertEqual(quarantine, [])
            self.assertEqual(self.snapshot(), before)
        finally:
            self.conn.execute('GRANT INSERT ON spine.reports TO spine_app')
            self.conn.execute('REVOKE DELETE ON spine.intake_overflow FROM spine_app')
