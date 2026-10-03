"""Independent ACT0-T source candidates; all native behavior is UNRUN.
No product/new primitive import at collection. Two fresh TestCase classes are discovered; no incumbent class is rebound.
Current db_util/app/proof/import closure must be qualified before any run.
"""
import importlib
import builtins
import json
import os
import shutil
import tempfile
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock


class SetupBindingDebt(RuntimeError):
    """Unqualified/missing apparatus never earns an intended behavioral red."""


class ActivationEnclosure(unittest.TestCase):
    RELEASE = 'act0-witness-campus/v1'
    DESK = 'act0-fixture-desk'
    STORY = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
    UNMATCHED = 'no-unmatched-slot'
    ASK = ('ask_id','report_id','approval_id','leaf','channel','page_token',
           'state','claimant','sending_at','provider_ref','wire','window_ends_at',
           'answer','answered_at','unsure_at','why','created_at')
    # New fictional contacts. These are fixture endpoints, not campus settings.
    SLOTS = {
        'c1': ('act0-c1','Example Hall one entrance','act0-member-1','+15550101'),
        'c2': ('act0-c2','Example Hall two entrance','act0-member-2','+15550102'),
        'c3': ('act0-c3','Example Hall three entrance','act0-member-3','+15550103'),
        'c4': ('act0-c4','Example Hall four entrance','act0-member-4','+15550104'),
    }
    ACTIVE = ('active','work_done','protect_complete')
    CLOSED = ('closed_unverified','closed_unverified','protect_complete')

    @classmethod
    def setUpClass(cls):
        # Inspect retained ownership BEFORE import/reset/cleanup acquisition.
        if getattr(cls, "_quarantined", False) or any(t.is_alive() for t in getattr(cls, "_race_threads", ())):
            raise SetupBindingDebt("retained quarantine/live owner: no apparatus adoption")
        from packages.spine.tests import db_util
        # Direct owned start, no inherited setup or silent retention override.
        cls.db_util = db_util
        cls._race_threads=[]
        cls.addClassCleanup(cls._retire_owned_handle,db_util.stop_db)
        db_util.start_db()
        env = mock.patch.dict(os.environ, {
            'SPINE_DATABASE_URL': db_util.DSN,
            'SPINE_TENANT_ID': db_util.TENANT,
            'SPINE_SESSION_SECRET': 'fictional-act0-session-secret'})
        env.start()
        cls.addClassCleanup(cls._retire_owned_handle,env.stop)
        import psycopg
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.tests import test_verification as tv
        from packages.spine.tests import test_living_loop as ll
        from packages.spine.tests import test_cascade_wire as cw
        cls.tv, cls.ll, cls.cw, cls.psycopg = tv, ll, cw, psycopg
        if tv.T != db_util.TENANT or ll.T1 != db_util.TENANT:
            raise SetupBindingDebt('incumbent tenant binding differs')
        cls.T = db_util.TENANT
        cls.client = TestClient(app)
        cls.addClassCleanup(cls._retire_owned_handle,cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls._retire_owned_handle,cls.conn.close)
        cls.release, cls.entity, cls.serial, cls.proof = cls.RELEASE, {}, 0, None
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (cls.T,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1")
            row = cur.fetchone()
            if row is None:
                raise SetupBindingDebt('baseline ontology seed absent')
            cls.ontology = row[0]
            cur.execute("INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at,note) VALUES (%s,'graph',%s,'2026-08-13',%s)",
                        (cls.RELEASE,'fictional ACT0 witnesses','owned ACT0 fixture'))
            cur.execute("INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) VALUES (%s,%s,%s,%s)",
                        (cls.T,cls.RELEASE,cls.ontology,json.dumps({'source':'synthetic fixture','ingestion_run':'act0'})))
            nodes = [(cls.DESK,'duty_seat','Example Facilities')] + [
                (e,'entrance',label) for e,label,_member,_contact in cls.SLOTS.values()]
            for node,kind,label in nodes:
                cur.execute("INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s)",
                            (cls.T,cls.RELEASE,cls.ontology,node,kind,label,json.dumps({'source_document':'example-plan.pdf'})))
            for entrance,label,member,phone in cls.SLOTS.values():
                cur.execute("INSERT INTO spine.graph_edges (tenant_id,release_id,ontology_release,edge_type,src_node,dst_node,epistemic_class,provenance,attrs) VALUES (%s,%s,%s,'route_to',%s,%s,'asserted_fact',%s,%s)",
                            (cls.T,cls.RELEASE,cls.ontology,entrance,cls.DESK,json.dumps({'source_document':'example-plan.pdf'}),json.dumps({'issue_class':'access.entrance'})))
                cur.execute("INSERT INTO spine.memberships (tenant_id,member_ref,entity_ref,relation,valid_from,source,as_of,mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',%s,%s)",
                            (cls.T,member,entrance,cls.STORY-timedelta(days=30),cls.STORY-timedelta(hours=1),cls.STORY))
                for channel,endpoint in (('sms',phone),('email',member+'@example.edu')):
                    cur.execute("INSERT INTO spine.member_contacts (tenant_id,member_ref,channel,endpoint,source,as_of,mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                                (cls.T,member,channel,endpoint,cls.STORY-timedelta(hours=1),cls.STORY))
            cur.execute("UPDATE spine.tenants SET timezone=%s WHERE tenant_id=%s",('America/Los_Angeles',cls.T))
        cw.CascadeWire._set_quiet(cls,False)

    @classmethod
    def _retire_owned_handle(cls,callback):
        if any(t.is_alive() for t in cls._race_threads):
            raise SetupBindingDebt('live race participants: retain handles for qualified outer-owner retirement')
        callback()

    def _retire_connection(self,conn):
        type(self)._retire_owned_handle(conn.close)

    def setUp(self):
        if getattr(type(self),'_quarantined',False): raise SetupBindingDebt('unquiesced prior fixture; no further journey')
        self._synthetic(True)
        self.addCleanup(self._restore_fixture)

    def _restore_fixture(self):
        if getattr(type(self),'_quarantined',False):
            if any(t.is_alive() for t in type(self)._race_threads):
                raise SetupBindingDebt('quarantined live participants: no shared SQL or reuse')
            return  # Quiescence after the deadline does not authorize another journey.
        if not self.conn.closed:
            self.conn.rollback()
            self._q("SELECT set_config('app.tenant_id',%s,false)",self.T)
            self._synthetic(True)

    def _beat_errors(self,out,*,nonfictional_at_start=False,require_terminal=True):
        expected=({'emergency_handoff':'HandoffRefused: This handoff unit serves the fictional enclosure only.'}
                  if nonfictional_at_start else {})
        if out['errors']!=expected: raise SetupBindingDebt('unexpected actual organ error set')
        if 'terminal' not in out: raise SetupBindingDebt('terminal organ result absent')
        if require_terminal:
            if 'unconfigured' in out['terminal']: raise SetupBindingDebt('actual proof terminal organ did not run')
        elif out['terminal']!={'unconfigured':'sign + trusted_ca_pem (the anchor, and the authority the export is verified against)'}:
            raise SetupBindingDebt('proof-disabled lapse beat did not retain its actual seam boundary')

    def _q(self, sql, *params):
        return self.tv.RideBack._q(self,sql,*params)

    def _now(self):
        return self.tv.RideBack._now(self)

    def _sign_in(self, handle=None):
        return self.tv.RideBack._sign_in(self,self.tv.HANDLE if handle is None else handle)

    def _mind(self):
        return self.tv.RideBack._mind(self)

    def _authority(self):
        # Observe genuine temporary-directory acquisition solely for immediate
        # owned cleanup; do not replace generator/signer/outcome or filesystem.
        real = tempfile.mkdtemp
        def acquired(*args, **kwargs):
            where = real(*args,**kwargs)
            type(self).addClassCleanup(type(self)._retire_owned_handle, lambda: shutil.rmtree(where,True))
            return where
        with mock.patch.object(tempfile,'mkdtemp',side_effect=acquired):
            return self.tv.RideBack._authority(self)

    def _beat(self, adapter=None, *, mind=False, proof=False, window_at=None):
        return self.tv.RideBack._beat(self,adapter,mind=mind,proof=proof,window_at=window_at)

    def _wire(self):
        return self.tv.RideBack._wire(self)

    def _room(self, texts):
        return self.tv.RideBack._room(self,texts)

    def _walk(self, *specs):
        return self.tv.RideBack._walk(self,*specs)

    def _answer_clocks(self, cards):
        return self.tv.RideBack._answer_clocks(self,cards)

    def _tuple(self, card):
        return self.tv.RideBack._tuple(self,card)

    def _staged(self, card):
        return self.tv.RideBack._staged(self,card)

    def _asks(self, card):
        return self.tv.RideBack._asks(self,card)

    def _fixture_ask(self, c, state, **columns):
        return self.tv.RideBack._fixture_ask(self,c,state,**columns)

    def _synthetic(self, flag):
        return self.tv.RideBack._synthetic(self,flag)

    def _silent(self, c):
        return self.tv.RideBackWindowsEnd._silent(self,c)

    def _unobtainable(self, card):
        return self.tv.RideBackWindowsEnd._unobtainable(self,card)

    def _lapsed(self, slot):
        [c] = self._walk(slot)
        ask = self._silent(c)
        out = self._beat()
        self._beat_errors(out,require_terminal=False)
        self.assertEqual([(a['ask_id'],a['state']) for a in self._asks(c['card'])],[(ask,'lapsed')])
        self._answer_clocks([c['card']])
        self.assertEqual(self._tuple(c['card']),self.ACTIVE)
        return c,ask

    def _second(self):
        conn = self.psycopg.connect(self.db_util.DSN,autocommit=True)
        self.addCleanup(self._retire_connection,conn)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.T,))
        return conn

    def _assert_close(self, c, ask):
        self.assertEqual(self._tuple(c['card']),self.CLOSED)
        [seal] = self._unobtainable(c['card'])
        self.assertEqual((seal.get('ask_id'),seal.get('_actor')),
                         (ask,{'type':'system_job','ref':'worker.terminal'}))
        self.assertRegex(seal.get('export_sha256') or '',r'\A[0-9a-f]{64}\Z')
        self.assertEqual(self._q("SELECT count(*) FROM spine.checkpoints WHERE tenant_id=%s AND checkpoint_id::text=%s",self.T,seal.get('checkpoint_id'))[0][0],1)
        self.assertEqual([(a['ask_id'],a['state']) for a in self._asks(c['card'])],[(ask,'lapsed')])

    def test_E1_flip_before_selection_preserves_card_then_restores_proof(self):
        from packages.spine import ride_back
        c,ask = self._lapsed('c1')
        before = self._staged(c['card'])
        self._synthetic(False)
        out = self._beat(proof=True)
        self._beat_errors(out,nonfictional_at_start=True)
        # E1 intended assertion, reached through incumbent real behavior first.
        self.assertEqual(self._tuple(c['card']),self.ACTIVE)
        self.assertEqual(self._unobtainable(c['card']),[])
        self.assertEqual(self._staged(c['card']),before)
        with self.conn.cursor() as cur:
            self.assertNotIn(c['card'],ride_back.closable(cur,self.T))
        self.assertEqual([(a['ask_id'],a['state']) for a in self._asks(c['card'])],[(ask,'lapsed')])
        self._synthetic(True)
        restored = self._beat(proof=True)
        self._beat_errors(restored)
        self._assert_close(c,ask)
        _sign,_ca,ca_path = self._authority()
        # Exactly one unchanged standalone verification. No story spoof/capture bypass.
        events = self.ll.LivingLoop._skeptic(self,c['card'],ca_path)
        told=[]
        for event in events:
            payload=event.get('payload') or {}
            if isinstance(payload,str): payload=json.loads(payload)
            if event['card_id']==c['card'] and event['literal'].startswith('verification.'):
                told.append((event['literal'],event['actor_type'],event['actor_ref'],payload.get('ask_id')))
        self.assertEqual(told,[('verification.unobtainable','system_job','worker.terminal',ask)])

    def test_E2_committed_flip_after_actual_selection_refuses_commit(self):
        from packages.spine import ride_back
        c,ask = self._lapsed('c2')
        before=self._staged(c['card'])
        flip=self._second()
        real=ride_back.closable
        selected=[]
        def between(cur,tenant_id):
            candidates=real(cur,tenant_id)
            if tenant_id==self.T and c['card'] in candidates:
                self.assertFalse(selected,'target selected twice')
                selected.append(dict(candidates))
                with flip.transaction():
                    flip.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",(self.T,))
                self.assertEqual(flip.info.transaction_status,self.psycopg.pq.TransactionStatus.IDLE)
                self.assertIs(flip.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s",(self.T,)).fetchone()[0],False)
            return candidates
        try:
            with mock.patch.object(ride_back,'closable',side_effect=between):
                out=self._beat(proof=True)
            if not selected: raise SetupBindingDebt('real target selection never occurred')
            self._beat_errors(out)
            self.assertEqual(self._tuple(c['card']),self.ACTIVE)
            self.assertEqual(self._unobtainable(c['card']),[])
            self.assertEqual(self._staged(c['card']),before)
            holds=[h for h in out['terminal']['held'] if h['card_id']==c['card']]
            self.assertEqual(len(holds),1,holds)
            self.assertEqual(holds[0]['layer'],'enclosure')
            self.assertEqual(holds[0]['detail'],'not_fictional')
        finally:
            flip.rollback()
            self._synthetic(True)

    def test_E3_actual_tenant_lock_orders_close_before_flip(self):
        from packages.spine import worker
        c,ask=self._lapsed('c3')
        self._authority()  # Before threading: one local authority and no patch races.
        flip=self._second()
        owner_pid=self.conn.info.backend_pid
        flip_pid=flip.info.backend_pid
        entered=threading.Event(); release=threading.Event(); flip_started=threading.Event()
        errors=[]; output=[]; seen=[]
        real=worker.commit_action
        def stopped(conn,tenant_id,card_id,action,*args,**kwargs):
            if tenant_id==self.T and card_id==c['card'] and action=='close_unverified':
                entered.set()
                if not release.wait(10):
                    raise SetupBindingDebt('terminal scheduling barrier timeout')
            return real(conn,tenant_id,card_id,action,*args,**kwargs)
        def terminal():
            try: output.append(self._beat(proof=True))
            except BaseException as exc: errors.append(exc)
        def flipper():
            try:
                flip_started.set()
                with flip.transaction():
                    flip.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",(self.T,))
                    seen.append(flip.execute("SELECT base,resolve,protect FROM spine.cards WHERE tenant_id=%s AND card_id=%s",(self.T,c['card'])).fetchone())
                    seen.append(flip.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='verification.unobtainable'",(self.T,c['card'])).fetchone()[0])
            except BaseException as exc: errors.append(exc)
        t=threading.Thread(target=terminal,daemon=True); f=threading.Thread(target=flipper,daemon=True)
        type(self)._race_threads=[t,f]
        started_f=False; join_deadline=None
        def join_remaining(thread):
            if thread.ident is not None and thread.is_alive():
                thread.join(max(0.0, join_deadline-time.monotonic()))
        try:
            with mock.patch.object(worker,'commit_action',side_effect=stopped):
                t.start()
                if not entered.wait(10): raise SetupBindingDebt('real target commit entry not reached')
                f.start();started_f=True
                if not flip_started.wait(10): raise SetupBindingDebt('flip thread not scheduled')
                end=time.monotonic()+10
                waiting=False
                while time.monotonic()<end and f.is_alive():
                    # Owner is paused in Python, with no concurrent SQL. This is
                    # real backend observation on the same two-connection apparatus.
                    row=self._q("SELECT wait_event_type,pg_blocking_pids(pid) FROM pg_stat_activity WHERE pid=%s",flip_pid)
                    if row and row[0][0]=='Lock' and owner_pid in row[0][1]:
                        waiting=True;break
                    time.sleep(0.02)
                self.assertTrue(waiting,'E3: real flip backend never waited on terminal owner')
                release.set(); join_deadline=time.monotonic()+30
                join_remaining(t);join_remaining(f)
                if t.is_alive() or f.is_alive(): raise SetupBindingDebt('race join timeout')
            if errors: raise errors[0]
            [out]=output
            self._beat_errors(out)
            self.assertEqual(seen,[self.CLOSED,1],'native close not visible before flip commit')
            self._assert_close(c,ask)
            self.assertIs(self._q("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s",self.T)[0][0],False)
            again=self._beat(proof=True)
            self._beat_errors(again,nonfictional_at_start=True)
            self.assertEqual(len(self._unobtainable(c['card'])),1)
        finally:
            release.set()
            if join_deadline is None: join_deadline=time.monotonic()+30
            retirement_errors=[]
            if t.is_alive() or (started_f and f.is_alive()):
                for connection in (self.conn,flip):
                    try: connection.cancel()
                    except BaseException as exc: retirement_errors.append(exc)
            try:
                for thread in ([t,f] if started_f else [t]):
                    try: join_remaining(thread)
                    except BaseException as exc: retirement_errors.append(exc)
            finally:
                live=t.is_alive() or (started_f and f.is_alive())
                if live: type(self)._quarantined=True
            if live:
                if retirement_errors:
                    raise SetupBindingDebt('live participants after failed cancellation/join; retain retirement responsibility') from retirement_errors[0]
                raise SetupBindingDebt('race participants did not quiesce within shared join bound; quarantine fixture')
            flip.rollback();self.conn.rollback()
            self._synthetic(True)
            if retirement_errors: raise retirement_errors[0]

    def test_E4_direct_closable_context_refusal_and_valid_control(self):
        from packages.spine import ride_back
        c,ask=self._lapsed('c4')
        before=self._staged(c['card'])
        # The admitted existing tenant guard raises ValueError; native/setup
        # failures are not caught as successful context refusals.
        for label,value in [('unset',''),('malformed','not-a-tenant'),('mismatch',str(uuid.uuid4()))]:
            with self.subTest(context=label):
                try:
                    self._q("SELECT set_config('app.tenant_id',%s,false)",value)
                    with self.conn.cursor() as cur:
                        with self.assertRaises(ValueError) as caught:
                            ride_back.closable(cur,self.T)
                    self.assertIn('tenant',str(caught.exception))
                finally:
                    self.conn.rollback()
                    self._q("SELECT set_config('app.tenant_id',%s,false)",self.T)
                self.assertEqual(self._staged(c['card']),before)
                self.assertEqual(self._tuple(c['card']),self.ACTIVE)
        with self.conn.cursor() as cur:
            self.assertEqual(ride_back.closable(cur,self.T).get(c['card']),ask)


class ActivationPrimitive(unittest.TestCase):
    """New-interface controls: absent primitive is setup debt, never a red."""
    @classmethod
    def setUpClass(cls):
        from packages.spine.tests import db_util
        if getattr(ActivationEnclosure,'_quarantined',False) or any(t.is_alive() for t in getattr(ActivationEnclosure,'_race_threads',())):
            raise SetupBindingDebt('prior enclosure apparatus still has live participants; do not adopt')
        cls.db_util=db_util
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        import psycopg
        cls.conn=psycopg.connect(db_util.DSN,autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.T=db_util.TENANT
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(cls.T,))
        try: cls.enclosure=importlib.import_module('packages.spine.enclosure')
        except ModuleNotFoundError as exc:
            raise SetupBindingDebt('primitive interface unimplemented') from exc
        for name in ('require_enclosure','EnclosureRefused','DeclarationError'):
            if not hasattr(cls.enclosure,name):raise SetupBindingDebt('primitive interface unbound: '+name)

    def test_P01_literal_fictional_select_and_real_refusal(self):
        with self.conn.cursor() as cur:
            self.conn.execute("UPDATE spine.tenants SET synthetic=true WHERE tenant_id=%s",(self.T,))
            self.enclosure.require_enclosure(cur,tenant_id=self.T,capability='ride_back.terminal',purpose='terminal_select')
            try:
                self.conn.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",(self.T,))
                with self.assertRaises(self.enclosure.EnclosureRefused) as caught:
                    self.enclosure.require_enclosure(cur,tenant_id=self.T,capability='ride_back.terminal',purpose='terminal_select')
                self.assertEqual(caught.exception.code,'not_fictional')
            finally:self.conn.execute("UPDATE spine.tenants SET synthetic=true WHERE tenant_id=%s",(self.T,))

    def test_P02_unknown_capability_and_purpose_are_declaration_errors(self):
        for cap,purpose in [('unknown','terminal_select'),('ride_back.terminal','unknown')]:
            with self.subTest(capability=cap,purpose=purpose),self.conn.cursor() as cur:
                with self.assertRaises(self.enclosure.DeclarationError):
                    self.enclosure.require_enclosure(cur,tenant_id=self.T,capability=cap,purpose=purpose)

    def test_P03_commit_requires_retaining_transaction_then_accepts(self):
        with self.conn.cursor() as cur:
            with self.assertRaises(self.enclosure.EnclosureRefused) as caught:
                self.enclosure.require_enclosure(cur,tenant_id=self.T,capability='ride_back.terminal',purpose='terminal_commit')
            self.assertEqual(caught.exception.code,'transaction_required')
        with self.conn.transaction(),self.conn.cursor() as cur:
            self.enclosure.require_enclosure(cur,tenant_id=self.T,capability='ride_back.terminal',purpose='terminal_commit')


class ActivationOwnership(unittest.TestCase):
    """Pure entry refusal control; no database/imported fixture is acquired."""
    def test_Q01_retained_class_ownership_refuses_before_any_acquisition(self):
        # Never replace or touch a real retained apparatus, even for this probe.
        if getattr(ActivationEnclosure,'_quarantined',False) or any(t.is_alive() for t in getattr(ActivationEnclosure,'_race_threads',())):
            raise SetupBindingDebt('real retained owner: isolated entry probe cannot proceed')
        real_import=builtins.__import__
        class Participant:
            def __init__(self,alive): self.alive=alive
            def is_alive(self): return self.alive
        imports=[]
        def disallow_fixture(name,*args,**kwargs):
            if name.startswith('packages.spine'):
                imports.append(name)
                raise AssertionError('apparatus import preceded retained ownership refusal')
            return real_import(name,*args,**kwargs)
        for quarantined,alive in ((True,True),(True,False),(False,True)):
            with self.subTest(quarantined=quarantined,alive=alive):
                # A fresh non-TestCase probe receives the actual classmethod's
                # function. It has no inherited setup, resources or cleanup.
                class Probe: pass
                participants=[Participant(alive)];connection=object();client=object();proof=object()
                Probe._quarantined=quarantined;Probe._race_threads=participants
                Probe.conn=connection;Probe.client=client;Probe.proof=proof
                with mock.patch.object(builtins,'__import__',side_effect=disallow_fixture):
                    with self.assertRaises(SetupBindingDebt):ActivationEnclosure.setUpClass.__func__(Probe)
                self.assertEqual(imports,[])
                self.assertIs(Probe._race_threads,participants)
                self.assertIs(Probe.conn,connection);self.assertIs(Probe.client,client);self.assertIs(Probe.proof,proof)
                self.assertEqual(Probe._quarantined,quarantined)
