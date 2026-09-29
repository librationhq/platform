

class GovernedHandoffCutCOrganBoundaries(unittest.TestCase):
    """PR-117 Cut C, family 4: C-W13, C-W28, C-W30 — what the organ accepts.

    The connection it is handed, the adapter it recognises, and the `now` it
    is given. Owner DSN, as C-W1, except where a witness builds the very
    connection it tests. Fresh fictional campus per method.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def test_C_W13_the_performer_refuses_a_connection_outside_its_contract(self):
        """C-W13 — R18 (plan v2 §2), with door 4659's v1 A5 and A6.

        Failure modes: the performer runs on a connection whose transactions
        are not its own top-level READ COMMITTED ones — (i) the caller's
        transaction open (INTRANS), (ii) autocommit off, (iii) a session
        default isolation of REPEATABLE READ or SERIALIZABLE, (iv) psycopg's
        per-connection `isolation_level` REPEATABLE READ or SERIALIZABLE on
        an autocommit connection (`SHOW` reports only the session default,
        A5). A card is ready and the artifact sealed, so a performer that
        ran would write. Each case: `errors['emergency_handoff']` is exactly
        `organ()`'s "HandoffRefused: <message>" (A6: the class name and
        message, not the code), no episode visible to an independent
        connection, zero `lookup` and zero `accept` (counted on the real
        fake instance), and in (i) the caller's transaction still INTRANS.
        σ: remove the performer's `_connection` call (i–iii), or its
        `isolation_level` check (iv) → asserts on ERRORS.
        First RED on B: `errors.get('emergency_handoff')` is None (case i).
        """
        from packages.spine.worker import beat
        cutc_ratify(self)
        cutc_card(self)
        path, fake = cutc_fake(self)
        counts = cutc_counting(fake)
        idle = 'HandoffRefused: This act requires an idle autocommit connection.'
        committed = 'HandoffRefused: This act requires READ COMMITTED.'
        cases = [('intrans', idle), ('autocommit_off', idle),
                 ('session_repeatable_read', committed), ('session_serializable', committed),
                 ('psycopg_repeatable_read', committed), ('psycopg_serializable', committed)]
        for name, expected in cases:
            with self.subTest(case=name), psycopg.connect(db_util.DSN, autocommit=name != 'autocommit_off') as conn:
                conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
                if name == 'autocommit_off':
                    conn.commit()
                level = 'repeatable read' if 'repeatable' in name else 'serializable'
                if name.startswith('session_'):
                    conn.execute("SET default_transaction_isolation TO '" + level + "'")
                if name.startswith('psycopg_'):
                    conn.isolation_level = (psycopg.IsolationLevel.REPEATABLE_READ if 'repeatable' in name
                                            else psycopg.IsolationLevel.SERIALIZABLE)
                status = None
                if name == 'intrans':
                    with conn.transaction():
                        out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w13')
                        status = conn.info.transaction_status
                else:
                    out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w13')
                self.assertEqual(out['errors'].get('emergency_handoff'), expected, out)
                if name == 'intrans':
                    self.assertEqual(status, psycopg.pq.TransactionStatus.INTRANS)
                self.assertEqual((cutc_episodes(self), counts), (0, {'lookup': 0, 'accept': 0}))

    def test_C_W28_only_the_concrete_fake_is_recognised_in_the_seam(self):
        """C-W28 — seam recognition (plan v2 §1; Contract §5 "recognized by
        concrete type, not a caller-controlled wire string").

        Failure modes: the fake reaches the ordinary SMS organ (B's own
        behaviour: `_dispatch` runs with it); a subclass of the fake, or any
        object carrying wire='governed_handoff_fake', is taken for the
        governed fake. The concrete fake: `dispatch` reports its incumbent
        `unconfigured` sentence and the governed path makes one receipt. A
        subclass (fresh campus) and a look-alike (fresh campus): the
        ordinary organ runs (its report has `armed`), no attempt and no
        governed receipt. The plan's "an approved ordinary notice is not
        sent" is carried by `dispatch` never running with the fake; no
        notice is composed here (disclosed).
        σ: `isinstance` for `type is`, or recognition by `.wire` → asserts on
        STATE. Role: owner DSN.
        First RED on B: "`dispatch` = unconfigured" (B passes the fake to `_dispatch`).
        """
        from packages.spine.triage.handoff_fake import GovernedHandoffFake

        class FictionalSubclass(GovernedHandoffFake):
            pass

        class FictionalLookAlike:
            wire = 'governed_handoff_fake'

            def send(self, *, endpoint, body, client_ref):
                raise AssertionError('no ordinary notice exists on this fictional campus')
        cutc_ratify(self)
        cutc_card(self)
        path, fake = cutc_fake(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w28')
        self.assertEqual(out.get('dispatch'), {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}, out)
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1)
        for label, seam in (('subclass', lambda p, f: FictionalSubclass(p, store_uuid=f.store_uuid)),
                            ('look-alike', lambda p, f: FictionalLookAlike())):
            campus = self._second_tenant()
            with cutc_on(self, campus), self.subTest(seam=label):
                cutc_ratify(self)
                _, card = cutc_card(self)
                other_path, other = cutc_fake(self)
                out = cutc_beat(self, seam(other_path, other), 'fictional-cutc-w28')
                self.assertIn('armed', out.get('dispatch', {}), out)
                self.assertEqual((cutc_attempts(self, card), cutc_store(other_path, campus)), ([], ([], {})))

    def test_C_W30_an_injected_now_has_no_authority_over_due_times(self):
        """C-W30 — Contract §8 family 6, "worker injected now has no authority".

        Failure modes: the performer compares due times with the beat's
        injected `now` instead of `clock_timestamp()` (Contract §6), so a
        past `now` holds due work and a future one fires deadlines, advances
        or exhausts early. A beat with `now` in 2000 over a due queued
        episode dispatches it by the database clock; a later beat with `now`
        in 2100 dispatches a second card and leaves the first (awaiting_human,
        its next contact 60 s away by the DB clock) untouched: no
        deadline_missed, no ladder_exhausted, failures == [].
        σ: use `now` for the due comparison → asserts on STATE (and FAILURES:
        the guards refuse a now-driven transition). Role: owner DSN.
        First RED on B: "one receipt" (0).
        """
        cutc_ratify(self)
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        past = cutc_beat(self, fake, 'fictional-cutc-w30', now=datetime(2000, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1, past)
        self.assertEqual(cutc_organ(past).get('failures'), [])
        _, later = cutc_card(self)
        future = cutc_beat(self, fake, 'fictional-cutc-w30', now=datetime(2100, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((len(cutc_store(path, db_util.TENANT)[0]), cutc_organ(future).get('failures')), (2, []), future)
        for each in (card, later):
            episode = cutc_episode(self, each)
            self.assertEqual((episode['phase'], episode['manual_reason'], episode['first_deadline_missed_at']),
                             ('awaiting_human', None, None))
