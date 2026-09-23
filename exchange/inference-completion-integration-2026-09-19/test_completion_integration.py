"""Twelve fictional completion/orchestration contracts; preparation, not a pass.

The actual selected worker/walk/pipeline/capture/pass store run whole. Only the
explicit model callable is scripted. Inherited suites are not selected.
"""
from contextlib import contextmanager
import sys
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
import appeal_security_fence as fence
import machine_journey_fixture as machine
import ratification_fixture_v3 as human
from packages.spine import tenancy, walk, worker
from packages.spine.store import anchor, fold
from packages.spine.understand import client, contracts, pass_basis, pipeline, prompts, provider, router, runs
from packages.spine.understand.health_store import DbProviderHealth

NOW, ENTITY = human.NOW, human.ENTITY
COMPLETED, DEGRADED = 'understand.pipeline_completed', 'understand.pipeline_degraded'
TEXT = 'The fictional entrance is obstructed.'
LATER = 'Fictional content added after this pass captured its inputs.'
NEW_LEAF, NEW_NODE = 'access.later_fixture', 'orchestration-later-space'
_CONFIG = None
METHODS = (
    'test_worker_commits_capture_before_provider_and_drafts_exactly_once',
    'test_early_and_sticky_returns_preserve_the_exact_committed_pass_map',
    'test_changed_sources_keep_captured_wire_and_parser_but_forbid_machine_tail',
    'test_partial_persistence_error_lands_current_pass_with_only_committed_refs',
    'test_superseded_deadline_error_and_final_cannot_change_new_head_card',
    'test_current_completed_recovery_is_advance_only_without_provider_or_draft',
    'test_new_head_excludes_old_completed_recovery_and_old_tail',
    'test_legacy_null_recording_cannot_authorize_effects_after_retained_start',
    'test_deferred_final_failure_does_not_repurpose_the_conclusion_identity',
    'test_controlled_capture_unavailable_commits_head_and_human_error_without_call',
    'test_committed_transport_failure_keeps_refusal_union_and_partial_usage',
    'test_completed_positive_refusal_is_gated_and_recorded_as_abstention',
)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-integrated-ratification')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9875 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only exact fictional loopback 9875 credentials.')
    _CONFIG = admin_dsn, app_dsn
    human._CONFIG = _CONFIG  # Explicit test-fixture configuration, not a product override.


class FictionalCall(machine.ScriptedCall):
    def __init__(self, release, *, callback=None, not_campus=False, leaf='access.entrance'):
        super().__init__(release, not_campus=not_campus)
        self.callback, self.leaf, self.errors = callback, leaf, []

    def __call__(self, step, prompt, on_progress):
        try:
            result = super().__call__(step, prompt, on_progress)
            if self.callback is not None:
                self.callback(step, prompt, on_progress)
            output = dict(result.output)
            if step == 'u2': output['leaf'] = self.leaf
            if step == 'u3':
                output['candidates'] = [{'entity_ref': ENTITY, 'rank': 1, 'score': .99}]
            if step == 'u8': output['affected_entities'] = [ENTITY]
            return result._replace(output=output)
        except BaseException as exc:
            self.errors.append(exc)
            raise


class CompletionCall(FictionalCall):
    """Intentional outcomes at the explicit fictional call seam, not callbacks.

    The underlying fixture still records calls/threads/prompts and rejects its
    own callback failures. Expected ProviderStreamError is raised outside that
    error tracker; parser, completion consumer and storage remain actual code.
    """
    def __init__(self, release, *, failing):
        super().__init__(release)
        self.failing = failing
        self.target = 'u4' if failing else 'u1'
        self.observation = client.WireObservation(client.ObservationFacts(
            protocol='openai_compat', frame_count=3, stream_bytes=140,
            terminal_seen=not failing, http_status=200,
            exit_code='provider_error' if failing else 'complete',
            error_code='api_error' if failing else None,
            identity_count=0, empty_identity_count=0, invalid_identity_count=0,
            identity_overflow=False, conflicting_identity_kinds=(),
            refusal_signals=('openai_delta_refusal',), tokens_in=17,
            tokens_out=None if failing else 4, invalid_usage_fields=(),
            overflow_usage_fields=(), answer_chars=0), ())

    def __call__(self, step, prompt, on_progress):
        result = super().__call__(step, prompt, on_progress)
        if step != self.target:
            return result
        if self.failing:
            raise client.ProviderStreamError('api_error', observation=self.observation)
        # Deliberately positive JSON plus refusal facts. The actual consumer
        # must refuse this contradiction before it becomes a positive claim.
        return client.CallResult(result.output, 17, 4, None, self.observation)


