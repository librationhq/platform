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
    that set is his call, disclosed on the lane's sheet (⚑).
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
    import psycopg as _psycopg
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
    _psycopg = None
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None
    _TX_STATUS_NAMES = ()


def _tx_status_label(status: object) -> str:
    for singleton, label in _TX_STATUS_NAMES:
        if status is singleton:
            return label
    return "invalid"

from packages.spine.escalation import APPEAL_KIND, appeal_unanswered_sql
from packages.spine.record_requests import (
    FLOOD_KIND, UNANSWERED_KIND as RECORD_KIND, anyone_can_read,
    live_counted_page_counts, page_subject)
from packages.spine.reasons import (
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.roles import is_canonical_operator_handle
from packages.spine.tenancy import assert_session_tenant

_MAX_PG_TZ_OFFSET = timedelta(hours=15, minutes=59)


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `exc` signals a closed/broken DB connection or fatal
    environment outage (`InterfaceError`, `OSError`, `MemoryError`) (#3471)."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        return True
    if _psycopg is not None and isinstance(exc, _psycopg.InterfaceError):
        return True
    return isinstance(exc, (OSError, MemoryError))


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


def _appeal_seat_eligible_sql(seat_expr: str, appeal_id_expr: str) -> str:
    """SQL boolean predicate over `%(t)s` and `%(non_contested)s`: True iff
    `seat_expr` is an active, non-shield operator of this campus who is not
    contested on appeal `appeal_id_expr` (issue #730). Keeps
    `spine.appeals.created_at` strictly inside SQL."""
    from packages.spine.appeal import _contested_sql, _opened_seq_sql

    return (
        _operational_seat_eligible_sql(seat_expr)
        + " AND NOT EXISTS (SELECT 1 FROM spine.appeals ap "
        f"WHERE ap.tenant_id = %(t)s AND ap.appeal_id = {appeal_id_expr} "
        "AND ap.concerns ? 'report_id' "
        "AND EXISTS (SELECT 1 FROM ("
        + _contested_sql("ap.card_id", "ap.created_at",
                         _opened_seq_sql("ap.appeal_id::text"))
        + f") k WHERE k.handle = {seat_expr}))"
    )


def _cascade(cur, tenant_id: str, *, subject_kind: str | None = None,
             subject_id=None, page_id=None) -> str:
    """What the stale seal may truthfully say: `backup` when the campus's
    newest on-call roster revision names an eligible backup seat, else
    `none_configured`. Every subject requires the backup seat to resolve to
    an active non-shield operator (issue #3159) and not already have been
    targeted via a backup delivery attempt. For `APPEAL_KIND`, the backup
    seat must also be non-contested on that appeal (issue #730, evaluated
    strictly inside SQL) and not already named in `pages.contact_ref`. A
    pure read on the sweep's own cursor."""
    if subject_kind == APPEAL_KIND and subject_id is not None:
        from packages.spine.appeal import _NON_CONTESTED_ACTS

        already_backup_sql = ""
        params: dict = {"t": tenant_id, "appeal": str(subject_id),
                        "non_contested": _NON_CONTESTED_ACTS}
        if page_id is not None:
            params["page_id"] = page_id
            already_backup_sql = (
                "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
                "    WHERE a.tenant_id = %(t)s AND a.page_id = %(page_id)s "
                "      AND a.slot = 'backup') "
                "  AND NOT EXISTS (SELECT 1 FROM spine.pages p "
                "    WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
                "      AND p.contact_ref = r.seat_ref)"
            )
        cur.execute(
            "SELECT 1 FROM spine.oncall_roster r WHERE r.tenant_id = %(t)s "
            "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
            "  AND " + _appeal_seat_eligible_sql("r.seat_ref",
                                                 "%(appeal)s::uuid")
            + already_backup_sql,
            params)
        return "backup" if cur.fetchone() is not None else "none_configured"
    already_backup_sql = ""
    params = {"t": tenant_id}
    if page_id is not None:
        params["page_id"] = page_id
        already_backup_sql = (
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = %(page_id)s "
            "      AND a.slot = 'backup')"
        )
    cur.execute(
        "SELECT 1 FROM spine.oncall_roster r WHERE r.tenant_id = %(t)s "
        "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
        "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
        "  AND " + _operational_seat_eligible_sql("r.seat_ref")
        + already_backup_sql,
        params)
    return "backup" if cur.fetchone() is not None else "none_configured"


class PageLanePartial(Exception):
    """Some arms of the lane paged, and at least one was refused: `report` is
    what moved, the sentence names each arm's error (round two of #528)."""

    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence)
        self.report = report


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
        with _read_snapshot(conn):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT page_id, subject_kind, subject_id, card_id, "
                    "       ack_deadline "
                    "FROM spine.pages WHERE tenant_id = %s "
                    "  AND acked_at IS NULL AND stale_sealed_at IS NULL "
                    "  AND ack_deadline < now()",
                    (tenant_id,))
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
                        "  AND stale_sealed_at IS NULL "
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
                                            page_id=page_id),
                        "_actor": {"type": "system_job",
                                   "ref": "paging.sweep"}}
                    if card_id is None:
                        # card_scope's card-free arm (0120): a quarantine
                        # page is the record's own machinery — system-scoped.
                        payload["scope"] = "system"
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, %s, %s, %s)",
                        (tenant_id, card_id, "page.stale_escalated",
                         json.dumps(payload)))
            out["stale_pages"] += 1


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

    # ── the WINDOW gate: arms 1–2 run after hours only (arm 3 above is
    # ANY-HOUR by his ruling) ─────────────────────────────────────────
    moment = (normalized_now if normalized_now is not None
              else datetime.now(timezone.utc))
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
                    "  AND p.page_id IS NULL",
                    (tenant_id,))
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
                           fallback: str) -> str | None:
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
        "  EXISTS (SELECT 1 FROM contested k WHERE k.handle = o.handle), "
        "  candidate.step, candidate.rank, o.handle LIMIT 1",
        {"t": tenant_id,
         "appeal": str(appeal_id),
         "non_contested": _NON_CONTESTED_ACTS})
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
                    fallback=contact_ref)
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
            if mark_quarantine:
                cur.execute(
                    "UPDATE spine.staging_quarantine SET paged_at = now() "
                    "WHERE tenant_id = %s AND quarantine_id = %s "
                    "  AND paged_at IS NULL",
                    (tenant_id, subject_id))
    return 1


