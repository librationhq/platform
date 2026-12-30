"""Two alarms about work that stands still. The worker asks both at the start
of every pass, before the steps that can stop it.

1. **An approved notice that is not sent** (`notice_not_sent`). An urgent or
   critical notice (`urgency` NULL counts as urgent, as in `escalation.py`) that
   a named human approved, and that has not STARTED for at least one person it
   is meant for, pages the on-call once. Why it has not is not asked.

   **STARTED, IN ROWS.** While the notice is `approved` nobody has a delivery
   row: `send.run_send` writes everybody's in the transaction that moves the
   notice on. After that, a person has started once one of their rows was handed
   to a channel (`attempt_count` counts exactly that) or ended without it; one
   that failed is no start while another of theirs waits. The outbox item does
   not say it: it is `executed` before the first text goes.
2. **A record that stands** (`record_stands`). The oldest staged event not yet
   in the chain is too old. One page for the stop, whatever is behind it; the
   stop is over when the chain takes anything in. What reads the chain (drafting
   from a confirmed report, closing a card) goes on without the events that
   wait. An event stamped so far ahead that no fold takes it has a clock of its
   own: a page about it says nothing about a chain that stands.

**ONE CLOCK PER APPROVAL.** `watch` opens a row of `spine.harm_risk_episodes` in
the transaction that approves, and the alarm reads the open rows only, each
notice by its key: what it reads follows the notices in flight, never the
campus's history. The row is also the memory: `page_id` is written once, so one
stop is one page, for two workers and after a crash. A row closes when its
notice ends. One that has paged also closes when nobody waits any more, and a
new one opens, so a later stop pages again.

`signal_kind` is a closed list (0172) and `KIND` is its nearest word; the key's
prefix, `WAITING`, says whose row it is, and `harm_risk_paging` leaves these
rows alone.

Ages are the database's clock against its own stamps. A stamp further ahead than
the limit is a broken clock, not a fresh event, and counts as old."""
from __future__ import annotations

import psycopg

from packages.spine.tenancy import assert_session_tenant

#: PROVISIONAL, both: the founder decides them.
NOTICE_MINUTES = 5
RECORD_MINUTES = 5

#: A pass writes at most this many pages about notices. While as many stand that
#: were written within `HELD_MINUTES`, further urgent ones are `held`. The end of
#: that: a critical notice is never held, and an urgent one no longer than
#: `HELD_MINUTES` after its clock started.
PAGES_AT_ONCE = 5
HELD_MINUTES = 30

#: Two workers look in turn and each folds after its own look, so of three looks
#: two are one worker's, with a fold between them.
LOOKS = 3

KIND = "notify_dead_letter_surge"
WAITING = "waiting:"
NOTICE = WAITING + "notice:"
RECORD, AHEAD = WAITING + "record", WAITING + "ahead"

#: THE CARD OF PAGE `p` (SQL): the one its row names, and for a page `_ring` had
#: to write without it, the card of the notice whose clock the page is about.
#: Everyone who asks whether a page's card implicates a seat (W6-3) asks this, so
#: a shield raised after such a page was written counts as on any other page. No
#: product act changes a clock's key or a notice's card, or deletes either row, so
#: the answer is one and the same for good. Two rows by their keys; a key that
#: names no notice, or is not ours, has no card. A SELECT, so that it is one
#: value: under row-level security a COALESCE compared with a key reaches no
#: index. That it is found first, and never compared with the campus's cards, is
#: the work of `paging._cards_implicate_seat_sql`.
PAGE_CARD = (
    "(SELECT COALESCE(p.card_id, "
    "CASE WHEN p.subject_kind = 'harm_risk_notify' THEN ("
    "SELECT pc_n.card_id FROM spine.notices pc_n "
    "WHERE pc_n.tenant_id = p.tenant_id AND pc_n.notice_id = ("
    "SELECT CASE WHEN pg_input_is_valid(split_part(pc_e.dedup_key, ':', 3), "
    "'uuid') THEN split_part(pc_e.dedup_key, ':', 3)::pg_catalog.uuid END "
    "FROM spine.harm_risk_episodes pc_e "
    "WHERE pc_e.tenant_id = p.tenant_id AND pc_e.episode_id = p.subject_id "
    f"AND starts_with(pc_e.dedup_key, '{NOTICE}'))) END))::pg_catalog.uuid")

