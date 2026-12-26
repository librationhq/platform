"""Piece B of §5.6's confession machinery — CORRECTIONS ARE EVENTS, NEVER
EDITS. When guidance we sent turns out to have harmed a person, we do not
rewrite the record: we append a `correction.issued` event that POINTS
BACK at the event it corrects, carries a named human's reason, and — when
the correction concerns people our guidance harmed — names those
`harmed_recipients`. That naming is the classing that MUST make the re-notify
a harm_correction — delivered never-quiet-held and never-queued
(`cascade.plan_channels(harm_correction=True)`), because the confession
outranks the comfort feature, always. THE WIRING — a production path
that consumes this classing and re-notifies through that delivery — is
NOT built here: this module records the naming, it does not pretend
anyone was told (the payload carries no reached-claim). That wiring, and
the safety-urgency CLASS that carries §8.1 paging with it, are piece C.

The literal `correction.issued` is ratified (0002, v0); this module is
the first thing that mints it. A correction is a HUMAN's act — never
anonymous (the same law the kill switch carries), and never a correction
of nothing (the event it corrects must exist, on the same card, in the
same tenant). Piece C — the confession ORDERING (block our own outward
explanation until the harmed are reached, D-031's floored release) — ~~is
the next piece~~; this one makes the correction a real, sealed, pointing
event.

**2026-10-31, HR-2 (~~rulings 194, 216~~ the settlement's row `PR-194` and
ruling 216, corrected 2026-11-04).** The ordering's per-person record
is built: `confession.py::confession_told_first`, which `correction_holds`
below reads as its reach guard, one function for both. The unit's census
measured no outward explanation surface at this base for it to gate
*(corrected 2026-11-04: under the census's classes only;
`console_api.py::console_card_notices` is classed by its intended audience
and needs no session until ruling 213's QG-1 gates it, root's; gated
since 2026-11-24, #534)*, and
D-031's floored early release is still not built (its event word awaits
ratification).
"""
from __future__ import annotations

import json
from collections.abc import Iterable, Mapping

from packages.spine.notify.aggregate_cap import _UUID_REGEX
from packages.spine.notify.confession import (
    _read_only_tx_if_idle,
    _require_open_conn,
    _require_uuid,
    _safe_label,
    approved_notice_snapshot,
    confession_told_first,
)
from packages.spine.reasons import (
    is_visible_single_line,
    normalize_db_uuid,
    require_visible_single_line,
)
from packages.spine.route.apply import ActionRefused, commit_action
from packages.spine.statespec.model import REOPENABLE, Notice
from packages.spine.tenancy import assert_session_tenant


class HarmWithoutApprovedNotice(ValueError):
    """A correction names harmed people and no approved notice on its card."""


