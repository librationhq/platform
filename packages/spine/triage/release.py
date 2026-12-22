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
act: a NAMED human logs their own try at reaching the person — what
was tried, in their words — which moves `engaged → contact_attempted` as a
person's own step; `confirm_handoff` follows as before. Each attempt is
sealed; only the first moves the overlay. It never claims a machine act, a
send, a reach or an artifact: it records a human's statement of their own
attempt, and nothing else.

**(J6, 2026-10-11 — the founder's ruling 246: the same act, for a web card
with no render confirmation from its page.)** A closed tab, a crash, a queued
report or an old bundle leaves a web card `engaged` with no render to move
it. Once its card is `UNRENDERED_MINUTES` old, with no contact the member
surface staged, `record_contact_attempt` accepts it exactly as a texted
card; younger, it refuses, because its page may still render, and says
when it opens. §5.8's order holds: a person asserts a contact, never the code.

**(bare-appeal-end, 2026-11-04 — the hand's decision: the
same act, on a third kind of card.)** An un-anchored
appeal holding a danger word births an `engaged` card with no report
(`packages/spine/appeal.py`), so no render can ever move it. `bare_appeal`
below reads that card, and `record_contact_attempt` accepts it as it accepts a
texted one; `confirm_handoff` follows as before, and the seat's own existing
`POST /cards/{id}/not-campus` is the only exit after it. No act here answers
the appeal: only a witnessed `appeal.answered` does."""
from __future__ import annotations

from contextlib import contextmanager
import json
from unittest.mock import Base as _MockBase
import uuid

from packages.spine.reasons import (
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.tenancy import assert_session_tenant

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except Exception:  # pragma: no cover
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None


_MISSING = object()


def _is_mock_sentinel(value: object) -> bool:
    return issubclass(type(value), _MockBase)


def _safe_canonical_uuid(value: object, *, field: str) -> str:
    """Canonicalize UUID input without invoking untrusted `__repr__`, echoing
    raw invalid caller values, or crashing on uninitialized/out-of-range
    `uuid.UUID` objects (#3494, #3641)."""
    if type(value) is uuid.UUID:
        try:
            v_int = value.int
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID, got malformed UUID"
            ) from None
        if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid UUID, got malformed UUID"
            )
        return str(uuid.UUID(int=v_int))
    if type(value) is not str:
        raise ValueError(
            f"{field} must be a valid UUID, got {type(value).__name__}"
        )
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _flag_is_set(val: object) -> bool:
    """Fail-closed check for boolean/integer connection flags (`closed`, `broken`):
    admits only absent (`_MISSING`), genuine `unittest.mock.Base` sentinels,
    exact `False`, or exact `int` `0` (#3494, #3641)."""
    if val is _MISSING or _is_mock_sentinel(val):
        return False
    if type(val) is bool:
        return val is not False
    if type(val) is int:
        return val != 0
    return True


def _safe_state_label(state: object) -> str:
    if type(state) is str:
        return repr(state)
    return f"<{type(state).__name__}>"


@contextmanager
def _write_transaction(conn):
    """Enter ``conn.transaction()`` after failing closed on None, closed,
    broken, missing-info, spoofed mock-module objects, or unhealthy
    (``INERROR``, ``ACTIVE``, ``UNKNOWN``, raw-int, non-enum) connections
    (#3297, #3494, #3641)."""
    if conn is None:
        raise RuntimeError(
            "triage release write refused: connection is None"
        )
    if _flag_is_set(getattr(conn, "closed", _MISSING)):
        raise RuntimeError(
            "triage release write refused: connection is closed"
        )
    if _flag_is_set(getattr(conn, "broken", _MISSING)):
        raise RuntimeError(
            "triage release write refused: connection is broken"
        )
    info = getattr(conn, "info", _MISSING)
    if info is None:
        raise RuntimeError(
            "triage release write refused: connection info is None"
        )
    if info is not _MISSING:
        tx_status = getattr(info, "transaction_status", _MISSING)
        if (
            _PgTransactionStatus is not None
            and not (_is_mock_sentinel(info) and _is_mock_sentinel(tx_status))
        ):
            if not (
                type(tx_status) is _PgTransactionStatus
                and (tx_status is _TX_IDLE or tx_status is _TX_INTRANS)
            ):
                status_desc = (
                    tx_status.name
                    if type(tx_status) is _PgTransactionStatus
                    else type(tx_status).__name__
                )
                raise RuntimeError(
                    "triage release write refused: connection transaction_status is "
                    f"{status_desc} (expected IDLE or INTRANS)"
                )
    with conn.transaction():
        yield


