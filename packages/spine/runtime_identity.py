"""Admission for the tenant-bound application credential at every socket open."""

import psycopg

from packages.spine.tenancy import (SESSION_TENANT_COLUMNS,
                                   TENANT_POLICY_EXPRESSION,
                                   matches_session_tenant)


class AppConnectionRefused(RuntimeError):
    """The configured socket did not authenticate as the bounded app role."""


class ConsoleReaderRefused(RuntimeError):
    """The reduced console reader's catalog drifted: console reads refuse.

    Raised where the reader is used (`console/queue.py`'s two reads), never
    at socket admission: a drift in the reader's grants stops the console's
    reads with its cause named, and a report is still taken (#482 D4).
    """


# Independent source pin for the one audited handoff table-lock helper.
# Update only after the migration and catalog census freeze together.
_HANDOFF_LOCK_BODY_MD5 = "66f09574a9edd3fa9cb28836f449be5f"
# Reviewed additive replacement of the events artifact-shape CHECK caller.
# Keep this independent of the database guard's mutable expected body.
_ARTIFACT_SHAPE_BODY_MD5 = "134808868b50c1e210ae8e33b6b52196"


# Effective checks include PUBLIC, column grants and inherited grants. The
# selected relations are the constructor/update boundary 0143 narrows, plus
# the fold's two column-limited inputs to the events artifact-shape check. Full
# fold INSERT is deliberately enumerated from the relation's live columns;
# 0143 grants those four whole-table INSERT rights to the fold role.
_NARROWED = {
    "spine_app": {
        "tenants": (set(), {"last_beat_at"}),
        "operator_roles": (None, None),
        "event_staging": ({"tenant_id", "card_id", "literal", "payload"},
                          set()),
        "staging_quarantine": ({"tenant_id", "staging_row", "reason"},
                               {"paged_at", "reconciled_at",
                                "reconciled_by", "reconciled_reason"}),
        "events": (set(), set()),
        "chain_state": (set(), set()),
        "card_merkle": (set(), set()),
        "checkpoints": (set(), set()),
    },
    "spine_fold": {
        "tenants": (set(), set()),
        "operator_roles": (set(), set()),
        "event_staging": (set(), {"folded"}),
        "staging_quarantine": ({"tenant_id", "staging_row", "reason"},
                               set()),
        "events": (None, set()),
        "chain_state": (None, {"head_seq", "head_hash"}),
        "card_merkle": (None, set()),
        "checkpoints": (None, set()),
        "emergency_handoff_artifacts": (set(), set()),
        "emergency_handoff_revocations": (set(), set()),
    },
}
_READ_ALL = {
    "spine_app": set(_NARROWED["spine_app"]),
    "spine_fold": {"event_staging", "events", "chain_state",
                   "card_merkle", "checkpoints"},
}
_FOLD_PROOF_READS = {
    "emergency_handoff_artifacts": {
        "tenant_id", "artifact_id", "artifact_sha256", "ratification_proof"},
    "emergency_handoff_revocations": {
        "tenant_id", "artifact_id", "request_id", "replacement_artifact_id",
        "revoked_at", "reason"},
}


