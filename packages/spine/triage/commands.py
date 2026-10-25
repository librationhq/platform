"""Fictional command recovery, bounded retention and exact restore lifecycle.

Private static candidate: all behavioral qualification is UNRUN. Services require
explicit synthetic key/independent-store installation. Nothing initializes ready,
real custody, owner configuration, host services or activation at startup.
"""
from __future__ import annotations
from contextlib import ExitStack,contextmanager
from functools import wraps
from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
import hashlib,hmac,json,re,threading,time,uuid
import psycopg
from typing import Annotated,Literal
from pydantic import BaseModel,ConfigDict,Field,StrictBool,StrictStr,TypeAdapter,ValidationError
from packages.spine.reasons import has_visible_character
from packages.spine.route.apply import ActionRefused
from packages.spine.triage import ratify as performer
from packages.spine.api import report_surface

SETTINGS_RECORD_SHA256='94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f'
SETTINGS={
 'TC-EXEC':('PS-106',600),'TC-BIND':('PS-107',86400),
 'TC-RECOVER':('PS-108',604800),'TC-AUDIT':('PS-109',2592000),
 'TC-KEY':('PS-110',86400),'TC-BODY':('PS-111',16384),
 'TC-SOURCES':('PS-112',256),'TC-PAGE':('PS-113',20),
 'TC-DB':('PS-114',(1000,4000,5000)),
 'TC-RETRY':('PS-115',(2,5,15)),'TC-PURGE':('PS-116',100),
 'TC-PAUSE':('PS-117',86400),'TC-PURGE-ACCOUNT':('PS-118',2592000)}
POLICY_REF='TC-2026-10-16-v1'
PURPOSE='triage-command-binding/v1'
TEST_KEY_ID='TEST_ONLY_TRIAGE_BINDING_V1'
FINAL=('committed','refused','cancelled','expired')
ROUTES=('prepare','execute','recover','discover','cancel','acknowledge')
PURPOSES={'prepare':'new_intent','execute':'result_recovery','recover':'result_recovery',
 'discover':'current_queue_discovery','cancel':'cancel_intent','acknowledge':'acknowledge_result'}

class _AssociationChanged(Exception):
    """Internal pre-performer restart only; never retries an unknown act."""


class InvalidInput(ValueError):
    def __init__(self): super().__init__('Invalid command input.')
class CommandUnavailable(Exception):
    def __init__(self): super().__init__('Command unavailable.')
class BindingMismatch(Exception):
    def __init__(self): super().__init__('Command does not match its prepared intent.')
class CommandNotFinal(Exception):
    def __init__(self):super().__init__('Command result is not final.')
class ServiceUnavailable(Exception):
    def __init__(self): super().__init__('Command outcome unavailable. Recover before deciding again.')


class _ClosedInput(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)


class RatifyClaims(_ClosedInput):
    issue_class:StrictStr=Field(min_length=1,max_length=200)
    entity_ref:StrictStr=Field(min_length=1,max_length=200)
    urgency:Literal['routine','elevated','urgent','critical']
    safety_adjacent:StrictBool
    reason:StrictStr=Field(min_length=1,max_length=512)


class NotCampusClaims(_ClosedInput):
    reason:StrictStr=Field(min_length=1,max_length=512)


class PrepareRatify(_ClosedInput):
    card_id:StrictStr
    operation:Literal['ratify']
    claims:RatifyClaims


class PrepareNotCampus(_ClosedInput):
    card_id:StrictStr
    operation:Literal['not-campus']
    claims:NotCampusClaims


class ExecuteRatify(PrepareRatify):
    command_id:StrictStr


class ExecuteNotCampus(PrepareNotCampus):
    command_id:StrictStr


class RecoverInput(_ClosedInput):
    card_id:StrictStr
    command_id:StrictStr|None=None


class DiscoverInput(_ClosedInput):
    after_command_id:StrictStr|None=None


class ExactInput(_ClosedInput):
    card_id:StrictStr
    command_id:StrictStr


REQUEST_ADAPTERS={
 'prepare':TypeAdapter(Annotated[PrepareRatify|PrepareNotCampus,Field(discriminator='operation')]),
 'execute':TypeAdapter(Annotated[ExecuteRatify|ExecuteNotCampus,Field(discriminator='operation')]),
 'recover':TypeAdapter(RecoverInput),'discover':TypeAdapter(DiscoverInput),
 'cancel':TypeAdapter(ExactInput),'acknowledge':TypeAdapter(ExactInput)}


def canonical_uuid(value):
    if type(value) is not str or re.fullmatch(
        r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}',value) is None:
        raise InvalidInput()
    return str(uuid.UUID(value))


def _pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise InvalidInput()
        result[key]=value
    return result


def _invalid_constant(_): raise InvalidInput()


def validate_request(route,body):
    if route not in ROUTES or type(body) is not dict: raise InvalidInput()
    allowed={'prepare':({'card_id','operation','claims'},set()),
             'execute':({'card_id','operation','claims','command_id'},set()),
             'recover':({'card_id'},{'command_id'}),
             'discover':(set(),{'after_command_id'}),
             'cancel':({'card_id','command_id'},set()),
             'acknowledge':({'card_id','command_id'},set())}
    required,optional=allowed[route]
    if not required<=body.keys() or body.keys()-(required|optional): raise InvalidInput()
    result=dict(body)
    for key in ('card_id','command_id','after_command_id'):
        if key in result: result[key]=canonical_uuid(result[key])
    if 'claims' in result:
        op=result['operation'];claims=result['claims']
        if op not in ('ratify','not-campus') or type(claims) is not dict: raise InvalidInput()
        fields={'reason':512} if op=='not-campus' else {'issue_class':200,'entity_ref':200,'urgency':20,'safety_adjacent':None,'reason':512}
        if claims.keys()!=fields.keys(): raise InvalidInput()
        for key,cap in fields.items():
            value=claims[key]
            if key=='safety_adjacent':
                if type(value) is not bool: raise InvalidInput()
            elif type(value) is not str or not 1<=len(value)<=cap or not has_visible_character(value): raise InvalidInput()
            else:
                # Request validation alone needs the existing session text
                # guard; importing the optional worker seam must not initialize
                # session signing merely to sanitize maintenance diagnostics.
                from packages.spine.api.session import storable_text
                try: storable_text(value)
                except ValueError: raise InvalidInput() from None
        if op=='ratify' and claims['urgency'] not in performer.URGENCIES: raise InvalidInput()
    try:
        return REQUEST_ADAPTERS[route].validate_python(result,strict=True).model_dump(exclude_none=True)
    except ValidationError:raise InvalidInput() from None


def parse_request(route,raw):
    if type(raw) is not bytes or len(raw)>SETTINGS['TC-BODY'][1]: raise InvalidInput()
    try: value=json.loads(raw.decode('utf-8'),object_pairs_hook=_pairs,parse_constant=_invalid_constant)
    except (ValueError,UnicodeError,RecursionError): raise InvalidInput() from None
    return validate_request(route,value)


def binding_bytes(tenant,owner,card,command,operation,sources,claims):
    claims=validate_request('prepare',{'card_id':card,'operation':operation,'claims':claims})['claims']
    identifiers=[canonical_uuid(v) for v in (tenant,owner,card,command)]
    sources=sorted(canonical_uuid(v) for v in sources)
    if not 1<=len(sources)<=SETTINGS['TC-SOURCES'][1] or len(sources)!=len(set(sources)): raise InvalidInput()
    values=[claims['reason']] if operation=='not-campus' else [claims[k] for k in ('issue_class','entity_ref','urgency','safety_adjacent','reason')]
    return json.dumps(['triage-command-binding-v1',*identifiers,operation,sources,values],ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')


class KeyLease:
    """Synthetic bytes are usable until release; repr never renders material."""
    def __init__(self,ring,key_id): self._ring=ring;self.key_id=key_id;self._open=True
    def __repr__(self): return '<KeyLease redacted>'
    @property
    def bytes(self):
        with self._ring._condition:
            if not self._open: raise ServiceUnavailable()
            return self._ring._keys[self.key_id]
    def release(self):
        with self._ring._condition:
            if self._open:
                self._open=False;self._ring._leases[self.key_id]-=1;self._ring._condition.notify_all()
    def __enter__(self): return self
    def __exit__(self,*_): self.release()


class BindingKeyRing:
    """No real key provider is installed. Implementations must honor DB fencing."""
    def lease_current(self,tenant,purpose,inventory_revision,*,remaining_ms=None): raise ServiceUnavailable()
    def lease_lookup(self,tenant,purpose,key_id,inventory_revision,*,remaining_ms=None): raise ServiceUnavailable()
    def validate_control(self,tenant,control,*,remaining_ms):
        # Legacy fixtures retain their original admission behavior.
        pass
    def admit_command(self,cur,tenant,control,*,retained,budget):
        """Validate request use under its existing shared fence and budget."""
        self.validate_control(tenant,control,remaining_ms=budget.remaining_ms())


class FictionalKeyLifecycle(BindingKeyRing):
    """Narrow synthetic lifecycle capability; no provider is installed by default."""
    def reconcile_lifecycle(self,conn,*,tenant_id,retained,budget): raise ServiceUnavailable()
    def rotate_or_retire(self,conn,**kwargs): raise ServiceUnavailable()


class TestOnlyBindingKeyRing(FictionalKeyLifecycle):
    """Single-process SYNTHETIC key fixture; no random fallback/real custody.

    Exactly one explicitly injected fictional campus/process inventory is
    supported. Rotation uses rotate_or_retire_fictional_key under the DB fence;
    a restart requires an explicitly matching declared synthetic installation.
    The default installation does not infer a changed inventory from DB ids.
    """
    def __init__(self,*,inventory_revision=1,installation=None):
        # Explicit fixture installation is retained by the TEST harness, never
        # manufactured from DB key ids, session keys or process randomness.
        if installation is None:installation={TEST_KEY_ID:('current',b'0123456789abcdef0123456789abcdef')}
        if type(inventory_revision) is not int or inventory_revision<1 or type(installation) is not dict:raise ServiceUnavailable()
        for key,value in installation.items():
            if (type(key) is not str or not key.startswith('TEST_ONLY_TRIAGE_BINDING_')
                    or type(value) is not tuple or len(value)!=2
                    or value[0] not in ('current','lookup')
                    or type(value[1]) is not bytes or len(value[1])!=32):raise ServiceUnavailable()
        if sum(value[0]=='current' for value in installation.values())!=1:raise ServiceUnavailable()
        self._condition=threading.Condition()
        self._keys={key:value[1] for key,value in installation.items()}
        self._leases={key:0 for key in installation}
        self._states={key:value[0] for key,value in installation.items()}
        self._revision=inventory_revision
        self._tenant=None
    def _validate(self,tenant,purpose,revision):
        canonical_uuid(tenant)
        if purpose!=PURPOSE or type(revision) is not int or revision!=self._revision:raise ServiceUnavailable()
        if self._tenant is None:self._tenant=tenant
        if self._tenant!=tenant:raise ServiceUnavailable()
    def lease_current(self,tenant,purpose,inventory_revision,*,remaining_ms=None):
        with self._condition:
            self._validate(tenant,purpose,inventory_revision)
            current=[key for key,state in self._states.items() if state=='current']
            if len(current)!=1:raise ServiceUnavailable()
            return self.lease_lookup(tenant,purpose,current[0],inventory_revision)
    def lease_lookup(self,tenant,purpose,key_id,inventory_revision,*,remaining_ms=None):
        with self._condition:
            self._validate(tenant,purpose,inventory_revision)
            if key_id not in self._keys: raise ServiceUnavailable()
            self._leases[key_id]+=1
            return KeyLease(self,key_id)

    def reconcile_lifecycle(self,conn,*,tenant_id,retained,budget):
        if type(self) is not TestOnlyBindingKeyRing:raise ServiceUnavailable()
        budget.remaining_ms();return 0
    def rotate_or_retire(self,conn,**kwargs):
        return _test_only_key_transition(conn,keyring=self,**kwargs)


def rotate_or_retire_fictional_key(conn,*,tenant_id,keyring,new_key_id=None,
                                   synthetic_bytes=None,retire_key_id=None,retained=None,budget=None):
    """Dispatch an explicit fictional lifecycle; preserve each custody contract."""
    if not isinstance(keyring,FictionalKeyLifecycle):raise ServiceUnavailable()
    return keyring.rotate_or_retire(conn,tenant_id=tenant_id,new_key_id=new_key_id,
        synthetic_bytes=synthetic_bytes,retire_key_id=retire_key_id,retained=retained,budget=budget)


def _test_only_key_transition(conn,*,tenant_id,keyring,new_key_id=None,
                                   synthetic_bytes=None,retire_key_id=None,retained=None,budget=None):
    """Single-process TEST_ONLY inventory transition under exclusive fence.

    No live provider/key loader is implemented. Rotation is >=24h and retirement
    inventories ALL retained binding rows, not just visible/unexpired rows. Ring
    mutation is rolled back if the outer DB commit/deferred check fails.
    """
    tenant=canonical_uuid(tenant_id);budget=budget or Budget.start()
    if retained is None:raise ServiceUnavailable()
    if type(keyring) is not TestOnlyBindingKeyRing:raise ServiceUnavailable()
    if not conn.autocommit or conn.info.transaction_status!=psycopg.pq.TransactionStatus.IDLE:raise ServiceUnavailable()
    if (new_key_id is None)==(retire_key_id is None):raise ServiceUnavailable()
    if new_key_id is not None and (type(new_key_id) is not str
            or not new_key_id.startswith('TEST_ONLY_TRIAGE_BINDING_')
            or type(synthetic_bytes) is not bytes or len(synthetic_bytes)!=32):raise ServiceUnavailable()
    snapshot=None
    with ExitStack() as locks:
        try:
            with conn.transaction():
                with conn.cursor() as raw:
                    raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
                    cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget))
                    cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x',(tenant,))
                    control=_row(cur)
                    if not control or not control['synthetic'] or control['mode']!='ready':raise ServiceUnavailable()
                    retained.traffic_guard(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),local_receipt=_control_ready_receipt(control))
                    # Never hold this process mutex while WAITING for DB fence.
                    locks.enter_context(keyring._condition)
                    keyring._validate(tenant,PURPOSE,control['inventory_revision'])
                    while any(keyring._leases.values()):
                        keyring._condition.wait(budget.remaining_ms()/1000)
                    cur.execute('SELECT key_id,state,created_at FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s ORDER BY key_id',(tenant,PURPOSE));inventory=cur.fetchall()
                    if {key:state for key,state,_ in inventory}!=keyring._states:raise ServiceUnavailable()
                    snapshot=(dict(keyring._keys),dict(keyring._states),dict(keyring._leases),keyring._revision)
                    revision=control['inventory_revision']+1
                    if new_key_id is not None:
                        current=[(key,created) for key,state,created in inventory if state=='current']
                        if len(current)!=1 or new_key_id in keyring._keys:raise ServiceUnavailable()
                        if _now(cur)<current[0][1]+timedelta(seconds=SETTINGS['TC-KEY'][1]):raise ServiceUnavailable()
                        cur.execute("UPDATE spine.triage_command_keys_private SET state='lookup',inventory_revision=%s WHERE tenant_id=%s AND purpose=%s AND state='current'",(revision,tenant,PURPOSE))
                        cur.execute("INSERT INTO spine.triage_command_keys_private(tenant_id,purpose,key_id,state,inventory_revision,created_at) VALUES(%s,%s,%s,'current',%s,%s)",(tenant,PURPOSE,new_key_id,revision,_now(cur)))
                        keyring._states[current[0][0]]='lookup'
                        keyring._keys[new_key_id]=synthetic_bytes
                        keyring._states[new_key_id]='current';keyring._leases[new_key_id]=0
                    else:
                        if keyring._states.get(retire_key_id)!='lookup':raise ServiceUnavailable()
                        cur.execute('SELECT EXISTS(SELECT 1 FROM spine.triage_command_binding_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s)',(tenant,PURPOSE,retire_key_id))
                        if cur.fetchone()[0]:raise ServiceUnavailable()
                        cur.execute('DELETE FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s',(tenant,PURPOSE,retire_key_id))
                        del keyring._keys[retire_key_id];del keyring._states[retire_key_id];del keyring._leases[retire_key_id]
                    keyring._revision=revision
                    cur.execute('UPDATE spine.triage_command_retention_control SET inventory_revision=%s WHERE tenant_id=%s',(revision,tenant))
                    budget.remaining_ms()
        except Exception:
            if snapshot is not None:
                keyring._keys,keyring._states,keyring._leases,keyring._revision=snapshot
            raise ServiceUnavailable() from None


def digest_binding(lease,payload):
    return hmac.new(lease.bytes,b'libration/triage-command-binding/v1\0'+payload,hashlib.sha256).digest()


def effective_deadline(anchor,lifetime_seconds,pauses,*,shortened_at=None):
    """Registered clock derivation: union pauses clipped at each anchor.

    Recompute from original facts, never add the union to an already extended
    deadline. Open substantive pauses return None. This primitive does not own
    r4 restore-session barrier attribution or policy-revision reconciliation.
    """
    if anchor.tzinfo is None or type(lifetime_seconds) is not int or lifetime_seconds<1: raise ServiceUnavailable()
    def deadline(origin,seconds):
        intervals=[]
        for start,end in pauses:
            if start.tzinfo is None or (end is not None and end.tzinfo is None): raise ServiceUnavailable()
            if end is None: return None
            if end<start: raise ServiceUnavailable()
            if end>origin: intervals.append((max(start,origin),end))
        merged=[]
        for start,end in sorted(intervals):
            if merged and start<=merged[-1][1]:merged[-1]=(merged[-1][0],max(end,merged[-1][1]))
            else:merged.append((start,end))
        due=origin+timedelta(seconds=seconds)
        for start,end in merged:
            # A pause that begins only after the subject already became due
            # does not retroactively renew its effective retention lifetime.
            if start<due:due+=end-start
        return due
    original=deadline(anchor,lifetime_seconds)
    if original is None:return None
    if shortened_at is not None:
        shortened=deadline(shortened_at,SETTINGS['TC-BIND'][1])
        if shortened is None:return None
        return min(original,shortened)
    return original


@dataclass
class Budget:
    end: float
    @classmethod
    def start(cls):return cls(time.monotonic()+SETTINGS['TC-DB'][1][2]/1000)
    def remaining_ms(self):
        remaining=int((self.end-time.monotonic())*1000)
        if remaining<=0:raise ServiceUnavailable()
        return remaining
    def apply(self,cur):
        left=self.remaining_ms()
        cur.execute("SELECT set_config('lock_timeout',%s,true),set_config('statement_timeout',%s,true)",
                    (str(min(SETTINGS['TC-DB'][1][0],left))+'ms',str(min(SETTINGS['TC-DB'][1][1],left))+'ms'))


class _BudgetConnection:
    """Only a remaining-budget adapter for existing performer SQL, no bus."""
    def __init__(self,raw,budget):self.raw=raw;self.budget=budget
    def __getattr__(self,name):return getattr(self.raw,name)
    def cursor(self,*args,**kwargs):return _BudgetCursor(self.raw.cursor(*args,**kwargs),self.budget,self)


class _BudgetCursor:
    def __init__(self,raw,budget,connection):
        self.raw=raw;self.budget=budget;self.connection=connection
    def __getattr__(self,name):return getattr(self.raw,name)
    def __enter__(self):self.raw.__enter__();return self
    def __exit__(self,*args):return self.raw.__exit__(*args)
    def execute(self,query,params=None):
        # Timeout values go through parameters; never request text/exception
        # content. The budget is recomputed before EVERY statement, including
        # the existing performer's nested cursors. No next SQL after exhaustion.
        left=self.budget.remaining_ms()
        self.raw.execute("SELECT set_config('lock_timeout',%s,true),set_config('statement_timeout',%s,true)",
                         (str(min(SETTINGS['TC-DB'][1][0],left))+'ms',
                          str(min(SETTINGS['TC-DB'][1][1],left))+'ms'))
        return self.raw.execute(query,params)


