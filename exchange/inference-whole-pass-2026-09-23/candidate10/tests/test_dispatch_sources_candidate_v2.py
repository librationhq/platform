"""Actual fictional protected-source observations, never permission to dispatch."""
from contextlib import contextmanager
from dataclasses import FrozenInstanceError
import hashlib
import json
import unittest
from urllib.parse import parse_qsl,urlparse
from uuid import UUID,uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.rows import tuple_row
from psycopg.types.json import Jsonb
import attempt_store_contracts as attempt_fixture
import pass_input_contracts as capture_fixture
import inference_dispatch_sources as inspector
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.store import envelope
from packages.spine.understand import pass_basis as basis,runs

SENTINEL='FICTIONAL_DISPATCH_PROTECTED_SENTINEL'
PROPOSED_METHODS=(
 'test_observed_metadata_empty_inventory_hold_and_head_are_not_permission',
 'test_real_receipt_edit_comparison_and_vocabulary_growth_preserve_distinctions',
 'test_actual_report_dek_deletion_and_all_ancestor_shreds_are_unavailable',
 'test_exact_capture_and_dependencies_ignore_unrelated_historical_sources',
 'test_real_moves_missing_intermediate_and_association_guards',
 'test_source_reader_and_withdrawal_both_actual_lock_orders',
 'test_ordinary_owner_cross_tenant_and_metadata_transfer_boundary',
 'test_batched_versions_preserve_pairs_transfer_and_original_order',
 'test_multi_attempt_inventory_is_shared_but_dependencies_stay_exact',
 'test_multi_attempt_identity_bounds_and_pass_scope_refuse',
 'test_multi_attempt_both_lock_orders_and_savepoint_freshness',
)
METHODS=()  # Disabled until independent test/selection/instrument review.


def configure(*,admin_dsn,app_dsn):
    for dsn,user,password in ((admin_dsn,'postgres','test'),
            (app_dsn,'spine_app','fictional-pass-capture')):
        v=urlparse(dsn)
        if (v.scheme!='postgresql' or v.hostname!='127.0.0.1' or v.port!=9877
                or v.path!='/postgres' or v.fragment or v.username!=user or v.password!=password
                or parse_qsl(v.query,keep_blank_values=True)!=[('connect_timeout','3')]):
            raise ValueError('Use only the fictional dispatch-source 9877 fixture.')
    capture_fixture._CONFIG=admin_dsn,app_dsn


