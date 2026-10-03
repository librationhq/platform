"""Real connection ownership and blocking observations. SOURCE ONLY / UNRUN.

No wrapper decides product eligibility or edits a product result. Statements
are observed by their operation class; parameter values are never recorded.
"""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass,field
from threading import Thread,Event
import time
from psycopg.pq import TransactionStatus

class RendezvousFailure(RuntimeError):
    pass

@dataclass
class Trace:
    entries:list=field(default_factory=list)
    def note(self,kind,connection,**facts):
        self.entries.append({'kind':kind,'backend_id':connection.info.backend_pid,
                             'status':connection.info.transaction_status.name,
                             'monotonic':time.monotonic(),**facts})

class CursorProbe:
    def __init__(self,cursor,owner):self.cursor=cursor;self.owner=owner;self.last_query=None
    def __getattr__(self,name):return getattr(self.cursor,name)
    def __enter__(self):self.cursor.__enter__();return self
    def __exit__(self,*args):return self.cursor.__exit__(*args)
    def execute(self,query,params=None,**kwargs):
        self.last_query=query
        self.owner.before(query)
        out=self.cursor.execute(query,params,**kwargs)
        self.owner.after(query)
        return self if out is self.cursor else out
    def fetchone(self):
        row=self.cursor.fetchone()
        if self.owner.fetched_hook:self.owner.fetched_hook(self.owner,self.last_query,row)
        return row
    def fetchall(self):
        result=self.cursor.fetchall()
        if self.owner.fetched_hook:
            for row in result:self.owner.fetched_hook(self.owner,self.last_query,row)
        return result


class TransactionProbe:
    def __init__(self,transaction,owner):self.transaction=transaction;self.owner=owner
    def __enter__(self):
        self.top=self.owner.connection.info.transaction_status==TransactionStatus.IDLE
        out=self.transaction.__enter__();self.owner.trace.note('OWNER_ENTER' if self.top else 'SAVEPOINT_ENTER',self.owner.connection)
        return out
    def __exit__(self,typ,value,tb):
        # Record native exit outcome. A successful savepoint is not COMMIT.
        try:
            if typ is None and self.top and self.owner.before_commit_hook:
                try:self.owner.before_commit_hook(self.owner)
                except BaseException as injected:
                    try:self.transaction.__exit__(type(injected),injected,injected.__traceback__)
                    except BaseException as cleanup:
                        raise BaseExceptionGroup('RET1_OWNER_FAULT_AND_EXIT',[injected,cleanup]) from None
                    self.owner.trace.note('OWNER_ROLLBACK_ACK',self.owner.connection)
                    raise
            out=self.transaction.__exit__(typ,value,tb)
        except BaseException as error:
            self.owner.trace.note('OWNER_EXIT_ERROR' if self.top else 'SAVEPOINT_EXIT_ERROR',self.owner.connection,error_type=type(error).__name__,sqlstate=getattr(error,'sqlstate',None))
            raise
        self.owner.trace.note(('OWNER_COMMIT_ACK' if typ is None else 'OWNER_ROLLBACK_ACK') if self.top else 'SAVEPOINT_EXIT_ACK',self.owner.connection)
        return out

class ConnectionProbe:
    def __init__(self,connection,*,trace=None,before=None,after=None,before_commit=None,fetched=None):
        self.connection=connection;self.trace=trace or Trace();self.before_hook=before;self.after_hook=after;self.before_commit_hook=before_commit;self.fetched_hook=fetched
    def __getattr__(self,name):return getattr(self.connection,name)
    def before(self,query):
        if self.before_hook:self.before_hook(self,query)
    def after(self,query):
        if self.after_hook:self.after_hook(self,query)
    def cursor(self,*args,**kwargs):return CursorProbe(self.connection.cursor(*args,**kwargs),self)
    def execute(self,query,params=None,**kwargs):
        self.before(query);out=self.connection.execute(query,params,**kwargs);self.after(query);return out
    def transaction(self,*args,**kwargs):return TransactionProbe(self.connection.transaction(*args,**kwargs),self)

