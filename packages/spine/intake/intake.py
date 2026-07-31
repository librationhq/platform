# §5.0 intake, step 5 + §5.7's atomicity law: the card, the report, and the
# staged report.received commit in ONE transaction — no crash schedule can
# land a report without its event or an event without its report.
# Only content HASHES enter the proof payload (§5.0 step 2's law); the
# content itself lives in the domain row (per-column person-content
# handling hardens at its own slices).
import hashlib
from typing import Any

from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit

_ALLOWED_CHANNELS = {
    "member_web", "operator_console", "coordinator_relay", "campus_email",
    "outage_page", "perception_self_report",
}
_ALLOWED_TIERS = {
    "authenticated_member", "operator", "coordinator_relay",
    "email_domain_verified", "unverified",
}


def intake_report(conn, *, tenant_id: str, source_channel: str,
                  reporter_ref: str | None, verification_tier: str,
                  content_text: str | None, provenance: dict[str, Any],
                  occurred_at=None) -> dict[str, str]:
    if source_channel not in _ALLOWED_CHANNELS:
        raise ValueError(f"unknown source_channel {source_channel!r}")
    if verification_tier not in _ALLOWED_TIERS:
        raise ValueError(f"unknown verification_tier {verification_tier!r}")

    hit = tripwire_hit(content_text) if content_text else False
    overlay = "engaged" if hit else "none"
    content_hash = (hashlib.sha256(content_text.encode()).hexdigest()
                    if content_text else None)
    payload = {
        "channel": source_channel,
        "tier": verification_tier,
        "content_sha256": content_hash,
        "tripwire": {"version": TRIPWIRE_VERSION, "hit": hit},
        # The fold pops _actor into the event envelope's NOT NULL actor
        # columns ("actor is never nullable" — §5.7 store physics).
        "_actor": {"type": "human", "ref": reporter_ref or "anonymous"},
    }

    import json
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, overlay) "
                "VALUES (%s, %s) RETURNING card_id",
                (tenant_id, overlay))
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "content_text, occurred_at, provenance) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING report_id",
                (tenant_id, card_id, source_channel, reporter_ref,
                 verification_tier, content_text, occurred_at,
                 json.dumps(provenance)))
            report_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.received', %s)",
                (tenant_id, card_id, json.dumps(payload)))
    return {"card_id": str(card_id), "report_id": str(report_id)}
