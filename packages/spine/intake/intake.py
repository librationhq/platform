# §5.0 intake, step 5 + §5.7's atomicity law: the card, the report, and the
# staged report.received commit in ONE transaction — no crash schedule can
# land a report without its event or an event without its report.
# Only content HASHES enter the proof payload (§5.0 step 2's law); the
# content itself lives in the domain row (per-column person-content
# handling hardens at its own slices).
from datetime import datetime, timedelta, timezone
import json
import math
import re
from typing import Any
import uuid

from packages.spine.intake.tripwire import (
    RESERVED_WORD_VERSION, TRIPWIRE_VERSION, reserved_word_hit, tripwire_hit)
from packages.spine.reasons import has_visible_character
from packages.spine.store.envelope import content_commitment, ensure_envelope
from packages.spine.tenancy import assert_session_tenant

_MAX_PG_TZ_OFFSET = timedelta(hours=15, minutes=59)
_MAX_JSON_DEPTH = 32
_MAX_JSON_NODES = 10_000
_MAX_PAYLOAD_CHARS = 1_048_576
_STR_BUDGET_CHUNK = 4096
_MAX_INT_DIGITS = 4300
_MAX_INT_ABS = 10**_MAX_INT_DIGITS - 1
_MAX_INT_BITS = _MAX_INT_ABS.bit_length()
_PG_UUID_RE = re.compile(
    r"(?:\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}"
    r"|\{[0-9a-fA-F]{32}\}"
    r"|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
    r"|[0-9a-fA-F]{32})"
)
_STRICT_ISO_TS = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})\Z"
)


def _require_canonical_uuid(value: object, *, field: str) -> str:
    """Validate an exact initialized `uuid.UUID` or exact PostgreSQL-accepted
    UUID `str` and return canonical lowercase hyphenated RFC-4122 text.

    Rejects subclasses, uninitialized/forged `uuid.UUID` instances (missing,
    non-`int`, or out-of-range 128-bit `int` slot), `urn:uuid:`, NUL bytes,
    lone surrogates, and non-UUID inputs with a fixed field-only `ValueError`
    without ever calling `repr()` or `str()` on untrusted values (#3716)."""
    t = type(value)
    if t is uuid.UUID:
        try:
            v_int = value.int
        except AttributeError:
            raise ValueError(f"{field} must be a valid UUID") from None
        if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
            raise ValueError(f"{field} must be a valid UUID")
        return str(uuid.UUID(int=v_int))
    if t is not str or _PG_UUID_RE.fullmatch(value) is None:
        raise ValueError(f"{field} must be a valid UUID")
    return str(uuid.UUID(value))


def _consume_json_str_budget(
    value: str, *, overhead: int, field: str, budget: list[int]
) -> None:
    """Deduct the exact `ensure_ascii=True` JSON-encoded character length of
    `value` plus framing `overhead` in bounded chunks so non-BMP (12x), BMP
    non-ASCII / C0 control (6x), and escape (2x) expansion cannot bypass
    `_MAX_PAYLOAD_CHARS` or allocate multi-megabyte temporary buffers (#3719)."""
    n = len(value)
    if budget[1] - (n + overhead) < 0:
        raise ValueError(
            f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
        )
    remaining = budget[1] - overhead
    for start in range(0, n, _STR_BUDGET_CHUNK):
        chunk = value[start:start + _STR_BUDGET_CHUNK]
        # Subtract the 2 surrounding quotes added by json.dumps per chunk.
        remaining -= len(json.dumps(chunk, ensure_ascii=True)) - 2
        if remaining < 0:
            budget[1] = remaining
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
    budget[1] = remaining


def _require_storable_text(
    value: object, *, field: str, allow_none: bool = False
) -> str | None:
    """Require an exact `str` (or `None` when allowed) free of NUL bytes and
    lone UTF-16 surrogates (#3262)."""
    if value is None and allow_none:
        return None
    if type(value) is not str:
        suffix = " or None" if allow_none else ""
        raise ValueError(f"{field} must be an exact str{suffix}")
    if "\x00" in value:
        raise ValueError(f"{field} must not contain NUL characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(
            f"{field} must be valid UTF-8 (no lone surrogates)"
        ) from None
    return value


