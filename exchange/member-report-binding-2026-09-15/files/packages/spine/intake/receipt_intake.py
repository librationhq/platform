"""Receipt-time R3 intake. No provider, contact act or model authorization.

The first transaction accepts into the existing intake store and opens current
work. Admission is a later transaction: its failure cannot undo acceptance.
Raw input remains in overflow, report or quarantine, never this metadata store.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import logging
import sys
import unicodedata
from uuid import UUID, uuid4

from psycopg.pq import TransactionStatus

from packages.spine.intake import damper
from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant, tenant_transaction

INPUT_FORMAT = 'r3-intake-input/v1'
NORMALIZER_VERSION = f'r3-input-normalization/v1/python-{sys.version_info.major}.{sys.version_info.minor}/unicode-{unicodedata.unidata_version}'
RECEIPT_GENERATION = 'r3-intake-receipt/v1'
DECISION_GENERATION = 'r3-receipt-entry/v1'
ACTOR = {'type': 'system_job', 'ref': 'r3-receipt-intake'}
LOG = logging.getLogger(__name__)


class ReceiptInputMismatch(ValueError):
    """The same adapter key was presented with different external input."""


class ReceiptInputUnavailable(ValueError):
    """The accepted input cannot be compared; this does not permit replacement."""


@dataclass(frozen=True)
class ReceiptAcceptance:
    """Only returned after the acceptance unit's confirmed COMMIT."""
    receipt_id: str
    request_id: str | None
    emergency_redirect: bool


@dataclass(frozen=True)
class WorkRouting:
    """Trusted server configuration, not acceptance or protected-read authority."""
    operator_id: str
    policy_ref: str

    def __post_init__(self):
        UUID(self.operator_id)
        if (not isinstance(self.policy_ref, str) or not self.policy_ref
                or len(self.policy_ref) > 128
                or any(not (c.isascii() and (c.isalnum() or c in '-_./:'))
                       for c in self.policy_ref)):
            raise ValueError('The work routing policy reference is invalid.')


def normalized_fields(*, source_channel, reporter_ref, verification_tier,
                      content_text, provenance, occurred_at=None, affirmative=False):
    """The existing admission representation, without fresh server enrichment."""
    damper._validate(source_channel=source_channel, reporter_ref=reporter_ref,
                     verification_tier=verification_tier,
                     content_text=content_text, provenance=provenance,
                     occurred_at=occurred_at, _allow_empty=(affirmative is True and content_text == ''))
    if isinstance(occurred_at, str):
        occurred_at = datetime.fromisoformat(occurred_at)
    # Version one interprets a naive adapter occurrence as UTC, never today's
    # connection/session timezone. The normalized value survives all transfers.
    if occurred_at is not None:
        occurred_at = (occurred_at.replace(tzinfo=timezone.utc) if occurred_at.tzinfo is None
                       else occurred_at.astimezone(timezone.utc))
    reporter = (reporter_ref or '').strip()
    if not has_visible_character(reporter):
        reporter = None
    return dict(source_channel=source_channel, reporter_ref=reporter,
                verification_tier=verification_tier, content_text=content_text,
                provenance=dict(provenance), occurred_at=occurred_at)


def external_input(fields, affirmative):
    """Version-one adapter equivalence; never includes endpoint_matched/time fill.

    Channel/tier/provenance are server facts. Contact blank normalization and
    occurrence parsing match the existing intake performer. Equal content under
    different request IDs remains independent intake.
    """
    if type(affirmative) is not bool:
        raise ValueError('The affirmative request must be a boolean.')
    return (fields['reporter_ref'], fields['content_text'],
            fields['occurred_at'], affirmative)


def _owned(cur, tenant_id):
    if cur.connection.info.transaction_status != TransactionStatus.INTRANS:
        raise ValueError('Receipt work requires an enclosing transaction.')
    assert_session_tenant(cur, tenant_id)
    cur.execute("SELECT current_setting('transaction_isolation')")
    if cur.fetchone()[0] != 'read committed':
        raise ValueError('Receipt work requires READ COMMITTED.')


def _receipt(cur, tenant_id, receipt_id):
    cur.execute('SELECT receipt_id,source_kind,source_id,report_id,original_card_id,'
                'accepted_at,affirmative_request,lexical_hit,attention_priority,'
                'input_format,comparison_available,request_id FROM spine.intake_receipts '
                'WHERE tenant_id=%s AND receipt_id=%s', (tenant_id, receipt_id))
    row = cur.fetchone()
    if row is None:
        raise ReceiptInputUnavailable('receipt_unavailable')
    return dict(zip(('receipt_id','source_kind','source_id','report_id',
                     'original_card_id','accepted_at','affirmative_request',
                     'lexical_hit','attention_priority','input_format',
                     'comparison_available','request_id'), row))