# Logical recovery access is independent of physical purge lag. The same
# statement computes effective age, clipping and unioning pauses at its own
# observation instant. Once age reaches the bound, later holds cannot revive it.
_RECOVERY_ELIGIBILITY = """
AND EXISTS(
 SELECT 1 FROM spine.triage_command_clock_basis_private b
 JOIN spine.retention_clocks rc ON rc.tenant_id=b.tenant_id AND rc.clock_id=b.clock_id
 WHERE b.tenant_id=c.tenant_id AND b.clock_id=c.recover_clock_id
 AND b.subject_id=c.command_id AND rc.subject_ref=c.command_id::text
 AND b.data_class='triage_command_recovery_private' AND rc.data_class=b.data_class
 AND b.policy_ref='TC-2026-10-16-v1' AND rc.policy_ref=b.policy_ref
 AND b.anchor_at=c.prepare_at AND b.lifetime_seconds=604800 AND b.safety_revision>0
 AND b.policy_revision=CASE WHEN b.shortened_at IS NULL THEN 1 ELSE 2 END
 AND (b.shortened_at IS NULL OR b.shortened_at>=b.anchor_at)
 AND ((b.shortened_at IS NULL AND NOT EXISTS(SELECT 1 FROM spine.triage_command_events_private e
       WHERE e.tenant_id=c.tenant_id AND e.command_id=c.command_id AND e.event_kind='acknowledged'))
      OR EXISTS(SELECT 1 FROM spine.triage_command_events_private e WHERE e.tenant_id=c.tenant_id
       AND e.command_id=c.command_id AND e.event_kind='acknowledged' AND e.observed_at=b.shortened_at))
 AND NOT EXISTS(SELECT 1 FROM spine.retention_pauses p WHERE p.tenant_id=b.tenant_id AND p.clock_id=b.clock_id
       AND (p.cause NOT IN ('hold','discovery','restore','exit') OR p.resumed_at<p.paused_at))
 AND rc.state=CASE WHEN EXISTS(SELECT 1 FROM spine.retention_pauses p WHERE p.tenant_id=b.tenant_id
       AND p.clock_id=b.clock_id AND p.resumed_at IS NULL) THEN 'paused' ELSE 'running' END
 AND (
  WITH observed AS (SELECT statement_timestamp() AS at),
  origins AS (
   SELECT b.anchor_at AS origin,b.lifetime_seconds AS lifetime
   UNION ALL SELECT b.shortened_at,86400::bigint WHERE b.shortened_at IS NOT NULL
  ), pieces AS (
   SELECT o.origin,o.lifetime,greatest(p.paused_at,o.origin) AS lo,
          least(coalesce(p.resumed_at,v.at),v.at) AS hi
   FROM origins o CROSS JOIN observed v JOIN spine.retention_pauses p
    ON p.tenant_id=b.tenant_id AND p.clock_id=b.clock_id
   WHERE p.paused_at<v.at AND coalesce(p.resumed_at,v.at)>o.origin
  ), preceding AS (
   SELECT *,max(hi) OVER(PARTITION BY origin,lifetime ORDER BY lo,hi
      ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prior_hi FROM pieces
  ), islands AS (
   SELECT *,sum(CASE WHEN prior_hi>=lo THEN 0 ELSE 1 END)
      OVER(PARTITION BY origin,lifetime ORDER BY lo,hi) AS island FROM preceding
  ), merged AS (
   SELECT origin,lifetime,island,min(lo) AS lo,max(hi) AS hi FROM islands
   GROUP BY origin,lifetime,island
  ), ages AS (
   SELECT o.origin,o.lifetime,coalesce(sum(m.hi-m.lo),interval '0 seconds') AS frozen
   FROM origins o LEFT JOIN merged m ON m.origin=o.origin AND m.lifetime=o.lifetime
   GROUP BY o.origin,o.lifetime
  )
  SELECT bool_and(v.at>=a.origin AND (v.at-a.origin)-a.frozen<a.lifetime*interval '1 second')
   AND (rc.state='paused' OR rc.expires_at=min(a.origin+a.lifetime*interval '1 second'+a.frozen))
  FROM ages a CROSS JOIN observed v
 )
)
"""

# One authorization statement: every current report/default shield; original
# card and ALL captured-source current cards unshredded; no queue terminal filter.
_DISCLOSURE = """
c.family='triage' AND c.tenant_id=%s AND c.owner_operator_id=%s
AND EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=c.tenant_id AND o.operator_id=c.owner_operator_id AND o.active)
AND EXISTS(SELECT 1 FROM spine.cards k WHERE k.tenant_id=c.tenant_id AND k.card_id=c.card_id)
AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id AND r.card_id=c.card_id)
AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id AND r.card_id=c.card_id AND r.shield_level IS DISTINCT FROM 'default')
AND NOT EXISTS(SELECT 1 FROM spine.dek_registry d WHERE d.tenant_id=c.tenant_id AND d.card_id=c.card_id AND d.shredded_at IS NOT NULL)
AND EXISTS(SELECT 1 FROM spine.triage_command_sources_private p WHERE p.tenant_id=c.tenant_id AND p.command_id=c.command_id)
AND NOT EXISTS(SELECT 1 FROM spine.triage_command_sources_private p
 LEFT JOIN spine.reports r ON r.tenant_id=p.tenant_id AND r.report_id=p.report_id
 WHERE p.tenant_id=c.tenant_id AND p.command_id=c.command_id AND
 (r.report_id IS NULL OR r.shield_level IS DISTINCT FROM 'default'
  OR NOT EXISTS(SELECT 1 FROM spine.cards k WHERE k.tenant_id=r.tenant_id AND k.card_id=r.card_id)
  OR EXISTS(SELECT 1 FROM spine.dek_registry d WHERE d.tenant_id=r.tenant_id AND d.card_id=r.card_id AND d.shredded_at IS NOT NULL)))
""" + _RECOVERY_ELIGIBILITY
_CAPTURE="""
SELECT ARRAY(SELECT r.report_id FROM spine.reports r WHERE r.tenant_id=k.tenant_id AND r.card_id=k.card_id ORDER BY r.report_id LIMIT 257)
FROM spine.cards k JOIN spine.tenants t USING(tenant_id)
WHERE k.tenant_id=%s AND k.card_id=%s AND t.synthetic
AND EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=k.tenant_id AND o.operator_id=%s AND o.active)
AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=k.tenant_id AND r.card_id=k.card_id)
AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=k.tenant_id AND r.card_id=k.card_id AND r.shield_level IS DISTINCT FROM 'default')
AND NOT EXISTS(SELECT 1 FROM spine.dek_registry d WHERE d.tenant_id=k.tenant_id AND d.card_id=k.card_id AND d.shredded_at IS NOT NULL)
"""


def _row(cur):
    result=cur.fetchone()
    return None if result is None else dict(zip([d.name for d in cur.description],result))


def _now(cur):cur.execute('SELECT clock_timestamp()');return cur.fetchone()[0]


class _ClockSafetySource:
    """Private actual R read, reusable only by this same fenced clock cohort."""
    def __init__(self,cur,tenant,retained):
        if type(cur) is not _BudgetCursor or retained is None:raise ServiceUnavailable()
        self.cur=cur;self.tenant=tenant;self.retained=retained;self.budget=cur.budget
        self.admissions=retained.pending_admissions(tenant,remaining_ms=cur.budget.remaining_ms())
        self.snapshot=retained.safety_snapshot(tenant,remaining_ms=cur.budget.remaining_ms())
        cur.budget.remaining_ms()


def _clock(cur,tenant,subject,kind,anchor,seconds,*,clock_id=None,retained=None,
           _safety_source=None):
    # Internal sync reuse is actual source DATA from the same fenced invocation;
    # it avoids rescanning full R once for every accounting clock in its cohort.
    context=getattr(cur,'_storage_context',None)
    if context is not None and retained is None:
        context._check_storage(conn=cur.connection.raw,tenant=tenant,budget=cur.budget)
        retained=_storage_retained(context._owner._joint.retained,context)
    source=_safety_source
    if source is not None:
        if (type(source) is not _ClockSafetySource or source.cur is not cur
                or source.tenant!=tenant or source.retained is not retained
                or source.budget is not cur.budget):raise ServiceUnavailable()
        cur.budget.remaining_ms()
    elif retained is not None:source=_ClockSafetySource(cur,tenant,retained)
    admissions=[] if source is None else source.admissions
    snapshot=None if source is None else source.snapshot
    clock=clock_id or str(uuid.uuid4())
    cur.execute('INSERT INTO spine.retention_clocks(tenant_id,clock_id,subject_ref,data_class,policy_ref,expires_at) VALUES(%s,%s,%s,%s,%s,%s)',(tenant,clock,subject,kind,POLICY_REF,anchor+timedelta(seconds=seconds)))
    cur.execute('INSERT INTO spine.triage_command_clock_basis_private(tenant_id,clock_id,subject_id,data_class,anchor_at,lifetime_seconds,policy_ref,safety_revision) VALUES(%s,%s,%s,%s,%s,%s,%s,(SELECT safety_revision FROM spine.triage_command_retention_control WHERE tenant_id=%s))',(tenant,clock,subject,kind,anchor,seconds,POLICY_REF,tenant))
    cur.execute("SELECT session_id,entry_at FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND state='reconciling'",(tenant,));active=cur.fetchone()
    if active and retained is None:raise ServiceUnavailable()
    restore_ids={v['session_id'] for v in admissions}
    if active:restore_ids.add(str(active[0]))
    # Preserve the legacy None local-only form. With actual R, independent OPEN
    # also protects a new clock after local rollback or before retained CLOSE ACK.
    cur.execute('SELECT safety_id,cause,opened_at FROM spine.triage_command_safety_private WHERE tenant_id=%s AND clock_id IS NULL AND closed_at IS NULL',(tenant,))
    inherited={str(identity):(cause,max(anchor,opened)) for identity,cause,opened in cur.fetchall()}
    if set(inherited)&restore_ids:raise ServiceUnavailable()
    if snapshot is not None:
        seen=set()
        for interval in snapshot['intervals']:
            cur.budget.remaining_ms();opened=interval['open'];identity=opened['safety_id']
            if identity in seen or opened['tenant']!=tenant:raise ServiceUnavailable()
            seen.add(identity)
            if identity in restore_ids:
                if opened['cause']!='restore' or opened['clock_id'] is not None:raise ServiceUnavailable()
                continue  # Native restore membership is written separately below.
            if interval['close'] is not None or opened['clock_id'] is not None:continue
            value=(opened['cause'],max(anchor,_parse_stamp(opened['observed_at'])))
            if identity in inherited and inherited[identity]!=value:raise ServiceUnavailable()
            inherited[identity]=value
    for identity,(cause,opened) in sorted(inherited.items()):
        cur.budget.remaining_ms();pause=str(uuid.uuid5(uuid.UUID(identity),clock))
        cur.execute('INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,%s,%s)',(tenant,pause,clock,cause,opened))
        cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(tenant,clock))
    owners={}
    if active:owners[str(active[0])]=max(anchor,active[1])
    for pending in admissions:
        if not any(v['clock_id']==clock for v in pending['barriers']):
            owners[pending['session_id']]=max(anchor,_parse_stamp(pending['entry_at']))
    for identity,entered in sorted(owners.items()):
        prior=[v for v in retained.restore_barriers(tenant,identity,remaining_ms=cur.budget.remaining_ms()) if v['clock_id']==clock]
        if len(prior)>1:raise ServiceUnavailable()
        if prior:
            if _parse_stamp(prior[0]['entered_at'])!=entered:raise ServiceUnavailable()
            pause=prior[0]['pause_id']
        else:pause=str(uuid.uuid4())
        retained.register_restore_barrier({'tenant':tenant,'session_id':identity,'clock_id':clock,
            'pause_id':pause,'entered_at':entered.astimezone(timezone.utc).isoformat()},remaining_ms=cur.budget.remaining_ms())
        cur.execute("INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,'restore',%s)",(tenant,pause,clock,entered))
        if active and str(active[0])==identity:
            cur.execute('INSERT INTO spine.triage_command_restore_barriers_private(tenant_id,session_id,pause_id,clock_id,entered_at) VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,identity,pause,clock,entered))
            cur.execute('SELECT clock_id,entered_at,closed_at FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s AND pause_id=%s',(tenant,identity,pause));check=cur.fetchone()
            if not check or str(check[0])!=clock or check[1]!=entered or check[2] is not None:raise ServiceUnavailable()
        cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(tenant,clock))
    cur.budget.remaining_ms();return clock