def issue_correction(conn, *, tenant_id: str, card_id: str,
                     corrects_event_id: str, reason: str, actor_ref: str,
                     harmed_recipients: list[str] | None = None,
                     corrects_notice_id: str | None = None) -> bool:
    """Stage a `correction.issued` event; return whether it is a
    harm_correction (i.e. names harmed people, so its re-notify must
    never wait).

    Refuses an anonymous actor or an empty reason (a correction is a
    named human answering for a mistake) and refuses to correct an event
    that does not exist on this card (you cannot correct what never
    happened). The event is APPENDED — the corrected event is untouched;
    `corrects_event_id` is how the record shows the tie.

    `corrects_notice_id` names the NOTICE whose guidance is being
    corrected. When given it must be a real notice on this card; a
    correction that points at a notice that never existed is refused the
    same way an event is. A correction that names harmed people must give
    it, and that notice must carry an approved snapshot (ruling 265):
    `confession.py` seals the apology against that snapshot, and nothing
    else ends the hold the naming opens. `HarmWithoutApprovedNotice`
    otherwise, with nothing staged.
    """
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    _require_open_conn(conn, action="issue_correction")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        require_visible_single_line(
            actor_ref,
            empty_message="a correction is a named human's act — never anonymous",
            field="actor_ref",
        )
        require_visible_single_line(
            reason,
            empty_message="a correction states why the record is being corrected",
            field="reason",
        )
        if harmed_recipients is None:
            harmed = []
        elif (isinstance(harmed_recipients,
                         (str, bytes, bytearray, memoryview, Mapping))
              or not isinstance(harmed_recipients, Iterable)):
            raise ValueError(
                "harmed_recipients must be a sequence/iterable of recipient refs, "
                "not a bare string, bytes, mapping, or scalar — a confession must "
                "name each harmed person explicitly")
        else:
            harmed = list(harmed_recipients)
        if not all(type(r) is str and is_visible_single_line(r) for r in harmed):
            # A caller who NAMED harmed people but handed only empty refs
            # is a bug, and this is the safety floor — it must fail loud,
            # never silently declass a harm_correction to a routine one.
            # And since 2026-09-24 (U2i, door 4479 A3) a blank AMONG named
            # ones is refused too, never filtered away in silence: the
            # route's law, held once here, where every caller routes through.
            raise ValueError(
                "harmed_recipients were named but a ref among them is empty "
                "or carries control/bidi characters — a confession must know "
                "who it is owed to")
        canonical_card_id = _require_uuid(card_id, field="card_id")
        canonical_event_id = _require_uuid(
            corrects_event_id, field="corrects_event_id")
        canonical_notice_id = (
            _require_uuid(corrects_notice_id, field="corrects_notice_id")
            if corrects_notice_id is not None else None)
        # Lock the parent card row first (the universal card-lock-first order)
        # so a concurrent `reterminalize` cannot commit under a staged harm
        # correction without seeing it in its locked `correction_holds` belt,
        # and so `retention.sweep_retention()`'s `FOR SHARE SKIP LOCKED`
        # serializes cleanly (#854 R2-1, #2118).
        cur.execute(
            "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s FOR NO KEY UPDATE",
            (tenant_id, canonical_card_id))
        cur.execute(
            "SELECT event_id, card_id FROM spine.events WHERE event_id = %s "
            "AND tenant_id = %s AND card_id = %s",
            (canonical_event_id, tenant_id, canonical_card_id))
        ev_row = cur.fetchone()
        if ev_row is None:
            raise ValueError(
                "the corrected event does not exist on this card — a "
                "correction of nothing is not a correction")
        canonical_event_id = normalize_db_uuid(ev_row[0])
        canonical_card_id = normalize_db_uuid(ev_row[1])
        if canonical_notice_id is not None:
            cur.execute(
                "SELECT notice_id FROM spine.notices WHERE notice_id = %s "
                "AND tenant_id = %s AND card_id = %s",
                (canonical_notice_id, tenant_id, canonical_card_id))
            notice_row = cur.fetchone()
            if notice_row is None:
                raise ValueError(
                    "corrects_notice_id names a notice that does not "
                    "exist on this card")
            canonical_notice_id = normalize_db_uuid(notice_row[0])
        # Read under the card lock, which a recall of the notice also takes.
        if harmed and (canonical_notice_id is None or approved_notice_snapshot(
                cur, tenant_id=tenant_id, card_id=canonical_card_id,
                notice_id=canonical_notice_id) is None):
            raise HarmWithoutApprovedNotice(
                "a correction that names harmed people must also name, as "
                "corrects_notice_id, the approved notice on this card whose "
                "guidance harmed them: their apology is sealed against what "
                "was approved, and with no such notice it could never be "
                "sent. Nothing was recorded.")
        payload = {
            "corrects_event_id": canonical_event_id,
            "reason": reason,
            "harmed_recipients": harmed,
            "_actor": {"type": "human", "ref": actor_ref},
        }
        if canonical_notice_id is not None:
            payload["corrects_notice_id"] = canonical_notice_id
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) "
            "VALUES (%s, %s, 'correction.issued', %s, clock_timestamp())",
            (tenant_id, canonical_card_id, json.dumps(payload)))
    return bool(harmed)


def reopen_for_correction(conn, *, tenant_id: str, card_id: str,
                          actor_ref: str, reason: str) -> dict:
    """§5.9's reopen row (cures B-8), PERFORMED — the statespec's
    `reopen_for_correction`: `resolved` · `resolved_pending_proof` ·
    `closed_unverified` · `closed_not_campus` → `reopened_for_correction`,
    where *"a fresh notice lifecycle opens on the (frozen) sealed
    audience-of-record"*. Harm found after the card left `active` is
    confessed THROUGH this act (G-4: *"the machine must be able to run the
    confession then"*): a confession refuses a card off the live span by
    naming this act (`confession.py`), and on the reopened card it rides
    the frozen audience rather than seating a new one.

    A NAMED HUMAN's act with a reason, sealed `card.reopened` — the literal
    `REFINEMENT` maps the action to — in ONE transaction with the move,
    under the card lock taken first (U11f's order). The guard and the
    effect are the statespec's own; a card outside `REOPENABLE` is refused
    by name, and a card this tenant cannot see is a `LookupError` (the
    console's flat 404). Returns `{card_id, base, prior_terminal,
    reopened_by}`.

    ~~**NOT THROUGH `route/apply.py::commit_action`, and measured, not
    preferred:** that engine's UPDATE writes base/resolve/protect and never
    `prior_terminal`, so 0003's `prior_terminal_discipline` CHECK (I7)
    refuses its reopen outright — driven: `CheckViolation` with and without
    `expect_resolve=`. The move below writes exactly the two columns the
    effect changes, so `resolve` and `protect_complete` stay where 0003's
    I3 needs them for the return to `resolved`.~~ **THROUGH IT since R-1
    (2026-09-24, door 4471 A3):** the engine reads the real card under the
    lock, writes `base` and `prior_terminal` in one statement (I7 sees them
    move together), and writes `resolve` and `protect_complete` back as it
    read them, where 0003's I3 needs them for the return to `resolved`. Its
    refusal is turned into this act's own words below."""
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    _require_open_conn(conn, action="reopen_for_correction")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
        require_visible_single_line(
            actor_ref,
            empty_message="a reopen is a named human's act — never anonymous",
            field="actor_ref",
        )
        require_visible_single_line(
            reason,
            empty_message="a reopen states why a closed record is being reopened",
            field="reason",
        )
        canonical_card_id = _require_uuid(card_id, field="card_id")
        try:
            after = commit_action(
                conn, tenant_id, canonical_card_id, "reopen_for_correction",
                lambda before: {"prior_terminal": before.base.value,
                                "reason": reason.strip(),
                                "_actor": {"type": "human",
                                           "ref": actor_ref.strip()}})
        except ActionRefused as exc:
            if exc.state is None:
                raise LookupError(
                    f"no card {canonical_card_id!r} is readable in this tenant") from None
            raise ValueError(
                f"card {canonical_card_id!r} is {exc.state.base.value!r}: §5.9 reopens for "
                f"correction only from "
                f"{' · '.join(sorted(b.value for b in REOPENABLE))} (a "
                "merged card reopens through its survivor, never here)") from None
    return {"card_id": canonical_card_id, "base": after.base.value,
            "prior_terminal": after.prior_terminal.value,
            "reopened_by": actor_ref.strip()}


