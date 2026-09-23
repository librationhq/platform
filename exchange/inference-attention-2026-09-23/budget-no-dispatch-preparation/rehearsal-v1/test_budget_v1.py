"""Explicit budget-only accounting/transaction selection, never a pipeline claim.

No method in this draft invokes a provider or the whole worker. The inherited
fixture still requires the separately reviewed exact setup/profile contract.
Only the nine METHODS below are selected. This file does not enable its finite
instrument; independent instrument and enabling review remain required.
"""
from dataclasses import replace
from decimal import Decimal, localcontext
import json
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
import appeal_security_fence as fence
import inference_attention_evidence as evidence
import inference_attention_contracts as prior
import inference_budget_disposition as budget
import inference_budget_wire as wire
import inference_attempt_store as attempts
import inference_whole_pass_contracts as whole
import qualification_candidates as candidates
from packages.spine.understand import pass_basis, prompts, runs, spend
from packages.spine.understand.contracts import Abstained
from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt
from packages.spine.tenancy import TenantContextError

METHODS = ('test_exact_numeric_boundary_matches_canonical_accounting_and_zero_dispatch', 'test_missing_cap_and_nonfinite_price_keep_canonical_precedence', 'test_real_preupgrade_unallocated_history_stays_unavailable', 'test_unsettled_elsewhere_is_reported_without_inventing_a_new_budget_floor', 'test_population_and_budget_owners_serialize_in_both_orders', 'test_pending_record_rollback_leaves_no_stop_and_new_intent_is_fresh', 'test_lost_actual_commit_ack_reads_and_replays_only_the_original_identity', 'test_exact_replay_survives_policy_human_head_and_sealed_raw_cleanup', 'test_identity_scope_role_and_existing_population_cannot_forge_a_stop')
PROPOSED_METHODS = (
    'test_exact_numeric_boundary_matches_canonical_accounting_and_zero_dispatch',
    'test_missing_cap_and_nonfinite_price_keep_canonical_precedence',
    'test_real_preupgrade_unallocated_history_stays_unavailable',
    'test_unsettled_elsewhere_is_reported_without_inventing_a_new_budget_floor',
    'test_population_and_budget_owners_serialize_in_both_orders',
    'test_pending_record_rollback_leaves_no_stop_and_new_intent_is_fresh',
    'test_lost_actual_commit_ack_reads_and_replays_only_the_original_identity',
    'test_exact_replay_survives_policy_human_head_and_sealed_raw_cleanup',
    'test_identity_scope_role_and_existing_population_cannot_forge_a_stop',
)
OLD_TENANT = UUID('ee000000-0000-4000-8000-000000000001')
OLD_SCOPE = UUID('ee000000-0000-4000-8000-000000000002')


class AbortBudgetFixture(Exception):
    """A deliberate caller rollback after a real pending SQL result."""