def _audit(cur,tenant,owner,purpose,targets,*,retained=None,family="triage"):
    audit=str(uuid.uuid4());observed=_now(cur)
    clock=_clock(cur,tenant,audit,'triage_command_access_private',observed,SETTINGS['TC-AUDIT'][1],retained=retained)
    cur.execute('INSERT INTO spine.triage_command_access_private(tenant_id,audit_id,requester_operator_id,purpose,observed_at,disposition,clock_id,family) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(tenant,audit,owner,purpose,observed,'disclosed' if targets else 'unavailable',clock,family))
    for command in targets:
        cur.execute('INSERT INTO spine.triage_command_access_targets_private(tenant_id,audit_id,command_id) VALUES(%s,%s,%s)',(tenant,audit,command))


def _result(command,outcome):
    return {'command_id':str(command['command_id']),'card_id':str(command['card_id']),
            'operation':command['operation'],'outcome':outcome}


class CommandService:
    """Injected fictional store core. No startup/key/retention activation."""
    def __init__(self,keyring=None,*,retained=None):
        self.family="triage";self.purpose=PURPOSE;self.disclosure=_DISCLOSURE;self.capture=_CAPTURE
        self.keyring=keyring or BindingKeyRing();self.retained=retained

    minimum_sources=1
    domain_refusals=(performer.TriageDomainRefused,ActionRefused)
    validate_request=staticmethod(validate_request)
    binding_bytes=staticmethod(binding_bytes)
    digest_binding=staticmethod(digest_binding)

    def perform(self,cur,command,body,kwargs,receipt):
        if command['operation']=='ratify':performer.ratify(cur.connection,**kwargs,**body['claims'])
        else:performer.dispose_not_campus(cur.connection,**kwargs,**body['claims'])
        if len(receipt)!=1 or set(receipt[0])!={'staging_id','literal'}:raise ServiceUnavailable()

    def committed_evidence(self,cur,tenant,command):
        cur.execute("SELECT 1 FROM spine.triage_command_events_private e JOIN spine.event_staging s USING(tenant_id,staging_id) WHERE e.tenant_id=%s AND e.command_id=%s AND e.event_kind='committed' AND s.card_id=%s AND s.literal=ANY(%s) AND s.payload->>'operator_command_id'=%s",(tenant,command['command_id'],command['card_id'],list(performer.REFINEMENT['operator_ratify' if command['operation']=='ratify' else 'early_not_campus']),str(command['command_id'])))
        return cur.fetchone() is not None

    def admit_family(self,cur,tenant,control,budget):
        pass

    def verify_context(self,cur,tenant,owner,scope_context):
        """Verify under the outer transaction; default triage semantics unchanged."""
        if scope_context is not None:
            if (not isinstance(scope_context,report_surface.ScopeContext)
                    or scope_context.operator_id != owner):raise ServiceUnavailable()
            report_surface.require_scope(cur,tenant,scope_context)
        return None

    def admit_preparation(self,cur,tenant,owner,body,admission):
        """Family hook for NEW creation only, never replay/recovery/cancel/ACK."""
        pass

    def match_admitted(self,cur,tenant,owner,command,body,control,leases,admission):
        """Request-local match seam; default triage/schema1 bytes stay exact."""
        return self._match(cur,tenant,owner,command,body,control,leases)

    def perform_admitted(self,cur,command,body,kwargs,receipt,admission):
        """Family hook called only at the existing still-prepared performer seam."""
        return self.perform(cur,command,body,kwargs,receipt)

    def handle(self,conn,*,tenant_id,operator_id,route,body,scope_context=None):
        body=self.validate_request(route,body);tenant=canonical_uuid(tenant_id);owner=canonical_uuid(operator_id)
        budget=Budget.start()
        while True:
            try:return self._attempt(conn,tenant,owner,route,body,budget,scope_context)
            except _AssociationChanged:
                # The failed association check ran before body matching or
                # performer invocation. Rollback/lease release already finished;
                # restart from control, never acquire an earlier missing clock.
                budget.remaining_ms()

    def _attempt(self,conn,tenant,owner,route,body,budget,scope_context=None):
        error=None;answer=None
        # Entry must be an outer transaction. A savepoint is not a commit.
        if not conn.autocommit or conn.info.transaction_status!=psycopg.pq.TransactionStatus.IDLE:raise ServiceUnavailable()
        try:
            with ExitStack() as leases:
                with conn.transaction():
                    with conn.cursor() as raw:
                        raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
                        proxy=_BudgetConnection(conn,budget)
                        cur=_BudgetCursor(raw,budget,proxy)
                        cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR SHARE OF x,t',(tenant,));control=_row(cur)
                        if not control or not control['synthetic'] or control['settings_sha256']!=SETTINGS_RECORD_SHA256:raise ServiceUnavailable()
                        cur.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                        admission=self.verify_context(cur,tenant,owner,scope_context)
                        if control['mode']!='ready' and route!='recover':raise ServiceUnavailable()
                        if self.retained is None:raise ServiceUnavailable()
                        self.keyring.admit_command(cur,tenant,control,retained=self.retained,budget=budget)
                        self.admit_family(cur,tenant,control,budget)
                        active_session=None
                        if control['mode']=='reconciling':
                            cur.execute("SELECT session_id FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND target_epoch=%s AND state='reconciling'",(tenant,control['restore_epoch']))
                            row=cur.fetchone()
                            if row is None:raise ServiceUnavailable()
                            active_session=str(row[0])
                        self.retained.traffic_guard(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),
                            local_receipt=None if active_session is not None else _control_ready_receipt(control),active_session=active_session)
                        cur.execute('SELECT handle FROM spine.operators WHERE tenant_id=%s AND operator_id=%s AND active FOR SHARE',(tenant,owner));op=cur.fetchone()
                        if op is None:raise CommandUnavailable()
                        try:
                            if route=='discover':
                                answer=self._discover(cur,tenant,owner,body,control)
                            else:
                                answer,error=self._point(cur,tenant,owner,op[0],control,route,body,leases,budget,admission)
                        except CommandUnavailable:
                            answer,error=None,CommandUnavailable()
                        targets=[] if answer is None else ([v['command_id'] for v in answer['commands']] if route=='discover' else [answer['command_id']])
                        _audit(cur,tenant,owner,PURPOSES[route],targets,retained=self.retained,family=self.family)
                        if answer is not None:
                            disclosed=answer['commands'] if route=='discover' else [answer]
                            ids=[v['command_id'] for v in disclosed]
                            cur.execute('SELECT c.command_id FROM spine.triage_commands_private c WHERE '+self.disclosure+' AND c.command_id=ANY(%s::uuid[])',(tenant,owner,ids))
                            if {str(r[0]) for r in cur.fetchall()}!=set(ids):raise CommandUnavailable()
                        budget.remaining_ms()
                # Lease stays live through OUTER commit/deferred checks.
                # A commit that finishes beyond the supervised budget is an
                # unknown transport result, not a fabricated rollback/refusal.
                budget.remaining_ms()
            if error:raise error
            return answer
        except (_AssociationChanged,CommandUnavailable,BindingMismatch,CommandNotFinal):raise
        except Exception:raise ServiceUnavailable() from None

    def _discover(self,cur,tenant,owner,body,control):
        after=body.get('after_command_id')
        if after:
            cur.execute('SELECT c.command_id FROM spine.triage_commands_private c JOIN spine.triage_command_slots_private s USING(tenant_id,command_id) WHERE '+self.disclosure+' AND c.command_id=%s',(tenant,owner,after))
            if cur.fetchone() is None:raise CommandUnavailable()
        cur.execute('SELECT c.* FROM spine.triage_commands_private c JOIN spine.triage_command_slots_private s USING(tenant_id,command_id) WHERE '+self.disclosure+' AND (%s::uuid IS NULL OR c.command_id>%s::uuid) ORDER BY c.command_id LIMIT %s',(tenant,owner,after,after,SETTINGS['TC-PAGE'][1]+1))
        rows=[dict(zip([d.name for d in cur.description],r)) for r in cur.fetchall()]
        more=len(rows)>SETTINGS['TC-PAGE'][1];rows=rows[:SETTINGS['TC-PAGE'][1]]
        result=[_result(r,self._outcome(cur,tenant,r,control)) for r in rows]
        return {'commands':result,'next_command_id':result[-1]['command_id'] if more else None}

    def _outcome(self,cur,tenant,command,control=None):
        cur.execute('SELECT event_kind FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s',(tenant,command['command_id']))
        events={r[0] for r in cur.fetchall()}
        if 'restore_indeterminate' in events:return 'indeterminate'
        if control and (control['mode']!='ready' or command['restore_epoch']!=control['restore_epoch']):
            if control['mode']=='ready' and 'committed' in events:
                if self.committed_evidence(cur,tenant,command):return 'committed'
            return 'indeterminate'
        return next((v for v in FINAL if v in events),'prepared')

    def _lock_group(self,cur,tenant,owner,body,prepare):
        card=body['card_id'];command=body.get('command_id')
        # Read candidate associations only after fence. Lock ALL existing clocks
        # before suffix rows; changed associations abort, never acquire backwards.
        if command:
            cur.execute('SELECT c.command_id,c.recover_clock_id,b.binding_clock_id FROM spine.triage_commands_private c LEFT JOIN spine.triage_command_binding_private b USING(tenant_id,command_id) WHERE c.tenant_id=%s AND c.owner_operator_id=%s AND c.card_id=%s AND c.command_id=%s AND c.family=%s',(tenant,owner,card,command,self.family))
        else:
            cur.execute('SELECT c.command_id,c.recover_clock_id,b.binding_clock_id FROM spine.triage_command_slots_private s JOIN spine.triage_commands_private c USING(tenant_id,command_id) LEFT JOIN spine.triage_command_binding_private b USING(tenant_id,command_id) WHERE s.tenant_id=%s AND s.owner_operator_id=%s AND s.card_id=%s AND s.family=%s',(tenant,owner,card,self.family))
        candidate=cur.fetchone();clocks=set()
        if candidate:clocks={str(v) for v in candidate[1:] if v is not None}
        for clock in sorted(clocks):
            cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE',(tenant,clock))
            if cur.fetchone() is None:raise ServiceUnavailable()
        if prepare:
            # This precheck does not confer disclosure; the actual source
            # capture/authorization still occurs in one statement after slot
            # admission. Avoid an FK error distinguishing absent card input.
            cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(tenant,card))
            if cur.fetchone() is None:raise CommandUnavailable()
            cur.execute('INSERT INTO spine.triage_command_slots_private(tenant_id,owner_operator_id,card_id,family) VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,owner,card,self.family))
        cur.execute('SELECT command_id FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family=%s FOR UPDATE',(tenant,owner,card,self.family));slot=cur.fetchone()
        if command is None:command=str(slot[0]) if slot and slot[0] else None
        if command is None:return None
        cur.execute('SELECT c.*,b.binding_clock_id FROM spine.triage_commands_private c LEFT JOIN spine.triage_command_binding_private b USING(tenant_id,command_id) WHERE c.tenant_id=%s AND c.owner_operator_id=%s AND c.card_id=%s AND c.command_id=%s AND c.family=%s FOR UPDATE OF c',(tenant,owner,card,command,self.family));locked=_row(cur)
        if locked:
            actual={str(v) for v in (locked['recover_clock_id'],locked['binding_clock_id']) if v is not None}
            if actual!=clocks:raise _AssociationChanged()
        return locked

    def replace_expired_slot_for_new(self,cur,tenant,owner,command,body):
        return command

    def _point(self,cur,tenant,owner,handle,control,route,body,leases,budget,admission=None):
        command=self._lock_group(cur,tenant,owner,body,route=='prepare')
        if route=='prepare' and command is not None:
            command=self.replace_expired_slot_for_new(cur,tenant,owner,command,body)
        if command is None:
            if route!='prepare':return None,CommandUnavailable()
            self.admit_preparation(cur,tenant,owner,body,admission)
            return self._prepare(cur,tenant,owner,body,control,leases),None
        cur.execute('SELECT c.command_id FROM spine.triage_commands_private c WHERE '+self.disclosure+' AND c.command_id=%s',(tenant,owner,command['command_id']))
        if cur.fetchone() is None:return None,CommandUnavailable()
        outcome=self._outcome(cur,tenant,command,control)
        if route in ('prepare','execute'):
            if outcome=='indeterminate':return None,CommandUnavailable()
            try:self.match_admitted(cur,tenant,owner,command,body,control,leases,admission)
            except BindingMismatch:return None,BindingMismatch()
            except CommandUnavailable:return None,CommandUnavailable()
        if route!='execute' and outcome=='prepared' and _now(cur)>=command['execute_until']:
            self._final(cur,tenant,command,'expired',None)
            outcome='expired'
        if route=='recover':return _result(command,outcome),None
        if route=='prepare':return _result(command,outcome),None
        if route=='acknowledge':
            if outcome not in FINAL:return None,CommandNotFinal()
            now=_now(cur)
            cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,'acknowledged',%s) ON CONFLICT DO NOTHING",(tenant,command['command_id'],now))
            if cur.rowcount:
                # All existing group clocks are already locked. ACK shortening
                # is committed with its event; intent alone cannot shorten.
                cur.execute('UPDATE spine.triage_command_clock_basis_private SET shortened_at=%s,policy_revision=policy_revision+1 WHERE tenant_id=%s AND clock_id=%s',(now,tenant,command['recover_clock_id']))
                self._recompute_clock(cur,tenant,command['recover_clock_id'])
            cur.execute('DELETE FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family=%s AND command_id=%s',(tenant,owner,command['card_id'],self.family,command['command_id']))
        elif outcome=='prepared':
            if route=='cancel':outcome='cancelled'
            else:
                # Strong lock before the expiry observation; legacy performer
                # reacquisition is reentrant, not another card-lock wait.
                cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',(tenant,command['card_id']))
                if cur.fetchone() is None:return None,CommandUnavailable()
                cur.execute('SELECT c.command_id FROM spine.triage_commands_private c WHERE '+self.disclosure+' AND c.command_id=%s',(tenant,owner,command['command_id']))
                if cur.fetchone() is None:return None,CommandUnavailable()
                budget.apply(cur);now=_now(cur)
                if now>=command['execute_until']:outcome='expired'
                else:
                    receipt=[]
                    try:
                        with cur.connection.transaction():
                            kwargs=dict(tenant_id=tenant,card_id=str(command['card_id']),actor_ref=handle,staged_receipt=receipt,operator_command_id=str(command['command_id']))
                            self.perform_admitted(cur,command,body,kwargs,receipt,admission)
                            if len(receipt)!=1:raise ServiceUnavailable()
                        outcome='committed'
                    except self.domain_refusals:outcome='refused';receipt=[]
                    if outcome=='committed':
                        self._final(cur,tenant,command,outcome,receipt[0])
                        return _result(command,outcome),None
            self._final(cur,tenant,command,outcome,None)
        return _result(command,outcome),None

    def _match(self,cur,tenant,owner,command,body,control,leases):
        if command['operation']!=body['operation']:raise BindingMismatch()
        if _now(cur)>=command['prepare_at']+timedelta(seconds=SETTINGS['TC-BIND'][1]):raise CommandUnavailable()
        cur.execute('SELECT purpose,key_id,digest FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(tenant,command['command_id']));binding=_row(cur)
        if not binding or binding["purpose"]!=self.purpose:raise CommandUnavailable()
        cur.execute('SELECT state FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND key_id=%s',(tenant,self.purpose,binding['key_id']))
        if cur.fetchone() is None:raise ServiceUnavailable()
        lease=leases.enter_context(self.keyring.lease_lookup(tenant,self.purpose,binding['key_id'],control['inventory_revision'],remaining_ms=cur.budget.remaining_ms()))
        cur.execute('SELECT report_id FROM spine.triage_command_sources_private WHERE tenant_id=%s AND command_id=%s ORDER BY report_id',(tenant,command['command_id']));sources=[str(r[0]) for r in cur.fetchall()]
        payload=self.binding_bytes(tenant,owner,str(command['card_id']),str(command['command_id']),body['operation'],sources,body['claims'])
        if not hmac.compare_digest(bytes(binding['digest']),self.digest_binding(lease,payload)):raise BindingMismatch()

    def _prepare(self,cur,tenant,owner,body,control,leases):
        cur.execute(self.capture,(tenant,body['card_id'],owner));capture=cur.fetchone()
        if capture is None or not self.minimum_sources<=len(capture[0])<=SETTINGS['TC-SOURCES'][1]:
            # Remove temporary placeholder before unavailable audit/commit.
            cur.execute('DELETE FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family=%s AND command_id IS NULL',(tenant,owner,body['card_id'],self.family))
            raise CommandUnavailable()
        sources=[str(v) for v in capture[0]]
        lease=leases.enter_context(self.keyring.lease_current(tenant,self.purpose,control['inventory_revision'],remaining_ms=cur.budget.remaining_ms()))
        cur.execute("SELECT key_id FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND state='current'",(tenant,self.purpose))
        key=cur.fetchone()
        if key is None or key[0]!=lease.key_id:raise ServiceUnavailable()
        command=str(uuid.uuid4());observed=_now(cur)
        recovery=_clock(cur,tenant,command,'triage_command_recovery_private',observed,SETTINGS['TC-RECOVER'][1],retained=self.retained)
        binding_clock=_clock(cur,tenant,command,'triage_command_binding_private',observed,SETTINGS['TC-BIND'][1],retained=self.retained)
        payload=self.binding_bytes(tenant,owner,body['card_id'],command,body['operation'],sources,body['claims'])
        cur.execute('INSERT INTO spine.triage_commands_private(tenant_id,command_id,owner_operator_id,card_id,operation,version,prepare_at,execute_until,recover_clock_id,restore_epoch,family,captured_source_count) VALUES(%s,%s,%s,%s,%s,1,%s,%s,%s,%s,%s,%s)',(tenant,command,owner,body['card_id'],body['operation'],observed,observed+timedelta(seconds=SETTINGS['TC-EXEC'][1]),recovery,control['restore_epoch'],self.family,len(sources)))
        for source in sources:cur.execute('INSERT INTO spine.triage_command_sources_private VALUES(%s,%s,%s)',(tenant,command,source))
        cur.execute('INSERT INTO spine.triage_command_binding_private VALUES(%s,%s,1,%s,%s,%s,%s)',(tenant,command,self.purpose,lease.key_id,self.digest_binding(lease,payload),binding_clock))
        cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,'prepared',%s)",(tenant,command,observed))
        cur.execute("UPDATE spine.triage_command_slots_private SET command_id=%s,status='prepared' WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND family=%s",(command,tenant,owner,body['card_id'],self.family))
        return _result({'command_id':command,'card_id':body['card_id'],'operation':body['operation']},'prepared')

    def _final(self,cur,tenant,command,outcome,staging):
        if isinstance(staging,dict):staging=staging["staging_id"]
        if outcome=='committed':
            cur.execute("SELECT 1 FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s AND card_id=%s AND literal=ANY(%s) AND payload->>'operator_command_id'=%s",(tenant,staging,command['card_id'],list(performer.REFINEMENT['operator_ratify' if command['operation']=='ratify' else 'early_not_campus']),str(command['command_id'])))
            if cur.fetchone() is None:raise ServiceUnavailable()
        cur.execute('INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at,staging_id) VALUES(%s,%s,%s,clock_timestamp(),%s)',(tenant,command['command_id'],outcome,staging))
        cur.execute('UPDATE spine.triage_command_slots_private SET status=%s WHERE tenant_id=%s AND command_id=%s',(outcome,tenant,command['command_id']))

    def _recompute_clock(self,cur,tenant,clock):
        cur.execute('SELECT anchor_at,lifetime_seconds,shortened_at FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(tenant,clock));basis=cur.fetchone()
        cur.execute('SELECT paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s',(tenant,clock));pauses=cur.fetchall()
        deadline=effective_deadline(basis[0],basis[1],pauses,shortened_at=basis[2])
        if deadline is not None:cur.execute('UPDATE spine.retention_clocks SET expires_at=%s WHERE tenant_id=%s AND clock_id=%s',(deadline,tenant,clock))

@dataclass
class MaintenanceProgress:
    committed_command_groups:int=0
    committed_audit_groups:int=0
    committed_accounting_groups:int=0
    stayed_groups:int=0
    visit_budget_exhausted:bool=False
    def report(self):return {name:getattr(self,name) for name in self.__dataclass_fields__}


def validate_worker_progress(report):
    fields={'committed_command_groups','committed_audit_groups',
            'committed_accounting_groups','stayed_groups','visit_budget_exhausted'}
    if type(report) is not dict or report.keys()!=fields:raise ServiceUnavailable()
    for field in fields-{'visit_budget_exhausted'}:
        if type(report[field]) is not int or not 0<=report[field]<=SETTINGS['TC-PURGE'][1]:raise ServiceUnavailable()
    if type(report['visit_budget_exhausted']) is not bool:raise ServiceUnavailable()
    if sum(report[k] for k in fields-{'visit_budget_exhausted'})>SETTINGS['TC-PURGE'][1]:raise ServiceUnavailable()
    return dict(report)


class CommandMaintenanceWorld(psycopg.OperationalError):
    def __init__(self):super().__init__('command maintenance unavailable')
class CommandRestoreWorld(psycopg.OperationalError):
    def __init__(self):super().__init__('command restore unavailable')


def _command_worker_boundary(conn,tenant_id,task,*,restore=False):
    sentence='command restore unavailable' if restore else 'command maintenance unavailable'
    world=CommandRestoreWorld if restore else CommandMaintenanceWorld
    progress=MaintenanceProgress();budget=Budget.start()
    def idle():
        return (not conn.closed and conn.autocommit
                and conn.info.transaction_status==psycopg.pq.TransactionStatus.IDLE)
    def close_world():
        try:conn.close()
        except Exception:pass
        # Safe earlier committed progress can otherwise disappear when the beat
        # aborts. No subject ids, exception text/class or fixture records cross.
        try:report=validate_worker_progress(progress.report())
        except Exception:report=None
        if report is not None and sum(v for v in report.values() if type(v) is int):
            import logging
            logging.getLogger(__name__).warning('%s %s',sentence,json.dumps(report,sort_keys=True))
        raise world() from None
    try:
        if not idle():close_world()
        task.visit(conn,tenant_id=tenant_id,budget=budget,progress=progress)
        if time.monotonic()>=budget.end:progress.visit_budget_exhausted=True
        if not idle():close_world()
        return validate_worker_progress(progress.report())
    except (CommandMaintenanceWorld,CommandRestoreWorld):raise
    except Exception:
        if time.monotonic()>=budget.end:progress.visit_budget_exhausted=True
        try:
            conn.rollback()
            if not idle():close_world()
        except (CommandMaintenanceWorld,CommandRestoreWorld):raise
        except Exception:close_world()
        # Import only at the boundary to avoid a worker/commands import cycle.
        from packages.spine.worker import _Partial
        try:report=validate_worker_progress(progress.report())
        except Exception:close_world()
        raise _Partial(report,sentence) from None


def command_maintenance_for_worker(conn,*,tenant_id,maintenance):
    return _command_worker_boundary(conn,tenant_id,maintenance)


def command_restore_for_worker(conn,*,tenant_id,restore):
    return _command_worker_boundary(conn,tenant_id,restore,restore=True)


def _storage_operation(method):
    @wraps(method)
    def owned(*args,**kwargs):
        owner=kwargs.get('storage_owner')
        if owner is None:return method(*args,**kwargs)
        from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
        if type(owner) is not OwnedAdmissionInstallation:raise ServiceUnavailable()
        # Whole multi-leg synchronous call, including all nested callbacks,
        # commits/readbacks and cleanup, remains one actual owned operation.
        with owner._joint.operation():return method(*args,**kwargs)
    return owned


def _storage_visitor(method):
    @wraps(method)
    def owned(self,*args,**kwargs):
        owner=self.storage_owner
        if owner is None:return method(self,*args,**kwargs)
        from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
        if type(owner) is not OwnedAdmissionInstallation:raise ServiceUnavailable()
        with owner._joint.operation():return method(self,*args,**kwargs)
    return owned


@contextmanager
def _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,operation):
    """None preserves the old transaction; an exact owner supplies fresh proof."""
    if storage_owner is None:
        from packages.spine.triage.command_admission_retained import RetainedAdmissionJournal,_StorageRetained
        if type(retained) in (RetainedAdmissionJournal,_StorageRetained):raise ServiceUnavailable()
        with conn.transaction():yield None
    else:
        from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
        if type(storage_owner) is not OwnedAdmissionInstallation:raise ServiceUnavailable()
        with storage_owner.storage_transaction(conn,tenant_id=tenant,retained=retained,
                keyring=keyring,budget=budget,operation=operation) as context:
            yield context


def _storage_retained(retained,context):
    if context is None:return retained
    from packages.spine.triage.command_admission_retained import _storage_journal
    return _storage_journal(retained,context._owner).for_storage(context)


def _bind_storage_cursor(cur,context,storage_owner,tenant,budget):
    if storage_owner is None:
        if context is not None:raise ServiceUnavailable()
        return cur
    from packages.spine.triage.command_admission_installation import _AdmittedTransaction
    if type(context) is not _AdmittedTransaction:raise ServiceUnavailable()
    return context._bind_storage_cursor(cur,tenant,budget,storage_owner)


def _require_storage_cursor(cur,storage_owner,tenant):
    if storage_owner is None:return None
    context=getattr(cur,'_storage_context',None)
    return _bind_storage_cursor(cur,context,storage_owner,tenant,cur.budget)._storage_context


