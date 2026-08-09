"""Piece B of §5.6's confession machinery — CORRECTIONS ARE EVENTS, NEVER
EDITS. When guidance we sent turns out to have harmed a person, we do not
rewrite the record: we append a `correction.issued` event that POINTS
BACK at the event it corrects, carries a named human's reason, and — when
the correction concerns people our guidance harmed — names those
`harmed_recipients`. That naming is the classing that makes the re-notify
a harm_correction: it rides piece A's never-quiet-held, never-queued
delivery (`cascade.plan_channels(harm_correction=True)`), because the
confession outranks the comfort feature, always.

The literal `correction.issued` is ratified (0002, v0); this module is
the first thing that mints it. A correction is a HUMAN's act — never
anonymous (the same law the kill switch carries), and never a correction
of nothing (the event it corrects must exist, on the same card, in the
same tenant). Piece C — the confession ORDERING (block our own outward
explanation until the harmed are reached, D-031's floored release) — is
the next piece; this one makes the correction a real, sealed, pointing
event.
"""
from __future__ import annotations

import json


def issue_correction(conn, *, tenant_id: str, card_id: str,
                     corrects_event_id: str, reason: str, actor_ref: str,
                     harmed_recipients: list[str] | None = None) -> bool:
    """Stage a `correction.issued` event; return whether it is a
    harm_correction (i.e. names harmed people, so its re-notify must
    never wait).

    Refuses an anonymous actor or an empty reason (a correction is a
    named human answering for a mistake) and refuses to correct an event
    that does not exist on this card (you cannot correct what never
    happened). The event is APPENDED — the corrected event is untouched;
    `corrects_event_id` is how the record shows the tie.
    """
    if not (actor_ref or "").strip():
        raise ValueError(
            "a correction is a named human's act — never anonymous")
    if not (reason or "").strip():
        raise ValueError(
            "a correction states why the record is being corrected")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM spine.events WHERE event_id = %s "
            "AND tenant_id = %s AND card_id = %s",
            (corrects_event_id, tenant_id, card_id))
        if cur.fetchone() is None:
            raise ValueError(
                "the corrected event does not exist on this card — a "
                "correction of nothing is not a correction")
        harmed = [h for h in (harmed_recipients or []) if h]
        payload = {
            "corrects_event_id": corrects_event_id,
            "reason": reason,
            "harmed_recipients": harmed,
            "_actor": {"type": "human", "ref": actor_ref},
        }
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'correction.issued', %s)",
            (tenant_id, card_id, json.dumps(payload)))
    return bool(harmed)
