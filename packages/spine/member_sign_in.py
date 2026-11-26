"""THE MEMBER'S CODE DOOR: its record, its lane and its verify (issue #504, slice 1.1).

**WHOSE, AND UNDER WHAT.** The founder's ruling 144 (a one-time code sent to the contact on file opens the member's
record), his seated words (ruling 325; `api/member_code.py` holds them), and his decision of 26 November 2026 on
#504: a code opens a session only when exactly one current member holds that number, the campus's own records last
gave it to her, and her membership is live. Anyone else is sent to a named person at `/ask`.

**WHAT HAPPENS.** `request` writes one `code` row for each readable phone number asked for at `/m/code`, whatever
the database holds, in one statement. The worker's `member_code` organ (`lane`), LAST in the beat, after every
notice and both page passes and on a budget of its own, settles the junk in three statements (a send freeze, the
stale, the numbers nobody holds) and then texts, one row at a time, a number held by a current member, not stopped,
under its cap. `verify` (in the browser that asked) consumes a matching code and opens a session when the three
conditions hold now (`_fresh`); otherwise the code is consumed and no session opens.

**NO SECRET AT REST.** A code row holds the sha256 of the browser's challenge, an HMAC of the number and, once
sent, an HMAC of the code, each keyed by `SPINE_SESSION_SECRET` and the campus; a session holds its token's sha256.
The number reaches the wire and nothing else; the code reaches the wire and her browser's form. Reports and errors
name outcome classes, counts and exception types, never a value.

**THE NUMBERS** below are PROVISIONAL (ruling 209: a fictional campus only) and are not yet checked against the
founder's register of provisional settings.
"""
from __future__ import annotations

import contextlib
import hashlib
import hmac
import os
import secrets

from packages.spine.notify.freeze import send_frozen
from packages.spine.notify.provider import (SendAmbiguous, SendNotAttempted,
                                            SendRefused, opened)
from packages.spine.record_requests import fictional
from packages.spine.tenancy import assert_session_tenant

#: PROVISIONAL (ruling 209): the code's digits, drawn from `secrets`.
CODE_DIGITS = 8
#: PROVISIONAL (ruling 209): a code's life, from the moment it is committed `sending`.
CODE_MINUTES = 10
#: PROVISIONAL (ruling 209): a request not sent within this is `stale`.
STALE_MINUTES = 10
#: PROVISIONAL (ruling 209): the challenge cookie's life, stale cutoff + code life + 1, so it outlives any code.
CHALLENGE_SECONDS = (STALE_MINUTES + CODE_MINUTES + 1) * 60
#: PROVISIONAL (ruling 209): failed tries per challenge (summed over its code rows).
MAX_TRIES = 5
#: PROVISIONAL (ruling 209): sends per number, (count, window minutes), short and long.
CAP_SHORT = (3, 15)
#: PROVISIONAL (ruling 209)
CAP_LONG = (5, 24 * 60)
#: PROVISIONAL (ruling 209): rows sent per beat.
SENDS_PER_BEAT = 20
#: PROVISIONAL (ruling 209): seconds the lane may keep handing rows to the wire in one beat.
MEMBER_CODE_BUDGET_SECONDS = 5.0
#: PROVISIONAL (ruling 209): a session's server end.
SESSION_HOURS = 24

_HANDLE = b"libration.member_handle\x00"
_CODE = b"libration.member_code\x00"


def secret() -> bytes | None:
    """`SPINE_SESSION_SECRET`, read every call; unset or empty is unconfigured (never `session._secret`'s
    per-process fallback, which would forget every code at a restart)."""
    value = os.environ.get("SPINE_SESSION_SECRET")
    return value.encode("utf-8") if value else None


def handle_mac(key: bytes, tenant_id: str, handle: str) -> bytes:
    return hmac.new(key, _HANDLE + tenant_id.encode() + handle.encode("utf-8"), hashlib.sha256).digest()


