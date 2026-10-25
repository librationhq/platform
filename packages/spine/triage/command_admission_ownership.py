"""5850 closed, nonadmitting joint K/R acquisition. STATIC, ALL UNRUN.

Opening never advances a phase or establishes P readiness. An actual trusted
resolver MUST hold ``with joint.operation():`` around EACH WHOLE borrowed P
phase invocation, including its commit and fresh readback. Individual K/R
operation accounting cannot protect gaps inside an external P invocation.
No resolver/runtime imports this candidate. Full W1-W7 ownership is still owed.
"""
from contextlib import contextmanager
import threading

from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import InstallationDeclaration
from packages.spine.triage.command_retained_fixture import (
    _raise_store_failure, acquisition_cleanup_complete,
)
from packages.spine.triage.command_admission_journal import (
    AdmissionKeyJournal, CanonicalIntention, _JointTransitionOwner, _TABLE,
    canonical_bytes, canonical_digest, validate_applied_record,
)
from packages.spine.triage.command_admission_retained import (
    RetainedAdmissionJournal, _JointProfileStore, _TABLE as _R_TABLE,
)


def _refuse():
    raise tc.ServiceUnavailable()


def _same(left, right):
    try:
        return canonical_bytes(left) == canonical_bytes(right)
    except (TypeError, ValueError, OverflowError):
        _refuse()


