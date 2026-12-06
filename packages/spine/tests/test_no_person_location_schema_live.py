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
    (`information_schema.columns`, `pg_class`, `pg_attribute`, `pg_type`,
    `pg_range`, `pg_proc`, `pg_extension`, `pg_views`, `pg_matviews`,
    `pg_depend`, `pg_rewrite`, `pg_attrdef`, `pg_constraint`) across ALL
    non-system schemas."""
    snap = SchemaSnapshot()

    # 1. Installed extensions
    cur.execute("SELECT extname FROM pg_catalog.pg_extension")
    for (extname,) in cur.fetchall():
        snap.extensions.add(extname.lower())

    # 2. All tables, partitioned tables, views, materialized views, foreign
    #    tables (LEFT JOIN pg_attribute so 0-column tables are captured too)
    cur.execute(
        "SELECT n.nspname, c.relname, c.relkind::text, a.attname, "
        "       CASE WHEN a.atttypid IS NOT NULL "
        "            THEN pg_catalog.format_type(a.atttypid, a.atttypmod) "
        "            ELSE NULL END, "
        "       t.typname "
        "FROM pg_catalog.pg_class c "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "LEFT JOIN pg_catalog.pg_attribute a "
        "  ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped "
        "LEFT JOIN pg_catalog.pg_type t ON t.oid = a.atttypid "
        "WHERE c.relkind IN ('r', 'p', 'v', 'm', 'f') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%' "
        "ORDER BY n.nspname, c.relname, a.attnum NULLS FIRST"
    )
    for schema, relname, relkind, attname, formatted_type, typname in cur.fetchall():
        target = snap.views if relkind in ("v", "m") else snap.tables
        col_map = target.setdefault((schema, relname), {})
        if attname is not None:
            chosen_type = (
                typname
                if typname and normalize_type_name(typname) in FORBIDDEN_TYPES
                else (formatted_type or "")
            )
            col_map[attname] = chosen_type

    # Cross-check with standard `information_schema.columns`
    cur.execute(
        "SELECT table_schema, table_name, column_name, data_type, udt_name "
        "FROM information_schema.columns "
        "WHERE table_schema NOT IN ('pg_catalog', 'information_schema') "
        "  AND table_schema NOT LIKE 'pg_toast%' "
        "  AND table_schema NOT LIKE 'pg_temp%' "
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
        "           WHEN t.typbasetype <> 0 "
        "               THEN pg_catalog.format_type(t.typbasetype, t.typtypmod) "
        "           WHEN r.rngsubtype IS NOT NULL "
        "               THEN pg_catalog.format_type(r.rngsubtype, -1) "
        "           ELSE NULL "
        "       END "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "LEFT JOIN pg_catalog.pg_class c ON c.oid = t.typrelid "
        "LEFT JOIN pg_catalog.pg_range r "
        "  ON r.rngtypid = t.oid OR r.rngmultitypid = t.oid "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%' "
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
                "SELECT a.attname, pg_catalog.format_type(a.atttypid, a.atttypmod) "
                "FROM pg_catalog.pg_attribute a "
                "WHERE a.attrelid = %s AND a.attnum > 0 AND NOT a.attisdropped "
                "ORDER BY a.attnum",
                (typrelid,),
            )
            for aname, atype in cur.fetchall():
                attrs[aname] = atype
        snap.custom_types[(schema, typname)] = (
            kind_map.get(typtype, "other"),
            base_type,
            attrs,
        )

    # 4a. Non-`intake_meta` functions/procedures reading or returning `intake_meta`
    im_tables = {tn for (sc, tn) in snap.tables if sc == "intake_meta"} | {
        "report_meta", "content_keys"
    }
    cur.execute(
        "SELECT p.oid, n.nspname, p.proname, p.prosrc, "
        "       pg_catalog.pg_get_function_result(p.oid), "
        "       pg_catalog.pg_get_function_arguments(p.oid), "
        "       p.proconfig, "
        "       EXISTS ("
        "           SELECT 1 "
        "           FROM pg_catalog.pg_depend d "
        "           JOIN pg_catalog.pg_class c ON c.oid = d.refobjid "
        "           JOIN pg_catalog.pg_namespace cn ON cn.oid = c.relnamespace "
        "           WHERE d.classid = 'pg_catalog.pg_proc'::regclass "
        "             AND d.objid = p.oid "
        "             AND d.refclassid = 'pg_catalog.pg_class'::regclass "
        "             AND cn.nspname = 'intake_meta'"
        "       ) "
        "FROM pg_catalog.pg_proc p "
        "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
        "WHERE p.prokind IN ('f', 'p') "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema', 'intake_meta') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%' "
        "ORDER BY n.nspname, p.proname"
    )
    from psycopg.types.numeric import Oid

    bad_proc_oids: list[Oid] = []
    for (
        poid,
        fschema,
        fname,
        prosrc,
        fresult,
        fargs,
        proconfig,
        dep_im,
    ) in cur.fetchall():
        im_in_sp = _proconfig_mentions_intake_meta(proconfig)
        sig_tokens = tokenize_sql((fresult or "") + " " + (fargs or ""))
        body_tokens = tokenize_sql(prosrc or "")
        if (
            dep_im
            or _statement_references_intake_meta(sig_tokens)
            or _statement_references_intake_meta(
                body_tokens,
                intake_meta_tables=im_tables,
                intake_meta_in_search_path=im_in_sp,
                scan_string_literals=True,
            )
        ):
            snap.intake_meta_functions.add((fschema, fname))
            bad_proc_oids.append(Oid(poid))

    # 4b. Views & materialized views depending (directly, transitively, or via
    #     an `intake_meta`-owned or `intake_meta`-reading function) on `intake_meta`.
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

    # Textual cross-check over both `pg_views` AND `pg_matviews`
    for catalog_table, name_col in (
        ("pg_catalog.pg_views", "viewname"),
        ("pg_catalog.pg_matviews", "matviewname"),
    ):
        cur.execute(
            f"SELECT schemaname, {name_col}, definition "
            f"FROM {catalog_table} "
            "WHERE schemaname NOT IN ('pg_catalog', 'information_schema')"
        )
        for vschema, vname, definition in cur.fetchall():
            snap.views.setdefault((vschema, vname), {})
            if definition and _statement_references_intake_meta(
                tokenize_sql(definition),
                intake_meta_functions=snap.intake_meta_functions,
                default_schema=vschema,
            ):
                snap.view_intake_meta_refs.add((vschema, vname))

    # 5. Live table defaults, table CHECKs, domain defaults, and domain CHECKs
    cur.execute(
        "SELECT n.nspname, c.relname, a.attname, "
        "       pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
        "FROM pg_catalog.pg_attrdef d "
        "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "JOIN pg_catalog.pg_attribute a "
        "  ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
        "WHERE c.relkind IN ('r', 'p') "
        "  AND NOT a.attisdropped "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%'"
    )
    for sc, tn, cn, expr in cur.fetchall():
        if expr:
            snap.ddl_exprs.append((f"live-default:{sc}.{tn}.{cn}", expr))

    cur.execute(
        "SELECT n.nspname, c.relname, con.conname, "
        "       pg_catalog.pg_get_constraintdef(con.oid) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_class c ON c.oid = con.conrelid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
        "WHERE con.contype = 'c' "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%'"
    )
    for sc, tn, conname, condef in cur.fetchall():
        if condef:
            snap.ddl_exprs.append((f"live-check:{sc}.{tn}.{conname}", condef))

    cur.execute(
        "SELECT n.nspname, t.typname, t.typdefault "
        "FROM pg_catalog.pg_type t "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "WHERE t.typtype = 'd' "
        "  AND t.typdefault IS NOT NULL "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%'"
    )
    for sc, dname, ddef in cur.fetchall():
        if ddef:
            snap.ddl_exprs.append((f"live-domain-default:{sc}.{dname}", ddef))

    cur.execute(
        "SELECT n.nspname, t.typname, con.conname, "
        "       pg_catalog.pg_get_constraintdef(con.oid) "
        "FROM pg_catalog.pg_constraint con "
        "JOIN pg_catalog.pg_type t ON t.oid = con.contypid "
        "JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace "
        "WHERE con.contype = 'c' "
        "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
        "  AND n.nspname NOT LIKE 'pg_toast%' "
        "  AND n.nspname NOT LIKE 'pg_temp%'"
    )
    for sc, dname, conname, condef in cur.fetchall():
        if condef:
            snap.ddl_exprs.append((f"live-domain-check:{sc}.{dname}.{conname}", condef))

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
