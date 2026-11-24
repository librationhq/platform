"""ANYONE CAN ASK A NAMED HUMAN — the record request (issue #528, slice 0 of
#504; the founder's rulings 165 and 206: a throttle "never removes the right
to a named human", and any person has a human-answered door).

A person asks, at `/ask` (`api/ask_door.py`), what the campus holds or did
about her. Nothing identifies her and nothing can reach her: she is answered
at her own link, which proves only that she is the one who asked. So her
page never shows record content; disclosure happens off the platform, in
person, after the campus confirms who she is (#528 Scope, the founder's
proofing policy, not built here). The campus's shield officer and its named
backup (0137's two shield seats) read every request from the moment it is
filed and answer it with one of four classes; nothing they type reaches her.

**WHAT IS STORED** (`spine.record_requests`, the migration
`anyone_can_ask_a_named_human`): the sha256 of her link's 32 random bytes,
never the link; her words until the scrub; the damper's content key while her
words are held; whether her words tripped the wire (recorded, never acted
on: no report is ever filed from a question, by the founder's decision on
#838, "a door she chooses"); the seat it is routed to; the escalation; a
recorded pass to the backup; each class and who gave it; the flood mark.

**THE SEAL.** Every answer, pass and bulk answer seals one card-less
`access.door_answered` in the answering seat's own name: `scope`, a
reference to the request (`request-of:<id>`) or to the flood episode
(`flood-of:<id>`), and the class or the pass's closed reason. Never her
words, never a contact (none exists), never `proofed_ref`: nobody's identity
is proved inside the system (REFUTATION-2 point 8).

**THE CLOCK** (`sweep`, the worker's `record_request_clock` organ): a request
nobody has answered at all when `record_request_answer_escalation` runs out
(240 minutes, PROVISIONAL under ruling 209, the appeal clock's number) is
re-routed to the backup and marked escalated; the page lane
(`paging.sweep_pages`, arm 1, after hours only, the appeals' gate) pages the
on-call once for it. Worst case, stated: asked at 09:00 on a weekday, passed
to the backup at 13:00, first page at 18:00; and on a campus with no on-call
contact, no page at all (issue #922). The same organ removes her words at the
earlier of a final answer plus `RETENTION_DAYS` and her request plus
`MAX_AGE_DAYS` (both PROVISIONAL, ruling 209), whatever the state; the row
and its state are kept. The guard in the migration admits the removal only
then, with the same two numbers.

**FLOODS** (REFUTATION-2 point 7). There is no identity, so there is no
per-person limit. Identical words (`damper.content_key`) inside
`FOLD_MINUTES` of an open request fold into it: one item for the seat, the
folded askers' pages following it, except that a class about one person's
proof (`answered_after_proof`, `not_proved`) is never shown to another: a
folded asker reads A-1 instead. Past `FLOOD_PER_HOUR` new requests in an
hour, a flood episode opens and marks every new request until a seat closes
it: one page for the episode (never one an hour, never one per request), and
a seat may give the marked set one recorded bulk `not_a_record_request`.
Every request is still stored.

ponytail: the list a seat reads is the newest `LIST_LIMIT` unfolded requests;
paging it is owed when a campus holds more.
"""
from __future__ import annotations

import base64
import hashlib
import json
import secrets
import uuid

from packages.spine import roles
from packages.spine.intake.damper import content_key
from packages.spine.tenancy import assert_session_tenant

#: The clock's policy row (the migration's arm, the appeal clock's shape).
CLOCK_KEY = "record_request_answer_escalation"
CLOCK_BOUNDS = (1, 1440)
#: The page lane's two subjects (the migration's restated list).
UNANSWERED_KIND = "record_request_unanswered"
FLOOD_KIND = "record_request_flood"
#: The closed set a seat answers from: one interim class, three final ones.
INTERIM_CLASSES = ("proofing_needed",)
FINAL_CLASSES = ("answered_after_proof", "not_proved", "not_a_record_request")
ANSWER_CLASSES = INTERIM_CLASSES + FINAL_CLASSES
#: The classes about one person's own proof: never shown to a folded asker.
_PROOF_CLASSES = ("answered_after_proof", "not_proved")
#: The officer's pass to the backup takes a reason from a closed set, so no
#: typed sentence about her reaches the card-less seal every export carries.
PASS_REASONS = ("may_concern_me", "conflict_of_interest",
                "cannot_answer_in_time")
