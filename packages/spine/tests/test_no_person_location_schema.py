"""Fail-closed static migration guard against person-location schema drift (Invariants 1, 2, 4).

Split PR 2214-S1 (Refs #2214): complements Layer 1 Live PG18 Catalog Guard (#3219)
with fast, --no-database static verification over SQL migrations using the shared
PG18 lexer/normalizer in `sql_migration_lexer.py`:

  - Invariant 1 (Person-Location Terms): scans comments (with exact SHA-256
    exemption only for the 4 landed policy-comment migrations), identifiers
    (including NFKD, homoglyphs, zero-width/control fillers, camelCase, and
    trailing-digit stripping), and string literals (including bytea hex/octal
    decodes), recursively descending into `DO` and `CREATE FUNCTION/PROCEDURE`
    bodies.
  - Invariant 2 (Spatial/Network Types, Functions & Operators): blocks PG18 /
    PostGIS geometric and network base types (plus `_type` arrays), spatial &
    network functions, the entire `pg_stat_*` prefix (`pg_stat_get_wal_receiver`,
    `pg_stat_get_activity`, `pg_stat_ssl`, `pg_stat_replication`, etc.), and
    PG18 spatial/network-only SQL operators; legacy `family` (0005) and `box`
    (0127/0146) exemptions are pinned by exact SHA-256.
  - Invariant 4 (JSON/JSONB/XML/jsonpath Column Ratchet & Dynamic Person-Place
    Co-Location): ratchets unpinned `json`/`jsonb`/`xml`/`jsonpath` (and array /
    J-row composite) columns & function returns, blocks CTAS/`LIKE`/`INHERITS`/
    `OF`/top-level `SELECT ... INTO`, and dynamically derives `_PERSON_TABLES`
    from `db/migrations/*.sql` (union an explicit 23-table baseline floor) to
    block person-place co-location across both `CREATE TABLE` and
    `ALTER TABLE ... ADD/RENAME [COLUMN]`.

Invariant 3 (escape hatches, closed-positive DDL ratchet, and fail-closed
`pg_catalog` context allowlist) lives in `test_no_person_location_schema_inv3.py`
on top of the same `sql_migration_lexer.py` foundation.
"""

from __future__ import annotations

from collections.abc import Iterable
import dataclasses
import functools
import functools
import hashlib
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import work_count  # noqa: E402
from packages.spine.tests.sql_migration_lexer import (  # noqa: E402
    MigrationLexError,
    Token,
    decode_bytea_escapes,
    extract_routine_bodies,
    is_fn_body_start,
    is_fn_reset_clause_start,
    is_fn_set_clause_start,
    norm_ident,
    normalize_ident,
    normalize_text,
    parse_dotted_target,
    skip_fn_reset_clause,
    skip_fn_set_clause,
    split_statements,
    tokenize_sql,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO_ROOT / "db" / "migrations"


# ---------------------------------------------------------------------------
# 1. Exact SHA-256 Pinned Landed Migrations (Invariants 1, 2, 4 Only)
# ---------------------------------------------------------------------------

# Pin flags:
#   C = landed policy-comment citation (Inv1 top-level comments only)
#   F = legacy `family` column in 0005 (Inv2)
#   B = legacy `box` PL/pgSQL variable in 0127/0146 (Inv2)
#   J = landed JSONB columns/returns ratchet pin (Inv4)
PINNED_MIGRATIONS: dict[str, tuple[str, str]] = {
    "0002_sealed_store.sql": ("784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476", "J"),
    "0004_intake_and_cures.sql": ("ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04", "J"),
    "0005_releases.sql": ("af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80", "JF"),
    "0006_approvals_and_projections.sql": ("cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd", "J"),
    "0007_retention_and_residue.sql": ("3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92", "J"),
    "0011_content_keys.sql": ("abae4d1765b3be034af017958c94a7671b49dac2d988fe7aab7a2476d24fec0f", "C"),
    "0031_the_graph_release.sql": ("3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732", "J"),
    "0048_the_assignment_and_the_restraint.sql": ("34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73", "C"),
    "0050_the_memberships_mirror.sql": ("63956b3a676d04ed626661e506f597773389c764b91c918f390b801d2225529b", "C"),
    "0051_the_map_assembled_across_relations.sql": ("e13ea9d91fd86a01a631e008b27f9ee92556d5f6f01a5b931f95edca29888287", "C"),
    "0066_the_breaker_holds_state.sql": ("47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b", "J"),
    "0067_the_kill_switch_and_the_cap_are_stored.sql": ("35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3", "J"),
    "0103_the_words_a_person_reads_have_a_release.sql": ("8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe", "J"),
    "0124_a_shreddable_home_for_ai_prose.sql": ("05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb", "J"),
    "0127_governed_emergency_handoff.sql": ("1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828", "JB"),
    "0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql": ("83a5c92a8543853ee5072089f89900dc42c335f73386a76d15e7a3971ece0a51", "B"),
    "0157_two_human_dual_control.sql": ("5885794243283b53bd1a5a42a9306b3956286972b1d83feb40935c8af74a3b69", "J"),
    "0165_operator_commands_have_finite_outcomes.sql": ("a924423676825c53fe2c2001bca8cfe31f3bea4413635587033aa258da2249f3", "J"),
    "0172_harm_risk_paging_triggers.sql": ("50c15e6189ca23e988544f51ddae6cd5cec24b7058f31d44c9bfcf658c1bbdb3", "J"),
}


# ---------------------------------------------------------------------------
# 2. Forbidden Vocabularies (Invariants 1, 2, 4)
# ---------------------------------------------------------------------------

_TRAILING_DIGITS_RE = re.compile(r"(?<=[a-z])\d+(?=[_\s]|$)")

_PERSON_LOC_RE = re.compile(
    r"(?<![a-z0-9])(?:"
    r"latitude|longitude|lat|lon|lng|lat[\s_-]*e7|lon[\s_-]*e7|lng[\s_-]*e7|"
    r"lat[\s_-]*lo?ng?|lo?ng?[\s_-]*lat|latlng|latlon|"
    r"gps|gnss|geohash|geojson|geolocation|geopoint|geocoords?|geofenc(?:e|ing)|"
    r"geometry|geography|coords|coordinates|coordinate|"
    r"bssid|ssid|imei|imsi|iccid|idfa|macaddr8?|triangulat(?:e|ion)|trilateration|"
    r"waypoints?|breadcrumbs?|h3[\s_-]*index|s2[\s_-]*cell[\s_-]*id|device[\s_-]*fingerprint|"
    r"remote[\s_-]*addr|client[\s_-]*addr|postal[\s_-]*code|zip[\s_-]*code|"
    r"last[\s_-]*known[\s_-]*location|"
    r"(?:user|person|member|reporter|device|actor|operator|caller|subject|human|"
    r"student|staff|employee|resident|patient|visitor|client|individual|account|"
    r"session|phone|mobile|handset)[\s_-]*(?:location|loc|position|coords?|"
    r"coordinates?|lat|lng|lon|geo|ip|mac|track|tracking|trace|trail|whereabouts|"
    r"movement|trajectory)|"
    r"(?:home|street|residential|physical|mailing|billing|postal|live|current|"
    r"last|recent|precise|exact|gps|geo|device|mobile|cell|wifi|ip)[\s_-]*"
    r"(?:address|location|coords?|coordinates?)|"
    r"(?:ip|ipv4|ipv6|mac|wifi|wlan|bluetooth|ble|nfc|rfid|uwb)[\s_-]*"
    r"(?:addr|address|mac|beacon|fingerprint|scan)|"
    r"(?:client|remote|source|src|origin|visitor|caller|peer|forwarded|real|"
    r"request|session|user|member|reporter|device)[\s_-]*"
    r"(?:ip|ipv4|ipv6|ip[\s_-]*addr|ip[\s_-]*address)|"
    r"(?:cell|cellular|mobile|radio)[\s_-]*(?:tower|cid|lac|tac|mcc|mnc|site)|"
    r"(?:wifi|wlan|bluetooth|ble|ibeacon|eddystone)[\s_-]*(?:mac|bssid|ssid|beacon|rssi)|"
    r"beacon[\s_-]*(?:id|uuid|mac|rssi|ping|location|track)|"
    r"location[\s_-]*(?:history|trace|trail|log|logs|track|tracking|ping|pings|"
    r"event|events|sample|samples|stream|update|updates|stamp|timestamp|data|"
    r"payload|meta|metadata|snapshot|fix|accuracy|precision|radius)|"
    r"(?:tracking|tracker|telemetry)[\s_-]*(?:id|token|pixel|cookie|beacon|location)|"
    r"geo[\s_-]*(?:point|coords?|coordinates?|location|loc|lat|lng|lon|hash|json|"
    r"fence|spatial|data|ip)|"
    r"x[\s_-]*forwarded[\s_-]*for|true[\s_-]*client[\s_-]*ip|cf[\s_-]*connecting[\s_-]*ip"
    r")(?![a-z0-9])"
)

_BASE_SPATIAL_NET = frozenset(
    "point line lseg box path polygon circle inet cidr macaddr macaddr8 "
    "geometry geography raster topogeometry cube earth".split()
)
FORBIDDEN_BASE_TYPES: frozenset[str] = _BASE_SPATIAL_NET | frozenset(
    f"_{t}" for t in _BASE_SPATIAL_NET
)

FORBIDDEN_SPATIAL_NET_FUNCS: frozenset[str] = frozenset(
    "width height area center diameter radius npoints slope host hostmask masklen "
    "netmask network set_masklen broadcast abbrev family point_distance "
    "box_contain_pt pt_contained_poly pt_contained_circle network_subeq "
    "network_sub network_sup network_supeq network_overlap inetnot inetand "
    "inetor inetpl inetmi inetmi_int8 inet_same_family inet_merge on_pb on_pl "
    "on_ps on_ppath on_sb on_sl pclose popen isclosed isopen isvertical "
    "ishorizontal isperp isparallel bound_box diagonal ll_to_earth earth_distance "
    "earth_box pg_hba_file_rules pg_file_settings".split()
)

# Includes `"pg_stat_"` to fail-closed against every PG18 and future `pg_stat_*`
# view/function (e.g. `pg_stat_get_wal_receiver`, `pg_stat_get_activity`,
# `pg_stat_ssl`, `pg_stat_replication`, `pg_stat_wal_receiver`, `pg_stat_file`).
FORBIDDEN_SPATIAL_NET_PREFIXES: tuple[str, ...] = (
    "pg_stat_",
    "inet_client_", "inet_server_", "st_", "postgis",
    "point_", "line_", "lseg_", "box_", "path_", "poly_", "polygon_", "circle_",
    "inet_", "cidr_", "macaddr", "network_", "earth_", "cube_", "geo_",
    "geography_", "geometry_",
    "close_p", "close_l", "close_s", "dist_p", "dist_c", "dist_s", "dist_l",
    "inter_lb", "inter_sb", "inter_sl",
    "gist_box_", "gist_circle_", "gist_point_", "gist_poly_",
    "gist_geometry_", "gist_geography_",
    "gist_inet_", "gist_cidr_", "gist_macaddr",
    "hash_inet_", "hash_cidr_",
    "brin_inet_", "brin_cidr_", "brin_geometry_", "brin_geography_",
    "spgist_box_", "spgist_poly_", "spgist_geometry_",
    "spg_box_quad_", "spg_poly_quad_", "spg_inet_",
)

# PG18 built-in spatial/network-only SQL operators (0 occurrences in 0001..0157 + Cohort 2).
# Shared non-spatial operators (`&<`/`&>` for ranges, binary `@@` for tsvector/jsonb,
# binary `?|` for jsonb) are excluded here; `@@` and `?|` are checked strictly in unary
# geometric prefix positions via `UNARY_ONLY_SPATIAL_NET_OPS`.
FORBIDDEN_SPATIAL_NET_OPS: frozenset[str] = frozenset({
    "<<=", ">>=", "<^", ">^", "?-", "?-|", "?||", "?#",
    "@-@", "##", "<<|", "|>>", "&<|", "|&>", "<->", "~=",
})
UNARY_ONLY_SPATIAL_NET_OPS: frozenset[str] = frozenset({"@@", "?|", "#"})
_UNARY_PREFIX_KWS: frozenset[str] = frozenset(
    "select where and or not case when then else having on return values set "
    "default using is in like ilike between similar from as distinct all any "
    "some returning order by group perform if elsif elseif while check filter "
    "over partition collate raise assert exit continue into".split()
)

# Broadened person-identifying column pattern used for both dynamic `_PERSON_TABLES`
# derivation across `db/migrations/*.sql` and same-table / ALTER TABLE co-location.
_PERSON_COL_RE = re.compile(
    r"^(?:"
    r"(?:(?:first|second|owner|ratifier|consumed|refused|revoked|approving|acting)_)?(?:"
    r"person|member|user|reporter|recipient|student|staff|employee|resident|patient|"
    r"visitor|caller|subject|individual|account|human|actor|operator|owner|approver|"
    r"assignee|grantee|implicated|seat|witness|contact|claimant"
    r")_(?:id|ref|refs|uuid|key|handle|name|code)|"
    r"(?:placed|lifted|opened|answered|approved|ratified|assigned|acknowledged|discharged|"
    r"resolved|established|superseded|reconciled|entered|claimed|activated|ended|"
    r"thrown|acked|revoked|refused|consumed|created|updated|signed|verified)_by(?:_ref)?|"
    r"uid|handle|owner_handle"
    r")$"
)

_PLACE_COL_RE = re.compile(
    r"^(?:(?:room|building|bldg|floor|wing|hall|dorm|suite|apt|apartment|unit|"
    r"campus_zone|physical_zone|place|site|venue|facility|loc|location|sector|"
    r"quad|lot|gate|door|checkpoint|kiosk|terminal|desk|office|classroom|lab)_"
    r"(?:id|ids|ref|refs|uuid|key|code|name|number|num|no|label)|"
    r"room|building|bldg|floor|wing|hall|dorm|campus_zone|physical_zone|location|"
    r"(?:last_seen|current)_(?:room|building|floor|hall|wing|place|campus_zone))$"
)

# Explicit baseline floor unioned with dynamic `db/migrations/*.sql` discovery.
BASELINE_PERSON_TABLES: frozenset[str] = frozenset(
    "events operators send_freeze_episodes page_manual_fallbacks "
    "report_meta channel_suppressions operator_session_ends "
    "ai_prose declared_dependencies dek_registry deliveries "
    "endpoint_suppressions member_contacts member_sign_ins memberships "
    "reports restore_reach_tasks retention_clocks notices approvals "
    "appeals assignments escalation_tasks legal_holds record_requests "
    "dual_control_requests operator_commands".split()
)

_JSON_TYPES: frozenset[str] = frozenset(
    {"json", "jsonb", "_json", "_jsonb", "xml", "_xml", "jsonpath", "_jsonpath"}
)
_J_ROW_BASE: frozenset[str] = frozenset(
    "report_meta ai_prose ai_runs appeals approval_tokens approvals "
    "assertion_ratifications card_evidence coherence_tasks dual_control_requests "
    "edge_expansion edges emergency_handoff_artifacts emergency_handoff_attempts "
    "emergency_handoff_outbox emergency_handoff_permits "
    "emergency_handoff_revocations emergency_handoff_settings "
    "emergency_handoffs event_staging events graph_edges graph_nodes "
    "graph_releases impact_deltas impact_snapshots intake_overflow legal_holds "
    "nodes notices ontology_types operator_commands outbox pipeline_claims provider_health "
    "releases reports routing_records send_policy staging_quarantine".split()
)
_J_ROW_TYPES: frozenset[str] = _J_ROW_BASE | frozenset(f"_{t}" for t in _J_ROW_BASE)

_CREATE_MODS: frozenset[str] = frozenset(
    "or replace temp temporary recursive materialized unlogged global local "
    "foreign trusted procedural unique concurrently if not exists constraint".split()
)
_TABLE_CONSTRAINT_HEADS: frozenset[str] = frozenset(
    {"constraint", "primary", "unique", "check", "foreign", "exclude", "like"}
)
_ALTER_OBJ_PREVS: frozenset[str] = frozenset(
    {"enable", "disable", "drop", "rename", "validate", "always", "replica", "user", "all"}
)
_TYPE_SYMBOL_OPTIONS: frozenset[str] = frozenset(
    "subtype multirange_type_name subtype_opclass canonical subtype_diff "
    "input output receive send typmod_in typmod_out analyze subscript "
    "element like".split()
)
_AGG_OP_SYMBOL_OPTIONS: frozenset[str] = frozenset(
    "sfunc stype finalfunc combinefunc serialfunc deserialfunc "
    "msfunc minvfunc mstype mfinalfunc procedure function leftarg rightarg "
    "restrict join".split()
)
_OP_REF_OPTIONS: frozenset[str] = frozenset({"commutator", "negator", "sortop"})
_JSON_HANDLER_PREFIXES: tuple[str, ...] = ("json_", "jsonb_", "xml_", "jsonpath_")


# ---------------------------------------------------------------------------
# 3. Dynamic Person-Table Derivation & Column Classification
# ---------------------------------------------------------------------------

def _col_variants(col_name: str) -> tuple[str, ...]:
    norm_id = normalize_ident(col_name)
    nodig_id = _TRAILING_DIGITS_RE.sub("", norm_id)
    snake_id = normalize_text(col_name, strip_all_cc=True).replace(" ", "_").strip("_")
    snake_nodig = _TRAILING_DIGITS_RE.sub("", snake_id)
    return (norm_id, nodig_id, snake_id, snake_nodig)


def is_person_column(col_name: str) -> bool:
    return any(_PERSON_COL_RE.fullmatch(v) for v in _col_variants(col_name))


def is_place_column(col_name: str) -> bool:
    return any(_PLACE_COL_RE.fullmatch(v) for v in _col_variants(col_name))


def _collect_table_columns_from_stmt(stmt: list[Token]) -> list[tuple[str, str, int]]:
    """Extract `(obj_name, col_or_attr_raw, line)` pairs from CREATE/ALTER TABLE and TYPE clauses."""
    out: list[tuple[str, str, int]] = []
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        kw = norm_ident(tok)
        if kw == "create":
            j = idx + 1
            while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "table":
                tpos = j + 1
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "not", "exists"):
                    tpos += 1
                _, tgt_tbl, tpos = parse_dotted_target(stmt, tpos)
                if not tgt_tbl:
                    continue
                depth, expect_col = 0, False
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value == "(":
                        depth += 1
                        if depth == 1:
                            expect_col = True
                    elif tk.kind == "PUNCT" and tk.value == ")":
                        depth = max(0, depth - 1)
                        expect_col = False
                    elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                        expect_col = True
                    elif tk.kind == "IDENT" and expect_col and depth == 1:
                        if tk.quoted or norm_ident(tk) not in _TABLE_CONSTRAINT_HEADS:
                            out.append((tgt_tbl, tk.value if tk.quoted else tk.raw, tk.line))
                        expect_col = False
            elif target == "type":
                _, tgt_type, tpos = parse_dotted_target(stmt, j + 1)
                if not tgt_type:
                    continue
                if tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) == "as":
                    tpos += 1
                    if tpos < n and stmt[tpos].kind == "PUNCT" and stmt[tpos].value == "(":
                        depth, expect_attr = 0, False
                        for k in range(tpos, n):
                            tk = stmt[k]
                            if tk.kind == "PUNCT" and tk.value == "(":
                                depth += 1
                                if depth == 1:
                                    expect_attr = True
                            elif tk.kind == "PUNCT" and tk.value == ")":
                                depth = max(0, depth - 1)
                                expect_attr = False
                                if depth == 0:
                                    break
                            elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                                expect_attr = True
                            elif tk.kind == "IDENT" and expect_attr and depth == 1:
                                out.append((tgt_type, tk.value if tk.quoted else tk.raw, tk.line))
                                expect_attr = False
        elif kw == "alter":
            j = idx + 1
            while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "table":
                tpos = j + 1
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "exists", "only"):
                    tpos += 1
                _, tgt_tbl, tpos = parse_dotted_target(stmt, tpos)
                if not tgt_tbl:
                    continue
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                        w = norm_ident(tk)
                        if w == "add":
                            cpos = k + 1
                            if cpos < n and not stmt[cpos].quoted and norm_ident(stmt[cpos]) == "column":
                                cpos += 1
                            while cpos < n and not stmt[cpos].quoted and norm_ident(stmt[cpos]) in ("if", "not", "exists"):
                                cpos += 1
                            if cpos < n and stmt[cpos].kind == "IDENT":
                                col_tok = stmt[cpos]
                                if col_tok.quoted or norm_ident(col_tok) not in _TABLE_CONSTRAINT_HEADS:
                                    out.append((tgt_tbl, col_tok.value if col_tok.quoted else col_tok.raw, col_tok.line))
                        elif w == "rename":
                            cpos = k + 1
                            if cpos < n and not stmt[cpos].quoted and norm_ident(stmt[cpos]) == "column":
                                cpos += 1
                            if (
                                cpos + 2 < n
                                and stmt[cpos].kind == "IDENT"
                                and not (not stmt[cpos].quoted and norm_ident(stmt[cpos]) in ("to", "constraint"))
                                and not stmt[cpos + 1].quoted
                                and norm_ident(stmt[cpos + 1]) == "to"
                                and stmt[cpos + 2].kind == "IDENT"
                            ):
                                col_tok = stmt[cpos + 2]
                                out.append((tgt_tbl, col_tok.value if col_tok.quoted else col_tok.raw, col_tok.line))
            elif target == "type":
                _, tgt_type, tpos = parse_dotted_target(stmt, j + 1)
                if not tgt_type:
                    continue
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                        w = norm_ident(tk)
                        if (
                            w == "add"
                            and k + 2 < n
                            and not stmt[k + 1].quoted
                            and norm_ident(stmt[k + 1]) == "attribute"
                            and stmt[k + 2].kind == "IDENT"
                        ):
                            attr_tok = stmt[k + 2]
                            out.append((tgt_type, attr_tok.value if attr_tok.quoted else attr_tok.raw, attr_tok.line))
                        elif (
                            w == "rename"
                            and k + 4 < n
                            and not stmt[k + 1].quoted
                            and norm_ident(stmt[k + 1]) == "attribute"
                            and stmt[k + 2].kind == "IDENT"
                            and not stmt[k + 3].quoted
                            and norm_ident(stmt[k + 3]) == "to"
                            and stmt[k + 4].kind == "IDENT"
                        ):
                            attr_tok = stmt[k + 4]
                            out.append((tgt_type, attr_tok.value if attr_tok.quoted else attr_tok.raw, attr_tok.line))
    return out


