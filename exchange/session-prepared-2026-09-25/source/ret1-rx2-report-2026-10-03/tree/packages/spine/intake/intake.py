# §5.0 intake, step 5 + §5.7's atomicity law: the card, the report, and the
# staged report.received commit in ONE transaction — no crash schedule can
# land a report without its event or an event without its report.
# Only content HASHES enter the proof payload (§5.0 step 2's law); the
# content itself lives in the domain row (per-column person-content
# handling hardens at its own slices).
from datetime import datetime, timezone
from typing import Any

from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
from packages.spine.reasons import has_visible_character
from packages.spine.store.envelope import (content_commitment, ensure_envelope,
    _overflow_execute, _overflow_claim, _overflow_intrans, _Jsonb,
    _overflow_json_dumps, OverflowBindingError, OverflowTransportError, owner_transaction)
from packages.spine.retention.authority import capture_receipt, register_report_source

_ALLOWED_CHANNELS = {
    "member_web", "operator_console", "coordinator_relay", "campus_email",
    "outage_page", "perception_self_report",
    # Card 2 (the founder's channel pivot, 2026-08-05): SMS is a
    # REPORTING channel by his ruling — 0078 widened the schema CHECK by
    # exactly this word.
    "member_sms",
}
_ALLOWED_TIERS = {
    "authenticated_member", "operator", "coordinator_relay",
    "email_domain_verified", "unverified",
}


#: The law order (§5.1a). It lives HERE, not in `damper`, because
#: `damper` already imports this module — and because this is the
#: module that owns the column whose CHECK must agree with it.
#: `damper` and the §5.1a(iv) triage floor both read it from here,
#: so one definition keeps every lane agreed about who it protects.
PRIORITY_ORDER = ("tripwire_lexicon", "lep_low_confidence", "normal")