#: WHY A REOPENED CARD'S RETURN HOLDS — machine words, one per hold, carried
#: on the card's own read (`console/holds.py`, `GET /cards/{id}/holds`) with
#: ids and a count, never a person (U11i, door 4525 B1/B2; B3/A6/A10;
#: B4/A11).
#:   `reopen_not_sealed`  the reopen is staged, not yet in the chain;
#:   `correction_not_sealed` a harm correction is staged on this card and not
#:        yet in the chain — it has no event id until the fold (A6);
#:   `correction_unreadable` a correction on this card the record cannot read:
#:        QUARANTINED by the fold (never sealed, marked folded, and no act in
#:        this tree re-stages an event-shaped quarantine row — `intake/
#:        damper.py::readmit_quarantined` refuses them), or staged/sealed with
#:        a harmed list that is not a list (the fold checks no payload shape).
#:        Beside `never_sent`: only that owed re-staging act, or his ruling,
#:        clears it (A11);
#:   `awaiting_confession` a harm correction on this card — sealed before
#:        the reopen or after it (B3) — has no confession whose honest end
#:        is sealed; or, with no id, no confession has ended since the
#:        latest reopen at all;
#:   `last_inch_open`     harmed people unreached, a last-inch task open;
#:   `never_sent`         harmed people whose confession row was withdrawn
#:        unsent at its end, and no last-inch task — ~~what they are owed is
#:        the founder's question (ruling 100), so the return only HOLDS~~
#:        (corrected 2026-11-04: ruling 100 is the delegation boundary; the
#:        authority is ruling 183 and the settlement's row. The next sweep
#:        tasks a person whose resend the end withdrew, or whose other leg
#:        closed; the return HOLDS on a person with no send attempt on any
#:        leg and no suppression that survives, that row's first half, which
#:        is not built);
#:   `no_last_inch`       harmed people unreached whom NOTHING in the machine
#:        will ever task: every row withdrawn by their own
#:        `declaration_revoked`, or no delivery row at all (A10). Beside
#:        `never_sent`: no act in this tree clears it — only ~~his ruling on
#:        what they are owed~~ the unit that ruling 183 names (corrected
#:        2026-11-04), or a later act that puts them back on the ladder;
#:   `unreached`          harmed people unreached ~~with a channel still live~~
#:        and no task yet — the clock or the machine IS still running, and
#:        the last-inch sweep opens their task when it runs out;
#:        (corrected 2026-11-04: nothing withdrawn, and either that, or a
#:        channel already closed that the following beat tasks: an ambiguous
#:        row on an ended confession closes at the end,
#:        `restore_reach.py::_ENDED_UNKNOWN`);
#:   `reach_unreadable`   the confession's sealed harmed set cannot be read;
#:   `returns_to_triage`  (J-1.outsider, ruling 117; door 4611 A10) the card
#:        was reopened from `closed_not_campus` and no notice on it was ever
#:        dispatched (`BACK_TO_TRIAGE`): no confession is owed through it and
#:        it never returns to its terminal — the terminal organ's next beat
#:        whose export verifies sends it back to `triaged`
#:        (`worker.py::_verdict_errors`). The ONLY word such a card carries.
#: The reach words (`last_inch_open` … `reach_unreadable`) are read over EVERY
#: confession on the card whose honest end is sealed, in any stretch (B4).
RETURN_HOLDS = ("reopen_not_sealed", "correction_not_sealed",
                "correction_unreadable", "awaiting_confession",
                "last_inch_open", "never_sent", "no_last_inch", "unreached",
                "reach_unreadable", "returns_to_triage")