def _collect_renames_from_stmt(stmt: list[Token]) -> list[tuple[str, str]]:
    """Extract `(old_name, new_name)` pairs from `ALTER TABLE|TYPE <old> RENAME TO <new>`."""
    out: list[tuple[str, str]] = []
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        if norm_ident(tok) != "alter":
            continue
        j = idx + 1
        while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
            j += 1
        target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
        if target not in ("table", "type", "view", "domain"):
            continue
        tpos = j + 1
        while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "exists", "only"):
            tpos += 1
        _, old_name, tpos = parse_dotted_target(stmt, tpos)
        if not old_name:
            continue
        depth = 0
        for k in range(tpos, n):
            tk = stmt[k]
            if tk.kind == "PUNCT" and tk.value in "()":
                depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
            elif (
                depth == 0
                and tk.kind == "IDENT"
                and not tk.quoted
                and norm_ident(tk) == "rename"
                and k + 2 < n
                and not stmt[k + 1].quoted
                and norm_ident(stmt[k + 1]) == "to"
                and stmt[k + 2].kind == "IDENT"
            ):
                new_name = norm_ident(stmt[k + 2])
                if new_name:
                    out.append((old_name, new_name))
    return out


def _parse_option_idents(stmt: list[Token], pos: int) -> tuple[list[str], bool]:
    """Decode a DDL `option = value` target (IDENT/dotted or PG18 Sconst string).

    Returns `(normalized_ident_parts, malformed)`. A string value that fails to lex
    or contains no identifier fails closed with `malformed=True`.
    """
    if pos >= len(stmt):
        return [], True
    tok = stmt[pos]
    if tok.kind == "STRING":
        try:
            inner = [t for t in tokenize_sql(tok.value) if t.kind != "COMMENT"]
        except MigrationLexError:
            return [], True
        idents = [normalize_ident(t.value) for t in inner if t.kind == "IDENT"]
        if not idents:
            return [], True
        return idents, False
    if tok.kind == "IDENT":
        parts = [norm_ident(tok)]
        p = pos + 1
        while (
            p + 1 < len(stmt)
            and stmt[p].kind == "PUNCT"
            and stmt[p].value == "."
            and stmt[p + 1].kind == "IDENT"
        ):
            parts.append(norm_ident(stmt[p + 1]))
            p += 2
        return parts, False
    return [], True


def _parse_range_type_arg(stmt: list[Token], pos: int) -> str:
    """Parse a `CREATE TYPE` type option value (identifier or PG18 Sconst string).

    Uses `parse_dotted_target` so PG18's trailing `ARRAY` keyword stops naturally
    while quoted type names like `spine."array"` are preserved intact.
    """
    if pos >= len(stmt):
        return ""
    if stmt[pos].kind == "STRING":
        try:
            inner = [t for t in tokenize_sql(stmt[pos].value) if t.kind != "COMMENT"]
        except MigrationLexError:
            return ""
        _, name, _ = parse_dotted_target(inner, 0)
        return name
    _, name, _ = parse_dotted_target(stmt, pos)
    return name


def _collect_ddl_option_symbols(stmt: list[Token]) -> list[tuple[str, str, list[str], bool, int]]:
    """Extract `(host_obj, opt_name, ident_parts, malformed, line)` from TYPE/AGGREGATE/OPERATOR options."""
    out: list[tuple[str, str, list[str], bool, int]] = []
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        kw = norm_ident(tok)
        if kw not in ("create", "alter"):
            continue
        j = idx + 1
        while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
            j += 1
        target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
        if target == "type":
            allowed_opts = _TYPE_SYMBOL_OPTIONS
            _, host_obj, tpos = parse_dotted_target(stmt, j + 1)
        elif kw == "create" and target in ("aggregate", "operator"):
            allowed_opts = _AGG_OP_SYMBOL_OPTIONS
            host_obj = ""
            _, _, tpos = parse_dotted_target(stmt, j + 1)
        else:
            continue
        depth = 0
        for k in range(tpos, n):
            tk = stmt[k]
            if tk.kind == "PUNCT" and tk.value == "(":
                depth += 1
            elif tk.kind == "PUNCT" and tk.value == ")":
                depth = max(0, depth - 1)
            elif (
                depth == 1
                and tk.kind == "IDENT"
                and k + 2 < n
                and stmt[k + 1].kind == "OP"
                and stmt[k + 1].value == "="
            ):
                opt = norm_ident(tk)
                if opt in allowed_opts:
                    parts, malformed = _parse_option_idents(stmt, k + 2)
                    out.append((host_obj, opt, parts, malformed, stmt[k + 2].line))
    return out


def _collect_ddl_op_options(stmt: list[Token]) -> list[tuple[str, Token, int]]:
    """Extract `(opt_name, value_tok, line)` for `commutator`/`negator`/`sortop` on OPERATOR/AGGREGATE."""
    out: list[tuple[str, Token, int]] = []
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        if norm_ident(tok) != "create":
            continue
        j = idx + 1
        while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
            j += 1
        target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
        if target not in ("aggregate", "operator"):
            continue
        _, _, tpos = parse_dotted_target(stmt, j + 1)
        depth = 0
        for k in range(tpos, n):
            tk = stmt[k]
            if tk.kind == "PUNCT" and tk.value == "(":
                depth += 1
            elif tk.kind == "PUNCT" and tk.value == ")":
                depth = max(0, depth - 1)
            elif (
                depth == 1
                and tk.kind == "IDENT"
                and k + 2 < n
                and stmt[k + 1].kind == "OP"
                and stmt[k + 1].value == "="
                and norm_ident(tk) in _OP_REF_OPTIONS
            ):
                out.append((norm_ident(tk), stmt[k + 2], stmt[k + 2].line))
    return out


def _collect_type_refs_from_stmt(stmt: list[Token]) -> list[tuple[str, str, int]]:
    """Extract `(host_obj, type_name, line)` references from CREATE/ALTER TABLE, TYPE, and DOMAIN."""
    out: list[tuple[str, str, int]] = []
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        kw = norm_ident(tok)
        if kw == "create":
            j = idx + 1
            while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "table":
                tpos = j + 1
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "not", "exists"):
                    tpos += 1
                _, host_obj, tpos = parse_dotted_target(stmt, tpos)
                if not host_obj:
                    continue
                depth, expect_col = 0, False
                k = tpos
                while k < n:
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value == "(":
                        depth += 1
                        if depth == 1:
                            expect_col = True
                    elif tk.kind == "PUNCT" and tk.value == ")":
                        depth = max(0, depth - 1)
                        expect_col = False
                    elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                        expect_col = True
                    elif tk.kind == "IDENT" and expect_col and depth == 1:
                        expect_col = False
                        if tk.quoted or norm_ident(tk) not in _TABLE_CONSTRAINT_HEADS:
                            _, ref_type, next_k = parse_dotted_target(stmt, k + 1)
                            if ref_type:
                                out.append((host_obj, ref_type, stmt[k + 1].line))
                                k = next_k
                                continue
                    k += 1
            elif target == "type":
                _, host_obj, tpos = parse_dotted_target(stmt, j + 1)
                if not host_obj:
                    continue
                if tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) == "as":
                    tpos += 1
                    if tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) == "range":
                        tpos += 1
                        if tpos < n and stmt[tpos].kind == "PUNCT" and stmt[tpos].value == "(":
                            depth = 0
                            subtype_ref: tuple[str, int] | None = None
                            mr_name: str | None = None
                            for k in range(tpos, n):
                                tk = stmt[k]
                                if tk.kind == "PUNCT" and tk.value == "(":
                                    depth += 1
                                elif tk.kind == "PUNCT" and tk.value == ")":
                                    depth = max(0, depth - 1)
                                    if depth == 0:
                                        break
                                elif (
                                    depth == 1
                                    and tk.kind == "IDENT"
                                    and k + 2 < n
                                    and stmt[k + 1].kind == "OP"
                                    and stmt[k + 1].value == "="
                                ):
                                    opt = norm_ident(tk)
                                    if opt == "subtype":
                                        ref_type = _parse_range_type_arg(stmt, k + 2)
                                        if ref_type:
                                            subtype_ref = (ref_type, stmt[k + 2].line)
                                    elif opt == "multirange_type_name":
                                        explicit_mr = _parse_range_type_arg(stmt, k + 2)
                                        if explicit_mr:
                                            mr_name = explicit_mr
                            if subtype_ref is not None:
                                ref_type, ref_line = subtype_ref
                                out.append((host_obj, ref_type, ref_line))
                                # PG18 makeMultirangeTypeName() uses case-sensitive strstr("range"),
                                # so quoted mixed-case names like "MyRange" become "MyRange_multirange"
                                # while lowercase "pl_range" becomes "pl_multirange": emit both when omitted.
                                mrs = [mr_name] if mr_name else [f"{host_obj}_multirange"] + (
                                    [host_obj.replace("range", "multirange", 1)] if "range" in host_obj else []
                                )
                                for mr in mrs:
                                    out.append((mr, ref_type, ref_line))
                                    out.append((mr, host_obj, ref_line))
                    elif tpos < n and stmt[tpos].kind == "PUNCT" and stmt[tpos].value == "(":
                        depth, expect_attr = 0, False
                        k = tpos
                        while k < n:
                            tk = stmt[k]
                            if tk.kind == "PUNCT" and tk.value == "(":
                                depth += 1
                                if depth == 1:
                                    expect_attr = True
                            elif tk.kind == "PUNCT" and tk.value == ")":
                                depth = max(0, depth - 1)
                                expect_attr = False
                                if depth == 0:
                                    break
                            elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                                expect_attr = True
                            elif tk.kind == "IDENT" and expect_attr and depth == 1:
                                expect_attr = False
                                _, ref_type, next_k = parse_dotted_target(stmt, k + 1)
                                if ref_type:
                                    out.append((host_obj, ref_type, stmt[k + 1].line))
                                    k = next_k
                                    continue
                            k += 1
                elif tpos < n and stmt[tpos].kind == "PUNCT" and stmt[tpos].value == "(":
                    # Base type: CREATE TYPE name (input = ..., output = ..., element = ..., like = ...)
                    depth = 0
                    for k in range(tpos, n):
                        tk = stmt[k]
                        if tk.kind == "PUNCT" and tk.value == "(":
                            depth += 1
                        elif tk.kind == "PUNCT" and tk.value == ")":
                            depth = max(0, depth - 1)
                            if depth == 0:
                                break
                        elif (
                            depth == 1
                            and tk.kind == "IDENT"
                            and k + 2 < n
                            and stmt[k + 1].kind == "OP"
                            and stmt[k + 1].value == "="
                            and norm_ident(tk) in ("element", "like")
                        ):
                            ref_type = _parse_range_type_arg(stmt, k + 2)
                            if ref_type:
                                out.append((host_obj, ref_type, stmt[k + 2].line))
            elif target == "domain":
                _, host_obj, tpos = parse_dotted_target(stmt, j + 1)
                if not host_obj:
                    continue
                if tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) == "as":
                    tpos += 1
                if tpos < n:
                    _, ref_type, _ = parse_dotted_target(stmt, tpos)
                    if ref_type:
                        out.append((host_obj, ref_type, stmt[tpos].line))
        elif kw == "alter":
            j = idx + 1
            while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "table":
                tpos = j + 1
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "exists", "only"):
                    tpos += 1
                _, host_obj, tpos = parse_dotted_target(stmt, tpos)
                if not host_obj:
                    continue
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                        w = norm_ident(tk)
                        if w == "add":
                            cpos = k + 1
                            if cpos < n and not stmt[cpos].quoted and norm_ident(stmt[cpos]) == "column":
                                cpos += 1
                            while cpos < n and not stmt[cpos].quoted and norm_ident(stmt[cpos]) in ("if", "not", "exists"):
                                cpos += 1
                            if cpos < n and stmt[cpos].kind == "IDENT":
                                col_tok = stmt[cpos]
                                if (col_tok.quoted or norm_ident(col_tok) not in _TABLE_CONSTRAINT_HEADS) and cpos + 1 < n:
                                    _, ref_type, _ = parse_dotted_target(stmt, cpos + 1)
                                    if ref_type:
                                        out.append((host_obj, ref_type, stmt[cpos + 1].line))
                        elif w == "alter":
                            ap = k + 1
                            if ap < n and not stmt[ap].quoted and norm_ident(stmt[ap]) == "column":
                                ap += 1
                            if ap < n and stmt[ap].kind == "IDENT":
                                ap += 1
                                if (
                                    ap + 1 < n
                                    and not stmt[ap].quoted and norm_ident(stmt[ap]) == "set"
                                    and not stmt[ap + 1].quoted and norm_ident(stmt[ap + 1]) == "data"
                                ):
                                    ap += 2
                                if ap + 1 < n and not stmt[ap].quoted and norm_ident(stmt[ap]) == "type":
                                    _, ref_type, _ = parse_dotted_target(stmt, ap + 1)
                                    if ref_type:
                                        out.append((host_obj, ref_type, stmt[ap + 1].line))
            elif target == "type":
                _, host_obj, tpos = parse_dotted_target(stmt, j + 1)
                if not host_obj:
                    continue
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif depth == 0 and tk.kind == "IDENT" and not tk.quoted:
                        w = norm_ident(tk)
                        if (
                            w == "add"
                            and k + 3 < n
                            and not stmt[k + 1].quoted
                            and norm_ident(stmt[k + 1]) == "attribute"
                            and stmt[k + 2].kind == "IDENT"
                        ):
                            _, ref_type, _ = parse_dotted_target(stmt, k + 3)
                            if ref_type:
                                out.append((host_obj, ref_type, stmt[k + 3].line))
                        elif (
                            w == "alter"
                            and k + 2 < n
                            and not stmt[k + 1].quoted
                            and norm_ident(stmt[k + 1]) == "attribute"
                            and stmt[k + 2].kind == "IDENT"
                        ):
                            ap = k + 3
                            if (
                                ap + 1 < n
                                and not stmt[ap].quoted and norm_ident(stmt[ap]) == "set"
                                and not stmt[ap + 1].quoted and norm_ident(stmt[ap + 1]) == "data"
                            ):
                                ap += 2
                            if ap + 1 < n and not stmt[ap].quoted and norm_ident(stmt[ap]) == "type":
                                _, ref_type, _ = parse_dotted_target(stmt, ap + 1)
                                if ref_type:
                                    out.append((host_obj, ref_type, stmt[ap + 1].line))
    return out


