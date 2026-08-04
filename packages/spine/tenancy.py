"""One guard for the silent-zero a forgotten tenant context produces.

Every tenant-scoped table is `FORCE ROW LEVEL SECURITY` with the policy
`tenant_id = spine.current_tenant()`, and `current_tenant()` is NULL
when `app.tenant_id` is unset. **Measured, two-sided, as a real
NOSUPERUSER role: with the GUC unset a live in-window row returns 0;
with it set, 1.** A superuser bypasses RLS entirely, so the test suite
cannot see this — which is why it reached three modules unnoticed.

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
will actually apply. When they disagree the answer is not "fewer rows",
it is "an answer about a different campus, or about none".
"""
from __future__ import annotations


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
            f"({exc.__class__.__name__}): every tenant-scoped read would "
            "fail or return EMPTY, and a set-computing caller reads "
            "empty as 'nothing to do'") from exc
    if session_tenant is None:
        raise ValueError(
            "this session has no tenant context (`app.tenant_id` unset), "
            "so row-level security matches nothing and every "
            "tenant-scoped read returns EMPTY — which a set-computing "
            "caller reads as 'nobody is affected' or 'nothing is stale'")
    if _canonical(session_tenant) != _canonical(tenant_id):
        raise ValueError(
            f"the session's tenant is {session_tenant!r} and this work is "
            f"for {tenant_id!r}: row-level security applies the SESSION's, "
            "so the answer would be about a different campus")