def code_mac(key: bytes, tenant_id: str, challenge_hash: bytes, code: str) -> bytes:
    return hmac.new(key, _CODE + tenant_id.encode() + challenge_hash + code.encode(), hashlib.sha256).digest()


# ── the request ─────────────────────────────────────────────────────────────────────────────────────────────────
#: ONE statement for every readable phone number, whatever the database holds: no lock, and no read of a
#: suppression, a freeze, a membership or a source. A double tap (this browser already has this number queued)
#: inserts nothing.
_REQUEST = (
    "INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, challenge_hash, handle_mac, contact_ids, "
    "requested_at, state, tries) "
    "SELECT %(t)s, 'code', 'sms', %(c)s, %(h)s, ARRAY(SELECT m.contact_id FROM spine.member_contacts m "
    "WHERE m.tenant_id = %(t)s AND m.channel = 'sms' AND m.endpoint = %(e)s AND m.superseded_at IS NULL "
    "ORDER BY m.contact_id), now(), 'queued', 0 "
    "ON CONFLICT (tenant_id, challenge_hash, handle_mac) WHERE state = 'queued' DO NOTHING")


def request(conn, *, tenant_id: str, challenge_hash: bytes, endpoint: str) -> None:
    key = secret()
    if key is None:
        raise ValueError("SPINE_SESSION_SECRET is unset")
    with conn.cursor() as cur:
        cur.execute(_REQUEST, {"t": tenant_id, "c": challenge_hash, "e": endpoint,
                               "h": handle_mac(key, tenant_id, endpoint)})


# ── the lane ────────────────────────────────────────────────────────────────────────────────────────────────────
def _tally(report: dict, key: str, n: int = 1) -> None:
    if n:
        report[key] = report.get(key, 0) + n


def _settle(cur, tenant_id: str, outcome: str, where: str) -> int:
    """One statement: every queued row `where` holds is done as `outcome`. Rows another lane holds are skipped."""
    cur.execute(
        "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s, contact_ids = NULL "
        "WHERE tenant_id = %(t)s AND sign_in_id IN (SELECT s.sign_in_id FROM spine.member_sign_ins s "
        "WHERE s.tenant_id = %(t)s AND s.state = 'queued' " + where + " FOR UPDATE SKIP LOCKED)",
        {"o": outcome, "t": tenant_id, "m": STALE_MINUTES})
    return cur.rowcount


def lane(conn, *, tenant_id: str, adapter, budget) -> dict:
    """THE MEMBER CODE ORGAN (`worker.beat`, last). Counts by outcome class only."""
    if not fictional(conn, tenant_id):
        return {"enclosure": "not_fictional"}
    key = secret()
    if key is None:
        return {"unconfigured": "SPINE_SESSION_SECRET"}
    report: dict = {}
    with conn.transaction(), conn.cursor() as cur:
        if any(send_frozen(cur, tenant_id)):
            _tally(report, "frozen", _settle(cur, tenant_id, "frozen", ""))
            return report
        _tally(report, "stale", _settle(
            cur, tenant_id, "stale", "AND s.requested_at < now() - make_interval(mins => %(m)s)"))
        _tally(report, "not_on_file", _settle(cur, tenant_id, "not_on_file", "AND cardinality(s.contact_ids) = 0"))
    tried: list[str] = []
    moved: list[str] = []
    while len(moved) < SENDS_PER_BEAT:
        if budget.spent():
            _tally(report, "over_budget")
            break
        claimed = len(tried)
        try:
            outcome = _one(conn, tenant_id, key, adapter, tried, moved)
        except Exception as exc:  # noqa: BLE001 — one row, never the organ
            report.setdefault("errors", []).append({"code": "send", "error": type(exc).__name__})
            if len(tried) == claimed:
                break
            continue
        if outcome is None:
            break
        _tally(report, outcome)
    return report


