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
COMMITMENT to the request (`request_ref`) or to the flood episode
(`flood_ref`), and the class (a pass: only that it went to the backup).
Never her words, never a contact (none exists), never `proofed_ref`: nobody's
identity is proved inside the system (REFUTATION-2 point 8).

**WHY A COMMITMENT AND NOT THE ID** (Buildout's decision on #528, 2026-11-25,
under the standing delegation). Her short reference is the first 8 hex of
the request id; a card-less seal reaches every card's export, and any signed-in
seat may take one. A seal naming the id would let any seat who hears her
reference read her answer's class, and whether and why her request was
passed on, for ever. So:
  * each request is filed with `seal_salt`, 32 bytes from `secrets`, held in
    her row only (FORCE RLS; no read serves it);
  * every reference a seal or a page carries in her request's place is
    `HMAC-SHA256(key = seal_salt, message = "libration:record-request" ‖
    purpose ‖ campus id ‖ request id)` (NUL-separated, ids in canonical
    form), one purpose for the answer's and pass's seal (`seal`), one for the
    flood's seal (`flood`, under the opening request's salt), one per page
    subject (`page:<kind>`), so no two references are equal and none joins
    another;
  * HIDING: without the salt, HMAC-SHA256 under a uniformly random 256-bit
    key is a pseudorandom function of the message, so a holder of the export
    who knows every request id, or her reference, learns nothing that
    tells which request a reference is, and cannot test a guess;
  * BINDING: the guard writes the salt once and never rewrites it, and
    opening a reference to another (salt, request) would need an HMAC-SHA256
    collision, which reduces to a SHA-256 collision; the request id inside
    the message ties it to that request;
  * the two shield seats read the TIE (`seal_ref`, `flood_ref` in their
    list), never the salt;
  * the pass's closed reason stays in her row, which only they read;
  * at the scrub the salt goes with her words (the migration's CHECK holds it
    present exactly while the row is unscrubbed). After it, nobody, the two
    seats included, can tie a seal or a page to her request again: the
    record still proves that a named seat answered a request of that class
    at that moment.

