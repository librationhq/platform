"""LIVE POSTGRESQL CATALOG GUARD FOR NO-PERSON-LOCATION (`3_Engineering.md` §7).

Companion to the zero-DB static migration guard in
`packages/spine/tests/test_no_person_location_schema.py`. Both modules run the
EXACT SAME `audit_schema` policy engine; this module feeds it directly from the
live migrated PostgreSQL 18 catalog so dynamically assembled DDL (`EXECUTE
format(...)`, `DO $$ ... $$`), expanded view/matview columns, underscore-named
user domains/types, range subtypes, domain CHECKs/DEFAULTs, 0-column tables,
and `pg_proc` functions cannot slip past static SQL parsing.

Kept in its own file (importing `db_util`) so `road/suite.py --no-database`
and `road/check-fast` run the static module automatically while CI's database
suite job runs this live-catalog module.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_no_person_location_schema import (  # noqa: E402
    FORBIDDEN_TYPES,
    SchemaSnapshot,
    _statement_references_intake_meta,
    audit_schema,
    normalize_type_name,
    tokenize_sql,
)


def _proconfig_mentions_intake_meta(proconfig: list[str] | None) -> bool:
    if not proconfig:
        return False
    for item in proconfig:
        k, sep, v = item.partition("=")
        if sep and k.strip().lower() == "search_path" and "intake_meta" in v.lower():
            return True
    return False


def snapshot_live_catalog(cur) -> SchemaSnapshot:
    """Build a `SchemaSnapshot` directly from live PostgreSQL system catalogs
    (`pg_namespace`, `information_schema.columns`, `pg_class`, `pg_attribute`,
    `pg_type`, `pg_range`, `pg_proc`, `pg_aggregate`, `pg_extension`,
    `pg_views`, `pg_matviews`, `pg_depend`, `pg_trigger`, `pg_rewrite`,
    `pg_attrdef`, `pg_constraint`, `pg_index`) across ALL non-system schemas."""
    snap = SchemaSnapshot()

    # 0. All non-system schemas (uses POSIX regex so `pgxtemp` / `pgxtoast` are
    #    NEVER skipped by SQL LIKE `_` wildcard matching — Side-Kick R1 [P0-4])
    cur.execute(
        "SELECT n.nspname "
        "FROM pg_catalog.pg_namespace n "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)' "
        "ORDER BY n.nspname"
    )
    for (nspname,) in cur.fetchall():
        snap.schemas.add(nspname.lower())

    # 1. Installed extensions
    cur.execute("SELECT extname FROM pg_catalog.pg_extension")
    for (extname,) in cur.fetchall():
        snap.extensions.add(extname.lower())

    # 2. All tables, partitioned tables, views, materialized views, foreign
    #    tables (LEFT JOIN pg_attribute so 0-column tables are captured too).
    #    Preserves schema-qualified element type names for non-pg_catalog types
    #    so composite types and implicit table/view row-types resolve reliably.
    cur.execute(
        "SELECT n.nspname, c.relname, c.relkind::text, a.attname, "
        "       CASE WHEN a.atttypid IS NOT NULL "
        "            THEN pg_catalog.format_type(a.atttypid, a.atttypmod) "
        "            ELSE NULL END, "
        "       t.typname, "
        "       CASE "
        "           WHEN elem.oid IS NOT NULL THEN en.nspname || '.' || elem.typname "
        "           WHEN t.oid IS NOT NULL THEN tn.nspname || '.' || t.typname "
        "           ELSE NULL "
        "       END "
        "FROM pg_catalog.pg_class c "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "LEFT JOIN pg_catalog.pg_attribute a "
        "  ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped "
        "LEFT JOIN pg_catalog.pg_type t ON t.oid = a.atttypid "
        "LEFT JOIN pg_catalog.pg_namespace tn ON tn.oid = t.typnamespace "
        "LEFT JOIN pg_catalog.pg_type elem ON elem.typarray = t.oid "
        "LEFT JOIN pg_catalog.pg_namespace en ON en.oid = elem.typnamespace "
        "WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)' "
        "ORDER BY n.nspname, c.relname, a.attnum NULLS FIRST"
    )
    for schema, relname, relkind, attname, formatted_type, typname, qual_type in cur.fetchall():
        target = snap.views if relkind in ("v", "m") else snap.tables
        col_map = target.setdefault((schema, relname), {})
        if attname is not None:
            if typname and normalize_type_name(typname) in FORBIDDEN_TYPES:
                chosen_type = typname
            elif qual_type and not qual_type.startswith("pg_catalog."):
                chosen_type = qual_type
            else:
                chosen_type = formatted_type or ""
            col_map[attname] = chosen_type

    # Cross-check with standard `information_schema.columns`
    cur.execute(
        "SELECT table_schema, table_name, column_name, data_type, udt_name "
        "FROM information_schema.columns "
        "WHERE table_schema NOT IN ('pg_catalog', 'information_schema') "
        "  AND table_schema !~ '^pg_(toast|temp)' "
        "ORDER BY table_schema, table_name, ordinal_position"
    )
    for schema, rname, cname, data_type, udt_name in cur.fetchall():
        target = snap.views if (schema, rname) in snap.views else snap.tables
        col_map = target.setdefault((schema, rname), {})
        if cname not in col_map:
            col_map[cname] = (
                udt_name
                if normalize_type_name(udt_name) in FORBIDDEN_TYPES
                else data_type
            )

    # 3. Standalone custom types (composite, domain, range, multirange, enum)
    #    Excludes ONLY PG-generated array types (`elem.typarray = t.oid`) so
    #    user-defined underscore-prefixed types like `spine._p` are inspected.
    cur.execute(
        "SELECT n.nspname, t.typname, t.typtype::text, t.typrelid, "
        "       CASE "
        "           WHEN t.typbasetype <> 0 THEN "
        "               CASE WHEN bn.nspname <> 'pg_catalog' "
        "                    THEN bn.nspname || '.' || bt.typname "
        "                    ELSE pg_catalog.format_type(t.typbasetype, t.typtypmod) END "
        "           WHEN r.rngsubtype IS NOT NULL THEN "
        "               CASE WHEN rn.nspname <> 'pg_catalog' "
        "                    THEN rn.nspname || '.' || rt.typname "
        "                    ELSE pg_catalog.format_type(r.rngsubtype, -1) END "
        "           ELSE NULL "
        "       END "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "LEFT JOIN pg_catalog.pg_type bt ON bt.oid = t.typbasetype "
        "LEFT JOIN pg_catalog.pg_namespace bn ON bn.oid = bt.typnamespace "
        "LEFT JOIN pg_catalog.pg_range r "
        "  ON r.rngtypid = t.oid OR r.rngmultitypid = t.oid "
        "LEFT JOIN pg_catalog.pg_type rt ON rt.oid = r.rngsubtype "
        "LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rt.typnamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)' "
        "  AND NOT EXISTS ("
        "      SELECT 1 FROM pg_catalog.pg_type elem "
        "      WHERE elem.typarray = t.oid"
        "  ) "
        "  AND (t.typtype IN ('d', 'e', 'r', 'm') "
        "       OR (t.typtype = 'c' AND c.relkind = 'c')) "
        "ORDER BY n.nspname, t.typname"
    )
    custom_rows = cur.fetchall()
    kind_map = {"d": "domain", "r": "range", "m": "range", "c": "composite"}
    for schema, typname, typtype, typrelid, base_type in custom_rows:
        attrs: dict[str, str] = {}
        if typtype == "c" and typrelid:
            cur.execute(
                "SELECT a.attname, "
                "       pg_catalog.format_type(a.atttypid, a.atttypmod), "
                "       t.typname, "
                "       CASE "
                "           WHEN elem.oid IS NOT NULL THEN en.nspname || '.' || elem.typname "
                "           ELSE tn.nspname || '.' || t.typname "
                "       END "
                "FROM pg_catalog.pg_attribute a "
                "JOIN pg_catalog.pg_type t ON t.oid = a.atttypid "
                "JOIN pg_catalog.pg_namespace tn ON tn.oid = t.typnamespace "
                "LEFT JOIN pg_catalog.pg_type elem ON elem.typarray = t.oid "
                "LEFT JOIN pg_catalog.pg_namespace en ON en.oid = elem.typnamespace "
                "WHERE a.attrelid = %s AND a.attnum > 0 AND NOT a.attisdropped "
                "ORDER BY a.attnum",
                (typrelid,),
            )
            for aname, formatted_atype, atypname, aqual in cur.fetchall():
                if atypname and normalize_type_name(atypname) in FORBIDDEN_TYPES:
                    attrs[aname] = atypname
                elif aqual and not aqual.startswith("pg_catalog."):
                    attrs[aname] = aqual
                else:
                    attrs[aname] = formatted_atype or ""
        snap.custom_types[(schema, typname)] = (
            kind_map.get(typtype, "other"),
            base_type,
            attrs,
        )

    # 4a. ALL non-`intake_meta` routines (functions, procedures, aggregates, and
    #     window functions — `prokind IN ('f', 'p', 'a', 'w')`), including
    #     PG14+ `BEGIN ATOMIC` SQL functions (`pg_get_functiondef`), `pg_aggregate`
    #     support functions, and transitive `pg_depend` closure over
    #     `pg_class` / `pg_type` / `pg_proc`.
    im_tables = {tn for (sc, tn) in snap.tables if sc == "intake_meta"} | {
        "report_meta", "content_keys"
    }
    cur.execute(
        "SELECT p.proname "
        "FROM pg_catalog.pg_proc p "
        "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
        "WHERE n.nspname = 'intake_meta'"
    )
    for (im_fn,) in cur.fetchall():
        snap.intake_meta_owned_functions.add(im_fn)

    cur.execute(
        "WITH RECURSIVE proc_edges(src_oid, dst_oid) AS ("
        "  SELECT d.objid, d.refobjid "
        "  FROM pg_catalog.pg_depend d "
        "  WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "  UNION "
        "  SELECT a.aggfnoid::oid, fn_oid "
        "  FROM pg_catalog.pg_aggregate a "
        "  CROSS JOIN LATERAL ("
        "      VALUES (a.aggtransfn::oid), (a.aggfinalfn::oid), (a.aggcombinefn::oid), "
        "             (a.aggserialfn::oid), (a.aggdeserialfn::oid), "
        "             (a.aggmtransfn::oid), (a.aggminvtransfn::oid), (a.aggmfinalfn::oid)"
        "  ) AS v(fn_oid) "
        "  WHERE fn_oid <> 0::oid"
        "), im_procs(oid) AS ("
        "  SELECT p.oid "
        "  FROM pg_catalog.pg_proc p "
        "  JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
        "  WHERE n.nspname = 'intake_meta' "
        "  UNION "
        "  SELECT d.objid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_class c ON c.oid = d.refobjid "
        "  JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "  WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "    AND cn.nspname = 'intake_meta' "
        "  UNION "
        "  SELECT d.objid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_type t ON t.oid = d.refobjid "
        "  JOIN pg_catalog.pg_namespace tn ON tn.oid = t.typnamespace "
        "  WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_type'::regclass "
        "    AND tn.nspname = 'intake_meta' "
        "  UNION "
        "  SELECT e.src_oid "
        "  FROM proc_edges e "
        "  JOIN im_procs ip ON ip.oid = e.dst_oid"
        ") "
        "SELECT DISTINCT oid FROM im_procs"
    )
    dep_im_oids: set[int] = {int(row[0]) for row in cur.fetchall()}

    # Collect proc->proc edges (pg_depend + pg_aggregate) so textual PL/pgSQL
    # violations also propagate to wrapper aggregates / BEGIN ATOMIC routines.
    cur.execute(
        "SELECT d.objid, d.refobjid "
        "FROM pg_catalog.pg_depend d "
        "WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "  AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "UNION "
        "SELECT a.aggfnoid::oid, fn_oid "
        "FROM pg_catalog.pg_aggregate a "
        "CROSS JOIN LATERAL ("
        "    VALUES (a.aggtransfn::oid), (a.aggfinalfn::oid), (a.aggcombinefn::oid), "
        "           (a.aggserialfn::oid), (a.aggdeserialfn::oid), "
        "           (a.aggmtransfn::oid), (a.aggminvtransfn::oid), (a.aggmfinalfn::oid)"
        ") AS v(fn_oid) "
        "WHERE fn_oid <> 0::oid"
    )
    proc_edges: dict[int, set[int]] = {}
    for src_oid, dst_oid in cur.fetchall():
        proc_edges.setdefault(int(src_oid), set()).add(int(dst_oid))

    cur.execute(
        "SELECT p.oid, n.nspname, p.proname, p.prokind::text, p.prosrc, "
        "       CASE WHEN p.prokind = 'a' THEN NULL "
        "            ELSE pg_catalog.pg_get_functiondef(p.oid) END, "
        "       pg_catalog.pg_get_function_result(p.oid), "
        "       pg_catalog.pg_get_function_arguments(p.oid), "
        "       p.proconfig "
        "FROM pg_catalog.pg_proc p "
        "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
        "WHERE p.prokind IN ('f', 'p', 'a', 'w') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema', 'intake_meta') "
        "  AND n.nspname !~ '^pg_(toast|temp)' "
        "ORDER BY n.nspname, p.proname"
    )
    proc_rows = cur.fetchall()

    from psycopg.types.numeric import Oid

    bad_proc_oid_set: set[int] = set()
    proc_meta: list[tuple[int, str, str, bool, list[tuple[str, str]], list[tuple[str, str]]]] = []
    for (
        poid,
        fschema,
        fname,
        _prokind,
        prosrc,
        funcdef,
        fresult,
        fargs,
        proconfig,
    ) in proc_rows:
        poid_int = int(poid)
        im_in_sp = _proconfig_mentions_intake_meta(proconfig)
        sig_tokens = tokenize_sql((fresult or "") + " " + (fargs or ""))
        src_tokens = tokenize_sql(prosrc or "")
        def_tokens = tokenize_sql(funcdef or "") if funcdef else []
        proc_meta.append((poid_int, fschema, fname, im_in_sp, src_tokens, def_tokens))
        if (
            poid_int in dep_im_oids
            or _statement_references_intake_meta(sig_tokens)
            or _statement_references_intake_meta(
                src_tokens,
                intake_meta_tables=im_tables,
                intake_meta_in_search_path=im_in_sp,
                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                scan_string_literals=True,
            )
            or (
                def_tokens
                and _statement_references_intake_meta(
                    def_tokens,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=im_in_sp,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    scan_string_literals=True,
                )
            )
        ):
            snap.intake_meta_functions.add((fschema, fname))
            bad_proc_oid_set.add(poid_int)

    # Fixed-point propagation across proc_edges and textual calls
    changed = True
    while changed:
        changed = False
        for poid_int, fschema, fname, im_in_sp, src_tokens, def_tokens in proc_meta:
            if poid_int in bad_proc_oid_set:
                continue
            if (proc_edges.get(poid_int, set()) & bad_proc_oid_set) or (
                _statement_references_intake_meta(
                    src_tokens,
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_in_search_path=im_in_sp,
                    default_schema=fschema,
                    scan_string_literals=True,
                )
                or (
                    def_tokens
                    and _statement_references_intake_meta(
                        def_tokens,
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_in_search_path=im_in_sp,
                        default_schema=fschema,
                        scan_string_literals=True,
                    )
                )
            ):
                snap.intake_meta_functions.add((fschema, fname))
                bad_proc_oid_set.add(poid_int)
                changed = True

    bad_proc_oids: list[Oid] = [Oid(oid) for oid in sorted(bad_proc_oid_set)]

    # 4b. Views & materialized views depending (directly, transitively, or via
    #     an `intake_meta`-owned or `intake_meta`-reading routine) on `intake_meta`.
    #     `bad_proc_oids` holds `psycopg.types.numeric.Oid` elements so psycopg 3
    #     binds them natively as PG `oid[]` (OID 1028), never `smallint[]`.
    cur.execute(
        "WITH RECURSIVE seed AS ("
        "  SELECT rw.ev_class AS view_oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  JOIN pg_catalog.pg_class c_ref ON c_ref.oid = d.refobjid "
        "  JOIN pg_catalog.pg_namespace n_ref ON n_ref.oid = c_ref.relnamespace "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "    AND n_ref.nspname = 'intake_meta' "
        "    AND rw.ev_class <> c_ref.oid "
        "  UNION "
        "  SELECT rw.ev_class AS view_oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  JOIN pg_catalog.pg_proc p_ref ON p_ref.oid = d.refobjid "
        "  JOIN pg_catalog.pg_namespace np_ref ON np_ref.oid = p_ref.pronamespace "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    AND np_ref.nspname = 'intake_meta' "
        "  UNION "
        "  SELECT rw.ev_class AS view_oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refobjid = ANY(%s::oid[])"
        "), deps AS ("
        "  SELECT view_oid FROM seed "
        "  UNION "
        "  SELECT rw.ev_class AS view_oid "
        "  FROM deps "
        "  JOIN pg_catalog.pg_depend d ON d.refobjid = deps.view_oid "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "    AND rw.ev_class <> deps.view_oid"
        ") "
        "SELECT DISTINCT nv.nspname, cv.relname "
        "FROM deps "
        "JOIN pg_catalog.pg_class cv ON cv.oid = deps.view_oid "
        "JOIN pg_catalog.pg_namespace nv ON nv.oid = cv.relnamespace",
        (bad_proc_oids,),
    )
    for vschema, vname in cur.fetchall():
        snap.view_intake_meta_refs.add((vschema, vname))

    # Textual cross-check AND JSONB expression audit over both `pg_views` AND `pg_matviews`
    for catalog_table, name_col in (
        ("pg_catalog.pg_views", "viewname"),
        ("pg_catalog.pg_matviews", "matviewname"),
    ):
        cur.execute(
            f"SELECT schemaname, {name_col}, definition "
            f"FROM {catalog_table} "
            "WHERE schemaname NOT IN ('pg_catalog', 'information_schema') "
            "  AND schemaname !~ '^pg_(toast|temp)'"
        )
        for vschema, vname, definition in cur.fetchall():
            snap.views.setdefault((vschema, vname), {})
            if definition:
                snap.ddl_exprs.append((f"live-view:{vschema}.{vname}", definition))
                if _statement_references_intake_meta(
                    tokenize_sql(definition),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    default_schema=vschema,
                ):
                    snap.view_intake_meta_refs.add((vschema, vname))

    # 4c. User triggers on `intake_meta.*`, invoking `intake_meta`/tainted
    #     functions, or carrying `WHEN (...)` clauses touching `intake_meta`
    #     or forbidden JSONB keys (Attacker R2 S2-FINDING-1)
    cur.execute(
        "SELECT n.nspname, c.relname, tg.tgname, fn.nspname, p.oid, "
        "       pg_catalog.pg_get_triggerdef(tg.oid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend d "
        "           LEFT JOIN pg_catalog.pg_class rc "
        "             ON d.refclassid = 'pg_catalog.pg_class'::regclass AND rc.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rc.relnamespace "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON d.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE d.classid = 'pg_catalog.pg_trigger'::regclass "
        "             AND d.objid = tg.oid "
        "             AND ("
        "                 rn.nspname = 'intake_meta' "
        "                 OR rpn.nspname = 'intake_meta' "
        "                 OR (d.refclassid = 'pg_catalog.pg_proc'::regclass AND d.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_trigger tg "
        "JOIN pg_catalog.pg_class c ON c.oid = tg.tgrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_proc p ON p.oid = tg.tgfoid "
        "JOIN pg_catalog.pg_namespace fn ON fn.oid = p.pronamespace "
        "WHERE NOT tg.tgisinternal "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for rsc, rname, tgname, fn_sc, fn_oid, tgdef, dep_im in cur.fetchall():
        if tgdef:
            snap.ddl_exprs.append((f"live-trigger:{rsc}.{rname}.{tgname}", tgdef))
        if (
            rsc == "intake_meta"
            or fn_sc == "intake_meta"
            or int(fn_oid) in bad_proc_oid_set
            or dep_im
            or (
                tgdef
                and _statement_references_intake_meta(
                    tokenize_sql(tgdef),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    default_schema=rsc,
                )
            )
        ):
            snap.intake_meta_triggers.add((rsc, rname, tgname))

    # 4d. Non-`_RETURN` rules on `intake_meta.*` or depending on / referencing `intake_meta`
    cur.execute(
        "SELECT n.nspname, c.relname, rw.rulename, pg_catalog.pg_get_ruledef(rw.oid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend d "
        "           LEFT JOIN pg_catalog.pg_class rc "
        "             ON d.refclassid = 'pg_catalog.pg_class'::regclass AND rc.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rc.relnamespace "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON d.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "             AND d.objid = rw.oid "
        "             AND ("
        "                 rn.nspname = 'intake_meta' "
        "                 OR rpn.nspname = 'intake_meta' "
        "                 OR (d.refclassid = 'pg_catalog.pg_proc'::regclass AND d.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_rewrite rw "
        "JOIN pg_catalog.pg_class c ON c.oid = rw.ev_class "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE rw.rulename <> '_RETURN' "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for rsc, rname, rulename, ruledef, dep_im in cur.fetchall():
        if ruledef:
            snap.ddl_exprs.append((f"live-rule:{rsc}.{rname}.{rulename}", ruledef))
        if (
            rsc == "intake_meta"
            or dep_im
            or (
                ruledef
                and _statement_references_intake_meta(
                    tokenize_sql(ruledef),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    default_schema=rsc,
                )
            )
        ):
            snap.intake_meta_rules.add((rsc, rname, rulename))

    # 5. Live table defaults/generated columns, table CHECK/EXCLUDE constraints,
    #    domain defaults/CHECKs, and expression/partial indexes — checked for
    #    BOTH `[B-jsonb-ddl]` AND `[D-intake-meta-expr]`.
    cur.execute(
        "SELECT n.nspname, c.relname, a.attname, "
        "       pg_catalog.pg_get_expr(d.adbin, d.adrelid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_class rc "
        "             ON dep.refclassid = 'pg_catalog.pg_class'::regclass AND rc.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rc.relnamespace "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_attrdef'::regclass "
        "             AND dep.objid = d.oid "
        "             AND ("
        "                 rn.nspname = 'intake_meta' "
        "                 OR rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_attrdef d "
        "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_attribute a "
        "  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
        "WHERE c.relkind IN ('r', 'p', 'f') "
        "  AND NOT a.attisdropped "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for sc, tn, cn, expr, dep_im in cur.fetchall():
        if expr:
            snap.ddl_exprs.append((f"live-default:{sc}.{tn}.{cn}", expr))
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-default:{sc}.{tn}.{cn}", expr or ""))

    cur.execute(
        "SELECT n.nspname, c.relname, con.conname, "
        "       pg_catalog.pg_get_constraintdef(con.oid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_constraint'::regclass "
        "             AND dep.objid = con.oid "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE con.contype IN ('c', 'x') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for sc, tn, conname, condef, dep_im in cur.fetchall():
        if condef:
            snap.ddl_exprs.append((f"live-constraint:{sc}.{tn}.{conname}", condef))
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-constraint:{sc}.{tn}.{conname}", condef or ""))

    cur.execute(
        "SELECT n.nspname, t.typname, t.typdefault, "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_type'::regclass "
        "             AND dep.objid = t.oid "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "WHERE t.typtype = 'd' "
        "  AND t.typdefault IS NOT NULL "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for sc, dname, ddef, dep_im in cur.fetchall():
        if ddef:
            snap.ddl_exprs.append((f"live-domain-default:{sc}.{dname}", ddef))
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-domain-default:{sc}.{dname}", ddef or ""))

    cur.execute(
        "SELECT n.nspname, t.typname, con.conname, "
        "       pg_catalog.pg_get_constraintdef(con.oid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_constraint'::regclass "
        "             AND dep.objid = con.oid "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "WHERE con.contype = 'c' "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for sc, dname, conname, condef, dep_im in cur.fetchall():
        if condef:
            snap.ddl_exprs.append((f"live-domain-check:{sc}.{dname}.{conname}", condef))
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-domain-check:{sc}.{dname}.{conname}", condef or ""))

    # Expression & partial indexes (`pg_index`)
    cur.execute(
        "SELECT n.nspname, c.relname, ic.relname, "
        "       pg_catalog.pg_get_indexdef(ix.indexrelid), "
        "       pg_catalog.pg_get_expr(ix.indexprs, ix.indrelid), "
        "       pg_catalog.pg_get_expr(ix.indpred, ix.indrelid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_class'::regclass "
        "             AND dep.objid = ix.indexrelid "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_index ix "
        "JOIN pg_catalog.pg_class c ON c.oid = ix.indrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_class ic ON ic.oid = ix.indexrelid "
        "WHERE (ix.indexprs IS NOT NULL OR ix.indpred IS NOT NULL) "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids,),
    )
    for sc, tn, iname, indexdef, indexprs, indpred, dep_im in cur.fetchall():
        if indexprs:
            snap.ddl_exprs.append((f"live-index-expr:{sc}.{tn}.{iname}", indexprs))
        if indpred:
            snap.ddl_exprs.append((f"live-index-pred:{sc}.{tn}.{iname}", indpred))
        if indexdef and not indexprs and not indpred:
            snap.ddl_exprs.append((f"live-index:{sc}.{tn}.{iname}", indexdef))
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-index:{sc}.{tn}.{iname}", indexdef or ""))

    return snap


class NoPersonLocationInLiveSchema(unittest.TestCase):
    """Live PostgreSQL catalog guard over the fully migrated database."""

    @classmethod
    def setUpClass(cls) -> None:
        import psycopg

        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.conn.close()
        db_util.stop_db()

    def test_live_migrated_catalog_holds_no_person_location(self) -> None:
        try:
            with self.conn.cursor() as cur:
                snap = snapshot_live_catalog(cur)
        finally:
            self.conn.rollback()
        self.assertGreater(
            len(snap.tables), 70,
            "live catalog query saw too few tables — guard would be vacuous",
        )
        self.assertGreater(
            len(snap.views), 5,
            "live catalog query saw too few views — guard would be vacuous",
        )
        self.assertEqual(
            audit_schema(snap), [],
            "live migrated PostgreSQL catalog violates the no-person-location "
            "schema promise (3_Engineering.md §7)",
        )

    def test_live_catalog_guard_actually_fails_on_planted_ddl(self) -> None:
        """Positive-control self-tests against live PostgreSQL inside
        rolled-back savepoints covering every invariant and finding."""
        probes: tuple[tuple[str, tuple[str, ...], str], ...] = (
            (
                "latitude_double_precision",
                ("ALTER TABLE spine.memberships ADD COLUMN latitude double precision",),
                "[B-col-name]",
            ),
            (
                "client_ip_inet",
                ("ALTER TABLE spine.memberships ADD COLUMN client_ip inet",),
                "[A-col-type]",
            ),
            (
                "gps_point",
                ("ALTER TABLE spine.reports ADD COLUMN gps point",),
                "[A-col-type]",
            ),
            (
                "member_locations_table",
                ("CREATE TABLE spine.member_locations (member_ref text, node_id text)",),
                "[C-person-place]",
            ),
            (
                "zero_column_member_locations",
                ("CREATE TABLE spine.member_locations ()",),
                "[B-table-name]",
            ),
            (
                "location_node_id_on_memberships",
                ("ALTER TABLE spine.memberships ADD COLUMN location_node_id text",),
                "[C-person-place]",
            ),
            (
                "underscore_domain_wrapping_point",
                ("CREATE DOMAIN spine._p AS point",),
                "[A-domain]",
            ),
            (
                "range_subtype_inet",
                ("CREATE TYPE spine.ip_span AS RANGE (SUBTYPE = inet)",),
                "[A-range]",
            ),
            (
                "domain_default_and_check_jsonb",
                (
                    "CREATE DOMAIN spine.d_meta AS jsonb "
                    "DEFAULT '{\"latitude\": 0.0}'::jsonb "
                    "CHECK (VALUE ?| ARRAY['longitude'::text])",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "table_check_array_exists_any",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_arr "
                    "CHECK (provenance ?| ARRAY['latitude'::text, 'longitude'::text])",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "intake_meta_view",
                (
                    "CREATE VIEW spine.dedup_dashboard AS "
                    "SELECT * FROM intake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant()",
                ),
                "[D-intake-meta-view]",
            ),
            (
                "intake_meta_function_and_view",
                (
                    "CREATE FUNCTION spine.peek_meta() RETURNS SETOF intake_meta.report_meta "
                    "LANGUAGE sql AS $$ SELECT * FROM intake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant() $$",
                    "CREATE VIEW spine.v_peek AS SELECT * FROM spine.peek_meta()",
                ),
                "[D-intake-meta-view]",
            ),
            (
                "intake_meta_plpgsql_execute_var",
                (
                    "CREATE FUNCTION spine.var_peek() RETURNS TABLE (device_meta jsonb) "
                    "LANGUAGE plpgsql AS $$ "
                    "DECLARE q text := 'SELECT device_meta FROM intake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant()'; "
                    "BEGIN RETURN QUERY EXECUTE q; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "dynamic_execute_in_do_block",
                (
                    "DO $$ BEGIN EXECUTE "
                    "'ALTER TABLE spine.operators ADD COLUMN ' || "
                    "quote_ident('Last_Seen_Location') || ' text'; END $$",
                ),
                "[B-col-name]",
            ),
            # ── Side-Kick R1 [P0-4]: unescaped LIKE `_` wildcard bypass (`pgxtemp`) ──
            (
                "pgxtemp_schema_not_like_wildcard",
                (
                    "CREATE SCHEMA pgxtemp",
                    "CREATE TABLE pgxtemp.member_locations ("
                    "member_ref text, latitude double precision, gps point)",
                ),
                "[A-col-type]",
            ),
            # ── Side-Kick R1 [P1-2]: forbidden schema name ──
            (
                "forbidden_schema_name",
                (
                    "CREATE SCHEMA member_locations",
                    "CREATE TABLE member_locations.entries (id uuid)",
                ),
                "[B-schema-name]",
            ),
            # ── Side-Kick R1 [P0-1]: all 5 intake_meta sequestration DDL surfaces ──
            (
                "intake_meta_begin_atomic_function",
                (
                    "CREATE FUNCTION spine.peek_atomic() RETURNS jsonb LANGUAGE sql "
                    "BEGIN ATOMIC "
                    "SELECT device_meta FROM intake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "END",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "intake_meta_aggregate",
                (
                    "CREATE FUNCTION intake_meta.acc(jsonb, jsonb) RETURNS jsonb "
                    "LANGUAGE sql AS $$ SELECT $2 $$",
                    "CREATE AGGREGATE spine.meta_agg(jsonb) ("
                    "SFUNC = intake_meta.acc, STYPE = jsonb)",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "intake_meta_trigger",
                (
                    "CREATE FUNCTION spine.copy_out() RETURNS trigger LANGUAGE plpgsql "
                    "AS $$ BEGIN RETURN NEW; END $$",
                    "CREATE TRIGGER exfil_meta AFTER INSERT ON intake_meta.report_meta "
                    "FOR EACH ROW EXECUTE FUNCTION spine.copy_out()",
                ),
                "[D-intake-meta-trigger]",
            ),
            (
                "intake_meta_rule",
                (
                    "CREATE OR REPLACE RULE exfil_rule AS ON INSERT TO intake_meta.report_meta "
                    "DO ALSO NOTHING",
                ),
                "[D-intake-meta-rule]",
            ),
            (
                "intake_meta_column_default",
                (
                    "CREATE FUNCTION intake_meta.last_meta() RETURNS jsonb LANGUAGE sql "
                    "AS $$ SELECT '{}'::jsonb $$",
                    "ALTER TABLE spine.reports ADD COLUMN leaked jsonb "
                    "DEFAULT intake_meta.last_meta()",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "intake_meta_generated_column",
                (
                    "CREATE FUNCTION intake_meta.tag_meta(uuid) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT 'x' $$",
                    "ALTER TABLE spine.reports ADD COLUMN gen_leak text "
                    "GENERATED ALWAYS AS (intake_meta.tag_meta(report_id)) STORED",
                ),
                "[D-intake-meta-expr]",
            ),
            # ── Side-Kick R1 [P0-2]: composite & table row-type place columns on person table ──
            (
                "composite_place_on_person_table",
                (
                    "CREATE TYPE spine.spot_info AS (building_id text, room_number text)",
                    "ALTER TABLE spine.operators ADD COLUMN spot spine.spot_info",
                ),
                "[C-person-place]",
            ),
            (
                "rowtype_place_on_person_table",
                (
                    "ALTER TABLE spine.operators ADD COLUMN spot spine.graph_nodes",
                ),
                "[C-person-place]",
            ),
            # ── Side-Kick R1 [P0-3]: all 6 PG18 JSONB & DDL surfaces ──
            (
                "jsonb_subscript_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_sub "
                    "CHECK (provenance['latitude'] IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "json_array_literal_default",
                (
                    "ALTER TABLE spine.reports ADD COLUMN hist jsonb "
                    "DEFAULT '[{\"latitude\": 0.0, \"longitude\": 0.0}]'::jsonb",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "sqljson_exists_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_je "
                    "CHECK (JSON_EXISTS(provenance, '$.gps.latitude'))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "sqljson_object_default",
                (
                    "ALTER TABLE spine.reports ADD COLUMN meta_obj jsonb "
                    "DEFAULT JSON_OBJECT('latitude': 0.0 RETURNING jsonb)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "jsonb_object_and_tz_and_paren",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_tz_paren "
                    "CHECK (jsonb_path_exists_tz(provenance, '$.gps.latitude') "
                    "OR jsonb_exists(provenance, ('longitude'::text)))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "matview_innocuous_alias_jsonb",
                (
                    "CREATE MATERIALIZED VIEW spine.mv_metric AS "
                    "SELECT card_id, provenance->>'latitude' AS metric_a "
                    "FROM spine.reports WHERE tenant_id = spine.current_tenant() "
                    "WITH NO DATA",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "expression_index_jsonb",
                (
                    "CREATE INDEX idx_expr_lat ON spine.reports ((provenance->>'latitude'))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "partial_index_jsonb",
                (
                    "CREATE INDEX idx_part_ip ON spine.reports (card_id) "
                    "WHERE provenance ? 'client_ip'",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "exclude_constraint_jsonb",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ex_lat "
                    "EXCLUDE USING btree ((provenance->>'latitude') WITH =)",
                ),
                "[B-jsonb-ddl]",
            ),
            # ── Attacker R2 S2-FINDING-1: CREATE TRIGGER ... WHEN (...) ──
            (
                "trigger_when_intake_meta_call",
                (
                    "CREATE FUNCTION intake_meta.chk(uuid) RETURNS boolean "
                    "LANGUAGE sql AS $$ SELECT true $$",
                    "CREATE FUNCTION spine.noop_trg() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$",
                    "CREATE TRIGGER sneaky_when BEFORE INSERT ON spine.reports "
                    "FOR EACH ROW WHEN (intake_meta.chk(NEW.report_id)) "
                    "EXECUTE FUNCTION spine.noop_trg()",
                ),
                "[D-intake-meta-trigger]",
            ),
            (
                "trigger_when_jsonb_key",
                (
                    "CREATE FUNCTION spine.noop_trg() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$",
                    "CREATE TRIGGER sneaky_json BEFORE INSERT ON spine.reports "
                    "FOR EACH ROW WHEN (NEW.provenance->>'latitude' IS NOT NULL) "
                    "EXECUTE FUNCTION spine.noop_trg()",
                ),
                "[B-jsonb-ddl]",
            ),
        )
        try:
            with self.conn.cursor() as cur:
                for name, ddls, expected_tag in probes:
                    with self.subTest(probe=name):
                        cur.execute("SAVEPOINT loc_probe")
                        try:
                            for stmt in ddls:
                                cur.execute(stmt)
                            hits = audit_schema(snapshot_live_catalog(cur))
                            self.assertTrue(
                                any(expected_tag in h for h in hits),
                                f"live catalog guard missed {name!r} (expected "
                                f"{expected_tag}, got {hits})",
                            )
                        finally:
                            cur.execute("ROLLBACK TO SAVEPOINT loc_probe")
                            cur.execute("RELEASE SAVEPOINT loc_probe")
        finally:
            self.conn.rollback()


if __name__ == "__main__":
    unittest.main()
