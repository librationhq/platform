"""§5.7's AUTHORIZATION EPOCH — lock 3's one buildable leg.

§5.7, and it states its own reason: *"cures FX-4 — the founder lane's
TOCTOU: a worker paused after its final preflight check, its approval
revoked or the freeze engaged, resumes and still calls the provider —
**checks without a fence are a race, not a lock**"*. So: *"every outbox
claim pins the authorization epoch at claim time — approval row +
version, kill-switch/send-freeze state version, policy-cap version,
graph release — and the provider call is lawful only while that epoch
is CURRENT … a stale-epoch claimant **fails closed back to
re-validation before the wire** (compare-and-proceed inside the claim,
not check-then-hope before it)."*

**⚠ LOCK 3 IS NOT COMPLETE, AND THIS MODULE IS NOT IT.** §5.6.3 names
FOUR re-verifications — **approval, POLICY FLOORS, blast-radius caps,
the kill switch** — and *then*, as a separate clause, the SEC-17
render-hash recheck. **An earlier version of this list substituted
SEC-17 for POLICY FLOORS and so dropped policy floors entirely** — a
door counted it. Of the five obligations:

  * **SEC-17 — BLOCKED ONLY IN ITS CONTENT TERM; the earlier
    concession was TOO WIDE.** The column is absent and a notice has no
    CONTENT, so the check as WORDED is unbuildable. **But the artifact
    §5.6 defines and this repo already seals carries no content term at
    all** — count, criteria version, criteria trace, sample,
    suppression, k — and every one recomputes today over storage
    `record_approval` populates. **Declaring the whole recheck blocked
    is what left the audience-swap hole open.** The fence now enforces
    snapshot IDENTITY, which is a PROXY: it covers every artifact term
    derived from the snapshot, because snapshots are immutable. **It
    does NOT cover `K_THRESHOLD`** — a door recomputed the artifact at
    k=50 against a seal made at k=5 and the fence still authorized.
    §5.6 names that class (W3-5). The audience is unaffected — only the
    evidence view the approver was shown would differ — and closing it
    is the one equality this sentence already describes.
  * **POLICY FLOORS — NEITHER BUILT NOR PREVIOUSLY DECLARED.** The
    word appears nowhere in this module or its tests. **A list of what
    is missing that is itself missing an item is the same defect one
    layer out**, so it is named here now.
  * **the kill switch** (tenant + global send-freeze) — no storage.
  * **blast-radius caps** — no storage, and E9.2's cap has **no ratified
    value**; §7d row 6 is §5.5's magnitude guard and row 7 is B-5's
    envelope, and neither is this. Filed as **Q-22**, because that
    number says how many people one named human's signature may reach
    before a second is required. Inventing it would be fabricating a
    floor.

**AND TWO MORE OF §5.7's OWN PARAGRAPH ARE UNBUILT, NEITHER PREVIOUSLY
DECLARED — a door found them in the sentence this module quotes.** It
says *"an expired claim returns to the queue, a repeatedly-failing item
dead-letters VISIBLY on the §8.1 page list, never silently."*

  * **NO REAPER.** `claim_for_send` only accepts a `pending` row, so a
    claim whose lease expired sits in `claimed` forever — no code in
    this repo returns it to the queue. The fence now REFUSES an expired
    claim (§5.7's "with expiry" was decorative before), which turns a
    wrong send into a stuck one; **a stuck notification is still a
    notification that silently never goes out**, and §5.6a is explicit
    that *"an indefinite visible hold is a drop with a dashboard entry,
    and this machine does not take that trade for anyone."*
  * **NO DEAD-LETTER.** `attempt_count` increments and ~~nothing ever
    writes `dead_letter` or `dead_lettered_at`~~ **nothing dead-letters a
    FAILING item (2026-09-26, ruling 118: the one writer of `dead_letter`
    is `lifecycle.py::complete_recalls`, and only for a pending item whose
    notice's approval a human superseded — an item this fence would refuse
    forever)**. A door drove six
    fail-closed cycles and watched the counter climb with no ceiling
    and no page.

Both are mechanism, not ratified values, so they are mine to build —
they are named here rather than built because they belong with the
§8.1 page surface, ~~which does not exist either~~ — which exists since
2026-08-28 for its RULED triggers (the page lane, the seam: open
escalation tasks and fold quarantines); these dead-letter and
retry-ceiling alarms are not among them, and wiring them is that
surface's own future arc, not a default.

**⚠ A FORK THAT LOOKED OPEN AND IS ALREADY SETTLED BY §5.7 ITSELF.**
§5.7 also carries an ATOMICITY LAW — *"a domain-state mutation and its
proof-event staging row commit in ONE PostgreSQL transaction"* — and a
real dispatch worker will want to seal `notice.dispatched` with the
`executed` transition. This module now REFUSES to run inside a caller's
transaction, because its fail-closed release must be durable
independently of the caller. **But it cannot, and the law says so
three paragraphs later.** §5.7's provider-boundary rule states that a
worker crashing *"between provider-accept and record"* leaves the
projection `outcome_ambiguous` — **a sentence that only means anything
if a crash schedule can separate the provider call from the record.**
So the architecture has ALREADY ruled that authorization and the
domain/proof write are different transactions, with the wire between
them. The lawful worker is: `proceed_to_wire` with nothing open → the
wire → *then* its own transaction for `notice → dispatching`,
`notice.dispatched`, and the delivery projections. **`proceed_to_wire`
is never inside the atomicity-law transaction, so this contract refuses
no lawful caller and there is no split to build.**

A door demanded that split, then withdrew the demand on this evidence.
It is recorded as a RULING WITH ITS CITATION rather than a standing
question, because **a fork left named is a debt that quietly never gets
paid, and this one was decided before it was raised.**

**⚠ THREE MORE THINGS THIS MODULE DOES NOT DO, each measured by a door:**
  * **A LAWFUL WITHIN-BAND RECOMPUTE IS NOW A PERMANENT, SILENT
    UNDELIVERABLE.** §5.6: *"growth within the band rides the standing
    approval"* (+10% or +20 members — a seed stated in the law itself,
    so Q-22's "no ratified value" does not cover it). This fence
    refuses ANY new assessment, so a within-band recompute fails closed
    forever: `signed_snapshot_id` is immutable and newest only moves
    forward. (`reassess.py` now DOES return an invalidated/re-touched
    notice to `pending_approval` — Q-19 — but a RIDING recompute keeps
    the approval while its own fresh seal still bricks this leg, so the
    ride is RECORD-ONLY at the wire until this fence learns the band:
    a signed→newest link through an unratified within-band
    `impact_deltas('reassessed','addition')` row. That band-aware leg
    lands with G-21, founder's eyes first — and it must NOT trust the
    count-based rows blindly: netting churn records replacements as
    "addition" (Q-19 door F4), which is P0 the day a fence believes it.)
    **The direction is right — refusing beats sending over an audience
    no human blessed — but the silence is not.**
  * **A NOTICE PAST `approved` CAN NEVER BE WORKED.** The fence requires
    `n.state = 'approved'`, so `dispatching` and `notice_active` are
    permanently unworkable — and §5.6's `harm_correction` re-notify,
    the one the law says must never wait, lands on exactly such a
    notice. Latent (nothing advances notice state yet), and **its
    weight GREW with this commit**, which is why it is named here
    rather than on a docket line.
  * **THE ARTIFACT CHANGE IS A COMPATIBILITY BREAK.** `approvals` is
    INSERT-only, so an approval sealed before `snapshot_id` entered the
    artifact has none, and every send bound to it refuses forever.
    Fail-closed, harmless at T0 with no persisted data — but a module
    whose discipline is declaring should declare it.

What IS buildable now is the epoch, because `0002` already carries its
state. **Nothing here sends: there is no provider, and `proceed_to_wire`
authorizes a call it does not make.**
"""
from __future__ import annotations

from collections import UserString
from collections.abc import Mapping
import json
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Iterable

import psycopg

from packages.spine import dual_control as _dual_control
from packages.spine import roles as _roles
from packages.spine.notify.aggregate_cap import (
    AggregateCapExceeded,
    EpochStale,
    ThawGrant,
    _OUTBOX_NOTICE_UUID,
    _SNAPSHOT_UUID,
    _canonical_uuid,
    _collect_members,
    _require_aware_utc,
    _require_exact_bool,
    _validate_lease_id,
    canonical_notice_id,
    check_windowed_aggregate_cap,
    clear_notice_thaw as _clear_notice_thaw_cur,
    effective_window_clock,
    is_two_human_approval,
    lock_tenant_aggregate_cap,
    parse_cap_policy,
    read_cap_policy,
    renew_notice_thaw_cur,
    should_stamp_aggregate_cap_hold,
    stamp_aggregate_cap_hold,
    stamp_notice_thaw,
)
from packages.spine.statespec.model import NOTICE_TERMINAL
from packages.spine.tenancy import assert_session_tenant

_PG_UUID_RE = re.compile(
    r"(?:\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}"
    r"|\{[0-9a-fA-F]{32}\}"
    r"|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
    r"|[0-9a-fA-F]{32})"
)

_MAX_PG_TZ_OFFSET = timedelta(hours=15, minutes=59)


def _canonical_pg_uuid(
    value: object, *, field: str, allow_space_pad: bool = False
) -> str:
    """Validate a caller-supplied PostgreSQL UUID (`exact str` or `exact uuid.UUID`)
    and return a fresh exact lowercase hyphenated RFC-4122 `str` without ever
    invoking `repr()` or `str()` on untrusted inputs (#3244, #3248).

    When `allow_space_pad=True`, leading/trailing ASCII space `' '` (`0x20`) is
    stripped to preserve PostgreSQL `uuid_in` braced/space-padded parity on
    `notice_id` (`test_braced_whitespace_uuid_parity_and_urn_uuid_refused`),
    while tabs, newlines, control/non-ASCII whitespace, `urn:uuid:`, `uuid:`,
    unbalanced braces, misplaced hyphens, and subclasses remain rejected."""
    if type(value) is uuid.UUID:
        try:
            raw_int = value.int
        except (AttributeError, TypeError, ValueError):
            raise ValueError(f"{field} must be a valid UUID") from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(f"{field} must be a valid UUID")
        return str(uuid.UUID(int=raw_int))
    if type(value) is not str:
        raise ValueError(f"{field} must be a valid UUID")
    candidate = value.strip(" ") if allow_space_pad else value
    if _PG_UUID_RE.fullmatch(candidate) is None:
        raise ValueError(f"{field} must be a valid UUID")
    return str(uuid.UUID(candidate))


def _validate_exact_utc_datetime(clock: object, *, label: str = "clock") -> datetime:
    """Validate an exact timezone-aware `datetime` with a single `utcoffset()`
    call, PG `±15:59` offset bounds, and fresh plain UTC `datetime`
    materialization (#3246)."""
    if type(clock) is not datetime or clock.tzinfo is None:
        raise ValueError(f"{label} must be an exact timezone-aware datetime")
    try:
        offset = clock.utcoffset()
    except (OverflowError, TypeError, ValueError):
        raise ValueError(f"{label} must be an exact timezone-aware datetime") from None
    if (
        type(offset) is not timedelta
        or offset < -_MAX_PG_TZ_OFFSET
        or offset > _MAX_PG_TZ_OFFSET
    ):
        raise ValueError(f"{label} must carry a valid UTC offset within +-15:59")
    try:
        naive_utc = (
            datetime(
                clock.year,
                clock.month,
                clock.day,
                clock.hour,
                clock.minute,
                clock.second,
                clock.microsecond,
            )
            - offset
        )
    except OverflowError:
        raise ValueError(f"{label} exceeds UTC datetime bounds") from None
    return datetime(
        naive_utc.year,
        naive_utc.month,
        naive_utc.day,
        naive_utc.hour,
        naive_utc.minute,
        naive_utc.second,
        naive_utc.microsecond,
        tzinfo=timezone.utc,
    )


def _require_exact_bool_strict(value: object, *, label: str) -> bool:
    """Require an exact `bool` without invoking `repr()` on untrusted values (#3246)."""
    if type(value) is not bool:
        raise ValueError(f"{label} must be an exact bool")
    return value


def _validate_routable_channels(channels: object) -> list[str]:
    """Validate `routable_channels` without invoking `repr()` on untrusted elements."""
    if isinstance(channels, (str, UserString, bytes, bytearray, memoryview, Mapping)):
        raise ValueError(
            "routable_channels must be an iterable of exact channel strings"
        )
    try:
        iterator = iter(channels)  # type: ignore[arg-type]
    except TypeError as exc:
        raise ValueError(
            "routable_channels must be an iterable of exact channel strings"
        ) from exc
    seen: list[str] = []
    for item in iterator:
        if type(item) is not str:
            raise ValueError(
                "routable_channels entries must be non-empty exact strings"
            )
        seen.append(item)
    return sorted(_collect_members(seen, label="routable_channels"))


def _assert_conn_isolation_attr(conn) -> None:
    """Reject any non-None, non-READ-COMMITTED `conn.isolation_level` using exact
    identity/type checks so spoofed `__eq__` or `int`/`str` subclasses cannot
    bypass (#3245), matching `dual_control._assert_conn_isolation_attr`."""
    conn_iso = getattr(conn, "isolation_level", None)
    if (
        conn_iso is None
        or conn_iso is psycopg.IsolationLevel.READ_COMMITTED
        or (type(conn_iso) is str and conn_iso.lower() == "read committed")
    ):
        return
    raise ValueError(
        "this fence requires READ COMMITTED and this connection has a "
        "non-READ-COMMITTED isolation_level: at a snapshot isolation the "
        "re-derivation would faithfully re-derive STALE rows, which is the "
        "race §5.7 calls 'not a lock'"
    )


def _assert_tx_read_committed(cur) -> None:
    """Verify inside an open transaction (or autocommit probe) that
    `SHOW transaction_isolation` is exact `str` `'read committed'` (#3245)."""
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    level = row[0] if row else None
    if type(level) is not str or level != "read committed":
        raise ValueError(
            "this fence requires READ COMMITTED and this connection is not "
            "'read committed': at a snapshot isolation the re-derivation would "
            "faithfully re-derive STALE rows, which is the race §5.7 "
            "calls 'not a lock'"
        )


def _assert_in_read_committed_tx(cur) -> None:
    """Assert at entry of `proceed_to_wire_in_tx()` that `cur` belongs to an
    open transaction (`TransactionStatus.INTRANS` by exact identity, fail-closed
    on missing `conn.info`) running at `READ COMMITTED` (#3245)."""
    try:
        conn = cur.connection
        status = conn.info.transaction_status
    except AttributeError as exc:
        raise ValueError(
            "proceed_to_wire_in_tx requires a cursor inside an open "
            "READ COMMITTED transaction (TransactionStatus.INTRANS)"
        ) from exc
    if status is not psycopg.pq.TransactionStatus.INTRANS:
        raise ValueError(
            "proceed_to_wire_in_tx requires an open transaction "
            "(TransactionStatus.INTRANS)"
        )
    _assert_tx_read_committed(cur)


class _DualControlEpochStale(EpochStale):
    """Internal `EpochStale` subtype raised ONLY when over-cap dual-control
    authorization fails inside `current_epoch._verify_epoch_dc()`, so
    `claim_for_send()` stamps `#655` sticky `aggregate_cap_hold` on a
    rolling-window breach without stamping on non-dual-control refusals
    (send freeze, notice expiry, revocation, or approval state drift)."""


#: §5.7's OWN list, quoted rather than summarised: *"approval row +
#: version, kill-switch/send-freeze state version, policy-cap version,
#: graph release"*. A literal list is lawful here because it is a
#: quotation of the law — the same ground `SEC_5_6_THRESHOLDS` stands on.
EPOCH_COMPONENTS = ("approval", "freeze_state", "policy_cap",
                    "graph_release")

#: **THE EXPIRY LEG, SPELLED ONCE, ON THE DATABASE'S CLOCK (#483).** A
#: notice over alias `n` is still IN FORCE for a wire handoff, an
#: activation or a resend while its own expiry has not reached the
#: database's clock. The boundary is the same instant the expiry sweeper
#: ends on (`lifecycle.expire_due_notices`: `expiry <= clock_timestamp()`),
#: so the two can never both win: at `expiry == clock_timestamp()` the
#: sweeper ends the notice and this refuses. `clock_timestamp()` and not
#: `now()`: a long transaction must not keep a clock that has already
#: passed. It lives HERE, beside this fence's own expiry legs, because
#: `send.py`'s walked send paths read the beat's send clock and no clock of
#: their own (`tests/test_send_clock.py`, whose docstring keeps the fence's
#: expiry legs on the database's clock by rule); the send paths import it.
NOTICE_UNEXPIRED = "(n.expiry IS NULL OR n.expiry > clock_timestamp())"
#: …and in a state that may still send at all (0130's resend trigger reads
#: the same two states as "still in effect"): the resend's belt.
NOTICE_IN_FORCE = ("(n.state IN ('dispatching','notice_active') AND "
                   + NOTICE_UNEXPIRED + ")")
