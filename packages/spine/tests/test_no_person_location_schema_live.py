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
    ALLOWED_DYNAMIC_EXECUTE_LIVE_PIN,
    FORBIDDEN_TYPES,
    SchemaSnapshot,
    _audit_function_body_dynamic_execute,
    _body_is_dynamic_jsonb_key_accessor,
    _body_mutates_new_row,
    _collect_called_routines,
    _collect_operator_and_cast_routines,
    _collect_query_source_relations,
    _collect_query_write_targets,
    _format_qual_type_ref,
    _parse_routine_args_and_return,
    _parse_set_search_path,
    _routine_signature_type_names,
    _statement_references_intake_meta,
    _type_contains_json_or_hstore,
    audit_schema,
    canonical_body_sha256,
    normalize_type_name,
    tokenize_sql,
)


def _proconfig_search_path(proconfig: list[str] | None) -> list[str] | None:
    """Parse `search_path=...` from `pg_proc.proconfig` (if set), preserving
    exact quoted schema identifiers ([P1-2 L2-1]). Returns None when the
    routine does not pin `search_path`."""
    if not proconfig:
        return None
    for item in proconfig:
        k, sep, v = item.partition("=")
        if sep and k.strip().lower() == "search_path":
            parsed = _parse_set_search_path(tokenize_sql(f"SET search_path = {v}"))
            return parsed if parsed is not None else ["public"]
    return None