def attest_narrowed_rights(conn, role: str, refusal: type[RuntimeError]) -> None:
    """Require the complete effective SELECT/INSERT/UPDATE sets for 0143.

    This is an independent socket admission, not a call into the mutable
    database guard. Any extra or missing grant refuses before work starts.
    """
    expected = _NARROWED[role]
    with conn.cursor() as cur:
        cur.execute("""
            SELECT pg_catalog.has_schema_privilege(
                       current_user, 'spine', 'CREATE')
                    OR pg_catalog.has_schema_privilege(
                       current_user, 'spine_guard', 'CREATE')
                    OR pg_catalog.has_parameter_privilege(
                       current_user, 'session_replication_role', 'SET')
                    OR pg_catalog.has_parameter_privilege(
                       current_user, 'event_triggers', 'SET')
                    OR EXISTS (
                        SELECT 1 FROM pg_catalog.pg_class c
                        JOIN pg_catalog.pg_namespace n
                          ON n.oid = c.relnamespace
                        WHERE n.nspname = 'spine'
                          AND c.relname = ANY(%s)
                          AND pg_catalog.has_table_privilege(
                              current_user, c.oid,
                              'DELETE,TRUNCATE,TRIGGER,REFERENCES'))
        """, (list(expected),))
        if cur.fetchone()[0] is not False:
            raise refusal("connection refused: privileged schema, parameter "
                          "or table rights differ from the narrowed role")
        # Neither runtime may delete from the intake queue (#482 D1; ruling
        # 160: a drained row is marked and scrubbed, never deleted). The
        # app's drain holds UPDATE only; the fold has no queue authority.
        cur.execute("SELECT pg_catalog.has_table_privilege("
                    "current_user, 'spine.intake_overflow', 'DELETE')")
        if cur.fetchone()[0] is not False:
            raise refusal("connection refused: intake queue DELETE right "
                          "differs from the narrowed role")
        # The runtime's OWN rights at the handoff's lock (#482 C2, 2026-11-23):
        # the app may execute the one tenant-checked helper and nothing more
        # (no membership of its owner, no MAINTAIN, no grant option); the
        # fold may do none of it. The helper's and its owner's POSTURE (body,
        # definer, owner attributes, PUBLIC's EXECUTE) is the governed
        # handoff's component, checked where the helper is used
        # (`attest_handoff_lock`, before each handoff transaction takes the
        # lock, and at the handoff organ's entry) and at apply, never here:
        # stage three checked it on every socket, and `ALTER ROLE
        # spine_handoff_lock INHERIT`, which grants nothing, refused every
        # application socket and lost every report.
        cur.execute("""
            WITH RECURSIVE reach(oid) AS (
                -- this role's whole SET-closure: every role it can become
                -- by SET ROLE or inherits, the app's SET-only edge to the
                -- console reader INCLUDED (#482 E1, 2026-11-24: a right the
                -- login reaches by SET ROLE is the login's own)
                SELECT r.oid FROM pg_catalog.pg_roles r
                 WHERE r.rolname = current_user
                UNION
                SELECT m.roleid FROM pg_catalog.pg_auth_members m
                  JOIN reach ON m.member = reach.oid
            )
            SELECT o.oid IN (SELECT oid FROM reach) AS runtime_member,
                   pg_catalog.has_table_privilege(
                       current_user, 'spine.tenants', 'MAINTAIN')
                       AS runtime_maintain,
                   -- this role's OWN EXECUTE entries (itself or its
                   -- reach); PUBLIC's entry is the helper's ACL, checked at
                   -- the use site and at apply
                   CASE WHEN p.oid IS NULL THEN NULL ELSE EXISTS (
                       SELECT 1 FROM pg_catalog.aclexplode(COALESCE(
                           p.proacl, pg_catalog.acldefault('f', p.proowner))) a
                       WHERE a.privilege_type = 'EXECUTE'
                         AND a.grantee IN (SELECT oid FROM reach))
                   END AS runtime_execute,
                   EXISTS (
                       SELECT 1 FROM pg_catalog.aclexplode(p.proacl) a
                       WHERE a.privilege_type = 'EXECUTE'
                         AND a.grantee IN (SELECT oid FROM reach)
                         AND a.is_grantable) AS runtime_grant_option
              FROM pg_catalog.pg_roles o
              LEFT JOIN pg_catalog.pg_proc p
                ON p.oid = pg_catalog.to_regprocedure(
                       'spine_guard.lock_handoff_tenants(uuid)')
             WHERE o.rolname = 'spine_handoff_lock'
        """)
        row = cur.fetchone()
        own = (None if row is None else
               {column.name: value
                for column, value in zip(cur.description, row)})
        if own is not None and own["runtime_execute"] is None:
            # The helper is absent: the use site refuses the handoff; the
            # socket has no right of its own to compare.
            own["runtime_execute"] = role == "spine_app"
        if own is not None and own != {
                "runtime_member": False, "runtime_maintain": False,
                "runtime_execute": role == "spine_app",
                "runtime_grant_option": False}:
            raise refusal("connection refused: handoff lock helper rights "
                          "of this role differ from the narrowed role")
        cur.execute("""
            SELECT c.relname, a.attname,
                   pg_catalog.has_column_privilege(
                       current_user, c.oid, a.attname, 'SELECT'),
                   pg_catalog.has_column_privilege(
                       current_user, c.oid, a.attname, 'INSERT'),
                   pg_catalog.has_column_privilege(
                       current_user, c.oid, a.attname, 'UPDATE'),
                   pg_catalog.has_column_privilege(
                       current_user, c.oid, a.attname, 'REFERENCES')
              FROM pg_catalog.pg_class c
              JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
              JOIN pg_catalog.pg_attribute a ON a.attrelid = c.oid
             WHERE n.nspname = 'spine' AND c.relname = ANY(%s)
               AND a.attnum > 0 AND NOT a.attisdropped
             ORDER BY c.relname, a.attnum
        """, (list(expected),))
        rows = cur.fetchall()
    actual = {name: (set(), set(), set(), set()) for name in expected}
    for table, column, select, insert, update, references in rows:
        if table not in actual:
            raise refusal("connection refused: narrowed relation changed")
        if (select is None or insert is None or update is None
                or references is not False):
            raise refusal("connection refused: effective grant unreadable")
        columns, selected, inserted, updated = actual[table]
        columns.add(column)
        if select:
            selected.add(column)
        if insert:
            inserted.add(column)
        if update:
            updated.add(column)
    for table, (allowed_insert, allowed_update) in expected.items():
        columns, selected, inserted, updated = actual[table]
        allowed_select = (_FOLD_PROOF_READS[table]
                          if role == "spine_fold" and table in _FOLD_PROOF_READS
                          else columns if table in _READ_ALL[role] else set())
        if (not columns or selected != allowed_select
                or inserted != (columns if allowed_insert is None
                                        else allowed_insert)
                or updated != (columns if allowed_update is None
                               else allowed_update)):
            raise refusal("connection refused: effective column grants "
                          "differ from the narrowed role")

    if role == "spine_fold":
        # The events artifact-shape CHECK reads only enumerated columns from
        # these two relations as the fold login. Their tenant policy and
        # independent installer ownership must also remain exact.
        with conn.cursor() as cur:
            cur.execute("""
                SELECT c.relname,
                       c.relkind = 'r',
                       c.relrowsecurity,
                       c.relforcerowsecurity,
                       c.relowner = (
                           SELECT n.nspowner FROM pg_catalog.pg_namespace n
                           WHERE n.nspname = 'spine_guard'),
                       (SELECT count(*) FROM pg_catalog.pg_policy p
                        WHERE p.polrelid = c.oid) = 1,
                       (SELECT count(*) FROM pg_catalog.pg_policy p
                        WHERE p.polrelid = c.oid
                          AND p.polname = 'tenant_isolation'
                          AND p.polcmd = '*'
                          AND p.polpermissive
                          AND p.polroles = ARRAY[0::oid]
                          AND pg_catalog.pg_get_expr(p.polqual, p.polrelid)
                              = %s
                          AND pg_catalog.pg_get_expr(
                              p.polwithcheck, p.polrelid)
                              = %s) = 1
                  FROM pg_catalog.pg_class c
                  JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
                 WHERE n.nspname = 'spine' AND c.relname = ANY(%s)
                 ORDER BY c.relname
            """, (TENANT_POLICY_EXPRESSION, TENANT_POLICY_EXPRESSION,
                  list(_FOLD_PROOF_READS)))
            posture = cur.fetchall()
        if (len(posture) != len(_FOLD_PROOF_READS)
                or [row[0] for row in posture] != sorted(_FOLD_PROOF_READS)
                or any(row[1:] != (True, True, True, True, True, True)
                       for row in posture)):
            raise refusal("connection refused: fold proof read source "
                          "ownership or tenant policy differs")
        with conn.cursor() as cur:
            cur.execute("""
                SELECT pg_catalog.md5(p.prosrc) = %s,
                       NOT p.prosecdef,
                       p.proconfig IS NULL,
                       p.provolatile = 'v',
                       p.proparallel = 'u',
                       p.pronargs = 4,
                       p.pronargdefaults = 0,
                       NOT p.proisstrict,
                       p.prorettype = 'pg_catalog.bool'::regtype,
                       p.prolang = (SELECT oid FROM pg_catalog.pg_language
                                     WHERE lanname = 'plpgsql'),
                       p.proowner = (SELECT nspowner
                                       FROM pg_catalog.pg_namespace
                                      WHERE nspname = 'spine_guard'),
                       pg_catalog.has_function_privilege(
                           current_user, p.oid, 'EXECUTE'),
                       (SELECT count(*) FROM pg_catalog.pg_proc q
                        JOIN pg_catalog.pg_namespace n
                          ON n.oid = q.pronamespace
                        WHERE n.nspname = 'spine'
                          AND q.proname = 'eh_artifact_shape') = 1,
                       (SELECT count(*) FROM pg_catalog.pg_constraint c
                        WHERE c.conrelid = 'spine.events'::regclass
                          AND c.conname = 'eh_artifact_event_shape') = 1,
                       (SELECT count(*) FROM pg_catalog.pg_constraint c
                        WHERE c.conrelid = 'spine.events'::regclass
                          AND c.conname = 'eh_artifact_event_shape'
                          AND c.contype = 'c'
                          AND c.convalidated
                          AND NOT c.connoinherit
                          AND pg_catalog.pg_get_expr(c.conbin, c.conrelid)
                              = 'spine.eh_artifact_shape(tenant_id, card_id, literal, payload)') = 1
                  FROM pg_catalog.pg_proc p
                 WHERE p.oid = pg_catalog.to_regprocedure(
                     'spine.eh_artifact_shape(uuid,uuid,text,jsonb)')
            """, (_ARTIFACT_SHAPE_BODY_MD5,))
            binding = cur.fetchone()
        if binding is None or any(value is not True for value in binding):
            raise refusal("connection refused: fold artifact-shape caller "
                          "body or events CHECK binding differs")

    # Neither production role may delegate its narrowed rights (each socket
    # checks its OWN grant options), and no third principal may receive a
    # protected write grant. The third principals are the protected
    # catalog's posture, not the application's (#482 C1/C2 population,
    # 2026-11-23): checked on the FOLD's socket, the sealer whose chain they
    # would write, and at apply and on every DDL by
    # `spine_guard.assert_protected_catalog`; an application socket no longer
    # refuses on them, so such a drift stops the sealing and never a report.
    with conn.cursor() as cur:
        cur.execute("""
            WITH protected AS (
                SELECT c.oid, c.relowner, c.relacl
                  FROM pg_catalog.pg_class c
                  JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
                 WHERE n.nspname = 'spine' AND c.relname = ANY(%s)
            ), entries AS (
                SELECT c.relowner, a.grantee, a.privilege_type,
                       a.is_grantable
                  FROM protected c
                  CROSS JOIN LATERAL pg_catalog.aclexplode(c.relacl) a
                UNION ALL
                SELECT c.relowner, a.grantee, a.privilege_type,
                       a.is_grantable
                  FROM protected c
                  JOIN pg_catalog.pg_attribute at ON at.attrelid = c.oid
                   AND at.attnum > 0 AND NOT at.attisdropped
                  CROSS JOIN LATERAL pg_catalog.aclexplode(at.attacl) a
            )
            SELECT EXISTS (
                SELECT 1 FROM entries e
                LEFT JOIN pg_catalog.pg_roles gr ON gr.oid = e.grantee
                WHERE (%s
                       AND e.grantee <> e.relowner
                       AND e.privilege_type = ANY(ARRAY[
                           'INSERT', 'UPDATE', 'DELETE', 'TRUNCATE',
                           'TRIGGER', 'REFERENCES'])
                       AND COALESCE(gr.rolname, 'PUBLIC')
                           NOT IN ('spine_app', 'spine_fold'))
                   OR (COALESCE(gr.rolname, 'PUBLIC') = %s
                       AND e.is_grantable))
        """, (list(_NARROWED["spine_fold"]), role == "spine_fold", role))
        unauthorized_grant = cur.fetchone()[0]
    if unauthorized_grant is not False:
        raise refusal("connection refused: protected ACL grants or "
                      "delegation differ from the narrowed roles")


