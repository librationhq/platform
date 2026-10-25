"""Closed R profile/generation storage boundary. STATIC candidate, ALL UNRUN.

Uses the selected independent retained fixture's actual transaction, sequence,
coverage, inode and failure accounting. K/P arguments are validated observed
DATA, never proof capabilities. A future trusted resolver must acquire them
under the actual P fence. This owner NEVER releases traffic or compacts history.
Borrowed resources remain borrowed; ordinary open never creates an extension.
"""
from __future__ import annotations
import json
import re
import time
import uuid
from contextlib import contextmanager
from functools import wraps
from packages.spine.triage import commands as tc
from packages.spine.triage.command_retained_fixture import (
    FictionalRetainedAccounting, _timestamp,
)
from packages.spine.triage.command_admission_journal import (
    CanonicalIntention, canonical_bytes, canonical_digest,
    validate_pending_observation, validate_current_applied_observation,
    validate_applied_record, validate_fenced_readback, _JointTransitionOwner,
)

_TABLE = 'retained_admission_heads_v1'
_SQL = '''CREATE TABLE retained_admission_heads_v1(
 tenant TEXT PRIMARY KEY, installation_digest TEXT NOT NULL UNIQUE,
 sequence INTEGER NOT NULL CHECK(sequence>0), payload TEXT NOT NULL,
 digest TEXT NOT NULL)'''
_RECORD = 'holds-admission-retained-record/v1'
_HEAD = 'holds-admission-retained-head/v1'
_PREPARE = 'holds-admission-retained-prepare/v1'
_READY = 'holds-admission-retained-ready/v1'


def _refuse(): raise tc.ServiceUnavailable()

def _closed(value, fields):
    if type(value) is not dict or set(value) != fields: _refuse()

def _positive(value, minimum=1):
    if type(value) is not int or value < minimum: _refuse()
    return value

def _hash(value):
    if type(value) is not str or re.fullmatch('[0-9a-f]{64}', value) is None: _refuse()
    return value

def _copy(value): return json.loads(canonical_bytes(value))

def _same(left, right):
    # JSON exactness, not Python True==1 or 1.0==1. The shared serializer owns
    # the format; this storage boundary only closes comparison failures.
    try: return canonical_bytes(left) == canonical_bytes(right)
    except (TypeError,ValueError,OverflowError): _refuse()

def _budget(remaining_ms):
    _positive(remaining_ms)
    deadline = time.monotonic() + remaining_ms / 1000
    def left():
        result = int((deadline - time.monotonic()) * 1000)
        if result <= 0: _refuse()
        return result
    return left


def _schema(db):
    found = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (_TABLE,)).fetchall()
    if found != [(_SQL,)]: _refuse()
    # No shadow relation, trigger or explicit index may alter this closed head.
    for catalog in ('sqlite_master', 'sqlite_temp_master'):
        if db.execute("SELECT 1 FROM " + catalog + " WHERE (name=? AND type<>'table') OR (type='trigger' AND tbl_name=?)", (_TABLE, _TABLE)).fetchone(): _refuse()
    if db.execute('SELECT 1 FROM sqlite_temp_master WHERE name=?', (_TABLE,)).fetchone(): _refuse()
    indexes = db.execute('PRAGMA index_list('+_TABLE+')').fetchall()
    if len(indexes) != 2 or any(row[2] != 1 or row[3] not in ('pk', 'u') or row[4] != 0 for row in indexes): _refuse()
    columns = []
    for row in indexes:
        details = db.execute('PRAGMA index_xinfo('+row[1]+')').fetchall()
        keys = [item for item in details if item[5] == 1]
        if len(keys) != 1 or keys[0][3] != 0 or keys[0][4] != 'BINARY': _refuse()
        columns.append(keys[0][2])
    if sorted(columns) != ['installation_digest', 'tenant']: _refuse()


def _prepare_data(i, checkpoint, safety_revision, sequence):
    _positive(checkpoint, 0); _positive(safety_revision, 0); _positive(sequence)
    if (checkpoint < i['lineage']['retained_checkpoint'] or sequence != checkpoint + 1
            or safety_revision < i['lineage']['safety_revision']): _refuse()
    value = {'format':_PREPARE, 'store_id':i['retained_store_id'],
        'intention_digest':canonical_digest(i),
        'source_ready_digest':i['lineage']['source_ready_digest'],
        'checkpoint':checkpoint, 'safety_revision':safety_revision, 'sequence':sequence,
        'old_profile_digest':i['old_profile_digest'], 'new_profile_digest':i['new_profile_digest'],
        'old_inventory_digest':canonical_digest(i['old_inventory']),
        'new_inventory_digest':canonical_digest(i['new_inventory']),
        'old_profile_generation':i['old_profile']['generation'],
        'new_profile_generation':i['new_profile']['generation'],
        'old_issuance_generation':i['old_generation']['generation_id'] if i['old_generation'] else None,
        'new_issuance_generation':i['target_generation_plan']['generation_id']}
    return value | {'record_digest':canonical_digest(value)}


