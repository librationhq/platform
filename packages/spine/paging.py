"""THE PAGE LANE — the law runs and records; no page reaches anyone yet.
After hours a breach is to reach one on-call human (the ruled arc under
"Prep + on-call page", 2026-08-28; channel ruled the same day: THE
SEAM). Until a provider is wired behind that seam (below), a page is a
row, a seal and a live ack clock, and nothing is sent; the capability
ledger's page-lane rows (I-10, J-2.unavailable) carry that state.
*(Corrected 2026-10-25, PG-1: from PG-1, `page_delivery` also delivers each
page row to the named primary seat of a fictional campus's on-call roster
over the SMS seam when one is configured, fakes only in this repository,
and seals each attempt as `page.delivery_attempted`; this module itself
still sends nothing.)*
*(Corrected 2026-10-27, PG-2: from PG-2 the stale seal names the backup
when the campus's current on-call roster names one, and
`none_configured` otherwise, and `page_delivery` then pages that backup
or asks for the campus's manual path; this module still sends nothing,
so the seam paragraph below stays true.)*
*(Corrected 2026-11-22, issue #634: arm 1 also pages, after hours, every
open escalation of an appeal nobody has answered (`appeal_clocks`, subject
`appeal_unanswered`, subject id the appeal's), a fourth subject beside the
three below; the lane, its words and its idempotence are unchanged.)*
*(Corrected 2026-11-25, issue #528; updated 2026-12-06, issue #1522 / R12 A:
arm 1 also pages, after hours, every record request nobody answered past its
clock (`record_requests`, subject `record_request_unanswered`, card-less) with
at most ONE counted page per round (`item_count`, `record_request_page_items`),
and each open flood episode of them once (`record_request_flood`), each subject
a commitment under a request's salt, never a request id; acknowledging a
counted page stops only that page's escalation while every request keeps its
own clock.)*

The charter, from the ruling itself: after hours the machine does ALL
the work and holds NONE of the authority; urgent breaches page the
on-call human. This module is the paging half. "Urgent breaches" maps
to three subject classes, each already named by the record (the third
joined 2026-08-28 under his "Both, staged" ruling on the lane's ⚑):

  * every OPEN `spine.escalation_tasks` row — floor 4's own engine
    (`escalation.sweep_stale`) opens one exactly when a ratified clock
    ran out on a card nobody moved, a draft nobody signed, or an
    assignment nobody acknowledged. At 2 AM there is no other watcher,
    so every breach the floor made visible is page-worthy; narrowing
    that set is his call, disclosed on the lane's sheet (⚑). A
    `handoff_unpaged` task never joins it: it opens only where nobody can
    be paged, and its emergency has a page of its own, sent at any hour
    as soon as a contact exists (`triage/handoff.py`, pass 5).
  * every un-reconciled `spine.staging_quarantine` row — the fold's own
    docstring has owed this pager since F5 ("`paged_at` stays NULL — no
    pager is wired to this process"): a quarantined seal is the record
    failing to keep its own promise, and a human should know tonight,
    not at the next sitting. The 0002 column `paged_at` is the reserved
    seam this sweep finally fills.
  * every OPEN `spine.restore_reach_tasks` row with `high_need = true`
    — the gravest class in the system, whose 2026-08-11 ratified row
    (0091) says it "pages the named human immediately at timeout" and
    which paged NO ONE until his "Both, staged" ruling: the on-call
    leg is wired here; the named-human leg is STAGED for the
    operator-contacts lane (no such fabric exists yet — 0092's own
    comment: operators carry "NEVER a person's email/phone"). The
    payload is content-minimal by law: task and notice ids only, never
    `member_ref` — a page says someone is unreached, the console says
    who.

THE CHANNEL IS THE SEAM (sms.py's pattern): no provider, credential, or
network call exists behind this module, and 0120's CHECK admits exactly
`channel = 'seam'` so a second dialect is impossible by construction
until the wire gate versions it alongside a real adapter. A page row
therefore claims only that the LAW ran — the trigger fired, the row and
seal exist, the ack clock is live — never that anything physical was
sent (§5.6a's honesty ceiling, applied to staff).

THE WINDOW GATES ARMS 1–2 ONLY (the high-need arm is ANY-HOUR by his
4AM-council ruling, 2026-08-29): during `business_hours` the
campus is watching itself and no page fires, but the STALE arm runs on
every beat regardless — a page sent at 2 AM and still unanswered at
9 AM is a debt daylight does not forgive.

Idempotence is the schema's: one page per (tenant, subject) ever
(`page_one_per_subject`); a resolved task re-breaching later is a NEW
task_id and pages anew. Returns are COUNTS, never rows with people in
them (γ-D2: refs stay in the sealed record, out of the beat log).

An unconfigured on-call contact reports itself (`window.py`'s
unconfigured-honest pattern) rather than raising: the contact is
per-campus operator data a mid-setup campus lawfully lacks, and the
beat log naming the gap every beat is the debt staying visible. The
ack-clock POLICY row is different — 0120 seeds it, so a missing row is
a broken deploy and raises loudly (`escalation._clock_minutes`'s law).
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid5

try:
    from psycopg import InterfaceError as _PgInterfaceError
    from psycopg import InternalError as _PgInternalError
    from psycopg import IsolationLevel as _PgIsolationLevel
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
    _TX_STATUS_NAMES: tuple[tuple[object, str], ...] = (
        (_PgTransactionStatus.IDLE, "IDLE"),
        (_PgTransactionStatus.ACTIVE, "ACTIVE"),
        (_PgTransactionStatus.INTRANS, "INTRANS"),
        (_PgTransactionStatus.INERROR, "INERROR"),
        (_PgTransactionStatus.UNKNOWN, "UNKNOWN"),
    )
except Exception:  # pragma: no cover
    _PgInterfaceError = None
    _PgInternalError = None
    _PgIsolationLevel = None
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None
    _TX_STATUS_NAMES = ()


def _tx_status_label(status: object) -> str:
    for singleton, label in _TX_STATUS_NAMES:
        if status is singleton:
            return label
    return "invalid"

from packages.spine.appeal import _SQL_STRIP_SEAT_RE
from packages.spine.escalation import (
    APPEAL_KIND, UNPAGED_KIND, appeal_unanswered_sql)
from packages.spine.record_requests import (
    FLOOD_KIND, UNANSWERED_KIND as RECORD_KIND, anyone_can_read,
    live_counted_page_counts, page_subject)
from packages.spine.reasons import (
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.roles import is_canonical_operator_handle
from packages.spine.tenancy import assert_session_tenant
from packages.spine.waiting_alarm import PAGE_CARD, hold_card, unnamed_card

_MAX_PG_TZ_OFFSET = timedelta(hours=15, minutes=59)

#: Sentinel `spine.pages.contact_ref` written when a non-appeal elevated card
#: has zero W6-3-eligible active non-shield seats on the campus. Contains a
#: space so it can never match a valid `spine.operators.handle`
#: (`^[!-~]{1,64}$`) and never names an implicated seat.
MANUAL_REQUIRED_CONTACT = "manual required"


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `conn` is closed/broken or `exc` (or any exception in
    its `__cause__`, `__context__`, or `ExceptionGroup.exceptions` graph) is
    a fatal outage (`InterfaceError`, `InternalError`, `OSError`, `MemoryError`) (#3471)."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        return True
    fatal_types: tuple[type[BaseException], ...] = (OSError, MemoryError)
    if _PgInterfaceError is not None:
        fatal_types = (*fatal_types, _PgInterfaceError)
    if _PgInternalError is not None:
        fatal_types = (*fatal_types, _PgInternalError)
    stack: list[BaseException] = [exc]
    seen: set[int] = set()
    while stack:
        cur = stack.pop()
        if id(cur) in seen:
            continue
        seen.add(id(cur))
        if isinstance(cur, fatal_types):
            return True
        if isinstance(cur, BaseExceptionGroup):
            stack.extend(cur.exceptions)
        if cur.__cause__ is not None:
            stack.append(cur.__cause__)
        if cur.__context__ is not None:
            stack.append(cur.__context__)
    return False


def _normalize_sweep_now(now: object) -> datetime:
    """Validate and materialize ``now`` to an exact aware UTC ``datetime``
    via a single ``utcoffset()`` call (#3470).

    Rejects non-exact ``datetime`` (including subclasses), naive datetimes,
    ``tzinfo`` returning ``None`` or non-exact ``timedelta``, out-of-range
    offsets outside ``[-15:59, +15:59]``, and UTC boundary overflows.
    """
    if type(now) is not datetime or now.tzinfo is None:
        raise ValueError("now must be a timezone-aware exact datetime")
    try:
        offset = now.utcoffset()
    except Exception as exc:
        raise ValueError("now must be a timezone-aware exact datetime") from exc
    if type(offset) is not timedelta:
        raise ValueError("now must be a timezone-aware exact datetime")
    if offset < -_MAX_PG_TZ_OFFSET or offset > _MAX_PG_TZ_OFFSET:
        raise ValueError(
            "now must be a timezone-aware exact datetime with UTC offset "
            "within [-15:59, +15:59]"
        )
    try:
        utc_naive = now.replace(tzinfo=None) - offset
    except OverflowError as exc:
        raise ValueError(
            "now must be a timezone-aware exact datetime representable in UTC"
        ) from exc
    return utc_naive.replace(tzinfo=timezone.utc)


@contextmanager
def _read_snapshot(conn):
    """Run paging read queries inside ONE atomic snapshot without leaking
    an uncommitted transaction (#3291).

    - ``closed is True`` or live psycopg status outside ``IDLE``/``INTRANS``
      (``INERROR``, ``ACTIVE``, ``UNKNOWN``): fails closed with ``RuntimeError``.
    - ``autocommit=False`` + ``IDLE``: enters a ``REPEATABLE READ, READ ONLY``
      transaction via ``conn.transaction()``, returning ``conn`` cleanly to
      ``IDLE`` on success, empty result, or exception.
    - ``INTRANS`` (caller-owned transaction) or ``autocommit=True``: runs
      directly on ``conn`` without nesting ``BEGIN`` or ``SET TRANSACTION``.
    - Offline test doubles (including ``MagicMock``) whose
      ``conn.info.transaction_status`` is not a real
      ``psycopg.pq.TransactionStatus``: runs directly on ``conn``.
    """
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        raise RuntimeError("paging read refused: connection is closed")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if _PgTransactionStatus is None or type(tx_status) is not _PgTransactionStatus:
        yield
        return
    if tx_status is _TX_IDLE:
        if getattr(conn, "autocommit", False) is True:
            yield
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    if tx_status is _TX_INTRANS:
        yield
        return
    raise RuntimeError(
        "paging read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


def _ack_minutes(cur) -> int:
    cur.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = "
        "'oncall_page_ack' ORDER BY version DESC LIMIT 1")
    row = cur.fetchone()
    if row is None:
        # LOUD, never a quiet zero: 0120 seeds this row, so its absence
        # is a broken deploy, not an unconfigured campus.
        raise LookupError(
            "send_policy carries no 'oncall_page_ack' row — the page "
            "clock is unconfigured and this sweep refuses to guess")
    return row[0]["minutes"]


def _operational_seat_eligible_sql(seat_expr: str) -> str:
    """SQL boolean predicate over `%(t)s`: True iff `seat_expr` resolves to
    an active operator of this campus (`spine.operators.active = true`) who
    does NOT hold any Ruling-140 shield role (`roles.SHIELD_SEATS` in
    `spine.operator_roles`, issue #3159)."""
    from packages.spine.roles import SHIELD_SEATS

    return (
        "EXISTS (SELECT 1 FROM spine.operators o "
        f"WHERE o.tenant_id = %(t)s AND o.handle = {seat_expr} AND o.active) "
        f"AND {seat_expr} NOT IN (" + SHIELD_SEATS + ")"
    )


def _non_appeal_seat_eligible_sql(seat_expr: str,
                                  card_id_expr: str | None = None) -> str:
    """SQL boolean predicate over `%(t)s`: True iff `seat_expr` is an active,
    non-shield campus operator and (when `card_id_expr` is supplied) is not
    W6-3 implicated on elevated `card_id_expr`."""
    if card_id_expr is None:
        return _operational_seat_eligible_sql(seat_expr)
    return (
        _operational_seat_eligible_sql(seat_expr)
        + " AND NOT "
        + _cards_implicate_seat_sql(
            seat_expr, f"({card_id_expr})::pg_catalog.uuid")
    )


def _canonical_operator_ref_sql(expr: str) -> str:
    """Pure-SQL non-recursive W6-3 operator-ref canonicalizer using only
    `pg_catalog.` calls and zero bind parameters (issue #2230, #3725):
      1. Strip `appeal._SQL_STRIP_SEAT_RE` (all invisible, control, filler,
         Default_Ignorable, variation-selector, and whitespace code points)
         BEFORE AND AFTER `pg_catalog.normalize(..., 'NFKC')`, then apply
         PG18 `pg_catalog.casefold` under `pg_unicode_fast` coerced back to
         `default`.
      2. Non-recursively unwrap arbitrary-depth leading `{`/`}`/`urn:uuid:`/
         `uuid:`/`urn:` prefixes and trailing `{`/`}` wrappers.
      3. When the unwrapped value is a 36-char dashed or 32-char hex UUID,
         return `(unwrapped)::pg_catalog.uuid::pg_catalog.text`; otherwise
         return `base` so non-UUID handles like `'urn:ops-clean'` never
         collide with `'ops-clean'`."""
    base_norm = (
        "pg_catalog.casefold("
        "pg_catalog.regexp_replace("
        "pg_catalog.normalize("
        "pg_catalog.regexp_replace("
        f"COALESCE(({expr})::pg_catalog.text, ''), "
        + _SQL_STRIP_SEAT_RE + ", '', 'g'), "
        "'NFKC'), "
        + _SQL_STRIP_SEAT_RE + ", '', 'g'"
        ") COLLATE pg_catalog.\"pg_unicode_fast\""
        ") COLLATE pg_catalog.\"default\""
    )
    unwrap_expr = (
        "pg_catalog.regexp_replace("
        "pg_catalog.regexp_replace("
        "_b.base, "
        r"'^(?:[{}]|urn:uuid:|uuid:|urn:)+', ''), "
        r"'[{}]+$', '')"
    )
    return (
        "(SELECT CASE "
        "WHEN _u.unwrapped OPERATOR(pg_catalog.~) "
        "'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' "
        "OR _u.unwrapped OPERATOR(pg_catalog.~) '^[0-9a-f]{32}$' "
        "THEN (_u.unwrapped)::pg_catalog.uuid::pg_catalog.text "
        "ELSE _b.base END "
        f"FROM LATERAL (SELECT {base_norm} AS base) _b "
        f"CROSS JOIN LATERAL (SELECT {unwrap_expr} AS unwrapped) _u)"
    )


#: PostgreSQL ARE matching `reasons._PG_UUID_RE` (hyphenated, 32-hex, or
#: braced hyphenated/32-hex, no trailing newline) for validating UUID text
#: before casting to `::pg_catalog.uuid` (#3727, #2230).
_PG_UUID_ARE = (
    r"\A(?:[{][0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}[}]|[{][0-9a-fA-F]{32}[}]|"
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{12}|[0-9a-fA-F]{32})\Z"
)


def _emergency_card_uuid_sql(alias: str) -> str:
    """UUID-validated `#1063` born emergency card id from `concerns.emergency`."""
    col = f"{alias}.concerns->'emergency'->'card_id'"
    txt = f"{alias}.concerns->'emergency'->>'card_id'"
    return (
        f"(CASE WHEN pg_catalog.jsonb_typeof({alias}.concerns) = 'object' "
        f"AND pg_catalog.jsonb_typeof({alias}.concerns->'emergency') = 'object' "
        f"AND pg_catalog.jsonb_typeof({col}) = 'string' "
        f"AND ({txt}) OPERATOR(pg_catalog.~) '{_PG_UUID_ARE}' "
        f"THEN ({txt})::pg_catalog.uuid END)"
    )


def _require_read_committed(cur, *, conn=None,
                            action: str = "acknowledge_page") -> None:
    """Enforce READ COMMITTED isolation before locked eligibility and W6-3
    guards so concurrent operator deactivations, shield-role grants, or card
    elevations cannot hide behind a stale snapshot (#2230)."""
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
            f"(got transaction_isolation={level!r})")


def _cards_implicate_seat_sql(seat_expr: str, card_ids_sql: str) -> str:
    """SQL boolean predicate over `%(t)s`: True iff any card in `card_ids_sql`
    (a SELECT of them, or one card's expression, NULL for none)
    is elevated (`spine.reports.shield_level = 'elevated'`) and either:
      1. is pre-routing (`implicated_refs IS NULL` or empty `'{}'`) and
         `seat_expr` is not an active shield seat (fail closed, matching
         `appeal.py:1489-1493` / `retention.py:1002-1003`); OR
      2. has corrupted non-empty `implicated_refs` containing any `NULL` or
         empty-after-canonicalization element (e.g. `''`, whitespace, ZWSP)
         (fail closed for ALL seats, matching `appeal.py:1239-1257, 1485-1486`); OR
      3. names `seat_expr` (matched by canonical handle OR `operator_id` UUID
         via `_canonical_operator_ref_sql`) in `spine.cards.implicated_refs`
         (W6-3 / 0038, issue #2230).
    Re-checks `shield_level = 'elevated'` so ordinary cards are never affected.

    THE CARDS BY THEIR KEY, AND THEIR REPORTS BY THEIRS, at any size of the campus
    and before its tables' first ANALYZE. `ARRAY(...)` finds the ids first, once
    for each row that asks. `OFFSET 0` changes no answer; it keeps PostgreSQL from
    turning either EXISTS into a join. As `IN (...)` in a join, a card that is
    itself a question (`PAGE_CARD`) was compared with every card of the campus,
    and each of those with every report."""
    from packages.spine.roles import SHIELD_SEATS

    canon_seat_expr = _canonical_operator_ref_sql(seat_expr)
    canon_ref_expr = _canonical_operator_ref_sql("ref_imp.raw_ref")
    canon_o_i_handle = _canonical_operator_ref_sql("o_i.handle")
    if not card_ids_sql.startswith("SELECT "):
        card_ids_sql = f"SELECT ({card_ids_sql})::pg_catalog.uuid"
    return (
        "EXISTS (SELECT 1 FROM spine.cards c_imp "
        "WHERE c_imp.tenant_id = %(t)s "
        f"AND c_imp.card_id = ANY (ARRAY({card_ids_sql})) "
        "AND EXISTS (SELECT 1 FROM spine.reports e_imp "
        "  WHERE e_imp.tenant_id = %(t)s "
        "    AND e_imp.card_id = c_imp.card_id "
        "    AND e_imp.shield_level = 'elevated' OFFSET 0) "
        "AND EXISTS (SELECT 1 "
        f"  FROM LATERAL (SELECT {canon_seat_expr} AS canon_seat) cs_imp "
        "  WHERE cs_imp.canon_seat IS NULL "
        "    OR cs_imp.canon_seat = '' "
        "    OR ((c_imp.implicated_refs IS NULL "
        "         OR pg_catalog.cardinality(c_imp.implicated_refs) = 0) "
        "        AND NOT EXISTS (SELECT 1 FROM spine.operators o_sh "
        "          WHERE o_sh.tenant_id = %(t)s "
        "            AND o_sh.active "
        f"           AND o_sh.handle = ({seat_expr})::pg_catalog.text "
        "            AND o_sh.handle IN (" + SHIELD_SEATS + "))) "
        "    OR EXISTS (SELECT 1 "
        "      FROM pg_catalog.unnest(c_imp.implicated_refs) AS ref_imp(raw_ref) "
        "      LEFT JOIN LATERAL ("
        f"        SELECT o_i.operator_id, {canon_o_i_handle} AS canon_handle "
        "        FROM spine.operators o_i "
        "        WHERE o_i.tenant_id = %(t)s "
        f"         AND ({canon_o_i_handle} = cs_imp.canon_seat "
        "               OR o_i.operator_id::pg_catalog.text = cs_imp.canon_seat)"
        "      ) o_imp ON true "
        "      CROSS JOIN LATERAL ("
        f"        SELECT CASE WHEN ref_imp.raw_ref IS NULL THEN NULL ELSE {canon_ref_expr} END AS canon_ref"
        "      ) cr_imp "
        "      WHERE ref_imp.raw_ref IS NULL "
        "        OR cr_imp.canon_ref = '' "
        "        OR cr_imp.canon_ref = cs_imp.canon_seat "
        "        OR (o_imp.canon_handle IS NOT NULL "
        "            AND cr_imp.canon_ref = o_imp.canon_handle) "
        "        OR (o_imp.operator_id IS NOT NULL "
        "            AND cr_imp.canon_ref = o_imp.operator_id::pg_catalog.text))) "
        "OFFSET 0)"
    )


def _appeal_implicated_sql(seat_expr: str, appeal_id_expr: str,
                           card_id_expr: str | None = None) -> str:
    """SQL boolean predicate over `%(t)s`: True iff `seat_expr` (matched by
    canonical handle OR `operator_id` UUID via `_canonical_operator_ref_sql`)
    is blocked under W6-3 on an elevated card for appeal `appeal_id_expr`
    (both `ap.card_id` and its UUID-validated `#1063` born emergency card
    `ap.concerns->'emergency'->>'card_id'`) or (when supplied) `card_id_expr`
    (W6-3 / 0038, issue #2230, #3727). Re-checks `shield_level = 'elevated'`
    so ordinary cards are never affected."""
    em = _emergency_card_uuid_sql("ap_imp")
    card_ids_sql = (
        "SELECT ap_imp.card_id AS cid FROM spine.appeals ap_imp "
        f"WHERE ap_imp.tenant_id = %(t)s AND ap_imp.appeal_id = {appeal_id_expr} "
        "AND ap_imp.card_id IS NOT NULL "
        f"UNION SELECT {em} AS cid FROM spine.appeals ap_imp "
        f"WHERE ap_imp.tenant_id = %(t)s AND ap_imp.appeal_id = {appeal_id_expr} "
        f"AND {em} IS NOT NULL"
    )
    if card_id_expr is not None:
        card_ids_sql += (
            f" UNION SELECT ({card_id_expr})::pg_catalog.uuid AS cid "
            f"WHERE ({card_id_expr}) IS NOT NULL"
        )
    return _cards_implicate_seat_sql(seat_expr, card_ids_sql)


def _appeal_seat_eligible_sql(seat_expr: str, appeal_id_expr: str, *,
                              card_id_expr: str | None = None) -> str:
    """SQL boolean predicate over `%(t)s` and `%(non_contested)s`: True iff
    `seat_expr` is an active, non-shield operator of this campus who is not
    contested on appeal `appeal_id_expr` (issue #730) and not W6-3 implicated
    on an elevated card for that appeal (or `card_id_expr`, issue #2230).
    Keeps `spine.appeals.created_at` strictly inside SQL."""
    from packages.spine.appeal import _contested_sql, _opened_seq_sql

    return (
        _operational_seat_eligible_sql(seat_expr)
        + " AND NOT EXISTS (SELECT 1 FROM spine.appeals ap "
        f"WHERE ap.tenant_id = %(t)s AND ap.appeal_id = {appeal_id_expr} "
        "AND ap.concerns ? 'report_id' "
        "AND EXISTS (SELECT 1 FROM ("
        + _contested_sql("ap.card_id", "ap.created_at",
                         _opened_seq_sql("ap.appeal_id::text"))
        + f") k WHERE k.handle = {seat_expr})) "
        "AND NOT " + _appeal_implicated_sql(seat_expr, appeal_id_expr,
                                            card_id_expr=card_id_expr)
    )


def _cascade(cur, tenant_id: str, *, subject_kind: str | None = None,
             subject_id=None, page_id=None, card_id=None) -> str:
    """What the stale seal may truthfully say: `backup` when the campus's
    newest on-call roster revision names an eligible backup seat, else
    `none_configured`. Every subject requires the backup seat to resolve to
    an active non-shield operator (issue #3159), not be W6-3 implicated on an
    elevated card, and not already have been targeted via a backup delivery
    attempt. For `APPEAL_KIND`, the backup seat must also be non-contested on
    that appeal (issue #730, evaluated strictly inside SQL) and not already
    named in `pages.contact_ref`. A pure read on the sweep's own cursor."""
    if subject_kind == APPEAL_KIND and subject_id is not None:
        from packages.spine.appeal import _NON_CONTESTED_ACTS

        params: dict = {"t": tenant_id, "appeal": str(subject_id),
                        "non_contested": _NON_CONTESTED_ACTS}
        if page_id is not None:
            params["page_id"] = page_id
            from_clause = (
                "SELECT 1 FROM spine.oncall_roster r "
                "LEFT JOIN spine.pages p "
                "  ON p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
                "WHERE r.tenant_id = %(t)s "
            )
            if card_id is not None:
                params["card_id"] = str(card_id)
                card_id_expr = "COALESCE(p.card_id, %(card_id)s::pg_catalog.uuid)"
            else:
                card_id_expr = "p.card_id"
            already_backup_sql = (
                "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
                "    WHERE a.tenant_id = %(t)s AND a.page_id = %(page_id)s "
                "      AND a.slot = 'backup') "
                "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
                "    WHERE d.tenant_id = %(t)s AND d.page_id = %(page_id)s "
                "      AND d.phase = 'manual_required') "
                "  AND NOT EXISTS (SELECT 1 FROM spine.pages p "
                "    WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
                "      AND p.contact_ref = r.seat_ref)"
            )
        else:
            from_clause = (
                "SELECT 1 FROM spine.oncall_roster r "
                "WHERE r.tenant_id = %(t)s "
            )
            if card_id is not None:
                params["card_id"] = str(card_id)
                card_id_expr = "%(card_id)s::pg_catalog.uuid"
            else:
                card_id_expr = None
            already_backup_sql = ""
        cur.execute(
            from_clause
            + "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
            "  AND " + _appeal_seat_eligible_sql(
                "r.seat_ref", "%(appeal)s::uuid", card_id_expr=card_id_expr)
            + already_backup_sql,
            params)
        return "backup" if cur.fetchone() is not None else "none_configured"
    params = {"t": tenant_id}
    if page_id is not None:
        params["page_id"] = page_id
        params["manual_contact"] = MANUAL_REQUIRED_CONTACT
        if card_id is not None:
            params["card_id"] = str(card_id)
            card_id_expr = "COALESCE(p.card_id, %(card_id)s::pg_catalog.uuid)"
        else:
            card_id_expr = PAGE_CARD
        cur.execute(
            "SELECT 1 FROM spine.oncall_roster r "
            "LEFT JOIN spine.pages p "
            "  ON p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
            "WHERE r.tenant_id = %(t)s "
            "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
            "  AND " + _non_appeal_seat_eligible_sql(
                "r.seat_ref", card_id_expr=card_id_expr)
            + "  AND p.contact_ref IS DISTINCT FROM %(manual_contact)s "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = %(page_id)s "
            "      AND a.slot = 'backup') "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
            "    WHERE d.tenant_id = %(t)s AND d.page_id = %(page_id)s "
            "      AND d.phase = 'manual_required') "
            "  AND NOT (p.contact_ref IS NOT DISTINCT FROM r.seat_ref "
            "    AND EXISTS (SELECT 1 FROM spine.reports e_el "
            "      WHERE e_el.tenant_id = %(t)s "
            "        AND e_el.card_id = " + PAGE_CARD + " "
            "        AND e_el.shield_level = 'elevated'))",
            params)
        return "backup" if cur.fetchone() is not None else "none_configured"
    if card_id is not None:
        params["card_id"] = str(card_id)
        card_id_expr = "%(card_id)s::pg_catalog.uuid"
    else:
        card_id_expr = None
    cur.execute(
        "SELECT 1 FROM spine.oncall_roster r WHERE r.tenant_id = %(t)s "
        "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
        "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
        "  AND " + _non_appeal_seat_eligible_sql(
            "r.seat_ref", card_id_expr=card_id_expr),
        params)
    return "backup" if cur.fetchone() is not None else "none_configured"


class PageLanePartial(Exception):
    """Some arms of the lane paged, and at least one was refused: `report` is
    what moved, the sentence names each arm's error (round two of #528)."""

    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence)
        self.report = report


