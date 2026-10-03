# The per-(person×class×card) DEK envelope (D-022, 0007's dek_registry) —
# pass-2 increment: the envelope carries the SALT for content commitments
# (H(salt‖content) in sealed payloads; shredding the envelope destroys the
# salt, so a sealed commitment stops being dictionary-attackable and a
# substituted blob stays verifier-detectable while the envelope lives).
#
# WRAP MODE — DEV-IDENTITY, LOUDLY (T0): wrapped_dek stores the salt
# UNWRAPPED. The real KEK wrap lands at the AWS/KMS slice and the week-12
# key ceremony (the chain is honestly "pre-ceremony" until then — the
# calendar's own words). Recorded in the G-12 ledger entry; changing the
# wrap mode is that slice's declared work, not a drift.
import hashlib
import secrets

from packages.spine.tenancy import assert_session_tenant


def ensure_envelope(conn, *, tenant_id: str, person_ref: str,
                    data_class: str, card_id: str, overflow_claim=None) -> tuple[str, bytes]:
    """Return (dek_id, salt) for the slice, creating the envelope if new.

    Runs inside the caller's transaction — envelope birth commits with the
    report that references it, or not at all.
    """
    if overflow_claim is not None:
        created = overflow_create_envelope(conn, overflow_claim=overflow_claim)
        # The SQL entry derives its own person/class/card from locked input.
        # Compare the existing four scoped arguments; they confer no authority.
        with owner_transaction(conn):
            with conn.cursor() as cur:
                cur.execute("SELECT tenant_id, person_ref, data_class, card_id FROM "
                            "spine.dek_registry WHERE tenant_id=%s AND dek_id=%s",
                            (tenant_id,created['artifact_id']))
                row=cur.fetchone()
                if row is None or cur.fetchone() is not None or tuple(str(x) for x in row)!=(tenant_id,person_ref,data_class,card_id) or created['card_id']!=card_id:
                    raise OverflowBindingError('OV_BINDING_REFUSED','23514')
        return created['artifact_id'],created['salt']
    with conn.cursor() as cur:
        cur.execute(
            "SELECT dek_id, wrapped_dek FROM spine.dek_registry "
            "WHERE tenant_id = %s AND person_ref = %s AND data_class = %s "
            "AND card_id IS NOT DISTINCT FROM %s AND shredded_at IS NULL",
            (tenant_id, person_ref, data_class, card_id))
        row = cur.fetchone()
        if row is not None:
            return str(row[0]), bytes(row[1])
        salt = secrets.token_bytes(32)
        cur.execute(
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
            "data_class, card_id, wrapped_dek, salt_commitment) "
            "VALUES (%s, %s, %s, %s, %s, %s) RETURNING dek_id",
            (tenant_id, person_ref, data_class, card_id, salt,
             hashlib.sha256(salt).digest()))
        return str(cur.fetchone()[0]), salt


def content_commitment(salt: bytes, content_text: str) -> dict:
    return {"alg": "sha256-salted-v1",
            "hex": hashlib.sha256(salt + content_text.encode()).hexdigest()}