def intake_report(conn, *, tenant_id: str, source_channel: str,
                  reporter_ref: str | None, verification_tier: str,
                  content_text: str | None, provenance: dict[str, Any],
                  intake_priority: str,
                  occurred_at=None, arrived_at=None, overflow_claim=None, receipt_id=None) -> dict[str, str]:
    # REQUIRED, with no default. §5.1a(iv)'s triage floor sorts by this
    # tier, so a default would silently write `normal` for any caller
    # that forgot — the same class of bug a door found in `model_for`'s
    # silent ("fake-model","v0"), except this one lands in the lane a
    # person's safety depends on. It is COMPUTED by `damper.submit_report`
    # (which needs it before deciding to overflow, for the tripwire/LEP
    # carve-outs) and never recomputed here: two call sites can disagree,
    # and after a shred the text this is derived from is gone.
    if intake_priority not in PRIORITY_ORDER:
        raise ValueError(f"unknown intake_priority {intake_priority!r}")
    if source_channel not in _ALLOWED_CHANNELS:
        raise ValueError(f"unknown source_channel {source_channel!r}")
    if verification_tier not in _ALLOWED_TIERS:
        raise ValueError(f"unknown verification_tier {verification_tier!r}")
    # **A WHITESPACE REF IS NOBODY, AND IT REACHED THIS FUNCTION FROM THE
    # OPEN NET.** `reporter_ref or "anonymous"` (below, and again at the DEK
    # envelope) defaulted None and "" and passed "   " straight through —
    # whitespace is truthy. Both intake surfaces are client-reachable with
    # it: `api/app.py`'s `reporter_ref` has no pattern, and `from_number`'s
    # `min_length=5` is satisfied by five spaces.
    #
    # It became load-bearing the day `store/fold.py` began REFUSING a
    # `report.received` with no human in it: a blank-but-truthy ref made the
    # report COMMIT to `spine.reports` while its seal quarantined forever —
    # and a later `quarantine.readmitted` would seal, leaving the chain
    # holding a named human's reversal of a report it has no record ever
    # arrived. **Refusing the report is not the alternative** — this
    # function's own floor-upward rule forbids sending a real member's
    # report down the poison branch over its form.
    #
    # NORMALISED ONCE, HERE, so all three consumers agree: the sealed
    # actor, the DEK envelope's `person_ref` (keyed per person×class×card —
    # a salt filed under "   " is filed under nobody), and the
    # `spine.reports` column, which now records NULL rather than blanks.
    # This is the upstream guard the other seven human-act literals already
    # have, and it is what makes `store/fold.py`'s claim about this literal
    # true.
    reporter_ref = (reporter_ref or "").strip()
    if not has_visible_character(reporter_ref):
        reporter_ref = None
    # §5.0's Report schema names provenance{source, chain, time}. The
    # shape is enforced HERE, at the seal boundary, because every caller
    # is a channel adapter and the sealed record must carry the law's
    # own shape. `time` is the channel's own timing where it has one
    # (a relay, a forwarded mail); when the channel gives none, the
    # received moment IS the time and the server fills it.
    for leg in ("source", "chain"):
        if not isinstance(provenance, dict) or leg not in provenance:
            raise ValueError(
                f"provenance must carry {{source, chain, time}} — "
                f"missing {leg!r} (§5.0)")
    provenance = dict(provenance)
    # `arrived_at` is WHEN THE SYSTEM FIRST RECEIVED IT — for a report
    # that waited in the overflow queue, the moment the MEMBER SUBMITTED,
    # not the moment a drainer reached it. §5.0's own words: "`time` is
    # the channel's own timing where it has one; when the channel gives
    # none, THE RECEIVED MOMENT IS THE TIME and the server fills it."
    # For a queued report that received moment is the enqueue, so this
    # is the law's fill, done correctly.
    #
    # It deliberately does NOT set the `received_at` COLUMN, and the
    # reason is worth the paragraph: that column is what §5.0 step 4's
    # rate limiter counts to measure DESK LOAD. Backdating it removed
    # drained reports from the window, which reopened the door at full
    # rate — caught by door F1's own test within minutes. **Two
    # different facts (when a person reported / when work reached the
    # desk) cannot share one column**, and giving them one is docketed
    # rather than smuggled in here.
    provenance.setdefault(
        "time", (arrived_at or datetime.now(timezone.utc)).isoformat())

    hit = tripwire_hit(content_text) if content_text else False
    overlay = "engaged" if hit else "none"
    # THE TIER MAY NEVER CONTRADICT THE TRIPWIRE, and a door proved it
    # could. The drain re-admits with the tier the queue row was given
    # — computed under the lexicon of the moment it was QUEUED — and
    # this repo has bumped that lexicon FOUR times (v1 → v1.2 → v1.3 →
    # v1.4 → v1.5; `v1.1` was never committed, and the first literal was
    # `v1`, not `v1.0` — the earlier "five times (v1.0 → v1.5)" here was
    # an uncheckable count in a commit whose purpose was withdrawing
    # three wrong numbers). So a report the old lexicon missed came back
    # with `overlay='engaged'`
    # and a sealed `tripwire.hit=True` beside `intake_priority='normal'`,
    # and §5.1a(iv)'s floor then sorted it LAST: measured at position
    # 21 of 21, at exactly the hour the model is gone.
    #
    # FLOOR UPWARD, NEVER RAISE. Rejecting the contradiction would send
    # a real member's emergency report down the poison branch; the
    # lexicon only ever grows, so the newer answer is the safer one and
    # the older tier was never a judgment about safety at all.
    if hit and intake_priority != "tripwire_lexicon":
        intake_priority = "tripwire_lexicon"
    payload = {
        "channel": source_channel,
        "tier": verification_tier,
        # §5.0: "report.received (PROVENANCE, tier, content hashes)".
        "provenance": provenance,
        "tripwire": {"version": TRIPWIRE_VERSION, "hit": hit},
        # The fold pops _actor into the event envelope's NOT NULL actor
        # columns ("actor is never nullable" — §5.7 store physics).
        "_actor": {"type": "human", "ref": reporter_ref or "anonymous"},
    }

    import json
    with owner_transaction(conn):
        if receipt_id is None:
            if overflow_claim is not None:
                raise OverflowBindingError('OV_BINDING_REFUSED')
            receipt_id=capture_receipt(conn,tenant_id=tenant_id)['receipt_id']
        if overflow_claim is not None:
            card=overflow_create_card(conn,overflow_claim=overflow_claim,overlay_state=overlay)
            card_id=card['artifact_id']
            dek_id,salt=ensure_envelope(conn,tenant_id=tenant_id,person_ref=reporter_ref or 'anonymous',data_class='report_content',card_id=card_id,overflow_claim=overflow_claim)
            payload['content_commitment']={**content_commitment(salt,content_text),'dek_ref':dek_id}
            # PostgreSQL interprets the actual supplied timestamp as incumbent
            # INSERT did. No guessed parser/timezone is used for this cell.
            with conn.cursor() as cur:
                cur.execute('SELECT %s::timestamptz AS occurred_at',(occurred_at,))
                when=cur.fetchone()
                if when is None or len(when)!=1 or cur.fetchone() is not None or (when[0] is not None and (type(when[0]) is not datetime or when[0].utcoffset() is None)):
                    raise OverflowTransportError()
            report=overflow_record_report(conn,overflow_claim=overflow_claim,normalized_reporter_ref=reporter_ref,normalized_provenance=provenance,occurred_at=when[0],intake_priority=intake_priority)
            stage=overflow_record_received(conn,overflow_claim=overflow_claim,receipt_payload=payload)
            # Protected registration follows FINISHED_REPORT in the drainer.
            return {'card_id':card_id,'report_id':report['artifact_id']}
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, overlay) "
                "VALUES (%s, %s) RETURNING card_id",
                (tenant_id, overlay))
            card_id = cur.fetchone()[0]
        if content_text:
            # D-022: the sealed payload carries H(salt‖content), the salt
            # in the DEK envelope — born in THIS transaction with the card.
            dek_id, salt = ensure_envelope(
                conn, tenant_id=tenant_id,
                person_ref=reporter_ref or "anonymous",
                data_class="report_content", card_id=card_id)
            payload["content_commitment"] = {
                **content_commitment(salt, content_text), "dek_ref": dek_id}
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "content_text, occurred_at, provenance, "
                "intake_priority) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING report_id",
                (tenant_id, card_id, source_channel, reporter_ref,
                 verification_tier, content_text, occurred_at,
                 json.dumps(provenance), intake_priority))
            report_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.received', %s) RETURNING staging_id",
                (tenant_id, card_id, json.dumps(payload)))
            received_staging_id=str(cur.fetchone()[0])
        register_report_source(conn,tenant_id=tenant_id,report_id=str(report_id),received_staging_id=received_staging_id,receipt_id=receipt_id)
    return {"card_id": str(card_id), "report_id": str(report_id)}


