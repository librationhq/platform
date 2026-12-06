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
*(Corrected 2026-11-25, issue #528: arm 1 also pages, after hours, every
record request nobody answered past its clock (`record_requests`, subject
`record_request_unanswered`, card-less) and each open flood episode of them
once (`record_request_flood`), each subject a commitment under the request's
salt, never its id; the lane, its words and its idempotence are
unchanged.)*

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
from datetime import datetime, timezone

from packages.spine.escalation import APPEAL_KIND
from packages.spine.record_requests import (
    FLOOD_KIND, UNANSWERED_KIND as RECORD_KIND, anyone_can_read, page_subject)
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant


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


#: Non-seat sentinel stored in `spine.pages.contact_ref` when every
#: configured on-call seat is implicated on a card (W6-3). Contains a space
#: so it can never match a valid `spine.operators.handle` (`^[!-~]{1,64}$`),
#: names no implicated seat, and reveals nothing about implication. Paired
#: in the same transaction with a `spine.page_deliveries` row in
#: `phase = 'manual_required'` so non-implicated operators immediately see
#: the obligation on `/api/console/pages/manual-required` and `/dispatch`
#: while `page_delivery` dials no implicated phone.
MANUAL_REQUIRED_CONTACT = "manual required"


def _normalize_seat_ref(ref: object) -> str:
    """Case-insensitive, whitespace-trimmed seat identifier for W6-3
    implicated-seat matching.

    Non-string values (including `None` and `bytes`) normalize to `""`.
    `.strip()` is evaluated in a standalone assignment before any boolean
    check so AST emptiness-gate guards stay satisfied."""
    if not isinstance(ref, str):
        return ""
    cleaned = ref.strip().casefold()
    return cleaned


def seat_is_implicated(seat: object, implicated_refs) -> bool:
    """True when `seat` matches any handle in `implicated_refs` (case-
    insensitive, whitespace-trimmed). Handles a scalar `str` safely as a
    single-element set, ignores `bytes` and non-`str` elements without
    raising, and returns False when `seat` is blank or `implicated_refs`
    is absent/empty."""
    if not isinstance(seat, str) or not implicated_refs:
        return False
    if isinstance(implicated_refs, (bytes, bytearray)):
        return False
    target = _normalize_seat_ref(seat)
    if not target:
        return False
    if isinstance(implicated_refs, str):
        candidates = (implicated_refs,)
    else:
        candidates = implicated_refs
    for ref in candidates:
        if not isinstance(ref, str):
            continue
        candidate = _normalize_seat_ref(ref)
        if candidate and candidate == target:
            return True
    return False


def card_implicated_refs(cur, *, tenant_id: str, card_id,
                         lock_share: bool = False) -> tuple[str, ...] | None:
    """Read `spine.cards.implicated_refs` for `(tenant_id, card_id)`.
    When `lock_share=True`, takes `FOR SHARE` on the card row (always call
    BEFORE locking `spine.appeals` or `spine.pages` to keep the global lock
    order `cards -> appeals -> pages`)."""
    if card_id is None:
        return None
    suffix = " FOR SHARE" if lock_share else ""
    cur.execute(
        "SELECT implicated_refs FROM spine.cards "
        "WHERE tenant_id = %s AND card_id = %s" + suffix,
        (tenant_id, card_id))
    row = cur.fetchone()
    if row is None or not row[0]:
        return None
    refs = row[0]
    if isinstance(refs, (bytes, bytearray)):
        return None
    if isinstance(refs, str):
        return (refs,)
    try:
        return tuple(refs)
    except TypeError:
        return None


def _select_non_implicated_contact(
        contact_ref: str,
        roster_seats: list[tuple[str, str]],
        implicated_refs) -> str | None:
    """Choose the first non-implicated on-call seat in priority order:
    `contact_ref`, then current roster `primary`, then current roster `backup`.
    Returns None when every configured seat is implicated on this card."""
    if not implicated_refs:
        return contact_ref
    if not seat_is_implicated(contact_ref, implicated_refs):
        return contact_ref
    for _slot, seat_ref in roster_seats:
        if not seat_is_implicated(seat_ref, implicated_refs):
            return seat_ref
    return None