class AppealPageSeatIneligibleError(ValueError):
    """Raised by `acknowledge_page` when a seat is not eligible/addressed for
    an unanswered-appeal page (`APPEAL_KIND`), including on TOCTOU races after
    `page_addressed_to` (issue #2230)."""


class AppealPageSeatImplicatedError(AppealPageSeatIneligibleError):
    """Raised by `acknowledge_page` when a seat is W6-3 implicated on an
    elevated card of a page, so HTTP routes return flat 404 (`_FLAT_MISS_PAGE`)
    without a 403/404 existence oracle (issue #2230, Side-Kick R1 [P0-1])."""


def sweep_stale_pages(conn, *, tenant_id: str,
                      subject_kinds: tuple[str, ...] | None = None) -> int:
    """Window-blind stale sealing: overdue unacknowledged pages seal
    `page.stale_escalated` exactly once so `page_delivery` can escalate to
    backup / manual_required. When `subject_kinds` is given, only overdue
    pages in that subject set are sealed (used by `worker._page_lane` when
    `calendar_window` is unconfigured so any-hour harm-risk pages still
    escalate on overdue ack)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    if isinstance(subject_kinds, (str, bytes)):
        raise TypeError(
            "subject_kinds must be a sequence of strings, not str/bytes"
        )
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if subject_kinds is None:
                cur.execute(
                    "SELECT page_id, subject_kind, subject_id, card_id, "
                    "       ack_deadline "
                    "FROM spine.pages WHERE tenant_id = %s "
                    "  AND acked_at IS NULL AND stale_sealed_at IS NULL "
                    "  AND ack_deadline < now()",
                    (tenant_id,))
            else:
                cur.execute(
                    "SELECT page_id, subject_kind, subject_id, card_id, "
                    "       ack_deadline "
                    "FROM spine.pages WHERE tenant_id = %s "
                    "  AND acked_at IS NULL AND stale_sealed_at IS NULL "
                    "  AND ack_deadline < now() "
                    "  AND subject_kind = ANY(%s::text[])",
                    (tenant_id, list(subject_kinds)))
            overdue = cur.fetchall()
        counted_stale = {
            str(pid): 1
            for pid, kind, _s, _c, _d in overdue
            if kind == RECORD_KIND
        }
        live_stale = (
            live_counted_page_counts(
                conn, tenant_id=tenant_id, page_fallbacks=counted_stale)
            if counted_stale else {}
        )
    sealed = 0
    for page_id, subject_kind, subject_id, card_id, deadline in overdue:
        pid_key = str(page_id).lower()
        if (subject_kind == RECORD_KIND
                and live_stale.get(pid_key, 1) == 0):
            continue
        with conn.transaction():
            if (subject_kind == RECORD_KIND
                    and live_counted_page_counts(
                        conn, tenant_id=tenant_id,
                        page_fallbacks={pid_key: 1},
                    ).get(pid_key, 1) == 0):
                continue
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.pages SET stale_sealed_at = now() "
                    "WHERE tenant_id = %s AND page_id = %s "
                    "  AND acked_at IS NULL AND stale_sealed_at IS NULL "
                    "RETURNING page_id",
                    (tenant_id, page_id))
                if cur.fetchone() is None:
                    continue
                payload = {
                    "page_id": str(page_id),
                    "subject_kind": subject_kind,
                    "subject_id": str(subject_id),
                    "ack_deadline": deadline.isoformat(),
                    # §8.4's honesty: the seal names the backup only
                    # when the current roster names one (and for an
                    # appeal page, one that is eligible on that appeal),
                    # and says `none_configured` otherwise.
                    "cascade": _cascade(cur, tenant_id,
                                        subject_kind=subject_kind,
                                        subject_id=subject_id,
                                        page_id=page_id,
                                        card_id=card_id),
                    "_actor": {"type": "system_job",
                               "ref": "paging.sweep"}}
                if card_id is None:
                    # card_scope's card-free arm (0120): a quarantine or
                    # harm-risk page is the record's own machinery —
                    # system-scoped.
                    payload["scope"] = "system"
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s)",
                    (tenant_id, card_id, "page.stale_escalated",
                     json.dumps(payload)))
        sealed += 1
    return sealed


def sweep_pages(conn, *, tenant_id: str, window_at, now=None) -> dict:
    """One pass of the page lane. Returns counts:
    `{"stale_pages": s, "pages_sent": n, "quarantine_pages": q,
    "high_need_pages": h}` plus a `reason`/`unconfigured` key where an
    arm did not run, and observer_silent_pages when a silent observer is paged.

    `window_at` is the campus-window seam (`window.assemble_window`) —
    the organ's own seam guard means this is never called without one.
    `now` picks WHICH REGIME it is (walkable by a witness, as
    `_route_ratified` walks it); the ages and deadlines below are the
    DATABASE's clock against its own stamps, one clock for the durable
    machinery (`escalation.sweep_stale`'s law).
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    out: dict = {"stale_pages": 0, "pages_sent": 0, "quarantine_pages": 0,
                 "high_need_pages": 0}
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            # THE ONE GUARD, before any tenant-scoped read (the tenancy
            # tooth's lesson, verbatim from the escalation sweep): on the
            # bypassing role a mis-set tenant reads ANOTHER CAMPUS, and this
            # sweep would then page a stranger's on-call about it.
            assert_session_tenant(cur, tenant_id)
            # #3470: validate `window_at` callability and normalize `now`
            # strictly after tenancy and BEFORE Arms 1-3 execute/commit.
            if not callable(window_at):
                raise ValueError(
                    "window_at must be callable, got "
                    f"{type(window_at).__name__}")
            normalized_now = (
                None if now is None else _normalize_sweep_now(now))
            ack_minutes = _ack_minutes(cur)

    # (round two of #528, item E2) EACH ARM IN ITS OWN GUARD: an error in one
    # arm never stops another kind of page on this beat. Each arm's pages are
    # each their own transaction (`_page`), so what an arm wrote before it
    # failed stands; the lane reports what moved AND every arm's error
    # (`PageLanePartial`, which the worker's organ records as both).
    failed: list[str] = []

    def _guarded(name, arm):
        try:
            arm()
        except Exception as exc:  # noqa: BLE001 — one arm, never the lane
            if _is_fatal_world_error(conn, exc):
                raise
            failed.append(f"{name}: {type(exc).__name__}: {exc}")

    def _finish():
        if failed:
            raise PageLanePartial(out, "; ".join(failed))
        return out

    def _stale_arm():
        # ── the STALE arm, window-blind: overdue pages seal exactly once ──
        out["stale_pages"] += sweep_stale_pages(conn, tenant_id=tenant_id)


    _guarded('stale', _stale_arm)

    # ── the on-call contact (unconfigured-honest; every sending arm
    # needs a recipient, the any-hour arm included) ────────────────────
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT contact_ref, channel FROM spine.oncall_contacts "
                "WHERE tenant_id = %s", (tenant_id,))
            contact = cur.fetchone()
    if contact is None:
        out["unconfigured"] = "oncall_contact"
        return _finish()
    contact_ref, channel = contact

    def _high_need_arm():
        # ── arm 3 · ANY-HOUR: the unreached HIGH-NEED member (founder RULED 2026-08-28:
        # "Both, staged" — the on-call wired now, the named-human leg staged
        # for the operator-contacts lane; 0121 admits the subject class).
        # His 2026-08-11 sentence (0091): unreached HIGH-NEED "pages the
        # named human immediately at timeout". CONTENT-MINIMAL, deliberately:
        # the payload carries the task and its notice/card — NEVER
        # member_ref. A page says "someone high-need is unreached — open the
        # console"; the person's identity lives on the gated escalations
        # surface, not in a page row. ANY-HOUR, unlike its siblings — his
        # 4AM-council ruling (2026-08-29): "Lift — page at any hour"; the
        # gravest class pages in daylight too, the word "immediately"
        # honored literally, and this arm therefore runs ABOVE the window
        # gate (the on-call contact is the only precondition).
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT r.task_id, n.card_id, r.notice_id "
                    "FROM spine.restore_reach_tasks r "
                    "JOIN spine.notices n ON n.tenant_id = r.tenant_id "
                    "  AND n.notice_id = r.notice_id "
                    "LEFT JOIN spine.pages p ON p.tenant_id = r.tenant_id "
                    "  AND p.subject_kind = 'restore_reach_high_need' "
                    "  AND p.subject_id = r.task_id "
                    "WHERE r.tenant_id = %s AND r.high_need "
                    "  AND r.resolved_at IS NULL AND p.page_id IS NULL",
                    (tenant_id,))
                unreached = cur.fetchall()
        for task_id, card_id, notice_id in unreached:
            out["high_need_pages"] += _page(
                conn, tenant_id=tenant_id,
                subject_kind="restore_reach_high_need",
                subject_id=str(task_id), card_id=card_id,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes,
                extra={"class": "high_need_unreached",
                       "notice_id": str(notice_id)})


    _guarded('high need', _high_need_arm)

    # (2026-11-25, issue #528) …every RECORD REQUEST nobody has answered at
    # all past its clock (`record_requests.sweep` escalated it), one page per
    # request, card-less, grouped or not; never one a flood episode marks
    # WHILE that episode is open (the episode pages once, below): closed, the
    # request is paged on its own clock (round two, decision A). Its words
    # never ride a page, and neither does its id: the page's subject is a
    # commitment under the request's salt (`record_requests.page_subject`;
    # her short reference is the id's first 8 hex, and a page's subject rides
    # `page.sent` into every export). A request whose salt the scrub removed
    # is not paged. …and each OPEN flood episode, once per episode (the
    # request that opened it is the subject), until a seat closes it: never
    # once an hour, never once per marked request.
    #
    # ANY HOUR WHEN NO SHIELD SEAT EXISTS (round two, decision A): while no
    # active seat holds the shield officer's or the backup's role, nobody can
    # read her question, so the on-call is paged at once, at any hour, for
    # every request with no FINAL answer (not only one whose clock ran out,
    # and one with an interim answer too: round three, decision B), under the
    # same subject, whose words are true of it: nobody can finish it. Once
    # per request, never on every beat (one page per subject). The page
    # stands on the dispatch list, which every signed-in seat reads.
    no_seat = [False]

    def _record_arms(no_shield_seat: bool):
        open_flood = (
            "NOT EXISTS (SELECT 1 FROM spine.record_requests o "
            "WHERE o.tenant_id = r.tenant_id AND o.request_id = r.flood_of "
            "AND o.flood_closed_at IS NULL) ")
        # (round three of #948, decision B) with no shield seat, EVERY
        # request without a FINAL answer is paged, one with an interim
        # answer included: she was told to call and give her number, and
        # nobody at the campus can read her request now. Otherwise, a
        # request with no answer of any kind whose clock ran out.
        due_now = ("r.final_class IS NULL " if no_shield_seat
                   else "r.escalated_at IS NOT NULL AND r.final_class IS NULL "
                        "AND r.interim_class IS NULL ")
        # (#1522, founder R12 A: one counted page per round for unanswered
        # record requests, ignoring requests whose HMAC commitment is already
        # carried by a prior page.)
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT r.request_id, r.seal_salt "
                    "FROM spine.record_requests r WHERE r.tenant_id = %s AND "
                    + due_now + "AND " + open_flood + "AND r.seal_salt IS NOT NULL "
                    "ORDER BY r.escalated_at, r.created_at, r.request_id",
                    (tenant_id,))
                due = [(str(rid),
                        page_subject(bytes(salt), tenant_id, RECORD_KIND, rid))
                       for rid, salt in cur.fetchall()]
                if due:
                    subjects = [s for _r, s in due]
                    cur.execute(
                        "SELECT subject_id::text "
                        "FROM spine.record_request_page_items "
                        "WHERE tenant_id = %s AND subject_id = ANY(%s::uuid[]) "
                        "UNION "
                        "SELECT subject_id::text FROM spine.pages "
                        "WHERE tenant_id = %s AND subject_kind = %s "
                        "AND subject_id = ANY(%s::uuid[])",
                        (tenant_id, subjects, tenant_id, RECORD_KIND, subjects))
                    paged = {s for (s,) in cur.fetchall()}
                    due = [(r, s) for r, s in due if s not in paged]
        if due:
            out["pages_sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind=RECORD_KIND,
                subject_id=due[0][1], card_id=None,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"kind": RECORD_KIND},
                request_id=due[0][0], record_requests=due,
                interim_too=no_shield_seat)

        # Open flood episodes still page once per episode under FLOOD_KIND.
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT r.request_id, r.seal_salt "
                    "FROM spine.record_requests r WHERE r.tenant_id = %s "
                    "AND r.flood_opens AND r.flood_closed_at IS NULL "
                    "AND r.seal_salt IS NOT NULL "
                    "ORDER BY r.escalated_at, r.created_at, r.request_id",
                    (tenant_id,))
                floods = [(str(rid),
                           page_subject(bytes(salt), tenant_id, FLOOD_KIND, rid))
                          for rid, salt in cur.fetchall()]
                if floods:
                    cur.execute(
                        "SELECT subject_id::text FROM spine.pages "
                        "WHERE tenant_id = %s AND subject_kind = %s "
                        "AND subject_id = ANY(%s::uuid[])",
                        (tenant_id, FLOOD_KIND, [s for _r, s in floods]))
                    paged = {s for (s,) in cur.fetchall()}
                else:
                    paged = set()
        for request_id, subject in floods:
            if subject in paged:
                continue
            out["pages_sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind=FLOOD_KIND,
                subject_id=subject, card_id=None,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"kind": FLOOD_KIND},
                request_id=request_id, interim_too=no_shield_seat)

    def _no_seat_arm():
        with _read_snapshot(conn):
            no_seat[0] = not anyone_can_read(conn, tenant_id)
        if no_seat[0]:
            _record_arms(no_shield_seat=True)
    _guarded('record requests, no shield seat', _no_seat_arm)

    # The observer's deadline applies at any hour. Serialize with its
    # mark (FOR NO KEY UPDATE, so open requests holding a FK key-share lock on
    # spine.tenants do not block the page lane) so a concurrent look or clean
    # exit cannot stale an old snapshot. Once a page exists for the run and a
    # later look pushed the deadline past that first page (sent_at <
    # observer_look_again_by), a later silence pages under
    # uuid5(run_id, lapsed_deadline).
    def _observer_silent_arm():
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT observer_run_id, observer_looked_at, observer_look_again_by "
                    "FROM spine.tenants "
                    "WHERE tenant_id = %s AND synthetic AND observer_run_id IS NOT NULL "
                    "AND observer_look_again_by < now() FOR NO KEY UPDATE", (tenant_id,))
                silent = cur.fetchone()
                subject_id = None
                if silent is not None:
                    run_id, _looked_at, look_again_by = silent
                    subject_id = str(run_id)
                    cur.execute(
                        "SELECT sent_at FROM spine.pages "
                        "WHERE tenant_id = %s AND subject_kind = 'observer_silent' "
                        "  AND subject_id = %s",
                        (tenant_id, subject_id))
                    first = cur.fetchone()
                    if first is not None and look_again_by is not None and first[0] < look_again_by:
                        deadline = look_again_by.astimezone(timezone.utc).isoformat()
                        subject_id = str(uuid5(UUID(str(run_id)), deadline))
            if silent is not None:
                _run_id, _looked_at, look_again_by = silent
                n = _page(conn, tenant_id=tenant_id, subject_kind="observer_silent",
                          subject_id=subject_id, card_id=None, contact_ref=contact_ref,
                          channel=channel, ack_minutes=ack_minutes,
                          extra={"look_again_by": look_again_by.isoformat()})
                if n:
                    out["observer_silent_pages"] = n
    _guarded('observer silent', _observer_silent_arm)

    # ── the WINDOW gate: arms 1–2 run after hours only (arm 3, observer
    # silent, and harm-risk triggers above/here are ANY-HOUR) ──────────────
    moment = (normalized_now if normalized_now is not None
              else datetime.now(timezone.utc))

    def _harm_risk_arm():
        from packages.spine.harm_risk_paging import sweep_harm_risk_pages
        try:
            hr = sweep_harm_risk_pages(
                conn, tenant_id=tenant_id, now=moment,
                contact=(contact_ref, channel), ack_minutes=ack_minutes)
        except Exception as exc:  # noqa: BLE001 — never leak raw DB DETAIL/PII
            if _is_fatal_world_error(conn, exc):
                raise
            raise RuntimeError(type(exc).__name__) from None
        if hr["harm_risk_pages"]:
            out["harm_risk_pages"] = hr["harm_risk_pages"]
        if hr["harm_risk_resolved"]:
            out["harm_risk_resolved"] = hr["harm_risk_resolved"]
        if hr["harm_risk_unpaged"]:
            out["harm_risk_unpaged"] = hr["harm_risk_unpaged"]
        if hr["harm_risk_suppressed"]:
            out["harm_risk_suppressed"] = hr["harm_risk_suppressed"]
        if hr["harm_risk_roster_unconfigured"]:
            out["harm_risk_roster_unconfigured"] = True
        if hr["detector_errors"]:
            raise RuntimeError("; ".join(
                f"{k}: {v}" for k, v in sorted(hr["detector_errors"].items())))

    _guarded('harm risk', _harm_risk_arm)

    regime = window_at(moment)
    if type(regime) is not str or regime not in (
            "business_hours", "after_hours"):
        raise ValueError(
            "window_at must return 'business_hours' or 'after_hours', "
            f"got {type(regime).__name__}")
    if regime == "business_hours":
        out["reason"] = "window_open"
        return _finish()

    def _task_arm():
        # ── arm 1: open escalation tasks not yet paged ────────────────────
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT t.task_id, t.card_id, t.kind "
                    "FROM spine.escalation_tasks t "
                    "LEFT JOIN spine.pages p ON p.tenant_id = t.tenant_id "
                    "  AND p.subject_kind = 'escalation_task' "
                    "  AND p.subject_id = t.task_id "
                    "WHERE t.tenant_id = %s AND t.resolved_at IS NULL "
                    "  AND t.kind <> %s AND p.page_id IS NULL",
                    (tenant_id, UNPAGED_KIND))
                breaches = cur.fetchall()
        for task_id, card_id, kind in breaches:
            out["pages_sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind="escalation_task",
                subject_id=str(task_id), card_id=card_id,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"kind": kind})

    _guarded('escalation tasks', _task_arm)

    def _appeal_arm():
        # (2026-11-22, issue #634) …and every OPEN APPEAL ESCALATION not yet
        # paged: escalated by the appeal's own clock and not yet answered
        # (`escalation.sweep_appeal_clocks`; open is never stored, it is
        # escalated AND unanswered). The subject is the appeal itself, so the
        # schema's one page per subject holds per appeal; counted with the
        # tasks' pages, and delivered, backed up and made manual by the lane as
        # it stands. No word of the page changes. (Round two: this read only
        # proposes; `_page` writes her page only while she is still unanswered,
        # read again under her appeal's row lock in the page's own transaction.)
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT k.appeal_id, a.card_id FROM spine.appeal_clocks k "
                    "JOIN spine.appeals a ON a.tenant_id = k.tenant_id "
                    "  AND a.appeal_id = k.appeal_id "
                    "LEFT JOIN spine.pages p ON p.tenant_id = k.tenant_id "
                    "  AND p.subject_kind = %s AND p.subject_id = k.appeal_id "
                    "WHERE k.tenant_id = %s AND k.escalated_at IS NOT NULL "
                    "  AND " + appeal_unanswered_sql("a") + " AND p.page_id IS NULL "
                    "ORDER BY k.escalated_at, k.appeal_id",
                    (APPEAL_KIND, tenant_id))
                unanswered = cur.fetchall()
        for appeal_id, card_id in unanswered:
            out["pages_sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind=APPEAL_KIND,
                subject_id=str(appeal_id), card_id=card_id,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"kind": APPEAL_KIND})

    _guarded('appeals', _appeal_arm)

    def _record_arm():
        if not no_seat[0]:   # with no shield seat it ran above, at any hour
            _record_arms(no_shield_seat=False)
    _guarded('record requests', _record_arm)

    def _quarantine_arm():
        # ── arm 2: fold-quarantined rows not yet paged (the F5 owed seam;
        # `paged_at` is 0002's reserved column and doubles as this arm's
        # idempotence in the row itself, alongside the ledger's unique) ────
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT quarantine_id, reason FROM spine.staging_quarantine "
                    "WHERE tenant_id = %s AND paged_at IS NULL "
                    "  AND reconciled_at IS NULL",
                    (tenant_id,))
                stranded = cur.fetchall()
        for quarantine_id, reason in stranded:
            n = _page(
                conn, tenant_id=tenant_id, subject_kind="fold_quarantine",
                subject_id=str(quarantine_id), card_id=None,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"quarantine_reason": reason},
                mark_quarantine=True)
            out["quarantine_pages"] += n


    _guarded('quarantine', _quarantine_arm)

    return _finish()