#: One group for each person of notice `n` who has not started (above).
_NOT_STARTED = (
    "GROUP BY d.recipient_ref "
    "HAVING bool_or(d.state = 'queued') AND bool_and(d.state = 'failed' "
    "  OR d.attempt_count = 0 "
    "  AND d.state IN ('queued', 'endpoint_suppressed'))")

#: Page `p`, about the notice of one of these clocks: does that notice still
#: wait? FALSE once the clock is closed, and already when nobody waits any more,
#: by the question the next look closes it with: the notice may have left a
#: moment ago, in this very beat. NULL for a page about anything else, and for a
#: key that names no notice (`PAGE_CARD`). One question inside the other, never a
#: join, so that each row is found by its key.
_NOTICE_WAITS = (
    "(SELECT ("
    "  SELECT uw.resolved_at IS NULL AND n.approval_id::text "
    "      IS NOT DISTINCT FROM split_part(uw.dedup_key, ':', 4) "
    "    AND n.state IN ('approved', 'dispatching', 'notice_active') "
    "    AND (n.state = 'approved' OR EXISTS ("
    "      SELECT 1 FROM spine.delivery_projections d "
    "      WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
    + _NOT_STARTED + ")) "
    "  FROM spine.notices n WHERE n.tenant_id = p.tenant_id "
    "    AND n.notice_id = (SELECT CASE WHEN pg_input_is_valid("
    "      split_part(uw.dedup_key, ':', 3), 'uuid') "
    "      THEN split_part(uw.dedup_key, ':', 3)::pg_catalog.uuid END)) "
    "FROM spine.harm_risk_episodes uw "
    "WHERE uw.tenant_id = p.tenant_id AND uw.episode_id = p.subject_id "
    f"  AND starts_with(uw.dedup_key, '{NOTICE}'))")

#: Page `p`, if `_ring` wrote it without its card: does its notice still wait?
#: TRUE or FALSE for each of those, NULL for every other page.
UNNAMED_WAITS = (
    "(CASE WHEN p.subject_kind = 'harm_risk_notify' AND p.card_id IS NULL THEN "
    + _NOTICE_WAITS + " END)")

#: Page `p`, of the kind `harm_risk_notify`: FALSE if it is about one of these
#: clocks, a notice's or the record's, and that is over. Else NULL.
OVER = (
    "COALESCE(NULLIF(" + _NOTICE_WAITS + ", TRUE), "
    "(SELECT FALSE FROM spine.harm_risk_episodes ov "
    "WHERE ov.tenant_id = p.tenant_id AND ov.episode_id = p.subject_id "
    f"  AND ov.resolved_at IS NOT NULL AND ov.dedup_key IN ('{RECORD}', '{AHEAD}')))")


class CardHeld(Exception):
    """Somebody holds the card this page is about, and may be raising its shield
    in the same moment. Whoever would text about the page, or answer it, does
    nothing now and asks again: the page stays owed and open."""


def unnamed_card(cur, *, tenant_id: str, page_id, kind, card_id):
    """The card of a page that `_ring` wrote without it; None for every other
    page, which costs no question."""
    if card_id is not None or kind != "harm_risk_notify":
        return None
    cur.execute("SELECT " + PAGE_CARD + " FROM spine.pages p "
                "WHERE p.tenant_id = %s AND p.page_id = %s",
                (tenant_id, page_id))
    row = cur.fetchone()
    return None if row is None else row[0]


