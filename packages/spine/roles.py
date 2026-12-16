"""Who holds a role on a campus: the one reader of `spine.operator_roles`.

The table is migration 0137's, and on the fictional campus its rows are the
registry `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` (the founder's ruling 259
of 2026-10-13, class 5). ARCHITECTURE §7.1: "Every acting human maps to a
tenant named-humans registry entry … approvals and appeals resolve to these,
by construction", with roles "scoped by zone/building where the graph says
so". A grant names a seat of `spine.operators`; a seat that has left
(`active` false, 0092) holds nothing.

**Who will call it, and for what (no caller is wired in this unit, REG-1):**
  - AC-2's cure 5: `notify/compose.py::record_approval` trusts its
    `approver_ref` argument for every caller but the console; it will ask
    `holds(..., role="approver", zone=<the card's zone>)` and refuse an
    approval by a seat that holds no approval right there.
  - AC-16's fork F-2 (ARCHITECTURE §7.1, "only the tenant's designated shield
    officer resolves them"): the shield resolution will ask
    `holders(..., role="shield_officer")`, then `"shield_backup"` when the
    officer's seat has left.

**Zones are read literally.** A campus-wide grant (NULL zone) answers for
every zone and for `zone=None`; a zoned grant answers for its own zone only.
ponytail: containment is not walked (a grant on `zone-north` does not answer
for `bldg-aspen` inside it); the caller resolves a card's zone. Upgrade: walk
the graph's `contains` edges here if a consumer needs it.

**For AC-2's cure-5 brief (round 2, door 5107's A2).** A card located at a
space, an entrance or an asset carries none of the four zone and building
nodes the registry grants, so a zoned approver is refused on it (fail
closed). Either the caller resolves the card's place to its nearest ancestor
zone or building node and asks for that, or this reader walks `contains`.
Which one is the hand's to choose at AC-2's round; nothing here chooses it.

(2026-11-22, issue #651: ~~"no caller is wired in this unit"~~: the appeal's
routing is its first caller. `appeal.py` reads `CAMPUS_WIDE_SEATS` and
`SHIELD_SEATS` below inside its own routing statement: after the on-call
contact and the roster's backup, a member's contest reaches the seats this
registry names campus-wide, the on-call role before the approval right, by
handle, and never a shield seat.)
"""
from __future__ import annotations

from contextlib import contextmanager
import re

from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except Exception:  # pragma: no cover
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

#: 0137's `operator_roles_role_is_known`, the same four words: a role outside
#: them is refused on read as the CHECK refuses it on write, so a caller's
#: typo never reads as "nobody holds it" (round 2, door 5107's A4).
_ROLES = ("approver", "shield_officer", "shield_backup", "on_call")

_HOLDS = (
    "FROM spine.operator_roles r JOIN spine.operators o "
    "ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
    "WHERE r.tenant_id = %(t)s AND o.tenant_id = %(t)s AND r.role = %(r)s "
    "AND o.active AND (r.zone IS NULL OR r.zone = %(z)s)")


#: The seats this registry names CAMPUS-WIDE that can hold a member's appeal
#: (issue #651), as a subquery of `(rank, handle)` over `%(t)s`: the on-call
#: role (rank 0) before the approval right (rank 1); the caller orders by
#: rank, then handle, and joins `spine.operators` for an active seat. It is
#: a fragment, not a function, because the appeal's routing reads it in ONE
#: statement with the rest of its order and with the seats she contests.
CAMPUS_WIDE_SEATS = (
    "SELECT CASE r.role WHEN 'on_call' THEN 0 ELSE 1 END AS rank, r.handle "
    "FROM spine.operator_roles r WHERE r.tenant_id = %(t)s "
    "AND r.zone IS NULL AND r.role IN ('on_call', 'approver')")

#: The shield seats (AC-16, #596; ruling 140): outside the dispatch and
#: approval chain, so an appeal is never routed to one (issue #651). A
#: subquery of `handle` over `%(t)s`.
SHIELD_SEATS = (
    "SELECT r.handle FROM spine.operator_roles r WHERE r.tenant_id = %(t)s "
    "AND r.role IN ('shield_officer', 'shield_backup')")

#: Correlated form of `SHIELD_SEATS` over an outer `spine.operators o` row, for
#: positional-`%s` SQL queries that cannot mix `%(t)s` named placeholders.
SHIELD_SEATS_CORRELATED = (
    "SELECT r.handle FROM spine.operator_roles r WHERE r.tenant_id = o.tenant_id "
    "AND r.role IN ('shield_officer', 'shield_backup')"
)

