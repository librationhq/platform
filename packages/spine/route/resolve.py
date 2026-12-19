"""§5.2 Route — ownership resolved from the graph, explainably.

The stage's own law, verbatim, because every line below answers to it:

    Deterministic. `(issue_class, entities, urgency, calendar)` → the
    graph release in force resolves owner, backups, and SLA clocks; the
    **rule path is recorded** (which edges, which release) so every
    routing is explainable and replayable. No owner resolvable →
    `routing_exception` → operator with the partial path shown. Ownership
    is a typed assignment: `{owner_ref, accepted_sla, ack_deadline}`;
    acknowledgment clocks start at assignment; `route.resolved` /
    `route.exception` sealed. **AI never routes** — it classified; the
    graph routes; a human can always override (override recorded with
    reason).

**"AI NEVER ROUTES" IS ENFORCED BY THE SIGNATURE, NOT BY A COMMENT.**
`resolve()` takes an already-ratified `issue_class`, already-ratified
entity ids, an urgency, and a calendar window. There is no parameter
through which a model's output could enter, and no call into a provider
anywhere beneath it. A model decided what KIND of problem this is,
upstream and on the record; from here the graph decides who owns it.

**THE TRAVERSABLE EDGE SET IS DERIVED, NEVER ENUMERATED.** `0005` gave
every ratified edge type an expansion law, and the four that routing
walks carry `expands = routing_never` — the mark that tells impact
computation never to traverse them. The same field partitions both
directions, so routing reads its own set out of the ratified ontology at
resolution time. A fifth routing edge in a future release is picked up
with no change here. The alternative — a tuple of four names in Python —
is the could-stale, could-handpick class that eight doors of G-15 kept
finding, and the design named it as this slice's most likely defect.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import re
from uuid import UUID
from zoneinfo import ZoneInfo

try:
    from psycopg import (
        InterfaceError as _PgInterfaceError,
        OperationalError as _PgOperationalError,
    )
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TRANSPORT_ERRORS: tuple[type[BaseException], ...] = (
        _PgOperationalError,
        _PgInterfaceError,
    )
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TRANSPORT_ERRORS = ()
    _TX_IDLE = None
    _TX_INTRANS = None

from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import session_tenant

#: The class gate's reading surface. Routing NEVER touches
#: `spine.graph_*`; it holds no privilege on them (0031), so naming the
#: views here is a convenience, not the enforcement.
NODES = "graph.nodes"
EDGES = "graph.edges"

#: `expands = routing_never` is the ontology's own mark for a
#: routing/policy edge. Read, never listed.
ROUTING_MARK = "routing_never"

#: Defensive safety belt on chain walks (`_chain` and `_answering_in_window`):
#: `seen` is the primary cycle guard; this cap converts a broken cycle guard
#: or adversarial cursor into a loud `RuntimeError` without issuing a
#: separate `SELECT count(*) FROM graph.nodes` query that can tear under an
#: outer `READ COMMITTED` transaction (#3435).
_MAX_CHAIN_HOPS = 10_000

_MISSING = object()
_NUL_OR_SURROGATE_RE = re.compile(r"[\x00\ud800-\udfff]")


def _check_snapshot_connection(cur) -> tuple[str, object]:
    """Validate cursor and connection health strictly BEFORE executing any SQL
    or validating secondary inputs (#3435, #3594).

    Returns ``(mode, conn)`` where ``mode`` is one of:
      * ``"direct"`` — offline unconnected cursor double, minimal offline stub
        without ``.info`` and not ``autocommit=False``, or stdlib-only mode.
      * ``"idle"`` — open healthy ``IDLE`` connection with callable
        ``conn.transaction()``.
      * ``"intrans"`` — open healthy caller-owned ``INTRANS`` connection.

    Fails closed with ``RuntimeError`` on closed cursors, closed or broken
    connections (including any non-``False`` flag), explicit ``conn.info is
    None``, ``autocommit=False`` without ``.info``, ``IDLE`` without callable
    ``conn.transaction()``, or any non-``IDLE``/``INTRANS``/spoofed
    ``transaction_status``.
    """
    cur_closed = getattr(cur, "closed", _MISSING)
    if cur_closed is not _MISSING and cur_closed is not False:
        raise RuntimeError("routing read refused: cursor is closed")
    conn = getattr(cur, "connection", None)
    if conn is None:
        return "direct", None
    conn_closed = getattr(conn, "closed", _MISSING)
    if conn_closed is not _MISSING and conn_closed is not False:
        raise RuntimeError("routing read refused: database connection is closed")
    conn_broken = getattr(conn, "broken", _MISSING)
    if conn_broken is not _MISSING and conn_broken is not False:
        raise RuntimeError("routing read refused: database connection is broken")
    info = getattr(conn, "info", _MISSING)
    if info is None:
        raise RuntimeError(
            "routing read refused: database connection info is unavailable"
        )
    if info is _MISSING:
        autocommit = getattr(conn, "autocommit", _MISSING)
        if autocommit is not _MISSING and autocommit is not True:
            raise RuntimeError(
                "routing read refused: database connection info is unavailable"
            )
        return "direct", conn
    if _PgTransactionStatus is None:
        return "direct", conn
    tx_status = getattr(info, "transaction_status", None)
    if type(tx_status) is _PgTransactionStatus and tx_status is _TX_IDLE:
        if not callable(getattr(conn, "transaction", None)):
            raise RuntimeError(
                "routing read refused: IDLE connection does not support "
                "conn.transaction()"
            )
        return "idle", conn
    if type(tx_status) is _PgTransactionStatus and tx_status is _TX_INTRANS:
        return "intrans", conn
    status_label = type(tx_status).__name__
    for member in _PgTransactionStatus:
        if tx_status is member:
            status_label = member.name
            break
    raise RuntimeError(
        f"routing read refused: connection transaction_status is "
        f"{status_label} (expected IDLE or INTRANS)"
    )


@contextmanager
def _enter_read_snapshot(cur, mode: str, conn):
    if mode == "idle":
        with conn.transaction():
            cur.execute(
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
            )
            yield
        return
    yield


@contextmanager
def _read_snapshot(cur):
    """Run read-only graph queries in ONE consistent MVCC snapshot without
    leaking an open transaction on `autocommit=False` connections (#3435,
    #3594).

    Matches `proof/export.py::_can_open_readonly_snapshot` and
    `console/ledger.py::_read_snapshot`:
    - Validates `cur.closed is False`, `conn.closed is False`,
      `conn.broken is False`, and rejects explicit `conn.info is None`
      (and `autocommit=False` without `.info`) with `RuntimeError`.
    - `IDLE` (whether `autocommit` is `False` or `True`): enters a
      `REPEATABLE READ READ ONLY` transaction via `conn.transaction()`,
      returning `conn` strictly to `IDLE` on both normal return and exception.
    - `INTRANS` (caller-owned transaction, e.g., `route/apply.py::route_card`):
      joins the caller's transaction without nesting `BEGIN` or
      `SET TRANSACTION`.
    - Minimal offline test doubles without `cur.connection` (or without
      `.info`/`.autocommit`): runs directly on `cur`.
    - Any other live psycopg status (`INERROR`, `ACTIVE`, `UNKNOWN`, or `IDLE`
      without callable `conn.transaction`): fails closed with `RuntimeError`.
    """
    mode, conn = _check_snapshot_connection(cur)
    with _enter_read_snapshot(cur, mode, conn):
        yield


def _assert_live_session_tenant(cur, tenant_id: object) -> str:
    """Enforce session tenancy on every cursor bound to a database connection
    and return canonical lowercase hyphenated `tenant_id` (#3435, #3594, #3595).

    Order on connected cursors (`cur.connection is not None`):
      1. Read the session tenant via `tenancy.session_tenant(cur)` FIRST so
         transport errors (`OperationalError`/`InterfaceError`) propagate
         unmasked and unset/unreadable `app.tenant_id` refuses without ever
         touching raw `tenant_id`.
      2. Validate & canonicalize `tenant_id` via `_require_canonical_tenant_id`
         (exact `str` or initialized `uuid.UUID`, value-free, zero `repr()`/
         `str()`).
      3. Compare canonical session tenant against canonical `tenant_id`.

    Legacy zero-DB cursor doubles without `.connection` skip the GUC query and
    validate/canonicalize `tenant_id` directly.
    """
    if getattr(cur, "connection", None) is None:
        return _require_canonical_tenant_id(tenant_id)
    try:
        raw_session = session_tenant(cur)
    except _PG_TRANSPORT_ERRORS:
        raise
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "this session's `app.tenant_id` is not a readable tenant id "
            f"({exc.__class__.__name__})"
        ) from exc
    try:
        canonical_session = _require_canonical_tenant_id(raw_session)
    except ValueError:
        raise ValueError(
            "this session's `app.tenant_id` is not a readable tenant id "
            "(ValueError)"
        ) from None
    canonical_tid = _require_canonical_tenant_id(tenant_id)
    if canonical_session != canonical_tid:
        raise ValueError(
            f"the session's tenant is {canonical_session!r} and this work is "
            f"for {canonical_tid!r}: where row-level security binds it applies "
            "the SESSION's, so the answer would be about a different "
            "campus. Where it does not bind, a read carrying its own "
            "tenant predicate succeeds against whatever tenant it was "
            "handed — the campus this work names, read by a session with "
            "no authority over it. The `console.*` definer views bind "
            "either way and would answer about the SESSION's campus"
        )
    return canonical_tid


def _require_canonical_tenant_id(tenant_id: object) -> str:
    """Validate `tenant_id` as an exact `str` or initialized exact `uuid.UUID`
    in a PostgreSQL-accepted UUID form without reflecting raw input values or
    invoking untrusted `__repr__`/`__str__` (#3435, #3595)."""
    t_tid = type(tenant_id)
    if t_tid is UUID:
        raw_int = getattr(tenant_id, "int", _MISSING)
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(
                "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
            )
        return str(UUID(int=raw_int))
    if t_tid is not str or not (32 <= len(tenant_id) <= 38):
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    try:
        return require_canonical_uuid(tenant_id, field="tenant_id")
    except ValueError:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _require_clean_str(value: object, *, field: str) -> str:
    """Validate an exact `str` containing no NUL bytes (`\\x00`) or lone
    UTF-16 surrogates (`\\ud800-\\udfff`) without echoing raw input (#3595)."""
    if type(value) is not str:
        raise ValueError(
            f"{field} must be an exact str, got {type(value).__name__}"
        )
    if _NUL_OR_SURROGATE_RE.search(value) is not None:
        raise ValueError(
            f"{field} must not contain NUL bytes or lone UTF-16 surrogates"
        )
    return value


def _validate_entities(entities: object) -> tuple[str, ...]:
    """Validate `entities` as an exact built-in `list` or `tuple` of exact
    `str` values free of NUL bytes and lone UTF-16 surrogates, and materialize
    once into an immutable `tuple[str, ...]` (#3431, #3595). Uses identity
    checks (`is`) so metaclass `__eq__` spoofs, `SplitEntityStr`, container
    subclasses, `str`/`bytes`/`dict`/`Mapping`/sets, and generators are all
    rejected with `ValueError`."""
    t_entities = type(entities)
    if t_entities is not list and t_entities is not tuple:
        raise ValueError(
            f"entities must be an exact list or tuple of exact str, "
            f"got {t_entities.__name__}"
        )
    out: list[str] = []
    for item in entities:
        out.append(_require_clean_str(item, field="every entity in entities"))
    return tuple(out)


def _snapshot_now(
    now: object,
) -> tuple[datetime, timedelta | None, timezone | ZoneInfo | None]:
    """Validate exact `type(now) is datetime`, read `now.utcoffset()` STRICTLY
    ONCE when tz-aware, and freeze untrusted custom `tzinfo` subclasses (such
    as `FlipTz`) into a plain `datetime.timezone(offset)` so no hostile
    `utcoffset()` / `fromutc()` can shift or crash deadline computation (#3431).

    Exact stdlib `datetime.timezone` and `zoneinfo.ZoneInfo` instances are
    preserved intact so DST transitions (#2815) and boundary clamping (#2586)
    keep their exact zone semantics.
    """
    if type(now) is not datetime:
        raise ValueError(
            f"now must be an exact datetime, got {type(now).__name__}"
        )
    tz = now.tzinfo
    if tz is None:
        return now, None, None
    try:
        offset = now.utcoffset()
    except Exception as exc:
        raise ValueError(
            f"now.utcoffset() failed ({exc.__class__.__name__})"
        ) from None
    if (
        type(offset) is not timedelta
        or not (-timedelta(days=1) < offset < timedelta(days=1))
    ):
        raise ValueError(
            "now.utcoffset() must return an exact timedelta strictly within "
            f"(-24h, +24h), got {type(offset).__name__}"
        )
    t_tz = type(tz)
    if t_tz is timezone or t_tz is ZoneInfo:
        return now, offset, tz
    fixed_tz = timezone(offset)
    clean_now = datetime(
        now.year,
        now.month,
        now.day,
        now.hour,
        now.minute,
        now.second,
        now.microsecond,
        tzinfo=fixed_tz,
    )
    return clean_now, offset, fixed_tz


@dataclass(frozen=True)
class Assignment:
    """§5.2's typed assignment. `owner_ref` is a DUTY SEAT, never a
    person: routing needs to know which desk answers, not who is sitting
    at it (§10 minimization). The seat resolves to a human at assignment
    time, which is a later stage's business."""
    owner_ref: str
    backups: tuple[str, ...]
    accepted_sla: timedelta
    ack_deadline: datetime
    release_id: str
    #: WHICH EDGES, in order, with their types — §5.2's "rule path is
    #: recorded … so every routing is explainable and replayable".
    rule_path: tuple[tuple[str, str, str], ...]
    #: **THE SUCCESS PATH USED TO THROW THESE AWAY**, and a property
    #: found it: `_partition_known` computes both buckets before
    #: routing, `RoutingException` carried them, and `Assignment`
    #: carried neither. So a report naming two assets — one owned, one
    #: the release has never heard of — resolved to an owner, sealed
    #: clean, and told nobody that half the report was invisible. **A
    #: successful routing that silently drops a named entity is the
    #: presumed-versus-confirmed defect at the routing layer**: the card
    #: looks fully handled and one of the things a person reported was
    #: never seen at all.
    #:
    #: The property that caught it (class 10, "every named entity lands
    #: in exactly one bucket") had been written to SKIP assignments,
    #: because the dataclass could not answer for them. **A property
    #: narrowed to what the implementation can answer measures the
    #: implementation, not the law.**
    reached: tuple[str, ...] = field(default_factory=tuple)
    unknown_entities: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RoutingException:
    """No owner resolvable. **The PARTIAL PATH is the point.**

    The design predicted I would record the failure and forget the path
    so far, and the path so far is the half an operator can act on: it
    says how far the graph got and where it stopped, which is the
    difference between "we could not route this" and "we reached the
    elevator, found no owning desk for a pest report, and stopped".
    """
    reason: str
    reached: tuple[str, ...]
    partial_path: tuple[tuple[str, str, str], ...]
    release_id: str
    #: Every entity the caller named that the release does not contain.
    #: Separated from `reached` because "I do not know this asset" and "I
    #: know it and nobody owns it" are different operator problems.
    unknown_entities: tuple[str, ...] = field(default_factory=tuple)


def routing_edge_types(cur, ontology_release: str) -> frozenset[str]:
    """The edge types routing may traverse, DERIVED from the ratified
    ontology. See the module docstring for why this is not a literal."""
    mode, conn = _check_snapshot_connection(cur)
    _require_clean_str(ontology_release, field="ontology_release")
    # **`graph.edge_expansion`, NOT `spine.ontology_types`.** A door
    # found routing reading base tables in a schema the routing role
    # holds no USAGE on: as `spine_routing_reader` this raised
    # `permission denied for schema spine` before doing anything, so the
    # code could only ever run as something more privileged — and the
    # "class gate as a PRIVILEGE" was a true fact about a role NOTHING
    # ROUTES AS. Reading only `graph` is what makes the claim about the
    # code path instead of about a role in a catalog.
    with _enter_read_snapshot(cur, mode, conn):
        cur.execute(
            "SELECT edge_type FROM graph.edge_expansion "
            "WHERE release_id = %s AND expands = %s",
            (ontology_release, ROUTING_MARK))
        return frozenset(r[0] for r in cur.fetchall())


def _select_release_in_force(cur, tenant_id: str) -> tuple[str, str]:
    """Read the release in force inside an already-verified snapshot."""
    cur.execute(
        "SELECT release_id, ontology_release FROM graph.releases "
        "WHERE tenant_id = %s "
        "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (tenant_id,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            "no graph release is in force for this tenant: routing cannot "
            "resolve an owner from a graph that does not exist, and "
            "guessing one would be the opposite of §5.2's determinism")
    return row[0], row[1]


def _release_in_force(cur, tenant_id: str) -> tuple[str, str]:
    """The release in force is the most recently RATIFIED one.

    **`ORDER BY release_id DESC` was a STRING sort wearing a recency
    order's clothes** — a door measured `…/v10` losing to `…/v9`
    because '9' > '1', so the tenth ratification would have silently
    kept routing on the ninth's graph: decommissioned seats staying
    owners, new owners never reached. Ratification is the act that
    makes a release current (every release row records `ratified_at`),
    so the date is the law and the id is only the TIEBREAK for two
    ratified the same day — where it is again a string, which is named
    as a residue in the ledger (Q-17) rather than hidden here."""
    with _read_snapshot(cur):
        tenant_id = _assert_live_session_tenant(cur, tenant_id)
        return _select_release_in_force(cur, tenant_id)


def resolve(cur, *, tenant_id: str, issue_class: str,
            entities: list[str], urgency: str, calendar_window: str,
            now: datetime) -> Assignment | RoutingException:
    """Resolve ownership, or refuse with the path so far.

    `now` is passed in rather than read from the clock: a routing
    decision must be replayable, and a function that reads `now()`
    internally can never be replayed to the same answer.
    """
    with _read_snapshot(cur):
        # Tenancy-first (#3435, #3595): verify connection state and session
        # tenancy (without touching raw `tenant_id` when GUC is unset/broken),
        # then validate/canonicalize `tenant_id`, compare against session, and
        # only then validate secondary arguments or read `graph.*`.
        tenant_id = _assert_live_session_tenant(cur, tenant_id)

        _require_clean_str(issue_class, field="issue_class")
        entities_tuple = _validate_entities(entities)
        _require_clean_str(urgency, field="urgency")
        _require_clean_str(calendar_window, field="calendar_window")
        clean_now, _, _ = _snapshot_now(now)

        release_id, ontology = _select_release_in_force(cur, tenant_id)
        walkable = routing_edge_types(cur, ontology)
        if not walkable:
            raise ValueError(
                f"the ratified ontology {ontology!r} marks no edge type "
                f"{ROUTING_MARK!r}, so routing has nothing lawful to traverse. "
                "This is a release defect, not a routing outcome — refusing "
                "loudly beats resolving through edges impact reserves")

        known, unknown = _partition_known(cur, release_id, entities_tuple)
        path: list[tuple[str, str, str]] = []
        reached: list[str] = list(known)

        found = _first_owner(cur, release_id, known, issue_class, walkable, path)
        owner = found
        next_backup: dict[str, str] = {}
        # **THE CALENDAR WAS ACCEPTED AND IGNORED, WHICH IS A LIE IN A
        # SIGNATURE.** §5.2's inputs are `(issue_class, entities, urgency,
        # calendar)`; the seed models `scheduled_at` from each seat to a
        # window; and resolution used none of it. A parameter a function
        # takes and does not read teaches every caller that it matters when
        # it does not — so it is used here or it comes out, and it is used.
        if owner is not None:
            owner, next_backup = _answering_in_window_with_backups(
                cur, release_id, owner, calendar_window, walkable, path
            )
        if owner is None:
            # **TWO CAUSES, TWO REASONS — a door's P1, and it was the grave
            # kind.** This used to return ONE reason string for both ways of
            # arriving here, and the string was the first cause's: "no duty
            # seat owns this issue class". When `_first_owner` HAD found an
            # owner and `_answering_in_window` found nobody on shift, that
            # sentence was FALSE — and it was sealed into the append-only
            # store alongside a partial path whose `route_to` hop affirms
            # the owner it denies. An auditor reading the reason would
            # repair the wrong thing (add a redundant edge) while the real
            # defect (a rota gap) kept the next card unanswered too. The
            # reason names the cause that actually happened, and property
            # p22 holds the reason to the path across the whole generated
            # corpus.
            if found is None:
                reason = ("no duty seat owns this issue class for any named "
                          "entity in the release in force")
            else:
                reason = ("an owning desk was reached and no seat in its "
                          f"chain answers the {calendar_window!r} window — "
                          "a rota gap, not a missing owner")
            return RoutingException(
                reason=reason,
                reached=tuple(reached), partial_path=tuple(path),
                release_id=release_id, unknown_entities=tuple(unknown))

        backups = _backups_from_walk(owner, next_backup, path)
        policies = _one_hop(cur, release_id, owner, "governed_by", walkable, path)
        ack, sla = _tightest_clocks(cur, release_id, policies, urgency)
        ack_deadline = _compute_ack_deadline(clean_now, ack)
        return Assignment(
            owner_ref=owner, backups=tuple(backups), accepted_sla=sla,
            ack_deadline=ack_deadline, release_id=release_id,
            rule_path=tuple(path), reached=tuple(reached),
            unknown_entities=tuple(unknown))


def _max_ack_deadline_for_tz(tz: timezone | ZoneInfo) -> datetime:
    """Maximum `datetime` in trusted stdlib `tz` (`datetime.timezone` or
    `ZoneInfo`) that remains safely convertible to UTC."""
    local_max = datetime.max.replace(tzinfo=tz)
    try:
        local_max.astimezone(timezone.utc)
        return local_max
    except OverflowError:
        return datetime.max.replace(tzinfo=timezone.utc).astimezone(tz)


def _min_ack_deadline_for_tz(tz: timezone | ZoneInfo) -> datetime:
    """Minimum `datetime` in trusted stdlib `tz` (`datetime.timezone` or
    `ZoneInfo`) that remains safely convertible to UTC."""
    local_min = datetime.min.replace(tzinfo=tz)
    try:
        local_min.astimezone(timezone.utc)
        return local_min
    except OverflowError:
        return datetime.min.replace(tzinfo=timezone.utc).astimezone(tz)


def _max_ack_deadline(now: datetime) -> datetime:
    """Maximum `datetime` in `now.tzinfo` that remains safely convertible to
    UTC (`astimezone(timezone.utc)` never raises `OverflowError`).

    For UTC and non-negative offsets (`offset >= 0`), `datetime.max` with
    `now.tzinfo` converts to a UTC time `<= datetime.max` and stays safe.
    For negative offsets (`offset < 0`), `datetime.max` in local time exceeds
    UTC `datetime.max`, so we convert UTC `datetime.max` into `now.tzinfo`.
    """
    _clean_now, offset, out_tz = _snapshot_now(now)
    if out_tz is None or offset is None:
        return datetime.max
    return _max_ack_deadline_for_tz(out_tz)


def _min_ack_deadline(now: datetime) -> datetime:
    """Minimum `datetime` in `now.tzinfo` that remains safely convertible to
    UTC (`astimezone(timezone.utc)` never raises `OverflowError`)."""
    _clean_now, offset, out_tz = _snapshot_now(now)
    if out_tz is None or offset is None:
        return datetime.min
    return _min_ack_deadline_for_tz(out_tz)


def _compute_ack_deadline(now: datetime, ack: timedelta) -> datetime:
    """Add real elapsed time `ack` (falling back to `_UNGOVERNED_ACK` and then
    the boundary UTC-convertible timestamp in `now.tzinfo`) so neither PEP-495
    wall-clock DST skew on `ZoneInfo`, local/UTC `OverflowError` (#2586, #2815),
    nor `EvilNow`/`FlipTz` multi-read `utcoffset()` TOCTOU (#3431) can corrupt
    the deadline."""
    if type(ack) is not timedelta:
        raise ValueError(
            f"ack must be an exact timedelta, got {type(ack).__name__}"
        )
    clean_now, offset, out_tz = _snapshot_now(now)
    if out_tz is None or offset is None:
        for delta in (ack, _UNGOVERNED_ACK):
            try:
                return clean_now + delta
            except OverflowError:
                if delta < timedelta(0):
                    return datetime.min
                continue
        return datetime.max

    utc_min = datetime.min.replace(tzinfo=timezone.utc)
    utc_max = datetime.max.replace(tzinfo=timezone.utc)
    # Apply `+ (delta - offset)` directly against `naive_utc` so valid
    # Year-0001 positive-offset deadlines (where `naive_utc - offset` alone
    # would underflow Year 0001, but `naive_utc + delta - offset` is a valid
    # Year-0001 UTC instant) are never truncated early (#3595), and never call
    # `now.astimezone(timezone.utc)` (which would re-invoke `utcoffset()`).
    naive_utc = datetime(
        clean_now.year,
        clean_now.month,
        clean_now.day,
        clean_now.hour,
        clean_now.minute,
        clean_now.second,
        clean_now.microsecond,
        tzinfo=timezone.utc,
    )

    for delta in (ack, _UNGOVERNED_ACK):
        try:
            net_delta = delta - offset
        except OverflowError:
            if delta < timedelta(0):
                return _min_ack_deadline_for_tz(out_tz)
            continue
        try:
            cand_utc = naive_utc + net_delta
        except OverflowError:
            if net_delta < timedelta(0):
                return _min_ack_deadline_for_tz(out_tz)
            continue
        if cand_utc < utc_min:
            return _min_ack_deadline_for_tz(out_tz)
        if cand_utc > utc_max:
            continue
        try:
            candidate = cand_utc.astimezone(out_tz)
            candidate.astimezone(timezone.utc)
            return candidate
        except OverflowError:
            if cand_utc.year == 1:
                return _min_ack_deadline_for_tz(out_tz)
            continue
    return _max_ack_deadline_for_tz(out_tz)


def _partition_known(cur, release_id, entities):
    entities_tuple = _validate_entities(entities)
    cur.execute("SELECT node_id FROM graph.nodes WHERE release_id = %s "
                "  AND node_id = ANY(%s)", (release_id, list(entities_tuple)))
    known = {r[0] for r in cur.fetchall()}
    # Order preserved from the caller's list so the record reads the way
    # the operator's screen will.
    return ([e for e in entities_tuple if e in known],
            [e for e in entities_tuple if e not in known])


def _first_owner(cur, release_id, entities, issue_class, walkable, path):
    """The first entity, in the caller's order, with a `route_to` edge
    whose `issue_class` matches — or whose `issue_class` is absent, which
    the release uses to mean "any class of this entity"."""
    _require_clean_str(issue_class, field="issue_class")
    if "route_to" not in walkable:
        return None
    for entity in entities:
        cur.execute(
            "SELECT dst_node, attrs->>'issue_class' FROM graph.edges "
            "WHERE release_id = %s AND src_node = %s AND edge_type = "
            "'route_to' ORDER BY dst_node", (release_id, entity))
        for dst, edge_class in cur.fetchall():
            if edge_class is None or edge_class == issue_class:
                path.append((entity, "route_to", dst))
                return dst
    return None


def _walk_backup_chain(
    cur, release_id: str, seat: str, walkable
) -> tuple[list[str], dict[str, str]]:
    """Walk the deterministic `backup_to` functional chain from `seat` ONCE,
    returning `(chain, next_backup)` where `next_backup` also preserves any
    cycle-closing edge so downstream backup derivation needs ZERO second
    `graph.edges` queries even under caller-owned `READ COMMITTED` (#3594)."""
    chain: list[str] = []
    next_backup: dict[str, str] = {}
    seen = {seat}
    node = seat
    while True:
        if len(chain) > _MAX_CHAIN_HOPS:
            raise RuntimeError(
                f"the 'backup_to' walk from {seat!r} exceeded {_MAX_CHAIN_HOPS} "
                "hops without repeating a node — the cycle guard is not holding"
            )
        chain.append(node)
        if "backup_to" not in walkable:
            break
        cur.execute(
            "SELECT dst_node FROM graph.edges WHERE release_id = %s "
            "AND src_node = %s AND edge_type = 'backup_to' "
            "ORDER BY dst_node LIMIT 1", (release_id, node))
        row = cur.fetchone()
        if row is None:
            break
        nxt = row[0]
        next_backup[node] = nxt
        if nxt in seen:
            break
        seen.add(nxt)
        node = nxt
    return chain, next_backup


def _backups_from_walk(
    owner: str, next_backup: dict[str, str], path: list[tuple[str, str, str]]
) -> list[str]:
    """Derive the simple-path backup chain starting from `owner` out of the
    already-walked `next_backup` map, recording each hop on `path` without
    re-querying `graph.edges` (#3594)."""
    out: list[str] = []
    seen = {owner}
    node = owner
    while node in next_backup:
        nxt = next_backup[node]
        if nxt in seen:
            break
        path.append((node, "backup_to", nxt))
        out.append(nxt)
        seen.add(nxt)
        node = nxt
    return out


def _answering_in_window_with_backups(
    cur, release_id, seat, window, walkable, path
) -> tuple[str | None, dict[str, str]]:
    """Select the answering seat along `seat`'s backup chain and return both
    the winning seat and the walked `next_backup` map so `resolve()` never
    re-queries `backup_to` (#3594)."""
    _require_clean_str(window, field="calendar_window")
    chain, next_backup = _walk_backup_chain(cur, release_id, seat, walkable)

    # Cache `_rota()` per seat ONCE so Pass 1 and Pass 2 never observe
    # conflicting rota rows for the same seat even under an outer
    # `READ COMMITTED` transaction (#3435).
    rotas: dict[str, set[str]] = {}
    for want_explicit in (True, False):
        for i, candidate in enumerate(chain):
            if candidate not in rotas:
                rotas[candidate] = _rota(cur, release_id, candidate)
            declared = rotas[candidate]
            if want_explicit and window not in declared:
                continue
            if not want_explicit and declared:
                continue
            for j in range(i):
                path.append((chain[j], "backup_to", chain[j + 1]))
            return candidate, next_backup
    return None, next_backup


def _answering_in_window(cur, release_id, seat, window, walkable, path):
    """The first seat, from `seat` down its backup chain, that answers in
    `window`.

    **THE RELEASE SEMANTIC, DECIDED AND RECORDED HERE RATHER THAN LEFT
    IMPLICIT:** a seat with NO `scheduled_at` edge at all is available in
    every window; a seat WITH them must list this one. The graph declares
    a rota only where there is one, so silence means "no restriction",
    not "never on duty". The other reading — silence means unavailable —
    would take every unscheduled seat out of routing the moment a single
    rota was added somewhere else in the release, which is a trap laid
    for whoever writes the next graph.

    This is why the campus seeds `seat-facilities-oncall` against
    `cal-after-hours`: at 2 a.m. the vertical-transport desk is dark, and
    a routing decision that cheerfully assigns a closed desk is a card
    nobody picks up until morning.
    """
    owner, _ = _answering_in_window_with_backups(
        cur, release_id, seat, window, walkable, path
    )
    return owner


def _rota(cur, release_id, seat):
    """The windows this seat DECLARES. Empty means it declares none —
    which is not the same as declaring it is never on duty."""
    cur.execute(
        "SELECT n.attrs->>'window' FROM graph.edges e JOIN graph.nodes n "
        "ON n.release_id = e.release_id AND n.node_id = e.dst_node "
        "WHERE e.release_id = %s AND e.src_node = %s "
        "  AND e.edge_type = 'scheduled_at'", (release_id, seat))
    return {r[0] for r in cur.fetchall()}


def _chain(cur, release_id, start, edge_type, walkable, path):
    """Follow `edge_type` from `start` until it runs out.

    A simple path cannot revisit a node, so `seen` terminates every cycle.
    `_MAX_CHAIN_HOPS` serves as the defensive belt converting a broken cycle
    guard or runaway cursor into a loud `RuntimeError` without issuing a
    separate `SELECT count(*) FROM graph.nodes` query that could tear under
    an outer `READ COMMITTED` transaction (#3435).
    """
    if edge_type not in walkable:
        return []
    out, seen, node = [], {start}, start
    while True:
        cur.execute(
            "SELECT dst_node FROM graph.edges WHERE release_id = %s "
            "AND src_node = %s AND edge_type = %s ORDER BY dst_node LIMIT 1",
            (release_id, node, edge_type))
        row = cur.fetchone()
        if row is None or row[0] in seen:
            return out
        if len(out) >= _MAX_CHAIN_HOPS:
            raise RuntimeError(
                f"the {edge_type!r} walk from {start!r} exceeded "
                f"{_MAX_CHAIN_HOPS} hops without repeating a node — the "
                "cycle guard is not holding, and without this bound the call "
                "would not return at all")
        path.append((node, edge_type, row[0]))
        out.append(row[0])
        seen.add(row[0])
        node = row[0]


def _one_hop(cur, release_id, start, edge_type, walkable, path):
    """Return every outgoing `edge_type` destination one hop from `start` in
    deterministic `dst_node` order, recording each traversed edge on `path`.
    Empty tuple when `edge_type` is not walkable or no edge exists."""
    if edge_type not in walkable:
        return ()
    cur.execute(
        "SELECT dst_node FROM graph.edges WHERE release_id = %s "
        "AND src_node = %s AND edge_type = %s ORDER BY dst_node",
        (release_id, start, edge_type))
    dsts = tuple(row[0] for row in cur.fetchall())
    for dst in dsts:
        path.append((start, edge_type, dst))
    return dsts


#: The floor a seat with no governing policy falls back to. Named, not
#: buried: an unpoliced seat gets the TIGHTEST clock rather than the
#: loosest, because the failure direction that harms a person is the one
#: where nobody is watching a slow response. The same pair serves a
#: governed seat whose policy omits the report's urgency (`_clocks`).
#:
#: PROVISIONAL (ruling 209; decided for issue 956 on 26 November 2026): both
#: numbers bind the fictional campus only; a real campus sets its own at
#: seating. Their row is in `exchange/PROVISIONAL_SETTINGS.md` (the section
#: of 2026-11-26, issue 956). Witnessed through the route entry by
#: `test_ungoverned_seat_clock`.
_UNGOVERNED_ACK = timedelta(minutes=5)
_UNGOVERNED_SLA = timedelta(minutes=30)


#: Hard upper bound on any policy clock in whole minutes (1 year, matching
#: `console_api.py`; safely below PostgreSQL `INT4` max and `datetime.max`
#: overflow). Any value outside `[1, _MAX_POLICY_MINUTES]` fails tight.
_MAX_POLICY_MINUTES = 525_600


def _positive_minutes(value) -> int | None:
    """An exact whole positive integer number of minutes in
    `[1, _MAX_POLICY_MINUTES]`, matching `owed._named`'s whole-minute
    discipline and rejecting booleans, floats, strings, zero, negatives,
    and overflow/INT4-exceeding values."""
    if type(value) is not int or value < 1 or value > _MAX_POLICY_MINUTES:
        return None
    return value


def _tightest_clocks(cur, release_id, policies, urgency):
    """Compute the tightest (minimum) positive `(ack, sla)` across every
    governing policy edge on the seat. When multiple `governed_by` policies
    apply, each clock axis takes its minimum across all of them so a looser
    policy can never hide a tighter safety clock regardless of `dst_node`
    order."""
    _require_clean_str(urgency, field="urgency")
    if policies is None:
        policy_list: tuple[str, ...] = ()
    elif isinstance(policies, str):
        policy_list = (policies,)
    else:
        policy_list = tuple(policies)
    if not policy_list:
        return _clocks(cur, release_id, None, urgency)
    pairs = [_clocks(cur, release_id, policy, urgency)
             for policy in policy_list]
    return min(ack for ack, _ in pairs), min(sla for _, sla in pairs)


def _clocks(cur, release_id, policy, urgency):
    # `calendar_window` was a parameter here and never read — **my own
    # law ("an accepted-and-ignored parameter is a lie in a signature"),
    # re-created one function after I applied it.** A door found it.
    # Removed rather than used: the window selects WHO answers, and the
    # policy sets the clocks for whoever that is.
    _require_clean_str(urgency, field="urgency")
    if policy is None:
        return _UNGOVERNED_ACK, _UNGOVERNED_SLA
    cur.execute("SELECT attrs FROM graph.nodes WHERE release_id = %s "
                "AND node_id = %s", (release_id, policy))
    row = cur.fetchone()
    attrs = row[0] if row and isinstance(row[0], dict) else {}
    ack_map = attrs.get("ack_minutes")
    sla_map = attrs.get("sla_minutes")
    ack = _positive_minutes(
        ack_map.get(urgency) if isinstance(ack_map, dict) else None)
    sla = _positive_minutes(
        sla_map.get(urgency) if isinstance(sla_map, dict) else None)
    if ack is None or sla is None:
        # An urgency the policy omits on either axis is not a reason to invent
        # a generous clock or loosen a tighter named one (#1194). FAIL TOWARD
        # THE SAFE DIRECTION on each axis while keeping `sla >= ack`.
        ack_td = (_UNGOVERNED_ACK if ack is None
                  else min(timedelta(minutes=ack), _UNGOVERNED_ACK))
        sla_td = (_UNGOVERNED_SLA if sla is None
                  else min(timedelta(minutes=sla), _UNGOVERNED_SLA))
        return min(ack_td, sla_td), sla_td
    ack_td = timedelta(minutes=ack)
    sla_td = timedelta(minutes=sla)
    return min(ack_td, sla_td), sla_td