def hold_card(cur, *, tenant_id: str, card_id) -> None:
    """The locks a page that names its card takes on it, in the same order, but
    WITHOUT WAITING: a lock that never ends may have kept the card off this page,
    and it must hold neither the worker nor a person. Raises `CardHeld`."""
    try:
        cur.execute("SELECT 1 FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR SHARE NOWAIT",
                    (tenant_id, card_id))
        cur.execute("SELECT 1 FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY report_id FOR SHARE NOWAIT",
                    (tenant_id, card_id))
    except psycopg.errors.LockNotAvailable as exc:
        raise CardHeld("the card of this page is held") from exc


def card_is_free(conn, *, tenant_id: str, page_id, kind) -> None:
    """Asked before the wire is opened, so that a page whose card is held costs
    the pages behind it no wire time. Raises `CardHeld`. It decides nothing else:
    the same question is asked again, and its locks kept, where the text's row is
    written."""
    if kind != "harm_risk_notify":
        return
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT card_id FROM spine.pages "
                    "WHERE tenant_id = %s AND page_id = %s", (tenant_id, page_id))
        for card_id, in cur.fetchall():
            card = unnamed_card(cur, tenant_id=tenant_id, page_id=page_id,
                                kind=kind, card_id=card_id)
            if card is not None:
                hold_card(cur, tenant_id=tenant_id, card_id=card)


def _old(stamp: str, limit: str) -> str:
    return (f"NOT ({stamp} > now() - make_interval(mins => {limit}) "
            f"AND {stamp} < now() + make_interval(mins => {limit}))")


def _held(frozen: str, switch: str) -> str:
    """Thrown now, or lifted within the limit. Version 1 was never thrown."""
    return (f"{frozen} OR ({switch}.version > 1 AND NOT "
            + _old(f"{switch}.updated_at", "%(m)s") + ")")


_WATCH = (
    "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class, "
    "signal_kind, dedup_key, opened_at, last_observed_at, suppression_reason) "
    "SELECT n.tenant_id, 'notify', %(kind)s, "
    "       %(notice)s || n.notice_id || ':' || n.approval_id, now(), now(), "
    "       'not_due' "
    "FROM spine.notices n WHERE n.tenant_id = %(t)s "
    "  AND n.state IN ('approved', 'dispatching', 'notice_active') "
    "  AND (n.urgency IN ('urgent', 'critical') OR n.urgency IS NULL) ")
_THESE = "AND n.notice_id = ANY(%(ids)s::uuid[]) "
_ONCE = "ON CONFLICT DO NOTHING"

#: The clocks that were READ, never their keys: by now another worker may have
#: closed one of them and opened the next under the same key.
_CLOSE = (
    "UPDATE spine.harm_risk_episodes "
    "SET resolved_at = GREATEST(last_observed_at, now()) "
    "WHERE tenant_id = %(t)s AND episode_id = ANY(%(over)s::uuid[]) "
    "  AND resolved_at IS NULL")