def _collect_view_names_from_stmt(stmt: list[Token]) -> list[str]:
    """Extract normalized view names from `CREATE [OR REPLACE] [...] VIEW` statements."""
    out: list[str] = []
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        if norm_ident(tok) != "create":
            continue
        j = idx + 1
        while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
            j += 1
        if j < n and not stmt[j].quoted and norm_ident(stmt[j]) == "view":
            vpos = j + 1
            while vpos < n and not stmt[vpos].quoted and norm_ident(stmt[vpos]) in ("if", "not", "exists"):
                vpos += 1
            _, view_name, _ = parse_dotted_target(stmt, vpos)
            if view_name:
                out.append(view_name)
    return out


def _propagate_taint_set(
    taint_set: set[str],
    type_hosts: dict[str, set[str]],
    start_obj: str,
) -> None:
    """Transitively add `start_obj`, its array `_<obj>`, and all dependent hosts into `taint_set`."""
    if not start_obj:
        return
    worklist = [start_obj]
    seen: set[str] = set()
    while worklist:
        cur = worklist.pop()
        if cur in seen:
            continue
        seen.add(cur)
        taint_set.add(cur)
        taint_set.add(f"_{cur}")
        for dep in type_hosts.get(cur, ()):
            worklist.append(dep)


@dataclasses.dataclass
class SchemaAuditState:
    """Cumulative cross-migration schema tracking state for Invariants 2 & 4."""

    table_coloc: dict[str, set[str]]
    type_hosts: dict[str, set[str]]
    dynamic_j_row_types: set[str]
    spatial_types: set[str] = dataclasses.field(default_factory=set)

    @classmethod
    def empty(cls, person_tables: frozenset[str] = BASELINE_PERSON_TABLES) -> SchemaAuditState:
        return cls(
            table_coloc={tbl: {"person"} for tbl in person_tables},
            type_hosts={},
            dynamic_j_row_types=set(),
            spatial_types=set(),
        )

    def clone(self) -> SchemaAuditState:
        return SchemaAuditState(
            table_coloc={k: set(v) for k, v in self.table_coloc.items()},
            type_hosts={k: set(v) for k, v in self.type_hosts.items()},
            dynamic_j_row_types=set(self.dynamic_j_row_types),
            spatial_types=set(self.spatial_types),
        )

    @property
    def person_tables(self) -> frozenset[str]:
        return frozenset(tbl for tbl, tags in self.table_coloc.items() if "person" in tags)


def _advance_schema_state_stmt(stmt: list[Token], state: SchemaAuditState) -> None:
    """Advance cumulative cross-migration state from a single parsed SQL statement."""
    discard: list[str] = []
    for old_name, new_name in _collect_renames_from_stmt(stmt):
        if old_name in state.type_hosts:
            state.type_hosts.setdefault(new_name, set()).update(state.type_hosts[old_name])
        state.type_hosts.setdefault(old_name, set()).add(new_name)
        if old_name in state.table_coloc:
            _propagate_coloc(
                state.table_coloc,
                state.type_hosts,
                new_name,
                set(state.table_coloc[old_name]),
                stmt[0].line,
                "",
                discard,
            )
        if old_name in _J_ROW_TYPES or old_name in state.dynamic_j_row_types:
            _propagate_taint_set(state.dynamic_j_row_types, state.type_hosts, new_name)
        if old_name in FORBIDDEN_BASE_TYPES or old_name in state.spatial_types:
            _propagate_taint_set(state.spatial_types, state.type_hosts, new_name)
    for tbl, col_raw, col_line in _collect_table_columns_from_stmt(stmt):
        _record_table_col(state.table_coloc, state.type_hosts, tbl, col_raw, col_line, discard)
    effective_j_rows = _J_ROW_TYPES | state.dynamic_j_row_types
    for host_obj, ref_type, ref_line in _collect_type_refs_from_stmt(stmt):
        base_type = ref_type.lstrip("_") if ref_type.startswith("_") else ref_type
        state.type_hosts.setdefault(ref_type, set()).add(host_obj)
        state.type_hosts.setdefault(base_type, set()).add(host_obj)
        src_tags = state.table_coloc.get(ref_type) or state.table_coloc.get(base_type)
        if src_tags:
            _propagate_coloc(
                state.table_coloc,
                state.type_hosts,
                host_obj,
                set(src_tags),
                ref_line,
                "",
                discard,
            )
        if (
            ref_type in _JSON_TYPES
            or base_type in _JSON_TYPES
            or ref_type in effective_j_rows
            or base_type in effective_j_rows
        ):
            _propagate_taint_set(state.dynamic_j_row_types, state.type_hosts, host_obj)
            effective_j_rows = _J_ROW_TYPES | state.dynamic_j_row_types
        if (
            ref_type in FORBIDDEN_BASE_TYPES
            or base_type in FORBIDDEN_BASE_TYPES
            or ref_type in state.spatial_types
            or base_type in state.spatial_types
        ):
            _propagate_taint_set(state.spatial_types, state.type_hosts, host_obj)
    for view_name in _collect_view_names_from_stmt(stmt):
        _propagate_taint_set(state.dynamic_j_row_types, state.type_hosts, view_name)
    for host_obj, _, parts, malformed, _ in _collect_ddl_option_symbols(stmt):
        if not host_obj or malformed:
            continue
        for name in parts:
            base = name.lstrip("_") if name.startswith("_") else name
            if (
                name in FORBIDDEN_BASE_TYPES
                or base in FORBIDDEN_BASE_TYPES
                or name in state.spatial_types
                or base in state.spatial_types
                or name in FORBIDDEN_SPATIAL_NET_FUNCS
                or name.startswith(FORBIDDEN_SPATIAL_NET_PREFIXES)
            ):
                _propagate_taint_set(state.spatial_types, state.type_hosts, host_obj)
            if (
                name in _JSON_TYPES
                or base in _JSON_TYPES
                or any(name.startswith(p) for p in _JSON_HANDLER_PREFIXES)
                or name in effective_j_rows
                or base in effective_j_rows
            ):
                _propagate_taint_set(state.dynamic_j_row_types, state.type_hosts, host_obj)
                effective_j_rows = _J_ROW_TYPES | state.dynamic_j_row_types


def _advance_schema_state_sql(sql: str, state: SchemaAuditState, depth: int = 0) -> None:
    if depth > 4:
        return
    try:
        tokens = tokenize_sql(sql)
    except MigrationLexError:
        return
    for stmt in split_statements(tokens):
        _advance_schema_state_stmt(stmt, state)
        for body_tok, _ in extract_routine_bodies(stmt):
            _advance_schema_state_sql(body_tok.value, state, depth + 1)


def derive_schema_state(migrations_dir: pathlib.Path = MIGRATIONS_DIR) -> SchemaAuditState:
    """Derive cumulative cross-migration state (`table_coloc`, `type_hosts`, `dynamic_j_row_types`)."""
    state = SchemaAuditState.empty(BASELINE_PERSON_TABLES)
    if migrations_dir.is_dir():
        for path in sorted(migrations_dir.glob("*.sql")):
            _advance_schema_state_sql(path.read_text(encoding="utf-8"), state)
    return state


@functools.lru_cache(maxsize=4)
def _cached_schema_state(migrations_dir_str: str) -> SchemaAuditState:
    return derive_schema_state(pathlib.Path(migrations_dir_str))


def derive_person_tables(migrations_dir: pathlib.Path = MIGRATIONS_DIR) -> frozenset[str]:
    """Dynamically derive all person-carrying tables from `db/migrations/*.sql` UNION baseline floor."""
    return derive_schema_state(migrations_dir).person_tables


# ---------------------------------------------------------------------------
# 4. Invariant 1, 2, 4 Enforcement
# ---------------------------------------------------------------------------

@functools.lru_cache(maxsize=8192)
def _search_person_loc(text: str, *, strip_all_cc: bool = False) -> str | None:
    """Return the matched forbidden person-location term across normalized forms, or None."""
    norm_t = normalize_text(text, strip_all_cc=strip_all_cc)
    if m := _PERSON_LOC_RE.search(norm_t):
        return m.group(0)
    if strip_all_cc and any(c.isdigit() for c in norm_t):
        nodig_t = _TRAILING_DIGITS_RE.sub("", norm_t)
        if nodig_t != norm_t and (m := _PERSON_LOC_RE.search(nodig_t)):
            return m.group(0)
    if not text.islower() and not text.isupper():
        norm_id = normalize_ident(text)
        if norm_id != norm_t:
            if m := _PERSON_LOC_RE.search(norm_id):
                return m.group(0)
            if strip_all_cc and any(c.isdigit() for c in norm_id):
                nodig_id = _TRAILING_DIGITS_RE.sub("", norm_id)
                if nodig_id != norm_id and (m := _PERSON_LOC_RE.search(nodig_id)):
                    return m.group(0)
    return None


def _check_invariant_1(tokens: list[Token], allow_comment_policy: bool, violations: list[str]) -> None:
    for tok in tokens:
        if tok.kind == "COMMENT":
            if not allow_comment_policy:
                hit = _search_person_loc(tok.value)
                if hit:
                    violations.append(f"L{tok.line} [Inv1]: forbidden person-location term {hit!r} in comment")
        elif tok.kind == "IDENT":
            src = tok.value if tok.quoted else tok.raw
            if _search_person_loc(src, strip_all_cc=True):
                violations.append(f"L{tok.line} [Inv1]: forbidden person-location identifier {tok.value!r}")
        elif tok.kind == "STRING":
            for variant in (tok.value, decode_bytea_escapes(tok.value)):
                if not variant:
                    continue
                hit = _search_person_loc(variant)
                if hit:
                    violations.append(f"L{tok.line} [Inv1]: forbidden person-location term {hit!r} in string")
                    break


def _is_unary_op_position(code_tokens: list[Token], idx: int) -> bool:
    """True iff `code_tokens[idx]` sits in a unary prefix position (not binary infix)."""
    check_idx = idx - 1
    # Unwrap `OPERATOR(schema.op)` so `SELECT OPERATOR(pg_catalog.@@) b` is recognized as unary
    # while `a OPERATOR(pg_catalog.@@) b` is recognized as binary infix.
    if (
        idx >= 4
        and code_tokens[idx - 1].kind == "PUNCT"
        and code_tokens[idx - 1].value == "."
        and code_tokens[idx - 2].kind == "IDENT"
        and code_tokens[idx - 3].kind == "PUNCT"
        and code_tokens[idx - 3].value == "("
        and code_tokens[idx - 4].kind == "IDENT"
        and not code_tokens[idx - 4].quoted
        and norm_ident(code_tokens[idx - 4]) == "operator"
    ):
        check_idx = idx - 5
    if check_idx < 0:
        return True
    prev = code_tokens[check_idx]
    if prev.kind == "OP":
        return True
    if prev.kind == "PUNCT":
        return prev.value in ("(", "[", ",", ";", ".")
    if prev.kind == "IDENT" and not prev.quoted:
        return norm_ident(prev) in _UNARY_PREFIX_KWS
    return False


def _check_inv2_symbol(
    name: str,
    line: int,
    legacy_idents: frozenset[str],
    spatial_types: set[str],
    context: str,
    violations: list[str],
) -> None:
    if name in legacy_idents:
        return
    base = name.lstrip("_") if name.startswith("_") else name
    if name in FORBIDDEN_BASE_TYPES or base in FORBIDDEN_BASE_TYPES:
        violations.append(f"L{line} [Inv2]: forbidden spatial/network type {name!r}{context}")
    elif name in spatial_types or base in spatial_types:
        violations.append(f"L{line} [Inv2]: forbidden spatial/network-derived type {name!r}{context}")
    elif (
        name in FORBIDDEN_SPATIAL_NET_FUNCS
        or name.startswith(FORBIDDEN_SPATIAL_NET_PREFIXES)
    ):
        violations.append(f"L{line} [Inv2]: forbidden spatial/network function {name!r}{context}")


def _check_invariant_2(
    code_tokens: list[Token],
    legacy_idents: frozenset[str],
    spatial_types: set[str],
    violations: list[str],
) -> None:
    for idx, tok in enumerate(code_tokens):
        if tok.kind == "OP":
            if tok.value in FORBIDDEN_SPATIAL_NET_OPS:
                violations.append(f"L{tok.line} [Inv2]: forbidden spatial/network operator {tok.value!r}")
            elif tok.value in UNARY_ONLY_SPATIAL_NET_OPS and _is_unary_op_position(code_tokens, idx):
                violations.append(f"L{tok.line} [Inv2]: forbidden unary geometric operator {tok.value!r}")
            continue
        if tok.kind != "IDENT":
            continue
        _check_inv2_symbol(normalize_ident(tok.value), tok.line, legacy_idents, spatial_types, "", violations)


def _check_invariant_2_stmt(
    stmt: list[Token],
    legacy_idents: frozenset[str],
    spatial_types: set[str],
    type_hosts: dict[str, set[str]],
    violations: list[str],
) -> None:
    """Enforce Invariant 2 on PG18 `Sconst` / identifier option values in TYPE/AGGREGATE/OPERATOR DDL."""
    for host_obj, opt, parts, malformed, opt_line in _collect_ddl_option_symbols(stmt):
        if malformed:
            violations.append(f"L{opt_line} [Inv2]: malformed DDL option {opt!r} value (fail-closed)")
            if host_obj:
                _propagate_taint_set(spatial_types, type_hosts, host_obj)
            continue
        before_vs = len(violations)
        for name in parts:
            _check_inv2_symbol(
                name, opt_line, legacy_idents, spatial_types, f" in option {opt!r}", violations
            )
        if host_obj and len(violations) > before_vs:
            _propagate_taint_set(spatial_types, type_hosts, host_obj)
    for opt, val_tok, opt_line in _collect_ddl_op_options(stmt):
        if val_tok.kind == "OP":
            if val_tok.value in FORBIDDEN_SPATIAL_NET_OPS:
                violations.append(
                    f"L{opt_line} [Inv2]: forbidden spatial/network operator {val_tok.value!r} in option {opt!r}"
                )
        elif val_tok.kind == "STRING":
            try:
                inner = [t for t in tokenize_sql(val_tok.value) if t.kind != "COMMENT"]
            except MigrationLexError:
                violations.append(f"L{opt_line} [Inv2]: malformed operator option {opt!r} value (fail-closed)")
                continue
            for inner_tok in inner:
                if inner_tok.kind == "OP" and inner_tok.value in FORBIDDEN_SPATIAL_NET_OPS:
                    violations.append(
                        f"L{opt_line} [Inv2]: forbidden spatial/network operator {inner_tok.value!r} in option {opt!r}"
                    )


def _is_type_cast_target(tokens: list[Token], k: int) -> bool:
    """True iff `tokens[k]` is the type name of a `::type` or `::schema.type` cast."""
    if k >= 1 and tokens[k - 1].kind == "OP" and tokens[k - 1].value == "::":
        return True
    return (
        k >= 3
        and tokens[k - 1].kind == "PUNCT"
        and tokens[k - 1].value == "."
        and tokens[k - 2].kind == "IDENT"
        and tokens[k - 3].kind == "OP"
        and tokens[k - 3].value == "::"
    )


def _is_fk_ref_target(tokens: list[Token], k: int) -> bool:
    """True iff `tokens[k]` is the referenced table of a `REFERENCES [schema.]tbl` clause."""
    if k >= 1 and not tokens[k - 1].quoted and norm_ident(tokens[k - 1]) == "references":
        return True
    return (
        k >= 3
        and tokens[k - 1].kind == "PUNCT"
        and tokens[k - 1].value == "."
        and not tokens[k - 3].quoted
        and norm_ident(tokens[k - 3]) == "references"
    )


def _propagate_coloc(
    table_coloc: dict[str, set[str]],
    type_hosts: dict[str, set[str]],
    start_obj: str,
    added_tags: set[str],
    line: int,
    reason: str,
    violations: list[str],
) -> None:
    if not start_obj or not added_tags:
        return
    worklist = [start_obj]
    seen_objs: set[str] = set()
    while worklist:
        cur = worklist.pop()
        if cur in seen_objs:
            continue
        seen_objs.add(cur)
        tags = table_coloc.setdefault(cur, set())
        before = len(tags)
        tags.update(added_tags)
        if "person" in tags and "place" in tags and (cur == start_obj or len(tags) > before):
            violations.append(
                f"L{line} [Inv4]: forbidden person-place co-location on {cur!r} {reason}"
            )
        if len(tags) > before or cur == start_obj:
            for dep in type_hosts.get(cur, ()):
                worklist.append(dep)