def _source_receipt(value, i):
    if type(value) is not dict: _refuse()
    initial = {'tenant','epoch','checkpoint','active_safety_state','parent_epoch'}
    if set(value) == initial:
        if (value['tenant'] != i['tenant_id'] or value['epoch'] != i['lineage']['restore_epoch']
                or type(value['checkpoint']) is not int or value['checkpoint'] != 0
                or type(value['active_safety_state']) is not list or value['active_safety_state'] != []
                or value['parent_epoch'] is not None): _refuse()
    else:
        required = {'session_id','version','baseline_id','record_sha256'}
        if not required <= set(value) or set(value) - required - {'ready_at','safety_revision'}: _refuse()
        for field in ('session_id','baseline_id'):
            try: valid = type(value[field]) is str and tc.canonical_uuid(value[field]) == value[field]
            except (ValueError,TypeError,tc.InvalidInput): valid = False
            if not valid: _refuse()
        _positive(value['version']); _hash(value['record_sha256'])
        if 'ready_at' in value: _timestamp(value['ready_at'])
        if 'safety_revision' in value: _positive(value['safety_revision'])
    if canonical_digest(value) != i['lineage']['source_ready_digest']: _refuse()


def _coverage_summary(coverage):
    # The control record binds the observed existing retained prefix without
    # copying command/safety bodies into a second permanent control history.
    # In particular, summaries do not recursively embed older profile records.
    refs = [{k:row[k] for k in ('sequence','epoch','kind','record_id')} |
        {'record_digest':canonical_digest(row['record'])} for row in coverage['records']]
    return {'format':'holds-admission-retained-coverage/v1',
        **{k:coverage[k] for k in ('store_id','tenant','source_epoch','source_checkpoint',
            'target_session','upper_checkpoint','floor','lineage','supported_epochs')},
        'baseline_digest':canonical_digest(coverage['baseline']),
        'records_digest':canonical_digest(refs),'record_count':len(refs),
        'active_safety_digest':canonical_digest(coverage['active_safety'])}


def _source_ready(coverage, receipt):
    baseline = coverage['baseline']
    if baseline.get('parent_epoch') is None and 'session_id' not in baseline:
        _closed(baseline, {'tenant','epoch','checkpoint','active_safety_state','parent_epoch'})
        if not _same(receipt,baseline): _refuse()
    # Successor/compact source receipt equality and establishment were already
    # checked against actual retained tables by the original _coverage method.


def _prepare_envelope(value, tenant, sequence, epoch, identity):
    _closed(value, {'format','intention','prepare','coverage','source_ready_receipt','fenced_readback'})
    if value['format'] != _RECORD: _refuse()
    intention = CanonicalIntention.from_mapping(value['intention']); i = intention.value()
    prepare = value['prepare']
    if type(prepare) is not dict: _refuse()
    expected = _prepare_data(i, prepare.get('checkpoint'), prepare.get('safety_revision'), sequence)
    if (not _same(prepare,expected) or i['tenant_id'] != tenant or i['transition_id'] != identity
            or i['lineage']['restore_epoch'] != epoch): _refuse()
    validate_fenced_readback(value['fenced_readback'], intention=intention)
    _source_receipt(value['source_ready_receipt'],i)
    return intention


def _ready_data(i, prepare, applied, sequence, identity):
    _positive(sequence)
    if sequence <= prepare['sequence']: _refuse()
    if tc.canonical_uuid(identity) != identity: _refuse()
    value = {'format':_READY, 'store_id':i['retained_store_id'],
        'intention_digest':canonical_digest(i), 'sequence':sequence, 'record_id':identity,
        'prepare_sequence':prepare['sequence'], 'prepare_record_digest':prepare['record_digest'],
        'new_profile_digest':i['new_profile_digest'], 'new_profile_generation':i['new_profile']['generation'],
        'new_inventory_digest':canonical_digest(i['new_inventory']),
        'new_issuance_generation':i['target_generation_plan']['generation_id'],
        'anchor_basis_digest':canonical_digest(i['new_anchor_basis']),
        'key_applied_digest':canonical_digest(applied),
        'key_head_digest':canonical_digest(applied['head']),
        'p_applied_digest':canonical_digest(applied['p_applied_row'])}
    return value | {'record_digest':canonical_digest(value)}


def _readback(value, intention, prepare, applied):
    _closed(value, {'format','applied_row','read_transaction','retained_prepare'})
    if value['format'] != 'holds-admission-p-applied-readback/v1': _refuse()
    _positive(value['read_transaction'])
    if (not _same(value['applied_row'],applied['p_applied_row']) or not _same(value['retained_prepare'],prepare)
            or value['read_transaction'] == applied['p_applied_row']['write_transaction']): _refuse()
    validate_applied_record(applied, intention=intention)


def _successor(i, current, safety_revision):
    if current['ready'] is None: _refuse()
    previous = current['intention']
    if (i['installation_id'] != previous['installation_id']
            or i['installation_identity_digest'] != previous['installation_identity_digest']
            or not _same(i['old_generation'],previous['target_generation_plan'])
            or not _same(i['old_profile'],previous['new_profile']) or not _same(i['old_inventory'],previous['new_inventory'])
            or not _same(i['old_anchor_basis'],previous['new_anchor_basis'])
            or i['old_head_digest'] != current['ready']['key_head_digest']
            or i['lineage']['predecessor_transition_digest'] != canonical_digest(previous)
            or i['lineage']['retained_checkpoint'] < current['ready']['sequence']
            or safety_revision < current['prepare']['safety_revision']): _refuse()


# Closed owned-only deletion codec. The legacy four-class validator is unchanged.
_ADMISSION_CLASSES={'reservation-control':'holds_reservation_control_private',
    'admission-accounting':'holds_admission_accounting_private'}