class HandoffLockRefused(RuntimeError):
    """The governed handoff's table-lock helper, or its owner, differs from
    its audited source: the handoff refuses, nothing else does (#482 C2)."""


#: The helper's and its owner's audited posture, every column named so the
#: refusal names what drifted. Checked where the helper is used, never at a
#: socket (#482 C2); 0143 checks the same at apply through
#: `spine_guard.assert_protected_catalog`, which the DDL guard repeats.
_HANDOFF_LOCK_POSTURE = """
SELECT o.rolcanlogin AS owner_login,
       o.rolinherit AS owner_inherit,
       o.rolsuper AS owner_super,
       o.rolbypassrls AS owner_bypass,
       o.rolcreatedb AS owner_createdb,
       o.rolcreaterole AS owner_createrole,
       o.rolreplication AS owner_replication,
       EXISTS (SELECT 1 FROM pg_catalog.pg_auth_members m
                WHERE m.member = o.oid) AS owner_membership,
       pg_catalog.has_table_privilege(
           o.oid, 'spine.tenants', 'MAINTAIN') AS owner_maintain,
       pg_catalog.has_table_privilege(
           o.oid, 'spine.tenants',
           'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,TRIGGER,REFERENCES')
           AS owner_table_dml,
       pg_catalog.has_any_column_privilege(
           o.oid, 'spine.tenants',
           'SELECT,INSERT,UPDATE,REFERENCES') AS owner_column_dml,
       pg_catalog.has_schema_privilege(o.oid, 'spine', 'CREATE')
           OR pg_catalog.has_schema_privilege(
               o.oid, 'spine_guard', 'CREATE') AS owner_schema_create,
       c.relowner = o.oid AS owner_owns_tenants,
       p.proowner = o.oid AS helper_owned_by_lock_role,
       p.prosecdef AS helper_definer,
       NOT p.proisstrict AS helper_null_reaches_refusal,
       p.provolatile = 'v' AS helper_volatile,
       p.prokind = 'f' AS helper_function,
       p.prolang = (SELECT oid FROM pg_catalog.pg_language
                     WHERE lanname = 'plpgsql') AS helper_plpgsql,
       p.pronargs = 1 AS helper_one_argument,
       p.pronargdefaults = 0 AS helper_no_defaults,
       p.proargtypes[0] = 'pg_catalog.uuid'::regtype::oid
           AND p.proallargtypes IS NULL
           AND p.proargmodes IS NULL
           AND p.provariadic = 0 AS helper_exact_uuid_argument,
       p.prorettype = 'pg_catalog.void'::regtype AS helper_void,
       p.proconfig = ARRAY['search_path=pg_catalog, pg_temp']::text[]
           AS helper_search_path,
       NOT EXISTS (
           SELECT 1 FROM pg_catalog.aclexplode(p.proacl) a
           WHERE a.privilege_type = 'EXECUTE'
             AND (a.grantee = 0
               OR (a.grantee = (SELECT oid FROM pg_catalog.pg_roles
                                 WHERE rolname = 'spine_app')
                   AND a.is_grantable)))
           AS helper_no_public_or_app_grant_option,
       pg_catalog.md5(p.prosrc) = %s AS helper_body
  FROM pg_catalog.pg_roles o
  JOIN pg_catalog.pg_proc p ON p.oid = pg_catalog.to_regprocedure(
       'spine_guard.lock_handoff_tenants(uuid)')
  JOIN pg_catalog.pg_class c ON c.oid = 'spine.tenants'::regclass
 WHERE o.rolname = 'spine_handoff_lock'
"""
_HANDOFF_LOCK_EXPECTED = {
    "owner_login": False, "owner_inherit": False,
    "owner_super": False, "owner_bypass": False,
    "owner_createdb": False, "owner_createrole": False,
    "owner_replication": False, "owner_membership": False,
    "owner_maintain": True, "owner_table_dml": False,
    "owner_column_dml": False, "owner_schema_create": False,
    "owner_owns_tenants": False,
    "helper_owned_by_lock_role": True, "helper_definer": True,
    "helper_null_reaches_refusal": True,
    "helper_volatile": True, "helper_function": True,
    "helper_plpgsql": True, "helper_one_argument": True,
    "helper_no_defaults": True, "helper_exact_uuid_argument": True,
    "helper_void": True, "helper_search_path": True,
    "helper_no_public_or_app_grant_option": True,
    "helper_body": True,
}


