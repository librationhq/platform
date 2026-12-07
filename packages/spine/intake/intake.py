# §5.0 intake, step 5 + §5.7's atomicity law: the card, the report, and the
# staged report.received commit in ONE transaction — no crash schedule can
# land a report without its event or an event without its report.
# Only content HASHES enter the proof payload (§5.0 step 2's law); the
# content itself lives in the domain row (per-column person-content
# handling hardens at its own slices).
from datetime import datetime, timezone
import re
from typing import Any
import uuid

from packages.spine.intake.tripwire import (
    RESERVED_WORD_VERSION, TRIPWIRE_VERSION, reserved_word_hit, tripwire_hit)
from packages.spine.reasons import has_visible_character
from packages.spine.store.envelope import content_commitment, ensure_envelope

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

#: The one channel ruling 127 reaches: a text. The web has its own floor
#: (the rendered deflection and the tripwire).
RESERVED_WORD_CHANNEL = "member_sms"

#: Structural damper throttle causes recorded on drained `report.received`
#: events (founder ruling 165, issue #2368).
_THROTTLE_CAUSES = frozenset({"burst_collapse", "channel_cap"})
_MAX_DEFERRAL_SECONDS = 86400 * 365
_STRICT_ISO_TS = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})\Z"
)


def _iso_timestamp(value, *, field: str) -> str:
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                f"throttle.{field} must be a timezone-aware timestamp"
            )
        return value.isoformat()
    if isinstance(value, str):
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError(
                f"throttle.{field} must not contain control characters"
            )
        if not _STRICT_ISO_TS.match(value):
            raise ValueError(
                f"throttle.{field} must be a strict timezone-aware ISO-8601 timestamp"
            )
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError:
            raise ValueError(
                f"throttle.{field} must be a strict timezone-aware ISO-8601 timestamp"
            ) from None
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(
                f"throttle.{field} must be a timezone-aware timestamp"
            )
        return parsed.isoformat()
    raise ValueError(
        f"throttle.{field} must be a timezone-aware datetime or strict ISO-8601 string"
    )


def _normalize_throttle(throttle: Any, *, source_channel: str,
                        default_priority: str) -> dict[str, Any]:
    """Validate and allowlist non-PII damper throttle metadata for sealing
    onto `report.received` (Ruling 165, issue #2368). Extra keys are never
    copied into the proof chain."""
    if not isinstance(throttle, dict):
        raise ValueError("throttle metadata must be a mapping")
    cause = throttle.get("cause")
    if cause not in _THROTTLE_CAUSES:
        raise ValueError(f"unknown throttle cause {cause!r}")
    deferred = throttle.get("deferred")
    if not isinstance(deferred, bool):
        raise ValueError("throttle.deferred must be a bool")
    deferral_seconds = throttle.get("deferral_seconds")
    if (not isinstance(deferral_seconds, int)
            or isinstance(deferral_seconds, bool)
            or deferral_seconds < 0
            or deferral_seconds > _MAX_DEFERRAL_SECONDS):
        raise ValueError(
            f"throttle.deferral_seconds must be an int in 0..{_MAX_DEFERRAL_SECONDS}"
        )
    not_before_raw = throttle.get("not_before")
    if deferred and deferral_seconds <= 0:
        raise ValueError(
            "throttle.deferral_seconds must be strictly positive when deferred is True"
        )
    if not deferred and (deferral_seconds != 0 or not_before_raw is not None):
        raise ValueError(
            "throttle.deferral_seconds must be 0 and not_before must be None when deferred is False"
        )
    priority_lane = throttle.get("priority_lane", default_priority)
    if priority_lane not in PRIORITY_ORDER:
        raise ValueError(f"unknown throttle priority_lane {priority_lane!r}")
    record: dict[str, Any] = {
        "cause": cause,
        "channel": source_channel,
        "priority_lane": priority_lane,
        "deferred": deferred,
        "deferral_seconds": deferral_seconds,
    }
    if throttle.get("overflow_id") is not None:
        try:
            record["overflow_id"] = str(uuid.UUID(str(throttle["overflow_id"])))
        except (TypeError, ValueError, AttributeError):
            raise ValueError("throttle.overflow_id must be a valid UUID") from None
    if not_before_raw is not None:
        record["not_before"] = _iso_timestamp(
            not_before_raw, field="not_before")
    if throttle.get("throttled_at") is not None:
        record["throttled_at"] = _iso_timestamp(
            throttle["throttled_at"], field="throttled_at")
    return record


