"""Piece B of §5.6's confession machinery — CORRECTIONS ARE EVENTS, NEVER
EDITS. When guidance we sent turns out to have harmed a person, we do not
rewrite the record: we append a `correction.issued` event that POINTS
BACK at the event it corrects, carries a named human's reason, and — when
the correction concerns people our guidance harmed — names those
`harmed_recipients`. That naming is the classing that MUST make the re-notify
a harm_correction — delivered never-quiet-held and never-queued
(`cascade.plan_channels(harm_correction=True)`), because the confession
outranks the comfort feature, always. THE WIRING — a production path
that consumes this classing and re-notifies through that delivery — is
NOT built here: this module records the naming, it does not pretend
anyone was told (the payload carries no reached-claim). That wiring, and
the safety-urgency CLASS that carries §8.1 paging with it, are piece C.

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

from dataclasses import dataclass
import json

from packages.spine.reasons import has_visible_character
from packages.spine.store.fold_receipts import FoldBinding


@dataclass(frozen=True)
class StagedCorrection:
    """Actual producer identity; neither commit evidence nor an access grant."""

    tenant_id: str
    binding: FoldBinding
    harm_correction: bool


def stage_correction(conn, *, tenant_id: str, card_id: str,
                     corrects_event_id: str, reason: str, actor_ref: str,
                     harmed_recipients: list[str] | None = None,
                     corrects_notice_id: str | None = None) -> StagedCorrection:
    """Stage a correction and return its exact source identity.

    A caller needing durable reconciliation stores this binding with its
    authenticated operation in the same outer transaction. Returning does
    not prove that an outer transaction committed, that folding succeeded,
    or that a confession was authorized or delivered. The caller retains
    responsibility for current access and exact expected event content.

    Refuses an anonymous actor or an empty reason (a correction is a
    named human answering for a mistake) and refuses to correct an event
    that does not exist on this card (you cannot correct what never
    happened). The event is APPENDED — the corrected event is untouched;
    `corrects_event_id` is how the record shows the tie.

    `corrects_notice_id` (optional) names the NOTICE whose guidance is
    being corrected — required for the confession's re-notify (C1) to
    borrow that notice's graph release, so the correction's audience is
    sealed against the exact guidance that harmed. When given it must be
    a real notice on this card; a correction that points at a notice
    that never existed is refused the same way an event is.
    """
    if not has_visible_character(actor_ref):
        raise ValueError(
            "a correction is a named human's act — never anonymous")
    if not has_visible_character(reason):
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
        if corrects_notice_id is not None:
            cur.execute(
                "SELECT 1 FROM spine.notices WHERE notice_id = %s "
                "AND tenant_id = %s AND card_id = %s",
                (corrects_notice_id, tenant_id, card_id))
            if cur.fetchone() is None:
                raise ValueError(
                    "corrects_notice_id names a notice that does not "
                    "exist on this card")
        given = harmed_recipients or []
        harmed = [h for h in given if has_visible_character(h)]
        if given and not harmed:
            # A caller who NAMED harmed people but handed only empty refs
            # is a bug, and this is the safety floor — it must fail loud,
            # never silently declass a harm_correction to a routine one.
            raise ValueError(
                "harmed_recipients were named but every ref is empty — a "
                "confession must know who it is owed to")
        payload = {
            "corrects_event_id": corrects_event_id,
            "reason": reason,
            "harmed_recipients": harmed,
            "_actor": {"type": "human", "ref": actor_ref},
        }
        if corrects_notice_id is not None:
            payload["corrects_notice_id"] = corrects_notice_id
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'correction.issued', %s) RETURNING staging_id",
            (tenant_id, card_id, json.dumps(payload)))
        staging_id = str(cur.fetchone()[0])
    return StagedCorrection(
        tenant_id=str(tenant_id),
        binding=FoldBinding(staging_id, str(card_id), "correction.issued", payload["_actor"]),
        harm_correction=bool(harmed),
    )


def issue_correction(conn, *, tenant_id: str, card_id: str,
                     corrects_event_id: str, reason: str, actor_ref: str,
                     harmed_recipients: list[str] | None = None,
                     corrects_notice_id: str | None = None) -> bool:
    """Keep the existing boolean interface; True means named harm, not delivery."""
    return stage_correction(
        conn, tenant_id=tenant_id, card_id=card_id,
        corrects_event_id=corrects_event_id, reason=reason, actor_ref=actor_ref,
        harmed_recipients=harmed_recipients, corrects_notice_id=corrects_notice_id,
    ).harm_correction