def _compare_retry(cur, tenant_id, receipt_id, wanted, principal):
    # One SQL snapshot returns the current bound raw representation and the
    # irreversible comparison-availability flag. A guessed ID grants no read;
    # this helper is reached only after the scoped adapter-key lookup.
    cur.execute('SELECT input_format,comparison_available,affirmative_request,'
                'source_channel,verification_tier,reporter_ref,content_text,'
                'occurred_at,provenance,normalizer_version FROM spine.intake_receipt_input '
                'WHERE tenant_id=%s AND receipt_id=%s', (tenant_id, receipt_id))
    row = cur.fetchone()
    if row is None or row[0] != INPUT_FORMAT or not row[1] or row[9] != NORMALIZER_VERSION:
        raise ReceiptInputUnavailable('receipt_input_unavailable')
    fields = normalized_fields(source_channel=row[3], verification_tier=row[4],
                               reporter_ref=row[5], content_text=row[6],
                               occurred_at=row[7], provenance=row[8], affirmative=row[2])
    retained_principal = (fields['verification_tier'],
                          fields['provenance'].get('report_session_scope'))
    if retained_principal != principal or external_input(fields, row[2]) != wanted:
        raise ReceiptInputMismatch('receipt_input_mismatch')


def accept_receipt(conn, *, tenant_id, request_id=None,
                   affirmative_emergency_request=False, work_routing=None,
                   bind_in_transaction=None, **fields):
    """Commit actual source/receipt/ground/work before the admission channel lock.

    A caller may not enclose this first acceptance in another transaction and
    then describe it as durable. Re-admission uses the existing receipt instead.
    A trusted adapter may bind identity in this owned transaction before replay
    comparison or writes. This callback is not an external-input field.
    """
    if not conn.autocommit or conn.info.transaction_status != TransactionStatus.IDLE:
        raise ValueError('First receipt acceptance requires an idle autocommit connection.')
    fields = normalized_fields(**fields, affirmative=affirmative_emergency_request)
    key = str(UUID(str(request_id))) if request_id is not None else None
    if work_routing is not None and not isinstance(work_routing, WorkRouting):
        raise ValueError('The work routing must be server configuration.')
    with tenant_transaction(conn,tenant_id=tenant_id):
        with conn.cursor() as cur:
            _owned(cur, tenant_id)
            if key is not None:
                cur.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))',
                            (f'r3-intake:{UUID(str(tenant_id))}:{fields["source_channel"]}:{key}',))
            # READ COMMITTED must witness the session after any request-key wait;
            # a revocation committed during that wait cannot authorize acceptance.
            if bind_in_transaction is not None:
                fields = normalized_fields(**bind_in_transaction(conn, fields),
                                           affirmative=affirmative_emergency_request)
            wanted = external_input(fields, affirmative_emergency_request)
            principal = (fields['verification_tier'],
                         fields['provenance'].get('report_session_scope'))
            if key is not None:
                cur.execute('SELECT receipt_id FROM spine.intake_receipts '
                            'WHERE tenant_id=%s AND source_channel=%s AND request_id=%s',
                            (tenant_id, fields['source_channel'], key))
                prior = cur.fetchone()
                if prior:
                    _compare_retry(cur, tenant_id, prior[0], wanted, principal)
                    retained = _receipt(cur,tenant_id,prior[0])
                    return ReceiptAcceptance(str(prior[0]),key,
                                             retained['affirmative_request'] or retained['lexical_hit'])
            hit = tripwire_hit(fields['content_text'])
            priority = damper.priority_of(fields['content_text'])
            cur.execute('INSERT INTO spine.intake_receipts '
                        '(tenant_id,source_channel,request_id,input_format,normalizer_version,decision_generation,'
                        'affirmative_request,lexical_hit,lexicon_version,attention_priority,'
                        'configured_operator_id,work_policy_ref) '
                        'VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) '
                        'RETURNING receipt_id,accepted_at',
                        (tenant_id,fields['source_channel'],key,INPUT_FORMAT,NORMALIZER_VERSION,DECISION_GENERATION,
                         affirmative_emergency_request,hit,TRIPWIRE_VERSION,priority,
                         work_routing.operator_id if work_routing else None,
                         work_routing.policy_ref if work_routing else None))
            receipt_id, accepted_at = cur.fetchone()
            payload = dict(fields)
            payload['occurred_at'] = (fields['occurred_at'].isoformat()
                                      if fields['occurred_at'] else None)
            # Freeze only the server fill; a supplied channel occurrence remains.
            payload['provenance'].setdefault('time', accepted_at.isoformat())
            cur.execute('INSERT INTO spine.intake_overflow '
                        '(tenant_id,payload,priority,intake_receipt_id,admission_pending) '
                        'VALUES(%s,%s,%s,%s,true) RETURNING overflow_id',
                        (tenant_id,json.dumps(payload),priority,receipt_id))
            cur.fetchone()
            for kind,version in ([('affirmative_request',INPUT_FORMAT)]
                                 if affirmative_emergency_request else []) + (
                                 [('unresolved_lexical_cues',TRIPWIRE_VERSION)] if hit else []):
                record_ground(cur, tenant_id=tenant_id, receipt_id=receipt_id,
                              kind=kind, source_version=version,
                              observed_at=accepted_at)
    return ReceiptAcceptance(str(receipt_id),key,affirmative_emergency_request or hit)


