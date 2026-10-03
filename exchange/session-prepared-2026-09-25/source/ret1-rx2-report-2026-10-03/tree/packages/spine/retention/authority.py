"""Typed, non-committing entry points to the installed private report producer.

No result is evidence of outer COMMIT. No exception retains native driver data.
The database authenticates SESSION_USER and actual retained acts; tenant UUIDs
are selectors, never authority. Missing installed facts remain UNOBSERVABLE.
"""
from __future__ import annotations
from datetime import datetime
from uuid import UUID
import psycopg
from psycopg import rows
from psycopg.pq import TransactionStatus

class RetentionDatabaseError(RuntimeError):
    def __init__(self, code, sqlstate=None):
        self.code, self.sqlstate = code, sqlstate
        super().__init__(code)

class RetentionRefused(RetentionDatabaseError):
    pass

class RetentionTransportError(RetentionDatabaseError):
    def __init__(self):
        super().__init__('RET_TRANSPORT_INVALID')

_CLOSED = frozenset(('RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID',
                     'RET_CLOCK_MISMATCH','OV_BINDING_REFUSED','OV_STATE_INVALID',
                     'OV_TENANT_REFUSED','OV_CANONICAL_INVALID'))

def _id(value):
    if type(value) is not str:
        raise RetentionRefused('RET_STATE_INVALID','23514')
    try: parsed=UUID(value)
    except (ValueError,AttributeError):
        raise RetentionRefused('RET_STATE_INVALID','23514') from None
    if str(parsed)!=value:
        raise RetentionRefused('RET_STATE_INVALID','23514')
    return value

def _transaction(conn):
    if conn.closed or conn.info.transaction_status != TransactionStatus.INTRANS:
        raise RetentionRefused('RET_STATE_INVALID','23514')

def _query(conn, sql, params, names, oids):
    _transaction(conn)
    failure=None
    result=None
    try:
        with conn.cursor(row_factory=rows.tuple_row) as cur:
            cur.execute(sql,params)
            if tuple(c.name for c in cur.description or ())!=names or tuple(c.type_code for c in cur.description or ())!=oids:
                raise RetentionTransportError()
            result=cur.fetchone()
            if result is None or len(result)!=len(names) or cur.fetchone() is not None:
                raise RetentionTransportError()
    except psycopg.Error as error:
        state=error.sqlstate
        primary=error.diag.message_primary
        failure=(primary if state=='23514' and primary in _CLOSED else 'RET_DATABASE_FAILURE',state)
    # Outside the native handler: no driver object, cause, context or row survives.
    if failure is not None:
        code,state=failure
        if state=='23514' and code in _CLOSED: raise RetentionRefused(code,state)
        raise RetentionDatabaseError(code,state)
    return result

def capture_receipt(conn, *, tenant_id):
    tenant_id=_id(tenant_id)
    row=_query(conn,'SELECT * FROM spine.capture_report_receipt(%s::uuid)',(tenant_id,),
               ('receipt_id','first_received_at'),(2950,1184))
    if type(row[0]) is not UUID or type(row[1]) is not datetime or row[1].utcoffset() is None:
        raise RetentionTransportError()
    return {'receipt_id':str(row[0]),'first_received_at':row[1]}

def _registration(conn, sql, params):
    row=_query(conn,sql,params,('status','receipt_id','report_id','source_version','resolution_id'),(25,2950,2950,20,2950))
    if row[0] not in ('REGISTERED','UNOBSERVABLE') or any(type(x) is not UUID for x in (row[1],row[2],row[4])) or type(row[3]) is not int or row[3]<1:
        raise RetentionTransportError()
    expected_report=params[2] if 'register_completed_overflow_source' in sql else params[1]
    if str(row[1])!=params[-1] or str(row[2])!=expected_report:
        raise RetentionTransportError()
    return dict(zip(('status','receipt_id','report_id','source_version','resolution_id'),(row[0],str(row[1]),str(row[2]),row[3],str(row[4]))))

def register_report_source(conn, *, tenant_id, report_id, received_staging_id, receipt_id):
    params=tuple(_id(x) for x in (tenant_id,report_id,received_staging_id,receipt_id))
    return _registration(conn,'SELECT * FROM spine.register_report_source(%s::uuid,%s::uuid,%s::uuid,%s::uuid)',params)