SHIELD_ROLES = ("shield_officer", "shield_backup")
#: PROVISIONAL (ruling 209), the hand's, unmeasured. The migration's guard
#: holds the same two numbers.
RETENTION_DAYS = 30
MAX_AGE_DAYS = 90
FOLD_MINUTES = 60
FLOOD_PER_HOUR = 20
#: Her words, at most (the page's textarea and the table's CHECK).
WORDS_MAX = 2000
LIST_LIMIT = 200
FOLDED_LISTED = 50
#: Her link: 32 random bytes, base64url without padding.
TOKEN_LENGTH = 43


class NotFound(Exception):
    """No such request (or flood) on this campus."""


class Refused(Exception):
    """The act is not this seat's to do now; `why` is one routine word."""

    def __init__(self, why: str):
        super().__init__(why)
        self.why = why


def new_token() -> tuple[str, bytes]:
    """Her link's capability and the only thing stored of it: its hash."""
    raw = secrets.token_bytes(32)
    text = base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
    return text, hashlib.sha256(text.encode("ascii")).digest()


def hash_of(token: str) -> bytes | None:
    """The stored hash a link would have, or None for any string that is
    not the shape of one (never a database read for those)."""
    if len(token) != TOKEN_LENGTH or not token.isascii():
        return None
    return hashlib.sha256(token.encode("ascii")).digest()


def ref(request_id) -> str:
    """The short reference: the first 8 hex of the request id. A lookup key
    for a seat, never proof of who she is."""
    return uuid.UUID(str(request_id)).hex[:8]


def _human(seat: str) -> dict:
    return {"type": "human", "ref": seat}


def _seal(cur, tenant_id: str, payload: dict, seat: str) -> None:
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, NULL, 'access.door_answered', %s)",
        (tenant_id, json.dumps({"scope": "record_request", **payload,
                                "_actor": _human(seat)})))


def fictional(conn, tenant_id: str) -> bool:
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
                    (tenant_id,))
        row = cur.fetchone()
    return bool(row and row[0])


# ── her side ────────────────────────────────────────────────────────────────
def file_request(conn, *, tenant_id: str, words: str,
                 tripwire: bool) -> tuple[str, str]:
    """Her question, written in its own transaction. Returns her link's
    token (shown to her once, never stored) and the request id. Identical
    words inside the fold window join the open request; past the hourly
    mark a flood episode opens or is joined. One campus's filings take its
    advisory lock, so two of them never open two episodes."""
    token, digest = new_token()
    request_id = str(uuid.uuid4())
    key = content_key(words)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT pg_advisory_xact_lock(hashtextextended("
                    "'record_requests:' || %s, 0))", (tenant_id,))
        cur.execute(
            "SELECT request_id FROM spine.record_requests "
            "WHERE tenant_id = %s AND words_key = %s AND folded_into IS NULL "
            "AND final_class IS NULL "
            "AND created_at > now() - make_interval(mins => %s) "
            "ORDER BY created_at, request_id LIMIT 1",
            (tenant_id, key, FOLD_MINUTES))
        parent = cur.fetchone()
        if parent is not None:
            cur.execute(
                "INSERT INTO spine.record_requests (tenant_id, request_id, "
                "token_hash, words, words_key, tripwire, folded_into) "
                "VALUES (%s, %s, %s, NULL, NULL, %s, %s)",
                (tenant_id, request_id, digest, tripwire, parent[0]))
            return token, request_id
        cur.execute(
            "SELECT request_id FROM spine.record_requests WHERE tenant_id = %s "
            "AND flood_opens AND flood_closed_at IS NULL", (tenant_id,))
        episode = cur.fetchone()
        opens = False
        if episode is not None:
            flood_of = episode[0]
        else:
            cur.execute(
                "SELECT count(*) FROM spine.record_requests WHERE "
                "tenant_id = %s AND folded_into IS NULL "
                "AND created_at > now() - interval '1 hour'", (tenant_id,))
            opens = cur.fetchone()[0] + 1 > FLOOD_PER_HOUR
            flood_of = request_id if opens else None
        cur.execute(
            "INSERT INTO spine.record_requests (tenant_id, request_id, "
            "token_hash, words, words_key, tripwire, flood_of, flood_opens) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (tenant_id, request_id, digest, words, key, tripwire, flood_of,
             opens))
    return token, request_id