**THE CLOCK** (`sweep`, the worker's `record_request_clock` organ): a request
nobody has answered at all when `record_request_answer_escalation` runs out
(240 minutes, PROVISIONAL under ruling 209, the appeal clock's number) is
marked escalated, and re-routed to the backup when an active seat holds the
backup's role (round two, decision A: never to a backup who has left); the
page lane (`paging.sweep_pages`, arm 1, after hours only, the appeals' gate)
pages the on-call once for it. While NO active seat holds either shield
role, nobody can read her question: the page lane pages the on-call at once,
at any hour, for every unanswered request, and her page says nobody can read
it yet (N-13). Worst case, stated: asked at 09:00 on a weekday, passed
to the backup at 13:00, first page at 18:00; and on a campus with no on-call
contact, no page at all (issue #922). The same organ removes her words at the
earlier of a final answer plus `RETENTION_DAYS` and her request plus
`MAX_AGE_DAYS` (both PROVISIONAL, ruling 209), whatever the state; the row
and its state are kept. The guard in the migration admits the removal only
then, with the same two numbers.

**GROUPS AND FLOODS** (REFUTATION-2 point 7; round two, decisions B and C).
There is no identity, so there is no per-person limit. Identical words
(`damper.content_key`) inside `FOLD_MINUTES` of an open request are GROUPED
with it (`folded_into`, the column's old name) in the seats' list, and that
is all the group does: each request keeps her own words, her own clock, her
own pages, her own controls, and her page reads only her own state, as a
fresh request reads. Past `FLOOD_PER_HOUR` new requests in an hour, grouped
or not, a flood episode opens and marks every new request until a seat
closes it: one page for the episode (never one an hour, never one per
request), and a seat may give the marked requests that have no answer of any
kind one recorded bulk `not_a_record_request`. Closed without it, each
marked request is paged on its own clock. A close and a filing take the
campus's advisory lock. Every request is still stored.

ponytail: the list a seat reads is the newest `LIST_LIMIT` ungrouped
requests; paging it is owed when a campus holds more.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
from decimal import Decimal
import hashlib
import hmac
import json
import secrets
import uuid

import psycopg

from packages.spine import roles
from packages.spine.intake.damper import content_key
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant
from packages.spine.work import each, raise_first

try:
    _PgTransactionStatus = psycopg.pq.TransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except Exception:  # pragma: no cover
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

try:
    _PgIsolationLevel = psycopg.IsolationLevel
except Exception:  # pragma: no cover
    _PgIsolationLevel = None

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
#: The officer's pass to the backup takes a reason from a closed set, kept in
#: her row for the two shield seats; it is never sealed (what her question
#: concerns would reach every export).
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
    """The stored hash a link would have, or None for any value that is
    not an exact `str` of the shape of one (never a database read for
    those)."""
    if type(token) is not str or len(token) != TOKEN_LENGTH or not token.isascii():
        return None
    return hashlib.sha256(token.encode("ascii")).digest()


def ref(request_id) -> str:
    """The short reference: the first 8 hex of the request id. A lookup key
    for a seat, never proof of who she is."""
    return uuid.UUID(str(request_id)).hex[:8]


#: The commitments' construction, named in what they carry.
COMMITMENT_ALG = "hmac-sha256-v1"
_DOMAIN = b"libration:record-request"


def _commit(salt: bytes, tenant_id, purpose: str, request_id) -> bytes:
    message = b"\x00".join((
        _DOMAIN, purpose.encode("ascii"),
        str(uuid.UUID(str(tenant_id))).encode("ascii"),
        str(uuid.UUID(str(request_id))).encode("ascii")))
    return hmac.new(salt, message, hashlib.sha256).digest()


def seal_ref(salt: bytes, tenant_id, request_id) -> str:
    """The reference an answer's and a pass's seal carry for this request."""
    return (f"{COMMITMENT_ALG}:"
            f"{_commit(salt, tenant_id, 'seal', request_id).hex()}")


def flood_ref(salt: bytes, tenant_id, opener_id) -> str:
    """The reference a bulk answer's seal carries for the flood episode the
    request `opener_id` opened, under that request's salt."""
    return (f"{COMMITMENT_ALG}:"
            f"{_commit(salt, tenant_id, 'flood', opener_id).hex()}")


def page_subject(salt: bytes, tenant_id, kind: str, request_id) -> str:
    """The page lane's subject id for this request under `kind`: a UUID
    whose 122 free bits are the commitment's first, never the request id
    (a page's subject rides `page.sent`, `page.stale` and
    `page.acknowledged`, and the dispatch list)."""
    digest = _commit(salt, tenant_id, f"page:{kind}", request_id)
    return str(uuid.UUID(bytes=digest[:16], version=4))


def _tie(salt: bytes | None, tenant_id, request_id) -> str | None:
    return seal_ref(salt, tenant_id, request_id) if salt else None


def _human(seat: str) -> dict:
    return {"type": "human", "ref": seat}


def _seal(cur, tenant_id: str, payload: dict, seat: str) -> None:
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, NULL, 'access.door_answered', %s)",
        (tenant_id, json.dumps({"scope": "record_request", **payload,
                                "_actor": _human(seat)})))


def _sealed_ref(salt: bytes | None, tenant_id, request_id) -> str:
    """The seal's reference. A request answered after its scrub has no salt:
    its seal commits under a fresh salt that is never stored, so it ties to
    nothing, which is what the scrub promises."""
    return seal_ref(salt or secrets.token_bytes(32), tenant_id, request_id)


@contextmanager
def _read_snapshot(conn, *, multi_stmt: bool = False):
    """Run record-request read queries inside ONE atomic MVCC snapshot without
    leaking an open transaction (#3726).

    - ``conn is None``, ``closed is True``, ``broken is True``, or any live
      psycopg ``TransactionStatus`` outside ``IDLE``/``INTRANS`` (``INERROR``,
      ``ACTIVE``, ``UNKNOWN``): fails closed with ``RuntimeError``.
    - ``IDLE`` with ``multi_stmt=True`` or ``autocommit=False``: enters a
      ``REPEATABLE READ, READ ONLY`` transaction and returns cleanly to
      ``IDLE`` on exit.
    - ``INTRANS`` (caller-owned tx) or single-statement ``autocommit=True``:
      runs directly without nesting ``BEGIN`` or ``SET TRANSACTION``.
    - Offline test doubles without a live ``psycopg.pq.TransactionStatus``:
      runs directly.
    """
    if (conn is None
            or getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        raise RuntimeError(
            "record_requests read refused: connection is closed or broken"
        )
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if _PgTransactionStatus is None or type(tx_status) is not _PgTransactionStatus:
        yield False
        return
    if tx_status is _TX_IDLE:
        if not multi_stmt and getattr(conn, "autocommit", False) is True:
            yield False
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield True
        return
    if tx_status is _TX_INTRANS:
        yield False
        return
    raise RuntimeError(
        "record_requests read refused: connection transaction_status is "
        f"{tx_status.name} (expected IDLE or INTRANS)"
    )


def fictional(conn, tenant_id: str) -> bool:
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
                (tenant_id,),
            )
            row = cur.fetchone()
    return bool(row and row[0])


#: The campus's advisory lock: a filing and a flood's close each take it, so
#: neither decides on the other's half-done state.
_LOCK = ("SELECT pg_advisory_xact_lock(hashtextextended("
         "'record_requests:' || %s, 0))")

#: Single atomic query reading both active campus-wide shield roles together so
#: a concurrent shield handoff can never produce a split-snapshot false
#: `no_seat` emergency page (#3726).
_SHIELD_SEATS_SQL = (
    "SELECT DISTINCT r.role, r.handle "
    "FROM spine.operator_roles r "
    "JOIN spine.operators o "
    "  ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
    "WHERE r.tenant_id = %s AND o.tenant_id = %s "
    "  AND r.role IN ('shield_officer', 'shield_backup') "
    "  AND o.active AND r.zone IS NULL "
    "ORDER BY r.role, r.handle"
)


def _seats_on_cur(cur, tenant_id: str) -> tuple[list[str], list[str]]:
    cur.execute(_SHIELD_SEATS_SQL, (tenant_id, tenant_id))
    officers: list[str] = []
    backups: list[str] = []
    for role, handle in cur.fetchall():
        if role == "shield_officer":
            officers.append(handle)
        elif role == "shield_backup":
            backups.append(handle)
    return officers, backups


def _seats(conn, tenant_id: str) -> tuple[list[str], list[str]]:
    """The campus's ACTIVE shield officers and backups read in ONE atomic SQL
    statement (`_SHIELD_SEATS_SQL`, #3726)."""
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            return _seats_on_cur(cur, tenant_id)


def anyone_can_read(conn, tenant_id: str) -> bool:
    """Whether any active seat holds a shield role on this campus."""
    officers, backups = _seats(conn, tenant_id)
    return bool(officers or backups)


def _second_seat(conn, tenant_id: str, seat: str) -> bool:
    """Whether an active seat other than `seat` holds the backup's role."""
    return any(h != seat for h in _seats(conn, tenant_id)[1])


def _assert_read_committed(cur, *, action: str, conn=None) -> None:
    """Verify both psycopg3 `conn.isolation_level` and server-side
    `SHOW transaction_isolation == 'read committed'` so a stale REPEATABLE READ
    / SERIALIZABLE snapshot cannot hide a concurrent `shield_backup` departure
    or role revocation (#3222, #3726)."""
    target = conn if conn is not None else getattr(cur, "connection", None)
    iso = getattr(target, "isolation_level", None)
    if iso is not None and (
        _PgIsolationLevel is None
        or type(iso) is not _PgIsolationLevel
        or iso is not _PgIsolationLevel.READ_COMMITTED
    ):
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got isolation_level={iso!r})"
        )
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    level = row[0] if row is not None else None
    if level != "read committed":
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got transaction_isolation={level!r})"
        )


