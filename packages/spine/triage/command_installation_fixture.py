"""Explicit durable SYNTHETIC installation; no production key custody.

The SQLite journal precedes PostgreSQL writes. Reconciliation compares an exact
old/new transition under the existing PG fence; it never selects the highest
revision. Open is not admission. Older-PG restore requires explicit coordinated admission.
All witnesses remain prospective and UNRUN.
"""
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import threading
import time
import uuid

from packages.spine.triage import commands as tc
from packages.spine.triage.command_retained_fixture import (
    FictionalRetainedAccounting, _failed_acquisition, _raise_store_failure,
    _finish_store_transaction, _create_exclusive_store_file, _sync_store_directory)

RESTORE_FORMAT = 'fictional-command-restore/v1'

SCHEMA_SHA256 = '9aaaa41f6c6391f4afb6cc0840d52adf95a8a47da397cbdbfbf05760665f8ee1'
HOLDS_SCHEMA_SHA256='1168281d4be976974af8af860263b4d313d0ec00f1d53861cfedc54491c83226'
TABLES = (
    'triage_command_retention_control','triage_command_keys_private',
    'triage_commands_private','triage_command_sources_private',
    'triage_command_binding_private','triage_command_events_private',
    'triage_command_slots_private','triage_command_access_private',
    'triage_command_access_targets_private','triage_command_clock_basis_private',
    'triage_command_purge_private','triage_command_restore_sessions_private',
    'triage_command_restore_barriers_private','triage_command_restore_outcomes_private',
    'triage_command_safety_private','triage_command_debts_private',
    'holds_command_policy_private','holds_command_task_effects_private')

FUNCTION_GUARDS = {
    'hc_typed_consistent': ('e05d2e6cef69e33b19ba656a1033eb612a44cee2be6cbe28534b0ee968149550','plpgsql',False,0,'trigger'),
    'tc_no_update': ('1e63639c20c2a7ffa5b1546414804206f87c99565c2d93ce2be748cfcc52faf7','plpgsql',False,0,'trigger'),
    'tc_slot_consistent': ('f831b421ef24aeb80986596410f924efb5865620de4caa4455ca8076231849a3','plpgsql',False,0,'trigger')}
TRIGGER_GUARDS = sorted([
    ('triage_command_binding_private','hc_binding_family','hc_typed_consistent',13,'O',True,True),
    ('triage_command_events_private','hc_event_family','hc_typed_consistent',13,'O',True,True),
    ('holds_command_task_effects_private','hc_task_effect_family','hc_typed_consistent',13,'O',True,True),
    ('holds_command_task_effects_private','hc_task_effect_immutable','tc_no_update',19,'O',False,False),
    ('triage_command_binding_private','tc_binding_immutable','tc_no_update',19,'O',False,False),
    ('triage_command_events_private','tc_event_immutable','tc_no_update',19,'O',False,False),
    ('triage_command_events_private','tc_event_slot_check','tc_slot_consistent',13,'O',True,True),
    ('triage_command_slots_private','tc_slot_check','tc_slot_consistent',29,'O',True,True),
    ('triage_command_sources_private','tc_source_immutable','tc_no_update',19,'O',False,False),
    ('triage_commands_private','tc_map_immutable','tc_no_update',19,'O',False,False)])