#: A notice DISPATCHED to its audience: every state the model reaches only
#: through `notice_dispatch` (including ~~a non-serving~~ **the clock's**
#: expiry before activation, which serves since #483's design A). This means
#: dispatch began, never that reach was proven.
#: **A CONFESSION THAT EXPIRED BEFORE ITS DISPATCH FINISHED HAS ENDED
#: (#483).** `dispatch_expired` seals `notice.expired` on the clock a human
#: set, so `correction_holds` below counts it as an end like any other: its
#: correction is confessed (`confession.py` refuses a second confession of
#: it), and the return holds on each harmed PERSON through
#: `confession_told_first` until they are reached or a named human walks
#: their last inch. Reading only `notice_resolved`/`expired` as an end would
#: hold the correction `awaiting_confession` with no confession possible.
DISPATCHED = sorted(n.value for n in (
    Notice.DISPATCHING, Notice.NOTICE_ACTIVE, Notice.NOTICE_RESOLVED,
    Notice.EXPIRED, Notice.DISPATCH_EXPIRED))

#: G-4'S REPORTER-FACING BRANCH (J-1.outsider, ruling 117), over card alias
#: `c`, ONE spelling for the organ that performs it
#: (`worker.py::_verdict_errors`) and the card's own read
#: (`correction_holds`), so the screen and the store cannot describe one
#: card two ways: reopened from `closed_not_campus`, and no notice on the
#: card ever dispatched — Guard note G-4's decidable predicate, "a
#: dispatched audience-of-record exists", negated. Parameter: `DISPATCHED`.
BACK_TO_TRIAGE = (
    "c.prior_terminal = 'closed_not_campus' AND NOT EXISTS "
    "(SELECT 1 FROM spine.notices n WHERE n.tenant_id = c.tenant_id "
    "AND n.card_id = c.card_id AND n.state = ANY(%s))")
_BACK_TO_TRIAGE_NAMED = BACK_TO_TRIAGE.replace(
    "ANY(%s)", "ANY(%(dispatched)s::text[])")


