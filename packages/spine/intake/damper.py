# §5.0 step (4) — the flood damper. The step the slice-close adversarial
# pass found ABSENT from the code and from every docket, whose named
# consequence is SEC-5: unbounded `unverified` intake × per-tripwire
# handoff-with-human-confirmation is a **denial-of-service on the campus
# safety desk**.
#
# THREE LAWS SHAPE THIS DESIGN, and each one forecloses an easier option:
#
# 1. "no person-attached limit exists in v1 by structure, because any
#    such limit is a judgment and its machinery is not yet built" (§5.0,
#    §18's examples table). So the limiter keys on
#    **tenant × channel × tier × window** and NEVER on identity, IP, or
#    any per-person counter. The obvious rate-limiter — per-sender — is
#    the one the law forbids.
#
# 2. "overflow visibly queued and never dropped" + "no report is ever
#    silently lost — a dropped intake is a P1 incident by definition."
#    So the limiter is **admission control INTO the queue, never a
#    rejection**. Nothing here refuses, and nothing here raises on
#    volume. The fast path is protected; the report still lands.
#
# 3. "the overflow queue orders tripwire-lexicon and LEP/low-confidence-
#    language candidates first" (W5-P2) — because §5.1's LEP triage
#    floor is POST-intake, so without this an unverified LEP report
#    starves at the intake layer beneath the very floor built for it.
#
# NO NEW STATE: the window count is DERIVED from the store's own recent
# history (reports + still-queued overflow). A counter table would be a
# second source of truth that could disagree with the record.
#
# SCOPE, DECLARED HONESTLY (this is legs 2, 3 and 5 of the law's four):
# the content-keyed near-duplicate throttle (leg 1) needs a short-clock
# key store keyed BEFORE a report exists — `intake_meta.report_meta` is
# keyed by report_id and cannot serve it — so it needs migration 0008
# and lands as its own door-sized commit inside G-13. The queue-age
# ALARM (leg 4) needs a founder-ratified Registry seed and the pager
# wire; `overflow_age_seconds` here makes the age observable, which is
# the half that can be honest without his number. Both are recorded in
# the ledger, not silently deferred.
import json
import unicodedata

from packages.spine.intake.intake import intake_report
from packages.spine.intake.tripwire import tripwire_hit

# Registry seeds — founder-ratifiable values, named here so his number
# replaces a constant rather than a design.
ADMISSION = {
    "unverified_per_window": 20,
    "window_seconds": 60,
}

_PRIORITIES = ("tripwire_lexicon", "lep_low_confidence", "normal")

# A model-free floor heuristic — NOT language identification. §5.1's LEP
# handling is post-intake and model-fed; this only decides QUEUE ORDER,
# and it errs toward flagging (the cheap direction: a mis-flagged English
# report is merely drained earlier).
_COMMON_EN = {
    "the", "a", "an", "is", "in", "on", "and", "to", "of", "it",
    "there", "not", "at", "my", "we", "for", "with", "this", "that",
    "has", "was", "are", "be", "from", "by", "about", "out", "up",
    "if", "can", "will", "please", "help", "i", "he", "she", "they",
    "you", "were", "been", "near", "under", "over", "into",
}


def _looks_lep_or_low_confidence(text: str) -> bool:
    if any(unicodedata.combining(c) or ord(c) > 0x24F
           for c in unicodedata.normalize("NFD", text)):
        return True  # non-Latin-1 script or accented text
    words = [w.strip(".,;:!?¿¡\"'").lower() for w in text.split()]
    if not words:
        return True
    # A short sentence carries too few function words to judge: "An
    # ordinary report about a door" is plain English with one hit. Below
    # the floor, only script evidence decides — guessing from ratio here
    # would mis-order the queue on sentence length, which is not a
    # language signal at all.
    if len(words) < 8:
        return False
    hits = sum(1 for w in words if w in _COMMON_EN)
    return (hits / len(words)) < 0.15


def _priority_of(content_text: str) -> str:
    if tripwire_hit(content_text):
        return "tripwire_lexicon"
    if _looks_lep_or_low_confidence(content_text):
        return "lep_low_confidence"
    return "normal"