class BudgetContracts(prior.EvidenceContracts):
    def setUp(self):
        super().setUp()
        self.policy_row = self.admin.execute('SELECT value::text,version,ratified_by,ratified_at '
            "FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'").fetchone()
        self.assertIsNotNone(self.policy_row)
        self.addCleanup(self.restore_budget_policy)
        self.set_budget_policy('0')

    def restore_budget_policy(self):
        # Only the disposable mutable policy is restored. No immutable record
        # or original policy version is rewritten after an UPDATE.
        row = self.policy_row
        if self.admin.execute("SELECT 1 FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'").fetchone():
            self.admin.execute('UPDATE spine.send_policy SET value=%s::jsonb,ratified_by=%s,ratified_at=%s '
                "WHERE policy_key='ai_spend_ceiling'", (row[0], row[2], row[3]))
        else:
            self.admin.execute('INSERT INTO spine.send_policy(policy_key,value,version,ratified_by,ratified_at) '
                "VALUES('ai_spend_ceiling',%s::jsonb,%s,%s,%s)", row)

    def set_budget_policy(self, cap, *, incoming='1', outgoing='1'):
        self.assertEqual(self.admin.execute("UPDATE spine.send_policy SET value=jsonb_build_object("
            "'usd_month',%s::numeric,'usd_per_mtok_in',%s::numeric,'usd_per_mtok_out',%s::numeric) "
            "WHERE policy_key='ai_spend_ceiling' RETURNING policy_key",
            (Decimal(cap), Decimal(incoming), Decimal(outgoing))).fetchall(), [('ai_spend_ceiling',)])

    def budget_pass(self, *, tenant=None):
        tenant = UUID(self.tenant) if tenant is None else tenant
        def create(c):
            fence.enter_source_write(c, tenant_id=tenant)
            value = whole.intake.intake_report(c, tenant_id=str(tenant), source_channel='operator_console',
                reporter_ref='fictional-budget-reporter', verification_tier='operator',
                content_text='Fictional inaccessible entrance for budget accounting qualification.',
                provenance={'source': 'fictional-budget-fixture', 'chain': []}, intake_priority='normal')
            return UUID(str(value['card_id'])), 'report:' + str(value['report_id'])
        card, report = self.owned(self.store, create, tenant=tenant)
        def capture(c):
            fence.enter_security_admission(c, tenant_id=tenant)
            self.assertEqual(c.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (tenant, card)).fetchone(), ('received',))
            # Explicit eligibility setup, not an observed worker transition.
            self.assertEqual(c.execute("UPDATE spine.cards SET base='understanding' WHERE tenant_id=%s "
                "AND card_id=%s AND base='received' RETURNING base", (tenant, card)).fetchall(), [('understanding',)])
            captured = prompts.capture_pass_inputs(c, tenant_id=tenant, card_id=card, taxonomy_release=self.taxonomy)
            return pass_basis.begin_pass(c, tenant_id=tenant, card_id=card, captured=captured)
        return self.owned(self.store, capture, tenant=tenant), report

    def stop_inside(self, conn, handle, identity, *, scope=None):
        return budget.record_fictional_budget_stop(conn, pass_handle=handle,
            scope_id=self.scope if scope is None else scope, conclusion_id=identity)

    def stop(self, handle, identity, *, scope=None, conn=None):
        return self.owned(conn or self.store, lambda c: self.stop_inside(c, handle, identity, scope=scope),
                          tenant=handle.tenant_id)

    def read_stop(self, handle, identity, *, scope=None, conn=None):
        return self.owned(conn or self.store, lambda c: budget.read_fictional_budget_stop(c,
            pass_handle=handle, scope_id=self.scope if scope is None else scope, conclusion_id=identity),
            tenant=handle.tenant_id)

    def canonical(self, handle, *, now=None):
        return self.owned(self.store, lambda c: spend.effective_spend(c, tenant_id=handle.tenant_id, now=now),
                          tenant=handle.tenant_id)

    def footprint(self, handle):
        def read(c):
            counts = {table: c.execute('SELECT count(*) FROM spine.' + table +
                ' WHERE tenant_id=%s AND ' + column + '=%s', (handle.tenant_id, handle.pass_id)).fetchone()[0]
                for table, column in (('ai_runs', 'understanding_pass_id'), ('inference_attempts', 'pass_id'),
                    ('inference_stage_results', 'pass_id'), ('understanding_pass_conclusions', 'pass_id'),
                    ('inference_pass_queue_basis', 'pass_id'))}
            counts['health'] = c.execute('SELECT provider,to_jsonb(h)::text FROM spine.provider_health h ORDER BY provider').fetchall()
            counts['card'] = c.execute('SELECT base,resolve,protect FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                                      (handle.tenant_id, handle.card_id)).fetchone()
            counts['raw'] = c.execute("SELECT staging_id FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                "AND literal IN ('understand.pipeline_degraded','understand.pipeline_complete') ORDER BY staging_id",
                (handle.tenant_id, handle.card_id)).fetchall()
            return counts
        return self.owned(self.store, read, tenant=handle.tenant_id)

    def assert_zero_dispatch(self, handle, before, *, recorded=False):
        after = self.footprint(handle)
        self.assertEqual(tuple(after[k] for k in ('ai_runs','inference_attempts','inference_stage_results')), (0,0,0))
        self.assertEqual((after['understanding_pass_conclusions'], after['inference_pass_queue_basis']),
                         (1,1) if recorded else (0,0))
        self.assertEqual(after['health'], before['health'])
        self.assertEqual(after['card'], before['card'])
        self.assertFalse(self.peers, 'This cohort owns no HTTP provider peer.')
        return after

    def budget_image(self, handle):
        return self.owned(self.store, lambda c: c.execute('SELECT to_jsonb(q)::text,to_jsonb(x)::text '
            'FROM spine.inference_pass_queue_basis q JOIN spine.understanding_pass_conclusions x '
            'USING(tenant_id,card_id,pass_id) WHERE q.tenant_id=%s AND q.pass_id=%s',
            (handle.tenant_id, handle.pass_id)).fetchone(), tenant=handle.tenant_id)

    def assert_recorded(self, handle, identity, value):
        self.assertIs(type(value), budget.PendingBudgetStop)
        self.assertEqual(value.conclusion_id, identity)
        self.assertFalse(value.replayed)
        self.assertEqual(value.observation, self.canonical(handle, now=value.observed_at))
        self.assertEqual((value.basis.causes,value.basis.steps_degraded), (('spend_ceiling',),budget.BUDGET_STEPS))
        self.assertIsNone(value.basis.evidenced_gated_at_u1)
        self.assertEqual((value.basis.runs,value.basis.attempts,value.basis.unresolved_attempt_ids), ((),(),()))
        row = self.owned(self.store, lambda c: c.execute('SELECT q.recorded_gated_at_u1,q.budget_disposition,'
            'x.run_refs,x.route,s.payload FROM spine.inference_pass_queue_basis q '
            'JOIN spine.understanding_pass_conclusions x USING(tenant_id,card_id,pass_id) '
            'JOIN spine.event_staging s ON s.tenant_id=q.tenant_id AND s.staging_id=q.conclusion_id '
            'WHERE q.tenant_id=%s AND q.pass_id=%s', (handle.tenant_id,handle.pass_id)).fetchone(), tenant=handle.tenant_id)
        self.assertFalse(row[0]); self.assertEqual(row[1]['structurally_unasked_steps'], ['u5'])
        actual_policy=self.admin.execute("SELECT version,(value->>'usd_month')::numeric,"
            "(value->>'usd_per_mtok_in')::numeric,(value->>'usd_per_mtok_out')::numeric FROM spine.send_policy "
            "WHERE policy_key='ai_spend_ceiling'").fetchone()
        stored=row[1]['spend']
        self.assertEqual((stored['policy_version'],Decimal(stored['ceiling_usd']),
            Decimal(stored['policy_rate_in']),Decimal(stored['policy_rate_out'])),actual_policy)
        self.assertEqual((row[2],row[3]), ({},'triage_review'))
        self.assertEqual(row[4], dict(steps_degraded=list(budget.BUDGET_STEPS),gated_at_u1=False,
            needs_operator=True,cause=['spend_ceiling'],_actor={'type':'system_job','ref':'understand.pipeline'}))
        self.assertNotIn('u5', row[4]['steps_degraded'])
        self.assertEqual(self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
            pass_handle=handle,scope_id=self.scope),tenant=handle.tenant_id),value.basis)

    def legacy_usage(self, *, incoming, outgoing, model):
        # Real ordinary INSERT through all installed source guards. This is
        # explicit synthetic legacy accounting, never an observed model call.
        card, _ = self.new_card()
        identity = uuid4()
        def write(c):
            fence.enter_source_write(c, tenant_id=self.tenant)
            return c.execute('INSERT INTO spine.ai_runs(run_id,tenant_id,card_id,step,model_id,model_version,'
                'prompt_hash,input_refs,source_refs,output,tokens_in,tokens_out,provider) '
                "VALUES(%s,%s,%s,'u1',%s,'fictional-v1',decode(repeat('a',64),'hex'),'[]','[]',"
                "'{\"abstained\":true,\"cause\":\"transport_error\"}',%s,%s,'anthropic') RETURNING run_id",
                (identity,self.tenant,card,model,incoming,outgoing)).fetchone()[0]
        self.assertEqual(self.owned(self.store,write), identity)

    def price(self, model, incoming, outgoing):
        return self.admin.execute('INSERT INTO spine.ai_model_prices(provider,model_id,usd_per_mtok_in,'
            'usd_per_mtok_cached_in,usd_per_mtok_out,authority,cite,ratified_at) '
            "VALUES('anthropic',%s,%s::numeric,0,%s::numeric,'FOUNDER_RATIFIED','FICTIONAL-BUDGET 2026-09-23',"
            "'2500-01-01') RETURNING price_id", (model,incoming,outgoing)).fetchone()[0]

    def populate(self, c, handle, report, kind):
        if kind == 'attempt':
            return attempts.admit_fictional_attempt(c, tenant_id=handle.tenant_id,scope_id=self.scope,
                card_id=handle.card_id,pass_id=handle.pass_id,step='u1',attempt_id=uuid4(),
                expected_manifest_commitment=candidates.manifest_commitment(self.configs['u1']['manifest']))
        self.assertEqual(kind,'run')
        fence.enter_security_admission(c,tenant_id=handle.tenant_id)
        model=self.configs['u1']['manifest']
        return runs.record_step(c,tenant_id=str(handle.tenant_id),card_id=str(handle.card_id),step='u5',
            model_id=model.requested_model_id,model_version=model.requested_model_version,
            prompt='Fictional structurally unasked U5 population witness.',input_refs=[report],source_refs=[report],
            response=Abstained(cause='not_dispatched',failure_kind='no_recall_producer'),pass_handle=handle)

    def test_exact_numeric_boundary_matches_canonical_accounting_and_zero_dispatch(self):
        model='fictional-budget-'+uuid4().hex
        incoming,outgoing=Decimal('0.1234567890123456789'),Decimal('7.0000000000000000001')
        huge=(1<<63)-1
        self.price(model,incoming,outgoing)
        self.legacy_usage(incoming=huge,outgoing=huge-1,model=model)
        with localcontext() as ctx:
            ctx.prec=100
            exact=(Decimal(huge)*incoming+Decimal(huge-1)*outgoing)*Decimal('0.000001')
            above=exact+Decimal('1e-25')
        handle,_=self.budget_pass(); before=self.footprint(handle)
        self.set_budget_policy(above)
        below=self.stop(handle,uuid4())
        self.assertIs(type(below),budget.BudgetNotStopped)
        self.assertEqual(below.observation,self.canonical(handle,now=below.observed_at))
        self.assertEqual(below.observation.known_subtotal_usd,exact)
        self.assert_zero_dispatch(handle,before)
        self.set_budget_policy(exact)
        identity=uuid4(); value=self.stop(handle,identity)
        self.assert_recorded(handle,identity,value)
        self.assertEqual(value.observation.known_subtotal_usd,exact)
        self.assertEqual(value.observation.ceiling_usd,exact)
        self.assertEqual(value.observation.legacy_run_count,1)
        self.assert_zero_dispatch(handle,before,recorded=True)

    def test_missing_cap_and_nonfinite_price_keep_canonical_precedence(self):
        model='fictional-budget-nonfinite-'+uuid4().hex
        self.price(model,'NaN','1'); self.legacy_usage(incoming=1,outgoing=0,model=model)
        handle,_=self.budget_pass(); before=self.footprint(handle)
        with self.assertRaises(spend.AccountingUnavailable) as caught:
            self.stop(handle,uuid4())
        observation=caught.exception.observation
        self.assertEqual(observation,self.canonical(handle))
        self.assertEqual((observation.status,observation.pricing_unavailable_count),('unavailable',1))
        self.assert_zero_dispatch(handle,before)
        self.assertEqual(self.admin.execute("DELETE FROM spine.send_policy WHERE policy_key='ai_spend_ceiling' "
            'RETURNING policy_key').fetchall(),[('ai_spend_ceiling',)])
        value=self.stop(handle,uuid4())
        self.assertIs(type(value),budget.BudgetNotStopped)
        self.assertEqual(value.observation,self.canonical(handle,now=value.observed_at))
        self.assertEqual((value.observation.status,value.observation.pricing_unavailable_count),('no_ceiling',1))
        self.assertIsNone(value.observation.ceiling_usd)
        self.assert_zero_dispatch(handle,before)

    def test_real_preupgrade_unallocated_history_stays_unavailable(self):
        def history(c):
            return c.execute('SELECT f.kind,f.attempt_id,f.settlement_id,f.snapshot::text,'
                '(SELECT to_jsonb(s)::text FROM spine.inference_attempt_settlements s '
                'WHERE s.tenant_id=f.tenant_id AND s.attempt_id=f.attempt_id) '
                'FROM spine.effective_legacy_fixture f WHERE f.tenant_id=%s ORDER BY f.kind',
                (OLD_TENANT,)).fetchall()
        old=self.owned(self.store,history,tenant=OLD_TENANT)
        self.assertEqual(len(old),4)
        handle,_=self.budget_pass(tenant=OLD_TENANT); before=self.footprint(handle)
        with self.assertRaises(spend.AccountingUnavailable) as caught:
            self.stop(handle,uuid4(),scope=OLD_SCOPE)
        self.assertEqual(caught.exception.observation,self.canonical(handle))
        self.assertEqual((caught.exception.observation.unallocated_legacy_count,
                          caught.exception.observation.unsettled_attempt_count),(1,1))
        self.assert_zero_dispatch(handle,before)
        self.assertEqual(self.owned(self.store,history,tenant=OLD_TENANT),old)
        self.assertEqual(self.owned(self.store,lambda c:c.execute('SELECT count(*) FROM spine.inference_terminal_meters '
            'WHERE tenant_id=%s',(OLD_TENANT,)).fetchone(),tenant=OLD_TENANT),(0,))

    def test_unsettled_elsewhere_is_reported_without_inventing_a_new_budget_floor(self):
        existing,report=self.budget_pass()
        admitted=self.owned(self.store,lambda c:self.populate(c,existing,report,'attempt'))
        self.assertEqual(admitted.pass_id,existing.pass_id)
        handle,_=self.budget_pass(); before=self.footprint(handle)
        identity=uuid4(); value=self.stop(handle,identity)
        self.assert_recorded(handle,identity,value)
        self.assertEqual((value.observation.status,value.observation.unsettled_attempt_count),('resolved',1))
        self.assert_zero_dispatch(handle,before,recorded=True)

    def test_population_and_budget_owners_serialize_in_both_orders(self):
        for kind in ('run','attempt'):
            for first in ('population','budget'):
                with self.subTest(kind=kind,first=first):
                    handle,report=self.budget_pass(); identity=uuid4()
                    before=self.footprint(handle)
                    with self.connect(self.runner_dsn) as owner:
                        with self.held(owner,self.tenant):
                            if first=='population':
                                self.populate(owner,handle,report,kind)
                                job=self.start(lambda c,j:self.owned(c,lambda x:self.stop_inside(x,handle,identity)),
                                               dsn=self.runner_dsn)
                            else:
                                pending=self.stop_inside(owner,handle,identity)
                                self.assertIs(type(pending),budget.PendingBudgetStop)
                                job=self.start(lambda c,j:self.owned(c,lambda x:self.populate(x,handle,report,kind)),
                                               dsn=self.runner_dsn)
                            self.blocked(job,owner.info.backend_pid,schedule='budget-'+first+'-'+kind)
                        if first=='population':
                            self.finish(job,error=budget.BudgetUnavailable)
                            self.assertEqual(job.error.__cause__.sqlstate,'PIB01')
                            self.assertEqual(job.error.__cause__.diag.message_primary,
                                             'Fresh budget stop requires an empty current captured pass')
                            self.assertIsNone(self.read_stop(handle,identity))
                            after=self.footprint(handle)
                            self.assertEqual((after['ai_runs'],after['inference_attempts']),
                                             (1,0) if kind=='run' else (0,1))
                            self.assertEqual(after['health'],before['health'])
                        else:
                            self.finish(job,error=psycopg.Error)
                            expected=('PIB01','Budget-stopped pass cannot acquire inference population') if kind=='run' else (
                                'PPI01','Open pass no longer available')
                            self.assertEqual((job.error.sqlstate,job.error.diag.message_primary),expected)
                            self.assertEqual(self.read_stop(handle,identity),replace(pending,replayed=True))
                            self.assert_zero_dispatch(handle,before,recorded=True)

    def test_pending_record_rollback_leaves_no_stop_and_new_intent_is_fresh(self):
        handle,_=self.budget_pass(); identity=uuid4(); before=self.footprint(handle); pending=[]
        def abort(c):
            pending.append(self.stop_inside(c,handle,identity))
            self.assertIs(type(pending[0]),budget.PendingBudgetStop)
            raise AbortBudgetFixture()
        with self.assertRaises(AbortBudgetFixture):self.owned(self.store,abort)
        self.assertEqual(len(pending),1)
        self.assertIsNone(self.read_stop(handle,identity))
        self.assert_zero_dispatch(handle,before)
        self.assertEqual(self.footprint(handle)['raw'],[])
        # Original connection has returned from rollback. This witness does
        # not infer noncommit from a read during a still-uncertain owner.
        new_identity=uuid4(); self.assertNotEqual(new_identity,identity)
        value=self.stop(handle,new_identity)
        self.assert_recorded(handle,new_identity,value)
        with self.assertRaises(budget.BudgetUnavailable):self.read_stop(handle,identity)
        self.assert_zero_dispatch(handle,before,recorded=True)

    def test_lost_actual_commit_ack_reads_and_replays_only_the_original_identity(self):
        handle,_=self.budget_pass(); identity=uuid4(); before=self.footprint(handle); pending=[]
        with self.peer_scope():
            relay=wire.BudgetRelay(handle.tenant_id,handle.card_id,handle.pass_id,self.scope,handle.generation,identity)
            self.peers.append(relay)
            with self.connect(make_conninfo(self.runner_dsn,port=9891)) as conn:
                def record(c):
                    value=self.stop_inside(c,handle,identity);pending.append(value);return value
                with self.assertRaises(psycopg.OperationalError):self.owned(conn,record)
            self.assertEqual(len(pending),1);self.assertTrue(relay.hit.wait(1))
            self.assertEqual(len(relay.commits),1)
            self.assertEqual(relay.selected['ids'],tuple(str(v) for v in
                (handle.tenant_id,handle.card_id,handle.pass_id,self.scope,handle.generation,identity)))
            self.assertEqual((relay.selected['phase'],relay.selected['tag'],relay.selected['ready'],relay.selected['dropped']),
                             ('budget','COMMIT','I',True))
            self.assertTrue(relay.startups and all(r['pg3'] for r in relay.startups))
            self.assertTrue(all(n['server_response_hex']=='4e' for r in relay.startups for n in r['negotiations']))
        self.set_budget_policy('999999')
        recovered=self.read_stop(handle,identity)
        self.assertEqual(recovered,replace(pending[0],replayed=True))
        image=self.budget_image(handle)
        self.assertEqual(self.stop(handle,identity),recovered)
        self.assertEqual(self.budget_image(handle),image)
        with self.assertRaises(budget.BudgetUnavailable):self.stop(handle,uuid4())
        self.assert_zero_dispatch(handle,before,recorded=True)
        print('BUDGET_UNIT '+json.dumps(dict(case='actual_commit_ack_loss',conclusion=str(identity),
            actual_commit=True,exact_read=True,repriced=False,provider_calls=0)),flush=True)

    def test_exact_replay_survives_policy_human_head_and_sealed_raw_cleanup(self):
        handle,_=self.budget_pass(); identity=uuid4(); before=self.footprint(handle)
        value=self.stop(handle,identity); self.assert_recorded(handle,identity,value)
        original=self.budget_image(handle)
        self.set_budget_policy('999999',incoming='17',outgoing='19')
        newer=self.successor(str(handle.card_id));self.assertNotEqual(newer.pass_id,handle.pass_id)
        self.withdraw('u1')
        def human(c):
            fence.enter_security_admission(c,tenant_id=self.tenant)
            self.assertEqual(c.execute("UPDATE spine.cards SET base='triage_review' WHERE tenant_id=%s "
                "AND card_id=%s AND base='understanding' RETURNING base",(self.tenant,handle.card_id)).fetchall(),[('triage_review',)])
            self.ratify(c,str(handle.card_id),actor='fictional-budget-keeper',reason='Fictional human assessment after budget stop.')
        self.owned(self.app,human)
        human_before=self.snapshot(str(handle.card_id))
        self.assertEqual(human_before['card'],('triaged','none','none'))
        self.assertEqual(self.read_stop(handle,identity),replace(value,replayed=True))
        self.assertEqual(self.stop(handle,identity),replace(value,replayed=True))
        self.assertEqual(self.snapshot(str(handle.card_id)),human_before)
        self.assertEqual(self.budget_image(handle),original)
        def missing_source(c):
            budget.read_fictional_budget_stop(c,pass_handle=handle,scope_id=self.scope,conclusion_id=identity)
            self.assertEqual(c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s '
                'RETURNING staging_id',(self.tenant,identity)).fetchall(),[(identity,)])
            return budget.read_fictional_budget_stop(c,pass_handle=handle,scope_id=self.scope,conclusion_id=identity)
        with self.assertRaises(budget.BudgetUnavailable) as caught:self.owned(self.store,missing_source)
        self.assertEqual((caught.exception.__cause__.sqlstate,caught.exception.__cause__.diag.message_primary),
                         ('PIB01','Budget original source unavailable'))
        # The failed owner rolled back its real DELETE; no source is recreated.
        self.assertEqual(self.read_stop(handle,identity),replace(value,replayed=True))
        folded=self.fold_unit();self.assertEqual(folded['quarantined'],0)
        self.assertGreaterEqual(folded['sealed'],1)
        binding=FoldBinding(str(identity),str(handle.card_id),'understand.pipeline_degraded',
                            {'type':'system_job','ref':'understand.pipeline'})
        receipt=self.owned(self.store,lambda c:resolve_fold_receipt(c,tenant_id=self.tenant,binding=binding))
        self.assertEqual(receipt['status'],'sealed')
        def erase(c):
            budget.read_fictional_budget_stop(c,pass_handle=handle,scope_id=self.scope,conclusion_id=identity)
            return c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s RETURNING staging_id',
                             (self.tenant,identity)).fetchall()
        self.assertEqual(self.owned(self.store,erase),[(identity,)])
        self.assertEqual(self.stop(handle,identity),replace(value,replayed=True))
        self.assertEqual(self.budget_image(handle),original)
        retained=self.owned(self.store,lambda c:evidence.read_retained_queue_basis(c,
            pass_handle=handle,scope_id=self.scope,conclusion_id=identity))
        self.assertEqual(retained.basis,value.basis)
        self.assertFalse(retained.recorded_gated_at_u1)
        after=self.footprint(handle)
        self.assertEqual((after['ai_runs'],after['inference_attempts'],after['inference_stage_results']),(0,0,0))
        self.assertEqual(after['health'],before['health']);self.assertEqual(after['card'],human_before['card'])
        self.assertEqual(after['raw'],[])
        self.assertEqual(self.owned(self.store,lambda c:resolve_fold_receipt(c,
            tenant_id=self.tenant,binding=replace(binding,card_id=str(uuid4())))),{'status':'unavailable'})

    def test_identity_scope_role_and_existing_population_cannot_forge_a_stop(self):
        handle,report=self.budget_pass(); identity=uuid4(); before=self.footprint(handle)
        for wrong,expected in ((replace(handle,generation=handle.generation+1),('PIB01','Budget pass identity unavailable')),
                               (replace(handle,pass_id=uuid4()),('PIQ01','Queue pass is unavailable'))):
            with self.subTest(identity=wrong.pass_id,generation=wrong.generation):
                with self.assertRaises((budget.BudgetUnavailable,psycopg.Error)) as caught:self.stop(wrong,identity)
                origin=caught.exception.__cause__ if isinstance(caught.exception,budget.BudgetUnavailable) else caught.exception
                self.assertEqual((origin.sqlstate,origin.diag.message_primary),expected)
        for scope in (uuid4(),):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.stop(handle,identity,scope=scope)
        with self.connect(make_conninfo(self.runner_dsn,user='attempt_fixture_other',password='fictional-attempt-other')) as other:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.stop(handle,identity,conn=other)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.stop(handle,identity,conn=self.app)
        wrong_tenant=self.new_tenant(covered=True)
        with self.assertRaises(TenantContextError) as caught:
            self.owned(self.store,lambda c:self.stop_inside(c,handle,identity),tenant=wrong_tenant)
        self.assertEqual(str(caught.exception),'This caller does not own an active transaction for the requested tenant.')
        self.assert_zero_dispatch(handle,before)
        for privilege in ('INSERT','UPDATE','DELETE','TRUNCATE'):
            self.assertEqual(self.store.execute('SELECT has_table_privilege(current_user,%s,%s)',
                ('spine.inference_pass_queue_basis',privilege)).fetchone(),(False,))
        self.owned(self.store,lambda c:self.populate(c,handle,report,'run'))
        with self.assertRaises(budget.BudgetUnavailable) as caught:self.stop(handle,identity)
        self.assertEqual(caught.exception.__cause__.sqlstate,'PIB01')
        self.assertIsNone(self.read_stop(handle,identity))


def load_tests(loader, tests, pattern):
    import unittest
    return unittest.TestSuite(BudgetContracts(name) for name in METHODS)