def correction_holds(conn, *, tenant_id: str,
                     card_id: str) -> tuple[list[str], list[dict]]:
    """For a card reopened for correction: the sealed corrections it would
    return from, and EVERYTHING that still holds that return. The card may
    return exactly when the second list is empty (U11i; door 4525 B1/B2).

    ONE READ FOR BOTH SIDES: the terminal organ decides with it
    (`worker.py::_corrected`) and the card's read shows it
    (`console/holds.py`), so the screen and the store cannot describe one
    card two ways.

    **CANON'S WHOLE CONDITION** (ARCHITECTURE.md:1443): *"every
    correction-notice terminal + confession-ordering guard satisfied"*:
      * ~~every harm correction sealed in that stretch~~ **EVERY harm
        correction on the card, sealed before the latest reopen or after it
        (door 4525 B3: the one sealed on the terminal card is canon's own
        trigger for the reopen, ARCHITECTURE.md:1442)**, has a confession
        whose honest end (`notice.resolved` by a named human, or
        `notice.expired` on the clock a human set) is sealed — 0087's one
        confession per correction settles what "confessed" means across
        stretches — and at least one confession ended since the LATEST
        `card.reopened` (a reopen nobody has confessed on does not return;
        F1b);
      * **a harm correction STAGED and not yet folded holds too (door 4525
        A6):** `issue_correction` only stages, the chain organ folds before
        this is read, and a correction posted inside that window would
        otherwise let the card return in the very beat whose chain then
        carries it before the return. It holds as `correction_not_sealed`
        (no event id exists until the fold). A re-read under the card lock
        would NOT close this — the correction takes no card lock and the
        read is of folded events — so the staged row is read here, in the
        one function both sides use. A correction staged AFTER this read is
        a correction on a card that has returned: its confession is refused
        off the live span and routes to a reopen, where this rule holds it;
      * for every confession that ended in the stretch, each HARMED person
        of its sealed set (`confession_reach`, the approval's own snapshot,
        never the delivery rows) is reached at gateway-accepted-or-better,
        or a last-inch task for them on that notice was resolved by a named
        human (0095's CHECK: `resolved_at` implies a non-blank
        `resolved_by`) — the guard's terminal, ARCHITECTURE.md:1125-1130:
        *"the human accepting IS the terminal"*. ANY resolved task closes
        it, not EVERY task: measured while driving this, the last-inch
        ~~sweep re-opens a task for the same person on the next beat after a
        human resolves one (`restore_reach.py`'s `ON CONFLICT` guards only
        OPEN tasks, and an ended confession's failed row still derives as
        unreached), so "every task resolved" would hold such a card forever.~~
        *(Corrected 2026-11-04: since 2026-09-28 the sweep opens none after a
        resolve, `open_restore_reach_tasks`; the bar stands for the historical
        duplicates that function names.)*
        **The bar is RESOLVED by a name, stronger than canon's "accepts"
        the last-inch task**: this tree records no acceptance, only the
        resolve. An engineering reading, recorded for the hand as a
        presumed ruling, never a claim that canon says it.
    ~~A person withdrawn unsent at the confession's end has no task
    (`restore_reach.py`'s `_ENDING_MARKS`), and what they are promised is
    the founder's question (ruling 100 of 2026-09-25): the return HOLDS on
    them, `never_sent`, and decides nothing more.~~ *(Corrected 2026-11-04.
    A person withdrawn at the end whose resend seal stands, or whose other
    leg closed, gets a task at the following beat (`restore_reach.py`,
    `_ENDED_UNKNOWN` and `_ENDED_STOPPED`) and read `last_inch_open`. One with
    no send attempt on any leg and no suppression that survives has no task:
    ruling 183 and the settlement's row say a unit owes them one, it is not
    built, and the return HOLDS on them, `never_sent`.)* A harmed set the record
    cannot read holds too: an empty confession is never a complete one.

    **EVERY STRETCH-BOUND READ, NAMED (door 4525's second re-check; the
    hand's ask).** `reopened` feeds ONE query, `ended`, and three reads:
      * the reach guard — ~~over the confessions ended since the reopen~~
        **over EVERY confession on the card whose honest end is sealed, in
        any stretch (B4), tied to a sealed correction or not (E-d)**:
        canon's guard is per harm correction and per
        harmed person, and a confession that ended while the card was
        active, or in an earlier stretch, still owes its people. The card's
        first terminal never read reach (outside this unit);
      * F1b's "at least one confession ended since the latest reopen" —
        STRETCH-BOUND BY CANON'S OWN ROW: the reopen exists for a correction
        (ARCHITECTURE.md:1442) and the return is that correction completing
        (:1443). It is load-bearing where `named` is empty: the common order
        is reopen FIRST, then the correction, and without it the next beat
        would return the card before the correction is sealed. Its cost,
        named: a reopen with nothing new to confess never returns HERE (a
        reopened `closed_not_campus` card that never dispatched goes back
        to triage instead, `worker.py::_verdict_errors`, J-1.outsider);
      * `from_correction` — STRETCH-BOUND: the sealed word names what THIS
        return returns FROM, the corrections whose confession ended in this
        reopened stretch. An earlier confession whose reach now GUARDS the
        return is already on the chain with its own ends; naming it would
        claim this reopen corrected it.
    And ONE rule for what the record cannot read (A11, A11b): a correction
    quarantined by the fold, or carrying a harmed list that is not a list,
    holds as `correction_unreadable` — never a silent pass, never a raise.

    ponytail: one `confession_reach` per confession that ever ended on the
    card, per reopened card, per beat — a handful of rows at T0; a
    per-notice reach column lands if a campus ever carries many."""
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canonical_card_id = _require_uuid(card_id, field="card_id")
            # G-4's `BACK_TO_TRIAGE`, the latest sealed `card.reopened` seq,
            # any staged/unreconciled-quarantined Stretch-2 `card.reopened`,
            # every confession whose honest end is sealed (verified across
            # mutable `n.harm_correction`, `n.correction_event_id`, and
            # immutable `approvals -> impact_snapshots` lineage), AND every
            # unconfessed sealed/staged/quarantined harm correction — ALL
            # evaluated under ONE PostgreSQL MVCC snapshot (#3232).
            (
                named,
                staged,
                quarantined,
                ended,
                reopen_status,
                reopened,
            ) = _read_correction_snapshot(
                cur, tenant_id, canonical_card_id,
                ended_mode="reopened")
        if reopen_status == "back_to_triage":
            return [], [_hold(None, None, "returns_to_triage", 0)]
        if reopen_status != "reopened" or reopened is None:
            return [], [_hold(None, None, "reopen_not_sealed", 0)]
        holds = _unconfessed_holds(named, staged, quarantined)
        since = [(notice, correction) for notice, correction, seq in ended
                 if seq > reopened and correction is not None]
        if not since and not holds:
            holds.append(_hold(None, None, "awaiting_confession", 0))
        holds += _reach_holds(
            conn, tenant_id,
            [(notice, correction) for notice, correction, _seq in ended])
        return list(dict.fromkeys(c for _n, c in since)), holds


