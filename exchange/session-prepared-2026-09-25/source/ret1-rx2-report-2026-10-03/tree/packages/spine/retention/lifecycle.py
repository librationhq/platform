"""Report-family performer. Statements prepare; the real owner commits."""
from uuid import UUID
from psycopg.pq import TransactionStatus
from .authority import _id,_result,_query,RetentionRefused,RetentionTransportError

def erase_report_slice(conn, *, tenant_id, report_id, expected_source_version, expected_revision, erasure_act_id):
    if type(expected_source_version) is not int or expected_source_version<1 or type(expected_revision) is not int or expected_revision<1:
        raise RetentionRefused('RET_STATE_INVALID','23514')
    return _result(conn,'SELECT * FROM spine.erase_report_slice(%s::uuid,%s::uuid,%s::bigint,%s::bigint,%s::uuid)',(_id(tenant_id),_id(report_id),expected_source_version,expected_revision,_id(erasure_act_id)))

def retained_attempt(open_connection, *, tenant_id, attempt_id, closed_attempt=None):
    import psycopg
    from packages.spine.store.envelope import owner_transaction,OverflowDatabaseError,OverflowBindingError
    from .authority import RetentionDatabaseError
    tenant_id=_id(tenant_id);attempt_id=_id(attempt_id)
    conn=None;result=None;failure=None;cleanup_failed=False
    try:
        if closed_attempt is not None and not closed_attempt.closed:
            raise RetentionRefused('RET_STATE_INVALID','23514')
        conn=open_connection()
        if conn is closed_attempt or conn.closed or not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE:
            raise RetentionRefused('RET_STATE_INVALID','23514')
        with owner_transaction(conn):
            with conn.cursor() as cur:
                cur.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            r=_query(conn,'SELECT * FROM spine.report_retained_attempt(%s::uuid,%s::uuid)',(tenant_id,attempt_id),('status','attempt_id','resolution_id','source_version','revision','staging_id'),(25,2950,2950,20,20,2950))
            if r[0]=='UNKNOWN_COMMIT':
                if any(x is not None for x in r[1:]):raise RetentionTransportError()
                result={'status':'UNKNOWN_COMMIT','attempt_id':attempt_id,'result':None}
            else:
                if r[0]!='PREPARED' or any(type(r[i]) is not UUID for i in (1,2,5)) or str(r[1])!=attempt_id or type(r[3]) is not int or r[3]<1 or type(r[4]) is not int or r[4]<1:
                    raise RetentionTransportError()
                result={'status':'KNOWN_COMMIT','attempt_id':attempt_id,'result':dict(zip(('status','attempt_id','resolution_id','source_version','revision','staging_id'),(r[0],str(r[1]),str(r[2]),r[3],r[4],str(r[5]))))}
        # The fresh owned read has actually committed before KNOWN_COMMIT.
    except RetentionDatabaseError as error:
        failure=(error.code,error.sqlstate)
    except (OverflowDatabaseError,OverflowBindingError) as error:
        failure=('RET_DATABASE_FAILURE',error.sqlstate)
    except psycopg.Error as error:
        failure=('RET_DATABASE_FAILURE',error.sqlstate)
    except Exception:
        failure=('RET_RECOVERY_FAILED',None)
    finally:
        if conn is not None:
            try:conn.close()
            except Exception:
                cleanup_failed=True
                if failure is None:failure=('RET_CLEANUP_FAILED',None)
    # Only closed, value-free diagnostics cross this boundary. Raising here
    # also avoids retaining the native factory/transaction/cleanup exception.
    if failure is not None:
        projected=RetentionDatabaseError(*failure)
        projected.cleanup_failed=cleanup_failed
        raise projected
    return result

def _work(conn,tenant_id):
    import psycopg
    from psycopg import rows
    from .authority import RetentionDatabaseError
    failure=None
    work=[]
    try:
        with conn.cursor(row_factory=rows.tuple_row) as cur:
            cur.execute('SELECT * FROM spine.report_retention_work(%s::uuid)',(_id(tenant_id),))
            if tuple(c.name for c in cur.description or ())!=('report_id','source_version','revision') or tuple(c.type_code for c in cur.description or ())!=(2950,20,20):raise RetentionTransportError()
            for row in cur.fetchall():
                if len(row)!=3 or type(row[0]) is not UUID or type(row[1]) is not int or row[1]<1 or type(row[2]) is not int or row[2]<1:raise RetentionTransportError()
                work.append((str(row[0]),row[1],row[2]))
    except psycopg.Error as error:failure=(error.sqlstate,)
    if failure is not None:raise RetentionDatabaseError('RET_DATABASE_FAILURE',failure[0])
    if [x[0] for x in work]!=sorted(set(x[0] for x in work)):raise RetentionTransportError()
    return work

