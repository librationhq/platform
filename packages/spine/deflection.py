"""The §5.8 deflection's seal: the record that the member surface showed her
the emergency redirect (`redirect.deflection_sealed`), and ruling ④'s
machine half that rides it (the card `engaged` -> `contact_attempted`, with
`redirect.contact_attempted`), in ONE transaction, one seal per card.

Moved here from `api/app.py::_seal_deflection` (2026-11-23, #690 round four,
decision D1; the attack on #808's first finding) so the doors and the
queue's drain share one rule, unchanged: the report must be a `member_web`
one; the card must carry a live deflection (`engaged` or
`contact_attempted`) or the seal would be a false event; one seal per card,
checked and written under the card's row lock.

What changed is the wait. The doors seal while she waits for her page; the
card's row may be held by the handoff sweep across its provider call or by a
seat's open act. So the row is locked under a bound (`bound_ms`, the
caller's), and at her doors not waited for at all (`nowait`: her page is
the reply); held, `damper.RowHeld`, nothing written, and the door answers
her first and DEFERS the seal (`defer`): a queue row the drain seals from
when the row is free, under the same rule (`appeal.QUEUED_ROW_WAIT_MS`).
Where nothing is left to write (sealed already, and the card no longer
`engaged`), no lock is taken at all.

The seal's payload is pinned by migration 0127 and the governed handoff's
contract (`triage/handoff.py`'s predecessor reads require it to be exactly
`{surface, report_ref, _actor}`), so a seal written late cannot itself say
when she was shown the page: it is staged when it is written. The moment
she was shown travels on the queue row (`payload.provenance.time`, and the
row's `enqueued_at`), which the drain logs beside the seal it writes."""
from __future__ import annotations

import json
import logging

import psycopg

from packages.spine.intake import damper

MEMBER_WEB = "member_web"
_ACTOR = {"type": "system_job", "ref": "member_web_surface"}
#: (#690 round five, F3) the bound firing, or the database killing this
#: statement to break a lock cycle: either way nothing is written and the
#: seal is deferred, never a server error at her door
_TURNED_BACK = (psycopg.errors.LockNotAvailable,
                psycopg.errors.DeadlockDetected)
_log = logging.getLogger(__name__)


class UnknownReport(LookupError):
    """No such report in this campus."""


class NotAWebReport(ValueError):
    """Only a report the member web door took has a web deflection."""


class NoLiveDeflection(ValueError):
    """The card carries no live deflection: sealing would be a false
    event."""


