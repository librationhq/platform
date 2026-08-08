"""Q-25 (ruled card 7): the ONE lawful way to throw the kill switch.

The fence READS the freeze rows; until now nothing wrote them but bare
SQL — the gravest control in the system carried no name. `set_freeze`
declares the named human to the schema (`app.freeze_actor` /
`app.freeze_reason`, LOCAL to this transaction) and flips the state;
**0083's triggers write the episode**, which is why this file no longer
does. That is the difference between a claim and a bind: the episode is
not written because this function remembered to, it is written because
the flip cannot happen otherwise. The log is INSERT-only (0083) —
unfreezing is a new episode, never an erasure.
"""
from __future__ import annotations
import json


def set_freeze(conn, *, actor_ref: str, reason: str, frozen: bool,
               tenant_id: str | None = None) -> None:
    """Throw or lift a send freeze, attributably. Global when
    `tenant_id` is None. Refuses an unnamed actor or an empty reason —
    'a named human always in the loop' applies most exactly here, and
    since 0083 the schema refuses it too (this check is the earlier,
    kinder error, never the only one)."""
    if not actor_ref or not reason:
        raise ValueError("a freeze needs a named human and a reason — "
                         "the gravest switch is never anonymous")
    with conn.transaction(), conn.cursor() as cur:
        # LOCAL: the name governs this flip and dies with the
        # transaction, so the next statement on this connection cannot
        # ride a name it never gave.
        cur.execute("SELECT set_config('app.freeze_actor', %s, true),"
                    " set_config('app.freeze_reason', %s, true)",
                    (actor_ref, reason))
        if tenant_id is None:
            # version/updated_at are 0068's `send_policy_bump` trigger's
            # to write on both tables — a writer that also wrote them was
            # a second author of one fact.
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'global_send_freeze'",
                (json.dumps({"frozen": frozen}),))
            if cur.rowcount != 1:
                # the ratified row (0067) is missing: the fence reads it
                # to decide whether bytes may move, so a silent no-op
                # here would report a freeze that was never thrown.
                raise RuntimeError(
                    f"the global_send_freeze row is missing (rows touched: "
                    f"{cur.rowcount}) — the switch was NOT thrown")
        else:
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                " thrown_by, reason) VALUES (%s, %s, %s, %s) ON CONFLICT "
                "(tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen, "
                "thrown_by = EXCLUDED.thrown_by, reason = EXCLUDED.reason",
                (tenant_id, frozen, actor_ref, reason))