def _prepare(conn,tenant_id,report_id,version,revision):
    r=_query(conn,'SELECT * FROM spine.prepare_due_report_act(%s::uuid,%s::uuid,%s::bigint,%s::bigint)',(tenant_id,report_id,version,revision),('status','erasure_act_id','attempt_id'),(25,2950,2950))
    if r[0]=='READY':
        if any(type(x) is not UUID for x in r[1:]):raise RetentionTransportError()
        return r[0],str(r[1]),str(r[2])
    if r[0] not in ('WAITING','UNOBSERVABLE','CONFLICT') or any(x is not None for x in r[1:]):raise RetentionTransportError()
    return r[0],None,None

def sweep_report_retention(conn, *, tenant_id, open_connection=None):
    from packages.spine.store.envelope import owner_transaction,OverflowCommitUnknown
    from .authority import RetentionDatabaseError
    if not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE:
        raise RetentionRefused('RET_STATE_INVALID','23514')
    # Complete actual work list first. Missing source authority remains an
    # explicit per-source disposition. Each item then owns a new transaction.
    with owner_transaction(conn):work=_work(conn,tenant_id)
    out={'erased':0,'waiting':0,'unobservable':0,'conflicts':0,'errors':[],'attempts':[]}
    for report_id,version,revision in work:
        attempt=None;prepared=None;status=None
        try:
            with owner_transaction(conn):
                status,act,attempt=_prepare(conn,tenant_id,report_id,version,revision)
                if status=='READY':
                    prepared=erase_report_slice(conn,tenant_id=tenant_id,report_id=report_id,expected_source_version=version,expected_revision=revision,erasure_act_id=act)
                    if prepared['attempt_id']!=attempt:raise RetentionTransportError()
            # Reached only after this real owner COMMIT returned normally.
            if prepared is not None and prepared['status'] in ('PREPARED','APPLIED'):
                out['erased']+=1
                out['attempts'].append({'report_id':report_id,'attempt_id':attempt,'outcome':'KNOWN_COMMIT','result':prepared})
            elif prepared is not None:
                key={'UNCHANGED':'waiting','CONFLICT':'conflicts','UNOBSERVABLE':'unobservable','REFUSED':'unobservable'}[prepared['status']]
                out[key]+=1
            else:out[{'WAITING':'waiting','UNOBSERVABLE':'unobservable','CONFLICT':'conflicts'}[status]]+=1
        except OverflowCommitUnknown as error:
            state=error.sqlstate
            # Never run this erasure again to discover whether it committed.
            try:conn.close()
            except Exception:
                out['errors'].append({'report_id':report_id,'code':'RET_CLEANUP_FAILED','sqlstate':None})
            recovery={'status':'UNKNOWN_COMMIT','attempt_id':attempt,'result':None}
            if open_connection is not None and attempt is not None:
                try:recovery=retained_attempt(open_connection,tenant_id=tenant_id,attempt_id=attempt,closed_attempt=conn)
                except Exception as lookup_error:
                    out['errors'].append({'report_id':report_id,'code':'RET_RECOVERY_FAILED','sqlstate':getattr(lookup_error,'sqlstate',None)})
            out['attempts'].append({'report_id':report_id,'attempt_id':attempt,'outcome':'UNKNOWN_COMMIT','recovery':recovery})
            out['errors'].append({'report_id':report_id,'code':'RET_UNKNOWN_COMMIT','sqlstate':state})
            break # uncertain/dead owner cannot execute another source
        except Exception as error:
            # Bodies/diagnostics are never interpolated into the beat output.
            code=getattr(error,'code','RET_OPERATION_FAILED')
            if code not in ('RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','RET_CLOCK_MISMATCH','RET_TRANSPORT_INVALID','RET_DATABASE_FAILURE','OV_BINDING_REFUSED','OV_TENANT_REFUSED','OV_STATE_INVALID','OV_TRANSPORT_INVALID','OV_DATABASE_FAILURE'):code='RET_OPERATION_FAILED'
            out['errors'].append({'report_id':report_id,'code':code,'sqlstate':getattr(error,'sqlstate',None)})
            if conn.closed or conn.info.transaction_status!=TransactionStatus.IDLE:break
    return out