def overflow_create_card(conn, *, overflow_claim, overlay_state):
    claim=_overflow_claim(overflow_claim)
    return _overflow_execute(conn,'SELECT * FROM spine.overflow_create_card(%s::uuid,%s::text)',(claim,overlay_state),family='P',expected_claim=claim,expected_status='CARD_READY')

def overflow_record_report(conn, *, overflow_claim, normalized_reporter_ref, normalized_provenance, occurred_at, intake_priority):
    claim=_overflow_claim(overflow_claim)
    return _overflow_execute(conn,'SELECT * FROM spine.overflow_record_report(%s::uuid,%s::text,%s::jsonb,%s::timestamptz,%s::text)',(claim,normalized_reporter_ref,_Jsonb(normalized_provenance,dumps=_overflow_json_dumps),occurred_at,intake_priority),family='P',expected_claim=claim,expected_status='REPORT_READY')

def overflow_record_received(conn, *, overflow_claim, receipt_payload):
    claim=_overflow_claim(overflow_claim)
    return _overflow_execute(conn,'SELECT * FROM spine.overflow_record_received(%s::uuid,%s::jsonb)',(claim,_Jsonb(receipt_payload,dumps=_overflow_json_dumps)),family='P',expected_claim=claim,expected_status='RECEIVED_READY')
