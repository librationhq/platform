"""Exact three-act Holds preconditions; existing performers own the mutations."""
from contextlib import contextmanager
from uuid import UUID
import hashlib
import hmac
import json

from packages.spine.console.notice_read import _words
from packages.spine.escalation import lock_stale_resolution
from packages.spine.notify.notice_action_review import locked_actor
from packages.spine.reasons import has_visible_character
from packages.spine.statespec.model import NOTICE_IN_FLIGHT
from packages.spine.terminal_holds import lock_hold_cards
from packages.spine.tenancy import assert_session_tenant

_DOMAIN = b'libration/holds-action-review/v1\0'
REVIEW_REFUSED = ('This review cannot be used for this action. This attempt did '
    'not record the action. Review it again before confirming.')
_IN_FLIGHT = frozenset(state.value for state in NOTICE_IN_FLIGHT)
_NOTICE = ('notice_id, card_id, audience_idx, state, approval_id, instruction, '
           'owner_ref, expiry, template_release, template_id, template_slots, '
           'harm_correction, urgency, safety_adjacent, correction_event_id, created_at')


def _json(value):
    if isinstance(value, UUID):
        return str(value)
    if hasattr(value, 'isoformat'):
        return value.isoformat()
    raise TypeError(type(value).__name__)


def _task(row):
    return dict(task_id=str(row[0]), card_id=str(row[1]) if row[1] else None,
                kind=row[2], opened_at=row[3].isoformat(),
                resolved_at=row[4].isoformat() if row[4] else None)


def _audience(cur, tenant_id, card_id, idx):
    cur.execute('SELECT status, discharge_reason, discharged_by, created_at '
        'FROM spine.audiences WHERE tenant_id=%s AND card_id=%s '
        'AND audience_idx=%s FOR UPDATE', (tenant_id, card_id, idx))
    row=cur.fetchone()
    if row is None:
        raise LookupError('audience')
    return dict(card_id=str(card_id), audience_idx=idx, status=row[0]), row


def _discharge(cur, tenant_id, card_id, idx):
    cur.execute('SELECT notice_id, state FROM spine.notices WHERE tenant_id=%s '
        'AND card_id=%s AND audience_idx=%s ORDER BY notice_id FOR UPDATE',
        (tenant_id, card_id, idx))
    notices=cur.fetchall()
    audience,row=_audience(cur,tenant_id,card_id,idx)
    cur.execute('SELECT notice_id, state FROM spine.notices WHERE tenant_id=%s '
        'AND card_id=%s AND audience_idx=%s ORDER BY notice_id',
        (tenant_id,card_id,idx))
    if cur.fetchall()!=notices:
        raise ValueError(REVIEW_REFUSED)
    if audience['status']!='unserved' or any(n[1] in _IN_FLIGHT for n in notices):
        raise ValueError(REVIEW_REFUSED)
    return dict(audience=audience,in_flight=[]), dict(audience=row,notices=notices)


def _notice(conn, cur, tenant_id, notice_id):
    cur.execute(f'SELECT {_NOTICE} FROM spine.notices WHERE tenant_id=%s '
                'AND notice_id=%s FOR UPDATE',(tenant_id,notice_id))
    row=cur.fetchone()
    if row is None:
        raise LookupError('notice')
    if row[3]!='notice_active':
        raise ValueError(REVIEW_REFUSED)
    cur.execute('SELECT delivery_id, recipient_ref, channel, state, updated_at, '
        'detail, deferred_until FROM spine.delivery_projections '
        'WHERE tenant_id=%s AND notice_id=%s ORDER BY delivery_id FOR UPDATE',
        (tenant_id,notice_id))
    deliveries=cur.fetchall()
    audience,audience_row=_audience(cur,tenant_id,row[1],row[2])
    # Approvals are immutable and the post-approval association cannot re-point.
    cur.execute('SELECT approver_ref, artifact FROM spine.approvals '
                'WHERE tenant_id=%s AND approval_id=%s',(tenant_id,row[4]))
    approval=cur.fetchone()
    words=_words(conn,tenant_id=tenant_id,row=dict(notice_id=notice_id,
        approver_ref=approval[0] if approval else None,
        artifact=approval[1] if approval else None,instruction=row[5])).model_dump()
    return dict(notice=dict(notice_id=str(row[0]),card_id=str(row[1]),
        audience_idx=row[2],state=row[3]),words=words,audience=audience,
        queued_rows_to_withdraw=sum(d[3]=='queued' for d in deliveries)), dict(
        notice=row,approval=approval,deliveries=deliveries,audience=audience_row)