def _window_load(conn, *, tenant_id: str, source_channel: str) -> int:
    """Unverified submissions in this channel's current window.

    Derived from the record itself — landed reports plus the overflow
    still waiting — so it can never disagree with the store.
    """
    secs = ADMISSION["window_seconds"]
    with conn.cursor() as cur:
        cur.execute(
            "SELECT count(*) FROM spine.reports "
            "WHERE tenant_id = %s AND source_channel = %s "
            "AND verification_tier = 'unverified' "
            "AND received_at > now() - make_interval(secs => %s)",
            (tenant_id, source_channel, secs))
        landed = cur.fetchone()[0]
        cur.execute(
            "SELECT count(*) FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NULL "
            "AND enqueued_at > now() - make_interval(secs => %s)",
            (tenant_id, secs))
        queued = cur.fetchone()[0]
    return landed + queued


def submit_report(conn, *, tenant_id: str, source_channel: str,
                  reporter_ref, verification_tier: str,
                  content_text: str, provenance: dict,
                  occurred_at=None) -> dict:
    """The damped intake door. Returns a disposition — NEVER a refusal.

    `admitted`  → the report landed on the sealed path immediately.
    `overflowed`→ the report is VISIBLY QUEUED with its priority and
                  will land when drained. It is not lost, and the
                  reporter is owed an honest "received, not yet
                  processed" — which the surface must say.
    """
    damped = (verification_tier == "unverified"
              and _window_load(conn, tenant_id=tenant_id,
                               source_channel=source_channel)
              >= ADMISSION["unverified_per_window"])
    if not damped:
        out = intake_report(
            conn, tenant_id=tenant_id, source_channel=source_channel,
            reporter_ref=reporter_ref, verification_tier=verification_tier,
            content_text=content_text, provenance=provenance,
            occurred_at=occurred_at)
        return {"disposition": "admitted", **out}

    payload = {
        "source_channel": source_channel, "reporter_ref": reporter_ref,
        "verification_tier": verification_tier,
        "content_text": content_text, "provenance": provenance,
        "occurred_at": occurred_at.isoformat() if occurred_at else None,
    }
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow "
                "(tenant_id, payload, priority) VALUES (%s, %s, %s) "
                "RETURNING overflow_id",
                (tenant_id, json.dumps(payload),
                 _priority_of(content_text)))
            overflow_id = cur.fetchone()[0]
    return {"disposition": "overflowed", "overflow_id": str(overflow_id)}


def drain_overflow(conn, *, tenant_id: str, limit: int = 20) -> list[dict]:
    """Drain the queue in the law's own order, oldest first within each.

    A drained submission becomes a REAL typed Report on the sealed path
    — the queue defers intake, it never replaces it.
    """
    drained = []
    with conn.cursor() as cur:
        cur.execute(
            "SELECT overflow_id, payload, priority FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NULL "
            "ORDER BY array_position(%s::text[], priority), enqueued_at "
            "LIMIT %s",
            (tenant_id, list(_PRIORITIES), limit))
        rows = cur.fetchall()
    for overflow_id, payload, priority in rows:
        out = intake_report(
            conn, tenant_id=tenant_id,
            source_channel=payload["source_channel"],
            reporter_ref=payload.get("reporter_ref"),
            verification_tier=payload["verification_tier"],
            content_text=payload["content_text"],
            provenance=payload["provenance"])
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.intake_overflow SET drained_at = now() "
                "WHERE overflow_id = %s", (overflow_id,))
        drained.append({"priority": priority, "overflow_id": str(overflow_id),
                        **out})
    return drained


def overflow_age_seconds(conn, *, tenant_id: str):
    """Age of the OLDEST still-queued submission, or None if empty.

    W14-2: the quiet-veto clock regime starts at card birth, so the
    pre-card queue needs its own age floor. The ALARM threshold is a
    founder-ratified Registry value and the page rides the same pager
    wire the fold's quarantine counts are docketed to; making the age
    observable is the half that can be honest without his number.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT EXTRACT(EPOCH FROM now() - min(enqueued_at)) "
            "FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NULL", (tenant_id,))
        val = cur.fetchone()[0]
    return float(val) if val is not None else None