def seal(conn, *, tenant_id: str, report_id, bound_ms: int,
         nowait: bool = False) -> str:
    """Seal the deflection for `report_id`'s card. Returns `"sealed"` or
    `"already_sealed"`; raises `UnknownReport`, `NotAWebReport` or
    `NoLiveDeflection` (nothing written), or `damper.RowHeld` when the
    card's row is held (nothing written, the caller's lock timeout put back
    with the transaction). With `nowait` (her doors: she is waiting for her
    page) the card's row is not waited for at all; every other wait is
    bounded by `bound_ms`."""
    with conn.transaction(), conn.cursor() as cur:
        # Unlocked first: a card already sealed whose overlay is no longer
        # `engaged` leaves this act nothing to write (the seal is per card
        # and append-only; the advance below fires only from `engaged`), so
        # no lock is taken and no holder of the row can delay her page.
        cur.execute(
            "SELECT c.overlay, r.source_channel, EXISTS (SELECT 1 FROM "
            "spine.event_staging s WHERE s.tenant_id = r.tenant_id AND "
            "s.card_id = r.card_id AND s.literal = "
            "'redirect.deflection_sealed') FROM spine.reports r JOIN "
            "spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = "
            "r.card_id WHERE r.tenant_id = %s AND r.report_id = %s",
            (tenant_id, str(report_id)))
        row = cur.fetchone()
        if row is None:
            raise UnknownReport(str(report_id))
        overlay, source_channel, already = row
        if source_channel != MEMBER_WEB:
            raise NotAWebReport(str(report_id))
        if already and overlay == "contact_attempted":
            return "already_sealed"
        cur.execute("SELECT current_setting('lock_timeout')")
        before = cur.fetchone()[0]
        cur.execute("SELECT set_config('lock_timeout', %s, true)",
                    (f"{bound_ms}ms",))
        try:
            cur.execute(
                "SELECT r.card_id, c.overlay, r.source_channel "
                "FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id "
                "AND c.card_id = r.card_id "
                "WHERE r.tenant_id = %s AND r.report_id = %s "
                "FOR UPDATE OF c" + (" NOWAIT" if nowait else ""),
                (tenant_id, str(report_id)))
            row = cur.fetchone()
            if row is None:
                raise UnknownReport(str(report_id))
            card_id, overlay, source_channel = row
            if source_channel != MEMBER_WEB:
                raise NotAWebReport(str(report_id))
            # `contact_attempted` is STILL the live §5.8 hold (M5a, ruling
            # ④): a re-confirmed render after the advance below answers
            # already_sealed, never a false refusal.
            if overlay not in ("engaged", "contact_attempted"):
                raise NoLiveDeflection(str(card_id))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.deflection_sealed'",
                (tenant_id, card_id))
            already = cur.fetchone()[0] > 0
            if not already:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES "
                    "(%s, %s, 'redirect.deflection_sealed', %s)",
                    (tenant_id, card_id, json.dumps({
                        "surface": MEMBER_WEB,
                        "report_ref": str(report_id), "_actor": _ACTOR})))
            # ruling ④'s machine half (M5a): the confirmed render IS the
            # contact attempt; the CAS is the dedup, and seal and advance
            # commit in this one transaction (see `api/app.py`'s history of
            # this rule for the deploy-boundary and per-engagement notes).
            cur.execute(
                "UPDATE spine.cards SET overlay = 'contact_attempted' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = 'engaged'", (tenant_id, card_id))
            if cur.rowcount == 1:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES "
                    "(%s, %s, 'redirect.contact_attempted', %s)",
                    (tenant_id, card_id, json.dumps({
                        "surface": MEMBER_WEB,
                        "report_ref": str(report_id), "_actor": _ACTOR})))
        except _TURNED_BACK as exc:   # #690 round five, F3: a deadlock too
            raise damper.RowHeld("her card's row is held past the bound") \
                from exc
        cur.execute("SELECT set_config('lock_timeout', %s, true)", (before,))
    return "already_sealed" if already else "sealed"


def defer(conn, *, tenant_id: str, report_id, shown_at: str,
          bound_ms: int) -> None:
    """The seal she is owed, kept for the drain (decision D1: she is
    answered first; the record is written when the row is free, never
    lost). One queue row in `spine.intake_overflow` on her channel, in the
    tripwire's lane so it drains first: `{"seal": {"report_id"},
    "provenance": {"time": shown_at}}`, no words of hers. Its own write is
    bounded (`bound_ms`): past it, `damper.RowHeld`, nothing written."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT current_setting('lock_timeout')")
        before = cur.fetchone()[0]
        cur.execute("SELECT set_config('lock_timeout', %s, true)",
                    (f"{bound_ms}ms",))
        try:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'tripwire_lexicon')",
                (tenant_id, json.dumps({
                    "source_channel": MEMBER_WEB,
                    "seal": {"report_id": str(report_id)},
                    "provenance": {"time": shown_at}})))
        except _TURNED_BACK as exc:   # #690 round five, F3: a deadlock too
            raise damper.RowHeld("the queue's write is held past the bound") \
                from exc
        cur.execute("SELECT set_config('lock_timeout', %s, true)", (before,))


def seal_queued(conn, *, tenant_id: str, payload: dict, queued_at,
                bound_ms: int) -> dict:
    """The drain's half: seal what a door deferred, under the same rule.
    `damper.RowHeld` keeps the row queued (the drain defers it); a refusal
    of the rule (no live deflection any more, no such report) finishes the
    row with nothing sealed, logged by class and card only: the seal is
    never written for a card that no longer carries the deflection."""
    report_id = payload["seal"]["report_id"]
    shown = (payload.get("provenance") or {}).get("time") or (
        queued_at.isoformat() if queued_at else None)
    try:
        out = seal(conn, tenant_id=tenant_id, report_id=report_id,
                   bound_ms=bound_ms)
    except (UnknownReport, NotAWebReport, NoLiveDeflection) as exc:
        _log.warning("deflection: a deferred seal was not written (%s); "
                     "she was shown the page at %s", type(exc).__name__,
                     shown)
        return {"seal": type(exc).__name__}
    _log.info("deflection: a deferred seal landed (%s); she was shown the "
              "page at %s", out, shown)
    return {"seal": out, "shown_at": shown}