def _locked_backup_seats(cur, tenant_id: str) -> list[str]:
    """Read active `shield_backup` handles serialized against concurrent
    operator deactivation and role revocation (#3222).

    Canonical lock order matching `roles.py` / `retention.py` / `dual_control.py`
    (zero AB-BA deadlocks):
      1. `spine.operators` (`ORDER BY operator_id ASC FOR SHARE`)
      2. `LOCK TABLE spine.operator_roles IN SHARE MODE`
      3. Caller then locks `spine.record_requests` (`FOR UPDATE` / `UPDATE`).
    """
    cur.execute(
        "SELECT o.operator_id FROM spine.operators o "
        "WHERE o.tenant_id = %s ORDER BY o.operator_id ASC FOR SHARE",
        (tenant_id,),
    )
    cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
    cur.execute(
        "SELECT DISTINCT r.handle FROM spine.operator_roles r "
        "JOIN spine.operators o "
        "  ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
        "WHERE r.tenant_id = %s AND o.tenant_id = %s "
        "  AND r.role = 'shield_backup' AND o.active AND r.zone IS NULL "
        "ORDER BY r.handle",
        (tenant_id, tenant_id),
    )
    return [handle for (handle,) in cur.fetchall()]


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
    salt = secrets.token_bytes(32)
    key = content_key(words)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_LOCK, (tenant_id,))
        # Read the filing instant AFTER acquiring the campus lock (matching
        # `close_flood`'s D2 rule): a filing that waited on the lock while a
        # flood closed must be stamped after `flood_closed_at`, not at its
        # pre-wait transaction start `now()`, or it would fall behind the
        # closed-flood cutoff and be missed by the next flood window.
        cur.execute("SELECT clock_timestamp()")
        (at,) = cur.fetchone()
        # the group: an open, ungrouped request with the same words filed
        # inside the window (the seats' list shows them together; nothing
        # else reads it)
        cur.execute(
            "SELECT request_id FROM spine.record_requests "
            "WHERE tenant_id = %s AND words_key = %s AND folded_into IS NULL "
            "AND final_class IS NULL "
            "AND created_at > %s::timestamptz - make_interval(mins => %s) "
            "ORDER BY created_at, request_id LIMIT 1",
            (tenant_id, key, at, FOLD_MINUTES))
        parent = cur.fetchone()
        cur.execute(
            "SELECT request_id FROM spine.record_requests WHERE tenant_id = %s "
            "AND flood_opens AND flood_closed_at IS NULL", (tenant_id,))
        episode = cur.fetchone()
        opens = False
        if episode is not None:
            flood_of = episode[0]
        else:
            # every un-flooded request filed since the later of one hour ago
            # and the campus's latest closed flood counts, grouped or not:
            # identical junk is a flood too, while rows from before a closed
            # flood never re-trigger a new episode on the next genuine ask
            # (issue #2513)
            cur.execute(
                "SELECT count(*) FROM spine.record_requests WHERE "
                "tenant_id = %(t)s AND flood_of IS NULL "
                "AND created_at > GREATEST("
                "%(at)s::timestamptz - interval '1 hour', "
                "COALESCE((SELECT max(flood_closed_at) "
                "FROM spine.record_requests WHERE tenant_id = %(t)s "
                "AND flood_opens AND flood_closed_at IS NOT NULL), "
                "'-infinity'::timestamptz))",
                {"t": tenant_id, "at": at})
            opens = cur.fetchone()[0] + 1 > FLOOD_PER_HOUR
            flood_of = request_id if opens else None
        cur.execute(
            "INSERT INTO spine.record_requests (tenant_id, request_id, "
            "token_hash, words, words_key, tripwire, created_at, folded_into, "
            "flood_of, flood_opens, seal_salt) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (tenant_id, request_id, digest, words, key, tripwire, at,
             parent[0] if parent else None, flood_of, opens, salt))
    return token, request_id