def _record_table_col(
    table_coloc: dict[str, set[str]],
    type_hosts: dict[str, set[str]],
    tbl: str,
    col_raw: str,
    line: int,
    violations: list[str],
) -> None:
    if not tbl:
        return
    added: set[str] = set()
    if is_person_column(col_raw):
        added.add("person")
    if is_place_column(col_raw):
        added.add("place")
    if not added:
        return
    _propagate_coloc(table_coloc, type_hosts, tbl, added, line, f"via column {col_raw!r}", violations)


def _check_invariant_4_stmt(
    stmt: list[Token],
    in_plpgsql_body: bool,
    allow_pinned_jsonb: bool,
    table_coloc: dict[str, set[str]],
    type_hosts: dict[str, set[str]],
    dynamic_j_row_types: set[str],
    spatial_types: set[str],
    violations: list[str],
) -> None:
    if not stmt:
        return

    # 4a. Propagate RENAME TO on tables/types/views/domains before checking columns/attributes
    for old_name, new_name in _collect_renames_from_stmt(stmt):
        if old_name in type_hosts:
            type_hosts.setdefault(new_name, set()).update(type_hosts[old_name])
        type_hosts.setdefault(old_name, set()).add(new_name)
        if old_name in table_coloc:
            _propagate_coloc(
                table_coloc,
                type_hosts,
                new_name,
                set(table_coloc[old_name]),
                stmt[0].line,
                f"after RENAME TO {new_name!r}",
                violations,
            )
        if old_name in _J_ROW_TYPES or old_name in dynamic_j_row_types:
            _propagate_taint_set(dynamic_j_row_types, type_hosts, new_name)
        if old_name in FORBIDDEN_BASE_TYPES or old_name in spatial_types:
            _propagate_taint_set(spatial_types, type_hosts, new_name)

    # 4a'. Person-place column/attribute co-location across CREATE/ALTER TABLE and TYPE
    for tbl, col_raw, col_line in _collect_table_columns_from_stmt(stmt):
        _record_table_col(table_coloc, type_hosts, tbl, col_raw, col_line, violations)

    # 4a''. Propagate person/place, JSONB/J-row, and spatial taint through type/column references
    effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
    for host_obj, ref_type, ref_line in _collect_type_refs_from_stmt(stmt):
        base_type = ref_type.lstrip("_") if ref_type.startswith("_") else ref_type
        type_hosts.setdefault(ref_type, set()).add(host_obj)
        type_hosts.setdefault(base_type, set()).add(host_obj)
        src_tags = table_coloc.get(ref_type) or table_coloc.get(base_type)
        if src_tags:
            _propagate_coloc(
                table_coloc,
                type_hosts,
                host_obj,
                set(src_tags),
                ref_line,
                f"via composite type {ref_type!r}",
                violations,
            )
        if ref_type in _JSON_TYPES or base_type in _JSON_TYPES:
            _propagate_taint_set(dynamic_j_row_types, type_hosts, host_obj)
            effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
            if not allow_pinned_jsonb:
                violations.append(
                    f"L{ref_line} [Inv4]: unpinned {ref_type!r} in type/column reference on {host_obj!r}"
                )
        elif ref_type in effective_j_rows or base_type in effective_j_rows:
            _propagate_taint_set(dynamic_j_row_types, type_hosts, host_obj)
            effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
            if not allow_pinned_jsonb:
                violations.append(
                    f"L{ref_line} [Inv4]: unpinned J-row type {ref_type!r} in type/column reference on {host_obj!r}"
                )
        if (
            ref_type in FORBIDDEN_BASE_TYPES
            or base_type in FORBIDDEN_BASE_TYPES
            or ref_type in spatial_types
            or base_type in spatial_types
        ):
            if ref_type in spatial_types or base_type in spatial_types:
                violations.append(
                    f"L{ref_line} [Inv2]: forbidden spatial/network-derived type {ref_type!r} on {host_obj!r}"
                )
            _propagate_taint_set(spatial_types, type_hosts, host_obj)

    # 4a'''. Enforce Inv4 JSONB/J-row ratchet on DDL Sconst/IDENT options (TYPE/AGGREGATE/OPERATOR)
    for host_obj, opt, parts, malformed, opt_line in _collect_ddl_option_symbols(stmt):
        if malformed or not parts:
            continue
        if host_obj:
            for name in parts:
                base = name.lstrip("_") if name.startswith("_") else name
                if (
                    name in _JSON_TYPES
                    or base in _JSON_TYPES
                    or any(name.startswith(p) for p in _JSON_HANDLER_PREFIXES)
                ):
                    _propagate_taint_set(dynamic_j_row_types, type_hosts, host_obj)
                    effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
                    if not allow_pinned_jsonb:
                        violations.append(f"L{opt_line} [Inv4]: unpinned {name!r} in TYPE option {opt!r}")
                elif name in effective_j_rows or base in effective_j_rows:
                    _propagate_taint_set(dynamic_j_row_types, type_hosts, host_obj)
                    effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
                    if not allow_pinned_jsonb:
                        violations.append(f"L{opt_line} [Inv4]: unpinned J-row type {name!r} in TYPE option {opt!r}")
        elif not allow_pinned_jsonb and opt in ("stype", "mstype", "leftarg", "rightarg"):
            for name in parts:
                base = name.lstrip("_") if name.startswith("_") else name
                if name in _JSON_TYPES or base in _JSON_TYPES:
                    violations.append(f"L{opt_line} [Inv4]: unpinned {name!r} in DDL option {opt!r}")
                elif name in effective_j_rows or base in effective_j_rows:
                    violations.append(f"L{opt_line} [Inv4]: unpinned J-row type {name!r} in DDL option {opt!r}")

    # 4b. Unpinned %TYPE / %ROWTYPE indirection forbidden (can smuggle JSONB/J-row types)
    for i in range(1, len(stmt)):
        if (
            stmt[i].kind == "IDENT"
            and not stmt[i].quoted
            and norm_ident(stmt[i]) in ("type", "rowtype")
            and stmt[i - 1].kind == "OP"
            and stmt[i - 1].value == "%"
        ):
            violations.append(f"L{stmt[i].line} [Inv4]: forbidden %{norm_ident(stmt[i]).upper()} type indirection")

    # 4c. JSON/JSONB/XML/jsonpath & J-row ratchet + FOREIGN TABLE / MATVIEW / VIEW / CTAS/LIKE/INHERITS/OF guards
    effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
    n = len(stmt)
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        kw = norm_ident(tok)
        if kw == "create":
            j = idx + 1
            saw_foreign, saw_materialized = False, False
            while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
                mw = norm_ident(stmt[j])
                if mw == "foreign":
                    saw_foreign = True
                elif mw == "materialized":
                    saw_materialized = True
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "table":
                if saw_foreign:
                    violations.append(f"L{tok.line} [Inv4]: forbidden CREATE FOREIGN TABLE")
                tpos = j + 1
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "not", "exists"):
                    tpos += 1
                _, _, tpos = parse_dotted_target(stmt, tpos)
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value == "(":
                        depth += 1
                    elif tk.kind == "PUNCT" and tk.value == ")":
                        depth = max(0, depth - 1)
                    elif tk.kind == "IDENT":
                        w, prev = norm_ident(tk), stmt[k - 1]
                        if (
                            not tk.quoted
                            and not (prev.kind == "PUNCT" and prev.value == ".")
                            and depth == 0
                            and w in ("as", "inherits", "of")
                        ):
                            violations.append(f"L{tk.line} [Inv4]: forbidden CREATE TABLE ... {w.upper()}")
                        elif not tk.quoted and depth == 1 and w == "like" and prev.kind == "PUNCT" and prev.value in ("(", ","):
                            violations.append(f"L{tk.line} [Inv4]: forbidden CREATE TABLE (LIKE ...)")
                        elif not allow_pinned_jsonb:
                            if w in _JSON_TYPES and not _is_type_cast_target(stmt, k):
                                violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} column in CREATE TABLE")
                            elif depth == 1 and w in effective_j_rows and not _is_fk_ref_target(stmt, k) and not _is_type_cast_target(stmt, k):
                                violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in CREATE TABLE")
            elif target == "view":
                if saw_materialized:
                    violations.append(f"L{tok.line} [Inv4]: forbidden CREATE MATERIALIZED VIEW")
                vpos = j + 1
                while vpos < n and not stmt[vpos].quoted and norm_ident(stmt[vpos]) in ("if", "not", "exists"):
                    vpos += 1
                _, view_name, _ = parse_dotted_target(stmt, vpos)
                if view_name:
                    dynamic_j_row_types.add(view_name)
                    dynamic_j_row_types.add(f"_{view_name}")
                    effective_j_rows = _J_ROW_TYPES | dynamic_j_row_types
            elif target in ("function", "procedure"):
                depth, saw_params, in_ret, in_out, just_skipped = 0, False, False, False, False
                k = j + 1
                while k < n:
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value == "(":
                        depth += 1
                        just_skipped = False
                    elif tk.kind == "PUNCT" and tk.value == ")":
                        if depth == 1:
                            saw_params = True
                            in_out = False
                        depth = max(0, depth - 1)
                        just_skipped = False
                    elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                        in_out = False
                        just_skipped = False
                    elif tk.kind == "IDENT":
                        w = norm_ident(tk)
                        prev_dot = stmt[k - 1].kind == "PUNCT" and stmt[k - 1].value == "."
                        if depth == 0 and saw_params and not tk.quoted and not prev_dot:
                            if w == "set" and is_fn_set_clause_start(stmt, k, just_skipped):
                                k = skip_fn_set_clause(stmt, k)
                                just_skipped = True
                                continue
                            if w == "reset" and is_fn_reset_clause_start(stmt, k, just_skipped):
                                k = skip_fn_reset_clause(stmt, k)
                                just_skipped = True
                                continue
                            if w == "as" or is_fn_body_start(stmt, k, saw_params, just_skipped):
                                break
                        just_skipped = False
                        if depth == 0 and not tk.quoted and not prev_dot and w == "returns":
                            in_ret = True
                        elif depth == 1 and not tk.quoted and not prev_dot and w in ("out", "inout"):
                            in_out = True
                        elif w in ("record", "_record") and (in_ret or in_out):
                            violations.append(f"L{tk.line} [Inv4]: forbidden {w!r} return/OUT type in CREATE {target.upper()}")
                        elif not allow_pinned_jsonb:
                            if w in _JSON_TYPES and (in_ret or in_out):
                                violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} return/OUT type in CREATE {target.upper()}")
                            elif w in effective_j_rows and (in_ret or depth >= 1):
                                violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in CREATE {target.upper()}")
                    else:
                        just_skipped = False
                    k += 1
            elif target in ("domain", "type") and not allow_pinned_jsonb:
                _, _, tpos = parse_dotted_target(stmt, j + 1)
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind != "IDENT":
                        continue
                    w = norm_ident(tk)
                    if w in _JSON_TYPES and not _is_type_cast_target(stmt, k):
                        violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} in CREATE {target.upper()}")
                    elif w in effective_j_rows and not _is_type_cast_target(stmt, k):
                        violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in CREATE {target.upper()}")
            elif (
                not allow_pinned_jsonb
                and (
                    target == "cast"
                    or (target == "operator" and j + 1 < n and not stmt[j + 1].quoted and norm_ident(stmt[j + 1]) == "class")
                )
            ):
                label = "CREATE CAST" if target == "cast" else "CREATE OPERATOR CLASS"
                start_k = j + 1 if target == "cast" else j + 2
                for k in range(start_k, n):
                    tk = stmt[k]
                    if tk.kind != "IDENT":
                        continue
                    w = norm_ident(tk)
                    if w in _JSON_TYPES and not _is_type_cast_target(stmt, k):
                        violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} in {label}")
                    elif w in effective_j_rows and not _is_type_cast_target(stmt, k):
                        violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in {label}")
        elif kw == "alter":
            j = idx + 1
            saw_foreign, saw_materialized = False, False
            while j < n and norm_ident(stmt[j]) in _CREATE_MODS:
                mw = norm_ident(stmt[j])
                if mw == "foreign":
                    saw_foreign = True
                elif mw == "materialized":
                    saw_materialized = True
                j += 1
            target = norm_ident(stmt[j]) if (j < n and not stmt[j].quoted) else ""
            if target == "table":
                if saw_foreign:
                    violations.append(f"L{tok.line} [Inv4]: forbidden ALTER FOREIGN TABLE")
                tpos = j + 1
                while tpos < n and not stmt[tpos].quoted and norm_ident(stmt[tpos]) in ("if", "exists", "only"):
                    tpos += 1
                _, _, tpos = parse_dotted_target(stmt, tpos)
                depth = 0
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif tk.kind == "IDENT":
                        w = norm_ident(tk)
                        if depth == 0 and not tk.quoted and w == "inherit":
                            violations.append(f"L{tk.line} [Inv4]: forbidden ALTER TABLE INHERIT")
                        if not allow_pinned_jsonb:
                            is_alter_obj_name = (
                                not stmt[k - 1].quoted
                                and norm_ident(stmt[k - 1]) in ("trigger", "constraint")
                                and k >= 2
                                and not stmt[k - 2].quoted
                                and norm_ident(stmt[k - 2]) in _ALTER_OBJ_PREVS
                            )
                            if w in _JSON_TYPES and not _is_type_cast_target(stmt, k):
                                violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} column in ALTER TABLE")
                            elif (
                                depth == 0
                                and w in effective_j_rows
                                and not _is_fk_ref_target(stmt, k)
                                and not is_alter_obj_name
                                and not _is_type_cast_target(stmt, k)
                            ):
                                violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in ALTER TABLE")
            elif target == "view" and saw_materialized:
                violations.append(f"L{tok.line} [Inv4]: forbidden ALTER MATERIALIZED VIEW")
            elif target in ("type", "domain") and not allow_pinned_jsonb:
                _, _, tpos = parse_dotted_target(stmt, j + 1)
                for k in range(tpos, n):
                    tk = stmt[k]
                    if tk.kind != "IDENT":
                        continue
                    w = norm_ident(tk)
                    is_obj_name = (
                        not stmt[k - 1].quoted
                        and norm_ident(stmt[k - 1]) in ("constraint", "attribute")
                        and k >= 2
                        and not stmt[k - 2].quoted
                        and norm_ident(stmt[k - 2]) in _ALTER_OBJ_PREVS
                    )
                    if w in _JSON_TYPES and not _is_type_cast_target(stmt, k):
                        violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} in ALTER {target.upper()}")
                    elif w in effective_j_rows and not is_obj_name and not _is_type_cast_target(stmt, k):
                        violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in ALTER {target.upper()}")

    # 4d. SELECT ... INTO outside PL/pgSQL creates a persistent table outside CREATE TABLE
    if not in_plpgsql_body:
        select_stack = [False]
        for k, tk in enumerate(stmt):
            if tk.kind == "PUNCT" and tk.value == "(":
                select_stack.append(False)
            elif tk.kind == "PUNCT" and tk.value == ")":
                if len(select_stack) > 1:
                    select_stack.pop()
            elif tk.kind == "IDENT" and not tk.quoted:
                w = norm_ident(tk)
                if w == "select" and not (k > 0 and stmt[k - 1].kind == "PUNCT" and stmt[k - 1].value == "."):
                    select_stack[-1] = True
                elif select_stack[-1] and w == "into":
                    violations.append(f"L{tk.line} [Inv4]: forbidden SELECT ... INTO outside PL/pgSQL")


def _walk_scope(
    tokens: list[Token],
    *,
    is_top_level: bool,
    in_plpgsql_body: bool,
    depth: int,
    flags: str,
    table_coloc: dict[str, set[str]],
    type_hosts: dict[str, set[str]],
    dynamic_j_row_types: set[str],
    spatial_types: set[str],
    violations: list[str],
) -> None:
    if depth > 4:
        violations.append("L1 [Lex]: excessive nested SQL body depth (fail-closed)")
        return
    legacy = frozenset(({"family"} if "F" in flags else set()) | ({"box"} if "B" in flags else set()))
    _check_invariant_1(tokens, ("C" in flags) and is_top_level, violations)
    code_tokens = [t for t in tokens if t.kind != "COMMENT"]
    _check_invariant_2(code_tokens, legacy, spatial_types, violations)
    atomic_depth = 0
    for stmt in split_statements(code_tokens):
        for idx in range(len(stmt) - 1):
            if (
                stmt[idx].kind == "IDENT" and not stmt[idx].quoted and norm_ident(stmt[idx]) == "begin"
                and stmt[idx + 1].kind == "IDENT" and not stmt[idx + 1].quoted and norm_ident(stmt[idx + 1]) == "atomic"
            ):
                atomic_depth += 1
        bodies = extract_routine_bodies(stmt)
        _check_invariant_2_stmt(stmt, legacy, spatial_types, type_hosts, violations)
        _check_invariant_4_stmt(
            stmt,
            in_plpgsql_body=in_plpgsql_body and atomic_depth == 0,
            allow_pinned_jsonb="J" in flags,
            table_coloc=table_coloc,
            type_hosts=type_hosts,
            dynamic_j_row_types=dynamic_j_row_types,
            spatial_types=spatial_types,
            violations=violations,
        )
        if (
            atomic_depth > 0
            and len(stmt) == 1
            and stmt[0].kind == "IDENT"
            and not stmt[0].quoted
            and norm_ident(stmt[0]) == "end"
        ):
            atomic_depth -= 1
        for body_tok, is_plpgsql in bodies:
            try:
                inner = tokenize_sql(body_tok.value)
            except MigrationLexError as exc:
                violations.append(f"L{body_tok.line} [Lex]: nested body lex error: {exc}")
                continue
            _walk_scope(
                inner,
                is_top_level=False,
                in_plpgsql_body=is_plpgsql,
                depth=depth + 1,
                flags=flags,
                table_coloc=table_coloc,
                type_hosts=type_hosts,
                dynamic_j_row_types=dynamic_j_row_types,
                spatial_types=spatial_types,
                violations=violations,
            )