def _admission_clock_basis(value):
    from packages.spine.triage.command_retained_fixture import _clock_basis
    if type(value) is not dict:_refuse()
    kind=value.get('data_class')
    mapped={'holds_reservation_control_private':'triage_command_recovery_private',
        'holds_admission_accounting_private':'triage_command_purge_private'}
    if kind not in mapped:
        _clock_basis(value);return
    if value.get('shortened_at') is not None or value.get('policy_revision')!=1:_refuse()
    # Reuse identical UUID/UTC/lifetime/pause/effective-deadline validation,
    # solely with the existing class whose immutable lifetime is the same.
    _clock_basis(dict(value,data_class=mapped[kind]))
    ids=[p['pause_id'] for p in value['pauses']]
    if ids!=sorted(set(ids)):_refuse()


def validate_admission_intention(record):
    required={'format','tenant','epoch','operation_id','kind','subject_id','clocks',
        'observed_at','policy_ref','installation_identity_digest','profile_anchor_digest','current_head_digest'}
    _closed(record,required)
    if record['format']!='holds-admission-deletion/v1' or record['kind'] not in _ADMISSION_CLASSES or record['policy_ref']!=tc.POLICY_REF:_refuse()
    for field in ('tenant','epoch','operation_id','subject_id'):tc.canonical_uuid(record[field])
    for field in ('installation_identity_digest','profile_anchor_digest','current_head_digest'):_hash(record[field])
    _timestamp(record['observed_at'])
    clocks=record['clocks']
    # Each registered class currently has exactly one physical home clock.
    if type(clocks) is not list or len(clocks)!=1:_refuse()
    for clock in clocks:
        _admission_clock_basis(clock)
        if clock['subject_id']!=record['subject_id'] or clock['data_class']!=_ADMISSION_CLASSES[record['kind']]:_refuse()
    return canonical_bytes(record).decode('utf-8')


class _ProfileStore(FictionalRetainedAccounting):
    """Private scanner, not an admitted ordinary retained service."""
    def _validate_deletion(self,record):
        if type(record) is dict and 'format' in record:
            return validate_admission_intention(record)
        return super()._validate_deletion(record)
    def _deletion_kind(self,record):
        self._validate_deletion(record)
        return 'admission_intention' if 'format' in record else 'intention'
    def pending_admission_deletions(self,tenant,*,remaining_ms,limit=100,include_completed=False,subject_id=None,kind=None):
        tc.canonical_uuid(tenant)
        if type(limit) is not int or not 1<=limit<=tc.SETTINGS['TC-PURGE'][1] or type(include_completed) is not bool:_refuse()
        if subject_id is not None:tc.canonical_uuid(subject_id)
        if kind is not None and (type(kind) is not str or kind not in _ADMISSION_CLASSES):_refuse()
        with self._transaction(remaining_ms):
            scan=self._scan(tenant);result=[]
            for row in scan['records']:
                if row['kind']!='admission_intention':continue
                if subject_id is not None and row['record']['subject_id']!=subject_id:continue
                if kind is not None and row['record']['kind']!=kind:continue
                state=self._db.execute('SELECT payload,digest,completion FROM intentions WHERE tenant=? AND operation_id=?',
                    (tenant,row['record']['operation_id'])).fetchone()
                if state is None or state[0]!=validate_admission_intention(row['record']) or state[1]!=canonical_digest(row['record']):_refuse()
                if state[2] is None or include_completed:result.append(row['record'])
                if len(result)>=limit:break
            return result

    def admission_deletion_page(self,tenant,*,remaining_ms,after_sequence=0,limit=100):
        # Cursor DATA selects a finite page of actual PENDING records. It never
        # proves deletion or completion; the owned view rejoins every source.
        tc.canonical_uuid(tenant)
        if type(after_sequence) is not int or after_sequence<0 or type(limit) is not int or not 1<=limit<=tc.SETTINGS['TC-PURGE'][1]:_refuse()
        with self._transaction(remaining_ms):
            scan=self._scan(tenant)
            if after_sequence>scan['upper']:_refuse()
            rows=self._db.execute("SELECT r.sequence,r.payload,r.digest,r.epoch,i.payload,i.digest,i.sequence,i.epoch FROM retained_records r LEFT JOIN intentions i ON i.tenant=r.tenant AND i.operation_id=r.record_id WHERE r.tenant=? AND r.kind='admission_intention' AND r.sequence>? AND i.completion IS NULL ORDER BY r.sequence LIMIT ?",(tenant,after_sequence,limit+1)).fetchall()
            result=[]
            for sequence,payload,digest,epoch,stored,stored_digest,stored_sequence,stored_epoch in rows[:limit]:
                record=json.loads(payload)
                if (payload!=stored or digest!=stored_digest or sequence!=stored_sequence or epoch!=stored_epoch
                        or validate_admission_intention(record)!=payload
                        or canonical_digest(record)!=digest or record['tenant']!=tenant
                        or not any(r['sequence']==sequence and r['kind']=='admission_intention'
                            and _same(r['record'],record) for r in scan['records'])):_refuse()
                result.append({'sequence':sequence,'record':record})
            return {'records':result,'next_sequence':result[-1]['sequence'] if result else after_sequence,
                'done':len(rows)<=limit}

    def admission_deletion_for_clock(self,tenant,clock_id,*,remaining_ms):
        tc.canonical_uuid(tenant);tc.canonical_uuid(clock_id)
        with self._transaction(remaining_ms):
            scan=self._scan(tenant);found=None
            for row in scan['records']:
                if row['kind']!='admission_intention' or not any(f['clock_id']==clock_id for f in row['record']['clocks']):continue
                if found is not None:_refuse()
                record=row['record']
                state=self._db.execute('SELECT payload,digest,sequence,epoch,completion FROM intentions WHERE tenant=? AND operation_id=?',(tenant,record['operation_id'])).fetchone()
                if (state is None or state[0]!=validate_admission_intention(record) or state[1]!=canonical_digest(record)
                        or state[2]!=row['sequence'] or state[3]!=row['epoch']):_refuse()
                found={'record':record,'completion':state[4]}
            return found

    def _extension_tables(self): return {_TABLE}
    def _check_profile_extension(self):
        if self._db.execute('SELECT singleton,store_id FROM identity').fetchall()!=[(1,self.store_id)]: _refuse()
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables not in (self._base_tables(),self._base_tables()|{_TABLE}): _refuse()
        if self._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (_TABLE,)).fetchone(): _schema(self._db)
    def _profile_record(self, tenant, sequence, epoch, kind, identity, value):
        if kind == 'profile_prepare':
            _prepare_envelope(value, tenant, sequence, epoch, identity)
        elif kind == 'profile_ready':
            _closed(value, {'format','intention_digest','ready','key_applied','committed_readback'})
            if value['format'] != _RECORD: _refuse()
            _hash(value['intention_digest'])
            if type(value['ready']) is not dict or value['ready'].get('sequence') != sequence or value['ready'].get('record_id') != identity: _refuse()
        else: _refuse()