_HER_STATE = (
    "SELECT r.request_id, r.final_class, r.interim_class, "
    "  r.escalated_at IS NOT NULL OR r.passed_at IS NOT NULL, r.routed_to, "
    "  r.seal_salt "
    "FROM spine.record_requests r "
    "JOIN spine.tenants t ON t.tenant_id = r.tenant_id AND t.synthetic "
    "WHERE r.tenant_id = %s AND r.token_hash = %s")


def her_state_with_tie(
        conn, *, tenant_id: str,
        token: str) -> tuple[str, str, str | None] | None:
    """`(short reference, what her page says, seal_ref or None)` for her link
    on this fictional campus, or None for every link that opens nothing.
    `seal_ref` is the request's hiding HMAC commitment while unscrubbed, and
    None after the scrub so no post-scrub read ties a seal to her request."""
    digest = hash_of(token)
    if digest is None:
        return None
    with _read_snapshot(conn, multi_stmt=True):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(_HER_STATE, (tenant_id, digest))
            row = cur.fetchone()
            if row is None:
                return None
            request_id, final, interim, moved, routed_to, salt = row
            said = final or interim
            if said is None:
                officers, backups = _seats_on_cur(cur, tenant_id)
                if not (officers or backups):
                    said = "no_seat"
                elif moved and routed_to == "shield_backup" and backups:
                    said = "escalated"
                else:
                    said = "waiting"
    return ref(request_id), said, _tie(salt, tenant_id, request_id)


