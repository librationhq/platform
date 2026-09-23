"""Independent receipt probes. Explicit runner selects only these methods.

The inherited fixture creates fictional tenants and an actual spine_app
connection; no inherited tests are implicitly credited.
"""
from dataclasses import replace
import json
from uuid import uuid4
import psycopg
from packages.spine.store import fold
from packages.spine.store.fold_receipts import resolve_fold_receipt
from packages.spine.tests.test_fold_receipts import FoldReceipts


class ReceiptReview(FoldReceipts):
    def test_pending_update_cannot_reuse_completed_staging_identity(self):
        original = self.stage()
        fold.fold_staging(self.conn, tenant_id=self.tenant)
        receipt = self.result(original)
        self.assertEqual(receipt['status'], 'sealed')
        self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s', (original.staging_id,))
        fresh = self.stage()
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                              (original.staging_id, fresh.staging_id))
        self.assertEqual(self.result(fresh), {'status': 'pending'})
        self.assertEqual(self.result(original), receipt)
        self.assertEqual(self.count('event_staging_outcomes'), 1)

    def test_legacy_update_cannot_reuse_deleted_quarantine_identity(self):
        original = self.stage(literal='notice.approved', actor=None)
        fold.fold_staging(self.conn, tenant_id=self.tenant)
        receipt = self.result(original)
        self.assertEqual(receipt['status'], 'quarantined')
        self.owner.execute('DELETE FROM spine.staging_quarantine WHERE quarantine_id=%s',
                           (receipt['quarantine_id'],))
        fresh = str(self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) '
            "VALUES(%s,'{}','Fictional unrelated legacy row') RETURNING quarantine_id", (self.tenant,)).fetchone()[0])
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.staging_quarantine SET quarantine_id=%s WHERE quarantine_id=%s',
                              (receipt['quarantine_id'], fresh))
        self.assertEqual(self.result(original), {'status': 'unavailable'})
        self.assertEqual(self.conn.execute('SELECT quarantine_id::text FROM spine.staging_quarantine '
            'WHERE quarantine_id=%s', (fresh,)).fetchone(), (fresh,))
        self.assertEqual(self.count('event_staging_outcomes'), 1)

    def test_every_falsy_actor_keeps_existing_machine_default_and_human_quarantine(self):
        actors = [None, False, 0, '', [], {}]
        machine = [self.stage(card=None, literal='degrade.entered', actor=actor, payload={'scope': 'system'}) for actor in actors]
        human = [self.stage(literal='notice.approved', actor=actor) for actor in actors]
        for binding in machine + human:
            self.assertEqual(self.result(binding), {'status': 'pending'})
        self.assertEqual(fold.fold_staging(self.conn, tenant_id=self.tenant), {'sealed': 6, 'quarantined': 6})
        for binding in machine:
            with self.subTest(branch='machine', actor=binding.actor):
                receipt = self.result(binding)
                self.assertEqual(receipt['status'], 'sealed')
                self.assertEqual(self.conn.execute('SELECT card_id,actor_type,actor_ref FROM spine.events '
                    'WHERE event_id=%s', (receipt['event_id'],)).fetchone(), (None, 'system_job', 'unattributed'))
                self.assertEqual(self.result(replace(binding, card_id=self.card)), {'status': 'unavailable'})
        for binding in human:
            with self.subTest(branch='human', actor=binding.actor):
                self.assertEqual(self.result(binding)['status'], 'quarantined')
        self.assertEqual(self.count('event_staging_outcomes'), 12)

    def test_uncommitted_fold_is_not_visible_and_outer_rollback_preserves_pending(self):
        binding = self.stage()
        with self.connection() as observer:
            with self.assertRaisesRegex(RuntimeError, 'fictional rollback'):
                with self.conn.transaction():
                    self.assertEqual(fold.fold_staging(self.conn, tenant_id=self.tenant), {'sealed': 1, 'quarantined': 0})
                    self.assertEqual(self.result(binding)['status'], 'sealed')
                    self.assertEqual(resolve_fold_receipt(observer, tenant_id=self.tenant, binding=binding), {'status': 'pending'})
                    raise RuntimeError('fictional rollback')
            self.assertEqual(self.count('events'), 0)
            self.assertEqual(self.count('event_staging_outcomes'), 0)
            self.assertEqual(resolve_fold_receipt(observer, tenant_id=self.tenant, binding=binding), {'status': 'pending'})
            self.assertEqual(fold.fold_staging(self.conn, tenant_id=self.tenant), {'sealed': 1, 'quarantined': 0})
            self.assertEqual(resolve_fold_receipt(observer, tenant_id=self.tenant, binding=binding), self.result(binding))

    def test_existing_sealed_receipt_never_crosses_current_app_tenant(self):
        binding = self.stage()
        fold.fold_staging(self.conn, tenant_id=self.tenant)
        receipt = self.result(binding)
        self.assertEqual(receipt['status'], 'sealed')
        foreign = str(uuid4())
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (foreign,))
        self.assertEqual(resolve_fold_receipt(self.conn, tenant_id=foreign, binding=binding), {'status': 'unavailable'})
        with self.assertRaises(ValueError):
            resolve_fold_receipt(self.conn, tenant_id=self.tenant, binding=binding)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging_outcomes').fetchone()[0], 0)
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.result(binding), receipt)

    def test_second_receipt_database_fault_rolls_back_batch_then_poison_isolates(self):
        from packages.spine.store.fold_receipts import FoldOutcomeWriteFailed
        first, second = self.stage(), self.stage()
        poison = self.stage(literal='notice.approved', actor=None)
        last = self.stage()
        bindings = [first, second, poison, last]
        ordered = [str(row[0]) for row in self.conn.execute('SELECT staging_id FROM spine.event_staging '
            'WHERE tenant_id=%s ORDER BY created_at,staging_seq', (self.tenant,))]
        self.assertEqual(ordered, [b.staging_id for b in bindings])
        head_before = self.conn.execute('SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s',
                                       (self.tenant,)).fetchall()
        name = 'review_one_fault_' + uuid4().hex
        # Fault only if the first exact event/outcome and its folded source
        # actually exist in this transaction. A first-item failure cannot pass.
        self.owner.execute(f'''CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql AS $$
          BEGIN
            IF NEW.staging_id::text=TG_ARGV[1] AND EXISTS (
              SELECT 1 FROM spine.event_staging_outcomes o JOIN spine.event_staging s
                ON s.tenant_id=o.tenant_id AND s.staging_id=o.staging_id
              WHERE o.tenant_id=NEW.tenant_id AND o.staging_id::text=TG_ARGV[0]
                AND o.event_id IS NOT NULL AND s.folded) THEN
              RAISE EXCEPTION 'Fictional second receipt fault' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
          END $$''')
        self.owner.execute(f"CREATE TRIGGER {name} BEFORE INSERT ON spine.event_staging_outcomes "
            f"FOR EACH ROW EXECUTE FUNCTION spine.{name}('{first.staging_id}','{second.staging_id}')")
        try:
            with self.assertRaises(FoldOutcomeWriteFailed) as raised:
                fold.fold_staging(self.conn, tenant_id=self.tenant)
            self.assertEqual(getattr(raised.exception.__cause__, 'sqlstate', None), 'P0F01')
            for table in ('events', 'event_staging_outcomes', 'staging_quarantine'):
                self.assertEqual(self.count(table), 0)
            self.assertEqual(self.conn.execute('SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s',
                (self.tenant,)).fetchall(), head_before)
            for binding in bindings:
                self.assertEqual(self.result(binding), {'status': 'pending'})
                self.assertFalse(self.conn.execute('SELECT folded FROM spine.event_staging WHERE staging_id=%s',
                    (binding.staging_id,)).fetchone()[0])
        finally:
            self.owner.execute(f'DROP TRIGGER {name} ON spine.event_staging_outcomes')
            self.owner.execute(f'DROP FUNCTION spine.{name}()')
        self.assertEqual(fold.fold_staging(self.conn, tenant_id=self.tenant), {'sealed': 3, 'quarantined': 1})
        self.assertEqual(self.result(poison)['status'], 'quarantined')
        for binding in [first, second, last]:
            self.assertEqual(self.result(binding)['status'], 'sealed')
        self.assertEqual(self.conn.execute('SELECT head_seq FROM spine.chain_state WHERE tenant_id=%s',
            (self.tenant,)).fetchone()[0], 3)

    def test_missing_origin_refuses_at_insert_then_actual_source_can_fold(self):
        import hashlib
        from packages.spine.store.fold_receipts import FoldBinding
        sid = str(uuid4())
        actor = {'type': 'system_job', 'ref': 'fixture.fold'}
        payload = {'fixture': 'same fictional payload'}
        envelope = {'tenant_id': self.tenant, 'seq': 1, 'card_id': self.card,
                    'literal': 'notice.drafted', 'actor': actor, 'payload': payload}
        canonical = fold._canonical(envelope)
        with self.assertRaises(psycopg.Error) as raised:
            self.conn.execute('INSERT INTO spine.events '
                '(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) '
                "VALUES(%s,1,%s,'notice.drafted','system_job','fixture.fold',%s,%s,%s,%s)",
                (self.tenant, self.card, json.dumps(payload), canonical, hashlib.sha256(canonical).digest(), sid))
        self.assertEqual(raised.exception.sqlstate, 'P0F01')
        for table in ('events', 'event_staging_outcomes', 'staging_quarantine'):
            self.assertEqual(self.count(table), 0)
        binding = FoldBinding(sid, self.card, 'notice.drafted', actor)
        self.assertEqual(self.result(binding), {'status': 'unavailable'})
        self.conn.execute('INSERT INTO spine.event_staging(tenant_id,staging_id,card_id,literal,payload) '
            "VALUES(%s,%s,%s,'notice.drafted',%s)",
            (self.tenant, sid, self.card, json.dumps({**payload, '_actor': actor})))
        self.assertEqual(self.result(binding), {'status': 'pending'})
        self.assertEqual(fold.fold_staging(self.conn, tenant_id=self.tenant), {'sealed': 1, 'quarantined': 0})
        self.assertEqual(self.result(binding)['status'], 'sealed')