#: **THE WIRE HANDOFF'S LEG: NOT ENDED, NOT PAST ITS CLOCK.** A row moves
#: `queued → sending` only while its notice has not reached a terminal state
#: (`statespec.model.NOTICE_TERMINAL`, so `dispatch_expired` with the rest)
#: and its expiry has not reached the database's clock. It does NOT demand
#: `dispatching`: what may be handed over before that is the outbox fence's
#: question (`claim_for_send`/`proceed_to_wire`), and the freeze witnesses
#: drive this move on a bare fixture notice.
NOTICE_OPEN_FOR_HANDOFF = (
    "(n.state <> ALL (ARRAY["
    + ",".join(f"'{t.value}'" for t in sorted(NOTICE_TERMINAL,
                                             key=lambda t: t.value))
    + "]) AND " + NOTICE_UNEXPIRED + ")")


def _assert_connection_contract(conn) -> None:
    """**A FENCE HAS A CONNECTION CONTRACT, AND THIS ONE WENT UNSTATED.**
    A door measured two ways the promise below fails on connections
    PostgreSQL and psycopg both support:

    * **At REPEATABLE READ** the fence's re-derivation reads the
      transaction's snapshot, so a revocation that COMMITTED elsewhere
      is invisible and the send executes. No serialization failure is
      raised, because the revocation touches `approval_tokens` — which
      the UPDATE only READS in a subquery — so there is no write
      conflict. **The re-derivation faithfully re-derives stale rows:
      check-then-hope again, one layer down.**
    * **Without autocommit**, the fail-closed `_release` write is inside
      the caller's transaction, so an ordinary `except → rollback()`
      erases it and the item stays claimed forever.

    Every test used autocommit at READ COMMITTED, so the suite
    structurally could not see either. The contract is now refused
    rather than assumed."""
    # **THE FIRST VERSION OF THIS CHECK TESTED `conn.autocommit`, WHICH
    # IS THE CONNECTION'S MODE AND NOT WHETHER A TRANSACTION IS OPEN.**
    # Measured: inside `with conn.transaction()` the flag stays `True`
    # while `transaction_status` moves IDLE → INTRANS — so the check
    # PASSED inside a caller's transaction, and F4's second failure mode
    # came back verbatim THROUGH THE CHECK WRITTEN TO PREVENT IT: the
    # `EpochStale` rolls back with the caller's block and the
    # fail-closed release is erased, leaving the item claimed forever.
    # A door also showed the other direction — a caller whose provider
    # call raises after a successful `proceed_to_wire` rolls the
    # `executed` transition back and the send re-queues, which is F5's
    # harm by another route.
    #
    # **AND `conn.transaction()` IS THIS REPO'S DOMINANT IDIOM** —
    # `compose.py`, `route/apply.py`, `understand/runs.py`,
    # `understand/pipeline.py` — so this was not a contrived caller.
    # The status is what the promise depends on, so the status is what
    # is asserted.
    # **NEITHER PREDICATE ALONE IS A SUPERSET OF THE OTHER, and a door
    # showed the gap between them.** A non-autocommit connection sits at
    # IDLE until it is used, so the status check alone ADMITTED it —
    # and the write paths were saved only by call order (each calls
    # `current_epoch`, whose assert sees the INTRANS that the FIRST
    # assert's own `SHOW` created). **That is protection by accident,
    # not by predicate**, and `current_epoch` is exported and called
    # directly. The union is what the property needed all along.
    try:
        autocommit = conn.autocommit
        status = conn.info.transaction_status
    except AttributeError as exc:
        raise ValueError(
            "this fence needs an autocommit connection with no "
            "transaction open (READ COMMITTED)"
        ) from exc
    if autocommit is not True or status is not psycopg.pq.TransactionStatus.IDLE:
        ac_desc = (
            repr(autocommit)
            if type(autocommit) is bool
            else type(autocommit).__name__
        )
        st_desc = (
            repr(status)
            if type(status) is psycopg.pq.TransactionStatus
            else type(status).__name__
        )
        raise ValueError(
            f"this fence needs an autocommit connection with no "
            f"transaction open (autocommit={ac_desc}, "
            f"status={st_desc} — a CLOSED connection reports UNKNOWN, "
            f"not INTRANS, so read the status before hunting a "
            f"transaction that may not exist): its "
            "fail-closed release has to be durable independently of the "
            "caller, and inside a caller's transaction a rollback erases "
            "it — leaving a claim no reaper will ever return. See the "
            "ATOMICITY note in this module's header for why that is a "
            "constraint and not an inconvenience")
    _assert_conn_isolation_attr(conn)
    with conn.cursor() as cur:
        _assert_tx_read_committed(cur)


# `EpochStale` and `AggregateCapExceeded` live in `aggregate_cap.py` and are
# re-exported here so every existing `from packages.spine.notify.dispatch
# import EpochStale` import keeps its exact identity without circular imports.


class NotFictional(ValueError):
    """A wire that may carry only fictional data, on a campus that is not
    synthetic (#502). Raised before anything is claimed, moved or sealed."""


_NOT_FICTIONAL = (
    "the wire may carry only fictional data and this campus is not "
    "synthetic: refusing before anything is claimed, moved or sealed")