def her_state(
        conn, *, tenant_id: str, token: str,
        with_tie: bool = False) -> tuple[str, str] | tuple[str, str, str | None] | None:
    """(short reference, what her page says) for her link on this fictional
    campus, or None for every link that opens nothing. What her page says is
    an answer class, or what is true of who holds her question at this
    moment: `escalated` (N-11) only while an active backup holds it,
    `waiting` (N-10) while an active shield seat can read it, `no_seat`
    (N-13) when none can. Only her own row is read: a request that shares
    her words with another never reads the other's state (decision B).
    When `with_tie` is true, returns `(short reference, what her page says,
    seal_ref or None)`."""
    got = her_state_with_tie(conn, tenant_id=tenant_id, token=token)
    if got is None or with_tie:
        return got
    return got[0], got[1]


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


_COLUMNS = (
    "r.request_id, r.created_at, "
    "round(extract(epoch FROM now() - r.created_at) / 60)::bigint, "
    "r.routed_to, r.escalated_at IS NOT NULL, r.passed_at IS NOT NULL, "
    "r.passed_by, r.pass_reason, r.interim_class, r.interim_by, "
    "r.final_class, r.final_by, r.words, r.words_scrubbed_at IS NOT NULL, "
    "r.tripwire, r.flood_of, r.seal_salt")
_LIST = (
    "SELECT " + _COLUMNS + ", "
    "  (SELECT count(*) FROM spine.record_requests f "
    "   WHERE f.tenant_id = r.tenant_id AND f.folded_into = r.request_id) "
    "FROM spine.record_requests r WHERE r.tenant_id = %s "
    "AND r.folded_into IS NULL "
    "ORDER BY (r.final_class IS NULL) DESC, r.created_at DESC, r.request_id "
    "LIMIT %s")
_MEMBERS = (
    "SELECT " + _COLUMNS + " FROM spine.record_requests r "
    "WHERE r.tenant_id = %s AND r.folded_into = %s "
    "ORDER BY r.created_at, r.request_id LIMIT %s")


def _item(tenant_id: str, row) -> dict:
    (request_id, created_at, age, routed_to, escalated, passed, passed_by,
     pass_reason, interim, interim_by, final, final_by, words, scrubbed,
     tripwire, flood_of, salt) = row
    return {
        "request_id": str(request_id), "reference": ref(request_id),
        "seal_ref": _tie(salt, tenant_id, request_id),
        "created_at": created_at.isoformat(), "age_minutes": int(age),
        "state": _state(final, interim, escalated, passed),
        "routed_to": routed_to, "escalated": escalated,
        "passed_by": passed_by, "pass_reason": pass_reason,
        "interim_class": interim, "interim_by": interim_by,
        "final_class": final, "final_by": final_by,
        "words": words, "words_removed": scrubbed, "tripwire": tripwire,
        "flood": ref(flood_of) if flood_of else None}


#: The requests a bulk answer gives `not_a_record_request` to, and the count
#: the list shows beside it, ONE predicate over `m` and the seat `%(s)s`
#: (decision C): no answer of any kind, and not a request this seat passed
#: on (a pass never returns to its officer).
_UNANSWERED = ("m.final_class IS NULL AND m.interim_class IS NULL "
               "AND m.passed_by IS DISTINCT FROM %(s)s")