#: The oldest queued row not yet tried this beat, locked; another lane's row is skipped.
_CLAIM = ("SELECT s.sign_in_id::text FROM spine.member_sign_ins s WHERE s.tenant_id = %s AND s.state = 'queued' "
          "AND NOT (s.sign_in_id = ANY(%s::uuid[])) ORDER BY s.requested_at, s.sign_in_id LIMIT 1 "
          "FOR UPDATE SKIP LOCKED")
_ROW = ("SELECT s.state, s.challenge_hash, s.handle_mac, s.contact_ids, "
        "s.requested_at < now() - make_interval(mins => %s) FROM spine.member_sign_ins s "
        "WHERE s.tenant_id = %s AND s.sign_in_id = %s FOR UPDATE")


def _done(cur, tenant_id: str, sign_in_id: str, outcome: str, state: str = "queued") -> None:
    cur.execute("UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL "
                "WHERE tenant_id = %s AND sign_in_id = %s AND state = %s", (outcome, tenant_id, sign_in_id, state))


def _check(cur, tenant_id: str, row) -> tuple[str | None, str | None]:
    """The checks, in their order, on a locked queued row: `(outcome, None)` or `(None, endpoint)`."""
    _state, _challenge, mac, contact_ids, stale = row
    cur.execute("SELECT pg_advisory_xact_lock(hashtextextended('member_code:' || %s || ':sms:' || %s, 0))",
                (tenant_id, mac.hex()))
    if any(send_frozen(cur, tenant_id)):
        return "frozen", None
    if stale:
        return "stale", None
    assert_session_tenant(cur, tenant_id)
    cur.execute("SELECT DISTINCT c.endpoint FROM spine.member_contacts c WHERE c.tenant_id = %s "
                "AND c.contact_id = ANY(%s)", (tenant_id, contact_ids or []))
    endpoints = cur.fetchall()
    if len(endpoints) != 1:
        return "not_on_file", None
    [(endpoint,)] = endpoints
    cur.execute(
        "SELECT c.opted_out, EXISTS (SELECT 1 FROM spine.memberships m WHERE m.tenant_id = %s "
        "AND m.member_ref = c.member_ref AND m.superseded_at IS NULL AND m.valid_from <= now() "
        "AND (m.valid_to IS NULL OR m.valid_to > now())) FROM spine.member_contacts c "
        "WHERE c.tenant_id = %s AND c.channel = 'sms' AND c.endpoint = %s AND c.superseded_at IS NULL",
        (tenant_id, tenant_id, endpoint))
    holders = cur.fetchall()
    if not holders:
        return "not_on_file", None
    if not any(current for _opted_out, current in holders):
        return "not_sent_departed", None
    cur.execute("SELECT EXISTS (SELECT 1 FROM spine.channel_suppressions x WHERE x.tenant_id = %s "
                "AND x.channel = 'sms' AND x.endpoint = %s AND x.suppressed AND x.superseded_at IS NULL)",
                (tenant_id, endpoint))
    if cur.fetchone()[0] or any(opted_out for opted_out, _current in holders):
        return "suppressed", None
    cur.execute(
        "SELECT count(*) FILTER (WHERE s.sent_at > now() - make_interval(mins => %s)), "
        "count(*) FILTER (WHERE s.sent_at > now() - make_interval(mins => %s)) FROM spine.member_sign_ins s "
        "WHERE s.tenant_id = %s AND s.kind = 'code' AND s.channel = 'sms' AND s.handle_mac = %s "
        "AND (s.state = 'sending' OR s.outcome IN ('sent', 'ambiguous'))",
        (CAP_SHORT[1], CAP_LONG[1], tenant_id, mac))
    short, long_ = cur.fetchone()
    if short >= CAP_SHORT[0] or long_ >= CAP_LONG[0]:
        return "throttled", None
    return None, endpoint


def _body(code: str) -> str:
    from packages.spine.api.member_code import CODE_MESSAGE  # the seated words' one home
    return CODE_MESSAGE.replace("{code}", code).replace("{minutes}", str(CODE_MINUTES))