class CommandMaintenance:
    """Bounded binding/map/audit and nonrecursive lifecycle accounting visitor.

    The independent current coverage manifest and actual shared lifecycle fence
    are required. Direct unfenced hold/pause SQL has no claimed safety coverage.
    """
    def __init__(self,retained,*,keyring=None,retention_owner_operator_id=None,storage_owner=None):
        self.retained=retained;self.keyring=keyring;self.retention_owner_operator_id=retention_owner_operator_id;self._round=0;self.storage_owner=storage_owner

    def _control(self,cur,tenant):
        if self.storage_owner is not None:
            context=_require_storage_cursor(cur,self.storage_owner,tenant)
            control=dict(context._control)
            if control['mode']!='ready':raise ServiceUnavailable()
            return control
        cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR SHARE OF x',(tenant,));control=_row(cur)
        if (not control or not control['synthetic'] or control['mode']!='ready'
                or control['settings_sha256']!=SETTINGS_RECORD_SHA256):raise ServiceUnavailable()
        cur.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
        self.retained.traffic_guard(tenant,str(control['restore_epoch']),remaining_ms=cur.budget.remaining_ms(),local_receipt=_control_ready_receipt(control))
        if self.keyring is not None:self.keyring.validate_control(tenant,control,remaining_ms=cur.budget.remaining_ms())
        return control

    @_storage_visitor
    def _candidates(self,conn,tenant,budget):
        with _storage_transaction(conn,tenant,self.retained,self.keyring,budget,self.storage_owner,'candidates') as storage_context:
            retained=_storage_retained(self.retained,storage_context)
            with conn.cursor() as raw:
                if storage_context is None:raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
                cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget));_bind_storage_cursor(cur,storage_context,self.storage_owner,tenant,budget);self._control(cur,tenant)
                groups=[]
                for classes in (['triage_command_binding_private','triage_command_recovery_private'],
                                ['triage_command_access_private'],['triage_command_purge_private']):
                    if classes==['triage_command_purge_private']:
                        cur.execute("SELECT subject,kind FROM (SELECT p.operation_id AS subject,'triage_command_purge_private' AS kind,c.expires_at FROM spine.triage_command_purge_private p JOIN spine.retention_clocks c ON c.tenant_id=p.tenant_id AND c.clock_id=p.clock_id WHERE p.tenant_id=%s AND (NOT p.completion_retained OR (c.state='running' AND c.expires_at<=clock_timestamp())) UNION ALL SELECT s.session_id,'restore_accounting',c.expires_at FROM spine.triage_command_restore_sessions_private s JOIN spine.retention_clocks c ON c.tenant_id=s.tenant_id AND c.clock_id=s.clock_id WHERE s.tenant_id=%s AND s.state='ready' AND (NOT s.completion_retained OR (c.state='running' AND c.expires_at<=clock_timestamp())) UNION ALL SELECT s.safety_id,'safety_accounting',c.expires_at FROM spine.triage_command_safety_private s JOIN spine.retention_clocks c ON c.tenant_id=s.tenant_id AND c.clock_id=s.accounting_clock_id WHERE s.tenant_id=%s AND s.closed_at IS NOT NULL AND c.state='running' AND c.expires_at<=clock_timestamp()) q ORDER BY expires_at,subject LIMIT %s",(tenant,tenant,tenant,SETTINGS['TC-PURGE'][1]))
                    elif classes==['triage_command_binding_private','triage_command_recovery_private']:
                        # The same one-home current/captured-source predicate
                        # prioritizes already-undisclosable due maps; no hidden
                        # ids or counts leave this system-maintenance query.
                        # Adapt only the outer c qualifier, never nested aliases
                        # such as the recovery clock's rc qualifier.
                        policy=re.sub(r'(?<![\w$])c\.', 'q.', _DISCLOSURE).replace('%s','q.tenant_id',1).replace('%s','q.owner_operator_id',1)
                        cur.execute('SELECT b.subject_id,b.data_class FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) LEFT JOIN spine.triage_commands_private q ON q.tenant_id=b.tenant_id AND q.command_id=b.subject_id WHERE b.tenant_id=%s AND b.data_class=ANY(%s) AND c.state=\'running\' AND c.expires_at<=clock_timestamp() ORDER BY NOT coalesce(('+policy+'),false) DESC,c.expires_at,b.subject_id LIMIT %s',(tenant,classes,SETTINGS['TC-PURGE'][1]))
                    else:
                        cur.execute('SELECT b.subject_id,b.data_class FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.data_class=ANY(%s) AND c.state=\'running\' AND c.expires_at<=clock_timestamp() ORDER BY c.expires_at,b.subject_id LIMIT %s',(tenant,classes,SETTINGS['TC-PURGE'][1]))
                    groups.append([(str(subject),{'triage_command_binding_private':'binding','triage_command_recovery_private':'recovery','triage_command_access_private':'audit','triage_command_purge_private':'accounting','restore_accounting':'restore_accounting','safety_accounting':'safety_accounting'}[kind]) for subject,kind in cur.fetchall()])
                if storage_context is not None:
                    # Unsupported profile-accounting cleanup is handed back by
                    # lifecycle debt, never prepended as a permanently stayed
                    # execution prefix. Supported new work alternates with old
                    # accounting inside the SAME100-group visit allowance.
                    pending=retained.pending_admission_deletions(tenant,remaining_ms=budget.remaining_ms(),kind='reservation-control')
                    extra=[(r['subject_id'],r['kind']) for r in pending]
                    cur.execute("SELECT b.subject_id,b.data_class FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.data_class=ANY(%s) AND c.state='running' AND c.expires_at<=clock_timestamp() ORDER BY c.expires_at,b.subject_id LIMIT %s",(tenant,['holds_reservation_control_private'],SETTINGS['TC-PURGE'][1]))
                    extra.extend((str(subject),{'holds_reservation_control_private':'reservation-control','holds_admission_accounting_private':'admission-accounting'}[kind]) for subject,kind in cur.fetchall())
                    incumbent=groups[2];combined=[]
                    for offset in range(max(len(incumbent),len(extra))):
                        if offset<len(incumbent):combined.append(incumbent[offset])
                        if offset<len(extra):combined.append(extra[offset])
                    groups[2]=list(dict.fromkeys(combined))
        return groups


    @_storage_visitor
    def visit(self,conn,*,tenant_id,budget,progress):
        tenant=canonical_uuid(tenant_id)
        if not conn.autocommit or conn.info.transaction_status!=psycopg.pq.TransactionStatus.IDLE:raise ServiceUnavailable()
        lifecycle=command_lifecycle_maintenance(conn,tenant_id=tenant,retained=self.retained,
            keyring=self.keyring,retention_owner_operator_id=self.retention_owner_operator_id,budget=budget,storage_owner=self.storage_owner)
        visited=lifecycle['groups']
        if lifecycle['mode']!='ready':
            if visited>=SETTINGS['TC-PURGE'][1] or time.monotonic()>=budget.end:progress.visit_budget_exhausted=True
            return progress.report()
        queues=self._candidates(conn,tenant,budget)
        while any(queues) and visited<SETTINGS['TC-PURGE'][1]:
            if time.monotonic()>=budget.end:progress.visit_budget_exhausted=True;break
            index=self._round%3;self._round+=1
            if not queues[index]:continue
            subject,kind=queues[index].pop(0);visited+=1
            # A plan is never reused after lock association changes. Restart
            # this same group from control without acquiring an earlier clock.
            while True:
                try:
                    status=self._group(conn,tenant,subject,kind,budget,progress,
                        allowance=SETTINGS['TC-PURGE'][1]-visited+1)
                    break
                except _AssociationChanged:budget.remaining_ms()
            if isinstance(status,tuple):
                disposition,consumed,removed=status
                visited+=consumed-1
                if disposition=='stayed':progress.stayed_groups+=consumed
                queues[2]=[(target,k) for target,k in queues[2] if target not in removed]
            elif status=='stayed':progress.stayed_groups+=1
            validate_worker_progress(progress.report())
        if time.monotonic()>=budget.end or (any(queues) and visited>=SETTINGS['TC-PURGE'][1]):progress.visit_budget_exhausted=True
        return progress.report()

    def _association(self,cur,tenant,subject,kind,*,lock=False):
        if kind in ('reservation-control','admission-accounting'):
            return self._admission_association(cur,tenant,subject,kind,lock=lock)
        if kind=='audit':
            cur.execute('SELECT clock_id,observed_at FROM spine.triage_command_access_private WHERE tenant_id=%s AND audit_id=%s'+(' FOR UPDATE' if lock else ''),(tenant,subject));row=cur.fetchone()
            return None if row is None else {'clocks':[str(row[0])],'owner':None,'card':None,'prepare_at':row[1]}
        cur.execute('SELECT c.owner_operator_id,c.card_id,c.prepare_at,c.recover_clock_id,c.restore_epoch,b.binding_clock_id FROM spine.triage_commands_private c LEFT JOIN spine.triage_command_binding_private b USING(tenant_id,command_id) WHERE c.tenant_id=%s AND c.command_id=%s'+(' FOR UPDATE OF c' if lock else ''),(tenant,subject));row=cur.fetchone()
        if row is None:return None
        clocks=([str(row[5])] if row[5] is not None else []) if kind=='binding' else [str(row[3])]+([str(row[5])] if row[5] is not None else [])
        return {'clocks':sorted(clocks),'owner':str(row[0]),'card':str(row[1]),'prepare_at':row[2],'epoch':str(row[4])}

    def _admission_association(self,cur,tenant,subject,kind,*,lock=False):
        context=_require_storage_cursor(cur,self.storage_owner,tenant)
        if kind=='admission-accounting':
            cur.execute('SELECT accounting_clock_id,observed_at FROM spine.holds_admission_transition_clocks_private WHERE tenant_id=%s AND transition_id=%s'+(' FOR UPDATE' if lock else ''),(tenant,subject));row=cur.fetchone()
            return None if row is None else {'clocks':[str(row[0])],'owner':None,'card':None,'prepare_at':row[1]}
        if kind!='reservation-control':raise ServiceUnavailable()
        cur.execute('SELECT r.control_clock_id,r.issued_at,r.expires_at,r.creation_state,r.actual_command_id,r.issuance_generation,r.token_key_id,r.issuing_profile_policy_digest,r.protocol,r.binding_schema,r.admission_class,g.hard_not_after,g.profile_policy_digest,g.token_key_id FROM spine.holds_reservations_private r JOIN spine.holds_issuance_generations_private g ON g.tenant_id=r.tenant_id AND g.generation_id=r.issuance_generation WHERE r.tenant_id=%s AND r.command_id=%s'+(' FOR UPDATE OF r' if lock else ''),(tenant,subject));row=cur.fetchone()
        if row is None:
            cur.execute('SELECT 1 FROM spine.holds_reservations_private WHERE tenant_id=%s AND command_id=%s',(tenant,subject))
            if cur.fetchone() is not None:raise ServiceUnavailable()
            return None
        if (row[2]!=min(row[1]+timedelta(seconds=SETTINGS['TC-RECOVER'][1]),row[11])
                or row[2]<=row[1] or row[3] not in ('active','consumed','retired')
                or (row[3]=='consumed')!=(row[4] is not None)
                or row[4] is not None and str(row[4])!=subject
                or row[7]!=row[12] or row[6]!=row[13]
                or row[8]!='holds-reservation/v1' or row[9]!=3
                or row[10] not in ('fictional-j6/v1','holds-operator/v1')):raise ServiceUnavailable()
        retained=_storage_retained(self.retained,context)
        plan=retained._admission_generation(str(row[5]))
        fields=('generation_id','installation_identity_digest','store_identity_digest','profile_generation',
            'profile_policy_digest','profile_anchor_digest','token_key_id','activated_at','hard_not_after',
            'predecessor_digest','transition_id','purpose')
        cur.execute('SELECT '+','.join(fields)+' FROM spine.holds_issuance_generations_private WHERE tenant_id=%s AND generation_id=%s',(tenant,row[5]));stored=cur.fetchone()
        if stored is None:raise ServiceUnavailable()
        for field,value in zip(fields,stored):
            expected=plan[field]
            if field in ('activated_at','hard_not_after'):expected=_parse_stamp(expected)
            elif field in ('generation_id','transition_id'):value=str(value)
            if value!=expected:raise ServiceUnavailable()
        if row[1]<_parse_stamp(plan['activated_at']):raise ServiceUnavailable()
        return {'clocks':[str(row[0])],'owner':None,'card':None,'prepare_at':row[1],
            'logical_expires':row[2],'state':row[3],'actual':None if row[4] is None else str(row[4]),
            'generation_id':str(row[5]),'token_key_id':row[6],
            'policy_digest':row[7],'hard_not_after':row[11]}

    def _admission_homes(self,cur,tenant,subject,*,clock_ids=()):
        # These actual command homes may retain a consumed reservation through
        # either FK direction. Unknown/incomplete cohorts stay whole.
        for table in ('triage_commands_private','triage_command_binding_private',
                'triage_command_sources_private','triage_command_events_private',
                'triage_command_slots_private','triage_command_access_targets_private'):
            cur.execute('SELECT 1 FROM spine.'+table+' WHERE tenant_id=%s AND command_id=%s LIMIT 1',(tenant,subject))
            if cur.fetchone() is not None:return True
        return self._admission_extra_clocks(cur,tenant,subject,clock_ids)

    def _admission_extra_clocks(self,cur,tenant,subject,clock_ids):
        cur.execute('SELECT 1 FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND subject_id=%s AND NOT(clock_id=ANY(%s::uuid[])) UNION ALL SELECT 1 FROM spine.retention_clocks WHERE tenant_id=%s AND subject_ref=%s AND NOT(clock_id=ANY(%s::uuid[])) LIMIT 1',(tenant,subject,list(clock_ids),tenant,subject,list(clock_ids)))
        return cur.fetchone() is not None

    def _admission_recovery_home(self,cur,tenant,subject,reservation,now):
        """The consumed map/reservation cycle is one actual retention cohort."""
        if reservation['state']!='consumed' or reservation['actual']!=subject:return None
        cur.execute('SELECT q.version,q.family,q.admission_class,q.reservation_protocol,q.issuance_generation,q.reservation_state,q.owner_operator_id,q.card_id,q.operation,r.admission_class,r.protocol,r.issuance_generation,r.creation_state,r.owner_operator_id,r.card_id,r.operation FROM spine.triage_commands_private q JOIN spine.holds_reservations_private r USING(tenant_id,command_id) WHERE q.tenant_id=%s AND q.command_id=%s',(tenant,subject));row=cur.fetchone()
        if (row is None or row[:2]!=(3,'holds')
                or tuple(row[2:9])!=tuple(row[9:16])):return None
        cur.execute('SELECT binding_schema,purpose,admission_class,reservation_protocol,issuance_generation FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(tenant,subject));binding=cur.fetchone()
        if binding is not None and binding!=(3,'holds-command-binding/v1',row[2],row[3],row[4]):return None
        cur.execute('SELECT 1 FROM spine.triage_command_access_targets_private WHERE tenant_id=%s AND command_id=%s LIMIT 1',(tenant,subject))
        if cur.fetchone() is not None:return None  # Audit home retains its own bounded lifetime.
        recovery=self._association(cur,tenant,subject,'recovery',lock=True)
        if recovery is None or not recovery['clocks']:return None
        if self._admission_extra_clocks(cur,tenant,subject,recovery['clocks']+reservation['clocks']):return None
        facts=[self._facts(cur,tenant,clock,subject) for clock in recovery['clocks']]
        if (any(f is None for f in facts) or any(f['data_class'] not in ('triage_command_binding_private','triage_command_recovery_private')
                or _parse_stamp(f['anchor_at'])!=recovery['prepare_at'] or _parse_stamp(f['expires_at'])>now for f in facts)):return None
        return recovery

    def _admission_intend(self,cur,context,retained,tenant,subject,association,now,budget):
        from packages.spine.triage.command_admission_journal import canonical_digest
        clocks=association['clocks'];facts=[self._facts(cur,tenant,c,subject) for c in clocks]
        if (any(f is None for f in facts) or any(_parse_stamp(f['anchor_at'])!=association['prepare_at'] or _parse_stamp(f['expires_at'])>now for f in facts)
                or association['logical_expires']>now or association['hard_not_after']>now):return None
        cur.execute("SELECT has_table_privilege(current_user,'spine.holds_reservations_private','DELETE')")
        if cur.fetchone()!=(True,):raise ServiceUnavailable()
        pending=retained.pending_admission_deletions(tenant,remaining_ms=budget.remaining_ms(),subject_id=subject,kind='reservation-control')
        if len(pending)>1:raise ServiceUnavailable()
        if pending:
            prior=pending[0]
            immutable=('clock_id','subject_id','data_class','policy_ref','policy_revision','anchor_at','lifetime_seconds','shortened_at')
            if len(prior['clocks'])!=len(facts):raise ServiceUnavailable()
            for old,fresh in zip(prior['clocks'],facts):
                if any(old[k]!=fresh[k] for k in immutable) or old['safety_revision']>fresh['safety_revision'] or any(p not in fresh['pauses'] for p in old['pauses']):raise ServiceUnavailable()
            return prior['operation_id'],clocks
        record={'format':'holds-admission-deletion/v1','tenant':tenant,'epoch':str(context._control['restore_epoch']),
            'operation_id':str(uuid.uuid4()),'kind':'reservation-control','subject_id':subject,'clocks':facts,
            'observed_at':now.astimezone(timezone.utc).isoformat(),'policy_ref':POLICY_REF,
            'installation_identity_digest':context._intention.value()['installation_identity_digest'],
            'profile_anchor_digest':canonical_digest(context._intention.value()['new_anchor_basis']),
            'current_head_digest':context._proof['current_head_digest']}
        previous=retained.lookup_target(record,remaining_ms=budget.remaining_ms())
        if previous is not None:
            stored=retained.lookup(previous,remaining_ms=budget.remaining_ms())
            if stored is None or stored['completion'] is not None:raise ServiceUnavailable()
            return previous,clocks
        receipt=retained.retain_intention(record,remaining_ms=budget.remaining_ms())
        return receipt.operation_id,clocks

    def _admission_complete(self,conn,tenant,operation,clocks,budget):
        with _storage_transaction(conn,tenant,self.retained,self.keyring,budget,self.storage_owner,'completion') as context:
            retained=_storage_retained(self.retained,context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=self.storage_owner,storage_context=context)
            try:
                retained.record_completion(operation,'completed',remaining_ms=budget.remaining_ms())
                for identity in (operation,*clocks):
                    cur.execute("UPDATE spine.triage_command_debts_private SET outcome='resolved' WHERE tenant_id=%s AND subject_kind='purge' AND subject_id=%s",(tenant,identity))
            finally:cur.raw.close()

    @_storage_visitor
    def _admission_group(self,conn,tenant,subject,kind,budget,progress):
        if self.storage_owner is None or kind not in ('reservation-control','admission-accounting'):raise ServiceUnavailable()
        # No valid all-store checkpoint/native phase cleanup guard is selected.
        # Current A/H/G/phase/source evidence cannot be deleted by a due clock.
        if kind=='admission-accounting':return 'stayed'
        operation=None;clocks=[];deleted=False
        with _storage_transaction(conn,tenant,self.retained,self.keyring,budget,self.storage_owner,'group') as context:
            retained=_storage_retained(self.retained,context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=self.storage_owner,storage_context=context)
            try:
                self._control(cur,tenant);_lock_command_clocks(cur,tenant)
                pending=retained.pending_admission_deletions(tenant,remaining_ms=budget.remaining_ms(),subject_id=subject,kind=kind)
                if len(pending)>1:raise ServiceUnavailable()
                prior=pending[0] if pending else None
                association=self._admission_association(cur,tenant,subject,kind,lock=True)
                if association is None:
                    if prior is None:return 'stayed'
                    clocks=[f['clock_id'] for f in prior['clocks']]
                    if self._admission_homes(cur,tenant,subject):return 'stayed'
                    for clock in clocks:
                        cur.execute('SELECT 1 FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s UNION ALL SELECT 1 FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s UNION ALL SELECT 1 FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s LIMIT 1',(tenant,clock,tenant,clock,tenant,clock))
                        if cur.fetchone() is not None:return 'stayed'
                    operation=prior['operation_id']
                else:
                    if association['state']=='consumed' or self._admission_homes(cur,tenant,subject,clock_ids=association['clocks']):return 'stayed'
                    clocks=association['clocks'];facts=[self._facts(cur,tenant,c,subject) for c in clocks]
                    now=_now(cur)
                    if (any(f is None for f in facts) or any(_parse_stamp(f['anchor_at'])!=association['prepare_at'] or _parse_stamp(f['expires_at'])>now for f in facts)
                            or association['logical_expires']>now or association['hard_not_after']>now):return 'stayed'
                    cur.execute('SELECT EXISTS(SELECT 1 FROM spine.legal_holds WHERE tenant_id=%s AND lifted_at IS NULL)',(tenant,))
                    if cur.fetchone()[0]:return 'stayed'
                    coverage=retained.require_current_coverage(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),source_ready_receipt=_control_ready_receipt(control))
                    if coverage['active_safety']:return 'stayed'
                    planned=self._admission_intend(cur,context,retained,tenant,subject,association,now,budget)
                    if planned is None:return 'stayed'
                    operation,clocks=planned
                    if self._admission_association(cur,tenant,subject,kind)!=association:raise _AssociationChanged()
                    cur.execute("DELETE FROM spine.holds_reservations_private WHERE tenant_id=%s AND command_id=%s AND creation_state IN ('active','retired') AND control_clock_id=%s",(tenant,subject,clocks[0]))
                    if cur.rowcount!=1:raise _AssociationChanged()
                    for clock in clocks:_delete_accounting_clock(cur,tenant,clock)
                    deleted=True
                budget.remaining_ms()
            finally:cur.raw.close()
        # Independent R ACK follows actual OUTER commit; lost ACK reuses the
        # original admission_intention after all-home absent verification.
        # Known physical commit belongs in progress even if independent ACK
        # fails. Rollback/no-delete/absent replay never set deleted=True.
        if deleted:progress.committed_command_groups+=1
        if operation is not None:self._admission_complete(conn,tenant,operation,clocks,budget)
        return 'completed'

    def _facts(self,cur,tenant,clock,subject):
        context=_require_storage_cursor(cur,self.storage_owner,tenant)
        cur.execute('SELECT b.*,c.expires_at,c.state,c.subject_ref AS clock_subject,c.data_class AS clock_class,c.policy_ref AS clock_policy FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.clock_id=%s',(tenant,clock));basis=_row(cur)
        if not basis or str(basis['subject_id'])!=subject or basis['policy_ref']!=POLICY_REF or basis['state']!='running' or basis['clock_subject']!=subject or basis['clock_class']!=basis['data_class'] or basis['clock_policy']!=POLICY_REF:return None
        if basis['shortened_at'] is not None:
            cur.execute("SELECT observed_at FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s AND event_kind='acknowledged'",(tenant,subject));ack=cur.fetchone()
            if ack is None or ack[0]!=basis['shortened_at'] or basis['policy_revision']!=2:return None
        elif basis['policy_revision']!=1:return None
        cur.execute('SELECT pause_id,cause,paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s ORDER BY pause_id',(tenant,clock));pauses=cur.fetchall()
        deadline=effective_deadline(basis['anchor_at'],basis['lifetime_seconds'],[(v[2],v[3]) for v in pauses],shortened_at=basis['shortened_at'])
        if deadline is None or deadline!=basis['expires_at']:return None
        iso=lambda value:None if value is None else value.astimezone(timezone.utc).isoformat()
        fact={'clock_id':clock,'subject_id':subject,'data_class':basis['data_class'],
            'policy_ref':basis['policy_ref'],'policy_revision':basis['policy_revision'],
            'anchor_at':iso(basis['anchor_at']),'lifetime_seconds':basis['lifetime_seconds'],
            'shortened_at':iso(basis['shortened_at']),'expires_at':iso(deadline),
            'safety_revision':basis['safety_revision'],
            'pauses':[{'pause_id':str(p),'cause':cause,'paused_at':iso(start),'resumed_at':iso(end)} for p,cause,start,end in pauses]}
        if basis['data_class'] in ('holds_reservation_control_private','holds_admission_accounting_private'):
            if context is None or basis['safety_revision']!=context._control['safety_revision']:return None
            from packages.spine.triage.command_admission_retained import _admission_clock_basis
            _admission_clock_basis(fact)
        return fact

    @_storage_visitor
    def _group(self,conn,tenant,subject,kind,budget,progress,*,allowance=1):
        if kind in ('reservation-control','admission-accounting'):
            return self._admission_group(conn,tenant,subject,kind,budget,progress)
        if kind in ('accounting','restore_accounting','safety_accounting'):
            return _cleanup_command_accounting(conn,tenant,subject,kind,self.retained,budget,progress,allowance,storage_owner=self.storage_owner)
        operation=None;record=None;cohort=None;reservation=None
        with _storage_transaction(conn,tenant,self.retained,self.keyring,budget,self.storage_owner,'group') as storage_context:
            retained=_storage_retained(self.retained,storage_context)
            with conn.cursor() as raw:
                if storage_context is None:raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
                cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget));_bind_storage_cursor(cur,storage_context,self.storage_owner,tenant,budget);control=self._control(cur,tenant)
                association=self._association(cur,tenant,subject,kind)
                if association is None or not association['clocks']:return 'stayed'
                if storage_context is not None and kind=='recovery':
                    reservation=self._admission_association(cur,tenant,subject,'reservation-control',lock=True)

                clocks=association['clocks']
                for clock in clocks:
                    cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE',(tenant,clock))
                    if cur.fetchone() is None:raise _AssociationChanged()
                if kind!='audit':
                    cur.execute('SELECT command_id FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND command_id=%s FOR UPDATE',(tenant,association['owner'],association['card'],subject))
                    cur.fetchone()
                current=self._association(cur,tenant,subject,kind,lock=True)
                if current!=association:raise _AssociationChanged()
                cur.execute('SELECT EXISTS(SELECT 1 FROM spine.legal_holds WHERE tenant_id=%s AND lifted_at IS NULL)',(tenant,))
                if cur.fetchone()[0]:return 'stayed'
                facts=[self._facts(cur,tenant,clock,subject) for clock in clocks]
                if any(f is None for f in facts):return 'stayed'
                if any(datetime.fromisoformat(f['anchor_at'])!=current['prepare_at'] for f in facts):return 'stayed'
                now=_now(cur)
                if any(datetime.fromisoformat(f['expires_at'])>now for f in facts):return 'stayed'
                # Independent baseline/safety coverage is mandatory BEFORE any
                # local destruction. Actual safety transitions must use this
                # same tenant fence; direct unfenced SQL has no race claim.
                coverage=retained.require_current_coverage(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),source_ready_receipt=_control_ready_receipt(control))
                if kind!='audit' and current['epoch'] not in coverage['supported_epochs']:return 'stayed'
                if coverage['active_safety']:return 'stayed'
                if reservation is not None:
                    if allowance<2:return 'stayed'  # Both physical groups fit this same visit allowance.
                    recovered=self._admission_recovery_home(cur,tenant,subject,reservation,now)
                    if recovered!=current:return 'stayed'
                    cohort=self._admission_intend(cur,storage_context,retained,tenant,subject,reservation,now,budget)
                    if cohort is None:return 'stayed'
                operation=str(uuid.uuid4())
                record={'tenant':tenant,'epoch':str(control['restore_epoch']),'operation_id':operation,
                    'kind':kind,'subject_id':subject,'clocks':facts,
                    'observed_at':now.astimezone(timezone.utc).isoformat(),'policy_ref':POLICY_REF}
                retained_id=retained.lookup_target(record,remaining_ms=budget.remaining_ms())
                if retained_id:
                    existing=retained.lookup(retained_id,remaining_ms=budget.remaining_ms())
                    if existing is None or existing['completion'] is not None:return 'stayed'
                    record=existing['record'];operation=retained_id
                accounting_clock=_clock(cur,tenant,operation,'triage_command_purge_private',now,SETTINGS['TC-PURGE-ACCOUNT'][1],retained=retained)
                cur.execute("INSERT INTO spine.triage_command_purge_private(tenant_id,operation_id,subject_id,group_kind,observed_at,clock_id,disposition) VALUES(%s,%s,%s,%s,%s,%s,'intended')",(tenant,operation,subject,kind,now,accounting_clock))
                receipt=retained.retain_intention(record,remaining_ms=budget.remaining_ms())
                if receipt.operation_id!=operation:raise ServiceUnavailable()
                # The fence and exact complete clocks remain held. No earlier
                # lock may be acquired during this final association check.
                if self._association(cur,tenant,subject,kind)!=current:raise _AssociationChanged()
                if cohort is not None:
                    if self._admission_association(cur,tenant,subject,'reservation-control')!=reservation:raise _AssociationChanged()
                    cur.execute("DELETE FROM spine.holds_reservations_private WHERE tenant_id=%s AND command_id=%s AND creation_state='consumed' AND control_clock_id=%s",(tenant,subject,cohort[1][0]))
                    if cur.rowcount!=1:raise _AssociationChanged()
                self._delete(cur,tenant,subject,kind,clocks)
                if cohort is not None:
                    for clock in cohort[1]:_delete_accounting_clock(cur,tenant,clock)
                cur.execute("UPDATE spine.triage_command_purge_private SET disposition='completed',retained_store_id=%s,retained_sequence=%s WHERE tenant_id=%s AND operation_id=%s",(receipt.store_id,receipt.sequence,tenant,operation))
                budget.remaining_ms()
        # Only after OUTER commit can worker progress say this group moved.
        if kind=='audit':progress.committed_audit_groups+=1
        else:progress.committed_command_groups+=2 if cohort is not None else 1
        if self.storage_owner is None:self.retained.record_completion(operation,'completed',remaining_ms=budget.remaining_ms())
        self._mark_completion(conn,tenant,operation,budget)
        if cohort is not None:
            self._admission_complete(conn,tenant,cohort[0],cohort[1],budget)
            return ('completed',2,[subject])
        return 'completed'


    def _delete(self,cur,tenant,subject,kind,clocks,*,owned_barriers=()):
        if kind in ('reservation-control','admission-accounting'):raise ServiceUnavailable()
        if kind=='audit':
            cur.execute('DELETE FROM spine.triage_command_access_targets_private WHERE tenant_id=%s AND audit_id=%s',(tenant,subject))
            cur.execute('DELETE FROM spine.triage_command_access_private WHERE tenant_id=%s AND audit_id=%s',(tenant,subject))
        else:
            if kind=='recovery':
                for table in ('triage_command_sources_private','triage_command_events_private','triage_command_slots_private'):
                    cur.execute('DELETE FROM spine.'+table+' WHERE tenant_id=%s AND command_id=%s',(tenant,subject))
            cur.execute('DELETE FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(tenant,subject))
            if kind=='recovery':cur.execute('DELETE FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(tenant,subject))
        for clock in clocks:
            cur.execute("UPDATE spine.triage_command_debts_private SET outcome='resolved' WHERE tenant_id=%s AND subject_kind='purge' AND subject_id=%s",(tenant,clock))
            if owned_barriers:
                cur.execute('DELETE FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s AND pause_id=ANY(%s::uuid[])',(tenant,clock,list(owned_barriers)))
            cur.execute('DELETE FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(tenant,clock))
            cur.execute('DELETE FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s AND resumed_at IS NOT NULL',(tenant,clock))
            cur.execute('DELETE FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s',(tenant,clock))


    @_storage_visitor
    def _mark_completion(self,conn,tenant,operation,budget):
        with _storage_transaction(conn,tenant,self.retained,self.keyring,budget,self.storage_owner,'completion') as storage_context:
            retained=_storage_retained(self.retained,storage_context)
            with conn.cursor() as raw:
                if storage_context is None:raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
                cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget));_bind_storage_cursor(cur,storage_context,self.storage_owner,tenant,budget);self._control(cur,tenant)
                if self.storage_owner is not None:retained.record_completion(operation,'completed',remaining_ms=budget.remaining_ms())
                cur.execute('SELECT clock_id FROM spine.triage_command_purge_private WHERE tenant_id=%s AND operation_id=%s',(tenant,operation));row=cur.fetchone()
                if row is None:raise ServiceUnavailable()
                cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE',(tenant,row[0]));cur.fetchone()
                cur.execute('UPDATE spine.triage_command_purge_private SET completion_retained=true WHERE tenant_id=%s AND operation_id=%s',(tenant,operation))


    @_storage_visitor
    def _cleanup_accounting(self,conn,tenant,operation,budget,progress,allowance):
        return _cleanup_command_accounting(conn,tenant,operation,'accounting',self.retained,budget,progress,allowance,storage_owner=self.storage_owner)



@_storage_operation
def begin_command_restore(conn,*,tenant_id,source_checkpoint,retained,budget=None,
                          keyring=None,source_inventory=None,source_ready_receipt=None,storage_owner=None):
    """Internal exact E0/B to E1 admission; never dispatches a human act.

    Durable pre-admission survives a local abort and gates ordinary traffic.
    The matching session is resumed by reconcile_retained_deletion/finalize.
    """
    tenant=canonical_uuid(tenant_id);budget=budget or Budget.start()
    if type(source_checkpoint) is not int or source_checkpoint<0:raise ServiceUnavailable()
    if not conn.autocommit or conn.info.transaction_status!=psycopg.pq.TransactionStatus.IDLE:raise ServiceUnavailable()
    try:
        with _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,'restore-begin') as storage_context:
            retained=_storage_retained(retained,storage_context)
            with conn.cursor() as raw:
                if storage_context is None:raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
                cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget))
                _bind_storage_cursor(cur,storage_context,storage_owner,tenant,budget)
                cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x',(tenant,));control=_row(cur)
                if storage_owner is None:
                    if not control or not control['synthetic'] or control['settings_sha256']!=SETTINGS_RECORD_SHA256:raise ServiceUnavailable()
                elif control!=storage_context._control:raise ServiceUnavailable()
                cur.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                coordinated=None
                if keyring is not None:
                    coordinated=keyring.restore_source(cur,control,source_checkpoint,
                        source_inventory,source_ready_receipt,retained=retained,budget=budget)
                    if (coordinated and str(control['restore_epoch'])==coordinated['target_epoch']
                            and control['mode'] in ('ready','exit_stayed')):
                        return coordinated['session_id']
                if control['mode']=='reconciling':
                    cur.execute("SELECT session_id,store_id,source_checkpoint FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND target_epoch=%s AND state='reconciling'",(tenant,control['restore_epoch']));session=cur.fetchone()
                    if session is None or str(session[1])!=retained.store_id or session[2]!=source_checkpoint:raise ServiceUnavailable()
                    _restore_session(cur,tenant,str(session[0]),retained,control)
                    return str(session[0])
                if control['mode']!='ready':raise ServiceUnavailable()
                source_epoch=str(control['restore_epoch'])
                pending=retained.pending_restore_session(tenant,source_epoch,source_checkpoint,remaining_ms=budget.remaining_ms())
                if coordinated:
                    if pending is not None and pending!=coordinated:raise ServiceUnavailable()
                    if pending is None:
                        # Key-only admission can outlive a local/retained abort.
                        # Freeze the same source before establishing its exact
                        # retained counterpart; never choose replacement ids.
                        retained.freeze_coverage(tenant=tenant,source_epoch=source_epoch,
                            source_checkpoint=source_checkpoint,target_session=coordinated['session_id'],
                            upper_checkpoint=coordinated['upper_checkpoint'],remaining_ms=budget.remaining_ms(),
                            source_ready_receipt=_control_ready_receipt(control))
                        retained.register_restore_session(coordinated,remaining_ms=budget.remaining_ms())
                    pending=coordinated
                admissions=retained.pending_admissions(tenant,remaining_ms=budget.remaining_ms())
                if admissions and (pending is None or len(admissions)!=1 or admissions[0]['session_id']!=pending['session_id']):raise ServiceUnavailable()
                cur.execute('SELECT clock_id FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s ORDER BY clock_id',(tenant,));existing=sorted(str(v[0]) for v in cur.fetchall())
                for clock in existing:
                    cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE',(tenant,clock))
                    if cur.fetchone() is None:raise ServiceUnavailable()
                if pending:
                    session_id=pending['session_id'];target_epoch=pending['target_epoch'];entry=datetime.fromisoformat(pending['entry_at'])
                    accounting=pending['accounting_clock_id'];barriers=pending['barriers']
                    extensions=retained.restore_barriers(tenant,session_id,remaining_ms=budget.remaining_ms())
                    original={b['clock_id'] for b in barriers if b['clock_id']!=accounting}
                    registered=original|{v['clock_id'] for v in extensions}
                    absent=registered-set(existing)
                    if absent and not coordinated:raise ServiceUnavailable()
                    for clock in sorted(absent):
                        # Original accounting cleanup or an extension's local
                        # rollback can leave no clock and no basis. Preserve its
                        # barrier evidence; a surviving unexplained clock refuses.
                        cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE',(tenant,clock))
                        if cur.fetchone() is not None:raise ServiceUnavailable()
                    if coordinated:
                        # A legitimate protective accounting clock may have
                        # appeared while only the key-store admission existed.
                        # Record its original anchor, never a fresh grace period.
                        for clock in sorted(set(existing)-original-{v['clock_id'] for v in extensions}):
                            cur.execute('SELECT anchor_at FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(tenant,clock))
                            anchor=cur.fetchone()
                            if anchor is None:raise ServiceUnavailable()
                            entered=max(entry,anchor[0])
                            retained.register_restore_barrier({'tenant':tenant,'session_id':session_id,
                                'clock_id':clock,'pause_id':str(uuid.uuid5(uuid.UUID(session_id),'resume:'+clock)),
                                'entered_at':entered.astimezone(timezone.utc).isoformat()},remaining_ms=budget.remaining_ms())
                        extensions=retained.restore_barriers(tenant,session_id,remaining_ms=budget.remaining_ms())
                    if not set(existing)<=original|{v['clock_id'] for v in extensions}:raise ServiceUnavailable()
                    upper=pending['upper_checkpoint']
                else:
                    session_id=str(uuid.uuid4());target_epoch=str(uuid.uuid4());accounting=str(uuid.uuid4());entry=_now(cur)
                    upper=retained.checkpoint(tenant,remaining_ms=budget.remaining_ms())
                    barriers=[{'clock_id':clock,'pause_id':str(uuid.uuid4())} for clock in sorted(existing+[accounting])];extensions=[];absent=set()
                # Verify source coverage before E1; there is intentionally no
                # demand for a target baseline that cannot exist yet.
                retained.freeze_coverage(tenant=tenant,source_epoch=source_epoch,
                    source_checkpoint=source_checkpoint,target_session=session_id,
                    upper_checkpoint=upper,remaining_ms=budget.remaining_ms(),source_ready_receipt=_control_ready_receipt(control))
                original_revision=pending['safety_revision'] if pending else control['safety_revision']+1
                admission_revision=max(control['safety_revision']+1,original_revision)
                record={'tenant':tenant,'session_id':session_id,'source_epoch':source_epoch,
                    'target_epoch':target_epoch,'source_checkpoint':source_checkpoint,
                    'upper_checkpoint':upper,'entry_at':entry.astimezone(timezone.utc).isoformat(),
                    'safety_revision':original_revision,'barriers':barriers,
                    'accounting_clock_id':accounting}
                if keyring is not None:
                    keyring.restore_record(cur,control,record,source_inventory,source_ready_receipt,
                        retained=retained,budget=budget)
                retained.register_restore_session(record,remaining_ms=budget.remaining_ms())
                if keyring is not None:keyring._checkpoint('restore_retained_admitted')
                cur.execute("UPDATE spine.triage_command_retention_control SET restore_epoch=%s,mode='reconciling',safety_revision=%s WHERE tenant_id=%s",(target_epoch,admission_revision,tenant))
                _clock(cur,tenant,session_id,'triage_command_purge_private',entry,
                    SETTINGS['TC-PURGE-ACCOUNT'][1],clock_id=accounting,retained=retained)
                cur.execute("INSERT INTO spine.triage_command_restore_sessions_private(tenant_id,session_id,store_id,source_epoch,target_epoch,source_checkpoint,upper_checkpoint,entry_at,safety_revision,clock_id,state,source_ready_receipt) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'reconciling',%s::jsonb)",(tenant,session_id,retained.store_id,source_epoch,target_epoch,source_checkpoint,upper,entry,record['safety_revision'],accounting,json.dumps(_control_ready_receipt(control))))
                for barrier in barriers+extensions:
                    entered=entry if 'entered_at' not in barrier else _parse_stamp(barrier['entered_at'])
                    if barrier['clock_id'] not in absent:
                        cur.execute("INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,'restore',%s) ON CONFLICT DO NOTHING",(tenant,barrier['pause_id'],barrier['clock_id'],entered))
                        cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(tenant,barrier['clock_id']))
                    cur.execute('INSERT INTO spine.triage_command_restore_barriers_private(tenant_id,session_id,pause_id,clock_id,entered_at) VALUES(%s,%s,%s,%s,%s)',(tenant,session_id,barrier['pause_id'],barrier['clock_id'],entered))
                budget.remaining_ms()
        return session_id
    except Exception:
        if storage_owner is not None:raise
        raise ServiceUnavailable() from None




