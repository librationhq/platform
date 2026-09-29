

class GovernedHandoffCutBSourceEdges(unittest.TestCase):
    """PR91 source-model boundaries, before corrected product integration.

    Declared observations/receipts test SQL consistency, not an external lookup,
    provider result, client acknowledgment or performer. These methods are not
    meaningful RED until their actual producer/schema prerequisites succeed.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _row = GovernedHandoffCutBStore._row
    _facts = GovernedHandoffCutBStore._facts
    _new_episode = GovernedHandoffCutBStore._new_episode
    _prepare = GovernedHandoffCutBStore._prepare
    _claim = GovernedHandoffCutBStore._claim
    _permit = GovernedHandoffCutBStore._permit
    _prepared_claim = GovernedHandoffCutBStore._prepared_claim
    _execution_uncertain = GovernedHandoffCutBStore._execution_uncertain
    _observation = GovernedHandoffCutBStore._observation
    _append_observation = GovernedHandoffCutBStore._append_observation
    _entry = GovernedHandoffCutBFence._entry
    _receipt_model = GovernedHandoffCutBHistory._receipt_model
    _known = GovernedHandoffCutBHistory._known

    def _source_state(self, episode, card, attempt):
        """Observe source rows and ordered proof without manufacturing a state."""
        return {
            'episode': self._row('emergency_handoffs', 'episode_id', episode),
            'attempt': self._row('emergency_handoff_attempts', 'attempt_id', attempt),
            'outbox': self._row('emergency_handoff_outbox', 'attempt_id', attempt),
            'permits': self.conn.execute('SELECT to_jsonb(p) FROM spine.emergency_handoff_permits p '
                'WHERE tenant_id=%s AND attempt_id=%s ORDER BY permit_id',
                (db_util.TENANT, attempt)).fetchall(),
            'progress': self.conn.execute("SELECT card_id,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='redirect.handoff_progress' "
                "AND payload->>'episode_id'=%s ORDER BY staging_seq",
                (db_util.TENANT, episode)).fetchall(),
            'contacts': self.conn.execute("SELECT card_id,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='redirect.contact_attempted' "
                "AND payload->>'attempt_id'=%s ORDER BY staging_seq",
                (db_util.TENANT, attempt)).fetchall(),
            'card': self.conn.execute('SELECT overlay FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone(),
        }

    def test_standalone_progress_copy_refuses_without_a_source_update(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        _, other_card = handoff_web(self)
        handoff_fold(self)
        original = self._facts(episode)[-1]
        self.assertEqual(original['operation'], 'permit_reserved')
        before = self._source_state(episode, card, attempt)
        self.assertEqual(sum(row[1] == original for row in before['progress']), 1)
        self.assertEqual(str(next(row[0] for row in before['progress'] if row[1] == original)), card)
        other_before = self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
            (db_util.TENANT, other_card)).fetchone()
        # Both are unsolicited duplicates. The wrong-card subcase observes
        # combined binding/uniqueness refusal; it does not isolate each guard.
        for target in [card, other_card]:
            with self.subTest(target=target), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                with handoff_named(self, 'eh_progress_binding'):
                    self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,'redirect.handoff_progress',%s::jsonb)",
                        (db_util.TENANT, target, json.dumps(original)))
            self.assertEqual(self._source_state(episode, card, attempt), before)
            self.assertEqual(self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (db_util.TENANT, other_card)).fetchone(), other_before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoffs '
            'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, other_card)).fetchone()[0], 0)

    def test_unavailable_preserves_absorbing_reason_and_identical_repeat_is_noop(self):
        for absorbing in ['outcome_unknown', 'artifact_revoked']:
            with self.subTest(absorbing=absorbing):
                episode, card, attempt, claim, permit = self._prepared_claim()
                self._execution_uncertain(attempt)
                if absorbing == 'outcome_unknown':
                    with self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        self._append_observation(attempt, self._observation(attempt, 'conflict'))
                    known = [f for f in self._facts(episode) if f['operation'] == 'outcome_observed'][-1]
                    self.assertEqual(known['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                        'provenance': 'lookup_result', 'result_kind': 'conflict'})
                else:
                    artifact = self._row('emergency_handoffs', 'episode_id', episode)['artifact_id']
                    result = self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
                        json={'request_id': str(uuid4()), 'reason': 'Fictional authority withdrawn.'})
                    self.assertEqual(result.status_code, 200, result.text)
                    with self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',"
                            "manual_reason='artifact_revoked' WHERE tenant_id=%s AND episode_id=%s",
                            (db_util.TENANT, episode))
                before = self._source_state(episode, card, attempt)
                self.assertEqual((before['episode']['phase'], before['episode']['manual_reason'],
                    before['episode']['recovery_pending']), ('manual_required', absorbing, True))
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                    self._append_observation(attempt, self._observation(attempt, 'unavailable'))
                after = self._source_state(episode, card, attempt)
                self.assertEqual((after['episode']['phase'], after['episode']['manual_reason'],
                    after['episode']['recovery_pending']), ('manual_required', absorbing, True))
                for key in ['episode_id', 'card_id', 'artifact_id', 'artifact_sha256', 'attempt_ids',
                            'origin_at', 'first_due_at', 'contact_index', 'next_due_at']:
                    self.assertEqual(after['episode'][key], before['episode'][key], key)
                for key in ['attempt_id', 'request_snapshot', 'request_sha256', 'expected_store_uuid', 'status']:
                    self.assertEqual(after['attempt'][key], before['attempt'][key], key)
                self.assertEqual(after['outbox'], before['outbox'])
                self.assertEqual(after['permits'], before['permits'])
                self.assertEqual(after['contacts'], before['contacts'])
                self.assertEqual(after['card'], before['card'])
                self.assertEqual(after['progress'][:-1], before['progress'])
                last = after['progress'][-1][1]
                self.assertEqual(last['operation'], 'outcome_observed')
                self.assertEqual(last['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                    'provenance': 'lookup_result', 'result_kind': 'unavailable'})
                self.assertEqual(after['episode']['revision'], before['episode']['revision']+1)
                self.assertEqual(after['attempt']['lookup_observations'][:-1], before['attempt']['lookup_observations'])
                self.assertEqual(after['attempt']['lookup_observations'][-1]['kind'], 'unavailable')
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self._append_observation(attempt, self._observation(attempt, 'unavailable'))
                self.assertEqual(self._source_state(episode, card, attempt), after)
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    with handoff_named(self, 'eh_episode_transition'):
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                            'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
                    with handoff_named(self, 'eh_outbox_transition'):
                        self._claim(attempt)
                self.assertEqual(self._source_state(episode, card, attempt), after)

    def test_execution_uncertainty_uses_closed_nonnull_contract_causes(self):
        for cause in ['callback_error', 'outcome_commit_ack_uncertain', 'unresolved_claim_recovered']:
            with self.subTest(cause=cause):
                episode, card, attempt, claim, permit = self._prepared_claim()
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s '
                        'WHERE tenant_id=%s AND attempt_id=%s', (cause, db_util.TENANT, attempt))
                before = self._source_state(episode, card, attempt)
                self.assertTrue(before['episode']['recovery_pending'])
                self.assertEqual(before['outbox']['state'], 'reconcile')
                self.assertEqual(before['attempt']['lookup_observations'], [])
                self.assertEqual(before['progress'][-1][1]['data'], {'outcome': 'unknown',
                    'receipt_sha256': None, 'provenance': 'execution_uncertainty', 'cause': cause})
                for bad in [None, 'commit_ack_uncertain', 'worker_lost']:
                    with self.subTest(bad=bad), self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        with handoff_named(self, 'eh_observation_binding'):
                            self.conn.execute('UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s '
                                'WHERE tenant_id=%s AND attempt_id=%s', (bad, db_util.TENANT, attempt))
                    self.assertEqual(self._source_state(episode, card, attempt), before)

    def test_known_receipt_requires_nonnull_provenance_with_lawful_model_positive(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        # Explicit structural model: no SQLite accept or lookup occurred.
        receipt = self._receipt_model(attempt, permit, 'refused')
        before = self._source_state(episode, card, attempt)
        for bad in [None, 'provider_result']:
            with self.subTest(provenance=bad), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                with handoff_named(self, 'eh_observation_binding'):
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,'
                        'result_provenance=%s WHERE tenant_id=%s AND attempt_id=%s',
                        (json.dumps(receipt), bad, db_util.TENANT, attempt))
            self.assertEqual(self._source_state(episode, card, attempt), before)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt, receipt)
        after = self._source_state(episode, card, attempt)
        self.assertEqual(after['attempt']['status'], 'observed')
        self.assertEqual(after['attempt']['outcome'], 'refused')
        self.assertEqual(after['attempt']['receipt_snapshot'], receipt)
        self.assertEqual(after['outbox']['state'], 'observed')
        self.assertFalse(after['episode']['recovery_pending'])
        self.assertEqual(after['contacts'], [])
        self.assertEqual(after['progress'][-1][1]['data'], {'outcome': 'refused',
            'receipt_sha256': receipt['receipt_sha256'], 'provenance': 'lookup_result'})
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt, receipt)
        self.assertEqual(self._source_state(episode, card, attempt), after)
