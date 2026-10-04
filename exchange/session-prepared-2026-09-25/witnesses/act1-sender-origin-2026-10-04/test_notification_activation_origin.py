"""Eight bounded direct-SQL origin/preparation witnesses; native UNRUN.

External composition supplies actual sources, modules and authenticated handles.
No provisioning, SQL apply, owner connection, retry, import of product or test discovery
occurs here. Compose only named helpers from the frozen first witness. Neither
its four test methods nor a second sender engine is inherited or invoked.
"""
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType
import unittest
from uuid import UUID, uuid4

FIRST_PATH = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-first-2026-10-04/test_notification_activation_sender.py')
FIRST_PIN = (30098, '95970d8efe6d462f674be120417b0b0191d3b7dc024cbedb37de1e883e619188')
FIRST_NAME = 'act1_sender_first_witness'
FIRST_TESTS = frozenset(('test_positive_fixed_local_full_send',
    'test_synthetic_without_grant_is_untouched_unauthorized',
    'test_fictional_nonsynthetic_is_untouched_missing_binding',
    'test_arbitrary_transport_properties_are_untouched_unbound'))
ORIGIN = ('origin_notice_id','origin_approval_id','origin_bundle_id',
    'origin_authorize_act_id','origin_authority_revision','origin_source_epoch',
    'origin_global_source_epoch','origin_bundle_digest','origin_provenance_class')

@dataclass(frozen=True, kw_only=True)
class ScopeFacts:
    """Real source identities, not permission or expected outcomes."""
    tenant_id: UUID
    notice_id: UUID
    approval_id: UUID
    bundle_id: UUID | None = None
    authorize_act_id: UUID | None = None

    def __post_init__(self):
        for name in ('tenant_id','notice_id','approval_id'):
            if type(getattr(self, name)) is not UUID:
                raise ValueError('actual source UUID required')
        for name in ('bundle_id','authorize_act_id'):
            if getattr(self, name) is not None and type(getattr(self, name)) is not UUID:
                raise ValueError('actual optional grant UUID required')

@dataclass(frozen=True, kw_only=True)
class NativeOriginFixture:
    first_module: ModuleType
    primary: object
    same_tenant_scope: ScopeFacts | None = None
    foreign_scope: ScopeFacts | None = None

class _RollbackObservation(Exception):
    """Intentional outer rollback control, never a native-error substitute."""