def _read_correction_snapshot(
    cur, tenant_id: str, canonical_card_id: str, *, ended_mode: str,
) -> tuple[
    list[tuple[str, int, str | None]],
    list[int],
    int,
    list[tuple],
    str | None,
    int | None,
]:
    """Read unconfessed sealed, staged, and unreconciled quarantined
    `correction.issued` rows — PLUS ended confession notices when `ended_mode`
    is `'active'` or `'reopened'`, AND `BACK_TO_TRIAGE` + sealed/staged/
    quarantined `card.reopened` state when `ended_mode == 'reopened'` — in ONE
    single CTE SQL statement so PostgreSQL evaluates `spine.cards`,
    `spine.events`, `spine.event_staging`, `spine.staging_quarantine`, and
    `spine.notices` against ONE consistent MVCC snapshot even under
    `READ COMMITTED` (#3232)."""
    approval_lineage_join = (
        "LEFT JOIN spine.approvals ap "
        "  ON ap.tenant_id = n.tenant_id "
        " AND ap.approval_id = n.approval_id "
        " AND ap.card_id = n.card_id "
        " AND NOT (COALESCE(ap.artifact, '{}'::jsonb) ? 'ride_back') "
        "LEFT JOIN spine.impact_snapshots s "
        "  ON s.tenant_id = n.tenant_id "
        " AND s.card_id = n.card_id "
        " AND s.snapshot_id = (CASE WHEN btrim(ap.artifact->>'snapshot_id', E' \\t\\r\\n') "
        f"~* '{_UUID_REGEX}' THEN btrim(ap.artifact->>'snapshot_id', E' \\t\\r\\n')::uuid END) "
    )
    ctes: list[str] = []
    unions: list[str] = []
    params: dict[str, object] = {
        "tenant_id": tenant_id,
        "card_id": canonical_card_id,
        "card_id_text": canonical_card_id,
    }
    if ended_mode == "reopened":
        params["dispatched"] = DISPATCHED
        ctes.append(
            "back_to_triage AS ("
            "  SELECT EXISTS ("
            "    SELECT 1 FROM spine.cards c "
            "    WHERE c.tenant_id = %(tenant_id)s::uuid "
            "      AND c.card_id = %(card_id)s::uuid "
            "      AND c.base = 'reopened_for_correction' "
            "      AND " + _BACK_TO_TRIAGE_NAMED +
            "  ) AS is_back_to_triage"
            ")"
        )
        ctes.append(
            "reopen_state AS ("
            "  SELECT "
            "    (SELECT max(e.seq) FROM spine.events e "
            "      WHERE e.tenant_id = %(tenant_id)s::uuid "
            "        AND e.card_id = %(card_id)s::uuid "
            "        AND e.literal = 'card.reopened') AS max_reopened_seq, "
            "    EXISTS (SELECT 1 FROM spine.event_staging s "
            "      WHERE s.tenant_id = %(tenant_id)s::uuid "
            "        AND s.card_id = %(card_id)s::uuid "
            "        AND s.literal = 'card.reopened' "
            "        AND NOT s.folded) AS staged_reopen, "
            "    EXISTS (SELECT 1 FROM spine.staging_quarantine q "
            "      WHERE q.tenant_id = %(tenant_id)s::uuid "
            "        AND q.staging_row->>'card_id' = %(card_id_text)s::text "
            "        AND q.staging_row->>'literal' = 'card.reopened' "
            "        AND q.reconciled_at IS NULL) AS quarantined_reopen"
            ")"
        )
        unions.append(
            "SELECT 'reopen_meta'::text AS kind, "
            "  CASE WHEN bt.is_back_to_triage THEN 'back_to_triage' "
            "       WHEN rs.staged_reopen OR rs.quarantined_reopen THEN 'reopen_not_sealed' "
            "       WHEN rs.max_reopened_seq IS NULL THEN 'reopen_not_sealed' "
            "       ELSE 'reopened' END AS event_id, "
            "  COALESCE(rs.max_reopened_seq, -1)::bigint AS people, "
            "  NULL::text AS notice_id, "
            "  CASE WHEN rs.staged_reopen OR rs.quarantined_reopen THEN 1 ELSE 0 END::bigint AS ord_int, "
            "  NULL::timestamptz AS ord_ts, NULL::uuid AS ord_uuid, 0 AS section_ord "
            "FROM back_to_triage bt CROSS JOIN reopen_state rs"
        )
    ctes.extend([
        # every harm correction on the card with no confession whose honest
        # end is sealed — in ANY stretch (B3). The harmed list's length is
        # TOTAL (-1 where it is not a list): `jsonb_array_length` RAISES on a
        # scalar, and one doctored row then took the terminal organ down for
        # the whole campus every beat (door 4525 A11b).
        "sealed_unconfessed AS ("
        "  SELECT e.event_id::text AS event_id, "
        "    CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') = 'array' "
        "      THEN jsonb_array_length(e.payload->'harmed_recipients') "
        "      ELSE -1 END AS people, "
        "    (SELECT n.notice_id::text FROM spine.notices n "
        "      WHERE n.tenant_id = %(tenant_id)s::uuid AND n.card_id = e.card_id "
        "      AND n.correction_event_id = e.event_id "
        "      ORDER BY n.created_at DESC LIMIT 1) AS notice_id, "
        "    e.seq AS ord_seq "
        "  FROM spine.events e "
        "  WHERE e.tenant_id = %(tenant_id)s::uuid AND e.card_id = %(card_id)s::uuid "
        "    AND e.literal = 'correction.issued' "
        "    AND CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') = 'array' "
        "      THEN jsonb_array_length(e.payload->'harmed_recipients') > 0 "
        "      ELSE true END "
        "    AND NOT EXISTS (SELECT 1 FROM spine.notices n "
        "      JOIN spine.events x ON x.tenant_id = %(tenant_id)s::uuid "
        "      AND x.card_id = n.card_id "
        "      AND x.literal IN ('notice.resolved', 'notice.expired') "
        "      AND x.payload->>'notice_id' = n.notice_id::text "
        "      WHERE n.tenant_id = %(tenant_id)s::uuid AND n.card_id = e.card_id "
        "      AND n.harm_correction AND n.correction_event_id = e.event_id)"
        ")",
        # …every one STAGED here and not yet in the chain (A6)…
        "staged_unconfessed AS ("
        "  SELECT CASE WHEN jsonb_typeof(payload->'harmed_recipients') = 'array' "
        "      THEN jsonb_array_length(payload->'harmed_recipients') "
        "      ELSE -1 END AS people, "
        "    created_at, staging_seq "
        "  FROM spine.event_staging "
        "  WHERE tenant_id = %(tenant_id)s::uuid AND card_id = %(card_id)s::uuid "
        "    AND literal = 'correction.issued' AND NOT folded "
        "    AND CASE WHEN jsonb_typeof(payload->'harmed_recipients') = 'array' "
        "      THEN jsonb_array_length(payload->'harmed_recipients') > 0 "
        "      ELSE true END"
        ")",
        # …and every one the fold QUARANTINED, unreconciled (A11)
        "quarantined_unconfessed AS ("
        "  SELECT count(*)::bigint AS cnt "
        "  FROM spine.staging_quarantine "
        "  WHERE tenant_id = %(tenant_id)s::uuid "
        "    AND staging_row->>'card_id' = %(card_id_text)s::text "
        "    AND staging_row->>'literal' = 'correction.issued' "
        "    AND CASE WHEN jsonb_typeof(staging_row->'payload'->'harmed_recipients') = 'array' "
        "      THEN jsonb_array_length(staging_row->'payload'->'harmed_recipients') > 0 "
        "      ELSE true END "
        "    AND reconciled_at IS NULL"
        ")",
    ])
    unions.extend([
        "SELECT 'sealed'::text AS kind, event_id, people::bigint AS people, "
        "  notice_id, ord_seq::bigint AS ord_int, "
        "  NULL::timestamptz AS ord_ts, NULL::uuid AS ord_uuid, 1 AS section_ord "
        "FROM sealed_unconfessed",
        "SELECT 'staged'::text AS kind, NULL::text AS event_id, people::bigint AS people, "
        "  NULL::text AS notice_id, staging_seq::bigint AS ord_int, "
        "  created_at AS ord_ts, NULL::uuid AS ord_uuid, 2 AS section_ord "
        "FROM staged_unconfessed",
        "SELECT 'quarantined'::text AS kind, NULL::text AS event_id, cnt::bigint AS people, "
        "  NULL::text AS notice_id, 0::bigint AS ord_int, "
        "  NULL::timestamptz AS ord_ts, NULL::uuid AS ord_uuid, 3 AS section_ord "
        "FROM quarantined_unconfessed",
    ])
    if ended_mode == "active":
        ctes.append(
            (
                "ended_confessions AS ("
                "  SELECT n.notice_id::text AS notice_id, "
                "    n.correction_event_id::text AS correction_event_id, "
                "    n.created_at, n.notice_id AS ord_notice_id "
                "  FROM spine.notices n "
                "  __APPROVAL_LINEAGE_JOIN__ "
                "  WHERE n.tenant_id = %(tenant_id)s::uuid AND n.card_id = %(card_id)s::uuid "
                "    AND (n.harm_correction "
                "         OR n.correction_event_id IS NOT NULL "
                "         OR COALESCE(s.harm_correction, FALSE)) "
                "    AND (n.state IN ('notice_resolved', 'expired', 'dispatch_expired') "
                "      OR EXISTS (SELECT 1 FROM spine.events e "
                "        WHERE e.tenant_id = n.tenant_id AND e.card_id = n.card_id "
                "        AND e.literal IN ('notice.resolved', 'notice.expired') "
                "        AND e.payload->>'notice_id' = n.notice_id::text))"
                ")"
            ).replace("__APPROVAL_LINEAGE_JOIN__", approval_lineage_join)
        )
        unions.append(
            "SELECT 'ended'::text AS kind, correction_event_id AS event_id, 0::bigint AS people, "
            "  notice_id, 0::bigint AS ord_int, "
            "  created_at AS ord_ts, ord_notice_id AS ord_uuid, 4 AS section_ord "
            "FROM ended_confessions"
        )
    elif ended_mode == "reopened":
        ctes.append(
            (
                "ended_confessions AS ("
                "  SELECT n.notice_id::text AS notice_id, "
                "    n.correction_event_id::text AS correction_event_id, "
                "    e.seq AS ord_seq "
                "  FROM spine.notices n "
                "  JOIN spine.events e "
                "    ON e.tenant_id = n.tenant_id AND e.card_id = n.card_id "
                "   AND e.literal IN ('notice.resolved', 'notice.expired') "
                "   AND e.payload->>'notice_id' = n.notice_id::text "
                "  __APPROVAL_LINEAGE_JOIN__ "
                "  WHERE n.tenant_id = %(tenant_id)s::uuid AND n.card_id = %(card_id)s::uuid "
                "    AND (n.harm_correction "
                "         OR n.correction_event_id IS NOT NULL "
                "         OR COALESCE(s.harm_correction, FALSE))"
                ")"
            ).replace("__APPROVAL_LINEAGE_JOIN__", approval_lineage_join)
        )
        unions.append(
            "SELECT 'ended'::text AS kind, correction_event_id AS event_id, 0::bigint AS people, "
            "  notice_id, ord_seq::bigint AS ord_int, "
            "  NULL::timestamptz AS ord_ts, NULL::uuid AS ord_uuid, 4 AS section_ord "
            "FROM ended_confessions"
        )
    elif ended_mode != "none":
        raise ValueError(f"unsupported ended_mode {_safe_label(ended_mode)}")

    sql = (
        "WITH " + ", ".join(ctes) + " "
        "SELECT kind, event_id, people, notice_id, ord_int "
        "FROM (" + " UNION ALL ".join(unions) + ") combined "
        "ORDER BY section_ord, ord_ts NULLS LAST, ord_int, ord_uuid NULLS LAST"
    )
    cur.execute(sql, params)
    named: list[tuple[str, int, str | None]] = []
    staged: list[int] = []
    quarantined = 0
    ended: list[tuple] = []
    reopen_status: str | None = None
    reopened_seq: int | None = None
    for kind, event_id, people, notice_id, ord_int in cur.fetchall():
        if kind == "reopen_meta":
            reopen_status = event_id
            reopened_seq = int(people) if int(people) >= 0 else None
        elif kind == "sealed":
            named.append((event_id, int(people), notice_id))
        elif kind == "staged":
            staged.append(int(people))
        elif kind == "quarantined":
            quarantined = int(people)
        elif kind == "ended":
            if ended_mode == "reopened":
                ended.append((notice_id, event_id, int(ord_int)))
            else:
                ended.append((notice_id, event_id))
    return named, staged, quarantined, ended, reopen_status, reopened_seq


