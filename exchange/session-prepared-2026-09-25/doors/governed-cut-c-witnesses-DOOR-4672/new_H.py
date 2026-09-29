

# ═════════════════════════════════════════════════════════════════════════
# PR-117 CUT C — THE PERFORMER'S WITNESSES, WRITTEN BEFORE THE PERFORMER
# (maker 4663, 2026-09-29; plan v2 §8.2 with door 4659's re-check A1, A2,
# A8, A10). Appended after every line above; nothing above changed, and
# C-W1 (GovernedHandoffCutBWalking) is byte-identical.
#
# RED DISCIPLINE (PR-82; plan v2 §8.2 "Common rules"). Every witness drives
# the INCUMBENT `packages.spine.worker.beat(conn, tenant_id=, adapter=,
# claimant=)` and B-present names only — never `handoff.sweep` or any other
# future name — so on integrated B its RED is a named assertion about
# governed work that did not happen, never an import, attribute, type or
# fixture error. The organ's value is read through `cutc_organ`, so its
# absence on B is an assertion too, never a KeyError. No skip of any kind;
# no clock override, backdating or trigger disablement: every wait polls
# the DATABASE clock under a bound whose breach is a `fail` that says so.
# Fictional campuses, contacts and 555-01xx endpoints only.
# ═════════════════════════════════════════════════════════════════════════
CUTC_DESK = {'contact_ref': 'fictional-safety-desk', 'endpoint': '555-0142'}
CUTC_SECOND = {'contact_ref': 'fictional-second-desk', 'endpoint': '555-0143'}
CUTC_CONFIRM = {'reason': 'Fictional named human completed the handoff.'}


def cutc_organ(out):
    """The performer's organ value; on B it is absent, and reads as {}."""
    value = out.get('emergency_handoff') if isinstance(out, dict) else None
    return value if isinstance(value, dict) else {}


@contextmanager
def cutc_on(case, tenant):
    """Act as another fictional campus: db_util's id, the API's env (read per
    request) and this connection's GUC. A session binds its campus at login,
    so every route helper below logs in first."""
    home = db_util.TENANT
    with patch.object(db_util, 'TENANT', tenant), patch.dict(os.environ, SPINE_TENANT_ID=tenant):
        case.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        try:
            yield tenant
        finally:
            case.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (home,))


def cutc_ratify(case, *, contacts=(CUTC_DESK,), mode='fake_auto', fold=True):
    """A human ratification through the real route (replacing the head when
    one exists), then the real fold that seals its proof."""
    handoff_login(case)
    body = {**handoff_body(case), 'contacts': [dict(c) for c in contacts], 'mode': mode}
    response = case.client.post('/api/console/emergency-handoff/artifacts', json=body)
    case.assertEqual(response.status_code, 201, response.text)
    if fold:
        handoff_fold(case)
    return response.json()


def cutc_post(case, path, body):
    handoff_login(case)
    return case.client.post('/api/console' + path, json=body)


def cutc_revoke(case, artifact_id):
    response = cutc_post(case, '/emergency-handoff/artifacts/' + artifact_id + '/revoke',
                         {'request_id': str(uuid4()), 'reason': 'Fictional standing authority withdrawn.'})
    case.assertEqual(response.status_code, 200, response.text)


def cutc_card(case):
    """A member's web report rendered as a deflection, then folded: a card the
    performer may discover (`contact_attempted`, eligible once folded)."""
    report, card = handoff_web(case)
    handoff_fold(case)
    return report, card


def cutc_fake(case, *, refused=()):
    from packages.spine.triage.handoff_fake import initialize_fake_store, GovernedHandoffFake
    tmp = tempfile.TemporaryDirectory(prefix='fictional-handoff-')
    case.addCleanup(tmp.cleanup)
    store = str(uuid4())
    path = initialize_fake_store(Path(tmp.name).resolve(), store_uuid=store,
                                 refused_contact_refs=tuple(refused))
    return path, GovernedHandoffFake(path, store_uuid=store)


def cutc_store(path, tenant):
    """(receipts, {observation: count}) for one campus. `mode=rw` never
    creates a missing store, which C-W20 relies on."""
    with closing(sqlite3.connect(Path(path).as_uri() + '?mode=rw', uri=True)) as store:
        receipts = [json.loads(r[0]) for r in store.execute(
            'SELECT receipt FROM receipts WHERE tenant_id=? ORDER BY attempt_id', (tenant,))]
        calls = dict(store.execute('SELECT observation,count(*) FROM calls WHERE tenant_id=? '
                                   'GROUP BY observation', (tenant,)).fetchall())
    return receipts, calls