_HER_STATE = (
    "SELECT r.request_id, r.final_class, r.interim_class, "
    "  r.escalated_at IS NOT NULL OR r.passed_at IS NOT NULL, "
    "  p.final_class, p.interim_class, "
    "  p.escalated_at IS NOT NULL OR p.passed_at IS NOT NULL "
    "FROM spine.record_requests r "
    "JOIN spine.tenants t ON t.tenant_id = r.tenant_id AND t.synthetic "
    "LEFT JOIN spine.record_requests p ON p.tenant_id = r.tenant_id "
    "  AND p.request_id = r.folded_into "
    "WHERE r.tenant_id = %s AND r.token_hash = %s")


def her_state(conn, *, tenant_id: str, token: str) -> tuple[str, str] | None:
    """(short reference, what her page says) for her link on this fictional
    campus, or None for every link that opens nothing. What her page says is
    one of `waiting`, `escalated` or an answer class: never her words, never
    a seat. A folded request follows the request it joined, except that a
    class about one person's proof reads as `proofing_needed` to her."""
    digest = hash_of(token)
    if digest is None:
        return None
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_HER_STATE, (tenant_id, digest))
        row = cur.fetchone()
    if row is None:
        return None
    request_id, final, interim, moved, p_final, p_interim, p_moved = row
    said = final or interim
    if said is None and (p_final or p_interim):
        said = p_final or p_interim
        if said in _PROOF_CLASSES:
            said = "proofing_needed"
    if said is None:
        said = "escalated" if (moved or p_moved) else "waiting"
    return ref(request_id), said


# ── the seat's side ─────────────────────────────────────────────────────────
def shield_role(conn, *, tenant_id: str, handle: str) -> str | None:
    """The shield role this seat holds on this campus, or None."""
    for role in SHIELD_ROLES:
        if roles.holds(conn, tenant_id=tenant_id, handle=handle, role=role):
            return role
    return None


def _state(final, interim, escalated, passed) -> str:
    if final:
        return "answered"
    if interim:
        return "interim"
    if passed:
        return "passed"
    if escalated:
        return "escalated"
    return "waiting"


_LIST = (
    "SELECT r.request_id, r.created_at, "
    "  round(extract(epoch FROM now() - r.created_at) / 60)::bigint, "
    "  r.routed_to, r.escalated_at IS NOT NULL, r.passed_at IS NOT NULL, "
    "  r.passed_by, r.pass_reason, r.interim_class, r.interim_by, "
    "  r.final_class, r.final_by, r.words, r.words_scrubbed_at IS NOT NULL, "
    "  r.tripwire, r.flood_of, "
    "  (SELECT count(*) FROM spine.record_requests f "
    "   WHERE f.tenant_id = r.tenant_id AND f.folded_into = r.request_id) "
    "FROM spine.record_requests r WHERE r.tenant_id = %s "
    "AND r.folded_into IS NULL "
    "ORDER BY (r.final_class IS NULL) DESC, r.created_at DESC, r.request_id "
    "LIMIT %s")