class PassOrchestrationContracts(human.RatificationIntegrationContracts):
    def setUp(self):
        if _CONFIG is None or human._CONFIG != _CONFIG:
            raise RuntimeError('Use the reviewed finite launcher.')
        super().setUp()
        self.taxonomy = 'orchestration-taxonomy/' + self.tenant
        self.source_dsn = make_conninfo(self.app_dsn, user='orchestration_source',
                                       password='fictional-orchestration-source')
        self.scripts, self.observations, self.on_pipeline_return = [], None, None
        self.addCleanup(self.join_scripts)
        self.owned(self.admin, lambda c: c.execute('INSERT INTO spine.releases '
            '(release_id,kind,ratified_by,ratified_at,note) VALUES '
            "(%s,'taxonomy','fictional orchestration fixture','2026-09-19','fictional only')",
            (self.taxonomy,)))
        self.owned(self.admin, lambda c: c.execute('INSERT INTO spine.taxonomy_leaves '
            "(release_id,leaf,family,routing) VALUES (%s,'access.entrance','access',true),"
            "(%s,'unknown','unknown',false)", (self.taxonomy, self.taxonomy)))
        self.assertIs(walk.run_pipeline, pipeline.run_pipeline)
        self.assertIs(pipeline.record_step, runs.record_step)
        self.assertIs(pipeline.capture_pass_inputs, prompts.capture_pass_inputs)
        self.assertIs(worker.pass_basis, pass_basis)
        self.assertIs(runs.CLAIM_TYPES, contracts.CLAIM_TYPES)
        self.budgets, self.breaker = dict(pipeline.BUDGETS), dict(pipeline.BREAKER)
        with self.connect(self.source_dsn) as source:
            self.assertEqual(source.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
                'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
                ('orchestration_source',False,False,False,False,False))
            self.assertEqual(source.execute('SELECT count(*) FROM pg_roles WHERE '
                "(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,'MEMBER')").fetchone(),(0,))
        for table in ('understanding_pass_heads','understanding_passes','understanding_pass_conclusions'):
            self.assertEqual(self.app.execute('SELECT relrowsecurity,relforcerowsecurity,'
                "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE oid=%s::regclass",
                ('spine.'+table,)).fetchone(), (True, True, False))

    def join_scripts(self):
        for script in self.scripts:
            script.cancel.set()
            for thread in script.threads:
                thread.join(3)
                self.assertFalse(thread.is_alive(), 'Owned fictional provider thread survived cleanup.')
            self.assertEqual(script.errors, [], 'A fixture provider callback failed: '+repr(script.errors))
        self.assertEqual(pipeline.BUDGETS, self.budgets)
        self.assertEqual(pipeline.BREAKER, self.breaker)

    def new_card(self):
        card = self.card(base='received')
        report = self.owned(self.app, lambda c: c.execute('INSERT INTO spine.reports '
            '(tenant_id,card_id,source_channel,verification_tier,intake_priority,content_text,provenance) '
            "VALUES(%s,%s,'operator_console','operator','normal',%s,%s) RETURNING report_id",
            (self.tenant, card, TEXT, Jsonb({'source':'fictional orchestration fixture'}))).fetchone()[0])
        return card, 'report:'+str(report)

    def scripted(self, **kwargs):
        result = FictionalCall(self.release_id, **kwargs)
        self.scripts.append(result)
        return result

    def health(self):
        return DbProviderHealth(lambda: self.connect(self.app_dsn),
                                provider='fictional-orchestration/'+self.tenant)

    @contextmanager
    def observed_pass(self):
        # Observe actual objects/returns; never replace a callable or its result.
        records = {'start': [], 'pipeline': [], 'walk': [], 'final': [], 'landed': [],
                   'parsed': [], 'forbidden': [], 'deadline_return': threading.Event()}
        forbidden = {f.__code__ for f in (worker.beat, worker.main, worker.run_forever,
            worker._dispatch, worker._seal, worker.assemble_understanding,
            fold.fold_staging, anchor.checkpoint_card, anchor.checkpoint_tenant,
            router.build_call, provider.make_anthropic_call, provider.make_openai_compat_call,
            client.stream_call)}
        previous, previous_thread = sys.getprofile(), threading.getprofile()
        self.assertIsNone(previous); self.assertIsNone(previous_thread)
        def observe(frame, event, value):
            code = frame.f_code
            if event == 'call' and code in forbidden:
                records['forbidden'].append(code.co_name)
                raise AssertionError('Outside selected orchestration: '+code.co_name)
            if event == 'call' and code is pipeline._seal_pipeline.__code__:
                state = frame.f_locals.get('state')
                records['final'].append((frame.f_locals['literal'],
                    None if state is None else state.conclusion_id,
                    {} if state is None else dict(state.run_refs)))
            if event != 'return': return
            if code is pipeline._start_pass.__code__:
                state = frame.f_locals['state']
                if state.handle is not None: records['start'].append(state)
            elif code is pipeline.run_pipeline.__code__ and isinstance(value, dict):
                records['pipeline'].append(value)
                if self.on_pipeline_return is not None: self.on_pipeline_return(value)
            elif code is walk.understand_route_and_draft.__code__ and isinstance(value, dict):
                records['walk'].append(value)
            elif code is pipeline._seal.__code__ and isinstance(value, tuple):
                records['parsed'].append((frame.f_locals['step'], value[0], value[1],
                                          dict(frame.f_locals['leaves'])))
            elif code is pipeline._land_the_card.__code__:
                records['landed'].append(value)
                records['deadline_return'].set()
        self.observations = records
        sys.setprofile(observe); threading.setprofile(observe)
        try:
            yield records
        finally:
            sys.setprofile(previous); threading.setprofile(previous_thread)
            self.assertEqual(records['forbidden'], [])

    def invoke(self, card, script, *, public=True, dsn=None, capture=True, taxonomy=None):
        args = dict(tenant_id=self.tenant, card_id=card, call=script, prompts={}, input_refs=[],
            model_for=lambda _: machine.MODEL, taxonomy_release=taxonomy or self.taxonomy,
            persistence_dsn=dsn or make_conninfo(self.app_dsn, application_name='orchestration-owner'),
            health=self.health(), graph_release=self.release_id, capture_inputs=capture)
        if public:
            return walk.understand_route_and_draft(self.legacy, **args,
                calendar_window='business_hours', now=NOW)
        return pipeline.run_pipeline(self.legacy, **args)

    def basis(self, card):
        return self.owned(self.app, lambda c: pass_basis.read_current_pass_basis(
            c, tenant_id=UUID(self.tenant), card_id=UUID(card)))

    def other_worker(self, bundle):
        with self.connect(self.app_dsn) as other:
            other.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
            return worker._understand(other,tenant_id=self.tenant,understanding=bundle,
                                      now=NOW,draft_dsn=self.app_dsn)

    def snapshot(self, card):
        def read(c):
            return {
                'card': c.execute('SELECT base,resolve,protect FROM spine.cards WHERE tenant_id=%s '
                                 'AND card_id=%s', (self.tenant,card)).fetchone(),
                'head': c.execute('SELECT generation,pass_id FROM spine.understanding_pass_heads '
                                 'WHERE tenant_id=%s AND card_id=%s',(self.tenant,card)).fetchone(),
                'conclusions': c.execute('SELECT pass_id,staging_id,literal,run_refs,route FROM '
                    'spine.understanding_pass_conclusions WHERE tenant_id=%s AND card_id=%s '
                    'ORDER BY staging_seq',(self.tenant,card)).fetchall(),
                'runs': c.execute('SELECT run_id,step,understanding_pass_id,source_refs,output FROM '
                    'spine.ai_runs WHERE tenant_id=%s AND card_id=%s ORDER BY step,run_id',
                    (self.tenant,card)).fetchall(),
                'staged': c.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                    'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq',(self.tenant,card)).fetchall(),
                'tail_counts': tuple(c.execute('SELECT count(*) FROM spine.'+table+
                    ' WHERE tenant_id=%s AND card_id=%s',(self.tenant,card)).fetchone()[0]
                    for table in ('impact_snapshots','audiences','notices','approvals'))}
        return self.owned(self.app, read)

    def assert_map(self, card, result, refs):
        state = self.snapshot(card)
        handle = result['pass_handle']
        self.assertIsInstance(handle, pass_basis.PassHandle)
        self.assertEqual(state['head'], (handle.generation, handle.pass_id))
        actual = {step:str(run) for run,step,pass_id,_,_ in state['runs'] if pass_id==handle.pass_id}
        self.assertEqual(actual, result['run_refs'])
        self.assertEqual(set(result['claims']), set(actual))
        self.assertTrue(all(source_refs==refs for _,_,pid,source_refs,_ in state['runs'] if pid==handle.pass_id))
        conclusion = next(row for row in state['conclusions'] if row[0]==handle.pass_id)
        self.assertEqual((conclusion[1],conclusion[3],conclusion[4]),
                         (result['conclusion_id'],actual,result['route']))
        self.assertTrue(result['current'])
        self.assertEqual(result['source_status'],'current')
        if self.observations['walk']:
            self.assertIs(result['run_refs'], self.observations['pipeline'][-1]['run_refs'])
            self.assertIs(result['claims'], self.observations['pipeline'][-1]['claims'])
        return state

    def successor(self, card):
        # Real competing start commits independently; no fabricated handle or lease claim.
        with self.connect(self.app_dsn) as conn:
            def start(c):
                captured = prompts.capture_pass_inputs(c, tenant_id=UUID(self.tenant),
                    card_id=UUID(card), taxonomy_release=self.taxonomy)
                return pass_basis.begin_pass(c, tenant_id=UUID(self.tenant), card_id=UUID(card), captured=captured)
            return self.owned(conn, start)

    def wait_for_deadline(self, script, on_progress):
        deadline = time.monotonic()+12
        while not self.observations['deadline_return'].wait(.025):
            on_progress()
            if script.cancel.is_set() or time.monotonic()>deadline:
                raise AssertionError('Actual deadline owner did not finish within the fixture bound.')

    def tail(self, card, result, *, legacy=False):
        return walk._finish_machine_tail_owned(self.legacy, tenant_id=self.tenant, card_id=card,
            claims=result['claims'], u2_run_id=result['run_refs']['u2'], persistence_dsn=self.app_dsn,
            calendar_window='business_hours', now=NOW,
            pass_handle=None if legacy else result['pass_handle'],
            conclusion_id=None if legacy else result['conclusion_id'], run_refs=result['run_refs'])

    def test_worker_commits_capture_before_provider_and_drafts_exactly_once(self):
        card, report = self.new_card()
        provider_observations = []
        def probe(step, prompt, progress):
            if step!='u1': return
            with self.connect(make_conninfo(self.app_dsn,
                    options='-c statement_timeout=2000 -c lock_timeout=1000')) as c:
                def check(owned):
                    # Actual independent X admission + card lock would block if the
                    # caller still retained its capture owner across the model call.
                    fence.enter_security_admission(owned, tenant_id=self.tenant)
                    base = owned.execute('SELECT base FROM spine.cards WHERE tenant_id=%s '
                        'AND card_id=%s FOR UPDATE NOWAIT',(self.tenant,card)).fetchone()[0]
                    row = owned.execute('SELECT h.generation,h.pass_id,p.capture_id,p.basis FROM '
                        'spine.understanding_pass_heads h JOIN spine.understanding_passes p USING '
                        '(tenant_id,card_id,pass_id) WHERE h.tenant_id=%s AND h.card_id=%s',
                        (self.tenant,card)).fetchone()
                    self.assertEqual(base,'understanding'); self.assertEqual(row[0],1)
                    self.assertIsNotNone(row[2]); self.assertEqual(row[3]['reports'][0][0],report[7:])
                    provider_observations.append((base,row[1]))
                self.owned(c,check)
        script = self.scripted(callback=probe)
        self.assertEqual(worker._pending_cards(self.legacy,tenant_id=self.tenant,limit=10,capture_inputs=True),
                         [(card,[])])
        self.assertEqual(worker._pending_cards(self.legacy,tenant_id=self.tenant,limit=10),[(card,[report])])
        bundle = worker.Understanding(script,prompts.prompts_for,lambda _:machine.MODEL,self.taxonomy,
            lambda _: 'business_hours',self.health(),None,True)
        interposition=[]
        def try_recovery_before_tail(result):
            self.assertEqual(self.snapshot(card)['card'][0],'understanding')
            self.assertEqual(len(self.snapshot(card)['conclusions']),1)
            self.assertGreater(self.observer.execute("SELECT count(*) FROM pg_locks WHERE pid=%s "
                "AND locktype='advisory' AND granted",(self.legacy.info.backend_pid,)).fetchone()[0],0)
            calls=list(script.calls)
            interposition.append(self.other_worker(bundle))
            self.assertEqual(script.calls,calls)
        self.on_pipeline_return=try_recovery_before_tail
        with self.observed_pass() as observed:
            out = worker._understand(self.legacy,tenant_id=self.tenant,understanding=bundle,
                                     now=NOW,draft_dsn=self.app_dsn)
        self.assertEqual(out,dict(understood=1,recovered=0,drafted=1,to_a_human=0,failures=[]))
        self.on_pipeline_return=None
        self.assertEqual(interposition,[dict(understood=0,recovered=0,drafted=0,to_a_human=0,failures=[])])
        walked = observed['walk'][0]
        state = self.assert_map(card,walked,[report])
        self.assertEqual(provider_observations,[('understanding',walked['pass_handle'].pass_id)])
        self.assertEqual(state['card'],('active','owner_assigned','impact_assessing'))
        self.assertEqual(state['tail_counts'],(1,1,1,0))
        self.assertCountEqual(script.calls,machine.DISPATCHED)
        with self.observed_pass() as repeat:
            again = worker._understand(self.legacy,tenant_id=self.tenant,understanding=bundle,
                                       now=NOW,draft_dsn=self.app_dsn)
        self.assertEqual(again,dict(understood=0,recovered=0,drafted=0,to_a_human=0,failures=[]))
        self.assertEqual(repeat['pipeline'],[]); self.assertEqual(self.snapshot(card),state)
        self.assertEqual(self.legacy.info.transaction_status,TransactionStatus.IDLE)

    def test_early_and_sticky_returns_preserve_the_exact_committed_pass_map(self):
        for mode in ('gated','sticky','spend'):
            with self.subTest(mode=mode):
                card, report = self.new_card()
                script = self.scripted(not_campus=mode=='gated')
                if mode=='sticky':
                    script.callback=lambda step,prompt,progress: self.wait_for_deadline(script,progress) if step=='u1' else None
                if mode=='spend':
                    # Real immutable, NULL-associated historical run exceeds the
                    # existing $200 meter; neither policy nor clock is replaced.
                    self.owned(self.app,lambda c:runs.record_step(c,tenant_id=self.tenant,card_id=card,
                        step='u1',model_id=machine.MODEL[0],model_version=machine.MODEL[1],prompt='Fictional spend fixture.',
                        input_refs=[report],source_refs=[report],tokens_in=100_000_000,tokens_out=1,
                        response={'rationale':'Fictional historical usage.','confidence':.99,
                            'campus_relevant':True,'emergency_like':False,'person_implicating':False},
                        leaves={'access.entrance':True,'unknown':False}))
                with self.observed_pass() as observed: result=self.invoke(card,script)
                state=self.assert_map(card,result,[report])
                self.assertEqual(state['card'],('triage_review','none','none'))
                self.assertEqual(state['tail_counts'],(0,0,0,0))
                self.assertIsNone(result['draft']); self.assertIsNone(result['outcome'])
                self.assertEqual(result['landed'],mode=='sticky')
                self.assertEqual(result['route'],'continue' if mode=='sticky' else 'triage_review')
                self.assertCountEqual(script.calls,('u1',) if mode=='gated' else (() if mode=='spend' else machine.DISPATCHED))
                self.assertEqual(len(result['run_refs']),1 if mode=='gated' else 8)
                if mode=='sticky': self.assertEqual(observed['landed'],[True])
                if mode=='spend': self.assertTrue(all(c.cause=='spend_ceiling' for c in result['claims'].values()))

    def test_changed_sources_keep_captured_wire_and_parser_but_forbid_machine_tail(self):
        for mode in ('report','taxonomy','graph','new_leaf_parse'):
            with self.subTest(mode=mode):
                card,report=self.new_card()
                later=LATER+" ("+mode+")."
                def mutate(step,prompt,progress):
                    if step!='u1': return
                    with self.connect(self.source_dsn) as c:
                        def write(owned):
                            fence.enter_source_write(owned,tenant_id=self.tenant)
                            if mode=='report':
                                owned.execute('UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s AND report_id=%s',
                                              (later,self.tenant,report[7:]))
                            elif mode=='graph':
                                owned.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,'
                                    'node_id,node_type,label,epistemic_class,provenance) VALUES '
                                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s)",
                                    (self.tenant,self.release_id,human.ONTOLOGY,NEW_NODE,later,Jsonb({'source':'fictional mutation'})))
                            else:
                                owned.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) '
                                              "VALUES(%s,%s,'access',true)",(self.taxonomy,NEW_LEAF))
                        self.owned(c,write)
                script=self.scripted(callback=mutate,leaf=NEW_LEAF if mode=='new_leaf_parse' else 'access.entrance')
                with self.observed_pass() as observed:
                    if mode=='new_leaf_parse':
                        result=self.invoke(card,script)
                        self.assertIsInstance(result['claims']['u2'],contracts.Abstained)
                        self.assertEqual(result['route'],'triage_review')
                    else:
                        with self.assertRaises(pipeline.PassBasisUnavailable): self.invoke(card,script)
                self.assertCountEqual(script.calls,machine.DISPATCHED)
                self.assertTrue(all(TEXT in p.user and later not in p.user for p in script.seen_prompts))
                if mode=='graph': self.assertTrue(all(NEW_NODE not in p.user for p in script.seen_prompts))
                self.assertTrue(all(NEW_LEAF not in leaves for _,_,_,leaves in observed['parsed']))
                state=self.snapshot(card)
                self.assertEqual(state['card'],('triage_review','none','none'))
                self.assertEqual(state['tail_counts'],(0,0,0,0))
                self.assertEqual(len(state['conclusions']),1)
                self.assertTrue(all(refs==[report] for _,_,_,refs,_ in state['runs']))
                self.assertFalse(any(literal=='route.resolved' for _,literal,_ in state['staged']))
                # Each subcase gets independent vocabulary identities, so a
                # later mutation is genuinely new rather than ON CONFLICT noise.
                if mode in ('taxonomy','new_leaf_parse'):
                    self.taxonomy='orchestration-taxonomy/'+str(uuid4())
                    self.owned(self.admin,lambda c:c.execute('INSERT INTO spine.releases '
                        "(release_id,kind,ratified_by,ratified_at) VALUES(%s,'taxonomy','fictional fixture','2026-09-19')",(self.taxonomy,)))
                    self.owned(self.admin,lambda c:c.execute('INSERT INTO spine.taxonomy_leaves '
                        "(release_id,leaf,family,routing) VALUES(%s,'access.entrance','access',true),(%s,'unknown','unknown',false)",
                        (self.taxonomy,self.taxonomy)))

    def test_partial_persistence_error_lands_current_pass_with_only_committed_refs(self):
        card,report=self.new_card();script=self.scripted()
        with self.observed_pass() as observed:
            with self.assertRaises(psycopg.Error) as caught:
                self.invoke(card,script,dsn=make_conninfo(self.app_dsn,application_name='orchestration-u2-fault'))
        self.assertEqual(caught.exception.sqlstate,'PX981')
        state=self.snapshot(card); actual=observed['start'][0]
        self.assertEqual(state['card'],('triage_review','none','none'))
        self.assertEqual([(step,pid,refs) for _,step,pid,refs,_ in state['runs']],
                         [('u1',actual.handle.pass_id,[report])])
        self.assertEqual(state['conclusions'][0][3],{'u1':str(state['runs'][0][0])})
        self.assertEqual(state['conclusions'][0][1],actual.conclusion_id)
        self.assertEqual(state['conclusions'][0][2],DEGRADED)
        self.assertEqual(state['tail_counts'],(0,0,0,0))
        self.assertEqual(len(observed['final']),1)
        self.assertTrue(any(body.get('build_failed')==type(caught.exception).__name__ for _,_,body in state['staged']))

    def test_superseded_deadline_error_and_final_cannot_change_new_head_card(self):
        for mode in ('deadline','error','final'):
            with self.subTest(mode=mode):
                card,report=self.new_card(); newer=[]
                script=self.scripted()
                def supersede(step,prompt,progress):
                    if step!='u1': return
                    newer.append(self.successor(card))
                    if mode=='deadline': self.wait_for_deadline(script,progress)
                script.callback=supersede
                dsn=make_conninfo(self.app_dsn,application_name='orchestration-u2-fault' if mode=='error' else 'orchestration-owner')
                with self.observed_pass() as observed:
                    if mode=='error':
                        with self.assertRaises(psycopg.Error) as caught: self.invoke(card,script,dsn=dsn)
                        self.assertEqual(caught.exception.sqlstate,'PX981')
                    else:
                        with self.assertRaises(pipeline.PassBasisUnavailable): self.invoke(card,script,dsn=dsn)
                state=self.snapshot(card);old=observed['start'][0]
                self.assertEqual(len(newer),1);self.assertEqual(newer[0].generation,old.handle.generation+1)
                self.assertEqual(state['head'],(newer[0].generation,newer[0].pass_id))
                self.assertEqual(state['card'],('understanding','none','none'))
                self.assertEqual(state['tail_counts'],(0,0,0,0))
                self.assertEqual(len(state['conclusions']),1)
                self.assertEqual(state['conclusions'][0][0],old.handle.pass_id)
                self.assertTrue(all(pid==old.handle.pass_id for _,_,pid,_,_ in state['runs']))
                self.assertFalse(any(literal in ('understand.card_landed','route.resolved') for _,literal,_ in state['staged']))
                self.assertEqual(self.basis(card).status,'incomplete')
                if mode=='deadline': self.assertEqual(observed['landed'],[False])
                if mode!='error': self.assertFalse(observed['pipeline'][0]['current'])

    def test_current_completed_recovery_is_advance_only_without_provider_or_draft(self):
        card,report=self.new_card();script=self.scripted()
        bundle=worker.Understanding(script,prompts.prompts_for,lambda _:machine.MODEL,self.taxonomy,
                                   lambda _:'business_hours',self.health(),None,True)
        # One genuine owning session retains its lease after the actual
        # conclusion commits. A second real worker must defer without failure.
        with pipeline._card_lease(self.legacy,self.tenant,card):
            with self.observed_pass(): result=self.invoke(card,script,public=False)
            before=self.assert_map(card,result,[report]);self.assertEqual(before['card'][0],'understanding')
            calls=list(script.calls)
            self.assertEqual(self.other_worker(bundle),
                             dict(understood=0,recovered=0,drafted=0,to_a_human=0,failures=[]))
            self.assertEqual(script.calls,calls);self.assertEqual(self.snapshot(card),before)
        with self.observed_pass() as observed:
            out=worker._understand(self.legacy,tenant_id=self.tenant,understanding=bundle,now=NOW,draft_dsn=self.app_dsn)
        self.assertEqual(out,dict(understood=0,recovered=1,drafted=0,to_a_human=0,failures=[]))
        after=self.snapshot(card)
        self.assertEqual(after,{**before,'card':('triaged','none','none')})
        self.assertEqual(observed['pipeline'],[]);self.assertEqual(observed['walk'],[])
        self.assertCountEqual(script.calls,machine.DISPATCHED)

    def test_new_head_excludes_old_completed_recovery_and_old_tail(self):
        card,report=self.new_card();script=self.scripted()
        with self.observed_pass(): old=self.invoke(card,script,public=False)
        self.assert_map(card,old,[report]);newer=self.successor(card);before=self.snapshot(card)
        with self.observed_pass():
            recovered=worker._recover_sealed_strand_owned(self.legacy,tenant_id=self.tenant,card_id=card,draft_dsn=self.app_dsn)
            with self.assertRaises(pipeline.PassBasisUnavailable): self.tail(card,old)
        self.assertFalse(recovered);self.assertEqual(self.snapshot(card),before)
        self.assertEqual(before['head'],(newer.generation,newer.pass_id))
        self.assertEqual(self.basis(card).status,'incomplete')

    def test_legacy_null_recording_cannot_authorize_effects_after_retained_start(self):
        card,report=self.new_card();script=self.scripted()
        with self.observed_pass(): result=self.invoke(card,script,public=False)
        legacy_id=self.owned(self.app,lambda c:runs.record_step(c,tenant_id=self.tenant,card_id=card,
            step='u2',model_id=machine.MODEL[0],model_version=machine.MODEL[1],prompt='Fictional legacy claim.',
            input_refs=[report],source_refs=[report],response={'leaf':'access.entrance','confidence':.99,'rationale':'Fictional legacy.'},
            leaves={'access.entrance':True,'unknown':False}))[0]
        before=self.snapshot(card)
        self.assertIsNone(next(pid for identity,_,pid,_,_ in before['runs'] if str(identity)==legacy_id))
        self.assertNotIn(legacy_id,result['run_refs'].values())
        with self.observed_pass():
            with self.assertRaises(pipeline.PassBasisUnavailable):
                pipeline.enter_understanding(self.legacy,tenant_id=self.tenant,card_id=card,persistence_dsn=self.app_dsn)
            with self.assertRaises(pipeline.PassBasisUnavailable): self.tail(card,result,legacy=True)
            # Complete legacy prompt set reaches the actual head refusal rather
            # than failing earlier because this test omitted a prompt.
            with self.assertRaises(pipeline.PassBasisUnavailable):
                pipeline.run_pipeline(self.legacy,tenant_id=self.tenant,card_id=card,call=script,
                    prompts={s:'Fictional legacy prompt.' for round_ in pipeline.ROUNDS for s in round_},
                    input_refs=[report],model_for=lambda _:machine.MODEL,taxonomy_release=self.taxonomy,
                    graph_release=self.release_id,persistence_dsn=self.app_dsn,health=self.health())
        self.assertEqual(self.snapshot(card),before)
        self.assertCountEqual(script.calls,machine.DISPATCHED)

    def test_deferred_final_failure_does_not_repurpose_the_conclusion_identity(self):
        card,report=self.new_card();script=self.scripted()
        with self.observed_pass() as observed:
            with self.assertRaises(psycopg.Error) as caught:
                self.invoke(card,script,dsn=make_conninfo(self.app_dsn,application_name='orchestration-final-fault'))
        self.assertEqual(caught.exception.sqlstate,'PX982')
        state=self.snapshot(card);actual=observed['start'][0]
        self.assertEqual(state['card'],('understanding','none','none'))
        self.assertEqual(state['conclusions'],[])
        self.assertEqual(state['tail_counts'],(0,0,0,0))
        self.assertEqual(len(state['runs']),8)
        self.assertTrue(all(pid==actual.handle.pass_id and refs==[report] for _,_,pid,refs,_ in state['runs']))
        self.assertFalse(any(literal in (COMPLETED,DEGRADED) for _,literal,_ in state['staged']))
        self.assertEqual(observed['final'],[(COMPLETED,actual.conclusion_id,dict(actual.run_refs))])
        self.assertIsNotNone(actual.conclusion_intent)
        self.assertIsNone(actual.final);self.assertEqual(self.basis(card).status,'incomplete')
        # This is an actual deferred COMMIT refusal, not a simulated lost reply.

    def test_controlled_capture_unavailable_commits_head_and_human_error_without_call(self):
        card,report=self.new_card();script=self.scripted()
        with self.observed_pass() as observed:
            with self.assertRaises(prompts.PassInputsUnavailable):
                self.invoke(card,script,taxonomy='fictional-release-that-does-not-exist')
        state=self.snapshot(card);actual=observed['start'][0]
        self.assertEqual(script.calls,[]);self.assertEqual(state['runs'],[])
        self.assertEqual(state['head'],(actual.handle.generation,actual.handle.pass_id))
        self.assertIsNone(actual.captured)
        self.assertEqual(state['card'],('triage_review','none','none'))
        self.assertEqual(state['conclusions'],[(actual.handle.pass_id,actual.conclusion_id,DEGRADED,{},'triage_review')])
        self.assertEqual(state['tail_counts'],(0,0,0,0))
        self.assertTrue(any(body.get('build_failed')=='PassInputsUnavailable' for _,_,body in state['staged']))


    def completion_evidence(self, card, result, step):
        def read(c):
            conclusions = c.execute('SELECT p.staging_id,p.literal,p.route,p.run_refs,e.payload '
                'FROM spine.understanding_pass_conclusions p JOIN spine.event_staging e '
                'ON e.tenant_id=p.tenant_id AND e.staging_id=p.staging_id '
                'WHERE p.tenant_id=%s AND p.card_id=%s AND p.pass_id=%s',
                (self.tenant,card,result['pass_handle'].pass_id)).fetchall()
            rows = c.execute('SELECT run_id,understanding_pass_id,source_refs,output,tokens_in,tokens_out,'
                'tokens_estimated,provider,model_served FROM spine.ai_runs '
                'WHERE tenant_id=%s AND card_id=%s AND step=%s AND understanding_pass_id=%s',
                (self.tenant,card,step,result['pass_handle'].pass_id)).fetchall()
            events = c.execute('SELECT literal,payload FROM spine.event_staging '
                "WHERE tenant_id=%s AND card_id=%s AND payload->>'ai_run_id'=%s",
                (self.tenant,card,result['run_refs'][step])).fetchall()
            return conclusions,rows,events
        # Fresh typed owner after the real pipeline returns: these are committed
        # rows, not in-memory result proxies or uncommitted provider callbacks.
        conclusions,rows,events = self.owned(self.app,read)
        self.assertEqual(len(conclusions),1);self.assertEqual(len(rows),1)
        self.assertEqual(len(events),1)
        conclusion,row,event = conclusions[0],rows[0],events[0]
        self.assertEqual(conclusion[:4],(result['conclusion_id'],DEGRADED,'triage_review',result['run_refs']))
        self.assertEqual((str(row[0]),row[1]),(result['run_refs'][step],result['pass_handle'].pass_id))
        self.assertEqual(event[0],'understand.abstained')
        self.assertEqual(event[1]['_actor'],{'type':'ai_run','ref':result['run_refs'][step]})
        return conclusion[4],row,event[1]

    def test_committed_transport_failure_keeps_refusal_union_and_partial_usage(self):
        card,report=self.new_card()
        script=CompletionCall(self.release_id,failing=True);self.scripts.append(script)
        with self.observed_pass() as observed: result=self.invoke(card,script)
        self.assertEqual(len(observed['pipeline']),1)
        completed=observed['pipeline'][0]
        self.assertEqual(completed['pass_handle'],result['pass_handle'])
        self.assertEqual(completed['conclusion_id'],result['conclusion_id'])
        state=self.assert_map(card,result,[report])
        self.assertCountEqual(script.calls,machine.DISPATCHED)
        self.assertEqual(len(result['run_refs']),8)
        self.assertEqual(completed['degraded'],['u4'])
        self.assertEqual(completed['causes'],['refusal','transport_error'])
        self.assertIsInstance(result['claims']['u4'],contracts.Abstained)
        self.assertEqual((result['claims']['u4'].cause,result['claims']['u4'].failure_kind),
                         ('transport_error','api_error'))
        self.assertEqual(state['card'],('triage_review','none','none'))
        self.assertEqual(state['tail_counts'],(0,0,0,0))
        self.assertIsNone(result['draft']);self.assertIsNone(result['outcome'])
        payload,row,event=self.completion_evidence(card,result,'u4')
        self.assertEqual(payload['cause'],['refusal','transport_error'])
        self.assertEqual(payload['steps_degraded'],['u4'])
        self.assertEqual((payload['gated_at_u1'],payload['needs_operator']),(False,True))
        self.assertEqual(row[2],[report])
        self.assertEqual((row[3]['abstained'],row[3]['cause'],row[3]['failure_kind']),
                         (True,'transport_error','api_error'))
        self.assertEqual(row[4:7],(17,0,True))
        self.assertEqual(row[7:],(None,None))
        self.assertEqual(event['cause'],'transport_error')
        self.assertNotIn('urgency',row[3])
        self.assertFalse(any(literal=='route.resolved' for _,literal,_ in state['staged']))

    def test_completed_positive_refusal_is_gated_and_recorded_as_abstention(self):
        card,report=self.new_card()
        script=CompletionCall(self.release_id,failing=False);self.scripts.append(script)
        with self.observed_pass() as observed: result=self.invoke(card,script)
        self.assertEqual(len(observed['pipeline']),1)
        completed=observed['pipeline'][0]
        self.assertEqual(completed['pass_handle'],result['pass_handle'])
        self.assertEqual(completed['conclusion_id'],result['conclusion_id'])
        state=self.assert_map(card,result,[report])
        self.assertEqual(script.calls,['u1'])
        self.assertEqual(set(result['run_refs']),{'u1'})
        self.assertEqual(completed['degraded'],['u1'])
        self.assertEqual(completed['causes'],['refusal'])
        self.assertIsInstance(result['claims']['u1'],contracts.Abstained)
        self.assertEqual(result['claims']['u1'].cause,'refusal')
        self.assertEqual(state['card'],('triage_review','none','none'))
        self.assertEqual(state['tail_counts'],(0,0,0,0))
        self.assertIsNone(result['draft']);self.assertIsNone(result['outcome'])
        payload,row,event=self.completion_evidence(card,result,'u1')
        self.assertEqual(payload['cause'],['refusal'])
        self.assertEqual(payload['steps_degraded'],['u1'])
        self.assertEqual((payload['gated_at_u1'],payload['needs_operator']),(True,True))
        self.assertEqual(row[2],[report])
        self.assertEqual((row[3]['abstained'],row[3]['cause']),(True,'refusal'))
        self.assertEqual(row[4:7],(17,4,False))
        self.assertEqual(row[7:],(None,None))
        self.assertEqual(event['cause'],'refusal')
        self.assertNotIn('campus_relevant',row[3])
        self.assertFalse(any(literal=='route.resolved' for _,literal,_ in state['staged']))


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(PassOrchestrationContracts(name) for name in METHODS)