def _audit_sql_with_state(filename: str, sql: str, state: SchemaAuditState) -> list[str]:
    """Audit a single migration while advancing `state` in place."""
    digest = hashlib.sha256(sql.encode("utf-8")).hexdigest()
    pin = PINNED_MIGRATIONS.get(filename)
    flags = pin[1] if (pin is not None and pin[0] == digest) else ""
    try:
        tokens = tokenize_sql(sql)
    except MigrationLexError as exc:
        return [f"L1 [Lex]: {exc}"]
    violations: list[str] = []
    _walk_scope(
        tokens,
        is_top_level=True,
        in_plpgsql_body=False,
        depth=0,
        flags=flags,
        table_coloc=state.table_coloc,
        type_hosts=state.type_hosts,
        dynamic_j_row_types=state.dynamic_j_row_types,
        spatial_types=state.spatial_types,
        violations=violations,
    )
    return violations


def audit_migration_sequence(
    migrations: Iterable[tuple[str, str]],
    *,
    initial_state: SchemaAuditState | None = None,
) -> dict[str, list[str]]:
    """Audit an ordered sequence of `(filename, sql)` migrations with cumulative cross-migration state."""
    state = initial_state.clone() if initial_state is not None else SchemaAuditState.empty()
    results: dict[str, list[str]] = {}
    for filename, sql in migrations:
        results[filename] = _audit_sql_with_state(filename, sql, state)
    return results


def audit_sql(
    filename: str,
    sql: str,
    *,
    person_tables: frozenset[str] | None = None,
    prior_state: SchemaAuditState | None = None,
) -> list[str]:
    """Run fail-closed Invariants 1, 2, and 4 over a single SQL migration."""
    if prior_state is not None:
        state = prior_state.clone()
        if person_tables is not None:
            for tbl in person_tables:
                state.table_coloc.setdefault(tbl, set()).add("person")
    elif person_tables is not None:
        state = SchemaAuditState.empty(person_tables)
    else:
        state = _cached_schema_state(str(MIGRATIONS_DIR)).clone()
    return _audit_sql_with_state(filename, sql, state)


check_migration_sql = audit_sql


# ---------------------------------------------------------------------------
# 5. Comprehensive Unit & Adversarial Tests (Lexer, Inv1, Inv2, Inv4, Repo)
# ---------------------------------------------------------------------------

class SqlMigrationLexerTests(unittest.TestCase):
    def test_comments_and_nested_block_comments(self) -> None:
        toks = tokenize_sql("-- line one\n/* outer /* inner */ still comment */ SELECT 1;")
        kinds = [t.kind for t in toks]
        self.assertEqual(kinds, ["COMMENT", "COMMENT", "IDENT", "NUM", "PUNCT"])
        self.assertEqual(toks[0].value, " line one")
        self.assertEqual(toks[1].value, " outer /* inner */ still comment ")
        # Bare \r ends a single-line comment per PG18 scan.l
        cr_toks = tokenize_sql("-- comment\rSELECT 1;")
        self.assertEqual([t.kind for t in cr_toks], ["COMMENT", "IDENT", "NUM", "PUNCT"])
        # Unterminated nested block comment fails closed
        with self.assertRaises(MigrationLexError):
            tokenize_sql("/* outer /* inner */ unterminated")

    def test_quoted_strings_escapes_unicode_dollar_and_hex(self) -> None:
        # Doubled quotes in '...' and "..."
        toks = tokenize_sql("SELECT 'it''s', \"col\"\"name\";")
        self.assertEqual(toks[1].value, "it's")
        self.assertEqual(toks[3].value, 'col"name')
        self.assertTrue(toks[3].quoted)

        # PG18 E'...' byte-level escapes: lowercase \x is hex, uppercase \X is literal 'X'
        self.assertEqual(tokenize_sql("SELECT E'\\x67\\x70\\x73';")[1].value, "gps")
        self.assertEqual(tokenize_sql("SELECT E'\\X2F\\X2A';")[1].value, "X2FX2A")
        self.assertEqual(tokenize_sql("SELECT E'\\147\\160\\163';")[1].value, "gps")
        self.assertEqual(tokenize_sql("SELECT E'\\u0067\\U00000070s';")[1].value, "gps")

        # U&'...' and U&"..." with default and custom UESCAPE (preserving interspersed comments)
        u_str = tokenize_sql("SELECT U&'\\0067ps', U&'!0070oint' /* note */ UESCAPE '!';")
        self.assertEqual([t.value for t in u_str if t.kind == "STRING"], ["gps", "point"])
        self.assertEqual([t.value for t in u_str if t.kind == "COMMENT"], [" note "])
        u_id = tokenize_sql('SELECT U&"!0067eo" UESCAPE \'!\';')
        self.assertEqual(u_id[1].kind, "IDENT")
        self.assertEqual(u_id[1].value, "geo")
        self.assertTrue(u_id[1].quoted)

        # Dollar-quoted strings with empty and named tags
        dq = tokenize_sql("SELECT $$hello\nworld$$, $tag$body$$inner$$$tag$;")
        self.assertEqual([t.value for t in dq if t.kind == "STRING"], ["hello\nworld", "body$$inner$$"])

        # X'...' hex string (including multi-line continuation) and B'...' bit string
        xb = tokenize_sql("SELECT X'67'\n'7073', B'0101';")
        self.assertEqual([t.value for t in xb if t.kind == "STRING"], ["gps", "0101"])

        # Unterminated string & illegal UESCAPE fail closed
        with self.assertRaises(MigrationLexError):
            tokenize_sql("SELECT 'unterminated")
        with self.assertRaises(MigrationLexError):
            tokenize_sql("SELECT U&'abc' UESCAPE '+';")

    def test_normalizer_homoglyphs_zero_width_camelcase_and_bytea(self) -> None:
        # Cyrillic / Greek / Armenian / small-caps / fullwidth / combining marks / invisible fillers
        self.assertEqual(normalize_ident("l\u043engitude"), "longitude")
        self.assertEqual(normalize_ident("\u03f2oords"), "coords")
        self.assertEqual(normalize_ident("\u0570ome_address"), "home_address")
        self.assertEqual(normalize_ident("gp\ua731"), "gps")
        self.assertEqual(normalize_ident("\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45"), "latitude")
        self.assertEqual(normalize_ident("po\u0301int"), "point")
        self.assertEqual(normalize_ident("lat\u200bitude"), "latitude")
        self.assertEqual(normalize_ident("lat\u2800itude"), "latitude")
        self.assertEqual(normalize_ident("lat\x07itude"), "latitude")
        # Mixed-case obfuscation stays intact in normalize_ident
        self.assertEqual(normalize_ident("PoInt"), "point")
        self.assertEqual(normalize_ident("LaTiTuDe"), "latitude")
        # camelCase splitting + whitespace/underscore normalization in normalize_text
        self.assertEqual(normalize_text("userLocation"), "user location")
        self.assertEqual(normalize_text("GPSCoord"), "gps coord")
        self.assertEqual(normalize_text("user\u200bLocation"), "user location")
        self.assertEqual(normalize_text("home   address"), "home address")
        self.assertEqual(normalize_text("remote___addr"), "remote_addr")
        # Bytea hex (with spaces) and octal decoding
        self.assertEqual(decode_bytea_escapes("\\x 67 70 73"), "gps")
        self.assertEqual(decode_bytea_escapes("\\147\\160\\163"), "gps")
        self.assertEqual(decode_bytea_escapes("plain text"), "")

    def test_split_statements_and_routine_body_extraction(self) -> None:
        sql = (
            "CREATE TABLE spine.a (id uuid);\n"
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql "
            "SET search_path = pg_catalog, pg_temp AS $fn$ BEGIN PERFORM 1; END $fn$;\n"
            "DO LANGUAGE sql $$ SELECT 1; $$;"
        )
        stmts = split_statements(tokenize_sql(sql))
        self.assertEqual(len(stmts), 3)
        fn_bodies = extract_routine_bodies(stmts[1])
        self.assertEqual(len(fn_bodies), 1)
        self.assertEqual(fn_bodies[0][1], True)
        self.assertIn("PERFORM 1", fn_bodies[0][0].value)
        do_bodies = extract_routine_bodies(stmts[2])
        self.assertEqual(len(do_bodies), 1)
        self.assertEqual(do_bodies[0][1], False)
        self.assertIn("SELECT 1", do_bodies[0][0].value)