def page_addressed_to(conn, *, tenant_id: str, page_id: str,
                      seat: str) -> bool:
    """Was this page sent to `seat`? A read, for the console's
    acknowledgment route (#547); it writes nothing.

    A page addresses: the seat its row names (`contact_ref`); the seat of
    each delivery attempt of it, read from the roster revision and slot
    the attempt was bound to; and the backup seat of the roster revision
    its escalation was bound to, with or without an attempt (no SMS seam
    configured still escalates). A later roster revision addresses
    nothing already sent. The seat is compared exactly, letter case
    included. No code in this tree removes these rows or rewrites the
    columns compared here, so a seat addressed stays addressed.

    Issue #730: for an unanswered-appeal page whose `contact_ref` skipped
    `seat` (`p.contact_ref <> seat`), delivery-attempt and escalation legs
    do not admit a seat that is contested on that appeal (or a shield
    seat), so a contested primary on a primary-only roster cannot
    acknowledge and silence the page."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    from packages.spine.appeal import (
        _NON_CONTESTED_ACTS, _contested_sql, _opened_seq_sql)
    from packages.spine.roles import SHIELD_SEATS

    not_blocked_appeal_seat = (
        "NOT (p.subject_kind = %(appeal_kind)s AND p.contact_ref <> %(seat)s "
        "AND (%(seat)s IN (" + SHIELD_SEATS + ") "
        "OR EXISTS (SELECT 1 FROM spine.appeals ap "
        "  WHERE ap.tenant_id = %(t)s AND ap.appeal_id = p.subject_id "
        "    AND ap.concerns ? 'report_id' "
        "    AND EXISTS (SELECT 1 FROM ("
        + _contested_sql("ap.card_id", "ap.created_at",
                         _opened_seq_sql("ap.appeal_id::text"))
        + ") k WHERE k.handle = %(seat)s))))")

    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            page_id = require_canonical_uuid(page_id, field="page_id")
            if not is_canonical_operator_handle(seat):
                raise ValueError(
                    "page seat must be a canonical non-empty exact str "
                    "handle with no leading, trailing, whitespace, "
                    "invisible, or control characters")
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM spine.operators o "
                "  WHERE o.tenant_id = %(t)s AND o.handle = %(seat)s "
                "    AND o.active) "
                "AND ("
                "  EXISTS (SELECT 1 FROM spine.pages p "
                "    WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
                "      AND p.contact_ref = %(seat)s) "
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
                "      AND " + not_blocked_appeal_seat + ")"
                ")",
                {"t": tenant_id, "page_id": page_id, "seat": seat,
                 "appeal_kind": APPEAL_KIND,
                 "non_contested": _NON_CONTESTED_ACTS})
            return cur.fetchone()[0] is True


def acknowledge_page(conn, *, tenant_id: str, page_id: str,
                     actor_ref: str) -> None:
    """`page.acknowledged` — the on-call human answers, by name.

    Mirrors `escalation.resolve_stale_task`'s edge: an unnamed
    acknowledgment is the anonymous gravity the console refuses, and a
    page that is already answered (or never existed) refuses loudly
    rather than double-sealing."""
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