class _JointProfileStore(_ProfileStore):
    """One open-only acquisition with two closed actual catalog alternatives."""
    def _extension_tables(self):
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        base=self._base_tables()
        if tables==base: return set()
        if tables==base|{_TABLE}:
            _schema(self._db)
            return {_TABLE}
        _refuse()
    @contextmanager
    def _transaction(self,remaining_ms):
        joint=getattr(self,'_joint',None)
        if joint is None:  # Only the inherited unreturned acquisition.
            with super()._transaction(remaining_ms): yield
        else:
            with joint.operation():
                with super()._transaction(remaining_ms): yield


def _retained_operation(method):
    @wraps(method)
    def owned(self, *args, **kwargs):
        with self._operation():
            return method(self, *args, **kwargs)
    return owned


class RetainedAdmissionJournal:
    """W3/W6 storage DATA only. No actual P/K acquisition or traffic authority."""
    def __init__(self, store, *, owned):
        self._store = store
        self._owned = owned
        self._closed = False
        self._parent = None

    @classmethod
    def borrow(cls, owner):
        # No mutation of the borrowed owner's class/ownership or close behavior.
        if type(owner) is not FictionalRetainedAccounting or owner._db is None: _refuse()
        store = _ProfileStore.__new__(_ProfileStore)
        for name in ('store_id','_db','_lock','_bound_path','_bound_identity'):
            if hasattr(owner,name): setattr(store,name,getattr(owner,name))
        if not hasattr(store,'_bound_path'): _refuse()
        return cls(store, owned=False)

    @classmethod
    def _borrow_joint(cls, owner):
        if type(owner) is not _JointTransitionOwner: _refuse()
        parent=getattr(owner,'_joint',None);store=owner.retained
        if parent is None or type(store) is not _JointProfileStore or getattr(store,'_joint',None) is not parent: _refuse()
        parent._require_live()
        obj=cls(store,owned=False);obj._parent=parent
        return obj

    @contextmanager
    def _operation(self):
        if self._closed: _refuse()
        if self._parent is None:
            yield
        else:
            with self._parent.operation():
                if self._closed: _refuse()
                yield

    @classmethod
    def open_existing(cls, path, *, store_id, remaining_ms):
        # Inherited acquisition is mode=rw, FULL-sync, bound inode, and uses the
        # original cleanup certificate. Missing head/identity/schema refuses.
        store = _ProfileStore.open_existing(path, store_id=store_id, remaining_ms=remaining_ms)
        return cls(store, owned=True)

    def close(self):
        if not self._closed and self._owned: self._store.close()
        self._closed = True

    def _live(self):
        if self._closed or self._store._db is None: _refuse()
        if self._parent is not None: self._parent._require_live()
        return self._store

    def _state(self, tenant):
        store = self._live()
        scan = store._scan(tenant)
        exists = store._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (_TABLE,)).fetchone()
        if exists: _schema(store._db)
        rows = [r for r in scan['records'] if r['kind'] in ('profile_prepare','profile_ready')]
        current = None; used = set()
        for row in rows:
            body = row['record']
            if row['kind'] == 'profile_prepare':
                intention = _prepare_envelope(body, tenant, row['sequence'], row['epoch'], row['record_id'])
                i = intention.value()
                if i['retained_store_id'] != store.store_id: _refuse()
                if current is None:
                    if i['old_generation'] is not None or i['old_profile']['generation'] != 0: _refuse()
                else:
                    _successor(i,current,body['prepare']['safety_revision'])
                generation_id = i['target_generation_plan']['generation_id']
                if generation_id in used: _refuse()
                used.add(generation_id)
                # Reapply the existing supported-epoch/ready/source/floor rules
                # to the ORIGINAL observed prefix, never rebuild missing rows.
                coverage = store._coverage(tenant=tenant,source_epoch=i['lineage']['restore_epoch'],
                    source_checkpoint=i['lineage']['retained_checkpoint'],target_session=i['transition_id'],
                    upper_checkpoint=body['prepare']['checkpoint'],source_ready_receipt=body['source_ready_receipt'])
                _source_ready(coverage,body['source_ready_receipt'])
                if not _same(_coverage_summary(coverage),body['coverage']): _refuse()
                current = {'format':_HEAD,'intention':i,'prepare':body['prepare'],'ready':None}
            else:
                if current is None or current['ready'] is not None: _refuse()
                i = current['intention']; intention = CanonicalIntention.from_mapping(i)
                applied = validate_applied_record(body['key_applied'],intention=intention)
                if (body['intention_digest'] != intention.digest or not _same(applied['retained_prepare'],current['prepare'])
                        or row['epoch'] != i['lineage']['restore_epoch']): _refuse()
                _readback(body['committed_readback'],intention,current['prepare'],applied)
                expected = _ready_data(i,current['prepare'],applied,row['sequence'],row['record_id'])
                if not _same(body['ready'],expected): _refuse()
                current['ready'] = expected
        head = store._db.execute('SELECT installation_digest,sequence,payload,digest FROM '+_TABLE+' WHERE tenant=?',(tenant,)).fetchone() if exists else None
        if current is None:
            if head is not None: _refuse()
        else:
            sequence = (current['ready'] or current['prepare'])['sequence']
            encoded = canonical_bytes(current).decode('utf-8')
            if head != (current['intention']['installation_identity_digest'],sequence,encoded,canonical_digest(current)): _refuse()
        return current,scan

    def _write_head(self, tenant, value):
        store = self._live(); i = value['intention']
        sequence = (value['ready'] or value['prepare'])['sequence']
        store._db.execute('INSERT INTO '+_TABLE+' VALUES(?,?,?,?,?) ON CONFLICT(tenant) DO UPDATE SET installation_digest=excluded.installation_digest,sequence=excluded.sequence,payload=excluded.payload,digest=excluded.digest',
            (tenant,i['installation_identity_digest'],sequence,canonical_bytes(value).decode('utf-8'),canonical_digest(value)))

    @_retained_operation
    def prepare(self, intention, *, key_pending, fenced_readback, source_ready_receipt,
                safety_revision, remaining_ms):
        left = _budget(remaining_ms); store = self._live()
        if type(intention) is not CanonicalIntention: _refuse()
        i = intention.value()
        if i['retained_store_id'] != store.store_id: _refuse()
        validate_pending_observation(key_pending,intention=intention)
        validate_fenced_readback(fenced_readback,intention=intention)
        _positive(safety_revision,0)
        if safety_revision < i['lineage']['safety_revision']: _refuse()
        _source_receipt(source_ready_receipt,i)
        with store._transaction(left()):
            current,scan = self._state(i['tenant_id'])
            if current is not None and _same(current['intention'],i):
                if current['ready'] is not None: _refuse()
                original = next(r['record'] for r in scan['records'] if r['kind']=='profile_prepare' and r['sequence']==current['prepare']['sequence'])
                if not _same(original['fenced_readback']['fenced_row'],fenced_readback['fenced_row']): _refuse()
                result = current['prepare']
            else:
                # Reject a second pending or a rollback/changed predecessor.
                if current is not None:
                    _successor(i,current,safety_revision)
                    used = {r['record']['intention']['target_generation_plan']['generation_id'] for r in scan['records'] if r['kind']=='profile_prepare'}
                    if i['target_generation_plan']['generation_id'] in used: _refuse()
                elif i['old_generation'] is not None or i['old_profile']['generation'] != 0: _refuse()
                if store._db.execute("SELECT 1 FROM retained_restore_sessions WHERE tenant=? AND state='pending'",(i['tenant_id'],)).fetchone(): _refuse()
                coverage = store._coverage(tenant=i['tenant_id'],source_epoch=i['lineage']['restore_epoch'],
                    source_checkpoint=i['lineage']['retained_checkpoint'],target_session=i['transition_id'],
                    upper_checkpoint=scan['upper'],source_ready_receipt=source_ready_receipt)
                _source_ready(coverage,source_ready_receipt)
                result = _prepare_data(i,scan['upper'],safety_revision,scan['upper']+1)
                envelope = {'format':_RECORD,'intention':i,'prepare':result,'coverage':_coverage_summary(coverage),
                    'source_ready_receipt':_copy(source_ready_receipt),'fenced_readback':_copy(fenced_readback)}
                if not store._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(_TABLE,)).fetchone():
                    store._db.execute(_SQL)
                _schema(store._db)
                sequence = store._append(i['tenant_id'],i['lineage']['restore_epoch'],'profile_prepare',i['transition_id'],envelope)
                if sequence != result['sequence']: _refuse()
                self._write_head(i['tenant_id'],{'format':_HEAD,'intention':i,'prepare':result,'ready':None})
        # New actual R transaction after commit; unknown commit/readback is not
        # called rollback and does not fabricate a success receipt.
        with store._transaction(left()):
            observed,_ = self._state(i['tenant_id'])
            if observed is None or not _same(observed['intention'],i) or not _same(observed['prepare'],result): _refuse()
        result = _copy(result)
        left()
        return result

    @_retained_operation
    def ready(self, intention, *, committed_readback, key_applied, remaining_ms):
        left = _budget(remaining_ms); store = self._live()
        if type(intention) is not CanonicalIntention: _refuse()
        i = intention.value()
        applied = validate_current_applied_observation(key_applied,intention=intention)
        with store._transaction(left()):
            current,scan = self._state(i['tenant_id'])
            if current is None or not _same(current['intention'],i) or not _same(applied['retained_prepare'],current['prepare']): _refuse()
            _readback(committed_readback,intention,current['prepare'],applied)
            if current['ready'] is not None:
                result = current['ready']
                if result['key_applied_digest'] != canonical_digest(applied): _refuse()
            else:
                identity = str(uuid.uuid4())
                result = _ready_data(i,current['prepare'],applied,scan['upper']+1,identity)
                envelope = {'format':_RECORD,'intention_digest':intention.digest,'ready':result,
                    'key_applied':applied,'committed_readback':_copy(committed_readback)}
                sequence = store._append(i['tenant_id'],i['lineage']['restore_epoch'],'profile_ready',identity,envelope)
                if sequence != result['sequence']: _refuse()
                self._write_head(i['tenant_id'],current|{'ready':result})
        with store._transaction(left()):
            observed,_ = self._state(i['tenant_id'])
            if observed is None or not _same(observed['intention'],i) or not _same(observed['ready'],result): _refuse()
        result = _copy(result)
        left()
        return result

    @_retained_operation
    def current_head(self, tenant, *, remaining_ms):
        tc.canonical_uuid(tenant); left = _budget(remaining_ms); store = self._live()
        with store._transaction(left()):
            current,_ = self._state(tenant)
        result = None if current is None else _copy(current)
        left()
        return result

    def for_storage(self,context):
        """A fresh proven private storage view; ordinary refusal methods stay."""
        from packages.spine.triage.command_admission_installation import _AdmittedTransaction
        if type(context) is not _AdmittedTransaction:_refuse()
        context._check_storage()
        if self is not context._owner._joint.retained or self._parent is not context._owner._joint:_refuse()
        if self._live() is not context._owner._joint._owner.retained:_refuse()
        return _StorageRetained(self,context)

    # No new reader can accidentally bypass the incomplete three-store join.
    # Compaction is deliberately unavailable: the new sentinel/head survives,
    # and no retired generation can be made current by an old floor writer.
    def traffic_guard(self, *args, **kwargs): _refuse()
    def freeze_coverage(self, *args, **kwargs): _refuse()
    def require_current_coverage(self, *args, **kwargs): _refuse()
    def advance_floor(self, *args, **kwargs): _refuse()
    def admit_baseline(self, *args, **kwargs): _refuse()
    def admit_target_baseline(self, *args, **kwargs): _refuse()
    def complete_restore(self, *args, **kwargs): _refuse()
    def register_restore_session(self, *args, **kwargs): _refuse()


