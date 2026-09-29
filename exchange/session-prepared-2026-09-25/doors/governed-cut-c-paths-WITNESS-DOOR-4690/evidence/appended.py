

# ═════════════════════════════════════════════════════════════════════════
# PR-125 (3) — THE PERFORMER'S DRIVEN PATHS, WITNESSED (maker 4686,
# 2026-09-30): door 4678's A4. Appended after every line above; every
# earlier class, fixture and apparatus is byte-identical.
#
# Door 4678 drove these five paths by hand on 419912b4 (its drives D5, D1,
# D9, D4, D2) and found each to behave; none had a committed witness. So
# each witness below is GREEN on the cured tip (276fde73) BY CONSTRUCTION,
# and what shows it can catch a defect is its σ: a one-hunk sabotage of
# product code, named in its docstring, that reddens the assertion named
# there. The incumbent `worker.beat` only; no skip; no clock override,
# backdating or trigger disablement; every wait polls the DATABASE clock
# under a bound whose breach is a failure that says so. Counts are asserted
# only as `sweep`'s docstring defines them (PR-125 R7), each citing its
# line. Fictional campuses, contacts and 555-01xx only.
# ═════════════════════════════════════════════════════════════════════════
import dataclasses
from datetime import datetime, timedelta
from uuid import UUID


class CutCLiveAckLoss(psycopg.Connection):
    """Apparatus (Decision A5's committed half on a live connection): the
    COMMIT of the first transaction whose statements satisfy
    `cutc_lose(seen)` IS sent and its result read — the server committed —
    then a no-sqlstate `OperationalError` is raised while the connection
    stays OPEN and IDLE. The opposite of `CutCUnsentCommit`, which never
    sends it, and of `CutCWatch`'s 'lose_ack', which closes the socket.
    Rides psycopg's private `_exec_command` exactly as `CutCWatch` does."""
    cutc_before_statement = cutc_lose = None
    fired = False

    def _exec_command(self, command, result_format=psycopg.pq.Format.TEXT):
        raw = command if isinstance(command, bytes) else b''
        if raw.startswith(b'BEGIN'):
            self.cutc_seen = []
        elif raw == b'COMMIT' and not self.fired and self.cutc_lose(self.cutc_seen):
            self.fired = True
            yield from super()._exec_command(command, result_format)
            raise psycopg.OperationalError('fictional acknowledgment loss after a sent COMMIT; the connection stays open')
        return (yield from super()._exec_command(command, result_format))


