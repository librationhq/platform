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
*(Added 0135, the stopped-beat alarm: two more subjects, both card-free and
both any-hour. `page_stopped_beat` is called by the beat observer, from
outside the worker, when beats have stopped; arm 4 of `sweep_pages` pages an
observer that stopped looking. Neither sends anything here.)*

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
    arm did not run, and `observer_silent_pages` only when arm 4 paged.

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

    # ── arm 4 · ANY-HOUR: the beat observer went quiet (0135). The
    # observer (operations/beat_watch.py) stamps its own mark on each look,
    # with a deadline from its own policy; a mark past that deadline means
    # nothing outside the worker is watching the beat, so the worker, which
    # is alive enough to run this, pages that. Any hour, like arm 3: an
    # observer that died at noon watches nothing at 2 AM. One page per
    # observer run (`page_one_per_subject`); a run that ended on its own
    # cleared its deadline and is not paged. The key joins `out` only when
    # the arm pages, so a beat with nothing to say reports as before.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT t.observer_run_id, t.observer_look_again_by "
            "FROM spine.tenants t "
            "LEFT JOIN spine.pages p ON p.tenant_id = t.tenant_id "
            "  AND p.subject_kind = 'observer_silent' "
            "  AND p.subject_id = t.observer_run_id "
            "WHERE t.tenant_id = %s AND t.observer_run_id IS NOT NULL "
            "  AND t.observer_look_again_by < now() AND p.page_id IS NULL",
            (tenant_id,))
        silent = cur.fetchall()
    for run_id, look_again_by in silent:
        n = _page(
            conn, tenant_id=tenant_id, subject_kind="observer_silent",
            subject_id=str(run_id), card_id=None,
            contact_ref=contact_ref, channel=channel,
            ack_minutes=ack_minutes,
            extra={"look_again_by": look_again_by.isoformat()})
        if n:
            out["observer_silent_pages"] = out.get(
                "observer_silent_pages", 0) + n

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


#: The observer's actor on the pages it writes: a system job, never a person.
_OBSERVER = {"type": "system_job", "ref": "beat_watch.observer"}


def page_stopped_beat(conn, *, tenant_id: str, episode_id: str,
                      reason: str, opened_at: str) -> dict:
    """The stopped-beat alarm's page row: written by the beat observer
    (`operations/beat_watch.py`), from its own process, when its open
    episode's reason is a stopped beat. One page per subject
    (`page_one_per_subject`), so within one observer journal a restart or a
    later observation never pages the same stop twice.

    ANY HOUR (the hand's decision, stated in the register for reversal): a
    stopped worker is not watched by daylight, so this writer has no window
    gate, as arm 3 has none. The contact and the ack clock are read exactly
    as `sweep_pages` reads them: an unconfigured contact reports itself and
    writes nothing; a missing ack policy raises. The payload carries ids,
    the reason and times only, never a person. This writes a row and its
    `page.sent` seal and sends nothing; delivery is `page_delivery`'s.
    Returns `{"stopped_beat_pages": 0|1}` or `{"unconfigured": ...}`."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        ack_minutes = _ack_minutes(cur)
        cur.execute(
            "SELECT contact_ref, channel FROM spine.oncall_contacts "
            "WHERE tenant_id = %s", (tenant_id,))
        contact = cur.fetchone()
    if contact is None:
        return {"unconfigured": "oncall_contact"}
    contact_ref, channel = contact
    return {"stopped_beat_pages": _page(
        conn, tenant_id=tenant_id, subject_kind="stopped_beat",
        subject_id=str(episode_id), card_id=None, contact_ref=contact_ref,
        channel=channel, ack_minutes=ack_minutes,
        extra={"reason": reason, "episode_opened_at": opened_at},
        actor=_OBSERVER)}


def _page(conn, *, tenant_id, subject_kind, subject_id, card_id,
          contact_ref, channel, ack_minutes, extra,
          mark_quarantine=False, actor=None) -> int:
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
                "_actor": actor or {"type": "system_job",
                                    "ref": "paging.sweep"}}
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
