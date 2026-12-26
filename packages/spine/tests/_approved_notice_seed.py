"""Shared test helper: a signed notice that has honestly ended on a card, for
a correction that names harmed people to correct."""
from __future__ import annotations

import json

_RELEASE = "approved-notice-seed-graph/v1"


def seed_approved_notice_cur(cur, tenant_id: str, card_id: str, *,
                             audience_idx: int = 0) -> str:
    """Seed one resolved notice with its approval and that approval's
    snapshot; return its `notice_id`. An audience slot the test already seated
    keeps its status; a new one is `served`. Nobody is on the snapshot and no
    delivery row exists, so the notice holds nothing on the card."""
    cur.execute(
        "INSERT INTO spine.releases (release_id, kind, ratified_by, "
        "ratified_at, note) VALUES (%s, 'graph', 'fixture', '2026-08-01', "
        "'approved notice fixture') ON CONFLICT (release_id) DO NOTHING",
        (_RELEASE,))
    cur.execute(
        "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
        "criteria_version, graph_release_ref, memberships_digest, "
        "threshold_versions, recipient_count) "
        "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', 0) "
        "RETURNING snapshot_id::text",
        (tenant_id, card_id, _RELEASE, b"\x00" * 32))
    snapshot = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
        "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera', "
        "'the guidance a correction corrects', '\\x00'::bytea, %s::jsonb) "
        "RETURNING approval_id",
        (tenant_id, card_id, json.dumps({"snapshot_id": snapshot})))
    approval = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, "
        "status) VALUES (%s, %s, %s, 'served') ON CONFLICT DO NOTHING",
        (tenant_id, card_id, audience_idx))
    cur.execute(
        "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
        "owner_ref, approval_id) VALUES (%s, %s, %s, 'notice_resolved', "
        "'ops-lead', %s) RETURNING notice_id::text",
        (tenant_id, card_id, audience_idx, approval))
    return cur.fetchone()[0]