def _storage_journal(retained,owner):
    """Only unwrap this private view back to its exact journal, never raw store."""
    if type(retained) is _StorageRetained:
        if retained._context._owner is not owner:_refuse()
        retained=retained._journal
    if type(retained) is not RetainedAdmissionJournal or retained is not owner._joint.retained:_refuse()
    return retained


class _StorageRetained:
    """Operation-local view. No detached context can reach the owned store."""
    def __init__(self,journal,context):
        from packages.spine.triage.command_admission_installation import _AdmittedTransaction
        if type(self) is not _StorageRetained or type(journal) is not RetainedAdmissionJournal or type(context) is not _AdmittedTransaction:_refuse()
        context._check_storage()
        if journal is not context._owner._joint.retained:_refuse()
        self._journal=journal;self._context=context
    def _check(self):
        from packages.spine.triage.command_admission_installation import _AdmittedTransaction
        if type(self) is not _StorageRetained or type(self._context) is not _AdmittedTransaction or type(self._journal) is not RetainedAdmissionJournal:_refuse()
        self._context._check_storage()
        if self._journal is not self._context._owner._joint.retained:_refuse()
        return self._journal._live()
    @property
    def store_id(self):return self._check().store_id
    def _admission_source(self,record,*,creating=False):
        """Join an immutable deletion's ORIGINAL A/H to actual owned history."""
        validate_admission_intention(record);self._check()
        context=self._context;i=context._intention.value();tenant=i['tenant_id']
        if record['tenant']!=tenant or record['installation_identity_digest']!=i['installation_identity_digest']:_refuse()
        if creating:
            if record['kind']=='admission-accounting':_refuse()  # Missing real checkpoint/native phase cleanup proof.
            if (record['epoch']!=str(context._control['restore_epoch'])
                    or record['current_head_digest']!=context._proof['current_head_digest']
                    or record['profile_anchor_digest']!=canonical_digest(i['new_anchor_basis'])
                    or any(f['safety_revision']!=context._control['safety_revision'] for f in record['clocks'])):_refuse()
        if creating:
            context._bind_storage_cursor(context._cur,tenant,context._budget,context._owner)
            maintenance=tc.CommandMaintenance(self,storage_owner=context._owner)
            home=maintenance._admission_association(context._cur,tenant,record['subject_id'],record['kind'])
            if home is None or home['clocks']!=[f['clock_id'] for f in record['clocks']]:_refuse()
            fresh=[maintenance._facts(context._cur,tenant,clock,record['subject_id']) for clock in home['clocks']]
            if fresh!=record['clocks'] or any(f is None or tc._parse_stamp(f['anchor_at'])!=home['prepare_at'] for f in fresh):_refuse()
            observed=tc._parse_stamp(record['observed_at']);now=tc._now(context._cur)
            if observed>now or any(tc._parse_stamp(f['expires_at'])>observed for f in fresh):_refuse()
            if home['logical_expires']>now or home['hard_not_after']>now:_refuse()
            if home['state']=='consumed':
                if maintenance._admission_recovery_home(context._cur,tenant,record['subject_id'],home,now) is None:_refuse()
            elif maintenance._admission_homes(context._cur,tenant,record['subject_id'],clock_ids=home['clocks']):_refuse()
            context._cur.execute('SELECT EXISTS(SELECT 1 FROM spine.legal_holds WHERE tenant_id=%s AND lifted_at IS NULL)',(tenant,))
            if context._cur.fetchone()[0]:_refuse()

        store=self._journal._live()
        with store._transaction(context._budget.remaining_ms()):
            current,scan=self._journal._state(tenant)
            matches=[r['record'] for r in scan['records'] if r['kind']=='profile_ready'
                and canonical_digest(r['record']['key_applied']['head'])==record['current_head_digest']]
            if len(matches)!=1 or record['epoch'] not in {r[0] for r in scan['baselines']}:_refuse()
            retained=matches[0];head=retained['key_applied']['head']
        if canonical_digest(head['anchor_basis'])!=record['profile_anchor_digest']:_refuse()
        keys=context._owner._joint.keys
        with keys._owner._transaction(context._budget,read_only=True):
            keys._state(context._budget)
            original,old,new,applied=keys._lookup(head['transition_id'])
            if applied is None or not _same(applied,retained['key_applied']):_refuse()
        phases=context._phases;historical=original.value()
        records=phases._phases(context._cur,original)
        if 'READY' not in records or 'APPLIED' not in records:_refuse()
        if not _same(records['READY']['row'],phases._ready_row(historical,applied,
                retained['ready']['record_digest'],records['READY']['row']['write_transaction'])):_refuse()
        if phases._anchor_locked(historical,context._cur,context._budget,scan,phase='READY') is None:_refuse()
        return record

    def _admission_generation(self,generation_id):
        """Historical verifier tuple from actual full K/R/P source, not PG ID alone."""
        tc.canonical_uuid(generation_id);self._check();context=self._context
        tenant=context._intention.value()['tenant_id'];store=self._journal._live()
        with store._transaction(context._budget.remaining_ms()):
            current,scan=self._journal._state(tenant)
            matches=[r['record'] for r in scan['records'] if r['kind']=='profile_ready'
                and r['record']['key_applied']['head']['generation']['generation_id']==generation_id]
            if len(matches)!=1:_refuse()
            retained=matches[0];head=retained['key_applied']['head'];plan=head['generation']
        keys=context._owner._joint.keys
        with keys._owner._transaction(context._budget,read_only=True):
            keys._state(context._budget)
            original,old,new,applied=keys._lookup(head['transition_id'])
            if applied is None or not _same(applied,retained['key_applied']):_refuse()
        phases=context._phases;records=phases._phases(context._cur,original)
        if 'READY' not in records or not _same(records['READY']['row'],phases._ready_row(original.value(),applied,
                retained['ready']['record_digest'],records['READY']['row']['write_transaction'])):_refuse()
        if phases._anchor_locked(original.value(),context._cur,context._budget,scan,phase='READY') is None:_refuse()
        return json.loads(canonical_bytes(plan))

    def _admission_absent(self,record):
        # Only this implemented physical cohort can receive a completed ACK.
        if record['kind']!='reservation-control':_refuse()
        context=self._context;tenant=record['tenant'];cur=context._cur
        context._bind_storage_cursor(cur,tenant,context._budget,context._owner)
        maintenance=tc.CommandMaintenance(self,storage_owner=context._owner)
        if maintenance._admission_association(cur,tenant,record['subject_id'],record['kind']) is not None or maintenance._admission_homes(cur,tenant,record['subject_id']):_refuse()
        for fact in record['clocks']:
            clock=fact['clock_id']
            cur.execute('SELECT 1 FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s UNION ALL SELECT 1 FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s UNION ALL SELECT 1 FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s LIMIT 1',(tenant,clock,tenant,clock,tenant,clock))
            if cur.fetchone() is not None:_refuse()

    def _call(self,name,args,kwargs):
        store=self._check()
        # The whitelist below is source-closed, not a caller registration API.
        if name not in _STORAGE_METHODS:_refuse()
        if name in ('advance_floor','admit_baseline'):_refuse()
        remaining=kwargs.get('remaining_ms')
        if type(remaining) is not int or remaining<=0:_refuse()
        kwargs=dict(kwargs,remaining_ms=min(remaining,self._context._budget.remaining_ms()))
        tenant=self._context._intention.value()['tenant_id']
        if name in _TENANT_ARGUMENT:
            if not args or args[0]!=tenant:_refuse()
        elif name in _TENANT_RECORD:
            if not args or type(args[0]) is not dict or args[0].get('tenant')!=tenant:_refuse()
        elif name=='freeze_coverage' and kwargs.get('tenant')!=tenant:_refuse()
        allowed=_STORAGE_MUTATIONS.get(name)
        if allowed is not None and self._context._operation not in allowed:_refuse()
        with self._journal._operation():
            self._check()
            if name in ('retain_intention','lookup_target') and 'format' in args[0]:
                self._admission_source(args[0],creating=True)
            if name=='record_completion':
                prior=store.lookup(args[0],remaining_ms=self._context._budget.remaining_ms())
                if prior is None or prior['record']['tenant']!=tenant:_refuse()
                if 'format' in prior['record']:
                    self._admission_source(prior['record'])
                    if args[1]=='completed':self._admission_absent(prior['record'])
            result=getattr(store,name)(*args,**kwargs)
            if name in ('lookup','admission_deletion_for_clock') and result is not None:
                if result['record']['tenant']!=tenant:_refuse()
                if 'format' in result['record']:self._admission_source(result['record'])
            if name=='pending_admission_deletions':
                for record in result:self._admission_source(record)
            if name=='admission_deletion_page':
                for item in result['records']:self._admission_source(item['record'])
            return result
    def pending_admission_deletions(self,*args,**kwargs):return self._call('pending_admission_deletions',args,kwargs)
    def admission_deletion_page(self,*args,**kwargs):return self._call('admission_deletion_page',args,kwargs)
    def admission_deletion_for_clock(self,*args,**kwargs):return self._call('admission_deletion_for_clock',args,kwargs)
    def checkpoint(self,*args,**kwargs):return self._call('checkpoint',args,kwargs)
    def safety_snapshot(self,*args,**kwargs):return self._call('safety_snapshot',args,kwargs)
    def retain_safety_open(self,*args,**kwargs):return self._call('retain_safety_open',args,kwargs)
    def retain_safety_close(self,*args,**kwargs):return self._call('retain_safety_close',args,kwargs)
    def pending_admissions(self,*args,**kwargs):return self._call('pending_admissions',args,kwargs)
    def pending_restore_session(self,*args,**kwargs):return self._call('pending_restore_session',args,kwargs)
    def restore_barriers(self,*args,**kwargs):return self._call('restore_barriers',args,kwargs)
    def register_restore_barrier(self,*args,**kwargs):return self._call('register_restore_barrier',args,kwargs)
    def freeze_coverage(self,*args,**kwargs):return self._call('freeze_coverage',args,kwargs)
    def require_current_coverage(self,*args,**kwargs):return self._call('require_current_coverage',args,kwargs)
    def traffic_guard(self,*args,**kwargs):return self._call('traffic_guard',args,kwargs)
    def register_restore_session(self,*args,**kwargs):return self._call('register_restore_session',args,kwargs)
    def lookup(self,*args,**kwargs):return self._call('lookup',args,kwargs)
    def lookup_target(self,*args,**kwargs):return self._call('lookup_target',args,kwargs)
    def lookup_baseline(self,*args,**kwargs):return self._call('lookup_baseline',args,kwargs)
    def retain_intention(self,*args,**kwargs):return self._call('retain_intention',args,kwargs)
    def record_completion(self,*args,**kwargs):return self._call('record_completion',args,kwargs)
    def admit_target_baseline(self,*args,**kwargs):return self._call('admit_target_baseline',args,kwargs)
    def complete_restore(self,*args,**kwargs):return self._call('complete_restore',args,kwargs)
    def advance_floor(self,*args,**kwargs):return self._call('advance_floor',args,kwargs)
    def admit_baseline(self,*args,**kwargs):return self._call('admit_baseline',args,kwargs)