def list_requests(conn, *, tenant_id: str, seat: str) -> dict:
    """Every request a shield seat reads (both seats read every one): the
    newest `LIST_LIMIT` that head a group, unanswered first, each with its
    words while they are held and, whole, each request grouped with it
    (its own reference, state and tie, so a seat can answer the one whose
    number she gives); the campus's open flood episode, if any, with the
    count the bulk answer would answer for THIS seat; and whether an active
    seat other than this one holds the backup's role (`second_seat`: a pass
    needs one). Each request carries its TIE to its seals (`seal_ref`) and
    the episode its tie (`flood_ref`) while its salt is held, and None after
    the scrub: never the salt itself."""
    with _read_snapshot(conn, multi_stmt=True):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(_LIST, (tenant_id, LIST_LIMIT))
            rows = cur.fetchall()
            items = []
            for row in rows:
                head, folded = row[:-1], row[-1]
                # the count and the members come from one snapshot: a head
                # that counts none has none to read
                members = []
                if folded > 0:
                    cur.execute(_MEMBERS, (tenant_id, head[0], FOLDED_LISTED))
                    members = cur.fetchall()
                items.append({**_item(tenant_id, head),
                              "folded_count": int(folded),
                              "folded": [_item(tenant_id, m)
                                         for m in members]})
            cur.execute(
                "SELECT o.request_id, o.created_at, "
                "  (SELECT count(*) FROM spine.record_requests m "
                "   WHERE m.tenant_id = o.tenant_id AND m.flood_of = o.request_id), "
                "  (SELECT count(*) FROM spine.record_requests m "
                "   WHERE m.tenant_id = o.tenant_id AND m.flood_of = o.request_id "
                "   AND " + _UNANSWERED + "), o.seal_salt "
                "FROM spine.record_requests o WHERE o.tenant_id = %(t)s "
                "AND o.flood_opens AND o.flood_closed_at IS NULL",
                {"t": tenant_id, "s": seat})
            floods = [{"flood_id": str(f), "reference": ref(f),
                       "flood_ref": (flood_ref(s, tenant_id, f) if s else None),
                       "opened_at": c.isoformat(), "marked": int(m),
                       "unanswered": int(u)} for f, c, m, u, s in cur.fetchall()]
            _officers, backups = _seats_on_cur(cur, tenant_id)
    return {"requests": items, "floods": floods,
            "second_seat": any(h != seat for h in backups)}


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
        _assert_read_committed(
            cur, action="record_requests.answer", conn=conn
        )
        backups = _locked_backup_seats(cur, tenant_id)
        cur.execute(
            "SELECT passed_by, interim_class, final_class, seal_salt "
            "FROM spine.record_requests WHERE tenant_id = %s "
            "AND request_id = %s FOR UPDATE", (tenant_id, request_id))
        row = cur.fetchone()
        if row is None:
            raise NotFound(request_id)
        passed_by, interim, final, salt = row
        # a pass never returns to its officer while an active backup holds
        # it; if every backup has left, the request is hers to answer again
        if passed_by == seat and any(h != seat for h in backups):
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
        _seal(cur, tenant_id, {"request_ref": _sealed_ref(salt, tenant_id,
                                                          request_id),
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
        _assert_read_committed(
            cur, action="record_requests.pass_to_backup", conn=conn
        )
        backups = _locked_backup_seats(cur, tenant_id)
        cur.execute(
            "SELECT passed_at, final_class, seal_salt "
            "FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
            (tenant_id, request_id))
        row = cur.fetchone()
        if row is None:
            raise NotFound(request_id)
        if row[0] is not None:
            raise Refused("passed")
        if row[1] is not None:
            raise Refused("answered")
        if not any(h != seat for h in backups):
            # nobody could receive it: the request stays hers (decision A)
            raise Refused("no_backup")
        cur.execute(
            "UPDATE spine.record_requests SET routed_to = 'shield_backup', "
            "passed_at = now(), passed_by = %s, pass_reason = %s "
            "WHERE tenant_id = %s AND request_id = %s",
            (seat, reason, tenant_id, request_id))
        # the reason stays in her row: what her question concerns is never
        # sealed (Buildout's decision on #528, 2026-11-25)
        _seal(cur, tenant_id, {"request_ref": _sealed_ref(row[2], tenant_id,
                                                          request_id),
                               "passed_to": "shield_backup"}, seat)


def close_flood(conn, *, tenant_id: str, flood_id: str, seat: str,
                answer_all: bool) -> int:
    """A shield seat closes a flood episode (so a later surge pages again),
    and may give every request it marked that has no answer of any kind one
    recorded bulk `not_a_record_request`, skipping any this seat passed on
    (`_UNANSWERED`, the same predicate as the list's count): a seat's own
    answer is never overwritten (decision C). One seal for the bulk answer.
    Closed without it, each marked request is paged on its own clock
    (`paging.sweep_pages`). Takes the campus's lock first, as a filing does.
    Returns how many requests it answered."""
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # a filing decides whether an episode is open under this same lock
        cur.execute(_LOCK, (tenant_id,))
        # THE MOMENT IT STAMPS IS READ AFTER THE LOCK (round three, D2):
        # `now()` is this transaction's start, before the wait, so a filing
        # that committed while the close waited would postdate the bulk
        # answer and the guard would refuse the close.
        cur.execute("SELECT clock_timestamp()")
        (at,) = cur.fetchone()
        cur.execute(
            "SELECT flood_closed_at, seal_salt FROM spine.record_requests "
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
                "UPDATE spine.record_requests m SET "
                "final_class = 'not_a_record_request', final_by = %(s)s, "
                "final_at = %(at)s WHERE m.tenant_id = %(t)s "
                "AND m.flood_of = %(f)s AND " + _UNANSWERED,
                {"s": seat, "t": tenant_id, "f": flood_id, "at": at})
            answered = cur.rowcount
            salt = row[1] or secrets.token_bytes(32)   # see `_sealed_ref`
            _seal(cur, tenant_id, {"flood_ref": flood_ref(salt, tenant_id,
                                                          flood_id),
                                   "answer_class": "not_a_record_request",
                                   "count": answered}, seat)
        cur.execute(
            "UPDATE spine.record_requests SET flood_closed_at = %s, "
            "flood_closed_by = %s WHERE tenant_id = %s AND request_id = %s",
            (at, seat, tenant_id, flood_id))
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
    if (type(minutes) is not Decimal or not minutes.is_finite()
            or minutes != minutes.to_integral_value()
            or not low <= minutes <= high):
        raise ValueError(f"send_policy's {CLOCK_KEY!r} row is not a whole "
                         f"number of minutes from {low} to {high}")
    if type(version) is not int or version < 1:
        raise ValueError(f"send_policy's {CLOCK_KEY!r} row version must be "
                         "a positive integer")
    return int(minutes), version


#: Her words' time is up. Two numbers: RETENTION_DAYS, MAX_AGE_DAYS.
_WORDS_ARE_DUE = (
    "r.seal_salt IS NOT NULL AND ((r.final_at IS NOT NULL "
    "  AND r.final_at + make_interval(days => %s) <= clock_timestamp()) "
    "  OR r.created_at + make_interval(days => %s) <= clock_timestamp())")


def sweep(conn, *, tenant_id: str, stop=None) -> dict:
    """One pass: every request nobody has answered at all whose clock ran out,
    grouped or not, marked by a flood or not, is marked escalated, and
    re-routed to the backup only when an active seat holds the backup's role
    (one transaction each, re-read under its row lock so an answer that
    committed first wins); then her words, and the salt with them, are
    removed wherever their time is up. On the DATABASE's clock.
    A request that cannot be escalated, or a clock with no number, stops
    neither the other requests nor the removal (`work.each`): the first error
    is raised after it. `stop` is the worker's stop flag, heard between two
    requests; what is left stays due.
    A row somebody else holds, as an answer being written does, is waited for
    in neither: it is passed by, and the next pass takes it up.
    Returns only the counts that moved, and those passed by that way (`held`
    due requests, `words_held` past their time), so an idle beat logs
    nothing."""
    held = words_held = scrubbed = 0
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)

    def due():
        with conn.cursor() as cur:
            minutes, version = _clock_row(cur)
            cur.execute(
                "SELECT request_id FROM spine.record_requests "
                "WHERE tenant_id = %s "
                "AND final_class IS NULL AND interim_class IS NULL "
                "AND escalated_at IS NULL "
                "AND created_at <= now() - make_interval(mins => %s::integer) "
                "ORDER BY created_at, request_id", (tenant_id, minutes))
            return [(r, minutes, version) for (r,) in cur.fetchall()]

    def escalate(row):
        nonlocal held
        request_id, minutes, version = row
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _assert_read_committed(
                cur, action="record_requests.sweep", conn=conn
            )
            backup = bool(_locked_backup_seats(cur, tenant_id))
            cur.execute(
                "UPDATE spine.record_requests SET escalated_at = now(), "
                "clock_minutes = %s::numeric, clock_version = %s, "
                "routed_to = CASE WHEN %s THEN 'shield_backup' "
                "ELSE routed_to END WHERE tenant_id = %s "
                "AND request_id = (SELECT r.request_id "
                "  FROM spine.record_requests r WHERE r.tenant_id = %s "
                "  AND r.request_id = %s FOR NO KEY UPDATE SKIP LOCKED) "
                "AND final_class IS NULL "
                "AND interim_class IS NULL AND escalated_at IS NULL "
                "RETURNING 1", (minutes, version, backup, tenant_id,
                                tenant_id, request_id))
            if cur.fetchone() is not None:
                return 1
            cur.execute(
                "SELECT 1 FROM spine.record_requests WHERE tenant_id = %s "
                "AND request_id = %s AND final_class IS NULL "
                "AND interim_class IS NULL AND escalated_at IS NULL",
                (tenant_id, request_id))
            held += cur.fetchone() is not None
            return 0

    def remove_words(tenant_id):
        nonlocal scrubbed, words_held
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.record_requests SET words = NULL, "
                "words_key = NULL, "
                "seal_salt = NULL, words_scrubbed_at = clock_timestamp() "
                "WHERE tenant_id = %s AND request_id IN (SELECT r.request_id "
                "  FROM spine.record_requests r WHERE r.tenant_id = %s "
                "  AND " + _WORDS_ARE_DUE +
                "  FOR NO KEY UPDATE SKIP LOCKED)",
                (tenant_id, tenant_id, RETENTION_DAYS, MAX_AGE_DAYS))
            removed = cur.rowcount
        scrubbed = removed
        # what is still there: looked at anew, so that what another worker
        # has just removed is not called held, and after the removal is
        # committed and counted, so that a look that fails undoes and hides
        # nothing
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.record_requests r WHERE r.tenant_id = %s "
                "AND " + _WORDS_ARE_DUE,
                (tenant_id, RETENTION_DAYS, MAX_AGE_DAYS))
            words_held = len(cur.fetchall())

    # no `name`: a request's id in the log would outlive its salt
    escalated = each(conn, due, escalate, stop=stop)
    # and no `stop`: it is one step, and their time is up
    removal = each(conn, [tenant_id], remove_words)
    return raise_first(
        {k: v for k, v in (("escalated", escalated.moved),
                           ("scrubbed", scrubbed),
                           ("held", held),
                           ("words_held", words_held)) if v},
        escalated, removal)


