"""Q-25 (ruled card 7): the ONE lawful way to throw the kill switch.

The fence READS the freeze rows; until now nothing wrote them but bare
SQL — the gravest control in the system carried no name. `set_freeze`
is the writer: it flips the state AND appends the episode (actor,
reason, moment) in one transaction. The episode log is INSERT-only
(0083) — unfreezing is a new episode, never an erasure.
"""
from __future__ import annotations
import json


def set_freeze(conn, *, actor_ref: str, reason: str, frozen: bool,
               tenant_id: str | None = None) -> None:
    """Throw or lift a send freeze, attributably. Global when
    `tenant_id` is None. Refuses an unnamed actor or an empty reason —
    'a named human always in the loop' applies most exactly here."""
    if not actor_ref or not reason:
        raise ValueError("a freeze needs a named human and a reason — "
                         "the gravest switch is never anonymous")
    with conn.transaction(), conn.cursor() as cur:
        if tenant_id is None:
            cur.execute(
                "UPDATE spine.send_policy SET value = %s, "
                "version = version + 1, updated_at = now() "
                "WHERE policy_key = 'global_send_freeze'",
                (json.dumps({"frozen": frozen}),))
            cur.execute(
                "INSERT INTO spine.send_freeze_episodes (scope, tenant_id,"
                " action, actor_ref, reason) VALUES ('global', NULL, %s,"
                " %s, %s)",
                ("frozen" if frozen else "unfrozen", actor_ref, reason))
        else:
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                " reason) VALUES (%s, %s, %s) ON CONFLICT (tenant_id) DO "
                "UPDATE SET frozen = EXCLUDED.frozen, reason = "
                "EXCLUDED.reason, version = spine.tenant_send_freeze"
                ".version + 1, updated_at = now()",
                (tenant_id, frozen, reason))
            cur.execute(
                "INSERT INTO spine.send_freeze_episodes (scope, tenant_id,"
                " action, actor_ref, reason) VALUES ('tenant', %s, %s, %s,"
                " %s)",
                (tenant_id, "frozen" if frozen else "unfrozen", actor_ref,
                 reason))
