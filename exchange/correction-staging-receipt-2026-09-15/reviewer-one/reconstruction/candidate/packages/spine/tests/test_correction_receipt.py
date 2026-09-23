"""Actual producer/receipt integration using fictional PostgreSQL fixtures."""
import json
import unittest
from uuid import uuid4

import psycopg

from packages.spine.notify.correction import issue_correction, stage_correction
from packages.spine.store.fold import fold_staging
from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt
from packages.spine.tests import db_util


class CorrectionReceipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.tenant = str(uuid4())
        owner = psycopg.connect(db_util.DSN, autocommit=True)
        with owner:
            owner.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            owner.execute(
                "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                "VALUES(%s,%s,'Fictional correction receipt campus',true)",
                (self.tenant, 'correction-receipt-' + self.tenant),
            )
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.conn.execute('SET ROLE spine_app')
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.card = str(self.conn.execute(
            'INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
            (self.tenant,),
        ).fetchone()[0])
        # An actual sealed source fixture, not an asserted full notice journey.
        actor = {'type': 'system_job', 'ref': 'fixture.correction'}
        sid = str(self.conn.execute(
            "INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
            "VALUES(%s,%s,'notice.drafted',%s) RETURNING staging_id",
            (self.tenant, self.card, json.dumps({'fixture': 'source', '_actor': actor})),
        ).fetchone()[0])
        fold_staging(self.conn, tenant_id=self.tenant)
        self.original = resolve_fold_receipt(
            self.conn, tenant_id=self.tenant,
            binding=FoldBinding(sid, self.card, 'notice.drafted', actor),
        )['event_id']
        self.args = dict(
            tenant_id=self.tenant, card_id=self.card,
            corrects_event_id=self.original, reason='The fictional source omitted a detail.',
            actor_ref='operator.correction', harmed_recipients=['member.fixture'],
        )

    def resolve(self, staged):
        return resolve_fold_receipt(
            self.conn, tenant_id=staged.tenant_id, binding=staged.binding,
        )

    def test_identical_corrections_keep_distinct_actual_outcomes(self):
        original = self.conn.execute(
            'SELECT row_hash,payload FROM spine.events WHERE event_id=%s',
            (self.original,),
        ).fetchone()
        first = stage_correction(self.conn, **self.args)
        second = stage_correction(self.conn, **self.args)
        self.assertNotEqual(first.binding.staging_id, second.binding.staging_id)
        self.assertEqual(first.tenant_id, self.tenant)
        self.assertTrue(first.harm_correction)
        self.assertEqual(first.binding.actor, {'type': 'human', 'ref': 'operator.correction'})
        self.assertEqual(self.resolve(first), {'status': 'pending'})
        self.assertEqual(self.resolve(second), {'status': 'pending'})
        self.assertEqual(fold_staging(self.conn, tenant_id=self.tenant),
                         {'sealed': 2, 'quarantined': 0})
        outcomes = [self.resolve(item) for item in (first, second)]
        self.assertTrue(all(item['status'] == 'sealed' for item in outcomes))
        self.assertNotEqual(outcomes[0]['event_id'], outcomes[1]['event_id'])
        for staged, outcome in zip((first, second), outcomes):
            row = self.conn.execute(
                'SELECT fold_staging_id,card_id,literal,actor_type,actor_ref,payload '
                'FROM spine.events WHERE tenant_id=%s AND event_id=%s',
                (self.tenant, outcome['event_id']),
            ).fetchone()
            self.assertEqual((str(row[0]), str(row[1]), *row[2:5]),
                             (staged.binding.staging_id, self.card, 'correction.issued',
                              'human', 'operator.correction'))
            self.assertEqual(row[5], {
                'corrects_event_id': self.original, 'reason': self.args['reason'],
                'harmed_recipients': ['member.fixture'],
            })
        self.assertEqual(self.conn.execute(
            'SELECT row_hash,payload FROM spine.events WHERE event_id=%s',
            (self.original,),
        ).fetchone(), original)

    def test_legacy_boolean_means_named_harm_and_never_a_sealed_receipt(self):
        self.assertIs(issue_correction(self.conn, **self.args), True)
        self.assertIs(issue_correction(self.conn, **{**self.args, 'harmed_recipients': []}), False)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='correction.issued' AND NOT folded", (self.tenant,),
        ).fetchone()[0], 2)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.events WHERE tenant_id=%s AND literal='correction.issued'",
            (self.tenant,),
        ).fetchone()[0], 0)

    def test_caller_rollback_does_not_turn_a_returned_identity_into_commit_evidence(self):
        class CallerRollback(Exception):
            pass

        with self.assertRaises(CallerRollback), self.conn.transaction():
            staged = stage_correction(self.conn, **self.args)
            self.assertEqual(self.resolve(staged), {'status': 'pending'})
            raise CallerRollback()
        self.assertEqual(self.resolve(staged), {'status': 'unavailable'})
        self.assertEqual(self.conn.execute(
            'SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',
            (staged.binding.staging_id,),
        ).fetchone()[0], 0)
        self.assertEqual(self.conn.execute(
            'SELECT count(*) FROM spine.event_staging_outcomes WHERE tenant_id=%s AND staging_id=%s',
            (self.tenant, staged.binding.staging_id),
        ).fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()
