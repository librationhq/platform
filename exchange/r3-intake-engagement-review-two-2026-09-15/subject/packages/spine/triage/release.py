"""The overlay's HUMAN release — ruling ④'s second half (M5a, THE
THIRTEENTH COUNCIL, 2026-08-27: "Auto-attempt, human handoff").

§5.8's handoff sub-machine has carried `overlay_handoff_confirmed` in the
statespec since 0002's vocabulary — *"acknowledged — seals
redirect.handoff_confirmed{by}; the hold releases"* — and NOTHING
performed it: no emergency card in this platform's history has ever been
able to reach a terminal, because `OVERLAY_LIVE` (and 0003's I2 CHECK,
the store's own wall) blocks every terminal while the overlay is
`engaged` or `contact_attempted`, and no writer ever moved the axis past
`engaged`. The machine's half (the deflection genuinely rendered →
`contact_attempted`) lives in `api/app.py::deflection_rendered`; THIS is
the human's half: a NAMED operator confirms the person was handed off to
the emergency channel, with a reason, and the hold releases.

Like `escalation.py` (M2's precedent, named in its module voice):
`commit_action` moves only base/resolve/protect — the overlay axis is
deliberately outside it — so this performs the CAS and the seal directly,
in ONE transaction. The CAS is the authority: rowcount 0 means the card
is not at `contact_attempted`, and the refusal reads the actual overlay
to say WHICH wrong state, rather than guessing."""
from __future__ import annotations

import json

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant


def confirm_handoff(conn, *, tenant_id: str, card_id: str,
                    actor_ref: str, reason: str) -> None:
    """`overlay_handoff_confirmed` — the named human's acknowledgment
    that the person reached the emergency channel. Releases the hold:
    after this, and only after this, an emergency card may terminate
    (0003's I2 CHECK stops blocking; `terminals_unblocked` goes true
    once the stale axis is also clear)."""
    if not has_visible_character(actor_ref):
        raise ValueError(
            "a handoff confirmation is a HUMAN act and carries the "
            "human's name — an empty actor_ref is nobody's acknowledgment")
    if not has_visible_character(reason):
        raise ValueError(
            "a handoff confirmation carries its reason — 'how do we know "
            "the person was handed off' is the whole record")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            from packages.spine.intake.receipt_intake import is_r3_card
            cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR NO KEY UPDATE',
                        (tenant_id,card_id))
            cur.fetchone()
            if is_r3_card(cur,tenant_id=tenant_id,card_id=card_id):
                raise ValueError('This receipt generation requires its current engagement handoff.')
            cur.execute(
                "UPDATE spine.cards SET overlay = 'handoff_confirmed' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = 'contact_attempted'",
                (tenant_id, card_id))
            if cur.rowcount != 1:
                cur.execute(
                    "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s", (tenant_id, card_id))
                row = cur.fetchone()
                state = row[0] if row else "no such card"
                raise ValueError(
                    f"the overlay is {state!r}, not 'contact_attempted' — "
                    "a handoff can be confirmed only after the deflection "
                    "was actually rendered to the person (§5.8's order: "
                    "engaged → contact_attempted → handoff_confirmed)")
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES "
                "(%s, %s, 'redirect.handoff_confirmed', %s)",
                (tenant_id, card_id, json.dumps({
                    "by": actor_ref, "reason": reason,
                    # `type` is the CHAIN's ratified vocabulary (0002's
                    # CHECK: human | ai_run | system_job) — a first cut
                    # staged "operator" and the M5a door DROVE the
                    # consequence: the row QUARANTINED at the fold, the
                    # hold released anyway, and the platform kept no
                    # sealed record of who released an emergency hold —
                    # verbatim the fifth-word defect lifecycle.py
                    # documents. Every sibling human-act writer stages
                    # "human"; so does this one, witnessed THROUGH the
                    # fold now, not just into staging.
                    "_actor": {"type": "human", "ref": actor_ref}})))