def _stale(cur, tenant_id, task_id):
    named, rows, card = lock_stale_resolution(cur, tenant_id=tenant_id, task_id=task_id)
    tasks=[{k:v for k,v in _task(r).items() if k in ('task_id','kind','opened_at')}
           for r in rows if r[4] is None]
    return dict(task=_task(named),open_tasks=tasks,
                stale_pending=card[-1] if card else None), dict(tasks=rows,card=card)


@contextmanager
def locked_holds_review(conn, *, tenant_id, target_id, audience_idx, act, reason,
                        actor, reauthorize):
    """READ COMMITTED child locks, parent UPDATE fence, then fresh membership.

    FK key-share waits conflict with FOR UPDATE, not FOR NO KEY UPDATE.
    Never acquire a newly discovered child's lock while holding its parent.
    All business and directory locks precede same-cookie reauthentication.
    """
    with conn.transaction(),conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute('SHOW transaction_isolation')
        if cur.fetchone()[0]!='read committed':
            raise ValueError(REVIEW_REFUSED)
        if not has_visible_character(reason):
            raise ValueError('answering an escalation needs a recorded reason: the clock '
                "noticed silence, and 'handled' with no sentence behind it is how silence wins twice")
        try:
            if act=='audience_discharge':
                target,hidden=_discharge(cur,tenant_id,target_id,audience_idx)
                proposal=dict(reason=reason,recorded_reason=reason.strip(),audience_status='discharged')
                literals=['protect.obligation_discharged']
            elif act=='notice_resolve':
                target,hidden=_notice(conn,cur,tenant_id,target_id)
                proposal=dict(reason=reason,recorded_reason=reason.strip(),notice_state='notice_resolved',
                    audience_status='served' if target['audience']['status']=='unserved' else target['audience']['status'])
                literals=['delivery.endpoint_suppressed','notice.resolved']
            elif act=='stale_resolve':
                target,hidden=_stale(cur,tenant_id,target_id)
                proposal=dict(reason=reason,task_resolved=True,stale_pending=(
                    None if target['task']['card_id'] is None else
                    False if len(target['open_tasks'])==1 else target['stale_pending']))
                literals=[]
            else:
                raise ValueError(REVIEW_REFUSED)
        except (ValueError, LookupError):
            # Even a changed-state refusal follows authentication after waits.
            locked_actor(cur,tenant_id=tenant_id,actor=actor,
                         reauthorize=reauthorize,refusal=REVIEW_REFUSED)
            raise
        if act != 'stale_resolve':
            hidden['parent'] = lock_hold_cards(cur, tenant_id=tenant_id,
                card_ids=[target['audience']['card_id']])
        # Existing staging FKs reference the immutable literal table and tenant.
        cur.execute('SELECT literal FROM spine.event_literals WHERE literal=ANY(%s) '
                    'ORDER BY literal FOR KEY SHARE',(literals,))
        cur.fetchall()
        current,key=locked_actor(cur,tenant_id=tenant_id,actor=actor,
            reauthorize=reauthorize,refusal=REVIEW_REFUSED)
        review=dict(format='holds-action-review/v1',act=act,actor=current,
                    target=target,proposal=proposal)
        canonical=json.dumps(dict(review=review,hidden=hidden),default=_json,
            sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
        review['commitment']=hmac.new(key,_DOMAIN+canonical,hashlib.sha256).hexdigest()
        yield review


def verify_holds_review(review,commitment):
    if not hmac.compare_digest(review['commitment'],commitment):
        raise ValueError(REVIEW_REFUSED)


def verified_holds_result(cur, *, tenant_id, review, result):
    """Verify this performer's exact returned row before its transaction commits."""
    act=review['act'];target=review['target'];proposal=review['proposal']
    actor=review['actor']['handle'];reason=proposal['reason']
    out=dict(format='holds-action-result/v1',act=act,reason=reason)
    error='The recorded Holds action could not be verified.'
    if act=='stale_resolve':
        task=target['task']
        cur.execute('SELECT task_id,card_id,resolved_by,resolution_note,resolved_at '
            'FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s',
            (tenant_id,task['task_id']))
        row=cur.fetchone()
        if row is None or row!=result or row[0]!=UUID(task['task_id']) or (
            row[1] != (UUID(task['card_id']) if task['card_id'] else None)
            or row[2]!=actor or row[3]!=reason or row[4] is None):
            raise RuntimeError(error)
        stale=None
        if row[1] is not None:
            cur.execute('SELECT stale_pending FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                        (tenant_id,row[1]))
            stale=cur.fetchone()[0]
        if stale!=proposal['stale_pending']:
            raise RuntimeError(error)
        return dict(out,resolved=True,task_id=str(row[0]),card_id=task['card_id'],
            resolved_by=row[2],resolved_at=row[4].isoformat(),stale_pending=stale,
            record=dict(kind='escalation_task',task_id=str(row[0])))
    record=result.get('_record')
    if not record or len(record)!=6:
        raise RuntimeError(error)
    cur.execute('SELECT staging_id,tenant_id,card_id,literal,payload,created_at '
                'FROM spine.event_staging WHERE staging_id=%s',(record[0],))
    if cur.fetchone()!=record or record[1]!=UUID(tenant_id):
        raise RuntimeError(error)
    payload=record[4];audience=target['audience']
    literal='protect.obligation_discharged' if act=='audience_discharge' else 'notice.resolved'
    expected=dict(reason=proposal['recorded_reason'],_actor=dict(type='human',ref=actor.strip()))
    if act=='audience_discharge':
        expected.update(audience_ref=str(audience['audience_idx']),ratified_by=actor.strip())
    else:
        expected.update(notice_id=target['notice']['notice_id'],actor_ref=actor.strip(),
                        held_rows_withdrawn=target['queued_rows_to_withdraw'])
    if record[2]!=UUID(audience['card_id']) or record[3]!=literal or payload!=expected:
        raise RuntimeError(error)
    cur.execute('SELECT status,discharged_by,discharge_reason FROM spine.audiences '
        'WHERE tenant_id=%s AND card_id=%s AND audience_idx=%s',
        (tenant_id,audience['card_id'],audience['audience_idx']))
    actual=cur.fetchone()
    if actual is None or actual[0]!=proposal['audience_status']:
        raise RuntimeError(error)
    out.update(record=dict(kind='event_staging',staging_id=str(record[0]),at=record[5].isoformat()),
               recorded_reason=proposal['recorded_reason'])
    if act=='audience_discharge':
        if actual[1:]!=(actor.strip(),proposal['recorded_reason']):
            raise RuntimeError(error)
        out.update(card_id=audience['card_id'],audience_idx=audience['audience_idx'],
                   status=actual[0],discharged_by=actual[1])
    else:
        cur.execute('SELECT state FROM spine.notices WHERE tenant_id=%s AND notice_id=%s',
                    (tenant_id,target['notice']['notice_id']))
        if cur.fetchone()!=('notice_resolved',) or result['held_rows_withdrawn']!=expected['held_rows_withdrawn']:
            raise RuntimeError(error)
        out.update(notice_id=target['notice']['notice_id'],state='notice_resolved',
            held_rows_withdrawn=result['held_rows_withdrawn'],resolved_by=payload['actor_ref'],
            audience=dict(audience,status=actual[0]))
    return out
