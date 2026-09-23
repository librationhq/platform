"""Private synthetic case metadata and atomic answer-duty routing.

No protected content is returned or validated. Positive assessments/configuration
are confined to an actual synthetic tenant. They exercise a mechanism; they are
not substitutes for the missing governed concern/notice-context producers.
Every call acquires fresh transaction locks. Results are not capabilities.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from uuid import UUID, uuid4

import appeal_explicit_grants as grants
import appeal_responsibility as responsibility
from appeal_security_fence import SourceFenceUnavailable, enter_security_admission
from packages.spine.api import session as identity
from packages.spine.tenancy import assert_tenant_transaction

# Resource ceilings refuse a complete decision, never silently trim evidence.
MAX_SOURCES = 512
MAX_GRAPH_NODES = 4096
MAX_GRAPH_EDGES = 8192
MAX_CONFIG_ROWS = 512
_SCOPE_TYPES = frozenset(('campus', 'site_zone', 'building', 'floor_zone', 'space',
                          'entrance', 'route', 'route_segment', 'outdoor_area',
                          'mobility_area', 'asset', 'asset_system', 'utility_segment', 'service',
                          'org_unit', 'response_team', 'external_maintainer'))


class CaseUnavailable(ValueError):
    def __init__(self):
        super().__init__('Case access is unavailable.')


class CaseConflict(ValueError):
    def __init__(self):
        super().__init__('Case responsibility or configuration changed; review and retry.')


@dataclass(frozen=True, slots=True)
class CaseMetadata:
    appeal_id: UUID
    state: str
    answer_revision: int
    phase: str
    recorded_owner_operator_id: UUID | None
    waiting_since: datetime
    clock_configured: bool
    due_at: datetime | None
    config_revision: int
    permission_revision: int
    recorded_owner_eligibility: str = field(default='not_evaluated', init=False)
    qualification: str = field(default='synthetic_fixture_only', init=False)
    protected_reference_validation: str = field(default='not_evaluated', init=False)
    proof_status: str = field(default='not_evaluated', init=False)
    producer_completion: bool = field(default=False, init=False)
    public_acceptance: bool = field(default=False, init=False)


@dataclass(frozen=True, slots=True)
class RouteResult:
    metadata: CaseMetadata
    staging_id: UUID
    destination_eligibility: str = field(default='evaluated_synthetic_fixture', init=False)


def _uuid(value):
    if not isinstance(value, (str, UUID)):
        raise ValueError('A UUID reference is required.')
    return str(UUID(str(value)))


def _source_uuid(value):
    try:
        return _uuid(value)
    except (TypeError, ValueError, AttributeError):
        raise CaseUnavailable() from None


def _expect(value):
    if type(value) is not int or not 0 <= value <= 2**63 - 1:
        raise ValueError('Use a non-negative bigint revision.')
    return value


def _require(condition):
    if not condition:
        raise CaseUnavailable()


def _one(cur, statement, params):
    cur.execute(statement, params)
    return cur.fetchone()


def _many(cur, statement, params, ceiling=MAX_SOURCES):
    cur.execute(statement + ' LIMIT %s', (*params, ceiling + 1))
    rows = cur.fetchall()
    _require(len(rows) <= ceiling)
    return rows


def _preauth(conn, tenant, cookie):
    """Actual unlocked identity lookup, then actual signature/expiry recheck."""
    actor = identity._require_operator_in_transaction(conn, cookie)
    payload = identity._verify_token(cookie)
    if (payload is None or not identity._valid_operator_claim(str(payload.get('op', '')),
                                                              str(payload.get('tid', '')))
            or _source_uuid(actor.tenant_id) != tenant
            or _source_uuid(payload.get('op')) != _source_uuid(actor.operator_id)):
        raise identity._UNWITNESSED
    return _source_uuid(actor.operator_id)


def _interval_ok(start, end, now):
    return (isinstance(start, datetime) and start.tzinfo is not None and start <= now
            and (end is None or (isinstance(end, datetime) and end.tzinfo is not None and now < end)))


def _final(conn, tenant, cookie, actor, intervals):
    actual = identity.operator_for_action(conn, tenant_id=tenant, session=cookie)
    _require(_source_uuid(actual.operator_id) == actor)
    # Last database wait precedes these checks. No promise of commit-time validity.
    now = datetime.now(timezone.utc)
    _require(all(_interval_ok(start, end, now) for start, end in intervals))


def _destination_intervals(cur, tenant, destination, appeal):
    """Latest exact-key ledger semantics from frozen grant03, without impersonation.

    The caller holds sorted directory SHARE locks and the actual permission head
    SHARE lock acquired by grant03. No prior allow fallback or synthetic cookie.
    This private query returns validity intervals, never an authorization object.
    """
    result = []
    for action in ('read', 'answer'):
        row = _one(cur, 'SELECT revision,decision,valid_from,valid_until, '
                   '(valid_from<=clock_timestamp() AND '
                   '(valid_until IS NULL OR clock_timestamp()<valid_until)) '
                   'FROM spine.appeal_grant_revisions '
                   'WHERE tenant_id=%s AND operator_id=%s AND appeal_id=%s AND action=%s '
                   'ORDER BY revision DESC LIMIT 1', (tenant, destination, appeal, action))
        _require(row is not None and row[1] == 'allow' and row[4] is True)
        result.append((row[2], row[3]))
    return result


def _graph(cur, tenant, configured_release):
    current = _one(cur, 'SELECT release_id FROM graph.releases WHERE tenant_id=%s '
                   'ORDER BY ratified_at DESC,release_id DESC LIMIT 1', (tenant,))
    _require(current is not None and current[0] == configured_release)
    nodes = dict(_many(cur, 'SELECT node_id,node_type FROM graph.nodes '
                       'WHERE tenant_id=%s AND release_id=%s ORDER BY node_id',
                       (tenant, configured_release), MAX_GRAPH_NODES))
    edges = _many(cur, 'SELECT src_node,edge_type,dst_node FROM graph.edges '
                  'WHERE tenant_id=%s AND release_id=%s ORDER BY src_node,edge_type,dst_node',
                  (tenant, configured_release), MAX_GRAPH_EDGES)
    parents, chains, backup = {}, {}, set()
    for src, kind, dst in edges:
        # The graph views quarantine hypotheses; a visible edge with a hidden
        # endpoint is unknown, never evidence of a safe disconnected path.
        if kind not in ('contains', 'located_in', 'backup_to', 'escalates_to'):
            continue
        _require(src in nodes and dst in nodes)
        if kind == 'contains':
            parents.setdefault(dst, set()).add(src)
        elif kind == 'located_in':
            parents.setdefault(src, set()).add(dst)
        else:
            _require(nodes[src] == nodes[dst] == 'duty_seat')
            chains.setdefault(src, set()).add(dst)
            if kind == 'backup_to':
                backup.add((src, dst))
    return nodes, parents, chains, backup


def _walk(roots, adjacency, known):
    """Full reachable set, with cycle refusal and an iterative DFS stack."""
    seen, active = set(), set()
    for root in roots:
        stack = [(root, False)]
        while stack:
            node, leaving = stack.pop()
            _require(node in known)
            if leaving:
                active.remove(node)
                seen.add(node)
                continue
            _require(node not in active)
            if node in seen:
                continue
            active.add(node)
            stack.append((node, True))
            stack.extend((child, False) for child in sorted(adjacency.get(node, ()), reverse=True))
            _require(len(active) + len(seen) <= MAX_GRAPH_NODES)
    return seen


_OPEN_COLUMNS = ('target_kind', 'anchor_card_id', 'report_id', 'receipt_id', 'original_card_id',
                 'disposition_event_id', 'disposition_sequence', 'disposition_row_hash',
                 'notice_id', 'notice_card_id', 'notice_qualification')


def _opening(cur, tenant, appeal):
    row = _one(cur, 'SELECT ' + ','.join(_OPEN_COLUMNS) +
               ' FROM spine.member_appeal_openings WHERE tenant_id=%s AND appeal_id=%s', (tenant, appeal))
    _require(row is not None)
    return dict(zip(_OPEN_COLUMNS, row))


def _event(cur, tenant, event_id):
    return _one(cur, 'SELECT card_id,literal,seq,row_hash,human_actor,not_campus,'
                'corrects_event_id,corrects_notice_id,notice_link_present,links_valid '
                'FROM spine.case_security_event_links WHERE tenant_id=%s AND event_id=%s',
                (tenant, event_id))


def _source_set(cur, tenant, opening):
    """Declared synthetic context closure, not a qualified real notice producer.

    The complete connected retained report/card/run relation is compared. This
    deliberately does not certify that a notice's true content ancestry equals
    all runs on its card. Positive assessment is fixture-only for that reason.
    """
    kind = opening['target_kind']
    _require(kind in ('unanchored', 'report', 'origin_card', 'disposition', 'notice'))
    ids = {k: set() for k in ('report', 'receipt', 'card', 'dek', 'ai_run', 'notice')}
    elevated, implicated = False, set()
    if kind == 'unanchored':
        _require(all(opening[k] is None for k in _OPEN_COLUMNS[1:]))
        return set(), elevated, implicated
    if kind in ('report', 'origin_card', 'disposition'):
        report, receipt, original = map(_source_uuid, (opening['report_id'], opening['receipt_id'],
                                                      opening['original_card_id']))
        row = _one(cur, 'SELECT origin_card_id,intake_receipt_id FROM spine.reports '
                   'WHERE tenant_id=%s AND report_id=%s', (tenant, report))
        _require(row is not None and _source_uuid(row[0]) == original and _source_uuid(row[1]) == receipt)
        receipt_row = _one(cur, 'SELECT report_id,original_card_id,comparison_available '
                           'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s', (tenant, receipt))
        _require(receipt_row is not None and _source_uuid(receipt_row[0]) == report
                 and _source_uuid(receipt_row[1]) == original and receipt_row[2] is True)
        ids['report'].add(report)
        ids['receipt'].add(receipt)
        ids['card'].add(original)
        _require((kind == 'origin_card' and _source_uuid(opening['anchor_card_id']) == original)
                 or (kind != 'origin_card' and opening['anchor_card_id'] is None))
        if kind == 'disposition':
            event = _event(cur, tenant, opening['disposition_event_id'])
            _require(event is not None and _source_uuid(event[0]) == original
                     and event[1] == 'report.dispositioned' and event[2] == opening['disposition_sequence']
                     and bytes(event[3]) == bytes(opening['disposition_row_hash'])
                     and event[4] is True and event[5] is True)
    else:
        _require(opening['anchor_card_id'] is None
                 and opening['notice_qualification'] == 'synthetic-local-member-record/v1')
        expected_card = _source_uuid(opening['notice_card_id'])
        notice = _source_uuid(opening['notice_id'])
        while notice is not None:
            _require(notice not in ids['notice'] and len(ids['notice']) < MAX_SOURCES)
            row = _one(cur, 'SELECT card_id,correction_event_id,harm_correction '
                       'FROM spine.notices WHERE tenant_id=%s AND notice_id=%s', (tenant, notice))
            _require(row is not None and _source_uuid(row[0]) == expected_card)
            ids['notice'].add(notice)
            ids['card'].add(expected_card)
            if row[1] is None:
                _require(row[2] is False)  # A confession with absent context is unknown.
                break
            event = _event(cur, tenant, row[1])
            _require(row[2] is True and event is not None and _source_uuid(event[0]) == expected_card
                     and event[1] == 'correction.issued' and event[4] is True
                     and event[8] is True and event[9] is True)
            corrected = _event(cur, tenant, event[6])
            _require(corrected is not None and _source_uuid(corrected[0]) == expected_card)
            notice = _source_uuid(event[7])

    processed_reports, processed_cards, processed_runs = set(), set(), set()
    while True:
        _require(sum(map(len, ids.values())) <= MAX_SOURCES)
        pending_cards = ids['card'] - processed_cards
        pending_reports = ids['report'] - processed_reports
        if not pending_cards and not pending_reports:
            break
        if pending_cards:
            cards = _many(cur, 'SELECT card_id,implicated_refs FROM spine.cards '
                          'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY card_id',
                          (tenant, sorted(pending_cards)))
            _require({_source_uuid(r[0]) for r in cards} == pending_cards)
            for card_id, refs in cards:
                # NULL means no recorded presumptive chain, not clearance.
                # The separately current, known synthetic assessment is mandatory.
                _require(refs is None or (isinstance(refs, list) and all(isinstance(v, str) and v for v in refs)))
                implicated.update(refs or ())
            # Both current rows and retained observations are real relationships;
            # a deleted report still named by an observation becomes unknown.
            linked = _many(cur, 'SELECT report_id,card_id FROM spine.report_card_ancestry '
                           'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY report_id,card_id',
                           (tenant, sorted(pending_cards)))
            ids['report'].update(_source_uuid(r[0]) for r in linked)
            current = _many(cur, 'SELECT report_id,card_id FROM spine.reports '
                            'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY report_id',
                            (tenant, sorted(pending_cards)))
            ids['report'].update(_source_uuid(r[0]) for r in current)
            # A copied report on another card cannot establish this card's
            # source context. Require an actual current/observed relationship
            # for EVERY relevant card, including cards reached in later rounds.
            covered_cards = {_source_uuid(r[1]) for r in (*linked, *current)}
            _require(covered_cards == pending_cards)
            deks = _many(cur, 'SELECT dek_id,shredded_at FROM spine.dek_registry '
                         'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY dek_id',
                         (tenant, sorted(pending_cards)))
            _require(all(r[1] is None for r in deks))
            ids['dek'].update(_source_uuid(r[0]) for r in deks)
            processed_cards.update(pending_cards)
        pending_reports = ids['report'] - processed_reports
        if pending_reports:
            reports = _many(cur, 'SELECT report_id,card_id,origin_card_id,intake_receipt_id,shield_level '
                            'FROM spine.reports WHERE tenant_id=%s AND report_id=ANY(%s::uuid[]) ORDER BY report_id',
                            (tenant, sorted(pending_reports)))
            _require({_source_uuid(r[0]) for r in reports} == pending_reports)
            ancestry = _many(cur, 'SELECT report_id,card_id FROM spine.report_card_ancestry '
                             'WHERE tenant_id=%s AND report_id=ANY(%s::uuid[]) ORDER BY report_id,card_id',
                             (tenant, sorted(pending_reports)))
            observed = {(_source_uuid(r), _source_uuid(c)) for r, c in ancestry}
            for report_id, card_id, origin_id, receipt_id, shield in reports:
                r, c, o = map(_source_uuid, (report_id, card_id, origin_id))
                _require((r, c) in observed and (r, o) in observed and shield in ('default', 'elevated'))
                ids['card'].update((c, o))
                elevated |= shield == 'elevated'
                if receipt_id is not None:
                    receipt = _source_uuid(receipt_id)
                    bound = _one(cur, 'SELECT report_id,original_card_id,comparison_available '
                                 'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s', (tenant, receipt))
                    _require(bound is not None and _source_uuid(bound[0]) == r
                             and _source_uuid(bound[1]) == o and bound[2] is True)
                    ids['receipt'].add(receipt)
            ids['card'].update(c for _, c in observed)
            processed_reports.update(pending_reports)
        # Every run on any currently relevant card, including newly inserted
        # historical-step rows. No latest-run shortcut can omit a sibling input.
        runs = _many(cur, 'SELECT run_id,source_refs FROM spine.ai_runs '
                     'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY run_id',
                     (tenant, sorted(ids['card'])))
        for run_id, refs in runs:
            run = _source_uuid(run_id)
            if run in processed_runs:
                continue
            _require(isinstance(refs, list) and len(refs) > 0)
            for ref in refs:
                _require(isinstance(ref, str) and ref.startswith('report:'))
                source = _source_uuid(ref[7:])
                _require(ref == 'report:' + source)
                ids['report'].add(source)
            ids['ai_run'].add(run)
            processed_runs.add(run)
    # Every linked card passed its own actual-relationship coverage check.
    _require(sum(map(len, ids.values())) <= MAX_SOURCES)
    current = set()
    for source_kind, source_ids in ids.items():
        if not source_ids:
            continue
        rows = _many(cur, 'SELECT source_id,revision,live FROM spine.case_security_source_versions '
                     'WHERE tenant_id=%s AND source_kind=%s AND source_id=ANY(%s::uuid[]) ORDER BY source_id',
                     (tenant, source_kind, sorted(source_ids)))
        _require({_source_uuid(r[0]) for r in rows} == source_ids and all(r[2] is True for r in rows))
        current.update((source_kind, _source_uuid(r[0]), r[1]) for r in rows)
    return current, elevated, implicated


def _configuration(cur, tenant):
    head = _one(cur, 'SELECT revision FROM spine.case_security_config_heads WHERE tenant_id=%s FOR SHARE', (tenant,))
    _require(head is not None and head[0] > 0)
    row = _one(cur, 'SELECT graph_release_id,valid_from,valid_until,route_policy_ref,qualification '
               'FROM spine.case_security_configs WHERE tenant_id=%s AND revision=%s', (tenant, head[0]))
    _require(row is not None and row[4] == 'synthetic_fixture_only')
    return head[0], row


def _assessment(cur, tenant, appeal, config_revision, source_set):
    row = _one(cur, 'SELECT revision,config_revision,concern_status,source_status,valid_from,valid_until,qualification '
               'FROM spine.case_security_assessments WHERE tenant_id=%s AND appeal_id=%s '
               'ORDER BY revision DESC LIMIT 1', (tenant, appeal))
    _require(row is not None and row[1] == config_revision and row[6] == 'synthetic_fixture_only'
             and row[2] in ('ordinary', 'elevated') and row[3] in ('ordinary', 'elevated'))
    assessed = _many(cur, 'SELECT source_kind,source_id,source_revision FROM spine.case_security_assessment_sources '
                     'WHERE tenant_id=%s AND appeal_id=%s AND assessment_revision=%s ORDER BY source_kind,source_id',
                     (tenant, appeal, row[0]))
    _require({(k, _source_uuid(i), r) for k, i, r in assessed} == source_set)
    implicated = _many(cur, 'SELECT graph_release_id,seat_node_id FROM spine.case_security_assessment_implicated_seats '
                       'WHERE tenant_id=%s AND appeal_id=%s AND assessment_revision=%s ORDER BY seat_node_id',
                       (tenant, appeal, row[0]))
    return row, implicated


def _eligibility(cur, tenant, appeal, revision, release, actors, elevated, implicated):
    nodes, parents, chains, backups = _graph(cur, tenant, release)
    jurisdictions = _many(cur, 'SELECT graph_release_id,scope_node_id FROM spine.case_security_jurisdictions '
                          'WHERE tenant_id=%s AND config_revision=%s AND appeal_id=%s ORDER BY scope_node_id',
                          (tenant, revision, appeal), MAX_CONFIG_ROWS)
    _require(jurisdictions and all(r == release and nodes.get(n) in _SCOPE_TYPES for r, n in jurisdictions))
    covered_by = [_walk((n,), parents, nodes) for _, n in jurisdictions]
    rows = _many(cur, 'SELECT graph_release_id,operator_id,seat_node_id,scope_node_id,capacity,backup_for_operator_id '
                 'FROM spine.case_security_seats WHERE tenant_id=%s AND config_revision=%s '
                 'ORDER BY operator_id,seat_node_id,scope_node_id,capacity', (tenant, revision), MAX_CONFIG_ROWS)
    # Validate the entire published membership set, not an inner join that can
    # silently discard a malformed or hypothesis-only membership.
    _require(rows and all(r[0] == release and nodes.get(r[2]) == 'duty_seat'
                         and nodes.get(r[3]) in _SCOPE_TYPES for r in rows))
    _require(all(nodes.get(n) == 'duty_seat' for n in implicated))
    excluded = _walk(implicated, chains, nodes)
    for actor in actors:
        seats = [r for r in rows if _source_uuid(r[1]) == actor]
        _require(seats and not any(r[2] in excluded for r in seats))
        eligible = []
        for row in seats:
            if not all(row[3] in ancestors for ancestors in covered_by):
                continue
            if not elevated or row[4] == 'shield_officer':
                eligible.append(row)
            elif row[4] == 'shield_backup':
                _require(row[5] is not None)
                officers = [o for o in rows if _source_uuid(o[1]) == _source_uuid(row[5])
                            and o[3] == row[3] and o[4] == 'shield_officer']
                if officers and any((o[2], row[2]) in backups for o in officers):
                    eligible.append(row)
        _require(bool(eligible))


def _duty(conn, tenant, appeal):
    duties = responsibility.read_responsibility(conn, tenant_id=tenant, appeal_id=appeal)
    answers = [d for d in duties if d['duty_kind'] == 'answer']
    _require(len(answers) == 1)
    return answers[0]


def _metadata(appeal, state, duty, config, permission):
    owner = duty['owner_operator_id']
    return CaseMetadata(UUID(appeal), state, duty['revision'], duty['phase'],
                        UUID(str(owner)) if owner is not None else None, duty['waiting_since'],
                        duty['clock_policy_ref'] is not None, duty['due_at'], config, permission)


def _run(conn, *, tenant_id, session, appeal_id, destination=None, expected=None):
    tenant, appeal = _uuid(tenant_id), _uuid(appeal_id)
    if destination is not None:
        destination = _uuid(destination)
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant)
    actor = _preauth(conn, tenant, session)
    with conn.transaction():
        fenced = False
        try:
            enter_security_admission(conn, tenant_id=tenant)
            fenced = True
            with conn.cursor() as cur:
                actors = sorted({actor} | ({destination} if destination is not None else set()))
                # Separate statements preserve an explicit global UUID lock order.
                for operator in actors:
                    row = _one(cur, 'SELECT active FROM spine.operators WHERE tenant_id=%s '
                               'AND operator_id=%s FOR SHARE', (tenant, operator))
                    _require(row is not None and row[0] is True)
                identity.operator_for_action(conn, tenant_id=tenant, session=session)
                synthetic = _one(cur, 'SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR SHARE', (tenant,))
                _require(synthetic is not None and synthetic[0] is True)
                config_revision, config = _configuration(cur, tenant)
                intervals = [(config[1], config[2])]
                evidence = []
                for action in (('read', 'route_answer') if destination is not None else ('read',)):
                    evidence.append(grants.admit_explicit_appeal_grant(
                        conn, tenant_id=tenant, session=session, appeal_id=appeal, action=action))
                permission = evidence[0].permission_revision
                _require(all(e.permission_revision == permission for e in evidence))
                intervals.extend((e.valid_from, e.valid_until) for e in evidence)
                if destination is not None:
                    intervals.extend(_destination_intervals(cur, tenant, destination, appeal))
                parent = _one(cur, 'SELECT card_id,state FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s ' +
                              ('FOR UPDATE' if destination is not None else 'FOR SHARE'), (tenant, appeal))
                _require(parent is not None)
                opening = _opening(cur, tenant, appeal)
                _require(parent[0] == opening['anchor_card_id'])
                sources, source_elevated, source_implicated = _source_set(cur, tenant, opening)
                assessment, assessment_implicated = _assessment(cur, tenant, appeal, config_revision, sources)
                _require(all(release == config[0] for release, _ in assessment_implicated))
                intervals.append((assessment[4], assessment[5]))
                _eligibility(cur, tenant, appeal, config_revision, config[0], actors,
                             source_elevated or 'elevated' in assessment[2:4],
                             source_implicated | {n for _, n in assessment_implicated})
                duty = _duty(conn, tenant, appeal)
                _final(conn, tenant, session, actor, intervals)
                if destination is None:
                    return _metadata(appeal, parent[1], duty, config_revision, permission)
                # Only the completely authorized actor sees a CAS conflict.
                if (expected != (duty['revision'], config_revision, permission)
                        or parent[1] not in ('opened', 'routed') or duty['phase'] != 'awaiting_action'):
                    raise CaseConflict()
                next_duty = responsibility.Duty(destination, duty['clock_policy_ref'], duty['due_at'], config[3])
                metadata = responsibility.transition_metadata(
                    kind='routed', expected_revisions={'answer': duty['revision']},
                    duties={'answer': next_duty})
                staging = str(uuid4())
                payload = {'appeal_id': appeal, 'to': destination, '_actor': {'type': 'human', 'ref': actor},
                           'responsibility': metadata}
                if parent[0] is None:
                    payload['scope'] = {'appeal_id': appeal}
                cur.execute("UPDATE spine.appeals SET state='routed',routed_to=%s WHERE tenant_id=%s AND appeal_id=%s",
                            (destination, tenant, appeal))
                cur.execute("INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) "
                            "VALUES(%s,%s,%s,'appeal.routed',%s)",
                            (staging, tenant, parent[0], json.dumps(payload)))
                responsibility.append_responsibility_transition(
                    conn, tenant_id=tenant, appeal_id=appeal, revision_staging_id=staging,
                    kind='routed', expected_revisions={'answer': duty['revision']},
                    duties={'answer': next_duty})
                final_duty = _duty(conn, tenant, appeal)
                result = RouteResult(_metadata(appeal, 'routed', final_duty, config_revision, permission), UUID(staging))
                _final(conn, tenant, session, actor, intervals)
                return result
        except (CaseUnavailable, grants.GrantUnavailable, SourceFenceUnavailable):
            # Keep post-wait authentication precedence even on negative decisions,
            # before this savepoint releases its ordered locks.
            if fenced:
                identity.operator_for_action(conn, tenant_id=tenant, session=session)
            else:
                _preauth(conn, tenant, session)
            raise CaseUnavailable() from None
        except (responsibility.ResponsibilityConflict, responsibility.ResponsibilitySourceError):
            # A storage refusal may itself follow a wait. It grants nothing and
            # rolls back every parent/staging/duty write with this savepoint.
            _final(conn, tenant, session, actor, intervals)
            raise


def read_case_metadata(conn, *, tenant_id, session, appeal_id) -> CaseMetadata:
    """Fresh private authorization; recorded assignment is not current eligibility."""
    return _run(conn, tenant_id=tenant_id, session=session, appeal_id=appeal_id)


def route_answer(conn, *, tenant_id, session, appeal_id, destination_operator_id,
                 expected_answer_revision, expected_config_revision, expected_permission_revision) -> RouteResult:
    """Atomically route existing answer debt; no answer, proof, contact or commit."""
    expected = tuple(map(_expect, (expected_answer_revision, expected_config_revision, expected_permission_revision)))
    return _run(conn, tenant_id=tenant_id, session=session, appeal_id=appeal_id,
                destination=destination_operator_id, expected=expected)