def _claim(value):
    if type(value) is not dict or set(value)!= {'claim_id'}:
        raise RetentionRefused('OV_BINDING_REFUSED','23514')
    return _id(value['claim_id'])

def register_completed_overflow_source(conn, *, tenant_id, overflow_claim, report_id, receipt_id):
    params=(_id(tenant_id),_claim(overflow_claim),_id(report_id),_id(receipt_id))
    return _registration(conn,'SELECT * FROM spine.register_completed_overflow_source(%s::uuid,%s::uuid,%s::uuid,%s::uuid)',params)

_RESULT_NAMES=('status','attempt_id','resolution_id','source_version','revision','staging_id')
_RESULT_OIDS=(25,2950,2950,20,20,2950)

def _result(conn,sql,params):
    r=_query(conn,sql,params,_RESULT_NAMES,_RESULT_OIDS)
    if type(r[3]) is not int or type(r[4]) is not int:
        raise RetentionTransportError()
    if r[0] in ('APPLIED','UNCHANGED','PREPARED'):
        if any(type(r[i]) is not UUID for i in (1,2,5)) or r[3]<1 or r[4]<1:raise RetentionTransportError()
    elif r[0] in ('CONFLICT','UNOBSERVABLE','REFUSED'):
        if any(r[i] is not None for i in (1,2,5)) or r[3]<0 or r[4]<0:raise RetentionTransportError()
    else:raise RetentionTransportError()
    return dict(zip(_RESULT_NAMES,(r[0],None if r[1] is None else str(r[1]),None if r[2] is None else str(r[2]),r[3],r[4],None if r[5] is None else str(r[5]))))

def correct_report_source(conn, *, tenant_id, report_id, expected_source_version, verified_scope_act_id):
    if type(expected_source_version) is not int or expected_source_version<1: raise RetentionRefused('RET_STATE_INVALID','23514')
    return _result(conn,'SELECT * FROM spine.correct_report_source(%s::uuid,%s::uuid,%s::bigint,%s::uuid)',(_id(tenant_id),_id(report_id),expected_source_version,_id(verified_scope_act_id)))

def pause_source(conn, *, tenant_id, report_id, expected_revision, act_id, cause):
    if type(expected_revision) is not int or expected_revision<1 or cause not in ('hold','discovery','restore','exit'): raise RetentionRefused('RET_STATE_INVALID','23514')
    return _result(conn,'SELECT * FROM spine.control_report_source(%s::uuid,%s::uuid,%s::bigint,%s::uuid,%s::text,NULL::uuid)',(_id(tenant_id),_id(report_id),expected_revision,_id(act_id),cause))

def resume_source(conn, *, tenant_id, report_id, expected_revision, act_id, pause_id):
    if type(expected_revision) is not int or expected_revision<1:raise RetentionRefused('RET_STATE_INVALID','23514')
    return _result(conn,'SELECT * FROM spine.control_report_source(%s::uuid,%s::uuid,%s::bigint,%s::uuid,\'RESUME\'::text,%s::uuid)',(_id(tenant_id),_id(report_id),expected_revision,_id(act_id),_id(pause_id)))

def place_source_hold(conn, *, tenant_id, report_id, expected_revision, scope_act_id, two_person_act_id):
    if type(expected_revision) is not int or expected_revision<1:raise RetentionRefused('RET_STATE_INVALID','23514')
    return _result(conn,'SELECT * FROM spine.hold_report_source(%s::uuid,%s::uuid,%s::bigint,%s::uuid,%s::uuid,NULL::uuid)',(_id(tenant_id),_id(report_id),expected_revision,_id(scope_act_id),_id(two_person_act_id)))

def lift_source_hold(conn, *, tenant_id, report_id, expected_revision, hold_id, two_person_act_id):
    if type(expected_revision) is not int or expected_revision<1:raise RetentionRefused('RET_STATE_INVALID','23514')
    return _result(conn,'SELECT * FROM spine.hold_report_source(%s::uuid,%s::uuid,%s::bigint,NULL::uuid,%s::uuid,%s::uuid)',(_id(tenant_id),_id(report_id),expected_revision,_id(two_person_act_id),_id(hold_id)))