def _appeal_page_recipient(cur, *, tenant_id: str, appeal_id: str,
                           fallback: str,
                           card_id: str | None = None) -> str | None:
    """THE SEAT TO PAGE FOR AN UNANSWERED APPEAL (issue #730; #696).

    Runs inside `_page`'s transaction AFTER Statement 1 acquired
    `FOR SHARE OF a` on the appeal row, so its fresh `READ COMMITTED`
    snapshot sees any `answer_appeal` transaction that just committed
    (avoiding PG18 EvalPlanQual evaluating `EXISTS (event_staging)` against
    the pre-wait snapshot). Returns `None` when the appeal already carries a
    matching sealed human `appeal.answered` act (telling `_page` to write no
    page).

    When the appeal is still unanswered, selects the first active,
    non-shield, non-contested seat of this campus in priority order: the
    campus's on-call contact (0120), the appeal's current holder
    (`ap.routed_to`), the current on-call roster's backup (0134), the
    registry's campus-wide seats (`roles.CAMPUS_WIDE_SEATS`), then any other
    active seat in `spine.operators` (by handle). When every active
    non-shield seat on the campus is contested, prefers an active non-shield
    seat in that same order ahead of `fallback` (never paging a shield seat
    while any active non-shield operator exists), falling back to `fallback`
    (via the `step = 5` sentinel row `(None,)`) only when the campus has no
    active non-shield operator at all.

    Reads `spine.appeals` (`card_id`, `routed_to`, `created_at`) strictly
    inside SQL so non-Python-representable timestamps (BC dates,
    `-infinity`) never cross into Python `datetime` deserialization.
    """
    from packages.spine.appeal import (
        _NON_CONTESTED_ACTS, _contested_sql, _opened_seq_sql)
    from packages.spine.roles import CAMPUS_WIDE_SEATS, SHIELD_SEATS

    params = {
        "t": tenant_id,
        "appeal": str(appeal_id),
        "non_contested": _NON_CONTESTED_ACTS,
    }
    card_id_expr = None
    if card_id is not None:
        params["page_card_id"] = str(card_id)
        card_id_expr = "%(page_card_id)s::pg_catalog.uuid"
    cur.execute(
        "WITH ap AS ("
        "  SELECT a.appeal_id, a.card_id, "
        "    a.concerns ? 'report_id' AS anchored, a.routed_to, a.created_at "
        "  FROM spine.appeals a "
        "  WHERE a.tenant_id = %(t)s AND a.appeal_id = %(appeal)s "
        "  AND " + appeal_unanswered_sql("a") + " "
        "), contested AS ("
        "  SELECT k.handle FROM ap, LATERAL ("
        + _contested_sql("CASE WHEN ap.anchored THEN ap.card_id END",
                         "ap.created_at",
                         _opened_seq_sql("ap.appeal_id::text"))
        + ") k"
        "), candidate AS ("
        "  SELECT 0 AS step, 0 AS rank, c.contact_ref AS ref "
        "  FROM spine.oncall_contacts c WHERE c.tenant_id = %(t)s "
        "  UNION ALL SELECT 1, 0, ap.routed_to FROM ap "
        "  WHERE ap.routed_to IS NOT NULL "
        "  UNION ALL SELECT 2, 0, b.seat_ref FROM spine.oncall_roster b "
        "  WHERE b.tenant_id = %(t)s AND b.slot = 'backup' "
        "  AND b.revision = (SELECT max(m.revision) FROM spine.oncall_roster m "
        "    WHERE m.tenant_id = %(t)s) "
        "  UNION ALL SELECT 3, w.rank, w.handle FROM ("
        + CAMPUS_WIDE_SEATS + ") w "
        "  UNION ALL SELECT 4, 0, op.handle FROM spine.operators op "
        "  WHERE op.tenant_id = %(t)s AND op.active "
        "  UNION ALL SELECT 5, 0, NULL::text FROM ap"
        ") SELECT o.handle FROM candidate "
        "JOIN ap ON true "
        "LEFT JOIN spine.operators o "
        "  ON o.tenant_id = %(t)s AND o.handle = candidate.ref AND o.active "
        "  AND o.handle NOT IN (" + SHIELD_SEATS + ") "
        "WHERE candidate.step = 5 OR o.handle IS NOT NULL "
        "ORDER BY (candidate.step = 5), "
        "  (EXISTS (SELECT 1 FROM contested k WHERE k.handle = o.handle) "
        "   OR (o.handle IS NOT NULL AND EXISTS (SELECT 1 FROM ap WHERE "
        + _appeal_implicated_sql("o.handle", "ap.appeal_id",
                                 card_id_expr=card_id_expr) + "))), "
        "  candidate.step, candidate.rank, o.handle LIMIT 1",
        params)
    row = cur.fetchone()
    if row is None:
        return None
    return row[0] if row[0] is not None else fallback