def attest_handoff_lock(cur) -> None:
    """Pin the governed handoff's table-lock helper and its owner where the
    helper is used: inside the handoff transaction, before it takes the
    lock (`triage/handoff.py`), and at the handoff organ's entry on every
    beat. A drift refuses the handoff with the drifted columns named
    (`HandoffLockRefused`); intake, SMS, the posture, the console and every
    other organ go on (#482 C2, 2026-11-23)."""
    cur.execute(_HANDOFF_LOCK_POSTURE, (_HANDOFF_LOCK_BODY_MD5,))
    row = cur.fetchone()
    if row is None:
        raise HandoffLockRefused(
            "handoff refused: handoff lock helper or its owner is absent")
    drifted = [column.name for column, value in zip(cur.description, row)
               if value is not _HANDOFF_LOCK_EXPECTED[column.name]]
    if drifted:
        raise HandoffLockRefused(
            "handoff refused: handoff lock helper or owner posture differs "
            f"from audited source ({', '.join(drifted)})")


# Two closures (#482 C1, 2026-11-23; E1, 2026-11-24).
#
# `reach`, for what only widens what can be READ: the application itself
# and every role it reaches through a membership edge, EXCEPT its one
# SET-only edge to the console reader. Stage three's closure followed that
# edge for everything, so a read-widening drift of the READER (CREATEDB,
# CREATEROLE, BYPASSRLS, membership of pg_monitor or pg_read_all_data, ...)
# refused every application socket and lost every report. Those stay the
# console's concern: refused where the reader is entered
# (`attest_console_reader`, inside both console reads) and at 0143's apply.
# The edge is excluded only while it is exactly SET-only; an inheriting or
# administering edge stays in the closure, and the membership column below
# refuses it anyway.
#
# `closure`, for every WRITE: the whole SET-closure, the reader's edge
# INCLUDED. Stage four kept the reader's edge out of this too, on the premise
# that the reader is entered only where the product enters it; the
# independent check of stage four ran the premise and it was false (an
# admitted socket ran `SET LOCAL ROLE spine_fold` through the reader and
# marked staged rows folded; with the reader SUPERUSER it read every
# report). A write the login can reach by SET ROLE is the login's own, so
# for EVERY role in `closure` the socket refuses: SUPERUSER; ownership of a
# product relation, schema, function or event trigger; being spine_fold,
# spine_protected_owner, spine_handoff_lock or a predefined role that writes,
# executes or maintains (pg_write_all_data, pg_write_server_files,
# pg_execute_server_program, pg_maintain); and each protected write the
# socket refuses for the login itself (the sealed chain, the staging columns
# the fold alone writes, the tenants constructor, CREATE on spine or
# spine_guard, the two parameters, and MAINTAIN on tenants and DELETE on the
# intake queue, which `attest_narrowed_rights` names). Since #482 G2 also,
# for the login itself and every role in `closure`: CREATE on the database
# or on `public` (~~"only widens what the reader reads"~~, stage five's
# account: it is a road to define names another role's session resolves).
_APP_IDENTITY = """
WITH RECURSIVE app AS (
    SELECT r.oid FROM pg_catalog.pg_roles r WHERE r.rolname = current_user
), reach(oid) AS (
    SELECT oid FROM app
    UNION
    SELECT m.roleid FROM pg_catalog.pg_auth_members m
      JOIN reach ON m.member = reach.oid
     WHERE NOT (m.member = (SELECT oid FROM app)
                AND m.roleid = (SELECT oid FROM pg_catalog.pg_roles
                                 WHERE rolname = 'spine_console_reader')
                AND NOT m.admin_option AND NOT m.inherit_option
                AND m.set_option)
), closure(oid) AS (
    SELECT oid FROM app
    UNION
    SELECT m.roleid FROM pg_catalog.pg_auth_members m
      JOIN closure ON m.member = closure.oid
)
SELECT session_user, current_user,
       """ + SESSION_TENANT_COLUMNS + """,
       r.rolcanlogin, r.rolsuper, r.rolbypassrls, r.rolcreaterole,
       r.rolcreatedb, r.rolreplication,
       NOT (
           (SELECT count(*) FROM pg_catalog.pg_auth_members m
             WHERE m.member = r.oid) = 1
           AND EXISTS (
               SELECT 1 FROM pg_catalog.pg_auth_members m
               JOIN pg_catalog.pg_roles target ON target.oid = m.roleid
               WHERE m.member = r.oid
                 AND target.rolname = 'spine_console_reader'
                 AND NOT m.admin_option AND NOT m.inherit_option
                 AND m.set_option)),
       EXISTS (SELECT 1 FROM pg_catalog.pg_roles p
               WHERE (p.rolsuper OR p.rolbypassrls OR p.rolcreaterole
                      OR p.rolcreatedb OR p.rolreplication
                      OR pg_catalog.left(p.rolname, 3) = 'pg_')
                 AND p.oid IN (SELECT oid FROM reach)),
       EXISTS (SELECT 1 FROM pg_catalog.pg_class c
               JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
               WHERE n.nspname IN ('spine', 'console', 'graph', 'intake_meta')
                 AND c.relowner IN (SELECT oid FROM closure)),
       EXISTS (SELECT 1 FROM pg_catalog.pg_namespace n
               WHERE n.nspname IN ('spine', 'console', 'graph', 'intake_meta',
                                   'spine_guard')
                 AND n.nspowner IN (SELECT oid FROM closure)),
       EXISTS (SELECT 1 FROM pg_catalog.pg_proc p
               JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
               WHERE n.nspname IN ('spine', 'spine_guard')
                 AND p.proowner IN (SELECT oid FROM closure)),
       EXISTS (SELECT 1 FROM pg_catalog.pg_event_trigger e
               WHERE e.evtowner IN (SELECT oid FROM closure)),
       (SELECT p.oid IN (SELECT oid FROM closure)
          FROM pg_catalog.pg_roles p
         WHERE p.rolname = 'spine_protected_owner'),
       EXISTS (SELECT 1 FROM (VALUES
                   ('spine.events'::regclass),
                   ('spine.chain_state'::regclass),
                   ('spine.card_merkle'::regclass),
                   ('spine.checkpoints'::regclass)) AS protected(rel)
               WHERE pg_catalog.has_any_column_privilege(
                         current_user, rel, 'INSERT,UPDATE')
                  OR pg_catalog.has_table_privilege(
                         current_user, rel, 'DELETE,TRUNCATE,TRIGGER')),
       pg_catalog.has_column_privilege(current_user,
                                      'spine.event_staging', 'folded', 'UPDATE'),
       pg_catalog.has_column_privilege(current_user,
                                      'spine.event_staging', 'folded', 'INSERT'),
       pg_catalog.has_column_privilege(current_user,
                                      'spine.event_staging', 'created_at', 'INSERT'),
       pg_catalog.has_column_privilege(current_user,
                                      'spine.event_staging', 'staging_id', 'INSERT'),
       pg_catalog.has_column_privilege(current_user,
                                      'spine.event_staging', 'staging_seq', 'INSERT'),
       pg_catalog.has_any_column_privilege(current_user,
                                          'spine.event_staging', 'UPDATE'),
       pg_catalog.has_column_privilege(current_user,
                                      'spine.tenants', 'synthetic', 'UPDATE'),
       pg_catalog.has_any_column_privilege(current_user,
                                          'spine.tenants', 'INSERT'),
       pg_catalog.has_table_privilege(current_user, 'spine.tenants',
                                      'DELETE,TRUNCATE,TRIGGER'),
       pg_catalog.has_schema_privilege(current_user, 'spine', 'CREATE'),
       pg_catalog.has_schema_privilege(current_user, 'spine_guard', 'CREATE'),
       pg_catalog.has_parameter_privilege(current_user,
                                          'session_replication_role', 'SET'),
       pg_catalog.has_parameter_privilege(current_user,
                                          'event_triggers', 'SET'),
       EXISTS (
           SELECT 1 FROM pg_catalog.pg_roles p
            -- every role the login reaches; its own rights are the columns
            -- above and `attest_narrowed_rights`, each refusal named there
            WHERE p.oid IN (SELECT oid FROM closure)
              AND p.oid <> (SELECT oid FROM app)
              AND (p.rolsuper
                   OR p.rolname IN ('spine_fold', 'spine_protected_owner',
                                    'spine_handoff_lock', 'pg_write_all_data',
                                    'pg_write_server_files',
                                    'pg_execute_server_program',
                                    'pg_maintain')
                   OR EXISTS (
                       SELECT 1 FROM (VALUES
                           ('spine.events'::regclass),
                           ('spine.chain_state'::regclass),
                           ('spine.card_merkle'::regclass),
                           ('spine.checkpoints'::regclass)) AS protected(rel)
                       WHERE pg_catalog.has_any_column_privilege(
                                 p.oid, rel, 'INSERT,UPDATE')
                          OR pg_catalog.has_table_privilege(
                                 p.oid, rel, 'DELETE,TRUNCATE,TRIGGER'))
                   OR pg_catalog.has_column_privilege(
                          p.oid, 'spine.event_staging', 'folded', 'INSERT')
                   OR pg_catalog.has_column_privilege(
                          p.oid, 'spine.event_staging', 'created_at', 'INSERT')
                   OR pg_catalog.has_column_privilege(
                          p.oid, 'spine.event_staging', 'staging_id', 'INSERT')
                   OR pg_catalog.has_column_privilege(
                          p.oid, 'spine.event_staging', 'staging_seq', 'INSERT')
                   OR pg_catalog.has_any_column_privilege(
                          p.oid, 'spine.event_staging', 'UPDATE')
                   OR pg_catalog.has_column_privilege(
                          p.oid, 'spine.tenants', 'synthetic', 'UPDATE')
                   OR pg_catalog.has_any_column_privilege(
                          p.oid, 'spine.tenants', 'INSERT')
                   OR pg_catalog.has_table_privilege(
                          p.oid, 'spine.tenants',
                          'DELETE,TRUNCATE,TRIGGER,MAINTAIN')
                   OR pg_catalog.has_table_privilege(
                          p.oid, 'spine.intake_overflow', 'DELETE')
                   OR pg_catalog.has_schema_privilege(p.oid, 'spine', 'CREATE')
                   OR pg_catalog.has_schema_privilege(
                          p.oid, 'spine_guard', 'CREATE')
                   OR pg_catalog.has_parameter_privilege(
                          p.oid, 'session_replication_role', 'SET')
                   OR pg_catalog.has_parameter_privilege(
                          p.oid, 'event_triggers', 'SET'))),
       -- #482 G2 (2026-11-24): CREATE on the database or on `public`, for
       -- the login itself or any role it can become (PUBLIC's grants
       -- included), is a WRITE road: it creates a schema named after
       -- another login, or uses `public`, and puts there a routine or
       -- operator that the other role's session (the installer's, an
       -- administrator's) resolves ahead of a built-in on its default
       -- `"$user", public` path, run with that role's rights.
       EXISTS (
           SELECT 1 FROM pg_catalog.pg_roles p
            WHERE p.oid IN (SELECT oid FROM closure)
              AND (pg_catalog.has_database_privilege(
                       p.oid, pg_catalog.current_database(), 'CREATE')
                   OR COALESCE(pg_catalog.has_schema_privilege(
                       p.oid, pg_catalog.to_regnamespace('public')::oid,
                       'CREATE'), false)))
  FROM pg_catalog.pg_roles r WHERE r.rolname = current_user
"""


