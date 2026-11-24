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


# Connection admission reads these two columns alongside the authenticated
# role in one statement. Keep the projection and its strict comparison here.
SESSION_TENANT_COLUMNS = (
    "pg_catalog.current_setting('app.tenant_id', true), "
    "spine.current_tenant()::text"
)
TENANT_POLICY_EXPRESSION = "(tenant_id = spine.current_tenant())"


def matches_session_tenant(observed, expected: str) -> bool:
    """Require the declared and resolved context to equal the intended tenant.

    Compared as UUIDs (`_canonical`, below), never as the text a caller
    happened to type (#482 G3, 2026-11-24): the law's attack of round one
    configured a lawful upper-case campus id and every application socket
    was refused, her report answering 500, while PostgreSQL matched the
    row fine; `_canonical` exists because a door was once refused for
    exactly this."""
    if not (isinstance(expected, str) and expected):
        return False
    if not isinstance(observed, (tuple, list)) or len(observed) != 2:
        return False
    declared, resolved = observed
    return (declared is not None and resolved is not None
            and _canonical(declared) == _canonical(expected)
            and _canonical(resolved) == _canonical(expected))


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
        raise ValueError(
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
        raise ValueError(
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
        raise ValueError(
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
        raise ValueError(
            "the session carries no tenant context (`app.tenant_id` "
            "unset) — refusing to scope tenant-owned data by a context "
            "that names no campus")
    return str(val)
