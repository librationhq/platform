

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