def attest_console_reader(conn) -> None:
    """Pin the reduced role the app may enter for its two console reads.

    Checked where the reader is used: `read_queue` and `read_evidence` call
    this inside their read transaction, before `SET LOCAL ROLE`, and 0143
    runs the same catalog check once at apply. It is NOT part of socket
    admission (#482 D4, 2026-11-22): as first composed, one harmless extra
    grant to the reader refused every new application socket, so a report
    was neither saved nor queued. The reader's catalog is the console's
    concern; the socket keeps identity, campus and the narrowed writes.

    Since #482 C1 (2026-11-23) the reader's privileged POSTURE is checked
    here too and nowhere at the socket: a reader given CREATEDB, CREATEROLE,
    BYPASSRLS or membership of any role (pg_read_all_data, pg_monitor, ...)
    refuses both console reads, 503 with the drifted attributes named, and a
    member's report is still taken. The socket's READ closure no longer
    follows the app's SET-only edge to the reader. The application's own
    privileged drift (an attribute or membership of spine_app itself) still
    refuses its socket.

    Since #482 E1 (2026-11-24) a reader drift that hands the login a WRITE
    through that edge (SUPERUSER; membership of spine_fold, the protected
    owner, the lock owner, a predefined role that writes, executes or
    maintains, or a role that owns a product object; a protected write
    grant) refuses the application's SOCKET as well (`_APP_IDENTITY`'s
    `closure`): a right the login reaches by SET ROLE is its own. What only
    widens what the reader reads stays refused here alone, every report
    kept.
    """
    with conn.cursor() as cur:
        # The reader's WHOLE posture (#482 C1): every attribute or reach that
        # would make entering it more than reading three views. Each column is
        # named, so the refusal names what drifted (no person's data: role
        # attributes and catalog facts only).
        cur.execute("""
            SELECT r.rolcanlogin AS login,
                   NOT r.rolinherit AS noinherit,
                   r.rolsuper AS superuser,
                   r.rolbypassrls AS bypassrls,
                   r.rolcreatedb AS createdb,
                   r.rolcreaterole AS createrole,
                   r.rolreplication AS replication,
                   EXISTS (SELECT 1 FROM pg_catalog.pg_auth_members m
                            WHERE m.member = r.oid) AS membership,
                   EXISTS (
                       SELECT 1 FROM pg_catalog.pg_class c
                       JOIN pg_catalog.pg_namespace n
                         ON n.oid = c.relnamespace
                       WHERE n.nspname = ANY(ARRAY[
                           'spine','console','graph','intake_meta','spine_guard'])
                         AND c.relowner = r.oid) AS owns_relation,
                   EXISTS (
                       SELECT 1 FROM pg_catalog.pg_namespace n
                       WHERE n.nspname = ANY(ARRAY[
                           'spine','console','graph','intake_meta','spine_guard'])
                         AND n.nspowner = r.oid) AS owns_schema,
                   EXISTS (
                       SELECT 1 FROM pg_catalog.pg_proc p
                       JOIN pg_catalog.pg_namespace n
                         ON n.oid = p.pronamespace
                       WHERE n.nspname = ANY(ARRAY[
                           'spine','console','graph','intake_meta','spine_guard'])
                         AND p.proowner = r.oid) AS owns_function,
                   pg_catalog.has_schema_privilege(r.oid, 'spine', 'CREATE')
                       OR pg_catalog.has_schema_privilege(
                           r.oid, 'console', 'CREATE')
                       OR pg_catalog.has_schema_privilege(
                           r.oid, 'graph', 'CREATE')
                       OR pg_catalog.has_schema_privilege(
                           r.oid, 'intake_meta', 'CREATE')
                       OR pg_catalog.has_schema_privilege(
                           r.oid, 'spine_guard', 'CREATE') AS schema_create,
                   pg_catalog.has_database_privilege(
                       r.oid, pg_catalog.current_database(), 'CREATE')
                       AS database_create,
                   pg_catalog.has_parameter_privilege(
                       r.oid, 'session_replication_role', 'SET')
                       OR pg_catalog.has_parameter_privilege(
                           r.oid, 'event_triggers', 'SET') AS parameter_set
              FROM pg_catalog.pg_roles r
             WHERE r.rolname = 'spine_console_reader'
        """)
        posture = cur.fetchone()
        if posture is None:
            raise ConsoleReaderRefused(
                "console read refused: console reader role posture drift "
                "(the role is absent)")
        drifted = [column.name for column, value
                   in zip(cur.description, posture) if value is not False]
        if drifted:
            raise ConsoleReaderRefused(
                "console read refused: console reader role posture drift "
                f"({', '.join(drifted)})")
        cur.execute("""
            SELECT n.nspname || '.' || c.relname,
                   pg_catalog.has_any_column_privilege(
                       'spine_console_reader', c.oid, 'SELECT'),
                   pg_catalog.has_table_privilege(
                       'spine_console_reader', c.oid, 'SELECT'),
                   pg_catalog.has_any_column_privilege(
                       'spine_console_reader', c.oid,
                       'INSERT,UPDATE,REFERENCES')
                       OR pg_catalog.has_table_privilege(
                           'spine_console_reader', c.oid,
                           'DELETE,TRUNCATE,TRIGGER,MAINTAIN')
              FROM pg_catalog.pg_class c
              JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
             WHERE n.nspname = ANY(ARRAY[
                 'spine','console','graph','intake_meta'])
               AND c.relkind IN ('r','p','v','m','f')
             ORDER BY 1
        """)
        relations = cur.fetchall()
        allowed_views = {'console.card_evidence', 'console.intake_backlog',
                         'console.queue'}
        if ([(name, whole) for name, readable, whole, _ in relations
             if readable]
                != [(name, True) for name in sorted(allowed_views)]
                or any(writable for _, _, _, writable in relations)):
            raise ConsoleReaderRefused(
                "console read refused: console reader relation rights drift")
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM pg_catalog.pg_class c
                JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = ANY(ARRAY[
                    'spine','console','graph','intake_meta'])
                  AND CASE WHEN c.relkind = 'S' THEN
                      pg_catalog.has_sequence_privilege(
                          'spine_console_reader', c.oid,
                          'USAGE,SELECT,UPDATE')
                      ELSE false END)
        """)
        if cur.fetchone()[0] is not False:
            raise ConsoleReaderRefused(
                "console read refused: console reader sequence rights drift")


def attest_app_connection(conn, tenant_id: str) -> None:
    """Check the authenticated principal, tenant and effective write rights.

    Called after binding the tenant on *each* physical connection, including
    the short sockets used by provider health. A DSN's text proves nothing.
    """
    with conn.cursor() as cur:
        try:
            cur.execute(_APP_IDENTITY)
        except psycopg.errors.InvalidTextRepresentation:
            raise AppConnectionRefused(
                "app connection refused: unreadable tenant context") from None
        row = cur.fetchone()
    if (row is None or row[:2] != ('spine_app', 'spine_app')
            or not matches_session_tenant(row[2:4], tenant_id)
            or row[4] is not True or row[16] is not False
            or any(value is not False for value in row[5:16])
            or any(value is not False for value in row[17:])):
        raise AppConnectionRefused(
            "app connection refused: authenticated role, tenant context "
            "or effective privilege posture differs from spine_app")
    attest_narrowed_rights(conn, "spine_app", AppConnectionRefused)


#: The server's own sentences when it refuses a session for CAPACITY, the
#: world's weather and never this login's configuration (#482 E3,
#: 2026-11-24): the server out of connection slots ("remaining connection
#: slots are reserved for roles with ...", "sorry, too many clients
#: already") and every "the database system is starting up / shutting down
#: / in recovery mode / not yet accepting connections". Each is the stable
#: start of PostgreSQL's English message. ~~A per-role or per-database
#: CONNECTION LIMIT ("too many connections for role|database") is an
#: administrator's setting and stays a refused login~~: withdrawn by #482 G4
#: (2026-11-24). The law's attack of round one reached a role's limit of 2
#: with two of the API's own admitted sockets held, and the worker ended on
#: load; a role's or a database's CONNECTION LIMIT is capacity too.
_CAPACITY = ("remaining connection slots are reserved",
             "sorry, too many clients already",
             "too many connections for ",
             "the database system is ")


def refused_login(exc: BaseException) -> str | None:
    """The server's refusal of a login, told apart from the world's failure
    (#482 C3, 2026-11-23). Returns the server's own sentence when the server
    asked this client for its credential and then refused the session, else
    None.

    MEASURED, not assumed (#482's stage-four and stage-five probes; psycopg
    3.3.4, libpq 18, PostgreSQL 18): `sqlstate` and `diag` are None on EVERY
    failed connect, so a rule on them never runs (stage three's did not);
    the connection is already finished, so no result carries the server's
    SQLSTATE either, and psycopg offers no way to set libpq's error
    verbosity before it connects. (The SQLSTATE would not decide it anyway:
    a server out of slots and a role's CONNECTION LIMIT are both 53300.)
    `pgconn.used_password` is True for a refused password, an unknown role
    (the server reports it as a refused password), a missing database, a
    NOLOGIN role, a CONNECTION LIMIT and a server out of non-reserved slots;
    False for a refused TCP connection and for "sorry, too many clients
    already"; a timeout and an unresolvable host carry no `pgconn` at all.

    So the rule is: refused after the server asked for the credential, and
    not for capacity (`_CAPACITY`, #482 E3, and since G4 a role's or a
    database's CONNECTION LIMIT too), is configuration; anything
    else is the world's, retried. The limit, stated: the capacity sentences
    are matched in the server's English. Under a server whose messages are
    translated (`lc_messages`), a capacity refusal does not match and ends
    the worker named, as before E3: loud, never quiet.

    The sentence is the server's FATAL line only: no host, no port, and
    never the credential (libpq never prints it)."""
    if not isinstance(exc, psycopg.OperationalError):
        return None
    pgconn = getattr(exc, "pgconn", None)
    if pgconn is None or not pgconn.used_password:
        return None
    message = pgconn.error_message.decode("utf-8", "replace").strip()
    for marker in ("FATAL:", "ERROR:"):
        if marker in message:
            message = message.split(marker, 1)[1]
            break
    else:
        message = message.rsplit(" failed: ", 1)[-1]
    message = " ".join(message.split())
    if message.startswith(_CAPACITY):
        return None
    return message[:200] or "the server refused the login"


def open_app_connection(dsn: str, tenant_id: str):
    """Return an admitted autocommit app connection, closing on any refusal.

    A failed connect raises psycopg's own error, as before: the doors keep
    their outage answers (the receipt door's 503 page). The heartbeat
    worker classes it with `refused_login` (#482 C3)."""
    conn = psycopg.connect(dsn, autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_catalog.set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        attest_app_connection(conn, tenant_id)
    except Exception:
        conn.close()
        raise
    return conn