def _verdicts(content_text: str | None,
              source_channel: str | None) -> tuple[bool, bool]:
    """(the tripwire's verdict, the reserved word's) — the ONE place both
    are read (door 4784's B1). `intake_report`'s hold, lane floor and two
    sealed verdicts read this pair; `engages`, and through it the damper's
    lane and carve-out, the quarantine's lane and the SMS reply, read it
    too. So, given the same text and channel, none of them can judge it
    differently from the hold; a caller that passes no channel reads the
    web's answer (`damper.priority_of`'s docstring names that cost)."""
    if not content_text:
        return False, False
    return (tripwire_hit(content_text),
            source_channel == RESERVED_WORD_CHANNEL
            and reserved_word_hit(content_text))


def engages(content_text: str | None, source_channel: str | None) -> bool:
    """Whether intake places §5.8's hold: the danger tripwire, or — on a
    text only — a reserved word (ruling 127). The answer the damper's
    lane and burst carve-out, the quarantine's lane and the SMS reply
    read; `intake_report` holds on exactly this, from the same
    `_verdicts` pair, which it also seals."""
    return any(_verdicts(content_text, source_channel))


def intake_report(conn, *, tenant_id: str, source_channel: str,
                  reporter_ref: str | None, verification_tier: str,
                  content_text: str | None, provenance: dict[str, Any],
                  intake_priority: str,
                  occurred_at=None, arrived_at=None,
                  report_id=None,
                  throttle: dict[str, Any] | None = None) -> dict[str, str]:
    # `report_id` (#485): the id a queued web report reserved when the damper
    # queued it, passed by the drain and by a re-admission so the report is
    # filed under it. Every other caller passes none and the database picks.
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

    # Ruling 127: on a text, a reserved word places the same hold. The two
    # verdicts come from `_verdicts`, the pair `engages` reads, so the hold
    # cannot disagree with the lane or the reply (door 4784's B1).
    hit, rw = _verdicts(content_text, source_channel)
    held = hit or rw
    overlay = "engaged" if held else "none"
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
    # 2026-09-30 (ruling 127, EM-2): the floor keys on the HOLD — the
    # tripwire or, on a text, a reserved word — so a text queued `normal`
    # before the rule landed drains into the emergency lane beside its
    # `engaged` overlay, never last (witnessed: `test_sms_inbound` W5).
    throttle_record = (
        _normalize_throttle(
            throttle,
            source_channel=source_channel,
            default_priority=intake_priority,
        )
        if throttle is not None else None
    )
    if held and intake_priority != "tripwire_lexicon":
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
    if throttle_record is not None:
        payload["throttle"] = throttle_record
    if source_channel == RESERVED_WORD_CHANNEL:
        # Why a text was held, as the tripwire's verdict is sealed: a
        # version and a boolean, never the word.
        payload["reserved_word"] = {"version": RESERVED_WORD_VERSION,
                                    "hit": rw}

    import json
    with conn.transaction():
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
                "INSERT INTO spine.reports (report_id, tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "content_text, occurred_at, provenance, "
                "intake_priority) "
                "VALUES (COALESCE(%s::uuid, gen_random_uuid()), "
                "%s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING report_id",
                (report_id, tenant_id, card_id, source_channel, reporter_ref,
                 verification_tier, content_text, occurred_at,
                 json.dumps(provenance), intake_priority))
            report_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.received', %s)",
                (tenant_id, card_id, json.dumps(payload)))
    return {"card_id": str(card_id), "report_id": str(report_id)}
