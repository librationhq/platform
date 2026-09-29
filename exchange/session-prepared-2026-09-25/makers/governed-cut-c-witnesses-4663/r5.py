

class GovernedHandoffCutCCap(unittest.TestCase):
    """PR-117 Cut C, family 8: C-W21 (a, b, c) and C-W22's explicit acceptance.

    The start cap (`eh_budget`: fewer than 10 permits reserved in the last
    70 s per campus). Owner DSN; the two workers of C-W21(c) connect with
    the worker's own `_connect`. The 70-s horizon of C-W22 is
    `acceptance_…`, outside default discovery (PR-97): it is a witness of B's
    `eh_budget`, and its real waits are better spent outside the shard.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _cards(self, n):
        cards = [gh.handoff_web(self)[1] for _ in range(n)]
        gh.handoff_fold(self)
        return cards

    def _permits(self):
        return self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE tenant_id=%s',
                                 (db_util.TENANT,)).fetchone()[0]

    def _started(self, cards):
        return [card for card in cards if gh.cutc_attempts(self, card)]

    def _unpermitted_claims(self):
        return self.conn.execute(
            "SELECT count(*) FROM spine.emergency_handoff_outbox o WHERE o.tenant_id=%s "
            "AND o.state IN ('claimed','observed','reconcile') AND NOT EXISTS(SELECT 1 FROM "
            'spine.emergency_handoff_permits p WHERE p.tenant_id=o.tenant_id AND p.attempt_id=o.attempt_id '
            'AND p.generation=o.lease_generation)', (db_util.TENANT,)).fetchone()[0]

    def test_C_W21a_the_eleventh_start_is_held_oldest_first(self):
        """C-W21(a) — R13 (plan v2 §3.4 holds); Contract §8 family 7 "oldest-first".

        Failure modes: an eleventh start inside the window (a claim or a
        permit past the cap), a refused start counted as a failure or
        refunded, or the wrong episode held. Eleven queued episodes in one
        beat: ten permits and ten receipts; the NEWEST is held — no attempt,
        no claim, no permit, still `queued` — and counted `held.cap`.
        σ: wrap claim+permit in a savepoint and commit what precedes the
        refused step on `eh_budget` (the attempt row survives) → asserts on
        STATE. Role: owner DSN. First RED on B: "10 receipts" (0).
        """
        gh.cutc_ratify(self)
        cards = self._cards(11)
        path, fake = gh.cutc_fake(self)
        out = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 10, out)
        self.assertEqual((calls, self._permits()), ({'accepted': 10}, 10))
        self.assertEqual((self._started(cards), gh.cutc_organ(out).get('held')), (cards[:10], {'drift': 0, 'cap': 1}))
        self.assertEqual(gh.cutc_episode(self, cards[-1])['phase'], 'queued')

    def test_C_W21b_nine_reserved_then_two_more_start_exactly_one(self):
        """C-W21(b) — R13, Contract §8 family 7's "9" of "9/10/11".

        Failure modes: the cap counted per beat rather than over the window,
        or off by one at its boundary. Nine starts in one beat; then two more
        episodes inside the same 70 s: exactly one starts (the tenth permit),
        the other is held with no attempt.
        σ: as C-W21(a) → asserts on STATE.
        Role: owner DSN. First RED on B: "9 receipts" after the first beat (0).
        """
        gh.cutc_ratify(self)
        self._cards(9)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 9, first)
        more = self._cards(2)
        second = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        self.assertEqual((len(gh.cutc_store(path, db_util.TENANT)[0]), self._permits()), (10, 10), second)
        self.assertEqual((len(self._started(more)), gh.cutc_organ(second).get('held')), (1, {'drift': 0, 'cap': 1}))

    def test_C_W21c_two_workers_race_for_the_tenth_start_and_one_wins(self):
        """C-W21(c) — R13, Contract §8 family 7's "concurrent workers" at the cap.

        Failure modes: two workers each read nine reservations and both
        start, or a claim commits without its permit. Nine starts, then two
        more episodes, then two workers (the worker's own `_connect`, one
        thread each, released together by a `threading.Barrier`) beat at
        once. `eh_budget` locks the tenant row, so exactly one more permit:
        ten in all, exactly one of the two episodes started, and no claimed,
        reconcile or observed row lacks the permit of its generation. The
        plan's "wrapper pause" is not used (door 4659 A1: any pause inside a
        performer transaction deadlocks against `_mark_beat`, and a pause
        before BEGIN would serialize the two and race nothing).
        σ: as C-W21(a) → asserts on STATE.
        Role: owner DSN. First RED on B: "9 receipts" after the first beat (0).
        """
        from packages.spine.worker import _connect, beat
        gh.cutc_ratify(self)
        self._cards(9)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 9, first)
        more = self._cards(2)
        start, results, threads = threading.Barrier(2), {}, []
        for name in ('left', 'right'):
            conn = _connect(db_util.DSN, db_util.TENANT)
            self.addCleanup(conn.close)

            def run(name=name, conn=conn):
                try:
                    start.wait(30)
                    results[name] = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-' + name)
                except Exception as exc:  # asserted below, never swallowed
                    results[name] = {'raised': f'{type(exc).__name__}: {exc}'}
            threads.append(threading.Thread(target=run, name='fictional-cutc-' + name))
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(60)
        self.assertFalse(any(t.is_alive() for t in threads), 'bound reached: a worker thread did not finish in 60 s')
        self.assertEqual((len(gh.cutc_store(path, db_util.TENANT)[0]), self._permits()), (10, 10), results)
        self.assertEqual((len(self._started(more)), self._unpermitted_claims()), (1, 0), results)

    def acceptance_C_W22_the_seventy_second_horizon_retains_a_cap_missed_deadline(self):
        """C-W22 — explicit acceptance (PR-97): R13 over real time; Contract §8
        family 6 "after first deadline" and family 7 "cap-induced missed
        deadline retained".

        A witness of B's code (`eh_budget`, the deadline guards) run through
        the worker. Failure modes: the horizon is 60 s where the contract
        promises 70; a held episode's missed first deadline is not recorded
        or paged; its eventual contact claims it met the deadline. Eleven
        episodes, ten start, the newest is held. In the window after every
        reservation is more than 60 s old but the earliest is less than 70 s
        old, a beat still holds it — and records its missed deadline and
        pages it (an on-call contact is configured); once the earliest
        reservation is 70 s old, it starts, and its governed contact fact
        says `first_deadline_met` false.
        σ (B code, in a scratch worktree, once the performer exists):
        `interval '70 seconds'` → `'60 seconds'` in `eh_budget` → asserts on
        STATE (the held episode starts inside the window).
        Role: owner DSN. Real wait: ~72 s.
        First assertion on B: "10 receipts" (0) — setup-shaped: on B the
        schedule needs the performer, so this RED is not the witness's own.
        """
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        gh.cutc_ratify(self)
        cards = self._cards(11)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 10, first)
        held = cards[-1]
        span = self.conn.execute("SELECT extract(epoch FROM max(reserved_at)-min(reserved_at)) FROM "
                                 'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
        self.assertLess(float(span), 8.0, 'the ten reservations must fall within 8 s for the 60-70 s window to exist')
        window = ("SELECT clock_timestamp()>=max(reserved_at)+interval '61 seconds' FROM "
                  'spine.emergency_handoff_permits WHERE tenant_id=%s')
        gh.cutc_until(self, window, (db_util.TENANT,), 90, 'every reservation older than 61 s')
        probe = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        inside = self.conn.execute("SELECT clock_timestamp()<min(reserved_at)+interval '70 seconds' FROM "
                                   'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
        self.assertIs(inside, True, 'the probe beat left the 60-70 s window; the witness measured nothing')
        episode = gh.cutc_episode(self, held)
        self.assertEqual((gh.cutc_attempts(self, held), episode['phase']), ([], 'queued'), probe)
        self.assertIsNotNone(episode['first_deadline_missed_at'])
        self.assertIn(episode['episode_id'], [p['subject_id'] for p in gh.cutc_pages(self)])
        gh.cutc_until(self, "SELECT clock_timestamp()>=min(reserved_at)+interval '70 seconds' FROM "
                      'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,), 30,
                      'the earliest reservation 70 s old')
        late = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        governed = gh.cutc_governed(self, held)
        self.assertEqual([g['first_deadline_met'] for g in governed], [False], late)
