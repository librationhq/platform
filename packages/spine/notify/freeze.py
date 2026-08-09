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
    kinder error, never the only one).

    **THIS IS AN ACT, NOT A SETTING, AND IT IS NOT IDEMPOTENT.** Since
    the fourth Q-25 door, 0083 REFUSES BY NAME a write that puts a
    switch where it already is ('this switch is already where you are
    putting it') rather than passing it over and dropping the reason you
    gave with it. A caller that wants a STATE — a fixture seating the
    world, a console offering a toggle — reads the switch first and calls
    this only when it has to move; a caller that means an ACT calls it
    and lets the refusal be heard. The fence's reading is the reading
    that counts when there is no row: a missing campus row is NOT FROZEN,
    a missing platform row is FROZEN (send.py's two COALESCEs).
    **AND SINCE THE FIFTH DOOR THAT COVERS AN ARRIVAL TOO**: calling this
    with `frozen=False` on a campus that has no row yet is refused by the
    same sentence, because the fence already reads that campus as open —
    a first row seated OPEN is a non-act wearing an INSERT. A campus's
    first row lands only on its first throw. The platform row cannot be
    absent at all any more (0083 refuses its DELETE, TRUNCATE and
    re-key), so `tenant_id=None` is always an UPDATE."""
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
                # here would report a freeze that was never thrown. Since
                # the fifth door this is a belt against a database BELOW
                # 0083 — from 0083 on, the row's absence cannot be made.
                raise RuntimeError(
                    f"the global_send_freeze row is missing (rows touched: "
                    f"{cur.rowcount}) — the switch was NOT thrown")
        else:
            # the conflict arm sets `frozen` and NOTHING ELSE: 0083's
            # BEFORE seat ASSIGNS thrown_by/reason from the GUCs, so
            # `DO UPDATE SET thrown_by = EXCLUDED.thrown_by` was a second
            # author writing the same fact one statement earlier — inert
            # on a good day and a disagreement waiting to happen on any
            # other. One writer per fact.
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                " thrown_by, reason) VALUES (%s, %s, %s, %s) ON CONFLICT "
                "(tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen",
                (tenant_id, frozen, actor_ref, reason))