def _read_unconfessed_corrections(
    cur, tenant_id: str, canonical_card_id: str,
) -> tuple[list[tuple[str, int, str | None]], list[int], int]:
    """Read unconfessed sealed, staged, and unreconciled quarantined
    `correction.issued` rows with non-empty (or unreadable non-array)
    `harmed_recipients` on one card under ONE PostgreSQL MVCC snapshot."""
    named, staged, quarantined, _ended, _rs, _rseq = _read_correction_snapshot(
        cur, tenant_id, canonical_card_id, ended_mode="none")
    return named, staged, quarantined


def _unconfessed_holds(
    named: list[tuple[str, int, str | None]],
    staged: list[int],
    quarantined: int,
) -> list[dict]:
    holds = [_hold(None, None, "correction_not_sealed", n) if n > 0
             else _hold(None, None, "correction_unreadable", 0)
             for n in staged]
    holds += [_hold(None, None, "correction_unreadable", 0)] * quarantined
    holds += [_hold(correction, notice, "awaiting_confession", n) if n > 0
              else _hold(correction, notice, "correction_unreadable", 0)
              for correction, n, notice in named]
    return holds


def _reach_holds(
    conn, tenant_id: str, ended: list[tuple[str, str | None]],
) -> list[dict]:
    holds: list[dict] = []
    for notice, correction in ended:
        # HR-2's one law (the settlement's row `PR-194` and ruling 216;
        # the bare "194" here corrected 2026-11-04): the guard's per-person
        # terminal, read from the shared predicate, never a second copy
        holding = confession_told_first(conn, tenant_id=tenant_id,
                                        notice_id=notice)["holding"]
        holds += [_hold(correction, notice, reason, n)
                  for reason, n in holding.items()]
    return holds


