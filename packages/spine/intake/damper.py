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
# SCOPE, DECLARED HONESTLY — the law has FIVE legs, and one of them is
# NOT closed here:
#
#   **SEC-5 REMAINS OPEN.** The law's rate-limit clause names two
#   targets: `unverified` intake AND **safety-desk handoff issuance**.
#   Only the first is damped here. The §5.8 handoff is unbuilt, so it
#   cannot be limited yet — but SEC-5's actual mechanism is
#   *per-tripwire handoff-with-human-confirmation*, and leg 5's priority
#   ordering CONCENTRATES that attack: a flood seeded with emergency
#   words drains first and becomes handoffs first. So this commit damps
#   the volume and re-points the residue; it does not close SEC-5.
#   Closing it is the §5.8 slice's obligation, recorded in the ledger.
#
# THE GROWTH CONDITION, NAMED (door R3): the backlog clears only while
# arrivals stay UNDER the cap. Above it the queue grows without bound
# and the surface's "it will be picked up" stops being true — that
# threshold is precisely what leg 4's Registry-seeded alarm exists to
# catch, and `overflow_age_seconds` is the reading it will use. Until
# the founder ratifies the number, the age is observable and the
# condition is written down; it is not pretended away.
#
# ponytail: `drain_overflow(limit=N)` is uncapped by the window on
# purpose — a future STANDING worker must impose its own rate, or it
# re-opens the desk-side flood this cap exists to damp. Docketed with
# the worker.
#
# The remaining out-of-scope legs (this lands legs 2a, 3 and 5):
# the content-keyed near-duplicate throttle (leg 1) needs a short-clock
# key store keyed BEFORE a report exists — `intake_meta.report_meta` is
# keyed by report_id and cannot serve it — so it needs **migration
# 0009** (0008 is the read-path indexes) and lands as its own
# door-sized commit inside G-13. The queue-age ALARM (leg 4) needs a
# founder-ratified Registry seed and the pager wire; §5.8's handoff is
# unbuilt, so there is nothing to page yet — the seed is parked as Q-6
# with ranked recommendations, and `overflow_age_seconds` here makes
# the age observable, which is the half that can be honest without his
# number. Both are recorded in the ledger, not silently deferred.
import hashlib
import json
import re
import unicodedata
from datetime import datetime

import psycopg

from packages.spine.intake.intake import PRIORITY_ORDER, intake_report
from packages.spine.intake.tripwire import tripwire_hit

# Registry seeds — founder-ratifiable values, named here so his number
# replaces a constant rather than a design.
ADMISSION = {
    "unverified_per_window": 20,
    "window_seconds": 60,
}

# The law's claim order (W5-P2), DECLARED — never passed as a query
# parameter again. It appears in three places that must agree: here,
# inline in `_CLAIM_SQL` below, and in 0008's index expression. All
# three are pinned together by `test_claim_order_matches_the_law`,
# because the repo already learned this lesson one migration over —
# 0003's CHECK lists are pinned to the statespec enums with the comment
# "hand-verified once is free to drift silently; this is not."

# Registry seeds for the CONTENT-KEYED throttle (§5.0 step 4's first
# clause) — founder-ratifiable, named so his number replaces a constant
# rather than a design, exactly as ADMISSION is.
BURST = {
    # The 1st report IS the report; the 2nd is CORROBORATION; the 3rd
    # and beyond are a burst. Deliberately generous at the low end:
    # collapsing a second independent witness is the expensive mistake,
    # and queueing is cheap.
    "identical_tolerance": 2,
    # "expires with the burst" (§18) — every hit pushes this out, so the
    # key lives exactly as long as the burst continues and no longer.
    "window_seconds": 60,
}

_PUNCT_EDGE = re.compile(r"^\W+|\W+$", re.UNICODE)
_SPACE = re.compile(r"\s+")


def _ignorable(c: str) -> bool:
    """Carries no meaning a reader could see: format chars and the
    variation selectors. NEVER a nonspacing mark — in Thai, Devanagari,
    Hebrew and Arabic those ARE the word."""
    o = ord(c)
    return (unicodedata.category(c) == "Cf"
            or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF)

# How many queued submissions a single arrival may carry forward.
_DRAIN_BATCH = 3

