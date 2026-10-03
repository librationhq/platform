"""Independent supplemental predicates for the accepted composed plan.
SOURCE ONLY / UNRUN. These predicates consume actual separately qualified native
observations. They do not construct application/duty/history/commit facts.
Unbound physical observers are listed in CASE-MAP; no callback success is accepted.
"""
from __future__ import annotations
from datetime import datetime
import hashlib
from uuid import UUID

class ContractViolation(AssertionError):pass

def require(value,label):
    if not value:raise ContractViolation(label)

def exact(obj,keys,label):
    require(type(obj) is dict and set(obj)==set(keys),label)

def positive(value,label):require(type(value) is int and value>0,label)
def identity(value,label):
    require(type(value) is str,label)
    try:parsed=UUID(value)
    except (ValueError,AttributeError):raise ContractViolation(label) from None
    require(str(parsed)==value,label)
def aware(value,label):require(type(value) is datetime and value.utcoffset() is not None,label)

CONTROL_KEYS=('version','status','tenant_id','report_id','act_id','attempt_id','declared_operation','resolved_operation','source_version','revision','resolution_id','staging_id')
OPERATIONS=('SCOPE','PAUSE','RESUME','HOLD_PLACE','HOLD_LIFT','SOURCE_CORRECTION','POLICY_CORRECTION')

def control_receipt(row,*,expected):
    exact(row,CONTROL_KEYS,'CONTROL_CLOSED')
    require(type(row['version']) is int and row['version']==1,'CONTROL_VERSION')
    require(row['status']=='APPLIED','CONTROL_APPLIED')
    for key in ('tenant_id','report_id','act_id','attempt_id','resolution_id','staging_id'):identity(row[key],'CONTROL_'+key)
    for key in ('source_version','revision'):positive(row[key],'CONTROL_'+key)
    require(row['declared_operation'] in OPERATIONS and row['resolved_operation'] in OPERATIONS,'CONTROL_OPERATION')
    # expected is independently joined retained act+resolution, not current head.
    require(row==expected,'CONTROL_EXACT_NATIVE_EXPECTATION')
    require(row['resolved_operation']==row['declared_operation'] or (row['declared_operation']=='SCOPE' and row['resolved_operation']=='SOURCE_CORRECTION'),'CONTROL_PAIR')

def control_unknown(row,*,tenant,report,attempt,operation):
    exact(row,CONTROL_KEYS,'UNKNOWN_CLOSED')
    require(type(row['version']) is int and row['version']==1 and row['status']=='UNKNOWN','UNKNOWN_STATUS')
    require((row['tenant_id'],row['report_id'],row['attempt_id'],row['declared_operation'])==(tenant,report,attempt,operation),'UNKNOWN_REQUEST')
    require(all(row[k] is None for k in ('act_id','resolved_operation','source_version','revision','resolution_id','staging_id')),'UNKNOWN_NO_POSITIVE')

DUE_KEYS=('due_id','tenant_id','report_id','receipt_id','clock_id','policy_id','first_received_at','original_due_at','recognized_at','recognized_source_version','recognized_revision','recognized_resolution_id','responsible_organ','purpose','sequence','observed_at','source_version','revision','resolution_id','state','keep_ids','act_id','attempt_id','owner_login','failed_attempt_id','neutral_code')
DUE_ORIGIN=('due_id','tenant_id','report_id','receipt_id','clock_id','policy_id','first_received_at','original_due_at','recognized_at','recognized_source_version','recognized_revision','recognized_resolution_id','responsible_organ','purpose')

def duty(row,*,foundation,state,keep_ids):
    exact(row,('version','status','duty'),'DUE_ENVELOPE')
    require(type(row['version']) is int and row['version']==1 and row['status']=='PRESENT','DUE_PRESENT')
    d=row['duty'];exact(d,DUE_KEYS,'DUE_CLOSED')
    for key in ('due_id','tenant_id','report_id','receipt_id','clock_id','policy_id','recognized_resolution_id','resolution_id'):identity(d[key],'DUE_'+key)
    for key in ('recognized_source_version','recognized_revision','sequence','source_version','revision'):positive(d[key],'DUE_'+key)
    for key in ('first_received_at','original_due_at','recognized_at','observed_at'):aware(d[key],'DUE_'+key)
    require(d['responsible_organ']=='report_retention' and d['purpose']=='ERASURE','DUE_DUTY')
    require(d['state']==state,'DUE_STATE')
    require(d['keep_ids']==keep_ids and list(keep_ids)==sorted(set(keep_ids)),'DUE_KEEPS')
    for key,value in foundation.items():require(d[key]==value,'DUE_ORIGINAL_'+key)
    if state in ('DUE','DEFERRED_KEEP','DEFERRED_UNOBSERVABLE'):
        require(all(d[k] is None for k in ('act_id','attempt_id','owner_login')),'DUE_NOT_PREPARED')
    return d

