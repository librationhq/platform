"""Private metadata-only graph/source closure, never an authorization decision.

Caller owns a clean actual typed tenant transaction and source admission before
any domain locks/reads. These helpers do not acquire authority, open an owner,
read raw report/model prose, or certify a model/assessment. source_closure uses
and expands six fresh caller-local sets of canonical UUID strings. Its false
raised-concern observation is not a qualified negative concern determination.
"""
from __future__ import annotations

from uuid import UUID

# Exact predecessor ceilings; overflow refuses, never truncates a decision.
MAX_SOURCES = 512
MAX_GRAPH_NODES = 4096
MAX_GRAPH_EDGES = 8192
SOURCE_KINDS = frozenset(('report', 'receipt', 'card', 'dek', 'ai_run', 'notice'))


class ContextUnavailable(ValueError):
    def __init__(self):
        super().__init__('Current source context is unavailable.')


def _uuid(value):
    if not isinstance(value, (str, UUID)):
        raise ValueError('A UUID reference is required.')
    return str(UUID(str(value)))


def _source_uuid(value):
    try:
        return _uuid(value)
    except (TypeError, ValueError, AttributeError):
        raise ContextUnavailable() from None


def _require(condition):
    if not condition:
        raise ContextUnavailable()


def _one(cur, statement, params):
    cur.execute(statement, params)
    return cur.fetchone()


def _many(cur, statement, params, ceiling=MAX_SOURCES):
    cur.execute(statement + ' LIMIT %s', (*params, ceiling + 1))
    rows = cur.fetchall()
    _require(len(rows) <= ceiling)
    return rows


def graph(cur, tenant, configured_release):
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


def walk(roots, adjacency, known):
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


def source_closure(cur, tenant, ids):
    """Expand actual retained/current metadata; mutate only caller scratch sets.

    Return (current_version_set, elevated, implicated). No-run contexts can be
    structurally complete; neither that fact nor an empty implicated set grants
    ordinary-condition admission. A bare card lacks required report coverage.
    """
    _require(type(ids) is dict and set(ids) == SOURCE_KINDS
             and all(type(v) is set for v in ids.values()))
    _require(sum(map(len, ids.values())) <= MAX_SOURCES and bool(ids['card'] or ids['report']))
    _require(all(type(v) is str and _source_uuid(v) == v for values in ids.values() for v in values))
    elevated, implicated = False, set()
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
                # The caller separately establishes the applicable concern determination.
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