def _materialize_json_value(
    value: object,
    *,
    field: str,
    _depth: int = 0,
    _budget: list[int] | None = None,
) -> Any:
    """Recursively validate and materialize a JSON-compatible value using exact
    built-in types only (no `str`/`dict`/`list`/`int`/`bool`/`float`
    subclasses), rejecting NUL bytes, lone surrogates, non-finite floats,
    oversized integers (>4300 digits), excessive depth, exponential shared-DAG
    node amplification, and cumulative serialized payload amplification
    (>1 MiB) before `json.dumps()` runs (#3262)."""
    if _budget is None:
        _budget = [_MAX_JSON_NODES, _MAX_PAYLOAD_CHARS]
    _budget[0] -= 1
    if _budget[0] < 0:
        raise ValueError(
            f"{field} exceeds maximum materialized node count ({_MAX_JSON_NODES})"
        )
    if _depth > _MAX_JSON_DEPTH:
        raise ValueError(f"{field} nesting depth exceeds maximum ({_MAX_JSON_DEPTH})")
    t = type(value)
    if value is None:
        _budget[1] -= 6
        if _budget[1] < 0:
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
        return value
    if t is bool:
        _budget[1] -= 7
        if _budget[1] < 0:
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
        return value
    if t is int:
        bits = value.bit_length()
        if bits > _MAX_INT_BITS or abs(value) > _MAX_INT_ABS:
            raise ValueError(
                f"{field} integer exceeds maximum allowed magnitude "
                f"({_MAX_INT_DIGITS} digits)"
            )
        _budget[1] -= bits * 30103 // 100000 + 4
        if _budget[1] < 0:
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
        return value
    if t is float:
        if not math.isfinite(value):
            raise ValueError(f"{field} must not contain non-finite floats")
        _budget[1] -= 26
        if _budget[1] < 0:
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
        return value
    if t is str:
        _consume_json_str_budget(value, overhead=4, field=field, budget=_budget)
        return _require_storable_text(value, field=field)
    if t is list:
        _budget[1] -= 4
        if _budget[1] < 0:
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
        return [
            _materialize_json_value(
                item, field=field, _depth=_depth + 1, _budget=_budget
            )
            for item in value
        ]
    if t is dict:
        _budget[1] -= 4
        if _budget[1] < 0:
            raise ValueError(
                f"{field} exceeds maximum serialized payload size ({_MAX_PAYLOAD_CHARS} chars)"
            )
        out: dict[str, Any] = {}
        for k, v in value.items():
            _budget[0] -= 1
            if _budget[0] < 0:
                raise ValueError(
                    f"{field} exceeds maximum materialized node count ({_MAX_JSON_NODES})"
                )
            if type(k) is not str:
                raise ValueError(f"{field} keys must be exact str")
            _consume_json_str_budget(k, overhead=4, field=field, budget=_budget)
            _require_storable_text(k, field=f"{field} key")
            out[k] = _materialize_json_value(
                v, field=field, _depth=_depth + 1, _budget=_budget
            )
        return out
    raise ValueError(f"{field} contains unsupported type {t.__name__}")


def _materialize_provenance(provenance: object) -> dict[str, Any]:
    """Validate and materialize §5.0 `provenance{source, chain, time}` as a
    fresh plain `dict` so `BenignDict` subclasses can never spoof `source` or
    `chain` past validation into `json.dumps` (#3262)."""
    if type(provenance) is not dict:
        raise ValueError("provenance must be an object (§5.0)")
    clean = _materialize_json_value(
        provenance,
        field="provenance",
        _depth=0,
        _budget=[_MAX_JSON_NODES, _MAX_PAYLOAD_CHARS],
    )
    for leg in ("source", "chain"):
        if leg not in clean:
            raise ValueError(
                f"provenance must carry {{source, chain, time}} — "
                f"missing {leg!r} (§5.0)")
    return clean


def _normalize_aware_utc(
    value: object, *, field: str, allow_str: bool = False
) -> datetime:
    """Validate an exact timezone-aware `datetime` (or strict ISO-8601 exact
    `str` when `allow_str=True`), enforce PostgreSQL `[-15:59, +15:59]` offset
    bounds, evaluate `utcoffset()` at most ONCE, and return a plain-UTC
    `datetime` without calling `.isoformat()` on untrusted `tzinfo` (#3262)."""
    if type(value) is datetime:
        dt = value
    elif allow_str and type(value) is str:
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError(f"{field} must not contain control characters")
        if _STRICT_ISO_TS.match(value) is None:
            raise ValueError(
                f"{field} must be a strict timezone-aware ISO-8601 timestamp"
            )
        try:
            dt = datetime.fromisoformat(value)
        except ValueError:
            raise ValueError(
                f"{field} must be a strict timezone-aware ISO-8601 timestamp"
            ) from None
    else:
        msg = (
            f"{field} must be a timezone-aware datetime or strict ISO-8601 string"
            if allow_str
            else f"{field} must be a timezone-aware datetime"
        )
        raise ValueError(msg)
    if dt.tzinfo is None:
        raise ValueError(f"{field} must be a timezone-aware timestamp")
    try:
        offset = dt.utcoffset()
    except Exception:
        raise ValueError(f"{field} has an invalid timezone offset") from None
    if type(offset) is not timedelta:
        raise ValueError(f"{field} must be a timezone-aware timestamp")
    if offset < -_MAX_PG_TZ_OFFSET or offset > _MAX_PG_TZ_OFFSET:
        raise ValueError(
            f"{field} timezone offset must be within [-15:59, +15:59]"
        )
    naive = datetime(
        dt.year, dt.month, dt.day,
        dt.hour, dt.minute, dt.second, dt.microsecond,
    )
    try:
        return (naive - offset).replace(tzinfo=timezone.utc)
    except OverflowError:
        raise ValueError(f"{field} overflows UTC datetime range") from None