def page_stopped_beat(conn, *, tenant_id: str, episode_id: str,
                      reason: str, opened_at: str) -> dict:
    """Raise one card-free page for this fictional stop through the normal lane."""
    with _read_snapshot(conn):
        tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            episode_id = require_canonical_uuid(episode_id, field="episode_id")
            reason = require_visible_single_line(reason, field="reason")
            opened_at = require_visible_single_line(opened_at, field="opened_at")
            cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
                        (tenant_id,))
            tenant = cur.fetchone()
            if tenant is None or tenant[0] is not True:
                return {"enclosure": "not_fictional"}
            ack_minutes = _ack_minutes(cur)
            cur.execute(
                "SELECT contact_ref, channel FROM spine.oncall_contacts "
                "WHERE tenant_id = %s", (tenant_id,))
            contact = cur.fetchone()
    if contact is None:
        return {"unconfigured": "oncall_contact"}
    contact_ref, channel = contact
    return {"stopped_beat_pages": _page(
        conn, tenant_id=tenant_id, subject_kind="stopped_beat", subject_id=episode_id,
        card_id=None, contact_ref=contact_ref, channel=channel, ack_minutes=ack_minutes,
        extra={"reason": reason, "episode_opened_at": opened_at},
        actor_ref="beat_watch.observer")}


