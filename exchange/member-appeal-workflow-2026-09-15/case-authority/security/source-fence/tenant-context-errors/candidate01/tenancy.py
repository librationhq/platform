"""One guard for the silent-zero a forgotten tenant context produces.

Every tenant-scoped table is `FORCE ROW LEVEL SECURITY` with the policy
`tenant_id = spine.current_tenant()`, and `current_tenant()` is NULL
when `app.tenant_id` is unset. **Measured, two-sided, as a real
NOSUPERUSER role: with the GUC unset a live in-window row returns 0;
with it set, 1.** A superuser bypasses RLS entirely. ~~"so the test
suite cannot see this"~~ — RETIRED 2026-08-24 (this arc): it was true
when written, and it is why the defect reached three modules unnoticed,
but `test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER` now
builds a real NOSUPERUSER NOBYPASSRLS role and sees it, and
`test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE` measures
the bypassing side.

For a read that LOOKS UP one thing, zero rows becomes a typed refusal
and the caller is told. **The danger is a read that computes a SET,
where zero rows means "nothing to do" and the caller believes it:**

  * `criteria/people.py` — an empty audience is NOBODY NOTIFIED.
  * `assign/store.py::stale_assignments` — zero stale assignments means
    nothing escalates, and §5.4's promise is that *delay never becomes
    a quiet veto*.
  * `criteria/expand.py` — already carried this check inline after a
    door found it; the check lives here now so there is ONE of it.

The parameter is the assessment's tenant; the session's is what RLS
will actually apply. ~~"When they disagree the answer is not 'fewer
rows', it is 'an answer about a different campus, or about none'."~~ —
RETIRED 2026-08-24 (this arc's re-door, F-2), and retired rather than
deleted because it is the reason a reader will otherwise re-derive.
**That disjunction is not exhaustive, and no single sentence replaces
it** — what follows states the measured cases severally and claims
nothing about the class.
A third door REFUSED the replacement this file first tried — *"the answer
is about the campus this work names"* — by measuring
`notify/dispatch.py:420-421`, a post-guard read of the FORCE-RLS'd
`spine.impact_snapshots` carrying NO tenant predicate: handed another
campus's `snapshot_id` with the GUC set, it returns that campus's row.
Door 1 refused this file's first attempt for a universal claim in one
direction; that replacement was a universal claim in the other. **Both
were derived from three true instances** (`criteria/people.py:392`,
`assign/store.py:260`, `proof/export.py:106` — each verified) **and
neither was true of the class.**

What IS measured, and all that is claimed here: where RLS does not bind,
a read carrying its OWN tenant predicate comes back scoped to whatever
tenant it was handed (2 rows unscoped, 1 scoped, two tenants seeded);
a read carrying NONE comes back unscoped. Which one a given caller is
depends on that caller, and **no mechanism yet bounds THAT set — which
callers carry their own predicate** (three sweeps by three doors had
three different blind spots; the neighbouring set, which callers reach
this guard at all, IS bounded, by
`test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD`). Both cases are
stated at each `raise` below. ~~"The census is
docketed as its own arc."~~ — RETIRED 2026-08-24 (door 4): no such
docket existed when that was written, and a docstring asserting a repo
artifact a reader will hunt for and not find is the same defect one
level up. **The census now IS docketed, in this arc's ledger entry
(D-122), with its nine known members and the reason each is or is not
cured.** A fourth hand-list would be a fourth guess; what the docket
records is that the class needs a mechanism that bounds it.
"""
from __future__ import annotations


class TenantContextError(ValueError):
    """Tenant identity or transaction ownership failed, not a domain refusal."""


def _canonical(value) -> str:
    """Compare tenants as UUIDs, not as strings a caller happened to
    type. A door passed an upper-case UUID and got a SPURIOUS refusal
    while PostgreSQL matched the row fine — a guard that indicts a
    lawful call is a guard that gets loosened."""
    from uuid import UUID
    try:
        return str(UUID(str(value)))
    except (ValueError, AttributeError, TypeError):
        return str(value)