#: One row per open clock. `waits`: somebody has not started. `due`: for longer
#: than the limit, with no freeze now or within the limit (a missing or unread
#: freeze switch is a freeze, as at the door), and not a harm correction that no
#: human has armed yet (arming is what gives an approved one its `expiry`).
#: `clocks` is read first and by itself, and each notice then by its key: under
#: row-level security a key still wrapped in a function reaches no index, and
#: `LIMIT 1`, over a unique key, keeps the planner from reading `notices` whole.
#: `ORDER BY e.dedup_key`, asked with sorting off, has `clocks` read through the
#: index of the open rows: by its own estimate the planner read the closed ones
#: too, a campus's whole history, as soon as ANOTHER campus had many open.
_NOTICES = (
    "WITH quiet AS (SELECT COALESCE((SELECT "
    + _held("p.value->'frozen' <> 'false'::jsonb", "p") +
    "    FROM spine.send_policy p "
    "    WHERE p.policy_key = 'global_send_freeze'), true) "
    "  OR COALESCE((SELECT " + _held("f.frozen", "f") +
    "    FROM spine.tenant_send_freeze f "
    "    WHERE f.tenant_id = %(t)s), false) AS quiet), "
    "clocks AS MATERIALIZED (SELECT e.episode_id, e.dedup_key, e.opened_at, "
    "    e.page_id IS NOT NULL AS paged, "
    "    split_part(e.dedup_key, ':', 3)::uuid AS notice_id, "
    "    split_part(e.dedup_key, ':', 4)::uuid AS approval_id "
    "  FROM spine.harm_risk_episodes e "
    "  WHERE e.tenant_id = %(t)s AND e.signal_kind = %(kind)s "
    "    AND e.resolved_at IS NULL AND starts_with(e.dedup_key, %(notice)s) "
    "  ORDER BY e.dedup_key) "
    "SELECT c.episode_id::text, c.dedup_key, c.paged, "
    "  n.notice_id::text, n.card_id::text, "
    "  n.state = 'approved' OR w.people > 0 AS waits, "
    "  NOT q.quiet AND CASE WHEN n.state = 'approved' THEN "
    + _old("n.approved_at", "%(m)s") +
    "    AND (NOT n.harm_correction OR n.expiry IS NOT NULL) "
    "    ELSE w.late > 0 END AS due, "
    "  n.urgency IS NOT DISTINCT FROM 'critical' OR "
    + _old("c.opened_at", "%(held)s") + " AS free "
    "FROM quiet q CROSS JOIN clocks c "
    "LEFT JOIN LATERAL (SELECT n.notice_id, n.card_id, n.state, n.urgency, "
    "    n.harm_correction, n.expiry, a.approved_at "
    "  FROM spine.notices n JOIN spine.approvals a "
    "    ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
    "  WHERE n.tenant_id = %(t)s AND n.notice_id = c.notice_id "
    "    AND n.approval_id = c.approval_id "
    "    AND n.state IN ('approved', 'dispatching', 'notice_active') "
    "  LIMIT 1) n ON true "
    "LEFT JOIN LATERAL (SELECT count(*) AS people, "
    "    count(*) FILTER (WHERE p.late) AS late FROM ("
    "  SELECT bool_or(d.state = 'queued' "
    "      AND COALESCE(d.deferred_until, now()) <= now() "
    "      AND " + _old("COALESCE(d.deferred_until, d.created_at)", "%(m)s")
    + ") AS late FROM spine.delivery_projections d "
    "  WHERE d.tenant_id = %(t)s AND d.notice_id = n.notice_id "
    + _NOT_STARTED + ") p) w "
    "  ON n.state <> 'approved' "
    "ORDER BY n.urgency IS NOT DISTINCT FROM 'critical' DESC, "
    "  c.opened_at, c.episode_id")


def watch(cur, *, tenant_id: str, notice_ids: list[str]) -> None:
    """Start the clock of each urgent notice in flight. `record_approval` calls
    it in its own transaction, so no urgent notice is approved unwatched."""
    cur.execute(_WATCH + _THESE + _ONCE, {
        "t": tenant_id, "kind": KIND, "notice": NOTICE, "ids": notice_ids})


#: The campuses whose notices without a clock this process has looked for.
_LOOKED: set[str] = set()


def _watch_the_unwatched(conn, *, tenant_id: str) -> None:
    """Once for each start of a worker: a clock for the notices in flight that
    have none, because they were approved before this alarm existed. The one
    question that reads `notices` whole."""
    if tenant_id in _LOOKED:
        return
    with conn.transaction(), conn.cursor() as cur:
        _begin(cur, tenant_id)
        cur.execute(_WATCH + _ONCE, {"t": tenant_id, "kind": KIND,
                                     "notice": NOTICE})
    _LOOKED.add(tenant_id)


def _idle(conn) -> None:
    """The limits of `_begin` end with the transaction it is asked in. Inside one
    that a caller has open they would bind the caller's own statements to its
    end, so such a call is refused, as `page_delivery` and `harm_risk_paging`
    refuse it."""
    if conn.info.transaction_status is not psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError(
            "the waiting alarm needs an idle connection: inside a caller's "
            "transaction its limits would outlast it")


