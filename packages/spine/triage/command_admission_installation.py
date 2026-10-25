"""Closed owned test-provider installation control. STATIC; all tests UNRUN.

Acquisition never reconciles. Explicit control methods alone advance durable
phases. No HTTP service, caller receipt or detached lease is traffic authority.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import timedelta
from functools import wraps
import hashlib
import json
import re
import threading
import uuid

from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import (
    InstallationDeclaration, _DurableLease, _stamp, _parse)
from packages.spine.triage.command_retained_fixture import _raise_store_failure
from packages.spine.triage.command_admission_policy import validate_proposed_profile_pins, PolicySourceUnavailable
from packages.spine.triage.command_admission_ownership import JointAdmissionStores
from packages.spine.triage.command_admission_journal import (
    AdmissionKeyJournal, CanonicalIntention, canonical_bytes, canonical_digest,
    public_inventory, legacy_declaration, legacy_head_digest, anchor_basis,
    generation_wire, selection_for, _TABLE, _COLUMNS, _purpose, _generation,
    validate_current_applied_observation)
from packages.spine.triage.command_admission_postgres import (
    PostgresAdmissionPhases, UnsupportedReadyCatalog, _same, _restore_ready)
from packages.spine.triage.holds_reservations import IssuanceGeneration, PURPOSE


def _refuse(): raise tc.ServiceUnavailable()


class UnsupportedStorageLineage(tc.ServiceUnavailable):
    """Explicit owned selected-restore A/H/G resolver remains unimplemented."""
    pass


def _control_operation(method):
    @wraps(method)
    def serial(self,*args,**kwargs):
        budget=kwargs.get('budget')
        if type(budget) is not tc.Budget:_refuse()
        with self._joint.operation():
            acquired=self._control_lock.acquire(timeout=budget.remaining_ms()/1000)
            if not acquired:_refuse()
            try:
                tc._outer_idle(self._p._conn)
                return method(self,*args,**kwargs)
            finally:self._control_lock.release()
    return serial


class OwnedAdmissionInstallation:
    def __init__(self): _refuse()

    @classmethod
    def open_transition_existing(cls,conn,*,declaration,profile,key_path,retained_path,budget):
        if cls is not OwnedAdmissionInstallation or type(declaration) is not InstallationDeclaration or type(budget) is not tc.Budget: _refuse()
        try: validate_proposed_profile_pins(profile)
        except PolicySourceUnavailable: _refuse()
        tc._outer_idle(conn);obj=cls.__new__(cls)
        obj._profile=canonical_bytes(profile).decode('utf-8');obj._joint=None;obj._p=None;obj._control_lock=threading.RLock()
        try:
            obj._joint=JointAdmissionStores.open_existing(declaration=declaration,
                key_path=key_path,retained_path=retained_path,budget=budget)
            obj._p=PostgresAdmissionPhases.borrow(conn,keys=obj._joint.keys,retained=obj._joint.retained)
            obj._p._installation=obj
            obj._assert_bound(obj._p);budget.remaining_ms();return obj
        except BaseException as failure:
            failures=[]
            if obj._joint is not None:
                try: obj.close(budget=budget)
                except BaseException as secondary: failures.append(('close_owned_installation',secondary))
            _raise_store_failure(failure,scope='acquisition',failures=failures,owners=(obj,))

    @classmethod
    def open_existing(cls,conn,**kwargs):
        obj=cls.open_transition_existing(conn,**kwargs)
        try:
            obj.observe_ready(budget=kwargs['budget']);return obj
        except BaseException as failure:
            failures=[]
            try: obj.close(budget=kwargs['budget'])
            except BaseException as secondary: failures.append(('close_nonready_installation',secondary))
            _raise_store_failure(failure,scope='acquisition',failures=failures,owners=(obj,))

    @property
    def profile(self): return json.loads(self._profile)

    def __repr__(self): return '<OwnedAdmissionInstallation test-only>'

    def _assert_bound(self,phases):
        if (type(self) is not OwnedAdmissionInstallation or type(phases) is not PostgresAdmissionPhases
                or getattr(phases,'_installation',None) is not self or self._joint is None): _refuse()
        self._joint._require_live()
        if phases._keys is not self._joint.keys or phases._retained is not self._joint.retained: _refuse()
        if type(phases._conn) is not tc.psycopg.Connection: _refuse()
        try: validate_proposed_profile_pins(self.profile)
        except PolicySourceUnavailable: _refuse()
        phases._owners()

    def close(self,*,budget=None):
        # P is borrowed; only the exact joint owner closes physical K/R. Do not
        # revoke P before a live operation drains: its deferred readback owns it.
        if self._joint is None: return True
        done=self._joint.close(budget=budget)
        if done and self._p is not None:self._p.close()
        return done

    def _checkpoint(self,label): pass

    def _identity_request(self):
        o=self._joint._owner;d=o.declaration
        return {'tenant_id':d.tenant_id,'installation_id':d.installation_id,
            'retained_store_id':d.retained_store_id,'installation_identity_digest':canonical_digest(o._identity),
            'new_profile':self.profile}

    def _current(self,budget):
        o=self._joint._owner;k=self._joint.keys
        with o._transaction(budget,read_only=True):
            tables={r[0] for r in o._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if _TABLE in tables:
                head,pending=k._state(budget)
                if pending is not None: _refuse()
                if head is None: _refuse()
                record=k._lookup(head['transition_id'])
                return head,deepcopy(record[2])
            old,pending=o._legacy_transition_state()
            if old is None or pending is not None: _refuse()
            return None,deepcopy(old)

    def _successor(self,old_head,kind,added_keys,budget):
        o=self._joint._owner;k=self._joint.keys
        with o._transaction(budget,read_only=True):
            exists=o._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(_TABLE,)).fetchone()
            if not exists:return None
            k._state(budget)
            rows=o._db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE predecessor_digest=? LIMIT 2',(old_head,)).fetchall()
            if not rows:return None
            if len(rows)!=1:_refuse()
            i,old,new,applied=k._record(rows[0]);v=i.value()
            if v['kind']!=kind or not _same(v['new_profile'],self.profile):_refuse()
            expected={r['key_id']:r for r in v['added_keys']}
            wanted={r['key_id']:{'key_id':r['key_id'],'purpose':_purpose(r['key_id']),
                'material_sha256':hashlib.sha256(bytes.fromhex(r['material'])).hexdigest()} for r in added_keys}
            if expected!=wanted:_refuse()
            return i

    def _plan(self,cur,c,head,old,kind,added_keys,budget,*,allocation=None):
        o=self._joint._owner;d=o.declaration;identity=canonical_digest(o._identity)
        profile=self.profile;public_old=public_inventory(old)
        old_profile=head['profile'] if head else legacy_declaration(o,old)
        old_basis=head['anchor_basis'] if head else None;old_g=head['generation'] if head else None
        old_head=canonical_digest(head) if head else legacy_head_digest(identity,public_old)
        if kind=='issuance-renewal' and (head is None or not _same(old_profile,profile)):_refuse()
        # A reduction with outstanding protocol obligations needs its exact new
        # protocol inventory guard; this source does not infer absence from rows.
        if head and not set(old_profile['classes'])<=set(profile['classes']):_refuse()
        cur.execute('SELECT clock_timestamp()');activated=cur.fetchone()[0]
        receipt=_restore_ready(c);store=o.retained
        with store._transaction(budget.remaining_ms()):
            scan=store._scan(d.tenant_id)
            if store._db.execute("SELECT 1 FROM retained_restore_sessions WHERE tenant=? AND state='pending' LIMIT 1",(d.tenant_id,)).fetchone():_refuse()
            if receipt is None:
                baseline=max(scan['baselines'],key=lambda row:row[2])
                if baseline[0]!=old['epoch']:_refuse()
                source=json.loads(baseline[4])
            else:
                store._ready_match(d.tenant_id,receipt,require_established=True);source=receipt
            checkpoint=scan['upper']
        new=deepcopy(old)
        if added_keys:
            new['revision']+=1
            for supplied in added_keys:
                if type(supplied) is not dict or set(supplied)!={'key_id','material'}:_refuse()
                purpose=_purpose(supplied['key_id'])
                if any(k['key_id']==supplied['key_id'] for k in new['keys']):_refuse()
                for k in new['keys']:
                    if _purpose(k['key_id'])==purpose and k['state']=='current':
                        if purpose!=PURPOSE:_refuse()
                        k['state']='lookup'
                new['keys'].append({'key_id':supplied['key_id'],'material':supplied['material'],
                    'state':'current','revision':new['revision'],'created_at':_stamp(activated)})
            new['keys'].sort(key=lambda k:k['key_id'])
        public_new=public_inventory(new);transition=str(uuid.uuid4())
        basis=anchor_basis(identity,profile,public_new,canonical_digest(source),transition) if kind=='profile-change' else old_basis
        tokens=[k for k in public_new['keys'] if k['purpose']==PURPOSE and k['state']=='current']
        if len(tokens)!=1:_refuse()
        token=tokens[0];old_tokens=[k for k in public_old['keys'] if k['purpose']==PURPOSE and k['state']=='current']
        generation=generation_wire(IssuanceGeneration(
            generation_id=str(uuid.uuid4()) if allocation is None else allocation['generation_id'],
            installation_identity_digest=identity,store_identity_digest=canonical_digest({'retained_store_id':d.retained_store_id}),
            profile_generation=profile['generation'],profile_policy_digest=profile['admission_policy_digest'],
            profile_anchor_digest=canonical_digest(basis),token_key_id=token['key_id'],activated_at=activated,
            hard_not_after=activated+timedelta(seconds=tc.SETTINGS['TC-RECOVER'][1]),
            predecessor_digest=canonical_digest(old_g) if old_g else old_head,transition_id=transition))
        v={'format':'holds-admission-transition/v1','kind':kind,'transition_id':transition,
            'tenant_id':d.tenant_id,'installation_id':d.installation_id,'installation_identity_digest':identity,
            'retained_store_id':d.retained_store_id,'old_head_digest':old_head,'old_profile':old_profile,
            'new_profile':profile,'old_profile_digest':canonical_digest(old_profile),'new_profile_digest':canonical_digest(profile),
            'old_inventory':public_old,'new_inventory':public_new,'old_generation':old_g,'target_generation_plan':generation,
            'old_anchor_basis':old_basis,'new_anchor_basis':basis,
            'lineage':{'settings_sha256':old['settings'],'restore_epoch':old['epoch'],
                'source_ready_digest':canonical_digest(source),'retained_checkpoint':checkpoint,
                'safety_revision':c['safety_revision'],'predecessor_transition_digest':head['intention_digest'] if head else None},
            'added_keys':[{'key_id':r['key_id'],'purpose':_purpose(r['key_id']),
                'material_sha256':hashlib.sha256(bytes.fromhex(r['material'])).hexdigest()} for r in added_keys],
            'token_key_selection':{'old_key_id':old_tokens[0]['key_id'] if old_tokens else None,
                'new_key_id':token['key_id'],'material_sha256':token['material_sha256']}}
        v['added_keys'].sort(key=lambda r:r['key_id'])
        intention=CanonicalIntention.from_mapping(v)
        self._p._old(intention,v,cur,c,budget)
        return intention,old,new

    def _begin(self,kind,expected,added_keys,budget):
        self._assert_bound(self._p)
        if type(added_keys) is not list:_refuse()
        ids=[]
        for record in added_keys:
            if (type(record) is not dict or set(record)!={'key_id','material'}
                    or type(record['key_id']) is not str or type(record['material']) is not str
                    or re.fullmatch('[0-9a-f]{64}',record['material']) is None):_refuse()
            if kind=='issuance-renewal' and _purpose(record['key_id'])!=PURPOSE:_refuse()
            ids.append(record['key_id'])
        if ids!=sorted(set(ids)):_refuse()
        if kind=='issuance-renewal':_generation(expected)
        with self._joint.operation():
            tc._outer_idle(self._p._conn)
            with self._p._conn.transaction():
                with self._p._entry(self._identity_request(),budget) as (cur,c):
                    # Real local operation drain, after P excludes other fenced
                    # transactions and before any independent intent is written.
                    with self._joint._condition:
                        if self._joint._active!=1:_refuse()
                    if kind=='profile-change': old_head=expected
                    else:
                        o=self._joint._owner
                        with o._transaction(budget,read_only=True):
                            prior=self._joint.keys._lookup(expected['transition_id'])
                            if not _same(prior[3]['head']['generation'],expected):_refuse()
                            old_head=canonical_digest(prior[3]['head'])
                    intention=self._successor(old_head,kind,added_keys,budget)
                    if intention is None:
                        head,old=self._current(budget)
                        if kind=='issuance-renewal' and (head is None or not _same(head['generation'],expected)):_refuse()
                        actual=canonical_digest(head) if head else legacy_head_digest(canonical_digest(self._joint._owner._identity),public_inventory(old))
                        if actual!=old_head:_refuse()
                        # Only an explicit NEW successor enables allocation. The
                        # original bootstrap stays v4; exact lost-ACK successors
                        # returned above never plan, recapture or consume serials.
                        allocation=None if head is None else self._joint.keys.plan_generation_allocation(budget=budget)
                        built=self._plan(cur,c,head,old,kind,added_keys,budget,allocation=allocation)
                        if allocation is None:
                            AdmissionKeyJournal.capture(self._joint._owner,*built,budget=budget)
                        else:
                            AdmissionKeyJournal.capture_allocated(self._joint._owner,*built,allocation=allocation,budget=budget)
                        self._checkpoint('W1_committed')
                        intention=built[0]
            budget.remaining_ms();return intention

    @_control_operation
    def begin_profile_change(self,*,expected_head_digest,added_keys,budget):
        return self._begin('profile-change',expected_head_digest,added_keys,budget)

    @_control_operation
    def renew_issuance_generation(self,*,expected_generation,new_token=None,budget):
        return self._begin('issuance-renewal',expected_generation,[] if new_token is None else [new_token],budget)

    @_control_operation
    def reconcile(self,selection,*,transition_id=None,budget):
        self._assert_bound(self._p)
        with self._joint.operation():
            observed=self._joint.keys.observe(selection,transition_id=transition_id,budget=budget)
            if observed['disposition']=='applied-superseded':_refuse()
            intention=observed['intention'];i=intention.value()
            if not _same(i['new_profile'],self.profile):_refuse()
            # Observe current P before choosing a branch; each mutating method
            # reacquires and revalidates its own actual exclusive fence.
            with self._p._conn.transaction():
                with self._p._entry(i,budget) as (cur,c):records=self._p._phases(cur,intention)
            if 'READY' in records:return self._p.read_ready(intention,budget=budget)
            if 'FENCED' not in records:
                if observed['disposition']!='pending':_refuse()
                self._p.read_old(intention,budget=budget)
                self._p.fence(intention,budget=budget);self._checkpoint('W2_committed')
            # W3 executes while the real P fence remains held and obtains only
            # actual current K pending, actual committed P and actual R source.
            with self._p._conn.transaction():
                with self._p._entry(i,budget) as (cur,c):
                    records=self._p._phases(cur,intention)
                    if 'APPLIED' not in records:
                        self._p._current(cur,i,c,records['FENCED'],'FENCED')
                        key=self._p._key(intention,budget,pending=True)
                        source=self._p._retained_source(i,c,budget)
                        cur.execute('SELECT txid_current()');read=cur.fetchone()[0]
                        fenced={'format':'holds-admission-p-fenced-readback/v1',
                            'fenced_row':records['FENCED']['row'],'read_transaction':read}
                        self._joint.retained.prepare(intention,key_pending=key,fenced_readback=fenced,
                            source_ready_receipt=source,safety_revision=c['safety_revision'],remaining_ms=budget.remaining_ms())
            self._checkpoint('W3_committed')
            if 'APPLIED' not in records:
                self._p.apply(intention,budget=budget);self._checkpoint('W4_committed')
            readback=self._p.read_resume_applied(intention,budget=budget)
            with self._p._conn.transaction():
                with self._p._entry(i,budget) as (cur,c):
                    self._p._current_context_locked(intention,i,cur,c,budget,preparing=True,require_live_generation=False)
                    applied=self._joint.keys.apply_committed(i['transition_id'],readback,budget=budget)
                    self._checkpoint('W5_committed')
                    self._joint.retained.ready(intention,committed_readback=readback,key_applied=applied,
                        remaining_ms=budget.remaining_ms())
                    self._checkpoint('W6_committed')
            result=self._p.publish_ready(intention,budget=budget)
            self._checkpoint('W7_observed');budget.remaining_ms();return result

    @_control_operation
    def observe_ready(self,*,budget,require_live_generation=False):
        self._assert_bound(self._p)
        with self._joint.operation():
            head=self._joint.keys.current_head(budget=budget)
            if head is None or not _same(head['profile'],self.profile):_refuse()
            with self._joint._owner._transaction(budget,read_only=True):
                intention=self._joint.keys._lookup(head['transition_id'])[0]
            return self._p.read_ready(intention,budget=budget,require_live_generation=require_live_generation)

    @contextmanager
    def transaction(self,conn,*,purpose,access,budget):
        """Actual operation connection/fence; leases outlive its outer COMMIT.

        This is an internal source seam. Existing API/domain/lifecycle consumers
        have not been widened by this context. A returned DATA dict is not used.
        """
        if access not in ('request','storage') or type(budget) is not tc.Budget:_refuse()
        with self._joint.operation():
            phases=PostgresAdmissionPhases.borrow(conn,keys=self._joint.keys,retained=self._joint.retained)
            phases._installation=self;context=None
            try:
                head=self._joint.keys.current_head(budget=budget)
                if head is None or not _same(head['profile'],self.profile):_refuse()
                with self._joint._owner._transaction(budget,read_only=True):
                    intention=self._joint.keys._lookup(head['transition_id'])[0]
                # Context owns leases outside the SQL transaction. No awaiter
                # cancellation can release them before synchronous final exit.
                with conn.transaction():
                    with phases._entry(intention.value(),budget) as (cur,c):
                        phases._require_complete_ready_catalog(cur)
                        proof=phases._current_context_locked(intention,intention.value(),cur,c,budget,
                            phase='READY',require_live_generation=access=='request')
                        allowed=self.profile['request_purposes' if access=='request' else 'storage_purposes']
                        if purpose not in allowed or (access=='request' and purpose==tc.PURPOSE and c['synthetic'] is not True):_refuse()
                        context=_AdmittedTransaction._create(self,phases,cur,c,intention,proof,purpose,access,budget)
                        yield context
                        context._check();budget.remaining_ms()
                budget.remaining_ms()
            finally:
                if context is not None:context._release()
                phases.close()


    @contextmanager
    def holds_transaction(self,conn,*,tenant_id,operation,budget):
        """Fixed owned Holds operation; leases outlive actual outer COMMIT.

        Never enters the legacy service transaction or accepts detached proof.
        Positive entry remains categorically closed in the selected P source.
        """
        if (type(self) is not OwnedAdmissionInstallation or type(budget) is not tc.Budget
                or type(operation) is not str or operation not in _HOLDS_REQUEST_OPERATIONS
                or tenant_id!=self._joint._owner.declaration.tenant_id):_refuse()
        tc._outer_idle(conn)
        with self._joint.operation():
            phases=None;context=None;primary=None;failures=[]
            try:
                phases=PostgresAdmissionPhases.borrow(conn,keys=self._joint.keys,retained=self._joint.retained)
                phases._installation=self;self._assert_bound(phases)
                with self._joint._owner._transaction(budget,read_only=True):
                    head,pending=self._joint.keys._state(budget)
                    if pending is not None or head is None or not _same(head['profile'],self.profile):_refuse()
                    intention=self._joint.keys._lookup(head['transition_id'])[0]
                with conn.transaction():
                    with phases._entry(intention.value(),budget) as (cur,control):
                        proof=phases._holds_request_locked(intention,cur,control,operation,budget)
                        context=_AdmittedTransaction._create(self,phases,cur,control,intention,proof,None,'holds-request',budget)
                        context._holds_operation=operation
                        context._check_holds(tenant=tenant_id,budget=budget,conn=conn)
                        yield context
                        context._check_holds(tenant=tenant_id,budget=budget,conn=conn)
                        phases._holds_request_locked(intention,cur,control,operation,budget)
                        budget.remaining_ms()
                budget.remaining_ms()  # still inside joint operation, leases live
            except BaseException as failure:primary=failure
            finally:
                if context is not None:
                    try:context._release()
                    except BaseException as failure:failures.append(('release_holds_context',failure))
                if phases is not None:
                    try:phases.close()
                    except BaseException as failure:failures.append(('close_borrowed_holds_P',failure))
            if not failures and isinstance(primary,(tc._AssociationChanged,tc.CommandUnavailable,
                    tc.BindingMismatch,tc.CommandNotFinal,UnsupportedReadyCatalog)):
                raise primary
            if primary is not None or failures:
                _raise_store_failure(primary if primary is not None else failures[0][1],
                    scope='operation',failures=failures,owners=(self,))

    @contextmanager
    def storage_transaction(self,conn,*,tenant_id,retained,keyring,budget,operation):
        """Own one actual storage transaction; never reuse startup P authority.

        The P storage proof is a separate closed prerequisite. Its absence is
        unavailable, never a fallback through ready-only entry or old synthetic
        admission. Every invocation owns its outer transaction and private view.
        """
        from packages.spine.triage.command_admission_retained import _storage_journal
        if (type(self) is not OwnedAdmissionInstallation or type(budget) is not tc.Budget
                or type(operation) is not str or operation not in _STORAGE_OPERATIONS
                or tenant_id!=self._joint._owner.declaration.tenant_id
                or keyring is not None and keyring is not self):_refuse()
        journal=_storage_journal(retained,self)
        # Legacy restore_source/prepare/readback cannot establish new A/H/G
        # selected-restore lineage. Do not mint an unrelated random session or
        # advance only PG/R through those inherited None-keyring branches.
        if operation in ('restore-begin','restore-reconcile','restore-finalize','restore-visit'):
            raise UnsupportedStorageLineage()
        tc._outer_idle(conn)
        with self._joint.operation():
            phases=None;context=None;primary=None;failures=[]
            try:
                phases=PostgresAdmissionPhases.borrow(conn,keys=self._joint.keys,retained=journal)
                phases._installation=self;self._assert_bound(phases)
                with self._joint._owner._transaction(budget,read_only=True):
                    head,pending=self._joint.keys._state(budget)
                    if pending is not None:intention=pending[0]
                    elif head is not None:intention=self._joint.keys._lookup(head['transition_id'])[0]
                    else:_refuse()
                if not _same(intention.value()['new_profile'],self.profile):_refuse()
                # Fixed exact P class, no caller callback/provider hook. Until
                # its separately owned proof exists the operation stays closed.
                if not hasattr(PostgresAdmissionPhases,'_storage_entry'):_refuse()
                with conn.transaction():
                    with phases._storage_entry(intention,operation=operation,budget=budget) as (cur,c,proof):
                        phases._require_complete_ready_catalog(cur)
                        context=_AdmittedTransaction._create(self,phases,cur,c,intention,proof,None,'storage',budget)
                        context._operation=operation
                        context._check_storage()
                        yield context
                        context._check_storage();budget.remaining_ms()
                # Context and copied leases remain active through COMMIT,
                # deferred checks and this post-commit budget observation.
                budget.remaining_ms()
            except BaseException as failure:
                primary=failure
            finally:
                if context is not None:
                    try:context._release()
                    except BaseException as failure:failures.append(('release_storage_context',failure))
                if phases is not None:
                    try:phases.close()
                    except BaseException as failure:failures.append(('close_borrowed_storage_P',failure))
            if primary is not None or failures:
                _raise_store_failure(primary if primary is not None else failures[0][1],
                    scope='operation',failures=failures,owners=(self,))

    def storage_cadence(self,conn,*,tenant_id,retained,budget,limit):
        """Debt is already committed. Inspect every declared storage purpose.

        Current-H binding-key lineage/retirement and generation obligations are
        not implemented by legacy rotate_or_retire. Due work refuses explicitly;
        no public deterministic material, new G or success count is invented.
        """
        if type(limit) is not int or not 0<=limit<=tc.SETTINGS['TC-PURGE'][1]:_refuse()
        if limit==0:return 0
        with self.storage_transaction(conn,tenant_id=tenant_id,retained=retained,keyring=self,
                budget=budget,operation='cadence') as context:
            cur=context._cur;now=tc._now(cur)
            for purpose in context.storage_purposes:
                cur.execute("SELECT key_id,created_at FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND state='current'",(tenant_id,purpose))
                current=cur.fetchall()
                if len(current)!=1:_refuse()
                cur.execute("SELECT k.key_id FROM spine.triage_command_keys_private k WHERE k.tenant_id=%s AND k.purpose=%s AND k.state='lookup' ORDER BY k.key_id LIMIT %s",(tenant_id,purpose,limit))
                lookup=cur.fetchall()
                # This enumerates held/hidden bindings too. A zero count is
                # never the token-purpose generation-retirement proof.
                for row in lookup:
                    cur.execute('SELECT count(*) FROM spine.triage_command_binding_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s',(tenant_id,purpose,row[0]))
                    if cur.fetchone()[0]==0:_refuse()  # exact lineage transition owed
                if now>=current[0][1]+timedelta(seconds=tc.SETTINGS['TC-KEY'][1]):_refuse()
        return 0


_HOLDS_REQUEST_OPERATIONS=frozenset(('reserve','prepare-reserved','close-reserved',
    'execute','recover','discover','cancel','acknowledge'))

_STORAGE_OPERATIONS=frozenset(('candidates','group','completion','accounting','debt','cadence',
    'safety-open','safety-close','restore-begin','restore-reconcile','restore-finalize','restore-visit'))


class _AdmittedTransaction:
    """Private transaction-local key use, never a reusable approval object."""
    def __init__(self):_refuse()

    @classmethod
    def _create(cls,owner,phases,cur,control,intention,proof,purpose,access,budget):
        if cls is not _AdmittedTransaction:_refuse()
        owner._assert_bound(phases)
        obj=cls.__new__(cls);obj._owner=owner;obj._phases=phases;obj._cur=cur
        obj._control=control;obj._intention=intention;obj._proof=proof
        obj._purpose=purpose;obj._access=access;obj._budget=budget;obj._active=True;obj._leases=[];obj._thread=threading.get_ident()
        if access=='storage' and purpose is None:
            if (type(cur) is not tc._BudgetCursor or cur.budget is not budget
                    or cur.connection.budget is not budget or cur.connection.raw is not phases._conn
                    or cur.raw.connection is not phases._conn):_refuse()
            cur.execute('SELECT txid_current()');obj._storage_transaction_id=cur.fetchone()[0]
        if access=='holds-request':
            if (type(cur) is not tc._BudgetCursor or cur.budget is not budget
                    or cur.connection.budget is not budget or cur.connection.raw is not phases._conn
                    or cur.raw.connection is not phases._conn):_refuse()
            cur.execute('SELECT txid_current()');obj._holds_transaction_id=cur.fetchone()[0]
        return obj

    def _check(self):
        if not self._active or self._thread!=threading.get_ident():_refuse()
        self._owner._assert_bound(self._phases);self._budget.remaining_ms()
        if self._cur.budget is not self._budget or self._cur.connection.budget is not self._budget:_refuse()
        if self._phases._conn.info.transaction_status!=tc.psycopg.pq.TransactionStatus.INTRANS:_refuse()
        if hasattr(self,'_storage_transaction_id'):
            if self._cur.connection.raw is not self._phases._conn or self._cur.raw.connection is not self._phases._conn:_refuse()
            self._cur.execute('SELECT txid_current()')
            if self._cur.fetchone()[0]!=self._storage_transaction_id:_refuse()


    def _check_holds(self,*,tenant=None,budget=None,conn=None):
        self._check()
        if (self._access!='holds-request' or not hasattr(self,'_holds_transaction_id')
                or self._proof.get('format')!='holds-admission-request-context/v1'
                or self._proof.get('operation')!=getattr(self,'_holds_operation',None)
                or self._proof.get('unjoined_contracts')
                or tenant is not None and tenant!=self._intention.value()['tenant_id']
                or budget is not None and budget is not self._budget
                or conn is not None and conn is not self._phases._conn
                or self._cur.connection.raw is not self._phases._conn
                or self._cur.raw.connection is not self._phases._conn):_refuse()
        self._cur.execute('SELECT txid_current()')
        if self._cur.fetchone()[0]!=self._holds_transaction_id:_refuse()
        return self

    def _holds_material(self,purpose,key_id=None,*,current=False):
        self._check_holds();joint=self._owner._joint;o=joint._owner
        if purpose not in (PURPOSE,'holds-command-binding/v1'):_refuse()
        with o._transaction(self._budget,read_only=True):
            head,pending=joint.keys._state(self._budget)
            if pending is not None or head is None or canonical_digest(head)!=self._proof['current_head_digest']:_refuse()
            record=joint.keys._lookup(head['transition_id'])
            selected=[k for k in record[2]['keys'] if _purpose(k['key_id'])==purpose
                and (k['state']=='current' if current else k['key_id']==key_id)]
            if len(selected)!=1:_refuse()
            key=dict(selected[0])
        profile=self._owner.profile
        if purpose not in profile['request_purposes']:_refuse()
        self._cur.execute('SELECT state,material_sha256 FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s',
            (self._intention.value()['tenant_id'],purpose,key['key_id']))
        if self._cur.fetchall()!=[(key['state'],hashlib.sha256(bytes.fromhex(key['material'])).hexdigest())]:_refuse()
        lease=_DurableLease(key['key_id'],bytes.fromhex(key['material']))
        self._leases.append(lease);return lease

    def holds_token(self,token=None):
        """Finite original G from independent complete K history, not R/body."""
        from packages.spine.triage import holds_reservations as hr
        self._check_holds()
        if self._holds_operation not in ('reserve','prepare-reserved','close-reserved'):_refuse()
        current=self._proof['generation']
        generation_id=current['generation_id'] if token is None else str(uuid.UUID(bytes=hr._decode(token)[1:17]))
        if token is None and self._holds_operation!='reserve':_refuse()
        joint=self._owner._joint;o=joint._owner
        with o._transaction(self._budget,read_only=True):
            head,pending=joint.keys._state(self._budget)
            if pending is not None or head is None or canonical_digest(head)!=self._proof['current_head_digest']:_refuse()
            rows=o._db.execute('SELECT transition_id FROM '+_TABLE+' WHERE target_generation=?',(generation_id,)).fetchall()
            if len(rows)!=1:_refuse()
            original,_,original_inventory,applied=joint.keys._lookup(rows[0][0]);plan=original.value()['target_generation_plan']
            _generation(plan)
            original_keys=[k for k in original_inventory['keys'] if k['key_id']==plan['token_key_id'] and _purpose(k['key_id'])==PURPOSE]
            if len(original_keys)!=1:_refuse()
            original_fingerprint=hashlib.sha256(bytes.fromhex(original_keys[0]['material'])).hexdigest()
            if (plan['installation_identity_digest'],plan['store_identity_digest'])!=(current['installation_identity_digest'],current['store_identity_digest']):_refuse()
        self._phases._holds_generation_locked(self._cur,original,applied,plan,self._budget)
        generation=IssuanceGeneration(**(plan|{'activated_at':_parse(plan['activated_at']),'hard_not_after':_parse(plan['hard_not_after'])}))
        lease=self._holds_material(PURPOSE,plan['token_key_id'])
        if hashlib.sha256(lease.bytes).hexdigest()!=original_fingerprint:_refuse()
        return generation,lease

    def holds_binding_current(self):
        self._check_holds()
        if self._holds_operation!='prepare-reserved':_refuse()
        return self._holds_material('holds-command-binding/v1',current=True)

    def holds_binding_lookup(self,command_id):
        self._check_holds();tc.canonical_uuid(command_id)
        if self._holds_operation not in ('prepare-reserved','execute'):_refuse()
        tenant=self._intention.value()['tenant_id']
        self._cur.execute('SELECT purpose,key_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(tenant,command_id))
        rows=self._cur.fetchall()
        if len(rows)!=1 or rows[0][0]!='holds-command-binding/v1':_refuse()
        return self._holds_material('holds-command-binding/v1',rows[0][1])

    @property
    def storage_purposes(self):
        self._check_storage()
        return tuple(self._proof['storage_purposes'])

    def _check_storage(self,*,conn=None,tenant=None,budget=None,owner=None):
        self._check()
        if (self._access!='storage' or not hasattr(self,'_storage_transaction_id') or type(self._proof) is not dict
                or self._proof.get('format')!='holds-admission-storage-context/v1'
                or self._proof.get('operation')!=getattr(self,'_operation',None)
                or conn is not None and conn is not self._phases._conn
                or tenant is not None and tenant!=self._intention.value()['tenant_id']
                or budget is not None and budget is not self._budget
                or owner is not None and owner is not self._owner):_refuse()
        i=self._intention.value();digest=self._proof.get('profile_digest')
        if digest==i['new_profile_digest']:active=i['new_profile']
        elif digest==i['old_profile_digest']:active=i['old_profile']
        else:_refuse()
        purposes=self._proof.get('storage_purposes')
        if (type(purposes) is not list or not purposes
                or any(type(p) is not str for p in purposes)
                or purposes!=sorted(set(purposes)) or purposes!=active['storage_purposes']):_refuse()
        joint=self._owner._joint
        with joint._owner._transaction(self._budget,read_only=True):
            head,pending=joint.keys._state(self._budget)
            if (None if head is None else canonical_digest(head))!=self._proof['current_head_digest']:_refuse()
            if (None if pending is None else pending[0].value()['transition_id'])!=self._proof['pending_transition_id']:_refuse()
            record=joint.keys._lookup(i['transition_id'])
            if not any(canonical_digest(public_inventory(v))==self._proof['inventory_digest'] for v in (record[1],record[2])):_refuse()
        retained=joint.retained.current_head(i['tenant_id'],remaining_ms=self._budget.remaining_ms())
        if canonical_digest(retained)!=self._proof['retained_profile_head_digest']:_refuse()
        return self

    def _bind_storage_cursor(self,cur,tenant,budget,owner):
        self._check_storage(conn=cur.connection.raw,tenant=tenant,budget=budget,owner=owner)
        if type(cur) is not tc._BudgetCursor or cur.raw.connection is not self._phases._conn:_refuse()
        cur._storage_context=self
        return cur

    def _material(self,key_id):
        self._check();joint=self._owner._joint;o=joint._owner
        with o._transaction(self._budget,read_only=True):
            head,pending=joint.keys._state(self._budget)
            if pending is not None or head is None or canonical_digest(head)!=self._proof['current_head_digest']:_refuse()
            record=joint.keys._lookup(head['transition_id']);inventory=record[2]
            selected=[k for k in inventory['keys'] if _purpose(k['key_id'])==self._purpose
                and (k['key_id']==key_id if key_id is not None else k['state']=='current')]
            if len(selected)!=1:_refuse()
            lease=_DurableLease(selected[0]['key_id'],bytes.fromhex(selected[0]['material']))
        self._leases.append(lease);return lease

    def lease_current(self):
        if self._access!='request':_refuse()
        return self._material(None)

    def lease_lookup(self,*,command_id,key_id,purpose=None):
        if self._access!='storage':_refuse()
        self._check();tenant=self._intention.value()['tenant_id'];tc.canonical_uuid(command_id)
        if self._purpose is None:
            self._check_storage()
            if type(purpose) is not str or purpose not in self.storage_purposes:_refuse()
        elif purpose is not None and purpose!=self._purpose:_refuse()
        chosen=self._purpose if self._purpose is not None else purpose
        # Exact retained binding obligation, all states/classes/ages included;
        # this key lookup grants no disclosure, receipt or performer authority.
        self._cur.execute('SELECT purpose,key_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(tenant,command_id))
        if self._cur.fetchall()!=[(chosen,key_id)]:_refuse()
        return self._storage_material(chosen,key_id) if self._purpose is None else self._material(key_id)


    def _storage_material(self,purpose,key_id):
        self._check_storage();joint=self._owner._joint;o=joint._owner
        with o._transaction(self._budget,read_only=True):
            head,pending=joint.keys._state(self._budget)
            expected=self._proof['current_head_digest']
            if (None if head is None else canonical_digest(head))!=expected:_refuse()
            if (None if pending is None else pending[0].value()['transition_id'])!=self._proof['pending_transition_id']:_refuse()
            record=joint.keys._lookup(self._intention.value()['transition_id'])
            choices=[v for v in (record[1],record[2]) if canonical_digest(public_inventory(v))==self._proof['inventory_digest']]
            if not choices:_refuse()
            inventory=choices[0]
            selected=[k for k in inventory['keys'] if _purpose(k['key_id'])==purpose and k['key_id']==key_id]
            if len(selected)!=1:_refuse()
            lease=_DurableLease(key_id,bytes.fromhex(selected[0]['material']))
        self._leases.append(lease);return lease

    def _release(self):
        if not hasattr(self,'_storage_transaction_id') and not hasattr(self,'_holds_transaction_id'):
            self._active=False
            for lease in self._leases:lease.release()
            self._leases.clear()
            return
        self._active=False;failures=[];unreleased=[]
        for lease in self._leases:
            try:lease.release()
            except BaseException as failure:
                failures.append(('release_key_lease',failure));unreleased.append(lease)
        self._leases.clear()
        if unreleased:self._unreleased_leases=tuple(unreleased)
        if failures:_raise_store_failure(failures[0][1],scope='close',failures=failures,owners=(self,*unreleased))
