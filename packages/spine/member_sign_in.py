"""THE MEMBER'S CODE DOOR: its record and its lane (issue #504, slice 1.1, first part).

**WHOSE, AND UNDER WHAT.** The founder's ruling 144 (a one-time code sent to the contact on file opens the member's
record), his seated words (ruling 325; `api/member_code.py` holds them), and his decision of 26 November 2026 on
#504: a code opens a session only when exactly one current member holds that number, the campus's own records last
gave it to her, and her membership is live. Anyone else is sent to a named person at `/ask`.

**WHAT HAPPENS.** `request` writes one `code` row for each readable phone number asked for at `/m/code`, whatever
the database holds, in one statement. The worker's `member_code` organ (`lane`), LAST in the beat, after every
notice and both page passes and on a budget of its own, settles the junk in three statements (a send freeze, the
stale, the numbers nobody holds) and then texts, one row at a time, a number held by a current member, not stopped,
under its cap. Typing the code in the browser that asked, and the session it may open, are this slice's second
part.

**NO SECRET AT REST.** A code row holds the sha256 of the browser's challenge, an HMAC of the number and, once
sent, an HMAC of the code, each keyed by `SPINE_SESSION_SECRET` and the campus.
The number and the code reach the wire and nothing else. Reports and errors
name outcome classes, counts and exception types, never a value.

**THE NUMBERS** below are PROVISIONAL (ruling 209: a fictional campus only) and are not yet checked against the
founder's register of provisional settings.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import secrets

from packages.spine.notify.freeze import send_frozen
from packages.spine.reasons import has_visible_character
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
#: PROVISIONAL (ruling 209): sends per number, (count, window minutes), short and long.
CAP_SHORT = (3, 15)
#: PROVISIONAL (ruling 209)
CAP_LONG = (5, 24 * 60)
#: PROVISIONAL (ruling 209): rows sent per beat.
SENDS_PER_BEAT = 20
#: PROVISIONAL (ruling 209): seconds the lane may keep handing rows to the wire in one beat.
MEMBER_CODE_BUDGET_SECONDS = 5.0

_HANDLE = b"libration.member_handle\x00"
_CODE = b"libration.member_code\x00"
_log = logging.getLogger(__name__)

#: Fail-closed institutional mirror source prefixes for Ruling #504 ("the campus's own
#: records last gave it to her"). Member-originated (`member_sms_start`, `member_sms_stop`,
#: `member_sms_stop_all`, `member.declaration`), self-asserted, unknown, blank, padded, or
#: non-ASCII sources are refused.
_CAMPUS_CONTACT_SOURCE_PREFIXES = (
    "sis.",
    "hr.",
    "registrar.",
    "directory.",
    "idp.",
    "campus.",
)


def _is_campus_contact_source(source: object) -> bool:
    """Return True iff `source` names a campus institutional mirror feed (Ruling #504)."""
    if type(source) is not str or not source or len(source) > 64:
        return False
    if not all(0x21 <= ord(ch) <= 0x7E for ch in source):
        return False
    lowered = source.lower()
    if not lowered.startswith(_CAMPUS_CONTACT_SOURCE_PREFIXES):
        return False
    segments = lowered.split(".")
    if len(segments) < 2 or any(not seg for seg in segments):
        return False
    return all(
        seg[0].isalnum() and all(ch.isalnum() or ch in ("_", "-") for ch in seg)
        for seg in segments
    )


def _campus_records_last_gave_to(live_holders, superseded_rows, sole_member: str) -> bool:
    """Return True iff `sole_member` holds a live campus-record contact row whose timestamps
    strictly dominate (`as_of > other.as_of` and `mirrored_at >= other.mirrored_at`):
      * every non-campus live contact row for `sole_member`,
      * every other live holder on the number, AND
      * every superseded campus-record assignment to another member on the number."""
    sole_rows = [row for row in live_holders if row[0] == sole_member]
    other_live_rows = [row for row in live_holders if row[0] != sole_member]
    other_superseded_campus_rows = [
        row for row in superseded_rows
        if row[0] != sole_member and _is_campus_contact_source(row[2])
    ]
    sole_campus_rows = [row for row in sole_rows if _is_campus_contact_source(row[2])]
    sole_non_campus_rows = [row for row in sole_rows if not _is_campus_contact_source(row[2])]
    if not sole_campus_rows:
        return False
    checked_rows = (*live_holders, *other_superseded_campus_rows)
    for row in checked_rows:
        if row[3] is None or row[4] is None:
            return False
    competing = (*sole_non_campus_rows, *other_live_rows, *other_superseded_campus_rows)
    try:
        ref = checked_rows[0]
        for row in checked_rows:
            _ = row[3] < ref[3]
            _ = row[4] < ref[4]
            _ = row[3] < row[4]
        return any(
            all(c[3] > comp[3] and c[4] >= comp[4] for comp in competing)
            for c in sole_campus_rows
        )
    except TypeError:
        return False


def secret() -> bytes | None:
    """`SPINE_SESSION_SECRET`, read every call; unset, empty, or with no visible character (white space or
    zero-width characters only, a key anyone would guess) is unconfigured, by the product's one reader of
    "blank" (`reasons.has_visible_character`). Never `session._secret`'s per-process fallback, which would forget
    every code at a restart."""
    value = os.environ.get("SPINE_SESSION_SECRET")
    return value.encode("utf-8") if has_visible_character(value) else None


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
        raise ValueError("SPINE_SESSION_SECRET is unset or has no visible character")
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
        "SELECT c.member_ref, c.opted_out, c.source, c.as_of, c.mirrored_at, "
        "EXISTS (SELECT 1 FROM spine.memberships m WHERE m.tenant_id = %s "
        "AND m.member_ref = c.member_ref AND m.superseded_at IS NULL AND m.valid_from <= now() "
        "AND (m.valid_to IS NULL OR m.valid_to > now())), "
        "c.superseded_at IS NULL FROM spine.member_contacts c "
        "WHERE c.tenant_id = %s AND c.channel = 'sms' AND c.endpoint = %s",
        (tenant_id, tenant_id, endpoint))
    all_rows = cur.fetchall()
    live_holders = [row for row in all_rows if row[6]]
    superseded_rows = [row for row in all_rows if not row[6]]
    if not live_holders:
        return "not_on_file", None
    current_rows = [row for row in live_holders if row[5]]
    if not current_rows:
        return "not_sent_departed", None
    current_members = {row[0] for row in current_rows}
    if len(current_members) != 1:
        return "not_on_file", None
    [sole_member] = current_members
    if (
        type(sole_member) is not str
        or not has_visible_character(sole_member)
        or sole_member[0].isspace()
        or sole_member[-1].isspace()
        or any(row[0] == sole_member and not row[5] for row in live_holders)
    ):
        return "not_on_file", None
    cur.execute("SELECT EXISTS (SELECT 1 FROM spine.channel_suppressions x WHERE x.tenant_id = %s "
                "AND x.channel = 'sms' AND x.endpoint = %s AND x.suppressed AND x.superseded_at IS NULL)",
                (tenant_id, endpoint))
    if cur.fetchone()[0] or any(row[1] for row in live_holders):
        return "suppressed", None
    if not _campus_records_last_gave_to(live_holders, superseded_rows, sole_member):
        return "not_on_file", None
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
    try:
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
        except (SendAmbiguous, SendNotAttempted):
            outcome = "ambiguous"
        else:
            outcome = "sent"
        with conn.transaction(), conn.cursor() as cur:
            _done(cur, tenant_id, sign_in_id, outcome, state="sending")
        return outcome
    finally:
        try:
            wire_open.close()
        except Exception as exc:  # noqa: BLE001 — teardown error must never abort settlement or mask an earlier failure
            _log.warning("member_sign_in wire close failed: %s", type(exc).__name__)