def _begin(cur, tenant_id: str) -> None:
    """A database that hangs costs this alarm its turn, never the pass: the
    limits end with the transaction, and the worker names the error."""
    cur.execute("SELECT set_config('statement_timeout', '5s', true), "
                "       set_config('lock_timeout', '1s', true)")
    assert_session_tenant(cur, tenant_id)


def _ring(conn, *, tenant_id: str, episode_id: str, card_id: str | None,
          facts: dict, bound: int | None = None) -> str:
    """Page for one episode, in one transaction with its `page_id`: `paged`, or
    why not. Two workers take turns on a campus-wide lock, so the bound holds
    for both.

    The page names the card, for which `_page` locks it. Whatever stopped the
    notice may hold that lock, so when the page fails it is tried once more
    without the card: a page that names less, rather than none. It is on the
    console's list at once. Who may see, hear or answer it is asked of the card
    all the same (`PAGE_CARD`), and no text about it leaves while the card is
    held (`hold_card`): the lock may be the one that raises the shield."""
    from packages.spine.paging import (
        MANUAL_REQUIRED_CONTACT, _ack_minutes, _non_appeal_page_recipient,
        _page)

    p = {"t": tenant_id, "kind": KIND, "e": episode_id, "notice": NOTICE,
         "held": HELD_MINUTES}
    for card in dict.fromkeys((card_id, None)):
        try:
            with conn.transaction(), conn.cursor() as cur:
                _begin(cur, tenant_id)
                cur.execute("SELECT pg_advisory_xact_lock(hashtextextended("
                            "'waiting_alarm:' || %(t)s, 0))", p)
                cur.execute(
                    "SELECT (SELECT count(*) FROM spine.harm_risk_episodes s "
                    "  WHERE s.tenant_id = %(t)s AND s.signal_kind = %(kind)s "
                    "    AND s.resolved_at IS NULL AND NOT "
                    + _old("s.paged_at", "%(held)s") +
                    "    AND starts_with(s.dedup_key, %(notice)s)) "
                    "FROM spine.harm_risk_episodes e WHERE e.tenant_id = %(t)s "
                    "  AND e.episode_id = %(e)s AND e.page_id IS NULL "
                    "  AND e.resolved_at IS NULL FOR UPDATE", p)
                row = cur.fetchone()
                if row is None:
                    return "elsewhere"  # another worker paged or closed it
                if bound is not None and row[0] >= bound:
                    return "held"
                cur.execute("SELECT contact_ref, channel "
                            "FROM spine.oncall_contacts "
                            "WHERE tenant_id = %(t)s", p)
                contact = cur.fetchone()
                if contact is None:
                    return "unpaged"
                to, channel = contact
                if card is None and card_id is not None:
                    # Unlocked, so by what is committed: what comes later is
                    # asked again of everyone who sees, hears or answers it.
                    to = _non_appeal_page_recipient(
                        cur, tenant_id=tenant_id, card_id=card_id,
                        fallback=to) or MANUAL_REQUIRED_CONTACT
                _page(conn, tenant_id=tenant_id,
                      subject_kind="harm_risk_notify", subject_id=episode_id,
                      card_id=card, contact_ref=to, channel=channel,
                      ack_minutes=_ack_minutes(cur), extra=facts)
                cur.execute(
                    "UPDATE spine.harm_risk_episodes "
                    "SET paged_at = GREATEST(opened_at, now()), "
                    "    suppression_reason = NULL, page_id = ("
                    "      SELECT g.page_id FROM spine.pages g "
                    "      WHERE g.tenant_id = %(t)s "
                    "        AND g.subject_kind = 'harm_risk_notify' "
                    "        AND g.subject_id = %(e)s) "
                    "WHERE tenant_id = %(t)s AND episode_id = %(e)s", p)
                return "paged"
        except psycopg.Error:
            if card is None:
                raise
    raise AssertionError("unreachable: the last try returns or raises")