def active_correction_holds(conn, *, tenant_id: str,
                            card_id: str) -> list[dict]:
    """For a non-reopened card (`active`, `resolved_pending_proof`, etc.):
    everything on the harm-correction / HR-2 track that holds the card from
    closing (#2849):
      * any unconfessed `correction.issued` naming `harmed_recipients` (or
        carrying an unreadable non-array list) — sealed in `spine.events`,
        staged in `spine.event_staging`, or unreconciled in
        `spine.staging_quarantine`; AND
      * any ended `harm_correction` confession notice (`notice_resolved`,
        `expired`, `dispatch_expired`, or carrying a sealed `notice.resolved` /
        `notice.expired` event) whose harmed recipients are not all told first
        under HR-2 (`confession_told_first`).

    ONE READ FOR BOTH SIDES: `worker.py::_terminal` enforces this under lock
    (`belt=`) for `resolve_pending_proof`, `seal_proof`, and `close_unverified`,
    and `console/holds.py::read_holds` surfaces it on `CardHolds.correction_holds`.
    """
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    with _read_only_tx_if_idle(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canonical_card_id = _require_uuid(card_id, field="card_id")
            named, staged, quarantined, ended, _rs, _rseq = _read_correction_snapshot(
                cur, tenant_id, canonical_card_id, ended_mode="active")
        holds = _unconfessed_holds(named, staged, quarantined)
        holds += _reach_holds(conn, tenant_id, ended)
        return holds


def _hold(correction, notice, reason, people) -> dict:
    return {"correction_event_id": correction, "notice_id": notice,
            "reason": reason, "people": people}