#: Ruling 140 / AC-16: routine refusal message when a shield seat attempts an
#: operational act outside the shield domain.
SHIELD_SEAT_MESSAGE = (
    "A shield seat stands outside the dispatch and approval chain (ruling 140), "
    "so it cannot perform this operational act: another active seat must. "
    "Nothing was written."
)


class ShieldSeatRefused(PermissionError):
    """Raised when a shield seat (`shield_officer` or `shield_backup`) attempts
    an operational act outside the shield domain (ruling 140)."""

    def __init__(self, message: str = SHIELD_SEAT_MESSAGE, *,
                 code: str = "shield_seat"):
        super().__init__(message)
        self.code = code
        self.message = message

    def detail(self) -> dict:
        return {"code": self.code, "message": self.message}


#: 0092's `operators_handle_is_a_name` (`CHECK (handle ~ '^[!-~]{1,64}$')`):
#: bounded printable non-whitespace ASCII only (rejects leading/trailing
#: whitespace, embedded spaces, control chars, and non-ASCII invisibles such as
#: U+034F, U+2800, U+3164 pre-DB).
_CANONICAL_HANDLE_RE = re.compile(r"^[!-~]{1,64}$")


def is_canonical_operator_handle(handle: str | None) -> bool:
    """True when `handle` satisfies 0092's `operators_handle_is_a_name`
    constraint (`^[!-~]{1,64}$`): bounded printable non-whitespace ASCII
    exact ``str``."""
    return type(handle) is str and _CANONICAL_HANDLE_RE.fullmatch(handle) is not None


def _require_handle(handle: str) -> str:
    if not is_canonical_operator_handle(handle):
        raise ValueError(
            "an operational actor handle must be a canonical non-empty handle "
            "with no leading, trailing, whitespace, invisible, or control "
            "characters")
    return handle


def _require_zone(zone: str | None) -> str | None:
    if zone is None:
        return None
    if type(zone) is not str:
        raise ValueError(
            f"zone must be None or an exact str, got {type(zone).__name__}")
    if "\x00" in zone:
        raise ValueError("zone must not contain NUL bytes")
    try:
        zone.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("zone must be valid UTF-8 (no lone surrogates)") from exc
    return zone


def _conn_flag_true(conn: object, attr: str) -> bool:
    """True when a connection's ``closed``/``broken`` attribute is a truthy
    exact ``bool`` or ``int`` (e.g. ``True`` or psycopg2-style ``1``), while
    remaining compatible with minimal fakes and ``MagicMock`` doubles."""
    val = getattr(conn, attr, False)
    return (type(val) is bool or type(val) is int) and bool(val)


@contextmanager
def _read_snapshot(conn):
    """Run a role read in one atomic snapshot without leaking an open
    transaction (#3296, #3486).

    - ``IDLE`` (both ``autocommit=False`` and ``autocommit=True``): enters a
      ``REPEATABLE READ, READ ONLY`` transaction via ``conn.transaction()``,
      returning ``conn`` cleanly to ``IDLE`` on both normal return and
      exception.
    - ``INTRANS`` (caller-owned transaction): runs directly on ``conn``
      without nesting ``BEGIN`` or ``SET TRANSACTION``.
    - Offline test doubles/mocks without a live ``TransactionStatus`` enum:
      runs directly on ``conn``.
    - Closed/broken connections or any other live psycopg status
      (``INERROR``, ``ACTIVE``, ``UNKNOWN``): fails closed with
      ``RuntimeError``.
    """
    if _conn_flag_true(conn, "closed"):
        raise RuntimeError("roles read refused: connection is closed")
    if _conn_flag_true(conn, "broken"):
        raise RuntimeError("roles read refused: connection is broken")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if type(tx_status) is int and tx_status not in (0, 2):
        raise RuntimeError(
            f"roles read refused: connection transaction_status is "
            f"{tx_status!r} (expected IDLE or INTRANS)"
        )
    if (
        _PgTransactionStatus is None
        or not isinstance(tx_status, _PgTransactionStatus)
    ):
        yield
        return
    if tx_status is _TX_IDLE:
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
        f"roles read refused: connection transaction_status is "
        f"{tx_status!r} (expected IDLE or INTRANS)"
    )