def wrote(conn, page) -> bool:
    """Is this page about one of these clocks, open or over by now?"""
    return page["subject_kind"] == "harm_risk_notify" and conn.execute(
        "SELECT EXISTS (SELECT 1 FROM spine.pages p "
        "  JOIN spine.harm_risk_episodes e ON e.tenant_id = p.tenant_id "
        "    AND e.episode_id = p.subject_id WHERE p.tenant_id = "
        "  %(tenant_id)s AND p.page_id = %(page_id)s "
        "  AND starts_with(e.dedup_key, %(ours)s))",
        {**page, "ours": WAITING}).fetchone()[0]


def _report(paged: int, left: int, why: str) -> dict:
    """What the beat's log says; empty when there is nothing new to say."""
    out = {k: n for k, n in (("paged", paged), (why, left)) if n}
    if "unpaged" in out:
        out["unconfigured"] = "oncall_contact"
    return out


def notice_not_sent(conn, *, tenant_id: str) -> dict:
    """The approved notices nobody sends, the critical ones first, then the
    oldest. The rest of them waits for the next pass, or is `held`."""
    _idle(conn)
    p = {"t": tenant_id, "kind": KIND, "notice": NOTICE, "m": NOTICE_MINUTES,
         "held": HELD_MINUTES}
    with conn.transaction(), conn.cursor() as cur:
        _begin(cur, tenant_id)
        cur.execute("SELECT set_config('enable_sort', 'off', true)")
        cur.execute(_NOTICES, p)
        rows = cur.fetchall()
        over = [(e, notice) for e, _k, paged, notice, _c, waits, *_ in rows
                if notice is None or (paged and not waits)]
        if over:
            cur.execute(_CLOSE, {**p, "over": [e for e, _n in over]})
            watch(cur, tenant_id=tenant_id,
                  notice_ids=[n for _e, n in over if n is not None])
    due = [(e, notice, card, free)
           for e, _k, paged, notice, card, _w, late, free in rows
           if late and not paged]
    paged, tried, why = 0, 0, "held"
    for episode_id, notice_id, card_id, free in due[:PAGES_AT_ONCE]:
        end = _ring(conn, tenant_id=tenant_id, episode_id=episode_id,
                    card_id=card_id, bound=None if free else PAGES_AT_ONCE,
                    facts={"waiting": "notice", "notice_id": notice_id,
                           "count": len(due)})
        if end in ("held", "unpaged"):  # true of every one that is left
            why = end
            break
        tried += 1
        paged += end == "paged"
    _watch_the_unwatched(conn, tenant_id=tenant_id)     # they ring next pass
    return _report(paged, len(due) - tried, why)


#: Three answers: the oldest event is too old; the newest is stamped so far ahead
#: that no fold will take it (`fold_staging` waits for `created_at <= now()`);
#: and how far the chain has come. Any event of the campus counts, on a card or
#: on none.
_RECORD = (
    "SELECT COALESCE((SELECT s.created_at <= now() - "
    "    make_interval(mins => %(m)s) FROM spine.event_staging s "
    "  WHERE s.tenant_id = %(t)s AND s.folded = false "
    "  ORDER BY s.created_at LIMIT 1), false), "
    "COALESCE((SELECT s.created_at >= now() + "
    "    make_interval(mins => %(m)s) FROM spine.event_staging s "
    "  WHERE s.tenant_id = %(t)s AND s.folded = false "
    "  ORDER BY s.created_at DESC LIMIT 1), false), "
    "COALESCE((SELECT c.head_seq FROM spine.chain_state c "
    "  WHERE c.tenant_id = %(t)s), 0)")

#: The open clocks of the record, asked BEFORE the three answers above: whatever
#: was open by then and is over by those is over, and one that another worker
#: opens meanwhile is not in this list, so nothing below touches it.
_RECORD_CLOCKS = (
    "SELECT episode_id::text, dedup_key, metrics, observation_count "
    "FROM spine.harm_risk_episodes "
    "WHERE tenant_id = %(t)s AND signal_kind = %(kind)s "
    "  AND resolved_at IS NULL AND dedup_key = ANY(%(keys)s) "
    "ORDER BY dedup_key")