def _control_ready_receipt(control):
    if control.get('ready_session_id') is None:return None
    fields=('ready_baseline_id','ready_baseline_version','ready_baseline_sha256','ready_at','ready_safety_revision')
    if any(control.get(key) is None for key in fields):raise ServiceUnavailable()
    return {'session_id':str(control['ready_session_id']),
        'baseline_id':str(control['ready_baseline_id']),'version':control['ready_baseline_version'],
        'record_sha256':control['ready_baseline_sha256'],
        'ready_at':control['ready_at'].astimezone(timezone.utc).isoformat(),
        'safety_revision':control['ready_safety_revision']}


def _restore_ready_receipt(session):
    if session['state']!='ready' or any(session.get(k) is None for k in ('baseline_id','baseline_version','baseline_sha256','ready_at')):raise ServiceUnavailable()
    return {'session_id':str(session['session_id']),'baseline_id':str(session['baseline_id']),
        'version':session['baseline_version'],'record_sha256':session['baseline_sha256'],
        'ready_at':session['ready_at'].astimezone(timezone.utc).isoformat(),
        'safety_revision':session['safety_revision']}


def _lifecycle_entry(conn,tenant,budget,*,storage_owner=None,storage_context=None):
    """Enter before suffix locks; owned scope already owns isolation/fence."""
    if storage_owner is not None:
        from packages.spine.triage.command_admission_installation import _AdmittedTransaction
        if type(storage_context) is not _AdmittedTransaction:raise ServiceUnavailable()
        storage_context._check_storage(conn=conn,tenant=tenant,budget=budget,owner=storage_owner)
        raw=conn.cursor()
        try:
            cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget))
            _bind_storage_cursor(cur,storage_context,storage_owner,tenant,budget)
            return cur,dict(storage_context._control)
        except BaseException:
            raw.close();raise
    if storage_context is not None:raise ServiceUnavailable()
    raw=conn.cursor();raw.execute('SET LOCAL TRANSACTION ISOLATION LEVEL READ COMMITTED')
    try:
        cur=_BudgetCursor(raw,budget,_BudgetConnection(conn,budget))
        cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x',(tenant,));control=_row(cur)
        if not control or not control['synthetic'] or control['settings_sha256']!=SETTINGS_RECORD_SHA256:raise ServiceUnavailable()
        cur.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
        return cur,control
    except Exception:
        raw.close();raise


def _outer_idle(conn):
    if not conn.autocommit or conn.info.transaction_status!=psycopg.pq.TransactionStatus.IDLE:raise ServiceUnavailable()


def _lock_command_clocks(cur,tenant):
    cur.execute('SELECT clock_id FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s ORDER BY clock_id',(tenant,))
    clocks=[str(v[0]) for v in cur.fetchall()]
    for clock in clocks:
        cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE',(tenant,clock))
        if cur.fetchone() is None:raise ServiceUnavailable()
    return clocks


def _parse_stamp(value):
    if type(value) is not str:raise ServiceUnavailable()
    try:result=datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:raise ServiceUnavailable() from None
    if result.tzinfo is None:raise ServiceUnavailable()
    return result


