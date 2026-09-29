

class GovernedHandoffCutCConcurrency(unittest.TestCase):
    """PR-117 Cut C, family 3: C-W10, C-W11, C-W17 — two workers, one campus.

    Every `beat` here runs on a session-level spine_app connection built with
    B's own `make_conninfo(db_util.DSN, options='-c role=spine_app')` (plan v2
    A8). Worker threads are this process's own and are joined under a bound;
    a thread still alive at the bound is a failure, never a skip.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _app(self, **hooks):
        conn = cutc_app(db_util.TENANT, **hooks)
        self.addCleanup(conn.close)
        return conn

    def _thread(self, results, name, conn, fake):
        from packages.spine.worker import beat

        def run():
            try:
                results[name] = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-' + name)
            except Exception as exc:  # the witness asserts on it; a thread must not swallow it
                results[name] = {'raised': f'{type(exc).__name__}: {exc}'}
        thread = threading.Thread(target=run, name='fictional-cutc-' + name)
        thread.start()
        return thread

    def _until(self, predicate, bound, what):
        deadline = time.monotonic() + bound
        while not predicate():
            if time.monotonic() > deadline:
                self.fail(f'bound reached: {what} within {bound} s')
            time.sleep(0.05)

    def _discovered(self, card):
        # B's typed store discovery as spine_app (a fixture, not the worker's
        # act): one queued, due episode for both workers to find.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                              (db_util.TENANT, card))
        self.assertEqual((gh.cutc_episode(self, card) or {}).get('phase'), 'queued')

    def test_C_W10_two_workers_discover_one_card_once(self):
        """C-W10 — R1 (plan v2 §3.2), spine_app.

        Failure modes: two workers discover the same card; the loser raises
        a unique violation, writes a second episode or a second `discovered`
        fact. The campus has no artifact, so the one episode is absorbing
        (artifact_missing) and no dispatch race confounds R1. The loser's
        connection pauses before its first `INSERT INTO spine.emergency_handoffs`;
        door 4659 A1: that pause holds A's PRE(t) SHARE locks, so it is
        released on a condition the test observes — the winner's episode
        row committed, polled here — never on the winner's whole beat (whose
        `_mark_beat` UPDATE of `spine.tenants` would wait on the loser's
        SHARE lock forever). Expected: one episode, one `discovered` fact,
        both organs' failures == [].
        σ: drop `ON CONFLICT … DO NOTHING` (the loser raises UniqueViolation)
        → asserts on FAILURES. First RED on B: "one episode" (0).
        """
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        release, paused = threading.Event(), threading.Event()

        def hold(text):
            if 'INSERT INTO spine.emergency_handoffs' in text and not release.is_set():
                paused.set()
                release.wait(60)
        loser, winner, results = self._app(before_statement=hold), self._app(), {}
        first = self._thread(results, 'loser', loser, fake)
        self._until(lambda: paused.is_set() or not first.is_alive(), 60, 'the loser paused or finished')
        second = self._thread(results, 'winner', winner, fake)
        deadline = time.monotonic() + 60
        while (first.is_alive() or second.is_alive()) and time.monotonic() < deadline:
            if not release.is_set() and gh.cutc_episodes(self):
                release.set()
            time.sleep(0.05)
        release.set()
        first.join(10)
        second.join(10)
        self.assertFalse(first.is_alive() or second.is_alive(), 'bound reached: a worker thread did not finish')
        self.assertEqual(gh.cutc_episodes(self), 1, results)
        self.assertEqual(gh.cutc_operations(self, card).count('discovered'), 1)
        self.assertEqual([gh.cutc_organ(results[n]).get('failures') for n in ('winner', 'loser')], [[], []], results)

    def test_C_W11_two_workers_dispatch_one_episode_once(self):
        """C-W11 — R2 (plan v2 §3.4: every choice is read under the locks it acts on), spine_app.

        Failure modes: two workers dispatch one due episode; a second claim,
        permit or receipt; a lost race reported as a failure, or absorbed
        into the drift count. The loser pauses before its first top-level
        BEGIN — after its pass-4 nomination, holding no lock (door 4659 A1) —
        until the winner's beat has returned; then it must re-read under
        ROWS(ep), see the winner's awaiting_human episode and skip. Door 4659
        A2's construction: the σ is "trust the nomination, skip the re-read
        under ROWS(ep)" — the loser then prepares or claims and meets
        `eh_entry_authority` (phase not queued), which §3.4 files as
        `held.drift`; so the witness asserts held == {drift: 0, cap: 0} as
        well as failures == [] → asserts on FAILURES and HELD.
        First RED on B: "one receipt" (0).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self._discovered(card)
        release, paused = threading.Event(), threading.Event()

        def hold():
            if not release.is_set():
                paused.set()
                release.wait(60)
        loser, winner, results = self._app(before_begin=hold), self._app(), {}
        first = self._thread(results, 'loser', loser, fake)
        self._until(lambda: paused.is_set() or not first.is_alive(), 60, 'the loser paused or finished')
        second = self._thread(results, 'winner', winner, fake)
        second.join(60)
        release.set()
        first.join(60)
        self.assertFalse(first.is_alive() or second.is_alive(), 'bound reached: a worker thread did not finish')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 1, results)
        self.assertEqual(calls, {'accepted': 1})
        for name in ('winner', 'loser'):
            organ = gh.cutc_organ(results[name])
            self.assertEqual((organ.get('failures'), organ.get('held')), ([], {'drift': 0, 'cap': 0}), (name, results))

    def test_C_W17_contention_before_entry_is_counted_and_keeps_the_queue(self):
        """C-W17 — R8 (plan v2 §3.7), spine_app.

        Failure modes: a 55P03 lock timeout before entry is raised as an
        organ error, retried in a loop, or leaves a half-written intent.
        Another connection holds `LOCK TABLE spine.emergency_handoff_heads IN
        ROW EXCLUSIVE MODE` across one beat, so B's PRE(t) SHARE lock times
        out at 250 ms: contention == 1, no organ error, zero calls, no
        attempt (B rolled back whole), the episode still queued. After the
        release, the next beat dispatches. 57014 has no honest construction
        (the same handler branch; plan v2 R8).
        σ: treat 55P03 as fatal (raise) → asserts on ERRORS.
        First RED on B: `contention == 1` (the organ is absent; reads None).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self._discovered(card)
        app = self._app()
        from packages.spine.worker import beat
        holder = psycopg.connect(db_util.DSN)  # not autocommit: the lock lasts until rollback
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        holder.execute('LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE')
        try:
            held = beat(app, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w17')
        finally:
            holder.rollback()
        self.assertEqual(gh.cutc_organ(held).get('contention'), 1, held)
        self.assertNotIn('emergency_handoff', held['errors'])
        self.assertEqual((gh.cutc_store(path, db_util.TENANT), gh.cutc_attempts(self, card)), (([], {}), []))
        self.assertEqual(gh.cutc_episode(self, card)['phase'], 'queued')
        free = beat(app, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w17')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 1, free)