#: Its cause is gone, or the chain has taken something in since it opened. Not
#: when another worker has looked since it was read, and found that it stands.
_RECORD_OVER = (
    "UPDATE spine.harm_risk_episodes "
    "SET resolved_at = GREATEST(last_observed_at, now()) "
    "WHERE tenant_id = %(t)s AND episode_id = %(e)s "
    "  AND resolved_at IS NULL AND observation_count = %(seen)s "
    "RETURNING dedup_key")

#: A clock that was read and stands: one look more, until it has rung.
_RECORD_AGAIN = (
    "UPDATE spine.harm_risk_episodes "
    "SET observation_count = observation_count + 1, "
    "    last_observed_at = GREATEST(last_observed_at, now()) "
    "WHERE tenant_id = %(t)s AND episode_id = ANY(%(again)s::uuid[]) "
    "  AND resolved_at IS NULL AND page_id IS NULL "
    "RETURNING episode_id::text, "
    "  suppression_reason IS NULL OR observation_count >= %(looks)s")

#: One row for each clock that did not run, and whether it may ring. The three
#: answers are asked again here, in the statement that opens it: since they were
#: read, another worker may have rung for that stop, seen its end and closed the
#: clock. So it opens for what stands now, and from where the chain is now.
_RECORD_OPEN = (
    "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class, "
    "signal_kind, dedup_key, opened_at, last_observed_at, metrics, "
    "suppression_reason) "
    "SELECT %(t)s, 'notify', %(kind)s, k, now(), now(), "
    "  jsonb_build_object('head', r.head), "
    "  CASE WHEN k = ANY(%(moved)s) THEN 'chain_moved' END "
    "FROM unnest(%(new)s::text[]) k "
    "CROSS JOIN (" + _RECORD + ") r (stands, ahead, head) "
    "WHERE CASE k WHEN %(record)s THEN r.stands ELSE r.ahead END "
    "ON CONFLICT (tenant_id, signal_kind, dedup_key) WHERE resolved_at IS NULL "
    "DO NOTHING RETURNING episode_id::text, suppression_reason IS NULL")


def record_stands(conn, *, tenant_id: str) -> dict:
    """The chain that does not take in what is staged: one page for the stop,
    whichever event is the oldest by then.

    When the chain has moved since the clock opened and something old waits all
    the same, it may be slow or may stand anew. So the new clock rings only
    after `LOOKS` looks that found the chain where it was."""
    _idle(conn)
    p = {"t": tenant_id, "kind": KIND, "keys": [RECORD, AHEAD],
         "record": RECORD, "m": RECORD_MINUTES, "looks": LOOKS}
    with conn.transaction(), conn.cursor() as cur:
        _begin(cur, tenant_id)
        cur.execute(_RECORD_CLOCKS, p)
        clocks = cur.fetchall()
        cur.execute(_RECORD, p)
        stands, ahead, head = cur.fetchone()
        now, at = [RECORD] * stands + [AHEAD] * ahead, {"head": head}
        p["again"], p["moved"] = [], []
        for episode_id, key, since, seen in clocks:
            if key in now and (key != RECORD or since == at):
                p["again"].append(episode_id)
                continue
            cur.execute(_RECORD_OVER, {**p, "e": episode_id, "seen": seen})
            p["moved"] += [closed for closed, in cur.fetchall()]
        ran = {key for _e, key, *_ in clocks}
        p["new"] = [key for key in now if key not in ran or key in p["moved"]]
        found = []
        for ask in (_RECORD_AGAIN, _RECORD_OPEN):
            cur.execute(ask, p)
            found += cur.fetchall()
        due = [episode_id for episode_id, rings in found if rings]
    ends = [_ring(conn, tenant_id=tenant_id, episode_id=e, card_id=None,
                  facts={"waiting": "record"}) for e in due]
    return _report(ends.count("paged"), ends.count("unpaged"), "unpaged")
