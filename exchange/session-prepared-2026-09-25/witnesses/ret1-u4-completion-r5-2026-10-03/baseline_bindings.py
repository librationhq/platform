"""Real old-source observations, never a successor product or native outcome mock.
SOURCE ONLY / UNRUN. Runtime setup is a separately reviewed input, not authority.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import sys
import types
from uuid import uuid4

class SetupBindingDebt(RuntimeError):
    """Setup failure; MUST NOT be scored as an intended behavioral red."""

OLD_PINS = {
 'predecessor': '03aa583b33c904fde96963a88f443e14b8a21be8a9fcf05b7069fc9a79a693c8',
 'adapter': '074ecee81b02901f2de49983eeeb0cbad60f533c01fc2d745ba961cb9d44bf94',
 'prompts': 'de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e',
 'authority': 'b84990cdc191e962c5ec3c662b6500ca43c8d50ad53004b775cd6822483f8a03',
 'lifecycle': '0476fafbb904322b750bc31ae7f46ef138b01ee4b29492c681252cdde6820c6f',
 'envelope': '6f528856c75c07ff4c12d207bc631abcaccfa80e3d083970d43419a78bd5a6ba',
}

def unique(pairs):
    out={}
    for key,value in pairs:
        if key in out:raise SetupBindingDebt('COMPLETION_DUPLICATE_BINDING')
        out[key]=value
    return out

def retained_bytes(ref):
    if type(ref) is not dict or set(ref)!={'path','sha256'}:
        raise SetupBindingDebt('COMPLETION_PIN_SHAPE')
    path=Path(ref['path'])
    if not path.is_absolute() or path.resolve(strict=True)!=path or any(x.is_symlink() for x in (path,*path.parents)):
        raise SetupBindingDebt('COMPLETION_PIN_PATH')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ref['sha256']:
        raise SetupBindingDebt('COMPLETION_PIN_DRIFT')
    return path,raw

def retained_module(ref,name):
    # Only a later explicitly authorized runtime may call this. Execute the SAME
    # buffer hashed above; no loader reopening, import fallback or source rewrite.
    path,raw=retained_bytes(ref)
    if name in sys.modules:raise SetupBindingDebt('COMPLETION_NAMESPACE_OCCUPIED')
    module=types.ModuleType(name);module.__file__=str(path);module.__package__=''
    sys.modules[name]=module
    try:exec(compile(raw,str(path),'exec'),module.__dict__)
    except BaseException:
        if sys.modules.get(name) is module:sys.modules.pop(name)
        raise
    return module

def unload(module):
    if sys.modules.get(module.__name__) is module:sys.modules.pop(module.__name__)

def installed_module(name,ref):
    # Ordinary imports are a FUTURE source-closure obligation. This function
    # never supplies a substitute package or installs/replaces an import seam.
    import importlib
    module=importlib.import_module(name)
    actual=Path(module.__file__).resolve(strict=True)
    expected,raw=retained_bytes(ref)
    if actual!=expected or hashlib.sha256(actual.read_bytes()).hexdigest()!=ref['sha256']:
        raise SetupBindingDebt('COMPLETION_INSTALLED_SOURCE_MISMATCH')
    return module

def open_sources(test_class):
    path=os.environ.get('RET1_COMPLETION_RUNTIME_BINDINGS')
    pin=os.environ.get('RET1_COMPLETION_RUNTIME_BINDINGS_SHA256')
    if not path or not pin:raise SetupBindingDebt('COMPLETION_RUNTIME_BINDINGS_UNBOUND')
    _,raw=retained_bytes({'path':path,'sha256':pin})
    binding=json.loads(raw,object_pairs_hook=unique)
    keys={'version','phase','predecessor','adapter','prompts','authority','lifecycle','envelope','db_util','installation_receipt','closure_receipt'}
    if type(binding) is not dict or set(binding)!=keys or type(binding['version']) is not int or binding['version']!=1 or binding['phase']!='OLD_SOURCE_OBSERVATION':
        raise SetupBindingDebt('COMPLETION_RUNTIME_BINDINGS_SHAPE')
    # These receipts are authenticated artifacts only. Their independent positive
    # adjudication and invocation permission remain external mandatory inputs.
    # Existence/hash is not semantic acceptance or an execution grant.
    for key in ('installation_receipt','closure_receipt'):retained_bytes(binding[key])
    for key,pin in OLD_PINS.items():
        if binding[key]['sha256']!=pin:raise SetupBindingDebt('COMPLETION_OLD_SOURCE_PIN')
    db_util=installed_module('packages.spine.tests.db_util',binding['db_util'])
    if not callable(getattr(db_util,'owned_case_allocation',None)):
        raise SetupBindingDebt('COMPLETION_OWNED_HARNESS_UNBOUND')
    # Never use the incumbent hardcoded image/remove-container harness.
    # Exact db_util/backend/installer compatibility needs different review before
    # calling the delegated class setup; this source cannot qualify it itself.
    modules={key:installed_module(name,binding[key]) for key,name in (
      ('prompts','packages.spine.understand.prompts'),
      ('authority','packages.spine.retention.authority'),
      ('lifecycle','packages.spine.retention.lifecycle'),
      ('envelope','packages.spine.store.envelope'))}
    predecessor=retained_module(binding['predecessor'],'_completion_ov_fixture')
    test_class.addClassCleanup(unload,predecessor)
    base=predecessor.OverflowFixture
    test_class.addClassCleanup(drain,base,True)
    base.setUpClass()
    adapter=retained_module(binding['adapter'],'_completion_report_fixture')
    test_class.addClassCleanup(unload,adapter)
    return base,adapter,modules

def drain(delegate,class_level=False):
    stack=delegate._class_cleanups if class_level else delegate._cleanups
    errors=[]
    while stack:
        fn,args,kwargs=stack.pop()
        try:fn(*args,**kwargs)
        except BaseException as error:errors.append(type(error).__name__)
    if errors:raise SetupBindingDebt('COMPLETION_OWNED_CLEANUP_FAILED')

def cleanup_case(delegate):
    connections=[]
    for name in ('app','owner'):
        conn=getattr(delegate,name,None)
        if conn is not None and all(conn is not c for c in connections):connections.append(conn)
    failed=False
    try:drain(delegate)
    except BaseException:failed=True
    for conn in connections:
        if not conn.closed:
            try:conn.close()
            except BaseException:failed=True
    if failed:raise SetupBindingDebt('COMPLETION_CASE_CLEANUP_FAILED')

class NativeObservations:
    """Every result comes from bounded real rows/owners and the existing producers."""
    def __init__(self,case,fx,modules):self.case,self.fx,self.modules=case,fx,modules
    def one(self,statement,args=(),*,conn=None):
        return self.fx.query.one(conn or self.case.owner,statement,args)
    def rows(self,statement,args=(),*,conn=None):
        return self.fx.query.all_rows(conn or self.case.owner,statement,args)
    def foundation(self,subject):
        # Independent original receipt/clock source; not an adapter winner flag.
        return self.one('SELECT s.tenant_id,s.report_id,s.receipt_id,s.clock_id,s.policy_id,r.first_received_at FROM retention_private.sources s JOIN retention_private.receipts r USING(tenant_id,receipt_id) WHERE s.tenant_id=%s AND s.report_id=%s',(self.case.tenant,subject.report_id))
    def evaluation(self,subject):
        return self.one('SELECT * FROM retention_private.evaluate(%s::uuid,%s::uuid,clock_timestamp())',(self.case.tenant,subject.report_id))
    def attempts(self,subject):
        return self.rows('SELECT * FROM retention_private.attempts WHERE tenant_id=%s AND report_id=%s ORDER BY attempt_id',(self.case.tenant,subject.report_id))
    def exact_attempt(self,subject,result):
        rows=self.rows('SELECT a.*,r.operation,r.receipt_id,r.prior_resolution_id,x.operation AS declared_operation,x.actor_login FROM retention_private.attempts a JOIN retention_private.resolutions r ON r.tenant_id=a.tenant_id AND r.resolution_id=a.resolution_id JOIN retention_private.acts x ON x.tenant_id=a.tenant_id AND x.act_id=a.act_id WHERE a.tenant_id=%s AND a.report_id=%s AND a.attempt_id=%s',(self.case.tenant,subject.report_id,result['attempt_id']))
        if len(rows)!=1:raise SetupBindingDebt('COMPLETION_EXACT_ATTEMPT_NOT_OBSERVED')
        return rows[0]
    def public_attempt(self,attempt,*,conn):
        with self.modules['envelope'].owner_transaction(conn):
            with conn.cursor() as cur:
                cur.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            return self.one('SELECT * FROM spine.report_retained_attempt(%s::uuid,%s::uuid)',(self.case.tenant,attempt),conn=conn)
    def keep(self,subject,cause,*,closing=None):
        # ReportFixture.control's EXPIRED guard is deliberately not called.
        # No product guard is disabled. Use the ACTUAL typed public entry, lawful
        # native act and actual outer owner; observations are read only.
        h=self.fx._head(subject);hold=cause=='hold'
        operation=('HOLD_LIFT' if hold else 'RESUME') if closing is not None else ('HOLD_PLACE' if hold else 'PAUSE')
        token=self.fx._act(subject,operation,cause=None if closing else cause,two=hold)
        api=self.modules['authority'];owner=self.modules['envelope'].owner_transaction
        with owner(self.fx.op1):
            if closing is None and hold:
                result=api.place_source_hold(self.fx.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],scope_act_id=h['scope_act_id'],two_person_act_id=token)
            elif closing is None:
                result=api.pause_source(self.fx.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],act_id=token,cause=cause)
            elif hold:
                result=api.lift_source_hold(self.fx.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],hold_id=str(closing['hold_id']),two_person_act_id=token)
            else:
                result=api.resume_source(self.fx.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],act_id=token,pause_id=str(closing['pause_id']))
        # No ACK loss is asserted by a normally returned owner.
        intervals=self.rows('SELECT * FROM retention_private.intervals WHERE tenant_id=%s AND report_id=%s AND act_id=%s',(self.case.tenant,subject.report_id,token if closing is None else str(closing['act_id'])))
        if len(intervals)!=1:raise SetupBindingDebt('COMPLETION_INTERVAL_BOUNDARY_UNOBSERVED')
        return result,intervals[0]
    def scope(self,subject,*,act=None):
        head=self.fx._head(subject)
        token=act or self.fx._act(subject,'SCOPE',version=head['source_version'])
        with self.modules['envelope'].owner_transaction(self.fx.op1):
            result=self.modules['authority'].correct_report_source(self.fx.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=head['source_version'],verified_scope_act_id=token)
        return token,result
    def same_operator_connection(self):
        # Genuine login on the existing exclusively owned fixture backend. No
        # owner/superuser impersonation; credentials are fictional fixture data.
        import psycopg
        from psycopg.conninfo import make_conninfo
        from psycopg.pq import TransactionStatus
        login=self.one('SELECT SESSION_USER AS login',conn=self.fx.op1)['login']
        conn=psycopg.connect(make_conninfo(self.case.runtime_dsn,user=login,password='fictional-test',options='-c role=spine_app'),autocommit=True)
        self.case.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.case.tenant,))
        actual=self.one('SELECT SESSION_USER AS login,current_user AS role',conn=conn)
        if actual!={'login':login,'role':'spine_app'} or conn.info.transaction_status!=TransactionStatus.IDLE:
            conn.close();raise SetupBindingDebt('COMPLETION_OPERATOR_SESSION_UNQUALIFIED')
        return conn
    def prompt(self,subject):
        # u1 consumes no taxonomy/graph read; label is deliberately non-consumed.
        # Actual production renderer, both turns retained; no copied REPORT block.
        return self.modules['prompts'].prompts_for(self.case.app,subject.card_id,'u1',{},taxonomy_release='not_consumed_u1',graph_release=None)