def record_ground(cur, *, tenant_id, receipt_id, kind, source_version, observed_at=None):
    """Receipt-time positive observations only; no context exception/model API.

    Unassessed lexical context retains its existing ground. This aggregate is
    not a per-occurrence contextual assessment and cannot authorize exclusions.
    """
    _owned(cur, tenant_id)
    if kind not in {'affirmative_request','unresolved_lexical_cues'}:
        raise ValueError('Unsupported receipt-time ground.')
    cur.execute('SELECT source_kind,source_id FROM spine.intake_receipts '
                'WHERE tenant_id=%s AND receipt_id=%s FOR UPDATE', (tenant_id,receipt_id))
    if cur.fetchone() is None:
        raise ReceiptInputUnavailable('receipt_unavailable')
    cur.execute('SELECT engagement_id FROM spine.emergency_engagements '
                'WHERE tenant_id=%s AND receipt_id=%s', (tenant_id,receipt_id))
    existing = cur.fetchone()
    engagement_id = existing[0] if existing else uuid4()
    cur.execute('INSERT INTO spine.intake_ground_revisions '
                '(tenant_id,receipt_id,kind,source_version,observed_at,engagement_id) '
                'VALUES(%s,%s,%s,%s,COALESCE(%s,clock_timestamp()),%s) '
                'ON CONFLICT(tenant_id,receipt_id,kind,source_version) DO NOTHING '
                'RETURNING ground_id', (tenant_id,receipt_id,kind,source_version,observed_at,engagement_id))
    ground = cur.fetchone()
    if ground is None:
        return
    receipt = _receipt(cur,tenant_id,receipt_id)
    cur.execute('SELECT count(*) FROM spine.intake_ground_revisions WHERE tenant_id=%s AND receipt_id=%s',
                (tenant_id,receipt_id))
    revision = cur.fetchone()[0]
    cur.execute('INSERT INTO spine.emergency_engagements '
                '(engagement_id,tenant_id,receipt_id,revision,opened_at,configured_operator_id,work_policy_ref) '
                'SELECT %s,tenant_id,receipt_id,%s,accepted_at,configured_operator_id,work_policy_ref '
                'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s '
                'ON CONFLICT(tenant_id,receipt_id) DO UPDATE SET revision=EXCLUDED.revision '
                'RETURNING engagement_id', (engagement_id,revision,tenant_id,receipt_id))
    engagement_id = cur.fetchone()[0]
    payload = {'generation':RECEIPT_GENERATION,
               'scope':{'kind':'intake_receipt','receipt_id':str(receipt_id)},
               'receipt_id':str(receipt_id),'engagement_id':str(engagement_id),
               'revision':revision,'decision_generation':DECISION_GENERATION,
               'ground_id':str(ground[0]),'_actor':ACTOR}
    cur.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                "VALUES(%s,%s,'redirect.engaged',%s) RETURNING staging_id",
                (tenant_id,receipt['original_card_id'],json.dumps(payload)))
    staging_id = cur.fetchone()[0]
    cur.execute('UPDATE spine.intake_ground_revisions SET opened_staging_id=%s '
                'WHERE tenant_id=%s AND ground_id=%s', (staging_id,tenant_id,ground[0]))


