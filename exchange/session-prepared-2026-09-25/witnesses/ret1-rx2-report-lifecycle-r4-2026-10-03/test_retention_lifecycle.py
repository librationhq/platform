"""RET1 lifecycle controls; SOURCE ONLY / UNRUN, no skipped obligations."""
from lifecycle_fixture_contract import LifecycleCase,SetupNotQualified

class ReportLifecycleWitness(LifecycleCase):
    def test_real_nonzero_expiry_erases_entire_slice_at_commit(self):
        s=self.populated();before=self.observation(s)
        complete_before=self.complete_snapshot(s)
        self.fx.wait(s,boundary='expired')
        self.fx.erase(s)
        after=self.observation(s)
        self.assertEqual(after['source_text'],'')
        self.assertEqual(after['prose'],tuple('' for _ in before['prose']))
        self.assertEqual(tuple(k for k,_ in after['keys']),tuple(k for k,_ in before['keys']))
        self.assertTrue(all(wrapped==b'' for _,wrapped in after['keys']))
        self.assertEqual(after['source_commitment'],before['source_commitment'])
        self.assertEqual(after['receipt_id'],before['receipt_id'])
        r=self.fx.transaction(kind='last_erase_commit')
        self.assertTrue(r['known_commit']);self.assertFalse(r['prepared_only'])
        self.assertTrue(r['retention_staging_id'])
        # Seal verification is deliberately separate from a folded flag.
        self.assertIsNone(r['claimed_sealed_id_without_correspondence'])
        complete_after=self.complete_snapshot(s)
        self.assert_whole_clear(complete_before,complete_after)
        self.assert_history_preserved(complete_before['history'],complete_after['history'],
            allowed_new=r['actual_appended_erasure_fact_ids'])

    def test_later_nonzero_member_refusal_rolls_back_all_facts(self):
        # BLOCKED_C27 until an independently reviewed lawful constructor exists.
        # No trigger disabling, fallback ordinary sibling, skip or xfail.
        s=self.populated()
        adverse=self.fx.refusing_member(s)
        if adverse is None:
            raise SetupNotQualified('RET1_READINESS: C27 lawful adverse constructor absent')
        self.assertTrue(adverse['nonzero_later_member'])
        self.assertTrue(adverse['lawful_birth_proved'])
        self.fx.wait(s,boundary='expired')
        before=self.fx.retained(s)
        r=self.fx.transaction(kind='refusing_erase')
        self.assertTrue(r['earlier_nonzero_scrub_reached'])
        self.assertTrue(r['later_refusal_reached']);self.assertTrue(r['owner_rollback_observed'])
        self.assertEqual(self.fx.retained(s),before)
        self.assertEqual(r['committed_retention_events'],())

    def test_open_pause_past_stored_projection_retains_running_lifetime(self):
        s=self.live();act=self.fx.control(s,cause='discovery',action='start')
        frozen=self.observation(s)
        self.fx.wait(s,boundary='past_projection');after=self.observation(s)
        self.assertGreater(after['as_of'],after['stored_deadline'])
        self.assertEqual(after['eligibility'],'ELIGIBLE')
        self.assertEqual(after['running'],frozen['running'])
        self.assertEqual(after['remaining'],frozen['remaining'])
        self.assertEqual(after['origin'],frozen['origin'])
        self.assertEqual(after['deadline']-after['as_of'],after['remaining'])
        self.fx.control(s,cause='discovery',action='close',act=act)
        self.assertEqual(self.observation(s)['origin'],frozen['origin'])

    def test_overlap_close_one_and_repeat_resume_do_not_double_extend(self):
        s=self.live();x=self.fx.control(s,cause='discovery',action='start')
        y=self.fx.control(s,cause='restore',action='start')
        frozen=self.observation(s)
        self.fx.control(s,cause='discovery',action='close',act=x)
        once=self.observation(s)
        self.assertEqual(once['running'],frozen['running'])
        self.fx.control(s,cause='discovery',action='close',act=x)
        repeat=self.observation(s)
        self.assertEqual(repeat['revision'],once['revision'])
        self.assertEqual(repeat['running'],once['running'])
        self.fx.control(s,cause='restore',action='close',act=y)
        final=self.observation(s)
        self.assertEqual(final['origin'],frozen['origin'])
        starts=[a for a,b in final['intervals']];ends=[b for a,b in final['intervals']]
        self.assertEqual(len(starts),2);self.assertTrue(all(ends))
        # This fixture deliberately overlaps the two real authorized intervals.
        self.assertLess(max(starts),min(ends))
        union=max(ends)-min(starts)
        from datetime import timedelta
        self.assertEqual(final['deadline'],final['origin']+timedelta(seconds=2)+union)

    def test_all_four_late_causes_preserve_expired_debt_without_revival(self):
        for cause in ('hold','discovery','restore','exit'):
            with self.subTest(cause=cause):
                s=self.populated();self.fx.wait(s,boundary='expired')
                before=self.observation(s)
                self.assertGreaterEqual(before['running'],before['running']+before['remaining'])
                act=self.fx.control(s,cause=cause,action='start')
                after=self.observation(s)
                details=self.fx.act_details(s,act=act)
                self.assertEqual(details['report_id'],after['report_id'])
                self.assertEqual(details['source_version'],after['source_version'])
                self.assertEqual(details['cause'],cause)
                self.assertTrue(details['verified_actor_id'])
                self.assertTrue(details['authorized_purpose_id'])
                self.assertTrue(details['keep_id'])
                self.assertEqual(details['keep_status'],'ACTIVE')
                self.assertEqual(details['clock_tolling_intervals'],())
                self.assertEqual(details['overdue_deadline'],before['deadline'])
                self.assertTrue(details['overdue_duty_id'])
                if cause=='hold':
                    self.assertEqual(after['hold'],'ACTIVE')
                    self.assertEqual(len(set(details['approval_actor_ids'])),2)
                self.assertEqual(after['eligibility'],'WITHHELD')
                self.assertEqual(after['intervals'],before['intervals'])
                self.assertEqual(after['origin'],before['origin'])
                self.fx.store(s,marker='Fictional derived access observation C.')
                self.no_new_prose(s,before)
                self.assertTrue(after['source_text']);self.assertTrue(after['responsibility'])
                self.fx.control(s,cause=cause,action='close',act=act)
                lifted=self.observation(s)
                self.assertEqual(lifted['eligibility'],'WITHHELD')
                exposure=self.fx.act_details(s,act=act)
                self.assertEqual(exposure['keep_status'],'LIFTED')
                self.assertEqual(exposure['overdue_duty_id'],details['overdue_duty_id'])
                self.assertEqual(exposure['overdue_deadline'],details['overdue_deadline'])
                self.assertTrue(exposure['duty_exposed'])

    def test_projection_revision_mismatch_withholds_without_read_repair(self):
        for kind in ('projection','revision','interval_authority'):
            with self.subTest(kind=kind):
                s=self.live();self.fx.negative(s,kind=kind)
                retained=self.fx.retained(s);before=self.observation(s)
                self.assertEqual(before['eligibility'],'UNOBSERVABLE')
                self.fx.store(s,marker='Fictional derived access observation C.')
                self.no_new_prose(s,before)
                self.assertEqual(self.fx.retained(s),retained)

    def test_real_two_connection_races_revalidate_each_winner(self):
        for kind in ('storage_erase','hold_erase','pause_expiry','correction_stale_version'):
            for winner in ('first','second'):
                with self.subTest(kind=kind,winner=winner):
                    r=self.fx.race(kind=kind,winner=winner)
                    self.assertEqual(len(set(r['backend_ids'])),2)
                    self.assertTrue(r['barrier_first_entered'])
                    self.assertTrue(r['blocked_second_observed'])
                    self.assertTrue(r['first_commit_before_second_revalidation'])
                    self.assertEqual(r['winner'],winner)
                    self.assertTrue(r['loser_revalidated'])
                    self.assertEqual(r['unexpected_mutations'],())
                    self.require_positive_authority(r['subject'],selection='exercise')
                    after=self.observation(r['subject'])
                    all_after=self.complete_snapshot(r['subject'])
                    all_before=r['complete_before']
                    before=r['before']  # independently queried before barrier
                    self.assertEqual(after['origin'],before['origin'])
                    if kind=='storage_erase':
                        self.assertEqual(after['source_text'],'')
                        self.assertTrue(all(text=='' for text in after['prose']))
                        self.assertTrue(all(key==b'' for _,key in after['keys']))
                        if winner=='first':
                            writer=r['complete_after_writer_commit']
                            window=r['storage_first_window']
                            self.assertLessEqual(window['writer_commit_observed_at'],
                                                 window['membership_observed_at'])
                            self.assertLess(window['membership_observed_at'],
                                            window['erase_started_at'])
                            self.assertNotEqual(window['membership_backend_id'],
                                                r['writer_backend_id'])
                            self.assertEqual(writer['scope'],all_before['scope'])
                            self.assertEqual(set(writer['reports']),set(all_before['reports']))
                            for rid,old_row in all_before['reports'].items():
                                self.assertEqual(writer['reports'][rid],old_row)
                            self.assertEqual(writer['clock']['receipt_at'],
                                             all_before['clock']['receipt_at'])
                            for family in ('prose','keys'):
                                self.assertLessEqual(set(all_before[family]),set(writer[family]))
                                for identity,old_row in all_before[family].items():
                                    self.assertEqual(writer[family][identity],old_row)
                            added_prose=set(writer['prose'])-set(all_before['prose'])
                            added_keys=set(writer['keys'])-set(all_before['keys'])
                            self.assertTrue(added_prose)
                            self.assertEqual(added_prose,set(r['committed_writer_prose_ids']))
                            self.assertEqual(added_keys,set(r['committed_writer_new_registry_ids']))
                            self.assertTrue(set(r['committed_writer_affected_registry_ids']))
                            for pid in added_prose:
                                member=writer['prose'][pid]
                                self.assertTrue(member['body'])
                                self.assertIn(member['dek_id'],r['committed_writer_affected_registry_ids'])
                                self.assertIn(member['dek_id'],writer['keys'])
                                self.assertTrue(writer['keys'][member['dek_id']]['wrapped'])
                            self.assert_history_preserved(all_before['history'],writer['history'],
                                allowed_new=r['writer_appended_fact_ids'])
                            self.assert_whole_clear(writer,all_after)
                            self.assert_history_preserved(writer['history'],all_after['history'],
                                allowed_new=r['erasure_appended_fact_ids'])
                        else:
                            self.assert_whole_clear(all_before,all_after)
                            self.assertEqual(r['new_prose_rows'],())
                            self.assertEqual(r['committed_writer_prose_ids'],())
                            self.assertEqual(r['committed_writer_new_registry_ids'],())
                            self.assert_history_preserved(all_before['history'],all_after['history'],
                                allowed_new=r['erasure_appended_fact_ids'])
                    elif kind=='hold_erase':
                        if winner=='first':
                            self.assertEqual(after['hold'],'ACTIVE')
                            self.assertEqual(after['source_text'],before['source_text'])
                            self.assertEqual(after['keys'],before['keys'])
                            self.assertTrue(after['responsibility'])
                        else:
                            self.assertEqual(after['source_text'],'')
                            self.assertTrue(all(key==b'' for _,key in after['keys']))
                            self.assertTrue(all(text=='' for text in after['prose']))
                            self.assert_whole_clear(all_before,all_after)
                    elif kind=='pause_expiry':
                        if winner=='first':
                            self.assertEqual(after['eligibility'],'ELIGIBLE')
                            self.assertTrue(any(end is None for _,end in after['intervals']))
                            self.assertGreater(after['remaining'],after['remaining']*0)
                        else:
                            self.assertEqual(after['eligibility'],'WITHHELD')
                            self.assertFalse(any(end is None for _,end in after['intervals']))
                    else:
                        self.assertGreater(after['source_version'],before['source_version'])
                        if winner=='first':
                            self.assertEqual(r['stale_application_disposition'],'CONFLICT')
                            self.assertEqual(r['new_prose_rows'],())
                        else:
                            applied=r['application_observation']
                            self.assertEqual(applied['source_version'],before['source_version'])
                            self.assertTrue(applied['actual_row_id'])
                            self.assertTrue(applied['body'])
                            self.assertEqual(applied['report_id'],after['report_id'])
                            self.assertEqual(r['application_commit_before_correction'],True)
                            retained=self.fx.application_history(r['subject'],row_id=applied['actual_row_id'])
                            self.assertEqual(retained,applied['retained_identity'])
                        # A stale version may never appear as current authority
                        # after the actual correction has committed.
                        self.assertEqual(r['current_bridge_source_version'],after['source_version'])

    def test_source_erase_prevents_later_first_prose(self):
        s=self.live();before=self.observation(s);self.assertEqual(before['prose'],())
        members=self.complete_snapshot(s);self.assertEqual(members['prose'],{})
        self.fx.wait(s,boundary='expired');self.fx.erase(s)
        erased=self.observation(s);self.assertEqual(erased['source_text'],'')
        post_erasure=self.complete_snapshot(s)
        self.fx.store(s,marker='Fictional derived access observation A.')
        self.no_new_prose(s,erased)
        after_attempt=self.complete_snapshot(s)
        self.assert_whole_clear(members,after_attempt)
        self.assert_whole_clear(post_erasure,after_attempt)
        # Withheld first storage may create the existing structured run/event,
        # but grants no new source receipt/commitment/transfer/resolution or
        # retention-event authority. No append IDs are presumed from a diff.
        self.assert_history_preserved(post_erasure['history'],after_attempt['history'],
            allowed_new={family:() for family in post_erasure['history']})

    def test_prepared_outer_abort_late_commit_and_unknown_reconcile(self):
        for kind in ('prepared_outer_abort','deadline_before_outer_commit','lost_ack_reconcile','lost_ack_missing_result'):
            with self.subTest(kind=kind):
                r=self.fx.transaction(kind=kind)
                self.assertTrue(r['boundary_reached'])
                self.assertFalse(r['prepared_claimed_committed'])
                self.assertEqual(r['replay_count'],0)
                self.assertEqual(r['new_origin_count'],0)
                if kind=='prepared_outer_abort':
                    self.assertEqual(r['after'],r['before'])
                    self.assertTrue(r['owner_rollback_observed'])
                elif kind=='deadline_before_outer_commit':
                    self.assertFalse(r['claimed_commit_before_expiry'])
                    self.assertTrue(r['overdue_duty_recorded'])
                else:
                    self.assertEqual(r['reported_outcome'],'UNKNOWN_COMMIT')
                    self.assertEqual(r['reconciled_attempt_id'],r['original_attempt_id'])
                    self.assertTrue(r['fresh_authorized_read'])
                    self.assertEqual(r['lookup_attempt_id'],r['original_attempt_id'])
                    self.assertEqual(r['erasure_result_count'],r['expected_retained_count'])
                    self.assertEqual(r['retention_staging_count'],r['expected_retained_count'])
                    self.assertLessEqual(r['expected_retained_count'],1)
                    if kind=='lost_ack_missing_result':
                        self.assertIsNone(r['retained_result'])
                        self.assertEqual(r['reconciled_outcome'],'UNKNOWN_COMMIT')
                        self.assertEqual(r['expected_retained_count'],0)
                    else:
                        self.assertEqual(r['retained_result'],r['original_exact_result'])
                        self.assertEqual(r['retained_terminal_identity'],r['original_terminal_identity'])
                        self.assertEqual(r['reconciled_outcome'],r['original_exact_outcome'])
                        self.assertEqual(r['expected_retained_count'],1)

    def test_world_failure_not_poison_and_poison_requires_owner_exit(self):
        for kind in ('infrastructure','clock','schema','cancellation','typed_input_poison'):
            with self.subTest(kind=kind):
                r=self.fx.transaction(kind=kind)
                self.assertTrue(r['boundary_reached']);self.assertFalse(r['quiet_zero'])
                if kind!='typed_input_poison':
                    self.assertFalse(r['dead_lettered'])
                    self.assertEqual(r['queue_after'],r['queue_before'])
                else:
                    self.assertTrue(r['owner_rollback_before_reacquire'])
                    self.assertTrue(r['fresh_top_level_exact_input'])
                    self.assertFalse(r['savepoint_as_owner_exit'])

    def test_erased_words_cannot_return_through_controls_or_correction(self):
        from lifecycle_fixture_contract import SetupNotQualified
        for kind in ('pause','resume','hold_lift','source_correction','policy_correction'):
            with self.subTest(kind=kind):
                expected=self.fx.outcome_binding(kind='post_erasure_'+kind)
                if expected is None:
                    raise SetupNotQualified('RET1_READINESS: exact post-erasure outcome absent')
                s=self.populated();self.fx.wait(s,boundary='expired');self.fx.erase(s)
                erased=self.observation(s);members=self.complete_snapshot(s)
                self.assertTrue(erased['erasure_resolution_id'])
                r=self.fx.transaction(kind='post_erasure_'+kind,subject=s,
                    expected_version=erased['source_version'],
                    erasure_resolution_id=erased['erasure_resolution_id'])
                self.assertEqual(r['report_id'],erased['report_id'])
                self.assertEqual(r['source_version'],erased['source_version'])
                self.assertEqual(r['erasure_resolution_id'],erased['erasure_resolution_id'])
                self.assertEqual(r['reached_boundary'],expected['boundary'])
                self.assertEqual(r['actual_outcome'],expected['outcome'])
                after=self.observation(s);complete=self.complete_snapshot(s)
                self.assertEqual(after['source_text'],'')
                self.assertEqual(after['prose'],erased['prose'])
                self.assertEqual(after['keys'],erased['keys'])
                self.assertEqual(after['source_commitment'],erased['source_commitment'])
                self.assert_whole_clear(members,complete)
                self.assert_history_preserved(members['history'],complete['history'],
                    allowed_new=r['actual_appended_control_fact_ids'])