def _json(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def _digest(value):
    return hashlib.sha256(_json(value).encode('utf-8')).hexdigest()


def _stamp(value):
    if not isinstance(value,datetime) or value.tzinfo is None:raise tc.ServiceUnavailable()
    return value.astimezone(timezone.utc).isoformat(timespec='microseconds')


def _parse(value):
    result=datetime.fromisoformat(value)
    if _stamp(result)!=value:raise tc.ServiceUnavailable()
    return result


@dataclass(frozen=True)
class InstallationDeclaration:
    tenant_id: str
    installation_id: str
    retained_store_id: str
    owner_operator_id: str
    genesis_epoch: str
    purpose: str
    settings_sha256: str
    initial_key_id: str
    synthetic_bytes: bytes = field(repr=False)
    holds_initial_key_id: str | None = None
    holds_synthetic_bytes: bytes | None = field(default=None,repr=False)
    holds_policy_sha256: str | None = None

    def encoded(self,key_path,retained_path):
        try:
            for value in (self.tenant_id,self.installation_id,self.retained_store_id,
                          self.owner_operator_id,self.genesis_epoch):
                if tc.canonical_uuid(value)!=value:raise tc.ServiceUnavailable()
            if self.purpose!=tc.PURPOSE or self.settings_sha256!=tc.SETTINGS_RECORD_SHA256:
                raise tc.ServiceUnavailable()
            _material(self.initial_key_id,self.synthetic_bytes)
            if _purpose(self.initial_key_id)!=tc.PURPOSE:raise tc.ServiceUnavailable()
            if self.holds_initial_key_id is None:
                if self.holds_synthetic_bytes is not None or self.holds_policy_sha256 is not None:raise tc.ServiceUnavailable()
            else:
                from packages.spine.triage.holds_commands import PURPOSE as holds_purpose,POLICY_SHA256
                _material(self.holds_initial_key_id,self.holds_synthetic_bytes)
                if (_purpose(self.holds_initial_key_id)!=holds_purpose or self.holds_policy_sha256!=POLICY_SHA256
                        or self.holds_synthetic_bytes==self.synthetic_bytes):raise tc.ServiceUnavailable()
            key_path=Path(key_path);retained_path=Path(retained_path)
            if (not key_path.is_absolute() or not retained_path.is_absolute()
                    or key_path==retained_path):raise tc.ServiceUnavailable()
        except (tc.InvalidInput,TypeError,ValueError):
            raise tc.ServiceUnavailable() from None
        result=asdict(self);result['synthetic_bytes']=self.synthetic_bytes.hex()
        if self.holds_initial_key_id is None:
            for key in ('holds_initial_key_id','holds_synthetic_bytes','holds_policy_sha256'):result.pop(key)
        else:result['holds_synthetic_bytes']=self.holds_synthetic_bytes.hex()
        result.update(version=2 if self.holds_initial_key_id is not None else 1,key_path=str(key_path),retained_path=str(retained_path))
        return result


def _material(key,value):
    if (type(key) is not str or not (key.startswith('TEST_ONLY_TRIAGE_BINDING_') or key.startswith('TEST_ONLY_HOLDS_BINDING_'))
            or type(value) is not bytes or len(value)!=32):raise tc.ServiceUnavailable()


def _purpose(key):
    if type(key) is str and key.startswith('TEST_ONLY_TRIAGE_BINDING_'):return tc.PURPOSE
    if type(key) is str and key.startswith('TEST_ONLY_HOLDS_BINDING_'):return 'holds-command-binding/v1'
    raise tc.ServiceUnavailable()


def _enabled_purposes(declaration):
    return {tc.PURPOSE}|({'holds-command-binding/v1'} if declaration.holds_initial_key_id is not None else set())


def _genesis_keys(declaration,observed):
    keys=[{'key_id':declaration.initial_key_id,'state':'current','revision':1,
           'created_at':_stamp(observed),'material':declaration.synthetic_bytes.hex()}]
    if declaration.holds_initial_key_id is not None:
        keys.append({'key_id':declaration.holds_initial_key_id,'state':'current','revision':1,
                     'created_at':_stamp(observed),'material':declaration.holds_synthetic_bytes.hex()})
    return sorted(keys,key=lambda k:k['key_id'])


class _DurableLease:
    """Copied synthetic material held until outer-transaction lease release.

    PG shared control locks, held by the command service until outer commit,
    fence independent owners. A lease alone is not authority to write the DB.
    """
    def __init__(self,key_id,value):self.key_id=key_id;self._value=value
    def __repr__(self):return '<SyntheticDurableKeyLease redacted>'
    @property
    def bytes(self):
        if self._value is None:raise tc.ServiceUnavailable()
        return self._value
    def release(self):self._value=None
    def __enter__(self):return self
    def __exit__(self,*_):self.release()


class FictionalCommandInstallation(tc.FictionalKeyLifecycle):
    """Independent owner handle. Reopen and explicit reconciliation are separate."""
    def __init__(self):raise tc.ServiceUnavailable()

    @classmethod
    def _connect(cls,*,declaration,key_path,retained_path,budget,create=False):
        identity=declaration.encoded(key_path,retained_path)
        obj=cls.__new__(cls);obj.declaration=declaration;obj._identity=identity
        obj._key_path=Path(identity['key_path']);obj._retained_path=Path(identity['retained_path'])
        obj._lock=threading.RLock();obj._db=None;obj.retained=None;obj._admitted=None
        try:
            left=budget.remaining_ms()
            if create:_create_exclusive_store_file(obj._key_path)
            obj._file_identity=_path_identity(obj._key_path)
            obj._db=sqlite3.connect(obj._key_path.as_uri()+'?mode=rw',uri=True,
                isolation_level=None,check_same_thread=False,timeout=left/1000)
            obj._db.execute('PRAGMA synchronous=FULL')
            obj._db.execute('PRAGMA foreign_keys=ON')
            with obj._transaction(budget):
                if create:
                    obj._db.execute('CREATE TABLE identity(singleton INTEGER PRIMARY KEY CHECK(singleton=1),payload TEXT NOT NULL,digest TEXT NOT NULL)')
                    obj._db.execute('CREATE TABLE inventory(singleton INTEGER PRIMARY KEY CHECK(singleton=1),payload TEXT NOT NULL,digest TEXT NOT NULL)')
                    obj._db.execute("CREATE TABLE transitions(intent_id TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('pending','applied')))")
                    obj._db.execute("CREATE UNIQUE INDEX one_pending ON transitions(state) WHERE state='pending'")
                    obj._db.execute('INSERT INTO identity VALUES(1,?,?)',(_json(identity),_digest(identity)))
                obj._check_identity()
            if create:_sync_directory(obj._key_path,budget)
            return obj
        except BaseException as failure:
            _failed_acquisition(failure,obj)

    @classmethod
    def open_existing(cls,*,declaration,key_path,retained_path,budget=None):
        budget=budget or tc.Budget.start();obj=None;child_pending=False
        try:
            # mode=rw refuses absent files; no constructor fallback is permitted.
            child_pending=True
            obj=cls._connect(declaration=declaration,key_path=key_path,
                             retained_path=retained_path,budget=budget)
            child_pending=False
            left=budget.remaining_ms();child_pending=True
            obj.retained=FictionalRetainedAccounting.open_existing(obj._retained_path,
                store_id=declaration.retained_store_id,remaining_ms=left)
            child_pending=False
            with obj._transaction(budget):obj._state()
            return obj
        except BaseException as failure:
            _failed_acquisition(failure,obj,child_pending=child_pending)

    def close(self):
        self._admitted=None;failures=[]
        if self.retained is not None:
            try:self.retained.close()
            except BaseException as failure:failures.append(('close_retained',failure))
            else:self.retained=None
        if self._db is not None:
            try:self._db.close()
            except BaseException as failure:failures.append(('close_key',failure))
            else:self._db=None
        if failures:
            _raise_store_failure(failures[0][1],scope='close',failures=failures,owners=(self,))

    def _checkpoint(self,label):
        """Controlled prospective interruption seam; never a recovery authority."""
        pass

    @contextmanager
    def _transaction(self,budget,*,read_only=False):
        if self._db is None or _path_identity(self._key_path)!=self._file_identity:raise tc.ServiceUnavailable()
        if not self._lock.acquire(timeout=budget.remaining_ms()/1000):raise tc.ServiceUnavailable()
        phase='before_begin';primary=None
        try:
            self._db.set_progress_handler(lambda:int(time.monotonic()>=budget.end),1)
            self._db.execute('PRAGMA busy_timeout='+str(budget.remaining_ms()))
            if read_only:self._db.execute('PRAGMA query_only=ON')
            phase='begin_attempted'
            self._db.execute('BEGIN' if read_only else 'BEGIN IMMEDIATE');phase='body'
            yield
            budget.remaining_ms();phase='commit_attempted'
            self._db.execute('COMMIT');phase='commit_observed'
            budget.remaining_ms()
        except BaseException as failure:primary=failure
        finally:
            failures,outcome,complete=_finish_store_transaction(
                self._db,self._lock,phase,read_only=read_only)
        if primary is not None or failures:
            _raise_store_failure(primary if primary is not None else failures[0][1],
                scope='transaction',failures=failures,owners=(self,),outcome=outcome,
                cleanup_complete=complete)

    def _check_identity(self):
        rows=self._db.execute('SELECT singleton,payload,digest FROM identity').fetchall()
        if rows!=[(1,_json(self._identity),_digest(self._identity))]:raise tc.ServiceUnavailable()
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables not in ({'identity','inventory','transitions'},
                          {'identity','inventory','transitions','restores'}):raise tc.ServiceUnavailable()

    def _decode(self,row):
        if row is None:return None
        value=json.loads(row[0])
        if row!=(_json(value),_digest(value)):raise tc.ServiceUnavailable()
        return value

    def _snapshot_valid(self,value):
        if type(value) is not dict or set(value)!={'epoch','revision','settings','keys'}:raise tc.ServiceUnavailable()
        if tc.canonical_uuid(value['epoch'])!=value['epoch'] or value['settings']!=tc.SETTINGS_RECORD_SHA256:
            raise tc.ServiceUnavailable()
        if type(value['revision']) is not int or value['revision']<1:raise tc.ServiceUnavailable()
        keys=value['keys']
        if type(keys) is not list or not keys or keys!=sorted(keys,key=lambda v:v['key_id']):raise tc.ServiceUnavailable()
        ids=set();current={purpose:0 for purpose in _enabled_purposes(self.declaration)}
        for key in keys:
            if set(key)!={'key_id','state','revision','created_at','material'}:raise tc.ServiceUnavailable()
            _material(key['key_id'],bytes.fromhex(key['material']));_parse(key['created_at'])
            if key['key_id']==self.declaration.initial_key_id and key['material']!=self.declaration.synthetic_bytes.hex():raise tc.ServiceUnavailable()
            if key['key_id'] in ids or key['state'] not in ('current','lookup'):raise tc.ServiceUnavailable()
            if type(key['revision']) is not int or not 1<=key['revision']<=value['revision']:raise tc.ServiceUnavailable()
            purpose=_purpose(key['key_id'])
            if purpose not in current:raise tc.ServiceUnavailable()
            if key['key_id']==self.declaration.holds_initial_key_id and key['material']!=self.declaration.holds_synthetic_bytes.hex():raise tc.ServiceUnavailable()
            ids.add(key['key_id']);current[purpose]+=key['state']=='current'
        if any(count!=1 for count in current.values()):raise tc.ServiceUnavailable()
        material_by_purpose={purpose:{key['material'] for key in keys if _purpose(key['key_id'])==purpose} for purpose in current}
        if len(material_by_purpose)==2 and set.intersection(*material_by_purpose.values()):raise tc.ServiceUnavailable()

    def _state(self):
        self._check_identity()
        rows=self._db.execute('SELECT payload,digest FROM inventory').fetchall()
        if len(rows)>1:raise tc.ServiceUnavailable()
        committed=self._decode(rows[0]) if rows else None
        if committed is not None:self._snapshot_valid(committed)
        pending=self._db.execute("SELECT intent_id,payload,digest FROM transitions WHERE state='pending'").fetchall()
        if len(pending)>1:raise tc.ServiceUnavailable()
        intent=None
        if pending:
            identity,payload,digest=pending[0];intent=self._decode((payload,digest))
            if set(intent)!={'intent_id','kind','old','new','key_id'} or intent['intent_id']!=identity:raise tc.ServiceUnavailable()
            tc.canonical_uuid(identity);self._snapshot_valid(intent['new'])
            if intent['old'] is not None:self._snapshot_valid(intent['old'])
            if committed!=intent['old']:raise tc.ServiceUnavailable()
            if intent['kind']=='genesis':
                if intent['old'] is not None or intent['new']['revision']!=1:raise tc.ServiceUnavailable()
            elif intent['kind'] in ('rotate','retire'):
                if intent['old'] is None or intent['new']['revision']!=intent['old']['revision']+1:raise tc.ServiceUnavailable()
            else:raise tc.ServiceUnavailable()
        if committed is None and intent is None:raise tc.ServiceUnavailable()
        if committed is not None:self._epoch_proof(committed)
        return committed,intent

    def _persist_intent(self,intent,budget):
        with self._transaction(budget):
            self._check_identity()
            prior=self._db.execute("SELECT 1 FROM transitions WHERE state='pending'").fetchone()
            if prior:raise tc.ServiceUnavailable()
            row=self._db.execute('SELECT payload,digest FROM inventory').fetchone()
            if self._decode(row)!=intent['old']:raise tc.ServiceUnavailable()
            self._snapshot_valid(intent['new'])
            self._db.execute("INSERT INTO transitions VALUES(?,?,?,'pending')",
                (intent['intent_id'],_json(intent),_digest(intent)))
        self._checkpoint('genesis_intent_durable' if intent['kind']=='genesis' else 'intent_durable')

    def _finish(self,intent,budget):
        # Caller holds PG exclusive fence and has read back the exact new state.
        with self._transaction(budget):
            committed,pending=self._state()
            if pending!=intent:raise tc.ServiceUnavailable()
            value=intent['new']
            self._db.execute('INSERT INTO inventory VALUES(1,?,?) ON CONFLICT(singleton) DO UPDATE SET payload=excluded.payload,digest=excluded.digest',(_json(value),_digest(value)))
            self._db.execute("UPDATE transitions SET state='applied' WHERE intent_id=? AND state='pending'",(intent['intent_id'],))
        self._checkpoint('inventory_committed')

    def _lease(self,tenant,purpose,revision,key_id,remaining_ms):
        budget=tc.Budget(time.monotonic()+remaining_ms/1000) if type(remaining_ms) is int and remaining_ms>0 else None
        if budget is None or tenant!=self.declaration.tenant_id or purpose not in _enabled_purposes(self.declaration):raise tc.ServiceUnavailable()
        with self._transaction(budget):
            committed,pending=self._state()
            self._ordinary_restore_gate(committed)
            if pending is not None or committed is None or self._admitted!=_digest(committed) or revision!=committed['revision']:
                raise tc.ServiceUnavailable()
            keys=[k for k in committed['keys'] if _purpose(k['key_id'])==purpose and (k['key_id']==key_id if key_id is not None else k['state']=='current')]
            if len(keys)!=1:raise tc.ServiceUnavailable()
            return _DurableLease(keys[0]['key_id'],bytes.fromhex(keys[0]['material']))

    def lease_current(self,tenant,purpose,inventory_revision,*,remaining_ms=None):
        return self._lease(tenant,purpose,inventory_revision,None,remaining_ms)

    def lease_lookup(self,tenant,purpose,key_id,inventory_revision,*,remaining_ms=None):
        return self._lease(tenant,purpose,inventory_revision,key_id,remaining_ms)

    def validate_control(self,tenant,control,*,remaining_ms):
        if (tenant!=self.declaration.tenant_id or control['mode']!='ready'
                or control['settings_sha256']!=tc.SETTINGS_RECORD_SHA256):raise tc.ServiceUnavailable()
        budget=tc.Budget(time.monotonic()+remaining_ms/1000)
        with self._transaction(budget,read_only=True):
            committed,_=self._state()
            self._ordinary_restore_gate(committed,control)
        with self.lease_current(tenant,tc.PURPOSE,control['inventory_revision'],remaining_ms=budget.remaining_ms()):pass

    def admit_command(self,cur,tenant,control,*,retained,budget):
        """Admit only already-committed inventory; never complete an intention.

        The request owns the outer transaction and shared control fence through
        commit. Re-read that fence here, and share its budget. Only this handle's
        admission digest changes; lifecycle reconciliation remains explicit.
        """
        if (tenant!=self.declaration.tenant_id or retained is not self.retained
                or not isinstance(cur,tc._BudgetCursor) or cur.budget is not budget
                or cur.connection.budget is not budget
                or not cur.connection.autocommit
                or cur.connection.info.transaction_status!=tc.psycopg.pq.TransactionStatus.INTRANS):
            raise tc.ServiceUnavailable()
        cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR SHARE OF x',(tenant,))
        actual=tc._row(cur)
        if (actual!=control or not actual or not actual['synthetic'] or actual['mode']!='ready'
                or actual['settings_sha256']!=tc.SETTINGS_RECORD_SHA256):
            raise tc.ServiceUnavailable()
        cur.execute('SHOW search_path');search_path=cur.fetchone()[0]
        self._schema_owner(cur)
        cur.execute("SELECT set_config('search_path',%s,true)",(search_path,))
        self._guard(actual,budget)
        with self._transaction(budget,read_only=True):
            committed,pending=self._state()
            if pending is not None or committed is None or self._pg(cur,actual)!=_public(committed):
                raise tc.ServiceUnavailable()
            admitted=_digest(committed)
        budget.remaining_ms();self._admitted=admitted

    def admit_restore(self,conn,*,source_checkpoint,source_inventory,
                      source_ready_receipt,budget=None):
        """Explicit source selection, never startup or request reconciliation."""
        budget=budget or tc.Budget.start();tc._outer_idle(conn);self._admitted=None
        try:
            session=tc.begin_command_restore(conn,tenant_id=self.declaration.tenant_id,
                source_checkpoint=source_checkpoint,retained=self.retained,budget=budget,
                keyring=self,source_inventory=source_inventory,
                source_ready_receipt=source_ready_receipt)
            self._checkpoint('restore_pg_admitted');budget.remaining_ms()
            return session
        except Exception:raise tc.ServiceUnavailable() from None

    def _restore_rows(self):
        exists=self._db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='restores'").fetchone()
        if exists is None:return []
        rows=[];pending=0;epoch=self.declaration.genesis_epoch;known_epochs={epoch}
        for identity,payload,digest,state,receipt in self._db.execute('SELECT session_id,payload,digest,state,receipt FROM restores ORDER BY rowid'):
            value=self._decode((payload,digest))
            if (set(value)!={'format','old','pending','source','source_ready_receipt','record','new'}
                    or value['format']!=RESTORE_FORMAT):raise tc.ServiceUnavailable()
            record=value['record']
            if (type(record) is not dict or set(record)!={'tenant','session_id','source_epoch','target_epoch',
                    'source_checkpoint','upper_checkpoint','entry_at','safety_revision','barriers','accounting_clock_id'}
                    or record['tenant']!=self.declaration.tenant_id or record['session_id']!=identity):raise tc.ServiceUnavailable()
            for field in ('session_id','source_epoch','target_epoch','accounting_clock_id'):
                if tc.canonical_uuid(record[field])!=record[field]:raise tc.ServiceUnavailable()
            for field in ('source_checkpoint','upper_checkpoint','safety_revision'):
                if type(record[field]) is not int or record[field]<0:raise tc.ServiceUnavailable()
            if (record['source_checkpoint']>record['upper_checkpoint'] or record['safety_revision']<1
                    or record['source_epoch'] not in known_epochs or record['target_epoch'] in known_epochs):raise tc.ServiceUnavailable()
            barriers=record['barriers']
            if type(barriers) is not list:raise tc.ServiceUnavailable()
            clocks=[];pauses=[]
            for barrier in barriers:
                if type(barrier) is not dict or set(barrier)!={'clock_id','pause_id'}:raise tc.ServiceUnavailable()
                clocks.append(tc.canonical_uuid(barrier['clock_id']));pauses.append(tc.canonical_uuid(barrier['pause_id']))
            if clocks!=sorted(set(clocks)) or len(pauses)!=len(set(pauses)):raise tc.ServiceUnavailable()
            tc._parse_stamp(record['entry_at'])
            for field in ('old','source','new'):self._snapshot_valid(value[field])
            intent=value['pending']
            if intent is not None:
                if (set(intent)!={'intent_id','kind','old','new','key_id'}
                        or intent['kind'] not in ('rotate','retire') or intent['old']!=value['old']):raise tc.ServiceUnavailable()
                self._snapshot_valid(intent['new'])
                if intent['new']['revision']!=intent['old']['revision']+1:raise tc.ServiceUnavailable()
            expected=json.loads(_json(intent['new'] if intent else value['old']))
            expected['epoch']=record['target_epoch']
            if (value['new']!=expected or value['old']['epoch']!=epoch
                    or value['source']['epoch']!=record['source_epoch']):raise tc.ServiceUnavailable()
            if state=='pending':
                pending+=1
                if receipt is not None:raise tc.ServiceUnavailable()
            elif state=='complete':
                if pending or receipt is None:raise tc.ServiceUnavailable()
                ready=json.loads(receipt)
                if (_json(ready)!=receipt or set(ready)!={'session_id','version','baseline_id','record_sha256','ready_at','safety_revision'}
                        or ready['session_id']!=identity):raise tc.ServiceUnavailable()
                for field in ('session_id','baseline_id'):
                    if tc.canonical_uuid(ready[field])!=ready[field]:raise tc.ServiceUnavailable()
                if (type(ready['version']) is not int or ready['version']<1
                        or type(ready['safety_revision']) is not int or ready['safety_revision']<record['safety_revision']
                        or type(ready['record_sha256']) is not str or len(ready['record_sha256'])!=64
                        or any(c not in '0123456789abcdef' for c in ready['record_sha256'])):raise tc.ServiceUnavailable()
                tc._parse_stamp(ready['ready_at'])
                epoch=record['target_epoch'];known_epochs.add(epoch)
            else:raise tc.ServiceUnavailable()
            rows.append((value,state,None if receipt is None else json.loads(receipt)))
        if not rows or pending>1:raise tc.ServiceUnavailable()
        resolved={value['pending']['intent_id']:value['pending'] for value,state,_ in rows
                  if state=='complete' and value['pending'] is not None}
        for identity,payload,digest,state in self._db.execute('SELECT intent_id,payload,digest,state FROM transitions'):
            if state not in ('pending','applied','restored'):raise tc.ServiceUnavailable()
            if state=='restored' and self._decode((payload,digest))!=resolved.pop(identity,None):raise tc.ServiceUnavailable()
        if resolved:raise tc.ServiceUnavailable()
        return rows

    def _epoch_proof(self,inventory):
        completed=[row for row in self._restore_rows() if row[1]=='complete']
        epoch=completed[-1][0]['new']['epoch'] if completed else self.declaration.genesis_epoch
        if inventory['epoch']!=epoch:raise tc.ServiceUnavailable()
        return completed[-1] if completed else None

    def _ordinary_restore_gate(self,inventory,control=None):
        rows=self._restore_rows()
        if any(state=='pending' for _,state,_ in rows) or inventory is None:raise tc.ServiceUnavailable()
        completed=self._epoch_proof(inventory)
        if control is not None:
            if str(control['restore_epoch'])!=inventory['epoch']:raise tc.ServiceUnavailable()
            receipt=tc._control_ready_receipt(control)
            if receipt!=(completed[2] if completed else None):raise tc.ServiceUnavailable()

    def _restore_context(self,cur,control,retained,budget):
        if (retained is not self.retained or retained.store_id!=self.declaration.retained_store_id
                or not isinstance(cur,tc._BudgetCursor) or cur.budget is not budget
                or cur.connection.budget is not budget or not cur.connection.autocommit
                or cur.connection.info.transaction_status!=tc.psycopg.pq.TransactionStatus.INTRANS):raise tc.ServiceUnavailable()
        # Hooks re-acquire and compare the exclusive fence themselves; a
        # caller's in-memory control dictionary is never lock authority.
        cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x',(self.declaration.tenant_id,))
        actual=tc._row(cur)
        if (actual!=control or not actual or not actual['synthetic']
                or actual['settings_sha256']!=tc.SETTINGS_RECORD_SHA256):raise tc.ServiceUnavailable()
        cur.execute('SHOW search_path');path=cur.fetchone()[0]
        self._schema_owner(cur)
        cur.execute("SELECT set_config('search_path',%s,true)",(path,))

    def _known_source(self,public,committed,pending,rows):
        candidates=[committed]
        for payload,digest in self._db.execute('SELECT payload,digest FROM transitions'):
            intent=self._decode((payload,digest))
            candidates.extend([intent['old'],intent['new']])
        for value,_,_ in rows:candidates.extend([value['source'],value['old'],value['new']])
        matches={_digest(value):value for value in candidates if value is not None and _public(value)==public}
        if len(matches)!=1:raise tc.ServiceUnavailable()
        source=next(iter(matches.values()));self._snapshot_valid(source)
        return source

    def restore_source(self,cur,control,checkpoint,source_inventory,source_ready_receipt,*,retained,budget):
        self._restore_context(cur,control,retained,budget)
        with self._transaction(budget,read_only=True):
            committed,pending=self._state();rows=self._restore_rows()
            if committed is None or (pending and pending['kind']=='genesis'):raise tc.ServiceUnavailable()
            active=[value for value,state,_ in rows if state=='pending']
            # A retry can name its original source after PG has crossed into
            # its exact target, including ready/ACK interruptions.
            resumable=active or [value for value,state,_ in rows if state=='complete'
                and value['new']['epoch']==str(control['restore_epoch'])==committed['epoch']
                and _public(value['source'])==source_inventory
                and value['record']['source_checkpoint']==checkpoint]
            if resumable:
                value=resumable[-1];record=value['record']
                if (_public(value['source'])!=source_inventory or value['source_ready_receipt']!=source_ready_receipt
                        or record['source_checkpoint']!=checkpoint):raise tc.ServiceUnavailable()
                if str(control['restore_epoch'])==record['target_epoch']:
                    session=tc._restore_session(cur,self.declaration.tenant_id,record['session_id'],retained,control)
                    if (str(session['source_epoch'])!=record['source_epoch'] or session['source_checkpoint']!=checkpoint
                            or session['upper_checkpoint']!=record['upper_checkpoint']):raise tc.ServiceUnavailable()
                    return record
                if (control['mode']!='ready' or self._pg(cur,control)!=source_inventory
                        or tc._control_ready_receipt(control)!=source_ready_receipt):raise tc.ServiceUnavailable()
                return record
            if (control['mode']!='ready' or self._pg(cur,control)!=source_inventory
                    or tc._control_ready_receipt(control)!=source_ready_receipt):raise tc.ServiceUnavailable()
            source=self._known_source(source_inventory,committed,pending,rows)
            if source['epoch']==self.declaration.genesis_epoch:
                if source_ready_receipt is not None:raise tc.ServiceUnavailable()
            else:
                proof=[r for r in rows if r[1]=='complete' and r[0]['new']['epoch']==source['epoch']]
                if len(proof)!=1 or proof[0][2]!=source_ready_receipt:raise tc.ServiceUnavailable()
            return None

    def _upgrade_restore_journal(self):
        """Inside explicit admission's one SQLite transaction, never on open."""
        if self._db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='restores'").fetchone():return
        original="CREATE TABLE transitions(intent_id TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('pending','applied')))"
        if self._db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='transitions'").fetchone()!=(original,):raise tc.ServiceUnavailable()
        if self._db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND tbl_name='transitions'").fetchone():raise tc.ServiceUnavailable()
        self._db.execute("CREATE TABLE transitions_for_restore(intent_id TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('pending','applied','restored')))")
        self._db.execute('INSERT INTO transitions_for_restore SELECT intent_id,payload,digest,state FROM transitions')
        self._db.execute('DROP TABLE transitions')
        self._db.execute('ALTER TABLE transitions_for_restore RENAME TO transitions')
        self._db.execute("CREATE UNIQUE INDEX one_pending ON transitions(state) WHERE state='pending'")
        self._db.execute("CREATE TABLE restores(session_id TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('pending','complete')),receipt TEXT)")

    def restore_record(self,cur,control,record,source_inventory,source_ready_receipt,*,retained,budget):
        self._restore_context(cur,control,retained,budget)
        with self._transaction(budget):
            committed,pending=self._state();rows=self._restore_rows()
            source=self._known_source(source_inventory,committed,pending,rows)
            if self._pg(cur,control)!=source_inventory:raise tc.ServiceUnavailable()
            existing=[v for v,state,_ in rows if state=='pending']
            if existing:
                value=existing[0]
                if (value['record']!=record or value['source']!=source or value['old']!=committed
                        or value['pending']!=pending or value['source_ready_receipt']!=source_ready_receipt):raise tc.ServiceUnavailable()
            else:
                new=json.loads(_json(pending['new'] if pending else committed));new['epoch']=record['target_epoch']
                value={'format':RESTORE_FORMAT,'old':committed,'pending':pending,'source':source,
                       'source_ready_receipt':source_ready_receipt,'record':record,'new':new}
                # Explicit restore alone extends the old journal, atomically
                # with its first immutable record. Open never performs DDL.
                self._upgrade_restore_journal()
                self._db.execute("INSERT INTO restores VALUES(?,?,?,'pending',NULL)",(record['session_id'],_json(value),_digest(value)))
                self._restore_rows()
        self._admitted=None;self._checkpoint('restore_intent_durable')

    def _restore_value(self,cur,control,session,retained,budget):
        self._restore_context(cur,control,retained,budget)
        with self._transaction(budget,read_only=True):
            matches=[r for r in self._restore_rows() if r[0]['record']['session_id']==str(session['session_id'])]
            if len(matches)!=1:raise tc.ServiceUnavailable()
            value,state,receipt=matches[0];record=value['record']
            if (str(control['restore_epoch'])!=record['target_epoch']
                    or str(session['source_epoch'])!=record['source_epoch']
                    or str(session['store_id'])!=self.declaration.retained_store_id
                    or session['source_checkpoint']!=record['source_checkpoint']
                    or session['upper_checkpoint']!=record['upper_checkpoint']
                    or session['source_ready_receipt']!=value['source_ready_receipt']):raise tc.ServiceUnavailable()
            committed,pending=self._state()
            if state=='pending' and (committed!=value['old'] or pending!=value['pending']):raise tc.ServiceUnavailable()
            if state=='complete':
                if pending is not None:raise tc.ServiceUnavailable()
                self._ordinary_restore_gate(committed,control)
            return value,state,receipt

    def restore_validate(self,cur,control,session,*,retained,budget):
        """Revalidate each bounded deletion group without advancing stores."""
        value,state,_=self._restore_value(cur,control,session,retained,budget)
        with self._transaction(budget,read_only=True):committed,_=self._state()
        expected=_public(committed) if state=='complete' else _public(value['source'])
        expected['epoch']=value['new']['epoch']
        allowed=(expected,) if state=='complete' else (expected,_public(value['new']))
        if self._pg(cur,control) not in allowed:raise tc.ServiceUnavailable()

    def restore_prepare(self,cur,control,session,*,retained,budget):
        value,state,_=self._restore_value(cur,control,session,retained,budget)
        if state=='complete':
            with self._transaction(budget,read_only=True):committed,_=self._state()
            if self._pg(cur,control)!=_public(committed):raise tc.ServiceUnavailable()
            return
        if control['mode'] not in ('reconciling','ready','exit_stayed'):raise tc.ServiceUnavailable()
        observed=self._pg(cur,control);source=_public(value['source']);source['epoch']=value['new']['epoch']
        if observed not in (source,_public(value['new'])):raise tc.ServiceUnavailable()
        target={k['key_id']:k for k in value['new']['keys']}
        old={k['key_id']:k for k in value['source']['keys']}
        cur.execute('SELECT DISTINCT purpose,key_id FROM spine.triage_command_binding_private WHERE tenant_id=%s',(self.declaration.tenant_id,))
        for purpose,key in cur.fetchall():
            if (purpose not in _enabled_purposes(self.declaration) or purpose!=_purpose(key) or key not in target or key not in old
                    or any(target[key][field]!=old[key][field] for field in ('material','created_at'))):raise tc.ServiceUnavailable()
        # Existing retained reconciliation owns every deletion. Only metadata
        # with no surviving binding can disappear here; no reference is purged.
        tenant=self.declaration.tenant_id
        cur.execute("UPDATE spine.triage_command_keys_private SET state='lookup' WHERE tenant_id=%s AND purpose=ANY(%s)",(tenant,sorted(_enabled_purposes(self.declaration))))
        for key in value['new']['keys']:
            cur.execute('INSERT INTO spine.triage_command_keys_private(tenant_id,purpose,key_id,state,inventory_revision,created_at,material_sha256) VALUES(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(tenant_id,purpose,key_id) DO UPDATE SET state=EXCLUDED.state,inventory_revision=EXCLUDED.inventory_revision,created_at=EXCLUDED.created_at,material_sha256=EXCLUDED.material_sha256',
                (tenant,_purpose(key['key_id']),key['key_id'],key['state'],key['revision'],_parse(key['created_at']),hashlib.sha256(bytes.fromhex(key['material'])).hexdigest() if _purpose(key['key_id'])!=tc.PURPOSE else None))
        cur.execute('DELETE FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=ANY(%s) AND NOT (key_id=ANY(%s))',(tenant,sorted(_enabled_purposes(self.declaration)),list(target)))
        cur.execute('UPDATE spine.triage_command_retention_control SET inventory_revision=%s WHERE tenant_id=%s',(value['new']['revision'],tenant))
        self._checkpoint('restore_keys_prepared')

    def restore_readback(self,cur,control,session,*,retained,budget):
        value,state,receipt=self._restore_value(cur,control,session,retained,budget)
        actual=tc._restore_ready_receipt(session)
        with self._transaction(budget,read_only=True):committed,_=self._state()
        expected=committed if state=='complete' else value['new']
        if (control['mode'] not in ('ready','exit_stayed') or tc._control_ready_receipt(control)!=actual
                or self._pg(cur,control)!=_public(expected)
                or (state=='complete' and receipt!=actual)):raise tc.ServiceUnavailable()
        return value,state,actual

    def restore_complete(self,cur,control,session,*,retained,budget):
        value,state,ready=self.restore_readback(cur,control,session,retained=retained,budget=budget)
        baseline=retained.lookup_baseline(self.declaration.tenant_id,ready['session_id'],ready['version'],remaining_ms=budget.remaining_ms())
        if (not baseline or not baseline['established'] or baseline['receipt'].operation_id!=ready['baseline_id']
                or baseline['receipt'].record_sha256!=ready['record_sha256']
                or baseline['payload']['target_epoch']!=value['new']['epoch']):raise tc.ServiceUnavailable()
        retained.traffic_guard(self.declaration.tenant_id,value['new']['epoch'],
            remaining_ms=budget.remaining_ms(),local_receipt=ready)
        if state=='complete':return
        with self._transaction(budget):
            committed,pending=self._state()
            if committed!=value['old'] or pending!=value['pending']:raise tc.ServiceUnavailable()
            self._db.execute('UPDATE inventory SET payload=?,digest=? WHERE singleton=1',(_json(value['new']),_digest(value['new'])))
            if pending is not None:
                # Preserve uncertainty about the original epoch. This separate
                # state names only the actual target-epoch effect and is valid
                # solely with this immutable completed restore record.
                self._db.execute("UPDATE transitions SET state='restored' WHERE intent_id=? AND state='pending'",(pending['intent_id'],))
            self._db.execute("UPDATE restores SET state='complete',receipt=? WHERE session_id=? AND state='pending'",(_json(ready),ready['session_id']))
            self._state()
        self._checkpoint('restore_inventory_committed')

    def reconcile_lifecycle(self,conn,*,tenant_id,retained,budget):
        if tenant_id!=self.declaration.tenant_id or retained is not self.retained:raise tc.ServiceUnavailable()
        return self._reconcile(conn,budget=budget)


    def _entry(self,conn,budget,*,genesis=False):
        raw=conn.cursor()
        try:
            raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
            cur=tc._BudgetCursor(raw,budget,tc._BudgetConnection(conn,budget))
            tenant=self.declaration.tenant_id
            cur.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
            # The tenant row serializes concurrent genesis while no control row
            # exists. Ordinary transitions use only the existing control fence.
            if genesis:
                cur.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR UPDATE',(tenant,))
                if cur.fetchone()!=(True,):raise tc.ServiceUnavailable()
            cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x',(tenant,))
            control=tc._row(cur)
            if control is not None and (not control['synthetic'] or control['mode']!='ready'
                    or (genesis and str(control['restore_epoch'])!=self.declaration.genesis_epoch)
                    or control['settings_sha256']!=tc.SETTINGS_RECORD_SHA256):raise tc.ServiceUnavailable()
            if not genesis and control is None:raise tc.ServiceUnavailable()
            self._schema_owner(cur)
            return cur,control
        except Exception:raw.close();raise

    def _schema_owner(self,cur):
        cur.execute("SELECT set_config('search_path','pg_catalog',true)")
        cur.execute("SELECT file_sha256 FROM spine.schema_migrations WHERE version='0133'")
        if cur.fetchone()!=(SCHEMA_SHA256,):raise tc.ServiceUnavailable()
        cur.execute("SELECT file_sha256 FROM spine.schema_migrations WHERE version='0138'")
        if cur.fetchone()!=(HOLDS_SCHEMA_SHA256,):raise tc.ServiceUnavailable()
        if self.declaration.holds_initial_key_id is not None:
            from packages.spine.triage.holds_commands import POLICY_REF,POLICY_SHA256
            cur.execute('SELECT policy_ref,record_sha256 FROM spine.holds_command_policy_private WHERE tenant_id=%s',(self.declaration.tenant_id,))
            policy=cur.fetchone()
            # Genesis has no policy until _apply; all non-genesis paths check it
            # at their family admission or full inventory confirmation.
            if policy is not None and tuple(policy)!=(POLICY_REF,POLICY_SHA256):raise tc.ServiceUnavailable()
        cur.execute('SELECT active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s FOR SHARE',
            (self.declaration.tenant_id,self.declaration.owner_operator_id))
        if cur.fetchone()!=(True,):raise tc.ServiceUnavailable()
        cur.execute("SELECT c.relname,c.relrowsecurity,c.relforcerowsecurity FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relname=ANY(%s) AND c.relkind='r' ORDER BY c.relname",(list(TABLES),))
        if cur.fetchall()!=[(name,True,True) for name in sorted(TABLES)]:raise tc.ServiceUnavailable()
        cur.execute("SELECT tablename,policyname,qual,with_check,roles,cmd,permissive FROM pg_catalog.pg_policies WHERE schemaname='spine' AND tablename=ANY(%s) ORDER BY tablename,policyname",(list(TABLES),))
        expected=[(name,'tenant_isolation','(tenant_id = spine.current_tenant())','(tenant_id = spine.current_tenant())',['public'],'ALL','PERMISSIVE') for name in sorted(TABLES)]
        if cur.fetchall()!=expected:raise tc.ServiceUnavailable()
        cur.execute("SELECT EXISTS(SELECT 1 FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace CROSS JOIN (VALUES('spine_console_reader'),('spine_console_owner')) r(role_name) CROSS JOIN (VALUES('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER')) p(privilege_name) WHERE n.nspname='spine' AND c.relname=ANY(%s) AND has_table_privilege(r.role_name,c.oid,p.privilege_name))",(list(TABLES),))
        if cur.fetchone()!=(False,):raise tc.ServiceUnavailable()
        cur.execute("SELECT c.relname,i.indisunique,i.indisvalid,pg_get_indexdef(i.indexrelid,1,true),pg_get_indexdef(i.indexrelid,2,true),pg_get_expr(i.indpred,i.indrelid) FROM pg_catalog.pg_index i JOIN pg_catalog.pg_class x ON x.oid=i.indexrelid JOIN pg_catalog.pg_class c ON c.oid=i.indrelid JOIN pg_catalog.pg_namespace n ON n.oid=x.relnamespace WHERE n.nspname='spine' AND x.relname='tc_one_current_key'")
        if cur.fetchone()!=('triage_command_keys_private',True,True,'tenant_id','purpose',"(state = 'current'::text)"):raise tc.ServiceUnavailable()
        cur.execute("SELECT p.proname,p.prosrc,l.lanname,p.prosecdef,p.pronargs,p.prorettype::regtype::text FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid=p.pronamespace JOIN pg_catalog.pg_language l ON l.oid=p.prolang WHERE n.nspname='spine' AND p.proname=ANY(%s) ORDER BY p.proname",(['hc_typed_consistent','tc_no_update','tc_slot_consistent'],))
        functions={name:(hashlib.sha256(body.encode('utf-8')).hexdigest(),language,security,argc,returns)
                   for name,body,language,security,argc,returns in cur.fetchall()}
        if functions!=FUNCTION_GUARDS:raise tc.ServiceUnavailable()
        cur.execute("SELECT c.relname,t.tgname,p.proname,t.tgtype,t.tgenabled,t.tgdeferrable,t.tginitdeferred FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace JOIN pg_catalog.pg_proc p ON p.oid=t.tgfoid WHERE n.nspname='spine' AND c.relname=ANY(%s) AND NOT t.tgisinternal AND p.pronamespace='spine'::regnamespace ORDER BY c.relname,t.tgname",(list(TABLES),))
        if cur.fetchall()!=TRIGGER_GUARDS:raise tc.ServiceUnavailable()
        cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_catalog.pg_constraint WHERE conrelid='spine.triage_command_binding_private'::regclass AND contype='f' AND confrelid='spine.triage_command_keys_private'::regclass")
        if cur.fetchall()!=[('FOREIGN KEY (tenant_id, purpose, key_id) REFERENCES spine.triage_command_keys_private(tenant_id, purpose, key_id)',)]:raise tc.ServiceUnavailable()

    def _pg(self,cur,control):
        if control is None:return None
        cur.execute('SELECT purpose,key_id,state,inventory_revision,created_at,material_sha256 FROM spine.triage_command_keys_private WHERE tenant_id=%s ORDER BY key_id',
            (self.declaration.tenant_id,))
        rows=cur.fetchall()
        if any(row[0] not in _enabled_purposes(self.declaration) or row[0]!=_purpose(row[1]) for row in rows):raise tc.ServiceUnavailable()
        return {'epoch':str(control['restore_epoch']),'revision':control['inventory_revision'],
            'settings':control['settings_sha256'],'keys':[
                {'key_id':key,'state':state,'revision':revision,'created_at':_stamp(created),
                 **({'material_sha256':material_digest} if purpose!=tc.PURPOSE else {})}
                for purpose,key,state,revision,created,material_digest in rows]}

    def _guard(self,control,budget):
        if self.retained is None or self.retained.store_id!=self.declaration.retained_store_id:
            raise tc.ServiceUnavailable()
        with self._transaction(budget,read_only=True):
            committed,pending=self._state()
            inventory=committed if committed is not None else pending['new']
            self._ordinary_restore_gate(inventory,control)
        self.retained.traffic_guard(self.declaration.tenant_id,str(control['restore_epoch']),
            remaining_ms=budget.remaining_ms(),local_receipt=tc._control_ready_receipt(control))

    def _check_transition(self,cur,intent):
        old=intent['old'];new=intent['new'];key_id=intent['key_id']
        if intent['kind']=='genesis':
            if old is not None or new['revision']!=1:raise tc.ServiceUnavailable()
            if not new['keys']:raise tc.ServiceUnavailable()
            observed=_parse(new['keys'][0]['created_at'])
            if new['keys']!=_genesis_keys(self.declaration,observed):raise tc.ServiceUnavailable()
            return
        expected=json.loads(_json(old));expected['revision']+=1
        keys=expected['keys']
        if intent['kind']=='rotate':
            current=[k for k in keys if k['state']=='current' and _purpose(k['key_id'])==_purpose(key_id)]
            added=[k for k in new['keys'] if k['key_id']==key_id]
            if len(current)!=1 or len(added)!=1 or any(k['key_id']==key_id for k in keys):raise tc.ServiceUnavailable()
            due=_parse(current[0]['created_at'])+timedelta(seconds=tc.SETTINGS['TC-KEY'][1])
            if tc._now(cur)<due or _parse(added[0]['created_at'])<due:raise tc.ServiceUnavailable()
            current[0]['state']='lookup';current[0]['revision']=expected['revision']
            if added[0]['state']!='current' or added[0]['revision']!=expected['revision']:raise tc.ServiceUnavailable()
            keys.append(added[0]);keys.sort(key=lambda k:k['key_id'])
        elif intent['kind']=='retire':
            removed=[k for k in keys if k['key_id']==key_id]
            if len(removed)!=1 or removed[0]['state']!='lookup':raise tc.ServiceUnavailable()
            # Deliberately ALL retained rows, including hidden and expired ones.
            cur.execute('SELECT EXISTS(SELECT 1 FROM spine.triage_command_binding_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s)',
                (self.declaration.tenant_id,_purpose(key_id),key_id))
            if cur.fetchone()[0]:raise tc.ServiceUnavailable()
            expected['keys']=[k for k in keys if k['key_id']!=key_id]
        else:raise tc.ServiceUnavailable()
        if expected!=new:raise tc.ServiceUnavailable()

    def _apply(self,cur,intent):
        tenant=self.declaration.tenant_id;new=intent['new'];revision=new['revision']
        if intent['kind']=='genesis':
            cur.execute("INSERT INTO spine.triage_command_retention_control(tenant_id,restore_epoch,mode,inventory_revision,settings_sha256) VALUES(%s,%s,'ready',1,%s)",
                (tenant,new['epoch'],tc.SETTINGS_RECORD_SHA256))
            added=new['keys']
            if self.declaration.holds_initial_key_id is not None:
                from packages.spine.triage.holds_commands import POLICY_REF,POLICY_SHA256
                cur.execute('INSERT INTO spine.holds_command_policy_private VALUES(%s,%s,%s)',(tenant,POLICY_REF,POLICY_SHA256))
        elif intent['kind']=='rotate':
            cur.execute("UPDATE spine.triage_command_keys_private SET state='lookup',inventory_revision=%s WHERE tenant_id=%s AND purpose=%s AND state='current'",(revision,tenant,_purpose(intent['key_id'])))
            if cur.rowcount!=1:raise tc.ServiceUnavailable()
            added=[next(k for k in new['keys'] if k['key_id']==intent['key_id'])]
        else:
            cur.execute("DELETE FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s AND state='lookup'",(tenant,_purpose(intent['key_id']),intent['key_id']))
            if cur.rowcount!=1:raise tc.ServiceUnavailable()
            added=[]
        for key in added:
            cur.execute('INSERT INTO spine.triage_command_keys_private(tenant_id,purpose,key_id,state,inventory_revision,created_at,material_sha256) VALUES(%s,%s,%s,%s,%s,%s,%s)',
                (tenant,_purpose(key['key_id']),key['key_id'],key['state'],key['revision'],_parse(key['created_at']),hashlib.sha256(bytes.fromhex(key['material'])).hexdigest() if _purpose(key['key_id'])!=tc.PURPOSE else None))
        if intent['kind']!='genesis':
            cur.execute('UPDATE spine.triage_command_retention_control SET inventory_revision=%s WHERE tenant_id=%s AND inventory_revision=%s',
                (revision,tenant,intent['old']['revision']))
            if cur.rowcount!=1:raise tc.ServiceUnavailable()

    def reconcile(self,conn,*,budget=None):
        """Explicit exact-state admission; never repair absent stores or restore."""
        self._reconcile(conn,budget=budget)
        return self

    def _reconcile(self,conn,*,budget=None):
        budget=budget or tc.Budget.start();tc._outer_idle(conn);self._admitted=None
        completed=0
        try:
            applied=False
            with conn.transaction():
                cur,control=self._entry(conn,budget)
                try:
                    self._guard(control,budget)
                    with self._transaction(budget):committed,intent=self._state()
                    observed=self._pg(cur,control)
                    if intent is None:
                        if observed!=_public(committed):raise tc.ServiceUnavailable()
                        admitted=_digest(committed)
                    elif observed==_public(intent['new']):
                        self._finish(intent,budget);admitted=_digest(intent['new'])
                        completed=1
                    elif intent['kind']!='genesis' and observed==_public(intent['old']):
                        self._check_transition(cur,intent)
                        self._apply(cur,intent);applied=True
                        self._checkpoint('pg_before_commit')
                    else:raise tc.ServiceUnavailable()
                    budget.remaining_ms()
                finally:cur.raw.close()
            if applied:
                self._checkpoint('pg_committed')
                # New fence and committed readback, never a pre-commit snapshot.
                self._confirm(conn,intent,budget)
                return 1
            budget.remaining_ms();self._admitted=admitted
            return completed
        except Exception:
            self._admitted=None;raise tc.ServiceUnavailable() from None

    def _confirm(self,conn,intent,budget):
        admitted=None
        with conn.transaction():
            cur,control=self._entry(conn,budget)
            try:
                self._guard(control,budget)
                if self._pg(cur,control)!=_public(intent['new']):raise tc.ServiceUnavailable()
                with self._transaction(budget):committed,pending=self._state()
                if pending==intent:self._finish(intent,budget)
                elif pending is not None or committed!=intent['new']:raise tc.ServiceUnavailable()
                admitted=_digest(intent['new']);budget.remaining_ms()
            finally:cur.raw.close()
        budget.remaining_ms();self._admitted=admitted
        return self

    def rotate_or_retire(self,conn,*,tenant_id,new_key_id=None,synthetic_bytes=None,
                         retire_key_id=None,retained=None,budget=None):
        budget=budget or tc.Budget.start();tc._outer_idle(conn)
        if tenant_id!=self.declaration.tenant_id or retained is not self.retained:raise tc.ServiceUnavailable()
        if (new_key_id is None)==(retire_key_id is None):raise tc.ServiceUnavailable()
        if new_key_id is not None:
            _material(new_key_id,synthetic_bytes)
            if _purpose(new_key_id) not in _enabled_purposes(self.declaration):raise tc.ServiceUnavailable()
        elif _purpose(retire_key_id) not in _enabled_purposes(self.declaration):raise tc.ServiceUnavailable()
        try:
            with conn.transaction():
                cur,control=self._entry(conn,budget)
                try:
                    self._guard(control,budget)
                    with self._transaction(budget):committed,pending=self._state()
                    if pending is not None or committed is None or self._admitted!=_digest(committed):raise tc.ServiceUnavailable()
                    if self._pg(cur,control)!=_public(committed):raise tc.ServiceUnavailable()
                    new=json.loads(_json(committed));new['revision']+=1
                    if new_key_id is not None:
                        if any(k['key_id']==new_key_id for k in new['keys']):raise tc.ServiceUnavailable()
                        for key in new['keys']:
                            if key['state']=='current' and _purpose(key['key_id'])==_purpose(new_key_id):key['state']='lookup';key['revision']=new['revision']
                        new['keys'].append({'key_id':new_key_id,'state':'current','revision':new['revision'],
                            'created_at':_stamp(tc._now(cur)),'material':synthetic_bytes.hex()})
                        new['keys'].sort(key=lambda k:k['key_id'])
                    else:new['keys']=[k for k in new['keys'] if k['key_id']!=retire_key_id]
                    intent={'intent_id':str(uuid.uuid4()),'kind':'rotate' if new_key_id is not None else 'retire',
                        'old':committed,'new':new,'key_id':new_key_id if new_key_id is not None else retire_key_id}
                    self._check_transition(cur,intent)
                    self._persist_intent(intent,budget)
                    self._admitted=None
                    self._apply(cur,intent)
                    self._checkpoint('pg_before_commit');budget.remaining_ms()
                finally:cur.raw.close()
            self._checkpoint('pg_committed')
            self._confirm(conn,intent,budget)
        except Exception:
            # The durable intention survives both real rollback and unknown
            # outer commit. No in-memory rollback or replacement is attempted.
            self._admitted=None;raise tc.ServiceUnavailable() from None


def _public(snapshot):
    if snapshot is None:return None
    result=json.loads(_json(snapshot))
    for key in result['keys']:
        material=key.pop('material')
        if _purpose(key['key_id'])!=tc.PURPOSE:key['material_sha256']=hashlib.sha256(bytes.fromhex(material)).hexdigest()
    return result


def _path_identity(path):
    try:
        value=Path(path).stat()
        if not Path(path).is_file():raise tc.ServiceUnavailable()
        return value.st_dev,value.st_ino
    except Exception:raise tc.ServiceUnavailable() from None


def _sync_directory(path,budget):
    budget.remaining_ms();_sync_store_directory(path)
    budget.remaining_ms()


def genesis(conn,*,declaration,key_path,retained_path,budget=None):
    """Explicit synthetic setup only; an existing deployment is never recreated.

    A one-file partial is preserved and refused. With both stores, retry only
    the exact durable genesis intention. Ordinary open never calls this method.
    """
    budget=budget or tc.Budget.start();tc._outer_idle(conn)
    identity=declaration.encoded(key_path,retained_path)
    key_path=Path(identity['key_path']);retained_path=Path(identity['retained_path'])
    obj=None;child_pending=False;pg_original=None;pg_cleanup_failures=[]
    try:
        # A provisional object supplies DB checks without opening/creating files.
        probe=FictionalCommandInstallation.__new__(FictionalCommandInstallation)
        probe.declaration=declaration
        with conn.transaction():
            cur,control=probe._entry(conn,budget,genesis=True)
            try:
                exists=(key_path.exists(),retained_path.exists())
                if exists[0]!=exists[1]:raise tc.ServiceUnavailable()
                if exists==(False,False):
                    if control is not None:raise tc.ServiceUnavailable()
                    _no_history(cur,declaration.tenant_id)
                    child_pending=True
                    obj=FictionalCommandInstallation._connect(declaration=declaration,
                        key_path=key_path,retained_path=retained_path,budget=budget,create=True)
                    child_pending=False
                    snapshot={'epoch':declaration.genesis_epoch,'revision':1,
                        'settings':tc.SETTINGS_RECORD_SHA256,'keys':_genesis_keys(declaration,tc._now(cur))}
                    intent={'intent_id':str(uuid.uuid4()),'kind':'genesis','old':None,
                        'new':snapshot,'key_id':declaration.initial_key_id}
                    obj._persist_intent(intent,budget)
                    left=budget.remaining_ms();child_pending=True
                    obj.retained=FictionalRetainedAccounting.create_new(retained_path,
                        store_id=declaration.retained_store_id,remaining_ms=left)
                    child_pending=False
                else:
                    child_pending=True
                    obj=FictionalCommandInstallation.open_existing(declaration=declaration,
                        key_path=key_path,retained_path=retained_path,budget=budget)
                    child_pending=False
                    with obj._transaction(budget):committed,intent=obj._state()
                    if intent is None:
                        if control is None or obj._pg(cur,control)!=_public(committed):raise tc.ServiceUnavailable()
                        obj._guard(control,budget)
                        # Existing ready inventory is compared; no ready row is written.
                        admitted=_digest(committed)
                    elif intent['kind']!='genesis':raise tc.ServiceUnavailable()
                if intent is not None:
                    obj._check_transition(cur,intent)
                    if control is None:
                        _no_history(cur,declaration.tenant_id)
                        obj.retained.admit_baseline(tenant=declaration.tenant_id,
                            epoch=declaration.genesis_epoch,checkpoint=0,active_safety_state=[],
                            remaining_ms=budget.remaining_ms())
                        obj._checkpoint('retained_baseline')
                        obj.retained.traffic_guard(declaration.tenant_id,declaration.genesis_epoch,
                            remaining_ms=budget.remaining_ms(),local_receipt=None)
                        obj._apply(cur,intent)
                        obj._checkpoint('pg_before_commit')
                    elif obj._pg(cur,control)!=_public(intent['new']):raise tc.ServiceUnavailable()
                    else:obj._guard(control,budget)
                budget.remaining_ms()
            except BaseException as failure:
                pg_original=failure;raise
            finally:
                try:cur.raw.close()
                except BaseException as failure:
                    pg_cleanup_failures.append(('close_genesis_cursor',failure))
                    if pg_original is None:pg_original=failure
                    raise
        obj._checkpoint('pg_committed')
        if intent is not None:return obj._confirm(conn,intent,budget)
        budget.remaining_ms();obj._admitted=admitted;return obj
    except BaseException as failure:
        original=pg_original if pg_original is not None else failure
        if failure is not original and all(failure is not item[1] for item in pg_cleanup_failures):
            pg_cleanup_failures.append(('postgres_unwind',failure))
        _failed_acquisition(original,obj,child_pending=child_pending,failures=pg_cleanup_failures)


def _no_history(cur,tenant):
    # Exact closed migration table set; no visible/expiry filter. This can prove
    # current absence, not recover erased stores/history. Installation operators
    # must explicitly attest that this is fresh genesis, never a restore.
    for table in TABLES:
        cur.execute('SELECT EXISTS(SELECT 1 FROM spine.'+table+' WHERE tenant_id=%s)',(tenant,))
        if cur.fetchone()[0]:raise tc.ServiceUnavailable()
    cur.execute("SELECT EXISTS(SELECT 1 FROM spine.retention_clocks WHERE tenant_id=%s AND data_class LIKE %s)",(tenant,'triage_command_%'))
    if cur.fetchone()[0]:raise tc.ServiceUnavailable()
    for table in ('event_staging','events'):
        cur.execute("SELECT EXISTS(SELECT 1 FROM spine."+table+" WHERE tenant_id=%s AND payload ? 'operator_command_id')",(tenant,))
        if cur.fetchone()[0]:raise tc.ServiceUnavailable()
    cur.execute("SELECT EXISTS(SELECT 1 FROM spine.staging_quarantine WHERE tenant_id=%s AND staging_row->'payload' ? 'operator_command_id')",(tenant,))
    if cur.fetchone()[0]:raise tc.ServiceUnavailable()