# Which domain content each data class covers — the shred must erase
# what its envelope claims to cover, or "content gone" is a lie (the
# slice-close redundancy pass caught exactly that over-claim: the salt
# died while the plaintext sat in spine.reports.content_text).
# Per-column encryption under the DEK is the deeper cure and lands with
# the KMS slice; until then the shred ERASES the column outright, which
# delivers the same promise to the person.
# The sentinel is matched UNAMBIGUOUSLY (door F1): intake stores
# `person_ref = reporter_ref or "anonymous"` because the registry column
# is NOT NULL, so 'anonymous' means EITHER a NULL reporter OR a reporter
# whose ref is literally that string. Both must erase — the first branch
# catches the literal, the second the NULL. The earlier
# `IS NOT DISTINCT FROM NULL` form silently matched neither.
_CONTENT_OF_CLASS = {
    "report_content": (
        "UPDATE spine.reports SET content_text = '' "
        "WHERE tenant_id = %s AND card_id = %s "
        "AND (reporter_ref = %s "
        "     OR (%s = 'anonymous' AND reporter_ref IS NULL))"),
    # §5.0's W5-1: "a model's paraphrase is new bytes." Until 0124 those
    # bytes landed in `spine.ai_runs.output` — immutable at rest (0007
    # R4), so a shred could not reach them, and a door watched a member's
    # erasure report SUCCESS while the paraphrase sat there permanently.
    # 0124's `spine.ai_prose` is the shreddable home; its `person_ref` is
    # `spine.reports.reporter_ref` VERBATIM and nullable like its source,
    # so the sentinel branch below is the SAME rule as the one above and
    # not a second one that could drift from it.
    "ai_prose": (
        "UPDATE spine.ai_prose SET prose = '{}'::json "
        "WHERE tenant_id = %s AND card_id = %s "
        "AND (person_ref = %s "
        "     OR (%s = 'anonymous' AND person_ref IS NULL))"),
}


