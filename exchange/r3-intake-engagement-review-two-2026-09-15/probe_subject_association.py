"""Independent source-association challenges; finite fictional PG only.

Prepared without executing. The owning runner must bind iteration05 and select
these three methods explicitly; inherited maker tests are not this review run.
"""
import json
from pathlib import Path
from uuid import UUID

import psycopg

from packages.spine.intake import receipt_intake
from packages.spine.store import fold
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests.test_receipt_intake import ReceiptIntake


class SubjectAssociation(ReceiptIntake):
    capture_directory: Path

    def _ground(self):
        accepted = self._accept(affirmative=True)
        row = self.owner.execute(
            'SELECT g.ground_id,g.engagement_id,g.opened_staging_id,s.card_id '
            'FROM spine.intake_ground_revisions g JOIN spine.event_staging s '
            'ON s.tenant_id=g.tenant_id AND s.staging_id=g.opened_staging_id '
            'WHERE g.tenant_id=%s AND g.receipt_id=%s',
            (self.tenant, accepted.receipt_id)).fetchone()
        self.assertIsNotNone(row)
        self.assertIsNone(row[3])
        return accepted, row

    def _capture(self, name, accepted, source, **extra):
        observations = self.owner.execute(
            'SELECT e.event_id,e.fold_staging_id,e.card_id,e.literal,e.payload '
            'FROM spine.events e WHERE e.tenant_id=%s ORDER BY e.seq',
            (self.tenant,)).fetchall()
        current = self.owner.execute(
            'SELECT staging_id,card_id,literal,folded FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s',
            (self.tenant, source[2])).fetchone()
        record = dict(receipt_id=accepted.receipt_id, original_ground=source,
                      current_staging=current, events=observations, **extra)
        (self.capture_directory / (name + '.json')).write_text(
            json.dumps(record, default=str, indent=2) + '\n')
        return observations

    def test_pending_ground_cannot_be_folded_on_an_unrelated_card(self):
        accepted, source = self._ground()
        unrelated = self.owner.execute(
            'INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
            (self.tenant,)).fetchone()[0]
        mutation_refusal = None
        with self._app() as conn:
            try:
                with tenant_transaction(conn, tenant_id=self.tenant):
                    conn.execute('UPDATE spine.event_staging SET card_id=%s '
                                 'WHERE tenant_id=%s AND staging_id=%s',
                                 (unrelated, self.tenant, source[2]))
            except psycopg.Error as exc:
                mutation_refusal = dict(type=type(exc).__name__, sqlstate=exc.sqlstate)
            with tenant_transaction(conn, tenant_id=self.tenant):
                result = fold.fold_staging(conn, tenant_id=self.tenant)
        rows = self._capture('wrong-card', accepted, source,
                             unrelated_card_id=unrelated,
                             mutation_refusal=mutation_refusal, fold=result)
        wrong = [row for row in rows if row[3] == 'redirect.engaged'
                 and row[1] == source[2] and row[2] != source[3]]
        self.assertEqual(wrong, [], 'Actual fold published this receipt-time ground under a different card subject.')

    def test_untouched_receipt_time_ground_folds_with_its_null_subject(self):
        accepted, source = self._ground()
        with self._app() as conn, tenant_transaction(conn, tenant_id=self.tenant):
            result = fold.fold_staging(conn, tenant_id=self.tenant)
        rows = self._capture('unchanged-control', accepted, source, fold=result)
        self.assertEqual(result['quarantined'], 0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1:4], (source[2], None, 'redirect.engaged'))
        self.assertEqual(rows[0][4]['receipt_id'], accepted.receipt_id)
        self.assertEqual(rows[0][4]['ground_id'], str(source[0]))
        with self._app() as conn, tenant_transaction(conn, tenant_id=self.tenant), conn.cursor() as cur:
            work = receipt_intake.current_work(cur, tenant_id=self.tenant)
        self.assertEqual([x['receipt_id'] for x in work], [UUID(accepted.receipt_id)])

    def test_changed_ground_payload_is_not_accepted_as_the_original_fact(self):
        accepted, source = self._ground()
        mutation_refusal = None
        with self._app() as conn:
            try:
                with tenant_transaction(conn, tenant_id=self.tenant):
                    conn.execute("UPDATE spine.event_staging SET payload=payload || '{\"unexpected_claim\":true}'::jsonb "
                                 'WHERE tenant_id=%s AND staging_id=%s',
                                 (self.tenant, source[2]))
            except psycopg.Error as exc:
                mutation_refusal = dict(type=type(exc).__name__, sqlstate=exc.sqlstate)
            with tenant_transaction(conn, tenant_id=self.tenant):
                result = fold.fold_staging(conn, tenant_id=self.tenant)
        rows = self._capture('payload-control', accepted, source,
                             mutation_refusal=mutation_refusal, fold=result)
        self.assertFalse(any('unexpected_claim' in row[4] for row in rows))
        if mutation_refusal is None:
            self.assertEqual(result['quarantined'], 1)
            self.assertEqual(rows, [])