_STORAGE_METHODS=frozenset(('admission_deletion_for_clock','admission_deletion_page','pending_admission_deletions','checkpoint', 'safety_snapshot', 'retain_safety_open', 'retain_safety_close', 'pending_admissions', 'pending_restore_session', 'restore_barriers', 'register_restore_barrier', 'freeze_coverage', 'require_current_coverage', 'traffic_guard', 'register_restore_session', 'lookup', 'lookup_target', 'lookup_baseline', 'retain_intention', 'record_completion', 'admit_target_baseline', 'complete_restore', 'advance_floor', 'admit_baseline'))

_TENANT_ARGUMENT=frozenset(('admission_deletion_for_clock','admission_deletion_page','pending_admission_deletions','checkpoint','safety_snapshot','pending_admissions','pending_restore_session',
    'restore_barriers','lookup_baseline','complete_restore','traffic_guard','require_current_coverage'))
_TENANT_RECORD=frozenset(('retain_intention','retain_safety_open','retain_safety_close',
    'register_restore_barrier','register_restore_session','lookup_target','admit_target_baseline'))
_STORAGE_MUTATIONS={
    'retain_intention':frozenset(('group',)),
    'record_completion':frozenset(('completion','accounting')),
    'retain_safety_open':frozenset(('safety-open',)),
    'retain_safety_close':frozenset(('safety-close',)),
    'register_restore_session':frozenset(('restore-begin',)),
    'register_restore_barrier':frozenset(('safety-open','safety-close','restore-begin','restore-reconcile','restore-finalize','debt')),
    'admit_target_baseline':frozenset(('restore-finalize',)),
    'complete_restore':frozenset(('restore-finalize','accounting')),
}