# THE WORLD, not the row. PUBLIC: the standing worker must classify
# failures by the same rule the drain does, and one definition is the
# only way that stays true.
# A failure of this class says nothing about the
# submission, so the row stays queued and claimable and drains when the
# world recovers. psycopg's own definition of InterfaceError is "an
# error related to the database INTERFACE rather than the database
# itself"; OSError subsumes TimeoutError and ConnectionError.
# SystemExit and KeyboardInterrupt are BaseException and slip past
# `except Exception` by construction, which is the behaviour we want.
# Everything OUTSIDE this set — DataError, IntegrityError,
# ProgrammingError, ValueError, KeyError, TypeError — is row-shaped, and
# stays poison. Widening here must never narrow that.
WORLD = (psycopg.OperationalError, psycopg.InternalError,
          psycopg.InterfaceError, OSError, MemoryError)

# A model-free floor heuristic — NOT language identification. §5.1's LEP
# handling is post-intake and model-fed; this only decides QUEUE ORDER.
# BOTH its error directions are named honestly, because the earlier
# comment claimed only one (door F7):
#   · terse English ("Broken window third floor east wing") trips the
#     ratio and is drained EARLY — harmless to that reporter, but it
#     dilutes the lane, so the ratio stays deliberately low;
#   · a SHORT unaccented non-English report ("La puerta no cierra")
#     falls under the word floor and is drained as `normal` — a real
#     miss, in the starvation class this leg exists to prevent. The
#     floor is 6 words because below that a stopword ratio is noise,
#     not signal. Closing that gap needs the content-key store (leg 1)
#     or the model (§5.1), and it is docketed, not pretended away.
_COMMON_EN = {
    "the", "a", "an", "is", "in", "on", "and", "to", "of", "it",
    "there", "not", "at", "my", "we", "for", "with", "this", "that",
    "has", "was", "are", "be", "from", "by", "about", "out", "up",
    "if", "can", "will", "please", "help", "i", "he", "she", "they",
    "you", "were", "been", "near", "under", "over", "into",
}


# Door F7: an iOS smart apostrophe, an em dash or an emoji is NOT
# language evidence, and flooding the LEP lane with ordinary
# mobile-typed English dilutes the very floor W5-P2 built. Normalise
# those away first — but NEVER fold accents (tripwire._fold does, which
# is why it cannot be reused here): the accent IS the signal.
_TYPOGRAPHIC = str.maketrans({
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2014": "-", "\u2013": "-", "\u2026": "...",
})


def _script_evidence(text: str) -> bool:
    t = text.translate(_TYPOGRAPHIC)
    t = "".join(c for c in t
                if not unicodedata.category(c).startswith("S"))
    return any(unicodedata.combining(c) or ord(c) > 0x24F
               for c in unicodedata.normalize("NFD", t))


def _looks_lep_or_low_confidence(text: str) -> bool:
    if _script_evidence(text):
        return True  # non-Latin-1 script or genuinely accented text
    words = [w.strip(".,;:!?¿¡\"'").lower() for w in text.split()]
    if not words:
        return True
    # A short sentence carries too few function words to judge: "An
    # ordinary report about a door" is plain English with one hit. Below
    # the floor, only script evidence decides — guessing from ratio here
    # would mis-order the queue on sentence length, which is not a
    # language signal at all.
    if len(words) < 6:
        return False
    hits = sum(1 for w in words if w in _COMMON_EN)
    return (hits / len(words)) < 0.15


def _priority_of(content_text: str) -> str:
    if tripwire_hit(content_text):
        return "tripwire_lexicon"
    if _looks_lep_or_low_confidence(content_text):
        return "lep_low_confidence"
    return "normal"