def _non_appeal_page_recipient(cur, *, tenant_id: str, card_id: str,
                               fallback: str) -> str | None:
    """Select the initial `contact_ref` for a non-appeal card-linked page
    under W6-3.

    Step 1 checks whether `fallback` is NOT W6-3 implicated on elevated
    `card_id` AND (when `card_id` is elevated) is NOT a Ruling-140 shield seat
    (`roles.SHIELD_SEATS`). When clear (including all non-elevated cards and
    legacy `oncall_contacts` handles not in `spine.operators`), returns
    `fallback` unchanged.

    Step 2 runs only when `fallback` IS W6-3 implicated or a Ruling-140 shield
    seat on elevated `card_id`: returns the first seat satisfying
    `_non_appeal_seat_eligible_sql` in priority order:
      0. latest `oncall_roster` `primary`
      1. latest `oncall_roster` `backup`
      2. `roles.CAMPUS_WIDE_SEATS` (by `rank`)
      3. any active non-shield operator in `spine.operators` (by `handle`)
    Returns `None` when no eligible seat exists so `_page` writes
    `MANUAL_REQUIRED_CONTACT` and transitions directly to `manual_required`."""
    from packages.spine.roles import CAMPUS_WIDE_SEATS, SHIELD_SEATS

    params = {
        "t": tenant_id,
        "card_id": str(card_id),
        "fallback": fallback,
    }
    cur.execute(
        "SELECT NOT ("
        + _cards_implicate_seat_sql(
            "%(fallback)s::pg_catalog.text",
            "SELECT %(card_id)s::pg_catalog.uuid AS cid",
        )
        + ") AND NOT ("
        "  EXISTS (SELECT 1 FROM spine.reports e_sh "
        "    WHERE e_sh.tenant_id = %(t)s "
        "      AND e_sh.card_id = %(card_id)s::pg_catalog.uuid "
        "      AND e_sh.shield_level = 'elevated') "
        "  AND %(fallback)s::pg_catalog.text IN (" + SHIELD_SEATS + ")"
        ")",
        params,
    )
    row = cur.fetchone()
    if row is not None and row[0] is True:
        return fallback
    cur.execute(
        "WITH candidate AS ("
        "  SELECT 0 AS step, 0 AS rank, rp.seat_ref AS ref "
        "  FROM spine.oncall_roster rp "
        "  WHERE rp.tenant_id = %(t)s AND rp.slot = 'primary' "
        "    AND rp.revision = (SELECT max(m.revision) "
        "      FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
        "  UNION ALL SELECT 1, 0, rb.seat_ref "
        "  FROM spine.oncall_roster rb "
        "  WHERE rb.tenant_id = %(t)s AND rb.slot = 'backup' "
        "    AND rb.revision = (SELECT max(m.revision) "
        "      FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
        "  UNION ALL SELECT 2, w.rank, w.handle FROM ("
        + CAMPUS_WIDE_SEATS + ") w "
        "  UNION ALL SELECT 3, 0, op.handle FROM spine.operators op "
        "  WHERE op.tenant_id = %(t)s AND op.active"
        ") SELECT op_c.handle FROM candidate "
        "JOIN spine.operators op_c "
        "  ON op_c.tenant_id = %(t)s AND op_c.handle = candidate.ref "
        "WHERE "
        + _non_appeal_seat_eligible_sql(
            "op_c.handle", "%(card_id)s::pg_catalog.uuid")
        + " ORDER BY candidate.step, candidate.rank, op_c.handle LIMIT 1",
        params,
    )
    row = cur.fetchone()
    return row[0] if row is not None else None


