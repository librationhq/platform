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

from uuid import UUID

from packages.spine.reasons import _PG_UUID_RE


def _try_pg_uuid(value) -> str | None:
    """Return canonical lowercase RFC-4122 UUID text iff `value` is an exact
    `uuid.UUID` (carrying a valid 128-bit exact `int`) or an exact `str`
    accepted by PostgreSQL `uuid_in` (`_PG_UUID_RE`); otherwise `None`."""
    if type(value) is UUID:
        try:
            raw_int = object.__getattribute__(value, "int")
        except AttributeError:
            return None
        if type(raw_int) is int and 0 <= raw_int < (1 << 128):
            try:
                return str(UUID(int=raw_int))
            except (ValueError, OverflowError, TypeError):
                return None
        return None
    if type(value) is str and _PG_UUID_RE.fullmatch(value) is not None:
        return str(UUID(value))
    return None


def _canonical(value) -> str:
    """Compare tenants as PostgreSQL-canonical UUIDs, not as strings a caller
    happened to type. A door passed an upper-case UUID and got a SPURIOUS
    refusal while PostgreSQL matched the row fine — a guard that indicts a
    lawful call is a guard that gets loosened.

    Only exact `uuid.UUID` values (with a valid 128-bit integer) and exact
    `str` values accepted by PostgreSQL `uuid_in` (hyphenated, 32-hex, or
    matched `{braced}`) canonicalize to lowercase RFC-4122 text (#3451).
    PostgreSQL-invalid UUID forms that Python's permissive `uuid.UUID(str)`
    accepts (`urn:uuid:`, `uuid:`, unbalanced braces, misplaced hyphens),
    whitespace-bearing strings, subclasses, and forged `object.__new__(UUID)`
    instances raise `ValueError` without reflecting raw input. Plain non-UUID
    exact `str` values without whitespace (such as `"not-a-uuid"`) are
    returned unchanged so non-UUID sentinel comparisons stay intact while
    never matching any valid session UUID."""
    canon = _try_pg_uuid(value)
    if canon is not None:
        return canon
    if type(value) is str:
        if not value or any(ch.isspace() or not ch.isprintable() for ch in value):
            raise ValueError(
                "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
            )
        try:
            UUID(value.lower())
        except (ValueError, TypeError):
            return value
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    raise ValueError(
        "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
    )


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
    canon_session = _try_pg_uuid(session_tenant)
    canon_tenant = _try_pg_uuid(tenant_id)
    if canon_session is not None:
        matched = canon_tenant is not None and canon_session == canon_tenant
    else:
        try:
            matched = (
                type(session_tenant) is str
                and type(tenant_id) is str
                and _canonical(session_tenant) == _canonical(tenant_id)
            )
        except ValueError:
            matched = False
    if not matched:
        raise ValueError(
            "the session's tenant is not the tenant_id this work names: "
            "where row-level security binds it applies the SESSION's, so "
            "the answer would be about a different campus. Where it does "
            "not bind, a read carrying its own tenant predicate succeeds "
            "against whatever tenant it was handed — the campus this work "
            "names, read by a session with no authority over it. The "
            "`console.*` definer views bind either way and would answer "
            "about the SESSION's campus")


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
