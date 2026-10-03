"""RET1 source authority controls. All methods SOURCE ONLY / UNRUN."""
from lifecycle_fixture_contract import LifecycleCase

class ReportAuthorityWitness(LifecycleCase):
    def test_real_birth_installed_policy_scope_and_prose(self):
        s=self.live(policy='campus');before=self.observation(s)
        self.fx.store(s,marker='Fictional derived access observation A.')
        after=self.observation(s)
        self.assertGreater(len(after['prose']),len(before['prose']))
        self.assertEqual(after['origin'],before['origin'])
        self.assertEqual(after['receipt_id'],before['receipt_id'])
        self.assertEqual(after['policy_ref'],before['policy_ref'])
        self.assertEqual(after['source_version'],before['source_version'])

    def test_missing_policy_and_scope_preserve_admission(self):
        for policy,scope in (('missing','authorized'),('campus','missing')):
            with self.subTest(policy=policy,scope=scope):
                s=self.birth_subject(policy=policy,scope=scope,path='immediate')
                before=self.observation(s)
                self.assertEqual(before['eligibility'],'UNOBSERVABLE')
                self.assertTrue(before['source_text']);self.assertTrue(before['responsibility'])
                self.assertEqual(before['prose'],())
                self.fx.store(s,marker='Fictional derived access observation A.')
                self.no_new_prose(s,before)

    def test_legacy_and_foreign_authority_have_no_positive_default(self):
        for kind in ('legacy_receipt','foreign_receipt','foreign_policy','missing_version'):
            with self.subTest(kind=kind):
                s=self.birth_subject(policy='campus',scope='authorized',path='legacy')
                self.fx.negative(s,kind=kind)
                before=self.observation(s)
                self.assertEqual(before['eligibility'],'UNOBSERVABLE')
                self.assertTrue(before['source_text']);self.assertTrue(before['responsibility'])
                self.fx.store(s,marker='Fictional derived access observation A.')
                self.no_new_prose(s,before)

    def test_receipt_precedes_actual_admission_wait(self):
        for path in ('immediate','protected'):
            with self.subTest(path=path):
                r=self.fx.receipt_wait(path=path)
                self.assertEqual(r['tenant_id'],self.db.tenant)
                self.assertTrue(r['separate_connections'])
                self.assertTrue(r['lock_wait_observed'])
                self.assertLessEqual(r['receipt_at'],r['wait_entered_at'])
                self.assertLess(r['receipt_at'],r['lock_released_at'])
                self.assertGreaterEqual(r['desk_received_at'],r['lock_released_at'])
                self.assertEqual(r['original_anchor'],r['receipt_at'])
                self.assertNotEqual(r['receipt_at'],r['untrusted_provenance_at'])

    def test_protected_complete_identity_and_registration_order(self):
        s=self.live(path='protected');r=self.fx.transfer_trace(s)
        self.assertEqual(r['operations'],('CLAIMED','CARD_READY','ENVELOPE_READY',
            'REPORT_READY','RECEIVED_READY','FINISHED_REPORT','SOURCE_FINALIZED','COMMIT'))
        self.assertEqual(len(set(r['connection_ids'])),1)
        self.assertEqual(len(set(r['transaction_ids'])),1)
        self.assertFalse(r['positive_before_finished'])
        q=self.observation(s)
        for key in ('tenant_id','card_id','report_id','source_dek_id','received_staging_id'):
            self.assertEqual(r[key],q[key])
        self.assertEqual(r['queue_origin'],q['origin'])
        self.assertEqual(r['stage_from_insert'],q['received_staging_id'])
        self.assertEqual(r['stage_from_completed_transfer'],q['received_staging_id'])
        self.assertEqual(r['public_result'],{'card_id':q['card_id'],'report_id':q['report_id']})
        self.assertEqual(r['guarded_finish_count'],1);self.assertEqual(r['raw_delete_count'],0)

    def test_correction_and_new_prose_keep_original_receipt(self):
        s=self.live();before=self.observation(s)
        self.fx.correction(s,expected_version=before['source_version'])
        self.fx.store(s,marker='Fictional derived access observation A.')
        after=self.observation(s)
        self.assertGreater(after['source_version'],before['source_version'])
        self.assertEqual(after['origin'],before['origin'])
        self.assertEqual(after['receipt_id'],before['receipt_id'])
        self.assertEqual(after['clock_id'],before['clock_id'])

    def test_abort_each_creation_finish_and_registration_boundary(self):
        for nesting in ('top_level','enclosing_savepoint'):
            for boundary in ('receipt','card','envelope','report','received',
                             'finish','registration','deferred_validation'):
                with self.subTest(nesting=nesting,boundary=boundary):
                    r=self.fx.interrupt(boundary=boundary,nesting=nesting)
                    self.assertTrue(r['injected_boundary_reached'])
                    self.assertTrue(r['owner_rollback_observed'])
                    self.assertEqual(r['queue_after'],r['queue_before'])
                    self.assertEqual(r['receipt_after'],r['receipt_before'])
                    self.assertEqual(r['new_attempt_rows_after'],())
                    self.assertEqual(r['positive_rows_after'],())
                    self.assertFalse(r['inner_commit'])

    def test_valid_runtime_denied_direct_authority_mutation(self):
        for target in ('policy','bridge','receipt','source_head','resolution','private_erase'):
            with self.subTest(target=target):
                r=self.fx.privilege(target=target)
                self.assertEqual(r['session_user'],self.db.runtime_login)
                self.assertEqual(r['current_user'],'spine_app')
                self.assertFalse(r['superuser']);self.assertFalse(r['bypassrls'])
                self.assertTrue(r['attempt_reached'])
                self.assert_refusal(r['error'],binding='direct_privilege',
                    forbidden=tuple(r['forbidden_markers']))
                self.assertEqual(r['after'],r['before'])

    def test_no_echo_driver_errors_and_privacy_projection(self):
        from lifecycle_fixture_contract import ERROR_BINDINGS,SetupNotQualified
        for kind in ('permission','clock_mismatch','cancellation','foreign_tenant'):
            with self.subTest(kind=kind):
                if ERROR_BINDINGS[kind] is None:
                    raise SetupNotQualified('RET1_READINESS: specific error mapping absent')
                s=self.live();r=self.fx.privacy(s,kind=kind)
                self.assertTrue(r['real_consumer_reached'])
                self.assertEqual(r['boundary'],ERROR_BINDINGS[kind]['boundary'])
                self.assertFalse(r['poison'])
                self.assert_refusal(r['error'],binding=kind,
                    forbidden=(r['source_marker'],r['prose_marker']))
                self.assertEqual(r['projection_person_fields'],())

