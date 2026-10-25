"""TEST_ONLY independently retained SQLite command accounting and lifecycle.

The path belongs outside the PostgreSQL restore target. Closed records preserve
intentions, safety, exact sessions, successor lineage and versioned baselines.
Only the trusted local adapter attests a committed ready receipt; this fixture
is not a production custody service or physical fsync/process-restart evidence.
All actual execution/qualification remains UNRUN in this static candidate.
"""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime,timedelta
import hashlib,json,os,sqlite3,time,threading,uuid
from pathlib import Path
from packages.spine.triage.commands import (
    ServiceUnavailable,canonical_uuid,POLICY_REF,SETTINGS,effective_deadline)


# Private in-process diagnostics only: never serialize errors, owners or SQL.
_CLEANUP_ISSUER = object()


@dataclass(frozen=True, repr=False)
class _StoreCleanupEvidence:
    scope: str
    original: BaseException
    failures: tuple
    owners: tuple
    descriptors: tuple
    transaction_outcome: str
    cleanup_complete: bool
    nested: tuple
    _issuer: object
    _exception: BaseException
    def __repr__(self):return '<StoreCleanupEvidence private>'


def _cleanup_evidence(error):
    try:
        evidence=BaseException.__getattribute__(error,'_store_cleanup_evidence')
    except BaseException:return None
    if (type(evidence) is _StoreCleanupEvidence and evidence._issuer is _CLEANUP_ISSUER
            and evidence._exception is error):return evidence
    return None


def acquisition_cleanup_complete(error):
    """Internal acquisition boundary only; never accept arbitrary error flags.

    A true result certifies release of this fixture's acquired stores/descriptors,
    not rollback, PostgreSQL cleanup, retry safety, or runtime ownership release.
    Only use the exception caught from this exact trusted acquisition invocation.
    """
    evidence=_cleanup_evidence(error)
    return (evidence is not None and evidence.scope=='acquisition'
            and evidence.cleanup_complete is True)


def _raise_store_failure(error,*,scope,failures=(),owners=(),descriptors=(),
                         outcome='unknown',cleanup_complete=False):
    # All cleanup has happened before diagnostic attachment is attempted.
    nested=[]
    for source in (error,*(failure for _,failure in failures)):
        prior=_cleanup_evidence(source)
        if prior is not None and all(prior is not old for old in nested):nested.append(prior)
    complete=bool(cleanup_complete and not failures
        and all(item.cleanup_complete for item in nested))
    outgoing=ServiceUnavailable() if isinstance(error,Exception) else error
    evidence=_StoreCleanupEvidence(scope,error,tuple(failures),tuple(owners),
        tuple(descriptors),outcome,complete,tuple(nested),_CLEANUP_ISSUER,outgoing)
    # Revoke a prior binding on the same interrupt before replacement. If an
    # unusual exception refuses attachment, its old certificate cannot survive
    # and falsely certify this new failure. Historical evidence remains nested.
    prior_binding=_cleanup_evidence(outgoing)
    if prior_binding is not None:object.__setattr__(prior_binding,'_exception',None)
    attachment_failure=None
    try:setattr(outgoing,'_store_cleanup_evidence',evidence)
    except BaseException as failure:attachment_failure=failure
    # If attachment fails, this raising frame retains evidence and the attachment
    # failure in the traceback. No certificate exists and the original interrupt
    # still propagates; neither attachment nor logging can skip cleanup.
    raise outgoing from None


def _failed_acquisition(error,owner,*,child_pending=False,failures=()):
    failures=list(failures)
    complete=not child_pending or acquisition_cleanup_complete(error)
    if owner is not None:
        try:owner.close()
        except BaseException as failure:failures.append(('close_owner',failure))
    _raise_store_failure(error,scope='acquisition',failures=failures,
        owners=() if owner is None else (owner,),cleanup_complete=complete)


