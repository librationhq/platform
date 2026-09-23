"""Internal retained pass evidence; not card authority or model qualification.

Every result is pending its caller's actual owner commit. No provider, raw
report read/copy, current-clearance cache, role adoption or autonomous retry.
"""
from dataclasses import dataclass
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb
from appeal_security_fence import enter_security_admission
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt
from packages.spine.understand.prompts import CapturedInputs, NAMEABLE

STEPS = frozenset(('u1', 'u2', 'u3', 'u4', 'u5', 'u6', 'u7', 'u8'))
LITERALS = frozenset(('understand.pipeline_completed', 'understand.pipeline_degraded'))
ACTOR = {'type': 'system_job', 'ref': 'understand.pipeline'}


class PassBasisUnavailable(ValueError):
    """Internal structural refusal, never a safety determination."""


def _require(value):
    if not value:
        raise PassBasisUnavailable('Understanding pass basis is unavailable.')


@dataclass(frozen=True, slots=True, repr=False)
class PassHandle:
    tenant_id: UUID
    card_id: UUID
    pass_id: UUID
    generation: int

    def __post_init__(self):
        _require(all(type(v) is UUID for v in (self.tenant_id, self.card_id, self.pass_id)))
        _require(type(self.generation) is int and 0 < self.generation < 2**63)


@dataclass(frozen=True, slots=True, repr=False)
class PendingConclusion:
    staging_id: UUID
    current: bool
    source_status: str


@dataclass(frozen=True, slots=True, repr=False)
class CurrentPassBasis:
    status: str
    handle: PassHandle | None = None
    staging_id: UUID | None = None
    run_refs: tuple[tuple[str, UUID], ...] = ()
    route: str | None = None
    receipt_status: str | None = None
    literal: str | None = None


def _metadata(captured):
    _require(type(captured) is CapturedInputs)
    captured.__post_init__()
    for values in (captured.reports, captured.receipt_links, captured.ancestor_deks,
                   captured.source_versions):
        for value in values:
            value.__post_init__()
    return {
        'reports': [[str(r.report_id), str(r.origin_card_id),
                     None if r.intake_receipt_id is None else str(r.intake_receipt_id)]
                    for r in captured.reports],
        'versions': [[v.source_kind, str(v.source_id), v.revision, v.live]
                     for v in captured.source_versions],
        'ancestry': [[str(a), str(b)] for a, b in captured.report_ancestry],
        'receipts': [[str(r.receipt_id), str(r.report_id), str(r.original_card_id)]
                     for r in captured.receipt_links],
        'cards': [str(c) for c in captured.ancestor_cards],
        'deks': [[str(d.dek_id), str(d.card_id)] for d in captured.ancestor_deks],
        'graph_release': captured.graph_release,
        'graph_nodes': [n for n, _ in captured.graph_nodes],
        'taxonomy_release': captured.taxonomy_release,
        'taxonomy_leaves': [n for n, _ in captured.taxonomy_leaves],
    }


def _admit(conn, tenant, card):
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, str(tenant))
    enter_security_admission(conn, tenant_id=tenant)
    row = conn.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s '
                       'FOR UPDATE', (tenant, card)).fetchone()
    _require(row == (card,))


def _pass(conn, handle):
    _require(type(handle) is PassHandle)
    handle.__post_init__()
    row = conn.execute('SELECT generation,capture_id,basis FROM spine.understanding_passes '
        'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s FOR SHARE',
        (handle.tenant_id, handle.card_id, handle.pass_id)).fetchone()
    _require(row is not None and row[0] == handle.generation)
    return row[2]


def _head(conn, tenant, card):
    return conn.execute('SELECT generation,pass_id FROM spine.understanding_pass_heads '
        'WHERE tenant_id=%s AND card_id=%s FOR UPDATE', (tenant, card)).fetchone()