def is_shield_seat(cur, tenant_id: str, handle: str) -> bool:
    """True when `handle` holds `shield_officer` or `shield_backup` on
    `tenant_id` (reads `SHIELD_SEATS` on the caller's cursor). Refuses
    (`ValueError`) when `tenant_id` is not a canonical UUID, when the session
    cannot see `tenant_id` (preventing a silent False read through FORCE RLS),
    or when `handle` is not a canonical exact-`str` operator handle."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    handle = _require_handle(handle)
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM (" + SHIELD_SEATS
        + ") s WHERE s.handle = %(h)s)",
        {"t": tenant_id, "h": handle},
    )
    return bool(cur.fetchone()[0])


def require_active_non_shield_operator(cur, tenant_id: str, handle: str, *,
                                       lock_row: bool = True,
                                       lock_roles: bool = True) -> None:
    """Enforce under the caller's open transaction that `handle` is:
    1. Checked after canonicalizing `tenant_id` and verifying session tenancy
       (`assert_session_tenant`).
    2. A canonical handle (exact `str`, no leading/trailing/embedded whitespace
       or invisible/control characters).
    3. Running under `READ COMMITTED` isolation when `lock_row=True` or
       `lock_roles=True`, so an outer `REPEATABLE READ` / `SERIALIZABLE`
       snapshot cannot hide a concurrently committed deactivation or
       shield-role grant behind a stale snapshot.
    4. An existing, active row in `spine.operators` (locked `FOR SHARE` when
       `lock_row=True` so concurrent deactivation serializes; unknown handles
       fail before taking any table lock on `spine.operator_roles`).
    5. NOT a shield seat (`SHIELD_SEATS`, ruling 140), serialized against
       concurrent shield-role grants via `LOCK TABLE spine.operator_roles
       IN SHARE MODE` when `lock_roles=True`.

    Lock order: `spine.operators` (FOR SHARE) before `spine.operator_roles`
    (SHARE) — compatible with `operator_roles` FK (`FOR KEY SHARE` on
    `operators`) and matching `triage/handoff.py`.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    if type(lock_row) is not bool:
        raise ValueError(
            f"lock_row must be an exact bool, got {type(lock_row).__name__}"
        )
    if type(lock_roles) is not bool:
        raise ValueError(
            f"lock_roles must be an exact bool, got {type(lock_roles).__name__}"
        )
    handle = _require_handle(handle)
    if lock_row or lock_roles:
        cur.execute("SHOW transaction_isolation")
        isolation = cur.fetchone()[0]
        if isolation != "read committed":
            raise ValueError(
                "operator and shield-role enforcement requires READ COMMITTED "
                f"isolation (got {isolation!r}) so concurrent deactivations "
                "or role grants cannot hide behind a stale snapshot")
    lock_sql = " FOR SHARE" if lock_row else ""
    cur.execute(
        "SELECT o.active FROM spine.operators o "
        "WHERE o.tenant_id = %(t)s AND o.handle = %(h)s" + lock_sql,
        {"t": tenant_id, "h": handle},
    )
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"operator handle {handle!r} is not a witnessed seat in this "
            "campus's directory (spine.operators)")
    if lock_roles:
        cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
    if is_shield_seat(cur, tenant_id, handle):
        raise ShieldSeatRefused()
    if not row[0]:
        raise ValueError(
            f"operator handle {handle!r} is no longer active in this "
            "campus's directory (spine.operators)")


def _known(role: str) -> str:
    if type(role) is not str or role not in _ROLES:
        raise ValueError(f"role is not one of the four roles {_ROLES}: "
                         "an unknown role is refused, never answered as "
                         "nobody holding it")
    return role


def holds(conn, *, tenant_id: str, handle: str, role: str,
          zone: str | None = None) -> bool:
    """True when the seat `handle` holds `role` on this campus for `zone`
    (None: a question no zone narrows, so only a campus-wide grant answers),
    and the seat is active. Refuses (ValueError) when the session cannot see
    `tenant_id`, because a False read through row-level security that
    matched nothing is the silent zero `tenancy.py` exists to refuse, and
    refuses a role outside the four."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            role = _known(role)
            handle = _require_handle(handle)
            zone = _require_zone(zone)
            cur.execute("SELECT EXISTS (SELECT 1 " + _HOLDS
                        + " AND r.handle = %(h)s)",
                        {"t": tenant_id, "r": role, "z": zone, "h": handle})
            return bool(cur.fetchone()[0])


def holders(conn, *, tenant_id: str, role: str,
            zone: str | None = None) -> list[str]:
    """The active seats holding `role` on this campus for `zone`, sorted by
    handle (the same zone rule and refusals as `holds`)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            role = _known(role)
            zone = _require_zone(zone)
            cur.execute("SELECT DISTINCT r.handle " + _HOLDS
                        + " ORDER BY r.handle",
                        {"t": tenant_id, "r": role, "z": zone})
            return [handle for (handle,) in cur.fetchall()]