def reconstructed_deadline(fact,current_pauses,*,entry_at,owned_barrier_ids=()):
    """Reconstruct original facts, then union authoritative safety intervals.

    The returned deadline is compared to entry_at, never to later wall time.
    The exact current session's UUIDs alone are excluded. Existing extensions
    are recomputed from anchors and are never added to a stored deadline.
    """
    from packages.spine.triage.command_retained_fixture import _clock_basis
    _clock_basis(fact)
    if entry_at.tzinfo is None:raise ServiceUnavailable()
    excluded=set(owned_barrier_ids);pauses={p['pause_id']:dict(p) for p in fact['pauses']}
    if excluded & pauses.keys():raise ServiceUnavailable()
    for pause in current_pauses:
        if pause.keys()!={'pause_id','cause','paused_at','resumed_at'} or pause['cause'] not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
        identity=canonical_uuid(pause['pause_id'])
        if identity in excluded:continue
        _parse_stamp(pause['paused_at'])
        if pause['resumed_at'] is not None:_parse_stamp(pause['resumed_at'])
        prior=pauses.get(identity)
        if prior:
            if prior['cause']!=pause['cause'] or _parse_stamp(prior['paused_at'])!=_parse_stamp(pause['paused_at']):raise ServiceUnavailable()
            # A retained committed close may reconstruct a pre-close backup.
            if pause['resumed_at'] is not None and _parse_stamp(pause['resumed_at'])!=_parse_stamp(prior['resumed_at']):raise ServiceUnavailable()
        else:pauses[identity]=pause
    return effective_deadline(_parse_stamp(fact['anchor_at']),fact['lifetime_seconds'],
        [(_parse_stamp(p['paused_at']),None if p['resumed_at'] is None else _parse_stamp(p['resumed_at'])) for p in pauses.values()],
        shortened_at=None if fact['shortened_at'] is None else _parse_stamp(fact['shortened_at']))


def _pause_rows(cur,tenant,clock):
    cur.execute('SELECT pause_id,cause,paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s ORDER BY pause_id',(tenant,clock))
    iso=lambda value:None if value is None else value.astimezone(timezone.utc).isoformat()
    return [{'pause_id':str(identity),'cause':cause,'paused_at':iso(start),'resumed_at':iso(end)} for identity,cause,start,end in cur.fetchall()]


def _refresh_command_clocks(cur,tenant,clocks,revision):
    for clock in clocks:
        cur.execute('SELECT anchor_at,lifetime_seconds,shortened_at FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(tenant,clock));basis=cur.fetchone()
        if not basis:raise ServiceUnavailable()
        pauses=_pause_rows(cur,tenant,clock)
        deadline=effective_deadline(basis[0],basis[1],[( _parse_stamp(p['paused_at']),None if p['resumed_at'] is None else _parse_stamp(p['resumed_at'])) for p in pauses],shortened_at=basis[2])
        if deadline is None:
            cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(tenant,clock))
        else:cur.execute("UPDATE spine.retention_clocks SET state='running',expires_at=%s WHERE tenant_id=%s AND clock_id=%s",(deadline,tenant,clock))
        cur.execute('UPDATE spine.triage_command_clock_basis_private SET safety_revision=%s WHERE tenant_id=%s AND clock_id=%s',(revision,tenant,clock))