def live_counted_page_counts(
    conn, *, tenant_id: str, page_fallbacks: dict[str, int],
) -> dict[str, int]:
    """Compute live unanswered counts for counted `record_request_unanswered`
    pages (#1522, R12 A) in one batched read without opening a transaction.

    Validates `tenant_id` as a canonical UUID, enforces
    `assert_session_tenant(cur, tenant_id)` before any input checks or table
    reads, and maps each canonical lowercase RFC-4122 `page_id` key from
    `page_fallbacks` to the number of carried HMAC subject commitments in
    `spine.record_request_page_items` that are still unanswered in
    `spine.record_requests` (matching `paging.py`'s shield-seat rule via
    `anyone_can_read`). Pages with no rows in
    `spine.record_request_page_items` (legacy pre-0166 pages or synthetic
    direct-insert fixtures) keep their caller-supplied fallback count."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        if not page_fallbacks:
            return {}
        fallbacks = {
            require_canonical_uuid(pid, field="page_id"): count
            for pid, count in page_fallbacks.items()
        }
        cur.execute(
            "SELECT page_id::text, subject_id::text "
            "FROM spine.record_request_page_items "
            "WHERE tenant_id = %(t)s AND page_id = ANY(%(pages)s::uuid[])",
            {"t": tenant_id, "pages": list(fallbacks)},
        )
        item_rows = cur.fetchall()
    carried_by_page: dict[str, set[str]] = {}
    for pid, subj in item_rows:
        carried_by_page.setdefault(
            require_canonical_uuid(pid, field="page_id"), set()
        ).add(str(subj))
    result: dict[str, int] = {}
    for pid, fallback in fallbacks.items():
        if pid not in carried_by_page:
            result[pid] = fallback
    if not carried_by_page:
        return result
    has_shield_seat = anyone_can_read(conn, tenant_id)
    with conn.cursor() as cur:
        if has_shield_seat:
            cur.execute(
                "SELECT r.request_id, r.seal_salt "
                "FROM spine.record_requests r "
                "WHERE r.tenant_id = %s AND r.final_class IS NULL "
                "  AND r.interim_class IS NULL AND r.seal_salt IS NOT NULL",
                (tenant_id,),
            )
        else:
            cur.execute(
                "SELECT r.request_id, r.seal_salt "
                "FROM spine.record_requests r "
                "WHERE r.tenant_id = %s AND r.final_class IS NULL "
                "  AND r.seal_salt IS NOT NULL",
                (tenant_id,),
            )
        req_rows = cur.fetchall()
    live_subjects = {
        page_subject(bytes(salt), tenant_id, UNANSWERED_KIND, rid)
        for rid, salt in req_rows
    }
    for pid, carried in carried_by_page.items():
        result[pid] = len(carried & live_subjects)
    return result