def confirm_handoff(conn, *, tenant_id: str, card_id: str,
                    actor_ref: str, reason: str) -> None:
    """`overlay_handoff_confirmed` — the named human's acknowledgment
    that the person reached the emergency channel. Releases the hold:
    after this, and only after this, an emergency card may terminate
    (0003's I2 CHECK stops blocking; `terminals_unblocked` goes true
    once the stale axis is also clear)."""
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    with _write_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _safe_canonical_uuid(card_id, field="card_id")
            actor_ref = require_visible_single_line(
                actor_ref,
                empty_message=(
                    "a handoff confirmation is a HUMAN act and carries the "
                    "human's name — an empty actor_ref is nobody's "
                    "acknowledgment"),
                field="actor_ref",
            )
            reason = require_visible_single_line(
                reason,
                empty_message=(
                    "a handoff confirmation carries its reason — 'how do we "
                    "know the person was handed off' is the whole record"),
                field="reason",
            )
            cur.execute(
                "UPDATE spine.cards SET overlay = 'handoff_confirmed' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = 'contact_attempted'",
                (tenant_id, card_id))
            if cur.rowcount != 1:
                cur.execute(
                    "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR UPDATE", (tenant_id, card_id))
                row = cur.fetchone()
                state = row[0] if row else "no such card"
                if type(state) is str and state == "contact_attempted":
                    cur.execute(
                        "UPDATE spine.cards SET overlay = 'handoff_confirmed' "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND overlay = 'contact_attempted'",
                        (tenant_id, card_id))
                    if cur.rowcount != 1:
                        raise RuntimeError(
                            "triage release write refused: card overlay could "
                            "not be updated to 'handoff_confirmed' under row lock"
                        )
                else:
                    # ~~"a handoff can be confirmed only after the deflection
                    # was actually rendered to the person"~~ — corrected
                    # 2026-10-01 (EM-1, ruling 126): a texted report's attempt
                    # is a named human's own record, so the tail names both.
                    # (2026-11-04, bare-appeal-end, the hand's decision: ~~"or, for a texted report, a named human's own
                    # recorded attempt"~~ — false of a never-rendered web card
                    # since J6 and of an appeal's bare card now; the act's own
                    # refusal names the kinds. The one sentence is split, none
                    # over 20 words. DRAFT — not seated (SR-5; the design round
                    # locks it, ruling 147).)
                    raise ValueError(
                        f"the overlay is {_safe_state_label(state)}, not 'contact_attempted'. "
                        "A handoff can be confirmed only after a contact "
                        "attempt is recorded. That is the deflection rendered "
                        "to the person, or a named human's own recorded "
                        "attempt. §5.8's order: engaged → contact_attempted → "
                        "handoff_confirmed.")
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
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _safe_canonical_uuid(card_id, field="card_id")
    cur.execute(
        "SELECT EXISTS(SELECT 1 FROM spine.reports"
        " WHERE tenant_id = %(t)s AND card_id = %(c)s)"
        " AND NOT EXISTS(SELECT 1 FROM spine.reports"
        " WHERE tenant_id = %(t)s AND card_id = %(c)s"
        " AND source_channel <> 'member_sms')",
        {"t": tenant_id, "c": card_id})
    return bool(cur.fetchone()[0])


def bare_appeal(cur, tenant_id: str, card_id: str) -> bool:
    """True iff the card holds no report and an appeal on it has no report
    behind it (`concerns ? 'uncovered_claim'`) — the card an un-anchored
    appeal births, which no surface can render a deflection for. It reads no
    word list, and whether a hold is live is the overlay's to say, so a calm
    appeal's card reads true here and the act refuses it for its state. Read
    on the caller's cursor, so under its lock."""
    # ponytail: the twin of `triage/handoff.py`'s `_APPEAL_ENGAGED` report and
    # appeal clauses, spelled twice because that one is a nomination scan and
    # this a one-card read; if one changes, change the other.
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _safe_canonical_uuid(card_id, field="card_id")
    cur.execute(
        "SELECT NOT EXISTS(SELECT 1 FROM spine.reports"
        " WHERE tenant_id = %(t)s AND card_id = %(c)s)"
        " AND EXISTS(SELECT 1 FROM spine.appeals"
        " WHERE tenant_id = %(t)s AND card_id = %(c)s"
        " AND concerns ? 'uncovered_claim')",
        {"t": tenant_id, "c": card_id})
    return bool(cur.fetchone()[0])