class PageImplicatedRefused(ValueError):
    """The acting seat is named in the card's `implicated_refs` (W6-3)."""


def page_implicated_for_seat(conn, *, tenant_id: str, page_id: str,
                             seat: str) -> bool:
    """True when `page_id` rides on a card whose `implicated_refs` names
    `seat` (case-insensitive, whitespace-trimmed). Read-only; tenant-scoped."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT c.implicated_refs "
            "FROM spine.pages p "
            "JOIN spine.cards c ON c.tenant_id = p.tenant_id "
            "  AND c.card_id = p.card_id "
            "WHERE p.tenant_id = %s AND c.tenant_id = %s "
            "  AND p.page_id = %s",
            (tenant_id, tenant_id, page_id))
        row = cur.fetchone()
    if row is None or not row[0]:
        return False
    return seat_is_implicated(seat, row[0])


def _appeal_seat_eligible_sql(seat_expr: str, appeal_id_expr: str) -> str:
    """SQL boolean predicate over `%(t)s` and `%(non_contested)s`: True iff
    `seat_expr` is an active, non-shield operator of this campus who is not
    contested on appeal `appeal_id_expr` (issue #730). Keeps
    `spine.appeals.created_at` strictly inside SQL."""
    from packages.spine.appeal import _contested_sql, _opened_seq_sql
    from packages.spine.roles import SHIELD_SEATS

    return (
        "EXISTS (SELECT 1 FROM spine.operators o "
        f"WHERE o.tenant_id = %(t)s AND o.handle = {seat_expr} AND o.active) "
        f"AND {seat_expr} NOT IN (" + SHIELD_SEATS + ") "
        "AND NOT EXISTS (SELECT 1 FROM spine.appeals ap "
        f"WHERE ap.tenant_id = %(t)s AND ap.appeal_id = {appeal_id_expr} "
        "AND ap.concerns ? 'report_id' "
        "AND EXISTS (SELECT 1 FROM ("
        + _contested_sql("ap.card_id", "ap.created_at",
                         _opened_seq_sql("ap.appeal_id::text"))
        + f") k WHERE k.handle = {seat_expr}))"
    )


def _cascade(cur, tenant_id: str, *, card_id=None,
             subject_kind: str | None = None, subject_id=None,
             page_id=None) -> str:
    """What the stale seal may truthfully say: `backup` when the campus's
    newest on-call roster revision names an eligible backup seat that is NOT
    implicated on `card_id` (W6-3), else `none_configured`. For `APPEAL_KIND`,
    the backup seat must also be active, non-shield, and non-contested on that
    appeal (issue #730, evaluated strictly inside SQL). Whenever `page_id` is
    provided, a page that is already in `page_deliveries` (`backup` or
    `manual_required`), already had a `backup` delivery attempt, already names
    the current backup seat in `pages.contact_ref`, or names
    `MANUAL_REQUIRED_CONTACT` seals `none_configured` rather than claiming a
    further backup cascade. A pure read on the sweep's own cursor."""
    already_past_primary_sql = ""
    base_params: dict = {"t": tenant_id}
    if page_id is not None:
        base_params["page_id"] = page_id
        base_params["manual_contact"] = MANUAL_REQUIRED_CONTACT
        already_past_primary_sql = (
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
            "    WHERE d.tenant_id = %(t)s AND d.page_id = %(page_id)s "
            "      AND d.phase IN ('backup', 'manual_required')) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = %(page_id)s "
            "      AND a.slot = 'backup') "
            "  AND NOT EXISTS (SELECT 1 FROM spine.pages p "
            "    WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
            "      AND (p.contact_ref = r.seat_ref "
            "           OR p.contact_ref = %(manual_contact)s))"
        )
    if subject_kind == APPEAL_KIND and subject_id is not None:
        from packages.spine.appeal import _NON_CONTESTED_ACTS

        params: dict = {**base_params, "appeal": str(subject_id),
                        "non_contested": _NON_CONTESTED_ACTS}
        cur.execute(
            "SELECT r.seat_ref FROM spine.oncall_roster r "
            "WHERE r.tenant_id = %(t)s "
            "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
            "  AND " + _appeal_seat_eligible_sql("r.seat_ref",
                                                 "%(appeal)s::uuid")
            + already_past_primary_sql,
            params)
        row = cur.fetchone()
    else:
        cur.execute(
            "SELECT r.seat_ref FROM spine.oncall_roster r "
            "WHERE r.tenant_id = %(t)s "
            "  AND r.slot = 'backup' AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s)"
            + already_past_primary_sql,
            base_params)
        row = cur.fetchone()
    if row is None:
        return "none_configured"
    if card_id is not None:
        implicated = card_implicated_refs(
            cur, tenant_id=tenant_id, card_id=card_id)
        if seat_is_implicated(row[0], implicated):
            return "none_configured"
    return "backup"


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
    arm did not run.

    `window_at` is the campus-window seam (`window.assemble_window`) —
    the organ's own seam guard means this is never called without one.
    `now` picks WHICH REGIME it is (walkable by a witness, as
    `_route_ratified` walks it); the ages and deadlines below are the
    DATABASE's clock against its own stamps, one clock for the durable
    machinery (`escalation.sweep_stale`'s law).
    """
    out: dict = {"stale_pages": 0, "pages_sent": 0, "quarantine_pages": 0,
                 "high_need_pages": 0}
    with conn.cursor() as cur:
        # THE ONE GUARD, before any tenant-scoped read (the tenancy
        # tooth's lesson, verbatim from the escalation sweep): on the
        # bypassing role a mis-set tenant reads ANOTHER CAMPUS, and this
        # sweep would then page a stranger's on-call about it.
        assert_session_tenant(cur, tenant_id)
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
            failed.append(f"{name}: {type(exc).__name__}: {exc}")

    def _finish():
        if failed:
            raise PageLanePartial(out, "; ".join(failed))
        return out

    def _stale_arm():
        # ── the STALE arm, window-blind: overdue pages seal exactly once ──
        with conn.cursor() as cur:
            cur.execute(
                "SELECT page_id, subject_kind, subject_id, card_id, "
                "       ack_deadline "
                "FROM spine.pages WHERE tenant_id = %s "
                "  AND acked_at IS NULL AND stale_sealed_at IS NULL "
                "  AND ack_deadline < now()",
                (tenant_id,))
            overdue = cur.fetchall()
        for page_id, subject_kind, subject_id, card_id, deadline in overdue:
            with conn.transaction():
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
                        # and is not implicated on `card_id` (W6-3); says
                        # `none_configured` otherwise.
                        "cascade": _cascade(cur, tenant_id,
                                            card_id=card_id,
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
            manual_hits: list[bool] = []
            out["high_need_pages"] += _page(
                conn, tenant_id=tenant_id,
                subject_kind="restore_reach_high_need",
                subject_id=str(task_id), card_id=card_id,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes,
                extra={"class": "high_need_unreached",
                       "notice_id": str(notice_id)},
                manual_required=manual_hits)
            if manual_hits:
                out["manual_required_pages"] = (
                    out.get("manual_required_pages", 0) + 1)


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
        for kind, where in (
                (RECORD_KIND, due_now + "AND " + open_flood),
                (FLOOD_KIND, "r.flood_opens AND r.flood_closed_at IS NULL ")):
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT r.request_id, r.seal_salt "
                    "FROM spine.record_requests r WHERE r.tenant_id = %s AND "
                    + where + "AND r.seal_salt IS NOT NULL "
                    "ORDER BY r.escalated_at, r.created_at, r.request_id",
                    (tenant_id,))
                due = [(str(rid),
                        page_subject(bytes(salt), tenant_id, kind, rid))
                       for rid, salt in cur.fetchall()]
                cur.execute(
                    "SELECT subject_id::text FROM spine.pages "
                    "WHERE tenant_id = %s AND subject_kind = %s "
                    "AND subject_id = ANY(%s::uuid[])",
                    (tenant_id, kind, [s for _r, s in due]))
                paged = {s for (s,) in cur.fetchall()}
            for request_id, subject in due:
                if subject in paged:
                    continue
                out["pages_sent"] += _page(
                    conn, tenant_id=tenant_id, subject_kind=kind,
                    subject_id=subject, card_id=None,
                    contact_ref=contact_ref, channel=channel,
                    ack_minutes=ack_minutes, extra={"kind": kind},
                    request_id=request_id, interim_too=no_shield_seat)

    def _no_seat_arm():
        no_seat[0] = not anyone_can_read(conn, tenant_id)
        if no_seat[0]:
            _record_arms(no_shield_seat=True)
    _guarded('record requests, no shield seat', _no_seat_arm)

    # ── the WINDOW gate: arms 1–2 run after hours only (arm 3 above is
    # ANY-HOUR by his ruling) ─────────────────────────────────────────
    moment = now if now is not None else datetime.now(timezone.utc)
    if window_at(moment) == "business_hours":
        out["reason"] = "window_open"
        return _finish()

    def _task_arm():
        # ── arm 1: open escalation tasks not yet paged ────────────────────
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
            manual_hits: list[bool] = []
            out["pages_sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind="escalation_task",
                subject_id=str(task_id), card_id=card_id,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"kind": kind},
                manual_required=manual_hits)
            if manual_hits:
                out["manual_required_pages"] = (
                    out.get("manual_required_pages", 0) + 1)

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
        with conn.cursor() as cur:
            cur.execute(
                "SELECT k.appeal_id, a.card_id FROM spine.appeal_clocks k "
                "JOIN spine.appeals a ON a.tenant_id = k.tenant_id "
                "  AND a.appeal_id = k.appeal_id "
                "LEFT JOIN spine.pages p ON p.tenant_id = k.tenant_id "
                "  AND p.subject_kind = %s AND p.subject_id = k.appeal_id "
                "WHERE k.tenant_id = %s AND k.escalated_at IS NOT NULL "
                "  AND a.state <> 'answered' AND p.page_id IS NULL "
                "ORDER BY k.escalated_at, k.appeal_id",
                (APPEAL_KIND, tenant_id))
            unanswered = cur.fetchall()
        for appeal_id, card_id in unanswered:
            manual_hits: list[bool] = []
            out["pages_sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind=APPEAL_KIND,
                subject_id=str(appeal_id), card_id=card_id,
                contact_ref=contact_ref, channel=channel,
                ack_minutes=ack_minutes, extra={"kind": APPEAL_KIND},
                manual_required=manual_hits)
            if manual_hits:
                out["manual_required_pages"] = (
                    out.get("manual_required_pages", 0) + 1)

    _guarded('appeals', _appeal_arm)

    def _record_arm():
        if not no_seat[0]:   # with no shield seat it ran above, at any hour
            _record_arms(no_shield_seat=False)
    _guarded('record requests', _record_arm)

    def _quarantine_arm():
        # ── arm 2: fold-quarantined rows not yet paged (the F5 owed seam;
        # `paged_at` is 0002's reserved column and doubles as this arm's
        # idempotence in the row itself, alongside the ledger's unique) ────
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
                           implicated_refs=None) -> str | None:
    """THE SEAT TO PAGE FOR AN UNANSWERED APPEAL (issue #730 + W6-3).

    Selects the first active, non-shield, non-contested, non-implicated seat
    of this campus in priority order: the campus's on-call contact (0120), the
    appeal's current holder (`ap.routed_to`), the current on-call roster's
    backup (0134), the registry's campus-wide seats (`roles.CAMPUS_WIDE_SEATS`),
    then any other active seat in `spine.operators` (by handle). When every
    active non-shield seat on the campus is contested, prefers an active
    non-shield non-implicated seat in that same order ahead of `fallback`
    (never paging a shield seat while any active non-shield operator exists),
    falling back to `fallback` only when it is not implicated and no candidate
    survived. Returns None when every candidate and `fallback` are implicated
    on the appeal's card (W6-3), so `_page` routes to `MANUAL_REQUIRED_CONTACT`
    + `phase = 'manual_required'`.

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
        "  WHERE a.tenant_id = %(t)s AND a.appeal_id = %(appeal)s"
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
        "  WHERE op.tenant_id = %(t)s AND op.active) "
        "SELECT o.handle FROM candidate "
        "JOIN spine.operators o "
        "  ON o.tenant_id = %(t)s AND o.handle = candidate.ref AND o.active "
        "WHERE o.handle NOT IN (" + SHIELD_SEATS + ") "
        "ORDER BY EXISTS (SELECT 1 FROM contested k WHERE k.handle = o.handle),"
        "  candidate.step, candidate.rank, o.handle",
        {"t": tenant_id,
         "appeal": str(appeal_id),
         "non_contested": _NON_CONTESTED_ACTS})
    for (handle,) in cur.fetchall():
        if not seat_is_implicated(handle, implicated_refs):
            return handle
    if seat_is_implicated(fallback, implicated_refs):
        return None
    return fallback


def _page(conn, *, tenant_id, subject_kind, subject_id, card_id,
          contact_ref, channel, ack_minutes, extra,
          mark_quarantine=False, request_id=None,
          interim_too=False, manual_required=None) -> int:
    """One page: the row, the seal, and (for a quarantine subject) the
    reserved `paged_at` mark — one transaction, mirroring
    `escalation._open`'s three-writes shape. Returns 1 if a page was
    sent, 0 if this subject was already paged (the unique holds; telling
    the on-call again every beat would bury the page that mattered).

    **W6-3 reporter shield:** when `contact_ref` is implicated on `card_id`,
    advances to the first non-implicated seat on the campus's current
    `oncall_roster`. When ALL configured on-call seats are implicated on
    `card_id`, NEVER names an implicated seat in `spine.pages.contact_ref`
    and NEVER drops urgent/high-need/appeal obligations silently: records
    the page under `MANUAL_REQUIRED_CONTACT` with a `spine.page_deliveries`
    row in `phase = 'manual_required'` in the same transaction so
    non-implicated operators immediately see the obligation on
    `/api/console/pages/manual-required` and `/api/console/dispatch` while
    `page_delivery` dials zero implicated phones. (Exception: for
    `subject_kind == 'emergency_handoff'`, migration `0127`'s immutable
    `eh_page_guard` trigger requires `contact_ref = oncall_contacts.contact_ref`;
    refusing with 0 avoids both naming an implicated seat and triggering
    `eh_page_binding`, while the episode stays surfaced on the emergency
    handoff manual desk.)

    (2026-11-22, issue #634, round two: a page for an unanswered appeal is
    written only while she is still unanswered, read again in this
    transaction under `FOR SHARE` on her appeal's row, which her answer's
    `FOR UPDATE` (`appeal.answer_appeal`) excludes: an answer that committed
    after the arm's read finds no page written, and one that comes later
    waits for this page. Returns 0, writing nothing, when she was answered
    since the read. THE ORDER: the card's row (`FOR SHARE`, W6-3) first,
    then the appeal's row, then the page and its seal, matching `appeal.py`
    and `triage/handoff.py` (`cards -> appeals -> pages`). Issue #730: under
    that same lock, the recipient is chosen from active, non-shield,
    non-contested, non-implicated seats so an unanswered appeal is never paged
    only to a seat she contests or implicates when an eligible seat exists.)"""
    with conn.transaction():
        with conn.cursor() as cur:
            direct_manual = False
            implicated_refs = None
            if card_id is not None:
                implicated_refs = card_implicated_refs(
                    cur, tenant_id=tenant_id, card_id=card_id,
                    lock_share=True)
            if subject_kind == APPEAL_KIND:
                cur.execute(
                    "SELECT 1 FROM spine.appeals WHERE tenant_id = %s "
                    "AND appeal_id = %s AND state <> 'answered' FOR SHARE",
                    (tenant_id, subject_id))
                if cur.fetchone() is None:
                    return 0   # answered since the arm's read: no page
                chosen = _appeal_page_recipient(
                    cur, tenant_id=tenant_id, appeal_id=subject_id,
                    fallback=contact_ref, implicated_refs=implicated_refs)
                if chosen is None:
                    contact_ref = MANUAL_REQUIRED_CONTACT
                    direct_manual = True
                else:
                    contact_ref = chosen
            elif subject_kind in (RECORD_KIND, FLOOD_KIND):
                # (issue #528) the appeal's rule for a record request: an
                # answer (`record_requests.answer`, FOR UPDATE) or a closed
                # flood that committed after the arm's read writes no page.
                # The row is read by `request_id`: the subject is a
                # commitment, never the request's id.
                # `interim_too`: the no-shield-seat arm pages a request with
                # an interim answer too (round three, decision B).
                cur.execute(
                    "SELECT 1 FROM spine.record_requests WHERE tenant_id = %s "
                    "AND request_id = %s AND CASE WHEN %s THEN "
                    "flood_closed_at IS NULL ELSE final_class IS NULL "
                    "AND (%s OR interim_class IS NULL) END FOR SHARE",
                    (tenant_id, request_id, subject_kind == FLOOD_KIND,
                     interim_too))
                if cur.fetchone() is None:
                    return 0
            elif seat_is_implicated(contact_ref, implicated_refs):
                if subject_kind == "emergency_handoff":
                    return 0
                cur.execute(
                    "SELECT r.slot, r.seat_ref FROM spine.oncall_roster r "
                    "WHERE r.tenant_id = %s AND r.revision = ("
                    "  SELECT max(m.revision) FROM spine.oncall_roster m "
                    "  WHERE m.tenant_id = %s) "
                    "ORDER BY CASE r.slot WHEN 'primary' THEN 0 ELSE 1 END",
                    (tenant_id, tenant_id))
                selected = _select_non_implicated_contact(
                    contact_ref, cur.fetchall(), implicated_refs)
                if selected is None:
                    contact_ref = MANUAL_REQUIRED_CONTACT
                    direct_manual = True
                else:
                    contact_ref = selected
            cur.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, "
                "subject_id, card_id, contact_ref, channel, ack_deadline) "
                "VALUES (%s, %s, %s, %s, %s, %s, "
                "        now() + make_interval(mins => %s)) "
                "ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING "
                "RETURNING page_id, ack_deadline",
                (tenant_id, subject_kind, subject_id, card_id,
                 contact_ref, channel, ack_minutes))
            row = cur.fetchone()
            if row is None:
                return 0
            page_id, deadline = row
            payload = {
                **extra,
                "page_id": str(page_id),
                "subject_kind": subject_kind,
                "subject_id": subject_id,
                "contact": contact_ref,
                "channel": channel,
                "ack_deadline": deadline.isoformat(),
                "_actor": {"type": "system_job", "ref": "paging.sweep"}}
            if card_id is None:
                # card_scope's card-free arm (0120): system-scoped.
                payload["scope"] = "system"
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, "page.sent", json.dumps(payload)))
            if direct_manual:
                cur.execute(
                    "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                    "sealed_cascade, phase, escalated_at, "
                    "manual_required_at) VALUES (%s, %s, 'none_configured', "
                    "'manual_required', now(), now()) "
                    "ON CONFLICT (tenant_id, page_id) DO NOTHING",
                    (tenant_id, page_id))
                if manual_required is not None:
                    manual_required.append(True)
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
    the attempt was bound to; the backup seat of the roster revision
    its escalation was bound to, with or without an attempt (no SMS seam
    configured still escalates); and — once a manual-path fallback with
    `outcome = 'reached'` has been recorded for the page — the seat named
    in `reached_ref` and the witnessing `actor_ref` who recorded it (so an
    all-implicated `MANUAL_REQUIRED_CONTACT` page can be acknowledged after
    human contact succeeds). A later roster revision addresses
    nothing already sent. The seat is compared exactly, letter case
    included. No code in this tree removes these rows or rewrites the
    columns compared here, so a seat addressed stays addressed.

    W6-3: a seat named in `implicated_refs` on the page's card is never
    admitted.

    Issue #730: for an unanswered-appeal page whose `contact_ref` skipped
    `seat` (`p.contact_ref <> seat`), delivery-attempt, escalation, and
    manual-fallback legs do not admit a seat that is contested on that appeal
    (or a shield seat), so a contested primary on a primary-only roster cannot
    acknowledge and silence the page."""
    if page_implicated_for_seat(conn, tenant_id=tenant_id,
                                page_id=page_id, seat=seat):
        return False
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
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.pages p "
            "  WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
            "    AND p.contact_ref = %(seat)s) "
            "OR EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "  JOIN spine.pages p ON p.tenant_id = a.tenant_id "
            "    AND p.page_id = a.page_id "
            "  JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
            "    AND r.revision = a.roster_revision AND r.slot = a.slot "
            "  WHERE a.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            "    AND r.tenant_id = %(t)s "
            "    AND a.page_id = %(page_id)s AND r.seat_ref = %(seat)s "
            "    AND " + not_blocked_appeal_seat + ") "
            "OR EXISTS (SELECT 1 FROM spine.page_deliveries d "
            "  JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "    AND p.page_id = d.page_id "
            "  JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
            "    AND r.revision = d.roster_revision "
            "    AND r.slot = d.backup_slot "
            "  WHERE d.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            "    AND r.tenant_id = %(t)s "
            "    AND d.page_id = %(page_id)s AND r.seat_ref = %(seat)s "
            "    AND " + not_blocked_appeal_seat + ") "
            "OR EXISTS (SELECT 1 FROM spine.page_manual_fallbacks mf "
            "  JOIN spine.pages p ON p.tenant_id = mf.tenant_id "
            "    AND p.page_id = mf.page_id "
            "  WHERE mf.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            "    AND mf.page_id = %(page_id)s "
            "    AND mf.outcome = 'reached' "
            "    AND (mf.reached_ref = %(seat)s OR mf.actor_ref = %(seat)s) "
            "    AND " + not_blocked_appeal_seat + ")",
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
    if not has_visible_character(actor_ref):
        raise ValueError(
            "acknowledging a page needs a named human — an unnamed "
            "acknowledgment is the anonymous gravity the console refuses")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT card_id FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant_id, page_id))
            page_card = cur.fetchone()
            if page_card is not None and page_card[0] is not None:
                implicated_refs = card_implicated_refs(
                    cur, tenant_id=tenant_id, card_id=page_card[0],
                    lock_share=True)
                if seat_is_implicated(actor_ref, implicated_refs):
                    raise PageImplicatedRefused(
                        f"no UNACKED page {page_id!r} in this campus — it may "
                        "be already acknowledged, or not exist. Nothing was "
                        "written")
            cur.execute(
                "UPDATE spine.pages SET acked_at = now(), acked_by = %s "
                "WHERE tenant_id = %s AND page_id = %s "
                "  AND acked_at IS NULL "
                "RETURNING subject_kind, subject_id, card_id",
                (actor_ref, tenant_id, page_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
                    f"no UNACKED page {page_id!r} in this campus — it may "
                    "be already acknowledged, or not exist. Nothing was "
                    "written")
            subject_kind, subject_id, card_id = row
            payload = {
                "page_id": str(page_id),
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