def list_requests(conn, *, tenant_id: str) -> dict:
    """Every request a shield seat reads (both seats read every one): the
    newest `LIST_LIMIT` that did not fold, unanswered first, each with its
    words while they are held and the requests that folded into it; and the
    campus's open flood episode, if any."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_LIST, (tenant_id, LIST_LIMIT))
        rows = cur.fetchall()
        items = []
        for (request_id, created_at, age, routed_to, escalated, passed,
             passed_by, pass_reason, interim, interim_by, final, final_by,
             words, scrubbed, tripwire, flood_of, folded) in rows:
            cur.execute(
                "SELECT request_id, created_at, interim_class, final_class "
                "FROM spine.record_requests WHERE tenant_id = %s "
                "AND folded_into = %s ORDER BY created_at, request_id "
                "LIMIT %s", (tenant_id, request_id, FOLDED_LISTED))
            items.append({
                "request_id": str(request_id), "reference": ref(request_id),
                "created_at": created_at.isoformat(),
                "age_minutes": int(age),
                "state": _state(final, interim, escalated, passed),
                "routed_to": routed_to, "escalated": escalated,
                "passed_by": passed_by, "pass_reason": pass_reason,
                "interim_class": interim, "interim_by": interim_by,
                "final_class": final, "final_by": final_by,
                "words": words, "words_removed": scrubbed,
                "tripwire": tripwire,
                "flood": ref(flood_of) if flood_of else None,
                "folded_count": int(folded),
                "folded": [{"request_id": str(f), "reference": ref(f),
                            "created_at": c.isoformat(),
                            "interim_class": i, "final_class": fc}
                           for f, c, i, fc in cur.fetchall()]})
        cur.execute(
            "SELECT o.request_id, o.created_at, "
            "  (SELECT count(*) FROM spine.record_requests m "
            "   WHERE m.tenant_id = o.tenant_id AND m.flood_of = o.request_id), "
            "  (SELECT count(*) FROM spine.record_requests m "
            "   WHERE m.tenant_id = o.tenant_id AND m.flood_of = o.request_id "
            "   AND m.final_class IS NULL) "
            "FROM spine.record_requests o WHERE o.tenant_id = %s "
            "AND o.flood_opens AND o.flood_closed_at IS NULL", (tenant_id,))
        floods = [{"flood_id": str(f), "reference": ref(f),
                   "opened_at": c.isoformat(), "marked": int(m),
                   "unanswered": int(u)} for f, c, m, u in cur.fetchall()]
    return {"requests": items, "floods": floods}


def answer(conn, *, tenant_id: str, request_id: str, seat: str,
           answer_class: str) -> None:
    """A shield seat answers one request (the caller has checked the seat
    holds a shield role). The officer who passed it on never answers it;
    the interim class is given once and only before a final one; a final
    class is given once. Sealed in the seat's own name."""
    if answer_class not in ANSWER_CLASSES:
        raise ValueError("an answer is one of the four classes")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT passed_by, interim_class, final_class "
            "FROM spine.record_requests WHERE tenant_id = %s "
            "AND request_id = %s FOR UPDATE", (tenant_id, request_id))
        row = cur.fetchone()
        if row is None:
            raise NotFound(request_id)
        passed_by, interim, final = row
        if passed_by == seat:
            raise Refused("passed")
        if final is not None:
            raise Refused("answered")
        if answer_class in INTERIM_CLASSES:
            if interim is not None:
                raise Refused("answered")
            cur.execute(
                "UPDATE spine.record_requests SET interim_class = %s, "
                "interim_by = %s, interim_at = now() WHERE tenant_id = %s "
                "AND request_id = %s", (answer_class, seat, tenant_id,
                                        request_id))
        else:
            cur.execute(
                "UPDATE spine.record_requests SET final_class = %s, "
                "final_by = %s, final_at = now() WHERE tenant_id = %s "
                "AND request_id = %s", (answer_class, seat, tenant_id,
                                        request_id))
        _seal(cur, tenant_id, {"request_ref": f"request-of:{request_id}",
                               "answer_class": answer_class}, seat)


def pass_to_backup(conn, *, tenant_id: str, request_id: str, seat: str,
                   reason: str) -> None:
    """The officer passes a request to the backup (the caller has checked the
    seat holds `shield_officer`), with a reason from a closed set: it never
    returns to her. Once, and only before a final answer. Sealed in her
    own name."""
    if reason not in PASS_REASONS:
        raise ValueError("a pass names one of its closed reasons")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT passed_at, final_class FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
            (tenant_id, request_id))
        row = cur.fetchone()
        if row is None:
            raise NotFound(request_id)
        if row[0] is not None:
            raise Refused("passed")
        if row[1] is not None:
            raise Refused("answered")
        cur.execute(
            "UPDATE spine.record_requests SET routed_to = 'shield_backup', "
            "passed_at = now(), passed_by = %s, pass_reason = %s "
            "WHERE tenant_id = %s AND request_id = %s",
            (seat, reason, tenant_id, request_id))
        _seal(cur, tenant_id, {"request_ref": f"request-of:{request_id}",
                               "passed_to": "shield_backup",
                               "pass_reason": reason}, seat)