ALLOWED_CHANNELS = {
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


def _validate(*, source_channel: str, verification_tier: str,
              content_text, provenance, occurred_at=None) -> None:
    if source_channel not in ALLOWED_CHANNELS:
        raise ValueError(f"unknown source_channel {source_channel!r}")
    if verification_tier not in _ALLOWED_TIERS:
        raise ValueError(f"unknown verification_tier {verification_tier!r}")
    # Refused BY DESIGN rather than by accident: without this, a null
    # body reached an AttributeError deep inside the priority
    # computation, after the lock and after the drain.
    if not isinstance(content_text, str) or not content_text.strip():
        raise ValueError("content_text must be a non-empty string")
    # Door R4-B: entry validated 3 of the 5 fields it persists, so a bad
    # provenance was accepted and the reporter was told "queued — it
    # will be picked up" when it silently never would be. Refuse it
    # while the reporter is still there to be told.
    if not isinstance(provenance, dict):
        raise ValueError("provenance must be an object (§5.0)")
    for leg in ("source", "chain"):
        if leg not in provenance:
            raise ValueError(
                f"provenance must carry {{source, chain, time}} — "
                f"missing {leg!r} (§5.0)")
    # Door R5-B: R4-B named provenance AND occurred_at; I moved only
    # one, so a bad timestamp still enqueued and the reporter was told
    # "queued" for something that would only ever dead-letter.
    if occurred_at is not None:
        if isinstance(occurred_at, str):
            try:
                datetime.fromisoformat(occurred_at)
            except ValueError:
                raise ValueError(
                    "occurred_at must be an ISO-8601 timestamp") from None
        elif not isinstance(occurred_at, datetime):
            raise ValueError("occurred_at must be a timestamp or None")


# THE TWO HOT STATEMENTS, as constants — because a plan test that
# explains a COPY of the query proves nothing about the query. These are
# the statements the damper issues on the arrival path, and
# `test_admission_count_is_indexed_at_flood_scale` /
# `test_drain_claim_is_indexed_at_flood_scale` EXPLAIN these exact
# strings. Change one and the plan test moves with it by construction.
_ADMISSION_COUNT_SQL = (
    "SELECT count(*) FROM spine.reports "
    "WHERE tenant_id = %s AND source_channel = %s "
    "AND verification_tier = 'unverified' "
    "AND received_at > now() - make_interval(secs => %s)")

# The claim reads the queue in the LAW's order — tripwire-lexicon, then
# LEP/low-confidence, then normal (W5-P2). That order is not the text
# collation's, so it is carried by `array_position`.
#
# THE LIST IS WRITTEN HERE, INLINE, AND NOT BOUND AS A PARAMETER — and
# that is the whole design, not a formatting choice. It is a constant of
# the LAW, never caller input, so nothing is gained by binding it and
# one large thing is lost: no index can serve an ORDER BY on a function
# of a bound parameter, and the plan stayed a full scan plus a sort of
# the tenant's entire queue, per row claimed, on the arrival path. Bound
# it and 0010's `intake_overflow_claim_by_channel` silently stops
# being used.
#
# The alternative — moving the order into an ENUM so the ORDER BY could
# be two plain columns — was written and REFUSED at the door, on the
# ground that matters more than the plan: with the order in the TYPE, an
# old schema under new code sorts alphabetically, which puts the
# EMERGENCY LAST, silently, while every call returns success. With the
# order in the STATEMENT, a schema skew can only make this claim SLOW.
# Never trade a loud failure for a quiet one to buy a prettier query.
#
# AND IT IS SCOPED TO ONE CHANNEL (0010). The cap is
# `tenant × channel × tier × window`; a claim scoped only to `tenant`
# forced every caller to decide a PER-CHANNEL budget for rows it could
# not aim, which admits exactly two moves and both are defects — guess
# high and the cap multiplies, guess low and a channel at its cap
# freezes every other channel's queue. Nine cures oscillated between
# those horns before the axis was fixed here instead.
_CLAIM_SQL = (
    "SELECT overflow_id, payload, priority, enqueued_at "
    "FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s "
    "AND (not_before IS NULL OR not_before <= now()) "
    "ORDER BY array_position("
    "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], "
    "priority), enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED")


# The backlog read, BOUNDED (door P2-1). The first version of this
# counted the tenant's whole queue and the migration excused it as an
# unfixable O(queue) ceiling — "a counter table would be a second source
# of truth". That was a false dichotomy: the damper never needs the
# COUNT, only the predicate `landed + queued >= cap`, so counting past
# `cap` buys nothing. Capping the count at `cap` is DECISION-IDENTICAL,
# provably: if queued >= cap then landed + cap >= cap holds for every
# landed >= 0, exactly as landed + queued >= cap does; and if
# queued < cap the two are the same number. `queued` is used in that
# comparison and nowhere else — `headroom` reads only `landed`.
#
# It mattered because `window_counts` runs TWICE per submission, so
# unbounded it made the defence's own work Θ(arrivals × queue) — growing
# quadratically in the flood, which is the disqualifying property this
# whole slice exists to remove.
_BACKLOG_COUNT_SQL = (
    "SELECT count(*) FROM ("
    "SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s LIMIT %s) q")


def window_counts(conn, *, tenant_id: str,
                   source_channel: str) -> tuple[int, int]:
    """(landed_in_window, queued_backlog_bounded_at_cap).

    Returned SEPARATELY, and that separation is load-bearing (door
    R2-1): the backlog is pressure for the ADMISSION decision, but it
    must never gate the DRAIN, or a queue at or past the cap can never
    empty and one flood bricks member intake forever.

    The backlog reading SATURATES at `cap` — see `_BACKLOG_COUNT_SQL`.
    It is a pressure signal, not a census. Said exactly (door F5): after
    the saturation NOTHING here reads the queue's true SIZE, and
    `overflow_age_seconds` does not either — it reads the queue's AGE,
    which is the quantity leg 4's alarm watches. That is defensible
    (every row is visibly in the table; nothing is lost) but it is not
    the same quantity, and the two must not be spoken of as one.
    """
    secs = ADMISSION["window_seconds"]
    cap = ADMISSION["unverified_per_window"]
    with conn.cursor() as cur:
        cur.execute(_ADMISSION_COUNT_SQL, (tenant_id, source_channel, secs))
        landed = cur.fetchone()[0]
        # NO age filter (door F1): an old backlog is still load. With
        # a window filter here, an unbounded queue stopped registering
        # after 60s and the door reopened at full rate while the queue
        # grew forever.
        cur.execute(_BACKLOG_COUNT_SQL, (tenant_id, cap))
        queued = cur.fetchone()[0]
    return landed, queued


def content_key(text: str) -> bytes:
    """A stable digest of the NORMALISED report body.

    Not a person-key and not a re-identifier: derived from the words
    alone, living behind the sequestration wall on a short clock. See
    0011's header for why it carries no salt.

    HOW NEAR IS "NEAR": not very, and the law knows it. This collapses
    THE SAME REPORT arriving repeatedly — not two people describing one
    event in their own words. That is not a gap being smuggled past;
    §5.0 step 4 names the evasion and its answer in one breath —
    "varied-content reports evade the content-keyed throttle" — which is
    precisely why the structural rate limit exists alongside it. This
    clause is the cheap first line; the cap is the backstop.
    """
    # CASEFOLD FIRST. `"İ".casefold()` is `i` + U+0307, a COMBINING
    # mark — so a strip that ran before casefold left casefold's own
    # output untouched and `İstanbul` never matched `istanbul`.
    t = unicodedata.normalize("NFKC", text).casefold()
    # DROP ONLY WHAT CARRIES NO MEANING. The first version dropped every
    # `Mn` (nonspacing mark), and a door showed what that costs: NFKC
    # composes Latin accents, so English and Spanish were unharmed and
    # the damage fell ENTIRELY on scripts where marks are LEXICAL.
    # Thai มีเสือในอาคาร ("there is a TIGER in the building") and
    # มีเสื้อในอาคาร ("there is a SHIRT in the building") collapsed to one
    # key. So did ประตูไม่ล็อค and ประตูไมล็อค — the NEGATION. So did
    # Devanagari कर्म/करम, Hebrew niqqud and Arabic harakat.
    #
    # Three mechanisms aimed at one population at once: the tripwire
    # lexicon is EN+ES only, so a non-English emergency is not carved
    # out of the throttle; the mark-strip made false collapse likely for
    # exactly those bodies; and a collapsed row is `lep_low_confidence`,
    # the lane W5-P2 built so that "an unverified LEP report could
    # starve at the intake layer" would not happen. Format characters
    # and variation selectors carry no meaning; marks do.
    t = "".join(c for c in t if not _ignorable(c))
    # Whitespace REMOVED, not collapsed: a zero-width space between
    # words leaves no space at all once dropped, so `the<ZWSP>gate` must
    # normalise the same as `the gate`.
    t = "".join(t.split())
    stripped = _PUNCT_EDGE.sub("", t)
    # …and when normalising leaves NOTHING, the body is its own key: an
    # all-symbol body (`!!!`, `🔥🔥🔥`) or an all-invisible one otherwise
    # hashed the empty string and every such report shared one key.
    return hashlib.sha256((stripped or t or text).encode("utf-8")).digest()


def record_content_key(conn, *, tenant_id: str, source_channel: str,
                       key: bytes) -> int:
    """Count this content within its burst; return how many times seen.

    **THE CALLER MUST HOLD the arrival path's advisory lock for this
    tenant × channel.** Not a style note: a door built the schedule that
    proves it. Without the lock, transaction B's expiry DELETE cannot
    see transaction A's uncommitted row, so B's `ON CONFLICT` lands on a
    row already expired at B's `now()` and returns 2 where 1 is correct
    — an expired burst still counting. This function is public and
    `worker.py` is the obvious next caller, so the requirement is stated
    here rather than left in the caller's shape.

    The CASE restores that safety belt. I deleted it once, having
    reasoned that the DELETE above removes every expired row so the
    conflict can only hit a live one. That reasoning was right about the
    LOCKED path and wrong in general — a DELETE only removes what its
    own snapshot can see. Recording the correction rather than the
    conclusion: the branch is reachable, and "I sabotaged it and nothing
    failed" proved only that the suite runs serially.

    THE EXPIRY DELETE IS SCOPED TO THIS ROW, and that is a retreat made
    on purpose. Tenant-wide it took row locks across EVERY channel and
    held them for the rest of `submit_report`'s transaction — measured
    blocking an `outage_page` arrival 1.71s behind a `member_web` one —
    which is the exact cross-channel coupling 0010 and the worker exist
    to abolish. A PK seek cannot do that. What the retreat costs is
    honest and named in `sweep_expired_keys`: the write path can only
    ever enforce the clock for the key it touches.
    """
    secs = BURST["window_seconds"]
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO intake_meta.content_keys "
            "(tenant_id, source_channel, content_key, expires_at) "
            "VALUES (%s, %s, %s, now() + make_interval(secs => %s)) "
            "ON CONFLICT (tenant_id, source_channel, content_key) "
            "DO UPDATE SET seen_count = CASE "
            "  WHEN content_keys.expires_at < now() THEN 1 "
            "  ELSE content_keys.seen_count + 1 END, "
            "expires_at = now() + make_interval(secs => %s) "
            "RETURNING seen_count",
            (tenant_id, source_channel, key, secs, secs))
        return cur.fetchone()[0]