class DispatchSourceContracts(attempt_fixture.AttemptStoreContracts):
    def setUp(self):
        super().setUp()
        self.source_eraser_dsn=make_conninfo(self.app_dsn,user='dispatch_source_eraser',
                                          password='fictional-dispatch-source-eraser')
        self.source_eraser=self.connect(self.source_eraser_dsn)
        self.addCleanup(self.source_eraser.close)
        self.assertEqual(self.source_eraser.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
            'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
            ('dispatch_source_eraser',False,False,False,False,False))
        self.assertEqual(self.source_eraser.execute('SELECT count(*) FROM pg_roles WHERE '
            "(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,'MEMBER')").fetchone(),(0,))
        for table in ('reports','cards','dek_registry'):
            self.assertEqual(self.source_eraser.execute('SELECT relrowsecurity,relforcerowsecurity,'
                "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE oid=%s::regclass",
                ('spine.'+table,)).fetchone(),(True,True,False))
            self.assertEqual(self.source_eraser.execute("SELECT has_table_privilege(current_user,%s,'DELETE'),"
                "has_table_privilege('spine_app',%s,'DELETE')",('spine.'+table,'spine.'+table)).fetchone(),
                (True,False))
        self.assertIs(inspector.enter_security_admission,fence.enter_security_admission)

    def new_card(self):
        card=uuid4()
        self.owned(self.app,lambda c:c.execute("INSERT INTO spine.cards(tenant_id,card_id,base) "
            "VALUES(%s,%s,'understanding')",(self.tenant,card)))
        return card

    def ensure(self,card):
        identity,salt=self.owned(self.app,lambda c:envelope.ensure_envelope(c,
            tenant_id=str(self.tenant),card_id=str(card),person_ref='anonymous',data_class='report_content'))
        return UUID(identity),salt

    def captured_case(self,*,card=None,with_dek=True,step='u1'):
        if card is None:
            card=self.new_card()
            self.report(SENTINEL+' source prose.',card=card)
        deks=()
        if with_dek:
            identity,salt=self.ensure(card);deks=((identity,salt),)
        cap=self.capture(card=card)
        handle=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=card,captured=cap))
        case=dict(card=card,cap=cap,handle=handle,deks=deks)
        dependencies=(self.prior_u1(case),) if step=='u2' else ()
        args=self.args(case,step=step,dependencies=dependencies)
        self.admit(args)
        case['args']=args
        return case

    def observe(self,case,*,conn=None,tenant=None):
        tenant=tenant or self.tenant
        return self.owned(conn or self.runner,lambda c:inspector.inspect_dispatch_sources(c,
            tenant_id=tenant,attempt_id=case['args']['attempt_id']),tenant=tenant)

    def no_authority(self,value,*,status=None):
        self.assertEqual((value.flow_authority,value.protection_history),('not_established','not_established'))
        if status is not None:self.assertEqual(value.source_status,status)
        self.assertNotIn(SENTINEL,repr(value))
        self.assertFalse(hasattr(value,'permitted'))
        self.assertFalse(hasattr(value,'eligible'))
        return value

    def codes(self,value):
        return {i.code for i in value.issues}

    def erase(self,table,identity):
        keys={'reports':'report_id','dek_registry':'dek_id','cards':'card_id'}
        self.assertIn(table,keys)
        def work(c):
            fence.enter_source_write(c,tenant_id=self.tenant)
            return c.execute('DELETE FROM spine.'+table+' WHERE tenant_id=%s AND '+keys[table]+'=%s',
                             (self.tenant,identity)).rowcount
        return self.owned(self.source_eraser,work)

    def shred(self,identity,*,conn=None):
        return self.owned(conn or self.app,lambda c:envelope.shred_envelope(c,
            tenant_id=str(self.tenant),dek_id=str(identity)))

    def moved_chain(self):
        # A's actual captured report moves A->B->C. Each old card retains a
        # separate fictional report so actual envelope shredding erases content
        # on that card instead of pretending that a no-op is destruction.
        case=self.captured_case()
        original=case['card']; report=case['cap'].reports[0].report_id
        self.report('Fictional original-card envelope coverage.',card=original)
        middle=self.new_card()
        self.owned(self.app,lambda c:c.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s '
            'AND report_id=%s',(middle,self.tenant,report)))
        self.report('Fictional middle-card envelope coverage.',card=middle)
        mid_dek,_=self.ensure(middle)
        current=self.new_card()
        self.owned(self.app,lambda c:c.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s '
            'AND report_id=%s',(current,self.tenant,report)))
        cur_dek,_=self.ensure(current)
        return case,report,(original,middle,current),(case['deks'][0][0],mid_dek,cur_dek)

    def receipt_report(self,card):
        receipt,overflow,report=uuid4(),uuid4(),uuid4()
        payload=dict(source_channel='member_web',verification_tier='unverified',reporter_ref=None,
            content_text=SENTINEL+' receipt-backed prose.',occurred_at=None,
            provenance={'fixture':'fictional-dispatch-receipt'})
        def work(c):
            fence.enter_source_write(c,tenant_id=self.tenant)
            c.execute('INSERT INTO spine.intake_receipts(receipt_id,tenant_id,source_channel,input_format,'
                'normalizer_version,decision_generation,affirmative_request,lexical_hit,lexicon_version,'
                'attention_priority) VALUES(%s,%s,\'member_web\',\'r3-intake-input/v1\',\'fictional-fixture\','
                "'r3-receipt-entry/v1',false,false,'fictional-lexicon','normal')",(receipt,self.tenant))
            c.execute('INSERT INTO spine.intake_overflow(overflow_id,tenant_id,payload,intake_receipt_id) '
                'VALUES(%s,%s,%s,%s)',(overflow,self.tenant,Jsonb(payload),receipt))
            c.execute('INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,verification_tier,'
                'reporter_ref,content_text,occurred_at,provenance,intake_priority,intake_receipt_id,source_overflow_id) '
                "VALUES(%s,%s,%s,'member_web','unverified',NULL,%s,NULL,%s,'normal',%s,%s)",
                (report,self.tenant,card,payload['content_text'],Jsonb(payload['provenance']),receipt,overflow))
            self.assertEqual(c.execute('DELETE FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',
                                      (self.tenant,overflow)).rowcount,1)
        self.owned(self.app,work)
        return receipt,report

    def test_observed_metadata_empty_inventory_hold_and_head_are_not_permission(self):
        empty=self.captured_case(with_dek=False)
        unknown=self.no_authority(self.observe(empty),status='unknown')
        self.assertIn('dek_inventory_empty',self.codes(unknown))
        case=self.captured_case()
        seen=self.no_authority(self.observe(case),status='observed')
        self.assertEqual(seen.pass_head_status,'current')
        self.assertEqual(seen.pass_handle,case['handle'])
        self.assertEqual(seen.capture_id,case['cap'].capture_id)
        self.assertEqual([r.report_id for r in seen.reports],[r.report_id for r in case['cap'].reports])
        self.assertEqual({d.dek_id for d in seen.deks},{case['deks'][0][0]})
        with self.assertRaises(FrozenInstanceError):seen.flow_authority='permitted'
        self.owned(self.app,lambda c:c.execute('UPDATE spine.dek_registry SET hold_scoped_rewrap=true '
            'WHERE tenant_id=%s AND dek_id=%s',(self.tenant,case['deks'][0][0])))
        held=self.no_authority(self.observe(case),status='unknown')
        self.assertIn('hold_scope_authority_unknown',self.codes(held))
        self.assertTrue(held.deks[0].hold_scoped)
        self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=case['card'],captured=None))
        old=self.no_authority(self.observe(case),status='unknown')
        self.assertEqual(old.pass_head_status,'superseded')
        self.assertEqual(old.pass_handle,case['handle'])

    def test_real_receipt_edit_comparison_and_vocabulary_growth_preserve_distinctions(self):
        card=self.new_card();receipt,report=self.receipt_report(card)
        case=self.captured_case(card=card)
        before=self.no_authority(self.observe(case),status='observed')
        self.assertEqual([(r.receipt_id,r.comparison_available) for r in before.receipts],[(receipt,True)])
        self.owned(self.app,lambda c:c.execute('UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s '
            'AND report_id=%s',(SENTINEL+' ordinary edited prose.',self.tenant,report)))
        after=self.no_authority(self.observe(case),status='observed')
        self.assertEqual([(r.receipt_id,r.comparison_available) for r in after.receipts],[(receipt,False)])
        self.assertGreater(next(v.observed_revision for v in after.versions if v.kind=='report'),
                           next(v.observed_revision for v in before.versions if v.kind=='report'))
        def add(c):
            fence.enter_source_write(c,tenant_id=self.tenant)
            self.node(c,'fictional-unrelated-place','space','Fictional additional place')
            c.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) '
                "VALUES(%s,'fictional.unrelated','service',false)",(self.taxonomy,))
        self.owned(self.source,add)
        growth=self.no_authority(self.observe(case),status='observed')
        self.assertEqual(growth,after)
        self.assertEqual(growth.flow_authority,'not_established')

    def test_actual_report_dek_deletion_and_all_ancestor_shreds_are_unavailable(self):
        case=self.captured_case();report=case['cap'].reports[0].report_id
        self.no_authority(self.observe(case),status='observed')
        self.assertEqual(self.erase('reports',report),1)
        gone=self.no_authority(self.observe(case),status='unavailable')
        self.assertIn('report_missing',self.codes(gone))
        self.assertIn('source_witness_not_live',self.codes(gone))
        self.assertEqual(next(v.live for v in gone.versions if v.kind=='report' and v.source_id==report),False)
        case=self.captured_case();dek=case['deks'][0][0]
        self.assertEqual(self.erase('dek_registry',dek),1)
        lost=self.no_authority(self.observe(case),status='unavailable')
        self.assertIn('captured_dek_missing',self.codes(lost))
        self.assertIn('source_witness_not_live',self.codes(lost))
        for position in ('own','origin','intermediate','current'):
            with self.subTest(position=position):
                if position=='own':
                    case=self.captured_case(); report=case['cap'].reports[0].report_id
                    cards=(case['card'],); identity=case['deks'][0][0]
                else:
                    case,report,cards,deks=self.moved_chain()
                    identity=deks[{'origin':0,'intermediate':1,'current':2}[position]]
                prior=self.no_authority(self.observe(case),status='observed')
                self.assertEqual({c for r,c in prior.ancestry if r==report},set(cards))
                self.shred(identity)
                result=self.no_authority(self.observe(case),status='unavailable')
                observed=next(d for d in result.deks if d.dek_id==identity)
                self.assertTrue(observed.shredded);self.assertFalse(observed.key_material_present)
                self.assertIn('dek_shredded',self.codes(result));self.assertIn('dek_key_unavailable',self.codes(result))
                self.assertEqual({c for r,c in result.ancestry if r==report},set(cards))
                self.assertEqual({r.report_id for r in result.reports},{report})
                row=self.owned(self.app,lambda c:c.execute('SELECT octet_length(wrapped_dek),shredded_at IS NOT NULL '
                    'FROM spine.dek_registry WHERE tenant_id=%s AND dek_id=%s',(self.tenant,identity)).fetchone())
                self.assertEqual(row,(0,True))

    def test_exact_capture_and_dependencies_ignore_unrelated_historical_sources(self):
        case=self.captured_case(step='u2')
        before=self.no_authority(self.observe(case),status='observed')
        self.assertEqual(before.dependency_run_ids,case['args']['dependency_run_ids'])
        selected={r.report_id for r in before.reports}
        unrelated=self.captured_case(); outside=unrelated['cap'].reports[0].report_id
        # A real legacy observation is allowed to name another source. It is not
        # the exact selected prior-stage dependency and must not expand this call.
        legacy=self.owned(self.app,lambda c:runs.record_step(c,tenant_id=str(self.tenant),
            card_id=str(case['card']),step='u1',model_id='fictional-legacy',model_version='fictional-v1',
            prompt='Fictional unrelated historical context.',input_refs=['report:'+str(outside)],
            source_refs=['report:'+str(outside)],response={'abstained':True,'cause':'low_confidence',
                'detail':'Fictional unrelated decline'},pass_handle=None))[0]
        self.shred(unrelated['deks'][0][0])
        added=self.report('Fictional later report not part of the captured request.',card=case['card'])
        current=self.no_authority(self.observe(case),status='observed')
        self.assertEqual({r.report_id for r in current.reports},selected)
        self.assertNotIn(added,{v.source_id for v in current.versions})
        self.assertNotIn(outside,{v.source_id for v in current.versions})
        self.assertNotIn(UUID(legacy),current.dependency_run_ids)
        self.assertEqual(current.dependency_run_ids,before.dependency_run_ids)
        self.assertEqual(current.pass_handle,before.pass_handle)
        self.assertEqual(current.deks,before.deks)
        self.assertEqual(current.flow_authority,'not_established')

    def test_real_moves_missing_intermediate_and_association_guards(self):
        case=self.captured_case();report=case['cap'].reports[0].report_id
        original=case['card'];middle=self.new_card();current=self.new_card()
        for card in (middle,current):
            self.owned(self.app,lambda c,card=card:c.execute('UPDATE spine.reports SET card_id=%s '
                'WHERE tenant_id=%s AND report_id=%s',(card,self.tenant,report)))
        moved=self.no_authority(self.observe(case),status='unknown')
        self.assertEqual({c for r,c in moved.ancestry if r==report},{original,middle,current})
        self.assertEqual(next(r.origin_card_id for r in moved.reports if r.report_id==report),original)
        # B has no report, DEK, retained pass or other child row. Actual immutable
        # ancestry is deliberately retained without a raw-card FK.
        self.assertEqual(self.erase('cards',middle),1)
        missing=self.no_authority(self.observe(case),status='unavailable')
        self.assertIn('ancestor_card_missing',self.codes(missing))
        self.assertIn('source_witness_not_live',self.codes(missing))
        self.assertIn((report,middle),missing.ancestry)
        for column,value in (('origin_card_id',current),('report_id',uuid4())):
            with self.assertRaisesRegex(psycopg.Error,'identity and origin cannot be reassigned'):
                self.owned(self.app,lambda c,column=column,value=value:c.execute(
                    'UPDATE spine.reports SET '+column+'=%s WHERE tenant_id=%s AND report_id=%s',
                    (value,self.tenant,report)))
        # Do not grant a protected-history writer just to manufacture corruption.
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.source_eraser,lambda c:c.execute('DELETE FROM spine.report_card_ancestry '
                'WHERE tenant_id=%s AND report_id=%s',(self.tenant,report)))
        self.assertEqual(self.observe(case),missing)
        other=self.captured_case()
        target=self.new_card()
        identity=other['deks'][0][0]
        self.owned(self.app,lambda c:c.execute('UPDATE spine.dek_registry SET card_id=%s '
            'WHERE tenant_id=%s AND dek_id=%s',(target,self.tenant,identity)))
        broken=self.no_authority(self.observe(other),status='unavailable')
        self.assertIn('dek_association_mismatch',self.codes(broken))
        self.assertEqual(next(d.card_id for d in broken.deks if d.dek_id==identity),target)

    def test_source_reader_and_withdrawal_both_actual_lock_orders(self):
        case=self.captured_case();identity=case['deks'][0][0]
        with tenancy.tenant_transaction(self.app,tenant_id=str(self.tenant)):
            envelope.shred_envelope(self.app,tenant_id=str(self.tenant),dek_id=str(identity))
            waiting=self.start(self.runner_dsn,lambda c:self.observe(case,conn=c))
            self.blocked(waiting,self.app)
        after=self.no_authority(self.finish(waiting),status='unavailable')
        self.assertIn('dek_shredded',self.codes(after))
        case=self.captured_case();identity=case['deks'][0][0]
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            held=inspector.inspect_dispatch_sources(self.runner,tenant_id=self.tenant,
                attempt_id=case['args']['attempt_id'])
            self.no_authority(held,status='observed')
            waiting=self.start(self.app_dsn,lambda c:self.shred(identity,conn=c))
            self.blocked(waiting,self.runner)
            self.assertFalse(any(d.shredded for d in held.deks))
        self.finish(waiting)
        fresh=self.no_authority(self.observe(case),status='unavailable')
        self.assertTrue(next(d.shredded for d in fresh.deks if d.dek_id==identity))
        self.assertEqual(held.flow_authority,'not_established')
        self.assertEqual(self.runner.info.transaction_status,TransactionStatus.IDLE)

    @contextmanager
    def watch_projection(self,connection,protected_bytes):
        original=connection.row_factory;observed=[]
        def forbidden(value):
            if isinstance(value,str):
                return SENTINEL in value or value.startswith('report:')
            if isinstance(value,(bytes,bytearray,memoryview)):
                return bytes(value) in protected_bytes
            if isinstance(value,(tuple,list)):
                return any(forbidden(v) for v in value)
            if isinstance(value,dict):
                return any(forbidden(k) or forbidden(v) for k,v in value.items())
            return False
        def factory(cursor):
            actual=tuple_row(cursor)
            def make(values):
                row=actual(values)
                observed.append(tuple(column.name for column in cursor.description or ()))
                if forbidden(row):
                    raise AssertionError('Fictional protected projection transferred to the inspection connection.')
                return row
            return make
        connection.row_factory=factory
        try:
            yield observed
            self.assertIs(connection.row_factory,factory)
        finally:
            connection.row_factory=original
        self.assertIs(connection.row_factory,original)

    def test_ordinary_owner_cross_tenant_and_metadata_transfer_boundary(self):
        case=self.captured_case(step='u2');report=case['cap'].reports[0].report_id
        dek,salt=case['deks'][0]
        self.owned(self.app,lambda c:c.execute('UPDATE spine.cards SET implicated_refs=%s '
            'WHERE tenant_id=%s AND card_id=%s',([SENTINEL+' implicated seat'],self.tenant,case['card'])))
        self.owned(self.app,lambda c:c.execute("UPDATE spine.reports SET shield_level='elevated' "
            'WHERE tenant_id=%s AND report_id=%s',(self.tenant,report)))
        with self.assertRaises(tenancy.TenantContextError):
            inspector.inspect_dispatch_sources(self.runner,tenant_id=self.tenant,attempt_id=case['args']['attempt_id'])
        with self.assertRaises(psycopg.errors.InsufficientPrivilege): self.observe(case,conn=self.other)
        foreign=uuid4()
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            "VALUES(%s,%s,'Fictional foreign source campus',true)",(foreign,'capture-'+foreign.hex))
        self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(foreign,))
        with self.assertRaises(inspector.DispatchSourcesUnavailable):self.observe(case,tenant=foreign)
        def foreign_delete(c):
            fence.enter_source_write(c,tenant_id=foreign)
            return c.execute('DELETE FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                             (self.tenant,report)).rowcount
        self.assertEqual(self.owned(self.source_eraser,foreign_delete,tenant=foreign),0)
        self.assertEqual(self.observe(case).reports[0].report_id,report)
        original_factory=self.runner.row_factory
        with self.watch_projection(self.runner,{salt,hashlib.sha256(salt).digest()}) as observed:
            controls=(('SELECT content_text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.tenant,report)),
                ('SELECT wrapped_dek,salt_commitment FROM spine.dek_registry WHERE tenant_id=%s AND dek_id=%s',(self.tenant,dek)),
                ('SELECT implicated_refs FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,case['card'])),
                ('SELECT source_refs FROM spine.ai_runs WHERE tenant_id=%s AND run_id=%s',
                    (self.tenant,case['args']['dependency_run_ids'][0])))
            for sql,params in controls:
                with self.assertRaisesRegex(AssertionError,'protected projection transferred'):
                    self.owned(self.runner,lambda c,sql=sql,params=params:c.execute(sql,params).fetchone())
            count=len(observed)
            result=self.no_authority(self.observe(case),status='observed')
            self.assertGreater(len(observed),count)
            self.assertEqual(dict(result.cards)[case['card']],'present')
            self.assertEqual(result.reports[0].shield,'elevated')
            self.assertEqual(result.dependency_run_ids,case['args']['dependency_run_ids'])
            self.assertEqual({d.dek_id for d in result.deks},{dek})
        self.assertIs(self.runner.row_factory,original_factory)
        self.assertEqual(self.runner.info.transaction_status,TransactionStatus.IDLE)
        print('DISPATCH_METADATA_PROJECTION '+json.dumps(dict(positive_controls=4,
            observed_query_rows=len(observed),attempt=str(case['args']['attempt_id']))),flush=True)

    @contextmanager
    def watch_version_rows(self,connection):
        # Passive, connection-local observation at the real psycopg tuple
        # decoder. No SQL, product call, altered value or alternate connection
        # occurs inside either callback. Its overhead is not a latency measure.
        original=connection.row_factory
        observed={'queries':0,'rows':[]}
        columns=('source_kind','source_id','revision','live')
        def factory(cursor):
            actual=tuple_row(cursor)
            selected=tuple(column.name for column in cursor.description or ())==columns
            if selected:observed['queries']+=1
            def make(values):
                row=actual(values)
                if selected:
                    self.assertLess(len(observed['rows']),inspector.MAX_SOURCES+1)
                    observed['rows'].append(row)
                return row
            return make
        connection.row_factory=factory
        try:
            yield observed
            self.assertIs(connection.row_factory,factory)
        finally:
            connection.row_factory=original
        self.assertIs(connection.row_factory,original)

    def test_batched_versions_preserve_pairs_transfer_and_original_order(self):
        card=self.new_card()
        shared=self.report('Fictional same-UUID report source.',card=card,report=card)
        crossed=self.report('Fictional selected report cross-pair.',card=card)
        receipt,linked_report=self.receipt_report(card)
        # Real source edits produce distinct revisions for the same UUID in
        # different kinds. No protected witness or captured basis is changed.
        for word in ('first','second'):
            self.assertEqual(self.owned(self.app,lambda c,word=word:c.execute(
                'UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s AND report_id=%s',
                ('Fictional '+word+' same-UUID edit.',self.tenant,shared)).rowcount),1)
        self.assertEqual(self.owned(self.app,lambda c:c.execute(
            'UPDATE spine.cards SET implicated_refs=%s WHERE tenant_id=%s AND card_id=%s',
            (['fictional-duty-seat'],self.tenant,card)).rowcount),1)
        case=self.captured_case(card=card,step='u2')
        dek=case['deks'][0][0]
        dependency=case['args']['dependency_run_ids'][0]
        expected_by_kind={'report':{shared,crossed,linked_report},'receipt':{receipt},
                          'card':{card},'dek':{dek},'ai_run':{dependency}}
        expected=[(kind,identity) for kind,identities in expected_by_kind.items()
                  for identity in sorted(identities,key=str)]
        self.assertEqual(len(expected),7)
        # A live local (card, crossed) exists, while only (report, crossed)
        # belongs to this attempt. Separate ANY(kind) and ANY(uuid) predicates
        # would transfer this unwanted row even if later Python ignored it.
        self.assertEqual(self.owned(self.app,lambda c:c.execute(
            "INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,'understanding')",
            (self.tenant,crossed)).rowcount),1)
        foreign=uuid4()
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            "VALUES(%s,%s,'Fictional paired-source foreign campus',true)",
            (foreign,'capture-'+foreign.hex))
        self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(foreign,))
        # UUIDs are globally unique within each actual source table. A foreign
        # card can lawfully reuse our receipt UUID across kinds, not a local
        # card UUID. Tenant predicate and FORCE RLS jointly bound this read.
        def foreign_source(c):
            fence.enter_source_write(c,tenant_id=foreign)
            return c.execute("INSERT INTO spine.cards(tenant_id,card_id,base) "
                "VALUES(%s,%s,'understanding')",(foreign,receipt)).rowcount
        self.assertEqual(self.owned(self.app,foreign_source,tenant=foreign),1)
        foreign_row=self.owned(self.app,lambda c:c.execute(
            'SELECT source_kind,source_id,revision,live FROM spine.case_security_source_versions '
            "WHERE tenant_id=%s AND source_kind='card' AND source_id=%s",
            (foreign,receipt)).fetchone(),tenant=foreign)
        self.assertEqual(foreign_row,('card',receipt,1,True))
        def all_local(c):
            return c.execute('SELECT source_kind,source_id,revision,live '
                'FROM spine.case_security_source_versions WHERE tenant_id=%s',
                (self.tenant,)).fetchall()
        actual_before={row[:2]:row[2:] for row in self.owned(self.app,all_local)}
        self.assertEqual(actual_before[('report',shared)],(3,True))
        self.assertEqual(actual_before[('card',shared)],(2,True))
        original=self.runner.row_factory
        with self.watch_version_rows(self.runner) as observed:
            # A real positive control establishes that the passive observer
            # sees a transferred distractor, rather than filtering it itself.
            control=self.owned(self.runner,lambda c:c.execute(
                'SELECT source_kind,source_id,revision,live FROM spine.case_security_source_versions '
                "WHERE tenant_id=%s AND source_kind='card' AND source_id=%s",
                (self.tenant,crossed)).fetchall())
            self.assertEqual(control,[('card',crossed,1,True)])
            self.assertEqual(observed,{'queries':1,'rows':control})
            observed['queries']=0;observed['rows'].clear()
            result=self.no_authority(self.observe(case),status='observed')
            self.assertEqual(observed['queries'],1)
            pairs=[row[:2] for row in observed['rows']]
            self.assertEqual(pairs,sorted(expected,key=lambda pair:(pair[0],str(pair[1]))))
            self.assertEqual(len(set(pairs)),len(expected))
            self.assertNotIn(('card',crossed),pairs)
            self.assertNotIn(('card',receipt),pairs)
            self.assertEqual({row[:2]:row[2:] for row in observed['rows']},
                             {pair:actual_before[pair] for pair in expected})
            self.assertEqual([(v.kind,v.source_id) for v in result.versions],expected)
            self.assertNotEqual(pairs,expected)  # SQL order must not become output order.
            captured={(v.source_kind,v.source_id):v.revision for v in case['cap'].source_versions}
            self.assertEqual([(v.kind,v.source_id,v.captured_revision,v.observed_revision,v.live)
                              for v in result.versions],
                [(kind,identity,captured.get((kind,identity)),*actual_before[(kind,identity)])
                 for kind,identity in expected])
        self.assertIs(self.runner.row_factory,original)
        self.assertEqual(self.runner.info.transaction_status,TransactionStatus.IDLE)
        self.assertEqual({row[:2]:row[2:] for row in self.owned(self.app,all_local)},actual_before)
        print('DISPATCH_PAIRED_VERSIONS '+json.dumps(dict(queries=1,pairs=len(expected),
            kinds=list(expected_by_kind),same_uuid_kinds=['report','card'],
            local_cross_pair_excluded=True,foreign_source_created=True,
            original_order_preserved=True,attempt=str(case['args']['attempt_id']))),flush=True)


    def batch_case(self):
        if 'u3' not in self.configs:
            # Initialize the actual extra stage before admitting these cases.
            self.routes['u3']=self.route('u3','moonshot')
            self.publish('u3')
        case=self.captured_case(step='u2')
        first=self.args(case,step='u1'); self.admit(first)
        third=self.args(case,step='u3',dependencies=case['args']['dependency_run_ids'])
        self.admit(third)
        return case,(third['attempt_id'],first['attempt_id'],case['args']['attempt_id'])

    def batch(self,identities,*,conn=None,tenant=None):
        tenant=tenant or self.tenant
        return self.owned(conn or self.runner,lambda c:inspector.inspect_dispatch_sources_batch(c,
            tenant_id=tenant,attempt_ids=identities),tenant=tenant)

    def test_multi_attempt_inventory_is_shared_but_dependencies_stay_exact(self):
        case,identities=self.batch_case()
        dependency=case['args']['dependency_run_ids'][0]
        # First ID order intentionally follows u3/u1/u2, not stage or UUID order.
        # Single reads are compatibility witnesses; literal metadata assertions
        # below independently establish the expected exact dependency projection.
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            prior=tuple(inspector.inspect_dispatch_sources(self.runner,tenant_id=self.tenant,
                attempt_id=identity) for identity in identities)
            with self.watch_version_rows(self.runner) as transferred:
                current=inspector.inspect_dispatch_sources_batch(self.runner,
                    tenant_id=self.tenant,attempt_ids=identities)
            self.assertEqual(current,prior)
            self.assertEqual(transferred['queries'],1)
            transferred_pairs={row[:2] for row in transferred['rows']}
            self.assertEqual(transferred_pairs,set().union(*(
                {(v.kind,v.source_id) for v in item.versions} for item in current)))
            self.assertEqual(len(transferred['rows']),len(transferred_pairs))
        self.assertEqual(tuple(v.attempt_id for v in current),identities)
        for item,deps in zip(current,((dependency,),(),(dependency,))):
            self.no_authority(item,status='observed')
            self.assertEqual(item.pass_handle,case['handle'])
            self.assertEqual(item.capture_id,case['cap'].capture_id)
            self.assertEqual(item.dependency_run_ids,deps)
            self.assertEqual([(v.source_id,v.captured_revision,v.live)
                for v in item.versions if v.kind=='ai_run'],[(v,None,True) for v in deps])
            self.assertEqual([r.report_id for r in item.reports],[r.report_id for r in case['cap'].reports])
            self.assertEqual({d.dek_id for d in item.deks},{case['deks'][0][0]})
        print('DISPATCH_MULTI_ATTEMPT '+json.dumps(dict(attempts=3,version_queries=1,
            empty_dependency_projection=True,exact_id_order=True,no_authority=True)),flush=True)

    def test_multi_attempt_identity_bounds_and_pass_scope_refuse(self):
        case,identities=self.batch_case()
        for wrong in ((),list(identities),(identities[0],identities[0]),
                      tuple(uuid4() for _ in range(9)),(str(identities[0]),),
                      (identities[0],uuid4())):
            with self.subTest(shape=type(wrong).__name__,length=len(wrong)):
                with self.assertRaises(inspector.DispatchSourcesUnavailable):self.batch(wrong)
        unrelated=self.captured_case()
        with self.assertRaises(inspector.DispatchSourcesUnavailable):
            self.batch((identities[0],unrelated['args']['attempt_id']))
        # A later generation on the SAME card is still a different retained
        # pass; neither head movement nor shared reports permits mixing it in.
        later=self.captured_case(card=case['card'])
        with self.assertRaises(inspector.DispatchSourcesUnavailable):
            self.batch((identities[0],later['args']['attempt_id']))
        old=self.batch(identities)
        self.assertTrue(all(item.pass_head_status=='superseded' for item in old))
        with self.assertRaises(tenancy.TenantContextError):
            inspector.inspect_dispatch_sources_batch(self.runner,tenant_id=self.tenant,
                attempt_ids=identities)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.batch(identities,conn=self.other)
        foreign=uuid4()
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            "VALUES(%s,%s,'Fictional batch foreign campus',true)",(foreign,'capture-'+foreign.hex))
        self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(foreign,))
        with self.assertRaises(inspector.DispatchSourcesUnavailable):self.batch(identities,tenant=foreign)
        self.assertEqual(self.runner.info.transaction_status,TransactionStatus.IDLE)

    def test_multi_attempt_both_lock_orders_and_savepoint_freshness(self):
        case,identities=self.batch_case();dek=case['deks'][0][0]
        with tenancy.tenant_transaction(self.app,tenant_id=str(self.tenant)):
            envelope.shred_envelope(self.app,tenant_id=str(self.tenant),dek_id=str(dek))
            waiting=self.start(self.runner_dsn,lambda c:self.batch(identities,conn=c))
            self.blocked(waiting,self.app)
        after=self.finish(waiting)
        self.assertTrue(all('dek_shredded' in self.codes(item) for item in after))
        case,identities=self.batch_case();dek=case['deks'][0][0]
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            held=inspector.inspect_dispatch_sources_batch(self.runner,tenant_id=self.tenant,
                attempt_ids=identities)
            self.assertTrue(all(item.source_status=='observed' for item in held))
            waiting=self.start(self.app_dsn,lambda c:self.shred(dek,conn=c))
            self.blocked(waiting,self.runner)
        self.finish(waiting)
        self.assertTrue(all('dek_shredded' in self.codes(item) for item in self.batch(identities)))
        # Rollback changes the actual same-owner source state. No memoized
        # observation may survive a later call even inside this outer owner.
        case,identities=self.batch_case();dek=case['deks'][0][0]
        class UndoFixture(Exception):pass
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            before=inspector.inspect_dispatch_sources_batch(self.runner,tenant_id=self.tenant,
                attempt_ids=identities)
            try:
                with self.runner.transaction():
                    self.runner.execute('UPDATE spine.dek_registry SET hold_scoped_rewrap=true '
                        'WHERE tenant_id=%s AND dek_id=%s',(self.tenant,dek))
                    changed=inspector.inspect_dispatch_sources_batch(self.runner,tenant_id=self.tenant,
                        attempt_ids=identities)
                    self.assertTrue(all('hold_scope_authority_unknown' in self.codes(item) for item in changed))
                    raise UndoFixture()
            except UndoFixture:pass
            restored=inspector.inspect_dispatch_sources_batch(self.runner,tenant_id=self.tenant,
                attempt_ids=identities)
            self.assertEqual(restored,before)
        print('DISPATCH_BATCH_ORDERING '+json.dumps(dict(writer_first=True,reader_first=True,
            same_owner_write_visible=True,savepoint_rollback_fresh=True)),flush=True)


def load_tests(loader,tests,pattern):
    raise RuntimeError("Disabled source10 test candidate: independent selection and instrument review required.")
