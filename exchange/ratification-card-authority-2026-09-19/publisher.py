"""Privileged authority publication, not an appointment or an acting API.

The separately seated configuration writer supplies real issuer/evidence
references. Ordinary app privileges cannot call this into a successful write.
Results remain pending until the caller's actual typed owner commits.
"""
from dataclasses import dataclass
from datetime import datetime
import re
from uuid import UUID

from appeal_security_fence import enter_security_admission
from packages.spine.tenancy import assert_tenant_transaction


MAX_ASSIGNMENTS = 512
_SCOPE_TYPES = frozenset(('campus', 'site_zone', 'building', 'floor_zone', 'space',
    'entrance', 'route', 'route_segment', 'outdoor_area', 'mobility_area', 'asset',
    'asset_system', 'utility_segment', 'service', 'org_unit', 'response_team',
    'external_maintainer'))


class AuthorityPublicationRefused(ValueError):
    """Internal refusal, not product wording or a statement about prior acts."""


def _require(condition):
    if not condition:
        raise AuthorityPublicationRefused('Authority publication refused.')


@dataclass(frozen=True, slots=True, repr=False)
class Assignment:
    operator_id: UUID
    seat_node_id: str
    scope_kind: str
    scope_node_id: str | None
    capacity: str
    backup_for_operator_id: UUID | None = None

    def __post_init__(self):
        _require(type(self.operator_id) is UUID)
        _require(type(self.seat_node_id) is str and bool(self.seat_node_id))
        _require(type(self.scope_kind) is str and self.scope_kind in ('node', 'campus_wide'))
        _require((self.scope_kind == 'node' and type(self.scope_node_id) is str and bool(self.scope_node_id))
                 or (self.scope_kind == 'campus_wide' and self.scope_node_id is None))
        _require(type(self.capacity) is str and self.capacity in ('ordinary', 'shield_officer', 'shield_backup'))
        _require((self.capacity == 'shield_backup' and type(self.backup_for_operator_id) is UUID
                  and self.backup_for_operator_id != self.operator_id)
                 or (self.capacity != 'shield_backup' and self.backup_for_operator_id is None))