def shred_envelope(conn, *, tenant_id: str, dek_id: str) -> None:
    """Destroy the key material of this person's SLICE, and its content.

    Content gone, proof intact (E10.3): the sealed chain keeps its
    salted commitments — verifiable forever — while the salt and the
    plaintext both cease to exist. The `retention.shredded` SEAL and the
    effective-clock lawfulness checks land at the retention slice; this
    is the destruction primitive only.

    **THE SLICE, NOT THE ONE ENVELOPE — AND THAT IS WHAT MAKES ONE ACT
    ERASE THE PARAPHRASE WITH THE WORDS IT PARAPHRASED.** The registry is
    "per person × class × card" (D-022), but a member's erasure is about
    the PERSON's content on the card, never about one CLASS of it. While
    `report_content` was the only class the difference was invisible;
    0124 adds `ai_prose`, and had this function kept shredding the single
    envelope it was handed, erasing a report would have left the model's
    retelling of that report untouched — the P0 again, one degree turned,
    and resting on every future caller remembering a second call. So the
    whole (tenant × person_ref × card_id) slice is resolved here, each
    envelope is erased through its OWN registered scrub, and every one of
    them is marked shredded.

    The two refusals are unchanged in rule and now reach further: a class
    in the slice with no registered content location, and a scrub that
    erased nothing, each RAISE. If the whole slice cannot be erased, no
    shred is reported — a partial erasure announced as a complete one is
    the harm this primitive exists to prevent.
    """
    # Discover without taking a registry lock; protected locking begins at
    # transfer then card, so first prose birth cannot slip behind this shred.
    with owner_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur,tenant_id)
            cur.execute("SELECT EXISTS (SELECT 1 FROM spine.dek_registry x "
                        "JOIN spine.dek_registry d ON d.tenant_id=x.tenant_id "
                        "AND d.person_ref=x.person_ref AND d.card_id IS NOT DISTINCT FROM x.card_id "
                        "WHERE x.tenant_id=%s AND x.dek_id=%s "
                        "AND (d.overflow_claim_id IS NOT NULL OR EXISTS "
                        "(SELECT 1 FROM spine.report_content_eligibility b "
                        "WHERE b.tenant_id=d.tenant_id AND b.source_dek_id=d.dek_id)))",
                        (tenant_id,dek_id))
            bound=cur.fetchone()[0]
        if bound:
            shred_bound_slice(conn,tenant_id=tenant_id,dek_id=dek_id)
            return
    with owner_transaction(conn):
        with conn.cursor() as cur:
            # `assert_session_tenant`, the COMPARING half, because this
            # seam CARRIES the tenant: the caller hands `tenant_id` in
            # and every statement below scopes by that parameter. The
            # slice read is NEW here — 0124 turned one envelope's
            # `fetchone` into a `fetchall` over the person's whole slice
            # — and on a BYPASSING connection that read resolves against
            # whatever campus it was handed, which this primitive then
            # DESTROYS. `session_tenant`, the sourcing half, would SOURCE
            # a campus instead of checking the one the caller named: the
            # wrong half for a destructive seam.
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT person_ref, card_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND dek_id = %s FOR UPDATE",
                (tenant_id, dek_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no envelope {dek_id!r} in this tenant")
            person_ref, card_id = row
            # `IS NOT DISTINCT FROM` for the card, as `ensure_envelope`
            # has always used: S7-1's card-less slice (an un-anchored
            # appeal) is architecture-real and `= NULL` would match none
            # of it. Ordered so a failure is reproducible rather than
            # whichever class the planner reached first.
            #
            # **AND THAT IS TRUE OF THIS QUERY ONLY — SAID HERE BECAUSE A
            # READER WOULD OTHERWISE TAKE IT FOR THE WHOLE FUNCTION.**
            # The SCRUBS this loop then runs both match the card with a
            # plain `card_id = %s` (see `_CONTENT_OF_CLASS` above), which
            # is never true of NULL. So a card-less slice is RESOLVED
            # here and then REFUSED below at the rowcount: it erases
            # nothing and raises, rather than reporting a shred it did
            # not make. `report_content`'s `=` is byte-identical at
            # `eb18e29` — this landing did not cause it and does not cure
            # it — and `ai_prose`'s is NEW HERE, written to that same
            # shape on purpose so the two stay ONE rule rather than two
            # that can drift; saying "both are pre-existing" would be
            # true of one of them. It fails in the safe direction, and no
            # path reaches it today, because both registry writers pass a
            # real card (`intake.py`'s `report_content`, `runs.py`'s
            # `ai_prose`) and `spine.ai_prose.card_id` is NOT NULL by
            # 0124. The card-less scrub is DEFERRED, not built — and
            # deferred is the word, because NO DOCKET ROW EXISTS FOR IT:
            # the deferral is disclosed in this landing's banner, land
            # message and handoff entry. Moving these statements to
            # `IS NOT DISTINCT FROM` is a behaviour change to a
            # destructive primitive and is the founder's to rule.
            cur.execute(
                "SELECT dek_id, data_class FROM spine.dek_registry "
                "WHERE tenant_id = %s AND person_ref = %s "
                "AND card_id IS NOT DISTINCT FROM %s "
                "ORDER BY data_class FOR UPDATE",
                (tenant_id, person_ref, card_id))
            slice_ = cur.fetchall()
            for envelope_id, data_class in slice_:
                scrub = _CONTENT_OF_CLASS.get(data_class)
                if scrub is None:
                    raise ValueError(
                        f"data class {data_class!r} has no registered content "
                        "location — refusing to claim a shred it cannot make")
                cur.execute(scrub,
                            (tenant_id, card_id, person_ref, person_ref))
                if cur.rowcount == 0:
                    # The same rule one step further: refuse rather than
                    # report a shred that erased nothing. A silent no-op
                    # here is indistinguishable from erasure to every
                    # caller.
                    raise ValueError(
                        f"shred erased no content for envelope "
                        f"{envelope_id!r} (class {data_class!r}) — refusing "
                        "to report a shred that did not happen")
            cur.execute(
                "UPDATE spine.dek_registry SET wrapped_dek = %s, "
                "shredded_at = now() "
                "WHERE tenant_id = %s AND dek_id = ANY(%s::uuid[])",
                (b"", tenant_id, [str(e) for e, _ in slice_]))


# One fixed physical decoder shared by real intake, damper and U4 callers.
from datetime import datetime as _datetime
from decimal import Decimal as _Decimal
from uuid import UUID as _UUID
import json as _json
import psycopg as _psycopg
from psycopg import rows as _rows
from psycopg.pq import TransactionStatus as _TransactionStatus
from psycopg.types.json import Jsonb as _Jsonb, set_json_loads as _set_json_loads

class OverflowBindingError(RuntimeError):
    def __init__(self,code='OV_BINDING_REFUSED',sqlstate='23514'):
        self.code,self.sqlstate=code,sqlstate
        super().__init__(code)

class OverflowDatabaseError(RuntimeError):
    def __init__(self,sqlstate=None,world_failure=False):
        self.code,self.sqlstate='OV_DATABASE_FAILURE',sqlstate
        self.world_failure=world_failure
        super().__init__(self.code)

class OverflowTransportError(RuntimeError):
    code='OV_TRANSPORT_INVALID'
    def __init__(self): super().__init__(self.code)

_OV_JSON_NULL=object()

def _overflow_json_loads(text):
    def constant(_): raise OverflowTransportError()
    value=_json.loads(text,parse_int=int,parse_float=_Decimal,parse_constant=constant)
    return _OV_JSON_NULL if value is None else value

def _overflow_json_dumps(value):
    if value is None:return 'null'
    if type(value) is bool:return 'true' if value else 'false'
    if type(value) is str:return _json.dumps(value)
    if type(value) is int:return str(value)
    if type(value) is _Decimal:
        if not value.is_finite():raise OverflowTransportError()
        return str(value)
    if type(value) is list:return '['+', '.join(_overflow_json_dumps(x) for x in value)+']'
    if type(value) is dict and all(type(k) is str for k in value):
        return '{'+', '.join(_json.dumps(k)+': '+_overflow_json_dumps(v) for k,v in value.items())+'}'
    raise OverflowTransportError()

_A_NAMES=('status','claim_id','tenant_id','overflow_id','payload','priority','enqueued_at','not_before','source_channel','outcome_tenant_id','outcome_overflow_id','outcome_claim_id','outcome_binding_version','outcome_kind','outcome_card_id','outcome_dek_id','outcome_report_id','outcome_received_staging_id','outcome_quarantine_id')
_R_NAMES=('status','tenant_id','overflow_id','claim_id','binding_version','kind','card_id','dek_id','report_id','received_staging_id','quarantine_id')
_FAMILIES={
 'A':(_A_NAMES,(25,2950,2950,2950,3802,25,1184,1184,25,2950,2950,2950,21,25,2950,2950,2950,2950,2950)),
 'P':(('status','claim_id','artifact_id'),(25,2950,2950)),
 'E':(('status','claim_id','card_id','artifact_id','salt'),(25,2950,2950,2950,17)),
 'R':(_R_NAMES,(25,2950,2950,2950,21,25,2950,2950,2950,2950,2950)),
 'S':(('status',),(25,)),
 'U':(('status','run_id','prose_dek_id'),(25,2950,2950))}

def _overflow_claim(value):
    if type(value) is not dict or set(value)!= {'claim_id'} or type(value['claim_id']) is not str:
        raise OverflowBindingError()
    try: parsed=_UUID(value['claim_id'])
    except ValueError:raise OverflowBindingError() from None
    if str(parsed)!=value['claim_id']:raise OverflowBindingError()
    return value['claim_id']

def _overflow_intrans(conn):
    if conn.closed or conn.info.transaction_status!=_TransactionStatus.INTRANS:
        raise OverflowBindingError('OV_STATE_INVALID')

def _overflow_outcome(values):
    if len(values)!=10 or any(type(values[i]) is not _UUID for i in (0,1,2)) or type(values[3]) is not int or values[3]!=2:
        raise OverflowTransportError()
    if values[4]=='REPORT':
        if any(type(values[i]) is not _UUID for i in (5,6,7,8)) or values[9] is not None:raise OverflowTransportError()
    elif values[4]=='DEAD_LETTER':
        if any(x is not None for x in values[5:9]) or type(values[9]) is not _UUID:raise OverflowTransportError()
    else:raise OverflowTransportError()
    return tuple(str(x) if type(x) is _UUID else x for x in values)

def _overflow_sql_result(cur, *, family):
    try:names,oids=_FAMILIES[family]
    except KeyError:raise OverflowTransportError() from None
    if tuple(x.name for x in cur.description or ())!=names or tuple(x.type_code for x in cur.description or ())!=oids:
        raise OverflowTransportError()
    r=cur.fetchone()
    if r is None or len(r)!=len(names) or cur.fetchone() is not None or type(r[0]) is not str:raise OverflowTransportError()
    tag=r[0]
    if family=='A':
        if tag=='CLAIMED':
            if any(type(r[i]) is not _UUID for i in (1,2,3)) or r[4] is None or type(r[5]) is not str or r[5] not in ('tripwire_lexicon','lep_low_confidence','normal') or type(r[6]) is not _datetime or r[6].utcoffset() is None or (r[7] is not None and (type(r[7]) is not _datetime or r[7].utcoffset() is None)) or (r[8] is not None and type(r[8]) is not str) or any(x is not None for x in r[9:]):raise OverflowTransportError()
            payload=None if r[4] is _OV_JSON_NULL else r[4]
            _overflow_json_dumps(payload) # validate exact JSON transport, not input policy
            return {'status':tag,'claim':(str(r[1]),str(r[2]),str(r[3]),payload,r[5],r[6],r[7],r[8]),'outcome':None}
        if tag=='ALREADY_FINISHED':
            if any(x is not None for x in r[1:9]):raise OverflowTransportError()
            return {'status':tag,'claim':None,'outcome':_overflow_outcome(r[9:])}
        if tag not in ('NO_ELIGIBLE','BUSY','INPUT_CHANGED','NOT_FOUND','LEGACY_UNVERIFIED','UNOBSERVABLE') or any(x is not None for x in r[1:]):raise OverflowTransportError()
        return {'status':tag,'claim':None,'outcome':None}
    if family=='R':
        if tag in ('COMPLETED_REPORT','COMPLETED_DEAD_LETTER'):
            out=_overflow_outcome(r[1:])
            if (tag=='COMPLETED_REPORT') != (out[4]=='REPORT'):raise OverflowTransportError()
            return {'status':tag,'outcome':out}
        if tag not in ('ACTIVE','NOT_FOUND','LEGACY_UNVERIFIED','UNOBSERVABLE') or any(x is not None for x in r[1:]):raise OverflowTransportError()
        return {'status':tag,'outcome':None}
    if family=='S':
        if tag!='SHREDDED':raise OverflowTransportError()
        return None
    if family=='U':
        if type(r[1]) is not _UUID or tag not in ('STORED','WITHHELD') or (tag=='STORED' and type(r[2]) is not _UUID) or (tag=='WITHHELD' and r[2] is not None):raise OverflowTransportError()
        return str(r[1]),str(r[2]) if r[2] is not None else None
    if any(type(x) is not _UUID for x in r[1:4] if family=='E') or (family=='P' and any(type(x) is not _UUID for x in r[1:])):raise OverflowTransportError()
    if family=='E':
        if tag!='ENVELOPE_READY' or type(r[4]) is not bytes or len(r[4])!=32:raise OverflowTransportError()
        return dict(zip(names,(tag,str(r[1]),str(r[2]),str(r[3]),r[4])))
    if tag not in ('CARD_READY','REPORT_READY','RECEIVED_READY','FINISHED_REPORT','FINISHED_DEAD_LETTER'):raise OverflowTransportError()
    return dict(zip(names,(tag,str(r[1]),str(r[2]))))

def _overflow_execute(conn, sql, params, *, family, expected_claim=None, expected_status=None, expected_tenant=None, expected_overflow=None):
    _overflow_intrans(conn)
    failure=None
    result=None
    try:
        with conn.cursor(row_factory=_rows.tuple_row) as cur:
            _set_json_loads(_overflow_json_loads,cur)
            cur.execute(sql,params)
            result=_overflow_sql_result(cur,family=family)
    except _psycopg.Error as error:
        state=error.sqlstate
        primary=error.diag.message_primary
        failure=(primary if state=='23514' and primary in ('OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID') else None,state,isinstance(error,(_psycopg.OperationalError,_psycopg.InternalError,_psycopg.InterfaceError)))
    except (OverflowBindingError,OverflowTransportError):
        failure=('OV_TRANSPORT_INVALID',None,False)
    except Exception as error:
        failure=(None,None,isinstance(error,(OSError,MemoryError)))
    if failure is not None:
        primary,state,world=failure
        if primary=='OV_TRANSPORT_INVALID':raise OverflowTransportError()
        if primary is not None:raise OverflowBindingError('OV_BINDING_REFUSED' if primary=='OV_CANONICAL_INVALID' else primary,state)
        raise OverflowDatabaseError(state,world)
    if family in ('P','E'):
        if result['claim_id']!=expected_claim or result['status']!=expected_status:raise OverflowTransportError()
    if family=='A':
        if result['claim'] is not None and (result['claim'][1]!=expected_tenant or (expected_overflow is not None and result['claim'][2]!=expected_overflow)):raise OverflowTransportError()
        if result['outcome'] is not None and (result['outcome'][0]!=expected_tenant or result['outcome'][1]!=expected_overflow):raise OverflowTransportError()
    if family=='R' and result['outcome'] is not None and (result['outcome'][0]!=expected_tenant or result['outcome'][1]!=expected_overflow):raise OverflowTransportError()
    return result

def overflow_create_envelope(conn, *, overflow_claim):
    claim=_overflow_claim(overflow_claim)
    return _overflow_execute(conn,'SELECT * FROM spine.overflow_create_envelope(%s::uuid)',(claim,),family='E',expected_claim=claim,expected_status='ENVELOPE_READY')

def shred_bound_slice(conn, *, tenant_id, dek_id):
    return _overflow_execute(conn,'SELECT * FROM spine.shred_bound_slice(%s::uuid,%s::uuid)',(tenant_id,dek_id),family='S')


from contextlib import contextmanager as _contextmanager

class OverflowCommitUnknown(OverflowDatabaseError):
    def __init__(self,sqlstate=None):
        super().__init__(sqlstate)
        self.code='OV_UNKNOWN_COMMIT'
        self.args=(self.code,)

@_contextmanager
def owner_transaction(conn):
    """Use the real psycopg owner/savepoint; project both body and exit errors.

    A transport/driver error must escape this context so partial writes cannot
    commit. A connection-class failure at top-level exit has unknown durability.
    The caller keeps known operation IDs and never replays this context.
    """
    owns=conn.autocommit and conn.info.transaction_status==_TransactionStatus.IDLE
    phase='BODY'
    failure=None
    try:
        with conn.transaction():
            yield
            phase='COMMIT' if owns else 'SAVEPOINT_RELEASE'
    except _psycopg.Error as error:
        state=error.sqlstate
        primary=error.diag.message_primary
        closed=primary if state=='23514' and primary in ('OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','RET_CLOCK_MISMATCH') else None
        uncertain_owner=False
        if phase=='COMMIT':
            try:uncertain_owner=bool(conn.closed) or conn.info.transaction_status==_TransactionStatus.UNKNOWN
            except Exception:uncertain_owner=True
        # A non-08 SQLSTATE is no proof of server rollback after losing the
        # owner/acknowledgement. Preserve the exact attempt for fresh lookup.
        unknown=phase=='COMMIT' and (uncertain_owner or state is None or state.startswith('08'))
        failure=(closed,state,unknown,isinstance(error,(_psycopg.OperationalError,_psycopg.InternalError,_psycopg.InterfaceError)))
    if failure is not None:
        primary,state,unknown,world=failure
        if unknown:raise OverflowCommitUnknown(state)
        if primary is not None:raise OverflowBindingError('OV_BINDING_REFUSED' if primary=='OV_CANONICAL_INVALID' else primary,state)
        raise OverflowDatabaseError(state,world)