def begin_pass(conn, *, tenant_id, card_id, captured):
    """Start inside the actual short owner; caller commits before providers.

    None is an explicitly unavailable capture, never an empty successful one.
    The committed head advances even when that start cannot produce a basis.
    """
    _require(type(tenant_id) is UUID and type(card_id) is UUID)
    basis = None
    capture_id = None
    if captured is not None:
        basis = _metadata(captured)
        _require((captured.tenant_id, captured.card_id) == (tenant_id, card_id))
        capture_id = captured.capture_id
    _admit(conn, tenant_id, card_id)
    with conn.transaction():
        conn.execute('INSERT INTO spine.understanding_pass_heads(tenant_id,card_id) '
                     'VALUES(%s,%s) ON CONFLICT DO NOTHING', (tenant_id, card_id))
        head = _head(conn, tenant_id, card_id)
        handle = PassHandle(tenant_id, card_id, uuid4(), head[0]+1)
        conn.execute('INSERT INTO spine.understanding_passes '
            '(tenant_id,card_id,pass_id,generation,capture_id,basis) VALUES(%s,%s,%s,%s,%s,%s)',
            (tenant_id, card_id, handle.pass_id, handle.generation, capture_id,
             None if basis is None else Jsonb(basis)))
        row = conn.execute('UPDATE spine.understanding_pass_heads SET generation=%s,pass_id=%s '
            'WHERE tenant_id=%s AND card_id=%s AND generation=%s RETURNING generation',
            (handle.generation, handle.pass_id, tenant_id, card_id, head[0])).fetchone()
        _require(row == (handle.generation,))
    return handle


def assert_current_effect(conn, *, pass_handle):
    """False on supersession; does not erase observations or grant authority."""
    _require(type(pass_handle) is PassHandle)
    _admit(conn, pass_handle.tenant_id, pass_handle.card_id)
    head = _head(conn, pass_handle.tenant_id, pass_handle.card_id)
    _pass(conn, pass_handle)
    return head == (pass_handle.generation, pass_handle.pass_id)


def _rows(conn, sql, args, maximum):
    rows = conn.execute(sql+' LIMIT %s', (*args, maximum+1)).fetchall()
    _require(len(rows) <= maximum)
    return rows


def _current_metadata(conn, tenant, card, original):
    """Metadata only; never select report prose, labels or model output."""
    # Nonblocking global lock after tenant admission. 55P03 MUST propagate
    # through the enclosing owner; no catch/savepoint/retry holds admission X.
    release = original['taxonomy_release']
    row = conn.execute('SELECT release_id FROM spine.releases WHERE release_id=%s '
        "AND kind='taxonomy' FOR UPDATE NOWAIT", (release,)).fetchone()
    _require(row == (release,))
    leaves = _rows(conn, 'SELECT leaf FROM spine.taxonomy_leaves '
                   'WHERE release_id=%s ORDER BY leaf', (release,), 4096)
    reports = _rows(conn, 'SELECT report_id,origin_card_id,intake_receipt_id FROM spine.reports '
        'WHERE tenant_id=%s AND card_id=%s ORDER BY received_at,report_id', (tenant, card), 512)
    _require(bool(reports) and all(r[1] is not None for r in reports))
    ids = sorted((r[0] for r in reports), key=str)
    ancestry = _rows(conn, 'SELECT report_id,card_id FROM spine.report_card_ancestry '
        'WHERE tenant_id=%s AND report_id=ANY(%s::uuid[]) ORDER BY report_id,card_id',
        (tenant, ids), 4096)
    cards = sorted({card} | {r[1] for r in reports} | {r[1] for r in ancestry}, key=str)
    _require(len(cards) <= 512)
    _require(all((r[0], card) in ancestry and (r[0], r[1]) in ancestry for r in reports))
    found = _rows(conn, 'SELECT card_id FROM spine.cards WHERE tenant_id=%s '
                  'AND card_id=ANY(%s::uuid[]) ORDER BY card_id', (tenant, cards), 512)
    _require({r[0] for r in found} == set(cards))
    deks = _rows(conn, 'SELECT dek_id,card_id,shredded_at FROM spine.dek_registry '
        'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY dek_id', (tenant, cards), 512)
    _require(all(r[2] is None for r in deks))
    receipt_ids = sorted({r[2] for r in reports if r[2] is not None}, key=str)
    receipts = _rows(conn, 'SELECT receipt_id,report_id,original_card_id,comparison_available '
        'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=ANY(%s::uuid[]) '
        'ORDER BY receipt_id', (tenant, receipt_ids), 512)
    _require({r[0] for r in receipts} == set(receipt_ids) and all(r[3] is True for r in receipts))
    by_receipt = {r[0]: r for r in receipts}
    _require(all(r[2] is None or by_receipt[r[2]][1:3] == (r[0], r[1]) for r in reports))
    versions = []
    for kind, keys in (('report', ids), ('receipt', receipt_ids),
                       ('dek', sorted((r[0] for r in deks), key=str))):
        rows = _rows(conn, 'SELECT source_id,revision,live FROM spine.case_security_source_versions '
            'WHERE tenant_id=%s AND source_kind=%s AND source_id=ANY(%s::uuid[]) '
            'ORDER BY source_id', (tenant, kind, keys), 512)
        _require({r[0] for r in rows} == set(keys) and all(r[2] is True for r in rows))
        versions.extend([kind, str(i), v, live] for i, v, live in rows)
    _require(len(versions) <= 512)
    row = conn.execute('SELECT release_id FROM graph.releases WHERE tenant_id=%s '
        'ORDER BY ratified_at DESC,release_id DESC LIMIT 1', (tenant,)).fetchone()
    graph = row[0] if row else None
    nodes = [] if graph is None else _rows(conn, 'SELECT node_id FROM graph.nodes '
        'WHERE tenant_id=%s AND release_id=%s AND node_type=ANY(%s) ORDER BY node_id',
        (tenant, graph, sorted(NAMEABLE)), 4096)
    return {'reports': [[str(a), str(b), None if c is None else str(c)] for a, b, c in reports],
        'versions': versions, 'ancestry': [[str(a), str(b)] for a, b in ancestry],
        'receipts': [[str(a), str(b), str(c)] for a, b, c, _ in receipts],
        'cards': [str(c) for c in cards], 'deks': [[str(a), str(b)] for a, b, _ in deks],
        'graph_release': graph, 'graph_nodes': [r[0] for r in nodes],
        'taxonomy_release': release, 'taxonomy_leaves': [r[0] for r in leaves]}


