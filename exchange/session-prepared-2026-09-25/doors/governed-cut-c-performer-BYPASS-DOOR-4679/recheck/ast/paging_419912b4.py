"""THE PAGE LANE — the law runs and records; no page reaches anyone yet.
After hours a breach is to reach one on-call human (the ruled arc under
"Prep + on-call page", 2026-08-28; channel ruled the same day: THE
SEAM). Until a provider is wired behind that seam (below), a page is a
row, a seal and a live ack clock, and nothing is sent; the capability
ledger's page-lane rows (I-10, J-2.unavailable) carry that state.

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
                    # §8.4's honesty: there is no second on-call, no
                    # cascade, no pretended NOC. The seal SAYS so
                    # rather than implying an escalation that does
                    # not exist.
                    "cascade": "none_configured",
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

    # ── the on-call contact (unconfigured-honest; every sending arm
    # needs a recipient, the any-hour arm included) ────────────────────
    with conn.cursor() as cur:
        cur.execute(
            "SELECT contact_ref, channel FROM spine.oncall_contacts "
            "WHERE tenant_id = %s", (tenant_id,))
        contact = cur.fetchone()
    if contact is None:
        out["unconfigured"] = "oncall_contact"
        return out
    contact_ref, channel = contact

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
        out["high_need_pages"] += _page(
            conn, tenant_id=tenant_id,
            subject_kind="restore_reach_high_need",
            subject_id=str(task_id), card_id=card_id,
            contact_ref=contact_ref, channel=channel,
            ack_minutes=ack_minutes,
            extra={"class": "high_need_unreached",
                   "notice_id": str(notice_id)})

    # ── the WINDOW gate: arms 1–2 run after hours only (arm 3 above is
    # ANY-HOUR by his ruling) ─────────────────────────────────────────
    moment = now if now is not None else datetime.now(timezone.utc)
    if window_at(moment) == "business_hours":
        out["reason"] = "window_open"
        return out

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
        out["pages_sent"] += _page(
            conn, tenant_id=tenant_id, subject_kind="escalation_task",
            subject_id=str(task_id), card_id=card_id,
            contact_ref=contact_ref, channel=channel,
            ack_minutes=ack_minutes, extra={"kind": kind})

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

    return out


def _page(conn, *, tenant_id, subject_kind, subject_id, card_id,
          contact_ref, channel, ack_minutes, extra,
          mark_quarantine=False) -> int:
    """One page: the row, the seal, and (for a quarantine subject) the
    reserved `paged_at` mark — one transaction, mirroring
    `escalation._open`'s three-writes shape. Returns 1 if a page was
    sent, 0 if this subject was already paged (the unique holds; telling
    the on-call again every beat would bury the page that mattered)."""
    with conn.transaction():
        with conn.cursor() as cur:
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
            if mark_quarantine:
                cur.execute(
                    "UPDATE spine.staging_quarantine SET paged_at = now() "
                    "WHERE tenant_id = %s AND quarantine_id = %s "
                    "  AND paged_at IS NULL",
                    (tenant_id, subject_id))
    return 1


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


def page_emergency_handoffs(conn, *, tenant_id: str) -> dict:
    """THE EMERGENCY HANDOFF PAGES — the performer's pass 5 (PR-117 Cut C;
    plan v2 §6). Contract §4: "Immediate manual state or any overdue
    first/next deadline creates a page", and "Emergency page creation and
    stale-page processing must run without calendar_window/business-hour
    predicates" — so nothing here reads a window, and `sweep_pages` stays
    byte-identical (E-5).

    OWED is `eh_page_guard`'s own admission (`manual_required` or
    `first_due_at` passed), on episodes not confirmed and not yet paged —
    so an episode nobody can move is still paged, and one whose first
    contact was on time is paged once `first_due_at` passes (Decision A7,
    the queue-age reading). One page per subject ever: `_page`, reused,
    and its `page_one_per_subject`. With no on-call contact the episode
    reads `unconfigured_contact` and no `page.sent` is fabricated; a later
    configuration pages it, because the selection keys on `page_id IS NULL`.
    The oncall_page_ack value is read, never changed. Returns counts."""
    out = {"sent": 0, "unconfigured": 0, "stale": 0}
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        ack_minutes = _ack_minutes(cur)
        cur.execute(
            "SELECT contact_ref, channel FROM spine.oncall_contacts "
            "WHERE tenant_id = %s", (tenant_id,))
        contact = cur.fetchone()
        # ponytail: unbounded — one transaction per owed row and each row
        # owes one page ever; a LIMIT if a campus ever carries thousands.
        cur.execute(
            "SELECT episode_id, card_id, page_status "
            "FROM spine.emergency_handoffs WHERE tenant_id = %s "
            "  AND page_id IS NULL AND phase <> 'human_confirmed' "
            "  AND (phase = 'manual_required' "
            "       OR first_due_at < clock_timestamp()) "
            "ORDER BY coalesce(first_due_at, origin_at), episode_id",
            (tenant_id,))
        owed = cur.fetchall()
    for episode_id, card_id, page_status in owed:
        if contact is not None:
            out["sent"] += _page(
                conn, tenant_id=tenant_id, subject_kind="emergency_handoff",
                subject_id=str(episode_id), card_id=card_id,
                contact_ref=contact[0], channel=contact[1],
                ack_minutes=ack_minutes, extra={})
        elif page_status == "not_due":
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.emergency_handoffs "
                        "SET page_status = 'unconfigured_contact' "
                        "WHERE tenant_id = %s AND episode_id = %s "
                        "  AND page_id IS NULL AND page_status = 'not_due'",
                        (tenant_id, episode_id))
                    out["unconfigured"] += cur.rowcount

    # ── stale, window-blind, emergency subjects only: `sweep_pages`' stale
    # arm restricted to this subject; idempotent on stale_sealed_at ──────
    with conn.cursor() as cur:
        cur.execute(
            "SELECT page_id, subject_id, card_id, ack_deadline "
            "FROM spine.pages WHERE tenant_id = %s "
            "  AND subject_kind = 'emergency_handoff' "
            "  AND acked_at IS NULL AND stale_sealed_at IS NULL "
            "  AND ack_deadline < now()",
            (tenant_id,))
        overdue = cur.fetchall()
    for page_id, subject_id, card_id, deadline in overdue:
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
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s)",
                    (tenant_id, card_id, "page.stale_escalated", json.dumps({
                        "page_id": str(page_id),
                        "subject_kind": "emergency_handoff",
                        "subject_id": str(subject_id),
                        "ack_deadline": deadline.isoformat(),
                        "cascade": "none_configured",
                        "_actor": {"type": "system_job",
                                   "ref": "paging.sweep"}})))
        out["stale"] += 1
    return out