def _one(conn, tenant_id: str, key: bytes, adapter, tried: list, moved: list) -> str | None:
    """T1 (the checks, the code drawn, nothing written), the wire opened with no transaction open, T1 again (every
    check re-run; then `sending`), the wire written, T2 (its answer). Follows `ride_back._send_one`."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(_CLAIM, (tenant_id, tried))
        claimed = cur.fetchone()
        if claimed is None:
            return None
        sign_in_id = claimed[0]
        tried.append(sign_in_id)
        cur.execute(_ROW, (STALE_MINUTES, tenant_id, sign_in_id))
        row = cur.fetchone()
        outcome, endpoint = _check(cur, tenant_id, row)
        if outcome is not None:
            _done(cur, tenant_id, sign_in_id, outcome)
            return outcome
    challenge = bytes(row[1])
    code = f"{secrets.randbelow(10 ** CODE_DIGITS):0{CODE_DIGITS}d}"
    try:
        wire_open = opened(adapter, endpoint=endpoint, body=_body(code), client_ref=sign_in_id)
    except SendNotAttempted:
        return "not_attempted"
    except SendRefused:
        with conn.transaction(), conn.cursor() as cur:
            _done(cur, tenant_id, sign_in_id, "refused")
        return "refused"
    with contextlib.closing(wire_open):
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(_ROW, (STALE_MINUTES, tenant_id, sign_in_id))
            row = cur.fetchone()
            if row is None or row[0] != "queued":
                return "contended"
            outcome, again = _check(cur, tenant_id, row)
            if outcome is not None:
                _done(cur, tenant_id, sign_in_id, outcome)
                return outcome
            if again != endpoint:
                return "contended"
            cur.execute("UPDATE spine.member_sign_ins SET state = 'sending', code_mac = %s, sent_at = now(), "
                        "expires_at = now() + make_interval(mins => %s) WHERE tenant_id = %s AND sign_in_id = %s "
                        "AND state = 'queued'",
                        (code_mac(key, tenant_id, challenge, code), CODE_MINUTES, tenant_id, sign_in_id))
        moved.append(sign_in_id)
        try:
            wire_open.send()
        except SendRefused:
            outcome = "refused"
        except SendAmbiguous:
            outcome = "ambiguous"
        else:
            outcome = "sent"
    with conn.transaction(), conn.cursor() as cur:
        _done(cur, tenant_id, sign_in_id, outcome, state="sending")
    return outcome


# ── verify, and the session's opening ───────────────────────────────────────────────────────────────────────────
def new_token() -> str:
    """32 random bytes, as a cookie carries them (43 characters)."""
    return secrets.token_urlsafe(32)


def token_hash(value: str) -> bytes:
    """The sha256 kept for a browser's challenge or session token: of the token as its cookie carries it."""
    return hashlib.sha256(value.encode("ascii")).digest()


_LOCK_CHALLENGE = (
    "SELECT s.sign_in_id::text, s.handle_mac, s.code_mac, coalesce(s.expires_at > now(), false), s.consumed_as, "
    "s.tries, s.requested_at FROM spine.member_sign_ins s WHERE s.tenant_id = %s AND s.kind = 'code' "
    "AND s.challenge_hash = %s ORDER BY s.sign_in_id FOR UPDATE")