def publish_revision(conn, *, tenant_id: UUID, expected_revision: int,
                     graph_release_id: str, valid_from: datetime,
                     valid_until: datetime | None, issuer_ref: str,
                     evidence_ref: str, assignments: tuple[Assignment, ...]) -> int:
    """Publish one complete revision inside an already owned transaction.

    Enter before directory/head/graph locks. Exclusive source admission keeps
    graph validation stable, while the table hooks preserve admission mode.
    No issuer authority is inferred from the supplied strings. The connection's
    separately granted configuration privilege is required; no role is adopted.
    An empty successor deliberately revokes every assignment. Every consumer
    must use the current head and independently evaluate card/scope/shield.
    """
    _require(type(tenant_id) is UUID)
    _require(type(expected_revision) is int and 0 <= expected_revision < 2**63-1)
    _require(type(graph_release_id) is str and bool(graph_release_id))
    _require(type(valid_from) is datetime and valid_from.tzinfo is not None
             and valid_from.utcoffset() is not None)
    _require(valid_until is None or (type(valid_until) is datetime
             and valid_until.tzinfo is not None and valid_until.utcoffset() is not None
             and valid_until > valid_from))
    for ref in (issuer_ref, evidence_ref):
        _require(type(ref) is str and re.fullmatch(r'[!-~]{1,200}', ref) is not None)
    _require(type(assignments) is tuple and len(assignments) <= MAX_ASSIGNMENTS)
    for item in assignments:
        _require(type(item) is Assignment)
        item.__post_init__()
    _require(len(set(assignments)) == len(assignments))
    ordered = sorted(assignments, key=lambda a: (str(a.operator_id), a.seat_node_id,
        a.scope_kind, a.scope_node_id or '', a.capacity, str(a.backup_for_operator_id or '')))
    operators = sorted({a.operator_id for a in ordered}
                       | {a.backup_for_operator_id for a in ordered if a.backup_for_operator_id}, key=str)
    tenant, revision = str(tenant_id), expected_revision+1
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant)
    with conn.transaction():
        enter_security_admission(conn, tenant_id=tenant)
        with conn.cursor() as cur:
            # All participating stable identities precede the mutable head.
            for operator in operators:
                cur.execute('SELECT active FROM spine.operators WHERE tenant_id=%s '
                            'AND operator_id=%s FOR SHARE', (tenant, operator))
                row = cur.fetchone()
                _require(row is not None and row[0] is True)
            # Structural initialization is within this privileged publication;
            # the fence itself is never silently bootstrapped here.
            cur.execute('INSERT INTO spine.ratification_authority_heads(tenant_id) '
                        'VALUES(%s) ON CONFLICT DO NOTHING', (tenant,))
            cur.execute('SELECT revision FROM spine.ratification_authority_heads '
                        'WHERE tenant_id=%s FOR UPDATE', (tenant,))
            row = cur.fetchone()
            _require(row is not None and row[0] == expected_revision)
            cur.execute('SELECT release_id FROM graph.releases WHERE tenant_id=%s '
                        'ORDER BY ratified_at DESC,release_id DESC LIMIT 1', (tenant,))
            row = cur.fetchone()
            _require(row is not None and row[0] == graph_release_id)
            node_ids = sorted({a.seat_node_id for a in ordered}
                              | {a.scope_node_id for a in ordered if a.scope_node_id is not None})
            cur.execute('SELECT node_id,node_type FROM graph.nodes WHERE tenant_id=%s '
                        'AND release_id=%s AND node_id=ANY(%s::text[]) ORDER BY node_id',
                        (tenant, graph_release_id, node_ids))
            nodes = dict(cur.fetchall())
            _require(set(nodes) == set(node_ids))
            _require(all(nodes[a.seat_node_id] == 'duty_seat'
                         and (a.scope_kind == 'campus_wide' or nodes[a.scope_node_id] in _SCOPE_TYPES)
                         for a in ordered))
            # Named mappings are explicit permissions; the current graph also
            # needs the corresponding backup relationship. Neither replaces the other.
            for backup in (a for a in ordered if a.capacity == 'shield_backup'):
                officers = [a for a in ordered if a.capacity == 'shield_officer'
                    and a.operator_id == backup.backup_for_operator_id
                    and (a.scope_kind, a.scope_node_id) == (backup.scope_kind, backup.scope_node_id)]
                _require(bool(officers))
                cur.execute("SELECT src_node FROM graph.edges WHERE tenant_id=%s AND release_id=%s "
                            "AND edge_type='backup_to' AND dst_node=%s AND src_node=ANY(%s::text[])",
                            (tenant, graph_release_id, backup.seat_node_id, [a.seat_node_id for a in officers]))
                _require(bool(cur.fetchall()))
            cur.execute('INSERT INTO spine.ratification_authority_revisions '
                        '(tenant_id,revision,graph_release_id,valid_from,valid_until,issuer_ref,evidence_ref) '
                        'VALUES(%s,%s,%s,%s,%s,%s,%s)',
                        (tenant, revision, graph_release_id, valid_from, valid_until, issuer_ref, evidence_ref))
            for number, a in enumerate(ordered, 1):
                cur.execute('INSERT INTO spine.ratification_authority_seats '
                    '(tenant_id,revision,assignment_id,graph_release_id,operator_id,action,seat_node_id,'
                    'scope_kind,scope_node_id,capacity,backup_for_operator_id) '
                    "VALUES(%s,%s,%s,%s,%s,'operator_ratify',%s,%s,%s,%s,%s)",
                    (tenant, revision, number, graph_release_id, a.operator_id, a.seat_node_id,
                     a.scope_kind, a.scope_node_id, a.capacity, a.backup_for_operator_id))
            cur.execute('UPDATE spine.ratification_authority_heads SET revision=%s '
                        'WHERE tenant_id=%s AND revision=%s RETURNING revision',
                        (revision, tenant, expected_revision))
            row = cur.fetchone()
            _require(row is not None and row[0] == revision)
            return row[0]