#: PROVISIONAL (rulings 72 and 209; `exchange/PROVISIONAL_SETTINGS.md`,
#: PS-108, number provisional): how old a web card with no render confirmation
#: from its page must be before the sweep's pass 1c takes it and the seated
#: operator's own attempt may move it (ruling 246). 2 matches ruling 189's
#: "2 min per contact". Read by `web_unrendered` below, by pass 1c
#: (`triage/handoff.py`) and, as words, by `web/src/console/Holds.tsx`.
#: (2026-10-11, J6 round 3, door 5040's A1: ~~"and, as words, by
#: `web/src/console/Holds.tsx`"~~ — since round 2 `console/holds.py` serves
#: it on the holds read as `unrendered_minutes`, and the page renders the
#: served value; it is typed nowhere else.)
UNRENDERED_MINUTES = 2


def web_unrendered(cur, tenant_id: str, card_id: str):
    """For a card holding a `member_web` report and no contact the member
    surface staged (no `redirect.contact_attempted` with `surface:
    member_web`): `(opens, open_now)` — the moment, as UTC text, its card
    turns `UNRENDERED_MINUTES` old, and whether the database's clock has
    passed it. `None` for any other card. Read on the caller's cursor.
    (2026-10-11, J6 round 2, the hand's decision on doors 4992 A1 and 4993
    A4: ~~"no contact the member surface staged"~~ — no contact AND no
    `redirect.deflection_sealed` the member surface staged, so a render
    that lands after a human's attempt (it seals only its deflection) and
    a card sealed before M5a (seal staged, still `engaged`) both read as
    rendered.)"""
    # ponytail: the twin of `triage/handoff.py`'s `_UNRENDERED_ENGAGED`
    # clauses, spelled twice because that one is a nomination scan and this
    # a one-card read; if one changes, change the other. The surface clause
    # is narrower than the scan's: a human's own attempt is staged without
    # `surface`, so it does not close this card to a second attempt.
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _safe_canonical_uuid(card_id, field="card_id")
    cur.execute(
        "SELECT to_char((c.created_at + make_interval(mins => %(n)s))"
        " AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS'),"
        " c.created_at + make_interval(mins => %(n)s) <= clock_timestamp()"
        " FROM spine.cards c WHERE c.tenant_id = %(t)s AND c.card_id = %(c)s"
        " AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id = %(t)s"
        " AND r.card_id = %(c)s AND r.source_channel = 'member_web')"
        " AND NOT EXISTS(SELECT 1 FROM spine.event_staging s"
        " WHERE s.tenant_id = %(t)s AND s.card_id = %(c)s"
        " AND s.literal IN ('redirect.contact_attempted',"
        " 'redirect.deflection_sealed')"
        " AND s.payload->>'surface' = 'member_web')",
        {"t": tenant_id, "c": card_id, "n": UNRENDERED_MINUTES})
    return cur.fetchone()