def cutc_episode(case, card):
    row = case.conn.execute('SELECT to_jsonb(h) FROM spine.emergency_handoffs h '
                            'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()
    return row[0] if row else None


def cutc_episodes(case):
    return case.conn.execute('SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s',
                             (db_util.TENANT,)).fetchone()[0]


def cutc_attempts(case, card):
    """The card's attempts by contact index, each with its outbox row and permits."""
    return [r[0] for r in case.conn.execute(
        "SELECT to_jsonb(a)||jsonb_build_object('outbox',to_jsonb(o),'permits',"
        "(SELECT coalesce(jsonb_agg(to_jsonb(p) ORDER BY p.generation),'[]'::jsonb) "
        "FROM spine.emergency_handoff_permits p WHERE p.tenant_id=a.tenant_id AND p.attempt_id=a.attempt_id)) "
        'FROM spine.emergency_handoff_attempts a JOIN spine.emergency_handoff_outbox o USING(tenant_id,attempt_id) '
        'JOIN spine.emergency_handoffs h ON (h.tenant_id,h.episode_id)=(a.tenant_id,a.episode_id) '
        'WHERE h.tenant_id=%s AND h.card_id=%s ORDER BY a.contact_index', (db_util.TENANT, card)).fetchall()]


def cutc_facts(case, card):
    return [r[0] for r in case.conn.execute(
        "SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.handoff_progress' ORDER BY staging_seq", (db_util.TENANT, card)).fetchall()]


def cutc_operations(case, card):
    return [f['operation'] for f in cutc_facts(case, card)]


def cutc_governed(case, card):
    return [r[0] for r in case.conn.execute(
        "SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake' "
        'ORDER BY staging_seq', (db_util.TENANT, card)).fetchall()]


def cutc_pages(case):
    return [r[0] for r in case.conn.execute(
        "SELECT to_jsonb(p) FROM spine.pages p WHERE tenant_id=%s AND subject_kind='emergency_handoff' "
        'ORDER BY sent_at,page_id', (db_util.TENANT,)).fetchall()]


def cutc_until(case, sql, args, bound, what):
    """Poll the DATABASE clock until `sql` holds; the bound is a failure."""
    deadline = time.monotonic() + bound
    while time.monotonic() < deadline:
        if case.conn.execute(sql, args).fetchone()[0]:
            return
        time.sleep(0.2)
    case.fail(f'bound reached: {what} did not hold within {bound} s')


def cutc_after_entry(case, attempt_id, bound=90):
    """Wait until an attempt's DB entry_at + 60 s (the ladder's cadence) has passed."""
    cutc_until(case, "SELECT clock_timestamp()>=entry_at+interval '60 seconds' "
               'FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s',
               (db_util.TENANT, attempt_id), bound, 'entry_at + 60 s of attempt ' + attempt_id)


def cutc_leases_expired(case, tenants=None, bound=25):
    cutc_until(case, "SELECT NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_outbox "
               "WHERE tenant_id=ANY(%s::uuid[]) AND state IN ('claimed','reconcile') "
               'AND lease_expires_at>clock_timestamp())', (list(tenants or [db_util.TENANT]),),
               bound, 'every claimed or reconcile lease expired')


def cutc_counting(fake):
    """Count the real fake's calls on this instance (its type is unchanged)."""
    counts = {'lookup': 0, 'accept': 0}
    for name in counts:
        def counted(*args, _real=getattr(fake, name), _name=name, **kwargs):
            counts[_name] += 1
            return _real(*args, **kwargs)
        setattr(fake, name, counted)
    return counts


def cutc_beat(case, adapter, claimant, **kwargs):
    from packages.spine.worker import beat
    return beat(case.conn, tenant_id=db_util.TENANT, adapter=adapter, claimant=claimant, **kwargs)


class GovernedHandoffCutCDiscoveryAndLadder(unittest.TestCase):
    """PR-117 Cut C, family 1: C-W2, C-W3, C-W4, C-W24; C-W23(e) folded into C-W2.

    Discovery by the worker's own beat, the fold boundary, and the finite
    ladder. Owner DSN throughout, as C-W1. Each method gets a fresh fictional
    campus (handoff_isolated_store_fixture); a second campus, where a method
    needs one, is B's own `_second_tenant` copy of the same real seed graph
    and operator. Written before the performer: on B each method is RED at
    the assertion its docstring names, and nothing else.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts(self):
        """C-W2 — the bounded ladder (plan v2 §6), through the worker's beat.

        Failure modes: the next contact is scheduled from the wrong instant
        (not contact 0's DB entry_at), the ladder never advances, or it does
        not end at its last index; Contract §8 family 1's "exact
        artifact+deadline pair" on the governed contact fact.
        σ (one hunk of the future performer): skip the advance branch, so an
        awaiting_human episode is exhausted after contact 0 → asserts on
        STATE (calls, the contact_advanced fact, the second attempt).
        Role: owner DSN, as C-W1. Real waits: two 60-s cadences (~125 s).
        First RED on B: `calls accepted == 1` after beat 1 (B makes 0).
        Folded, with NO σ of its own (door 4659 A8, as plan §8.4 does for
        F2/F3/R14): C-W23(e) — a second campus confirmed while awaiting_human
        never starts contact 1; this campus confirmed after ladder_exhausted
        becomes human_confirmed. Both hold by SQL (pass 4 never nominates a
        confirmed episode; `eh_current_epoch` refuses it), not by the
        performer, so no performer σ reddens them.
        """
        cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        other = self._second_tenant()
        with cutc_on(self, other):
            cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
            _, other_card = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
        first = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual(cutc_store(path, db_util.TENANT)[1].get('accepted', 0), 1, first)
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['status'], a['outcome']) for a in attempts],
                         [(0, 'observed', 'accepted')])
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['contact_index']), ('awaiting_human', 0))
        governed = cutc_governed(self, card)
        due, seconds = self.conn.execute(
            'SELECT spine.eh_time(first_due_at),extract(epoch FROM first_due_at-origin_at) '
            'FROM spine.emergency_handoffs WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()
        self.assertEqual([(g['first_due_at'], g['first_deadline_met']) for g in governed], [(due, True)])
        self.assertEqual(float(seconds), 60.0)
        with cutc_on(self, other):  # folded C-W23(e): contact 0, then the human's confirmation
            cutc_beat(self, other_fake, 'fictional-cutc-w23e')
            response = cutc_post(self, '/cards/' + other_card + '/handoff-confirmed', CUTC_CONFIRM)
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(cutc_episode(self, other_card)['phase'], 'human_confirmed')
        cutc_after_entry(self, attempts[0]['attempt_id'])
        second = cutc_beat(self, fake, 'fictional-cutc-w2')
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'accepted': 2}, second)
        entry_due = self.conn.execute("SELECT spine.eh_time(entry_at+interval '60 seconds') "
            'FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s',
            (db_util.TENANT, attempts[0]['attempt_id'])).fetchone()[0]
        advanced = [f['data'] for f in cutc_facts(self, card) if f['operation'] == 'contact_advanced']
        self.assertEqual([(d['new_index'], d['next_due_at']) for d in advanced], [(1, entry_due)])
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['outcome']) for a in attempts], [(0, 'accepted'), (1, 'accepted')])
        with cutc_on(self, other):
            cutc_beat(self, other_fake, 'fictional-cutc-w23e')
            self.assertEqual([a['contact_index'] for a in cutc_attempts(self, other_card)], [0])
            self.assertEqual(cutc_store(other_path, other)[1], {'accepted': 1})
        cutc_after_entry(self, attempts[1]['attempt_id'])
        third = cutc_beat(self, fake, 'fictional-cutc-w2')
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', 'ladder_exhausted'), third)
        self.assertIn(episode['page_status'], ('unconfigured_contact', 'recorded_seam'))
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'accepted': 2})
        response = cutc_post(self, '/cards/' + card + '/handoff-confirmed', CUTC_CONFIRM)
        self.assertEqual(response.status_code, 200, response.text)  # folded C-W23(e), second half
        self.assertEqual(cutc_episode(self, card)['phase'], 'human_confirmed')

    def test_C_W3_discovery_needs_no_adapter_window_or_configuration(self):
        """C-W3 — discovery is unconditional (plan v2 §1, §3.1 pass 1).

        Failure modes: F1 (a card lost, or discovered twice after a restart);
        Contract §8 family 11 — discovery gated on the SMS seam, a window or
        on-call configuration; a shadow (human_relay) artifact dispatched; an
        `engaged`-only card discovered. With adapter=None and window_at=None:
        (a) a campus with no artifact → artifact_missing, owner unassigned,
        unconfigured_contact; (b) an artifact → queued → adapter_missing and
        page state; (c) a human_relay artifact → shadow_relay, zero attempts;
        (d) an engaged-only card → no episode; (e) a second beat → no second
        episode and no second `discovered` fact.
        σ: give the organ a seam gate on the fake (so adapter=None skips it)
        → asserts on STATE. Role: owner DSN.
        First RED on B: "one episode" for (a) (B discovers none).
        """
        _, card = cutc_card(self)  # (a): this campus has no artifact at all
        label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
        engaged = self.client.post('/api/reports', json={
            'content_text': 'There is a fire near the fictional hall ' + label})
        self.assertEqual(engaged.status_code, 200, engaged.text)  # (d): admitted, never rendered
        first = cutc_beat(self, None, 'fictional-cutc-w3')
        rows = self.conn.execute('SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s',
                                 (db_util.TENANT,)).fetchall()
        self.assertEqual(rows, [(card,)], first)
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['owner_operator_id'],
                          episode['page_status']), ('manual_required', 'artifact_missing', None, 'unconfigured_contact'))
        cutc_beat(self, None, 'fictional-cutc-w3')  # (e): a restart discovers nothing twice
        self.assertEqual(cutc_episodes(self), 1)
        self.assertEqual(cutc_operations(self, card).count('discovered'), 1)
        for mode, reason in (('fake_auto', 'adapter_missing'), ('human_relay', 'shadow_relay')):
            campus = self._second_tenant()
            with cutc_on(self, campus), self.subTest(mode=mode):
                cutc_ratify(self, mode=mode)
                _, other = cutc_card(self)
                out = cutc_beat(self, None, 'fictional-cutc-w3')
                other_episode = cutc_episode(self, other) or {}
                self.assertEqual((other_episode.get('phase'), other_episode.get('manual_reason'),
                                  other_episode.get('page_status')),
                                 ('manual_required', reason, 'unconfigured_contact'), out)
                self.assertEqual(cutc_attempts(self, other), [])

    def test_C_W4_a_callback_before_the_fold_is_bound_on_the_next_beat(self):
        """C-W4 — the two-beat fold boundary (Contract "Actual worker order").

        Failure modes: the performer folds, or waits for the fold inside its
        own organ; a waiting_proof episode never binds; the governed contact
        fact is later mistaken for a second predecessor (Contract §8 family
        4's "worker's governed contact event"). Rendered, NOT folded, then
        beat N → waiting_proof, zero calls, origin_at = the stage's
        created_at (the chain organ folds later in N); beat N+1 → bound and
        dispatched, one receipt; beat N+2 → still one episode, no
        unsupported_occurrence — an assertion with NO C σ of its own
        (`eh_predecessor` reads surface='member_web' only), disclosed.
        σ: call `fold_staging` from the performer → asserts on STATE (zero
        calls in N). v1's second σ is dropped (A10: origin_at is guard-derived).
        Role: owner DSN. First RED on B: "episode waiting_proof after N" (no episode).
        """
        cutc_ratify(self)
        _, card = handoff_web(self)  # rendered, deliberately NOT folded
        stage = self.conn.execute("SELECT created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted'", (db_util.TENANT, card)).fetchone()[0]
        path, fake = cutc_fake(self)
        first = cutc_beat(self, fake, 'fictional-cutc-w4')
        episode = cutc_episode(self, card) or {}
        self.assertEqual(episode.get('phase'), 'waiting_proof', first)
        self.assertEqual(cutc_store(path, db_util.TENANT), ([], {}))
        self.assertEqual(datetime.fromisoformat(episode['origin_at']), stage)
        second = cutc_beat(self, fake, 'fictional-cutc-w4')
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1, second)
        self.assertIn('authority_bound', cutc_operations(self, card))
        third = cutc_beat(self, fake, 'fictional-cutc-w4')
        self.assertEqual(cutc_episodes(self), 1)
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason']), ('awaiting_human', None), third)
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1)

    def test_C_W24_a_clean_refusal_keeps_the_cadence(self):
        """C-W24 — R15, a clean refusal (plan v2 §5).

        Failure modes: a refused receipt treated as unknown, as a governed
        contact, or as ending the ladder; the next contact scheduled from
        anything but the refused attempt's DB entry. A two-contact artifact
        and a store that refuses contact 0: observed/refused, no governed
        contact fact, awaiting_human; at entry + 60 s → contact_advanced to
        index 1, which the store accepts.
        σ: skip the advance after a refused outcome (door 4659's replacement
        σ) → asserts on STATE. Role: owner DSN. Real wait: one 60-s cadence.
        First RED on B: "attempt observed/refused" (no attempt).
        """
        cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
        _, card = cutc_card(self)
        path, fake = cutc_fake(self, refused=(CUTC_DESK['contact_ref'],))
        first = cutc_beat(self, fake, 'fictional-cutc-w24')
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['status'], a['outcome']) for a in attempts], [('observed', 'refused')], first)
        self.assertEqual(cutc_governed(self, card), [])
        self.assertEqual(cutc_episode(self, card)['phase'], 'awaiting_human')
        cutc_after_entry(self, attempts[0]['attempt_id'])
        second = cutc_beat(self, fake, 'fictional-cutc-w24')
        advanced = [f['data']['new_index'] for f in cutc_facts(self, card) if f['operation'] == 'contact_advanced']
        self.assertEqual(advanced, [1], second)
        self.assertEqual([(a['contact_index'], a['outcome']) for a in cutc_attempts(self, card)],
                         [(0, 'refused'), (1, 'accepted')])
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'refused': 1, 'accepted': 1})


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


class GovernedHandoffCutCPagingAndStarvation(unittest.TestCase):
    """PR-117 Cut C, family 5: C-W15 (and its explicit acceptance half) and C-W29.

    Pages owed by emergency episodes (plan v2 §6, pass 5) need no calendar
    window, and work nobody can move never occupies the batch that a new
    episode needs (§3.1, B3). Owner DSN. The on-call contact is an
    owner-labelled fixture row, as B's own page tests write it. The 30-minute
    stale half is `acceptance_…`, outside default discovery (PR-97, PR-110):
    the sealed 1800-s shard cannot carry it.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = GovernedHandoffCutBRemaining._second_tenant

    def _oncall(self, ref):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, ref))

    def _paged_manual_episode(self):
        """A campus with no artifact and an on-call contact: discovery makes
        the card artifact_missing (absorbing), which is owed a page at once."""
        self._oncall('fictional-handoff-oncall')
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        return card, fake, cutc_beat(self, fake, 'fictional-cutc-w15')

    def test_C_W15_emergency_pages_need_no_calendar_window(self):
        """C-W15 — F9 and Contract §4's page rule ("without calendar_window/
        business-hour predicates"); plan v2 §6.

        Failure modes: an owed emergency page waits for a window seam (B's
        page organ is window-gated and never pages this subject); a campus
        with no on-call contact fabricates a page; a later configuration
        never pages. window_at=None throughout: (a) a manual episode with
        on-call configured → exactly one `emergency_handoff` page bound to
        the episode (`recorded_seam`), while the incumbent page organ reports
        `unconfigured`; (b) no on-call → `unconfigured_contact` and no page,
        then configured → one page. Death after C's ACK before paging (F9)
        is this same property: the page is owed on the next beat.
        σ: move the page pass behind `window_at` → asserts on STATE (a).
        Role: owner DSN. First RED on B: "one emergency page" (0).
        """
        card, fake, out = self._paged_manual_episode()
        pages, episode = cutc_pages(self), cutc_episode(self, card) or {}
        self.assertEqual(len(pages), 1, out)
        self.assertEqual((pages[0]['subject_id'], pages[0]['card_id']), (episode['episode_id'], card))
        self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))
        self.assertIn('unconfigured', out['page'])
        campus = self._second_tenant()
        with cutc_on(self, campus):
            _, other = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
            first = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            self.assertEqual(((cutc_episode(self, other) or {}).get('page_status'), cutc_pages(self)),
                             ('unconfigured_contact', []), first)
            self._oncall('fictional-later-oncall')
            later = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            pages, episode = cutc_pages(self), cutc_episode(self, other)
            self.assertEqual(len(pages), 1, later)
            self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))

    def acceptance_C_W15c_an_unacknowledged_emergency_page_seals_stale_without_a_window(self):
        """C-W15(c) — explicit acceptance (PR-97): the real 30-minute ack clock.

        Failure modes: stale sealing of an emergency page waits for a window,
        never fires, or fires twice. A manual episode is paged (window_at
        None); after the unchanged `oncall_page_ack` deadline passes on the
        database clock, one beat seals it stale — one `page.stale_escalated`
        fact — and a further beat adds nothing.
        σ: omit the performer's emergency stale step → asserts on STATE.
        Role: owner DSN. Real wait: ~1800 s (bound 1850 s).
        First RED on B: "one emergency page" (0), before any wait.
        """
        card, fake, out = self._paged_manual_episode()
        pages = cutc_pages(self)
        self.assertEqual(len(pages), 1, out)
        cutc_until(self, 'SELECT clock_timestamp()>ack_deadline FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
                   (db_util.TENANT, pages[0]['page_id']), 1850, 'the unchanged thirty-minute page deadline')
        stale = ("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.stale_escalated' "
                 "AND payload->>'page_id'=%s")
        late = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, late)
        self.assertIsNotNone(cutc_pages(self)[0]['stale_sealed_at'])
        again = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, again)

    def _twenty_absorbing(self, fake):
        """Twenty real web reports, rendered and folded, on a campus with no
        artifact; one beat discovers all twenty (one batch of 20) as
        artifact_missing, an absorbing reason."""
        for _ in range(20):
            handoff_web(self)
        handoff_fold(self)
        cutc_beat(self, fake, 'fictional-cutc-w29')

    def _admits_again(self, tenants):
        """The intake damper admits 20 unverified member_web reports per 60 s
        per campus (B's `ADMISSION`); a 21st report inside that window is
        queued, not admitted. Wait, on the damper's own count, until each
        campus admits again."""
        from packages.spine.intake.damper import ADMISSION, window_counts
        deadline = time.monotonic() + 90
        for tenant in tenants:
            with cutc_on(self, tenant):
                while window_counts(self.conn, tenant_id=tenant, source_channel='member_web')[0] >= ADMISSION['unverified_per_window']:
                    if time.monotonic() > deadline:
                        self.fail('bound reached: the intake damper did not admit a 21st report within 90 s')
                    time.sleep(0.5)

    def test_C_W29_twenty_absorbing_episodes_do_not_starve_a_new_one(self):
        """C-W29 — R20, starvation (plan v2 §3.1, B3), both variants.

        Failure modes: a single bounded selection over all open episodes,
        ordered by age, is filled by twenty episodes nobody can move, so a
        new eligible emergency is neither dispatched nor paged. Campus A:
        twenty absorbing artifact_missing episodes (real producers, one
        beat), then a ratified artifact and a 21st report: one beat
        dispatches the 21st — one receipt — while the twenty stay manual.
        Campus B, the adapter=None variant with an on-call contact: the 21st
        becomes adapter_missing and is paged, and the twenty are paged too —
        21 pages, one per episode. The 21st report must wait out B's intake
        damper (20 member_web admissions per 60 s per campus), so both
        campuses share that one ~60-s wait.
        σ (door 4659 A9, one hunk of v2): drop pass 4's
        `h.phase IN ('queued','awaiting_human')`, so the twenty older manual
        episodes take the batch → asserts on STATE.
        Role: owner DSN. Real wait: the damper's ~60-s window.
        First RED on B: "one receipt for the 21st" (0), after the wait.
        """
        path, fake = cutc_fake(self)
        self._twenty_absorbing(fake)
        other = self._second_tenant()
        with cutc_on(self, other):
            self._oncall('fictional-handoff-oncall')
            self._twenty_absorbing(None)
        self._admits_again([db_util.TENANT, other])
        cutc_ratify(self)
        _, card = cutc_card(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w29')
        receipts, _ = cutc_store(path, db_util.TENANT)
        self.assertEqual([r['request']['episode_id'] for r in receipts],
                         [(cutc_episode(self, card) or {}).get('episode_id')], out)
        census = ('SELECT phase,manual_reason,count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s '
                  'AND card_id<>%s GROUP BY 1,2')
        self.assertEqual(self.conn.execute(census, (db_util.TENANT, card)).fetchall(),
                         [('manual_required', 'artifact_missing', 20)])
        with cutc_on(self, other):
            cutc_ratify(self)
            _, other_card = cutc_card(self)
            late = cutc_beat(self, None, 'fictional-cutc-w29')
            episode = cutc_episode(self, other_card) or {}
            self.assertEqual((episode.get('phase'), episode.get('manual_reason')),
                             ('manual_required', 'adapter_missing'), late)
            pages = cutc_pages(self)
            self.assertIn(episode['episode_id'], [p['subject_id'] for p in pages])
            self.assertEqual((len(pages), len({p['subject_id'] for p in pages})), (21, 21))
            self.assertEqual(self.conn.execute(census, (other, other_card)).fetchall(),
                             [('manual_required', 'artifact_missing', 20)])
