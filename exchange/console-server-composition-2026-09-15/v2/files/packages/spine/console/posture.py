"""A coherent standing send posture, with causal or explicitly limited attribution.

2026-09-14 candidate correction to the former timestamp/sequence lookup:
0093's clock-first ranking remains historical; standing attribution now
follows the actual episode UUID assigned by the switch's transition guard.
Legacy global pointers remain NULL rather than being guessed from history.
A legacy campus still has its directly guarded current actor/reason row.
This is a display read, never authorization. The fence expression and the
heartbeat's fact-only meaning remain unchanged.
"""
from __future__ import annotations
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict

_FENCE = (
    "COALESCE((SELECT (p.value->>'frozen')::boolean FROM spine.send_policy p "
    "WHERE p.policy_key = 'global_send_freeze'), true) AS frozen_globally, "
    "COALESCE((SELECT f.frozen FROM spine.tenant_send_freeze f "
    "WHERE f.tenant_id = %(t)s), false) AS frozen_for_campus"
)

# One statement snapshot includes both switch state and attribution. Liveness
# is a selected fact alongside the fence, never part of its predicate.
_POSTURE = f"""
WITH fence AS (SELECT {_FENCE})
SELECT fence.frozen_globally, fence.frozen_for_campus, t.last_beat_at,
       f.thrown_by, f.reason, f.updated_at,
       ge.episode_id, ge.actor_ref, ge.reason, ge.at,
       te.episode_id, te.actor_ref, te.reason, te.at
FROM fence
LEFT JOIN spine.tenants t ON t.tenant_id = %(t)s
LEFT JOIN spine.tenant_send_freeze f ON f.tenant_id = %(t)s
LEFT JOIN spine.send_policy p ON p.policy_key = 'global_send_freeze'
LEFT JOIN spine.send_freeze_episodes ge
  ON ge.episode_id = p.current_episode_id AND ge.scope = 'global'
  AND ge.tenant_id IS NULL AND ge.action = 'frozen'
LEFT JOIN spine.send_freeze_episodes te
  ON te.episode_id = f.current_episode_id AND te.scope = 'tenant'
  AND te.tenant_id = f.tenant_id AND te.action = 'frozen'
  AND te.actor_ref = f.thrown_by AND te.reason = f.reason
"""


class SendPosture(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sends_open: bool
    frozen_globally: bool
    frozen_for_campus: bool
    thrown_by: str | None = None
    reason: str | None = None
    at: datetime | None = None
    scope: Literal["global", "tenant"] | None = None
    last_beat_at: datetime | None = None
    # None when open. Unavailable is a limit on attribution, never a claim
    # that no episode was recorded. Campus_record names current row evidence
    # without claiming a proved historical episode identity.
    attribution_source: Literal["episode", "campus_record", "unavailable"] | None = None


def read_send_posture(conn, *, tenant_id: str) -> SendPosture:
    with conn.cursor() as cur:
        cur.execute(_POSTURE, {"t": tenant_id})
        row = cur.fetchone()
    global_frozen, campus_frozen, beat = row[:3]
    result = SendPosture(sends_open=not global_frozen and not campus_frozen,
        frozen_globally=global_frozen, frozen_for_campus=campus_frozen,
        last_beat_at=beat)
    if result.sends_open:
        return result
    scope = "global" if global_frozen else "tenant"
    episode = row[6:10] if global_frozen else row[10:14]
    if episode[0] is not None:
        source = "episode"
        actor, reason, at = episode[1:]
    elif not global_frozen and row[3] is not None:
        source = "campus_record"
        actor, reason, at = row[3:6]
    else:
        source = "unavailable"
        actor = reason = at = None
    return result.model_copy(update=dict(scope=scope, thrown_by=actor,
        reason=reason, at=at, attribution_source=source))