#: Has a person closed what this page is about since the arm read its list?
#: `_page` asks as its last read, and without a lock, so a row somebody holds
#: delays no page: only a closing that has committed stops one.
_CLOSED = {
    "restore_reach_high_need": (
        "SELECT 1 FROM spine.restore_reach_tasks WHERE tenant_id = %s "
        "AND task_id = %s AND resolved_at IS NOT NULL"),
    "escalation_task": (
        "SELECT 1 FROM spine.escalation_tasks WHERE tenant_id = %s "
        "AND task_id = %s AND resolved_at IS NOT NULL"),
    "fold_quarantine": (
        "SELECT 1 FROM spine.staging_quarantine WHERE tenant_id = %s "
        "AND quarantine_id = %s AND reconciled_at IS NOT NULL"),
}


def _page(conn, *, tenant_id, subject_kind, subject_id, card_id,
          contact_ref, channel, ack_minutes, extra,
          mark_quarantine=False, request_id=None,
          record_requests=None, interim_too=False,
          actor_ref="paging.sweep") -> int:
    """One page: the row, the seal, and (for a quarantine subject) the
    reserved `paged_at` mark — one transaction, mirroring
    `escalation._open`'s three-writes shape. Returns 1 if a page was
    sent, 0 if this subject was already paged (the unique holds; telling
    the on-call again every beat would bury the page that mattered).

    (2026-11-22, issue #634, round two: a page for an unanswered appeal is
    written only while she is still unanswered, read again in this
    transaction under `FOR SHARE` on her appeal's row, which her answer's
    `FOR UPDATE` (`appeal.answer_appeal`) excludes: an answer that committed
    after the arm's read finds no page written, and one that comes later
    waits for this page. Returns 0, writing nothing, when she was answered
    since the read. THE ORDER: the appeal's row first, then the page and its
    seal, as her answer (the appeal's row, then its seal) and the sweep's
    re-check (the appeal's row, then the clock and its seal) take them;
    none of the three takes the appeal's row after another lock it holds.
    Issue #730: under that same lock, the recipient is chosen from active,
    non-shield, non-contested seats so an unanswered appeal is never paged
    only to a seat she contests when an eligible seat exists.
    Issue #1522 (R12 A): a round of unanswered record requests writes at most
    one counted page row (`item_count`) and records every surviving request in
    `spine.record_request_page_items` under a per-campus paging advisory lock
    and `FOR SHARE` on the candidate request rows, so concurrent beats never
    double-page a request and an answer committing before the lock wins.
    Other subjects are untouched.)"""
    item_count = None
    surviving_subjects: list[str] = []
    direct_manual = False
    with conn.transaction():
        with conn.cursor() as cur:
            if subject_kind == APPEAL_KIND:
                # Two statements inside this transaction (#696): Statement 1
                # acquires FOR SHARE OF a so any in-flight `answer_appeal`
                # (FOR UPDATE) commits first; Statement 2
                # (`_appeal_page_recipient`) runs in a fresh READ COMMITTED
                # snapshot and evaluates `appeal_unanswered_sql("a")` (so
                # PG18 EvalPlanQual never reads a pre-wait snapshot for
                # `event_staging`), returning `None` when already answered.
                cur.execute(
                    "SELECT 1 FROM spine.appeals a WHERE a.tenant_id = %s "
                    "AND a.appeal_id = %s FOR SHARE OF a",
                    (tenant_id, subject_id))
                if cur.fetchone() is None:
                    return 0
                contact_ref = _appeal_page_recipient(
                    cur, tenant_id=tenant_id, appeal_id=subject_id,
                    fallback=contact_ref, card_id=card_id)
                if contact_ref is None:
                    return 0   # answered since the arm's read: no page
            elif subject_kind == RECORD_KIND:
                candidates = (list(record_requests)
                              if record_requests is not None
                              else ([(request_id, subject_id)]
                                    if request_id is not None else []))
                if not candidates:
                    return 0
                cur.execute(
                    "SELECT pg_advisory_xact_lock("
                    "hashtextextended('paging:record_requests:' || %s, 0))",
                    (tenant_id,))
                cur.execute(
                    "SELECT r.request_id::text "
                    "FROM spine.record_requests r "
                    "WHERE r.tenant_id = %s "
                    "  AND r.request_id = ANY(%s::uuid[]) "
                    "  AND r.final_class IS NULL "
                    "  AND (%s OR (r.interim_class IS NULL "
                    "              AND r.escalated_at IS NOT NULL)) "
                    "  AND r.seal_salt IS NOT NULL "
                    "  AND NOT EXISTS (SELECT 1 FROM spine.record_requests o "
                    "    WHERE o.tenant_id = r.tenant_id "
                    "      AND o.request_id = r.flood_of "
                    "      AND o.flood_closed_at IS NULL) "
                    "ORDER BY r.request_id "
                    "FOR SHARE OF r",
                    (tenant_id, [rid for rid, _s in candidates], interim_too))
                live_ids = {rid for (rid,) in cur.fetchall()}
                surviving = [(rid, subj) for rid, subj in candidates
                             if rid in live_ids]
                if not surviving:
                    return 0
                candidate_subjects = [s for _r, s in surviving]
                cur.execute(
                    "SELECT subject_id::text "
                    "FROM spine.record_request_page_items "
                    "WHERE tenant_id = %s AND subject_id = ANY(%s::uuid[]) "
                    "UNION "
                    "SELECT subject_id::text FROM spine.pages "
                    "WHERE tenant_id = %s AND subject_kind = %s "
                    "AND subject_id = ANY(%s::uuid[])",
                    (tenant_id, candidate_subjects,
                     tenant_id, RECORD_KIND, candidate_subjects))
                already_paged = {s for (s,) in cur.fetchall()}
                surviving_subjects = list(dict.fromkeys(
                    subj for _rid, subj in surviving
                    if subj not in already_paged))
                if not surviving_subjects:
                    return 0
                subject_id = surviving_subjects[0]
                item_count = len(surviving_subjects)
            elif subject_kind == FLOOD_KIND:
                # (issue #528) the appeal's rule for a record-request flood:
                # a closed flood that committed after the arm's read writes
                # no page. The row is read by `request_id`: the subject is a
                # commitment, never the request's id.
                cur.execute(
                    "SELECT 1 FROM spine.record_requests WHERE tenant_id = %s "
                    "AND request_id = %s AND flood_closed_at IS NULL FOR SHARE",
                    (tenant_id, request_id))
                if cur.fetchone() is None:
                    return 0
            elif subject_kind != "emergency_handoff" and card_id is not None:
                # Enforce READ COMMITTED and canonical global acyclic lock
                # order before reading/inserting `spine.pages`:
                # operators -> operator_roles -> cards -> reports -> pages.
                # Never alters `contact_ref` on `emergency_handoff`
                # (migration 0127 `eh_page_guard`).
                _require_read_committed(cur, conn=conn, action="page")
                cur.execute(
                    "SELECT o.operator_id FROM spine.operators o "
                    "WHERE o.tenant_id = %s "
                    "ORDER BY o.operator_id ASC FOR SHARE",
                    (tenant_id,))
                cur.fetchall()
                cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
                cur.execute(
                    "SELECT 1 FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR SHARE",
                    (tenant_id, card_id))
                cur.execute(
                    "SELECT 1 FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY report_id FOR SHARE",
                    (tenant_id, card_id))
                chosen = _non_appeal_page_recipient(
                    cur, tenant_id=tenant_id, card_id=str(card_id),
                    fallback=contact_ref)
                if chosen is None:
                    contact_ref = MANUAL_REQUIRED_CONTACT
                    direct_manual = True
                else:
                    contact_ref = chosen
            if subject_kind in _CLOSED:
                cur.execute(_CLOSED[subject_kind], (tenant_id, subject_id))
                if cur.fetchone() is not None:
                    return 0
            cur.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, "
                "subject_id, card_id, contact_ref, channel, ack_deadline, "
                "item_count) "
                "VALUES (%s, %s, %s, %s, %s, %s, "
                "        now() + make_interval(mins => %s), %s) "
                "ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING "
                "RETURNING page_id, ack_deadline",
                (tenant_id, subject_kind, subject_id, card_id,
                 contact_ref, channel, ack_minutes, item_count))
            row = cur.fetchone()
            if row is None:
                return 0
            page_id, deadline = row
            if surviving_subjects:
                cur.execute(
                    "INSERT INTO spine.record_request_page_items "
                    "(tenant_id, page_id, subject_id) "
                    "SELECT %s, %s, u FROM unnest(%s::uuid[]) AS u",
                    (tenant_id, page_id, surviving_subjects))
            payload = {
                **extra,
                "page_id": str(page_id),
                "subject_kind": subject_kind,
                "subject_id": subject_id,
                "contact": contact_ref,
                "channel": channel,
                "ack_deadline": deadline.isoformat(),
                "_actor": {"type": "system_job", "ref": actor_ref}}
            if item_count is not None:
                payload["item_count"] = item_count
            if card_id is None:
                # card_scope's card-free arm (0120): system-scoped.
                payload["scope"] = "system"
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, "page.sent", json.dumps(payload)))
            if direct_manual:
                cur.execute(
                    "INSERT INTO spine.page_deliveries ("
                    "  tenant_id, page_id, sealed_cascade, phase, "
                    "  escalated_at, manual_required_at"
                    ") VALUES (%s, %s, 'none_configured', 'manual_required', "
                    "          now(), now()) "
                    "ON CONFLICT (tenant_id, page_id) DO NOTHING",
                    (tenant_id, page_id))
            if mark_quarantine:
                cur.execute(
                    "UPDATE spine.staging_quarantine SET paged_at = now() "
                    "WHERE tenant_id = %s AND quarantine_id = %s "
                    "  AND paged_at IS NULL",
                    (tenant_id, subject_id))
    return 1


