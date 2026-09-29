

class GovernedHandoffCutCConfirmation(unittest.TestCase):
    """PR-117 Cut C, family 9: C-W23 (a, b with d, c) — the human's
    confirmation racing dispatch (plan v2 §4 "Human confirmation", B2; R7).

    Confirmation is always the incumbent route (`POST /api/console/cards/
    {card}/handoff-confirmed` → `release.confirm_handoff`), whose staging row
    fires B's SQL mirror. C-W23(e) is not here: it has no σ of its own (door
    4659 A8) and rides in C-W2's waits, disclosed there. Owner DSN.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def test_C_W23a_a_confirmation_during_the_fence_waits_and_keeps_the_history(self):
        """C-W23(a) — R7, fence first: a schedule over B/incumbent code.

        Failure modes: a confirmation lands inside the fence's window and
        either erases the entry the fence is recording or lets a later
        contact start. During the real `accept` (a wrapper on this fake
        instance) a second, logged-in client posts the confirmation; its
        `UPDATE spine.cards` waits on the fence's card lock — seen in
        `pg_stat_activity` before the real call proceeds. Expected: the
        receipt is recorded, the confirmation then succeeds (200), the
        attempt keeps its `observed` history, the episode is
        `human_confirmed` with P false, and a later beat starts nothing.
        σ (performer code; its RED is owed once the performer exists, in a
        scratch worktree): commit the fence after `eh_validate_entry` and
        call `accept` outside it — the confirmation stops waiting → STATE.
        On B it is RED only because the performer is absent.
        Role: owner DSN. First RED on B: "receipts = 1" (0).
        """
        from fastapi.testclient import TestClient
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        confirmer = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(confirmer.close)
        login = confirmer.post('/api/console/session/login', json={'handle': 'dean-rivera', 'password': 'meridian-sandbox'})
        self.assertEqual(login.status_code, 200, login.text)
        watch = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watch.close)
        seen, real_accept = {}, fake.accept

        def confirm():
            seen['response'] = confirmer.post('/api/console/cards/' + card + '/handoff-confirmed', json=gh.CUTC_CONFIRM)

        def accept(request, *, entry):
            seen['thread'] = threading.Thread(target=confirm)
            seen['thread'].start()
            deadline = time.monotonic() + 10
            while not seen.get('waited') and time.monotonic() < deadline:
                seen['waited'] = watch.execute(
                    "SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE wait_event_type='Lock' AND query LIKE %s)",
                    ("%spine.cards SET overlay = 'handoff_confirmed'%",)).fetchone()[0]
                time.sleep(0.02)
            return real_accept(request, entry=entry)
        fake.accept = accept
        out = gh.cutc_beat(self, fake, 'fictional-cutc-w23a')
        if 'thread' in seen:
            seen['thread'].join(30)
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 1, out)
        self.assertEqual((seen.get('waited'), seen['thread'].is_alive(), seen['response'].status_code), (True, False, 200))
        self.assertEqual([(a['status'], a['outcome'], a['outbox']['state']) for a in gh.cutc_attempts(self, card)],
                         [('observed', 'accepted', 'observed')])
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['recovery_pending']), ('human_confirmed', False))
        again = gh.cutc_beat(self, fake, 'fictional-cutc-w23a')
        self.assertEqual((gh.cutc_store(path, db_util.TENANT)[1], len(gh.cutc_attempts(self, card))), ({'accepted': 1}, 1), again)

    def test_C_W23b_a_confirmation_between_intent_and_fence_reconciles_then_cancels(self):
        """C-W23(b) and (d) — R7, confirmation between B and C (B2).

        Failure modes: (b) a confirmation after B's claim and before the fence
        is overridden by the fence (it calls), or the claimed row is
        cancelled although it may have been entered; (d) the reconciliation
        obligation it leaves is never discharged. `cutc_barrier` posts the
        confirmation at C.1: B's SQL mirror makes the episode
        `human_confirmed` with P true and the `claimed` row `reconcile`; the
        fence refuses (C.2's re-read first; door 4659 A9) — zero calls. After
        the lease, D's lookup `not_seen` settles `cancelled`,
        recovery_completed{not_seen}, P false, failures == [].
        σ for (d): D skips `human_confirmed` episodes → asserts on STATE (P
        never closes). (b) is a schedule over B's mirror; its σ (remove the
        mirror's `claimed → reconcile` arm in 0127) needs the performer to
        reach this point, so its RED is owed, not measured here.
        Role: owner DSN. Real wait: one 10-s lease.
        First RED on B: "outbox `reconcile`" (no row).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        responses = []
        with cutc_barrier(lambda: responses.append(gh.cutc_post(self, '/cards/' + card + '/handoff-confirmed', gh.CUTC_CONFIRM))):
            first = gh.cutc_beat(self, fake, 'fictional-cutc-w23b')
        self.assertEqual([a['outbox']['state'] for a in gh.cutc_attempts(self, card)], ['reconcile'], first)
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['recovery_pending'], [r.status_code for r in responses]),
                         ('human_confirmed', True, [200]))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))
        gh.cutc_leases_expired(self)
        second = gh.cutc_beat(self, fake, 'fictional-cutc-w23b')
        self.assertEqual(([a['outbox']['state'] for a in gh.cutc_attempts(self, card)],
                          gh.cutc_episode(self, card)['recovery_pending'], gh.cutc_organ(second).get('failures')),
                         (['cancelled'], False, []), second)
        self.assertEqual([f['data'] for f in gh.cutc_facts(self, card) if f['operation'] == 'recovery_completed'],
                         [{'outcome': 'not_seen'}])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))

    def test_C_W23c_a_nested_confirmation_that_rolls_back_leaves_the_episode(self):
        """C-W23(c) — R7's third schedule: a witness of incumbent code, GREEN on B by construction.

        Failure mode: `confirm_handoff` called inside a caller's transaction
        commits on its own, so a confirmation the caller rolled back still
        releases the episode. The episode is B's typed store discovery (a
        fixture, not the worker's act); `confirm_handoff` runs inside an
        outer `conn.transaction()` that raises; inside, B's mirror has made
        the episode `human_confirmed`; afterwards the episode, its facts, the
        card's overlay and the staging rows are exactly as before.
        σ (incumbent `release.py`, measured in a scratch copy): make
        `confirm_handoff` commit on its own connection → asserts on STATE.
        Role: owner DSN. No performer involved; no RED on B (disclosed).
        """
        from packages.spine.triage.release import confirm_handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                              (db_util.TENANT, card))
        before = (gh.cutc_episode(self, card), gh.cutc_facts(self, card))

        class Undo(Exception):
            pass
        with self.assertRaises(Undo):
            with self.conn.transaction():
                confirm_handoff(self.conn, tenant_id=db_util.TENANT, card_id=card, actor_ref='dean-rivera',
                                reason='Fictional named human completed the handoff.')
                self.assertEqual(gh.cutc_episode(self, card)['phase'], 'human_confirmed')
                raise Undo
        self.assertEqual((gh.cutc_episode(self, card), gh.cutc_facts(self, card)), before)
        self.assertEqual(self.conn.execute(
            "SELECT overlay,(SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=c.tenant_id AND s.card_id=c.card_id "
            "AND s.literal='redirect.handoff_confirmed') FROM spine.cards c WHERE c.tenant_id=%s AND c.card_id=%s",
            (db_util.TENANT, card)).fetchone(), ('contact_attempted', 0))