@contextmanager
def borrowed_owner(conn):
    """Use a caller transaction without claiming ownership of its COMMIT."""
    if conn.info.transaction_status==TransactionStatus.INTRANS:
        yield conn
    elif conn.autocommit and conn.info.transaction_status==TransactionStatus.IDLE:
        with conn.transaction():yield conn
    else:raise RendezvousFailure('RET1_OWNER_STATE')

def observed_blocking(*,observer,blocker_pid,blocked_pid,deadline):
    while True:
        row=observer.execute('SELECT pg_blocking_pids(%s),clock_timestamp()', (blocked_pid,)).fetchone()
        if row is None:raise RendezvousFailure('RET1_BLOCKING_OBSERVER')
        if blocker_pid in row[0]:return row[1]
        if time.monotonic()>=deadline:raise RendezvousFailure('RET1_BLOCKING_NOT_OBSERVED')
        time.sleep(0.01)

def ordered_pair(*,first,second,observer,lock_sql,lock_params,first_call,second_call,
                 after_first_commit=None,timeout=15):
    """Actual two-connection lock interleaving with separate observation.

    Both producer calls receive real connections. Caller supplies only actual
    operations and a reviewed product lock identity. No winner/outcome is forged.
    The first transaction owns a product row lock before second starts; native
    pg_blocking_pids proves the wait, then actual owner exit releases the lock.
    """
    if first.info.backend_pid==second.info.backend_pid:raise RendezvousFailure('RET1_DISTINCT_BACKENDS_REQUIRED')
    for conn in (first,second,observer):
        if conn.closed or not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE:
            raise RendezvousFailure('RET1_PAIR_OWNER_STATE')
    entered=Event();finished=Event();acquired=Event();release_second=Event();answers={};failure=[];primary=None;deadline=time.monotonic()+timeout
    def run_second():
        try:
            with second.transaction():
                entered.set()
                second.execute(lock_sql,lock_params)
                acquired.set()
                if not release_second.wait(max(0,deadline-time.monotonic())):raise RendezvousFailure('RET1_SECOND_RELEASE_TIMEOUT')
                answers['second']=second_call(second)
            answers['second_commit_at']=second.execute('SELECT clock_timestamp()').fetchone()[0]
        except BaseException as error:failure.append(error)
        finally:finished.set()
    thread=Thread(target=run_second,name='ret1-owned-second',daemon=False)
    try:
        with first.transaction():
            first.execute(lock_sql,lock_params)
            answers['first']=first_call(first)
            thread.start()
            if not entered.wait(max(0,deadline-time.monotonic())):raise RendezvousFailure('RET1_SECOND_NOT_ENTERED')
            answers['blocked_at']=observed_blocking(observer=observer,blocker_pid=first.info.backend_pid,
                blocked_pid=second.info.backend_pid,deadline=deadline)
        answers['first_commit_at']=observer.execute('SELECT clock_timestamp()').fetchone()[0]
        if not acquired.wait(max(0,deadline-time.monotonic())):raise RendezvousFailure('RET1_SECOND_LOCK_NOT_ACQUIRED')
        if after_first_commit:answers['after_first_commit']=after_first_commit()
        release_second.set()
        if not finished.wait(max(0,deadline-time.monotonic())):raise RendezvousFailure('RET1_SECOND_NOT_FINISHED')
        if failure:raise failure[0]
        return answers
    except BaseException as error:
        primary=error;raise
    finally:
        release_second.set()
        cleanup=[]
        if thread.ident is not None:
            if thread.is_alive():
                try:second.cancel()
                except BaseException as error:cleanup.append(error)
            thread.join(timeout)
            if thread.is_alive():cleanup.append(RendezvousFailure('RET1_OWNED_THREAD_CLEANUP_FAILED'))
        if cleanup:
            if primary is not None:
                raise BaseExceptionGroup('RET1_PAIR_PRIMARY_AND_CLEANUP',[primary,*cleanup]) from None
            raise BaseExceptionGroup('RET1_PAIR_CLEANUP',cleanup) from None