def assert_session_tenant(cur, tenant_id: str) -> None:
    """Refuse loudly when the session cannot see the tenant it is asked
    about. Called by every read that computes a SET from a tenant-scoped
    table, because that is the shape where zero rows is mistaken for
    good news."""
    # `spine.current_tenant()` CASTS the GUC to uuid, so a malformed
    # setting raised `InvalidTextRepresentation` from inside the guard —
    # a psycopg error whose message never named `app.tenant_id`, which
    # is the one thing an operator needs to know. A door measured it.
    try:
        cur.execute("SELECT spine.current_tenant()")
        session_tenant = cur.fetchone()[0]
    except Exception as exc:  # the cast, or anything else asking
        raise TenantContextError(
            "this session's `app.tenant_id` is not a readable tenant id "
            f"({exc.__class__.__name__}): where row-level security binds, "
            "every tenant-scoped read fails or returns EMPTY and a "
            "set-computing caller reads empty as 'nothing to do'. Where it "
            "does not bind there is no zero: a read carrying its own "
            "tenant predicate succeeds against whatever tenant it was "
            "handed, full and valid-looking. The `console.*` definer "
            "views read this same GUC in their own body, so under this "
            "same unreadable value they fail outright, from any "
            "role") from exc
    if session_tenant is None:
        raise TenantContextError(
            "this session has no tenant context (`app.tenant_id` unset). "
            "WHERE ROW-LEVEL SECURITY BINDS, row-level security matches "
            "nothing and every tenant-scoped read returns EMPTY — which a "
            "set-computing caller reads as 'nobody is affected' or "
            "'nothing is stale'. WHERE IT DOES NOT BIND there is no zero "
            "at all: a read carrying its own tenant predicate succeeds "
            "against whatever tenant it was handed, full and "
            "valid-looking, so this guard is the only belt. The "
            "`console.*` definer views bind either way — their own body "
            "filters on this same GUC")
    if _canonical(session_tenant) != _canonical(tenant_id):
        raise TenantContextError(
            f"the session's tenant is {session_tenant!r} and this work is "
            f"for {tenant_id!r}: where row-level security binds it applies "
            "the SESSION's, so the answer would be about a different "
            "campus. Where it does not bind, a read carrying its own "
            "tenant predicate succeeds against whatever tenant it was "
            "handed — the campus this work names, read by a session with "
            "no authority over it. The `console.*` definer views bind "
            "either way and would answer about the SESSION's campus")


def session_tenant(cur) -> str:
    """The session's own declared tenant, or a LOUD refusal — the
    param-less half of the one guard, added 2026-08-27 (Movement 3).

    For a caller whose SEAM carries no tenant to compare —
    `understand/prompts.py`'s ratified P-1 seam is the one that forced
    it: its call shape (`prompts_for(step, card_so_far)`) is founder law,
    so the member-words read must scope by the session's own context. The
    first cut hand-read the GUC inside prompts.py and the
    private-copy tooth caught it, correctly: the comparison AND the read
    both live here, in the one home, or the law is a copy again.

    Returns the tenant to use in an ordinary `tenant_id = %s` predicate.
    Raises when the session carries none — with the GUC NULL a
    tenant-predicate read returns EMPTY where RLS binds and EVERYTHING
    where it does not, and both are the wrong silence."""
    cur.execute("SELECT spine.current_tenant()")
    val = cur.fetchone()[0]
    if val is None:
        raise TenantContextError(
            "the session carries no tenant context (`app.tenant_id` "
            "unset) — refusing to scope tenant-owned data by a context "
            "that names no campus")
    return str(val)


# The older guards above remain available to unmigrated callers. The owner
# below is the explicit transaction boundary for callers migrating to §7.2.
from contextlib import contextmanager
from dataclasses import dataclass
from threading import Lock, get_ident
from uuid import UUID, uuid4
from weakref import WeakKeyDictionary

from psycopg.pq import TransactionStatus


@dataclass(frozen=True)
class _TenantOwner:
    tenant_id: str
    nonce: str
    thread_id: int


_tenant_owners = WeakKeyDictionary()
_tenant_owner_lock = Lock()


def _tenant_id(value) -> str:
    if not isinstance(value, (str, UUID)):
        raise TenantContextError("Tenant transaction requires a valid tenant UUID.")
    try:
        return str(UUID(str(value)))
    except (ValueError, AttributeError, TypeError) as exc:
        raise TenantContextError("Tenant transaction requires a valid tenant UUID.") from exc