def _source_status(conn, handle, basis):
    if basis is None:
        return 'unavailable'
    try:
        now = _current_metadata(conn, handle.tenant_id, handle.card_id, basis)
    except PassBasisUnavailable:
        return 'unavailable'
    return 'current' if now == basis else 'stale'


def _run_map(conn, handle, refs):
    _require(type(refs) is dict and len(refs) <= 8)
    _require(all(type(k) is str and k in STEPS and type(v) is UUID for k, v in refs.items()))
    _require(len(set(refs.values())) == len(refs))
    rows = conn.execute('SELECT step,run_id FROM spine.ai_runs WHERE tenant_id=%s '
        'AND card_id=%s AND understanding_pass_id=%s AND run_id=ANY(%s::uuid[]) ORDER BY step',
        (handle.tenant_id, handle.card_id, handle.pass_id, list(refs.values()))).fetchall()
    _require(dict(rows) == refs and len(rows) == len(refs))
    return {step: str(refs[step]) for step in sorted(refs)}


def _same_existing_payload(conn, handle, staging, literal, payload):
    raw = conn.execute('SELECT card_id,literal,payload,folded FROM spine.event_staging '
        'WHERE tenant_id=%s AND staging_id=%s FOR SHARE', (handle.tenant_id, staging)).fetchone()
    outcome = conn.execute('SELECT event_id,quarantine_id FROM spine.event_staging_outcomes '
        'WHERE tenant_id=%s AND staging_id=%s', (handle.tenant_id, staging)).fetchone()
    if outcome is None:
        return raw == (handle.card_id, literal, payload, False)
    if outcome[0] is None or outcome[1] is not None:
        return False
    event = conn.execute('SELECT card_id,literal,payload,actor_type,actor_ref FROM spine.events '
        'WHERE tenant_id=%s AND event_id=%s AND fold_staging_id=%s',
        (handle.tenant_id, outcome[0], staging)).fetchone()
    expected = {k: v for k, v in payload.items() if k != '_actor'}
    return event == (handle.card_id, literal, expected, ACTOR['type'], ACTOR['ref'])