def _sync_retained_safety(cur,tenant,snapshot,clocks,*,retained,own_session=None):
    """Reconstitute substantive safety FIRST, including external-only opens.

    A close committed locally but not retained leaves an additional protective
    pending pause. Only the named close adapter can acknowledge and resolve it.
    """
    admission_rows=retained.pending_admissions(tenant,remaining_ms=cur.budget.remaining_ms())
    admissions={v['session_id'] for v in admission_rows}
    materialized=[];changed=0;clock_source=None
    for interval in snapshot['intervals']:
        opened=interval['open'];closed=interval['close']
        identity=opened['safety_id']
        if identity==own_session or identity in admissions:
            if opened['cause']!='restore' or opened['clock_id'] is not None:raise ServiceUnavailable()
            continue
        start=_parse_stamp(opened['observed_at']);end=None if closed is None else _parse_stamp(closed['observed_at'])
        accounting=str(uuid.uuid5(uuid.UUID(identity),'command-safety-accounting'))
        frontier=max(interval['open_sequence'],interval['close_sequence'] or 0)
        cur.execute('INSERT INTO spine.triage_command_safety_private(tenant_id,safety_id,epoch,clock_id,cause,opened_at,closed_at,accounting_clock_id,retained_frontier) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,identity,opened['epoch'],opened['clock_id'],opened['cause'],start,end,accounting,frontier))
        if cur.rowcount:changed+=1+(end is not None)
        cur.execute('SELECT accounting_clock_id FROM spine.triage_command_safety_private WHERE tenant_id=%s AND safety_id=%s',(tenant,identity))
        if str(cur.fetchone()[0])!=accounting:raise ServiceUnavailable()
        if accounting not in clocks:
            if clock_source is None:
                clock_source=_ClockSafetySource(cur,tenant,retained)
                if clock_source.snapshot!=snapshot or clock_source.admissions!=admission_rows:raise ServiceUnavailable()
            _clock(cur,tenant,identity,'triage_command_purge_private',start,SETTINGS['TC-PURGE-ACCOUNT'][1],clock_id=accounting,retained=retained,
                _safety_source=clock_source)
            clocks.append(accounting);clocks.sort()
        cur.execute('UPDATE spine.triage_command_safety_private SET retained_frontier=greatest(retained_frontier,%s) WHERE tenant_id=%s AND safety_id=%s',(frontier,tenant,identity))
        cur.execute('SELECT epoch,clock_id,cause,opened_at,closed_at FROM spine.triage_command_safety_private WHERE tenant_id=%s AND safety_id=%s',(tenant,identity));local=cur.fetchone()
        if str(local[0])!=opened['epoch'] or (None if local[1] is None else str(local[1]))!=opened['clock_id'] or local[2]!=opened['cause'] or local[3]!=start:raise ServiceUnavailable()
        if end is not None:
            if local[4] is not None and local[4]!=end:raise ServiceUnavailable()
            if local[4] is None:changed+=1
            cur.execute('UPDATE spine.triage_command_safety_private SET closed_at=%s WHERE tenant_id=%s AND safety_id=%s',(end,tenant,identity))
        materialized.append((opened,start,end,accounting))
    # Create every accounting clock before replaying any global interval;
    # otherwise a later-created clock can miss an earlier overlapping pause.
    for opened,start,end,accounting in materialized:
        identity=opened['safety_id']
        for clock in clocks:
            if opened['clock_id'] is not None and opened['clock_id']!=clock and clock!=accounting:continue
            cur.execute('SELECT anchor_at FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(tenant,clock));anchor=cur.fetchone()[0]
            pause_start=max(start,anchor)
            if end is not None and end<pause_start:continue
            pause=str(uuid.uuid5(uuid.UUID(identity),clock))
            cur.execute('SELECT cause,paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND pause_id=%s',(tenant,pause));previous=cur.fetchone()
            if previous and (previous[0]!=opened['cause'] or previous[1]!=pause_start):raise ServiceUnavailable()
            if previous and previous[2] is not None and end is None:
                # Retained CLOSE acknowledgement is missing. Do not erase its
                # local history or infer that the external pending open vanished.
                pause=str(uuid.uuid5(uuid.UUID(identity),'pending:'+clock))
                cur.execute('INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,pause,clock,opened['cause'],pause_start))
            else:
                if previous and previous[2] is not None and previous[2]!=end:raise ServiceUnavailable()
                cur.execute('INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at,resumed_at) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,pause,clock,opened['cause'],pause_start,end))
                if end is not None:
                    cur.execute('UPDATE spine.retention_pauses SET resumed_at=%s WHERE tenant_id=%s AND pause_id=%s AND resumed_at IS NULL',(end,tenant,pause))
                    pending=str(uuid.uuid5(uuid.UUID(identity),'pending:'+clock))
                    cur.execute('UPDATE spine.retention_pauses SET resumed_at=%s WHERE tenant_id=%s AND pause_id=%s AND resumed_at IS NULL',(end,tenant,pending))

    if changed:
        cur.execute('UPDATE spine.triage_command_retention_control SET safety_revision=safety_revision+%s WHERE tenant_id=%s RETURNING safety_revision',(changed,tenant));revision=cur.fetchone()[0]
        cur.execute('UPDATE spine.triage_command_clock_basis_private SET safety_revision=%s WHERE tenant_id=%s AND clock_id=ANY(%s::uuid[])',(revision,tenant,clocks))
        return revision
    return None


@_storage_operation
def open_command_safety(conn,*,tenant_id,safety_id,cause,retained,clock_id=None,storage_owner=None,budget=None):
    """Existing ceremony's command-class OPEN hook; no hold-placement authority.

    Caller supplies a stable ceremony UUID, never a raw scope/body. No paging,
    new reader or general legal-hold writer is introduced by this narrow hook.
    """
    tenant=canonical_uuid(tenant_id);identity=canonical_uuid(safety_id);budget=budget or Budget.start();_outer_idle(conn)
    if cause not in ('hold','discovery','restore','exit'):raise ServiceUnavailable()
    if clock_id is not None:clock_id=canonical_uuid(clock_id)
    try:
        with _storage_transaction(conn,tenant,retained,None,budget,storage_owner,'safety-open') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                clocks=_lock_command_clocks(cur,tenant)
                if clock_id is not None and clock_id not in clocks:raise ServiceUnavailable()
                snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                found=[v for v in snapshot['intervals'] if v['open']['safety_id']==identity]
                if found:
                    if len(found)!=1 or found[0]['close'] is not None:raise ServiceUnavailable()
                    record=found[0]['open']
                    if record['cause']!=cause or record['clock_id']!=clock_id:raise ServiceUnavailable()
                else:record={'tenant':tenant,'epoch':str(control['restore_epoch']),'safety_id':identity,
                    'clock_id':clock_id,'cause':cause,'observed_at':_now(cur).astimezone(timezone.utc).isoformat()}
                retained.retain_safety_open(record,remaining_ms=budget.remaining_ms())
                snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                revision=_sync_retained_safety(cur,tenant,snapshot,clocks,retained=retained)
                if revision is not None:control['safety_revision']=revision
                _refresh_command_clocks(cur,tenant,clocks,control['safety_revision'])
                if cause=='exit' and control['mode']=='ready':cur.execute("UPDATE spine.triage_command_retention_control SET mode='exit_stayed' WHERE tenant_id=%s",(tenant,))
                budget.remaining_ms()
            finally:cur.raw.close()
        budget.remaining_ms();return identity
    except Exception:
        if storage_owner is not None:raise
        raise ServiceUnavailable() from None




@_storage_operation
def close_command_safety(conn,*,tenant_id,safety_id,retained,storage_owner=None,budget=None):
    """Existing owner's lift hook: local protective close commits BEFORE ACK."""
    tenant=canonical_uuid(tenant_id);identity=canonical_uuid(safety_id);budget=budget or Budget.start();_outer_idle(conn)
    try:
        with _storage_transaction(conn,tenant,retained,None,budget,storage_owner,'safety-close') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                clocks=_lock_command_clocks(cur,tenant)
                snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                found=[v for v in snapshot['intervals'] if v['open']['safety_id']==identity]
                if len(found)!=1:raise ServiceUnavailable()
                opened=found[0]['open']
                # Session-owned restore barriers belong only to finalization.
                cur.execute('SELECT 1 FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(tenant,identity))
                if cur.fetchone() or any(v['session_id']==identity for v in retained.pending_admissions(tenant,remaining_ms=budget.remaining_ms())):raise ServiceUnavailable()
                revision=_sync_retained_safety(cur,tenant,snapshot,clocks,retained=retained)
                if revision is not None:control['safety_revision']=revision
                cur.execute('SELECT closed_at FROM spine.triage_command_safety_private WHERE tenant_id=%s AND safety_id=%s FOR UPDATE',(tenant,identity));closed=cur.fetchone()[0]
                if closed is None:
                    closed=_now(cur)
                    cur.execute('UPDATE spine.triage_command_safety_private SET closed_at=%s WHERE tenant_id=%s AND safety_id=%s',(closed,tenant,identity))
                    cur.execute('UPDATE spine.triage_command_retention_control SET safety_revision=safety_revision+1 WHERE tenant_id=%s RETURNING safety_revision',(tenant,));control['safety_revision']=cur.fetchone()[0]
                for clock in clocks:
                    if opened['clock_id'] is not None and opened['clock_id']!=clock and clock!=str(uuid.uuid5(uuid.UUID(identity),'command-safety-accounting')):continue
                    ids=[str(uuid.uuid5(uuid.UUID(identity),clock)),str(uuid.uuid5(uuid.UUID(identity),'pending:'+clock))]
                    cur.execute('UPDATE spine.retention_pauses SET resumed_at=greatest(paused_at,%s) WHERE tenant_id=%s AND pause_id=ANY(%s::uuid[]) AND resumed_at IS NULL',(closed,tenant,ids))
                _refresh_command_clocks(cur,tenant,clocks,control['safety_revision'])
                if opened['cause']=='exit' and control['mode']=='exit_stayed':
                    cur.execute("SELECT EXISTS(SELECT 1 FROM spine.triage_command_safety_private WHERE tenant_id=%s AND cause='exit' AND closed_at IS NULL)",(tenant,))
                    if not cur.fetchone()[0]:cur.execute("UPDATE spine.triage_command_retention_control SET mode='ready' WHERE tenant_id=%s",(tenant,))
                record=opened|{'observed_at':closed.astimezone(timezone.utc).isoformat()}
                budget.remaining_ms()
            finally:cur.raw.close()
        if storage_owner is None:retained.retain_safety_close(record,remaining_ms=budget.remaining_ms())
        # The next fenced synchronization/cleanup also repairs this marker if
        # its acknowledgement or local bookkeeping transaction is lost.
        with _storage_transaction(conn,tenant,retained,None,budget,storage_owner,'safety-close') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                _lock_command_clocks(cur,tenant)
                if storage_owner is not None:retained.retain_safety_close(record,remaining_ms=budget.remaining_ms())
                snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                match=next(v for v in snapshot['intervals'] if v['open']['safety_id']==identity)
                if match['close'] is None:raise ServiceUnavailable()
                cur.execute('UPDATE spine.triage_command_safety_private SET retained_frontier=greatest(retained_frontier,%s) WHERE tenant_id=%s AND safety_id=%s',(match['close_sequence'],tenant,identity))
            finally:cur.raw.close()
        budget.remaining_ms();return identity
    except Exception:
        if storage_owner is not None:raise
        raise ServiceUnavailable() from None




def _restore_session(cur,tenant,session_id,retained,control):
    cur.execute('SELECT * FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(tenant,session_id));session=_row(cur)
    if not session or str(session['store_id'])!=retained.store_id or str(session['target_epoch'])!=str(control['restore_epoch']):raise ServiceUnavailable()
    if session['state']=='reconciling':
        if control['mode']!='reconciling':raise ServiceUnavailable()
        pending=retained.pending_restore_session(tenant,str(session['source_epoch']),session['source_checkpoint'],remaining_ms=cur.budget.remaining_ms())
        if not pending or pending['session_id']!=session_id or pending['target_epoch']!=str(session['target_epoch']) or pending['upper_checkpoint']!=session['upper_checkpoint'] or _parse_stamp(pending['entry_at'])!=session['entry_at'] or pending['accounting_clock_id']!=str(session['clock_id']) or pending['safety_revision']!=session['safety_revision']:raise ServiceUnavailable()
    if session['state']=='ready' and control['mode'] not in ('ready','exit_stayed'):raise ServiceUnavailable()
    return session


def _sync_session_barrier_metadata(cur,tenant,session_id,retained,budget):
    cur.execute('SELECT source_epoch,source_checkpoint,entry_at FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(tenant,session_id));local=cur.fetchone()
    if local is None:raise ServiceUnavailable()
    record=retained.pending_restore_session(tenant,str(local[0]),local[1],remaining_ms=budget.remaining_ms())
    if not record or record['session_id']!=session_id:raise ServiceUnavailable()
    expected=[dict(value,entered_at=record['entry_at']) for value in record['barriers']]
    expected+=retained.restore_barriers(tenant,session_id,remaining_ms=budget.remaining_ms())
    identities={value['pause_id'] for value in expected}
    if len(identities)!=len(expected):raise ServiceUnavailable()
    cur.execute('SELECT pause_id FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s',(tenant,session_id))
    if not {str(row[0]) for row in cur.fetchall()}<=identities:raise ServiceUnavailable()
    for value in expected:
        entered=_parse_stamp(value['entered_at'])
        cur.execute('INSERT INTO spine.triage_command_restore_barriers_private(tenant_id,session_id,pause_id,clock_id,entered_at) VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,session_id,value['pause_id'],value['clock_id'],entered))
        cur.execute('SELECT clock_id,entered_at,closed_at FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s AND pause_id=%s',(tenant,session_id,value['pause_id']));row=cur.fetchone()
        if not row or str(row[0])!=value['clock_id'] or row[1]!=entered or row[2] is not None:raise ServiceUnavailable()
        cur.execute('SELECT clock_id FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s',(tenant,value['clock_id']))
        if cur.fetchone() is None:continue  # actual already-absent/orphan target
        cur.execute('SELECT clock_id,cause,paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND pause_id=%s',(tenant,value['pause_id']));pause=cur.fetchone()
        if pause is None:
            cur.execute("INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,'restore',%s)",(tenant,value['pause_id'],value['clock_id'],entered))
        elif str(pause[0])!=value['clock_id'] or pause[1]!='restore' or pause[2]!=entered or pause[3] is not None:raise ServiceUnavailable()
        cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(tenant,value['clock_id']))


def _restore_coverage(retained,tenant,session,budget):
    return retained.freeze_coverage(tenant=tenant,source_epoch=str(session['source_epoch']),
        source_checkpoint=session['source_checkpoint'],target_session=str(session['session_id']),
        upper_checkpoint=session['upper_checkpoint'],remaining_ms=budget.remaining_ms(),
        source_ready_receipt=session['source_ready_receipt'])


def _record_restore_outcome(cur,tenant,session,record,outcome,revision):
    encoded=json.dumps(record,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False)
    digest=hashlib.sha256(encoded.encode()).hexdigest()
    cur.execute('SELECT source_record_sha256,outcome FROM spine.triage_command_restore_outcomes_private WHERE tenant_id=%s AND session_id=%s AND operation_id=%s',(tenant,session,record['operation_id']));prior=cur.fetchone()
    if prior and (prior[0]!=digest or (prior[1] in ('already_absent','reconstructed_deleted') and prior[1]!=outcome)):raise ServiceUnavailable()
    cur.execute('INSERT INTO spine.triage_command_restore_outcomes_private(tenant_id,session_id,operation_id,source_record_sha256,outcome,observed_at,safety_revision) VALUES(%s,%s,%s,%s,%s,clock_timestamp(),%s) ON CONFLICT(tenant_id,session_id,operation_id) DO UPDATE SET outcome=EXCLUDED.outcome,observed_at=EXCLUDED.observed_at,safety_revision=EXCLUDED.safety_revision',(tenant,session,record['operation_id'],digest,outcome,revision))
    return outcome


@_storage_operation
def reconcile_retained_deletion(conn,*,tenant_id,session_id,operation_id,retained,budget=None,progress=None,keyring=None,storage_owner=None):
    """Internal exact covered command-class parity, never a human act retry."""
    tenant=canonical_uuid(tenant_id);session_id=canonical_uuid(session_id);operation_id=canonical_uuid(operation_id)
    budget=budget or Budget.start();_outer_idle(conn);deleted_kind=None
    try:
        with _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,'restore-reconcile') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                session=_restore_session(cur,tenant,session_id,retained,control)
                if keyring is not None:keyring.restore_validate(cur,control,session,retained=retained,budget=budget)
                if session['state']!='reconciling':raise ServiceUnavailable()
                coverage=_restore_coverage(retained,tenant,session,budget)
                operations=[r for r in coverage['records'] if r['kind']=='intention' and r['record']['operation_id']==operation_id]
                if len(operations)!=1:raise ServiceUnavailable()
                record=operations[0]['record'];subject=record['subject_id'];kind=record['kind']
                clocks=_lock_command_clocks(cur,tenant)
                _sync_session_barrier_metadata(cur,tenant,session_id,retained,budget)
                snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                revision=_sync_retained_safety(cur,tenant,snapshot,clocks,retained=retained,own_session=session_id)
                if revision is not None:control['safety_revision']=revision
                maintenance=CommandMaintenance(retained,storage_owner=storage_owner)
                association=maintenance._association(cur,tenant,subject,kind)
                cur.execute('SELECT outcome FROM spine.triage_command_restore_outcomes_private WHERE tenant_id=%s AND session_id=%s AND operation_id=%s',(tenant,session_id,operation_id));prior=cur.fetchone()
                absent=association is None or not association['clocks']
                if prior and prior[0] in ('already_absent','reconstructed_deleted'):
                    if not absent:raise ServiceUnavailable()
                    answer=prior[0]
                elif absent:answer=_record_restore_outcome(cur,tenant,session_id,record,'already_absent',control['safety_revision'])
                else:
                    if kind!='audit':
                        cur.execute('SELECT command_id FROM spine.triage_command_slots_private WHERE tenant_id=%s AND owner_operator_id=%s AND card_id=%s AND command_id=%s FOR UPDATE',(tenant,association['owner'],association['card'],subject));cur.fetchone()
                    current=maintenance._association(cur,tenant,subject,kind,lock=True)
                    if current!=association:raise ServiceUnavailable()
                    captured={f['clock_id']:f for f in record['clocks']}
                    if not set(association['clocks'])<=captured.keys():
                        answer=_record_restore_outcome(cur,tenant,session_id,record,'unresolved',control['safety_revision'])
                    else:
                        cur.execute('SELECT pause_id,clock_id FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s',(tenant,session_id));barrier_rows=cur.fetchall()
                        owned={str(v[0]) for v in barrier_rows}
                        owned_by_clock={clock:{str(p) for p,c in barrier_rows if str(c)==clock} for clock in association['clocks']}
                        protective=[v for v in snapshot['active_safety'] if v['safety_id']!=session_id and (v['clock_id'] is None or v['clock_id'] in association['clocks'])]
                        cur.execute('SELECT EXISTS(SELECT 1 FROM spine.legal_holds WHERE tenant_id=%s AND lifted_at IS NULL)',(tenant,));held=cur.fetchone()[0]
                        answer='stayed_for_safety' if held or protective else 'reconstructed_deleted'
                        for clock in association['clocks']:
                            # A later covered intention can contain a committed
                            # shortening missing from an earlier restored backup.
                            candidates=[r for r in coverage['records'] if r['kind']=='intention' for f in r['record']['clocks'] if f['clock_id']==clock]
                            latest=max(candidates,key=lambda r:r['sequence'])
                            fact=next(f for f in latest['record']['clocks'] if f['clock_id']==clock)
                            original=captured[clock]
                            if any(fact[k]!=original[k] for k in ('clock_id','subject_id','data_class','policy_ref','anchor_at','lifetime_seconds')):answer='unresolved';break
                            cur.execute('SELECT b.*,c.subject_ref,c.data_class AS clock_class,c.policy_ref AS clock_policy FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.clock_id=%s',(tenant,clock));basis=_row(cur)
                            if not basis or str(basis['subject_id'])!=subject or basis['subject_ref']!=subject or basis['clock_policy']!=POLICY_REF or basis['clock_class']!=fact['data_class'] or any(basis[k]!=fact[k] for k in ('data_class','policy_ref','lifetime_seconds')) or basis['anchor_at']!=_parse_stamp(fact['anchor_at']) or basis['policy_revision']>fact['policy_revision'] or fact['policy_revision']!=1+(fact['shortened_at'] is not None):
                                answer='unresolved';break
                            if basis['shortened_at'] is not None and (fact['shortened_at'] is None or basis['shortened_at']!=_parse_stamp(fact['shortened_at'])):answer='unresolved';break
                            pauses=_pause_rows(cur,tenant,clock)
                            deadline=reconstructed_deadline(fact,pauses,entry_at=session['entry_at'],owned_barrier_ids=owned_by_clock[clock])
                            if deadline is None or deadline>session['entry_at']:
                                if answer!='unresolved':answer='stayed_for_safety'
                            # Reconstitute captured committed pause-close facts
                            # before any actual deletion, never an earlier guess.
                            for pause in fact['pauses']:
                                cur.execute('INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at,resumed_at) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,pause['pause_id'],clock,pause['cause'],_parse_stamp(pause['paused_at']),_parse_stamp(pause['resumed_at'])))
                                cur.execute('UPDATE spine.retention_pauses SET resumed_at=%s WHERE tenant_id=%s AND pause_id=%s AND resumed_at IS NULL',(_parse_stamp(pause['resumed_at']),tenant,pause['pause_id']))
                            cur.execute('UPDATE spine.triage_command_clock_basis_private SET shortened_at=%s,policy_revision=%s,safety_revision=%s WHERE tenant_id=%s AND clock_id=%s',(None if fact['shortened_at'] is None else _parse_stamp(fact['shortened_at']),fact['policy_revision'],control['safety_revision'],tenant,clock))
                            if deadline is not None:cur.execute('UPDATE spine.retention_clocks SET expires_at=%s WHERE tenant_id=%s AND clock_id=%s',(deadline,tenant,clock))
                        if answer=='reconstructed_deleted':
                            maintenance._delete(cur,tenant,subject,kind,association['clocks'],owned_barriers=owned);deleted_kind=kind
                        answer=_record_restore_outcome(cur,tenant,session_id,record,answer,control['safety_revision'])
                budget.remaining_ms()
            finally:cur.raw.close()
        if progress is not None:
            if deleted_kind=='audit':progress.committed_audit_groups+=1
            elif deleted_kind is not None:progress.committed_command_groups+=1
            else:progress.stayed_groups+=1
        budget.remaining_ms();return answer
    except Exception:
        if storage_owner is not None:raise
        raise ServiceUnavailable() from None




@_storage_operation
def finalize_command_restore(conn,*,tenant_id,session_id,retained,budget=None,keyring=None,storage_owner=None):
    """Durable target baseline BEFORE local ready; completion only AFTER commit."""
    tenant=canonical_uuid(tenant_id);session_id=canonical_uuid(session_id);budget=budget or Budget.start();_outer_idle(conn)
    try:
        with _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,'restore-finalize') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                session=_restore_session(cur,tenant,session_id,retained,control)
                if session['state']=='ready':
                    if keyring is not None:
                        keyring.restore_prepare(cur,control,session,retained=retained,budget=budget)
                    ready=_restore_ready_receipt(session)
                else:
                    coverage=_restore_coverage(retained,tenant,session,budget)
                    clocks=_lock_command_clocks(cur,tenant)
                    _sync_session_barrier_metadata(cur,tenant,session_id,retained,budget)
                    snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                    revision=_sync_retained_safety(cur,tenant,snapshot,clocks,retained=retained,own_session=session_id)
                    if revision is not None:control['safety_revision']=revision
                    required={r['record']['operation_id']:r['record'] for r in coverage['records'] if r['kind']=='intention'}
                    cur.execute('SELECT operation_id,outcome FROM spine.triage_command_restore_outcomes_private WHERE tenant_id=%s AND session_id=%s',(tenant,session_id));outcomes={str(i):v for i,v in cur.fetchall()}
                    if outcomes.keys()!=required.keys() or any(v not in ('already_absent','reconstructed_deleted') for v in outcomes.values()):raise ServiceUnavailable()
                    maintenance=CommandMaintenance(retained,storage_owner=storage_owner)
                    for record in required.values():
                        association=maintenance._association(cur,tenant,record['subject_id'],record['kind'])
                        if association is not None and association['clocks']:raise ServiceUnavailable()
                    if keyring is not None:
                        keyring.restore_prepare(cur,control,session,retained=retained,budget=budget)
                    closure=_now(cur)
                    cur.execute('SELECT pause_id,clock_id,entered_at,closed_at FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s ORDER BY pause_id',(tenant,session_id));barriers=cur.fetchall()
                    owned={str(v[0]) for v in barriers}
                    if any(v[3] is not None for v in barriers):raise ServiceUnavailable()
                    closures=[{'pause_id':str(p),'clock_id':str(c),'entered_at':entered.astimezone(timezone.utc).isoformat(),'resumed_at':closure.astimezone(timezone.utc).isoformat()} for p,c,entered,_ in barriers]
                    state=[]
                    for clock in clocks:
                        cur.execute('SELECT b.*,c.expires_at FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.clock_id=%s',(tenant,clock));basis=_row(cur)
                        pauses=_pause_rows(cur,tenant,clock)
                        for pause in pauses:
                            if pause['pause_id'] in owned:
                                if pause['resumed_at'] is not None:raise ServiceUnavailable()
                                pause['resumed_at']=closure.astimezone(timezone.utc).isoformat()
                        matching=[v for v in barriers if str(v[1])==clock]
                        if matching and not all(str(v[0]) in {p['pause_id'] for p in pauses} for v in matching):raise ServiceUnavailable()
                        deadline=effective_deadline(basis['anchor_at'],basis['lifetime_seconds'],[(_parse_stamp(p['paused_at']),None if p['resumed_at'] is None else _parse_stamp(p['resumed_at'])) for p in pauses],shortened_at=basis['shortened_at'])
                        state.append({'clock_id':clock,'subject_id':str(basis['subject_id']),'data_class':basis['data_class'],
                            'anchor_at':basis['anchor_at'].astimezone(timezone.utc).isoformat(),'lifetime_seconds':basis['lifetime_seconds'],
                            'shortened_at':None if basis['shortened_at'] is None else basis['shortened_at'].astimezone(timezone.utc).isoformat(),
                            'policy_revision':basis['policy_revision'],'state':'paused' if deadline is None else 'running',
                            'expires_at':None if deadline is None else deadline.astimezone(timezone.utc).isoformat(),'pauses':pauses})
                    latest=retained.lookup_baseline(tenant,session_id,remaining_ms=budget.remaining_ms())
                    version=1 if latest is None else latest['version']+1
                    payload={'tenant':tenant,'session_id':session_id,'source_epoch':str(session['source_epoch']),
                        'target_epoch':str(session['target_epoch']),'predecessor_epoch':coverage['lineage'][-1],'source_checkpoint':session['source_checkpoint'],
                        'upper_checkpoint':session['upper_checkpoint'],'safety_revision':control['safety_revision'],
                        'safety_checkpoint':snapshot['checkpoint'],'active_safety':[v for v in snapshot['active_safety'] if v['safety_id']!=session_id],
                        'operations':[{'operation_id':i,'outcome':outcomes[i]} for i in sorted(outcomes)],
                        'clock_state':state,'closures':closures,'closure_at':closure.astimezone(timezone.utc).isoformat(),'policy_ref':POLICY_REF}
                    receipt=retained.admit_target_baseline(payload,version=version,remaining_ms=budget.remaining_ms())
                    observed=retained.lookup_baseline(tenant,session_id,version,remaining_ms=budget.remaining_ms())
                    if observed is None or observed['receipt']!=receipt or observed['payload']!=payload:raise ServiceUnavailable()
                    if retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())['checkpoint']!=snapshot['checkpoint']:raise ServiceUnavailable()
                    # Exact current-session pauses close in the one local ready
                    # transaction. Unowned/older restore and other causes remain.
                    for pause,clock,entered,_ in barriers:
                        cur.execute('UPDATE spine.retention_pauses SET resumed_at=%s WHERE tenant_id=%s AND pause_id=%s AND clock_id=%s AND resumed_at IS NULL',(closure,tenant,pause,clock))
                    cur.execute('UPDATE spine.triage_command_restore_barriers_private SET closed_at=%s WHERE tenant_id=%s AND session_id=%s AND closed_at IS NULL',(closure,tenant,session_id))
                    _refresh_command_clocks(cur,tenant,clocks,control['safety_revision'])
                    # Finalize no old prepared human action, even when its key
                    # and exact body survived the backup/restore interval.
                    cur.execute('SELECT owner_operator_id,card_id FROM spine.triage_command_slots_private WHERE tenant_id=%s ORDER BY owner_operator_id,card_id,family FOR UPDATE',(tenant,));cur.fetchall()
                    cur.execute('SELECT command_id FROM spine.triage_commands_private WHERE tenant_id=%s AND restore_epoch<>%s ORDER BY command_id FOR UPDATE',(tenant,session['target_epoch']));old=[v[0] for v in cur.fetchall()]
                    for command in old:
                        cur.execute("SELECT EXISTS(SELECT 1 FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s AND event_kind=ANY(%s))",(tenant,command,list(FINAL)))
                        if not cur.fetchone()[0]:
                            cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,'restore_indeterminate',%s) ON CONFLICT DO NOTHING",(tenant,command,closure))
                            cur.execute("UPDATE spine.triage_command_slots_private SET status='indeterminate' WHERE tenant_id=%s AND command_id=%s",(tenant,command))
                    cur.execute("UPDATE spine.triage_command_restore_sessions_private SET state='ready',baseline_id=%s,baseline_version=%s,baseline_sha256=%s,baseline_sequence=%s,ready_at=%s,safety_revision=%s,safety_checkpoint=%s WHERE tenant_id=%s AND session_id=%s",(receipt.operation_id,version,receipt.record_sha256,receipt.sequence,closure,control['safety_revision'],snapshot['checkpoint'],tenant,session_id))
                    cur.execute("UPDATE spine.triage_command_retention_control SET mode=CASE WHEN EXISTS(SELECT 1 FROM spine.triage_command_safety_private WHERE tenant_id=%s AND cause='exit' AND closed_at IS NULL) THEN 'exit_stayed' ELSE 'ready' END,reconciled_at=%s,ready_session_id=%s,ready_baseline_id=%s,ready_baseline_version=%s,ready_baseline_sha256=%s,ready_at=%s,ready_safety_revision=%s WHERE tenant_id=%s",(tenant,closure,session_id,receipt.operation_id,version,receipt.record_sha256,closure,control['safety_revision'],tenant))
                    ready={'session_id':session_id,'version':version,'baseline_id':receipt.operation_id,
                        'record_sha256':receipt.record_sha256,'ready_at':closure.astimezone(timezone.utc).isoformat(),
                        'safety_revision':control['safety_revision']}
                budget.remaining_ms()
            finally:cur.raw.close()
        # A loss here cannot undo ready. The next call reads its exact committed
        # identity, ACKs it idempotently, and never extends a pause twice.
        with _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,'restore-finalize') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                session=_restore_session(cur,tenant,session_id,retained,control)
                actual=_restore_ready_receipt(session)
                if actual!=ready or _control_ready_receipt(control)!=ready:raise ServiceUnavailable()
                if keyring is not None:
                    keyring.restore_readback(cur,control,session,retained=retained,budget=budget)
                    keyring._checkpoint('restore_pg_ready')
                retained.complete_restore(tenant,ready,remaining_ms=budget.remaining_ms())
                if keyring is not None:
                    keyring._checkpoint('restore_retained_ready')
                    keyring.restore_complete(cur,control,session,retained=retained,budget=budget)
                cur.execute('UPDATE spine.triage_command_restore_sessions_private SET completion_retained=true WHERE tenant_id=%s AND session_id=%s',(tenant,session_id))
            finally:cur.raw.close()
        budget.remaining_ms();return ready
    except Exception:
        if storage_owner is not None:raise
        raise ServiceUnavailable() from None




def _admission_debt_maintenance(cur,tenant,retained,owner,now,budget,*,storage_owner,allowance):
    """Bounded pages, existing durable handbacks, same actual debt fence.

    No new cursor table or ACK authority. Correct existing debts spend no
    mutation allowance. Traversal still restarts and consumes the finite caller
    budget: even an unchanged finite prefix can prevent later progress forever.
    Complete eventual progression needs the separate checkpoint/cursor work.
    """
    from packages.spine.triage.command_admission_retained import _StorageRetained
    context=_require_storage_cursor(cur,storage_owner,tenant)
    if (type(retained) is not _StorageRetained or context is None or retained._context is not context
            or budget is not context._budget):raise ServiceUnavailable()
    retained._check()
    if owner is not None and owner!=storage_owner._joint._owner.declaration.owner_operator_id:raise ServiceUnavailable()
    if context._operation!='debt' or type(allowance) is not int or not 1<=allowance<=SETTINGS['TC-PURGE'][1]:raise ServiceUnavailable()
    changed=0
    def handback(identity,observed,resolved):
        budget.remaining_ms()
        debt=str(uuid.uuid5(uuid.UUID(tenant),'triage-command-debt:purge:'+identity))
        cur.execute('SELECT clock_id,owner_operator_id,assignment_state,outcome FROM spine.triage_command_debts_private WHERE tenant_id=%s AND debt_id=%s',(tenant,debt));prior=cur.fetchone()
        if prior is None and (resolved or now<observed+timedelta(seconds=SETTINGS['TC-PAUSE'][1])):return 0
        desired=('assigned' if owner else 'unassigned','resolved' if resolved else 'unresolved')
        if prior and (None if prior[1] is None else str(prior[1]))==owner and tuple(prior[2:])==desired:return 0
        clock=str(prior[0]) if prior else _clock(cur,tenant,debt,'triage_command_purge_private',now,SETTINGS['TC-PURGE-ACCOUNT'][1],retained=retained)
        cur.execute('INSERT INTO spine.triage_command_debts_private(tenant_id,debt_id,subject_id,subject_kind,observed_at,owner_operator_id,assignment_state,outcome,clock_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(tenant_id,debt_id) DO UPDATE SET owner_operator_id=EXCLUDED.owner_operator_id,assignment_state=EXCLUDED.assignment_state,outcome=EXCLUDED.outcome',(tenant,debt,identity,'purge',now,owner,*desired,clock))
        return 1

    # Completion is looked up from actual existing unresolved debt identities,
    # independently of the pending scan. No completed R prefix or first100
    # existing rows can hide an already handed-back operation's later ACK.
    after=None
    while changed<allowance:
        budget.remaining_ms()
        cur.execute("SELECT debt_id,subject_id FROM spine.triage_command_debts_private WHERE tenant_id=%s AND subject_kind='purge' AND outcome<>'resolved' AND (%s::uuid IS NULL OR debt_id>%s::uuid) ORDER BY debt_id LIMIT %s",(tenant,after,after,SETTINGS['TC-PURGE'][1]));rows=cur.fetchall()
        for debt,identity in rows:
            after=str(debt);budget.remaining_ms()
            if after!=str(uuid.uuid5(uuid.UUID(tenant),'triage-command-debt:purge:'+str(identity))):raise ServiceUnavailable()
            actual=retained.lookup(str(identity),remaining_ms=budget.remaining_ms())
            if actual is None:
                actual=retained.admission_deletion_for_clock(tenant,str(identity),remaining_ms=budget.remaining_ms())
            if actual is not None and actual['record'].get('format')=='holds-admission-deletion/v1':
                record=actual['record'];resolved=actual['completion']=='completed'
                # A retained completion is not proof that a contradictory
                # physical home/clock has not reappeared. Recheck actual absence
                # before resolving this operation OR clock debt identity.
                if resolved:retained._admission_absent(record)
                changed+=handback(str(identity),_parse_stamp(record['observed_at']),resolved)
                if changed>=allowance:return changed
        if len(rows)<SETTINGS['TC-PURGE'][1]:break

    # ONLY pending records consume these finite pages. Durable unchanged debt
    # rows are skipped by handback, rather than moving a100-record blind spot
    # from completed history to the first100 unresolved intentions.
    after=0
    while changed<allowance:
        page=retained.admission_deletion_page(tenant,remaining_ms=budget.remaining_ms(),after_sequence=after)
        for item in page['records']:
            record=item['record']
            changed+=handback(record['operation_id'],_parse_stamp(record['observed_at']),False)
            if changed>=allowance:return changed
        if page['done']:break
        if page['next_sequence']<=after:raise ServiceUnavailable()
        after=page['next_sequence']

    # Unsupported profile-accounting cleanup remains refused, with its actual
    # due physical obligation handed back here. Known correct debt does not
    # monopolize the next page or a later visit's mutation allowance.
    after=None
    while changed<allowance:
        budget.remaining_ms()
        cur.execute("SELECT b.clock_id,c.expires_at FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.data_class=ANY(%s) AND c.expires_at<=%s AND (%s::uuid IS NULL OR b.clock_id>%s::uuid) ORDER BY b.clock_id LIMIT %s",(tenant,['holds_reservation_control_private','holds_admission_accounting_private'],now-timedelta(seconds=SETTINGS['TC-PAUSE'][1]),after,after,SETTINGS['TC-PURGE'][1]));rows=cur.fetchall()
        for clock,deadline in rows:
            after=str(clock);changed+=handback(after,deadline,False)
            if changed>=allowance:return changed
        if len(rows)<SETTINGS['TC-PURGE'][1]:break
    return changed


@_storage_operation
def command_lifecycle_maintenance(conn,*,tenant_id,retained,keyring=None,
                                  retention_owner_operator_id=None,budget=None,storage_owner=None):
    """Bounded private owned handoff and explicit fictional key cadence.

    No emergency paging, send, new reader, default owner or acknowledgement.
    Stable active directory identity is injected by the existing retention owner.
    Missing/disabled configuration remains an internal unassigned unresolved row.
    """
    tenant=canonical_uuid(tenant_id);budget=budget or Budget.start();_outer_idle(conn)
    owner=None if retention_owner_operator_id is None else canonical_uuid(retention_owner_operator_id)
    if storage_owner is not None and owner is not None and owner!=storage_owner._joint._owner.declaration.owner_operator_id:raise ServiceUnavailable()
    groups=0;rotate=None;retire=[];mode=None
    try:
        if storage_owner is None and keyring is not None and not isinstance(keyring,FictionalKeyLifecycle):raise ServiceUnavailable()
        with _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,'debt') as storage_context:
            retained=_storage_retained(retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
            try:
                if owner is not None:
                    cur.execute('SELECT active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s FOR SHARE',(tenant,owner));row=cur.fetchone()
                    if not row or not row[0]:owner=None
                clocks=_lock_command_clocks(cur,tenant);now=_now(cur);entries={}
                cur.execute('SELECT session_id,entry_at,state FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s ORDER BY entry_at,session_id LIMIT %s',(tenant,SETTINGS['TC-PURGE'][1]))
                for identity,observed,state in cur.fetchall():entries[('restore',str(identity))]=(observed,state=='ready')
                admissions=retained.pending_admissions(tenant,remaining_ms=budget.remaining_ms())
                for pending in admissions:
                    entries[('restore',pending['session_id'])]=(_parse_stamp(pending['entry_at']),False)
                snapshot=retained.safety_snapshot(tenant,remaining_ms=budget.remaining_ms())
                for interval in snapshot['intervals']:
                    value=interval['open']
                    if value['safety_id'] not in {i for kind,i in entries if kind=='restore'}:
                        entries[('safety',value['safety_id'])]=(_parse_stamp(value['observed_at']),interval['close'] is not None)
                cur.execute('SELECT operation_id,observed_at,disposition,completion_retained FROM spine.triage_command_purge_private WHERE tenant_id=%s ORDER BY observed_at,operation_id LIMIT %s',(tenant,SETTINGS['TC-PURGE'][1]))
                for identity,observed,disposition,completed in cur.fetchall():entries[('purge',str(identity))]=(observed,disposition=='completed' and completed)
                cur.execute("SELECT b.clock_id,c.expires_at FROM spine.triage_command_clock_basis_private b JOIN spine.retention_clocks c USING(tenant_id,clock_id) WHERE b.tenant_id=%s AND b.data_class=ANY(%s) AND c.expires_at<=%s ORDER BY c.expires_at,b.clock_id LIMIT %s",(tenant,['triage_command_binding_private','triage_command_recovery_private','triage_command_access_private'],now-timedelta(seconds=SETTINGS['TC-PAUSE'][1]),SETTINGS['TC-PURGE'][1]))
                for clock,deadline in cur.fetchall():entries[('purge',str(clock))]=(deadline,False)
                cur.execute('SELECT subject_kind,subject_id FROM spine.triage_command_debts_private WHERE tenant_id=%s ORDER BY observed_at,debt_id LIMIT %s',(tenant,SETTINGS['TC-PURGE'][1]));existing={(kind,str(identity)) for kind,identity in cur.fetchall()}
                for (kind,identity),(observed,resolved) in sorted(entries.items(),key=lambda item:(item[1][0],item[0])):
                    if groups>=SETTINGS['TC-PURGE'][1]:break
                    if (kind,identity) not in existing and (resolved or now<observed+timedelta(seconds=SETTINGS['TC-PAUSE'][1])):continue
                    debt=str(uuid.uuid5(uuid.UUID(tenant),'triage-command-debt:'+kind+':'+identity))
                    cur.execute('SELECT clock_id,owner_operator_id,assignment_state,outcome FROM spine.triage_command_debts_private WHERE tenant_id=%s AND debt_id=%s',(tenant,debt));prior=cur.fetchone()
                    desired=('assigned' if owner else 'unassigned','resolved' if resolved else 'unresolved')
                    if prior and (None if prior[1] is None else str(prior[1]))==owner and tuple(prior[2:])==desired:continue
                    clock=str(prior[0]) if prior else _clock(cur,tenant,debt,'triage_command_purge_private',now,SETTINGS['TC-PURGE-ACCOUNT'][1],retained=retained)
                    cur.execute('INSERT INTO spine.triage_command_debts_private(tenant_id,debt_id,subject_id,subject_kind,observed_at,owner_operator_id,assignment_state,outcome,clock_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(tenant_id,debt_id) DO UPDATE SET owner_operator_id=EXCLUDED.owner_operator_id,assignment_state=EXCLUDED.assignment_state,outcome=EXCLUDED.outcome',(tenant,debt,identity,kind,now,owner,'assigned' if owner else 'unassigned','resolved' if resolved else 'unresolved',clock))
                    groups+=1
                if storage_context is not None and groups<SETTINGS['TC-PURGE'][1]:
                    groups+=_admission_debt_maintenance(cur,tenant,retained,owner,now,budget,
                        storage_owner=storage_owner,allowance=SETTINGS['TC-PURGE'][1]-groups)
                # Resolved operational accounting is nonrecursive. It cannot
                # destroy its unresolved handoff or any clock under protection.
                if control['mode']=='ready' and not snapshot['active_safety'] and groups<SETTINGS['TC-PURGE'][1]:
                    retained.traffic_guard(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),local_receipt=_control_ready_receipt(control))
                    cur.execute('SELECT EXISTS(SELECT 1 FROM spine.legal_holds WHERE tenant_id=%s AND lifted_at IS NULL)',(tenant,));held=cur.fetchone()[0]
                    if not held:
                        cur.execute("SELECT debt_id,clock_id FROM spine.triage_command_debts_private WHERE tenant_id=%s AND outcome='resolved' ORDER BY observed_at,debt_id LIMIT %s",(tenant,SETTINGS['TC-PURGE'][1]-groups))
                        for debt,clock in cur.fetchall():
                            facts=CommandMaintenance(retained,storage_owner=storage_owner)._facts(cur,tenant,str(clock),str(debt))
                            if facts is None or _parse_stamp(facts['expires_at'])>now:continue
                            cur.execute('DELETE FROM spine.triage_command_debts_private WHERE tenant_id=%s AND debt_id=%s',(tenant,debt))
                            _delete_accounting_clock(cur,tenant,str(clock));groups+=1
                mode='reconciling' if admissions else control['mode']
                budget.remaining_ms()
            finally:cur.raw.close()
        # Retained operational debts must survive unavailable key custody or
        # explicit restore. Reconciliation can mutate a pending key intent and
        # is permitted only after the independent debt transaction commits.
        if storage_owner is not None:
            if mode=='ready' and groups<SETTINGS['TC-PURGE'][1]:
                groups+=storage_owner.storage_cadence(conn,tenant_id=tenant,retained=retained,budget=budget,limit=SETTINGS['TC-PURGE'][1]-groups)
            budget.remaining_ms();return {'groups':groups,'mode':mode}
        if mode=='ready' and keyring is not None and groups<SETTINGS['TC-PURGE'][1]:
            completed=keyring.reconcile_lifecycle(conn,tenant_id=tenant,retained=retained,budget=budget)
            if type(completed) is not int or not 0<=completed<=1:raise ServiceUnavailable()
            groups+=completed
        if mode=='ready' and keyring is not None and groups<SETTINGS['TC-PURGE'][1]:
            with _storage_transaction(conn,tenant,retained,keyring,budget,storage_owner,'debt') as storage_context:
                retained=_storage_retained(retained,storage_context)
                cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
                try:
                    if control['mode']!='ready':raise ServiceUnavailable()
                    keyring.validate_control(tenant,control,remaining_ms=budget.remaining_ms())
                    retained.traffic_guard(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),local_receipt=_control_ready_receipt(control))
                    # Reconciliation may have advanced the inventory. Select
                    # cadence/retirement work only from this newly fenced view.
                    now=_now(cur)
                    cur.execute("SELECT key_id,created_at FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND state='current'",(tenant,PURPOSE));current=cur.fetchone()
                    if not current:raise ServiceUnavailable()
                    if now>=current[1]+timedelta(seconds=SETTINGS['TC-KEY'][1]):rotate='TEST_ONLY_TRIAGE_BINDING_'+uuid.uuid4().hex
                    cur.execute("SELECT k.key_id FROM spine.triage_command_keys_private k WHERE k.tenant_id=%s AND k.purpose=%s AND k.state='lookup' AND NOT EXISTS(SELECT 1 FROM spine.triage_command_binding_private b WHERE b.tenant_id=k.tenant_id AND b.purpose=k.purpose AND b.key_id=k.key_id) ORDER BY k.key_id LIMIT %s",(tenant,PURPOSE,SETTINGS['TC-PURGE'][1]-groups))
                    retire=[v[0] for v in cur.fetchall()]
                    budget.remaining_ms()
                finally:cur.raw.close()
        # Each key transition reacquires the exclusive fence, rechecks the full
        # retained binding inventory, and shares this visit's remaining budget.
        if rotate and groups<SETTINGS['TC-PURGE'][1]:
            rotate_or_retire_fictional_key(conn,tenant_id=tenant,keyring=keyring,new_key_id=rotate,
                synthetic_bytes=hashlib.sha256(('TEST_ONLY_PUBLIC_FICTIONAL:'+rotate).encode()).digest(),retained=retained,budget=budget)
            groups+=1
        for key in retire:
            if groups>=SETTINGS['TC-PURGE'][1]:break
            rotate_or_retire_fictional_key(conn,tenant_id=tenant,keyring=keyring,retire_key_id=key,retained=retained,budget=budget);groups+=1
        budget.remaining_ms();return {'groups':groups,'mode':mode}
    except Exception:
        if storage_owner is not None:raise
        raise ServiceUnavailable() from None




def _delete_accounting_clock(cur,tenant,clock):
    cur.execute('DELETE FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(tenant,clock))
    cur.execute('DELETE FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s AND resumed_at IS NOT NULL',(tenant,clock))
    cur.execute('DELETE FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s',(tenant,clock))


@_storage_operation
def _cleanup_command_accounting(conn,tenant,subject,kind,retained,budget,progress,allowance,*,storage_owner=None):
    """One complete age-qualified prefix, external floor BEFORE local cleanup.

    Purge, restore and safety accounting have the same registered30d class.
    Deleting any of them creates no successor journal/clock. A partial prefix,
    pending close, active hold or a not-yet-due constituent stays whole.
    """
    homes={'accounting':('triage_command_purge_private','operation_id','clock_id','observed_at'),
           'restore_accounting':('triage_command_restore_sessions_private','session_id','clock_id','entry_at'),
           'safety_accounting':('triage_command_safety_private','safety_id','accounting_clock_id','opened_at')}
    table,identity,clock_column,anchor_column=homes[kind];removed=[]
    with _storage_transaction(conn,tenant,retained,None,budget,storage_owner,'accounting') as storage_context:
        retained=_storage_retained(retained,storage_context)
        cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=storage_owner,storage_context=storage_context)
        try:
            if control['mode']!='ready':return 'stayed'
            retained.traffic_guard(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),local_receipt=_control_ready_receipt(control))
            _lock_command_clocks(cur,tenant)
            cur.execute('SELECT * FROM spine.'+table+' WHERE tenant_id=%s AND '+identity+'=%s FOR UPDATE',(tenant,subject));target=_row(cur)
            if target is None:return 'stayed'
            if kind=='accounting':
                if target['disposition']!='completed' or str(target['retained_store_id'])!=retained.store_id:return 'stayed'
                if not target['completion_retained']:
                    retained.record_completion(subject,'completed',remaining_ms=budget.remaining_ms())
                    cur.execute('UPDATE spine.triage_command_purge_private SET completion_retained=true WHERE tenant_id=%s AND operation_id=%s',(tenant,subject));return 'stayed'
            elif kind=='restore_accounting':
                if target['state']!='ready' or str(target['store_id'])!=retained.store_id:return 'stayed'
                if not target['completion_retained']:
                    retained.complete_restore(tenant,_restore_ready_receipt(target),remaining_ms=budget.remaining_ms())
                    cur.execute('UPDATE spine.triage_command_restore_sessions_private SET completion_retained=true WHERE tenant_id=%s AND session_id=%s',(tenant,subject));return 'stayed'
            elif target['closed_at'] is None:return 'stayed'
            coverage=retained.require_current_coverage(tenant,str(control['restore_epoch']),remaining_ms=budget.remaining_ms(),source_ready_receipt=_control_ready_receipt(control))
            if coverage['active_safety']:return 'stayed'
            cur.execute('SELECT EXISTS(SELECT 1 FROM spine.legal_holds WHERE tenant_id=%s AND lifted_at IS NULL)',(tenant,))
            if cur.fetchone()[0]:return 'stayed'
            def belongs(row):
                value=row['record']
                if kind=='accounting':return row['kind'] in ('intention','completion') and value.get('operation_id')==subject
                if kind=='restore_accounting':return value.get('session_id')==subject or (row['kind'] in ('safety_open','safety_close') and value.get('safety_id')==subject)
                return row['kind'] in ('safety_open','safety_close') and value.get('safety_id')==subject
            points=[row['sequence'] for row in coverage['records'] if belongs(row)]
            if points:frontier=max(points)
            else:
                marker=target['retained_sequence'] if kind=='accounting' else target['baseline_sequence'] if kind=='restore_accounting' else target['retained_frontier']
                if marker is None or marker<1 or marker>coverage['floor']:return 'stayed'
                frontier=coverage['floor']
            prefix=[row for row in coverage['records'] if row['sequence']<=frontier]
            operations={row['record']['operation_id'] for row in prefix if row['kind'] in ('intention','completion')}
            sessions={row['record']['session_id'] for row in prefix if row['kind'] in ('restore_session','restore_barrier','target_baseline','target_ready')}
            safety={row['record']['safety_id'] for row in prefix if row['kind'] in ('safety_open','safety_close')}-sessions
            if kind=='accounting':operations.add(subject)
            elif kind=='restore_accounting':sessions.add(subject)
            else:safety.add(subject)
            reserved=len(operations)+len(sessions)+len(safety)
            if reserved<1 or reserved>allowance:return 'stayed'
            def stayed():return ('stayed',reserved,set())
            plans=[]
            for category,ids in (('accounting',operations),('restore_accounting',sessions),('safety_accounting',safety)):
                home,key,clock_key,anchor_key=homes[category]
                for item in sorted(ids):
                    cur.execute('SELECT * FROM spine.'+home+' WHERE tenant_id=%s AND '+key+'=%s FOR UPDATE',(tenant,item));plan=_row(cur)
                    if plan is None:
                        if category!='accounting':return stayed()
                        cur.execute("SELECT 1 FROM spine.triage_command_restore_outcomes_private o JOIN spine.triage_command_restore_sessions_private s USING(tenant_id,session_id) WHERE o.tenant_id=%s AND o.operation_id=%s AND o.session_id=ANY(%s::uuid[]) AND s.state='ready' AND o.outcome=ANY(%s)",(tenant,item,sorted(sessions),['reconstructed_deleted','already_absent']))
                        if cur.fetchone() is None:return stayed()
                        continue
                    if category=='accounting' and (plan['disposition']!='completed' or not plan['completion_retained']):return stayed()
                    if category=='restore_accounting' and (plan['state']!='ready' or not plan['completion_retained']):return stayed()
                    if category=='safety_accounting' and plan['closed_at'] is None:return stayed()
                    facts=CommandMaintenance(retained,storage_owner=storage_owner)._facts(cur,tenant,str(plan[clock_key]),item)
                    if facts is None or _parse_stamp(facts['anchor_at'])!=plan[anchor_key] or _parse_stamp(facts['expires_at'])>_now(cur):return stayed()
                    plans.append((category,item,plan))
            for row in coverage['records']:
                if row['sequence']<=frontier:continue
                value=row['record']
                if (row['kind'] in ('intention','completion') and value.get('operation_id') in operations
                    or row['kind'] in ('restore_session','restore_barrier','target_baseline','target_ready') and value.get('session_id') in sessions
                    or row['kind'] in ('safety_open','safety_close') and value.get('safety_id') in safety|sessions):return stayed()
            if not plans or len(plans)>allowance:return stayed()
            retained.advance_floor(tenant=tenant,epoch=str(control['restore_epoch']),new_floor=frontier,
                eligible_operations=sorted(operations),eligible_sessions=sorted(sessions),eligible_safety=sorted(safety),remaining_ms=budget.remaining_ms())
            for category,item,plan in plans:
                home,key,clock_key,_=homes[category]
                if category=='restore_accounting':
                    cur.execute('DELETE FROM spine.triage_command_restore_outcomes_private WHERE tenant_id=%s AND session_id=%s',(tenant,item))
                    cur.execute('DELETE FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s',(tenant,item))
                cur.execute('DELETE FROM spine.'+home+' WHERE tenant_id=%s AND '+key+'=%s',(tenant,item))
                _delete_accounting_clock(cur,tenant,str(plan[clock_key]))
                cur.execute("UPDATE spine.triage_command_debts_private SET outcome='resolved' WHERE tenant_id=%s AND subject_id=%s",(tenant,item))
                removed.append(item)
            budget.remaining_ms()
        finally:cur.raw.close()
    progress.committed_accounting_groups+=len(removed)
    progress.stayed_groups+=reserved-len(removed)
    return ('completed',reserved,set(removed))