def _page_implicates_seat_cur(cur, *, tenant_id: str, page_id: str,
                              seat: str) -> bool:
    """True iff `page_id`'s card (`PAGE_CARD`, for ANY `subject_kind`), its
    appeal's card (`ap.card_id`, when `p.subject_kind = APPEAL_KIND`), or its
    appeal's `#1063` born emergency card (`ap.concerns->'emergency'->>'card_id'`)
    is elevated and W6-3 blocks `seat` (issue #2230, #3727). Caller must have
    verified `assert_session_tenant(cur, tenant_id)`."""
    em = _emergency_card_uuid_sql("ap_imp")
    card_ids_sql = (
        "SELECT p.card_id AS cid WHERE p.card_id IS NOT NULL "
        "UNION "
        "SELECT " + PAGE_CARD + " AS cid WHERE p.card_id IS NULL "
        "UNION "
        "SELECT ap_imp.card_id AS cid FROM spine.appeals ap_imp "
        "WHERE ap_imp.tenant_id = %(t)s "
        "  AND p.subject_kind = %(appeal_kind)s "
        "  AND ap_imp.appeal_id = p.subject_id "
        "  AND ap_imp.card_id IS NOT NULL "
        "UNION "
        f"SELECT {em} AS cid FROM spine.appeals ap_imp "
        "WHERE ap_imp.tenant_id = %(t)s "
        "  AND p.subject_kind = %(appeal_kind)s "
        "  AND ap_imp.appeal_id = p.subject_id "
        f" AND {em} IS NOT NULL"
    )
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM spine.pages p "
        "  WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
        "    AND " + _cards_implicate_seat_sql("%(seat)s", card_ids_sql) + ")",
        {"t": tenant_id, "page_id": page_id, "seat": seat,
         "appeal_kind": APPEAL_KIND})
    return cur.fetchone()[0] is True


