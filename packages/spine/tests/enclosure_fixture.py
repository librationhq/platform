"""Privileged fixture transition for an owned fictional database only.

Withdraw this tenant's fictional shield seats before changing its flag; restore
its exact grants after restoring the enclosure. No production guard is bypassed.
"""


def leave_fictional_enclosure(case, conn, tenant):
    """Return an idempotent restore, registered before any fixture mutation."""
    with conn.transaction():
        original = conn.execute(
            'SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR UPDATE',
            (tenant,)).fetchone()
        case.assertEqual(original, (True,))
        grants = conn.execute(
            'SELECT tenant_id,handle,role,zone,granted_at,granted_by '
            'FROM spine.operator_roles WHERE tenant_id=%s '
            "AND role IN ('shield_officer','shield_backup') ORDER BY role",
            (tenant,)).fetchall()
        restored = False

        def restore():
            nonlocal restored
            if restored:
                return
            with conn.transaction():
                conn.execute('UPDATE spine.tenants SET synthetic=true '
                             'WHERE tenant_id=%s', (tenant,))
                current = conn.execute(
                    'SELECT tenant_id,handle,role,zone,granted_at,granted_by '
                    'FROM spine.operator_roles WHERE tenant_id=%s '
                    "AND role IN ('shield_officer','shield_backup') ORDER BY role",
                    (tenant,)).fetchall()
                # A setup error can roll back the withdrawal transaction.
                # In that case the original rows already exist unchanged.
                case.assertIn(current, ([], grants))
                for row in ([] if current == grants else grants):
                    conn.execute(
                        'INSERT INTO spine.operator_roles '
                        '(tenant_id,handle,role,zone,granted_at,granted_by) '
                        'VALUES (%s,%s,%s,%s,%s,%s)', row)
                case.assertEqual(conn.execute(
                    'SELECT tenant_id,handle,role,zone,granted_at,granted_by '
                    'FROM spine.operator_roles WHERE tenant_id=%s '
                    "AND role IN ('shield_officer','shield_backup') ORDER BY role",
                    (tenant,)).fetchall(), grants)
            restored = True

        case.addCleanup(restore)
        conn.execute('DELETE FROM spine.operator_roles WHERE tenant_id=%s '
                     "AND role IN ('shield_officer','shield_backup')", (tenant,))
        case.assertEqual(conn.execute(
            'SELECT count(*) FROM spine.operator_roles WHERE tenant_id=%s '
            "AND role IN ('shield_officer','shield_backup')", (tenant,)
        ).fetchone(), (0,))
        conn.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s',
                     (tenant,))
    return restore