def verify(conn, *, tenant_id: str, challenge_hash: bytes, endpoint: str, code: str) -> tuple[str, str | None]:
    """One try of a typed code in the browser that asked. Returns `(answer, session token or None)`, the answer one
    of `no_challenge`, `too_many`, `fresh`, `not_fresh`, `again_fresh`, `again_not_fresh` (a match already used:
    a double press or a lost reply) and `wrong`. Every `wrong` runs the same statements: the lock, one UPDATE."""
    key = secret()
    if key is None:
        raise ValueError("SPINE_SESSION_SECRET is unset")
    mine = handle_mac(key, tenant_id, endpoint)
    typed = code_mac(key, tenant_id, challenge_hash, code)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(_LOCK_CHALLENGE, (tenant_id, challenge_hash))
        rows = cur.fetchall()
        if not rows:
            return "no_challenge", None
        if sum(r[5] for r in rows) >= MAX_TRIES:
            return "too_many", None
        matched = [r for r in rows if r[2] is not None and hmac.compare_digest(bytes(r[1]), mine)
                   and hmac.compare_digest(bytes(r[2]), typed)]
        live = [r for r in matched if r[3] and r[4] is None]
        if live:
            sign_in_id = live[0][0]
            seat = _fresh(cur, tenant_id, endpoint)
            if seat is None:
                _consume(cur, tenant_id, sign_in_id, "not_fresh")
                return "not_fresh", None
            token = new_token()
            cur.execute("INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, token_hash, member_ref, "
                        "contact_id, proof, started_at, ends_at) VALUES (%s, 'session', 'sms', %s, %s, %s, "
                        "'code_sms', now(), now() + make_interval(hours => %s))",
                        (tenant_id, token_hash(token), seat[0], seat[1], SESSION_HOURS))
            _consume(cur, tenant_id, sign_in_id, "fresh")
            return "fresh", token
        used = [r for r in matched if r[4] is not None]
        if used:
            return f"again_{used[0][4]}", None
        newest = max(rows, key=lambda r: (r[6], r[0]))[0]
        cur.execute("UPDATE spine.member_sign_ins SET tries = tries + 1 WHERE tenant_id = %s AND sign_in_id = %s",
                    (tenant_id, newest))
        return "wrong", None


def _consume(cur, tenant_id: str, sign_in_id: str, how: str) -> None:
    cur.execute("UPDATE spine.member_sign_ins SET consumed_at = now(), consumed_as = %s WHERE tenant_id = %s "
                "AND sign_in_id = %s AND consumed_at IS NULL", (how, tenant_id, sign_in_id))


def _fresh(cur, tenant_id: str, endpoint: str) -> tuple[str, str] | None:
    """FRESH, read now: `(member_ref, contact_id)` when (a) exactly one CURRENT member (a membership of any relation,
    unsuperseded and valid now) holds a live contact on this number, and (b) her newest `sis.` contact row for the
    channel (latest `mirrored_at`, live or superseded; a tie with two numbers fails) names this number. (c), a live
    membership, follows from (a). Otherwise None."""
    cur.execute(
        "SELECT DISTINCT c.member_ref FROM spine.member_contacts c WHERE c.tenant_id = %s AND c.channel = 'sms' "
        "AND c.endpoint = %s AND c.superseded_at IS NULL AND EXISTS (SELECT 1 FROM spine.memberships m "
        "WHERE m.tenant_id = %s AND m.member_ref = c.member_ref AND m.superseded_at IS NULL "
        "AND m.valid_from <= now() AND (m.valid_to IS NULL OR m.valid_to > now()))",
        (tenant_id, endpoint, tenant_id))
    holders = cur.fetchall()
    if len(holders) != 1:
        return None
    [(member_ref,)] = holders
    cur.execute(
        "SELECT DISTINCT c.endpoint FROM spine.member_contacts c WHERE c.tenant_id = %s AND c.member_ref = %s "
        "AND c.channel = 'sms' AND left(c.source, 4) = 'sis.' AND c.mirrored_at = (SELECT max(d.mirrored_at) "
        "FROM spine.member_contacts d WHERE d.tenant_id = %s AND d.member_ref = %s AND d.channel = 'sms' "
        "AND left(d.source, 4) = 'sis.')", (tenant_id, member_ref, tenant_id, member_ref))
    if cur.fetchall() != [(endpoint,)]:
        return None
    cur.execute("SELECT c.contact_id::text FROM spine.member_contacts c WHERE c.tenant_id = %s "
                "AND c.member_ref = %s AND c.channel = 'sms' AND c.endpoint = %s AND c.superseded_at IS NULL "
                "ORDER BY c.mirrored_at DESC, c.contact_id LIMIT 1", (tenant_id, member_ref, endpoint))
    return member_ref, cur.fetchone()[0]
