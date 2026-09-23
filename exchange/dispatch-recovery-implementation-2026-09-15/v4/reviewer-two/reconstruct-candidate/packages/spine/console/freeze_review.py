"""Exact review of the two campus switch acts; no platform-wide authority."""
from contextlib import contextmanager
from uuid import UUID
import hashlib
import hmac
import json

from packages.spine.notify.freeze import lock_freeze_scope
from packages.spine.notify.notice_action_review import locked_actor
from packages.spine.tenancy import assert_session_tenant

_DOMAIN = b'libration/campus-send-review/v1\0'
REVIEW_REFUSED = (
    'This review cannot be used for this campus send change. This attempt did '
    'not record a campus send change. Review it again before confirming.')
_CAMPUS = ('frozen', 'version', 'thrown_by', 'reason', 'updated_at')


def _campus_row(cur, tenant_id):
    cur.execute('SELECT frozen, version, thrown_by, reason, updated_at '
                'FROM spine.tenant_send_freeze WHERE tenant_id=%s FOR UPDATE',
                (tenant_id,))
    return cur.fetchone()


def _record(fields, row):
    return None if row is None else {
        key: value.isoformat() if hasattr(value, 'isoformat') else value
        for key, value in zip(fields, row)}


@contextmanager
def locked_freeze_review(conn, *, tenant_id, frozen, reason, actor,
                         reauthorize, already_there):
    """All supported writer/input waits precede same-cookie reauthentication.

    The shared global then exclusive campus scope matches correction readers'
    global-before-campus order. Existing row locks also protect those rows;
    the campus scope handles the first INSERT when its row does not yet exist.
    Operator/tenant SHARE locks protect identity and the eventual tenant FK.
    Heartbeat is unrelated to this act and is not a review precondition.
    """
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        lock_freeze_scope(cur, None, shared=True)
        lock_freeze_scope(cur, tenant_id)
        cur.execute("SELECT value, version, updated_at FROM spine.send_policy "
                    "WHERE policy_key='global_send_freeze' FOR SHARE")
        global_row = cur.fetchone()
        campus_row = _campus_row(cur, tenant_id)
        current_actor, key = locked_actor(cur, tenant_id=tenant_id, actor=actor,
            reauthorize=reauthorize, refusal=REVIEW_REFUSED)
        cur.execute('SELECT display_name FROM spine.tenants WHERE tenant_id=%s',(tenant_id,))
        campus_name = cur.fetchone()[0]
        current_campus = bool(campus_row[0]) if campus_row else False
        if current_campus == frozen:
            standing = None if campus_row is None else (
                campus_row[0], campus_row[2], campus_row[3], campus_row[4])
            raise ValueError(already_there(standing, frozen))
        global_frozen = bool(global_row[0]['frozen']) if global_row else True
        campus_stop = None if not current_campus else dict(
            actor_ref=campus_row[2], reason=campus_row[3], at=campus_row[4].isoformat())
        review = dict(format='campus-send-review/v1', act='freeze' if frozen else 'lift',
            target=dict(tenant_id=tenant_id, campus_name=campus_name),
            current=dict(frozen_globally=global_frozen, frozen_for_campus=current_campus,
                         sends_open=not global_frozen and not current_campus,
                         campus_stop=campus_stop),
            proposal=dict(reason=reason, frozen_for_campus=frozen,
                          sends_open=not global_frozen and not frozen),
            actor=current_actor)
        hidden = dict(global_row=_record(('value','version','updated_at'),global_row),
                      campus_row=_record(_CAMPUS,campus_row))
        canonical = json.dumps(dict(review=review,hidden=hidden),sort_keys=True,
            separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
        review['commitment'] = hmac.new(key,_DOMAIN+canonical,hashlib.sha256).hexdigest()
        yield review, campus_row


def verify_freeze_review(review, commitment):
    if not hmac.compare_digest(review['commitment'],commitment):
        raise ValueError(REVIEW_REFUSED)


def episode_boundary(cur, tenant_id):
    """An order boundary, never an episode count; caller owns exclusive scope."""
    cur.execute("SELECT COALESCE(max(episode_seq),0) FROM spine.send_freeze_episodes "
                "WHERE scope='tenant' AND tenant_id=%s",(tenant_id,))
    return cur.fetchone()[0]


def recorded_episode(cur, *, review, before_seq, before_row):
    """Require the exact single new target episode, including prior-TX episodes.

    Supported writers cannot enter the target scope until this transaction
    ends. Earlier episodes, even in this transaction with the same timestamp,
    fall below the captured boundary. No newest-row heuristic or xmin is used.
    """
    tenant_id=review['target']['tenant_id']
    cur.execute('SELECT episode_id, scope, tenant_id, action, actor_ref, reason, at '
                'FROM spine.send_freeze_episodes WHERE scope=\'tenant\' '
                'AND tenant_id=%s AND episode_seq>%s',(tenant_id,before_seq))
    rows=cur.fetchall()
    row=_campus_row(cur,tenant_id)
    expected_version=before_row[1]+1 if before_row else 1
    proposal=review['proposal']; actor=review['actor']['handle']
    action='frozen' if proposal['frozen_for_campus'] else 'unfrozen'
    if (len(rows)!=1 or row is None or row[0]!=proposal['frozen_for_campus']
            or row[1]!=expected_version or row[2]!=actor or row[3]!=proposal['reason']):
        raise RuntimeError('The campus send result could not be verified.')
    episode=rows[0]
    if (episode[1]!='tenant' or episode[2]!=UUID(tenant_id) or episode[3]!=action
            or episode[4]!=actor or episode[5]!=proposal['reason'] or episode[6]!=row[4]):
        raise RuntimeError('The campus send result could not be verified.')
    return dict(episode_id=str(episode[0]),scope=episode[1],tenant_id=tenant_id,
                action=episode[3],actor_ref=episode[4],reason=episode[5],at=episode[6].isoformat())
