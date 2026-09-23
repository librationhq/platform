"""Actual-PG composition witnesses, not R3 engagement implementation."""
import importlib.util
from pathlib import Path

from packages.spine.api import db, session
from packages.spine.intake.intake import intake_report
from packages.spine.store import fold
from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt

previous = Path(__file__).resolve().parents[1] / 'console-tenant-units-integration-2026-09-15/probes.py'
spec = importlib.util.spec_from_file_location('console_composition_probes', previous)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
observations = []


class SourceComposition(prior.RestoreSignedURN):
    def test_reviewed_claim_folds_with_exact_human_and_source(self):
        tenant = session._verify_token(self.client.cookies[session.SESSION_COOKIE])['tid']
        with self._pooled() as (pool, timeout, backend):
            task = self._task()
            review = self._review(task, 'Fictional residence desk contact account.')
            result = self._close(task, review)
            self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(self._close(task, review).status_code, 409)
            with db.tenant_connection(tenant) as conn:
                # Test observation only: the current API does not return this
                # staging identity or implement durable HTTP receipt recovery.
                rows = conn.execute(
                    "SELECT staging_id::text,card_id::text,literal,payload "
                    "FROM spine.event_staging WHERE tenant_id=%s "
                    "AND literal='restore_reach.resolved' AND payload->>'task_id'=%s",
                    (tenant, task)).fetchall()
                self.assertEqual(len(rows), 1)
                sid, card, literal, payload = rows[0]
                self.assertEqual(payload['_actor'],
                                 {'type': 'human', 'ref': review['actor']['handle']})
                binding = FoldBinding(sid, card, literal, payload['_actor'])
                self.assertEqual(resolve_fold_receipt(conn, tenant_id=tenant, binding=binding),
                                 {'status': 'pending'})
                fold.fold_staging(conn, tenant_id=tenant)
                receipt = resolve_fold_receipt(conn, tenant_id=tenant, binding=binding)
                self.assertEqual(receipt['status'], 'sealed')
                row = conn.execute(
                    'SELECT fold_staging_id::text,actor_type,actor_ref FROM spine.events '
                    'WHERE tenant_id=%s AND event_id=%s', (tenant, receipt['event_id'])).fetchone()
                self.assertEqual(row, (sid, 'human', review['actor']['handle']))
                self.assertEqual(conn.info.backend_pid, backend)
            self._clean(pool, timeout, backend)
        observations.append({'case': self.id(), 'http': 200, 'duplicate': 409,
                             'exact_observed_source_folded': True, 'actor': 'human',
                             'role': 'spine_app', 'backend': backend,
                             'limit': 'Test-observed staging identity; not API recovery or actual contact proof.'})

    def test_actual_report_birth_and_fold_keep_their_distinct_source_identities(self):
        tenant = session._verify_token(self.client.cookies[session.SESSION_COOKIE])['tid']
        # _pooled also asserts real action callbacks; perform a read-only review
        # alongside this actual intake/fold operation on its same backend.
        with self._pooled() as (pool, timeout, backend):
            self._review(self._task())
            with db.tenant_connection(tenant) as conn:
                result = intake_report(
                    conn, tenant_id=tenant, source_channel='member_web',
                    reporter_ref=None, verification_tier='unverified',
                    content_text='Fictional access ramp maintenance report.',
                    provenance={'source': 'fictional-web', 'chain': []},
                    intake_priority='normal')
                rid, card = result['report_id'], result['card_id']
                row = conn.execute('SELECT report_id::text,card_id::text,origin_card_id::text '
                    'FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                    (tenant, rid)).fetchone()
                self.assertEqual(row, (rid, card, card))
                stages = conn.execute("SELECT staging_id::text,literal,payload FROM spine.event_staging "
                    "WHERE tenant_id=%s AND card_id=%s AND literal='report.received'",
                    (tenant, card)).fetchall()
                self.assertEqual(len(stages), 1)
                sid, literal, payload = stages[0]
                self.assertNotEqual(rid, sid)
                binding = FoldBinding(sid, card, literal, payload['_actor'])
                fold.fold_staging(conn, tenant_id=tenant)
                receipt = resolve_fold_receipt(conn, tenant_id=tenant, binding=binding)
                self.assertEqual(receipt['status'], 'sealed')
                other = str(conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) '
                                         'RETURNING card_id', (tenant,)).fetchone()[0])
                conn.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',
                             (other, tenant, rid))
                self.assertEqual(conn.execute('SELECT origin_card_id::text FROM spine.reports '
                    'WHERE tenant_id=%s AND report_id=%s', (tenant, rid)).fetchone(), (card,))
                # The view owns ancestry reads; inspect this inaccessible base
                # table later through the fixture owner, never grant app SELECT.
                self.assertEqual(resolve_fold_receipt(conn, tenant_id=tenant, binding=binding), receipt)
                self.assertEqual(resolve_fold_receipt(conn, tenant_id=tenant,
                    binding=FoldBinding(sid, other, literal, payload['_actor'])),
                    {'status': 'unavailable'})
                self.assertEqual(conn.info.backend_pid, backend)
            self._clean(pool, timeout, backend)
            visits = self.conn.execute('SELECT card_id::text FROM spine.report_card_ancestry '
                'WHERE tenant_id=%s AND report_id=%s', (tenant, rid)).fetchall()
            self.assertEqual({row[0] for row in visits}, {card, other})
        observations.append({'case': self.id(), 'actual_intake_report': True,
                             'observed_card_visits': 2, 'original_fold_binding_preserved': True,
                             'wrong_subject': 'unavailable', 'role': 'spine_app',
                             'backend': backend,
                             'limit': 'SQL ancestry trigger transfer; not production merge or new intake receipt.'})