class JointAdmissionStores:
    """One closer for actual K/R, with the incumbent real-operation drain rule.

    Short condition sections contain no I/O. The thread which enters an outer
    operation owns it until its synchronous finally completes; an awaiter's
    cancellation or close timeout does not release that operation's resources.
    This class supplies no global API/worker drain, P fence or traffic authority.
    """
    def __init__(self):
        _refuse()

    @classmethod
    def open_existing(cls, *, declaration, key_path, retained_path, budget):
        if cls is not JointAdmissionStores or type(declaration) is not InstallationDeclaration or type(budget) is not tc.Budget:
            _refuse()
        # Preserve the original closed declaration and exact path spelling.
        declaration.encoded(key_path, retained_path)
        obj=cls.__new__(cls)
        obj._condition=threading.Condition()
        obj._threads=threading.local()
        obj._state='open';obj._active=0;obj._close_started=False
        obj._close_error=None;obj._owner=None;obj._detached=None
        obj.keys=None;obj.retained=None
        child_pending=False
        try:
            budget.remaining_ms();child_pending=True
            obj._owner=_JointTransitionOwner._connect(declaration=declaration,
                key_path=key_path,retained_path=retained_path,budget=budget)
            child_pending=False
            obj._owner._joint=obj
            obj._checkpoint('key_returned')
            left=budget.remaining_ms();child_pending=True
            # Retain the returned child BEFORE attachment/checkpoint work. A
            # native return-to-assignment gap is conservatively child_pending.
            obj._detached=_JointProfileStore.open_existing(
                obj._owner._retained_path,store_id=declaration.retained_store_id,
                remaining_ms=left)
            child_pending=False
            obj._checkpoint('retained_returned')
            obj._owner.retained=obj._detached
            obj._detached=None
            obj._owner.retained._joint=obj
            if obj._owner._file_identity == obj._owner.retained._bound_identity:
                _refuse()
            obj.keys=AdmissionKeyJournal(obj._owner)
            obj.retained=RetainedAdmissionJournal._borrow_joint(obj._owner)
            obj._checkpoint('borrowers_created')
            obj._validate_local(budget)
            budget.remaining_ms()
            return obj
        except BaseException as failure:
            failures=[]
            try:
                obj.close(budget=budget)
            except BaseException as secondary:
                failures.append(('close_joint',secondary))
            complete=(not child_pending or acquisition_cleanup_complete(failure))
            _raise_store_failure(failure,scope='acquisition',failures=failures,
                owners=(obj,),cleanup_complete=complete and obj.state=='closed')

    def __repr__(self):
        return '<JointAdmissionStores nonadmitting>'

    def _checkpoint(self, label):
        """Controlled prospective interruption seam, never recovery authority."""
        pass

    @property
    def state(self):
        with self._condition:
            return self._state

    def _require_live(self):
        with self._condition:
            depth=getattr(self._threads,'depth',0)
            if self._state != 'open' and not (self._state=='closing' and depth>0):
                _refuse()

    @contextmanager
    def operation(self):
        # Nested store calls belong to the same actual whole resolver operation.
        with self._condition:
            depth=getattr(self._threads,'depth',0)
            if depth==0:
                if self._state!='open': _refuse()
                self._active+=1
            elif self._state not in ('open','closing'):
                _refuse()
            self._threads.depth=depth+1
        primary=None
        try:
            yield
        except BaseException as failure:
            primary=failure
            raise
        finally:
            with self._condition:
                self._threads.depth-=1
                if depth==0:
                    self._active-=1
                closing=self._claim_close()
                self._condition.notify_all()
            if closing:
                try:
                    self._close_owner()
                except BaseException as secondary:
                    if primary is None:
                        raise
                    _raise_store_failure(primary,scope='operation',
                        failures=(('deferred_close',secondary),),owners=(self,))

    def _claim_close(self):
        # Called only while holding the short condition section.
        if self._state=='closing' and self._active==0 and not self._close_started:
            self._close_started=True
            return True
        return False

    def _close_owner(self):
        failures=[]
        # Borrower revocation cannot close physical handles. P wrappers are not
        # registered: revoking these borrowers makes their next owner check fail.
        for label,borrower in (('revoke_R',self.retained),('revoke_K',self.keys)):
            if borrower is not None:
                try:
                    borrower.close()
                except BaseException as failure:
                    failures.append((label,failure))
        detached=self._detached;owner=self._owner
        if detached is not None and (owner is None or detached is not owner.retained):
            try:
                detached.close()
            except BaseException as failure:
                failures.append(('close_detached_R',failure))
            else:
                self._detached=None
        if owner is not None:
            # Incumbent close attempts retained AND K even if retained fails.
            try:
                owner.close()
            except BaseException as failure:
                failures.append(('close_owned_stores',failure))
        error=None
        if failures:
            try:
                _raise_store_failure(failures[0][1],scope='close',
                    failures=failures,owners=tuple(x for x in (self,owner,detached) if x is not None))
            except BaseException as failure:
                error=failure
        with self._condition:
            self._close_error=error
            self._state='close_failed' if error is not None else 'closed'
            self._condition.notify_all()
        if error is not None:
            raise error

    def close(self, *, budget=None):
        budget=tc.Budget.start() if budget is None else budget
        if type(budget) is not tc.Budget:
            _refuse()
        with self._condition:
            if self._state=='open':
                self._state='closing'
            closing=self._claim_close()
            inside=getattr(self._threads,'depth',0)>0
        if closing:
            self._close_owner()
        with self._condition:
            # A caller inside its own operation cannot wait for its own finally.
            if inside and self._state=='closing':
                return False
            while self._state=='closing':
                try:
                    remaining=budget.remaining_ms()/1000
                except tc.ServiceUnavailable:
                    return False
                self._condition.wait(timeout=remaining)
            if self._state=='close_failed':
                raise self._close_error
            return self._state=='closed'

    def _validate_local(self, budget):
        """Read actual local prefixes; no P phase/custody/ready certification.

        Transactions end before the next store is entered. No local lock is
        held while a future caller waits for a PostgreSQL control fence.
        """
        with self.operation():
            owner=self._owner
            if self.retained._live() is not owner.retained:
                _refuse()
            with owner._transaction(budget,read_only=True):
                owner._check_identity()
                tables={r[0] for r in owner._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                canonical=_TABLE in tables
                if canonical:
                    head,pending=self.keys._state(budget)
                    if owner._db.execute("SELECT 1 FROM transitions WHERE state='pending' LIMIT 1").fetchone():
                        _refuse()
                    applied=None if head is None else self.keys._lookup(head['transition_id'])[3]
                else:
                    committed,old_pending=owner._legacy_transition_state()
                    if committed is None or old_pending is not None:
                        _refuse()
                    owner._ordinary_restore_gate(committed)
                    head=pending=applied=None
            store=self.retained._live()
            with store._transaction(budget.remaining_ms()):
                rhead,_=self.retained._state(owner.declaration.tenant_id)
                extension=store._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(_R_TABLE,)).fetchone() is not None
                if extension != (rhead is not None):
                    _refuse()
                if store._db.execute("SELECT 1 FROM retained_restore_sessions WHERE tenant=? AND state='pending' LIMIT 1",(owner.declaration.tenant_id,)).fetchone():
                    _refuse()
            if not canonical:
                if rhead is not None: _refuse()
            elif pending is not None:
                intention=pending[0];i=intention.value()
                if rhead is not None and _same(rhead['intention'],i):
                    if rhead['ready'] is not None: _refuse()
                elif head is None:
                    if rhead is not None or i['old_generation'] is not None: _refuse()
                else:
                    if rhead is None or rhead['ready'] is None: _refuse()
                    self._match_applied(head,applied,rhead)
            else:
                self._match_applied(head,applied,rhead)
            budget.remaining_ms()

    @staticmethod
    def _match_applied(head, applied, rhead):
        if head is None or applied is None or rhead is None:
            _refuse()
        intention=CanonicalIntention.from_mapping(rhead['intention'])
        actual=validate_applied_record(applied,intention=intention)
        if not _same(actual['head'],head) or not _same(actual['retained_prepare'],rhead['prepare']):
            _refuse()
        ready=rhead['ready']
        if ready is not None:
            if not _same((ready['key_applied_digest'],ready['key_head_digest'],ready['p_applied_digest']),
                    (canonical_digest(actual),canonical_digest(head),canonical_digest(actual['p_applied_row']))):
                _refuse()
