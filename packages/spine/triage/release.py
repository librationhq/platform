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
to say WHICH wrong state, rather than guessing.

**(R-1, 2026-09-24: the engine now reads the whole card and CAN write the
overlay axis; this act was not one of the four movers R-1 migrated, and its
own CAS stays the authority.)**

**(EM-1, 2026-10-01 — the founder's ruling 126 of 2026-09-30: a SECOND
way to `contact_attempted`, for a texted report only.)** A report that
arrived by text has no surface that can render it a deflection, so the
machine's half above can never fire for it (`deflection_rendered` refuses
every non-web report). `record_contact_attempt` below is ruling 126's
act: a NAMED human records their own attempt to reach the person — what
was tried, in their words — which moves `engaged → contact_attempted` by a
human act; `confirm_handoff` then applies unchanged. Each attempt is
sealed; only the first moves the overlay. It never claims a machine act, a
send, a reach or an artifact: it records a human's statement of their own
attempt, and nothing else."""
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
                # ~~"a handoff can be confirmed only after the deflection
                # was actually rendered to the person"~~ — corrected
                # 2026-10-01 (EM-1, ruling 126): a texted report's attempt
                # is a named human's own record, so the tail names both.
                raise ValueError(
                    f"the overlay is {state!r}, not 'contact_attempted' — "
                    "a handoff can be confirmed only after a contact "
                    "attempt is recorded — the deflection rendered to the "
                    "person, or, for a texted report, a named human's own "
                    "recorded attempt (§5.8's order: engaged → "
                    "contact_attempted → handoff_confirmed)")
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


#: The attempt's reason is its whole record (W-11, operator refusal copy;
#: the route answers it 422 before any connection opens, and this act
#: refuses it again beneath the route).
ATTEMPT_WITHOUT_REASON = (
    "a contact attempt carries its reason — what was tried to reach the "
    "person is the whole of what this records")


def sms_only(cur, tenant_id: str, card_id: str) -> bool:
    """True iff the card holds at least one report and EVERY report on it
    arrived by text (`member_sms`) — the card no surface can render a
    deflection for. Read on the caller's cursor, so under its lock."""
    # ponytail: the twin of `triage/handoff.py`'s `_SMS_ONLY_ENGAGED` report
    # clauses, spelled twice because that one is a nomination scan and this
    # a one-card read; if one changes, change the other. Equal because
    # `source_channel` is NOT NULL (0004).
    cur.execute(
        "SELECT EXISTS(SELECT 1 FROM spine.reports"
        " WHERE tenant_id = %(t)s AND card_id = %(c)s)"
        " AND NOT EXISTS(SELECT 1 FROM spine.reports"
        " WHERE tenant_id = %(t)s AND card_id = %(c)s"
        " AND source_channel <> 'member_sms')",
        {"t": tenant_id, "c": card_id})
    return cur.fetchone()[0]


def record_contact_attempt(conn, *, tenant_id: str, card_id: str,
                           actor_ref: str, reason: str) -> None:
    """Ruling 126's act: a NAMED human records their own attempt to reach a
    person who TEXTED a danger word. The first attempt moves the overlay
    `engaged → contact_attempted`; every attempt, the first included, seals
    `redirect.contact_attempted{variant: human_recorded, by, reason}` with
    that human as actor. Refuses a card that is not wholly texted, a hold
    that is not live, and (as `LookupError`) a card this tenant cannot
    see — the lock below is tenant-scoped, so a real card of another
    campus reads exactly like no card at all."""
    if not has_visible_character(actor_ref):
        raise ValueError(
            "a contact attempt is a HUMAN act and carries the human's name "
            "— an empty actor_ref is nobody's attempt")
    if not has_visible_character(reason):
        raise ValueError(ATTEMPT_WITHOUT_REASON)
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # The one lock this act takes: the card row, in THIS tenant.
            cur.execute(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR UPDATE", (tenant_id, card_id))
            row = cur.fetchone()
            if row is None:
                raise LookupError(card_id)
            if not sms_only(cur, tenant_id, card_id):
                raise ValueError(
                    "a contact attempt is recorded here only for a card "
                    "whose every report arrived by text, and this card "
                    "holds no report, or holds one that did not — a web "
                    "report's contact attempt is the member surface's "
                    "rendered deflection, not a recorded one")
            state = row[0]
            if state not in ("engaged", "contact_attempted"):
                raise ValueError(
                    f"the overlay is {state!r}; a contact attempt can be "
                    "recorded only while the emergency hold is live "
                    "(engaged or contact_attempted)")
            if state == "engaged":
                cur.execute(
                    "UPDATE spine.cards SET overlay = 'contact_attempted' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND overlay = 'engaged'", (tenant_id, card_id))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES "
                "(%s, %s, 'redirect.contact_attempted', %s)",
                (tenant_id, card_id, json.dumps({
                    "variant": "human_recorded", "by": actor_ref,
                    "reason": reason,
                    # Its own "human", never a builder shared with
                    # `confirm_handoff`: the census counts each act's
                    # declaration, and `store/fold.py` refuses this
                    # literal without one.
                    "_actor": {"type": "human", "ref": actor_ref}})))