def headroom(conn, *, tenant_id: str, source_channel: str) -> int:
    """How many more `unverified` reports this window admits.

    ONE definition, because there were briefly two: the standing worker
    recomputed `cap - landed` for itself, so a change to the admission
    rule would have moved the arrival path and left the worker damping
    to the old law. The law's arithmetic lives here and both callers ask.
    """
    landed, _queued = window_counts(conn, tenant_id=tenant_id,
                                    source_channel=source_channel)
    return ADMISSION["unverified_per_window"] - landed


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
    # Validate BEFORE anything is enqueued (door R2-2's root cause): the
    # overflow path used to accept unvalidated input, so the queue could
    # hold a row the drain would choke on forever — and that choke landed
    # on whichever member happened to arrive next.
    _validate(source_channel=source_channel,
              verification_tier=verification_tier,
              content_text=content_text, provenance=provenance,
              occurred_at=occurred_at)
    # Parse ONCE (door R6): `fromisoformat` accepts shapes `timestamptz`
    # does not (ISO week dates), so validating the string and then
    # persisting the same string let entry and storage disagree — the
    # reporter was told "queued" for something that could only
    # dead-letter. Normalising here makes the two speak one dialect by
    # construction, which shuts the class rather than the instance.
    if isinstance(occurred_at, str):
        occurred_at = datetime.fromisoformat(occurred_at)

    # ponytail: the advisory lock serialises admission per
    # tenant × channel — measured ~7ms per queued submission, so ~7s at
    # 1000-way concurrency, and `hashtext` is int4 so two keys can
    # collide and serialise against each other (harmless to
    # correctness). Known ceiling, named rather than discovered later;
    # the upgrade path is a partitioned counter if a tenant ever
    # approaches it.
    # ONE DECISION, ONE LOCK (door F6): the read-then-write was a
    # check-then-act race — 40 simultaneous submissions each read a load
    # below the cap and all admitted, so the real cap was cap + workers.
    # A transaction-scoped advisory lock keyed on the SAME structural
    # axis as the limiter itself (tenant × channel — never a person)
    # makes the decision serial without a lock table.
    cap = ADMISSION["unverified_per_window"]
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{tenant_id}:{source_channel}",))

        # OPPORTUNISTIC DRAIN (door F1): the surface promises a queued
        # report "will be picked up", and until this, nothing picked it
        # up — a queue with no drainer is a dropped intake wearing a
        # receipt. There is no standing worker yet (the procrastinate
        # runner is a declared dependency, not a running process —
        # docketed), so the door carries a little of the queue forward
        # whenever the flood leaves headroom. The queue therefore flows
        # as soon as the surge eases, and the backlog itself keeps the
        # door damped until it does.
        landed, _queued = window_counts(conn, tenant_id=tenant_id,
                                         source_channel=source_channel)
        # Gated on LANDED only (door R2-1) — the backlog must not block
        # the drain that empties it.
        headroom = cap - landed
        if headroom > 0:
            # A poisoned queue row must never take down the ARRIVING
            # member's report (door R2-2): fold.py quarantines poison and
            # keeps going; so does this.
            _drain_locked(conn, tenant_id=tenant_id,
                          source_channel=source_channel,
                          limit=min(_DRAIN_BATCH, headroom))

        landed, queued = window_counts(conn, tenant_id=tenant_id,
                                        source_channel=source_channel)

        # §5.0 step 4's FIRST clause: a burst of near-duplicates is
        # COLLAPSED. It cannot mean DISCARDED — the same step says
        # "overflow visibly queued and never dropped… no report is ever
        # silently lost; a dropped intake is a P1 incident by
        # definition" — so a near-duplicate past the tolerance is moved
        # OFF THE FAST PATH AND INTO THE QUEUE: visibly queued, drained
        # in the law's order, never lost. That protects the fast path,
        # and therefore the safety desk, from a same-content burst.
        #
        # The OTHER half of "collapsed" — many reports becoming ONE desk
        # item carrying a corroboration count — needs §5.2's card merge,
        # which is unbuilt. This lands the admission half and says so.
        #
        # **THE SAFETY CARVE-OUT, and the most important line in this
        # leg: a tripwire-lexicon hit is NEVER content-throttled.** Two
        # people reporting "there is a fire in the west stairwell"
        # inside one minute is CORROBORATION OF AN EMERGENCY, and
        # queueing the second because it resembles the first would be
        # exactly backwards on the gravest path this system has.
        #
        # That carve-out is safe, and here is WHY rather than an
        # assurance that it is: the structural cap still binds every one
        # of those reports. The carve-out removes only the `burst` term
        # below — `landed + queued >= cap` is untouched — so a flood of
        # identical emergency-worded junk still lands at most `cap` per
        # window and the desk's load is unchanged. What it buys is that
        # the SECOND genuine witness to a fire is not treated as noise.
        # What it costs is nothing the cap was not already paying for.
        # …and NOT once the cap has already decided (door P3-10): under
        # the varied-content flood the law says evades this throttle,
        # the only measurable output was hundreds of digests of members'
        # words written into the sequestered store for content that will
        # never repeat. Write nothing the decision cannot use.
        burst = 0
        if (verification_tier == "unverified" and landed + queued < cap
                and not tripwire_hit(content_text)):
            burst = record_content_key(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                key=content_key(content_text))
        # ONCE. `_priority_of` was evaluated only on the overflow
        # branch (and twice on it), so a report ADMITTED on the fast
        # path — the common case, and every case when there is no flood
        # — carried no tier at all and §5.1a(iv)'s floor had nothing to
        # sort by. Two call sites on two branches can also disagree.
        priority = _priority_of(content_text)
        damped = (verification_tier == "unverified"
                  and (landed + queued >= cap
                       or burst > BURST["identical_tolerance"]))
        if not damped:
            out = intake_report(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                reporter_ref=reporter_ref,
                verification_tier=verification_tier,
                content_text=content_text, provenance=provenance,
                occurred_at=occurred_at, intake_priority=priority)
            return {"disposition": "admitted", **out}

        payload = {
            "source_channel": source_channel, "reporter_ref": reporter_ref,
            "verification_tier": verification_tier,
            "content_text": content_text, "provenance": provenance,
            "occurred_at": occurred_at.isoformat() if hasattr(
                occurred_at, "isoformat") else occurred_at,
        }
        # A row the BURST collapsed is not claimable until that burst
        # expires (0012); a row the CAP queued is claimable at once.
        # Without this the throttle shed exactly one report ever,
        # because the next arrival's opportunistic drain re-landed it.
        # …and NEVER for a lane the law protects. Deferral pushes a row
        # behind every claimable one, so deferring an
        # `lep_low_confidence` row reinstates exactly the starvation
        # W5-P2 exists to prevent — measured: an LEP row queued FIRST
        # lost to five later `normal` rows. A tripwire row is already
        # carved out of the burst count entirely; this carves out the
        # other protected lane from the DEFERRAL.
        deferred = (burst > BURST["identical_tolerance"]
                    and priority == "normal")
        with conn.cursor() as cur:
            cur.execute(
                # `source_channel` is GENERATED from the payload (0010)
                # and must NOT be written here: ONE source of truth, so
                # the sweep and the drain can never disagree about what
                # channel a row belongs to.
                "INSERT INTO spine.intake_overflow "
                "(tenant_id, payload, priority, not_before) "
                "VALUES (%s, %s, %s, CASE WHEN %s THEN "
                "now() + make_interval(secs => %s) END) "
                "RETURNING overflow_id",
                (tenant_id, json.dumps(payload), priority, deferred,
                 BURST["window_seconds"]))
            overflow_id = cur.fetchone()[0]
    return {"disposition": "overflowed", "overflow_id": str(overflow_id)}


