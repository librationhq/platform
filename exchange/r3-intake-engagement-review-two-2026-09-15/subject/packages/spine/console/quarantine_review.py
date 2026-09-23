"""Exact Quarantine review binding; existing intake remains the only performer.

All private inputs and the exact INSERT receipt stay inside the transaction.
The caller must authenticate again after the performer and verification waits.
"""
from contextlib import contextmanager
from datetime import datetime
import hashlib
import hmac
import json
from uuid import UUID

from packages.spine.console.quarantine_read import _row
from packages.spine.intake import damper, intake
from packages.spine.notify.notice_action_review import locked_actor
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

DOMAIN = b'libration/quarantine-readmit-review/v1\0'
REVIEW_REFUSED = ('This review cannot be used for this re-admission. This attempt '
    'did not re-admit the report. Review it again before confirming.')
_FIELDS = ('quarantine_id', 'tenant_id', 'staging_row', 'reason', 'created_at',
           'reconciled_at', 'reconciled_by', 'reconciled_reason', 'intake_receipt_id')


def _json(value):
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(type(value).__name__)


def _canonical(value):
    return json.dumps(value, default=_json, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode()


def _policy():
    # Copies bind the actual selected code inputs, never a capacity reservation.
    return dict(admission=dict(damper.ADMISSION), burst=dict(damper.BURST),
                tripwire_version=intake.TRIPWIRE_VERSION)


def effective_payload(stored, quarantined_at, *, affirmative=False):
    """The performer's existing provenance fill and occurrence normalization."""
    provenance = stored.get('provenance')
    if isinstance(provenance, dict):
        provenance = dict(provenance)
        provenance.setdefault('time', quarantined_at.isoformat())
    payload = {name: stored.get(name) for name in (
        'source_channel', 'reporter_ref', 'verification_tier', 'content_text', 'occurred_at')}
    payload['provenance'] = provenance
    # The permitted queue projection hides non-string claims. Do not let
    # the intake validator's repr diagnostics expose those private values.
    if any(not isinstance(payload[name], str)
           for name in ('source_channel', 'verification_tier')):
        raise ValueError(REVIEW_REFUSED)
    damper._validate(**payload,_allow_empty=(affirmative is True and payload['content_text']==''))
    occurred = payload['occurred_at']
    if isinstance(occurred, str):
        payload['occurred_at'] = datetime.fromisoformat(occurred)
    return payload


@contextmanager
def locked_quarantine_review(conn, *, tenant_id, quarantine_id, actor, reason,
                             reauthorize):
    """Quarantine row, then directory locks and same-cookie authentication.

    No channel lock and no submit_report preview. The outer caller retains all
    locks through final result verification and its last authentication check.
    """
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute('SHOW transaction_isolation')
        if cur.fetchone()[0] != 'read committed':
            raise ValueError(REVIEW_REFUSED)
        cur.execute(f"SELECT {', '.join(_FIELDS)} FROM spine.staging_quarantine "
                    'WHERE tenant_id=%s AND quarantine_id=%s FOR UPDATE',
                    (tenant_id, quarantine_id))
        row = cur.fetchone()
        # Authenticate before every private post-wait shape/conflict diagnostic.
        current, key = locked_actor(cur, tenant_id=tenant_id, actor=actor,
                                    reauthorize=reauthorize, refusal=REVIEW_REFUSED)
        if row is None:
            raise LookupError('quarantine')
        hidden = dict(zip(_FIELDS, row))
        if hidden['reconciled_at'] is not None:
            raise ValueError(
                f"quarantined row {str(row[0])!r} was already re-admitted at "
                f"{hidden['reconciled_at'].isoformat()} by {hidden['reconciled_by']!r} — "
                "a second re-admission would mint a DUPLICATE report from one "
                "person's one report, which is the harm this queue exists to end, doubled")
        stored = hidden['staging_row']
        if not isinstance(stored, dict) or stored.get('source') != damper.INTAKE_SOURCE:
            source = stored.get('source') if isinstance(stored, dict) else None
            if source is not None and not isinstance(source, str):
                raise ValueError(REVIEW_REFUSED)
            raise ValueError(
                f"quarantined row {str(row[0])!r} is not a queued report "
                f"(its staging_row names source {source!r}, not "
                f"{damper.INTAKE_SOURCE!r}) — it is an unfoldable staged EVENT, and "
                "pushing it through intake would fabricate a report out of "
                "something that never was one")
        if not isinstance(stored.get('payload'), dict):
            raise ValueError(
                f"quarantined row {str(row[0])!r} carries no payload object "
                "to re-admit — the envelope is a shape this repo did not "
                "write, and guessing a report out of it is exactly the "
                "invention this act refuses")
        affirmative = False
        if hidden['intake_receipt_id'] is not None:
            cur.execute('SELECT affirmative_request,input_format,decision_generation,source_kind,source_id,'
                        'lexical_hit,lexicon_version,attention_priority,accepted_at '
                        'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s',
                        (tenant_id,hidden['intake_receipt_id']))
            receipt = cur.fetchone()
            if receipt is None or receipt[3]!='quarantine' or receipt[4]!=row[0]:
                raise ValueError(REVIEW_REFUSED)
            hidden['receipt_context'] = receipt
            affirmative = receipt[0]
        effective_payload(stored['payload'],receipt[8] if affirmative or hidden['intake_receipt_id'] is not None else hidden['created_at'],affirmative=affirmative)
        target = _row(row[0], hidden['reason'], hidden['created_at'], stored).model_dump(mode='json')
        hidden['policy'] = _policy()
        review = dict(format='quarantine-readmit-review/v1', target=target,
                      actor=current, proposal=dict(reason=reason, recorded_reason=reason.strip()))
        review['commitment'] = hmac.new(key, DOMAIN + _canonical(dict(
            review=review, hidden=hidden)), hashlib.sha256).hexdigest()
        yield review, hidden, key


def verify_review(review, commitment):
    if not isinstance(commitment, str) or not hmac.compare_digest(review['commitment'], commitment):
        raise ValueError(REVIEW_REFUSED)


def authenticate_result(review, key, reauthorize):
    """No business/receipt read or lock may follow this final authentication."""
    actor, current_key = reauthorize()
    if actor != review['actor'] or not isinstance(current_key, bytes) or not hmac.compare_digest(key, current_key):
        raise ValueError(REVIEW_REFUSED)


def verified_result(cur, *, tenant_id, review, hidden, produced):
    """Verify row, destination and this invocation's exact INSERT RETURNING.

    Malformed internal output is a server failure, never an invented200. Private
    data and the staging receipt are not included in the returned wire object.
    """
    error = 'The recorded re-admission could not be verified.'
    def require(condition):
        if not condition:
            raise RuntimeError(error)
    require(isinstance(produced, tuple) and len(produced) == 2)
    result, receipt = produced
    require(isinstance(result, dict))
    disposition = result.get('disposition')
    ids = {'card_id', 'report_id'} if disposition == 'admitted' else {'overflow_id'}
    require(disposition in ('admitted', 'overflowed') and set(result) == {
        'quarantine_id', 'readmitted_by', 'readmitted_at', 'disposition'} | ids)
    for name in {'quarantine_id'} | ids:
        value = result[name]
        require(isinstance(value, str))
        try:
            require(str(UUID(value)) == value)
        except (ValueError, TypeError, AttributeError):
            raise RuntimeError(error) from None
    cur.execute(f"SELECT {', '.join(_FIELDS)} FROM spine.staging_quarantine "
                'WHERE tenant_id=%s AND quarantine_id=%s',
                (tenant_id, review['target']['quarantine_id']))
    row = cur.fetchone()
    require(row is not None)
    actual = dict(zip(_FIELDS, row))
    require(all(actual[name] == hidden[name] for name in (*_FIELDS[:5], 'intake_receipt_id')))
    require(actual['reconciled_at'] is not None
            and actual['reconciled_by'] == review['actor']['handle']
            and actual['reconciled_reason'] == review['proposal']['recorded_reason'])
    require(result['quarantine_id'] == str(row[0])
            and result['readmitted_by'] == actual['reconciled_by']
            and result['readmitted_at'] == actual['reconciled_at'].isoformat())
    receipt_context = hidden.get('receipt_context')
    affirmative = receipt_context[0] if receipt_context else False
    payload = effective_payload(hidden['staging_row']['payload'],
                                receipt_context[8] if receipt_context else hidden['created_at'],
                                affirmative=affirmative)
    if receipt_context:
        from packages.spine.intake.receipt_intake import normalized_fields
        payload = normalized_fields(**payload,affirmative=affirmative)
    expected_priority = receipt_context[7] if receipt_context else damper.priority_of(payload['content_text'])
    out = dict(format='quarantine-readmit-result/v1', quarantine_id=str(row[0]),
        actor=review['actor'], reason=review['proposal']['reason'],
        recorded_reason=actual['reconciled_reason'], readmitted_by=actual['reconciled_by'],
        readmitted_at=actual['reconciled_at'].isoformat(), disposition=disposition)
    if disposition == 'admitted':
        reporter = (payload['reporter_ref'] or '').strip()
        if not has_visible_character(reporter):
            reporter = None
        cur.execute('SELECT r.report_id,r.card_id,r.source_channel,r.reporter_ref,'
            'r.verification_tier,r.content_text,r.provenance,r.intake_priority,'
            'r.occurred_at IS NOT DISTINCT FROM %s::timestamptz,c.overlay '
            'FROM spine.reports r JOIN spine.cards c ON c.tenant_id=r.tenant_id '
            'AND c.card_id=r.card_id WHERE r.tenant_id=%s AND r.report_id=%s '
            'AND r.card_id=%s FOR SHARE OF r,c',
            (payload['occurred_at'], tenant_id, result['report_id'], result['card_id']))
        landed = cur.fetchone()
        require(landed is not None)
        if receipt_context:
            cur.execute('SELECT intake_receipt_id FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                        (tenant_id,result['report_id']))
            require(cur.fetchone() == (hidden['intake_receipt_id'],))
        require(landed[2:] == (payload['source_channel'], reporter, payload['verification_tier'],
            payload['content_text'], payload['provenance'], expected_priority,
            True, 'engaged' if not receipt_context and intake.tripwire_hit(payload['content_text']) else 'none'))
        require(isinstance(receipt, tuple) and len(receipt) == 5 and isinstance(receipt[0], UUID))
        cur.execute('SELECT staging_id,tenant_id,card_id,literal,payload FROM spine.event_staging '
                    'WHERE tenant_id=%s AND staging_id=%s FOR SHARE', (tenant_id, receipt[0]))
        recorded = cur.fetchone()
        expected = dict(quarantine_id=str(row[0]), quarantined_at=hidden['created_at'].isoformat(),
            reason=hidden['reason'], readmitted_by=actual['reconciled_by'],
            readmitted_reason=actual['reconciled_reason'], report_id=str(landed[0]),
            _actor=dict(type='human', ref=actual['reconciled_by']))
        require(recorded == receipt and recorded[1:] == (
            UUID(tenant_id), landed[1], 'quarantine.readmitted', expected))
        out.update(card_id=str(landed[1]), report_id=str(landed[0]))
    else:
        require(receipt is None)
        cur.execute('SELECT overflow_id,payload,priority FROM spine.intake_overflow '
                    'WHERE tenant_id=%s AND overflow_id=%s FOR SHARE',
                    (tenant_id, result['overflow_id']))
        queued = cur.fetchone()
        require(queued is not None)
        if receipt_context:
            cur.execute('SELECT intake_receipt_id,source_quarantine_id FROM spine.intake_overflow '
                        'WHERE tenant_id=%s AND overflow_id=%s',(tenant_id,result['overflow_id']))
            require(cur.fetchone() == (hidden['intake_receipt_id'],row[0]))
        expected = dict(payload)
        if isinstance(expected['occurred_at'], datetime):
            expected['occurred_at'] = expected['occurred_at'].isoformat()
        require(queued[1:] == (expected, expected_priority))
        out['overflow_id'] = str(queued[0])
    # Runtime policy mutation during a wait also invalidates, without promising
    # immunity to arbitrary unversioned program changes.
    if hidden['policy'] != _policy():
        raise ValueError(REVIEW_REFUSED)
    return out
