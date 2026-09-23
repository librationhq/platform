"""Fictional actual-database card context tests; no authority or model qualification."""
from dataclasses import FrozenInstanceError
import json
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb, JsonbLoader
import pass_basis_contracts as basis_fixture
import pass_input_contracts as capture_fixture
import appeal_security_fence as fence
from packages.spine import card_context, tenancy
from packages.spine.understand import pass_basis as basis, prompts, runs

SENTINEL = 'FICTIONAL_CARD_CONTEXT_PROTECTED_SENTINEL'
METHODS = (
    'test_actual_same_pass_flags_and_abstention_never_establish_clearance',
    'test_no_pass_new_incomplete_and_stale_do_not_fall_back',
    'test_all_source_closure_preserves_copied_moved_elevated_ancestors',
    'test_missing_deleted_shredded_and_versionless_sources_refuse',
    'test_actual_owner_cross_tenant_and_metadata_role_boundaries',
    'test_source_writer_and_context_admission_both_actual_orders',
    'test_taxonomy_nowait_propagates_and_unwinds_reader_owner',
    'test_malformed_stored_json_never_transfers_protected_values',
)


def configure(*, admin_dsn, app_dsn):
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-pass-capture')):
        v = urlparse(dsn)
        if (v.scheme != 'postgresql' or v.hostname != '127.0.0.1' or v.port != 9872
                or v.path != '/postgres' or v.fragment or v.username != user or v.password != password
                or parse_qsl(v.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the fictional card-context loopback 9872 fixture.')
    # Explicit configuration of existing test helpers; no product replacement.
    capture_fixture._CONFIG = admin_dsn, app_dsn


class CardContextContracts(basis_fixture.PassBasisContracts):
    def setUp(self):
        super().setUp()
        self.reader = self.connect(make_conninfo(self.app_dsn, user='context_fixture_reader',
                                                password='fictional-context-reader'))
        self.delete_source = self.connect(make_conninfo(self.app_dsn, user='context_fixture_eraser',
                                                       password='fictional-context-eraser'))
        self.addCleanup(self.reader.close)
        self.addCleanup(self.delete_source.close)
        for c, role in ((self.reader, 'context_fixture_reader'),
                        (self.delete_source, 'context_fixture_eraser')):
            self.assertEqual(c.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
                'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
                (role, False, False, False, False, False))
            self.assertEqual(c.execute('SELECT count(*) FROM pg_roles WHERE '
                "(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,'MEMBER')").fetchone(), (0,))
        self.assertIs(card_context.pass_basis, basis)
        self.assertIs(card_context.enter_security_admission, fence.enter_security_admission)
        self.report_id = self.cap.reports[0].report_id

    def read_context(self, *, card=None, tenant=None, conn=None):
        tenant = tenant or self.tenant
        return self.owned(conn or self.reader, lambda c: card_context.read_current_card_context(
            c, tenant_id=tenant, card_id=card or self.card), tenant=tenant)

    def unknown(self, result):
        self.assertEqual((result.source_status, result.qualification_status, result.concern_status,
            result.original_jurisdiction_status, result.own_chain_status),
            ('complete', 'not_established', 'unknown', 'unknown', 'unknown'))
        self.assertNotIn(SENTINEL, repr(result))

    def fresh_card(self):
        card = uuid4()
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.cards(tenant_id,card_id) '
            'VALUES(%s,%s)', (self.tenant, card)))
        report = self.report('Fictional separate context report.', card=card)
        return card, report

    def start(self, *, card=None):
        card = card or self.card
        def own(c):
            cap = prompts.capture_pass_inputs(c, tenant_id=self.tenant, card_id=card,
                                             taxonomy_release=self.taxonomy)
            return cap, basis.begin_pass(c, tenant_id=self.tenant, card_id=card, captured=cap)
        return self.owned(self.app, own)

    def record_claim(self, *, step, flag=False, abstain=False, handle=None, cap=None,
                     card=None, refs=None, legacy=False):
        cap, handle, card = cap or self.cap, handle or self.handle, card or self.card
        response = {'abstained': True, 'cause': 'low_confidence', 'detail': 'Fictional decline'} if abstain else {
            'rationale': 'Fictional recorded concern.', 'confidence': .9, 'person_implicating': flag}
        if not abstain:
            response.update({'campus_relevant': True, 'emergency_like': False} if step == 'u1'
                            else {'urgency': 'routine', 'safety_adjacent': True})
        actual_refs = list(cap.source_refs) if refs is None else refs
        result = self.owned(self.app, lambda c: runs.record_step(c,
            tenant_id=str(self.tenant), card_id=str(card), step=step,
            model_id='fictional-context-requested', model_version='fictional-context-v1',
            prompt='Fictional context input.', input_refs=actual_refs, source_refs=actual_refs,
            response=response, provider=None, model_served=None,
            pass_handle=None if legacy else handle))
        self.assertEqual(result[1].abstained if abstain else result[1].person_implicating,
                         True if abstain else flag)
        return UUID(result[0])

    def finish(self, refs, *, handle=None):
        handle = handle or self.handle
        # Actual helper publication of a fictional human-review conclusion;
        # no pipeline/model-quality or routing verdict is inferred.
        args = dict(pass_handle=handle, run_refs=refs,
            literal='understand.pipeline_degraded', route='triage_review', conclusion_id=uuid4(),
            payload={'steps_degraded': [], 'gated_at_u1': False, 'needs_operator': True,
                     '_actor': dict(basis.ACTOR)})
        return self.owned(self.app, lambda c: basis.finish_pass(c, **args))

    def test_actual_same_pass_flags_and_abstention_never_establish_clearance(self):
        for first, fourth in ((False, False), (False, True), (True, False), (False, None)):
            with self.subTest(first=first, fourth=fourth):
                cap, handle = self.start()
                refs = {'u1': self.record_claim(step='u1', flag=first, handle=handle, cap=cap),
                        'u4': self.record_claim(step='u4', flag=fourth, abstain=fourth is None,
                                                handle=handle, cap=cap)}
                self.finish(refs, handle=handle)
                ctx = self.read_context()
                self.unknown(ctx)
                self.assertEqual(ctx.retained_pass.handle, handle)
                self.assertEqual(ctx.retained_pass.status, 'current')
                self.assertFalse(ctx.existing_elevation)
                self.assertEqual(ctx.recorded_implicated_refs, ())
                self.assertEqual([(o.step, o.run_id, o.status, o.person_implicating, o.source_coverage)
                    for o in ctx.concern_observations],
                    [('u1', refs['u1'], 'recorded_boolean', first, 'complete'),
                     ('u4', refs['u4'], 'recorded_abstention' if fourth is None else 'recorded_boolean',
                      fourth, 'complete')])
                for o in ctx.concern_observations:
                    self.assertEqual((o.requested_model_id, o.requested_model_version,
                        o.recorded_provider, o.recorded_served_identifier),
                        ('fictional-context-requested', 'fictional-context-v1', None, None))
                    self.assertIn(('ai_run', o.run_id, o.source_revision), ctx.source_versions)
                with self.assertRaises(FrozenInstanceError):
                    ctx.concern_status = 'clear'

    def test_no_pass_new_incomplete_and_stale_do_not_fall_back(self):
        card, _ = self.fresh_card()
        absent = self.read_context(card=card)
        self.unknown(absent)
        self.assertEqual((absent.retained_pass.status, absent.concern_observations), ('unavailable', ()))
        old = self.record_claim(step='u1', flag=True)
        self.finish({'u1': old})
        self.assertEqual(self.read_context().concern_observations[0].run_id, old)
        cap, handle = self.start()
        incomplete = self.read_context()
        self.unknown(incomplete)
        self.assertEqual((incomplete.retained_pass.status, incomplete.retained_pass.handle,
                          incomplete.concern_observations), ('incomplete', handle, ()))
        current = self.record_claim(step='u1', flag=False, handle=handle, cap=cap)
        self.finish({'u1': current}, handle=handle)
        selected = self.read_context()
        self.unknown(selected)
        self.assertEqual([(o.step, o.run_id, o.person_implicating) for o in selected.concern_observations],
                         [('u1', current, False)])
        self.owned(self.app, lambda c: c.execute('UPDATE spine.reports SET content_text=%s '
            'WHERE tenant_id=%s AND report_id=%s', ('Fictional later revision.', self.tenant, self.report_id)))
        stale = self.read_context()
        self.unknown(stale)
        self.assertEqual(stale.retained_pass.status, 'stale')
        self.assertEqual([o.run_id for o in stale.concern_observations], [current])
        self.assertNotEqual(stale.source_versions, selected.source_versions)
        newest = self.owned(self.app, lambda c: basis.begin_pass(c, tenant_id=self.tenant,
            card_id=self.card, captured=None))
        unavailable = self.read_context()
        self.unknown(unavailable)
        self.assertEqual((unavailable.retained_pass.handle, unavailable.retained_pass.status,
                          unavailable.concern_observations), (newest, 'incomplete', ()))

    def test_all_source_closure_preserves_copied_moved_elevated_ancestors(self):
        refs = {step: self.record_claim(step=step, flag=False) for step in ('u1', 'u4')}
        self.finish(refs)
        initial = self.read_context()
        self.assertTrue(all(o.source_coverage == 'complete' for o in initial.concern_observations))
        ancestor, report = self.fresh_card()
        self.owned(self.app, lambda c: c.execute("UPDATE spine.reports SET shield_level='elevated' "
            'WHERE tenant_id=%s AND report_id=%s', (self.tenant, report)))
        self.owned(self.app, lambda c: c.execute('UPDATE spine.cards SET implicated_refs=%s '
            'WHERE tenant_id=%s AND card_id=%s', (['fictional-implicated-seat'], self.tenant, ancestor)))
        copied = self.record_claim(step='u1', flag=False, refs=['report:'+str(report)], legacy=True)
        ctx = self.read_context()
        self.unknown(ctx)
        self.assertTrue(ctx.existing_elevation)
        self.assertEqual(ctx.recorded_implicated_refs, ('fictional-implicated-seat',))
        self.assertEqual(ctx.retained_pass.status, 'current')
        self.assertEqual([o.run_id for o in ctx.concern_observations], [refs['u1'], refs['u4']])
        self.assertTrue(all(o.source_coverage == 'partial' for o in ctx.concern_observations))
        expected = {('report', self.report_id), ('report', report), ('card', self.card), ('card', ancestor),
                    ('ai_run', refs['u1']), ('ai_run', refs['u4']), ('ai_run', copied)}
        self.assertEqual({(k, i) for k, i, _ in ctx.source_versions}, expected)
        moved = uuid4()
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.cards(tenant_id,card_id) VALUES(%s,%s)',
                                               (self.tenant, moved)))
        self.owned(self.app, lambda c: c.execute('UPDATE spine.reports SET card_id=%s '
            'WHERE tenant_id=%s AND report_id=%s', (moved, self.tenant, report)))
        after = self.read_context()
        self.unknown(after)
        self.assertTrue(after.existing_elevation)
        self.assertEqual(after.recorded_implicated_refs, ctx.recorded_implicated_refs)
        self.assertEqual({(k, i) for k, i, _ in after.source_versions}, expected | {('card', moved)})
        self.assertTrue(all(o.source_coverage == 'partial' for o in after.concern_observations))

    def test_missing_deleted_shredded_and_versionless_sources_refuse(self):
        # A missing source named by a genuine legacy observation is unknown.
        card, report = self.fresh_card()
        self.record_claim(step='u1', card=card, refs=['report:'+str(uuid4())], legacy=True)
        with self.assertRaises(card_context.CardContextUnavailable): self.read_context(card=card)
        # Real erasure leaves observed ancestry/history; no witness is fabricated.
        card, report = self.fresh_card()
        self.owned(self.delete_source, lambda c: c.execute('DELETE FROM spine.reports '
            'WHERE tenant_id=%s AND report_id=%s', (self.tenant, report)))
        with self.assertRaises(card_context.CardContextUnavailable): self.read_context(card=card)
        card, report = self.fresh_card()
        dek = uuid4()
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.dek_registry(dek_id,tenant_id,card_id,'
            'person_ref,data_class,wrapped_dek,salt_commitment) VALUES(%s,%s,%s,\'fictional-person\','
            "'fictional-context',%s,%s)", (dek, self.tenant, card, b'fictional-key', b'fictional-salt')))
        before = self.read_context(card=card)
        self.assertIn(('dek', dek, 1), before.source_versions)
        self.owned(self.app, lambda c: c.execute('UPDATE spine.dek_registry SET shredded_at=%s '
            'WHERE tenant_id=%s AND dek_id=%s', (capture_fixture.NOW, self.tenant, dek)))
        with self.assertRaises(card_context.CardContextUnavailable): self.read_context(card=card)
        tenant = UUID('71000000-0000-4000-8000-000000000001')
        legacy = UUID('71000000-0000-4000-8000-000000000003')
        self.assertEqual(self.owned(self.reader, lambda c: c.execute('SELECT count(*) '
            'FROM spine.case_security_source_versions WHERE tenant_id=%s', (tenant,)).fetchone(), tenant=tenant), (0,))
        with self.assertRaises(card_context.CardContextUnavailable): self.read_context(tenant=tenant, card=legacy)

    def test_actual_owner_cross_tenant_and_metadata_role_boundaries(self):
        with self.assertRaises(tenancy.TenantContextError):
            card_context.read_current_card_context(self.reader, tenant_id=self.tenant, card_id=self.card)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.reader, lambda c: c.execute('SELECT content_text FROM spine.reports '
                'WHERE tenant_id=%s', (self.tenant,)).fetchall())
        self.unknown(self.read_context())
        other = UUID('71000000-0000-4000-8000-000000000001')
        with self.assertRaises(card_context.CardContextUnavailable):
            self.read_context(tenant=other, card=self.card)
        with self.assertRaises(tenancy.TenantContextError):
            self.owned(self.reader, lambda c: card_context.read_current_card_context(
                c, tenant_id=other, card_id=self.card))
        bare = uuid4()
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.cards(tenant_id,card_id) VALUES(%s,%s)',
                                               (self.tenant, bare)))
        self.record_claim(step='u1', card=bare, refs=['report:'+str(self.report_id)], legacy=True)
        with self.assertRaises(card_context.CardContextUnavailable): self.read_context(card=bare)
        self.assertEqual(self.reader.info.transaction_status, TransactionStatus.IDLE)

    def test_source_writer_and_context_admission_both_actual_orders(self):
        card, report = self.fresh_card()
        with tenancy.tenant_transaction(self.app, tenant_id=str(self.tenant)):
            self.app.execute("UPDATE spine.reports SET shield_level='elevated' "
                'WHERE tenant_id=%s AND report_id=%s', (self.tenant, report))
            job = self.job(lambda c: card_context.read_current_card_context(c,
                tenant_id=self.tenant, card_id=card))
            self.blocked(job, self.app)
        after = self.done(job)
        self.assertTrue(after.existing_elevation)
        self.unknown(after)
        card, report = self.fresh_card()
        with tenancy.tenant_transaction(self.reader, tenant_id=str(self.tenant)):
            held = card_context.read_current_card_context(self.reader, tenant_id=self.tenant, card_id=card)
            self.assertFalse(held.existing_elevation)
            job = self.job(lambda c: c.execute("UPDATE spine.reports SET shield_level='elevated' "
                'WHERE tenant_id=%s AND report_id=%s', (self.tenant, report)).rowcount)
            self.blocked(job, self.reader)
            self.assertFalse(held.existing_elevation)
        self.assertEqual(self.done(job), 1)
        current = self.read_context(card=card)
        self.assertTrue(current.existing_elevation)
        self.assertNotEqual(held.source_versions, current.source_versions)

    def test_taxonomy_nowait_propagates_and_unwinds_reader_owner(self):
        run = self.record_claim(step='u1', flag=False)
        self.finish({'u1': run})
        with tenancy.tenant_transaction(self.source, tenant_id=str(self.tenant)):
            self.source.execute('SELECT release_id FROM spine.releases WHERE release_id=%s FOR KEY SHARE',
                                (self.taxonomy,))
            # Catch only after the complete owned reader context unwinds.
            with self.assertRaises(psycopg.errors.LockNotAvailable): self.read_context()
            self.assertEqual(self.reader.info.transaction_status, TransactionStatus.IDLE)
            fence.enter_source_write(self.source, tenant_id=self.tenant)
            self.source.execute('SELECT tenant_id FROM spine.case_security_fences '
                'WHERE tenant_id=%s FOR KEY SHARE NOWAIT', (self.tenant,))
            print('CONTEXT_TAXONOMY_NOWAIT_UNWOUND', flush=True)
        self.assertEqual(self.read_context().retained_pass.status, 'current')

    def test_malformed_stored_json_never_transfers_protected_values(self):
        observed = {'loads': 0, 'rejected': 0}
        class ObservedJsonbLoader(JsonbLoader):
            def load(self, data):
                value = super().load(data)
                observed['loads'] += 1
                if SENTINEL.encode() in bytes(data):
                    observed['rejected'] += 1
                    raise AssertionError('Fictional protected JSON reached the reader connection.')
                return value
        # Public per-connection adapter only, removed when this owned fixture
        # connection closes. The exact real decoder result is returned unchanged.
        self.reader.adapters.register_loader('jsonb', ObservedJsonbLoader)
        with self.assertRaisesRegex(AssertionError, 'Fictional protected JSON reached'):
            self.owned(self.reader, lambda c: c.execute('SELECT %s::jsonb', (Jsonb({'probe': SENTINEL}),)).fetchone())
        self.assertEqual(observed['rejected'], 1)
        shapes = (
            ('missing', {'rationale': SENTINEL}, 'missing', None),
            ('null', {'person_implicating': None, 'rationale': SENTINEL}, 'null', None),
            ('string', {'person_implicating': SENTINEL}, 'malformed', None),
            ('object', {'person_implicating': {'prose': SENTINEL}}, 'malformed', None),
            ('number', {'person_implicating': 1}, 'malformed', None),
            ('false', {'person_implicating': False, 'rationale': SENTINEL}, 'recorded_boolean', False),
            ('true', {'person_implicating': True, 'rationale': SENTINEL}, 'recorded_boolean', True),
            ('declined', {'abstained': True, 'cause': SENTINEL}, 'recorded_abstention', None),
            ('abstention_string', {'abstained': SENTINEL}, 'malformed', None),
            ('abstention_object', {'abstained': {'prose': SENTINEL}}, 'malformed', None),
            ('abstention_null', {'abstained': None, 'cause': 'fictional'}, 'malformed', None),
            ('mixed', {'abstained': True, 'cause': 'fictional', 'person_implicating': False}, 'malformed', None),
            ('unclaimed_cause', {'cause': 'fictional', 'person_implicating': False}, 'malformed', None),
            ('json_null', None, 'malformed', None),
            ('scalar', SENTINEL, 'malformed', None),
            ('array', [SENTINEL], 'malformed', None),
        )
        for name, output, status, flag in shapes:
            with self.subTest(shape=name):
                cap, handle = self.start()
                # Explicit robustness fixture: malformed historical JSON is
                # inserted directly, not attributed to the actual parser.
                def insert(c):
                    fence.enter_source_write(c, tenant_id=self.tenant)
                    return c.execute('INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,'
                        'prompt_hash,input_refs,output,source_refs,understanding_pass_id) '
                        "VALUES(%s,%s,'u1','fictional-malformed-fixture','fixture-v1',%s,%s,%s,%s,%s) RETURNING run_id",
                        (self.tenant, self.card, b'fictional-fixture-hash', Jsonb(list(cap.source_refs)),
                         Jsonb(output), Jsonb(list(cap.source_refs)), handle.pass_id)).fetchone()[0]
                run = self.owned(self.app, insert)
                self.finish({'u1': run}, handle=handle)
                count = observed['loads']
                ctx = self.read_context()
                self.assertGreater(observed['loads'], count)
                self.assertEqual(observed['rejected'], 1)
                self.unknown(ctx)
                self.assertEqual([(o.run_id, o.status, o.person_implicating) for o in ctx.concern_observations],
                                 [(run, status, flag)])
                self.assertNotIn(SENTINEL, repr(ctx.concern_observations))
        print('CONTEXT_JSON_OBSERVER '+json.dumps(observed, sort_keys=True), flush=True)


def load_tests(loader, tests, pattern):
    if len(METHODS) != 8 or len(set(METHODS)) != 8 or any(n not in CardContextContracts.__dict__ for n in METHODS):
        raise RuntimeError('Exact eight card-context method identities changed.')
    return unittest.TestSuite(CardContextContracts(n) for n in METHODS)