def drain_overflow(conn, *, tenant_id: str, source_channel: str,
                   limit: int = 20) -> list[dict]:
    """Drain ONE CHANNEL in the law's own order — atomically, row by row.

    `source_channel` is REQUIRED (0010): the cap is per channel, so a
    claim that could not be aimed at one forced every caller to guess a
    budget, and both possible guesses were defects.

    EACH row is CLAIMED and LANDED and REMOVED inside ONE transaction
    (door F3): `FOR UPDATE SKIP LOCKED` so two drainers can never take
    the same row, and the landing + the removal commit together so no
    crash schedule can land a report twice. A duplicate in the
    INSERT-only chain can never be removed, so it must never be written.

    The row is DELETED rather than stamped (door F4): once the typed
    Report and its sealed event exist, THEY are the record — leaving the
    payload behind would keep the reporter's words and contact in a
    table no crypto-shred touches.
    """
    return _drain_locked(conn, tenant_id=tenant_id,
                         source_channel=source_channel, limit=limit)


def _drain_locked(conn, *, tenant_id: str, source_channel: str,
                  limit: int) -> list[dict]:
    drained = []
    for _ in range(limit):
        claimed: dict = {}
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(_CLAIM_SQL,
                                (tenant_id, source_channel))
                    row = cur.fetchone()
                if row is None:
                    claimed["empty"] = True
                else:
                    overflow_id, payload, priority, queued_at = row
                    claimed["id"] = overflow_id
                    claimed["payload"] = payload
                    out = intake_report(
                        conn, tenant_id=tenant_id,
                        source_channel=payload["source_channel"],
                        reporter_ref=payload.get("reporter_ref"),
                        verification_tier=payload["verification_tier"],
                        content_text=payload["content_text"],
                        provenance=payload["provenance"],
                        # door F5: the reporter's own "when" survives.
                        occurred_at=payload.get("occurred_at"),
                        # …and so does the moment WE first received it:
                        # the queue row's own enqueued_at, sealed into
                        # provenance.time. The row is deleted moments
                        # later (door F4), so this is the last chance to
                        # keep it anywhere at all.
                        arrived_at=queued_at,
                        # The row's own tier — but NOT for the reason
                        # this comment first gave. It said "after a
                        # shred it would judge empty text", and at the
                        # DRAIN that is false: there is no card and no
                        # envelope yet, so no shred can have happened,
                        # and the member's words are right here in
                        # `payload["content_text"]`. A rule that is
                        # right for a READ was imported into a WRITE
                        # whose input is present.
                        #
                        # It stays because the queue's own judgment is
                        # what the law's claim order already used, and
                        # `intake_report` now FLOORS it upward against a
                        # fresh tripwire check — which is what actually
                        # protects a report the lexicon learned about
                        # while it sat in the queue.
                        intake_priority=priority)
                    with conn.cursor() as cur:
                        cur.execute(
                            "DELETE FROM spine.intake_overflow "
                            "WHERE overflow_id = %s", (overflow_id,))
                    drained.append({"priority": priority,
                                    "overflow_id": str(overflow_id),
                                    **out})
        except Exception as exc:  # the row is poison, not the queue
            # TWO axes, and they narrow in OPPOSITE directions (doors
            # R3-A and R4-A). Over data SHAPES the catch must be WIDE:
            # any payload the store rejects is poison. Over failure
            # CLASS it must be NARROW: an OperationalError/InternalError
            # is the WORLD failing, not the row — a lock wait (what
            # ALTER TABLE, CREATE INDEX and VACUUM FULL all take), a
            # deadlock, a serialisation failure, a shutdown. Filing one
            # of those as "undrainable" DELETES a good member's report
            # and asserts something about the data the code has no
            # basis for. Leave it queued and claimable; it will drain
            # when the world recovers.
            if "id" not in claimed or isinstance(exc, WORLD):
                raise
            # FRESH transaction: the row's own has already rolled back,
            # so the dead-letter write cannot ride it.
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.staging_quarantine "
                        "(tenant_id, staging_row, reason) "
                        "VALUES (%s, %s, %s)",
                        (tenant_id, json.dumps(
                            {"source": "spine.intake_overflow",
                             "overflow_id": str(claimed["id"]),
                             "payload": claimed["payload"]}),
                         f"undrainable intake_overflow row: "
                         f"{type(exc).__name__}"))
                    cur.execute(
                        "DELETE FROM spine.intake_overflow "
                        "WHERE overflow_id = %s", (claimed["id"],))
            continue
        if claimed.get("empty"):
            break
    return drained