def record_contact_attempt(conn, *, tenant_id: str, card_id: str,
                           actor_ref: str, reason: str) -> None:
    """Ruling 126's act: a NAMED human logs their own try at reaching a
    person who TEXTED a danger word. The first attempt moves the overlay
    `engaged → contact_attempted`; every attempt, the first included, seals
    `redirect.contact_attempted{variant: human_recorded, by, reason}` with
    that human as actor. Refuses a card that is not wholly texted, a hold
    that is not live, and (as `LookupError`) a card this tenant cannot
    see — the lock below is tenant-scoped, so a real card of another
    campus reads exactly like no card at all.
    (2026-10-11, J6, ruling 246: ~~"a card that is not wholly texted"~~ —
    a card that is neither wholly texted nor `web_unrendered` and open; a
    `web_unrendered` card younger than the clock is refused with the moment
    it opens.)
    (2026-11-04, bare-appeal-end, the hand's decision:
    ~~"a person who TEXTED a danger word"~~ — or whose un-anchored appeal
    held one; ~~"a card that is neither wholly texted nor `web_unrendered`
    and open"~~ — a card that is none of those and not `bare_appeal`. A bare
    card with no live hold is refused for its state. An unreachable person's
    card stays live: attempts repeat and seal, and only a named human's
    confirmation releases it.)"""
    tenant_id = _safe_canonical_uuid(tenant_id, field="tenant_id")
    with _write_transaction(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _safe_canonical_uuid(card_id, field="card_id")
            actor_ref = require_visible_single_line(
                actor_ref,
                empty_message=(
                    "a contact attempt is a HUMAN act and carries the human's "
                    "name — an empty actor_ref is nobody's attempt"),
                field="actor_ref",
            )
            reason = require_visible_single_line(
                reason,
                empty_message=ATTEMPT_WITHOUT_REASON,
                field="reason",
            )
            # The one lock this act takes: the card row, in THIS tenant.
            cur.execute(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR UPDATE", (tenant_id, card_id))
            row = cur.fetchone()
            if row is None:
                raise LookupError(card_id)
            texted = sms_only(cur, tenant_id, card_id)
            web = None if texted else web_unrendered(cur, tenant_id, card_id)
            bare = (not texted and web is None
                    and bare_appeal(cur, tenant_id, card_id))
            if not texted and web is None and not bare:
                # ~~"a contact attempt is recorded here only for a card
                # whose every report arrived by text, and this card holds no
                # report, or holds one that did not"~~ — corrected
                # 2026-10-11 (J6, ruling 246): a web card with no render
                # confirmation from its page is accepted once old enough.
                # DRAFT — not seated (SR-5; ruling 246; the design round
                # locks it, ruling 147). ~~"and this card holds no report,
                # or its page confirmed the guidance"~~ — corrected
                # 2026-10-11 (J6 round 3, door 5042's A4): false for a card
                # whose report came from another channel.
                # (2026-10-12, J6 round 4, door 5042's round-3 A4 and A3:
                # the 62-word sentence above is split, none over 20 words,
                # and its render words derive from his "Shown a better
                # door".)
                # (2026-10-12, J6 round 5, door 5042's round-4 A1: ~~"…
                # recorded here only for a card whose every report arrived by
                # text. It is also recorded for a web report …"~~ — the
                # first sentence was false alone; it now opens with the two
                # kinds. ~~"the member surface's rendered deflection"~~ —
                # the last sentence now says it in the panel's words.)
                # (2026-10-13, J6 round 6, door 5042's round-5 B1: ~~"When a
                # page showed a better door, that showing is the contact
                # attempt, and no other is recorded."~~ — false on a web card
                # whose named human recorded an attempt before the page
                # confirmed: the render then stages only its seal, and the
                # human's is the one recorded attempt. The last sentence now
                # says only what holds on every rendered shape.)
                # (2026-11-04, bare-appeal-end, the hand's decision: ~~"for two kinds of card"~~, ~~"The other is"~~
                # and ~~"This card is neither: it holds no report, holds one
                # from another channel, or its page showed a better door."~~
                # — an appeal's bare card is the third kind, so "holds no
                # report" alone is no longer why a card is refused. DRAFT —
                # not seated, as above.)
                raise ValueError(
                    "A contact attempt is recorded here for three kinds of "
                    "card. One is a card whose every report arrived by text. "
                    "Another is a web report whose page never confirmed it "
                    "showed a better door. The third is an appeal's card "
                    "with no report behind it. This card is none of them. "
                    "It holds no report and no appeal, or its report came "
                    "from another channel. Or its page showed a better door. "
                    "Once a page has shown a better door, no further "
                    "attempt is recorded here.")
            state = row[0]
            if type(state) is not str or state not in ("engaged", "contact_attempted"):
                raise ValueError(
                    f"the overlay is {_safe_state_label(state)}; a contact attempt can be "
                    "recorded only while the emergency hold is live "
                    "(engaged or contact_attempted)")
            # After the live-hold check (door 4992's A2): a young card with
            # no live hold is refused for its state, never promised a time.
            # DRAFT — not seated (SR-5; ruling 246; the design round locks
            # it, ruling 147): the sentence below.
            if web is not None and not web[1]:
                # (2026-10-12, J6 round 4, door 5042's round-3 A5 and A3,
                # doors 5040's and 5041's round-3 A3 and A2: one clock, one
                # phrasing — "after this case opened", his Ledger word, as
                # the row says; two sentences of 20 or fewer; render words
                # from his "Shown a better door". ~~"the page has not
                # yet shown its guidance on this web report and may still do
                # so; … minutes after the card was created"~~)
                raise ValueError(
                    "The page has not confirmed it showed a better door on "
                    "this web report, and it may still do so. A named human "
                    f"may record their own attempt here from {web[0]} UTC, "
                    f"{UNRENDERED_MINUTES} minutes after this case opened.")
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