class GovernedHandoffCutCDrivenPaths(unittest.TestCase):
    """PR-125 (3), door 4678 A4: the performer's paths its drive found to
    behave and no witness held — S1 through the beat (P-W1); TC U1's
    `callback_error` before any receipt (P-W2) and after the fake committed,
    closed by lookup in one commit (P-W3); Decision A5's committed live case
    (P-W4); the fence's capability refusal (P-W5). No-attempt restoration,
    the sixth path A4 names, is the cure's E-W6b. Owner DSN; one fresh
    fictional campus per method (the isolated store fixture)."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _world = GovernedHandoffCutCPerformerCure._world

    def _attempts(self, card):
        """(index, status, outcome, cause, provenance, outbox state, lease generation, permits) per attempt."""
        return [(a['contact_index'], a['status'], a['outcome'], a['uncertainty_cause'], a['result_provenance'],
                 a['outbox']['state'], a['outbox']['lease_generation'], len(a['permits']))
                for a in gh.cutc_attempts(self, card)]

    def _progress(self, card):
        """(operation, created_at) per staged progress fact; `created_at` is the
        staging transaction's `now()` (0096), so one value is one transaction."""
        return self.conn.execute(
            "SELECT payload->>'operation',created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s"
            " AND literal='redirect.handoff_progress' ORDER BY staging_seq", (db_util.TENANT, card)).fetchall()

    def test_P_W1_an_earlier_callback_stage_corrects_a_discovery_only_origin_once_through_the_beat(self):
        """P-W1 — TC S1, the once-only origin correction, through the beat
        (door 4678's drive D5; pass 2b, `_record`).

        Failure mode: an episode discovered before its compatible callback
        stage was visible keeps its `discovery_only` fallback — no due time,
        so no first deadline ever — or is corrected more than once.
        Construction: B's Origin test (GovernedHandoffCutBOrigin). A head is
        ratified and folded and a member's web report posted; inside a
        producer transaction stamped `early`, B's typed discovery commits
        (no stage visible yet: discovery_only, first_due_at null) and the
        incumbent deflection writer stages the callback on the producer,
        which then commits. Pass 1 cannot build this state (the overlay and
        the stage commit together), hence the fixture act. Two beats, no seam.
        Surface: the organ's `origin_corrected` (R7: "S1 origin corrections
        written") and `failures`; the episode's origin columns; the staged
        progress operations.
        σ: `_record`'s S1 test `earlier < origin` → `earlier > origin` (the
        correction is never written) → RED at "origin_corrected 1".
        As driven on 419912b4; PR-125's R2 moved the pass-5 write that marks
        this manual episode unconfigured_contact, which nothing here reads."""
        gh.handoff_ratify(self)
        gh.handoff_fold(self)
        r = self.client.post('/api/reports', json={'content_text': 'There is a fire near the fictional library'})
        self.assertEqual(r.status_code, 200, r.text)
        report, card = r.json()['report_id'], r.json()['card_id']
        with psycopg.connect(db_util.DSN, autocommit=True) as producer:
            producer.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
            with producer.transaction():
                early = producer.execute('SELECT transaction_timestamp()').fetchone()[0]
                self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                                  (db_util.TENANT, card))

                @contextmanager
                def borrowed():
                    yield producer
                with patch.object(self.api, '_conn', borrowed):
                    self.assertTrue(self.api.deflection_rendered(UUID(report)).sealed)
        before = gh.cutc_episode(self, card)
        self.assertEqual((before['origin_basis'], before['first_due_at']), ('discovery_only', None))
        out = gh.cutc_beat(self, None, 'fictional-paths-w1')
        organ, after = gh.cutc_organ(out), gh.cutc_episode(self, card)
        self.assertEqual(organ.get('origin_corrected'), 1, (out['errors'], organ))
        self.assertEqual((after['origin_basis'], datetime.fromisoformat(after['origin_at']),
                          datetime.fromisoformat(after['first_due_at'])),
                         ('callback_stage', early, early + timedelta(seconds=60)))
        self.assertEqual(gh.cutc_operations(self, card).count('origin_corrected'), 1)
        again = gh.cutc_organ(gh.cutc_beat(self, None, 'fictional-paths-w1'))
        self.assertEqual((again.get('origin_corrected'), again.get('failures')), (0, []))
        self.assertEqual(gh.cutc_operations(self, card).count('origin_corrected'), 1)

    def test_P_W2_an_exception_out_of_accept_before_any_receipt_is_reconciled_and_accepted_once(self):
        """P-W2 — TC U1, "callback throws": an exception escapes `fake.accept`
        itself before the fake wrote anything (door 4678's drive D1).

        Failure mode: the escaped exception is read as a certain rollback —
        the claim stays `claimed` with no execution-uncertainty mark, so
        nothing records that an entry was possible — or it escapes the organ,
        or generation 1 is accepted again. Construction: a ready episode; the
        fake's `accept` raises RuntimeError for the first beat only (patched
        on its class, counted); after the real 10-s lease, one beat with the
        real fake, whose D looks up not_seen and whose B re-claims at
        generation 2.
        Surface: the organ's `failures` (R7: "and one per `callback_error`")
        and the beat's `errors`; the attempt, its outbox row and permits; the
        episode's recovery_pending; the fake's receipts and calls.
        σ: `_enter`'s `_CallbackError` handler without its
        `_uncertain(conn, t, attempt, "callback_error")` → RED at the attempt
        assertion (claimed, no cause)."""
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        calls = []

        def raising(fake_self, request, *, entry):
            calls.append(entry)
            raise RuntimeError('fictional fault inside the callback')
        with patch.object(GovernedHandoffFake, 'accept', raising):
            out = gh.cutc_beat(self, fake, 'fictional-paths-w2')
        episode = gh.cutc_episode(self, card)
        self.assertEqual(len(calls), 1, out)
        self.assertEqual(gh.cutc_organ(out).get('failures'),
                         [{'episode_id': episode['episode_id'], 'error': 'RuntimeError'}], out['errors'])
        self.assertNotIn('emergency_handoff', out['errors'])
        self.assertEqual(self._attempts(card), [(0, 'prepared', None, 'callback_error', None, 'reconcile', 1, 1)])
        self.assertIs(episode['recovery_pending'], True)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))
        gh.cutc_leases_expired(self)
        later = gh.cutc_beat(self, fake, 'fictional-paths-w2')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((len(receipts), store_calls, len(calls)), (1, {'accepted': 1}, 1), later)
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)

    def test_P_W3_an_exception_after_the_fake_committed_is_closed_by_lookup_in_one_commit(self):
        """P-W3 — TC U1's `callback_error` AFTER the fake committed its
        receipt, then recovery closed by the known outcome in one commit
        (door 4678's drive D9). `_recover`'s comment names the close S5a; by
        TC's rows the pair it writes is S3's — the first known outcome, then
        recovery_completed, in one transaction.

        Failure mode: the known accepted outcome is found but the recovery it
        closes stays open (recovery_pending true, the episode out of pass 4
        for good), or it is closed in a separate commit, or it is found by a
        replayed accept instead of a lookup. Construction: a ready episode;
        the fake's real `accept` runs, then the callback raises (first beat
        only); after the real lease, one beat with the real fake.
        Surface: the attempt; the episode's recovery_pending; the staged
        progress operations and their transaction timestamps; the fake's
        calls; the organ's `failures`.
        σ: `_recover`'s S5a branch without its `UPDATE … SET
        recovery_pending=false` → RED at the first assertion after the lease
        (whatever the guard makes of it, the attempt is not observed
        accepted with P closed)."""
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        real = GovernedHandoffFake.accept

        def accept_then_raise(fake_self, request, *, entry):
            real(fake_self, request, entry=entry)
            raise RuntimeError('fictional fault after the fake committed')
        with patch.object(GovernedHandoffFake, 'accept', accept_then_raise):
            out = gh.cutc_beat(self, fake, 'fictional-paths-w3')
        self.assertEqual(self._attempts(card), [(0, 'prepared', None, 'callback_error', None, 'reconcile', 1, 1)], out)
        self.assertIs(gh.cutc_episode(self, card)['recovery_pending'], True)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        staged = len(self._progress(card))
        gh.cutc_leases_expired(self)
        later = gh.cutc_beat(self, fake, 'fictional-paths-w3')
        self.assertEqual((self._attempts(card), gh.cutc_episode(self, card)['recovery_pending']),
                         ([(0, 'observed', 'accepted', 'callback_error', 'lookup_result', 'observed', 1, 1)], False),
                         later)
        closing_facts = self._progress(card)[staged:]
        self.assertEqual([op for op, _ in closing_facts], ['outcome_observed', 'recovery_completed'])
        self.assertEqual(len({at for _, at in closing_facts}), 1, closing_facts)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        self.assertEqual(gh.cutc_organ(later).get('failures'), [])

    def test_P_W4_a_lost_fence_acknowledgment_after_commit_on_a_live_connection_calls_nothing_more(self):
        """P-W4 — Decision A5 (PR-119; TC U1, "outcome commit acknowledgment
        is uncertain"), its committed half on a LIVE connection (door 4678's
        drive D4).

        Failure mode: the fence committed its accepted outcome and only the
        acknowledgment was lost, the connection still open; a performer that
        reads that as a rollback marks a known outcome uncertain, reports a
        failure, leaves by the world path, or calls again. Construction:
        `CutCLiveAckLoss` sends the COMMIT of the transaction that ran
        `eh_validate_entry`, reads its result, then raises. The connection is
        IDLE, so R6's `_unless_idle` leaves it open and the A5 probe runs;
        its refusal `eh_attempt_immutable` proves the fence committed. Then a
        second beat on the same connection.
        Surface: the handoff logger; what left the beat; the connection; the
        attempt; the organ's `failures`; the fake's instance calls and store.
        σ: the probe's test `!= "eh_attempt_immutable"` → `==` (the proof of
        commit re-raised as an error) → RED at the log assertion (no WARNING).
        σ′ (R6's hunk over-reaching): `_unless_idle` closes any open
        connection → RED at "a dict left the beat"."""
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        conn = CutCLiveAckLoss.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.cursor_factory = CutCCursor
        conn.cutc_seen, conn.cutc_lose = [], lambda seen: any('eh_validate_entry' in s for s in seen)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        with self.assertLogs('packages.spine.triage.handoff', level='WARNING') as logs:
            left, _ = self._world(conn, fake, 'fictional-paths-w4')
            self.assertIsInstance(left, dict, (conn.fired, conn.closed, left))
        attempts = gh.cutc_attempts(self, card)
        self.assertEqual(logs.output, ['WARNING:packages.spine.triage.handoff:emergency_handoff: outcome ACK '
                                       'uncertain; attempt ' + attempts[0]['attempt_id'] + ' already observed'])
        self.assertEqual((conn.fired, conn.closed), (True, False))
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((len(receipts), store_calls, counts['accept']), (1, {'accepted': 1}, 1))
        self.assertEqual([(a['status'], a['outcome'], a['uncertainty_cause'], a['result_provenance'])
                          for a in attempts], [('observed', 'accepted', None, 'accept_result')])
        self.assertEqual(gh.cutc_organ(left).get('failures'), [])
        again, _ = self._world(conn, fake, 'fictional-paths-w4')
        self.assertEqual((counts, gh.cutc_store(path, db_util.TENANT)[1]),
                         ({'lookup': 1, 'accept': 1}, {'accepted': 1}), again)

    def test_P_W5_the_fence_capability_check_refuses_before_any_lookup(self):
        """P-W5 — the fence's capability check (Contract §5 step C: re-read
        every guard before the same-id lookup; `_enter`, C.2), door 4678's
        drive D2.

        Failure mode: a prepared request that the authority C.1 loaded no
        longer binds is looked up and accepted anyway. Unreachable in
        production by the door's reading (the request snapshot is
        guard-derived from the same immutable artifact), so the construction
        is test-side, as `cutc_barrier`'s: `handoff.load_authority` patched to
        return the real authority with a different contact. One beat with the
        fake; then, after the real lease and with the real `load_authority`,
        one more (D looks up not_seen; B re-claims at generation 2).
        Surface: the fake's instance calls; the organ's `failures` (R7: "one
        per row move that raised any other refusal"); the attempt's outbox row
        and permits; the fake's receipts and calls.
        σ: the check's `_fail("store_refused", …)` → `pass` → RED at "zero
        lookups, zero accepts"."""
        from packages.spine.triage import handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        real = handoff.load_authority

        def skewed(*args, **kwargs):
            return dataclasses.replace(real(*args, **kwargs), contacts=(('fictional-other-desk', '555-0199'),))
        with patch.object(handoff, 'load_authority', skewed):
            out = gh.cutc_beat(self, fake, 'fictional-paths-w5')
        episode = gh.cutc_episode(self, card)
        self.assertEqual(counts, {'lookup': 0, 'accept': 0}, out)
        self.assertEqual(gh.cutc_organ(out).get('failures'),
                         [{'episode_id': episode['episode_id'], 'error': 'HandoffRefused'}], out['errors'])
        self.assertEqual(self._attempts(card), [(0, 'prepared', None, None, None, 'claimed', 1, 1)])
        gh.cutc_leases_expired(self)
        later = gh.cutc_beat(self, fake, 'fictional-paths-w5')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((len(receipts), store_calls), (1, {'accepted': 1}), later)
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)