def finish_pass(conn, *, pass_handle, run_refs, literal, payload, route, conclusion_id):
    """Own the actual conclusion INSERT; caller owns commit and card effects.

    Current-source comparison may throw 55P03; unwind the whole short owner.
    Retrying finalization must retain this pass/map/conclusion ID, no providers.
    """
    _require(type(pass_handle) is PassHandle and type(conclusion_id) is UUID)
    _require(type(literal) is str and literal in LITERALS and route in ('continue', 'triage_review'))
    _require(type(payload) is dict and payload.get('_actor') == ACTOR)
    _require(type(payload.get('needs_operator')) is bool and payload['needs_operator'] == (route == 'triage_review'))
    current = assert_current_effect(conn, pass_handle=pass_handle)
    basis = _pass(conn, pass_handle)
    refs = _run_map(conn, pass_handle, run_refs)
    if basis is None:
        _require(not refs and literal == 'understand.pipeline_degraded' and route == 'triage_review'
                 and type(payload.get('build_failed')) is str and bool(payload['build_failed']))
    # Error landing preserves the real history without claiming fresh input
    # qualification. It must remain possible after taxonomy NOWAIT refusal.
    human_error = (literal == 'understand.pipeline_degraded' and route == 'triage_review'
                   and type(payload.get('build_failed')) is str and bool(payload['build_failed']))
    source_status = 'unavailable' if human_error else _source_status(conn, pass_handle, basis)
    prior = conn.execute('SELECT staging_id,literal,run_refs,route FROM spine.understanding_pass_conclusions '
        'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
        (pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id)).fetchone()
    if prior is not None:
        _require(prior == (conclusion_id, literal, refs, route)
                 and _same_existing_payload(conn, pass_handle, conclusion_id, literal, payload))
        return PendingConclusion(conclusion_id, current, source_status)
    with conn.transaction():
        row = conn.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
            'VALUES(%s,%s,%s,%s,%s) RETURNING staging_id,staging_seq',
            (conclusion_id, pass_handle.tenant_id, pass_handle.card_id, literal, Jsonb(payload))).fetchone()
        _require(row[0] == conclusion_id)
        conn.execute('INSERT INTO spine.understanding_pass_conclusions '
            '(tenant_id,card_id,pass_id,staging_id,staging_seq,literal,run_refs,route) '
            'VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
            (pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id, row[0], row[1],
             literal, Jsonb(refs), route))
    return PendingConclusion(row[0], current, source_status)


def read_current_pass_basis(conn, *, tenant_id, card_id):
    _require(type(tenant_id) is UUID and type(card_id) is UUID)
    _admit(conn, tenant_id, card_id)
    head = _head(conn, tenant_id, card_id)
    if head is None or head[0] == 0:
        return CurrentPassBasis('unavailable')
    handle = PassHandle(tenant_id, card_id, head[1], head[0])
    basis = _pass(conn, handle)
    row = conn.execute('SELECT staging_id,staging_seq,literal,run_refs,route '
        'FROM spine.understanding_pass_conclusions WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
        (tenant_id, card_id, handle.pass_id)).fetchone()
    if row is None:
        return CurrentPassBasis('incomplete', handle)
    staging, sequence, literal, encoded, route = row
    refs = {k: UUID(v) for k, v in encoded.items()}
    _run_map(conn, handle, refs)
    status = _source_status(conn, handle, basis)
    # Publication/erasure serialize on original raw then exact quarantine, as
    # in the existing receipt reader. No chain-state lock or publisher call.
    raw = conn.execute('SELECT staging_id,staging_seq,card_id,literal FROM spine.event_staging '
        'WHERE tenant_id=%s AND staging_id=%s FOR SHARE', (tenant_id, staging)).fetchone()
    if raw is not None and raw != (staging, sequence, card_id, literal):
        return CurrentPassBasis('unavailable', handle)
    q = conn.execute('SELECT quarantine_id FROM spine.event_staging_outcomes '
        'WHERE tenant_id=%s AND staging_id=%s', (tenant_id, staging)).fetchone()
    if q is not None and q[0] is not None:
        conn.execute('SELECT quarantine_id FROM spine.staging_quarantine '
            'WHERE tenant_id=%s AND quarantine_id=%s AND fold_staging_id=%s FOR SHARE',
            (tenant_id, q[0], staging)).fetchone()
    receipt = resolve_fold_receipt(conn, tenant_id=str(tenant_id), binding=FoldBinding(
        staging_id=str(staging), card_id=str(card_id), literal=literal, actor=ACTOR))
    if receipt['status'] not in ('pending', 'sealed'):
        status = 'unavailable'
    return CurrentPassBasis(status, handle, staging, tuple(sorted(refs.items())), route, receipt['status'], literal)
