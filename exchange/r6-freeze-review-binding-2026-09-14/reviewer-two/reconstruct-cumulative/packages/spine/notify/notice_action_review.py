"""Notice action preconditions; existing stores retain authority and history."""
from contextlib import contextmanager
import hashlib
import hmac
import json

from packages.spine.approval_lock import locked_notice, NoticeNotFound
from packages.spine.console.notice_read import _words
from packages.spine.notify.approval_review import read_approval_review
from packages.spine.notify.freeze import _refuse_under_freeze, lock_correction_freeze
from packages.spine.tenancy import assert_session_tenant

_DOMAIN = b'libration/notice-action-review/v1\0'
APPROVAL_REFUSED = (
    'This review cannot be used for this approval. This attempt did not record '
    'an approval. Review it again before confirming.')
REFUSAL_REFUSED = (
    'This review cannot be used for this notice refusal. This attempt did not '
    'record a notice refusal. Review it again before confirming.')
_NOTICE_FIELDS = ('tenant_id', 'notice_id', 'card_id', 'harm_correction',
    'audience_idx', 'state', 'owner_ref', 'urgency', 'expiry',
    'correction_event_id', 'safety_adjacent')


def locked_actor(cur, *, tenant_id, actor, reauthorize, refusal):
    """No return until every possible directory wait precedes authentication."""
    cur.execute('SELECT operator_id, handle, display_name, active '
                'FROM spine.operators WHERE tenant_id=%s AND operator_id=%s '
                'FOR SHARE', (tenant_id, actor['operator_id']))
    row = cur.fetchone()
    cur.execute('SELECT display_name FROM spine.tenants WHERE tenant_id=%s FOR SHARE',
                (tenant_id,))
    campus = cur.fetchone()
    fresh_actor, key = reauthorize()
    if row is None or campus is None or not row[3]:
        raise ValueError(refusal)
    current = dict(operator_id=str(row[0]), handle=row[1], display_name=row[2],
        tenant_id=tenant_id, seat=f'{campus[0]} · {row[2]}')
    if current != actor or current != fresh_actor:
        raise ValueError(refusal)
    if not isinstance(key, bytes) or not key:
        raise ValueError('A notice action review requires its server binding key.')
    return current, key


@contextmanager
def _locked_refusal_notice(conn, *, tenant_id, notice_id):
    # Rejection has no assessment dependency or lineage lock. It never tries
    # to acquire the lineage after this notice lock, so approval cannot cycle.
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(f"SELECT {', '.join(_NOTICE_FIELDS)} FROM spine.notices "
                    'WHERE tenant_id=%s AND notice_id=%s FOR UPDATE',
                    (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise NoticeNotFound(notice_id)
        terms = {name: value.isoformat() if hasattr(value, 'isoformat')
                 else str(value) if name.endswith('_id') and value is not None
                 else value for name, value in zip(_NOTICE_FIELDS, row)}
    yield terms


def _lock_correction_freeze(cur, tenant_id):
    """Bind freeze versions under the supported writer's scoped coordination."""
    lock_correction_freeze(cur, tenant_id)
    cur.execute('SELECT value, version FROM spine.send_policy '
                "WHERE policy_key='global_send_freeze'")
    global_row = cur.fetchone()
    cur.execute('SELECT frozen, version FROM spine.tenant_send_freeze WHERE tenant_id=%s',
                (tenant_id,))
    return {'global': global_row, 'campus': cur.fetchone()}


@contextmanager
def locked_notice_action(conn, *, tenant_id, notice_id, act, reason,
                         actor, reauthorize):
    """Keep inputs protected until the caller's existing business act commits.

    Approval v1 remains the artifact/history mechanism; the outer commitment
    binds full live identity and proposed reason without minting new history.
    Refusal reads no audience assessment, membership or count.
    """
    refusal = APPROVAL_REFUSED if act == 'approve' else REFUSAL_REFUSED
    locker = locked_notice if act == 'approve' else _locked_refusal_notice
    with conn.transaction(), locker(conn, tenant_id=tenant_id, notice_id=notice_id) as terms:
        hidden = {}
        with conn.cursor() as cur:
            if act == 'approve':
                # Acquire the approval FK lock before session reauthentication.
                # KEY SHARE preserves the existing parent-lock strength.
                cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s '
                            'AND card_id=%s FOR KEY SHARE', (tenant_id, terms['card_id']))
            if act == 'approve' and terms['harm_correction']:
                hidden['freeze'] = _lock_correction_freeze(cur, tenant_id)
            current, key = locked_actor(cur, tenant_id=tenant_id, actor=actor,
                reauthorize=reauthorize, refusal=refusal)
            if terms['state'] not in ('draft', 'pending_approval'):
                raise ValueError(refusal)
            if act == 'approve' and terms['harm_correction']:
                _refuse_under_freeze(cur, tenant_id, composed=False,
                    leaves='this attempt did not record an approval')
            if act == 'reject':
                cur.execute('SELECT template_release, template_id, template_slots, '
                    'instruction, approval_id FROM spine.notices '
                    'WHERE tenant_id=%s AND notice_id=%s', (tenant_id, notice_id))
                selection = cur.fetchone()
                hidden['selection'] = list(selection[:4])
                hidden['approval_id'] = str(selection[4]) if selection[4] is not None else None
                if selection[4] is not None:
                    raise ValueError(refusal)
                words = _words(conn, tenant_id=tenant_id,
                    row=dict(notice_id=notice_id, approver_ref=None, artifact=None,
                             instruction=selection[3])).model_dump()
                reviewed = dict(format='notice-refusal-review/v1', notice=terms,
                    words=words, actor=current, reason=reason, recorded_reason=reason.strip())
            else:
                approval = read_approval_review(conn, tenant_id=tenant_id,
                    notice_id=notice_id, approver_ref=current['handle'], review_key=key)
                reviewed = dict(format='notice-approval-action-review/v1',
                    approval=approval, actor=current, reason=reason)
        canonical = json.dumps(dict(review=reviewed, hidden=hidden), sort_keys=True,
            separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()
        reviewed['commitment'] = hmac.new(key, _DOMAIN + canonical, hashlib.sha256).hexdigest()
        yield reviewed, key


def verify_notice_action(reviewed, commitment, *, act):
    if not hmac.compare_digest(reviewed['commitment'], commitment):
        raise ValueError(APPROVAL_REFUSED if act == 'approve' else REFUSAL_REFUSED)