def sweep_expired_keys(conn, *, tenant_id: str) -> int:
    """Delete every expired content key for this tenant. Returns count.

    THE CLOCK IS ONLY AS REAL AS WHATEVER CALLS THIS. 0011 claimed the
    short clock was "a REAL DELETION and not a column nobody enforces",
    and a door measured that claim false: the only DELETE lived inside
    `record_content_key`, which is called only for `unverified`
    non-tripwire arrivals. So the sweep stopped for a tenant that went
    quiet, a tenant whose traffic was verified-tier, and — worst — a
    tenant whose traffic was all emergency-worded, which is a campus IN
    AN EMERGENCY, when digests matter most. 300 expired digests of
    members' words, still stored. The carve-out had silently disabled
    the clock, and nobody had named the coupling.
    """
    with conn.cursor() as cur:
        cur.execute(
            "DELETE FROM intake_meta.content_keys "
            "WHERE tenant_id = %s AND expires_at < now()", (tenant_id,))
        return cur.rowcount


def sweep_unchanneled(conn, *, tenant_id: str, limit: int = 20) -> int:
    """Dead-letter queue rows that name no usable channel. Returns count.

    Such a row can never land — `intake_report` refuses an unknown
    channel — so it consumes no desk capacity and must never be charged
    against any channel's headroom.

    **THAT PREMISE USED TO SAY "TRUE BY CONSTRUCTION" AND IT WAS FALSE
    FOR TWO MIGRATIONS.** It read: *"true by construction only because
    the column is GENERATED from the payload (0010)"* — and being
    GENERATED only guarantees the column cannot disagree with the
    payload about a channel the EXPRESSION KNOWS. `0078` ratified
    `member_sms` on `spine.reports` and left 0010's `CASE` at its
    original six words, so a lawful `member_sms` submission past the cap
    was queued with a NULL column and destroyed by THIS function on the
    next tick — the identical harm the paragraph below memorialises,
    reopened on the founder's own SMS pivot and measured at tip on
    2026-08-14. `0100` widens the expression; `test_damper`'s totality
    witness referees all four homes of that vocabulary so the third
    recurrence fails a test instead of a person. The honest premise is
    therefore: this predicate is safe only while every ratified channel
    is in the expression, and something now checks that.

    When the column was merely COPIED, a lawful `member_web` payload
    with a NULL column reached this function and was deleted as poison,
    under a recorded reason that was a lie about it — ten real member
    reports, measured, in the ordinary deploy window. Never let this
    predicate read a column some other writer is responsible for
    filling. Before this it was invisible to a
    channel-scoped claim and sat forever with its age climbing; the
    first attempt at a cure instead widened the worker's lock and
    headroom set to ALL SIX channels for one such row, which let a
    single full channel freeze the whole tenant's queue. A row that
    cannot land does not belong in the rate path at all — it belongs in
    the dead-letter, which is where this puts it.
    """
    swept = 0
    for _ in range(limit):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT overflow_id, payload FROM spine.intake_overflow "
                    "WHERE tenant_id = %s AND source_channel IS NULL "
                    "ORDER BY enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED",
                    (tenant_id,))
                row = cur.fetchone()
                if row is None:
                    return swept
                overflow_id, payload = row
                cur.execute(
                    "INSERT INTO spine.staging_quarantine "
                    "(tenant_id, staging_row, reason) VALUES (%s, %s, %s)",
                    (tenant_id, json.dumps(
                        {"source": "spine.intake_overflow",
                         "overflow_id": str(overflow_id),
                         "payload": payload}),
                     "queue row names no usable source_channel"))
                cur.execute(
                    "DELETE FROM spine.intake_overflow "
                    "WHERE overflow_id = %s", (overflow_id,))
        swept += 1
    return swept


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
            "WHERE tenant_id = %s", (tenant_id,))
        val = cur.fetchone()[0]
    return float(val) if val is not None else None