class NoPersonLocationSchemaGuardTests(unittest.TestCase):
    def _assert_rejected(self, sql: str, needle: str = "", filename: str = "9999_attack.sql") -> None:
        vs = audit_sql(filename, sql)
        self.assertTrue(vs, f"Expected rejection for SQL:\n{sql}")
        if needle:
            self.assertIn(needle, "\n".join(vs), f"Expected {needle!r} in:\n" + "\n".join(vs))

    def _assert_allowed(self, sql: str, filename: str = "9999_safe.sql") -> None:
        vs = audit_sql(filename, sql)
        self.assertEqual(vs, [], f"Unexpected violations for SQL:\n{sql}\nGot: {vs}")

    def test_all_landed_migrations_pass_within_budget(self) -> None:
        sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        self.assertGreaterEqual(len(sql_files), 157)
        migrations = [(p.name, p.read_text(encoding="utf-8")) for p in sql_files]
        # The alarm ends a regex that explodes, which the count of lines below cannot see (the whole corpus costs 0.7 s).
        with work_count.cpu_alarm(30):
            results = audit_migration_sequence(migrations)
        failures = [f"{fn}: {vs[:3]}" for fn, vs in results.items() if vs]
        self.assertEqual(failures, [], "Landed migration false positives:\n" + "\n".join(failures))
        # What the guard costs: lines of Python for each character of the longest migration (measured: about 21). A
        # clock turned red on a slow machine and with each migration added; a guard whose cost grows with the square
        # of the text passes this limit many times over.
        name, sql = max(migrations, key=lambda migration: len(migration[1]))
        with work_count.lines(100 * len(sql)) as alone:
            audit_sql(name, sql, prior_state=SchemaAuditState.empty())
        # And it must not grow with the number of migrations before it: against the state that all of them leave behind
        # the same text costs 47 lines more in 3,000,000. One look through its tables at every token is 9 %.
        _cached_schema_state(str(MIGRATIONS_DIR))
        with work_count.lines(alone.count + alone.count // 100):
            audit_sql(name, sql)

    def test_all_pinned_migrations_exist_and_match_sha256(self) -> None:
        for fn, (expected, _) in PINNED_MIGRATIONS.items():
            path = MIGRATIONS_DIR / fn
            self.assertTrue(path.is_file(), f"Missing pinned migration {fn}")
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, f"SHA-256 drift on {fn}")

    def test_tampered_pinned_migrations_fail_closed(self) -> None:
        # Policy comment pin (C)
        orig011 = (MIGRATIONS_DIR / "0011_content_keys.sql").read_text(encoding="utf-8")
        self._assert_allowed(orig011, filename="0011_content_keys.sql")
        self._assert_rejected(orig011 + "\n", "[Inv1]", filename="0011_content_keys.sql")
        # Legacy box pin (B)
        orig146 = (
            MIGRATIONS_DIR / "0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql"
        ).read_text(encoding="utf-8")
        self._assert_allowed(orig146, filename="0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql")
        self._assert_rejected(orig146 + "\n", "[Inv2]", filename="0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql")
        # JSONB pin (J)
        orig157 = (MIGRATIONS_DIR / "0157_two_human_dual_control.sql").read_text(encoding="utf-8")
        self._assert_allowed(orig157, filename="0157_two_human_dual_control.sql")
        self._assert_rejected(orig157 + "\n", "[Inv4]", filename="0157_two_human_dual_control.sql")

    def test_cohort2_migration_shapes_pass(self) -> None:
        # Representative Cohort 2 shapes (0158-0162: role grant, global freeze trigger,
        # monotonic card/report triggers, EH artifact guards, 6-table trigger guards)
        for sql in (
            "BEGIN; GRANT console_reader TO spine_app; COMMIT;",
            (
                "BEGIN;\n"
                "CREATE FUNCTION spine.freeze_episodes_global_requires_owner() RETURNS trigger\n"
                "LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$\n"
                "DECLARE is_privileged boolean := false;\n"
                "BEGIN\n"
                "  IF NEW.tenant_id IS NULL OR NEW.scope = 'global' THEN\n"
                "    SELECT COALESCE(r.rolsuper, false) INTO is_privileged\n"
                "    FROM pg_catalog.pg_roles r WHERE r.rolname = current_user;\n"
                "  END IF;\n"
                "  RETURN NEW;\n"
                "END $$;\n"
                "CREATE TRIGGER freeze_global BEFORE INSERT ON spine.send_freeze_episodes\n"
                "  FOR EACH ROW EXECUTE FUNCTION spine.freeze_episodes_global_requires_owner();\n"
                "ALTER TABLE spine.send_freeze_episodes ENABLE ALWAYS TRIGGER freeze_global;\n"
                "COMMIT;"
            ),
            (
                "BEGIN;\n"
                "CREATE FUNCTION spine.check_monotonic() RETURNS trigger LANGUAGE plpgsql\n"
                "SET search_path = pg_catalog, pg_temp AS $$\n"
                "DECLARE expected_payload pg_catalog.jsonb := pg_catalog.jsonb_build_object('k', 'v');\n"
                "BEGIN\n"
                "  IF (pg_catalog.to_jsonb(OLD) OPERATOR(pg_catalog.-) 'zone'::pg_catalog.text)::pg_catalog.text\n"
                "     IS DISTINCT FROM\n"
                "     (pg_catalog.to_jsonb(NEW) OPERATOR(pg_catalog.-) 'zone'::pg_catalog.text)::pg_catalog.text THEN\n"
                "    RAISE EXCEPTION 'changed';\n"
                "  END IF;\n"
                "  IF NEW.payload OPERATOR(pg_catalog.?) '_w6_3_shield'\n"
                "     AND (NEW.payload OPERATOR(pg_catalog.->) 'k') IS NOT NULL\n"
                "     AND 'abc' OPERATOR(pg_catalog.~) '^a' THEN\n"
                "    RETURN NEW;\n"
                "  END IF;\n"
                "  RETURN NEW;\n"
                "END $$;\n"
                "CREATE TRIGGER check_mono BEFORE UPDATE ON spine.cards\n"
                "  FOR EACH ROW EXECUTE FUNCTION spine.check_monotonic();\n"
                "COMMIT;"
            ),
        ):
            self._assert_allowed(sql)

    def test_invariant1_person_location_identifiers_comments_strings_and_obfuscation(self) -> None:
        for col in (
            "latitude", "longitude", "lat", "lon", "lng", "lat_e7", "lon_e7", "lng_e7",
            "lat_lng", "gps_fix", "geohash", "geojson", "coords", "coordinate",
            "user_location", "person_location", "member_location", "reporter_location",
            "device_location", "home_address", "street_address", "ip_address",
            "client_ip", "remote_ip", "source_ip", "visitor_ip", "remote_addr",
            "client_addr", "postal_code", "zip_code", "last_known_location",
            "mac_address", "bssid", "ssid", "cell_tower", "imei", "imsi", "idfa",
            "h3_index", "s2_cell_id", "device_fingerprint", "wifi_mac",
            "bluetooth_mac", "beacon_id", "location_history", "location_trace",
            "tracking_id", "latitude1", "gps1", "geohash7", "lat1", "lon2", "lng3",
        ):
            self._assert_rejected(f"CREATE TABLE spine.t (id uuid, {col} text);", "[Inv1]")

        # camelCase, mixed-case, homoglyphs, zero-width, control chars, U& escapes, bytea, nested bodies
        for sql in (
            'CREATE TABLE spine.t (id uuid, "userLocation" text);',
            'CREATE TABLE spine.t (id uuid, "remoteAddr" text);',
            'CREATE TABLE spine.t (id uuid, "postalCode" text);',
            'CREATE TABLE spine.t (id uuid, "LaTiTuDe" text);',
            'CREATE TABLE spine.t (id uuid, "l\u043engitude" text);',
            'CREATE TABLE spine.t (id uuid, "\u03f2oords" text);',
            'CREATE TABLE spine.t (id uuid, "\u0570ome_address" text);',
            'CREATE TABLE spine.t (id uuid, "\u057dser_location" text);',
            'CREATE TABLE spine.t (id uuid, "\u0581ps" text);',
            'CREATE TABLE spine.t (id uuid, "geo\u04bbash" text);',
            'CREATE TABLE spine.t (id uuid, "\u029fatitude" text);',
            'CREATE TABLE spine.t (id uuid, "gp\ua731" text);',
            'CREATE TABLE spine.t (id uuid, "\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45" text);',
            'CREATE TABLE spine.t (id uuid, "lat\u200bitude" text);',
            'CREATE TABLE spine.t (id uuid, "lat\u2800itude" text);',
            'CREATE TABLE spine.t (id uuid, "lat\u1680itude" text);',
            'CREATE TABLE spine.t (id uuid, "lat\x07itude" text);',
            'CREATE TABLE spine.t (id uuid, "g\u115fp\u1160s" text);',
            'CREATE TABLE spine.t (id uuid, U&"\\0067ps" text);',
            'CREATE TABLE spine.t (id uuid, U&"\\+000067eohash" text);',
            "COMMENT ON TABLE spine.cards IS 'Stores reporter_location';",
            "-- store user_location here\nCREATE TABLE spine.t (id uuid);",
            "/* outer /* inner gps_fix */ end */\nCREATE TABLE spine.t (id uuid);",
            "SELECT 'a'\n-- user_location hidden in continuation\n'b';",
            'CREATE TABLE spine.t (id uuid, U&"safe" /* gps_fix */ UESCAPE \'!\' text);',
            "SELECT E'\\xcf'\n-- comment\n'\\xb2oords';",
            "SELECT '\\147\\160\\163'::bytea;",
            "SELECT '\\x 67 70 73'::bytea;",
            "SELECT E'\\\\x677073'::bytea;",
            "SELECT X'67'\n'7073';",
            # Recursive DO & CREATE FUNCTION bodies
            "DO $$ BEGIN PERFORM 1; /* gps_fix */ END $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $$ CREATE TABLE spine.t (id uuid, U&\"\\0067ps\" text); $$;",
        ):
            self._assert_rejected(sql, "[Inv1]")

        # Campus/building/zone/room/place institutional vocabulary stays allowed
        self._assert_allowed(
            "-- Campus building, zone, room, floor, wing, hall, and place metadata.\n"
            "CREATE TABLE spine.campus_places (place_id uuid PRIMARY KEY, campus_code text, "
            "building_name text, zone_ref text, room_number text, search_path_note text, "
            "single_line_summary text, timeline_label text, coordinator_relay_note text, outbox_ref text);"
        )

    def test_invariant2_spatial_network_types_pg_stat_prefix_and_operators(self) -> None:
        # Spatial & network base types and array types (+ homoglyph/NFKD/U& obfuscation)
        for typ in (
            "point", "line", "lseg", "box", "path", "polygon", "circle", "inet", "cidr",
            "macaddr", "macaddr8", "geometry", "geography", "raster", "topogeometry",
            "cube", "earth", "_point", "_box", "_inet", '"PoInt"', '"p\u043eint"',
            '"\u03f9idr"', '"p\u3164oint"', '"i\uffa0net"', '"po\u0301int"', 'U&"!0070oint" UESCAPE \'!\'',
        ):
            self._assert_rejected(f"CREATE TABLE spine.t (x {typ});", "[Inv2]")

        # Spatial/network functions AND pg_stat_* prefix curing [P1-5]
        for fn in (
            "width(x)", "height(x)", "area(x)", "center(x)", "diameter(x)", "radius(x)",
            "npoints(x)", "slope(a, b)", "inet_client_addr()", "inet_client_port()",
            "inet_server_addr()", "host(x)", "hostmask(x)", "masklen(x)", "netmask(x)",
            "network(x)", "set_masklen(x, 24)", "broadcast(x)", "abbrev(x)", "family(x)",
            "point_distance(a, b)", "box_contain_pt(a, b)", "pt_contained_poly(a, b)",
            "pt_contained_circle(a, b)", "network_subeq(a, b)", "inetnot(a)", "on_pb(a, b)",
            "dist_lb(a, b)", "isvertical(a)", "ishorizontal(a)", "isperp(a, b)", "isparallel(a, b)",
            "st_makepoint(1, 2)", "postgis_version()", "ll_to_earth(1, 2)", "earth_distance(a, b)",
            "earth_box(a, 10)", "pg_hba_file_rules()", "pg_file_settings()",
            # [P1-5] Blanket pg_stat_* prefix blocks all PG18 & future pg_stat_* functions/views
            "pg_stat_get_wal_receiver()",
            "pg_stat_get_activity(1)",
            "pg_stat_get_ssl(1)",
            "pg_stat_get_gssapi(1)",
            "pg_stat_get_wal_senders()",
            "pg_stat_get_backend_client_addr(1)",
            "pg_stat_file('PG_VERSION')",
            "pg_stat_future_pg19_client_info()",
        ):
            self._assert_rejected(f"SELECT {fn} FROM spine.t;", "[Inv2]")

        for view in ("pg_stat_activity", "pg_stat_ssl", "pg_stat_replication", "pg_stat_wal_receiver"):
            self._assert_rejected(f"SELECT * FROM {view};", "[Inv2]")

        # Spatial/network-only SQL operators (top-level and inside nested function/DO bodies)
        for op in sorted(FORBIDDEN_SPATIAL_NET_OPS):
            self._assert_rejected(f"SELECT a {op} b FROM spine.t;", "[Inv2]")
            self._assert_rejected(f"DO $$ BEGIN PERFORM a {op} b FROM spine.t; END $$;", "[Inv2]")
        for op in sorted(UNARY_ONLY_SPATIAL_NET_OPS):
            self._assert_rejected(f"SELECT {op} b FROM spine.t;", "[Inv2]")
            self._assert_rejected(f"DO $$ BEGIN PERFORM {op} b FROM spine.t; END $$;", "[Inv2]")

        # Spatial type hidden inside DO / CREATE FUNCTION body
        self._assert_rejected(
            "DO $$ BEGIN CREATE TABLE spine.t (p point); END $$;", "[Inv2]"
        )
        self._assert_rejected(
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS $$ SELECT pg_stat_get_wal_receiver()::text; $$;",
            "[Inv2]",
        )

    def test_invariant4_dynamic_person_tables_colocation_and_jsonb_ratchet(self) -> None:
        # [P1-4] Dynamic discovery derives real person tables from db/migrations/*.sql UNION baseline floor
        discovered = derive_person_tables(MIGRATIONS_DIR)
        for expected_tbl in (
            "events", "operators", "send_freeze_episodes", "page_manual_fallbacks",
            "ai_prose", "declared_dependencies", "dek_registry", "deliveries",
            "endpoint_suppressions", "member_contacts", "member_sign_ins",
            "memberships", "reports", "restore_reach_tasks", "retention_clocks",
            "notices", "approvals", "appeals", "assignments", "escalation_tasks",
            "legal_holds", "record_requests", "dual_control_requests",
            # Dynamically discovered beyond baseline floor (e.g. emergency_handoff_artifacts,
            # routing_records, delivery_projections, coherence_tasks, witness_acks)
            "emergency_handoff_artifacts", "routing_records", "delivery_projections",
            "coherence_tasks", "witness_acks",
        ):
            self.assertIn(expected_tbl, discovered, f"Missing expected person table {expected_tbl!r}")

        # Dynamic discovery catches a brand-new person table added in a temporary migrations dir
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = pathlib.Path(tmp)
            (tmp_dir / "0200_new_operator_log.sql").write_text(
                "CREATE TABLE spine.future_shift_log (log_id uuid PRIMARY KEY, operator_id uuid NOT NULL);\n",
                encoding="utf-8",
            )
            dyn_tables = derive_person_tables(tmp_dir)
            self.assertIn("future_shift_log", dyn_tables)
            vs = audit_sql(
                "0201_sneaky_place.sql",
                "ALTER TABLE spine.future_shift_log ADD COLUMN room_id text;",
                person_tables=dyn_tables,
            )
            self.assertTrue(vs and "[Inv4]" in vs[0], f"Expected Inv4 rejection, got: {vs}")

        # Explicit [P1-4] ALTER TABLE ADD / RENAME witnesses on events, operators,
        # send_freeze_episodes, page_manual_fallbacks, reports, member_contacts, and dynamic tables
        for sql in (
            "ALTER TABLE spine.events ADD COLUMN room_id text;",
            "ALTER TABLE spine.events ADD room_id text;",
            "ALTER TABLE spine.operators ADD COLUMN room_id text;",
            "ALTER TABLE spine.operators ADD COLUMN IF NOT EXISTS building_id text;",
            "ALTER TABLE spine.send_freeze_episodes RENAME COLUMN reason TO room_id;",
            "ALTER TABLE spine.send_freeze_episodes RENAME reason TO room_id;",
            "ALTER TABLE spine.page_manual_fallbacks ADD COLUMN building_id text;",
            "ALTER TABLE spine.page_manual_fallbacks RENAME COLUMN outcome TO floor_id;",
            "ALTER TABLE spine.reports ADD COLUMN room_id text;",
            "ALTER TABLE spine.reports RENAME COLUMN card_id TO room_id;",
            "ALTER TABLE mydb.spine.member_contacts ADD COLUMN room_id text;",
            "ALTER TABLE spine.routing_records ADD COLUMN room_id text;",
            "ALTER TABLE spine.events ADD COLUMN \"roomId\" text;",
            # Same-table CREATE TABLE person + place co-location (including camelCase & multi-stmt)
            "CREATE TABLE spine.checkins (id uuid, member_id uuid, room_id text);",
            "CREATE TABLE spine.presence (id uuid, person_id uuid, building_id text);",
            "CREATE TABLE spine.tracker (id uuid, reporter_id uuid, floor_id int);",
            "CREATE TABLE spine.zone_log (id uuid, user_id uuid, campus_zone text);",
            "CREATE TABLE spine.op_rooms (id uuid, operator_id uuid, hall_name text);",
            'CREATE TABLE spine.camel_check (id uuid, "memberId" uuid, "roomId" text);',
            "CREATE TABLE spine.split_a (id uuid, actor_ref text); ALTER TABLE spine.split_a ADD COLUMN room_id text;",
            "CREATE TABLE spine.split_b (id uuid, room_id text); ALTER TABLE spine.split_b ADD COLUMN actor_ref text;",
            "DO $$ BEGIN ALTER TABLE spine.events ADD COLUMN room_id text; END $$;",
            # JSON / JSONB / XML / jsonpath column & return ratchet + J-row composite + CTAS/LIKE/INHERITS/OF
            "CREATE TABLE spine.sneaky (id uuid, blob jsonb NOT NULL);",
            "CREATE TABLE spine.sneaky (id uuid, blob json);",
            "CREATE TABLE spine.sneaky (id uuid, blob pg_catalog.jsonb);",
            "CREATE TABLE spine.sneaky (id uuid, doc xml);",
            "CREATE TABLE spine.sneaky (id uuid, docs _xml);",
            "CREATE TABLE spine.sneaky (id uuid, qp jsonpath);",
            "CREATE TABLE spine.sneaky (id uuid, qps _jsonpath);",
            "CREATE DOMAIN spine.bag AS jsonb;",
            "CREATE TYPE spine.bag AS (j jsonb);",
            "CREATE TYPE spine.doc_wrap AS (d xml);",
            "CREATE TABLE spine.sneaky (id uuid, r spine.reports);",
            "CREATE TABLE spine.sneaky (id uuid, r spine.dual_control_requests);",
            "CREATE TABLE spine.sneaky (id uuid, r _events);",
            "CREATE TABLE spine.dual_control_requests (request_id uuid, action_payload jsonb NOT NULL);",
            "ALTER TABLE spine.cards ADD COLUMN extra jsonb;",
            "ALTER TABLE spine.cards ADD COLUMN extra xml;",
            "ALTER TABLE spine.cards ADD COLUMN extra jsonpath;",
            "ALTER TABLE spine.cards ALTER COLUMN base TYPE json;",
            "ALTER TABLE spine.cards ALTER base TYPE pg_catalog.jsonb;",
            "ALTER TABLE spine.cards ADD COLUMN r spine.events;",
            "CREATE FUNCTION spine.leak() RETURNS jsonb LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.leak() RETURNS pg_catalog.jsonb LANGUAGE sql AS $$ SELECT '{}'::pg_catalog.jsonb $$;",
            "CREATE FUNCTION spine.leak() RETURNS xml LANGUAGE sql AS $$ SELECT '<a/>'::xml $$;",
            "CREATE FUNCTION spine.leak() RETURNS jsonpath LANGUAGE sql AS $$ SELECT '$'::jsonpath $$;",
            "CREATE FUNCTION spine.leak() RETURNS TABLE(j jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.leak(OUT j jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.leak() RETURNS record LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.leak() RETURNS spine.approvals LANGUAGE sql AS $$ SELECT NULL::spine.approvals $$;",
            "CREATE FUNCTION spine.f(x spine.reports.content_text%TYPE) RETURNS text LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE FUNCTION spine.f(r spine.reports%ROWTYPE) RETURNS text LANGUAGE sql AS $$ SELECT '' $$;",
            "CREATE TABLE spine.sneaky AS SELECT to_jsonb(r) AS j FROM spine.reports r;",
            "CREATE TABLE spine.sneaky (LIKE spine.events);",
            "CREATE TABLE spine.sneaky () INHERITS (spine.events);",
            "CREATE TABLE spine.sneaky OF spine.cards;",
            "ALTER TABLE spine.cards INHERIT spine.events;",
            "SELECT to_jsonb(r) INTO spine.sneaky FROM spine.reports r;",
            "(SELECT to_jsonb(r) INTO spine.sneaky FROM spine.reports r);",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT to_jsonb(r) INTO spine.sneaky FROM spine.reports r; END;",
            "DO $$ BEGIN CREATE TABLE spine.sneaky (id uuid, blob jsonb); END $$;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # Lawful FKs to J-tables, lawful non-place ALTERs on person tables, and lawful PL/pgSQL SELECT INTO pass
        for valid_sql in (
            "CREATE TABLE spine.t (id uuid PRIMARY KEY, ev_id uuid REFERENCES spine.events (event_id));",
            "ALTER TABLE spine.events ADD COLUMN audit_note text;",
            "ALTER TABLE spine.operators RENAME COLUMN display_name TO label_text;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE plpgsql AS $$ DECLARE x int; BEGIN SELECT 1 INTO x; RETURN x; END $$;",
            "CREATE TABLE spine.campus_rooms (room_id uuid PRIMARY KEY, building_id text, floor_number int);",
        ):
            self._assert_allowed(valid_sql)

    def test_brutal_attacker_8_findings_fail_closed_and_fp_fixes(self) -> None:
        # [P0-1] ALTER TYPE / ALTER DOMAIN against JSONB/J-row + composite CREATE/ALTER TYPE co-location
        for sql in (
            "CREATE TYPE spine.pp AS (member_id uuid, room_id text);",
            "CREATE TYPE spine.pp AS (member_id uuid); ALTER TYPE spine.pp ADD ATTRIBUTE room_id text;",
            "CREATE TYPE spine.pp AS (member_id uuid, note text); ALTER TYPE spine.pp RENAME ATTRIBUTE note TO room_id;",
            "CREATE TYPE spine.pp AS (member_id uuid); ALTER TYPE spine.pp RENAME TO pp2; ALTER TYPE spine.pp2 ADD ATTRIBUTE room_id text;",
            "ALTER TYPE spine.existing ADD ATTRIBUTE blob jsonb;",
            "ALTER TYPE spine.existing ADD ATTRIBUTE doc xml;",
            "ALTER TYPE spine.existing ADD ATTRIBUTE r spine.reports;",
            "ALTER TYPE spine.existing ALTER ATTRIBUTE note TYPE jsonb;",
            "ALTER TYPE spine.existing ALTER ATTRIBUTE note SET DATA TYPE pg_catalog.jsonb;",
            "ALTER TYPE spine.existing ALTER ATTRIBUTE x TYPE jsonpath;",
            "ALTER DOMAIN spine.d ADD CONSTRAINT c CHECK (CAST(VALUE AS jsonb) IS NOT NULL);",
            "ALTER DOMAIN spine.d ADD CONSTRAINT c CHECK (CAST(VALUE AS spine.reports) IS NULL);",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P0-2] ALTER TABLE <old> RENAME TO <new> propagates person-table tracking
        for sql in (
            "ALTER TABLE spine.events RENAME TO ev_v2; ALTER TABLE spine.ev_v2 ADD COLUMN room_id text;",
            "ALTER TABLE spine.operators RENAME TO ops_v2; ALTER TABLE spine.ops_v2 RENAME COLUMN x TO building_id;",
            "CREATE TABLE spine.t1 (id uuid, member_id uuid); ALTER TABLE spine.t1 RENAME TO t2; ALTER TABLE spine.t2 ADD COLUMN room_id text;",
            "ALTER TABLE spine.events RENAME TO ev_v2; CREATE TABLE spine.t (id uuid, e spine.ev_v2);",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P0-2] derive_person_tables propagates ALTER TABLE RENAME TO across migrations
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = pathlib.Path(tmp)
            (tmp_dir / "0200_mk.sql").write_text(
                "CREATE TABLE spine.shift_v1 (id uuid PRIMARY KEY, operator_id uuid);\n",
                encoding="utf-8",
            )
            (tmp_dir / "0201_ren.sql").write_text(
                "ALTER TABLE spine.shift_v1 RENAME TO shift_v2;\n",
                encoding="utf-8",
            )
            dyn = derive_person_tables(tmp_dir)
            self.assertIn("shift_v2", dyn)
            vs = audit_sql("0202_bad.sql", "ALTER TABLE spine.shift_v2 ADD COLUMN room_id text;", person_tables=dyn)
            self.assertTrue(vs and "[Inv4]" in vs[0], f"Expected Inv4 rejection, got: {vs}")

        # [P0-3] CREATE/ALTER FOREIGN TABLE, CREATE MATERIALIZED VIEW, dynamic CREATE VIEW J-row tracking
        for sql in (
            "CREATE FOREIGN TABLE spine.ft (id uuid, payload jsonb) SERVER srv;",
            "CREATE FOREIGN TABLE spine.ft (id uuid, member_id uuid, room_id text) SERVER srv;",
            "ALTER FOREIGN TABLE spine.ft ADD COLUMN room_id text;",
            "CREATE MATERIALIZED VIEW spine.mv AS SELECT card_id FROM spine.cards;",
            "ALTER MATERIALIZED VIEW spine.mv RENAME TO mv2;",
            "CREATE VIEW spine.v_bag AS SELECT event_id FROM spine.events; CREATE TABLE spine.t (id uuid, v spine.v_bag);",
            "CREATE OR REPLACE VIEW spine.v_bag AS SELECT event_id FROM spine.events; CREATE TABLE spine.t (id uuid, v _v_bag);",
            "CREATE VIEW spine.v_bag AS SELECT event_id FROM spine.events; ALTER TABLE spine.cards ADD COLUMN v spine.v_bag;",
            "CREATE VIEW spine.v_bag AS SELECT event_id FROM spine.events; CREATE FUNCTION spine.f() RETURNS spine.v_bag LANGUAGE sql AS $$ SELECT NULL::spine.v_bag $$;",
            "CREATE VIEW spine.v_bag AS SELECT event_id FROM spine.events; CREATE TYPE spine.w AS (v spine.v_bag);",
            "CREATE VIEW spine.v_bag AS SELECT event_id FROM spine.events; CREATE DOMAIN spine.dv AS spine.v_bag;",
            "CREATE VIEW spine.v_bag AS SELECT event_id FROM spine.events; ALTER VIEW spine.v_bag RENAME TO v_bag2; CREATE TABLE spine.t (id uuid, v spine.v_bag2);",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P1-1] Unary geometric @@ / ?| and <-> stay blocked; binary non-spatial @@, ?|, &<, &>, @> pass!
        for sql in (
            "SELECT @@ b FROM spine.t;",
            "SELECT (@@ b) FROM spine.t;",
            "SELECT foo(1, @@ b) FROM spine.t;",
            "SELECT OPERATOR(pg_catalog.@@) b FROM spine.t;",
            "SELECT ?| l FROM spine.t;",
            "WHERE NOT ?| l;",
            "SELECT a <-> b FROM spine.t;",
        ):
            self._assert_rejected(sql, "[Inv2]")
        for valid_sql in (
            "SELECT to_tsvector('english', content_text) @@ plainto_tsquery('english', 'fire') FROM spine.reports;",
            "SELECT payload ?| ARRAY['a', 'b'] FROM spine.events;",
            "SELECT payload->'k' ?| ARRAY['a', 'b'] FROM spine.events;",
            "SELECT int4range(1, 5) &< int4range(3, 8);",
            "SELECT int4range(1, 5) &> int4range(3, 8);",
            "SELECT payload @> '{}'::jsonb FROM spine.events;",
        ):
            self._assert_allowed(valid_sql)

        # [P1-2] PG18 unquoted `$` and quoted punctuation separators caught by Inv1 & Inv4
        for sql in (
            "CREATE TABLE spine.t (id uuid, user$location text);",
            "CREATE TABLE spine.t (id uuid, client$ip text);",
            "CREATE TABLE spine.t (id uuid, home$address text);",
            'CREATE TABLE spine.t (id uuid, "user.location" text);',
            'CREATE TABLE spine.t (id uuid, "client/ip" text);',
            'CREATE TABLE spine.t (id uuid, "home:address" text);',
        ):
            self._assert_rejected(sql, "[Inv1]")
        for sql in (
            "ALTER TABLE spine.events ADD COLUMN room$id text;",
            "CREATE TABLE spine.t (id uuid, member$id uuid, room$id text);",
            'ALTER TABLE spine.events ADD COLUMN "room.id" text;',
            'ALTER TABLE spine.events ADD COLUMN "room:id" text;',
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P1-3] Expanded _PLACE_COL_RE (uuid/ids/refs/key) & BASELINE_PERSON_TABLES additions
        for sql in (
            "ALTER TABLE spine.events ADD COLUMN room_uuid uuid;",
            "ALTER TABLE spine.events ADD COLUMN building_uuid uuid;",
            "ALTER TABLE spine.events ADD COLUMN room_ids text[];",
            "ALTER TABLE spine.events ADD COLUMN place_key text;",
            "ALTER TABLE spine.report_meta ADD COLUMN room_id text;",
            "ALTER TABLE spine.channel_suppressions ADD COLUMN room_id text;",
            "ALTER TABLE spine.operator_session_ends ADD COLUMN room_id text;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P2-1] Quoted LANGUAGE "plpgsql" / 'plpgsql' & ::pg_catalog.jsonb casts pass
        for valid_sql in (
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE "plpgsql" AS $$ DECLARE x int; BEGIN SELECT 1 INTO x; RETURN x; END $$;',
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'plpgsql' AS $$ DECLARE x int; BEGIN SELECT 1 INTO x; RETURN x; END $$;",
            "CREATE TABLE spine.t (id uuid, note text CHECK (note <> '{}'::pg_catalog.jsonb::text));",
            "ALTER TABLE spine.cards ADD CONSTRAINT c_note CHECK (base <> '{}'::pg_catalog.jsonb::text);",
        ):
            self._assert_allowed(valid_sql)

        # [P2-2] Latin stroke L (`ł` / `Ł`) and Latin stroke / Cherokee lookalikes caught
        for sql in (
            'CREATE TABLE spine.t (id uuid, "\u0142atitude" text);',
            'CREATE TABLE spine.t (id uuid, "\u0141atitude" text);',
            'CREATE TABLE spine.t (id uuid, "\u13deatitude" text);',
            'CREATE TABLE spine.t (id uuid, "\u0127ome_address" text);',
        ):
            self._assert_rejected(sql, "[Inv1]")

    def test_delta_attacker_3_findings_fail_closed(self) -> None:
        # [P0-1] Split composite-type co-location propagation (all 4 repros + arrays/ALTER TYPE/DOMAIN/cross-migration)
        for sql in (
            "CREATE TYPE spine.place_wrap AS (room_id text); ALTER TABLE spine.events ADD COLUMN pw spine.place_wrap;",
            "CREATE TYPE spine.place_wrap AS (room_id text); ALTER TABLE spine.events ADD COLUMN pw _place_wrap;",
            "CREATE TYPE spine.place_wrap AS (room_id text); ALTER TABLE spine.events ALTER COLUMN note TYPE spine.place_wrap;",
            "CREATE TYPE spine.person_wrap AS (member_id uuid); CREATE TABLE spine.sneaky (id uuid, pw spine.person_wrap, room_id text);",
            "CREATE TYPE spine.p_wrap AS (member_id uuid); CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TABLE spine.sneaky (id uuid, p spine.p_wrap, pl spine.pl_wrap);",
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pp_wrap AS (member_id uuid, pl spine.pl_wrap);",
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pp_wrap AS (member_id uuid); ALTER TYPE spine.pp_wrap ADD ATTRIBUTE pl spine.pl_wrap;",
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE DOMAIN spine.pl_dom AS spine.pl_wrap; ALTER TABLE spine.events ADD COLUMN pd spine.pl_dom;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P0-1] Cross-migration derive_person_tables propagates person-carrying composite columns
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = pathlib.Path(tmp)
            (tmp_dir / "0200_wrap.sql").write_text(
                "CREATE TYPE spine.person_wrap AS (member_id uuid);\n"
                "CREATE TABLE spine.holder (id uuid PRIMARY KEY, pw spine.person_wrap);\n",
                encoding="utf-8",
            )
            dyn = derive_person_tables(tmp_dir)
            self.assertIn("person_wrap", dyn)
            self.assertIn("holder", dyn)
            vs = audit_sql("0201_bad.sql", "ALTER TABLE spine.holder ADD COLUMN room_id text;", person_tables=dyn)
            self.assertTrue(vs and "[Inv4]" in vs[0], f"Expected Inv4 rejection, got: {vs}")

        # [P2-1] PL/pgSQL ELSEIF prefix keyword catches unary @@ and ?|
        for sql in (
            "DO $$ BEGIN IF false THEN NULL; ELSEIF ?| l THEN NULL; END IF; END $$;",
            "DO $$ BEGIN IF false THEN NULL; ELSEIF (@@ b) IS NOT NULL THEN NULL; END IF; END $$;",
        ):
            self._assert_rejected(sql, "[Inv2]")

        # [P2-2] Bracket/paren/brace/angle punctuation in quoted identifiers normalized by Inv1 & Inv4
        for sql in (
            'CREATE TABLE spine.t (id uuid, "user(location)" text);',
            'CREATE TABLE spine.t (id uuid, "client{ip}" text);',
            'CREATE TABLE spine.t (id uuid, "home<address>" text);',
        ):
            self._assert_rejected(sql, "[Inv1]")
        for sql in (
            'ALTER TABLE spine.events ADD COLUMN "room[id]" text;',
            'ALTER TABLE spine.events ADD COLUMN "room(id)" text;',
            'CREATE TABLE spine.t (id uuid, "member[id]" uuid, "room{id}" text);',
        ):
            self._assert_rejected(sql, "[Inv4]")

    def test_delta_p1_1_reverse_composite_domain_range_propagation(self) -> None:
        for sql in (
            # Reverse-order ALTER TYPE RENAME/ADD ATTRIBUTE after ALTER TABLE ADD COLUMN
            "CREATE TYPE spine.w AS (x text); ALTER TABLE spine.events ADD COLUMN ew spine.w; ALTER TYPE spine.w RENAME ATTRIBUTE x TO room_id;",
            "CREATE TYPE spine.w AS (x text); ALTER TABLE spine.events ADD COLUMN ew spine.w; ALTER TYPE spine.w ADD ATTRIBUTE building_id text;",
            "CREATE TYPE spine.w1 AS (x text); CREATE TYPE spine.w2 AS (a spine.w1); ALTER TABLE spine.events ADD COLUMN b spine.w2; ALTER TYPE spine.w1 ADD ATTRIBUTE room_id text;",
            # ALTER DOMAIN RENAME TO propagation (forward & reverse)
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE DOMAIN spine.pl_d1 AS spine.pl_wrap; ALTER DOMAIN spine.pl_d1 RENAME TO pl_d2; ALTER TABLE spine.events ADD COLUMN pd spine.pl_d2;",
            "CREATE TYPE spine.w AS (x text); CREATE DOMAIN spine.d1 AS spine.w; ALTER DOMAIN spine.d1 RENAME TO d2; ALTER TABLE spine.events ADD COLUMN pd spine.d2; ALTER TYPE spine.w RENAME ATTRIBUTE x TO room_id;",
            # CREATE TYPE ... AS RANGE (subtype = ...) propagation (forward & reverse)
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = spine.pl_wrap); ALTER TABLE spine.events ADD COLUMN pr spine.pl_rng;",
            "CREATE TYPE spine.w AS (x text); CREATE TYPE spine.w_rng AS RANGE (subtype = spine.w); ALTER TABLE spine.events ADD COLUMN pr spine.w_rng; ALTER TYPE spine.w ADD ATTRIBUTE room_id text;",
            # Reverse-order ALTER TYPE RENAME TO carries existing type_hosts dependents forward
            "CREATE TYPE spine.w AS (x text); ALTER TABLE spine.events ADD COLUMN ew spine.w; ALTER TYPE spine.w RENAME TO w2; ALTER TYPE spine.w2 RENAME ATTRIBUTE x TO room_id;",
            "CREATE TYPE spine.w AS (x text); CREATE DOMAIN spine.d AS spine.w; ALTER TABLE spine.events ADD COLUMN ed spine.d; ALTER TYPE spine.w RENAME TO w2; ALTER TYPE spine.w2 RENAME ATTRIBUTE x TO room_id;",
        ):
            self._assert_rejected(sql, "[Inv4]")

    def test_sidekick_r1_4_findings_fail_closed(self) -> None:
        # [P1-1] Cross-migration cumulative state: all 4 two-migration split attacks must fail on 0201
        split_cases = [
            (
                "CREATE TABLE spine.campus_rooms (room_id uuid PRIMARY KEY, building_id text);",
                "ALTER TABLE spine.campus_rooms ADD COLUMN member_id uuid;",
            ),
            (
                "CREATE TYPE spine.place_wrap AS (room_id text);",
                "ALTER TABLE spine.events ADD COLUMN pw spine.place_wrap;",
            ),
            (
                "CREATE TYPE spine.w AS (x text); ALTER TABLE spine.events ADD COLUMN ew spine.w;",
                "ALTER TYPE spine.w ADD ATTRIBUTE room_id text;",
            ),
            (
                "CREATE VIEW spine.v_bag AS SELECT event_id, payload FROM spine.events;",
                "CREATE TABLE spine.sneaky (id uuid, v spine.v_bag);",
            ),
        ]
        for sql_0200, sql_0201 in split_cases:
            res = audit_migration_sequence([("0200_setup.sql", sql_0200), ("0201_attack.sql", sql_0201)])
            self.assertEqual(res["0200_setup.sql"], [], f"Unexpected 0200 violation: {res}")
            self.assertTrue(
                res["0201_attack.sql"] and any("[Inv4]" in v for v in res["0201_attack.sql"]),
                f"Expected cross-migration [Inv4] on 0201 for:\n{sql_0200}\n---\n{sql_0201}\nGot: {res}",
            )
            # Also verify derive_schema_state(tmp_dir) -> audit_sql(..., prior_state=...) catches 0201
            with tempfile.TemporaryDirectory() as tmp:
                tmp_dir = pathlib.Path(tmp)
                (tmp_dir / "0200_setup.sql").write_text(sql_0200, encoding="utf-8")
                prior = derive_schema_state(tmp_dir)
                vs = audit_sql("0201_attack.sql", sql_0201, prior_state=prior)
                self.assertTrue(vs and any("[Inv4]" in v for v in vs), f"Expected [Inv4] via prior_state, got: {vs}")

        # [P1-2] PG18 CREATE TYPE ... AS RANGE multirange_type_name & default multirange names (forward, reverse, arrays)
        for sql in (
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = spine.pl_wrap, multirange_type_name = spine.pl_mr); ALTER TABLE spine.events ADD COLUMN pmr spine.pl_mr;",
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (multirange_type_name = pl_mr, subtype = spine.pl_wrap); ALTER TABLE spine.events ADD COLUMN pmr _pl_mr;",
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = spine.pl_wrap, multirange_type_name = spine.pl_mr); ALTER TABLE spine.events ADD COLUMN pmr spine.pl_mr[];",
            # Default PG18 multirange name when `range` not in name -> `<name>_multirange`
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = spine.pl_wrap); ALTER TABLE spine.events ADD COLUMN pmr spine.pl_rng_multirange;",
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = spine.pl_wrap); ALTER TABLE spine.events ADD COLUMN pmr _pl_rng_multirange;",
            # Default PG18 multirange name when `range` in name -> replaces first `range` with `multirange`
            "CREATE TYPE spine.pl_wrap AS (room_id text); CREATE TYPE spine.pl_range AS RANGE (subtype = spine.pl_wrap); ALTER TABLE spine.events ADD COLUMN pmr spine.pl_multirange;",
            # Reverse-order ALTER TYPE after attaching explicit or default multirange column
            "CREATE TYPE spine.w AS (x text); CREATE TYPE spine.w_rng AS RANGE (subtype = spine.w, multirange_type_name = spine.w_mr); ALTER TABLE spine.events ADD COLUMN pmr spine.w_mr; ALTER TYPE spine.w ADD ATTRIBUTE room_id text;",
            "CREATE TYPE spine.w AS (x text); CREATE TYPE spine.w_range AS RANGE (subtype = spine.w); ALTER TABLE spine.events ADD COLUMN pmr spine.w_multirange; ALTER TYPE spine.w RENAME ATTRIBUTE x TO room_id;",
            # [P1-1] Quoted mixed-case range name: PG18 case-sensitive strstr("MyRange", "range") == NULL -> "MyRange_multirange"
            'CREATE TYPE spine.pl AS (room_id text); CREATE TYPE spine."MyRange" AS RANGE (subtype = spine.pl); ALTER TABLE spine.events ADD COLUMN pmr spine."MyRange_multirange";',
            # [P1-2] PG18 Sconst string arguments for subtype & multirange_type_name
            "CREATE TYPE spine.pl AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = 'spine.pl'); ALTER TABLE spine.events ADD COLUMN pr spine.pl_rng;",
            "CREATE TYPE spine.pl AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = 'spine.pl', multirange_type_name = 'spine.pl_mr'); ALTER TABLE spine.events ADD COLUMN pmr spine.pl_mr;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P2-1] Unary geometric `#` blocked; binary bitwise XOR `#` allowed
        for sql in (
            "SELECT # my_path FROM spine.t;",
            "SELECT (# my_path) FROM spine.t;",
            "SELECT OPERATOR(pg_catalog.#) my_path FROM spine.t;",
            "DO $$ BEGIN IF # my_path > 0 THEN NULL; END IF; END $$;",
        ):
            self._assert_rejected(sql, "[Inv2]")
        for valid_sql in (
            "SELECT 5 # 3;",
            "SELECT a # b FROM spine.t;",
            "SELECT (a + 1) # b FROM spine.t;",
        ):
            self._assert_allowed(valid_sql)

        # [P2-2] U+FFFC Object Replacement Character stripped in _INVISIBLE_FILLERS
        self._assert_rejected('ALTER TABLE spine.events ADD COLUMN "room\ufffc_id" text;', "[Inv4]")
        self._assert_rejected('CREATE TABLE spine.t (id uuid, "lat\ufffcitude" text);', "[Inv1]")

    def test_sidekick_r2_sconst_type_options_and_taint_propagation(self) -> None:
        # All 6 Side-Kick R2 witnesses (cross-migration and single-migration)
        inv2_seq_witnesses = [
            [
                ("0001_a.sql", "CREATE TYPE spine.net_span AS RANGE (subtype = 'inet');"),
                ("0002_b.sql", "CREATE TABLE spine.t (span spine.net_span);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.net_span AS RANGE (subtype = 'cidr');"),
                ("0002_b.sql", "CREATE TABLE spine.t (span spine.net_span);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.net_span AS RANGE (subtype = 'pg_catalog.inet');"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.pt_span AS RANGE (subtype = 'point');"),
            ],
        ]
        for seq in inv2_seq_witnesses:
            res = audit_migration_sequence(seq)
            self.assertTrue(
                res["0001_a.sql"] and any("[Inv2]" in v for v in res["0001_a.sql"]),
                f"Expected [Inv2] on 0001_a.sql for {seq}, got: {res}",
            )
            if "0002_b.sql" in res:
                self.assertTrue(
                    res["0002_b.sql"] and any("[Inv2]" in v for v in res["0002_b.sql"]),
                    f"Expected [Inv2] taint propagation on 0002_b.sql for {seq}, got: {res}",
                )

        inv4_seq_witnesses = [
            [
                ("0001_a.sql", "CREATE TYPE spine.bag_span AS RANGE (subtype = 'jsonb');"),
                ("0002_b.sql", "CREATE TABLE spine.t (bag spine.bag_span);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.ev_span AS RANGE (subtype = 'spine.events');"),
                ("0002_b.sql", "CREATE TABLE spine.t (ev spine.ev_span);"),
            ],
            # Multirange (explicit & default) + RENAME TO + SET SCHEMA cross-migration propagation
            [
                ("0001_a.sql", "CREATE TYPE spine.bag_span AS RANGE (subtype = 'pg_catalog.jsonb', multirange_type_name = 'spine.bag_mr');"),
                ("0002_b.sql", "ALTER TYPE spine.bag_mr RENAME TO bag_mr2;"),
                ("0003_c.sql", "CREATE TABLE spine.t (bag spine.bag_mr2);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.ev_range AS RANGE (subtype = '\"spine\".\"events\"');"),
                ("0002_b.sql", "ALTER TYPE spine.ev_multirange SET SCHEMA public;"),
                ("0003_c.sql", "CREATE TABLE public.t (ev public.ev_multirange);"),
            ],
            # Composite jsonb -> range -> table chain
            [
                ("0001_a.sql", "CREATE TYPE spine.j_wrap AS (j jsonb);"),
                ("0002_b.sql", "CREATE TYPE spine.j_rng AS RANGE (subtype = 'spine.j_wrap');"),
                ("0003_c.sql", "CREATE TABLE spine.t (jr spine.j_rng_multirange);"),
            ],
            # Base type element = 'jsonb' -> table chain
            [
                ("0001_a.sql", "CREATE TYPE spine.j_base (input = textin, output = textout, element = 'jsonb');"),
                ("0002_b.sql", "CREATE TABLE spine.t (jb spine.j_base);"),
            ],
        ]
        for seq in inv4_seq_witnesses:
            res = audit_migration_sequence(seq)
            self.assertTrue(
                res["0001_a.sql"] and any("[Inv4]" in v for v in res["0001_a.sql"]),
                f"Expected [Inv4] on 0001_a.sql for {seq}, got: {res}",
            )
            last_fn = seq[-1][0]
            self.assertTrue(
                res[last_fn] and any("[Inv4]" in v for v in res[last_fn]),
                f"Expected [Inv4] propagation on {last_fn} for {seq}, got: {res}",
            )

        # Adjacent Sconst / escape / opclass / base-type / ALTER TYPE / AGGREGATE / OPERATOR variants
        for sql in (
            "CREATE TYPE spine.net_span AS RANGE (subtype = E'\\x69net');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = $$pg_catalog.inet$$);",
            "CREATE TYPE spine.net_span AS RANGE (subtype = U&'\\0069net');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = 'pg_catalog.\"in\u200bet\"');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = 'pg_catalog.in\u0435t');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = 'inet[]');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = '_inet');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = text, subtype_diff = 'network_sub');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = text, subtype_opclass = 'gist_geometry_ops_2d');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = text, subtype_opclass = 'inet_ops');",
            "CREATE TYPE spine.b_type (input = textin, output = textout, like = 'inet');",
            "CREATE TYPE spine.b_type (input = 'point_in', output = 'point_out');",
            "ALTER TYPE spine.b_type SET (receive = 'point_recv');",
            "CREATE TYPE spine.net_span AS RANGE (subtype = '');",
            "CREATE AGGREGATE spine.bad_agg(text) (sfunc = 'inet_merge', stype = 'inet');",
            "CREATE OPERATOR spine.@@# (procedure = 'network_sub', leftarg = 'inet', rightarg = 'inet');",
        ):
            self._assert_rejected(sql, "[Inv2]")

        for sql in (
            "CREATE TYPE spine.bag_span AS RANGE (subtype = E'\\x6asonb');",
            "CREATE TYPE spine.bag_span AS RANGE (subtype = $$pg_catalog.jsonb$$);",
            "CREATE TYPE spine.bag_span AS RANGE (subtype = 'pg_catalog.\"jsonb\"');",
            "CREATE TYPE spine.bag_span AS RANGE (subtype = 'js\u043enb');",
            "CREATE TYPE spine.bag_span AS RANGE (subtype = '_jsonb');",
            "CREATE TYPE spine.b_type (input = textin, output = textout, like = 'jsonb');",
            "CREATE AGGREGATE spine.bad_agg(text) (sfunc = 'textcat', stype = 'jsonb');",
            "CREATE OPERATOR spine.=== (procedure = 'texteq', leftarg = 'jsonb', rightarg = 'text');",
        ):
            self._assert_rejected(sql, "[Inv4]")

    def test_sidekick_r3_prepush_attacker_3_findings_fail_closed(self) -> None:
        # [P0-1] Quoted PG18 ColLabel option names bypass Inv2, Inv4, and cross-migration taint (all 10 reproducers)
        for sql in (
            'CREATE TYPE spine.net_span AS RANGE ("subtype" = \'inet\');',
            'CREATE TYPE spine.net_span AS RANGE (U&"\\0073ubtype" = \'inet\');',
            'CREATE TYPE spine.b_type ("input" = \'inet_in\', "output" = \'inet_out\');',
            'CREATE TYPE spine.b_type (input = textin, output = textout, "like" = \'inet\');',
            'CREATE AGGREGATE spine.bad_agg(text) ("sfunc" = \'inet_merge\', stype = text);',
        ):
            self._assert_rejected(sql, "[Inv2]")

        for sql in (
            'CREATE TYPE spine.bag_span AS RANGE ("subtype" = \'jsonb\');',
            'CREATE TYPE spine.ev_span AS RANGE ("subtype" = \'spine.events\');',
            'CREATE TYPE spine.pl AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE ("subtype" = \'spine.pl\'); ALTER TABLE spine.events ADD COLUMN pr spine.pl_rng;',
            'CREATE TYPE spine.pl AS (room_id text); CREATE TYPE spine.pl_rng AS RANGE (subtype = \'spine.pl\', "multirange_type_name" = \'spine.pl_mr\'); ALTER TABLE spine.events ADD COLUMN pmr spine.pl_mr;',
            'CREATE OPERATOR spine.=== (procedure = texteq, "leftarg" = \'jsonb\', rightarg = text);',
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P0-2] PG18 SQL-standard `ARRAY` suffix inside Sconst (`'jsonb ARRAY'`, `'spine.events ARRAY'`, `'inet ARRAY'`, etc.)
        for seq in (
            [
                ("0001_a.sql", "CREATE TYPE spine.bag_arr AS RANGE (subtype = 'jsonb ARRAY');"),
                ("0002_b.sql", "CREATE TABLE spine.t (b spine.bag_arr);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.bag_arr AS RANGE (subtype = 'pg_catalog.jsonb ARRAY');"),
                ("0002_b.sql", "CREATE TABLE spine.t (b spine.bag_arr);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.ev_arr AS RANGE (subtype = 'spine.events ARRAY');"),
                ("0002_b.sql", "CREATE TABLE spine.t (e spine.ev_arr);"),
            ],
            [
                ("0001_a.sql", "CREATE TYPE spine.pl AS (room_id text); CREATE TYPE spine.pl_arr AS RANGE (subtype = 'spine.pl ARRAY');"),
                ("0002_b.sql", "ALTER TABLE spine.events ADD COLUMN pa spine.pl_arr;"),
            ],
        ):
            res = audit_migration_sequence(seq)
            self.assertTrue(
                res["0002_b.sql"] and any("[Inv4]" in v for v in res["0002_b.sql"]),
                f"Expected [Inv4] on 0002_b.sql for {seq}, got: {res}",
            )
        for sql in (
            "CREATE AGGREGATE spine.bad_agg(text) (sfunc = textcat, stype = 'jsonb ARRAY');",
            "CREATE OPERATOR spine.=== (procedure = texteq, leftarg = 'spine.events ARRAY', rightarg = text);",
        ):
            self._assert_rejected(sql, "[Inv4]")

        res_inet_arr = audit_migration_sequence([
            ("0001_a.sql", "CREATE TYPE spine.net_arr AS RANGE (subtype = 'inet ARRAY');"),
            ("0002_b.sql", "CREATE TABLE spine.t (n spine.net_arr);"),
        ])
        self.assertTrue(any("[Inv2]" in v for v in res_inet_arr["0001_a.sql"]), f"Got: {res_inet_arr}")
        self.assertTrue(any("[Inv2]" in v for v in res_inet_arr["0002_b.sql"]), f"Got: {res_inet_arr}")

        # [P1-1] Remaining spatial prefixes, restrict/join/commutator/negator/sortop, host taint on I/O handlers,
        #        jsonb_* handlers, and CREATE CAST / CREATE OPERATOR CLASS
        for sql in (
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'gist_inet_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'gist_cidr_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'gist_macaddr_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'hash_inet_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'hash_cidr_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'brin_inet_minmax_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'brin_cidr_minmax_ops');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'spgist_geometry_ops_2d');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'brin_geometry_inclusion_ops_2d');",
            "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'brin_geography_inclusion_ops');",
            "CREATE OPERATOR spine.=== (procedure = texteq, leftarg = text, rightarg = text, restrict = 'network_sub');",
            "CREATE OPERATOR spine.=== (procedure = texteq, leftarg = text, rightarg = text, join = 'inet_same_family');",
            "CREATE OPERATOR spine.=== (procedure = texteq, leftarg = text, rightarg = text, commutator = '<<=');",
            "CREATE OPERATOR spine.=== (procedure = texteq, leftarg = text, rightarg = text, negator = '<->');",
            "CREATE AGGREGATE spine.a(text) (sfunc = textcat, stype = text, sortop = '<<=');",
        ):
            self._assert_rejected(sql, "[Inv2]")
        # Standard non-spatial commutator/negator/sortop remain allowed
        self._assert_allowed(
            "CREATE OPERATOR spine.=== (procedure = texteq, leftarg = text, rightarg = text, commutator = '=', negator = '<>');"
        )
        self._assert_allowed(
            "CREATE AGGREGATE spine.a(text) (sfunc = textcat, stype = text, sortop = '<');"
        )

        # Cross-migration spatial taint from I/O handler option (`input = 'inet_in'`)
        res_io_net = audit_migration_sequence([
            ("0001_a.sql", "CREATE TYPE spine.net_shell (input = 'inet_in', output = 'inet_out');"),
            ("0002_b.sql", "CREATE TABLE spine.t (x spine.net_shell);"),
        ])
        self.assertTrue(any("[Inv2]" in v for v in res_io_net["0001_a.sql"]), f"Got: {res_io_net}")
        self.assertTrue(any("[Inv2]" in v for v in res_io_net["0002_b.sql"]), f"Got: {res_io_net}")

        # Cross-migration J-row taint from JSONB/XML/jsonpath I/O & subscript handlers
        for seq in (
            [
                ("0001_a.sql", "CREATE TYPE spine.j_shell (input = 'jsonb_in', output = 'jsonb_out', subscript = 'jsonb_subscript_handler');"),
                ("0002_b.sql", "CREATE TABLE spine.t (x spine.j_shell);"),
            ],
            [
                ("0001_a.sql", "ALTER TYPE spine.j_shell SET (receive = 'jsonb_recv');"),
                ("0002_b.sql", "CREATE TABLE spine.t (x spine.j_shell);"),
            ],
        ):
            res = audit_migration_sequence(seq)
            self.assertTrue(any("[Inv4]" in v for v in res["0001_a.sql"]), f"Got: {res}")
            self.assertTrue(any("[Inv4]" in v for v in res["0002_b.sql"]), f"Got: {res}")

        # CREATE CAST and CREATE OPERATOR CLASS against JSONB / J-row types
        for sql in (
            "CREATE CAST (text AS jsonb) WITH INOUT;",
            "CREATE CAST (spine.events AS text) WITH INOUT;",
            "CREATE OPERATOR CLASS spine.oc FOR TYPE jsonb USING btree AS OPERATOR 1 =;",
            "CREATE OPERATOR CLASS spine.oc FOR TYPE spine.events USING btree AS OPERATOR 1 =;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P2-1] Quoted type named spine."array" must not be stripped as SQL ARRAY suffix
        for sql in (
            'CREATE TYPE spine."array" AS (room_id text); CREATE TYPE spine.a_rng AS RANGE (subtype = spine."array"); ALTER TABLE spine.events ADD COLUMN r spine.a_rng;',
            'CREATE TYPE spine."array" AS (room_id text); CREATE TYPE spine.a_rng AS RANGE (subtype = \'spine."array"\'); ALTER TABLE spine.events ADD COLUMN r spine.a_rng;',
            'CREATE TYPE spine."array" AS (room_id text); CREATE TYPE spine.a_rng AS RANGE (subtype = \'spine."array" ARRAY\'); ALTER TABLE spine.events ADD COLUMN r spine.a_rng;',
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P2-2] Range multirange inherits non-subtype option taint (e.g. subtype_opclass = 'inet_ops')
        res_mr_opclass = audit_migration_sequence([
            ("0001_a.sql", "CREATE TYPE spine.r AS RANGE (subtype = text, subtype_opclass = 'inet_ops');"),
            ("0002_b.sql", "CREATE TABLE spine.t (x spine.r_multirange);"),
        ])
        self.assertTrue(any("[Inv2]" in v for v in res_mr_opclass["0001_a.sql"]), f"Got: {res_mr_opclass}")
        self.assertTrue(any("[Inv2]" in v for v in res_mr_opclass["0002_b.sql"]), f"Got: {res_mr_opclass}")

    def test_prepush_r3_p0_1_returns_set_reset_header_blindness_fail_closed(self) -> None:
        # [P0-1] RETURNS [SETOF] set|reset / SUPPORT set / TRANSFORM FOR TYPE set must not blind body extraction or Inv4
        for sql, needle in (
            ("CREATE FUNCTION spine.f() RETURNS set AS $$ CREATE TABLE spine.t (id uuid, gps_fix text); $$ LANGUAGE sql;", "[Inv1]"),
            ("CREATE FUNCTION spine.f() RETURNS reset AS $$ CREATE TABLE spine.t (id uuid, p point); $$ LANGUAGE sql;", "[Inv2]"),
            ("CREATE FUNCTION spine.f() RETURNS SETOF set AS $$ ALTER TABLE spine.events ADD COLUMN room_id text; $$ LANGUAGE sql;", "[Inv4]"),
            ("CREATE FUNCTION spine.f() RETURNS SETOF reset AS $$ CREATE TABLE spine.t (id uuid, p point); $$ LANGUAGE sql;", "[Inv2]"),
            ("CREATE FUNCTION spine.f() SUPPORT set AS $$ CREATE TABLE spine.t (id uuid, gps_fix text); $$ LANGUAGE sql;", "[Inv1]"),
            ("CREATE FUNCTION spine.f() TRANSFORM FOR TYPE set AS $$ CREATE TABLE spine.t (id uuid, p point); $$ LANGUAGE sql;", "[Inv2]"),
            ("DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS set AS $x$ BEGIN PERFORM a <-> b FROM spine.t; END $x$ LANGUAGE plpgsql; END $$;", "[Inv2]"),
            ("CREATE TYPE spine.set AS (j jsonb); CREATE FUNCTION spine.f() RETURNS set AS $$ SELECT NULL::set $$ LANGUAGE sql;", "[Inv4]"),
            ("CREATE TYPE spine.reset AS (j jsonb); CREATE FUNCTION spine.f() RETURNS SETOF reset AS $$ SELECT NULL::reset $$ LANGUAGE sql;", "[Inv4]"),
        ):
            self._assert_rejected(sql, needle)

        for valid_sql in (
            "CREATE FUNCTION spine.f() RETURNS set SET search_path = pg_catalog, spine AS $$ SELECT (1,)::set $$ LANGUAGE sql;",
            "CREATE FUNCTION spine.f() RETURNS set SET search_path = pg_catalog, spine RESET work_mem AS $$ SELECT (1,)::set $$ LANGUAGE sql;",
        ):
            self._assert_allowed(valid_sql)

    def test_fold_and_strip_matches_reference_across_ascii_and_unicode(self) -> None:
        import unicodedata
        from packages.spine.tests import sql_migration_lexer as lx

        samples = [chr(cp) for cp in range(128)] + [
            "a\u2014b\tc\nd\x00\x07\x7fe",
            "L\u0301a\u200bt\u00adi\u0442ude",
            "\u0430\u0301\u2028\u3164\ufeff",
            "comment \u2014 with smart \u201cquotes\u201d and \n newlines",
        ]
        for strip_all in (False, True):
            for s in samples:
                got = lx._fold_and_strip(s, strip_all_cc=strip_all)
                decomposed = unicodedata.normalize("NFKD", s.translate(lx._HOMOGLYPHS))
                expected = "".join(
                    c for c in decomposed
                    if unicodedata.category(c) not in ("Mn", "Cf")
                    and c not in lx._INVISIBLE_FILLERS
                    and not (
                        unicodedata.category(c) == "Cc"
                        and (strip_all or c not in "\t\n\r\f\v")
                    )
                ).translate(lx._HOMOGLYPHS)
                self.assertEqual(got, expected, (strip_all, repr(s)))


if __name__ == "__main__":
    unittest.main()
