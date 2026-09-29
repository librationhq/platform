

class GovernedHandoffCutCSqliteBoundary(unittest.TestCase):
    """PR-117 Cut C, family 7: C-W19, C-W20 — the fake's own store failing.

    The store is made busy by a test SQLite connection holding
    `BEGIN IMMEDIATE` (the fake's `busy_timeout` is 100 ms), or missing by
    renaming its file away and back; nothing edits the store's rows. Owner
    DSN. Beats after an uncertain accept repeat under a bound of four, since
    settlement, restoration and reclaim may take more than one beat.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _busy_beat(self, path, fake, claimant):
        """One beat while the store is write-locked: the fence's lookup reads
        (WAL), its accept cannot begin, and the fake reports `unavailable`."""
        holder = sqlite3.connect(path, isolation_level=None, timeout=0.1)
        try:
            holder.execute('BEGIN IMMEDIATE')
            return gh.cutc_beat(self, fake, claimant)
        finally:
            holder.close()

    def _beat_until_receipt(self, path, fake, claimant, bound=4):
        outs = []
        for _ in range(bound):
            outs.append(gh.cutc_beat(self, fake, claimant))
            if gh.cutc_store(path, db_util.TENANT)[0]:
                return outs
        self.fail(f'bound reached: no receipt after {bound} beats: {outs}')

    def _pending(self, card):
        episode = gh.cutc_episode(self, card)
        return episode['recovery_pending'] if episode else None

    def test_C_W19_a_busy_store_during_accept_is_reconciled_then_restored(self):
        """C-W19 — R11 / U4 (plan v2 §4).

        Failure modes: an `unavailable` accept (the store was busy) treated
        as "not entered" and re-claimed without a lookup; or the episode left
        stuck after the store recovers. During beat 1 a test connection holds
        the store's write lock: accept-result `unavailable`, the outbox
        `reconcile`, P, `manual_required/backend_unavailable`, zero receipts.
        After release and the lease: lookup `not_seen` → settle `pending` →
        `seam_restored` → `lease_reclaimed` → one receipt entered at
        lease_generation 2.
        σ: treat an `unavailable` accept as not-entered and re-claim without
        lookup → asserts on STATE. Role: owner DSN. Real wait: one 10-s lease.
        First RED on B: "outbox `reconcile`" (no row).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        busy = self._busy_beat(path, fake, 'fictional-cutc-w19')
        attempts = gh.cutc_attempts(self, card)
        self.assertEqual([a['outbox']['state'] for a in attempts], ['reconcile'], busy)
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True))
        self.assertEqual((attempts[0]['actual_result_kind'], attempts[0]['result_provenance'],
                          gh.cutc_store(path, db_util.TENANT)), ('unavailable', 'accept_result', ([], {})))
        gh.cutc_leases_expired(self)
        self._beat_until_receipt(path, fake, 'fictional-cutc-w19')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(([r['entry']['lease_generation'] for r in receipts], calls), ([2], {'accepted': 1}))
        operations = gh.cutc_operations(self, card)
        for operation in ('recovery_completed', 'seam_restored', 'lease_reclaimed'):
            self.assertIn(operation, operations)
        self.assertFalse(self._pending(card))

    def test_C_W20_a_missing_or_foreign_store_never_invents_not_seen(self):
        """C-W20 — R12 (GD §1: "a different empty store must not turn an old
        uncertain attempt into not_seen"); R14 folded (plan v2 A13: no σ of its own).

        Failure modes: with the pinned store missing, or a fake of another
        `store_uuid` in the seam, a lookup's `unavailable` (or no lookup at
        all) is read as `not_seen`, which would settle a possibly-entered
        attempt and let the ladder move. Beat 1 makes the attempt uncertain
        (a busy store: `reconcile`, P). Then the store file is renamed away:
        over three beats no `not_seen` is ever appended, P stays true, the
        file is never re-created (the fake opens `mode=rw`), `contact_index`
        stays 0 and no attempt exists at index 1 (R14, carried here). A fake
        of another `store_uuid` appends nothing for the pinned attempt. The
        file restored, recovery completes: one receipt.
        σ: map a lookup `unavailable` to `not_seen` → asserts on STATE.
        Role: owner DSN. Real wait: one 10-s lease.
        First RED on B: "P true" (no episode).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        busy = self._busy_beat(path, fake, 'fictional-cutc-w20')
        self.assertIs(self._pending(card), True, busy)
        moved = path.with_name('fictional-moved-away.sqlite3')
        os.rename(path, moved)
        gh.cutc_leases_expired(self)
        for _ in range(3):
            out = gh.cutc_beat(self, fake, 'fictional-cutc-w20')
            attempts = gh.cutc_attempts(self, card)
            self.assertEqual(([o['kind'] for o in attempts[0]['lookup_observations'] if o['kind'] == 'not_seen'],
                              self._pending(card), path.exists()), ([], True, False), out)
            self.assertEqual((gh.cutc_episode(self, card)['contact_index'], [a['contact_index'] for a in attempts]), (0, [0]))
        observed = len(attempts[0]['lookup_observations'])
        _, foreign = gh.cutc_fake(self)
        gh.cutc_beat(self, foreign, 'fictional-cutc-w20')
        self.assertEqual((len(gh.cutc_attempts(self, card)[0]['lookup_observations']), self._pending(card)), (observed, True))
        os.rename(moved, path)
        self._beat_until_receipt(path, fake, 'fictional-cutc-w20')
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        self.assertFalse(self._pending(card))