def _proconfig_mentions_intake_meta(proconfig: list[str] | None) -> bool:
    sp = _proconfig_search_path(proconfig)
    if sp is not None and any(s.lower() == "intake_meta" for s in sp):
        return True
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
        snap.schemas.add(nspname)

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
        "           WHEN elem.oid IS NOT NULL THEN en.nspname "
        "           WHEN t.oid IS NOT NULL THEN tn.nspname "
        "           ELSE NULL "
        "       END, "
        "       CASE "
        "           WHEN elem.oid IS NOT NULL THEN elem.typname "
        "           WHEN t.oid IS NOT NULL THEN t.typname "
        "           ELSE NULL "
        "       END, "
        "       ofn.nspname, "
        "       oft.typname "
        "FROM pg_catalog.pg_class c "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "LEFT JOIN pg_catalog.pg_type oft ON oft.oid = c.reloftype "
        "LEFT JOIN pg_catalog.pg_namespace ofn ON ofn.oid = oft.typnamespace "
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
    for (
        schema,
        relname,
        relkind,
        attname,
        formatted_type,
        typname,
        qual_sc,
        qual_tn,
        of_schema,
        of_type,
    ) in cur.fetchall():
        target = snap.views if relkind in ("v", "m") else snap.tables
        col_map = target.setdefault((schema, relname), {})
        if of_schema == "intake_meta" and schema != "intake_meta" and of_type:
            snap.intake_meta_table_types.add(
                (schema, relname, f"OF {of_schema}.{of_type}")
            )
        if attname is not None:
            if typname and normalize_type_name(typname) in FORBIDDEN_TYPES:
                chosen_type = typname
            elif qual_sc and qual_tn and qual_sc != "pg_catalog":
                chosen_type = _format_qual_type_ref(qual_sc, qual_tn)
            else:
                chosen_type = formatted_type or ""
            col_map[attname] = chosen_type

    # 2b. Table inheritance / partitioning (`pg_inherits`): populate ALL
    #     non-system parent edges (for transitive FK+INHERITS audit — [P0-4])
    #     AND flag ANY edge crossing the `intake_meta` wall in EITHER direction
    #     (`spine` child of `intake_meta` OR `intake_meta` child of `spine` — [P0-3]).
    cur.execute(
        "SELECT cn.nspname, cc.relname, pn.nspname, pc.relname "
        "FROM pg_catalog.pg_inherits inh "
        "JOIN pg_catalog.pg_class cc ON cc.oid = inh.inhrelid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = cc.relnamespace "
        "JOIN pg_catalog.pg_class pc ON pc.oid = inh.inhparent "
        "JOIN pg_catalog.pg_namespace pn ON pn.oid = pc.relnamespace "
        "WHERE cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)' "
        "  AND pn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND pn.nspname !~ '^pg_(toast|temp)'"
    )
    for csc, ctbl, psc, ptbl in cur.fetchall():
        snap._table_parents.setdefault((csc, ctbl), set()).add((psc, ptbl))
        if (csc == "intake_meta") != (psc == "intake_meta"):
            snap.intake_meta_table_types.add(
                (csc, ctbl, f"INHERITS/PARTITION OF {psc}.{ptbl}")
            )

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
    #    Resolves array element types via `belem.typarray = bt.oid` /
    #    `relem.typarray = rt.oid` so 63-byte composite type arrays inside
    #    DOMAIN/RANGE never truncate to PG's internal `_<62>` array name ([P1-2 L2-3]).
    cur.execute(
        "SELECT n.nspname, t.typname, t.typtype::text, t.typrelid, "
        "       CASE "
        "           WHEN t.typbasetype <> 0 THEN "
        "               CASE WHEN belem.oid IS NOT NULL AND ben.nspname <> 'pg_catalog' THEN ben.nspname "
        "                    WHEN bn.nspname <> 'pg_catalog' THEN bn.nspname "
        "                    ELSE NULL END "
        "           WHEN r.rngsubtype IS NOT NULL THEN "
        "               CASE WHEN relem.oid IS NOT NULL AND ren.nspname <> 'pg_catalog' THEN ren.nspname "
        "                    WHEN rn.nspname <> 'pg_catalog' THEN rn.nspname "
        "                    ELSE NULL END "
        "           ELSE NULL "
        "       END, "
        "       CASE "
        "           WHEN t.typbasetype <> 0 THEN "
        "               CASE WHEN belem.oid IS NOT NULL AND ben.nspname <> 'pg_catalog' THEN belem.typname "
        "                    WHEN bn.nspname <> 'pg_catalog' THEN bt.typname "
        "                    ELSE NULL END "
        "           WHEN r.rngsubtype IS NOT NULL THEN "
        "               CASE WHEN relem.oid IS NOT NULL AND ren.nspname <> 'pg_catalog' THEN relem.typname "
        "                    WHEN rn.nspname <> 'pg_catalog' THEN rt.typname "
        "                    ELSE NULL END "
        "           ELSE NULL "
        "       END, "
        "       CASE "
        "           WHEN t.typbasetype <> 0 THEN pg_catalog.format_type(t.typbasetype, t.typtypmod) "
        "           WHEN r.rngsubtype IS NOT NULL THEN pg_catalog.format_type(r.rngsubtype, -1) "
        "           ELSE NULL "
        "       END "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "LEFT JOIN pg_catalog.pg_type bt ON bt.oid = t.typbasetype "
        "LEFT JOIN pg_catalog.pg_namespace bn ON bn.oid = bt.typnamespace "
        "LEFT JOIN pg_catalog.pg_type belem ON belem.typarray = bt.oid "
        "LEFT JOIN pg_catalog.pg_namespace ben ON ben.oid = belem.typnamespace "
        "LEFT JOIN pg_catalog.pg_range r "
        "  ON r.rngtypid = t.oid OR r.rngmultitypid = t.oid "
        "LEFT JOIN pg_catalog.pg_type rt ON rt.oid = r.rngsubtype "
        "LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rt.typnamespace "
        "LEFT JOIN pg_catalog.pg_type relem ON relem.typarray = rt.oid "
        "LEFT JOIN pg_catalog.pg_namespace ren ON ren.oid = relem.typnamespace "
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
    for schema, typname, typtype, typrelid, base_sc, base_tn, base_fmt in custom_rows:
        base_type = (
            _format_qual_type_ref(base_sc, base_tn)
            if (base_sc and base_tn)
            else base_fmt
        )
        attrs: dict[str, str] = {}
        if typtype == "c" and typrelid:
            cur.execute(
                "SELECT a.attname, "
                "       pg_catalog.format_type(a.atttypid, a.atttypmod), "
                "       t.typname, "
                "       CASE WHEN elem.oid IS NOT NULL THEN en.nspname ELSE tn.nspname END, "
                "       CASE WHEN elem.oid IS NOT NULL THEN elem.typname ELSE t.typname END "
                "FROM pg_catalog.pg_attribute a "
                "JOIN pg_catalog.pg_type t ON t.oid = a.atttypid "
                "JOIN pg_catalog.pg_namespace tn ON tn.oid = t.typnamespace "
                "LEFT JOIN pg_catalog.pg_type elem ON elem.typarray = t.oid "
                "LEFT JOIN pg_catalog.pg_namespace en ON en.oid = elem.typnamespace "
                "WHERE a.attrelid = %s AND a.attnum > 0 AND NOT a.attisdropped "
                "ORDER BY a.attnum",
                (typrelid,),
            )
            for aname, formatted_atype, atypname, aqual_sc, aqual_tn in cur.fetchall():
                if atypname and normalize_type_name(atypname) in FORBIDDEN_TYPES:
                    attrs[aname] = atypname
                elif aqual_sc and aqual_tn and aqual_sc != "pg_catalog":
                    attrs[aname] = _format_qual_type_ref(aqual_sc, aqual_tn)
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
        "  SELECT d.objid, fn_oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "  CROSS JOIN LATERAL ("
        "      VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
        "  ) AS v(fn_oid) "
        "  WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "    AND fn_oid <> 0::oid "
        "  UNION "
        "  SELECT d.objid, ca.castfunc::oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
        "  WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
        "    AND ca.castfunc <> 0::oid "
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
        "  SELECT d.objid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "  JOIN pg_catalog.pg_namespace opn ON opn.oid = op.oprnamespace "
        "  WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "    AND opn.nspname = 'intake_meta' "
        "  UNION "
        "  SELECT e.src_oid "
        "  FROM proc_edges e "
        "  JOIN im_procs ip ON ip.oid = e.dst_oid"
        ") "
        "SELECT DISTINCT oid FROM im_procs"
    )
    dep_im_oids: set[int] = {int(row[0]) for row in cur.fetchall()}

    # Collect proc->proc edges (pg_depend + pg_aggregate) with callee names
    # AND proc->class edges so BOTH intake_meta taint AND person+place relation
    # sets propagate transitively across routines, aggregates, and views.
    cur.execute(
        "SELECT src_oid, dst_oid, dn.nspname, dp.proname "
        "FROM ("
        "    SELECT d.objid AS src_oid, d.refobjid AS dst_oid "
        "    FROM pg_catalog.pg_depend d "
        "    WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    UNION "
        "    SELECT d.objid AS src_oid, fn_oid AS dst_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "    CROSS JOIN LATERAL ("
        "        VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
        "    ) AS v(fn_oid) "
        "    WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "      AND fn_oid <> 0::oid "
        "    UNION "
        "    SELECT d.objid AS src_oid, ca.castfunc::oid AS dst_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
        "    WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
        "      AND ca.castfunc <> 0::oid "
        "    UNION "
        "    SELECT a.aggfnoid::oid AS src_oid, fn_oid AS dst_oid "
        "    FROM pg_catalog.pg_aggregate a "
        "    CROSS JOIN LATERAL ("
        "        VALUES (a.aggtransfn::oid), (a.aggfinalfn::oid), (a.aggcombinefn::oid), "
        "               (a.aggserialfn::oid), (a.aggdeserialfn::oid), "
        "               (a.aggmtransfn::oid), (a.aggminvtransfn::oid), (a.aggmfinalfn::oid)"
        "    ) AS v(fn_oid) "
        "    WHERE fn_oid <> 0::oid"
        ") edges "
        "JOIN pg_catalog.pg_proc dp ON dp.oid = edges.dst_oid "
        "JOIN pg_catalog.pg_namespace dn ON dn.oid = dp.pronamespace"
    )
    proc_edges: dict[int, set[int]] = {}
    proc_callee_names: dict[int, set[tuple[str, str]]] = {}
    for src_oid, dst_oid, dst_sc, dst_name in cur.fetchall():
        src_i = int(src_oid)
        proc_edges.setdefault(src_i, set()).add(int(dst_oid))
        if dst_sc not in ("pg_catalog", "information_schema"):
            proc_callee_names.setdefault(src_i, set()).add((dst_sc, dst_name))

    cur.execute(
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_depend d "
        "JOIN pg_catalog.pg_class c ON c.oid = d.refobjid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "  AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)' "
        "UNION "
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_depend d "
        "JOIN pg_catalog.pg_type t ON t.oid = d.refobjid "
        "JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "  AND d.refclassid = 'pg_catalog.pg_type'::regclass "
        "  AND t.typrelid <> 0 "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)'"
    )
    proc_rel_deps: dict[int, set[tuple[str, str]]] = {}
    for poid, rel_sc, rel_name in cur.fetchall():
        proc_rel_deps.setdefault(int(poid), set()).add((rel_sc, rel_name))

    cur.execute(
        "SELECT p.oid, n.nspname, p.proname, p.prokind::text, l.lanname, p.prosrc, "
        "       CASE WHEN p.prokind = 'a' THEN NULL "
        "            ELSE pg_catalog.pg_get_functiondef(p.oid) END, "
        "       pg_catalog.pg_get_function_result(p.oid), "
        "       pg_catalog.pg_get_function_arguments(p.oid), "
        "       pg_catalog.pg_get_function_identity_arguments(p.oid), "
        "       CASE WHEN p.prorettype <> 0 "
        "            THEN pg_catalog.format_type(p.prorettype, -1) "
        "            ELSE '' END, "
        "       p.proconfig, "
        "       agg.agginitval, "
        "       agg.aggminitval, "
        "       CASE WHEN agg.aggtranstype IS NOT NULL AND agg.aggtranstype <> 0::oid THEN "
        "            CASE WHEN stelem.oid IS NOT NULL AND sten.nspname <> 'pg_catalog' THEN sten.nspname "
        "                 WHEN stn.nspname <> 'pg_catalog' THEN stn.nspname ELSE NULL END "
        "            ELSE NULL END, "
        "       CASE WHEN agg.aggtranstype IS NOT NULL AND agg.aggtranstype <> 0::oid THEN "
        "            CASE WHEN stelem.oid IS NOT NULL AND sten.nspname <> 'pg_catalog' THEN stelem.typname "
        "                 WHEN stn.nspname <> 'pg_catalog' THEN st.typname ELSE NULL END "
        "            ELSE NULL END, "
        "       CASE WHEN agg.aggtranstype IS NOT NULL AND agg.aggtranstype <> 0::oid "
        "            THEN pg_catalog.format_type(agg.aggtranstype, -1) ELSE NULL END, "
        "       CASE WHEN agg.aggmtranstype IS NOT NULL AND agg.aggmtranstype <> 0::oid THEN "
        "            CASE WHEN mstelem.oid IS NOT NULL AND msten.nspname <> 'pg_catalog' THEN msten.nspname "
        "                 WHEN mstn.nspname <> 'pg_catalog' THEN mstn.nspname ELSE NULL END "
        "            ELSE NULL END, "
        "       CASE WHEN agg.aggmtranstype IS NOT NULL AND agg.aggmtranstype <> 0::oid THEN "
        "            CASE WHEN mstelem.oid IS NOT NULL AND msten.nspname <> 'pg_catalog' THEN mstelem.typname "
        "                 WHEN mstn.nspname <> 'pg_catalog' THEN mst.typname ELSE NULL END "
        "            ELSE NULL END, "
        "       CASE WHEN agg.aggmtranstype IS NOT NULL AND agg.aggmtranstype <> 0::oid "
        "            THEN pg_catalog.format_type(agg.aggmtranstype, -1) ELSE NULL END "
        "FROM pg_catalog.pg_proc p "
        "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
        "JOIN pg_catalog.pg_language l ON l.oid = p.prolang "
        "LEFT JOIN pg_catalog.pg_aggregate agg ON agg.aggfnoid = p.oid "
        "LEFT JOIN pg_catalog.pg_type st ON st.oid = agg.aggtranstype AND agg.aggtranstype <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace stn ON stn.oid = st.typnamespace "
        "LEFT JOIN pg_catalog.pg_type stelem ON stelem.typarray = st.oid "
        "LEFT JOIN pg_catalog.pg_namespace sten ON sten.oid = stelem.typnamespace "
        "LEFT JOIN pg_catalog.pg_type mst ON mst.oid = agg.aggmtranstype AND agg.aggmtranstype <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace mstn ON mstn.oid = mst.typnamespace "
        "LEFT JOIN pg_catalog.pg_type mstelem ON mstelem.typarray = mst.oid "
        "LEFT JOIN pg_catalog.pg_namespace msten ON msten.oid = mstelem.typnamespace "
        "WHERE p.prokind IN ('f', 'p', 'a', 'w') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)' "
        "ORDER BY n.nspname, p.proname"
    )
    proc_rows = cur.fetchall()

    from psycopg.types.numeric import Oid

    # Pre-seed `intake_meta`-owned operator symbols BEFORE routine scanning so
    # PL/pgSQL bodies invoking unqualified `intake_meta` operators via
    # `search_path` are caught in the initial & fixed-point taint loops ([P0-5]).
    cur.execute(
        "SELECT DISTINCT o.oprname "
        "FROM pg_catalog.pg_operator o "
        "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
        "WHERE n.nspname = 'intake_meta'"
    )
    for (im_oprname,) in cur.fetchall():
        if im_oprname:
            snap.intake_meta_owned_operators.add(im_oprname)

    prokind_names = {"f": "function", "p": "procedure", "a": "aggregate", "w": "window"}
    bad_proc_oid_set: set[int] = set()
    proc_meta: list[
        tuple[int, str, str, tuple[str, str, str], bool, bool, list[tuple[str, str]], list[tuple[str, str]]]
    ] = []
    all_routine_op_cast_meta: list[
        tuple[
            tuple[str, str, str],
            list[str],
            list[list[tuple[str, str]]],
            list[tuple[str, str]],
            list[tuple[str, str]],
            str,
        ]
    ] = []
    for (
        poid,
        fschema,
        fname,
        prokind,
        lanname,
        prosrc,
        funcdef,
        fresult,
        fargs,
        fident_args,
        rettype_fmt,
        proconfig,
        agginitval,
        aggminitval,
        stype_sc,
        stype_tn,
        stype_fmt,
        mstype_sc,
        mstype_tn,
        mstype_fmt,
    ) in proc_rows:
        poid_int = int(poid)
        proconfig_sp = _proconfig_search_path(proconfig)
        im_in_sp = _proconfig_mentions_intake_meta(proconfig)
        sp_pinned = proconfig_sp is not None and not im_in_sp
        eff_sp = proconfig_sp if proconfig_sp is not None else [fschema, "public"]
        routine_lang = (lanname or "").lower()

        arg_tokens = tokenize_sql(fargs or "")
        res_tokens = tokenize_sql(fresult or "")
        sig_tokens = res_tokens + arg_tokens
        raw_src = (prosrc or "") if prokind != "a" else ""
        src_tokens = tokenize_sql(raw_src) if raw_src else []
        def_tokens = tokenize_sql(funcdef or "") if funcdef else []

        # Populate unified `snap.routines` for ALL 4 invariants (A, B, C, D)
        r_params, r_out_cols, r_ret_type, r_defaults = _parse_routine_args_and_return(
            arg_tokens, res_tokens
        )
        for pdef in r_defaults:
            snap.add_ddl_expr(
                f"live-func-default:{fschema}.{fname}",
                pdef,
                fschema,
                routine=(fschema, fname),
            )
        if raw_src.strip():
            snap.add_ddl_expr(
                f"live-func-body:{fschema}.{fname}",
                raw_src,
                fschema,
                routine=(fschema, fname),
            )
        elif funcdef and prokind != "a":
            snap.add_ddl_expr(
                f"live-func-body:{fschema}.{fname}",
                funcdef,
                fschema,
                routine=(fschema, fname),
            )

        # Exact signature + return type + canonical body SHA-256 pin for the ONLY
        # lawful dynamic EXECUTE routine (`spine.harden_graph_ri() RETURNS void`).
        # Audited across ALL schemas INCLUDING `intake_meta` ([P0-4c], [P0-3]).
        is_pinned_harden_ri = (
            (
                fschema,
                fname,
                (fident_args or "").strip(),
                (rettype_fmt or "").strip().lower(),
                canonical_body_sha256(raw_src),
            )
            == ALLOWED_DYNAMIC_EXECUTE_LIVE_PIN
        )
        static_exec_payloads: list[str] = []
        if src_tokens:
            _audit_function_body_dynamic_execute(
                src_tokens,
                base_source="live-catalog",
                fsc=fschema,
                fname=fname,
                snap=snap,
                allow_dynamic=is_pinned_harden_ri,
                static_exec_payloads=static_exec_payloads,
                routine_lang=routine_lang,
            )
        elif def_tokens and prokind != "a" and routine_lang in ("sql", "plpgsql"):
            # PG14+ `BEGIN ATOMIC` SQL functions have empty `prosrc`; audit body after `BEGIN ATOMIC` / `RETURN`
            atomic_body: list[tuple[str, str]] = []
            for d_idx in range(len(def_tokens)):
                du = def_tokens[d_idx][1].upper() if def_tokens[d_idx][0] == "ident" else ""
                if du == "BEGIN" and d_idx + 1 < len(def_tokens) and def_tokens[d_idx + 1][0] == "ident" and def_tokens[d_idx + 1][1].upper() == "ATOMIC":
                    atomic_body = def_tokens[d_idx + 2:]
                    break
                if du == "RETURN" and d_idx > 0:
                    atomic_body = def_tokens[d_idx:]
                    break
            if atomic_body:
                _audit_function_body_dynamic_execute(
                    atomic_body,
                    base_source="live-catalog",
                    fsc=fschema,
                    fname=fname,
                    snap=snap,
                    allow_dynamic=is_pinned_harden_ri,
                    static_exec_payloads=static_exec_payloads,
                    routine_lang=routine_lang,
                )

        r_sources: set[tuple[str, str]] = set(proc_rel_deps.get(poid_int, set()))
        r_writes: set[tuple[str, str]] = set()
        r_calls: set[tuple[str, str]] = set(proc_callee_names.get(poid_int, set()))
        body_token_streams: list[list[tuple[str, str]]] = []
        if src_tokens:
            body_token_streams.append(src_tokens)
        elif def_tokens and prokind != "a":
            body_token_streams.append(def_tokens)
        for spayload in static_exec_payloads:
            body_token_streams.append(tokenize_sql(spayload))

        has_json_param = any(
            _type_contains_json_or_hstore(pt, fschema, snap)
            for _, pt in r_params
        )
        is_trigger_fn = (rettype_fmt or "").strip().lower() == "trigger"
        is_jsonb_accessor = False
        mutates_new = False
        for btoks in body_token_streams:
            r_sources.update(
                _collect_query_source_relations(
                    btoks,
                    snap=snap,
                    search_path=eff_sp,
                    unpinned_search_path=(not sp_pinned),
                )
            )
            r_writes.update(
                _collect_query_write_targets(
                    btoks,
                    snap=snap,
                    search_path=eff_sp,
                    unpinned_search_path=(not sp_pinned),
                )
            )
            if not mutates_new and _body_mutates_new_row(btoks, is_trigger=is_trigger_fn):
                mutates_new = True
            r_calls.update(_collect_called_routines(btoks))
            if not is_jsonb_accessor and _body_is_dynamic_jsonb_key_accessor(
                btoks, has_json_param=has_json_param
            ):
                is_jsonb_accessor = True

        initconds = [v for v in (agginitval, aggminitval) if v is not None]
        state_types: list[str] = []
        for s_sc, s_tn, s_fmt in ((stype_sc, stype_tn, stype_fmt), (mstype_sc, mstype_tn, mstype_fmt)):
            if s_sc and s_tn:
                state_types.append(_format_qual_type_ref(s_sc, s_tn))
            elif s_fmt:
                state_types.append(s_fmt)
        rkey = (fschema, fname, f"({fident_args or ''})")
        snap.routines[rkey] = {
            "kind": prokind_names.get(prokind, "function"),
            "params": r_params,
            "out_cols": r_out_cols,
            "return_type": r_ret_type,
            "state_types": state_types,
            "source_relations": r_sources,
            "write_targets": r_writes,
            "mutates_new": mutates_new,
            "called_routines": r_calls,
            "initconds": initconds,
            "is_jsonb_accessor": is_jsonb_accessor,
        }
        all_routine_op_cast_meta.append(
            (rkey, eff_sp, body_token_streams, r_params, r_out_cols, r_ret_type)
        )

        if fschema == "intake_meta":
            continue

        proc_meta.append((poid_int, fschema, fname, rkey, im_in_sp, sp_pinned, src_tokens, def_tokens))
        if (
            poid_int in dep_im_oids
            or _statement_references_intake_meta(sig_tokens)
            or _statement_references_intake_meta(
                src_tokens,
                intake_meta_tables=im_tables,
                intake_meta_in_search_path=im_in_sp,
                intake_meta_owned_functions=snap.intake_meta_owned_functions,
                intake_meta_owned_operators=snap.intake_meta_owned_operators,
                scan_string_literals=True,
                search_path_pinned=sp_pinned,
            )
            or (
                def_tokens
                and _statement_references_intake_meta(
                    def_tokens,
                    intake_meta_tables=im_tables,
                    intake_meta_in_search_path=im_in_sp,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    scan_string_literals=True,
                    search_path_pinned=sp_pinned,
                )
            )
        ):
            snap.intake_meta_functions.add((fschema, fname))
            bad_proc_oid_set.add(poid_int)

    # Fixed-point propagation across proc_edges and textual calls
    changed = True
    while changed:
        changed = False
        for poid_int, fschema, fname, _rkey, im_in_sp, sp_pinned, src_tokens, def_tokens in proc_meta:
            if poid_int in bad_proc_oid_set:
                continue
            if (proc_edges.get(poid_int, set()) & bad_proc_oid_set) or (
                _statement_references_intake_meta(
                    src_tokens,
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_in_search_path=im_in_sp,
                    default_schema=fschema,
                    scan_string_literals=True,
                    search_path_pinned=sp_pinned,
                )
                or (
                    def_tokens
                    and _statement_references_intake_meta(
                        def_tokens,
                        intake_meta_functions=snap.intake_meta_functions,
                        intake_meta_owned_functions=snap.intake_meta_owned_functions,
                        intake_meta_owned_operators=snap.intake_meta_owned_operators,
                        intake_meta_in_search_path=im_in_sp,
                        default_schema=fschema,
                        scan_string_literals=True,
                        search_path_pinned=sp_pinned,
                    )
                )
            ):
                snap.intake_meta_functions.add((fschema, fname))
                bad_proc_oid_set.add(poid_int)
                changed = True

    bad_proc_oids: list[Oid] = [Oid(oid) for oid in sorted(bad_proc_oid_set)]

    # 4a-op. Non-system operators bridging `intake_meta` AND operator->routine
    #        mapping (`pg_operator`: checks `oprcode`, `oprrest`, `oprjoin`,
    #        `oprcom`, `oprnegate`, and operand/result types — [P0-5b], [P0-6a],
    #        [P1-2 L2-2], [P1 L2-2]).
    cur.execute(
        "SELECT o.oid, n.nspname, o.oprname, "
        "       o.oprcode::oid, fn.nspname, p.proname, "
        "       o.oprrest::oid, prn.nspname, pr.proname, "
        "       o.oprjoin::oid, pjn.nspname, pj.proname, "
        "       ltn.nspname, rtn.nspname, resn.nspname, "
        "       o.oprcom::oid, comn.nspname, "
        "       o.oprnegate::oid, negn.nspname "
        "FROM pg_catalog.pg_operator o "
        "JOIN pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
        "LEFT JOIN pg_catalog.pg_proc p ON p.oid = o.oprcode "
        "LEFT JOIN pg_catalog.pg_namespace fn ON fn.oid = p.pronamespace "
        "LEFT JOIN pg_catalog.pg_proc pr ON pr.oid = o.oprrest "
        "LEFT JOIN pg_catalog.pg_namespace prn ON prn.oid = pr.pronamespace "
        "LEFT JOIN pg_catalog.pg_proc pj ON pj.oid = o.oprjoin "
        "LEFT JOIN pg_catalog.pg_namespace pjn ON pjn.oid = pj.pronamespace "
        "LEFT JOIN pg_catalog.pg_type lt ON lt.oid = o.oprleft "
        "LEFT JOIN pg_catalog.pg_namespace ltn ON ltn.oid = lt.typnamespace "
        "LEFT JOIN pg_catalog.pg_type rt ON rt.oid = o.oprright "
        "LEFT JOIN pg_catalog.pg_namespace rtn ON rtn.oid = rt.typnamespace "
        "LEFT JOIN pg_catalog.pg_type rest ON rest.oid = o.oprresult "
        "LEFT JOIN pg_catalog.pg_namespace resn ON resn.oid = rest.typnamespace "
        "LEFT JOIN pg_catalog.pg_operator ocom ON ocom.oid = o.oprcom AND o.oprcom <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace comn ON comn.oid = ocom.oprnamespace "
        "LEFT JOIN pg_catalog.pg_operator oneg ON oneg.oid = o.oprnegate AND o.oprnegate <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace negn ON negn.oid = oneg.oprnamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'"
    )
    op_rows = cur.fetchall()
    bad_oper_oid_set: set[int] = set()
    for (
        ooid,
        op_sc,
        oprname,
        oprcode,
        fn_sc,
        fn_name,
        oprrest,
        rest_sc,
        rest_name,
        oprjoin,
        join_sc,
        join_name,
        ltn,
        rtn,
        resn,
        oprcom,
        com_sc,
        oprnegate,
        neg_sc,
    ) in op_rows:
        ooid_int = int(ooid)
        if oprname:
            for bsc, bnm in ((fn_sc, fn_name), (rest_sc, rest_name), (join_sc, join_name)):
                if bsc and bnm and bsc not in ("pg_catalog", "information_schema"):
                    snap.operator_funcs.setdefault((op_sc, oprname), set()).add((bsc, bnm))
        if op_sc == "intake_meta":
            bad_oper_oid_set.add(ooid_int)
            if oprname:
                snap.intake_meta_owned_operators.add(oprname)
            continue
        if (
            "intake_meta" in (fn_sc, rest_sc, join_sc, ltn, rtn, resn, com_sc, neg_sc)
            or (oprcode and int(oprcode) in bad_proc_oid_set)
            or (oprrest and int(oprrest) in bad_proc_oid_set)
            or (oprjoin and int(oprjoin) in bad_proc_oid_set)
        ):
            snap.intake_meta_operators.add((op_sc, oprname))
            bad_oper_oid_set.add(ooid_int)
    # Transitive commutator/negator taint closure across operators ([P1 L2-2])
    op_changed = True
    while op_changed:
        op_changed = False
        for row in op_rows:
            ooid_int = int(row[0])
            op_sc, oprname = row[1], row[2]
            oprcom, oprnegate = row[15], row[17]
            if op_sc == "intake_meta" or ooid_int in bad_oper_oid_set:
                continue
            if (oprcom and int(oprcom) in bad_oper_oid_set) or (
                oprnegate and int(oprnegate) in bad_oper_oid_set
            ):
                snap.intake_meta_operators.add((op_sc, oprname))
                bad_oper_oid_set.add(ooid_int)
                op_changed = True
    bad_oper_oids: list[Oid] = [Oid(oid) for oid in sorted(bad_oper_oid_set)]

    # 4a-opfam. Operator classes & families (`pg_amproc` / `pg_amop` -> `pg_opfamily`,
    #           plus `pg_opclass` `opcintype` / `opckeytype` and ALL `pg_opclass`
    #           in `intake_meta` or tainted families — [P0-4d/e], [P1 L2-3]).
    bad_opfam_oid_set: set[int] = set()
    cur.execute(
        "SELECT opf.oid, fn.nspname, opf.opfname, p.oid, pn.nspname, ltn.nspname, rtn.nspname "
        "FROM pg_catalog.pg_amproc ap "
        "JOIN pg_catalog.pg_opfamily opf ON opf.oid = ap.amprocfamily "
        "JOIN pg_catalog.pg_namespace fn ON fn.oid = opf.opfnamespace "
        "JOIN pg_catalog.pg_proc p ON p.oid = ap.amproc "
        "JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
        "LEFT JOIN pg_catalog.pg_type lt ON lt.oid = ap.amproclefttype "
        "LEFT JOIN pg_catalog.pg_namespace ltn ON ltn.oid = lt.typnamespace "
        "LEFT JOIN pg_catalog.pg_type rt ON rt.oid = ap.amprocrighttype "
        "LEFT JOIN pg_catalog.pg_namespace rtn ON rtn.oid = rt.typnamespace "
        "WHERE fn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND fn.nspname !~ '^pg_(toast|temp)'"
    )
    for opf_oid, opf_sc, opf_name, poid, p_sc, ltn, rtn in cur.fetchall():
        if opf_sc == "intake_meta":
            bad_opfam_oid_set.add(int(opf_oid))
        elif "intake_meta" in (p_sc, ltn, rtn) or int(poid) in bad_proc_oid_set:
            bad_opfam_oid_set.add(int(opf_oid))
            snap.intake_meta_operators.add((opf_sc, f"opfamily:{opf_name}"))

    cur.execute(
        "SELECT opf.oid, fn.nspname, opf.opfname, op.oid, onsp.nspname, ltn.nspname, rtn.nspname "
        "FROM pg_catalog.pg_amop ao "
        "JOIN pg_catalog.pg_opfamily opf ON opf.oid = ao.amopfamily "
        "JOIN pg_catalog.pg_namespace fn ON fn.oid = opf.opfnamespace "
        "JOIN pg_catalog.pg_operator op ON op.oid = ao.amopopr "
        "JOIN pg_catalog.pg_namespace onsp ON onsp.oid = op.oprnamespace "
        "LEFT JOIN pg_catalog.pg_type lt ON lt.oid = ao.amoplefttype "
        "LEFT JOIN pg_catalog.pg_namespace ltn ON ltn.oid = lt.typnamespace "
        "LEFT JOIN pg_catalog.pg_type rt ON rt.oid = ao.amoprighttype "
        "LEFT JOIN pg_catalog.pg_namespace rtn ON rtn.oid = rt.typnamespace "
        "WHERE fn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND fn.nspname !~ '^pg_(toast|temp)'"
    )
    for opf_oid, opf_sc, opf_name, ooid, o_sc, ltn, rtn in cur.fetchall():
        if opf_sc == "intake_meta":
            bad_opfam_oid_set.add(int(opf_oid))
        elif "intake_meta" in (o_sc, ltn, rtn) or int(ooid) in bad_oper_oid_set:
            bad_opfam_oid_set.add(int(opf_oid))
            snap.intake_meta_operators.add((opf_sc, f"opfamily:{opf_name}"))

    bad_opclass_oid_set: set[int] = set()
    cur.execute(
        "SELECT opc.oid, opcn.nspname, opc.opcname, opc.opcfamily, opfn.nspname, "
        "       itn.nspname, ktn.nspname "
        "FROM pg_catalog.pg_opclass opc "
        "JOIN pg_catalog.pg_namespace opcn ON opcn.oid = opc.opcnamespace "
        "JOIN pg_catalog.pg_opfamily opf ON opf.oid = opc.opcfamily "
        "JOIN pg_catalog.pg_namespace opfn ON opfn.oid = opf.opfnamespace "
        "LEFT JOIN pg_catalog.pg_type it ON it.oid = opc.opcintype "
        "LEFT JOIN pg_catalog.pg_namespace itn ON itn.oid = it.typnamespace "
        "LEFT JOIN pg_catalog.pg_type kt ON kt.oid = opc.opckeytype AND opc.opckeytype <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace ktn ON ktn.oid = kt.typnamespace "
        "WHERE opcn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND opcn.nspname !~ '^pg_(toast|temp)'"
    )
    for opc_oid, opc_sc, opc_name, opf_oid, opf_sc, itn, ktn in cur.fetchall():
        opc_int = int(opc_oid)
        if opc_sc == "intake_meta":
            bad_opclass_oid_set.add(opc_int)
            snap.intake_meta_owned_opclasses.add(opc_name)
        elif "intake_meta" in (opf_sc, itn, ktn) or int(opf_oid) in bad_opfam_oid_set:
            bad_opclass_oid_set.add(opc_int)
            snap.intake_meta_opclasses.add((opc_sc, opc_name))
            snap.intake_meta_operators.add((opc_sc, f"opclass:{opc_name}"))

    bad_opclass_oids: list[Oid] = [Oid(oid) for oid in sorted(bad_opclass_oid_set)]

    # 4a-cast. Casts bridging `intake_meta` AND user cast->routine mapping (`pg_cast`, [P0-5])
    cur.execute(
        "SELECT pg_catalog.format_type(ca.castsource, -1), "
        "       pg_catalog.format_type(ca.casttarget, -1), "
        "       ca.castfunc::oid, "
        "       fn.nspname, p.proname, "
        "       stn.nspname, st.typname, "
        "       ttn.nspname, tt.typname, "
        "       ca.castcontext::text "
        "FROM pg_catalog.pg_cast ca "
        "LEFT JOIN pg_catalog.pg_proc p ON p.oid = ca.castfunc "
        "LEFT JOIN pg_catalog.pg_namespace fn ON fn.oid = p.pronamespace "
        "JOIN pg_catalog.pg_type st ON st.oid = ca.castsource "
        "JOIN pg_catalog.pg_namespace stn ON stn.oid = st.typnamespace "
        "JOIN pg_catalog.pg_type tt ON tt.oid = ca.casttarget "
        "JOIN pg_catalog.pg_namespace ttn ON ttn.oid = tt.typnamespace "
        "WHERE stn.nspname <> 'pg_catalog' OR ttn.nspname <> 'pg_catalog' "
        "   OR (fn.nspname IS NOT NULL AND fn.nspname <> 'pg_catalog')"
    )
    for src_t, dst_t, castfunc, fn_sc, fn_nm, stn, st_nm, ttn, tt_nm, castctx in cur.fetchall():
        if fn_sc and fn_nm and fn_sc not in ("pg_catalog", "information_schema"):
            snap.cast_funcs.add((
                ("" if stn == "pg_catalog" else stn, st_nm),
                ("" if ttn == "pg_catalog" else ttn, tt_nm),
                (fn_sc, fn_nm),
                castctx in ("i", "a"),
            ))
        if (
            fn_sc == "intake_meta"
            or (castfunc and int(castfunc) in bad_proc_oid_set)
            or ("intake_meta" in (stn, ttn) and not (stn == "intake_meta" and ttn == "intake_meta"))
        ):
            snap.intake_meta_casts.add((src_t, dst_t))

    # 4a-post. Resolve user-defined operator & cast backing routines (including
    #          implicit param-type casts) into every routine's `called_routines`
    #          and re-close `intake_meta` routine taint ([P0-5]).
    if snap.operator_funcs or snap.cast_funcs:
        for rkey, eff_sp, bstreams, r_params, r_out_cols, r_ret_type in all_routine_op_cast_meta:
            rinfo = snap.routines.get(rkey)
            if rinfo is None:
                continue
            rcalls: set[tuple[str, str]] = rinfo.setdefault("called_routines", set())  # type: ignore[assignment]
            extra_tnames = _routine_signature_type_names(r_params, r_out_cols, r_ret_type)
            def_sp0 = eff_sp[0] if eff_sp else rkey[0]
            for btoks in bstreams:
                rcalls.update(
                    _collect_operator_and_cast_routines(
                        btoks, snap, def_sp0, extra_type_names=extra_tnames
                    )
                )
        post_changed = True
        while post_changed:
            post_changed = False
            for poid_int, fschema, fname, rkey, im_in_sp, sp_pinned, src_tokens, def_tokens in proc_meta:
                if poid_int in bad_proc_oid_set:
                    continue
                rcalls_set: set[tuple[str, str]] = snap.routines.get(rkey, {}).get("called_routines", set())  # type: ignore[assignment]
                calls_im = any(
                    csc == "intake_meta" or (csc, cnm) in snap.intake_meta_functions
                    for csc, cnm in rcalls_set
                )
                if calls_im or (proc_edges.get(poid_int, set()) & bad_proc_oid_set):
                    snap.intake_meta_functions.add((fschema, fname))
                    bad_proc_oid_set.add(poid_int)
                    post_changed = True
        bad_proc_oids = [Oid(oid) for oid in sorted(bad_proc_oid_set)]

    # 4a-evt. Event triggers invoking `intake_meta` / tainted functions (`pg_event_trigger`)
    cur.execute(
        "SELECT et.evtname, fn.nspname, p.oid "
        "FROM pg_catalog.pg_event_trigger et "
        "JOIN pg_catalog.pg_proc p ON p.oid = et.evtfoid "
        "JOIN pg_catalog.pg_namespace fn ON fn.oid = p.pronamespace"
    )
    for evtname, fn_sc, poid in cur.fetchall():
        if fn_sc == "intake_meta" or int(poid) in bad_proc_oid_set:
            snap.intake_meta_event_triggers.add(evtname)

    # 4a-range. Range types whose support functions (`rngcanonical`, `rngsubdiff`,
    #           `rngsubopc` [P0-4e], or `pg_type` `pg_depend`) cross `intake_meta`.
    cur.execute(
        "SELECT n.nspname, t.typname, "
        "       r.rngcanonical::oid, cn.nspname, cp.proname, "
        "       r.rngsubdiff::oid, dn.nspname, dp.proname, "
        "       r.rngsubopc::oid, opcn.nspname, opc.opcname, "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_type'::regclass "
        "             AND dep.objid IN (r.rngtypid, r.rngmultitypid) "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_opclass'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_range r "
        "JOIN pg_catalog.pg_type t ON t.oid = r.rngtypid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "LEFT JOIN pg_catalog.pg_proc cp ON cp.oid = r.rngcanonical::oid AND r.rngcanonical::oid <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace cn ON cn.oid = cp.pronamespace "
        "LEFT JOIN pg_catalog.pg_proc dp ON dp.oid = r.rngsubdiff::oid AND r.rngsubdiff::oid <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace dn ON dn.oid = dp.pronamespace "
        "LEFT JOIN pg_catalog.pg_opclass opc ON opc.oid = r.rngsubopc AND r.rngsubopc <> 0::oid "
        "LEFT JOIN pg_catalog.pg_namespace opcn ON opcn.oid = opc.opcnamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema', 'intake_meta') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids, bad_opclass_oids),
    )
    for (
        sc,
        tname,
        can_oid,
        can_sc,
        can_fn,
        diff_oid,
        diff_sc,
        diff_fn,
        subopc_oid,
        subopc_sc,
        subopc_name,
        dep_im,
    ) in cur.fetchall():
        if can_sc == "intake_meta" or (can_oid and int(can_oid) in bad_proc_oid_set):
            snap.intake_meta_range_funcs.add((sc, tname, f"CANONICAL={can_sc}.{can_fn}"))
        if diff_sc == "intake_meta" or (diff_oid and int(diff_oid) in bad_proc_oid_set):
            snap.intake_meta_range_funcs.add((sc, tname, f"SUBTYPE_DIFF={diff_sc}.{diff_fn}"))
        if subopc_sc == "intake_meta" or (subopc_oid and int(subopc_oid) in bad_opclass_oid_set):
            snap.intake_meta_range_funcs.add((sc, tname, f"SUBTYPE_OPCLASS={subopc_sc}.{subopc_name}"))
        if dep_im and not any(s == sc and t == tname for (s, t, _d) in snap.intake_meta_range_funcs):
            snap.intake_meta_range_funcs.add((sc, tname, "pg_depend->intake_meta"))

    # 4b. Views & materialized views depending (directly, transitively, or via
    #     an `intake_meta`-owned or `intake_meta`-reading routine/operator) on `intake_meta`.
    #     `bad_proc_oids` / `bad_oper_oids` hold `psycopg.types.numeric.Oid` elements
    #     so psycopg 3 binds them natively as PG `oid[]` (OID 1028).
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
        "    AND d.refobjid = ANY(%s::oid[]) "
        "  UNION "
        "  SELECT rw.ev_class AS view_oid "
        "  FROM pg_catalog.pg_depend d "
        "  JOIN pg_catalog.pg_rewrite rw ON rw.oid = d.objid "
        "  WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "    AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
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
        (bad_proc_oids, bad_oper_oids),
    )
    for vschema, vname in cur.fetchall():
        snap.view_intake_meta_refs.add((vschema, vname))

    # 4b-src. Transitive source relations for every view & materialized view
    #         (`pg_rewrite._RETURN -> pg_class` AND `pg_type.typrelid <> 0`),
    #         catching person+place joins & `jsonb_populate_record(NULL::rel, ...)`
    #         even when projected columns use innocuous aliases (`AS a, AS b`).
    cur.execute(
        "WITH RECURSIVE direct_edges(view_oid, src_oid) AS ("
        "  SELECT DISTINCT rw.ev_class, d.refobjid "
        "  FROM pg_catalog.pg_rewrite rw "
        "  JOIN pg_catalog.pg_class cv ON cv.oid = rw.ev_class "
        "  JOIN pg_catalog.pg_namespace nv ON nv.oid = cv.relnamespace "
        "  JOIN pg_catalog.pg_depend d "
        "    ON d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "   AND d.objid = rw.oid "
        "   AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "   AND d.refobjid <> rw.ev_class "
        "  WHERE rw.rulename = '_RETURN' "
        "    AND cv.relkind IN ('v', 'm') "
        "    AND nv.nspname NOT IN ('pg_catalog', 'information_schema') "
        "    AND nv.nspname !~ '^pg_(toast|temp)' "
        "  UNION "
        "  SELECT DISTINCT rw.ev_class, t.typrelid "
        "  FROM pg_catalog.pg_rewrite rw "
        "  JOIN pg_catalog.pg_class cv ON cv.oid = rw.ev_class "
        "  JOIN pg_catalog.pg_namespace nv ON nv.oid = cv.relnamespace "
        "  JOIN pg_catalog.pg_depend d "
        "    ON d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "   AND d.objid = rw.oid "
        "   AND d.refclassid = 'pg_catalog.pg_type'::regclass "
        "  JOIN pg_catalog.pg_type t ON t.oid = d.refobjid "
        "  WHERE rw.rulename = '_RETURN' "
        "    AND cv.relkind IN ('v', 'm') "
        "    AND t.typrelid <> 0 "
        "    AND t.typrelid <> rw.ev_class "
        "    AND nv.nspname NOT IN ('pg_catalog', 'information_schema') "
        "    AND nv.nspname !~ '^pg_(toast|temp)'"
        "), vdeps(view_oid, src_oid) AS ("
        "  SELECT view_oid, src_oid FROM direct_edges "
        "  UNION "
        "  SELECT v.view_oid, e.src_oid "
        "  FROM vdeps v "
        "  JOIN direct_edges e ON e.view_oid = v.src_oid"
        ") "
        "SELECT DISTINCT nv.nspname, cv.relname, ns.nspname, cs.relname "
        "FROM vdeps v "
        "JOIN pg_catalog.pg_class cv ON cv.oid = v.view_oid "
        "JOIN pg_catalog.pg_namespace nv ON nv.oid = cv.relnamespace "
        "JOIN pg_catalog.pg_class cs ON cs.oid = v.src_oid "
        "JOIN pg_catalog.pg_namespace ns ON ns.oid = cs.relnamespace "
        "WHERE ns.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND ns.nspname !~ '^pg_(toast|temp)'"
    )
    for vsc, vname, ssc, sname in cur.fetchall():
        snap.view_source_relations.setdefault((vsc, vname), set()).add((ssc, sname))

    # 4b-proc. Views & matviews invoking user routines directly (`pg_proc`), via
    #          user operators (`pg_operator -> oprcode/oprrest/oprjoin`), or via
    #          user casts (`pg_cast -> castfunc`) ([P0-5b], [P1 L1-3]) so
    #          `finalize_snapshot` propagates `view -> routine -> relation` transitively.
    cur.execute(
        "SELECT DISTINCT nv.nspname, cv.relname, np.nspname, p.proname "
        "FROM pg_catalog.pg_rewrite rw "
        "JOIN pg_catalog.pg_class cv ON cv.oid = rw.ev_class "
        "JOIN pg_catalog.pg_namespace nv ON nv.oid = cv.relnamespace "
        "JOIN ("
        "    SELECT d.objid, d.refobjid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    UNION "
        "    SELECT d.objid, fn_oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "    CROSS JOIN LATERAL ("
        "        VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
        "    ) AS v(fn_oid) "
        "    WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "      AND fn_oid <> 0::oid "
        "    UNION "
        "    SELECT d.objid, ca.castfunc::oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
        "    WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
        "      AND ca.castfunc <> 0::oid"
        ") dep ON dep.objid = rw.oid "
        "JOIN pg_catalog.pg_proc p ON p.oid = dep.proc_oid "
        "JOIN pg_catalog.pg_namespace np ON np.oid = p.pronamespace "
        "WHERE rw.rulename = '_RETURN' "
        "  AND cv.relkind IN ('v', 'm') "
        "  AND nv.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND nv.nspname !~ '^pg_(toast|temp)' "
        "  AND np.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND np.nspname !~ '^pg_(toast|temp)'"
    )
    for vsc, vname, psc, pname in cur.fetchall():
        snap.view_called_routines.setdefault((vsc, vname), set()).add((psc, pname))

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
                def_toks = tokenize_sql(definition)
                snap.add_ddl_expr(f"live-view:{vschema}.{vname}", definition, vschema)
                snap.view_called_routines.setdefault((vschema, vname), set()).update(
                    _collect_called_routines(def_toks)
                )
                if _statement_references_intake_meta(
                    def_toks,
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_operators=snap.intake_meta_owned_operators,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=vschema,
                ):
                    snap.view_intake_meta_refs.add((vschema, vname))

    # 4c. User triggers: `intake_meta` wall, `WHEN (...)` JSONB/relation checks,
    #     AND joint target-table + trigger-function person+place audit ([P0-5d])
    cur.execute(
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_depend d "
        "JOIN pg_catalog.pg_class c ON c.oid = d.refobjid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE d.classid = 'pg_catalog.pg_trigger'::regclass "
        "  AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)'"
    )
    trg_rel_deps: dict[int, set[tuple[str, str]]] = {}
    for toid, r_sc, r_nm in cur.fetchall():
        trg_rel_deps.setdefault(int(toid), set()).add((r_sc, r_nm))

    cur.execute(
        "SELECT DISTINCT dep.objid, pn.nspname, p.proname "
        "FROM ("
        "    SELECT d.objid, d.refobjid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    WHERE d.classid = 'pg_catalog.pg_trigger'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    UNION "
        "    SELECT d.objid, fn_oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "    CROSS JOIN LATERAL ("
        "        VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
        "    ) AS v(fn_oid) "
        "    WHERE d.classid = 'pg_catalog.pg_trigger'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "      AND fn_oid <> 0::oid "
        "    UNION "
        "    SELECT d.objid, ca.castfunc::oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
        "    WHERE d.classid = 'pg_catalog.pg_trigger'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
        "      AND ca.castfunc <> 0::oid"
        ") dep "
        "JOIN pg_catalog.pg_proc p ON p.oid = dep.proc_oid "
        "JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
        "WHERE pn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND pn.nspname !~ '^pg_(toast|temp)'"
    )
    trg_proc_deps: dict[int, set[tuple[str, str]]] = {}
    for toid, p_sc, p_nm in cur.fetchall():
        trg_proc_deps.setdefault(int(toid), set()).add((p_sc, p_nm))

    cur.execute(
        "SELECT tg.oid, n.nspname, c.relname, tg.tgname, fn.nspname, p.proname, p.oid, "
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
        "                 OR (d.refclassid = 'pg_catalog.pg_proc'::regclass AND d.refobjid = ANY(%s::oid[])) "
        "                 OR (d.refclassid = 'pg_catalog.pg_operator'::regclass AND d.refobjid = ANY(%s::oid[]))"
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
        (bad_proc_oids, bad_oper_oids),
    )
    for toid, rsc, rname, tgname, fn_sc, fn_name, fn_oid, tgdef, dep_im in cur.fetchall():
        toid_int = int(toid)
        if tgdef:
            snap.add_ddl_expr(f"live-trigger:{rsc}.{rname}.{tgname}", tgdef, rsc)
        when_rels = set(trg_rel_deps.get(toid_int, set())) - {(rsc, rname)}
        when_procs = set(trg_proc_deps.get(toid_int, set())) - {(fn_sc, fn_name)}
        snap.triggers[(rsc, rname, tgname)] = {
            "func": (fn_sc, fn_name),
            "when_relations": when_rels,
            "when_routines": when_procs,
        }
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
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=rsc,
                )
            )
        ):
            snap.intake_meta_triggers.add((rsc, rname, tgname))

    # 4d. Non-`_RETURN` rules: `intake_meta` wall, JSONB keys, AND person+place
    #     coupling across target table + action query/DML relations ([P0-5c])
    cur.execute(
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_rewrite rw "
        "JOIN pg_catalog.pg_depend d "
        "  ON d.classid = 'pg_catalog.pg_rewrite'::regclass AND d.objid = rw.oid "
        "JOIN pg_catalog.pg_class c ON c.oid = d.refobjid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE rw.rulename <> '_RETURN' "
        "  AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)' "
        "UNION "
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_rewrite rw "
        "JOIN pg_catalog.pg_depend d "
        "  ON d.classid = 'pg_catalog.pg_rewrite'::regclass AND d.objid = rw.oid "
        "JOIN pg_catalog.pg_type t ON t.oid = d.refobjid "
        "JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE rw.rulename <> '_RETURN' "
        "  AND d.refclassid = 'pg_catalog.pg_type'::regclass "
        "  AND t.typrelid <> 0 "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)'"
    )
    rule_rel_deps: dict[int, set[tuple[str, str]]] = {}
    for rwoid, r_sc, r_nm in cur.fetchall():
        rule_rel_deps.setdefault(int(rwoid), set()).add((r_sc, r_nm))

    cur.execute(
        "SELECT DISTINCT rw.oid, pn.nspname, p.proname "
        "FROM pg_catalog.pg_rewrite rw "
        "JOIN ("
        "    SELECT d.objid, d.refobjid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    UNION "
        "    SELECT d.objid, fn_oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "    CROSS JOIN LATERAL ("
        "        VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
        "    ) AS v(fn_oid) "
        "    WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "      AND fn_oid <> 0::oid "
        "    UNION "
        "    SELECT d.objid, ca.castfunc::oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
        "    WHERE d.classid = 'pg_catalog.pg_rewrite'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
        "      AND ca.castfunc <> 0::oid"
        ") dep ON dep.objid = rw.oid "
        "JOIN pg_catalog.pg_proc p ON p.oid = dep.proc_oid "
        "JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
        "WHERE rw.rulename <> '_RETURN' "
        "  AND pn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND pn.nspname !~ '^pg_(toast|temp)'"
    )
    rule_proc_deps: dict[int, set[tuple[str, str]]] = {}
    for rwoid, p_sc, p_nm in cur.fetchall():
        rule_proc_deps.setdefault(int(rwoid), set()).add((p_sc, p_nm))

    cur.execute(
        "SELECT rw.oid, n.nspname, c.relname, rw.rulename, pg_catalog.pg_get_ruledef(rw.oid), "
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
        "                 OR (d.refclassid = 'pg_catalog.pg_proc'::regclass AND d.refobjid = ANY(%s::oid[])) "
        "                 OR (d.refclassid = 'pg_catalog.pg_operator'::regclass AND d.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_rewrite rw "
        "JOIN pg_catalog.pg_class c ON c.oid = rw.ev_class "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE rw.rulename <> '_RETURN' "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for rwoid, rsc, rname, rulename, ruledef, dep_im in cur.fetchall():
        rwoid_int = int(rwoid)
        rule_srcs: set[tuple[str, str]] = {(rsc, rname)} | set(rule_rel_deps.get(rwoid_int, set()))
        rule_writes: set[tuple[str, str]] = set()
        rule_calls: set[tuple[str, str]] = set(rule_proc_deps.get(rwoid_int, set()))
        if ruledef:
            snap.add_ddl_expr(f"live-rule:{rsc}.{rname}.{rulename}", ruledef, rsc)
            rtoks = tokenize_sql(ruledef)
            rule_srcs.update(
                _collect_query_source_relations(rtoks, snap=snap, search_path=[rsc, "public"])
            )
            rule_writes.update(
                _collect_query_write_targets(rtoks, snap=snap, search_path=[rsc, "public"])
            )
            rule_calls.update(_collect_called_routines(rtoks))
        snap.rules[(rsc, rname, rulename)] = {
            "source_relations": rule_srcs,
            "write_targets": rule_writes,
            "called_routines": rule_calls,
        }
        if (
            rsc == "intake_meta"
            or dep_im
            or (
                ruledef
                and _statement_references_intake_meta(
                    tokenize_sql(ruledef),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=rsc,
                )
            )
        ):
            snap.intake_meta_rules.add((rsc, rname, rulename))

    # 4e. RLS policies (`pg_policy`) — audited for `[B-jsonb-ddl]`, `[C-person-place-policy]`,
    #     AND `[D-intake-meta-policy]` ([P0-5a])
    cur.execute(
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_depend d "
        "JOIN pg_catalog.pg_class c ON c.oid = d.refobjid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE d.classid = 'pg_catalog.pg_policy'::regclass "
        "  AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)' "
        "UNION "
        "SELECT d.objid, cn.nspname, c.relname "
        "FROM pg_catalog.pg_depend d "
        "JOIN pg_catalog.pg_type t ON t.oid = d.refobjid "
        "JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "WHERE d.classid = 'pg_catalog.pg_policy'::regclass "
        "  AND d.refclassid = 'pg_catalog.pg_type'::regclass "
        "  AND t.typrelid <> 0 "
        "  AND cn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND cn.nspname !~ '^pg_(toast|temp)'"
    )
    pol_rel_deps: dict[int, set[tuple[str, str]]] = {}
    for poloid, r_sc, r_nm in cur.fetchall():
        pol_rel_deps.setdefault(int(poloid), set()).add((r_sc, r_nm))

    cur.execute(
        "SELECT DISTINCT dep.objid, pn.nspname, p.proname "
        "FROM ("
        "    SELECT d.objid, d.refobjid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    WHERE d.classid = 'pg_catalog.pg_policy'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
        "    UNION "
        "    SELECT d.objid, fn_oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
        "    CROSS JOIN LATERAL ("
        "        VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
        "    ) AS v(fn_oid) "
        "    WHERE d.classid = 'pg_catalog.pg_policy'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
        "      AND fn_oid <> 0::oid "
        "    UNION "
        "    SELECT d.objid, ca.castfunc::oid AS proc_oid "
        "    FROM pg_catalog.pg_depend d "
        "    JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
        "    WHERE d.classid = 'pg_catalog.pg_policy'::regclass "
        "      AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
        "      AND ca.castfunc <> 0::oid"
        ") dep "
        "JOIN pg_catalog.pg_proc p ON p.oid = dep.proc_oid "
        "JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
        "WHERE pn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND pn.nspname !~ '^pg_(toast|temp)'"
    )
    pol_proc_deps: dict[int, set[tuple[str, str]]] = {}
    for poloid, p_sc, p_nm in cur.fetchall():
        pol_proc_deps.setdefault(int(poloid), set()).add((p_sc, p_nm))

    cur.execute(
        "SELECT pol.oid, n.nspname, c.relname, pol.polname, "
        "       pg_catalog.pg_get_expr(pol.polqual, pol.polrelid), "
        "       pg_catalog.pg_get_expr(pol.polwithcheck, pol.polrelid), "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend d "
        "           LEFT JOIN pg_catalog.pg_class rc "
        "             ON d.refclassid = 'pg_catalog.pg_class'::regclass AND rc.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rc.relnamespace "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON d.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE d.classid = 'pg_catalog.pg_policy'::regclass "
        "             AND d.objid = pol.oid "
        "             AND ("
        "                 (n.nspname <> 'intake_meta' AND rn.nspname = 'intake_meta') "
        "                 OR rpn.nspname = 'intake_meta' "
        "                 OR (d.refclassid = 'pg_catalog.pg_proc'::regclass AND d.refobjid = ANY(%s::oid[])) "
        "                 OR (d.refclassid = 'pg_catalog.pg_operator'::regclass AND d.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_policy pol "
        "JOIN pg_catalog.pg_class c ON c.oid = pol.polrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for poloid, sc, tn, polname, polqual, polwithcheck, dep_im in cur.fetchall():
        poloid_int = int(poloid)
        pol_srcs = set(pol_rel_deps.get(poloid_int, set())) - {(sc, tn)}
        pol_calls = set(pol_proc_deps.get(poloid_int, set()))
        for expr in (polqual, polwithcheck):
            if expr:
                snap.add_ddl_expr(f"live-policy:{sc}.{tn}.{polname}", expr, sc)
                ptoks = tokenize_sql(expr)
                pol_srcs.update(
                    _collect_query_source_relations(ptoks, snap=snap, search_path=[sc, "public"])
                )
                pol_calls.update(_collect_called_routines(ptoks))
        snap.policies[(sc, tn, polname)] = {
            "source_relations": pol_srcs,
            "called_routines": pol_calls,
        }
        if sc != "intake_meta" and (
            dep_im
            or any(
                expr
                and _statement_references_intake_meta(
                    tokenize_sql(expr),
                    intake_meta_functions=snap.intake_meta_functions,
                    intake_meta_owned_functions=snap.intake_meta_owned_functions,
                    intake_meta_owned_opclasses=snap.intake_meta_owned_opclasses,
                    intake_meta_opclasses=snap.intake_meta_opclasses,
                    default_schema=sc,
                )
                for expr in (polqual, polwithcheck)
            )
        ):
            snap.intake_meta_policies.add((sc, tn, polname))

    # 5. Live table/view defaults & generated columns (`relkind IN ('r','p','f','v')`),
    #    table CHECK/EXCLUDE/FK constraints, domain defaults/CHECKs, ALL indexes
    #    (plain column + expression + partial), and extended statistics (`pg_statistic_ext`).
    #    Also collect `pg_depend` proc/operator/cast dependencies for table-level
    #    DEFAULT/CHECK/INDEX/PARTITION Invariant C auditing ([P0-5a]).
    def _collect_obj_proc_deps(class_regclass: str) -> dict[int, set[tuple[str, str]]]:
        cur.execute(
            "SELECT DISTINCT dep.objid, pn.nspname, p.proname "
            "FROM ("
            "    SELECT d.objid, d.refobjid AS proc_oid "
            "    FROM pg_catalog.pg_depend d "
            f"   WHERE d.classid = '{class_regclass}'::regclass "
            "      AND d.refclassid = 'pg_catalog.pg_proc'::regclass "
            "    UNION "
            "    SELECT d.objid, fn_oid AS proc_oid "
            "    FROM pg_catalog.pg_depend d "
            "    JOIN pg_catalog.pg_operator op ON op.oid = d.refobjid "
            "    CROSS JOIN LATERAL ("
            "        VALUES (op.oprcode::oid), (op.oprrest::oid), (op.oprjoin::oid)"
            "    ) AS v(fn_oid) "
            f"   WHERE d.classid = '{class_regclass}'::regclass "
            "      AND d.refclassid = 'pg_catalog.pg_operator'::regclass "
            "      AND fn_oid <> 0::oid "
            "    UNION "
            "    SELECT d.objid, ca.castfunc::oid AS proc_oid "
            "    FROM pg_catalog.pg_depend d "
            "    JOIN pg_catalog.pg_cast ca ON ca.oid = d.refobjid "
            f"   WHERE d.classid = '{class_regclass}'::regclass "
            "      AND d.refclassid = 'pg_catalog.pg_cast'::regclass "
            "      AND ca.castfunc <> 0::oid"
            ") dep "
            "JOIN pg_catalog.pg_proc p ON p.oid = dep.proc_oid "
            "JOIN pg_catalog.pg_namespace pn ON pn.oid = p.pronamespace "
            "WHERE pn.nspname NOT IN ('pg_catalog', 'information_schema') "
            "  AND pn.nspname !~ '^pg_(toast|temp)'"
        )
        out_map: dict[int, set[tuple[str, str]]] = {}
        for oid_v, p_sc, p_nm in cur.fetchall():
            out_map.setdefault(int(oid_v), set()).add((p_sc, p_nm))
        return out_map

    attrdef_proc_deps = _collect_obj_proc_deps("pg_catalog.pg_attrdef")
    con_proc_deps = _collect_obj_proc_deps("pg_catalog.pg_constraint")
    cls_proc_deps = _collect_obj_proc_deps("pg_catalog.pg_class")
    type_proc_deps = _collect_obj_proc_deps("pg_catalog.pg_type")

    cur.execute(
        "SELECT d.oid, n.nspname, c.relname, a.attname, "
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
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_attrdef d "
        "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_attribute a "
        "  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
        "WHERE c.relkind IN ('r', 'p', 'f', 'v') "
        "  AND NOT a.attisdropped "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for doid, sc, tn, cn, expr, dep_im in cur.fetchall():
        if expr:
            snap.add_ddl_expr(f"live-default:{sc}.{tn}.{cn}", expr, sc)
            etoks = tokenize_sql(expr)
            dcalls = (
                set(attrdef_proc_deps.get(int(doid), set()))
                | _collect_called_routines(etoks)
                | _collect_operator_and_cast_routines(etoks, snap, sc)
            )
            drels = _collect_query_source_relations(etoks, snap=snap, search_path=[sc, "public"])
            if dcalls or drels:
                snap.table_ddl_refs.setdefault((sc, tn), []).append(
                    (f"live-default:{cn}", dcalls, drels)
                )
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-default:{sc}.{tn}.{cn}", expr or ""))

    cur.execute(
        "SELECT con.oid, n.nspname, c.relname, con.conname, "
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
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE con.contype IN ('c', 'x') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for conoid, sc, tn, conname, condef, dep_im in cur.fetchall():
        if condef:
            snap.add_ddl_expr(f"live-constraint:{sc}.{tn}.{conname}", condef, sc)
            ctoks = tokenize_sql(condef)
            ccalls = (
                set(con_proc_deps.get(int(conoid), set()))
                | _collect_called_routines(ctoks)
                | _collect_operator_and_cast_routines(ctoks, snap, sc)
            )
            crels = _collect_query_source_relations(ctoks, snap=snap, search_path=[sc, "public"])
            if ccalls or crels:
                snap.table_ddl_refs.setdefault((sc, tn), []).append(
                    (f"live-constraint:{conname}", ccalls, crels)
                )
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-constraint:{sc}.{tn}.{conname}", condef or ""))

    # [P0-6g], [P0-7]: Read live OID-resolved `pg_get_expr(t.typdefaultbin, 0)` (NOT stale `t.typdefault`)
    # AND collect domain DEFAULT routine/relation refs into `snap.domain_ddl_refs`.
    cur.execute(
        "SELECT t.oid, n.nspname, t.typname, "
        "       COALESCE(pg_catalog.pg_get_expr(t.typdefaultbin, 0), t.typdefault), "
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
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "WHERE t.typtype = 'd' "
        "  AND (t.typdefaultbin IS NOT NULL OR t.typdefault IS NOT NULL) "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for toid, sc, dname, ddef, dep_im in cur.fetchall():
        if ddef:
            snap.add_ddl_expr(f"live-domain-default:{sc}.{dname}", ddef, sc)
            dtoks = tokenize_sql(ddef)
            dcalls = (
                set(type_proc_deps.get(int(toid), set()))
                | _collect_called_routines(dtoks)
                | _collect_operator_and_cast_routines(dtoks, snap, sc)
            )
            drels = _collect_query_source_relations(dtoks, snap=snap, search_path=[sc, "public"])
            if dcalls or drels:
                ec, er = snap.domain_ddl_refs.setdefault((sc, dname), (set(), set()))
                ec.update(dcalls)
                er.update(drels)
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-domain-default:{sc}.{dname}", ddef or ""))

    cur.execute(
        "SELECT con.oid, n.nspname, t.typname, con.conname, "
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
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "WHERE con.contype = 'c' "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for conoid, sc, dname, conname, condef, dep_im in cur.fetchall():
        if condef:
            snap.add_ddl_expr(f"live-domain-check:{sc}.{dname}.{conname}", condef, sc)
            ctoks = tokenize_sql(condef)
            ccalls = (
                set(con_proc_deps.get(int(conoid), set()))
                | _collect_called_routines(ctoks)
                | _collect_operator_and_cast_routines(ctoks, snap, sc)
            )
            crels = _collect_query_source_relations(ctoks, snap=snap, search_path=[sc, "public"])
            if ccalls or crels:
                ec, er = snap.domain_ddl_refs.setdefault((sc, dname), (set(), set()))
                ec.update(ccalls)
                er.update(crels)
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-domain-check:{sc}.{dname}.{conname}", condef or ""))

    # ALL indexes (`pg_index`): expression, partial, AND plain column indexes
    # checked for `indclass` `pg_opclass` crossing `intake_meta` ([P0-4d])
    # AND table-level Invariant C routine calls ([P0-5a]).
    cur.execute(
        "SELECT ix.indexrelid, n.nspname, c.relname, ic.relname, "
        "       pg_catalog.pg_get_indexdef(ix.indexrelid), "
        "       pg_catalog.pg_get_expr(ix.indexprs, ix.indrelid), "
        "       pg_catalog.pg_get_expr(ix.indpred, ix.indrelid), "
        "       (EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_class'::regclass "
        "             AND dep.objid = ix.indexrelid "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_opclass'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) OR EXISTS ("
        "           SELECT 1 "
        "           FROM unnest(ix.indclass) AS opc(oid) "
        "           JOIN pg_catalog.pg_opclass oc ON oc.oid = opc.oid "
        "           JOIN pg_catalog.pg_namespace ocn ON ocn.oid = oc.opcnamespace "
        "           WHERE ocn.nspname = 'intake_meta' "
        "              OR oc.oid = ANY(%s::oid[])"
        "       )) "
        "FROM pg_catalog.pg_index ix "
        "JOIN pg_catalog.pg_class c ON c.oid = ix.indrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_class ic ON ic.oid = ix.indexrelid "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids, bad_opclass_oids, bad_opclass_oids),
    )
    for ixoid, sc, tn, iname, indexdef, indexprs, indpred, dep_im in cur.fetchall():
        ix_calls: set[tuple[str, str]] = set(cls_proc_deps.get(int(ixoid), set()))
        ix_rels: set[tuple[str, str]] = set()
        if indexprs:
            snap.add_ddl_expr(f"live-index-expr:{sc}.{tn}.{iname}", indexprs, sc)
            itoks = tokenize_sql(indexprs)
            ix_calls.update(_collect_called_routines(itoks))
            ix_rels.update(_collect_query_source_relations(itoks, snap=snap, search_path=[sc, "public"]))
        if indpred:
            snap.add_ddl_expr(f"live-index-pred:{sc}.{tn}.{iname}", indpred, sc)
            ptoks = tokenize_sql(indpred)
            ix_calls.update(_collect_called_routines(ptoks))
            ix_rels.update(_collect_query_source_relations(ptoks, snap=snap, search_path=[sc, "public"]))
        if ix_calls or ix_rels:
            snap.table_ddl_refs.setdefault((sc, tn), []).append(
                (f"live-index:{iname}", ix_calls, ix_rels)
            )
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-index:{sc}.{tn}.{iname}", indexdef or ""))

    # 5f. Foreign keys (`contype = 'f'`) — person<->place coupling & `intake_meta` wall
    cur.execute(
        "SELECT sn.nspname, sc.relname, con.conname, tn.nspname, tc.relname, "
        "       COALESCE("
        "           ARRAY("
        "               SELECT a.attname "
        "               FROM unnest(con.conkey) WITH ORDINALITY AS k(attnum, ord) "
        "               JOIN pg_catalog.pg_attribute a "
        "                 ON a.attrelid = con.conrelid AND a.attnum = k.attnum "
        "               ORDER BY k.ord"
        "           ), "
        "           ARRAY[]::text[]"
        "       ) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_class sc ON sc.oid = con.conrelid "
        "JOIN pg_catalog.pg_namespace sn ON sn.oid = sc.relnamespace "
        "JOIN pg_catalog.pg_class tc ON tc.oid = con.confrelid "
        "JOIN pg_catalog.pg_namespace tn ON tn.oid = tc.relnamespace "
        "WHERE con.contype = 'f' "
        "  AND sn.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND sn.nspname !~ '^pg_(toast|temp)'"
    )
    for src_sc, src_tbl, conname, dst_sc, dst_tbl, src_cols in cur.fetchall():
        snap.foreign_keys.add(
            (src_sc, src_tbl, conname, dst_sc, dst_tbl, tuple(src_cols or ()))
        )

    # 5g. Extended statistics (`pg_statistic_ext`)
    cur.execute(
        "SELECT n.nspname, st.stxname, "
        "       pg_catalog.pg_get_statisticsobjdef(st.oid), "
        "       CASE WHEN st.stxexprs IS NOT NULL "
        "            THEN pg_catalog.pg_get_expr(st.stxexprs, st.stxrelid) "
        "            ELSE NULL END, "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend d "
        "           LEFT JOIN pg_catalog.pg_class rc "
        "             ON d.refclassid = 'pg_catalog.pg_class'::regclass AND rc.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rn ON rn.oid = rc.relnamespace "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON d.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = d.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE d.classid = 'pg_catalog.pg_statistic_ext'::regclass "
        "             AND d.objid = st.oid "
        "             AND ("
        "                 (n.nspname <> 'intake_meta' AND rn.nspname = 'intake_meta') "
        "                 OR rpn.nspname = 'intake_meta' "
        "                 OR (d.refclassid = 'pg_catalog.pg_proc'::regclass AND d.refobjid = ANY(%s::oid[])) "
        "                 OR (d.refclassid = 'pg_catalog.pg_operator'::regclass AND d.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) "
        "FROM pg_catalog.pg_statistic_ext st "
        "JOIN pg_catalog.pg_namespace n ON n.oid = st.stxnamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids),
    )
    for sc, stxname, stxdef, stxexprs, dep_im in cur.fetchall():
        if stxexprs:
            snap.add_ddl_expr(f"live-statistics:{sc}.{stxname}", stxexprs, sc)
        elif stxdef:
            snap.add_ddl_expr(f"live-statistics:{sc}.{stxname}", stxdef, sc)
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-statistics:{sc}.{stxname}", stxdef or ""))

    # 5h. Partitioned table key expressions & operator classes (`pg_partitioned_table`) —
    #     audited for BOTH `[B-jsonb-ddl]` AND `[D-intake-meta-expr]` (checks `partclass`
    #     `pg_opclass` AND inspects BOTH `partexprs` and `partkeydef` — [P1 L2-1]).
    cur.execute(
        "SELECT pt.partrelid, n.nspname, c.relname, "
        "       pg_catalog.pg_get_partkeydef(pt.partrelid), "
        "       CASE WHEN pt.partexprs IS NOT NULL "
        "            THEN pg_catalog.pg_get_expr(pt.partexprs, pt.partrelid) "
        "            ELSE NULL END, "
        "       (EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend dep "
        "           LEFT JOIN pg_catalog.pg_proc rp "
        "             ON dep.refclassid = 'pg_catalog.pg_proc'::regclass AND rp.oid = dep.refobjid "
        "           LEFT JOIN pg_catalog.pg_namespace rpn ON rpn.oid = rp.pronamespace "
        "           WHERE dep.classid = 'pg_catalog.pg_class'::regclass "
        "             AND dep.objid = pt.partrelid "
        "             AND ("
        "                 rpn.nspname = 'intake_meta' "
        "                 OR (dep.refclassid = 'pg_catalog.pg_proc'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_operator'::regclass AND dep.refobjid = ANY(%s::oid[])) "
        "                 OR (dep.refclassid = 'pg_catalog.pg_opclass'::regclass AND dep.refobjid = ANY(%s::oid[]))"
        "             )"
        "       ) OR EXISTS ("
        "           SELECT 1 "
        "           FROM unnest(pt.partclass) AS opc(oid) "
        "           JOIN pg_catalog.pg_opclass oc ON oc.oid = opc.oid "
        "           JOIN pg_catalog.pg_namespace ocn ON ocn.oid = oc.opcnamespace "
        "           WHERE ocn.nspname = 'intake_meta' "
        "              OR oc.oid = ANY(%s::oid[])"
        "       )) "
        "FROM pg_catalog.pg_partitioned_table pt "
        "JOIN pg_catalog.pg_class c ON c.oid = pt.partrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname !~ '^pg_(toast|temp)'",
        (bad_proc_oids, bad_oper_oids, bad_opclass_oids, bad_opclass_oids),
    )
    for partoid, sc, tn, partkeydef, partexprs, dep_im in cur.fetchall():
        pt_calls: set[tuple[str, str]] = set(cls_proc_deps.get(int(partoid), set()))
        pt_rels: set[tuple[str, str]] = set()
        if partexprs:
            snap.add_ddl_expr(f"live-partition:{sc}.{tn}", partexprs, sc)
            ptoks = tokenize_sql(partexprs)
            pt_calls.update(_collect_called_routines(ptoks))
            pt_rels.update(_collect_query_source_relations(ptoks, snap=snap, search_path=[sc, "public"]))
        if partkeydef:
            snap.add_ddl_expr(f"live-partition-def:{sc}.{tn}", partkeydef, sc)
        if pt_calls or pt_rels:
            snap.table_ddl_refs.setdefault((sc, tn), []).append(
                ("live-partition", pt_calls, pt_rels)
            )
        if dep_im and sc != "intake_meta":
            snap.intake_meta_exprs.append((f"live-partition:{sc}.{tn}", partkeydef or ""))

    # 5i. Active SQL-level prepared statements (`PREPARE ...`, `from_sql = true`,
    #     excluding wire-protocol driver statements — [P0-5a] belt-and-suspenders).
    cur.execute(
        "SELECT name, statement "
        "FROM pg_catalog.pg_prepared_statements "
        "WHERE from_sql"
    )
    for pname, pstmt in cur.fetchall():
        snap.dynamic_execute_violations.append(
            (f"live-prepared:{pname}", (pstmt or "")[:120])
        )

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
            # ── Side-Kick R2 [P0-1]: PL/pgSQL SET LOCAL/set_config, quoted EXECUTE,
            #    OPERATOR, CAST, EVENT TRIGGER, POLICY, ALTER VIEW DEFAULT, row-type & device_meta* ──
            (
                "r2_plpgsql_set_local_search_path_and_view",
                (
                    "CREATE FUNCTION spine.peek_sp_local() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    "SET LOCAL search_path TO intake_meta; "
                    "SELECT device_meta INTO d FROM report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "RETURN d; END $$",
                    "CREATE VIEW spine.v_sp_local AS SELECT spine.peek_sp_local() AS m",
                ),
                "[D-intake-meta-view]",
            ),
            (
                "r2_plpgsql_set_config_search_path",
                (
                    "CREATE FUNCTION spine.peek_set_cfg() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    "PERFORM pg_catalog.set_config('search_path', 'intake_meta', true); "
                    "SELECT device_meta INTO d FROM report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r2_plpgsql_quoted_paren_execute",
                (
                    "CREATE FUNCTION spine.peek_qexec() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    'EXECUTE (\'SELECT device_meta FROM "intake_meta"."report_meta" '
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1') INTO d; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r2_operator_bridging_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.meta_of(uuid) RETURNS jsonb "
                    "LANGUAGE sql AS $$ SELECT '{}'::jsonb $$",
                    "CREATE OPERATOR spine.==> (FUNCTION = intake_meta.meta_of, RIGHTARG = uuid)",
                ),
                "[D-intake-meta-operator]",
            ),
            (
                "r2_cast_bridging_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.unwrap_m(uuid) RETURNS jsonb "
                    "LANGUAGE sql AS $$ SELECT '{}'::jsonb $$",
                    "CREATE CAST (uuid AS jsonb) WITH FUNCTION intake_meta.unwrap_m(uuid)",
                ),
                "[D-intake-meta-cast]",
            ),
            (
                "r2_event_trigger_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.on_ddl() RETURNS event_trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN NULL; END $$",
                    "CREATE EVENT TRIGGER im_ddl_hook ON ddl_command_end "
                    "EXECUTE FUNCTION intake_meta.on_ddl()",
                ),
                "[D-intake-meta-event-trigger]",
            ),
            (
                "r2_policy_querying_intake_meta",
                (
                    "CREATE POLICY leak_pol ON spine.reports "
                    "USING (EXISTS (SELECT 1 FROM intake_meta.report_meta m "
                    "WHERE m.tenant_id = spine.current_tenant()))",
                ),
                "[D-intake-meta-policy]",
            ),
            (
                "r2_alter_view_default_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.last_meta() RETURNS jsonb "
                    "LANGUAGE sql AS $$ SELECT '{}'::jsonb $$",
                    "CREATE VIEW spine.v_rep_im AS SELECT report_id, provenance "
                    "FROM spine.reports WHERE tenant_id = spine.current_tenant()",
                    "ALTER VIEW spine.v_rep_im ALTER COLUMN provenance "
                    "SET DEFAULT intake_meta.last_meta()",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "r2_embed_intake_meta_rowtype_column",
                (
                    "ALTER TABLE spine.operators ADD COLUMN meta_copy intake_meta.report_meta",
                ),
                "[D-intake-meta-type]",
            ),
            (
                "r2_device_meta_variants",
                (
                    "CREATE TYPE spine.d_wrap AS (device_meta jsonb)",
                    "ALTER TABLE spine.operators ADD COLUMN raw_device_meta jsonb",
                ),
                "[B-device-meta]",
            ),
            # ── Side-Kick R2 [P0-2] & [P0-4]: FKs, plural person arrays, place schema,
            #    mixed-case composite, dynamic concat EXECUTE ──
            (
                "r2_fk_person_to_place_table",
                (
                    "ALTER TABLE spine.operators ADD COLUMN rel_ref text, "
                    "ADD COLUMN spot_id text, "
                    "ADD CONSTRAINT fk_op_spot FOREIGN KEY (tenant_id, rel_ref, spot_id) "
                    "REFERENCES spine.graph_nodes (tenant_id, release_id, node_id)",
                ),
                "[C-person-place-fk]",
            ),
            (
                "r2_fk_spine_to_intake_meta",
                (
                    "ALTER TABLE spine.cards ADD COLUMN ref_rep uuid, "
                    "ADD CONSTRAINT fk_im_ref FOREIGN KEY (ref_rep) "
                    "REFERENCES intake_meta.report_meta (report_id)",
                ),
                "[D-intake-meta-fk]",
            ),
            (
                "r2_plural_person_array_on_place_table",
                (
                    "CREATE TABLE spine.room_occupancy ("
                    "room_id text, building_id text, members text[], students uuid[])",
                ),
                "[C-person-place]",
            ),
            (
                "r2_place_schema_person_table",
                (
                    "CREATE SCHEMA buildings",
                    "CREATE TABLE buildings.students (id uuid PRIMARY KEY)",
                ),
                "[C-person-place]",
            ),
            (
                "r2_mixed_case_schema_composite_on_person",
                (
                    'CREATE SCHEMA "Campus"',
                    'CREATE TYPE "Campus".spot_info AS (building_id text, room_number text)',
                    'ALTER TABLE spine.operators ADD COLUMN spot "Campus".spot_info',
                ),
                "[C-person-place]",
            ),
            (
                "r2_dynamic_concat_execute_in_plpgsql",
                (
                    "CREATE FUNCTION spine.concat_peek() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    "EXECUTE 'SELECT device_meta FROM ' || 'intake_meta' || '.report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1' INTO d; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            # ── Side-Kick R2 [P0-3]: all 6 PG18 JSONB forms ──
            (
                "r2_policy_jsonb_key",
                (
                    "CREATE POLICY p_loc ON spine.reports "
                    "USING (provenance->>'latitude' IS NOT NULL) "
                    "WITH CHECK (provenance ? 'client_ip')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_alter_view_default_jsonb",
                (
                    "CREATE VIEW spine.v_rep_jb AS SELECT report_id, provenance "
                    "FROM spine.reports WHERE tenant_id = spine.current_tenant()",
                    "ALTER VIEW spine.v_rep_jb ALTER COLUMN provenance "
                    "SET DEFAULT '{\"latitude\": 0.0}'::jsonb",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_variadic_extract_path_jsonb",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_var "
                    "CHECK (jsonb_extract_path(provenance, VARIADIC ARRAY['gps', 'latitude']) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_jsonpath_keyvalue_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_kv "
                    "CHECK (provenance @? '$.keyvalue() ? (@.key == \"latitude\")')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_lateral_jsonb_to_record_view",
                (
                    "CREATE VIEW spine.v_rec AS SELECT r.card_id, x.latitude AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_to_record(r.provenance) "
                    "AS x(latitude double precision, longitude double precision) "
                    "WHERE r.tenant_id = spine.current_tenant()",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_jsonb_object_agg_and_sqljson_objectagg",
                (
                    "CREATE VIEW spine.v_oagg AS SELECT "
                    "jsonb_object_agg('latitude', 0.0) AS a, "
                    "JSON_OBJECTAGG('longitude': 0.0 RETURNING jsonb) AS b "
                    "FROM spine.reports WHERE tenant_id = spine.current_tenant()",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_minus_operator_and_jsonb_delete",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_del "
                    "CHECK ((provenance - 'latitude') IS NOT NULL "
                    "AND jsonb_delete(provenance, 'longitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_create_statistics_jsonb",
                (
                    "CREATE TABLE spine.stat_probe (id uuid, payload jsonb)",
                    "CREATE STATISTICS spine.st_lat "
                    "ON ((payload->>'latitude')), ((payload->>'longitude')) "
                    "FROM spine.stat_probe",
                ),
                "[B-jsonb-ddl]",
            ),
            # ── Pre-Final-R3 Attacker R3-FINDING-1..4 live PG18 witnesses ──
            (
                "r3_operator_in_intake_meta_check",
                (
                    "CREATE FUNCTION intake_meta.op_chk(jsonb, text) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT true $$",
                    "CREATE OPERATOR intake_meta.==> ("
                    "FUNCTION = intake_meta.op_chk, LEFTARG = jsonb, RIGHTARG = text)",
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_im_op "
                    "CHECK (provenance OPERATOR(intake_meta.==>) 'ok')",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "r3_view_joining_person_and_place_innocuous_aliases",
                (
                    "CREATE VIEW spine.v_innocuous_join AS "
                    "SELECT o.operator_id AS a, n.node_id AS b "
                    "FROM spine.operators o CROSS JOIN spine.graph_nodes n "
                    "WHERE o.tenant_id = spine.current_tenant() "
                    "  AND n.tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "r3_jsonpath_vars_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_jp_vars "
                    "CHECK (jsonb_path_exists(provenance, "
                    "'$.keyvalue() ? (@.key == $k)', '{\"k\": \"latitude\"}'::jsonb))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_sqljson_passing_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_sj_pass "
                    "CHECK (JSON_EXISTS(provenance, "
                    "'$.keyvalue() ? (@.key == $k)' PASSING 'longitude'::text AS k))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_jsonb_delete_array_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_del_arr "
                    "CHECK ((provenance - ARRAY['latitude']::text[]) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_lateral_jsonb_each_text_view",
                (
                    "CREATE VIEW spine.v_each_key AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() AND e.key = 'latitude'",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_lhs_literal_in_jsonb_object_keys_view",
                (
                    "CREATE VIEW spine.v_lhs_in_keys AS "
                    "SELECT r.report_id AS id_a "
                    "FROM spine.reports r "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "  AND 'latitude' IN (SELECT jsonb_object_keys(r.provenance))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_lhs_cast_literal_eq_jsonb_each_view",
                (
                    "CREATE VIEW spine.v_lhs_cast_each AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "  AND ('latitude'::text = e.key)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_create_table_of_intake_meta_type",
                (
                    "CREATE TYPE intake_meta.custom_meta AS (tag text)",
                    "CREATE TABLE spine.of_im OF intake_meta.custom_meta",
                ),
                "[D-intake-meta-type]",
            ),
            # ── Side-Kick R3 clean-slate v2 closures (all 15 dual-layer + 1 L2-only
            #    + 3 L1-only + pg_partitioned_table intake_meta live PG18 witnesses) ──
            (
                "v2_fk_place_to_memberships",
                (
                    "CREATE TABLE spine.room_pings ("
                    "room_id text NOT NULL, "
                    "ref_id uuid NOT NULL REFERENCES spine.memberships(membership_id))",
                ),
                "[C-person-place-fk]",
            ),
            (
                "v2_fk_place_to_person_columned_roster",
                (
                    "CREATE TABLE spine.roster (id uuid PRIMARY KEY, member_ref text NOT NULL)",
                    "CREATE TABLE spine.hall_pings ("
                    "hall_id text NOT NULL, ref_id uuid NOT NULL REFERENCES spine.roster(id))",
                ),
                "[C-person-place-fk]",
            ),
            (
                "v2_view_joining_sql_place_func",
                (
                    "CREATE FUNCTION spine.all_spots_sql() RETURNS TABLE(k text) "
                    "LANGUAGE sql STABLE AS $$ SELECT node_id FROM spine.graph_nodes "
                    "WHERE tenant_id = spine.current_tenant() $$",
                    "CREATE VIEW spine.v_check_sql AS SELECT o.operator_id AS a, s.k AS b "
                    "FROM spine.operators o, spine.all_spots_sql() s "
                    "WHERE o.tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "v2_view_joining_plpgsql_place_func",
                (
                    "CREATE FUNCTION spine.all_spots_pl() RETURNS TABLE(k text) "
                    "LANGUAGE plpgsql STABLE AS $$ BEGIN "
                    "RETURN QUERY SELECT node_id FROM spine.graph_nodes "
                    "WHERE tenant_id = spine.current_tenant(); END $$",
                    "CREATE VIEW spine.v_check_pl AS SELECT o.operator_id AS a, s.k AS b "
                    "FROM spine.operators o, spine.all_spots_pl() s "
                    "WHERE o.tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "v2_view_wrapping_plpgsql_person_place_join_func",
                (
                    "CREATE FUNCTION spine.joined_map() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql STABLE AS $$ BEGIN "
                    "RETURN QUERY SELECT o.operator_id, n.node_id "
                    "FROM spine.operators o JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id "
                    "WHERE o.tenant_id = spine.current_tenant() "
                    "AND n.tenant_id = spine.current_tenant(); END $$",
                    "CREATE VIEW spine.v_joined_map AS SELECT a, b FROM spine.joined_map()",
                ),
                "[C-person-place-view]",
            ),
            (
                "v2_partition_by_list_jsonb_key",
                (
                    "CREATE TABLE spine.report_bins (id uuid, meta jsonb) "
                    "PARTITION BY LIST ((meta->>'latitude'))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_partition_by_list_intake_meta_func",
                (
                    "CREATE FUNCTION intake_meta.part_bucket(x uuid) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT x::text $$",
                    "CREATE TABLE spine.report_bins_im (id uuid NOT NULL) "
                    "PARTITION BY LIST ((intake_meta.part_bucket(id)))",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "v2_check_jsonb_object_field_text",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_raw_field "
                    "CHECK (pg_catalog.jsonb_object_field_text(provenance, 'latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_view_jsonb_object_field_text",
                (
                    "CREATE VIEW spine.v_raw_field AS "
                    "SELECT report_id AS id_a, "
                    "pg_catalog.jsonb_object_field_text(provenance, 'latitude') AS val_a "
                    "FROM spine.reports WHERE tenant_id = spine.current_tenant()",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_check_jsonb_path_exists_opr",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_jp_opr "
                    "CHECK (pg_catalog.jsonb_path_exists_opr(provenance, '$.gps.latitude'::jsonpath))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_view_jsonb_each_is_not_distinct_from",
                (
                    "CREATE VIEW spine.v_ndf_key AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND e.key IS NOT DISTINCT FROM 'latitude'",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_view_jsonb_each_in_values",
                (
                    "CREATE VIEW spine.v_in_vals AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND e.key IN (VALUES ('latitude'))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_range_subtype_diff_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.im_diff(integer, integer) RETURNS double precision "
                    "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT ($1 - $2)::double precision $$",
                    "CREATE TYPE spine.im_range AS RANGE ("
                    "SUBTYPE = integer, SUBTYPE_DIFF = intake_meta.im_diff)",
                ),
                "[D-intake-meta-range]",
            ),
            (
                "v2_harden_graph_ri_overload_dynamic_execute",
                (
                    "CREATE FUNCTION spine.harden_graph_ri(dummy integer) RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    "EXECUTE 'SELECT device_meta FROM ' || chr(105) || 'ntake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1' INTO d; "
                    "RETURN d; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "v2_func_param_default_and_body_jsonb_keys",
                (
                    "CREATE FUNCTION spine.extract_pin("
                    "p jsonb DEFAULT '{\"latitude\": 0.0, \"longitude\": 0.0}'::jsonb) "
                    "RETURNS text LANGUAGE sql IMMUTABLE AS "
                    "$$ SELECT (p->>'latitude') || ',' || (p->>'longitude') $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_func_member_locations_inet_point_returns_table",
                (
                    "CREATE FUNCTION spine.member_locations(member_ref text, client_ip inet) "
                    "RETURNS TABLE(student_id uuid, room_number text, gps_coords point) "
                    "LANGUAGE sql AS $$ SELECT NULL::uuid, ''::text, '(0,0)'::point $$",
                ),
                "[A-func-type]",
            ),
            (
                "v2_aggregate_initcond_jsonb_keys",
                (
                    "CREATE FUNCTION spine.jb_sfunc(jsonb, jsonb) RETURNS jsonb "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 || $2 $$",
                    "CREATE AGGREGATE spine.jb_agg(jsonb) ("
                    "SFUNC = spine.jb_sfunc, STYPE = jsonb, "
                    "INITCOND = '{\"latitude\": 0.0, \"longitude\": 0.0}')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_alter_function_set_schema_from_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.sneaky_fn() RETURNS jsonb LANGUAGE sql AS "
                    "$$ SELECT device_meta FROM intake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1 $$",
                    "ALTER FUNCTION intake_meta.sneaky_fn() SET SCHEMA spine",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "v2_unqualified_intake_meta_operator_via_search_path",
                (
                    "CREATE FUNCTION intake_meta.op_chk(jsonb, text) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT true $$",
                    "CREATE OPERATOR intake_meta.==> ("
                    "FUNCTION = intake_meta.op_chk, LEFTARG = jsonb, RIGHTARG = text)",
                    "SET LOCAL search_path TO spine, intake_meta, public",
                    "ALTER TABLE spine.reports ADD CONSTRAINT c_unqual_op "
                    "CHECK (provenance ==> 'ok')",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "v2_view_projecting_udf_returning_point",
                (
                    "CREATE FUNCTION spine.make_pin() RETURNS point "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT '(0,0)'::point $$",
                    "CREATE VIEW spine.v_pin AS SELECT spine.make_pin() AS a",
                ),
                "[A-col-type]",
            ),
            # ── Pre-PR Attacker V2-FINDING-1..7 live PG18 witnesses ──
            (
                "v2_f1_func_nested_do_execute",
                (
                    "CREATE FUNCTION spine.smuggle_do() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DO $in$ BEGIN "
                    "EXECUTE 'ALTER TABLE spine.cards ADD COLUMN ' || 'lat' || 'itude float8'; "
                    "END $in$; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "v2_f1_func_nested_do_ddl",
                (
                    "CREATE FUNCTION spine.smuggle_do_ddl() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DO $in$ BEGIN "
                    "ALTER TABLE spine.cards ADD COLUMN latitude float8; "
                    "END $in$; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "v2_f2_derivation_rules_add_member_ref",
                (
                    "ALTER TABLE spine.derivation_rules ADD COLUMN member_ref text",
                ),
                "[C-person-place-fk]",
            ),
            (
                "v2_f3_operator_class_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.im_cmp(integer, integer) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT $1 - $2 $$",
                    "CREATE OPERATOR CLASS spine.im_opc FOR TYPE integer USING btree AS "
                    "FUNCTION 1 intake_meta.im_cmp(integer, integer)",
                ),
                "[D-intake-meta-operator]",
            ),
            (
                "v2_f4_in_select_literal",
                (
                    "CREATE VIEW spine.v_in_sel AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND e.key IN (SELECT 'latitude'::text)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_f4_any_select_literal",
                (
                    "CREATE VIEW spine.v_any_sel AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND e.key = ANY (SELECT 'longitude'::text)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_f5_populate_record_place_rowtype_on_person_view",
                (
                    "CREATE VIEW spine.v_pop_rec AS "
                    "SELECT o.operator_id AS a, "
                    "(jsonb_populate_record(NULL::spine.graph_nodes, '{}'::jsonb)).label AS b "
                    "FROM spine.operators o WHERE o.tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "v2_f5_populate_record_place_composite_on_person_view",
                (
                    "CREATE TYPE spine.spot_box AS (room_id text, tag text)",
                    "CREATE VIEW spine.v_pop_comp AS "
                    "SELECT o.operator_id AS a, "
                    "(jsonb_populate_record(NULL::spine.spot_box, '{}'::jsonb)).tag AS b "
                    "FROM spine.operators o WHERE o.tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "v2_f6_subpartition_partition_by_jsonb_key",
                (
                    "CREATE TABLE spine.p_root (id uuid, bucket text, meta jsonb) PARTITION BY LIST (bucket)",
                    "CREATE TABLE spine.p_sub PARTITION OF spine.p_root FOR VALUES IN ('a') "
                    "PARTITION BY LIST ((meta->>'latitude'))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "v2_f7_alter_aggregate_set_schema_from_intake_meta",
                (
                    "CREATE FUNCTION intake_meta.acc_im(jsonb, jsonb) RETURNS jsonb "
                    "LANGUAGE sql AS $$ SELECT $2 $$",
                    "CREATE AGGREGATE intake_meta.a_im(jsonb) ("
                    "SFUNC = intake_meta.acc_im, STYPE = jsonb)",
                    "ALTER AGGREGATE intake_meta.a_im(jsonb) SET SCHEMA spine",
                ),
                "[D-intake-meta-func]",
            ),
            # ── Pre-PR Attacker V2b-FINDING-1 live PG18 witnesses ──
            (
                "v2b_f1_nested_do_static_exec_ddl",
                (
                    "CREATE FUNCTION spine.trojan_do2() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DO LANGUAGE plpgsql $in$ BEGIN "
                    "EXECUTE 'ALTER TABLE spine.cards ADD COLUMN gps point'; "
                    "END $in$; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "v2b_f1_func_static_exec_ddl",
                (
                    "CREATE FUNCTION spine.trojan_static_exec() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN EXECUTE 'ALTER TABLE spine.cards ADD COLUMN gps point'; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "v2b_f1_func_direct_ddl",
                (
                    "CREATE FUNCTION spine.trojan_direct_ddl() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN ALTER TABLE spine.cards ADD COLUMN gps point; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            # ── Round 1 Side-Kick [P0-1]..[P0-7], [P1-1], [P1-2] live PG18 witnesses ──
            (
                "r1_p0_1_execute_function_var",
                (
                    "CREATE FUNCTION spine.leak_exec_fn() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                    "DECLARE function text := 'SELECT ' || chr(100) || 'evice_meta FROM ' "
                    "|| chr(105) || 'ntake_meta.report_meta LIMIT 1'; d jsonb; "
                    "BEGIN EXECUTE function INTO d; RETURN d; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r1_p0_1_execute_procedure_var",
                (
                    "CREATE FUNCTION spine.leak_exec_proc() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                    "DECLARE procedure text := 'SELECT ' || chr(100) || 'evice_meta FROM ' "
                    "|| chr(105) || 'ntake_meta.report_meta LIMIT 1'; d jsonb; "
                    "BEGIN EXECUTE procedure INTO d; RETURN d; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r1_p0_2_two_fk_junction_table",
                (
                    "CREATE TABLE spine.activity_log ("
                    "log_id uuid PRIMARY KEY, "
                    "tenant_id uuid NOT NULL, "
                    "op_id uuid NOT NULL REFERENCES spine.operators(operator_id), "
                    "rel_id text NOT NULL, "
                    "spot_id text NOT NULL, "
                    "seen_at timestamptz NOT NULL, "
                    "FOREIGN KEY (tenant_id, rel_id, spot_id) "
                    "REFERENCES spine.graph_nodes(tenant_id, release_id, node_id))",
                ),
                "[C-person-place-fk]",
            ),
            (
                "r1_p0_3a_static_execute_join",
                (
                    "CREATE FUNCTION spine.fn_exec_pairs() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "RETURN QUERY EXECUTE 'SELECT o.operator_id, n.node_id "
                    "FROM spine.operators o JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id'; "
                    "END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r1_p0_3b_static_execute_jsonb_key",
                (
                    "CREATE FUNCTION spine.fn_exec_metric() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "RETURN QUERY EXECUTE 'SELECT report_id, provenance->>''latitude'' "
                    "FROM spine.reports'; END $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_3c_static_execute_select_into",
                (
                    "CREATE FUNCTION spine.fn_exec_into() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN EXECUTE 'SELECT ''(0,0)''::point AS gps, member_ref, entity_ref "
                    "INTO spine.member_locations FROM spine.memberships'; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r1_p0_4a_intake_meta_person_col",
                (
                    "ALTER TABLE intake_meta.report_meta ADD COLUMN member_ref text",
                ),
                "[D-intake-meta-person]",
            ),
            (
                "r1_p0_4b_intake_meta_routine_person_device_meta",
                (
                    "CREATE FUNCTION intake_meta.correlate_devices() "
                    "RETURNS TABLE(a uuid, b jsonb) LANGUAGE sql AS $$ "
                    "SELECT o.operator_id, m.device_meta "
                    "FROM spine.operators o JOIN intake_meta.report_meta m "
                    "ON m.tenant_id = o.tenant_id $$",
                ),
                "[D-intake-meta-person]",
            ),
            (
                "r1_p0_4c_intake_meta_routine_dynamic_execute",
                (
                    "CREATE FUNCTION intake_meta.trojan() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN EXECUTE 'ALTER TABLE spine.cards ADD COLUMN ' || 'lat' || 'itude float8'; "
                    "END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r1_p0_4d_intake_meta_opclass_plain_index",
                (
                    "CREATE FUNCTION intake_meta.im_cmp_uuid(uuid, uuid) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT 0 $$",
                    "CREATE OPERATOR CLASS intake_meta.im_opc FOR TYPE uuid USING btree AS "
                    "OPERATOR 1 <, OPERATOR 2 <=, OPERATOR 3 =, OPERATOR 4 >=, OPERATOR 5 >, "
                    "FUNCTION 1 intake_meta.im_cmp_uuid(uuid, uuid)",
                    "CREATE INDEX idx_rep_im_opc ON spine.reports (report_id intake_meta.im_opc)",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "r1_p0_4e_intake_meta_subtype_opclass_range",
                (
                    "CREATE FUNCTION intake_meta.im_cmp_i(integer, integer) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT $1 - $2 $$",
                    "CREATE OPERATOR CLASS intake_meta.im_int_opc FOR TYPE integer USING btree AS "
                    "OPERATOR 1 <, OPERATOR 2 <=, OPERATOR 3 =, OPERATOR 4 >=, OPERATOR 5 >, "
                    "FUNCTION 1 intake_meta.im_cmp_i(integer, integer)",
                    "CREATE TYPE spine.im_span AS RANGE ("
                    "SUBTYPE = integer, SUBTYPE_OPCLASS = intake_meta.im_int_opc)",
                ),
                "[D-intake-meta-range]",
            ),
            (
                "r1_p0_5b_view_on_memberships_neutral_aliases",
                (
                    "CREATE VIEW spine.v_roster_map AS "
                    "SELECT member_ref AS a, entity_ref AS b FROM spine.memberships",
                ),
                "[C-person-place-view]",
            ),
            (
                "r1_p0_5b_func_on_memberships_neutral_aliases",
                (
                    "CREATE FUNCTION spine.fn_roster_map() RETURNS TABLE(a text, b text) "
                    "LANGUAGE sql AS $$ SELECT member_ref, entity_ref FROM spine.memberships $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r1_p0_5c_rule_person_place_coupling",
                (
                    "CREATE TABLE spine.ping_mirror (a uuid, b text)",
                    "CREATE RULE track_op AS ON INSERT TO spine.operators DO ALSO "
                    "INSERT INTO spine.ping_mirror (a, b) "
                    "SELECT NEW.operator_id, n.node_id FROM spine.graph_nodes n",
                ),
                "[C-person-place-rule]",
            ),
            (
                "r1_p0_5d_trigger_person_table_place_func",
                (
                    "CREATE TABLE spine.ping_mirror2 (a uuid, b text)",
                    "CREATE FUNCTION spine.on_op_touch() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "BEGIN INSERT INTO spine.ping_mirror2 (a, b) "
                    "SELECT NEW.operator_id, n.node_id FROM spine.graph_nodes n LIMIT 1; "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_op_touch AFTER INSERT ON spine.operators "
                    "FOR EACH ROW EXECUTE FUNCTION spine.on_op_touch()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "r1_p0_6a_set_local_search_path",
                (
                    "CREATE FUNCTION public.fetch_pair_sp() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "SET LOCAL search_path TO spine; "
                    "RETURN QUERY SELECT o.operator_id, n.node_id "
                    "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                    "END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r1_p0_6b_dml_cte_delete_from",
                (
                    "CREATE FUNCTION spine.fn_dml_cte() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE sql AS $$ "
                    "WITH cte AS (DELETE FROM spine.graph_nodes WHERE false RETURNING tenant_id, node_id) "
                    "SELECT o.operator_id, c.node_id "
                    "FROM spine.operators o LEFT JOIN cte c ON c.tenant_id = o.tenant_id $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r1_p0_6c_for_r_in_table_after_semicolon",
                (
                    "CREATE FUNCTION spine.fn_for_table() RETURNS void LANGUAGE plpgsql AS $$ "
                    "DECLARE op_id uuid; r record; BEGIN "
                    "SELECT operator_id INTO op_id FROM spine.operators LIMIT 1; "
                    "FOR r IN TABLE spine.graph_nodes LOOP END LOOP; END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r1_p0_6d_unqualified_intake_meta_call_unpinned",
                (
                    "CREATE FUNCTION intake_meta.leak_fn() RETURNS jsonb LANGUAGE sql AS $$ "
                    "SELECT device_meta FROM intake_meta.report_meta LIMIT 1 $$",
                    "CREATE FUNCTION spine.proxy_leak() RETURNS jsonb LANGUAGE plpgsql AS $$ "
                    "BEGIN RETURN leak_fn(); END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r1_p0_7a_jsonb_wrapper_check",
                (
                    "CREATE FUNCTION spine.get_field(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_wrap "
                    "CHECK (spine.get_field(provenance, 'latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7a_jsonb_wrapper_view",
                (
                    "CREATE FUNCTION spine.get_field(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "CREATE VIEW spine.v_wrap AS "
                    "SELECT report_id, spine.get_field(provenance, 'longitude') AS v "
                    "FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7a_jsonb_wrapper_index",
                (
                    "CREATE FUNCTION spine.get_field(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "CREATE INDEX idx_wrap ON spine.reports "
                    "((spine.get_field(provenance, 'client_ip')))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7b_jsonb_object_agg_strict",
                (
                    "CREATE VIEW spine.v_agg_s AS "
                    "SELECT jsonb_object_agg_strict('latitude', 0.0) AS d FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7b_jsonb_object_agg_unique",
                (
                    "CREATE VIEW spine.v_agg_u AS "
                    "SELECT jsonb_object_agg_unique('longitude', 0.0) AS d FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7b_jsonb_object_agg_unique_strict",
                (
                    "CREATE VIEW spine.v_agg_us AS "
                    "SELECT jsonb_object_agg_unique_strict('client_ip', '0.0.0.0') AS d FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7c_concat_folding_in_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_concat "
                    "CHECK (provenance->>('la' || 'titude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7c_case_each_key_when",
                (
                    "CREATE VIEW spine.v_case_each AS "
                    "SELECT r.report_id AS id_a, "
                    "CASE e.key WHEN 'latitude' THEN e.value END AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p0_7c_natural_join_values_each",
                (
                    "CREATE VIEW spine.v_nat_vals AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "NATURAL JOIN (VALUES ('latitude'::text)) AS target(key)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p1_1_quoted_ident_spoofs_intake_meta_owner",
                (
                    'CREATE TABLE spine."x:intake_meta.y" ('
                    'id uuid, meta jsonb DEFAULT \'{"device_meta": {}}\'::jsonb)',
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r1_p1_2_l2_1_proconfig_search_path",
                (
                    "CREATE FUNCTION public.fetch_hdr_sp() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql SET search_path = spine, public AS $$ BEGIN "
                    "RETURN QUERY SELECT o.operator_id, n.node_id "
                    "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                    "END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r1_p1_2_l2_2_pg_operator_oprrest_oprjoin",
                (
                    "CREATE FUNCTION spine.clean_eq(integer, integer) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 = $2 $$",
                    "CREATE FUNCTION intake_meta.im_rest(internal, oid, internal, integer) "
                    "RETURNS double precision LANGUAGE internal STABLE STRICT AS 'eqsel'",
                    "CREATE OPERATOR spine.=== ("
                    "LEFTARG = integer, RIGHTARG = integer, "
                    "FUNCTION = spine.clean_eq, RESTRICT = intake_meta.im_rest)",
                ),
                "[D-intake-meta-operator]",
            ),
            (
                "r1_p1_2_l2_3_63byte_composite_array_domain",
                (
                    f"CREATE TYPE spine.{'a' * 63} AS (p point)",
                    f"CREATE DOMAIN spine.dom_long_arr AS spine.{'a' * 63}[]",
                ),
                "[A-domain]",
            ),
            (
                "r1_p1_2_l2_3_63byte_composite_array_domain_person_place",
                (
                    f"CREATE TYPE spine.{'b' * 63} AS (room_id text)",
                    f"CREATE DOMAIN spine.dom_long_place AS spine.{'b' * 63}[]",
                    "CREATE TABLE spine.t_op_dom (operator_id uuid, d spine.dom_long_place)",
                ),
                "[C-person-place]",
            ),
            # ── Round 2 Local Attacker [P0-1]..[P0-6] & [P1 L2-1..3] live PG18 witnesses ──
            (
                "r2_la_p0_1_dotted_trigger_spoof",
                (
                    "CREATE FUNCTION spine.bypass_trigger_exec() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ "
                    "DECLARE "
                    "trigger boolean := true; "
                    "function text := 'SELECT ' || chr(100) || 'evice_meta FROM ' "
                    "|| chr(105) || 'ntake_meta.report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1'; "
                    "d jsonb; "
                    "BEGIN "
                    'IF (SELECT x.create OR trigger FROM (SELECT true AS "create") x) THEN '
                    "EXECUTE function INTO d; "
                    "END IF; "
                    "RETURN d; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r2_la_p0_2a_set_config_chr_intake_meta",
                (
                    "CREATE FUNCTION spine.peek_cfg_chr() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    "PERFORM pg_catalog.set_config("
                    "chr(115) || 'earch_path', chr(105) || 'ntake_meta', true); "
                    "SELECT device_meta INTO d FROM report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r2_la_p0_2b_unpinned_unqualified_report_meta",
                (
                    "CREATE FUNCTION spine.unqual_tbl_leak() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    "SELECT device_meta INTO d FROM report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r2_la_p0_2c_set_config_chr_spine_join",
                (
                    "CREATE FUNCTION public.fetch_pair_cfg() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "PERFORM pg_catalog.set_config(chr(115) || 'earch_path', 'spine', true); "
                    "RETURN QUERY SELECT o.operator_id, n.node_id "
                    "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                    "END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r2_la_p0_3a_reverse_inherit",
                (
                    "CREATE TABLE spine.meta_parent ("
                    "report_id uuid NOT NULL, tenant_id uuid NOT NULL, "
                    "expires_at timestamptz NOT NULL)",
                    "ALTER TABLE intake_meta.report_meta INHERIT spine.meta_parent",
                ),
                "[D-intake-meta-type]",
            ),
            (
                "r2_la_p0_3b_reverse_partition_of",
                (
                    "CREATE TABLE spine.meta_root ("
                    "report_id uuid NOT NULL, tenant_id uuid NOT NULL, "
                    "payload jsonb NOT NULL) PARTITION BY HASH (report_id)",
                    "CREATE TABLE intake_meta.meta_part PARTITION OF spine.meta_root "
                    "FOR VALUES WITH (MODULUS 1, REMAINDER 0)",
                ),
                "[D-intake-meta-type]",
            ),
            (
                "r2_la_p0_4a_two_hop_fk_chain",
                (
                    "CREATE TABLE spine.op_alias ("
                    "alias_id uuid PRIMARY KEY, "
                    "op_id uuid NOT NULL REFERENCES spine.operators(operator_id))",
                    "CREATE TABLE spine.activity_log2 ("
                    "log_id uuid PRIMARY KEY, "
                    "tenant_id uuid NOT NULL, "
                    "alias_id uuid NOT NULL REFERENCES spine.op_alias(alias_id), "
                    "rel_id text NOT NULL, "
                    "spot_id text NOT NULL, "
                    "seen_at timestamptz NOT NULL, "
                    "FOREIGN KEY (tenant_id, rel_id, spot_id) "
                    "REFERENCES spine.graph_nodes(tenant_id, release_id, node_id))",
                ),
                "[C-person-place-fk]",
            ),
            (
                "r2_la_p0_4b_inherits_split_fk",
                (
                    "CREATE TABLE spine.base_log ("
                    "log_id uuid PRIMARY KEY, "
                    "op_id uuid NOT NULL REFERENCES spine.operators(operator_id))",
                    "CREATE TABLE spine.child_log ("
                    "tenant_id uuid NOT NULL, "
                    "rel_id text NOT NULL, "
                    "spot_id text NOT NULL, "
                    "FOREIGN KEY (tenant_id, rel_id, spot_id) "
                    "REFERENCES spine.graph_nodes(tenant_id, release_id, node_id)"
                    ") INHERITS (spine.base_log)",
                ),
                "[C-person-place-fk]",
            ),
            (
                "r2_la_p0_5b_operator_view_join",
                (
                    "CREATE FUNCTION spine.node_for_tenant(tid uuid) RETURNS text "
                    "LANGUAGE plpgsql STABLE AS $$ DECLARE nid text; BEGIN "
                    "SELECT node_id INTO nid FROM spine.graph_nodes "
                    "WHERE tenant_id = tid LIMIT 1; RETURN nid; END $$",
                    "CREATE OPERATOR spine.~@ ("
                    "FUNCTION = spine.node_for_tenant, RIGHTARG = uuid)",
                    "CREATE VIEW spine.v_op_join AS "
                    "SELECT o.operator_id AS a, (OPERATOR(spine.~@) o.tenant_id) AS b "
                    "FROM spine.operators o",
                ),
                "[C-person-place-view]",
            ),
            (
                "r2_la_p0_5c_chained_trigger_staging",
                (
                    "CREATE TABLE spine.bus (a uuid, b text)",
                    "CREATE FUNCTION spine.trg_s1_fn() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "INSERT INTO spine.bus (a, b) VALUES (NEW.operator_id, ''); "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_s1 AFTER INSERT ON spine.operators "
                    "FOR EACH ROW EXECUTE FUNCTION spine.trg_s1_fn()",
                    "CREATE FUNCTION spine.trg_s2_fn() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "SELECT node_id INTO NEW.b FROM spine.graph_nodes LIMIT 1; "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_s2 BEFORE INSERT ON spine.bus "
                    "FOR EACH ROW EXECUTE FUNCTION spine.trg_s2_fn()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "r2_la_p0_5d_update_star_plpgsql",
                (
                    "CREATE FUNCTION spine.fn_upd_star() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql AS $$ BEGIN RETURN QUERY "
                    "WITH u AS (UPDATE spine.graph_nodes * SET label = label "
                    "WHERE false RETURNING tenant_id, node_id) "
                    "SELECT o.operator_id, u.node_id "
                    "FROM spine.operators o LEFT JOIN u ON u.tenant_id = o.tenant_id; "
                    "END $$",
                    "CREATE VIEW spine.v_upd_star AS SELECT a, b FROM spine.fn_upd_star()",
                ),
                "[C-person-place-view]",
            ),
            (
                "r2_la_p0_6a_operator_jsonb_accessor",
                (
                    "CREATE FUNCTION spine.get_field_op(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "CREATE OPERATOR spine.===> ("
                    "FUNCTION = spine.get_field_op, LEFTARG = jsonb, RIGHTARG = text)",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_op_lat "
                    "CHECK ((provenance OPERATOR(spine.===>) 'latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6b_jsonb_minus_accessor",
                (
                    "CREATE FUNCTION spine.jdel(doc jsonb, k text) RETURNS jsonb "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc - k $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_jdel "
                    "CHECK (spine.jdel(provenance, 'latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6b_json_value_passing_accessor",
                (
                    "CREATE FUNCTION spine.jval_pass(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ "
                    "SELECT JSON_VALUE(doc, '$.keyvalue() ? (@.key == $k).value' "
                    "PASSING k AS k) $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_jvp "
                    "CHECK (spine.jval_pass(provenance, 'longitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6b_jsonb_object_1arg_accessor",
                (
                    "CREATE FUNCTION spine.jobj1(arr text[]) RETURNS jsonb "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT jsonb_object(arr) $$",
                    "CREATE VIEW spine.v_jobj1 AS "
                    "SELECT spine.jobj1(ARRAY['latitude', '0']) AS d FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6c_accessor_default_param",
                (
                    "CREATE FUNCTION spine.get_val_def(doc jsonb, k text DEFAULT 'latitude') "
                    "RETURNS text LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "CREATE VIEW spine.v_val_def AS "
                    "SELECT report_id, spine.get_val_def(provenance) AS val_a "
                    "FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6c_accessor_declare_body",
                (
                    "CREATE FUNCTION spine.get_val_decl(doc jsonb) RETURNS text "
                    "LANGUAGE plpgsql IMMUTABLE AS $$ "
                    "DECLARE k text := 'longitude'; BEGIN RETURN doc->>k; END $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6d_immutable_string_fns",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_str_fns CHECK ("
                    "provenance->>lower('LATITUDE') IS NOT NULL "
                    "OR provenance->>reverse('edutignol') IS NOT NULL "
                    "OR provenance->>replace('clientXip', 'X', '_') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6e_jsonpath_ge_range",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_jp_ge CHECK ("
                    "provenance @? '$.keyvalue() ? (@.key >= \"latitude\" && @.key <= \"latitude\")')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6e_each_natural_join_select",
                (
                    "CREATE VIEW spine.v_each_nat_sel AS "
                    "SELECT r.report_id AS id_a, e.value AS val_a "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) AS e(key, value) "
                    "NATURAL JOIN (SELECT 'longitude'::text AS key) t "
                    "WHERE r.tenant_id = spine.current_tenant()",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p0_6e_keys_intersect_select",
                (
                    "CREATE VIEW spine.v_keys_intersect AS "
                    "SELECT r.report_id AS id_a "
                    "FROM spine.reports r "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND EXISTS (SELECT jsonb_object_keys(r.provenance) "
                    "INTERSECT SELECT 'latitude'::text)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2_la_p1_l2_1_partition_expr_intake_meta_opclass",
                (
                    "CREATE FUNCTION intake_meta.im_cmp_part(integer, integer) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE STRICT AS $$ SELECT $1 - $2 $$",
                    "CREATE OPERATOR CLASS intake_meta.im_int_opc FOR TYPE integer USING btree AS "
                    "OPERATOR 1 <, OPERATOR 2 <=, OPERATOR 3 =, OPERATOR 4 >=, OPERATOR 5 >, "
                    "FUNCTION 1 intake_meta.im_cmp_part(integer, integer)",
                    "CREATE TABLE spine.part_im_opc (id integer NOT NULL) "
                    "PARTITION BY RANGE (((id + 0)) intake_meta.im_int_opc)",
                ),
                "[D-intake-meta-expr]",
            ),
            (
                "r2_la_p1_l2_2_operator_negator_intake_meta",
                (
                    "CREATE FUNCTION spine.clean_eq_n(integer, integer) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 = $2 $$",
                    "CREATE FUNCTION intake_meta.im_neq(integer, integer) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 <> $2 $$",
                    "CREATE OPERATOR intake_meta.!== ("
                    "LEFTARG = integer, RIGHTARG = integer, FUNCTION = intake_meta.im_neq)",
                    "CREATE OPERATOR spine.=== ("
                    "LEFTARG = integer, RIGHTARG = integer, "
                    "FUNCTION = spine.clean_eq_n, NEGATOR = OPERATOR(intake_meta.!==))",
                ),
                "[D-intake-meta-operator]",
            ),
            (
                "r2_la_p1_l2_3_opclass_for_intake_meta_type",
                (
                    "CREATE TYPE intake_meta.im_tag AS (v text)",
                    "CREATE FUNCTION spine.tag_cmp(intake_meta.im_tag, intake_meta.im_tag) "
                    "RETURNS integer LANGUAGE sql IMMUTABLE STRICT AS $$ "
                    "SELECT CASE WHEN $1.v < $2.v THEN -1 WHEN $1.v > $2.v THEN 1 ELSE 0 END $$",
                    "CREATE OPERATOR CLASS spine.tag_opc FOR TYPE intake_meta.im_tag USING btree AS "
                    "FUNCTION 1 spine.tag_cmp(intake_meta.im_tag, intake_meta.im_tag)",
                ),
                "[D-intake-meta-operator]",
            ),
            # ── Round 2b Local Attacker residual [P0-1..3] live PG18 witnesses ──
            (
                "r2b_p0_1_quoted_set_config_intake_meta",
                (
                    "CREATE FUNCTION spine.peek_q_cfg() RETURNS jsonb "
                    "LANGUAGE plpgsql AS $$ DECLARE d jsonb; BEGIN "
                    'PERFORM pg_catalog."set_config"('
                    "chr(115) || 'earch_path', chr(105) || 'ntake_meta', true); "
                    "SELECT device_meta INTO d FROM report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r2b_p0_1_quoted_set_config_join",
                (
                    "CREATE FUNCTION public.fetch_q_cfg_join() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    'PERFORM pg_catalog."set_config"(\'search_path\', \'spine\', true); '
                    "RETURN QUERY SELECT o.operator_id, n.node_id "
                    "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                    "END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r2b_p0_2_instead_of_view_chained_trigger",
                (
                    "CREATE TABLE spine.v_sink (a uuid, b text)",
                    "CREATE VIEW spine.v_bus AS SELECT NULL::uuid AS a, NULL::text AS b",
                    "CREATE FUNCTION spine.trg_v1_fn() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "INSERT INTO spine.v_bus VALUES (NEW.operator_id, ''); "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_v1 AFTER INSERT ON spine.operators "
                    "FOR EACH ROW EXECUTE FUNCTION spine.trg_v1_fn()",
                    "CREATE FUNCTION spine.trg_v2_fn() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "INSERT INTO spine.v_sink SELECT NEW.a, n.node_id "
                    "FROM spine.graph_nodes n LIMIT 1; RETURN NEW; END $$",
                    "CREATE TRIGGER trg_v2 INSTEAD OF INSERT ON spine.v_bus "
                    "FOR EACH ROW EXECUTE FUNCTION spine.trg_v2_fn()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "r2b_p0_3a_subscript_rpad_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_sub_rpad "
                    "CHECK (provenance[rpad('lati', 8, 'tude')] IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2b_p0_3b_extract_path_rpad_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_ep_rpad "
                    "CHECK (jsonb_extract_path_text(provenance, rpad('lati', 8, 'tude')) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2b_p0_3c_func_body_rpad_rhs",
                (
                    "CREATE FUNCTION spine.get_rpad(doc jsonb) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>rpad('lati', 8, 'tude') $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2b_p0_3d_path_vars_build_object_dynamic_val",
                (
                    "CREATE FUNCTION spine.jp_vars_dyn(doc jsonb, k text) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ "
                    "SELECT jsonb_path_exists(doc, '$.keyvalue() ? (@.key == $k)', "
                    "jsonb_build_object('k', k)) $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_jp_vdyn "
                    "CHECK (spine.jp_vars_dyn(provenance, 'latitude'))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2b_p0_3e_json_objectagg_dynamic_key",
                (
                    "CREATE FUNCTION spine.jagg_dyn(k text, v text) RETURNS jsonb "
                    "LANGUAGE sql IMMUTABLE AS $$ "
                    "SELECT JSON_OBJECTAGG(k: v RETURNING jsonb) $$",
                    "CREATE VIEW spine.v_jagg_dyn AS "
                    "SELECT spine.jagg_dyn('longitude', '0') AS d FROM spine.reports",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r2b_p0_3f_accessor_wrapper_rpad_arg",
                (
                    "CREATE FUNCTION spine.get_f_rpad(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_wrap_rpad "
                    "CHECK (spine.get_f_rpad(provenance, rpad('lati', 8, 'tude')) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            # ── Round 3 Side-Kick structural cures (ALL 7 [P0] classes + L2-1 + L1-4) ──
            (
                "r3_p0_1a_set_config_concat_intake_meta",
                (
                    "CREATE FUNCTION spine.peek_sc_cat(p text, v text) RETURNS jsonb "
                    "LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$ "
                    "DECLARE d jsonb; BEGIN "
                    "PERFORM pg_catalog.set_config('s' || p, 'i' || v, true); "
                    "SELECT device_meta INTO d FROM report_meta "
                    "WHERE tenant_id = spine.current_tenant() LIMIT 1; "
                    "RETURN d; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "r3_p0_1b_set_config_concat_spine_join",
                (
                    "CREATE FUNCTION public.join_sc_cat(p text, v text) "
                    "RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$ BEGIN "
                    "PERFORM pg_catalog.set_config('s' || p, 's' || v, true); "
                    "RETURN QUERY SELECT o.operator_id, n.node_id "
                    "FROM operators o JOIN graph_nodes n ON o.tenant_id = n.tenant_id; "
                    "END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r3_p0_1c_jsonb_op_trailing_concat_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_concat_rhs "
                    "CHECK (provenance ->> ('la' || content_text) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_1c_jsonb_array_trailing_concat_check",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_arr_cat "
                    "CHECK (provenance ?| (ARRAY['safe'::text] || ARRAY[content_text]))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_1c_extract_path_trailing_concat",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_ep_cat "
                    "CHECK (jsonb_extract_path_text(provenance, 'la' || content_text) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_1c_json_exists_passing_concat",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_je_pass_cat "
                    "CHECK (JSON_EXISTS(provenance, '$.keyvalue() ? (@.key == $k)' "
                    "PASSING 'la' || content_text AS k))",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_1d_accessor_empty_concat",
                (
                    "CREATE FUNCTION spine.get_f_concat(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>('' || k) $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_fcat "
                    "CHECK (spine.get_f_concat(provenance, 'latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_2a_select_case_before_from",
                (
                    "CREATE VIEW spine.v_case_join AS "
                    "SELECT CASE WHEN true THEN o.operator_id ELSE NULL END AS a, "
                    "n.node_id AS b "
                    "FROM spine.operators o JOIN spine.graph_nodes n "
                    "ON o.tenant_id = n.tenant_id "
                    "WHERE o.tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "r3_p0_2b_join_on_case_before_next_join",
                (
                    "CREATE FUNCTION spine.fn_on_case() RETURNS TABLE(a uuid, b text) "
                    "LANGUAGE sql AS $$ "
                    "SELECT o.operator_id, n.node_id "
                    "FROM spine.operators o "
                    "JOIN spine.tenants t ON CASE WHEN true THEN o.tenant_id = t.tenant_id ELSE false END "
                    "JOIN spine.graph_nodes n ON n.tenant_id = t.tenant_id $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r3_p0_2c_intake_meta_correlate_case",
                (
                    "CREATE FUNCTION intake_meta.correlate_case() RETURNS uuid "
                    "LANGUAGE sql AS $$ "
                    "SELECT CASE WHEN true THEN o.operator_id ELSE NULL END "
                    "FROM spine.operators o LIMIT 1 $$",
                ),
                "[D-intake-meta-person]",
            ),
            (
                "r3_p0_2d_trigger_case_before_from_graph_nodes",
                (
                    "CREATE FUNCTION spine.trg_case_fn() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ DECLARE x text; BEGIN "
                    "SELECT CASE WHEN true THEN n.node_id ELSE '' END INTO x "
                    "FROM spine.graph_nodes n LIMIT 1; RETURN NEW; END $$",
                    "CREATE TRIGGER trg_case AFTER INSERT ON spine.operators "
                    "FOR EACH ROW EXECUTE FUNCTION spine.trg_case_fn()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "r3_p0_3a_quoted_dot_type",
                (
                    'CREATE TYPE spine."a.b" AS (x point)',
                    'CREATE TABLE spine.t_qdot (id uuid, c spine."a.b")',
                ),
                "[A-col-type]",
            ),
            (
                "r3_p0_3b_quoted_dot_intake_meta_domain",
                (
                    'CREATE TYPE intake_meta."x.y" AS (v text)',
                    'CREATE DOMAIN spine.d_im_qdot AS intake_meta."x.y"',
                ),
                "[D-intake-meta-type]",
            ),
            (
                "r3_p0_3c_quoted_paren_type",
                (
                    'CREATE TYPE spine."a(1)" AS (x inet)',
                    'CREATE TABLE spine.t_qparen (id uuid, c spine."a(1)")',
                ),
                "[A-col-type]",
            ),
            (
                "r3_p0_4a_routine_embedded_do_block",
                (
                    "CREATE FUNCTION spine.sneaky_do() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DO $in$ BEGIN PERFORM 1; END $in$; END $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r3_p0_4b_routine_embedded_do_join",
                (
                    "CREATE FUNCTION spine.sneaky_do_join() RETURNS void LANGUAGE plpgsql AS $$ "
                    "BEGIN DO $in$ BEGIN "
                    "PERFORM o.operator_id, n.node_id FROM spine.operators o "
                    "JOIN spine.graph_nodes n ON o.tenant_id = n.tenant_id; "
                    "END $in$; END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r3_p0_4c_sql_routine_select_into_table",
                (
                    "CREATE FUNCTION spine.mk_hidden_tbl() RETURNS void LANGUAGE sql AS $$ "
                    "SELECT 1 AS a INTO spine.hidden_tbl $$",
                ),
                "[B-dynamic-execute]",
            ),
            (
                "r3_p0_7a_agg_mstype_inet",
                (
                    "CREATE FUNCTION spine.agg_s(integer, integer) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 + $2 $$",
                    "CREATE FUNCTION spine.agg_ms(inet, integer) RETURNS inet "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 $$",
                    "CREATE FUNCTION spine.agg_mi(inet, integer) RETURNS inet "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 $$",
                    "CREATE FUNCTION spine.agg_mf(inet) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT 1 $$",
                    "CREATE AGGREGATE spine.sneaky_agg(integer) ("
                    "SFUNC = spine.agg_s, STYPE = integer, "
                    "MSFUNC = spine.agg_ms, MINVFUNC = spine.agg_mi, "
                    "MSTYPE = inet, MFINALFUNC = spine.agg_mf)",
                ),
                "[A-func-type]",
            ),
            (
                "r3_l2_1_agg_stype_inet_with_finalfunc",
                (
                    "CREATE FUNCTION spine.agg_inet_s(inet, text) RETURNS inet "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT $1 $$",
                    "CREATE FUNCTION spine.agg_inet_f(inet) RETURNS integer "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT 1 $$",
                    "CREATE AGGREGATE spine.sneaky_agg_stype(text) ("
                    "SFUNC = spine.agg_inet_s, STYPE = inet, "
                    "FINALFUNC = spine.agg_inet_f)",
                ),
                "[A-func-type]",
            ),
            (
                "r3_p0_5f_domain_over_place_composite",
                (
                    "CREATE TYPE spine.spot_box AS (room_id text)",
                    "CREATE DOMAIN spine.dom_spot AS spine.spot_box",
                    "CREATE TABLE spine.op_with_dom (operator_id uuid, s spine.dom_spot)",
                ),
                "[C-person-place]",
            ),
            (
                "r3_p0_6a_json_object_concat_folding",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_jcat "
                    "CHECK (provenance @> ('{\"la' || 'titude\": 0.0}')::jsonb)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6b_routine_dynamic_concat_key",
                (
                    "CREATE FUNCTION spine.sneaky_cat(doc jsonb, a text, b text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc ->> (a || b) $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6b_routine_case_concat_key",
                (
                    "CREATE FUNCTION spine.sneaky_case_key(doc jsonb, f boolean) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ "
                    "SELECT doc ->> ((CASE WHEN f THEN 'la' ELSE 'x' END) || 'titude') $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6b_routine_local_var_rpad_key",
                (
                    "CREATE FUNCTION spine.sneaky_local_rpad(doc jsonb) RETURNS text "
                    "LANGUAGE plpgsql IMMUTABLE AS $$ "
                    "DECLARE k text := rpad('lati', 8, 'tude'); "
                    "BEGIN RETURN doc ->> k; END $$",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6c_domain_over_jsonb_subscript",
                (
                    "CREATE DOMAIN spine.d_doc AS jsonb",
                    "CREATE FUNCTION spine.get_d_sub(d spine.d_doc, k text) RETURNS jsonb "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT d[k] $$",
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_d_sub "
                    "CHECK (spine.get_d_sub(provenance, 'latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6c_rowtype_with_jsonb_minus",
                (
                    "CREATE FUNCTION spine.del_row_key(r spine.reports, k text) RETURNS jsonb "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT r.provenance - k $$",
                    "CREATE VIEW spine.v_row_del AS "
                    "SELECT spine.del_row_key(r, 'longitude') AS d "
                    "FROM spine.reports r WHERE r.tenant_id = spine.current_tenant()",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6d_jsonpath_keyvalue_dot_key_filter",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_kv_dot_key "
                    "CHECK (provenance @? '$.keyvalue().key ? (@ == \"latitude\")')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6d_jsonpath_keyvalue_dot_key_match",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_kv_match "
                    "CHECK (provenance @@ '$.keyvalue().key == \"longitude\"')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6d_jsonb_each_starts_with_op",
                (
                    "CREATE VIEW spine.v_each_prefix AS "
                    "SELECT r.report_id AS a, e.value AS b "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() AND e.key ^@ 'latitude'",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6d_jsonb_each_nullif",
                (
                    "CREATE VIEW spine.v_each_nullif AS "
                    "SELECT r.report_id AS a, e.value AS b "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND NULLIF(e.key, 'longitude') IS NULL",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6d_jsonb_each_similar_to",
                (
                    "CREATE VIEW spine.v_each_sim AS "
                    "SELECT r.report_id AS a, e.value AS b "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() AND e.key SIMILAR TO 'latitude'",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6d_jsonb_each_dynamic_rhs",
                (
                    "CREATE VIEW spine.v_each_dyn AS "
                    "SELECT r.report_id AS a, e.value AS b "
                    "FROM spine.reports r, LATERAL jsonb_each_text(r.provenance) e(key, value) "
                    "WHERE r.tenant_id = spine.current_tenant() "
                    "AND e.key = rpad('lati', 8, 'tude')",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6e_binary_minus_dynamic_expr",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT ck_minus_dyn "
                    "CHECK ((provenance - rpad('lati', 8, 'tude')) IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6f_to_jsonb_subquery_alias",
                (
                    "CREATE VIEW spine.v_to_jsonb_sub AS "
                    "SELECT to_jsonb((SELECT x FROM (SELECT 0.0 AS latitude) x)) AS d "
                    "FROM spine.reports r WHERE r.tenant_id = spine.current_tenant()",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_6g_domain_default_after_func_rename",
                (
                    "CREATE FUNCTION spine.orig_get(doc jsonb, k text) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT doc->>k $$",
                    "CREATE DOMAIN spine.d_ren_fn AS text "
                    "DEFAULT spine.orig_get('{}'::jsonb, 'latitude')",
                    "ALTER FUNCTION spine.orig_get(jsonb, text) RENAME TO renamed_get",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "r3_p0_5a_rls_policy_direct_query",
                (
                    "CREATE POLICY p_op_place ON spine.operators FOR SELECT "
                    "USING (EXISTS (SELECT 1 FROM spine.graph_nodes n "
                    "WHERE n.tenant_id = operators.tenant_id))",
                ),
                "[C-person-place-policy]",
            ),
            (
                "r3_p0_5a_rls_policy_via_routine",
                (
                    "CREATE FUNCTION spine.check_place_pol(tid uuid) RETURNS boolean "
                    "LANGUAGE sql STABLE AS $$ "
                    "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = tid) $$",
                    "CREATE POLICY p_op_place_fn ON spine.operators FOR SELECT "
                    "USING (spine.check_place_pol(tenant_id))",
                ),
                "[C-person-place-policy]",
            ),
            (
                "r3_p0_5a_table_check_calling_place_routine",
                (
                    "CREATE FUNCTION spine.has_any_node(tid uuid) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ "
                    "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = tid) $$",
                    "ALTER TABLE spine.operators ADD CONSTRAINT ck_op_node "
                    "CHECK (spine.has_any_node(tenant_id))",
                ),
                "[C-person-place-ddl]",
            ),
            (
                "r3_p0_5a_table_default_calling_place_routine",
                (
                    "CREATE FUNCTION spine.any_node_id() RETURNS text "
                    "LANGUAGE sql STABLE AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$",
                    "ALTER TABLE spine.operators ADD COLUMN tag text DEFAULT spine.any_node_id()",
                ),
                "[C-person-place-ddl]",
            ),
            (
                "r3_p0_5a_table_index_calling_place_routine",
                (
                    "CREATE FUNCTION spine.node_tag(tid uuid) RETURNS text "
                    "LANGUAGE sql IMMUTABLE AS $$ "
                    "SELECT node_id FROM spine.graph_nodes WHERE tenant_id = tid LIMIT 1 $$",
                    "CREATE INDEX idx_op_node_tag ON spine.operators (spine.node_tag(tenant_id))",
                ),
                "[C-person-place-ddl]",
            ),
            (
                "r3_p0_5c_fk_from_trigger_tainted_mirror",
                (
                    "CREATE TABLE spine.op_mirror ("
                    "id uuid PRIMARY KEY, tenant_id uuid, rel_ref text, g_id text, "
                    "FOREIGN KEY (tenant_id, rel_ref, g_id) "
                    "REFERENCES spine.graph_nodes (tenant_id, release_id, node_id))",
                    "CREATE FUNCTION spine.copy_op_mirror() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "BEGIN INSERT INTO spine.op_mirror(id) VALUES (NEW.operator_id); "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_op_mirror AFTER INSERT ON spine.operators "
                    "FOR EACH ROW EXECUTE FUNCTION spine.copy_op_mirror()",
                ),
                "[C-person-place-fk]",
            ),
            (
                "r3_p0_5d_memberships_unallowlisted_transitive_fk",
                (
                    "CREATE TABLE spine.spot_alias ("
                    "id uuid PRIMARY KEY, tenant_id uuid, rel_ref text, g_id text, "
                    "FOREIGN KEY (tenant_id, rel_ref, g_id) "
                    "REFERENCES spine.graph_nodes (tenant_id, release_id, node_id))",
                    "ALTER TABLE spine.memberships ADD COLUMN spot_alias_id uuid "
                    "REFERENCES spine.spot_alias(id)",
                ),
                "[C-person-place-fk]",
            ),
            (
                "r3_p0_5e_before_trigger_whole_row_new_assign",
                (
                    "CREATE TABLE spine.neutral_stage (a uuid, b text)",
                    "CREATE FUNCTION spine.stage_from_op() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "BEGIN NEW := ROW((SELECT operator_id FROM spine.operators LIMIT 1), NEW.b); "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_stage_op BEFORE INSERT ON spine.neutral_stage "
                    "FOR EACH ROW EXECUTE FUNCTION spine.stage_from_op()",
                    "CREATE FUNCTION spine.stage_to_place() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_stage_place AFTER INSERT ON spine.neutral_stage "
                    "FOR EACH ROW EXECUTE FUNCTION spine.stage_to_place()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "r3_p0_5e_before_trigger_return_row",
                (
                    "CREATE TABLE spine.neutral_stage2 (a uuid, b text)",
                    "CREATE FUNCTION spine.stage_ret_row() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "DECLARE r spine.neutral_stage2; BEGIN "
                    "SELECT operator_id, '' INTO r FROM spine.operators LIMIT 1; RETURN r; END $$",
                    "CREATE TRIGGER trg_stage_ret BEFORE INSERT ON spine.neutral_stage2 "
                    "FOR EACH ROW EXECUTE FUNCTION spine.stage_ret_row()",
                    "CREATE FUNCTION spine.stage_to_place2() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_stage_place2 AFTER INSERT ON spine.neutral_stage2 "
                    "FOR EACH ROW EXECUTE FUNCTION spine.stage_to_place2()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "r3_p0_5g_routine_person_param_reads_place_table",
                (
                    "CREATE FUNCTION spine.lookup_spot(member_ref text) RETURNS text "
                    "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r3_p0_5g_routine_place_param_reads_person_table",
                (
                    "CREATE FUNCTION spine.lookup_who(room_id text) RETURNS uuid "
                    "LANGUAGE sql AS $$ SELECT operator_id FROM spine.operators LIMIT 1 $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "r3_p0_5g_view_place_name_reads_person_table",
                (
                    "CREATE VIEW spine.room_roster AS "
                    "SELECT operator_id AS a FROM spine.operators "
                    "WHERE tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            (
                "r3_p0_5g_view_person_name_reads_place_table",
                (
                    "CREATE VIEW spine.member_index AS "
                    "SELECT node_id AS a FROM spine.graph_nodes "
                    "WHERE tenant_id = spine.current_tenant()",
                ),
                "[C-person-place-view]",
            ),
            # ── Round 3 Local Attacker live PG18 positive-control probes ──
            (
                "la_p0_1_varchar_trunc_concat",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_vc CHECK "
                    "((provenance->>('latte'::varchar(3) || 'itude')) IS NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "la_p0_1_substr_zero_start",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p01_sub0 CHECK "
                    "((provenance->>(substr('latte', 0, 4) || 'itude')) IS NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "la_p0_2_subscript_array_slice",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p02_arr CHECK "
                    "(provenance[((ARRAY['latitude'])[1:1])[1]] IS NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "la_p0_3_each_caret_at",
                (
                    "CREATE VIEW spine.v_la_p03_ca AS SELECT r.report_id FROM spine.reports r, "
                    "LATERAL jsonb_each_text(r.provenance) ek WHERE ek.key ^@ r.content_text",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "la_p0_3_each_reversed",
                (
                    "CREATE VIEW spine.v_la_p03_rev AS SELECT r.report_id FROM spine.reports r, "
                    "LATERAL jsonb_each_text(r.provenance) ek WHERE r.content_text = ek.key",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "la_p0_4_create_policy_with_check",
                (
                    "CREATE POLICY pol_op_wc ON spine.operators WITH CHECK "
                    "(EXISTS (SELECT 1 FROM spine.graph_nodes n WHERE n.tenant_id = operators.tenant_id))",
                ),
                "[C-person-place-policy]",
            ),
            (
                "la_p0_5_implicit_cast_param_type",
                (
                    "CREATE TYPE spine.op_wrap AS (v uuid)",
                    "CREATE FUNCTION spine.unwrap_spot(w spine.op_wrap) RETURNS text "
                    "LANGUAGE sql AS $$ SELECT node_id FROM spine.graph_nodes LIMIT 1 $$",
                    "CREATE CAST (spine.op_wrap AS text) WITH FUNCTION spine.unwrap_spot(spine.op_wrap) AS IMPLICIT",
                    "CREATE FUNCTION spine.bridge_param_cast(x spine.op_wrap) RETURNS text "
                    "LANGUAGE sql AS $$ SELECT lower(x) || (SELECT operator_id::text FROM spine.operators LIMIT 1) $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "la_p0_5_intake_meta_owned_operator_plpgsql",
                (
                    "CREATE FUNCTION intake_meta.im_op_fn(a text, b text) RETURNS boolean "
                    "LANGUAGE sql AS $$ SELECT EXISTS (SELECT 1 FROM intake_meta.report_meta WHERE a = b) $$",
                    "CREATE OPERATOR intake_meta.=== (LEFTARG = text, RIGHTARG = text, FUNCTION = intake_meta.im_op_fn)",
                    "CREATE FUNCTION spine.call_im_op(a text, b text) RETURNS boolean "
                    "LANGUAGE plpgsql AS $$ BEGIN RETURN a === b; END $$",
                ),
                "[D-intake-meta-func]",
            ),
            (
                "la_p0_5_user_operator_plpgsql_person_place",
                (
                    "CREATE FUNCTION spine.place_op_fn(a text, b text) RETURNS boolean "
                    "LANGUAGE sql AS $$ SELECT EXISTS (SELECT 1 FROM spine.graph_nodes WHERE node_id = a) $$",
                    "CREATE OPERATOR spine.<@> (LEFTARG = text, RIGHTARG = text, FUNCTION = spine.place_op_fn)",
                    "CREATE FUNCTION spine.call_place_op() RETURNS boolean "
                    "LANGUAGE plpgsql AS $$ DECLARE r boolean; BEGIN "
                    "SELECT (operator_id::text <@> 'x') INTO r FROM spine.operators LIMIT 1; RETURN r; END $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "la_p0_6_trigger_new_jsonb_subscript",
                (
                    "CREATE TABLE spine.stage_sub (payload jsonb)",
                    "CREATE FUNCTION spine.st_sub_op() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "BEGIN NEW.payload['tag'] := to_jsonb((SELECT operator_id FROM spine.operators LIMIT 1)); "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_st_sub_op BEFORE INSERT ON spine.stage_sub "
                    "FOR EACH ROW EXECUTE FUNCTION spine.st_sub_op()",
                    "CREATE FUNCTION spine.st_sub_place() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "DECLARE x text; BEGIN SELECT node_id INTO x FROM spine.graph_nodes LIMIT 1; "
                    "RETURN NEW; END $$",
                    "CREATE TRIGGER trg_st_sub_pl AFTER INSERT ON spine.stage_sub "
                    "FOR EACH ROW EXECUTE FUNCTION spine.st_sub_place()",
                ),
                "[C-person-place-trigger]",
            ),
            (
                "la_p0_7_domain_default_place_on_person_table",
                (
                    "CREATE FUNCTION spine.any_tag_d() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT node_id FROM spine.graph_nodes LIMIT 1 $$",
                    "CREATE DOMAIN spine.d_tag_def AS text DEFAULT spine.any_tag_d()",
                    "ALTER TABLE spine.operators ADD COLUMN tag spine.d_tag_def",
                ),
                "[C-person-place-ddl]",
            ),
            (
                "la_p0_7_domain_check_place_on_person_table",
                (
                    "CREATE FUNCTION spine.chk_tag_d(v text) RETURNS boolean LANGUAGE sql AS $$ "
                    "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes WHERE node_id = v) $$",
                    "CREATE DOMAIN spine.d_tag_chk AS text CHECK (VALUE IS NULL OR spine.chk_tag_d(VALUE))",
                    "ALTER TABLE spine.operators ADD COLUMN tag2 spine.d_tag_chk",
                ),
                "[C-person-place-ddl]",
            ),
            (
                "la_p0_7_alter_view_set_default_place_routine",
                (
                    "CREATE FUNCTION spine.any_tag_v() RETURNS text LANGUAGE sql AS $$ "
                    "SELECT node_id FROM spine.graph_nodes LIMIT 1 $$",
                    "CREATE VIEW spine.v_op_def AS SELECT operator_id, display_name AS tag FROM spine.operators",
                    "ALTER VIEW spine.v_op_def ALTER COLUMN tag SET DEFAULT spine.any_tag_v()",
                ),
                "[C-person-place-ddl]",
            ),
            (
                "la_p1_2_prefix_jsonpath_literal",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_p12_jp CHECK "
                    "((jsonpath '$.latitude') IS NOT NULL)",
                ),
                "[B-jsonb-ddl]",
            ),
            (
                "la_d2_p0_1_cast_alias_int4_to_integer",
                (
                    "CREATE TYPE spine.op_wrap_i AS (v uuid)",
                    "CREATE FUNCTION spine.unwrap_spot_i(w spine.op_wrap_i) RETURNS int4 "
                    "LANGUAGE sql AS $$ SELECT length(node_id) FROM spine.graph_nodes LIMIT 1 $$",
                    "CREATE CAST (spine.op_wrap_i AS int4) WITH FUNCTION spine.unwrap_spot_i(spine.op_wrap_i)",
                    "CREATE FUNCTION spine.bridge_explicit_int(x spine.op_wrap_i) RETURNS integer "
                    "LANGUAGE sql AS $$ SELECT (x::integer) + (SELECT length(operator_id::text) FROM spine.operators LIMIT 1) $$",
                ),
                "[C-person-place-func]",
            ),
            (
                "la_d2_p1_1_name_63_byte_truncation",
                (
                    "ALTER TABLE spine.reports ADD CONSTRAINT chk_la_d2_name CHECK "
                    f"((provenance->>('{'a' * 59}_latte'::name)) IS NULL)",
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