def close_flood(conn, *, tenant_id: str, flood_id: str, seat: str,
                answer_all: bool) -> int:
    """A shield seat closes a flood episode (so a later surge pages again),
    and may give every unanswered request it marked one recorded bulk
    `not_a_record_request` — skipping any this seat passed on. One seal for
    the bulk answer. Returns how many requests it answered."""
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT flood_closed_at FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s AND flood_opens "
            "FOR UPDATE", (tenant_id, flood_id))
        row = cur.fetchone()
        if row is None:
            raise NotFound(flood_id)
        if row[0] is not None:
            raise Refused("closed")
        answered = 0
        if answer_all:
            cur.execute(
                "UPDATE spine.record_requests SET "
                "final_class = 'not_a_record_request', final_by = %s, "
                "final_at = now() WHERE tenant_id = %s AND flood_of = %s "
                "AND final_class IS NULL AND passed_by IS DISTINCT FROM %s",
                (seat, tenant_id, flood_id, seat))
            answered = cur.rowcount
            _seal(cur, tenant_id, {"flood_ref": f"flood-of:{flood_id}",
                                   "answer_class": "not_a_record_request",
                                   "count": answered}, seat)
        cur.execute(
            "UPDATE spine.record_requests SET flood_closed_at = now(), "
            "flood_closed_by = %s WHERE tenant_id = %s AND request_id = %s",
            (seat, tenant_id, flood_id))
    return answered


# ── the clock and the scrub (the worker's organ) ────────────────────────────
def _clock_row(cur) -> tuple[int, int]:
    """The clock's policy row, as the appeal clock reads its own: loud when
    missing or outside the schema's bounds, never a guessed number."""
    cur.execute(
        "SELECT (value->>'minutes')::numeric, version FROM spine.send_policy "
        "WHERE policy_key = %s ORDER BY version DESC LIMIT 1", (CLOCK_KEY,))
    row = cur.fetchone()
    if row is None:
        raise LookupError(f"send_policy carries no {CLOCK_KEY!r} row — this "
                          "sweep refuses to guess a number")
    minutes, version = row
    low, high = CLOCK_BOUNDS
    if (minutes is None or not minutes.is_finite()
            or minutes != minutes.to_integral_value()
            or not low <= minutes <= high):
        raise ValueError(f"send_policy's {CLOCK_KEY!r} row is not a whole "
                         f"number of minutes from {low} to {high}")
    return int(minutes), version


def sweep(conn, *, tenant_id: str) -> dict:
    """One pass: every request nobody has answered at all whose clock ran out
    is re-routed to the backup and marked escalated (one transaction each,
    re-read under its row lock so an answer that committed first wins); then
    her words are removed wherever their time is up. On the DATABASE's clock.
    Returns only the counts that moved, so an idle beat logs nothing."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        minutes, version = _clock_row(cur)
        cur.execute(
            "SELECT request_id FROM spine.record_requests "
            "WHERE tenant_id = %s AND folded_into IS NULL "
            "AND final_class IS NULL AND interim_class IS NULL "
            "AND escalated_at IS NULL "
            "AND created_at <= now() - make_interval(mins => %s::integer) "
            "ORDER BY created_at, request_id", (tenant_id, minutes))
        due = [r for (r,) in cur.fetchall()]
    escalated = 0
    for request_id in due:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.record_requests SET escalated_at = now(), "
                "clock_minutes = %s::numeric, clock_version = %s, "
                "routed_to = 'shield_backup' WHERE tenant_id = %s "
                "AND request_id = %s AND final_class IS NULL "
                "AND interim_class IS NULL AND escalated_at IS NULL "
                "RETURNING 1", (minutes, version, tenant_id, request_id))
            escalated += cur.fetchone() is not None
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "UPDATE spine.record_requests SET words = NULL, words_key = NULL, "
            "words_scrubbed_at = now() WHERE tenant_id = %s "
            "AND words IS NOT NULL AND ((final_at IS NOT NULL "
            "  AND final_at + make_interval(days => %s) <= now()) "
            "  OR created_at + make_interval(days => %s) <= now())",
            (tenant_id, RETENTION_DAYS, MAX_AGE_DAYS))
        scrubbed = cur.rowcount
    return {k: v for k, v in (("escalated", escalated),
                              ("scrubbed", scrubbed)) if v}