def receipt_result(conn, *, tenant_id, receipt_id, admission_unavailable=False):
    with tenant_transaction(conn,tenant_id=tenant_id):
        with conn.cursor() as cur:
            _owned(cur,tenant_id)
            r = _receipt(cur,tenant_id,receipt_id)
            state = ('admitted' if r['report_id'] is not None else
                     'unavailable' if admission_unavailable else
                     'overflowed' if r['source_kind']=='overflow' else 'unavailable')
            if r['source_kind']=='overflow' and not admission_unavailable:
                cur.execute('SELECT admission_pending FROM spine.intake_overflow '
                            'WHERE tenant_id=%s AND overflow_id=%s',
                            (tenant_id,r['source_id']))
                pending = cur.fetchone()
                state = 'unavailable' if pending is None else 'pending' if pending[0] else 'overflowed'
            return {'receipt_id':str(r['receipt_id']), 'receipt_generation':RECEIPT_GENERATION,
                    'request_id':str(r['request_id']) if r['request_id'] else None,
                    'disposition':'admitted' if state=='admitted' else 'overflowed',
                    'admission_state':state,
                    'card_id':str(r['original_card_id']) if r['original_card_id'] else None,
                    'report_id':str(r['report_id']) if r['report_id'] else None,
                    'emergency_redirect':r['affirmative_request'] or r['lexical_hit']}


def submit_received_report(conn, *, tenant_id, request_id=None,
                           affirmative_emergency_request=False, work_routing=None,
                           bind_in_transaction=None, **fields):
    accepted = accept_receipt(conn,tenant_id=tenant_id,request_id=request_id,
                               affirmative_emergency_request=affirmative_emergency_request,
                               work_routing=work_routing,
                               bind_in_transaction=bind_in_transaction,**fields)
    receipt_id = accepted.receipt_id
    unavailable = False
    try:
        damper.admit_receipt(conn,tenant_id=tenant_id,receipt_id=receipt_id)
    except Exception as exc:
        LOG.warning("Admission unavailable after receipt acceptance: %s", type(exc).__name__)
        # Acceptance already committed. Do not relabel a later engine failure as
        # poison or tell the adapter that no receipt exists. Recovery uses this ID.
        unavailable = True
    try:
        return receipt_result(conn,tenant_id=tenant_id,receipt_id=receipt_id,
                              admission_unavailable=unavailable)
    except Exception as exc:
        LOG.warning('Accepted receipt status is unavailable: %s', type(exc).__name__)
        # The acceptance context exited successfully. An uncertain acceptance
        # COMMIT never reaches this branch. A later lost admission response
        # cannot establish that no card/report exists.
        return dict(receipt_id=receipt_id,receipt_generation=RECEIPT_GENERATION,
                    request_id=accepted.request_id,
                    disposition='overflowed',admission_state='unavailable',
                    card_id=None,report_id=None,
                    emergency_redirect=accepted.emergency_redirect)


def is_r3_card(cur, *, tenant_id, card_id):
    """Caller holds the shared parent gate; this is a fresh post-lock read."""
    _owned(cur,tenant_id)
    cur.execute('SELECT spine.card_has_receipt_generation(%s,%s)',(tenant_id,card_id))
    return cur.fetchone()[0]


def current_work(cur, *, tenant_id, operator_id=None):
    """Internal work index. None requests the explicitly unconfigured queue.

    A configured queue is scoped to that actual active directory row. This
    contains no source text/contact and grants neither protected-record reading
    nor acceptance/contact authority. No HTTP route is seated by this unit.
    """
    _owned(cur,tenant_id)
    if operator_id is not None:
        cur.execute('SELECT 1 FROM spine.operators WHERE tenant_id=%s AND operator_id=%s AND active',
                    (tenant_id,UUID(str(operator_id))))
        if cur.fetchone() is None:
            raise PermissionError('The configured work owner is unavailable.')
    cur.execute('SELECT e.engagement_id,e.receipt_id,e.revision,e.opened_at,'
                'e.configured_operator_id,e.work_policy_ref,i.original_card_id,i.report_id '
                'FROM spine.emergency_engagements e JOIN spine.intake_receipts i '
                'ON i.tenant_id=e.tenant_id AND i.receipt_id=e.receipt_id '
                "WHERE e.tenant_id=%s AND e.state='open' "
                'AND e.configured_operator_id IS NOT DISTINCT FROM %s::uuid '
                'ORDER BY e.opened_at,e.engagement_id', (tenant_id,operator_id))
    return [dict(zip(('engagement_id','receipt_id','revision','opened_at','configured_operator_id',
                      'work_policy_ref','original_card_id','report_id'),row)) for row in cur.fetchall()]