class NotificationActivationOrigin(unittest.TestCase):
    fixtures: dict[str, NativeOriginFixture] = {}

    def _fixture(self):
        packet = self.fixtures.get(self._testMethodName)
        if type(packet) is not NativeOriginFixture:
            raise RuntimeError('external fresh NativeOriginFixture required; no auto-setup')
        m = packet.first_module
        self.assertIs(type(m), ModuleType)
        self.assertEqual(m.__name__, FIRST_NAME)
        self.assertEqual(Path(m.__file__).resolve(), FIRST_PATH)
        b = FIRST_PATH.read_bytes()
        self.assertEqual((len(b), sha256(b).hexdigest()), FIRST_PIN)
        self.assertEqual({n for n in m.NotificationActivationSender.__dict__ if n.startswith('test_')}, FIRST_TESTS)
        self.assertIs(type(packet.primary), m.NativeSenderFixture)
        # An ordinary object invokes only explicitly named source/session/fact
        # helpers. No unittest loader, suite, inherited methods or hidden tests.
        self.base = m.NotificationActivationSender(methodName='test_positive_fixed_local_full_send')
        self.base.fixtures = {'test_positive_fixed_local_full_send': packet.primary}
        self.f, self.stamps, self.facts, self.origin, self.initial = self.base._fixture(synthetic=True, granted=True)
        self.packet = packet
        self.native_diagnostics = []
        self.native_xid_observations = []
        self.assertEqual(tuple(m._ORIGIN), ORIGIN)
        return self.f

    def _rows(self, conn, sql, params=()):
        return self.base._rows(conn, sql, params)

    def _one(self, conn, sql, params=()):
        return self.base._one(conn, sql, params)

    def _execute(self, sql, params=()):
        with self.f.data.cursor() as cur:
            cur.execute(sql, params)
            return cur.rowcount

    def _snapshot(self, conn):
        return self.base._snapshot(self.f, conn)

    def _finish(self):
        self.assertEqual(self.base._sessions(self.f), self.stamps)
        durable = self._snapshot(self.f.observer)
        self.assertEqual(durable, self._snapshot(self.f.data))
        self.f.data.rollback()
        self.f.guard.rollback()
        self.assertEqual(self.base._sessions(self.f), self.stamps)
        self.assertEqual(self._snapshot(self.f.observer), durable)

    def _refuses(self, label, sql, params=(), *, state='P0001', code='SCOPE_MISMATCH', constraint=None):
        """One real failing statement, native aborted state, explicit savepoint.

        Both actual data and independent observer rows/history must be equal.
        Retain native diagnostics; no generic exception, grant widening/retry.
        """
        f = self.f
        self.assertEqual(f.data.info.transaction_status, 2)
        before = self._snapshot(f.data)
        observer = self._snapshot(f.observer)
        self._execute('SAVEPOINT witness_refusal')
        try:
            self._execute(sql, params)
        except f.driver.Error as error:
            d = error.diag
            self.native_diagnostics.append((label, type(error).__name__, error.sqlstate,
                d.message_primary, d.message_detail, d.constraint_name, d.context))
            self.assertEqual(error.sqlstate, state, label)
            if state == 'P0001':
                self.assertEqual((d.message_primary, d.message_detail), ('ACT1 refusal', code), label)
            if constraint is not None:
                self.assertEqual(d.constraint_name, constraint, label)
            self.assertEqual(f.data.info.transaction_status, 3)
            with self.assertRaises(f.driver.errors.InFailedSqlTransaction) as aborted:
                self._one(f.data, 'SELECT 1')
            self.assertEqual(aborted.exception.sqlstate, '25P02')
            self._execute('ROLLBACK TO SAVEPOINT witness_refusal')
            self._execute('RELEASE SAVEPOINT witness_refusal')
        else:
            self._execute('ROLLBACK TO SAVEPOINT witness_refusal')
            self._execute('RELEASE SAVEPOINT witness_refusal')
            self.fail('native refusal missing: ' + label)
        self.assertEqual(f.data.info.transaction_status, 2)
        self.assertEqual(self._snapshot(f.data), before, label)
        self.assertEqual(self._snapshot(f.observer), observer, label)

    def _epoch(self):
        with self.f.data.cursor() as cur:
            return self.f.send._current_epoch(cur, tenant_id=str(self.f.tenant_id), notice_id=str(self.f.notice_id))

    def _claim_sql(self, epoch, extra='', extra_params=()):
        f = self.f
        return ("UPDATE spine.outbox SET state='claimed',claimant=%s,claimed_at=now(),"
            "lease_expires_at=now()+interval '1 minute',claimed_epoch=%s::jsonb" + extra +
            ' WHERE tenant_id=%s AND outbox_id=%s AND state=\'pending\'',
            (f.claimant, json.dumps(epoch)) + extra_params + (f.tenant_id, f.outbox_id))

    def _outbox_origin(self, conn):
        row = self._one(conn, 'SELECT ' + ','.join(ORIGIN) +
            ' FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s', (self.f.tenant_id,self.f.outbox_id))
        return row[:7] + (bytes(row[7]),row[8])

    def _bound(self, *, executed=False):
        f = self.f
        with f.data.transaction():
            sql, params = self._claim_sql(self._epoch())
            self.assertEqual(self._execute(sql,params),1)
            self.assertEqual(self._outbox_origin(f.data),self.origin)
            self.assertEqual(self._snapshot(f.observer),self.initial)
        self.assertEqual(self._outbox_origin(f.observer),self.origin)
        if executed:
            f.send.proceed_to_wire(f.data,tenant_id=str(f.tenant_id),outbox_id=str(f.outbox_id),
                claimant=f.claimant,witnessed_tenant=f.witnessed_tenant)
            self.assertEqual(self._one(f.observer,'SELECT state FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s',
                (f.tenant_id,f.outbox_id)),('executed',))
        self.assertEqual(self.base._sessions(f),self.stamps)

    def _insert_sql(self, delivery, *, state='queued', bound=True, extra='', extra_params=()):
        f = self.f
        return ('INSERT INTO spine.delivery_projections '
            '(tenant_id,delivery_id,notice_id,recipient_ref,channel,endpoint,state,origin_outbox_id'+extra+') '
            'VALUES (%s,%s,%s,%s,\'sms\',%s,%s,%s'+',%s'*len(extra_params)+')',
            (f.tenant_id,delivery,f.notice_id,f.member_ref,f.endpoint,state,
             f.outbox_id if bound else None)+extra_params)

    def _insert(self, delivery, *, state='queued', bound=True):
        sql, params = self._insert_sql(delivery,state=state,bound=bound)
        self.assertEqual(self._execute(sql,params),1)

    def _delivery(self, conn, delivery):
        row = self._one(conn,'SELECT delivery_id,state,preparation_transaction_id,'+
            ','.join(ORIGIN)+',origin_outbox_id FROM spine.delivery_projections WHERE tenant_id=%s AND delivery_id=%s',
            (self.f.tenant_id,delivery))
        return row[:10]+(bytes(row[10]) if row[10] is not None else None,)+row[11:]

    def _queued(self):
        self._bound(executed=True)
        delivery = uuid4()
        with self.f.data.transaction():
            self._insert(delivery)
            self.assertEqual(self._delivery(self.f.data,delivery),(delivery,'queued',None)+self.origin+(self.f.outbox_id,))
        self.assertEqual(self._delivery(self.f.observer,delivery),(delivery,'queued',None)+self.origin+(self.f.outbox_id,))
        return delivery

    def _admit_sql(self, delivery):
        return ('INSERT INTO activation.notice_delivery_admissions(tenant_id,delivery_id) VALUES (%s,%s)',
                (self.f.tenant_id,delivery))

    def _transition(self, delivery, *, admission=True):
        f = self.f
        top = self._one(f.data,'SELECT pg_current_xact_id(),pg_typeof(pg_current_xact_id())::text')
        self.assertEqual(top[1],'xid8')
        lower = self._one(f.data,'SELECT clock_timestamp()')[0]
        with f.data.cursor() as cur:
            origin, outbox = f.entry.delivery_origin(cur,f.tenant_id,delivery)
            self.assertEqual(outbox,f.outbox_id)
            f.send._move_cursor(cur,tenant_id=f.tenant_id,card_id=f.card_id,delivery_id=delivery,
                expect='queued',to='sending',wire='fake',channel='sms',origin=origin)
        seen = self._one(f.data,'SELECT preparation_transaction_id,pg_current_xact_id(),'
            'preparation_transaction_id=pg_current_xact_id(),pg_typeof(preparation_transaction_id)::text '
            'FROM spine.delivery_projections WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery))
        # The SQL boolean compares actual full xid8 operands. No xmin, small
        # xid, attempt counter, textual form or incidental write is an oracle.
        self.assertEqual(seen[:2],(top[0],top[0]))
        self.assertEqual(seen[2:],(True,'xid8'))
        self.native_xid_observations.append((delivery,top,seen))
        if admission:
            sql, params = self._admit_sql(delivery)
            self.assertEqual(self._execute(sql,params),1)
            admission_row = self._one(f.data,'SELECT delivery_id,outbox_id,observed_authority_revision,observed_at,provenance_class '
                'FROM activation.notice_delivery_admissions WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery))
            upper = self._one(f.data,'SELECT clock_timestamp()')[0]
            self.assertEqual(admission_row[:3],(delivery,f.outbox_id,self.origin[4]))
            self.assertEqual(admission_row[4],'fixture_declared')
            self.assertLessEqual(lower,admission_row[3])
            self.assertLessEqual(admission_row[3],upper)
        self.assertEqual(self._delivery(f.data,delivery),(delivery,'sending',top[0])+self.origin+(f.outbox_id,))
        return top[0]

    def _prepared_delta(self, before, after, delivery):
        self.assertEqual(before.keys(),after.keys())
        for key in before.keys()-{'deliveries','staging','admissions'}:
            self.assertEqual(before[key],after[key],key)
        self.assertTrue(set(before['staging']).issubset(after['staging']))
        events=[json.loads(x) for x in set(after['staging'])-set(before['staging'])]
        self.assertEqual(len(events),1)
        e=events[0]
        self.assertEqual((e['literal'],e['tenant_id'],e['card_id']),
            ('delivery.state_changed',str(self.f.tenant_id),str(self.f.card_id)))
        payload=e['payload']
        self.assertEqual((payload['delivery_id'],payload['from'],payload['to'],payload['detail'],payload['wire'],payload['channel']),
            (str(delivery),'queued','sending',None,'fake','sms'))
        self.assertEqual(payload['_actor'],{'type':'system_job','ref':'notify.send'})
        for name,value in zip(ORIGIN[2:8],self.origin[2:8]):
            self.assertEqual(payload[name],value.hex() if type(value) is bytes else str(value) if type(value) is UUID else value)
        self.assertEqual(payload['provenance_class'],'fixture_declared')
        self.assertEqual(len(after['admissions']),len(before['admissions'])+1)

    def _detail_only_delta(self, before, after, delivery, detail):
        """Complete SQL-row delta: this actual delivery's detail only.

        PostgreSQL JSON numbers are decoded with arbitrary-precision Decimal
        for fractional values and Python's exact integers, never binary floats.
        Unchanged rows and every other relation retain their original SQL text.
        """
        self.assertEqual(before.keys(),after.keys())
        for key in before.keys()-{'deliveries'}:
            self.assertEqual(after[key],before[key],key)
        keyed=[]
        for snapshot in (before,after):
            rows={}
            for raw in snapshot['deliveries']:
                row=json.loads(raw,parse_float=Decimal)
                key=(row['tenant_id'],row['delivery_id'])
                self.assertNotIn(key,rows,'duplicate actual delivery identity')
                rows[key]=(raw,row)
            keyed.append(rows)
        old,new=keyed
        self.assertEqual(old.keys(),new.keys(),'delivery rows appeared or disappeared')
        target=(str(self.f.tenant_id),str(delivery))
        self.assertIn(target,old,'missing actual control delivery')
        for key in old.keys()-{target}:
            self.assertEqual(new[key][0],old[key][0],key)
        expected=dict(old[target][1])
        expected['detail']=detail
        self.assertEqual(new[target][1]['detail'],detail,'intended detail was not stored')
        self.assertEqual(new[target][1],expected,'another delivery column changed')

    def _scope_fixture(self):
        """Additional actual source preflight; missing setup is an apparatus error."""
        f=self.f
        same,foreign=self.packet.same_tenant_scope,self.packet.foreign_scope
        if type(same) is not ScopeFacts or type(foreign) is not ScopeFacts:
            raise RuntimeError('genuine second own scope and separately granted foreign scope required')
        same.__post_init__(); foreign.__post_init__()
        self.assertEqual(same.tenant_id,f.tenant_id)
        self.assertNotEqual(same.notice_id,f.notice_id); self.assertNotEqual(same.approval_id,f.approval_id)
        self.assertNotEqual(foreign.tenant_id,f.tenant_id)
        self.assertEqual(self._one(f.observer,'SELECT n.approval_id,n.state FROM spine.notices n JOIN spine.approvals a '
            'ON (a.tenant_id,a.approval_id)=(n.tenant_id,n.approval_id) WHERE n.tenant_id=%s AND n.notice_id=%s',
            (same.tenant_id,same.notice_id)),(same.approval_id,'approved'))
        # Separately authenticated ordinary guard, trusted foreign fixture scope,
        # LOCAL read context only. No owner read or impersonation is involved.
        with f.guard.transaction():
            self._one(f.guard,"SELECT set_config('app.tenant_id',%s,true)",(str(foreign.tenant_id),))
            self.assertEqual(self._one(f.guard,'SELECT ok,reason,notice_id,approval_id,bundle_id,authorize_act_id '
                'FROM activation.read_notice_authority_v1(%s,%s,%s)',
                (foreign.tenant_id,foreign.notice_id,foreign.approval_id)),
                (True,None,foreign.notice_id,foreign.approval_id,foreign.bundle_id,foreign.authorize_act_id))
            foreign_before=self.base._snapshot(foreign,f.guard)
        self.assertEqual(self.base._sessions(f),self.stamps)
        return same,foreign,foreign_before

    def test_direct_claim_derives_origin_and_refuses_existing_wrong_scopes(self):
        f=self._fixture()
        same,foreign,foreign_before=self._scope_fixture()
        label,payload=self._one(f.observer,'SELECT side_effect_type,payload_ref FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s',
            (f.tenant_id,f.outbox_id))
        with f.data.transaction():
            epoch=self._epoch()
            for column,value in zip(ORIGIN,self.origin):
                sql,params=self._claim_sql(epoch,','+column+'=%s',(value,))
                self._refuses('first-fill:'+column,sql,params)
            mismatched=dict(epoch); mismatched['approval']=dict(epoch['approval'],approval_id=str(same.approval_id))
            self._refuses('existing own approval mismatch',*self._claim_sql(mismatched))
            sql,params=self._claim_sql(epoch,",payload_ref=jsonb_set(payload_ref,'{notice_id}',to_jsonb(%s::text))",(str(same.notice_id),))
            self._refuses('existing ungranted own notice',sql,params,code='UNAUTHORIZED')
            sql,params=self._claim_sql(epoch,",payload_ref=jsonb_set(payload_ref,'{notice_id}',to_jsonb(%s::text))",(str(foreign.notice_id),))
            self._refuses('existing foreign notice',sql,params)
            sql,params=self._claim_sql(epoch,',origin_authorize_act_id=%s',(foreign.authorize_act_id,))
            self._refuses('existing foreign authorize act injection',sql,params)
        self.assertEqual(self._snapshot(f.observer),self.initial)
        self._bound()
        self.assertEqual(self._one(f.observer,'SELECT side_effect_type,payload_ref FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s',
            (f.tenant_id,f.outbox_id)),(label,payload))
        with f.guard.transaction():
            self._one(f.guard,"SELECT set_config('app.tenant_id',%s,true)",(str(foreign.tenant_id),))
            self.assertEqual(self.base._snapshot(foreign,f.guard),foreign_before)
        self._finish()

    def test_bound_outbox_id_and_all_origin_immutable_before_children(self):
        f=self._fixture(); self._bound()
        before=self._snapshot(f.observer)
        self.assertEqual(before['deliveries'],()); self.assertEqual(before['admissions'],())
        with f.data.transaction():
            changes=(('outbox_id',uuid4()),('tenant_id',uuid4()),('side_effect_type','fixture.changed'))
            changes+=tuple((c,uuid4() if i<4 else self.origin[i]+1 if i<7 else b'X'*32 if i==7 else 'fixture_changed')
                           for i,c in enumerate(ORIGIN))
            for column,value in changes:
                self._refuses('bound outbox:'+column,'UPDATE spine.outbox SET '+column+'=%s WHERE tenant_id=%s AND outbox_id=%s',
                    (value,f.tenant_id,f.outbox_id))
            self._refuses('bound canonical payload',"UPDATE spine.outbox SET payload_ref=payload_ref||'{\"fixture_annotation\":\"rewrite\"}'::jsonb WHERE tenant_id=%s AND outbox_id=%s",(f.tenant_id,f.outbox_id))
            self.assertEqual(self._execute('UPDATE spine.outbox SET attempt_count=attempt_count+1 WHERE tenant_id=%s AND outbox_id=%s',
                (f.tenant_id,f.outbox_id)),1)
            self.assertEqual(self._outbox_origin(f.data),self.origin)
        after=self._snapshot(f.observer)
        for key in before.keys()-{'outbox'}: self.assertEqual(after[key],before[key],key)
        old,new=map(json.loads,(before['outbox'][0],after['outbox'][0]))
        self.assertEqual(new['attempt_count'],old['attempt_count']+1)
        old.pop('attempt_count');new.pop('attempt_count');self.assertEqual(new,old)
        self._finish()

    def test_delivery_origin_copy_forgery_and_legacy_authority_refusal(self):
        f=self._fixture(); self._bound(executed=True); delivery=uuid4()
        baseline=self._snapshot(f.observer)
        with f.data.transaction():
            for column,value in zip(ORIGIN,self.origin):
                self._refuses('delivery insert:'+column,*self._insert_sql(delivery,extra=','+column,extra_params=(value,)))
            self._execute('SAVEPOINT legacy_history')
            self._insert(delivery,state='sending',bound=False)
            self.assertEqual(self._delivery(f.data,delivery),(delivery,'sending',None)+(None,)*10)
            self._refuses('legacy admission',*self._admit_sql(delivery),code='MISSING_BINDING')
            with f.data.cursor() as cur:
                with self.assertRaises(f.authority.ActivationRefusal) as refused:
                    f.entry.delivery_origin(cur,f.tenant_id,delivery)
            self.assertIs(type(refused.exception),f.authority.ActivationRefusal)
            self.assertEqual((refused.exception.code,str(refused.exception)),('MISSING_BINDING','MISSING_BINDING'))
            self._execute('ROLLBACK TO SAVEPOINT legacy_history'); self._execute('RELEASE SAVEPOINT legacy_history')
            self.assertEqual(self._snapshot(f.data),baseline)
            self._insert(delivery)
            self.assertEqual(self._delivery(f.data,delivery),(delivery,'queued',None)+self.origin+(f.outbox_id,))
            for i,column in enumerate(ORIGIN+('origin_outbox_id',)):
                value=uuid4() if i<4 or i==9 else self.origin[i]+1 if i<7 else b'X'*32 if i==7 else 'fixture_changed'
                self._refuses('delivery rewrite:'+column,'UPDATE spine.delivery_projections SET '+column+'=%s WHERE tenant_id=%s AND delivery_id=%s',
                    (value,f.tenant_id,delivery))
        self.assertEqual(self._delivery(f.observer,delivery),(delivery,'queued',None)+self.origin+(f.outbox_id,))
        self._finish()

    def test_marker_rejects_caller_values_and_only_real_transition_derives(self):
        f=self._fixture(); self._bound(executed=True); delivery=uuid4()
        with f.data.transaction():
            sql,params=self._insert_sql(delivery,extra=',preparation_transaction_id',extra_params=('1',))
            self._refuses('caller marker insert',sql,params)
            self._insert(delivery)
            self._refuses('caller marker first fill','UPDATE spine.delivery_projections SET preparation_transaction_id=pg_current_xact_id() WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery))
            self.assertEqual(self._execute("UPDATE spine.delivery_projections SET detail='fictional queued bookkeeping' WHERE tenant_id=%s AND delivery_id=%s",(f.tenant_id,delivery)),1)
            self.assertIsNone(self._delivery(f.data,delivery)[2])
            self._refuses('queued same-state cannot admit',*self._admit_sql(delivery),code='MISSING_BINDING')
        before=self._snapshot(f.observer)
        with f.data.transaction():
            xid=self._transition(delivery)
            self._refuses('protected marker clear','UPDATE spine.delivery_projections SET preparation_transaction_id=NULL WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery))
            self._refuses('protected marker changed value',
                "UPDATE spine.delivery_projections SET preparation_transaction_id=CASE WHEN preparation_transaction_id='1'::xid8 THEN '2'::xid8 ELSE '1'::xid8 END WHERE tenant_id=%s AND delivery_id=%s",(f.tenant_id,delivery))
            self.assertEqual(self._snapshot(f.observer),before)
            prepared=self._snapshot(f.data)
        self._prepared_delta(before,prepared,delivery)
        self.assertEqual(self._snapshot(f.observer),prepared)
        self.assertEqual(self._delivery(f.observer,delivery)[2],xid)
        self._finish()

    def test_initial_bound_sending_and_later_detail_cannot_prepare(self):
        f=self._fixture(); self._bound(executed=True); delivery=uuid4()
        with f.data.transaction():
            self._insert(delivery,state='sending')
            self.assertEqual(self._delivery(f.data,delivery),(delivery,'sending',None)+self.origin+(f.outbox_id,))
            self._refuses('initial bound sending lacks transition',*self._admit_sql(delivery),code='MISSING_BINDING')
        before=self._snapshot(f.observer)
        with f.data.transaction():
            self._refuses('old sending no write',*self._admit_sql(delivery),code='MISSING_BINDING')
            self.assertEqual(self._execute("UPDATE spine.delivery_projections SET detail='fictional same-state detail' WHERE tenant_id=%s AND delivery_id=%s",(f.tenant_id,delivery)),1)
            self.assertIsNone(self._delivery(f.data,delivery)[2])
            self._refuses('old sending after real detail write',*self._admit_sql(delivery),code='MISSING_BINDING')
        after=self._snapshot(f.observer)
        self._detail_only_delta(before,after,delivery,'fictional same-state detail')
        self.assertEqual(self._delivery(f.observer,delivery),(delivery,'sending',None)+self.origin+(f.outbox_id,))
        self._finish()

    def test_one_preparation_duplicate_and_ordinary_acl_immutability(self):
        f=self._fixture(); delivery=self._queued(); before=self._snapshot(f.observer)
        with f.data.transaction():
            self._transition(delivery)
            self._refuses('same transaction duplicate',*self._admit_sql(delivery),state='23505',constraint='notice_delivery_admissions_pkey')
            # Column INSERT is restricted; derived observation input fails ACL
            # before the guard, and is reported as native42501, not P0001.
            self._refuses('caller observation ACL','INSERT INTO activation.notice_delivery_admissions(tenant_id,delivery_id,observed_authority_revision) VALUES (%s,%s,2)',(f.tenant_id,delivery),state='42501')
            self.assertEqual(self._one(f.data,"SELECT has_table_privilege(current_user,'activation.notice_delivery_admissions','UPDATE'),"
                "has_table_privilege(current_user,'activation.notice_delivery_admissions','DELETE'),"
                "has_table_privilege(current_user,'activation.notice_delivery_admissions','TRUNCATE')"),(False,False,False))
            for label,sql,params in (
                ('admission update','UPDATE activation.notice_delivery_admissions SET observed_authority_revision=observed_authority_revision WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery)),
                ('admission delete','DELETE FROM activation.notice_delivery_admissions WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery)),
                ('admission truncate','TRUNCATE activation.notice_delivery_admissions',())):
                self._refuses(label,sql,params,state='42501')
            prepared=self._snapshot(f.data)
            self.assertEqual(self._snapshot(f.observer),before)
        self._prepared_delta(before,prepared,delivery)
        self.assertEqual(self._snapshot(f.observer),prepared)
        with f.data.transaction():
            self._refuses('later refill cannot adopt old preparation',*self._admit_sql(delivery),code='MISSING_BINDING')
        self.assertEqual(self._snapshot(f.observer),prepared)
        self._finish()

    def test_outer_rollback_then_real_edge_and_no_later_adoption(self):
        f=self._fixture(); delivery=self._queued(); before=self._snapshot(f.observer)
        try:
            with f.data.transaction():
                first=self._transition(delivery)
                self.assertEqual(self._snapshot(f.observer),before)
                raise _RollbackObservation()
        except _RollbackObservation:
            pass
        self.assertEqual(self._snapshot(f.data),before)
        self.assertEqual(self._snapshot(f.observer),before)
        # A later full transition/admission is possible under the original IDs.
        # Roll it back deliberately so the final independent contrast can commit
        # a lawful uncertain preparation with its admission intentionally absent.
        try:
            with f.data.transaction():
                completed=self._transition(delivery)
                self.assertNotEqual(first,completed)
                self.assertEqual(self._snapshot(f.observer),before)
                raise _RollbackObservation()
        except _RollbackObservation:
            pass
        self.assertEqual(self._snapshot(f.data),before)
        self.assertEqual(self._snapshot(f.observer),before)
        with f.data.transaction():
            second=self._transition(delivery,admission=False)
            self.assertNotEqual(first,second)
            unadmitted=self._snapshot(f.data)
        self.assertEqual(self._snapshot(f.observer),unadmitted)
        self.assertEqual(unadmitted['admissions'],before['admissions'])
        with f.data.transaction():
            now=self._one(f.data,'SELECT pg_current_xact_id()')[0]
            self.assertNotEqual(now,second)
            self._refuses('old committed transition without touch',*self._admit_sql(delivery),code='MISSING_BINDING')
            self.assertEqual(self._execute('UPDATE spine.delivery_projections SET preparation_transaction_id=preparation_transaction_id,detail=%s WHERE tenant_id=%s AND delivery_id=%s',('fictional later bookkeeping',f.tenant_id,delivery)),1)
            self.assertEqual(self._delivery(f.data,delivery)[2],second)
            self._refuses('same-value marker and detail do not prepare',*self._admit_sql(delivery),code='MISSING_BINDING')
            self._refuses('later marker value change','UPDATE spine.delivery_projections SET preparation_transaction_id=pg_current_xact_id() WHERE tenant_id=%s AND delivery_id=%s',(f.tenant_id,delivery))
        after=self._snapshot(f.observer)
        self._detail_only_delta(unadmitted,after,delivery,'fictional later bookkeeping')
        self.assertEqual(self._delivery(f.observer,delivery),(delivery,'sending',second)+self.origin+(f.outbox_id,))
        self.assertEqual(self._snapshot(f.observer)['admissions'],before['admissions'])
        self._finish()

    def test_real_savepoint_rollback_release_and_full_top_level_xid8(self):
        f=self._fixture(); delivery=self._queued(); before=self._snapshot(f.observer)
        with f.data.transaction():
            top=self._one(f.data,'SELECT pg_current_xact_id(),pg_typeof(pg_current_xact_id())::text')
            self.assertEqual(top[1],'xid8')
            self._execute('SAVEPOINT preparation_rolled_back')
            discarded=self._transition(delivery)
            self.assertEqual(discarded,top[0])
            self.assertEqual(self._snapshot(f.observer),before)
            self._execute('ROLLBACK TO SAVEPOINT preparation_rolled_back')
            self._execute('RELEASE SAVEPOINT preparation_rolled_back')
            self.assertEqual(self._snapshot(f.data),before)
            self.assertEqual(self._delivery(f.data,delivery),(delivery,'queued',None)+self.origin+(f.outbox_id,))
            self._execute('SAVEPOINT preparation_released')
            retained=self._transition(delivery)
            self.assertEqual(retained,top[0])
            self._refuses('subtransaction duplicate',*self._admit_sql(delivery),state='23505',constraint='notice_delivery_admissions_pkey')
            self._execute('RELEASE SAVEPOINT preparation_released')
            prepared=self._snapshot(f.data)
            self.assertEqual(self._snapshot(f.observer),before)
        self._prepared_delta(before,prepared,delivery)
        self.assertEqual(self._snapshot(f.observer),prepared)
        self.assertEqual(self._delivery(f.observer,delivery),(delivery,'sending',top[0])+self.origin+(f.outbox_id,))
        self._finish()

SELECTORS = (
    'test_direct_claim_derives_origin_and_refuses_existing_wrong_scopes',
    'test_bound_outbox_id_and_all_origin_immutable_before_children',
    'test_delivery_origin_copy_forgery_and_legacy_authority_refusal',
    'test_marker_rejects_caller_values_and_only_real_transition_derives',
    'test_initial_bound_sending_and_later_detail_cannot_prepare',
    'test_one_preparation_duplicate_and_ordinary_acl_immutability',
    'test_outer_rollback_then_real_edge_and_no_later_adoption',
    'test_real_savepoint_rollback_release_and_full_top_level_xid8',
)