def assert_tenant_transaction(cur, tenant_id: str) -> None:
    """Require this thread's active, same-tenant, explicitly owned unit.

    A matching tenant GUC alone is insufficient. The connection registry and
    the transaction-local nonce must both match: COMMIT/BEGIN loses the LOCAL
    marker, while another connection or a bare ambient transaction has no
    registered owner. Ordinary domain savepoints preserve the same ownership.
    This guards cooperating caller boundaries; arbitrary trusted SQL can still
    manipulate GUCs and is not sandboxed by this helper.
    """
    tenant = _tenant_id(tenant_id)
    conn = cur.connection
    with _tenant_owner_lock:
        owner = _tenant_owners.get(conn)
    if (owner is None or owner.tenant_id != tenant
            or owner.thread_id != get_ident() or conn.closed
            or conn.info.transaction_status != TransactionStatus.INTRANS):
        raise TenantContextError("This caller does not own an active transaction for the requested tenant.")
    cur.execute(
        "SELECT current_setting('app.tenant_id',true), "
        "current_setting('app.tenant_transaction',true), "
        "current_setting('transaction_isolation')"
    )
    observed_tenant, nonce, isolation = cur.fetchone()
    if (observed_tenant != tenant or nonce != owner.nonce
            or isolation != "read committed"):
        raise TenantContextError("The active tenant transaction context no longer matches its owner.")


@contextmanager
def tenant_transaction(conn, *, tenant_id: str):
    """Own one independently durable READ COMMITTED tenant transaction.

    Entry requires an exclusively used synchronous connection in idle
    autocommit mode and no inherited tenant/ownership setting. Autocommit is
    the connection mode, not permission to execute tenant queries outside
    this explicit transaction. Existing ambient transactions and nested owner
    calls are refused without rolling back their caller's work; use ordinary
    conn.transaction() savepoints *inside* this unit for same-tenant work.

    A random LOCAL marker ties the Python owner to the active transaction
    without allocating a write transaction id for read-only requests. The
    tenant remains LOCAL through deferred checks at COMMIT. Both GUC baselines
    are cleared before a successful commit, including a same-value SESSION
    assignment made inside the unit. Rollback restores the clean entry state.
    The context manager does not own connection checkout, close, or pool reset.
    """
    tenant = _tenant_id(tenant_id)
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status != TransactionStatus.IDLE):
        raise TenantContextError("Tenant transaction requires an idle autocommit connection.")
    owner = _TenantOwner(tenant, str(uuid4()), get_ident())
    with _tenant_owner_lock:
        if conn in _tenant_owners:
            raise TenantContextError("This connection already has a tenant transaction owner.")
        _tenant_owners[conn] = owner
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT current_setting('transaction_isolation'), "
                    "current_setting('app.tenant_id',true), "
                    "current_setting('app.tenant_transaction',true)"
                )
                isolation, inherited_tenant, inherited_marker = cur.fetchone()
                if isolation != "read committed":
                    raise TenantContextError("Tenant transaction requires READ COMMITTED isolation.")
                if inherited_tenant not in (None, '') or inherited_marker not in (None, ''):
                    raise TenantContextError("Tenant transaction refuses inherited tenant context.")
                cur.execute(
                    "SELECT set_config('app.tenant_id',%s,true), "
                    "set_config('app.tenant_transaction',%s,true)",
                    (tenant, owner.nonce),
                )
            yield conn
            with conn.cursor() as cur:
                assert_tenant_transaction(cur, tenant)
                # RESET clears the underlying SESSION value even if trusted
                # body code assigned it. Reapply LOCAL before COMMIT so that
                # deferred RLS/constraint checks still see this same tenant.
                cur.execute("RESET app.tenant_id")
                cur.execute("RESET app.tenant_transaction")
                cur.execute(
                    "SELECT set_config('app.tenant_id',%s,true), "
                    "set_config('app.tenant_transaction',%s,true)",
                    (tenant, owner.nonce),
                )
    finally:
        with _tenant_owner_lock:
            if _tenant_owners.get(conn) is owner:
                del _tenant_owners[conn]