def _create_exclusive_store_file(path):
    fd=os.open(str(path),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    try:os.close(fd)
    except BaseException as failure:
        # A failed close is ambiguous; never retry a possibly reused descriptor.
        _raise_store_failure(failure,scope='descriptor',descriptors=(fd,))


def _sync_store_directory(path):
    fd=os.open(str(Path(path).parent),os.O_RDONLY)
    primary=None;failures=[];closed=False
    try:os.fsync(fd)
    except BaseException as failure:primary=failure
    try:os.close(fd);closed=True
    except BaseException as failure:failures.append(('close_descriptor',failure))
    if primary is not None or failures:
        _raise_store_failure(primary if primary is not None else failures[0][1],
            scope='directory',failures=failures,descriptors=() if closed else (fd,),
            cleanup_complete=closed)


def _finish_store_transaction(db,lock,phase,*,read_only=False):
    """Attempt every independent unwind action; never infer rollback from error."""
    failures=[];active=None
    outcome='commit_observed' if phase=='commit_observed' else 'unknown'
    try:db.set_progress_handler(None,0)
    except BaseException as failure:failures.append(('clear_progress',failure))
    try:active=db.in_transaction
    except BaseException as failure:failures.append(('inspect_transaction',failure))
    if active is True and phase!='commit_observed':
        try:
            db.execute('ROLLBACK')
            active=db.in_transaction
            if active:raise ServiceUnavailable()
            outcome='rollback_observed'
        except BaseException as failure:
            active=None;failures.append(('rollback',failure))
    elif active is True:
        # A COMMIT return followed by an active transaction is inconsistent;
        # don't mutate further or certify it as a rollback.
        failures.append(('transaction_still_active',ServiceUnavailable()))
    elif active is False and phase=='before_begin':outcome='no_transaction'
    if read_only:
        try:db.execute('PRAGMA query_only=OFF')
        except BaseException as failure:failures.append(('query_only_off',failure))
    try:lock.release()
    except BaseException as failure:failures.append(('release_lock',failure))
    return tuple(failures),outcome,active is False and not failures


@dataclass(frozen=True)
class DurableReceipt:
    store_id: str
    sequence: int
    record_sha256: str
    operation_id: str|None=None
    def __repr__(self):return '<DurableReceipt internal>'


def _canonical(record):
    return json.dumps(record,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False)


def _parse_iso(value):
    _timestamp(value)
    return datetime.fromisoformat(value.replace('Z','+00:00'))


def _timestamp(value):
    if type(value) is not str:raise ServiceUnavailable()
    try:
        stamp=datetime.fromisoformat(value.replace('Z','+00:00'))
        if stamp.tzinfo is None or stamp.utcoffset()!=timedelta(0):raise ValueError()
    except ValueError:raise ServiceUnavailable() from None
    return value


def _clock_basis(value):
    required={'clock_id','subject_id','data_class','policy_ref','policy_revision',
              'anchor_at','lifetime_seconds','shortened_at','expires_at',
              'safety_revision','pauses'}
    if type(value) is not dict or value.keys()!=required:raise ServiceUnavailable()
    for field in ('clock_id','subject_id'):canonical_uuid(value[field])
    if value['data_class'] not in ('triage_command_binding_private','triage_command_recovery_private','triage_command_access_private','triage_command_purge_private'):raise ServiceUnavailable()
    if value['policy_ref']!=POLICY_REF:raise ServiceUnavailable()
    for field in ('policy_revision','safety_revision','lifetime_seconds'):
        if type(value[field]) is not int or value[field]<1:raise ServiceUnavailable()
    expected={'triage_command_binding_private':SETTINGS['TC-BIND'][1],
              'triage_command_recovery_private':SETTINGS['TC-RECOVER'][1],
              'triage_command_access_private':SETTINGS['TC-AUDIT'][1],
              'triage_command_purge_private':SETTINGS['TC-PURGE-ACCOUNT'][1]}
    if value['lifetime_seconds']!=expected[value['data_class']] or value['policy_revision']!=1+(value['shortened_at'] is not None):raise ServiceUnavailable()
    _timestamp(value['anchor_at']);_timestamp(value['expires_at'])
    if value['shortened_at'] is not None:
        if value['data_class']!='triage_command_recovery_private':raise ServiceUnavailable()
        _timestamp(value['shortened_at'])
        if _parse_iso(value['shortened_at'])<_parse_iso(value['anchor_at']):raise ServiceUnavailable()
    if type(value['pauses']) is not list:raise ServiceUnavailable()
    for pause in value['pauses']:
        if type(pause) is not dict or pause.keys()!={'pause_id','cause','paused_at','resumed_at'}:raise ServiceUnavailable()
        canonical_uuid(pause['pause_id']);_timestamp(pause['paused_at'])
        if pause['cause'] not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
        if pause['resumed_at'] is not None:_timestamp(pause['resumed_at'])
    parse=lambda stamp:datetime.fromisoformat(stamp.replace('Z','+00:00'))
    intervals=[(parse(p['paused_at']),None if p['resumed_at'] is None else parse(p['resumed_at'])) for p in value['pauses']]
    reconstructed=effective_deadline(parse(value['anchor_at']),value['lifetime_seconds'],
        intervals,shortened_at=None if value['shortened_at'] is None else parse(value['shortened_at']))
    if reconstructed is None or reconstructed!=parse(value['expires_at']):raise ServiceUnavailable()


def validate_intention(record):
    if type(record) is not dict or record.keys()!={'tenant','epoch','operation_id','kind','subject_id','clocks','observed_at','policy_ref'}:raise ServiceUnavailable()
    for field in ('tenant','epoch','operation_id','subject_id'):canonical_uuid(record[field])
    if record['kind'] not in ('binding','recovery','audit') or record['policy_ref']!=POLICY_REF:raise ServiceUnavailable()
    _timestamp(record['observed_at'])
    if type(record['clocks']) is not list or not record['clocks']:raise ServiceUnavailable()
    ids=[]
    for clock in record['clocks']:_clock_basis(clock);ids.append(clock['clock_id'])
    if ids!=sorted(set(ids)):raise ServiceUnavailable()
    if any(c['subject_id']!=record['subject_id'] for c in record['clocks']):raise ServiceUnavailable()
    allowed={'binding':{'triage_command_binding_private'},
             'recovery':{'triage_command_binding_private','triage_command_recovery_private'},
             'audit':{'triage_command_access_private'}}[record['kind']]
    if not {c['data_class'] for c in record['clocks']}<=allowed:raise ServiceUnavailable()
    return _canonical(record)


class FictionalRetainedAccounting:
    """Closed durable intention, safety, lineage and ready-receipt accounting.

    One SQLite transaction serializes idempotence and monotonic sequence. The
    DB identity survives reopening; wrong store installation refuses. This
    verifies neither physical fsync behavior nor multiprocess real custody.
    """
    def __init__(self,path:Path,*,store_id:str,remaining_ms=5000):
        self.store_id=canonical_uuid(store_id)
        self._lock=threading.RLock()
        if type(remaining_ms) is not int or remaining_ms<=0:raise ServiceUnavailable()
        deadline=time.monotonic()+remaining_ms/1000
        self._db=None
        try:
            self._db=sqlite3.connect(str(path),isolation_level=None,check_same_thread=False,timeout=remaining_ms/1000)
            self._db.set_progress_handler(lambda:int(time.monotonic()>=deadline),1)
            self._db.execute('PRAGMA synchronous=FULL')
            self._db.execute('PRAGMA foreign_keys=ON')
            self._db.executescript('''
            CREATE TABLE IF NOT EXISTS identity(singleton INTEGER PRIMARY KEY CHECK(singleton=1),store_id TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS intentions(
              sequence INTEGER NOT NULL,tenant TEXT NOT NULL,epoch TEXT NOT NULL,
              operation_id TEXT PRIMARY KEY,target TEXT NOT NULL UNIQUE,
              payload TEXT NOT NULL,digest TEXT NOT NULL,completion TEXT,
              CHECK(completion IS NULL OR completion IN ('completed','stayed','aborted')),
              UNIQUE(tenant,sequence));
            CREATE TABLE IF NOT EXISTS retained_counters(tenant TEXT PRIMARY KEY,next_sequence INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS retained_checkpoints(tenant TEXT NOT NULL,sequence INTEGER NOT NULL,PRIMARY KEY(tenant,sequence));
            CREATE TABLE IF NOT EXISTS retained_records(
              tenant TEXT NOT NULL,sequence INTEGER NOT NULL,epoch TEXT NOT NULL,
              kind TEXT NOT NULL,record_id TEXT NOT NULL UNIQUE,payload TEXT NOT NULL,digest TEXT NOT NULL,
              PRIMARY KEY(tenant,sequence));
            CREATE TABLE IF NOT EXISTS retained_baselines(
              tenant TEXT NOT NULL,epoch TEXT NOT NULL,checkpoint INTEGER NOT NULL,
              sequence INTEGER NOT NULL,baseline_id TEXT NOT NULL UNIQUE,payload TEXT NOT NULL,
              established INTEGER NOT NULL CHECK(established IN (0,1)),
              PRIMARY KEY(tenant,epoch));
            CREATE TABLE IF NOT EXISTS retained_restore_sessions(
              tenant TEXT NOT NULL,source_epoch TEXT NOT NULL,source_checkpoint INTEGER NOT NULL,
              session_id TEXT NOT NULL PRIMARY KEY,payload TEXT NOT NULL,sequence INTEGER NOT NULL,
              state TEXT NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','ready')));
            CREATE UNIQUE INDEX IF NOT EXISTS one_pending_restore ON retained_restore_sessions(tenant,source_epoch,source_checkpoint) WHERE state='pending';
            CREATE TABLE IF NOT EXISTS retained_floor(tenant TEXT PRIMARY KEY,sequence INTEGER NOT NULL,manifest TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS retained_target_baselines(
              tenant TEXT NOT NULL,session_id TEXT NOT NULL,version INTEGER NOT NULL,
              baseline_id TEXT NOT NULL UNIQUE,sequence INTEGER NOT NULL,payload TEXT NOT NULL,
              digest TEXT NOT NULL,established INTEGER NOT NULL DEFAULT 0,
              PRIMARY KEY(tenant,session_id,version));
            CREATE TABLE IF NOT EXISTS retained_restore_barriers(
              tenant TEXT NOT NULL,session_id TEXT NOT NULL,clock_id TEXT NOT NULL,
              pause_id TEXT NOT NULL UNIQUE,entered_at TEXT NOT NULL,sequence INTEGER NOT NULL,
              PRIMARY KEY(tenant,session_id,clock_id));
            CREATE TABLE IF NOT EXISTS retained_ready_receipts(
              tenant TEXT NOT NULL,session_id TEXT NOT NULL,version INTEGER NOT NULL,
              payload TEXT NOT NULL,PRIMARY KEY(tenant,session_id));
            ''')
            self._db.execute('INSERT OR IGNORE INTO identity VALUES(1,?)',(self.store_id,))
            if self._db.execute('SELECT store_id FROM identity').fetchone()!=(self.store_id,):
                raise ServiceUnavailable()
            self._db.set_progress_handler(None,0)
            if time.monotonic()>=deadline:raise ServiceUnavailable()
        except BaseException as failure:
            _failed_acquisition(failure,self)
    @classmethod
    def create_new(cls,path:Path,*,store_id:str,remaining_ms):
        """Explicit exclusive creation; interrupted files are never reset."""
        canonical_uuid(store_id)
        if type(remaining_ms) is not int or remaining_ms<=0:raise ServiceUnavailable()
        deadline=time.monotonic()+remaining_ms/1000
        obj=None;child_pending=False
        try:
            _create_exclusive_store_file(path)
            bound=Path(path).absolute();stat=bound.stat();identity=(stat.st_dev,stat.st_ino)
            left=int((deadline-time.monotonic())*1000)
            child_pending=True
            obj=cls(path,store_id=store_id,remaining_ms=left)
            child_pending=False
            stat=bound.stat()
            if (stat.st_dev,stat.st_ino)!=identity:raise ServiceUnavailable()
            obj._bound_path=bound;obj._bound_identity=identity
            _sync_store_directory(path)
            if time.monotonic()>=deadline:raise ServiceUnavailable()
            return obj
        except BaseException as failure:
            _failed_acquisition(failure,obj,child_pending=child_pending)
    @classmethod
    def open_existing(cls,path:Path,*,store_id:str,remaining_ms):
        """Open-only path: no CREATE, identity INSERT, baseline or repair."""
        canonical_uuid(store_id)
        if type(remaining_ms) is not int or remaining_ms<=0:raise ServiceUnavailable()
        deadline=time.monotonic()+remaining_ms/1000
        obj=cls.__new__(cls);obj.store_id=store_id;obj._lock=threading.RLock();obj._db=None
        try:
            obj._bound_path=Path(path).absolute();stat=obj._bound_path.stat()
            obj._bound_identity=(stat.st_dev,stat.st_ino)
            obj._db=sqlite3.connect(Path(path).absolute().as_uri()+'?mode=rw',uri=True,
                isolation_level=None,check_same_thread=False,timeout=remaining_ms/1000)
            obj._db.execute('PRAGMA synchronous=FULL')
            obj._db.execute('PRAGMA foreign_keys=ON')
            with obj._transaction(int((deadline-time.monotonic())*1000)):
                if obj._db.execute('SELECT singleton,store_id FROM identity').fetchall()!=[(1,store_id)]:raise ServiceUnavailable()
                expected=obj._base_tables()
                tables={r[0] for r in obj._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if tables!=expected|obj._extension_tables():raise ServiceUnavailable()
            return obj
        except BaseException as failure:
            _failed_acquisition(failure,obj)
    def _base_tables(self):
        return {'identity','intentions','retained_counters','retained_checkpoints',
            'retained_records','retained_baselines','retained_restore_sessions',
            'retained_floor','retained_target_baselines','retained_restore_barriers',
            'retained_ready_receipts'}

    def _extension_tables(self):
        return set()

    def _check_profile_extension(self):
        # An already-open legacy owner must also remain fenced after W3. This
        # survives sentinel removal: only explicit future versioned compaction
        # may change the extension, never ordinary baseline/floor code.
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables!=self._base_tables():raise ServiceUnavailable()

    def _profile_record(self,tenant,sequence,epoch,kind,identity,value):
        # Closed extension point for the separate profile storage owner only.
        # The incumbent scanner does not accept or skip either new record kind.
        raise ServiceUnavailable()

    def close(self):
        if self._db is not None:
            try:self._db.close()
            except BaseException as failure:
                _raise_store_failure(failure,scope='close',owners=(self,))
            self._db=None
    @contextmanager
    def _transaction(self,remaining_ms):
        if self._db is None:raise ServiceUnavailable()
        if type(remaining_ms) is not int or remaining_ms<=0:raise ServiceUnavailable()
        deadline=time.monotonic()+remaining_ms/1000
        if hasattr(self,'_bound_path'):
            try:
                stat=self._bound_path.stat()
                if (stat.st_dev,stat.st_ino)!=self._bound_identity:raise ServiceUnavailable()
            except Exception:raise ServiceUnavailable() from None
        left=int((deadline-time.monotonic())*1000)
        if left<=0 or not self._lock.acquire(timeout=left/1000):raise ServiceUnavailable()
        phase='before_begin';primary=None
        try:
            left=int((deadline-time.monotonic())*1000)
            if left<=0:raise ServiceUnavailable()
            self._deadline=deadline
            self._db.set_progress_handler(lambda:int(time.monotonic()>=deadline),1)
            self._db.execute('PRAGMA busy_timeout='+str(left))
            phase='begin_attempted'
            self._db.execute('BEGIN IMMEDIATE');phase='body'
            self._touched=set()
            self._check_profile_extension()
            yield
            if time.monotonic()>=deadline:raise ServiceUnavailable()
            for tenant in self._touched:
                sequence=self._db.execute('SELECT next_sequence FROM retained_counters WHERE tenant=?',(tenant,)).fetchone()[0]
                self._db.execute('INSERT OR IGNORE INTO retained_checkpoints VALUES(?,?)',(tenant,sequence))
            phase='commit_attempted'
            self._db.execute('COMMIT');phase='commit_observed'
            if time.monotonic()>=deadline:raise ServiceUnavailable()
        except BaseException as failure:primary=failure
        finally:
            failures,outcome,complete=_finish_store_transaction(self._db,self._lock,phase)
        if primary is not None or failures:
            _raise_store_failure(primary if primary is not None else failures[0][1],
                scope='transaction',failures=failures,owners=(self,),outcome=outcome,
                cleanup_complete=complete)
    def _validate_deletion(self,record):
        return validate_intention(record)
    def _deletion_kind(self,record):
        self._validate_deletion(record)
        return 'intention'
    def retain_intention(self,operation,*,remaining_ms):
        try:payload=self._validate_deletion(operation)
        except Exception:raise ServiceUnavailable() from None
        digest=hashlib.sha256(payload.encode('utf-8')).hexdigest()
        # Exact target basis deduplication survives a local plan rollback. The
        # retained original operation id is not silently overwritten.
        target=_canonical({key:operation[key] for key in ('tenant','epoch','kind','subject_id','clocks','policy_ref')})
        with self._transaction(remaining_ms):
            row=self._db.execute('SELECT sequence,payload,digest FROM intentions WHERE operation_id=?',(operation['operation_id'],)).fetchone()
            if row:
                if row[1]!=payload:raise ServiceUnavailable()
                return DurableReceipt(self.store_id,row[0],row[2],operation['operation_id'])
            prior=self._db.execute('SELECT sequence,digest,operation_id FROM intentions WHERE target=?',(target,)).fetchone()
            if prior:return DurableReceipt(self.store_id,prior[0],prior[1],prior[2])
            sequence=self._append(operation['tenant'],operation['epoch'],self._deletion_kind(operation),operation['operation_id'],operation)
            self._db.execute('INSERT INTO intentions(sequence,tenant,epoch,operation_id,target,payload,digest) VALUES(?,?,?,?,?,?,?)',(sequence,operation['tenant'],operation['epoch'],operation['operation_id'],target,payload,digest))
            receipt=DurableReceipt(self.store_id,sequence,digest,operation['operation_id'])
        return receipt
    def record_completion(self,operation_id,disposition,*,remaining_ms):
        canonical_uuid(operation_id)
        if disposition not in ('completed','stayed','aborted'):raise ServiceUnavailable()
        with self._transaction(remaining_ms):
            row=self._db.execute('SELECT completion,payload,digest FROM intentions WHERE operation_id=?',(operation_id,)).fetchone()
            if row is None or row[0] not in (None,disposition):raise ServiceUnavailable()
            encoded=self._validate_deletion(json.loads(row[1]))
            if encoded!=row[1] or hashlib.sha256(encoded.encode()).hexdigest()!=row[2]:raise ServiceUnavailable()
            self._db.execute('UPDATE intentions SET completion=? WHERE operation_id=?',(disposition,operation_id))
            if row[0] is None:
                import uuid
                tenant,epoch=self._db.execute('SELECT tenant,epoch FROM intentions WHERE operation_id=?',(operation_id,)).fetchone()
                self._append(tenant,epoch,'completion',str(uuid.uuid4()),{'operation_id':operation_id,'disposition':disposition})
    def lookup(self,operation_id,*,remaining_ms):
        canonical_uuid(operation_id)
        with self._transaction(remaining_ms):
            row=self._db.execute('SELECT sequence,payload,digest,completion FROM intentions WHERE operation_id=?',(operation_id,)).fetchone()
            if row is None:return None
            record=json.loads(row[1]);encoded=self._validate_deletion(record)
            if encoded!=row[1] or hashlib.sha256(encoded.encode()).hexdigest()!=row[2] or record['operation_id']!=operation_id:raise ServiceUnavailable()
            return {'receipt':DurableReceipt(self.store_id,row[0],row[2],operation_id),
                    'record':record,'completion':row[3]}

    def _append(self,tenant,epoch,kind,record_id,payload):
        encoded=_canonical(payload);digest=hashlib.sha256(encoded.encode('utf-8')).hexdigest()
        self._db.execute('INSERT OR IGNORE INTO retained_counters VALUES(?,0)',(tenant,))
        sequence=self._db.execute('SELECT next_sequence FROM retained_counters WHERE tenant=?',(tenant,)).fetchone()[0]+1
        self._db.execute('UPDATE retained_counters SET next_sequence=? WHERE tenant=?',(sequence,tenant))
        self._db.execute('INSERT INTO retained_records VALUES(?,?,?,?,?,?,?)',(tenant,sequence,epoch,kind,record_id,encoded,digest))
        self._touched.add(tenant)
        return sequence

    def checkpoint(self,tenant,*,remaining_ms):
        canonical_uuid(tenant)
        with self._transaction(remaining_ms):
            row=self._db.execute('SELECT next_sequence FROM retained_counters WHERE tenant=?',(tenant,)).fetchone()
            return row[0] if row else 0

    def admit_baseline(self,*,tenant,epoch,checkpoint,active_safety_state,remaining_ms):
        """Initial fictional deployment baseline only, before any intentions.

        Successor/target baselines use admit_target_baseline and the exact local
        ready receipt; they cannot be invented through this initial entry point.
        """
        import uuid
        canonical_uuid(tenant);canonical_uuid(epoch)
        if type(checkpoint) is not int or checkpoint!=0 or active_safety_state!=[]:raise ServiceUnavailable()
        payload={'tenant':tenant,'epoch':epoch,'checkpoint':0,'active_safety_state':[],'parent_epoch':None}
        encoded=_canonical(payload)
        with self._transaction(remaining_ms):
            existing=self._db.execute('SELECT sequence,baseline_id,payload FROM retained_baselines WHERE tenant=? AND epoch=?',(tenant,epoch)).fetchone()
            if existing:
                if existing[2]!=encoded:raise ServiceUnavailable()
                return DurableReceipt(self.store_id,existing[0],hashlib.sha256(encoded.encode()).hexdigest(),existing[1])
            if self._db.execute('SELECT 1 FROM retained_records WHERE tenant=?',(tenant,)).fetchone():raise ServiceUnavailable()
            identity=str(uuid.uuid4());sequence=self._append(tenant,epoch,'baseline',identity,payload)
            self._db.execute('INSERT INTO retained_baselines VALUES(?,?,?,?,?,?,1)',(tenant,epoch,0,sequence,identity,encoded))
            self._db.execute('INSERT INTO retained_floor VALUES(?,0,?)',(tenant,_canonical({'store_id':self.store_id,'epoch':epoch,'floor':0,'baseline_id':identity,'active_safety':[]})))
            return DurableReceipt(self.store_id,sequence,hashlib.sha256(encoded.encode()).hexdigest(),identity)

    def _safety(self,record,opening,remaining_ms):
        import uuid
        if type(record) is not dict or record.keys()!={'tenant','epoch','safety_id','clock_id','cause','observed_at'}:raise ServiceUnavailable()
        for key in ('tenant','epoch','safety_id'):canonical_uuid(record[key])
        if record['clock_id'] is not None:canonical_uuid(record['clock_id'])
        if record['cause'] not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
        _timestamp(record['observed_at']);kind='safety_open' if opening else 'safety_close'
        with self._transaction(remaining_ms):
            rows=self._db.execute('SELECT payload FROM retained_records WHERE tenant=? AND kind=? ORDER BY sequence',(record['tenant'],kind)).fetchall()
            prior=[json.loads(r[0]) for r in rows if json.loads(r[0])['safety_id']==record['safety_id']]
            if prior:
                if prior!=[record]:raise ServiceUnavailable()
                return
            if not opening:
                opened=self._db.execute("SELECT payload FROM retained_records WHERE tenant=? AND kind='safety_open'",(record['tenant'],)).fetchall()
                match=[json.loads(r[0]) for r in opened if json.loads(r[0])['safety_id']==record['safety_id']]
                if len(match)!=1 or any(match[0][k]!=record[k] for k in ('tenant','epoch','clock_id','cause')):raise ServiceUnavailable()
            self._append(record['tenant'],record['epoch'],kind,str(uuid.uuid4()),record)

    def retain_safety_open(self,record,*,remaining_ms):
        return self._safety(record,True,remaining_ms)
    def retain_safety_close(self,record,*,remaining_ms):
        return self._safety(record,False,remaining_ms)

    def _validate_compact_source(self,tenant,epoch,sequence,baseline_id,payload,floor):
        required={'format','store_id','tenant','session_id','target_epoch','baseline_id','version',
                  'record_sha256','ready_at','safety_revision','floor'}
        if type(payload) is not dict or payload.keys()!=required or payload['format']!='triage-command-source/v1':raise ServiceUnavailable()
        if payload['store_id']!=self.store_id or payload['tenant']!=tenant or payload['target_epoch']!=epoch or payload['baseline_id']!=baseline_id:raise ServiceUnavailable()
        for key in ('session_id','target_epoch','baseline_id'):canonical_uuid(payload[key])
        for key in ('version','safety_revision'):
            if type(payload[key]) is not int or payload[key]<1:raise ServiceUnavailable()
        if type(payload['floor']) is not int or not sequence<=payload['floor']<=floor:raise ServiceUnavailable()
        if type(payload['record_sha256']) is not str or len(payload['record_sha256'])!=64 or any(c not in '0123456789abcdef' for c in payload['record_sha256']):raise ServiceUnavailable()
        _timestamp(payload['ready_at'])
        receipt={k:payload[k] for k in ('session_id','version','baseline_id','record_sha256','ready_at','safety_revision')}
        row=self._db.execute('SELECT payload,digest,established FROM retained_target_baselines WHERE tenant=? AND baseline_id=? AND session_id=? AND version=?',
            (tenant,baseline_id,payload['session_id'],payload['version'])).fetchone()
        ready=self._db.execute('SELECT payload FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,payload['session_id'])).fetchone()
        if row is None or json.loads(row[0])!=payload or row[1]!=payload['record_sha256'] or row[2]!=1 or ready is None or json.loads(ready[0])!=receipt:raise ServiceUnavailable()

    def _compact_supported_source(self,tenant,latest,new_floor):
        """Erase full snapshots, retaining only exact current receipt/support.

        This is not a new baseline or a new readiness attestation. The original
        commitment/identity stays fixed; old backups below the floor refuse.
        """
        original=json.loads(latest[4]);identity=original.get('session_id')
        if identity is None:return  # Initial empty baseline already is minimal.
        row=self._db.execute('SELECT version,payload FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,identity)).fetchone()
        if row is None:raise ServiceUnavailable()
        receipt=json.loads(row[1]);required={'session_id','version','baseline_id','record_sha256','ready_at','safety_revision'}
        if receipt.keys()!=required or receipt['baseline_id']!=latest[3] or receipt['version']!=row[0]:raise ServiceUnavailable()
        self._ready_match(tenant,receipt,require_established=True)
        _timestamp(receipt['ready_at'])
        compact=receipt|{'format':'triage-command-source/v1','store_id':self.store_id,'tenant':tenant,
            'target_epoch':latest[0],'floor':new_floor}
        encoded=_canonical(compact)
        self._db.execute('UPDATE retained_target_baselines SET payload=? WHERE tenant=? AND baseline_id=?',(encoded,tenant,latest[3]))
        self._db.execute('UPDATE retained_baselines SET payload=? WHERE tenant=? AND epoch=? AND baseline_id=?',(encoded,tenant,latest[0],latest[3]))
        self._validate_compact_source(tenant,latest[0],latest[2],latest[3],compact,new_floor)

    def _scan(self,tenant,upper=None):
        """Validate one retained interval; caller owns the SQLite transaction."""
        floor=self._db.execute('SELECT sequence,manifest FROM retained_floor WHERE tenant=?',(tenant,)).fetchone()
        counter=self._db.execute('SELECT next_sequence FROM retained_counters WHERE tenant=?',(tenant,)).fetchone()
        if not floor or not counter:raise ServiceUnavailable()
        upper=counter[0] if upper is None else upper
        if type(upper) is not int or not floor[0]<=upper<=counter[0]:raise ServiceUnavailable()
        state=json.loads(floor[1])
        if state.get('store_id')!=self.store_id or state.get('floor')!=floor[0] or state.get('active_safety')!=[]:raise ServiceUnavailable()
        if upper!=floor[0] and self._db.execute('SELECT 1 FROM retained_checkpoints WHERE tenant=? AND sequence=?',(tenant,upper)).fetchone() is None:raise ServiceUnavailable()
        rows=self._db.execute('SELECT sequence,epoch,kind,record_id,payload,digest FROM retained_records WHERE tenant=? AND sequence>? AND sequence<=? ORDER BY sequence',(tenant,floor[0],upper)).fetchall()
        if len(rows)!=upper-floor[0] or any(row[0]!=floor[0]+index+1 for index,row in enumerate(rows)):raise ServiceUnavailable()
        baselines=self._db.execute('SELECT epoch,checkpoint,sequence,baseline_id,payload FROM retained_baselines WHERE tenant=? AND established=1',(tenant,)).fetchall()
        if not baselines:raise ServiceUnavailable()
        for epoch,checkpoint,sequence,baseline_id,encoded in baselines:
            value=json.loads(encoded)
            if 'format' in value:self._validate_compact_source(tenant,epoch,sequence,baseline_id,value,floor[0])
        epochs={r[0] for r in baselines};sessions={}
        for payload, in self._db.execute('SELECT payload FROM retained_restore_sessions WHERE tenant=?',(tenant,)):
            value=json.loads(payload);sessions[value['session_id']]=value;epochs.add(value['target_epoch'])
        if state.get('epoch') not in epochs or state.get('baseline_id') not in {r[3] for r in baselines}:raise ServiceUnavailable()
        active={};intervals={};records=[];intentions=set();safety_checkpoint=floor[0]
        for sequence,epoch,kind,identity,payload,digest in rows:
            if time.monotonic()>=self._deadline:raise ServiceUnavailable()
            canonical_uuid(identity)
            if epoch not in epochs or hashlib.sha256(payload.encode()).hexdigest()!=digest:raise ServiceUnavailable()
            value=json.loads(payload)
            if kind in ('intention','admission_intention'):
                self._validate_deletion(value)
                if kind!=self._deletion_kind(value):raise ServiceUnavailable()
                if value['tenant']!=tenant or value['epoch']!=epoch or value['operation_id']!=identity:raise ServiceUnavailable()
                intentions.add(value['operation_id'])
            elif kind=='completion':
                if set(value)!={'operation_id','disposition'} or value['operation_id'] not in intentions or value['disposition'] not in ('completed','stayed','aborted'):raise ServiceUnavailable()
            elif kind=='baseline':
                if not any(r[0]==epoch and json.loads(r[4])==value and r[3]==identity for r in baselines):raise ServiceUnavailable()
            elif kind in ('safety_open','safety_close'):
                if set(value)!={'tenant','epoch','safety_id','clock_id','cause','observed_at'} or value['tenant']!=tenant or value['epoch']!=epoch:raise ServiceUnavailable()
                canonical_uuid(value['safety_id']);_timestamp(value['observed_at'])
                if value['clock_id'] is not None:canonical_uuid(value['clock_id'])
                if value['cause'] not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
                safety_checkpoint=sequence
                if kind=='safety_open':
                    if value['safety_id'] in intervals:raise ServiceUnavailable()
                    intervals[value['safety_id']]={'open':value,'close':None,'open_sequence':sequence,'close_sequence':None};active[value['safety_id']]=value
                else:
                    opened=active.get(value['safety_id'])
                    if not opened or any(value[k]!=opened[k] for k in ('tenant','epoch','clock_id','cause')) or datetime.fromisoformat(value['observed_at'])<datetime.fromisoformat(opened['observed_at']):raise ServiceUnavailable()
                    intervals[value['safety_id']]['close']=value;intervals[value['safety_id']]['close_sequence']=sequence;del active[value['safety_id']]
            elif kind=='restore_session':
                if sessions.get(identity)!=value or value['source_epoch']!=epoch:raise ServiceUnavailable()
            elif kind=='restore_barrier':
                if type(value) is not dict or value.keys()!={'tenant','session_id','clock_id','pause_id','entered_at'} or value['tenant']!=tenant:raise ServiceUnavailable()
                session=sessions.get(value['session_id'])
                if not session or session['target_epoch']!=epoch:raise ServiceUnavailable()
                found=self._db.execute('SELECT pause_id,entered_at FROM retained_restore_barriers WHERE tenant=? AND session_id=? AND clock_id=?',(tenant,value['session_id'],value['clock_id'])).fetchone()
                if found!=(value['pause_id'],value['entered_at']):raise ServiceUnavailable()
            elif kind=='target_baseline':
                found=self._db.execute('SELECT payload FROM retained_target_baselines WHERE tenant=? AND baseline_id=?',(tenant,identity)).fetchone()
                if not found or json.loads(found[0])!=value or value['target_epoch']!=epoch:raise ServiceUnavailable()
            elif kind=='target_ready':
                found=self._db.execute('SELECT payload FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,value.get('session_id'))).fetchone()
                if not found or json.loads(found[0])!=value or not any(r[0]==epoch and r[3]==value.get('baseline_id') for r in baselines):raise ServiceUnavailable()
            elif kind in ('profile_prepare','profile_ready'):
                self._profile_record(tenant,sequence,epoch,kind,identity,value)
            else:raise ServiceUnavailable()
            records.append({'sequence':sequence,'epoch':epoch,'kind':kind,'record_id':identity,'record':value})
        return {'floor':floor[0],'upper':upper,'records':records,'active_safety':list(active.values()),
                'intervals':list(intervals.values()),'safety_checkpoint':safety_checkpoint,'baselines':baselines}

    def freeze_coverage(self,*,tenant,source_epoch,source_checkpoint,target_session,
                        upper_checkpoint,remaining_ms,source_ready_receipt=None):
        canonical_uuid(tenant);canonical_uuid(source_epoch);canonical_uuid(target_session)
        if type(source_checkpoint) is not int or source_checkpoint<0:raise ServiceUnavailable()
        with self._transaction(remaining_ms):
            return self._coverage(tenant=tenant,source_epoch=source_epoch,
                source_checkpoint=source_checkpoint,target_session=target_session,
                upper_checkpoint=upper_checkpoint,source_ready_receipt=source_ready_receipt)

    def _coverage(self,*,tenant,source_epoch,source_checkpoint,target_session,
                  upper_checkpoint,source_ready_receipt=None):
        """Existing closed coverage rules; caller owns the same R transaction."""
        scan=self._scan(tenant,upper_checkpoint)
        bases={r[0]:r for r in scan['baselines']}
        baseline=bases.get(source_epoch)
        if not baseline or source_checkpoint<max(scan['floor'],baseline[1]) or source_checkpoint>upper_checkpoint:raise ServiceUnavailable()
        if source_checkpoint!=scan['floor'] and self._db.execute('SELECT 1 FROM retained_checkpoints WHERE tenant=? AND sequence=?',(tenant,source_checkpoint)).fetchone() is None:raise ServiceUnavailable()
        payload=json.loads(baseline[4])
        if payload.get('parent_epoch') is not None or 'session_id' in payload:
            if not source_ready_receipt:raise ServiceUnavailable()
            self._ready_match(tenant,source_ready_receipt,require_established=True)
            if source_ready_receipt['baseline_id']!=baseline[3]:raise ServiceUnavailable()
        lineage=[source_epoch];current=source_epoch
        while True:
            children=[r for r in scan['baselines'] if json.loads(r[4]).get('predecessor_epoch',json.loads(r[4]).get('source_epoch'))==current and r[2]<=upper_checkpoint]
            if not children:break
            if len(children)!=1 or children[0][0] in lineage:raise ServiceUnavailable()
            child=children[0];body=json.loads(child[4])
            if body['upper_checkpoint']>child[2] or body['source_checkpoint']>body['upper_checkpoint']:raise ServiceUnavailable()
            lineage.append(child[0]);current=child[0]
        # Every recorded destruction must belong to the supported linear
        # ancestry or a linked successor. A pending target is not a source.
        ancestors=set(lineage);cursor=source_epoch
        while json.loads(bases[cursor][4]).get('predecessor_epoch',json.loads(bases[cursor][4]).get('source_epoch')) is not None:
            parent=json.loads(bases[cursor][4]).get('predecessor_epoch',json.loads(bases[cursor][4]).get('source_epoch'))
            if parent not in bases:
                if bases[cursor][2]<=scan['floor']:break
                raise ServiceUnavailable()
            if parent in ancestors:raise ServiceUnavailable()
            ancestors.add(parent);cursor=parent
        if any(r['epoch'] not in ancestors for r in scan['records'] if r['kind'] in ('intention','admission_intention')):raise ServiceUnavailable()
        return {'complete':True,'store_id':self.store_id,'tenant':tenant,
            'source_epoch':source_epoch,'source_checkpoint':source_checkpoint,
            'target_session':target_session,'upper_checkpoint':upper_checkpoint,
            'floor':scan['floor'],'baseline':payload,'lineage':lineage,'supported_epochs':sorted(ancestors),
            'records':scan['records'],'active_safety':scan['active_safety']}
    def safety_snapshot(self,tenant,*,remaining_ms):
        canonical_uuid(tenant)
        with self._transaction(remaining_ms):
            scan=self._scan(tenant)
            return {'checkpoint':scan['safety_checkpoint'],'active_safety':scan['active_safety'],
                    'intervals':scan['intervals']}

    def _ready_match(self,tenant,receipt,*,require_established=False):
        required={'session_id','version','baseline_id','record_sha256'}
        if type(receipt) is not dict or not required<=receipt.keys() or receipt.keys()-required-{'ready_at','safety_revision'}:raise ServiceUnavailable()
        canonical_uuid(receipt['session_id']);canonical_uuid(receipt['baseline_id'])
        if type(receipt['version']) is not int or receipt['version']<1:raise ServiceUnavailable()
        row=self._db.execute('SELECT sequence,payload,digest,established FROM retained_target_baselines WHERE tenant=? AND session_id=? AND version=? AND baseline_id=?',(tenant,receipt['session_id'],receipt['version'],receipt['baseline_id'])).fetchone()
        if not row or row[2]!=receipt['record_sha256'] or (require_established and not row[3]):raise ServiceUnavailable()
        body=json.loads(row[1])
        if body.get('format')=='triage-command-source/v1':
            floor=self._db.execute('SELECT sequence FROM retained_floor WHERE tenant=?',(tenant,)).fetchone()
            if floor is None:raise ServiceUnavailable()
            self._validate_compact_source(tenant,body['target_epoch'],row[0],receipt['baseline_id'],body,floor[0])
            exact={k:body[k] for k in ('session_id','version','baseline_id','record_sha256','ready_at','safety_revision')}
            if receipt!=exact:raise ServiceUnavailable()
        if require_established:
            established=self._db.execute('SELECT payload FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,receipt['session_id'])).fetchone()
            if not established or any(json.loads(established[0]).get(k)!=v for k,v in receipt.items()):raise ServiceUnavailable()
        return row

    def traffic_guard(self,tenant,epoch,*,remaining_ms,local_receipt=None,active_session=None):
        """No external-only pending admission can disappear in a local rollback.

        A reconciling local session permits only its caller's indeterminate read;
        ready traffic requires the actual local committed baseline identity.
        """
        canonical_uuid(tenant);canonical_uuid(epoch)
        with self._transaction(remaining_ms):
            scan=self._scan(tenant)
            latest=max(scan['baselines'],key=lambda r:r[2])
            if epoch!=latest[0]:
                active=self._db.execute("SELECT payload FROM retained_restore_sessions WHERE tenant=? AND session_id=? AND state='pending'",(tenant,active_session)).fetchone() if active_session else None
                matching_local=False
                if local_receipt and {'ready_at','safety_revision'}<=local_receipt.keys():
                    row=self._ready_match(tenant,local_receipt)
                    body=json.loads(row[1]);_timestamp(local_receipt['ready_at'])
                    matching_local=(not row[3] and body['target_epoch']==epoch and body['safety_revision']==local_receipt['safety_revision'] and _parse_iso(local_receipt['ready_at'])>=_parse_iso(body.get('closure_at',body.get('ready_at'))))
                if (not active or json.loads(active[0])['target_epoch']!=epoch) and not matching_local:raise ServiceUnavailable()
            for payload, in self._db.execute('SELECT payload FROM retained_restore_sessions WHERE tenant=?',(tenant,)):
                session=json.loads(payload)
                ready=self._db.execute('SELECT payload FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,session['session_id'])).fetchone()
                if ready:continue
                if active_session==session['session_id'] and epoch==session['target_epoch']:continue
                if local_receipt and local_receipt['session_id']==session['session_id']:
                    row=self._ready_match(tenant,local_receipt)
                    if json.loads(row[1])['target_epoch']==epoch:continue
                raise ServiceUnavailable()
            if local_receipt:
                row=self._ready_match(tenant,local_receipt)
                if json.loads(row[1])['target_epoch']!=epoch:raise ServiceUnavailable()

    def admit_target_baseline(self,payload,*,version,remaining_ms):
        required={'tenant','session_id','source_epoch','predecessor_epoch','target_epoch','source_checkpoint','upper_checkpoint',
                  'safety_revision','safety_checkpoint','active_safety','operations','clock_state','closures','closure_at','policy_ref'}
        if type(payload) is not dict or payload.keys()!=required or type(version) is not int or version<1:raise ServiceUnavailable()
        for key in ('tenant','session_id','source_epoch','predecessor_epoch','target_epoch'):canonical_uuid(payload[key])
        if payload['policy_ref']!=POLICY_REF:raise ServiceUnavailable()
        for key in ('source_checkpoint','upper_checkpoint','safety_revision','safety_checkpoint'):
            if type(payload[key]) is not int or payload[key]<0:raise ServiceUnavailable()
        _timestamp(payload['closure_at'])
        for key in ('active_safety','operations','clock_state','closures'):
            if type(payload[key]) is not list:raise ServiceUnavailable()
        for operation in payload['operations']:
            if operation.keys()!={'operation_id','outcome'} or operation['outcome'] not in ('reconstructed_deleted','already_absent'):raise ServiceUnavailable()
            canonical_uuid(operation['operation_id'])
        encoded=_canonical(payload);digest=hashlib.sha256(encoded.encode()).hexdigest()
        with self._transaction(remaining_ms):
            # The v1 target has no profile/admission representation. Check the
            # exact captured prefix BEFORE replay too: an old receipt cannot
            # authorize a history this format could never preserve. Later
            # unrelated records beyond this upper checkpoint do not spoil an
            # otherwise exact supported old-only receipt.
            current=self._scan(payload['tenant'])
            if payload['upper_checkpoint']>current['upper']:raise ServiceUnavailable()
            if any(r['kind'] in ('admission_intention','profile_prepare','profile_ready')
                    and r['sequence']<=payload['upper_checkpoint']
                    for r in current['records']):raise ServiceUnavailable()
            row=self._db.execute('SELECT sequence,baseline_id,payload,digest FROM retained_target_baselines WHERE tenant=? AND session_id=? AND version=?',(payload['tenant'],payload['session_id'],version)).fetchone()
            if row:
                if row[2]!=encoded:raise ServiceUnavailable()
                return DurableReceipt(self.store_id,row[0],row[3],row[1])
            session=self._db.execute('SELECT payload FROM retained_restore_sessions WHERE tenant=? AND session_id=?',(payload['tenant'],payload['session_id'])).fetchone()
            if not session:raise ServiceUnavailable()
            source=json.loads(session[0])
            if any(payload[k]!=source[k] for k in ('source_epoch','target_epoch','source_checkpoint','upper_checkpoint')):raise ServiceUnavailable()
            scan=self._scan(payload['tenant'])
            predecessor=max((r for r in scan['baselines'] if r[2]<=source['upper_checkpoint']),key=lambda r:r[2])
            if payload['predecessor_epoch']!=predecessor[0] or _parse_iso(payload['closure_at'])<_parse_iso(source['entry_at']):raise ServiceUnavailable()
            self._validate_target_state(payload,source)
            covered=self._scan(payload['tenant'],source['upper_checkpoint'])
            operation_ids={r['record']['operation_id'] for r in covered['records'] if r['kind']=='intention'}
            if {v['operation_id'] for v in payload['operations']}!=operation_ids:raise ServiceUnavailable()
            active=[v for v in scan['active_safety'] if v['safety_id']!=payload['session_id']]
            if payload['safety_checkpoint']!=scan['safety_checkpoint'] or _canonical(active)!=_canonical(payload['active_safety']):raise ServiceUnavailable()
            previous=self._db.execute('SELECT coalesce(max(version),0) FROM retained_target_baselines WHERE tenant=? AND session_id=?',(payload['tenant'],payload['session_id'])).fetchone()[0]
            if version!=previous+1:raise ServiceUnavailable()
            identity=str(uuid.uuid4());sequence=self._append(payload['tenant'],payload['target_epoch'],'target_baseline',identity,payload)
            self._db.execute('INSERT INTO retained_target_baselines VALUES(?,?,?,?,?,?,?,0)',(payload['tenant'],payload['session_id'],version,identity,sequence,encoded,digest))
            return DurableReceipt(self.store_id,sequence,digest,identity)

    def _validate_target_state(self,payload,session):
        if payload['safety_revision']<session['safety_revision']:raise ServiceUnavailable()
        operations=payload['operations'];identities=[v['operation_id'] for v in operations]
        if identities!=sorted(set(identities)):raise ServiceUnavailable()
        closures=payload['closures'];seen=[]
        for value in closures:
            if type(value) is not dict or value.keys()!={'pause_id','clock_id','entered_at','resumed_at'}:raise ServiceUnavailable()
            canonical_uuid(value['pause_id']);canonical_uuid(value['clock_id'])
            if _parse_iso(value['resumed_at'])!=_parse_iso(payload['closure_at']):raise ServiceUnavailable()
            seen.append((value['clock_id'],value['pause_id']))
        expected={(v['clock_id'],v['pause_id']):session['entry_at'] for v in session['barriers']}
        for clock,pause,entered in self._db.execute('SELECT clock_id,pause_id,entered_at FROM retained_restore_barriers WHERE tenant=? AND session_id=?',(payload['tenant'],payload['session_id'])):expected[(clock,pause)]=entered
        if sorted(seen)!=sorted(expected):raise ServiceUnavailable()
        if any(_parse_iso(value['entered_at'])!=_parse_iso(expected[(value['clock_id'],value['pause_id'])]) for value in closures):raise ServiceUnavailable()
        clocks=[]
        for value in payload['clock_state']:
            required={'clock_id','subject_id','data_class','anchor_at','lifetime_seconds','shortened_at','policy_revision','state','expires_at','pauses'}
            if type(value) is not dict or value.keys()!=required or value['state'] not in ('running','paused'):raise ServiceUnavailable()
            for key in ('clock_id','subject_id'):canonical_uuid(value[key])
            fact={k:v for k,v in value.items() if k!='state'}|{'policy_ref':POLICY_REF,'safety_revision':payload['safety_revision']}
            # Paused baselines preserve the original anchor and open intervals;
            # they never present an invented effective deadline as a due fact.
            if value['state']=='running':_clock_basis(fact)
            else:
                if value['expires_at'] is not None:raise ServiceUnavailable()
                if not any(p.get('resumed_at') is None for p in value['pauses']):raise ServiceUnavailable()
                closed=[p for p in value['pauses'] if p.get('resumed_at') is not None]
                due=effective_deadline(_parse_iso(value['anchor_at']),value['lifetime_seconds'],
                    [(_parse_iso(p['paused_at']),_parse_iso(p['resumed_at'])) for p in closed],
                    shortened_at=None if value['shortened_at'] is None else _parse_iso(value['shortened_at']))
                _clock_basis(fact|{'pauses':closed,'expires_at':due.isoformat()})
                for pause in value['pauses']:
                    if pause.keys()!={'pause_id','cause','paused_at','resumed_at'} or pause['cause'] not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
                    canonical_uuid(pause['pause_id']);_timestamp(pause['paused_at'])
                    if pause['resumed_at'] is not None:_timestamp(pause['resumed_at'])
            clocks.append(value['clock_id'])
        if clocks!=sorted(set(clocks)):raise ServiceUnavailable()
        for safety in payload['active_safety']:
            if safety.keys()!={'tenant','epoch','safety_id','clock_id','cause','observed_at'} or safety['tenant']!=payload['tenant']:raise ServiceUnavailable()
            for key in ('epoch','safety_id'):canonical_uuid(safety[key])
            if safety['clock_id'] is not None:canonical_uuid(safety['clock_id'])
            if safety['cause'] not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
            _timestamp(safety['observed_at'])

    def lookup_baseline(self,tenant,session_id,version=None,*,remaining_ms):
        canonical_uuid(tenant);canonical_uuid(session_id)
        with self._transaction(remaining_ms):
            if version is None:
                row=self._db.execute('SELECT version,sequence,baseline_id,payload,digest,established FROM retained_target_baselines WHERE tenant=? AND session_id=? ORDER BY version DESC LIMIT 1',(tenant,session_id)).fetchone()
            else:row=self._db.execute('SELECT version,sequence,baseline_id,payload,digest,established FROM retained_target_baselines WHERE tenant=? AND session_id=? AND version=?',(tenant,session_id,version)).fetchone()
            return None if row is None else {'version':row[0],'receipt':DurableReceipt(self.store_id,row[1],row[4],row[2]),'payload':json.loads(row[3]),'established':bool(row[5])}

    def complete_restore(self,tenant,local_receipt,*,remaining_ms):
        """Acknowledge the trusted local adapter's actual committed ready row.

        Fixture-only callers without its ready_at attestation must still match
        current safety. A real adapter supplies the persisted ready_at/revision,
        permitting later separately fenced safety opens without rewriting history.
        """
        canonical_uuid(tenant)
        with self._transaction(remaining_ms):
            row=self._ready_match(tenant,local_receipt);payload=json.loads(row[1])
            existing=self._db.execute('SELECT payload FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,local_receipt['session_id'])).fetchone()
            if existing:
                if json.loads(existing[0])!=local_receipt:raise ServiceUnavailable()
                return
            scan=self._scan(tenant)
            if 'ready_at' in local_receipt:
                _timestamp(local_receipt['ready_at'])
                if local_receipt.get('safety_revision')!=payload['safety_revision'] or datetime.fromisoformat(local_receipt['ready_at'])<datetime.fromisoformat(payload['closure_at']):raise ServiceUnavailable()
            elif scan['safety_checkpoint']!=payload['safety_checkpoint']:raise ServiceUnavailable()
            session=self._db.execute('SELECT payload FROM retained_restore_sessions WHERE tenant=? AND session_id=?',(tenant,local_receipt['session_id'])).fetchone()
            if not session:raise ServiceUnavailable()
            source=json.loads(session[0]);active={v['safety_id']:v for v in scan['active_safety']}
            if local_receipt['session_id'] not in active:raise ServiceUnavailable()
            own=active[local_receipt['session_id']]
            closed=own|{'observed_at':payload['closure_at']}
            self._append(tenant,own['epoch'],'safety_close',str(uuid.uuid4()),closed)
            self._db.execute('UPDATE retained_target_baselines SET established=1 WHERE tenant=? AND session_id=? AND version=?',(tenant,local_receipt['session_id'],local_receipt['version']))
            self._db.execute('INSERT INTO retained_baselines VALUES(?,?,?,?,?,?,1)',(tenant,payload['target_epoch'],row[0],row[0],local_receipt['baseline_id'],row[1]))
            encoded=_canonical(local_receipt)
            self._db.execute("UPDATE retained_restore_sessions SET state='ready' WHERE tenant=? AND session_id=?",(tenant,local_receipt['session_id']))
            self._db.execute('INSERT INTO retained_ready_receipts VALUES(?,?,?,?)',(tenant,local_receipt['session_id'],local_receipt['version'],encoded))
            self._append(tenant,payload['target_epoch'],'target_ready',str(uuid.uuid4()),local_receipt)
    def lookup_target(self,operation,*,remaining_ms):
        self._validate_deletion(operation)
        target=_canonical({key:operation[key] for key in ('tenant','epoch','kind','subject_id','clocks','policy_ref')})
        with self._transaction(remaining_ms):
            row=self._db.execute('SELECT operation_id FROM intentions WHERE target=?',(target,)).fetchone()
            return row[0] if row else None

    def require_current_coverage(self,tenant,epoch,*,remaining_ms,source_ready_receipt=None):
        """Current supported-epoch protection check for normal fictional purge.

        A safety record is protective until its retained close. This does not
        admit restore, establish a target baseline or synthesize lineage.
        """
        import uuid
        deadline=time.monotonic()+remaining_ms/1000
        def left():
            value=int((deadline-time.monotonic())*1000)
            if value<=0:raise ServiceUnavailable()
            return value
        with self._transaction(left()):
            row=self._db.execute('SELECT sequence FROM retained_floor WHERE tenant=?',(tenant,)).fetchone()
            if row is None:raise ServiceUnavailable()
            baseline=self._db.execute('SELECT checkpoint FROM retained_baselines WHERE tenant=? AND epoch=? AND established=1',(tenant,epoch)).fetchone()
            if baseline is None:raise ServiceUnavailable()
            supported=max(row[0],baseline[0])
        upper=self.checkpoint(tenant,remaining_ms=left())
        manifest=self.freeze_coverage(tenant=tenant,source_epoch=epoch,
            source_checkpoint=supported,target_session=str(uuid.uuid4()),
            upper_checkpoint=upper,remaining_ms=left(),source_ready_receipt=source_ready_receipt)
        return manifest

    def advance_floor(self,*,tenant,epoch,new_floor,eligible_operations,remaining_ms,eligible_sessions=(),eligible_safety=()):
        """Independent support moves FIRST; no recursive successor accounting.

        All complete prefix operations and restore sessions must be explicitly
        age/hold-qualified by the fenced local adapter. Active or unestablished
        safety/session evidence cannot be dropped by a smaller prefix choice.
        """
        canonical_uuid(tenant);canonical_uuid(epoch)
        if type(new_floor) is not int or new_floor<0 or type(eligible_operations) is not list:raise ServiceUnavailable()
        eligible={canonical_uuid(v) for v in eligible_operations};sessions={canonical_uuid(v) for v in eligible_sessions};safety={canonical_uuid(v) for v in eligible_safety}
        with self._transaction(remaining_ms):
            scan=self._scan(tenant)
            if any(r['kind'] in ('admission_intention','profile_prepare','profile_ready') for r in scan['records']):raise ServiceUnavailable()
            if not scan['floor']<=new_floor<=scan['upper']:raise ServiceUnavailable()
            if new_floor!=scan['floor'] and self._db.execute('SELECT 1 FROM retained_checkpoints WHERE tenant=? AND sequence=?',(tenant,new_floor)).fetchone() is None:raise ServiceUnavailable()
            latest=max(scan['baselines'],key=lambda r:r[2])
            if latest[0]!=epoch or scan['active_safety']:raise ServiceUnavailable()
            active={};covered=set();operation_sequences={};session_sequences={};safety_sequences={}
            for row in scan['records']:
                sequence=row['sequence'];kind=row['kind'];value=row['record']
                if kind=='safety_open':active[value['safety_id']]=value
                elif kind=='safety_close':active.pop(value['safety_id'],None)
                if kind in ('safety_open','safety_close'):safety_sequences.setdefault(value['safety_id'],[]).append(sequence)
                if sequence==new_floor and active:raise ServiceUnavailable()
                if kind in ('intention','completion'):
                    operation_sequences.setdefault(value['operation_id'],[]).append(sequence)
                    if sequence<=new_floor:covered.add(value['operation_id'])
                if kind in ('restore_session','restore_barrier','target_baseline','target_ready'):
                    identity=value['session_id'];session_sequences.setdefault(identity,[]).append(sequence)
            covered_sessions={identity for identity,points in session_sequences.items() if min(points)<=new_floor}
            # A floor may already have committed under the previous fixture
            # shape while local cleanup has not. Explicitly age-qualified ready
            # sessions below that floor still need all-home compaction on retry.
            for identity in sessions:
                prior=self._db.execute("SELECT sequence FROM retained_restore_sessions WHERE tenant=? AND session_id=? AND state='ready'",(tenant,identity)).fetchone()
                tail=self._db.execute('SELECT max(sequence) FROM retained_target_baselines WHERE tenant=? AND session_id=?',(tenant,identity)).fetchone()[0]
                if prior and prior[0]<=new_floor and tail is not None and tail<=new_floor:covered_sessions.add(identity)
            covered_safety={identity for identity,points in safety_sequences.items() if min(points)<=new_floor}
            if not covered<=eligible or not covered_sessions<=sessions or not covered_safety<=safety|sessions:raise ServiceUnavailable()
            if any(max(safety_sequences[v])>new_floor for v in covered_safety):raise ServiceUnavailable()
            if any(max(operation_sequences[v])>new_floor for v in covered) or any(max(session_sequences[v])>new_floor for v in covered_sessions if v in session_sequences):raise ServiceUnavailable()
            for identity in covered_sessions:
                if self._db.execute('SELECT 1 FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(tenant,identity)).fetchone() is None:raise ServiceUnavailable()
            resolved=set()
            for payload, in self._db.execute('SELECT payload FROM retained_target_baselines WHERE tenant=? AND established=1',(tenant,)):
                resolved.update(v['operation_id'] for v in json.loads(payload).get('operations',[]) if v['outcome'] in ('reconstructed_deleted','already_absent'))
            for operation in covered:
                state=self._db.execute('SELECT completion FROM intentions WHERE tenant=? AND operation_id=?',(tenant,operation)).fetchone()
                if state!=('completed',) and operation not in resolved:raise ServiceUnavailable()
            manifest={'store_id':self.store_id,'epoch':epoch,'floor':new_floor,'baseline_id':latest[3],'active_safety':[]}
            self._db.execute('UPDATE retained_floor SET sequence=?,manifest=? WHERE tenant=?',(new_floor,_canonical(manifest),tenant))
            self._db.execute('DELETE FROM retained_records WHERE tenant=? AND sequence<=?',(tenant,new_floor))
            self._db.execute('DELETE FROM retained_checkpoints WHERE tenant=? AND sequence<?',(tenant,new_floor))
            for operation in covered:self._db.execute('DELETE FROM intentions WHERE tenant=? AND operation_id=?',(tenant,operation))
            # Keep one minimal anchor at/below the supported floor, plus
            # successors above it whose accounting has not yet earned erasure.
            # Removing the anchor early would strand those later valid backups.
            candidates=[r for r in scan['baselines'] if r[2]<=new_floor]
            anchor=max(candidates,key=lambda r:r[2]) if candidates else None
            if anchor is not None:
                body=json.loads(anchor[4]);identity=body.get('session_id')
                if identity is not None and body.get('format')!='triage-command-source/v1':
                    if identity not in covered_sessions:raise ServiceUnavailable()
                    self._compact_supported_source(tenant,anchor,new_floor)
            for identity in covered_sessions:
                self._db.execute('DELETE FROM retained_restore_barriers WHERE tenant=? AND session_id=?',(tenant,identity))
                self._db.execute('DELETE FROM retained_restore_sessions WHERE tenant=? AND session_id=?',(tenant,identity))
            if anchor is not None:
                self._db.execute('DELETE FROM retained_baselines WHERE tenant=? AND sequence<=? AND baseline_id<>?',(tenant,new_floor,anchor[3]))
            # Covered old versions and previous compact anchors cannot become
            # a new permanent history. The retained baseline set is exactly the
            # support anchor plus not-yet-erased successors; receipts follow it.
            self._db.execute('DELETE FROM retained_target_baselines WHERE tenant=? AND sequence<=? AND baseline_id NOT IN (SELECT baseline_id FROM retained_baselines WHERE tenant=?)',(tenant,new_floor,tenant))
            self._db.execute('DELETE FROM retained_ready_receipts WHERE tenant=? AND session_id NOT IN (SELECT session_id FROM retained_target_baselines WHERE tenant=?)',(tenant,tenant))
            return manifest

    def register_restore_barrier(self,record,*,remaining_ms):
        required={'tenant','session_id','clock_id','pause_id','entered_at'}
        if type(record) is not dict or record.keys()!=required:raise ServiceUnavailable()
        for key in ('tenant','session_id','clock_id','pause_id'):canonical_uuid(record[key])
        _timestamp(record['entered_at'])
        with self._transaction(remaining_ms):
            session=self._db.execute("SELECT payload FROM retained_restore_sessions WHERE tenant=? AND session_id=? AND state='pending'",(record['tenant'],record['session_id'])).fetchone()
            if not session:raise ServiceUnavailable()
            source=json.loads(session[0])
            if any(v['clock_id']==record['clock_id'] for v in source['barriers']):raise ServiceUnavailable()
            if _parse_iso(record['entered_at'])<_parse_iso(source['entry_at']):raise ServiceUnavailable()
            existing=self._db.execute('SELECT pause_id,entered_at,sequence FROM retained_restore_barriers WHERE tenant=? AND session_id=? AND clock_id=?',(record['tenant'],record['session_id'],record['clock_id'])).fetchone()
            if existing:
                if existing[:2]!=(record['pause_id'],record['entered_at']):raise ServiceUnavailable()
                return
            sequence=self._append(record['tenant'],source['target_epoch'],'restore_barrier',record['pause_id'],record)
            self._db.execute('INSERT INTO retained_restore_barriers VALUES(?,?,?,?,?,?)',(record['tenant'],record['session_id'],record['clock_id'],record['pause_id'],record['entered_at'],sequence))

    def restore_barriers(self,tenant,session_id,*,remaining_ms):
        canonical_uuid(tenant);canonical_uuid(session_id)
        with self._transaction(remaining_ms):
            return [{'clock_id':clock,'pause_id':pause,'entered_at':entered} for clock,pause,entered in self._db.execute('SELECT clock_id,pause_id,entered_at FROM retained_restore_barriers WHERE tenant=? AND session_id=? ORDER BY clock_id',(tenant,session_id))]

    def pending_admissions(self,tenant,*,remaining_ms):
        canonical_uuid(tenant)
        with self._transaction(remaining_ms):
            self._scan(tenant)
            return [json.loads(row[0]) for row in self._db.execute("SELECT payload FROM retained_restore_sessions WHERE tenant=? AND state='pending' ORDER BY sequence",(tenant,))]

    def pending_restore_session(self,tenant,source_epoch,source_checkpoint,*,remaining_ms):
        canonical_uuid(tenant);canonical_uuid(source_epoch)
        with self._transaction(remaining_ms):
            rows=self._db.execute("SELECT payload FROM retained_restore_sessions WHERE tenant=? AND source_epoch=? AND source_checkpoint=? AND state='pending'",(tenant,source_epoch,source_checkpoint)).fetchall()
            if len(rows)>1:raise ServiceUnavailable()
            return json.loads(rows[0][0]) if rows else None

    def register_restore_session(self,record,*,remaining_ms):
        import uuid
        required={'tenant','session_id','source_epoch','target_epoch','source_checkpoint',
                  'upper_checkpoint','entry_at','safety_revision','barriers','accounting_clock_id'}
        if type(record) is not dict or record.keys()!=required:raise ServiceUnavailable()
        for key in ('tenant','session_id','source_epoch','target_epoch','accounting_clock_id'):canonical_uuid(record[key])
        if record['source_epoch']==record['target_epoch']:raise ServiceUnavailable()
        for key in ('source_checkpoint','upper_checkpoint','safety_revision'):
            if type(record[key]) is not int or record[key]<0:raise ServiceUnavailable()
        if record['source_checkpoint']>record['upper_checkpoint'] or record['safety_revision']<1:raise ServiceUnavailable()
        _timestamp(record['entry_at'])
        if type(record['barriers']) is not list:raise ServiceUnavailable()
        clocks=[];pauses=[]
        for barrier in record['barriers']:
            if type(barrier) is not dict or barrier.keys()!={'clock_id','pause_id'}:raise ServiceUnavailable()
            clocks.append(canonical_uuid(barrier['clock_id']));pauses.append(canonical_uuid(barrier['pause_id']))
        if clocks!=sorted(set(clocks)) or len(pauses)!=len(set(pauses)):raise ServiceUnavailable()
        encoded=_canonical(record)
        with self._transaction(remaining_ms):
            row=self._db.execute('SELECT payload,sequence FROM retained_restore_sessions WHERE tenant=? AND session_id=?',(record['tenant'],record['session_id'])).fetchone()
            if row is None:row=self._db.execute("SELECT payload,sequence FROM retained_restore_sessions WHERE tenant=? AND source_epoch=? AND source_checkpoint=? AND state='pending'",(record['tenant'],record['source_epoch'],record['source_checkpoint'])).fetchone()
            if row:
                if row[0]!=encoded:raise ServiceUnavailable()
                return DurableReceipt(self.store_id,row[1],hashlib.sha256(encoded.encode()).hexdigest(),record['session_id'])
            if self._db.execute('SELECT 1 FROM retained_ready_receipts WHERE tenant=? AND session_id=?',(record['tenant'],record['session_id'])).fetchone():raise ServiceUnavailable()
            sequence=self._append(record['tenant'],record['source_epoch'],'restore_session',record['session_id'],record)
            self._db.execute('INSERT INTO retained_restore_sessions(tenant,source_epoch,source_checkpoint,session_id,payload,sequence) VALUES(?,?,?,?,?,?)',(record['tenant'],record['source_epoch'],record['source_checkpoint'],record['session_id'],encoded,sequence))
            # An external admission whose local transaction aborts is protective.
            self._append(record['tenant'],record['source_epoch'],'safety_open',str(uuid.uuid4()),
                {'tenant':record['tenant'],'epoch':record['source_epoch'],
                 'safety_id':record['session_id'],'clock_id':None,'cause':'restore',
                 'observed_at':record['entry_at']})
            return DurableReceipt(self.store_id,sequence,hashlib.sha256(encoded.encode()).hexdigest(),record['session_id'])
