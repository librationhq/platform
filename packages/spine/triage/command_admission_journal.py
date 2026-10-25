"""Canonical SAME-K intention/applied-head storage. STATIC successor, ALL UNRUN.

K metadata is NEVER admission/readiness. The trusted resolver still owes actual
P fence/drain/declaration/R coverage, W2-W4 committed readback and W6-W7 ready
join. Closed readback DATA below is checked, not magically certified as a commit.
No runtime imports this module. No old private extension is upgraded implicitly.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from contextlib import contextmanager
from functools import wraps
from datetime import timedelta
import hashlib
import json
import re
from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import (
    FictionalCommandInstallation, _digest, _json, _parse, _stamp,
)
from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting, _failed_acquisition
from packages.spine.triage.holds_reservations import IssuanceGeneration, ReservationUnavailable, PURPOSE, PROTOCOL
from packages.spine.triage.holds_admission import FICTIONAL_CLASS, OPERATOR_CLASS

FORMAT = 'holds-admission-transition/v1'
_BASE = {'identity','inventory','transitions'}
_TABLE = 'admission_transitions_v1'
_HEAD = 'admission_current_v1'
_TABLE_SQL = '''CREATE TABLE admission_transitions_v1(
 transition_id TEXT PRIMARY KEY, installation_digest TEXT NOT NULL,
 selection TEXT NOT NULL, predecessor_digest TEXT NOT NULL UNIQUE,
 target_generation TEXT NOT NULL UNIQUE, payload TEXT NOT NULL,
 digest TEXT NOT NULL UNIQUE, old_inventory TEXT NOT NULL, new_inventory TEXT NOT NULL,
 applied_payload TEXT, applied_digest TEXT UNIQUE, target_head_digest TEXT UNIQUE,
 pending INTEGER UNIQUE CHECK(pending=1 OR pending IS NULL),
 CHECK((pending IS 1 AND applied_payload IS NULL AND applied_digest IS NULL AND target_head_digest IS NULL)
 OR (pending IS NULL AND applied_payload IS NOT NULL AND applied_digest IS NOT NULL AND target_head_digest IS NOT NULL)),
 UNIQUE(installation_digest,selection))'''
_HEAD_SQL = '''CREATE TABLE admission_current_v1(
 singleton INTEGER PRIMARY KEY CHECK(singleton=1), transition_id TEXT NOT NULL UNIQUE,
 payload TEXT NOT NULL, digest TEXT NOT NULL UNIQUE, applied_digest TEXT NOT NULL UNIQUE,
 FOREIGN KEY(transition_id) REFERENCES admission_transitions_v1(transition_id),
 FOREIGN KEY(digest) REFERENCES admission_transitions_v1(target_head_digest),
 FOREIGN KEY(applied_digest) REFERENCES admission_transitions_v1(applied_digest))'''
_ALLOC_TABLE = 'admission_generation_allocation_v1'
_ALLOC_SQL = '''CREATE TABLE admission_generation_allocation_v1(
 singleton INTEGER PRIMARY KEY CHECK(singleton=1),
 root TEXT NOT NULL, root_digest TEXT NOT NULL,
 payload TEXT NOT NULL, digest TEXT NOT NULL)'''
_ALLOC_FORMAT = 'holds-admission-generation-allocation/v1'
_ALLOC_ROOT = 'holds-admission-generation-allocation-root/v1'
_ALLOC_PLAN = 'holds-admission-generation-plan/v1'
_ALLOC_MAX = (1 << 122) - 1
_ALLOC_USER_VERSION = 1212237617  # HAG1; part of the new closed storage format
_ALLOC_PLAN_FIELDS = {'format','installation_identity_digest','expected_head_digest',
    'expected_generation_id','expected_generation_digest','expected_frontier_digest',
    'next_serial','generation_id'}

_COLUMNS = 'transition_id,installation_digest,selection,predecessor_digest,target_generation,payload,digest,old_inventory,new_inventory,applied_payload,applied_digest,target_head_digest,pending'
_PURPOSES = (tc.PURPOSE, 'holds-command-binding/v1', PURPOSE)
_PREFIXES = ('TEST_ONLY_TRIAGE_BINDING_', 'TEST_ONLY_HOLDS_BINDING_', 'TEST_ONLY_HOLDS_RESERVATION_')
_PROFILE = {'format','generation','provider_kind','provider_identity_digest','admission_policy_digest','classes','storage_purposes','request_purposes','reservation_protocol'}
_FIELDS = {'format','kind','transition_id','tenant_id','installation_id','installation_identity_digest','retained_store_id','old_head_digest','old_profile','new_profile','old_profile_digest','new_profile_digest','old_inventory','new_inventory','old_generation','target_generation_plan','old_anchor_basis','new_anchor_basis','lineage','added_keys','token_key_selection'}


def _refuse(): raise tc.ServiceUnavailable()

def canonical_bytes(value): return _json(value).encode('utf-8')

def canonical_digest(value): return hashlib.sha256(canonical_bytes(value)).hexdigest()

def _hash(value):
    if type(value) is not str or re.fullmatch('[0-9a-f]{64}',value) is None: _refuse()
    return value

def _uuid(value):
    try: valid=type(value) is str and tc.canonical_uuid(value)==value
    except (ValueError,TypeError,tc.InvalidInput): valid=False
    if not valid: _refuse()
    return value

def _integer(value,minimum=0):
    if type(value) is not int or value<minimum: _refuse()
    return value

def _closed(value,fields):
    if type(value) is not dict or set(value)!=fields: _refuse()

def _same_json(left,right):
    try: return _json(left)==_json(right)
    except (TypeError,ValueError,OverflowError): _refuse()

def _time(value):
    try: result=_parse(value)
    except (ValueError,TypeError,OverflowError): _refuse()
    return result

def _purpose(key_id):
    if type(key_id) is not str: _refuse()
    for prefix,purpose in zip(_PREFIXES,_PURPOSES):
        if key_id.startswith(prefix) and len(key_id)>len(prefix): return purpose
    _refuse()

def _profile(value):
    _closed(value,_PROFILE);_integer(value['generation'])
    if value['format']!='holds-admission-declaration/v1': _refuse()
    for field in ('provider_identity_digest','admission_policy_digest'): _hash(value[field])
    for field in ('classes','storage_purposes','request_purposes'):
        items=value[field]
        if type(items) is not list or not items or any(type(x) is not str for x in items) or items!=sorted(set(items)): _refuse()
    if not set(value['classes'])<={FICTIONAL_CLASS,OPERATOR_CLASS}: _refuse()
    if not set(value['request_purposes'])<=set(value['storage_purposes'])<=set(_PURPOSES): _refuse()
    if value['generation']==0:
        if (value['provider_kind']!='legacy-fictional/v1' or value['classes']!=[FICTIONAL_CLASS]
                or value['reservation_protocol'] is not None or PURPOSE in value['storage_purposes']): _refuse()
    elif (value['provider_kind']!='test-only-owned/v1' or value['reservation_protocol']!=PROTOCOL
            or not {PURPOSE,'holds-command-binding/v1'}<=set(value['request_purposes'])): _refuse()
    return value

def _snapshot(value):
    _closed(value,{'epoch','revision','settings','keys'});_uuid(value['epoch']);_integer(value['revision'],1);_hash(value['settings'])
    keys=value['keys']
    if type(keys) is not list or not keys or any(type(k) is not dict for k in keys): _refuse()
    if keys!=sorted(keys,key=lambda k:k.get('key_id','')): _refuse()
    ids=set();material={};current={}
    for key in keys:
        _closed(key,{'key_id','state','revision','created_at','material'})
        purpose=_purpose(key['key_id']);_time(key['created_at']);_integer(key['revision'],1)
        if key['revision']>value['revision'] or key['key_id'] in ids or key['state'] not in ('current','lookup'): _refuse()
        if type(key['material']) is not str or re.fullmatch('[0-9a-f]{64}',key['material']) is None: _refuse()
        ids.add(key['key_id']);material.setdefault(purpose,set()).add(key['material'])
        current[purpose]=current.get(purpose,0)+(key['state']=='current')
    if any(n!=1 for n in current.values()): _refuse()
    purposes=list(material)
    for n,purpose in enumerate(purposes):
        if any(material[purpose]&material[other] for other in purposes[n+1:]): _refuse()
    return value

def public_inventory(snapshot):
    _snapshot(snapshot)
    return {k:snapshot[k] for k in ('epoch','revision','settings')}|{'keys':[
        {k:key[k] for k in ('key_id','state','revision','created_at')}|{'purpose':_purpose(key['key_id']),
        'material_sha256':hashlib.sha256(bytes.fromhex(key['material'])).hexdigest()} for key in snapshot['keys']]}

def _public(value):
    _closed(value,{'epoch','revision','settings','keys'});_uuid(value['epoch']);_integer(value['revision'],1);_hash(value['settings'])
    if type(value['keys']) is not list or not value['keys']: _refuse()
    ids=[]
    for key in value['keys']:
        _closed(key,{'key_id','state','revision','created_at','purpose','material_sha256'})
        if key['purpose']!=_purpose(key['key_id']) or key['state'] not in ('current','lookup'): _refuse()
        _integer(key['revision'],1);_time(key['created_at']);_hash(key['material_sha256']);ids.append(key['key_id'])
        if key['revision']>value['revision']: _refuse()
    if ids!=sorted(set(ids)): _refuse()
    current={purpose:sum(k['state']=='current' for k in value['keys'] if k['purpose']==purpose) for purpose in {k['purpose'] for k in value['keys']}}
    if any(n!=1 for n in current.values()): _refuse()
    purposes=list(current)
    for index,purpose in enumerate(purposes):
        fingerprints={k['material_sha256'] for k in value['keys'] if k['purpose']==purpose}
        if any(fingerprints&{k['material_sha256'] for k in value['keys'] if k['purpose']==other} for other in purposes[index+1:]): _refuse()
    return value

def legacy_declaration(owner,inventory):
    """Derived legacy selection only; no invented old profile A or generation G."""
    owner._snapshot_valid(inventory)
    purposes=sorted({_purpose(k['key_id']) for k in inventory['keys']})
    return {'format':'holds-admission-declaration/v1','generation':0,'provider_kind':'legacy-fictional/v1',
        'provider_identity_digest':_digest({'legacy_identity':_digest(owner._identity)}),
        'admission_policy_digest':_digest({'legacy_identity':_digest(owner._identity),'settings':inventory['settings']}),
        'classes':[FICTIONAL_CLASS],'storage_purposes':purposes,'request_purposes':purposes,'reservation_protocol':None}

def legacy_head_digest(identity_digest,inventory):
    return _digest({'format':'holds-admission-legacy-head/v1','identity':_hash(identity_digest),'inventory':_public(inventory)})

def anchor_basis(identity_digest,profile,inventory,source_ready_digest,transition_id):
    """Stable basis ONLY, not the future K/R/P readiness envelope."""
    return {'format':'holds-admission-anchor-basis/v1','installation_identity_digest':_hash(identity_digest),
        'profile_digest':_digest(_profile(profile)),'profile_generation':profile['generation'],
        'initial_inventory_digest':_digest(_public(inventory)),'initial_revision':inventory['revision'],
        'initial_restore_epoch':inventory['epoch'],'source_ready_digest':_hash(source_ready_digest),
        'transition_id':_uuid(transition_id)}

def _basis(value):
    _closed(value,{'format','installation_identity_digest','profile_digest','profile_generation','initial_inventory_digest','initial_revision','initial_restore_epoch','source_ready_digest','transition_id'})
    if value['format']!='holds-admission-anchor-basis/v1': _refuse()
    for name in ('installation_identity_digest','profile_digest','initial_inventory_digest','source_ready_digest'): _hash(value[name])
    _integer(value['profile_generation'],1);_integer(value['initial_revision'],1)
    _uuid(value['initial_restore_epoch']);_uuid(value['transition_id']);return value

def generation_wire(generation):
    if type(generation) is not IssuanceGeneration: _refuse()
    value=asdict(generation)
    for field in ('activated_at','hard_not_after'): value[field]=_stamp(value[field])
    return value

def _generation(value):
    _closed(value,set(IssuanceGeneration.__dataclass_fields__))
    try:
        result=IssuanceGeneration(**(value|{'activated_at':_time(value['activated_at']),'hard_not_after':_time(value['hard_not_after'])}))
    except (ReservationUnavailable,ValueError,TypeError,OverflowError): _refuse()
    if generation_wire(result)!=value: _refuse()
    return value

def _inventory_change(old,new,kind):
    _public(old);_public(new)
    if old['epoch']!=new['epoch'] or old['settings']!=new['settings']: _refuse()
    oldkeys={k['key_id']:k for k in old['keys']};newkeys={k['key_id']:k for k in new['keys']}
    if not oldkeys.keys()<=newkeys.keys(): _refuse()
    additions=[k for k in new['keys'] if k['key_id'] not in oldkeys]
    for key_id,key in oldkeys.items():
        target=newkeys[key_id]
        if target==key: continue
        if key['purpose']!=PURPOSE or key['state']!='current' or target!=key|{'state':'lookup'}: _refuse()
    if new==old: return []
    if new['revision']!=old['revision']+1: _refuse()
    for key in additions:
        if key['state']!='current' or key['revision']!=new['revision']: _refuse()
        if kind=='issuance-renewal' and key['purpose']!=PURPOSE: _refuse()
        if any(k['purpose']==key['purpose'] and k['state']=='current' for k in old['keys']):
            if key['purpose']!=PURPOSE: _refuse()
            prior=next(k for k in old['keys'] if k['purpose']==PURPOSE and k['state']=='current')
            if _time(key['created_at'])<_time(prior['created_at'])+timedelta(seconds=tc.SETTINGS['TC-KEY'][1]): _refuse()
    if not additions: _refuse()
    return [{k:key[k] for k in ('key_id','purpose','material_sha256')} for key in additions]


def _validate_intention(v):
    _closed(v,_FIELDS)
    if v['format']!=FORMAT or v['kind'] not in ('profile-change','issuance-renewal'): _refuse()
    for field in ('transition_id','tenant_id','installation_id','retained_store_id'): _uuid(v[field])
    _hash(v['installation_identity_digest']);_hash(v['old_head_digest'])
    old=_profile(v['old_profile']);new=_profile(v['new_profile'])
    if v['old_profile_digest']!=_digest(old) or v['new_profile_digest']!=_digest(new): _refuse()
    _closed(v['lineage'],{'settings_sha256','restore_epoch','source_ready_digest','retained_checkpoint','safety_revision','predecessor_transition_digest'})
    lineage=v['lineage'];_hash(lineage['settings_sha256']);_uuid(lineage['restore_epoch']);_hash(lineage['source_ready_digest'])
    _integer(lineage['retained_checkpoint']);_integer(lineage['safety_revision'])
    if lineage['predecessor_transition_digest'] is not None: _hash(lineage['predecessor_transition_digest'])
    for field,profile in (('old_inventory',old),('new_inventory',new)):
        inv=_public(v[field])
        if (inv['settings']!=lineage['settings_sha256'] or inv['epoch']!=lineage['restore_epoch']
                or {k['purpose'] for k in inv['keys']}!=set(profile['storage_purposes'])): _refuse()
    if v['kind']=='profile-change':
        if new['generation']!=old['generation']+1 or v['old_profile_digest']==v['new_profile_digest']: _refuse()
        expected=anchor_basis(v['installation_identity_digest'],new,v['new_inventory'],lineage['source_ready_digest'],v['transition_id'])
        if v['new_anchor_basis']!=expected: _refuse()
    else:
        if old!=new or v['old_anchor_basis']!=v['new_anchor_basis'] or old['generation']<1: _refuse()
    if old['generation']==0:
        if v['old_generation'] is not None or v['old_anchor_basis'] is not None or lineage['predecessor_transition_digest'] is not None: _refuse()
        if v['old_head_digest']!=legacy_head_digest(v['installation_identity_digest'],v['old_inventory']): _refuse()
    else:
        _basis(v['old_anchor_basis']);_generation(v['old_generation'])
        old_g=v['old_generation'];old_a=v['old_anchor_basis']
        if (old_g['profile_anchor_digest']!=_digest(old_a) or old_g['profile_generation']!=old['generation']
                or old_g['profile_policy_digest']!=old['admission_policy_digest']
                or old_g['installation_identity_digest']!=v['installation_identity_digest']
                or old_g['store_identity_digest']!=_digest({'retained_store_id':v['retained_store_id']})
                or old_a['installation_identity_digest']!=v['installation_identity_digest']
                or old_a['profile_digest']!=v['old_profile_digest'] or old_a['profile_generation']!=old['generation']): _refuse()
    _basis(v['new_anchor_basis']);plan=_generation(v['target_generation_plan'])
    if (plan['transition_id']!=v['transition_id'] or plan['installation_identity_digest']!=v['installation_identity_digest']
            or plan['store_identity_digest']!=_digest({'retained_store_id':v['retained_store_id']})
            or plan['profile_generation']!=new['generation'] or plan['profile_policy_digest']!=new['admission_policy_digest']
            or plan['profile_anchor_digest']!=_digest(v['new_anchor_basis'])
            or plan['predecessor_digest']!=(_digest(v['old_generation']) if v['old_generation'] else v['old_head_digest'])): _refuse()
    if v['old_generation'] and (plan['generation_id']==v['old_generation']['generation_id']
            or _time(plan['activated_at'])<_time(v['old_generation']['activated_at'])): _refuse()
    keys=[k for k in v['new_inventory']['keys'] if k['purpose']==PURPOSE and k['state']=='current']
    if len(keys)!=1 or keys[0]['key_id']!=plan['token_key_id']: _refuse()
    added=_inventory_change(v['old_inventory'],v['new_inventory'],v['kind'])
    if v['added_keys']!=added: _refuse()
    if any(k['created_at']!=plan['activated_at'] for k in v['new_inventory']['keys'] if k['key_id'] in {a['key_id'] for a in added}): _refuse()
    selection=v['token_key_selection'];_closed(selection,{'old_key_id','new_key_id','material_sha256'})
    old_token=[k for k in v['old_inventory']['keys'] if k['purpose']==PURPOSE and k['state']=='current']
    if selection!={'old_key_id':old_token[0]['key_id'] if old_token else None,'new_key_id':keys[0]['key_id'],'material_sha256':keys[0]['material_sha256']}: _refuse()


@dataclass(frozen=True,repr=False)
class CanonicalIntention:
    encoded: str
    digest: str
    @classmethod
    def from_mapping(cls,value):
        _validate_intention(value);encoded=_json(value);return cls(encoded,canonical_digest(value))
    def value(self):
        try: value=json.loads(self.encoded)
        except (TypeError,ValueError): _refuse()
        if self!=type(self).from_mapping(value): _refuse()
        return value
    def __repr__(self): return '<CanonicalAdmissionIntention redacted>'


def selection_for(intention):
    if type(intention) is not CanonicalIntention: _refuse()
    v=intention.value()
    if v['kind']=='profile-change': return _json([v['kind'],v['old_head_digest'],v['old_profile_digest'],v['new_profile_digest']])
    return _json([v['kind'],v['old_head_digest'],v['old_generation']['generation_id'],_digest(v['old_anchor_basis']),_digest(v['token_key_selection'])])


def _applied_parts(row,prepare,i):
    _closed(row,{'phase','mode','transition_id','intention_digest','tenant_id','installation_identity_digest','profile_digest','profile_generation','inventory_digest','anchor_basis_digest','generation','write_transaction','pending_transition_id','ready_digest','restore_epoch','settings_sha256'})
    _integer(row['write_transaction'],1)
    expected={'phase':'APPLIED','mode':'profile_reconciling','transition_id':i['transition_id'],
        'intention_digest':_digest(i),'tenant_id':i['tenant_id'],'installation_identity_digest':i['installation_identity_digest'],
        'profile_digest':i['new_profile_digest'],'profile_generation':i['new_profile']['generation'],
        'inventory_digest':_digest(i['new_inventory']),'anchor_basis_digest':_digest(i['new_anchor_basis']),
        'generation':i['target_generation_plan'],'write_transaction':row['write_transaction'],
        'pending_transition_id':i['transition_id'],'ready_digest':None,
        'restore_epoch':i['lineage']['restore_epoch'],'settings_sha256':i['lineage']['settings_sha256']}
    if not _same_json(row,expected): _refuse()
    _closed(prepare,{'format','store_id','intention_digest','source_ready_digest','checkpoint','safety_revision','sequence','record_digest','old_profile_digest','new_profile_digest','old_inventory_digest','new_inventory_digest','old_profile_generation','new_profile_generation','old_issuance_generation','new_issuance_generation'})
    _hash(prepare['record_digest']);_integer(prepare['checkpoint']);_integer(prepare['safety_revision']);_integer(prepare['sequence'],1)
    expected_prepare={'old_profile_digest':i['old_profile_digest'],'new_profile_digest':i['new_profile_digest'],
        'old_inventory_digest':_digest(i['old_inventory']),'new_inventory_digest':_digest(i['new_inventory']),
        'old_profile_generation':i['old_profile']['generation'],'new_profile_generation':i['new_profile']['generation'],
        'old_issuance_generation':i['old_generation']['generation_id'] if i['old_generation'] else None,
        'new_issuance_generation':i['target_generation_plan']['generation_id']}
    if not _same_json({k:prepare[k] for k in expected_prepare},expected_prepare): _refuse()
    if (prepare['format']!='holds-admission-retained-prepare/v1'
            or prepare['record_digest']!=_digest({k:v for k,v in prepare.items() if k!='record_digest'})
            or prepare['store_id']!=i['retained_store_id'] or prepare['intention_digest']!=_digest(i)
            or prepare['source_ready_digest']!=i['lineage']['source_ready_digest']
            or prepare['checkpoint']<i['lineage']['retained_checkpoint']
            or prepare['safety_revision']<i['lineage']['safety_revision'] or prepare['sequence']<=prepare['checkpoint']): _refuse()


def _applied_record(i,row,prepare):
    _applied_parts(row,prepare,i)
    head={'format':'holds-admission-key-head/v1','installation_identity_digest':i['installation_identity_digest'],
        'profile':i['new_profile'],'anchor_basis':i['new_anchor_basis'],'inventory':i['new_inventory'],
        'generation':i['target_generation_plan'],'intention_digest':_digest(i),'transition_id':i['transition_id'],
        'predecessor_head_digest':i['old_head_digest'],'p_applied_digest':_digest(row)}
    return {'format':'holds-admission-key-applied/v1','intention_digest':_digest(i),'head':head,
        'p_applied_row':row,'retained_prepare':prepare}


def _applied(i,readback):
    """Validate readback DATA, not independent proof of real P/R commits."""
    _closed(readback,{'format','applied_row','read_transaction','retained_prepare'})
    if readback['format']!='holds-admission-p-applied-readback/v1': _refuse()
    _integer(readback['read_transaction'],1)
    result=_applied_record(i,readback['applied_row'],readback['retained_prepare'])
    if readback['read_transaction']==readback['applied_row']['write_transaction']: _refuse()
    return result



def validate_applied_record(value,*,intention):
    """Shared public K-applied DATA validator, never a durable custody certificate."""
    if type(intention) is not CanonicalIntention: _refuse()
    _closed(value,{'format','intention_digest','head','p_applied_row','retained_prepare'})
    if not _same_json(value,_applied_record(intention.value(),value['p_applied_row'],value['retained_prepare'])): _refuse()
    return json.loads(_json(value))


def validate_pending_observation(value,*,intention):
    if type(intention) is not CanonicalIntention: _refuse()
    intention.value();_closed(value,{'intention','applied','disposition'})
    if value!={'intention':intention,'applied':None,'disposition':'pending'}: _refuse()
    return value



def validate_current_applied_observation(value,*,intention):
    if type(intention) is not CanonicalIntention: _refuse()
    _closed(value,{'intention','applied','disposition'})
    if value['intention']!=intention or value['disposition']!='applied-current': _refuse()
    return validate_applied_record(value['applied'],intention=intention)


def validate_fenced_readback(value,*,intention):
    """Shared FENCED readback DATA; eventual owner proves actual P commitment."""
    if type(intention) is not CanonicalIntention: _refuse()
    i=intention.value();_closed(value,{'format','fenced_row','read_transaction'})
    if value['format']!='holds-admission-p-fenced-readback/v1': _refuse()
    row=value['fenced_row']
    _closed(row,{'phase','mode','transition_id','intention_digest','tenant_id','installation_identity_digest','profile_digest','profile_generation','inventory_digest','anchor_basis_digest','generation','write_transaction','pending_transition_id','ready_digest','restore_epoch','settings_sha256'})
    _integer(row['write_transaction'],1);_integer(value['read_transaction'],1)
    if value['read_transaction']==row['write_transaction']: _refuse()
    expected={'phase':'FENCED','mode':'profile_reconciling','transition_id':i['transition_id'],
        'intention_digest':_digest(i),'tenant_id':i['tenant_id'],'installation_identity_digest':i['installation_identity_digest'],
        'profile_digest':i['old_profile_digest'],'profile_generation':i['old_profile']['generation'],
        'inventory_digest':_digest(i['old_inventory']),
        'anchor_basis_digest':_digest(i['old_anchor_basis']) if i['old_anchor_basis'] else None,
        'generation':i['old_generation'],'write_transaction':row['write_transaction'],
        'pending_transition_id':i['transition_id'],'ready_digest':None,
        'restore_epoch':i['lineage']['restore_epoch'],'settings_sha256':i['lineage']['settings_sha256']}
    if not _same_json(row,expected): _refuse()
    return json.loads(_json(row))


def _extension_schema(db):
    # Closed two-relation contract, not a migration framework. Exact DDL covers
    # defaults/CHECK/FK/options/generated columns. Native normalization UNRUN.
    contracts=((_TABLE,_TABLE_SQL,[('transition_id',),('predecessor_digest',),('target_generation',),('digest',),('applied_digest',),('target_head_digest',),('pending',),('installation_digest','selection')]),
        (_HEAD,_HEAD_SQL,[('transition_id',),('digest',),('applied_digest',)]))
    for name,sql,expected in contracts:
        if db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=? AND tbl_name=?",(name,name)).fetchall()!=[(sql,)]: _refuse()
        if db.execute('SELECT 1 FROM sqlite_temp_master WHERE name=? OR tbl_name=? LIMIT 1',(name,name)).fetchone(): _refuse()
        if db.execute("SELECT 1 FROM sqlite_master WHERE tbl_name=? AND (type='trigger' OR (type='index' AND sql IS NOT NULL)) LIMIT 1",(name,)).fetchone(): _refuse()
        actual=[]
        for index,unique,origin,partial in db.execute('SELECT name,[unique],origin,partial FROM pragma_index_list(?)',(name,)):
            if unique!=1 or partial!=0 or origin not in ('pk','u'): _refuse()
            if db.execute("SELECT sql FROM sqlite_master WHERE type='index' AND name=? AND tbl_name=?",(index,name)).fetchall()!=[(None,)]: _refuse()
            keys=db.execute('SELECT name,[desc],coll FROM pragma_index_xinfo(?) WHERE [key]=1 ORDER BY seqno',(index,)).fetchall()
            if not keys or any(type(k) is not str or direction!=0 or coll!='BINARY' for k,direction,coll in keys): _refuse()
            columns=tuple(k[0] for k in keys)
            if origin!=('pk' if name==_TABLE and columns==('transition_id',) else 'u'): _refuse()
            actual.append(columns)
        if sorted(actual)!=sorted(expected): _refuse()


def _allocation_serial(value):
    # Decimal TEXT is canonical; SQLite signed64 never stores the counter.
    if type(value) is not str or re.fullmatch('0|[1-9][0-9]{0,36}',value) is None: _refuse()
    number=int(value)
    if number>_ALLOC_MAX: _refuse()
    return number


def allocated_generation_id(serial):
    """Injective 122 payload bits, UUID version8/variant10, per installation."""
    n=_allocation_serial(serial)
    bits=((n >> 74) << 80) | (8 << 76) | (((n >> 62) & 4095) << 64) | (2 << 62) | (n & ((1 << 62)-1))
    text=format(bits,'032x')
    return text[:8]+'-'+text[8:12]+'-'+text[12:16]+'-'+text[16:20]+'-'+text[20:]


def _legacy_generation_id(value):
    _uuid(value)
    if value[14]!='4' or value[19] not in '89ab': _refuse()


def _allocation_frontier(identity,serial,generation):
    n=_allocation_serial(serial);_generation(generation);_hash(identity)
    if n==0: _legacy_generation_id(generation['generation_id'])
    elif generation['generation_id']!=allocated_generation_id(serial): _refuse()
    return {'format':_ALLOC_FORMAT,'installation_identity_digest':identity,
        'last_serial':serial,'last_generation_id':generation['generation_id'],
        'last_generation_digest':canonical_digest(generation)}


def _allocation_plan(identity,head_digest,generation,frontier):
    n=_allocation_serial(frontier['last_serial'])
    if n==_ALLOC_MAX: _refuse()
    target=str(n+1)
    return {'format':_ALLOC_PLAN,'installation_identity_digest':identity,
        'expected_head_digest':head_digest,'expected_generation_id':generation['generation_id'],
        'expected_generation_digest':canonical_digest(generation),
        'expected_frontier_digest':canonical_digest(frontier),
        'next_serial':target,'generation_id':allocated_generation_id(target)}


def _allocation_present(db):
    marker=db.execute('PRAGMA user_version').fetchone()
    present=db.execute('SELECT 1 FROM sqlite_master WHERE name=?',(_ALLOC_TABLE,)).fetchone() is not None
    if present != (marker==(_ALLOC_USER_VERSION,)): _refuse()
    return present


def _allocation_objects(db):
    if db.execute("SELECT 1 FROM sqlite_master WHERE type IN ('view','trigger') LIMIT 1").fetchone(): _refuse()
    if db.execute('SELECT 1 FROM sqlite_temp_master LIMIT 1').fetchone(): _refuse()


def _allocation_schema(db):
    if not _allocation_present(db): _refuse()
    _allocation_objects(db)
    # Exact singleton schema; no explicit index/trigger/view/temp shadow.
    if db.execute("SELECT type,tbl_name,sql FROM sqlite_master WHERE name=?",(_ALLOC_TABLE,)).fetchall()!=[('table',_ALLOC_TABLE,_ALLOC_SQL)]: _refuse()
    if db.execute('SELECT 1 FROM sqlite_temp_master WHERE name=? OR tbl_name=? LIMIT 1',(_ALLOC_TABLE,_ALLOC_TABLE)).fetchone(): _refuse()
    if db.execute("SELECT 1 FROM sqlite_master WHERE tbl_name=? AND type<>'table' LIMIT 1",(_ALLOC_TABLE,)).fetchone(): _refuse()
    if db.execute('SELECT name FROM pragma_index_list(?)',(_ALLOC_TABLE,)).fetchall(): _refuse()


def _key_operation(method):
    @wraps(method)
    def owned(self, *args, **kwargs):
        with self._operation():
            return method(self, *args, **kwargs)
    return owned


class AdmissionKeyJournal:
    """Canonical K storage only. Borrowed versus acquired cleanup stays explicit."""
    def __init__(self,owner):
        if type(owner) not in (FictionalCommandInstallation,_TransitionOnlyOwner,_JointTransitionOwner): _refuse()
        self._owner=owner;self._owns_owner=False;self._closed=False
        if type(owner) is _JointTransitionOwner:
            if not hasattr(owner,'_joint'): _refuse()
            owner._joint._require_live()
    def __repr__(self): return '<CanonicalAdmissionKeyJournal nonadmitting>'
    def close(self):
        self._closed=True
        if self._owns_owner: self._owner.close()
    @contextmanager
    def _operation(self):
        if self._closed: _refuse()
        o=self._owner
        if type(o) is _JointTransitionOwner:
            with o._joint.operation():
                if self._closed: _refuse()
                yield
        else:
            if o._db is None: _refuse()
            yield
    def _identity(self,extension=True):
        if self._closed: _refuse()
        o=self._owner;db=o._db
        if type(o) is _JointTransitionOwner: o._joint._require_live()
        if db.execute('SELECT singleton,payload,digest FROM identity').fetchall()!=[(1,_json(o._identity),_digest(o._identity))]: _refuse()
        expected=_BASE|({_TABLE,_HEAD} if extension else set())
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        active=_allocation_present(db)
        if extension and active: expected=expected|{_ALLOC_TABLE}
        if tables not in (expected,expected|{'restores'}): _refuse()
        if _ALLOC_TABLE in tables: _allocation_schema(db)
        if o.retained is None or o.retained.store_id!=o.declaration.retained_store_id: _refuse()
        if extension: _extension_schema(db)
    def _record(self,row):
        if row is None or len(row)!=13: _refuse()
        try:
            i=CanonicalIntention(row[5],row[6]);v=i.value();old=json.loads(row[7]);new=json.loads(row[8])
        except (TypeError,ValueError): _refuse()
        if public_inventory(old)!=v['old_inventory'] or public_inventory(new)!=v['new_inventory'] or _json(old)!=row[7] or _json(new)!=row[8]: _refuse()
        o=self._owner
        if (v['tenant_id'],v['installation_id'],v['installation_identity_digest'],v['retained_store_id'])!=(o.declaration.tenant_id,o.declaration.installation_id,_digest(o._identity),o.declaration.retained_store_id): _refuse()
        o._ordinary_restore_gate(old)
        if v['old_profile']['generation']==0 and v['old_profile']!=legacy_declaration(o,old): _refuse()
        if row[:5]!=(v['transition_id'],v['installation_identity_digest'],selection_for(i),v['old_head_digest'],v['target_generation_plan']['generation_id']): _refuse()
        applied=None
        if row[12]==1:
            if row[9:12]!=(None,None,None): _refuse()
        elif row[12] is None:
            try: applied=json.loads(row[9])
            except (TypeError,ValueError): _refuse()
            _closed(applied,{'format','intention_digest','head','p_applied_row','retained_prepare'})
            if applied!=validate_applied_record(applied,intention=i) or row[9]!=_json(applied) or row[10]!=_digest(applied) or row[11]!=_digest(applied['head']): _refuse()
        else: _refuse()
        return i,old,new,applied
    def _lookup(self,transition_id):
        return self._record(self._owner._db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE transition_id=?',(transition_id,)).fetchone())
    def _state(self,budget):
        self._identity();db=self._owner._db
        heads=db.execute('SELECT singleton,transition_id,payload,digest,applied_digest FROM '+_HEAD+' LIMIT 2').fetchall()
        pending=db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE pending=1 LIMIT 2').fetchall()
        if len(heads)>1 or len(pending)>1: _refuse()
        head=None;current=None
        if heads:
            singleton,identity,payload,digest,applied_digest=heads[0]
            current=self._lookup(identity);applied=current[3]
            if singleton!=1 or applied is None or (payload,digest,applied_digest)!=(_json(applied['head']),_digest(applied['head']),_digest(applied)): _refuse()
            head=applied['head'];cursor=current;seen=set()
            while True:
                budget.remaining_ms();i,old,new,a=cursor;v=i.value()
                if i.digest in seen or a is None: _refuse()
                seen.add(i.digest)
                if v['old_profile']['generation']==0: break
                prior=db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE target_head_digest=?',(v['old_head_digest'],)).fetchone()
                cursor=self._record(prior);pa=cursor[3]
                if pa is None or (pa['head']['profile'],pa['head']['anchor_basis'],pa['head']['inventory'],pa['head']['generation'],cursor[0].digest)!=(v['old_profile'],v['old_anchor_basis'],v['old_inventory'],v['old_generation'],v['lineage']['predecessor_transition_digest']): _refuse()
            if db.execute('SELECT count(*) FROM '+_TABLE+' WHERE applied_digest IS NOT NULL').fetchone()!=(len(seen),): _refuse()
        elif db.execute('SELECT 1 FROM '+_TABLE+' WHERE applied_digest IS NOT NULL LIMIT 1').fetchone(): _refuse()
        intent=self._record(pending[0]) if pending else None
        if not head and not intent: _refuse()
        if intent:
            v=intent[0].value()
            if head:
                if (v['old_head_digest'],v['old_profile'],v['old_anchor_basis'],v['old_inventory'],v['old_generation'],v['lineage']['predecessor_transition_digest'])!=(_digest(head),head['profile'],head['anchor_basis'],head['inventory'],head['generation'],head['intention_digest']): _refuse()
            elif v['old_profile']['generation']!=0: _refuse()
        stored=self._owner._db.execute('SELECT payload,digest FROM inventory').fetchall()
        expected=current[2] if current else intent[1]
        if stored!=[(_json(expected),_digest(expected))]: _refuse()
        if db.execute("SELECT 1 FROM sqlite_master WHERE name=?",(_ALLOC_TABLE,)).fetchone():
            self._allocation_state(budget,head,intent)
        return head,intent
    @classmethod
    def capture(cls,owner,intention,old_inventory,new_inventory,*,budget):
        if type(intention) is not CanonicalIntention: _refuse()
        v=intention.value();obj=cls(owner)
        with obj._operation():
            if public_inventory(old_inventory)!=v['old_inventory'] or public_inventory(new_inventory)!=v['new_inventory']: _refuse()
            if (v['tenant_id'],v['installation_id'],v['installation_identity_digest'],v['retained_store_id'])!=(owner.declaration.tenant_id,owner.declaration.installation_id,_digest(owner._identity),owner.declaration.retained_store_id): _refuse()
            with owner._transaction(budget):
                exists=owner._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(_TABLE,)).fetchone() is not None
                obj._identity(exists)
                if owner._db.execute("SELECT 1 FROM sqlite_master WHERE name=?",(_ALLOC_TABLE,)).fetchone(): _refuse()
                prior=None
                if not exists:
                    committed,pending=(owner._legacy_transition_state() if type(owner) is _JointTransitionOwner else owner._state())
                    if pending is not None or committed!=old_inventory or v['old_profile']!=legacy_declaration(owner,committed): _refuse()
                    owner._ordinary_restore_gate(committed)
                    if v['old_profile']['generation']!=0: _refuse()
                    owner._db.execute(_TABLE_SQL);owner._db.execute(_HEAD_SQL)
                else:
                    head,pending=obj._state(budget)
                    prior=owner._db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE transition_id=?',(v['transition_id'],)).fetchone()
                    if prior:
                        record=obj._record(prior)
                        if record[:3]!=(intention,old_inventory,new_inventory): _refuse()
                    elif pending is not None or head is None or v['old_head_digest']!=_digest(head): _refuse()
                    if prior is None and (v['old_profile'],v['old_anchor_basis'],v['old_inventory'],v['old_generation'],v['lineage']['predecessor_transition_digest'])!=(head['profile'],head['anchor_basis'],head['inventory'],head['generation'],head['intention_digest']): _refuse()
                if prior is None:
                    owner._db.execute('INSERT INTO '+_TABLE+' VALUES(?,?,?,?,?,?,?,?,?,NULL,NULL,NULL,1)',
                        (v['transition_id'],v['installation_identity_digest'],selection_for(intention),v['old_head_digest'],v['target_generation_plan']['generation_id'],intention.encoded,intention.digest,_json(old_inventory),_json(new_inventory)))
                    owner._admitted=None
            if prior is None: owner._checkpoint('admission_intention_committed')
            obj.observe(selection_for(intention),transition_id=v['transition_id'],budget=budget)
            budget.remaining_ms();return obj
    def _allocation_seed(self,budget,head,intent):
        # First enablement checks EVERY existing canonical record, not only max
        # UUID/currentG. Existing _state already proves the complete chain.
        if head is None or intent is not None: _refuse()
        _allocation_objects(self._owner._db)
        if self._owner._db.execute('PRAGMA user_version').fetchone()!=(0,): _refuse()
        rows=self._owner._db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE).fetchall()
        count=0
        for row in rows:
            budget.remaining_ms();i,old,new,applied=self._record(row);v=i.value()
            if applied is None: _refuse()
            _legacy_generation_id(v['target_generation_plan']['generation_id'])
            if v['old_generation'] is not None: _legacy_generation_id(v['old_generation']['generation_id'])
            count+=1
        if not count: _refuse()
        identity=canonical_digest(self._owner._identity)
        root={'format':_ALLOC_ROOT,'installation_identity_digest':identity,
            'head_digest':canonical_digest(head),'transition_id':head['transition_id'],
            'generation':head['generation'],'legacy_transition_count':str(count)}
        return root,_allocation_frontier(identity,'0',head['generation'])

    def _allocation_state(self,budget,head,intent):
        db=self._owner._db;_allocation_schema(db)
        rows=db.execute('SELECT singleton,root,root_digest,payload,digest FROM '+_ALLOC_TABLE+' LIMIT 2').fetchall()
        if len(rows)!=1 or rows[0][0]!=1: _refuse()
        _,encoded,root_digest,payload,digest=rows[0]
        try: root=json.loads(encoded);frontier=json.loads(payload)
        except (TypeError,ValueError): _refuse()
        if (_json(root),canonical_digest(root),_json(frontier),canonical_digest(frontier))!=(encoded,root_digest,payload,digest): _refuse()
        _closed(root,{'format','installation_identity_digest','head_digest','transition_id','generation','legacy_transition_count'})
        identity=canonical_digest(self._owner._identity)
        if root['format']!=_ALLOC_ROOT or root['installation_identity_digest']!=identity: _refuse()
        _hash(root['head_digest']);_uuid(root['transition_id']);_generation(root['generation'])
        count=_allocation_serial(root['legacy_transition_count'])
        if count<1: _refuse()
        current=self._lookup(root['transition_id'])
        if current[3] is None or canonical_digest(current[3]['head'])!=root['head_digest'] or current[3]['head']['generation']!=root['generation']: _refuse()
        # Root must still terminate in the full exact v4 legacy prefix. A later
        # checkpoint implementation must replace this only with reviewed proof.
        cursor=current;seen=0
        while True:
            budget.remaining_ms();i,old,new,a=cursor;v=i.value()
            if a is None: _refuse()
            _legacy_generation_id(v['target_generation_plan']['generation_id'])
            if v['old_generation'] is not None: _legacy_generation_id(v['old_generation']['generation_id'])
            seen+=1
            if seen>count: _refuse()
            if v['old_profile']['generation']==0: break
            cursor=self._record(db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE target_head_digest=?',(v['old_head_digest'],)).fetchone())
        if seen!=count: _refuse()
        serial=0;generation=root['generation'];previous_head=root['head_digest'];last=current
        while True:
            budget.remaining_ms()
            row=db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE predecessor_digest=?',(previous_head,)).fetchone()
            if row is None: break
            last=self._record(row);v=last[0].value();serial+=1
            if serial>_ALLOC_MAX or v['old_generation']!=generation or v['target_generation_plan']['generation_id']!=allocated_generation_id(str(serial)): _refuse()
            generation=v['target_generation_plan']
            if last[3] is None: break
            previous_head=canonical_digest(last[3]['head'])
        wanted=_allocation_frontier(identity,str(serial),generation)
        if not _same_json(frontier,wanted): _refuse()
        # Last is exactly the actual pending/current tip, never an orphan root.
        actual=intent[0] if intent is not None else self._lookup(head['transition_id'])[0] if head is not None else None
        if last[0]!=actual: _refuse()
        return root,frontier

    @_key_operation
    def generation_allocation_frontier(self,*,budget):
        if type(budget) is not tc.Budget: _refuse()
        with self._owner._transaction(budget,read_only=True):
            head,intent=self._state(budget)
            active=self._owner._db.execute('SELECT 1 FROM sqlite_master WHERE name=?',(_ALLOC_TABLE,)).fetchone()
            result=self._allocation_state(budget,head,intent)[1] if active else None
        budget.remaining_ms();return result

    @_key_operation
    def plan_generation_allocation(self,*,budget):
        if type(budget) is not tc.Budget: _refuse()
        with self._owner._transaction(budget,read_only=True):
            head,intent=self._state(budget)
            if head is None or intent is not None: _refuse()
            active=self._owner._db.execute('SELECT 1 FROM sqlite_master WHERE name=?',(_ALLOC_TABLE,)).fetchone()
            root,frontier=self._allocation_state(budget,head,intent) if active else self._allocation_seed(budget,head,intent)
            if (frontier['last_generation_id'],frontier['last_generation_digest'])!=(head['generation']['generation_id'],canonical_digest(head['generation'])): _refuse()
            result=_allocation_plan(canonical_digest(self._owner._identity),canonical_digest(head),head['generation'],frontier)
        budget.remaining_ms();return result

    @classmethod
    def capture_allocated(cls,owner,intention,old_inventory,new_inventory,*,allocation,budget):
        """Explicit allocation+W1, atomic in actual K; no external P/R proof."""
        if cls is not AdmissionKeyJournal or type(intention) is not CanonicalIntention or type(budget) is not tc.Budget: _refuse()
        _closed(allocation,_ALLOC_PLAN_FIELDS);v=intention.value();obj=cls(owner)
        with obj._operation():
            if public_inventory(old_inventory)!=v['old_inventory'] or public_inventory(new_inventory)!=v['new_inventory']: _refuse()
            with owner._transaction(budget):
                head,pending=obj._state(budget);identity=canonical_digest(owner._identity)
                active=owner._db.execute('SELECT 1 FROM sqlite_master WHERE name=?',(_ALLOC_TABLE,)).fetchone()
                prior=owner._db.execute('SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE transition_id=?',(v['transition_id'],)).fetchone()
                if prior is not None:
                    if not active: _refuse()
                    root,frontier=obj._allocation_state(budget,head,pending)
                    record=obj._record(prior);n=_allocation_serial(frontier['last_serial'])
                    if n<1 or record[:3]!=(intention,old_inventory,new_inventory) or frontier!=_allocation_frontier(identity,str(n),v['target_generation_plan']): _refuse()
                    previous=_allocation_frontier(identity,str(n-1),v['old_generation'])
                    if allocation!=_allocation_plan(identity,v['old_head_digest'],v['old_generation'],previous): _refuse()
                else:
                    if head is None or pending is not None: _refuse()
                    if (v['tenant_id'],v['installation_id'],v['installation_identity_digest'],v['retained_store_id'])!=(owner.declaration.tenant_id,owner.declaration.installation_id,identity,owner.declaration.retained_store_id): _refuse()
                    if (v['old_head_digest'],v['old_profile'],v['old_anchor_basis'],v['old_inventory'],v['old_generation'],v['lineage']['predecessor_transition_digest'])!=(canonical_digest(head),head['profile'],head['anchor_basis'],head['inventory'],head['generation'],head['intention_digest']): _refuse()
                    root,frontier=obj._allocation_state(budget,head,pending) if active else obj._allocation_seed(budget,head,pending)
                    if allocation!=_allocation_plan(identity,canonical_digest(head),head['generation'],frontier) or v['target_generation_plan']['generation_id']!=allocation['generation_id']: _refuse()
                    if not active:
                        owner._db.execute(_ALLOC_SQL)
                        owner._db.execute('PRAGMA user_version='+str(_ALLOC_USER_VERSION))
                        owner._db.execute('INSERT INTO '+_ALLOC_TABLE+' VALUES(1,?,?,?,?)',(_json(root),canonical_digest(root),_json(frontier),canonical_digest(frontier)))
                    owner._db.execute('INSERT INTO '+_TABLE+' VALUES(?,?,?,?,?,?,?,?,?,NULL,NULL,NULL,1)',(v['transition_id'],identity,selection_for(intention),v['old_head_digest'],v['target_generation_plan']['generation_id'],intention.encoded,intention.digest,_json(old_inventory),_json(new_inventory)))
                    target=_allocation_frontier(identity,allocation['next_serial'],v['target_generation_plan'])
                    owner._db.execute('UPDATE '+_ALLOC_TABLE+' SET payload=?,digest=? WHERE singleton=1 AND root=? AND root_digest=? AND payload=? AND digest=?',(_json(target),canonical_digest(target),_json(root),canonical_digest(root),_json(frontier),canonical_digest(frontier)))
                    if owner._db.execute('SELECT changes()').fetchone()!=(1,): _refuse()
                    owner._admitted=None
                    obj._state(budget)  # Validate the staged I/frontier/schema together before COMMIT.
                    owner._checkpoint('generation_allocation_staged')
            if prior is None: owner._checkpoint('admission_intention_committed')
            result=obj.observe(selection_for(intention),transition_id=v['transition_id'],budget=budget)
            if result['intention']!=intention: _refuse()
            budget.remaining_ms();return obj

    @_key_operation
    def observe(self,selection,*,transition_id=None,budget):
        if type(selection) is not str: _refuse()
        if transition_id is not None: _uuid(transition_id)
        o=self._owner
        with o._transaction(budget,read_only=True):
            head,pending=self._state(budget)
            sql='SELECT '+_COLUMNS+' FROM '+_TABLE+' WHERE installation_digest=? AND selection=?'
            args=(_digest(o._identity),selection)
            if transition_id is not None: sql+=' AND transition_id=?';args+=(transition_id,)
            rows=o._db.execute(sql+' LIMIT 2',args).fetchall()
            if len(rows)!=1: _refuse()
            i,old,new,applied=self._record(rows[0])
            return {'intention':i,'applied':applied,'disposition':'pending' if applied is None else ('applied-current' if head and head['transition_id']==i.value()['transition_id'] else 'applied-superseded')}
    @_key_operation
    def apply_committed(self,transition_id,committed_readback,*,budget):
        """W5 K storage: trusted owner supplies exact actual W4/R-prepare DATA.

        This cannot prove external PG/R commits/fence/drain by itself. It never
        releases admission and never waits for PG while holding the K mutex.
        """
        _uuid(transition_id);o=self._owner
        with o._transaction(budget):
            head,pending=self._state(budget);i,old,new,prior=self._lookup(transition_id);v=i.value()
            applied=_applied(v,committed_readback)
            if prior is not None:
                if prior!=applied: _refuse()
            else:
                if pending is None or pending[0]!=i: _refuse()
                o._db.execute('UPDATE '+_TABLE+' SET applied_payload=?,applied_digest=?,target_head_digest=?,pending=NULL WHERE transition_id=? AND pending=1',
                    (_json(applied),_digest(applied),_digest(applied['head']),transition_id))
                if o._db.execute('SELECT changes()').fetchone()!=(1,): _refuse()
                o._db.execute('UPDATE inventory SET payload=?,digest=? WHERE singleton=1 AND payload=? AND digest=?',(_json(new),_digest(new),_json(old),_digest(old)))
                if o._db.execute('SELECT changes()').fetchone()!=(1,): _refuse()
                o._db.execute('INSERT INTO '+_HEAD+' VALUES(1,?,?,?,?) ON CONFLICT(singleton) DO UPDATE SET transition_id=excluded.transition_id,payload=excluded.payload,digest=excluded.digest,applied_digest=excluded.applied_digest',
                    (transition_id,_json(applied['head']),_digest(applied['head']),_digest(applied)))
                o._admitted=None
        o._checkpoint('admission_applied_committed')
        result=self.observe(selection_for(i),transition_id=transition_id,budget=budget)
        if result['applied']!=applied: _refuse()
        return result
    @_key_operation
    def current_head(self,*,budget):
        with self._owner._transaction(budget,read_only=True): return self._state(budget)[0]
    @classmethod
    def open_existing(cls,owner,*,budget):
        obj=cls(owner)
        with obj._operation():
            with owner._transaction(budget,read_only=True): obj._state(budget)
        return obj
    @classmethod
    def open_transition_existing(cls,*,declaration,key_path,retained_path,budget):
        owner=None;child_pending=False
        try:
            child_pending=True;owner=_TransitionOnlyOwner._connect(declaration=declaration,key_path=key_path,retained_path=retained_path,budget=budget);child_pending=False
            left=budget.remaining_ms();child_pending=True
            owner.retained=FictionalRetainedAccounting.open_existing(owner._retained_path,store_id=declaration.retained_store_id,remaining_ms=left);child_pending=False
            obj=cls.open_existing(owner,budget=budget);obj._owns_owner=True;return obj
        except BaseException as failure: _failed_acquisition(failure,owner,child_pending=child_pending)


class _TransitionOnlyOwner(FictionalCommandInstallation):
    def _check_identity(self):
        if self._db.execute('SELECT singleton,payload,digest FROM identity').fetchall()!=[(1,_json(self._identity),_digest(self._identity))]: _refuse()
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        expected=_BASE|{_TABLE,_HEAD}
        _allocation_present(self._db)
        if _ALLOC_TABLE in tables: expected=expected|{_ALLOC_TABLE}
        if tables not in (expected,expected|{'restores'}): _refuse()
        _extension_schema(self._db)
        if _ALLOC_TABLE in tables: _allocation_schema(self._db)
    def _state(self): _refuse()


class _JointTransitionOwner(FictionalCommandInstallation):
    """Closed acquired K for the joint transition slice, never ordinary admission."""
    def _check_identity(self):
        if self._db.execute('SELECT singleton,payload,digest FROM identity').fetchall()!=[(1,_json(self._identity),_digest(self._identity))]: _refuse()
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        base=_BASE|({'restores'} if 'restores' in tables else set())
        _allocation_present(self._db)
        if tables==base: return
        expected=base|{_TABLE,_HEAD}
        if _ALLOC_TABLE in tables: expected=expected|{_ALLOC_TABLE}
        if tables!=expected: _refuse()
        _extension_schema(self._db)
        if _ALLOC_TABLE in tables: _allocation_schema(self._db)
    def _state(self): _refuse()
    def _legacy_transition_state(self):
        self._check_identity()
        tables={r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables not in (_BASE,_BASE|{'restores'}): _refuse()
        return FictionalCommandInstallation._state(self)
    @contextmanager
    def _transaction(self,budget,*,read_only=False):
        joint=getattr(self,'_joint',None)
        if joint is None:  # Only inherited _connect's unreturned acquisition.
            with super()._transaction(budget,read_only=read_only): yield
        else:
            with joint.operation():
                with super()._transaction(budget,read_only=read_only): yield