class CommandRestore:
    """Bounded command-only visitor for an explicitly admitted restore session.

    No automatic source admission or performer/body path exists here.
    An explicit keyring joins durable key metadata to the retained protocol.
    Its caller uses command_restore_for_worker for the closed World boundary.
    """
    def __init__(self,retained,*,session_id,keyring=None,storage_owner=None):
        self.retained=retained;self.session_id=canonical_uuid(session_id);self.keyring=keyring;self.storage_owner=storage_owner

    @_storage_visitor
    def visit(self,conn,*,tenant_id,budget,progress):
        tenant=canonical_uuid(tenant_id);_outer_idle(conn)
        with _storage_transaction(conn,tenant,self.retained,self.keyring,budget,self.storage_owner,'restore-visit') as storage_context:
            retained=_storage_retained(self.retained,storage_context)
            cur,control=_lifecycle_entry(conn,tenant,budget,storage_owner=self.storage_owner,storage_context=storage_context)
            try:
                session=_restore_session(cur,tenant,self.session_id,retained,control)
                if self.keyring is not None:self.keyring.restore_validate(cur,control,session,retained=retained,budget=budget)
                if session['state']=='ready':pending=[];already_ready=True
                else:
                    coverage=_restore_coverage(retained,tenant,session,budget);already_ready=False
                    cur.execute('SELECT operation_id,outcome FROM spine.triage_command_restore_outcomes_private WHERE tenant_id=%s AND session_id=%s',(tenant,self.session_id));outcomes={str(i):v for i,v in cur.fetchall()}
                    pending=[r['record']['operation_id'] for r in coverage['records'] if r['kind']=='intention' and outcomes.get(r['record']['operation_id']) not in ('reconstructed_deleted','already_absent')]
            finally:cur.raw.close()
        if already_ready:
            finalize_command_restore(conn,tenant_id=tenant,session_id=self.session_id,retained=self.retained,budget=budget,keyring=self.keyring,storage_owner=self.storage_owner)
            return progress.report()
        stayed=False
        for operation in pending[:SETTINGS['TC-PURGE'][1]]:
            answer=reconcile_retained_deletion(conn,tenant_id=tenant,session_id=self.session_id,
                operation_id=operation,retained=self.retained,budget=budget,progress=progress,keyring=self.keyring,storage_owner=self.storage_owner)
            validate_worker_progress(progress.report())
            if answer in ('stayed_for_safety','unresolved'):stayed=True
        if len(pending)>SETTINGS['TC-PURGE'][1]:progress.visit_budget_exhausted=True
        elif not stayed:
            finalize_command_restore(conn,tenant_id=tenant,session_id=self.session_id,retained=self.retained,budget=budget,keyring=self.keyring,storage_owner=self.storage_owner)
        return progress.report()

