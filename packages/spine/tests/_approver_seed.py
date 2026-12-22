"""Shared test helper for seeding active non-shield approver seats in PG tests (#636)."""
from __future__ import annotations

# Valid bcrypt-shaped placeholder satisfying migration 0092's `operators_hash_is_bcrypt` CHECK.
_DUMMY_BCRYPT = "$2b$04$000000000000000000000u0000000000000000000000000000000"


def seed_approver_cur(
    cur,
    tenant_id: str,
    handle: str = "dean-rivera",
    *,
    display_name: str | None = None,
    zone: str | None = None,
    granted_by: str = "test:seed_approver",
) -> None:
    """Seed `(tenant_id, handle)` as an active seat in `spine.operators` with an
    `approver` role grant (`zone=None` for campus-wide) using an existing cursor.
    Idempotent (`ON CONFLICT DO NOTHING`) and never overwrites an existing
    operator row's password hash or active flag."""
    name = display_name or handle
    cur.execute(
        "INSERT INTO spine.operators "
        "(tenant_id, handle, display_name, password_hash, active) "
        "VALUES (%s, %s, %s, %s, TRUE) "
        "ON CONFLICT (tenant_id, handle) DO NOTHING",
        (tenant_id, handle, name, _DUMMY_BCRYPT),
    )
    cur.execute(
        "INSERT INTO spine.operator_roles "
        "(tenant_id, handle, role, zone, granted_by) "
        "VALUES (%s, %s, 'approver', %s, %s) "
        "ON CONFLICT ON CONSTRAINT operator_roles_one_grant_each DO NOTHING",
        (tenant_id, handle, zone, granted_by),
    )


def seed_approver(
    conn,
    tenant_id: str,
    handle: str = "dean-rivera",
    *,
    display_name: str | None = None,
    zone: str | None = None,
    granted_by: str = "test:seed_approver",
) -> None:
    """Connection wrapper around `seed_approver_cur`."""
    with conn.cursor() as cur:
        seed_approver_cur(
            cur,
            tenant_id,
            handle,
            display_name=display_name,
            zone=zone,
            granted_by=granted_by,
        )