def _normalize_occurred_at(occurred_at: object) -> datetime | None:
    """Validate and normalize `occurred_at` (exact `str`, exact `datetime`, or
    `None`), enforcing PG `[-15:59, +15:59]` bounds and single `utcoffset()`
    evaluation when timezone-aware (#3262)."""
    if occurred_at is None:
        return None
    if type(occurred_at) is str:
        if any(ord(c) < 32 or ord(c) == 127 for c in occurred_at):
            raise ValueError("occurred_at must be an ISO-8601 timestamp")
        try:
            occurred_at.encode("utf-8")
            dt = datetime.fromisoformat(occurred_at)
        except (ValueError, UnicodeEncodeError):
            raise ValueError(
                "occurred_at must be an ISO-8601 timestamp"
            ) from None
    elif type(occurred_at) is datetime:
        dt = occurred_at
    else:
        raise ValueError("occurred_at must be a timestamp or None")
    if dt.tzinfo is None:
        return datetime(
            dt.year, dt.month, dt.day,
            dt.hour, dt.minute, dt.second, dt.microsecond,
        )
    return _normalize_aware_utc(dt, field="occurred_at", allow_str=False)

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


def _verdicts(content_text: str | None,
              source_channel: str | None) -> tuple[bool, bool]:
    """(the tripwire's verdict, the reserved word's) — the ONE place both
    are read (door 4784's B1). `intake_report`'s hold, lane floor and two
    sealed verdicts read this pair; `engages`, and through it the damper's
    lane and carve-out, the quarantine's lane and the SMS reply, read it
    too. So, given the same text and channel, none of them can judge it
    differently from the hold; a caller that passes no channel reads the
    web's answer (`damper.priority_of`'s docstring names that cost)."""
    if content_text is not None and type(content_text) is not str:
        raise ValueError("content_text must be an exact str or None")
    if source_channel is not None and type(source_channel) is not str:
        raise ValueError("source_channel must be an exact str or None")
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
                  report_id=None) -> dict[str, str]:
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
    # Canonicalize tenant_id BEFORE any SQL (#3263, #3716): rejects
    # CrossTenantStr subclasses, uninitialized UUIDs, HostileRepr, huge ints,
    # and raw `urn:uuid:` strings before touching the connection.
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")

    with conn.transaction():
        # Prove session tenancy FIRST inside the transaction (#3263) so
        # pre-tenancy validation inversions cannot leak schema/input errors
        # before tenancy refusal and `autocommit=False, IDLE` never leaks
        # dirty `INTRANS` on refusal.
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
        if type(intake_priority) is not str or intake_priority not in PRIORITY_ORDER:
            raise ValueError("unknown intake_priority")
        if type(source_channel) is not str or source_channel not in _ALLOWED_CHANNELS:
            raise ValueError("unknown source_channel")
        if type(verification_tier) is not str or verification_tier not in _ALLOWED_TIERS:
            raise ValueError("unknown verification_tier")
        reporter_ref = _require_storable_text(
            reporter_ref, field="reporter_ref", allow_none=True
        )
        content_text = _require_storable_text(
            content_text, field="content_text", allow_none=True
        )
        if report_id is not None:
            report_id = _require_canonical_uuid(report_id, field="report_id")
        occurred_at = _normalize_occurred_at(occurred_at)
        normalized_arrived_at: datetime | None = None
        arrived_is_aware = False
        if arrived_at is not None:
            if type(arrived_at) is not datetime:
                raise ValueError("arrived_at must be a datetime or None")
            if arrived_at.tzinfo is not None:
                normalized_arrived_at = _normalize_aware_utc(
                    arrived_at, field="arrived_at", allow_str=False
                )
                arrived_is_aware = True
            else:
                normalized_arrived_at = datetime(
                    arrived_at.year, arrived_at.month, arrived_at.day,
                    arrived_at.hour, arrived_at.minute, arrived_at.second,
                    arrived_at.microsecond,
                )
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
        provenance = _materialize_provenance(provenance)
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
            "time", (normalized_arrived_at or datetime.now(timezone.utc)).isoformat())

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
        if source_channel == RESERVED_WORD_CHANNEL:
            # Why a text was held, as the tripwire's verdict is sealed: a
            # version and a boolean, never the word.
            payload["reserved_word"] = {"version": RESERVED_WORD_VERSION,
                                        "hit": rw}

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
                "RETURNING report_id, received_at",
                (report_id, tenant_id, card_id, source_channel, reporter_ref,
                 verification_tier, content_text, occurred_at,
                 json.dumps(provenance, allow_nan=False), intake_priority))
            report_id, received_at = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.received', %s)",
                (tenant_id, card_id, json.dumps(payload, allow_nan=False)))
        if content_text:
            # #854: attach the campus's active institutional retention schedule
            # in the same atomic transaction (no-op when unconfigured).
            from packages.spine.retention import attach_report_clock
            clock_start = (
                normalized_arrived_at if arrived_is_aware else received_at
            )
            attach_report_clock(
                conn, tenant_id=tenant_id, report_id=str(report_id),
                started_at=clock_start)
    return {"card_id": str(card_id), "report_id": str(report_id)}
