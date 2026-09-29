

class GovernedHandoffCutCAuthorityChange(unittest.TestCase):
    """PR-117 Cut C, family 6: C-W16 (a, b, c) and C-W27 — authority moving
    between B's acknowledged intent and the fence (plan v2 §3.4, §3.5, §4, B1).

    The change is made by `cutc_barrier`, which runs it inside the
    performer's one C.1 call of B's `load_authority`, through the real route
    or real writer where one exists (revoke, replace, `set_freeze`) and as an
    owner-labelled fixture row where none does (a newer graph release, a
    disabled operator, a cap value: no producer exists in `packages/`).
    Owner DSN. Global switches this class throws (the global freeze, the cap
    value) are restored by cleanups whatever the outcome; a campus freeze is
    lifted by a cleanup too, when one was thrown.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.side = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.side.close)

    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant

    def _ready(self, tenant):
        with gh.cutc_on(self, tenant):
            artifact = gh.cutc_ratify(self)
            _, card = gh.cutc_card(self)
            path, fake = gh.cutc_fake(self)
        return SimpleNamespace(tenant=tenant, artifact=artifact, card=card, path=path, fake=fake)

    def _states(self, card):
        return [(a['outbox']['state'], a['outbox']['lease_generation']) for a in gh.cutc_attempts(self, card)]

    def _freeze(self, tenant, reason, frozen=True):
        from packages.spine.notify.freeze import set_freeze
        set_freeze(self.side, actor_ref='dean-rivera', reason=reason, frozen=frozen, tenant_id=tenant)

    def _campus_frozen(self, tenant):
        row = self.side.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s', (tenant,)).fetchone()
        return bool(row and row[0])

    def _lift_campus(self, tenant):
        if self._campus_frozen(tenant):
            self._freeze(tenant, 'End the fictional campus freeze.', frozen=False)

    def _lift_global(self):
        frozen = self.side.execute("SELECT value->'frozen' FROM spine.send_policy "
                                   "WHERE policy_key='global_send_freeze'").fetchone()[0]
        if frozen is True:
            self._freeze(None, 'End the fictional global freeze.', frozen=False)

    def test_C_W16a_invalid_authority_between_intent_and_fence_calls_nothing_then_cancels(self):
        """C-W16, invalid set — R5a (plan v2 §5; B1).

        Failure modes: authority becomes invalid after B committed the claim
        and before the fence — the performer calls anyway, manualizes with a
        wrong reason, or later settles the claimed row back to `pending`
        where the guard admits only `cancelled`. Four campuses, one change
        each, made at C.1: revocation (route), replacement (route,
        `replaces_artifact_id`), a newer graph release (owner-labelled
        fixture rows), the ratifier-owner disabled (owner-labelled UPDATE).
        Expected: zero calls; `manual_required` with the exact
        `eh_invalid_reason` (artifact_revoked, artifact_revoked,
        release_changed, owner_unavailable); the claimed row left for D
        (`zz_eh_episode_mirrors` cancels pending rows only); after the lease,
        D's lookup `not_seen` settles it `cancelled`, failures == [].
        σ: settle `pending` regardless of `eh_invalid_reason` (the outbox
        guard refuses) → asserts on FAILURES and STATE.
        Role: owner DSN. Real wait: one 10-s lease, shared by all four.
        First RED on B: "a claimed row exists after B" (none), revocation case.
        """
        side = self.side

        def release(x):
            ref = 'fictional-graph-' + uuid4().hex[:12]
            side.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                         "SELECT %s,'graph','fictional-graph-fixture',max(ratified_at)+1,%s "
                         "FROM spine.releases WHERE kind='graph'",
                         (ref, 'Owner-labelled Cut C fixture: a newer fictional graph release.'))
            side.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                         'SELECT tenant_id,%s,ontology_release,compiled_from FROM spine.graph_releases '
                         'WHERE tenant_id=%s ORDER BY release_id LIMIT 1', (ref, x.tenant))
        specs = [(lambda x: gh.cutc_revoke(self, x.artifact['artifact_id']), 'artifact_revoked'),
                 (lambda x: gh.cutc_ratify(self, fold=False), 'artifact_revoked'),
                 (release, 'release_changed'),
                 (lambda x: side.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s "
                                         "AND handle='dean-rivera'", (x.tenant,)), 'owner_unavailable')]
        campuses = []
        for index, (act, reason) in enumerate(specs):
            x = self._ready(db_util.TENANT if index == 0 else self._second_tenant())
            x.reason = reason
            with gh.cutc_on(self, x.tenant), cutc_barrier(lambda x=x, act=act: act(x)):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual(self._states(x.card), [('claimed', 1)], out)
                episode = gh.cutc_episode(self, x.card)
                self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', reason), out)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
            campuses.append(x)
        gh.cutc_leases_expired(self, [x.tenant for x in campuses])
        for x in campuses:
            with gh.cutc_on(self, x.tenant), self.subTest(reason=x.reason, campus=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual((self._states(x.card), gh.cutc_organ(out).get('failures')),
                                 ([('cancelled', 1)], []), out)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))

    def test_C_W16b_drift_between_intent_and_fence_settles_pending_holds_then_reclaims(self):
        """C-W16, drift set — R5b (plan v2 §5; B1; Contract "Epoch drift before entry").

        Failure modes: drift — a campus freeze (its FIRST tenant_send_freeze
        INSERT), a global freeze, a cap change — after B's claim is called
        anyway (`load_authority` reads no freeze), manualized (freeze and cap
        are not reasons), or settled `cancelled`; a held episode never
        resumes, or resumes at the old generation or permit. Three campuses,
        one change each at C.1; the global freeze LAST, because it holds
        every campus's next B. Expected: zero calls; after the lease, D's
        lookup `not_seen` settles `pending` at g=1 with
        recovery_completed{not_seen}, the episode `queued` with no reason;
        while a freeze stands, B is held (held.drift ≥ 1, zero calls); once
        it lifts, `lease_reclaimed` at g=2 and one receipt entered at
        lease_generation 2. The cap campus reclaims at g=2 in its first beat
        after the lease (the global freeze lifted first, so it is not held).
        σ: skip `eh_validate_entry` — the freeze campus calls, because
        `load_authority` reads no freeze → asserts on STATE.
        Role: owner DSN. Real wait: one 10-s lease, shared by all three.
        First RED on B: "a claimed row exists after B" (none), campus-freeze case.
        """
        side = self.side

        def cap_change(x):
            value = side.execute("SELECT value FROM spine.send_policy WHERE policy_key='blast_radius_cap'").fetchone()[0]
            self.addCleanup(side.execute, "UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'",
                            (json.dumps(value),))
            side.execute("UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'",
                         (json.dumps({**value, 'cap': value['cap'] + 1}),))
        campus, cap, whole = self._ready(db_util.TENANT), self._ready(self._second_tenant()), self._ready(self._second_tenant())
        self.addCleanup(self._lift_global)
        self.addCleanup(self._lift_campus, campus.tenant)
        acts = ((campus, lambda: self._freeze(campus.tenant, 'Fictional campus freeze between intent and fence.')),
                (cap, lambda: cap_change(cap)),
                (whole, lambda: self._freeze(None, 'Fictional global freeze between intent and fence.')))
        for x, act in acts:
            with gh.cutc_on(self, x.tenant), cutc_barrier(act):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual(self._states(x.card), [('claimed', 1)], out)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
        gh.cutc_leases_expired(self, [campus.tenant, cap.tenant, whole.tenant])
        for x in (campus, whole):
            with gh.cutc_on(self, x.tenant), self.subTest(held=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual([(a['outbox']['state'], a['outbox']['lease_generation'], a['outbox']['settled_generation'])
                                  for a in gh.cutc_attempts(self, x.card)], [('pending', 1, 1)], out)
                episode = gh.cutc_episode(self, x.card)
                self.assertEqual((episode['phase'], episode['manual_reason']), ('queued', None))
                self.assertEqual([f['data'] for f in gh.cutc_facts(self, x.card) if f['operation'] == 'recovery_completed'],
                                 [{'outcome': 'not_seen'}])
                self.assertGreaterEqual(gh.cutc_organ(out).get('held', {}).get('drift', 0), 1)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
        self._lift_global()
        self._lift_campus(campus.tenant)
        for x in (cap, campus, whole):
            with gh.cutc_on(self, x.tenant), self.subTest(resumed=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                receipts, calls = gh.cutc_store(x.path, x.tenant)
                self.assertEqual(([r['entry']['lease_generation'] for r in receipts], calls), ([2], {'accepted': 1}), out)
                self.assertIn('lease_reclaimed', gh.cutc_operations(self, x.card))

    def test_C_W16c_a_first_campus_freeze_during_a_live_fence_waits_and_keeps_the_receipt(self):
        """C-W16, the opposite order — R6 (plan v2 §5).

        Failure modes: a campus freeze's first INSERT slips between the
        fence's authority check and its call, or the receipt of an entry the
        fence already made is dropped because a freeze landed after it. During
        the real `accept` (a wrapper on this fake instance; its type is
        unchanged) another connection runs `set_freeze` for the campus's
        first freeze row; its INSERT needs ROW EXCLUSIVE on
        `tenant_send_freeze`, where the fence holds SHARE, so it waits — seen
        in `pg_locks` before the real call proceeds. Expected: the receipt is
        recorded (not claimed zero), the freeze commits after the fence, and
        a later start is held (held.drift ≥ 1, no new call).
        σ: commit the fence after `eh_validate_entry` and call `accept`
        outside it (the plan's C-W14 σ): no lock is held during the call, so
        the freeze does not wait → asserts on STATE (the `pg_locks` wait).
        The plan's C-W16 row names no σ of this order's own; this is mine.
        Role: owner DSN. No lease wait.
        First RED on B: "receipts = 1" (0).
        """
        x = self._ready(db_util.TENANT)
        self.addCleanup(self._lift_campus, x.tenant)
        watch = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watch.close)
        pid, seen, real_accept = self.side.info.backend_pid, {}, x.fake.accept

        def accept(request, *, entry):
            seen['thread'] = threading.Thread(target=self._freeze, args=(
                x.tenant, 'Fictional first campus freeze during a live fence.'))
            seen['thread'].start()
            deadline = time.monotonic() + 10
            while not seen.get('waited') and time.monotonic() < deadline:
                seen['waited'] = watch.execute('SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s AND NOT granted)',
                                               (pid,)).fetchone()[0]
                time.sleep(0.02)
            return real_accept(request, entry=entry)
        x.fake.accept = accept
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16c')
        if 'thread' in seen:
            seen['thread'].join(30)
        receipts, calls = gh.cutc_store(x.path, x.tenant)
        self.assertEqual(len(receipts), 1, out)
        self.assertEqual((seen.get('waited'), seen['thread'].is_alive(), self._campus_frozen(x.tenant)), (True, False, True))
        self.assertEqual([(a['status'], a['outcome']) for a in gh.cutc_attempts(self, x.card)], [('observed', 'accepted')])
        _, later = gh.cutc_card(self)
        held = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16c')
        self.assertGreaterEqual(gh.cutc_organ(held).get('held', {}).get('drift', 0), 1, held)
        self.assertEqual((gh.cutc_store(x.path, x.tenant)[1], gh.cutc_attempts(self, later)), ({'accepted': 1}, []))

    def test_C_W27_invalid_authority_after_discovery_cancels_the_pending_intent(self):
        """C-W27 — Contract §4's `pending` rail through the worker; `zz_eh_episode_mirrors`.

        Failure modes: a pending intent (never entered) survives invalid
        authority and is later dispatched, or the episode is manualized with
        a reason the guard does not compute. B's design never leaves a
        never-claimed `pending` row, so the row is made to persist under
        drift: C-W16b's campus-freeze schedule up to "`pending` at g=1,
        held.drift". Then revocation through the route, then one beat →
        pass 2a manualizes `artifact_revoked`; the mirror cancels the
        pending row; zero calls; failures == []. The freeze is lifted by a
        cleanup at the end.
        σ: manualize without reading `eh_invalid_reason` (e.g. write
        artifact_missing; the guard refuses) → asserts on FAILURES and STATE.
        v1's σ (skip the pass-2a arm) is masked by §3.4's fallback
        manualization after a refused B, so it is not used.
        Role: owner DSN. Real wait: one 10-s lease.
        First RED on B: "a claimed row exists after B" (none).
        """
        x = self._ready(db_util.TENANT)
        self.addCleanup(self._lift_campus, x.tenant)
        with cutc_barrier(lambda: self._freeze(x.tenant, 'Fictional campus freeze holding a pending intent.')):
            first = gh.cutc_beat(self, x.fake, 'fictional-cutc-w27')
        self.assertEqual(self._states(x.card), [('claimed', 1)], first)
        gh.cutc_leases_expired(self)
        held = gh.cutc_beat(self, x.fake, 'fictional-cutc-w27')
        self.assertEqual(self._states(x.card), [('pending', 1)], held)
        self.assertGreaterEqual(gh.cutc_organ(held).get('held', {}).get('drift', 0), 1)
        gh.cutc_revoke(self, x.artifact['artifact_id'])
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w27')
        episode = gh.cutc_episode(self, x.card)
        self.assertEqual((episode['phase'], episode['manual_reason'], self._states(x.card), gh.cutc_organ(out).get('failures')),
                         ('manual_required', 'artifact_revoked', [('cancelled', 1)], []), out)
        self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