def _require_fictional(cur, *, tenant_id: str, lock: bool = False) -> None:
    """Refuse with `NotFictional` unless `spine.tenants.synthetic IS TRUE`.

    When `lock=True`, acquires `FOR SHARE` on `spine.tenants` inside the
    caller's transaction (strictly after any card/notice/outbox lock,
    keeping the canonical acyclic lock order ending in `tenants`).
    `FOR SHARE` (never `FOR KEY SHARE`, which does not conflict with
    `UPDATE spine.tenants SET synthetic = false`'s `FOR NO KEY UPDATE` lock)
    serializes against a concurrent synthetic -> live campus cutover (#2299)."""
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    lock = _require_exact_bool_strict(lock, label="lock")
    if lock:
        cur.execute("SELECT synthetic FROM spine.tenants "
                    "WHERE tenant_id = %s FOR SHARE", (tenant_id,))
    else:
        cur.execute("SELECT synthetic FROM spine.tenants "
                    "WHERE tenant_id = %s", (tenant_id,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        raise NotFictional(_NOT_FICTIONAL)


# The `_not_stored` sentinels that lived here (FREEZE_NOT_STORED /
# POLICY_CAP_NOT_STORED) are RETIRED: 0067 stores both (Q-22 — the founder
# ratified E9.2's cap = 150 on 2026-08-06; the freeze flags exist seeded
# UNFROZEN, throwing them is his POLICY). The epoch now carries REAL reads
# with versions, and `current_epoch` refuses outright on a live freeze or
# an over-cap signed audience. The sentinels' law survives them: an epoch
# that silently omitted a component would be worse than one that refused —
# which is why a MISSING policy row raises rather than defaulting.


def _db_now(conn) -> datetime:
    with conn.cursor() as cur:
        cur.execute("SELECT clock_timestamp()")
        return cur.fetchone()[0]


def current_epoch(conn, *, tenant_id: str, notice_id: str,
                  window_clock: datetime | None = None,
                  dual_control_request_id: str | None = None,
                  dual_control_now: datetime | None = None,
                  dual_control_zone: str | None = None,
                  _pin_dual_control: bool = False) -> dict:
    """What can be observed of §5.7's epoch, right now.

    **THE APPROVAL LEG IS THE ROW *AND* ITS LIVE TOKENS**, because
    §5.7 says *"any revocation … bumps the epoch"* and revocation in
    this repo is `approval_tokens.revoked_at` — the approval row itself
    is INSERT-only, so the row alone could never move.
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        _pin_dual_control = _require_exact_bool_strict(
            _pin_dual_control, label="_pin_dual_control"
        )
        if dual_control_zone is not None:
            raise ValueError(
                "over_cap_send is campus-wide and does not accept dual_control_zone"
            )
        if dual_control_now is not None:
            dual_control_now = _validate_exact_utc_datetime(
                dual_control_now, label="dual_control_now"
            )
        if window_clock is not None:
            window_clock = _validate_exact_utc_datetime(
                window_clock, label="window_clock"
            )
        try:
            notice_id = _canonical_pg_uuid(
                notice_id, field="notice_id", allow_space_pad=True
            )
        except ValueError as exc:
            raise EpochStale(str(exc)) from None
        cur.execute(
            # **THE EXPIRY IS READ WITH THE STATE, AND COMPARED AGAINST THE
            # DATABASE'S OWN `now()`** — one clock for a fact about time,
            # the same discipline `o.lease_expires_at > now()` already
            # keeps in the fence below. A Python-side compare would put a
            # process clock in charge of whether a person is reached.
            "SELECT n.state, n.approval_id, s.graph_release_ref, n.expiry, "
            "       (n.expiry IS NOT NULL AND n.expiry <= now()) AS expired "
            "FROM spine.notices n "
            "LEFT JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "LEFT JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id "
            # **THE LINEAGE LEG (0086), AND SINCE THE C1b DOOR THE
            # ANCHOR LEG WITH IT.** "The card's newest snapshot" stopped
            # being a single thing the day C1a sealed a confession beside
            # an assessment: a card carries two answers to two different
            # questions, and reading across them is what the lineage
            # filter closes.
            # **THE SECOND HALF WAS THE HARDER ONE, AND THE EARLIER
            # VERSION OF THIS COMMENT GOT IT WRONG IN WORDS AS WELL AS
            # IN CODE.** It said the two lineages "CANNOT disagree about
            # [the release] yet", naming the disagreement as a future
            # case. A door built it in the present tense: ratify a new
            # graph release, let the ordinary lineage move into it, and
            # the next confession — minted against the newly-signed
            # guidance — borrows the NEW release while an approved
            # confession still holds the OLD one. Newest-in-lineage then
            # answers with somebody else's world.
            # So this leg no longer asks the CONFESSION lineage for its
            # newest at all: it anchors to the snapshot THIS notice's
            # approval actually bound. A confession's audience is sealed
            # at mint and immutable — it cannot drift — so there is no
            # drift for a newest-read to catch here, and the release that
            # governs it is the one it was signed under, by law rather
            # than by coincidence. The ORDINARY lineage keeps strict
            # newest-epoch semantics, unchanged.
            # **"UNCHANGED" MEANS SEMANTICS, MEASURED — NOT BYTES, AND THE
            # CURE-2 RECORD SAID "BYTE-UNTOUCHED", WHICH IS FALSE (the
            # cure-3 door's F3).** The ordinary path's SQL DID change here
            # and at both fence legs: three LEFT JOINs onto `approvals`
            # plus the anchor predicates. What was measured is that the
            # ordinary READING is identical — the LEFT JOIN matches at most
            # one approval row per notice (`approval_id` is `0006`'s
            # PRIMARY KEY on `spine.approvals`), so a two-snapshot card
            # still yields two candidate rows into the ORDER BY —
            # multiplicity 2→2, no fan-out and no dropped row — and
            # `NOT n.harm_correction` short-circuits TRUE for every
            # ordinary notice, so the anchor disjunct is never evaluated
            # against it. Same rows, same order, same answer — by
            # measurement, not by the bytes being the same bytes.
            # **THE TWO CLAUSES BELOW DO NOT CARRY EQUAL WEIGHT, AND THE
            # DIFFERENCE IS MEASURED RATHER THAN ASSERTED.** Removing the
            # ANCHOR alone kills the two-release witness. Removing the
            # LINEAGE FILTER alone still SURVIVES — the anchor already
            # decides a confession's read, and for an ordinary notice the
            # fence's own filtered legs catch what this copy would miss.
            # The filter is kept anyway, for the reason this module keeps
            # paying: a filter applied to ONE of two copies of the same
            # read is how the disagreement starts.
            "  AND s.harm_correction = n.harm_correction "
            "  AND (NOT n.harm_correction "
            "       OR s.snapshot_id::text = a.artifact->>'snapshot_id') "
            "WHERE n.tenant_id = %s AND n.notice_id = %s "
            "ORDER BY s.created_at DESC, s.snapshot_id DESC LIMIT 1",
            (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise EpochStale(f"no notice {notice_id!r} in this tenant")
        state, approval_id, graph_release, expiry, expired = row
        if expired:
            # **AN EXPIRED APOLOGY CAN FLY — the ARC-δ door's P1, driven
            # live: a confession authorized with a three-second expiry,
            # held by a campus freeze, lifted after the clock passed, and
            # the next beat SENT it.** Before the heartbeat this was
            # unreachable (nothing claimed an outbox item at all), which is
            # why a fence built around §5.7's four components never grew a
            # fifth leg for the one fact §5.6 makes a NAMED HUMAN'S OWN:
            # the triad's expiry. `expire_due_notices` cannot cover this
            # half — it sweeps `notice_active`, and a notice that has never
            # dispatched is still `approved`, so the two are complementary
            # and neither is redundant.
            #
            # REFUSED OUTRIGHT rather than pinned-and-compared, which is
            # the freeze and cap precedent forty lines down: a compare-only
            # leg would bless a world expired at BOTH ends. It is
            # deliberately NOT a fifth `EPOCH_COMPONENTS` entry either —
            # that tuple is a QUOTATION of §5.7's own list, and inventing a
            # component canon never named is the failure mode this module
            # already refuses in the other direction.
            raise EpochStale(
                f"notice {notice_id!r} EXPIRED at {expiry.isoformat()} and "
                "has not been dispatched: §5.6's triad makes the expiry a "
                "named human's own clock, and bytes leaving after it would "
                "reach people with guidance the institution has already "
                "said is over. A passed clock does not re-open — the "
                "lawful moves are a human's withdraw (the console act) or "
                "a fresh notice with a fresh signature")
        if state != "approved" or approval_id is None:
            # The worker RE-READS rather than trusting the claim: lock 3
            # is an INDEPENDENT re-verification, and a notice withdrawn
            # after the claim must not reach the wire because the claim
            # once said it was fine.
            raise EpochStale(
                f"notice {notice_id!r} is {state!r} with approval "
                f"{approval_id!r}: the approval that authorized this "
                f"send is no longer the notice's state")
        cur.execute(
            "SELECT token_id FROM spine.approval_tokens WHERE "
            "tenant_id = %s AND approval_id = %s AND revoked_at IS NULL "
            "ORDER BY token_id", (tenant_id, approval_id))
        live = [str(t[0]) for t in cur.fetchall()]
    with conn.cursor() as cur:
        # **THE APPROVAL'S OWN SNAPSHOT — what the human actually
        # signed.** Without it the epoch was SELF-REFERENTIAL: it pinned
        # the card's newest snapshot at CLAIM time and compared claim to
        # wire, never comparing either to the APPROVAL. A door landed a
        # new assessment under the SAME release — 8 people becoming
        # 4000 — and the send executed while the sealed and live digests
        # disagreed. That is §5.6's crown-jewel negative AC defeated,
        # and it is §5.6.3's FIRST check, the one this module claims to
        # have built. **My release witness used a DIFFERENT release, so
        # it stopped at exactly the boundary of its own demonstration.**
        cur.execute("SELECT artifact->>'snapshot_id', approver_ref, artifact, "
                    "rendering_hash "
                    "FROM spine.approvals "
                    "WHERE tenant_id = %s AND approval_id = %s",
                    (tenant_id, approval_id))
        signed = cur.fetchone()
        cand_two_human = (
            is_two_human_approval(signed[1], signed[2]) if signed else False
        )
    # ── Q-22's MECHANISM: the freeze and the cap are STORED and READ
    #    (0067). The epoch pins their VERSIONS (drift claim→wire →
    #    EpochStale via the canonical compare), and a LIVE freeze or an
    #    over-cap signed audience REFUSES OUTRIGHT — at the claim AND the
    #    wire, because compare-only would bless a world frozen at BOTH
    #    ends. Fail-closed like the state leg above. ──
    with conn.cursor() as cur:
        cur.execute("SELECT policy_key, value, version FROM "
                    "spine.send_policy WHERE policy_key IN "
                    "('global_send_freeze','blast_radius_cap')")
        policy = {k: (v, ver) for k, v, ver in cur.fetchall()}
        if ("global_send_freeze" not in policy
                or "blast_radius_cap" not in policy):
            raise EpochStale(
                "the send-policy rows (0067) are missing — an epoch that "
                "presumed them absent-means-fine would be the silent "
                "omission §5.7 forbids")
        gfreeze, gver = policy["global_send_freeze"]
        capval, capver = policy["blast_radius_cap"]
        # TYPED, STRICT reads (Q-22 door P0-1/P1): a malformed value must
        # REFUSE, never default — `{"forzen": true}` read as unfrozen was
        # a send flowing while the operator believed the switch thrown.
        # 0068's CHECK makes the bad write impossible; this makes the bad
        # read impossible too (belt and suspenders, both fail closed).
        if not isinstance(gfreeze, dict) or not isinstance(
                gfreeze.get("frozen"), bool):
            raise EpochStale(
                "the global_send_freeze value is malformed — refusing to "
                "read a kill switch whose shape cannot be trusted")
        try:
            cap, window_seconds = parse_cap_policy(capval)
        except ValueError as exc:
            raise EpochStale(str(exc)) from None
        cur.execute("SELECT frozen, version FROM spine.tenant_send_freeze "
                    "WHERE tenant_id = %s", (tenant_id,))
        trow = cur.fetchone()
        tfrozen, tver = (trow[0], trow[1]) if trow else (False, 0)
        if gfreeze["frozen"] or tfrozen:
            which = "GLOBAL" if gfreeze.get("frozen") else "tenant"
            raise EpochStale(
                f"the {which} send FREEZE is live (§5.6.3's kill switch): "
                "no wire proceeds while it holds")
        over_cap_dc: dict | None = None
        srow = None
        if signed and signed[0] and not cand_two_human:
            # census R2: the E9.2 cap gate — the one gate binding the
            # machine's power to reach many people — read the count across
            # the tenant boundary (measured live, redoor-d122). The
            # predicate makes the cap THIS campus's.
            try:
                canon_snap_id = _canonical_uuid(signed[0], label="snapshot_id")
            except ValueError as exc:
                raise EpochStale(
                    f"notice {notice_id!r} carries malformed snapshot_id: {exc}"
                ) from None
            cur.execute("SELECT recipient_count FROM spine.impact_snapshots "
                        "WHERE tenant_id = %s AND snapshot_id = %s",
                        (tenant_id, canon_snap_id))
            srow = cur.fetchone()
        single_over_cap = bool(srow and srow[0] is not None and srow[0] > cap)

        def _verify_epoch_dc() -> dict:
            if not srow or srow[0] is None:
                raise _DualControlEpochStale(
                    f"notice {notice_id!r} lacks signed audience snapshot "
                    "for over-cap dual-control verification")
            rendering_hash = signed[3] if (signed and len(signed) > 3) else None
            if rendering_hash is None:
                raise _DualControlEpochStale(
                    f"notice {notice_id!r} lacks approval rendering_hash "
                    "for over-cap dual-control verification")
            try:
                dc_req = _dual_control.authorize_over_cap_send(
                    conn,
                    tenant_id=tenant_id,
                    request_id=dual_control_request_id,
                    notice_id=notice_id,
                    recipient_count=int(srow[0]),
                    artifact_hash=bytes(rendering_hash),
                    executed_by_ref="dispatch-fence",
                    now=dual_control_now,
                    zone=None,
                    consume=False,
                )
            except _roles.ShieldSeatRefused:
                raise
            except (ValueError, PermissionError) as exc:
                raise _DualControlEpochStale(
                    f"over-cap send dual-control authorization refused "
                    f"(audience {srow[0]}, cap {cap}): {exc}"
                ) from exc
            return {
                "dual_control_request_id": dc_req.request_id,
                "dual_control_commitment": dc_req.action_commitment_hex,
            }

        if not cand_two_human and single_over_cap:
            if dual_control_request_id is None:
                raise EpochStale(
                    f"the signed audience is {srow[0]} people and E9.2's "
                    f"cap is {cap}: one named human's approval reaches at "
                    f"most {cap} — a DISTINCT SECOND approval is required "
                    "(pass dual_control_request_id)")
            over_cap_dc = _verify_epoch_dc()
            agg_decision, _ = check_windowed_aggregate_cap(
                cur,
                tenant_id=tenant_id,
                notice_id=notice_id,
                cap=cap,
                window_seconds=window_seconds,
                window_clock=window_clock,
                include_live_claims=False,
                dual_control_authorized=True,
            )
            if not agg_decision.allowed:
                raise AggregateCapExceeded(
                    agg_decision.reason or "rolling-window aggregate cap exceeded",
                    decision=agg_decision,
                )
        else:
            # Gate-6 rolling-window aggregate cap (#655): single-signature
            # notices cannot split an audience across smaller sends inside the
            # rolling window to bypass E9.2's cap. When a rolling-window breach
            # occurs on a single-over-cap=False notice (e.g. 80 + 100 = 180 > 150),
            # honor a valid countersigned `over_cap_send` grant; when under-cap,
            # never require or pin `dual_control_request_id` (R2-F1 preservation).
            if (
                _pin_dual_control
                and not cand_two_human
                and dual_control_request_id is not None
            ):
                over_cap_dc = _verify_epoch_dc()
                agg_decision, _ = check_windowed_aggregate_cap(
                    cur,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    cap=cap,
                    window_seconds=window_seconds,
                    window_clock=window_clock,
                    include_live_claims=False,
                    dual_control_authorized=True,
                )
                if not agg_decision.allowed:
                    raise AggregateCapExceeded(
                        agg_decision.reason or "rolling-window aggregate cap exceeded",
                        decision=agg_decision,
                    )
            else:
                agg_decision, _ = check_windowed_aggregate_cap(
                    cur,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    cap=cap,
                    window_seconds=window_seconds,
                    window_clock=window_clock,
                    include_live_claims=False,
                )
                if not agg_decision.allowed:
                    if cand_two_human or dual_control_request_id is None:
                        raise AggregateCapExceeded(
                            agg_decision.reason or "rolling-window aggregate cap exceeded",
                            decision=agg_decision,
                        )
                    over_cap_dc = _verify_epoch_dc()
                    agg_decision, _ = check_windowed_aggregate_cap(
                        cur,
                        tenant_id=tenant_id,
                        notice_id=notice_id,
                        cap=cap,
                        window_seconds=window_seconds,
                        window_clock=window_clock,
                        include_live_claims=False,
                        dual_control_authorized=True,
                    )
                    if not agg_decision.allowed:
                        raise AggregateCapExceeded(
                            agg_decision.reason or "rolling-window aggregate cap exceeded",
                            decision=agg_decision,
                        )
    policy_cap_leg: dict = {"stored": True, "cap": cap, "version": capver,
                            "window_seconds": window_seconds}
    if over_cap_dc is not None:
        policy_cap_leg.update(over_cap_dc)
    return {
        "approval": {"approval_id": str(approval_id), "live_tokens": live,
                     "signed_snapshot_id": signed[0] if signed else None},
        "freeze_state": {"stored": True,
                         "global": {"frozen": bool(gfreeze.get("frozen")),
                                    "version": gver},
                         "tenant": {"frozen": bool(tfrozen),
                                    "version": tver}},
        "policy_cap": policy_cap_leg,
        "graph_release": graph_release,
    }


def _is_notice_sendable_for_thaw(
    cur,
    *,
    tenant_id: str,
    artifact,
    rendering_hash,
    own_content: tuple,
    notice_id: str | None = None,
) -> bool:
    """Return True iff the notice's immutable signed words and snapshot pass
    the exact sendability checks `send.check_sendable` / `send.verified_signed_words`
    enforce.

    Used only to avoid stamping a `thaw_at` cap reservation (or consuming a
    fresh `over_cap_send` dual-control grant) for an unsendable notice whose
    drive will immediately refuse in `check_sendable` with zero messages
    leaving the wire (#655, #3247). Does not raise: `release_deferred` still
    runs `check_sendable` and records `words_refused`.
    """
    from packages.spine.notify import send as _send

    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    if (
        rendering_hash is None
        or (type(own_content) is not tuple and type(own_content) is not list)
        or len(own_content) != 4
    ):
        return False
    safe_notice_id = notice_id if type(notice_id) is str else ""
    try:
        _send.verified_signed_words(
            safe_notice_id,
            artifact,
            rendering_hash,
            own_content,
        )
    except (_send.Unsendable, RecursionError, TypeError):
        return False
    snap_id = artifact.get("snapshot_id")
    try:
        canon_snap_id = _canonical_uuid(snap_id, label="snapshot_id")
    except ValueError:
        return False
    cur.execute(
        "SELECT inclusion_traces FROM spine.impact_snapshots "
        "WHERE tenant_id = %s AND snapshot_id = %s",
        (tenant_id, canon_snap_id),
    )
    snap = cur.fetchone()
    if snap is None:
        return False
    traces = snap[0]
    if type(traces) is not list:
        return False
    if traces:
        has_ref = False
        for entry in traces:
            if type(entry) is not dict:
                return False
            refs = entry.get("reason_refs", [])
            if type(refs) is not list and type(refs) is not tuple:
                return False
            for ref in refs:
                if type(ref) is not str:
                    return False
                try:
                    _canonical_uuid(ref, label="reason_ref")
                except ValueError:
                    return False
                has_ref = True
        if not has_ref:
            return False
    return True


def verify_hold_epoch(conn, *, tenant_id: str, notice_id: str,
                      window_clock: datetime | None = None,
                      stamp_thaw: bool = True,
                      fictional_only: bool = False,
                      return_vetted: bool = False,
                      routable_channels: Iterable[str] | None = None,
                      due_clock: datetime | None = None,
                      budget_available: bool = True,
                      dual_control_request_id: str | None = None,
                      dual_control_now: datetime | None = None,
                      dual_control_zone: str | None = None) -> str | None | ThawGrant:
    """Q-33 — §5.7 ACROSS THE HOLD. Raises `EpochStale` if the
    authorization that dispatched this notice no longer stands.

    D3 built a DESIGNED multi-hour gap between the fence and the wire —
    quiet hours, the cascade stagger — and across it `_move` re-verified
    exactly one epoch leg (the freeze). Canon's list is longer: *"any
    revocation, freeze, cap change, or release change bumps the epoch."*
    The D3 door's scenario: 400 rows held 21:30→08:00; the cap lowered to
    50 at 23:00 to stop the campaign; the sweeper drives all 400 at 08:00.
    This function is what makes that impossible. It runs at
    `release_deferred`'s per-notice loop head and `resume_send`'s entry —
    every door back into `_drive_queued` for a notice whose fence ran
    hours ago.

    THE LEGS, against `current_epoch`'s six:
      * **EXPIRY — the leg canon's list does not name and the ARC-δ door
        proved was missing.** §5.7 enumerates revocation, freeze, cap and
        release; §5.6's triad makes the expiry a named human's own act,
        and no fence read it. Added in BOTH places rather than here alone,
        because the two cover disjoint states (`approved` there,
        `dispatching`/`notice_active` here) and a leg in one is a hole in
        the other.
      * STATE — replaced, not reused: the fence requires `approved`; here
        the notice must still be `dispatching`/`notice_active` with its
        approval attached. An ended notice's held rows are the ending
        act's to withdraw (Q-30/D6), never this path's to send.
      * TOKENS — the approval must still hold a LIVE (unrevoked) token.
        No production writer of `revoked_at` exists yet; the leg exists
        BEFORE the writer, or the writer would arrive to find nothing
        listening.
      * CAP — E9.2's threshold binds the SIGNED audience (what the human
        actually signed — `current_epoch` compares the same count), and
        the operator may have lowered it precisely to stop this campaign.
      * FREEZES — redundant with `_move`'s legs BY DESIGN: one loud
        refusal at the notice's head beats four hundred quiet ones at the
        rows, and the strict-typed read refuses a malformed switch the
        same way the fence does.
      * RELEASE — deliberately NOT re-checked, and it is not a hole: the
        fence's release compare catches a NEW assessment changing the
        audience between claim and wire; post-mint the cohort is FROZEN
        IN ROWS (0073's inversion holds every identity column), so a
        release change after dispatch cannot alter who is driven.

    A refusal leaves the rows `queued` — recoverable, never an ending —
    and carries the reason in its message. No chain literal exists for
    "a held send's authorization changed" (measured: 0002's delivery.*
    and notice.* fit none of this); the fact lives in the sweep's return
    and the raised reason until a word is ratified (Q-34).
    """
    # THE SAME CONTRACT AS THE FENCE, for the same reason: at snapshot
    # isolation this re-derivation would faithfully re-derive STALE rows —
    # the cap lowered at 23:00 invisible at 08:00 — which is the race
    # §5.7 calls "not a lock". The fence asserts this forty lines up; the
    # first version of this cure did not carry it, which is the
    # blind-spot-reproduced-in-the-cure class the re-door caught. And the
    # tenant assertion is load-bearing, not hygiene — ~~"without it the
    # cap leg FAILS OPEN (RLS hides the snapshot → srow is None → the
    # check silently skips)"~~ — RETIRED 2026-08-25 (the census arc; a
    # door MEASURED the stated mechanism wrong): the snapshot read
    # carries NO tenant predicate (`WHERE snapshot_id = %s` alone) and
    # this path's connection bypasses RLS, so handed another campus's
    # snapshot_id the read returned THAT campus's count — measured
    # `(999,)`, not None. Without the assertion the cap leg does not
    # skip; it RUNS AGAINST THE WRONG CAMPUS'S COUNT, full and
    # valid-looking. The assertion is the only belt.
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    cap_refusal: EpochStale | None = None
    thaw_lease_id: str | None = None
    vetted_delivery_ids: frozenset[str] | None = None
    with conn.transaction(), conn.cursor() as cur:
        _assert_tx_read_committed(cur)
        assert_session_tenant(cur, tenant_id)
        stamp_thaw = _require_exact_bool_strict(stamp_thaw, label="stamp_thaw")
        fictional_only = _require_exact_bool_strict(
            fictional_only, label="fictional_only"
        )
        return_vetted = _require_exact_bool_strict(
            return_vetted, label="return_vetted"
        )
        budget_available = _require_exact_bool_strict(
            budget_available, label="budget_available"
        )
        channels_list: list[str] | None = None
        if routable_channels is not None:
            channels_list = _validate_routable_channels(routable_channels)
        if dual_control_zone is not None:
            raise ValueError(
                "over_cap_send is campus-wide and does not accept dual_control_zone"
            )
        if dual_control_now is not None:
            dual_control_now = _validate_exact_utc_datetime(
                dual_control_now, label="dual_control_now"
            )
        if window_clock is not None:
            window_clock = _validate_exact_utc_datetime(
                window_clock, label="window_clock"
            )
        if due_clock is not None:
            due_clock = _validate_exact_utc_datetime(due_clock, label="due_clock")
        try:
            notice_id = _canonical_pg_uuid(
                notice_id, field="notice_id", allow_space_pad=True
            )
        except ValueError as exc:
            raise EpochStale(str(exc)) from None
        # Serialize hold-release/thaw aggregate-cap verification per tenant
        # (#655) so concurrent thaw workers (e.g. a quiet-hours backlog waking
        # up together) cannot burst past E9.2's rolling-window cap.
        lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
        cur.execute(
            f"SELECT n.state, n.approval_id, a.artifact->>'snapshot_id', "
            f"       n.expiry, "
            f"       (n.expiry IS NOT NULL AND n.expiry <= clock_timestamp()) AS expired, "
            f"       a.approver_ref, a.artifact, a.rendering_hash, "
            f"       n.template_release, n.template_id, n.template_slots, "
            f"       n.instruction, "
            f"       (COALESCE(n.harm_correction, false) "
            f"        AND EXISTS ("
            f"            SELECT 1 FROM spine.impact_snapshots s "
            f"            WHERE s.tenant_id = n.tenant_id "
            f"              AND s.card_id = n.card_id "
            f"              AND s.snapshot_id = {_SNAPSHOT_UUID} "
            f"              AND s.harm_correction IS TRUE"
            f"        )) AS is_harm_correction "
            f"FROM spine.notices n "
            f"LEFT JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
            f"  AND a.approval_id = n.approval_id "
            f"WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise EpochStale(f"no notice {notice_id!r} in this tenant")
        (state, approval_id, snapshot_id, expiry, expired,
         approver_ref, artifact, rendering_hash,
         template_release, template_id, template_slots, instruction) = row[:12]
        cand_harm_correction = len(row) >= 13 and row[12] is True
        own_content = (template_release, template_id, template_slots,
                       instruction)
        cand_two_human = is_two_human_approval(approver_ref, artifact)
        if expired:
            # **THE TWIN OF `current_epoch`'s LEG, AND THE HOLD IS WHERE IT
            # BITES HARDEST.** This function exists because D3 built a
            # DESIGNED multi-hour gap between the fence and the wire; the
            # canon list it re-verifies (*"any revocation, freeze, cap
            # change, or release change"*) never named the notice's OWN
            # clock, so 400 rows held 21:30→08:00 for a notice that expired
            # at midnight would all have driven at 08:00. Same refusal
            # shape as the legs below: the rows stay `queued`, recoverable,
            # never an ending — and the ENDING is `lifecycle.
            # expire_due_notices`' to make, which withdraws these rows with
            # the human's clock cited as the reason. The heartbeat runs
            # that sweeper on every beat, so this refusal is a brief
            # window and not a permanent strand.
            raise EpochStale(
                f"notice {notice_id!r}: its own expiry "
                f"{expiry.isoformat()} passed under the hold — a held row "
                "does not outlive the clock a named human set on the "
                "notice it belongs to. The expiry sweeper ends the notice "
                "and withdraws these rows with that clock as the reason")
        if (state not in ("dispatching", "notice_active")
                or approval_id is None):
            raise EpochStale(
                f"notice {notice_id!r} is {state!r}: its held rows are "
                "not this path's to drive — an ended notice's rows are "
                "withdrawn by the ending act, never sent by a sweeper")
        # **REVOKED means revoked — not never-tokenized.** The fence pins
        # the LIVE-TOKEN LIST (possibly empty) and refuses on claim→wire
        # drift; an approval that never had a token issued is not a
        # revoked one, and a hold-check that refused it would be WIDER
        # than the law it re-verifies (my first version did exactly that,
        # and every witness notice — none of which issues tokens on its
        # walk — was refused). The revocation fact is: a revoked token
        # exists and no live one does.
        # **PARTITIONED BY KIND — the re-door's P0.** 0064 has the human
        # sign TWO objects per approval (a 'case' token authorizing THIS
        # send, an 'addition_policy' token for later additions). Unkinded,
        # revoking the case token while the policy token lives read as
        # "any_live → fine" — the hold-check admitted the exact revocation
        # the fence refuses. The CASE token is the send's authorization,
        # so the send's revocation fact is computed over 'case' alone.
        # (Revoke-and-reissue rotation still reads live-wins — the same
        # as the fence's list-compare when both ends hold the new token.)
        cur.execute(
            "SELECT EXISTS(SELECT 1 FROM spine.approval_tokens WHERE "
            "  tenant_id = %s AND approval_id = %s AND kind = 'case' "
            "  AND revoked_at IS NOT NULL), "
            "EXISTS(SELECT 1 FROM spine.approval_tokens WHERE "
            "  tenant_id = %s AND approval_id = %s AND kind = 'case' "
            "  AND revoked_at IS NULL)",
            (tenant_id, approval_id, tenant_id, approval_id))
        any_revoked, any_live = cur.fetchone()
        if any_revoked and not any_live:
            raise EpochStale(
                f"notice {notice_id!r}: the approval that authorized "
                "this send has been REVOKED since the hold began — a "
                "revoked authorization does not reach a wire, however "
                "long it waited")
        cur.execute("SELECT value FROM spine.send_policy WHERE "
                    "policy_key = 'blast_radius_cap'")
        prow = cur.fetchone()
        if prow is None:
            raise EpochStale(
                "the blast_radius_cap row is missing or malformed — "
                "refusing to release a hold against a cap that cannot "
                "be read")
        try:
            cap, window_seconds = parse_cap_policy(prow[0])
        except ValueError as exc:
            raise EpochStale(str(exc)) from None
        cur.execute("SELECT value FROM spine.send_policy WHERE "
                    "policy_key = 'global_send_freeze'")
        grow = cur.fetchone()
        if (grow is None or not isinstance(grow[0], dict)
                or not isinstance(grow[0].get("frozen"), bool)):
            raise EpochStale(
                "the global_send_freeze row is missing or malformed — "
                "refusing to read a kill switch whose shape cannot be "
                "trusted")
        cur.execute("SELECT frozen FROM spine.tenant_send_freeze WHERE "
                    "tenant_id = %s", (tenant_id,))
        trow = cur.fetchone()
        freeze_live = bool(grow[0]["frozen"] or (trow and trow[0]))
        freeze_which = "GLOBAL" if grow[0]["frozen"] else "tenant"
        over_cap_dc_verified = False
        srow = None
        if snapshot_id and not cand_two_human:
            # census R3: the same cap gate on the hold-release path.
            try:
                canon_snap_id = _canonical_uuid(snapshot_id, label="snapshot_id")
            except ValueError as exc:
                raise EpochStale(
                    f"notice {notice_id!r} carries malformed snapshot_id: {exc}"
                ) from None
            cur.execute("SELECT recipient_count FROM spine.impact_snapshots "
                        "WHERE tenant_id = %s AND snapshot_id = %s",
                        (tenant_id, canon_snap_id))
            srow = cur.fetchone()
        single_over_cap = bool(srow and srow[0] is not None and srow[0] > cap)
        def _resolve_eff_hold_dc_candidates() -> tuple[list[str], bool, bool]:
            if dual_control_request_id is not None:
                return ([dual_control_request_id], True, False)
            candidates: list[str] = []
            from_consumed_query = False
            if (
                srow
                and srow[0] is not None
                and rendering_hash is not None
            ):
                if dual_control_now is not None:
                    expiry_sql = "  AND dcr.expires_at > %s "
                    rank_params: tuple = (
                        tenant_id,
                        str(notice_id),
                        int(srow[0]),
                        bytes(rendering_hash).hex(),
                        dual_control_now,
                    )
                else:
                    expiry_sql = "  AND dcr.expires_at > clock_timestamp() "
                    rank_params = (
                        tenant_id,
                        str(notice_id),
                        int(srow[0]),
                        bytes(rendering_hash).hex(),
                    )
                cur.execute(
                    "SELECT dcr.request_id::text "
                    "FROM spine.dual_control_requests dcr "
                    "WHERE dcr.tenant_id = %s "
                    "  AND dcr.power_kind = 'over_cap_send' "
                    "  AND dcr.zone IS NULL "
                    "  AND dcr.target_ref = lower(%s) "
                    "  AND dcr.state = 'consumed' "
                    "  AND dcr.second_actor_ref IS NOT NULL "
                    "  AND lower(dcr.second_actor_ref) <> lower(dcr.first_actor_ref) "
                    "  AND dcr.second_operator_id IS NOT NULL "
                    "  AND dcr.second_operator_id <> dcr.first_operator_id "
                    "  AND dcr.action_payload->'recipient_count' = to_jsonb(%s::int) "
                    "  AND dcr.action_payload->>'artifact_hash' = %s "
                    + expiry_sql +
                    "ORDER BY dcr.consumed_at DESC NULLS LAST, "
                    "         dcr.expires_at DESC, "
                    "         dcr.request_id DESC",
                    rank_params,
                )
                candidates = [r[0] for r in cur.fetchall() if r and r[0]]
                from_consumed_query = bool(candidates)
            if not candidates:
                cur.execute(
                    "SELECT o.claimed_epoch->'policy_cap'->>'dual_control_request_id' "
                    "FROM spine.outbox o "
                    "WHERE o.tenant_id = %s "
                    "  AND o.side_effect_type = 'notice.dispatch' "
                    f"  AND {_OUTBOX_NOTICE_UUID} = %s::uuid "
                    "  AND o.state IN ('executed', 'acknowledged') "
                    "  AND (o.claimed_epoch->'policy_cap' ? 'dual_control_request_id') "
                    "ORDER BY o.claimed_at DESC NULLS LAST, o.outbox_id DESC LIMIT 1",
                    (tenant_id, notice_id),
                )
                pinned_row = cur.fetchone()
                if pinned_row and pinned_row[0]:
                    candidates = [pinned_row[0]]
            return (candidates, False, from_consumed_query)

        should_stamp_memo: bool | None = None
        notice_sendable_memo: bool | None = None
        fresh_dc_consumed = False
        needs_fictional_lock = False

        def _eval_should_stamp(eff_now: datetime | None = None) -> bool:
            nonlocal should_stamp_memo
            if should_stamp_memo is not None:
                return should_stamp_memo
            val = stamp_thaw and budget_available
            if val and channels_list is not None:
                if not channels_list:
                    val = False
                else:
                    eff_due = (
                        due_clock
                        if due_clock is not None
                        else (
                            eff_now
                            if eff_now is not None
                            else effective_window_clock(cur, window_clock)
                        )
                    )
                    cur.execute(
                        "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s::uuid "
                        "AND state = 'queued' "
                        "AND (deferred_until IS NULL OR deferred_until <= %s) "
                        "AND channel = ANY(%s))",
                        (tenant_id, notice_id, eff_due, channels_list),
                    )
                    drow = cur.fetchone()
                    val = bool(drow and drow[0])
            should_stamp_memo = val
            return val

        def _eval_notice_sendable() -> bool:
            nonlocal notice_sendable_memo
            if notice_sendable_memo is None:
                notice_sendable_memo = _is_notice_sendable_for_thaw(
                    cur,
                    tenant_id=tenant_id,
                    artifact=artifact,
                    rendering_hash=rendering_hash,
                    own_content=own_content,
                    notice_id=notice_id,
                )
            return notice_sendable_memo

        def _verify_or_consume_hold_dc(
            candidate_dc_ids: list[str],
            *,
            explicit: bool,
            from_consumed_query: bool,
            eff_now: datetime | None = None,
        ) -> None:
            nonlocal fresh_dc_consumed, needs_fictional_lock
            if not srow or srow[0] is None:
                raise EpochStale(
                    f"notice {notice_id!r} lacks signed audience snapshot "
                    "for over-cap dual-control verification")
            if rendering_hash is None:
                raise EpochStale(
                    f"notice {notice_id!r} lacks approval rendering_hash "
                    "for over-cap dual-control verification")
            # Never burn a fresh dual-control grant if a send freeze is
            # already live; refuse with the freeze EpochStale first.
            if freeze_live:
                raise EpochStale(
                    f"the {freeze_which} send FREEZE is live: a held send "
                    "does not outlive the kill switch")
            try:
                if not explicit and from_consumed_query:
                    # Two-phase multi-candidate verification: locks all distinct
                    # candidate signers in `spine.operators FOR SHARE` in
                    # canonical ascending `operator_id` order BEFORE taking a
                    # single `LOCK TABLE spine.operator_roles IN SHARE MODE`
                    # (prevents 40P01 AB-BA lock-order inversion across retries)
                    # and evaluates post-lock `clock_timestamp()` when `now=None`.
                    _dual_control._verify_any_consumed_over_cap_send_in_tx(
                        conn,
                        tenant_id=tenant_id,
                        request_ids=candidate_dc_ids,
                        notice_id=notice_id,
                        recipient_count=int(srow[0]),
                        artifact_hash=bytes(rendering_hash),
                        now=dual_control_now,
                    )
                else:
                    validated_dc_id = _dual_control.validate_request_id(
                        candidate_dc_ids[0]
                    )
                    cur.execute(
                        "SELECT state FROM spine.dual_control_requests "
                        "WHERE tenant_id = %s AND request_id = %s",
                        (tenant_id, validated_dc_id),
                    )
                    dc_state_row = cur.fetchone()
                    dc_state = dc_state_row[0] if dc_state_row else None
                    if dc_state == "consumed":
                        # Same-notice re-verification after initial single-use
                        # consumption: still re-checks notice binding, TTL, and
                        # live campus-wide authority of BOTH distinct signers.
                        _dual_control._verify_consumed_over_cap_send_in_tx(
                            conn,
                            tenant_id=tenant_id,
                            request_id=validated_dc_id,
                            notice_id=notice_id,
                            recipient_count=int(srow[0]),
                            artifact_hash=bytes(rendering_hash),
                            now=dual_control_now,
                        )
                    else:
                        # #3247 + [P1-1]: Compute read-only consumption
                        # preconditions BEFORE acquiring any DC row/operator/role
                        # locks, then invoke EITHER `_consume_dual_control_in_tx`
                        # ONCE directly (zero `FOR SHARE -> FOR UPDATE` upgrade,
                        # zero duplicate `operators -> operator_roles` lock cycle)
                        # OR read-only `_require_dual_control_in_tx` ONCE.
                        dc_target, dc_payload = (
                            _dual_control.build_over_cap_send_payload(
                                notice_id=notice_id,
                                recipient_count=int(srow[0]),
                                artifact_hash=bytes(rendering_hash),
                                zone=None,
                            )
                        )
                        will_consume = (
                            _eval_should_stamp(eff_now)
                            and _eval_notice_sendable()
                        )
                        if will_consume:
                            _dual_control._consume_dual_control_in_tx(
                                conn,
                                tenant_id=tenant_id,
                                request_id=validated_dc_id,
                                power_kind=_dual_control.POWER_OVER_CAP_SEND,
                                target_ref=dc_target,
                                action_payload=dc_payload,
                                executed_by_ref="dispatch-hold",
                                now=dual_control_now,
                                zone=None,
                            )
                            fresh_dc_consumed = True
                        else:
                            _dual_control._require_dual_control_in_tx(
                                conn,
                                tenant_id=tenant_id,
                                request_id=validated_dc_id,
                                power_kind=_dual_control.POWER_OVER_CAP_SEND,
                                target_ref=dc_target,
                                action_payload=dc_payload,
                                now=dual_control_now,
                                zone=None,
                            )
            except _roles.ShieldSeatRefused:
                raise
            except (ValueError, PermissionError) as exc:
                raise EpochStale(
                    f"notice {notice_id!r}: over-cap dual-control hold "
                    f"verification refused: {exc}"
                ) from exc
            needs_fictional_lock = True

        if freeze_live:
            raise EpochStale(
                f"the {freeze_which} send FREEZE is live: a held send does not "
                "outlive the kill switch")
        if not cand_two_human and single_over_cap:
            dc_candidates, dc_explicit, dc_from_consumed = (
                _resolve_eff_hold_dc_candidates()
            )
            if not dc_candidates:
                raise EpochStale(
                    f"notice {notice_id!r}: the cap moved under the hold "
                    f"— the signed audience is {srow[0]} people and "
                    f"E9.2's cap is now {cap}; the operator's stop order "
                    "stops held sends too")
            _verify_or_consume_hold_dc(
                dc_candidates,
                explicit=dc_explicit,
                from_consumed_query=dc_from_consumed,
            )
            over_cap_dc_verified = True
        agg_decision, effective_now = check_windowed_aggregate_cap(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            cap=cap,
            window_seconds=window_seconds,
            window_clock=window_clock,
            include_live_claims=True,
            thaw_only=True,
            **({"dual_control_authorized": True}
               if over_cap_dc_verified else {}),
        )
        dc_hold_exc: EpochStale | None = None
        if not agg_decision.allowed and not cand_two_human and not over_cap_dc_verified:
            dc_candidates, dc_explicit, dc_from_consumed = (
                _resolve_eff_hold_dc_candidates()
            )
            if dc_candidates:
                try:
                    _verify_or_consume_hold_dc(
                        dc_candidates,
                        explicit=dc_explicit,
                        from_consumed_query=dc_from_consumed,
                        eff_now=effective_now,
                    )
                except EpochStale as exc:
                    # Side-Kick R1 [P1-2]: still stamp #655 sticky
                    # aggregate_cap_hold below before raising EpochStale so
                    # an invalid/mismatched DC grant never skips the hold.
                    dc_hold_exc = exc
                else:
                    over_cap_dc_verified = True
                    agg_decision, effective_now = check_windowed_aggregate_cap(
                        cur,
                        tenant_id=tenant_id,
                        notice_id=notice_id,
                        cap=cap,
                        window_seconds=window_seconds,
                        window_clock=window_clock,
                        include_live_claims=True,
                        thaw_only=True,
                        dual_control_authorized=True,
                    )
        if not agg_decision.allowed:
            if fresh_dc_consumed:
                # Roll back fresh DC consumption inside the tx rather than
                # committing a consumed grant beside a refusal.
                raise AggregateCapExceeded(
                    agg_decision.reason or "rolling-window aggregate cap exceeded",
                    decision=agg_decision,
                )
            if should_stamp_aggregate_cap_hold(agg_decision):
                stamp_aggregate_cap_hold(
                    cur,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    decision=agg_decision,
                    held_at=effective_now,
                    approval_id=str(approval_id) if approval_id else None,
                    expected_state="queued_hold",
                )
                needs_fictional_lock = True
            if dc_hold_exc is not None:
                cap_refusal = dc_hold_exc
            else:
                cap_refusal = AggregateCapExceeded(
                    agg_decision.reason or "rolling-window aggregate cap exceeded",
                    decision=agg_decision,
                )
        else:
            effective_two_human = cand_two_human or over_cap_dc_verified
            vetted_delivery_ids = (
                None
                if (effective_two_human or cand_harm_correction)
                else agg_decision.vetted_delivery_ids
            )
            should_stamp = _eval_should_stamp(effective_now)
            if (
                should_stamp
                and not effective_two_human
                and not cand_harm_correction
                and _eval_notice_sendable()
            ):
                thaw_lease_id = stamp_notice_thaw(
                    cur,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    thawed_at=effective_now,
                    window_seconds=window_seconds,
                    vetted_delivery_ids=vetted_delivery_ids,
                )
                needs_fictional_lock = True
        # #2299 + [P1-1]: acquire `spine.tenants FOR SHARE` strictly LAST in
        # the transaction (after all DC locks and outbox writes) so a live
        # cutover raises `NotFictional` and rolls back the whole transaction.
        if fictional_only and needs_fictional_lock:
            _require_fictional(cur, tenant_id=tenant_id, lock=True)
    if cap_refusal is not None:
        raise cap_refusal
    if return_vetted:
        return ThawGrant(
            lease_id=thaw_lease_id,
            vetted_delivery_ids=vetted_delivery_ids,
        )
    return thaw_lease_id


def renew_notice_thaw(conn, *, tenant_id: str, notice_id: str, lease_id: str,
                      window_clock: datetime | None = None,
                      fictional_only: bool = False) -> None:
    """Renew an active thaw lease mid-drive, or re-verify the rolling
    aggregate cap fail-closed if the lease lapsed (#655)."""
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    cap_refusal: AggregateCapExceeded | None = None
    with conn.transaction(), conn.cursor() as cur:
        _assert_tx_read_committed(cur)
        assert_session_tenant(cur, tenant_id)
        fictional_only = _require_exact_bool_strict(
            fictional_only, label="fictional_only"
        )
        if window_clock is not None:
            window_clock = _validate_exact_utc_datetime(
                window_clock, label="window_clock"
            )
        _validate_lease_id(lease_id, allow_none=False)
        try:
            notice_id = _canonical_pg_uuid(
                notice_id, field="notice_id", allow_space_pad=True
            )
        except ValueError as exc:
            raise EpochStale(str(exc)) from None
        lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
        cap_refusal = renew_notice_thaw_cur(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            lease_id=lease_id,
            window_clock=window_clock,
        )
        if fictional_only:
            # #2299: lock `advisory_lock -> outbox -> tenants FOR SHARE`
            # unconditionally inside the transaction so a concurrent
            # synthetic -> live cutover rolls back any thaw_at renewal,
            # lapsed-lease re-stamp, or sticky aggregate_cap_hold write and
            # raises NotFictional before any fictional wire socket opens.
            _require_fictional(cur, tenant_id=tenant_id, lock=True)
    if cap_refusal is not None:
        raise cap_refusal


def clear_notice_thaw(conn, *, tenant_id: str, notice_id: str,
                      lease_id: str | None) -> None:
    """Release this worker's thaw lease token on drive exit (#655).

    Returns silently when the connection is already closed or in
    `TransactionStatus.UNKNOWN` (the bounded `THAW_LEASE_SECONDS` lease
    expires automatically) so cleanup never masks an `OperationalError`.
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    if lease_id is None:
        return
    if (getattr(conn, "closed", False) is True
            or getattr(getattr(conn, "info", None), "transaction_status", None)
            is psycopg.pq.TransactionStatus.UNKNOWN):
        return
    _assert_connection_contract(conn)
    with conn.transaction(), conn.cursor() as cur:
        _assert_tx_read_committed(cur)
        assert_session_tenant(cur, tenant_id)
        _validate_lease_id(lease_id, allow_none=False)
        notice_id = _canonical_pg_uuid(notice_id, field="notice_id")
        lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
        _clear_notice_thaw_cur(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            lease_id=lease_id,
        )


def _canonical(epoch: dict) -> str:
    """The comparison form. Sorted so two equal epochs compare equal
    whatever order they were built in — the same property the snapshot
    commitment needed, for the same reason."""
    missing = [c for c in EPOCH_COMPONENTS if c not in epoch]
    if missing:
        raise EpochStale(
            f"this epoch omits {missing}, which §5.7 names: a claimant "
            f"comparing it would find no difference on an axis it never "
            f"looked at, and proceed")
    return json.dumps(epoch, sort_keys=True, separators=(",", ":"))


def _notice_of(payload, outbox_id: str) -> str:
    """**§5.7 MAKES THE OUTBOX THE RAIL FOR *ALL* EXTERNAL SIDE
    EFFECTS**, and this module assumed every row was a notice dispatch.
    A door fed it a `workorder.push` and got `KeyError: 'notice_id'` —
    an untyped crash out of a module whose whole contract is failing
    closed with a typed exception, so a caller's `except EpochStale`
    would not catch it."""
    # **PRESENCE IS NOT A TYPE, AND THIS IS THE THIRD TIME A WITNESS OF
    # MINE STOPPED AT THE EXACT SHAPE A DOOR DEMONSTRATED.** The first
    # version checked only that `notice_id` was truthy, so
    # `"not-a-uuid"`, `12345`, `{"id": ...}` and `["a"]` all sailed past
    # and crashed UNTYPED in psycopg — `InvalidTextRepresentation`,
    # `UndefinedFunction`, `cannot adapt type 'dict'` — escaping the
    # `except EpochStale` this module's whole contract rests on. §5.7
    # wants a poison event to *"quarantine and page rather than retrying
    # forever"*, and with no dead-letter (declared) an untyped crash on
    # a poison payload is an unbounded crash loop.
    notice_id = payload.get("notice_id") if isinstance(payload, dict) else None
    # The `isinstance` is SUBSUMED by the uuid validation below — every
    # non-string that reaches `uuid.UUID()` raises into the same except
    # clause, so a sabotage removing this check survives (measured).
    # Kept because refusing by INSPECTION beats refusing by exception,
    # and said here rather than left to read as a load-bearing guard.
    lawful = isinstance(notice_id, str) and bool(notice_id)
    canonical_id = None
    if lawful:
        try:
            # **A STRING IS NOT A UUID, and the type check alone let
            # `"not-a-uuid"` through to crash in psycopg** — the exact
            # residual a door named after the type check landed. Use the
            # exact same UUID grammar (`canonical_notice_id`) as SQL so
            # Python and PostgreSQL `::uuid` never diverge.
            canonical_id = canonical_notice_id(notice_id)
        except (ValueError, AttributeError, TypeError):
            lawful = False
    if not lawful or canonical_id is None:
        shape = (sorted(payload) if isinstance(payload, dict)
                 else type(payload).__name__)
        raise EpochStale(
            f"outbox item {outbox_id!r} is not a notice dispatch "
            f"({shape}): this fence authorizes notice sends, and §5.7's "
            f"rail carries other side effects it must not pretend to "
            f"have checked")
    return canonical_id


#: **TWO OF THE THREE CONTRACT ASSERTS ARE REDUNDANT, AND A DOOR
#: MEASURED IT.** Removing `current_epoch`'s assert is caught; removing
#: BOTH entry-point asserts leaves the suite green, because every write
#: path reaches `current_epoch`. They are kept for the same reason the
#: claimant check is: a caller meets the contract at the door it knocked
#: on, not three frames in. **Said here rather than left to read as
#: three independent guards.**


def _stamp_aggregate_cap_hold_on_epoch_stale(
    conn,
    *,
    tenant_id: str,
    notice_id: str,
    outbox_id: str,
    window_clock: datetime | None,
    fictional_only: bool,
) -> None:
    """When `claim_for_send()` fails with `_DualControlEpochStale` while a
    caller-supplied `dual_control_request_id` was provided (e.g. bogus,
    mismatched, or expired grant on a rolling-window breach), re-verify under
    `lock_tenant_aggregate_cap` that the notice is still approved/unexpired,
    no send freeze is live, and the rolling-window aggregate cap is currently
    breached, then stamp the sticky `#655` `aggregate_cap_hold` before the
    original `_DualControlEpochStale` escapes.

    Never masks the original exception (except `NotFictional` when
    `fictional_only=True` races a live cutover, which rolls back the stamp).
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    with conn.transaction(), conn.cursor() as cur:
        _assert_tx_read_committed(cur)
        assert_session_tenant(cur, tenant_id)
        fictional_only = _require_exact_bool_strict(
            fictional_only, label="fictional_only"
        )
        if window_clock is not None:
            window_clock = _validate_exact_utc_datetime(
                window_clock, label="window_clock"
            )
        notice_id = _canonical_pg_uuid(notice_id, field="notice_id")
        outbox_id = _canonical_pg_uuid(outbox_id, field="outbox_id")
        lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
        cur.execute(
            "SELECT state, approval_id, "
            "(expiry IS NOT NULL AND expiry <= clock_timestamp()) AS expired "
            "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
            (tenant_id, notice_id),
        )
        arow = cur.fetchone()
        if (
            arow is None
            or arow[0] != "approved"
            or arow[1] is None
            or (len(arow) >= 3 and bool(arow[2]))
        ):
            return
        cur.execute(
            "SELECT policy_key, value, version FROM spine.send_policy "
            "WHERE policy_key IN ('global_send_freeze','blast_radius_cap')"
        )
        prows = {k: v for k, v, _ in cur.fetchall()}
        gfreeze = prows.get("global_send_freeze")
        if (
            not isinstance(gfreeze, dict)
            or not isinstance(gfreeze.get("frozen"), bool)
            or gfreeze["frozen"]
        ):
            return
        cur.execute(
            "SELECT frozen, version FROM spine.tenant_send_freeze "
            "WHERE tenant_id = %s",
            (tenant_id,),
        )
        trow = cur.fetchone()
        if trow and bool(trow[0]):
            return
        try:
            cap, window_seconds, _ = read_cap_policy(cur)
            fresh_dec, effective_now = check_windowed_aggregate_cap(
                cur,
                tenant_id=tenant_id,
                notice_id=notice_id,
                cap=cap,
                window_seconds=window_seconds,
                window_clock=window_clock,
                include_live_claims=True,
            )
        except (ValueError, EpochStale):
            return
        if not fresh_dec.allowed and should_stamp_aggregate_cap_hold(fresh_dec):
            stamp_aggregate_cap_hold(
                cur,
                tenant_id=tenant_id,
                outbox_id=outbox_id,
                decision=fresh_dec,
                held_at=effective_now,
                approval_id=str(arow[1]),
                expected_state="pending",
            )
            if fictional_only:
                _require_fictional(cur, tenant_id=tenant_id, lock=True)


def claim_for_send(conn, *, tenant_id: str, outbox_id: str, claimant: str,
                   lease_seconds: int, fictional_only: bool = False,
                   window_clock: datetime | None = None,
                   dual_control_request_id: str | None = None,
                   dual_control_now: datetime | None = None,
                   dual_control_zone: str | None = None) -> dict:
    """Take a single-claimant lease and PIN the epoch inside the claim.

    `0002`'s `lease_shape` CHECK already requires a claimed row to carry
    claimant + expiry + epoch together, so the pin is not optional here
    — the database refuses a claim without one.
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        fictional_only = _require_exact_bool_strict(
            fictional_only, label="fictional_only"
        )
        if dual_control_zone is not None:
            raise ValueError(
                "over_cap_send is campus-wide and does not accept dual_control_zone"
            )
        if dual_control_now is not None:
            dual_control_now = _validate_exact_utc_datetime(
                dual_control_now, label="dual_control_now"
            )
        if window_clock is not None:
            window_clock = _validate_exact_utc_datetime(
                window_clock, label="window_clock"
            )
        outbox_id = _canonical_pg_uuid(outbox_id, field="outbox_id")
        if type(lease_seconds) is not int:
            raise ValueError("lease_seconds must be an exact int")
        _dual_control._resolve_executor_actor(
            conn,
            tenant_id=tenant_id,
            executor=claimant,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            require_human=False,
            lock_roles=False,
        )
        cur.execute("SELECT payload_ref FROM spine.outbox WHERE "
                    "tenant_id = %s AND outbox_id = %s",
                    (tenant_id, outbox_id))
        row = cur.fetchone()
    if row is None:
        raise EpochStale(f"no outbox item {outbox_id!r} in this tenant")
    notice_id = _notice_of(row[0], outbox_id)
    epoch_kwargs: dict = {}
    if window_clock is not None:
        epoch_kwargs["window_clock"] = window_clock
    if dual_control_request_id is not None:
        epoch_kwargs["dual_control_request_id"] = dual_control_request_id
        epoch_kwargs["dual_control_now"] = dual_control_now
        epoch_kwargs["dual_control_zone"] = None
    try:
        epoch = current_epoch(conn, tenant_id=tenant_id,
                              notice_id=notice_id, **epoch_kwargs)
    except AggregateCapExceeded:
        # #2618: NEVER stamp a sticky aggregate_cap_hold from the stale
        # unlocked `current_epoch()` decision. Re-verify `notices.state =
        # 'approved'`, re-read `read_cap_policy(cur)`, and re-run
        # `check_windowed_aggregate_cap(cur, ...)` under
        # `lock_tenant_aggregate_cap()`. If the cap rose or window slid so the
        # re-check now passes, stamp nothing and proceed cleanly.
        recheck_allowed = False
        fresh_refusal: EpochStale | None = None
        with conn.transaction(), conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
            cur.execute(
                "SELECT state, approval_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id),
            )
            arow = cur.fetchone()
            if arow is None or arow[0] != "approved" or arow[1] is None:
                fresh_refusal = EpochStale(
                    f"notice {notice_id!r} is no longer 'approved' — "
                    "refusing to stamp aggregate_cap_hold from a stale read"
                )
            else:
                try:
                    cap, window_seconds, _ = read_cap_policy(cur)
                except ValueError as pexc:
                    fresh_refusal = EpochStale(str(pexc))
                else:
                    fresh_dec, effective_now = check_windowed_aggregate_cap(
                        cur,
                        tenant_id=tenant_id,
                        notice_id=notice_id,
                        cap=cap,
                        window_seconds=window_seconds,
                        window_clock=window_clock,
                        include_live_claims=True,
                    )
                    if fresh_dec.allowed:
                        recheck_allowed = True
                    else:
                        if should_stamp_aggregate_cap_hold(fresh_dec):
                            stamp_aggregate_cap_hold(
                                cur,
                                tenant_id=tenant_id,
                                outbox_id=outbox_id,
                                decision=fresh_dec,
                                held_at=effective_now,
                                approval_id=str(arow[1]),
                                expected_state="pending",
                            )
                            if fictional_only:
                                _require_fictional(
                                    cur, tenant_id=tenant_id, lock=True
                                )
                        fresh_refusal = AggregateCapExceeded(
                            fresh_dec.reason
                            or "rolling-window aggregate cap exceeded",
                            decision=fresh_dec,
                        )
        if fresh_refusal is not None:
            raise fresh_refusal
        if recheck_allowed:
            try:
                epoch = current_epoch(
                    conn, tenant_id=tenant_id, notice_id=notice_id, **epoch_kwargs
                )
            except _DualControlEpochStale:
                if dual_control_request_id is not None:
                    _stamp_aggregate_cap_hold_on_epoch_stale(
                        conn,
                        tenant_id=tenant_id,
                        notice_id=notice_id,
                        outbox_id=outbox_id,
                        window_clock=window_clock,
                        fictional_only=fictional_only,
                    )
                raise
    except _DualControlEpochStale:
        if dual_control_request_id is not None:
            _stamp_aggregate_cap_hold_on_epoch_stale(
                conn,
                tenant_id=tenant_id,
                notice_id=notice_id,
                outbox_id=outbox_id,
                window_clock=window_clock,
                fictional_only=fictional_only,
            )
        raise

    cap_refusal: EpochStale | None = None
    claimed = False
    for _attempt in range(2):
        cap_refusal = None
        claimed = False
        need_dc_pin = False
        expected_approval_id = (
            epoch.get("approval", {}).get("approval_id")
            if isinstance(epoch, dict) and isinstance(epoch.get("approval"), dict)
            else None
        )
        claim_dc_authorized = bool(
            isinstance(epoch, dict)
            and isinstance(epoch.get("policy_cap"), dict)
            and epoch["policy_cap"].get("dual_control_request_id")
        )
        # #655 + #2299: wrap the per-tenant aggregate-cap serialization,
        # `pending -> claimed` UPDATE, and (when `fictional_only`) `SELECT
        # synthetic ... FOR SHARE` (`advisory_lock -> outbox -> tenants`, acyclic)
        # in one transaction so a concurrent synthetic -> live cutover rolls back
        # the claim and leaves the outbox row `pending`.
        with conn.transaction(), conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
            _dual_control._resolve_executor_actor(
                conn,
                tenant_id=tenant_id,
                executor=claimant,
                power_kind=_dual_control.POWER_OVER_CAP_SEND,
                require_human=False,
                lock_roles=True,
            )
            cur.execute(
                "SELECT state, approval_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id),
            )
            arow = cur.fetchone()
            if (
                arow is None
                or arow[0] != "approved"
                or arow[1] is None
                or (
                    expected_approval_id is not None
                    and str(arow[1]) != expected_approval_id
                )
            ):
                cap_refusal = EpochStale(
                    f"notice {notice_id!r} is no longer 'approved' with its "
                    "pinned approval — refusing to claim or stamp "
                    "aggregate_cap_hold"
                )
            else:
                try:
                    cap, window_seconds, _ = read_cap_policy(cur)
                except ValueError as exc:
                    cap_refusal = EpochStale(str(exc))
                else:
                    decision, effective_now = check_windowed_aggregate_cap(
                        cur,
                        tenant_id=tenant_id,
                        notice_id=notice_id,
                        cap=cap,
                        window_seconds=window_seconds,
                        window_clock=window_clock,
                        include_live_claims=True,
                        **({"dual_control_authorized": True}
                           if claim_dc_authorized else {}),
                    )
                    if not decision.allowed:
                        if (
                            dual_control_request_id is not None
                            and not claim_dc_authorized
                            and _attempt == 0
                        ):
                            # Live-claim concurrency or a `claimed -> executed`
                            # race breached the rolling-window cap after the
                            # unlocked `current_epoch()` check. Exit the tx
                            # WITHOUT stamping a sticky aggregate_cap_hold,
                            # verify & pin the caller's over_cap_send grant,
                            # and re-enter the locked claim transaction.
                            need_dc_pin = True
                        else:
                            if should_stamp_aggregate_cap_hold(decision):
                                stamp_aggregate_cap_hold(
                                    cur,
                                    tenant_id=tenant_id,
                                    outbox_id=outbox_id,
                                    decision=decision,
                                    held_at=effective_now,
                                    approval_id=str(arow[1]),
                                    expected_state="pending",
                                )
                                if fictional_only:
                                    _require_fictional(cur, tenant_id=tenant_id, lock=True)
                            cap_refusal = AggregateCapExceeded(
                                decision.reason or "rolling-window aggregate cap exceeded",
                                decision=decision,
                            )
                    else:
                        cur.execute(
                            "UPDATE spine.outbox SET state = 'claimed', claimant = %s, "
                            "claimed_at = clock_timestamp(), "
                            "lease_expires_at = clock_timestamp() + "
                            "make_interval(secs => %s), claimed_epoch = %s "
                            "WHERE tenant_id = %s AND outbox_id = %s "
                            "AND state = 'pending'",
                            (claimant, lease_seconds, json.dumps(epoch), tenant_id,
                             outbox_id))
                        claimed = (cur.rowcount == 1)
                        if claimed and fictional_only:
                            _require_fictional(cur, tenant_id=tenant_id, lock=True)
        if need_dc_pin:
            try:
                epoch = current_epoch(
                    conn,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    _pin_dual_control=True,
                    **epoch_kwargs,
                )
            except _DualControlEpochStale:
                if dual_control_request_id is not None:
                    _stamp_aggregate_cap_hold_on_epoch_stale(
                        conn,
                        tenant_id=tenant_id,
                        notice_id=notice_id,
                        outbox_id=outbox_id,
                        window_clock=window_clock,
                        fictional_only=fictional_only,
                    )
                raise
            continue
        break
    if cap_refusal is not None:
        raise cap_refusal
    if not claimed:
        raise EpochStale(
            f"outbox item {outbox_id!r} was not pending: a claim is a "
            f"single-claimant lease and someone else holds it")
    return epoch


def _has_valid_unpinned_over_cap_grant_in_tx(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    dual_control_request_id: str | None,
    dual_control_now: datetime | None,
) -> bool:
    """Return True iff `dual_control_request_id` is a valid, live, countersigned
    campus-wide `over_cap_send` grant bound to `(tenant_id, notice_id)` inside
    the caller's active `READ COMMITTED` transaction (without consuming it)."""
    if dual_control_request_id is None:
        return False
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    notice_id = _canonical_pg_uuid(notice_id, field="notice_id")
    if dual_control_now is not None:
        dual_control_now = _validate_exact_utc_datetime(
            dual_control_now, label="dual_control_now"
        )
    try:
        canon_dc_id = _dual_control.validate_request_id(dual_control_request_id)
    except ValueError:
        return False
    cur.execute(
        "SELECT s.recipient_count, a.rendering_hash "
        "FROM spine.notices n "
        "JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id "
        " AND a.card_id = n.card_id "
        " AND a.approval_id = n.approval_id "
        "JOIN spine.impact_snapshots s "
        "  ON s.tenant_id = n.tenant_id "
        " AND s.card_id = n.card_id "
        " AND s.harm_correction = n.harm_correction "
        f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
        "WHERE n.tenant_id = %s AND n.notice_id = %s",
        (tenant_id, notice_id),
    )
    dc_meta = cur.fetchone()
    if dc_meta is None or dc_meta[0] is None or dc_meta[1] is None:
        return False
    try:
        dc_target, dc_payload = _dual_control.build_over_cap_send_payload(
            notice_id=notice_id,
            recipient_count=int(dc_meta[0]),
            artifact_hash=bytes(dc_meta[1]),
            zone=None,
        )
        _dual_control._require_dual_control_in_tx(
            cur.connection,
            tenant_id=tenant_id,
            request_id=canon_dc_id,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            target_ref=dc_target,
            action_payload=dc_payload,
            now=dual_control_now,
            zone=None,
        )
    except _roles.ShieldSeatRefused:
        raise
    except (ValueError, PermissionError):
        return False
    return True


def prepare_proceed_to_wire(conn, *, tenant_id: str, outbox_id: str,
                            claimant: str,
                            window_clock: datetime | None = None,
                            fictional_only: bool = False,
                            dual_control_request_id: str | None = None,
                            dual_control_now: datetime | None = None,
                            dual_control_zone: str | None = None) -> tuple[str, dict]:
    """Pre-transaction epoch validation for `proceed_to_wire` and `run_send`'s
    atomic fictional-enclosure mint (#2299). Verifies connection contract,
    live claim ownership, and epoch equality (recording any durable Gate-6
    aggregate-cap hold and releasing on `EpochStale`), and returns
    `(notice_id, now_epoch)`."""
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        fictional_only = _require_exact_bool_strict(
            fictional_only, label="fictional_only"
        )
        if dual_control_zone is not None:
            raise ValueError(
                "over_cap_send is campus-wide and does not accept dual_control_zone"
            )
        if dual_control_now is not None:
            dual_control_now = _validate_exact_utc_datetime(
                dual_control_now, label="dual_control_now"
            )
        if window_clock is not None:
            window_clock = _validate_exact_utc_datetime(
                window_clock, label="window_clock"
            )
        outbox_id = _canonical_pg_uuid(outbox_id, field="outbox_id")
        if type(claimant) is not str or not claimant:
            raise ValueError("claimant must be a non-empty exact str")
        cur.execute("SELECT payload_ref, claimed_epoch, state, claimant "
                    "FROM spine.outbox WHERE tenant_id = %s AND "
                    "outbox_id = %s", (tenant_id, outbox_id))
        row = cur.fetchone()
    if row is None:
        raise EpochStale(f"no outbox item {outbox_id!r} in this tenant")
    payload, pinned, state, holder = row
    notice_id = _notice_of(payload, outbox_id)     # refuse a non-notice rail item
    # **THIS CHECK AND THE NOTICE RE-READ ABOVE ARE COURTESY, NOT THE
    # LOCK — measured, and said rather than left to read as guards.**
    # Sabotaging either one leaves the suite green, because the FENCE
    # below catches the same cases: its WHERE clause carries
    # `o.claimant = %(c)s` and re-derives the notice's approval state.
    # They earn their place by giving a caller a sentence instead of a
    # bare "rowcount 0", and by failing before any work is done. **The
    # fence is what makes them unnecessary, which is the right order for
    # a lock and its courtesies.**
    if state != "claimed" or holder != claimant:
        raise EpochStale(
            f"outbox item {outbox_id!r} is {state!r} held by {holder!r}, "
            f"not a live claim of {claimant!r}")

    pinned_approval_id = (
        pinned.get("approval", {}).get("approval_id")
        if isinstance(pinned, dict) and isinstance(pinned.get("approval"), dict)
        else None
    )
    pinned_dc_id = (
        pinned.get("policy_cap", {}).get("dual_control_request_id")
        if isinstance(pinned, dict) and isinstance(pinned.get("policy_cap"), dict)
        else None
    )
    if (
        dual_control_request_id is not None
        and pinned_dc_id is not None
    ):
        try:
            canon_caller_dc = _dual_control.validate_request_id(dual_control_request_id)
            canon_pinned_dc = _dual_control.validate_request_id(pinned_dc_id)
        except ValueError as exc:
            _release(conn, tenant_id, outbox_id, claimant)
            raise EpochStale(
                f"invalid dual_control_request_id: {exc}"
            ) from exc
        if canon_caller_dc != canon_pinned_dc:
            _release(conn, tenant_id, outbox_id, claimant)
            raise EpochStale(
                "dual_control_request_id does not match the claimed epoch's pinned grant"
            )

    # R2-F1: Only use/consume dual control when the claimed epoch actually
    # pinned an over-cap dual-control grant. Never burn a caller-supplied
    # dual_control_request_id on an under-cap send (`pinned_dc_id is None`).
    # Recompute. `current_epoch` itself refuses a notice that is no
    # longer approved, which is the independent re-read.
    epoch_kwargs: dict = {}
    if window_clock is not None:
        epoch_kwargs["window_clock"] = window_clock
    if pinned_dc_id is not None:
        epoch_kwargs["dual_control_request_id"] = pinned_dc_id
        epoch_kwargs["dual_control_now"] = dual_control_now
        epoch_kwargs["dual_control_zone"] = None
        epoch_kwargs["_pin_dual_control"] = True
    try:
        now_epoch = current_epoch(conn, tenant_id=tenant_id,
                                  notice_id=notice_id, **epoch_kwargs)
    except AggregateCapExceeded:
        # #2618: re-verify notice state, policy cap, and aggregate cap under
        # `lock_tenant_aggregate_cap()` before stamping any sticky hold.
        recheck_allowed = False
        fresh_refusal: EpochStale | None = None
        try:
            with conn.transaction(), conn.cursor() as cur:
                _assert_tx_read_committed(cur)
                assert_session_tenant(cur, tenant_id)
                lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
                cur.execute(
                    "SELECT state, approval_id FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id),
                )
                arow = cur.fetchone()
                if (
                    arow is None
                    or arow[0] != "approved"
                    or arow[1] is None
                    or (
                        pinned_approval_id is not None
                        and str(arow[1]) != pinned_approval_id
                    )
                ):
                    fresh_refusal = EpochStale(
                        f"notice {notice_id!r} is no longer 'approved' with "
                        "its pinned approval — refusing to stamp "
                        "aggregate_cap_hold from a stale read"
                    )
                else:
                    try:
                        cap, window_seconds, _ = read_cap_policy(cur)
                    except ValueError as pexc:
                        fresh_refusal = EpochStale(str(pexc))
                    else:
                        fresh_dec, effective_now = check_windowed_aggregate_cap(
                            cur,
                            tenant_id=tenant_id,
                            notice_id=notice_id,
                            cap=cap,
                            window_seconds=window_seconds,
                            window_clock=window_clock,
                            include_live_claims=False,
                        )
                        if fresh_dec.allowed:
                            recheck_allowed = True
                        elif (
                            pinned_dc_id is None
                            and dual_control_request_id is not None
                            and _has_valid_unpinned_over_cap_grant_in_tx(
                                cur,
                                tenant_id=tenant_id,
                                notice_id=notice_id,
                                dual_control_request_id=dual_control_request_id,
                                dual_control_now=dual_control_now,
                            )
                        ):
                            # [P2-4]: Under-cap claim raced a cap drop or sibling
                            # commit while caller holds a valid countersigned
                            # over_cap_send grant. Release as EpochStale WITHOUT
                            # stamping a sticky aggregate_cap_hold so the retry
                            # claims cleanly with the grant pinned.
                            fresh_refusal = EpochStale(
                                "the authorization cap moved after an under-cap "
                                "claim; release to re-claim with "
                                "dual_control_request_id pinned"
                            )
                        else:
                            if should_stamp_aggregate_cap_hold(fresh_dec):
                                stamp_aggregate_cap_hold(
                                    cur,
                                    tenant_id=tenant_id,
                                    outbox_id=outbox_id,
                                    decision=fresh_dec,
                                    held_at=effective_now,
                                    approval_id=pinned_approval_id or str(arow[1]),
                                    claimant=claimant,
                                )
                                if fictional_only:
                                    _require_fictional(
                                        cur, tenant_id=tenant_id, lock=True
                                    )
                            fresh_refusal = AggregateCapExceeded(
                                fresh_dec.reason
                                or "rolling-window aggregate cap exceeded",
                                decision=fresh_dec,
                            )
        except (EpochStale, NotFictional, _roles.ShieldSeatRefused, PermissionError):
            _release(conn, tenant_id, outbox_id, claimant)
            raise
        if fresh_refusal is not None:
            _release(conn, tenant_id, outbox_id, claimant)
            raise fresh_refusal
        if recheck_allowed:
            try:
                now_epoch = current_epoch(
                    conn, tenant_id=tenant_id, notice_id=notice_id,
                    **epoch_kwargs
                )
            except (EpochStale, _roles.ShieldSeatRefused, PermissionError):
                _release(conn, tenant_id, outbox_id, claimant)
                raise
    except (EpochStale, _roles.ShieldSeatRefused, PermissionError):
        _release(conn, tenant_id, outbox_id, claimant)
        raise
    if _canonical(now_epoch) != _canonical(pinned):
        _release(conn, tenant_id, outbox_id, claimant)
        raise EpochStale(
            f"the authorization epoch moved between claim and wire "
            f"(approval, freeze, cap or release): outbox {outbox_id!r} "
            f"fails closed back to re-validation before the wire")
    return notice_id, now_epoch


def proceed_to_wire_in_tx(cur, *, tenant_id: str, outbox_id: str,
                          claimant: str, notice_id: str,
                          pinned_approval_id: str | None = None,
                          window_clock: datetime | None = None,
                          fictional_only: bool = False,
                          pinned_dc_id: str | None = None,
                          dual_control_request_id: str | None = None,
                          dual_control_now: datetime | None = None) -> AggregateCapExceeded | None:
    """Execute Gate 6's serialized rolling-window aggregate-cap check (#655)
    and the compare-and-proceed `claimed -> executed` fence on `cur` inside
    the caller's open transaction (#2299).

    Returns `AggregateCapExceeded` (without raising inside the transaction)
    when the rolling-window cap refuses so the caller commits any durable
    `aggregate_cap_hold` (fenced by `_require_fictional(..., lock=True)` when
    `fictional_only`), skips dispatch/mint writes, and calls `_release()`
    before raising. Raises `EpochStale` if the policy row is invalid or the
    fence does not match; the caller rolls back and calls `_release()` outside
    the transaction."""
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_in_read_committed_tx(cur)
    assert_session_tenant(cur, tenant_id)
    fictional_only = _require_exact_bool_strict(
        fictional_only, label="fictional_only"
    )
    if dual_control_now is not None:
        dual_control_now = _validate_exact_utc_datetime(
            dual_control_now, label="dual_control_now"
        )
    if window_clock is not None:
        window_clock = _validate_exact_utc_datetime(
            window_clock, label="window_clock"
        )
    outbox_id = _canonical_pg_uuid(outbox_id, field="outbox_id")
    notice_id = _canonical_pg_uuid(notice_id, field="notice_id")
    if type(claimant) is not str or not claimant:
        raise ValueError("claimant must be a non-empty exact str")
    if pinned_approval_id is not None:
        pinned_approval_id = _canonical_pg_uuid(
            pinned_approval_id, field="pinned_approval_id"
        )
    # Per-tenant serialization inside the DB transaction (#655):
    # two concurrent workers racing on two sibling notices cannot both
    # pass the rolling-window aggregate cap.
    lock_tenant_aggregate_cap(cur, tenant_id=tenant_id)
    cur.execute(
        "SELECT state, approval_id FROM spine.notices "
        "WHERE tenant_id = %s AND notice_id = %s",
        (tenant_id, notice_id),
    )
    arow = cur.fetchone()
    if (
        arow is None
        or arow[0] != "approved"
        or arow[1] is None
        or (
            pinned_approval_id is not None
            and str(arow[1]) != pinned_approval_id
        )
    ):
        raise EpochStale(
            f"notice {notice_id!r} is no longer 'approved' with its pinned "
            "approval — refusing to proceed or stamp aggregate_cap_hold"
        )
    try:
        cap, window_seconds, _ = read_cap_policy(cur)
    except ValueError as exc:
        raise EpochStale(str(exc)) from None
    decision, effective_now = check_windowed_aggregate_cap(
        cur,
        tenant_id=tenant_id,
        notice_id=notice_id,
        cap=cap,
        window_seconds=window_seconds,
        window_clock=window_clock,
        include_live_claims=False,
        **({"dual_control_authorized": True}
           if pinned_dc_id is not None else {}),
    )
    if not decision.allowed:
        if (
            pinned_dc_id is None
            and dual_control_request_id is not None
            and _has_valid_unpinned_over_cap_grant_in_tx(
                cur,
                tenant_id=tenant_id,
                notice_id=notice_id,
                dual_control_request_id=dual_control_request_id,
                dual_control_now=dual_control_now,
            )
        ):
            # [P2-4]: Under-cap claim raced a cap drop or sibling commit while
            # caller holds a valid countersigned over_cap_send grant. Release
            # as EpochStale WITHOUT stamping a sticky aggregate_cap_hold so the
            # caller's retry claims cleanly with the grant pinned.
            raise EpochStale(
                "the authorization cap moved after an under-cap claim; release "
                "to re-claim with dual_control_request_id pinned"
            )
        if should_stamp_aggregate_cap_hold(decision):
            stamp_aggregate_cap_hold(
                cur,
                tenant_id=tenant_id,
                outbox_id=outbox_id,
                decision=decision,
                held_at=effective_now,
                approval_id=pinned_approval_id,
                claimant=claimant,
            )
            if fictional_only:
                _require_fictional(cur, tenant_id=tenant_id, lock=True)
        return AggregateCapExceeded(
            decision.reason or "rolling-window aggregate cap exceeded",
            decision=decision,
        )

    dc_by = claimant
    if pinned_dc_id is not None:
        # R2-F1: Atomically consume the pinned over-cap dual-control grant AND
        # transition spine.outbox to `executed` inside the caller's open
        # transaction. If the outbox fence fails (e.g. expired lease), raising
        # EpochStale rolls back BOTH `state='consumed'` and `spine.event_staging`.
        cur.execute(
            "SELECT s.recipient_count, a.rendering_hash "
            "FROM spine.notices n "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id "
            " AND a.card_id = n.card_id "
            " AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id "
            " AND s.card_id = n.card_id "
            " AND s.harm_correction = n.harm_correction "
            f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id),
        )
        dc_meta = cur.fetchone()
        if dc_meta is None or dc_meta[0] is None or dc_meta[1] is None:
            raise EpochStale(
                "cannot resolve signed audience or rendering_hash for over-cap "
                "dual-control consumption"
            )
        try:
            dc_target, dc_payload = _dual_control.build_over_cap_send_payload(
                notice_id=notice_id,
                recipient_count=int(dc_meta[0]),
                artifact_hash=bytes(dc_meta[1]),
                zone=None,
            )
            # Pass `now=dual_control_now` directly so `_consume_dual_control_in_tx`
            # evaluates `clock_timestamp()` AFTER acquiring all locks when
            # `dual_control_now is None` (#3215).
            consumed_dc = _dual_control._consume_dual_control_in_tx(
                cur.connection,
                tenant_id=tenant_id,
                request_id=pinned_dc_id,
                power_kind=_dual_control.POWER_OVER_CAP_SEND,
                target_ref=dc_target,
                action_payload=dc_payload,
                executed_by_ref=claimant,
                now=dual_control_now,
                zone=None,
            )
        except _roles.ShieldSeatRefused:
            raise
        except (ValueError, PermissionError) as exc:
            raise EpochStale(
                f"over-cap dual-control consumption refused before wire: {exc}"
            ) from exc
        dc_by = consumed_dc.consumed_by_ref
    else:
        # #3247 (Side-Kick R1 [P1-2]): Enforce Ruling-140 shield-seat exclusion
        # and active-operator status unconditionally at the wire even when
        # `pinned_dc_id is None` (under-cap or two-human notices), strictly in
        # acyclic lock order (`advisory_lock -> operators FOR SHARE ->
        # LOCK TABLE operator_roles IN SHARE MODE -> outbox -> cards -> notices
        # -> tenants`).
        _dual_control._resolve_executor_actor(
            cur.connection,
            tenant_id=tenant_id,
            executor=claimant,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            require_human=False,
            lock_roles=True,
        )

    # **THE FIRST VERSION OF THIS "FENCE" DID NOT FENCE, AND ITS OWN
    # WITNESS CAUGHT IT.** It put the RECOMPUTED epoch in the WHERE
    # clause and compared it to the stored one — but if the
    # recomputation happened before the revocation landed, the two
    # matched and the update proceeded. Comparing two values read at
    # the same stale moment detects nothing; `claimed_epoch` never
    # moves when a token is revoked, so it can never disagree with a
    # value derived from the same read. **That is check-then-hope
    # wearing a WHERE clause**, which is the precise thing §5.7 says
    # is "a race, not a lock".
    #
    # The fence is that the statement RE-DERIVES the authorization
    # from its source tables, so a revocation landing at any point
    # before this UPDATE executes makes it match nothing:
    #   · the notice must still be `approved` with this approval,
    #   · the LIVE token set must still equal the pinned one,
    #   · the card's newest assessment must still be the one the
    #     human SIGNED — the leg whose absence made the epoch
    #     self-referential — **and since 0086 "the card's newest"
    #     means the newest OF THIS NOTICE'S LINEAGE**: a confession
    #     and an assessment are two answers to two different
    #     questions, and reading across them stranded every lawful
    #     confession the instant an ordinary reassessment sealed on
    #     the same card (`signed_snapshot_id` is immutable, newest
    #     only moves forward — so the notice canon says must never
    #     wait waited forever). **And WITHIN the confession lineage
    #     the test is IDENTITY, not recency** — sibling confessions
    #     are independent human acts, never epochs of one another;
    #     see the category-error chapter on the leg itself,
    #   · the graph release must still equal the pinned one —
    #     SUBSUMED by the leg above (release is a column on the
    #     snapshot), kept because §5.7's list names it, and anchored
    #     for a confession to the release its own signed seal carries,
    #   · and the lease must not have expired.
    # **THIS LIST SAID THREE WHILE THE FENCE HAD FIVE**, with the two
    # new legs documented below it — the shape `compose.py` names: a
    # correction appended leaves the stale version where a reader
    # meets it first.
    cur.execute(
        "UPDATE spine.outbox o SET state = 'executed', "
        "payload_ref = o.payload_ref || "
        "  jsonb_build_object('dispatched_at', %(dispatched_at)s::text) "
        "WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s "
        "  AND o.state = 'claimed' AND o.claimant = %(c)s "
        # THE FREEZE LEGS ARE IN THE FENCE ITSELF (Q-22 door P0-2):
        # the Python recompute alone was check-then-hope — a throw in
        # the recompute→UPDATE window was outrun. Missing global row
        # = FROZEN (fail closed); absent tenant row = unfrozen.
        "  AND NOT COALESCE((SELECT (p.value->>'frozen')::boolean "
        "                    FROM spine.send_policy p "
        "                    WHERE p.policy_key = 'global_send_freeze'), "
        "                   true) "
        "  AND NOT COALESCE((SELECT f.frozen "
        "                    FROM spine.tenant_send_freeze f "
        "                    WHERE f.tenant_id = o.tenant_id), false) "
        "  AND EXISTS (SELECT 1 FROM spine.notices n "
        "              WHERE n.tenant_id = o.tenant_id "
        "                AND n.notice_id = %(n)s "
        "                AND n.state = 'approved' "
        "                AND n.approval_id::text = "
        "                    o.claimed_epoch->'approval'->>'approval_id') "
        "  AND COALESCE((SELECT jsonb_agg(t.token_id::text "
        "                                 ORDER BY t.token_id) "
        "                FROM spine.approval_tokens t "
        "                WHERE t.tenant_id = o.tenant_id "
        "                  AND t.approval_id::text = "
        "                      o.claimed_epoch->'approval'->>'approval_id' "
        "                  AND t.revoked_at IS NULL), '[]'::jsonb) "
        "      = o.claimed_epoch->'approval'->'live_tokens' "
        # **THIS LEG'S *COMPARISON* IS SUBSUMED BY THE ONE BELOW,
        # and a sabotage of that comparison survives — measured, and
        # said rather than left to read as load-bearing.**
        # `graph_release_ref` is a COLUMN ON THE SNAPSHOT, so a
        # release cannot change without a new snapshot, and the
        # signed-snapshot leg catches every such case first. It is
        # kept because §5.7's own list names "graph release" as a
        # component of the epoch, and the fence reads better as that
        # list than as the minimal set implying it. **What is NOT
        # subsumed is the CONFESSION ANCHOR inside it (below):
        # removing that alone kills the two-release witness,
        # measured.** A leg that is decorative in one clause and
        # load-bearing in the next has to say which is which.
        "  AND (SELECT s.graph_release_ref FROM spine.impact_snapshots s "
        "       JOIN spine.notices n2 ON n2.tenant_id = s.tenant_id "
        "                            AND n2.card_id = s.card_id "
        # 0086's lineage leg. **AND *THE FILTER* INHERITS THE
        # SUBSUMPTION THE PARAGRAPH ABOVE DECLARES — a sabotage of
        # the filter alone survives, re-measured after this leg
        # changed rather than inherited on trust.** The release
        # cannot move without a new snapshot, and the signed-snapshot
        # leg below catches every such case first. It is here because
        # a filter applied to ONE of two copies of the same read is
        # the shape this repo keeps paying for, and because §5.7's
        # own list names the release.
        # **THE SECOND CLAUSE OF THAT SENTENCE USED TO SAY THE TWO
        # LINEAGES "AGREE ABOUT THE RELEASE BY CONSTRUCTION" — a door
        # measured them disagreeing, in the present tense** (ratify a
        # new graph release, let the ordinary lineage move into it,
        # mint the next confession against the newly-signed guidance:
        # it borrows the NEW release while an approved confession
        # holds the OLD one). So this leg anchors a confession to the
        # release of the snapshot ITS OWN approval bound — the world
        # it was signed under — and keeps strict newest-epoch
        # semantics for the ordinary lineage. Same anchor as
        # `current_epoch`'s copy, which is the point: two readings of
        # one fact is the disagreement this module already paid for.
        "                            AND s.harm_correction = "
        "                                n2.harm_correction "
        "       LEFT JOIN spine.approvals a2 "
        "              ON a2.tenant_id = n2.tenant_id "
        "             AND a2.approval_id = n2.approval_id "
        "       WHERE n2.notice_id = %(n)s AND n2.tenant_id = o.tenant_id "
        "         AND (NOT n2.harm_correction "
        "              OR s.snapshot_id::text = "
        "                 a2.artifact->>'snapshot_id') "
        "       ORDER BY s.created_at DESC, s.snapshot_id DESC LIMIT 1) "
        "      = o.claimed_epoch->>'graph_release' "
        # **THE APPROVAL LEG — the one the epoch could not see.**
        # The card's newest assessment must still be the one the
        # approver SIGNED. Without this, a fresh snapshot under the
        # same release replaced the audience and the send proceeded.
        # **AND SINCE 0086 IT ASKS THE NOTICE'S OWN LINEAGE. THIS IS
        # THE ONE OF THE THREE LINEAGE LEGS THAT IS ACTUALLY
        # LOAD-BEARING — sabotaged alone, both witnesses fail
        # (measured); its two siblings are subsumed and say so.** The
        # filter keeps the leg honest in BOTH directions: a
        # confession sealing must not brick the guidance it corrects,
        # and an ordinary reassessment must not brick the confession.
        # Unfiltered, this leg did both — and a door proved each with
        # two sequential acts and no concurrency at all.
        #
        # ── THE CATEGORY ERROR, APPENDED (the C1b re-door's P1) ──
        # **SPLITTING THE LINEAGE WAS NOT ENOUGH, BECAUSE INSIDE THE
        # CONFESSION LINEAGE "NEWEST" MEANS NOTHING.** Two ordinary
        # assessments of one card ARE two versions of one answer, so
        # the newer one supersedes and this leg is right to demand
        # it. Two confessions are not: each is an INDEPENDENT act by
        # a named human about a DIFFERENT set of people they named as
        # harmed. Neither is an epoch of the other. A door proved
        # what treating them as such costs, with production calls and
        # no concurrency: approve a confession, then mint a second
        # audience — the BARE C1a retry this repo's own C1b docstring
        # prescribes after a refusal — and the first confession was
        # `EpochStale` FOREVER. `approvals` and `impact_snapshots`
        # are INSERT-only, so `signed_snapshot_id` can never follow
        # newest; dispatch has no dead-letter page; the notice canon
        # says must never wait waited without end, and nobody was
        # told. That is the machine quietly vetoing a named human's
        # approved confession — ARCHITECTURE.md:630 (*"delay is never
        # a quiet veto"*) and :680 (a held harm_correction PAGES).
        #
        # So for a confession this leg VERIFIES IDENTITY, NOT
        # RECENCY: the snapshot the approval bound must EXIST, in the
        # harm_correction lineage, on this notice's own card in this
        # tenant — re-derived here from `notices → approvals →
        # impact_snapshots`, never read back out of the pinned epoch,
        # which would be the self-referential compare §5.7 was cured
        # of. It cannot drift (the audience is sealed at mint and the
        # table is INSERT-only) and its bind is proven at approval time
        # by C1b's own guard, so newest-wins guards nothing here and
        # costs the whole delivery.
        # **THAT BIND CLAIM IS NARROWER THAN IT READ, AND THE CURE-3
        # DOOR MEASURED THE DIFFERENCE (F2).** It read as a LINEAGE
        # invariant — "a confession's bind is proven" — while the guard
        # that proves it lives on `compose_and_approve_confession`
        # ALONE. A notice minted through `compose_notice(
        # harm_correction=True)` + `record_approval` is an approved
        # confession this leg executes with NO bind proof behind it:
        # `record_approval` binds the newest of the lineage, and
        # nothing checked that it was the audience anyone meant. So,
        # precisely: **the bind is proven for notices minted through
        # `compose_and_approve_confession`; direct lineage composition
        # now carries the safety floor (compose.py), the freeze
        # (compose.py's approval-side check) and the reassess refusal
        # (reassess.py) — but NOT the bind proof.** C1c must mint
        # through C1b. The remaining hole is docketed there, not
        # papered over here: this leg cannot tell the two mints apart,
        # because the row does not record which one made it.
        #
        # **SUPERSEDE-SEMANTICS WAS CONSIDERED AND REFUSED**: let a
        # new confession AUTO-KILL its sibling, recorded loudly and
        # paged. It is coherent, and it is not this system's law —
        # killing an approved confession would be the MACHINE ending
        # a named human's act on a guess about what they meant. A
        # wrong confession is ended the way every other notice is
        # ended: by a human hand through `notify/lifecycle.py`, with
        # a reason on the record. (Measured while writing this: those
        # acts move from draft/pending_approval and notice_active —
        # NOT from `approved` — so an approved-undispatched notice
        # has no ending act at all today. That gap is real and it is
        # the lifecycle's to close, not this fence's to paper over by
        # stranding the notice instead.)
        # **THE PARENTHESIS ABOVE WAS TRUE ABOUT THE *LIFECYCLE* AND
        # FALSE ABOUT THE *SYSTEM*, AND THE CURE-3 DOOR PROVED IT
        # (F1).** It surveyed `notify/lifecycle.py` and the statespec
        # and concluded nothing leaves `approved` but `dispatching`.
        # One thing does: the CAS in `reassess.py::reassess_notice`
        # (`reassess.py:190-194` as of this commit — the statement is
        # the citation, the line number is only where it sat) moves
        # `approved → pending_approval` and clears `approval_id` —
        # under a MACHINE actor (`system_job` / `notify.reassess`), on
        # an edge NO statespec Action carries (`model.py`'s notice
        # actions run submit · approve · withdraw · reject · dispatch ·
        # active · resolved · expired; none of them is this one). So
        # the honest statement is: **no HUMAN act ends an
        # approved-undispatched notice — that gap stands, and is the
        # founder's fork — while a MACHINE act un-approves one every
        # time Q-19's second look re-touches.** For THIS lineage that
        # path is now refused at the top of `reassess_notice`: a
        # confession is not reassessable, so no machine re-touch can
        # take a named human's confession back to pending and let the
        # re-approval bind a sibling's snapshot.
        "  AND (SELECT s2.snapshot_id::text "
        "       FROM spine.impact_snapshots s2 "
        "       JOIN spine.notices n3 ON n3.tenant_id = s2.tenant_id "
        "                            AND n3.card_id = s2.card_id "
        "                            AND s2.harm_correction = "
        "                                n3.harm_correction "
        "       LEFT JOIN spine.approvals a3 "
        "              ON a3.tenant_id = n3.tenant_id "
        "             AND a3.approval_id = n3.approval_id "
        "       WHERE n3.notice_id = %(n)s AND n3.tenant_id = o.tenant_id "
        "         AND (NOT n3.harm_correction "
        "              OR s2.snapshot_id::text = "
        "                 a3.artifact->>'snapshot_id') "
        "       ORDER BY s2.created_at DESC, s2.snapshot_id DESC LIMIT 1) "
        "      = o.claimed_epoch->'approval'->>'signed_snapshot_id' "
        # **F1: THE LEASE WAS DECORATIVE.** §5.7 says claims are
        # "single-claimant leases WITH EXPIRY", and nothing read
        # `lease_expires_at` — a door claimed with a negative lease,
        # confirmed it had expired, and reached the wire.
        "  AND o.lease_expires_at > clock_timestamp() "
        "  AND (NOT (o.claimed_epoch->'policy_cap' ? 'dual_control_request_id') "
        "       OR EXISTS (SELECT 1 FROM spine.dual_control_requests d "
        "                  WHERE d.tenant_id = o.tenant_id "
        "                    AND d.request_id::text = "
        "                        o.claimed_epoch->'policy_cap'->>'dual_control_request_id' "
        "                    AND d.state = 'consumed' "
        "                    AND d.consumed_by_ref = %(dc_by)s))",
        {"t": tenant_id, "o": outbox_id, "c": claimant,
         "dc_by": dc_by, "n": notice_id,
         "dispatched_at": effective_now.isoformat()})
    if cur.rowcount != 1:
        raise EpochStale(
            f"outbox {outbox_id!r} failed the compare-and-proceed "
            f"INSIDE the claim: the authorization moved at some "
            f"point before the wire, and this fails closed back to "
            f"re-validation rather than calling a provider on a "
            f"comparison that was true a moment ago")
    return None


def proceed_to_wire(conn, *, tenant_id: str, outbox_id: str,
                    claimant: str, fictional_only: bool = False,
                    window_clock: datetime | None = None,
                    dual_control_request_id: str | None = None,
                    dual_control_now: datetime | None = None,
                    dual_control_zone: str | None = None) -> dict:
    """Authorize the provider call — **compare-and-proceed INSIDE the
    claim**, which is the whole of FX-4's cure.

    §5.7's words are *"not check-then-hope before it"*, so the epoch
    comparison rides in the UPDATE's own WHERE clause: a revocation
    landing between the recomputation and the write makes the statement
    match nothing, and the claimant fails closed rather than reaching
    the wire on a comparison that was true a moment ago.

    **This authorizes a call it does not make.** There is no provider in
    this repo, which is exactly why "zero provider calls" is trivially
    true here and must NOT be reported as AC-2's worker-race leg met.
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    fictional_only = _require_exact_bool_strict(
        fictional_only, label="fictional_only"
    )
    if dual_control_zone is not None:
        raise ValueError(
            "over_cap_send is campus-wide and does not accept dual_control_zone"
        )
    if dual_control_now is not None:
        dual_control_now = _validate_exact_utc_datetime(
            dual_control_now, label="dual_control_now"
        )
    if window_clock is not None:
        window_clock = _validate_exact_utc_datetime(
            window_clock, label="window_clock"
        )
    outbox_id = _canonical_pg_uuid(outbox_id, field="outbox_id")
    if type(claimant) is not str or not claimant:
        raise ValueError("claimant must be a non-empty exact str")
    notice_id, now_epoch = prepare_proceed_to_wire(
        conn, tenant_id=tenant_id, outbox_id=outbox_id, claimant=claimant,
        window_clock=window_clock, fictional_only=fictional_only,
        dual_control_request_id=dual_control_request_id,
        dual_control_now=dual_control_now,
        dual_control_zone=None)
    pinned_approval_id = (
        now_epoch.get("approval", {}).get("approval_id")
        if isinstance(now_epoch, dict)
        and isinstance(now_epoch.get("approval"), dict)
        else None
    )
    pinned_dc_id = (
        now_epoch.get("policy_cap", {}).get("dual_control_request_id")
        if isinstance(now_epoch, dict)
        and isinstance(now_epoch.get("policy_cap"), dict)
        else None
    )
    # #655 + #2299: wrap Gate-6 per-tenant serialization, `claimed -> executed`,
    # and (when `fictional_only`) `SELECT synthetic ... FOR SHARE`
    # (`advisory_lock -> outbox -> tenants`, acyclic) in one transaction; on
    # cutover or fence refusal, roll back `executed` and durably `_release()`
    # `claimed -> pending` outside the transaction so the outbox item is never
    # stranded `executed` (blocking migration 0097's UNIQUE index).
    cap_refusal: EpochStale | None = None
    try:
        with conn.transaction(), conn.cursor() as cur:
            cap_refusal = proceed_to_wire_in_tx(
                cur, tenant_id=tenant_id, outbox_id=outbox_id,
                claimant=claimant, notice_id=notice_id,
                pinned_approval_id=pinned_approval_id,
                window_clock=window_clock,
                fictional_only=fictional_only,
                **({"pinned_dc_id": pinned_dc_id,
                    "dual_control_now": dual_control_now}
                   if pinned_dc_id is not None
                   else ({"dual_control_request_id": dual_control_request_id,
                          "dual_control_now": dual_control_now}
                         if dual_control_request_id is not None else {})))
            if cap_refusal is None and fictional_only:
                _require_fictional(cur, tenant_id=tenant_id, lock=True)
    except (EpochStale, NotFictional, _roles.ShieldSeatRefused, PermissionError):
        _release(conn, tenant_id, outbox_id, claimant)
        raise
    if cap_refusal is not None:
        _release(conn, tenant_id, outbox_id, claimant)
        raise cap_refusal
    return now_epoch


def _release(conn, tenant_id: str, outbox_id: str, claimant: str) -> None:
    """Fail CLOSED — §5.7's *"back to re-validation before the wire"*.

    The item returns to `pending` so it is re-claimed and re-validated,
    rather than being dropped (which would lose a send) or left claimed
    (which would wait out a lease for nothing).
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    outbox_id = _canonical_pg_uuid(outbox_id, field="outbox_id")
    if type(claimant) is not str or not claimant:
        raise ValueError("claimant must be a non-empty exact str")
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.outbox SET state = 'pending', claimant = NULL, "
            "claimed_at = NULL, lease_expires_at = NULL, "
            "claimed_epoch = NULL, attempt_count = attempt_count + 1 "
            # **`AND state = 'claimed'` — a door un-executed a
            # COMMITTED send without it.** Two `proceed_to_wire` calls
            # under one claimant: the winner committed `executed`, the
            # loser's fence matched nothing, fell here, and rewrote the
            # committed row to `pending` — destroying the record that
            # the side effect happened AND queueing it to send again.
            # §5.7's recovery is `claimed → executed → acknowledged`;
            # `executed → pending` is not in it.
            "WHERE tenant_id = %s AND outbox_id = %s AND claimant = %s "
            "AND state = 'claimed'",
            (tenant_id, outbox_id, claimant))


def verify_epoch_on_cursor(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    now_utc: datetime | None = None,
) -> dict:
    """Single-transaction authorization-epoch verification combining the legs
    of `current_epoch` (`approved`) and `verify_hold_epoch` (`dispatching` /
    `notice_active`) on ONE cursor (zero multi-autocommit TOCTOU window).

    Enforces fail-closed:
      1. `n.state` in `('approved', 'dispatching', 'notice_active')` (refuses
         draft/pending/resolved/withdrawn/expired/terminal states).
      2. `n.expiry` > database `clock_timestamp()` (ARC-δ / #483) AND, when
         `now_utc` is supplied, `n.expiry > now_utc`.
      3. `n.approval_id IS NOT NULL` AND at least one live (`revoked_at IS NULL`)
         row in `spine.approval_tokens`.
      4. Canonical UUID resolution of the approval's signed impact snapshot
         plus newest-in-lineage snapshot drift check (refuses stale approval
         snapshots on `approved` non-harm notices and refuses any audience
         exceeding E9.2's single-human `blast_radius_cap`).
      5. Gate-6 global and tenant send freezes + strict `spine.send_policy`
         reads (`global_send_freeze`, `blast_radius_cap`,
         `fallback_cascade_window`, `quiet_hours`).
    """
    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    if now_utc is not None:
        now_utc = _validate_exact_utc_datetime(now_utc, label="now_utc")
    notice_id = _canonical_pg_uuid(notice_id, field="notice_id")
    cur.execute(
        "SELECT n.state, n.card_id, n.approval_id, n.urgency, "
        "       n.safety_adjacent, n.harm_correction, n.expiry, "
        "       (n.expiry IS NOT NULL AND n.expiry <= clock_timestamp()) AS db_expired, "
        "       a.artifact->>'snapshot_id' AS signed_snapshot_id, "
        "       a.approver_ref, a.artifact "
        "FROM spine.notices n "
        "LEFT JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        "WHERE n.tenant_id = %s AND n.notice_id = %s",
        (tenant_id, notice_id),
    )
    nrow = cur.fetchone()
    if nrow is None:
        raise EpochStale(f"no notice {notice_id!r} in this tenant")
    (
        state,
        card_id,
        approval_id,
        urgency,
        safety_adjacent,
        harm_correction,
        expiry,
        db_expired,
        raw_signed_snapshot_id,
        approver_ref,
        approval_artifact,
    ) = nrow
    cand_two_human = is_two_human_approval(approver_ref, approval_artifact)

    if db_expired or (
        now_utc is not None
        and expiry is not None
        and expiry.astimezone(timezone.utc) <= now_utc
    ):
        raise EpochStale(
            f"notice {notice_id!r} EXPIRED at {expiry.isoformat()} — "
            "refusing dispatch posture past the human-set expiry (ARC-δ / #483)"
        )

    if state not in ("approved", "dispatching", "notice_active") or approval_id is None:
        raise EpochStale(
            f"notice {notice_id!r} is {state!r} with approval {approval_id!r}: "
            "not in a live dispatchable state with an active approval"
        )

    # Mirror `verify_hold_epoch` (lines 595-626): an approval minted via
    # `record_approval` without `issue_token` is NOT revoked; the revocation
    # fact over `kind = 'case'` is `any_revoked AND NOT any_live` (so revoking
    # the 'case' token refuses even when an 'addition_policy' token is live).
    cur.execute(
        "SELECT EXISTS("
        "  SELECT 1 FROM spine.approval_tokens "
        "  WHERE tenant_id = %s AND approval_id = %s "
        "    AND kind = 'case' AND revoked_at IS NOT NULL"
        "), EXISTS("
        "  SELECT 1 FROM spine.approval_tokens "
        "  WHERE tenant_id = %s AND approval_id = %s "
        "    AND kind = 'case' AND revoked_at IS NULL"
        ")",
        (tenant_id, approval_id, tenant_id, approval_id),
    )
    any_revoked, any_live = cur.fetchone()
    if any_revoked and not any_live:
        raise EpochStale(
            f"approval {approval_id!r} for notice {notice_id!r} has had its "
            "'case' approval_tokens REVOKED (no live 'case' token remains)"
        )
    cur.execute(
        "SELECT token_id FROM spine.approval_tokens "
        "WHERE tenant_id = %s AND approval_id = %s "
        "  AND kind = 'case' AND revoked_at IS NULL "
        "ORDER BY token_id",
        (tenant_id, approval_id),
    )
    live_tokens = [str(t[0]) for t in cur.fetchall()]

    if not isinstance(raw_signed_snapshot_id, str):
        raise EpochStale(
            f"notice {notice_id!r} approval {approval_id!r} carries no signed "
            "snapshot_id — failing closed on E9.2 audience binding"
        )
    try:
        signed_snapshot_id = str(uuid.UUID(raw_signed_snapshot_id))
    except ValueError as exc:
        raise EpochStale(
            f"notice {notice_id!r} approval {approval_id!r} carries malformed "
            "snapshot_id"
        ) from exc

    cur.execute(
        "SELECT recipient_count, graph_release_ref, inclusion_traces "
        "FROM spine.impact_snapshots "
        "WHERE tenant_id = %s AND snapshot_id = %s::uuid "
        "  AND card_id = %s AND harm_correction = %s",
        (tenant_id, signed_snapshot_id, card_id, bool(harm_correction)),
    )
    srow = cur.fetchone()
    if srow is None or srow[0] is None:
        raise EpochStale(
            f"notice {notice_id!r} has no signed impact snapshot recipient_count "
            "for this card and lineage — failing closed on E9.2 blast-radius cap"
        )
    signed_recipient_count = int(srow[0])
    graph_release_ref = srow[1]
    inclusion_traces = srow[2] or []

    cur.execute(
        "SELECT snapshot_id, recipient_count, graph_release_ref "
        "FROM spine.impact_snapshots "
        "WHERE tenant_id = %s AND card_id = %s AND harm_correction = %s "
        "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
        (tenant_id, card_id, bool(harm_correction)),
    )
    newest_row = cur.fetchone()
    newest_snapshot_id = str(newest_row[0]) if newest_row is not None else None
    newest_recipient_count = (
        int(newest_row[1])
        if newest_row is not None and newest_row[1] is not None
        else signed_recipient_count
    )

    cur.execute(
        "SELECT policy_key, value, version FROM spine.send_policy "
        "WHERE policy_key IN ("
        "  'global_send_freeze', 'blast_radius_cap', "
        "  'fallback_cascade_window', 'quiet_hours'"
        ")"
    )
    policy = {k: (v, ver) for k, v, ver in cur.fetchall()}
    for required_key in (
        "global_send_freeze",
        "blast_radius_cap",
        "fallback_cascade_window",
        "quiet_hours",
    ):
        if required_key not in policy:
            raise EpochStale(
                f"required spine.send_policy row {required_key!r} is missing "
                "— failing closed"
            )

    gfreeze, gver = policy["global_send_freeze"]
    if not isinstance(gfreeze, dict) or not isinstance(gfreeze.get("frozen"), bool):
        raise EpochStale(
            "the global_send_freeze value is malformed — refusing to read a "
            "kill switch whose shape cannot be trusted"
        )
    cap_obj, capver = policy["blast_radius_cap"]
    try:
        cap_val, window_seconds = parse_cap_policy(cap_obj)
    except ValueError as exc:
        raise EpochStale(str(exc)) from None

    fcw_obj, _ = policy["fallback_cascade_window"]
    fcw_minutes = fcw_obj.get("minutes") if isinstance(fcw_obj, dict) else None
    if isinstance(fcw_minutes, bool) or not isinstance(fcw_minutes, int) or fcw_minutes < 0:
        raise EpochStale("the fallback_cascade_window value is malformed")

    qh_obj, _ = policy["quiet_hours"]
    if (
        not isinstance(qh_obj, dict)
        or not isinstance(qh_obj.get("start"), str)
        or not isinstance(qh_obj.get("end"), str)
    ):
        raise EpochStale("the quiet_hours value is malformed")

    cur.execute(
        "SELECT frozen, version FROM spine.tenant_send_freeze WHERE tenant_id = %s",
        (tenant_id,),
    )
    trow = cur.fetchone()
    tfrozen, tver = (bool(trow[0]), int(trow[1])) if trow else (False, 0)
    if gfreeze["frozen"] or tfrozen:
        which = "GLOBAL" if gfreeze["frozen"] else "tenant"
        raise EpochStale(
            f"the {which} send FREEZE is live (§5.6.3's kill switch): "
            "serious-event mode never overrides an active send freeze"
        )

    effective_recipient_count = signed_recipient_count
    if not harm_correction:
        if newest_snapshot_id is None:
            raise EpochStale(
                f"notice {notice_id!r} has no newest impact snapshot in lineage "
                "— failing closed rather than skipping drift and E9.2 cap checks"
            )
        effective_recipient_count = max(signed_recipient_count, newest_recipient_count)
        if not cand_two_human and effective_recipient_count > cap_val:
            raise EpochStale(
                f"newest audience snapshot ({effective_recipient_count} people) "
                f"exceeds E9.2 blast_radius_cap ({cap_val}) without dual control"
            )
        if state == "approved" and newest_snapshot_id != signed_snapshot_id:
            raise EpochStale(
                f"notice {notice_id!r} signed snapshot {signed_snapshot_id!r} "
                f"drifted from card newest snapshot {newest_snapshot_id!r} — "
                "re-validation required before dispatch"
            )
    elif not cand_two_human and signed_recipient_count > cap_val:
        raise EpochStale(
            f"signed audience ({signed_recipient_count} people) exceeds E9.2 "
            f"blast_radius_cap ({cap_val}) without dual control"
        )

    agg_decision, _ = check_windowed_aggregate_cap(
        cur,
        tenant_id=tenant_id,
        notice_id=notice_id,
        cap=cap_val,
        window_seconds=window_seconds,
        window_clock=now_utc,
        include_live_claims=True,
        thaw_only=(state != "approved"),
    )
    if not agg_decision.allowed:
        raise AggregateCapExceeded(
            agg_decision.reason or "rolling-window aggregate cap exceeded",
            decision=agg_decision,
        )

    return {
        "state": state,
        "card_id": str(card_id),
        "approval_id": str(approval_id),
        "live_tokens": live_tokens,
        "urgency": urgency,
        "safety_adjacent": bool(safety_adjacent),
        "harm_correction": bool(harm_correction),
        "signed_snapshot_id": signed_snapshot_id,
        "signed_recipient_count": signed_recipient_count,
        "newest_snapshot_id": newest_snapshot_id,
        "newest_recipient_count": newest_recipient_count,
        "effective_recipient_count": effective_recipient_count,
        "graph_release": graph_release_ref,
        "inclusion_traces": inclusion_traces,
        "global_frozen": bool(gfreeze["frozen"]),
        "tenant_frozen": tfrozen,
        "blast_radius_cap": cap_val,
        "window_seconds": window_seconds,
        "two_human_approval": cand_two_human,
        "fallback_cascade_window": fcw_minutes,
        "quiet_hours": qh_obj,
        "freeze_versions": {"global": gver, "tenant": tver, "cap": capver},
    }


def evaluate_serious_event_posture(
    conn,
    *,
    tenant_id: str,
    notice_id: str,
    now,
    channels=("sms", "email"),
    notice_zone: str | None = None,
    claim_serious_event: bool = False,
    member_ref: str | None = None,
):
    """Thin dispatch-seam wrapper for Phase 3 [P1] Serious-Event Mode
    (3_Engineering.md §7 line 242).

    Enforces this fence's connection contract (autocommit + READ COMMITTED)
    and evaluates the notice's dispatch posture in a single consistent
    snapshot transaction against notice state, expiry, live approval tokens,
    signed and newest audience snapshots, live freeze switches, send policy,
    E9.2 blast-radius cap, real member consent, and any active serious-event
    mode episode. Ordinary notices stay strictly bounded; freezes are never
    overridden.
    """
    from packages.spine.notify.serious_event import (
        evaluate_notice_dispatch_posture,
    )

    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    return evaluate_notice_dispatch_posture(
        conn,
        tenant_id=tenant_id,
        notice_id=notice_id,
        now=now,
        channels=channels,
        notice_zone=notice_zone,
        claim_serious_event=claim_serious_event,
        member_ref=member_ref,
    )


def prioritize_pending_dispatches(
    conn,
    *,
    tenant_id: str,
    now,
    ordinary_max_per_beat: int | None = None,
    notice_zones: dict[str, str | None] | None = None,
):
    """Order pending `notice.dispatch` outbox items under live serious-event
    mode (serious-event notices first; ordinary notices bounded per beat).
    """
    from packages.spine.notify.serious_event import (
        ORDINARY_MAX_PER_BEAT,
        order_pending_outbox_items,
    )

    tenant_id = _canonical_pg_uuid(tenant_id, field="tenant_id")
    _assert_connection_contract(conn)
    cap = (
        ORDINARY_MAX_PER_BEAT
        if ordinary_max_per_beat is None
        else ordinary_max_per_beat
    )
    return order_pending_outbox_items(
        conn,
        tenant_id=tenant_id,
        now=now,
        ordinary_max_per_beat=cap,
        notice_zones=notice_zones,
    )