def page_implicates_seat(conn, *, tenant_id: str, page_id: str,
                         seat: str) -> bool:
    """Is `seat` W6-3 implicated on an elevated card for this page (any
    `subject_kind`, plus `ap.card_id` for `APPEAL_KIND`)? Used by
    `console_acknowledge_page` to return byte-identical flat 404
    (`_FLAT_MISS_PAGE`) rather than 403, closing the W6-3 existence oracle
    (issue #2230)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            page_id = require_canonical_uuid(page_id, field="page_id")
            if not is_canonical_operator_handle(seat):
                raise ValueError(
                    "page seat must be a canonical non-empty exact str "
                    "handle with no leading, trailing, whitespace, "
                    "invisible, or control characters")
            return _page_implicates_seat_cur(
                cur, tenant_id=tenant_id, page_id=page_id, seat=seat)


def _page_addressed_to_cur(cur, *, tenant_id: str, page_id: str,
                           seat: str) -> bool:
    """Cursor-level implementation of `page_addressed_to` (caller must have
    verified `assert_session_tenant(cur, tenant_id)`).

    Issue #3467: requires an active campus operator across all four legs.
    Issue #730 / #2230: for an unanswered-appeal page (`APPEAL_KIND`), ALL
    four legs — Leg 1 (`p.contact_ref`), Leg 2 (`page_delivery_attempts`),
    Leg 3 (`page_deliveries` backup slot), and Leg 4 (`page_manual_fallbacks`
    with `outcome = 'reached'` naming `seat` as `reached_ref` only; an
    unaddressed `actor_ref` who names someone else cannot hijack or silence
    the page per DD-006 `#547` & Ruling 339, while an eligible responder who
    handles the page personally records their own handle in `reached_ref`)
    — require the seat to satisfy `_appeal_seat_eligible_sql` (active campus
    operator, non-shield, non-contested on the appeal, and not W6-3 implicated
    on an elevated card). Non-appeal pages also refuse W6-3 implicated seats
    on elevated cards (`PAGE_CARD`), and Leg 4 additionally requires
    `_non_appeal_seat_eligible_sql` (active, non-shield, not W6-3 implicated).
    There is no `p.contact_ref` exemption, so a contested, shield, or
    implicated fallback seat written into `spine.pages.contact_ref` can never
    acknowledge and silence the page."""
    from packages.spine.appeal import _NON_CONTESTED_ACTS

    not_blocked_appeal_seat = (
        "((p.subject_kind <> %(appeal_kind)s AND NOT "
        + _cards_implicate_seat_sql("%(seat)s", PAGE_CARD)
        + ") OR ("
        + _appeal_seat_eligible_sql("%(seat)s", "p.subject_id",
                                    card_id_expr="p.card_id") + "))")

    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM spine.operators o "
        "  WHERE o.tenant_id = %(t)s AND o.handle = %(seat)s "
        "    AND o.active) "
        "AND ("
        "  EXISTS (SELECT 1 FROM spine.pages p "
        "    WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
        "      AND p.contact_ref = %(seat)s "
        "      AND " + not_blocked_appeal_seat + ") "
        "  OR EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
        "    JOIN spine.pages p ON p.tenant_id = a.tenant_id "
        "      AND p.page_id = a.page_id "
        "    JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
        "      AND r.revision = a.roster_revision AND r.slot = a.slot "
        "    WHERE a.tenant_id = %(t)s AND p.tenant_id = %(t)s "
        "      AND r.tenant_id = %(t)s "
        "      AND a.page_id = %(page_id)s AND r.seat_ref = %(seat)s "
        "      AND " + not_blocked_appeal_seat + ") "
        "  OR EXISTS (SELECT 1 FROM spine.page_deliveries d "
        "    JOIN spine.pages p ON p.tenant_id = d.tenant_id "
        "      AND p.page_id = d.page_id "
        "    JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
        "      AND r.revision = d.roster_revision "
        "      AND r.slot = d.backup_slot "
        "    WHERE d.tenant_id = %(t)s AND p.tenant_id = %(t)s "
        "      AND r.tenant_id = %(t)s "
        "      AND d.page_id = %(page_id)s AND r.seat_ref = %(seat)s "
        "      AND " + not_blocked_appeal_seat + ") "
        "  OR EXISTS (SELECT 1 FROM spine.page_manual_fallbacks mf "
        "    JOIN spine.pages p ON p.tenant_id = mf.tenant_id "
        "      AND p.page_id = mf.page_id "
        "    WHERE mf.tenant_id = %(t)s AND p.tenant_id = %(t)s "
        "      AND mf.page_id = %(page_id)s "
        "      AND mf.outcome = 'reached' "
        "      AND mf.reached_ref = %(seat)s "
        "      AND CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
        + _appeal_seat_eligible_sql("%(seat)s", "p.subject_id",
                                    card_id_expr="p.card_id")
        + ") ELSE ("
        + _non_appeal_seat_eligible_sql("%(seat)s", card_id_expr=PAGE_CARD)
        + ") END)"
        ")",
        {"t": tenant_id, "page_id": page_id, "seat": seat,
         "appeal_kind": APPEAL_KIND,
         "non_contested": _NON_CONTESTED_ACTS})
    return cur.fetchone()[0] is True


def page_addressed_to(conn, *, tenant_id: str, page_id: str,
                      seat: str) -> bool:
    """Was this page sent to `seat`? A read, for the console's
    acknowledgment route (#547); it writes nothing.

    A page addresses: the seat its row names (`contact_ref`); the seat of
    each delivery attempt of it, read from the roster revision and slot
    the attempt was bound to; the backup seat of the roster revision
    its escalation was bound to, with or without an attempt (no SMS seam
    configured still escalates); and (Leg 4) an eligible active non-shield
    seat named as `reached_ref` (only `reached_ref`, never an unaddressed
    `actor_ref` who named someone else — an eligible responder handling the
    page personally records their own handle in `reached_ref`) in a
    `spine.page_manual_fallbacks` record with `outcome = 'reached'` so
    manual-required pages (including `MANUAL_REQUIRED_CONTACT` and unroutable
    appeal pages) can be acknowledged once reached. A later roster revision
    addresses nothing already sent. The seat is compared exactly, letter case
    included. No code in this tree removes these rows or rewrites the columns
    compared here, so a seat addressed stays addressed.

    Issue #730 / #2230: for an unanswered-appeal page (`APPEAL_KIND`), ALL
    four legs (including `p.contact_ref` and Leg 4) require the seat to be an
    active, non-shield operator of this campus who is neither contested on
    that appeal nor W6-3 implicated on an elevated card, so a contested,
    shield, or implicated fallback seat can never acknowledge and silence
    the page."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            page_id = require_canonical_uuid(page_id, field="page_id")
            if not is_canonical_operator_handle(seat):
                raise ValueError(
                    "page seat must be a canonical non-empty exact str "
                    "handle with no leading, trailing, whitespace, "
                    "invisible, or control characters")
            return _page_addressed_to_cur(
                cur, tenant_id=tenant_id, page_id=page_id, seat=seat)


def acknowledge_page(conn, *, tenant_id: str, page_id: str,
                     actor_ref: str) -> None:
    """`page.acknowledged` — the on-call human answers, by name.

    Mirrors `escalation.resolve_stale_task`'s edge: an unnamed
    acknowledgment is the anonymous gravity the console refuses, and a
    page that is already answered (or never existed) refuses loudly
    rather than double-sealing.

    Issue #2230: for an unanswered-appeal page (`APPEAL_KIND`) and any
    card-linked page, the guard enforces `READ COMMITTED` isolation and runs
    atomically inside this transaction under the repository's canonical global
    lock order (`operators -> operator_roles -> cards -> reports -> appeals ->
    pages`) so neither a direct caller nor a TOCTOU race between
    `page_addressed_to` and `acknowledge_page` can let a contested, shield,
    inactive, W6-3-implicated, or unaddressed seat acknowledge and silence the
    page. A page `waiting_alarm` wrote without its card is asked the same of that
    card; while somebody holds the card it raises `CardHeld` and writes
    nothing."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            require_visible_single_line(
                actor_ref,
                empty_message=(
                    "acknowledging a page needs a named human — an unnamed "
                    "acknowledgment is the anonymous gravity the console refuses"),
                field="actor_ref",
            )
            page_id = require_canonical_uuid(page_id, field="page_id")
            _require_read_committed(cur, conn=conn, action="acknowledge_page")
            cur.execute(
                "SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id, "
                + _emergency_card_uuid_sql("ap") + " "
                "FROM spine.pages p "
                "LEFT JOIN spine.appeals ap "
                "  ON ap.tenant_id = p.tenant_id "
                "  AND p.subject_kind = %s "
                "  AND ap.appeal_id = p.subject_id "
                "WHERE p.tenant_id = %s AND p.page_id = %s",
                (APPEAL_KIND, tenant_id, page_id))
            meta = cur.fetchone()
            if meta is None:
                raise ValueError(
                    f"no UNACKED page {page_id!r} in this campus — it may "
                    "be already acknowledged, or not exist. Nothing was "
                    "written")
            (meta_kind, meta_subject_id, page_card_id,
             appeal_card_id, emergency_card_id) = meta
            card_ids = sorted({
                str(cid) for cid in (
                    (page_card_id, appeal_card_id, emergency_card_id)
                    if meta_kind == APPEAL_KIND
                    else (page_card_id,)
                )
                if cid is not None
            })
            unnamed = unnamed_card(
                cur, tenant_id=tenant_id, page_id=page_id, kind=meta_kind,
                card_id=page_card_id)
            if meta_kind == APPEAL_KIND:
                # Canonical global lock order: operators (ORDER BY operator_id
                # ASC FOR SHARE) -> operator_roles (SHARE) -> cards (sorted
                # FOR SHARE) -> reports (sorted FOR SHARE) -> appeals (FOR SHARE)
                # -> pages (UPDATE).
                cur.execute(
                    "SELECT o.operator_id FROM spine.operators o "
                    "WHERE o.tenant_id = %s "
                    "ORDER BY o.operator_id ASC FOR SHARE",
                    (tenant_id,))
                cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
                if card_ids:
                    cur.execute(
                        "SELECT 1 FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                        "ORDER BY card_id FOR SHARE",
                        (tenant_id, card_ids))
                    cur.execute(
                        "SELECT 1 FROM spine.reports "
                        "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                        "ORDER BY card_id, report_id FOR SHARE",
                        (tenant_id, card_ids))
                cur.execute(
                    "SELECT 1 FROM spine.appeals "
                    "WHERE tenant_id = %s AND appeal_id = %s FOR SHARE",
                    (tenant_id, meta_subject_id))
                if _page_implicates_seat_cur(
                        cur, tenant_id=tenant_id, page_id=page_id,
                        seat=actor_ref):
                    raise AppealPageSeatImplicatedError(
                        "this seat is not eligible to acknowledge this "
                        "unanswered-appeal page; nothing was written")
                if not _page_addressed_to_cur(
                        cur, tenant_id=tenant_id, page_id=page_id,
                        seat=actor_ref):
                    raise AppealPageSeatIneligibleError(
                        "this seat is not eligible to acknowledge this "
                        "unanswered-appeal page; nothing was written")
            elif card_ids or unnamed is not None:
                # Non-appeal page with a card: enforce W6-3 guard under
                # canonical global lock order operators -> operator_roles ->
                # cards (sorted) -> reports (sorted) -> pages.
                cur.execute(
                    "SELECT o.operator_id FROM spine.operators o "
                    "WHERE o.tenant_id = %s "
                    "ORDER BY o.operator_id ASC FOR SHARE",
                    (tenant_id,))
                cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
                if unnamed is not None:  # and `card_ids` is empty
                    hold_card(cur, tenant_id=tenant_id, card_id=unnamed)
                cur.execute(
                    "SELECT 1 FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                    "ORDER BY card_id FOR SHARE",
                    (tenant_id, card_ids))
                cur.execute(
                    "SELECT 1 FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                    "ORDER BY card_id, report_id FOR SHARE",
                    (tenant_id, card_ids))
                if _page_implicates_seat_cur(
                        cur, tenant_id=tenant_id, page_id=page_id,
                        seat=actor_ref):
                    raise AppealPageSeatImplicatedError(
                        "this seat is not eligible to acknowledge this "
                        "page; nothing was written")
            cur.execute(
                "UPDATE spine.pages SET acked_at = now(), acked_by = %s "
                "WHERE tenant_id = %s AND page_id = %s "
                "  AND acked_at IS NULL "
                "RETURNING page_id, subject_kind, subject_id, card_id",
                (actor_ref, tenant_id, page_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
                    f"no UNACKED page {page_id!r} in this campus — it may "
                    "be already acknowledged, or not exist. Nothing was "
                    "written")
            canonical_page_id, subject_kind, subject_id, card_id = row
            payload = {
                "page_id": str(canonical_page_id),
                "subject_kind": subject_kind,
                "subject_id": str(subject_id),
                "_actor": {"type": "human", "ref": actor_ref}}
            if card_id is None:
                # card_scope's card-free arm (0120): system-scoped.
                payload["scope"] = "system"
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, "page.acknowledged",
                 json.dumps(payload)))
