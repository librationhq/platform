"""Read-only independent census for FOLD-ROLE-1 local database fixtures.

The event trigger cannot attest itself after an administrator disables it.
Keep this check outside the protected database function, especially after a
privileged test temporarily suspends event triggers to preserve sabotage data.
"""


def assert_guard_census(conn, *, installer="postgres",
                        allow_fictional_owner_login=False):
    """Attest a local/restored catalog against reviewed source.

    `installer="postgres"` is the fictional Docker fixture expectation.
    A real restore must pass its independently verified installer role; this
    helper does not discover a trustworthy installer from the catalog it is
    trying to attest.
    """
    event = conn.execute(
        "SELECT e.evtevent, e.evtenabled, e.evttags, "
        "pg_get_userbyid(e.evtowner), pn.nspname, p.proname, "
        "pg_get_userbyid(p.proowner), p.prosecdef, p.proconfig, "
        "pg_get_userbyid(ns.nspowner) "
        "FROM pg_event_trigger e JOIN pg_proc p ON p.oid = e.evtfoid "
        "JOIN pg_namespace pn ON pn.oid = p.pronamespace "
        "JOIN pg_namespace ns ON ns.nspname = 'spine_guard' "
        "WHERE e.evtname = 'zz_fold_role_owner_guard'").fetchone()
    expected = ("ddl_command_end", "A", None, installer, "spine_guard",
                "fold_role_owner_guard", installer, False,
                ["search_path=pg_catalog, pg_temp"], installer)
    if event != expected:
        raise AssertionError(f"independent event-trigger census drift: {event!r}")

    # Body pins are extracted from REVIEWED migration source, never
    # inferred from this catalog at restore time. The trusted functions
    # must be checked before invoking the assertion: a no-op replacement
    # could otherwise attest itself. The handoff lock's limited definer
    # and its invoker caller are part of the same restore boundary.
    functions = {
        (schema, name): (body, definer, config, language, volatility,
                         parallel, return_type, args, owner)
        for (schema, name, body, definer, config, language, volatility,
             parallel, return_type, args, owner) in conn.execute(
                 "SELECT n.nspname, p.proname, md5(p.prosrc), p.prosecdef, "
                 "p.proconfig, l.lanname, p.provolatile, p.proparallel, "
                 "p.prorettype::regtype::text, p.pronargs, "
                 "pg_get_userbyid(p.proowner) "
                 "FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace "
                 "JOIN pg_language l ON l.oid = p.prolang "
                 "WHERE (n.nspname = 'spine_guard' AND p.proname IN "
                 "('assert_protected_catalog','fold_role_owner_guard',"
                 "'lock_handoff_tenants')) "
                 "OR (n.nspname = 'spine' AND p.proname IN "
                 "('current_tenant','eh_lock_authority',"
                 "'eh_artifact_shape'))"
             ).fetchall()
    }
    wanted = {
        ("spine_guard", "assert_protected_catalog"):
            ("3a42e00ad0107d1e4134e6833772b245", False,
             ["search_path=pg_catalog, pg_temp"], "plpgsql", "v", "u",
             "void", 0, installer),
        ("spine_guard", "fold_role_owner_guard"):
            ("0045b87263bc0c6c058ce53deba59aef", False,
             ["search_path=pg_catalog, pg_temp"], "plpgsql", "v", "u",
             "event_trigger", 0, installer),
        ("spine_guard", "lock_handoff_tenants"):
            ("66f09574a9edd3fa9cb28836f449be5f", True,
             ["search_path=pg_catalog, pg_temp"], "plpgsql", "v", "u",
             "void", 1, "spine_handoff_lock"),
        ("spine", "current_tenant"):
            ("83c780c6b4204fa6980e0c44726917f9", False,
             ["search_path=pg_catalog"], "sql", "s", "s",
             "uuid", 0, installer),
        ("spine", "eh_lock_authority"):
            ("f2bf5a56c990fab1d8c32a4a3d94e659", False,
             None, "plpgsql", "v", "u", "void", 2, installer),
        ("spine", "eh_artifact_shape"):
            ("134808868b50c1e210ae8e33b6b52196", False,
             None, "plpgsql", "v", "u", "boolean", 4, installer),
    }
    if functions != wanted:
        raise AssertionError(
            f"independent trusted-function body/config/owner drift: {functions!r}")
    lock_metadata = conn.execute(
        "SELECT p.proisstrict, p.pronargdefaults, "
        "p.oid='spine_guard.lock_handoff_tenants(uuid)'::regprocedure, "
        "(SELECT count(*) FROM pg_proc x JOIN pg_namespace n "
        "ON n.oid=x.pronamespace WHERE n.nspname='spine_guard' "
        "AND x.proname='lock_handoff_tenants') "
        "FROM pg_proc p WHERE p.oid="
        "'spine_guard.lock_handoff_tenants(uuid)'::regprocedure"
    ).fetchone()
    if lock_metadata != (False, 0, True, 1):
        raise AssertionError(f"handoff lock argument/STRICT drift: "
                             f"{lock_metadata!r}")
    proof_metadata = conn.execute(
        "SELECT p.proisstrict, p.pronargdefaults, "
        "p.oid='spine.eh_artifact_shape(uuid,uuid,text,jsonb)'::regprocedure, "
        "(SELECT count(*) FROM pg_proc x JOIN pg_namespace n "
        "ON n.oid=x.pronamespace WHERE n.nspname='spine' "
        "AND x.proname='eh_artifact_shape') "
        "FROM pg_proc p WHERE p.oid="
        "'spine.eh_artifact_shape(uuid,uuid,text,jsonb)'::regprocedure"
    ).fetchone()
    if proof_metadata != (False, 0, True, 1):
        raise AssertionError(f"artifact shape argument/STRICT drift: "
                             f"{proof_metadata!r}")
    builtin = conn.execute(
        "SELECT l.lanname FROM pg_proc p JOIN pg_language l "
        "ON l.oid = p.prolang WHERE p.oid = "
        "'pg_catalog.current_setting(text,boolean)'::regprocedure"
    ).fetchone()
    if builtin != ("internal",):
        raise AssertionError(f"tenant helper builtin resolution drift: {builtin!r}")

    reader = conn.execute(
        "SELECT rolcanlogin, rolinherit, rolsuper, rolbypassrls, "
        "rolcreatedb, rolcreaterole, rolreplication FROM pg_roles "
        "WHERE rolname='spine_console_reader'"
    ).fetchone()
    if reader != (False, True, False, False, False, False, False):
        raise AssertionError(f"console reader role posture drift: {reader!r}")
    app_edges = conn.execute(
        "SELECT target.rolname, m.admin_option, m.inherit_option, "
        "m.set_option FROM pg_auth_members m "
        "JOIN pg_roles target ON target.oid=m.roleid "
        "WHERE m.member='spine_app'::regrole"
    ).fetchall()
    if app_edges != [("spine_console_reader", False, False, True)]:
        raise AssertionError(f"app console reader membership drift: "
                             f"{app_edges!r}")
    reader_escape = conn.execute(
        "SELECT EXISTS (SELECT 1 FROM pg_auth_members "
        "WHERE member='spine_console_reader'::regrole), "
        "EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n "
        "ON n.oid=c.relnamespace WHERE n.nspname IN "
        "('spine','console','graph','intake_meta','spine_guard') "
        "AND c.relowner='spine_console_reader'::regrole), "
        "EXISTS (SELECT 1 FROM pg_namespace n WHERE n.nspname IN "
        "('spine','console','graph','intake_meta','spine_guard') "
        "AND n.nspowner='spine_console_reader'::regrole), "
        "EXISTS (SELECT 1 FROM pg_proc p JOIN pg_namespace n "
        "ON n.oid=p.pronamespace WHERE n.nspname IN "
        "('spine','console','graph','intake_meta','spine_guard') "
        "AND p.proowner='spine_console_reader'::regrole), "
        "EXISTS (SELECT 1 FROM pg_namespace n WHERE n.nspname IN "
        "('spine','console','graph','intake_meta','spine_guard') "
        "AND has_schema_privilege('spine_console_reader',n.oid,'CREATE')), "
        "has_parameter_privilege('spine_console_reader', "
        "'session_replication_role', 'SET'), "
        "has_parameter_privilege('spine_console_reader', "
        "'event_triggers', 'SET')"
    ).fetchone()
    if reader_escape != (False,) * 7:
        raise AssertionError(f"console reader authority drift: "
                             f"{reader_escape!r}")
    reader_relations = conn.execute(
        "SELECT n.nspname || '.' || c.relname, "
        "has_any_column_privilege('spine_console_reader',c.oid,'SELECT'), "
        "has_table_privilege('spine_console_reader',c.oid,'SELECT'), "
        "has_any_column_privilege('spine_console_reader',c.oid,"
        "'INSERT,UPDATE,REFERENCES') OR "
        "has_table_privilege('spine_console_reader',c.oid,"
        "'DELETE,TRUNCATE,TRIGGER,MAINTAIN') "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname IN ('spine','console','graph','intake_meta') "
        "AND c.relkind IN ('r','p','v','m','f') ORDER BY 1"
    ).fetchall()
    readable = [(name, whole) for name, any_column, whole, _
                in reader_relations if any_column]
    expected_views = [(name, True) for name in (
        "console.card_evidence", "console.intake_backlog", "console.queue")]
    if readable != expected_views or any(row[3] for row in reader_relations):
        raise AssertionError(f"console reader relation rights drift: "
                             f"{[row for row in reader_relations if row[1] or row[3]]!r}")
    reader_sequences = conn.execute(
        "SELECT n.nspname || '.' || c.relname FROM pg_class c "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname IN ('spine','console','graph','intake_meta') "
        "AND CASE WHEN c.relkind='S' THEN has_sequence_privilege("
        "'spine_console_reader',c.oid,'USAGE,SELECT,UPDATE') "
        "ELSE false END "
        "ORDER BY 1"
    ).fetchall()
    if reader_sequences:
        raise AssertionError(f"console reader sequence rights drift: "
                             f"{reader_sequences!r}")

    protected_owner = conn.execute(
        "SELECT oid, rolcanlogin, rolsuper, rolbypassrls, rolcreatedb, "
        "rolcreaterole, rolreplication FROM pg_roles "
        "WHERE rolname='spine_protected_owner'"
    ).fetchone()
    if protected_owner is None or any(protected_owner[2:]) or (
            protected_owner[1] and not allow_fictional_owner_login):
        raise AssertionError(f"protected owner role flags drift: "
                             f"{protected_owner!r}")
    protected_membership = conn.execute(
        "SELECT roleid, member, grantor, admin_option, inherit_option, "
        "set_option FROM pg_auth_members WHERE roleid=%s OR member=%s "
        "ORDER BY grantor", (protected_owner[0], protected_owner[0])
    ).fetchall()
    expected_installer = conn.execute(
        "SELECT oid, rolsuper FROM pg_roles WHERE rolname=%s", (installer,)
    ).fetchone()
    if expected_installer is None:
        raise AssertionError(f"expected installer role absent: {installer!r}")
    if any(row[0] != protected_owner[0]
           or row[1] != expected_installer[0]
           or row[4] or row[5] for row in protected_membership) or (
               not expected_installer[1] and
               not any(row[3] for row in protected_membership)):
        raise AssertionError(f"protected owner membership drift: "
                             f"{protected_membership!r}")
    for role in ("spine_app", "spine_fold"):
        if conn.execute(
            "SELECT pg_has_role(%s,'spine_protected_owner','MEMBER')",
            (role,)).fetchone()[0]:
            raise AssertionError(f"{role} has protected owner membership")

    lock_role = conn.execute(
        "SELECT oid, rolcanlogin, rolsuper, rolbypassrls, rolcreatedb, "
        "rolcreaterole, rolreplication, rolinherit FROM pg_roles "
        "WHERE rolname='spine_handoff_lock'"
    ).fetchone()
    if lock_role is None or lock_role[1:] != (False,) * 7:
        raise AssertionError(f"handoff lock owner role drift: {lock_role!r}")
    role_oid = lock_role[0]
    installer_role = expected_installer
    membership = conn.execute(
        "SELECT roleid, member, grantor, admin_option, inherit_option, "
        "set_option FROM pg_auth_members WHERE roleid=%s OR member=%s "
        "ORDER BY grantor", (role_oid, role_oid)).fetchall()
    owned = conn.execute(
        "SELECT (SELECT count(*) FROM pg_class WHERE relowner=%s), "
        "(SELECT count(*) FROM pg_namespace WHERE nspowner=%s), "
        "(SELECT count(*) FROM pg_proc WHERE proowner=%s AND oid <> "
        "'spine_guard.lock_handoff_tenants(uuid)'::regprocedure)",
        (role_oid, role_oid, role_oid)).fetchone()
    if any(row[0] != role_oid or row[1] != installer_role[0]
           or row[4] or row[5] for row in membership) or (
               not installer_role[1] and
               not any(row[3] for row in membership)
           ) or owned != (0, 0, 0):
        raise AssertionError(f"handoff lock role membership/ownership drift: "
                             f"{membership!r}, {owned!r}")
    for role in ("spine_app", "spine_fold", "spine_protected_owner"):
        if conn.execute(
            "SELECT pg_has_role(%s,'spine_handoff_lock','MEMBER')",
            (role,)).fetchone()[0]:
            raise AssertionError(f"{role} has a handoff lock owner membership")

    direct_rel = conn.execute(
        "SELECT n.nspname, c.relname, a.privilege_type "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "CROSS JOIN LATERAL aclexplode(c.relacl) a "
        "WHERE a.grantee=%s ORDER BY 1,2,3", (role_oid,)).fetchall()
    direct_schema = conn.execute(
        "SELECT n.nspname, a.privilege_type FROM pg_namespace n "
        "CROSS JOIN LATERAL aclexplode(n.nspacl) a "
        "WHERE a.grantee=%s ORDER BY 1,2", (role_oid,)).fetchall()
    direct_func = conn.execute(
        "SELECT n.nspname, p.proname, a.privilege_type "
        "FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
        "CROSS JOIN LATERAL aclexplode(p.proacl) a "
        "WHERE a.grantee=%s ORDER BY 1,2,3", (role_oid,)).fetchall()
    if direct_rel != [("spine", "tenants", "MAINTAIN")]:
        raise AssertionError(f"handoff lock relation ACL drift: {direct_rel!r}")
    direct_columns = conn.execute(
        "SELECT n.nspname, c.relname, att.attname, x.privilege_type "
        "FROM pg_attribute att JOIN pg_class c ON c.oid=att.attrelid "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "CROSS JOIN LATERAL aclexplode(att.attacl) x "
        "WHERE x.grantee=%s ORDER BY 1,2,3,4", (role_oid,)).fetchall()
    if direct_columns:
        raise AssertionError(f"handoff lock column ACL drift: "
                             f"{direct_columns!r}")
    if direct_schema != [("spine", "USAGE"), ("spine_guard", "USAGE")]:
        raise AssertionError(f"handoff lock schema ACL drift: {direct_schema!r}")
    if ("spine", "current_tenant", "EXECUTE") not in direct_func or any(
        row not in (("spine", "current_tenant", "EXECUTE"),
                    ("spine_guard", "lock_handoff_tenants", "EXECUTE"))
        for row in direct_func
    ):
        raise AssertionError(f"handoff lock function ACL drift: {direct_func!r}")
    lock_posture = conn.execute(
        "SELECT has_table_privilege('spine_handoff_lock','spine.tenants','MAINTAIN'), "
        "has_table_privilege('spine_app','spine.tenants','MAINTAIN'), "
        "has_table_privilege('spine_fold','spine.tenants','MAINTAIN'), "
        "has_function_privilege('spine_app',"
        "'spine_guard.lock_handoff_tenants(uuid)','EXECUTE'), "
        "has_function_privilege('spine_fold',"
        "'spine_guard.lock_handoff_tenants(uuid)','EXECUTE'), "
        "has_function_privilege('spine_protected_owner',"
        "'spine_guard.lock_handoff_tenants(uuid)','EXECUTE'), "
        "has_schema_privilege('spine_handoff_lock','spine','CREATE'), "
        "has_schema_privilege('spine_handoff_lock','spine_guard','CREATE')"
    ).fetchone()
    if lock_posture != (True, False, False, True, False, False,
                        False, False):
        raise AssertionError(f"handoff lock effective grant drift: {lock_posture!r}")
    protected = ("tenants", "operator_roles", "event_staging",
                 "staging_quarantine", "events", "chain_state",
                 "card_merkle", "checkpoints")
    relation_acl = conn.execute(
        "SELECT c.relname, coalesce(r.rolname,'PUBLIC'), "
        "a.privilege_type, a.is_grantable "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "CROSS JOIN LATERAL aclexplode(c.relacl) a "
        "LEFT JOIN pg_roles r ON r.oid=a.grantee "
        "WHERE n.nspname='spine' AND c.relname=ANY(%s) "
        "AND a.grantee<>c.relowner",
        (list(protected),)).fetchall()
    expected_relation_acl = {
        *((name, "spine_app", "SELECT", False) for name in protected),
        *((name, "spine_fold", "SELECT", False) for name in
          ("event_staging", "events", "chain_state", "card_merkle",
           "checkpoints")),
        *((name, "spine_fold", "INSERT", False) for name in
          ("events", "chain_state", "card_merkle", "checkpoints")),
        ("operator_roles", "spine_app", "INSERT", False),
        ("operator_roles", "spine_app", "UPDATE", False),
        ("tenants", "spine_handoff_lock", "MAINTAIN", False),
    }
    if len(relation_acl) != len(expected_relation_acl) or set(relation_acl) != expected_relation_acl:
        raise AssertionError(f"protected relation ACL drift: {relation_acl!r}")
    column_acl = conn.execute(
        "SELECT c.relname, att.attname, coalesce(r.rolname,'PUBLIC'), "
        "a.privilege_type, a.is_grantable "
        "FROM pg_attribute att JOIN pg_class c ON c.oid=att.attrelid "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "CROSS JOIN LATERAL aclexplode(att.attacl) a "
        "LEFT JOIN pg_roles r ON r.oid=a.grantee "
        "WHERE n.nspname='spine' AND c.relname=ANY(%s) "
        "AND att.attnum>0 AND NOT att.attisdropped "
        "AND a.grantee<>c.relowner",
        (list(protected),)).fetchall()
    expected_column_acl = {
        ("tenants", "last_beat_at", "spine_app", "UPDATE", False),
        *(("event_staging", col, "spine_app", "INSERT", False)
          for col in ("tenant_id", "card_id", "literal", "payload")),
        *(("event_staging", col, "spine_console_owner", "SELECT", False)
          for col in ("tenant_id", "card_id", "literal", "payload")),
        ("event_staging", "folded", "spine_fold", "UPDATE", False),
        *(("staging_quarantine", col, role, "INSERT", False)
          for role in ("spine_app", "spine_fold")
          for col in ("tenant_id", "staging_row", "reason")),
        *(("staging_quarantine", col, "spine_app", "UPDATE", False)
          for col in ("paged_at", "reconciled_at", "reconciled_by",
                      "reconciled_reason")),
        *(("chain_state", col, "spine_fold", "UPDATE", False)
          for col in ("head_seq", "head_hash")),
    }
    if len(column_acl) != len(expected_column_acl) or set(column_acl) != expected_column_acl:
        raise AssertionError(f"protected column ACL drift: {column_acl!r}")
    column_posture = conn.execute(
        "SELECT a.attname, "
        "has_column_privilege('spine_handoff_lock','spine.tenants',a.attname,'SELECT'), "
        "has_column_privilege('spine_handoff_lock','spine.tenants',a.attname,'INSERT'), "
        "has_column_privilege('spine_handoff_lock','spine.tenants',a.attname,'UPDATE'), "
        "has_column_privilege('spine_handoff_lock','spine.tenants',a.attname,'REFERENCES') "
        "FROM pg_attribute a WHERE a.attrelid='spine.tenants'::regclass "
        "AND a.attnum>0 AND NOT a.attisdropped ORDER BY a.attnum"
    ).fetchall()
    if any(any(row[1:]) for row in column_posture):
        raise AssertionError(f"handoff lock effective column privilege drift: "
                             f"{column_posture!r}")
    proof_reads = conn.execute(
        "SELECT "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_artifacts','SELECT'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_revocations','SELECT'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_artifacts','INSERT'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_revocations','INSERT'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_artifacts','UPDATE'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_revocations','UPDATE'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_artifacts','DELETE'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_revocations','DELETE'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_artifacts','TRUNCATE'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_revocations','TRUNCATE'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_artifacts','TRIGGER'), "
        "has_table_privilege('spine_fold',"
        "'spine.emergency_handoff_revocations','TRIGGER')"
    ).fetchone()
    if proof_reads != (False,) * 12:
        raise AssertionError(f"fold artifact proof grant drift: "
                             f"{proof_reads!r}")
    proof_columns = conn.execute(
        "SELECT c.relname, a.attname, "
        "has_column_privilege('spine_fold',c.oid,a.attname,'SELECT'), "
        "has_column_privilege('spine_fold',c.oid,a.attname,'INSERT'), "
        "has_column_privilege('spine_fold',c.oid,a.attname,'UPDATE'), "
        "has_column_privilege('spine_fold',c.oid,a.attname,'REFERENCES') "
        "FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname='spine' AND c.relname IN "
        "('emergency_handoff_artifacts',"
        "'emergency_handoff_revocations') "
        "AND a.attnum>0 AND NOT a.attisdropped "
        "ORDER BY c.relname,a.attnum"
    ).fetchall()
    proof_readable = {
        "emergency_handoff_artifacts": {
            "tenant_id", "artifact_id", "artifact_sha256",
            "ratification_proof"},
        "emergency_handoff_revocations": {
            "tenant_id", "artifact_id", "request_id",
            "replacement_artifact_id", "revoked_at", "reason"},
    }
    if not proof_columns or any(
        row[2:] != (row[1] in proof_readable[row[0]],
                    False, False, False)
        for row in proof_columns
    ) or any(not names.issubset({r[1] for r in proof_columns
                                  if r[0] == relation})
             for relation, names in proof_readable.items()):
        raise AssertionError(f"fold artifact proof column grant drift: "
                             f"{proof_columns!r}")
    delegated_proof_reads = conn.execute(
        "SELECT c.relname, att.attname, a.privilege_type "
        "FROM pg_attribute att JOIN pg_class c ON c.oid=att.attrelid "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "CROSS JOIN LATERAL aclexplode(att.attacl) a "
        "WHERE n.nspname='spine' AND c.relname IN "
        "('emergency_handoff_artifacts',"
        "'emergency_handoff_revocations') "
        "AND a.grantee='spine_fold'::regrole AND a.is_grantable"
    ).fetchall()
    if delegated_proof_reads:
        raise AssertionError(f"fold artifact proof grant option drift: "
                             f"{delegated_proof_reads!r}")
    proof_rls = conn.execute(
        "SELECT c.relname, c.relkind, c.relrowsecurity, "
        "c.relforcerowsecurity, pg_get_userbyid(c.relowner), "
        "p.polname, p.polcmd, p.polpermissive, p.polroles, "
        "pg_get_expr(p.polqual,p.polrelid), "
        "pg_get_expr(p.polwithcheck,p.polrelid) "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "LEFT JOIN pg_policy p ON p.polrelid=c.oid "
        "WHERE n.nspname='spine' AND c.relname IN "
        "('emergency_handoff_artifacts',"
        "'emergency_handoff_revocations') "
        "ORDER BY c.relname,p.polname"
    ).fetchall()
    proof_policy = ("tenant_isolation", "*", True, [0],
                    "(tenant_id = spine.current_tenant())",
                    "(tenant_id = spine.current_tenant())")
    expected_proof_rls = [
        (name, "r", True, True, installer, *proof_policy)
        for name in ("emergency_handoff_artifacts",
                     "emergency_handoff_revocations")
    ]
    if proof_rls != expected_proof_rls:
        raise AssertionError(f"fold proof relation RLS/policy/owner drift: "
                             f"{proof_rls!r}")
    proof_check = conn.execute(
        "SELECT c.conname, c.contype, c.convalidated, c.connoinherit, "
        "pg_get_expr(c.conbin,c.conrelid) FROM pg_constraint c "
        "WHERE c.conrelid='spine.events'::regclass "
        "AND c.conname='eh_artifact_event_shape'"
    ).fetchall()
    if proof_check != [(
        "eh_artifact_event_shape", "c", True, False,
        "spine.eh_artifact_shape(tenant_id, card_id, literal, payload)")]:
        raise AssertionError(f"fold artifact event CHECK binding drift: "
                             f"{proof_check!r}")
    public_execute = conn.execute(
        "SELECT count(*) FROM pg_proc p "
        "CROSS JOIN LATERAL aclexplode(p.proacl) a "
        "WHERE p.oid='spine_guard.lock_handoff_tenants(uuid)'::regprocedure "
        "AND a.grantee=0 AND a.privilege_type='EXECUTE'"
    ).fetchone()[0]
    if public_execute:
        raise AssertionError("handoff lock function PUBLIC execute drift")
    app_execute_acl = conn.execute(
        "SELECT a.is_grantable FROM pg_proc p "
        "CROSS JOIN LATERAL aclexplode(p.proacl) a "
        "WHERE p.oid='spine_guard.lock_handoff_tenants(uuid)'::regprocedure "
        "AND a.grantee='spine_app'::regrole "
        "AND a.privilege_type='EXECUTE'"
    ).fetchall()
    if app_execute_acl != [(False,)]:
        raise AssertionError(f"handoff lock app grant option drift: "
                             f"{app_execute_acl!r}")

    posture = conn.execute(
        "SELECT current_setting('event_triggers'), "
        "current_setting('session_replication_role'), "
        "has_schema_privilege('spine_protected_owner','spine_guard','CREATE'), "
        "has_schema_privilege('spine_app','spine_guard','CREATE'), "
        "has_schema_privilege('spine_fold','spine_guard','CREATE')"
    ).fetchone()
    if posture != ("on", "origin", False, False, False):
        raise AssertionError(f"independent guard/parameter posture drift: {posture!r}")
    for role in ("spine_app", "spine_fold", "spine_protected_owner"):
        for parameter in ("event_triggers", "session_replication_role"):
            allowed = conn.execute(
                "SELECT has_parameter_privilege(%s,%s,'SET')",
                (role, parameter)).fetchone()[0]
            if allowed:
                raise AssertionError(
                    f"{role} can SET guarded parameter {parameter}")

    conn.execute("SELECT spine_guard.assert_protected_catalog()")
    return event