def same_duty(before,after):
    for key in DUE_ORIGIN:require(before[key]==after[key],'DUE_NO_REAGE_'+key)
    require(after['sequence']>=before['sequence'],'DUE_HISTORY_ORDER')

def whole_preserved(before,after):
    # Complete independent raw rows/sets, not a count or two selected homes.
    require(before==after,'WHOLE_RETAINED_EQUALITY')

def earlier_members_preserved(before,after):
    for family,rows in before.items():
        require(family in after,'MEMBER_FAMILY')
        for key,value in rows.items():require(key in after[family] and after[family][key]==value,'OLD_MEMBER_FULL_ROW')

ROOT_KEYS=('report_id','card_id','source_version','revision','resolution_id','receipt_id','first_received_at','source_dek_id','policy_id','policy_version','clock_id','projection_at','projected_deadline','deadline_at_capture','clock_state','erasure_state','scope_state','source_commitment')
SNAPSHOT_KEYS=('version','tenant_id','card_id','step','input_refs','source_refs','prompt_hash','captured_at','parents','roots')

def capture(snapshot,*,expected,actual_prompt_hash):
    exact(snapshot,SNAPSHOT_KEYS,'CAPTURE_CLOSED')
    require(type(snapshot['version']) is int and snapshot['version']==1,'CAPTURE_VERSION')
    require(snapshot['prompt_hash']==actual_prompt_hash,'CAPTURE_BOTH_TURN_HASH')
    aware(snapshot['captured_at'],'CAPTURE_TIME')
    for key in ('tenant_id','card_id'):identity(snapshot[key],'CAPTURE_'+key)
    require(type(snapshot['roots']) is list and bool(snapshot['roots']),'CAPTURE_ROOTS')
    for root in snapshot['roots']:
        exact(root,ROOT_KEYS,'ROOT_CLOSED')
        for key in ('source_version','revision'):positive(root[key],'ROOT_'+key)
        require(root['scope_state'] in ('PENDING_INITIAL','QUALIFIED'),'ROOT_SCOPE')
    require(snapshot==expected,'CAPTURE_ORIGINAL_ORDERED_NATIVE_FACTS')
    # Actual pre-call RR exit / wire preservation is a separate physical receipt,
    # not inferred from a valid object or created by this predicate.

APPLICATION_KEYS=('version','tenant_id','run_id','card_id','disposition','reason','checked_at','input_hash','root_versions','parent_run_ids')

def expected_prompt_hash(*,system=None,user=None,bare=None):
    if bare is not None:
        require(system is None and user is None and type(bare) is str,'HASH_BARE_INPUT')
        return hashlib.sha256(bare.encode('utf-8')).hexdigest()
    require(type(system) is str and type(user) is str,'HASH_PAIR_INPUT')
    a,b=system.encode('utf-8'),user.encode('utf-8')
    material=b'libration/prompt/system+user/v1\n'+str(len(a)).encode()+b':'+a+str(len(b)).encode()+b':'+b
    return hashlib.sha256(material).hexdigest()

def history_disposition(application,*,disposition,reason,attempted_run,native_members_before,native_members_after,current_consumptions):
    exact(application,APPLICATION_KEYS,'APPLICATION_CLOSED')
    require(type(application['version']) is int and application['version']==1,'APPLICATION_VERSION')
    for key in ('tenant_id','run_id','card_id'):identity(application[key],'APPLICATION_'+key)
    aware(application['checked_at'],'APPLICATION_TIME')
    require(application['run_id']==attempted_run,'HISTORY_RUN')
    require(application['disposition']==disposition and application['reason']==reason,'HISTORY_REASON')
    require(disposition in ('CONFLICT','INPUT_REFUSED','UNQUALIFIED'),'HISTORY_UNAPPLIED')
    require(native_members_after==native_members_before,'HISTORY_NO_NEW_PROSE_KEY_COMMITMENT')
    require(not current_consumptions,'HISTORY_NO_CURRENT_USE')
    if disposition=='UNQUALIFIED':
        require(reason=='NO_CAPTURE' and application['input_hash'] is None and application['root_versions']==[] and application['parent_run_ids']==[],'HISTORY_NO_CAPTURE')

def historical_commit(*,run_id,retained_run_ids,owner_ack,error):
    require(owner_ack=='COMMIT_ACK','HISTORY_REAL_OWNER_EXIT')
    require(run_id in retained_run_ids,'HISTORY_RETAINED')
    require(getattr(error,'run_id',None)==run_id,'HISTORY_EXCEPTION_AFTER_COMMIT')
    require(error.__cause__ is None and error.__context__ is None and getattr(error,'diag',None) is None,'HISTORY_NO_NATIVE_CHAIN')

def rolled_back_applicable(*,attempted_run,rows_before,rows_after,owner_outcome,advertised_retained_run):
    require(owner_outcome=='KNOWN_ROLLBACK','APPLICABLE_REAL_ROLLBACK')
    whole_preserved(rows_before,rows_after)
    require(advertised_retained_run is None,'APPLICABLE_NO_FALSE_RETAINED_ID')
    require(all(attempted_run not in rows for rows in rows_after.values()),'APPLICABLE_NO_NEW_ROW')

COMPLETION_KEYS=('version','status','tenant_id','card_id','pass_id','completion_id','staging_id','literal','route','gated','landed','runs')
STEPS=('u1','u2','u3','u4','u5','u6','u7','u8')

def completion(row,*,native_associations,native_stage,producer_ids):
    exact(row,COMPLETION_KEYS,'COMPLETION_CLOSED')
    require(type(row['version']) is int and row['version']==1 and row['status']=='BOUND','COMPLETION_BOUND')
    for key in ('tenant_id','card_id','pass_id','completion_id','staging_id'):identity(row[key],'COMPLETION_'+key)
    require(type(row['gated']) is bool and type(row['landed']) is bool,'COMPLETION_BOOLS')
    require(row['route'] in ('continue','triage_review'),'COMPLETION_ROUTE')
    require(type(row['runs']) is list,'COMPLETION_RUN_ARRAY')
    for r in row['runs']:exact(r,('step','run_id'),'COMPLETION_RUN_CLOSED');identity(r['run_id'],'COMPLETION_RUN_ID')
    require(tuple(r['step'] for r in row['runs'])==(('u1',) if row['gated'] else STEPS),'COMPLETION_STEP_ORDER')
    require(len({r['run_id'] for r in row['runs']})==len(row['runs']),'COMPLETION_UNIQUE_IDS')
    require(row['runs']==native_associations==producer_ids,'COMPLETION_FULL_PASS_MEMBERSHIP')
    require((row['staging_id'],row['literal'])==(native_stage['staging_id'],native_stage['literal']),'COMPLETION_NATIVE_STAGE')
    require(native_stage['pass_id']==row['pass_id'] and native_stage['completion_id']==row['completion_id'],'COMPLETION_STAGE_ASSOCIATION')

PHASES=('ADVANCE_ROUTE','RECOVERY_ADVANCE','DRAFT')

def consumption_once(*,before,after,completion_id,phase,actual_output_ids):
    require(phase in PHASES,'CONSUMPTION_PHASE')
    new={k:v for k,v in after.items() if k not in before}
    require(len(new)==1,'CONSUMPTION_EXACT_ONE')
    value=next(iter(new.values()))
    require(value['completion_id']==completion_id and value['phase']==phase,'CONSUMPTION_EXACT_ORIGIN')
    require(value['output_ids']==actual_output_ids,'CONSUMPTION_ACTUAL_PRODUCER_OUTPUT')
    if phase in ('ADVANCE_ROUTE','RECOVERY_ADVANCE'):
        require(not any(v['completion_id']==completion_id and v['phase'] in ('ADVANCE_ROUTE','RECOVERY_ADVANCE') for v in before.values()),'CONSUMPTION_EXCLUSIVE_ADVANCE')

def recovered_without_replay(*,before,after,operation_calls,known_result,expected_result):
    require(operation_calls==(),'RECOVERY_NO_REPLAY')
    whole_preserved(before,after)
    require(known_result==expected_result,'RECOVERY_EXACT_RETAINED_RESULT')

def unknown_without_replay(*,status,positive_result,operation_calls):
    require(status=='UNKNOWN' and positive_result is None,'RECOVERY_MISSING_UNKNOWN')
    require(operation_calls==(),'RECOVERY_UNKNOWN_NO_REPLAY')
